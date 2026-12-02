#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c03_sengoku_props.

Generates 6 Gold-standard 3/4 top-down RPG objects for `sengoku_edo`:
  1. se-ogv2-stall-veg.png  (32x32, 2x2) - Edo wooden vegetable market stall
  2. se-ogv2-in-kamado.png  (32x32, 2x2) - Traditional Edo lime-plaster kamado stove
  3. se-ogv2-in-dais.png    (48x48, 3x3) - Samurai lord's raised tatami dais (jodan-no-ma)
  4. se-ogv2-in-futon.png   (16x32, 1x2) - Traditional Japanese floor futon bed
  5. se-ogv2-firewood.png   (32x16, 2x1) - Stacked split firewood pile under plank cover
  6. se-ogv2-hedge.png      (16x16, 1x1) - Trimmed Japanese garden boxwood hedge

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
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
# 1. se-ogv2-stall-veg.png (32x32, 2x2) - Edo Wooden Vegetable Market Stall
# =============================================================================
def gen_stall_veg() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    navy, white, straw = R["navy"], R["white"], R["straw"]
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    red, org, yel, ink, pnk, kuro = R["red"], R["orange"], R["yellow"], R["ink"], R["pink"], R["kuro"]

    # --- Ground contact shadow (bottom-right & under apron) ---
    for y in range(28, 32):
        for x in range(3, 31):
            if y == 31 and (x < 5 or x > 29):
                continue
            inner = (y <= 30 and 4 <= x <= 29)
            c.shadow(x, y, inner=inner)
    for y in range(25, 30):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    # --- Recessed under-counter interior & cross-braced timber stand (y=23..29) ---
    c.rect(3, 24, 27, 29, dw[0])
    c.hline(3, 27, 28, dw[1])

    # Woven straw storage basket (left under-bay, x=5..11, y=25..29)
    for y in range(25, 29):
        for x in range(5, 12):
            if y == 25:
                c.set(x, y, straw[3] if (x % 2 == 0) else straw[2])
            elif x in (5, 11) or y == 28:
                c.set(x, y, straw[0])
            else:
                c.set(x, y, straw[2] if ((x + y) % 2 == 0) else straw[1])
    # Extra daikon & greens peeking in left under-basket
    c.set(6, 25, fol[4])
    c.set(7, 25, white[5])
    c.set(8, 25, white[4])
    c.set(9, 25, fol[3])

    # Wooden crate & root sack (right under-bay, x=17..24, y=25..29)
    for y in range(25, 29):
        for x in range(17, 25):
            if x in (17, 24) or y == 28:
                c.set(x, y, wood[1])
            elif y == 26:
                c.set(x, y, wood[3])
            else:
                c.set(x, y, wood[2])
    c.set(19, 25, org[3])
    c.set(20, 25, org[2])
    c.set(22, 25, straw[3])

    # Main vertical timber posts (hashira): left x=2..3, center x=14..15, right x=27..28
    for px in (2, 14, 27):
        y_top = 10 if px != 14 else 23
        for y in range(y_top, 30):
            c.set(px, y, cedar[4] if px == 2 else cedar[3])
            c.set(px + 1, y, wood[2] if px != 27 else wood[1])
        # Outer dark wood edges
        if px == 2:
            c.vline(1, 11, 29, wood[0])
        if px == 27:
            c.vline(28, 11, 29, wood[1])
            c.vline(29, 11, 28, wood[0])
        # Post foot stones (tsuka-ishi)
        c.set(px, 29, R["stone"][3])
        c.set(px + 1, 29, R["stone"][1])

    # Horizontal lower stretcher rail & front counter apron (y=23..24)
    c.hline(4, 13, 27, wood[2])
    c.hline(16, 26, 27, wood[2])
    c.hline(2, 28, 23, cedar[5])
    c.set(2, 23, cedar[6])
    c.set(28, 23, cedar[3])
    c.hline(2, 28, 24, wood[3])
    c.set(2, 24, wood[4])
    c.set(28, 24, wood[1])
    c.hline(1, 29, 22, wood[0])  # crisp tray bottom shadow edge

    # --- Slanted 3/4 Woven-Bamboo Produce Display Deck (y=15..22, x=2..28) ---
    c.rect(2, 15, 28, 22, straw[1])
    # Bamboo tray outer & divider slats
    for vx in (2, 9, 15, 21, 28):
        for y in range(15, 23):
            c.set(vx, y, wood[2] if vx in (2, 28) else cedar[2])
    c.hline(2, 28, 15, wood[2])
    # Woven bamboo mat texture inside the 4 slanted bins
    for y in range(16, 22):
        for x in range(3, 28):
            if x in (9, 15, 21):
                continue
            c.set(x, y, straw[3] if ((x + y) % 2 == 0) else straw[2])

    # Bin 1 (x=3..8, y=15..21): Fresh Daikon Radishes (white roots + leafy green tops)
    # Leafy green tufts along upper rim y=15..17
    for lx, ly, lc in [
        (4, 15, fol[5]), (5, 15, fol[6]), (6, 15, fol[4]), (7, 15, fol[5]), (8, 15, fol[3]),
        (3, 16, fol[4]), (4, 16, fol[6]), (5, 16, fol[3]), (6, 16, fol[5]), (7, 16, fol[3]), (8, 16, fol[2]),
    ]:
        c.set(lx, ly, lc)
    # 3 plump diagonal/vertical daikon roots (x=3..4, 5..6, 7..8)
    for rx, top_y in [(3, 17), (5, 16), (7, 17)]:
        for dy in range(5):
            yy = top_y + dy
            if yy <= 21:
                c.set(rx, yy, white[6] if dy < 3 else white[5])
                c.set(rx + 1, yy, white[4] if dy < 4 else white[2])
    c.set(4, 21, straw[1])

    # Bin 2 (x=10..14, y=15..21): Crisp Round Edo Cabbages (3 layered heads)
    cabbage_centers = [(11, 17), (13, 17), (11, 20), (13, 20)]
    for cx_b, cy_b in cabbage_centers:
        c.set(cx_b - 1, cy_b - 1, grn[5])
        c.set(cx_b, cy_b - 1, fol[6])
        c.set(cx_b + 1, cy_b - 1, fol[4])
        c.set(cx_b - 1, cy_b, grn[4])
        c.set(cx_b, cy_b, grn[3])
        c.set(cx_b + 1, cy_b, fol[2])
        if cy_b + 1 <= 21:
            c.set(cx_b - 1, cy_b + 1, fol[3])
            c.set(cx_b, cy_b + 1, fol[1])
    # Extra ruffled leaf curl highlights
    c.set(10, 16, fol[6])
    c.set(12, 18, fol[2])
    c.set(14, 19, fol[4])

    # Bin 3 (x=16..20, y=16..21): Glossy Purple Eggplants (Nasu)
    # 3 plump curved eggplants with green calyx caps & crisp specular dots
    eggplants = [(16, 17), (18, 16), (19, 18), (16, 19)]
    for ex, ey in eggplants:
        c.set(ex, ey, fol[3])  # green stem calyx
        if ey + 1 <= 21:
            c.set(ex, ey + 1, navy[1])
            if ex + 1 <= 20:
                c.set(ex + 1, ey + 1, ink[2])
        if ey + 2 <= 21:
            c.set(ex, ey + 2, ink[1])
            if ex + 1 <= 20:
                c.set(ex + 1, ey + 2, ink[0])
    # Specular purple/pink highlights on curved nasu skins
    c.set(16, 18, pnk[4])
    c.set(18, 17, white[5])
    c.set(19, 19, pnk[3])
    c.set(17, 20, pnk[1])

    # Bin 4 (x=22..27, y=16..21): Ribbed Kabocha / Edo Pumpkins
    # Pumpkin A (top-left x=22..24, y=16..18)
    c.set(23, 15, straw[4])  # stem
    c.set(22, 16, org[5]); c.set(23, 16, org[4]); c.set(24, 16, org[3])
    c.set(22, 17, org[4]); c.set(23, 17, org[2]); c.set(24, 17, org[3])
    c.set(22, 18, org[2]); c.set(23, 18, org[1]); c.set(24, 18, org[1])
    # Pumpkin B (top-right green-skinned kabocha x=25..27, y=16..18)
    c.set(26, 15, straw[3])
    c.set(25, 16, fol[4]); c.set(26, 16, fol[3]); c.set(27, 16, fol[2])
    c.set(25, 17, fol[3]); c.set(26, 17, fol[1]); c.set(27, 17, fol[2])
    c.set(25, 18, org[3]); c.set(26, 18, fol[1]); c.set(27, 18, fol[0])
    # Pumpkin C (front orange pumpkin x=23..26, y=19..21)
    c.set(24, 18, straw[4])
    c.set(23, 19, org[5]); c.set(24, 19, org[4]); c.set(25, 19, org[4]); c.set(26, 19, org[2])
    c.set(23, 20, org[4]); c.set(24, 20, org[2]); c.set(25, 20, org[3]); c.set(26, 20, org[1])
    c.set(23, 21, org[2]); c.set(24, 21, org[1]); c.set(25, 21, org[1]); c.set(26, 21, org[0])

    # --- Under-Eave Shadow Cavity, Hanging Chochin Lantern & Indigo Noren (y=10..15) ---
    c.rect(4, 10, 26, 14, dw[0])

    # Warm Glowing Chochin Paper Lantern (left side x=4..8, y=10..16)
    c.hline(5, 7, 10, kuro[1])  # top lacquer cap
    c.set(6, 10, kuro[3])
    # Plump glowing paper body y=11..15
    lantern_rows = [
        (11, [red[2], org[4], yel[5], org[4], red[2]]),
        (12, [red[3], yel[4], red[1], yel[5], org[3]]),
        (13, [org[3], yel[5], yel[5], yel[4], red[2]]),
        (14, [red[3], org[4], red[1], org[4], red[2]]),
        (15, [red[1], org[3], org[4], org[2], red[1]]),
    ]
    for ly, cols in lantern_rows:
        for dx, col in enumerate(cols):
            c.set(4 + dx, ly, col)
    c.hline(5, 7, 16, kuro[1])  # bottom lacquer ring

    # Noren wooden hanging rod (noren-bou) at y=10, x=9..26
    for x in range(9, 27):
        c.set(x, 10, cedar[5] if x % 2 == 0 else cedar[3])

    # 3 Hanging Indigo Noren Strips: (10..14), (16..20), (22..26), y=11..14
    for nx in (10, 16, 22):
        for y in range(11, 15):
            for dx in range(5):
                x = nx + dx
                if dx == 0:
                    col = navy[3] if y < 14 else navy[4]
                elif dx == 4:
                    col = navy[0]
                elif y == 14:
                    col = navy[4]  # woven hem line
                else:
                    col = navy[2] if (dx != 1 or y > 12) else navy[3]
                c.set(x, y, col)
        # Crisp white Edo merchant crest (maru-bishi / daikon crest)
        c.set(nx + 2, 12, white[6])
        c.set(nx + 1, 13, white[4])
        c.set(nx + 3, 13, white[4])
        c.set(nx + 2, 13, navy[1])

    # --- Top Plane: Pitched Cedar-Shingle Awning Roof (y=1..9, x=1..29) ---
    # Ridge beam (munagi, y=1..2, x=2..28)
    c.hline(2, 28, 1, wood[1])
    c.hline(3, 27, 1, cedar[2])
    c.hline(2, 28, 2, cedar[5])
    for x in range(3, 28, 6):
        c.set(x, 2, cedar[6])
    # Ornamental dark-copper ridge end caps (onigawara/munehana)
    c.set(2, 1, kuro[2]); c.set(2, 2, kuro[4])
    c.set(28, 1, kuro[1]); c.set(28, 2, kuro[3])

    # 3 overlapping courses of hand-split cedar shingles (y=3..8, x=1..29)
    # Course 1: y=3..4, Course 2: y=5..6, Course 3: y=7..8
    courses = [
        (3, 4, 0),
        (5, 6, 2),
        (7, 8, 1),
    ]
    for y_top, y_bot, phase in courses:
        for x in range(1, 30):
            if x == 1:
                c.set(x, y_top, wood[1])
                c.set(x, y_bot, wood[2])
                continue
            if x == 29:
                c.set(x, y_top, wood[0])
                c.set(x, y_bot, wood[0])
                continue
            # Sunlit top-left to shaded right gradient
            lit_bias = 1 if x < 12 else (0 if x < 22 else -1)
            is_seam = ((x + phase) % 4 == 0)
            if is_seam:
                c.set(x, y_top, wood[2] if lit_bias >= 0 else wood[1])
                c.set(x, y_bot, wood[1])
            else:
                shingle_var = ((x + phase) // 4) % 3
                top_idx = min(6, max(2, 4 + lit_bias - (1 if shingle_var == 2 else 0)))
                bot_idx = min(5, max(1, 3 + lit_bias - (1 if shingle_var == 1 else 0)))
                c.set(x, y_top, cedar[top_idx])
                c.set(x, y_bot, wood[bot_idx + 1] if shingle_var == 0 else cedar[bot_idx])

    # Subtle Edo weathered moss flecks on cedar shingles (matching teishoku reference)
    for mx, my, mc in [(7, 5, moss[4]), (8, 6, moss[3]), (20, 7, moss[3]), (21, 8, moss[2])]:
        c.set(mx, my, mc)

    # Eave fascia & protruding cedar rafter tails (taruki) at y=9, x=0..30
    c.hline(1, 29, 9, dw[1])
    c.set(0, 9, wood[1])
    c.set(30, 9, wood[0])
    for rx in range(2, 29, 3):
        c.set(rx, 9, cedar[5] if rx < 18 else cedar[4])
        c.set(rx + 1, 9, wood[3])

    return c.save("se-ogv2-stall-veg.png")


# =============================================================================
# 2. se-ogv2-in-kamado.png (32x32, 2x2) - Traditional Edo Clay/Plaster Kamado
# =============================================================================
def gen_in_kamado() -> Path:
    c = Canvas(32, 32)
    cream, kinari, stone, flag = R["cream"], R["kinari"], R["stone"], R["flagstone"]
    kuro, steel = R["kuro"], R["steel"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    red, org, yel, brk = R["red"], R["orange"], R["yellow"], R["brick"]
    white, cw = R["white"], R["coolwhite"]

    # --- Ground contact shadow (bottom-right & front hearth) ---
    for y in range(27, 31):
        for x in range(2, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    for y in range(22, 28):
        c.shadow(30, y, inner=False)

    # --- Main Lime-Plaster / Clay Kamado Body (x=1..24, y=7..29) ---
    # 3/4 Top Ledge (y=7..17, x=1..24) - thick rounded traditional plaster stove top
    for y in range(7, 18):
        for x in range(1, 25):
            # Rounded back corners
            if y == 7 and (x < 3 or x > 22):
                continue
            if y == 8 and (x < 2 or x > 23):
                continue
            if y == 17 and (x == 1 or x == 24):
                c.set(x, y, cream[1])
                continue
            # Outline on top/sides
            if y == 7 or (y == 8 and x in (2, 23)):
                c.set(x, y, cream[1] if x < 16 else cream[0])
            elif x == 1:
                c.set(x, y, cream[2] if y < 14 else cream[1])
            elif x == 24:
                c.set(x, y, cream[0])
            elif y == 17:
                # Bright sunlit front-top plaster bevel lip
                c.set(x, y, cream[6] if x < 15 else cream[5])
            else:
                # Subtle organic lime-plaster mottling (top-left lit)
                if x + y < 18:
                    col = cream[5] if ((x * 3 + y) % 5 != 0) else cream[6]
                elif x > 19 and y > 13:
                    col = cream[3]
                else:
                    col = cream[4] if ((x + y * 2) % 4 != 0) else kinari[3]
                c.set(x, y, col)

    # Subtle weathered clay hairline & mortar patch on top deck
    c.set(12, 9, cream[2]); c.set(13, 10, cream[3]); c.set(3, 15, kinari[2])

    # --- Shaded Front Vertical Plaster Wall (y=18..29, x=1..24) ---
    for y in range(18, 29):
        for x in range(1, 25):
            if x == 1:
                c.set(x, y, cream[1])
            elif x == 24:
                c.set(x, y, stone[0])
            elif y == 28:
                # Weathered stone/mortar plinth base (dodai)
                c.set(x, y, flag[2] if (x % 4 != 0) else flag[1])
            elif y == 27:
                c.set(x, y, flag[3] if x < 14 else flag[2])
            elif y == 18:
                # Soft transition below top bevel
                c.set(x, y, cream[3] if x < 15 else cream[2])
            else:
                # Shaded vertical plaster with right-side falloff
                if x < 9:
                    col = cream[2] if ((x + y) % 6 != 0) else kinari[2]
                elif x < 18:
                    col = cream[2] if y < 22 else cream[1]
                else:
                    col = cream[1] if y < 23 else cream[0]
                c.set(x, y, col)

    # Bottom hearth rim y=29
    c.hline(2, 23, 29, stone[0])
    for x in range(3, 23, 4):
        c.set(x, 29, flag[1])

    # --- Twin Recessed Cast-Iron Hagama Pots + Cedar Wooden Lids ---
    # Pot 1: center (7.5, 12), x=3..11, y=8..16
    # Pot 2: center (18.0, 12), x=14..22, y=8..16
    for px0, px1 in [(3, 11), (14, 22)]:
        w_pot = px1 - px0 + 1  # 9px wide
        # Iron winged flange (tsuba) sitting in recessed clay ring (y=8..16)
        for y in range(8, 17):
            for x in range(px0, px1 + 1):
                dx = x - (px0 + 4)
                dy = (y - 12) * 1.15
                d2 = dx * dx + dy * dy
                if 11.5 <= d2 <= 18.5:
                    # Cast-iron flange with top-left metallic sheen
                    if dx + dy < -2:
                        c.set(x, y, steel[4])
                    elif dx + dy < 1:
                        c.set(x, y, kuro[3])
                    elif dy > 2:
                        c.set(x, y, kuro[0])
                    else:
                        c.set(x, y, kuro[1])
                elif d2 < 11.5:
                    # Heavy wooden lid (kama-buta) inside the iron pot mouth
                    plank_seam = (y == 12)
                    if plank_seam:
                        c.set(x, y, wood[3] if dx < 0 else wood[2])
                    elif dx + dy < -1.5:
                        c.set(x, y, cedar[6])
                    elif dx + dy < 1.5:
                        c.set(x, y, cedar[5] if (x % 2 == 0) else cedar[4])
                    else:
                        c.set(x, y, cedar[3] if dy < 2.2 else wood[2])

        # Raised thick wooden lid handle bar (zan) running horizontally/slightly diagonal
        hx0, hx1 = px0 + 2, px1 - 2
        c.hline(hx0, hx1, 11, cedar[6])
        c.set(hx1, 11, cedar[5])
        c.hline(hx0, hx1, 12, wood[4])
        c.set(hx0, 12, cedar[5])
        # Crisp cast shadow of handle bar onto wooden lid below
        c.hline(hx0 + 1, hx1 + 1, 13, wood[1])

    # --- Twin Arched Firebox Mouths (takiguchi) with Glowing Ember Coals ---
    # Left firebox x=4..10, y=21..28; Right firebox x=15..21, y=21..28
    for fx0 in (4, 15):
        fx1 = fx0 + 6  # 7px wide arch
        # Subtle wood-smoke soot patina above the arch (y=19..21)
        c.hline(fx0 + 1, fx1 - 1, 19, stone[2])
        c.hline(fx0 + 2, fx1 - 2, 20, stone[1])

        # Stone/brick arch frame y=21..28
        c.hline(fx0 + 1, fx1 - 1, 21, stone[1])
        c.set(fx0, 22, stone[1]); c.set(fx1, 22, stone[0])
        for y in range(23, 29):
            c.set(fx0, y, stone[1] if y < 26 else stone[0])
            c.set(fx1, y, stone[0])

        # Deep firebox interior y=22..27, x=fx0+1..fx1-1 (5px wide)
        ix0, ix1 = fx0 + 1, fx1 - 1
        c.hline(ix0, ix1, 22, dw[0])
        c.set(ix0, 22, stone[0]); c.set(ix1, 22, stone[0])
        c.hline(ix0, ix1, 23, brk[0])
        c.set(ix0 + 2, 23, red[2])  # licking flame tip!
        # Flickering flame & glowing coals y=24..27
        c.set(ix0, 24, brk[1]); c.set(ix0 + 1, 24, red[3]); c.set(ix0 + 2, 24, org[4]); c.set(ix0 + 3, 24, red[2]); c.set(ix1, 24, brk[0])
        c.set(ix0, 25, red[2]); c.set(ix0 + 1, 25, org[4]); c.set(ix0 + 2, 25, yel[5]); c.set(ix0 + 3, 25, org[3]); c.set(ix1, 25, red[1])
        c.set(ix0, 26, red[3]); c.set(ix0 + 1, 26, yel[4]); c.set(ix0 + 2, 26, dw[1]);  c.set(ix0 + 3, 26, yel[5]); c.set(ix1, 26, org[2])
        c.set(ix0, 27, brk[2]); c.set(ix0 + 1, 27, org[3]); c.set(ix0 + 2, 27, red[3]); c.set(ix0 + 3, 27, org[4]); c.set(ix1, 27, brk[1])
        # Warm orange firelight spilled onto stone hearth lip y=28..29
        c.hline(ix0, ix1, 28, brk[3])
        c.set(ix0 + 2, 28, org[2])
        c.hline(ix0 + 1, ix1 - 1, 29, brk[1])

    # --- Split Firewood Stack Beside Right Wall (x=24..30, y=19..29) ---
    # 3/4 receding dark bark tops/sides + pale cut end-grain faces on front
    for y in range(19, 25):
        for x in range(25, 30):
            if y == 19 and x in (25, 29):
                continue
            # Receding cylindrical bark logs along top of stack
            c.set(x, y, wood[3] if (y in (19, 20) and x < 28) else (wood[2] if x % 2 == 0 else wood[1]))
    c.vline(30, 21, 28, dw[1])

    # Cut log end-grain faces facing viewer (2 tiers: y=23..25 and y=26..28)
    log_ends = [(25, 23), (28, 23), (24, 26), (26, 26), (28, 26)]
    for lx, ly in log_ends:
        # Bark rim around cut face
        c.rect(lx, ly, lx + 2, ly + 2, wood[1])
        # Pale split sapwood & heartwood core
        c.set(lx, ly + 1, cedar[6])
        c.set(lx + 1, ly, cedar[5])
        c.set(lx + 1, ly + 1, cedar[4])
        c.set(lx + 1, ly + 2, cedar[5])
        c.set(lx + 2, ly + 1, wood[2])

    # --- Rising Cooking Steam Wisps Above Both Pots (y=1..8) ---
    # Left wisp (above pot 1 around x=6..9, y=2..8)
    steam_pixels = [
        # Left curling wisp
        (7, 8, cw[5]), (8, 7, white[6]), (7, 7, cw[4]),
        (6, 6, white[6]), (7, 6, cw[4]),
        (6, 5, cw[5]), (7, 5, white[6]),
        (8, 4, cw[4]), (7, 3, cw[5]),
        (6, 2, cw[3]),
        # Right taller curling wisp (above pot 2 around x=17..20, y=1..8)
        (18, 8, cw[5]), (17, 7, white[6]), (18, 7, cw[4]),
        (18, 6, white[6]), (19, 6, cw[4]),
        (19, 5, white[6]), (18, 5, cw[3]),
        (17, 4, cw[5]), (18, 4, white[6]),
        (17, 3, cw[4]), (18, 2, cw[5]),
        (19, 1, cw[3]),
    ]
    for sx, sy, scol in steam_pixels:
        c.set(sx, sy, scol)

    return c.save("se-ogv2-in-kamado.png")


# =============================================================================
# 3. se-ogv2-in-dais.png (48x48, 3x3) - Raised Samurai Lord's Tatami Dais
# =============================================================================
def gen_in_dais() -> Path:
    c = Canvas(48, 48)
    dw, wood, cedar, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    straw, moss = R["straw"], R["moss"]
    navy, yel = R["navy"], R["yellow"]
    red, maple = R["red"], R["maple"]

    # --- Ground Contact Shadow (bottom-right & under stepped plinth + front step) ---
    for y in range(39, 43):
        for x in range(3, 46):
            c.shadow(x, y, inner=(y <= 41 and x <= 44))
    for y in range(7, 42):
        c.shadow(44, y, inner=True)
        c.shadow(45, y, inner=False)
        if y >= 10:
            c.shadow(46, y, inner=False)
    # Shadow for protruding front wooden step (x=15..33, y=42..46)
    for y in range(42, 47):
        for x in range(15, 35):
            if y == 46 and (x < 17 or x > 33):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 33))

    # --- 3/4 Top Plane: Lacquered Outer Frame (kamachi) & Woven Tatami (y=4..30, x=3..43) ---
    # Outer 2px lacquered frame x=3..43, y=4..30
    c.rect(3, 4, 43, 30, dw[2])
    c.hline(3, 43, 4, dw[1])
    c.hline(4, 42, 5, cha[4])     # sunlit inner top lacquer bevel
    c.vline(3, 4, 30, dw[1])
    c.vline(4, 5, 29, cha[4])     # sunlit left lacquer bevel
    c.vline(42, 5, 29, dw[2])
    c.vline(43, 4, 30, dw[0])
    c.hline(4, 42, 29, cha[3])
    c.hline(3, 43, 30, cha[5])    # crisp bright front-top框 (kamachi) lip!
    c.set(3, 30, cha[3]); c.set(43, 30, cha[2])

    # Gold metal corner & midpoint fittings (kanagu) on top lacquered frame
    def gold_fitting_top(gx: int, gy: int) -> None:
        c.set(gx, gy, yel[5])
        c.set(gx + 1, gy, yel[3])
        c.set(gx, gy + 1, yel[3])
        c.set(gx + 1, gy + 1, yel[1])

    gold_fitting_top(3, 4)
    gold_fitting_top(42, 4)
    gold_fitting_top(3, 29)
    gold_fitting_top(42, 29)
    # Midpoint gold studs along top & front kamachi
    for mx in (15, 30):
        c.set(mx, 4, yel[3]); c.set(mx, 5, yel[4])
        c.set(mx, 29, yel[4]); c.set(mx, 30, yel[5])

    # --- Woven Igusa Straw Tatami Mats (x=5..41, y=6..28) ---
    # 3 formal mats: Left (5..14), Center Lord's Mat (17..29), Right (32..41)
    # separated by 2px indigo-and-gold brocade tatami-beri borders!
    for y in range(6, 29):
        for x in range(5, 42):
            # Indigo & gold brocade borders (tatami-beri)
            is_outer_beri = (y in (6, 28)) or (x in (5, 41))
            is_seam_beri = (x in (15, 16, 30, 31))
            if is_outer_beri or is_seam_beri:
                # Woven gold brocade diamond/dot motif inside deep indigo silk
                if (x + y) % 3 == 0:
                    c.set(x, y, yel[3] if y < 27 else yel[2])
                elif (x + y) % 2 == 0:
                    c.set(x, y, navy[3] if (x + y < 34) else navy[2])
                else:
                    c.set(x, y, navy[1])
                continue

            # Woven igusa rush-straw body: fine horizontal reed courses with subtle sunlit gradient
            lit = (x + y) < 28
            shd = (x + y) > 52
            reed = (x // 2 + y) % 4
            if lit:
                col = straw[5] if reed == 0 else (straw[4] if reed != 2 else moss[4])
            elif shd:
                col = straw[3] if reed in (0, 1) else moss[3]
            else:
                col = straw[4] if reed in (0, 2) else (straw[3] if reed == 1 else moss[4])
            # Subtle vertical tatami stitch rhythm every 3px
            if x % 3 == 0 and (y % 2 == 0) and not lit:
                col = straw[3]
            c.set(x, y, col)

    # --- Stepped Lacquered Dark-Wood Riser & Plinth (y=31..40, x=2..44) ---
    # Under-overhang shadow line at y=31
    c.hline(3, 43, 31, dw[0])
    # Main vertical lacquered apron (y=32..37, x=3..43) divided into 4 architectural bays
    c.rect(3, 32, 43, 37, dw[2])
    c.vline(3, 32, 37, dw[1])
    c.vline(43, 32, 37, dw[0])

    # Vertical posts/stiles at x=3..4, 14..15, 23, 31..32, 42..43
    for sx in (3, 14, 31, 42):
        c.vline(sx, 32, 37, cha[2] if sx < 35 else dw[2])
        c.vline(sx + 1, 32, 37, dw[1])
    # Recessed urushi panels with subtle horizontal wood grain
    for px0, px1 in [(5, 13), (16, 30), (33, 41)]:
        c.hline(px0, px1, 32, dw[1])
        for py in range(33, 37):
            for px in range(px0, px1 + 1):
                if py == 33 and px < px1:
                    c.set(px, py, cha[3] if px < 25 else cha[2])
                elif py == 36:
                    c.set(px, py, dw[1])
                else:
                    c.set(px, py, dw[3] if ((px + py) % 3 != 0) else cha[2])
        # Gold panel corner ornaments
        c.set(px0, 33, yel[3]); c.set(px1, 33, yel[2])

    # Gold corner brackets on the front vertical frame
    for gx in (3, 42):
        c.set(gx, 32, yel[4]); c.set(gx + 1, 32, yel[2])
        c.set(gx, 37, yel[3]); c.set(gx + 1, 37, yel[1])

    # Stepped wider base plinth (dodai, y=38..40, x=2..44)
    c.hline(2, 44, 38, cha[4])  # sunlit top bevel of stepped plinth
    c.set(2, 38, cha[5]); c.set(44, 38, cha[2])
    c.hline(2, 44, 39, dw[2])
    c.hline(2, 44, 40, dw[0])
    # Gold base corner shoes (kutsukanagu)
    for gx in (2, 13, 32, 43):
        c.set(gx, 38, yel[4]); c.set(gx + 1, 38, yel[3])
        c.set(gx, 39, yel[2]); c.set(gx + 1, 39, yel[1])

    # --- Centered Front Wooden Step (shikidai / kizahashi, x=15..31, y=35..44) ---
    # Cast shadow of step onto main riser left/right
    c.vline(32, 36, 40, dw[0])
    # Step top tread (y=35..39, x=15..31) - polished keyaki/cedar planks in dark lacquer frame
    c.rect(15, 35, 31, 39, dw[1])
    for sy in range(36, 39):
        for sx in range(16, 31):
            if sy == 36:
                c.set(sx, sy, cedar[5] if sx < 26 else cedar[4])
            elif sy == 37:
                c.set(sx, sy, wood[5] if (sx % 3 != 0) else cedar[4])
            else:
                c.set(sx, sy, cedar[4] if sx < 25 else wood[4])
    c.hline(15, 31, 39, cha[4])  # front step lip highlight
    # Gold corner studs on the step tread
    c.set(15, 35, yel[4]); c.set(31, 35, yel[3])
    c.set(15, 39, yel[5]); c.set(31, 39, yel[3])
    # Step front vertical riser (y=40..44, x=15..31)
    c.hline(15, 31, 40, dw[0])
    for sy in range(41, 44):
        for sx in range(15, 32):
            if sx in (15, 31):
                c.set(sx, sy, dw[1] if sx == 15 else dw[0])
            else:
                c.set(sx, sy, dw[3] if sy == 41 else dw[2])
    c.hline(15, 31, 44, dw[0])
    c.set(15, 43, yel[2]); c.set(31, 43, yel[1])

    # --- Centerpieces on Top: Plush Embroidered Crimson Zabuton & Lacquered Kyosoku ---
    # 1) Plush Embroidered Crimson Zabuton Cushion (centered on lord's mat: x=16..28, y=13..24)
    # Cast shadow on tatami right & bottom (x=17..29, y=14..25)
    c.hline(17, 29, 25, straw[1])
    c.vline(29, 15, 24, straw[1])

    for y in range(13, 25):
        for x in range(16, 29):
            # Rounded cushion corners
            if (y in (13, 24)) and (x in (16, 28)):
                continue
            # Outline
            if y == 13 or (y == 14 and x in (16, 28)):
                c.set(x, y, red[1] if x < 24 else maple[0])
            elif y == 24:
                c.set(x, y, maple[0])
            elif x == 16:
                c.set(x, y, red[2] if y < 21 else maple[1])
            elif x == 28:
                c.set(x, y, maple[0])
            elif y == 23:
                # Plump 3/4 front vertical thickness of cushion
                c.set(x, y, red[1] if x > 22 else red[2])
            elif y == 22:
                # Puffy front seam highlight + gold piping
                c.set(x, y, yel[3] if (x % 3 == 0) else red[4])
            else:
                # Lush crimson silk top plane with top-left sheen
                if x + y < 34:
                    col = red[4] if ((x + y) % 2 == 0) else red[3]
                elif x + y > 43:
                    col = red[2]
                else:
                    col = red[3]
                c.set(x, y, col)

    # Gold embroidered silk border & central tufted crest knot on zabuton
    for bx in range(18, 27, 2):
        c.set(bx, 14, yel[4])
        c.set(bx, 21, yel[3])
    for by in range(15, 21, 2):
        c.set(17, by, yel[4])
        c.set(27, by, yel[3])
    # Center tufted dimple & gold silk knot (toji-ito)
    c.set(22, 17, red[1]); c.set(21, 18, red[1]); c.set(23, 18, red[2])
    c.set(22, 18, yel[5])
    # 4 Corner gold silk tassels (fusa)
    c.set(16, 13, yel[4]); c.set(28, 13, yel[3])
    c.set(16, 24, yel[4]); c.set(28, 24, yel[2])

    # 2) Lacquered Armrest (Kyosoku / 脇息) right beside the lord's right hand (x=29..34, y=13..23)
    # Cast shadow on tatami beneath the open-frame armrest
    c.hline(30, 35, 23, straw[1])
    c.vline(35, 16, 23, straw[2])
    # Base runner bar resting on tatami (y=22, x=30..33)
    c.hline(30, 33, 22, dw[1])
    c.set(30, 22, yel[3]); c.set(33, 22, yel[2])
    # Two curved cabriole lacquer uprights (front y=18..22, back y=15..19)
    c.vline(31, 16, 21, dw[1])
    c.vline(32, 18, 21, cha[2])
    c.set(31, 19, yel[3])  # gold maki-e dot on upright
    # Curved top padded urushi armrest rail (x=29..34, y=13..18, angled slightly in 3/4)
    # Back-top end (x=29..32, y=13..14) curving to front-right end (x=31..34, y=16..18)
    kyosoku_rail = [
        (29, 13, yel[5]), (30, 13, cha[5]), (31, 13, red[3]),
        (30, 14, dw[1]),  (31, 14, red[4]), (32, 14, cha[4]),
        (30, 15, dw[1]),  (31, 15, red[3]), (32, 15, red[4]), (33, 15, dw[2]),
        (31, 16, dw[1]),  (32, 16, red[3]), (33, 16, red[2]), (34, 16, dw[1]),
        (32, 17, dw[1]),  (33, 17, yel[4]), (34, 17, yel[2]),
    ]
    for kx, ky, kcol in kyosoku_rail:
        c.set(kx, ky, kcol)

    return c.save("se-ogv2-in-dais.png")


# =============================================================================
# 4. se-ogv2-in-futon.png (16x32, 1x2) - Traditional Floor Futon Bed
# =============================================================================
def gen_in_futon() -> Path:
    c = Canvas(16, 32)
    cream, kinari = R["cream"], R["kinari"]
    white, cw = R["white"], R["coolwhite"]
    navy, blue = R["navy"], R["blue"]
    straw, wood = R["straw"], R["wood"]

    # --- Ground Contact Shadow (bottom & right edge) ---
    for y in range(28, 31):
        for x in range(2, 15):
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    for y in range(5, 29):
        c.shadow(14, y, inner=(y >= 12))

    # --- Plump Quilted Cotton Shikibuton Mattress (x=1..13, y=3..28) ---
    for y in range(3, 29):
        for x in range(1, 14):
            if (y in (3, 28)) and (x in (1, 13)):
                continue
            if y == 3 or (y == 4 and x in (1, 13)):
                c.set(x, y, kinari[0])
            elif y == 28:
                c.set(x, y, kinari[0])
            elif x == 1:
                c.set(x, y, cream[1] if y < 12 else navy[0])
            elif x == 13:
                c.set(x, y, kinari[0])
            elif y == 27:
                # Visible plump front edge of lower cream cotton mattress peeking below quilt!
                c.set(x, y, cream[4] if x < 8 else cream[3])
            else:
                # Exposed head section of cotton mattress (y=4..9)
                if x + y < 12:
                    c.set(x, y, cream[6])
                elif x > 10:
                    c.set(x, y, cream[4])
                else:
                    c.set(x, y, cream[5])

    # Subtle cotton quilting stitch tufts on exposed head mattress
    c.set(3, 7, kinari[2]); c.set(11, 7, kinari[2])

    # --- Cylindrical Sobagara (Buckwheat-Hull) Pillow at Head (x=4..10, y=2..6) ---
    # 1px soft cast shadow of pillow onto mattress at y=7
    c.hline(5, 11, 7, cream[2])
    c.set(11, 5, cream[2]); c.set(11, 6, cream[2])
    # Rounded cylindrical pillow body
    c.hline(5, 9, 2, wood[2])
    # Row y=3 (sunlit top curve)
    c.set(4, 3, wood[2]); c.set(5, 3, straw[5]); c.set(6, 3, white[6]); c.set(7, 3, white[6]); c.set(8, 3, white[5]); c.set(9, 3, straw[4]); c.set(10, 3, wood[2])
    # Row y=4 (plump mid cylinder: straw ends + crisp white makura-kake wrapper band)
    c.set(4, 4, straw[3]); c.set(5, 4, straw[4]); c.set(6, 4, white[6]); c.set(7, 4, white[5]); c.set(8, 4, cw[4]);    c.set(9, 4, straw[3]); c.set(10, 4, straw[1])
    # Row y=5 (shaded lower cylinder curve)
    c.set(4, 5, wood[2]); c.set(5, 5, straw[2]); c.set(6, 5, cw[3]);    c.set(7, 5, cw[3]);    c.set(8, 5, cw[2]);    c.set(9, 5, straw[1]); c.set(10, 5, wood[1])
    # Bottom outline y=6
    c.hline(5, 9, 6, straw[0])

    # --- Turned-Back Crisp White Collar Sheet (eri-ate, y=9..12, x=1..13) ---
    c.hline(2, 12, 9, cw[2])  # upper fold edge against mattress
    for y in (10, 11):
        c.set(1, y, cw[1])
        c.set(13, y, cw[0])
        for x in range(2, 13):
            if y == 10:
                c.set(x, y, white[6] if x < 9 else white[5])
            else:
                c.set(x, y, white[5] if x < 8 else cw[4])
    # Gentle curved fold overlap onto indigo quilt at y=12
    c.hline(2, 12, 12, cw[2])
    c.set(4, 12, white[4]); c.set(5, 12, white[4]); c.set(6, 12, white[4])

    # --- Plump Indigo-Patterned Kakebuton Blanket (y=12..26, x=1..13) ---
    for y in range(13, 27):
        for x in range(1, 14):
            if y == 26 and x in (1, 13):
                c.set(x, y, cream[3] if x == 1 else kinari[1])
                continue
            if x == 1:
                c.set(x, y, navy[1] if y < 22 else navy[0])
                continue
            if x == 13 or y == 26:
                c.set(x, y, navy[0])
                continue
            if y == 25:
                # 3/4 front quilted blanket thickness
                c.set(x, y, navy[1] if x > 7 else navy[2])
                continue
            if y == 24:
                # Puffy front-top roll of the comforter
                c.set(x, y, navy[4] if x < 8 else navy[3])
                continue

            # Soft 3D diagonal sleeping-quilt folds + top-left sunlight
            fold_val = (x + y * 2) % 9
            if x <= 4 and y <= 17:
                col = navy[4] if fold_val not in (0, 1) else blue[3]
            elif fold_val == 0:
                col = navy[1]  # soft fabric crease trough
            elif fold_val in (1, 2) and x < 10:
                col = navy[4]  # lit fabric ridge adjacent to crease
            elif x >= 10 or y >= 22:
                col = navy[2]
            else:
                col = navy[3]
            c.set(x, y, col)

    # Traditional Edo white/sky-blue kasuri cross-stitch motifs across the quilt
    kasuri_centers = [(4, 15), (9, 15), (6, 18), (11, 19), (3, 21), (8, 22)]
    for kx, ky in kasuri_centers:
        c.set(kx, ky, white[5] if kx < 9 else cw[4])
        c.set(kx - 1, ky, blue[4])
        c.set(kx + 1, ky, blue[3])
        c.set(kx, ky - 1, blue[4])
        c.set(kx, ky + 1, navy[4])

    return c.save("se-ogv2-in-futon.png")


# =============================================================================
# 5. se-ogv2-firewood.png (32x16, 2x1) - Stacked Split Firewood Pile
# =============================================================================
def gen_firewood() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, straw, stone = R["cream"], R["straw"], R["stone"]

    # --- Ground Contact Shadow (y=13..15, x=2..30) ---
    for y in range(13, 16):
        for x in range(2, 31):
            if y == 15 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 14 and x <= 29))
    for y in range(9, 14):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    # --- Deep Cordwood Interior Backing (x=3..28, y=5..14) ---
    c.rect(3, 5, 27, 13, dw[0])

    # Receding 3/4 bark lengths visible on the right end of the stack (x=25..28, y=5..13)
    for y in range(6, 14):
        for x in range(25, 29):
            if x == 28:
                c.set(x, y, dw[1])
            elif y in (6, 9, 12):
                c.set(x, y, wood[3] if x < 27 else wood[2])
            else:
                c.set(x, y, wood[1] if ((x + y) % 2 == 0) else dw[2])

    # --- 3 Staggered Courses of Split & Cylindrical Log End-Grains (x=4..25, y=6..14) ---
    def draw_log_end(lx: int, ly: int, w_log: int, h_log: int, split_wedge: bool = False, warm: bool = False) -> None:
        # Dark bark outline
        for dy in range(h_log):
            for dx in range(w_log):
                x, y = lx + dx, ly + dy
                if split_wedge and dy == 0 and dx == w_log - 1:
                    c.set(x, y, wood[0])
                    continue
                is_edge = (dx == 0 or dx == w_log - 1 or dy == 0 or dy == h_log - 1)
                if is_edge:
                    # Bark top-left slightly warmer than bottom-right crevice
                    c.set(x, y, wood[2] if (dx == 0 and dy == 0) else (wood[1] if dx + dy < 3 else dw[0]))
                else:
                    c.set(x, y, cream[4] if not warm else cedar[6])
        # Cut end-grain face details (pale sapwood + heartwood core / split radial check)
        if w_log >= 4 and h_log >= 3:
            c.set(lx + 1, ly + 1, cream[5] if not warm else cedar[6])
            c.set(lx + 2, ly + 1, cedar[4] if warm else cedar[5])
            if h_log >= 4:
                c.set(lx + 1, ly + 2, cedar[5])
                c.set(lx + 2, ly + 2, wood[4] if warm else cedar[3])
        elif w_log == 3 and h_log >= 3:
            c.set(lx + 1, ly + 1, cream[5] if not warm else cedar[6])
            if h_log == 4:
                c.set(lx + 1, ly + 2, cedar[4])

    # Bottom tier of heavy split logs (y=11..14)
    bottom_logs = [
        (4, 11, 4, 4, False, False),
        (8, 11, 4, 4, True, True),
        (12, 11, 3, 4, False, False),
        (15, 11, 4, 4, False, True),
        (19, 11, 4, 4, True, False),
        (23, 11, 4, 4, False, True),
    ]
    for args in bottom_logs:
        draw_log_end(*args)

    # Middle staggered tier of split logs (y=8..11)
    mid_logs = [
        (4, 8, 3, 4, True, True),
        (7, 8, 4, 4, False, False),
        (11, 8, 4, 4, True, True),
        (15, 8, 3, 4, False, False),
        (18, 8, 4, 4, False, True),
        (22, 8, 4, 4, True, False),
    ]
    for args in mid_logs:
        draw_log_end(*args)

    # Upper tier tucked under plank rooflet shadow (y=6..8)
    top_logs = [
        (4, 6, 4, 3, False, True),
        (8, 6, 3, 3, True, False),
        (11, 6, 4, 3, False, False),
        (15, 6, 4, 3, True, True),
        (19, 6, 3, 3, False, False),
        (22, 6, 4, 3, False, True),
    ]
    for args in top_logs:
        draw_log_end(*args)
    # Eave overhang cast shadow across y=6
    for x in range(4, 27):
        if c.get(x, 6) in (cream[5], cream[4], cedar[6]):
            c.set(x, 6, cedar[3])

    # --- Side Timber Rack Posts & Straw Rope Binding (x=2..3 and x=26..27, y=5..14) ---
    for px in (2, 26):
        for y in range(5, 15):
            c.set(px, y, cedar[4] if px == 2 else cedar[3])
            c.set(px + 1, y, wood[2] if px == 2 else wood[1])
        # Hemp/straw binding rope around post (y=7..8)
        c.set(px, 7, straw[4]); c.set(px + 1, 7, straw[3])
        c.set(px, 8, straw[3]); c.set(px + 1, 8, straw[1])
    c.vline(1, 6, 14, wood[0])

    # --- Top Plane: Slanted Weathered Rustic Plank Rain-Cover (y=1..5, x=1..29) ---
    # 2 overlapping horizontal planks in 3/4 perspective (back plank y=1..3, front plank y=3..5)
    c.hline(2, 28, 1, wood[1])
    for x in range(1, 30):
        if x in (1, 29):
            c.set(x, 2, wood[1] if x == 1 else wood[0])
            c.set(x, 3, wood[2] if x == 1 else wood[0])
            c.set(x, 4, cedar[3] if x == 1 else wood[0])
            c.set(x, 5, wood[1] if x == 1 else dw[0])
            continue
        # Sunlit top-left weathered cedar grain
        grain = (x * 5) % 7
        c.set(x, 2, cedar[5] if (x < 16 and grain != 0) else (cedar[4] if x < 24 else cedar[3]))
        c.set(x, 3, wood[2] if grain == 3 else wood[3])  # horizontal plank overlap seam!
        c.set(x, 4, cedar[6] if (x < 12 and grain in (1, 2)) else (cedar[5] if x < 21 else cedar[4]))
        c.set(x, 5, wood[2] if x < 18 else wood[1])     # front plank lip thickness

    # Cross-battens & rustic river weight stones holding planks against Edo wind!
    for bx in (6, 21):
        c.vline(bx, 1, 5, wood[3])
        c.vline(bx + 1, 1, 5, wood[1])
    # River stones on rooflet (left x=7..9, y=2..3; right x=19..20, y=2..3)
    c.set(7, 2, stone[5]); c.set(8, 2, stone[4]); c.set(7, 3, stone[3]); c.set(8, 3, stone[1])
    c.set(19, 2, stone[5]); c.set(20, 2, stone[3]); c.set(19, 3, stone[2]); c.set(20, 3, stone[1])

    return c.save("se-ogv2-firewood.png")


