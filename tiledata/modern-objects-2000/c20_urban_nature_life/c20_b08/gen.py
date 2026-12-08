#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b08
한국 전통·현대 조화 골목 문화·기념물 10종 (1-Pass Carbon Medium Pixel Art Generator)

Strict constraints:
- 100% opaque pixels locked to harness/object-gen-v2/palettes/fable-city.json (pv = 0)
- Binary alpha only: 0 or 255 (av = 0)
- Zero pure black #000000 pixels (black = 0)
- Strict Form-Class A/B/C 3/4 top-down orthographic perspective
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)

RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols]
    for name, cols in PAL_DATA["ramps"].items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in ALLOWED_RGB"

TRANSPARENT = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
    ) -> None:
        """Inclusive rectangle fill [x0..x1] x [y0..y1]."""
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = color

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = color

    def shadow_under(
        self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int] | None = None
    ) -> None:
        """Draw opaque ground shadow only on currently transparent pixels."""
        sc = color or C("pavement", 0)
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if self.px[x, y][3] == 0:
                    self.px[x, y] = sc


# ---------------------------------------------------------------------------
# 1. mo2k-c20-hanok-lamp-post (1x4 = 16x64, Form-Class C)
# Refined Bukchon Hanok-district dark-iron streetlamp crowned with a miniature
# curved Korean giwa-tile roof lantern glowing warm amber.
# ---------------------------------------------------------------------------
def gen_hanok_lamp_post() -> Image.Image:
    cv = Canvas(16, 64)

    # Ground shadow (bottom-right)
    cv.rect(6, 60, 14, 62, C("pavement", 0))
    cv.set(14, 60, TRANSPARENT)

    # Finial spire (상륜 보주)
    cv.set(7, 2, C("kuro", 3))
    cv.set(8, 2, C("kuro", 1))
    cv.set(7, 3, C("yellow", 4))
    cv.set(8, 3, C("yellow", 2))
    cv.hline(6, 9, 4, C("ibushi", 4))
    cv.set(6, 4, C("ibushi", 5))
    cv.set(9, 4, C("ibushi", 2))

    # Miniature Korean curved Giwa roof (y=5..11, x=1..14)
    # 3/4 roof plane with vertical sukiwa/amkiwa ribs + upturned eaves (처마 귀솟음)
    cv.hline(4, 11, 5, C("kawara", 2))
    cv.hline(5, 9, 5, C("ibushi", 5))  # ridge highlight

    for y, (x0, x1) in [(6, (3, 12)), (7, (2, 13)), (8, (1, 14)), (9, (2, 13))]:
        for x in range(x0, x1 + 1):
            # Alternating sukiwa (convex ridge) & amkiwa (concave pan)
            is_rib = (x in (3, 6, 9, 12))
            if is_rib:
                col = C("ibushi", 5) if x < 9 else C("kawara", 4)
            else:
                col = C("kawara", 2) if y < 8 else C("kawara", 1)
            cv.set(x, y, col)

    # Upturned eave tips (귀솟음) at y=7..8, x=1 and x=14
    cv.set(1, 7, C("ibushi", 5))
    cv.set(14, 7, C("kawara", 4))
    cv.set(1, 8, C("kawara", 3))
    cv.set(14, 8, C("kawara", 2))

    # Round sumaksae (수막새) roof-edge medallions along y=10
    for x in range(2, 14):
        if x in (3, 6, 9, 12):
            cv.set(x, 10, C("ibushi", 6))
        else:
            cv.set(x, 10, C("kawara", 0))
    # Under-eave shadow line y=11
    cv.hline(3, 12, 11, C("kuro", 0))

    # Warm glowing Hanji/amber glass lantern box (y=12..19, x=3..12)
    cv.rect(3, 12, 12, 19, C("kuro", 1))
    # Inner glowing amber glass (x=4..11, y=12..18)
    cv.rect(4, 12, 11, 18, C("orange", 3))
    cv.rect(4, 13, 10, 17, C("orange", 4))
    cv.rect(5, 13, 9, 17, C("yellow", 4))
    cv.rect(5, 14, 8, 16, C("yellow", 5))  # bright warm filament glow

    # Delicate Korean traditional wooden/iron window lattice muntins (격자 창살)
    cv.vline(3, 12, 19, C("kuro", 2))
    cv.vline(12, 12, 19, C("kuro", 0))
    # Center lattice mullion & crossbar in warm dark bronze so glow stays rich
    cv.vline(7, 12, 18, C("orange", 2))
    cv.hline(4, 11, 15, C("orange", 2))
    cv.set(7, 15, C("cha", 2))
    # Top/bottom lantern frame rims
    cv.hline(3, 12, 19, C("kuro", 2))
    cv.hline(5, 9, 19, C("orange", 3))  # warm downward light spill on rim

    # Ornate iron lantern tray & scroll corbel brackets (y=20..23)
    cv.hline(4, 11, 20, C("kuro", 3))
    cv.set(5, 20, C("yellow", 3))
    cv.set(10, 20, C("yellow", 2))
    cv.hline(5, 10, 21, C("kuro", 1))
    # Curved wrought-iron S-scrolls flanking the neck
    cv.set(4, 21, C("kuro", 3))
    cv.set(4, 22, C("kuro", 2))
    cv.set(5, 23, C("kuro", 2))
    cv.set(11, 21, C("kuro", 2))
    cv.set(11, 22, C("kuro", 1))
    cv.set(10, 23, C("kuro", 1))

    # Slender cylindrical cast-iron post (y=22..53, x=6..9)
    for y in range(22, 54):
        cv.set(6, y, C("kuro", 2))
        cv.set(7, y, C("kuro", 4))  # left-center specular highlight
        cv.set(8, y, C("kuro", 2))
        cv.set(9, y, C("kuro", 0))

    # Warm downward lantern reflection near top of pole
    cv.set(7, 22, C("orange", 3))
    cv.set(7, 23, C("yellow", 2))

    # Decorative antique brass & iron collars along shaft
    for cy in (29, 43):
        cv.hline(5, 10, cy, C("kuro", 3))
        cv.set(6, cy, C("yellow", 4))
        cv.set(7, cy, C("yellow", 3))
        cv.set(8, cy, C("yellow", 2))
        cv.hline(5, 10, cy + 1, C("kuro", 0))
        cv.set(6, cy + 1, C("kuro", 2))

    # Fluted cast-iron bell base (y=54..57, x=4..11)
    cv.hline(5, 10, 54, C("kuro", 4))
    cv.set(9, 54, C("kuro", 1))
    cv.set(10, 54, C("kuro", 0))
    for y in range(55, 58):
        cv.set(4, y, C("kuro", 1))
        cv.set(5, y, C("kuro", 4))
        cv.set(6, y, C("kuro", 2))
        cv.set(7, y, C("kuro", 5))
        cv.set(8, y, C("kuro", 2))
        cv.set(9, y, C("kuro", 3))
        cv.set(10, y, C("kuro", 1))
        cv.set(11, y, C("kuro", 0))

    # 3/4 Granite octagonal plinth footing (y=58..61, x=3..12)
    cv.hline(4, 11, 58, C("stone", 5))
    cv.set(5, 58, C("stone", 6))
    cv.set(6, 58, C("stone", 6))
    cv.hline(3, 12, 59, C("stone", 4))
    cv.set(3, 59, C("stone", 2))
    cv.set(12, 59, C("stone", 1))
    # Front vertical face of stone plinth
    for x in range(3, 13):
        col = C("stone", 3) if x < 8 else C("stone", 2)
        if x in (3, 12):
            col = C("stone", 1)
        cv.set(x, 60, col)
    cv.hline(3, 12, 61, C("stone", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c20-stone-wall-doldam (4x2 = 64x32, Form-Class A)
# Authentic Korean historic palace/alley stone-and-clay wall section (돌담길)
# patterned with warm earth tiles, stone blocks, and grey curved giwa roof cap.
# ---------------------------------------------------------------------------
def gen_stone_wall_doldam() -> Image.Image:
    cv = Canvas(64, 32)

    # Ground drop shadow (bottom-right)
    cv.rect(4, 29, 62, 30, C("pavement", 0))

    # --- Form-Class A: 3/4 Curved Korean Giwa Roof Cap (y=2..11, x=1..61) ---
    # Top ridge beam (용마루, y=2..4)
    cv.hline(2, 60, 2, C("ibushi", 5))
    for x in range(2, 61):
        # Stacked flat ridge tiles (적새)
        cv.set(x, 3, C("ibushi", 4) if (x % 6 != 0) else C("ibushi", 2))
        cv.set(x, 4, C("kawara", 1) if (x % 4 != 0) else C("ibushi", 3))

    # Raised decorative ridge end-caps (망와) at left & right ends
    for ex in (1, 2, 60, 61):
        cv.set(ex, 1, C("ibushi", 5))
        cv.set(ex, 2, C("ibushi", 6))
        cv.set(ex, 3, C("ibushi", 3))
        cv.set(ex, 4, C("kawara", 2))

    # 3/4 Sloping Front Giwa Roof Plane (y=5..9, x=1..61)
    # Rhythm of convex sukiwa (수키와) rolls every 4px & concave amkiwa (암키와) pans
    for y in range(5, 10):
        for x in range(1, 62):
            phase = (x - 1) % 4
            if phase == 0:
                # Left lit slope of convex sukiwa roll
                col = C("ibushi", 5) if y <= 7 else C("ibushi", 6)
            elif phase == 1:
                # Right shaded side of convex sukiwa roll
                col = C("kawara", 3) if y <= 7 else C("kawara", 4)
            elif phase == 2:
                # Deep shadow seam into concave amkiwa pan
                col = C("kawara", 1)
            else:
                # Concave amkiwa tile body with horizontal overlap course at y=7
                col = C("kawara", 3) if y == 7 else C("kawara", 2)
            cv.set(x, y, col)

    # Subtle weathered moss/lichen accent on 2 roof tiles for lived-in palace feel
    cv.set(19, 6, C("moss", 3))
    cv.set(20, 6, C("moss", 2))
    cv.set(47, 7, C("moss", 3))

    # Front eave edge (y=10): round sumaksae (수막새) lotus end-discs + ammaksae lip
    for x in range(1, 62):
        phase = (x - 1) % 4
        if phase in (0, 1):
            cv.set(x, 10, C("ibushi", 6) if phase == 0 else C("ibushi", 4))
        else:
            cv.set(x, 10, C("ibushi", 1))
    # Upturned corner eaves
    cv.set(0, 9, C("ibushi", 5))
    cv.set(62, 9, C("ibushi", 4))

    # Crisp 2px under-eave cast shadow (y=11..12) onto wall face
    cv.hline(2, 60, 11, C("kuro", 0))
    cv.hline(2, 60, 12, C("soil", 0))

    # --- Front Vertical Hwabangbyeok (화방벽) Clay, Brick & Tile-Motif Face (y=13..28, x=2..60) ---
    # Strictly straight vertical left/right walls at x=2 and x=60
    # Upper ornamental clay & terracotta brick band (y=13..20)
    cv.rect(2, 13, 60, 20, C("earth", 4))
    # Subtle warm clay plaster texture variation
    for y in range(14, 20):
        for x in range(3, 60):
            if (x * 7 + y * 13) % 11 == 0:
                cv.set(x, y, C("earth", 5))
            elif (x * 5 + y * 9) % 13 == 0:
                cv.set(x, y, C("earth", 2))

    # Top terracotta brick border course (적벽돌 띠, y=13..14)
    for x in range(3, 60):
        is_joint = (x % 6 == 0)
        cv.set(x, 13, C("soil", 1) if is_joint else C("brick", 3))
        cv.set(x, 14, C("earth", 2) if is_joint else C("rooftile", 4))

    # Three traditional Korean Kkotdam / Wapyeon (꽃담·와편) circular lotus medallions
    for cx in (12, 31, 50):
        cy = 17
        # Outer dark roof-tile ring (5x5 diamond-circle)
        ring_pts = [
            (-1, -2), (0, -2), (1, -2),
            (-2, -1), (2, -1),
            (-2, 0), (2, 0),
            (-2, 1), (2, 1),
            (-1, 2), (0, 2), (1, 2),
        ]
        for dx, dy in ring_pts:
            cv.set(cx + dx, cy + dy, C("ibushi", 1) if dy >= 0 else C("ibushi", 2))
        # Inner terracotta petals
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            cv.set(cx + dx, cy + dy, C("brick", 4))
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            cv.set(cx + dx, cy + dy, C("cream", 4))
        # Center auspicious core dot
        cv.set(cx, cy, C("rooftile", 6))

    # Decorative vertical terracotta brick dividers between medallions (x=21..22, x=40..41)
    for bx in (21, 40):
        for y in range(15, 20):
            cv.set(bx, y, C("brick", 3) if y % 2 == 1 else C("rooftile", 3))
            cv.set(bx + 1, y, C("brick", 5) if y % 2 == 1 else C("rooftile", 5))

    # Mid horizontal tile-line course separating clay upper wall & lower granite doldam (y=20)
    for x in range(3, 60):
        cv.set(x, 20, C("ibushi", 2) if (x % 3 != 0) else C("ibushi", 1))

    # Lower Fitted Granite & River-Stone Doldam Masonry (y=21..26, x=2..60)
    cv.rect(2, 21, 60, 26, C("soil", 1))  # dark mortar bed

    # Row 1 stone blocks (y=21..23)
    row1_spans = [(3, 10, "stone"), (12, 20, "flagstone"), (22, 29, "stone"),
                  (31, 41, "stone"), (43, 50, "flagstone"), (52, 59, "stone")]
    for x0, x1, ramp in row1_spans:
        hi = C(ramp, 5)
        mid = C(ramp, 4) if ramp == "stone" else C(ramp, 3)
        sh = C(ramp, 2)
        cv.rect(x0, 21, x1, 23, mid)
        cv.hline(x0, x1 - 1, 21, hi)
        cv.vline(x0, 21, 22, hi)
        cv.hline(x0 + 1, x1, 23, sh)
        cv.vline(x1, 22, 23, sh)

    # Row 2 staggered stone blocks (y=24..26)
    row2_spans = [(3, 7, "flagstone"), (9, 16, "stone"), (18, 26, "stone"),
                  (28, 35, "flagstone"), (37, 46, "stone"), (48, 54, "stone"), (56, 59, "flagstone")]
    for x0, x1, ramp in row2_spans:
        hi = C(ramp, 5)
        mid = C(ramp, 3)
        sh = C(ramp, 1)
        cv.rect(x0, 24, x1, 26, mid)
        cv.hline(x0, x1 - 1, 24, hi)
        cv.hline(x0, x1, 26, sh)

    # Tiny alley moss flecks in lower stone joints
    for mx, my in [(8, 26), (27, 25), (27, 26), (47, 26)]:
        cv.set(mx, my, C("moss", 2))

    # Cut-granite foundation plinth (지대석, y=27..29, x=2..60)
    for x in range(2, 61):
        joint = (x in (2, 17, 33, 48, 60))
        cv.set(x, 27, C("stone", 2) if joint else C("concrete", 5))
        cv.set(x, 28, C("stone", 1) if joint else C("concrete", 3))
        cv.set(x, 29, C("stone", 0))

    # Crisp vertical side outlines (material-dark, zero #000000)
    cv.vline(2, 12, 29, C("soil", 0))
    cv.vline(60, 12, 29, C("stone", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c20-heritage-plaque (2x2 = 32x32, Form-Class B)
# Polished dark-granite Korean cultural-heritage historical site informational
# stele with gold-etched text beside a low stone curb.
# ---------------------------------------------------------------------------
def gen_heritage_plaque() -> Image.Image:
    cv = Canvas(32, 32)

    # Ground drop shadow
    cv.rect(4, 28, 30, 30, C("pavement", 0))
    cv.set(30, 28, TRANSPARENT)

    # --- Main Dark-Granite Monument Stele (x=2..21, y=3..28) ---
    # Class B substantial 6px 3/4 polished granite top slab (y=3..8, x=3..20)
    cv.rect(3, 3, 20, 8, C("kuro", 3))
    cv.hline(3, 20, 3, C("kuro", 1))
    cv.vline(3, 3, 8, C("kuro", 2))
    cv.vline(20, 3, 8, C("kuro", 1))
    # Specular stone sheen across top face
    cv.hline(4, 15, 4, C("kuro", 4))
    cv.hline(5, 11, 5, C("kuro", 5))
    cv.hline(4, 19, 7, C("kuro", 4))
    # Crisp 1px front bevel highlight (y=8) + 1px dark shadow lip (y=9)
    cv.hline(3, 20, 8, C("kuro", 6))
    cv.set(3, 8, C("kuro", 3))
    cv.set(20, 8, C("kuro", 2))
    cv.hline(3, 20, 9, C("kuro", 0))

    # Polished black-granite front inscription face (y=10..23, x=3..20)
    cv.rect(3, 10, 20, 23, C("kuro", 1))
    # Subtle diagonal glossy granite reflection band
    for d in range(8):
        cv.set(5 + d, 11 + d, C("kuro", 2))
        cv.set(6 + d, 11 + d, C("kuro", 2))
    # Outer vertical stone edges
    cv.vline(3, 10, 23, C("kuro", 2))
    cv.vline(20, 10, 23, C("kuro", 0))

    # Fine bronze-gold border rule & header accent
    cv.hline(5, 18, 10, C("yellow", 2))
    cv.hline(5, 18, 22, C("yellow", 1))

    # Korean Cultural Heritage Taegeuk/Swirl Emblem (top-left x=5..7, y=11..13)
    cv.set(5, 11, C("red", 3))
    cv.set(6, 11, C("red", 4))
    cv.set(7, 11, C("yellow", 4))
    cv.set(5, 12, C("blue", 4))
    cv.set(6, 12, C("yellow", 5))
    cv.set(7, 12, C("red", 3))
    cv.set(5, 13, C("blue", 3))
    cv.set(6, 13, C("blue", 4))
    cv.set(7, 13, C("yellow", 3))

    # Gold-etched Korean heritage title characters (x=9..18, y=11..12)
    for tx in (9, 10, 12, 13, 15, 16, 18):
        cv.set(tx, 11, C("yellow", 5))
        cv.set(tx, 12, C("yellow", 3))
    cv.hline(9, 18, 13, C("yellow", 2))

    # Etched Korean body text rows (left side x=5..12, y=15..21)
    text_rows = [
        (15, [5, 6, 8, 9, 10, 12]),
        (17, [5, 7, 8, 10, 11]),
        (19, [5, 6, 7, 9, 10, 12]),
        (21, [5, 6, 8, 9]),
    ]
    for ry, xs in text_rows:
        for tx in xs:
            cv.set(tx, ry, C("cream", 4) if tx % 2 == 1 else C("yellow", 3))

    # Etched site-plan architectural mini-diagram box (right side x=14..18, y=15..20)
    cv.rect(14, 15, 18, 20, C("kuro", 0))
    cv.hline(14, 18, 15, C("yellow", 3))
    cv.hline(14, 18, 20, C("yellow", 2))
    cv.vline(14, 15, 20, C("yellow", 3))
    cv.vline(18, 15, 20, C("yellow", 2))
    # Mini palace/courtyard icon inside diagram
    cv.hline(15, 17, 17, C("yellow", 4))
    cv.set(16, 16, C("yellow", 5))
    cv.set(15, 18, C("coolwhite", 3))
    cv.set(17, 18, C("coolwhite", 3))

    # Pale granite pedestal plinth (y=24..28, x=2..21)
    cv.hline(2, 21, 24, C("stone", 6))
    cv.set(2, 24, C("stone", 4))
    cv.set(21, 24, C("stone", 3))
    cv.hline(2, 21, 25, C("stone", 5))
    cv.rect(2, 26, 21, 27, C("stone", 3))
    cv.vline(2, 25, 27, C("stone", 2))
    cv.vline(21, 25, 27, C("stone", 1))
    # Carved vertical flutes on plinth
    for fx in (6, 11, 16):
        cv.set(fx, 26, C("stone", 2))
        cv.set(fx + 1, 26, C("stone", 4))
    cv.hline(2, 21, 28, C("stone", 0))

    # --- Companion Low Stone Alley Curb / Boundary Block (x=22..29, y=20..28) ---
    # 4px 3/4 cut-granite top plane (y=20..23)
    cv.rect(22, 20, 29, 23, C("flagstone", 4))
    cv.hline(22, 28, 20, C("flagstone", 5))
    cv.hline(23, 28, 23, C("stone", 6))  # crisp 1px front arris
    cv.vline(29, 20, 23, C("flagstone", 2))
    # Chiseled vertical curb front face (y=24..28)
    cv.rect(22, 24, 29, 27, C("flagstone", 3))
    cv.hline(22, 29, 24, C("flagstone", 2))
    cv.vline(29, 24, 27, C("flagstone", 1))
    cv.set(25, 25, C("flagstone", 4))
    cv.set(27, 26, C("flagstone", 2))
    cv.hline(22, 29, 28, C("flagstone", 0))

    # Tiny green alley moss & sprout tucked between stele plinth & curb
    cv.set(21, 26, C("moss", 2))
    cv.set(22, 26, C("moss", 4))
    cv.set(22, 27, C("foliage", 3))
    cv.set(23, 27, C("moss", 3))

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c20-wish-wall-locks (3x3 = 48x48, Form-Class C)
# Iconic Namsan-Seoul overlook railing densely encrusted with hundreds of
# colorful pastel pink, red, blue, and gold lovers' padlocks.
# ---------------------------------------------------------------------------
def gen_wish_wall_locks() -> Image.Image:
    cv = Canvas(48, 48)

    # Ground shadow along bottom-right
    cv.rect(4, 44, 46, 46, C("pavement", 0))

    # --- 3/4 Observation-Deck Stone Curb Base (y=38..44, x=2..45) ---
    # 3px 3/4 granite coping top (y=38..40)
    cv.rect(2, 38, 45, 40, C("concrete", 4))
    cv.hline(3, 44, 38, C("concrete", 5))
    cv.hline(3, 44, 40, C("concrete", 6))  # front bevel edge
    # Stone block joints on curb
    for jx in (16, 31):
        cv.vline(jx, 38, 43, C("concrete", 2))
    # 4px vertical stone curb front face (y=41..44)
    cv.rect(2, 41, 45, 43, C("concrete", 2))
    cv.hline(3, 44, 42, C("concrete", 3))
    cv.vline(2, 38, 43, C("concrete", 1))
    cv.vline(45, 38, 43, C("concrete", 0))
    cv.hline(2, 45, 44, C("pavement", 0))

    # --- Steel Overlook Railing Frame (Class C) ---
    # Top 3/4 handrail bar (y=8..11, x=3..44)
    cv.hline(3, 44, 8, C("teal", 3))
    cv.hline(3, 44, 9, C("teal", 4))
    cv.hline(3, 44, 10, C("teal", 2))
    cv.hline(3, 44, 11, C("teal", 0))

    # Bottom horizontal rail bar (y=35..36, x=6..41)
    cv.hline(6, 41, 35, C("steel", 3))
    cv.hline(6, 41, 36, C("steel", 1))

    # Wire mesh grid inside the two bays: (x=7..21, y=12..34) & (x=26..40, y=12..34)
    for bx0, bx1 in [(7, 21), (26, 40)]:
        cv.rect(bx0, 12, bx1, 34, C("kuro", 0))  # dark void behind wire mesh so silver shackles pop!
        for y in range(12, 35):
            for x in range(bx0, bx1 + 1):
                if (x + y) % 3 == 0:
                    cv.set(x, y, C("steel", 2))
                elif (x - y) % 3 == 0:
                    cv.set(x, y, C("steel", 1))

    # Three square steel posts (x=3..6, x=22..25, x=41..44, y=6..39)
    for px0 in (3, 22, 41):
        # 3/4 post cap (y=6..8)
        cv.rect(px0, 6, px0 + 3, 7, C("steel", 5))
        cv.hline(px0, px0 + 3, 8, C("steel", 6))
        cv.set(px0 + 3, 6, C("steel", 3))
        cv.set(px0 + 3, 7, C("steel", 3))
        # Post vertical shaft (y=9..38)
        for y in range(9, 39):
            cv.set(px0, y, C("teal", 1))
            cv.set(px0 + 1, y, C("teal", 3))
            cv.set(px0 + 2, y, C("teal", 2))
            cv.set(px0 + 3, y, C("kuro", 0))
        # Bolted base plate on stone curb (y=38..39)
        cv.hline(px0 - 1, px0 + 4, 39, C("steel", 2))
        cv.set(px0, 38, C("steel", 4))
        cv.set(px0 + 3, 38, C("steel", 1))

    # --- Helper to draw a distinct miniature padlock (2x3) with dark outline separation ---
    def draw_lock(lx: int, ly: int, ramp: str, hi_idx: int, sh_idx: int) -> None:
        # Silver U-shackle at top against dark mesh gap
        cv.set(lx, ly, C("steel", 6))
        cv.set(lx + 1, ly, C("steel", 3))
        # 2x2 colored lock body + bottom shadow separation
        cv.set(lx, ly + 1, C(ramp, hi_idx))
        cv.set(lx + 1, ly + 1, C(ramp, max(1, hi_idx - 1)))
        cv.set(lx, ly + 2, C(ramp, sh_idx))
        cv.set(lx + 1, ly + 2, C("kuro", 0))

    # Palette presets for vibrant Namsan love-lock clusters
    lock_styles = [
        ("pink", 5, 3),
        ("red", 4, 2),
        ("blue", 5, 3),
        ("yellow", 5, 3),
        ("pink", 4, 2),
        ("teal", 5, 3),
        ("orange", 4, 2),
        ("white", 6, 3),
        ("red", 5, 3),
        ("blue", 4, 2),
    ]

    # Encrust both bays in crisp staggered 3px columns x 4px rows so every shackle & lock body reads!
    idx = 0
    for bay_idx, (bx0, bx1) in enumerate([(7, 20), (26, 39)]):
        for row_i, ly in enumerate(range(12, 34, 4)):
            for col_i, lx in enumerate(range(bx0, bx1, 3)):
                if row_i == 0 and col_i in (0, 4) and bay_idx == 1:
                    continue
                stag_y = (col_i + bay_idx) % 2
                ramp, hi, sh = lock_styles[idx % len(lock_styles)]
                draw_lock(lx, ly + stag_y, ramp, hi, sh)
                idx += 1

    # Locks clipped onto top handrail & dangling over bottom rail
    for lx, st in [(9, 0), (15, 3), (18, 1), (28, 2), (34, 4), (37, 5)]:
        ramp, hi, sh = lock_styles[st]
        draw_lock(lx, 10, ramp, hi, sh)
    for lx, st in [(8, 1), (13, 0), (17, 3), (28, 4), (32, 2), (37, 6)]:
        ramp, hi, sh = lock_styles[st]
        draw_lock(lx, 34, ramp, hi, sh)

    # Signature larger Heart-Shaped focal padlocks (5x5) with dark rim contrast
    def draw_heart_lock(hx: int, hy: int, ramp: str) -> None:
        cv.set(hx + 1, hy, C("steel", 6))
        cv.set(hx + 2, hy - 1, C("steel", 6))
        cv.set(hx + 3, hy, C("steel", 4))
        cv.set(hx + 2, hy, C("kuro", 0))
        # Heart lobes
        cv.set(hx, hy + 1, C(ramp, 5))
        cv.set(hx + 1, hy + 1, C(ramp, 5))
        cv.set(hx + 2, hy + 1, C("kuro", 0))
        cv.set(hx + 3, hy + 1, C(ramp, 4))
        cv.set(hx + 4, hy + 1, C(ramp, 3))
        cv.hline(hx, hx + 4, hy + 2, C(ramp, 4))
        cv.set(hx + 1, hy + 2, C("white", 6))
        cv.hline(hx + 1, hx + 3, hy + 3, C(ramp, 3))
        cv.set(hx, hy + 3, C("kuro", 0))
        cv.set(hx + 4, hy + 3, C("kuro", 0))
        cv.set(hx + 2, hy + 4, C(ramp, 2))
        cv.set(hx + 1, hy + 4, C("kuro", 0))
        cv.set(hx + 3, hy + 4, C("kuro", 0))

    draw_heart_lock(10, 17, "pink")
    draw_heart_lock(15, 25, "yellow")
    draw_heart_lock(28, 16, "red")
    draw_heart_lock(33, 24, "pink")

    # White handwritten wish-tags fluttering slightly
    for wx, wy in [(20, 16), (27, 28), (38, 17)]:
        cv.rect(wx, wy, wx + 1, wy + 2, C("white", 6))
        cv.set(wx + 1, wy + 2, C("coolwhite", 3))
        cv.set(wx, wy + 1, C("pink", 3))

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c20-pojangmacha-cart (4x3 = 64x48, Form-Class A)
# Beloved iconic Seoul night-street bright-orange vinyl tarpaulin pojangmacha
# street-bar tent glowing warm light over steaming tteokbokki & odeng counter.
# ---------------------------------------------------------------------------
def gen_pojangmacha_cart() -> Image.Image:
    cv = Canvas(64, 48)

    # Ground shadow beneath cart & front stools
    cv.rect(6, 43, 60, 46, C("pavement", 0))

    # --- Form-Class A: 3/4 Bright Red-Orange Tarpaulin Canopy Roof (y=2..16, x=3..60) ---
    # Top ridge bar (y=2..3, x=4..59)
    cv.hline(5, 58, 2, C("orange", 4))
    cv.hline(4, 59, 3, C("orange", 5))

    # 3/4 Forward-sloping vinyl tarp plane (y=4..13, x=3..60) — straight side edges!
    rafter_xs = {15, 27, 36, 48}
    for y in range(4, 14):
        for x in range(3, 61):
            if x in (3, 60):
                col = C("red", 1)
            elif x in rafter_xs:
                # Steel pipe rafter seam under vinyl
                col = C("red", 2) if y > 5 else C("orange", 2)
            elif (x - 1) in rafter_xs:
                # Bright ridge highlight next to seam
                col = C("orange", 5) if y < 10 else C("orange", 4)
            else:
                if y <= 6:
                    col = C("orange", 4)
                elif y <= 10:
                    col = C("orange", 3)
                elif y <= 12:
                    col = C("red", 3)
                else:
                    col = C("orange", 5)  # crisp 1px front eave fold highlight at y=13
            cv.set(x, y, col)

    # Classic striped/scalloped front vinyl valance flap (천막 차양 프릴, y=14..16)
    for x in range(3, 61):
        stripe = ((x - 3) // 4) % 2
        if stripe == 0:
            cv.set(x, 14, C("red", 3))
            cv.set(x, 15, C("red", 4))
            if (x - 3) % 4 in (1, 2):
                cv.set(x, 16, C("red", 2))
        else:
            cv.set(x, 14, C("orange", 4))
            cv.set(x, 15, C("cream", 5))
            if (x - 3) % 4 in (1, 2):
                cv.set(x, 16, C("cream", 3))

    # Crisp dark under-eave shadow line (y=17)
    cv.hline(4, 59, 17, C("maple", 0))

    # --- Open Warm-Glowing Tent Interior & Tied-Back Side Vinyl Flaps (y=18..27, x=4..59) ---
    # Warm night backdrop (x=8..55, y=18..27)
    for y in range(18, 28):
        for x in range(8, 56):
            dist = abs(x - 32) + abs(y - 20) * 2
            if dist < 10:
                col = C("orange", 2)
            elif dist < 20:
                col = C("cha", 3)
            else:
                col = C("maple", 1)
            cv.set(x, y, col)

    # Left & right vertical tent wall curtains with clear-vinyl window inserts (x=4..8, x=55..59)
    for sx0, sx1 in [(4, 8), (55, 59)]:
        cv.rect(sx0, 18, sx1, 41, C("red", 2))
        cv.vline(sx0, 18, 41, C("maple", 0) if sx0 == 55 else C("red", 3))
        cv.vline(sx1, 18, 41, C("maple", 0))
        # Clear-vinyl plastic window panel (y=19..28)
        cv.rect(sx0 + 1, 19, sx1 - 1, 28, C("glass", 3))
        cv.set(sx0 + 1, 20, C("glass", 6))
        cv.set(sx0 + 2, 21, C("glass", 5))
        cv.set(sx0 + 1, 24, C("glass", 5))
        # Curtain tie-back sash at y=29
        cv.hline(sx0, sx1, 29, C("orange", 4))

    # Hanging bare incandescent bulb (알전구) at center x=32, y=18..21
    cv.set(32, 18, C("kuro", 1))
    cv.rect(31, 19, 33, 21, C("yellow", 4))
    cv.set(32, 19, C("yellow", 5))
    cv.set(32, 20, C("white", 6))
    # Soft warm radial light dots
    for gx, gy in [(29, 20), (35, 20), (30, 22), (34, 22)]:
        cv.set(gx, gy, C("orange", 3))

    # Hanging wooden Korean menu plaques (나무 메뉴판, x=11..25, y=18..23)
    for idx_m, mx in enumerate((11, 14, 17, 20, 23)):
        cv.rect(mx, 18, mx + 1, 23, C("cedar", 5))
        cv.vline(mx, 18, 23, C("cedar", 6))
        # Varied calligraphy brush marks (no closed figure-8 loops!)
        if idx_m == 0:
            cv.set(mx, 19, C("red", 3))
            cv.set(mx + 1, 21, C("darkwood", 2))
        elif idx_m % 2 == 1:
            cv.set(mx + 1, 19, C("darkwood", 1))
            cv.set(mx, 21, C("darkwood", 2))
            cv.set(mx + 1, 22, C("darkwood", 1))
        else:
            cv.set(mx, 19, C("darkwood", 2))
            cv.set(mx + 1, 20, C("darkwood", 1))
            cv.set(mx, 22, C("darkwood", 1))

    # Back bar shelf with green Korean Soju bottles (x=42..53, y=19..24)
    cv.hline(41, 53, 24, C("cedar", 4))
    for bx in (42, 45, 48, 51):
        cv.set(bx, 20, C("green", 5))      # bottle cap/neck
        cv.rect(bx, 21, bx + 1, 23, C("green", 3))
        cv.set(bx, 22, C("white", 5))      # white soju label

    # --- Form-Class A: 3/4 Stainless Cooking Counter & Street Food (y=26..32, x=8..55) ---
    cv.rect(8, 26, 55, 30, C("steel", 4))
    cv.hline(8, 55, 26, C("steel", 5))
    cv.hline(8, 55, 31, C("steel", 6))  # crisp 1px front counter lip
    cv.hline(8, 55, 32, C("steel", 1))  # counter under-shadow

    # 1) Simmering Red Tteokbokki Griddle (떡볶이 철판, x=10..24, y=26..30)
    cv.rect(10, 26, 24, 30, C("kuro", 1))
    cv.rect(11, 27, 23, 29, C("red", 3))
    # Glossy gochujang sauce + white rice cakes (떡) + green onion + boiled egg
    for rx, ry in [(12, 27), (13, 27), (16, 28), (17, 28), (20, 27), (21, 27), (14, 29), (15, 29)]:
        cv.set(rx, ry, C("white", 6))
    cv.set(18, 27, C("green", 4))
    cv.set(22, 28, C("yellow", 5))
    cv.set(22, 29, C("white", 5))
    cv.set(12, 28, C("red", 4))
    cv.set(19, 29, C("orange", 4))

    # 2) Compartmentalized Odeng Skewers Broth Vat (오뎅 국물통, x=26..40, y=26..30)
    cv.rect(26, 26, 40, 30, C("steel", 2))
    cv.rect(27, 27, 39, 29, C("straw", 3))
    cv.vline(33, 26, 30, C("steel", 5))  # vat divider
    # Folded odeng fishcakes + bamboo skewers sticking up
    for sx in (28, 30, 32, 35, 37, 39):
        cv.set(sx, 28, C("cream", 5))
        cv.set(sx, 27, C("orange", 4))
        cv.set(sx, 25, C("cedar", 6))
        cv.set(sx, 26, C("cedar", 5))
    # Delicate white steam wisps rising over tteokbokki & odeng!
    for wx, wy in [(16, 24), (17, 23), (29, 23), (30, 22), (36, 23), (35, 21)]:
        cv.set(wx, wy, C("white", 5))

    # 3) Right Counter: Green Soju Bottle, Shot Glasses & Stack of Bowls (x=42..53, y=25..30)
    cv.set(43, 25, C("green", 5))
    cv.rect(43, 26, 44, 29, C("green", 3))
    cv.set(43, 28, C("white", 6))
    # Two clear soju shot glasses
    cv.set(46, 28, C("glass", 6))
    cv.set(48, 28, C("glass", 6))
    # Stack of blue/white melamine bowls & red sauce squeeze bottle
    cv.rect(50, 26, 51, 29, C("white", 6))
    cv.hline(50, 51, 27, C("blue", 4))
    cv.rect(53, 26, 53, 29, C("red", 4))
    cv.set(53, 25, C("yellow", 4))

    # --- Lower Orange Vinyl Cart Skirt & Handcart Wheels (y=33..45) ---
    for y in range(33, 42):
        for x in range(8, 56):
            pleat = (x - 8) % 5
            if pleat == 0:
                col = C("red", 1)
            elif pleat in (1, 2):
                col = C("orange", 3) if y < 39 else C("orange", 2)
            else:
                col = C("red", 2)
            cv.set(x, y, col)
    cv.hline(7, 56, 41, C("steel", 2))

    # Rubber handcart wheels peeking at left (x=9..14) & right (x=49..54), y=40..45
    for wx0 in (9, 49):
        cv.rect(wx0, 40, wx0 + 5, 45, C("asphalt", 1))
        cv.set(wx0, 40, TRANSPARENT)
        cv.set(wx0 + 5, 40, TRANSPARENT)
        cv.rect(wx0 + 1, 41, wx0 + 4, 44, C("asphalt", 2))
        cv.rect(wx0 + 2, 42, wx0 + 3, 43, C("steel", 4))  # wheel hub

    # --- Two Iconic Korean Round Plastic Stools in Front (x=18..25 Red, x=38..45 Blue) ---
    for sx, ramp in [(18, "red"), (38, "blue")]:
        # 4px 3/4 elliptical molded plastic seat top (y=35..38)
        cv.hline(sx + 1, sx + 6, 35, C(ramp, 4))
        cv.rect(sx, 36, sx + 7, 37, C(ramp, 4))
        cv.hline(sx + 1, sx + 5, 36, C(ramp, 5))  # top highlight
        cv.set(sx + 3, 36, C(ramp, 1))            # center finger-hole!
        cv.set(sx + 4, 36, C(ramp, 1))
        cv.hline(sx + 1, sx + 6, 38, C(ramp, 3))
        cv.hline(sx, sx + 7, 39, C(ramp, 2))      # molded rim
        # 4 splayed plastic legs (rear legs shorter/darker, front legs down to y=45)
        cv.vline(sx + 2, 40, 43, C(ramp, 1))
        cv.vline(sx + 5, 40, 43, C(ramp, 1))
        cv.vline(sx, 40, 45, C(ramp, 3))
        cv.vline(sx + 1, 40, 45, C(ramp, 2))
        cv.vline(sx + 6, 40, 45, C(ramp, 3))
        cv.vline(sx + 7, 40, 45, C(ramp, 1))

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c20-tea-pavilion-tbl (3x2 = 48x32, Form-Class A)
# Serene Insadong traditional Korean teahouse low lacquered soban table set
# with celadon teapot, cups, rice cakes, and silk floor cushions.
# ---------------------------------------------------------------------------
def gen_tea_pavilion_tbl() -> Image.Image:
    cv = Canvas(48, 32)

    # Ground shadows under left cushion, central soban table, and right cushion
    cv.rect(2, 24, 11, 26, C("pavement", 0))
    cv.rect(13, 25, 36, 27, C("pavement", 0))
    cv.rect(38, 24, 47, 26, C("pavement", 0))

    # --- Left Embroidered Crimson Silk Floor Cushion (비단 방석, x=1..10, y=13..24) ---
    cv.rect(1, 13, 10, 19, C("aka", 4))
    cv.hline(2, 9, 13, C("aka", 5))
    cv.rect(2, 14, 8, 18, C("aka", 5))
    # Gold embroidered silk medallion in center
    cv.set(5, 16, C("yellow", 5))
    cv.set(6, 16, C("yellow", 4))
    cv.set(5, 15, C("yellow", 3))
    cv.set(6, 17, C("yellow", 3))
    # Golden silk piping seam (y=20) + 3px plush cushion front thickness (y=21..23)
    cv.hline(1, 10, 20, C("yellow", 3))
    cv.rect(1, 21, 10, 23, C("aka", 2))
    cv.hline(2, 9, 21, C("aka", 3))
    cv.hline(1, 10, 23, C("aka", 0))
    # Corner silk tassels (매듭술)
    cv.set(0, 14, C("yellow", 4))
    cv.set(0, 21, C("yellow", 4))
    cv.set(10, 21, C("yellow", 3))

    # --- Right Embroidered Indigo-Jade Silk Floor Cushion (x=37..46, y=13..24) ---
    cv.rect(37, 13, 46, 19, C("navy", 3))
    cv.hline(38, 45, 13, C("navy", 4))
    cv.rect(38, 14, 44, 18, C("navy", 4))
    # Crimson & gold embroidered center motif
    cv.set(41, 16, C("yellow", 5))
    cv.set(42, 16, C("pink", 4))
    cv.set(41, 15, C("pink", 4))
    cv.set(42, 17, C("yellow", 3))
    # Piping seam (y=20) + plush front side (y=21..23)
    cv.hline(37, 46, 20, C("teal", 4))
    cv.rect(37, 21, 46, 23, C("navy", 1))
    cv.hline(38, 45, 21, C("navy", 2))
    cv.hline(37, 46, 23, C("navy", 0))
    # Corner silk tassels
    cv.set(37, 21, C("yellow", 3))
    cv.set(47, 14, C("yellow", 4))
    cv.set(47, 21, C("yellow", 3))

    # --- Form-Class A: Central Low Lacquered Soban Table (소반 찻상, x=12..35, y=5..26) ---
    # 11px deep 3/4 tabletop (y=5..15) with mitered raised tray rim (변죽)
    cv.rect(12, 5, 35, 15, C("wood", 3))
    # Outer darkwood lacquer border & brass corner fittings
    cv.hline(12, 35, 5, C("darkwood", 1))
    cv.vline(12, 5, 15, C("darkwood", 2))
    cv.vline(35, 5, 15, C("darkwood", 0))
    cv.hline(13, 34, 6, C("wood", 5))
    # Brass corner inlays (장석)
    for bx, by in [(13, 6), (34, 6), (13, 15), (34, 15)]:
        cv.set(bx, by, C("yellow", 3))

    # Recessed lustrous chestnut-lacquer inner deck (x=14..33, y=7..14)
    cv.rect(14, 7, 33, 14, C("darkwood", 3))
    for y in range(8, 14, 2):
        cv.hline(15, 31, y, C("darkwood", 4))

    # Crisp 1px front bevel highlight (y=16)
    cv.hline(12, 35, 16, C("wood", 5))
    cv.set(12, 16, C("wood", 3))
    cv.set(35, 16, C("darkwood", 1))

    # Carved Ungak / Punghyeol (운각·풍혈) front apron (y=17..19)
    cv.rect(13, 17, 34, 19, C("darkwood", 1))
    cv.hline(13, 34, 17, C("darkwood", 0))
    # Decorative scroll cutouts in apron
    for cx in (18, 19, 23, 24, 28, 29):
        cv.set(cx, 18, C("wood", 4))
    cv.hline(14, 33, 19, C("darkwood", 2))

    # Curved Hojokban legs + bottom stretcher runners (y=20..26)
    # Rear legs (offset higher & darker)
    cv.rect(16, 20, 17, 23, C("darkwood", 0))
    cv.rect(30, 20, 31, 23, C("darkwood", 0))
    # Front cabriole legs (brighter wood)
    for lx in (13, 33):
        cv.rect(lx, 20, lx + 1, 25, C("wood", 3))
        cv.vline(lx, 20, 25, C("wood", 4))
        cv.set(lx, 26, C("darkwood", 2))
        cv.set(lx + 1, 26, C("darkwood", 0))
    # Traditional base tie-stretcher bar (족대)
    cv.hline(15, 32, 24, C("darkwood", 2))

    # --- Tea Service on Tabletop: Goryeo Celadon Teapot, Two Cups & Songpyeon Plate ---
    # 1) Jade-green Goryeo Celadon Teapot (청자 다관, x=14..21, y=3..11)
    cv.rect(16, 5, 20, 10, C("midori", 4))
    cv.rect(15, 6, 20, 9, C("midori", 5))
    cv.set(16, 6, C("midori", 6))
    cv.set(17, 6, C("white", 6))      # glossy celadon specular highlight
    cv.hline(16, 20, 10, C("midori", 2))
    cv.hline(16, 20, 11, C("darkwood", 1))  # pot contact shadow
    # Lid & lotus finial
    cv.hline(17, 19, 4, C("midori", 6))
    cv.set(18, 3, C("yellow", 4))
    # Left spout & right loop handle
    cv.set(14, 6, C("midori", 6))
    cv.set(14, 7, C("midori", 4))
    cv.set(21, 6, C("midori", 4))
    cv.set(21, 7, C("midori", 3))
    cv.set(21, 8, C("midori", 2))

    # 2) Two Matching Celadon Teacups with brewed green tea (찻잔)
    for cx, cy in [(16, 12), (21, 11)]:
        cv.rect(cx, cy, cx + 2, cy + 1, C("midori", 5))
        cv.set(cx + 1, cy, C("straw", 3))  # warm amber-green tea inside rim
        cv.hline(cx, cx + 2, cy + 2, C("midori", 2))

    # 3) White Porcelain Dish of Colorful Korean Songpyeon Rice Cakes (x=25..32, y=6..11)
    cv.rect(25, 7, 32, 10, C("white", 5))
    cv.hline(26, 31, 6, C("white", 6))
    cv.hline(26, 31, 11, C("coolwhite", 2))
    # Pink blossom songpyeon, mugwort green songpyeon, honey-sesame songpyeon
    cv.rect(26, 7, 27, 8, C("pink", 4))
    cv.set(26, 7, C("pink", 5))
    cv.rect(29, 7, 30, 8, C("foliage", 4))
    cv.set(29, 7, C("foliage", 5))
    cv.rect(28, 9, 29, 10, C("yellow", 4))
    cv.set(28, 9, C("cream", 6))

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c20-drum-bell-pav (2x3 = 32x48, Form-Class C)
# Vibrant ornate Korean cultural festival wooden stand suspending a
# crimson-and-gold painted ceremonial drum (대고) with dragon motif & drumsticks.
# ---------------------------------------------------------------------------
def gen_drum_bell_pav() -> Image.Image:
    cv = Canvas(32, 48)

    # Ground shadows under trestle feet & center drum
    cv.rect(3, 44, 30, 46, C("pavement", 0))

    # --- Ornate Wooden Pavilion Frame (Class C) ---
    # Miniature curved giwa-capped top crossbeam (y=3..9, x=2..29)
    cv.hline(4, 27, 3, C("ibushi", 5))
    cv.hline(3, 28, 4, C("kawara", 3))
    cv.hline(2, 29, 5, C("ibushi", 4))
    # Upturned eave tips
    cv.set(1, 4, C("ibushi", 6))
    cv.set(30, 4, C("ibushi", 5))
    cv.hline(3, 28, 6, C("kuro", 0))

    # Vibrant Dancheong (단청) painted lintel beam (y=7..8, x=3..28)
    for x in range(3, 29):
        mod = x % 4
        if mod == 0:
            cv.set(x, 7, C("yellow", 4))
            cv.set(x, 8, C("red", 3))
        elif mod in (1, 2):
            cv.set(x, 7, C("teal", 4))
            cv.set(x, 8, C("teal", 2))
        else:
            cv.set(x, 7, C("red", 4))
            cv.set(x, 8, C("yellow", 3))
    # Carved golden dragon-cloud beam ends (x=2..3, x=28..29, y=7..8)
    cv.rect(2, 7, 3, 8, C("yellow", 4))
    cv.rect(28, 7, 29, 8, C("yellow", 3))

    # Lower structural tie-beam (y=38..40, x=7..24)
    cv.hline(7, 24, 38, C("wood", 5))
    cv.hline(7, 24, 39, C("wood", 3))
    cv.hline(7, 24, 40, C("darkwood", 1))

    # Twin Vermilion-Lacquered Wooden Pillars (x=4..7 and x=24..27, y=9..41)
    for px0 in (4, 24):
        for y in range(9, 42):
            cv.set(px0, y, C("red", 2))
            cv.set(px0 + 1, y, C("red", 4))  # cylindrical highlight
            cv.set(px0 + 2, y, C("red", 3))
            cv.set(px0 + 3, y, C("maple", 0))
        # Gold brass collar bands
        for by in (10, 36):
            cv.hline(px0, px0 + 3, by, C("yellow", 4))
            cv.set(px0 + 3, by, C("yellow", 2))

    # 3/4 Stepped Hardwood Trestle Feet (left x=2..9, right x=22..29, y=40..45)
    for fx0 in (2, 22):
        # Rear foot projection (higher/darker y=39..41)
        cv.rect(fx0 + 1, 39, fx0 + 6, 40, C("darkwood", 2))
        # Front 3/4 trestle block (3px top y=41..43 + 2px front y=44..45)
        cv.rect(fx0, 41, fx0 + 7, 43, C("wood", 4))
        cv.hline(fx0 + 1, fx0 + 6, 41, C("wood", 5))
        cv.hline(fx0, fx0 + 7, 43, C("cedar", 5))  # front bevel edge
        cv.rect(fx0, 44, fx0 + 7, 45, C("wood", 2))
        cv.hline(fx0, fx0 + 7, 45, C("darkwood", 0))
        # Brass end-plates on trestle toes
        cv.set(fx0, 44, C("yellow", 3))
        cv.set(fx0 + 7, 44, C("yellow", 2))

    # --- Suspended Ceremonial Daego Drum (대고, x=8..23, y=12..34) ---
    # Seamless 3/4 Cylindrical Crimson Barrel Top + Circular Rawhide Drumhead!
    # First paint the 3/4 curved crimson wooden barrel rising 4px above the circular drumhead
    for y in range(12, 30):
        for x in range(8, 24):
            dx = x - 15.5
            dy = (y + 4 - 24.5) * 0.95  # shifted up 4px to form the 3/4 upper barrel cylinder!
            if dx * dx + dy * dy <= 54.0 and y <= 24:
                col = C("red", 4) if dx < -2 else (C("red", 3) if dx < 3 else C("red", 2))
                if dx * dx + dy * dy >= 43.0:
                    col = C("maple", 1)
                cv.set(x, y, col)

    # Golden coiled dragon & cloud motif painted on the visible 3/4 upper crimson barrel (y=13..16)
    for gx, gy in [(12, 14), (13, 13), (14, 14), (15, 13), (16, 13), (17, 14), (18, 13), (19, 14)]:
        cv.set(gx, gy, C("yellow", 4))
    cv.set(15, 13, C("yellow", 5))
    cv.set(16, 14, C("teal", 4))
    cv.set(14, 13, C("teal", 4))

    # Braided crimson & gold suspension cords from Dancheong beam to barrel rings
    for rx in (11, 20):
        cv.set(rx, 9, C("yellow", 4))
        cv.vline(rx, 10, 12, C("red", 4))
        cv.set(rx, 13, C("yellow", 5))
    # Side cords stabilizing drum to pillars
    cv.hline(8, 9, 23, C("red", 3))
    cv.hline(22, 23, 23, C("red", 3))

    # Circular Rawhide Drumhead (북가죽, centered at cx=15.5, cy=24.5, radius ~7.3)
    for y in range(16, 34):
        for x in range(8, 24):
            dx = x - 15.5
            dy = (y - 24.5) * 0.95
            d2 = dx * dx + dy * dy
            if d2 <= 54.0:
                if d2 >= 41.0:
                    # Crimson barrel rim & gleaming brass tack studs!
                    is_stud = ((x + y) % 3 == 0)
                    cv.set(x, y, C("yellow", 5) if is_stud else C("maple", 1))
                else:
                    # Warm taut rawhide parchment shading
                    col = C("cream", 6) if (dx + dy < -2) else (C("cream", 5) if (dx + dy < 4) else C("cream", 3))
                    cv.set(x, y, col)

    # Bold Swirling Korean Samtaegeuk (삼태극: Red, Blue, Gold) in center of drumhead (cx=15.5, cy=24.5)
    for y in range(21, 29):
        for x in range(12, 20):
            dx = x - 15.5
            dy = y - 24.5
            if dx * dx + dy * dy <= 14.5:
                if dy <= -0.5 and dx >= -1.5:
                    cv.set(x, y, C("red", 4) if dy < -1.5 else C("red", 3))
                elif dx < 0 and dy > -1.0:
                    cv.set(x, y, C("blue", 4) if dx < -1.5 else C("blue", 3))
                else:
                    cv.set(x, y, C("yellow", 4))
    cv.set(15, 23, C("red", 4))
    cv.set(14, 25, C("blue", 4))
    cv.set(17, 25, C("yellow", 5))
    cv.set(16, 24, C("yellow", 5))

    # --- Holstered Pair of Ceremonial Drumsticks (북채) on Right Pillar (x=24..30, y=27..35) ---
    cv.hline(25, 28, 31, C("yellow", 4))  # brass holder bracket
    cv.rect(28, 27, 29, 28, C("white", 6))  # round padded mallet head
    cv.set(28, 28, C("red", 4))             # red silk binding
    for i in range(5):
        cv.set(28 - (i // 2), 29 + i, C("cedar", 6))
        cv.set(29 - (i // 2), 29 + i, C("cedar", 4))

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c20-souvenir-magnet (3x2 = 48x32, Form-Class A)
# Colorful Seoul tourist souvenir kiosk displaying painted folding hand-fans,
# miniature hanbok dolls, keychains, and postcard spinner.
# ---------------------------------------------------------------------------
def gen_souvenir_magnet() -> Image.Image:
    cv = Canvas(48, 32)

    # Ground shadows under kiosk & spinning postcard tower
    cv.rect(4, 29, 46, 30, C("pavement", 0))

    # --- Form-Class A: Main Wooden Souvenir Kiosk (x=2..33, y=2..29) ---
    # 8px deep 3/4 Saekdong-striped Awning Roof (y=2..9, x=2..33)
    cv.hline(3, 32, 2, C("cedar", 6))
    cv.hline(2, 33, 3, C("cedar", 4))

    stripe_ramps = ["red", "cream", "navy", "teal", "yellow", "red", "cream", "navy"]
    for y in range(4, 9):
        for x in range(2, 34):
            s_idx = ((x - 2) // 4) % len(stripe_ramps)
            rmp = stripe_ramps[s_idx]
            in_band = (x - 2) % 4
            if x in (2, 33):
                col = C("darkwood", 1)
            elif y == 8:
                # Crisp 1px front awning crease highlight
                col = C(rmp, min(5, len(RAMPS[rmp]) - 1))
            elif in_band == 0:
                col = C(rmp, 2)
            else:
                col = C(rmp, 4) if y <= 6 else C(rmp, 3)
            cv.set(x, y, col)

    # Scalloped valance (y=9..10) + 1px dark under-eave shadow (y=11)
    for x in range(2, 34):
        s_idx = ((x - 2) // 4) % len(stripe_ramps)
        rmp = stripe_ramps[s_idx]
        cv.set(x, 9, C(rmp, 3))
        if (x - 2) % 4 in (1, 2):
            cv.set(x, 10, C(rmp, 2))
        else:
            cv.set(x, 10, C("darkwood", 0))
    cv.hline(3, 32, 11, C("darkwood", 0))

    # Kiosk Side Frames & Upper Fan Display Backboard (y=12..17, x=3..32)
    cv.rect(3, 12, 32, 17, C("darkwood", 1))
    cv.vline(3, 12, 28, C("cedar", 4))
    cv.vline(32, 12, 28, C("wood", 1))

    # Three Open Painted Korean Folding Hand-Fans (합죽선 부채) on backboard!
    def draw_fan(cx: int, cy: int, c_outer: tuple, c_mid: tuple, c_core: tuple) -> None:
        for dy in range(-3, 1):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if d2 <= 10:
                    if d2 >= 6:
                        cv.set(cx + dx, cy + dy, c_outer)
                    elif d2 >= 2:
                        cv.set(cx + dx, cy + dy, c_mid)
                    else:
                        cv.set(cx + dx, cy + dy, c_core)
        cv.set(cx, cy, C("cedar", 6))  # bamboo fan pivot

    # Fan 1: Blossom Pink & White
    draw_fan(7, 16, C("pink", 4), C("white", 6), C("pink", 3))
    # Fan 2: Iconic Red-Blue-Gold Taegeuk Fan
    draw_fan(15, 16, C("yellow", 4), C("red", 4), C("blue", 4))
    cv.set(14, 15, C("red", 4))
    cv.set(16, 15, C("blue", 4))
    # Fan 3: Jade Celadon Landscape Fan
    draw_fan(23, 16, C("teal", 4), C("cream", 5), C("teal", 2))

    # Hanging Norigae Keychains on right hook bar (x=28..31, y=12..17)
    for kx, rmp in [(28, "red"), (30, "yellow"), (31, "teal")]:
        cv.set(kx, 12, C("steel", 5))
        cv.set(kx, 13, C("yellow", 4))
        cv.vline(kx, 14, 16, C(rmp, 4))

    # 5px deep 3/4 Cedar Countertop Ledge (y=18..22, x=2..33)
    cv.rect(2, 18, 33, 21, C("cedar", 5))
    cv.hline(3, 32, 18, C("cedar", 4))
    cv.hline(2, 33, 21, C("cedar", 6))  # crisp front counter edge
    cv.hline(3, 32, 22, C("darkwood", 0))

    # Row of 4 Miniature Hanbok Dolls (한복 인형) standing on counter (y=15..20)
    dolls = [
        (5, "pink", "white", False),
        (10, "blue", "navy", True),     # scholar with tiny black gat hat!
        (15, "red", "yellow", False),
        (20, "teal", "pink", False),
    ]
    for dx, skirt_r, top_r, has_gat in dolls:
        if has_gat:
            cv.hline(dx - 1, dx + 2, 15, C("kuro", 0))  # gat brim
        cv.set(dx, 15 if not has_gat else 14, C("kuro", 1))
        cv.set(dx + 1, 15, C("kuro", 1))
        # Face
        cv.set(dx, 16, C("kinari", 4))
        cv.set(dx + 1, 16, C("kinari", 5))
        # Jeogori upper jacket
        cv.hline(dx, dx + 1, 17, C(top_r, 4 if top_r != "white" else 6))
        # Flared Chima skirt / coat
        cv.hline(dx - 1, dx + 2, 18, C(skirt_r, 4))
        cv.hline(dx - 1, dx + 2, 19, C(skirt_r, 3))
        cv.set(dx, 18, C(skirt_r, 5))

    # Mini gift boxes on right end of counter (x=25..31, y=17..20)
    cv.rect(25, 18, 27, 20, C("yellow", 4))
    cv.set(26, 18, C("red", 4))
    cv.rect(29, 17, 31, 20, C("pink", 4))
    cv.set(30, 17, C("white", 6))

    # Lower Kiosk Base with Colorful Seoul Fridge-Magnet Grid Board (y=23..29, x=3..32)
    cv.rect(3, 23, 32, 28, C("wood", 3))
    cv.rect(5, 24, 30, 27, C("kuro", 1))  # dark magnetic metal display board
    magnet_cols = ["red", "yellow", "blue", "pink", "teal", "orange", "white", "green"]
    m_i = 0
    for my in (24, 26):
        for mx in range(6, 29, 3):
            rmp = magnet_cols[m_i % len(magnet_cols)]
            hi = 6 if rmp == "white" else 4
            cv.rect(mx, my, mx + 1, my + 1, C(rmp, hi))
            cv.set(mx + 1, my + 1, C(rmp, max(1, hi - 2)))
            m_i += 1
    cv.hline(3, 32, 29, C("darkwood", 0))

    # --- Rotating Wire Postcard Spinner Tower on Right (x=35..45, y=5..29) ---
    # Top header tag & 3/4 wire crown (y=5..7)
    cv.rect(38, 5, 42, 6, C("red", 4))
    cv.hline(39, 41, 5, C("yellow", 5))
    cv.hline(36, 44, 7, C("steel", 5))
    # Central metal spindle (x=40, y=7..28)
    cv.vline(40, 7, 28, C("steel", 3))

    # 4 tiers x 2 columns of colorful mini Seoul scenic postcards (y=8..24)
    card_themes = [
        ("blue", "yellow"),   # night Namsan tower
        ("pink", "white"),    # cherry blossom palace
        ("teal", "orange"),   # Bukchon sunset roof
        ("navy", "pink"),     # neon city night
        ("orange", "cream"),  # autumn doldam-gil
        ("blue", "white"),    # Han river bridge
        ("green", "yellow"),  # royal garden pavilion
        ("red", "cream"),     # traditional mask/fan card
    ]
    ci = 0
    for ty in (8, 12, 16, 20):
        for tx in (36, 41):
            sky_r, acc_r = card_themes[ci]
            cv.rect(tx, ty, tx + 3, ty + 3, C("white", 5))
            cv.rect(tx + 1, ty + 1, tx + 2, ty + 1, C(sky_r, 4))
            acc_hi = 6 if acc_r == "white" else 4
            cv.set(tx + 1, ty + 2, C(acc_r, acc_hi))
            cv.set(tx + 2, ty + 2, C(sky_r, 2))
            ci += 1

    # 3/4 Cross-Legged Caster Stand Base (y=25..29, x=35..45)
    cv.hline(37, 43, 26, C("steel", 4))
    cv.set(36, 27, C("steel", 4))
    cv.set(35, 28, C("steel", 3))
    cv.set(35, 29, C("kuro", 0))
    cv.set(44, 27, C("steel", 3))
    cv.set(45, 28, C("steel", 2))
    cv.set(45, 29, C("kuro", 0))
    cv.vline(40, 26, 29, C("steel", 5))
    cv.set(40, 29, C("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c20-street-portrait (2x2 = 32x32, Form-Class C)
# Charming street-artist sidewalk setup: wooden easel clipped with smiling
# caricature sketches, pastel chalk box, and twin folding stools.
# ---------------------------------------------------------------------------
def gen_street_portrait() -> Image.Image:
    cv = Canvas(32, 32)

    # Ground shadows under sitter stool, easel/chalk box, and artist stool
    cv.rect(2, 27, 10, 29, C("pavement", 0))
    cv.rect(11, 27, 23, 30, C("pavement", 0))
    cv.rect(23, 28, 31, 30, C("pavement", 0))

    # --- Wooden A-Frame Easel & Caricature Sketchboard (x=9..24, y=2..27) ---
    # Rear support leg (offset higher & darker for 3/4 depth)
    cv.vline(17, 19, 23, C("darkwood", 1))
    # Front splayed A-frame legs
    for dy in range(9):
        lx = 13 - (dy // 3)
        rx = 21 + (dy // 3)
        y = 19 + dy
        cv.set(lx, y, C("cedar", 5))
        cv.set(lx + 1, y, C("wood", 2))
        cv.set(rx, y, C("cedar", 4))
        cv.set(rx + 1, y, C("darkwood", 1))

    # Top easel mast & silver binder clip (y=2..4)
    cv.rect(16, 2, 18, 3, C("cedar", 5))
    cv.set(18, 2, C("wood", 2))

    # Wooden Drawing Board (x=11..23, y=4..18)
    cv.rect(11, 4, 23, 18, C("wood", 3))
    cv.hline(11, 23, 4, C("cedar", 5))
    cv.vline(11, 4, 18, C("cedar", 4))
    cv.vline(23, 4, 18, C("darkwood", 1))

    # Bright White Sketch Pad clipped to board (x=12..22, y=5..17)
    cv.rect(12, 5, 22, 17, C("white", 6))
    cv.vline(22, 5, 17, C("coolwhite", 4))
    # Silver binder clip at top center (x=16..18, y=4..5)
    cv.hline(16, 18, 4, C("steel", 6))
    cv.hline(16, 18, 5, C("steel", 4))

    # Cute Smiling Caricature Portrait on the Sketch Pad!
    # Fluffy dark hair (x=14..20, y=6..9)
    cv.hline(15, 19, 6, C("kuro", 1))
    cv.hline(14, 20, 7, C("kuro", 1))
    cv.set(14, 8, C("kuro", 2))
    cv.set(15, 8, C("kuro", 1))
    cv.set(19, 8, C("kuro", 1))
    cv.set(20, 8, C("kuro", 2))
    # Warm caricature face (x=14..20, y=8..13)
    cv.rect(15, 8, 19, 13, C("kinari", 4))
    cv.set(14, 9, C("kinari", 4))
    cv.set(20, 9, C("kinari", 3))
    cv.set(14, 10, C("kinari", 4))
    cv.set(20, 10, C("kinari", 3))
    # Happy eyes, rosy cheeks & big smile!
    cv.set(15, 10, C("kuro", 1))
    cv.set(19, 10, C("kuro", 1))
    cv.set(14, 11, C("pink", 4))
    cv.set(20, 11, C("pink", 4))
    cv.hline(16, 18, 12, C("red", 3))
    # Blue shirt shoulders (y=14..16)
    cv.hline(15, 19, 14, C("blue", 4))
    cv.hline(14, 20, 15, C("blue", 4))
    cv.set(17, 14, C("white", 6))  # collar V

    # Bonus pinned mini sample sketch card on left edge of easel (x=8..12, y=7..12)
    cv.rect(8, 7, 11, 12, C("cream", 6))
    cv.hline(8, 11, 7, C("cream", 4))
    cv.set(9, 7, C("red", 4))      # red pushpin!
    cv.hline(9, 10, 8, C("kuro", 2))
    cv.rect(9, 9, 10, 10, C("kinari", 4))
    cv.hline(9, 10, 11, C("teal", 4))

    # Easel pencil/brush ledge (x=10..24, y=18..19)
    cv.hline(10, 24, 18, C("cedar", 6))
    cv.hline(10, 24, 19, C("wood", 2))
    cv.set(12, 17, C("red", 4))
    cv.set(21, 17, C("yellow", 4))

    # --- Open Wooden Pastel Chalk Box on Ground (x=13..20, y=24..29) ---
    cv.rect(13, 24, 20, 28, C("wood", 3))
    cv.hline(13, 20, 24, C("cedar", 5))
    cv.hline(13, 20, 29, C("darkwood", 0))
    # Rainbow pastel chalk sticks neatly lined inside box (y=25..27)
    chalks = ["pink", "yellow", "orange", "teal", "blue", "white"]
    for idx_c, rmp in enumerate(chalks):
        hi = 6 if rmp == "white" else 4
        cv.vline(14 + idx_c, 25, 27, C(rmp, hi))

    # --- Twin Folding Stools (Sitter Front-Left, Artist Front-Right) ---
    # 1) Sitter's Blue Canvas Folding Stool (x=2..9, y=18..28)
    cv.hline(3, 8, 18, C("blue", 5))
    cv.hline(2, 9, 19, C("blue", 4))
    cv.hline(2, 9, 20, C("blue", 2))
    cv.set(2, 19, C("white", 6))
    cv.set(9, 19, C("white", 5))
    # Crossed folding steel X-legs (3/4 depth offset)
    for i in range(7):
        cv.set(3 + (i * 5) // 6, 21 + i, C("steel", 2))  # rear X bar
        cv.set(8 - (i * 5) // 6, 21 + i, C("steel", 5))  # front X bar
    cv.set(2, 28, C("kuro", 1))
    cv.set(8, 28, C("kuro", 1))

    # 2) Artist's Warm Terracotta-Red Canvas Folding Stool (x=23..30, y=19..29)
    cv.hline(24, 29, 19, C("orange", 4))
    cv.hline(23, 30, 20, C("red", 4))
    cv.hline(23, 30, 21, C("red", 2))
    # Crossed folding hardwood X-legs
    for i in range(7):
        cv.set(24 + (i * 5) // 6, 22 + i, C("wood", 2))
        cv.set(29 - (i * 5) // 6, 22 + i, C("cedar", 5))
    cv.set(23, 29, C("darkwood", 1))
    cv.set(29, 29, C("darkwood", 1))

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c20-slow-mailbox (1x3 = 16x48, Form-Class A)
# Tall nostalgic crimson Korean 'SLOW MAILBOX' pillar post with wooden roof
# trim and small attached postcard writing ledge.
# ---------------------------------------------------------------------------
def gen_slow_mailbox() -> Image.Image:
    cv = Canvas(16, 48)

    # Ground shadow (bottom-right)
    cv.rect(4, 44, 14, 46, C("pavement", 0))
    cv.set(14, 44, TRANSPARENT)

    # --- Form-Class A: 9px Deep 3/4 Pitched Cedar Shingle Roof (y=3..11, x=1..14) ---
    cv.hline(2, 12, 3, C("cedar", 6))
    cv.hline(2, 13, 4, C("cedar", 5))

    for y in range(5, 10):
        x0 = 1 if y >= 6 else 2
        x1 = 13 if y < 7 else 14
        for x in range(x0, x1 + 1):
            seam = (x % 3 == 0)
            if x == x0:
                col = C("cedar", 5)
            elif x == x1:
                col = C("wood", 2)
            elif seam:
                col = C("wood", 3)
            else:
                col = C("cedar", 5) if (x < 8 and y < 8) else C("cedar", 4)
            cv.set(x, y, col)

    # Crisp 1px wooden front fascia edge (y=10) + 1px dark under-eave shadow (y=11)
    cv.hline(1, 14, 10, C("cedar", 5))
    cv.set(13, 10, C("cedar", 3))
    cv.set(14, 10, C("wood", 2))
    cv.hline(2, 12, 11, C("darkwood", 0))

    # --- Nostalgic Crimson Pillar Post Body (y=12..41, x=2..12) ---
    for y in range(12, 42):
        cv.set(2, y, C("maple", 1))
        cv.set(3, y, C("red", 4))    # left specular highlight strip
        cv.set(4, y, C("red", 4) if y < 26 else C("red", 3))
        for x in range(5, 10):
            cv.set(x, y, C("red", 3))
        cv.set(10, y, C("red", 2))
        cv.set(11, y, C("maple", 2))
        cv.set(12, y, C("maple", 0))

    # Brass-trimmed Mail Drop Hood & Recessed Dark Slot (y=13..17, x=4..10)
    cv.hline(4, 10, 14, C("yellow", 5))
    cv.hline(4, 10, 15, C("yellow", 3))
    cv.hline(4, 10, 16, C("ink", 0))     # deep mail slot opening
    cv.hline(4, 10, 17, C("red", 4))     # lower slot lip

    # Nostalgic Cream & Brass 'SLOW MAILBOX' Snail Emblem Plaque (y=19..24, x=4..10)
    cv.rect(4, 19, 10, 24, C("cream", 5))
    cv.hline(4, 10, 19, C("yellow", 4))
    cv.hline(4, 10, 24, C("yellow", 2))
    # Cute golden spiral snail / slow-clock icon in center of plaque
    cv.rect(6, 20, 8, 22, C("yellow", 4))
    cv.set(7, 21, C("orange", 3))
    cv.set(9, 22, C("wood", 3))  # snail head
    cv.hline(5, 8, 23, C("red", 3))

    # --- Attached 3/4 Wooden Postcard Writing Ledge (y=26..32, x=3..14) ---
    # 4px 3/4 cedar desk shelf top (y=26..29) jutting slightly forward/right
    cv.rect(3, 26, 14, 29, C("cedar", 5))
    cv.hline(3, 13, 26, C("cedar", 6))
    cv.vline(14, 26, 29, C("wood", 3))
    # Tiny white postcard with red stamp + tethered pen resting on the shelf!
    cv.rect(5, 27, 9, 28, C("white", 6))
    cv.set(8, 27, C("red", 4))      # tiny red postage stamp
    cv.set(6, 28, C("coolwhite", 3))
    cv.set(11, 27, C("yellow", 4))  # brass pen
    cv.set(12, 28, C("kuro", 2))    # pen cord
    # 1px front wooden lip (y=30) + angled wooden support brackets & cast shadow
    cv.hline(3, 14, 30, C("cedar", 3))
    cv.set(14, 30, C("wood", 1))
    cv.hline(3, 12, 31, C("maple", 0))  # shadow cast onto crimson body
    cv.set(4, 31, C("wood", 2))
    cv.set(4, 32, C("wood", 1))
    cv.set(12, 31, C("wood", 2))
    cv.set(13, 31, C("wood", 1))
    cv.set(12, 32, C("darkwood", 1))

    # Lower Collection Door Outline & Brass Keyhole (y=33..40, x=4..10)
    cv.hline(4, 10, 33, C("maple", 1))
    cv.vline(4, 33, 40, C("maple", 1))
    cv.vline(10, 33, 40, C("red", 4))
    cv.hline(4, 10, 40, C("red", 4))
    cv.set(9, 36, C("yellow", 4))  # brass lock keyhole

    # --- 3/4 Granite Plinth Footing (y=42..45, x=2..13) ---
    cv.hline(2, 13, 42, C("stone", 6))
    cv.set(2, 42, C("stone", 4))
    cv.set(13, 42, C("stone", 3))
    cv.hline(2, 13, 43, C("stone", 4))
    cv.hline(2, 13, 44, C("stone", 2))
    cv.set(13, 43, C("stone", 2))
    cv.set(13, 44, C("stone", 1))
    cv.hline(2, 13, 45, C("stone", 0))

    return cv.img


# ---------------------------------------------------------------------------
# Spec Registry, Strict Self-Verification & 4x Labeled QA Contact Sheet
# ---------------------------------------------------------------------------
SPRITE_SPECS = [
    ("mo2k-c20-hanok-lamp-post", 16, 64, "C", gen_hanok_lamp_post),
    ("mo2k-c20-stone-wall-doldam", 64, 32, "A", gen_stone_wall_doldam),
    ("mo2k-c20-heritage-plaque", 32, 32, "B", gen_heritage_plaque),
    ("mo2k-c20-wish-wall-locks", 48, 48, "C", gen_wish_wall_locks),
    ("mo2k-c20-pojangmacha-cart", 64, 48, "A", gen_pojangmacha_cart),
    ("mo2k-c20-tea-pavilion-tbl", 48, 32, "A", gen_tea_pavilion_tbl),
    ("mo2k-c20-drum-bell-pav", 32, 48, "C", gen_drum_bell_pav),
    ("mo2k-c20-souvenir-magnet", 48, 32, "A", gen_souvenir_magnet),
    ("mo2k-c20-street-portrait", 32, 32, "C", gen_street_portrait),
    ("mo2k-c20-slow-mailbox", 16, 48, "A", gen_slow_mailbox),
]


def verify_image(name: str, img: Image.Image, exp_w: int, exp_h: int) -> None:
    assert img.size == (exp_w, exp_h), f"{name}: size {img.size} != {(exp_w, exp_h)}"
    px = img.load()
    opaque = 0
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, (
                    f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
                )
    assert opaque > 0, f"{name}: empty sprite"


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 310
    cell_h = 320
    pad = 16
    header_h = 46

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c20_b08 (Korean Alley Heritage & Culture 10pc) -- 4x Nearest-Neighbor QA Sheet",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, w, h, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background (neutral mid-slate street tone so both dark outlines & bright highlights pop)
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(56, 58, 72, 255),
            outline=(92, 96, 114, 255),
            width=1,
        )

        # Label header
        short_id = name.replace("mo2k-c20-", "")
        title = f"#{idx + 1} {short_id} ({w // 16}x{h // 16} | {w}x{h}px) [Class {fclass}]"
        draw.text((cx0 + 12, cy0 + 12), title, fill=(248, 236, 160, 255), font=font)

        # 4x Nearest-Neighbor sprite stage with subtle 16px*4 (=64px) tile grid
        up = img.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
        stage_x = cx0 + (cell_w - 40 - w * 4) // 2
        stage_y = cy0 + 42 + (cell_h - 60 - h * 4) // 2

        # Checkerboard stage under sprite
        for gy in range(0, h * 4, 16):
            for gx in range(0, w * 4, 16):
                chk = (68, 70, 86, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 62, 78, 255)
                draw.rectangle(
                    [stage_x + gx, stage_y + gy, stage_x + gx + 15, stage_y + gy + 15],
                    fill=chk,
                )
        # 16px tile boundary lines
        for tx in range(0, w * 4 + 1, 64):
            draw.line([stage_x + tx, stage_y, stage_x + tx, stage_y + h * 4], fill=(96, 102, 122, 255))
        for ty in range(0, h * 4 + 1, 64):
            draw.line([stage_x, stage_y + ty, stage_x + w * 4, stage_y + ty], fill=(96, 102, 122, 255))

        sheet.alpha_composite(up, (stage_x, stage_y))

        # 1x actual-size preview inset in bottom-right of each card
        inset_x = cx0 + cell_w - w - 18
        inset_y = cy0 + cell_h - h - 18
        draw.rectangle(
            [inset_x - 3, inset_y - 15, inset_x + w + 2, inset_y + h + 2],
            fill=(44, 46, 58, 255),
            outline=(84, 88, 106, 255),
        )
        draw.text((inset_x, inset_y - 13), "1x", fill=(180, 186, 200, 255), font=font)
        sheet.alpha_composite(img, (inset_x, inset_y))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for name, w, h, fclass, fn in SPRITE_SPECS:
        img = fn()
        verify_image(name, img, w, h)
        out_path = PIECES_DIR / f"{name}.png"
        img.save(out_path)
        rendered.append((name, w, h, fclass, img))
        print(f"[OK] {out_path.name} ({w}x{h}px, Form-Class {fclass})")

    build_preview_4x(rendered)
    print(f"[OK] Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
