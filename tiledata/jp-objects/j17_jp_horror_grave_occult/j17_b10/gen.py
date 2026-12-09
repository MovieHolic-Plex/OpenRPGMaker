#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J17 Japanese Horror, Graveyard & Occult — Batch j17_b10
(공포·오컬트·퇴마 마이크로소품 10종 — all 32x16 px / 2x1 tiles, Class C)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x in (x1, x2)) and (y in (y1, y2)):
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j17-ofuda-stack-br (32x16, 2x1, Class C)
# Bundle of yellow brush-written exorcism ofuda paper talismans resting beside a
# vermilion ink box.
# ==============================================================================
def gen_ofuda_stack_br() -> None:
    c = Canvas(32, 16)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 15, 14, pv[0], pv[1])
    c.shadow_rect(17, 11, 26, 14, pv[0], pv[1])
    c.shadow_rect(27, 11, 30, 14, pv[0], pv[1])

    # --- LEFT: Bound 3/4 Bundle of Yellow Exorcism Ofuda Talismans (x=1..14, y=2..13) ---
    # Outer dark-amber contour of stacked paper talisman deck
    c.stroke_rect(1, 2, 13, 10, wd[2])
    c.vline(14, 4, 12, wd[1])          # slightly fanned lower sheets jutting 1px right
    c.hline(2, 13, 13, dw[1])          # bottom contact edge of thick paper bundle

    # Layered 3/4 front & side paper stack thickness (y=11..12, x=2..13)
    c.hline(2, 13, 11, yl[3])
    c.hline(2, 13, 12, or_[2])
    c.set(5, 11, yl[4])                # crisp individual paper-sheet riffle lines
    c.set(10, 11, yl[4])
    c.set(13, 5, yl[4])
    c.set(13, 7, or_[3])
    c.set(13, 9, yl[3])

    # Sunlit yellow ofuda top sheet face (x=2..12, y=3..9)
    c.fill_rect(2, 3, 12, 9, yl[5])
    c.hline(2, 12, 3, yl[5])
    c.set(2, 3, wh[6])                 # crisp top-left paper highlight
    c.hline(2, 12, 9, yl[4])           # subtle front-edge paper bevel

    # Bold vermilion cinnabar brush calligraphy & Sanskrit seal marks across top ofuda!
    # Left stamp border & vertical brush strokes
    c.fill_rect(3, 4, 4, 5, rd[4])     # vermilion shrine top seal stamp
    c.set(3, 4, rd[5])
    c.hline(5, 11, 5, mp[3])           # fierce horizontal brush character stroke
    c.set(6, 4, rd[3])
    c.set(10, 4, rd[4])
    c.hline(4, 11, 7, rd[3])           # lower calligraphy glyph strokes
    c.set(5, 8, mp[2])
    c.set(9, 8, rd[4])
    c.set(11, 6, dw[1])                # tiny black sumi accent stroke

    # Crisp White Washi Paper Belly-Band (Obi) binding the middle of the bundle (x=7..8, y=2..12)
    c.fill_rect(7, 3, 8, 9, wh[6])
    c.hline(7, 8, 2, cw[3])
    c.hline(7, 8, 9, cw[4])
    c.hline(7, 8, 10, cw[3])           # band wrapping tightly down front thickness!
    c.hline(7, 8, 11, cw[2])
    c.hline(7, 8, 12, cw[1])
    c.set(7, 6, rd[4])                 # red-and-white mizuhiki knot cord in center of band!
    c.set(8, 6, mp[3])

    # --- CENTER-RIGHT: Open Black-Lacquer Vermilion Ink Paste Box (Shuniku, x=16..25, y=3..13) ---
    # 3/4 square black-and-gold lacquer seal-ink box
    c.stroke_rect(16, 3, 25, 10, kr[0])
    c.hline(17, 24, 13, kr[0])
    c.vline(16, 10, 12, kr[1])
    c.vline(25, 10, 12, kr[0])

    # Lacquer top rim with tiny gold-leaf corner accents (x=17..24, y=4..9)
    c.stroke_rect(17, 4, 24, 9, kr[3])
    c.hline(17, 24, 4, kr[4])
    c.set(17, 4, yl[5])                # gold maki-e corner glint
    c.set(24, 4, yl[4])

    # Glowing Vermilion Cinnabar Seal-Ink Sponge Pad recessed inside (x=18..23, y=5..8)
    c.fill_rect(18, 5, 23, 8, rd[4])
    c.hline(18, 23, 5, mp[2])          # recessed inner shadow under top rim
    c.hline(19, 22, 6, rd[5])          # rich moist cinnabar vermilion sheen
    c.set(19, 6, or_[5])
    c.hline(18, 23, 8, rd[3])

    # 2px Front 3/4 Black-Lacquer Box Body with Gold Rim Line (y=11..12)
    c.hline(17, 24, 10, yl[3])         # fine brass/gold lip seam
    c.hline(17, 24, 11, kr[2])
    c.hline(17, 24, 12, kr[1])
    c.set(20, 11, yl[4])               # tiny brass front clasp

    # --- FAR-RIGHT: Exorcist Bamboo Talisman Brush dipped in Vermilion Ink (x=27..30, y=2..13) ---
    c.vline(28, 2, 8, cd[5])           # sunlit bamboo brush handle
    c.vline(29, 2, 8, wd[3])           # shaded right side of bamboo shaft
    c.vline(27, 2, 9, dw[1])
    c.vline(30, 2, 9, dw[0])
    c.set(28, 5, wd[3])                # bamboo node ring
    c.hline(28, 29, 9, kr[2])          # dark horn ferrule collar
    # White goat-hair brush tip soaked bright vermilion at the point (y=10..13)
    c.hline(28, 29, 10, wh[5])
    c.set(27, 10, cw[2])
    c.hline(28, 29, 11, rd[4])
    c.set(28, 12, rd[5])
    c.set(29, 12, mp[2])
    c.set(28, 13, mp[1])

    c.save("jp-j17-ofuda-stack-br")


