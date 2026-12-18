#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art redraw for bd-eco-elder-moss-patriarch (96x96).

Sculpts an ancient Beodeul old-growth moss patriarch oak:
- Sweeping asymmetric arched cathedral crown (y=03..48) built exclusively from 8
  overlapping jagged serrated Keyaki/Oak-style 2-5px leaf-tuft bough shelves
  (zero blob/ellipse primitives, zero boxy rectangular cushion, zero 2x2 holes).
- 4 graceful tapered curtains of sunlit-sage beard moss hanging organically from
  lower bough undersides (y=36..62).
- Colossal gnarled cylindrical trunk (y=38..90) with 45-deg top-left bark planes,
  asymmetric cavernous root hollow, splayed 3/4 root buttresses, mossy slate
  stones, velvet root-moss cushions, amber bracket fungi, and 2px grounded shadow.
- 100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

W, H = 96, 96

# Locked 24-color Beodeul Oak Ecosystem palette (RGBA)
TR = (0, 0, 0, 0)

# Foliage & moss ramp (dark -> bright)
F0 = (0x07, 0x1D, 0x1B, 255)  # #071d1b deepest occlusion & 2px grounded shadow
F1 = (0x13, 0x31, 0x20, 255)  # #133120 deep forest crevice / bough underside
F2 = (0x25, 0x4D, 0x2C, 255)  # #254d2c cool shaded green foliage
F3 = (0x36, 0x63, 0x24, 255)  # #366324 rich oak leaf midtone
F4 = (0x58, 0x79, 0x37, 255)  # #587937 warm sunlit olive leaf plane
F5 = (0x94, 0xB3, 0x53, 255)  # #94b353 sunlit top-left lime-olive leaf crest

# Bark & wood ramp (dark -> bright)
B0 = (0x2E, 0x20, 0x16, 255)  # #2e2016 shaded right bark & root underside
B1 = (0x4C, 0x36, 0x20, 255)  # #4c3620 deep umber bark furrow / shaded flank
B2 = (0x70, 0x50, 0x2E, 255)  # #70502e warm mid-brown furrowed oak bark
B3 = (0x96, 0x70, 0x42, 255)  # #967042 sunlit top-left bark ridge & root crest

# Mossy slate stone & sunlit sage-lichen ramp
S0 = (0x2B, 0x39, 0x34, 255)  # #2b3934 deep slate shadow
S1 = (0x6F, 0x7C, 0x78, 255)  # #6f7c78 shaded slate stone
S2 = (0x92, 0x94, 0x91, 255)  # #929491 mid slate stone
S3 = (0xB4, 0xC8, 0xB0, 255)  # #b4c8b0 pale sunlit sage-moss / stone bevel
S4 = (0xD9, 0xD2, 0xBE, 255)  # #d9d2be warm sunlit stone crest

# Amber bracket fungi ramp
M0 = (0x8C, 0x2A, 0x24, 255)  # #8c2a24 mahogany bracket underside
M1 = (0xA2, 0x5A, 0x30, 255)  # #a25a30 russet amber rim
M2 = (0xDC, 0x9F, 0x5C, 255)  # #dc9f5c golden amber shelf cap
M3 = (0xFF, 0xF0, 0xC0, 255)  # #fff0c0 cream sunlit shelf lip


class PixelCanvas:
    def __init__(self, w: int = W, h: int = H) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TR for _ in range(w)] for _ in range(h)
        ]

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TR

    def hspan(
        self, y: int, x0: int, x1: int, col: tuple[int, int, int, int], only_opaque: bool = False
    ) -> None:
        if not (0 <= y < self.h):
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            if not only_opaque or self.px[y][x][3] > 0:
                self.px[y][x] = col

    def poly_rows(
        self,
        ox: int,
        oy: int,
        rows: list[tuple[int, int, int]],
        col: tuple[int, int, int, int],
        only_opaque: bool = False,
    ) -> None:
        """Draw a stepped horizontal-tuft polygon from (dy, dx0, dx1) integer spans."""
        for dy, dx0, dx1 in rows:
            self.hspan(oy + dy, ox + dx0, ox + dx1, col, only_opaque=only_opaque)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), TR)
        flat: list[tuple[int, int, int, int]] = []
        for row in self.px:
            flat.extend(row)
        img.putdata(flat)
        return img


# Stepped serrated oak/keyaki leaf-tuft templates (3-11px wide, 2-5px tall).
# Asymmetric jagged horizontal leaf tips prevent boxy walls or smooth ovals.
TUFT_SHAPES: dict[str, list[tuple[int, int, int]]] = {
    # Wide serrated oak leaf spray (left tip sticks out)
    "spray_l": [
        (0, 2, 6),
        (1, 0, 8),
        (2, 1, 9),
        (3, 3, 7),
    ],
    # Wide serrated oak leaf spray (right tip sticks out)
    "spray_r": [
        (0, 2, 6),
        (1, 0, 8),
        (2, 1, 10),
        (3, 2, 7),
    ],
    # Arched crest tuft for bough peaks
    "crest_a": [
        (0, 2, 5),
        (1, 0, 7),
        (2, 1, 8),
        (3, 2, 6),
    ],
    # Stepped diagonal leaf wing (flaring down-left)
    "wing_l": [
        (0, 3, 7),
        (1, 1, 8),
        (2, 0, 6),
        (3, 2, 5),
    ],
    # Stepped diagonal leaf wing (flaring down-right)
    "wing_r": [
        (0, 1, 5),
        (1, 0, 7),
        (2, 2, 8),
        (3, 3, 6),
    ],
    # Medium 2-4px crisp leaf cluster for internal value planes
    "clump_m": [
        (0, 1, 4),
        (1, 0, 5),
        (2, 1, 4),
    ],
    # Compact 3-5px sunlit top-left leaf crest
    "lit_l": [
        (0, 1, 4),
        (1, 0, 4),
        (2, 0, 2),
    ],
    # Compact horizontal leaf shelf accent
    "lip_h": [
        (0, 1, 4),
        (1, 0, 5),
    ],
    # Jagged lower fringe tooth
    "fringe": [
        (0, 0, 5),
        (1, 1, 4),
        (2, 2, 3),
    ],
}


