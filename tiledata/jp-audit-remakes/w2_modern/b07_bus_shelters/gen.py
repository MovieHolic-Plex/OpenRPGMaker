#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b07_bus_shelters.

Generates 6 Gold-standard 3/4 top-down RPG urban transit props for `modern-city`:
  1. mc-ogv2-prop-bus-shelter-a.png (32x48, 2x3) - Sleek Tokyo silver/sky-blue glass bus shelter
  2. mc-ogv2-prop-bus-shelter-b.png (32x48, 2x3) - Warm bronze-slate urban shelter w/ amber ad & wood bench
  3. mc-ogv2-prop-bus-shelter-c.png (32x48, 2x3) - Dark-charcoal/teal cantilevered shelter w/ LED strip
  4. mc-ogv2-prop-shelter-b.png     (48x48, 3x3) - Wide 3-tile transit waiting pavilion w/ dual benches & map
  5. mc-ogv2-prop-busstop-a.png     (16x48, 1x3) - Classic Japanese Toei-style round-top bus stop pole
  6. mc-ogv2-prop-taxi-stand-a.png  (16x48, 1x3) - Iconic Japanese illuminated yellow TAXI stand pole

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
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


def paint_skylight_pane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    style: str = "sky",
    purlin_y: int | None = None,
) -> None:
    """Render a 3/4 sloped glass roof bay with diagonal sky reflection & purlin bar."""
    glass, tile, cw, white = R["glass"], R["tile"], R["coolwhite"], R["white"]
    teal, ibushi, stone, cream, kuro = R["teal"], R["ibushi"], R["stone"], R["cream"], R["kuro"]

    for y in range(y0, y1 + 1):
        ry = y - y0
        h = max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            rx = x - x0
            # Inner inset shadow along top/left frame lip
            is_top_lip = (y == y0)
            # Two crisp diagonal sky reflection streaks across the glass bay
            d_val = rx + ry
            on_main_glint = d_val in (4, 5, 11)
            on_soft_glint = d_val in (3, 6, 10, 12)

            if style == "sky":
                if is_top_lip:
                    col = tile[2] if rx > 3 else tile[3]
                elif purlin_y is not None and y == purlin_y:
                    col = cw[4] if on_main_glint else tile[3]
                elif on_main_glint:
                    col = white[6] if ry < h // 2 else cw[5]
                elif on_soft_glint:
                    col = glass[6] if ry < (2 * h) // 3 else glass[5]
                else:
                    if ry < h // 3:
                        col = tile[5] if rx < 4 else tile[4]
                    elif ry < (2 * h) // 3:
                        col = glass[4] if rx < 5 else tile[3]
                    else:
                        col = glass[3] if rx < 4 else glass[2]
            elif style == "bronze":
                if is_top_lip:
                    col = ibushi[2]
                elif purlin_y is not None and y == purlin_y:
                    col = cream[4] if on_main_glint else ibushi[3]
                elif on_main_glint:
                    col = cream[6] if ry < h // 2 else cream[5]
                elif on_soft_glint:
                    col = ibushi[6] if ry < (2 * h) // 3 else stone[5]
                else:
                    if ry < h // 3:
                        col = ibushi[5] if rx < 4 else stone[4]
                    elif ry < (2 * h) // 3:
                        col = stone[3] if rx < 5 else ibushi[3]
                    else:
                        col = glass[2] if (rx + ry) % 2 == 0 else ibushi[2]
            else:  # "teal"
                if is_top_lip:
                    col = teal[1]
                elif purlin_y is not None and y == purlin_y:
                    col = teal[4] if on_main_glint else kuro[2]
                elif on_main_glint:
                    col = white[6] if ry < h // 2 else teal[5]
                elif on_soft_glint:
                    col = glass[6] if ry < h // 2 else teal[4]
                else:
                    if ry < h // 3:
                        col = teal[3] if rx < 5 else teal[2]
                    elif ry < (2 * h) // 3:
                        col = glass[3] if rx < 5 else teal[2]
                    else:
                        col = teal[1] if rx < 6 else glass[1]
            c.set(x, y, col)


