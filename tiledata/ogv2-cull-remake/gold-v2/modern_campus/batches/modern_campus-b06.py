#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch modern_campus-b06.

10 campus interior bathroom/laundry/bedroom & outdoor courtyard foliage items,
hand-authored individually against hunter-gate.json (pv=0, av=0, pure_black=0).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b06_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for ramp_name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {ramp_name}"
            cols.append((r, g, b, 255))
        pal[ramp_name] = cols
    return pal


PAL = load_palette()


def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. mc-in-toilet-handwash (1x1 = 16x16) — 벽걸이 손씻기 세면기(수전·물방울·배수트랩 포함)
# ---------------------------------------------------------------------------
def build_toilet_handwash() -> Image.Image:
    img = new_canvas(1, 1)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    ST = PAL["steel"]
    GL = PAL["glass"]
    BL = PAL["blue"]
    KU = PAL["kuro"]

    # Back splashback & single-lever chrome faucet + mini soap dispenser
    px(img, 7, 1, ST[6])
    px(img, 8, 1, ST[4])
    px(img, 11, 1, W[6])  # soap pump head

    hspan(img, 3, 12, 2, CW[0])
    hspan(img, 4, 11, 2, W[5])
    px(img, 7, 2, ST[6])
    px(img, 8, 2, ST[3])
    px(img, 9, 2, ST[5])  # mixer lever
    px(img, 11, 2, BL[4])  # blue soap dispenser top

    # 3/4 Top Plane (y=3..8, 6px deep D-shaped porcelain basin)
    px(img, 2, 3, CW[0])
    hspan(img, 3, 6, 3, W[6])
    px(img, 7, 3, ST[6])  # faucet spout projecting over bowl
    px(img, 8, 3, ST[2])
    hspan(img, 9, 10, 3, W[5])
    px(img, 11, 3, BL[3])  # soap dispenser body
    px(img, 12, 3, W[5])
    px(img, 13, 3, CW[0])

    # Recessed oval basin interior (y=4..7) with rounded upper corners
    px(img, 2, 4, CW[0])
    px(img, 3, 4, W[6])
    px(img, 4, 4, W[4])
    hspan(img, 5, 10, 4, W[1])
    px(img, 7, 4, GL[5])  # water droplet under spout
    px(img, 8, 4, W[2])
    px(img, 11, 4, W[3])
    px(img, 12, 4, W[5])
    px(img, 13, 4, CW[0])

    # y=5: sloped inner oval bowl
    px(img, 2, 5, CW[0])
    px(img, 3, 5, W[6])
    px(img, 4, 5, W[2])
    hspan(img, 5, 7, 5, W[3])
    hspan(img, 8, 10, 5, W[4])
    px(img, 11, 5, W[1])
    px(img, 12, 5, W[4])
    px(img, 13, 5, ST[2])

    # y=6: basin bottom + chrome drain
    px(img, 2, 6, CW[0])
    px(img, 3, 6, W[6])
    px(img, 4, 6, W[3])
    hspan(img, 5, 6, 6, W[4])
    px(img, 7, 6, ST[1])
    px(img, 8, 6, ST[3])
    hspan(img, 9, 10, 6, W[4])
    px(img, 11, 6, W[2])
    px(img, 12, 6, W[4])
    px(img, 13, 6, ST[1])

    # y=7: south inner oval curve
    px(img, 2, 7, CW[0])
    hspan(img, 3, 4, 7, W[5])
    hspan(img, 5, 9, 7, W[5])
    px(img, 10, 7, W[4])
    hspan(img, 11, 12, 7, W[3])
    px(img, 13, 7, ST[1])

    # y=8: curved front rim highlight
    px(img, 3, 8, CW[0])
    hspan(img, 4, 9, 8, W[6])
    hspan(img, 10, 11, 8, W[4])
    px(img, 12, 8, ST[1])

    # Curved front porcelain apron (y=9..11, tapers smoothly downward)
    px(img, 3, 9, ST[1])
    hspan(img, 4, 5, 9, W[4])
    hspan(img, 6, 9, 9, W[3])
    hspan(img, 10, 11, 9, W[2])
    px(img, 12, 9, ST[1])
    px(img, 13, 9, KU[1])

    px(img, 4, 10, ST[1])
    hspan(img, 5, 6, 10, W[3])
    hspan(img, 7, 9, 10, W[2])
    px(img, 10, 10, W[1])
    px(img, 11, 10, ST[1])
    px(img, 12, 10, KU[1])

    px(img, 5, 11, ST[1])
    hspan(img, 6, 9, 11, CW[0])
    px(img, 10, 11, ST[1])
    px(img, 11, 11, KU[1])

    # Exposed chrome P-trap syphon pipe underneath (y=12..14)
    px(img, 6, 12, ST[1])
    px(img, 7, 12, ST[5])
    px(img, 8, 12, ST[3])
    px(img, 9, 12, ST[1])
    px(img, 10, 12, KU[1])

    px(img, 6, 13, ST[1])
    px(img, 7, 13, ST[6])
    px(img, 8, 13, ST[4])
    px(img, 9, 13, ST[2])
    px(img, 10, 13, KU[1])

    hspan(img, 7, 9, 14, KU[1])
    return img