# =============================================================================
# 6. se-ogv2-hedge.png (16x16, 1x1) - Trimmed Japanese Garden Boxwood Hedge
# =============================================================================
def gen_hedge() -> Path:
    c = Canvas(16, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, dw = R["wood"], R["darkwood"]

    # --- Ground Contact Shadow (y=13..15, x=1..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for x in range(3, 14):
        c.shadow(x, 15, inner=False)
    for y in range(10, 15):
        c.shadow(14, y, inner=(y >= 12))
        if y >= 11:
            c.shadow(15, y, inner=False)

    # --- Tiny Woody Boxwood Twigs / Stems at Base (y=12..14) ---
    c.rect(2, 12, 12, 13, fol[0])
    # 3 gnarled woody stems peeking under clipped foliage skirt
    for tx in (3, 7, 11):
        c.set(tx, 12, wood[3])
        c.set(tx, 13, wood[4] if tx < 10 else wood[3])
        c.set(tx + 1, 13, wood[1])
        c.set(tx, 14, wood[2])
        c.set(tx + 1, 14, dw[1])

    # --- Clipped Karikomi Boxwood Silhouette with Scalloped Leaf Clusters (y=1..12, x=0..14) ---
    # Row-by-row pixel-sculpted multi-layered 2-4px leaf clusters (keyaki reference grammar):
    #   Top plane (y=1..6): sunlit top-left crown tufts (fol[6], fol[5], moss[4], fol[4])
    #   Front brow (y=6..7): crisp 3/4 ridge catching top-left sun
    #   Shaded vertical foliage wall (y=7..12): layered leaf pockets & deep fol[0..1] crevices
    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, M4 = grn[2], grn[3], moss[4]
    _ = CLEAR

    grid: list[list[tuple[int, int, int, int]]] = [
        # y=0 (1px breathing room at top with two delicate clipped leaf tips)
        [_,  _,  _,  _,  F2, F2, _,  _,  _,  F2, F1, _,  _,  _,  _,  _],
        # y=1 (scalloped upper silhouette)
        [_,  _,  F2, F3, F5, F6, F4, F2, F3, F5, F4, F2, F1, _,  _,  _],
        # y=2 (sunlit 3/4 top crown plane - cluster row A)
        [_,  F2, F5, F6, F6, F5, F4, F5, F6, F5, F4, F4, F2, F1, _,  _],
        # y=3 (sunlit 3/4 top crown plane - leaf pocket separation & warm moss-green)
        [_,  F2, F6, F5, F4, F3, F5, F6, M4, F4, F3, F5, F4, F1, _,  _],
        # y=4 (mid-top foliage clusters)
        [F2, F4, F5, F4, F5, F6, F5, F4, F3, F5, F5, F4, F3, F2, F1, _],
        # y=5 (front-top sunlit brow of trimmed hedge - ~38% top plane complete!)
        [F2, F5, F6, F6, F5, F4, F6, F6, F5, F4, F5, F4, F3, F2, F0, _],
        # y=6 (3/4 transition ridge: bright sunlit cluster tops over upper crevices)
        [F1, F4, F5, F4, F2, F3, F5, F4, F2, F3, F4, F3, F1, F2, F0, _],
        # y=7 (upper shaded vertical wall - 4 distinct 3px leaf clusters)
        [F1, F3, F4, F3, F1, F4, F4, F3, F1, F3, F4, F2, F1, F1, F0, _],
        # y=8 (mid vertical wall - rich foliage pockets)
        [F1, F4, G3, F2, F2, F3, G2, F2, F1, F2, F3, F2, F2, F1, F0, _],
        # y=9 (lower-mid cluster undersides & secondary tufts)
        [F0, F2, F3, F1, F3, F4, F2, F1, F2, F3, F2, F1, F2, F1, F0, _],
        # y=10 (deep shaded lower foliage pockets)
        [F0, F1, F2, F1, F2, F3, F2, F0, F1, F2, F1, F0, F1, F0, _,  _],
        # y=11 (clipped bottom leaf skirt overhanging woody stems)
        [_,  F0, F1, F0, F1, F2, F1, F0, F1, F1, F0, F1, F0, _,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Reinforce lower leaf overhang notches at y=12 so foliage overlaps stems naturally
    for lx, lcol in [(1, F0), (2, F1), (5, F1), (6, F0), (9, F1), (10, F0), (12, F0)]:
        c.set(lx, 12, lcol)

    return c.save("se-ogv2-hedge.png")


def main() -> None:
    outputs = [
        gen_stall_veg(),
        gen_in_kamado(),
        gen_in_dais(),
        gen_in_futon(),
        gen_firewood(),
        gen_hedge(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