# ==============================================================================
# 2. jp-j17-cursed-vhs-tape (32x16, 2x1, Class C)
# Unlabeled black VHS videotape with handwritten crimson stripe beside a cracked
# audio cassette.
# ==============================================================================
def gen_cursed_vhs_tape() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    gl = P["glass"]
    dw = P["darkwood"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 18, 14, pv[0], pv[1])
    c.shadow_rect(20, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Unlabeled Matte-Black Cursed VHS Videocassette (x=1..17, y=2..13) ---
    # Outer dark plastic VHS casing contour
    c.stroke_rect(1, 2, 17, 11, kr[0])
    c.hline(2, 16, 13, kr[0])
    c.vline(1, 11, 12, kr[0])
    c.vline(17, 11, 12, kr[0])

    # 3/4 Top Plastic Shell Face (x=2..16, y=3..10)
    c.fill_rect(2, 3, 16, 10, kr[2])
    c.hline(2, 16, 3, kr[4])           # top-edge tape guard flap bevel highlight
    c.set(2, 3, st[5])                 # crisp plastic corner glint
    c.vline(2, 4, 10, kr[3])
    c.vline(16, 4, 10, kr[1])

    # Twin transparent VHS spool windows (left reel x=3..6, right reel x=12..15, y=4..6)
    # Left window (full dark magnetic tape wound on white toothed hub)
    c.fill_rect(3, 4, 6, 6, dw[1])
    c.set(4, 5, wh[6])                 # white VHS reel hub gear center
    c.set(5, 5, cw[4])
    c.set(3, 4, gl[5])                 # clear plastic window reflection
    # Right window (half-unwound reel showing glass window & hub)
    c.fill_rect(12, 4, 15, 6, kr[1])
    c.set(13, 5, wh[5])
    c.set(14, 5, dw[2])
    c.set(12, 4, gl[5])
    c.set(15, 6, gl[3])

    # Unlabeled Stark White Face/Center Sticker with Handwritten Crimson Cursed Stripe! (x=4..14, y=7..9)
    c.fill_rect(4, 7, 14, 9, wh[5])
    c.hline(4, 13, 7, wh[6])
    c.set(14, 9, cr[3])                # slightly peeled/aged sticker corner
    # Frantic handwritten crimson-blood warning slash / scrawl across the label
    c.hline(5, 12, 8, rd[4])
    c.set(6, 7, rd[3])
    c.set(9, 8, mp[2])
    c.set(11, 9, rd[3])
    c.set(13, 8, mp[3])

    # 2px Front 3/4 VHS Spine Edge with Recessed Label Groove (y=11..12)
    c.hline(2, 16, 11, kr[3])          # front top edge lip
    c.hline(5, 13, 11, cr[4])          # thin torn spine sticker edge
    c.set(7, 11, rd[3])
    c.set(10, 11, rd[4])
    c.hline(2, 16, 12, kr[1])

    # --- RIGHT: Cracked Vintage Audio Cassette with Spilled Magnetic Tape (x=19..30, y=4..14) ---
    # Outer smoky-grey plastic compact cassette shell
    c.stroke_rect(19, 4, 30, 11, kr[1])
    c.hline(20, 29, 12, kr[0])

    # 3/4 Cassette Top Face (x=20..29, y=5..10)
    c.fill_rect(20, 5, 29, 10, st[4])
    c.hline(20, 28, 5, cw[4])          # sunlit top plastic bevel

    # Vintage cream-and-red A-side paper label band (x=21..28, y=6..8)
    c.fill_rect(21, 6, 28, 8, cr[5])
    c.hline(21, 28, 6, rd[4])          # classic retro red top stripe on cassette label
    # Twin micro sprocket holes inside cassette window (x=22 and x=27, y=7..8)
    c.set(22, 7, kr[1])
    c.set(23, 7, wh[6])
    c.set(26, 7, dw[2])                # dark tape visible in center window
    c.set(24, 7, dw[1])
    c.set(25, 7, dw[2])
    c.set(27, 7, kr[1])

    # Jagged dark fracture crack splitting the right side of the cassette!
    c.set(28, 5, kr[0])
    c.set(27, 6, kr[0])
    c.set(26, 8, kr[0])
    c.set(27, 9, kr[0])
    c.set(28, 10, kr[0])

    # Raised trapezoid head-shield housing at bottom front of cassette (x=21..28, y=9..11)
    c.hline(21, 28, 9, st[5])
    c.hline(22, 27, 10, st[3])
    c.set(23, 10, kr[1])               # guide roller holes
    c.set(26, 10, kr[1])
    c.hline(20, 29, 11, st[2])

    # Tangled dark-brown magnetic tape ribbon pulled out from bottom of broken cassette! (y=12..14)
    c.set(23, 12, dw[1])
    c.set(24, 13, wd[3])
    c.set(25, 13, dw[1])
    c.set(26, 12, dw[2])
    c.set(27, 13, wd[4])
    c.set(28, 14, dw[1])
    c.set(22, 13, dw[2])
    c.set(21, 14, dw[1])

    c.save("jp-j17-cursed-vhs-tape")


# ==============================================================================
# 3. jp-j17-juzu-beads-bell (32x16, 2x1, Class C)
# Dark wooden Buddhist prayer beads coiled beside a gleaming brass exorcism
# kagura bell.
# ==============================================================================
def gen_juzu_beads_bell() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    pk = P["pink"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.8, 12.8, 6.2, 2.2, pv[0], pv[1])
    c.shadow_oval(23.5, 12.6, 6.4, 2.2, pv[0], pv[1])

    # --- LEFT: Coiled Dark Ebony Buddhist Juzu Prayer Beads + Silk Tassels (x=1..15, y=3..14) ---
    # Helper to stamp crisp 2x2 rounded 3D wooden beads along an oval prayer loop
    bead_centers = [
        (5, 3), (8, 3), (11, 4),
        (13, 6), (13, 8),
        (11, 10), (8, 11), (5, 11),
        (3, 9), (2, 7), (3, 5),
    ]
    for bx, by in bead_centers:
        c.set(bx, by, wd[4])           # sunlit top-left polished ebony/rosewood glint
        c.set(bx + 1, by, wd[2])
        c.set(bx, by + 1, dw[2])
        c.set(bx + 1, by + 1, dw[0])   # 3/4 underside shadow of each bead
    # Add extra cedar specular highlights on top-left beads so individual spheres pop at 1x!
    for bx, by in [(5, 3), (8, 3), (3, 5), (2, 7), (5, 11)]:
        c.set(bx, by, cd[5])

    # Larger Pale Ivory/Crystal Mother-Bead (Oyadama) at bottom-right of loop (x=11..12, y=10..11)
    c.set(11, 10, wh[6])
    c.set(12, 10, cr[5])
    c.set(11, 11, cr[4])
    c.set(12, 11, wd[2])

    # Twin Braided Crimson-Purple Silk Tassels (Fusa) fanning from mother-bead (x=11..15, y=12..14)
    c.set(12, 12, mp[3])               # silk knot cord
    c.set(13, 12, rd[4])
    # Upper tassel plume
    c.hline(13, 15, 11, rd[4])
    c.set(14, 11, pk[4])
    c.set(15, 12, mp[2])
    # Lower tassel plume
    c.hline(11, 14, 13, mp[3])
    c.set(12, 13, rd[4])
    c.hline(12, 14, 14, mp[1])

    # --- RIGHT: Gleaming Brass Shinto Exorcism Kagura-Suzu Bell & Red Handle (x=17..30, y=2..14) ---
    # Tiered pyramid cluster of 5 gleaming golden-brass bells on left-upper end (x=17..24, y=2..11)
    # Central brass tree stem inside cluster
    c.fill_rect(19, 5, 22, 8, or_[2])

    def draw_brass_bell(bx: int, by: int) -> None:
        """3x3 gleaming round goldensuzu bell with dark sound-slit mouth."""
        c.fill_rect(bx, by, bx + 2, by + 2, yl[4])
        c.set(bx, by, wh[6])           # bright metallic brass specular glint
        c.set(bx + 1, by, yl[5])
        c.set(bx + 2, by, or_[3])
        c.set(bx, by + 1, yl[5])
        c.set(bx + 2, by + 1, or_[2])
        c.set(bx, by + 2, or_[3])
        c.set(bx + 1, by + 2, kr[0])   # dark bell resonator slit!
        c.set(bx + 2, by + 2, or_[1])

    # Back/top bells first, then foreground bells for crisp 3/4 depth overlap!
    draw_brass_bell(20, 2)             # top crown bell
    draw_brass_bell(17, 4)             # far-left apex bell
    draw_brass_bell(22, 4)             # upper-right tier bell
    draw_brass_bell(18, 8)             # lower-left foreground bell
    draw_brass_bell(21, 7)             # center-front gleaming bell

    # Brass collar ring joining bell cage to red-lacquered handle (x=24, y=7..9)
    c.vline(24, 7, 9, yl[5])
    c.set(24, 9, or_[2])

    # Red-lacquered wooden Kagura handle angled toward bottom-right (x=25..29, y=8..11)
    c.hline(25, 28, 8, rd[4])
    c.set(25, 8, rd[5])
    c.hline(25, 29, 9, rd[3])
    c.hline(26, 29, 10, mp[2])
    c.vline(29, 8, 10, yl[5])          # brass pommel cap at end of handle!
    c.set(29, 10, or_[3])

    # Trailing Red & Crisp White Ritual Silk Ribbons streaming from pommel (x=26..30, y=11..14)
    c.set(28, 11, wh[6])
    c.set(29, 11, rd[4])
    c.set(30, 12, rd[3])
    c.set(27, 12, wh[5])
    c.set(26, 13, cw[3])
    c.set(29, 13, mp[3])
    c.set(30, 13, rd[4])

    c.save("jp-j17-juzu-beads-bell")


# ==============================================================================
# 4. jp-j17-straw-doll-nail (32x16, 2x1, Class C)
# Miniature folklore straw doll resting beside a tiny iron hammer and dark iron
# nails.
# ==============================================================================
def gen_straw_doll_nail() -> None:
    c = Canvas(32, 16)
    sw = P["straw"]
    yl = P["yellow"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    br = P["brick"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.5, 13.0, 6.2, 2.0, pv[0], pv[1])
    c.shadow_rect(17, 12, 24, 14, pv[0], pv[1])
    c.shadow_rect(25, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Japanese Folklore Straw Curse Doll (Wara-ningyo, x=1..14, y=2..14) ---
    # Woven rice-straw head bundle (x=6..9, y=2..5)
    c.hline(6, 9, 2, sw[1])
    c.fill_rect(6, 3, 9, 4, sw[4])
    c.vline(5, 3, 4, sw[1])
    c.vline(10, 3, 4, sw[0])
    c.set(6, 3, sw[5])                 # sunlit dry straw fibers
    c.set(8, 3, sw[3])
    c.hline(6, 9, 5, wd[2])            # tight dark hemp neck binding cord!

    # Outstretched horizontal bound straw arms (x=1..14, y=6..8)
    c.hline(2, 13, 6, sw[4])
    c.hline(2, 13, 7, sw[3])
    c.hline(2, 13, 8, sw[1])
    # Fringed splayed straw ends at left & right hands + wrist bindings
    c.set(1, 6, sw[5])
    c.set(1, 8, sw[2])
    c.vline(3, 6, 8, wd[2])            # left wrist twine tie
    c.vline(12, 6, 8, wd[2])           # right wrist twine tie
    c.set(14, 6, sw[4])
    c.set(14, 8, sw[1])

    # Torso wrapped in white curse-paper strip with crimson nail/heart stain! (x=6..9, y=6..10)
    c.fill_rect(6, 6, 9, 9, wh[5])
    c.set(6, 6, wh[6])
    c.set(7, 7, rd[4])                 # ominous crimson curse mark / puncture spot on chest!
    c.set(8, 7, mp[2])
    c.set(7, 8, mp[3])
    c.hline(6, 9, 10, sw[2])           # straw waist twist

    # Split woven straw legs angled outward (left leg x=4..6, right leg x=9..11, y=11..13)
    # Left leg
    c.set(5, 11, sw[4])
    c.set(6, 11, sw[2])
    c.set(4, 12, sw[4])
    c.set(5, 12, wd[2])                # ankle twine knot
    c.set(4, 13, sw[3])
    c.set(5, 13, sw[0])
    # Right leg
    c.set(9, 11, sw[3])
    c.set(10, 11, sw[2])
    c.set(10, 12, wd[2])               # ankle twine knot
    c.set(11, 12, sw[3])
    c.set(10, 13, sw[1])
    c.set(11, 13, sw[0])

    # --- CENTER: Miniature Forged Iron Hammer (Kanazuchi, x=16..23, y=3..13) ---
    # Wooden handle shaft extending vertically/slightly angled (x=19..20, y=2..13)
    c.hline(19, 20, 2, cd[5])          # handle top wedge protruding through iron eye
    c.vline(19, 6, 13, cd[4])          # sunlit ash wood handle
    c.vline(20, 6, 13, wd[3])          # shaded right side of handle
    c.vline(18, 7, 13, dw[1])
    c.vline(21, 7, 13, dw[0])
    c.hline(19, 20, 13, dw[1])

    # Heavy Forged Dark-Iron Hammer Head in 3/4 Top-Down View (x=16..23, y=3..6)
    c.stroke_rect(16, 3, 23, 6, kr[0])
    c.hline(17, 22, 4, st[4])          # 3/4 top iron face
    c.set(17, 4, cw[5])                # cold steel bevel glint
    c.set(19, 4, cd[4])                # wooden eye wedge visible on top!
    c.hline(17, 22, 5, st[2])          # front iron cheek
    c.vline(16, 4, 5, st[5])           # gleaming flat striking face on left
    c.vline(23, 4, 5, st[1])           # tapered peen end on right

    # --- RIGHT: Pair of Heavy Hand-Forged Five-Sun Iron Curse Nails (Gosun-kugi, x=25..30, y=4..13) ---
    # 1) Upright Forged Iron Spike Nail (x=25..27, y=4..12)
    c.hline(25, 27, 4, st[5])          # broad square hand-forged nail head top!
    c.set(25, 4, wh[6])
    c.hline(25, 27, 5, kr[1])          # underside shadow of nail head
    c.vline(26, 6, 11, st[3])          # iron spike shank
    c.vline(25, 6, 10, kr[1])
    c.set(26, 8, br[2])                # dark rust oxidation fleck
    c.set(26, 12, kr[0])               # sharp iron point

    # 2) Second Iron Nail lying diagonally/crossed beside it (x=28..30, y=6..13)
    c.hline(28, 30, 6, st[4])          # second forged nail head
    c.set(28, 6, cw[5])
    c.hline(28, 30, 7, kr[1])
    c.vline(29, 8, 12, st[2])
    c.set(29, 9, br[3])                # rust patina spot
    c.vline(28, 8, 11, kr[0])
    c.set(29, 13, kr[0])               # sharp spike tip

    c.save("jp-j17-straw-doll-nail")


# ==============================================================================
# 5. jp-j17-emf-flashlight (32x16, 2x1, Class C)
# Handheld glowing green-bar EMF ghost detector beside a heavy metallic
# flashlight.
# ==============================================================================
def gen_emf_flashlight() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gr = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(3, 12, 13, 14, pv[0], pv[1])
    c.shadow_rect(15, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Handheld K-II Style Glowing Green-Bar EMF Ghost Detector (x=2..12, y=2..13) ---
    # Top electromagnetic sensor antenna nub (x=4..5, y=2)
    c.hline(4, 5, 2, kr[2])
    c.set(4, 2, st[4])

    # Rugged Dark-Slate ABS Meter Body in 3/4 View (x=2..12, y=3..13)
    c.stroke_rect(2, 3, 12, 11, kr[0])
    c.hline(3, 11, 13, kr[0])
    c.vline(2, 11, 12, kr[1])
    c.vline(12, 11, 12, kr[0])

    # Upper wider sensor head housing (x=3..11, y=4..7) + slightly narrower grip body (y=8..10)
    c.fill_rect(3, 4, 11, 10, kr[2])
    c.hline(3, 11, 4, kr[4])           # sunlit top plastic bevel
    c.set(3, 4, st[5])

    # Recessed Dark LED Bar-Graph Window (x=4..10, y=5..7) — Spiking Glowing Green->Yellow->Red EMF Bars!
    c.fill_rect(4, 5, 10, 7, kr[0])
    # 5 illuminated EMF LED segments glowing intensely!
    c.vline(4, 6, 7, gr[5])            # LED 1: bright eerie green
    c.set(4, 5, wh[6])                 # intense green-white core glow
    c.vline(5, 6, 7, gr[4])            # LED 2: emerald green
    c.vline(6, 6, 7, fl[6])            # LED 3: lime-green surge
    c.vline(8, 6, 7, yl[5])            # LED 4: amber warning spike
    c.vline(10, 5, 7, rd[4])           # LED 5: max paranormal red alert spike!
    c.set(10, 5, rd[5])

    # Lower thumb grip, push-to-scan button & micro scale label (y=8..12)
    c.hline(4, 10, 8, st[3])           # silver mG scale strip under LEDs
    c.fill_rect(6, 9, 8, 10, st[4])    # tactile grey thumb scan switch
    c.set(6, 9, wh[6])
    c.set(4, 10, rd[4])                # tiny power indicator dot
    # 2px 3/4 front casing thickness (y=11..12)
    c.hline(3, 11, 11, kr[3])
    c.hline(3, 11, 12, kr[1])

    # --- RIGHT: Heavy Metallic Patrol Flashlight Lying in 3/4 Perspective (x=15..30, y=4..13) ---
    # Cylindrical Brushed-Aluminum & Dark-Anodized Grip Barrel (x=15..24, y=6..11)
    c.hline(16, 24, 6, st[1])          # top barrel contour
    c.vline(15, 7, 10, st[2])          # tail-cap end on left
    c.hline(16, 24, 7, cw[5])          # bright cylindrical top highlight along metal tube!
    c.hline(16, 24, 8, st[4])          # mid brushed-steel body
    c.hline(16, 24, 9, st[2])          # lower cylindrical roll-off shadow
    c.hline(16, 24, 10, kr[1])         # deep underside shadow
    c.hline(16, 24, 11, kr[0])

    # Textured diamond-knurled dark rubberized grip sleeve in center of barrel (x=18..22, y=7..9)
    for gx in (18, 20, 22):
        c.set(gx, 8, kr[2])
        c.set(gx, 9, kr[1])
    # Raised red rubber push-button switch on top-front of barrel (x=23, y=6..7)
    c.set(23, 6, rd[4])
    c.set(23, 7, rd[3])

    # Flared Heavy Metallic Reflector Head & Glowing 3/4 Lens Face on Right (x=25..30, y=4..12)
    c.hline(25, 29, 4, st[2])
    c.hline(25, 29, 5, wh[6])          # gleaming chrome bezel top highlight!
    c.fill_rect(25, 6, 27, 10, st[4])  # stepped cooling-fin bezel collar
    c.hline(25, 27, 9, st[2])
    c.hline(25, 27, 10, st[1])
    c.hline(25, 29, 11, kr[1])
    c.hline(26, 29, 12, kr[0])

    # 3/4 Elliptical Illuminated Glass Reflector Lens Face facing right (x=28..30, y=5..11)
    c.vline(30, 6, 10, st[2])          # outer bezel rim right edge
    c.fill_rect(28, 6, 29, 10, gl[6])  # cool pale-cyan glass reflector lens
    c.set(28, 6, wh[6])                # crisp glass lens glint
    c.set(28, 8, yl[5])                # glowing warm halogen/LED bulb core inside reflector!
    c.set(29, 8, wh[6])
    c.set(29, 10, gl[4])

    c.save("jp-j17-emf-flashlight")


# ==============================================================================
# 6. jp-j17-salt-sake-cup (32x16, 2x1, Class C)
# Small white ceramic salt purification dish beside a ritual sake saucer and lit
# white candle.
# ==============================================================================
def gen_salt_sake_cup() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    kr = P["kuro"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.0, 12.8, 5.0, 1.7, pv[0], pv[1])
    c.shadow_oval(17.5, 12.8, 4.8, 1.7, pv[0], pv[1])
    c.shadow_oval(27.0, 12.8, 3.6, 1.5, pv[0], pv[1])

    # --- LEFT: White Ceramic Purification Dish with Conical Morishio Salt Mound (x=1..11, y=4..13) ---
    # 3/4 Elliptical Porcelain Saucer Base (x=1..11, y=8..13)
    c.hline(3, 9, 8, cw[2])
    c.hline(2, 10, 9, wh[5])
    c.set(1, 10, cw[1])
    c.set(11, 10, cw[1])
    c.hline(2, 10, 10, cw[4])
    c.hline(2, 10, 11, wh[6])          # sunlit front porcelain rim lip
    c.hline(3, 9, 12, cw[2])           # 1px porcelain foot thickness
    c.hline(4, 8, 13, cw[0])

    # Crisp Conical White Purification Salt Pyramid (Morishio) rising cleanly from dish center (x=3..9, y=4..10)
    # Apex at (6, 4), sunlit pure-white left slope, cool-white shaded right slope!
    c.set(6, 4, wh[6])
    # y=5
    c.set(5, 5, wh[6])
    c.set(6, 5, wh[6])
    c.set(7, 5, cw[5])
    # y=6
    c.hline(5, 6, 6, wh[6])
    c.set(7, 6, cw[4])
    # y=7
    c.hline(4, 6, 7, wh[6])
    c.hline(7, 8, 7, cw[4])
    # y=8
    c.hline(4, 6, 8, wh[6])
    c.hline(7, 8, 8, cw[3])
    # y=9..10 (wide conical salt base resting in saucer)
    c.hline(3, 6, 9, wh[6])
    c.hline(7, 9, 9, cw[4])
    c.hline(4, 6, 10, wh[5])
    c.hline(7, 8, 10, cw[3])

    # --- CENTER: Vermilion-Lacquer Ritual Sake Saucer (Sakazuki, x=13..22, y=7..13) ---
    # Wide shallow 3/4 Shinto ritual sake cup filled with clear sacred sake
    c.hline(15, 20, 7, mp[2])
    c.hline(14, 21, 8, rd[4])
    c.set(13, 9, mp[2])
    c.set(22, 9, mp[1])
    c.set(14, 8, yl[5])                # fine gold-leaf rim accent on vermilion saucer!
    c.set(21, 8, yl[4])

    # Shimmering clear sacred sake pool inside vermilion bowl (x=15..20, y=8..9)
    c.hline(15, 20, 8, cr[5])
    c.set(16, 8, wh[6])                # crisp liquid surface reflection glint!
    c.hline(14, 21, 9, cr[6])
    c.set(14, 9, rd[4])
    c.set(21, 9, rd[3])

    # Front curved vermilion lacquer lip & narrow raised pedestal foot (y=10..13)
    c.hline(14, 21, 10, rd[5])         # sunlit front vermilion rim
    c.set(15, 10, or_[4])
    c.hline(15, 20, 11, mp[2])         # shaded underside curve of bowl
    c.hline(16, 19, 12, rd[3])         # tiny circular lacquer foot ring
    c.hline(16, 19, 13, mp[0])

    # --- RIGHT: Lit White Ritual Taper Candle (Warosoku) in Brass Dish Holder (x=24..30, y=1..13) ---
    # Warm flickering teardrop candle flame (x=26..28, y=1..4)
    c.set(27, 1, or_[4])               # flame tip
    c.set(26, 2, yl[5])
    c.set(27, 2, yl[5])
    c.set(26, 3, yl[5])
    c.set(27, 3, wh[6])                # incandescent white flame core!
    c.set(28, 3, or_[4])
    c.set(27, 4, yl[5])
    c.set(27, 5, kr[1])                # 1px charred paper wick

    # Cylindrical White Wax Candle Body with Melted Drip (x=26..28, y=6..11)
    c.vline(26, 6, 11, wh[6])          # sunlit left wax side
    c.vline(27, 6, 11, wh[5])          # center candle column
    c.vline(28, 6, 11, cw[3])          # shaded right wax side
    c.set(25, 7, wh[6])                # tiny solidified wax drip bead on left!
    c.set(25, 8, cw[4])

    # Dark Brass/Bronze Ritual Candle Saucer Stand (x=24..30, y=10..13)
    c.set(24, 11, yl[4])
    c.set(30, 11, or_[2])
    c.set(25, 10, yl[3])
    c.set(29, 10, or_[2])
    c.hline(25, 29, 11, yl[4])
    c.set(25, 11, yl[5])               # brass saucer rim glint
    c.hline(25, 29, 12, or_[2])
    c.hline(26, 28, 13, kr[0])

    c.save("jp-j17-salt-sake-cup")


# ==============================================================================
# 7. jp-j17-kitsune-mask-s (32x16, 2x1, Class C)
# Crisp white-and-crimson porcelain fox mask resting beside a dark Hannya demon
# mask.
# ==============================================================================
def gen_kitsune_mask_s() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    yl = P["yellow"]
    or_ = P["orange"]
    wd = P["wood"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.8, 13.2, 5.8, 1.8, pv[0], pv[1])
    c.shadow_oval(23.8, 13.2, 5.8, 1.8, pv[0], pv[1])

    # --- LEFT: Crisp White-and-Crimson Porcelain Kitsune Fox Mask (x=1..14, y=2..14) ---
    # Pointed Upright Left & Right Fox Ears (left ear x=2..5, right ear x=10..13, y=2..5)
    # Left ear
    c.set(3, 2, cw[2])
    c.set(2, 3, cw[2])
    c.set(3, 3, wh[6])
    c.set(4, 3, cw[2])
    c.set(2, 4, cw[2])
    c.set(3, 4, rd[4])                 # crimson inner ear triangle!
    c.set(4, 4, wh[6])
    c.set(5, 4, cw[2])
    # Right ear
    c.set(12, 2, cw[1])
    c.set(11, 3, cw[2])
    c.set(12, 3, wh[5])
    c.set(13, 3, cw[1])
    c.set(10, 4, cw[2])
    c.set(11, 4, wh[5])
    c.set(12, 4, rd[4])                # crimson inner ear triangle!
    c.set(13, 4, cw[1])

    # Sculpted White Porcelain Fox Face & Cheeks (x=2..13, y=5..10)
    c.hline(5, 10, 4, cw[2])
    c.fill_rect(3, 5, 12, 9, wh[6])
    c.vline(2, 5, 9, cw[2])
    c.vline(13, 5, 9, cw[1])
    c.vline(11, 5, 9, wh[5])           # smooth 3/4 porcelain shading on right cheek
    c.vline(12, 5, 9, cw[4])

    # Crimson forehead flame/jewel motif (x=7..8, y=5..6)
    c.set(7, 5, rd[4])
    c.set(8, 5, rd[3])
    c.set(7, 6, rd[5])

    # Narrow Upturned Crescent Fox Eye Slits + Crimson Eye-Corner Liner (y=7..8)
    # Left eye
    c.set(4, 7, rd[4])                 # upturned crimson outer eye flick
    c.hline(5, 6, 8, kr[0])            # narrow dark eye slit
    c.set(4, 8, kr[1])
    # Right eye
    c.set(11, 7, rd[3])
    c.hline(9, 10, 8, kr[0])
    c.set(11, 8, kr[1])

    # Crimson Cheek Whisker Markings + Projecting 3D Tapered Fox Snout (y=9..13)
    c.set(3, 9, rd[4])                 # left crimson whisker stripe
    c.set(4, 10, rd[4])
    c.set(12, 9, rd[3])                # right crimson whisker stripe
    c.set(11, 10, rd[3])
    c.set(3, 10, cw[1])
    c.set(12, 10, cw[0])

    # Tapered 3/4 Fox Muzzle & Dark Nose Tip (x=5..10, y=10..13)
    c.fill_rect(5, 10, 10, 11, wh[6])
    c.vline(10, 10, 11, cw[4])
    c.set(4, 11, cw[1])
    c.set(11, 11, cw[0])
    c.hline(6, 9, 12, wh[5])
    c.set(5, 12, cw[1])
    c.set(10, 12, cw[0])
    # Black fox nose tip + vermilion mouth line at snout apex
    c.hline(7, 8, 11, kr[1])           # sculpted dark nose tip!
    c.hline(7, 8, 12, rd[4])           # crimson fox jaw accent
    c.hline(6, 9, 13, cw[0])
    # Trailing crimson silk mask tie cord on left (x=1..2, y=10..12)
    c.set(1, 10, rd[4])
    c.set(1, 11, mp[2])

    # --- RIGHT: Fearsome Dark-Crimson Hannya Demon Noh Mask (x=17..30, y=2..14) ---
    # Twin Sharp Curved Pale-Ivory Demon Horns jutting from brow (x=18..19 and x=28..29, y=2..4)
    c.set(18, 2, wh[6])
    c.set(18, 3, cr[5])
    c.set(19, 3, cr[4])
    c.set(19, 4, yl[3])
    c.set(29, 2, cr[5])
    c.set(29, 3, cr[4])
    c.set(28, 3, cr[5])
    c.set(28, 4, wd[3])

    # Deep Dark-Crimson / Maroon Sculpted Hannya Brow & Cheeks (x=18..29, y=4..10)
    c.hline(20, 27, 4, mp[0])
    c.fill_rect(19, 5, 28, 9, mp[3])
    c.vline(18, 5, 9, mp[1])
    c.vline(29, 5, 9, mp[0])
    # Dramatic scowling V-furrowed forehead wrinkles
    c.hline(20, 22, 5, rd[4])
    c.hline(25, 27, 5, ak[4])
    c.set(23, 6, mp[1])
    c.set(24, 6, mp[1])
    c.vline(27, 6, 9, mp[2])           # 3/4 shaded right demon cheek
    c.vline(28, 6, 9, mp[1])

    # Gleaming Metallic Brass-Gold Demon Eyes with Piercing Dark Pupils! (y=7..8)
    c.set(20, 7, yl[5])
    c.set(21, 7, kr[0])
    c.set(22, 7, yl[4])
    c.set(25, 7, yl[4])
    c.set(26, 7, kr[0])
    c.set(27, 7, yl[5])
    # Sculpted crimson nose bridge & flared nostrils (x=23..24, y=8..9)
    c.vline(23, 7, 9, rd[4])
    c.vline(24, 7, 9, mp[2])
    c.set(19, 8, rd[4])                # high cheekbone ridge highlight

    # Wide Grinning Fanged Demon Mouth & Chin (x=19..28, y=10..13)
    c.vline(19, 10, 11, mp[1])
    c.vline(28, 10, 11, mp[0])
    # Cavernous dark mouth grin (x=20..27, y=10..11) with razor-sharp white upper/lower tusks!
    c.fill_rect(20, 10, 27, 11, kr[0])
    c.set(20, 10, wh[6])               # left sharp demon fang!
    c.set(21, 11, cr[5])               # lower tooth glint
    c.set(23, 10, cr[4])
    c.set(24, 10, cr[4])
    c.set(26, 11, cr[5])
    c.set(27, 10, wh[6])               # right sharp demon fang!
    # Prominent crimson Hannya chin rim (y=12..13)
    c.hline(20, 27, 12, mp[3])
    c.hline(22, 25, 12, rd[3])
    c.hline(21, 26, 13, mp[0])

    c.save("jp-j17-kitsune-mask-s")


# ==============================================================================
# 8. jp-j17-old-diary-key (32x16, 2x1, Class C)
# Aged leather-bound mystery diary stained dark crimson beside a rusted antique
# skeleton key and fountain pen.
# ==============================================================================
def gen_old_diary_key() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    sw = P["straw"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    or_ = P["orange"]
    br = P["brick"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 17, 14, pv[0], pv[1])
    c.shadow_rect(19, 11, 24, 14, pv[0], pv[1])
    c.shadow_rect(26, 11, 30, 14, pv[0], pv[1])

    # --- LEFT: Aged Leather-Bound Mystery Diary Stained Dark Crimson (x=1..16, y=2..13) ---
    # Outer dark mahogany leather book contour
    c.stroke_rect(1, 2, 15, 10, dw[0])
    c.vline(16, 4, 12, dw[1])          # thick yellowed page block visible on right edge
    c.hline(2, 15, 13, dw[0])          # bottom book cover edge

    # Raised ribbed book spine along left side (x=2..3, y=3..12)
    c.fill_rect(2, 3, 3, 12, dw[2])
    c.set(2, 3, wd[4])
    c.hline(2, 3, 5, wd[4])            # raised spine cord rib 1
    c.hline(2, 3, 8, wd[4])            # raised spine cord rib 2
    c.hline(2, 3, 11, wd[3])           # raised spine cord rib 3

    # Worn Chestnut Leather Top Cover Face (x=4..14, y=3..9)
    c.fill_rect(4, 3, 14, 9, dw[4])
    c.hline(4, 13, 3, wd[4])           # sunlit upper leather edge
    # Tarnished antique brass corner protectors on right corners of cover
    c.set(14, 3, yl[4])
    c.set(13, 3, yl[3])
    c.set(14, 9, yl[4])

    # Faded cream paper title plate in center (x=6..10, y=5..7)
    c.fill_rect(6, 5, 10, 7, cr[4])
    c.set(6, 5, cr[5])
    c.hline(7, 9, 6, dw[2])            # tiny faded ink title scrawl

    # Ominous Dried Dark-Crimson Stain splattered across upper-right cover & label! (x=9..14, y=4..8)
    c.fill_rect(10, 4, 13, 6, mp[2])
    c.set(11, 5, mp[1])                # coagulated dark crimson core
    c.set(9, 5, rd[2])                 # stain bleeding onto cream title label!
    c.set(10, 7, mp[2])
    c.set(12, 7, rd[2])
    c.set(13, 8, mp[1])

    # Thick 3/4 Cream Page-Block Fore-Edge along front (y=11..12, x=4..15) & right (x=15, y=4..10)
    c.vline(15, 4, 10, cr[3])
    c.hline(4, 15, 10, dw[1])          # overhanging front leather cover lip
    c.hline(4, 15, 11, cr[4])          # sunlit yellowed antique pages
    c.hline(4, 15, 12, sw[2])          # shaded lower page riffles
    c.set(11, 11, mp[2])               # crimson stain seeping down page edge!
    # Trailing crimson silk bookmark tail emerging from bottom pages (x=7..8, y=12..14)
    c.set(7, 12, rd[4])
    c.set(7, 13, rd[3])
    c.set(8, 14, mp[2])

    # --- CENTER: Rusted Antique Skeleton Key (x=18..23, y=3..13) ---
    # Ornate antique trefoil/oval key bow ring at top with genuine transparent center hole! (x=18..22, y=3..6)
    c.hline(19, 21, 3, br[3])
    c.set(19, 3, yl[3])                # tarnished bronze glint on key bow
    c.vline(18, 4, 5, br[2])
    c.vline(22, 4, 5, dw[1])
    # (19..21, 4..5): leave (20, 4) and (20, 5) transparent for authentic hollow key ring!
    c.set(19, 4, wd[4])
    c.set(21, 4, br[1])
    c.set(19, 5, br[2])
    c.set(21, 5, dw[1])
    c.hline(19, 21, 6, br[2])
    c.set(20, 6, yl[3])                # decorative collar ring

    # Slender Rusted Iron Key Shaft & Notched Skeleton Bit Teeth (x=20..23, y=7..13)
    c.vline(20, 7, 13, br[3])          # oxidized rust-iron stem
    c.vline(19, 7, 12, dw[1])
    c.set(20, 8, st[3])                # worn grey iron glint between rust patches
    c.set(20, 13, dw[0])
    # Skeleton key bit teeth jutting right at bottom (x=21..23, y=10..12)
    c.hline(21, 23, 10, br[3])
    c.set(22, 10, yl[3])
    c.set(21, 11, dw[1])               # ward cutout notch in skeleton bit!
    c.set(23, 11, br[2])
    c.hline(21, 23, 12, br[2])

    # --- RIGHT: Vintage Black-and-Gold Uncapped Fountain Pen (x=26..29, y=2..13) ---
    # Glossy black ebonite fountain pen barrel with gold clip & trim ring
    c.hline(27, 28, 2, kr[3])
    c.fill_rect(27, 3, 28, 9, kr[2])
    c.vline(26, 3, 9, kr[0])
    c.vline(29, 3, 9, kr[0])
    c.vline(27, 3, 6, kr[4])           # sleek cylindrical specular reflection
    c.vline(28, 3, 5, yl[4])           # golden pocket clip along upper barrel!
    c.set(28, 3, yl[5])
    c.hline(27, 28, 7, yl[5])          # gleaming gold center barrel band

    # Tapered grip section & pointed gold fountain nib with dark-crimson ink tip! (y=10..13)
    c.hline(27, 28, 10, kr[1])
    c.set(27, 11, yl[5])               # gleaming gold fountain nib left tine
    c.set(28, 11, or_[3])              # gold nib right tine
    c.set(27, 12, wh[6])               # sharp iridium nib point glint
    c.set(28, 12, mp[2])               # fresh crimson ink drop on nib tip!
    c.set(27, 13, mp[1])

    c.save("jp-j17-old-diary-key")


# ==============================================================================
# 9. jp-j17-incense-matchbx (32x16, 2x1, Class C)
# Ceramic blue-white incense holder burning thin grey smoke beside a vintage
# Showa matchbox.
# ==============================================================================
def gen_incense_matchbx() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    cc = P["concrete"]
    ms = P["moss"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    br = P["brick"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(7.5, 13.0, 5.8, 1.8, pv[0], pv[1])
    c.shadow_rect(17, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Blue-and-White Sometsuke Ceramic Incense Dish Burning Thin Grey Smoke (x=1..14, y=1..13) ---
    # 3/4 Elliptical Blue-and-White Porcelain Incense Saucer (x=2..13, y=8..13)
    c.hline(4, 11, 8, nv[2])           # cobalt-blue glazed back rim
    c.hline(3, 12, 9, wh[6])
    c.set(2, 10, nv[2])
    c.set(13, 10, nv[1])
    # Cobalt-blue porcelain floral rim accents around white glazed dish
    c.set(3, 9, bl[4])
    c.set(6, 8, bl[4])
    c.set(9, 8, bl[4])
    c.set(12, 9, bl[3])

    # Soft grey incense ash bed & tiny blue porcelain center holder bead inside dish (x=4..11, y=9..10)
    c.fill_rect(4, 9, 11, 10, cc[4])
    c.hline(5, 10, 9, cc[3])
    c.fill_rect(6, 9, 7, 10, bl[4])    # miniature cobalt ceramic incense-stick holder stand
    c.set(6, 9, bl[5])

    # Front curved white-and-cobalt ceramic rim & foot (y=11..13)
    c.hline(3, 12, 11, wh[6])
    c.set(4, 11, bl[4])                # painted cobalt blue stripe motif on front rim
    c.set(8, 11, bl[4])
    c.set(11, 11, bl[3])
    c.hline(4, 11, 12, cw[2])
    c.hline(5, 10, 13, nv[1])

    # Slender Green Senko Incense Stick angled upward-right + Glowing Ember + Thin Curling Grey Smoke!
    c.set(7, 8, ms[2])                 # incense stick base inserted into holder
    c.set(8, 7, ms[3])
    c.set(9, 6, ms[3])
    c.set(10, 5, or_[5])               # glowing orange-red burning incense tip!
    c.set(10, 6, rd[4])
    # Delicate 1px curling wisp of pale grey incense smoke drifting up (y=1..4)
    c.set(11, 4, cw[4])
    c.set(10, 3, cw[5])
    c.set(11, 2, cw[3])
    c.set(12, 1, cw[2])

    # --- RIGHT: Vintage Showa Matchbox Slightly Open with Red-Headed Matches (x=16..30, y=5..13) ---
    # Outer Showa Printed Cardboard Matchbox Sleeve (x=16..26, y=5..12)
    c.stroke_rect(16, 5, 25, 10, dw[2])
    c.hline(17, 25, 12, dw[0])
    c.vline(16, 10, 11, dw[1])

    # Nostalgic Showa Cream-Red-Navy Printed Matchbox Top Label (x=17..24, y=6..9)
    c.fill_rect(17, 6, 24, 9, cr[5])
    c.hline(17, 24, 6, cr[6])
    # Classic vintage crimson border & Showa retro red sun/flower emblem inside label!
    c.stroke_rect(18, 6, 23, 9, rd[3])
    c.fill_rect(19, 7, 22, 8, cr[6])
    c.set(20, 7, rd[4])                # retro crimson matchbox emblem center
    c.set(21, 7, rd[3])
    c.set(20, 8, nv[2])                # tiny dark-blue Showa kanji typography

    # Dark-brown phosphorus striker strip along front 3/4 side wall of matchbox! (x=17..25, y=11)
    c.hline(17, 25, 10, cr[4])         # 1px white box edge lip
    c.hline(17, 25, 11, br[1])         # rough dark-brown phosphorus striker band
    c.set(19, 11, br[3])               # striker grit texture dots
    c.set(22, 11, cd[4])               # tiny strike scratch mark

    # Sliding Inner Wooden/Chipboard Drawer jutting right (x=25..29, y=6..11) revealing red-tip matches!
    c.stroke_rect(25, 6, 29, 10, wd[2])
    c.hline(26, 29, 11, wd[1])
    c.fill_rect(26, 7, 28, 9, dw[1])   # dark interior of match drawer
    # Tiny pale wooden matchsticks with bright red match heads nestled inside drawer!
    c.hline(26, 27, 7, cd[6])
    c.set(28, 7, rd[4])                # bright red match head 1!
    c.hline(26, 27, 8, cr[5])
    c.set(28, 8, rd[5])                # bright red match head 2!
    c.set(27, 9, rd[4])                # bright red match head 3!

    # One loose wooden matchstick resting diagonally below/beside the box (x=18..22, y=13)
    c.hline(19, 21, 13, cd[6])
    c.set(18, 13, rd[4])               # loose red match head!

    c.save("jp-j17-incense-matchbx")


# ==============================================================================
# 10. jp-j17-spirit-photo-cl (32x16, 2x1, Class C)
# Scattered monochrome instant spirit photographs resting beside a cracked brass
# magnifying glass.
# ==============================================================================
def gen_spirit_photo_cl() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 10, 11, 12, pv[0], pv[1])
    c.shadow_rect(8, 12, 18, 14, pv[0], pv[1])
    c.shadow_oval(23.8, 10.5, 4.8, 2.0, pv[0], pv[1])
    c.shadow_rect(26, 11, 31, 14, pv[0], pv[1])

    # --- LEFT-BACK: First Scattered Monochrome Instant Spirit Photograph (x=1..10, y=2..11) ---
    # Classic white instant-film frame with wider bottom border
    c.stroke_rect(1, 2, 10, 11, cw[1])
    c.fill_rect(2, 3, 9, 10, wh[5])
    c.hline(2, 9, 3, wh[6])
    # Dark monochrome haunted night photo window (x=3..8, y=4..8)
    c.fill_rect(3, 4, 8, 8, kr[1])
    c.hline(3, 8, 8, kr[2])            # dark monochrome ground horizon
    c.vline(4, 5, 7, kr[3])            # eerie dark monochrome shrine pillar/well silhouette
    c.hline(3, 5, 5, kr[3])
    # Glowing pale monochrome ectoplasm spirit orb anomaly captured on film! (NO people)
    c.set(6, 5, cw[5])
    c.set(7, 5, wh[6])
    c.set(6, 6, gl[5])
    # Wide white bottom Polaroid margin (y=9..10)
    c.hline(2, 9, 9, wh[6])
    c.hline(2, 9, 10, cw[4])

    # --- LEFT-FRONT: Second Overlapping Monochrome Instant Spirit Photograph (x=7..17, y=4..14) ---
    c.stroke_rect(7, 4, 17, 13, cw[1])
    c.hline(8, 16, 14, kr[0])          # 1px crisp card shadow edge
    c.fill_rect(8, 5, 16, 12, wh[6])

    # Dark Monochrome Spirit-Photo Exposure Square (x=9..15, y=5..10)
    c.fill_rect(9, 5, 15, 10, kr[0])
    c.fill_rect(9, 6, 15, 9, kr[1])
    # Eerie monochrome stone well / torii + luminous swirling ghostly spirit-wisp streak! (NO people)
    c.fill_rect(10, 8, 12, 9, kr[3])   # monochrome stone well rim in photo
    c.hline(10, 12, 8, cw[3])
    # Swirling ghostly white/pale-blue spirit-light anomaly rising above the well!
    c.set(13, 6, wh[6])
    c.set(14, 6, cw[4])
    c.set(12, 7, cw[5])
    c.set(13, 7, gl[6])
    c.set(14, 8, cw[3])

    # Classic wide white Polaroid bottom chin (y=11..12) with red circle mark / date scribble
    c.hline(8, 16, 11, wh[6])
    c.hline(8, 16, 12, cw[4])
    c.set(10, 11, kr[2])               # tiny handwritten date ink mark
    c.set(11, 11, kr[3])
    c.set(14, 11, rd[4])               # detective's red marker dot on anomaly photo!

    # --- RIGHT: Cracked Antique Brass Magnifying Glass (x=19..30, y=2..14) ---
    # Round Tarnished-Brass Lens Frame in 3/4 View (x=19..27, y=2..10)
    c.hline(21, 25, 2, or_[1])
    c.hline(20, 26, 3, yl[5])
    c.set(20, 3, or_[2])
    c.set(26, 3, or_[1])
    c.vline(19, 4, 8, or_[2])
    c.vline(27, 4, 8, or_[1])
    c.set(20, 4, wh[6])                # bright brass bezel glint
    c.vline(20, 5, 7, yl[4])
    c.vline(26, 5, 7, or_[3])
    c.hline(20, 26, 9, yl[4])          # 3/4 front brass rim thickness
    c.set(20, 9, or_[2])
    c.set(26, 9, or_[1])
    c.hline(21, 25, 10, dw[1])         # deep brass rim underside shadow

    # Pale Blue-Tinted Magnifying Glass Lens Interior with Diagonal Fracture Crack! (x=21..25, y=4..8)
    c.fill_rect(21, 4, 25, 8, gl[5])
    c.hline(21, 24, 4, gl[6])
    c.hline(22, 25, 8, gl[4])
    # Sharp diagonal crack splitting across the glass lens + white edge refraction!
    c.set(22, 4, gl[1])
    c.set(21, 5, wh[6])
    c.set(23, 5, gl[1])
    c.set(22, 6, wh[6])
    c.set(23, 6, gl[1])
    c.set(24, 7, gl[1])
    c.set(25, 7, wh[6])
    c.set(24, 8, gl[2])

    # Brass Ferrule Collar & Turned Dark-Mahogany Handle jutting to bottom-right (x=26..30, y=9..13)
    c.set(26, 9, yl[5])                # gleaming brass neck ferrule
    c.set(27, 9, or_[3])
    c.set(27, 10, wd[4])               # sunlit mahogany handle top
    c.set(28, 10, dw[3])
    c.set(26, 10, dw[1])
    c.set(28, 11, wd[4])
    c.set(29, 11, dw[2])
    c.set(27, 11, dw[1])
    c.set(29, 12, wd[3])
    c.set(30, 12, yl[4])               # brass end-cap pommel tip!
    c.set(28, 12, dw[0])
    c.hline(29, 30, 13, dw[0])

    c.save("jp-j17-spirit-photo-cl")


# ==============================================================================
# QA 4x Preview Sheet Builder (with 1x corner thumbnails & clean grid)
# ==============================================================================
ITEMS = [
    ("jp-j17-ofuda-stack-br", 2, 1, "C"),
    ("jp-j17-cursed-vhs-tape", 2, 1, "C"),
    ("jp-j17-juzu-beads-bell", 2, 1, "C"),
    ("jp-j17-straw-doll-nail", 2, 1, "C"),
    ("jp-j17-emf-flashlight", 2, 1, "C"),
    ("jp-j17-salt-sake-cup", 2, 1, "C"),
    ("jp-j17-kitsune-mask-s", 2, 1, "C"),
    ("jp-j17-old-diary-key", 2, 1, "C"),
    ("jp-j17-incense-matchbx", 2, 1, "C"),
    ("jp-j17-spirit-photo-cl", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 204
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J17 Japanese Horror, Graveyard & Occult Micro-Props - Batch j17_b10 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 18 + (116 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j17-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ofuda_stack_br()
    gen_cursed_vhs_tape()
    gen_juzu_beads_bell()
    gen_straw_doll_nail()
    gen_emf_flashlight()
    gen_salt_sake_cup()
    gen_kitsune_mask_s()
    gen_old_diary_key()
    gen_incense_matchbx()
    gen_spirit_photo_cl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
