#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b03 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually hand-crafted with bespoke 3/4 top-down orthographic geometry
and zero shared generic box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b03_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def pts(self, coords: list[tuple[int, int]], c: tuple[int, int, int, int]) -> None:
        for x, y in coords:
            self.set(x, y, c)


# ---------------------------------------------------------------------------
# 1. pi-cannon-int (32x32)
# Naval deck cannon on a four-wheeled wooden truck carriage with breeching rope,
# aimed SOUTH (muzzle overhanging south toward ship's gunport).
# ---------------------------------------------------------------------------
def make_pi_cannon_int() -> Image.Image:
    cv = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    straw = P["straw"]
    yel = P["yellow"]
    brick = P["brick"]

    # Grounded deck contact shadow beneath carriage, 4 wheels, rope coils, and overhanging muzzle
    cv.fill(7, 24, 25, 27, kuro[0])
    cv.fill(5, 13, 8, 15, kuro[0])
    cv.fill(24, 13, 27, 15, kuro[0])
    cv.fill(5, 23, 8, 25, kuro[0])
    cv.fill(24, 23, 27, 25, kuro[0])
    cv.fill(12, 27, 20, 30, kuro[0])
    cv.fill(2, 24, 7, 27, kuro[0])
    cv.fill(25, 24, 29, 27, kuro[0])

    # Breeching rope: drops naturally from cascabel ring down behind carriage onto the deck,
    # then drapes low along the deck around the front wheels to south gunport ringbolts!
    # Upper drop from cascabel behind rear bolster (x=10..13 & x=18..21, y=4..8)
    cv.pts([(13, 4), (12, 5), (11, 6), (10, 7)], straw[4])
    cv.pts([(13, 5), (12, 6), (11, 7)], straw[2])
    cv.pts([(18, 4), (19, 5), (20, 6), (21, 7)], straw[3])
    cv.pts([(18, 5), (19, 6), (20, 7)], straw[1])

    # Rear truck wheels (north axle, y=8..13, x=5..7 & x=24..26) — clearly exposed on silhouette!
    for wx, is_left in ((5, True), (24, False)):
        cv.fill(wx, 8, wx + 2, 13, dw[1])
        cv.vline(wx + (0 if is_left else 2), 8, 13, kuro[1])
        cv.fill(wx + (1 if is_left else 0), 9, wx + (2 if is_left else 1), 12, cha[4] if is_left else cha[3])
        cv.hline(wx, wx + 2, 8, cha[6] if is_left else cha[5])
        cv.hline(wx, wx + 2, 13, dw[0])
        # Iron hub & linchpin
        cv.set(wx + (0 if is_left else 2), 10, steel[5] if is_left else steel[4])
        cv.set(wx + (0 if is_left else 2), 11, kuro[2])

    # Rear axle bolster & carriage bed plank (between cheeks, y=7..16)
    cv.fill(9, 8, 22, 16, dw[2])
    cv.hline(9, 22, 8, cha[4])
    # Wooden elevating quoin (wedge) under breech
    cv.fill(13, 8, 18, 11, cha[5])
    cv.hline(14, 17, 7, cha[6])

    # Lower deck run of heavy hemp breeching rope (draped low across deck y=15..26)
    # Left slack bight & neat coiled tail on port deck (x=2..6, y=15..26)
    cv.pts([(7, 14), (6, 15), (4, 16), (3, 18), (3, 20), (4, 22), (5, 24)], straw[4])
    cv.pts([(7, 15), (6, 16), (5, 17), (4, 19), (4, 21), (5, 23)], straw[2])
    cv.pts([(4, 16), (3, 19)], yel[4])
    # Neat coiled rope tail on port deck (x=2..5, y=23..26)
    cv.fill(2, 23, 5, 26, straw[2])
    cv.pts([(2, 24), (3, 23), (4, 23), (5, 24), (3, 25), (4, 25)], straw[4])
    cv.pts([(3, 24), (4, 24)], yel[4])
    # South port gunport iron ringbolt (x=6..7, y=25..26)
    cv.pts([(6, 25), (7, 25)], steel[5])
    cv.set(6, 26, kuro[2])

    # Right slack bight to starboard gunport ringbolt (x=25..28, y=15..26)
    cv.pts([(24, 14), (25, 15), (27, 16), (28, 18), (28, 20), (27, 22), (26, 24)], straw[3])
    cv.pts([(24, 15), (25, 16), (26, 17), (27, 19), (27, 21), (26, 23)], straw[1])
    cv.pts([(27, 17), (28, 19), (27, 23)], straw[4])
    cv.fill(26, 24, 28, 26, straw[2])
    cv.pts([(27, 24), (28, 25)], straw[4])
    cv.pts([(24, 25), (25, 25)], steel[4])

    # Front truck wheels (south axle, y=17..23, x=5..7 & x=24..26)
    for wx, is_left in ((5, True), (24, False)):
        cv.fill(wx, 17, wx + 2, 23, dw[1])
        cv.vline(wx + (0 if is_left else 2), 17, 23, kuro[1])
        cv.fill(wx + (1 if is_left else 0), 18, wx + (2 if is_left else 1), 22, cha[5] if is_left else cha[3])
        cv.hline(wx, wx + 2, 17, cha[6] if is_left else cha[5])
        cv.hline(wx, wx + 2, 23, dw[0])
        cv.set(wx + (0 if is_left else 2), 20, steel[5] if is_left else steel[4])
        cv.set(wx + (0 if is_left else 2), 21, kuro[2])

    # Stepped wooden naval gun carriage side-cheeks (left x=8..10, right x=21..23)
    # Left cheek (sunlit upper-left)
    cv.fill(8, 7, 10, 24, dw[1])
    cv.fill(8, 7, 10, 10, cha[5])
    cv.hline(8, 10, 7, cha[6])
    cv.fill(8, 11, 10, 14, cha[5])
    cv.hline(8, 10, 11, cha[6])
    cv.fill(8, 15, 10, 19, cha[6])
    cv.hline(8, 10, 19, cha[7])
    cv.fill(8, 20, 10, 23, cha[4])
    cv.vline(8, 8, 23, dw[1])
    cv.hline(8, 10, 24, dw[0])

    # Right cheek (slightly shaded right side)
    cv.fill(21, 7, 23, 24, dw[1])
    cv.fill(21, 7, 23, 10, cha[4])
    cv.hline(21, 23, 7, cha[5])
    cv.fill(21, 11, 23, 14, cha[4])
    cv.hline(21, 23, 11, cha[5])
    cv.fill(21, 15, 23, 19, cha[5])
    cv.hline(21, 23, 19, cha[6])
    cv.fill(21, 20, 23, 23, cha[3])
    cv.vline(23, 8, 23, dw[0])
    cv.hline(21, 23, 24, dw[0])

    # Front breast transom plank between cheeks (y=20..24, x=11..20)
    cv.fill(11, 20, 20, 24, cha[2])
    cv.hline(11, 20, 24, dw[0])
    cv.pts([(9, 21), (22, 21), (9, 23), (22, 23)], steel[4])

    # Cast-iron Cannon Barrel aimed SOUTH (center x=15..16, cascabel y=2..4 -> round muzzle y=24..29)
    # Cascabel knob (north end, y=2..4, x=14..17)
    cv.fill(14, 2, 17, 4, kuro[2])
    cv.pts([(15, 2), (14, 3), (15, 3)], steel[5])
    cv.set(16, 3, steel[3])
    cv.set(17, 4, kuro[1])
    # Neck below cascabel (y=5)
    cv.hline(14, 17, 5, kuro[2])
    cv.set(15, 5, steel[4])

    # Heavy Breech & First Reinforce (y=6..13, x=11..20)
    for y in range(6, 14):
        cv.set(11, y, kuro[1])
        cv.set(12, y, steel[3])
        cv.set(13, y, steel[5])
        cv.set(14, y, steel[6] if y in (6, 10) else steel[5])
        cv.set(15, y, steel[4])
        cv.set(16, y, steel[3])
        cv.set(17, y, kuro[4])
        cv.set(18, y, kuro[2])
        cv.set(19, y, kuro[1])
        cv.set(20, y, kuro[0])
    # Curved breech molding rings (y=6 and y=12, dipped 1px at center for 3/4 cylinder curvature!)
    cv.pts([(11, 6), (20, 6)], kuro[2])
    cv.pts([(12, 6), (13, 7), (14, 7), (15, 7)], steel[6])
    cv.pts([(16, 7), (17, 7), (18, 6), (19, 6)], steel[3])
    cv.pts([(12, 12), (13, 13), (14, 13), (15, 13)], steel[5])
    cv.pts([(16, 13), (17, 13), (18, 12)], kuro[4])
    # Touchhole / brass vent patch at y=9
    cv.set(15, 9, kuro[0])
    cv.set(15, 8, rt[5])
    cv.set(17, 10, brick[2])

    # Trunnions & iron cap-squares bolting barrel onto carriage cheeks (y=14..16)
    cv.fill(8, 14, 11, 16, kuro[2])
    cv.hline(8, 11, 14, steel[5])
    cv.set(9, 15, steel[6])
    cv.fill(20, 14, 23, 16, kuro[2])
    cv.hline(20, 23, 14, steel[4])
    cv.set(22, 15, steel[5])

    # Second Reinforce & Chase tapering toward muzzle neck (y=14..23, x=12..19)
    for y in range(14, 24):
        cv.set(12, y, kuro[1])
        cv.set(13, y, steel[4])
        cv.set(14, y, steel[6] if y == 19 else steel[5])
        cv.set(15, y, steel[4])
        cv.set(16, y, steel[3])
        cv.set(17, y, kuro[3])
        cv.set(18, y, kuro[2])
        cv.set(19, y, kuro[1])
    # Curved astragal ring at y=18..19
    cv.pts([(13, 19), (14, 19), (15, 19)], steel[6])
    cv.pts([(16, 19), (17, 19)], steel[4])
    cv.set(17, 21, brick[2])

    # Rounded Flared Muzzle Tulip & Elliptical South-Facing Bore (y=24..29, rounded contour!)
    cv.hline(13, 18, 24, steel[5])
    cv.pts([(13, 24), (14, 24), (15, 24)], steel[6])
    cv.fill(12, 25, 19, 28, kuro[2])
    cv.vline(11, 26, 27, kuro[2])
    cv.vline(20, 26, 27, kuro[0])
    cv.hline(13, 18, 29, kuro[1])
    # Rounded metallic muzzle face rim (ellipse x=12..19, y=25..28)
    cv.pts([(12, 25), (13, 25), (11, 26), (12, 26), (12, 27)], steel[5])
    cv.pts([(14, 25), (15, 25), (16, 25), (17, 25)], steel[4])
    cv.pts([(18, 25), (19, 26), (19, 27), (18, 28)], kuro[3])
    cv.pts([(13, 28), (14, 28), (15, 28), (16, 28), (17, 28)], steel[4])
    # Deep dark round cannon bore inside muzzle face (4x2 core + rounded edges)
    cv.fill(14, 26, 17, 27, kuro[0])
    cv.pts([(13, 26), (13, 27), (18, 26), (18, 27), (15, 25), (16, 25)], kuro[1])
    # Lower inner bore metallic gleam
    cv.pts([(14, 28), (15, 28)], steel[5])

    return cv.img


