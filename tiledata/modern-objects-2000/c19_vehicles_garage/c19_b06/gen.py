#!/usr/bin/env python3
"""Modern Objects 2000 -- Batch c19_b06 (1-Pass Carbon Medium object-gen-v2).

10 urban micro-mobility, motorcycle, scooter, bicycle, and park golf-cart sprites:
  1. mo2k-c19-moto-delivery-s  (2x2 = 32x32, bike-side, facing right)
  2. mo2k-c19-moto-delivery-n  (1x2 = 16x32, bike-nose, facing down)
  3. mo2k-c19-vespa-pastel-s   (2x2 = 32x32, bike-side, facing right)
  4. mo2k-c19-sportbike-red-s  (2x2 = 32x32, bike-side, facing right)
  5. mo2k-c19-cruiser-moto-s   (2x2 = 32x32, bike-side, facing left)
  6. mo2k-c19-bicycle-city-s   (2x2 = 32x32, bike-side, facing right)
  7. mo2k-c19-bicycle-road-s   (2x2 = 32x32, bike-side, facing left)
  8. mo2k-c19-escooter-share-n (1x2 = 16x32, bike-nose, facing down)
  9. mo2k-c19-ebike-cargo-s    (2x2 = 32x32, bike-side, facing right)
 10. mo2k-c19-golf-cart-park-s (3x2 = 48x32, Class C,   facing right)

All opaque pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json
(pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps() -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw.items():
        cols: list[RGBA] = []
        for h in hex_list:
            r = int(h[1:3], 16)
            g = int(h[3:5], 16)
            b = int(h[5:7], 16)
            assert (r, g, b) != (0, 0, 0), "Pure black forbidden"
            cols.append((r, g, b, 255))
            allowed.add((r, g, b))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = _load_ramps()


def C(ramp: str, idx: int) -> RGBA:
    return RAMPS[ramp][idx]


def new_canvas(tw: int, th: int) -> Image.Image:
    return Image.new("RGBA", (tw * 16, th * 16), CLEAR)


def px(im: Image.Image, x: int, y: int, c: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def erase(im: Image.Image, x: int, y: int) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), CLEAR)


def hline(im: Image.Image, x0: int, x1: int, y: int, c: RGBA) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(im, x, y, c)


def vline(im: Image.Image, x: int, y0: int, y1: int, c: RGBA) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(im, x, y, c)


def rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, c)


def line_px(im: Image.Image, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
    """Crisp 1px integer Bresenham line without anti-aliasing."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        px(im, x, y, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def draw_ground_shadow(im: Image.Image, x0: int, x1: int, y_base: int = 28) -> None:
    """Opaque 2-step ground contact shadow shifted slightly bottom-right."""
    c_core = C("asphalt", 0)
    c_soft = C("asphalt", 1)
    hline(im, x0 + 1, x1 - 1, y_base, c_soft)
    hline(im, x0, x1, y_base + 1, c_core)
    hline(im, x0 + 2, x1 + 1, y_base + 2, c_soft)


# ---------------------------------------------------------------------------
# Wheel primitives (Class C crisp pixel rings & hubs)
# ---------------------------------------------------------------------------

RING_9X9_OUTER: tuple[tuple[int, int], ...] = (
    (-1, -4), (0, -4), (1, -4),
    (-2, -3), (2, -3),
    (-3, -2), (3, -2),
    (-4, -1), (4, -1),
    (-4, 0), (4, 0),
    (-4, 1), (4, 1),
    (-3, 2), (3, 2),
    (-2, 3), (2, 3),
    (-1, 4), (0, 4), (1, 4),
)

RING_9X9_INNER: tuple[tuple[int, int], ...] = (
    (-1, -3), (0, -3), (1, -3),
    (-2, -2), (2, -2),
    (-3, -1), (3, -1),
    (-3, 0), (3, 0),
    (-3, 1), (3, 1),
    (-2, 2), (2, 2),
    (-1, 3), (0, 3), (1, 3),
)

RING_7X7_OUTER: tuple[tuple[int, int], ...] = (
    (-1, -3), (0, -3), (1, -3),
    (-2, -2), (2, -2),
    (-3, -1), (3, -1),
    (-3, 0), (3, 0),
    (-3, 1), (3, 1),
    (-2, 2), (2, 2),
    (-1, 3), (0, 3), (1, 3),
)

RING_7X7_MID: tuple[tuple[int, int], ...] = (
    (-1, -2), (0, -2), (1, -2),
    (-2, -1), (2, -1),
    (-2, 0), (2, 0),
    (-2, 1), (2, 1),
    (-1, 2), (0, 2), (1, 2),
)


def draw_wheel_7x7(
    im: Image.Image,
    cx: int,
    cy: int,
    *,
    whitewall: bool = False,
    hub_lit: RGBA | None = None,
    hub_mid: RGBA | None = None,
) -> None:
    """Compact 7x7 wheel for scooters & park golf carts."""
    t_dark = C("kuro", 0)
    t_mid = C("kuro", 1)
    t_lit = C("kuro", 2)
    h_lit = hub_lit or C("steel", 5)
    h_mid = hub_mid or C("steel", 3)

    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            px(im, cx + dx, cy + dy, C("kuro", 1))

    for dx, dy in RING_7X7_MID:
        if whitewall:
            c = C("cream", 6) if (dx + dy) <= 0 else C("cream", 4)
        else:
            c = t_mid if (dx + dy) <= 0 else t_dark
        px(im, cx + dx, cy + dy, c)

    px(im, cx - 1, cy, h_lit)
    px(im, cx, cy - 1, h_lit)
    px(im, cx + 1, cy, h_mid)
    px(im, cx, cy + 1, h_mid)
    px(im, cx - 1, cy - 1, h_lit)
    px(im, cx + 1, cy + 1, C("steel", 2))
    px(im, cx, cy, C("steel", 2) if not whitewall else C("steel", 6))

    for dx, dy in RING_7X7_OUTER:
        if dx + dy <= -2:
            c = t_lit
        elif dx + dy <= 1:
            c = t_mid
        else:
            c = t_dark
        px(im, cx + dx, cy + dy, c)


