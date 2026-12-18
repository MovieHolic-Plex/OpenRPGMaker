#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b03_overpass-deck.

Generates 6 Gold-standard 3/4 top-down RPG assets for `jp-city`:
  1. jp-ogv2-overpass-deck-red.png (32x96, 2x6)   - Horizontally seamless Japanese pedestrian overpass bridge deck
  2. jp-ogv2-platform-edge.png     (16x32, 1x2)   - Japanese train station concrete platform edge w/ tactile blocks
  3. jp-ogv2-pool.png              (464x304, 29x19)- Iconic Japanese school outdoor 25m 6-lane swimming pool complex
  4. jp-ogv2-postbox-red.png       (16x32, 1x2)   - Classic red Japan-Post street mailbox (〒) on silver pedestal
  5. jp-ogv2-pots.png              (32x16, 2x1)   - Japanese shitamachi alley terracotta & ceramic flower pots
  6. jp-ogv2-prop-a-frame.png      (16x16, 1x1)   - Compact cafe/shop wooden A-frame sidewalk chalkboard stand

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-overpass-deck-red.png (32x96, 2x6)
#    Japanese pedestrian overpass bridge deck segment (horizontally seamless!)
# =============================================================================
def gen_overpass_deck_red() -> Path:
    c = Canvas(32, 96)
    steel, kuro = R["steel"], R["kuro"]
    conc, pave = R["concrete"], R["pavement"]
    red, brk, maple, aka = R["red"], R["brick"], R["maple"], R["aka"]
    yel, ink, asp = R["yellow"], R["ink"], R["asphalt"]

    # --- Row 0 (y=0..15): North Tubular Steel Handrail & Crimson Base Curb ---
    # Top tubular rail (y=2..4) - 100% seamless across x=0..31
    c.hline(0, 31, 1, steel[1])  # crisp dark steel upper outline
    c.hline(0, 31, 2, steel[6])  # bright top-left specular gleam
    c.hline(0, 31, 3, steel[4])  # brushed cylindrical tube midtone
    c.hline(0, 31, 4, steel[1])  # tube underside shadow

    # Mid safety rail (y=8..9)
    c.hline(0, 31, 8, steel[5])
    c.hline(0, 31, 9, steel[2])

    # Vertical balusters every 4px (x = 1, 5, 9, 13, 17, 21, 25, 29)
    # and heavier main stanchion posts every 16px (x = 7..8, 23..24)
    for bx in range(1, 32, 4):
        for y in range(5, 13):
            if y in (8, 9):
                continue
            c.set(bx, y, steel[4])
            c.set(bx + 1, y, steel[1])

    for sx in (7, 23):
        c.set(sx, 1, steel[5])
        c.set(sx + 1, 1, steel[3])
        c.set(sx, 2, R["white"][6])
        for y in range(4, 14):
            c.set(sx, y, steel[5])
            c.set(sx + 1, y, steel[2])
            c.set(sx + 2, y, steel[0])

    # Raised crimson-red steel kickplate / splash curb (y=13..15)
    c.hline(0, 31, 13, red[4])
    for x in range(0, 32, 8):
        c.set(x + 2, 13, aka[5])
        c.set(x + 6, 13, red[3])
    c.hline(0, 31, 14, brk[3])
    for x in range(3, 32, 8):
        c.set(x, 14, steel[5])  # anchor bolt head
        c.set(x + 1, 14, maple[1])
    c.hline(0, 31, 15, maple[1])

    # --- Rows 1 & 2 (y=16..47): Pale Anti-Slip Paved Walkway Deck (2 lanes) ---
    # Base pale anti-slip concrete & resin deck fill
    for y in range(16, 48):
        for x in range(32):
            # Subtle warm-pale concrete pebble/anti-slip grain (seamless period 16)
            grain = ((x * 5 + y * 3) % 7)
            if grain == 0:
                col = conc[6]
            elif grain in (1, 2):
                col = conc[5]
            elif grain in (3, 4):
                col = pave[6]
            else:
                col = pave[5]
            c.set(x, y, col)

    # North curb cast shadow & drainage gutter (y=16..19)
    c.hline(0, 31, 16, pave[1])
    c.hline(0, 31, 17, pave[2])
    # Cast shadow notches from vertical stanchions/balusters onto deck
    for bx in range(1, 32, 4):
        c.set((bx + 1) % 32, 18, pave[3])
        c.set((bx + 2) % 32, 18, pave[3])
    for sx in (7, 23):
        c.set(sx + 1, 18, pave[2])
        c.set(sx + 2, 18, pave[2])
        c.set(sx + 2, 19, pave[3])

    # Recessed steel drainage channel & weep holes along north & south deck edges
    c.hline(0, 31, 19, pave[4])
    c.hline(0, 31, 44, pave[4])
    for wx in (3, 11, 19, 27):
        c.set(wx, 19, pave[2])
        c.set(wx, 44, pave[2])

    # Classic Japanese hodokyo terracotta-red anti-slip abrasive safety border strips (y=20..21 & y=42..43)
    for x in range(32):
        c.set(x, 20, aka[5] if (x % 2 == 0) else brk[5])
        c.set(x, 21, brk[4] if (x % 2 == 1) else red[3])
        c.set(x, 42, aka[5] if (x % 2 == 0) else brk[5])
        c.set(x, 43, brk[4] if (x % 2 == 1) else red[3])

    # Crisp horizontal ribbed anti-slip tread grooves across pale walkway (y=23..40)
    for y in (24, 27, 30, 34, 37, 40):
        for x in range(32):
            if x in (0, 16):
                continue
            c.set(x, y, pave[4] if ((x + y) % 3 != 0) else conc[4])
            c.set(x, y + 1, conc[6] if ((x + y) % 2 == 0) else pave[6])

    # Center lane subtle painted divider dash & expansion joint seam
    c.hline(0, 31, 32, pave[4])
    for x in range(2, 14):
        c.set(x, 32, conc[6])
    for x in range(18, 30):
        c.set(x, 32, conc[6])

    # Transverse aluminum expansion joint every 16px (x=0 and x=16) - tiles seamlessly!
    for jx in (0, 16):
        for y in range(19, 45):
            c.set(jx, y, steel[3] if (y % 2 == 0) else pave[3])
            c.set(jx + 1, y, conc[6] if y not in (20, 21, 42, 43) else aka[6])

    # --- Row 3 (y=42..63): South Tubular Handrail + Crimson-Red Steel Truss Girder ---
    # South handrail stands along y=41..49 (walkway deck peeks cleanly between balusters!)
    c.hline(0, 31, 41, steel[1])
    c.hline(0, 31, 42, steel[6])
    c.hline(0, 31, 43, steel[4])
    c.hline(0, 31, 44, steel[1])
    c.hline(0, 31, 47, steel[5])
    c.hline(0, 31, 48, steel[2])

    for bx in range(1, 32, 4):
        for y in (45, 46, 49):
            c.set(bx, y, steel[4])
            c.set(bx + 1, y, steel[1])

    for sx in (7, 23):
        c.set(sx, 41, steel[5])
        c.set(sx + 1, 41, steel[3])
        c.set(sx, 42, R["white"][6])
        for y in range(44, 50):
            c.set(sx, y, steel[5])
            c.set(sx + 1, y, steel[2])
            c.set(sx + 2, y, steel[0])

    # --- Weathered Crimson-Red Steel Truss Side Girder (y=50..63, 2x 16px bays) ---
    # Upper I-beam flange (y=50..52)
    c.hline(0, 31, 50, aka[5])
    for x in range(0, 32, 4):
        c.set(x, 50, aka[6])  # sunlit rivet/flange catch-light
    c.hline(0, 31, 51, red[3])
    c.hline(0, 31, 52, maple[0])  # deep shadow under top flange overhang!

    # Recessed dark crimson web cavity (y=53..60)
    c.rect(0, 53, 31, 60, maple[1])
    c.hline(0, 31, 53, maple[0])
    c.hline(0, 31, 60, brk[1])

    # Two 16px Warren/Pratt Truss Bays: [0..15] and [16..31] (100% periodic at 16px -> seamless!)
    for bay_x in (0, 16):
        # Vertical stiffener I-ribs at bay edges (bay_x and bay_x+15) + center post (bay_x+7..8)
        c.vline(bay_x, 52, 61, red[3])
        c.vline(bay_x + 15, 52, 61, maple[0])
        c.vline(bay_x + 7, 52, 61, red[4])
        c.vline(bay_x + 8, 52, 61, maple[1])

        # Diagonal crimson steel truss struts forming crisp V/X bracing inside each bay:
        # Left diagonal: top-left (bay_x+1, 53) -> bottom-center (bay_x+6, 60)
        for i in range(7):
            tx = bay_x + 1 + i
            ty = 53 + min(7, i)
            c.set(tx, ty, red[4] if i < 4 else red[3])
            if ty + 1 <= 60:
                c.set(tx, ty + 1, brk[3])
            if tx > bay_x + 1 and ty + 2 <= 60:
                c.set(tx - 1, ty + 1, maple[0])

        # Right diagonal: bottom-center (bay_x+9, 60) -> top-right (bay_x+14, 53)
        for i in range(6):
            tx = bay_x + 9 + i
            ty = 59 - i
            c.set(tx, ty, red[4])
            c.set(tx, ty + 1, brk[3])
            if tx + 1 <= bay_x + 14:
                c.set(tx + 1, ty + 1, maple[0])

        # Bolted steel gusset plates & silver/rust rivets at truss nodes
        for gx, gy in [(bay_x + 1, 53), (bay_x + 14, 53), (bay_x + 7, 53), (bay_x + 6, 60), (bay_x + 9, 60)]:
            c.set(gx, gy, brk[4])
        c.set(bay_x + 1, 54, steel[5])
        c.set(bay_x + 7, 54, steel[5])
        c.set(bay_x + 14, 54, steel[4])
        c.set(bay_x + 7, 59, steel[4])

        # Subtle weathered rust streak near stiffener joint
        c.set(bay_x + 14, 58, R["rooftile"][2])
        c.set(bay_x + 14, 59, R["rooftile"][3])

    # Lower I-beam flange (y=61..63)
    c.hline(0, 31, 61, red[4])
    for x in range(2, 32, 8):
        c.set(x, 61, aka[5])
    c.hline(0, 31, 62, brk[2])
    c.hline(0, 31, 63, maple[0])  # tinted dark crimson bottom outline

    # --- Rows 4 & 5 (y=64..95): Bridge Soffit, Steel Pier Column & Road Cast Shadow ---
    # Deep soffit under-girder crossbeam & bearing bracket (y=64..66)
    c.hline(0, 31, 64, kuro[0])
    c.hline(0, 31, 65, kuro[1])
    # Steel bearing saddle centered at x=11..20, y=65..68
    c.rect(11, 65, 20, 67, steel[1])
    c.hline(12, 19, 66, steel[3])
    c.set(12, 66, steel[4])
    c.hline(12, 19, 68, kuro[0])

    # Continuous horizontal cast shadow of overpass deck across road below (y=86..93, x=0..31)
    # 100% seamless horizontally so road beneath bridge lies in crisp cool shadow!
    c.hline(0, 31, 86, ink[1])
    for y in range(87, 93):
        c.hline(0, 31, y, ink[0])
    c.hline(0, 31, 93, ink[1])

    # Central cylindrical painted steel pier column (x=13..18, y=68..91)
    for y in range(68, 91):
        under_shadow = y < 71
        c.set(13, y, steel[1] if under_shadow else steel[2])  # left outline
        c.set(14, y, steel[3] if under_shadow else steel[6])  # bright sunlit highlight
        c.set(15, y, steel[2] if under_shadow else steel[5])  # lit body
        c.set(16, y, steel[1] if under_shadow else steel[3])  # mid-shadow
        c.set(17, y, kuro[1] if under_shadow else steel[2])   # core shadow
        c.set(18, y, kuro[0])                                 # right dark steel outline

    # Yellow/black hazard reflector collar on lower pier (y=82..84) - authentic Japanese road pier!
    for y in (82, 83):
        c.set(14, y, yel[5])
        c.set(15, y, yel[4])
        c.set(16, y, kuro[1])
        c.set(17, y, yel[2])

    # Concrete pier footing plinth (x=11..20, y=90..94) + extra cast shadow right
    c.hline(12, 19, 90, conc[5])
    c.set(12, 90, conc[6])
    c.set(19, 90, conc[3])
    for y in (91, 92, 93):
        c.set(11, y, conc[1])
        c.set(12, y, conc[4] if y == 91 else conc[3])
        for x in range(13, 18):
            c.set(x, y, conc[3] if y == 91 else conc[2])
        c.set(18, y, conc[1])
        c.set(19, y, conc[0])
    c.hline(12, 19, 94, conc[0])
    # Cast shadow of pier base extending bottom-right
    c.hline(13, 22, 95, ink[1])
    c.set(20, 94, ink[0])
    c.set(21, 94, ink[0])

    return c.save("jp-ogv2-overpass-deck-red.png")