def paint_vertical_glass(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tint: str = "blue",
    rail_y: int | None = None,
) -> None:
    """Render a vertical back windscreen glass panel with diagonal sheen & mid-rail."""
    glass, tile, cw, teal = R["glass"], R["tile"], R["coolwhite"], R["teal"]
    steel, cha, cream = R["steel"], R["cha"], R["cream"]

    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            rx = x - x0
            diag = rx + (ry // 2)
            if y == y0 or y == y0 + 1:
                # Deep under-canopy shadow across upper glass
                c.set(x, y, glass[0] if y == y0 else glass[1])
                continue
            if rail_y is not None and y in (rail_y, rail_y + 1):
                if tint == "bronze":
                    c.set(x, y, cha[4] if y == rail_y else cha[2])
                elif tint == "teal":
                    # Frosted safety dot band on frameless teal glass
                    if y == rail_y:
                        c.set(x, y, cw[4] if (x % 2 == 0) else teal[3])
                    else:
                        c.set(x, y, teal[2])
                else:
                    c.set(x, y, steel[5] if y == rail_y else steel[2])
                continue

            if diag in (5, 11):
                if tint == "bronze":
                    col = cream[4] if ry < 10 else glass[5]
                elif tint == "teal":
                    col = teal[5] if ry < 10 else teal[4]
                else:
                    col = cw[4] if ry < 9 else glass[5]
            elif diag in (4, 6, 10):
                col = teal[3] if tint == "teal" else glass[4]
            else:
                if ry < 6:
                    col = glass[1] if tint != "teal" else teal[0]
                elif ry < 13:
                    col = glass[2] if tint != "teal" else teal[1]
                else:
                    col = tile[2] if tint == "bronze" else glass[3]
            c.set(x, y, col)


# =============================================================================
# 1. mc-ogv2-prop-bus-shelter-a.png (32x48, 2x3)
#    Sleek Tokyo modern silver/sky-blue cantilevered glass-and-steel shelter
# =============================================================================
def gen_bus_shelter_a() -> Path:
    c = Canvas(32, 48)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    blue, navy, glass, tile, teal = R["blue"], R["navy"], R["glass"], R["tile"], R["teal"]
    pave, yel, org, red, grn = R["pavement"], R["yellow"], R["orange"], R["red"], R["green"]

    # --- Grounded platform curb pad & bottom-right contact shadow (y=40..46) ---
    for y in range(42, 47):
        for x in range(3, 31):
            if y == 46 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 29))
    for y in range(37, 43):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    # Paved shelter floor pad (x=2..28, y=40..44)
    for y in range(40, 45):
        for x in range(2, 29):
            if y == 44:
                c.set(x, y, pave[0])
            elif y == 43:
                c.set(x, y, pave[3] if (x % 7 != 0) else pave[2])
            elif y == 40:
                c.set(x, y, pave[1])
            else:
                c.set(x, y, pave[2] if ((x + y) % 5 != 0) else pave[1])

    # --- Rear Cantilevered Steel Columns & Glass Back Wall (y=19..43) ---
    c.rect(3, 19, 27, 20, navy[0])

    # Left & Right side glass wind-baffles (x=2, x=28, y=20..42)
    c.vline(2, 20, 42, glass[4])
    c.vline(28, 20, 42, glass[2])
    c.set(2, 24, cw[5]); c.set(2, 25, glass[6])

    # Structural brushed-steel columns: left x=3..4, center x=15..16, right x=26..27
    for px in (3, 15, 26):
        y_bot = 43 if px != 15 else 41
        for y in range(19, y_bot + 1):
            if y <= 20:
                c.set(px, y, steel[2])
                c.set(px + 1, y, steel[1])
            else:
                c.set(px, y, cw[4] if px == 3 else steel[5])
                c.set(px + 1, y, steel[2] if px != 26 else steel[1])
        # Stainless anchor baseplate
        c.set(px, y_bot, steel[4])
        c.set(px + 1, y_bot, steel[1])
    c.vline(1, 20, 42, steel[1])
    c.vline(29, 20, 42, steel[0])

    # --- Left Bay (x=5..14, y=21..38): Backlit Tokyo Route Timetable & Map Lightbox ---
    c.rect(5, 21, 14, 38, steel[3])
    c.hline(5, 14, 21, steel[5])
    c.vline(5, 21, 38, steel[4])
    c.vline(14, 21, 38, steel[1])
    c.hline(5, 14, 38, steel[1])

    # Illuminated backlit display screen (x=6..13, y=22..37)
    c.rect(6, 22, 13, 37, white[6])
    # Sky-blue Toei/Tokyo Bus header bar (y=22..23)
    c.hline(6, 13, 22, blue[4])
    c.hline(6, 13, 23, blue[3])
    c.set(6, 22, white[6]); c.set(7, 22, yel[5])  # bus route emblem
    c.set(11, 22, white[5]); c.set(12, 22, white[6])

    # Multi-line colored bus/metro route map (x=6..9, y=24..30)
    c.set(6, 25, org[4]); c.set(7, 26, org[4]); c.set(8, 27, org[3]); c.set(9, 28, org[4])
    c.set(9, 24, blue[4]); c.set(8, 25, blue[4]); c.set(7, 27, blue[4]); c.set(6, 28, blue[3])
    c.set(6, 29, grn[4]); c.set(7, 29, grn[3]); c.set(8, 29, teal[3]); c.set(9, 30, grn[4])
    c.set(7, 26, red[3])  # red transfer hub dot

    # Timetable columns on right & lower half (x=10..13 y=24..30, x=6..13 y=31..37)
    c.set(10, 24, blue[4]); c.set(11, 24, teal[3]); c.set(12, 24, org[4])
    for ty in range(25, 31):
        for tx in range(10, 14):
            c.set(tx, ty, cw[2] if ((tx + ty) % 2 == 0) else white[5])
    c.hline(6, 13, 31, blue[4])  # departure schedule divider bar
    for ty in range(32, 37):
        for tx in range(6, 14):
            if tx in (8, 11):
                c.set(tx, ty, cw[4])
            elif ty == 32:
                c.set(tx, ty, blue[3] if tx < 9 else teal[3])
            else:
                c.set(tx, ty, cw[2] if ((tx + ty) % 2 == 0) else white[6])

    # --- Right Bay (x=17..25, y=21..39): Tempered Tinted Glass Back Screen ---
    paint_vertical_glass(c, 17, 21, 25, 39, tint="blue", rail_y=29)
    # Stainless glass spider-fittings
    for gx, gy in [(17, 22), (25, 22), (17, 38), (25, 38)]:
        c.set(gx, gy, steel[6])

    # --- Slim Cantilevered Silver & Sky-Blue Waiting Bench (x=10..26, y=34..43) ---
    # Bench cast shadow on platform
    c.hline(11, 26, 42, pave[0])
    c.hline(12, 26, 43, R["ink"][0])
    # Brushed steel legs (x=12, 18, 24, y=41..43)
    for lx in (12, 18, 24):
        c.vline(lx, 41, 43, steel[5])
        c.vline(lx + 1, 41, 43, steel[1])

    # Slim perforated sky-blue & silver backrest (x=11..25, y=34..36)
    c.hline(11, 25, 34, cw[5])
    c.set(11, 34, white[6]); c.set(25, 34, steel[4])
    for x in range(11, 26):
        c.set(x, 35, blue[5] if (x % 2 == 0) else tile[5])
        c.set(x, 36, blue[3] if (x % 2 == 0) else tile[3])
    c.hline(11, 25, 37, navy[0])  # gap between backrest & seat

    # 3/4 Seat plane (x=10..26, y=38..40) with silver seat-divider loops
    for x in range(10, 27):
        if x in (10, 26):
            # Curved brushed-steel outer armrests
            c.set(x, 36, steel[5] if x == 10 else steel[3])
            c.set(x, 37, steel[4] if x == 10 else steel[2])
            c.set(x, 38, cw[5] if x == 10 else steel[3])
            c.set(x, 39, steel[3] if x == 10 else steel[1])
            c.set(x, 40, steel[1])
        elif x in (15, 21):
            # Individual seat-divider chrome bars
            c.set(x, 38, white[6])
            c.set(x, 39, steel[5])
            c.set(x, 40, steel[2])
        else:
            c.set(x, 38, cw[5] if x < 20 else cw[4])
            c.set(x, 39, tile[5] if x < 19 else tile[4])
            c.set(x, 40, blue[3] if x < 19 else blue[2])

    # --- 3/4 Sloped Silver & Sky-Glass Canopy Roof (x=1..30, y=3..18) ---
    # Rear chamfered top edge (y=3..4)
    c.hline(3, 28, 3, steel[2])
    c.hline(4, 24, 3, steel[3])
    c.hline(2, 29, 4, cw[5])
    c.set(2, 4, steel[3]); c.set(28, 4, steel[4]); c.set(29, 4, steel[1])

    # Canopy side frames & rafters (y=5..14, x=1..30)
    for y in range(5, 15):
        c.set(1, y, steel[2] if y < 11 else steel[1])
        c.set(2, y, cw[5] if y < 11 else steel[5])
        c.set(29, y, steel[3])
        c.set(30, y, steel[0])
        # Two structural interior silver rafters at x=11 and x=20
        c.set(11, y, cw[4] if y < 10 else steel[5])
        c.set(20, y, steel[5] if y < 10 else steel[4])

    # 3 Tempered Sky-Glass Roof Bays (3..10, 12..19, 21..28, y=5..14)
    paint_skylight_pane(c, 3, 5, 10, 14, style="sky", purlin_y=9)
    paint_skylight_pane(c, 12, 5, 19, 14, style="sky", purlin_y=9)
    paint_skylight_pane(c, 21, 5, 28, 14, style="sky", purlin_y=9)

    # --- Front Fascia Band (y=15..18, x=1..30) ---
    # y=15: Brushed aluminum front eave nose
    c.hline(1, 30, 15, steel[5])
    c.hline(2, 21, 15, cw[5])
    c.set(1, 15, steel[3]); c.set(30, 15, steel[0])

    # y=16: Crisp Tokyo sky-blue/aqua transit header stripe
    c.hline(2, 29, 16, blue[5])
    c.hline(2, 16, 16, glass[5])
    c.set(1, 16, blue[2]); c.set(30, 16, navy[0])
    # Glowing white bus badge on left (x=3..5) & yellow bay number on right (x=26..27)
    c.set(3, 16, white[6]); c.set(4, 16, white[6]); c.set(5, 16, teal[4])
    c.set(26, 16, yel[5]); c.set(27, 16, yel[4])

    # y=17: Deep cobalt route fascia with crisp white lettering pixels
    c.hline(2, 29, 17, blue[3])
    c.hline(21, 29, 17, blue[2])
    c.set(1, 17, navy[1]); c.set(30, 17, navy[0])
    c.set(3, 17, teal[4]); c.set(4, 17, white[5])
    for tx in (7, 8, 10, 12, 13, 15, 17, 18):
        c.set(tx, 17, white[6] if tx < 14 else cw[4])
    c.set(26, 17, org[4]); c.set(27, 17, org[3])

    # y=18: Dark navy/steel bottom soffit rim
    c.hline(2, 29, 18, navy[1])
    c.set(1, 18, navy[0]); c.set(29, 18, navy[0]); c.set(30, 18, steel[0])

    return c.save("mc-ogv2-prop-bus-shelter-a.png")