def draw_moto_wheel_9x9(
    im: Image.Image,
    cx: int,
    cy: int,
    *,
    chrome_spokes: bool = False,
    caliper: RGBA | None = None,
) -> None:
    """9x9 heavy motorcycle wheel with dark tire, rim, rotor/spokes, and hub."""
    t_dark = C("kuro", 0)
    t_mid = C("kuro", 1)
    t_lit = C("kuro", 2)

    for dy in range(-2, 3):
        for dx in range(-2, 3):
            erase(im, cx + dx, cy + dy)

    if chrome_spokes:
        # Dark rubber inner tire band + gleaming chrome wire spokes & center hub
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            px(im, cx + dx, cy + dy, C("steel", 5))
        for dx, dy in ((-1, -1), (1, 1)):
            px(im, cx + dx, cy + dy, C("steel", 4))
        px(im, cx, cy, C("steel", 6))
        for dx, dy in RING_9X9_INNER:
            # Subtle chrome rim ring on cardinal inner pixels, dark tire wall on diagonals
            if dx == 0 or dy == 0:
                c = C("steel", 4) if (dx + dy) <= 0 else C("steel", 3)
            else:
                c = t_mid if (dx + dy) <= -1 else t_dark
            px(im, cx + dx, cy + dy, c)
    else:
        for dx, dy in ((-1, -2), (1, -2), (-2, 1), (2, 1), (0, 2)):
            px(im, cx + dx, cy + dy, C("kuro", 3))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1)):
            px(im, cx + dx, cy + dy, C("steel", 4))
        px(im, cx, cy, C("steel", 2))
        if caliper is not None:
            px(im, cx - 2, cy - 1, caliper)
            px(im, cx - 1, cy - 2, caliper)
        for dx, dy in RING_9X9_INNER:
            c = t_mid if (dx + dy) <= -1 else t_dark
            px(im, cx + dx, cy + dy, c)

    for dx, dy in RING_9X9_OUTER:
        if dx + dy <= -3:
            c = t_lit
        elif dx + dy <= 1:
            c = t_mid
        else:
            c = t_dark
        px(im, cx + dx, cy + dy, c)


def draw_bicycle_wheel_9x9(
    im: Image.Image,
    cx: int,
    cy: int,
    *,
    fat_tire: bool = False,
    aero_carbon: bool = False,
    rim_tint: RGBA | None = None,
    decal_c: RGBA | None = None,
    hub_motor: bool = False,
) -> None:
    """9x9 airy spoked bicycle wheel (transparent air pockets inside!)."""
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) + abs(dy) <= 4:
                erase(im, cx + dx, cy + dy)

    sp_lit = C("steel", 4)
    sp_dim = C("steel", 2)
    px(im, cx, cy - 2, sp_lit)
    px(im, cx, cy + 2, sp_dim)
    px(im, cx - 2, cy, sp_lit)
    px(im, cx + 2, cy, sp_dim)
    px(im, cx - 1, cy - 1, sp_lit)
    px(im, cx + 1, cy + 1, sp_dim)

    if fat_tire:
        # Solid 2px chunky fat rubber tire + matte-navy inner rim accents
        for dx, dy in RING_9X9_INNER:
            c = C("kuro", 1) if (dx + dy) <= 0 else C("kuro", 0)
            px(im, cx + dx, cy + dy, c)
        if rim_tint is not None:
            for dx, dy in ((-2, -1), (2, 1), (-1, -2), (1, 2)):
                px(im, cx + dx, cy + dy, rim_tint)
    elif aero_carbon:
        for dx, dy in ((-1, -3), (0, -3), (1, -3), (-3, 0), (3, 0), (-1, 3), (0, 3), (1, 3)):
            px(im, cx + dx, cy + dy, C("kuro", 2))
        if decal_c is not None:
            px(im, cx - 2, cy - 2, decal_c)
            px(im, cx + 2, cy + 2, decal_c)

    if hub_motor:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    px(im, cx + dx, cy + dy, C("kuro", 2))
        px(im, cx, cy, C("steel", 4))
    else:
        px(im, cx, cy, C("steel", 5))

    t_dark = C("kuro", 0)
    t_mid = C("kuro", 1)
    t_lit = C("kuro", 2)
    for dx, dy in RING_9X9_OUTER:
        if dx + dy <= -3:
            c = t_lit
        elif dx + dy <= 1:
            c = t_mid
        else:
            c = t_dark
        px(im, cx + dx, cy + dy, c)


# ---------------------------------------------------------------------------
# 1. mo2k-c19-moto-delivery-s (2x2 = 32x32, bike-side, facing right)
# ---------------------------------------------------------------------------
def gen_moto_delivery_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 4, 28, 28)

    # Center stand & CVT transmission case behind wheel
    line_px(im, 14, 25, 13, 28, C("kuro", 1))
    px(im, 15, 27, C("kuro", 0))
    rect(im, 9, 24, 14, 25, C("kuro", 1))
    hline(im, 10, 13, 24, C("steel", 3))

    # Rear & front scooter wheels (drawn cleanly so tire arcs stay round)
    draw_wheel_7x7(im, 9, 25)
    draw_wheel_7x7(im, 24, 25)

    # Step-through floorboard (3/4 top surface + side sill)
    hline(im, 13, 20, 23, C("steel", 4))
    hline(im, 14, 19, 22, C("kuro", 2))
    hline(im, 13, 20, 24, C("steel", 2))
    hline(im, 14, 20, 25, C("kuro", 0))

    # Rear silver/charcoal scooter body fairing + taillight + plate
    rect(im, 7, 18, 15, 21, C("steel", 4))
    hline(im, 7, 15, 18, C("steel", 5))
    hline(im, 8, 15, 21, C("kuro", 2))
    hline(im, 11, 14, 22, C("kuro", 1))
    # Red taillight & Korean blue/white scooter license plate
    px(im, 6, 18, C("red", 4))
    px(im, 6, 19, C("red", 2))
    px(im, 5, 20, C("white", 6))
    px(im, 5, 21, C("blue", 4))
    px(im, 6, 20, C("kuro", 1))

    # Rider padded black saddle (3/4 top cushion)
    hline(im, 11, 16, 15, C("kuro", 3))
    hline(im, 11, 17, 16, C("kuro", 2))
    hline(im, 11, 17, 17, C("kuro", 1))
    px(im, 17, 17, C("kuro", 0))

    # Steel rear luggage rack under delivery box
    hline(im, 4, 11, 17, C("steel", 3))
    px(im, 10, 18, C("steel", 2))

    # Mint insulated rear food-delivery box (4px 3/4 lid + latch + white badge)
    hline(im, 3, 9, 8, C("teal", 2))
    rect(im, 2, 9, 10, 10, C("teal", 4))
    hline(im, 3, 8, 9, C("teal", 5))
    hline(im, 2, 10, 11, C("coolwhite", 5))
    px(im, 2, 9, C("teal", 3))
    px(im, 10, 9, C("teal", 2))
    px(im, 10, 10, C("teal", 2))
    rect(im, 2, 12, 10, 16, C("teal", 3))
    vline(im, 2, 12, 15, C("teal", 4))
    vline(im, 10, 12, 16, C("teal", 1))
    hline(im, 2, 10, 16, C("teal", 1))
    rect(im, 4, 13, 7, 14, C("white", 6))
    px(im, 5, 14, C("teal", 4))
    vline(im, 9, 11, 15, C("kuro", 1))

    # Front inner leg-shield & aerodynamic silver nose fairing
    rect(im, 19, 14, 21, 22, C("kuro", 1))
    vline(im, 20, 15, 21, C("kuro", 2))
    rect(im, 21, 14, 26, 20, C("steel", 4))
    hline(im, 21, 25, 14, C("steel", 6))
    hline(im, 21, 26, 15, C("steel", 5))
    hline(im, 21, 25, 20, C("steel", 2))
    px(im, 27, 16, C("steel", 5))
    px(im, 27, 19, C("steel", 2))
    # Glowing LED headlight & amber blinker
    rect(im, 26, 16, 27, 18, C("coolwhite", 5))
    px(im, 27, 17, C("yellow", 5))
    px(im, 25, 18, C("orange", 4))

    # Front mudguard fender & telescopic fork
    hline(im, 22, 27, 21, C("steel", 5))
    hline(im, 23, 28, 22, C("steel", 3))
    line_px(im, 22, 21, 24, 25, C("steel", 3))

    # Handlebars, rear-view mirror & tall clear 3/4 windscreen
    rect(im, 19, 11, 21, 13, C("kuro", 2))
    px(im, 18, 12, C("kuro", 1))
    px(im, 19, 8, C("kuro", 1))
    px(im, 20, 8, C("steel", 5))
    px(im, 20, 9, C("kuro", 2))
    px(im, 20, 10, C("kuro", 2))
    vline(im, 21, 7, 13, C("glass", 3))
    vline(im, 22, 6, 13, C("glass", 4))
    vline(im, 23, 6, 13, C("glass", 3))
    vline(im, 24, 8, 13, C("glass", 2))
    px(im, 25, 11, C("glass", 2))
    px(im, 25, 12, C("glass", 2))
    line_px(im, 22, 7, 24, 11, C("glass", 6))
    px(im, 22, 6, C("coolwhite", 5))

    return im