# =============================================================================
# 2. jp-ogv2-platform-edge.png (16x32, 1x2)
#    Japanese train station concrete platform edge w/ yellow tactile blocks
# =============================================================================
def gen_platform_edge() -> Path:
    c = Canvas(16, 32)
    conc, pave = R["concrete"], R["pavement"]
    yel = R["yellow"]
    white = R["white"]
    steel, kuro, ink = R["steel"], R["kuro"], R["ink"]

    # --- Pale Concrete Station Paving (y=0..11, horizontally seamless x=0..15) ---
    for y in range(0, 12):
        for x in range(16):
            # Staggered 8x6 concrete slab joints (low-contrast, walkable!)
            course = y // 6
            seam_x = (0 if course % 2 == 0 else 4)
            is_h_seam = (y in (0, 6))
            is_v_seam = ((x - seam_x) % 8 == 0)
            if is_h_seam or is_v_seam:
                col = pave[4]
            elif y in (1, 7) and not is_v_seam:
                col = conc[6] if ((x + y) % 3 != 0) else pave[6]
            else:
                grain = (x * 3 + y * 5) % 6
                col = conc[5] if grain < 3 else (pave[5] if grain < 5 else conc[6])
            c.set(x, y, col)

    # Crisp painted white platform safety line just behind tactile strip (y=10..11)
    for x in range(16):
        c.set(x, 10, white[6] if (x % 4 != 3) else white[5])
        c.set(x, 11, pave[4])

    # --- Bright Yellow Tactile Braille Warning Blocks Strip (y=12..16, 4x 4px tiles) ---
    for tile_idx in range(4):
        tx0 = tile_idx * 4
        for dy in range(5):
            y = 12 + dy
            for dx in range(4):
                x = tx0 + dx
                if dy == 0:
                    col = yel[5] if dx < 3 else yel[3]
                elif dy == 4:
                    col = yel[2] if dx < 3 else yel[1]
                elif dx == 3:
                    col = yel[2]
                else:
                    col = yel[4]
                c.set(x, y, col)
        # Crisp 2x2 raised braille blister studs inside each 4x5 yellow block
        for bx, by in [(tx0 + 1, 13), (tx0 + 2, 13), (tx0 + 1, 15), (tx0 + 2, 15)]:
            c.set(bx, by, yel[5])
        c.set(tx0 + 1, 14, yel[3])
        c.set(tx0 + 2, 14, yel[2])

    # --- Precast Granite/Concrete Platform Coping Nose (y=17..20) ---
    for x in range(16):
        is_joint = x in (7, 15)
        c.set(x, 17, pave[3] if is_joint else conc[5])
        c.set(x, 18, pave[4] if is_joint else conc[6])  # bright sunlit coping bevel!
        c.set(x, 19, pave[3] if is_joint else conc[4])  # vertical bullnose upper face
        c.set(x, 20, conc[1] if is_joint else pave[2])  # bullnose lower edge

    # Foul-line red/orange safety stripe painted along coping lip (classic JR detail)
    for x in range(16):
        if x not in (7, 15):
            c.set(x, 17, R["red"][4] if (x % 2 == 0) else R["red"][3])

    # --- Dark Cantilevered Overhang Lip & Under-Platform Refuge Shadow (y=21..28) ---
    c.hline(0, 15, 21, kuro[0])  # deep dark overhang shadow lip
    c.hline(0, 15, 22, ink[0])

    # Recessed track-side concrete wall in deep shadow (y=23..28)
    for y in range(23, 29):
        for x in range(16):
            if x in (0, 8):
                # Structural recessed concrete pilaster rib
                c.set(x, y, pave[2] if y > 23 else pave[1])
                c.set(x + 1, y, conc[0])
            else:
                c.set(x, y, pave[1] if y < 26 else conc[0])

    # Track-side galvanized signal cable conduit pipe & clamp brackets (y=25..26)
    c.hline(0, 15, 25, steel[3])
    c.hline(0, 15, 26, steel[1])
    for cx in (3, 11):
        c.set(cx, 24, steel[2])
        c.set(cx, 25, steel[5])
        c.set(cx, 26, steel[2])
        c.set(cx, 27, kuro[0])

    # --- Grounded Track-Bed Shadow Base (y=29..31) ---
    c.hline(0, 15, 29, kuro[0])
    c.hline(0, 15, 30, ink[0])
    c.hline(0, 15, 31, ink[1])

    return c.save("jp-ogv2-platform-edge.png")