# =============================================================================
# 2. mc-ogv2-prop-bus-shelter-b.png (32x48, 2x3)
#    Warm bronze-slate frame, amber-lit route ad panel, slatted wood bench
# =============================================================================
def gen_bus_shelter_b() -> Path:
    c = Canvas(32, 48)
    ibushi, cha, stone, pave = R["ibushi"], R["cha"], R["stone"], R["pavement"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream, yel, org, red, brk = R["cream"], R["yellow"], R["orange"], R["red"], R["brick"]
    glass, white = R["glass"], R["white"]

    # --- Grounded contact shadow & warm flagstone/pavement pad (y=40..46) ---
    for y in range(42, 47):
        for x in range(3, 31):
            if y == 46 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 29))
    for y in range(36, 43):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    for y in range(40, 45):
        for x in range(2, 29):
            if y == 44:
                c.set(x, y, pave[0])
            elif y == 43:
                c.set(x, y, stone[2] if (x % 6 != 0) else pave[1])
            elif y == 40:
                c.set(x, y, pave[1])
            else:
                c.set(x, y, pave[2] if ((x + y) % 4 != 0) else stone[2])

    # Warm amber floor glow spilled in front of the right ad lightbox!
    c.hline(20, 27, 43, cream[2])
    c.hline(21, 26, 42, stone[3])

    # --- Warm Bronze-Slate Pillars & Framed Glass Rain Screen (y=19..43) ---
    c.rect(3, 19, 28, 20, cha[0])
    c.vline(1, 20, 42, ibushi[0])

    # Structural bronze-slate posts: left x=2..3, center x=17..18
    for px in (2, 17):
        for y in range(19, 44):
            c.set(px, y, cha[4] if px == 2 else ibushi[4])
            c.set(px + 1, y, ibushi[2] if y > 20 else ibushi[1])
        c.set(px, 43, cha[5]); c.set(px + 1, 43, ibushi[1])

    # Divided Glass Rain Screen (left & center: x=4..9 and x=11..16, y=21..39)
    paint_vertical_glass(c, 4, 21, 9, 39, tint="bronze", rail_y=29)
    paint_vertical_glass(c, 11, 21, 16, 39, tint="bronze", rail_y=29)
    # Slim bronze mullion dividing the two glass panes at x=10
    c.vline(10, 21, 39, ibushi[3])
    c.set(10, 29, cha[5]); c.set(10, 30, cha[3])
    # Bronze spider-fittings
    for gx, gy in [(4, 22), (9, 22), (11, 22), (16, 22)]:
        c.set(gx, gy, cha[5])

    # --- Right Bay (x=19..28, y=20..43): Full-Height Amber-Lit Route Ad Panel (Mupi) ---
    c.rect(19, 20, 28, 43, cha[1])
    c.hline(19, 28, 20, cha[4])
    c.vline(19, 20, 43, cha[3])
    c.vline(28, 20, 43, cha[0])
    c.hline(19, 28, 42, ibushi[1])
    c.hline(19, 28, 43, cha[0])

    # Glowing backlit amber/cream poster interior (x=20..27, y=22..40)
    c.rect(20, 22, 27, 40, cream[6])
    # Top amber transit route header (y=22..24)
    c.hline(20, 27, 22, org[4])
    c.hline(20, 27, 23, org[5])
    c.set(21, 22, yel[5]); c.set(22, 22, white[6])
    c.set(25, 23, cha[1]); c.set(26, 23, yel[5])
    c.hline(20, 27, 24, yel[4])

    # Warm autumn/city graphic artwork inside backlit poster (y=25..35)
    for py in range(25, 36):
        for px in range(20, 28):
            if px in (20, 27):
                c.set(px, py, yel[5] if py < 31 else cream[5])
            else:
                c.set(px, py, cream[6] if py < 30 else yel[5])
    # Stylized glowing crimson/amber sun & city silhouette motif inside ad
    for ax, ay, acol in [
        (23, 26, org[4]), (24, 26, org[4]),
        (22, 27, org[4]), (23, 27, red[4]), (24, 27, red[3]), (25, 27, org[4]),
        (22, 28, org[5]), (23, 28, red[3]), (24, 28, brk[4]), (25, 28, org[4]),
        (23, 29, org[4]), (24, 29, org[3]),
        # City skyline / coffee silhouette bars at y=31..34
        (21, 32, cha[3]), (22, 31, cha[2]), (22, 32, cha[3]),
        (24, 30, brk[3]), (24, 31, brk[2]), (24, 32, cha[2]),
        (25, 31, org[3]), (25, 32, cha[3]), (26, 32, cha[2]),
        (21, 33, org[4]), (22, 33, org[3]), (23, 33, yel[4]), (24, 33, org[3]), (25, 33, org[4]),
    ]:
        c.set(ax, ay, acol)

    # Lower route sequence & timetable strip inside lightbox (y=36..40)
    c.hline(20, 27, 36, cha[2])
    c.set(21, 37, org[4]); c.set(23, 37, org[4]); c.set(25, 37, org[4])
    for ty in range(38, 41):
        for tx in range(20, 28):
            c.set(tx, ty, stone[3] if ((tx + ty) % 2 == 0) else cream[5])

    # --- Slatted Cedar Wood Waiting Bench (x=4..18, y=34..43, Gold bench style) ---
    # Bench floor shadow
    c.hline(5, 18, 42, pave[0])
    c.hline(5, 18, 43, R["ink"][0])

    # Cast-bronze/iron bench end frames & center leg (x=4, 11, 18)
    for lx in (4, 11, 18):
        c.vline(lx, 41, 43, ibushi[4] if lx != 18 else ibushi[2])
    for ax in (4, 18):
        c.set(ax, 35, ibushi[4] if ax == 4 else ibushi[2])
        c.set(ax, 36, ibushi[2] if ax == 4 else ibushi[1])
        c.set(ax, 37, cha[1])
        c.set(ax, 38, ibushi[5] if ax == 4 else ibushi[3])
        c.set(ax, 39, ibushi[3] if ax == 4 else ibushi[1])
        c.set(ax, 40, ibushi[1])

    # 2 Warm cedar backrest slats (y=34..35 and y=36..37, x=5..17)
    for x in range(5, 18):
        grain = (x % 4 == 0)
        c.set(x, 34, cedar[6] if (x < 14 and not grain) else cedar[5])
        c.set(x, 35, wood[4] if not grain else wood[3])
        c.set(x, 36, cedar[5] if x < 14 else cedar[4])
        c.set(x, 37, dw[1])  # shadow gap under backrest

    # 3/4 Slatted wooden seat plane (y=38..40, x=5..17)
    for x in range(5, 18):
        grain = ((x + 2) % 4 == 0)
        c.set(x, 38, cedar[6] if x < 15 else cedar[5])
        c.set(x, 39, wood[5] if not grain else wood[4])
        c.set(x, 40, cedar[5] if x < 14 else cedar[4])
        c.set(x, 41, wood[2] if x != 11 else ibushi[2])

    # --- Warm Bronze-Slate & Smoked-Glass 3/4 Canopy Roof (x=1..30, y=3..18) ---
    c.hline(3, 28, 3, ibushi[1])
    c.hline(4, 23, 3, cha[2])
    c.hline(2, 29, 4, cha[5])
    c.set(2, 4, ibushi[3]); c.set(28, 4, cha[3]); c.set(29, 4, ibushi[1])

    for y in range(5, 15):
        c.set(1, y, ibushi[1])
        c.set(2, y, cha[5] if y < 10 else ibushi[5])
        c.set(29, y, cha[2])
        c.set(30, y, cha[0])
        # Interior bronze-slate rafters at x=11 and x=20
        c.set(11, y, cha[4] if y < 10 else ibushi[4])
        c.set(20, y, ibushi[4] if y < 10 else cha[3])

    paint_skylight_pane(c, 3, 5, 10, 14, style="bronze", purlin_y=9)
    paint_skylight_pane(c, 12, 5, 19, 14, style="bronze", purlin_y=9)
    paint_skylight_pane(c, 21, 5, 28, 14, style="bronze", purlin_y=9)

    # --- Warm Bronze & Amber-Lit Fascia Band (y=15..18, x=1..30) ---
    c.hline(1, 30, 15, ibushi[5])
    c.hline(2, 20, 15, cha[6])
    c.set(1, 15, ibushi[3]); c.set(30, 15, cha[0])

    c.rect(1, 16, 30, 17, ibushi[1])
    c.vline(1, 16, 17, cha[1]); c.vline(30, 16, 17, cha[0])
    # Inset amber-lit route strip across fascia (x=4..26, y=16..17)
    c.hline(4, 26, 16, org[4])
    c.hline(5, 18, 16, yel[5])
    c.hline(4, 26, 17, org[3])
    # Station glyphs & route badge inside amber strip
    c.set(5, 16, white[6]); c.set(6, 16, org[5]); c.set(5, 17, yel[4])
    for gx in (9, 10, 12, 14, 15, 17, 19, 21):
        c.set(gx, 17, cream[6] if gx < 17 else yel[5])
    c.set(24, 16, yel[5]); c.set(25, 16, yel[5])
    c.set(24, 17, org[5]); c.set(25, 17, red[3])

    c.hline(2, 29, 18, cha[0])
    c.set(1, 18, ibushi[0]); c.set(30, 18, cha[0])

    return c.save("mc-ogv2-prop-bus-shelter-b.png")