# ---------------------------------------------------------------------------
# 2. mo2k-c19-moto-delivery-n (1x2 = 16x32, bike-nose, facing down)
# ---------------------------------------------------------------------------
def gen_moto_delivery_n() -> Image.Image:
    im = new_canvas(1, 2)
    draw_ground_shadow(im, 3, 12, 28)

    # Left angled kickstand
    line_px(im, 5, 25, 2, 28, C("steel", 3))
    px(im, 2, 28, C("kuro", 1))

    # Mint insulated rear cargo box rising behind windscreen & handlebars (3/4 top lid)
    hline(im, 4, 11, 2, C("teal", 2))
    rect(im, 3, 3, 12, 6, C("teal", 4))
    rect(im, 4, 3, 10, 5, C("teal", 5))
    vline(im, 3, 3, 9, C("teal", 2))
    vline(im, 12, 3, 9, C("teal", 1))
    hline(im, 3, 12, 6, C("coolwhite", 5))
    rect(im, 3, 7, 12, 9, C("teal", 3))
    px(im, 5, 7, C("kuro", 1))
    px(im, 10, 7, C("kuro", 1))

    # Twin side mirrors & wide handlebars
    rect(im, 1, 7, 2, 8, C("kuro", 1))
    px(im, 2, 7, C("glass", 5))
    px(im, 3, 9, C("kuro", 2))
    rect(im, 13, 7, 14, 8, C("kuro", 1))
    px(im, 13, 7, C("glass", 5))
    px(im, 12, 9, C("kuro", 2))

    hline(im, 1, 3, 11, C("kuro", 2))
    hline(im, 1, 3, 12, C("steel", 4))
    hline(im, 12, 14, 11, C("kuro", 1))
    hline(im, 12, 14, 12, C("steel", 3))

    # Clear tall windscreen in center (x=4..11, y=7..14)
    hline(im, 5, 10, 7, C("glass", 5))
    rect(im, 4, 8, 11, 14, C("glass", 3))
    vline(im, 4, 8, 13, C("glass", 4))
    vline(im, 11, 8, 13, C("glass", 2))
    line_px(im, 5, 12, 8, 8, C("glass", 6))
    line_px(im, 7, 13, 10, 9, C("coolwhite", 5))
    hline(im, 5, 10, 14, C("kuro", 2))

    # Silver/black front fairing, glowing V-LED headlight & amber blinkers
    rect(im, 3, 15, 12, 22, C("steel", 4))
    vline(im, 3, 15, 21, C("steel", 5))
    vline(im, 12, 15, 21, C("steel", 2))
    hline(im, 4, 11, 15, C("steel", 5))
    rect(im, 3, 17, 4, 18, C("orange", 4))
    px(im, 3, 17, C("orange", 5))
    rect(im, 11, 17, 12, 18, C("orange", 4))
    rect(im, 5, 16, 10, 19, C("glass", 5))
    rect(im, 6, 17, 9, 18, C("coolwhite", 5))
    px(im, 7, 17, C("yellow", 5))
    px(im, 8, 17, C("yellow", 5))
    rect(im, 6, 20, 9, 21, C("kuro", 1))
    px(im, 4, 22, C("kuro", 2))
    px(im, 11, 22, C("kuro", 1))

    # Front fender, fork legs & front tire facing viewer
    rect(im, 6, 21, 9, 23, C("steel", 5))
    hline(im, 6, 9, 23, C("steel", 3))
    vline(im, 5, 22, 27, C("steel", 4))
    vline(im, 10, 22, 27, C("steel", 2))
    rect(im, 6, 24, 9, 29, C("kuro", 1))
    vline(im, 7, 24, 28, C("kuro", 2))
    vline(im, 9, 24, 29, C("kuro", 0))
    hline(im, 7, 8, 29, C("kuro", 0))

    return im


