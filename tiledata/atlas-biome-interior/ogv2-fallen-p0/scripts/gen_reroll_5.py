#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass selective reroll generator for Fallen Star
(atlas_biome_interior P0 remake).

Regenerates ONLY these 5 sprites into ../pieces/:
  1. fs-p0-bunk-bed.png (32x48) — Horizontal 3/4 2-story barracks bunk bed (never a shelf!)
  2. fs-p0-bed-red.png  (16x48) — Exact height/silhouette/bedstead match to fs-p0-bed-blue.png
  3. fs-p0-work-2x1.png (32x16) — Warm light-oak butcher-block top, straight apron, right-edge steel vise
  4. fs-p0-work-3x1.png (48x16) — Same warm light-oak family across 3 tiles, central brace leg, straight apron
  5. fs-p0-work-3x2.png (48x32) — Same warm light-oak family, ~19px 3/4 plank top + back groove, straight apron, shelf

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Strict checks: exact size, palette_violations == 0, alpha_violations == 0, pure_black == 0.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata/atlas-biome-interior/ogv2-fallen-p0/pieces"

RGBA = tuple[int, int, int, int]
T: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_palette(path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    valid_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(hx) for hx in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            valid_rgb.add((r, g, b))
    return ramps, valid_rgb


def px(img: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: RGBA) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: RGBA) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, col)


def put_row(img: Image.Image, x0: int, y: int, cols: list[RGBA]) -> None:
    for i, col in enumerate(cols):
        px(img, x0 + i, y, col)