# =============================================================================
# 3. mc-ogv2-prop-bus-shelter-c.png (32x48, 2x3)
#    Modern dark-charcoal/teal glass cantilevered shelter w/ LED transit strip
# =============================================================================
def gen_bus_shelter_c() -> Path:
    c = Canvas(32, 48)
    kuro, steel, cw, white = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    teal, glass, blue, navy = R["teal"], R["glass"], R["blue"], R["navy"]
    pave, asph, yel, org = R["pavement"], R["asphalt"], R["yellow"], R["orange"]

    # --- Crisp Floor Shadow & Modern Dark Slate Curb Pad (y=40..46) ---
    for y in range(42, 47):
        for x in range(3, 31):
            if y == 46 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 29))
    for y in range(38, 43):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    for y in range(40, 45):
        for x in range(3, 29):
            if y == 44:
                c.set(x, y, asph[0])
            elif y == 43:
                c.set(x, y, pave[2] if (x % 8 != 0) else pave[1])
            elif y == 40:
                c.set(x, y, asph[1])
            else:
                c.set(x, y, asph[2] if ((x + y) % 5 != 0) else pave[1])

    # --- Cantilevered Dark-Charcoal H-Columns & Frameless Teal Glass Wall (y=20..42) ---
    c.rect(4, 20, 27, 20, kuro[0])

    # Frameless emerald-teal laminated glass windscreen (x=3..28, y=21..39)
    paint_vertical_glass(c, 3, 21, 28, 39, tint="teal", rail_y=29)
    # Crisp vertical polished teal glass edges on floating outer wings!
    c.vline(3, 21, 39, teal[4])
    c.set(3, 23, teal[5]); c.set(3, 24, white[6])
    c.vline(28, 21, 39, teal[2])

    # Twin heavy cantilevered dark-charcoal H-columns behind/clamping glass (x=6..7, x=24..25)
    for px in (6, 24):
        for y in range(20, 43):
            c.set(px, y, kuro[4] if px == 6 else kuro[3])
            c.set(px + 1, y, kuro[1] if y > 21 else kuro[0])
        # Anchor footplate
        c.set(px - 1, 42, kuro[2])
        c.set(px, 42, kuro[5])
        c.set(px + 1, 42, kuro[1])
        # Stainless glass clamp brackets
        c.set(px - 1, 23, steel[5]); c.set(px - 1, 35, steel[5])

    # Compact Smart-Transit Digital Timetable Card on Left Column (x=5..10, y=23..33)
    c.rect(5, 23, 10, 33, kuro[1])
    c.hline(5, 10, 23, kuro[4])
    c.rect(6, 24, 9, 32, cw[5])
    c.hline(6, 9, 24, teal[4])
    c.set(6, 24, white[6])
    c.set(6, 26, blue[4]); c.set(7, 26, teal[3]); c.set(8, 27, teal[4]); c.set(9, 27, blue[3])
    for ty in range(29, 33):
        for tx in range(6, 10):
            c.set(tx, ty, cw[2] if ((tx + ty) % 2 == 0) else white[6])

    # --- Blue-Accent Ergonomic Commuter Bench (x=7..24, y=35..43) ---
    # Crisp bench shadow on dark slate floor
    c.hline(8, 25, 42, asph[0])
    c.hline(8, 25, 43, R["ink"][0])

    # Dark-charcoal pedestal legs (x=9..10 and x=21..22, y=41..43)
    for lx in (9, 21):
        c.vline(lx, 41, 43, kuro[4])
        c.vline(lx + 1, 41, 43, kuro[1])
    # Dark-charcoal support beam under seats
    c.hline(7, 24, 37, kuro[1])
    c.hline(7, 24, 40, kuro[1])

    # 3 Molded Cobalt-Blue & Teal-Trimmed Commuter Seats: (7..11), (13..18), (20..24)
    seat_spans = [(7, 11), (13, 18), (20, 24)]
    for sx0, sx1 in seat_spans:
        # Low ergonomic lumbar backrest (y=35..36)
        c.hline(sx0, sx1, 35, teal[4])
        c.set(sx0, 35, teal[5]); c.set(sx1, 35, blue[4])
        c.hline(sx0, sx1, 36, blue[3])
        # 3/4 Contoured blue seat pan (y=38..40)
        for sx in range(sx0, sx1 + 1):
            c.set(sx, 38, blue[5] if sx < sx1 else blue[4])
            c.set(sx, 39, blue[4] if sx < sx1 else blue[3])
            c.set(sx, 40, navy[2] if sx < sx1 else navy[1])
        c.set(sx0, 38, cw[4])  # top-left specular corner on each molded seat

    # Dark-charcoal armrests between seats (x=12, x=19)
    for ax in (12, 19):
        c.set(ax, 36, kuro[3])
        c.set(ax, 38, kuro[5])
        c.set(ax, 39, kuro[2])
        c.set(ax, 40, kuro[0])

    # --- Clean Cantilevered Dark-Charcoal & Teal-Glass Canopy Roof (x=1..30, y=3..19) ---
    c.hline(2, 29, 3, kuro[1])
    c.hline(3, 22, 3, kuro[2])
    c.hline(1, 30, 4, kuro[5])
    c.set(1, 4, kuro[2]); c.set(29, 4, kuro[3]); c.set(30, 4, kuro[0])

    for y in range(5, 15):
        c.set(1, y, kuro[1])
        c.set(2, y, kuro[4] if y < 11 else kuro[3])
        c.set(29, y, kuro[2])
        c.set(30, y, kuro[0])
        # Central dark-charcoal cantilevered spine girder (x=15..16)
        c.set(15, y, kuro[4] if y < 10 else kuro[3])
        c.set(16, y, kuro[2])

    # 2 Wide Teal-Glass Roof Panels (x=3..14 and x=17..28, y=5..14)
    paint_skylight_pane(c, 3, 5, 14, 14, style="teal", purlin_y=9)
    paint_skylight_pane(c, 17, 5, 28, 14, style="teal", purlin_y=9)

    # --- Glowing Digital Transit Display Strip (y=15..19, x=1..30) ---
    c.hline(1, 30, 15, teal[4])
    c.hline(2, 18, 15, teal[5])
    c.set(1, 15, kuro[3]); c.set(29, 15, teal[3]); c.set(30, 15, kuro[0])

    # Recessed dark LED fascia housing (y=16..18, x=1..30)
    c.rect(1, 16, 30, 18, kuro[0])
    c.vline(1, 16, 18, kuro[2])
    c.rect(2, 16, 28, 18, navy[0])

    # Left glowing emerald-teal bus emblem (x=3..5, y=16..18)
    c.rect(3, 16, 5, 18, teal[3])
    c.set(3, 16, teal[5]); c.set(4, 16, white[6]); c.set(4, 17, cw[5])
    c.set(3, 18, yel[5]); c.set(5, 18, yel[4])

    # Center live LED arrival matrix (amber route number + cyan-teal arrival text)
    for lx, ly, lcol in [
        (8, 16, org[4]), (9, 16, yel[5]), (8, 17, yel[5]), (9, 17, org[4]), (8, 18, org[3]), (9, 18, yel[4]),
        (12, 17, teal[5]), (13, 17, teal[4]), (15, 16, cw[5]), (15, 17, teal[5]),
        (17, 17, teal[4]), (18, 17, teal[5]), (20, 16, yel[5]), (21, 17, yel[4]), (20, 18, org[4]),
    ]:
        c.set(lx, ly, lcol)

    # Right cobalt bay badge (x=25..27, y=16..18)
    c.rect(25, 16, 27, 18, blue[4])
    c.set(26, 17, white[6]); c.set(27, 18, blue[2])

    # Bottom soffit edge y=19
    c.hline(1, 30, 19, kuro[0])
    c.hline(2, 28, 19, kuro[1])

    return c.save("mc-ogv2-prop-bus-shelter-c.png")