# ---------------------------------------------------------------------------
# 3. mo2k-c19-vespa-pastel-s (2x2 = 32x32, bike-side, facing right)
# ---------------------------------------------------------------------------
def gen_vespa_pastel_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 4, 28, 28)

    # Vintage whitewall tires with chrome dome hubcaps
    draw_wheel_7x7(im, 8, 25, whitewall=True, hub_lit=C("steel", 6), hub_mid=C("steel", 4))
    draw_wheel_7x7(im, 24, 25, whitewall=True, hub_lit=C("steel", 6), hub_mid=C("steel", 4))

    # Center kickstand
    line_px(im, 15, 25, 14, 28, C("steel", 3))
    px(im, 13, 28, C("kuro", 1))

    # Iconic rounded wasp-tail pastel-cream rear cowling (x=3..14, y=17..23)
    hline(im, 5, 13, 17, C("cream", 6))
    rect(im, 4, 18, 14, 22, C("cream", 5))
    rect(im, 3, 19, 13, 21, C("cream", 5))
    hline(im, 4, 13, 18, C("cream", 6))
    hline(im, 4, 13, 22, C("cream", 3))
    hline(im, 5, 12, 23, C("cream", 2))
    px(im, 3, 22, C("cream", 2))
    hline(im, 5, 11, 20, C("steel", 6))
    for lx in (7, 9, 11):
        px(im, lx, 21, C("cream", 2))
    px(im, 3, 19, C("steel", 6))
    px(im, 2, 19, C("red", 4))
    px(im, 2, 20, C("red", 2))

    # Curved step-through floorboard with rubber treads & chrome beading
    hline(im, 13, 21, 23, C("cream", 5))
    for rx in (14, 16, 18):
        px(im, rx, 23, C("kuro", 1))
    hline(im, 13, 21, 24, C("steel", 5))
    hline(im, 14, 20, 25, C("cream", 1))

    # Plush tan leather vintage saddle + chrome rear grab rail
    hline(im, 7, 15, 14, C("cedar", 5))
    hline(im, 6, 16, 15, C("cedar", 4))
    hline(im, 6, 15, 16, C("cream", 6))
    hline(im, 7, 14, 17, C("cedar", 2))
    px(im, 5, 15, C("steel", 6))
    px(im, 4, 15, C("steel", 5))
    px(im, 4, 16, C("steel", 4))
    px(im, 5, 16, C("steel", 3))

    # Graceful Italian S-curved front leg-shield & bulbous rounded front fender
    for sy, sx0 in ((11, 20), (12, 20), (13, 20), (14, 21), (15, 21), (16, 21), (17, 21), (18, 21), (19, 20), (20, 20), (21, 20), (22, 19)):
        px(im, sx0, sy, C("cream", 3))
        px(im, sx0 + 1, sy, C("cream", 5))
        px(im, sx0 + 2, sy, C("cream", 6))
        if 12 <= sy <= 21:
            px(im, sx0 + 3, sy, C("steel", 6))  # chrome leg-shield edge trim
    px(im, 19, 14, C("cedar", 3))  # vintage bag hook

    # Bulbous vintage front fender shrouding upper wheel
    hline(im, 22, 27, 19, C("cream", 6))
    rect(im, 21, 20, 28, 21, C("cream", 5))
    hline(im, 21, 28, 22, C("cream", 3))
    px(im, 25, 18, C("steel", 6))  # chrome fender crest
    line_px(im, 22, 22, 24, 25, C("steel", 5))

    # Molded cream handlebar headset, round chrome headlight & round chrome mirror
    rect(im, 19, 8, 22, 10, C("cream", 6))
    hline(im, 17, 19, 10, C("cedar", 3))
    rect(im, 22, 8, 23, 10, C("steel", 6))
    px(im, 24, 9, C("yellow", 5))
    px(im, 24, 8, C("steel", 6))
    px(im, 24, 10, C("steel", 5))
    px(im, 20, 7, C("steel", 4))
    rect(im, 19, 5, 20, 6, C("steel", 6))
    px(im, 19, 5, C("glass", 6))

    return im


# ---------------------------------------------------------------------------
# 4. mo2k-c19-sportbike-red-s (2x2 = 32x32, bike-side, facing right)
# ---------------------------------------------------------------------------
def gen_sportbike_red_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 3, 29, 28)

    # Wide 9x9 radial sport wheels with ventilated brake rotors & red calipers
    draw_moto_wheel_9x9(im, 7, 24, chrome_spokes=False, caliper=C("red", 3))
    draw_moto_wheel_9x9(im, 24, 24, chrome_spokes=False, caliper=C("red", 3))

    # Aluminum rear swingarm & angled upswept titanium/carbon exhaust pipe
    line_px(im, 7, 24, 14, 22, C("steel", 3))
    line_px(im, 8, 23, 14, 23, C("steel", 2))
    line_px(im, 14, 24, 9, 20, C("steel", 5))
    line_px(im, 15, 24, 10, 20, C("steel", 6))
    line_px(im, 15, 25, 10, 21, C("steel", 3))
    px(im, 9, 19, C("kuro", 1))
    px(im, 10, 19, C("kuro", 2))

    # Sharp upswept deep-crimson tail cowl + black rear subframe (3/4 top facet)
    line_px(im, 2, 11, 9, 14, C("red", 3))
    line_px(im, 3, 11, 8, 13, C("red", 4))
    line_px(im, 3, 12, 9, 15, C("maple", 3))
    line_px(im, 5, 14, 10, 16, C("kuro", 2))  # dark trellis subframe
    px(im, 2, 12, C("maple", 2))
    px(im, 1, 11, C("red", 4))
    # Compact tidy tail license bracket connected cleanly
    px(im, 5, 15, C("kuro", 1))
    px(im, 4, 16, C("white", 5))

    # Stepped black racing saddle
    hline(im, 9, 14, 14, C("kuro", 3))
    hline(im, 9, 14, 15, C("kuro", 2))
    hline(im, 10, 14, 16, C("kuro", 1))

    # Sculpted 3/4 deep-crimson fuel tank
    hline(im, 15, 19, 11, C("red", 4))
    px(im, 17, 11, C("white", 6))  # glossy specular highlight
    rect(im, 14, 12, 20, 14, C("red", 2))
    hline(im, 15, 19, 12, C("red", 3))
    hline(im, 14, 19, 14, C("maple", 2))
    px(im, 14, 13, C("kuro", 2))

    # Aerodynamic deep-crimson full side fairing, white racing flash & black shark gills
    rect(im, 14, 15, 23, 22, C("red", 2))
    hline(im, 15, 23, 15, C("red", 3))
    rect(im, 14, 19, 22, 22, C("maple", 2))
    # Crisp white diagonal racing stripe
    line_px(im, 16, 19, 21, 16, C("white", 6))
    line_px(im, 17, 19, 22, 16, C("white", 4))
    # Matte-black shark-gill vents & lower belly pan
    line_px(im, 16, 20, 18, 18, C("kuro", 0))
    line_px(im, 18, 21, 20, 19, C("kuro", 1))
    rect(im, 13, 22, 20, 24, C("kuro", 1))
    hline(im, 14, 19, 22, C("kuro", 2))
    px(im, 15, 21, C("steel", 3))

    # Gold inverted USD front forks
    line_px(im, 21, 13, 24, 24, C("yellow", 5))
    line_px(im, 20, 14, 23, 24, C("yellow", 3))

    # Crimson front fender over front tire
    hline(im, 22, 26, 19, C("red", 3))
    hline(im, 23, 27, 20, C("maple", 3))

    # Aggressive shark-nose front cowl, LED eye headlight & smoked bubble windscreen
    rect(im, 22, 12, 27, 16, C("red", 2))
    hline(im, 22, 26, 12, C("red", 4))
    hline(im, 22, 27, 13, C("red", 3))
    px(im, 28, 14, C("red", 3))
    px(im, 28, 15, C("maple", 2))
    px(im, 27, 14, C("coolwhite", 5))
    px(im, 28, 14, C("coolwhite", 5))
    px(im, 26, 15, C("glass", 6))
    line_px(im, 21, 11, 24, 11, C("glass", 2))
    line_px(im, 22, 9, 25, 11, C("glass", 4))
    line_px(im, 21, 10, 23, 9, C("glass", 6))
    px(im, 20, 12, C("kuro", 1))
    px(im, 24, 9, C("kuro", 1))

    return im


