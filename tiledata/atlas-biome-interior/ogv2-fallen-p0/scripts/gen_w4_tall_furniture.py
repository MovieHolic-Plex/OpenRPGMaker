#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator:
Wave 4 — Medieval-fantasy RPG interior tall furniture & centerpiece sprites (1x PNGs)
for OpenRPGMaker's Fallen Star (atlas_biome_interior P0 remake).

Generates 6 sprites into ../pieces/:
  1. fs-p0-bed-red.png      (16x48)
  2. fs-p0-bunk-bed.png     (32x48)
  3. fs-p0-bookshelf-3w.png (48x48)
  4. fs-p0-wardrobe.png     (16x32)
  5. fs-p0-dresser.png      (32x32)
  6. fs-p0-clock.png        (16x32)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
BATCH_DIR = REPO_ROOT / "tiledata/atlas-biome-interior/ogv2-fallen-p0"
OUT_DIR = BATCH_DIR / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_palette(path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed_rgb.add(rgb)
        ramps[name] = cols
    return ramps, allowed_rgb


RAMPS, ALLOWED_RGB = load_palette(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    return RAMPS[ramp][idx]


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def px(img: Image.Image, x: int, y: int, col: RGBA) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: RGBA) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: RGBA) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: RGBA) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, col)


# ---------------------------------------------------------------------------
# 1. fs-p0-bed-red.png (16x48) — 1x3 full medieval bed with crimson/wine quilt
# ---------------------------------------------------------------------------
def build_bed_red() -> Image.Image:
    img = new_canvas(16, 48)

    # Headboard posts (x=1..2 and x=13..14, y=8..20)
    # Finial caps
    px(img, 1, 8, c("wood", 1))
    px(img, 2, 8, c("wood", 1))
    px(img, 13, 8, c("wood", 1))
    px(img, 14, 8, c("darkwood", 0))

    px(img, 1, 9, c("cedar", 5))
    px(img, 2, 9, c("cedar", 4))
    px(img, 13, 9, c("cedar", 4))
    px(img, 14, 9, c("wood", 2))

    px(img, 1, 10, c("wood", 1))
    px(img, 2, 10, c("darkwood", 2))
    px(img, 13, 10, c("darkwood", 2))
    px(img, 14, 10, c("darkwood", 0))

    # Stepped carved headboard crown (x=3..12, y=8..11)
    hline(img, 5, 10, 8, c("wood", 0))
    px(img, 4, 9, c("wood", 0))
    hline(img, 5, 8, 9, c("cedar", 5))
    hline(img, 9, 10, 9, c("cedar", 4))
    px(img, 11, 9, c("wood", 0))

    px(img, 3, 10, c("wood", 0))
    hline(img, 4, 7, 10, c("cedar", 5))
    hline(img, 8, 11, 10, c("cedar", 4))
    px(img, 12, 10, c("darkwood", 1))

    hline(img, 3, 7, 11, c("cedar", 5))
    hline(img, 8, 12, 11, c("cedar", 4))

    # Post shafts & headboard panel (y=11..19)
    for y in range(11, 20):
        px(img, 1, y, c("wood", 0))
        px(img, 2, y, c("cedar", 4) if y < 16 else c("wood", 5))
        px(img, 13, y, c("wood", 4) if y < 16 else c("wood", 3))
        px(img, 14, y, c("darkwood", 0))

    hline(img, 3, 12, 12, c("darkwood", 2))
    rect(img, 3, 13, 12, 18, c("wood", 4))
    vline(img, 3, 13, 18, c("wood", 5))
    vline(img, 12, 13, 18, c("wood", 2))
    # Recessed bevelled inner panel
    hline(img, 4, 11, 13, c("darkwood", 2))
    vline(img, 4, 13, 17, c("darkwood", 2))
    rect(img, 5, 14, 10, 17, c("wood", 5))
    hline(img, 5, 9, 14, c("cedar", 3))
    vline(img, 5, 14, 16, c("cedar", 3))
    vline(img, 8, 14, 17, c("wood", 4))
    hline(img, 5, 11, 18, c("cedar", 3))
    vline(img, 11, 14, 18, c("wood", 3))
    hline(img, 3, 12, 19, c("wood", 3))

    # Shadow below headboard
    px(img, 1, 20, c("wood", 0))
    hline(img, 2, 13, 20, c("darkwood", 1))
    px(img, 14, 20, c("darkwood", 0))

    # Bedframe side rails & cream sheet base around pillow (y=21..26)
    for y in range(21, 27):
        px(img, 1, y, c("wood", 0))
        px(img, 2, y, c("wood", 5))
        hline(img, 3, 12, y, c("cream", 3) if y < 24 else c("cream", 2))
        px(img, 13, y, c("wood", 3))
        px(img, 14, y, c("darkwood", 0))

    # Plump cream pillow (x=3..12, y=21..26)
    hline(img, 4, 11, 21, c("cream", 2))
    px(img, 3, 22, c("cream", 2))
    hline(img, 4, 9, 22, c("cream", 6))
    hline(img, 10, 11, 22, c("cream", 5))
    px(img, 12, 22, c("cream", 2))

    px(img, 3, 23, c("cream", 3))
    hline(img, 4, 6, 23, c("cream", 6))
    hline(img, 7, 8, 23, c("cream", 4))  # soft center dimple
    hline(img, 9, 11, 23, c("cream", 5))
    px(img, 12, 23, c("cream", 1))

    px(img, 3, 24, c("cream", 2))
    hline(img, 4, 9, 24, c("cream", 5))
    hline(img, 10, 11, 24, c("cream", 4))
    px(img, 12, 24, c("cream", 1))

    px(img, 3, 25, c("cream", 1))
    hline(img, 4, 10, 25, c("cream", 3))
    px(img, 11, 25, c("cream", 2))
    px(img, 12, 25, c("cream", 0))

    hline(img, 4, 11, 26, c("cream", 1))

    # Folded cream turn-down sheet (y=27..30)
    for y in range(27, 31):
        px(img, 1, y, c("wood", 0))
        px(img, 14, y, c("darkwood", 0))
    hline(img, 2, 9, 27, c("cream", 6))
    hline(img, 10, 13, 27, c("cream", 5))
    hline(img, 2, 8, 28, c("cream", 5))
    hline(img, 9, 12, 28, c("cream", 4))
    px(img, 13, 28, c("cream", 3))
    hline(img, 2, 9, 29, c("cream", 3))
    hline(img, 10, 13, 29, c("cream", 2))
    # Tuck shadow onto crimson blanket
    hline(img, 2, 13, 30, c("maple", 1))

    # Rich crimson/wine quilted blanket (y=31..42, x=1..14)
    for y in range(31, 43):
        px(img, 1, y, c("maple", 0))
        px(img, 14, y, c("aka", 0))

    rect(img, 2, 31, 13, 39, c("maple", 3))
    # Top-left warm lit blanket surface
    rect(img, 2, 31, 8, 36, c("maple", 4))
    hline(img, 3, 7, 31, c("aka", 5))
    hline(img, 2, 6, 32, c("aka", 4))
    # Right-side deeper wine shading
    rect(img, 12, 31, 13, 39, c("maple", 2))
    vline(img, 13, 33, 39, c("maple", 1))

    # Quilted vertical channel stitching & soft folds (x=5 and x=9)
    for y in range(32, 40):
        px(img, 5, y, c("maple", 2))
        px(img, 6, y, c("aka", 4) if y < 37 else c("maple", 4))
        px(img, 9, y, c("maple", 2))
        px(img, 10, y, c("maple", 4) if y < 36 else c("brick", 3))
        if y in (34, 37):
            # Subtle horizontal quilt stitch tufts
            px(img, 4, y, c("brick", 3))
            px(img, 8, y, c("brick", 3))

    # Diagonal fabric fold highlight near lower-left
    px(img, 3, 37, c("aka", 4))
    px(img, 4, 38, c("aka", 4))
    hline(img, 3, 9, 40, c("maple", 4))
    hline(img, 10, 12, 40, c("maple", 2))
    px(img, 13, 40, c("maple", 1))

    # End tuck before footboard
    hline(img, 2, 11, 41, c("maple", 2))
    hline(img, 12, 13, 41, c("maple", 1))
    hline(img, 2, 13, 42, c("maple", 0))

    # Carved wooden footboard (y=43..47, x=1..14)
    px(img, 1, 43, c("wood", 1))
    px(img, 2, 43, c("cedar", 5))
    hline(img, 3, 9, 43, c("cedar", 4))
    hline(img, 10, 12, 43, c("cedar", 3))
    px(img, 13, 43, c("cedar", 4))
    px(img, 14, 43, c("darkwood", 0))

    for y in (44, 45):
        px(img, 1, y, c("wood", 0))
        px(img, 2, y, c("wood", 5))
        hline(img, 3, 12, y, c("wood", 4) if y == 44 else c("wood", 3))
        px(img, 13, y, c("wood", 3))
        px(img, 14, y, c("darkwood", 0))
    hline(img, 4, 9, 44, c("cedar", 3))
    hline(img, 3, 12, 45, c("darkwood", 2))

    # Legs & under-bed shadow (y=46..47)
    px(img, 1, 46, c("wood", 0))
    px(img, 2, 46, c("wood", 3))
    hline(img, 3, 12, 46, c("ink", 0))
    px(img, 13, 46, c("wood", 2))
    px(img, 14, 46, c("darkwood", 0))

    px(img, 1, 47, c("darkwood", 0))
    px(img, 2, 47, c("darkwood", 1))
    px(img, 13, 47, c("darkwood", 1))
    px(img, 14, 47, c("darkwood", 0))

    return img


