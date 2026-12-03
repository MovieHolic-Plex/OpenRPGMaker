#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 22 (`b22_ml`).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`
(Japanese shopping mall, cinema, and office interior):
  1. jp-ogv2-in-ml-torso-stand.png (16x32, 1x2) - Boutique garment display torso stand
  2. jp-ogv2-in-ml-bench.png       (48x32, 3x2) - Backless mall wood bench + square planter
  3. jp-ogv2-in-ml-screen.png      (128x32, 8x2) - Widescreen cinema screen + red curtains
  4. jp-ogv2-in-of-stool.png       (16x16, 1x1) - Round green upholstered 4-leg steel stool
  5. jp-ogv2-in-of-copier.png      (16x32, 1x2) - White/grey office MFP copier (3 drawers + side tray)
  6. jp-ogv2-in-of-desk-e.png      (16x32, 1x2) - East-seating island office desk (west monitor, east keyboard/memo)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-ml-torso-stand.png (16x32, 1x2) - Boutique Garment Torso Stand
# =============================================================================
def gen_torso_stand() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    wood, cedar = R["wood"], R["cedar"]
    cream, white = R["cream"], R["white"]
    grn, teal, midori = R["green"], R["teal"], R["midori"]
    yel = R["yellow"]

    # --- Ground Contact Shadow (elliptical bottom-right offset y=27..31, x=3..14) ---
    for y in range(27, 32):
        for x in range(3, 15):
            dx = (x - 8.5) / 5.5
            dy = (y - 29.0) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                c.shadow(x, y, inner=(d2 < 0.62))

    # --- Weighted Round Brushed-Steel Disc Base (x=3..12, y=26..30) ---
    # Top 3/4 elliptical face (y=26..28) + beveled metal front rim (y=29..30)
    c.hline(5, 10, 26, steel[2])
    c.set(6, 26, steel[5]); c.set(7, 26, steel[6]); c.set(8, 26, steel[4])

    # Row y=27: sunlit chrome sheen on left, shaded steel on right
    row27 = [steel[1], steel[5], steel[6], white[5], steel[3], steel[2], steel[4], steel[3], steel[2], steel[0]]
    for dx, col in enumerate(row27):
        c.set(3 + dx, 27, col)

    # Row y=28: brushed-steel front top bevel
    row28 = [steel[1], steel[4], steel[5], steel[6], steel[5], steel[4], steel[3], steel[3], steel[2], steel[0]]
    for dx, col in enumerate(row28):
        c.set(3 + dx, 28, col)

    # Row y=29: vertical metal disc thickness + dark steel rim
    row29 = [kuro[0], steel[2], steel[3], steel[4], steel[3], steel[2], steel[2], steel[1], kuro[1], kuro[0]]
    for dx, col in enumerate(row29):
        c.set(3 + dx, 29, col)
    c.hline(5, 10, 30, kuro[0])

    # --- Slender Vertical Chrome Pole (x=7..8, y=20..27) ---
    for y in range(20, 28):
        if y == 20:
            # Cast shadow directly beneath wooden torso cap
            c.set(7, y, kuro[1])
            c.set(8, y, kuro[0])
        elif y == 23:
            # Brass height-adjustment collar ring
            c.set(7, y, yel[4])
            c.set(8, y, yel[2])
        elif y == 27:
            # Pole socket flange on disc
            c.set(6, y, steel[3])
            c.set(7, y, steel[5])
            c.set(8, y, steel[2])
            c.set(9, y, steel[1])
        else:
            c.set(7, y, steel[6] if y % 2 == 1 else steel[5])
            c.set(8, y, steel[2] if y < 25 else steel[1])

    # --- Wooden / Linen Under-Torso Cylindrical End Cap (x=4..11, y=19..20) ---
    c.hline(4, 11, 19, wood[1])
    c.set(5, 19, cedar[4]); c.set(6, 19, cedar[5]); c.set(7, 19, cedar[3])
    c.set(8, 19, wood[4]);  c.set(9, 19, wood[3]);  c.set(10, 19, wood[2])
    c.hline(5, 10, 20, wood[0])
    c.set(6, 20, wood[2]); c.set(7, 20, wood[3])

    # --- Turned Walnut Finial Knob & Linen Neck Block (Headless! y=3..6, x=6..9) ---
    # Rounded wooden finial knob ("위 둥근 마개")
    c.set(7, 3, wood[2]); c.set(8, 3, wood[1])
    c.set(6, 4, wood[2]); c.set(7, 4, cedar[6]); c.set(8, 4, cedar[4]); c.set(9, 4, wood[1])
    # Pale canvas tailor-dummy neck plug
    c.set(6, 5, wood[1]); c.set(7, 5, cream[5]); c.set(8, 5, cream[3]); c.set(9, 5, cream[1])

    # --- Tailored Boutique Emerald Shirt on Armless Cylindrical Torso (y=6..18, x=4..11) ---
    # Row y=6: Crisp folded shirt collar around neck plug (cream inner shirt + emerald collar)
    c.set(5, 6, grn[1])
    c.set(6, 6, grn[5])
    c.set(7, 6, white[6])
    c.set(8, 6, cream[5])
    c.set(9, 6, grn[3])
    c.set(10, 6, teal[0])

    # Row y=7: Sloping 3/4 shoulders + V-neck lapel opening (clean armless cylinder x=4..11)
    row7 = [grn[1], grn[5], grn[4], white[6], cream[4], grn[3], teal[2], teal[0]]
    for dx, col in enumerate(row7):
        c.set(4 + dx, 7, col)

    # Rows y=8..9: Clean truncated armless armholes along x=4 and x=11 (no protruding sleeve nubs!)
    row8 = [wood[2], grn[5], teal[5], grn[4], teal[2], grn[3], teal[1], wood[1]]
    for dx, col in enumerate(row8):
        c.set(4 + dx, 8, col)

    row9 = [grn[1], grn[5], grn[4], grn[3], teal[2], grn[3], teal[1], teal[0]]
    for dx, col in enumerate(row9):
        c.set(4 + dx, 9, col)

    # Rows y=10..18: Cylindrical chest tapering slightly into tailored waist (x=4..11)
    # Center button placket along x=7 (buttons) & x=8 (placket shadow seam), breast pocket at x=9..10, y=11
    for y in range(10, 19):
        # Outline left & right
        c.set(4, y, grn[1] if y < 16 else teal[0])
        c.set(11, y, teal[0])

        # Cylindrical shading across x=5..10
        if y <= 12:
            c.set(5, y, grn[5])
            c.set(6, y, grn[4])
            c.set(7, y, teal[3])
            c.set(8, y, teal[2])
            c.set(9, y, grn[3])
            c.set(10, y, teal[1])
        elif y <= 15:
            # Subtle tailored waist pinch & diagonal drape crease
            c.set(5, y, grn[4] if y == 13 else midori[5])
            c.set(6, y, grn[3] if y == 14 else grn[4])
            c.set(7, y, grn[3])
            c.set(8, y, teal[1])
            c.set(9, y, grn[2] if y == 13 else teal[2])
            c.set(10, y, grn[1])
        else:
            # Flared lower shirt hem over torso cylinder
            c.set(5, y, grn[4] if y < 18 else grn[2])
            c.set(6, y, grn[3] if y < 18 else teal[2])
            c.set(7, y, grn[3] if y < 18 else teal[1])
            c.set(8, y, teal[2] if y < 18 else teal[1])
            c.set(9, y, teal[2] if y < 18 else grn[1])
            c.set(10, y, teal[1] if y < 18 else teal[0])

    # Crisp breast pocket welt on right chest (x=9..10, y=11..12)
    c.set(9, 11, teal[5]); c.set(10, 11, grn[4])
    c.set(9, 12, teal[1]); c.set(10, 12, teal[1])

    # 3 Ivory pearl shirt buttons down center placket (x=7, y=10, 13, 16)
    for by in (10, 13, 16):
        c.set(7, by, white[6] if by < 16 else cream[5])

    return c.save("jp-ogv2-in-ml-torso-stand.png")