# ---------------------------------------------------------------------------
# 2. mc-in-toilet-paper (1x1 = 16x16) — 벽걸이 화장지 홀더(상단 미니선반 + 두루마리 휴지)
# ---------------------------------------------------------------------------
def build_toilet_paper() -> Image.Image:
    img = new_canvas(1, 1)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    ST = PAL["steel"]
    CH = PAL["cha"]
    KU = PAL["kuro"]

    # Back stainless mounting rail (y=2)
    px(img, 3, 2, ST[1])
    hspan(img, 4, 8, 2, ST[5])
    hspan(img, 9, 11, 2, ST[3])
    px(img, 12, 2, ST[1])

    # 3/4 Warm wood mini-shelf on top (y=3..5, 3px top + 1px front lip)
    px(img, 2, 3, CH[1])
    hspan(img, 3, 9, 3, CH[6])
    hspan(img, 10, 12, 3, CH[5])
    px(img, 13, 3, CH[1])

    px(img, 2, 4, CH[1])
    hspan(img, 3, 9, 4, CH[7])
    hspan(img, 10, 12, 4, CH[6])
    px(img, 13, 4, CH[1])

    px(img, 2, 5, CH[1])
    hspan(img, 3, 9, 5, CH[4])
    hspan(img, 10, 12, 5, CH[3])
    px(img, 13, 5, CH[1])

    # Under-shelf shadow & side steel spindle arms (y=6..10)
    px(img, 2, 6, ST[1])
    px(img, 3, 6, ST[5])
    hspan(img, 4, 11, 6, KU[1])
    px(img, 12, 6, ST[3])
    px(img, 13, 6, ST[1])

    for y in range(7, 10):
        px(img, 2, y, ST[1])
        px(img, 3, y, ST[5] if y < 9 else ST[6])
        px(img, 12, y, ST[3] if y < 9 else ST[4])
        px(img, 13, y, ST[1])
        px(img, 14, y, KU[1])

    # Cylindrical white paper roll (x=4..11, y=7..10) with visible right cardboard core
    hspan(img, 4, 9, 7, W[5])
    px(img, 10, 7, W[4])
    px(img, 11, 7, W[2])

    hspan(img, 4, 8, 8, W[6])
    hspan(img, 9, 10, 8, W[5])
    px(img, 11, 8, W[3])

    hspan(img, 4, 8, 9, W[6])
    px(img, 9, 9, W[5])
    px(img, 10, 9, CH[4])  # brown cardboard core peeking on right end
    px(img, 11, 9, W[3])

    px(img, 3, 10, CW[0])
    hspan(img, 4, 8, 10, W[4])
    px(img, 9, 10, W[3])
    px(img, 10, 10, W[2])
    px(img, 11, 10, CW[0])
    px(img, 12, 10, ST[1])
    px(img, 13, 10, KU[1])

    # Hanging single continuous paper sheet flap (x=3..9, y=11..13) with subtle perforation & curled corner
    px(img, 3, 11, CW[0])
    hspan(img, 4, 8, 11, W[5])
    px(img, 5, 11, W[3])  # subtle perforation dot
    px(img, 7, 11, W[3])  # subtle perforation dot
    px(img, 9, 11, CW[0])
    hspan(img, 10, 12, 11, KU[1])

    px(img, 3, 12, CW[0])
    hspan(img, 4, 7, 12, W[6])
    px(img, 8, 12, W[5])
    px(img, 9, 12, CW[0])
    px(img, 10, 12, KU[1])

    # Clean slightly dog-eared sheet bottom edge (continuous sheet, no split gap!)
    px(img, 3, 13, CW[0])
    hspan(img, 4, 7, 13, W[5])
    px(img, 8, 13, W[3])  # slight curl shade on lower-right corner
    px(img, 9, 13, CW[0])
    px(img, 10, 13, KU[1])

    hspan(img, 4, 8, 14, CW[0])
    hspan(img, 5, 10, 14, KU[1])
    hspan(img, 4, 8, 14, CW[0])
    px(img, 9, 14, KU[1])
    hspan(img, 4, 9, 15, KU[1])
    return img


# ---------------------------------------------------------------------------
# 3. mc-in-toilet (1x2 = 16x32) — 남향 양변기(뒤 물탱크 + 닫힌 타원 변좌 + 도기 받침)
# ---------------------------------------------------------------------------
def build_toilet() -> Image.Image:
    img = new_canvas(1, 2)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    ST = PAL["steel"]
    KU = PAL["kuro"]

    # Rear Tank Lid 3/4 Top Plane (y=3..7, 5px deep)
    hspan(img, 4, 11, 3, CW[0])

    px(img, 3, 4, CW[0])
    hspan(img, 4, 10, 4, W[6])
    px(img, 11, 4, W[5])
    px(img, 12, 4, CW[0])

    px(img, 3, 5, CW[0])
    hspan(img, 4, 6, 5, W[6])
    px(img, 7, 5, ST[6])  # chrome dual-flush button
    px(img, 8, 5, ST[3])
    hspan(img, 9, 11, 5, W[5])
    px(img, 12, 5, CW[0])

    px(img, 3, 6, CW[0])
    hspan(img, 4, 9, 6, W[5])
    hspan(img, 10, 11, 6, W[4])
    px(img, 12, 6, ST[2])

    px(img, 3, 7, CW[0])
    hspan(img, 4, 10, 7, W[6])  # front lid lip highlight
    px(img, 11, 7, W[4])
    px(img, 12, 7, ST[1])

    # Tank lid overhang shadow + chrome flush lever on left (x=1..2)
    px(img, 1, 8, ST[6])
    px(img, 2, 8, ST[4])
    px(img, 3, 8, CW[0])
    hspan(img, 4, 11, 8, W[2])
    px(img, 12, 8, ST[1])

    # Tank vertical front body (y=9..14)
    px(img, 2, 9, ST[2])
    for y in range(9, 14):
        px(img, 3, y, CW[0])
        hspan(img, 4, 6, y, W[5])
        hspan(img, 7, 9, y, W[4])
        hspan(img, 10, 11, y, W[2] if y >= 12 else W[3])
        px(img, 12, y, ST[1])
        if y >= 10:
            px(img, 13, y, KU[1])

    px(img, 4, 14, CW[0])
    hspan(img, 5, 10, 14, W[2])
    px(img, 11, 14, ST[1])
    hspan(img, 12, 13, 14, KU[1])

    # Seat hinge bridge (y=15)
    px(img, 4, 15, CW[0])
    px(img, 5, 15, ST[4])
    hspan(img, 6, 9, 15, W[3])
    px(img, 10, 15, ST[3])
    px(img, 11, 15, ST[1])
    px(img, 12, 15, KU[1])

    # Closed Oval Toilet Lid — Large 3/4 Top Plane (y=16..23, curved south arc)
    px(img, 3, 16, CW[0])
    hspan(img, 4, 10, 16, W[5])
    px(img, 11, 16, W[4])
    px(img, 12, 16, ST[1])

    for y in range(17, 22):
        px(img, 2, y, CW[0])
        if y <= 19:
            hspan(img, 3, 8, y, W[6])
            hspan(img, 9, 10, y, W[5])
            hspan(img, 11, 12, y, W[4])
        else:
            px(img, 3, y, W[5])
            hspan(img, 4, 8, y, W[6] if y == 20 else W[5])
            hspan(img, 9, 11, y, W[4])
            px(img, 12, y, W[3])
        px(img, 13, y, ST[1])
        if y >= 20:
            px(img, 14, y, KU[1])

    # Curved oval lid front arc (y=22..24) so lid curves naturally rather than a flat bar
    px(img, 3, 22, CW[0])
    px(img, 4, 22, W[6])
    hspan(img, 5, 9, 22, W[5])
    hspan(img, 10, 11, 22, W[4])
    px(img, 12, 22, ST[1])
    hspan(img, 13, 14, 22, KU[1])

    px(img, 3, 23, ST[1])
    px(img, 4, 23, W[2])  # side lid seam rises at sides
    hspan(img, 5, 9, 23, W[6])  # front oval lid lip curves down at center
    px(img, 10, 23, W[4])
    px(img, 11, 23, W[1])
    px(img, 12, 23, ST[1])
    hspan(img, 13, 14, 23, KU[1])

    # y=24: curved lid-to-bowl shadow seam + smooth porcelain bowl curve
    px(img, 3, 24, ST[1])
    px(img, 4, 24, W[4])
    hspan(img, 5, 9, 24, W[1])  # curved center seam
    px(img, 10, 24, W[2])
    px(img, 11, 24, W[2])
    px(img, 12, 24, ST[1])
    hspan(img, 13, 14, 24, KU[1])

    # Smoothly Sculpted One-Piece Ceramic Bowl & Pedestal Base (y=25..30)
    px(img, 3, 25, CW[0])
    hspan(img, 4, 6, 25, W[4])
    hspan(img, 7, 9, 25, W[3])
    hspan(img, 10, 11, 25, W[2])
    px(img, 12, 25, ST[1])
    px(img, 13, 25, KU[1])

    px(img, 4, 26, ST[1])
    hspan(img, 5, 7, 26, W[4])
    hspan(img, 8, 9, 26, W[3])
    px(img, 10, 26, W[2])
    px(img, 11, 26, ST[1])
    hspan(img, 12, 13, 26, KU[1])

    px(img, 5, 27, ST[1])
    hspan(img, 6, 7, 27, W[4])
    hspan(img, 8, 9, 27, W[3])
    px(img, 10, 27, ST[1])
    hspan(img, 11, 13, 27, KU[1])

    px(img, 5, 28, ST[1])
    hspan(img, 6, 7, 28, W[4])
    px(img, 8, 28, W[3])
    px(img, 9, 28, ST[3])  # subtle bolt cap
    px(img, 10, 28, ST[1])
    hspan(img, 11, 13, 28, KU[1])

    px(img, 5, 29, ST[1])
    hspan(img, 6, 9, 29, W[2])
    px(img, 10, 29, ST[1])
    hspan(img, 11, 13, 29, KU[1])

    hspan(img, 6, 12, 30, KU[1])
    return img


