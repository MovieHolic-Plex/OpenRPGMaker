#!/usr/bin/env python3
"""1-Pass object-gen-v2 generator for J03 Batch j03_b04:
코마이누·이나리 여우 석상·석등롱 바리에이션 10종 (Japanese Shrine & Temple Objects).

Strictly locked to harness/object-gen-v2/palettes/fable-city.json:
  - palette_violations = 0
  - alpha_violations = 0 (binary 0 or 255)
  - pure_black_pixels (#000000) = 0
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def pts(self, coords: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        for x, y in coords:
            self.p(x, y, c)

    def outline_auto(self, dark_map: dict[tuple[int, int, int, int], tuple[int, int, int, int]] | None = None,
                     default_out: tuple[int, int, int, int] | None = None) -> None:
        """Optional helper not used blindly; we hand-sculpt material outlines directly."""
        pass

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Pedestal & Foliage Micro-Helpers
# ---------------------------------------------------------------------------

def draw_granite_pedestal_32(c: Canvas, ramp: list[tuple[int, int, int, int]],
                             y_top: int = 21, mossy: bool = False) -> None:
    """Draw a sculpted 2-step 3/4 top-down granite pedestal in a 32x32 sprite.
    ramp should have at least 7 or 8 steps (e.g. ibushi 0..7 or flagstone padded).
    """
    c_out = ramp[0]
    c_shd2 = ramp[1]
    c_shd = ramp[2]
    c_mid = ramp[3]
    c_lit = ramp[4]
    c_hi = ramp[5]
    c_rim = ramp[6] if len(ramp) > 6 else ramp[5]
    sh_ground = R["kuro"][1]

    # Ground opaque cast shadow (bottom-right offset)
    c.rect(5, y_top + 8, 29, y_top + 9, sh_ground)
    c.hline(6, 28, y_top + 10, sh_ground)

    # Upper slab 3/4 top plane (y_top .. y_top+2, x=6..25)
    c.hline(7, 24, y_top - 1, c_shd2)
    c.rect(6, y_top, 25, y_top + 1, c_hi)
    c.rect(20, y_top, 25, y_top + 1, c_lit)
    c.hline(6, 23, y_top + 2, c_rim)       # bright front lip
    c.hline(23, 25, y_top + 2, c_hi)
    c.vline(5, y_top, y_top + 5, c_out)
    c.vline(26, y_top, y_top + 5, c_out)

    # Upper plinth front riser (y_top+3 .. y_top+5)
    c.hline(6, 25, y_top + 3, c_shd2)      # 1px under-lip eave shadow
    c.rect(6, y_top + 4, 25, y_top + 5, c_mid)
    c.rect(7, y_top + 4, 14, y_top + 5, c_lit)  # left carved panel
    c.rect(17, y_top + 4, 24, y_top + 5, c_shd) # right shaded carved panel
    c.vline(15, y_top + 4, y_top + 5, c_shd2)   # center relief pillar
    c.vline(16, y_top + 4, y_top + 5, c_lit)

    # Lower wider step (y_top+6 .. y_top+9, x=4..27)
    c.hline(4, 27, y_top + 6, c_hi)        # 3/4 step ledge top
    c.hline(5, 20, y_top + 6, c_rim)
    c.p(3, y_top + 6, c_out)
    c.p(28, y_top + 6, c_out)
    c.vline(3, y_top + 7, y_top + 9, c_out)
    c.vline(28, y_top + 7, y_top + 9, c_out)

    c.rect(4, y_top + 7, 27, y_top + 8, c_mid)
    c.rect(5, y_top + 7, 15, y_top + 8, c_lit)
    c.rect(21, y_top + 7, 27, y_top + 8, c_shd)
    # Block mortar joints
    c.vline(11, y_top + 7, y_top + 8, c_shd2)
    c.vline(20, y_top + 7, y_top + 8, c_shd2)
    c.hline(4, 27, y_top + 9, c_out)

    # Subtle corner moss tufts even on clean shrine stone
    m = R["moss"]
    if not mossy:
        c.pts([(4, y_top + 8), (5, y_top + 8)], m[2])
        c.p(4, y_top + 7, m[3])
        c.p(26, y_top + 8, m[1])
    else:
        # Chipped corner & deep forest moss drape
        c.pts([(25, y_top), (26, y_top)], (0, 0, 0, 0))
        c.p(25, y_top + 1, c_out)
        # Hairline stone crack
        c.pts([(18, y_top + 3), (19, y_top + 4), (19, y_top + 5), (18, y_top + 7)], c_out)
        # Lush moss draping over pedestal left & right ledges
        c.pts([(5, y_top), (6, y_top), (7, y_top), (6, y_top + 1), (7, y_top + 1),
               (8, y_top + 2), (7, y_top + 2), (6, y_top + 3), (7, y_top + 3), (6, y_top + 4)], m[3])
        c.pts([(6, y_top), (7, y_top + 1), (8, y_top + 1)], m[4])
        c.pts([(5, y_top + 1), (5, y_top + 2), (6, y_top + 2), (7, y_top + 4)], m[1])
        c.pts([(4, y_top + 6), (5, y_top + 6), (6, y_top + 6), (7, y_top + 6),
               (4, y_top + 7), (5, y_top + 7), (6, y_top + 7), (5, y_top + 8)], m[3])
        c.pts([(5, y_top + 6), (6, y_top + 6)], m[4])
        c.pts([(22, y_top + 6), (23, y_top + 6), (24, y_top + 6), (23, y_top + 7), (24, y_top + 7)], m[2])
        c.p(23, y_top + 6, m[3])


# ---------------------------------------------------------------------------
# 1. jp-j03-komainu-left (32x32, 2x2, Class C) — Open-mouth A-form, facing 3/4 front-right
# ---------------------------------------------------------------------------

def gen_komainu_left() -> None:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    st = R["stone"]
    kr = R["kuro"]

    draw_granite_pedestal_32(c, ib, y_top=21, mossy=False)

    # Statue contact shadow on pedestal top plane
    c.hline(9, 23, 21, ib[2])
    c.hline(10, 22, 22, ib[3])

    # --- Lush Carved Flame Tail (Kaen-bi) on left rear (x=4..10, y=7..19) ---
    # Outer dark granite silhouette
    c.pts([
        (6, 7), (7, 7),
        (5, 8), (8, 8),
        (4, 9), (9, 9),
        (4, 10), (9, 10),
        (5, 11), (10, 11),
        (4, 12), (10, 12),
        (4, 13), (10, 13),
        (5, 14), (10, 14),
        (5, 15), (10, 15),
        (6, 16), (10, 16),
        (6, 17), (7, 18), (8, 19),
    ], ib[1])
    # Sculpted tail curls
    c.rect(5, 9, 8, 15, ib[4])
    c.pts([(6, 8), (7, 8), (5, 9), (6, 9), (5, 10), (5, 12), (6, 12), (6, 13)], ib[6])
    c.pts([(6, 8), (5, 9), (5, 12)], ib[7])
    # Spiral carved grooves inside tail
    c.pts([(7, 10), (8, 11), (7, 11), (8, 13), (7, 14), (8, 15), (7, 16), (8, 17)], ib[2])
    c.pts([(6, 14), (6, 15), (7, 15), (8, 16), (8, 18), (9, 17), (9, 18)], ib[4])
    c.pts([(7, 17), (7, 18), (8, 19)], ib[1])

    # --- Seated Hindquarters & Muscular Torso (x=9..22, y=12..21) ---
    # Rear haunch (x=9..15, y=14..21)
    c.rect(10, 14, 15, 20, ib[4])
    c.vline(9, 15, 20, ib[1])
    c.pts([(10, 14), (11, 14), (10, 15), (11, 15), (10, 16), (11, 17)], ib[6])
    c.pts([(12, 16), (13, 17), (13, 18), (12, 19)], ib[2])  # haunch muscle crease
    # Hind paw tucked at x=11..14, y=20..21
    c.hline(10, 14, 20, ib[5])
    c.hline(10, 14, 21, ib[1])
    c.p(12, 20, ib[2])

    # Broad Puffed Chest (x=14..22, y=12..19)
    c.rect(14, 12, 21, 18, ib[5])
    c.vline(22, 13, 17, ib[1])
    c.pts([(15, 13), (16, 13), (17, 13), (15, 14), (16, 14), (18, 14), (16, 15)], ib[7])  # chest highlight
    # Carved chest curl medallion
    c.pts([(18, 15), (19, 15), (19, 16), (18, 16)], ib[3])
    c.p(18, 15, ib[6])
    c.pts([(20, 14), (21, 15), (21, 16), (20, 17)], ib[3])

    # Sturdy Front Left Leg (viewer-left foreleg, planted on plinth x=15..18, y=16..21)
    c.rect(15, 16, 17, 20, ib[5])
    c.vline(15, 16, 20, ib[6])
    c.vline(14, 17, 20, ib[2])
    c.vline(18, 16, 20, ib[2])
    c.hline(15, 18, 20, ib[6])  # knuckles
    c.p(16, 20, ib[3])
    c.hline(15, 18, 21, ib[1])

    # Front Right Leg & Carved Temari Stone Ball (x=20..25, y=16..21)
    c.rect(20, 15, 22, 18, ib[4])
    c.vline(19, 16, 19, ib[1])
    c.vline(23, 15, 17, ib[1])
    # Carved stone Temari sphere under raised right paw (x=20..25, y=17..21)
    c.rect(21, 18, 24, 20, st[4])
    c.pts([(21, 17), (22, 17), (23, 17)], ib[6])  # paw resting atop ball
    c.pts([(20, 18), (20, 19), (20, 20)], ib[1])
    c.pts([(25, 18), (25, 19), (25, 20)], ib[1])
    c.hline(21, 24, 21, ib[0])
    c.p(21, 18, st[6])  # ball highlight
    c.p(22, 19, st[5])
    c.pts([(23, 19), (24, 20), (23, 20)], st[2])  # ball carved bands

    # --- Sculpted Lion-Dog Head, Curly Mane & Open Mouth A-form (x=10..25, y=2..13) ---
    # Perked stone ears (left ear x=11..13, y=2..4; right ear x=21..23, y=2..4)
    c.pts([(11, 2), (12, 2), (10, 3), (13, 3), (10, 4)], ib[1])
    c.pts([(11, 3), (12, 3), (11, 4)], ib[6])
    c.p(12, 4, ib[3])

    c.pts([(21, 2), (22, 2), (20, 3), (23, 3), (23, 4)], ib[1])
    c.pts([(21, 3), (22, 3), (21, 4)], ib[4])
    c.p(22, 4, ib[2])

    # Top-down skull dome (3/4 top surface of head y=3..5, x=13..21)
    c.hline(13, 20, 2, ib[1])
    c.rect(13, 3, 20, 5, ib[6])
    c.hline(14, 18, 3, ib[7])
    c.hline(14, 19, 4, ib[7])
    c.pts([(19, 3), (20, 4), (20, 5)], ib[4])

    # Thick Curly Stone Mane around left cheek, nape & neck (x=10..16, y=5..13)
    c.vline(10, 5, 11, ib[1])
    c.p(11, 12, ib[1])
    c.p(12, 13, ib[1])
    c.rect(11, 5, 15, 12, ib[4])
    # Individual rounded 2x2 mane curl bosses
    for cx, cy in [(11, 5), (13, 6), (11, 8), (13, 9), (12, 11), (14, 11)]:
        c.p(cx, cy, ib[6])
        c.p(cx + 1, cy, ib[5])
        c.p(cx, cy + 1, ib[5])
        c.p(cx + 1, cy + 1, ib[2])
    c.p(11, 5, ib[7])
    c.p(13, 6, ib[7])

    # Fierce Sculpted Brow & Eyes (x=15..23, y=5..7)
    c.hline(15, 22, 5, ib[6])
    c.pts([(16, 5), (17, 5), (20, 5)], ib[7])  # heavy knitted brow ridges
    c.p(19, 5, ib[3])                           # brow furrow
    c.vline(23, 5, 6, ib[1])
    # Left & Right glaring eyes (facing 3/4 front-right)
    c.p(16, 6, kr[0])
    c.p(17, 6, ib[7])  # fierce stone eyeball glint
    c.p(15, 6, ib[2])
    c.p(21, 6, kr[0])
    c.p(22, 6, ib[6])
    c.p(20, 6, ib[2])
    c.pts([(18, 6), (19, 6)], ib[5])  # nose bridge

    # Broad Snub Lion Nose & Upper Muzzle (x=16..25, y=7..8)
    c.rect(16, 7, 24, 8, ib[5])
    c.pts([(17, 7), (18, 7), (19, 7), (20, 7)], ib[6])
    c.pts([(21, 7), (22, 7)], st[5])  # broad snout tip
    c.p(21, 8, ib[2])                 # nostril
    c.p(23, 8, ib[2])                 # nostril
    c.p(24, 7, ib[1])
    c.p(25, 8, ib[1])
    c.hline(17, 24, 8, ib[6])
    c.p(21, 8, ib[1])
    c.p(23, 8, ib[1])

    # --- Open Mouth ("A-form", x=17..24, y=9..12) ---
    c.rect(17, 9, 24, 11, kr[0])                # dark open mouth cavity
    c.vline(16, 9, 11, ib[3])                   # cheek jowl curl
    c.p(16, 10, ib[6])
    c.vline(25, 9, 11, ib[1])
    # Crisp white/pale-granite upper & lower fangs!
    c.p(18, 9, ib[7])                           # left upper fang
    c.p(23, 9, ib[7])                           # right upper fang
    c.pts([(20, 10), (21, 10)], R["red"][2])    # carved stone tongue hint
    c.p(19, 11, ib[7])                          # lower fang
    c.p(23, 11, ib[6])                          # lower fang
    # Lower jaw & chin beard curls (y=12..13)
    c.hline(17, 23, 12, ib[5])
    c.pts([(18, 12), (19, 12)], ib[6])
    c.p(24, 12, ib[1])
    c.hline(17, 23, 13, ib[1])
    c.pts([(18, 13), (20, 13)], ib[3])          # chin tuft curls

    c.save("jp-j03-komainu-left")


# ---------------------------------------------------------------------------
# 2. jp-j03-komainu-right (32x32, 2x2, Class C) — Closed-mouth Un-form, facing 3/4 front-left
# ---------------------------------------------------------------------------

def gen_komainu_right() -> None:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    st = R["stone"]
    kr = R["kuro"]

    # Pedestal still lit from top-left!
    draw_granite_pedestal_32(c, ib, y_top=21, mossy=False)

    # Statue contact shadow on pedestal top plane
    c.hline(8, 22, 21, ib[2])
    c.hline(9, 21, 22, ib[3])

    # --- Carved Flame Tail (Kaen-bi) on right rear (x=21..27, y=7..19) ---
    # Top-left lighting: left side of tail catches light (ib[5..6]), right side shaded (ib[2..3])
    c.pts([
        (24, 7), (25, 7),
        (23, 8), (26, 8),
        (22, 9), (27, 9),
        (22, 10), (27, 10),
        (21, 11), (26, 11),
        (21, 12), (27, 12),
        (21, 13), (27, 13),
        (21, 14), (26, 14),
        (21, 15), (26, 15),
        (21, 16), (25, 16),
        (25, 17), (24, 18), (23, 19),
    ], ib[1])
    c.rect(22, 9, 26, 15, ib[3])
    c.pts([(24, 8), (23, 9), (24, 9), (23, 10), (22, 11), (22, 12), (23, 12), (22, 14)], ib[6])
    c.pts([(24, 8), (23, 9)], ib[7])
    # Spiral carved grooves
    c.pts([(24, 10), (23, 11), (24, 11), (23, 13), (24, 14), (23, 15), (24, 16), (23, 17)], ib[2])
    c.pts([(25, 9), (26, 10), (26, 12), (25, 14), (25, 15)], ib[2])
    c.pts([(22, 17), (22, 18), (23, 18)], ib[3])
    c.pts([(24, 17), (24, 18), (23, 19)], ib[1])

    # --- Seated Hindquarters (right, x=16..22, y=14..21) & Muscular Chest (left-front, x=9..17) ---
    c.rect(16, 14, 21, 20, ib[3])
    c.vline(22, 15, 20, ib[1])
    c.pts([(17, 14), (18, 14), (17, 15), (18, 15), (17, 16)], ib[5])
    c.pts([(19, 16), (18, 17), (18, 18), (19, 19)], ib[2])
    c.hline(17, 21, 20, ib[4])
    c.hline(17, 21, 21, ib[1])
    c.p(19, 20, ib[2])

    # Broad Puffed Chest facing 3/4 front-left (x=9..17, y=12..18)
    c.rect(10, 12, 17, 18, ib[5])
    c.vline(9, 13, 17, ib[1])
    c.pts([(10, 13), (11, 13), (12, 13), (10, 14), (11, 14), (12, 14), (11, 15)], ib[7])
    c.pts([(14, 13), (15, 13), (13, 14), (14, 14), (15, 14)], ib[6])
    # Carved chest curl medallion
    c.pts([(12, 15), (13, 15), (12, 16), (13, 16)], ib[3])
    c.p(12, 15, ib[6])

    # Front Left Leg (planted forward-left x=9..12, y=16..21)
    c.rect(9, 16, 11, 20, ib[6])
    c.vline(8, 16, 20, ib[1])
    c.vline(12, 16, 20, ib[3])
    c.hline(9, 12, 20, ib[7])
    c.p(10, 20, ib[3])
    c.hline(9, 12, 21, ib[1])

    # Front Right Leg (inner foreleg planted firmly x=14..17, y=16..21)
    c.rect(14, 16, 16, 20, ib[4])
    c.vline(13, 17, 20, ib[2])
    c.vline(17, 16, 20, ib[2])
    c.hline(14, 17, 20, ib[5])
    c.p(15, 20, ib[2])
    c.hline(14, 17, 21, ib[1])

    # --- Sculpted Head, Horn (Tsuno), Mane & Closed Mouth Un-form (x=6..21, y=1..13) ---
    # Iconic Un-form single stubby horn (tsuno) on center forehead! (x=13..15, y=1..3)
    c.pts([(14, 0), (13, 1), (15, 1), (13, 2), (15, 2)], ib[1])
    c.p(14, 1, st[6])
    c.p(14, 2, ib[7])

    # Perked stone ears (left ear x=8..10, y=2..4; right ear x=18..20, y=2..4)
    c.pts([(9, 2), (10, 2), (8, 3), (11, 3), (8, 4)], ib[1])
    c.pts([(9, 3), (10, 3), (9, 4)], ib[6])
    c.p(10, 4, ib[4])

    c.pts([(19, 2), (20, 2), (18, 3), (21, 3), (21, 4)], ib[1])
    c.pts([(19, 3), (20, 3), (20, 4)], ib[4])
    c.p(19, 4, ib[5])

    # Top-down skull dome (y=3..5, x=11..18)
    c.hline(11, 13, 2, ib[1])
    c.hline(16, 18, 2, ib[1])
    c.rect(11, 3, 18, 5, ib[5])
    c.pts([(11, 3), (12, 3), (13, 3), (15, 3), (11, 4), (12, 4), (13, 4), (14, 4)], ib[7])

    # Thick Curly Stone Mane sweeping behind right cheek & neck (x=16..21, y=5..13)
    c.vline(21, 5, 11, ib[1])
    c.p(20, 12, ib[1])
    c.p(19, 13, ib[1])
    c.rect(16, 5, 20, 12, ib[3])
    for cx, cy in [(18, 5), (16, 6), (18, 8), (16, 9), (17, 11), (15, 11)]:
        c.p(cx, cy, ib[6])
        c.p(cx + 1, cy, ib[4])
        c.p(cx, cy + 1, ib[4])
        c.p(cx + 1, cy + 1, ib[2])

    # Stern Furrowed Brow & Eyes (x=8..16, y=5..7)
    c.hline(9, 16, 5, ib[6])
    c.pts([(10, 5), (11, 5), (14, 5), (15, 5)], ib[7])
    c.p(12, 5, ib[2])  # deep stern brow crease
    c.vline(8, 5, 6, ib[1])
    # Stern eyes looking 3/4 front-left
    c.p(9, 6, ib[7])
    c.p(10, 6, kr[0])
    c.p(14, 6, ib[7])
    c.p(15, 6, kr[0])
    c.p(16, 6, ib[2])
    c.pts([(11, 6), (12, 6), (13, 6)], ib[5])

    # Broad Muzzle & Firmly Clenched Closed Mouth ("Un-form", x=6..15, y=7..12)
    c.p(7, 6, ib[1])
    c.rect(7, 7, 15, 9, ib[5])
    c.pts([(8, 7), (9, 7), (10, 7), (11, 7), (7, 8), (8, 8), (9, 8)], ib[7])
    c.p(6, 8, ib[1])
    c.p(6, 9, ib[1])
    c.p(8, 8, ib[2])   # left nostril
    c.p(10, 8, ib[2])  # right nostril
    # Clenched stern "Un" mouth seam with upturned jowl scroll!
    c.hline(7, 13, 10, kr[0])
    c.p(14, 10, ib[2])
    c.p(14, 9, ib[6])  # muscular cheek curl
    c.p(15, 10, ib[5])
    c.p(6, 10, ib[1])
    # Firm lower jaw & chin curls (y=11..12)
    c.hline(7, 14, 11, ib[5])
    c.pts([(8, 11), (9, 11), (10, 11)], ib[6])
    c.p(6, 11, ib[1])
    c.hline(8, 14, 12, ib[1])
    c.pts([(10, 12), (12, 12)], ib[3])

    c.save("jp-j03-komainu-right")


# ---------------------------------------------------------------------------
# 3. jp-j03-komainu-mossy (32x32, 2x2, Class C) — Ancient mossy komainu + autumn maple leaves
# ---------------------------------------------------------------------------

def gen_komainu_mossy() -> None:
    c = Canvas(32, 32)
    # Build an 7-step weathered greenish-warm forest granite ramp from flagstone + stone
    fg = R["flagstone"]
    st = R["stone"]
    ramp = [fg[0], fg[1], fg[2], fg[3], fg[4], fg[5], st[6]]
    ms = R["moss"]
    fl = R["foliage"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    kr = R["kuro"]

    draw_granite_pedestal_32(c, ramp, y_top=21, mossy=True)

    # Woodland ferns sprouting at left & right base of pedestal
    # Left fern cluster (x=1..5, y=24..30)
    c.pts([(2, 29), (3, 29), (4, 29), (3, 28), (2, 27), (1, 26), (4, 27), (2, 25)], fl[2])
    c.pts([(3, 27), (2, 26), (4, 26), (3, 25), (1, 25)], fl[4])
    c.pts([(2, 24), (4, 25)], ms[4])
    # Right fern cluster (x=27..30, y=25..30)
    c.pts([(28, 29), (29, 29), (28, 28), (29, 27), (30, 26), (27, 27)], fl[1])
    c.pts([(28, 27), (29, 26), (28, 25)], fl[3])
    c.p(29, 25, ms[3])

    # Contact shadow on mossy plinth
    c.hline(9, 23, 21, fg[1])

    # --- Weathered Seated Forest Komainu (facing 3/4 front-right, eroded ancient contours) ---
    # Flame tail (x=5..10, y=8..19) — slightly weathered tip
    c.rect(5, 9, 9, 16, fg[3])
    c.pts([(8, 17), (9, 17), (8, 18), (9, 18)], fg[2])
    c.pts([(6, 8), (7, 8), (4, 10), (4, 11), (4, 12), (4, 13), (5, 14), (5, 15), (6, 16), (7, 17), (7, 18), (8, 19)], fg[0])
    c.vline(10, 10, 16, fg[1])
    c.pts([(7, 11), (8, 12), (7, 13), (8, 15)], fg[1])
    # Thick moss blanketing top of tail!
    c.pts([(5, 8), (6, 8), (7, 8), (5, 9), (6, 9), (7, 9), (5, 10), (6, 10), (5, 11)], ms[3])
    c.pts([(6, 8), (5, 9), (6, 9)], ms[4])
    c.p(7, 10, ms[2])

    # Seated body & chest (x=9..23, y=12..21)
    c.rect(10, 14, 15, 20, fg[3])
    c.vline(9, 15, 20, fg[0])
    c.hline(10, 14, 20, fg[4])
    c.hline(10, 14, 21, fg[0])

    c.rect(14, 12, 21, 19, fg[4])
    c.vline(22, 13, 19, fg[0])
    c.pts([(15, 13), (16, 13), (15, 14), (17, 14)], fg[5])
    # Hairline erosion crack across chest
    c.pts([(17, 15), (18, 16), (18, 17)], fg[1])

    # Planted front legs (x=15..18 and x=20..23, y=16..21)
    c.rect(15, 16, 17, 20, fg[4])
    c.vline(18, 16, 20, fg[1])
    c.hline(15, 18, 21, fg[0])

    c.rect(20, 16, 22, 20, fg[3])
    c.vline(19, 17, 20, fg[1])
    c.vline(23, 17, 20, fg[0])
    c.hline(20, 22, 20, fg[4])
    c.hline(20, 23, 21, fg[0])

    # Draped moss cape across back, left shoulder & chest!
    c.pts([
        (11, 12), (12, 12), (13, 12), (14, 12),
        (10, 13), (11, 13), (12, 13), (13, 13), (14, 13), (15, 13),
        (10, 14), (11, 14), (12, 14), (13, 14),
        (11, 15), (12, 15), (11, 16),
    ], ms[3])
    c.pts([(11, 12), (12, 12), (11, 13), (12, 13), (10, 14)], ms[4])
    c.p(11, 12, ms[5])
    c.pts([(13, 14), (12, 15), (11, 16), (14, 13)], ms[2])
    # Moss creeping up front paws
    c.pts([(15, 19), (16, 20), (21, 19), (22, 20)], ms[2])
    c.p(15, 20, ms[3])

    # --- Ancient Stone Head & Moss-Crowned Mane (x=10..24, y=3..12) ---
    # Weathered ears (right ear slightly chipped)
    c.pts([(11, 3), (12, 3), (10, 4), (13, 4)], fg[0])
    c.pts([(11, 4), (12, 4)], ms[4])
    c.pts([(21, 3), (22, 3), (20, 4), (22, 4)], fg[1])
    c.p(21, 4, fg[4])

    # Head & Mane block
    c.rect(11, 4, 21, 11, fg[3])
    c.vline(10, 5, 11, fg[0])
    c.p(22, 5, fg[0])
    c.vline(23, 6, 11, fg[0])
    c.p(23, 12, fg[0])
    # Mane curls
    for cx, cy in [(11, 6), (13, 7), (11, 9), (13, 10)]:
        c.p(cx, cy, fg[5])
        c.p(cx + 1, cy + 1, fg[1])

    #Lush Emerald Moss Crown atop skull dome & brow (y=3..6, x=12..20)
    c.pts([
        (13, 3), (14, 3), (15, 3), (16, 3), (17, 3), (18, 3),
        (12, 4), (13, 4), (14, 4), (15, 4), (16, 4), (17, 4), (18, 4), (19, 4),
        (12, 5), (13, 5), (14, 5), (15, 5), (16, 5), (17, 5),
        (13, 6), (14, 6),
    ], ms[3])
    c.pts([(13, 3), (14, 3), (15, 3), (13, 4), (14, 4), (15, 4), (13, 5)], ms[4])
    c.pts([(14, 3), (14, 4)], ms[5])
    c.pts([(18, 4), (19, 4), (16, 5), (17, 5), (14, 6)], ms[2])

    # Ancient soulful carved eyes & weathered closed/ajar stone muzzle
    c.p(16, 6, kr[0])
    c.p(17, 6, fg[5])
    c.p(21, 6, kr[0])
    c.p(22, 6, fg[4])
    c.rect(16, 7, 23, 9, fg[4])
    c.pts([(17, 7), (18, 7), (19, 7)], fg[5])
    c.p(20, 8, fg[1])
    c.p(22, 8, fg[1])
    # Slightly parted ancient mouth with moss-shadowed teeth
    c.hline(17, 22, 10, kr[0])
    c.p(18, 10, fg[5])
    c.p(22, 10, fg[5])
    c.hline(17, 22, 11, fg[3])
    c.hline(16, 22, 12, fg[0])

    # --- Fallen Autumn Maple Leaves (Momiji) ---
    # 1. Vivid scarlet maple leaf perched on mossy head/shoulder (x=17..19, y=4..5)
    c.pts([(18, 4), (17, 5), (18, 5)], rd[4])
    c.p(19, 5, mp[3])
    # 2. Bright orange-gold leaf on left mossy haunch/plinth (x=8..10, y=20..21)
    c.pts([(8, 20), (9, 20), (9, 21)], og[4])
    c.p(10, 21, rd[3])
    # 3. Scarlet maple leaf resting on right pedestal step (x=21..23, y=22..23)
    c.pts([(21, 22), (22, 22), (22, 23)], mp[4])
    c.p(23, 22, rd[4])
    # 4. Scattered fallen autumn leaves at pedestal base (left & right)
    c.pts([(6, 29), (7, 29)], rd[4])
    c.p(7, 30, mp[3])
    c.pts([(13, 29), (14, 30)], og[4])
    c.pts([(24, 29), (25, 29), (25, 30)], mp[4])
    c.p(26, 30, og[3])

    c.save("jp-j03-komainu-mossy")


# ---------------------------------------------------------------------------
# 4. jp-j03-inari-fox-left (32x32, 2x2, Class C) — White stone kitsune + crimson bib + golden jewel
# ---------------------------------------------------------------------------

def gen_inari_fox_left() -> None:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    pk = R["pink"]
    kr = R["kuro"]

    # Crisp dark-grey shrine granite plinth (y=22..30) for high contrast against white-stone kitsune
    draw_granite_pedestal_32(c, ib, y_top=22, mossy=False)
    c.hline(10, 21, 22, ib[2])

    # --- Upright Sweeping Sacred White-Stone Fox Tail (left rear, x=5..11, y=7..21) ---
    c.pts([
        (7, 6), (8, 6),
        (6, 7), (9, 7),
        (5, 8), (10, 8),
        (5, 9), (10, 9),
        (5, 10), (11, 10),
        (5, 11), (11, 11),
        (5, 12), (11, 12),
        (6, 13), (11, 13),
        (6, 14), (11, 14),
        (6, 15), (11, 15),
        (7, 16), (11, 16),
        (7, 17), (8, 18), (9, 19), (9, 20),
    ], cw[0])
    c.rect(6, 8, 10, 15, wh[4])
    c.pts([(7, 7), (8, 7), (6, 8), (7, 8), (6, 9), (7, 9), (6, 10), (7, 10),
           (6, 11), (7, 11), (6, 12), (7, 13), (7, 14)], wh[6])
    c.pts([(9, 9), (10, 10), (10, 11), (10, 12), (10, 13), (10, 14), (9, 15), (8, 16), (8, 17), (9, 18), (9, 19)], cw[2])
    c.pts([(8, 15), (9, 16), (9, 17), (8, 18)], cw[3])
    c.pts([(7, 18), (8, 19), (9, 20)], cw[0])

    # --- Sleek Upright Seated White-Stone Body & Forelegs (x=10..21, y=13..22) ---
    # Seated haunch (x=10..15, y=16..22)
    c.rect(11, 16, 15, 21, wh[4])
    c.vline(10, 17, 21, cw[0])
    c.pts([(11, 16), (12, 16), (11, 17), (12, 17), (11, 18)], wh[6])
    c.pts([(13, 18), (14, 19), (13, 20)], cw[2])
    c.hline(11, 14, 21, wh[5])
    c.hline(10, 14, 22, ib[1])

    # Slender upright forelegs below crimson bib (x=15..17 and x=19..21, y=16..22)
    # Left foreleg
    c.rect(15, 16, 16, 21, wh[5])
    c.vline(15, 17, 21, wh[6])
    c.vline(17, 17, 21, cw[2])
    c.hline(15, 17, 22, ib[1])
    # Right foreleg
    c.rect(19, 16, 20, 21, wh[4])
    c.vline(18, 17, 21, cw[1])
    c.vline(21, 16, 21, cw[0])
    c.hline(19, 21, 21, wh[5])
    c.hline(19, 21, 22, ib[1])

    # --- Vivid Crimson Cloth Bib (Yodarekake, x=12..21, y=10..17) ---
    # Ribbon knot tied behind neck (x=11..13, y=10..12)
    c.pts([(11, 10), (12, 10), (11, 11), (12, 12)], rd[3])
    c.p(11, 10, rd[4])
    c.p(10, 11, rd[1])
    # Draped ruffled red bib over chest
    c.hline(13, 20, 11, rd[3])
    c.rect(14, 12, 21, 15, rd[3])
    c.hline(15, 20, 16, rd[3])
    c.pts([(16, 17), (17, 17), (19, 17)], rd[2])  # scalloped bottom ruffle
    # Bib highlights & cloth folds
    c.pts([(14, 11), (15, 11), (14, 12), (15, 12), (16, 12), (15, 13), (16, 13), (15, 14)], rd[4])
    c.pts([(15, 12), (16, 12)], rd[5])
    c.pts([(18, 13), (18, 14), (18, 15), (21, 13), (21, 14), (21, 15)], rd[2])
    # Crisp dark-crimson outline around bib bottom
    c.pts([(13, 12), (13, 13), (14, 15), (14, 16), (15, 17), (18, 17), (20, 17), (21, 16), (22, 13), (22, 14), (22, 15)], rd[0])
    # Tiny gold bell / clasp at throat center
    c.pts([(18, 12), (19, 12)], yl[4])

    # --- Sleek Sacred White Fox Head & Pointed Ears (facing 3/4 front-right, x=12..24, y=1..10) ---
    # Tall pointed back-left ear (x=13..15, y=1..5)
    c.pts([(14, 1), (13, 2), (15, 2), (13, 3), (15, 3), (12, 4), (12, 5)], cw[0])
    c.pts([(14, 2), (14, 3), (13, 4), (13, 5)], wh[6])
    c.pts([(14, 4), (14, 5)], pk[3])  # carved pink-stone inner ear

    # Tall pointed front-right ear (x=18..20, y=1..5)
    c.pts([(19, 1), (18, 2), (20, 2), (18, 3), (20, 3), (20, 4)], cw[0])
    c.pts([(19, 2), (19, 3), (18, 4)], wh[5])
    c.pts([(19, 4), (19, 5)], pk[2])

    # Fox skull & sleek tapered snout pointing right (x=13..24, y=5..10)
    c.hline(15, 18, 4, cw[0])
    c.rect(13, 5, 20, 9, wh[5])
    c.vline(12, 6, 9, cw[0])
    c.pts([(14, 5), (15, 5), (16, 5), (17, 5), (13, 6), (14, 6), (15, 6), (13, 7), (14, 7)], wh[6])
    # Sharp sacred fox eye (slanted almond eye with red Shinto corner accent)
    c.p(17, 6, rd[3])
    c.p(18, 7, kr[0])
    c.p(19, 7, kr[0])
    # Tapered aristocratic muzzle extending right (x=20..24, y=6..9)
    c.hline(20, 23, 6, cw[0])
    c.hline(20, 23, 7, wh[6])
    c.hline(20, 23, 8, wh[5])
    c.p(24, 7, kr[0])  # black fox nose tip
    c.p(24, 8, cw[0])
    c.hline(19, 22, 9, cw[2])
    c.hline(19, 21, 10, wh[4])

    # --- Glowing Sacred Golden Jewel (Hoju — 宝珠) Held in Mouth (x=22..27, y=8..13) ---
    # Flame-pointed sacred wish-fulfilling jewel glowing warm gold!
    c.pts([(24, 8), (25, 8)], og[3])              # jewel flame tip
    c.p(25, 7, og[4])                             # rising flame wisp
    c.pts([(23, 9), (26, 9), (22, 10), (27, 10), (22, 11), (27, 11), (23, 12), (26, 12), (24, 13), (25, 13)], yl[1])
    c.rect(23, 10, 26, 11, yl[4])
    c.pts([(24, 9), (25, 9)], og[4])
    c.pts([(24, 12), (25, 12)], yl[3])
    c.pts([(24, 10), (24, 11), (25, 10)], yl[5])  # bright glowing core
    c.p(24, 10, cr[6])                            # radiant white-gold specular glint

    c.save("jp-j03-inari-fox-left")


# ---------------------------------------------------------------------------
# 5. jp-j03-inari-fox-right (32x32, 2x2, Class C) — White stone kitsune + crimson bib + golden key
# ---------------------------------------------------------------------------

def gen_inari_fox_right() -> None:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    pk = R["pink"]
    kr = R["kuro"]

    # Matching dark-grey granite plinth (lit from top-left!)
    draw_granite_pedestal_32(c, ib, y_top=22, mossy=False)
    c.hline(10, 21, 22, ib[2])

    # --- Upright Sweeping Sacred White-Stone Fox Tail (right rear, x=20..26, y=6..20) ---
    # Lit on left side (wh[6]), softly shaded on right side (cw[2..3])
    c.pts([
        (23, 6), (24, 6),
        (22, 7), (25, 7),
        (21, 8), (26, 8),
        (21, 9), (26, 9),
        (20, 10), (26, 10),
        (20, 11), (26, 11),
        (20, 12), (26, 12),
        (20, 13), (25, 13),
        (20, 14), (25, 14),
        (20, 15), (25, 15),
        (20, 16), (24, 16),
        (24, 17), (23, 18), (22, 19), (22, 20),
    ], cw[0])
    c.rect(21, 8, 25, 15, wh[4])
    c.pts([(23, 7), (22, 8), (23, 8), (22, 9), (21, 10), (22, 10), (21, 11), (21, 12), (21, 13), (21, 14)], wh[6])
    c.pts([(24, 8), (25, 9), (25, 10), (25, 11), (25, 12), (24, 13), (24, 14), (24, 15), (23, 16), (23, 17), (22, 18), (22, 19)], cw[2])
    c.pts([(22, 17), (23, 18)], cw[3])
    c.pts([(24, 18), (23, 19), (22, 20)], cw[0])

    # --- Sleek Upright Seated Body & Forelegs (x=10..21, y=15..22) ---
    # Seated haunch on right (x=16..21, y=16..22)
    c.rect(16, 16, 20, 21, wh[3])
    c.vline(21, 17, 21, cw[0])
    c.pts([(17, 16), (18, 16), (17, 17), (17, 18)], wh[5])
    c.pts([(19, 18), (19, 19), (20, 20)], cw[2])
    c.hline(17, 20, 21, wh[4])
    c.hline(17, 21, 22, ib[1])

    # Front Left Foreleg (x=10..12, y=16..22)
    c.rect(11, 16, 12, 21, wh[5])
    c.vline(10, 16, 21, cw[0])
    c.vline(11, 17, 21, wh[6])
    c.vline(13, 17, 21, cw[2])
    c.hline(10, 12, 22, ib[1])

    # Front Right Foreleg (x=14..16, y=16..22)
    c.rect(15, 16, 16, 21, wh[4])
    c.vline(14, 17, 21, cw[1])
    c.vline(15, 17, 20, wh[5])
    c.hline(14, 16, 22, ib[1])

    # --- Vivid Crimson Cloth Bib (Yodarekake, x=10..20, y=10..17) ---
    # Ribbon knot behind right side of neck (x=19..20, y=10..12)
    c.pts([(19, 10), (20, 10), (20, 11), (19, 12)], rd[3])
    c.p(19, 10, rd[4])
    c.p(21, 11, rd[1])
    # Crimson bib body
    c.hline(11, 18, 11, rd[3])
    c.rect(10, 12, 17, 15, rd[3])
    c.hline(11, 16, 16, rd[3])
    c.pts([(12, 17), (14, 17), (15, 17)], rd[2])
    # Top-left lit crimson folds
    c.pts([(11, 11), (12, 11), (10, 12), (11, 12), (12, 12), (10, 13), (11, 13), (11, 14)], rd[4])
    c.pts([(11, 12), (12, 12)], rd[5])
    c.pts([(14, 13), (14, 14), (14, 15), (17, 13), (17, 14)], rd[2])
    c.pts([(9, 13), (9, 14), (9, 15), (10, 16), (11, 17), (13, 17), (16, 17), (17, 16), (18, 13), (18, 14), (18, 15)], rd[0])
    # Gold clasp at throat
    c.pts([(12, 12), (13, 12)], yl[4])

    # --- Sleek White Fox Head & Pointed Ears (facing 3/4 front-left, x=7..19, y=1..10) ---
    # Front-left ear (x=11..13, y=1..5)
    c.pts([(12, 1), (11, 2), (13, 2), (11, 3), (13, 3), (11, 4)], cw[0])
    c.pts([(12, 2), (12, 3), (12, 4)], wh[6])
    c.p(12, 5, pk[3])

    # Back-right ear (x=16..18, y=1..5)
    c.pts([(17, 1), (16, 2), (18, 2), (16, 3), (18, 3), (19, 4), (19, 5)], cw[0])
    c.pts([(17, 2), (17, 3), (18, 4), (18, 5)], wh[5])
    c.pts([(17, 4), (17, 5)], pk[2])

    # Fox skull & sleek snout pointing front-left (x=7..19, y=5..10)
    c.hline(13, 16, 4, cw[0])
    c.rect(11, 5, 18, 9, wh[5])
    c.vline(19, 6, 9, cw[0])
    c.pts([(12, 5), (13, 5), (14, 5), (15, 5), (11, 6), (12, 6), (13, 6)], wh[6])
    c.pts([(17, 6), (18, 7), (18, 8)], cw[3])
    # Slanted sacred eye
    c.p(14, 6, rd[3])
    c.p(12, 7, kr[0])
    c.p(13, 7, kr[0])
    # Snout pointing left (x=7..11, y=6..9)
    c.hline(8, 11, 6, cw[0])
    c.hline(8, 11, 7, wh[6])
    c.hline(8, 11, 8, wh[5])
    c.p(7, 7, kr[0])  # black fox nose tip
    c.p(7, 8, cw[0])
    c.hline(9, 12, 9, cw[2])
    c.hline(10, 12, 10, wh[4])

    # --- Sacred Golden Rice-Granary Key (Kagi — 鍵) Held in Mouth (x=3..11, y=8..14) ---
    # Classic ornate Edo granary key: looped bow on right (x=9..11, y=8..10), horizontal shaft (x=3..9, y=9..10),
    # and distinct notched L-shaped key bit ward hanging down on left (x=3..6, y=10..13)!
    # Dark gold outline silhouette for unmistakable 1x clarity:
    c.pts([
        (3, 8), (4, 8), (5, 8), (6, 8), (7, 8), (8, 8), (10, 8), (11, 8),
        (2, 9), (12, 9),
        (2, 10), (7, 10), (8, 10), (12, 10),
        (2, 11), (7, 11), (10, 11), (11, 11),
        (2, 12), (7, 12),
        (2, 13), (7, 13),
        (3, 14), (4, 14), (5, 14), (6, 14),
    ], yl[1])
    # Key shaft & bow fill
    c.hline(3, 9, 9, yl[5])
    c.p(4, 9, cr[6])          # bright gold glint
    c.pts([(10, 9), (11, 9), (10, 10), (11, 10)], yl[4])
    c.p(10, 9, yl[1])         # open ring hole inside key bow!
    # Notched key ward teeth on left (x=3..6, y=10..13)
    c.rect(3, 10, 6, 13, yl[4])
    c.vline(3, 10, 13, yl[5])
    c.p(5, 11, yl[1])         # carved ward notch!
    c.p(4, 12, yl[1])         # inner key ward cut!
    c.pts([(6, 11), (6, 13)], og[3])

    c.save("jp-j03-inari-fox-right")


# ---------------------------------------------------------------------------
# 6. jp-j03-inari-mini-shrine (32x32, 2x2, Class A) — Vermilion mini Inari shrine + ceramic foxes + aburaage
# ---------------------------------------------------------------------------

def gen_inari_mini_shrine() -> None:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    kw = R["kawara"]
    rd = R["red"]
    cd = R["cedar"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    sw = R["straw"]
    ms = R["moss"]
    kr = R["kuro"]

    # --- Class A Broad 3/4 Stone Altar Platform (x=2..29, y=20..30) ---
    # Ground cast shadow
    c.rect(3, 29, 30, 30, kr[1])
    c.hline(4, 29, 31, kr[1])

    # 5px deep 3/4 stone platform top surface (y=20..24, x=3..28)
    c.hline(4, 27, 19, ib[1])
    c.rect(3, 20, 28, 23, ib[5])
    c.rect(3, 20, 18, 22, ib[6])
    c.hline(3, 28, 24, ib[7])   # crisp 1px front top lip!
    c.vline(2, 20, 29, ib[0])
    c.vline(29, 20, 29, ib[0])

    # Stone altar front vertical riser (y=25..29)
    c.hline(3, 28, 25, ib[1])   # 1px under-lip shadow
    c.rect(3, 26, 28, 28, ib[4])
    c.rect(4, 26, 14, 28, ib[5])
    c.rect(21, 26, 28, 28, ib[3])
    c.vline(10, 26, 28, ib[2])
    c.vline(21, 26, 28, ib[2])
    c.hline(2, 29, 29, ib[0])
    # Tiny moss touches on stone corners
    c.pts([(3, 28), (4, 28)], ms[3])
    c.p(3, 27, ms[4])
    c.p(28, 28, ms[2])

    # --- Class A Vermilion Miniature Inari Shrine Box (Hokora, x=6..25, y=1..21) ---
    # 1. Pitched Dark-Tiled Shrine Roof (y=1..10, x=5..26) — 7px visible 3/4 roof plane!
    # Ornamental ridge pole & golden end-caps / katsuogi logs (y=1..3, x=7..24)
    c.hline(8, 23, 1, kw[0])
    c.hline(7, 24, 2, kw[5])
    c.hline(8, 23, 3, kw[2])
    # Gold ridge finials & center crest
    c.pts([(7, 2), (8, 2), (15, 2), (16, 2), (23, 2), (24, 2)], yl[4])
    c.pts([(7, 1), (15, 1), (16, 1), (24, 1)], yl[2])
    c.p(15, 2, yl[5])

    # 3/4 Sloped Tile Roof Top Surface (y=4..8, x=6..25 -> 5px slope + 2px ridge = 7px top plane!)
    c.rect(6, 4, 25, 8, kw[3])
    c.vline(5, 5, 9, kw[0])
    c.vline(26, 5, 9, kw[0])
    # Ribbed kawara tile columns (alternating lit ridge & valley)
    for tx in range(7, 25, 2):
        lit_col = kw[5] if tx < 18 else kw[4]
        val_col = kw[2] if tx < 18 else kw[1]
        c.vline(tx, 4, 8, lit_col)
        c.vline(tx + 1, 4, 8, val_col)
    c.pts([(7, 4), (9, 4), (11, 4), (13, 4), (15, 4)], kw[6])
    # Crisp 1px Front Eave Lip (y=9, x=5..26) + Gold Eave Corner Fittings
    c.hline(6, 25, 9, kw[6])
    c.pts([(6, 9), (25, 9)], yl[4])
    # 1px Deep Under-Eave Shadow (y=10, x=7..24)
    c.hline(7, 24, 10, kr[0])

    # 2. Vermilion Wooden Sanctum Body (y=11..20, x=8..23)
    c.rect(8, 11, 23, 20, rd[3])
    c.vline(7, 11, 20, rd[0])
    c.vline(24, 11, 20, rd[0])
    # Left & right vermilion corner pillars
    c.rect(8, 11, 9, 20, rd[4])
    c.vline(8, 12, 19, rd[5])
    c.rect(22, 11, 23, 20, rd[2])
    # Vermilion base sill & miniature wooden stair steps (y=19..21)
    c.hline(8, 23, 20, rd[4])
    c.hline(11, 20, 21, cd[3])

    # Miniature Shimenawa sacred straw rope & tiny white Shide zigzags across lintel (y=11..13)
    c.hline(10, 21, 11, sw[4])
    c.pts([(11, 11), (14, 11), (17, 11), (20, 11)], sw[5])
    for sx in (11, 14, 18, 20):
        c.pts([(sx, 12), (sx, 13)], wh[6])
    # Tiny golden Suzu shrine bell in center (x=15..16, y=12..13)
    c.rect(15, 12, 16, 13, yl[4])
    c.p(15, 12, yl[5])

    # Recessed Cedar Sanctum Lattice Doors & Sacred Mirror Glint (x=11..20, y=14..19)
    c.rect(11, 14, 20, 19, cd[1])
    c.rect(12, 14, 15, 19, cd[3])
    c.rect(16, 14, 19, 19, cd[2])
    c.vline(15, 14, 19, cd[0])  # door center seam
    # Warm sacred golden mirror/inner glow peeking between doors
    c.pts([(15, 16), (16, 16), (15, 17)], yl[4])
    c.p(15, 16, yl[5])
    # Crisp lattice horizontal bars
    c.hline(12, 19, 15, cd[4])
    c.hline(12, 19, 18, cd[4])

    # --- Flanking Tiny White Ceramic Fox Pair on Platform Corners ---
    # Left miniature ceramic fox (x=4..8, y=15..22)
    c.pts([(5, 15), (7, 15)], wh[6])              # tiny pointed fox ears
    c.pts([(4, 15), (6, 15), (8, 15)], cw[1])
    c.rect(5, 16, 7, 17, wh[6])                   # head
    c.p(6, 17, kr[0])                             # tiny eye/nose dot
    c.hline(5, 7, 18, rd[4])                      # tiny red bib!
    c.p(6, 19, rd[3])
    c.rect(5, 19, 7, 21, wh[5])                   # seated little white body
    c.p(6, 19, rd[3])
    c.pts([(4, 18), (4, 19), (4, 20)], wh[6])     # tiny upright white tail on left
    c.pts([(3, 18), (3, 19), (3, 20), (4, 16), (4, 17)], cw[0])
    c.hline(4, 7, 22, ib[2])                      # contact shadow on stone slab

    # Right miniature ceramic fox (x=23..27, y=15..22)
    c.pts([(24, 15), (26, 15)], wh[6])            # tiny pointed fox ears
    c.pts([(23, 15), (25, 15), (27, 15)], cw[1])
    c.rect(24, 16, 26, 17, wh[5])                 # head
    c.p(24, 16, wh[6])
    c.p(25, 17, kr[0])
    c.hline(24, 26, 18, rd[4])                    # tiny red bib!
    c.rect(24, 19, 26, 21, wh[4])
    c.p(25, 19, rd[3])
    c.p(24, 20, wh[6])
    c.pts([(27, 18), (27, 19), (27, 20)], cw[3])  # tiny upright white tail on right
    c.pts([(28, 18), (28, 19), (28, 20), (27, 16), (27, 17)], cw[0])
    c.hline(24, 27, 22, ib[2])

    # --- White Porcelain Saucer of Golden Fried Tofu (Aburaage, x=11..20, y=21..24) ---
    # Saucer rim on stone platform front-center
    c.hline(12, 19, 23, wh[6])
    c.hline(11, 20, 22, wh[5])
    c.pts([(11, 23), (20, 23)], cw[2])
    c.hline(12, 19, 24, cw[1])
    # Two plump overlapping golden-fried tofu triangles (aburaage)!
    c.pts([(13, 21), (14, 21), (15, 21), (12, 22), (13, 22), (14, 22), (15, 22)], og[4])
    c.pts([(13, 21), (14, 21), (13, 22)], yl[4])  # crispy golden puff highlight
    c.pts([(16, 21), (17, 21), (18, 21), (16, 22), (17, 22), (18, 22), (19, 22)], og[3])
    c.pts([(17, 21), (17, 22)], yl[4])
    c.p(15, 22, og[2])                            # crease between tofu slices

    c.save("jp-j03-inari-mini-shrine")


# ---------------------------------------------------------------------------
# 7. jp-j03-lantern-stone-old (16x32, 1x2, Class C) — Weathered mossy unlit stone lantern
# ---------------------------------------------------------------------------

def gen_lantern_stone_old() -> None:
    c = Canvas(16, 32)
    fg = R["flagstone"]
    ib = R["ibushi"]
    ms = R["moss"]
    fl = R["foliage"]
    kr = R["kuro"]

    # Ground opaque cast shadow (bottom-right)
    c.rect(3, 29, 14, 30, kr[1])
    c.hline(4, 13, 31, kr[1])

    # 1. Finial (Hoju, x=6..9, y=1..3)
    c.pts([(7, 1), (8, 1)], fg[0])
    c.pts([(6, 2), (9, 2), (6, 3), (9, 3)], fg[0])
    c.p(7, 2, fg[5])
    c.p(8, 2, ms[3])
    c.pts([(7, 3), (8, 3)], fg[3])

    # 2. 3/4 Pagoda Umbrella Roof Cap (Kasa, x=1..14, y=4..10)
    c.hline(5, 10, 4, fg[0])
    c.hline(4, 11, 5, fg[4])
    c.hline(3, 12, 6, fg[4])
    c.hline(2, 13, 7, fg[3])
    c.hline(1, 14, 8, fg[3])
    # Top-left lit stone slope
    c.pts([(5, 5), (6, 5), (7, 5), (4, 6), (5, 6), (6, 6), (3, 7), (4, 7), (5, 7)], fg[5])
    # Shaded right roof facet
    c.pts([(10, 5), (11, 6), (10, 6), (11, 7), (12, 7), (11, 8), (12, 8), (13, 8)], fg[2])
    # Upturned warabite corner scroll tips & roof outline
    c.pts([(4, 5), (3, 6), (2, 7), (1, 7), (0, 8), (1, 9)], fg[0])
    c.pts([(11, 5), (12, 6), (13, 7), (14, 7), (15, 8), (14, 9)], fg[0])
    c.p(1, 8, fg[5])   # upturned left scroll tip
    c.p(14, 8, fg[3])  # upturned right scroll tip
    # Crisp 1px front eave lip (y=9) + 1px under-eave shadow (y=10)
    c.hline(2, 13, 9, fg[5])
    c.pts([(10, 9), (11, 9), (12, 9)], fg[3])
    c.hline(3, 12, 10, fg[0])
    # Lush forest moss blanket on roof slope!
    c.pts([(5, 5), (6, 5), (4, 6), (5, 6), (6, 6), (7, 6), (3, 7), (4, 7), (5, 7), (4, 8), (5, 9)], ms[3])
    c.pts([(5, 5), (4, 6), (5, 6)], ms[4])
    c.p(6, 7, ms[2])
    c.pts([(10, 7), (11, 8), (10, 8)], ms[2])

    # 3. Dark Unlit Firebox (Hibukuro, x=4..11, y=11..16)
    c.rect(4, 11, 11, 16, fg[3])
    c.vline(3, 11, 16, fg[0])
    c.vline(12, 11, 16, fg[0])
    c.vline(4, 11, 16, fg[4])  # left stone frame post
    c.vline(5, 11, 16, fg[4])
    c.vline(10, 11, 16, fg[2]) # right shaded stone post
    c.vline(11, 11, 16, fg[1])
    # Hollow dark unlit firebox cavity (x=6..9, y=12..15)
    c.rect(6, 12, 9, 15, kr[0])
    c.pts([(6, 12), (9, 12)], ib[1])
    # Cracked weathered stone lattice bar inside dark window
    c.pts([(7, 13), (8, 14)], fg[2])
    c.hline(5, 10, 16, fg[4])

    # 4. Middle Carved Lotus Shelf (Chudai, x=2..13, y=17..19)
    c.hline(2, 13, 17, fg[5])
    c.pts([(2, 17), (13, 17)], fg[0])
    c.pts([(10, 17), (11, 17), (12, 17)], fg[3])
    c.hline(3, 12, 18, fg[2])
    c.pts([(4, 18), (6, 18), (8, 18)], fg[4])  # carved lotus petals
    c.hline(4, 11, 19, fg[0])
    # Moss tuft on shelf corner
    c.pts([(3, 17), (4, 17), (3, 18)], ms[3])
    c.p(3, 17, ms[4])

    # 5. Weathered Cracked Cylindrical Shaft (Sao, x=5..10, y=20..25)
    c.vline(4, 20, 25, fg[0])
    c.vline(5, 20, 25, fg[4])
    c.vline(6, 20, 25, fg[5])  # cylindrical highlight
    c.vline(7, 20, 25, fg[3])
    c.vline(8, 20, 25, fg[3])
    c.vline(9, 20, 25, fg[2])
    c.vline(10, 20, 25, fg[1])
    c.vline(11, 20, 25, fg[0])
    # Diagonal stone fracture crack & creeping moss on pillar
    c.pts([(6, 21), (7, 22), (8, 22), (8, 23)], fg[0])
    c.pts([(5, 24), (6, 24), (5, 25), (6, 25), (7, 25)], ms[2])
    c.p(5, 24, ms[3])

    # 6. 3/4 Stepped Stone Base Plinth (Kiso, x=2..13, y=26..29) + Base Ferns
    c.hline(3, 12, 26, fg[5])  # visible 3/4 top ledge
    c.pts([(2, 26), (13, 26)], fg[0])
    c.hline(2, 13, 27, fg[4])
    c.pts([(10, 27), (11, 27), (12, 27)], fg[2])
    c.rect(2, 28, 13, 28, fg[3])
    c.pts([(10, 28), (11, 28), (12, 28)], fg[1])
    c.vline(1, 27, 29, fg[0])
    c.vline(14, 27, 29, fg[0])
    c.hline(2, 13, 29, fg[0])

    # Tiny woodland moss & fern fronds at stone base
    c.pts([(2, 27), (3, 27), (2, 28), (3, 28), (4, 28)], ms[3])
    c.pts([(1, 28), (2, 27)], fl[4])
    c.pts([(11, 28), (12, 28), (13, 29)], ms[2])
    c.p(12, 27, fl[3])

    c.save("jp-j03-lantern-stone-old")


# ---------------------------------------------------------------------------
# 8. jp-j03-lantern-stone-lit (16x32, 1x2, Class C) — Glowing night candlelight stone lantern
# ---------------------------------------------------------------------------

def gen_lantern_stone_lit() -> None:
    c = Canvas(16, 32)
    ib = R["ibushi"]
    st = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    ms = R["moss"]
    kr = R["kuro"]

    # Ground cast shadow
    c.rect(3, 29, 14, 30, kr[1])
    c.hline(4, 13, 31, kr[1])

    # 1. Carved Lotus Finial (Hoju, x=6..9, y=1..3)
    c.pts([(7, 1), (8, 1), (6, 2), (9, 2), (6, 3), (9, 3)], ib[0])
    c.p(7, 2, ib[7])
    c.p(8, 2, ib[5])
    c.pts([(7, 3), (8, 3)], ib[4])

    # 2. Crisp Granite 3/4 Pagoda Roof Cap (Kasa, x=1..14, y=4..10)
    c.hline(5, 10, 4, ib[0])
    c.hline(4, 11, 5, ib[5])
    c.hline(3, 12, 6, ib[5])
    c.hline(2, 13, 7, ib[4])
    c.hline(1, 14, 8, ib[4])
    # Cool moonlight / top-left highlights on upper roof slope
    c.pts([(5, 5), (6, 5), (7, 5), (4, 6), (5, 6), (6, 6), (3, 7), (4, 7), (5, 7), (2, 8), (3, 8)], ib[6])
    c.pts([(5, 5), (4, 6), (3, 7)], ib[7])
    # Shaded right slope
    c.pts([(10, 5), (10, 6), (11, 6), (11, 7), (12, 7), (11, 8), (12, 8), (13, 8)], ib[2])
    # Hip ridge lines
    c.pts([(8, 5), (8, 6), (8, 7), (8, 8)], ib[3])
    # Upturned warabite corner scroll tips & roof outline
    c.pts([(4, 5), (3, 6), (2, 7), (1, 7), (0, 8), (1, 9)], ib[0])
    c.pts([(11, 5), (12, 6), (13, 7), (14, 7), (15, 8), (14, 9)], ib[0])
    c.p(1, 8, ib[7])
    c.p(14, 8, ib[4])
    # Front eave lip (y=9) + Warm Amber Under-Eave Bounce Light (y=10)!
    c.hline(2, 13, 9, ib[6])
    c.pts([(6, 9), (7, 9), (8, 9), (9, 9)], st[6])  # warm eave edge catchlight
    c.hline(3, 12, 10, ib[1])
    c.hline(5, 10, 10, og[1])                        # warm candlelight bounce under roof!
    c.pts([(7, 10), (8, 10)], og[2])

    # 3. Radiant Glowing Candlelight Firebox (Hibukuro, x=4..11, y=11..16)
    c.vline(3, 11, 16, ib[0])
    c.vline(12, 11, 16, ib[0])
    # Stone corner pillars warmed by inner flame
    c.vline(4, 11, 16, st[4])
    c.vline(11, 11, 16, st[2])
    c.hline(4, 11, 11, st[4])
    c.hline(4, 11, 16, cr[3])
    # Glowing carved window (x=5..10, y=12..15)
    c.rect(5, 12, 10, 15, og[4])
    c.rect(6, 12, 9, 15, yl[4])
    # Bright flickering candle flame core!
    c.pts([(7, 12), (8, 12), (7, 13), (8, 13), (7, 14), (8, 14)], yl[5])
    c.pts([(7, 13), (8, 14)], cr[6])
    c.pts([(7, 15), (8, 15)], og[3])  # candle base / holder silhouette
    # Warm amber rim edges inside window frame
    c.vline(5, 12, 15, og[3])
    c.vline(10, 12, 15, og[3])

    # 4. Middle Carved Lotus Shelf Catching Warm Golden Spill (Chudai, x=2..13, y=17..19)
    c.hline(2, 13, 17, ib[6])
    c.hline(5, 10, 17, cr[4])   # golden spill light on top shelf!
    c.pts([(7, 17), (8, 17)], yl[4])
    c.pts([(2, 17), (13, 17)], ib[0])
    c.hline(3, 12, 18, ib[3])
    c.pts([(4, 18), (6, 18), (8, 18), (10, 18)], st[4])  # warm-tinted lotus petals
    c.hline(4, 11, 19, ib[0])

    # 5. Cylindrical Granite Shaft (Sao, x=5..10, y=20..25)
    c.vline(4, 20, 25, ib[0])
    c.vline(5, 20, 25, ib[4])
    c.vline(6, 20, 25, ib[6])
    c.vline(7, 20, 25, ib[5])
    c.vline(8, 20, 25, ib[4])
    c.vline(9, 20, 25, ib[2])
    c.vline(10, 20, 25, ib[1])
    c.vline(11, 20, 25, ib[0])
    # Central carved collar ring (y=22)
    c.hline(5, 9, 22, ib[5])
    c.p(6, 22, ib[7])

    # 6. Stepped 3/4 Stone Base Plinth (Kiso, x=2..13, y=26..29)
    c.hline(3, 12, 26, ib[6])
    c.pts([(6, 26), (7, 26), (8, 26)], st[5])  # faint warm downlight on base step
    c.pts([(2, 26), (13, 26)], ib[0])
    c.hline(2, 13, 27, ib[5])
    c.pts([(10, 27), (11, 27), (12, 27)], ib[3])
    c.hline(2, 13, 28, ib[3])
    c.pts([(3, 28), (4, 28), (5, 28)], ib[4])
    c.vline(1, 27, 29, ib[0])
    c.vline(14, 27, 29, ib[0])
    c.hline(2, 13, 29, ib[0])
    # Subtle tidy corner moss pixel
    c.pts([(2, 28), (3, 28)], ms[2])

    c.save("jp-j03-lantern-stone-lit")


# ---------------------------------------------------------------------------
# 9. jp-j03-lantern-yukimi-sn (32x32, 2x2, Class C) — Snow-capped 3-legged Yukimi-doro lantern
# ---------------------------------------------------------------------------

def gen_lantern_yukimi_sn() -> None:
    c = Canvas(32, 32)
    ib = R["ibushi"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    kr = R["kuro"]

    # Ground opaque shadow under tripod arch + small snow patches around feet
    c.rect(9, 28, 23, 29, kr[1])
    c.hline(11, 22, 30, kr[1])

    # --- 1. Finial & Broad Pillowy Snow-Capped 3/4 Umbrella Roof (x=2..29, y=2..13) ---
    # Carved stone Hoju finial peeking out of snow crown (x=14..17, y=1..4)
    c.pts([(15, 1), (16, 1)], cw[1])
    c.pts([(14, 2), (17, 2)], cw[0])
    c.pts([(15, 2), (16, 2)], wh[6])  # snow tuft atop finial!
    c.pts([(14, 3), (17, 3)], ib[1])
    c.p(15, 3, ib[5])
    c.p(16, 3, ib[3])

    # Broad 28px hexagonal/round umbrella snow blanket in 3/4 top-down perspective (y=4..12)
    snow_spans = [
        (4, 11, 20),
        (5, 8, 23),
        (6, 6, 25),
        (7, 4, 27),
        (8, 3, 28),
        (9, 2, 29),
        (10, 2, 29),
        (11, 3, 28),
    ]
    for y, x0, x1 in snow_spans:
        c.hline(x0, x1, y, wh[6])
        # Gentle cool blue-white snow shadow on right third of dome
        split = x0 + int((x1 - x0) * 0.65)
        c.hline(split, x1, y, cw[4])
        if x1 - split >= 3:
            c.hline(x1 - 2, x1, y, cw[3])
        # Crisp cool-slate outer snow contour (never pure black!)
        c.p(x0 - 1, y, cw[1])
        c.p(x1 + 1, y, cw[0])
    c.hline(11, 13, 3, cw[1])
    c.hline(18, 20, 3, cw[1])

    # Pure crisp snow highlight ridge on upper-left dome
    c.pts([(10, 5), (11, 5), (12, 5), (8, 6), (9, 6), (10, 6), (6, 7), (7, 7), (8, 7), (5, 8), (6, 8)], wh[6])
    # Subtle hexagonal snow rib hints
    c.pts([(18, 6), (19, 7), (20, 8), (21, 9)], cw[4])
    c.pts([(11, 8), (10, 9), (9, 10)], cw[5])

    # Scalloped fluffy snow overhang lip at front of umbrella (y=11..12) + exposed granite eave (y=12..13)
    c.hline(3, 28, 11, cw[4])
    c.pts([(5, 11), (6, 11), (7, 11), (10, 11), (11, 11), (14, 11), (15, 11), (16, 11), (19, 11), (20, 11)], wh[6])
    # Scalloped snow drips overhanging granite eave at y=12
    c.hline(3, 28, 12, ib[4])  # carved granite umbrella rim underneath snow!
    c.pts([(2, 11), (2, 12), (29, 11), (29, 12)], ib[1])
    c.pts([(4, 12), (5, 12), (6, 12), (10, 12), (11, 12), (15, 12), (16, 12), (21, 12), (22, 12), (26, 12)], cw[3])
    c.pts([(5, 12), (15, 12)], wh[5])
    # Upturned granite scroll corners peeking at extreme left & right (x=1..2, 29..30, y=10..12)
    c.pts([(1, 10), (1, 11)], ib[5])
    c.pts([(0, 10), (0, 11), (1, 9)], ib[1])
    c.pts([(30, 10), (30, 11)], ib[3])
    c.pts([(31, 10), (31, 11), (30, 9)], ib[1])

    # Under-eave shadow & warm amber firebox ceiling bounce (y=13, x=5..26)
    c.hline(4, 27, 13, ib[1])
    c.hline(10, 21, 13, og[1])
    c.hline(13, 18, 13, og[2])

    # --- 2. Hexagonal Glowing Amber Firebox (Hibukuro, x=9..22, y=14..20) ---
    c.rect(9, 14, 22, 20, ib[3])
    c.vline(8, 14, 20, ib[0])
    c.vline(23, 14, 20, ib[0])
    # Stone corner & center hexagonal mullions warmed by lantern glow
    c.vline(9, 14, 20, st[5])
    c.vline(15, 14, 20, st[3])  # center hexagonal pillar
    c.vline(16, 14, 20, st[2])
    c.vline(22, 14, 20, ib[2])
    c.hline(9, 22, 14, st[4])
    c.hline(9, 22, 20, cr[3])

    # Left & Right angled glowing paper/carved firebox windows!
    # Left facet window (x=10..14, y=15..19)
    c.rect(10, 15, 14, 19, og[4])
    c.rect(11, 15, 13, 18, yl[4])
    c.pts([(12, 16), (12, 17), (13, 16), (13, 17)], yl[5])
    c.p(12, 16, cr[6])
    # Carved crescent moon /lattice bar accent on left facet
    c.p(10, 17, st[3])

    # Right facet window (x=17..21, y=15..19)
    c.rect(17, 15, 21, 19, og[3])
    c.rect(18, 15, 20, 18, yl[4])
    c.pts([(18, 16), (19, 16), (18, 17)], yl[5])
    c.p(21, 17, st[2])

    # --- 3. Broad Carved Saucer Tray (Chudai, x=7..24, y=21..23) ---
    c.hline(7, 24, 21, ib[6])
    c.hline(11, 20, 21, cr[4])  # warm amber light spill in center
    c.pts([(7, 21), (8, 21)], wh[6])   # tiny snow dusting on outer tray edges!
    c.pts([(23, 21), (24, 21)], cw[4])
    c.pts([(6, 21), (25, 21)], ib[0])
    c.hline(8, 23, 22, ib[3])
    c.pts([(9, 22), (12, 22), (15, 22), (18, 22)], ib[5])
    c.hline(9, 22, 23, ib[1])

    # --- 4. Three Curved Stone Legs (Class C 3/4 Depth Offset! y=23..30) ---
    # Rear-center leg (higher y=23..27 & darker ib[1..2] for true 3/4 spatial depth!)
    c.rect(15, 24, 16, 27, ib[2])
    c.vline(14, 24, 27, ib[0])
    c.vline(17, 24, 27, ib[0])
    c.hline(14, 17, 27, ib[0])

    # Front-left curved stone leg (x=6..11, y=23..29 — arched outward, lit top-left!)
    c.pts([(9, 23), (10, 23), (8, 24), (9, 24), (7, 25), (8, 25), (6, 26), (7, 26),
           (6, 27), (7, 27), (6, 28), (7, 28)], ib[6])
    c.pts([(10, 24), (9, 25), (8, 26), (8, 27), (8, 28)], ib[4])
    # Outer & inner leg outlines
    c.pts([(8, 23), (7, 24), (6, 25), (5, 26), (5, 27), (5, 28), (5, 29)], ib[0])
    c.pts([(11, 24), (10, 25), (9, 26), (9, 27), (9, 28), (9, 29)], ib[1])
    # Snow drift nestled around front-left foot (y=28..29)
    c.pts([(5, 29), (6, 29), (7, 29), (8, 29)], wh[6])
    c.p(9, 29, cw[3])
    c.hline(5, 9, 30, cw[1])

    # Front-right curved stone leg (x=20..25, y=23..29 — arched outward right)
    c.pts([(21, 23), (22, 23), (22, 24), (23, 24), (23, 25), (24, 25), (24, 26),
           (24, 27), (24, 28)], ib[4])
    c.pts([(25, 26), (25, 27), (25, 28)], ib[3])
    c.pts([(21, 24), (22, 25), (23, 26), (23, 27), (23, 28)], ib[5])
    # Outlines
    c.pts([(23, 23), (24, 24), (25, 25), (26, 26), (26, 27), (26, 28), (26, 29)], ib[0])
    c.pts([(20, 24), (21, 25), (22, 26), (22, 27), (22, 28), (22, 29)], ib[1])
    # Snow drift around front-right foot
    c.pts([(23, 29), (24, 29), (25, 29)], cw[4])
    c.p(23, 29, wh[5])
    c.hline(22, 26, 30, cw[0])

    c.save("jp-j03-lantern-yukimi-sn")


# ---------------------------------------------------------------------------
# 10. jp-j03-lantern-kasuga-lg (32x48, 2x3, Class C) — Grand Kasuga stone lantern
# ---------------------------------------------------------------------------

def gen_lantern_kasuga_lg() -> None:
    c = Canvas(32, 48)
    ib = R["ibushi"]
    st = R["stone"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    ms = R["moss"]
    kr = R["kuro"]

    # Ground opaque cast shadow (y=44..47)
    c.rect(6, 45, 29, 46, kr[1])
    c.hline(7, 28, 47, kr[1])

    # --- 1. Ornate Tiered Hoju Finial & Ukebana Lotus Cup (x=13..18, y=1..6) ---
    c.pts([(15, 1), (16, 1)], ib[0])
    c.pts([(14, 2), (17, 2), (13, 3), (18, 3), (13, 4), (18, 4), (14, 5), (17, 5), (13, 6), (18, 6)], ib[0])
    c.pts([(15, 2), (14, 3), (15, 3), (14, 4)], ib[7])
    c.pts([(16, 2), (16, 3), (15, 4), (16, 4)], ib[5])
    c.pts([(17, 3), (17, 4)], ib[3])
    c.pts([(15, 5), (16, 5)], ib[3])        # narrow finial neck
    c.pts([(14, 6), (15, 6)], ib[6])        # ukebana lotus ring
    c.pts([(16, 6), (17, 6)], ib[4])

    # --- 2. Grand Sweeping Hexagonal Curved Roof (Kasa, x=2..29, y=7..16) ---
    roof_rows = [
        (7, 11, 20),
        (8, 9, 22),
        (9, 8, 23),
        (10, 6, 25),
        (11, 5, 26),
        (12, 4, 27),
        (13, 3, 28),
        (14, 2, 29),
    ]
    for y, x0, x1 in roof_rows:
        # Three visible hexagonal roof facets: bright left facet, mid front facet, shaded right facet
        w_span = x1 - x0 + 1
        f1 = x0 + w_span // 3
        f2 = x0 + (w_span * 2) // 3
        c.hline(x0, f1, y, ib[6])
        c.hline(f1 + 1, f2, y, ib[4])
        c.hline(f2 + 1, x1, y, ib[2])
        # Raised stone hip ridges between hexagonal facets!
        c.p(f1, y, ib[7])
        c.p(f2, y, ib[5])
        c.p(x0 - 1, y, ib[0])
        c.p(x1 + 1, y, ib[0])

    # Signature upturned Warabite corner scrolls at left, center-hips, and right!
    # Left upturned scroll (x=1..3, y=12..14)
    c.pts([(1, 12), (2, 12), (1, 13), (2, 13)], ib[6])
    c.p(1, 12, ib[7])
    c.pts([(0, 12), (0, 13), (1, 14)], ib[0])
    # Right upturned scroll (x=28..30, y=12..14)
    c.pts([(29, 12), (30, 12), (29, 13), (30, 13)], ib[3])
    c.p(30, 12, ib[5])
    c.pts([(31, 12), (31, 13), (30, 14)], ib[0])
    # Front hip scroll bosses at y=14..15 (x=9..10 and x=21..22)
    c.pts([(9, 14), (10, 14)], ib[7])
    c.pts([(21, 14), (22, 14)], ib[5])

    # Crisp hexagonal front eave molding (y=15) + warm golden under-eave bounce (y=16)
    c.hline(3, 28, 15, ib[5])
    c.hline(4, 15, 15, ib[7])
    c.hline(10, 21, 15, st[6])  # warm catchlight above firebox
    c.pts([(2, 15), (29, 15)], ib[0])
    c.hline(5, 26, 16, ib[1])
    c.hline(9, 22, 16, og[1])
    c.hline(12, 19, 16, og[2])
    c.pts([(4, 16), (27, 16)], ib[0])

    # --- 3. Ornate Hexagonal Shoji Paper-Screen Firebox (Hibukuro, x=7..24, y=17..25) ---
    c.rect(8, 17, 23, 25, ib[3])
    c.vline(7, 17, 25, ib[0])
    c.vline(24, 17, 25, ib[0])

    # Four visible hexagonal granite corner columns (x=8, x=12, x=19, x=23)
    c.vline(8, 17, 25, st[5])
    c.vline(12, 17, 25, st[4])
    c.vline(19, 17, 25, st[3])
    c.vline(23, 17, 25, ib[2])
    c.hline(8, 23, 17, st[4])

    # Three glowing golden Shoji paper-screen windows (y=18..23):
    # Left angled window (x=9..11, y=18..23)
    c.rect(9, 18, 11, 23, og[4])
    c.vline(10, 18, 22, yl[4])
    c.pts([(10, 19), (10, 20)], yl[5])
    c.hline(9, 11, 20, og[2])  # delicate wooden shoji crossbar

    # Central main front window (x=13..18, y=18..23)
    c.rect(13, 18, 18, 23, yl[4])
    c.rect(14, 19, 17, 22, yl[5])
    c.pts([(15, 20), (16, 20), (15, 21), (16, 21)], cr[6])  # radiant inner flame glow
    c.hline(13, 18, 18, og[4])
    c.hline(13, 18, 23, og[4])
    # Fine shoji lattice grid muntins
    c.hline(13, 18, 20, og[3])
    c.vline(15, 18, 19, og[3])
    c.vline(15, 22, 23, og[3])

    # Right angled window (x=20..22, y=18..23)
    c.rect(20, 18, 22, 23, og[3])
    c.vline(21, 18, 22, og[4])
    c.pts([(21, 19), (21, 20)], yl[4])
    c.hline(20, 22, 20, og[2])

    # Carved bottom relief frieze band (Kasuga sacred deer/cloud relief, y=24..25)
    c.hline(8, 23, 24, st[5])
    c.hline(8, 23, 25, ib[3])
    c.pts([(10, 24), (14, 24), (17, 24), (21, 24)], ib[2])
    c.pts([(15, 24), (16, 24)], cr[4])

    # --- 4. Projecting Carved Lotus Middle Platform (Chudai, x=5..26, y=26..29) ---
    c.hline(6, 25, 26, ib[6])
    c.hline(10, 21, 26, cr[4])  # warm golden light spill from firebox above!
    c.hline(13, 18, 26, yl[4])
    c.pts([(5, 26), (26, 26)], ib[0])
    # Rim & carved lotus-petal underside (y=27..29)
    c.hline(6, 25, 27, ib[5])
    c.hline(19, 25, 27, ib[3])
    c.pts([(5, 27), (26, 27)], ib[0])
    c.hline(7, 24, 28, ib[3])
    for lx in (8, 11, 14, 17, 20, 23):
        c.p(lx, 28, ib[5] if lx < 18 else ib[4])
        c.p(lx + 1, 28, ib[2])
    c.pts([(6, 28), (25, 28)], ib[0])
    c.hline(9, 22, 29, ib[1])
    c.pts([(8, 29), (23, 29)], ib[0])

    # --- 5. Tall Cylindrical Granite Pillar Shaft (Sao, x=11..20, y=30..39) ---
    for y in range(30, 40):
        c.p(10, y, ib[0])
        c.p(11, y, ib[3])
        c.p(12, y, ib[5])
        c.p(13, y, ib[6])  # smooth cylindrical highlight column
        c.p(14, y, ib[6])
        c.p(15, y, ib[5])
        c.p(16, y, ib[4])
        c.p(17, y, ib[4])
        c.p(18, y, ib[3])
        c.p(19, y, ib[2])
        c.p(20, y, ib[1])
        c.p(21, y, ib[0])

    # Classic raised central ring band (Fushi) at y=34..35
    c.hline(11, 20, 34, ib[6])
    c.pts([(13, 34), (14, 34), (15, 34)], ib[7])
    c.pts([(19, 34), (20, 34)], ib[3])
    c.pts([(10, 34), (21, 34)], ib[0])
    c.hline(11, 20, 35, ib[3])
    c.pts([(13, 35), (14, 35)], ib[5])
    c.pts([(10, 35), (21, 35)], ib[0])
    # Top shadow under chudai
    c.hline(11, 20, 30, ib[2])

    # --- 6. Grand Two-Tier Hexagonal Lotus Base Pedestal (Kiso, x=4..27, y=40..46) ---
    # Upper carved lotus drum (Kaeshibana, x=7..24, y=40..42)
    c.hline(8, 23, 40, ib[6])
    c.hline(9, 17, 40, ib[7])
    c.pts([(7, 40), (24, 40)], ib[0])
    c.hline(7, 24, 41, ib[4])
    for lx in (8, 11, 14, 17, 20):
        c.pts([(lx, 41), (lx + 1, 41)], ib[6] if lx < 17 else ib[4])
        c.p(lx + 2, 41, ib[2])
    c.pts([(6, 41), (25, 41)], ib[0])
    c.hline(7, 24, 42, ib[2])
    c.pts([(6, 42), (25, 42)], ib[0])

    # Lower broad 3/4 stepped foundation plinth (x=4..27, y=43..46)
    c.hline(4, 27, 43, ib[6])       # visible 3/4 top ledge
    c.hline(5, 19, 43, ib[7])
    c.pts([(3, 43), (28, 43)], ib[0])
    c.vline(3, 44, 46, ib[0])
    c.vline(28, 44, 46, ib[0])

    c.rect(4, 44, 27, 45, ib[4])
    c.rect(5, 44, 15, 45, ib[5])    # left-front lit facet
    c.rect(20, 44, 27, 45, ib[2])   # right-front shaded facet
    # Hexagonal facet joints
    c.vline(10, 44, 45, ib[3])
    c.vline(20, 44, 45, ib[1])
    c.hline(4, 27, 46, ib[0])

    # Subtle shrine moss accents at base corners
    c.pts([(4, 45), (5, 45), (6, 45)], ms[2])
    c.p(5, 44, ms[3])
    c.pts([(25, 45), (26, 45)], ms[1])

    c.save("jp-j03-lantern-kasuga-lg")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet (preview_4x.png)
# ---------------------------------------------------------------------------

ITEMS = [
    ("jp-j03-komainu-left", "1. komainu-left", "2x2 (32x32px) | Class C"),
    ("jp-j03-komainu-right", "2. komainu-right", "2x2 (32x32px) | Class C"),
    ("jp-j03-komainu-mossy", "3. komainu-mossy", "2x2 (32x32px) | Class C"),
    ("jp-j03-inari-fox-left", "4. inari-fox-left", "2x2 (32x32px) | Class C"),
    ("jp-j03-inari-fox-right", "5. inari-fox-right", "2x2 (32x32px) | Class C"),
    ("jp-j03-inari-mini-shrine", "6. inari-mini-shrine", "2x2 (32x32px) | Class A"),
    ("jp-j03-lantern-stone-old", "7. lantern-stone-old", "1x2 (16x32px) | Class C"),
    ("jp-j03-lantern-stone-lit", "8. lantern-stone-lit", "1x2 (16x32px) | Class C"),
    ("jp-j03-lantern-yukimi-sn", "9. lantern-yukimi-sn", "2x2 (32x32px) | Class C"),
    ("jp-j03-lantern-kasuga-lg", "10. lantern-kasuga-lg", "2x3 (32x48px) | Class C"),
]


def build_preview_4x() -> Path:
    cols = 5
    rows = 2
    card_w = 270
    card_h = 264
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 10
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 10

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b04 - 4x Nearest-Neighbor QA Contact Sheet (fable-city locked)",
        fill=(218, 224, 234, 255),
        font=font,
    )

    g_light = (68, 98, 66, 255)
    g_dark = (56, 84, 55, 255)
    grid_line = (46, 70, 46, 255)

    for idx, (item_id, label, meta) in enumerate(ITEMS):
        r = idx // cols
        col = idx % cols
        cx = pad + col * (card_w + 10)
        cy = header_h + r * (card_h + 10)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(34, 39, 49, 255), outline=(66, 74, 88, 255))

        sp = Image.open(PIECES_DIR / f"{item_id}.png").convert("RGBA")
        sw, sh = sp.size

        # 1x thumbnail box in top-right corner of card
        tx = cx + card_w - sw - 14
        ty = cy + 8
        bg_1x = Image.new("RGBA", (sw + 6, sh + 6), g_dark)
        bg_1x.alpha_composite(sp, (3, 3))
        sheet.alpha_composite(bg_1x, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sw + 6, ty + sh + 6], outline=(112, 124, 138, 255))

        # 4x scaled sprite over 16px tile checkerboard backdrop
        up_w, up_h = sw * 4, sh * 4
        bx = cx + (card_w - up_w) // 2
        by = cy + 20 + (196 - up_h) // 2

        backdrop = Image.new("RGBA", (up_w, up_h), g_dark)
        bdraw = ImageDraw.Draw(backdrop)
        for ty_i in range(0, up_h, 32):
            for tx_i in range(0, up_w, 32):
                fill_c = g_light if ((tx_i // 32) + (ty_i // 32)) % 2 == 0 else g_dark
                bdraw.rectangle([tx_i, ty_i, tx_i + 31, ty_i + 31], fill=fill_c)
        for gx in range(0, up_w, 64):
            bdraw.line([(gx, 0), (gx, up_h - 1)], fill=grid_line)
        for gy in range(0, up_h, 64):
            bdraw.line([(0, gy), (up_w - 1, gy)], fill=grid_line)

        up_sp = sp.resize((up_w, up_h), resample=Image.Resampling.NEAREST)
        backdrop.alpha_composite(up_sp, (0, 0))
        sheet.alpha_composite(backdrop, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + up_w, by + up_h], outline=(118, 136, 112, 255))

        # Footer text
        draw.text((cx + 10, cy + card_h - 36), label, fill=(238, 242, 248, 255), font=font)
        draw.text((cx + 10, cy + card_h - 20), meta, fill=(154, 164, 178, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    gen_komainu_left()
    gen_komainu_right()
    gen_komainu_mossy()
    gen_inari_fox_left()
    gen_inari_fox_right()
    gen_inari_mini_shrine()
    gen_lantern_stone_old()
    gen_lantern_stone_lit()
    gen_lantern_yukimi_sn()
    gen_lantern_kasuga_lg()
    preview = build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet {preview}")


if __name__ == "__main__":
    main()