# =============================================================================
# 3. jp-ogv2-pool.png (464x304, 29x19)
#    Iconic Japanese school outdoor 25m 6-lane swimming pool centerpiece
# =============================================================================
def _draw_digit_3x5(c: Canvas, x0: int, y0: int, digit: int, col: tuple[int, int, int, int]) -> None:
    glyphs = {
        1: ["010", "110", "010", "010", "111"],
        2: ["111", "001", "111", "100", "111"],
        3: ["111", "001", "011", "001", "111"],
        4: ["101", "101", "111", "001", "001"],
        5: ["111", "100", "111", "001", "111"],
        6: ["111", "100", "111", "101", "111"],
    }
    rows = glyphs[digit]
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "1":
                c.set(x0 + dx, y0 + dy, col)


def gen_pool() -> Path:
    W, H = 464, 304
    c = Canvas(W, H)
    conc, pave = R["concrete"], R["pavement"]
    steel, kuro = R["steel"], R["kuro"]
    white, cw = R["white"], R["coolwhite"]
    tile, glass, blue, navy, teal = R["tile"], R["glass"], R["blue"], R["navy"], R["teal"]
    red, org, yel = R["red"], R["orange"], R["yellow"]
    midori, fol = R["midori"], R["foliage"]
    cream, stone = R["cream"], R["stone"]

    # --- 0. Outer Grounded Drop Shadow (bottom & right of 29x19 complex) ---
    for y in range(297, 302):
        for x in range(8, 462):
            if y == 301 and (x < 12 or x > 459):
                continue
            c.shadow(x, y, inner=(y <= 299 and x <= 459))
    for y in range(9, 298):
        c.shadow(458, y, inner=True)
        c.shadow(459, y, inner=True)
        c.shadow(460, y, inner=False)
        if y >= 14:
            c.shadow(461, y, inner=False)

    # --- 1. Pale Concrete Pool Deck Surround (x=6..457, y=16..296) ---
    for y in range(16, 297):
        for x in range(6, 458):
            # Subtle 16x16 slab expansion grid + warm sunlit top-left to cool bottom-right tone
            is_gx = (x % 16 == 0)
            is_gy = (y % 16 == 0)
            sun_bias = 1 if (x + y < 280) else (0 if (x + y < 560) else -1)
            if is_gx or is_gy:
                col = pave[5] if sun_bias >= 0 else pave[4]
            elif (x % 16 == 1) or (y % 16 == 1):
                col = conc[6] if sun_bias >= 0 else conc[5]
            else:
                h = (x * 7 + y * 13) % 11
                if sun_bias > 0:
                    col = conc[6] if h < 6 else (conc[5] if h < 9 else pave[6])
                elif sun_bias == 0:
                    col = conc[5] if h < 6 else (pave[5] if h < 9 else conc[6])
                else:
                    col = pave[5] if h < 7 else conc[5]
            c.set(x, y, col)

    # Outer complex concrete curb edge
    c.hline(5, 457, 296, conc[0])
    c.vline(5, 15, 296, conc[1])
    c.vline(457, 15, 296, conc[0])

    # --- 2. Perimeter Safety Chain-Link Fence (North, West, East, and South Wings) ---
    # North perimeter fence (x=5..457, y=4..19)
    # Concrete base curb y=15..18 + deck cast shadow at y=19..20
    c.rect(5, 15, 457, 18, conc[4])
    c.hline(5, 457, 15, conc[6])
    c.hline(5, 457, 18, conc[1])
    c.hline(10, 452, 19, pave[3])
    c.hline(12, 452, 20, pave[4])

    # Clear transparent sky strip above fence (y=0..3 already transparent)
    # North chain-link diamond lattice between y=6..14 (open air weave!)
    for y in range(6, 15):
        for x in range(6, 457):
            # Open chain-link mesh: crisp 1px coated wire diamonds with air/concrete curb hints
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                c.set(x, y, midori[5])
            elif d1:
                c.set(x, y, midori[4] if x < 260 else midori[3])
            elif d2:
                c.set(x, y, midori[2])
            # leave remaining cells transparent in upper sky band y=6..14 for airy fence silhouette!

    # North fence top galvanized pipe (y=4..5) & mid-rail (y=10)
    c.hline(5, 457, 4, steel[2])
    c.hline(5, 457, 5, steel[6])
    c.hline(5, 457, 10, steel[4])
    # North fence steel posts every 28px
    for px in range(5, 458, 28):
        c.set(px, 3, steel[6])
        c.set(px + 1, 3, steel[3])
        for py in range(4, 19):
            c.set(px, py, steel[5] if py < 15 else conc[5])
            c.set(px + 1, py, steel[2] if py < 15 else conc[2])

    # West safety fence (x=5..10, y=15..295) & East safety fence (x=451..457, y=15..295)
    for y in range(16, 295):
        # West curb + pipe rail + mesh
        c.set(5, y, steel[2])
        c.set(6, y, steel[6] if (y % 24 != 0) else white[6])
        c.set(7, y, midori[4] if (y % 3 == 0) else midori[2])
        c.set(8, y, conc[5])
        c.set(9, y, conc[3])
        c.set(10, y, pave[3])  # cast shadow of west fence onto deck!
        c.set(11, y, pave[4])
        if y % 24 in (0, 1):
            c.hline(5, 9, y, steel[5] if (y % 24 == 0) else steel[2])

        # East curb + pipe rail + mesh
        c.set(451, y, pave[4])
        c.set(452, y, conc[5])
        c.set(453, y, conc[3])
        c.set(454, y, midori[4] if (y % 3 == 0) else midori[2])
        c.set(455, y, steel[5])
        c.set(456, y, steel[2])
        c.set(457, y, steel[0])
        if y % 24 in (0, 1):
            c.hline(452, 456, y, steel[5] if (y % 24 == 0) else steel[2])

    # --- 3. North-West Poolside Filter/Equipment Shed (機械室, x=14..65, y=3..30) ---
    # Cast shadow on pool deck
    c.rect(17, 28, 68, 32, pave[3])
    c.rect(65, 9, 68, 31, pave[3])
    # 3/4 Sloped Painted Steel Roof (x=13..66, y=3..14)
    c.rect(13, 3, 66, 14, tile[4])
    c.hline(13, 66, 3, tile[1])
    c.vline(13, 3, 14, tile[2])
    c.vline(66, 3, 14, tile[0])
    for ry in range(4, 13):
        for rx in range(14, 66):
            rib = (rx % 6 == 0)
            if rib:
                c.set(rx, ry, tile[2] if ry > 8 else tile[3])
                if rx + 1 < 66:
                    c.set(rx + 1, ry, tile[6])
            else:
                c.set(rx, ry, tile[5] if (rx + ry < 52) else tile[4])
    c.hline(13, 66, 13, cw[5])  # bright front eave fascia
    c.hline(13, 66, 14, tile[1])

    # Shed Front Wall (x=15..64, y=15..29)
    c.rect(15, 15, 64, 29, cream[4])
    c.hline(15, 64, 15, cream[2])  # eave shadow
    c.vline(15, 15, 29, cream[2])
    c.vline(64, 15, 29, stone[1])
    c.hline(15, 64, 28, stone[3])
    c.hline(15, 64, 29, stone[1])
    # Double steel utility door (x=20..33, y=17..28)
    c.rect(20, 17, 33, 28, steel[1])
    c.rect(21, 18, 26, 27, tile[5])
    c.rect(28, 18, 32, 27, tile[4])
    c.set(25, 23, steel[6])
    c.set(28, 23, steel[6])
    # Louvered ventilation grille (x=37..46, y=18..23)
    c.rect(37, 18, 46, 23, steel[2])
    for ly in (19, 21):
        c.hline(38, 45, ly, steel[5])
    # Iconic Red & White Circular Lifebuoy Ring (浮き輪) mounted on shed wall (x=51..59, y=17..25)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if 5 <= d2 <= 18:
                is_red_band = (abs(dx) <= 1) or (abs(dy) <= 1)
                col = (red[4] if dx + dy <= 0 else red[3]) if is_red_band else (white[6] if dx + dy <= 0 else cw[4])
                c.set(55 + dx, 21 + dy, col)
            elif 18 < d2 <= 22 and (dx > 0 or dy > 0):
                c.set(55 + dx, 21 + dy, cream[2])

    # --- 4. Perimeter Drainage Grate Channel (排水溝, x=44..419, y=36..243) ---
    c.rect(44, 36, 419, 243, pave[2])
    for y in range(37, 243):
        for x in range(45, 419):
            if 48 <= x <= 415 and 40 <= y <= 239:
                continue
            # Slotted stainless/PVC drainage grating bars perpendicular to pool rim
            in_h_run = (y < 40 or y > 239)
            slot = (x % 2 == 0) if in_h_run else (y % 2 == 0)
            c.set(x, y, cw[4] if slot else steel[2])
    # Corner square drainage catch-basins
    for bx, by in [(44, 36), (416, 36), (44, 240), (416, 240)]:
        c.rect(bx, by, bx + 3, by + 3, steel[1])
        c.rect(bx + 1, by + 1, bx + 2, by + 2, steel[4])

    # --- 5. 25m Swimming Pool Basin (x=48..415, y=40..239 -> 368x200 px) ---
    # Crisp White Ceramic Bullnose Coping Rim (2px wide: x=48..415, y=40..239)
    c.rect(48, 40, 415, 239, white[6])
    c.hline(48, 415, 40, cw[3])
    c.vline(48, 40, 239, cw[3])
    c.hline(48, 415, 239, tile[2])
    c.vline(415, 40, 239, tile[2])
    # Subtle coping stone joint ticks every 16px
    for jx in range(56, 415, 16):
        c.set(jx, 41, cw[4])
        c.set(jx, 238, cw[4])
    for jy in range(48, 239, 16):
        c.set(49, jy, cw[4])
        c.set(414, jy, cw[4])
    # Depth / distance marker painted ticks every ~72px (5m intervals: 5m, 10m, 15m, 20m)
    for mx in (122, 195, 268, 341):
        c.rect(mx - 1, 38, mx + 1, 39, red[4])
        c.rect(mx - 1, 240, mx + 1, 241, red[4])

    # --- Northern 3/4 Basin Wall Showing Clear Depth (x=50..413, y=42..55) ---
    for y in range(42, 52):
        for x in range(50, 414):
            west_shade = (x < 60)
            if y in (42, 45):
                col = cw[4] if not west_shade else tile[4]
            elif y < 48:
                is_v = (x % 8 == 0)
                col = (cw[4] if is_v else cw[5]) if not west_shade else tile[4]
            elif y == 48:
                # Recessed overflow scum gutter shadow!
                col = tile[1] if (x % 12 != 0) else kuro[0]
            elif y == 49:
                col = tile[3]
            elif y == 50:
                col = glass[5] if not west_shade else glass[4]
            else:
                # Sparkling waterline meniscus (y=51)
                col = white[6] if ((x // 3) % 4 != 0) else glass[6]
            c.set(x, y, col)

    # Western 3/4 Inner Wall Rim (x=50..54, y=42..237)
    for y in range(42, 238):
        c.set(50, y, tile[3])
        c.set(51, y, tile[4] if y < 51 else glass[3])
        c.set(52, y, tile[5] if y < 51 else white[6] if (y % 5 in (0, 1)) else glass[5])

    # --- Sparkling Clear Sky-Blue / Cerulean Water (x=53..413, y=52..237) ---
    # 6 Lanes x 31px = 186px (y=52..237); Lane centers at y = 66, 98, 129, 160, 191, 222
    lane_centers = [66, 98, 129, 160, 191, 222]
    rope_ys = [82, 113, 144, 175, 206]

    for y in range(52, 238):
        for x in range(53, 414):
            # Subtle 3/4 basin wall shadow along north (y=52..57) and west (x=53..59)
            n_dist = y - 52
            w_dist = x - 53
            e_dist = 413 - x
            s_dist = 237 - y

            if n_dist < 4 or w_dist < 4:
                # Submerged vertical wall / corner shadow through clear cerulean water
                col = glass[3] if ((x + y) % 6 != 0) else blue[3]
                if n_dist == 0 and (x % 5 in (0, 1)):
                    col = glass[6]
            elif n_dist < 9 or w_dist < 8 or e_dist < 4 or s_dist < 3:
                col = blue[4] if ((x // 4 + y) % 3 == 0) else glass[4]
            else:
                # Sunlit crystal-clear sky-blue/cerulean pool water with broad gentle diagonal bands
                diag = (x * 2 + y * 5) // 36
                if diag % 4 in (0, 1):
                    col = glass[5] if ((x + y * 3) % 7 != 0) else blue[5]
                elif diag % 4 == 2:
                    col = blue[4] if ((x // 3 + y) % 4 == 0) else glass[4]
                else:
                    col = glass[5] if ((x // 5 + y) % 3 != 0) else teal[4]
            c.set(x, y, col)

    # Submerged Dark-Blue Ceramic Bottom Lane Lines (コースライン) + End T-Bars
    for lc in lane_centers:
        # Target cross on northern/western/eastern submerged walls
        c.rect(53, lc - 2, 55, lc + 2, blue[2])
        c.rect(411, lc - 2, 413, lc + 2, blue[2])
        # Horizontal floor line x=74..390 with T-crosses at x=74..75 and x=389..390
        for x in range(74, 391):
            # Refracted ripple breaks so line clearly sits UNDER the water surface!
            wobble = ((x // 7 + lc) % 5 == 0)
            for dy in (-1, 0, 1):
                if dy != 0 and ((x + dy) % 4 == 0):
                    continue
                c.set(x, lc + dy, blue[3] if wobble else (blue[2] if dy == 0 else glass[3]))
        for tx in (74, 75, 389, 390):
            for dy in range(-4, 5):
                c.set(tx, lc + dy, blue[2] if abs(dy) <= 3 else glass[3])

    # Gentle Horizontal Pixel Shimmer & Specular Caustic Glints Across Water
    for wy in range(56, 235, 5):
        row_seed = (wy * 37) % 23
        x = 58 + row_seed
        while x < 406:
            # Skip right on top of floating ropes so ropes stay super crisp
            if all(abs(wy - ry) >= 2 for ry in rope_ys):
                span = 3 + ((x + wy) % 4)  # 3..6 px crisp horizontal shimmer wavelet!
                for dx in range(span):
                    if x + dx < 409:
                        is_core = (1 <= dx <= span - 2) and ((x + wy) % 3 == 0)
                        c.set(x + dx, wy, white[6] if is_core else glass[6])
                # Soft cerulean trough just under wavelet
                if wy + 1 < 236:
                    for dx in range(1, span):
                        if x + dx < 409:
                            c.set(x + dx, wy + 1, blue[4] if ((x + wy) % 2 == 0) else glass[4])
            x += 19 + ((x * 3 + wy * 7) % 17)

    # --- 5 Floating Alternating White/Blue/Red Lane Ropes (コースロープ) ---
    for ry in rope_ys:
        # Stainless steel tension hooks at west & east pool walls
        c.rect(50, ry, 53, ry + 1, steel[5])
        c.rect(410, ry, 413, ry + 1, steel[5])

        # Refracted underwater shadow 2px below each floating rope
        for x in range(54, 410):
            if x % 4 != 3:
                c.set(x, ry + 2, glass[3] if (x % 8 < 4) else blue[3])

        # Individual 3px cylindrical floats separated by 1px cable pinch
        bead_idx = 0
        for bx in range(54, 409, 4):
            # 5m backstroke turn warning zones at both ends (x < 114 or x > 350): RED / WHITE
            # Midpoint 12.5m marker (230 <= bx <= 235): RED
            # Central 15m zone: BLUE / WHITE
            in_end_zone = (bx < 114) or (bx >= 350)
            is_mid_marker = (230 <= bx <= 234)
            if is_mid_marker:
                top_col, bot_col = red[4], red[2]
            elif in_end_zone:
                if bead_idx % 2 == 0:
                    top_col, bot_col = red[4], red[3]
                else:
                    top_col, bot_col = white[6], cw[4]
            else:
                if bead_idx % 2 == 0:
                    top_col, bot_col = blue[4], blue[2]
                else:
                    top_col, bot_col = white[6], cw[4]

            for dx in range(3):
                if bx + dx <= 409:
                    c.set(bx + dx, ry, top_col if dx < 2 else bot_col)
                    c.set(bx + dx, ry + 1, bot_col)
            # Thin stainless steel wire glint between beads
            if bx + 3 <= 409:
                c.set(bx + 3, ry, steel[4])
                c.set(bx + 3, ry + 1, glass[3])
            bead_idx += 1

    # --- 6. Numbered Starting Blocks (スタート台 1..6) Along East End Deck ---
    for idx, lc in enumerate(lane_centers):
        lane_num = idx + 1
        bx0, bx1 = 420, 434
        by0, by1 = lc - 7, lc + 7

        # Grounded cast shadow of starting block on east deck
        c.rect(bx0 + 2, by0 + 3, bx1 + 3, by1 + 2, pave[3])

        # Stainless backstroke handgrips overhanging pool edge (x=415..419)
        c.hline(415, 419, lc - 4, steel[6])
        c.hline(415, 419, lc - 3, steel[3])
        c.hline(415, 419, lc + 3, steel[6])
        c.hline(415, 419, lc + 4, steel[3])
        c.vline(415, lc - 4, lc + 4, steel[5])

        # Angled steel/fiberglass pedestal base (lower portion by1-3..by1)
        c.rect(bx0 + 1, by1 - 3, bx1 - 1, by1, steel[2])
        c.hline(bx0 + 2, bx1 - 2, by1 - 2, cw[4])
        c.hline(bx0 + 1, bx1 - 1, by1, steel[0])

        # Slanted 3/4 Top Starting Platform (bx0..bx1, by0..by1-3)
        c.rect(bx0, by0, bx1, by1 - 3, white[6])
        c.hline(bx0, bx1, by0, steel[2])
        c.vline(bx0, by0, by1 - 3, steel[3])
        c.vline(bx1, by0, by1 - 3, steel[1])
        c.hline(bx0, bx1, by1 - 3, cw[3])

        # Non-slip blue traction pad + crisp white lane numeral (1..6)!
        c.rect(bx0 + 2, by0 + 2, bx1 - 2, by1 - 5, blue[3])
        c.hline(bx0 + 2, bx1 - 2, by0 + 2, blue[4])
        _draw_digit_3x5(c, bx0 + 6, by0 + 3, lane_num, white[6])

    # --- 7. Four Brushed-Chrome Entry Ladders (2 on North Wall, 2 on South Coping) ---
    for lx in (84, 372):
        # North ladder: twin arched chrome grab-rails over coping (y=34..43) + rungs down wall (y=43..54)
        for rx in (lx, lx + 7):
            c.vline(rx, 35, 53, steel[6])
            c.vline(rx + 1, 35, 53, steel[3])
            # Deck anchor flange + shadow
            c.rect(rx - 1, 35, rx + 2, 36, steel[4])
            c.set(rx + 2, 37, pave[3])
        c.hline(lx, lx + 7, 34, steel[5])
        # Submerged & wet chrome rungs at y=44, 48, 52
        for rung_y in (44, 48, 52):
            c.hline(lx + 1, lx + 7, rung_y, white[6] if rung_y < 51 else glass[6])
            c.hline(lx + 1, lx + 7, rung_y + 1, steel[2] if rung_y < 51 else blue[3])

        # South ladder: twin arched 3/4 chrome rails rising above south coping (y=234..245)
        for rx in (lx, lx + 7):
            c.vline(rx, 235, 244, steel[6])
            c.vline(rx + 1, 235, 244, steel[2])
            c.set(rx + 2, 244, pave[3])
            c.set(rx + 2, 245, pave[3])
        c.hline(lx + 1, lx + 7, 234, steel[6])
        c.hline(lx + 1, lx + 7, 238, steel[5])

    # --- 8. Poolside School Props on West & North Deck ---
    # 8a) Tall White Lifeguard / PE Teacher Observation Chair (監視台, x=18..36, y=120..150)
    c.rect(22, 138, 39, 151, pave[3])  # cast shadow on deck
    # 4 angled white tubular steel legs
    for ly in range(132, 150):
        c.set(20, ly, steel[3]); c.set(21, ly, white[6])
        c.set(33, ly, steel[4]); c.set(34, ly, steel[1])
    # Horizontal ladder rungs on west side
    for ry in (136, 140, 144, 148):
        c.hline(21, 33, ry, cw[5])
        c.hline(21, 33, ry + 1, steel[2])
    # Elevated blue/white molded seat & armrests (y=122..133)
    c.rect(21, 122, 33, 132, white[6])
    c.hline(21, 33, 122, steel[2])
    c.vline(21, 122, 132, steel[3])
    c.vline(33, 122, 132, steel[1])
    c.rect(23, 124, 31, 130, blue[4])
    c.hline(23, 31, 124, blue[5])
    c.hline(20, 34, 128, white[6])  # armrests

    # 8b) Wheeled Stainless Basket w/ Colorful Foam Kickboards (ビート板カゴ, x=18..36, y=68..89)
    c.rect(20, 84, 38, 90, pave[3])  # cast shadow
    c.rect(19, 71, 35, 87, steel[2])
    # Stacked bright blue, yellow & red kickboards visible inside basket top (y=69..79)
    for kx, kcol in [(21, blue), (25, yel), (29, red), (32, blue)]:
        c.rect(kx, 69, kx + 2, 78, kcol[4])
        c.vline(kx, 69, 78, kcol[5])
        c.vline(kx + 2, 69, 78, kcol[2])
    # Stainless wire cage bars in front
    c.hline(19, 35, 74, steel[6])
    c.hline(19, 35, 80, steel[5])
    c.hline(19, 35, 86, steel[5])
    for vx in range(19, 36, 4):
        c.vline(vx, 72, 87, steel[5])
    # Caster wheels
    c.rect(20, 88, 21, 89, kuro[1])
    c.rect(33, 88, 34, 89, kuro[1])

    # 8c) Poolside Water-Temperature Chalkboard Sign (水温・気温表, x=76..98, y=18..32)
    c.rect(79, 29, 100, 33, pave[3])
    c.rect(76, 18, 97, 29, R["wood"][2])
    c.hline(76, 97, 18, R["cedar"][5])
    c.rect(78, 20, 95, 27, R["midori"][1])  # dark green chalkboard
    c.hline(80, 86, 22, white[6])
    c.hline(88, 93, 22, yel[5])
    c.hline(80, 85, 25, white[5])
    c.hline(88, 93, 25, glass[6])
    c.vline(78, 29, 32, steel[4])
    c.vline(95, 29, 32, steel[3])

    # --- 9. South Disinfection Footbath, Shower Arch & School Changing-Room Pavilion ---
    # 9a) Sunken Tiled Disinfection Footbath (腰洗い槽, x=212..251, y=248..263) + Chrome Showers
    c.rect(212, 248, 251, 263, cw[5])
    c.hline(212, 251, 248, tile[2])
    c.hline(212, 251, 263, tile[2])
    c.vline(212, 248, 263, tile[2])
    c.vline(251, 248, 263, tile[1])
    # Recessed tiled steps & sparkling aqua disinfectant water
    c.rect(214, 250, 249, 261, glass[5])
    c.hline(214, 249, 250, tile[4])
    c.hline(214, 249, 251, tile[3])
    for fx in range(216, 248, 6):
        c.hline(fx, fx + 3, 255, white[6])
        c.hline(fx + 1, fx + 4, 259, glass[6])
    # Twin arched stainless disinfection shower pipes (シャワー, at x=218 and x=244)
    for sx in (217, 241):
        c.vline(sx, 245, 256, steel[6])
        c.vline(sx + 1, 245, 256, steel[2])
        c.hline(sx, sx + 5, 245, steel[6])
        c.hline(sx, sx + 5, 246, steel[3])
        c.rect(sx + 4, 246, sx + 6, 248, steel[5])  # shower head nozzle
        # Fine water mist droplets!
        c.set(sx + 4, 250, white[6])
        c.set(sx + 6, 251, glass[6])
        c.set(sx + 5, 253, white[6])

    # 9b) School Changing-Room Gatehouse Pavilion (更衣室棟, x=168..295, y=264..296)
    # Cast shadow onto deck & east fence side
    c.rect(296, 268, 300, 296, pave[3])
    # 3/4 Flat Concrete Roof Slab w/ Raised Parapet (x=168..295, y=264..277)
    c.rect(168, 264, 295, 277, conc[5])
    c.hline(168, 295, 264, conc[1])
    c.hline(169, 294, 265, conc[6])  # north parapet sunlit top
    c.hline(170, 293, 266, pave[3])  # inner parapet shadow on roof slab
    c.vline(168, 264, 277, conc[2])
    c.vline(169, 265, 276, conc[6])
    c.vline(294, 265, 276, conc[4])
    c.vline(295, 264, 277, conc[0])
    c.hline(168, 295, 276, white[6])  # bright sunlit front cornice lip!
    c.hline(168, 295, 277, conc[2])
    # Two rooftop galvanized exhaust vents (x=188..195 and x=268..275, y=267..272)
    for vx in (188, 268):
        c.rect(vx + 1, 269, vx + 8, 273, pave[3])
        c.rect(vx, 267, vx + 6, 271, steel[4])
        c.hline(vx, vx + 6, 267, steel[6])
        c.hline(vx, vx + 6, 271, steel[1])

    # Front Stucco Facade (x=170..293, y=278..296)
    c.rect(170, 278, 293, 296, cream[4])
    c.hline(170, 293, 278, cream[2])  # eave shadow under cornice
    c.hline(170, 293, 279, cream[3])
    c.vline(170, 278, 296, cream[1])
    c.vline(293, 278, 296, stone[0])
    c.hline(170, 293, 294, stone[3])
    c.hline(170, 293, 295, stone[2])
    c.hline(170, 293, 296, stone[0])

    # Central Round School Wall Clock (時計, center x=231, y=284)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                c.set(231 + dx, 284 + dy, white[6])
            elif d2 <= 18:
                c.set(231 + dx, 284 + dy, steel[2] if dx + dy > 0 else steel[5])
    c.vline(231, 281, 284, kuro[1])  # clock minute hand
    c.hline(231, 233, 284, kuro[1])  # clock hour hand

    # Boys Changing Entrance (Left: x=192..211, y=281..295) w/ Blue Noren Curtain
    c.rect(192, 281, 211, 295, R["darkwood"][0])
    c.hline(191, 212, 280, steel[5])
    for nx in (193, 199, 205):
        c.rect(nx, 281, nx + 4, 288, blue[3])
        c.vline(nx, 281, 288, blue[4])
        c.hline(nx, nx + 4, 288, blue[5])
        c.set(nx + 2, 284, white[6])

    # Girls Changing Entrance (Right: x=252..271, y=281..295) w/ Crimson Noren Curtain
    c.rect(252, 281, 271, 295, R["darkwood"][0])
    c.hline(251, 272, 280, steel[5])
    for nx in (253, 259, 265):
        c.rect(nx, 281, nx + 4, 288, red[3])
        c.vline(nx, 281, 288, red[4])
        c.hline(nx, nx + 4, 288, red[5])
        c.set(nx + 2, 284, white[6])

    # High Louvered Locker-Room Windows flanking entrances (x=175..187 and x=276..288, y=281..287)
    for wx in (175, 276):
        c.rect(wx, 281, wx + 12, 287, steel[2])
        c.rect(wx + 1, 282, wx + 5, 286, glass[3])
        c.rect(wx + 7, 282, wx + 11, 286, glass[2])
        c.set(wx + 2, 283, glass[6])
        c.set(wx + 8, 283, glass[5])

    # 9c) South Perimeter Safety Fence Wings (x=5..167 and x=296..457, y=282..296)
    for fx0, fx1 in [(5, 167), (296, 457)]:
        # Concrete fence curb (y=292..296)
        c.rect(fx0, 292, fx1, 295, conc[4])
        c.hline(fx0, fx1, 292, conc[6])
        c.hline(fx0, fx1, 295, conc[2])
        c.hline(fx0, fx1, 296, conc[0])
        # Chain-link diamond mesh over deck (y=284..291)
        for y in range(284, 292):
            for x in range(fx0 + 1, fx1):
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    c.set(x, y, midori[5])
                elif d1:
                    c.set(x, y, midori[4])
                elif d2:
                    c.set(x, y, midori[2])
        # Top galvanized fence pipe (y=282..283) & mid-rail (y=288)
        c.hline(fx0, fx1, 282, steel[2])
        c.hline(fx0, fx1, 283, steel[6])
        c.hline(fx0, fx1, 288, steel[4])
        # Fence posts every 28px
        for px in range(fx0, fx1 + 1, 28):
            c.set(px, 281, steel[6])
            if px + 1 <= fx1:
                c.set(px + 1, 281, steel[3])
            for py in range(282, 296):
                c.set(px, py, steel[5] if py < 292 else conc[5])
                if px + 1 <= fx1:
                    c.set(px + 1, py, steel[2] if py < 292 else conc[2])

    return c.save("jp-ogv2-pool.png")


# =============================================================================
# 4. jp-ogv2-postbox-red.png (16x32, 1x2)
#    Classic Japanese red Japan-Post street mailbox (〒) w/ dual slots & pedestal
# =============================================================================
def gen_postbox_red() -> Path:
    c = Canvas(16, 32)
    red, maple, aka = R["red"], R["maple"], R["aka"]
    steel, kuro = R["steel"], R["kuro"]
    conc = R["concrete"]
    white, cw, blue, ink = R["white"], R["coolwhite"], R["blue"], R["ink"]

    # --- Grounded Contact Shadow & Concrete Footing Pad (y=27..30) ---
    for y in range(28, 31):
        for x in range(4, 15):
            if y == 30 and (x < 6 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))

    # Square concrete foundation plinth (x=3..12, y=27..29)
    c.hline(4, 11, 27, conc[5])
    c.set(4, 27, conc[6])
    c.set(11, 27, conc[3])
    c.hline(3, 12, 28, conc[3])
    c.set(3, 28, conc[4])
    c.set(12, 28, conc[1])
    c.hline(3, 12, 29, conc[0])

    # --- Cylindrical Brushed-Silver Steel Pedestal (x=6..9, y=21..27) ---
    for y in range(21, 28):
        under_box = (y <= 22)
        c.set(6, y, kuro[1] if under_box else steel[2])  # left steel edge
        c.set(7, y, steel[3] if under_box else steel[6])  # bright silver highlight!
        c.set(8, y, steel[2] if under_box else steel[4])  # cylindrical midtone
        c.set(9, y, kuro[0] if under_box else steel[1])   # shaded right edge

    # --- Classic Red Japan-Post 12-go Mailbox Body (x=2..13, y=3..21) ---
    # 3/4 Sloped Rain-Visor Hood Top (y=3..7)
    c.hline(4, 11, 3, maple[1])  # tinted dark-crimson top outline
    c.hline(3, 12, 4, red[4])
    c.set(3, 4, maple[1]); c.set(12, 4, maple[0])
    c.hline(4, 8, 4, aka[6])     # bright top-left sunlit cap gleam
    for y in (5, 6):
        c.set(2, y, maple[1])
        c.hline(3, 9, y, red[4] if y == 5 else red[3])
        c.set(3, y, red[5])
        c.set(4, y, aka[5] if y == 5 else red[4])
        c.set(10, y, red[2])
        c.set(11, y, maple[3])
        c.set(12, y, maple[2])
        c.set(13, y, maple[0])
    # Protruding front rain visor lip at y=7
    c.set(2, 7, red[2])
    c.hline(3, 10, 7, red[5])
    c.set(3, 7, aka[6])
    c.set(11, 7, red[3])
    c.set(12, 7, maple[2])
    c.set(13, 7, maple[0])

    # Main Front Face (x=3..10) & Receding 3/4 Right Side Plane (x=11..12), y=8..20
    for y in range(8, 21):
        c.set(2, y, maple[1] if y < 16 else maple[0])  # left dark crimson outline
        c.set(3, y, red[4] if y < 18 else red[3])      # sunlit left corner bevel
        for x in range(4, 10):
            c.set(x, y, red[3] if (x + y < 21) else red[2])
        c.set(10, y, red[2] if y < 15 else maple[3])   # front-right corner ridge
        c.set(11, y, maple[2])                         # 3/4 receding right side face
        c.set(12, y, maple[1])                         # deeper side shadow
        c.set(13, y, maple[0])                         # right dark crimson outline

    # Under-visor shadow line (y=8)
    c.hline(3, 10, 8, maple[1])

    # Dual Mail Slots (y=9..10): Left standard slot (x=4..6), Right blue-accented express slot (x=8..10)
    c.hline(4, 6, 9, cw[5])       # stainless/white slot trim
    c.hline(4, 6, 10, ink[0])     # deep recessed mail slot opening
    c.hline(8, 10, 9, blue[4])    # blue express/large-mail slot header!
    c.set(8, 9, blue[5])
    c.hline(8, 10, 10, ink[0])    # right mail slot opening

    # Subtle horizontal body seam below slot hood (y=11)
    c.hline(3, 10, 11, maple[2])
    c.hline(3, 9, 12, red[4])

    # Crisp White 〒 Japan-Post Emblem (centered on front face: x=5..9, y=13..17)
    # Subtle drop-shadow pixels first for razor-sharp contrast
    c.hline(5, 9, 14, maple[1])
    c.set(8, 16, maple[1])
    c.set(8, 17, maple[1])
    # White 〒 bars & vertical stem
    c.hline(5, 9, 13, white[6])
    c.set(9, 13, cw[5])
    c.hline(5, 9, 15, white[6])
    c.set(9, 15, cw[5])
    c.set(7, 16, white[6])
    c.set(7, 17, white[6])

    # White Collection Schedule Placard (取集時刻表) on lower-left front & side (x=4..5, y=17..19)
    c.rect(4, 17, 5, 19, white[5])
    c.set(4, 17, blue[3])
    c.set(5, 17, blue[4])
    c.set(4, 18, white[6])
    c.set(5, 19, cw[3])
    # Keyhole latch on right side door (x=9, y=18)
    c.set(9, 18, steel[5])

    # Moulded bottom base rim of red box (y=20..21)
    c.hline(3, 12, 20, maple[2])
    c.hline(3, 9, 20, red[3])
    c.hline(3, 12, 21, maple[0])

    return c.save("jp-ogv2-postbox-red.png")


# =============================================================================
# 5. jp-ogv2-pots.png (32x16, 2x1)
#    Japanese shitamachi alley terracotta & glazed ceramic flower pots cluster
# =============================================================================
def gen_pots() -> Path:
    c = Canvas(32, 16)
    brk, roof, soil = R["brick"], R["rooftile"], R["soil"]
    navy, blue, tile = R["navy"], R["blue"], R["tile"]
    cream, midori = R["cream"], R["midori"]
    fol, grn, teal = R["foliage"], R["green"], R["teal"]
    red, pnk, org, yel, white = R["red"], R["pink"], R["orange"], R["yellow"], R["white"]
    wood, cedar = R["wood"], R["cedar"]

    # --- Grounded Contact Shadow Across Cluster (y=12..15, x=2..31) ---
    for x in range(3, 30):
        c.shadow(x, 14, inner=(x <= 28))
    for x in range(4, 31):
        if x in (11, 21):
            continue
        c.shadow(x, 15, inner=False)
    c.shadow(30, 13, inner=False)

    # Low wooden alley sunoko/stand slat under right planter (x=21..29, y=13..14)
    c.hline(21, 29, 13, cedar[5])
    c.set(29, 13, wood[3])
    c.set(22, 14, wood[1]); c.set(23, 14, wood[3])
    c.set(27, 14, wood[1]); c.set(28, 14, wood[2])

    # =========================================================================
    # Pot 1 (Left: x=2..10, y=7..14) - Warm Terracotta Round Pot w/ Red Geraniums
    # =========================================================================
    # Terracotta pot body (y=8..14, tapered from x=2..10 at rim down to x=3..9 at foot)
    c.hline(3, 9, 14, brk[0])  # tinted dark terracotta base outline
    for y, x0, x1 in [(9, 2, 10), (10, 2, 10), (11, 3, 9), (12, 3, 9), (13, 3, 9)]:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = brk[2] if y < 12 else brk[1]
            elif x == x1:
                col = brk[0]
            elif x <= x0 + 2:
                col = brk[6] if (y == 9 and x == x0 + 1) else brk[5]
            elif x <= x0 + 4:
                col = brk[4] if y < 12 else brk[3]
            else:
                col = brk[2] if x < x1 - 1 else brk[1]
            c.set(x, y, col)
    # Rolled 3/4 terracotta rim & dark potting soil (y=7..8, x=2..10)
    c.hline(3, 9, 7, brk[4])
    c.hline(3, 9, 8, brk[6])
    c.set(2, 8, brk[3]); c.set(9, 8, brk[3]); c.set(10, 8, brk[1])
    c.hline(4, 8, 7, soil[1])
    c.set(6, 7, soil[0]); c.set(7, 7, soil[0])

    # Lush Geranium Leaf Mound & Scarlet Blossoms (x=1..10, y=1..7)
    geranium_leaves = [
        (3, 5, fol[5]), (4, 5, fol[6]), (5, 5, grn[4]), (6, 5, fol[4]), (7, 5, fol[3]), (8, 5, fol[2]),
        (2, 6, fol[3]), (3, 6, fol[5]), (4, 6, grn[4]), (5, 6, fol[3]), (6, 6, fol[4]), (7, 6, fol[2]), (8, 6, fol[1]), (9, 6, fol[0]),
        (2, 7, fol[1]), (3, 7, fol[4]), (5, 7, fol[2]), (8, 7, fol[1]),
        (4, 4, fol[5]), (5, 4, fol[4]), (6, 4, fol[3]), (7, 4, fol[2]),
        (3, 4, fol[2]), (8, 4, fol[1]),
    ]
    for gx, gy, gcol in geranium_leaves:
        c.set(gx, gy, gcol)
    # Bright scarlet & coral geranium flower clusters on stems!
    blossoms_left = [
        (4, 2, red[5]), (5, 2, red[4]), (4, 3, red[4]), (5, 3, red[2]),
        (7, 2, pnk[4]), (8, 2, red[4]), (7, 3, red[3]), (8, 3, red[1]),
        (3, 3, red[3]), (6, 1, red[5]), (6, 2, red[3]),
    ]
    for bx, by, bcol in blossoms_left:
        c.set(bx, by, bcol)

    # =========================================================================
    # Pot 2 (Center-Front: x=11..20, y=7..15) - Cobalt Glazed Ceramic Hibachi/Pot
    # =========================================================================
    c.hline(13, 18, 15, navy[0])
    for y, x0, x1 in [(9, 11, 20), (10, 11, 20), (11, 11, 20), (12, 12, 19), (13, 12, 19), (14, 13, 18)]:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = navy[2] if y < 12 else navy[1]
            elif x == x1:
                col = navy[0]
            elif x == x0 + 1:
                col = blue[5] if y <= 10 else blue[4]  # glossy ceramic glaze highlight!
            elif x <= x0 + 4:
                col = blue[4] if y == 9 else (blue[3] if y < 13 else navy[3])
            elif x <= x0 + 6:
                col = navy[3] if y < 12 else navy[2]
            else:
                col = navy[1]
            c.set(x, y, col)
    # Glazed namako ceramic rim & dark soil (y=7..8, x=11..20)
    c.hline(12, 19, 7, tile[5])
    c.hline(12, 19, 8, tile[6])
    c.set(11, 8, blue[4]); c.set(18, 8, blue[4]); c.set(19, 8, navy[3]); c.set(20, 8, navy[1])
    c.hline(13, 18, 7, soil[0])
    c.set(14, 7, soil[1])

    # Tall Layered Green Shiso / Hosta Foliage & Pale Herb Buds (x=10..20, y=0..7)
    center_foliage = [
        # Deep shadow core
        (12, 6, fol[1]), (15, 6, fol[1]), (18, 6, fol[0]), (19, 5, fol[0]),
        # Mid & bright sunlit leaf clusters
        (11, 5, fol[4]), (12, 5, fol[6]), (13, 5, grn[4]), (14, 5, fol[3]), (15, 5, fol[5]), (16, 5, grn[3]), (17, 5, fol[2]), (18, 5, fol[1]),
        (11, 6, fol[2]), (13, 6, fol[5]), (14, 6, fol[4]), (16, 6, fol[3]), (17, 6, fol[2]),
        (14, 7, fol[3]), (16, 7, fol[2]),
        (12, 3, fol[5]), (13, 3, fol[6]), (14, 3, grn[5]), (15, 3, fol[4]), (16, 3, teal[4]), (17, 3, fol[3]), (18, 3, fol[1]),
        (11, 4, fol[3]), (12, 4, grn[4]), (13, 4, fol[4]), (14, 4, fol[2]), (15, 4, fol[5]), (16, 4, fol[3]), (17, 4, fol[2]), (18, 4, fol[1]),
        (13, 1, fol[6]), (14, 1, fol[5]), (16, 1, fol[4]),
        (12, 2, fol[4]), (13, 2, grn[5]), (14, 2, fol[3]), (15, 2, fol[5]), (16, 2, fol[3]), (17, 2, fol[2]),
    ]
    for fx, fy, fcol in center_foliage:
        c.set(fx, fy, fcol)
    # Tiny crisp white/cream herb flower spikes!
    c.set(14, 0, white[6]); c.set(14, 1, yel[5])
    c.set(16, 1, white[6]); c.set(12, 2, yel[5])

    # =========================================================================
    # Pot 3 (Right: x=21..29, y=7..12, on wooden stand y=13) - Celadon/Cream Planter w/ Marigolds
    # =========================================================================
    c.hline(22, 28, 12, midori[1])
    for y in (8, 9, 10, 11):
        c.set(21, y, midori[2] if y < 10 else midori[1])
        c.set(22, y, midori[6] if y == 8 else midori[5])
        for x in range(23, 27):
            c.set(x, y, cream[5] if (y == 8) else (midori[5] if x < 25 else midori[4]))
        c.set(27, y, midori[3])
        c.set(28, y, midori[2])
        c.set(29, y, midori[0])
    # Planter rim & soil (y=7..8)
    c.hline(21, 29, 7, cream[5])
    c.set(21, 7, cream[6]); c.set(29, 7, midori[2])
    c.hline(23, 27, 7, soil[1])

    # Compact Herb Foliage + Golden-Orange Marigolds (x=21..29, y=2..7)
    right_foliage = [
        (22, 5, fol[5]), (23, 5, fol[6]), (24, 5, fol[4]), (25, 5, grn[4]), (26, 5, fol[3]), (27, 5, fol[2]), (28, 5, fol[1]),
        (21, 6, fol[3]), (22, 6, fol[4]), (23, 6, fol[3]), (25, 6, fol[4]), (26, 6, fol[2]), (28, 6, fol[1]), (29, 6, fol[0]),
        (23, 4, fol[5]), (24, 4, fol[3]), (26, 4, fol[4]), (27, 4, fol[2]),
    ]
    for rx, ry, rcol in right_foliage:
        c.set(rx, ry, rcol)
    # Golden-orange marigold blooms!
    marigolds = [
        (23, 2, yel[5]), (24, 2, org[4]), (23, 3, org[4]), (24, 3, org[2]),
        (26, 3, yel[5]), (27, 3, org[4]), (26, 4, org[3]),
        (22, 4, yel[4]),
    ]
    for mx, my, mcol in marigolds:
        c.set(mx, my, mcol)

    return c.save("jp-ogv2-pots.png")


# =============================================================================
# 6. jp-ogv2-prop-a-frame.png (16x16, 1x1)
#    Compact Japanese cafe/shop wooden A-frame sidewalk chalkboard menu stand
# =============================================================================
def gen_prop_a_frame() -> Path:
    c = Canvas(16, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    kuro, asp = R["kuro"], R["asphalt"]
    white, cream, org, yel, fol = R["white"], R["cream"], R["orange"], R["yellow"], R["foliage"]

    # --- Grounded Contact Shadow (y=12..15, x=3..14) ---
    c.shadow(3, 14, inner=True)
    c.shadow(4, 14, inner=True)
    for x in range(5, 13):
        c.shadow(x, 14, inner=(x <= 10))
    c.shadow(10, 15, inner=False)
    c.shadow(11, 15, inner=False)
    c.shadow(12, 13, inner=True)
    c.shadow(13, 13, inner=True)
    c.shadow(14, 13, inner=False)
    c.shadow(13, 14, inner=False)

    # --- Receding 3/4 Back Wooden A-Leg & Brass Spreader Bar (x=10..13, y=2..13) ---
    # Angled rear A-frame support leg stepping down-right from top hinge (x=10, y=2) -> (x=13, y=12)
    rear_leg = [
        (10, 2, wood[2]), (11, 3, wood[3]), (11, 4, wood[2]),
        (11, 5, wood[3]), (12, 5, wood[0]),
        (11, 6, dw[1]),   (12, 6, wood[3]), (13, 6, wood[0]),
        (11, 7, dw[0]),   (12, 7, wood[2]), (13, 7, wood[0]),
        (12, 8, wood[3]), (13, 8, wood[0]),
        (12, 9, wood[2]), (13, 9, wood[0]),
        (12, 10, wood[2]), (13, 10, wood[1]), (14, 10, wood[0]),
        (12, 11, dw[1]),  (13, 11, wood[2]), (14, 11, wood[0]),
        (12, 12, wood[1]), (13, 12, wood[2]), (14, 12, wood[0]),
    ]
    for lx, ly, lcol in rear_leg:
        c.set(lx, ly, lcol)
    # Brass folding spreader bar / hinge catch between front & rear legs (y=9, x=11..12)
    c.set(11, 9, yel[4])
    c.set(12, 9, yel[2])

    # --- Slanted Front Wooden Chalkboard Frame (x=2..10, y=1..14) ---
    # Top wooden crest rail w/ brass corner hinge (y=1..2, x=3..10)
    c.hline(3, 9, 1, wood[1])  # tinted dark wood top outline
    c.hline(3, 9, 2, cedar[6]) # bright sunlit honey-cedar crest!
    c.set(2, 2, wood[2])
    c.set(9, 2, cedar[5])
    c.set(10, 2, yel[4])       # brass top hinge!

    # Left & Right wooden stiles (x=2..3 and x=10, y=3..11) + bottom rail (y=11, x=2..10)
    for y in range(3, 12):
        c.set(2, y, wood[1] if y > 7 else wood[2])          # left outer dark wood edge
        c.set(3, y, cedar[5] if y < 8 else cedar[4])        # sunlit left frame stile
        c.set(10, y, wood[4] if y < 7 else wood[3])         # right frame stile
        if y < 11:
            c.set(11, y, wood[0] if y not in (3, 4, 5, 9) else c.get(11, y))
    c.hline(3, 10, 11, cedar[4])
    c.set(3, 11, cedar[5])
    c.set(10, 11, wood[3])
    c.hline(4, 9, 12, wood[0])  # crisp bottom edge under frame rail (open gap below!)

    # Front left & front right wooden feet (y=12..14)
    c.set(2, 12, wood[1]); c.set(3, 12, cedar[4]); c.set(4, 12, wood[0])
    c.set(2, 13, wood[1]); c.set(3, 13, wood[4]);  c.set(4, 13, wood[0])
    c.set(2, 14, wood[0]); c.set(3, 14, wood[0])

    c.set(9, 12, wood[1]); c.set(10, 12, wood[3]); c.set(11, 12, wood[0])
    c.set(9, 13, wood[1]); c.set(10, 13, wood[3]); c.set(11, 13, wood[0])
    c.set(9, 14, wood[0]); c.set(10, 14, wood[0])

    # --- Matte Dark Slate Chalkboard Panel (x=4..9, y=3..10 -> 6x8 px) ---
    for y in range(3, 11):
        for x in range(4, 10):
            if y == 3:
                col = kuro[0]  # recessed inner top shadow under wood frame
            elif x + y <= 9:
                col = asp[2]
            else:
                col = kuro[1]
            c.set(x, y, col)

    # Crisp Cafe Chalk Illustration & Menu Lines (clean 1px spacing, zero blob!)
    # Warm coral-orange header / coffee cup emblem at top (y=4..5)
    c.set(6, 4, cream[6])           # tiny steam wisp!
    c.hline(5, 7, 5, org[4])        # warm coffee cup / header accent
    c.set(5, 5, yel[5])
    c.set(8, 5, fol[5])             # tiny mint leaf accent dot
    # Crisp chalk menu lines at y=7 and y=9 (with 1px dark slate gap between!)
    c.hline(5, 8, 7, white[6])
    c.set(8, 7, cream[4])
    c.hline(5, 7, 9, white[5])
    c.set(8, 9, yel[5])             # daily special price dot!

    return c.save("jp-ogv2-prop-a-frame.png")


def main() -> None:
    outputs = [
        gen_overpass_deck_red(),
        gen_platform_edge(),
        gen_pool(),
        gen_postbox_red(),
        gen_pots(),
        gen_prop_a_frame(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