# ---------------------------------------------------------------------------
# 4. mc-in-wardrobe (2x2 = 32x32) — 두 문짜리 나무 옷장(크라운 몰딩·루버 패널문·하단 서랍·조각 다리)
# ---------------------------------------------------------------------------
def build_wardrobe() -> Image.Image:
    img = new_canvas(2, 2)
    CH = PAL["cha"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    KU = PAL["kuro"]

    # Overhanging Crown Cornice & 6px 3/4 Wooden Top Plane (x=2..29, y=1..7)
    hspan(img, 3, 28, 1, DW[2])

    for y in range(2, 7):
        px(img, 2, y, DW[1])
        px(img, 29, y, DW[0])
        for x in range(3, 29):
            if y == 2:
                col = CH[7] if x < 19 else CH[6]
            elif y == 4:
                # Subtle natural plank seam across full width with staggered highlights
                col = CH[5] if x >= 11 else CH[6]
            elif y == 6:
                col = CH[6] if x < 22 else CH[5]
            else:
                col = CH[7] if (y == 3 and 4 <= x <= 14) else CH[6]
                if x >= 24:
                    col = CH[5]
            px(img, x, y, col)

    # Front crown bevel edge (y=7) + stepped cornice trim (y=8)
    px(img, 2, 7, DW[1])
    hspan(img, 3, 20, 7, CH[7])
    hspan(img, 21, 28, 7, CH[6])
    px(img, 29, 7, DW[0])

    px(img, 2, 8, DW[1])
    hspan(img, 3, 22, 8, CH[4])
    hspan(img, 23, 28, 8, CH[3])
    px(img, 29, 8, DW[0])

    # Recessed Cabinet Body (x=3..28, y=9..26) — 1px narrower than crown overhang
    px(img, 3, 9, DW[1])
    hspan(img, 4, 27, 9, DW[2])
    px(img, 28, 9, DW[0])
    px(img, 29, 9, KU[1])

    for y in range(10, 27):
        px(img, 3, y, DW[1])
        px(img, 4, y, CH[5])
        for x in range(5, 27):
            px(img, x, y, CH[5] if x < 16 else CH[4])
        px(img, 27, y, CH[3])
        px(img, 28, y, DW[0])
        if y >= 12:
            px(img, 29, y, KU[1])
        if y >= 18:
            px(img, 30, y, KU[1])

    # Center vertical door split (x=15..16, y=10..22)
    vspan(img, 15, 10, 22, DW[1])
    vspan(img, 16, 10, 22, CH[5])

    # Left Door (x=5..14, y=10..22) & Right Door (x=17..26, y=10..22)
    for dx0, dx1 in ((6, 13), (18, 25)):
        hspan(img, dx0, dx1, 11, CH[2])
        vspan(img, dx0, 11, 21, CH[2])
        hspan(img, dx0 + 1, dx1, 21, CH[6])
        vspan(img, dx1, 12, 21, CH[6])

        for py in range(12, 21):
            for px_i in range(dx0 + 1, dx1):
                base = CH[4] if (px_i % 3 == 0) else CH[5]
                if dx0 == 18 and px_i >= 22:
                    base = CH[3] if (px_i % 3 == 0) else CH[4]
                px(img, px_i, py, base)

        # Upper closet louver ventilation slats (y=13, 15)
        hspan(img, dx0 + 1, dx1 - 1, 13, DW[2])
        hspan(img, dx0 + 1, dx1 - 1, 14, CH[6] if dx0 == 6 else CH[5])
        hspan(img, dx0 + 1, dx1 - 1, 15, DW[2])

    # Door vertical metal/brass handles
    for hx in (13, 18):
        px(img, hx, 16, ST[6])
        px(img, hx, 17, CH[7])
        px(img, hx, 18, ST[4])
        px(img, hx, 19, DW[1])

    # Horizontal divider above bottom blanket drawer (y=23)
    hspan(img, 4, 27, 23, DW[2])

    # Bottom full-width recessed drawer (x=5..26, y=24..26)
    hspan(img, 5, 26, 24, CH[6])
    hspan(img, 5, 16, 25, CH[5])
    hspan(img, 17, 26, 25, CH[4])
    hspan(img, 5, 26, 26, CH[3])
    for px_pull in (9, 21):
        px(img, px_pull, 25, ST[6])
        px(img, px_pull + 1, 25, CH[7])
        px(img, px_pull + 1, 26, DW[1])

    # Stepped plinth base molding (y=27, x=2..29 matching crown silhouette)
    px(img, 2, 27, DW[1])
    hspan(img, 3, 18, 27, CH[6])
    hspan(img, 19, 28, 27, CH[4])
    px(img, 29, 27, DW[0])
    px(img, 30, 27, KU[1])

    # Carved legs (x=3..6 and x=25..28, y=28..30) + arched apron cutout & ground shadow
    for y in range(28, 31):
        px(img, 3, y, DW[1])
        px(img, 4, y, CH[5] if y < 30 else DW[1])
        px(img, 5, y, CH[4] if y < 30 else DW[1])
        px(img, 6, y, DW[1])
        px(img, 25, y, DW[1])
        px(img, 26, y, CH[4] if y < 30 else DW[0])
        px(img, 27, y, CH[3] if y < 30 else DW[0])
        px(img, 28, y, DW[0])
        hspan(img, 29, 30, y, KU[1])

    px(img, 7, 28, CH[3])
    px(img, 8, 28, DW[2])
    hspan(img, 9, 22, 28, KU[0])
    px(img, 23, 28, DW[2])
    px(img, 24, 28, CH[2])
    hspan(img, 7, 24, 29, KU[1])
    hspan(img, 5, 28, 30, KU[1])
    hspan(img, 3, 6, 30, DW[1])
    hspan(img, 25, 28, 30, DW[0])
    return img


# ---------------------------------------------------------------------------
# 5. mc-in-washing-machine (1x1 = 16x16) — 드럼 세탁기(윗면·조작 다이얼·원형 유리 드럼창)
# ---------------------------------------------------------------------------
def build_washing_machine() -> Image.Image:
    img = new_canvas(1, 1)
    W = PAL["white"]
    CW = PAL["coolwhite"]
    ST = PAL["steel"]
    GL = PAL["glass"]
    KU = PAL["kuro"]

    # 3/4 Top Lid / Worktop (y=1..5, 5px deep with chamfered back corners)
    hspan(img, 3, 12, 1, CW[0])

    px(img, 2, 2, CW[0])
    hspan(img, 3, 10, 2, W[6])
    hspan(img, 11, 12, 2, W[5])
    px(img, 13, 2, CW[0])

    for y in (3, 4):
        px(img, 2, y, CW[0])
        px(img, 3, y, W[6])
        hspan(img, 4, 11, y, W[5])
        px(img, 12, y, W[4])
        px(img, 13, y, ST[1] if y == 4 else CW[0])

    px(img, 2, 5, CW[0])
    hspan(img, 3, 10, 5, W[6])
    hspan(img, 11, 12, 5, W[4])
    px(img, 13, 5, ST[1])

    # Control Panel Fascia (y=6..7): detergent drawer + chrome dial + cyan LED
    px(img, 2, 6, CW[0])
    hspan(img, 3, 5, 6, W[4])
    px(img, 6, 6, W[1])
    px(img, 7, 6, ST[6])
    px(img, 8, 6, ST[3])
    px(img, 9, 6, W[4])
    px(img, 10, 6, GL[1])
    px(img, 11, 6, GL[5])
    px(img, 12, 6, W[3])
    px(img, 13, 6, ST[1])

    px(img, 2, 7, CW[0])
    hspan(img, 3, 5, 7, W[1])
    hspan(img, 6, 12, 7, W[2])
    px(img, 13, 7, ST[1])

    # Front Cabinet Body (y=8..14)
    for y in range(8, 15):
        px(img, 2, y, CW[0] if y < 13 else ST[1])
        hspan(img, 3, 6, y, W[5])
        hspan(img, 7, 10, y, W[4])
        hspan(img, 11, 12, y, W[3])
        px(img, 13, y, ST[1])
        if y >= 10:
            px(img, 14, y, KU[1])

    # Protruding Round Chrome & Glass Porthole Drum Door (x=4..11, y=8..13)
    px(img, 6, 8, ST[6])
    px(img, 7, 8, ST[6])
    px(img, 8, 8, ST[5])
    px(img, 9, 8, ST[4])

    px(img, 5, 9, ST[6])
    px(img, 10, 9, ST[3])

    px(img, 4, 10, ST[5])
    px(img, 11, 10, ST[5])
    px(img, 4, 11, ST[4])
    px(img, 11, 11, ST[2])

    px(img, 5, 12, ST[4])
    px(img, 10, 12, ST[2])

    px(img, 6, 13, ST[3])
    px(img, 7, 13, ST[2])
    px(img, 8, 13, ST[2])
    px(img, 9, 13, ST[1])

    glass_map = {
        (6, 9): GL[5],  (7, 9): GL[2],  (8, 9): GL[1],  (9, 9): GL[1],
        (5, 10): GL[6], (6, 10): GL[2], (7, 10): GL[5], (8, 10): W[6],  (9, 10): GL[2], (10, 10): GL[1],
        (5, 11): GL[3], (6, 11): GL[5], (7, 11): GL[4], (8, 11): GL[5], (9, 11): GL[3], (10, 11): GL[2],
        (6, 12): GL[4], (7, 12): GL[3], (8, 12): GL[4], (9, 12): GL[2],
    }
    for (gx, gy), gc in glass_map.items():
        px(img, gx, gy, gc)

    hspan(img, 3, 10, 14, W[2])
    px(img, 11, 14, W[1])
    px(img, 12, 14, W[2])

    hspan(img, 3, 4, 15, ST[0])
    hspan(img, 5, 10, 15, KU[1])
    hspan(img, 11, 12, 15, ST[0])
    hspan(img, 13, 14, 15, KU[1])
    return img


# ---------------------------------------------------------------------------
# 6. mc-planter (2x1 = 32x16) — 콘크리트 화분대(꽃·관목)
# ---------------------------------------------------------------------------
def build_planter() -> Image.Image:
    img = new_canvas(2, 1)
    CN = PAL["concrete"]
    SL = PAL["soil"]
    FO = PAL["foliage"]
    GR = PAL["green"]
    PK = PAL["pink"]
    OR = PAL["orange"]
    W = PAL["white"]
    KU = PAL["kuro"]

    # Concrete trough coping rim (x=2..29, y=5..9) — 3/4 top rim + dark soil bed
    for y in range(5, 9):
        px(img, 2, y, CN[0])
        px(img, 3, y, CN[6] if y < 8 else CN[5])
        px(img, 4, y, CN[5])
        px(img, 27, y, CN[4])
        px(img, 28, y, CN[3])
        px(img, 29, y, CN[0])

    for y in range(5, 8):
        for x in range(5, 27):
            px(img, x, y, SL[1] if (x + y) % 2 == 0 else SL[2])

    # Front concrete coping lip (y=8..9, x=2..29)
    px(img, 2, 8, CN[0])
    hspan(img, 3, 18, 8, CN[6])
    hspan(img, 19, 28, 8, CN[5])
    px(img, 29, 8, CN[0])

    px(img, 2, 9, CN[0])
    hspan(img, 3, 18, 9, CN[4])
    hspan(img, 19, 28, 9, CN[3])
    px(img, 29, 9, CN[0])

    # Stepped-in lower concrete trough body (x=3..28, y=10..13)
    px(img, 3, 10, CN[0])
    hspan(img, 4, 27, 10, CN[1])
    px(img, 28, 10, CN[0])
    px(img, 29, 10, KU[1])

    for y in range(11, 14):
        px(img, 3, y, CN[0])
        for x in range(4, 28):
            if x in (11, 20):
                col = CN[1]
            elif y == 13:
                col = CN[2] if x < 18 else CN[1]
            elif x < 11:
                col = CN[5] if y == 11 else CN[4]
            elif x < 20:
                col = CN[4] if y == 11 else CN[3]
            else:
                col = CN[3] if y == 11 else CN[2]
            px(img, x, y, col)
        px(img, 28, y, CN[0])
        hspan(img, 29, 30, y, KU[1])

    # Concrete plinth block feet (y=14) + recessed center shadow & ground shadow (y=15)
    hspan(img, 4, 8, 14, CN[1])
    px(img, 4, 14, CN[0])
    px(img, 8, 14, CN[0])
    hspan(img, 9, 22, 14, KU[1])
    hspan(img, 23, 27, 14, CN[1])
    px(img, 23, 14, CN[0])
    px(img, 27, 14, CN[0])
    hspan(img, 28, 30, 14, KU[1])
    hspan(img, 5, 29, 15, KU[1])

    # Lush sculpted campus shrubs & flower clusters rising above & spilling over lip
    mounds = [
        (8.0, 4.5, 4.5, 3.9),
        (15.8, 4.0, 5.2, 4.1),
        (23.2, 4.5, 4.5, 3.9),
    ]
    for y in range(1, 10):
        for x in range(4, 28):
            best = 99.0
            local_dx = 0.0
            local_dy = 0.0
            for cx, cy, rx, ry in mounds:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < best:
                    best = d
                    local_dx = (x - cx) / rx
                    local_dy = (y - cy) / ry
            notch = 0.14 * (((x * 7 + y * 13) % 5) - 2)
            if best + notch <= 0.94:
                if y >= 8 and not (7 <= x <= 10 or 20 <= x <= 23):
                    continue
                if y >= 7 or (best + notch > 0.78 and y >= 6):
                    col = FO[1] if y >= 8 else FO[2]
                elif local_dx + local_dy < -0.42:
                    col = GR[5] if (x + y) % 3 == 0 else FO[6]
                elif local_dx + local_dy < 0.08:
                    col = GR[4] if (x * 3 + y) % 2 == 0 else FO[5]
                elif local_dx + local_dy < 0.48:
                    col = FO[4]
                else:
                    col = FO[3]
                px(img, x, y, col)

    # Trailing leaf tips & cast shadows onto concrete coping
    for sx in (8, 9, 21, 22):
        px(img, sx, 8, FO[4])
        px(img, sx, 9, FO[2])
        px(img, sx + 1, 10, CN[0])

    pink_blooms = [
        (6, 3, PK[5]), (7, 3, PK[4]), (6, 4, PK[3]),
        (9, 5, PK[5]), (10, 5, PK[4]), (9, 6, PK[3]),
        (22, 3, PK[5]), (23, 3, PK[4]), (23, 4, PK[3]),
        (25, 5, PK[5]), (24, 6, PK[4]),
    ]
    gold_blooms = [
        (14, 2, OR[5]), (15, 2, OR[4]), (14, 3, OR[3]),
        (17, 4, W[6]), (18, 4, OR[5]), (17, 5, OR[4]),
        (12, 4, OR[5]), (13, 5, OR[4]),
    ]
    for bx, by, bc in pink_blooms + gold_blooms:
        px(img, bx, by, bc)

    return img


# ---------------------------------------------------------------------------
# 7. mc-planter-round (1x1 = 16x16) — 둥근 테라코타 화분(3/4 타원 곡선 테두리 + 꽃)
# ---------------------------------------------------------------------------
def build_planter_round() -> Image.Image:
    img = new_canvas(1, 1)
    AK = PAL["aka"]
    SL = PAL["soil"]
    FO = PAL["foliage"]
    GR = PAL["green"]
    PK = PAL["pink"]
    OR = PAL["orange"]
    W = PAL["white"]
    KU = PAL["kuro"]

    # Elliptical ground contact shadow (y=13..15)
    hspan(img, 11, 13, 13, KU[1])
    hspan(img, 5, 13, 14, KU[1])
    hspan(img, 6, 11, 15, KU[1])

    # Tapered Conical Terracotta Body with Curved U-Arc Bottom & Under-Rim Shadow
    # y=14: curved bottom center (x=6..9)
    px(img, 5, 14, AK[1])
    hspan(img, 6, 7, 14, AK[4])
    px(img, 8, 14, AK[3])
    px(img, 9, 14, AK[2])
    px(img, 10, 14, AK[1])

    # y=13: curved lower body (x=4..11)
    px(img, 4, 13, AK[1])
    px(img, 5, 13, AK[5])
    hspan(img, 6, 7, 13, AK[4])
    hspan(img, 8, 9, 13, AK[3])
    px(img, 10, 13, AK[2])
    px(img, 11, 13, AK[1])

    # y=11..12: cylindrical terracotta wall (x=3..12)
    for y in (11, 12):
        px(img, 3, y, AK[1])
        px(img, 4, y, AK[6])
        hspan(img, 5, 7, y, AK[5])
        hspan(img, 8, 9, y, AK[4])
        px(img, 10, y, AK[3])
        px(img, 11, y, AK[2])
        px(img, 12, y, AK[1])
        if y == 12:
            px(img, 13, y, KU[1])

    # y=10: curved under-rim collar shadow following the elliptical lip!
    px(img, 3, 10, AK[1])
    px(img, 4, 10, AK[5])  # side already below shadow
    px(img, 5, 10, AK[3])
    hspan(img, 6, 9, 10, AK[2])  # deep shadow directly under center-front rim dip
    px(img, 10, 10, AK[2])
    px(img, 11, 10, AK[2])
    px(img, 12, 10, AK[1])

    # True 3/4 Elliptical Terracotta Rim + Dark Potting Soil Bowl (y=5..9, x=2..13)
    # Notice how the front rim curves DOWNWARD from y=7 at sides (x=3,12) -> y=8 (x=4..5, 10..11) -> y=8..9 at center (x=5..10)!
    # y=5..6: back/side rim & dark soil visible around plant base
    px(img, 3, 5, AK[1])
    px(img, 12, 5, AK[1])

    px(img, 2, 6, AK[1])
    px(img, 3, 6, AK[6])
    hspan(img, 4, 11, 6, SL[1])
    px(img, 12, 6, AK[4])
    px(img, 13, 6, AK[1])

    # y=7: side rim curves forward + dark soil in center
    px(img, 2, 7, AK[1])
    px(img, 3, 7, AK[7])  # left curved rim highlight
    px(img, 4, 7, AK[6])
    hspan(img, 5, 10, 7, SL[1])  # dark soil visible behind curved front rim!
    px(img, 11, 7, AK[4])
    px(img, 12, 7, AK[3])
    px(img, 13, 7, AK[1])

    # y=8: curved front elliptical lip
    px(img, 2, 8, AK[1])
    px(img, 3, 8, AK[4])  # outer left collar underside
    px(img, 4, 8, AK[7])
    hspan(img, 5, 8, 8, AK[7])  # center-left sunlit front rim arc
    hspan(img, 9, 10, 8, AK[6])
    px(img, 11, 8, AK[5])
    px(img, 12, 8, AK[2])
    px(img, 13, 8, AK[1])

    # y=9: lower edge of curved front rolled lip dipping at x=5..10
    px(img, 3, 9, AK[1])
    px(img, 4, 9, AK[3])
    hspan(img, 5, 8, 9, AK[5])
    hspan(img, 9, 10, 9, AK[4])
    px(img, 11, 9, AK[2])
    px(img, 12, 9, AK[1])

    # Lush Flowering Bouquet rising organically from the dark soil (y=1..7)
    foliage_rows = {
        1: [(6, GR[5]), (7, FO[6]), (9, FO[5])],
        2: [(4, FO[5]), (5, GR[5]), (6, PK[5]), (7, PK[4]), (8, FO[5]), (9, FO[6]), (10, FO[4])],
        3: [(3, FO[4]), (4, FO[6]), (5, PK[4]), (6, PK[3]), (7, GR[4]), (8, FO[5]), (9, W[6]), (10, OR[5]), (11, FO[3])],
        4: [(3, FO[3]), (4, GR[4]), (5, FO[5]), (6, FO[6]), (7, GR[4]), (8, FO[4]), (9, OR[4]), (10, FO[4]), (11, FO[2]), (12, FO[1])],
        5: [(4, FO[2]), (5, FO[4]), (6, FO[5]), (7, PK[5]), (8, PK[4]), (9, FO[3]), (10, FO[2]), (11, FO[1])],
        6: [(5, FO[2]), (6, FO[3]), (7, PK[3]), (8, FO[3]), (9, FO[1]), (10, FO[1])],
        7: [(6, FO[1]), (8, FO[1])],  # leaves tuck into dark soil at y=7 while soil stays visible at x=5,7,9,10!
    }
    for fy, pts in foliage_rows.items():
        for fx, fc in pts:
            px(img, fx, fy, fc)

    return img


# ---------------------------------------------------------------------------
# 8. mc-shrub (1x1 = 16x16) — 둥근 회양목(비정렬 교차 다층 잎 클러스터 관목)
# ---------------------------------------------------------------------------
def build_shrub() -> Image.Image:
    img = new_canvas(1, 1)
    FO = PAL["foliage"]
    GR = PAL["green"]
    WD = PAL["wood"]
    KU = PAL["kuro"]

    # Ground contact shadow & woody base stem (y=13..14)
    hspan(img, 4, 13, 13, KU[1])
    hspan(img, 5, 12, 14, KU[1])
    px(img, 7, 13, WD[3])
    px(img, 8, 13, WD[1])

    # Staggered organic leaf clusters (brick-staggered tufts, zero vertical striping!)
    cmap = {
        "0": FO[0],
        "1": FO[1],
        "2": FO[2],
        "3": FO[3],
        "4": FO[4],
        "5": FO[5],
        "6": FO[6],
        "g": GR[4],
        "G": GR[5],
    }
    rows = [
        "................",  # 0
        ".....35653......",  # 1
        "...35G6g5542....",  # 2
        "..36G65446g53...",  # 3
        "..4g54235G6541..",  # 4  staggered upper-left & upper-right tufts
        ".25G6544g653321.",  # 5  center-left sunlit tuft
        ".36g53245542430.",  # 6
        ".2443245g542320.",  # 7  center-front overlapping tuft
        ".135g4345431220.",  # 8
        "..2454223322310.",  # 9
        "..1233212321210.",  # 10
        "...01221121100..",  # 11
        "....01100110....",  # 12
    ]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in cmap:
                px(img, x, y, cmap[ch])
    return img


# ---------------------------------------------------------------------------
# 9. mc-tree-cherry (2x3 = 32x48) — 벚나무(봄 꽃, 유기적 다층 벚꽃 수관 + 갈라진 줄기 + 낙화)
# ---------------------------------------------------------------------------
def build_tree_cherry() -> Image.Image:
    img = new_canvas(2, 3)
    PK = PAL["pink"]
    W = PAL["white"]
    FO = PAL["foliage"]
    WD = PAL["wood"]
    DW = PAL["darkwood"]
    BR = PAL["brick"]
    KU = PAL["kuro"]
    PV = PAL["pavement"]

    # 1) Scalloped opaque ground shadow ellipse (y=41..46, x=5..27)
    for y in range(41, 47):
        for x in range(5, 28):
            d = ((x - 16.2) / 10.8) ** 2 + ((y - 43.7) / 2.7) ** 2
            jag = 0.12 * (((x * 5 + y * 3) % 3) - 1)
            if d + jag <= 0.95:
                px(img, x, y, KU[1] if d < 0.72 else PV[0])

    # 2) Cherry tree trunk, flared roots & forked upper limbs (y=27..45)
    hspan(img, 11, 20, 44, DW[1])
    hspan(img, 12, 15, 44, WD[3])
    hspan(img, 16, 18, 44, WD[2])
    px(img, 10, 45, DW[1])
    hspan(img, 11, 14, 45, WD[2])
    hspan(img, 16, 19, 45, DW[1])

    for y in range(32, 44):
        shift = 0 if y < 38 else (1 if y > 41 else 0)
        x0 = 13 - (1 if y >= 42 else 0)
        x1 = 18 + shift
        px(img, x0, y, DW[1])
        px(img, x0 + 1, y, WD[4] if y % 3 != 0 else BR[2])
        px(img, x0 + 2, y, WD[3] if y % 4 != 1 else DW[2])
        for mx in range(x0 + 3, x1):
            px(img, mx, y, WD[2] if (mx + y) % 4 != 0 else BR[1])
        px(img, x1, y, DW[0])

    for step in range(6):
        ly = 32 - step
        lx = 13 - (step // 2)
        hspan(img, lx, lx + 2, ly, DW[1])
        px(img, lx + 1, ly, WD[3] if step < 3 else WD[2])
        rx = 16 + ((step + 1) // 2)
        hspan(img, rx, rx + 2, ly, DW[0])
        px(img, rx, ly, WD[2] if step < 3 else WD[1])

    # 3) Unified Multi-Cluster Sakura Canopy (keyaki-style interlocking tufts, no dark bubble rings!)
    boughs = [
        # (cx, cy, rx, ry, tier_bias, is_outer_under)
        (15.5, 25.8, 8.0, 5.2, -0.52, True),   # deep under-canopy shadow bough
        (6.5,  21.5, 5.8, 5.2, -0.14, True),   # lower-left drooping sakura bough
        (24.8, 22.0, 5.8, 5.2, -0.28, True),   # lower-right sakura bough
        (23.0, 13.2, 6.6, 5.8, -0.04, False),  # upper-right bough
        (8.2,  12.2, 6.8, 5.8, +0.18, False),  # upper-left sunlit bough
        (16.0, 7.4,  7.0, 5.4, +0.24, False),  # top crown lobe
        (14.8, 16.2, 7.6, 5.8, +0.16, False),  # front-center blossom mass
    ]

    for cx, cy, rx, ry, bias, is_under in boughs:
        y_min = max(1, int(cy - ry - 2))
        y_max = min(33, int(cy + ry + 2))
        x_min = max(1, int(cx - rx - 2))
        x_max = min(30, int(cx + rx + 2))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d = nx * nx + ny * ny
                cluster_wave = 0.14 * (((x // 2) * 7 + (y // 2) * 11) % 3 - 1) + 0.06 * ((x + y) % 2)
                if d + cluster_wave > 1.0:
                    continue

                cx2, cy2 = x // 2, y // 2
                tuft = ((cx2 * 5 + cy2 * 9) % 4) * 0.09
                # Global + local directional upper-left light so boughs fuse organically
                global_lit = -0.35 * ((x - 15.5) / 14.0) - 0.55 * ((y - 16.5) / 14.0)
                local_lit = -0.45 * nx - 0.60 * ny
                lit = 0.45 * global_lit + 0.55 * local_lit + bias + tuft

                # Soft crevice separation: upper/mid boughs use soft PK[2]/PK[3] valleys, not black/dark rings!
                if d + cluster_wave > 0.85 and (ny > 0.30 or nx > 0.45):
                    if is_under or y >= 26 or x >= 27:
                        col = PK[0] if ny > 0.55 else PK[1]
                    else:
                        col = PK[2] if (cx2 + cy2) % 2 == 0 else PK[3]
                elif lit > 0.66:
                    col = W[6] if (x + y) % 3 != 0 else PK[5]
                elif lit > 0.34:
                    col = PK[5]
                elif lit > 0.05:
                    col = PK[4]
                elif lit > -0.24:
                    col = PK[3]
                elif lit > -0.52:
                    col = PK[2]
                else:
                    col = PK[1] if y < 28 else PK[0]

                px(img, x, y, col)

    # Hand-sculpted 2-3px sakura petal tufts bridging bough seams for natural airy texture
    petal_tufts = [
        (11, 9, W[6]), (12, 9, PK[5]), (11, 10, PK[5]),
        (18, 11, PK[5]), (19, 11, PK[4]), (18, 12, PK[4]),
        (9, 17, PK[5]), (10, 17, PK[4]), (9, 18, PK[3]),
        (19, 19, PK[4]), (20, 19, PK[3]), (20, 20, PK[2]),
        (13, 22, PK[4]), (14, 22, PK[3]), (15, 23, PK[2]),
    ]
    for tx, ty, tc in petal_tufts:
        px(img, tx, ty, tc)

    # Fresh spring leaf accents at outer branch notches
    spring_leaves = [
        (4, 17, FO[5]), (5, 18, FO[4]),
        (26, 17, FO[4]), (27, 18, FO[3]),
        (11, 25, FO[4]), (20, 9, FO[5]),
    ]
    for lx, ly, lc in spring_leaves:
        px(img, lx, ly, lc)

    # Fallen sakura petals on and around ground shadow
    fallen_petals = [
        (7, 43, PK[5]), (8, 43, PK[4]),
        (22, 44, PK[5]), (25, 42, PK[4]),
        (10, 45, PK[4]), (20, 46, PK[5]),
    ]
    for fx, fy, fc in fallen_petals:
        px(img, fx, fy, fc)

    return img


# ---------------------------------------------------------------------------
# 10. mc-tree-ginkgo (2x3 = 32x48) — 은행나무(가을 노랑, 풍성한 화염형 황금 수관 + 갈라진 가지 + 낙엽)
# ---------------------------------------------------------------------------
def build_tree_ginkgo() -> Image.Image:
    img = new_canvas(2, 3)
    OR = PAL["orange"]  # true warm amber-gold ramp (#4a2028 .. #f6cc7c)
    CH = PAL["cha"]     # warm ochre-gold (#24142a .. #e8c890)
    AK = PAL["aka"]     # bright warm gold (#f0cc9c at idx 7)
    WD = PAL["wood"]
    DW = PAL["darkwood"]
    KU = PAL["kuro"]
    PV = PAL["pavement"]

    # 1) Ground shadow ellipse (y=41..46, x=6..26)
    for y in range(41, 47):
        for x in range(6, 27):
            d = ((x - 16.0) / 9.8) ** 2 + ((y - 43.8) / 2.6) ** 2
            jag = 0.12 * (((x * 3 + y * 5) % 3) - 1)
            if d + jag <= 0.95:
                px(img, x, y, KU[1] if d < 0.72 else PV[0])

    # 2) Straight Furrowed Ginkgo Trunk, Ascending Fork & Root Buttresses (y=29..45)
    hspan(img, 11, 20, 44, DW[1])
    hspan(img, 12, 15, 44, WD[4])
    hspan(img, 16, 18, 44, WD[2])
    hspan(img, 11, 14, 45, WD[3])
    hspan(img, 16, 19, 45, DW[1])

    for y in range(31, 44):
        x0 = 13 - (1 if y >= 42 else 0)
        x1 = 18 + (1 if y >= 42 else 0)
        px(img, x0, y, DW[1])
        px(img, x0 + 1, y, WD[5])
        px(img, x0 + 2, y, WD[3] if y % 4 != 0 else WD[4])
        px(img, x0 + 3, y, WD[4] if y % 3 != 0 else WD[2])
        for mx in range(x0 + 4, x1):
            px(img, mx, y, WD[2])
        px(img, x1, y, WD[0])

    # Steep ascending ginkgo branches under crown (y=28..31)
    for step in range(4):
        ly = 31 - step
        hspan(img, 12 - step // 2, 14, ly, DW[1])
        px(img, 13 - step // 2, ly, WD[3])
        hspan(img, 17, 19 + step // 2, ly, WD[0])
        px(img, 18, ly, WD[2])

    # 3) Fuller Flame-Oval / Ascending Avenue Ginkgo Crown (y=1..32, x=3..28)
    # Taller & more upright flame silhouette than cherry, with seamless overlapping golden fan clusters!
    ginkgo_boughs = [
        # (cx, cy, rx, ry, bias, is_under)
        (15.5, 26.5, 7.6, 4.8, -0.52, True),   # deep under-crown shadow tier
        (7.8,  23.2, 5.6, 5.0, -0.10, True),   # lower-left flared fan bough
        (23.6, 23.6, 5.6, 5.0, -0.26, True),   # lower-right flared fan bough
        (21.5, 15.2, 5.8, 5.4, -0.06, False),  # mid-right ascending fan bough
        (9.6,  14.8, 6.0, 5.4, +0.18, False),  # mid-left sunlit ascending fan bough
        (19.5, 9.2,  5.0, 4.8, +0.06, False),  # upper-right shoulder bough (fills pinecone pinch!)
        (11.8, 8.8,  5.2, 4.8, +0.22, False),  # upper-left sunlit shoulder bough
        (15.5, 5.2,  4.8, 4.4, +0.26, False),  # tall flame crown peak (y=1..9)
        (15.2, 17.8, 6.8, 5.6, +0.16, False),  # central sunlit golden fan mass
    ]

    for cx, cy, rx, ry, bias, is_under in ginkgo_boughs:
        y_min = max(1, int(cy - ry - 2))
        y_max = min(33, int(cy + ry + 2))
        x_min = max(2, int(cx - rx - 2))
        x_max = min(29, int(cx + rx + 2))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                taper_nx = nx * (1.0 + 0.10 * max(0.0, -ny))
                d = taper_nx * taper_nx + ny * ny
                fan_jag = 0.14 * (((x * 3 + (y // 2) * 7) % 3) - 1)
                if d + fan_jag > 1.0:
                    continue

                tx, ty = x // 2, y // 2
                tuft = ((tx * 7 + ty * 5) % 4) * 0.09
                global_lit = -0.35 * ((x - 15.5) / 13.0) - 0.55 * ((y - 16.5) / 14.5)
                local_lit = -0.45 * nx - 0.60 * ny
                lit = 0.45 * global_lit + 0.55 * local_lit + bias + tuft

                # Soft amber-ochre internal valleys (OR[2]/OR[3]), deep OR[0]/OR[1] only on outer/under shadow!
                if d + fan_jag > 0.85 and (ny > 0.30 or nx > 0.45):
                    if is_under or y >= 26 or x >= 26:
                        col = OR[0] if ny > 0.55 else OR[1]
                    else:
                        col = OR[2] if (tx + ty) % 2 == 0 else OR[3]
                elif lit > 0.64:
                    col = OR[5] if (x + y) % 3 != 0 else AK[7]
                elif lit > 0.32:
                    col = OR[4] if (x + ty) % 3 != 0 else CH[7]
                elif lit > 0.03:
                    col = OR[4] if (tx + ty) % 2 == 0 else CH[6]
                elif lit > -0.25:
                    col = OR[3]
                elif lit > -0.52:
                    col = OR[2]
                else:
                    col = OR[1] if y < 28 else OR[0]

                px(img, x, y, col)

    # Hand-sculpted upward golden fan-leaf clusters bridging across tiers
    fan_bridges = [
        (13, 8, OR[5]), (14, 8, AK[7]), (14, 9, OR[4]),
        (17, 10, OR[4]), (18, 10, CH[6]), (17, 11, OR[3]),
        (11, 13, OR[5]), (12, 13, OR[4]), (11, 14, OR[4]),
        (19, 14, OR[4]), (20, 15, OR[3]),
        (10, 20, OR[4]), (11, 20, OR[3]), (10, 21, OR[2]),
        (19, 21, OR[3]), (20, 22, OR[2]),
    ]
    for bx, by, bc in fan_bridges:
        px(img, bx, by, bc)

    # Fallen golden ginkgo fan-leaves scattered around trunk base
    fallen_ginkgo = [
        (8, 43, OR[5]), (9, 44, OR[4]),
        (21, 44, OR[5]), (22, 44, OR[3]),
        (13, 46, OR[4]), (18, 45, OR[5]),
        (24, 42, OR[4]),
    ]
    for gx, gy, gc in fallen_ginkgo:
        px(img, gx, gy, gc)

    return img


BUILDERS = {
    "mc-in-toilet-handwash": (1, 1, build_toilet_handwash),
    "mc-in-toilet-paper": (1, 1, build_toilet_paper),
    "mc-in-toilet": (1, 2, build_toilet),
    "mc-in-wardrobe": (2, 2, build_wardrobe),
    "mc-in-washing-machine": (1, 1, build_washing_machine),
    "mc-planter": (2, 1, build_planter),
    "mc-planter-round": (1, 1, build_planter_round),
    "mc-shrub": (1, 1, build_shrub),
    "mc-tree-cherry": (2, 3, build_tree_cherry),
    "mc-tree-ginkgo": (2, 3, build_tree_ginkgo),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (wt, ht, fn) in BUILDERS.items():
        img = fn()
        assert img.size == (wt * 16, ht * 16), f"{item_id}: bad size {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
