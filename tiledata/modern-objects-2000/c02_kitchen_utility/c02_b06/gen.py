#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 Batch c02_b06 (10 kitchenware & food props, 16x16)."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
T = (0, 0, 0, 0)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


def new_canvas() -> Image.Image:
    return Image.new("RGBA", (16, 16), T)


def px(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < 16 and 0 <= y < 16:
        im.putpixel((x, y), col)


def hspan(im: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(im, x, y, col)


def vspan(im: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(im, x, y, col)


def rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(im, x, y, col)


def gen_pot_dutch_oven() -> Image.Image:
    """mo2k-c02-pot-dutch-oven: Vibrant orange-red enameled cast-iron Dutch oven pot with elliptical lid & brass knob."""
    im = new_canvas()
    # Grounded contact shadow (bottom-right biased)
    hspan(im, 5, 12, 14, c("pavement", 1))
    px(im, 13, 13, c("pavement", 1))

    # 3/4 Elliptical enameled lid (y=2..6, 5px deep genuine 3/4 ellipse with concentric ridge)
    px(im, 5, 2, c("red", 2))
    px(im, 6, 2, c("orange", 4))
    px(im, 9, 2, c("red", 3))
    px(im, 10, 2, c("red", 1))

    px(im, 4, 3, c("red", 1))
    px(im, 5, 3, c("orange", 5))
    px(im, 6, 3, c("orange", 4))
    px(im, 7, 3, c("red", 3))
    px(im, 8, 3, c("red", 2))
    px(im, 9, 3, c("red", 3))
    px(im, 10, 3, c("red", 2))
    px(im, 11, 3, c("red", 1))

    px(im, 3, 4, c("red", 1))
    px(im, 4, 4, c("orange", 5))
    px(im, 5, 4, c("orange", 4))
    px(im, 6, 4, c("red", 4))
    px(im, 7, 4, c("red", 3))
    px(im, 8, 4, c("red", 3))
    px(im, 9, 4, c("red", 3))
    px(im, 10, 4, c("red", 2))
    px(im, 11, 4, c("red", 2))
    px(im, 12, 4, c("red", 0))

    px(im, 3, 5, c("red", 1))
    px(im, 4, 5, c("orange", 4))
    px(im, 5, 5, c("orange", 5))
    px(im, 6, 5, c("orange", 5))
    px(im, 7, 5, c("orange", 4))
    px(im, 8, 5, c("red", 4))
    px(im, 9, 5, c("red", 3))
    px(im, 10, 5, c("red", 2))
    px(im, 11, 5, c("red", 1))
    px(im, 12, 5, c("red", 0))

    px(im, 4, 6, c("red", 1))
    px(im, 5, 6, c("red", 3))
    hspan(im, 6, 8, 6, c("orange", 4))
    px(im, 9, 6, c("red", 3))
    px(im, 10, 6, c("red", 2))
    px(im, 11, 6, c("red", 0))

    # Gleaming brass central knob on lid (x=7..8, y=1..2)
    px(im, 7, 1, c("yellow", 5))
    px(im, 8, 1, c("yellow", 3))
    px(im, 7, 2, c("yellow", 4))
    px(im, 8, 2, c("yellow", 2))

    # Matte cast-iron rim seal (y=7) + open loop ear handles
    px(im, 3, 7, c("kuro", 2))
    px(im, 4, 7, c("kuro", 4))
    px(im, 5, 7, c("kuro", 4))
    hspan(im, 6, 9, 7, c("kuro", 2))
    px(im, 10, 7, c("kuro", 1))
    px(im, 11, 7, c("kuro", 1))
    px(im, 12, 7, c("kuro", 0))

    # Cast-iron side loop handles (left x=1..2, right x=13..14, y=7..9 with open loop pixel)
    px(im, 1, 7, c("kuro", 3))
    px(im, 2, 7, c("kuro", 2))
    px(im, 1, 8, c("kuro", 2))
    px(im, 1, 9, c("kuro", 1))
    px(im, 2, 9, c("kuro", 1))

    px(im, 13, 7, c("kuro", 2))
    px(im, 14, 7, c("kuro", 1))
    px(im, 14, 8, c("kuro", 1))
    px(im, 13, 9, c("kuro", 0))
    px(im, 14, 9, c("kuro", 0))

    # Plump cylindrical enameled pot belly (y=8..12, x=3..12)
    for y in range(8, 13):
        px(im, 3, y, c("red", 1))
        px(im, 4, y, c("red", 4) if y < 12 else c("red", 3))
        px(im, 5, y, c("orange", 5) if y <= 10 else c("orange", 4))
        px(im, 6, y, c("orange", 4) if y <= 10 else c("red", 4))
        px(im, 7, y, c("red", 3))
        px(im, 8, y, c("red", 3) if y <= 10 else c("red", 2))
        px(im, 9, y, c("red", 2))
        px(im, 10, y, c("red", 2) if y <= 9 else c("red", 1))
        px(im, 11, y, c("red", 1))
        px(im, 12, y, c("red", 0))

    # Rounded pot bottom (y=13, x=4..11)
    px(im, 4, 13, c("red", 1))
    px(im, 5, 13, c("red", 2))
    px(im, 6, 13, c("red", 3))
    hspan(im, 7, 9, 13, c("red", 1))
    hspan(im, 10, 11, 13, c("red", 0))
    return im


def gen_pot_stack_copper() -> Image.Image:
    """mo2k-c02-pot-stack-copper: Stacked shiny copper saucepans and cast-iron skillet neatly arranged on a trivet."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 4, 13, 14, c("pavement", 1))
    px(im, 2, 13, c("pavement", 1))

    # Cork / oak round trivet underneath (y=13, x=3..12)
    px(im, 3, 13, c("wood", 2))
    hspan(im, 4, 6, 13, c("cedar", 5))
    hspan(im, 7, 9, 13, c("cedar", 3))
    hspan(im, 10, 11, 13, c("wood", 3))
    px(im, 12, 13, c("wood", 1))

    # Bottom heavy cast-iron skillet (x=2..13, y=9..12) + handle jutting bottom-left (x=1..2, y=11..12)
    px(im, 1, 11, c("kuro", 4))
    px(im, 2, 11, c("kuro", 3))
    px(im, 1, 12, c("kuro", 2))
    px(im, 2, 12, c("kuro", 1))

    # Skillet visible 3/4 rim shoulder on left & right (y=9..10)
    px(im, 2, 10, c("kuro", 3))
    px(im, 3, 9, c("kuro", 4))
    px(im, 13, 9, c("kuro", 1))
    px(im, 3, 10, c("kuro", 5))
    hspan(im, 4, 8, 10, c("kuro", 3))
    hspan(im, 9, 11, 10, c("kuro", 2))
    px(im, 12, 10, c("kuro", 1))
    px(im, 13, 10, c("kuro", 0))

    for y in (11, 12):
        px(im, 3, y, c("kuro", 2))
        px(im, 4, y, c("kuro", 3))
        hspan(im, 5, 8, y, c("kuro", 2))
        hspan(im, 9, 11, y, c("kuro", 1))
        px(im, 12, y, c("kuro", 0))
        px(im, 13, y, c("kuro", 0))

    # Middle shiny copper saucepan (x=4..12, y=6..9) + solidly connected brass handle right (x=12..15, y=7..8)
    px(im, 12, 7, c("yellow", 3))
    px(im, 13, 7, c("yellow", 4))
    px(im, 14, 6, c("yellow", 5))
    px(im, 14, 7, c("yellow", 2))
    px(im, 15, 6, c("yellow", 3))

    # Mid copper pot 3/4 flared silver-tin rim & dark nesting shadow separating top & mid pots (y=6..7)
    px(im, 4, 6, c("steel", 5))
    px(im, 12, 6, c("steel", 3))
    px(im, 4, 7, c("floorwood", 1))
    px(im, 5, 7, c("cream", 6))
    hspan(im, 6, 9, 7, c("orange", 5))
    hspan(im, 10, 11, 7, c("rooftile", 4))
    px(im, 12, 7, c("floorwood", 0))

    for y in (8, 9):
        px(im, 4, y, c("floorwood", 1))
        px(im, 5, y, c("orange", 4))
        px(im, 6, y, c("cream", 6) if y == 8 else c("orange", 5))
        px(im, 7, y, c("orange", 4))
        px(im, 8, y, c("rooftile", 4))
        px(im, 9, y, c("orange", 3))
        px(im, 10, y, c("rooftile", 3))
        px(im, 11, y, c("floorwood", 1))
        px(im, 12, y, c("floorwood", 0))

    # Top smaller copper saucepan (x=5..11, y=1..6) with 4px 3/4 elliptical tin-lined interior (y=1..4)
    # Solidly connected brass handle extending upper-right (x=11..14, y=2..3)
    px(im, 11, 3, c("yellow", 3))
    px(im, 12, 3, c("yellow", 4))
    px(im, 13, 2, c("yellow", 5))
    px(im, 13, 3, c("yellow", 2))
    px(im, 14, 2, c("yellow", 3))

    # Top pot 3/4 elliptical opening (y=1..4, 4px tall genuine ellipse)
    hspan(im, 6, 10, 1, c("rooftile", 3))
    px(im, 5, 2, c("floorwood", 1))
    px(im, 6, 2, c("steel", 3))
    px(im, 7, 2, c("steel", 4))
    px(im, 8, 2, c("steel", 5))
    px(im, 9, 2, c("steel", 6))
    px(im, 10, 2, c("steel", 5))
    px(im, 11, 2, c("floorwood", 0))

    px(im, 5, 3, c("floorwood", 1))
    px(im, 6, 3, c("steel", 4))
    px(im, 7, 3, c("steel", 5))
    px(im, 8, 3, c("steel", 6))
    px(im, 9, 3, c("white", 6))
    px(im, 10, 3, c("steel", 5))
    px(im, 11, 3, c("yellow", 3))

    # Front copper lip of top pot (y=4) + copper wall (y=5) + dark nested base shadow (y=6)
    px(im, 5, 4, c("floorwood", 1))
    px(im, 6, 4, c("orange", 5))
    hspan(im, 7, 9, 4, c("orange", 4))
    px(im, 10, 4, c("rooftile", 4))
    px(im, 11, 4, c("floorwood", 0))

    px(im, 5, 5, c("floorwood", 1))
    px(im, 6, 5, c("cream", 6))
    px(im, 7, 5, c("orange", 4))
    px(im, 8, 5, c("rooftile", 4))
    px(im, 9, 5, c("rooftile", 3))
    px(im, 10, 5, c("floorwood", 1))
    px(im, 11, 5, c("floorwood", 0))

    # Crisp dark nested shadow line at y=6 separating top pot from mid pot!
    hspan(im, 5, 11, 6, c("floorwood", 0))
    px(im, 6, 6, c("rooftile", 2))
    px(im, 7, 6, c("rooftile", 2))
    return im


def gen_bread_box_wood() -> Image.Image:
    """mo2k-c02-bread-box-wood: Warm beechwood roll-top countertop bread box with golden baguette peeking out."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 2, 14, 14, c("pavement", 1))
    px(im, 14, 13, c("pavement", 1))

    # Straight vertical left & right beechwood side cheek panels (x=1..2 and x=12..13, y=3..13 — zero trapezoid)
    vspan(im, 1, 3, 13, c("wood", 2))
    vspan(im, 2, 3, 12, c("cedar", 5))
    vspan(im, 12, 3, 12, c("cedar", 3))
    vspan(im, 13, 3, 13, c("wood", 0))

    # 4px flat 3/4 rectangular top plane (y=2..5, x=2..12)
    hspan(im, 2, 12, 2, c("wood", 2))
    for x in range(2, 13):
        px(im, x, 3, c("cedar", 6) if x < 9 else c("cedar", 5))
        px(im, x, 4, c("cedar", 5) if x < 10 else c("cedar", 4))
    # Crisp 1px front top edge (y=5)
    px(im, 2, 5, c("cream", 5))
    hspan(im, 3, 10, 5, c("cedar", 6))
    px(im, 11, 5, c("cedar", 5))
    px(im, 12, 5, c("cedar", 4))

    # Recessed curved tambour roll-top slats pushed halfway up between cheek posts (y=6..9, x=3..11)
    hspan(im, 3, 11, 6, c("cedar", 3))
    hspan(im, 3, 9, 7, c("cedar", 5))
    hspan(im, 10, 11, 7, c("cedar", 4))
    hspan(im, 3, 11, 8, c("cedar", 3))  # tambour slat groove
    hspan(im, 3, 9, 9, c("cedar", 4))   # tambour bottom rail
    hspan(im, 10, 11, 9, c("cedar", 2))
    # Cute dark-wood handle knob on tambour bottom rail
    px(im, 7, 9, c("wood", 0))
    px(im, 6, 9, c("wood", 2))

    # Open dark bakery interior cavity (y=10..12, x=3..11)
    rect(im, 3, 10, 11, 12, c("darkwood", 1))

    # Small warm round brioche bun inside left (x=3..5, y=11..12)
    px(im, 3, 11, c("orange", 3))
    px(im, 4, 11, c("orange", 4))
    px(im, 3, 12, c("orange", 2))
    px(im, 4, 12, c("orange", 3))

    # Wooden front apron plinth (y=13, x=1..13)
    hspan(im, 2, 12, 13, c("wood", 2))
    hspan(im, 3, 8, 13, c("cedar", 3))

    # Golden crusty French baguette jutting diagonally out front-right over the apron (x=5..12, y=10..13)
    px(im, 5, 10, c("orange", 3))
    px(im, 6, 10, c("cream", 6))   # diagonal flour score slash 1
    px(im, 7, 10, c("orange", 4))
    px(im, 8, 10, c("cream", 6))   # diagonal flour score slash 2
    px(im, 9, 10, c("orange", 4))

    px(im, 5, 11, c("orange", 2))
    px(im, 6, 11, c("orange", 4))
    px(im, 7, 11, c("orange", 5))
    px(im, 8, 11, c("orange", 4))
    px(im, 9, 11, c("cream", 6))   # diagonal flour score slash 3
    px(im, 10, 11, c("orange", 5))
    px(im, 11, 11, c("orange", 3))

    px(im, 7, 12, c("orange", 3))
    px(im, 8, 12, c("orange", 4))
    px(im, 9, 12, c("orange", 5))
    px(im, 10, 12, c("orange", 4))
    px(im, 11, 12, c("orange", 4))
    px(im, 12, 12, c("orange", 2))
    px(im, 10, 13, c("orange", 3))
    px(im, 11, 13, c("orange", 2))
    return im


def gen_fruit_basket_2tier() -> Image.Image:
    """mo2k-c02-fruit-basket-2tier: Two-tier matte-black wire fruit basket with apples, bananas, and oranges."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 3, 13, 14, c("pavement", 1))

    # Top carrying iron ring handle (x=7..8, y=1..2)
    px(im, 7, 1, c("kuro", 3))
    px(im, 8, 1, c("kuro", 2))
    px(im, 7, 2, c("kuro", 2))
    px(im, 8, 2, c("kuro", 1))

    # Upper Tier Fruits: Bright yellow banana bunch (left x=4..7, y=2..4) + Red apple (right x=8..11, y=3..4)
    px(im, 4, 3, c("wood", 1))  # banana stem tip
    px(im, 5, 2, c("yellow", 4))
    px(im, 6, 2, c("yellow", 5))
    px(im, 4, 4, c("yellow", 4))
    px(im, 5, 3, c("yellow", 5))
    px(im, 6, 3, c("yellow", 4))
    px(im, 7, 3, c("yellow", 3))
    px(im, 5, 4, c("yellow", 4))
    px(im, 6, 4, c("yellow", 3))
    px(im, 7, 4, c("yellow", 2))

    px(im, 10, 2, c("green", 4))  # apple leaf
    px(im, 8, 3, c("red", 3))
    px(im, 9, 3, c("orange", 5))  # apple specular
    px(im, 10, 3, c("red", 3))
    px(im, 11, 3, c("red", 2))
    px(im, 8, 4, c("red", 3))
    px(im, 9, 4, c("red", 3))
    px(im, 10, 4, c("red", 2))
    px(im, 11, 4, c("red", 1))

    # Upper matte-black wire basket rim & tapered wire cradle (y=4..6, x=3..12)
    px(im, 3, 4, c("kuro", 2))
    px(im, 12, 4, c("kuro", 1))
    hspan(im, 3, 7, 5, c("kuro", 2))
    hspan(im, 8, 12, 5, c("kuro", 1))
    # Tapered bottom of upper wire basket (x=4..11 at y=6) with fruit hints inside wire ribs
    px(im, 4, 6, c("kuro", 2))
    px(im, 5, 6, c("kuro", 2))
    px(im, 6, 6, c("yellow", 3))
    px(im, 7, 6, c("kuro", 2))
    px(im, 8, 6, c("kuro", 1))
    px(im, 9, 6, c("red", 2))
    px(im, 10, 6, c("kuro", 1))
    px(im, 11, 6, c("kuro", 0))

    # Central iron rod separating tier 1 and tier 2 (y=7, x=7..8 — clear air gap on left/right)
    px(im, 7, 7, c("kuro", 3))
    px(im, 8, 7, c("kuro", 1))

    # Lower Wider Tier Fruits (y=8..12): Oranges (left), Green apple (center), Red apples (right)
    px(im, 3, 8, c("orange", 5))
    px(im, 4, 8, c("orange", 4))
    px(im, 5, 8, c("orange", 3))
    px(im, 2, 9, c("orange", 4))
    px(im, 3, 9, c("orange", 5))
    px(im, 4, 9, c("orange", 4))
    px(im, 5, 9, c("orange", 3))
    hspan(im, 3, 5, 11, c("orange", 3))
    px(im, 4, 12, c("orange", 2))

    # Crisp green pear/apple in center (x=6..8, y=8..12)
    px(im, 6, 8, c("foliage", 6))
    px(im, 7, 8, c("foliage", 5))
    px(im, 8, 8, c("foliage", 4))
    px(im, 6, 9, c("foliage", 5))
    px(im, 7, 9, c("foliage", 5))
    px(im, 8, 9, c("foliage", 3))
    hspan(im, 6, 8, 11, c("foliage", 4))
    px(im, 7, 12, c("foliage", 3))

    # Ruby red apples on right (x=9..13, y=8..12)
    px(im, 9, 8, c("red", 4))
    px(im, 10, 8, c("orange", 5))
    px(im, 11, 8, c("red", 3))
    px(im, 12, 8, c("red", 2))
    px(im, 9, 9, c("red", 3))
    px(im, 10, 9, c("red", 3))
    px(im, 11, 9, c("red", 2))
    px(im, 12, 9, c("red", 2))
    px(im, 13, 9, c("red", 1))
    hspan(im, 9, 12, 11, c("red", 2))
    px(im, 10, 12, c("red", 1))

    # Lower matte-black wire bowl rim (y=9..10) & open wire ribs (y=11..13)
    px(im, 1, 9, c("kuro", 2))
    px(im, 14, 9, c("kuro", 0))
    px(im, 1, 10, c("kuro", 2))
    hspan(im, 2, 7, 10, c("kuro", 2))
    hspan(im, 8, 13, 10, c("kuro", 1))
    px(im, 14, 10, c("kuro", 0))

    # Wire struts across y=11..12 leaving colorful fruits visible between wires
    for wx, col in ((2, c("kuro", 2)), (5, c("kuro", 2)), (8, c("kuro", 1)), (11, c("kuro", 1)), (13, c("kuro", 0))):
        px(im, wx, 11, col)
        px(im, wx, 12, col)
    px(im, 3, 12, c("kuro", 2))
    px(im, 12, 12, c("kuro", 0))

    # Wire base ring & ball feet (y=13)
    hspan(im, 4, 7, 13, c("kuro", 1))
    hspan(im, 8, 11, 13, c("kuro", 0))
    return im


def gen_coffee_drip_bar() -> Image.Image:
    """mo2k-c02-coffee-drip-bar: Wooden tray with glass coffee server, V60 ceramic dripper, bean canister, and coffee scale."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 2, 14, 14, c("pavement", 1))
    px(im, 15, 13, c("pavement", 1))

    # 3/4 Rectangular Walnut/Oak Serving Tray (x=1..14, y=7..13, straight vertical left/right sides)
    hspan(im, 1, 14, 7, c("wood", 2))
    rect(im, 2, 8, 13, 11, c("cedar", 3))
    vspan(im, 1, 7, 12, c("wood", 3))
    vspan(im, 14, 7, 12, c("wood", 1))
    # Sunlit front tray rim (y=12) + dark base (y=13)
    hspan(im, 1, 13, 12, c("cedar", 5))
    px(im, 14, 12, c("cedar", 3))
    hspan(im, 1, 14, 13, c("wood", 1))

    # Digital Black Coffee Scale on left of tray (x=2..8, y=10..11)
    hspan(im, 2, 8, 10, c("kuro", 2))
    hspan(im, 2, 8, 11, c("kuro", 0))
    px(im, 3, 11, c("teal", 5))  # glowing cyan scale timer LED
    px(im, 4, 11, c("teal", 3))

    # Clear Glass Coffee Server Carafe (x=3..7, y=6..9) + handle (x=2, y=7..8)
    px(im, 2, 7, c("kuro", 2))
    px(im, 2, 8, c("kuro", 1))

    px(im, 3, 6, c("glass", 5))
    px(im, 4, 6, c("white", 6))  # specular glass neck highlight
    px(im, 5, 6, c("glass", 5))
    px(im, 6, 6, c("glass", 4))
    px(im, 7, 6, c("glass", 3))

    px(im, 3, 7, c("glass", 5))
    px(im, 4, 7, c("glass", 6))
    px(im, 5, 7, c("cha", 2))
    px(im, 6, 7, c("cha", 1))
    px(im, 7, 7, c("glass", 3))

    # Rich dark-amber brewed coffee inside carafe (y=8..9)
    for y in (8, 9):
        px(im, 3, y, c("glass", 4))
        px(im, 4, y, c("rooftile", 3) if y == 8 else c("cha", 3))
        px(im, 5, y, c("cha", 1))
        px(im, 6, y, c("darkwood", 1))
        px(im, 7, y, c("glass", 3))

    # Iconic White Ceramic V60 Conical Dripper on top (x=3..7, y=1..5)
    px(im, 4, 1, c("white", 6))
    px(im, 5, 1, c("white", 5))
    px(im, 6, 1, c("white", 4))
    px(im, 3, 2, c("white", 6))
    px(im, 4, 2, c("wood", 2))   # dark coffee grounds bloom
    px(im, 5, 2, c("wood", 3))
    px(im, 6, 2, c("wood", 1))
    px(im, 7, 2, c("white", 4))
    px(im, 2, 3, c("white", 5))  # V60 side loop ear

    px(im, 3, 3, c("white", 6))
    px(im, 4, 3, c("white", 6))
    px(im, 5, 3, c("white", 5))
    px(im, 6, 3, c("white", 4))
    px(im, 7, 3, c("white", 3))

    px(im, 4, 4, c("white", 6))
    px(im, 5, 4, c("white", 5))
    px(im, 6, 4, c("white", 3))

    # V60 base flange ring resting on server (y=5, x=3..7)
    px(im, 3, 5, c("white", 6))
    px(im, 4, 5, c("white", 6))
    px(im, 5, 5, c("white", 5))
    px(im, 6, 5, c("white", 4))
    px(im, 7, 5, c("white", 2))

    # Right Side: Matte-Charcoal Coffee Bean Canister with 3/4 Wooden Lid (x=9..13, y=4..11)
    hspan(im, 10, 12, 4, c("cedar", 5))
    px(im, 9, 5, c("cedar", 4))
    px(im, 10, 5, c("cedar", 6))
    px(im, 11, 5, c("cedar", 5))
    px(im, 12, 5, c("cedar", 4))
    px(im, 13, 5, c("wood", 3))
    hspan(im, 9, 12, 6, c("wood", 3))
    px(im, 13, 6, c("wood", 1))

    for y in range(7, 12):
        px(im, 9, y, c("kuro", 2))
        px(im, 10, y, c("kuro", 3))
        px(im, 11, y, c("kuro", 2))
        px(im, 12, y, c("kuro", 1))
        px(im, 13, y, c("kuro", 0))

    # Warm cream craft label on bean canister (x=10..11, y=8..9)
    px(im, 10, 8, c("cream", 6))
    px(im, 11, 8, c("cream", 5))
    px(im, 10, 9, c("cream", 5))
    px(im, 11, 9, c("cream", 3))
    return im


def gen_cutting_board_meal() -> Image.Image:
    """mo2k-c02-cutting-board-meal: Thick oak cutting board with sliced tomatoes, green herbs, garlic, and chef's knife."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 2, 14, 14, c("pavement", 1))
    px(im, 15, 13, c("pavement", 1))

    # Thick 3/4 End-Grain Oak Butcher Block (x=1..14, y=3..13 — straight vertical sides, 8px top + 3px front slab)
    hspan(im, 1, 14, 3, c("wood", 3))
    for y in range(4, 11):
        px(im, 1, y, c("wood", 3))
        for x in range(2, 14):
            tone = 5 if (x + y) % 3 == 0 else 4
            px(im, x, y, c("cedar", tone))
        px(im, 14, y, c("wood", 2))

    # Sunlit 1px front bevel edge (y=11) with recessed center finger grip
    hspan(im, 1, 14, 11, c("cream", 5))
    px(im, 1, 11, c("cedar", 4))
    px(im, 14, 11, c("cedar", 3))
    hspan(im, 6, 9, 11, c("cedar", 4))

    # 2px thick vertical oak front face (y=12..13) showing end-grain blocks & dark base
    for x in range(1, 15):
        px(im, x, 12, c("cedar", 3) if x % 2 == 0 else c("wood", 4))
        px(im, x, 13, c("wood", 1))
    px(im, 1, 12, c("wood", 2))
    px(im, 14, 12, c("wood", 1))
    px(im, 2, 13, c("wood", 0))
    px(im, 13, 13, c("wood", 0))

    # Fresh Juicy Sliced Red Tomatoes (left-top x=2..6, y=4..7)
    px(im, 3, 4, c("red", 3))
    px(im, 4, 4, c("red", 4))
    px(im, 2, 5, c("red", 3))
    px(im, 3, 5, c("orange", 5))
    px(im, 4, 5, c("red", 3))
    px(im, 5, 5, c("red", 4))
    px(im, 2, 6, c("red", 2))
    px(im, 3, 6, c("red", 3))
    px(im, 4, 6, c("red", 4))
    px(im, 5, 6, c("orange", 5))
    px(im, 6, 6, c("red", 3))
    px(im, 3, 7, c("wood", 3))   # crisp drop shadow on oak board
    px(im, 4, 7, c("red", 2))
    px(im, 5, 7, c("red", 2))
    px(im, 6, 7, c("red", 1))

    # Lush Chopped Green Herbs / Basil (top-right x=9..12, y=4..6)
    px(im, 9, 4, c("foliage", 6))
    px(im, 10, 4, c("foliage", 5))
    px(im, 11, 4, c("foliage", 4))
    px(im, 9, 5, c("foliage", 4))
    px(im, 10, 5, c("foliage", 6))
    px(im, 11, 5, c("foliage", 3))
    px(im, 12, 5, c("foliage", 4))
    px(im, 10, 6, c("foliage", 3))
    px(im, 11, 6, c("foliage", 2))

    # Plump Ivory Garlic Cloves (center x=7..8, y=5..6)
    px(im, 7, 5, c("white", 6))
    px(im, 8, 5, c("cream", 6))
    px(im, 7, 6, c("cream", 5))
    px(im, 8, 6, c("wood", 3))

    # Gleaming Steel Chef's Knife resting across lower board (blade x=4..10, y=8..9 + shadow y=10; handle x=11..14, y=8..9)
    hspan(im, 5, 10, 8, c("steel", 3))  # dark steel blade spine
    px(im, 4, 9, c("white", 6))         # sharp curved tip
    hspan(im, 5, 8, 9, c("white", 6))   # razor-sharp gleaming edge
    px(im, 9, 9, c("steel", 6))
    px(im, 10, 9, c("steel", 4))        # bolster
    # Crisp 1px contact shadow of blade on oak board!
    hspan(im, 5, 10, 10, c("wood", 3))

    # Black pakkawood knife handle with silver rivet
    px(im, 11, 8, c("kuro", 2))
    px(im, 12, 8, c("steel", 6))
    px(im, 13, 8, c("kuro", 2))
    px(im, 14, 8, c("kuro", 1))
    hspan(im, 11, 13, 9, c("kuro", 0))
    return im


def gen_cake_stand_dome() -> Image.Image:
    """mo2k-c02-cake-stand-dome: Pedestal ceramic cake stand covered by a glass cloche dome protecting a strawberry shortcake."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 5, 11, 14, c("pavement", 1))

    # Ceramic Pedestal Foot & Stem (y=12..13)
    px(im, 7, 12, c("white", 5))
    px(im, 8, 12, c("coolwhite", 2))
    px(im, 5, 13, c("coolwhite", 2))
    px(im, 6, 13, c("white", 6))
    px(im, 7, 13, c("white", 5))
    px(im, 8, 13, c("white", 4))
    px(im, 9, 13, c("coolwhite", 2))
    px(im, 10, 13, c("coolwhite", 0))

    # Wide 3/4 Elliptical Ceramic Cake Platter (x=1..14, y=9..11)
    px(im, 1, 9, c("coolwhite", 3))
    px(im, 14, 9, c("coolwhite", 1))

    px(im, 1, 10, c("coolwhite", 2))
    hspan(im, 2, 6, 10, c("white", 6))
    hspan(im, 7, 11, 10, c("white", 5))
    hspan(im, 12, 13, 10, c("coolwhite", 3))
    px(im, 14, 10, c("coolwhite", 1))

    hspan(im, 3, 7, 11, c("coolwhite", 3))
    hspan(im, 8, 12, 11, c("coolwhite", 1))

    # Glass Cloche Interior Tint (airy light-cyan glass backdrop behind cake top y=3..8)
    rect(im, 4, 3, 11, 5, c("glass", 6))
    rect(im, 3, 4, 12, 9, c("glass", 6))
    vspan(im, 11, 4, 9, c("glass", 5))
    vspan(im, 12, 4, 9, c("glass", 5))

    # Whole Strawberry Shortcake inside the dome (x=4..11, y=5..9)
    # Whipped cream 3/4 elliptical top (y=5..6) with 3 distinct ruby strawberries separated by cream dollops!
    hspan(im, 5, 10, 5, c("white", 6))
    hspan(im, 4, 10, 6, c("white", 6))
    px(im, 11, 6, c("cream", 5))

    # 3 distinct bright red strawberries + green mint leaf garnish!
    px(im, 5, 5, c("red", 4))
    px(im, 6, 5, c("white", 6))   # cream peak
    px(im, 7, 4, c("green", 4))   # mint leaf
    px(im, 7, 5, c("red", 3))     # center strawberry
    px(im, 8, 5, c("white", 6))   # cream peak
    px(im, 9, 5, c("red", 3))     # right strawberry

    # Cake layers: fluffy cream + golden sponge & strawberry jam ribbon + lower cream (y=7..9)
    hspan(im, 4, 9, 7, c("cream", 6))
    hspan(im, 10, 11, 7, c("cream", 4))

    px(im, 4, 8, c("orange", 4))
    px(im, 5, 8, c("red", 3))
    px(im, 6, 8, c("orange", 5))
    px(im, 7, 8, c("red", 3))
    px(im, 8, 8, c("orange", 4))
    px(im, 9, 8, c("red", 2))
    px(im, 10, 8, c("orange", 3))
    px(im, 11, 8, c("orange", 2))

    hspan(im, 4, 8, 9, c("cream", 6))
    hspan(im, 9, 11, 9, c("cream", 4))

    # Clear Glass Cloche Bell Dome Contour & Specular Arc (y=1..9, x=2..13)
    px(im, 7, 1, c("white", 6))
    px(im, 8, 1, c("glass", 5))
    px(im, 7, 2, c("glass", 5))
    px(im, 8, 2, c("glass", 3))

    px(im, 5, 2, c("glass", 4))
    px(im, 6, 2, c("glass", 5))
    px(im, 9, 2, c("glass", 4))
    px(im, 10, 2, c("glass", 3))

    px(im, 3, 3, c("glass", 4))
    px(im, 4, 3, c("white", 6))
    px(im, 11, 3, c("glass", 3))
    px(im, 12, 3, c("glass", 2))

    vspan(im, 2, 4, 9, c("glass", 4))
    vspan(im, 13, 4, 9, c("glass", 2))
    px(im, 3, 9, c("glass", 5))
    px(im, 12, 9, c("glass", 3))
    # Specular reflection streak down upper-left glass wall
    px(im, 3, 4, c("white", 6))
    px(im, 3, 5, c("white", 6))
    px(im, 3, 6, c("glass", 6))
    return im


def gen_kimchi_jars_set() -> Image.Image:
    """mo2k-c02-kimchi-jars-set: Stack of clear glass lock-lid containers with red kimchi, pickled radish, and greens."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 2, 14, 14, c("pavement", 1))

    # --- Container 1 (Bottom-Left Wide): Red Kimchi Glass Lock Container (x=1..9, y=8..13) ---
    hspan(im, 1, 9, 8, c("white", 5))
    px(im, 1, 8, c("blue", 4))
    px(im, 9, 8, c("blue", 3))
    hspan(im, 1, 9, 9, c("coolwhite", 3))
    px(im, 1, 9, c("blue", 3))
    hspan(im, 4, 6, 9, c("blue", 3))
    px(im, 9, 9, c("blue", 2))

    for y in range(10, 13):
        px(im, 1, y, c("glass", 3))
        px(im, 2, y, c("white", 6) if y == 10 else c("glass", 6))
        px(im, 9, y, c("glass", 2))
    px(im, 3, 10, c("red", 4))
    px(im, 4, 10, c("orange", 3))
    px(im, 5, 10, c("red", 3))
    px(im, 6, 10, c("red", 4))
    px(im, 7, 10, c("red", 2))
    px(im, 8, 10, c("red", 3))

    px(im, 3, 11, c("red", 3))
    px(im, 4, 11, c("red", 4))
    px(im, 5, 11, c("red", 2))
    px(im, 6, 11, c("orange", 3))
    px(im, 7, 11, c("red", 3))
    px(im, 8, 11, c("red", 1))

    hspan(im, 3, 6, 12, c("red", 2))
    hspan(im, 7, 8, 12, c("red", 1))
    px(im, 1, 13, c("glass", 2))
    hspan(im, 2, 7, 13, c("glass", 5))
    hspan(im, 8, 9, 13, c("glass", 3))

    # --- Container 2 (Top-Left Stacked): Yellow Pickled Radish / Danmuji (x=2..8, y=1..7) ---
    # 4px deep 3/4 rectangular lock-lid top (y=1..4)
    hspan(im, 2, 8, 1, c("coolwhite", 2))
    rect(im, 2, 2, 8, 3, c("white", 6))
    hspan(im, 3, 7, 2, c("glass", 5))
    px(im, 2, 2, c("blue", 4))
    px(im, 8, 2, c("blue", 3))
    px(im, 2, 3, c("blue", 3))
    px(im, 8, 3, c("blue", 2))
    hspan(im, 2, 8, 4, c("white", 5))
    hspan(im, 4, 6, 4, c("blue", 4))

    # Clear glass body (y=5..7, x=2..8) filled with golden yellow pickled radish cubes
    for y in (5, 6, 7):
        px(im, 2, y, c("glass", 4) if y < 7 else c("glass", 3))
        px(im, 8, y, c("glass", 2))
    for y in (5, 6):
        px(im, 3, y, c("white", 6) if y == 5 else c("yellow", 5))
        px(im, 4, y, c("yellow", 5))
        px(im, 5, y, c("yellow", 4))
        px(im, 6, y, c("yellow", 5) if y == 5 else c("yellow", 3))
        px(im, 7, y, c("yellow", 3))
    hspan(im, 3, 6, 7, c("yellow", 3))
    px(im, 7, 7, c("yellow", 2))

    # --- Container 3 (Right Side): Green Namul / Cucumber Banchan Glass Jar (x=10..14, y=5..13) ---
    # 4px deep 3/4 rectangular lock-lid top (y=5..8)
    hspan(im, 10, 14, 5, c("coolwhite", 2))
    rect(im, 10, 6, 14, 7, c("white", 6))
    hspan(im, 11, 13, 6, c("glass", 5))
    px(im, 10, 6, c("blue", 4))
    px(im, 14, 6, c("blue", 3))
    hspan(im, 10, 14, 8, c("white", 4))
    hspan(im, 11, 13, 8, c("blue", 3))

    for y in range(9, 13):
        px(im, 10, y, c("glass", 5) if y < 11 else c("glass", 4))
        px(im, 14, y, c("glass", 2))
    px(im, 11, 9, c("green", 4))
    px(im, 12, 9, c("foliage", 5))
    px(im, 13, 9, c("foliage", 4))

    px(im, 11, 10, c("foliage", 5))
    px(im, 12, 10, c("cream", 6))
    px(im, 13, 10, c("foliage", 3))

    px(im, 11, 11, c("foliage", 4))
    px(im, 12, 11, c("green", 3))
    px(im, 13, 11, c("foliage", 2))

    hspan(im, 11, 13, 12, c("foliage", 3))
    hspan(im, 10, 13, 13, c("glass", 4))
    px(im, 14, 13, c("glass", 2))
    return im


def gen_tea_kettle_enamel() -> Image.Image:
    """mo2k-c02-tea-kettle-enamel: Sky-blue enameled whistling kettle with wooden handle beside two stacked ceramic mugs."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 4, 14, 14, c("pavement", 1))

    # --- Sky-Blue Enameled Whistling Kettle (x=1..10, y=1..13) ---
    # Open arched beechwood top handle grip (x=4..8, y=1) + steel arch posts (x=3, x=9, y=2..5)
    px(im, 4, 1, c("cedar", 4))
    px(im, 5, 1, c("cedar", 6))
    px(im, 6, 1, c("cedar", 6))
    px(im, 7, 1, c("cedar", 5))
    px(im, 8, 1, c("wood", 3))
    px(im, 4, 2, c("wood", 3))
    px(im, 8, 2, c("wood", 2))

    vspan(im, 3, 2, 5, c("steel", 3))
    px(im, 3, 2, c("steel", 4))
    vspan(im, 9, 2, 5, c("steel", 2))
    px(im, 9, 5, c("steel", 1))

    # 3/4 Elliptical Chrome Lid & Dark Wooden Knob (x=4..8, y=3..5, with open air gap at y=2..3 under handle!)
    px(im, 6, 3, c("wood", 2))
    px(im, 4, 4, c("steel", 4))
    px(im, 5, 4, c("steel", 6))
    px(im, 6, 4, c("wood", 1))
    px(im, 7, 4, c("steel", 5))
    px(im, 8, 4, c("steel", 3))

    px(im, 4, 5, c("steel", 5))
    px(im, 5, 5, c("white", 6))
    px(im, 6, 5, c("steel", 5))
    px(im, 7, 5, c("steel", 4))
    px(im, 8, 5, c("steel", 2))

    # Clean diagonal whistling spout rising from lower-left kettle belly (x=1..2, y=6..9 — zero floating pixels)
    px(im, 1, 6, c("steel", 6))   # chrome whistle tip
    px(im, 2, 6, c("kuro", 2))    # whistle cap ring
    px(im, 1, 7, c("steel", 4))
    px(im, 2, 7, c("blue", 4))
    px(im, 2, 8, c("blue", 4))
    px(im, 2, 9, c("blue", 2))

    # Plump flared sky-blue enameled kettle belly (y=6..12, x=3..10)
    hspan(im, 4, 8, 6, c("blue", 4))
    px(im, 3, 6, c("blue", 2))
    px(im, 9, 6, c("blue", 2))

    for y in range(7, 13):
        px(im, 3, y, c("blue", 1))
        px(im, 4, y, c("white", 6) if y in (7, 8) else c("blue", 5))
        px(im, 5, y, c("blue", 5) if y <= 10 else c("blue", 4))
        px(im, 6, y, c("blue", 4))
        px(im, 7, y, c("blue", 4) if y <= 9 else c("blue", 3))
        px(im, 8, y, c("blue", 3))
        px(im, 9, y, c("blue", 2) if y <= 10 else c("blue", 1))
        px(im, 10, y, c("blue", 0))

    # Stainless steel bottom heat ring (y=13, x=4..9)
    px(im, 4, 13, c("steel", 3))
    px(im, 5, 13, c("steel", 5))
    px(im, 6, 13, c("steel", 4))
    px(im, 7, 13, c("steel", 3))
    px(im, 8, 13, c("steel", 2))
    px(im, 9, 13, c("steel", 1))

    # --- Two Stacked Ceramic Mugs on Right (x=11..15, y=6..13) ---
    # Upper handmade cream mug (x=11..14, y=6..9) + handle (x=15, y=7..8)
    px(im, 11, 6, c("cream", 5))
    px(im, 12, 6, c("kinari", 1))
    px(im, 13, 6, c("kinari", 2))
    px(im, 14, 6, c("cream", 4))

    px(im, 11, 7, c("cream", 6))
    px(im, 12, 7, c("cream", 6))
    px(im, 13, 7, c("cream", 5))
    px(im, 14, 7, c("cream", 3))
    px(im, 15, 7, c("cream", 4))

    for y in (8, 9):
        px(im, 11, y, c("cream", 5))
        px(im, 12, y, c("cream", 6) if y == 8 else c("cream", 5))
        px(im, 13, y, c("cream", 4))
        px(im, 14, y, c("cream", 2))
    px(im, 15, 8, c("cream", 2))

    # Lower warm terracotta-coral ceramic mug (x=11..14, y=10..13) + handle (x=15, y=11..12)
    px(im, 11, 10, c("aka", 5))
    px(im, 12, 10, c("aka", 6))
    px(im, 13, 10, c("aka", 5))
    px(im, 14, 10, c("aka", 3))

    for y in (11, 12, 13):
        px(im, 11, y, c("aka", 5) if y < 13 else c("aka", 4))
        px(im, 12, y, c("aka", 6) if y < 13 else c("aka", 5))
        px(im, 13, y, c("aka", 4) if y < 13 else c("aka", 3))
        px(im, 14, y, c("aka", 2))
    px(im, 15, 11, c("aka", 5))
    px(im, 15, 12, c("aka", 3))
    return im


def gen_dish_stack_tower() -> Image.Image:
    """mo2k-c02-dish-stack-tower: Clean stack of handmade cream ceramic dinner plates, soup bowls, and wooden chopstick rest."""
    im = new_canvas()
    # Grounded shadow
    hspan(im, 3, 14, 14, c("pavement", 1))

    # --- Lower Stack of 3 Wide Handmade Cream Ceramic Dinner Plates (x=1..12, y=7..13) ---
    # Plate 1 3/4 elliptical rim curving behind & around the nested soup bowls (y=7..9)
    px(im, 2, 7, c("cream", 4))
    px(im, 11, 7, c("cream", 3))
    px(im, 1, 8, c("cream", 4))
    px(im, 2, 8, c("kinari", 2))   # concave plate inner well shadow
    px(im, 3, 8, c("kinari", 2))
    px(im, 10, 8, c("cream", 4))
    px(im, 11, 8, c("cream", 5))
    px(im, 12, 8, c("cream", 2))

    px(im, 1, 9, c("cream", 2))
    hspan(im, 2, 7, 9, c("cream", 6))
    hspan(im, 8, 10, 9, c("cream", 5))
    px(im, 11, 9, c("cream", 3))
    px(im, 12, 9, c("cream", 1))

    # Plate 2 separation shadow & glazed rim (y=10..11)
    px(im, 1, 10, c("cream", 1))
    hspan(im, 2, 10, 10, c("cream", 2))
    px(im, 11, 10, c("cream", 1))
    px(im, 12, 10, c("cream", 0))

    px(im, 1, 11, c("cream", 2))
    hspan(im, 2, 7, 11, c("cream", 5))
    hspan(im, 8, 10, 11, c("cream", 4))
    px(im, 11, 11, c("cream", 2))
    px(im, 12, 11, c("cream", 0))

    # Plate 3 separation & stoneware clay base foot (y=12..13)
    hspan(im, 2, 10, 12, c("cream", 2))
    px(im, 11, 12, c("cream", 0))
    px(im, 3, 13, c("cream", 2))
    hspan(im, 4, 8, 13, c("cream", 4))
    hspan(im, 9, 10, 13, c("cream", 1))

    # --- Upper Stack of Two Nested Ceramic Soup Bowls (x=3..10, y=2..8) ---
    # 5px-tall 3/4 elliptical concave bowl opening (y=2..6)
    hspan(im, 4, 9, 2, c("cream", 5))
    px(im, 8, 2, c("cream", 4))
    px(im, 9, 2, c("cream", 3))

    px(im, 3, 3, c("cream", 5))
    px(im, 4, 3, c("kinari", 1))
    px(im, 5, 3, c("kinari", 2))
    px(im, 6, 3, c("kinari", 3))
    px(im, 7, 3, c("cream", 4))
    px(im, 8, 3, c("cream", 5))
    px(im, 9, 3, c("cream", 5))
    px(im, 10, 3, c("cream", 2))

    px(im, 3, 4, c("cream", 6))
    px(im, 4, 4, c("kinari", 2))
    px(im, 5, 4, c("cream", 4))
    px(im, 6, 4, c("cream", 5))
    px(im, 7, 4, c("cream", 5))
    px(im, 8, 4, c("cream", 6))
    px(im, 9, 4, c("cream", 5))
    px(im, 10, 4, c("cream", 2))

    # Sunlit front elliptical rim of top bowl (y=5)
    px(im, 3, 5, c("cream", 5))
    hspan(im, 4, 8, 5, c("cream", 6))
    px(im, 9, 5, c("cream", 4))
    px(im, 10, 5, c("cream", 1))

    # Top bowl rounded exterior + artisan blue-celadon band (y=6)
    px(im, 3, 6, c("tile", 4))
    px(im, 4, 6, c("tile", 6))
    px(im, 5, 6, c("tile", 5))
    px(im, 6, 6, c("tile", 5))
    px(im, 7, 6, c("tile", 4))
    px(im, 8, 6, c("tile", 3))
    px(im, 9, 6, c("tile", 2))
    px(im, 10, 6, c("cream", 1))

    # Second nested soup bowl underneath (y=7..8)
    px(im, 3, 7, c("cream", 3))
    hspan(im, 4, 6, 7, c("cream", 5))
    hspan(im, 7, 8, 7, c("cream", 4))
    px(im, 9, 7, c("cream", 2))
    px(im, 10, 7, c("cream", 1))

    hspan(im, 4, 7, 8, c("cream", 4))
    hspan(im, 8, 9, 8, c("cream", 2))

    # --- Wooden Chopstick Rest & Pair of Sleek Chopsticks in Front-Right (x=7..15, y=12..14) ---
    px(im, 11, 13, c("wood", 3))
    px(im, 12, 13, c("wood", 2))
    px(im, 11, 14, c("wood", 1))
    px(im, 12, 14, c("wood", 0))

    px(im, 7, 12, c("cedar", 6))
    px(im, 8, 12, c("cedar", 6))
    px(im, 9, 12, c("cedar", 5))
    px(im, 10, 12, c("cedar", 5))
    px(im, 11, 12, c("cedar", 4))
    px(im, 12, 12, c("cedar", 4))
    px(im, 13, 12, c("rooftile", 3))
    px(im, 14, 12, c("rooftile", 2))

    px(im, 8, 13, c("cedar", 5))
    px(im, 9, 13, c("cedar", 4))
    px(im, 10, 13, c("cedar", 4))
    px(im, 13, 13, c("cedar", 3))
    px(im, 14, 13, c("rooftile", 3))
    px(im, 15, 13, c("rooftile", 1))
    return im


ITEMS = [
    ("mo2k-c02-pot-dutch-oven", gen_pot_dutch_oven),
    ("mo2k-c02-pot-stack-copper", gen_pot_stack_copper),
    ("mo2k-c02-bread-box-wood", gen_bread_box_wood),
    ("mo2k-c02-fruit-basket-2tier", gen_fruit_basket_2tier),
    ("mo2k-c02-coffee-drip-bar", gen_coffee_drip_bar),
    ("mo2k-c02-cutting-board-meal", gen_cutting_board_meal),
    ("mo2k-c02-cake-stand-dome", gen_cake_stand_dome),
    ("mo2k-c02-kimchi-jars-set", gen_kimchi_jars_set),
    ("mo2k-c02-tea-kettle-enamel", gen_tea_kettle_enamel),
    ("mo2k-c02-dish-stack-tower", gen_dish_stack_tower),
]


def build_preview_4x(sprites: list[tuple[str, Image.Image]]) -> None:
    """Render crisp 4x + 1x QA contact sheet across dark slate & warm wood-countertop rows."""
    cols = 5
    rows = 2
    cell_w = 112
    cell_h = 108
    pad = 12
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, sp) in enumerate(sprites):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h

        draw.rectangle([ox + 2, oy + 2, ox + cell_w - 4, oy + cell_h - 4], fill=(48, 46, 62, 255), outline=(84, 76, 104, 255))

        bx = ox + 10
        by = oy + 10
        for cy in range(8):
            for cx in range(8):
                bg = (64, 62, 78, 255) if (cx + cy) % 2 == 0 else (56, 54, 70, 255)
                draw.rectangle([bx + cx * 8, by + cy * 8, bx + cx * 8 + 7, by + cy * 8 + 7], fill=bg)
        up4 = sp.resize((64, 64), Image.Resampling.NEAREST)
        sheet.alpha_composite(up4, (bx, by))

        draw.rectangle([ox + 80, oy + 12, ox + 99, oy + 31], fill=(42, 40, 56, 255), outline=(90, 84, 108, 255))
        sheet.alpha_composite(sp, (ox + 82, oy + 14))

        draw.rectangle([ox + 80, oy + 38, ox + 99, oy + 57], fill=(210, 172, 120, 255), outline=(154, 112, 72, 255))
        sheet.alpha_composite(sp, (ox + 82, oy + 40))

        short = item_id.replace("mo2k-c02-", "")
        draw.text((ox + 8, oy + 82), short[:16], fill=(236, 232, 224, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []
    for item_id, fn in ITEMS:
        im = fn()
        out = PIECES_DIR / f"{item_id}.png"
        im.save(out)
        rendered.append((item_id, im))
    build_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and preview at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