# ---------------------------------------------------------------------------
# 5. mo2k-c19-cruiser-moto-s (2x2 = 32x32, bike-side, FACING LEFT)
# ---------------------------------------------------------------------------
def gen_cruiser_moto_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 3, 29, 28)

    # Front wire-spoked wheel on LEFT, chunky rear cruiser wheel on RIGHT
    draw_moto_wheel_9x9(im, 7, 24, chrome_spokes=True)
    draw_moto_wheel_9x9(im, 24, 24, chrome_spokes=True)

    # Deep glossy black bobbed rear fender wrapping upper-right of rear wheel
    hline(im, 22, 27, 18, C("kuro", 4))
    rect(im, 21, 19, 28, 20, C("kuro", 2))
    hline(im, 22, 28, 21, C("kuro", 1))
    hline(im, 23, 26, 20, C("steel", 5))
    px(im, 29, 19, C("red", 4))
    px(im, 29, 20, C("red", 2))

    # Chrome front fender over left wheel & long raked chrome front forks
    hline(im, 5, 9, 19, C("steel", 5))
    hline(im, 4, 10, 20, C("steel", 3))
    line_px(im, 12, 11, 7, 24, C("steel", 6))
    line_px(im, 13, 12, 8, 24, C("steel", 4))

    # Classic round chrome headlight bucket facing LEFT
    rect(im, 7, 12, 9, 14, C("steel", 5))
    px(im, 8, 12, C("steel", 6))
    vline(im, 6, 12, 14, C("yellow", 5))
    px(im, 6, 13, C("coolwhite", 5))

    # Wide pulled-back chrome cruiser handlebars + black grips & round chrome mirror
    line_px(im, 11, 11, 13, 8, C("steel", 6))
    hline(im, 13, 15, 8, C("steel", 5))
    hline(im, 14, 16, 9, C("kuro", 1))
    px(im, 12, 6, C("steel", 6))
    px(im, 12, 7, C("steel", 4))

    # Glossy black teardrop fuel tank sloping down-right (3/4 top gloss)
    hline(im, 12, 16, 12, C("kuro", 3))
    hline(im, 13, 15, 12, C("steel", 5))
    rect(im, 11, 13, 17, 15, C("kuro", 1))
    hline(im, 12, 18, 16, C("kuro", 0))
    px(im, 18, 15, C("kuro", 2))
    px(im, 13, 14, C("yellow", 4))
    px(im, 14, 14, C("steel", 6))
    px(im, 15, 14, C("steel", 5))

    # Low scooped leather cruiser saddle
    hline(im, 18, 22, 16, C("kuro", 3))
    hline(im, 18, 24, 17, C("kuro", 2))
    hline(im, 18, 23, 18, C("kuro", 0))

    # Detailed chrome V-twin finned air-cooled engine block
    rect(im, 12, 17, 19, 23, C("kuro", 1))
    for fy in (18, 20, 22):
        hline(im, 13, 15, fy, C("steel", 5))
        hline(im, 17, 19, fy, C("steel", 5))
    for fy in (19, 21):
        hline(im, 13, 15, fy, C("steel", 2))
        hline(im, 17, 19, fy, C("steel", 2))
    rect(im, 15, 19, 17, 20, C("steel", 6))

    # Twin gleaming horizontal chrome shotgun exhaust pipes running right
    hline(im, 15, 28, 23, C("steel", 6))
    hline(im, 15, 28, 24, C("steel", 3))
    hline(im, 17, 29, 25, C("steel", 6))
    hline(im, 17, 29, 26, C("steel", 2))
    px(im, 14, 21, C("steel", 5))
    px(im, 14, 22, C("steel", 5))

    return im


# ---------------------------------------------------------------------------
# 6. mo2k-c19-bicycle-city-s (2x2 = 32x32, bike-side, facing right)
# ---------------------------------------------------------------------------
def gen_bicycle_city_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 4, 27, 28)

    # Crisp airy spoked 9x9 wheels
    draw_bicycle_wheel_9x9(im, 8, 23)
    draw_bicycle_wheel_9x9(im, 23, 23)

    # Silver kickstand
    line_px(im, 14, 24, 13, 28, C("steel", 4))

    # Mint curved mudguard fenders hugging upper wheel arcs
    for dx, dy in ((-3, -3), (-2, -4), (-1, -5), (0, -5), (1, -5), (2, -4)):
        px(im, 8 + dx, 23 + dy, C("teal", 4))
    for dx, dy in ((-3, -3), (-2, -4), (-1, -5), (0, -5), (1, -5)):
        px(im, 23 + dx, 23 + dy, C("teal", 4))

    # Slender Class C mint-green step-through commuter frame
    line_px(im, 11, 14, 14, 23, C("teal", 4))
    line_px(im, 20, 13, 23, 23, C("teal", 4))
    px(im, 20, 14, C("teal", 5))
    line_px(im, 20, 15, 16, 21, C("teal", 5))
    line_px(im, 16, 21, 14, 23, C("teal", 4))
    line_px(im, 20, 17, 14, 22, C("teal", 3))
    line_px(im, 12, 16, 8, 22, C("teal", 3))
    hline(im, 5, 11, 17, C("teal", 5))
    px(im, 6, 18, C("teal", 3))
    hline(im, 8, 15, 22, C("teal", 4))
    hline(im, 8, 15, 23, C("teal", 3))
    px(im, 14, 23, C("steel", 5))
    px(im, 15, 25, C("kuro", 1))

    # Tan leather saddle (3/4 top surface) & chrome seatpost
    px(im, 11, 13, C("steel", 5))
    hline(im, 9, 13, 11, C("floorwood", 5))
    hline(im, 9, 13, 12, C("floorwood", 3))
    px(im, 10, 13, C("floorwood", 1))

    # Swept-back chrome commuter handlebars, tan grips & brass bell
    vline(im, 20, 9, 12, C("steel", 5))
    hline(im, 18, 20, 9, C("steel", 6))
    hline(im, 17, 18, 9, C("floorwood", 4))
    px(im, 18, 10, C("floorwood", 3))
    px(im, 20, 8, C("yellow", 4))

    # Woven brown wicker front basket (3/4 open top rim + checkerboard weave)
    px(im, 24, 9, C("cream", 6))
    px(im, 25, 9, C("cream", 5))
    hline(im, 22, 27, 10, C("cedar", 5))
    hline(im, 23, 26, 11, C("wood", 1))
    px(im, 22, 11, C("cedar", 5))
    px(im, 27, 11, C("cedar", 3))
    hline(im, 22, 27, 12, C("cedar", 6))
    for by in range(13, 17):
        for bx in range(22, 28):
            if bx == 27 or by == 16:
                c = C("wood", 2)
            elif (bx + by) % 2 == 0:
                c = C("cedar", 5)
            else:
                c = C("floorwood", 3)
            px(im, bx, by, c)
    px(im, 21, 13, C("steel", 4))

    return im