# =============================================================================
# 4. mc-ogv2-prop-shelter-b.png (48x48, 3x3)
#    Wide 3-tile urban transit waiting pavilion w/ 30% roof, dual benches & map
# =============================================================================
def gen_shelter_b() -> Path:
    c = Canvas(48, 48)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    glass, tile, teal, blue, navy = R["glass"], R["tile"], R["teal"], R["blue"], R["navy"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    pave, yel, org, red, grn, kuro = R["pavement"], R["yellow"], R["orange"], R["red"], R["green"], R["kuro"]

    # --- Grounded Pavilion Platform & Bottom-Right Contact Shadow (y=40..46) ---
    for y in range(42, 47):
        for x in range(3, 47):
            if y == 46 and (x < 5 or x > 45):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 45))
    for y in range(37, 43):
        c.shadow(45, y, inner=True)
        c.shadow(46, y, inner=False)

    # Wide granite-paved transit platform apron (x=2..44, y=40..44)
    for y in range(40, 45):
        for x in range(2, 45):
            if y == 44:
                c.set(x, y, pave[0])
            elif y == 43:
                # Subtle Tokyo yellow tactile paving strip segments near front edge!
                if 6 <= x <= 40 and (x % 3 != 0):
                    c.set(x, y, yel[3] if x < 30 else yel[2])
                else:
                    c.set(x, y, pave[3] if (x % 8 != 0) else pave[2])
            elif y == 40:
                c.set(x, y, pave[1])
            else:
                c.set(x, y, pave[2] if ((x + y) % 6 != 0) else pave[3])

    # --- Pavilion Back Glass Walls & 4 Cylindrical Stainless Support Pillars (y=20..43) ---
    c.rect(3, 20, 44, 21, navy[0])
    c.vline(2, 20, 42, glass[4])
    c.vline(45, 20, 42, steel[0])

    # Left & Right Tempered Glass Pavilion Bays (x=5..16 and x=31..42, y=21..39)
    paint_vertical_glass(c, 5, 21, 10, 39, tint="blue", rail_y=29)
    paint_vertical_glass(c, 12, 21, 16, 39, tint="blue", rail_y=29)
    c.vline(11, 21, 39, steel[4])
    c.set(11, 29, cw[5])

    paint_vertical_glass(c, 31, 21, 36, 39, tint="blue", rail_y=29)
    paint_vertical_glass(c, 38, 21, 42, 39, tint="blue", rail_y=29)
    c.vline(37, 21, 39, steel[4])
    c.set(37, 29, cw[5])

    # 4 Gleaming Cylindrical Stainless-Steel Support Pillars (x=3..4, 17..18, 29..30, 43..44)
    for px in (3, 17, 29, 43):
        for y in range(20, 44):
            if y in (20, 21):
                c.set(px, y, steel[3])
                c.set(px + 1, y, steel[1])
            else:
                c.set(px, y, cw[5] if px < 35 else steel[6])
                c.set(px + 1, y, steel[3] if px < 35 else steel[2])
        # Flanged stainless column baseplate
        c.set(px, 43, cw[4])
        c.set(px + 1, 43, steel[1])

    # --- Centerpiece (x=19..28, y=21..41): Illuminated City Transit Map Lightbox ---
    c.rect(19, 21, 28, 41, steel[2])
    c.hline(19, 28, 21, steel[5])
    c.vline(19, 21, 41, steel[5])
    c.vline(28, 21, 41, steel[1])
    c.rect(19, 39, 28, 41, steel[1])  # brushed dark steel lower pedestal kickplate
    c.hline(20, 27, 39, steel[3])

    # Glowing white backlit city transit map display (x=20..27, y=22..38)
    c.rect(20, 22, 27, 38, white[6])
    # Dual-tone Tokyo Metro/Bus header bar (y=22..23)
    c.hline(20, 24, 22, blue[4])
    c.hline(25, 27, 22, org[4])
    c.hline(20, 27, 23, teal[3])
    c.set(21, 22, white[6]); c.set(26, 22, yel[5])

    # City Transit Loop & Radial Lines inside map (x=20..27, y=24..32)
    # Green loop line (Yamanote-inspired)
    for lx, ly in [(22, 25), (23, 25), (24, 25), (21, 26), (25, 26), (21, 27), (25, 27),
                   (21, 28), (25, 28), (22, 29), (23, 29), (24, 29)]:
        c.set(lx, ly, grn[4])
    # Blue cross-town line & Orange express line
    for bx, by in [(20, 27), (22, 27), (24, 27), (26, 27), (27, 26)]:
        c.set(bx, by, blue[4])
    for ox, oy in [(20, 30), (21, 29), (23, 27), (25, 25), (26, 24)]:
        c.set(ox, oy, org[4])
    # Red central "You Are Here" transfer hub at (23, 27)
    c.set(23, 27, red[3]); c.set(23, 26, white[6])
    # River / bay water strip on bottom-right of map
    c.set(26, 30, tile[5]); c.set(27, 30, tile[4]); c.set(26, 31, tile[5]); c.set(27, 31, tile[5])

    # Lower route timetable columns (y=33..38)
    c.hline(20, 27, 33, blue[4])
    for ty in range(34, 39):
        for tx in range(20, 28):
            if tx == 23:
                c.set(tx, ty, cw[4])
            elif ty == 34:
                c.set(tx, ty, teal[3] if tx < 23 else org[4])
            else:
                c.set(tx, ty, cw[2] if ((tx + ty) % 2 == 0) else white[6])

    # --- Dual Wood & Brushed-Steel Waiting Benches (Left x=5..16, Right x=31..42, y=34..43) ---
    for bx0, bx1 in [(5, 16), (31, 42)]:
        # Bench shadow on platform
        c.hline(bx0 + 1, bx1, 42, pave[0])
        # Stainless bench legs
        for lx in (bx0 + 1, bx1 - 1):
            c.vline(lx, 41, 42, steel[5] if lx == bx0 + 1 else steel[3])
        # Brushed steel end armrests
        for ax in (bx0, bx1):
            is_l = (ax == bx0)
            c.set(ax, 35, cw[5] if is_l else steel[4])
            c.set(ax, 36, steel[4] if is_l else steel[2])
            c.set(ax, 37, steel[2])
            c.set(ax, 38, cw[5] if is_l else steel[4])
            c.set(ax, 39, steel[3] if is_l else steel[2])
            c.set(ax, 40, steel[1])

        # Warm cedar backrest slats (y=34..36) & recessed gap (y=37)
        for sx in range(bx0 + 1, bx1):
            grain = (sx % 4 == 0)
            c.set(sx, 34, cedar[6] if not grain else cedar[5])
            c.set(sx, 35, wood[4] if not grain else wood[3])
            c.set(sx, 36, cedar[5])
            c.set(sx, 37, dw[1])
            # 3/4 Slatted cedar seat (y=38..40) + wood apron (y=41)
            c.set(sx, 38, cedar[6] if sx < bx1 - 2 else cedar[5])
            c.set(sx, 39, wood[5] if ((sx + 1) % 3 != 0) else cedar[4])
            c.set(sx, 40, cedar[5] if sx < bx1 - 2 else cedar[4])
            c.set(sx, 41, wood[2])

    # --- Spacious Sloped Metal-and-Glass Canopy (x=1..46, y=3..19; 32% roof top!) ---
    # Rear perspective taper (y=3..4)
    c.hline(4, 43, 3, steel[2])
    c.hline(5, 34, 3, steel[3])
    c.hline(2, 45, 4, cw[5])
    c.set(2, 4, steel[3]); c.set(44, 4, steel[4]); c.set(45, 4, steel[1])

    # Canopy structural frame, central double spine (x=23..24) & rafters (x=12, x=35)
    for y in range(5, 16):
        c.set(1, y, steel[2] if y < 11 else steel[1])
        c.set(2, y, cw[5] if y < 11 else steel[5])
        c.set(45, y, steel[3])
        c.set(46, y, steel[0])
        c.set(12, y, cw[4] if y < 11 else steel[5])
        c.set(23, y, cw[5] if y < 11 else steel[5])
        c.set(24, y, steel[4] if y < 11 else steel[3])
        c.set(35, y, steel[5] if y < 11 else steel[4])

    # 4 Wide Skylight Glass Bays (3..11, 13..22, 25..34, 36..44, y=5..15)
    paint_skylight_pane(c, 3, 5, 11, 15, style="sky", purlin_y=10)
    paint_skylight_pane(c, 13, 5, 22, 15, style="sky", purlin_y=10)
    paint_skylight_pane(c, 25, 5, 34, 15, style="sky", purlin_y=10)
    paint_skylight_pane(c, 36, 5, 44, 15, style="sky", purlin_y=10)

    # --- Pavilion Fascia & Electronic Bus-Bay Header (y=16..19, x=1..46) ---
    c.hline(1, 46, 16, steel[5])
    c.hline(2, 32, 16, cw[5])
    c.set(1, 16, steel[3]); c.set(46, 16, steel[0])

    # y=17..18: Emerald-teal & cobalt-blue transit fascia
    c.hline(2, 45, 17, teal[4])
    c.hline(2, 24, 17, glass[5])
    c.hline(2, 45, 18, blue[3])
    c.hline(32, 45, 18, blue[2])
    c.vline(1, 17, 18, navy[1]); c.vline(46, 17, 18, navy[0])

    # Left terminal bus pictogram badge (x=4..7, y=17..18)
    c.rect(4, 17, 6, 18, white[6])
    c.set(5, 17, blue[4]); c.set(7, 17, teal[5])

    # Central wide electronic LED arrival board (x=16..31, y=17..18)
    c.rect(16, 17, 31, 18, kuro[0])
    for lx, ly, lcol in [
        (17, 17, org[4]), (18, 17, yel[5]), (17, 18, yel[4]), (18, 18, org[4]),
        (20, 17, teal[5]), (21, 18, teal[4]), (23, 17, cw[5]), (24, 17, teal[5]),
        (26, 18, teal[4]), (28, 17, yel[5]), (29, 17, org[4]), (30, 18, yel[5]),
    ]:
        c.set(lx, ly, lcol)

    # Right yellow bay number badge [B2] (x=41..43, y=17..18)
    c.rect(41, 17, 43, 18, yel[5])
    c.set(42, 18, org[4]); c.set(43, 18, yel[4])

    # y=19: Under-canopy soffit shadow lip
    c.hline(2, 45, 19, navy[1])
    c.set(1, 19, navy[0]); c.set(45, 19, navy[0]); c.set(46, 19, steel[0])

    return c.save("mc-ogv2-prop-shelter-b.png")