def stamp_tuft(
    c: PixelCanvas,
    x: int,
    y: int,
    kind: str,
    col: tuple[int, int, int, int],
    only_opaque: bool = False,
) -> None:
    c.poly_rows(x, y, TUFT_SHAPES[kind], col, only_opaque=only_opaque)


def sculpt_trunk_and_roots(c: PixelCanvas) -> None:
    """Sculpt massive gnarled cylindrical trunk (y=36..91), spreading upper limbs,
    asymmetric cavernous root hollow, and 5 splayed 3/4 root buttresses."""

    # 1. Upper spreading patriarch limbs disappearing into dark canopy underside (y=34..48)
    # Left massive limb reaching toward Boughs 4 & 5
    left_limb = [
        (35, 19, 27), (36, 20, 29), (37, 21, 31), (38, 22, 33),
        (39, 23, 35), (40, 24, 36), (41, 25, 37), (42, 26, 38),
        (43, 27, 39), (44, 28, 40),
    ]
    for y, x0, x1 in left_limb:
        c.hspan(y, x0, x1, B0 if y < 40 else B1)
    # Filtered sunlight catching left shoulder of left limb
    for y, x0, x1 in [(41, 26, 29), (42, 27, 31), (43, 28, 33), (44, 28, 34)]:
        c.hspan(y, x0, x1, B2)

    # Center trunk crown fork (y=36..45)
    for y in range(36, 46):
        c.hspan(y, 35 - (y - 36) // 3, 59 + (y - 36) // 4, B0 if y < 41 else B1)

    # Right heavy limb reaching up-right toward Boughs 6 & 7 (y=37..47)
    right_limb = [
        (37, 65, 74), (38, 63, 73), (39, 61, 72), (40, 60, 71),
        (41, 59, 70), (42, 58, 69), (43, 57, 68), (44, 57, 67),
        (45, 57, 67),
    ]
    for y, x0, x1 in right_limb:
        c.hspan(y, x0, x1, B0)

    # 2. Main gnarled cylindrical trunk core (y=44..72) + gnarled right burl stub (y=50..59)
    trunk_bounds: dict[int, tuple[int, int]] = {
        44: (28, 66),
        45: (28, 66),
        46: (29, 66),
        47: (29, 65),
        48: (29, 66),
        49: (29, 67),
        50: (28, 70),
        51: (28, 73),  # gnarled right broken limb stub / ancient burl flares out!
        52: (28, 75),
        53: (28, 74),
        54: (28, 73),
        55: (27, 71),
        56: (27, 70),
        57: (27, 69),
        58: (27, 68),
        59: (26, 68),
        60: (26, 68),
        61: (25, 69),
        62: (25, 69),
        63: (24, 70),
        64: (23, 71),
        65: (22, 72),
        66: (21, 73),
        67: (20, 74),
        68: (19, 76),
        69: (18, 78),
        70: (17, 79),
    }

    for y, (x0, x1) in trunk_bounds.items():
        w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, w - 1)
            # Under-canopy cast shadow collar at top of trunk (y=44..47)
            if y <= 46:
                col = B1 if rel < 0.34 else B0
            elif y == 47:
                col = B2 if 0.06 <= rel < 0.28 else (B1 if rel < 0.56 else B0)
            else:
                # 45-deg top-left cylindrical shading across trunk girth
                if x == x0:
                    col = B1  # crisp 1px warm umber left contour
                elif rel < 0.24:
                    col = B3  # sunlit left cylinder face
                elif rel < 0.54:
                    col = B2  # furrowed mid-brown center
                elif rel < 0.80:
                    col = B1  # shaded right-center flank
                else:
                    col = B0  # deep right cylinder shadow
            c.put(x, y, col)

    # Sculpt the right gnarled burl / broken ancient limb stub (x=65..75, y=50..57)
    for x in range(66, 74):
        c.put(x, 51, B2 if x <= 71 else B1)
    for x in range(67, 75):
        c.put(x, 52, B3 if 68 <= x <= 70 else (B2 if x <= 73 else B1))
    for x in range(66, 74):
        c.put(x, 53, B1 if x <= 71 else B0)
    for x in range(66, 72):
        c.put(x, 54, B0)

    # Diagonal twisting bark furrows & sunlit gnarled bark plates on main trunk (y=47..69)
    # Left sunlit bark plates (2-5px clusters, broken by diagonal B2/B1 crevices)
    furrow_lines_b1 = [
        #Twisted furrow A (spiraling down-left from center-top toward left buttress)
        (36, 47), (36, 48), (35, 49), (35, 50), (34, 51), (34, 52),
        (33, 53), (33, 54), (32, 55), (32, 56), (31, 57), (31, 58),
        (30, 59), (30, 60), (29, 61), (28, 62),
        # Twisted furrow B (mid-left deep bark crease)
        (43, 47), (43, 48), (42, 49), (42, 50), (42, 51), (41, 52),
        (41, 53), (40, 54), (40, 55), (39, 56), (39, 57), (38, 58),
        (38, 59), (37, 60), (37, 61), (36, 62), (35, 63),
        # Central-right arch furrow splitting around the hollow
        (49, 48), (49, 49), (50, 50), (50, 51), (50, 52), (51, 53),
        (51, 54), (52, 55), (52, 56), (53, 57), (53, 58), (54, 59),
        (55, 60), (55, 61), (56, 62), (57, 63),
        # Right deep bark crevice
        (57, 48), (58, 49), (58, 50), (59, 51), (59, 52), (60, 53),
        (60, 54), (61, 55), (61, 56),
    ]
    for fx, fy in furrow_lines_b1:
        c.put(fx, fy, B1)
        c.put(fx + 1, fy, B1 if fx < 52 else B0)

    # Raised sunlit B3 bark ridge plates beside the furrows (2-4px wide x 3-6px tall)
    lit_bark_plates = [
        # Upper-left lit plate
        (30, 48, 33, 53),
        (29, 54, 31, 60),
        # Mid-left twisted rib catching strong top-left light
        (37, 49, 40, 54),
        (35, 55, 38, 61),
        (34, 62, 38, 67),
        # Center-arch crest catching light above the root cavern
        (44, 51, 47, 56),
        (43, 57, 46, 62),
        # Subtle warm B2 plates on right-mid trunk so right half has rich bark grain
    ]
    for x0, y0, x1, y1 in lit_bark_plates:
        for yy in range(y0, y1 + 1):
            c.hspan(yy, x0, x1, B3)

    mid_bark_plates = [
        (52, 49, 55, 54),
        (54, 55, 57, 60),
        (57, 61, 61, 66),
    ]
    for x0, y0, x1, y1 in mid_bark_plates:
        for yy in range(y0, y1 + 1):
            c.hspan(yy, x0, x1, B2)

    # 3. Five Asymmetric Splayed 3/4 Root Buttresses (y=66..91)
    # Root 1: Far-left high splayed root sweeping out to (10..17, 80..83)
    root1_rows = [
        (68, 18, 25), (69, 17, 24), (70, 16, 24), (71, 15, 23),
        (72, 14, 22), (73, 13, 21), (74, 12, 20), (75, 11, 19),
        (76, 10, 18), (77, 10, 17), (78, 9, 16), (79, 9, 15),
        (80, 9, 14), (81, 10, 13),
    ]
    for y, x0, x1 in root1_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.put(x, y, B2 if y < 78 else B1)
            elif x <= x0 + 3:
                c.put(x, y, B3)
            elif x <= x1 - 2:
                c.put(x, y, B2)
            else:
                c.put(x, y, B1 if y < 76 else B0)

    # Root 2: Front-left sweeping buttress sweeping down to (19..28, 86..89)
    root2_rows = [
        (68, 22, 33), (69, 22, 33), (70, 21, 32), (71, 21, 32),
        (72, 20, 32), (73, 20, 31), (74, 20, 31), (75, 19, 31),
        (76, 19, 30), (77, 19, 30), (78, 19, 30), (79, 18, 29),
        (80, 18, 29), (81, 18, 29), (82, 18, 28), (83, 18, 28),
        (84, 18, 28), (85, 19, 27), (86, 19, 27), (87, 20, 26),
        (88, 21, 25),
    ]
    for y, x0, x1 in root2_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.put(x, y, B1)
            elif x <= x0 + 3:
                c.put(x, y, B3 if y < 86 else B2)
            elif x <= x1 - 3:
                c.put(x, y, B2)
            elif x <= x1 - 1:
                c.put(x, y, B1)
            else:
                c.put(x, y, B0)

    # Dark recessed bark crotch between Root 1 & Root 2 (y=68..79) and Root 2 & Root 3 (y=68..83)
    for y in range(68, 80):
        c.hspan(y, 17, 23, B0 if y < 76 else F0)
    for y in range(68, 85):
        c.hspan(y, 27, 33, B0 if y < 80 else F0)

    # Re-stamp Root 1 & Root 2 foreground ridges cleanly over the recessed crotch shadow
    for y, x0, x1 in root1_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.put(x, y, B2 if y < 78 else B1)
            elif x <= x0 + 3:
                c.put(x, y, B3)
            elif x <= x1 - 2:
                c.put(x, y, B2)
            else:
                c.put(x, y, B1 if y < 76 else B0)

    for y, x0, x1 in root2_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.put(x, y, B1)
            elif x <= x0 + 3:
                c.put(x, y, B3 if y < 86 else B2)
            elif x <= x1 - 3:
                c.put(x, y, B2)
            elif x <= x1 - 1:
                c.put(x, y, B1)
            else:
                c.put(x, y, B0)

    # Root 3: Grand center-left foreground twisted pillar buttress (forms lit left arch of hollow)
    root3_rows = [
        (63, 35, 46), (64, 35, 46), (65, 34, 45), (66, 34, 45),
        (67, 34, 44), (68, 33, 44), (69, 33, 44), (70, 33, 43),
        (71, 33, 43), (72, 33, 43), (73, 33, 43), (74, 32, 42),
        (75, 32, 42), (76, 32, 42), (77, 32, 42), (78, 32, 42),
        (79, 32, 42), (80, 32, 42), (81, 31, 42), (82, 31, 42),
        (83, 31, 42), (84, 31, 42), (85, 31, 42), (86, 32, 41),
        (87, 32, 41), (88, 33, 41), (89, 33, 40), (90, 34, 39),
    ]
    for y, x0, x1 in root3_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.put(x, y, B1)
            elif x <= x0 + 4:
                c.put(x, y, B3 if y < 88 else B2)
            elif x <= x1 - 3:
                c.put(x, y, B2)
            elif x == x1 - 2:
                c.put(x, y, B1)
            else:
                c.put(x, y, B0)

    # Root 4: Heavy center-right buttress framing right side of root cavern (sweeps to x=59..69, y=89)
    root4_rows = [
        (63, 51, 64), (64, 52, 65), (65, 53, 65), (66, 53, 66),
        (67, 54, 66), (68, 54, 67), (69, 55, 67), (70, 55, 68),
        (71, 55, 68), (72, 56, 68), (73, 56, 69), (74, 56, 69),
        (75, 56, 69), (76, 57, 70), (77, 57, 70), (78, 57, 70),
        (79, 57, 70), (80, 58, 70), (81, 58, 70), (82, 58, 70),
        (83, 58, 70), (84, 59, 70), (85, 59, 69), (86, 60, 69),
        (87, 60, 68), (88, 61, 67), (89, 62, 66),
    ]
    for y, x0, x1 in root4_rows:
        for x in range(x0, x1 + 1):
            # Left arch rim of Root 4 catches warm oblique light!
            if x <= x0 + 1:
                c.put(x, y, B2 if y < 82 else B1)
            elif x <= x0 + 4:
                c.put(x, y, B3 if 66 <= y <= 76 and x == x0 + 2 else B2)
            elif x <= x1 - 4:
                c.put(x, y, B1)
            else:
                c.put(x, y, B0)

    # Root 5: Far-right outstretched anchor root sweeping to (78..87, 81..85)
    root5_rows = [
        (68, 68, 77), (69, 69, 78), (70, 70, 79), (71, 70, 80),
        (72, 71, 81), (73, 72, 82), (74, 73, 83), (75, 74, 84),
        (76, 75, 85), (77, 76, 86), (78, 77, 86), (79, 78, 87),
        (80, 79, 87), (81, 80, 87), (82, 81, 86), (83, 82, 85),
    ]
    for y, x0, x1 in root5_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                c.put(x, y, B0)
            elif x <= x0 + 3:
                c.put(x, y, B1)
            elif x <= x1 - 3:
                c.put(x, y, B2)  # top-right upper bevel catching sky light
            elif x == x1 - 2:
                c.put(x, y, B1)
            else:
                c.put(x, y, B0)

    # 4. Carve the Asymmetric Cavernous Root Hollow (x=42..57, y=64..87)
    hollow_rows = [
        (64, 48, 50),
        (65, 47, 51),
        (66, 46, 52),
        (67, 45, 53),
        (68, 45, 53),
        (69, 44, 54),
        (70, 44, 54),
        (71, 44, 54),
        (72, 43, 55),
        (73, 43, 55),
        (74, 43, 55),
        (75, 43, 56),
        (76, 43, 56),
        (77, 43, 56),
        (78, 43, 56),
        (79, 43, 57),
        (80, 43, 57),
        (81, 43, 57),
        (82, 43, 57),
        (83, 43, 57),
        (84, 43, 57),
        (85, 43, 57),
    ]
    for y, x0, x1 in hollow_rows:
        for x in range(x0, x1 + 1):
            # Deep cavernous F0 interior on left/top, dark B0 inner wood rib on right interior wall
            if x >= x1 - 1 and y >= 68:
                c.put(x, y, B0)
            elif x == x0 and y <= 74:
                c.put(x, y, B0)
            else:
                c.put(x, y, F0)

    # Plush forest moss bed & ancient mossy slate stones nestled in & beside the root toes
    # Hollow floor moss cushion (x=41..58, y=82..89)
    moss_bed = [
        (81, 45, 53, F2),
        (82, 44, 55, F3),
        (83, 43, 56, F4),
        (84, 42, 57, F4),
        (85, 42, 57, F3),
        (86, 42, 57, F2),
        (87, 42, 56, F1),
        (88, 43, 55, F1),
    ]
    for y, x0, x1, col in moss_bed:
        c.hspan(y, x0, x1, col)
    # Sunlit moss tufts inside hollow threshold
    c.hspan(83, 45, 50, F5)
    c.hspan(84, 44, 49, F5)
    c.hspan(85, 46, 52, F4)

    # Mossy slate stone 1 tucked between Root 1 & Root 2 (x=11..19, y=79..85)
    stone1 = [
        (79, 13, 17, S3),
        (80, 12, 18, S4),
        (81, 11, 18, S3),
        (82, 11, 19, S2),
        (83, 11, 19, S1),
        (84, 12, 18, S0),
    ]
    for y, x0, x1, col in stone1:
        c.hspan(y, x0, x1, col)
    # Little moss cap on Stone 1
    c.hspan(78, 13, 16, F4)
    c.hspan(79, 12, 15, F5)
    c.hspan(80, 12, 14, F3)

    # Mossy slate stone 2 tucked beside hollow & Root 4 (x=53..60, y=84..89)
    stone2 = [
        (84, 54, 58, S4),
        (85, 53, 59, S3),
        (86, 53, 60, S2),
        (87, 53, 60, S1),
        (88, 54, 59, S0),
    ]
    for y, x0, x1, col in stone2:
        c.hspan(y, x0, x1, col)

    # Velvet root-moss cushions draped over the ancient bark knees
    # Left root knee moss pad (x=21..30, y=74..79)
    c.poly_rows(21, 74, [(0, 2, 6), (1, 0, 8), (2, 0, 9), (3, 1, 8), (4, 3, 7)], F2)
    c.poly_rows(21, 74, [(0, 2, 5), (1, 1, 7), (2, 1, 6)], F4)
    c.poly_rows(21, 74, [(0, 2, 4), (1, 1, 4)], F5)
    c.hspan(78, 23, 28, F1)

    # Upper-left bark shoulder moss pad (x=26..34, y=54..58)
    c.poly_rows(26, 54, [(0, 1, 6), (1, 0, 8), (2, 1, 7), (3, 2, 6)], F3)
    c.poly_rows(26, 54, [(0, 1, 5), (1, 0, 5)], F5)
    c.hspan(56, 27, 32, F4)
    c.hspan(57, 28, 32, F1)

    # Right buttress moss cushion (x=61..70, y=74..79)
    c.poly_rows(61, 74, [(0, 2, 7), (1, 0, 9), (2, 1, 9), (3, 2, 8)], F2)
    c.poly_rows(61, 74, [(0, 2, 6), (1, 1, 6)], F4)
    c.hspan(74, 63, 65, F5)
    c.hspan(77, 63, 69, F1)


