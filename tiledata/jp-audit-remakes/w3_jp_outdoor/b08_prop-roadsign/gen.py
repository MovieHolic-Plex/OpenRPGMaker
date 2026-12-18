#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor / b08_prop-roadsign.

Generates 6 Gold-standard 3/4 top-down RPG Japanese urban/shrine outdoor assets:
  1. jp-ogv2-prop-roadsign.png      (32x80,  2x5) - Cantilevered Japanese highway blue directional gantry sign
  2. jp-ogv2-prop-stairs-stone8.png (128x64, 8x4) - 8-tile carved shrine/hillside ashlar stone staircase
  3. jp-ogv2-prop-stairs-stone15.png(240x80, 15x5)- Grand 15-tile two-flight Japanese stone stairway w/ mid-landing
  4. jp-ogv2-prop-theatre-front8.png(128x48, 8x3) - Showa retro Tokyo cinema / live-house entrance marquee facade
  5. jp-ogv2-prop-vent-tower.png    (32x64,  2x4) - Street-level beveled concrete subway ventilation tower
  6. jp-ogv2-prop-viaduct6.png      (96x96,  6x6) - Tokyo JR Yamanote red-brick & concrete elevated railway viaduct arch

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pure black pixels).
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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shd: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Stamp a 1-bit pixel glyph with optional 1px bottom-right drop shadow."""
        if shd is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.set(x0 + dx + 1, y0 + dy + 1, shd)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set(x0 + dx, y0 + dy, fg)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-prop-roadsign.png (32x80, 2x5)
#    Cantilevered Japanese Highway/Avenue Blue Directional Gantry Roadsign Pole
# =============================================================================
def gen_roadsign() -> Path:
    c = Canvas(32, 80)
    steel, kuro = R["steel"], R["kuro"]
    conc, pav = R["concrete"], R["pavement"]
    blue, navy = R["blue"], R["navy"]
    white, cw = R["white"], R["coolwhite"]
    yel, red, grn, crm = R["yellow"], R["red"], R["green"], R["cream"]

    # --- 1) Ground Contact Shadow under Mast Plinth (bottom-right, y=75..79) ---
    for y in range(74, 79):
        for x in range(21, 32):
            if y == 78 and (x < 23 or x > 30):
                continue
            if y == 74 and x < 28:
                continue
            c.shadow(x, y, inner=(y <= 77 and x <= 30))

    # --- 2) Chamfered 3/4 Concrete Foundation Plinth & Steel Base Flange (y=70..76) ---
    # Concrete pier pad (x=20..29, y=72..76)
    c.hline(21, 28, 72, conc[6])          # sunlit 3/4 top bevel
    c.set(28, 72, conc[4])
    c.hline(20, 29, 73, conc[5])          # 3/4 concrete pad top
    c.set(20, 73, conc[3]); c.set(29, 73, conc[2])
    c.hline(20, 29, 74, conc[3])          # front concrete riser
    c.set(20, 74, conc[4]); c.set(29, 74, pav[1])
    c.hline(20, 29, 75, pav[2])
    c.set(29, 75, pav[0])
    c.hline(21, 28, 76, pav[0])           # dark stone/concrete base contour

    # Bolted galvanized steel base plate (x=21..28, y=70..72)
    c.hline(22, 27, 70, steel[5])
    c.hline(21, 28, 71, steel[4])
    c.set(21, 71, steel[2]); c.set(28, 71, steel[1])
    c.hline(22, 27, 72, steel[1])
    # 4 raised anchor hex bolts
    for bx in (22, 27):
        c.set(bx, 70, cw[5])
        c.set(bx, 71, steel[2])

    # --- 3) Tall Cylindrical Galvanized Steel Gantry Mast (x=23..27, y=5..70) ---
    for y in range(6, 70):
        c.set(23, y, steel[1])                              # left contour
        c.set(24, y, cw[5] if y < 38 else steel[6])         # crisp sunlit vertical highlight
        c.set(25, y, steel[4])                              # cylindrical mid-body
        c.set(26, y, steel[2])                              # cylinder core shadow
        c.set(27, y, steel[0])                              # dark steel right contour

    # Domed top finial cap on mast (x=23..27, y=4..6)
    c.hline(24, 26, 4, steel[2])
    c.set(24, 4, steel[5])
    c.hline(23, 27, 5, steel[4])
    c.set(23, 5, steel[5]); c.set(24, 5, cw[5]); c.set(27, 5, steel[1])

    # Structural weld rings along mast
    for ry in (20, 38, 48):
        c.set(23, ry, steel[2]); c.set(24, ry, steel[5]); c.set(25, ry, steel[3])
        c.set(26, ry, steel[1]); c.set(27, ry, kuro[0])

    # High-visibility yellow/dark-steel safety collar sleeve near base (y=62..68)
    for y in range(62, 69):
        for x in range(23, 28):
            stripe = ((x + y) % 4) < 2
            if x == 23:
                c.set(x, y, yel[2] if stripe else kuro[1])
            elif x == 24:
                c.set(x, y, yel[5] if stripe else kuro[3])
            elif x == 25:
                c.set(x, y, yel[4] if stripe else kuro[2])
            elif x == 26:
                c.set(x, y, yel[2] if stripe else kuro[1])
            else:
                c.set(x, y, yel[1] if stripe else kuro[0])

    # Raised 3/4 Electrical Maintenance Box on mast (x=22..27, y=51..58)
    c.hline(22, 26, 51, steel[6])         # 3/4 box top plane
    c.set(27, 51, steel[2])
    for y in range(52, 58):
        c.set(22, y, steel[2])
        c.set(23, y, steel[5] if y < 56 else steel[4])
        c.set(24, y, steel[4])
        c.set(25, y, steel[3])
        c.set(26, y, steel[1])            # 3/4 box right side
        c.set(27, y, kuro[0])
    c.hline(22, 26, 58, steel[0])
    # Tiny high-voltage yellow/red warning decal on maintenance box
    c.set(24, 54, yel[5]); c.set(25, 54, yel[4])
    c.set(24, 55, red[4]); c.set(25, 55, steel[2])

    # --- 4) Cantilevered Twin Steel Gantry Arms & Mast Saddle Clamps ---
    # Heavy bolted saddle collars gripping mast at y=11..14 and y=27..30 (x=21..28)
    for cy in (11, 27):
        c.hline(21, 28, cy, steel[5])
        c.set(28, cy, steel[2])
        c.hline(21, 28, cy + 1, steel[4])
        c.set(24, cy + 1, cw[5]); c.set(28, cy + 1, steel[1])
        c.hline(21, 28, cy + 2, steel[2])
        c.set(28, cy + 2, steel[0])
        c.hline(22, 27, cy + 3, kuro[0])
        # Diagonal triangular steel gusset web under each cantilever arm (x=21..23)
        c.set(22, cy + 4, steel[3]); c.set(23, cy + 4, steel[2])
        c.set(23, cy + 5, steel[1])

    # --- 5) 3/4 Overhead Sign Housing Roof & External Gooseneck Floodlights (y=2..8) ---
    # Rear gantry top channel + 3/4 top aluminum bezel of signboard (x=1..22, y=6..7)
    c.hline(2, 21, 6, steel[2])
    c.hline(2, 21, 7, cw[5])              # sunlit 3/4 top edge of aluminum sign box
    c.set(1, 7, steel[4]); c.set(22, 7, steel[3])

    # Twin overhead gooseneck floodlight hoods (x=5..9 and x=14..18, y=2..6)
    for lx in (5, 14):
        # Bracket neck back to sign top
        c.set(lx + 2, 5, steel[3]); c.set(lx + 2, 6, steel[1])
        # Sleek 3/4 angled metal lamp hood (y=2..4)
        c.hline(lx + 1, lx + 3, 2, steel[6])
        c.hline(lx, lx + 4, 3, steel[4])
        c.set(lx, 3, cw[5]); c.set(lx + 4, 3, steel[1])
        # Warm glowing downward floodlight aperture at y=4
        c.set(lx, 4, steel[1])
        c.set(lx + 1, 4, crm[6]); c.set(lx + 2, 4, yel[5]); c.set(lx + 3, 4, crm[5])
        c.set(lx + 4, 4, steel[0])

    # --- 6) Deep Japanese-Highway Blue Overhead Signboard (x=1..22, y=8..35) ---
    # 3/4 right-side metal box thickness at x=22 & bottom housing lip at y=35
    c.vline(22, 8, 34, steel[2])
    c.vline(23, 9, 34, kuro[0])
    c.hline(2, 22, 35, kuro[0])

    # Outer sign perimeter (x=1..21, y=8..34)
    for y in range(8, 35):
        for x in range(1, 22):
            if (x in (1, 21)) and (y in (8, 34)):
                continue
            if y == 8:
                c.set(x, y, blue[0])
            elif y == 34 or x == 21:
                c.set(x, y, navy[0])
            elif x == 1:
                c.set(x, y, blue[1])
            elif y == 9 or x == 2:
                # Crisp white inner reflective highway border (top/left brighter)
                c.set(x, y, white[6])
            elif y == 33 or x == 20:
                c.set(x, y, cw[4])
            else:
                # Authentic MLIT highway blue enameled background with subtle 3/4 sheen
                if x + y < 22:
                    col = blue[3]
                elif x + y > 43:
                    col = blue[1]
                else:
                    col = blue[2]
                c.set(x, y, col)
    # Round off inner white border corners nicely
    for cx_b, cy_b in [(2, 9), (20, 9), (2, 33), (20, 33)]:
        c.set(cx_b, cy_b, blue[2])
    c.set(3, 10, white[5]); c.set(19, 10, cw[4])
    c.set(3, 32, cw[4]); c.set(19, 32, cw[3])

    # --- Signboard Crisp White Directional Arrows & Route Shield Badges ---
    # A) Main central vertical through-arrow (shaft x=11..12, y=14..31; head y=11..13)
    c.vline(13, 14, 31, navy[0])          # crisp 1px dark blue relief shadow
    c.vline(11, 14, 31, white[6])
    c.vline(12, 14, 31, cw[5])
    # Upward arrowhead (y=11..13, x=9..14)
    c.hline(11, 12, 11, white[6])
    c.hline(10, 13, 12, white[6])
    c.hline(9, 14, 13, white[6])
    c.set(14, 13, cw[4]); c.set(15, 13, navy[0])

    # B) Left-branching avenue arrow (branch at y=22..23, x=4..10)
    c.hline(5, 10, 24, navy[0])
    c.hline(5, 10, 22, white[6])
    c.hline(5, 10, 23, cw[5])
    # Left arrowhead (x=4..6, y=20..25 -> crisp 4px/6px pointer)
    c.vline(6, 20, 25, white[6])
    c.vline(5, 21, 24, white[6])
    c.vline(4, 22, 23, white[6])

    # C) Right-branching avenue arrow (branch at y=17..18, x=13..18)
    c.hline(13, 18, 19, navy[0])
    c.hline(13, 18, 17, white[6])
    c.hline(13, 18, 18, cw[5])
    # Right arrowhead (x=17..19, y=15..20)
    c.vline(17, 15, 20, white[6])
    c.vline(18, 16, 19, white[6])
    c.vline(19, 17, 18, cw[5])

    # D) Top-left Japanese National Highway "Onigiri" Route Shield (x=4..8, y=11..15)
    c.hline(4, 8, 11, white[6])
    c.hline(4, 8, 12, white[6])
    c.hline(4, 8, 13, white[6])
    c.hline(5, 7, 14, white[6])
    c.set(6, 15, cw[5])
    # Blue/red route core inside shield
    c.hline(5, 7, 12, red[3])
    c.set(5, 13, blue[2]); c.set(6, 13, white[6]); c.set(7, 13, blue[2])
    # Destination pixel kanji strokes below left shield (x=4..9, y=17..19)
    c.hline(4, 8, 17, white[6]); c.set(6, 17, blue[2])
    c.hline(4, 9, 19, cw[4]); c.set(7, 19, blue[2])

    # E) Bottom-right Expressway / Bypass Green Route Badge (x=15..19, y=23..26)
    c.rect(15, 23, 19, 26, white[6])
    c.rect(16, 24, 18, 25, grn[3])
    c.set(17, 24, white[6])               # route number highlight
    # Destination pixel kanji strokes below right badge (x=14..19, y=28..30)
    c.hline(14, 19, 28, white[6]); c.set(16, 28, blue[1])
    c.hline(15, 19, 30, cw[4]); c.set(17, 30, blue[1])

    # Destination pixel label at bottom-left (x=4..9, y=28..30)
    c.hline(4, 9, 28, white[6]); c.set(7, 28, blue[2])
    c.hline(5, 8, 30, cw[4])

    # --- 7) Suspended White Street-Name Auxiliary Plate (補助標識, x=5..18, y=37..42) ---
    # Twin steel hanger clips at y=35..36
    for hx in (8, 15):
        c.set(hx, 35, steel[4]); c.set(hx, 36, steel[3])
        c.set(hx + 1, 36, kuro[0])
    c.rect(5, 37, 18, 41, white[6])
    c.hline(5, 18, 37, cw[3])
    c.hline(5, 18, 41, cw[3])
    c.vline(18, 37, 41, steel[2])
    c.vline(19, 38, 42, kuro[0])
    c.hline(6, 18, 42, kuro[0])
    # Crisp blue pixel street-name text bar inside sub-plate
    for x in range(7, 17):
        if x not in (10, 13):
            c.set(x, 39, blue[2])
    c.hline(8, 15, 40, cw[4])

    return c.save("jp-ogv2-prop-roadsign.png")


# =============================================================================
# Helper: Shared Ashlar Granite & Shrine Moss Primitives for Stone Staircases
# =============================================================================
def _paint_moss_cluster(c: Canvas, cx: int, cy: int, size: int = 2) -> None:
    moss, fol = R["moss"], R["foliage"]
    c.set(cx, cy, moss[3])
    c.set(cx + 1, cy, moss[2])
    if size >= 2:
        c.set(cx - 1, cy, moss[4])
        c.set(cx, cy + 1, fol[2])
    if size >= 3:
        c.set(cx + 1, cy - 1, moss[4])
        c.set(cx + 2, cy, moss[1])
        c.set(cx - 1, cy + 1, moss[2])


def _draw_newel_pillar(
    c: Canvas,
    x0: int,
    x1: int,
    y_cap: int,
    y_bot: int,
    lit_left: bool = True,
) -> None:
    """Draw a chunky 3/4 carved Japanese granite newel pillar (Oyabashira) with beveled cap."""
    stone, flag, pav, crm, moss = R["stone"], R["flagstone"], R["pavement"], R["cream"], R["moss"]
    w = x1 - x0 + 1
    mid_x = x0 + w // 2

    # 1) Pyramidal / chamfered 3/4 stone cap (Kasa-ishi, 7px tall: y_cap .. y_cap+6)
    c.hline(x0 + 2, x1 - 2, y_cap, stone[2])
    c.hline(x0 + 1, x1 - 1, y_cap + 1, stone[6] if lit_left else stone[5])
    c.set(x0 + 1, y_cap + 1, stone[3]); c.set(x1 - 1, y_cap + 1, stone[2])
    for dy in range(2, 5):
        yy = y_cap + dy
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, yy, stone[2])
            elif x == x1:
                c.set(x, yy, stone[0])
            elif x < mid_x:
                c.set(x, yy, crm[5] if dy == 2 else stone[6])
            elif x < x1 - 2:
                c.set(x, yy, stone[5] if dy <= 3 else stone[4])
            else:
                c.set(x, yy, stone[3])
    # Projecting cap cornice lip (y_cap+5) + under-cap drip shadow (y_cap+6)
    c.hline(x0, x1, y_cap + 5, stone[6])
    c.set(x0, y_cap + 5, stone[3]); c.set(x1 - 1, y_cap + 5, stone[4]); c.set(x1, y_cap + 5, stone[1])
    c.hline(x0, x1, y_cap + 6, stone[0])

    # 2) Carved vertical granite shaft with recessed shrine panel (y_cap+7 .. y_bot-4)
    for y in range(y_cap + 7, y_bot - 3):
        for x in range(x0 + 1, x1):
            if x == x0 + 1:
                c.set(x, y, stone[2])
            elif x == x1 - 1:
                c.set(x, y, stone[0])
            elif x == x1 - 2:
                # 3/4 receding right side of pillar
                c.set(x, y, pav[2] if (y % 4 != 0) else pav[1])
            elif x0 + 4 <= x <= x1 - 5 and (y_cap + 9) <= y <= (y_bot - 6):
                # Recessed carved tablet face
                if y == y_cap + 9 or x == x0 + 4:
                    c.set(x, y, stone[1])
                elif y == y_bot - 6 or x == x1 - 5:
                    c.set(x, y, stone[4])
                else:
                    c.set(x, y, flag[2] if ((x + y) % 3 != 0) else stone[2])
            else:
                # Sunlit front-left granite stiles
                c.set(x, y, stone[5] if x < mid_x else stone[4])

    # 3) Wider chamfered granite plinth base (y_bot-3 .. y_bot)
    c.hline(x0, x1, y_bot - 3, stone[5])
    c.set(x0, y_bot - 3, stone[3]); c.set(x1, y_bot - 3, stone[1])
    for y in range(y_bot - 2, y_bot):
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, stone[1])
            elif x == x1:
                c.set(x, y, stone[0])
            elif x >= x1 - 2:
                c.set(x, y, pav[1])
            else:
                c.set(x, y, pav[3] if x < mid_x else pav[2])
    c.hline(x0, x1, y_bot, stone[0])
    # Damp shrine moss flecks at pillar foot
    c.set(x0 + 2, y_bot - 1, moss[2]); c.set(x0 + 3, y_bot - 1, moss[3])
    c.set(x1 - 3, y_bot - 1, moss[1])


# =============================================================================
# 2. jp-ogv2-prop-stairs-stone8.png (128x64, 8x4)
#    Wide 8-Tile Japanese Shrine/Hillside Carved Ashlar Stone Staircase
# =============================================================================
def gen_stairs_stone8() -> Path:
    c = Canvas(128, 64)
    stone, flag, conc, pav = R["stone"], R["flagstone"], R["concrete"], R["pavement"]
    crm, steel, cw, kuro = R["cream"], R["steel"], R["coolwhite"], R["kuro"]
    moss = R["moss"]

    # --- 1) Ground Contact Shadow (bottom threshold & right balustrade side) ---
    for y in range(60, 64):
        for x in range(2, 128):
            if y == 63 and x < 4:
                continue
            c.shadow(x, y, inner=(y <= 62 and x <= 126))
    for y in range(6, 63):
        c.shadow(126, y, inner=True)
        if y >= 10:
            c.shadow(127, y, inner=False)

    # --- 2) 8 Carved 3/4 Ashlar Granite Steps (x=14..112, y=0..60) ---
    # 8 steps: 4 steps of 8px + 4 steps of 7px = 60px total (y=0..59) + bottom lip y=60!
    step_heights = [8, 8, 7, 8, 7, 8, 7, 7]
    joint_offsets = [0, 9, 4, 13, 2, 11, 6, 14]
    cur_y = 0
    step_bands: list[tuple[int, int, int]] = []  # (y_tread0, y_nosing, y_riser_end)

    for s_idx, sh in enumerate(step_heights):
        riser_h = 3
        tread_h = sh - riser_h  # 4 or 5 px sunlit horizontal tread!
        yt0 = cur_y
        ynose = cur_y + tread_h - 1
        yr1 = cur_y + sh - 1
        step_bands.append((yt0, ynose, yr1))
        j_off = joint_offsets[s_idx]

        # Paint 3/4 Horizontal Granite Tread (yt0 .. ynose)
        for y in range(yt0, ynose + 1):
            for x in range(14, 113):
                block_id = (x + j_off) // 17
                is_joint = ((x + j_off) % 17 == 0) and (18 <= x <= 108)
                after_joint = ((x + j_off) % 17 == 1) and (19 <= x <= 109)
                # Subtle worn central footpath (x=34..58 and x=69..94) vs mossy edges
                in_walk = (32 <= x <= 58) or (69 <= x <= 95)
                in_left_cheek_shd = x <= (19 + (y - yt0) // 2)

                if y == yt0 and s_idx > 0:
                    # Subtle ambient occlusion crease at back of tread under upper riser
                    col = pav[2] if in_left_cheek_shd else (stone[3] if not is_joint else stone[2])
                elif y == ynose:
                    # Crisp sunlit chiseled granite step nosing!
                    if in_left_cheek_shd:
                        col = stone[4]
                    elif is_joint:
                        col = stone[3]
                    elif ((x * 7 + s_idx * 13) % 29 == 0):
                        col = stone[4]  # natural chiseled wear notch
                    elif in_walk and x < 86:
                        col = crm[5] if (block_id % 2 == 0) else stone[6]
                    else:
                        col = stone[6] if x < 92 else stone[5]
                else:
                    # Ashlar tread surface with block-to-block granite variation
                    if in_left_cheek_shd:
                        col = pav[2] if is_joint else (stone[3] if block_id % 2 == 0 else flag[2])
                    elif is_joint:
                        col = stone[3] if y < ynose - 1 else flag[2]
                    elif after_joint:
                        col = stone[6] if x < 85 else stone[5]
                    else:
                        bvar = (block_id + s_idx) % 3
                        if in_walk:
                            base = stone[5] if bvar != 1 else conc[5]
                            if (x + y * 3 + s_idx) % 11 == 0:
                                base = stone[6] if x < 80 else flag[4]
                        else:
                            base = flag[4] if bvar == 0 else (stone[4] if x > 96 else stone[5])
                            if (x * 3 + y + s_idx) % 9 == 0:
                                base = flag[3]
                        col = base
                c.set(x, y, col)

        # Paint Shaded Vertical Carved Granite Riser (ynose+1 .. yr1, 3px tall)
        for ry_i, y in enumerate(range(ynose + 1, yr1 + 1)):
            for x in range(14, 113):
                is_joint = ((x + j_off) % 17 == 0) and (18 <= x <= 108)
                in_left_cheek_shd = x <= 20
                if ry_i == 2:
                    # Deep step-bottom shadow crease (material-tinted dark stone)
                    col = stone[0] if (in_left_cheek_shd or is_joint or x > 92) else pav[1]
                elif ry_i == 0:
                    if in_left_cheek_shd or is_joint:
                        col = stone[1]
                    else:
                        col = stone[3] if x < 55 else (stone[2] if x < 95 else pav[2])
                else:
                    if in_left_cheek_shd or is_joint:
                        col = stone[0]
                    else:
                        col = stone[2] if x < 60 else pav[1]
                c.set(x, y, col)

        cur_y += sh

    # Bottom landing stone threshold strip at y=60
    c.hline(14, 112, 60, stone[0])

    # --- 3) Shrine Moss Flecks in Step Joints & Shaded Balustrade Corners ---
    moss_spots_8 = [
        (17, 4, 2), (21, 11, 2), (18, 19, 3), (23, 27, 2), (17, 35, 3), (20, 42, 2), (18, 50, 3), (22, 56, 2),
        (108, 5, 2), (106, 14, 2), (109, 22, 3), (105, 30, 2), (108, 38, 3), (106, 46, 2), (107, 54, 3),
        (35, 12, 1), (52, 27, 1), (86, 19, 2), (79, 42, 1), (44, 49, 1), (93, 56, 2),
    ]
    for mx, my, msz in moss_spots_8:
        _paint_moss_cluster(c, mx, my, msz)

    # --- 4) Chunky Carved Stone Side Balustrades (Left x=1..15, Right x=111..125) ---
    for side_x0, side_x1, is_left in [(1, 15, True), (111, 125, False)]:
        # Sunlit inner vertical granite cheek wall on right balustrade (x=109..111)
        if not is_left:
            for y in range(2, 59):
                c.set(109, y, stone[3] if y % 8 == 7 else stone[5])
                c.set(110, y, stone[2] if y % 8 == 7 else stone[4])

        # Upper Newel Post (y=0..13)
        _draw_newel_pillar(c, side_x0, side_x1, 0, 14, lit_left=True)

        # 3 Stepped 3/4 Sloped Granite Coping Tiers (y=11..43)
        tiers = [(11, 22), (21, 33), (31, 43)]
        for t_idx, (ty0, ty1) in enumerate(tiers):
            # 3/4 Sunlit Flat/Sloped Coping Cap (top 6px of tier)
            for y in range(ty0, ty0 + 6):
                for x in range(side_x0 + 1, side_x1):
                    if x == side_x0 + 1:
                        c.set(x, y, stone[2])
                    elif x == side_x1 - 1:
                        c.set(x, y, stone[0])
                    elif y == ty0:
                        c.set(x, y, stone[3])
                    elif y == ty0 + 5:
                        c.set(x, y, crm[5] if x < side_x0 + 9 else stone[5])
                    else:
                        c.set(x, y, stone[6] if x < side_x0 + 7 else (stone[5] if x < side_x1 - 3 else stone[4]))
            # Ashlar cheek side/front riser below coping (ty0+6 .. ty1)
            for y in range(ty0 + 6, ty1 + 1):
                for x in range(side_x0 + 1, side_x1):
                    if x == side_x0 + 1:
                        c.set(x, y, stone[2])
                    elif x == side_x1 - 1:
                        c.set(x, y, stone[0])
                    elif y == ty0 + 6:
                        c.set(x, y, stone[1])
                    elif x >= side_x1 - 3:
                        c.set(x, y, pav[2] if y % 4 != 0 else pav[1])
                    else:
                        c.set(x, y, stone[4] if ((x + t_idx * 5) % 8 != 0) else stone[3])
            # Moss fleck on stepped coping joint
            c.set(side_x0 + 3, ty0 + 4, moss[3])
            c.set(side_x1 - 4, ty0 + 4, moss[2])

        # Grand Bottom Carved Newel Pillar (Oyabashira, y=38..61)
        _draw_newel_pillar(c, side_x0, side_x1, 38, 61, lit_left=True)

    # --- 5) Center Brushed-Steel Double Pipe Handrail (x=61..66, y=1..59) ---
    # Cast shadow of handrail & stanchions onto granite steps (x=65..68, y=5..59)
    for y in range(5, 59):
        for sx in (66, 67):
            cur = c.get(sx, y)
            if cur in (stone[6], crm[5], stone[5], conc[5], flag[4]):
                c.set(sx, y, stone[3])
            elif cur in (stone[4], stone[3]):
                c.set(sx, y, pav[1])

    # 3 vertical steel stanchion posts anchored into stone sockets (top, mid, bottom)
    for py0, py1 in [(3, 15), (23, 36), (44, 58)]:
        # Bolted base flange on stone tread
        c.hline(61, 65, py1, steel[1])
        c.hline(62, 64, py1 - 1, steel[4])
        c.set(62, py1 - 1, cw[5])
        for y in range(py0, py1 - 1):
            c.set(62, y, steel[2])
            c.set(63, y, steel[5])
            c.set(64, y, kuro[1])

    # Lower parallel safety pipe rail (x=62..64, y=7..51)
    for y in range(7, 51):
        c.set(62, y, steel[4])
        c.set(63, y, steel[3])
        c.set(64, y, steel[1])

    # Main upper 3/4 continuous brushed-steel handrail (x=62..64, y=1..48) + gooseneck return (y=46..53)
    for y in range(1, 49):
        c.set(61, y, steel[2])
        c.set(62, y, cw[5] if y % 5 != 0 else steel[6])  # bright metallic top highlight
        c.set(63, y, steel[5])
        c.set(64, y, steel[1])
    # Rounded front gooseneck terminal bend (y=47..53, x=61..65)
    c.hline(62, 64, 47, cw[5])
    c.set(61, 48, steel[4]); c.set(62, 48, cw[5]); c.set(63, 48, steel[5]); c.set(64, 48, steel[2]); c.set(65, 48, kuro[1])
    c.set(61, 49, steel[3]); c.set(62, 49, steel[6]); c.set(64, 49, steel[3]); c.set(65, 49, kuro[1])
    c.set(61, 50, steel[2]); c.set(62, 50, steel[5]); c.set(64, 50, steel[4]); c.set(65, 50, kuro[1])
    c.hline(62, 64, 51, steel[3]); c.set(65, 51, kuro[1])
    c.hline(62, 64, 52, steel[1])

    return c.save("jp-ogv2-prop-stairs-stone8.png")


# =============================================================================
# 3. jp-ogv2-prop-stairs-stone15.png (240x80, 15x5)
#    Grand 15-Tile Japanese Shrine/Park Stone Stairway w/ Mid-Landing & Bronze Rail
# =============================================================================
def gen_stairs_stone15() -> Path:
    c = Canvas(240, 80)
    stone, flag, conc, pav = R["stone"], R["flagstone"], R["concrete"], R["pavement"]
    crm, cha, wood, dw, yel, kuro = R["cream"], R["cha"], R["wood"], R["darkwood"], R["yellow"], R["kuro"]
    moss = R["moss"]

    # --- 1) Ground Contact Shadow (bottom threshold y=76..79 & right wall x=238..239) ---
    for y in range(76, 80):
        for x in range(2, 240):
            if y == 79 and x < 5:
                continue
            c.shadow(x, y, inner=(y <= 78 and x <= 238))
    for y in range(6, 79):
        c.shadow(238, y, inner=True)
        if y >= 10:
            c.shadow(239, y, inner=False)

    # Helper to paint one grand carved granite step across x=19..219
    def paint_grand_step(yt0: int, tread_h: int, riser_h: int, j_off: int, seed: int) -> None:
        ynose = yt0 + tread_h - 1
        yr1 = ynose + riser_h
        for y in range(yt0, ynose + 1):
            for x in range(19, 220):
                block_id = (x + j_off) // 22
                is_joint = ((x + j_off) % 22 == 0) and (24 <= x <= 214)
                after_joint = ((x + j_off) % 22 == 1) and (25 <= x <= 215)
                in_left_shd = x <= (25 + (y - yt0) // 2)
                in_walk = (42 <= x <= 106) or (132 <= x <= 196)

                if y == yt0 and yt0 > 0:
                    col = pav[2] if in_left_shd else (stone[2] if is_joint else stone[3])
                elif y == ynose:
                    if in_left_shd:
                        col = stone[4]
                    elif is_joint:
                        col = stone[3]
                    elif ((x * 11 + seed * 17) % 27 == 0):
                        col = stone[4]  # mossy/chipped step edge wear
                    elif ((x * 5 + seed * 23) % 41 == 0) and not in_walk:
                        col = moss[3]
                    elif in_walk and x < 175:
                        col = crm[5] if (block_id % 2 == 0) else stone[6]
                    else:
                        col = stone[6] if x < 185 else stone[5]
                else:
                    if in_left_shd:
                        col = pav[2] if is_joint else (stone[3] if block_id % 2 == 0 else flag[2])
                    elif is_joint:
                        col = stone[3] if y < ynose - 1 else flag[2]
                    elif after_joint:
                        col = stone[6] if x < 175 else stone[5]
                    else:
                        bvar = (block_id + seed) % 3
                        if in_walk:
                            base = stone[5] if bvar != 1 else conc[5]
                            if (x + y * 3 + seed) % 13 == 0:
                                base = stone[6] if x < 160 else flag[4]
                        else:
                            base = flag[4] if bvar == 0 else (stone[4] if x > 195 else stone[5])
                            if (x * 3 + y + seed) % 10 == 0:
                                base = flag[3]
                        col = base
                c.set(x, y, col)

        for ry_i, y in enumerate(range(ynose + 1, yr1 + 1)):
            for x in range(19, 220):
                is_joint = ((x + j_off) % 22 == 0) and (24 <= x <= 214)
                in_left_shd = x <= 26
                if ry_i == riser_h - 1:
                    col = stone[0] if (in_left_shd or is_joint or x > 185) else pav[1]
                elif ry_i == 0:
                    if in_left_shd or is_joint:
                        col = stone[1]
                    else:
                        col = stone[3] if x < 120 else (stone[2] if x < 190 else pav[2])
                else:
                    if in_left_shd or is_joint:
                        col = stone[0]
                    else:
                        col = stone[2] if x < 130 else pav[1]
                c.set(x, y, col)

    # --- 2) Upper Flight (4 grand steps: y=0..31, 8px each = 5px tread + 3px riser) ---
    for i, off in enumerate([0, 11, 5, 16]):
        paint_grand_step(i * 8, 5, 3, off, seed=i)

    # --- 3) Monumental Mid-Stair Flagstone Landing (踊り場, y=32..46, 15px total) ---
    # Landing deck y=32..43 (2 courses of large weathered flagstones: y=32..37 & y=38..43) + 3px riser y=44..46!
    for y in range(32, 44):
        course = 0 if y < 38 else 1
        j_off = 7 if course == 0 else 20
        for x in range(19, 220):
            in_left_shd = x <= 27
            slab_id = (x + j_off) // 28
            is_vjoint = ((x + j_off) % 28 == 0) and (24 <= x <= 214)
            is_hjoint = (y == 38)
            in_walk = (42 <= x <= 106) or (132 <= x <= 196)

            if y == 32:
                # Subtle drainage gutter / step crease behind landing
                col = pav[1] if in_left_shd else stone[2]
            elif y == 43:
                # Bold chiseled landing front nosing
                if in_left_shd:
                    col = stone[4]
                elif is_vjoint:
                    col = stone[3]
                elif ((x * 9 + 5) % 31 == 0) and not in_walk:
                    col = moss[3]
                else:
                    col = crm[5] if (in_walk and x < 175) else (stone[6] if x < 190 else stone[5])
            elif is_hjoint or is_vjoint:
                col = pav[2] if in_left_shd else stone[3]
            elif in_left_shd:
                col = stone[3] if (slab_id % 2 == 0) else flag[2]
            else:
                svar = (slab_id + course) % 3
                if in_walk:
                    col = stone[5] if svar == 0 else (conc[5] if svar == 1 else flag[4])
                    if (x == 1 + ((slab_id * 28 - j_off) % 28)) or ((x + y * 5) % 17 == 0 and x < 170):
                        col = stone[6]
                else:
                    col = flag[4] if svar != 2 else stone[4]
                    if (x * 3 + y) % 13 == 0:
                        col = flag[3]
            c.set(x, y, col)

    # Landing front riser (y=44..46)
    for ry_i, y in enumerate((44, 45, 46)):
        for x in range(19, 220):
            is_vjoint = ((x + 20) % 28 == 0) and (24 <= x <= 214)
            in_left_shd = x <= 27
            if ry_i == 2:
                c.set(x, y, stone[0] if (in_left_shd or is_vjoint or x > 185) else pav[1])
            elif ry_i == 0:
                c.set(x, y, stone[1] if (in_left_shd or is_vjoint) else (stone[3] if x < 140 else stone[2]))
            else:
                c.set(x, y, stone[0] if (in_left_shd or is_vjoint) else (stone[2] if x < 140 else pav[1]))

    # --- 4) Lower Flight (4 grand steps: y=47..76 -> 8, 7, 8, 7 = 30px) ---
    low_y = 47
    for i, (th, off) in enumerate([(5, 3), (4, 15), (5, 9), (4, 19)]):
        paint_grand_step(low_y, th, 3, off, seed=10 + i)
        low_y += th + 3
    c.hline(19, 219, 76, stone[0])

    # --- 5) Rich Shrine Moss Cushions & Step Edge Weathering ---
    moss_spots_15 = [
        (22, 4, 2), (25, 13, 3), (21, 21, 2), (24, 29, 3),
        (22, 35, 3), (29, 38, 2), (23, 42, 3),  # mid-landing left corner moss
        (21, 50, 2), (25, 58, 3), (22, 66, 3), (26, 73, 2),
        (214, 5, 2), (212, 14, 3), (215, 22, 2), (211, 30, 2),
        (213, 35, 3), (208, 39, 2), (214, 42, 3),  # mid-landing right corner moss
        (213, 51, 2), (210, 59, 3), (214, 67, 3), (211, 74, 2),
        # Scattered subtle joint moss across wide steps & landing
        (56, 12, 1), (88, 28, 2), (64, 38, 2), (109, 37, 2), (130, 38, 2),
        (168, 20, 1), (182, 38, 2), (74, 59, 1), (156, 66, 2), (96, 73, 1),
    ]
    for mx, my, msz in moss_spots_15:
        _paint_moss_cluster(c, mx, my, msz)

    # --- 6) Monumental Side Stone Retaining Walls (Left x=1..20, Right x=218..237) ---
    for side_x0, side_x1, is_left in [(1, 20, True), (218, 237, False)]:
        # Sunlit inner granite cheek wall on the right retaining wall (x=215..218)
        if not is_left:
            for y in range(2, 75):
                c.set(216, y, stone[3] if y % 8 == 7 else stone[5])
                c.set(217, y, stone[2] if y % 8 == 7 else stone[4])

        # Upper Terrace Corner Pier (y=0..16)
        _draw_newel_pillar(c, side_x0, side_x1, 0, 16, lit_left=True)

        # Upper Raked Ashlar Coping Section (y=13..28) + Lower Raked Coping Section (y=41..55)
        for ty0, ty1 in [(13, 28), (41, 55)]:
            for y in range(ty0, ty0 + 7):
                for x in range(side_x0 + 1, side_x1):
                    if x == side_x0 + 1:
                        c.set(x, y, stone[2])
                    elif x == side_x1 - 1:
                        c.set(x, y, stone[0])
                    elif y == ty0:
                        c.set(x, y, stone[3])
                    elif y == ty0 + 6:
                        c.set(x, y, crm[5] if x < side_x0 + 12 else stone[5])
                    else:
                        is_j = ((x - side_x0) == 10)
                        c.set(x, y, stone[3] if is_j else (stone[6] if x < side_x0 + 10 else stone[5]))
            # Coursed ashlar masonry body under coping
            for y in range(ty0 + 7, ty1 + 1):
                course = (y - ty0) // 4
                for x in range(side_x0 + 1, side_x1):
                    if x == side_x0 + 1:
                        c.set(x, y, stone[2])
                    elif x == side_x1 - 1:
                        c.set(x, y, stone[0])
                    elif (y - ty0) % 4 == 3:
                        c.set(x, y, stone[1])
                    elif ((x + course * 6) % 9 == 0):
                        c.set(x, y, stone[2])
                    elif x >= side_x1 - 3:
                        c.set(x, y, pav[2])
                    else:
                        c.set(x, y, stone[4] if x < side_x0 + 12 else flag[3])
            _paint_moss_cluster(c, side_x0 + 4, ty0 + 5, 2)

        # Mid-Landing Square Carved Pedestal Pier (y=25..45)
        _draw_newel_pillar(c, side_x0, side_x1, 25, 45, lit_left=True)

        # Grand Street-Level Carved Newel Pillar (Oyabashira, y=51..77)
        _draw_newel_pillar(c, side_x0, side_x1, 51, 77, lit_left=True)

    # --- 7) Center Burnished-Bronze & Dark-Steel Grand Handrail (x=117..122, y=1..74) ---
    # Cast shadow of center rail onto steps & mid-landing (x=123..126, y=5..74)
    for y in range(5, 75):
        for sx in (123, 124, 125):
            cur = c.get(sx, y)
            if cur in (stone[6], crm[5], stone[5], conc[5], flag[4]):
                c.set(sx, y, stone[3])
            elif cur in (stone[4], stone[3]):
                c.set(sx, y, pav[1])

    # 4 heavy bronze/dark-steel stanchion posts (upper-top, upper-landing, lower-landing, bottom)
    for py0, py1 in [(3, 15), (26, 39), (40, 53), (61, 74)]:
        c.hline(117, 122, py1, kuro[1])
        c.hline(118, 121, py1 - 1, cha[4])
        c.set(118, py1 - 1, yel[4])
        for y in range(py0, py1 - 1):
            c.set(118, y, dw[2])
            c.set(119, y, cha[5])
            c.set(120, y, wood[3])
            c.set(121, y, dw[0])

    # Lower bronze mid-rail (y=7..67)
    for y in range(7, 68):
        c.set(118, y, cha[4])
        c.set(119, y, wood[4])
        c.set(120, y, dw[1])

    # Main burnished-bronze top handrail (x=117..121, y=1..65) with ornamental landing & bottom scroll
    for y in range(1, 66):
        c.set(117, y, dw[2])
        # Flatter bright specular sheen across mid-landing (y=28..41)
        if 28 <= y <= 41:
            c.set(118, y, yel[5])
            c.set(119, y, cha[6])
        else:
            c.set(118, y, yel[4] if y % 4 != 0 else cha[6])
            c.set(119, y, cha[5])
        c.set(120, y, wood[3])
        c.set(121, y, dw[0])

    # Ornate bronze scroll/gooseneck terminal at bottom step (y=64..70, x=117..122)
    c.hline(118, 121, 65, yel[4])
    c.set(117, 66, cha[4]); c.set(118, 66, yel[5]); c.set(120, 66, cha[4]); c.set(121, 66, dw[1]); c.set(122, 66, dw[0])
    c.set(117, 67, cha[3]); c.set(118, 67, cha[6]); c.set(121, 67, cha[3]); c.set(122, 67, dw[0])
    c.hline(118, 121, 68, cha[4]); c.set(122, 68, dw[0])
    c.hline(118, 121, 69, dw[1])

    return c.save("jp-ogv2-prop-stairs-stone15.png")


# =============================================================================
# 4. jp-ogv2-prop-theatre-front8.png (128x48, 8x3)
#    Showa/Retro Tokyo Movie Theatre / Live-House Entrance Marquee Facade
# =============================================================================
def gen_theatre_front8() -> Path:
    c = Canvas(128, 48)
    kuro, ink, steel, kaw = R["kuro"], R["ink"], R["steel"], R["kawara"]
    red, mapl, brk, pnk = R["red"], R["maple"], R["brick"], R["pink"]
    yel, org, crm, white, cw = R["yellow"], R["orange"], R["cream"], R["white"], R["coolwhite"]
    navy, blue, teal, grn = R["navy"], R["blue"], R["teal"], R["green"]
    cha, wood, dw, glass, stone = R["cha"], R["wood"], R["darkwood"], R["glass"], R["stone"]

    # --- 1) Ground Contact Shadow (bottom y=45..47 & right facade side x=124..127) ---
    for y in range(45, 48):
        for x in range(3, 128):
            if y == 47 and x < 5:
                continue
            c.shadow(x, y, inner=(y <= 46 and x <= 126))
    for y in range(6, 47):
        c.shadow(125, y, inner=True)
        if y >= 9:
            c.shadow(126, y, inner=False)
        if y >= 14:
            c.shadow(127, y, inner=False)

    # --- 2) Upper Building Anchor Header & 3/4 Projecting Canopy Roof (y=1..10, x=2..124) ---
    # Rear upper brick/terracotta wall strip behind canopy (y=1..2, x=3..123)
    c.hline(3, 123, 1, brk[1])
    for x in range(3, 124):
        c.set(x, 2, brk[3] if (x % 6 != 0) else brk[2])

    # 3/4 Standing-seam dark slate-metal canopy deck (y=3..9, x=2..123) + right 3/4 return (x=123..124)
    c.hline(2, 123, 3, steel[4])          # rear canopy parapet flashing
    for y in range(4, 10):
        for x in range(2, 124):
            if x in (2, 123):
                c.set(x, y, steel[5] if x == 2 else steel[1])
                continue
            is_rib = (x % 8 == 0)
            lit = (x + y * 3) < 68
            shd = (x + y * 2) > 112
            if is_rib:
                col = kaw[5] if lit else (kaw[4] if not shd else kaw[2])
            else:
                col = kaw[3] if lit else (kaw[2] if not shd else kuro[2])
            c.set(x, y, col)
    # 3/4 right-side canopy & marquee box return (x=123..124, y=4..20)
    c.vline(123, 4, 10, steel[2])
    c.vline(124, 5, 20, kuro[0])

    # Twin diagonal steel tension tie-rods anchoring canopy to upper wall (x=20..25 & x=101..106)
    for tx, dx in [(20, 1), (105, -1)]:
        c.rect(tx - 1, 1, tx + 1, 2, steel[5])  # wall anchor plate
        for i in range(6):
            rx = tx + i * dx
            ry = 2 + i
            c.set(rx, ry, cw[4])
            c.set(rx + 1, ry, kuro[1])

    # 4 vintage brass spotlight hoods mounted along canopy roof (y=2..4)
    for sx in (12, 46, 79, 113):
        c.hline(sx, sx + 2, 2, yel[4])
        c.hline(sx, sx + 2, 3, cha[3])
        c.set(sx + 1, 4, crm[6])

    # --- 3) Illuminated Bulb-Studded Showa Marquee Fascia (y=10..20, x=1..123) ---
    # Bright brass top/bottom marquee moldings (y=10 & y=20)
    c.hline(1, 123, 10, yel[4])
    c.hline(2, 100, 10, yel[5])
    c.set(1, 10, yel[3]); c.set(123, 10, yel[2])
    c.hline(1, 123, 20, org[3])
    c.hline(2, 122, 20, yel[4])
    c.vline(1, 10, 20, yel[3])
    c.vline(123, 10, 20, org[1])

    # Deep crimson bulb-track border (y=11 & y=19) + dark velvet-ebony sign recess (y=12..18)
    c.rect(2, 11, 122, 19, mapl[1])
    c.rect(3, 12, 121, 18, kuro[0])
    # Chasing warm incandescent marquee lightbulbs along top (y=11) & bottom (y=19) & sides!
    for bx in range(3, 122, 3):
        bright = ((bx // 3) % 2 == 0)
        c.set(bx, 11, crm[6] if bright else yel[4])
        c.set(bx + 1, 11, yel[3] if bright else org[3])
        c.set(bx, 19, yel[4] if bright else crm[6])
        c.set(bx + 1, 19, org[3] if bright else yel[3])
    for by in (13, 15, 17):
        c.set(2, by, crm[6]); c.set(122, by, yel[4])

    # Left & Right Retro Gold Star Emblems + Crimson Neon Chevrons inside Marquee
    star_bmp = [
        "..#..",
        "..#..",
        "#####",
        ".###.",
        "#...#",
    ]
    c.bitmap(7, 13, star_bmp, yel[5], org[2])
    c.set(9, 15, crm[6])
    c.bitmap(111, 13, star_bmp, yel[5], org[2])
    c.set(113, 15, crm[6])
    # Glowing crimson-pink retro neon horizontal pinstripes flanking lettering (x=15..25 & x=98..108)
    for nx0, nx1 in [(15, 25), (98, 108)]:
        c.hline(nx0, nx1, 14, red[4])
        c.hline(nx0 + 2, nx1 - 2, 16, pnk[4])

    # Crisp 1x-readable Showa Theatre Sign: 「東 京 シ ネ マ」 (5 bold 9x6 / 8x6 glyphs across x=29..93)
    glyph_tou = [  # 東 (9x6)
        "....#....",
        ".#######.",
        ".#..#..#.",
        ".#######.",
        "..##.##..",
        "#...#...#",
    ]
    glyph_kyou = [  # 京 (9x6)
        "....#....",
        "#########",
        ".#######.",
        ".#.....#.",
        ".#######.",
        ".#..#..#.",
    ]
    glyph_shi = [  # シ (8x6)
        "##....##",
        "..#..##.",
        "##..##..",
        "...##...",
        ".###....",
        "###.....",
    ]
    glyph_ne = [  # ネ (8x6)
        "...##...",
        ".######.",
        "....##..",
        "..#####.",
        ".##.#.##",
        "...##...",
    ]
    glyph_ma = [  # マ (8x6)
        "########",
        "......##",
        ".....##.",
        "..####..",
        "...###..",
        "....##..",
    ]
    for gx, g_rows in [(30, glyph_tou), (43, glyph_kyou), (57, glyph_shi), (69, glyph_ne), (81, glyph_ma)]:
        c.bitmap(gx, 12, g_rows, crm[6], red[3])

    # --- 4) Under-Canopy Soffit Shadow & Golden Downlights (y=21..22, x=2..123) ---
    c.rect(2, 21, 123, 22, ink[0])
    for lx in (13, 33, 54, 70, 93, 113):
        c.hline(lx - 1, lx + 1, 21, yel[5])
        c.set(lx, 21, crm[6])
        c.hline(lx - 2, lx + 2, 22, org[2])
        c.set(lx, 22, yel[3])

    # --- 5) Ground-Floor Showa Theatre Entrance Wall (y=23..44, x=2..123) ---
    # Warm vintage glazed crimson-brown ceramic wall tiles across pilasters
    for y in range(23, 44):
        for x in range(2, 124):
            if x == 2:
                c.set(x, y, brk[2])
            elif x == 123:
                c.set(x, y, mapl[0])
            elif y % 3 == 0:
                c.set(x, y, mapl[1])
            else:
                c.set(x, y, brk[2] if ((x // 4 + y // 3) % 2 == 0) else brk[1])

    # Helper to frame a brass-and-chrome poster showcase
    def draw_poster_frame(px0: int, py0: int, px1: int, py1: int) -> None:
        c.rect(px0 - 1, py0 - 1, px1 + 1, py1 + 1, kuro[0])
        c.hline(px0, px1, py0, yel[4])
        c.hline(px0, px1, py1, org[3])
        c.vline(px0, py0, py1, yel[4])
        c.vline(px1, py0, py1, org[2])
        c.hline(px0 + 1, px1 - 1, py0 + 1, white[6])  # top inner light tube!

    # BAY A1: Poster 1 (x=5..21, y=24..41) - Classic Moonlit Samurai Chambara Poster
    draw_poster_frame(5, 24, 21, 41)
    for y in range(26, 41):
        for x in range(6, 21):
            if y < 30:
                c.set(x, y, navy[0])
            elif y < 34:
                c.set(x, y, navy[2])
            elif y < 37:
                c.set(x, y, blue[2])
            else:
                c.set(x, y, ink[0])
    # Giant golden full moon (x=10..16, y=27..32)
    for y in range(27, 33):
        for x in range(10, 17):
            if (y in (27, 32)) and (x in (10, 16)):
                continue
            c.set(x, y, crm[6] if (x + y < 40) else (yel[5] if x + y < 43 else org[4]))
    # Twinkling stars
    c.set(7, 27, white[6]); c.set(19, 28, cw[5]); c.set(8, 32, cw[4])
    # Lone samurai silhouette + flowing red scarf + katana glint
    c.rect(12, 33, 14, 37, kuro[0]); c.set(13, 32, kuro[0])
    c.hline(14, 18, 34, red[4]); c.set(18, 35, red[3])  # red scarf in wind
    for i in range(5):
        c.set(10 + i, 36 - i, cw[5])                    # diagonal katana flash
    # Poster billing lines
    c.hline(8, 18, 38, white[6])
    c.hline(10, 16, 39, yel[4])

    # BAY A2: Poster 2 (x=24..40, y=24..41) - Showa Sunset Romance / Live Jazz Poster
    draw_poster_frame(24, 24, 40, 41)
    for y in range(26, 41):
        for x in range(25, 40):
            if y < 29:
                c.set(x, y, pnk[2])
            elif y < 32:
                c.set(x, y, pnk[4])
            elif y < 35:
                c.set(x, y, org[4])
            elif y < 37:
                c.set(x, y, crm[5])
            else:
                c.set(x, y, mapl[0])
    # Glowing sun/stage halo + two silhouettes
    c.rect(30, 32, 34, 35, white[6])
    c.rect(29, 34, 30, 37, kuro[0]); c.set(29, 33, kuro[0])
    c.rect(34, 34, 35, 37, kuro[0]); c.set(34, 33, kuro[0])
    c.set(32, 28, red[4]); c.set(31, 27, pnk[5]); c.set(33, 27, pnk[5])
    c.hline(27, 37, 38, white[6])
    c.hline(29, 35, 39, pnk[4])

    # BAY B: Glowing Quad Brass-and-Glass Entrance Doors & Red Carpet (x=44..81, y=23..45)
    # Illuminated warm cream transom header (y=23..25, x=44..81)
    c.rect(44, 23, 81, 25, yel[4])
    c.rect(45, 24, 80, 25, crm[5])
    for tx in (49, 58, 67, 76):
        c.set(tx, 24, white[6]); c.set(tx + 1, 24, yel[5])

    # 4 Brass-framed glass lobby doors (x=44..81, y=26..42 -> 4 doors x 9px each)
    c.rect(44, 26, 81, 42, cha[4])
    for d_i in range(4):
        dx0 = 45 + d_i * 9
        dx1 = dx0 + 7
        # Brass door stile frame
        c.rect(dx0, 26, dx1, 42, yel[3] if d_i < 3 else org[3])
        c.vline(dx0, 26, 42, yel[4])
        # Glowing glass upper pane (y=27..35) with red velvet lobby curtain peek & diagonal reflection
        for y in range(27, 36):
            for x in range(dx0 + 1, dx1):
                if y <= 28 and (x in (dx0 + 1, dx1 - 1)):
                    col = red[3]  # velvet lobby drape valence inside!
                elif (x - dx0 + y - 27) in (3, 4):
                    col = white[6]  # crisp diagonal glass reflection
                elif y < 32:
                    col = crm[6]
                else:
                    col = yel[5] if x < dx0 + 4 else crm[4]
                c.set(x, y, col)
        # Brass horizontal push-bar at y=36
        c.hline(dx0 + 1, dx1 - 1, 36, yel[5])
        c.hline(dx0 + 1, dx1 - 1, 37, cha[2])
        # Quilted crimson lower door kick-plate (y=38..41)
        for y in range(38, 42):
            for x in range(dx0 + 1, dx1):
                c.set(x, y, red[3] if ((x + y) % 2 == 0) else red[2])

    # Plush Crimson Welcome Carpet across entrance threshold (x=43..82, y=43..45)
    c.rect(43, 43, 82, 45, red[3])
    c.hline(43, 82, 43, yel[4])           # gold brass carpet threshold bar
    c.vline(43, 43, 45, yel[4]); c.vline(82, 43, 45, yel[3])
    for x in range(45, 81, 2):
        c.set(x, 44, red[4])

    # BAY C: Retro Velvet-Roped Box-Office Ticket Booth (券売所, x=85..105, y=23..44)
    c.rect(85, 23, 105, 43, kuro[1])
    c.vline(85, 23, 43, cha[5]); c.vline(105, 23, 43, dw[1])
    # Crimson "TICKETS / 窓口" booth header (y=23..26, x=86..104)
    c.rect(86, 23, 104, 26, red[2])
    c.hline(86, 104, 23, yel[4])
    # Crisp pixel ticket/kanji emblem on header
    c.rect(89, 24, 93, 25, crm[6]); c.set(91, 24, red[2])
    c.rect(96, 24, 101, 25, crm[6]); c.set(98, 25, red[2])

    # Arched brass-and-glass teller window (y=27..35, x=87..103)
    c.rect(87, 27, 103, 35, yel[3])
    for y in range(28, 35):
        for x in range(88, 103):
            if y == 28 and x in (88, 102):
                c.set(x, y, yel[3])
                continue
            if (x + y) in (118, 119):
                c.set(x, y, glass[6])
            elif 93 <= x <= 97 and 31 <= y <= 34:
                # Ticket attendant dark silhouette + brass speaking grille!
                c.set(x, y, kuro[1])
            elif x < 92 or x > 98:
                c.set(x, y, glass[4] if y < 32 else glass[3])
            else:
                c.set(x, y, crm[5])
    # Circular brass speaking port & deal slot in center of ticket glass
    c.set(95, 30, yel[5]); c.set(94, 31, yel[4]); c.set(96, 31, yel[4]); c.set(95, 32, yel[3])
    c.hline(93, 97, 34, kuro[0])

    # Projecting white marble ticket counter shelf (y=35..36, x=85..105)
    c.hline(85, 105, 35, white[6])
    c.hline(85, 105, 36, cw[3])

    # Fluted mahogany & brass wainscot panel below counter (y=37..43, x=86..104)
    for y in range(37, 44):
        for x in range(86, 105):
            if y == 37:
                c.set(x, y, dw[0])
            elif (x - 86) % 3 == 0:
                c.set(x, y, cha[4] if y < 42 else cha[3])
            else:
                c.set(x, y, dw[3] if ((x + y) % 2 == 0) else dw[2])

    # Velvet Queue Rope on Gleaming Brass Stanchion Posts in front of Ticket Booth (x=84..106, y=36..45)
    for post_x in (84, 106):
        c.set(post_x, 36, crm[6])         # round brass ball finial
        c.set(post_x, 37, yel[5])
        c.vline(post_x, 38, 43, yel[4])
        c.hline(post_x - 1, post_x + 1, 44, yel[3])
        c.hline(post_x - 1, post_x + 1, 45, cha[1])
    # Lush draped crimson velvet catenary rope between stanchions (x=85..105, sagging y=38..41)
    for x in range(85, 106):
        t = (x - 95.0) / 10.0
        ry = int(round(40.8 - 2.6 * (t * t)))
        c.set(x, ry - 1, red[4] if x < 98 else red[3])
        c.set(x, ry, red[2])
        c.set(x, ry + 1, dw[0])           # rope cast shadow on booth wainscot!

    # BAY D: Right Poster Box (x=108..120, y=24..41) - Emerald Retro Kaiju / Sci-Fi Poster
    draw_poster_frame(108, 24, 120, 41)
    for y in range(26, 41):
        for x in range(109, 120):
            if y < 30:
                c.set(x, y, teal[1])
            elif y < 36:
                c.set(x, y, teal[3])
            else:
                c.set(x, y, grn[0])
    # Diagonal retro orange laser/searchlight beam + monolith/monster silhouette
    for i in range(9):
        c.set(110 + i, 35 - i, org[4])
        c.set(110 + i, 36 - i, yel[5] if i % 2 == 0 else org[5])
    c.rect(113, 28, 116, 32, teal[5])
    c.rect(113, 32, 116, 37, kuro[0])
    c.hline(110, 118, 38, white[6])
    c.hline(111, 117, 39, teal[5])

    # Stone sidewalk curb sill across non-carpeted bays (y=44)
    c.hline(2, 42, 44, stone[4])
    c.hline(83, 123, 44, stone[4])
    c.hline(2, 42, 45, stone[1])
    c.hline(83, 123, 45, stone[1])

    return c.save("jp-ogv2-prop-theatre-front8.png")


# =============================================================================
# 5. jp-ogv2-prop-vent-tower.png (32x64, 2x4)
#    Japanese Underground Subway Street-Level Beveled Concrete Ventilation Tower
# =============================================================================
def gen_vent_tower() -> Path:
    c = Canvas(32, 64)
    conc, pav, flag = R["concrete"], R["pavement"], R["flagstone"]
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]
    blue, moss = R["blue"], R["moss"]

    # --- 1) Ground Contact Shadow (bottom-right, y=52..62, x=4..30) ---
    for y in range(58, 63):
        for x in range(4, 31):
            if y == 62 and (x < 6 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 61 and x <= 29))
    for y in range(52, 59):
        c.shadow(28, y, inner=True)
        c.shadow(29, y, inner=False)
        if y >= 55:
            c.shadow(30, y, inner=False)

    # --- 2) 3/4 Rooftop Beveled Concrete Coping & Exhaust Damper Hood (y=3..16, x=3..27) ---
    # Small stainless lightning arrestor rod at back-left roof corner (x=6, y=1..4)
    c.set(6, 1, cw[5]); c.set(6, 2, steel[5]); c.set(6, 3, steel[3])

    # 3/4 Flat/Beveled Precast Concrete Roof Slab (y=3..12, x=4..26)
    for y in range(3, 13):
        for x in range(4, 27):
            if y == 3 and (x == 4 or x == 26):
                continue
            if y == 3:
                c.set(x, y, conc[2] if x < 20 else conc[1])
            elif x == 4:
                c.set(x, y, conc[3])
            elif x == 26:
                c.set(x, y, conc[0])
            elif x >= 24:
                # 3/4 sloped right edge of roof cap
                c.set(x, y, conc[3] if x == 24 else conc[2])
            elif y == 4 or x == 5:
                # Sunlit top-left roof bevel
                c.set(x, y, white[5] if (x + y < 18) else conc[6])
            elif x == 14:
                # Precast roof slab expansion joint
                c.set(x, y, conc[3])
            else:
                c.set(x, y, conc[6] if (x + y < 22) else conc[5])

    # Recessed dark-steel rooftop exhaust damper grille on 3/4 roof plane (x=8..21, y=6..10)
    c.rect(8, 6, 21, 10, steel[2])
    c.hline(8, 21, 10, steel[5])
    for ry in (7, 9):
        c.hline(9, 13, ry, kuro[0])
        c.hline(15, 20, ry, kuro[0])
    c.hline(9, 13, 8, steel[4])
    c.hline(15, 20, 8, steel[4])

    # Projecting Beveled Concrete Cornice Fascia (y=13..15, x=3..27)
    c.hline(3, 23, 13, white[6])          # crisp sunlit front-top chamfer!
    c.set(3, 13, conc[4])
    c.hline(24, 27, 13, conc[4]); c.set(27, 13, conc[1])
    c.hline(3, 23, 14, conc[5])
    c.set(3, 14, conc[3])
    c.hline(24, 27, 14, conc[2]); c.set(27, 14, conc[0])
    c.hline(3, 23, 15, conc[3])
    c.hline(24, 27, 15, pav[1]); c.set(27, 15, conc[0])

    # Sharp 2px under-coping drip shadow across concrete shaft (y=16..17, x=4..26)
    c.hline(4, 26, 16, pav[0])
    c.hline(4, 26, 17, conc[1])
    c.set(24, 17, pav[0]); c.set(25, 17, pav[0]); c.set(26, 17, conc[0])

    # --- 3) Beveled 3/4 Architectural Concrete Shell (y=18..54, x=4..26) ---
    # Front elevation spans x=4..22; 3/4 receding shaded right side wall spans x=23..26!
    for y in range(18, 55):
        is_panel_seam = y in (33, 49)
        for x in range(4, 27):
            if x == 4:
                c.set(x, y, conc[1])
            elif x == 5:
                # Bright sunlit 45-degree left chamfer!
                c.set(x, y, conc[4] if is_panel_seam else (white[5] if y < 38 else conc[6]))
            elif x == 22:
                # Front-right corner bevel ridge
                c.set(x, y, conc[3] if is_panel_seam else conc[4])
            elif x in (23, 24, 25):
                # 3/4 Shaded Right Side Concrete Plane
                if is_panel_seam:
                    c.set(x, y, pav[1])
                else:
                    c.set(x, y, conc[2] if x == 23 else pav[2])
            elif x == 26:
                c.set(x, y, conc[0])
            else:
                # Front architectural concrete piers & mullions
                if is_panel_seam:
                    c.set(x, y, conc[3])
                elif x == 14:
                    c.set(x, y, conc[5])
                elif x == 15:
                    c.set(x, y, conc[3])
                else:
                    c.set(x, y, conc[5] if (x + y < 48) else conc[4])

    # Authentic Japanese P-con concrete tie-rod cone holes on side/front piers
    for py in (21, 29, 38, 46):
        c.set(6, py, conc[2])
        c.set(21, py, conc[2])
        c.set(24, py, pav[0])

    # --- 4) Twin Recessed Horizontal Louvered Steel Exhaust Grilles (y=19..48) ---
    # Left louver column x=7..13, Right louver column x=16..20
    # Split into Upper Cassette (y=19..32) & Lower Cassette (y=35..48)
    for gx0, gx1, is_left_bay in [(7, 13, True), (16, 20, False)]:
        for gy0, gy1 in [(19, 32), (35, 48)]:
            # Recessed dark steel outer frame
            c.rect(gx0, gy0, gx1, gy1, kuro[0])
            c.hline(gx0, gx1, gy0, steel[1])
            c.vline(gx0, gy0, gy1, steel[1])
            c.hline(gx0, gx1, gy1, steel[5])       # sunlit bottom metal sill lip!
            c.vline(gx1, gy0, gy1, steel[3])

            # Crisp 3px-pitch angled galvanized steel louver blades inside recess
            mid_stiff = (gx0 + gx1) // 2
            for row_idx, ly in enumerate(range(gy0 + 1, gy1)):
                phase = row_idx % 3
                for lx in range(gx0 + 1, gx1):
                    if phase == 0:
                        # Sunlit metallic louver blade leading edge
                        if lx == mid_stiff:
                            col = cw[5] if is_left_bay else steel[6]
                        else:
                            col = steel[5] if is_left_bay else steel[4]
                    elif phase == 1:
                        # Angled steel blade face
                        col = steel[3] if is_left_bay else steel[2]
                    else:
                        # Deep dark exhaust intake gap behind louver (broken slightly by vertical stiffener)
                        col = steel[1] if lx == mid_stiff else kuro[0]
                    c.set(lx, ly, col)

    # Lower concrete apron details (y=50..53): Blue metro asset ID plate + steel inspection latch
    c.rect(7, 51, 11, 53, blue[2])
    c.hline(8, 10, 52, white[6])
    c.rect(16, 50, 20, 53, steel[3])
    c.hline(16, 20, 50, steel[5])
    c.set(19, 52, kuro[1])

    # --- 5) Weathered Granite/Concrete Curb Plinth & Damp Street Patina (y=55..59, x=3..27) ---
    c.hline(3, 23, 55, conc[5])           # sunlit stepped base top ledge
    c.set(3, 55, conc[3])
    c.hline(24, 27, 55, pav[3]); c.set(27, 55, pav[1])

    for y in range(56, 59):
        for x in range(3, 28):
            if x == 3:
                c.set(x, y, pav[1])
            elif x == 27:
                c.set(x, y, pav[0])
            elif x >= 23:
                c.set(x, y, pav[1] if y < 58 else pav[0])
            else:
                # Weathered rain-streaked base concrete
                if y == 58:
                    c.set(x, y, pav[1] if (x % 3 != 0) else flag[1])
                else:
                    c.set(x, y, pav[3] if (x < 14 and y == 56) else pav[2])
    c.hline(4, 26, 59, pav[0])

    # Subtle urban moss & rain-stain patina at street curb corners
    c.set(5, 58, moss[2]); c.set(6, 58, moss[3]); c.set(7, 57, moss[1])
    c.set(21, 58, moss[2]); c.set(22, 58, moss[1])

    return c.save("jp-ogv2-prop-vent-tower.png")


# =============================================================================
# 6. jp-ogv2-prop-viaduct6.png (96x96, 6x6)
#    Iconic Tokyo JR Yamanote Red-Brick / Weathered-Concrete Elevated Viaduct Arch
#    (Horizontally seamless 6x6 arch bay: x=0..95)
# =============================================================================
def gen_viaduct6() -> Path:
    c = Canvas(96, 96)
    steel, kuro, asph = R["steel"], R["kuro"], R["asphalt"]
    conc, pav, stone, flag = R["concrete"], R["pavement"], R["stone"], R["flagstone"]
    brk, aka, mapl, red = R["brick"], R["aka"], R["maple"], R["red"]
    yel, org, crm, cw, white = R["yellow"], R["orange"], R["cream"], R["coolwhite"], R["white"]
    wood, dw, cha = R["wood"], R["darkwood"], R["cha"]
    grn, fol, moss, ink = R["green"], R["foliage"], R["moss"], R["ink"]

    # =========================================================================
    # ZONE 1: 3/4 Elevated Railway Deck, Catenary Lip, Ballast & Steel Girder (y=0..31)
    #         100% horizontally seamless across x=0..95!
    # =========================================================================
    # 1A) Rear viaduct safety handrail & riveted steel catenary mast stubs (y=0..6)
    c.hline(0, 95, 3, steel[5])           # top safety rail bar
    c.hline(0, 95, 5, kuro[3])            # mid safety rail bar
    c.hline(0, 95, 6, kuro[1])            # rear parapet curb
    for px in range(0, 96, 8):
        c.vline(px, 3, 6, steel[4])
        c.vline((px + 1) % 96, 4, 6, kuro[0])

    # Twin riveted steel H-beam catenary mast bases & ceramic insulators (x=10..13 & x=82..85)
    for mx in (10, 82):
        for y in range(0, 7):
            c.set(mx, y, steel[2])
            c.set(mx + 1, y, cw[5] if y < 4 else steel[5])
            c.set(mx + 2, y, steel[3])
            c.set(mx + 3, y, kuro[0])
        # Horizontal cross-arm stub + white ceramic insulator at y=1..2
        c.set(mx - 1, 1, cw[5]); c.set(mx + 4, 1, cw[5])
        c.set(mx - 1, 2, steel[3]); c.set(mx + 4, 2, steel[3])

    # 1B) 3/4 Crushed-Stone Railway Ballast Bed & Double Steel Tracks (y=7..20)
    for y in range(7, 21):
        for x in range(96):
            # Cohesive 2px crushed-gravel ballast clusters (seamless mod 96)
            gx = (x // 2) % 48
            gy = y // 2
            h = (gx * 7 + gy * 13) % 5
            if y == 7:
                col = pav[3] if h < 3 else asph[4]
            elif y == 20:
                col = asph[1] if h < 3 else pav[1]
            elif h == 0:
                col = pav[3]
            elif h in (1, 2):
                col = asph[4]
            elif h == 3:
                col = stone[2]
            else:
                col = asph[3]
            c.set(x, y, col)

    # Concrete signal-cable trough running between the two tracks at y=13
    for x in range(96):
        c.set(x, 13, conc[3] if (x % 8 == 0) else conc[4])

    # Crosstie sleepers every 4px under Upper Track (y=8..11) & Lower Track (y=15..18)
    for sx in range(1, 96, 4):
        for ty0 in (8, 15):
            for ty in range(ty0, ty0 + 4):
                c.set(sx, ty, wood[3])
                c.set(sx + 1, ty, dw[2])

    # Continuous gleaming steel railway rails (4 rails: y=8,11 and y=15,18)
    for ry in (8, 11, 15, 18):
        for x in range(96):
            c.set(x, ry, cw[4] if (ry in (8, 15) and x % 6 != 0) else steel[6])
            if ry + 1 <= 20:
                # Crisp dark rail web shadow right beneath steel rail head
                if (x % 4) not in (1, 2):
                    c.set(x, ry + 1, kuro[0])

    # Trackside dwarf signal lamp (JR green aspect) on front ballast shoulder (x=4..7, y=16..19)
    c.rect(4, 16, 7, 19, kuro[1])
    c.hline(4, 7, 16, steel[4])
    c.set(5, 17, grn[5]); c.set(6, 17, grn[3])
    c.set(5, 18, kuro[0]); c.set(6, 18, yel[3])

    # 1C) Riveted Dark-Steel Plate Girder & JR Yamanote Green Fascia Stripe (y=21..27)
    c.hline(0, 95, 21, steel[6])          # bright sunlit top steel flange lip!
    c.hline(0, 95, 22, kuro[4])
    c.hline(0, 95, 23, kuro[2])
    c.hline(0, 95, 24, grn[3])            # iconic JR Yamanote green girder band!
    c.hline(0, 95, 25, fol[2])
    c.hline(0, 95, 26, kuro[2])
    c.hline(0, 95, 27, kuro[0])           # bottom girder flange
    # Vertical steel T-stiffeners & rivet studs every 16px (x=0,16,32,48,64,80)
    for gx in range(0, 96, 16):
        c.vline(gx, 22, 26, steel[4])
        c.vline((gx + 1) % 96, 22, 26, kuro[1])
        c.set((gx + 4) % 96, 22, steel[5])
        c.set((gx + 12) % 96, 22, steel[5])
        c.set((gx + 4) % 96, 26, steel[3])
        c.set((gx + 12) % 96, 26, steel[3])

    # 1D) Projecting Weathered Concrete / Granite Deck Cornice (y=28..31)
    c.hline(0, 95, 28, conc[6])           # sunlit 3/4 concrete cornice top bevel
    for x in range(96):
        c.set(x, 29, conc[4] if (x % 16 != 0) else conc[3])
        c.set(x, 30, conc[2] if (x % 11 != 0) else pav[2])  # weathered rain-drip marks
    c.hline(0, 95, 31, brk[0])            # deep under-cornice drip shadow!

    # =========================================================================
    # ZONE 2: Meiji/Taisho Red-Brick Spandrel, Piers & Keystone Arch (y=32..92)
    # =========================================================================
    # Arch geometry:
    #   Clear opening x in [18..77] (60px wide = 3.75 tiles), piers x in [0..17] & [78..95].
    #   Arch springing line y_spring = 58, crown apex at y = 37 (rx_in = 30.0, ry_in = 21.0).
    cx = 47.5
    y_spring = 58.0
    rx_in, ry_in = 30.0, 21.0
    rx_out, ry_out = 35.0, 25.5

    def inside_arch_opening(x: int, y: int) -> bool:
        if x < 18 or x > 77:
            return False
        if y >= y_spring:
            return True
        dx = (x - cx) / rx_in
        dy = (y - y_spring) / ry_in
        return (dx * dx + dy * dy) <= 1.0

    def in_arch_ring(x: int, y: int) -> bool:
        if y > y_spring + 1 or inside_arch_opening(x, y):
            return False
        dx = (x - cx) / rx_out
        dy = (y - y_spring) / ry_out
        return (dx * dx + dy * dy) <= 1.0

    # Paint Running-Bond Aged Tokyo Red-Brick Masonry across Piers & Spandrel (y=32..86)
    for y in range(32, 87):
        course = (y - 32) // 3
        in_row = (y - 32) % 3  # 0,1 = brick face; 2 = horizontal mortar/shadow bed
        stag = 3 if (course % 2 == 1) else 0
        for x in range(96):
            if inside_arch_opening(x, y):
                continue

            # Outer weathered concrete/granite seismic pilaster strips at x=0..2 & x=93..95
            # ( seamlessly forms a 6px concrete pier joint when tiled horizontally! )
            if x <= 2 or x >= 93:
                is_joint = (y - 32) % 8 == 7
                if is_joint:
                    c.set(x, y, conc[2])
                elif x in (0, 95):
                    c.set(x, y, conc[3])
                elif x <= 2:
                    c.set(x, y, conc[5] if y < 68 else conc[4])
                else:
                    c.set(x, y, conc[4] if y < 68 else conc[3])
                continue

            # Radial red-brick & stone voussoir arch ring!
            if in_arch_ring(x, y):
                angle = math.atan2(y - y_spring, x - cx)
                spoke = int(round((angle + math.pi) * 14.0))
                # Check immediate neighbor inside opening for crisp inner arch rim bevel
                inner_edge = (
                    inside_arch_opening(x - 1, y)
                    or inside_arch_opening(x + 1, y)
                    or inside_arch_opening(x, y + 1)
                )
                outer_edge = not in_arch_ring(x, y - 1) and y < 54
                if inner_edge:
                    # Top-left light catches the right-side inner arch curve; left-top soffit is deep dark brick
                    col = brk[5] if x > 52 else brk[0]
                elif outer_edge:
                    col = stone[4] if x < 55 else brk[2]
                elif spoke % 2 == 0:
                    col = brk[4] if x < 52 else brk[3]
                else:
                    col = aka[4] if x < 48 else brk[2]
                c.set(x, y, col)
                continue

            # Standard staggered running-bond Meiji red brick
            brick_id = (x + stag) // 6
            is_v_mortar = ((x + stag) % 6 == 0)
            # Subtle kiln-fired brick color variation + top soot & lower dampness
            kiln = (brick_id * 5 + course * 3) % 7
            soot = (y <= 34) or (y >= 82)
            right_shade = x >= 78

            if in_row == 2:
                # Horizontal mortar joint / brick bottom shadow
                col = brk[1] if (soot or right_shade) else (stone[2] if kiln == 0 else brk[2])
            elif is_v_mortar:
                col = stone[2] if not soot else brk[1]
            else:
                if soot:
                    col = brk[2] if kiln < 4 else brk[3]
                elif kiln == 0:
                    col = brk[2]                      # dark clinker brick!
                elif kiln in (1, 2):
                    col = brk[5] if (in_row == 0 and not right_shade) else brk[4]
                elif kiln in (3, 4):
                    col = aka[4] if not right_shade else brk[3]
                else:
                    col = brk[4] if not right_shade else mapl[3]
            c.set(x, y, col)

    # Carved Pale Granite Keystone (要石) at Arch Crown (x=45..50, y=32..38)
    for y in range(32, 39):
        x0_k = 45 if y <= 35 else 46
        x1_k = 50 if y <= 35 else 49
        for x in range(x0_k, x1_k + 1):
            if x == x0_k or y == 32:
                c.set(x, y, stone[6])
            elif x == x1_k or y == 38:
                c.set(x, y, stone[2])
            else:
                c.set(x, y, stone[5] if x < 48 else stone[4])

    # Carved Granite Impost / Springer Blocks at Arch Springing Line (y=56..59)
    for ix0, ix1 in [(13, 18), (77, 82)]:
        c.hline(ix0, ix1, 56, stone[6])
        c.hline(ix0, ix1, 57, stone[5])
        c.hline(ix0, ix1, 58, stone[3])
        c.hline(ix0, ix1, 59, brk[0])

    # Bolted Steel Seismic Reinforcement Plates & Cast-Iron Drainpipe on Piers
    for px_tie in (7, 86):
        for py_tie in (43, 66):
            c.rect(px_tie, py_tie, px_tie + 3, py_tie + 3, steel[2])
            c.hline(px_tie, px_tie + 3, py_tie, steel[4])
            c.set(px_tie + 1, py_tie + 1, steel[5])
            c.set(px_tie + 2, py_tie + 2, kuro[0])
    # Vertical steel rainwater downspout hugging right concrete pilaster (x=91..92, y=31..86)
    for y in range(31, 87):
        c.set(91, y, steel[4] if y % 12 != 0 else steel[5])
        c.set(92, y, kuro[1])

    # =========================================================================
    # ZONE 3: Deep 3/4 Arched Vault & Warm Guard-Shita (ガード下) Alley Depth
    # =========================================================================
    # 3A) Fill arch opening with deep shadowed vault & walkable underpass asphalt
    for y in range(37, 93):
        for x in range(18, 78):
            if not inside_arch_opening(x, y):
                continue

            # 1. 3/4 Receding Inner Right Pier Brick Wall (x=66..77, visible from top-left camera!)
            if x >= 66 and y >= 42:
                depth = 77 - x  # 0 at front edge x=77, 11 deep inside at x=66
                course_in = (y - 32) // 3
                is_m = ((y - 32) % 3 == 2) or ((x + (course_in % 2) * 2) % 5 == 0)
                if y >= 86:
                    # Inner concrete pier curb base
                    col = pav[2] if depth < 4 else (pav[1] if depth < 8 else pav[0])
                elif depth < 3:
                    col = brk[1] if is_m else brk[3]
                elif depth < 7:
                    col = brk[0] if is_m else brk[2]
                else:
                    col = ink[0] if is_m else brk[1]
                c.set(x, y, col)
                continue

            # 2. Upper Curved Barrel-Vault Ceiling Soffit (y=37..54)
            if y < 54:
                # Curved vault brick ribs receding into darkness
                rib = ((y - 37) % 5 == 0) and (y >= 42)
                if y < 44:
                    col = ink[0]
                elif rib:
                    col = ink[1] if x < 45 else brk[0]
                else:
                    col = ink[0] if x < 34 else ink[1]
                c.set(x, y, col)
                continue

            # 3. Deep Recessed Guard-Shita Under-Track Bulkhead Wall (y=54..70, x=18..65)
            if y <= 70:
                if x < 22:
                    # Deep left pier shadow inside tunnel
                    col = ink[0]
                elif y == 54:
                    # Steel utility conduit pipe running under vault
                    col = steel[2] if (x % 8 != 0) else steel[4]
                elif y == 55:
                    col = kuro[0]
                elif y == 70:
                    # Shopfront base sill inside tunnel
                    col = pav[0]
                else:
                    # Dark corrugated metal / weathered timber guard-shita kiosk wall
                    col = kuro[1] if ((x // 2) % 2 == 0) else ink[1]
                c.set(x, y, col)
                continue

            # 4. Walkable Shadowed Underpass Alley Pavement (y=71..92, x=18..65 & y=91..92, x=66..77)
            # Diagonal shadow cast rightward from left pier across tunnel floor
            left_pier_shd = (x - 18) < max(4, (92 - y) // 2)
            if left_pier_shd:
                col = ink[0] if x < 22 else asph[0]
            else:
                # Subtle cohesive low-contrast shadowed asphalt/flagstone floor
                pat = ((x // 3) * 5 + (y // 2) * 7) % 5
                col = asph[1] if pat < 3 else (pav[0] if pat == 3 else asph[2])
            c.set(x, y, col)

    # 3B) Warm Guard-Shita Izakaya / Kiosk Atmosphere Tucked Deep Inside Vault (y=56..75)
    # Glowing Red Chochin Paper Lantern hanging under arch (x=25..28, y=58..64)
    c.hline(26, 27, 57, kuro[2])
    c.rect(25, 58, 28, 62, red[3])
    c.rect(26, 59, 27, 61, yel[5])
    c.set(25, 60, org[4]); c.set(28, 60, red[2])
    c.hline(26, 27, 63, kuro[2])
    # Soft warm red/amber glow halo around lantern on dark bulkhead
    for hx, hy in [(24, 59), (24, 60), (29, 59), (29, 60), (26, 64), (27, 64)]:
        c.set(hx, hy, brk[1])

    # Warm Tucked-Back Guard-Shita Shop Window & Wooden Noren Slit (x=33..58, y=56..69)
    # Timber transom header (y=56, x=32..59)
    c.hline(32, 59, 56, wood[3])
    # Warm golden caged bulkhead alley lamp above shop (x=44..47, y=55..57)
    c.hline(44, 47, 55, yel[4])
    c.set(45, 56, crm[6]); c.set(46, 56, yel[5])
    c.hline(43, 48, 57, org[2])

    # Left warm shoji/frosted glass window (x=33..43, y=58..66)
    c.rect(33, 58, 43, 66, dw[2])
    for wy in range(59, 66):
        for wx in range(34, 43):
            if wx in (37, 40) or wy == 62:
                c.set(wx, wy, wood[2])    # shoji lattice mullions
            else:
                c.set(wx, wy, yel[4] if wy < 62 else org[3])
    c.set(35, 60, crm[5]); c.set(38, 60, crm[5])

    # Right doorway w/ short warm rust-red noren curtain & warm interior slit (x=47..58, y=58..69)
    c.rect(47, 58, 58, 69, dw[1])
    # 3 short noren flaps at y=58..62
    for nx in (48, 52, 56):
        c.rect(nx, 58, nx + 2, 62, brk[3] if nx < 56 else brk[2])
        c.set(nx + 1, 60, crm[5])         # tiny shop crest dot
    # Warm golden interior floor glow peeking beneath noren (y=63..68, x=49..56)
    for wy in range(63, 69):
        for wx in range(49, 57):
            c.set(wx, wy, org[3] if (wy < 66 and 51 <= wx <= 54) else aka[2])

    # Subtle warm amber light spill on damp underpass floor right in front of shop (y=71..74, x=34..57)
    for fx in range(34, 58):
        if (fx % 2) == 0:
            c.set(fx, 71, cha[1])
        if 37 <= fx <= 54 and (fx % 3 != 0):
            c.set(fx, 72, brk[0])

    # Cast-iron street drainage grate centered in underpass floor (x=42..51, y=83..85)
    c.rect(42, 83, 51, 85, kuro[1])
    for gx in range(43, 51, 2):
        c.set(gx, 84, asph[0])

    # =========================================================================
    # ZONE 4: Heavy Chamfered Granite Pier Plinths & Ground Contact Shadow (y=86..95)
    # =========================================================================
    for px0, px1, is_left_pier in [(0, 18, True), (77, 95, False)]:
        # Sunlit 3/4 granite plinth top bevel at y=86
        c.hline(px0, px1, 86, stone[5] if is_left_pier else stone[4])
        if is_left_pier:
            c.set(18, 86, stone[3])
        else:
            c.set(77, 86, stone[5])

        # Coursed heavy granite foundation blocks (y=87..92)
        for y in range(87, 93):
            for x in range(px0, px1 + 1):
                if y == 92:
                    c.set(x, y, stone[0])
                elif (x in (9, 86)) and y < 92:
                    c.set(x, y, stone[1])  # vertical block joint
                elif y == 89:
                    c.set(x, y, pav[1])    # horizontal course joint
                elif is_left_pier and x == 18:
                    c.set(x, y, stone[1])
                elif (not is_left_pier) and x == 77:
                    c.set(x, y, stone[4] if y < 90 else stone[3])
                else:
                    c.set(x, y, stone[4] if (is_left_pier and y < 89) else pav[2])

        # Damp shrine/alley moss flecks along pier plinth base
        if is_left_pier:
            _paint_moss_cluster(c, 4, 91, 2)
            _paint_moss_cluster(c, 15, 91, 2)
        else:
            _paint_moss_cluster(c, 80, 91, 2)
            _paint_moss_cluster(c, 91, 91, 2)

    # Ground contact shadow under both piers & continuous dark alley shadow band (y=93..95)
    for y in range(93, 96):
        for x in range(96):
            if x <= 20 or x >= 77:
                c.shadow(x, y, inner=(y <= 94))
            elif y == 93:
                # Smooth shadow transition across underpass threshold
                c.set(x, y, asph[0] if x > 24 else ink[0])

    return c.save("jp-ogv2-prop-viaduct6.png")


def main() -> None:
    generated = [
        gen_roadsign(),
        gen_stairs_stone8(),
        gen_stairs_stone15(),
        gen_theatre_front8(),
        gen_vent_tower(),
        gen_viaduct6(),
    ]
    for p in generated:
        im = Image.open(p)
        print(f"Generated {p.name:34s} -> {im.size[0]}x{im.size[1]}")


if __name__ == "__main__":
    main()