# ---------------------------------------------------------------------------
# 2. fs-p0-bunk-bed.png (32x48) — 2x3 sturdy barracks/inn double-deck bunk bed
# ---------------------------------------------------------------------------
def build_bunk_bed() -> Image.Image:
    img = new_canvas(32, 48)

    # Back-left (x=1..3) and back-right (x=23..25) timber posts & finials (y=0..13)
    for px0, is_left in ((1, True), (23, False)):
        px(img, px0, 0, c("wood", 0))
        px(img, px0 + 1, 0, c("cedar", 5) if is_left else c("cedar", 4))
        px(img, px0 + 2, 0, c("darkwood", 1))

        px(img, px0, 1, c("wood", 0))
        px(img, px0 + 1, 1, c("cedar", 5))
        px(img, px0 + 2, 1, c("wood", 4) if is_left else c("wood", 3))

        px(img, px0, 2, c("wood", 0))
        px(img, px0 + 1, 2, c("darkwood", 2))
        px(img, px0 + 2, 2, c("darkwood", 1))

        for y in range(3, 14):
            px(img, px0, y, c("wood", 0))
            px(img, px0 + 1, y, c("wood", 5) if is_left else c("wood", 4))
            px(img, px0 + 2, y, c("wood", 3) if is_left else c("darkwood", 0))

    # Upper back rail (x=4..22, y=2..5)
    hline(img, 4, 22, 2, c("wood", 0))
    hline(img, 4, 15, 3, c("cedar", 4))
    hline(img, 16, 22, 3, c("cedar", 3))
    hline(img, 4, 22, 4, c("wood", 4))
    hline(img, 4, 22, 5, c("darkwood", 1))

    # Upper bunk mattress, cream pillow & folded navy/warm-tan blanket (x=4..22, y=6..16)
    rect(img, 4, 6, 22, 16, c("cream", 3))
    # Plump cream pillow (x=4..9, y=6..13)
    hline(img, 5, 8, 6, c("cream", 2))
    rect(img, 4, 7, 9, 12, c("cream", 5))
    rect(img, 5, 7, 8, 10, c("cream", 6))
    px(img, 7, 9, c("cream", 4))
    vline(img, 9, 8, 12, c("cream", 3))
    hline(img, 4, 9, 12, c("cream", 3))
    hline(img, 5, 9, 13, c("cream", 1))

    # Folded cream turn-down sheet (x=10..11, y=6..16)
    vline(img, 10, 6, 16, c("cream", 6))
    vline(img, 11, 6, 16, c("cream", 4))
    px(img, 10, 6, c("cream", 3))
    px(img, 11, 6, c("cream", 2))

    # Navy blanket with warm-tan stripe (x=12..22, y=6..16)
    rect(img, 12, 6, 22, 16, c("navy", 2))
    hline(img, 12, 22, 6, c("navy", 0))
    rect(img, 12, 7, 18, 11, c("navy", 3))
    hline(img, 13, 17, 7, c("navy", 4))
    # Blanket fold creases
    vline(img, 15, 8, 15, c("navy", 1))
    vline(img, 16, 8, 13, c("navy", 3))
    # Warm-tan woven blanket border stripe (x=19..20)
    vline(img, 19, 7, 16, c("cedar", 5))
    vline(img, 20, 7, 16, c("straw", 3))
    px(img, 19, 7, c("cream", 5))
    vline(img, 22, 7, 16, c("navy", 1))

    # Front-left (x=1..3) and front-right (x=23..25) corner posts with finials (y=11..47)
    for px0, is_left in ((1, True), (23, False)):
        px(img, px0, 11, c("wood", 1))
        px(img, px0 + 1, 11, c("cedar", 6) if is_left else c("cedar", 5))
        px(img, px0 + 2, 11, c("darkwood", 1))

        px(img, px0, 12, c("wood", 0))
        px(img, px0 + 1, 12, c("cedar", 5))
        px(img, px0 + 2, 12, c("cedar", 3) if is_left else c("wood", 3))

        px(img, px0, 13, c("wood", 0))
        px(img, px0 + 1, 13, c("yellow", 3))  # subtle brass collar ring
        px(img, px0 + 2, 13, c("yellow", 1))

        for y in range(14, 48):
            px(img, px0, y, c("wood", 0))
            px(img, px0 + 1, y, c("cedar", 4) if is_left else c("wood", 4))
            px(img, px0 + 2, y, c("wood", 3) if is_left else c("darkwood", 0))
        # Foot brass trim & darkwood base
        px(img, px0 + 1, 45, c("yellow", 3))
        px(img, px0 + 2, 45, c("yellow", 1))
        hline(img, px0, px0 + 2, 47, c("darkwood", 0))

    # Upper bunk safety rail & side board (x=4..22, y=14..22)
    hline(img, 4, 15, 14, c("cedar", 5))
    hline(img, 16, 22, 14, c("cedar", 4))
    hline(img, 4, 22, 15, c("wood", 3))
    # Safety rail vertical spindles at y=16 (bedding peeks through between spindles!)
    for sx in (4, 8, 13, 18, 22):
        px(img, sx, 16, c("wood", 4))
        px(img, sx + 1 if sx < 22 else sx, 16, c("darkwood", 2))

    # Solid carved bunk apron (y=17..22)
    hline(img, 4, 15, 17, c("cedar", 5))
    hline(img, 16, 22, 17, c("cedar", 4))
    rect(img, 4, 18, 22, 20, c("wood", 4))
    hline(img, 4, 22, 18, c("wood", 5))
    # Carved diamond medallion in center of upper apron
    px(img, 13, 18, c("cedar", 5))
    hline(img, 12, 14, 19, c("cedar", 5))
    px(img, 13, 19, c("wood", 3))
    px(img, 13, 20, c("cedar", 4))
    hline(img, 4, 22, 21, c("wood", 2))
    hline(img, 4, 22, 22, c("darkwood", 0))

    # Recessed lower bunk shadow & back wall depth (x=4..22, y=23..27)
    hline(img, 4, 22, 23, c("ink", 0))
    hline(img, 4, 22, 24, c("darkwood", 0))
    hline(img, 4, 22, 25, c("darkwood", 1))
    hline(img, 4, 22, 26, c("darkwood", 2))

    # Lower bunk mattress, second pillow & warm-tan/navy blanket (x=4..22, y=27..38)
    rect(img, 4, 27, 22, 38, c("cream", 2))
    hline(img, 4, 22, 27, c("cream", 0))  # upper-bunk overhang shadow

    # Lower cream pillow (x=4..9, y=28..35)
    hline(img, 5, 8, 28, c("cream", 1))
    rect(img, 4, 29, 9, 34, c("cream", 4))
    rect(img, 5, 30, 8, 32, c("cream", 5))
    vline(img, 9, 29, 34, c("cream", 2))
    hline(img, 4, 9, 34, c("cream", 2))
    hline(img, 5, 9, 35, c("cream", 0))

    # Lower folded sheet (x=10..11, y=27..38)
    vline(img, 10, 28, 38, c("cream", 5))
    vline(img, 11, 28, 38, c("cream", 3))
    px(img, 10, 28, c("cream", 3))
    px(img, 11, 28, c("cream", 1))

    # Lower blanket: warm tan/cedar wool with navy stripe (x=12..22, y=27..38)
    rect(img, 12, 27, 22, 38, c("cedar", 3))
    hline(img, 12, 22, 27, c("darkwood", 2))
    hline(img, 12, 22, 28, c("wood", 4))
    rect(img, 12, 30, 18, 36, c("cedar", 4))
    hline(img, 13, 17, 31, c("cedar", 5))
    vline(img, 15, 29, 37, c("wood", 4))
    vline(img, 16, 30, 36, c("cedar", 5))
    # Navy accent stripe at x=19..20
    vline(img, 19, 28, 38, c("navy", 3))
    vline(img, 20, 28, 38, c("navy", 1))
    px(img, 19, 28, c("navy", 1))
    vline(img, 22, 28, 38, c("wood", 3))

    # Lower bunk wooden rail & floor shadow (x=4..22, y=39..45)
    hline(img, 4, 15, 39, c("cedar", 4))
    hline(img, 16, 22, 39, c("cedar", 3))
    rect(img, 4, 40, 22, 42, c("wood", 4))
    hline(img, 4, 22, 42, c("wood", 3))
    hline(img, 4, 22, 43, c("darkwood", 2))
    hline(img, 4, 22, 44, c("darkwood", 0))
    hline(img, 4, 22, 45, c("ink", 0))

    # Sturdy wooden ladder attached neatly on right side (x=25..30, y=14..47)
    # Left stile x=25..26, right stile x=29..30
    px(img, 25, 14, c("cedar", 5))
    px(img, 26, 14, c("wood", 3))
    px(img, 29, 14, c("cedar", 4))
    px(img, 30, 14, c("darkwood", 0))

    for y in range(15, 48):
        px(img, 25, y, c("cedar", 4) if y % 6 != 0 else c("wood", 5))
        px(img, 26, y, c("wood", 2))
        px(img, 29, y, c("wood", 4))
        px(img, 30, y, c("darkwood", 0))

    # 5 horizontal ladder rungs across x=26..29
    for ry in (18, 24, 30, 36, 42):
        hline(img, 26, 29, ry, c("cedar", 5))
        px(img, 29, ry, c("cedar", 4))
        hline(img, 26, 29, ry + 1, c("wood", 3))
        hline(img, 26, 28, ry + 2, c("darkwood", 0))
        # Clear open space below shadow except on stiles
        hline(img, 27, 28, ry + 2, TRANSPARENT)
        px(img, 26, ry + 2, c("darkwood", 0))

    hline(img, 25, 26, 47, c("darkwood", 0))
    hline(img, 29, 30, 47, c("darkwood", 0))

    return img