# ===========================================================================
# 1. fs-p0-bunk-bed.png (32x48)
# ===========================================================================
def gen_bunk_bed(R: dict[str, list[RGBA]]) -> Image.Image:
    """
    32x48 3/4 top-down 2-story barracks bunk bed.
    Unmistakable horizontal mattresses (upper y=5..21, lower y=24..41), plump left cream
    pillows resting on visible cream bottom-sheets, horizontal slate-navy wool blankets
    with lengthwise folds, sturdy oak posts (x=1..3, x=26..28), right ladder (x=25..30).
    """
    img = Image.new("RGBA", (32, 48), T)
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cream = R["cream"]
    kin = R["kinari"]
    white = R["white"]
    navy = R["navy"]
    blue = R["blue"]
    tile = R["tile"]
    yellow = R["yellow"]
    ink0 = R["ink"][0]
    sh = R["asphalt"][0]

    # --- Sturdy Corner Bedposts: Left (x=1..3, y=0..47) & Right (x=26..28, y=0..15) ---
    # Open air across x=4..25 at y=0..3 so posts stand proud like a real bedstead!
    put_row(img, 1, 0, [wood[1], cedar[5], wood[1]])
    put_row(img, 1, 1, [wood[1], cedar[6], wood[4]])
    put_row(img, 1, 2, [wood[0], cedar[4], wood[3]])
    put_row(img, 1, 3, [wood[0], yellow[4], yellow[2]])
    put_row(img, 1, 4, [wood[0], dw[2], dw[1]])
    for y in range(5, 46):
        hi = cedar[4] if (y % 7 != 0) else wood[5]
        put_row(img, 1, y, [wood[0], hi, wood[3]])
    put_row(img, 1, 15, [wood[0], cedar[5], wood[4]])  # upper bunk mortise collar
    put_row(img, 1, 37, [wood[0], cedar[5], wood[4]])  # lower bunk mortise collar
    put_row(img, 1, 44, [wood[0], yellow[3], yellow[1]])  # brass foot ring
    put_row(img, 1, 46, [wood[0], wood[4], wood[2]])
    put_row(img, 1, 47, [dw[0], wood[1], dw[0]])

    # Upper-right bedpost rising cleanly above ladder (x=26..28, y=0..15)
    put_row(img, 26, 0, [wood[1], cedar[4], wood[0]])
    put_row(img, 26, 1, [wood[1], cedar[5], wood[3]])
    put_row(img, 26, 2, [wood[0], wood[4], wood[2]])
    put_row(img, 26, 3, [wood[0], yellow[3], yellow[1]])
    put_row(img, 26, 4, [wood[0], dw[2], dw[0]])
    for y in range(5, 16):
        put_row(img, 26, y, [wood[1], wood[4], dw[0]])

    # --- UPPER BUNK (y=4..21, horizontal span x=4..25) ---
    # y=4: Soft north outline of upper mattress (pillow puffs gently on left x=5..10)
    px(img, 4, 4, wood[1])
    hline(img, 5, 10, 4, cream[2])
    hline(img, 11, 12, 4, kin[1])
    hline(img, 13, 25, 4, navy[0])

    # y=5..14: Horizontal 3/4 mattress top plane (x=4..25)
    # Left fitted bottom sheet (x=4..12) + inner wooden headboard lip at x=4
    for y in range(5, 15):
        px(img, 4, y, cedar[4] if y < 10 else wood[4])
        sheet_c = cream[5] if y <= 8 else (cream[4] if y <= 12 else (kin[3] if y == 13 else kin[2]))
        hline(img, 5, 12, y, sheet_c)

    # Plump horizontal cream pillow resting on upper-left of sheet (x=5..10, y=5..10)
    upper_pillow = [
        [kin[3], cream[6], cream[6], cream[6], cream[5], kin[2]],
        [cream[5], white[6], white[6], cream[6], cream[5], kin[3]],
        [cream[5], cream[6], cream[5], kin[3], cream[5], kin[3]],
        [cream[4], cream[5], cream[5], cream[4], cream[4], kin[2]],
        [kin[3], cream[4], cream[4], kin[3], kin[3], kin[1]],
        [kin[2], kin[1], kin[1], kin[1], kin[1], kin[2]],  # pillow shadow onto sheet!
    ]
    for dy, prow in enumerate(upper_pillow):
        put_row(img, 5, 5 + dy, prow)

    # Curved cream turn-down top sheet cuff (hugs 3D mattress curvature)
    for y in range(5, 15):
        cx = 12 if y in (5, 14) else 11
        px(img, cx, y, kin[2] if y not in (5, 14) else kin[1])
        px(img, cx + 1, y, cream[6] if y <= 9 else (cream[5] if y <= 12 else cream[3]))
        if cx == 11:
            px(img, 13, y, cream[5] if y <= 8 else cream[4])

    # Horizontal slate-navy / tile wool blanket covering right 2/3 (x=14..25, y=5..14)
    # Strictly HORIZONTAL lengthwise shading & horizontal fold ridges!
    upper_blanket_rows = [
        # y=5: rounded north roll of mattress
        [tile[2], blue[2], blue[2], tile[2], tile[2], navy[3], navy[2], navy[2], navy[2], navy[2], navy[1], navy[1]],
        # y=6: sunlit upper-front wool plane
        [blue[4], tile[4], blue[4], blue[4], tile[4], blue[3], blue[3], tile[3], navy[3], navy[3], tile[2], navy[2]],
        # y=7: broad sunlit horizontal crown
        [tile[4], blue[4], blue[5], tile[4], blue[4], tile[4], blue[4], blue[3], tile[3], navy[3], tile[2], navy[2]],
        # y=8: gentle slope into lengthwise fold
        [blue[3], blue[4], navy[4], blue[3], blue[3], navy[4], blue[3], navy[3], navy[3], tile[2], navy[2], navy[1]],
        # y=9: horizontal lengthwise fabric fold crease
        [tile[2], navy[2], navy[2], tile[2], navy[2], navy[2], tile[2], navy[2], navy[2], navy[2], navy[1], navy[1]],
        # y=10: second horizontal lengthwise puff ridge catching light
        [blue[4], tile[4], blue[4], tile[4], blue[3], blue[4], tile[3], blue[3], navy[3], tile[2], navy[2], navy[1]],
        # y=11: lower-mid wool plane
        [blue[3], blue[3], navy[4], blue[3], navy[3], blue[3], navy[3], tile[2], navy[3], navy[2], navy[2], navy[1]],
        # y=12: horizontal woven pale-slate barracks blanket stripe (runs lengthwise!)
        [tile[4], tile[5], tile[5], tile[4], tile[4], tile[4], tile[4], tile[3], tile[3], tile[2], navy[2], navy[1]],
        # y=13: lower blanket roll toward wooden side-rail
        [navy[2], blue[2], navy[3], blue[2], navy[2], blue[2], navy[2], tile[2], navy[2], navy[2], navy[1], navy[1]],
        # y=14: deep tuck crease behind upper wooden side-rail
        [navy[1], navy[1], navy[1], navy[1], navy[1], navy[1], navy[1], navy[1], navy[0], navy[0], navy[0], navy[0]],
    ]
    for dy, brow in enumerate(upper_blanket_rows):
        y = 5 + dy
        x_start = 14 if y not in (5, 14) else 14
        put_row(img, x_start, y, brow)

    # y=15..21: Upper bunk wooden side bed-rail & carved oak fascia (x=4..25)
    hline(img, 4, 14, 15, cedar[6])
    hline(img, 15, 22, 15, cedar[5])
    hline(img, 23, 25, 15, cedar[4])

    hline(img, 4, 16, 16, wood[5])
    hline(img, 17, 25, 16, wood[4])

    hline(img, 4, 25, 17, dw[2])
    hline(img, 4, 17, 18, fw[5])
    hline(img, 18, 25, 18, cedar[4])

    for y in (19, 20):
        hline(img, 4, 18, y, wood[4] if y == 19 else wood[3])
        hline(img, 19, 25, y, wood[3] if y == 19 else wood[2])

    # Subtle carved oak diamond medallion centered on upper fascia (x=13..16, y=18..20)
    hline(img, 14, 15, 18, cedar[6])
    put_row(img, 13, 19, [cedar[5], wood[2], wood[2], cedar[5]])
    hline(img, 14, 15, 20, cedar[5])

    hline(img, 4, 25, 21, dw[0])

    # --- SHADOWED RECESS UNDER UPPER BUNK (y=22..24, x=4..24) ---
    hline(img, 4, 24, 22, ink0)
    hline(img, 4, 24, 23, dw[0])
    # y=24: lower bunk north edge nestled inside shadowed recess
    px(img, 4, 24, dw[1])
    hline(img, 5, 12, 24, cream[0])
    hline(img, 13, 24, 24, navy[0])

    # --- LOWER BUNK (y=24..41, horizontal span x=4..24) ---
    # y=25..35: Horizontal 3/4 lower mattress top plane (x=4..24)
    for y in range(25, 36):
        px(img, 4, y, wood[3] if y >= 27 else dw[2])
        if y == 25:
            sheet_c = cream[2]  # overhang shadow across back of sheet
        elif y == 26:
            sheet_c = cream[4]
        elif y <= 32:
            sheet_c = cream[5] if y <= 30 else cream[4]
        elif y <= 34:
            sheet_c = kin[3]
        else:
            sheet_c = kin[2]
        hline(img, 5, 12, y, sheet_c)

    # Plump horizontal cream pillow on LEFT of lower mattress (x=5..10, y=26..31)
    lower_pillow = [
        [kin[2], cream[5], cream[5], cream[5], cream[4], kin[2]],
        [cream[4], cream[6], white[6], cream[6], cream[4], kin[2]],
        [cream[4], cream[5], cream[4], kin[3], cream[4], kin[2]],
        [cream[3], cream[5], cream[4], cream[4], kin[3], kin[2]],
        [kin[2], cream[3], cream[3], kin[3], kin[2], kin[1]],
        [kin[1], cream[0], cream[0], kin[1], kin[1], kin[1]],  # cast shadow onto sheet below!
    ]
    for dy, prow in enumerate(lower_pillow):
        put_row(img, 5, 26 + dy, prow)

    # Curved cream turn-down top sheet cuff on lower mattress
    for y in range(25, 36):
        cx = 12 if y in (25, 35) else 11
        px(img, cx, y, cream[0] if y == 25 else kin[2])
        px(img, cx + 1, y, cream[3] if y == 25 else (cream[5] if y <= 31 else cream[4]))
        if cx == 11:
            px(img, 13, y, cream[3] if y == 25 else cream[4])

    # Horizontal slate-navy / tile wool blanket on lower bunk (x=14..24, y=25..35, 11px wide)
    lower_blanket_rows = [
        # y=25: recessed overhang shadow at north of blanket
        [navy[1], navy[1], tile[1], navy[1], navy[1], navy[1], navy[1], navy[0], navy[0], navy[0], navy[0]],
        # y=26: emerging from upper-bunk shadow
        [navy[2], tile[2], blue[2], tile[2], navy[2], tile[2], navy[2], navy[2], navy[1], navy[1], navy[1]],
        # y=27: lit horizontal upper surface
        [blue[3], tile[3], blue[4], tile[3], blue[3], tile[3], navy[3], tile[2], navy[2], navy[2], navy[1]],
        # y=28: horizontal sunlit blanket crown
        [tile[3], blue[4], tile[4], blue[4], tile[3], blue[3], blue[3], tile[2], navy[2], navy[2], navy[1]],
        # y=29: horizontal lengthwise fold crease
        [tile[2], navy[2], navy[2], tile[2], navy[2], navy[2], tile[2], navy[2], navy[2], navy[1], navy[1]],
        # y=30: second horizontal lengthwise puff ridge
        [blue[3], tile[3], blue[4], tile[3], blue[3], navy[4], blue[3], tile[2], navy[2], navy[2], navy[1]],
        # y=31: lower-mid wool plane
        [navy[3], blue[3], navy[3], blue[3], navy[3], blue[2], navy[3], tile[2], navy[2], navy[1], navy[1]],
        # y=32: matching horizontal woven pale-slate blanket stripe
        [tile[3], tile[4], tile[4], tile[4], tile[3], tile[3], tile[3], tile[2], tile[2], navy[2], navy[1]],
        # y=33: lower wool curve
        [navy[2], blue[2], navy[3], blue[2], navy[2], navy[2], tile[2], navy[2], navy[1], navy[1], navy[1]],
        # y=34: lower edge roll
        [navy[2], navy[2], navy[2], navy[2], navy[2], navy[1], navy[1], navy[1], navy[1], navy[1], navy[0]],
        # y=35: tuck shadow behind lower wooden side-rail
        [navy[0], navy[1], navy[1], navy[0], navy[1], navy[0], navy[0], navy[0], navy[0], navy[0], navy[0]],
    ]
    for dy, brow in enumerate(lower_blanket_rows):
        put_row(img, 14, 25 + dy, brow)

    # y=36..41: Lower bunk wooden side bed-rail & frame (x=4..24)
    hline(img, 4, 14, 36, cedar[5])
    hline(img, 15, 24, 36, cedar[4])
    hline(img, 4, 16, 37, fw[4])
    hline(img, 17, 24, 37, cedar[3])
    hline(img, 4, 17, 38, wood[4])
    hline(img, 18, 24, 38, wood[3])
    hline(img, 4, 24, 39, wood[3])
    hline(img, 4, 24, 40, dw[2])
    hline(img, 4, 24, 41, dw[0])

    # y=42..44: Grounded cast shadow & corner corbel feet (open clearance below y=43!)
    hline(img, 4, 24, 42, sh)
    put_row(img, 4, 43, [wood[2], sh])
    px(img, 4, 44, dw[0])
    put_row(img, 23, 43, [sh, dw[1]])
    px(img, 24, 44, dw[0])

    # --- STURDY RIGHT-MOUNTED WOODEN LADDER (x=25..30, y=15..47) ---
    # Left ladder rail: x=25..26, Right ladder rail: x=29..30, Rungs: x=26..29
    put_row(img, 25, 15, [wood[1], cedar[5]])
    put_row(img, 29, 15, [cedar[5], wood[1]])

    for y in range(16, 47):
        px(img, 25, y, wood[0])
        px(img, 26, y, cedar[4] if (y % 6 != 0) else wood[5])
        px(img, 29, y, wood[5] if (y % 6 != 0) else wood[4])
        px(img, 30, y, dw[0])
        # Clear open ladder interior (x=27..28) between rungs for instant ladder readability!
        px(img, 27, y, T)
        px(img, 28, y, T)

    # 5 crisp horizontal rungs across x=26..29
    for ry in (19, 25, 31, 37, 43):
        put_row(img, 26, ry, [cedar[5], cedar[5], cedar[5], cedar[4]])
        put_row(img, 26, ry + 1, [wood[3], wood[3], wood[3], wood[2]])
        put_row(img, 27, ry + 2, [dw[0], dw[0]])
        px(img, 26, ry + 2, wood[2])

    put_row(img, 25, 47, [dw[0], wood[1]])
    put_row(img, 29, 47, [wood[1], dw[0]])

    return img