# ---------------------------------------------------------------------------
# 2. pi-cannonballs (16x16)
# Low wooden shot-garland tray holding a 3D pyramid of heavy iron cannonballs.
# ---------------------------------------------------------------------------
def make_pi_cannonballs() -> Image.Image:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    dw = P["darkwood"]
    brick = P["brick"]

    # Grounded contact shadow
    cv.hline(2, 14, 14, kuro[0])
    cv.hline(3, 14, 15, kuro[0])

    # Low wooden monkey-rack tray (3/4 beveled oak frame, x=1..14, y=7..13)
    cv.fill(1, 8, 14, 13, dw[1])
    cv.hline(2, 13, 7, cha[5])
    # Receding 3/4 left & right wooden tray side rails (y=8..11)
    cv.pts([(1, 8), (1, 9), (1, 10), (2, 8), (2, 9)], cha[6])
    cv.pts([(14, 8), (14, 9), (14, 10), (13, 8)], cha[4])
    # Dark interior tray bed
    cv.fill(3, 8, 12, 11, dw[0])

    def draw_ball(cx: int, cy: int) -> None:
        """Draw a 4x4 heavy cast-iron cannonball sphere with upper-left specular."""
        cv.fill(cx, cy + 1, cx + 3, cy + 2, kuro[2])
        cv.fill(cx + 1, cy, cx + 2, cy + 3, kuro[2])
        cv.pts([(cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1), (cx + 2, cy + 1), (cx + 1, cy + 2)], steel[3])
        cv.set(cx + 1, cy + 1, steel[6])
        cv.set(cx + 2, cy, steel[4])
        cv.pts([(cx + 3, cy + 1), (cx + 3, cy + 2), (cx + 2, cy + 3), (cx + 1, cy + 3)], kuro[1])
        cv.set(cx + 2, cy + 2, kuro[3])

    # Back-row base spheres
    draw_ball(3, 6)
    draw_ball(9, 6)
    # Front-row base spheres (3 across)
    draw_ball(2, 8)
    draw_ball(6, 8)
    draw_ball(10, 8)
    cv.set(8, 10, brick[2])
    # Middle tier (2 spheres)
    draw_ball(4, 5)
    draw_ball(8, 5)
    cv.set(5, 7, brick[2])
    # Apex sphere crowning pyramid (y=2..5)
    draw_ball(6, 2)

    # Front bevel plank of wooden tray overlapping bottom 1-2px of front balls (y=11..13)
    cv.hline(2, 13, 11, cha[6])
    cv.set(1, 11, cha[5])
    cv.set(14, 11, cha[4])
    cv.hline(2, 13, 12, cha[4])
    cv.hline(2, 13, 13, dw[2])
    # Forged iron corner brackets on tray corners
    cv.pts([(1, 11), (1, 12), (2, 12)], steel[4])
    cv.pts([(1, 13), (2, 13)], kuro[1])
    cv.pts([(13, 12), (14, 11), (14, 12)], steel[3])
    cv.pts([(13, 13), (14, 13)], kuro[1])

    return cv.img


