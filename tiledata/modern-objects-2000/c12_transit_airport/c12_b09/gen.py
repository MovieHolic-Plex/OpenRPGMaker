#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 - Batch c12_b09
(주차타워·충전소·주유소·교통관제 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
 binary alpha (0 or 255), zero pure black (#000000 = 0px),
 strict Form-Class A / B / C 3/4 orthographic perspective.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


# ---------------------------------------------------------------------------
# Pixel Canvas Helpers
# ---------------------------------------------------------------------------
def new_canvas(tw: int, th: int) -> Image.Image:
    return Image.new("RGBA", (tw * 16, th * 16), TRANSPARENT)


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def frame(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    hline(img, x0, x1, y0, col)
    hline(img, x0, x1, y1, col)
    vline(img, x0, y0, y1, col)
    vline(img, x1, y0, y1, col)


DIGITS_3X5: dict[str, list[str]] = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "8": ["111", "101", "111", "101", "111"],
}


def draw_glyph(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    col: tuple[int, int, int, int],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "1":
                px(img, x0 + dx, y0 + dy, col)


def draw_digits(
    img: Image.Image,
    x0: int,
    y0: int,
    text: str,
    col: tuple[int, int, int, int],
    spacing: int = 1,
) -> None:
    cx = x0
    for ch in text:
        g = DIGITS_3X5[ch]
        draw_glyph(img, cx, y0, g, col)
        cx += len(g[0]) + spacing


def ground_shadow(img: Image.Image, x0: int, y0: int, x1: int, y1: int) -> None:
    """Opaque top-left-lit ground contact shadow (fable-city asphalt[1])."""
    rect(img, x0, y0, x1, y1, R["asphalt"][1])
    px(img, x0, y1, TRANSPARENT)
    px(img, x1, y0, TRANSPARENT)


# ---------------------------------------------------------------------------
# 1. mo2k-c12-parking-pay-ksk (2x3 = 32x48, Class B)
# Bright blue-and-yellow underground parking garage automated fee-payment kiosk
# with license-plate screen and receipt slot
# ---------------------------------------------------------------------------
def make_parking_pay_ksk() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48

    # Ground contact shadow (bottom-right)
    ground_shadow(img, 5, 43, 29, 46)

    # Heavy steel plinth base (x=3..27, y=42..45)
    frame(img, 3, 42, 27, 45, R["kuro"][0])
    hline(img, 4, 26, 42, R["steel"][4])
    rect(img, 4, 43, 26, 44, R["kuro"][2])
    rect(img, 5, 43, 8, 44, R["yellow"][4])
    rect(img, 22, 43, 25, 44, R["yellow"][3])

    # Main vertical cabinet silhouette (x=4..26, y=3..41) - strictly vertical sides
    vline(img, 4, 4, 41, R["blue"][0])
    vline(img, 26, 4, 41, R["navy"][0])
    hline(img, 5, 25, 3, R["blue"][1])

    # Class B upper canopy top deck (6px deep: y=4..9)
    rect(img, 5, 4, 25, 8, R["blue"][3])
    rect(img, 5, 4, 17, 6, R["blue"][4])  # top-left warm light
    rect(img, 22, 4, 25, 8, R["blue"][2])  # right shade
    hline(img, 8, 22, 6, R["blue"][2])  # top inspection seam
    # Top status beacon strip
    rect(img, 11, 4, 19, 5, R["yellow"][2])
    hline(img, 12, 18, 4, R["yellow"][5])
    hline(img, 12, 18, 5, R["yellow"][4])

    # 1px crisp front canopy lip (bright yellow) + header sign fascia (y=9..15)
    hline(img, 5, 19, 9, R["yellow"][5])
    hline(img, 20, 25, 9, R["yellow"][4])
    rect(img, 5, 10, 25, 15, R["yellow"][4])
    rect(img, 22, 10, 25, 15, R["yellow"][3])

    # Blue 'P' emblem square on left (x=5..10, y=10..15) + dark 'PAY' signboard (x=11..24, y=10..15)
    rect(img, 5, 10, 10, 15, R["blue"][3])
    vline(img, 10, 10, 15, R["blue"][1])
    draw_glyph(img, 6, 11, ["111", "101", "111", "100"], R["white"][6])

    # Dark navy sign fascia with 1px inner margin so 'PAY' letters read crisply!
    rect(img, 11, 10, 24, 15, R["navy"][0])
    draw_glyph(img, 12, 11, ["111", "101", "111", "100"], R["yellow"][5])  # P
    draw_glyph(img, 16, 11, ["010", "101", "111", "101"], R["white"][6])   # A
    draw_glyph(img, 20, 11, ["101", "101", "010", "010"], R["yellow"][4])  # Y

    # 1px canopy eave shadow overhanging recessed operator bay
    hline(img, 5, 25, 16, R["navy"][0])

    # Recessed payment bay (y=17..31)
    rect(img, 5, 17, 25, 31, R["kuro"][1])
    vline(img, 5, 17, 31, R["yellow"][4])
    vline(img, 25, 17, 31, R["yellow"][3])

    # Slim-bezel LCD License-Plate Touch Screen (x=7..17, y=18..29) - 1px slim bezel
    frame(img, 7, 18, 17, 29, R["steel"][3])
    rect(img, 8, 19, 16, 28, R["glass"][1])
    hline(img, 8, 16, 19, R["glass"][3])
    # Mini car silhouette & white license plate box on screen
    hline(img, 10, 14, 20, R["glass"][5])
    hline(img, 9, 15, 21, R["glass"][4])
    rect(img, 9, 23, 15, 25, R["white"][6])
    px(img, 9, 24, R["blue"][3])
    px(img, 11, 24, R["kuro"][0])
    px(img, 13, 24, R["kuro"][0])
    px(img, 14, 24, R["kuro"][0])
    # Screen touch buttons (Green PAY, Orange RECEIPT)
    rect(img, 9, 27, 12, 27, R["green"][4])
    rect(img, 14, 27, 15, 27, R["orange"][4])

    # Right payment module framed in bright yellow (x=19..24, y=18..30)
    rect(img, 19, 18, 24, 30, R["kuro"][2])
    hline(img, 19, 24, 18, R["yellow"][4])
    # Card reader slot + green LED
    hline(img, 20, 23, 19, R["green"][5])
    hline(img, 20, 23, 20, R["kuro"][0])
    # Bill insertion slot + yellow guide
    hline(img, 20, 23, 22, R["yellow"][4])
    hline(img, 20, 23, 23, R["kuro"][0])
    # QR / ticket barcode scanner window
    rect(img, 20, 25, 23, 27, R["glass"][0])
    px(img, 21, 26, R["red"][4])
    px(img, 22, 26, R["orange"][5])
    # Receipt printer slot
    hline(img, 20, 23, 29, R["kuro"][0])

    # Lower bright-blue vault cabinet (y=32..41, x=5..25)
    rect(img, 5, 32, 25, 41, R["blue"][3])
    rect(img, 5, 32, 8, 41, R["blue"][4])
    rect(img, 22, 32, 25, 41, R["blue"][2])
    hline(img, 5, 20, 32, R["blue"][5])
    rect(img, 5, 32, 6, 41, R["yellow"][4])

    # White paper receipt dispensing out of slot over mid-ledge
    rect(img, 21, 30, 22, 32, R["white"][6])
    px(img, 22, 32, R["white"][4])

    # Cashbox service vault door
    frame(img, 9, 34, 22, 40, R["blue"][1])
    hline(img, 10, 21, 34, R["blue"][4])
    px(img, 20, 37, R["steel"][6])
    px(img, 20, 38, R["kuro"][0])
    for ly in (36, 38):
        hline(img, 11, 16, ly, R["blue"][1])

    return img


# ---------------------------------------------------------------------------
# 2. mo2k-c12-ev-supercharger (2x3 = 32x48, Class A)
# Sleek white-and-crimson ultra-fast EV charging pillar with glowing cyan
# status bar and heavy holstered charge cable
# ---------------------------------------------------------------------------
def make_ev_supercharger() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48

    # Ground contact shadow
    ground_shadow(img, 6, 43, 29, 46)

    # Bolted concrete/steel charger island pad (x=4..27, y=42..45)
    frame(img, 4, 42, 27, 45, R["steel"][0])
    hline(img, 5, 26, 42, R["steel"][5])
    rect(img, 5, 43, 26, 44, R["steel"][2])
    px(img, 6, 43, R["steel"][6])
    px(img, 25, 43, R["steel"][5])

    # Strictly vertical Class A monolith (x=6..25, y=3..41) - ZERO side protrusion
    vline(img, 6, 4, 41, R["coolwhite"][1])
    vline(img, 25, 4, 41, R["coolwhite"][0])
    hline(img, 7, 24, 3, R["coolwhite"][1])

    # Class A 6px parallel 3/4 top deck (y=4..9)
    rect(img, 7, 4, 24, 8, R["white"][5])
    rect(img, 7, 4, 17, 6, R["white"][6])
    rect(img, 21, 4, 24, 8, R["coolwhite"][4])
    # Recessed crimson & glowing cyan top status gasket
    rect(img, 10, 5, 21, 7, R["red"][2])
    hline(img, 11, 20, 6, R["glass"][6])
    px(img, 11, 6, R["teal"][4])
    px(img, 20, 6, R["teal"][4])

    # 1px crisp front roof edge + 1px eave shadow
    hline(img, 7, 20, 9, R["white"][6])
    hline(img, 21, 24, 9, R["coolwhite"][5])
    hline(img, 7, 24, 10, R["coolwhite"][2])
    hline(img, 11, 20, 10, R["red"][1])

    # White aerodynamic left & right vertical frame pillars (y=11..41)
    vline(img, 7, 11, 41, R["white"][6])
    rect(img, 8, 11, 9, 41, R["white"][5])
    vline(img, 10, 11, 41, R["coolwhite"][3])

    vline(img, 21, 11, 41, R["white"][5])
    rect(img, 22, 11, 23, 41, R["coolwhite"][4])
    vline(img, 24, 11, 41, R["coolwhite"][2])

    # Upper white bridge fascia (x=11..20, y=11..15) + crimson lightning emblem + glowing cyan LED bar
    rect(img, 11, 11, 20, 15, R["white"][5])
    px(img, 16, 11, R["red"][3])
    hline(img, 14, 16, 12, R["red"][4])
    hline(img, 15, 17, 13, R["red"][3])
    # Glowing cyan status light bar across arch throat (y=14..15)
    hline(img, 9, 22, 14, R["glass"][5])
    hline(img, 11, 20, 14, R["glass"][6])
    hline(img, 9, 22, 15, R["teal"][4])

    # Recessed Deep-Crimson Supercharger Core (x=11..20, y=16..41)
    rect(img, 11, 16, 20, 41, R["red"][2])
    rect(img, 11, 16, 13, 41, R["red"][3])
    vline(img, 12, 16, 40, R["red"][4])
    vline(img, 20, 16, 41, R["red"][0])
    hline(img, 11, 20, 16, R["red"][0])
    hline(img, 11, 20, 40, R["white"][4])
    hline(img, 11, 20, 41, R["coolwhite"][3])

    # Vertical glowing cyan charge-progress LED strip on left inner edge
    vline(img, 11, 17, 36, R["teal"][4])
    vline(img, 11, 18, 30, R["glass"][6])

    # Sleek dark glass 350kW power display (x=13..19, y=18..24)
    rect(img, 13, 18, 19, 24, R["kuro"][0])
    hline(img, 14, 18, 19, R["glass"][5])
    hline(img, 14, 17, 20, R["green"][5])
    px(img, 14, 22, R["white"][6])
    px(img, 16, 22, R["white"][6])
    px(img, 17, 22, R["white"][6])
    px(img, 18, 22, R["teal"][5])

    # Center CCS2 heavy fast-charge holster dock (x=13..17, y=26..32)
    rect(img, 13, 26, 17, 32, R["kuro"][0])
    frame(img, 13, 26, 17, 32, R["red"][0])
    # Silver/white CCS2 connector gun holstered straight-on
    rect(img, 14, 27, 16, 31, R["steel"][5])
    vline(img, 14, 27, 31, R["white"][6])
    px(img, 15, 28, R["glass"][6])  # glowing cyan plug latch LED
    hline(img, 14, 16, 32, R["steel"][4])  # strain-relief collar

    # Heavy black HV DC cable emerging from upper-right gland & looping cleanly with clear red gap!
    px(img, 19, 25, R["steel"][5])  # upper cable gland
    vline(img, 19, 26, 37, R["kuro"][3])  # cable left highlight
    vline(img, 20, 26, 37, R["kuro"][0])  # cable dark core
    # Bottom U-bend loop (x=15..19, y=38..39) leaving x=17..18 red core visible inside loop!
    hline(img, 15, 19, 38, R["kuro"][3])
    hline(img, 15, 19, 39, R["kuro"][0])
    px(img, 19, 38, R["kuro"][1])
    # Upward segment into holstered gun (x=14..15, y=33..37)
    vline(img, 14, 33, 37, R["kuro"][3])
    vline(img, 15, 33, 37, R["kuro"][0])

    return img


# ---------------------------------------------------------------------------
# 3. mo2k-c12-ev-charger-dual (2x3 = 32x48, Class A)
# Modern mint-green and white dual-port public EV charger pedestal with
# coiled black cables and charging display
# ---------------------------------------------------------------------------
def make_ev_charger_dual() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48

    # Ground contact shadow
    ground_shadow(img, 6, 43, 29, 46)

    # Dark steel bollard base plate (x=4..27, y=42..45)
    frame(img, 4, 42, 27, 45, R["kuro"][0])
    hline(img, 5, 26, 42, R["steel"][4])
    rect(img, 5, 43, 26, 44, R["kuro"][2])
    px(img, 6, 43, R["steel"][5])
    px(img, 25, 43, R["steel"][5])

    # Strictly vertical Class A dual-port pedestal (x=5..26, y=4..41)
    vline(img, 5, 5, 41, R["teal"][0])
    vline(img, 26, 5, 41, R["teal"][0])
    hline(img, 6, 25, 4, R["teal"][1])

    # Class A 6px parallel 3/4 top deck (y=5..10, mint-green)
    rect(img, 6, 5, 25, 9, R["teal"][4])
    rect(img, 6, 5, 17, 7, R["teal"][5])
    rect(img, 22, 5, 25, 9, R["teal"][3])
    rect(img, 8, 6, 10, 7, R["green"][5])
    rect(img, 21, 6, 23, 7, R["glass"][6])

    # 1px crisp front edge + 1px under-lip shadow
    hline(img, 6, 19, 10, R["white"][6])
    hline(img, 20, 25, 10, R["teal"][5])
    hline(img, 6, 25, 11, R["teal"][1])

    # Mint-green header fascia (y=12..16) with crisp white "EV" badge
    rect(img, 6, 12, 25, 16, R["teal"][3])
    rect(img, 6, 12, 10, 16, R["teal"][4])
    rect(img, 22, 12, 25, 16, R["teal"][2])
    draw_glyph(img, 13, 13, ["111", "110", "111"], R["white"][6])
    draw_glyph(img, 17, 13, ["101", "101", "010"], R["white"][6])
    px(img, 8, 14, R["green"][5])
    px(img, 23, 14, R["glass"][6])

    # Clean white upper-mid body (y=17..27, x=6..25)
    rect(img, 6, 17, 25, 27, R["white"][5])
    rect(img, 6, 17, 8, 27, R["white"][6])
    rect(img, 23, 17, 25, 27, R["coolwhite"][3])
    hline(img, 6, 25, 17, R["coolwhite"][3])

    # Center dual-port LCD display (x=10..21, y=18..23)
    frame(img, 10, 18, 21, 23, R["steel"][2])
    rect(img, 11, 19, 20, 22, R["glass"][0])
    rect(img, 12, 20, 14, 21, R["green"][4])
    px(img, 12, 20, R["green"][5])
    vline(img, 15, 19, 22, R["glass"][2])
    rect(img, 17, 20, 19, 21, R["glass"][5])
    px(img, 17, 20, R["glass"][6])

    # RFID smart-card tap pad (x=13..18, y=25..26)
    rect(img, 13, 25, 18, 26, R["teal"][2])
    hline(img, 14, 17, 25, R["teal"][5])

    # Lower mint-green dual-holster & coiled-cable bay (y=28..41, x=6..25)
    hline(img, 6, 25, 28, R["teal"][5])
    rect(img, 6, 29, 25, 41, R["teal"][3])
    rect(img, 6, 29, 8, 41, R["teal"][4])
    rect(img, 23, 29, 25, 41, R["teal"][2])
    vline(img, 15, 29, 41, R["teal"][2])
    vline(img, 16, 29, 41, R["teal"][4])

    # Two symmetrical holsters + multi-strand coiled black cables (left x=7..13, right x=18..24)
    for hx in (7, 18):
        rect(img, hx + 1, 30, hx + 5, 33, R["kuro"][0])
        rect(img, hx + 2, 30, hx + 4, 32, R["white"][5])
        px(img, hx + 2, 30, R["white"][6])

        # Rounded 7x7 multi-turn black cable coil (y=34..40)
        rect(img, hx, 34, hx + 6, 40, R["kuro"][1])
        for cx_c, cy_c in ((hx, 34), (hx + 6, 34), (hx, 40), (hx + 6, 40)):
            px(img, cx_c, cy_c, R["teal"][3])
        # Double-strand specular highlights on cable turns
        hline(img, hx + 1, hx + 4, 34, R["kuro"][3])
        vline(img, hx, 35, 38, R["kuro"][3])
        hline(img, hx + 1, hx + 5, 40, R["kuro"][0])
        vline(img, hx + 6, 35, 39, R["kuro"][0])
        frame(img, hx + 1, 35, hx + 5, 39, R["kuro"][0])
        hline(img, hx + 2, hx + 4, 35, R["kuro"][2])
        hline(img, hx + 2, hx + 4, 39, R["kuro"][2])  # lower inner coil strand sheen
        rect(img, hx + 2, 36, hx + 4, 38, R["teal"][2])  # hollow mint center
        px(img, hx + 3, 34, R["steel"][5])  # chrome cable saddle hook

    return img


# ---------------------------------------------------------------------------
# 4. mo2k-c12-gas-pump-modern (2x3 = 32x48, Class A)
# Crisp red-and-yellow modern self-serve fuel dispenser pump with digital
# price LEDs, card reader, and dual hoses
# ---------------------------------------------------------------------------
def make_gas_pump_modern() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48

    # Ground contact shadow
    ground_shadow(img, 5, 43, 30, 46)

    # Raised concrete pump island curb (x=3..28, y=42..45)
    frame(img, 3, 42, 28, 45, R["concrete"][0])
    hline(img, 4, 27, 42, R["concrete"][5])
    rect(img, 4, 43, 27, 44, R["concrete"][3])
    rect(img, 4, 43, 6, 44, R["yellow"][4])
    rect(img, 25, 43, 27, 44, R["yellow"][3])

    # Strictly vertical Class A dispenser housing (x=4..27, y=3..41)
    vline(img, 4, 4, 41, R["red"][0])
    vline(img, 27, 4, 41, R["red"][0])
    hline(img, 5, 26, 3, R["red"][1])

    # Class A 6px parallel 3/4 top canopy deck (y=4..9, vibrant red)
    rect(img, 5, 4, 26, 8, R["red"][3])
    rect(img, 5, 4, 17, 6, R["red"][4])
    hline(img, 6, 15, 4, R["red"][5])
    rect(img, 23, 4, 26, 8, R["red"][2])
    hline(img, 8, 23, 6, R["red"][2])

    # 1px crisp bright yellow-orange front canopy lip + 1px eave shadow
    hline(img, 5, 19, 9, R["yellow"][5])
    hline(img, 20, 26, 9, R["yellow"][4])
    hline(img, 5, 26, 10, R["red"][0])

    # Yellow brand header fascia (y=11..14) with red emblem stripe
    rect(img, 5, 11, 26, 14, R["yellow"][4])
    rect(img, 5, 11, 14, 12, R["yellow"][5])
    rect(img, 23, 11, 26, 14, R["yellow"][3])
    rect(img, 8, 12, 23, 13, R["red"][3])
    hline(img, 10, 14, 12, R["white"][6])
    hline(img, 17, 21, 12, R["yellow"][5])

    # Mid dispenser console (y=15..27) framed by red side pillars
    rect(img, 5, 15, 6, 27, R["red"][4])
    rect(img, 25, 15, 26, 27, R["red"][2])
    rect(img, 7, 15, 24, 27, R["kuro"][1])
    hline(img, 7, 24, 15, R["kuro"][0])

    # Digital price & liter LED display (x=8..16, y=16..23)
    rect(img, 8, 16, 16, 23, R["kuro"][0])
    # Crisp 2px-tall micro-digits: top row amber price ('1 6 8'), bottom row green liters ('4 5')
    for dx in (9, 11, 12, 14, 15):
        px(img, dx, 17, R["yellow"][5])
        px(img, dx, 18, R["yellow"][4])
    px(img, 11, 18, R["yellow"][5])
    for dx in (10, 11, 13, 14, 15):
        px(img, dx, 20, R["green"][5])
        px(img, dx, 21, R["green"][4])
    px(img, 13, 22, R["white"][6])  # decimal dot

    # Fuel grade octane selector pads (y=24..26): Yellow Gasoline & Green Diesel
    rect(img, 8, 24, 11, 26, R["yellow"][4])
    hline(img, 8, 11, 24, R["yellow"][5])
    rect(img, 13, 24, 16, 26, R["green"][3])
    hline(img, 13, 16, 24, R["green"][4])

    # Self-serve card reader, pin keypad & receipt slot (x=18..23, y=16..26)
    rect(img, 18, 16, 23, 26, R["steel"][2])
    rect(img, 19, 17, 22, 18, R["blue"][3])
    hline(img, 19, 22, 18, R["kuro"][0])
    px(img, 22, 17, R["green"][5])
    for ky in (20, 22):
        for kx in (19, 21, 22):
            px(img, kx, ky, R["steel"][6])
    hline(img, 19, 22, 24, R["kuro"][0])
    rect(img, 20, 25, 21, 26, R["white"][6])

    # Lower pump cabinet & dual holstered fuel nozzles + hoses (y=28..41, x=5..26)
    hline(img, 5, 26, 28, R["red"][5])
    rect(img, 5, 29, 26, 41, R["red"][3])
    rect(img, 5, 29, 7, 41, R["red"][4])
    rect(img, 24, 29, 26, 41, R["red"][2])

    # Center brushed stainless scuff panel (x=12..19, y=30..40)
    frame(img, 12, 30, 19, 40, R["red"][1])
    rect(img, 13, 31, 18, 39, R["steel"][4])
    vline(img, 13, 31, 39, R["steel"][5])
    rect(img, 14, 33, 17, 35, R["yellow"][4])
    px(img, 15, 34, R["red"][3])
    px(img, 16, 34, R["kuro"][0])

    # Left Fuel Nozzle (Yellow Gasoline handle) + swivel coupling + looping black hose
    rect(img, 6, 29, 10, 34, R["kuro"][0])
    rect(img, 7, 29, 9, 30, R["steel"][5])
    rect(img, 7, 31, 9, 33, R["yellow"][4])
    vline(img, 7, 31, 33, R["yellow"][5])
    px(img, 9, 34, R["steel"][5])  # chrome hose swivel coupling
    vline(img, 6, 29, 39, R["kuro"][3])
    vline(img, 7, 35, 39, R["kuro"][0])
    hline(img, 7, 9, 40, R["kuro"][0])
    hline(img, 7, 9, 39, R["kuro"][3])
    vline(img, 9, 35, 39, R["kuro"][2])
    vline(img, 10, 35, 39, R["kuro"][0])

    # Right Fuel Nozzle (Green Diesel handle) + swivel coupling + looping black hose
    rect(img, 21, 29, 25, 34, R["kuro"][0])
    rect(img, 22, 29, 24, 30, R["steel"][5])
    rect(img, 22, 31, 24, 33, R["green"][4])
    vline(img, 22, 31, 33, R["green"][5])
    px(img, 22, 34, R["steel"][5])  # chrome hose swivel coupling
    vline(img, 21, 35, 39, R["kuro"][3])
    vline(img, 22, 35, 39, R["kuro"][0])
    hline(img, 22, 24, 40, R["kuro"][0])
    hline(img, 22, 24, 39, R["kuro"][3])
    vline(img, 24, 35, 39, R["kuro"][2])
    vline(img, 25, 29, 39, R["kuro"][0])

    return img


# ---------------------------------------------------------------------------
# 5. mo2k-c12-carwash-arch-aut (4x3 = 64x48, Class C)
# Colorful blue-and-yellow automatic drive-through car-wash gantry frame
# with chunky spinning foam brushes and spray bar
# ---------------------------------------------------------------------------
def make_carwash_arch_aut() -> Image.Image:
    img = new_canvas(4, 3)  # 64x48 - open drive-through center bay!

    # Ground contact shadows under left and right gantry legs/brushes
    ground_shadow(img, 4, 43, 24, 46)
    ground_shadow(img, 41, 43, 61, 46)

    # Left & Right bolted steel gantry base shoes
    frame(img, 3, 42, 13, 45, R["steel"][0])
    hline(img, 4, 12, 42, R["steel"][5])
    rect(img, 4, 43, 12, 44, R["steel"][3])

    frame(img, 50, 42, 60, 45, R["steel"][0])
    hline(img, 51, 59, 42, R["steel"][5])
    rect(img, 51, 43, 59, 44, R["steel"][3])

    # Yellow tire-guide safety rails flanking the drive-through lane
    for gx0, gx1 in ((14, 21), (42, 49)):
        hline(img, gx0, gx1, 42, R["yellow"][5])
        hline(img, gx0, gx1, 43, R["yellow"][4])
        hline(img, gx0, gx1, 44, R["yellow"][1])

    # Left & Right Vertical Gantry Columns (x=4..12 and x=51..59, y=15..41)
    vline(img, 4, 15, 41, R["blue"][0])
    vline(img, 12, 15, 41, R["blue"][0])
    rect(img, 5, 15, 9, 41, R["blue"][3])
    vline(img, 5, 15, 41, R["blue"][4])
    rect(img, 10, 15, 11, 41, R["yellow"][4])
    for hy in range(17, 40, 4):
        rect(img, 10, hy, 11, hy + 1, R["kuro"][1])
    rect(img, 6, 28, 8, 32, R["steel"][4])
    rect(img, 6, 29, 8, 30, R["red"][4])
    px(img, 7, 29, R["red"][5])

    vline(img, 51, 15, 41, R["blue"][0])
    vline(img, 59, 15, 41, R["navy"][0])
    rect(img, 54, 15, 58, 41, R["blue"][2])
    vline(img, 54, 15, 41, R["blue"][3])
    rect(img, 52, 15, 53, 41, R["yellow"][3])
    for hy in range(17, 40, 4):
        rect(img, 52, hy, 53, hy + 1, R["kuro"][1])
    rect(img, 55, 28, 57, 32, R["kuro"][1])
    px(img, 56, 29, R["green"][5])
    px(img, 56, 31, R["yellow"][4])

    # Upper Gantry Bridge Beam (x=3..60, y=2..14)
    vline(img, 3, 3, 14, R["yellow"][1])
    vline(img, 60, 3, 14, R["yellow"][1])
    hline(img, 4, 10, 2, R["yellow"][1])
    hline(img, 11, 52, 2, R["blue"][1])
    hline(img, 53, 59, 2, R["yellow"][1])

    # 5px 3/4 Top Deck of Gantry Bridge (y=3..7)
    rect(img, 4, 3, 10, 7, R["yellow"][4])
    rect(img, 4, 3, 8, 5, R["yellow"][5])
    rect(img, 53, 3, 59, 7, R["yellow"][3])
    rect(img, 53, 3, 56, 5, R["yellow"][4])
    rect(img, 11, 3, 52, 7, R["blue"][3])
    rect(img, 11, 3, 35, 5, R["blue"][4])
    hline(img, 13, 50, 4, R["steel"][6])
    hline(img, 13, 50, 5, R["steel"][3])
    for cx in range(16, 49, 8):
        rect(img, cx, 4, cx + 1, 6, R["steel"][1])

    # 1px crisp front bridge lip (y=8) + 1px under-lip shadow (y=9)
    hline(img, 4, 10, 8, R["yellow"][5])
    hline(img, 11, 52, 8, R["blue"][5])
    hline(img, 53, 59, 8, R["yellow"][4])
    hline(img, 4, 59, 9, R["navy"][0])

    # Bridge Front Fascia (y=10..14)
    rect(img, 4, 10, 10, 14, R["yellow"][4])
    rect(img, 53, 10, 59, 14, R["yellow"][3])
    for d in range(0, 5):
        px(img, 5 + d, 10 + d, R["kuro"][1])
        px(img, 6 + d, 10 + d, R["kuro"][1])
        px(img, 58 - d, 10 + d, R["kuro"][1])
        px(img, 57 - d, 10 + d, R["kuro"][1])

    rect(img, 11, 10, 52, 14, R["blue"][3])
    hline(img, 11, 52, 14, R["blue"][1])
    hline(img, 13, 23, 11, R["yellow"][5])
    hline(img, 13, 23, 12, R["white"][6])
    hline(img, 40, 50, 11, R["yellow"][4])
    hline(img, 40, 50, 12, R["white"][5])

    # Center drive-through LED signal box (x=25..38, y=10..14): Green GO Arrow + Red/Amber lamps
    frame(img, 25, 10, 38, 14, R["steel"][3])
    rect(img, 26, 11, 37, 13, R["kuro"][0])
    hline(img, 28, 30, 11, R["green"][5])
    hline(img, 27, 31, 12, R["green"][5])
    px(img, 29, 13, R["green"][4])
    rect(img, 33, 11, 34, 12, R["red"][4])
    rect(img, 35, 11, 36, 12, R["yellow"][5])

    # Overhead Stainless Water/Foam Spray Bar (x=13..50, y=15..16)
    hline(img, 13, 50, 15, R["steel"][5])
    hline(img, 13, 50, 16, R["steel"][2])
    for nx in (19, 25, 29, 34, 38, 44):
        px(img, nx, 16, R["yellow"][5])
        px(img, nx, 17, R["glass"][6])

    # Top Horizontal Spinning Roof Foam Brush (x=16..47, y=17..22)
    vline(img, 15, 15, 20, R["steel"][4])
    vline(img, 48, 15, 20, R["steel"][3])
    for bx in range(16, 48):
        band_is_yellow = ((bx - 16) // 4) % 2 == 1
        ramp = R["yellow"] if band_is_yellow else R["blue"]
        notch = (bx % 2 == 0)
        y_top = 17 if notch else 18
        y_bot = 22 if notch else 21
        px(img, bx, y_top, ramp[5])
        px(img, bx, 18, ramp[5])
        px(img, bx, 19, ramp[4])
        px(img, bx, 20, ramp[3])
        px(img, bx, 21, ramp[2])
        if y_bot == 22:
            px(img, bx, 22, ramp[1])

    # Active water/foam mist droplets spraying into center wash bay from top & side jets
    for mx, my, mcol in (
        (26, 23, R["glass"][6]),
        (28, 25, R["white"][6]),
        (31, 24, R["glass"][5]),
        (35, 23, R["white"][6]),
        (37, 25, R["glass"][6]),
        (24, 29, R["glass"][6]),
        (25, 30, R["white"][6]),
        (24, 36, R["glass"][5]),
        (39, 29, R["glass"][6]),
        (38, 30, R["white"][6]),
        (39, 36, R["glass"][5]),
    ):
        px(img, mx, my, mcol)

    # Left & Right Chunky Vertical Spinning Side Foam Brushes
    for cx in (18, 45):
        vline(img, cx, 19, 21, R["steel"][5])
        vline(img, cx, 41, 43, R["steel"][3])

        # 3/4 elliptical top bristle cap (y=21..22)
        hline(img, cx - 3, cx + 3, 21, R["yellow"][5])
        hline(img, cx - 4, cx + 4, 22, R["yellow"][4])
        rect(img, cx - 1, 21, cx + 1, 22, R["steel"][5])

        # Cylindrical feathered bristle body (y=23..41)
        for by in range(23, 42):
            band_is_yellow = ((by - 23) // 4) % 2 == 0
            ramp = R["yellow"] if band_is_yellow else R["blue"]
            half_w = 5 if (by % 2 == 0 and 24 <= by <= 40) else 4
            for dx in range(-half_w, half_w + 1):
                if dx <= -4:
                    col = ramp[3]
                elif dx in (-3, -2):
                    col = ramp[5]
                elif dx in (-1, 0, 1):
                    col = ramp[4]
                elif dx in (2, 3):
                    col = ramp[2]
                else:
                    col = ramp[1]
                px(img, cx + dx, by, col)

        for sx, sy, scol in (
            (cx - 2, 25, R["white"][6]),
            (cx + 1, 28, R["glass"][6]),
            (cx - 3, 32, R["white"][6]),
            (cx + 2, 35, R["glass"][5]),
            (cx - 1, 39, R["white"][6]),
        ):
            px(img, sx, sy, scol)

    return img


# ---------------------------------------------------------------------------
# 6. mo2k-c12-tire-air-pump-gs (2x3 = 32x48, Class A)
# Self-serve gas-station car-care pillar with coiled yellow air hose,
# digital PSI readout, and coin vacuum hose
# ---------------------------------------------------------------------------
def make_tire_air_pump_gs() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48

    # Ground contact shadow
    ground_shadow(img, 5, 43, 29, 46)

    # Concrete service pad (x=3..28, y=42..45)
    frame(img, 3, 42, 28, 45, R["concrete"][0])
    hline(img, 4, 27, 42, R["concrete"][5])
    rect(img, 4, 43, 27, 44, R["concrete"][3])

    # Strictly vertical Class A stainless car-care cabinet (x=5..26, y=4..41)
    vline(img, 5, 5, 41, R["steel"][0])
    vline(img, 26, 5, 41, R["steel"][0])
    hline(img, 6, 25, 4, R["steel"][1])

    # Class A 6px parallel 3/4 top deck (y=5..10)
    rect(img, 6, 5, 25, 9, R["steel"][4])
    rect(img, 6, 5, 16, 7, R["steel"][5])
    hline(img, 6, 14, 5, R["steel"][6])
    rect(img, 22, 5, 25, 9, R["steel"][3])
    rect(img, 7, 6, 13, 7, R["orange"][4])
    hline(img, 8, 12, 6, R["orange"][5])
    rect(img, 17, 6, 23, 8, R["blue"][3])
    hline(img, 18, 22, 6, R["blue"][5])

    # 1px crisp front steel lip + 1px eave shadow
    hline(img, 6, 18, 10, R["steel"][6])
    hline(img, 19, 25, 10, R["steel"][5])
    hline(img, 6, 25, 11, R["steel"][1])

    # Split color-coded header fascia (y=12..16): Left Orange AIR, Right Blue VAC
    rect(img, 6, 12, 15, 16, R["orange"][3])
    hline(img, 6, 14, 12, R["orange"][4])
    # Crisp 2x3 micro "AIR" with 1px top/bottom margin (y=13..15)
    draw_glyph(img, 7, 13, ["11", "11", "10"], R["white"][6])   # A/air glyph
    px(img, 8, 15, R["white"][6])
    px(img, 7, 14, R["white"][5])
    vline(img, 10, 13, 15, R["white"][6])                       # I
    draw_glyph(img, 12, 13, ["11", "10", "10"], R["white"][6])  # R
    px(img, 13, 15, R["white"][6])

    rect(img, 16, 12, 25, 16, R["blue"][3])
    hline(img, 16, 24, 12, R["blue"][4])
    # Crisp micro "VAC" (y=13..15)
    draw_glyph(img, 17, 13, ["101", "101", "010"], R["white"][6])  # V
    vline(img, 21, 13, 15, R["white"][6])                          # A/I
    draw_glyph(img, 23, 13, ["11", "10", "11"], R["white"][6])     # C

    # Brushed stainless dual cabinet face (y=17..41, x=6..25)
    rect(img, 6, 17, 15, 41, R["steel"][4])
    vline(img, 6, 17, 41, R["steel"][5])
    vline(img, 15, 17, 41, R["steel"][1])
    rect(img, 16, 17, 25, 41, R["steel"][3])
    vline(img, 16, 17, 41, R["steel"][4])
    vline(img, 25, 17, 41, R["steel"][2])
    hline(img, 6, 25, 17, R["steel"][2])

    # --- Left Bay: Digital PSI Readout ('36') + Sculpted 3-Loop Spiral Yellow Air Hose ---
    frame(img, 7, 18, 14, 24, R["steel"][2])
    rect(img, 8, 19, 13, 23, R["kuro"][0])
    draw_glyph(img, 8, 19, ["11", "01", "11", "01"], R["green"][5])
    draw_glyph(img, 11, 19, ["11", "10", "11", "11"], R["green"][5])
    px(img, 8, 25, R["yellow"][5])
    px(img, 9, 25, R["yellow"][4])
    px(img, 12, 25, R["orange"][4])
    px(img, 13, 25, R["orange"][3])

    # Chrome hose hanger hook (x=10, y=27..28)
    rect(img, 10, 27, 11, 28, R["steel"][6])
    # Sculpted 3 overlapping rounded spiral loops of bright yellow air hose (y=28..39)
    for loop_i, ly in enumerate((28, 31, 34)):
        ox = 7 if (loop_i % 2 == 0) else 8
        # Outer 6x5 rounded yellow ring
        hline(img, ox + 1, ox + 4, ly, R["yellow"][5])
        vline(img, ox, ly + 1, ly + 3, R["yellow"][5])
        vline(img, ox + 5, ly + 1, ly + 3, R["yellow"][3])
        hline(img, ox + 1, ox + 4, ly + 4, R["yellow"][2])
        px(img, ox + 1, ly + 1, R["yellow"][4])
        px(img, ox + 4, ly + 1, R["yellow"][4])
        # Dark gap / shadow under top arc so each spiral coil separates clearly!
        hline(img, ox + 2, ox + 3, ly + 1, R["steel"][2])
        hline(img, ox + 2, ox + 3, ly + 2, R["steel"][3])
    # Brass tire-valve inflator chuck hanging from last yellow coil
    px(img, 13, 38, R["yellow"][4])
    px(img, 13, 39, R["steel"][6])
    px(img, 13, 40, R["yellow"][2])

    # --- Right Bay: Coin Acceptor + Dust Canister + Ribbed Vacuum Hose & Nozzle ---
    rect(img, 17, 18, 21, 23, R["steel"][2])
    px(img, 18, 19, R["green"][5])
    vline(img, 20, 19, 20, R["kuro"][0])
    px(img, 18, 22, R["orange"][4])

    frame(img, 17, 25, 21, 34, R["steel"][2])
    for ly in (27, 29, 31):
        hline(img, 18, 20, ly, R["steel"][1])

    rect(img, 22, 20, 24, 22, R["blue"][3])
    px(img, 22, 20, R["blue"][5])

    for hy in range(23, 39):
        c_hi = R["kuro"][3] if (hy % 2 == 0) else R["kuro"][1]
        c_lo = R["kuro"][1] if (hy % 2 == 0) else R["kuro"][0]
        px(img, 23, hy, c_hi)
        px(img, 24, hy, c_lo)
    hline(img, 19, 23, 39, R["kuro"][2])
    hline(img, 19, 23, 40, R["kuro"][0])
    rect(img, 18, 35, 20, 38, R["orange"][4])
    vline(img, 18, 35, 38, R["orange"][5])
    hline(img, 18, 20, 35, R["yellow"][5])

    return img


# ---------------------------------------------------------------------------
# 7. mo2k-c12-parking-sign-full (1x3 = 16x48, Class B)
# Bold blue 'P' parking entrance beacon pole glowing bright green
# 'OPEN 42' LED matrix readout
# ---------------------------------------------------------------------------
def make_parking_sign_full() -> Image.Image:
    img = new_canvas(1, 3)  # 16x48

    # Ground contact shadow
    ground_shadow(img, 4, 44, 15, 46)

    # Top glowing blue/cyan entrance beacon strobe dome (x=6..9, y=1..2)
    hline(img, 6, 9, 1, R["glass"][6])
    hline(img, 6, 9, 2, R["blue"][4])
    px(img, 7, 1, R["white"][6])

    # Totem sign cabinet (x=1..14, y=3..36) - Class B slim 2px top cap + 1px front rim
    hline(img, 2, 13, 3, R["steel"][2])
    hline(img, 2, 13, 4, R["steel"][5])
    hline(img, 1, 14, 5, R["steel"][6])
    px(img, 1, 5, R["steel"][2])
    px(img, 14, 5, R["steel"][1])

    vline(img, 1, 6, 36, R["blue"][0])
    vline(img, 14, 6, 36, R["navy"][0])

    # Upper Bold Blue 'P' Backlit Lightbox (x=2..13, y=6..16)
    frame(img, 2, 6, 13, 16, R["white"][6])
    vline(img, 13, 6, 16, R["coolwhite"][4])
    hline(img, 2, 13, 16, R["coolwhite"][4])
    rect(img, 3, 7, 12, 15, R["blue"][3])
    rect(img, 3, 7, 8, 10, R["blue"][4])

    # Bold 2px-stem crisp white 'P' centered at x=5..10, y=8..14
    rect(img, 6, 9, 7, 14, R["blue"][1])
    rect(img, 8, 9, 10, 12, R["blue"][1])
    rect(img, 5, 8, 6, 14, R["white"][6])
    hline(img, 7, 9, 8, R["white"][6])
    hline(img, 7, 9, 11, R["white"][6])
    vline(img, 10, 9, 10, R["white"][6])
    px(img, 9, 9, R["white"][5])
    px(img, 9, 10, R["white"][5])

    # Middle divider bezel
    hline(img, 2, 13, 17, R["steel"][3])

    # Lower Pitch-Dark LED Matrix Board (x=2..13 = 12px wide, y=18..35)
    rect(img, 2, 18, 13, 35, R["kuro"][0])
    hline(img, 2, 13, 36, R["steel"][1])

    # Row 1 (y=19..23): Crisp legible green LED 'OPEN' across 12px (x=2..13)!
    # Layout: O(2..4=3px), P(6..8=3px), E(9..10? wait: 2+1+2+1+2+1+3=12px!)
    # Check 12px exact fit with 1px gap between every letter:
    # O(2..3, 2x5? Better: O=2..4(3px), gap 5, P=6..7(2px), gap 8, E=9..10(2px), gap 11, N=12..13(2px)?
    # Even better: if LED window spans x=1..14 (14px) inside x=0..15 slim 1px dark frame at y=18..35:
    # O(1..3=3px) + gap(4) + P(5..7=3px) + gap(8) + E(9..10=2px) + gap(11) + N(12..14=3px) = 14px!
    # Every single letter has a true hollow counter and 1px black separation!
    vline(img, 0, 18, 35, R["kuro"][1])
    vline(img, 15, 18, 35, R["kuro"][0])
    hline(img, 1, 14, 17, R["steel"][3])
    hline(img, 1, 14, 36, R["steel"][1])
    rect(img, 1, 18, 14, 35, R["kuro"][0])

    rect(img, 1, 19, 14, 23, R["green"][0])
    draw_glyph(img, 1, 19, ["111", "101", "101", "101", "111"], R["green"][5])   # O
    draw_glyph(img, 5, 19, ["111", "101", "111", "100", "100"], R["green"][5])   # P
    draw_glyph(img, 9, 19, ["11", "10", "11", "10", "11"], R["green"][5])        # E
    draw_glyph(img, 12, 19, ["101", "111", "111", "101", "101"], R["green"][5])  # N
    px(img, 13, 20, R["green"][4])
    px(img, 13, 21, R["green"][4])

    hline(img, 1, 14, 24, R["kuro"][1])

    # Row 2 (y=25..30): Bold glowing bright-green LED digits '42' centered at x=4..11
    rect(img, 3, 25, 12, 30, R["green"][0])
    draw_digits(img, 4, 25, "42", R["green"][5], spacing=2)
    px(img, 4, 27, R["foliage"][6])
    px(img, 5, 27, R["foliage"][6])
    px(img, 9, 25, R["foliage"][6])
    px(img, 10, 27, R["foliage"][6])

    # Row 3 (y=32..34): Glowing amber/yellow entrance arrow ('->')
    hline(img, 5, 10, 33, R["yellow"][5])
    px(img, 9, 32, R["yellow"][4])
    px(img, 9, 34, R["yellow"][4])

    # Brushed steel support post (x=5..10, y=37..42)
    vline(img, 5, 37, 42, R["steel"][0])
    vline(img, 6, 37, 42, R["steel"][5])
    rect(img, 7, 37, 8, 42, R["steel"][4])
    vline(img, 9, 37, 42, R["steel"][2])
    vline(img, 10, 37, 42, R["steel"][0])

    # Bolted concrete/steel plinth base (x=2..13, y=42..45)
    frame(img, 2, 42, 13, 45, R["concrete"][0])
    hline(img, 3, 12, 42, R["concrete"][5])
    hline(img, 3, 12, 43, R["concrete"][4])
    hline(img, 3, 12, 44, R["concrete"][2])
    px(img, 3, 44, R["yellow"][4])
    px(img, 4, 44, R["yellow"][4])
    px(img, 11, 44, R["yellow"][3])
    px(img, 12, 44, R["yellow"][3])

    return img


# ---------------------------------------------------------------------------
# 8. mo2k-c12-wheel-stopper-2 (3x1 = 48x16, Class A)
# Pair of yellow-and-black striped rubber parking wheel chock blocks with
# reflective strips
# ---------------------------------------------------------------------------
def make_wheel_stopper_2() -> Image.Image:
    img = new_canvas(3, 1)  # 48x16

    for x0 in (2, 25):
        x1 = x0 + 20

        # Opaque ground contact shadow (bottom-right)
        hline(img, x0 + 1, x1 + 1, 14, R["asphalt"][0])
        vline(img, x1 + 1, 6, 13, R["asphalt"][1])

        # Strictly vertical left & right end walls (Class A: NO trapezoid!)
        vline(img, x0, 4, 13, R["kuro"][0])
        vline(img, x1, 4, 13, R["kuro"][0])
        hline(img, x0 + 1, x1 - 1, 3, R["kuro"][0])
        hline(img, x0 + 1, x1 - 1, 13, R["kuro"][0])

        # Class A 5px parallel 3/4 top deck (y=4..8)
        rect(img, x0 + 1, 4, x1 - 1, 8, R["kuro"][2])
        hline(img, x0 + 1, x1 - 1, 4, R["kuro"][3])
        hline(img, x0 + 1, x1 - 1, 8, R["kuro"][1])

        # 1px crisp front bevel edge (y=9) + front vertical face (y=10..12)
        hline(img, x0 + 1, x1 - 1, 9, R["kuro"][3])
        rect(img, x0 + 1, 10, x1 - 1, 12, R["kuro"][1])

        # 3 high-visibility yellow hazard reflective stripe bands wrapping over top & front
        for s_off in (3, 9, 15):
            sx0 = x0 + s_off
            sx1 = sx0 + 2
            hline(img, sx0, sx1, 3, R["yellow"][1])
            rect(img, sx0, 4, sx1, 8, R["yellow"][4])
            hline(img, sx0, sx1, 4, R["yellow"][5])
            hline(img, sx0, sx1, 9, R["yellow"][5])
            hline(img, sx0, sx1, 10, R["yellow"][4])
            hline(img, sx0, sx1, 11, R["yellow"][3])
            hline(img, sx0, sx1, 12, R["orange"][4])
            hline(img, sx0, sx1, 13, R["yellow"][0])

        # Recessed anchor-bolt sockets on top deck ends
        for bx in (x0 + 1, x1 - 1):
            px(img, bx, 6, R["kuro"][0])
            px(img, bx, 7, R["steel"][5])

    return img


# ---------------------------------------------------------------------------
# 9. mo2k-c12-traffic-control-d (4x3 = 64x48, Class B)
# Municipal traffic-management control wall showing live glowing highway
# congestion lines (green/amber/red) and road cams
# ---------------------------------------------------------------------------
def make_traffic_control_d() -> Image.Image:
    img = new_canvas(4, 3)  # 64x48

    # Ground contact shadow
    ground_shadow(img, 4, 44, 62, 47)

    # --- Upper Slim-Bezel Video Display Wall (x=3..60, y=2..31, Class B slim 2px top housing) ---
    hline(img, 4, 59, 2, R["steel"][1])
    hline(img, 4, 59, 3, R["steel"][4])
    hline(img, 3, 60, 4, R["steel"][6])
    px(img, 3, 4, R["steel"][2])
    px(img, 60, 4, R["steel"][1])
    vline(img, 3, 5, 31, R["steel"][2])
    vline(img, 60, 5, 31, R["kuro"][0])

    rect(img, 4, 5, 59, 31, R["kuro"][0])

    # Top ITS header telemetry bar (x=5..58, y=5..7)
    rect(img, 5, 5, 58, 7, R["navy"][1])
    rect(img, 6, 6, 11, 6, R["glass"][5])
    px(img, 8, 6, R["navy"][1])
    px(img, 28, 6, R["green"][5])
    px(img, 31, 6, R["yellow"][5])
    px(img, 34, 6, R["red"][4])
    hline(img, 50, 57, 6, R["yellow"][4])
    px(img, 53, 6, R["navy"][1])

    # Bezel grid lines separating Left Cams (5..16), Center GIS Map (18..45), Right Cams (47..58)
    vline(img, 17, 8, 30, R["kuro"][2])
    vline(img, 46, 8, 30, R["kuro"][2])
    hline(img, 5, 16, 19, R["kuro"][2])
    hline(img, 47, 58, 19, R["kuro"][2])

    # --- Cam 1 (top-left: x=5..16, y=9..18): Highway Tunnel Portal CCTV ---
    rect(img, 5, 9, 16, 18, R["asphalt"][2])
    rect(img, 5, 9, 16, 12, R["stone"][2])
    rect(img, 7, 11, 14, 14, R["kuro"][0])
    hline(img, 8, 13, 10, R["stone"][4])
    vline(img, 10, 14, 18, R["yellow"][3])
    px(img, 8, 16, R["white"][6])
    px(img, 9, 16, R["white"][6])
    px(img, 12, 15, R["red"][4])
    px(img, 13, 15, R["red"][4])
    px(img, 6, 10, R["green"][5])

    # --- Cam 2 (bottom-left: x=5..16, y=20..30): Overpass Bridge Highway CCTV ---
    rect(img, 5, 20, 16, 23, R["glass"][2])
    hline(img, 5, 16, 23, R["steel"][4])
    rect(img, 5, 24, 16, 30, R["asphalt"][2])
    hline(img, 5, 16, 27, R["yellow"][4])
    rect(img, 7, 25, 9, 26, R["blue"][4])
    rect(img, 12, 28, 14, 29, R["white"][5])
    px(img, 6, 21, R["green"][5])

    # --- Cam 3 (top-right: x=47..58, y=9..18): 4-Way Urban Intersection CCTV ---
    rect(img, 47, 9, 58, 18, R["pavement"][2])
    rect(img, 50, 9, 55, 18, R["asphalt"][1])
    rect(img, 47, 12, 58, 15, R["asphalt"][1])
    for zx in (51, 53, 54):
        px(img, zx, 11, R["white"][5])
        px(img, zx, 16, R["white"][5])
    px(img, 52, 13, R["yellow"][5])
    px(img, 48, 10, R["green"][5])

    # --- Cam 4 (bottom-right: x=47..58, y=20..30): Night Highway Congestion Feed ---
    rect(img, 47, 20, 58, 30, R["asphalt"][0])
    hline(img, 47, 58, 22, R["blue"][3])
    rect(img, 50, 21, 55, 22, R["green"][3])
    for ry in (24, 26, 28, 29):
        px(img, 49, ry, R["white"][6])
        px(img, 51, ry, R["yellow"][5])
        px(img, 54, ry, R["red"][4])
        px(img, 56, ry, R["red"][5])
    px(img, 48, 21, R["red"][4])

    # --- Center GIS Live Metropolitan Highway Congestion Map (x=18..45, y=9..30) ---
    rect(img, 18, 9, 45, 30, R["navy"][0])
    # Subtle GIS radar grid & city district blocks
    for gx in (24, 31, 38):
        vline(img, gx, 9, 30, R["navy"][1])
    for gy in (14, 20, 25):
        hline(img, 18, 45, gy, R["navy"][1])

    # Winding Han-river style dark-teal waterway across map (y~21..24)
    for rx in range(18, 46):
        ry = 22 + int(round(2.2 * math.sin((rx - 18) / 4.5)))
        px(img, rx, ry, R["glass"][2])
        px(img, rx, ry + 1, R["glass"][1])

    # 1) Green Free-Flow Outer Ring Beltway (curved octagonal highway loop, green[4..5])
    hline(img, 24, 37, 11, R["green"][5])
    for d in range(0, 4):
        px(img, 23 - d, 12 + d, R["green"][5])
        px(img, 38 + d, 12 + d, R["green"][4])
    vline(img, 20, 16, 24, R["green"][5])
    vline(img, 41, 16, 24, R["green"][4])
    for d in range(0, 3):
        px(img, 21 + d, 25 + d, R["green"][5])
        px(img, 40 - d, 25 + d, R["green"][4])
    hline(img, 24, 37, 28, R["green"][4])

    # 2) Amber/Yellow Riverside & Cross-Town Arterial (yellow[4..5] / orange[4])
    for rx in range(19, 45):
        ay = 19 + int(round(1.4 * math.sin((rx - 20) / 5.5)))
        px(img, rx, ay, R["yellow"][5])
        px(img, rx, ay + 1, R["orange"][4])

    # 3) Crimson-Red Severe Congestion Corridor & Diagonal Bottleneck Spur (red[3..5])
    for sy in range(10, 29):
        sx = 31 + (1 if sy < 15 else (0 if sy < 23 else -1))
        px(img, sx, sy, R["red"][5])
        px(img, sx + 1, sy, R["red"][4])
    for d in range(0, 7):
        px(img, 32 + d, 18 - d, R["red"][5] if d < 4 else R["yellow"][5])
        px(img, 33 + d, 18 - d, R["red"][3] if d < 4 else R["orange"][4])

    # Glowing interchange nodes + pulsing central incident hotspot + speed legend ticks
    for nx, ny, ncol in (
        (20, 19, R["green"][5]),
        (41, 19, R["yellow"][5]),
        (30, 28, R["yellow"][5]),
    ):
        rect(img, nx, ny, nx + 1, ny + 1, ncol)
    rect(img, 30, 17, 33, 20, R["red"][4])
    rect(img, 31, 18, 32, 19, R["white"][6])

    # Mini traffic status legend bar in top-left of GIS map
    px(img, 19, 10, R["green"][5])
    px(img, 20, 10, R["yellow"][5])
    px(img, 21, 10, R["red"][4])

    # --- Lower Deep Operator Base Console & Server Cabinets (x=2..61, y=32..45, Class B 6px base) ---
    vline(img, 2, 33, 45, R["kuro"][0])
    vline(img, 61, 33, 45, R["kuro"][0])
    hline(img, 3, 60, 32, R["kuro"][1])

    rect(img, 3, 33, 60, 37, R["steel"][3])
    rect(img, 3, 33, 38, 35, R["steel"][4])
    hline(img, 3, 45, 38, R["steel"][6])
    hline(img, 46, 60, 38, R["steel"][5])
    hline(img, 3, 60, 39, R["kuro"][0])

    # Operator gear resting on the 6px 3/4 console deck
    rect(img, 8, 35, 16, 36, R["kuro"][1])
    hline(img, 9, 15, 35, R["steel"][5])
    px(img, 18, 36, R["kuro"][1])

    rect(img, 25, 34, 37, 36, R["kuro"][1])
    px(img, 27, 35, R["green"][5])
    px(img, 29, 35, R["yellow"][5])
    rect(img, 34, 34, 35, 35, R["red"][4])
    vline(img, 39, 32, 35, R["kuro"][0])
    px(img, 38, 32, R["steel"][5])

    rect(img, 45, 35, 53, 36, R["kuro"][1])
    hline(img, 46, 52, 35, R["steel"][5])
    rect(img, 56, 34, 57, 36, R["white"][6])
    px(img, 57, 35, R["coolwhite"][3])

    # Front modular server/control cabinet bays (y=40..45, x=3..60)
    rect(img, 3, 40, 60, 44, R["kuro"][2])
    hline(img, 3, 60, 45, R["kuro"][0])
    for bx0 in (5, 18, 33, 46):
        bx1 = bx0 + 11
        frame(img, bx0, 40, bx1, 44, R["kuro"][1])
        hline(img, bx0 + 2, bx1 - 3, 42, R["kuro"][0])
        hline(img, bx0 + 2, bx1 - 3, 43, R["kuro"][0])
        px(img, bx1 - 1, 41, R["glass"][5])
        px(img, bx0 + 1, 41, R["steel"][5])

    return img


# ---------------------------------------------------------------------------
# 10. mo2k-c12-speed-cam-gantry (2x3 = 32x48, Class C)
# Galvanized roadside traffic-enforcement pole mounting a white speed-radar
# camera box and red-ring '60' sign
# ---------------------------------------------------------------------------
def make_speed_cam_gantry() -> Image.Image:
    img = new_canvas(2, 3)  # 32x48

    # Ground contact shadows: under right mast anchor pad + drop shadow under left cantilever camera
    ground_shadow(img, 17, 43, 30, 46)
    rect(img, 5, 44, 13, 45, R["asphalt"][1])
    px(img, 5, 45, TRANSPARENT)
    px(img, 13, 44, TRANSPARENT)

    # Bolted concrete pedestal & galvanized flange base (x=16..28, y=40..45)
    frame(img, 16, 42, 28, 45, R["concrete"][0])
    hline(img, 17, 27, 42, R["concrete"][5])
    rect(img, 17, 43, 27, 44, R["concrete"][3])
    rect(img, 18, 40, 26, 41, R["steel"][4])
    hline(img, 18, 26, 40, R["steel"][5])
    for bx in (19, 25):
        px(img, bx, 40, R["steel"][6])
        px(img, bx, 41, R["steel"][1])

    # Cylindrical galvanized vertical mast (x=20..24, y=4..39)
    hline(img, 21, 23, 3, R["steel"][1])
    hline(img, 20, 24, 4, R["steel"][6])
    px(img, 20, 4, R["steel"][2])
    px(img, 24, 4, R["steel"][1])
    vline(img, 20, 5, 39, R["steel"][1])
    vline(img, 21, 5, 39, R["steel"][6])
    vline(img, 22, 5, 39, R["steel"][4])
    vline(img, 23, 5, 39, R["steel"][3])
    vline(img, 24, 5, 39, R["steel"][0])

    # Yellow-and-dark reflective safety collar near bottom of mast (y=35..38)
    for sy in range(35, 39):
        is_yel = (sy % 2 == 1)
        hline(img, 20, 24, sy, R["yellow"][4] if is_yel else R["kuro"][1])
        px(img, 21, sy, R["yellow"][5] if is_yel else R["kuro"][2])
        px(img, 24, sy, R["yellow"][1] if is_yel else R["kuro"][0])

    # Horizontal Galvanized Cantilever Arm & Diagonal Brace (x=5..24, y=6..13)
    rect(img, 19, 6, 25, 9, R["steel"][3])
    hline(img, 19, 24, 6, R["steel"][5])
    vline(img, 25, 6, 9, R["steel"][0])
    hline(img, 5, 19, 6, R["steel"][2])
    hline(img, 5, 19, 7, R["steel"][6])
    hline(img, 5, 19, 8, R["steel"][3])
    hline(img, 13, 19, 9, R["steel"][1])
    for d in range(0, 5):
        px(img, 15 + d, 9 + d, R["steel"][5])
        px(img, 15 + d, 10 + d, R["steel"][2])

    # --- White Speed-Radar Camera Box (mounted under left cantilever arm: x=3..14, y=9..23) ---
    hline(img, 4, 13, 9, R["coolwhite"][1])
    rect(img, 3, 10, 14, 11, R["white"][5])
    hline(img, 4, 11, 10, R["white"][6])
    hline(img, 3, 14, 12, R["white"][6])
    px(img, 3, 10, R["coolwhite"][2])
    px(img, 14, 10, R["coolwhite"][1])
    px(img, 14, 12, R["coolwhite"][3])

    vline(img, 3, 13, 22, R["coolwhite"][1])
    vline(img, 4, 13, 21, R["white"][6])
    vline(img, 13, 13, 21, R["coolwhite"][3])
    vline(img, 14, 13, 22, R["coolwhite"][0])
    rect(img, 5, 13, 12, 21, R["kuro"][1])
    hline(img, 5, 12, 13, R["kuro"][0])

    # Circular telephoto camera lens (left: x=5..8, y=14..17)
    rect(img, 5, 14, 8, 17, R["glass"][0])
    px(img, 6, 15, R["glass"][6])
    px(img, 7, 16, R["glass"][3])

    # High-output amber strobe flash reflector (right: x=10..12, y=14..17)
    rect(img, 10, 14, 12, 17, R["orange"][4])
    px(img, 10, 14, R["yellow"][5])
    px(img, 11, 15, R["yellow"][5])
    px(img, 12, 17, R["orange"][2])

    # Lower Doppler radar flat patch antenna + red armed LED (x=5..12, y=19..20)
    rect(img, 5, 19, 10, 20, R["steel"][4])
    hline(img, 5, 10, 19, R["steel"][5])
    px(img, 12, 19, R["red"][4])
    px(img, 12, 20, R["red"][3])

    # Yellow-and-dark caution chin strip under camera box (y=22..23)
    hline(img, 4, 13, 22, R["yellow"][4])
    for cx in (5, 8, 11):
        px(img, cx, 22, R["kuro"][1])
    hline(img, 4, 13, 23, R["coolwhite"][1])
    rect(img, 8, 24, 9, 25, R["steel"][3])

    # --- Circular Red-Ring '60' Speed-Limit Sign (centered on mast: x=16..28, y=16..28, 13x13) ---
    cx, cy = 22, 22
    for sy in range(16, 29):
        for sx in range(16, 29):
            dist2 = (sx - cx) ** 2 + (sy - cy) ** 2
            if dist2 <= 40:
                if dist2 >= 32:
                    col = R["red"][1] if (sx + sy < cx + cy) else R["red"][0]
                elif dist2 >= 18:
                    col = R["red"][4] if (sx + sy <= cx + cy) else R["red"][3]
                else:
                    col = R["white"][6] if (sx + sy <= cx + cy + 2) else R["white"][5]
                px(img, sx, sy, col)

    rect(img, 19, 19, 25, 25, R["white"][6])
    draw_digits(img, 19, 20, "60", R["kuro"][0], spacing=1)

    # Supplementary yellow radar-enforcement plaque below '60' sign (x=18..26, y=30..33)
    frame(img, 18, 30, 26, 33, R["yellow"][1])
    rect(img, 19, 31, 25, 32, R["yellow"][5])
    px(img, 20, 31, R["kuro"][1])
    px(img, 22, 31, R["kuro"][1])
    px(img, 24, 31, R["kuro"][1])

    return img


# ---------------------------------------------------------------------------
# Registry, Palette Verification & 4x Labeled Contact Sheet
# ---------------------------------------------------------------------------
BATCH_ITEMS = [
    ("mo2k-c12-parking-pay-ksk", "2x3 Class B", make_parking_pay_ksk),
    ("mo2k-c12-ev-supercharger", "2x3 Class A", make_ev_supercharger),
    ("mo2k-c12-ev-charger-dual", "2x3 Class A", make_ev_charger_dual),
    ("mo2k-c12-gas-pump-modern", "2x3 Class A", make_gas_pump_modern),
    ("mo2k-c12-carwash-arch-aut", "4x3 Class C", make_carwash_arch_aut),
    ("mo2k-c12-tire-air-pump-gs", "2x3 Class A", make_tire_air_pump_gs),
    ("mo2k-c12-parking-sign-full", "1x3 Class B", make_parking_sign_full),
    ("mo2k-c12-wheel-stopper-2", "3x1 Class A", make_wheel_stopper_2),
    ("mo2k-c12-traffic-control-d", "4x3 Class B", make_traffic_control_d),
    ("mo2k-c12-speed-cam-gantry", "2x3 Class C", make_speed_cam_gantry),
]


def verify_sprite(name: str, img: Image.Image) -> None:
    pv = 0
    av = 0
    blk = 0
    opaque = 0
    raw = img.tobytes()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a == 0:
            continue
        if a != 255:
            av += 1
        opaque += 1
        if (r, g, b) == (0, 0, 0):
            blk += 1
        if (r, g, b) not in ALLOWED_RGB:
            pv += 1
    assert pv == 0 and av == 0 and blk == 0 and opaque > 0, (
        f"{name}: pv={pv}, av={av}, blk={blk}, opaque={opaque}"
    )


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 260
    pad = 20
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 33, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c12_b09 (Parking / EV / Gas Station / Traffic Control) - 4x QA Sheet",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, sprite) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx = pad + col_i * cell_w
        cy = header_h + row_i * cell_h

        card_w = cell_w - 14
        card_h = cell_h - 14
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(46, 44, 60, 255), outline=(84, 76, 104, 255))

        stage_x = cx + 10
        stage_y = cy + 36
        stage_w = card_w - 20
        stage_h = card_h - 48
        for ty in range(stage_y, stage_y + stage_h, 16):
            for tx in range(stage_x, stage_x + stage_w, 16):
                c = (58, 56, 72, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [tx, ty, min(tx + 15, stage_x + stage_w), min(ty + 15, stage_y + stage_h)],
                    fill=c,
                )

        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)
        ox = stage_x + (stage_w - up.width) // 2
        oy = stage_y + (stage_h - up.height) // 2
        sheet.alpha_composite(up, (ox, oy))

        short_id = item_id.replace("mo2k-c12-", "")
        draw.text((cx + 10, cy + 8), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx + 10, cy + 21),
            f"{meta} ({sprite.width}x{sprite.height}px)",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, meta, fn in BATCH_ITEMS:
        sprite = fn()
        verify_sprite(item_id, sprite)
        out_path = PIECES_DIR / f"{item_id}.png"
        sprite.save(out_path)
        rendered.append((item_id, meta, sprite))
        print(f"OK  {out_path.name:30s} {sprite.width:2d}x{sprite.height:2d}  ({meta})")

    build_preview_4x(rendered)
    print(f"QA  {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