# ===========================================================================
# 2. fs-p0-bed-red.png (16x48) — Exact bedstead/silhouette match to bed-blue!
# ===========================================================================
def gen_bed_red(R: dict[str, list[RGBA]]) -> Image.Image:
    """
    16x48 1x3 full medieval bed matching fs-p0-bed-blue.png pixel-for-pixel in height,
    silhouette, headboard post position, pillow, folded cream sheet, and footboard,
    dressed in a rich medieval crimson/burgundy quilted blanket (brick/aka/maple ramps).
    """
    img = Image.new("RGBA", (16, 48), T)
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    cream = R["cream"]
    kin = R["kinari"]
    white = R["white"]
    brick = R["brick"]
    aka = R["aka"]
    maple = R["maple"]
    red = R["red"]
    sh = R["asphalt"][0]

    # --- TOP TILE (y=3..14): Exact Carved Oak Headboard & Finials from fs-p0-bed-blue ---
    put_row(img, 1, 3, [wood[1], cedar[5]])
    put_row(img, 13, 3, [wood[5], wood[1]])

    put_row(img, 1, 4, [wood[1], cedar[6]])
    hline(img, 5, 10, 4, wood[1])
    put_row(img, 13, 4, [cedar[4], wood[0]])

    put_row(
        img,
        1,
        5,
        [
            wood[1], wood[3],
            wood[1], wood[1],
            cedar[5], cedar[6], cedar[5], cedar[5], cedar[4], wood[5],
            wood[1], wood[1],
            wood[2], wood[0],
        ],
    )
    put_row(
        img,
        1,
        6,
        [
            wood[1], cedar[4],
            cedar[5], cedar[5], cedar[4], cedar[4], wood[5], wood[5], wood[5], wood[4], wood[4], wood[4],
            wood[4], wood[0],
        ],
    )
    put_row(
        img,
        1,
        7,
        [
            wood[1], cedar[4],
            wood[2], wood[2], wood[2], wood[3],
            wood[5], wood[4],
            wood[2], wood[2], wood[2], wood[3],
            wood[4], wood[0],
        ],
    )
    for y in range(8, 12):
        p_hi = cedar[4] if y >= 10 else wood[5]
        p_mid = wood[4] if y < 10 else wood[5]
        put_row(
            img,
            1,
            y,
            [
                wood[1], wood[5] if y < 10 else wood[4],
                wood[2], p_mid, p_mid, p_hi,
                wood[5], wood[4],
                wood[2], wood[4], wood[4], wood[5] if y >= 10 else wood[4],
                wood[3], wood[0],
            ],
        )
    put_row(
        img,
        1,
        12,
        [
            wood[1], wood[4],
            wood[3], cedar[4], cedar[4], cedar[4],
            wood[4], wood[3],
            wood[3], wood[5], wood[5], wood[5],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        13,
        [
            wood[1], wood[4],
            wood[4], wood[4], wood[4], wood[3], wood[3], wood[3], wood[3], wood[3], wood[3], wood[2],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        14,
        [
            wood[1], wood[3],
            dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[0],
            wood[2], wood[0],
        ],
    )

    # --- PILLOW & FOLDED CREAM TOP SHEET ZONE (y=15..24): Exact match to bed-blue ---
    put_row(
        img,
        1,
        15,
        [
            wood[1], wood[5],
            kin[1], cream[3], cream[4], cream[4], cream[4], cream[4], cream[3], cream[3], cream[2], kin[1],
            wood[4], wood[0],
        ],
    )
    pillow_rows = [
        [kin[3], cream[5], cream[6], white[6], cream[6], cream[6], cream[5], cream[5], cream[4], kin[2]],
        [cream[4], cream[6], white[6], white[6], cream[6], cream[5], cream[5], cream[5], cream[4], kin[3]],
        [cream[4], cream[6], cream[5], cream[4], kin[3], kin[3], cream[4], cream[5], kin[4], kin[3]],
        [cream[4], cream[5], cream[5], cream[5], cream[4], cream[4], kin[4], kin[4], kin[3], kin[2]],
        [kin[3], cream[4], cream[4], cream[3], kin[3], kin[3], kin[3], kin[2], kin[2], kin[1]],
        [kin[2], kin[1], cream[1], cream[1], kin[1], kin[1], kin[1], kin[1], cream[1], kin[1]],
    ]
    for dy, prow in enumerate(pillow_rows):
        y = 16 + dy
        px(img, 1, y, wood[1])
        px(img, 2, y, wood[5] if dy < 3 else wood[4])
        put_row(img, 3, y, prow)
        px(img, 13, y, wood[4] if dy < 3 else wood[3])
        px(img, 14, y, wood[0])

    put_row(
        img,
        1,
        22,
        [
            wood[1],
            cream[4], cream[6], white[6], white[6], cream[6], cream[6], cream[5], cream[5], cream[5], cream[4], kin[3],
            wood[0],
        ],
    )
    put_row(
        img,
        1,
        23,
        [
            wood[1],
            cream[4], cream[5], cream[6], cream[5], cream[5], cream[5], cream[4], cream[4], kin[4], kin[3], kin[2],
            wood[0],
        ],
    )
    put_row(
        img,
        1,
        24,
        [
            wood[1],
            kin[2], cream[3], cream[4], cream[3], cream[3], kin[3], kin[3], kin[2], kin[2], kin[2], kin[1],
            wood[0],
        ],
    )

    # --- QUILTED BLANKET ZONE (y=25..40, x=1..14): Rich Crimson/Burgundy Quilt ---
    quilt_rows = [
        # y=25: shadow directly beneath folded cream sheet cuff
        [maple[0], maple[1], brick[1], aka[2], brick[1], maple[1], maple[1], aka[1], maple[1], maple[1], maple[1], brick[1], maple[1], aka[0]],
        # y=26..29: upper diamond-quilted puffs + soft top-left sunlit crimson sheen
        [maple[0], maple[3], brick[4], aka[5], brick[5], maple[4], red[2], brick[4], aka[4], brick[3], maple[3], aka[2], maple[2], aka[0]],
        [maple[0], maple[3], brick[4], brick[4], maple[4], aka[2], brick[4], maple[4], brick[3], aka[2], maple[3], brick[2], maple[2], aka[0]],
        [maple[0], maple[2], brick[3], maple[3], aka[2], maple[2], brick[3], maple[3], aka[2], maple[2], brick[3], aka[2], maple[1], aka[0]],
        [maple[0], maple[2], aka[2], maple[2], red[2], brick[3], maple[2], aka[2], maple[2], brick[3], aka[2], maple[2], maple[1], aka[0]],
        # y=30..33: middle quilted puffs with gentle natural diagonal fold ridge
        [maple[0], maple[3], brick[3], brick[4], aka[4], maple[4], brick[3], aka[3], brick[4], maple[4], brick[3], aka[2], maple[2], aka[0]],
        [maple[0], maple[3], red[2], brick[4], maple[4], brick[3], aka[2], brick[4], maple[4], brick[3], aka[2], maple[2], maple[1], aka[0]],
        [maple[0], maple[2], aka[2], brick[3], maple[3], aka[2], maple[2], brick[3], maple[3], aka[2], maple[2], brick[1], maple[1], aka[0]],
        [maple[0], maple[2], maple[2], aka[2], maple[2], red[2], brick[3], maple[2], aka[2], maple[2], brick[2], maple[2], maple[1], aka[0]],
        # y=34..37: lower quilted puffs shading softly toward footboard
        [maple[0], maple[3], brick[3], brick[4], maple[4], brick[3], red[2], aka[3], brick[3], maple[3], aka[2], maple[2], maple[1], aka[0]],
        [maple[0], maple[2], brick[3], maple[4], brick[3], aka[2], brick[3], maple[3], brick[3], aka[2], maple[2], brick[1], maple[1], aka[0]],
        [maple[0], maple[2], aka[2], maple[3], aka[2], maple[2], aka[2], maple[3], aka[2], maple[2], aka[2], maple[1], maple[1], aka[0]],
        [maple[0], maple[1], maple[2], aka[2], maple[2], maple[2], maple[2], aka[2], maple[2], maple[2], maple[2], maple[1], brick[0], aka[0]],
        # y=38: warm woven burgundy-terracotta border band near foot of quilt
        [maple[0], aka[4], aka[5], brick[5], aka[5], aka[4], aka[5], brick[5], aka[4], brick[4], aka[3], brick[3], maple[1], aka[0]],
        # y=39: lower quilt hem
        [maple[0], maple[2], red[2], maple[3], brick[2], maple[2], red[2], maple[2], aka[2], maple[2], maple[2], maple[1], brick[0], aka[0]],
        # y=40: deep tuck crease against wooden footboard
        [wood[1], maple[0], maple[1], brick[1], maple[1], maple[0], maple[1], maple[1], maple[0], maple[1], maple[0], maple[0], aka[0], wood[0]],
    ]
    for dy, qrow in enumerate(quilt_rows):
        put_row(img, 1, 25 + dy, qrow)

    # --- BOTTOM TILE FOOT (y=41..47): Exact Carved Oak Footboard & Feet from bed-blue ---
    put_row(
        img,
        1,
        41,
        [
            wood[1], cedar[6],
            cedar[5], cedar[5], cedar[5], cedar[4], cedar[4], cedar[4], wood[5], wood[5], wood[5], wood[4],
            cedar[4], wood[0],
        ],
    )
    put_row(
        img,
        1,
        42,
        [
            wood[1], cedar[4],
            wood[5], wood[4], wood[4], wood[4], wood[4], wood[4], wood[4], wood[3], wood[3], wood[3],
            wood[4], wood[0],
        ],
    )
    put_row(
        img,
        1,
        43,
        [
            wood[1], wood[4],
            wood[2], wood[2], wood[2], wood[3],
            wood[4], wood[3],
            wood[2], wood[2], wood[2], wood[3],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        44,
        [
            wood[1], wood[4],
            wood[3], wood[5], wood[5], cedar[4],
            wood[4], wood[3],
            wood[3], wood[4], wood[4], wood[5],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        45,
        [
            wood[0], wood[2],
            wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], dw[1],
            wood[1], dw[0],
        ],
    )
    put_row(img, 1, 46, [wood[0], wood[4], wood[2]])
    hline(img, 4, 11, 46, sh)
    put_row(img, 12, 46, [wood[1], wood[3], dw[0]])

    put_row(img, 1, 47, [dw[0], wood[1], sh])
    put_row(img, 12, 47, [dw[0], dw[0], sh])

    return img


# ===========================================================================
# Shared Right-Edge Dark-Steel Bench Vise & Warm Light-Oak Workbench Family
# ===========================================================================
def draw_right_edge_vise(
    img: Image.Image,
    R: dict[str, list[RGBA]],
    vx: int,
    vy_top: int,
    height: int,
) -> None:
    """
    Subtle, compact dark-steel bench vise neatly tucked on the right side edge
    (2px protrusion at vx..vx+1), keeping the front apron 100% clean and straight.
    """
    steel = R["steel"]
    dw = R["darkwood"]

    # Top outline of steel jaw
    px(img, vx, vy_top, steel[0])
    px(img, vx + 1, vy_top, dw[0])

    # Upper jaw shoulder & guide bar
    px(img, vx, vy_top + 1, steel[4])
    px(img, vx + 1, vy_top + 1, steel[1])

    # Middle steel jaw body + bright machined screw collar
    mid_y = vy_top + height // 2
    for y in range(vy_top + 2, vy_top + height - 1):
        if y == mid_y:
            px(img, vx, y, steel[5])      # steel screw hub glint
            px(img, vx + 1, y, steel[3])  # outer screw knob
        else:
            px(img, vx, y, steel[3] if y < mid_y else steel[2])
            px(img, vx + 1, y, steel[0])

    # Bottom outline of steel jaw
    px(img, vx, vy_top + height - 1, steel[0])
    px(img, vx + 1, vy_top + height - 1, dw[0])


def gen_workbench_1h(R: dict[str, list[RGBA]], tiles_w: int) -> Image.Image:
    """
    Cohesive 1-tile-tall warm light-oak butcher-block workbench family:
      - tiles_w=2 -> fs-p0-work-2x1.png (32x16)
      - tiles_w=3 -> fs-p0-work-3x1.png (48x16)
    Rich warm honey/light-oak tabletop (wood[4..6] + floorwood + subtle cedar/cream[4]
    grain highlights, matching fs-p0-dining-2x1 and fs-p0-counter-3x1), crisp bevelled
    front lip, straight heavy timber apron (NO hanging lump!), right-edge dark-steel vise,
    stout corner legs (+ central brace leg on 3x1) & stretcher bar.
    """
    w = tiles_w * 16
    h = 16
    img = Image.new("RGBA", (w, h), T)

    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    fw = R["floorwood"]

    # Main timber tabletop spans x=0..w-3, leaving x=w-2..w-1 for the neat right-edge steel vise
    rx = w - 3

    # y=1: Crisp north back outline (1px bevelled corners at x=0, rx)
    for x in range(1, rx):
        px(img, x, 1, cedar[0] if x < rx // 2 else wood[0])

    # y=2: Sunlit north bevel highlight (harmonious with dining-2x1 & counter-3x1)
    px(img, 0, 2, cedar[0])
    px(img, rx, 2, wood[0])
    for x in range(1, rx):
        frac = (x - 1) / max(1, rx - 2)
        if frac < 0.25:
            col = cream[4] if (x % 5 in (1, 2)) else cedar[6]
        elif frac < 0.68:
            col = cedar[5]
        else:
            col = cedar[4]
        px(img, x, 2, col)

    # y=3..6: Rich warm light-oak laminated butcher-block strips + breadboard end-cleats
    strip_joints = {
        3: [13, 29] if tiles_w == 3 else [14],
        4: [21, 36] if tiles_w == 3 else [19],
        5: [10, 25, 38] if tiles_w == 3 else [10, 22],
        6: [17, 32] if tiles_w == 3 else [16],
    }
    for y in range(3, 7):
        px(img, 0, y, cedar[0] if y <= 4 else wood[0])
        px(img, rx, y, dw[0] if y >= 5 else wood[0])

        # Left breadboard cleat (x=1..3)
        px(img, 1, y, cedar[6] if y == 3 else cedar[5])
        px(img, 2, y, wood[6] if y in (4, 5) else cedar[5])
        px(img, 3, y, wood[4] if y in (3, 6) else wood[5])

        # Right breadboard cleat (x=rx-3..rx-1)
        px(img, rx - 3, y, wood[4] if y in (3, 6) else wood[5])
        px(img, rx - 2, y, wood[6] if y == 3 else wood[5])
        px(img, rx - 1, y, wood[5] if y <= 4 else wood[4])

        # Laminated warm light-oak strips (x=4..rx-4)
        for x in range(4, rx - 3):
            frac = (x - 4) / max(1, rx - 8)
            if y == 3:
                if frac < 0.32:
                    col = cream[4] if (x % 7 == 2) else cedar[5]
                elif frac < 0.75:
                    col = fw[5] if (x % 6 in (1, 2)) else wood[6]
                else:
                    col = wood[6] if (x % 4 != 0) else wood[5]
            elif y == 4:
                # Subtle warm butcher-block lamination seam & mid-oak strip
                if frac < 0.38:
                    col = fw[4] if (x % 5 != 0) else wood[5]
                elif frac < 0.78:
                    col = wood[6] if (x % 4 == 1) else wood[5]
                else:
                    col = wood[5] if (x % 5 != 0) else wood[4]
            elif y == 5:
                if frac < 0.35:
                    col = cedar[6] if (x % 8 == 3) else cedar[5]
                elif frac < 0.76:
                    col = cedar[5] if (x % 5 in (0, 1)) else fw[4]
                else:
                    col = wood[6] if (x % 3 != 0) else wood[5]
            else:  # y == 6
                if frac < 0.35:
                    col = wood[6] if (x % 4 != 0) else fw[4]
                elif frac < 0.75:
                    col = fw[4] if (x % 5 in (1, 2)) else wood[5]
                else:
                    col = wood[5] if (x % 4 != 0) else wood[4]
            px(img, x, y, col)

        # Staggered vertical butcher-block strip butt-joints (warm wood[4] + sunlit catch)
        for jx in strip_joints[y]:
            if 5 <= jx <= rx - 5:
                px(img, jx, y, wood[4])
                px(img, jx + 1, y, cedar[5] if jx < rx // 2 else wood[6])

    # y=7: Crisp bevelled front lip catching top-left light
    px(img, 0, 7, wood[0])
    px(img, rx, 7, dw[0])
    for x in range(1, rx):
        frac = (x - 1) / max(1, rx - 2)
        if frac < 0.28:
            col = cream[4] if (x % 6 in (1, 2)) else cedar[6]
        elif frac < 0.72:
            col = fw[5] if (x % 5 == 2) else cedar[5]
        else:
            col = cedar[4] if x < rx - 2 else wood[5]
        px(img, x, 7, col)

    # y=8: Thick butcher-block slab front overhang face
    px(img, 0, 8, dw[0])
    px(img, rx, 8, dw[0])
    px(img, 1, 8, cedar[4])
    for x in range(2, rx - 1):
        frac = (x - 2) / max(1, rx - 4)
        if frac < 0.38:
            col = fw[3] if (x % 4 != 0) else wood[5]
        elif frac < 0.78:
            col = wood[5] if (x % 3 != 0) else wood[4]
        else:
            col = wood[4]
        px(img, x, 8, col)
    px(img, rx - 1, 8, wood[3])

    # y=9: Crisp slab underside & cast overhang shadow
    px(img, 0, 9, dw[0])
    px(img, rx, 9, dw[0])
    for x in range(1, rx):
        px(img, x, 9, wood[1] if x < (rx * 2) // 3 else dw[0])

    # Subtle compact dark-steel bench vise neatly tucked on right side edge (x=w-2..w-1, y=3..8)
    draw_right_edge_vise(img, R, w - 2, 3, 6)

    # --- Clean Straight Heavy Timber Apron, Stout Legs & Stretcher Bar (y=10..15) ---
    # Symmetrical 1px inset under slab (x=1..rx-1): NO lumpy hanging front vise blob!
    apron_l = 1
    apron_r = rx - 1
    px(img, apron_l, 10, dw[0])
    px(img, apron_r, 10, dw[0])
    for x in range(apron_l + 1, apron_r):
        frac = (x - apron_l) / max(1, apron_r - apron_l)
        px(img, x, 10, fw[3] if frac < 0.42 else (wood[4] if frac < 0.78 else wood[3]))
    hline(img, apron_l, apron_r, 11, dw[0])

    # Wooden mortise-and-tenon pegs on apron above legs
    peg_xs = [3, apron_r - 2] + ([22] if tiles_w == 3 else [])
    for p_x in peg_xs:
        px(img, p_x, 10, cedar[5])

    # Lower horizontal stretcher bar spanning cleanly between legs (y=13..14; y=12 & y=15 open!)
    for x in range(6, apron_r - 4):
        frac = (x - 6) / max(1, apron_r - 10)
        px(img, x, 13, wood[4] if frac < 0.55 else wood[3])
        px(img, x, 14, dw[0])
    # Subtle mortise shadow next to legs
    px(img, 6, 13, wood[2])
    px(img, apron_r - 5, 13, wood[2])
    if tiles_w == 3:
        px(img, 20, 13, wood[2])
        px(img, 25, 13, wood[2])

    # Stout 5px corner legs (left: x=1..5, right: x=apron_r-4..apron_r, y=11..15)
    for idx, lx in enumerate((apron_l, apron_r - 4)):
        is_right = idx == 1
        for y in range(11, 15):
            put_row(
                img,
                lx,
                y,
                [
                    dw[0],
                    cedar[4] if not is_right else wood[5],
                    fw[3] if not is_right else wood[4],
                    wood[3] if not is_right else wood[2],
                    dw[0],
                ],
            )
        hline(img, lx, lx + 4, 15, dw[0])

    # Central brace leg on 3x1 (4px wide: x=21..24, y=11..15)
    if tiles_w == 3:
        for y in range(11, 15):
            put_row(img, 21, y, [dw[0], wood[5], wood[3], dw[0]])
        hline(img, 21, 24, 15, dw[0])

    return img


# ===========================================================================
# 5. fs-p0-work-3x2.png (48x32)
# ===========================================================================
def gen_workbench_3x2(R: dict[str, list[RGBA]]) -> Image.Image:
    """
    48x32 wide 3/4 craftsman workbench matching fs-p0-work-2x1 and fs-p0-work-3x1:
      - ~19px deep warm light-oak laminated plank tabletop (y=1..20)
      - Fine plank joints + subtle recessed back tool groove (y=3..4)
      - Crisp bevelled front lip & clean straight heavy front apron (NO hanging lump!)
      - Subtle dark-steel right-edge bench vise (x=46..47)
      - Stout square legs + shadowed lower storage shelf
    """
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), T)

    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    fw = R["floorwood"]
    steel = R["steel"]
    yellow = R["yellow"]

    # Main wooden slab spans x=0..45 (rx=45), with neat right-edge steel vise at x=46..47
    rx = 45

    # --- Wide 3/4 Warm Light-Oak Laminated Plank Tabletop (y=1..20, 19px surface depth) ---
    # y=1: North back outline
    for x in range(1, rx):
        px(img, x, 1, cedar[0] if x < rx // 2 else wood[0])

    # y=2: Sunlit north bevel highlight
    px(img, 0, 2, cedar[0])
    px(img, rx, 2, wood[0])
    for x in range(1, rx):
        frac = (x - 1) / (rx - 2)
        if frac < 0.25:
            col = cream[4] if (x % 6 in (1, 2)) else cedar[6]
        elif frac < 0.68:
            col = cedar[5]
        else:
            col = cedar[4]
        px(img, x, 2, col)

    # Full-depth left (x=1..3) and right (x=42..44) breadboard end-cleats (y=3..17)
    for y in range(3, 18):
        px(img, 0, y, cedar[0] if y <= 8 else wood[0])
        px(img, rx, y, dw[0] if y >= 10 else wood[0])
        dowel = y in (5, 9, 13, 16)
        # Left cleat
        px(img, 1, y, cedar[6] if y <= 7 else cedar[5])
        px(img, 2, y, wood[6] if not dowel else cedar[5])
        px(img, 3, y, wood[4] if dowel else wood[5])
        # Right cleat
        px(img, 42, y, wood[4] if dowel else wood[5])
        px(img, 43, y, wood[6] if y <= 8 else wood[5])
        px(img, 44, y, wood[5] if y <= 7 else wood[4])

    # y=3..5: Subtle recessed back tool groove (x=4..41)
    hline(img, 4, 41, 3, wood[2])
    px(img, 4, 3, wood[1])
    px(img, 22, 3, wood[5])  # center divider block
    px(img, 23, 3, wood[1])

    for x in range(4, 42):
        px(img, x, 4, wood[3] if (x % 4 != 0) else wood[4])
    px(img, 22, 4, wood[5])
    # Subtle recessed steel chisel & brass rule resting inside groove
    put_row(img, 8, 4, [steel[4], steel[5], fw[3], fw[4]])
    put_row(img, 29, 4, [yellow[3], yellow[4], yellow[3]])

    # Groove south step-up catchlight onto main oak plank surface
    for x in range(4, 42):
        px(img, x, 5, cedar[6] if x < 16 else (cedar[5] if x < 32 else wood[6]))

    # y=6..17: Wide laminated warm light-oak plank surface (x=4..41)
    seam_rows = {8, 11, 14}
    band_joints = {
        0: [17, 33],  # y=6..8
        1: [11, 27],  # y=9..11
        2: [20, 36],  # y=12..14
        3: [14, 30],  # y=15..17
    }
    for y in range(6, 18):
        band = 0 if y <= 8 else (1 if y <= 11 else (2 if y <= 14 else 3))
        for x in range(4, 42):
            frac = (x - 4) / 37.0
            if y in seam_rows:
                # Fine horizontal plank joint seam
                col = wood[5] if (frac < 0.45 and (x + y) % 5 != 0) else wood[4]
            else:
                if band == 0:
                    if frac < 0.30:
                        col = cream[4] if ((x + y) % 9 == 2) else cedar[5]
                    elif frac < 0.72:
                        col = fw[5] if ((x + y) % 7 in (1, 2)) else wood[6]
                    else:
                        col = wood[6] if ((x + y) % 4 != 0) else wood[5]
                elif band == 1:
                    if frac < 0.35:
                        col = cedar[5] if ((x * 2 + y) % 6 != 0) else fw[4]
                    elif frac < 0.75:
                        col = wood[6] if ((x + y) % 5 != 0) else fw[4]
                    else:
                        col = wood[5]
                elif band == 2:
                    if frac < 0.32:
                        col = cedar[6] if ((x + y * 3) % 11 == 3) else cedar[5]
                    elif frac < 0.74:
                        col = cedar[5] if ((x + y) % 6 in (0, 1)) else wood[6]
                    else:
                        col = wood[6] if (x % 3 != 0) else wood[5]
                else:  # band == 3
                    if frac < 0.34:
                        col = wood[6] if ((x + y) % 5 != 0) else fw[4]
                    elif frac < 0.75:
                        col = fw[4] if ((x + y) % 4 in (1, 2)) else wood[5]
                    else:
                        col = wood[5] if (x % 4 != 0) else wood[4]
            px(img, x, y, col)

        # Staggered vertical plank butt-joints
        for jx in band_joints[band]:
            px(img, jx, y, wood[4])
            px(img, jx + 1, y, cedar[5] if jx < 24 else wood[6])

    # y=18: Crisp bevelled front lip
    px(img, 0, 18, wood[0])
    px(img, rx, 18, dw[0])
    for x in range(1, rx):
        frac = (x - 1) / (rx - 2)
        if frac < 0.28:
            col = cream[4] if (x % 7 in (1, 2)) else cedar[6]
        elif frac < 0.72:
            col = fw[5] if (x % 5 == 2) else cedar[5]
        else:
            col = cedar[4] if x < rx - 2 else wood[5]
        px(img, x, 18, col)

    # y=19..20: Thick laminated butcher-block front edge
    px(img, 0, 19, dw[0])
    px(img, rx, 19, dw[0])
    px(img, 1, 19, cedar[4])
    for x in range(2, rx - 1):
        frac = (x - 2) / (rx - 4)
        px(img, x, 19, fw[3] if frac < 0.42 else (wood[5] if frac < 0.78 else wood[4]))
    px(img, rx - 1, 19, wood[3])

    px(img, 0, 20, dw[0])
    px(img, rx, 20, dw[0])
    for x in range(1, rx):
        px(img, x, 20, wood[3] if x < (rx * 2) // 3 else wood[2])

    # Subtle compact dark-steel bench vise neatly tucked on right side edge (x=46..47, y=11..17)
    draw_right_edge_vise(img, R, 46, 11, 7)

    # --- Clean Straight Heavy Timber Apron, Stout Legs & Shadowed Shelf (y=21..31) ---
    apron_l = 1
    apron_r = rx - 1  # 44

    # y=21: Overhang cast shadow
    px(img, apron_l, 21, dw[0])
    px(img, apron_r, 21, dw[0])
    hline(img, apron_l + 1, apron_r - 1, 21, dw[1])

    # y=22..23: Clean straight heavy mortised timber apron (NO hanging lump!)
    px(img, apron_l, 22, dw[0])
    px(img, apron_r, 22, dw[0])
    for x in range(apron_l + 1, apron_r):
        frac = (x - apron_l) / (apron_r - apron_l)
        px(img, x, 22, fw[3] if frac < 0.42 else (wood[4] if frac < 0.78 else wood[3]))

    px(img, apron_l, 23, dw[0])
    px(img, apron_r, 23, dw[0])
    for x in range(apron_l + 1, apron_r):
        frac = (x - apron_l) / (apron_r - apron_l)
        px(img, x, 23, wood[3] if frac < 0.55 else wood[2])

    # Wooden mortise-and-tenon pegs on apron above legs
    for p_x in (3, 4, 21, 22, 41, 42):
        px(img, p_x, 22, cedar[5])

    # y=24: Crisp straight apron bottom outline
    hline(img, apron_l, apron_r, 24, dw[0])

    # Shadowed lower wooden storage shelf (x=7..38, y=25..29)
    hline(img, 7, 38, 25, dw[0])
    hline(img, 7, 38, 26, dw[1])
    for x in range(7, 39):
        # y=27: recessed slatted oak shelf plane in shadow
        px(img, x, 27, dw[1] if (x % 5 == 0) else (dw[2] if x in (7, 8, 37, 38) else wood[2]))
        # y=28: lit front rail of lower storage shelf
        px(img, x, 28, wood[2] if (x in (7, 8, 37, 38) or x % 5 == 0) else wood[4])
    hline(img, 7, 38, 29, dw[0])

    # Recessed center support post inside shelf cavity (x=21..24, y=25..29)
    for y in range(25, 29):
        put_row(img, 21, y, [dw[0], wood[3], wood[2], dw[0]])
    hline(img, 21, 24, 29, dw[0])

    # Stout 6px square oak corner legs (left: x=1..6, right: x=39..44, y=24..31; y=30..31 open floor)
    for idx, lx in enumerate((1, 39)):
        is_right = idx == 1
        for y in range(24, 31):
            put_row(
                img,
                lx,
                y,
                [
                    dw[0],
                    cedar[4] if not is_right else wood[5],
                    fw[3] if not is_right else wood[4],
                    wood[4] if not is_right else wood[3],
                    wood[3] if not is_right else wood[2],
                    dw[0],
                ],
            )
        hline(img, lx, lx + 5, 31, dw[0])

    return img


# ===========================================================================
# Strict Programmatic QA Verification
# ===========================================================================
def verify_sprite(
    path: Path,
    expected_size: tuple[int, int],
    valid_rgb: set[tuple[int, int, int]],
) -> dict[str, int | str]:
    img = Image.open(path).convert("RGBA")
    if img.size != expected_size:
        raise AssertionError(f"{path.name}: expected size {expected_size}, got {img.size}")

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in valid_rgb:
                palette_violations += 1

    if palette_violations != 0 or alpha_violations != 0 or pure_black != 0:
        raise AssertionError(
            f"{path.name} failed verification: pv={palette_violations}, "
            f"av={alpha_violations}, pb={pure_black}"
        )

    return {
        "path": str(path),
        "size": f"{img.width}x{img.height}",
        "opaque": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def verify_bed_silhouette_match(bed_red_path: Path, bed_blue_path: Path) -> None:
    red_im = Image.open(bed_red_path).convert("RGBA")
    blue_im = Image.open(bed_blue_path).convert("RGBA")
    if red_im.size != blue_im.size:
        raise AssertionError("bed-red and bed-blue sizes differ")
    red_alpha = [a for _, _, _, a in red_im.getdata()]
    blue_alpha = [a for _, _, _, a in blue_im.getdata()]
    if red_alpha != blue_alpha:
        raise AssertionError("bed-red alpha silhouette does not match bed-blue 100%!")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, valid_rgb = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p0-bunk-bed.png", (32, 48), gen_bunk_bed(ramps)),
        ("fs-p0-bed-red.png", (16, 48), gen_bed_red(ramps)),
        ("fs-p0-work-2x1.png", (32, 16), gen_workbench_1h(ramps, 2)),
        ("fs-p0-work-3x1.png", (48, 16), gen_workbench_1h(ramps, 3)),
        ("fs-p0-work-3x2.png", (48, 32), gen_workbench_3x2(ramps)),
    ]

    for filename, expected_size, sprite in specs:
        out_path = OUT_DIR / filename
        sprite.save(out_path, format="PNG")
        res = verify_sprite(out_path, expected_size, valid_rgb)
        print(
            f"PASS {filename:20s} size={res['size']:6s} opaque={res['opaque']:4d} "
            f"palette_violations={res['palette_violations']} "
            f"alpha_violations={res['alpha_violations']} "
            f"pure_black={res['pure_black']}"
        )

    verify_bed_silhouette_match(OUT_DIR / "fs-p0-bed-red.png", OUT_DIR / "fs-p0-bed-blue.png")
    print("SILHOUETTE_MATCH fs-p0-bed-red.png == fs-p0-bed-blue.png (100% alpha match)")


if __name__ == "__main__":
    main()