# ---------------------------------------------------------------------------
# 7. mo2k-c19-bicycle-road-s (2x2 = 32x32, bike-side, FACING LEFT)
# ---------------------------------------------------------------------------
def gen_bicycle_road_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 4, 27, 28)

    # Front aero carbon wheel on LEFT, rear wheel on RIGHT
    draw_bicycle_wheel_9x9(im, 8, 23, aero_carbon=True, decal_c=C("orange", 4))
    draw_bicycle_wheel_9x9(im, 23, 23, aero_carbon=True, decal_c=C("orange", 4))

    # Vivid racing-orange carbon aero front fork (LEFT)
    line_px(im, 10, 14, 8, 23, C("orange", 5))
    px(im, 10, 15, C("orange", 3))
    px(im, 9, 18, C("orange", 4))

    # Sleek matte-charcoal & orange diamond carbon frame
    hline(im, 10, 19, 13, C("kuro", 3))
    hline(im, 11, 15, 13, C("orange", 5))
    hline(im, 11, 18, 14, C("kuro", 1))
    line_px(im, 10, 15, 16, 23, C("kuro", 2))
    line_px(im, 11, 15, 16, 22, C("kuro", 3))
    px(im, 13, 18, C("orange", 4))
    line_px(im, 19, 12, 16, 23, C("kuro", 2))
    line_px(im, 19, 14, 23, 22, C("kuro", 2))
    hline(im, 16, 23, 23, C("kuro", 2))
    rect(im, 15, 22, 17, 24, C("kuro", 1))
    px(im, 16, 22, C("steel", 4))
    px(im, 15, 24, C("steel", 3))
    px(im, 15, 25, C("kuro", 2))

    # Sport water bottle in cage inside frame triangle
    px(im, 13, 17, C("kuro", 1))
    px(im, 14, 17, C("white", 6))
    px(im, 14, 18, C("orange", 5))
    px(im, 15, 18, C("orange", 4))
    px(im, 15, 19, C("kuro", 2))

    # Curved drop handlebars on LEFT
    px(im, 10, 12, C("kuro", 2))
    px(im, 10, 13, C("kuro", 2))
    hline(im, 6, 10, 11, C("kuro", 3))
    px(im, 6, 10, C("orange", 4))
    px(im, 7, 10, C("kuro", 1))
    px(im, 5, 12, C("kuro", 2))
    px(im, 5, 13, C("kuro", 1))
    px(im, 6, 14, C("orange", 4))
    px(im, 7, 14, C("orange", 3))

    # High razor-slim racing saddle on RIGHT
    px(im, 19, 11, C("kuro", 2))
    hline(im, 18, 22, 10, C("kuro", 3))
    px(im, 22, 10, C("orange", 4))
    px(im, 17, 10, C("kuro", 2))

    return im


# ---------------------------------------------------------------------------
# 8. mo2k-c19-escooter-share-n (1x2 = 16x32, bike-nose, facing down)
# ---------------------------------------------------------------------------
def gen_escooter_share_n() -> Image.Image:
    im = new_canvas(1, 2)
    draw_ground_shadow(im, 4, 12, 27)

    # Deployed silver kickstand on left
    line_px(im, 6, 25, 3, 28, C("steel", 4))
    px(im, 3, 28, C("kuro", 1))

    # Rear wheel + lime fender extending back-right in 3/4 top-down depth
    rect(im, 10, 20, 12, 24, C("kuro", 1))
    px(im, 12, 21, C("kuro", 0))
    rect(im, 10, 19, 12, 20, C("foliage", 5))
    px(im, 10, 19, C("yellow", 5))
    px(im, 11, 20, C("red", 4))

    # 3/4 standing grip-tape deck angling forward from rear wheel to front neck
    for dx0, dy in ((9, 21), (8, 22), (8, 23), (7, 24), (6, 25)):
        px(im, dx0, dy, C("yellow", 5))
        px(im, dx0 + 1, dy, C("kuro", 2))
        px(im, dx0 + 2, dy, C("kuro", 1))
        px(im, dx0 + 3, dy, C("foliage", 4))

    # Front fork & solid mini front wheel facing viewer
    vline(im, 5, 23, 27, C("yellow", 4))
    vline(im, 9, 23, 27, C("foliage", 4))
    hline(im, 6, 8, 23, C("yellow", 5))
    rect(im, 6, 24, 8, 29, C("kuro", 1))
    vline(im, 6, 24, 28, C("kuro", 2))
    vline(im, 8, 24, 29, C("kuro", 0))
    px(im, 7, 29, C("kuro", 0))

    # Upright sleek lime-yellow steering stem (x=6..8, y=7..22)
    vline(im, 6, 7, 22, C("yellow", 5))
    vline(im, 7, 7, 22, C("foliage", 6))
    vline(im, 8, 7, 22, C("foliage", 4))
    hline(im, 6, 8, 21, C("kuro", 2))
    hline(im, 6, 8, 22, C("kuro", 1))

    # Sleek stem-hugging QR rental collar tag (x=6..8, y=10..13)
    rect(im, 6, 10, 8, 13, C("white", 6))
    vline(im, 8, 10, 13, C("white", 4))
    px(im, 6, 11, C("kuro", 1))
    px(im, 7, 12, C("kuro", 1))

    # Tiny glowing front LED headlight near top of stem
    rect(im, 6, 7, 8, 8, C("kuro", 1))
    px(im, 7, 7, C("coolwhite", 5))
    px(im, 7, 8, C("yellow", 5))

    # Wide T-bar handlebars, dark rubber grips, brake cable & green IoT status LED
    hline(im, 2, 12, 5, C("kuro", 3))
    hline(im, 2, 12, 6, C("kuro", 1))
    hline(im, 5, 9, 5, C("yellow", 5))
    rect(im, 6, 4, 8, 5, C("kuro", 1))
    px(im, 7, 4, C("green", 5))
    hline(im, 2, 4, 7, C("steel", 4))
    line_px(im, 4, 7, 5, 10, C("kuro", 1))

    return im