# =============================================================================
# 5. mc-ogv2-prop-busstop-a.png (16x48, 1x3)
#    Classic Japanese round-top Toei-style sidewalk bus stop sign pole
# =============================================================================
def gen_busstop_a() -> Path:
    c = Canvas(16, 48)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    conc, stone = R["concrete"], R["stone"]
    blue, navy, teal, glass = R["blue"], R["navy"], R["teal"], R["glass"]
    org, yel = R["orange"], R["yellow"]

    # --- Ground Contact Shadow (bottom-right ellipse x=4..14, y=43..46) ---
    for y in range(43, 47):
        for x in range(4, 15):
            if y == 43 and x < 11:
                continue
            if y == 46 and (x < 6 or x > 13):
                continue
            if y == 44 and x > 13:
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 12))

    # --- Weighted Round Concrete & Cast-Iron Pedestal (x=3..12, y=38..44) ---
    # Cast-iron pole socket collar (x=6..9, y=38..39)
    c.set(6, 38, steel[5]); c.set(7, 38, cw[4]); c.set(8, 38, steel[2]); c.set(9, 38, steel[0])
    # 3/4 Top circular concrete drum surface (y=39..41)
    c.hline(4, 11, 39, conc[5])
    c.set(4, 39, conc[3]); c.set(10, 39, conc[4]); c.set(11, 39, conc[2])
    c.hline(3, 12, 40, conc[5])
    c.set(3, 40, conc[4]); c.set(5, 40, conc[6]); c.set(6, 40, conc[6])
    c.set(11, 40, conc[3]); c.set(12, 40, conc[1])
    # Pole socket shadow in center of top face
    c.set(7, 39, steel[4]); c.set(8, 39, steel[1]); c.set(9, 40, conc[3])
    c.hline(3, 12, 41, conc[6])
    c.set(3, 41, conc[3]); c.set(10, 41, conc[4]); c.set(11, 41, conc[3]); c.set(12, 41, conc[1])

    # Cylindrical concrete drum front & cast-iron base ring (y=42..44)
    for y in (42, 43):
        c.set(3, y, conc[2])
        c.set(4, y, conc[4]); c.set(5, y, conc[4]); c.set(6, y, conc[3])
        c.set(7, y, conc[3]); c.set(8, y, conc[2]); c.set(9, y, conc[2])
        c.set(10, y, conc[1]); c.set(11, y, conc[1]); c.set(12, y, conc[0])
    c.hline(4, 11, 44, steel[1])
    c.set(4, 44, steel[2]); c.set(10, 44, steel[0]); c.set(11, 44, steel[0])

    # --- Slim Brushed-Steel Pole (x=7..8, y=15..38) ---
    for y in range(15, 39):
        c.set(7, y, cw[5] if y % 5 != 0 else steel[6])
        c.set(8, y, steel[2] if y > 17 else steel[1])
    # Mounting collars below head (y=16) and below timetable box (y=31)
    for cy in (16, 31):
        c.set(6, cy, steel[4]); c.set(7, cy, cw[4]); c.set(8, cy, steel[2]); c.set(9, cy, steel[0])

    # --- Mid-Pole Rectangular Glass Timetable Box (x=3..12, y=20..30) ---
    # 3/4 Sloped metal rain hood (y=20..21) + 1px 3/4 right side cabinet depth (x=12)
    c.hline(4, 11, 20, steel[2])
    c.hline(3, 11, 21, blue[4])
    c.set(3, 21, cw[5]); c.set(4, 21, blue[5]); c.set(5, 21, blue[5]); c.set(11, 21, blue[3])
    c.vline(12, 21, 30, steel[0])
    c.set(12, 21, steel[1]); c.set(12, 22, steel[1])

    # Stainless cabinet frame & glass schedule interior (x=3..11, y=22..30)
    c.vline(3, 22, 30, steel[5])
    c.vline(11, 22, 30, steel[2])
    c.hline(3, 12, 30, steel[1])
    c.set(12, 30, steel[0])

    # Timetable sheets inside glass (x=4..10, y=22..29)
    c.rect(4, 22, 10, 29, white[6])
    # Colored Toei-style route/day header strip at y=22..23
    c.hline(4, 7, 22, org[4])
    c.hline(8, 10, 22, blue[4])
    c.hline(4, 10, 23, org[5])
    c.set(8, 23, teal[3]); c.set(9, 23, blue[3]); c.set(10, 23, blue[3])

    # Departure timetable rows (y=24..29) + subtle glass glint
    for ty in range(24, 30):
        for tx in range(4, 11):
            if tx == 7:
                c.set(tx, ty, cw[4])  # column divider
            elif (tx, ty) in ((4, 25), (5, 24)):
                c.set(tx, ty, glass[6])  # diagonal glass glint
            elif ty % 2 == 1:
                c.set(tx, ty, blue[3] if tx in (4, 8) else cw[2])
            else:
                c.set(tx, ty, white[6] if tx != 10 else cw[5])

    # --- Circular Blue/White Toei-Style Bus Stop Sign Head (x=2..13, y=4..15) ---
    # 11px front disc (x=2..12, y=4..14) + 1px 3/4 metallic right rim depth (x=13)
    disc_spans = {
        4: (5, 9),
        5: (3, 11),
        6: (2, 12),
        7: (2, 12),
        8: (2, 12),
        9: (2, 12),
        10: (2, 12),
        11: (2, 12),
        12: (2, 12),
        13: (3, 11),
        14: (5, 9),
    }
    # 3/4 Right metallic thickness rim
    c.set(10, 4, steel[2])
    c.set(12, 5, steel[1])
    for ry in range(6, 13):
        c.set(13, ry, steel[1] if ry < 9 else navy[0])
    c.set(12, 13, navy[0])
    c.set(10, 14, navy[0])

    # Paint outer stainless/navy bezel & blue/white circular face
    for y, (x0, x1) in disc_spans.items():
        for x in range(x0, x1 + 1):
            is_rim = (y in (4, 14)) or (x in (x0, x1)) or (y in (5, 13) and x in (x0 + 1, x1 - 1))
            if is_rim:
                if x + y <= 12:
                    c.set(x, y, cw[5] if x + y <= 9 else steel[5])
                elif x + y <= 17:
                    c.set(x, y, steel[3])
                else:
                    c.set(x, y, navy[1] if y < 13 else navy[0])
            else:
                # Interior of circular sign: top blue (y=5..7), center white band (y=8..11), bottom blue (y=12..13)
                if y <= 7:
                    c.set(x, y, blue[4] if x < 9 else blue[3])
                elif y <= 11:
                    c.set(x, y, white[6] if x < 10 else cw[5])
                else:
                    c.set(x, y, blue[3] if x < 9 else blue[2])

    # Top white route-badge highlight inside upper blue arc
    c.set(6, 6, white[6]); c.set(7, 6, white[6]); c.set(8, 6, cw[5])

    # Crisp miniature front-view city bus pictogram in center white band (x=5..9, y=8..11)
    c.hline(6, 8, 8, blue[4])                         # bus roof
    c.set(5, 9, blue[3]); c.hline(6, 8, 9, glass[6]); c.set(9, 9, blue[3])  # windshield
    c.hline(5, 9, 10, blue[4])                        # front body
    c.set(5, 10, yel[5]); c.set(7, 10, white[6]); c.set(9, 10, yel[5])      # headlights & grille!
    c.set(5, 11, navy[1]); c.set(9, 11, navy[1])      # tiny tires!

    # Station name dots in lower blue arc (y=12..13)
    c.set(6, 12, white[6]); c.set(8, 12, white[5])

    return c.save("mc-ogv2-prop-busstop-a.png")