# ---------------------------------------------------------------------------
# 3. fs-p0-bookshelf-3w.png (48x48) — 3x3 grand scholar's library bookcase
# ---------------------------------------------------------------------------
def draw_tome(
    img: Image.Image,
    x: int,
    w: int,
    y_bot: int,
    h: int,
    ramp: str,
    hi: int,
    mid: int,
    sh: int,
    band: RGBA | None = None,
    page_top: bool = True,
) -> None:
    y_top = y_bot - h + 1
    for y in range(y_top, y_bot + 1):
        px(img, x, y, c(ramp, hi))
        for xm in range(x + 1, x + w - 1):
            px(img, xm, y, c(ramp, mid))
        px(img, x + w - 1, y, c(ramp, sh))
    if page_top and w >= 2:
        for xm in range(x, x + w - 1):
            px(img, xm, y_top, c("cream", 4) if xm == x else c("cream", 3))
    if band is not None:
        by1 = y_top + 2
        by2 = y_bot - 1
        for xm in range(x, x + w - 1):
            if by1 <= y_bot:
                px(img, xm, by1, band)
            if h >= 7 and by2 > by1 + 1:
                px(img, xm, by2, band)


def build_bookshelf_3w() -> Image.Image:
    img = new_canvas(48, 48)

    # Moulded 3/4 wooden top plane (y=6..13)
    hline(img, 2, 45, 6, c("wood", 0))
    for y in (7, 8, 9):
        px(img, 1, y, c("wood", 0))
        hline(img, 2, 24, y, c("cedar", 4) if y != 8 else c("wood", 5))
        hline(img, 25, 45, y, c("cedar", 3) if y != 8 else c("wood", 4))
        px(img, 46, y, c("darkwood", 0))

    # Projecting cornice crown (y=10..12, x=0..47)
    px(img, 0, 10, c("wood", 0))
    hline(img, 1, 28, 10, c("cedar", 6))
    hline(img, 29, 46, 10, c("cedar", 5))
    px(img, 47, 10, c("darkwood", 0))

    px(img, 0, 11, c("wood", 0))
    for x in range(1, 47):
        # Carved dentil trim
        px(img, x, 11, c("cedar", 4) if x % 2 == 1 else c("wood", 3))
    px(img, 47, 11, c("darkwood", 0))

    px(img, 1, 12, c("wood", 0))
    hline(img, 2, 45, 12, c("wood", 3))
    px(img, 46, 12, c("darkwood", 0))

    px(img, 1, 13, c("wood", 0))
    hline(img, 2, 45, 13, c("darkwood", 1))
    px(img, 46, 13, c("darkwood", 0))

    # Props resting on 3/4 top plane:
    # (a) Rolled parchment scroll on left-top (x=8..14, y=6..9)
    hline(img, 8, 13, 7, c("cream", 6))
    hline(img, 8, 13, 8, c("cream", 4))
    px(img, 14, 7, c("cream", 3))
    px(img, 14, 8, c("darkwood", 2))
    # Crimson ribbon tie
    px(img, 11, 7, c("aka", 4))
    px(img, 11, 8, c("maple", 2))
    hline(img, 9, 14, 9, c("wood", 3))

    # (b) Lit scholar's brass candle on right-top (x=35..39, y=2..9)
    px(img, 37, 2, c("orange", 4))
    px(img, 37, 3, c("yellow", 5))
    px(img, 36, 4, c("orange", 4))
    px(img, 37, 4, c("yellow", 5))
    hline(img, 36, 37, 5, c("cream", 6))
    hline(img, 36, 37, 6, c("cream", 5))
    px(img, 38, 6, c("cream", 3))
    hline(img, 36, 37, 7, c("cream", 4))
    px(img, 38, 7, c("cream", 2))
    hline(img, 35, 39, 8, c("yellow", 4))
    px(img, 39, 8, c("yellow", 2))
    hline(img, 35, 39, 9, c("yellow", 1))

    # Recessed warm darkwood interior background (y=14..42, x=2..45) — ZERO #000000!
    rect(img, 2, 14, 45, 42, c("darkwood", 1))
    for sy_top, sy_bot in ((14, 22), (25, 32), (35, 42)):
        hline(img, 2, 45, sy_top, c("darkwood", 0))
        hline(img, 2, 45, sy_top + 1, c("darkwood", 0))
        hline(img, 2, 45, sy_bot - 1, c("darkwood", 2))
        hline(img, 2, 45, sy_bot, c("darkwood", 2))
        # Subtle vertical plank seams on back wall
        for vx in (9, 21, 26, 38):
            vline(img, vx, sy_top + 2, sy_bot - 2, c("ink", 0))

    # Shelf horizontal planks (y=23..24 and y=33..34)
    for sy in (23, 33):
        hline(img, 2, 30, sy, c("cedar", 4))
        hline(img, 31, 45, sy, c("wood", 5))
        hline(img, 2, 45, sy + 1, c("wood", 3))

    # --- Populate 3 Bays x 3 Shelves with medieval tomes & props ---
    # Bay L: x=4..14 | Bay C: x=17..30 | Bay R: x=33..43

    # [Top-Left] x=4..14, y_bot=22
    draw_tome(img, 4, 2, 22, 7, "moss", 4, 3, 1, c("yellow", 3))
    draw_tome(img, 6, 3, 22, 8, "brick", 5, 3, 1, c("cream", 4))
    draw_tome(img, 9, 2, 22, 7, "navy", 4, 3, 1, c("yellow", 3))
    # Tilted ochre tome leaning from x=11..14
    for i, ty in enumerate(range(16, 23)):
        bx = 11 + (i // 3)
        px(img, bx, ty, c("yellow", 4) if i > 0 else c("cream", 4))
        px(img, bx + 1, ty, c("orange", 2))

    # [Top-Center] x=17..30, y_bot=22
    draw_tome(img, 17, 3, 22, 8, "navy", 4, 2, 0, c("yellow", 4))
    draw_tome(img, 20, 2, 22, 6, "cream", 5, 4, 2, c("aka", 3), page_top=False)
    draw_tome(img, 22, 2, 22, 7, "aka", 5, 3, 1, c("yellow", 3))
    # Small brass orb / globe on darkwood stand (x=25..29, y=16..22)
    hline(img, 26, 28, 22, c("wood", 5))
    px(img, 27, 21, c("yellow", 2))
    hline(img, 26, 28, 17, c("yellow", 4))
    hline(img, 25, 29, 18, c("yellow", 3))
    px(img, 26, 18, c("yellow", 5))
    px(img, 27, 18, c("teal", 3))
    px(img, 28, 18, c("teal", 2))
    hline(img, 25, 29, 19, c("yellow", 2))
    px(img, 26, 19, c("teal", 3))
    px(img, 27, 19, c("teal", 1))
    hline(img, 26, 28, 20, c("yellow", 2))

    # [Top-Right] x=33..43, y_bot=22
    # Horizontal stacked books (x=33..37, y=19..22) + small glass potion bottle (y=15..18)
    hline(img, 33, 37, 22, c("brick", 3))
    hline(img, 33, 36, 21, c("cream", 5))
    px(img, 37, 21, c("brick", 4))
    hline(img, 33, 37, 20, c("moss", 2))
    hline(img, 34, 37, 19, c("cream", 4))
    px(img, 33, 19, c("moss", 4))
    # Tiny alchemical glass bottle on stack
    px(img, 35, 15, c("cream", 4))
    hline(img, 34, 36, 16, c("glass", 5))
    px(img, 34, 17, c("glass", 5))
    px(img, 35, 17, c("teal", 3))
    px(img, 36, 17, c("glass", 2))
    hline(img, 34, 36, 18, c("teal", 1))
    # Upright tomes beside stack
    draw_tome(img, 38, 2, 22, 7, "cha", 6, 4, 2, c("yellow", 3))
    draw_tome(img, 40, 2, 22, 8, "blue", 4, 2, 1, c("cream", 4))
    draw_tome(img, 42, 2, 22, 6, "maple", 4, 3, 1)

    # [Middle-Left] x=4..14, y_bot=32
    draw_tome(img, 4, 3, 32, 7, "cha", 6, 4, 2, c("yellow", 3))
    draw_tome(img, 7, 2, 32, 6, "midori", 5, 3, 1)
    draw_tome(img, 9, 2, 32, 7, "brick", 5, 3, 1, c("cream", 4))
    draw_tome(img, 11, 2, 32, 5, "cream", 5, 3, 1, page_top=False)
    draw_tome(img, 13, 2, 32, 7, "navy", 4, 2, 1, c("yellow", 3))

    # [Middle-Center] x=17..30, y_bot=32
    draw_tome(img, 17, 2, 32, 7, "aka", 5, 3, 1, c("yellow", 3))
    draw_tome(img, 19, 3, 32, 7, "moss", 4, 2, 0, c("yellow", 4))
    draw_tome(img, 22, 2, 32, 6, "orange", 4, 2, 1)
    draw_tome(img, 24, 2, 32, 7, "navy", 4, 3, 1, c("cream", 4))
    # Rolled parchment scrolls pigeonholed at x=26..30, y=28..32
    for sx, sy in ((26, 30), (28, 30), (27, 28)):
        rect(img, sx, sy, sx + 1, sy + 1, c("cream", 5))
        px(img, sx + 1, sy + 1, c("darkwood", 2))
        px(img, sx, sy + 2 if sy + 2 <= 32 else sy + 1, c("cream", 3))
    px(img, 27, 29, c("aka", 3))

    # [Middle-Right] x=33..43, y_bot=32
    draw_tome(img, 33, 2, 32, 7, "navy", 4, 3, 1, c("yellow", 3))
    draw_tome(img, 35, 3, 32, 7, "maple", 4, 2, 0, c("yellow", 4))
    draw_tome(img, 38, 2, 32, 6, "cream", 5, 4, 2, c("brick", 3), page_top=False)
    # Leaning moss green tome at x=40..43
    for i, ty in enumerate(range(26, 33)):
        bx = 40 + (i // 3)
        px(img, bx, ty, c("moss", 4) if i > 0 else c("cream", 4))
        px(img, bx + 1, ty, c("moss", 2))

    # [Bottom-Left] x=4..14, y_bot=42 (heavy folios)
    draw_tome(img, 4, 3, 42, 7, "navy", 4, 2, 0, c("yellow", 3))
    draw_tome(img, 7, 3, 42, 7, "brick", 5, 3, 1, c("cream", 4))
    draw_tome(img, 10, 2, 42, 6, "yellow", 4, 2, 1)
    draw_tome(img, 12, 3, 42, 7, "cha", 5, 3, 1, c("yellow", 4))

    # [Bottom-Center] x=17..30, y_bot=42
    draw_tome(img, 17, 3, 42, 7, "moss", 4, 2, 0, c("cream", 4))
    draw_tome(img, 20, 3, 42, 7, "aka", 5, 3, 1, c("yellow", 4))
    draw_tome(img, 23, 2, 42, 6, "blue", 4, 2, 1)
    # Stacked wide atlas folios (x=25..30, y=38..42)
    hline(img, 25, 30, 42, c("cha", 3))
    hline(img, 25, 29, 41, c("cream", 5))
    px(img, 30, 41, c("cha", 5))
    hline(img, 25, 30, 40, c("cha", 4))
    hline(img, 26, 30, 39, c("cream", 6))
    px(img, 25, 39, c("navy", 4))
    hline(img, 25, 30, 38, c("navy", 2))

    # [Bottom-Right] x=33..43, y_bot=42
    draw_tome(img, 33, 3, 42, 7, "cream", 5, 3, 1, c("aka", 3), page_top=False)
    draw_tome(img, 36, 2, 42, 6, "midori", 5, 3, 1)
    draw_tome(img, 38, 3, 42, 7, "brick", 4, 2, 1, c("yellow", 3))
    # Small archival wooden chest/box (x=41..43, y=38..42)
    hline(img, 41, 43, 38, c("cedar", 5))
    rect(img, 41, 39, 43, 42, c("wood", 4))
    px(img, 42, 40, c("yellow", 4))
    vline(img, 43, 39, 42, c("darkwood", 2))

    # --- 4 Carved Vertical Pilasters (y=14..42) ---
    # Outer-left x=1..3
    for y in range(14, 43):
        px(img, 1, y, c("wood", 0))
        px(img, 2, y, c("cedar", 4))
        px(img, 3, y, c("wood", 3))
    # Inner-left x=15..16 & Inner-right x=31..32
    for px0 in (15, 31):
        for y in range(14, 43):
            px(img, px0, y, c("cedar", 4) if y not in (23, 33) else c("cedar", 5))
            px(img, px0 + 1, y, c("wood", 3))
        # Carved capitals & bases
        hline(img, px0, px0 + 1, 14, c("cedar", 5))
        hline(img, px0, px0 + 1, 15, c("wood", 2))
        hline(img, px0, px0 + 1, 42, c("cedar", 4))
    # Outer-right x=44..46
    for y in range(14, 43):
        px(img, 44, y, c("wood", 5))
        px(img, 45, y, c("wood", 3))
        px(img, 46, y, c("darkwood", 0))

    hline(img, 2, 3, 14, c("cedar", 5))
    hline(img, 44, 45, 14, c("cedar", 4))

    # --- Carved Plinth Base (y=43..47) ---
    px(img, 0, 43, c("wood", 0))
    hline(img, 1, 28, 43, c("cedar", 5))
    hline(img, 29, 46, 43, c("cedar", 4))
    px(img, 47, 43, c("darkwood", 0))

    for y in (44, 45):
        px(img, 1, y, c("wood", 0))
        hline(img, 2, 45, y, c("wood", 4) if y == 44 else c("wood", 3))
        px(img, 46, y, c("darkwood", 0))
    # Recessed plinth grooves under each bay
    for bx1, bx2 in ((5, 13), (18, 29), (34, 42)):
        hline(img, bx1, bx2, 45, c("darkwood", 2))

    # Bracket feet & recessed kickplate shadow (y=46..47)
    hline(img, 2, 45, 46, c("ink", 0))
    for fx1, fx2 in ((1, 4), (14, 17), (30, 33), (43, 46)):
        hline(img, fx1, fx2, 46, c("wood", 3))
        px(img, fx1, 46, c("wood", 0) if fx1 == 1 else c("wood", 4))
        px(img, fx2, 46, c("darkwood", 0))
        hline(img, fx1, fx2, 47, c("darkwood", 0))
        hline(img, fx1 + 1, fx2 - 1, 47, c("darkwood", 1))

    return img


# ---------------------------------------------------------------------------
# 4. fs-p0-wardrobe.png (16x32) — 1x2 medieval oak double-door wardrobe
# ---------------------------------------------------------------------------
def build_wardrobe() -> Image.Image:
    img = new_canvas(16, 32)

    # 3/4 Top plane & moulded cornice (y=0..5)
    hline(img, 2, 13, 0, c("wood", 0))
    for y in (1, 2):
        px(img, 1, y, c("wood", 0))
        hline(img, 2, 9, y, c("cedar", 4) if y == 1 else c("cedar", 5))
        hline(img, 10, 13, y, c("cedar", 3) if y == 1 else c("cedar", 4))
        px(img, 14, y, c("darkwood", 0))

    # Projecting cornice crown (x=0..15, y=3..4)
    px(img, 0, 3, c("wood", 0))
    hline(img, 1, 9, 3, c("cedar", 6))
    hline(img, 10, 14, 3, c("cedar", 5))
    px(img, 15, 3, c("darkwood", 0))

    px(img, 0, 4, c("wood", 0))
    hline(img, 1, 8, 4, c("wood", 5))
    hline(img, 9, 14, 4, c("wood", 4))
    px(img, 15, 4, c("darkwood", 0))

    # Under-cornice shadow (y=5)
    px(img, 1, 5, c("wood", 0))
    hline(img, 2, 13, 5, c("darkwood", 1))
    px(img, 14, 5, c("darkwood", 0))

    # Double doors body (y=6..26, x=1..14)
    rect(img, 2, 6, 13, 26, c("wood", 4))
    for y in range(6, 27):
        px(img, 1, y, c("wood", 0))
        px(img, 2, y, c("cedar", 4))
        px(img, 6, y, c("wood", 5))
        px(img, 7, y, c("darkwood", 1))  # center seam
        px(img, 8, y, c("cedar", 4))     # catchlight on right door inner stile
        px(img, 12, y, c("wood", 3))
        px(img, 13, y, c("darkwood", 3))
        px(img, 14, y, c("darkwood", 0))

    hline(img, 2, 6, 6, c("cedar", 4))
    hline(img, 8, 12, 6, c("wood", 5))

    # Recessed bevelled vertical panels on left door (x=3..5) and right door (x=9..11)
    for px0 in (3, 9):
        # Upper tall panel (y=8..20)
        hline(img, px0, px0 + 2, 8, c("darkwood", 2))
        vline(img, px0, 8, 19, c("darkwood", 2))
        rect(img, px0 + 1, 9, px0 + 2, 19, c("wood", 5))
        vline(img, px0 + 1, 9, 17, c("cedar", 3))
        hline(img, px0, px0 + 2, 20, c("cedar", 4))

        # Lower wainscot panel (y=22..25)
        hline(img, px0, px0 + 2, 22, c("darkwood", 2))
        vline(img, px0, 22, 24, c("darkwood", 2))
        hline(img, px0 + 1, px0 + 2, 23, c("wood", 5))
        hline(img, px0 + 1, px0 + 2, 24, c("wood", 3))
        hline(img, px0, px0 + 2, 25, c("cedar", 3))

    # Twin tiny brass handles at center seam (x=6 and x=8, y=15..16)
    for hx in (6, 8):
        px(img, hx, 15, c("yellow", 5))
        px(img, hx, 16, c("yellow", 3))
        px(img, hx, 17, c("darkwood", 1))

    # Carved plinth base & short feet (y=27..31)
    px(img, 1, 27, c("wood", 0))
    hline(img, 2, 9, 27, c("cedar", 5))
    hline(img, 10, 13, 27, c("cedar", 4))
    px(img, 14, 27, c("darkwood", 0))

    px(img, 1, 28, c("wood", 0))
    hline(img, 2, 13, 28, c("wood", 4))
    px(img, 14, 28, c("darkwood", 0))

    px(img, 1, 29, c("wood", 0))
    hline(img, 2, 13, 29, c("darkwood", 2))
    px(img, 14, 29, c("darkwood", 0))

    # Feet & recessed under-cabinet shadow
    hline(img, 4, 11, 30, c("ink", 0))
    for fx1, fx2 in ((1, 3), (12, 14)):
        hline(img, fx1, fx2, 30, c("wood", 3))
        px(img, fx1, 30, c("wood", 0) if fx1 == 1 else c("wood", 4))
        px(img, fx2, 30, c("darkwood", 0))
        hline(img, fx1, fx2, 31, c("darkwood", 0))
        px(img, fx1 + 1, 31, c("darkwood", 1))

    return img


# ---------------------------------------------------------------------------
# 5. fs-p0-dresser.png (32x32) — 2x2 wooden bedroom dresser/vanity chest
# ---------------------------------------------------------------------------
def build_dresser() -> Image.Image:
    img = new_canvas(32, 32)

    # Raised gallery back rail & 3/4 oak tabletop (x=1..30, y=6..14)
    hline(img, 2, 29, 6, c("wood", 0))
    px(img, 1, 7, c("wood", 0))
    hline(img, 2, 20, 7, c("cedar", 5))
    hline(img, 21, 29, 7, c("cedar", 4))
    px(img, 30, 7, c("darkwood", 0))

    for y in range(8, 12):
        px(img, 1, y, c("wood", 0))
        hline(img, 2, 16, y, c("cedar", 4) if y != 9 else c("wood", 5))
        hline(img, 17, 29, y, c("cedar", 3) if y != 9 else c("wood", 4))
        px(img, 30, y, c("darkwood", 0))

    # Projecting front bullnose edge (y=12..13)
    px(img, 0, 12, c("wood", 0))
    hline(img, 1, 18, 12, c("cedar", 6))
    hline(img, 19, 30, 12, c("cedar", 5))
    px(img, 31, 12, c("darkwood", 0))

    px(img, 1, 13, c("wood", 0))
    hline(img, 2, 29, 13, c("wood", 4))
    px(img, 30, 13, c("darkwood", 0))

    px(img, 1, 14, c("wood", 0))
    hline(img, 2, 29, 14, c("darkwood", 1))
    px(img, 30, 14, c("darkwood", 0))

    # Folded kinari/cream runner cloth draped across center (x=11..20, y=7..15)
    rect(img, 11, 7, 20, 11, c("kinari", 5))
    vline(img, 11, 7, 11, c("kinari", 3))
    vline(img, 20, 7, 11, c("kinari", 2))
    hline(img, 11, 20, 12, c("cream", 6))
    hline(img, 11, 20, 13, c("kinari", 4))
    # Embroidered crimson/gold border on overhanging runner flap
    for x in range(11, 21):
        px(img, x, 14, c("aka", 3) if x % 2 == 0 else c("yellow", 3))

    # Tabletop Prop 1: Tiny ceramic/glass perfume bottle (x=4..7, y=5..10)
    hline(img, 5, 6, 5, c("yellow", 4))
    px(img, 6, 5, c("yellow", 2))
    hline(img, 5, 6, 6, c("cream", 5))
    for y in (7, 8, 9):
        px(img, 4, y, c("teal", 1))
        px(img, 5, y, c("white", 6) if y == 7 else c("teal", 5))
        px(img, 6, y, c("teal", 3))
        px(img, 7, y, c("teal", 0))
    hline(img, 4, 7, 10, c("teal", 1))
    px(img, 8, 10, c("wood", 3))

    # Tabletop Prop 2: Small ornate jewelry box on runner (x=13..18, y=6..10)
    hline(img, 13, 18, 6, c("maple", 0))
    hline(img, 13, 18, 7, c("maple", 4))
    px(img, 13, 7, c("yellow", 3))
    px(img, 18, 7, c("yellow", 2))
    hline(img, 13, 18, 8, c("maple", 3))
    hline(img, 15, 16, 8, c("yellow", 5))  # brass clasp
    hline(img, 13, 18, 9, c("maple", 1))
    hline(img, 15, 16, 9, c("yellow", 3))
    hline(img, 14, 18, 10, c("kinari", 2))

    # Tabletop Prop 3: Lit bedroom candle (x=24..28, y=3..10)
    px(img, 25, 3, c("orange", 4))
    px(img, 25, 4, c("yellow", 5))
    px(img, 26, 4, c("orange", 3))
    px(img, 25, 5, c("yellow", 5))
    for y in (6, 7, 8):
        px(img, 25, y, c("cream", 6))
        px(img, 26, y, c("cream", 4))
    hline(img, 24, 27, 9, c("yellow", 4))
    px(img, 28, 9, c("yellow", 3))  # chamberstick finger loop
    hline(img, 24, 27, 10, c("yellow", 1))

    # Front body frame & 2x2 symmetrical bevelled wooden drawers (y=15..28)
    rect(img, 2, 15, 29, 28, c("wood", 4))
    for y in range(15, 29):
        px(img, 1, y, c("wood", 0))
        px(img, 2, y, c("cedar", 4))
        px(img, 15, y, c("wood", 2))
        px(img, 16, y, c("cedar", 4))
        px(img, 29, y, c("wood", 3))
        px(img, 30, y, c("darkwood", 0))

    # Draw 4 symmetrical bevelled drawers: (x1, x2) in {(3,14), (17,28)}, (y1, y2) in {(15,20), (22,27)}
    for x1, x2 in ((3, 14), (17, 28)):
        for y1, y2 in ((15, 20), (22, 27)):
            rect(img, x1, y1, x2, y2, c("wood", 5))
            hline(img, x1, x2, y1, c("cedar", 4))
            vline(img, x1, y1, y2, c("cedar", 4))
            hline(img, x1 + 1, x2 - 1, y2 - 1, c("wood", 4))
            hline(img, x1, x2, y2, c("wood", 2))
            vline(img, x2, y1, y2, c("wood", 2))
            # Subtle under-drawer shadow
            hline(img, x1, x2, y2 + 1, c("darkwood", 1))

            # Brass bail pull in center of drawer
            px_mid = (x1 + x2) // 2  # 8 or 22
            py_mid = y1 + 2          # 17 or 24
            hline(img, px_mid - 1, px_mid + 2, py_mid, c("yellow", 4))
            px(img, px_mid, py_mid, c("yellow", 5))
            px(img, px_mid - 1, py_mid + 1, c("darkwood", 1))
            hline(img, px_mid, px_mid + 1, py_mid + 1, c("yellow", 2))
            px(img, px_mid + 2, py_mid + 1, c("darkwood", 1))

    # Re-apply runner cloth shadow overhang at y=15 (x=11..20)
    for x in range(11, 21):
        px(img, x, 15, c("kinari", 2) if x % 2 == 0 else c("darkwood", 2))

    # Solid carved base & bracket feet (y=29..31)
    px(img, 1, 29, c("wood", 0))
    hline(img, 2, 18, 29, c("cedar", 5))
    hline(img, 19, 29, 29, c("cedar", 4))
    px(img, 30, 29, c("darkwood", 0))

    hline(img, 6, 25, 30, c("ink", 0))
    px(img, 6, 30, c("wood", 3))
    px(img, 25, 30, c("wood", 2))
    for fx1, fx2 in ((1, 5), (26, 30)):
        hline(img, fx1, fx2, 30, c("wood", 3))
        px(img, fx1, 30, c("wood", 0) if fx1 == 1 else c("wood", 4))
        px(img, fx2, 30, c("darkwood", 0))
        hline(img, fx1, fx2, 31, c("darkwood", 0))
        hline(img, fx1 + 1, fx2 - 1, 31, c("darkwood", 1))

    return img


# ---------------------------------------------------------------------------
# 6. fs-p0-clock.png (16x32) — 1x2 ornate grandfather clock
# ---------------------------------------------------------------------------
def build_clock() -> Image.Image:
    img = new_canvas(16, 32)

    # Arched carved darkwood crown & hood (y=1..5, x=2..13)
    px(img, 7, 1, c("yellow", 5))
    px(img, 8, 1, c("yellow", 3))

    px(img, 3, 2, c("cedar", 4))
    px(img, 5, 2, c("darkwood", 0))
    hline(img, 6, 8, 2, c("cedar", 4))
    px(img, 9, 2, c("wood", 4))
    px(img, 10, 2, c("darkwood", 0))
    px(img, 12, 2, c("wood", 3))

    for y in (3, 4):
        px(img, 3, y, c("darkwood", 0))
        hline(img, 4, 8, y, c("wood", 5) if y == 3 else c("cedar", 3))
        hline(img, 9, 11, y, c("darkwood", 5) if y == 3 else c("wood", 4))
        px(img, 12, y, c("darkwood", 0))

    # Hood cornice (y=5, x=2..13)
    px(img, 2, 5, c("darkwood", 0))
    hline(img, 3, 8, 5, c("cedar", 5))
    hline(img, 9, 12, 5, c("cedar", 4))
    px(img, 13, 5, c("darkwood", 0))

    # Clock hood & round cream clock face with brass bezel (y=6..13, x=2..13)
    for y in range(6, 14):
        px(img, 2, y, c("darkwood", 0))
        px(img, 3, y, c("wood", 5) if y not in (6, 13) else c("yellow", 3))
        px(img, 12, y, c("darkwood", 4) if y not in (6, 13) else c("yellow", 2))
        px(img, 13, y, c("darkwood", 0))

    # Spandrel corners
    for cx, cy in ((4, 6), (11, 6), (4, 13), (11, 13)):
        px(img, cx, cy, c("darkwood", 2))

    # Brass bezel ring (8x8 octagonal circle at x=4..11, y=6..13)
    hline(img, 5, 7, 6, c("yellow", 4))
    hline(img, 8, 10, 6, c("yellow", 3))
    hline(img, 5, 7, 13, c("yellow", 2))
    hline(img, 8, 10, 13, c("yellow", 1))
    vline(img, 4, 7, 9, c("yellow", 4))
    vline(img, 4, 10, 12, c("yellow", 2))
    vline(img, 11, 7, 9, c("yellow", 2))
    vline(img, 11, 10, 12, c("yellow", 1))
    px(img, 5, 7, c("yellow", 4))
    px(img, 10, 7, c("yellow", 2))
    px(img, 5, 12, c("yellow", 2))
    px(img, 10, 12, c("yellow", 1))

    # Crisp cream round clock face (inside bezel)
    hline(img, 6, 9, 7, c("cream", 6))
    rect(img, 5, 8, 10, 11, c("cream", 6))
    rect(img, 8, 10, 10, 11, c("cream", 5))
    hline(img, 6, 9, 12, c("cream", 4))
    # Subtle hour tick marks
    px(img, 7, 7, c("cream", 2))
    px(img, 5, 9, c("cream", 2))
    px(img, 10, 9, c("cream", 2))
    px(img, 8, 12, c("cream", 2))
    # Tiny dark clock hands (~10:05)
    px(img, 8, 10, c("ink", 0))  # center arbor
    px(img, 8, 9, c("ink", 0))   # minute hand up
    px(img, 8, 8, c("ink", 0))
    px(img, 7, 10, c("ink", 0))  # hour hand left-up
    px(img, 6, 9, c("ink", 1))

    # Hood collar & waist overhang shadow (y=14..15)
    px(img, 2, 14, c("darkwood", 0))
    hline(img, 3, 8, 14, c("cedar", 4))
    hline(img, 9, 12, 14, c("wood", 4))
    px(img, 13, 14, c("darkwood", 0))

    px(img, 3, 15, c("darkwood", 0))
    hline(img, 4, 11, 15, c("darkwood", 1))
    px(img, 12, 15, c("darkwood", 0))

    # Narrow tall waist with glass door & gleaming brass pendulum (y=16..25, x=3..12)
    for y in range(16, 26):
        px(img, 3, y, c("darkwood", 0))
        px(img, 4, y, c("wood", 5))
        px(img, 11, y, c("darkwood", 4))
        px(img, 12, y, c("darkwood", 0))
    hline(img, 4, 11, 16, c("wood", 4))
    hline(img, 4, 11, 25, c("wood", 3))

    # Recessed glass cabinet interior (x=5..10, y=17..24)
    rect(img, 5, 17, 10, 24, c("darkwood", 0))
    vline(img, 9, 17, 24, c("darkwood", 1))
    # Subtle glass glint
    px(img, 5, 17, c("glass", 5))
    px(img, 6, 17, c("glass", 3))
    px(img, 5, 18, c("glass", 3))
    px(img, 5, 23, c("glass", 2))

    # Hanging weight & pendulum rod
    vline(img, 6, 18, 20, c("yellow", 1))
    vline(img, 8, 17, 20, c("yellow", 3))

    # Gleaming round brass pendulum bob (x=6..9, y=21..24)
    px(img, 7, 21, c("yellow", 5))
    px(img, 8, 21, c("yellow", 4))
    px(img, 6, 22, c("yellow", 4))
    px(img, 7, 22, c("yellow", 5))
    px(img, 8, 22, c("yellow", 3))
    px(img, 9, 22, c("yellow", 2))
    px(img, 6, 23, c("yellow", 3))
    px(img, 7, 23, c("yellow", 4))
    px(img, 8, 23, c("yellow", 2))
    px(img, 9, 23, c("yellow", 1))
    px(img, 7, 24, c("yellow", 2))
    px(img, 8, 24, c("yellow", 1))

    # Panelled wooden pedestal base (y=26..31, x=2..13)
    px(img, 2, 26, c("darkwood", 0))
    hline(img, 3, 8, 26, c("cedar", 5))
    hline(img, 9, 12, 26, c("cedar", 4))
    px(img, 13, 26, c("darkwood", 0))

    for y in (27, 28, 29):
        px(img, 2, y, c("darkwood", 0))
        px(img, 3, y, c("wood", 5))
        px(img, 12, y, c("darkwood", 3))
        px(img, 13, y, c("darkwood", 0))
    hline(img, 4, 11, 27, c("darkwood", 2))
    hline(img, 4, 8, 28, c("cedar", 3))
    hline(img, 9, 11, 28, c("wood", 4))
    hline(img, 4, 11, 29, c("wood", 3))

    # Pedestal feet & floor shadow
    hline(img, 5, 10, 30, c("ink", 0))
    for fx1, fx2 in ((2, 4), (11, 13)):
        hline(img, fx1, fx2, 30, c("wood", 3))
        px(img, fx1, 30, c("darkwood", 0) if fx1 == 2 else c("wood", 4))
        px(img, fx2, 30, c("darkwood", 0))
        hline(img, fx1, fx2, 31, c("darkwood", 0))
        px(img, fx1 + 1, 31, c("darkwood", 1))

    return img


# ---------------------------------------------------------------------------
# Verification & Entry Point
# ---------------------------------------------------------------------------
def verify_png(path: Path, expected_size: tuple[int, int]) -> dict[str, int | str]:
    with Image.open(path) as im:
        im_rgba = im.convert("RGBA")
        actual_size = im_rgba.size
        if actual_size != expected_size:
            raise AssertionError(f"{path.name}: expected size {expected_size}, got {actual_size}")

        palette_violations = 0
        alpha_violations = 0
        pure_black = 0
        opaque_pixels = 0

        for r, g, b, a in im_rgba.getdata():
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                opaque_pixels += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in ALLOWED_RGB:
                    palette_violations += 1

        if palette_violations != 0 or alpha_violations != 0 or pure_black != 0:
            raise AssertionError(
                f"{path.name} failed checks: pv={palette_violations}, av={alpha_violations}, pb={pure_black}"
            )

        return {
            "name": path.name,
            "size": f"{actual_size[0]}x{actual_size[1]}",
            "opaque_pixels": opaque_pixels,
            "palette_violations": palette_violations,
            "alpha_violations": alpha_violations,
            "pure_black": pure_black,
        }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p0-bed-red.png", (16, 48), build_bed_red()),
        ("fs-p0-bunk-bed.png", (32, 48), build_bunk_bed()),
        ("fs-p0-bookshelf-3w.png", (48, 48), build_bookshelf_3w()),
        ("fs-p0-wardrobe.png", (16, 32), build_wardrobe()),
        ("fs-p0-dresser.png", (32, 32), build_dresser()),
        ("fs-p0-clock.png", (16, 32), build_clock()),
    ]

    print(f"Loaded {len(ALLOWED_RGB)} unique colors from {PALETTE_PATH.name}")
    for filename, expected_size, img in specs:
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        res = verify_png(out_path, expected_size)
        print(
            f"PASS {res['name']:24s} | size={res['size']:5s} | opaque={res['opaque_pixels']:4d} "
            f"| pv={res['palette_violations']} | av={res['alpha_violations']} | pure_black={res['pure_black']}"
        )

    print("ALL 6 TALL FURNITURE SPRITES PASSED 1-PASS VERIFICATION.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