# =============================================================================
# 2. jp-ogv2-in-ml-bench.png (48x32, 3x2) - Mall Wood Bench + Attached Planter
# =============================================================================
def gen_mall_bench() -> Path:
    c = Canvas(48, 32)
    cedar, wood, fw = R["cedar"], R["wood"], R["floorwood"]
    steel, kuro = R["steel"], R["kuro"]
    white, cw, stone = R["white"], R["coolwhite"], R["stone"]
    soil = R["soil"]
    fol, grn, midori = R["foliage"], R["green"], R["midori"]

    # --- Ground Contact Shadows ---
    # Under bench left & right brushed-steel legs + subtle connecting floor shadow
    for lx0, lx1 in [(3, 9), (24, 31)]:
        for y in range(28, 31):
            for x in range(lx0, lx1 + 1):
                if y == 30 and (x == lx0 or x == lx1):
                    continue
                c.shadow(x, y, inner=(y <= 29 and lx0 < x < lx1))
    for x in range(9, 25):
        c.shadow(x, 29, inner=False)

    # Under & bottom-right of square architectural planter (x=32..47, y=27..31)
    for y in range(28, 32):
        for x in range(32, 48):
            if y == 31 and (x < 34 or x > 46):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 46))
    for y in range(20, 29):
        c.shadow(47, y, inner=False)

    # --- Modern Brushed-Silver Mall Bench Legs & Under-Frame (x=2..32, y=25..29) ---
    # Recessed dark steel stretcher bar right beneath wood slats (y=25)
    c.hline(3, 31, 25, steel[1])
    c.hline(5, 29, 25, steel[2])

    # Left & Right architectural brushed-aluminum pedestal legs (x=4..7 and x=25..28)
    for lx in (4, 25):
        for y in range(25, 29):
            c.set(lx, y, steel[1])
            c.set(lx + 1, y, white[5] if y == 26 else steel[6])
            c.set(lx + 2, y, steel[4] if y < 28 else steel[3])
            c.set(lx + 3, y, steel[1] if lx == 4 else steel[0])
        # Non-slip dark rubber floor glides at y=29
        c.hline(lx, lx + 3, 29, kuro[1])
        c.set(lx + 1, 29, kuro[2])

    # --- Backless 3-Slat Honey-Cedar Bench Seat (2 tiles: x=2..32, y=17..24) ---
    # Top rear outline y=17 (rounded clean corner at x=3)
    c.hline(3, 32, 17, wood[1])
    c.set(3, 17, steel[2])
    c.hline(29, 32, 17, wood[0])

    # 3 distinct horizontal timber slats across 3/4 top surface (y=18..23):
    #   Slat 1: y=18..19 (groove at y=19 lower seam)
    #   Slat 2: y=20..21 (groove at y=21)
    #   Slat 3: y=22..23 (sunlit bullnose front bevel at y=23)
    for x in range(4, 31):
        # Ambient shadow cast by the adjacent taller planter & foliage onto right end (x=28..30)
        ao = -2 if x >= 30 else (-1 if x >= 28 else 0)
        lit = 1 if x < 14 else 0

        # Slat 1 (y=18)
        g1 = ((x * 3) % 7 == 0)
        idx1 = max(2, min(6, 5 + lit + ao - (1 if g1 else 0)))
        c.set(x, 18, fw[min(5, idx1)] if (x % 5 == 0) else cedar[idx1])

        # Groove 1 between Slat 1 & Slat 2 (y=19)
        c.set(x, 19, wood[2] if ao == 0 else wood[1])

        # Slat 2 (y=20)
        g2 = ((x * 5 + 2) % 6 == 0)
        idx2 = max(2, min(6, 5 + lit + ao - (1 if g2 else 0)))
        c.set(x, 20, cedar[idx2] if not g2 else fw[min(5, idx2 - 1)])

        # Groove 2 between Slat 2 & Slat 3 (y=21)
        c.set(x, 21, wood[2] if (x < 27 and x % 4 != 0) else wood[1])

        # Slat 3 top plane (y=22)
        g3 = ((x * 2 + 1) % 7 == 0)
        idx3 = max(3, min(6, 5 + lit + ao - (1 if g3 else 0)))
        c.set(x, 22, cedar[idx3])

        # Slat 3 sunlit rounded front bullnose edge (y=23)
        idx_lip = max(3, min(6, 6 + ao - (0 if x < 22 else 1)))
        c.set(x, 23, cedar[idx_lip])

        # Front vertical timber apron thickness (y=24)
        w_idx = max(1, min(4, 3 + (1 if x < 12 else 0) + ao))
        c.set(x, 24, wood[w_idx])

    # Subtle wood dowel joinery accents on slats
    for dx in (7, 26):
        c.set(dx, 18, wood[4]); c.set(dx, 20, wood[4]); c.set(dx, 22, wood[4])

    # Sleek Brushed-Silver Metal End-Caps framing left end (x=2..3) & planter joint (x=31)
    c.vline(2, 18, 24, steel[1])
    for y in range(18, 24):
        c.set(3, y, white[6] if y in (18, 23) else steel[5])
        c.set(31, y, steel[4] if y < 22 else steel[3])
    c.set(3, 24, steel[3]); c.set(31, 24, steel[2])

    # --- Integrated Square White Architectural Planter Box (1 tile: x=32..46, y=15..29) ---
    # 3/4 Top Square Rim (y=15..19, x=32..46)
    c.hline(32, 46, 15, cw[1])
    for y in range(16, 20):
        c.set(32, y, cw[2] if y < 19 else cw[1])
        c.set(33, y, white[6] if y < 19 else white[5])
        c.set(45, y, cw[4] if y < 19 else cw[3])
        c.set(46, y, cw[0])

    # Front top rim of planter at y=19 (bright architectural bevel)
    for x in range(33, 46):
        c.set(x, 19, white[6] if x < 41 else (white[5] if x < 44 else cw[4]))

    # Recessed Planting Well & Rich Bark Mulch Soil + River Pebbles (x=34..44, y=16..18)
    for y in range(16, 19):
        for x in range(34, 45):
            if y == 16:
                c.set(x, y, soil[1] if x % 2 == 0 else soil[2])
            else:
                c.set(x, y, soil[2] if ((x + y) % 2 == 0) else soil[3])
    # Decorative smooth river pebbles on soil corners (subtle natural tone)
    c.set(34, 18, soil[4]); c.set(35, 18, soil[5])
    c.set(43, 18, soil[4]); c.set(44, 17, soil[3])
    # Woody indoor ficus trunk stems rising out of center soil (x=38..40, y=15..17)
    c.set(38, 17, wood[3]); c.set(39, 17, cedar[3]); c.set(40, 17, wood[1])
    c.set(38, 16, cedar[4]); c.set(39, 16, wood[2])

    # Front Vertical White Architectural Planter Facade (y=20..27, x=32..46)
    for y in range(20, 28):
        c.set(32, y, cw[1])
        c.set(46, y, cw[0])
        for x in range(33, 46):
            if y == 20:
                # Crisp under-rim bevel shadow transition
                col = cw[3] if x < 41 else cw[2]
            elif y == 24:
                # Architectural horizontal reveal groove across planter body
                col = cw[2] if x < 42 else cw[1]
            elif y == 25 and 34 <= x <= 44:
                # Crisp sunlit lip right below the architectural reveal
                col = white[6] if x < 39 else white[5]
            else:
                # Smooth top-left to bottom-right architectural shading
                if x < 37:
                    col = white[5] if y < 26 else white[4]
                elif x < 42:
                    col = white[4] if y < 24 else cw[4]
                else:
                    col = cw[3] if y < 25 else cw[2]
            c.set(x, y, col)

    # Recessed Brushed-Steel Plinth Toe-Kick Base (y=28..29, x=32..46)
    for x in range(32, 47):
        if x in (32, 46):
            c.set(x, 28, kuro[1]); c.set(x, 29, kuro[0])
        else:
            c.set(x, 28, steel[3] if x < 38 else (steel[2] if x < 43 else steel[1]))
            c.set(x, 29, kuro[1] if x < 41 else kuro[0])

    # --- Lush Sculpted Rounded Ornamental Foliage ("둥근 관엽 잎", x=31..46, y=5..17) ---
    # Build overlapping rounded leaf clusters (rosettes) for crisp indoor shrub volume
    leaf_Mask: set[tuple[int, int]] = set()
    clusters = [
        # (cx, cy, rx, ry, bias)
        (37.5, 8.0,  4.2, 3.2,  2),  # sunlit upper-left crown
        (41.5, 9.2,  3.8, 3.0,  0),  # upper-right cluster
        (34.2, 11.8, 3.4, 2.8,  1),  # mid-left overhanging rosette
        (43.2, 12.5, 3.2, 2.8, -1),  # mid-right shaded rosette
        (38.5, 12.2, 4.4, 3.2,  1),  # lush central front dome
        (35.8, 14.5, 3.0, 2.2,  0),  # lower-left leaves draping rim
        (41.5, 14.6, 3.0, 2.2, -1),  # lower-right leaves draping rim
    ]
    for y in range(5, 18):
        for x in range(31, 47):
            for cx_f, cy_f, rx_f, ry_f, _ in clusters:
                dx = (x - cx_f) / rx_f
                dy = (y - cy_f) / ry_f
                if dx * dx + dy * dy <= 1.0:
                    if y == 17 and (x < 34 or x > 43):
                        continue
                    leaf_Mask.add((x, y))
                    break

    # Render rounded foliage mass with crisp dark outline & individual glossy rounded leaf pads
    for (x, y) in sorted(leaf_Mask):
        # Check if silhouette boundary pixel (excluding bottom edge touching soil/planter)
        is_edge = any(
            (x + ox, y + oy) not in leaf_Mask
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_edge and y <= 15:
            # Sunlit top-left edge uses dark rich green[0]/fol[1]; shaded right uses fol[0]
            c.set(x, y, fol[1] if (x < 38 and y < 11) else fol[0])
            continue
        if is_edge and y >= 16 and (x <= 33 or x >= 44):
            c.set(x, y, fol[0])
            continue

        # Base directional lighting across dome (top-left bright -> bottom-right deep)
        rel = (x - 35.0) * 0.55 + (y - 7.5) * 0.75
        if rel < 2.2:
            col = fol[5]
        elif rel < 4.5:
            col = grn[4] if ((x + y) % 2 == 0) else fol[4]
        elif rel < 6.8:
            col = fol[3] if ((x * 2 + y) % 3 != 0) else grn[3]
        else:
            col = fol[2] if x < 44 else fol[1]
        c.set(x, y, col)

    # Stamp distinct rounded glossy leaf rosettes (2x2 / 3x2 rounded leaf highlights + deep leaf crevices)
    rounded_leaves = [
        # (lx, ly, hi_col, mid_col, shd_col)
        (36, 7,  fol[6], grn[5], fol[3]),
        (39, 7,  fol[5], grn[4], fol[2]),
        (33, 10, fol[6], grn[5], fol[2]),
        (37, 10, fol[6], grn[4], fol[2]),
        (41, 10, grn[5], fol[4], fol[1]),
        (35, 13, grn[5], grn[4], fol[1]),
        (39, 13, fol[6], grn[4], fol[2]),
        (42, 13, fol[4], grn[3], fol[1]),
        (37, 15, midori[6], grn[4], fol[2]),
    ]
    for lx, ly, hi, mid, shd in rounded_leaves:
        if (lx, ly) in leaf_Mask:
            c.set(lx, ly, hi)
        if (lx + 1, ly) in leaf_Mask:
            c.set(lx + 1, ly, mid)
        if (lx, ly + 1) in leaf_Mask:
            c.set(lx, ly + 1, mid)
        if (lx + 1, ly + 1) in leaf_Mask:
            c.set(lx + 1, ly + 1, shd)

    # Subtle foliage shadow cast onto planter front-left rim & soil
    c.set(36, 17, soil[0]); c.set(37, 17, soil[0]); c.set(41, 17, soil[0])

    return c.save("jp-ogv2-in-ml-bench.png")


# =============================================================================
# 3. jp-ogv2-in-ml-screen.png (128x32, 8x2) - Cinema Screen + Curtains + Glow
# =============================================================================
def gen_cinema_screen() -> Path:
    c = Canvas(128, 32)
    kuro, ink, steel = R["kuro"], R["ink"], R["steel"]
    navy, blue, glass, teal = R["navy"], R["blue"], R["glass"], R["teal"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    yel, org, pnk = R["yellow"], R["orange"], R["pink"]
    red, maple, aka = R["red"], R["maple"], R["aka"]
    grn, fol = R["green"], R["foliage"]
    wood, cha = R["wood"], R["cha"]

    # --- 1. Ambient Wall Light Bloom Outside the Black Bezel ("테 바깥 벽으로 빛이 번진다") ---
    # Sun focal column on screen is around x=82; glow peaks around x=72..94 and tapers outward
    for x in range(11, 117):
        dist_sun = abs(x - 80.0)
        # Top wall light bloom above screen frame (y=1..3)
        if dist_sun < 16:
            c.set(x, 1, navy[1])
            c.set(x, 2, navy[3] if dist_sun < 9 else navy[2])
            c.set(x, 3, blue[3] if dist_sun < 10 else navy[4])
        elif dist_sun < 38:
            if dist_sun < 26:
                c.set(x, 1, navy[0])
            c.set(x, 2, navy[2] if dist_sun < 26 else navy[1])
            c.set(x, 3, navy[3] if dist_sun < 28 else navy[2])
        else:
            c.set(x, 2, navy[0])
            c.set(x, 3, navy[2] if x % 2 == 0 else navy[1])

    # Grounded shadow along bottom of stage apron / curtains (y=30..31)
    for x in range(2, 126):
        c.shadow(x, 30, inner=(4 <= x <= 123))
        if 5 <= x <= 122:
            c.shadow(x, 31, inner=False)

    # Low cinema stage apron / speaker baffle ledge below screen (y=27..29, x=11..116)
    # Catches rich reflected sky/horizon glow right outside the bottom black border!
    for x in range(11, 117):
        dist_sun = abs(x - 82.0)
        if dist_sun < 12:
            top_glow = teal[3] if dist_sun > 6 else glass[4]
            mid_glow = navy[2]
        elif dist_sun < 34:
            top_glow = blue[2] if dist_sun < 22 else navy[3]
            mid_glow = navy[1]
        else:
            top_glow = navy[2] if (16 <= x <= 111) else navy[1]
            mid_glow = kuro[1]
        c.set(x, 27, top_glow)
        c.set(x, 28, mid_glow)
        c.set(x, 29, kuro[0])

    # --- 2. Matte Dark Cinema Screen Masking Border ("검은 테", x=12..115, y=4..26) ---
    c.rect(12, 4, 115, 26, kuro[0])
    # Inner beveled dark aluminum/velvet masking lip (x=13..114, y=5..25)
    c.hline(13, 114, 5, kuro[1])
    c.hline(13, 114, 25, kuro[1])
    c.vline(13, 5, 25, kuro[1])
    c.vline(114, 5, 25, kuro[1])
    # Subtle reflected inner rim bounce near bright horizon (y=13..18 on sides, x=72..92 on bottom)
    for y in range(13, 19):
        c.set(13, y, navy[1])
        c.set(114, y, navy[2])
    for x in range(70, 95):
        c.set(x, 5, navy[1])
        c.set(x, 25, navy[2])

    # --- 3. Bright Projected Widescreen Vista (x=14..113, y=6..24 -> 100x19px) ---
    # Strictly ZERO people, ZERO text! Pure luminous sky, glowing horizon light band,
    # distant misty mountain ridge, and shimmering sunlit sea/coastal reflection.
    sun_x, sun_y = 82.0, 14.2

    for y in range(6, 25):
        for x in range(14, 114):
            dx = x - sun_x
            dy = (y - sun_y) * 1.45
            dist = math.hypot(dx, dy)

            if y <= 16:
                # --- Sky & Luminous Horizon Light Band (y=6..16) ---
                if dist <= 3.4:
                    col = white[6]
                elif dist <= 6.2:
                    col = yel[5] if y >= 13 else cream[6]
                elif y == 16:
                    # Intense continuous horizon light ribbon across entire screen!
                    if abs(dx) < 16:
                        col = white[6] if abs(dx) < 9 else yel[5]
                    elif abs(dx) < 34:
                        col = cream[6] if abs(dx) < 25 else org[5]
                    else:
                        col = cream[5] if (x + y) % 2 == 0 else pnk[5]
                elif y == 15:
                    if abs(dx) < 20:
                        col = yel[5] if abs(dx) < 12 else cream[6]
                    elif abs(dx) < 42:
                        col = cream[6] if abs(dx) < 30 else pnk[5]
                    else:
                        col = glass[6]
                elif y == 14:
                    if abs(dx) < 22:
                        col = cream[6]
                    elif abs(dx) < 46:
                        col = cw[5] if abs(dx) < 34 else glass[6]
                    else:
                        col = glass[5]
                elif y in (12, 13):
                    if dist < 14:
                        col = cw[5] if y == 13 else glass[6]
                    elif abs(dx) < 38:
                        col = glass[6] if y == 13 else blue[5]
                    else:
                        col = glass[5] if y == 13 else blue[4]
                elif y in (9, 10, 11):
                    if dist < 15:
                        col = glass[6] if y == 11 else blue[5]
                    else:
                        col = blue[5] if (y == 11 and abs(dx) < 40) else blue[4]
                else:
                    # Upper stratosphere y=6..8
                    if y == 6:
                        col = blue[3] if abs(dx) > 22 else blue[4]
                    elif y == 7:
                        col = blue[4] if abs(dx) < 38 else blue[3]
                    else:
                        col = blue[4] if abs(dx) > 18 else blue[5]
                c.set(x, y, col)
            else:
                # --- Below Horizon: Distant Misty Ridge + Shimmering Sea & Coastal Greens (y=17..24) ---
                # Gentle natural mountain/island profile on left (x=14..60) & far right (x=97..113)
                ridge_top = 20
                if x < 62:
                    h_wave = (
                        1.8 * math.sin((x - 14) * 0.14)
                        + 1.1 * math.cos((x - 20) * 0.27)
                        + (1.2 if 26 <= x <= 46 else 0.4)
                    )
                    ridge_top = int(round(18.6 - max(0.0, h_wave)))
                elif x > 96:
                    h_wave = 1.6 * math.sin((x - 96) * 0.22) + 0.6
                    ridge_top = int(round(18.8 - max(0.0, h_wave)))

                if (x < 62 or x > 96) and ridge_top <= y <= 19:
                    # Smooth atmospheric misty azure/viridian distant hills catching rim light
                    if y == ridge_top and abs(dx) < 36:
                        col = teal[4] if x > 48 else glass[4]
                    elif y == ridge_top:
                        col = blue[3] if x < 34 else teal[3]
                    else:
                        col = teal[3] if x > 42 else blue[3]
                else:
                    # Luminous sea & coastal horizon bands (y=17..24)
                    # Horizontal water shimmer bars beneath sun_x=82 (no diagonal dither!)
                    half_span = {18: 5, 19: 7, 20: 6, 21: 8, 22: 5, 23: 3}.get(y, 0)
                    adx = abs(int(round(dx)))
                    in_glint = (
                        half_span > 0
                        and adx <= half_span
                        and not (y in (19, 21) and adx in (half_span - 1,))
                        and not (y == 22 and adx == 3)
                    )
                    if y == 17:
                        col = yel[5] if abs(dx) < 11 else (glass[6] if abs(dx) < 28 else teal[5])
                    elif in_glint:
                        col = white[6] if (y <= 19 and adx <= 3) else (yel[5] if y <= 21 else cream[5])
                    elif y in (18, 19):
                        col = glass[5] if abs(dx) < 24 else teal[4]
                    elif y in (20, 21):
                        # Sunlit emerald coastal shoals / rolling green horizon
                        if x < 54 or x > 100:
                            col = fol[5] if (y == 20 and (x % 6 in (1, 2))) else grn[4]
                        else:
                            col = teal[4] if y == 20 else grn[4]
                    else:
                        # Rich foreground emerald & deep teal cinema bottom band (y=22..24)
                        if x < 58 or x > 98:
                            col = grn[3] if y < 24 else teal[2]
                        else:
                            col = teal[3] if y < 24 else teal[2]
                c.set(x, y, col)

    # Sculpted sunlit cumulus/cirrus cloud wisps in the cinema sky (zero characters/letters!)
    cloud_banks = [
        # (x0, y0, width)
        (22, 10, 13),
        (26, 9,  7),
        (45, 11, 15),
        (49, 10, 8),
        (95, 10, 12),
        (99, 9,  6),
    ]
    for cx0, cy0, cw_len in cloud_banks:
        for dx_c in range(cw_len):
            xx = cx0 + dx_c
            if 15 <= xx <= 112:
                edge = dx_c in (0, cw_len - 1)
                c.set(xx, cy0, cw[5] if edge else white[6])
                if not edge and cy0 + 1 <= 13:
                    c.set(xx, cy0 + 1, cream[5] if abs(xx - sun_x) < 28 else cw[4])

    # Subtle diagonal projector/solar light rays above & around the sun
    for step in range(4, 9):
        c.set(int(sun_x) - step * 2, max(6, int(sun_y) - step), cw[5] if step < 7 else blue[5])
        c.set(int(sun_x) + step * 2, max(6, int(sun_y) - step), cw[5] if step < 7 else blue[5])

    # --- 4. Flanking Pleated Crimson Velvet Curtains ("양끝 붉은 막 자락") ---
    # Left curtain: x=2..12, y=2..29; Right curtain: x=115..125, y=2..29
    def draw_curtain(x_start: int, is_left: bool) -> None:
        # Top bronze/gold curtain valance rod (y=2..3)
        c.hline(x_start, x_start + 10, 2, wood[1])
        for dx_r in range(11):
            rx = x_start + dx_r
            c.set(rx, 3, yel[4] if dx_r in (1, 5, 9) else cha[4])
        # Gilded outer finial knob
        fin_x = x_start if is_left else x_start + 10
        c.set(fin_x, 2, yel[4]); c.set(fin_x, 3, yel[5])

        # Vertical pleated crimson velvet folds (y=4..29, 11px wide)
        for y in range(4, 30):
            # Subtle gather pinch at gold tieback cord (y=17..18)
            for dx_f in range(11):
                x = x_start + dx_f
                # Distance from screen inner edge (dx_f=10 for left, dx_f=0 for right)
                inner_d = (10 - dx_f) if is_left else dx_f
                outer_d = dx_f if is_left else (10 - dx_f)

                # Scalloped bottom velvet drape hem at y=29
                if y == 29 and (dx_f % 4 == 3):
                    continue

                if outer_d == 0:
                    col = maple[0]
                elif inner_d == 0:
                    # Inner edge directly kissed by bright screen projection light!
                    if 10 <= y <= 21:
                        col = pnk[4] if (13 <= y <= 17) else red[5]
                    else:
                        col = red[4] if y < 27 else maple[2]
                elif inner_d == 1:
                    col = red[4] if (11 <= y <= 19) else red[3]
                else:
                    # Rich vertical 3-pleat velvet wave
                    pleat = dx_f % 3
                    if pleat == 1:
                        col = red[3] if y < 23 else maple[4]
                    elif pleat == 2:
                        col = maple[3] if y < 25 else maple[2]
                    else:
                        col = maple[1] if y > 6 else maple[0]

                # Top under-valance shadow at y=4 & scalloped hem shadow at y=28..29
                if y == 4 and inner_d > 0:
                    col = maple[1] if outer_d > 0 else maple[0]
                elif y == 29:
                    col = maple[0]
                c.set(x, y, col)

        # Ornamental gold braided curtain tieback band at y=17
        for dx_t in range(1, 10):
            tx = x_start + dx_t
            c.set(tx, 17, yel[4] if dx_t % 2 == 1 else cha[5])
        tassel_x = (x_start + 7) if is_left else (x_start + 3)
        c.set(tassel_x, 18, yel[5]); c.set(tassel_x, 19, yel[3])

    draw_curtain(2, is_left=True)
    draw_curtain(115, is_left=False)

    return c.save("jp-ogv2-in-ml-screen.png")


# =============================================================================
# 4. jp-ogv2-in-of-stool.png (16x16, 1x1) - Round Green 4-Leg Office Stool
# =============================================================================
def gen_office_stool() -> Path:
    c = Canvas(16, 16)
    grn, teal, fol = R["green"], R["teal"], R["foliage"]
    steel, kuro, white = R["steel"], R["kuro"], R["white"]

    # --- Ground Contact Shadow (elliptical under 4 legs, y=12..15, x=3..14) ---
    for y in range(12, 16):
        for x in range(3, 15):
            dx = (x - 8.3) / 5.4
            dy = (y - 13.5) / 1.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                c.shadow(x, y, inner=(d2 < 0.58))

    # --- Four Tubular Steel Legs + Circular Footrest Ring (y=8..13) ---
    # Two rear inner legs in 3/4 depth (x=6 and x=9, y=8..12)
    for y in range(8, 12):
        c.set(6, y, steel[2])
        c.set(9, y, steel[1])
    c.set(6, 12, kuro[1]); c.set(9, 12, kuro[0])

    # Circular welded steel footrest ring connecting all 4 legs (y=11, x=4..11)
    ring_cols = [steel[2], steel[5], steel[4], steel[5], steel[4], steel[3], steel[2], steel[1]]
    for dx, col in enumerate(ring_cols):
        c.set(4 + dx, 11, col)

    # Front-left steel leg (x=3..4, y=8..13) & Front-right steel leg (x=11..12, y=8..13)
    for y in range(8, 13):
        # Front-left leg with bright chrome left-front specular
        c.set(3, y, steel[1] if y > 8 else kuro[1])
        c.set(4, y, white[5] if y == 10 else (steel[6] if y < 12 else steel[4]))
        # Front-right leg in cool brushed steel
        c.set(11, y, steel[4] if y < 11 else steel[3])
        c.set(12, y, steel[1] if y < 11 else kuro[0])
    # Rubber floor glides on front legs (y=13)
    c.set(3, 13, kuro[0]); c.set(4, 13, kuro[2])
    c.set(11, 13, kuro[1]); c.set(12, 13, kuro[0])

    # Under-seat dark steel mounting plate (y=8, x=5..10)
    c.hline(5, 10, 8, kuro[1])
    c.set(6, 8, steel[2]); c.set(7, 8, steel[3])

    # --- Plump Round Green Upholstered Seat Cushion (x=2..13, y=1..7) ---
    # Row y=1: top curved crown outline (x=5..10)
    c.hline(5, 10, 1, grn[1])
    c.set(9, 1, teal[0]); c.set(10, 1, teal[0])

    # Row y=2 (x=3..12): sunlit top-left cushion dome
    row2 = [grn[1], grn[4], grn[5], fol[6], grn[5], grn[4], grn[3], teal[2], teal[1], teal[0]]
    for dx, col in enumerate(row2):
        c.set(3 + dx, 2, col)

    # Row y=3 (x=2..13): wide round seat top with specular vinyl/fabric sheen
    row3 = [grn[1], grn[4], grn[5], fol[6], grn[5], grn[4], grn[4], grn[3], teal[2], teal[2], grn[1], teal[0]]
    for dx, col in enumerate(row3):
        c.set(2 + dx, 3, col)

    # Row y=4 (x=2..13): lush mid-cushion top plane
    row4 = [grn[1], grn[4], grn[4], grn[5], grn[4], grn[4], grn[3], grn[3], teal[2], teal[2], grn[1], teal[0]]
    for dx, col in enumerate(row4):
        c.set(2 + dx, 4, col)

    # Row y=5 (x=2..13): stitched upholstery piping welt along front-top rim!
    row5 = [teal[0], grn[3], grn[5], grn[5], grn[5], grn[4], grn[4], grn[3], teal[3], teal[2], teal[1], teal[0]]
    for dx, col in enumerate(row5):
        c.set(2 + dx, 5, col)

    # Row y=6 (x=2..13): plump 3/4 vertical front cushion band
    row6 = [teal[0], grn[2], grn[3], grn[3], grn[2], grn[2], teal[2], teal[2], teal[1], grn[1], teal[0], teal[0]]
    for dx, col in enumerate(row6):
        c.set(2 + dx, 6, col)

    # Row y=7 (x=3..12): lower rounded cushion tuckoutline
    row7 = [teal[0], teal[1], grn[1], grn[1], teal[1], teal[1], teal[0], teal[0], teal[0], teal[0]]
    for dx, col in enumerate(row7):
        c.set(3 + dx, 7, col)

    return c.save("jp-ogv2-in-of-stool.png")


# =============================================================================
# 5. jp-ogv2-in-of-copier.png (16x32, 1x2) - Office MFP Copier (3 Drawers + Side Tray)
# =============================================================================
def gen_office_copier() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro = R["steel"], R["kuro"]
    blue, glass, teal = R["blue"], R["glass"], R["teal"]
    grn, yel, org = R["green"], R["yellow"], R["orange"]

    # --- Ground Contact Shadow (bottom & right edge, y=25..31, x=2..15) ---
    for y in range(28, 32):
        for x in range(3, 16):
            if y == 31 and (x < 4 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 14))
    for y in range(22, 29):
        c.shadow(15, y, inner=False)

    # --- Main Copier Chassis Outline & Base Casters (x=2..14, y=4..29) ---
    # Base chassis & twin front office caster wheels (y=29)
    c.hline(3, 13, 29, kuro[1])
    c.set(3, 29, kuro[2]); c.set(4, 29, steel[2])   # left caster wheel
    c.set(12, 29, steel[2]); c.set(13, 29, kuro[0]) # right caster wheel

    # --- 1. Top ADF / Flatbed Document Cover ("윗면에 원고 덮개", y=4..10, x=2..14) ---
    c.hline(3, 13, 4, cw[0])
    # Raised ADF document feeder block on left-top (x=3..9, y=5..8) + flatbed lid right (x=10..13)
    for y in range(5, 9):
        c.set(2, y, cw[1])
        c.set(14, y, cw[0])
        for x in range(3, 14):
            if x <= 7:
                # Sunlit raised ADF feeder cover
                col = white[6] if (x + y < 12) else white[5]
            elif x == 8:
                # Slanted ADF document feed chute + silver paper guide
                col = steel[4] if y in (6, 7) else cw[3]
            elif x == 9:
                # 1px cast shadow of raised ADF onto right flatbed surface
                col = cw[2] if y > 5 else cw[3]
            else:
                # Smooth white flatbed lid top plane
                col = white[5] if x < 12 else cw[4]
            c.set(x, y, col)

    # Crisp scanner lid front bevel (y=9) & dark scanner glass platen seam (y=10)
    c.set(2, 9, cw[1]); c.set(14, 9, cw[0])
    for x in range(3, 14):
        c.set(x, 9, white[6] if x < 10 else white[5])
    # Lid lift handle indent in center-front (x=6..9, y=10)
    c.set(2, 10, steel[1]); c.set(14, 10, kuro[1])
    for x in range(3, 14):
        c.set(x, 10, steel[2] if 6 <= x <= 9 else cw[2])

    # --- 2. Front Angled Control Panel + Sky-Blue LCD ("앞쪽 조작판(작은 하늘색 화면)", y=11..13) ---
    for y in range(11, 14):
        c.set(2, y, steel[1])
        c.set(14, y, kuro[0])
        for x in range(3, 14):
            c.set(x, y, kuro[2] if y == 11 else steel[1])

    # Glowing Sky-Blue LCD Touchscreen (x=4..8, y=11..12)
    c.set(4, 11, glass[6]); c.set(5, 11, white[6]); c.set(6, 11, glass[6]); c.set(7, 11, blue[5]); c.set(8, 11, blue[4])
    c.set(4, 12, blue[5]);  c.set(5, 12, glass[5]); c.set(6, 12, blue[5]);  c.set(7, 12, blue[4]); c.set(8, 12, blue[3])

    # Tactile buttons & LEDs beside LCD: keypad dots, green Start button, amber Stop button
    c.set(10, 11, cw[4]); c.set(11, 11, cw[3]); c.set(12, 11, cw[3])
    c.set(10, 12, grn[5])   # glowing green Start key
    c.set(12, 12, yel[5])   # crisp amber Stop/Wake key
    # Bright front console bevel lip at y=13
    for x in range(3, 14):
        c.set(x, 13, cw[4] if x < 10 else cw[3])

    # --- 3. Recessed Center Exit Bay + Protruding Side Catch Tray ("옆에 출력 받침", y=14..17) ---
    # Protruding Left Side Output / Finisher Catch Wing (x=0..2, y=14..17)
    c.set(0, 14, steel[4]); c.set(0, 15, kuro[1])
    c.set(1, 14, steel[5]); c.set(1, 15, steel[3]); c.set(1, 16, kuro[1])
    c.set(2, 14, steel[4]); c.set(2, 15, white[5]); c.set(2, 16, steel[2]); c.set(2, 17, kuro[1])

    # Recessed dark in-body paper delivery cavity (x=3..11, y=14..17) + right column (x=12..14)
    for y in range(14, 18):
        for x in range(3, 12):
            if y == 14:
                c.set(x, y, kuro[0] if x < 10 else kuro[1])
            elif y == 17:
                c.set(x, y, steel[2] if x < 9 else steel[1])
            else:
                c.set(x, y, kuro[1] if x > 8 else steel[1])
        # Right structural support column connecting scanner to base (x=12..14)
        c.set(12, y, cw[3] if y < 16 else cw[2])
        c.set(13, y, cw[3])
        c.set(14, y, cw[0])

    # Crisp printed white A4 paper sheet resting in output bay (x=3..8, y=15..16)
    c.hline(3, 8, 15, white[6])
    c.set(5, 15, cw[3]); c.set(7, 15, cw[3])  # tiny printed text line hint!
    c.hline(3, 7, 16, white[4])

    # --- 4. Three Stacked Paper Cassette Drawers ("몸통에 용지함 서랍 셋", y=18..28, x=2..14) ---
    # Drawer 1: y=18..20 (seam y=21)
    # Drawer 2: y=22..24 (seam y=25)
    # Drawer 3: y=26..28
    drawers = [
        (18, blue[4]),   # Drawer 1 + sky-blue A4 size badge
        (22, teal[4]),   # Drawer 2 + teal B4 size badge
        (26, org[4]),    # Drawer 3 + orange A3 size badge
    ]
    for dy0, badge_col in drawers:
        for ry in range(3):
            y = dy0 + ry
            c.set(2, y, cw[1])
            c.set(14, y, cw[0])
            for x in range(3, 14):
                if ry == 0:
                    # Crisp 3/4 top edge highlight of each cassette drawer
                    col = white[6] if x < 9 else (white[5] if x < 12 else cw[4])
                elif ry == 1:
                    # Centered recessed finger-pull handle (x=6..9) + right paper-size badge (x=12)
                    if 6 <= x <= 9:
                        col = steel[2] if x in (6, 9) else kuro[2]
                    elif x == 12:
                        col = badge_col
                    else:
                        col = white[5] if x < 8 else (white[4] if x < 11 else cw[3])
                else:
                    # Lower drawer face + bright handle lip highlight under pocket
                    if 6 <= x <= 9:
                        col = white[6] if x < 9 else white[5]
                    else:
                        col = white[4] if x < 7 else (cw[4] if x < 11 else cw[3])
                c.set(x, y, col)
        # Horizontal shadow reveal seam below drawers 1 & 2
        if dy0 + 3 <= 25:
            seam_y = dy0 + 3
            c.set(2, seam_y, steel[1]); c.set(14, seam_y, kuro[1])
            c.hline(3, 13, seam_y, cw[1])
            c.hline(6, 9, seam_y, steel[2])

    return c.save("jp-ogv2-in-of-copier.png")


# =============================================================================
# 6. jp-ogv2-in-of-desk-e.png (16x32, 1x2) - East-Seating Island Office Desk
# =============================================================================
def gen_office_desk_e() -> Path:
    c = Canvas(16, 32)
    white, cw, conc = R["white"], R["coolwhite"], R["concrete"]
    steel, kuro, pave = R["steel"], R["kuro"], R["pavement"]
    blue, glass = R["blue"], R["glass"]
    yel, cream = R["yellow"], R["cream"]

    # --- Ground Contact Shadow (bottom & east/right edge, y=28..31, x=2..15) ---
    for y in range(28, 32):
        for x in range(2, 16):
            if y == 31 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 14))
    for y in range(23, 29):
        c.shadow(15, y, inner=False)

    # --- Modern Brushed-Steel Desk Base, Leg & Pedestal (y=24..29, x=1..14) ---
    # Under-top shadow reveal (y=24)
    c.hline(1, 14, 24, kuro[1])

    # Left steel leg (x=1..2, y=24..29)
    for y in range(25, 29):
        c.set(1, y, steel[1])
        c.set(2, y, steel[5] if y < 27 else steel[4])
    c.set(1, 29, kuro[0]); c.set(2, 29, kuro[1])

    # Recessed modesty panel & open knee-space (x=3..7, y=25..28, smooth shaded steel)
    for y in range(25, 29):
        for x in range(3, 8):
            if y == 25:
                c.set(x, y, kuro[2])
            elif y == 28:
                c.set(x, y, kuro[0])
            else:
                c.set(x, y, pave[2] if x < 6 else steel[2])

    # Right under-desk steel drawer pedestal (x=8..14, y=25..29, matching legacy footprint)
    for y in range(25, 29):
        c.set(8, y, steel[2])
        c.set(14, y, kuro[0])
        for x in range(9, 14):
            if y == 25:
                col = steel[4] if x < 13 else steel[3]
            elif y == 26:
                # Sleek brushed-chrome drawer handle bar (x=10..12)
                col = white[5] if 10 <= x <= 12 else steel[3]
            elif y == 27:
                col = kuro[2] if 10 <= x <= 12 else pave[3]
            else:
                col = pave[2] if x < 12 else steel[2]
            c.set(x, y, col)
    c.hline(8, 14, 29, kuro[1])
    c.set(14, 29, kuro[0])

    # --- Light Cool-Grey Desktop Surface ("연회색 상판", x=1..14, y=15..23) ---
    # Back outline y=15 & front bullnose edge y=23
    c.hline(1, 14, 15, cw[1])
    for y in range(16, 23):
        c.set(1, y, cw[2] if y < 21 else cw[1])
        c.set(14, y, cw[1])  # East edge where worker sits!
        for x in range(2, 14):
            # Subtle eastward cyan/sky screen glow cast onto the light-grey desktop (x=6..9, y=16..19)
            if 6 <= x <= 8 and 16 <= y <= 19:
                col = glass[6] if (x == 6 and y in (17, 18)) else cw[5]
            elif x <= 5 and y >= 19:
                # Soft shadow behind/around monitor stand on west side
                col = cw[3] if y > 20 else cw[2]
            else:
                # Smooth light cool-grey laminate with top-left sheen
                col = white[5] if (x + y < 25) else (cw[4] if x < 11 else cw[3])
            c.set(x, y, col)

    # Front bullnose edge of light-grey desktop (y=23, x=1..14)
    c.set(1, 23, cw[1]); c.set(14, 23, steel[1])
    for x in range(2, 14):
        c.set(x, 23, white[5] if x < 8 else (cw[4] if x < 12 else cw[3]))

    # --- East-Side Desktop Accessories ("동쪽에 키보드·메모", worker sits on East facing West) ---
    # 1) Wireless mouse at north-east (x=11..12, y=16 — right-hand side when facing West!)
    c.set(11, 16, white[6]); c.set(12, 16, steel[3])

    # 2) N-S Portrait-Oriented Slim Office Keyboard along East edge (x=10..12, y=17..21)
    # Framed in dark slate bezel (x=10..12) with crisp silver/white key rows
    for ky in range(17, 22):
        c.set(10, ky, steel[3] if ky in (17, 21) else white[6])
        c.set(11, ky, cw[3] if ky % 2 == 0 else white[5])
        c.set(12, ky, steel[2])

    # 3) Sticky Note / Memo Pad on South-East ("메모", x=7..8, y=20..21)
    c.set(7, 20, cream[6]); c.set(8, 20, yel[5])
    c.set(7, 21, yel[5]);   c.set(8, 21, yel[4])

    # --- West-Edge Widescreen Monitor in Side/3-4 Profile Facing EAST ("서쪽 가장자리에 모니터") ---
    # Ergonomic dark-metal stand base on west edge (x=2..6, y=18..20)
    c.hline(2, 6, 18, steel[4])
    c.set(2, 18, steel[5]); c.set(6, 18, steel[2])
    c.hline(2, 6, 19, kuro[2])
    c.set(6, 19, kuro[1])
    c.hline(3, 6, 20, cw[2])  # crisp contact shadow on desktop

    # Vertical stand spine & rear VESA neck on far west (x=1..2, y=11..18)
    for y in range(11, 19):
        c.set(1, y, kuro[1])
        c.set(2, y, steel[3] if y < 15 else kuro[2])

    # Slim LCD Panel Housing in 3/4 Side Profile Facing EAST (x=2..6, y=5..17)
    # Top & bottom thin dark bezel (y=5 and y=17)
    c.hline(2, 5, 5, kuro[1])
    c.set(6, 5, navy_col := R["navy"][2])
    c.hline(2, 5, 17, kuro[0])
    c.set(6, 17, kuro[1])

    # West rear casing (x=2..3) + Foreshortened Glowing Screen Face angled East (x=4..5) + East rim glow (x=6)
    for y in range(6, 17):
        # Matte charcoal sculpted rear shell on west side (x=2..3)
        c.set(2, y, kuro[1] if y > 6 else kuro[2])
        c.set(3, y, steel[3] if y == 11 else (kuro[3] if y < 12 else kuro[2]))

        # Glowing sky-blue LCD display surface facing EAST (x=4..5)
        if y in (6, 7):
            # Top UI titlebar glow
            c.set(4, y, blue[4])
            c.set(5, y, glass[5] if y == 7 else blue[5])
        elif y in (8, 9, 10):
            # Bright document/chart window glowing eastward
            c.set(4, y, glass[6] if y == 9 else blue[5])
            c.set(5, y, white[6] if y in (8, 9) else glass[6])
        elif y == 11:
            c.set(4, y, blue[4])
            c.set(5, y, glass[5])
        elif y in (12, 13, 14):
            # Secondary bright UI card
            c.set(4, y, glass[5] if y < 14 else blue[4])
            c.set(5, y, white[6] if y == 13 else glass[6])
        else:
            # Lower desktop wallpaper & taskbar (y=15..16)
            c.set(4, y, blue[3])
            c.set(5, y, blue[4] if y == 15 else teal_taskbar())

        # East-facing screen edge / light-emission rim at x=6 ("화면 빛은 동쪽")
        c.set(6, y, glass[4] if 8 <= y <= 14 else blue[2])

    return c.save("jp-ogv2-in-of-desk-e.png")


def teal_taskbar() -> tuple[int, int, int, int]:
    return R["teal"][3]


def main() -> None:
    funcs = [
        gen_torso_stand,
        gen_mall_bench,
        gen_cinema_screen,
        gen_office_stool,
        gen_office_copier,
        gen_office_desk_e,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