# =============================================================================
# 6. mc-ogv2-prop-taxi-stand-a.png (16x48, 1x3)
#    Iconic Japanese illuminated yellow-and-black TAXI stand sign pole
# =============================================================================
def gen_taxi_stand_a() -> Path:
    c = Canvas(16, 48)
    kuro, steel, cw, white = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    yel, org, red, blue, glass = R["yellow"], R["orange"], R["red"], R["blue"], R["glass"]

    # --- Ground Contact Shadow (bottom-right x=4..14, y=43..46) ---
    for y in range(43, 47):
        for x in range(4, 15):
            if y == 43 and x < 11:
                continue
            if y == 46 and (x < 5 or x > 13):
                continue
            if y == 44 and x > 13:
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 12))

    # --- Weighted Cast-Iron & Dark-Steel Octagonal Pedestal (x=3..12, y=38..44) ---
    c.set(6, 38, kuro[5]); c.set(7, 38, steel[5]); c.set(8, 38, kuro[2]); c.set(9, 38, kuro[0])
    # 3/4 Top beveled dark-iron surface (y=39..41)
    c.hline(4, 11, 39, kuro[3])
    c.set(4, 39, kuro[4]); c.set(11, 39, kuro[1])
    c.hline(3, 12, 40, kuro[4])
    c.set(3, 40, kuro[3]); c.set(5, 40, kuro[5]); c.set(6, 40, steel[4])
    c.set(7, 39, kuro[2]); c.set(8, 39, kuro[0])  # pole socket
    c.set(11, 40, kuro[2]); c.set(12, 40, kuro[0])
    c.hline(3, 12, 41, kuro[5])
    c.set(3, 41, kuro[3]); c.set(10, 41, kuro[3]); c.set(11, 41, kuro[2]); c.set(12, 41, kuro[0])

    # Vertical pedestal block with yellow taxi safety reflectors (y=42..44)
    for y in (42, 43):
        c.set(3, y, kuro[1])
        c.set(4, y, yel[4] if y == 42 else org[3])  # left yellow reflector
        c.set(5, y, kuro[3]); c.set(6, y, kuro[3]); c.set(7, y, kuro[2])
        c.set(8, y, kuro[2]); c.set(9, y, kuro[1]); c.set(10, y, kuro[1])
        c.set(11, y, yel[3] if y == 42 else org[2])  # right reflector
        c.set(12, y, kuro[0])
    c.hline(4, 11, 44, kuro[0])
    c.set(4, 44, kuro[1]); c.set(5, 44, kuro[1])

    # --- Slim Dark-Charcoal & Stainless Post (x=7..8, y=17..38) ---
    for y in range(17, 39):
        if y in (34, 36):
            # Iconic yellow-and-charcoal hazard/taxi band near lower shaft
            c.set(7, y, yel[5]); c.set(8, y, org[3])
        elif y == 35:
            c.set(7, y, kuro[2]); c.set(8, y, kuro[0])
        else:
            c.set(7, y, steel[5] if y % 4 != 0 else cw[4])
            c.set(8, y, kuro[1] if y > 18 else kuro[0])
    # Collar under lantern head
    c.set(6, 17, kuro[3]); c.set(7, 17, kuro[5]); c.set(8, 17, kuro[1]); c.set(9, 17, kuro[0])

    # --- Mid-Pole Fare & Queue Information Placard (x=4..11, y=21..30) ---
    # 3/4 Top metal cap (y=21) + 1px right thickness (x=11)
    c.hline(4, 10, 21, steel[5])
    c.set(4, 21, cw[5]); c.set(11, 21, kuro[1])
    c.vline(11, 22, 30, kuro[0])
    c.vline(4, 22, 30, kuro[3])
    c.hline(4, 11, 30, kuro[1])
    c.set(11, 30, kuro[0])

    # Enamel placard face (x=5..10, y=22..29)
    c.rect(5, 22, 10, 29, white[6])
    # Yellow & dark-charcoal TAXI header strip (y=22..23)
    c.hline(5, 10, 22, yel[5])
    c.set(5, 22, org[4]); c.set(10, 22, yel[4])
    c.hline(5, 10, 23, kuro[1])
    c.set(6, 23, yel[5]); c.set(8, 23, yel[4])
    # Fare & queue rule lines (y=24..29)
    c.set(5, 25, blue[4]); c.set(6, 25, kuro[2]); c.set(7, 25, cw[3]); c.set(8, 25, kuro[2]); c.set(9, 25, cw[3])
    c.set(5, 27, org[4]); c.set(6, 27, cw[3]); c.set(7, 27, kuro[2]); c.set(8, 27, cw[3]); c.set(9, 27, kuro[3])
    c.hline(5, 9, 29, cw[3])

    # --- Glowing Yellow Square TAXI Lantern Head (x=2..13, y=4..16) ---
    # 3/4 Top dark-charcoal metal cap of square lantern box (y=4..6, x=2..13)
    c.hline(3, 12, 4, kuro[1])
    c.hline(4, 9, 4, kuro[2])
    c.hline(2, 12, 5, kuro[4])
    c.set(2, 5, kuro[2]); c.set(10, 5, kuro[3]); c.set(11, 5, kuro[3]); c.set(12, 5, kuro[2]); c.set(13, 5, kuro[0])
    c.hline(2, 11, 6, kuro[5])
    c.set(3, 6, steel[5]); c.set(4, 6, steel[5]); c.set(12, 6, kuro[2]); c.set(13, 6, kuro[0])

    # 3/4 Right side depth of lantern housing (x=12..13, y=7..16) with warm side-slit glow
    for y in range(7, 17):
        c.set(12, y, kuro[2] if y < 15 else kuro[1])
        c.set(13, y, kuro[0])
    c.set(12, 10, org[4]); c.set(12, 11, yel[4]); c.set(12, 12, org[3])  # side amber vent!

    # Outer front dark-charcoal bezel (x=2..11, y=7..16)
    c.vline(2, 7, 16, kuro[2])
    c.hline(2, 12, 16, kuro[0])
    c.hline(3, 10, 16, kuro[1])

    # Glowing illuminated yellow acrylic face (x=3..11, y=7..15)
    for y in range(7, 16):
        for x in range(3, 12):
            if y in (7, 15) or x in (3, 11):
                # Warm golden-amber edge glow inside frame
                c.set(x, y, yel[4] if (x + y) < 19 else org[4])
            else:
                c.set(x, y, yel[5])
    # Top-left bright white-hot core highlight inside lantern glass
    c.set(4, 8, white[6]); c.set(5, 8, white[6]); c.set(4, 9, white[6])

    # --- Crisp Miniature Front-View Taxi Pictogram (x=4..10, y=8..14) ---
    # 1) Rooftop taxi sign / andon (y=8, x=6..8)
    c.set(6, 8, kuro[1]); c.set(7, 8, red[4]); c.set(8, 8, kuro[1])
    # 2) Cab roof & bright windshield (y=9..10, x=5..9)
    c.hline(5, 9, 9, kuro[1])
    c.set(7, 9, kuro[2])
    c.set(5, 10, kuro[1]); c.hline(6, 8, 10, glass[6]); c.set(9, 10, kuro[1])
    c.set(6, 10, white[6])
    # 3) Wide front hood, grille & glowing headlights (y=11..13, x=4..10)
    c.hline(4, 10, 11, kuro[1])
    c.set(4, 11, kuro[2]); c.set(10, 11, kuro[0])
    c.hline(4, 10, 12, kuro[0])
    c.set(4, 12, kuro[1])
    c.set(5, 12, white[6])   # left headlight
    c.set(7, 12, kuro[5])    # silver taxi emblem/grille dot
    c.set(9, 12, white[6])   # right headlight
    c.hline(4, 10, 13, kuro[0])
    c.set(6, 13, cw[5]); c.set(7, 13, white[6]); c.set(8, 13, cw[4])  # license plate!
    # 4) Left & right front tires (y=14, x=4..5 and x=9..10)
    c.set(4, 14, kuro[1]); c.set(5, 14, kuro[0])
    c.set(9, 14, kuro[0]); c.set(10, 14, kuro[0])

    return c.save("mc-ogv2-prop-taxi-stand-a.png")


def main() -> None:
    generators = [
        gen_bus_shelter_a,
        gen_bus_shelter_b,
        gen_bus_shelter_c,
        gen_shelter_b,
        gen_busstop_a,
        gen_taxi_stand_a,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
