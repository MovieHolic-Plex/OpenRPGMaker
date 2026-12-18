#!/usr/bin/env python3
"""1-Pass blank-slate pixel-art generator for Japanese Rural Objects J02 Batch j02_b04.

10 sprites (16px grid, locked to fable-city.json, binary alpha, zero #000000):
  1. jp-j02-phonebox-ntt-day    (32x48, Form-Class A)
  2. jp-j02-phonebox-ntt-night  (32x48, Form-Class A)
  3. jp-j02-phonebox-broken     (32x48, Form-Class A)
  4. jp-j02-phone-red-showa     (16x32, Form-Class A)
  5. jp-j02-phone-rural-open    (16x32, Form-Class A)
  6. jp-j02-postbox-round-new   (16x32, Form-Class C)
  7. jp-j02-postbox-round-rust  (16x32, Form-Class C)
  8. jp-j02-postbox-round-snow  (16x32, Form-Class C)
  9. jp-j02-postbox-box-retro   (16x32, Form-Class A)
 10. jp-j02-postbox-twin-jp     (16x32, Form-Class A)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
ROOT_DIR = BATCH_DIR.parents[3]
PALETTE_PATH = ROOT_DIR / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in hex_list]
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 255 and (c[0], c[1], c[2]) == (0, 0, 0):
                raise ValueError("Pure black #000000 is forbidden")
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def points(self, pts: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        for x, y in pts:
            self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_tel_text(c: Canvas, y0: int, color: tuple[int, int, int, int], broken: bool = False) -> None:
    """Draw crisp 3x5 'TEL' letters at x=9..21, y=y0..y0+4."""
    # T at x=9..11
    c.hline(9, 11, y0, color)
    c.vline(10, y0 + 1, y0 + 4, color)
    # E at x=14..16
    c.vline(14, y0, y0 + 4, color)
    c.hline(14, 16, y0, color)
    c.hline(14, 15, y0 + 2, color)
    if not broken:
        c.hline(14, 16, y0 + 4, color)
    else:
        c.set(15, y0 + 4, color)
    # L at x=19..21
    if not broken:
        c.vline(19, y0, y0 + 4, color)
        c.hline(19, 21, y0 + 4, color)
    else:
        # Chipped, faded 'L'
        c.vline(19, y0 + 1, y0 + 3, color)
        c.set(20, y0 + 4, color)


def draw_postal_mark_5x6(
    c: Canvas,
    cx: int,
    y0: int,
    main_c: tuple[int, int, int, int],
    shade_c: tuple[int, int, int, int],
    chipped: bool = False,
) -> None:
    """Draw crisp 5px-wide Japanese postal mark '〒' centered at cx, top at y0."""
    # Top bar
    for x in range(cx - 2, cx + 3):
        if chipped and x == cx + 1:
            continue
        c.set(x, y0, shade_c if x == cx + 2 else main_c)
    # y0 + 1 is gap!
    # Second bar
    for x in range(cx - 2, cx + 3):
        if chipped and x == cx - 2:
            continue
        c.set(x, y0 + 2, shade_c if x == cx + 2 else main_c)
    # Center vertical stem descending from second bar
    for y in range(y0 + 3, y0 + 6):
        if chipped and y == y0 + 5:
            continue
        c.set(cx, y, main_c)


def draw_postal_mark_3x5(
    c: Canvas,
    cx: int,
    y0: int,
    main_c: tuple[int, int, int, int],
) -> None:
    """Draw compact 3px-wide '〒' mark centered at cx, top at y0 (for smaller twin/box panels)."""
    c.hline(cx - 1, cx + 1, y0, main_c)
    # y0 + 1 is gap!
    c.hline(cx - 1, cx + 1, y0 + 2, main_c)
    c.vline(cx, y0 + 3, y0 + 4, main_c)


# ==============================================================================
# 1. jp-j02-phonebox-ntt-day (32x48, Form-Class A)
# ==============================================================================
def gen_phonebox_ntt_day() -> Path:
    c = Canvas(32, 48)
    green = R["green"]
    teal = R["teal"]
    steel = R["steel"]
    glass = R["glass"]
    white = R["white"]
    cwhite = R["coolwhite"]
    concrete = R["concrete"]
    asphalt = R["asphalt"]
    yellow = R["yellow"]
    blue = R["blue"]
    kuro = R["kuro"]

    # Grounded opaque shadow (bottom-right)
    c.rect(7, 43, 28, 46, asphalt[0])
    c.hline(8, 27, 47, asphalt[0])
    c.set(29, 44, asphalt[0])
    c.set(29, 45, asphalt[0])

    # Concrete threshold base (x=4..26, y=42..45)
    c.hline(4, 26, 42, concrete[5])
    c.set(4, 42, concrete[2])
    c.set(26, 42, concrete[2])
    c.rect(4, 43, 26, 44, concrete[3])
    c.hline(5, 18, 43, concrete[4])
    c.vline(25, 43, 44, concrete[2])
    c.vline(26, 43, 45, concrete[1])
    c.hline(4, 26, 45, concrete[1])

    # === Form-Class A 3/4 Parallel Roof Cap (x=5..25, y=1..7, 7px deep) ===
    c.hline(5, 25, 1, green[1])
    c.rect(5, 2, 25, 6, green[3])
    c.vline(5, 2, 7, green[1])
    c.vline(25, 2, 7, green[1])
    c.hline(6, 20, 2, green[4])
    c.vline(6, 2, 6, green[4])
    c.vline(24, 2, 6, green[2])
    # Recessed brushed-aluminum top roof deck + skylight vent dome
    c.rect(8, 3, 22, 5, steel[4])
    c.hline(8, 21, 3, steel[3])
    c.rect(11, 3, 19, 4, cwhite[4])
    c.hline(12, 18, 3, cwhite[5])
    c.hline(11, 19, 5, steel[5])
    # Front roof edge highlight (y=7)
    c.hline(6, 24, 7, green[5])
    c.hline(20, 24, 7, green[4])

    # === 'TEL' Header Sign Fascia (x=5..25, y=8..15) ===
    c.rect(5, 8, 25, 15, green[2])
    c.vline(5, 8, 15, green[1])
    c.vline(25, 8, 15, green[0])
    c.hline(6, 24, 8, green[3])
    # Illuminated white sign plate (x=7..23, y=8..14 -> inner 9..13 text)
    c.rect(7, 8, 23, 14, white[6])
    c.hline(7, 23, 8, cwhite[4])
    c.hline(7, 23, 14, cwhite[3])
    c.vline(7, 8, 14, cwhite[4])
    c.vline(23, 8, 14, cwhite[2])
    draw_tel_text(c, 9, teal[1], broken=False)
    # Mint-green lower header trim + 1px under-eave shadow
    c.hline(6, 24, 15, green[3])
    c.set(24, 15, green[2])

    # === Glass Cabin & Anodized Aluminum Frame (x=5..25, y=16..42) ===
    # Outer vertical posts (strictly vertical - zero trapezoid!)
    c.vline(5, 16, 42, steel[1])
    c.vline(6, 16, 41, steel[5])
    c.vline(7, 16, 41, steel[3])
    c.vline(23, 16, 41, steel[3])
    c.vline(24, 16, 41, steel[4])
    c.vline(25, 16, 42, steel[1])
    # Subtle highlights on left aluminum post
    c.vline(6, 17, 28, steel[6])

    # Upper glass pane interior (x=8..22, y=16..29)
    c.rect(8, 16, 22, 29, glass[4])
    c.hline(8, 22, 16, glass[1])  # Under-eave overhang shadow
    c.hline(8, 22, 17, glass[2])
    # Interior back corner mullions for 3D glass box depth
    c.vline(9, 17, 27, glass[3])
    c.vline(21, 17, 27, glass[2])

    # Stainless steel interior shelf (x=8..22, y=27..29)
    c.hline(8, 22, 27, cwhite[4])
    c.hline(8, 22, 28, steel[5])
    c.hline(8, 22, 29, steel[2])

    # NTT Mint-Green Card Payphone inside (x=10..15, y=19..27)
    c.hline(10, 15, 19, green[4])
    c.hline(10, 15, 20, green[5])
    c.rect(10, 21, 15, 26, green[3])
    c.vline(15, 20, 26, green[2])
    # Handset on left cradle (x=9..10, y=20..25)
    c.points([(9, 20), (10, 20), (9, 25), (10, 25)], green[1])
    c.vline(9, 21, 24, kuro[2])
    # Payphone LCD, silver keypad, card slot & coin return
    c.hline(12, 14, 21, kuro[1])
    c.rect(12, 22, 14, 23, steel[6])
    c.set(13, 23, steel[4])
    c.hline(12, 13, 24, yellow[4])  # glowing card slot accent
    c.set(13, 25, kuro[1])          # coin return

    # Stacked Yellow-Pages Telephone Directory on shelf right (x=17..21, y=24..27)
    c.hline(17, 21, 24, yellow[5])
    c.hline(17, 21, 25, yellow[4])
    c.hline(17, 21, 26, white[5])
    c.set(21, 25, yellow[2])
    c.hline(17, 21, 27, blue[3])

    # Daylight diagonal glass specular reflections (upper pane)
    c.points([(8, 19), (9, 18), (8, 22), (9, 21), (10, 20), (11, 19)], glass[6])
    c.points([(18, 19), (19, 18), (20, 18)], glass[5])

    # Vertical silver door push-handle (x=21, y=25..29)
    c.vline(21, 25, 29, cwhite[5])
    c.set(21, 29, steel[3])

    # Middle horizontal aluminum rail (x=6..24, y=30..31)
    c.hline(6, 24, 30, steel[6])
    c.hline(6, 24, 31, steel[3])
    c.set(24, 30, steel[4])

    # Lower glass pane (x=8..22, y=32..39)
    c.rect(8, 32, 22, 39, glass[3])
    c.hline(8, 22, 32, glass[1])
    # Interior floor & phone stand column silhouette behind glass
    c.rect(12, 32, 14, 37, glass[2])
    c.hline(9, 21, 38, steel[3])
    c.hline(8, 22, 39, glass[2])
    # Lower glass diagonal sheen
    c.points([(10, 37), (11, 36), (12, 35), (13, 34), (14, 33)], glass[6])
    c.points([(13, 37), (14, 36), (15, 35), (16, 34)], glass[5])

    # Bottom brushed-aluminum kickplate (x=6..24, y=40..41)
    c.hline(6, 24, 40, steel[5])
    c.hline(6, 24, 41, steel[3])
    c.hline(6, 24, 42, steel[1])

    return c.save("jp-j02-phonebox-ntt-day")


# ==============================================================================
# 2. jp-j02-phonebox-ntt-night (32x48, Form-Class A)
# ==============================================================================
def gen_phonebox_ntt_night() -> Path:
    c = Canvas(32, 48)
    navy = R["navy"]
    kuro = R["kuro"]
    teal = R["teal"]
    green = R["green"]
    yellow = R["yellow"]
    cream = R["cream"]
    straw = R["straw"]
    ink = R["ink"]
    glass = R["glass"]
    steel = R["steel"]

    # Night grounded shadow + eerie warm yellow light spill on pavement front
    c.rect(6, 43, 29, 46, ink[0])
    c.hline(8, 27, 47, ink[0])
    # Eerie yellow light spilling across front threshold & ground
    c.rect(7, 44, 23, 46, straw[1])
    c.rect(9, 44, 21, 45, straw[2])
    c.hline(11, 19, 44, yellow[2])

    # Night concrete base (x=4..26, y=42..45)
    c.hline(4, 26, 42, kuro[4])
    c.hline(8, 22, 42, straw[3])  # Interior light hitting threshold step!
    c.rect(4, 43, 26, 44, kuro[2])
    c.hline(8, 22, 43, straw[2])
    c.hline(4, 26, 45, ink[0])

    # === Night 3/4 Parallel Roof Cap (x=5..25, y=1..7) ===
    c.hline(5, 25, 1, navy[0])
    c.rect(5, 2, 25, 6, teal[0])
    c.vline(5, 2, 7, navy[0])
    c.vline(25, 2, 7, navy[0])
    c.hline(6, 19, 2, teal[1])
    c.vline(6, 2, 6, teal[1])
    # Dark recessed roof deck + faint glow through top skylight dome
    c.rect(8, 3, 22, 5, kuro[2])
    c.rect(11, 3, 19, 4, straw[2])
    c.hline(12, 18, 4, yellow[3])
    c.hline(6, 24, 7, teal[2])

    # === Glowing Eerie Pale-Yellow 'TEL' Header (x=5..25, y=8..15) ===
    c.rect(5, 8, 25, 15, teal[0])
    c.vline(5, 8, 15, navy[0])
    c.vline(25, 8, 15, navy[0])
    # Backlit warm pale-yellow sign plate
    c.rect(7, 8, 23, 14, yellow[5])
    c.rect(8, 9, 22, 13, cream[6])
    c.hline(7, 23, 8, yellow[4])
    c.hline(7, 23, 14, yellow[3])
    draw_tel_text(c, 9, ink[0], broken=False)
    c.hline(6, 24, 15, straw[2])  # Warm under-glow on header lip

    # === Dark Night Aluminum Frame (x=5..25, y=16..42) ===
    c.vline(5, 16, 42, navy[0])
    c.vline(6, 16, 41, kuro[3])
    c.vline(7, 16, 41, kuro[2])
    c.vline(23, 16, 41, kuro[2])
    c.vline(24, 16, 41, kuro[2])
    c.vline(25, 16, 42, navy[0])

    # === Upper Glass Pane: Sickly Pale-Yellow Fluorescent Glow (x=8..22, y=16..29) ===
    c.rect(8, 16, 22, 29, yellow[4])
    # Dark night glass vignette at extreme corners
    c.vline(8, 16, 29, straw[2])
    c.vline(22, 16, 29, straw[2])
    c.points([(8, 16), (22, 16), (8, 17), (22, 17)], glass[0])
    # Bright flickering ceiling fluorescent tube at top center (y=16..18)
    c.hline(10, 20, 16, yellow[4])
    c.hline(9, 21, 17, cream[6])
    c.hline(10, 20, 18, yellow[5])
    c.rect(9, 19, 21, 26, yellow[5])
    c.rect(9, 23, 21, 27, cream[4])

    # Interior shelf bathed in overhead light (x=8..22, y=27..29)
    c.hline(8, 22, 27, yellow[3])
    c.hline(8, 22, 28, straw[2])
    c.hline(8, 22, 29, kuro[1])

    # Silhouetted dark-green payphone unit (EMPTY left cradle!) (x=10..15, y=19..27)
    c.hline(10, 15, 19, green[2])
    c.rect(10, 20, 15, 26, green[0])
    c.rect(11, 21, 14, 25, green[1])
    # Tiny eerie glowing green/amber screen & slot in the dark silhouette
    c.hline(12, 14, 21, green[5])
    c.set(12, 24, yellow[5])
    # Empty hook prong on left side of phone
    c.set(9, 21, kuro[1])

    # Shadowed phonebook silhouette on right of shelf (x=18..21, y=25..27)
    c.hline(18, 21, 25, straw[3])
    c.hline(18, 21, 26, straw[1])

    # Middle horizontal rail (dark silhouette against glow, y=30..31)
    c.hline(6, 24, 30, kuro[3])
    c.hline(6, 24, 31, kuro[1])
    c.vline(21, 26, 29, kuro[2])  # door handle silhouette

    # === Lower Glass Pane with DANGLING OFF-HOOK HANDSET! (x=8..22, y=32..39) ===
    c.rect(8, 32, 22, 39, cream[3])
    c.rect(9, 32, 21, 37, yellow[4])
    c.vline(8, 32, 39, straw[1])
    c.vline(22, 32, 39, straw[1])
    c.hline(8, 22, 39, straw[2])
    # Shadowed phone pedestal column inside (shifted to x=15..17 so left glow is wide open)
    c.rect(15, 32, 17, 38, straw[2])

    # Coiled cord snaking down from phone (10, 26) past shelf & rail into lower pane!
    c.points([(10, 26), (11, 27), (10, 28), (11, 29)], ink[0])
    c.points([(10, 32), (11, 33)], ink[0])
    # Unmistakable dangling off-hook telephone handset silhouette in open yellow glow (x=9..12, y=34..38)
    c.points([(10, 34), (11, 34)], green[0])          # Top cup (mouthpiece/earpiece)
    c.points([(11, 35), (11, 36)], ink[0])            # Curved handset grip
    c.points([(9, 37), (10, 37), (10, 38)], green[0]) # Bottom heavy receiver bell
    c.set(10, 37, ink[0])

    # Night kickplate (x=6..24, y=40..42)
    c.hline(6, 24, 40, kuro[3])
    c.hline(6, 24, 41, kuro[1])
    c.hline(6, 24, 42, ink[0])

    return c.save("jp-j02-phonebox-ntt-night")


# ==============================================================================
# 3. jp-j02-phonebox-broken (32x48, Form-Class A)
# ==============================================================================
def gen_phonebox_broken() -> Path:
    c = Canvas(32, 48)
    midori = R["midori"]
    cha = R["cha"]
    brick = R["brick"]
    moss = R["moss"]
    foliage = R["foliage"]
    lawn = R["lawn"]
    steel = R["steel"]
    glass = R["glass"]
    cream = R["cream"]
    straw = R["straw"]
    concrete = R["concrete"]
    flagstone = R["flagstone"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]
    cwhite = R["coolwhite"]

    # Grounded shadow + overgrown weeds base
    c.rect(6, 43, 29, 46, asphalt[0])
    c.hline(8, 27, 47, asphalt[0])

    # Cracked, mossy concrete foundation (x=4..26, y=42..45)
    c.hline(4, 26, 42, flagstone[4])
    c.rect(4, 43, 26, 44, flagstone[2])
    c.hline(4, 26, 45, flagstone[0])
    # Crack in concrete step
    c.points([(13, 42), (14, 43), (14, 44)], kuro[0])
    # Moss patches on base
    c.points([(5, 42), (6, 42), (7, 43), (19, 42), (20, 42), (21, 43)], moss[2])
    c.points([(22, 42), (23, 42), (24, 43)], moss[3])

    # === Weathered Rusted 3/4 Roof Cap (x=5..25, y=1..7) ===
    c.hline(5, 25, 1, midori[0])
    c.rect(5, 2, 25, 6, midori[3])
    c.vline(5, 2, 7, midori[1])
    c.vline(25, 2, 7, cha[1])
    # Heavy rust corrosion patches & grime on roof slab
    c.rect(8, 3, 22, 5, steel[2])
    c.points([(15, 2), (16, 2), (17, 3), (18, 3), (21, 2), (22, 2), (23, 3), (24, 4)], cha[3])
    c.points([(19, 2), (20, 3), (23, 2), (24, 3)], brick[3])
    c.rect(11, 3, 18, 4, flagstone[3])  # Dirty skylight dome
    c.hline(6, 24, 7, midori[4])
    c.points([(16, 7), (17, 7), (21, 7), (22, 7), (23, 7)], cha[3])

    # === Cracked Yellowed 'TEL' Header (x=5..25, y=8..15) ===
    c.rect(5, 8, 25, 15, midori[2])
    c.vline(5, 8, 15, midori[0])
    c.vline(25, 8, 15, cha[1])
    c.rect(7, 8, 23, 14, cream[3])
    c.rect(8, 9, 17, 13, cream[4])
    c.rect(18, 8, 23, 14, straw[2])  # Water-stained right side
    draw_tel_text(c, 9, midori[1], broken=True)
    # Jagged vertical crack & rust drip down header
    c.points([(17, 8), (17, 9), (18, 10), (18, 11), (17, 12), (17, 13), (17, 14)], cha[1])
    c.points([(21, 13), (21, 14), (21, 15), (22, 15)], brick[2])
    c.hline(6, 20, 15, midori[2])

    # === Rusted Oxidized Frame (x=5..25, y=16..42) ===
    c.vline(5, 16, 42, kuro[1])
    c.vline(6, 16, 41, steel[3])
    c.vline(7, 16, 41, steel[2])
    c.vline(23, 16, 41, cha[2])
    c.vline(24, 16, 41, cha[3])
    c.vline(25, 16, 42, cha[0])
    # Rust spots along left post & middle rail
    c.points([(6, 21), (6, 22), (6, 34), (6, 35), (7, 35)], cha[3])

    # === Upper Glass: Dark Hollow Void + Spiderweb Cracks + Missing Shard Hole ===
    c.rect(8, 16, 22, 29, glass[1])
    c.hline(8, 22, 16, glass[0])
    # Dusty faded-green dead payphone inside (x=10..15, y=20..27)
    c.hline(10, 15, 20, midori[3])
    c.rect(10, 21, 15, 26, midori[1])
    c.hline(12, 14, 22, steel[2])
    # Dead green receiver fallen sideways on rusty shelf!
    c.hline(8, 22, 27, steel[3])
    c.hline(8, 22, 28, cha[2])
    c.hline(8, 22, 29, kuro[1])
    c.points([(10, 26), (11, 27), (12, 28), (13, 28), (14, 28)], midori[4])  # fallen dead handset
    c.points([(9, 25), (9, 26), (10, 27)], kuro[0])  # slack cord
    # Tattered sagging yellow directory
    c.points([(17, 26), (18, 26), (19, 26), (18, 27), (19, 27), (20, 27)], straw[3])

    # Jagged shattered dark hole at (17..19, 20..22) + bright spiderweb crack lines!
    c.rect(17, 20, 19, 22, kuro[0])
    c.set(18, 19, kuro[0])
    spider_bright = [
        (16, 20), (16, 21), (17, 19), (19, 19), (20, 21), (18, 23),
        (15, 19), (14, 18), (13, 17),
        (20, 19), (21, 18), (22, 17),
        (20, 22), (21, 23), (22, 24),
        (16, 22), (15, 23), (14, 25),
    ]
    spider_mid = [
        (15, 21), (18, 18), (21, 20), (19, 24), (20, 25), (13, 21), (12, 21),
    ]
    c.points(spider_bright, glass[6])
    c.points(spider_mid, glass[4])

    # Rusted middle rail (y=30..31)
    c.hline(6, 24, 30, steel[3])
    c.hline(6, 24, 31, cha[2])
    c.points([(11, 30), (12, 30), (18, 30), (19, 30)], cha[3])

    # Lower pane: mostly shattered out! Dark interior void + jagged corner glass teeth
    c.rect(8, 32, 22, 39, kuro[0])
    c.rect(12, 32, 14, 38, kuro[1])  # dim inner post
    # Remaining jagged glass shards clinging to top-left & bottom-left frame
    c.points([(8, 32), (9, 32), (10, 32), (11, 32), (8, 33), (9, 33), (10, 33), (8, 34), (9, 34), (8, 35)], glass[2])
    c.points([(11, 33), (10, 34), (9, 35), (8, 36)], glass[5])  # sharp broken edge
    c.points([(8, 38), (8, 39), (9, 39), (10, 39), (9, 38)], glass[2])
    c.points([(9, 37), (10, 38), (11, 39)], glass[5])

    # Corroded bottom kickplate (y=40..42)
    c.hline(6, 24, 40, steel[2])
    c.hline(6, 24, 41, cha[2])
    c.points([(9, 40), (10, 40), (15, 40), (16, 41), (17, 41)], brick[2])
    c.hline(6, 24, 42, kuro[1])

    # === Creeping Green Ivy Vines Climbing Frame & Roof! ===
    # Vine climbing up right post (x=20..26, y=24..44) & wrapping middle bar
    ivy_dark = [
        (24, 43), (25, 42), (24, 41), (23, 40), (24, 39), (25, 38), (24, 37),
        (23, 36), (24, 35), (25, 34), (24, 33), (23, 32), (22, 31), (21, 31),
        (20, 30), (19, 31), (17, 30), (24, 30), (25, 29), (24, 28), (23, 27),
        (24, 26), (24, 25),
        # Top-left roof ivy cluster
        (5, 8), (5, 7), (6, 6), (5, 5), (6, 4), (7, 3), (8, 3), (9, 4),
    ]
    ivy_mid = [
        (23, 43), (26, 43), (23, 41), (25, 40), (22, 38), (24, 38), (25, 36),
        (22, 35), (23, 34), (25, 32), (23, 31), (20, 31), (18, 30), (16, 31),
        (23, 29), (25, 27), (23, 25), (24, 24),
        # Top-left roof ivy cluster
        (4, 7), (5, 6), (6, 5), (7, 4), (8, 4), (9, 3), (10, 3), (6, 7), (7, 6),
    ]
    ivy_light = [
        (24, 42), (23, 39), (24, 36), (23, 33), (21, 30), (18, 31), (24, 27),
        (23, 24),
        # Top-left highlights
        (5, 4), (6, 3), (7, 5), (8, 2), (9, 2),
        # Small weed tuft left base
        (4, 43), (5, 44),
    ]
    c.points([(3, 44), (4, 44), (26, 44), (27, 44)], foliage[1])
    c.points(ivy_dark, foliage[1])
    c.points(ivy_mid, lawn[2])
    c.points(ivy_light, lawn[4])

    return c.save("jp-j02-phonebox-broken")


# ==============================================================================
# 4. jp-j02-phone-red-showa (16x32, Form-Class A)
# ==============================================================================
def gen_phone_red_showa() -> Path:
    c = Canvas(16, 32)
    red = R["red"]
    cream = R["cream"]
    white = R["white"]
    steel = R["steel"]
    wood = R["wood"]
    yellow = R["yellow"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    orange = R["orange"]

    # Grounded shadow
    c.rect(4, 28, 14, 30, asphalt[0])
    c.set(14, 28, TRANSPARENT)

    # Petite Showa Tin Rain Hood (x=2..13, y=1..6, Form-Class A 5px 3/4 canopy)
    c.hline(3, 12, 1, steel[1])
    c.rect(2, 2, 13, 4, steel[4])
    c.vline(2, 2, 5, steel[1])
    c.vline(13, 2, 5, steel[1])
    c.hline(3, 10, 2, steel[6])
    c.hline(3, 12, 3, steel[5])
    # Tin seam ribs on 3/4 sloped roof
    c.vline(5, 2, 4, steel[3])
    c.vline(8, 2, 4, steel[3])
    c.vline(11, 2, 4, steel[3])
    # Classic Showa red-and-white striped awning front valence (y=5)
    for x in range(3, 13):
        c.set(x, 5, red[3] if ((x - 3) // 2) % 2 == 0 else white[5])
    # Warm cream/cedar mounting backboard under canopy so black Bakelite handset silhouettes crisply!
    c.hline(3, 12, 6, cream[2])
    c.rect(3, 7, 12, 17, cream[3])
    c.vline(3, 6, 17, wood[2])
    c.vline(12, 6, 17, wood[1])

    # === Glossy Crimson Showa Rotary Public Payphone ('Aka-denwa') (x=4..11, y=8..17) ===
    # Heavy black Bakelite handset resting across top cradle (x=3..12, y=8..10)
    c.hline(4, 11, 8, kuro[2])
    c.hline(5, 9, 8, kuro[4])
    c.hline(3, 12, 9, kuro[0])
    c.points([(3, 10), (4, 10), (11, 10), (12, 10)], kuro[0])  # overhanging ear/mouth bells!
    c.points([(6, 9), (9, 9)], steel[6])                        # chrome cradle prongs

    # 3/4 rounded crimson top shoulder (x=4..11, y=10..11)
    c.hline(5, 10, 10, red[4])
    c.rect(4, 11, 11, 12, red[3])
    c.hline(5, 8, 11, red[5])        # glossy crimson top highlight
    c.set(10, 11, steel[6])          # top coin slot!
    c.vline(11, 11, 17, red[0])      # dark crimson right contour

    # Crimson front housing (x=4..11, y=12..17)
    c.rect(4, 12, 10, 17, red[3])
    c.vline(4, 11, 17, red[1])
    c.vline(5, 11, 16, red[4])       # glossy left bevel
    c.vline(10, 12, 17, red[2])      # right side shading
    c.hline(4, 11, 17, red[1])

    # Iconic Round White Rotary Dial (x=6..8, y=13..15 crisp 3x3 ring + finger stop, no slash!)
    c.rect(6, 13, 8, 15, white[6])
    c.points([(6, 13), (8, 13), (6, 15)], cream[4])  # rounded dial rim & finger holes
    c.set(7, 14, red[2])                             # single center dial hub dot
    c.set(9, 15, steel[5])                           # metal finger-stop prong

    # === Small Cream Showa Shopfront Stand (x=3..12, y=18..29, Form-Class A) ===
    # 3/4 tabletop ledge (y=18..20)
    c.hline(3, 12, 18, cream[6])
    c.hline(3, 12, 19, cream[5])
    c.set(3, 18, cream[2])
    c.set(12, 18, cream[2])
    c.hline(3, 12, 20, cream[3])

    # Stand cabinet body (x=3..12, y=21..28)
    c.rect(3, 21, 12, 28, cream[4])
    c.vline(3, 19, 28, cream[1])
    c.vline(4, 21, 27, cream[5])
    c.vline(11, 21, 28, cream[2])
    c.vline(12, 19, 28, wood[1])
    c.hline(3, 12, 28, wood[1])

    # Red vertical '公衆電話' sticker plaque on left (x=5, y=22..26)
    c.vline(5, 22, 26, red[3])
    c.points([(5, 23), (5, 25)], white[6])

    # Recessed directory shelf cubby on right (x=7..10, y=22..26)
    c.rect(7, 22, 10, 26, wood[1])
    c.hline(7, 9, 24, yellow[4])     # stacked yellow phonebook
    c.hline(7, 9, 25, white[5])      # page edge
    c.hline(7, 10, 26, orange[3])

    # Stand feet (y=29)
    c.points([(3, 29), (4, 29), (11, 29), (12, 29)], wood[0])

    return c.save("jp-j02-phone-red-showa")


# ==============================================================================
# 5. jp-j02-phone-rural-open (16x32, Form-Class A)
# ==============================================================================
def gen_phone_rural_open() -> Path:
    c = Canvas(16, 32)
    green = R["green"]
    glass = R["glass"]
    cwhite = R["coolwhite"]
    steel = R["steel"]
    concrete = R["concrete"]
    yellow = R["yellow"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(5, 28, 14, 30, asphalt[0])
    c.set(14, 28, TRANSPARENT)

    # === Petite Translucent Acrylic Dome Hood (x=2..13, y=1..18, Form-Class A) ===
    # 6px deep 3/4 rounded acrylic dome top (y=1..6)
    c.hline(4, 11, 1, glass[2])
    c.hline(3, 12, 2, glass[4])
    c.rect(2, 3, 13, 5, glass[4])
    c.points([(2, 2), (13, 2)], TRANSPARENT)
    c.vline(2, 3, 6, glass[2])
    c.vline(13, 3, 6, glass[1])
    # Translucent specular sheen across dome top
    c.points([(4, 2), (5, 2), (6, 2), (7, 2), (4, 3), (5, 3), (6, 3), (3, 4), (4, 4)], glass[6])
    c.points([(5, 2), (6, 2), (5, 3)], cwhite[5])
    c.points([(10, 3), (11, 3), (11, 4), (12, 4), (12, 5)], glass[3])
    # Front acrylic visor rim (y=6) + recessed shadow (y=7)
    c.hline(3, 12, 6, glass[6])
    c.hline(9, 12, 6, glass[5])
    c.hline(4, 11, 7, glass[1])

    # Side translucent acrylic cheek wings (x=2..3 and x=12..13, y=7..18)
    c.rect(2, 7, 3, 18, glass[4])
    c.vline(2, 7, 18, glass[2])
    c.vline(3, 8, 17, glass[6])  # bright inner acrylic edge
    c.rect(12, 7, 13, 18, glass[3])
    c.vline(12, 8, 17, glass[5])
    c.vline(13, 7, 18, glass[1])

    # === Compact Green NTT Card Payphone inside (x=4..11, y=8..18) ===
    # 3/4 sloped green top (y=8..10)
    c.hline(4, 11, 8, green[4])
    c.hline(4, 11, 9, green[5])
    c.hline(4, 11, 10, green[3])
    c.set(11, 9, green[3])
    # Green front body (y=11..17)
    c.rect(4, 11, 11, 17, green[3])
    c.vline(10, 10, 17, green[2])
    c.vline(11, 10, 17, green[1])
    # Dark green handset on left cradle (x=4..5, y=10..16)
    c.points([(4, 10), (5, 10), (4, 16), (5, 16)], green[0])
    c.vline(4, 11, 15, kuro[2])
    c.vline(5, 11, 15, green[1])
    # LCD display, silver keypad, glowing card slot, coin return
    c.hline(7, 9, 11, kuro[1])
    c.rect(7, 12, 9, 14, steel[6])
    c.points([(8, 12), (7, 13), (9, 13), (8, 14)], steel[4])
    c.hline(7, 8, 15, yellow[4])  # telecard slot
    c.set(9, 16, kuro[1])         # coin return

    # === Stainless Steel Mini Shelf (x=3..12, y=18..20) ===
    c.hline(3, 12, 18, cwhite[5])
    c.hline(3, 12, 19, steel[5])
    c.hline(3, 12, 20, steel[2])
    c.set(2, 19, steel[2])
    c.set(13, 19, steel[1])

    # === Central Brushed-Aluminum Pedestal Post & Concrete Pad (y=21..29) ===
    c.hline(6, 9, 21, steel[1])
    for y in range(22, 27):
        c.set(6, y, steel[2])
        c.set(7, y, steel[6])
        c.set(8, y, steel[4])
        c.set(9, y, steel[1])
    # 3/4 Concrete anchor pad (x=4..11, y=27..29)
    c.hline(4, 11, 27, concrete[5])
    c.set(4, 27, concrete[2])
    c.set(11, 27, concrete[2])
    c.hline(4, 11, 28, concrete[3])
    c.set(5, 28, concrete[4])
    c.set(11, 28, concrete[1])
    c.hline(4, 11, 29, concrete[1])

    return c.save("jp-j02-phone-rural-open")


# ==============================================================================
# 6. jp-j02-postbox-round-new (16x32, Form-Class C — Cylindrical Marugata Post)
# ==============================================================================
def gen_postbox_round_new() -> Path:
    c = Canvas(16, 32)
    red = R["red"]
    orange = R["orange"]
    white = R["white"]
    stone = R["stone"]
    ink = R["ink"]
    steel = R["steel"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(5, 28, 14, 30, asphalt[0])
    c.set(14, 28, TRANSPARENT)

    # === 3/4 Domed Ellipse Cap (x=3..11, y=2..8, 7px tall rounded dome + curved visor) ===
    # Top finial & upper dome arc
    c.hline(6, 8, 2, red[1])
    c.set(7, 2, red[3])
    c.hline(5, 9, 3, red[3])
    c.hline(6, 7, 3, red[5])
    c.set(4, 3, red[1])
    c.set(10, 3, red[1])
    # Full 9px-wide ellipse dome (y=4..6)
    for y in range(4, 7):
        c.set(3, y, red[1])
        c.set(4, y, red[4])
        c.set(5, y, red[5] if y <= 5 else red[4])
        c.set(6, y, orange[5] if y == 4 else red[4])  # glossy cast-iron specular
        c.set(7, y, red[3])
        c.set(8, y, red[3])
        c.set(9, y, red[2])
        c.set(10, y, red[1])
        c.set(11, y, red[0])
    # Elliptically curved protruding visor brim (x=2..12, y=7..8)
    c.hline(2, 12, 7, red[2])
    c.hline(3, 8, 7, red[4])
    c.set(2, 7, red[1])
    c.set(12, 7, red[0])
    c.hline(3, 11, 8, red[3])  # Front curve dips to y=8
    c.hline(4, 7, 8, red[4])
    c.set(3, 8, red[1])
    c.set(11, 8, red[0])

    # === Upper Neck & Recessed Mail Slot (x=3..11, y=9..12) ===
    for y in range(9, 12):
        c.set(3, y, red[1])
        c.set(4, y, red[3])
        c.set(5, y, red[4])
        c.set(6, y, red[3])
        c.set(7, y, red[3])
        c.set(8, y, red[2])
        c.set(9, y, red[2])
        c.set(10, y, red[1])
        c.set(11, y, red[0])
    # Mail slot opening under visor (x=5..9, y=9..10)
    c.hline(5, 9, 9, white[5])   # crisp slot upper frame plate
    c.set(9, 9, steel[4])
    c.hline(5, 9, 10, ink[0])    # deep dark mail slot

    # Elliptically curved cast-iron waist collar ring (x=2..12, y=12..13)
    c.points([(2, 12), (12, 12)], red[0])
    c.hline(3, 11, 12, red[3])
    c.hline(4, 7, 12, red[5])
    c.set(10, 12, red[1])
    c.set(11, 12, red[0])
    c.hline(4, 10, 13, red[1])  # under-collar crease curving down in front

    # === Main Cylindrical Crimson Belly (x=3..11, y=13..23) ===
    for y in range(13, 24):
        c.set(3, y, red[1])
        c.set(4, y, red[3])
        c.set(5, y, red[4])  # vertical specular cylinder highlight
        c.set(6, y, red[3])
        c.set(7, y, red[3])
        c.set(8, y, red[3] if y < 21 else red[2])
        c.set(9, y, red[2])
        c.set(10, y, red[1])
        c.set(11, y, red[0])
    c.vline(5, 14, 19, red[5])  # bright enamel sheen

    # Crisp centered white '〒' mark (cx=7, y=15..20)
    draw_postal_mark_5x6(c, 7, 15, white[6], white[4], chipped=False)

    # Flared cast-iron base skirt (x=2..12, y=24..25)
    c.hline(3, 11, 24, red[2])
    c.hline(4, 7, 24, red[4])
    c.set(11, 24, red[0])
    c.hline(2, 12, 25, red[1])
    c.hline(4, 8, 25, red[3])
    c.set(12, 25, red[0])

    # Circular grey granite stone pedestal (x=2..12, y=26..29)
    c.hline(2, 12, 26, stone[5])
    c.set(2, 26, stone[2])
    c.set(12, 26, stone[2])
    c.rect(2, 27, 12, 28, stone[3])
    c.hline(3, 8, 27, stone[4])
    c.vline(11, 27, 28, stone[2])
    c.vline(12, 27, 29, stone[1])
    c.hline(3, 11, 29, stone[1])

    return c.save("jp-j02-postbox-round-new")


# ==============================================================================
# 7. jp-j02-postbox-round-rust (16x32, Form-Class C)
# ==============================================================================
def gen_postbox_round_rust() -> Path:
    c = Canvas(16, 32)
    brick = R["brick"]
    cha = R["cha"]
    rooftile = R["rooftile"]
    cream = R["cream"]
    moss = R["moss"]
    foliage = R["foliage"]
    lawn = R["lawn"]
    flagstone = R["flagstone"]
    wood = R["wood"]
    ink = R["ink"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(5, 28, 14, 30, asphalt[0])
    c.set(14, 28, TRANSPARENT)

    # === Sun-Faded Rusted 3/4 Domed Ellipse Cap (x=3..11, y=2..8) ===
    c.hline(6, 8, 2, cha[1])
    c.hline(4, 10, 3, brick[3])
    c.hline(5, 7, 3, brick[5])
    for y in range(4, 7):
        c.set(3, y, cha[1])
        c.set(4, y, brick[4])
        c.set(5, y, brick[5] if y == 4 else cha[4])
        c.set(6, y, brick[4])
        c.set(7, y, brick[3])
        c.set(8, y, cha[3])
        c.set(9, y, cha[2])
        c.set(10, y, cha[1])
        c.set(11, y, cha[0])
    # Rust blotches on dome
    c.points([(7, 4), (8, 5), (6, 6)], cha[2])
    c.points([(8, 4), (9, 5)], rooftile[3])
    # Rusted visor brim (y=7..8)
    c.hline(2, 12, 7, cha[2])
    c.hline(3, 7, 7, brick[4])
    c.set(12, 7, cha[0])
    c.hline(3, 11, 8, cha[3])
    c.hline(4, 6, 8, brick[4])
    c.set(11, 8, cha[0])

    # === Rusted Neck & Mail Slot (y=9..12) ===
    for y in range(9, 12):
        c.set(3, y, cha[1])
        c.set(4, y, brick[3])
        c.set(5, y, brick[4])
        c.set(6, y, cha[3])
        c.set(7, y, brick[3])
        c.set(8, y, cha[2])
        c.set(9, y, cha[2])
        c.set(10, y, cha[1])
        c.set(11, y, cha[0])
    c.hline(5, 9, 9, cream[2])   # tarnished slot plate
    c.hline(5, 9, 10, ink[0])    # dark slot
    # Dark rust drips below slot
    c.points([(6, 11), (8, 11)], wood[1])

    # Rusted waist collar (y=12..13)
    c.points([(2, 12), (12, 12)], cha[0])
    c.hline(3, 11, 12, cha[3])
    c.hline(4, 6, 12, brick[4])
    c.hline(4, 10, 13, cha[1])

    # === Weathered Rusty Cylindrical Body (x=3..11, y=13..23) ===
    for y in range(13, 24):
        c.set(3, y, cha[1])
        c.set(4, y, brick[3])
        c.set(5, y, brick[4] if (y % 3 != 0) else cha[4])
        c.set(6, y, brick[3])
        c.set(7, y, brick[3] if (y % 2 == 0) else cha[3])
        c.set(8, y, cha[3])
        c.set(9, y, cha[2])
        c.set(10, y, cha[1])
        c.set(11, y, cha[0])
    # Deep oxidized rust patches
    c.points([(4, 18), (5, 19), (6, 21), (7, 22), (8, 14), (6, 14)], wood[2])
    c.points([(5, 22), (6, 23)], cha[1])

    # Faded, chipped '〒' mark (cx=7, y=15..20)
    draw_postal_mark_5x6(c, 7, 15, cream[4], cream[2], chipped=True)

    # Rusted base skirt (y=24..25)
    c.hline(3, 11, 24, cha[2])
    c.hline(4, 6, 24, cha[3])
    c.hline(2, 12, 25, cha[1])

    # === Mossy Weathered Pedestal (x=2..12, y=26..29) ===
    c.hline(2, 12, 26, flagstone[3])
    c.rect(2, 27, 12, 28, flagstone[2])
    c.hline(3, 11, 29, flagstone[0])
    # Heavy moss & grass tufts on pedestal
    c.points([(2, 26), (3, 26), (4, 26), (3, 27), (8, 26), (9, 26), (10, 27)], moss[3])
    c.points([(4, 27), (5, 27), (9, 27), (11, 26), (11, 27)], moss[2])
    c.points([(1, 28), (2, 28), (2, 29), (12, 28), (13, 29)], foliage[1])
    c.points([(1, 27), (2, 27), (12, 27), (13, 28)], lawn[3])

    # === Creeping Wild Green Ivy Wrapping Cylinder! ===
    ivy_dark = [
        (10, 26), (10, 25), (9, 24), (9, 23), (10, 22), (11, 21),
        (10, 20), (9, 19), (10, 18), (11, 17), (11, 15), (10, 13), (11, 11),
    ]
    ivy_mid = [
        (9, 25), (8, 24), (10, 23), (11, 22), (9, 21), (8, 20),
        (10, 19), (11, 18), (10, 16), (11, 14), (10, 12), (11, 10), (10, 9),
    ]
    ivy_bright = [
        (9, 22), (8, 21), (10, 17), (10, 15), (9, 12), (10, 10),
    ]
    c.points(ivy_dark, foliage[1])
    c.points(ivy_mid, lawn[2])
    c.points(ivy_bright, lawn[4])

    return c.save("jp-j02-postbox-round-rust")


# ==============================================================================
# 8. jp-j02-postbox-round-snow (16x32, Form-Class C)
# ==============================================================================
def gen_postbox_round_snow() -> Path:
    c = Canvas(16, 32)
    red = R["red"]
    white = R["white"]
    cwhite = R["coolwhite"]
    glass = R["glass"]
    tile = R["tile"]
    ink = R["ink"]

    # Cool winter grounded snow shadow
    c.rect(4, 28, 14, 30, tile[0])
    c.set(14, 28, TRANSPARENT)

    # === Crimson Cylindrical Body First (x=3..11, y=8..25) ===
    for y in range(8, 25):
        c.set(3, y, red[1])
        c.set(4, y, red[3])
        c.set(5, y, red[4])
        c.set(6, y, red[3])
        c.set(7, y, red[3])
        c.set(8, y, red[3] if y < 21 else red[2])
        c.set(9, y, red[2])
        c.set(10, y, red[1])
        c.set(11, y, red[0])
    c.vline(5, 14, 20, red[5])

    # Recessed dark mail slot peeking right below snow cap (x=5..9, y=10)
    c.hline(5, 9, 10, ink[0])

    # Waist collar with thin dusting of white snow on top! (y=12..13)
    c.points([(2, 12), (12, 12)], red[0])
    c.hline(3, 11, 12, red[3])
    c.hline(4, 8, 12, cwhite[5])  # charming snow ridge on waist ring!
    c.set(9, 12, cwhite[3])
    c.hline(4, 10, 13, red[1])

    # Crisp white '〒' mark (cx=7, y=15..20)
    draw_postal_mark_5x6(c, 7, 15, white[6], white[4], chipped=False)

    # Flared skirt (y=24..25)
    c.hline(2, 12, 25, red[1])
    c.hline(4, 8, 25, red[3])

    # === Thick Puffy 3/4 White Snow Cap on Top! (x=2..12, y=1..9) ===
    c.hline(5, 9, 1, cwhite[2])
    c.hline(6, 8, 1, cwhite[4])
    c.hline(4, 10, 2, white[6])
    c.set(4, 2, cwhite[3])
    c.set(10, 2, cwhite[2])
    c.hline(3, 11, 3, white[6])
    c.set(3, 3, cwhite[3])
    c.set(11, 3, cwhite[2])
    c.rect(2, 4, 12, 7, white[6])
    # Sculpt puffy rounded 3D snow pillow shading
    c.vline(2, 4, 7, cwhite[2])
    c.vline(12, 4, 7, cwhite[1])
    c.points([(10, 3), (10, 4), (11, 4), (11, 5)], cwhite[4])
    c.points([(3, 6), (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6)], cwhite[5])
    c.points([(10, 6), (11, 6)], cwhite[3])
    # Scalloped overhanging snow brim (y=7..9)
    c.hline(2, 11, 7, cwhite[4])
    c.hline(4, 8, 7, cwhite[5])
    c.set(2, 7, cwhite[2])
    c.set(11, 7, cwhite[2])
    c.hline(3, 11, 8, cwhite[2])
    c.hline(4, 8, 8, cwhite[3])
    # Organic snow lumps drooping down at y=9 + tiny glistening icicle!
    c.points([(3, 9), (4, 9), (8, 9), (9, 9)], cwhite[2])
    c.set(4, 8, cwhite[4])
    c.points([(11, 9), (11, 10)], glass[6])  # tiny winter icicle!

    # === Snow-Banked Pedestal Base (x=1..13, y=25..29) ===
    c.points([(2, 26), (3, 26), (4, 26), (5, 26), (6, 26), (7, 26), (8, 26), (9, 26), (10, 26)], white[6])
    c.points([(11, 26), (12, 26)], cwhite[4])
    c.rect(1, 27, 13, 28, cwhite[4])
    c.hline(2, 9, 27, white[6])
    c.vline(1, 27, 28, cwhite[1])
    c.vline(13, 27, 28, cwhite[1])
    c.hline(9, 12, 28, cwhite[2])
    c.hline(2, 12, 29, cwhite[1])

    return c.save("jp-j02-postbox-round-snow")


# ==============================================================================
# 9. jp-j02-postbox-box-retro (16x32, Form-Class A)
# ==============================================================================
def gen_postbox_box_retro() -> Path:
    c = Canvas(16, 32)
    red = R["red"]
    white = R["white"]
    cwhite = R["coolwhite"]
    steel = R["steel"]
    concrete = R["concrete"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(5, 28, 14, 30, asphalt[0])
    c.set(14, 28, TRANSPARENT)

    # === Form-Class A 1970s Rectangular Single-Slot Crimson Box (x=3..11, y=3..20) ===
    # 5px deep parallel rectangular 3/4 top face (y=3..7, strict vertical sides x=3..11)
    c.hline(3, 11, 3, red[1])
    c.rect(3, 4, 11, 6, red[3])
    c.vline(3, 3, 20, red[1])
    c.vline(11, 3, 20, red[0])
    c.hline(4, 9, 4, red[4])
    c.points([(4, 4), (5, 4), (4, 5)], red[5])
    c.vline(10, 4, 6, red[2])
    # Crisp front roof lip highlight (y=7) + 1px under-lip shadow (y=8)
    c.hline(4, 10, 7, red[5])
    c.set(10, 7, red[4])
    c.hline(4, 10, 8, red[1])

    # Rectangular front body (x=4..10, y=9..20)
    c.rect(4, 9, 10, 19, red[3])
    c.vline(4, 9, 19, red[4])   # lit left corner bevel
    c.vline(10, 9, 19, red[1])  # shaded right edge
    c.hline(3, 11, 20, red[0])

    # Single wide brushed-silver mail slot (x=5..9, y=9..10)
    c.hline(5, 9, 9, steel[6])
    c.set(9, 9, steel[4])
    c.hline(5, 9, 10, kuro[0])

    # Crisp white '〒' emblem dead-centered at cx=7 on x=4..10 front face!
    draw_postal_mark_3x5(c, 7, 12, white[6])
    c.set(9, 15, red[2])  # subtle side door latch recess

    # White rectangular collection schedule plate below (x=5..9, y=18..19)
    c.rect(5, 18, 9, 19, white[5])
    c.points([(6, 18), (8, 18), (6, 19)], cwhite[2])  # schedule timetable micro-print

    # === Grey Painted Steel Post & Concrete Block (y=21..29) ===
    for y in range(21, 27):
        c.set(6, y, steel[2])
        c.set(7, y, steel[5])
        c.set(8, y, steel[1])

    # 3/4 Square concrete mounting block (x=4..10, y=27..29)
    c.hline(4, 10, 27, concrete[5])
    c.set(4, 27, concrete[2])
    c.set(10, 27, concrete[2])
    c.hline(4, 10, 28, concrete[3])
    c.set(5, 28, concrete[4])
    c.set(10, 28, concrete[1])
    c.hline(4, 10, 29, concrete[1])

    return c.save("jp-j02-postbox-box-retro")


# ==============================================================================
# 10. jp-j02-postbox-twin-jp (16x32, Form-Class A)
# ==============================================================================
def gen_postbox_twin_jp() -> Path:
    c = Canvas(16, 32)
    red = R["red"]
    orange = R["orange"]
    white = R["white"]
    cwhite = R["coolwhite"]
    blue = R["blue"]
    steel = R["steel"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(4, 28, 14, 30, asphalt[0])
    c.set(14, 28, TRANSPARENT)

    # === Form-Class A Modern Wide Twin-Slot Bright-Red Mailbox (x=2..13, y=2..22) ===
    # 6px deep parallel rectangular 3/4 top face (y=2..7, strict vertical sides x=2..13)
    c.hline(2, 13, 2, red[1])
    c.rect(2, 3, 13, 6, red[3])
    c.vline(2, 2, 22, red[1])
    c.vline(13, 2, 22, red[0])
    c.rect(3, 3, 9, 5, red[4])
    c.points([(3, 3), (4, 3), (5, 3), (3, 4)], red[5])
    c.vline(12, 3, 6, red[2])
    # Subtle top center seam between twin compartments
    c.vline(7, 3, 6, red[2])
    # Bright modern front bevel highlight (y=7) + under-lip crease (y=8)
    c.hline(3, 12, 7, red[5])
    c.hline(4, 8, 7, orange[5])
    c.set(12, 7, red[4])
    c.hline(3, 12, 8, red[1])

    # Wide twin-compartment crimson front body (x=3..12, y=9..21)
    c.rect(3, 9, 12, 21, red[3])
    c.vline(3, 9, 21, red[4])
    c.vline(12, 9, 21, red[1])
    c.hline(2, 13, 22, red[0])

    # === TWIN Side-by-Side Mail Slots (y=9..11) ===
    # Left slot (Standard mail: white header bar + silver flap + dark slot, x=3..6)
    c.hline(3, 6, 9, white[6])
    c.hline(3, 6, 10, steel[5])
    c.hline(3, 6, 11, kuro[0])
    # Center red mullion at x=7..8
    c.vline(7, 9, 11, red[4])
    c.vline(8, 9, 11, red[2])
    # Right slot (Express/Other mail: iconic BLUE header bar + silver flap + dark slot, x=9..11)
    c.hline(9, 11, 9, blue[4])
    c.set(9, 9, blue[5])
    c.hline(9, 11, 10, steel[5])
    c.hline(9, 11, 11, kuro[0])

    # Subtle twin door vertical seam (x=7, y=13..21)
    c.vline(7, 13, 21, red[2])

    # Left compartment: Crisp white '〒' badge (cx=5, y=14..18)
    draw_postal_mark_3x5(c, 5, 14, white[6])

    # Right compartment: White collection timetable & QR/info card (x=9..11, y=14..19)
    c.rect(9, 14, 11, 19, white[6])
    c.hline(9, 11, 14, blue[4])  # blue header band on schedule card
    c.points([(9, 16), (11, 16), (9, 18), (10, 18)], cwhite[2])

    # === Thick Modern Charcoal/Steel Pedestal Column (x=5..10, y=23..29) ===
    for y in range(23, 28):
        c.set(5, y, kuro[1])
        c.set(6, y, steel[4])
        c.set(7, y, steel[3])
        c.set(8, y, kuro[3])
        c.set(9, y, kuro[2])
        c.set(10, y, kuro[0])
    # Wide anchor base flange (x=3..12, y=28..29)
    c.hline(3, 12, 28, steel[4])
    c.set(3, 28, kuro[2])
    c.set(12, 28, kuro[1])
    c.hline(3, 12, 29, kuro[1])

    return c.save("jp-j02-postbox-twin-jp")


# ==============================================================================
# Build Labeled 4x Nearest-Neighbor QA Contact Sheet (preview_4x.png)
# ==============================================================================
SPRITE_META = [
    ("jp-j02-phonebox-ntt-day", "2x3 (32x48) Class A", "NTT Mint Booth (Day)"),
    ("jp-j02-phonebox-ntt-night", "2x3 (32x48) Class A", "Eerie Lit Booth (Night)"),
    ("jp-j02-phonebox-broken", "2x3 (32x48) Class A", "Cracked & Ivy Booth"),
    ("jp-j02-phone-red-showa", "1x2 (16x32) Class A", "Showa Red Rotary"),
    ("jp-j02-phone-rural-open", "1x2 (16x32) Class A", "Rural Dome Payphone"),
    ("jp-j02-postbox-round-new", "1x2 (16x32) Class C", "Marugata Post (New)"),
    ("jp-j02-postbox-round-rust", "1x2 (16x32) Class C", "Marugata Post (Rust/Ivy)"),
    ("jp-j02-postbox-round-snow", "1x2 (16x32) Class C", "Marugata Post (Snow)"),
    ("jp-j02-postbox-box-retro", "1x2 (16x32) Class A", "1970s Box Post (1-Slot)"),
    ("jp-j02-postbox-twin-jp", "1x2 (16x32) Class A", "Modern Twin Post (2-Slot)"),
]


def build_preview_4x(paths: list[Path]) -> Path:
    cols = 5
    rows = 2
    cell_w = 216
    cell_h = 280
    header_h = 46
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J02 Batch j02_b04 - Japanese Public Telephones & Postboxes (10/10, 4x Nearest-Neighbor + 1x Inset, fable-city.json)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    path_map = {p.stem: p for p in paths}
    for idx, (sid, dim_label, desc) in enumerate(SPRITE_META):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        # Card background
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5],
            fill=(42, 42, 56, 255),
            outline=(76, 74, 90, 255),
        )

        sp = Image.open(path_map[sid]).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        # Checkerboard stage behind 4x sprite
        stage_w = max(up.width + 24, 144)
        stage_h = 204
        sx0 = cx0 + (cell_w - stage_w) // 2
        sy0 = cy0 + 12
        chk = 8
        for yy in range(sy0, sy0 + stage_h, chk):
            for xx in range(sx0, sx0 + stage_w, chk):
                even = ((xx - sx0) // chk + (yy - sy0) // chk) % 2 == 0
                cc = (62, 62, 78, 255) if even else (52, 52, 66, 255)
                draw.rectangle([xx, yy, min(xx + chk - 1, sx0 + stage_w - 1), min(yy + chk - 1, sy0 + stage_h - 1)], fill=cc)

        # Paste 4x bottom-aligned on stage baseline
        px = sx0 + (stage_w - up.width) // 2
        py = sy0 + stage_h - up.height - 8
        sheet.alpha_composite(up, (px, py))

        # Paste 1x actual-size inset in top-right of stage
        ix = sx0 + stage_w - sp.width - 6
        iy = sy0 + 6
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        draw.text((cx0 + 10, sy0 + stage_h + 6), f"{idx + 1}. {sid}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 10, sy0 + stage_h + 22), f"{dim_label}", fill=(164, 220, 192, 255), font=font)
        draw.text((cx0 + 10, sy0 + stage_h + 38), desc, fill=(196, 202, 214, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_phonebox_ntt_day,
        gen_phonebox_ntt_night,
        gen_phonebox_broken,
        gen_phone_red_showa,
        gen_phone_rural_open,
        gen_postbox_round_new,
        gen_postbox_round_rust,
        gen_postbox_round_snow,
        gen_postbox_box_retro,
        gen_postbox_twin_jp,
    ]
    paths = [fn() for fn in generators]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} pieces in {PIECES_DIR}")
    print(f"Generated 4x QA sheet: {preview}")


if __name__ == "__main__":
    main()