# ---------------------------------------------------------------------------
# 9. mo2k-c19-ebike-cargo-s (2x2 = 32x32, bike-side, facing right)
# ---------------------------------------------------------------------------
def gen_ebike_cargo_s() -> Image.Image:
    im = new_canvas(2, 2)
    draw_ground_shadow(im, 3, 29, 28)

    # Chunky 9x9 fat tires (rear has electric hub-motor core)
    draw_bicycle_wheel_9x9(im, 8, 23, fat_tire=True, rim_tint=C("navy", 3), hub_motor=True)
    draw_bicycle_wheel_9x9(im, 24, 23, fat_tire=True, rim_tint=C("navy", 3), hub_motor=False)

    # Heavy black kickstand
    line_px(im, 14, 24, 12, 28, C("kuro", 1))

    # Bobbed matte-navy fat-tire fenders
    hline(im, 5, 9, 18, C("navy", 3))
    hline(im, 21, 25, 18, C("navy", 3))

    # Matte-navy moto-inspired tubular e-bike frame + rear mini-cargo rack
    hline(im, 4, 8, 15, C("navy", 4))
    hline(im, 4, 16, 16, C("navy", 2))
    hline(im, 15, 21, 15, C("navy", 4))
    hline(im, 15, 21, 16, C("navy", 2))
    line_px(im, 21, 16, 14, 23, C("navy", 3))
    line_px(im, 13, 15, 14, 23, C("navy", 2))
    line_px(im, 9, 16, 8, 22, C("navy", 2))
    hline(im, 8, 14, 23, C("navy", 3))
    rect(im, 13, 22, 15, 24, C("kuro", 1))
    px(im, 14, 23, C("steel", 4))
    px(im, 15, 25, C("kuro", 2))

    # Thick removable frame lithium battery pack (3/4 boxy pack + LED charge bar)
    rect(im, 15, 17, 19, 20, C("kuro", 2))
    hline(im, 15, 19, 17, C("kuro", 3))
    vline(im, 19, 17, 20, C("kuro", 0))
    hline(im, 15, 19, 20, C("kuro", 0))
    px(im, 17, 18, C("teal", 5))
    px(im, 18, 18, C("green", 5))

    # Ribbed brown leather cafe-racer bench seat (3/4 top cushion)
    hline(im, 8, 15, 12, C("floorwood", 4))
    hline(im, 8, 15, 13, C("wood", 5))
    for sx in (9, 11, 13):
        px(im, sx, 12, C("wood", 3))
    hline(im, 8, 15, 14, C("wood", 2))

    # Double-crown front fork, high BMX handlebars & round retro LED halo headlamp
    line_px(im, 21, 13, 24, 23, C("kuro", 3))
    line_px(im, 20, 14, 23, 23, C("kuro", 1))
    vline(im, 21, 8, 13, C("kuro", 2))
    hline(im, 19, 21, 8, C("kuro", 3))
    hline(im, 18, 19, 8, C("wood", 4))
    rect(im, 23, 11, 25, 13, C("kuro", 1))
    vline(im, 25, 11, 13, C("coolwhite", 5))
    px(im, 24, 12, C("yellow", 5))

    return im


# ---------------------------------------------------------------------------
# 10. mo2k-c19-golf-cart-park-s (3x2 = 48x32, Class C, facing right)
# ---------------------------------------------------------------------------
def gen_golf_cart_park_s() -> Image.Image:
    im = new_canvas(3, 2)
    draw_ground_shadow(im, 5, 43, 28)

    # Dark wheel-well backing arches before placing crisp 7x7 turf wheels
    rect(im, 7, 21, 15, 25, C("kuro", 0))
    rect(im, 32, 21, 40, 25, C("kuro", 0))
    draw_wheel_7x7(im, 11, 25, hub_lit=C("white", 6), hub_mid=C("coolwhite", 3))
    draw_wheel_7x7(im, 36, 25, hub_lit=C("white", 6), hub_mid=C("coolwhite", 3))

    # Crisp 3/4 pearl-white sun canopy roof (5px top slab + emerald valance + eave shadow)
    hline(im, 7, 37, 3, C("coolwhite", 1))
    rect(im, 7, 4, 37, 7, C("white", 5))
    hline(im, 8, 36, 4, C("white", 6))
    hline(im, 9, 35, 5, C("coolwhite", 4))
    hline(im, 7, 37, 7, C("white", 6))
    vline(im, 7, 4, 7, C("white", 6))
    vline(im, 37, 4, 7, C("coolwhite", 3))
    hline(im, 6, 38, 8, C("green", 3))
    hline(im, 7, 25, 8, C("green", 4))
    hline(im, 6, 38, 9, C("green", 0))

    # Open-sided airy cabin struts
    vline(im, 8, 10, 18, C("steel", 3))
    vline(im, 9, 10, 18, C("kuro", 1))
    vline(im, 21, 10, 18, C("steel", 3))

    # Angled front windshield frame + clear acrylic windshield with diagonal glint
    line_px(im, 35, 10, 38, 16, C("kuro", 1))
    line_px(im, 36, 10, 39, 16, C("glass", 4))
    line_px(im, 37, 10, 40, 16, C("glass", 5))
    line_px(im, 36, 11, 38, 14, C("coolwhite", 5))
    px(im, 36, 13, C("kuro", 2))

    # Black steering column & angled steering wheel
    line_px(im, 34, 15, 32, 18, C("kuro", 2))
    line_px(im, 30, 13, 32, 15, C("kuro", 1))
    px(im, 31, 13, C("kuro", 3))

    # Two rows of plush cream/tan 4-seat resort benches (with 3/4 seat depth)
    for bx in (10, 22):
        rect(im, bx, 13, bx + 2, 17, C("cream", 5))
        hline(im, bx, bx + 2, 12, C("cream", 6))
        vline(im, bx + 2, 13, 16, C("cedar", 4))
        rect(im, bx + 1, 16, bx + 7, 17, C("cream", 6))
        hline(im, bx + 1, bx + 7, 18, C("cedar", 4))
        hline(im, bx + 2, bx + 6, 15, C("kuro", 2))
        px(im, bx + 6, 16, C("kuro", 1))
        px(im, bx + 2, 16, C("kuro", 1))

    # Rear utility luggage basket with tucked emerald & tan resort bag
    rect(im, 4, 15, 7, 18, C("kuro", 2))
    rect(im, 5, 14, 6, 16, C("cedar", 4))
    px(im, 5, 15, C("green", 4))

    # Rear white & emerald fender tub
    hline(im, 6, 18, 18, C("white", 6))
    hline(im, 5, 18, 19, C("white", 5))
    hline(im, 5, 18, 20, C("green", 4))
    hline(im, 5, 18, 21, C("green", 2))
    hline(im, 6, 7, 22, C("white", 3))
    hline(im, 15, 18, 22, C("white", 4))
    hline(im, 16, 18, 23, C("coolwhite", 2))
    px(im, 5, 19, C("red", 4))
    px(im, 5, 20, C("red", 2))
    rect(im, 4, 22, 6, 23, C("kuro", 1))

    # Low step-in center floorboard (open air above!)
    hline(im, 18, 32, 22, C("kuro", 2))
    hline(im, 18, 32, 23, C("green", 3))
    hline(im, 18, 32, 24, C("green", 1))

    # Sculpted 3/4 front nose hood
    hline(im, 34, 41, 16, C("white", 6))
    hline(im, 34, 42, 17, C("white", 5))
    hline(im, 37, 40, 17, C("green", 4))
    hline(im, 33, 43, 18, C("white", 6))
    rect(im, 33, 19, 43, 21, C("white", 4))
    hline(im, 33, 41, 20, C("green", 4))
    hline(im, 33, 41, 21, C("green", 2))
    hline(im, 33, 34, 22, C("white", 3))
    hline(im, 40, 42, 22, C("white", 3))
    rect(im, 42, 19, 43, 20, C("coolwhite", 5))
    px(im, 43, 19, C("yellow", 5))
    rect(im, 41, 22, 44, 24, C("kuro", 1))
    hline(im, 42, 44, 22, C("kuro", 2))

    return im