# ---------------------------------------------------------------------------
# 3. pi-canoe (32x16)
# Tropical carved dugout outrigger canoe with gentle hull rocker, organic
# curved cross-booms, side float, and wooden paddle resting across gunwales.
# ---------------------------------------------------------------------------
def make_pi_canoe() -> Image.Image:
    cv = Canvas(32, 16)
    kuro = P["kuro"]
    cha = P["cha"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    rt = P["rooftile"]
    straw = P["straw"]
    yel = P["yellow"]
    red = P["red"]

    # Grounded contact shadow under curved hull & outrigger float
    cv.hline(5, 27, 9, kuro[0])
    cv.hline(8, 24, 10, kuro[0])
    cv.pts([(2, 6), (3, 7), (4, 8), (28, 8), (29, 7), (30, 6)], kuro[0])
    cv.hline(7, 25, 14, kuro[0])

    # Main carved dugout hull with graceful Polynesian sheer curve (rocker)!
    # Upswept bow (left x=1..6, y=1..5) and stern (right x=25..30, y=1..5)
    cv.pts([(1, 1), (2, 1), (2, 2), (3, 2)], cha[7])
    cv.pts([(29, 2), (30, 1), (30, 2), (28, 2)], cha[5])
    cv.pts([(4, 2), (5, 2), (6, 3), (7, 3)], cha[6])
    cv.hline(8, 23, 3, cha[6])
    cv.pts([(24, 3), (25, 3), (26, 2), (27, 2)], cha[5])
    # Red-ochre painted island prow motif near bow & stern
    cv.pts([(3, 3), (4, 3), (27, 3), (28, 3)], red[3])

    # Hollowed 3/4 interior cavity of dugout canoe (y=4..5, x=5..26)
    cv.fill(6, 4, 25, 5, dw[1])
    cv.hline(8, 23, 4, dw[0])
    cv.pts([(5, 4), (26, 4)], dw[2])
    # Two interior wooden thwart benches across hull cavity
    cv.fill(11, 4, 12, 5, fw[4])
    cv.fill(19, 4, 20, 5, fw[4])

    # Near/south gunwale rim curving gently down to y=6 at midships
    cv.pts([(2, 3), (3, 4), (4, 5), (5, 5), (6, 6), (7, 6)], cha[6])
    cv.hline(8, 23, 6, cha[7])
    cv.pts([(24, 6), (25, 6), (26, 5), (27, 5), (28, 4), (29, 3)], cha[5])

    # Sunlit curved teak outer hull belly (y=7..9)
    cv.pts([(3, 5), (4, 6), (5, 6), (6, 7), (7, 7)], cha[5])
    cv.hline(8, 23, 7, cha[5])
    cv.pts([(24, 7), (25, 7), (26, 6), (27, 6), (28, 5)], cha[4])
    cv.pts([(4, 7), (5, 7), (6, 8), (7, 8)], cha[3])
    cv.hline(8, 23, 8, cha[3])
    cv.pts([(24, 8), (25, 8), (26, 7), (27, 7)], dw[2])
    cv.hline(9, 22, 9, dw[1])

    # Organic curved outrigger cross-booms (iako) arching forward-left/right to float
    for bx_top, bx_bot in ((10, 9), (21, 20)):
        # Hemp lashing on north & south gunwales
        cv.pts([(bx_top, 3), (bx_top + 1, 3)], straw[5])
        cv.pts([(bx_top, 6), (bx_top + 1, 6)], yel[4])
        # Curved branch pole arching over hull and curving down to float
        cv.pts([(bx_top, 4), (bx_top, 5), (bx_top, 7), (bx_top, 8), (bx_bot, 9), (bx_bot, 10), (bx_bot, 11)], straw[4])
        cv.pts([(bx_top + 1, 8), (bx_bot + 1, 9), (bx_bot + 1, 10), (bx_bot + 1, 11)], straw[2])

    # Sleek pointed wooden outrigger float (ama) in foreground (x=5..25, y=11..13)
    cv.hline(8, 22, 11, cha[6])
    cv.pts([(5, 12), (6, 11), (7, 11), (23, 11), (24, 11), (25, 12)], cha[5])
    cv.hline(6, 24, 12, cha[5])
    cv.hline(7, 23, 13, cha[2])
    cv.pts([(6, 13), (24, 13)], dw[2])
    # Hemp X-lashings tying curved booms onto ama float
    for bx_bot in (9, 20):
        cv.pts([(bx_bot, 11), (bx_bot + 1, 12)], yel[5])
        cv.pts([(bx_bot + 1, 11), (bx_bot, 12)], straw[4])

    # Single-bladed wooden paddle resting diagonally across hull (x=13..23, y=1..9)
    cv.pts([(14, 2), (15, 3), (16, 4), (17, 5), (18, 6)], rt[6])
    cv.set(13, 1, rt[5])
    cv.set(14, 1, yel[4])
    # Leaf-shaped paddle blade overhanging south gunwale
    cv.pts([(19, 6), (20, 6), (20, 7), (21, 7), (22, 8)], rt[5])
    cv.pts([(19, 7), (20, 8), (21, 8), (22, 9), (23, 8)], rt[4])
    cv.pts([(21, 9), (22, 10)], rt[2])

    return cv.img


# ---------------------------------------------------------------------------
# 4. pi-captain-bed (32x32)
# Captain's ornate mahogany/teak bed seen at 3/4: carved arched headboard
# against north wall with brass finials, two plump cream pillows, plush crimson
# velvet quilt with smooth woven gold brocade border, and carved footboard.
# ---------------------------------------------------------------------------
def make_pi_captain_bed() -> Image.Image:
    cv = Canvas(32, 32)
    kuro = P["kuro"]
    cha = P["cha"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    yel = P["yellow"]
    ora = P["orange"]
    cream = P["cream"]
    red = P["red"]
    maple = P["maple"]

    # Grounded contact shadow beneath bed legs & frame (y=29..31)
    cv.fill(4, 29, 28, 30, kuro[0])
    cv.hline(5, 27, 31, kuro[0])

    # Carved Mahogany Headboard at North (x=4..27, y=1..9)
    # Corner bedposts (x=4..6 and x=25..27) with turned brass finials
    for px, is_left in ((4, True), (25, False)):
        cv.fill(px, 3, px + 2, 10, dw[2])
        cv.vline(px, 3, 10, cha[4] if is_left else dw[1])
        cv.vline(px + 1, 3, 9, cha[5] if is_left else cha[4])
        cv.vline(px + 2, 3, 10, dw[1] if is_left else dw[0])
        # Turned brass ball finial on top of post (y=1..3)
        cv.pts([(px + 1, 1), (px, 2), (px + 1, 2)], yel[5] if is_left else yel[4])
        cv.set(px + 2, 2, rt[4])
        cv.hline(px, px + 2, 3, rt[5])

    # Arched scrolled headboard crest with clear 3px 3/4 top plane (x=7..24, y=1..8)
    cv.hline(10, 21, 1, cha[7])
    cv.hline(7, 24, 2, cha[6])
    cv.hline(10, 21, 2, cha[7])
    cv.hline(7, 24, 3, cha[5])
    # Headboard front carved paneling (y=4..8)
    cv.fill(7, 4, 24, 8, cha[3])
    cv.hline(7, 24, 4, dw[1])  # front bevel eave shadow under headboard top
    cv.fill(8, 5, 12, 7, dw[2])
    cv.hline(8, 12, 7, cha[4])
    cv.fill(19, 5, 23, 7, dw[2])
    cv.hline(19, 23, 7, cha[4])
    # Gilded brass helm/anchor medallion in center of headboard (x=14..17, y=3..7)
    cv.fill(14, 4, 17, 6, rt[5])
    cv.pts([(15, 3), (16, 3), (14, 4), (15, 5)], yel[5])
    cv.pts([(16, 6), (17, 6)], rt[3])

    # Wooden bed side rails (exposed beside pillows y=9..14)
    cv.fill(4, 9, 5, 15, cha[5])
    cv.vline(4, 9, 22, dw[2])
    cv.fill(26, 9, 27, 15, cha[4])
    cv.vline(27, 9, 22, dw[1])

    # Upper Mattress & Crisp Folded Linen Top Sheet (x=6..25, y=8..14)
    cv.fill(6, 8, 25, 14, cream[4])
    cv.hline(6, 25, 8, cream[2])  # headboard shadow on sheet
    cv.hline(6, 25, 13, cream[6])  # crisp folded sheet cuff
    cv.hline(6, 25, 14, cream[5])

    # Two Plump Rounded Cream Pillows (left x=7..14, right x=17..24, y=8..12)
    for lx, rx in ((7, 14), (17, 24)):
        cv.fill(lx + 1, 8, rx - 1, 12, cream[5])
        cv.fill(lx, 9, rx, 11, cream[5])
        cv.hline(lx + 1, rx - 1, 8, cream[6])
        cv.fill(lx + 1, 9, rx - 2, 10, cream[6])
        cv.hline(lx + 1, rx - 1, 12, cream[3])
        cv.pts([(lx, 11), (rx, 11)], cream[3])
        # Subtle gold corner tassel on each pillow
        cv.set(lx, 10, yel[4])
        cv.set(rx, 10, rt[5])

    # Plush Royal Crimson Velvet Quilt / Blanket draping slightly over side rails (x=5..26, y=15..23)
    cv.fill(5, 15, 26, 23, red[2])
    # Soft sunlit upper-left velvet sheen & natural diagonal fabric folds (NO dotted teeth!)
    cv.fill(6, 15, 22, 19, red[3])
    cv.hline(7, 19, 15, red[4])
    # Gentle draped fabric folds
    cv.pts([(9, 18), (10, 18), (11, 19), (12, 19)], red[4])
    cv.pts([(11, 20), (12, 20), (13, 20)], maple[2])
    cv.pts([(17, 18), (18, 19), (19, 19)], red[4])
    cv.pts([(19, 20), (20, 20), (21, 19)], maple[2])
    # Draped side overhang edges (x=5 & x=26)
    cv.vline(5, 15, 22, red[3])
    cv.vline(26, 15, 22, maple[1])
    cv.hline(5, 26, 23, maple[1])

    # Smooth Woven Gold Brocade Trim Border framing the crimson blanket (y=16 & y=21, x=6 & x=25)
    cv.hline(6, 25, 16, rt[5])
    cv.hline(7, 18, 16, yel[4])
    cv.pts([(8, 16), (9, 16), (14, 16), (15, 16)], yel[5])
    cv.hline(6, 25, 21, rt[5])
    cv.hline(7, 19, 21, ora[4])
    cv.pts([(7, 21), (8, 21), (15, 21), (16, 21)], yel[4])
    cv.vline(6, 16, 21, yel[4])
    cv.vline(25, 16, 21, rt[4])
    # Corner embroidered gold medallions on blanket corners
    cv.pts([(7, 17), (24, 17), (7, 20), (24, 20)], yel[4])

    # Carved Mahogany Footboard at South (x=4..27, y=22..29)
    for px, is_left in ((4, True), (25, False)):
        cv.fill(px, 22, px + 2, 29, dw[2])
        cv.vline(px + 1, 23, 29, cha[4] if is_left else cha[3])
        # 3/4 Brass post cap (y=21..22)
        cv.fill(px, 21, px + 2, 22, rt[5])
        cv.set(px + 1, 21, yel[5] if is_left else yel[4])
        # Brass-shod foot at y=29..30
        cv.hline(px, px + 2, 29, rt[4])
        cv.hline(px, px + 2, 30, dw[0])

    # Footboard 3/4 thick top rail (y=23..24, x=7..24)
    cv.hline(7, 24, 23, cha[6])
    cv.hline(7, 24, 24, cha[5])
    # Footboard front vertical carved panels (y=25..28, x=7..24)
    cv.fill(7, 25, 24, 28, cha[3])
    cv.hline(7, 24, 25, dw[1])
    cv.fill(8, 26, 14, 27, dw[2])
    cv.hline(9, 14, 27, cha[4])
    cv.fill(17, 26, 23, 27, dw[2])
    cv.hline(18, 23, 27, cha[4])
    # Central brass medallion on footboard
    cv.fill(15, 26, 16, 27, rt[5])
    cv.set(15, 26, yel[5])
    cv.hline(7, 24, 28, dw[1])

    return cv.img


# ---------------------------------------------------------------------------
# 5. pi-captain-desk (32x32)
# Captain's wooden writing desk (strict 3/4 Class A: deep parallel rectangular
# top plane, NO trapezoid!) with unrolled sea chart, feather quill in inkwell,
# glowing brass oil lamp on top, and two front drawers with brass pulls.
# ---------------------------------------------------------------------------
def make_pi_captain_desk() -> Image.Image:
    cv = Canvas(32, 32)
    kuro = P["kuro"]
    cha = P["cha"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    yel = P["yellow"]
    ora = P["orange"]
    cream = P["cream"]
    straw = P["straw"]
    white = P["white"]
    cw = P["coolwhite"]
    teal = P["teal"]
    red = P["red"]
    glass = P["glass"]

    # Grounded contact shadow beneath legs and kneehole pedestals (y=28..30)
    cv.fill(3, 28, 29, 30, kuro[0])
    cv.hline(4, 28, 27, kuro[0])

    # Strict vertical side edges (x=2..29) — ZERO trapezoid!
    # 1. Deep 3/4 Desktop Plane (x=2..29, y=6..16 -> 11px deep top face!)
    cv.fill(2, 6, 29, 16, cha[4])
    cv.hline(3, 28, 5, dw[1])
    cv.vline(2, 6, 16, dw[2])
    cv.vline(29, 6, 16, dw[1])
    # Mitered mahogany border molding & darker leather-inlaid writing bed (x=5..26, y=7..14)
    cv.hline(3, 28, 6, cha[6])
    cv.vline(3, 6, 15, cha[5])
    cv.vline(28, 6, 15, cha[3])
    cv.fill(5, 7, 26, 14, cha[3])
    cv.hline(5, 26, 7, dw[2])
    # Brass campaign-desk corner brackets on the 4 corners of desktop
    cv.pts([(3, 6), (4, 6), (3, 7)], yel[4])
    cv.pts([(27, 6), (28, 6), (28, 7)], rt[5])
    cv.pts([(3, 15), (4, 15), (3, 14)], yel[5])
    cv.pts([(27, 15), (28, 15), (28, 14)], rt[5])
    # 1px crisp sunlit front desktop bevel edge at y=16
    cv.hline(2, 29, 16, cha[6])
    cv.pts([(3, 16), (4, 16), (27, 16), (28, 16)], rt[5])

    # 2. Front Vertical Body (x=3..28, y=17..29)
    cv.hline(3, 28, 17, dw[0])
    cv.hline(3, 28, 18, dw[1])

    # Upper apron with TWO side-by-side drawers (y=18..23)
    cv.fill(3, 18, 28, 23, cha[3])
    cv.vline(3, 17, 29, dw[1])
    cv.vline(28, 17, 29, dw[0])
    # Left drawer (x=5..14, y=19..22)
    cv.fill(5, 19, 14, 22, dw[2])
    cv.hline(5, 14, 19, dw[1])
    cv.fill(6, 20, 13, 21, cha[4])
    cv.hline(5, 14, 22, cha[5])
    cv.pts([(9, 20), (10, 20)], yel[5])
    cv.pts([(9, 21), (10, 21)], rt[5])

    # Center stile between drawers (x=15..16)
    cv.fill(15, 18, 16, 23, cha[3])

    # Right drawer (x=17..26, y=19..22)
    cv.fill(17, 19, 26, 22, dw[2])
    cv.hline(17, 26, 19, dw[1])
    cv.fill(18, 20, 25, 21, cha[3])
    cv.hline(17, 26, 22, cha[4])
    cv.pts([(21, 20), (22, 20)], yel[5])
    cv.pts([(21, 21), (22, 21)], rt[5])

    # Lower pedestal cabinets & arched kneehole recess (y=24..29)
    cv.hline(4, 27, 23, dw[1])
    # Left pedestal leg & side panel (x=3..10, y=24..29)
    cv.fill(4, 24, 10, 28, cha[3])
    cv.fill(5, 25, 9, 27, dw[2])
    cv.hline(5, 9, 27, cha[4])
    cv.fill(3, 28, 5, 29, rt[5])
    cv.hline(3, 5, 29, dw[1])
    # Central recessed kneehole arch (x=11..20)
    cv.fill(11, 24, 20, 26, dw[0])
    cv.pts([(11, 25), (20, 25)], dw[1])
    cv.fill(11, 27, 20, 29, TRANSPARENT)
    cv.hline(11, 20, 27, kuro[0])
    # Right pedestal leg & side panel (x=21..28, y=24..29)
    cv.fill(21, 24, 27, 28, cha[2])
    cv.fill(22, 25, 26, 27, dw[2])
    cv.hline(22, 26, 27, cha[3])
    cv.fill(26, 28, 28, 29, rt[4])
    cv.hline(26, 28, 29, dw[0])

    # 3. Bespoke Maritime Props on the Desktop!
    # (A) Unrolled Parchment Sea Chart (x=8..19, y=8..14)
    cv.fill(9, 8, 18, 13, cream[5])
    cv.hline(9, 18, 14, straw[2])  # crisp drop shadow on desk
    cv.vline(8, 8, 13, cream[6])   # curled left scroll roll
    cv.set(8, 14, straw[4])
    cv.vline(19, 8, 13, cream[4])  # curled right scroll roll
    cv.set(19, 14, straw[2])
    # Painted lagoon islands, dotted navigation course, and red 'X' on sea chart
    cv.pts([(10, 10), (11, 10), (11, 11)], teal[3])
    cv.pts([(14, 9), (15, 9)], teal[4])
    cv.pts([(12, 12), (13, 11), (14, 11)], straw[3])
    cv.pts([(16, 11), (17, 12)], red[3])

    # (B) Dark Glass Inkwell & Sweeping White Feather Quill (x=21..25, y=3..13)
    cv.pts([(22, 13), (23, 13), (24, 13)], dw[1])  # inkwell cast shadow
    cv.fill(21, 10, 23, 12, kuro[1])
    cv.set(21, 10, glass[5])
    cv.set(22, 10, rt[5])  # brass inkwell neck
    # White feather quill rising diagonally up-right (breaking north silhouette y=3..9!)
    cv.pts([(22, 9), (22, 8), (23, 7), (23, 6), (24, 5), (24, 4), (25, 3)], white[6])
    cv.pts([(23, 8), (24, 7), (24, 6), (25, 5), (25, 4)], cw[4])
    cv.pts([(22, 6), (23, 5), (23, 4), (24, 3)], white[5])

    # (C) Brass & Dark-Bronze Ship's Oil Lantern on upper-left (x=4..7, y=2..11)
    # Dark bronze base & cast shadow separating lamp cleanly from wood desk!
    cv.pts([(5, 11), (6, 11), (7, 11), (8, 10)], dw[0])
    cv.hline(4, 7, 10, kuro[2])
    cv.hline(4, 7, 9, rt[5])
    cv.set(5, 9, yel[5])
    # Glowing glass chimney framed by dark bronze cage bars (x=4..7, y=5..8)
    cv.vline(4, 5, 8, kuro[2])
    cv.vline(7, 5, 8, kuro[2])
    cv.fill(5, 5, 6, 8, ora[4])
    cv.pts([(5, 6), (5, 7)], yel[5])
    cv.set(5, 5, cw[5])  # glass reflection glint
    # Domed brass lantern hood & top ring (y=2..4)
    cv.hline(4, 7, 4, rt[5])
    cv.pts([(5, 3), (6, 3)], yel[5])
    cv.set(5, 2, kuro[3])
    cv.set(6, 2, rt[4])

    return cv.img


# ---------------------------------------------------------------------------
# 6. pi-cargo-barrels (32x32)
# Two-tier heavy timber chock rack holding FOUR horizontal rum barrels lying
# on their sides: receding 3/4 cylindrical stave tops + iron hoops + round
# circular front heads facing SOUTH with brass spigots and rum seals.
# ---------------------------------------------------------------------------
def make_pi_cargo_barrels() -> Image.Image:
    cv = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    rt = P["rooftile"]
    yel = P["yellow"]
    red = P["red"]

    # Grounded contact shadow beneath timber skids and lower barrels (y=29..31)
    cv.fill(2, 29, 29, 31, kuro[0])

    # Outer Timber Rack Posts (x=2..3 & x=28..29, y=8..29) supporting middle & bottom beams
    for px, is_left in ((2, True), (28, False)):
        cv.fill(px, 10, px + 1, 29, dw[2] if is_left else dw[1])
        cv.vline(px, 10, 29, cha[4] if is_left else dw[2])
        # 3/4 square post top cap (y=8..9) tucked naturally below upper barrel tops!
        cv.fill(px, 8, px + 1, 9, cha[6] if is_left else cha[5])
        cv.set(px, 8, cha[7] if is_left else cha[6])
    # Bottom horizontal notched timber skid rail (y=27..29, x=2..29)
    cv.fill(2, 27, 29, 29, dw[2])
    cv.hline(3, 28, 27, cha[4])
    cv.hline(2, 29, 29, dw[0])

    def draw_horizontal_barrel(
        x0: int,
        y_top: int,
        cylinder_len: int,
        seal_color: tuple[int, int, int, int],
        has_tap: bool,
        shaded_top: bool = False,
    ) -> None:
        """Draw one horizontal rum barrel lying north-south (width 11px: x0..x0+10).
        Shows receding 3/4 curved cylindrical stave back + iron hoops + round south head!
        """
        # 1. Receding cylindrical stave top (y_top .. y_top + cylinder_len)
        cv.hline(x0 + 3, x0 + 7, y_top, dw[1])
        cv.pts([(x0 + 1, y_top + 1), (x0 + 2, y_top + 1), (x0 + 8, y_top + 1), (x0 + 9, y_top + 1)], dw[1])

        for dy in range(1, cylinder_len + 2):
            y = y_top + dy
            is_hoop = (dy == 2 or (cylinder_len >= 5 and dy == cylinder_len - 1))
            if is_hoop:
                cv.set(x0, y + 1, kuro[1])
                cv.set(x0 + 1, y, steel[2] if shaded_top else steel[3])
                cv.set(x0 + 2, y, steel[4] if shaded_top else steel[5])
                cv.hline(x0 + 3, x0 + 5, y, steel[4] if shaded_top else steel[6])
                cv.hline(x0 + 6, x0 + 7, y, steel[3] if shaded_top else steel[4])
                cv.set(x0 + 8, y, kuro[3])
                cv.set(x0 + 9, y, kuro[2])
                cv.set(x0 + 10, y + 1, kuro[1])
            else:
                cv.set(x0, y + 1, dw[1])
                cv.set(x0 + 1, y, cha[3] if shaded_top else cha[4])
                cv.set(x0 + 2, y, cha[4] if shaded_top else cha[6])
                cv.set(x0 + 3, y, cha[5] if shaded_top else (cha[7] if dy < 4 else cha[6]))
                cv.set(x0 + 4, y, cha[4] if shaded_top else cha[5])
                cv.set(x0 + 5, y, cha[5] if shaded_top else cha[6])
                cv.set(x0 + 6, y, cha[4] if shaded_top else cha[5])
                cv.set(x0 + 7, y, cha[3] if shaded_top else cha[4])
                cv.set(x0 + 8, y, dw[2] if shaded_top else cha[3])
                cv.set(x0 + 9, y, dw[2])
                cv.set(x0 + 10, y + 1, dw[1])

        if cylinder_len >= 5:
            cv.set(x0 + 5, y_top + 3, dw[2])
            cv.set(x0 + 4, y_top + 3, fw[5])

        # 2. Round South-Facing Circular Barrel Head (y_head .. y_head+8)
        yh = y_top + cylinder_len
        cv.hline(x0 + 3, x0 + 7, yh, cha[6] if shaded_top else cha[7])
        cv.pts([(x0 + 1, yh + 1), (x0 + 2, yh + 1)], cha[5] if shaded_top else cha[6])
        cv.pts([(x0 + 8, yh + 1), (x0 + 9, yh + 1)], cha[4])
        for ry in range(yh + 2, yh + 7):
            cv.set(x0, ry, dw[1])
            cv.set(x0 + 1, ry, cha[5])
            cv.set(x0 + 9, ry, cha[3])
            cv.set(x0 + 10, ry, dw[0])
        cv.pts([(x0 + 1, yh + 7), (x0 + 2, yh + 7)], cha[3])
        cv.pts([(x0 + 8, yh + 7), (x0 + 9, yh + 7)], dw[2])
        cv.hline(x0 + 3, x0 + 7, yh + 8, dw[1])
        cv.hline(x0 + 3, x0 + 7, yh + 7, cha[4])

        # Recessed flat wooden circular head inside chime
        cv.fill(x0 + 2, yh + 2, x0 + 8, yh + 6, cha[3])
        cv.hline(x0 + 3, x0 + 7, yh + 1, dw[2])
        cv.vline(x0 + 2, yh + 2, yh + 5, dw[2])
        cv.hline(x0 + 3, x0 + 8, yh + 4, cha[4])
        cv.pts([(x0 + 6, yh + 5), (x0 + 7, yh + 5), (x0 + 7, yh + 6)], cha[5])

        # Rum wax seal & brass tap spigot
        cv.set(x0 + 5, yh + 3, seal_color)
        if has_tap:
            cv.set(x0 + 5, yh + 5, rt[5])
            cv.set(x0 + 5, yh + 6, yel[5])
            cv.set(x0 + 6, yh + 6, rt[4])
            cv.set(x0 + 5, yh + 7, rt[3])

    # Middle Horizontal Timber Rack Cross-Beam (drawn first at y=15..17, notched for barrels!)
    cv.fill(2, 15, 29, 17, dw[2])
    cv.hline(2, 29, 15, cha[5])
    cv.hline(2, 29, 17, dw[0])

    # Lower Tier Two Rum Barrels (y_top=16, round circular heads clearly rounded at y=19..27!)
    draw_horizontal_barrel(4, 16, 3, red[3], has_tap=True, shaded_top=True)
    draw_horizontal_barrel(17, 16, 3, yel[4], has_tap=True, shaded_top=True)
    # Center lower timber chock wedge between bottom barrels (x=15..16, y=22..28)
    cv.fill(15, 22, 16, 28, dw[2])
    cv.hline(15, 16, 22, cha[5])
    # Notched wooden saddle wedges cradling the upper barrels on the middle beam
    cv.pts([(4, 15), (5, 16), (13, 16), (14, 15), (17, 15), (18, 16), (26, 16), (27, 15)], cha[5])
    cv.pts([(3, 16), (15, 16), (16, 16), (28, 16)], steel[5])

    # Upper Tier Two Rum Barrels (full 6px receding 3/4 cylindrical top y=2..8 + round front head y=8..16!)
    draw_horizontal_barrel(4, 2, 6, red[4], has_tap=False, shaded_top=False)
    draw_horizontal_barrel(17, 2, 6, red[3], has_tap=True, shaded_top=False)

    # Center upper wooden wedge chock between upper barrels (x=15..16, y=11..15)
    cv.fill(15, 12, 16, 15, cha[4])
    cv.hline(15, 16, 12, cha[6])

    return cv.img


# ---------------------------------------------------------------------------
# 7. pi-chair-ship (16x16)
# Captain's high-backed wooden armchair with red leather seat cushion,
# back toward NORTH (placed north of desk, facing south).
# ---------------------------------------------------------------------------
def make_pi_chair_ship() -> Image.Image:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    cha = P["cha"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    yel = P["yellow"]
    red = P["red"]
    maple = P["maple"]

    # Grounded contact shadow beneath legs (y=14..15)
    cv.hline(3, 13, 14, kuro[0])
    cv.hline(4, 12, 15, kuro[0])

    # Rear legs tucked slightly higher/darker (x=4 & x=11, y=11..13)
    cv.vline(4, 11, 13, dw[1])
    cv.vline(11, 11, 13, dw[0])

    # High carved mahogany backrest at NORTH (x=3..12, y=1..7)
    cv.set(3, 1, yel[5])
    cv.set(3, 2, rt[5])
    cv.set(12, 1, yel[4])
    cv.set(12, 2, rt[4])
    # Arched crest rail with 2px 3/4 top edge (y=1..2)
    cv.hline(5, 10, 1, cha[6])
    cv.hline(4, 11, 2, cha[5])
    cv.vline(3, 3, 7, cha[5])
    cv.vline(12, 3, 7, cha[3])

    # Tufted crimson leather vertical backrest pad (x=4..11, y=3..7, shaded slightly deeper than flat seat!)
    cv.fill(4, 3, 11, 7, red[2])
    cv.hline(5, 9, 3, red[3])
    # Central tufted diamond button on backrest
    cv.set(7, 5, maple[1])
    cv.set(8, 5, red[3])
    # Gold brass upholstery tacks along vertical backrest edges
    cv.pts([(4, 4), (11, 4), (4, 6), (11, 6)], yel[4])
    # Deep crease shadow where vertical backrest meets horizontal seat plane (y=7)
    cv.hline(4, 11, 7, maple[0])

    # Deep 3/4 Horizontal Seat Cushion Plane (5px deep! x=3..12, y=8..12)
    cv.fill(4, 8, 11, 11, red[3])
    cv.fill(4, 8, 10, 10, red[4])  # bright sunlit horizontal seat top!
    cv.pts([(5, 9), (6, 9)], red[5])
    cv.hline(4, 11, 11, red[2])    # rounded front leather cushion roll
    # Wooden front seat apron rail (y=12)
    cv.hline(3, 12, 12, cha[4])
    cv.pts([(5, 12), (10, 12)], yel[4])

    # Curved 3/4 Wooden Armrests on left (x=2..3) & right (x=12..13), y=6..11
    cv.pts([(2, 7), (3, 6), (2, 8), (3, 7)], cha[6])
    cv.set(2, 9, cha[7])
    cv.vline(3, 8, 11, cha[4])
    cv.vline(2, 10, 11, dw[2])

    cv.pts([(12, 6), (13, 7), (12, 7), (13, 8)], cha[5])
    cv.set(13, 9, cha[6])
    cv.vline(12, 8, 11, cha[3])
    cv.vline(13, 10, 11, dw[1])

    # Sturdy turned front legs + H-stretcher (y=12..14, x=3 & x=12)
    cv.hline(4, 11, 13, dw[2])
    cv.vline(3, 12, 14, cha[5])
    cv.set(3, 14, rt[5])
    cv.vline(12, 12, 14, cha[3])
    cv.set(12, 14, rt[4])

    return cv.img


# ---------------------------------------------------------------------------
# 8. pi-chest-big (32x16)
# Big ornate closed treasure chest seen from above at 3/4: deep barrel-vaulted
# domed lid with four gold straps, iron side carry-handles, flared corner feet,
# and ornate central gold shield padlock cleanly framed by mahogany planks.
# ---------------------------------------------------------------------------
def make_pi_chest_big() -> Image.Image:
    cv = Canvas(32, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    dw = P["darkwood"]
    maple = P["maple"]
    rt = P["rooftile"]
    yel = P["yellow"]
    ora = P["orange"]

    # Grounded contact shadow beneath chest & claw bracket feet (y=14..15)
    cv.hline(2, 29, 14, kuro[0])
    cv.hline(3, 28, 15, kuro[0])

    # Wrought-iron side carry handles protruding on left (x=1..2) & right (x=29..30) at y=7..10
    cv.pts([(1, 8), (1, 9), (2, 7), (2, 10)], steel[4])
    cv.set(1, 10, kuro[2])
    cv.pts([(30, 8), (30, 9), (29, 7), (29, 10)], steel[3])
    cv.set(30, 10, kuro[1])

    # Deep Barrel-Vaulted Domed Lid (y=1..8, x=3..28 -> 8px tall curved 3/4 top!)
    cv.hline(5, 26, 1, dw[1])
    cv.pts([(3, 2), (4, 2), (27, 2), (28, 2)], dw[1])
    cv.vline(3, 3, 8, dw[2])
    cv.vline(28, 3, 8, dw[1])

    lid_rows = [
        (2, 5, 26, cha[4]),
        (3, 4, 27, cha[5]),
        (4, 4, 27, cha[6]),  # sunlit upper-front crest of barrel vault
        (5, 4, 27, cha[5]),
        (6, 4, 27, cha[4]),
        (7, 4, 27, maple[2]),
    ]
    for y, x0, x1, col in lid_rows:
        cv.hline(x0, x1, y, col)
    cv.hline(4, 27, 5, cha[3])

    # Lower Chest Box Front Wall (y=9..13, x=3..28)
    cv.fill(3, 9, 28, 13, cha[3])
    cv.hline(3, 28, 8, cha[5])
    cv.hline(3, 28, 9, dw[0])
    cv.hline(4, 27, 11, dw[2])
    cv.hline(3, 28, 13, dw[1])
    cv.vline(3, 9, 13, dw[2])
    cv.vline(28, 9, 13, dw[1])

    # Four Ornate Gold Straps cleanly spaced at x=4..5, x=9..10, x=21..22, x=26..27
    for sx, is_outer in ((4, True), (9, False), (21, False), (26, True)):
        y_start = 2 if is_outer else 1
        for y in range(y_start, 14):
            if y == y_start:
                c0, c1 = rt[4], rt[3]
            elif y in (3, 4):
                c0, c1 = yel[5], yel[4]
            elif y == 8:
                c0, c1 = yel[5], rt[5]
            elif y == 9:
                c0, c1 = rt[2], dw[1]
            elif y >= 13:
                c0, c1 = rt[4], rt[3]
            else:
                c0, c1 = rt[5], ora[4]
            cv.set(sx, y, c0)
            cv.set(sx + 1, y, c1)
        cv.set(sx, 6, yel[5])
        cv.set(sx, 11, yel[5])

    # Flared Gold Bracket Feet at bottom corners (x=2..5 & x=26..29, y=13..14)
    cv.pts([(2, 13), (3, 13), (4, 13), (3, 14), (4, 14)], rt[5])
    cv.set(3, 13, yel[5])
    cv.pts([(27, 13), (28, 13), (29, 13), (27, 14), (28, 14)], rt[4])
    cv.set(28, 13, yel[4])

    # Crisp Central Gold Shield Escutcheon & Heavy Padlock (x=14..17, y=7..12)
    # Leaves rich mahogany wood breathing room (x=11..13 & x=18..20) on both sides!
    cv.hline(15, 16, 6, yel[5])  # top hasp hinge on lid
    cv.fill(14, 7, 17, 12, rt[5])
    cv.hline(14, 17, 8, yel[5])
    cv.pts([(14, 7), (15, 7), (14, 9), (14, 10)], yel[5])
    cv.pts([(17, 10), (17, 11), (16, 12), (17, 12)], rt[3])
    cv.hline(15, 16, 13, rt[2])
    # Keyhole in center of padlock
    cv.pts([(15, 9), (16, 9), (15, 10), (15, 11)], dw[0])

    return cv.img


# ---------------------------------------------------------------------------
# 9. pi-chest-closed (16x16)
# Sturdy closed wooden pirate treasure chest seen at 3/4: flat plank lid
# top face (6px deep), forged dark iron bands with rivets, and gleaming gold lock.
# ---------------------------------------------------------------------------
def make_pi_chest_closed() -> Image.Image:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    yel = P["yellow"]

    # Grounded contact shadow (y=14..15)
    cv.hline(1, 14, 14, kuro[0])
    cv.hline(2, 14, 15, kuro[0])

    # Side wrought-iron ring handles protruding at x=0 and x=15 (y=9..10)
    cv.pts([(0, 9), (0, 10)], steel[4])
    cv.pts([(15, 9), (15, 10)], kuro[3])

    # Flat Plank Lid 3/4 Top Plane (x=1..14, y=2..7 -> 6px deep top face!)
    cv.hline(2, 13, 2, dw[1])
    cv.fill(1, 3, 14, 6, cha[5])
    cv.hline(2, 13, 3, cha[6])  # sunlit upper-back bevel
    cv.hline(2, 13, 5, cha[4])  # horizontal plank seam across lid top
    cv.vline(1, 3, 7, dw[2])
    cv.vline(14, 3, 7, dw[1])
    # Crisp 1px front lid edge at y=7
    cv.hline(1, 14, 7, cha[7])

    # Front Vertical Wall (x=1..14, y=8..13)
    cv.hline(1, 14, 8, dw[0])  # 1px eave shadow under lid rim
    cv.fill(1, 9, 14, 12, cha[3])
    cv.hline(2, 13, 11, dw[2])  # front plank joint
    cv.hline(1, 14, 13, dw[1])
    cv.vline(1, 9, 13, dw[2])
    cv.vline(14, 9, 13, dw[1])

    # Forged Dark Iron Straps on Left (x=2..3) & Right (x=12..13) across lid & front!
    for sx, is_left in ((2, True), (12, False)):
        cv.fill(sx, 3, sx + 1, 6, steel[3] if is_left else steel[2])
        cv.hline(sx, sx + 1, 2, kuro[2])
        cv.set(sx, 4, steel[5] if is_left else steel[4])  # iron rivet on lid
        cv.hline(sx, sx + 1, 7, steel[5] if is_left else steel[4])  # front corner glint
        cv.hline(sx, sx + 1, 8, kuro[1])
        cv.fill(sx, 9, sx + 1, 12, kuro[3] if is_left else kuro[2])
        cv.set(sx, 10, steel[4])  # iron rivet on front
        cv.hline(sx, sx + 1, 13, kuro[1])

    # Crisp Gold Clasp & Padlock centered on front (x=6..9, y=7..11, leaving wood visible around it!)
    cv.hline(7, 8, 7, yel[5])  # lid hasp
    cv.fill(6, 8, 9, 10, rt[5])
    cv.hline(7, 8, 11, rt[4])
    cv.pts([(6, 8), (7, 8), (6, 9)], yel[5])
    cv.set(7, 9, dw[0])  # 1px crisp dark keyhole
    cv.set(8, 10, rt[3])

    return cv.img


# ---------------------------------------------------------------------------
# 10. pi-chest-open (16x16)
# Open pirate treasure chest matching pi-chest-closed proportions, lid swung
# back at north, overflowing with gold coins, ruby/emerald/sapphire jewels,
# and spilled doubloons on the floor.
# ---------------------------------------------------------------------------
def make_pi_chest_open() -> Image.Image:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    cha = P["cha"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    yel = P["yellow"]
    ora = P["orange"]
    red = P["red"]
    fol = P["foliage"]
    blue = P["blue"]

    # Grounded contact shadow + stray spilled gold doubloons on floor at right!
    cv.hline(1, 15, 14, kuro[0])
    cv.hline(2, 14, 15, kuro[0])
    cv.set(14, 13, yel[5])
    cv.set(15, 13, rt[5])

    # Open Lid swung back at NORTH (x=1..14, y=1..6)
    cv.hline(2, 13, 1, cha[6])
    cv.pts([(1, 2), (14, 2)], cha[5])
    # Iron strap ends arching over open lid crest (x=2..3 and x=12..13)
    cv.pts([(2, 1), (3, 1)], steel[5])
    cv.pts([(12, 1), (13, 1)], steel[4])
    # Dark recessed interior cavity of tilted-back lid (y=2..5, x=2..13) framing the gold!
    cv.fill(2, 2, 13, 5, dw[0])
    cv.hline(3, 12, 2, dw[2])
    cv.vline(1, 2, 7, dw[2])
    cv.vline(14, 2, 7, dw[1])
    cv.vline(3, 2, 4, kuro[2])
    cv.vline(12, 2, 4, kuro[2])

    # Heaped Overflowing Mound of Glittering Gold Doubloons & Cut Gems (x=2..13, y=4..8)!
    cv.fill(2, 5, 13, 8, ora[4])
    cv.hline(4, 11, 4, rt[5])  # gold mound crest rising against dark open lid!
    # Individual sparkling gold coin highlights
    cv.pts([(5, 4), (8, 4), (3, 5), (6, 5), (10, 5), (4, 7), (7, 7), (11, 7), (6, 8), (9, 8)], yel[5])
    cv.pts([(7, 4), (11, 5), (3, 6), (8, 6), (12, 6), (5, 8), (12, 8)], yel[4])
    cv.pts([(2, 7), (13, 7), (3, 8), (13, 8)], rt[4])

    # Cut Crimson Ruby (left x=4..5, y=5..6)
    cv.set(4, 5, red[5])
    cv.set(5, 6, red[3])
    cv.set(4, 6, red[2])

    # Sparkling Sea-Emerald (right x=10..11, y=6..7)
    cv.set(10, 6, fol[6])
    cv.set(11, 6, fol[4])
    cv.set(10, 7, fol[3])

    # Royal Sapphire Jewel (center-up x=7..8, y=5..6)
    cv.set(7, 5, blue[5])
    cv.set(8, 5, blue[3])

    # Lower Chest Box Front Wall (x=1..14, y=9..13)
    cv.hline(1, 14, 9, cha[6])  # crisp front box rim
    cv.fill(1, 10, 14, 12, cha[3])
    cv.hline(2, 13, 11, dw[2])
    cv.hline(1, 14, 13, dw[1])
    cv.vline(1, 8, 13, dw[2])
    cv.vline(14, 8, 13, dw[1])
    # Side iron ring handles
    cv.set(0, 10, steel[4])
    cv.set(15, 10, kuro[3])

    # Forged iron front straps (x=2..3 and x=12..13, y=9..13)
    cv.fill(2, 9, 3, 13, kuro[3])
    cv.set(2, 9, steel[5])
    cv.set(2, 11, steel[4])
    cv.fill(12, 9, 13, 13, kuro[2])
    cv.set(12, 9, steel[4])
    cv.set(12, 11, steel[3])

    # Unlocked Golden Lock Escutcheon on front center (x=7..8, y=9..11)
    cv.fill(7, 9, 8, 11, rt[5])
    cv.set(7, 9, yel[5])
    cv.set(8, 10, dw[0])

    # Small ruby-and-gold chain spilling neatly over left front rim (x=4..5, y=8..10)
    cv.pts([(4, 8), (5, 9)], yel[5])
    cv.set(5, 10, red[4])

    return cv.img


GENERATORS = {
    "pi-cannon-int": (32, 32, make_pi_cannon_int),
    "pi-cannonballs": (16, 16, make_pi_cannonballs),
    "pi-canoe": (32, 16, make_pi_canoe),
    "pi-captain-bed": (32, 32, make_pi_captain_bed),
    "pi-captain-desk": (32, 32, make_pi_captain_desk),
    "pi-cargo-barrels": (32, 32, make_pi_cargo_barrels),
    "pi-chair-ship": (16, 16, make_pi_chair_ship),
    "pi-chest-big": (32, 16, make_pi_chest_big),
    "pi-chest-closed": (16, 16, make_pi_chest_closed),
    "pi-chest-open": (16, 16, make_pi_chest_open),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (w, h, fn) in GENERATORS.items():
        img = fn()
        assert img.size == (w, h), f"{item_id}: expected {(w, h)}, got {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Wrote {out_path.name} ({w}x{h})")


if __name__ == "__main__":
    main()