def draw_bracket_fungus(c: PixelCanvas, x: int, y: int, w: int) -> None:
    """Sculpt a 3/4 shelf polypore bracket fungus with cream top lip, amber cap,
    russet rim, mahogany gill underside, and cast bark shadow."""
    # Cast shadow on bark underneath
    c.hspan(y + 3, x + 1, x + w - 1, B0, only_opaque=True)
    # Mahogany pore underside
    c.hspan(y + 2, x + 1, x + w - 1, M0)
    # Golden amber body + russet right edge
    c.hspan(y + 1, x, x + w - 1, M2)
    c.hspan(y + 1, x + w - 2, x + w - 1, M1)
    # Sunlit cream top-left lip
    c.hspan(y, x + 1, x + max(2, w // 2), M3)
    if w >= 6:
        c.hspan(y, x + max(2, w // 2) + 1, x + w - 2, M2)


def sculpt_fungi_clusters(c: PixelCanvas) -> None:
    # Asymmetric trio of amber bracket fungi on right-mid gnarled trunk
    draw_bracket_fungus(c, 60, 56, 8)
    draw_bracket_fungus(c, 57, 61, 7)
    draw_bracket_fungus(c, 62, 65, 8)

    # Smaller staggered pair on left trunk/buttress crease
    draw_bracket_fungus(c, 28, 62, 7)
    draw_bracket_fungus(c, 25, 66, 6)


def build_bough_shelf(
    c: PixelCanvas,
    tufts_back: list[tuple[int, int, str, tuple[int, int, int, int]]],
    tufts_mid: list[tuple[int, int, str, tuple[int, int, int, int]]],
    tufts_lit: list[tuple[int, int, str, tuple[int, int, int, int]]],
) -> None:
    """Compose one serrated leaf-tuft bough shelf out of layered 2-5px stepped tufts."""
    for x, y, kind, col in tufts_back:
        stamp_tuft(c, x, y, kind, col)
    for x, y, kind, col in tufts_mid:
        stamp_tuft(c, x, y, kind, col)
    for x, y, kind, col in tufts_lit:
        stamp_tuft(c, x, y, kind, col)


def sculpt_cathedral_canopy(c: PixelCanvas) -> None:
    """Sculpt 8 overlapping jagged serrated Keyaki/Oak-style leaf-tuft bough shelves
    forming an organic asymmetric arched cathedral crown (y=03..47, x=04..92)."""

    # Deep interior crown shadow core (stepped jagged F0/F1 inner foliage mass so
    # overlapping bough shelves frame rich deep forest crevices with ZERO sky holes!)
    interior_core_spans = [
        (9, 34, 57, F1),
        (10, 31, 61, F0),
        (11, 29, 64, F0),
        (12, 26, 67, F0),
        (13, 24, 70, F0),
        (14, 22, 72, F1),
        (15, 21, 74, F0),
        (16, 20, 75, F0),
        (17, 19, 76, F0),
        (18, 18, 76, F1),
        (19, 17, 76, F0),
        (20, 16, 76, F0),
        (21, 15, 76, F0),
        (22, 14, 76, F1),
        (23, 13, 76, F0),
        (24, 12, 77, F0),
        (25, 12, 78, F0),
        (26, 12, 80, F0),
        (27, 12, 81, F1),
        (28, 12, 82, F0),
        (29, 12, 83, F0),
        (30, 13, 84, F0),
        (31, 13, 84, F0),
        (32, 14, 84, F0),
        (33, 15, 84, F0),
        (34, 16, 83, F0),
        (35, 17, 82, F0),
        (36, 21, 80, F0),
        (37, 25, 78, F0),
        (38, 28, 76, F0),
        (39, 73, 86, F0),
        (40, 74, 86, F0),
        (41, 75, 85, F0),
    ]
    for y, x0, x1, col in interior_core_spans:
        c.hspan(y, x0, x1, col)
    # Recessed inner foliage tufts visible inside the central crown valleys
    for tx, ty, tk, tc in [
        (41, 13, "spray_l", F1), (48, 14, "spray_r", F1), (44, 15, "clump_m", F2),
        (49, 16, "clump_m", F2), (43, 18, "spray_l", F1), (51, 17, "clump_m", F1),
    ]:
        stamp_tuft(c, tx, ty, tk, tc)

    # -------------------------------------------------------------------------
    # BOUGH 1: Highest Rear-Center Cathedral Spire (x=38..66, y=03..21)
    # Asymmetric highest crown peak at x=43..53, y=03..04
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (41, 13, "spray_l", F0), (49, 13, "spray_r", F0), (56, 14, "wing_r", F0),
            (38, 10, "wing_l", F1), (45, 10, "spray_l", F1), (53, 10, "spray_r", F1),
            (58, 9, "wing_r", F1),
        ],
        tufts_mid=[
            (40, 7, "spray_l", F2), (47, 8, "spray_r", F2), (54, 8, "wing_r", F2),
            (39, 6, "wing_l", F3), (44, 4, "crest_a", F3), (49, 5, "spray_r", F3),
            (54, 7, "clump_m", F3), (45, 8, "clump_m", F3),
        ],
        tufts_lit=[
            (43, 3, "crest_a", F4), (48, 4, "clump_m", F4), (40, 6, "clump_m", F4),
            (51, 6, "clump_m", F4),
            (44, 3, "lit_l", F5), (49, 4, "lip_h", F5), (41, 6, "lit_l", F5),
            (47, 7, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 2: Upper-Left Sunlit Crown Shelf (x=15..45, y=06..24)
    # Serrated stepped wings climbing organically from x=15 (y=14) up to x=32 (y=06)
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (18, 18, "spray_l", F0), (26, 19, "spray_r", F0), (34, 18, "spray_r", F0),
            (15, 15, "wing_l", F1), (22, 16, "spray_l", F1), (30, 16, "spray_r", F1),
            (37, 15, "wing_r", F0),
        ],
        tufts_mid=[
            (16, 12, "wing_l", F3), (22, 10, "spray_l", F3), (29, 9, "spray_r", F3),
            (35, 11, "wing_r", F2), (25, 13, "spray_l", F2), (32, 13, "spray_r", F2),
            (19, 13, "clump_m", F3), (28, 12, "clump_m", F3),
        ],
        tufts_lit=[
            (25, 6, "crest_a", F4), (31, 7, "spray_r", F4), (19, 9, "spray_l", F4),
            (16, 12, "clump_m", F4), (27, 10, "clump_m", F4), (33, 10, "clump_m", F4),
            (26, 6, "lit_l", F5), (31, 7, "lit_l", F5), (20, 9, "lit_l", F5),
            (17, 11, "lip_h", F5), (28, 10, "lip_h", F5), (23, 12, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 3: Upper-Right Sweeping Bough Shelf (x=53..83, y=09..27)
    # Steps gracefully down-right in 3 jagged oak-leaf tiers (x=53..83)
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (56, 20, "spray_l", F0), (64, 21, "spray_r", F0), (72, 22, "wing_r", F0),
            (54, 17, "spray_l", F1), (62, 18, "spray_r", F1), (70, 19, "spray_r", F1),
            (75, 17, "wing_r", F0),
        ],
        tufts_mid=[
            (55, 12, "spray_l", F3), (62, 12, "spray_r", F3), (68, 14, "spray_r", F2),
            (73, 16, "wing_r", F2), (59, 15, "spray_l", F2), (66, 16, "clump_m", F2),
            (70, 14, "clump_m", F3), (63, 15, "clump_m", F3),
        ],
        tufts_lit=[
            (58, 9, "crest_a", F4), (64, 11, "spray_r", F4), (69, 13, "clump_m", F4),
            (55, 12, "clump_m", F4), (61, 13, "clump_m", F4),
            (59, 9, "lit_l", F5), (65, 11, "lip_h", F5), (56, 12, "lit_l", F5),
            (62, 13, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 4: Far-Left Outstretched Patriarch Limb Canopy (x=04..31, y=18..40)
    # Wide horizontal leaf-fan reaching x=04; feeds Beard Moss Curtain 1
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (7, 35, "spray_l", F0), (14, 36, "spray_r", F0), (21, 35, "spray_r", F0),
            (5, 32, "wing_l", F1), (12, 33, "spray_l", F1), (19, 33, "spray_r", F1),
            (23, 31, "wing_r", F0),
        ],
        tufts_mid=[
            (4, 27, "wing_l", F3), (9, 24, "spray_l", F3), (16, 23, "spray_r", F3),
            (21, 25, "wing_r", F2), (8, 29, "spray_l", F2), (15, 29, "spray_r", F2),
            (12, 26, "clump_m", F3), (19, 27, "clump_m", F2), (10, 28, "clump_m", F3),
        ],
        tufts_lit=[
            (11, 19, "crest_a", F4), (17, 20, "spray_r", F4), (6, 23, "wing_l", F4),
            (4, 26, "clump_m", F4), (13, 24, "clump_m", F4), (9, 26, "clump_m", F4),
            (12, 19, "lit_l", F5), (17, 20, "lip_h", F5), (7, 23, "lit_l", F5),
            (5, 26, "lit_l", F5), (14, 23, "lip_h", F5), (10, 26, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 5: Center-Left Foreground Sunlit Canopy Shelf (x=20..51, y=16..37)
    # Overlaps in front of Boughs 1, 2 & 4 with deep F0 underside valley
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (22, 32, "spray_l", F0), (30, 33, "spray_r", F0), (38, 32, "spray_r", F0),
            (43, 29, "wing_r", F0), (21, 29, "wing_l", F1), (28, 30, "spray_l", F1),
            (36, 29, "spray_r", F1), (42, 26, "wing_r", F0),
        ],
        tufts_mid=[
            (21, 24, "wing_l", F3), (27, 21, "spray_l", F3), (34, 20, "spray_r", F3),
            (40, 22, "wing_r", F2), (25, 26, "spray_l", F2), (33, 26, "spray_r", F2),
            (38, 25, "clump_m", F2), (29, 24, "clump_m", F3), (35, 23, "clump_m", F3),
        ],
        tufts_lit=[
            (28, 16, "crest_a", F4), (34, 17, "spray_r", F4), (22, 19, "spray_l", F4),
            (31, 20, "clump_m", F4), (24, 23, "clump_m", F4), (36, 20, "clump_m", F4),
            (29, 16, "lit_l", F5), (35, 17, "lip_h", F5), (23, 19, "lit_l", F5),
            (26, 22, "lip_h", F5), (32, 20, "lit_l", F5), (30, 23, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 6: Center-Right Mid-Foreground Bough Shelf (x=47..77, y=18..38)
    # Separated from Bough 5 by a deep diagonal F0/F1 crevice canyon (x=45..50)
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (49, 32, "spray_l", F0), (57, 33, "spray_r", F0), (65, 33, "spray_r", F0),
            (69, 31, "wing_r", F0), (48, 28, "wing_l", F1), (55, 30, "spray_l", F1),
            (63, 30, "spray_r", F1), (68, 28, "wing_r", F1),
        ],
        tufts_mid=[
            (48, 23, "wing_l", F2), (53, 21, "spray_l", F3), (60, 22, "spray_r", F3),
            (67, 24, "wing_r", F2), (52, 26, "spray_l", F2), (59, 26, "spray_r", F2),
            (65, 26, "clump_m", F2), (56, 24, "clump_m", F3), (62, 24, "clump_m", F3),
        ],
        tufts_lit=[
            (53, 18, "crest_a", F4), (59, 19, "spray_r", F4), (49, 21, "clump_m", F4),
            (57, 22, "clump_m", F4), (64, 22, "clump_m", F3),
            (54, 18, "lit_l", F5), (59, 19, "lip_h", F5), (50, 21, "lit_l", F5),
            (57, 22, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 7: Far-Right Lower Sweeping Bough Shelf (x=67..92, y=25..46)
    # Extends wide right to x=92 at lower elevation for natural 3/4 asymmetry;
    # shaded cooler/deeper on its bottom-right overhang, feeds Curtain 4
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (69, 41, "spray_l", F0), (76, 42, "spray_r", F0), (82, 41, "wing_r", F0),
            (68, 38, "wing_l", F1), (74, 39, "spray_l", F1), (81, 38, "spray_r", F0),
            (84, 35, "wing_r", F0),
        ],
        tufts_mid=[
            (68, 32, "spray_l", F2), (73, 29, "spray_r", F3), (79, 31, "spray_r", F2),
            (84, 34, "wing_r", F1), (72, 35, "spray_l", F2), (79, 35, "spray_r", F1),
            (75, 32, "clump_m", F3), (81, 33, "clump_m", F2),
        ],
        tufts_lit=[
            (71, 25, "crest_a", F4), (77, 27, "spray_r", F3), (74, 27, "clump_m", F4),
            (69, 28, "clump_m", F4), (80, 29, "clump_m", F3),
            (72, 25, "lit_l", F5), (70, 28, "lip_h", F5), (75, 27, "lip_h", F5),
        ],
    )

    # -------------------------------------------------------------------------
    # BOUGH 8: Front-Center Lower Fringe Bough Cluster (x=34..63, y=27..44)
    # Bridges asymmetrically over the central trunk fork, casting deep F0 pocket
    # onto the trunk collar and feeding Beard Moss Curtain 3
    # -------------------------------------------------------------------------
    build_bough_shelf(
        c,
        tufts_back=[
            (36, 39, "spray_l", F0), (44, 40, "spray_r", F0), (52, 39, "spray_r", F0),
            (35, 36, "wing_l", F1), (42, 37, "spray_l", F1), (50, 37, "spray_r", F1),
            (56, 35, "wing_r", F0),
        ],
        tufts_mid=[
            (36, 31, "wing_l", F3), (41, 30, "spray_l", F3), (48, 31, "spray_r", F2),
            (54, 33, "wing_r", F2), (40, 34, "spray_l", F2), (48, 34, "spray_r", F2),
            (45, 32, "clump_m", F3),
        ],
        tufts_lit=[
            (41, 27, "crest_a", F4), (47, 28, "spray_r", F4), (37, 30, "clump_m", F4),
            (45, 30, "clump_m", F4), (51, 30, "clump_m", F3),
            (42, 27, "lit_l", F5), (47, 28, "lip_h", F5), (38, 30, "lit_l", F5),
            (44, 30, "lip_h", F5),
        ],
    )

    # Sculpt deep inter-bough crevice valleys so all 8 boughs have unmistakable 3D separation
    crevice_carves = [
        # Deep diagonal shadow valley between Bough 2 & Bough 1
        (37, 10, 39, F1), (38, 11, 41, F0), (40, 12, 43, F0),
        # Deep diagonal valley between Bough 1 & Bough 3
        (55, 11, 57, F1), (54, 12, 57, F0), (53, 13, 56, F0),
        # Deep diagonal canyon between Bough 5 & Bough 6
        (45, 19, 49, F0), (46, 20, 50, F0), (46, 21, 49, F1),
        (45, 22, 48, F0), (46, 23, 48, F0), (47, 24, 49, F1),
        # Shadow pocket above Bough 8
        (40, 26, 46, F0), (46, 27, 52, F0),
    ]
    for x0, y, x1, col in crevice_carves:
        c.hspan(y, x0, x1, col, only_opaque=True)

    # Connected serrated oak-leaf tips on outer silhouette (open top-left sel-out, ZERO floating islands!)
    outer_leaf_tips = [
        (42, 4, 44, F5), (45, 3, 48, F5),
        (24, 7, 26, F5), (27, 6, 30, F5), (18, 10, 21, F5),
        (10, 20, 12, F5), (5, 24, 8, F5), (3, 28, 6, F4),
        (59, 9, 62, F5), (76, 16, 79, F2), (80, 18, 82, F1),
        (88, 34, 91, F2), (89, 36, 92, F1),
    ]
    for x0, y, x1, col in outer_leaf_tips:
        c.hspan(y, x0, x1, col)


def paint_vstrand(
    c: PixelCanvas,
    x: int,
    y0: int,
    y1: int,
    col: tuple[int, int, int, int],
    drift_after: int | None = None,
    drift_dx: int = 0,
) -> None:
    """Paint a smooth vertical/slightly-drifting hanging moss lock column."""
    for y in range(y0, y1 + 1):
        xx = x + (drift_dx if (drift_after is not None and y >= drift_after) else 0)
        c.put(xx, y, col)


def sculpt_beard_moss_curtains(c: PixelCanvas) -> None:
    """Sculpt 4 graceful tapered curtains of sunlit-sage beard moss (y=36..62)
    hanging from the lower bough undersides with soft organic sway & mossy tufts."""

    # Curtain 1: Far-left outer bough underside (x=08..18, y=38..60) — 3 gently swaying locks
    # Lock 1a (left sunlit lock swaying 1px left near tip, y=39..54)
    paint_vstrand(c, 8, 40, 48, F5)
    paint_vstrand(c, 7, 45, 51, F5)
    paint_vstrand(c, 8, 41, 44, S3)  # pale sunlit sage-lichen highlight
    paint_vstrand(c, 9, 39, 49, F4)
    paint_vstrand(c, 8, 48, 54, F4)
    paint_vstrand(c, 10, 38, 50, F3)
    paint_vstrand(c, 9, 50, 53, F3)
    paint_vstrand(c, 10, 38, 41, F2)
    paint_vstrand(c, 11, 38, 47, F1)  # deep cleft between Lock 1a & 1b

    # Lock 1b (central longest patriarch lock with soft moss swell at y=46..51, reaching y=60)
    paint_vstrand(c, 12, 39, 55, F4)
    paint_vstrand(c, 11, 48, 53, F5)  # soft feathery moss tuft swell
    paint_vstrand(c, 12, 41, 47, F5)
    paint_vstrand(c, 13, 38, 59, F3)
    paint_vstrand(c, 12, 56, 60, F3)
    paint_vstrand(c, 13, 38, 41, F2)
    paint_vstrand(c, 14, 38, 55, F2)
    paint_vstrand(c, 13, 57, 59, F2)
    paint_vstrand(c, 15, 38, 46, F1)  # cleft between Lock 1b & 1c

    # Lock 1c (right shaded shorter wisp swaying slightly right, y=38..50)
    paint_vstrand(c, 16, 39, 47, F3)
    paint_vstrand(c, 16, 38, 41, F2)
    paint_vstrand(c, 17, 38, 50, F2)
    paint_vstrand(c, 18, 40, 46, F1)

    # Curtain 2: Mid-left inner bough underside (x=21..28, y=36..54) — 2 organic forked locks
    paint_vstrand(c, 22, 38, 46, F5)
    paint_vstrand(c, 21, 43, 49, F5)
    paint_vstrand(c, 22, 39, 42, S3)
    paint_vstrand(c, 23, 36, 51, F4)
    paint_vstrand(c, 22, 47, 53, F4)
    paint_vstrand(c, 24, 36, 51, F3)
    paint_vstrand(c, 23, 50, 54, F3)
    paint_vstrand(c, 24, 36, 38, F2)
    paint_vstrand(c, 25, 36, 45, F1)  # cleft
    paint_vstrand(c, 26, 37, 48, F3)
    paint_vstrand(c, 26, 39, 43, F4)
    paint_vstrand(c, 27, 36, 49, F2)
    paint_vstrand(c, 28, 36, 45, F1)

    # Curtain 3: Mid-right inner bough underside (x=54..61, y=39..56) — 2 tapered locks
    paint_vstrand(c, 55, 41, 48, F5)
    paint_vstrand(c, 54, 45, 50, F5)
    paint_vstrand(c, 55, 42, 44, S3)
    paint_vstrand(c, 56, 39, 53, F4)
    paint_vstrand(c, 55, 49, 55, F4)
    paint_vstrand(c, 57, 39, 54, F3)
    paint_vstrand(c, 56, 52, 56, F2)
    paint_vstrand(c, 58, 39, 46, F1)  # cleft
    paint_vstrand(c, 59, 40, 50, F3)
    paint_vstrand(c, 60, 39, 51, F2)
    paint_vstrand(c, 61, 39, 47, F1)

    # Curtain 4: Far-right lower bough underside (x=75..85, y=42..62) — 3 shaded ancient locks
    paint_vstrand(c, 76, 44, 51, F4)
    paint_vstrand(c, 75, 48, 53, F4)
    paint_vstrand(c, 76, 45, 48, F5)
    paint_vstrand(c, 77, 42, 55, F3)
    paint_vstrand(c, 76, 52, 56, F3)
    paint_vstrand(c, 78, 42, 53, F2)
    paint_vstrand(c, 79, 42, 49, F1)  # cleft
    paint_vstrand(c, 80, 43, 58, F3)
    paint_vstrand(c, 79, 50, 55, F4)  # feathery moss swell
    paint_vstrand(c, 80, 45, 49, F4)
    paint_vstrand(c, 81, 42, 62, F2)
    paint_vstrand(c, 80, 58, 61, F2)
    paint_vstrand(c, 82, 42, 58, F1)
    paint_vstrand(c, 83, 42, 48, F0)  # deep shaded cleft on right side
    paint_vstrand(c, 84, 43, 52, F2)
    paint_vstrand(c, 85, 43, 51, F1)


def add_grounded_contact_shadow(c: PixelCanvas) -> None:
    """Add crisp 2px opaque #071d1b grounded contact shadow beneath all root toes,
    mossy stones, and the root hollow threshold."""
    shadow_spans = [
        # Under Root 1 & Stone 1 (left)
        (82, 9, 13), (83, 10, 14),
        (85, 11, 19), (86, 12, 19),
        # Under Root 2
        (88, 19, 27), (89, 20, 28), (90, 21, 26),
        # Under Root 3 + Hollow Moss Bed + Stone 2 + Root 4
        (89, 32, 68),
        (90, 33, 67),
        (91, 34, 41), (91, 43, 56), (91, 61, 66),
        (92, 34, 40),
        # Under Root 5 (far right)
        (83, 79, 87),
        (84, 80, 87),
        (85, 81, 86),
    ]
    for y, x0, x1 in shadow_spans:
        for x in range(x0, x1 + 1):
            if c.get(x, y) == TR:
                c.put(x, y, F0)


def seal_enclosed_pinholes(c: PixelCanvas) -> None:
    """Seal any accidental 1px enclosed transparent pinhole inside opaque clusters."""
    for _ in range(2):
        fills: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(1, c.h - 1):
            for x in range(1, c.w - 1):
                if c.get(x, y) != TR:
                    continue
                orth = [c.get(x + dx, y + dy) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                opaque_orth = [nb for nb in orth if nb != TR]
                if len(opaque_orth) == 4:
                    best = max(set(opaque_orth), key=opaque_orth.count)
                    fills.append((x, y, best))
        for x, y, col in fills:
            c.put(x, y, col)


def clean_isolated_single_pixels(c: PixelCanvas) -> None:
    """Eliminate any accidental 1px isolated color noise by merging any pixel that has
    zero same-color 8-neighbors into its dominant opaque neighbor color."""
    for _ in range(2):
        updates: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(c.h):
            for x in range(c.w):
                col = c.get(x, y)
                if col == TR:
                    continue
                same = 0
                counts: dict[tuple[int, int, int, int], int] = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nb = c.get(x + dx, y + dy)
                        if nb == col:
                            same += 1
                        elif nb != TR:
                            counts[nb] = counts.get(nb, 0) + 1
                if same == 0 and counts:
                    best = max(counts.items(), key=lambda kv: kv[1])[0]
                    updates.append((x, y, best))
        for x, y, best in updates:
            c.put(x, y, best)


def main() -> None:
    c = PixelCanvas(W, H)
    sculpt_trunk_and_roots(c)
    sculpt_fungi_clusters(c)
    sculpt_cathedral_canopy(c)
    sculpt_beard_moss_curtains(c)
    add_grounded_contact_shadow(c)
    seal_enclosed_pinholes(c)
    clean_isolated_single_pixels(c)

    out_path = (
        Path(__file__).resolve().parent / "pieces" / "bd-eco-elder-moss-patriarch.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    c.to_image().save(out_path)
    print(f"Wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
