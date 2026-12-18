#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b04_prop-arch.

Generates 6 Gold-standard 3/4 top-down RPG Japanese shopping-street arches & props:
  1. jp-ogv2-prop-arch-shotengai.png  (128x80, 8x5)  - Retro cream & crimson shotengai arch
  2. jp-ogv2-prop-arch-shotengai2.png (128x80, 8x5)  - Vintage teal/green & gold Art-Deco arch
  3. jp-ogv2-prop-arch-centergai.png  (160x80, 10x5) - Wide Shibuya Center-Gai neon steel arch
  4. jp-ogv2-prop-barricade3.png      (48x16, 3x1)   - 3-tile construction hazard barricade
  5. jp-ogv2-prop-bench.png           (32x16, 2x1)   - Slatted wooden street bench w/ iron arms
  6. jp-ogv2-prop-bike-rack.png       (32x16, 2x1)   - Sidewalk steel rack w/ 2 mamachari bikes

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
material-tinted dark outlines (zero #000000 pixels), and clear walkable centers under arches.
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

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR: RGBA = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def draw_glyph(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        fg: RGBA,
        shadow_col: RGBA | None = None,
        hi_col: RGBA | None = None,
    ) -> None:
        """Render crisp bitmap glyph with optional 1px drop-shadow & top-left highlight."""
        if shadow_col is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.set(ox + dx + 1, oy + dy + 1, shadow_col)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    if hi_col is not None and (
                        (dy == 0 or rows[dy - 1][dx] != "#")
                        and (dx == 0 or row[dx - 1] != "#")
                    ):
                        self.set(ox + dx, oy + dy, hi_col)
                    else:
                        self.set(ox + dx, oy + dy, fg)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Crisp 13px-tall Japanese Signage Glyphs
# =============================================================================
GLYPH_SHO = [
    ".....###.....",
    ".###########.",
    "...##...##...",
    ".###########.",
    ".##..#.#..##.",
    ".##.##.##.##.",
    ".##.......##.",
    ".##.#####.##.",
    ".##.##.##.##.",
    ".##.##.##.##.",
    ".##.#####.##.",
    ".##......###.",
    ".##.......##.",
]

GLYPH_TEN = [
    ".....###.....",
    ".###########.",
    ".##...##.....",
    ".##...#####..",
    ".##...##.....",
    ".##...##.....",
    ".##.########.",
    ".##.##....##.",
    ".##.##....##.",
    ".##.##....##.",
    "##..########.",
    "##..##....##.",
    "#............",
]

GLYPH_GAI = [
    "..#...#......",
    ".##..###..###",
    "#.....#......",
    "..#.#####....",
    ".##.......###",
    "#.#...#....#.",
    "..#..###...#.",
    "..#...#....#.",
    "..#...#....#.",
    "..#.#####..#.",
    "..#........#.",
    "..#.......##.",
    "..........#..",
]

GLYPH_MINAMI = [
    ".....###.....",
    ".###########.",
    ".....###.....",
    ".###########.",
    ".##.#...#.##.",
    ".##..#.#..##.",
    ".##.#####.##.",
    ".##...#...##.",
    ".##.#####.##.",
    ".##...#...##.",
    ".##...#...##.",
    ".##...#..###.",
    ".##.......##.",
]

GLYPH_GUCHI = [
    ".............",
    ".###########.",
    ".###########.",
    ".##.......##.",
    ".##.......##.",
    ".##.......##.",
    ".##.......##.",
    ".##.......##.",
    ".##.......##.",
    ".###########.",
    ".###########.",
    ".##.......##.",
    ".............",
]

GLYPH_SE = [
    "...##......",
    "...##......",
    "...##....#.",
    ".##########",
    ".##########",
    "...##...##.",
    "...##..##..",
    "...##......",
    "...##......",
    "...##......",
    "...#######.",
    "....######.",
    "...........",
]

GLYPH_N = [
    "...........",
    ".###.......",
    "..###......",
    "...##....#.",
    "........##.",
    ".......###.",
    "......###..",
    ".....###...",
    "...####....",
    ".#####.....",
    ".###.......",
    "...........",
    "...........",
]

GLYPH_TA = [
    "...........",
    "...###.....",
    "..#######..",
    ".###...###.",
    "###....##..",
    ".#..##.##..",
    ".....####..",
    ".....###...",
    "....###....",
    "...###.....",
    ".####......",
    ".##........",
    "...........",
]

GLYPH_CHOON = [
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    ".########.",
    ".########.",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
]


# =============================================================================
# 1. jp-ogv2-prop-arch-shotengai.png (128x80, 8x5)
#    Retro Warm Cream & Crimson Illuminated Shotengai Entrance Arch
# =============================================================================
def gen_arch_shotengai() -> Path:
    c = Canvas(128, 80)
    red, maple, aka = R["red"], R["maple"], R["aka"]
    cream, kinari, yel, org = R["cream"], R["kinari"], R["yellow"], R["orange"]
    steel, kuro, ibushi = R["steel"], R["kuro"], R["ibushi"]
    brick, stone, conc, pave = R["brick"], R["stone"], R["concrete"], R["pavement"]
    pnk, fol, white = R["pink"], R["foliage"], R["white"]

    # --- Ground Contact Shadows around Left (x=1..15) & Right (x=112..126) Pillar Bases ---
    for px0, px1 in [(1, 15), (112, 126)]:
        for y in range(74, 79):
            for x in range(px0 + 1, min(127, px1 + 4)):
                if y == 78 and (x < px0 + 3 or x > px1 + 2):
                    continue
                c.shadow(x, y, inner=(y <= 77 and x <= px1 + 2))

    # --- Two Fluted Dark-Steel & Brick Pillars (Left x=2..15, Right x=112..125) ---
    for side_idx, px0 in enumerate((2, 112)):
        px1 = px0 + 13  # 14px wide pillar inside blocked outer tile column
        is_left = (side_idx == 0)

        # 1) Fluted dark-steel upper column shaft (y=33..57)
        for y in range(33, 58):
            for x in range(px0, px1 + 1):
                dx = x - px0
                if dx == 0:
                    col = kuro[2] if is_left else kuro[1]
                elif dx == 13:
                    col = kuro[0]
                elif y in (36, 47, 56):
                    # Horizontal riveted steel collar bands
                    col = steel[4] if dx < 6 else (steel[2] if dx < 11 else kuro[1])
                elif y in (37, 48, 57):
                    col = kuro[1] if dx < 8 else kuro[0]
                else:
                    # Vertical architectural flutes (top-left lit)
                    flute_map = [
                        kuro[2], steel[4], steel[5], kuro[2],
                        steel[3], steel[4], kuro[1], steel[2],
                        steel[3], kuro[1], steel[1], kuro[1],
                        kuro[0], kuro[0],
                    ]
                    col = flute_map[dx]
                    if not is_left and col in (steel[5], steel[4]):
                        col = steel[4] if col == steel[5] else steel[3]
                c.set(x, y, col)
            # Brass/steel rivets on collar bands
            if y in (36, 47, 56):
                for rx in (px0 + 2, px0 + 6, px0 + 10):
                    c.set(rx, y, yel[4] if rx < px0 + 8 else yel[2])

        # Vertical retro cream/crimson street-address sub-plate on each shaft (y=39..45)
        sx0, sx1 = px0 + 4, px0 + 9
        c.rect(sx0, 39, sx1, 45, maple[1])
        c.rect(sx0 + 1, 40, sx1 - 1, 44, cream[5])
        c.vline(sx0 + 2, 41, 43, red[2])
        c.set(sx0 + 3, 41, red[3])
        c.set(sx0 + 3, 43, red[2])

        # 2) Stepped stone cap & warm weathered brick plinth (y=58..76, width 15px)
        bx0 = px0 - 1 if is_left else px0
        bx1 = px1 if is_left else px1 + 1
        # 3/4 stone cap ledge (y=58..60)
        c.hline(bx0, bx1, 58, stone[2])
        c.hline(bx0, bx1, 59, stone[6] if is_left else stone[5])
        c.set(bx0, 59, stone[5])
        c.set(bx1, 59, stone[3])
        c.hline(bx0, bx1, 60, stone[3])
        c.set(bx1, 60, stone[1])

        # Warm red-brown brick masonry courses (y=61..72)
        for y in range(61, 73):
            course = (y - 61) // 3
            is_mortar_h = ((y - 61) % 3 == 2)
            stagger = 3 if (course % 2 == 1) else 0
            for x in range(bx0, bx1 + 1):
                dx = x - bx0
                if dx == 0:
                    c.set(x, y, brick[2] if not is_mortar_h else stone[2])
                elif dx == (bx1 - bx0):
                    c.set(x, y, brick[0])
                elif is_mortar_h or ((dx + stagger) % 5 == 0):
                    c.set(x, y, stone[3] if dx < 9 else stone[2])
                else:
                    b_var = (dx + course * 2) % 3
                    if dx < 5:
                        c.set(x, y, brick[5] if b_var == 0 else brick[4])
                    elif dx < 10:
                        c.set(x, y, brick[4] if b_var != 2 else brick[3])
                    else:
                        c.set(x, y, brick[2] if b_var == 0 else brick[1])

        # Molded granite foot curb (y=73..76)
        c.hline(bx0 - 1 if bx0 > 0 else bx0, min(127, bx1 + 1), 73, conc[5])
        c.hline(bx0 - 1 if bx0 > 0 else bx0, min(127, bx1 + 1), 74, conc[3])
        c.hline(bx0 - 1 if bx0 > 0 else bx0, min(127, bx1 + 1), 75, pave[2])
        c.hline(bx0, bx1, 76, pave[0])

    # --- Decorative Curved Dark-Steel Spandrel Gusset Brackets (y=35..47) ---
    # Left gusset (x=16..25, y=35..47), Right gusset (x=102..111, y=35..47)
    for dy in range(13):
        y = 35 + dy
        span = max(0, 9 - (dy * 3) // 4)
        for dx in range(span + 1):
            # Left bracket
            lx = 16 + dx
            if dx == span or dy == 0:
                c.set(lx, y, steel[4] if dy < 6 else steel[3])
            elif (dx + dy) % 3 == 0 and dx < span - 1:
                # Openwork rivet lattice hole / dark recess
                c.set(lx, y, kuro[0])
            else:
                c.set(lx, y, kuro[2] if dx < 4 else kuro[1])
            # Right bracket
            rx = 111 - dx
            if dx == span or dy == 0:
                c.set(rx, y, steel[3] if dy < 5 else kuro[2])
            elif (dx + dy) % 3 == 0 and dx < span - 1:
                c.set(rx, y, kuro[0])
            else:
                c.set(rx, y, kuro[1])

    # --- 3/4 Stepped Roof Deck & Raised Center Pediment (y=1..11, x=1..126) ---
    # Main 3/4 weathered dark-metal & crimson fascia top plane (y=4..10, x=2..125)
    for y in range(4, 11):
        for x in range(2, 126):
            if y == 4 and (x < 4 or x > 123):
                continue
            if y == 4:
                c.set(x, y, maple[1] if x < 90 else maple[0])
            elif x == 2:
                c.set(x, y, red[3] if y < 9 else red[4])
            elif x == 125:
                c.set(x, y, maple[0])
            elif y == 5:
                # Back crimson parapet rim
                c.set(x, y, red[4] if x < 84 else red[3])
            elif y in (6, 7, 8, 9):
                # Recessed 3/4 standing-seam steel roof deck!
                is_seam = (x % 8 == 0)
                if is_seam:
                    c.set(x, y, kuro[2] if y > 6 else steel[4])
                elif (x % 8 == 1):
                    c.set(x, y, steel[5] if x < 80 else steel[4])
                else:
                    base_idx = 4 if (y == 6 and x < 70) else (3 if x < 95 else 2)
                    c.set(x, y, ibushi[base_idx + 1] if (x + y) % 5 == 0 else steel[base_idx])
            elif y == 10:
                # Sunlit front crimson cornice bevel
                c.set(x, y, red[5] if x < 75 else red[4])

    # Raised Central Retro Arch Crest Pediment (x=46..81, y=1..10)
    for y in range(1, 11):
        x_pad = 3 if y == 1 else (2 if y == 2 else (1 if y == 3 else 0))
        for x in range(46 + x_pad, 82 - x_pad):
            if y == 1 or x in (46 + x_pad, 81 - x_pad):
                c.set(x, y, maple[1] if x < 68 else maple[0])
            elif y == 2:
                c.set(x, y, yel[5] if x < 68 else yel[4])  # brass top trim
            elif y in (3, 4):
                # 3/4 top deck of raised pediment
                c.set(x, y, red[4] if (x % 4 != 0) else red[3])
            elif y == 5:
                c.set(x, y, yel[4])  # front lip of raised crest
            else:
                # Crimson front face of raised crest w/ golden sunrise fan emblem
                dx = x - 63.5
                dy = y - 9.5
                dist = math.hypot(dx, dy * 1.2)
                if dist <= 3.5:
                    c.set(x, y, cream[6] if dx < 0 else yel[5])
                elif dist <= 6.2 and (int( round(math.atan2(dy, dx) * 5) ) % 2 == 0):
                    c.set(x, y, yel[4])
                else:
                    c.set(x, y, red[3] if x < 64 else red[2])

    # Brass/gold marquee bulb molding at y=11 (x=1..126)
    c.hline(1, 126, 11, yel[3])
    c.set(1, 11, maple[1])
    c.set(126, 11, maple[0])
    for bx in range(5, 124, 6):
        c.set(bx, 11, cream[6])
        c.set(bx + 1, 11, yel[5])

    # --- Illuminated Retro Crimson & Warm Cream Signboard Facade (y=12..31, x=1..126) ---
    for y in range(12, 32):
        for x in range(1, 127):
            if x == 1:
                c.set(x, y, red[2] if y < 26 else maple[1])
            elif x == 126:
                c.set(x, y, maple[0])
            elif y == 12:
                c.set(x, y, red[3] if x < 85 else red[2])
            elif y == 31:
                c.set(x, y, maple[0])
            elif y == 30:
                # Lower brass trim & warm marquee bulbs
                c.set(x, y, yel[4] if (x % 6 in (2, 3)) else yel[2])
            else:
                # Rich crimson enamel outer frame
                c.set(x, y, red[3] if (x + y < 70) else (red[2] if x < 100 else red[1]))

    # Left & Right Retro Medallion Panels (x=5..20 and x=107..122, y=14..28)
    for mx0 in (5, 107):
        mx1 = mx0 + 15
        c.rect(mx0, 14, mx1, 28, maple[1])
        c.hline(mx0, mx1, 14, yel[3])
        c.hline(mx0, mx1, 28, yel[2])
        c.vline(mx0, 14, 28, yel[4])
        c.vline(mx1, 14, 28, yel[2])
        # Circular glowing cream & sakura/crimson crest inside each medallion
        cx_m, cy_m = mx0 + 7.5, 21.0
        for y in range(16, 27):
            for x in range(mx0 + 2, mx1 - 1):
                d = math.hypot(x - cx_m, y - cy_m)
                if d <= 5.0:
                    if d <= 1.8:
                        c.set(x, y, red[3])
                    elif d <= 3.6:
                        # 5-petal sakura/floral silhouette in pink & cream
                        ang = math.atan2(y - cy_m, x - cx_m)
                        petal = math.cos(ang * 5.0)
                        c.set(x, y, pnk[4] if petal > 0.1 else cream[6])
                    else:
                        c.set(x, y, yel[4] if (x + y) % 2 == 0 else cream[4])

    # Central Backlit Warm-Cream Acrylic Lightbox (x=23..104, y=13..29)
    # Outer brass bevel + inner recessed shadow groove
    c.rect(23, 13, 104, 29, yel[4])
    c.hline(23, 104, 29, yel[2])
    c.vline(104, 13, 29, yel[2])
    for y in range(14, 29):
        for x in range(24, 104):
            if y == 14 or x == 24:
                c.set(x, y, cream[3])  # subtle frame shadow lip
                continue
            # Warm internal fluorescent tube glow (brightest through middle rows y=18..24)
            edge_dist = min(x - 24, 103 - x, (y - 14) * 2, (28 - y) * 2)
            if edge_dist <= 2:
                col = cream[4]
            elif 17 <= y <= 24 and 30 <= x <= 97:
                col = cream[6] if ((x + y) % 7 != 0) else kinari[5]
            else:
                col = cream[5]
            c.set(x, y, col)

    # Decorative crimson/gold retro corner flourishes inside cream lightbox
    for fx, fy in [(26, 16), (99, 16), (26, 25), (99, 25)]:
        c.set(fx, fy, red[3])
        c.set(fx + 1, fy, yel[3])
        c.set(fx, fy + 1, yel[3])
        c.set(fx + 2, fy + 1, org[3])

    # Crisp Calligraphic Kanji: 商 店 街 (centered across lightbox)
    c.draw_glyph(34, 15, GLYPH_SHO, fg=maple[1], shadow_col=cream[3], hi_col=red[2])
    c.draw_glyph(57, 15, GLYPH_TEN, fg=maple[1], shadow_col=cream[3], hi_col=red[2])
    c.draw_glyph(80, 15, GLYPH_GAI, fg=maple[1], shadow_col=cream[3], hi_col=red[2])

    # --- 3/4 Recessed Under-Soffit of Sign Header (y=32..34, x=3..124) ---
    c.hline(3, 124, 32, maple[0])
    c.hline(5, 122, 33, kuro[1])
    c.hline(14, 113, 34, kuro[0])
    # Warm recessed downlights under soffit
    for lx in (28, 46, 64, 82, 100):
        c.set(lx - 1, 33, org[3])
        c.set(lx, 33, cream[6])
        c.set(lx + 1, 33, yel[5])

    # --- Hanging Festive Paper Lanterns (Chochin) & Floral Pennants (y=35..44) ---
    # Taut festoon wire sagging gently across x=20..107
    for x in range(20, 108):
        wy = 35 if (x < 34 or x > 93) else 36
        c.set(x, wy, kuro[2])

    # 4 Plump Glowing Red-and-Cream Paper Chochin Lanterns at x=26, 50, 77, 101
    lantern_xs = [24, 48, 75, 99]
    for lx in lantern_xs:
        # Top hook & black lacquer cap (y=35..36)
        c.hline(lx + 1, lx + 3, 36, kuro[1])
        c.set(lx + 2, 35, steel[3])
        # Lantern ribbed glowing body (5px wide x 6px tall, y=37..42)
        rows_l = [
            [red[2], org[4], cream[6], org[4], red[1]],
            [red[3], cream[5], red[3], yel[5], red[2]],
            [org[4], yel[5], cream[6], yel[5], org[3]],
            [red[3], cream[5], red[3], org[4], red[2]],
            [red[2], org[4], yel[5], org[3], red[1]],
        ]
        for dy, rcols in enumerate(rows_l):
            for dx, lcol in enumerate(rcols):
                c.set(lx + dx, 37 + dy, lcol)
        # Bottom lacquer ring & gold tassel (y=42..44)
        c.hline(lx + 1, lx + 3, 42, kuro[1])
        c.set(lx + 2, 43, yel[4])
        c.set(lx + 2, 44, org[3])

    # Small Triangular Floral/Sakura Pennants & Leaf Rosettes between lanterns
    pennant_specs = [
        (31, pnk[4], pnk[2], white[6]),
        (37, cream[6], cream[4], red[3]),
        (43, yel[5], org[3], white[6]),
        (55, pnk[4], pnk[2], cream[6]),
        (61, red[4], red[2], cream[6]),
        (68, pnk[5], pnk[3], red[3]),
        (82, yel[5], org[3], white[6]),
        (88, cream[6], cream[4], pnk[3]),
        (94, pnk[4], pnk[2], white[6]),
    ]
    for px_f, c_hi, c_sh, c_dot in pennant_specs:
        # 5px wide x 5px tall crisp pennant flag + tiny green floral sprig at top
        c.set(px_f, 36, fol[4])
        c.set(px_f + 4, 36, fol[3])
        for dy in range(5):
            x_l = px_f + (dy // 2)
            x_r = px_f + 4 - (dy // 2)
            for fx in range(x_l, x_r + 1):
                c.set(fx, 37 + dy, c_hi if fx <= px_f + 2 else c_sh)
        # Tiny floral blossom dot in center of pennant
        c.set(px_f + 2, 38, c_dot)

    # Guarantee open walkthrough center: x=26..101, y=45..79 strictly CLEAR
    for y in range(45, 80):
        for x in range(26, 102):
            c.set(x, y, CLEAR)

    return c.save("jp-ogv2-prop-arch-shotengai.png")


# =============================================================================
# 2. jp-ogv2-prop-arch-shotengai2.png (128x80, 8x5)
#    Vintage Green/Teal & Gold Art-Deco Arched Steel Truss Sign w/ Globe Lamps
# =============================================================================
def gen_arch_shotengai2() -> Path:
    c = Canvas(128, 80)
    teal, midori, grn = R["teal"], R["midori"], R["green"]
    yel, org, red, straw = R["yellow"], R["orange"], R["red"], R["straw"]
    cream, kinari, white = R["cream"], R["kinari"], R["white"]
    steel, kuro, stone, conc, pave = R["steel"], R["kuro"], R["stone"], R["concrete"], R["pavement"]

    # --- Ground Contact Shadows around Side Pillars ---
    for px0, px1 in [(1, 15), (112, 126)]:
        for y in range(74, 79):
            for x in range(px0 + 1, min(127, px1 + 4)):
                if y == 78 and (x < px0 + 3 or x > px1 + 2):
                    continue
                c.shadow(x, y, inner=(y <= 77 and x <= px1 + 2))

    # --- Vintage Patinated Cast-Iron & Cream-Ashlar Side Pillars (x=2..15 & x=112..125) ---
    for side_idx, px0 in enumerate((2, 112)):
        px1 = px0 + 13
        is_left = (side_idx == 0)

        # Decorative Art-Deco Pillar Finial Cap above truss shoulder (y=7..12)
        fx0, fx1 = px0 + 2, px1 - 2
        c.hline(fx0 + 2, fx1 - 2, 7, yel[5])
        c.hline(fx0 + 1, fx1 - 1, 8, yel[4])
        c.rect(fx0, 9, fx1, 11, midori[4] if is_left else midori[3])
        c.hline(fx0, fx1, 11, teal[1])
        c.vline(fx1, 9, 11, midori[1])

        # Painted dark-teal / verdigris cast-iron shaft (y=32..56)
        for y in range(32, 57):
            for x in range(px0, px1 + 1):
                dx = x - px0
                if dx == 0:
                    col = midori[2] if is_left else midori[1]
                elif dx == 13:
                    col = midori[0]
                elif y in (35, 50):
                    # Brass Art-Deco collar moldings
                    col = yel[5] if dx < 5 else (yel[3] if dx < 10 else yel[1])
                elif y in (36, 51):
                    col = teal[0]
                else:
                    # Recessed Art-Deco vertical panel with teal/midori sheen
                    if dx in (1, 2):
                        col = midori[5] if is_left else midori[4]
                    elif dx in (3, 10):
                        col = teal[1]
                    elif 4 <= dx <= 9:
                        if y in (38, 48):
                            col = yel[3]
                        else:
                            col = teal[3] if dx < 7 else teal[2]
                    else:
                        col = midori[2] if dx == 11 else midori[1]
                c.set(x, y, col)

        # Cream-stone & granite Art-Deco pedestal base (y=57..76)
        bx0 = px0 - 1 if is_left else px0
        bx1 = px1 if is_left else px1 + 1
        # 3/4 Brass & cream stone cap ledge (y=57..59)
        c.hline(bx0, bx1, 57, midori[1])
        c.hline(bx0, bx1, 58, cream[6] if is_left else cream[5])
        c.hline(bx0, bx1, 59, cream[3])
        for y in range(60, 73):
            is_joint = ((y - 60) % 4 == 3)
            for x in range(bx0, bx1 + 1):
                dx = x - bx0
                if dx == 0:
                    c.set(x, y, stone[3])
                elif dx == (bx1 - bx0):
                    c.set(x, y, stone[0])
                elif is_joint:
                    c.set(x, y, stone[2] if dx > 8 else cream[2])
                elif 3 <= dx <= (bx1 - bx0 - 3) and 62 <= y <= 70:
                    # Recessed Art-Deco bronze plaque / fluted stone relief
                    if dx in (3, bx1 - bx0 - 3) or y in (62, 70):
                        c.set(x, y, yel[2] if dx > 7 else yel[3])
                    else:
                        c.set(x, y, midori[2] if dx < 7 else midori[1])
                else:
                    c.set(x, y, cream[4] if dx < 6 else (cream[3] if dx < 11 else stone[3]))

        # Base plinth curb (y=73..76)
        c.hline(max(0, bx0 - 1), min(127, bx1 + 1), 73, stone[5])
        c.hline(max(0, bx0 - 1), min(127, bx1 + 1), 74, stone[3])
        c.hline(max(0, bx0 - 1), min(127, bx1 + 1), 75, pave[2])
        c.hline(bx0, bx1, 76, pave[0])

    # --- Arched 3/4 Copper-Patina Roof & Openwork Art-Deco Steel Truss Header ---
    def arch_top_y(x: int) -> int:
        # Smooth Art-Deco arch curve: y=3 at center (x=63.5) curving to y=11 at ends (x=2, 125)
        nx = (x - 63.5) / 62.0
        return int(round(3.0 + 8.0 * (nx * nx)))

    def arch_bot_y(x: int) -> int:
        # Bottom chord gently arches from y=32 in center to y=35 at pillar shoulders
        nx = (x - 63.5) / 62.0
        return int(round(32.0 + 3.0 * (nx * nx)))

    # 1) 3/4 Top Patinated Verdigris Roof Plane (thickness 6px along the arch curve!)
    for x in range(2, 126):
        yt = arch_top_y(x)
        yb = yt + 6
        for y in range(yt, yb + 1):
            dy = y - yt
            if x in (2, 125):
                c.set(x, y, midori[1] if x == 2 else midori[0])
            elif dy == 0:
                c.set(x, y, midori[1] if x > 70 else teal[1])
            elif dy == 1:
                c.set(x, y, midori[6] if x < 72 else midori[5])  # bright sunlit back ridge
            elif dy == 6:
                # Gold Art-Deco upper cornice molding!
                c.set(x, y, yel[5] if (x < 68 and x % 4 != 0) else yel[3])
            else:
                # 3/4 standing-seam verdigris copper deck
                if x % 7 == 0:
                    c.set(x, y, teal[2])
                elif x % 7 == 1:
                    c.set(x, y, midori[6] if x < 64 else midori[5])
                else:
                    c.set(x, y, midori[5] if (x < 56 and dy < 4) else (midori[4] if x < 92 else midori[3]))

    # Art-Deco Golden Sunburst Crest Finial at Crown (x=54..73, y=0..8)
    for y in range(1, 9):
        for x in range(54, 74):
            dx = x - 63.5
            dy = (y - 7.5) * 1.15
            d = math.hypot(dx, dy)
            if d <= 8.2 and y <= 7:
                if d >= 7.0:
                    c.set(x, y, yel[2] if dx > 1 else yel[4])
                elif d <= 2.8:
                    c.set(x, y, cream[6] if dx <= 0 else yel[5])
                else:
                    # Stepped Art-Deco fan rays
                    ray = int(round(abs(dx))) % 2 == 0
                    c.set(x, y, yel[5] if ray else teal[3])

    # 2) Main Truss Body & Central Nameplate (between yt+7 and arch_bot_y(x))
    for x in range(2, 126):
        y0 = arch_top_y(x) + 7
        y1 = arch_bot_y(x)
        for y in range(y0, y1 + 1):
            if x in (2, 125):
                c.set(x, y, midori[1] if x == 2 else midori[0])
            elif y == y1:
                c.set(x, y, midori[0])
            elif y == y1 - 1:
                # Brass lower chord molding
                c.set(x, y, yel[4] if (x % 5 != 0 and x < 85) else yel[2])
            elif y == y0:
                c.set(x, y, teal[0])
            elif x < 16 or x > 111:
                # Solid riveted teal end-boxes above the pillars w/ gold Art-Deco chevrons
                dx_end = (x - 2) if x < 16 else (125 - x)
                if dx_end in (3, 10) or (dx_end + y) % 6 == 0:
                    c.set(x, y, yel[4] if x < 64 else yel[3])
                else:
                    c.set(x, y, teal[2] if x < 64 else teal[1])
            elif 38 <= x <= 89:
                # Central Art-Deco Plaque Zone (handled in detail right below)
                c.set(x, y, grn[0])
            else:
                # Openwork Art-Deco X-Lattice Steel Truss Wings (x=16..37 and x=90..111)!
                lx = (x - 16) if x < 38 else (x - 90)
                ly = y - y0
                # Vertical stanchions every 7px + crisp diagonal steel lattice bars
                is_vert = (lx in (0, 7, 14, 21))
                diag1 = abs((lx % 7) - (ly % 7)) <= 0
                diag2 = abs((lx % 7) + (ly % 7) - 6) <= 0
                if is_vert:
                    c.set(x, y, midori[4] if lx % 7 == 0 else teal[2])
                elif diag1 or diag2:
                    c.set(x, y, teal[4] if diag1 else midori[3])
                elif ly in (1, (y1 - y0 - 2)):
                    c.set(x, y, teal[1])
                else:
                    # Genuine open sky peek-through inside truss triangles!
                    c.set(x, y, CLEAR)

    # 3) Ornate Central Art-Deco Emerald & Gold Plaque: 南 口 (x=38..89, y=11..30)
    for y in range(11, 31):
        for x in range(38, 90):
            # Chamfered upper corners
            if y == 11 and (x < 41 or x > 86):
                continue
            if y == 12 and (x < 39 or x > 88):
                continue
            if y in (11, 30) or x in (38, 89):
                c.set(x, y, yel[2] if (x > 66 or y == 30) else yel[4])
            elif y in (12, 29) or x in (39, 88):
                c.set(x, y, yel[5] if (x < 68 and y < 29) else yel[3])
            elif y in (13, 28) or x in (40, 87):
                c.set(x, y, grn[0])
            else:
                # Deep vintage emerald/teal enamel background with subtle diagonal sheen
                sheen = (x + y * 2)
                if 54 <= sheen <= 62 or 82 <= sheen <= 88:
                    c.set(x, y, teal[2])
                else:
                    c.set(x, y, grn[1] if x < 66 else teal[0])

    # Art-Deco geometric gold wing motifs flanking 南口
    for wx, dir_s in [(43, 1), (84, -1)]:
        c.vline(wx, 18, 24, yel[4])
        c.vline(wx + dir_s * 2, 19, 23, yel[3])
        c.set(wx + dir_s * 4, 21, cream[6])

    # Crisp Gilded Cream/Gold Kanji: 南 口
    c.draw_glyph(48, 15, GLYPH_MINAMI, fg=cream[6], shadow_col=grn[0], hi_col=yel[5])
    c.draw_glyph(68, 15, GLYPH_GUCHI, fg=cream[6], shadow_col=grn[0], hi_col=yel[5])

    # 4) Arched Spandrel Scrollwork Brackets at Side Shoulders (y=35..46)
    for dy in range(12):
        y = 35 + dy
        span = max(0, 10 - dy)
        for dx in range(span + 1):
            lx = 16 + dx
            rx = 111 - dx
            if dx == span:
                c.set(lx, y, yel[3] if dy % 2 == 0 else teal[3])
                c.set(rx, y, yel[2] if dy % 2 == 0 else teal[2])
            elif dx in (2, 5) and dy < 7:
                c.set(lx, y, midori[3])
                c.set(rx, y, midori[2])
            elif dy == 0:
                c.set(lx, y, midori[1])
                c.set(rx, y, midori[0])

    # Small Art-Deco brass pendant finials along central arch underside (y=33..36)
    for px_d in (44, 56, 71, 83):
        yb = arch_bot_y(px_d)
        c.set(px_d, yb + 1, yel[4])
        c.set(px_d, yb + 2, cream[6])
        c.set(px_d, yb + 3, org[3])

    # --- Warm Backlit Vintage Globe Lamps on Side Pillars ---
    # 1) Classic iron-sconce milk-glass globe lamps mounted on inner/front faces of both pillars!
    #    Left pillar lamp centered at (18, 41) + pillar front globe at (8, 43)
    #    Right pillar lamp centered at (109, 41) + pillar front globe at (119, 43)
    globe_lamps = [
        (8, 43, 3.2),     # Left pillar front backlit globe
        (19, 40, 3.0),    # Left inner sconce backlit globe
        (108, 40, 3.0),   # Right inner sconce backlit globe
        (119, 43, 3.2),   # Right pillar front backlit globe
    ]
    # Wrought-iron brackets connecting inner sconces to pillar shafts
    c.hline(15, 19, 44, kuro[1])
    c.set(17, 45, yel[3])
    c.hline(108, 112, 44, kuro[1])
    c.set(110, 45, yel[2])

    for gx, gy, rad in globe_lamps:
        # Brass top finial & bottom cup
        c.hline(gx - 1, gx + 1, int(gy - rad) - 1, yel[3])
        c.set(gx, int(gy - rad) - 2, yel[5])
        c.hline(gx - 1, gx + 1, int(gy + rad) + 1, kuro[1])
        c.set(gx, int(gy + rad) + 1, yel[3])
        # Luminous warm milk-glass sphere
        r_int = int(math.ceil(rad))
        for dy in range(-r_int, r_int + 1):
            for dx in range(-r_int, r_int + 1):
                d = math.hypot(dx, dy)
                if d <= rad:
                    if d <= rad * 0.42 or (dx <= 0 and dy <= 0 and d <= rad * 0.65):
                        col = cream[6]
                    elif d <= rad * 0.78:
                        col = yel[5]
                    else:
                        col = org[4] if (dx + dy <= 1) else org[3]
                    c.set(gx + dx, gy + dy, col)

    # Guarantee open walkthrough center: x=28..99, y=38..79 strictly CLEAR
    for y in range(38, 80):
        for x in range(28, 100):
            c.set(x, y, CLEAR)

    return c.save("jp-ogv2-prop-arch-shotengai2.png")


# =============================================================================
# 3. jp-ogv2-prop-arch-centergai.png (160x80, 10x5)
#    Wide Shibuya Center-Gai Bustling Modern Neon-Lit Curved Steel Space-Frame Arch
# =============================================================================
def gen_arch_centergai() -> Path:
    c = Canvas(160, 80)
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]
    blue, navy, glass, teal = R["blue"], R["navy"], R["glass"], R["teal"]
    red, org, yel, pnk = R["red"], R["orange"], R["yellow"], R["pink"]
    conc, pave = R["concrete"], R["pavement"]

    # --- Ground Contact Shadows around Left (x=2..16) & Right (x=143..157) Stanchions ---
    for px0, px1 in [(2, 16), (143, 157)]:
        for y in range(74, 79):
            for x in range(px0 + 1, min(159, px1 + 3)):
                if y == 78 and (x < px0 + 3 or x > px1 + 2):
                    continue
                c.shadow(x, y, inner=(y <= 77 and x <= px1 + 1))

    # --- Sturdy Twin-Tube Modern Steel Side Stanchions (Left x=2..16, Right x=143..157) ---
    for side_idx, px0 in enumerate((2, 143)):
        px1 = px0 + 14  # 15px wide stanchion assembly
        is_left = (side_idx == 0)

        # Twin heavy steel tubes + central LED channel & cross-bracing (y=15..67)
        for y in range(15, 68):
            is_tie = ((y - 18) % 10 in (0, 1))
            for x in range(px0, px1 + 1):
                dx = x - px0
                # Left vertical steel tube (dx=0..4), Center web/LED (dx=5..9), Right steel tube (dx=10..14)
                if dx in (0, 10):
                    c.set(x, y, steel[2] if dx == 0 else kuro[2])
                elif dx in (1, 11):
                    c.set(x, y, steel[6] if (dx == 1 and is_left) else steel[5])
                elif dx in (2, 12):
                    c.set(x, y, steel[4] if dx == 2 else steel[3])
                elif dx in (3, 13):
                    c.set(x, y, kuro[2] if dx == 3 else kuro[1])
                elif dx in (4, 14):
                    c.set(x, y, kuro[1] if dx == 4 else kuro[0])
                else:
                    # Center channel between twin tubes (dx=5..9)
                    if is_tie:
                        c.set(x, y, steel[4] if y % 2 == 0 else kuro[2])
                    elif dx == 7 and 22 <= y <= 63:
                        # Embedded glowing electric-blue / amber vertical neon strip!
                        if y in (23, 24, 38, 39, 53, 54):
                            c.set(x, y, yel[5])
                        else:
                            c.set(x, y, glass[6] if y % 3 != 0 else blue[4])
                    elif dx in (6, 8) and 22 <= y <= 63:
                        c.set(x, y, blue[2] if y not in (23, 24, 38, 39, 53, 54) else org[3])
                    else:
                        # Diagonal space-frame brace behind LED strip
                        if ((dx + y) % 5 == 0):
                            c.set(x, y, steel[3])
                        else:
                            c.set(x, y, kuro[0])

        # Modern brushed-steel & granite protective bollard base w/ hazard stripe (y=68..76)
        bx0 = max(0, px0 - 1)
        bx1 = min(159, px1 + 1)
        c.hline(bx0, bx1, 68, steel[6])  # 3/4 top bevel of base collar
        c.hline(bx0, bx1, 69, steel[4])
        # Diagonal yellow/dark-slate urban safety band (y=70..71)
        for y in (70, 71):
            for x in range(bx0, bx1 + 1):
                stripe = ((x + y) // 2) % 2 == 0
                if x in (bx0, bx1):
                    c.set(x, y, kuro[1])
                else:
                    c.set(x, y, yel[4] if stripe else kuro[1])
        # Heavy concrete/granite anchor block (y=72..76)
        for y in range(72, 76):
            for x in range(bx0, bx1 + 1):
                if x == bx0:
                    c.set(x, y, conc[3])
                elif x == bx1:
                    c.set(x, y, pave[0])
                elif y == 72:
                    c.set(x, y, conc[5])
                else:
                    c.set(x, y, conc[3] if (x - bx0) < 9 else pave[2])
        c.hline(px0, px1, 76, pave[0])

    # --- 10-Tile Wide Curved Tubular Steel Space-Frame Arch (x=2..157) ---
    def cg_top(x: int) -> int:
        # Soaring arch: y=1 at center (x=79.5) curving smoothly to y=11 at outer ends
        nx = (x - 79.5) / 77.5
        return int(round(1.0 + 10.0 * (nx * nx)))

    def cg_bot(x: int) -> int:
        # Bottom of main arch fascia: y=27 at center, curving down to y=34 at x=16/143
        nx = (x - 79.5) / 77.5
        return int(round(27.0 + 7.0 * (nx * nx)))

    # 1) 3/4 Overhead Tubular Steel Space-Frame Deck (top 8px of arch curve!)
    for x in range(2, 158):
        yt = cg_top(x)
        # Upper rear steel arch chord (yt..yt+1)
        c.set(x, yt, steel[2] if x > 95 else steel[3])
        c.set(x, yt + 1, cw[5] if x < 90 else steel[5])
        # Open 3/4 space-frame diagonal web deck (yt+2..yt+6)
        for dy in range(2, 7):
            y = yt + dy
            node = (x % 8 == 0)
            diag_a = ((x + dy * 2) % 8 in (0, 1))
            diag_b = ((x - dy * 2) % 8 in (0, 1))
            if node:
                c.set(x, y, cw[5] if dy == 2 else steel[4])
            elif diag_a:
                c.set(x, y, steel[5] if x < 88 else steel[4])
            elif diag_b:
                c.set(x, y, steel[3])
            else:
                # Dark structural recess inside the 3D space-frame deck
                c.set(x, y, kuro[1] if dy < 5 else kuro[0])
        # Front upper tubular steel arch chord (yt+7..yt+8)
        c.set(x, yt + 7, cw[5] if x < 95 else steel[5])
        c.set(x, yt + 8, steel[3])

    # Curved Space-Frame Shoulder Gussets bracing arch into side stanchions (y=31..45)
    for dy in range(15):
        y = 31 + dy
        span = max(0, 12 - (dy * 4) // 5)
        for dx in range(span + 1):
            lx = 17 + dx
            rx = 142 - dx
            if dx == span:
                c.set(lx, y, steel[5] if dy < 8 else steel[4])
                c.set(rx, y, steel[4] if dy < 8 else steel[3])
            elif dx == span - 1:
                c.set(lx, y, kuro[2])
                c.set(rx, y, kuro[1])
            elif (dx + dy) % 4 == 0:
                c.set(lx, y, steel[3])
                c.set(rx, y, steel[2])
            elif (dx - dy) % 4 == 0:
                c.set(lx, y, kuro[2])
                c.set(rx, y, kuro[1])
            else:
                c.set(lx, y, CLEAR if dx > 4 else kuro[0])
                c.set(rx, y, CLEAR if dx > 4 else kuro[0])

    # 2) Curved Neon Sign Fascia Panels (between yt+9 and cg_bot(x))
    for x in range(6, 154):
        y0 = cg_top(x) + 9
        y1 = cg_bot(x)
        for y in range(y0, y1 + 1):
            if y == y1:
                # 3/4 underside dark steel truss shadow chord
                c.set(x, y, kuro[0])
            elif y == y1 - 1:
                c.set(x, y, steel[3] if x % 6 != 0 else cw[4])
            elif x < 16 or x > 143:
                # Outer shoulder beacon pods (glowing amber/red/blue stripes)
                if y in (y0 + 2, y0 + 3):
                    c.set(x, y, yel[5])
                elif y in (y0 + 5, y0 + 6):
                    c.set(x, y, red[4])
                else:
                    c.set(x, y, navy[1])
            elif 16 <= x <= 35:
                # Left Vibrant Red/Amber/Pink Neon Wing Panel!
                if x in (16, 35) or y == y0:
                    c.set(x, y, kuro[1])
                elif x in (17, 34) or y in (y0 + 1, y1 - 2):
                    # Glowing crimson-pink neon tube border
                    c.set(x, y, pnk[4] if (x + y) % 3 != 0 else red[4])
                else:
                    # Stylized neon chevron arrows `>>` in white-hot / amber / red!
                    rel_x = x - 19
                    rel_y = y - (y0 + 2)
                    mid_ry = (y1 - y0 - 5) / 2.0
                    chev = int(round(abs(rel_y - mid_ry) * 1.3))
                    if (rel_x + chev) % 6 in (0, 1):
                        c.set(x, y, yel[5] if (rel_x + chev) % 6 == 0 else org[4])
                    elif (rel_x + chev) % 6 == 2:
                        c.set(x, y, red[3])
                    else:
                        c.set(x, y, red[0])
            elif 124 <= x <= 143:
                # Right Vibrant Electric-Blue/Cyan/Amber Neon Wing Panel!
                if x in (124, 143) or y == y0:
                    c.set(x, y, kuro[1])
                elif x in (125, 142) or y in (y0 + 1, y1 - 2):
                    c.set(x, y, glass[6] if (x + y) % 3 != 0 else blue[4])
                else:
                    rel_x = 140 - x
                    rel_y = y - (y0 + 2)
                    mid_ry = (y1 - y0 - 5) / 2.0
                    chev = int(round(abs(rel_y - mid_ry) * 1.3))
                    if (rel_x + chev) % 6 in (0, 1):
                        c.set(x, y, cw[5] if (rel_x + chev) % 6 == 0 else glass[5])
                    elif (rel_x + chev) % 6 == 2:
                        c.set(x, y, blue[3])
                    else:
                        c.set(x, y, navy[0])
            else:
                # Central Wide Shibuya Center-Gai Neon Signboard (x=36..123)!
                if x in (36, 123):
                    c.set(x, y, steel[4])
                elif y == y0:
                    # Continuous electric-cyan upper neon tube
                    c.set(x, y, glass[6] if x % 4 != 0 else blue[5])
                elif y == y0 + 1:
                    c.set(x, y, blue[3])
                elif y == y1 - 2:
                    # Continuous warm-amber & red lower neon accent tube!
                    c.set(x, y, yel[5] if (x % 8 < 5) else red[4])
                elif x in (37, 122):
                    c.set(x, y, glass[5])
                else:
                    # Deep midnight-navy LED matrix background w/ subtle horizontal scanlines
                    c.set(x, y, navy[1] if (y % 2 == 0) else navy[0])

    # Crisp Glowing Neon Typography: センター街 across central sign (x=43..115, y=12..24)
    # Render neon glow halo first, then white-hot / golden-amber core!
    neon_glyphs = [
        (43, 12, GLYPH_SE, org[4], white[6]),
        (58, 12, GLYPH_N, org[4], white[6]),
        (73, 12, GLYPH_TA, org[4], white[6]),
        (88, 12, GLYPH_CHOON, red[4], yel[5]),
        (102, 12, GLYPH_GAI, blue[4], glass[6]),
    ]
    for gx, gy, rows_g, glow_c, core_c in neon_glyphs:
        # Soft 4-neighbor neon aura inside the dark navy panel
        for dy, row in enumerate(rows_g):
            for dx, ch in enumerate(row):
                if ch == "#":
                    for nx_d, ny_d in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        px_t, py_t = gx + dx + nx_d, gy + dy + ny_d
                        if 38 <= px_t <= 121 and 11 <= py_t <= 25:
                            c.set(px_t, py_t, glow_c)
        # Bright neon tube core
        c.draw_glyph(gx, gy, rows_g, fg=core_c, hi_col=white[6])

    # 3) Overhead Theatrical Spotlight Accent Pods along Arch Underside!
    # Placed at x=38, 64, 95, 121 hanging 3px below cg_bot(x)
    for sx in (38, 64, 95, 121):
        yb = cg_bot(sx)
        c.rect(sx - 2, yb, sx + 2, yb + 2, kuro[1])
        c.hline(sx - 2, sx + 2, yb, steel[4])
        # Bright spotlight lens facing down toward street
        c.set(sx - 1, yb + 2, glass[6] if sx in (64, 95) else yel[5])
        c.set(sx, yb + 2, white[6])
        c.set(sx + 1, yb + 2, yel[5] if sx in (64, 95) else org[4])
        c.hline(sx - 1, sx + 1, yb + 3, kuro[2])
        c.set(sx, yb + 3, yel[5] if sx not in (64, 95) else cw[5])

    # Guarantee wide open Shibuya street underneath: x=30..129, y=35..79 strictly CLEAR
    for y in range(35, 80):
        for x in range(30, 130):
            c.set(x, y, CLEAR)

    return c.save("jp-ogv2-prop-arch-centergai.png")


# =============================================================================
# 4. jp-ogv2-prop-barricade3.png (48x16, 3x1)
#    3-Tile Japanese Street Construction Barricade w/ A-Frames & Twin Beacons
# =============================================================================
def gen_barricade3() -> Path:
    c = Canvas(48, 16)
    yel, org, red = R["yellow"], R["orange"], R["red"]
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]
    blue, straw, flag = R["blue"], R["straw"], R["flagstone"]

    # --- Ground Contact Shadow (bottom-right, y=13..15) ---
    for x in range(3, 47):
        c.shadow(x, 14, inner=(4 <= x <= 45))
    for x in (4, 5, 6, 7, 23, 24, 25, 26, 41, 42, 43, 44, 45):
        c.shadow(x, 15, inner=False)
    c.shadow(46, 13, inner=False)

    # --- Weighted Sandbags & Rubber Skid Feet on A-Frame Bases (y=12..14) ---
    for fx in (2, 22, 40):
        # Horizontal dark steel/rubber skid foot (width 6px)
        c.hline(fx, fx + 5, 13, steel[3])
        c.set(fx, 13, steel[5])
        c.hline(fx, fx + 5, 14, kuro[1])
        c.set(fx + 5, 14, kuro[0])
        # Canvas weight sandbag draped across base skid (fx+1..fx+4, y=12..13)
        c.hline(fx + 1, fx + 4, 12, straw[4] if fx < 35 else straw[3])
        c.set(fx + 1, 13, straw[3])
        c.set(fx + 2, 13, flag[3])
        c.set(fx + 3, 13, straw[2])

    # --- Tubular Galvanized-Steel Lower Stretcher Pipe (y=11, x=4..43) ---
    c.hline(4, 43, 11, steel[4])
    for x in range(6, 42, 5):
        c.set(x, 11, steel[2])

    # --- Continuous Top Tubular Steel Rail (y=4..5, x=3..44) ---
    c.hline(3, 44, 4, cw[5])  # crisp 3/4 sunlit top edge of galvanized pipe
    c.set(3, 4, steel[5])
    c.set(44, 4, steel[3])
    c.hline(3, 44, 5, steel[3])

    # --- Diagonal Yellow & Dark-Slate Hazard Rail Boards (y=5..10, x=6..41) ---
    # 3/4 beveled top edge of hazard plank at y=5, vertical face y=6..9, bottom edge y=10
    for y in range(5, 11):
        for x in range(6, 42):
            if x in (23, 24):
                # Center vertical steel pipe clamp
                continue
            stripe = ((x + y) // 3) % 2 == 0
            if y == 5:
                # 3/4 top plank thickness highlight!
                c.set(x, y, yel[5] if stripe else kuro[3])
            elif y == 10:
                # Shaded underside edge of hazard board
                c.set(x, y, org[1] if stripe else kuro[0])
            else:
                if stripe:
                    c.set(x, y, yel[4] if y <= 7 else (yel[3] if y == 8 else org[3]))
                else:
                    c.set(x, y, kuro[1] if y <= 7 else kuro[0])

    # Tubular Steel A-Frame Uprights: Left (x=3..5), Center Post (x=23..24), Right (x=42..44)
    # Left A-frame angled legs (y=4..13)
    for y in range(4, 14):
        lx_front = 3 if y >= 8 else 4
        lx_back = 5 if y >= 7 else 4
        c.set(lx_front, y, steel[5] if y < 11 else steel[4])
        c.set(lx_front - 1, y, kuro[1])
        c.set(lx_back, y, steel[3])
        if y >= 9:
            c.set(lx_back + 1, y, kuro[1])

    # Center tubular support post (x=23..24, y=4..13)
    for y in range(4, 14):
        c.set(23, y, steel[5] if y < 11 else steel[4])
        c.set(24, y, kuro[2])

    # Right A-frame angled legs (y=4..13)
    for y in range(4, 14):
        rx_front = 42 if y >= 7 else 43
        rx_back = 44 if y >= 8 else 43
        c.set(rx_front, y, steel[5] if y < 10 else steel[4])
        c.set(rx_back, y, steel[3])
        c.set(rx_back + 1, y, kuro[0])

    # Crisp Japanese Roadwork Notice Sign Plate in Center (`工事中` mini plaque, x=20..27, y=6..10)
    c.rect(20, 6, 27, 10, blue[1])
    c.rect(21, 7, 26, 9, white[6])
    c.hline(22, 25, 7, blue[4])
    c.set(22, 8, red[3])
    c.set(24, 8, kuro[2])
    c.set(25, 8, blue[3])

    # --- Twin Glowing Amber/Orange Warning Beacons atop Left & Right Posts (y=1..4) ---
    for bx in (4, 43):
        # Beacon collar base at y=3..4
        c.hline(bx - 1, bx + 1, 4, kuro[2])
        c.set(bx - 1, 4, steel[4])
        # Luminous amber dome (y=1..3)
        c.set(bx - 1, 1, org[4])
        c.set(bx, 1, yel[5])
        c.set(bx + 1, 1, red[3])
        c.set(bx - 1, 2, yel[5])
        c.set(bx, 2, white[6])  # bright filament core!
        c.set(bx + 1, 2, org[4])
        c.set(bx - 1, 3, org[3])
        c.set(bx, 3, org[4])
        c.set(bx + 1, 3, red[2])

    return c.save("jp-ogv2-prop-barricade3.png")


# =============================================================================
# 5. jp-ogv2-prop-bench.png (32x16, 2x1)
#    Crisp Japanese Park/Street Wooden Slatted Bench w/ Cast-Iron Armrests
# =============================================================================
def gen_bench() -> Path:
    c = Canvas(32, 16)
    cedar, wood, dw, cha = R["cedar"], R["wood"], R["darkwood"], R["cha"]
    steel, kuro = R["steel"], R["kuro"]

    # --- Ground Contact Shadow (bottom-right, y=13..15) ---
    for x in range(3, 30):
        c.shadow(x, 14, inner=(4 <= x <= 28))
    for x in (3, 4, 5, 6, 15, 16, 17, 26, 27, 28, 29):
        c.shadow(x, 15, inner=(x in (4, 5, 16, 27, 28)))
    c.shadow(29, 13, inner=True)
    c.shadow(30, 14, inner=False)

    # --- Recessed Under-Seat Iron Stretcher & Shadow Apron (y=12..13) ---
    c.hline(4, 27, 12, dw[0])
    c.hline(5, 26, 13, kuro[1])  # horizontal cast-iron tie rod under seat

    # Central Cast-Iron Support Leg & Spine Strap (x=15..16)
    c.vline(15, 2, 14, steel[3])
    c.vline(16, 2, 14, kuro[1])
    c.set(15, 14, steel[4])
    c.set(16, 14, kuro[0])

    # --- 3/4 Backrest Wooden Slats (2 distinct horizontal cedar slats, y=1..6, x=4..27) ---
    # Upper backrest slat (y=1..3): top bevel y=1, sunlit face y=2, shadow gap y=3
    for x in range(4, 28):
        if x in (15, 16):
            # Dark iron bolt strap behind/between slats
            c.set(x, 1, steel[4] if x == 15 else kuro[2])
            c.set(x, 2, cedar[5] if x == 15 else wood[4])
            c.set(x, 3, dw[0])
            continue
        lit = 1 if x < 14 else (0 if x < 23 else -1)
        grain = (x % 5 == 0)
        c.set(x, 1, cedar[6] if lit >= 0 else cedar[5])
        c.set(x, 2, wood[4] if grain else (cedar[5] if lit > 0 else (cedar[4] if lit == 0 else wood[4])))
        c.set(x, 3, dw[1] if x % 2 == 0 else dw[0])

    # Lower backrest slat (y=4..6): top bevel y=4, warm face y=5, backrest-to-seat shadow y=6
    for x in range(4, 28):
        if x in (15, 16):
            c.set(x, 4, cedar[5] if x == 15 else cedar[4])
            c.set(x, 5, kuro[2] if x == 15 else kuro[1])  # iron bolt head
            c.set(x, 6, dw[0])
            continue
        lit = 1 if x < 13 else (0 if x < 22 else -1)
        grain = ((x + 2) % 6 == 0)
        c.set(x, 4, cedar[6] if lit > 0 else (cedar[5] if lit == 0 else cedar[4]))
        c.set(x, 5, wood[3] if grain else (cedar[4] if lit >= 0 else wood[3]))
        c.set(x, 6, dw[0])

    # Backrest top outer dark-wood/iron outline cap (y=0 kept transparent, soft end caps)
    c.set(3, 1, kuro[2]); c.set(28, 1, kuro[1])

    # --- 3/4 Horizontal Slatted Wooden Seat Deck (y=7..11, x=4..27 — 5px deep top plane!) ---
    # Slat 1 (rear seat plank, y=7..8), Slat 2 (middle plank, y=9), Slat 3 (front bullnose plank, y=10..11)
    for x in range(4, 28):
        lit = 1 if x < 14 else (0 if x < 23 else -1)
        g1 = ((x + 1) % 7 == 0)
        g2 = ((x + 4) % 6 == 0)
        # Rear seat plank (y=7) + fine slat groove (y=8)
        c.set(x, 7, cedar[6] if (lit > 0 and not g1) else (cedar[5] if lit >= 0 else cedar[4]))
        c.set(x, 8, wood[2] if (x % 2 == 0) else wood[3])
        # Middle seat plank (y=9)
        c.set(x, 9, cedar[6] if (lit >= 0 and not g2) else cedar[5])
        # Front bullnose plank: bright 3/4 top edge (y=10) + warm vertical front lip (y=11)
        c.set(x, 10, cedar[6] if lit > 0 else (cedar[5] if lit == 0 else cedar[4]))
        c.set(x, 11, wood[4] if lit >= 0 else (wood[3] if x < 25 else wood[2]))

    # Subtle central cast-iron anti-loitering divider / seat bracket at x=15..16 (y=7..11)
    c.set(15, 7, steel[4]); c.set(16, 7, kuro[2])
    c.set(15, 8, steel[5]); c.set(16, 8, kuro[2])
    c.set(15, 9, steel[4]); c.set(16, 9, kuro[1])
    c.set(15, 10, kuro[2]); c.set(16, 10, kuro[0])
    c.set(15, 11, kuro[1]); c.set(16, 11, kuro[0])

    # --- Sculpted Dark Cast-Iron Side Armrests & Legs (Left x=1..4, Right x=27..30) ---
    # Left cast-iron frame
    c.vline(3, 1, 6, steel[4])      # rear upright post
    c.vline(4, 1, 6, kuro[1])
    # Curved 3/4 armrest top rail (x=2..4, y=5..8)
    c.set(2, 5, steel[5]); c.set(3, 5, steel[6])   # bright top-left armrest glint!
    c.set(1, 6, kuro[2]);  c.set(2, 6, steel[5]); c.set(3, 6, kuro[2])
    c.set(1, 7, kuro[2]);  c.set(2, 7, steel[4]); c.set(3, 7, kuro[1])
    c.set(1, 8, kuro[1]);  c.set(2, 8, steel[3]); c.set(3, 8, cha[2])
    # Front leg & scrolled side bracket (y=9..14)
    for y in range(9, 14):
        c.set(2, y, steel[4] if y < 12 else steel[3])
        c.set(3, y, kuro[2] if y < 12 else kuro[1])
    c.set(1, 9, kuro[1]); c.set(1, 13, steel[3])
    # Bolted left flange foot (y=14, x=2..4)
    c.set(2, 14, steel[4]); c.set(3, 14, kuro[2]); c.set(4, 14, kuro[0])

    # Right cast-iron frame (x=27..30)
    c.vline(27, 1, 6, steel[3])     # rear upright post
    c.vline(28, 1, 6, kuro[0])
    # Curved 3/4 armrest top rail (x=27..30, y=5..8)
    c.set(28, 5, steel[5]); c.set(29, 5, steel[3])
    c.set(28, 6, steel[4]); c.set(29, 6, kuro[2]); c.set(30, 6, kuro[0])
    c.set(28, 7, steel[4]); c.set(29, 7, kuro[2]); c.set(30, 7, kuro[0])
    c.set(28, 8, steel[3]); c.set(29, 8, kuro[1]); c.set(30, 8, kuro[0])
    # Front right leg (y=9..14)
    for y in range(9, 14):
        c.set(28, y, steel[3] if y < 12 else kuro[3])
        c.set(29, y, kuro[1] if y < 12 else kuro[0])
    c.set(27, 12, kuro[1]); c.set(27, 13, kuro[0])
    # Bolted right flange foot (y=14, x=27..29)
    c.set(27, 14, kuro[2]); c.set(28, 14, steel[3]); c.set(29, 14, kuro[0])

    return c.save("jp-ogv2-prop-bench.png")


# =============================================================================
# 6. jp-ogv2-prop-bike-rack.png (32x16, 2x1)
#    Japanese Sidewalk Steel Bicycle Rack Holding 2 Sleek Mamachari Bikes
# =============================================================================
def gen_bike_rack() -> Path:
    c = Canvas(32, 16)
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]
    teal, grn = R["teal"], R["green"]
    red, maple, yel, org = R["red"], R["maple"], R["yellow"], R["orange"]
    cedar, wood, cream = R["cedar"], R["wood"], R["cream"]

    # --- Ground Contact Shadow (bottom-right, y=12..15) ---
    for x in range(3, 30):
        c.shadow(x, 13, inner=(4 <= x <= 28))
    for x in range(5, 30):
        c.shadow(x, 14, inner=(6 <= x <= 27))
    # Rear tire cast shadows protruding cleanly at y=15
    for x in (9, 10, 11, 12, 23, 24, 25, 26, 27):
        c.shadow(x, 15, inner=(x in (10, 11, 24, 25)))

    # --- Galvanized-Steel Sidewalk Wheel-Slot Base Channel (x=2..29, y=10..12) ---
    c.hline(2, 29, 10, steel[5])   # sunlit 3/4 top edge of steel channel
    c.set(2, 10, cw[5]); c.set(29, 10, steel[3])
    c.hline(2, 29, 11, steel[3])   # channel recess
    c.hline(2, 29, 12, kuro[1])    # grounded bottom steel flange
    # Anchor bolt highlights along channel
    for ax in (3, 15, 28):
        c.set(ax, 11, cw[4])

    # --- 4 Galvanized-Steel Wheel Hoops along Rack (Slots at x=5..8, 12..15, 19..22, 25..28) ---
    # Slots 2 & 4 remain visible empty brushed-steel hoops so the rack structure reads unmistakably!
    for hx in (5, 12, 19, 25):
        c.hline(hx + 1, hx + 2, 6, cw[5])  # top of U-hoop
        c.set(hx, 7, steel[5]); c.set(hx + 3, 7, steel[3])
        c.vline(hx, 8, 10, steel[4])
        c.vline(hx + 3, 8, 10, kuro[2])

    # Helper to draw a sleek 3/4 parked Japanese mamachari commuter bicycle!
    def draw_mamachari(
        bx: int,
        frame_hi: RGBA,
        frame_mid: RGBA,
        frame_sh: RGBA,
        basket_is_rattan: bool,
        bag_col: RGBA | None,
        saddle_hi: RGBA,
        saddle_sh: RGBA,
    ) -> None:
        # 1) Front wheel locked into rack hoop (bx+1..bx+3, y=7..12)
        c.vline(bx + 1, 8, 11, kuro[1])
        c.vline(bx + 2, 8, 12, steel[5])  # bright spokes/rim
        c.set(bx + 2, 7, frame_hi)        # painted front fender!
        c.set(bx + 2, 12, kuro[0])        # front tire contact
        c.set(bx + 3, 9, kuro[1])
        c.set(bx + 3, 11, kuro[0])

        # 2) Curved 3/4 step-through mamachari frame & chainstay (bx+2..bx+7, y=5..11)
        c.set(bx + 3, 6, frame_hi)
        c.set(bx + 3, 7, frame_mid)
        c.set(bx + 4, 8, frame_hi)
        c.set(bx + 4, 9, frame_sh)
        c.set(bx + 5, 8, frame_mid)
        c.set(bx + 5, 9, steel[4])        # chain guard!
        c.set(bx + 6, 9, steel[3])
        c.set(bx + 5, 6, steel[5])        # chrome seatpost

        # 3) Rear wheel, painted fender & rear carrier rack (bx+5..bx+8, y=6..14)
        # Rear carrier rack (y=6..7)
        c.hline(bx + 6, bx + 8, 6, steel[5])
        c.set(bx + 8, 6, red[4])          # tiny red rear reflector!
        # Rear fender & wheel (3/4 angled toward viewer bottom-right, y=8..14)
        c.hline(bx + 6, bx + 7, 8, frame_hi)
        c.set(bx + 8, 9, frame_mid)
        c.vline(bx + 5, 9, 13, kuro[1])
        c.vline(bx + 6, 9, 14, steel[4])  # sunlit alloy rim & hub
        c.set(bx + 6, 9, kuro[1])
        c.set(bx + 6, 14, kuro[0])        # rear tire rubber bottom
        c.vline(bx + 7, 9, 14, steel[5])
        c.set(bx + 7, 11, cw[5])          # hub glint
        c.set(bx + 7, 14, kuro[0])
        c.vline(bx + 8, 10, 13, kuro[0])  # shaded rear tire tread

        # 4) Cushioned Saddle (bx+4..bx+6, y=4..5)
        c.hline(bx + 4, bx + 6, 4, saddle_hi)
        c.hline(bx + 4, bx + 6, 5, saddle_sh)

        # 5) Swept Chrome T-Handlebars & Grips (bx..bx+5, y=1..3)
        c.set(bx, 2, kuro[1])             # left rubber grip
        c.set(bx + 1, 1, cw[5])           # swept chrome bar left
        c.set(bx + 2, 2, white[6])        # stem top highlight
        c.set(bx + 3, 1, cw[5])           # swept chrome bar right
        c.set(bx + 4, 1, yel[4])          # tiny brass bike bell!
        c.set(bx + 5, 2, kuro[1])         # right rubber grip
        c.set(bx + 2, 3, steel[4])        # headtube stem

        # 6) Iconic Front Basket (bx..bx+4, y=3..7) + Dynamo Headlight!
        if basket_is_rattan:
            # Classic woven brown rattan front basket
            c.hline(bx, bx + 4, 3, cedar[5])
            for by in range(4, 7):
                for dx_b in range(5):
                    if dx_b == 0:
                        c.set(bx + dx_b, by, cedar[4])
                    elif dx_b == 4:
                        c.set(bx + dx_b, by, wood[1])
                    else:
                        c.set(bx + dx_b, by, cedar[4] if (dx_b + by) % 2 == 0 else wood[3])
            c.hline(bx + 1, bx + 3, 7, wood[1])
        else:
            # Crisp dark-steel / chrome wire mesh front basket
            c.hline(bx, bx + 4, 3, cw[5])
            for by in range(4, 7):
                for dx_b in range(5):
                    if dx_b == 0:
                        c.set(bx + dx_b, by, steel[4])
                    elif dx_b == 4:
                        c.set(bx + dx_b, by, kuro[1])
                    else:
                        c.set(bx + dx_b, by, steel[3] if (dx_b + by) % 2 == 0 else kuro[2])
            c.hline(bx + 1, bx + 3, 7, kuro[1])

        # Optional grocery/commuter parcel tucked inside front basket!
        if bag_col is not None:
            c.set(bx + 1, 3, bag_col)
            c.set(bx + 2, 3, white[6])
            c.set(bx + 2, 4, bag_col)

        # Tiny front dynamo headlight on right of basket (bx+4, y=6)
        c.set(bx + 4, 6, yel[5])

    # Bike 1 (Slot 1, x=4..12): Mint/Teal-Green Mamachari w/ wire basket & cream tote bag
    draw_mamachari(
        bx=4,
        frame_hi=teal[5],
        frame_mid=teal[3],
        frame_sh=grn[1],
        basket_is_rattan=False,
        bag_col=cream[5],
        saddle_hi=kuro[3],
        saddle_sh=kuro[1],
    )

    # Bike 2 (Slot 3, x=18..26): Classic Crimson Mamachari w/ brown rattan basket & leather saddle
    draw_mamachari(
        bx=18,
        frame_hi=red[4],
        frame_mid=red[3],
        frame_sh=maple[1],
        basket_is_rattan=True,
        bag_col=org[5],
        saddle_hi=cedar[5],
        saddle_sh=wood[2],
    )

    return c.save("jp-ogv2-prop-bike-rack.png")


def main() -> None:
    paths = [
        gen_arch_shotengai(),
        gen_arch_shotengai2(),
        gen_arch_centergai(),
        gen_barricade3(),
        gen_bench(),
        gen_bike_rack(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
