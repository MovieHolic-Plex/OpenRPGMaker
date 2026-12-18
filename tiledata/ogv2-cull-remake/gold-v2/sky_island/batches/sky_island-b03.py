#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for micro-batch sky_island-b03.

10 bespoke celestial sky-island objects authored individually with 3/4 top-down
orthographic depth, locked sky-island.json palette (pv=0), binary alpha (av=0),
and zero pure black (#000000 = 0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b03_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Tiny direct-pixel helper (no generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def span_fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)


def make_si_crate(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """1. si-crate (16x16): Celestial airship cargo crate with brass clasps & aether seal."""
    c = Canvas(16, 16)
    ink = R["ink"]
    wood = R["wood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded lower-right contact shadow
    c.hline(3, 14, 14, ink[0])
    c.vline(14, 11, 14, ink[0])

    # Outer silhouette (strictly vertical walls x=2..13, y=2..13)
    c.hline(3, 12, 2, wood[1])
    c.vline(2, 3, 12, wood[1])
    c.vline(13, 3, 12, wood[0])
    c.hline(3, 12, 13, wood[0])

    # 5px deep 3/4 top plane (y=2..6, x=2..13) with directional upper-left light
    c.span_fill(3, 3, 12, 5, cha[5])
    c.hline(3, 10, 3, cha[6])
    c.vline(11, 3, 5, cha[4])
    c.vline(12, 3, 5, cha[4])
    c.hline(3, 12, 4, cha[4])      # top plank seam
    c.put(4, 3, cha[7])
    c.put(5, 3, cha[7])
    c.put(9, 5, cha[6])
    # Front lip of top plane (y=6)
    c.hline(3, 12, 6, cha[6])
    c.hline(4, 10, 6, cha[7])
    c.put(12, 6, cha[5])

    # Gilded brass corner clasps on top corners
    c.put(2, 2, org[4])
    c.put(3, 2, yel[5])
    c.put(2, 3, yel[5])
    c.put(12, 2, org[4])
    c.put(13, 2, org[3])
    c.put(13, 3, org[3])
    c.put(2, 6, yel[5])
    c.put(3, 6, yel[5])
    c.put(12, 6, org[4])
    c.put(13, 6, org[3])

    # Under-lip eave shadow (y=7)
    c.hline(3, 12, 7, cha[1])
    c.put(2, 7, org[3])
    c.put(13, 7, org[2])

    # Front vertical face (y=8..12)
    c.vline(3, 8, 12, cha[5])      # sunlit left stile
    c.vline(12, 8, 12, cha[2])     # shaded right stile
    # Recessed wooden panel (x=4..11, y=8..12) with left-to-right falloff
    c.span_fill(4, 8, 9, 12, cha[4])
    c.span_fill(10, 8, 11, 12, cha[3])
    c.hline(4, 11, 10, cha[3])     # subtle horizontal plank line
    c.put(10, 10, cha[2])
    c.put(11, 10, cha[2])
    c.hline(4, 11, 12, cha[2])

    # Clean diagonal timber batten (bottom-left to upper-right) + shadow edge
    for dx, dy in ((4, 11), (5, 11), (10, 8), (11, 8)):
        c.put(dx, dy, cha[5])
    c.put(4, 12, cha[2])
    c.put(11, 9, cha[2])

    # Centered gilded brass diamond clasp + glowing sky-cyan aether cargo seal
    c.put(7, 8, yel[5])
    c.put(8, 8, org[4])
    c.put(6, 9, org[4])
    c.put(6, 10, org[3])
    c.put(9, 9, org[3])
    c.put(9, 10, org[2])
    c.put(7, 11, org[3])
    c.put(8, 11, org[2])
    c.put(7, 9, wht[6])
    c.put(8, 9, gls[5])
    c.put(7, 10, gls[6])
    c.put(8, 10, gls[4])

    # Brass bottom corner shoes (y=12..13)
    c.put(2, 12, org[4])
    c.put(3, 13, org[4])
    c.put(2, 13, org[3])
    c.put(13, 12, org[3])
    c.put(12, 13, org[2])
    c.put(13, 13, org[1])

    return c.img


def make_si_crates(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """2. si-crates (32x32): Multi-height airship wharf cargo cluster (3 crates + sky-sail bale)."""
    c = Canvas(32, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cha = R["cha"]
    fwood = R["floorwood"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]
    blu = R["blue"]
    nav = R["navy"]
    strw = R["straw"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow beneath entire cluster
    c.span_fill(3, 27, 18, 28, ink[0])
    c.span_fill(14, 29, 29, 30, ink[0])
    c.span_fill(19, 19, 30, 21, ink[0])
    c.vline(29, 26, 30, ink[0])
    c.put(30, 29, ink[0])

    # --- PIECE A: Back-right Plump Rolled Sky-Blue Sailcloth Bale (x=18..29, y=8..20) ---
    c.hline(20, 26, 8, nav[1])
    c.span_fill(19, 9, 27, 19, blu[3])
    c.vline(18, 10, 17, nav[1])
    c.vline(28, 10, 18, nav[2])
    c.vline(29, 11, 17, nav[0])
    c.hline(19, 27, 20, nav[0])
    # Rounded cylindrical highlight along top of canvas roll
    c.hline(20, 26, 9, blu[4])
    c.hline(19, 26, 10, blu[5])
    c.hline(20, 24, 10, wht[5])
    c.hline(19, 27, 11, blu[4])
    # Rolled spiral end-cap hint on right (x=27..28, y=11..16)
    c.put(27, 10, blu[3])
    c.vline(27, 11, 16, nav[3])
    c.put(28, 12, blu[3])
    c.put(28, 13, blu[2])
    c.put(28, 14, nav[2])
    # Canvas fold crease & lower cylinder shadow
    c.hline(19, 26, 13, nav[3])
    c.hline(19, 26, 14, blu[4])
    c.hline(19, 27, 16, blu[2])
    c.hline(19, 27, 17, nav[2])
    c.hline(19, 27, 18, nav[1])
    # Hemp rope cinch straps around bale (x=21 and x=25)
    for rx in (21, 25):
        c.vline(rx, 8, 19, strw[3])
        c.put(rx, 9, strw[5])
        c.put(rx, 10, yel[5])
        c.put(rx, 11, strw[4])
        c.put(rx, 16, strw[2])
        c.put(rx, 18, strw[1])
    c.put(22, 12, strw[4])

    # --- PIECE B: Back-left Large Tall Airship Cargo Crate (x=2..17, y=9..27) ---
    c.hline(3, 16, 9, wood[1])
    c.vline(2, 10, 26, wood[1])
    c.vline(17, 10, 26, wood[0])
    c.hline(3, 16, 27, wood[0])

    # 6px 3/4 planked top plane (y=9..14)
    c.span_fill(3, 10, 16, 13, fwood[3])
    c.hline(3, 15, 10, fwood[5])
    c.hline(3, 16, 11, fwood[2])
    c.hline(3, 16, 12, fwood[4])
    c.hline(3, 16, 13, fwood[3])
    c.hline(3, 16, 14, fwood[5])
    for cx in (2, 3, 16, 17):
        c.put(cx, 9, stl[3])
        c.put(cx, 14, stl[5] if cx < 10 else stl[3])
    c.hline(3, 16, 15, wood[1])
    # Front face (y=16..26): vertical slats + horizontal batten
    c.span_fill(3, 16, 16, 26, fwood[2])
    c.vline(3, 16, 26, fwood[4])
    c.vline(16, 16, 25, fwood[1])
    for sx in (6, 9, 12):
        c.vline(sx, 16, 26, wood[1])
        c.vline(sx + 1, 16, 25, fwood[3])
    # Stenciled celestial wing emblem on lower-left crate face
    c.hline(5, 7, 20, blu[4])
    c.hline(6, 9, 21, blu[5])
    c.put(5, 21, wht[5])
    c.put(7, 22, wht[5])
    c.put(8, 22, blu[3])
    # Horizontal timber batten across y=18..19
    c.hline(3, 15, 18, fwood[4])
    c.hline(3, 15, 19, wood[1])
    c.put(2, 26, stl[3])
    c.put(3, 26, stl[4])
    c.put(2, 27, stl[2])

    # Cast shadow of perched small chest onto big crate top
    c.hline(5, 14, 11, wood[0])
    c.hline(5, 14, 12, wood[1])

    # --- PIECE C: Perched Small Brass-Bound Strongbox on Top-Left (x=4..13, y=3..11) ---
    c.hline(5, 12, 3, dwood[1])
    c.vline(4, 4, 10, dwood[1])
    c.vline(13, 4, 10, dwood[0])
    c.hline(5, 12, 11, dwood[0])
    c.span_fill(5, 4, 12, 5, wood[4])
    c.hline(5, 11, 4, wood[5])
    c.hline(5, 12, 6, wood[6])
    for bx in (6, 11):
        c.vline(bx, 3, 6, org[4])
        c.put(bx, 4, yel[5])
        c.put(bx, 6, yel[5])
        c.vline(bx, 8, 10, org[3])
    c.hline(5, 12, 7, dwood[1])
    c.span_fill(5, 8, 12, 10, wood[3])
    c.vline(12, 8, 10, wood[2])
    c.put(8, 8, yel[5])
    c.put(9, 8, org[4])
    c.put(8, 9, gls[6])
    c.put(9, 9, org[3])

    # --- PIECE D: Foreground-Right Gilded Aether Cargo Crate (x=13..28, y=15..29) ---
    c.vline(12, 17, 27, wood[0])

    c.hline(14, 27, 15, wood[1])
    c.vline(13, 16, 28, wood[1])
    c.vline(28, 16, 28, wood[0])
    c.hline(14, 27, 29, wood[0])

    # 5px sunlit 3/4 top plane (y=15..19, x=14..27) with directional shading
    c.span_fill(14, 16, 24, 18, cha[5])
    c.span_fill(25, 16, 27, 18, cha[4])
    c.hline(14, 25, 16, cha[7])
    c.hline(14, 27, 17, cha[4])
    c.hline(15, 24, 18, cha[6])
    c.hline(14, 26, 19, cha[7])
    c.put(27, 19, cha[5])
    for cx, hi in ((13, yel[5]), (14, yel[5]), (27, org[4]), (28, org[3])):
        c.put(cx, 15, org[4])
        c.put(cx, 19, hi)
    c.put(13, 16, yel[5])
    c.put(28, 16, org[3])

    # Eave shadow under top overhang (y=20)
    c.hline(14, 27, 20, cha[1])
    c.put(13, 20, org[3])
    c.put(28, 20, org[2])

    # Front face frame & recessed planks (y=21..28) with crisp diagonal batten
    c.vline(14, 21, 28, cha[6])
    c.vline(15, 21, 28, cha[5])
    c.vline(26, 21, 28, cha[3])
    c.vline(27, 21, 28, cha[2])
    c.hline(15, 26, 28, cha[2])

    c.span_fill(16, 21, 22, 27, cha[4])
    c.span_fill(23, 21, 25, 27, cha[3])
    c.hline(16, 25, 23, cha[3])
    c.put(24, 23, cha[2])
    c.put(25, 23, cha[2])
    c.hline(16, 25, 25, cha[2])
    c.hline(16, 25, 27, cha[2])

    # Crisp 2px-thick diagonal wood brace (bottom-left to top-right)
    for d in range(7):
        bx = 16 + d + (d // 3)
        by = 27 - d
        if 16 <= bx <= 25 and 21 <= by <= 27:
            c.put(bx, by, cha[6])
            if bx + 1 <= 25:
                c.put(bx + 1, by, cha[5])
            if by + 1 <= 27 and bx + 1 <= 25:
                c.put(bx + 1, by + 1, cha[2])

    # Glowing sky-blue aether core clasp in center (x=19..22, y=23..25)
    c.span_fill(19, 23, 22, 25, org[3])
    c.put(19, 23, yel[5])
    c.put(20, 23, yel[5])
    c.put(19, 24, org[4])
    c.put(20, 24, wht[6])
    c.put(21, 24, gls[6])
    c.put(20, 25, gls[5])
    c.put(21, 25, gls[4])

    # Bottom brass corner shoes (y=28..29)
    c.put(13, 28, org[4])
    c.put(14, 29, org[4])
    c.put(13, 29, org[3])
    c.put(28, 28, org[3])
    c.put(27, 29, org[2])
    c.put(28, 29, org[1])

    return c.img


def make_si_crop_cabbage(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """3. si-crop-cabbage (16x16): Spherical sky-cabbage heart nestled in ruffled rosette leaves."""
    c = Canvas(16, 16)
    ink = R["ink"]
    soil = R["soil"]
    earth = R["earth"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    cw = R["coolwhite"]
    wht = R["white"]

    # Organic cloddy tilled soil mound & grounded lower-right shadow (y=11..14)
    c.hline(4, 13, 14, ink[0])
    c.put(14, 13, ink[0])
    c.hline(3, 12, 13, soil[0])
    c.hline(2, 13, 12, soil[1])
    c.put(2, 13, soil[0])
    c.put(13, 13, soil[0])
    c.put(3, 12, earth[2])
    c.put(4, 12, soil[3])
    c.put(5, 13, soil[2])
    c.put(9, 13, soil[1])
    c.put(11, 12, soil[2])
    c.put(12, 12, earth[1])

    # --- SPREADING SCALLOPED OUTER ROSETTE LEAVES (x=1..14, y=3..12) ---
    # Back-left & back-right outer leaf tips (y=2..5)
    c.hline(4, 6, 2, fol[1])
    c.hline(9, 11, 2, fol[1])
    c.hline(3, 6, 3, fol[4])
    c.put(4, 3, grn[4])
    c.hline(9, 12, 3, fol[3])
    c.put(12, 3, fol[1])
    c.put(2, 4, fol[1])
    c.put(3, 4, fol[5])
    c.put(12, 4, fol[2])
    c.put(13, 4, fol[1])

    # Broad curling left rosette leaf (x=1..5, y=5..10)
    c.vline(1, 6, 8, fol[1])
    c.span_fill(2, 5, 4, 9, fol[3])
    c.put(2, 5, fol[4])
    c.put(2, 6, fol[5])            # sunlit outer leaf curl
    c.put(3, 6, grn[4])            # leaf rib
    c.put(3, 7, fol[4])
    c.put(2, 9, fol[1])
    c.put(3, 10, fol[2])
    c.put(2, 10, fol[0])

    # Broad curling right rosette leaf (x=11..14, y=5..10)
    c.vline(14, 6, 8, fol[0])
    c.span_fill(11, 5, 13, 9, fol[2])
    c.put(12, 5, fol[3])
    c.put(12, 6, tel[3])           # right leaf rib
    c.put(13, 6, fol[3])
    c.put(13, 8, fol[1])
    c.put(13, 9, fol[0])
    c.put(12, 10, fol[1])
    c.put(13, 10, fol[0])

    # Front-left & front-right lower apron leaves (y=10..12)
    c.hline(4, 11, 11, fol[2])
    c.hline(5, 10, 12, fol[0])
    c.put(4, 11, fol[3])
    c.put(5, 11, tel[3])
    c.put(6, 11, fol[2])
    c.put(9, 11, fol[2])
    c.put(10, 11, fol[1])
    c.put(4, 12, fol[1])
    c.put(11, 12, fol[0])

    # Soft curved tuck shadow cradling the round central cabbage head
    for px, py in (
        (4, 5), (4, 8), (5, 9), (6, 10), (7, 10), (8, 10), (9, 10),
        (10, 9), (11, 8), (11, 7), (11, 5),
    ):
        c.put(px, py, fol[1])
    c.put(4, 6, fol[2])
    c.put(4, 7, fol[2])
    c.put(11, 6, fol[1])

    # --- TRULY ROUND SPHERICAL CENTRAL CABBAGE HEAD (y=3..9) ---
    # Row widths: y=3 (6..9, 4px), y=4 (5..10, 6px), y=5..7 (5..10, 6px), y=8 (5..10 -> rounded corners), y=9 (6..9, 4px)
    c.hline(6, 9, 3, grn[5])
    c.span_fill(5, 4, 10, 8, grn[4])
    c.hline(6, 9, 9, grn[3])
    # Round off the 4 corners of the central sphere
    c.put(5, 4, grn[4])
    c.put(10, 4, tel[3])
    c.put(5, 8, fol[3])
    c.put(10, 8, fol[2])

    # Dew-kissed upper-left crown & wrapping inner leaf folds
    c.put(6, 3, cw[5])
    c.put(7, 3, cw[5])
    c.put(6, 4, wht[6])
    c.put(7, 4, cw[5])
    c.put(8, 4, tel[5])
    c.put(5, 5, tel[5])
    c.put(6, 5, cw[5])
    c.put(7, 5, grn[5])
    c.put(5, 6, grn[5])
    c.put(6, 6, tel[5])
    c.put(7, 7, grn[5])
    c.put(8, 8, grn[4])

    # Graceful curved S-seam where the two inner wrapper leaves overlap across the head
    c.put(9, 4, tel[3])
    c.put(9, 5, tel[4])
    c.put(8, 5, tel[3])
    c.put(8, 6, grn[3])
    c.put(7, 6, tel[3])
    c.put(6, 7, grn[3])
    c.put(6, 8, tel[3])
    # Shaded right curve of the spherical head
    c.put(10, 5, tel[3])
    c.put(10, 6, tel[2])
    c.put(10, 7, fol[3])
    c.put(9, 7, tel[3])
    c.put(9, 8, tel[2])
    c.put(9, 9, fol[2])

    return c.img


def make_si_crop_sprout(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """4. si-crop-sprout (16x16): Tender dew-tipped garden sprouts in organic cloddy soil hillock."""
    c = Canvas(16, 16)
    ink = R["ink"]
    soil = R["soil"]
    earth = R["earth"]
    fol = R["foliage"]
    grn = R["green"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded lower-right contact shadow (tapered oval, NOT a straight brick!)
    c.hline(4, 13, 14, ink[0])
    c.put(14, 13, ink[0])

    # Organic rounded cloddy soil hillock (tapering y=9..13)
    c.hline(6, 9, 9, soil[2])
    c.hline(4, 11, 10, soil[2])
    c.hline(3, 12, 11, soil[2])
    c.hline(2, 13, 12, soil[1])
    c.hline(3, 12, 13, soil[0])
    # Irregular dirt clod highlights & shadows so it feels like crumbly earth
    c.put(2, 12, soil[1])
    c.put(3, 11, earth[2])
    c.put(4, 10, earth[3])
    c.put(5, 10, earth[4])
    c.put(5, 11, soil[3])
    c.put(6, 11, earth[3])
    c.put(4, 12, soil[2])
    c.put(6, 12, soil[1])
    c.put(7, 12, soil[2])
    c.put(9, 10, soil[3])
    c.put(10, 11, earth[2])
    c.put(11, 11, soil[1])
    c.put(12, 12, soil[0])
    c.put(13, 12, soil[0])
    c.put(10, 12, gls[4])          # tiny sky-mineral sparkle in soil

    # Dark emergence pocket around central stem
    c.put(7, 10, soil[0])
    c.put(8, 10, soil[0])

    # --- Main Vigorous Central Sprout (stem x=7..8, y=5..10 + plump heart cotyledons) ---
    c.vline(7, 5, 9, grn[4])
    c.put(7, 6, grn[5])
    c.vline(8, 6, 9, grn[2])

    # Plump arching upper-left leaf (x=2..6, y=2..6)
    c.hline(3, 5, 2, fol[1])
    c.hline(2, 6, 3, grn[5])
    c.put(2, 3, fol[2])
    c.put(3, 3, wht[5])            # sunlit waxy leaf sheen
    c.put(4, 3, fol[6])
    c.hline(2, 6, 4, grn[4])
    c.put(2, 4, grn[5])
    c.put(5, 4, grn[5])
    c.hline(3, 6, 5, fol[3])
    c.put(2, 5, fol[1])
    c.hline(3, 5, 6, fol[1])

    # Plump arching right leaf (x=8..13, y=3..7) + sparkling morning dewdrop
    c.hline(9, 12, 3, fol[1])
    c.hline(8, 12, 4, grn[5])
    c.put(10, 4, fol[6])
    c.put(12, 4, grn[4])
    c.hline(8, 13, 5, grn[4])
    c.put(9, 5, grn[3])
    c.put(13, 5, fol[2])
    c.hline(9, 12, 6, fol[2])
    c.put(10, 6, fol[1])
    # Morning dewdrop hanging off right leaf tip (x=13, y=6..7)
    c.put(13, 6, wht[6])
    c.put(13, 7, gls[6])
    c.put(12, 7, fol[1])

    # --- Secondary Baby Twin-Leaf Shoot at Front-Left (x=3..5, y=8..11) ---
    c.put(4, 11, soil[0])
    c.put(4, 10, grn[4])
    c.put(3, 9, grn[5])
    c.put(2, 9, fol[2])
    c.put(4, 9, grn[4])
    c.put(5, 9, grn[5])
    c.put(3, 8, fol[1])
    c.put(5, 8, fol[1])

    # --- Tiny Curling Bud at Back-Right (x=10..11, y=8..10) ---
    c.put(10, 10, soil[0])
    c.put(10, 9, grn[3])
    c.put(10, 8, grn[5])
    c.put(11, 8, grn[4])
    c.put(11, 9, fol[2])

    return c.img


def make_si_crystal_cluster(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """5. si-crystal-cluster (16x32): Radiating violet-amethyst crystal bouquet in sky-stone geode."""
    c = Canvas(16, 32)
    ink = R["ink"]
    stn = R["stone"]
    wht = R["white"]
    pnk = R["pink"]
    nav = R["navy"]
    brk = R["brick"]
    ibu = R["ibushi"]
    lan = R["lane"]

    # Grounded lower-right contact shadow (organic contour, y=28..30)
    c.hline(3, 14, 30, ink[0])
    c.hline(2, 14, 29, ink[0])
    c.put(15, 28, ink[0])
    c.put(15, 29, ink[0])

    # Helper to draw an angled radiating amethyst-violet prism (fused at core, splaying outward!)
    def draw_angled_amethyst(
        x_tip: float,
        y_tip: int,
        x_base: float,
        y_base: int,
        half_w: float,
        bright_bias: int = 0,
    ) -> None:
        apex_len = 4
        for y in range(y_tip, y_base + 1):
            t = (y - y_tip) / max(1, y_base - y_tip)
            cx = x_tip + (x_base - x_tip) * t
            if y - y_tip < apex_len:
                cur_hw = half_w * ((y - y_tip + 0.7) / apex_len)
            else:
                cur_hw = half_w
            x0 = int(round(cx - cur_hw))
            x1 = int(round(cx + cur_hw))
            if x1 < x0:
                x1 = x0
            span = max(1, x1 - x0 + 1)
            for x in range(x0, x1 + 1):
                rel = (x - x0) / max(1, span - 1)
                if y - y_tip <= 1 and x <= int(round(cx)):
                    col = wht[6]
                elif y - y_tip < apex_len:
                    if x == x0:
                        col = pnk[5]
                    elif rel < 0.5:
                        col = pnk[4] if bright_bias >= 0 else nav[5]
                    elif x == x1:
                        col = nav[1]
                    else:
                        col = nav[4]
                else:
                    if x == x0:
                        col = nav[2]
                    elif x == x1:
                        col = nav[0] if y > 20 else brk[0]
                    elif rel < 0.34:
                        col = nav[5] if (y + bright_bias) % 5 != 0 else pnk[4]
                    elif rel < 0.68:
                        col = nav[4] if (y % 4 != 0) else pnk[2]
                    else:
                        col = nav[2] if y < 19 else pnk[0]
                c.put(x, y, col)

    # 1) Back-left splaying shard (\ angle: tip x=2.2, y=10 -> fused core x=5.5, y=26)
    draw_angled_amethyst(2.2, 10, 5.8, 26, half_w=2.0, bright_bias=1)
    # 2) Back-right splaying tall shard (/ angle: tip x=13.3, y=8 -> fused core x=9.5, y=26)
    draw_angled_amethyst(13.3, 8, 9.5, 26, half_w=2.1, bright_bias=-1)
    # 3) Low far-left jutting spur (\ angle: tip x=1.2, y=18 -> base x=4.5, y=27)
    draw_angled_amethyst(1.3, 18, 4.8, 27, half_w=1.5, bright_bias=0)
    # 4) Low far-right jutting spur (/ angle: tip x=14.3, y=17 -> base x=10.5, y=27)
    draw_angled_amethyst(14.3, 17, 10.5, 27, half_w=1.5, bright_bias=-1)

    # 5) Central Master Royal-Amethyst Spire (x=5..10, y=2..26) — crisp 3/4 hexagonal prism!
    c.put(7, 2, wht[6])
    c.put(8, 2, pnk[4])
    c.put(6, 3, wht[6])
    c.put(7, 3, pnk[5])
    c.put(8, 3, nav[5])
    c.put(9, 3, nav[3])
    # 3/4 beveled top pyramid facets (y=4..6)
    c.put(5, 4, nav[3])
    c.put(6, 4, wht[6])
    c.put(7, 4, pnk[5])
    c.put(8, 4, nav[5])
    c.put(9, 4, nav[3])
    c.put(10, 4, nav[1])

    c.put(5, 5, pnk[4])
    c.put(6, 5, pnk[5])
    c.put(7, 5, wht[6])            # 3/4 front apex ridge corner
    c.put(8, 5, nav[5])
    c.put(9, 5, pnk[2])
    c.put(10, 5, brk[0])

    for y in range(6, 26):
        c.put(5, y, nav[1])        # dark indigo crease separating left shard
        c.put(6, y, nav[5] if y % 5 != 0 else pnk[4])   # luminous periwinkle-lilac left facet
        c.put(7, y, pnk[4] if y < 13 else nav[5])       # central specular ridge
        c.put(8, y, nav[4] if y < 20 else nav[3])       # rich royal-violet center-right facet
        c.put(9, y, pnk[1] if y % 4 != 0 else nav[2])   # deep amethyst-plum right facet
        c.put(10, y, nav[0])       # crisp dark indigo right crease
    # Diagonal internal crystal refraction glints across master prism
    c.put(6, 7, wht[6])
    c.put(7, 8, wht[6])
    c.put(8, 9, pnk[4])
    c.put(6, 14, pnk[5])
    c.put(7, 15, wht[6])
    c.put(8, 16, nav[5])

    # 6) Foreground shorter overlapping violet shard (x=5..8, y=16..27) breaking vertical lines!
    c.put(6, 16, wht[6])
    c.put(7, 16, pnk[4])
    c.put(5, 17, pnk[4])
    c.put(6, 17, pnk[5])
    c.put(7, 17, nav[4])
    c.put(8, 17, nav[1])
    for y in range(18, 27):
        c.put(5, y, nav[1])
        c.put(6, y, nav[5] if y < 23 else lan[5])
        c.put(7, y, nav[3] if y >= 22 else pnk[2])
        c.put(8, y, brk[0])
    c.put(6, 19, wht[6])

    # 7) Foreground right mini crystal tooth (x=9..12, y=20..27)
    c.put(10, 20, pnk[5])
    c.put(11, 20, nav[4])
    for y in range(21, 27):
        c.put(9, y, nav[0])
        c.put(10, y, nav[5] if y <= 23 else nav[4])
        c.put(11, y, pnk[1])
        c.put(12, y, brk[0])

    # --- JAGGED CELESTIAL STONE & GEODE BASE (y=24..29, NOT a flat horizontal bar!) ---
    # Left stone boulder chunk (x=1..5, y=25..28)
    c.span_fill(2, 26, 5, 28, stn[3])
    c.put(2, 25, wht[4])
    c.put(3, 25, wht[5])
    c.put(4, 26, ibu[5])
    c.put(1, 26, stn[2])
    c.put(1, 27, stn[1])
    c.put(2, 28, stn[1])
    # Center low crystal-kissed rock saddle (x=5..10, y=26..29)
    c.span_fill(5, 27, 10, 28, ibu[3])
    c.put(6, 26, lan[5])           # violet bounce light on stone
    c.put(7, 27, ibu[5])
    c.put(8, 27, lan[3])
    c.hline(4, 11, 29, stn[0])
    c.put(6, 29, stn[1])
    # Right stone outcrop chunk (x=10..14, y=25..28)
    c.span_fill(10, 26, 13, 28, stn[2])
    c.put(11, 25, wht[3])
    c.put(12, 25, stn[4])
    c.put(11, 26, stn[4])
    c.put(14, 26, stn[1])
    c.put(14, 27, stn[0])
    c.put(12, 28, stn[0])
    c.put(13, 28, stn[0])
    c.put(3, 28, stn[0])

    return c.img


def make_si_crystal_pylon(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """6. si-crystal-pylon (16x32): Levitating sanctuary cyan crystal over carved marble pedestal."""
    c = Canvas(16, 32)
    ink = R["ink"]
    stn = R["stone"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    yel = R["yellow"]

    # Grounded contact shadow beneath stone pedestal (y=30)
    c.hline(3, 14, 30, ink[0])
    c.put(14, 29, ink[0])

    # --- LOWER CARVED ALABASTER & BRASS SANCTUARY PEDESTAL (y=19..29, x=2..13) ---
    # 5px deep 3/4 octagonal basin top (y=19..23) bathed in upward cyan aether glow
    c.hline(4, 11, 19, stn[2])
    c.hline(5, 9, 19, gls[4])      # subtle cyan bounce light on back rim
    c.hline(3, 12, 20, wht[5])
    c.hline(2, 13, 21, wht[4])
    c.hline(2, 13, 22, wht[3])
    c.hline(3, 12, 23, wht[6])     # sunlit front marble lip
    c.put(2, 21, stn[2])
    c.put(2, 22, stn[1])
    c.put(13, 21, stn[1])
    c.put(13, 22, stn[0])
    c.put(3, 20, wht[6])
    c.put(11, 23, wht[4])
    c.put(12, 23, stn[3])

    # Recessed glowing aether energy pool inside pedestal top (x=4..11, y=20..22)
    c.hline(5, 10, 20, org[3])
    c.hline(4, 11, 21, gls[5])
    c.hline(5, 10, 21, gls[6])
    c.put(7, 21, wht[6])
    c.put(8, 21, wht[6])
    c.hline(5, 10, 22, gls[4])
    # Brass cardinal prongs on pedestal rim
    c.put(3, 21, yel[5])
    c.put(12, 21, org[4])
    c.put(7, 23, yel[5])
    c.put(8, 23, org[4])

    # Pedestal eave shadow & fluted marble shaft (y=24..27, x=3..12)
    c.hline(3, 12, 24, stn[2])
    c.put(3, 24, stn[1])
    c.put(11, 24, stn[1])
    c.put(12, 24, stn[0])
    for y in range(25, 28):
        c.put(3, y, stn[1])
        c.put(4, y, wht[6] if y == 25 else wht[5])
        c.put(5, y, wht[4])
        c.put(6, y, stn[3])
        c.put(7, y, wht[4])
        c.put(8, y, wht[3])
        c.put(9, y, stn[2])
        c.put(10, y, wht[2])
        c.put(11, y, stn[2])
        c.put(12, y, stn[0])
    # Gilded winged emblem on pedestal front (x=6..9, y=25..26)
    c.put(6, 25, yel[5])
    c.put(7, 26, gls[6])
    c.put(8, 26, org[4])
    c.put(9, 25, org[4])

    # Stepped alabaster base plinth (y=28..29, x=2..13)
    c.hline(2, 13, 28, wht[4])
    c.put(2, 28, stn[2])
    c.put(3, 28, wht[6])
    c.put(4, 28, wht[5])
    c.put(11, 28, stn[3])
    c.put(12, 28, stn[2])
    c.put(13, 28, stn[0])
    c.hline(2, 13, 29, stn[0])
    c.hline(3, 10, 29, stn[2])
    c.put(3, 29, stn[3])
    c.put(4, 29, stn[3])

    # --- CLEAR AIR GAP (y=16..18) WITH FLOATING ARCANE MOTES ---
    c.put(3, 16, yel[5])
    c.put(12, 14, gls[6])
    c.put(8, 17, gls[6])

    # --- LEVITATING BIPYRAMIDAL CELESTIAL AETHER CRYSTAL (x=4..11, y=2..15) ---
    c.put(7, 2, wht[6])
    c.put(8, 2, gls[5])
    c.put(6, 3, wht[6])
    c.put(7, 3, wht[6])
    c.put(8, 3, gls[5])
    c.put(9, 3, gls[3])
    c.hline(5, 10, 4, gls[5])
    c.put(5, 4, gls[3])
    c.put(6, 4, wht[6])
    c.put(9, 4, gls[4])
    c.put(10, 4, blu[2])
    c.hline(4, 11, 5, gls[5])
    c.put(4, 5, blu[3])
    c.put(5, 5, wht[6])
    c.put(6, 5, wht[6])
    c.put(9, 5, tel[4])
    c.put(10, 5, blu[3])
    c.put(11, 5, gls[1])

    for y in range(6, 11):
        c.put(4, y, blu[2])
        c.put(5, y, gls[6])
        c.put(6, y, wht[6] if y <= 8 else gls[6])
        c.put(7, y, gls[5])
        c.put(8, y, tel[4])
        c.put(9, y, blu[4])
        c.put(10, y, blu[2])
        c.put(11, y, gls[1])

    # Orbiting gilded celestial halo ring wrapping around crystal waist
    c.put(2, 8, org[4])
    c.put(3, 9, yel[5])
    c.put(4, 9, yel[5])
    c.put(5, 10, yel[5])
    c.put(6, 10, yel[5])
    c.put(7, 10, org[5])
    c.put(8, 10, org[4])
    c.put(9, 10, org[4])
    c.put(10, 9, org[3])
    c.put(11, 9, org[4])
    c.put(12, 8, yel[5])
    c.put(13, 7, org[3])

    # Lower inverted pyramid tip (y=11..15)
    c.hline(4, 11, 11, gls[4])
    c.put(4, 11, blu[2])
    c.put(5, 11, gls[6])
    c.put(6, 11, gls[5])
    c.put(10, 11, blu[2])
    c.put(11, 11, gls[1])

    c.hline(5, 10, 12, gls[4])
    c.put(5, 12, blu[2])
    c.put(6, 12, gls[6])
    c.put(9, 12, blu[3])
    c.put(10, 12, gls[1])

    c.hline(6, 9, 13, gls[5])
    c.put(6, 13, gls[6])
    c.put(8, 13, blu[3])
    c.put(9, 13, gls[1])

    c.put(6, 14, gls[5])
    c.put(7, 14, wht[6])
    c.put(8, 14, blu[3])
    c.put(7, 15, gls[6])
    c.put(8, 15, blu[2])

    return c.img


def make_si_crystal_small(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """7. si-crystal-small (16x16): Radiating trio of sky-cyan crystals in stone-moss clump."""
    c = Canvas(16, 16)
    ink = R["ink"]
    stn = R["stone"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    mos = R["moss"]

    # Grounded lower-right contact shadow
    c.hline(4, 14, 14, ink[0])
    c.put(14, 13, ink[0])

    # 1) Left shard splaying outward-left (\ angle: tip x=2..3, y=6 -> base x=4..6, y=12)
    c.put(2, 6, wht[6])
    c.put(3, 6, gls[5])
    for dy in range(6):
        y = 7 + dy
        x0 = 2 + (dy + 1) // 2
        c.put(x0 - 1, y, blu[2])
        c.put(x0, y, wht[6] if dy <= 1 else gls[6])
        c.put(x0 + 1, y, tel[4])
        c.put(x0 + 2, y, blu[2])

    # 2) Right shard splaying outward-right (/ angle: tip x=12..13, y=5 -> base x=9..11, y=12)
    c.put(12, 5, wht[6])
    c.put(13, 5, gls[4])
    for dy in range(7):
        y = 6 + dy
        x0 = 11 - (dy + 1) // 2
        c.put(x0, y, gls[6])
        c.put(x0 + 1, y, tel[4])
        c.put(x0 + 2, y, blu[3])
        c.put(x0 + 3, y, gls[1])

    # 3) Main central proud sky-crystal prism (x=6..9, y=2..12) with 3/4 beveled top
    c.put(7, 2, wht[6])
    c.put(8, 2, gls[5])
    c.put(6, 3, wht[6])
    c.put(7, 3, wht[6])
    c.put(8, 3, gls[5])
    c.put(9, 3, blu[3])
    for y in range(4, 12):
        c.put(5, y, blu[2] if y >= 5 else gls[4])
        c.put(6, y, wht[6] if y <= 7 else gls[6])
        c.put(7, y, gls[5])
        c.put(8, y, tel[4] if y <= 8 else blu[4])
        c.put(9, y, gls[1])
    c.put(7, 4, wht[6])            # 3/4 front apex ridge corner

    # Irregular sculpted stone & moss clump cradling crystal base (x=2..13, y=11..13)
    c.put(3, 11, wht[5])
    c.put(4, 11, wht[4])
    c.put(11, 11, stn[4])
    c.put(12, 11, stn[3])
    c.hline(2, 13, 12, stn[3])
    c.put(2, 12, stn[2])
    c.put(3, 12, wht[4])
    c.put(5, 12, mos[4])
    c.put(6, 12, mos[3])
    c.put(7, 12, gls[6])           # glowing cyan root seam
    c.put(8, 12, gls[4])
    c.put(9, 12, stn[4])
    c.put(10, 12, wht[3])
    c.put(12, 12, stn[2])
    c.put(13, 12, stn[1])
    c.hline(3, 13, 13, stn[0])
    c.put(4, 13, stn[2])
    c.put(5, 13, mos[1])
    c.put(8, 13, stn[1])

    return c.img


def make_si_cupboard(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """8. si-cupboard (16x32): Sky-cottage glazed dish hutch & double-door cupboard."""
    c = Canvas(16, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cha = R["cha"]
    fwood = R["floorwood"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    blu = R["blue"]
    gls = R["glass"]

    # Grounded contact shadow (y=29..30)
    c.hline(3, 14, 30, ink[0])
    c.vline(14, 27, 30, ink[0])
    c.hline(4, 11, 29, ink[0])

    # --- 5px DEEP 3/4 WOODEN CROWN TOP PLANE (y=2..6, x=2..13) ---
    c.hline(3, 12, 2, wood[1])
    c.vline(2, 2, 17, wood[1])
    c.vline(13, 2, 17, wood[0])
    c.span_fill(3, 3, 10, 5, cha[5])
    c.span_fill(11, 3, 12, 5, cha[4])
    c.hline(3, 10, 3, cha[6])
    c.put(5, 4, cha[4])
    c.put(6, 4, cha[4])
    c.put(10, 5, fwood[3])
    c.hline(3, 11, 6, cha[7])
    c.put(12, 6, cha[5])
    c.put(2, 2, org[4])
    c.put(13, 2, org[3])
    c.put(2, 6, yel[5])
    c.put(13, 6, org[4])

    # Eave shadow beneath cornice (y=7)
    c.hline(3, 12, 7, dwood[1])

    # --- UPPER HUTCH DISPLAY SHELVES (y=8..17, x=2..13) ---
    c.vline(3, 8, 17, cha[5])
    c.vline(12, 8, 17, cha[3])
    c.span_fill(4, 8, 11, 17, dwood[1])

    # Shelf 1 (y=8..11): Decorative cobalt & white sky-porcelain plate + gilded canister
    c.span_fill(5, 8, 6, 11, wht[5])
    c.vline(4, 9, 10, wht[6])
    c.vline(7, 9, 10, wht[3])
    c.put(5, 9, blu[4])
    c.put(6, 10, blu[3])
    c.put(5, 8, wht[6])
    c.put(9, 8, yel[5])
    c.span_fill(9, 9, 10, 11, org[4])
    c.put(9, 9, yel[5])
    c.put(10, 10, org[2])
    c.put(10, 11, org[2])

    # Mid shelf plank (y=12)
    c.hline(4, 11, 12, cha[5])
    c.put(10, 12, cha[4])
    c.put(11, 12, cha[3])

    # Shelf 2 (y=13..17): Stacked porcelain bowls + glowing sky-glass pitcher
    c.hline(4, 6, 14, wht[6])
    c.hline(4, 6, 15, blu[4])
    c.hline(4, 6, 16, wht[4])
    c.hline(5, 6, 17, wht[3])
    c.put(9, 13, wht[6])
    c.put(8, 14, gls[6])
    c.put(9, 14, gls[5])
    c.span_fill(8, 15, 10, 17, gls[4])
    c.vline(8, 15, 17, gls[6])
    c.put(11, 15, gls[3])

    # --- PROJECTING WAIST COUNTER LEDGE (y=18..19, x=1..14) ---
    c.put(1, 18, wood[1])
    c.put(14, 18, wood[0])
    c.hline(2, 13, 18, cha[7])
    c.put(12, 18, cha[5])
    c.put(13, 18, cha[4])
    c.put(1, 19, wood[0])
    c.put(14, 19, wood[0])
    c.hline(2, 13, 19, cha[4])
    c.hline(3, 10, 19, cha[5])

    # Under-counter shadow (y=20)
    c.hline(2, 13, 20, wood[0])
    c.hline(3, 12, 20, dwood[1])

    # --- LOWER DOUBLE-DOOR CABINET (y=21..29, x=2..13) ---
    c.vline(2, 21, 29, wood[1])
    c.vline(13, 21, 29, wood[0])
    c.vline(3, 21, 28, cha[5])
    c.vline(12, 21, 28, cha[3])

    c.span_fill(4, 21, 7, 27, cha[4])
    c.span_fill(8, 21, 11, 27, cha[3])
    c.vline(7, 21, 27, wood[1])
    c.vline(4, 22, 26, cha[5])
    c.hline(4, 6, 21, cha[5])
    c.hline(4, 6, 27, cha[2])
    c.vline(8, 22, 26, cha[4])
    c.hline(8, 11, 21, cha[4])
    c.vline(11, 22, 26, cha[2])
    c.hline(8, 11, 27, cha[2])

    # Twin gilded brass door knobs
    c.put(6, 24, yel[5])
    c.put(6, 25, org[3])
    c.put(9, 24, yel[5])
    c.put(9, 25, org[2])

    # Base apron molding (y=28) & short bracket feet (y=29..30)
    c.hline(3, 12, 28, wood[1])
    c.hline(4, 10, 28, cha[3])
    c.put(2, 29, wood[1])
    c.put(3, 29, cha[5])
    c.put(2, 30, wood[0])
    c.put(3, 30, yel[5])
    c.put(12, 29, cha[3])
    c.put(13, 29, wood[0])
    c.put(12, 30, org[3])
    c.put(13, 30, wood[0])

    return c.img


def make_si_desk(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """9. si-desk (32x16): Celestial observatory star-chart desk with brass armillary globe."""
    c = Canvas(32, 16)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cha = R["cha"]
    fwood = R["floorwood"]
    org = R["orange"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    crm = R["cream"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded contact shadow beneath desk legs & kneehole (y=14..15)
    c.hline(3, 11, 15, ink[0])
    c.hline(21, 30, 15, ink[0])
    c.hline(5, 29, 14, ink[0])
    c.put(30, 14, ink[0])

    # --- 6px DEEP 3/4 PARALLEL DESKTOP PLANE (y=2..7, x=2..29) ---
    c.hline(3, 28, 2, wood[1])
    c.vline(2, 3, 8, wood[1])
    c.vline(29, 3, 8, wood[0])

    c.span_fill(3, 3, 28, 7, cha[4])
    c.hline(3, 26, 3, cha[6])      # bright sunlit upper-left desktop rim
    c.vline(3, 3, 7, cha[6])
    c.vline(4, 3, 7, cha[5])
    c.vline(28, 3, 7, fwood[2])

    # Gilded brass corner inlays on desktop corners
    for cx, cy, col in (
        (2, 2, org[4]), (3, 2, yel[5]), (28, 2, org[4]), (29, 2, org[3]),
        (2, 8, yel[5]), (3, 8, yel[5]), (28, 8, org[4]), (29, 8, org[3]),
    ):
        c.put(cx, cy, col)

    # --- UNROLLED CELESTIAL STAR-CHART SCROLL ON DESKTOP (x=5..17, y=3..6) ---
    c.vline(5, 3, 6, crm[6])
    c.put(5, 6, crm[4])
    c.vline(17, 3, 6, crm[5])
    c.put(17, 6, crm[3])
    c.span_fill(6, 3, 16, 6, nav[1])
    c.hline(6, 16, 3, nav[2])
    # Clear connected constellation arc (4 bright stars linked by sky-blue line!)
    c.put(7, 5, yel[5])            # star 1
    c.put(8, 5, blu[4])
    c.put(9, 4, blu[4])
    c.put(10, 4, wht[6])           # star 2 (bright alpha star)
    c.put(11, 4, blu[4])
    c.put(12, 5, blu[4])
    c.put(13, 5, yel[5])           # star 3
    c.put(14, 4, blu[4])
    c.put(15, 3, yel[5])           # star 4
    c.put(8, 3, gls[5])            # faint zenith star

    # Cobalt inkwell & white feather quill (x=19..21, y=1..5)
    c.put(19, 5, nav[2])
    c.put(19, 4, blu[4])
    c.put(20, 3, wht[6])
    c.put(20, 2, wht[6])
    c.put(21, 1, wht[5])

    # --- MINIATURE BRASS ARMILLARY SPHERE / ASTROLABE GLOBE (x=23..27, y=1..6) ---
    c.put(24, 1, yel[5])
    c.put(25, 1, org[4])
    c.put(23, 2, yel[5])
    c.put(24, 2, wht[6])
    c.put(25, 2, gls[6])
    c.put(26, 2, org[4])
    c.put(23, 3, org[4])
    c.put(24, 3, gls[5])
    c.put(25, 3, yel[5])
    c.put(26, 3, gls[4])
    c.put(27, 3, org[3])
    c.put(23, 4, yel[5])
    c.put(24, 4, gls[4])
    c.put(25, 4, gls[3])
    c.put(26, 4, org[3])
    c.put(24, 5, org[4])
    c.put(25, 5, yel[5])
    c.hline(24, 26, 6, org[3])
    c.put(24, 6, yel[5])

    # --- CRISP FRONT DESKTOP BULLNOSE MOLDING (y=8) & EAVE SHADOW (y=9) ---
    c.hline(4, 27, 8, cha[6])
    c.hline(5, 18, 8, cha[7])
    c.put(15, 8, org[4])
    c.put(16, 8, yel[5])
    c.hline(3, 28, 9, dwood[0])

    # --- FRONT DRAWER PEDESTALS, ARCHED KNEEHOLE & 3/4 LEGS (y=10..14) ---
    c.vline(3, 9, 14, wood[1])
    c.span_fill(4, 10, 9, 11, cha[4])
    c.vline(4, 10, 11, cha[5])
    c.hline(4, 9, 12, wood[1])
    c.vline(10, 10, 13, wood[1])
    c.put(6, 11, yel[5])
    c.put(7, 11, org[4])

    c.vline(21, 10, 13, wood[1])
    c.span_fill(22, 10, 27, 11, cha[3])
    c.hline(22, 27, 12, wood[0])
    c.vline(28, 9, 14, wood[0])
    c.put(24, 11, yel[5])
    c.put(25, 11, org[3])

    c.hline(11, 20, 10, cha[3])
    c.put(11, 11, cha[2])
    c.put(20, 11, cha[2])
    c.hline(12, 19, 11, dwood[1])

    # 4 legs with 3/4 depth offset
    c.put(4, 13, cha[5])
    c.put(3, 14, org[3])
    c.put(4, 14, yel[5])
    c.put(9, 13, wood[2])
    c.put(10, 13, dwood[1])

    c.put(21, 13, dwood[1])
    c.put(22, 13, wood[2])
    c.put(27, 13, cha[4])
    c.put(27, 14, yel[4])
    c.put(28, 14, org[2])

    return c.img


def make_si_flowerpot(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """10. si-flowerpot (16x16): Gilded terracotta & cream planter overflowing with sky blossoms."""
    c = Canvas(16, 16)
    ink = R["ink"]
    aka = R["aka"]
    wood = R["wood"]
    soil = R["soil"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    blu = R["blue"]
    wht = R["white"]

    # Grounded lower-right contact shadow
    c.hline(5, 13, 14, ink[0])
    c.put(13, 13, ink[0])

    # --- SCULPTED 3/4 PLANTER POT (x=3..12, y=8..13) ---
    c.put(3, 8, wood[1])
    c.put(12, 8, wood[0])
    c.hline(4, 11, 8, crm[5])
    c.put(4, 8, crm[6])
    c.put(5, 8, crm[6])
    c.put(10, 8, crm[3])
    c.put(11, 8, crm[2])
    # Dark potting soil pocket peeking at y=8 inside rim
    c.put(6, 8, soil[0])
    c.put(7, 8, soil[1])
    c.put(8, 8, soil[0])
    # Curved lower lip of collar at y=9 with gilded brass fillet
    c.put(3, 9, wood[1])
    c.put(4, 9, yel[5])
    c.hline(5, 10, 9, org[4])
    c.put(6, 9, yel[5])
    c.put(11, 9, org[2])
    c.put(12, 9, wood[0])

    # Tapered cylindrical terracotta body (x=4..11, y=10..13)
    for y in range(10, 13):
        c.put(4, y, wood[1])
        c.put(5, y, aka[6] if y == 10 else aka[5])
        c.put(6, y, aka[6])
        c.put(7, y, aka[5])
        c.put(8, y, aka[4])
        c.put(9, y, aka[3])
        c.put(10, y, aka[2])
        c.put(11, y, wood[0])
    # Sculpted base foot ring (y=13, x=5..10)
    c.put(5, 13, wood[1])
    c.put(6, 13, crm[5])
    c.put(7, 13, crm[4])
    c.put(8, 13, crm[3])
    c.put(9, 13, crm[2])
    c.put(10, 13, wood[0])

    # --- LUSH CASCADING FOLIAGE CROWN (x=2..13, y=2..9) ---
    c.span_fill(3, 3, 12, 7, fol[3])
    c.hline(5, 10, 2, fol[2])
    for px, py, col in (
        (3, 3, fol[2]), (4, 2, grn[4]), (6, 2, grn[5]),
        (2, 4, fol[2]), (2, 5, fol[4]), (2, 6, fol[3]), (2, 7, fol[0]),
        (13, 4, fol[1]), (13, 5, fol[2]), (13, 6, fol[2]), (13, 7, fol[0]),
        (3, 7, fol[2]), (4, 8, fol[4]), (5, 9, grn[4]),   # left trailing leaf over rim
        (11, 8, fol[2]), (10, 9, fol[1]),                  # right trailing leaf over rim
        (6, 7, fol[1]), (8, 7, fol[1]), (9, 7, fol[2]),
        (3, 5, grn[4]), (7, 5, grn[4]), (12, 4, grn[3]),
    ):
        c.put(px, py, col)

    # --- THREE LUMINOUS SKY-ISLAND BLOSSOMS ---
    # 1) Top-center radiant sky-blue star blossom (x=7..10, y=1..3)
    c.put(8, 1, wht[6])
    c.put(9, 1, blu[4])
    c.put(7, 2, wht[6])
    c.put(8, 2, yel[5])
    c.put(9, 2, blu[5])
    c.put(10, 2, blu[4])
    c.put(7, 3, blu[5])
    c.put(8, 3, wht[6])
    c.put(9, 3, blu[3])

    # 2) Upper-left rosy-coral celestial blossom (x=3..6, y=3..5)
    c.put(4, 3, pnk[5])
    c.put(5, 3, pnk[4])
    c.put(3, 4, pnk[5])
    c.put(4, 4, yel[5])
    c.put(5, 4, pnk[5])
    c.put(6, 4, pnk[3])
    c.put(4, 5, pnk[4])
    c.put(5, 5, pnk[3])

    # 3) Right ivory-lilac blossom (x=9..12, y=4..6)
    c.put(10, 4, wht[6])
    c.put(11, 4, pnk[4])
    c.put(9, 5, wht[6])
    c.put(10, 5, org[4])
    c.put(11, 5, wht[5])
    c.put(12, 5, pnk[3])
    c.put(10, 6, wht[5])
    c.put(11, 6, pnk[3])

    return c.img


GENERATORS = [
    ("si-crate", (16, 16), make_si_crate),
    ("si-crates", (32, 32), make_si_crates),
    ("si-crop-cabbage", (16, 16), make_si_crop_cabbage),
    ("si-crop-sprout", (16, 16), make_si_crop_sprout),
    ("si-crystal-cluster", (16, 32), make_si_crystal_cluster),
    ("si-crystal-pylon", (16, 32), make_si_crystal_pylon),
    ("si-crystal-small", (16, 16), make_si_crystal_small),
    ("si-cupboard", (16, 32), make_si_cupboard),
    ("si-desk", (32, 16), make_si_desk),
    ("si-flowerpot", (16, 16), make_si_flowerpot),
]


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, expected_size, fn in GENERATORS:
        img = fn(ramps)
        assert img.size == expected_size, f"{item_id}: got {img.size}, expected {expected_size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Generated {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