# ---------------------------------------------------------------------------
# Registry, Self-Verification & 4x Labeled QA Contact Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Image.Image]]] = [
    ("mo2k-c19-moto-delivery-s", 2, 2, "bike-side 2x2", gen_moto_delivery_s),
    ("mo2k-c19-moto-delivery-n", 1, 2, "bike-nose 1x2", gen_moto_delivery_n),
    ("mo2k-c19-vespa-pastel-s", 2, 2, "bike-side 2x2", gen_vespa_pastel_s),
    ("mo2k-c19-sportbike-red-s", 2, 2, "bike-side 2x2", gen_sportbike_red_s),
    ("mo2k-c19-cruiser-moto-s", 2, 2, "bike-side 2x2 (L)", gen_cruiser_moto_s),
    ("mo2k-c19-bicycle-city-s", 2, 2, "bike-side 2x2", gen_bicycle_city_s),
    ("mo2k-c19-bicycle-road-s", 2, 2, "bike-side 2x2 (L)", gen_bicycle_road_s),
    ("mo2k-c19-escooter-share-n", 1, 2, "bike-nose 1x2", gen_escooter_share_n),
    ("mo2k-c19-ebike-cargo-s", 2, 2, "bike-side 2x2", gen_ebike_cargo_s),
    ("mo2k-c19-golf-cart-park-s", 3, 2, "resort-cart 3x2", gen_golf_cart_park_s),
]


def _assert_clean(item_id: str, im: Image.Image, tw: int, th: int) -> None:
    assert im.size == (tw * 16, th * 16), f"{item_id}: bad size {im.size}"
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    opaque = 0
    for r, g, b, a in pixels:
        assert a in (0, 255), f"{item_id}: non-binary alpha {a}"
        if a == 255:
            opaque += 1
            assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black pixel"
            assert (r, g, b) in ALLOWED_RGB, f"{item_id}: off-palette {(r, g, b)}"
    assert opaque > 0, f"{item_id}: empty sprite"


def build_preview_4x(generated: list[tuple[str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w, cell_h = 272, 206
    header_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "Modern Objects 2000 -- c19_b06 (Motorcycles, Delivery Scooters, Bicycles, E-Scooter & Golf Cart) | 4x + 1x QA",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, tag, im) in enumerate(generated):
        col, row = idx % cols, idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(68, 76, 96, 255),
        )
        short = item_id.replace("mo2k-c19-", "")
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {short}", fill=(238, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + 25),
            f"{im.width}x{im.height}px [{tag}]",
            fill=(152, 166, 192, 255),
        )

        # Street-tone stage with 16px*4 (=64px) tile grid lines
        stage_w, stage_h = im.width * 4, im.height * 4
        sx = x0 + 14 + (196 - stage_w) // 2
        sy = y0 + 46 + (142 - stage_h) // 2
        draw.rectangle(
            [sx - 4, sy - 4, sx + stage_w + 3, sy + stage_h + 3],
            fill=(82, 80, 96, 255),
            outline=(104, 102, 120, 255),
        )
        for gx in range(0, stage_w + 1, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + stage_h)], fill=(94, 92, 108, 255))
        for gy in range(0, stage_h + 1, 64):
            draw.line([(sx, sy + gy), (sx + stage_w, sy + gy)], fill=(94, 92, 108, 255))

        up4 = im.resize((stage_w, stage_h), Image.NEAREST)
        sheet.alpha_composite(up4, (sx, sy))

        # 1x inset on right of cell for true game-scale readability check
        ix = x0 + cell_w - max(36, im.width) - 14 + (max(36, im.width) - im.width) // 2
        iy = y0 + cell_h - im.height - 16
        draw.rectangle(
            [ix - 3, iy - 3, ix + im.width + 2, iy + im.height + 2],
            fill=(74, 72, 88, 255),
            outline=(102, 100, 118, 255),
        )
        sheet.alpha_composite(im, (ix, iy))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str, Image.Image]] = []
    for item_id, tw, th, tag, fn in ITEMS:
        im = fn()
        _assert_clean(item_id, im, tw, th)
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        generated.append((item_id, tag, im))
        print(f"Wrote {out_path.name} ({im.width}x{im.height})")
    build_preview_4x(generated)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
