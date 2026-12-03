#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b11_rg-bamboo.

Generates 6 Gold-standard 3/4 top-down RPG scenic Japanese countryside objects:
  1. jp-ogv2-rg-bamboo-clump.png (32x64, 2x4) - Scenic mountain bamboo grove clump
  2. jp-ogv2-rg-kakashi.png      (16x32, 1x2) - Classic rural rice-paddy scarecrow
  3. jp-ogv2-rg-moss-buddha.png  (32x32, 2x2) - Ancient moss-covered stone Buddha/Jizo
  4. jp-ogv2-rg-ropeway.png      (112x96, 7x6) - Mountain sightseeing ropeway station & gondola
  5. jp-ogv2-rg-stone-ruin.png   (64x48, 4x3) - Weathered mossy ashlar stone ruin & fallen pillar
  6. jp-ogv2-rg-sunflower.png    (48x32, 3x2) - Sunlit summer countryside sunflower patch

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
# 1. jp-ogv2-rg-bamboo-clump.png (32x64, 2x4) - Scenic Mountain Bamboo Clump
# =============================================================================
def gen_bamboo_clump() -> Path:
    c = Canvas(32, 64)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    straw, wood, soil = R["straw"], R["wood"], R["soil"]

    # --- 1) Grounded Forest-Edge Mossy Root Mound & Contact Shadow (y=55..63) ---
    for y in range(57, 63):
        for x in range(4, 30):
            dx = (x - 17.5) / 12.5
            dy = (y - 59.5) / 3.0
            d2 = dx * dx + dy * dy
            # Organic jagged turf edge like mc-c-city-tree-keyaki
            jag = 0.08 if ((x + y) % 2 == 0) else -0.06
            if d2 <= 1.0 + jag:
                c.shadow(x, y, inner=(d2 < 0.72))

    # Moss & loam root bed under the stalks (x=5..26, y=55..60)
    for y in range(55, 61):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 57.5) / 2.7
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = fol[0] if y >= 58 else moss[1]
                elif x + y < 70:
                    col = moss[4] if (x + y) % 3 != 0 else fol[4]
                elif y >= 59:
                    col = soil[2] if x % 2 == 0 else moss[1]
                else:
                    col = moss[3] if (x * 2 + y) % 3 != 0 else fol[2]
                c.set(x, y, col)

    # Fallen dry golden bamboo leaves scattered on the moss mound
    for lx, ly in [(8, 58), (9, 58), (14, 59), (15, 59), (19, 58), (20, 59)]:
        c.set(lx, ly, straw[4] if lx % 2 == 0 else straw[3])
    c.set(7, 57, straw[5])

    # --- 2) Deep Grove Interior Backing + 2 Darker Back Culms (y=20..56) ---
    # Subtle dark foliage/grove core behind mid-upper stalks
    for y in range(20, 44):
        x_l = 8 if y > 26 else 10
        x_r = 23 if y > 26 else 21
        for x in range(x_l, x_r + 1):
            c.set(x, y, fol[0] if (x + y) % 2 == 0 else grn[0])

    # Back-plane bamboo stalks (darker emerald for multi-layer grove depth)
    for bx, y0, y1, n_off in [(9, 24, 56, 3), (18, 22, 56, 6)]:
        for y in range(y0, y1 + 1):
            is_node = ((y - n_off) % 8 == 0)
            if is_node:
                c.set(bx, y, moss[3])
                c.set(bx + 1, y, fol[2])
            elif (y - n_off) % 8 == 1:
                c.set(bx, y, fol[0])
                c.set(bx + 1, y, grn[0])
            else:
                c.set(bx, y, fol[2])
                c.set(bx + 1, y, fol[1])

    # --- 3) Five Segmented Hero Bamboo Culms (y=16..59) ---
    # (x_base, y_top, y_bot, width, lean_dir, node_phase, brightness_tier)
    culms = [
        (6,  28, 57, 3, -1, 2, 1),  # Left outer culm (slight upper outward lean)
        (11, 18, 58, 3,  0, 5, 2),  # Left-center sunlit tall culm
        (15, 16, 59, 3,  0, 1, 2),  # Center king culm
        (20, 21, 58, 3,  0, 4, 1),  # Right-center culm
        (24, 29, 56, 2,  1, 0, 0),  # Right outer slender culm
    ]

    for x0, y_top, y_bot, w_c, lean, phase, bright in culms:
        for y in range(y_top, y_bot + 1):
            shift = 0
            if lean != 0 and y < y_top + 10:
                shift = lean if y < y_top + 5 else 0
            xx = x0 + shift

            # Dark material-tinted outer silhouettes on far left/right culms
            if x0 == 6:
                c.set(xx - 1, y, fol[1] if y < 44 else fol[0])
            if x0 == 24:
                c.set(xx + w_c, y, grn[0])

            rel = (y + phase) % 7
            if rel == 0 and y_top + 2 < y < y_bot - 1:
                # Pale protruding bamboo node ring (fushi)
                if w_c == 3:
                    c.set(xx, y, straw[5] if bright >= 2 else straw[4])
                    c.set(xx + 1, y, moss[5] if bright >= 1 else moss[4])
                    c.set(xx + 2, y, fol[3] if bright >= 1 else fol[2])
                else:
                    c.set(xx, y, straw[4])
                    c.set(xx + 1, y, moss[3])
            elif rel == 1 and y_top + 2 < y < y_bot - 1:
                # Crisp dark underscore shadow directly beneath each bamboo node
                for dx in range(w_c):
                    c.set(xx + dx, y, fol[1] if (dx == 0 and bright >= 1) else fol[0])
            else:
                # Cylindrical segmented culm shading (sunlit left -> emerald mid -> shaded right)
                under_canopy = y < y_top + 7
                if w_c == 3:
                    if under_canopy:
                        c0, c1, c2 = fol[3], grn[2], fol[0]
                    elif bright == 2:
                        c0 = moss[5] if rel in (2, 3) else fol[5]
                        c1 = grn[3] if rel != 6 else fol[4]
                        c2 = fol[1]
                    else:
                        c0 = fol[5] if rel in (2, 3) else fol[4]
                        c1 = fol[3] if rel != 6 else grn[2]
                        c2 = grn[1] if y < 48 else fol[0]
                    c.set(xx, y, c0)
                    c.set(xx + 1, y, c1)
                    c.set(xx + 2, y, c2)
                else:
                    c0 = fol[3] if under_canopy else fol[4]
                    c1 = fol[0] if under_canopy else grn[1]
                    c.set(xx, y, c0)
                    c.set(xx + 1, y, c1)

        # Root flare at culm foot
        c.set(x0, y_bot, moss[3] if bright >= 1 else moss[2])
        if w_c == 3:
            c.set(x0 + 1, y_bot, moss[2])
            c.set(x0 + 2, y_bot, fol[0])

    # Plump conical young bamboo shoot (takenoko) sprouting at right base (x=22..25, y=52..58)
    c.set(23, 52, fol[5]); c.set(24, 52, fol[3])
    c.set(23, 53, straw[5]); c.set(24, 53, straw[3])
    c.set(22, 54, straw[4]); c.set(23, 54, wood[4]); c.set(24, 54, wood[2]); c.set(25, 54, wood[1])
    c.set(22, 55, straw[5]); c.set(23, 55, straw[3]); c.set(24, 55, wood[3]); c.set(25, 55, wood[1])
    c.set(22, 56, wood[3]);  c.set(23, 56, straw[4]); c.set(24, 56, wood[2]); c.set(25, 56, wood[0])
    c.set(22, 57, wood[2]);  c.set(23, 57, wood[3]);  c.set(24, 57, wood[1]); c.set(25, 57, wood[0])

    # --- 4) Layered Cascading Bamboo Lance-Leaf Clusters (y=1..42, x=1..30) ---
    def draw_blade(x0: int, y0: int, dx_list: list[tuple[int, int]], cols: list[tuple[int, int, int, int]]) -> None:
        for i, (ox, oy) in enumerate(dx_list):
            col = cols[min(i, len(cols) - 1)]
            c.set(x0 + ox, y0 + oy, col)

    def bamboo_spray(cx: int, cy: int, lean_dir: int, tier: int) -> None:
        """Sculpt an overlapping fan of pointed bamboo leaf blades with deep shadow pocket."""
        # tier: 0 = lower/back shaded, 1 = mid emerald, 2 = sunlit crown
        s_dark = fol[0] if tier < 2 else fol[1]
        s_mid = grn[1] if tier == 0 else (fol[2] if tier == 1 else fol[3])
        # Under-pocket shadow mass so overlapping sprays separate cleanly in 3/4
        for py in range(cy + 1, cy + 6):
            span = 4 if py < cy + 4 else 3
            for px in range(cx - span, cx + span + 1):
                if (px - cx) * lean_dir >= -3:
                    c.set(px, py, s_dark if py >= cy + 3 else s_mid)

        if tier == 2:
            lit_hi, lit_mid, lit_tip = fol[6], fol[5], grn[4]
            shd_hi, shd_mid, shd_tip = fol[5], grn[3], fol[2]
        elif tier == 1:
            lit_hi, lit_mid, lit_tip = fol[5], fol[4], grn[3]
            shd_hi, shd_mid, shd_tip = grn[3], fol[3], fol[1]
        else:
            lit_hi, lit_mid, lit_tip = fol[4], grn[3], fol[2]
            shd_hi, shd_mid, shd_tip = fol[3], grn[2], fol[1]

        # 5 pointed drooping lance blades fanning left, center-left, center, center-right, right
        # Left-sweeping lance blades (catch top-left sunlight!)
        draw_blade(cx, cy, [(-1, 0), (-2, 0), (-3, 1), (-4, 2), (-5, 3), (-6, 4)],
                   [lit_hi, lit_hi, lit_mid, lit_mid, lit_tip, fol[1]])
        draw_blade(cx, cy, [(0, -1), (-1, -1), (-2, 0), (-3, 0), (-4, 1), (-5, 2)],
                   [lit_hi, lit_hi, fol[6] if tier == 2 else lit_hi, lit_mid, lit_tip, fol[2]])
        # Central drooping front lance blade
        draw_blade(cx, cy, [(0, 0), (-1, 1), (-1, 2), (-2, 3), (-2, 4), (-2, 5)],
                   [lit_hi, lit_mid, lit_mid, shd_mid, shd_tip, s_dark])
        draw_blade(cx, cy, [(0, 0), (1, 1), (1, 2), (1, 3), (2, 4), (2, 5)],
                   [lit_mid, shd_hi, shd_mid, shd_mid, shd_tip, s_dark])
        # Right-sweeping lance blades
        draw_blade(cx, cy, [(1, -1), (2, 0), (3, 0), (4, 1), (5, 2), (6, 3)],
                   [lit_mid, shd_hi, shd_mid, shd_mid, shd_tip, fol[0]])
        draw_blade(cx, cy, [(1, 0), (2, 1), (3, 2), (4, 3), (5, 4)],
                   [shd_hi, shd_mid, shd_mid, shd_tip, fol[0]])
        # Crown highlight tuft at stem node of spray
        c.set(cx - 1, cy - 1, moss[5] if tier == 2 else lit_hi)
        c.set(cx, cy - 1, lit_hi)

    # Layer sprays back-to-front, bottom-to-top for natural 3/4 canopy stacking:
    # Lower side sprigs & central overlapping frond skirt (y=30..42)
    bamboo_spray(8,  34, -1, 0)
    bamboo_spray(23, 35,  1, 0)
    bamboo_spray(15, 32,  0, 1)  # Overlaps mid-culms so stalks emerge from foliage!

    # Mid canopy sprays (y=18..31)
    bamboo_spray(7,  24, -1, 1)
    bamboo_spray(24, 25,  1, 0)
    bamboo_spray(12, 22, -1, 1)
    bamboo_spray(19, 23,  1, 1)
    bamboo_spray(15, 19,  0, 2)

    # Upper sunlit crown plumes (y=2..18)
    bamboo_spray(9,  13, -1, 2)
    bamboo_spray(22, 14,  1, 1)
    bamboo_spray(12, 8,  -1, 2)
    bamboo_spray(19, 9,   1, 2)
    bamboo_spray(15, 4,   0, 2)  # Apex crown plume (reaches y=2..3)

    # Crisp apex bamboo tip blades & sunlit leaf glints at top-left
    c.set(14, 1, fol[3]); c.set(15, 1, fol[5]); c.set(16, 2, fol[4])
    c.set(13, 2, fol[6]); c.set(14, 2, moss[5]); c.set(15, 2, fol[6])
    for gx, gy in [(8, 11), (9, 12), (11, 7), (14, 3), (14, 18), (6, 23)]:
        c.set(gx, gy, fol[6])

    # Delicate side bamboo twigs connecting lower sprays to culm nodes
    c.set(5, 33, straw[3]); c.set(6, 34, straw[4])
    c.set(24, 34, straw[2]); c.set(23, 35, straw[3])

    return c.save("jp-ogv2-rg-bamboo-clump.png")


# =============================================================================
# 2. jp-ogv2-rg-kakashi.png (16x32, 1x2) - Classic Rural Rice-Paddy Scarecrow
# =============================================================================
def gen_kakashi() -> Path:
    c = Canvas(16, 32)
    straw, wood, cedar = R["straw"], R["wood"], R["cedar"]
    navy, blue = R["navy"], R["blue"]
    cream, kinari, white = R["cream"], R["kinari"], R["white"]
    red, yel = R["red"], R["yellow"]
    fol, moss, soil = R["foliage"], R["moss"], R["soil"]
    ink = R["ink"]

    # --- 1) Grounded Rice-Paddy Mound & Contact Shadow (y=26..31) ---
    for x in range(4, 14):
        c.shadow(x, 29, inner=(x <= 12))
        c.shadow(x, 30, inner=(5 <= x <= 11))
    for x in range(6, 13):
        c.shadow(x, 31, inner=False)
    c.shadow(14, 29, inner=False)
    c.shadow(13, 28, inner=True)

    # Paddy ridge soil mound (aze, x=3..12, y=27..29) + young green rice tufts
    c.hline(5, 10, 27, soil[3])
    c.hline(4, 11, 28, soil[2])
    c.set(4, 28, soil[3]); c.set(5, 28, soil[4]); c.set(11, 28, soil[1])
    c.hline(5, 10, 29, soil[1])
    # Sprouting paddy grass/rice blades on mound
    c.set(3, 27, fol[4]); c.set(4, 26, fol[5]); c.set(4, 27, fol[3]); c.set(5, 27, moss[4])
    c.set(10, 27, fol[3]); c.set(11, 26, fol[4]); c.set(11, 27, fol[2]); c.set(12, 27, fol[1])

    # --- 2) Central Vertical Bamboo Stake (x=7..8, y=22..28) ---
    for y in range(22, 29):
        if y == 25:
            # Pale bamboo node on stake
            c.set(7, y, straw[5])
            c.set(8, y, straw[3])
        else:
            c.set(7, y, cedar[5] if y < 25 else straw[4])
            c.set(8, y, wood[3] if y < 26 else wood[2])
    c.vline(6, 23, 27, wood[1])
    c.vline(9, 23, 27, wood[0])

    # --- 3) Horizontal Bamboo Cross-Pole + Hanging Red Naruko Clapper (y=12..16) ---
    # Left bamboo arm end + golden straw cuff tufts (x=0..3, y=12..13)
    c.set(0, 12, straw[5]); c.set(1, 12, straw[4]); c.set(2, 12, straw[5]); c.set(3, 11, straw[4])
    c.set(1, 13, wood[2]);  c.set(2, 13, straw[3]); c.set(2, 14, straw[4])
    # Right bamboo arm end + straw cuff tufts (x=12..15, y=12..13)
    c.set(12, 12, straw[4]); c.set(13, 12, straw[4]); c.set(14, 12, straw[3]); c.set(15, 12, straw[1])
    c.set(13, 13, straw[2]); c.set(14, 13, wood[2]);  c.set(13, 14, straw[3])

    # Red wooden Naruko bird-clapper dangling from left bamboo arm (x=1..2, y=14..16)
    c.set(1, 14, straw[3])
    c.set(1, 15, red[4]); c.set(2, 15, red[2])
    c.set(1, 16, yel[4]); c.set(2, 16, red[1])

    # --- 4) Indigo Kasuri / Plaid Farmer Coat (Noragi) & Straw Waist Rope (y=11..22) ---
    # Wide kimono sleeves (left x=3..4, right x=11..12, y=12..16)
    for y in range(12, 17):
        # Left sunlit indigo sleeve
        c.set(3, y, navy[3] if y < 16 else navy[1])
        c.set(4, y, navy[4] if y in (12, 13) else navy[3])
        # Right shaded indigo sleeve
        c.set(11, y, navy[2] if y < 15 else navy[1])
        c.set(12, y, navy[0])
    # Kasuri stitch highlights on sleeves
    c.set(4, 14, blue[4]); c.set(11, 13, blue[3])

    # Main kimono torso (x=5..10, y=11..21)
    for y in range(11, 22):
        for x in range(5, 11):
            if x == 5:
                col = navy[3] if y < 17 else navy[2]
            elif x == 10:
                col = navy[0]
            elif x >= 8:
                col = navy[2] if y < 16 else navy[1]
            else:
                col = navy[3]
            c.set(x, y, col)

    # Crisp overlapped collar (eri) at chest (y=11..14, x=6..9)
    c.set(7, 11, white[5]); c.set(8, 11, cream[4])
    c.set(6, 11, navy[1]);  c.set(9, 11, navy[1])
    c.set(7, 12, navy[4]);  c.set(8, 12, navy[1])
    c.set(8, 13, navy[4]);  c.set(7, 13, navy[2])

    # Woven white/sky-blue kasuri plaid cross-motifs on torso
    c.set(6, 14, white[5]); c.set(5, 14, blue[4]); c.set(6, 15, blue[4])
    c.set(9, 15, blue[3])
    c.set(6, 20, blue[4]);  c.set(9, 19, white[4]); c.set(9, 20, blue[3])
    c.hline(5, 10, 21, navy[0])  # Bottom coat hem shadow

    # Thick twisted straw waist rope (obi, y=17..18, x=5..10) + front knot
    c.set(5, 17, straw[3]); c.set(6, 17, straw[5]); c.set(7, 17, yel[4])
    c.set(8, 17, straw[4]); c.set(9, 17, straw[3]); c.set(10, 17, wood[2])
    c.set(5, 18, wood[2]);  c.set(6, 18, straw[3]); c.set(7, 18, straw[5])
    c.set(8, 18, straw[4]); c.set(9, 18, straw[2]); c.set(10, 18, wood[1])
    # Hanging straw rope ends
    c.set(7, 19, straw[4]); c.set(8, 19, straw[2]); c.set(7, 20, straw[3])

    # Golden straw stuffing fringe peeking beneath coat hem (y=22, x=5..10)
    for sx, scol in [(5, straw[4]), (6, straw[5]), (7, straw[3]), (8, straw[4]), (9, straw[2]), (10, wood[2])]:
        c.set(sx, 22, scol)

    # --- 5) Stuffed Kinari Cloth Head (Henohenomoheji) & Red Tie (x=5..10, y=7..10) ---
    c.hline(5, 10, 7, cream[2])  # Under-hat brim cast shadow
    # Row y=8: eyes
    c.set(5, 8, kinari[1]); c.set(6, 8, ink[1]);   c.set(7, 8, cream[6])
    c.set(8, 8, cream[5]);  c.set(9, 8, ink[1]);   c.set(10, 8, kinari[0])
    # Row y=9: nose & cheeks
    c.set(5, 9, kinari[1]); c.set(6, 9, cream[6]); c.set(7, 9, cream[5])
    c.set(8, 9, ink[2]);    c.set(9, 9, cream[4]); c.set(10, 9, kinari[0])
    # Row y=10: red sugegasa chin-cord tie & straw neck tuft
    c.set(5, 10, straw[4]); c.set(6, 10, red[4]);  c.set(7, 10, cream[4])
    c.set(8, 10, red[3]);   c.set(9, 10, cream[3]); c.set(10, 10, straw[2])

    # --- 6) Conical Woven Straw Sugegasa Hat in 3/4 Perspective (x=2..13, y=1..7) ---
    S0, S1, S2, S3, S4, S5 = straw[0], straw[1], straw[2], straw[3], straw[4], straw[5]
    W1, W2, Y5, R3 = wood[1], wood[2], yel[5], red[3]
    _ = CLEAR

    hat_rows = [
        # y=1: pointed top knot (bozu)
        (1, [_,  _,  _,  _,  _,  _,  _,  S4, S2, _,  _,  _,  _,  _,  _,  _]),
        # y=2: upper cone + tiny red cord wrap
        (2, [_,  _,  _,  _,  _,  _,  S2, S5, R3, W2, _,  _,  _,  _,  _,  _]),
        # y=3: sunlit upper-left slope, shaded right slope
        (3, [_,  _,  _,  _,  S2, S5, Y5, S5, S4, S3, S2, W1, _,  _,  _,  _]),
        # y=4: radial woven sedge ribs across 3/4 cone
        (4, [_,  _,  _,  S2, S5, Y5, S4, S5, S3, S4, S2, S1, W1, _,  _,  _]),
        # y=5: broad conical skirt
        (5, [_,  _,  S2, S5, S4, S5, S4, S3, S4, S3, S2, S2, S1, W1, _,  _]),
        # y=6: wide sunlit front sugegasa rim
        (6, [_,  _,  W2, S4, S5, S5, S4, S4, S3, S3, S2, S2, W2, W1, _,  _]),
    ]
    for hy, hrow in hat_rows:
        for hx, hcol in enumerate(hrow):
            if hcol is not CLEAR:
                c.set(hx, hy, hcol)
    # Drooped outer brim underside tips at y=7
    c.set(2, 7, W1); c.set(3, 7, S1); c.set(4, 7, W2)
    c.set(11, 7, W2); c.set(12, 7, W1); c.set(13, 7, S0)

    return c.save("jp-ogv2-rg-kakashi.png")


# =============================================================================
# 3. jp-ogv2-rg-moss-buddha.png (32x32, 2x2) - Mossy Granite Seated Buddha/Jizo
# =============================================================================
def gen_moss_buddha() -> Path:
    c = Canvas(32, 32)
    stone, flag = R["stone"], R["flagstone"]
    moss, fol = R["moss"], R["foliage"]
    red, maple = R["red"], R["maple"]
    white, cream = R["white"], R["cream"]

    # --- 1) Grounded Contact Shadow (bottom-right, y=25..31, x=4..30) ---
    for y in range(27, 32):
        for x in range(4, 31):
            if y == 31 and (x < 7 or x > 28):
                continue
            if y == 27 and x < 26:
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 28))
    for y in range(23, 28):
        c.shadow(28, y, inner=True)
        c.shadow(29, y, inner=False)

    # --- 2) Lower Carved Ashlar Stone Plinth (Daiza, x=3..27, y=25..29) ---
    # 3/4 Top Ledge of lower stone base (y=25, x=3..27)
    c.hline(4, 26, 25, stone[5])
    c.hline(16, 26, 25, stone[4])
    c.set(3, 25, stone[2]); c.set(27, 25, stone[1])

    # Vertical dressed stone blocks (y=26..29, x=3..27)
    for y in range(26, 30):
        for x in range(3, 28):
            if y == 29:
                c.set(x, y, stone[0])
                continue
            if x == 3:
                c.set(x, y, stone[2] if y < 28 else stone[1])
                continue
            if x == 27:
                c.set(x, y, stone[0])
                continue
            # Vertical mortar joints at x=9, 15, 21
            if x in (9, 15, 21):
                c.set(x, y, stone[1] if y == 26 else stone[0])
            elif y == 26:
                c.set(x, y, stone[4] if x < 16 else flag[3])
            elif y == 27:
                c.set(x, y, flag[3] if x < 15 else stone[2])
            else:
                c.set(x, y, stone[2] if x < 15 else stone[1])

    # --- 3) Sculpted Lotus-Petal Pedestal (Renge-za, x=5..25, y=21..25) ---
    # 5 carved upturned lotus petals: (6..9), (10..13), (14..17), (18..21), (22..24)
    c.hline(6, 24, 21, stone[4])
    petals = [(6, 9, True), (10, 13, True), (14, 17, True), (18, 21, False), (22, 24, False)]
    for px0, px1, is_lit in petals:
        for y in range(22, 25):
            for x in range(px0, px1 + 1):
                if x == px0 and px0 > 6:
                    c.set(x, y, stone[1])  # carved petal groove
                elif y == 22:
                    c.set(x, y, stone[6] if (is_lit and x == px0 + 1) else (stone[5] if is_lit else stone[4]))
                elif y == 23:
                    c.set(x, y, stone[4] if is_lit else stone[3])
                else:
                    c.set(x, y, stone[2] if is_lit else stone[1])
    c.vline(5, 22, 24, stone[2])
    c.vline(25, 22, 24, stone[0])

    # --- 4) Boat-Shaped Stone Halo Stele (Funagata Kohai, x=5..25, y=1..21) ---
    # Pointed mandorla arch profile per row y=1..21: (x_left, x_right_face, x_right_slab)
    halo_bounds: dict[int, tuple[int, int, int]] = {
        1:  (14, 16, 17),
        2:  (12, 18, 19),
        3:  (10, 20, 21),
        4:  (9,  21, 22),
        5:  (8,  22, 23),
        6:  (7,  22, 24),
        7:  (6,  23, 25),
        8:  (6,  23, 25),
        9:  (5,  23, 25),
        10: (5,  23, 25),
        11: (5,  23, 25),
        12: (5,  23, 25),
        13: (5,  23, 25),
        14: (5,  23, 25),
        15: (5,  23, 25),
        16: (6,  23, 25),
        17: (6,  23, 25),
        18: (6,  23, 25),
        19: (6,  23, 24),
        20: (6,  23, 24),
        21: (6,  23, 24),
    }

    for y, (xl, xrf, xrs) in halo_bounds.items():
        for x in range(xl, xrs + 1):
            # 3/4 receding stone slab side thickness on right (x > xrf)
            if x == xrs:
                c.set(x, y, stone[0])
            elif x > xrf:
                c.set(x, y, stone[2] if y < 10 else stone[1])
            elif x == xl:
                # Material-tinted left contour
                c.set(x, y, stone[2] if y < 12 else stone[1])
            elif x <= xl + 2 or y <= 3 or (x >= xrf - 1):
                # Raised outer frame of boat halo (bright sunlit top-left bevel!)
                if x + y < 20:
                    c.set(x, y, stone[6] if (x == xl + 1 and y < 13) else stone[5])
                elif x > 18:
                    c.set(x, y, stone[3] if y < 12 else stone[2])
                else:
                    c.set(x, y, flag[4] if (x + y) % 2 == 0 else stone[4])
            else:
                # Deep recessed carved niche behind seated Buddha so statue pops in 3D relief!
                dx_h = x - 15
                dy_h = y - 8
                r2 = dx_h * dx_h + dy_h * dy_h
                if 16 <= r2 <= 25 and y <= 12:
                    # Subtle carved head-nimbus groove ring inside stone niche
                    c.set(x, y, stone[3] if x < 16 else flag[2])
                else:
                    c.set(x, y, flag[1] if x > 15 else stone[2])

    # --- 5) High-Relief Seated Stone Buddha / Jizo Statue (x=8..22, y=5..21) ---
    # A) Serene Monastic Carved Head (x=12..18, y=5..11) + Ears
    for y in range(5, 12):
        x0 = 13 if y in (5, 11) else 12
        x1 = 17 if y in (5, 11) else 18
        for x in range(x0, x1 + 1):
            if x == x1 and y >= 6:
                c.set(x, y, stone[2])  # shaded right cheek contour
            elif x <= 14 and y <= 9:
                c.set(x, y, stone[6])  # sunlit smooth granite brow & left cheek
            elif x <= 16 and y <= 10:
                c.set(x, y, stone[5])
            else:
                c.set(x, y, stone[4] if y < 10 else stone[3])

    # Elongated wisdom ears (x=11 and x=19, y=8..10)
    c.set(11, 8, stone[5]); c.set(11, 9, stone[4]); c.set(11, 10, stone[3])
    c.set(19, 8, stone[3]); c.set(19, 9, stone[2]); c.set(19, 10, stone[1])
    # Sacred forehead urna dot + closed meditative eyes + calm nose bridge
    c.set(15, 6, white[6])
    c.set(13, 8, stone[2]); c.set(14, 8, stone[1])  # left closed eye
    c.set(16, 8, stone[1]); c.set(17, 8, stone[1])  # right closed eye
    c.set(15, 8, stone[6]); c.set(15, 9, stone[5])  # nose bridge highlight
    c.set(14, 10, stone[3]); c.set(15, 10, stone[2]); c.set(16, 10, stone[3])  # serene smile crease

    # B) Draped Monastic Shoulders, Sleeves & Crossed Lotus Knees (x=8..22, y=12..21)
    body_spans = {
        12: (10, 20),
        13: (9,  21),
        14: (9,  21),
        15: (8,  21),
        16: (8,  22),
        17: (8,  22),
        18: (7,  22),
        19: (7,  23),
        20: (7,  23),
        21: (8,  22),
    }
    for y, (bx0, bx1) in body_spans.items():
        for x in range(bx0, bx1 + 1):
            if x == bx1:
                c.set(x, y, stone[0] if y >= 17 else stone[1])
            elif x == bx0:
                c.set(x, y, stone[3] if y >= 18 else stone[4])
            elif y >= 18:
                # Crossed lotus knees (kekkafuza): sunlit left knee, folded drapery center, shaded right knee
                if y == 18 and 9 <= x <= 13:
                    c.set(x, y, stone[6] if x <= 11 else stone[5])
                elif y == 18 and 17 <= x <= 21:
                    c.set(x, y, stone[4] if x <= 19 else stone[3])
                elif y == 21:
                    c.set(x, y, stone[1] if x > 14 else stone[2])
                elif (x + y) % 4 == 0:
                    c.set(x, y, stone[2])  # diagonal carved robe fold crease
                else:
                    c.set(x, y, stone[5] if x < 13 else (stone[4] if x < 18 else stone[3]))
            else:
                # Draped monastic robe sleeves
                if x <= 11:
                    c.set(x, y, stone[6] if x == 9 and y <= 14 else stone[5])
                elif x >= 19:
                    c.set(x, y, stone[3] if y <= 14 else stone[2])
                else:
                    c.set(x, y, stone[4])

    # C) Curved Vermilion Votive Cloth Bib (Yodarekake, x=10..20, y=11..15)
    bib_pixels = [
        (10, 11, red[4]), (11, 11, red[5]), (19, 11, red[3]), (20, 11, red[2]),
        (10, 12, red[4]), (11, 12, red[5]), (12, 12, red[4]), (13, 12, red[3]),
        (14, 12, red[3]), (15, 12, red[4]), (16, 12, red[3]), (17, 12, red[3]),
        (18, 12, red[2]), (19, 12, red[2]), (20, 12, red[1]),
        (11, 13, red[3]), (12, 13, red[4]), (13, 13, red[5]), (14, 13, red[4]),
        (15, 13, red[3]), (16, 13, red[4]), (17, 13, red[2]), (18, 13, red[2]), (19, 13, red[1]),
        (12, 14, red[2]), (13, 14, red[3]), (14, 14, red[4]), (15, 14, red[3]),
        (16, 14, red[2]), (17, 14, red[2]), (18, 14, maple[1]),
        (13, 15, maple[1]), (14, 15, red[2]), (15, 15, red[2]), (16, 15, maple[1]), (17, 15, maple[0]),
    ]
    for rx, ry, rcol in bib_pixels:
        c.set(rx, ry, rcol)

    # D) Meditating Stone Hands Cradling Sacred Hoju Gem in Lap (x=13..17, y=16..17)
    c.set(15, 15, cream[6])  # Hoju sacred wish-jewel tip
    c.set(14, 16, stone[5]); c.set(15, 16, stone[6]); c.set(16, 16, stone[4])
    c.set(13, 17, stone[5]); c.set(14, 17, stone[4]); c.set(15, 17, stone[4]); c.set(16, 17, stone[3]); c.set(17, 17, stone[2])

    # --- 6) Lush Velvet Green Moss Cushions Across Halo & Plinth ---
    def moss_patch(coords: list[tuple[int, int, int]]) -> None:
        # idx: 5=bright sunlit moss, 4=lit, 3=mid, 2=shaded, 1=crevice
        for mx, my, mi in coords:
            col = fol[5] if mi == 6 else moss[mi]
            c.set(mx, my, col)

    # Upper-right halo moss cap (x=16..24, y=2..8)
    moss_patch([
        (16, 2, 5), (17, 2, 5), (18, 2, 4),
        (17, 3, 6), (18, 3, 5), (19, 3, 4), (20, 3, 3),
        (18, 4, 4), (19, 4, 5), (20, 4, 4), (21, 4, 3), (22, 4, 2),
        (19, 5, 3), (20, 5, 4), (21, 5, 3), (22, 5, 2), (23, 5, 1),
        (21, 6, 3), (22, 6, 3), (23, 6, 2), (24, 6, 1),
        (22, 7, 2), (23, 7, 1),
    ])
    # Left halo rim moss cushion (x=5..8, y=10..15)
    moss_patch([
        (5, 10, 4), (6, 10, 5),
        (5, 11, 5), (6, 11, 6), (7, 11, 4),
        (5, 12, 4), (6, 12, 5), (7, 12, 3), (8, 12, 2),
        (5, 13, 3), (6, 13, 4), (7, 13, 2),
        (5, 14, 2), (6, 14, 2),
    ])
    # Left plinth & lotus base moss (x=3..9, y=23..28)
    moss_patch([
        (5, 23, 4), (6, 23, 5),
        (4, 24, 5), (5, 24, 6), (6, 24, 4), (7, 24, 3),
        (3, 25, 4), (4, 25, 5), (5, 25, 4), (6, 25, 3), (7, 25, 2),
        (3, 26, 3), (4, 26, 4), (5, 26, 3), (6, 26, 2), (8, 26, 3),
        (4, 27, 2), (5, 27, 2), (6, 27, 1),
    ])
    # Right plinth & lotus moss (x=20..26, y=22..27)
    moss_patch([
        (21, 22, 4), (22, 22, 3),
        (20, 23, 4), (21, 23, 5), (22, 23, 3), (23, 23, 2),
        (21, 24, 3), (22, 24, 4), (23, 24, 3), (24, 24, 2),
        (22, 25, 3), (23, 25, 3), (24, 25, 2), (25, 25, 1),
        (23, 26, 2), (24, 26, 1),
    ])

    # --- 7) Foreground Carved Stone Offering Bowl & 3-Pebble Cairn (y=26..30) ---
    # Tiny stone offering bowl filled with white rice mound (x=12..18, y=26..30)
    c.set(14, 26, white[6]); c.set(15, 26, white[6]); c.set(16, 26, cream[5])
    c.set(12, 27, stone[4]); c.set(13, 27, stone[5]); c.set(14, 27, white[6])
    c.set(15, 27, cream[5]); c.set(16, 27, cream[4]); c.set(17, 27, stone[3]); c.set(18, 27, stone[1])
    c.set(12, 28, stone[3]); c.set(13, 28, stone[5]); c.set(14, 28, stone[4])
    c.set(15, 28, stone[3]); c.set(16, 28, stone[2]); c.set(17, 28, stone[2]); c.set(18, 28, stone[0])
    c.hline(13, 17, 29, stone[1])
    c.set(13, 29, stone[2]); c.set(17, 29, stone[0])
    c.hline(14, 16, 30, stone[0])

    # Tiny stacked river-pebble cairn (tsumi-ishi) on right (x=25..28, y=26..30)
    c.set(26, 26, stone[5]); c.set(27, 26, stone[3])
    c.set(25, 27, stone[5]); c.set(26, 27, stone[4]); c.set(27, 27, stone[2])
    c.set(25, 28, stone[4]); c.set(26, 28, flag[4]);  c.set(27, 28, stone[2]); c.set(28, 28, stone[0])
    c.set(25, 29, stone[2]); c.set(26, 29, stone[1]); c.set(27, 29, stone[0])

    return c.save("jp-ogv2-rg-moss-buddha.png")


# =============================================================================
# 4. jp-ogv2-rg-ropeway.png (112x96, 7x6) - Mountain Ropeway Station & Gondola
# =============================================================================
def gen_ropeway() -> Path:
    c = Canvas(112, 96)
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    steel, kuro, kawara, ibu = R["steel"], R["kuro"], R["kawara"], R["ibushi"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    stone, flag, moss = R["stone"], R["flagstone"], R["moss"]
    glass, cw, white, cream = R["glass"], R["coolwhite"], R["white"], R["cream"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    navy, blue, teal, fol, grn = R["navy"], R["blue"], R["teal"], R["foliage"], R["green"]

    # --- 1) Grounded Contact Shadow Along Mountain Retaining Base (y=88..94) ---
    for y in range(88, 95):
        for x in range(5, 97):
            if y == 94 and (x < 9 or x > 94):
                continue
            c.shadow(x, y, inner=(y <= 92 and x <= 94))
    for y in range(47, 92):
        c.shadow(93, y, inner=True)
        c.shadow(94, y, inner=(y >= 65))
        if y >= 70:
            c.shadow(95, y, inner=False)

    # --- 2) Ashlar Mountain Stone Plinth & Concrete Entrance Steps (x=4..92, y=80..91) ---
    c.hline(4, 92, 80, stone[5])
    c.hline(52, 92, 80, stone[4])
    for y in range(81, 91):
        for x in range(4, 93):
            if y == 90:
                c.set(x, y, stone[0])
                continue
            if x == 4:
                c.set(x, y, stone[2] if y < 86 else stone[1])
                continue
            if x == 92:
                c.set(x, y, stone[0])
                continue
            # Staggered battered stone blocks (2 courses: y=81..85, y=86..89)
            course = 0 if y <= 85 else 1
            seam_x = ((x + course * 5) % 10 == 0)
            seam_y = (y == 85)
            if seam_x or seam_y:
                c.set(x, y, stone[1] if (y < 86 and x < 50) else stone[0])
            elif y in (81, 86):
                c.set(x, y, stone[5] if x < 35 else (stone[4] if x < 70 else flag[3]))
            else:
                v = ((x // 10) + course) % 3
                if x < 45:
                    col = stone[4] if v == 0 else (flag[3] if v == 1 else stone[3])
                else:
                    col = stone[3] if v == 0 else (flag[2] if v == 1 else stone[2])
                c.set(x, y, col)

    # Alpine moss flecks on lower stone retaining wall corners
    for mx, my, mi in [
        (5, 87, 4), (6, 88, 3), (7, 88, 4), (6, 89, 2), (8, 89, 2),
        (51, 87, 3), (52, 88, 4), (53, 88, 2), (89, 87, 3), (90, 88, 2), (91, 89, 1),
    ]:
        c.set(mx, my, moss[mi])

    # Concrete entrance stairs in front of double doors (x=29..49, y=81..91)
    for step_i, sy in enumerate((81, 84, 87)):
        sx0, sx1 = 29, 49
        c.hline(sx0, sx1, sy, conc[6] if step_i == 0 else conc[5])
        c.hline(sx0, sx1, sy + 1, conc[4])
        c.hline(sx0, sx1, sy + 2, conc[2])
        # Subtle yellow step-edge safety nosing on top step
        if step_i == 0:
            c.hline(31, 47, sy, yel[4])
    c.hline(29, 49, 90, conc[0])
    # Brushed steel entrance handrails (x=29..30 and x=48..49, y=77..89)
    for hx in (29, 49):
        c.vline(hx, 77, 89, steel[5] if hx == 29 else steel[3])
        c.vline(hx + (1 if hx == 29 else -1), 79, 89, steel[1])

    # --- 3) Left Wing: Concrete & Cedar Sightseeing Station House (x=4..54, y=28..80) ---
    # A) 3/4 Roof Slab & Concrete Parapet (x=4..54, y=28..45)
    c.rect(4, 28, 54, 45, pave[3])
    # Outer parapet outline & sunlit 2px coping wall
    c.hline(5, 53, 28, conc[1])
    c.hline(5, 53, 29, conc[6])
    c.hline(6, 52, 30, conc[2])  # inner north parapet drop shadow
    c.vline(4, 29, 45, conc[1])
    c.vline(5, 29, 44, conc[6])
    c.vline(6, 30, 43, conc[4])
    c.vline(53, 29, 44, conc[3])
    c.vline(54, 29, 45, conc[0])

    # Recessed waterproofed tar/gravel roof deck (x=7..52, y=31..43)
    for y in range(31, 44):
        for x in range(7, 53):
            if y == 31 or x == 7:
                c.set(x, y, pave[1])  # parapet cast shadow
            elif x % 9 == 0:
                c.set(x, y, pave[2])  # membrane seam
            else:
                c.set(x, y, pave[4] if ((x + y * 3) % 5 == 0 and x < 35) else (pave[3] if x < 42 else ibu[3]))

    # Front parapet coping wall (y=44..45)
    c.hline(5, 53, 44, conc[6])
    c.hline(38, 53, 44, conc[5])
    c.hline(4, 54, 45, conc[4])

    # Rooftop HVAC / Cable-Winch Cooling Unit (x=10..23, y=31..40) + shadow
    c.rect(11, 33, 25, 41, pave[1])
    c.rect(10, 31, 23, 35, steel[5])
    c.hline(10, 23, 31, steel[2])
    c.vline(10, 31, 40, steel[2])
    c.vline(23, 31, 40, steel[1])
    c.hline(11, 22, 32, steel[6])
    # Circular dark fan grille on top of rooftop unit (x=13..18, y=32..34)
    c.rect(13, 32, 18, 34, kuro[1])
    c.set(15, 33, steel[4]); c.set(16, 33, steel[3])
    # Front louvered face of HVAC unit (y=36..40)
    c.rect(11, 36, 22, 39, steel[3])
    for ly in (37, 39):
        c.hline(12, 17, ly, kuro[1])
        c.hline(19, 21, ly, kuro[1])
    c.hline(10, 23, 40, steel[1])
    # Conduit pipe on roof
    c.hline(24, 32, 37, steel[5])
    c.hline(24, 32, 38, pave[1])

    # Rooftop safety weather/beacon mast (x=45..48, y=22..34)
    c.vline(46, 24, 34, steel[5])
    c.vline(47, 24, 34, steel[2])
    c.hline(45, 48, 34, steel[1])
    c.set(46, 22, red[5]); c.set(47, 22, red[3])
    c.set(46, 23, org[5]); c.set(47, 23, red[4])

    # B) Warm Cedar Timber Eave Overhang & Rafter Brackets (x=3..55, y=46..48)
    c.hline(3, 55, 46, cedar[6])
    c.hline(36, 55, 46, cedar[5])
    c.set(3, 46, wood[2]); c.set(55, 46, wood[1])
    c.hline(3, 55, 47, wood[3])
    c.hline(4, 54, 48, dw[1])
    for rx in range(5, 53, 4):
        c.set(rx, 47, cedar[5] if rx < 34 else cedar[4])
        c.set(rx + 1, 47, wood[4])
        c.set(rx, 48, cedar[3])

    # C) Station Front Architectural Concrete & Cedar Louver Facade (x=5..53, y=49..79)
    for y in range(49, 80):
        for x in range(5, 54):
            if x == 5:
                c.set(x, y, wood[1])
            elif x in (6, 7):
                # Left vertical cedar timber pilaster
                c.set(x, y, cedar[5] if x == 6 and y > 50 else wood[3])
            elif x in (51, 52):
                # Right cedar timber pilaster
                c.set(x, y, cedar[4] if x == 51 and y > 50 else wood[2])
            elif x == 53:
                c.set(x, y, wood[0])
            elif y == 49:
                c.set(x, y, conc[1])  # deep eave shadow
            elif y == 50:
                c.set(x, y, conc[2])
            else:
                # Board-formed architectural concrete with tie-rod dimples
                if y % 7 == 0:
                    c.set(x, y, conc[3] if x < 32 else conc[2])
                elif (x % 8 == 3) and (y % 7 == 3):
                    c.set(x, y, conc[2])
                else:
                    c.set(x, y, conc[5] if x < 24 else (conc[4] if x < 42 else conc[3]))

    # D) Crisp Station Fascia Signboard: Mountain Emblem + "山頂駅" (x=9..49, y=51..60)
    c.rect(9, 51, 49, 60, wood[1])
    c.hline(10, 48, 51, cedar[5])
    c.hline(10, 48, 60, wood[0])
    c.rect(10, 52, 48, 59, navy[1])
    c.hline(10, 48, 52, navy[2])

    # Twin snow-capped alpine peaks + tiny red cable-car badge (x=11..19, y=53..58)
    mountain_icon = [
        (14, 53, white[6]), (17, 54, white[6]),
        (13, 54, white[6]), (14, 54, cw[4]),   (15, 54, white[5]),
        (12, 55, teal[4]),  (13, 55, white[5]), (14, 55, teal[3]), (16, 55, white[6]), (17, 55, cw[4]), (18, 55, teal[3]),
        (11, 56, teal[3]),  (12, 56, teal[4]),  (13, 56, teal[2]), (15, 56, teal[4]),  (16, 56, teal[3]), (17, 56, teal[2]), (18, 56, teal[1]),
        (11, 57, fol[4]),   (12, 57, fol[3]),   (13, 57, teal[2]), (14, 57, fol[3]),   (15, 57, fol[4]),  (16, 57, fol[2]),  (17, 57, teal[1]),
    ]
    for ix, iy, icol in mountain_icon:
        c.set(ix, iy, icol)
    c.set(18, 53, red[4]); c.set(19, 53, red[3])  # red dot accent

    # Crisp 1x-legible pixel Kanji "山 頂 駅" (7px tall, y=53..58, x=22..46)
    kanji_rows = [
        # 山 (x=22..28)    頂 (x=30..36)    駅 (x=38..46)
        "   #       ### ###  #### ####",
        "   #        #  # #  # #  #  #",
        " # # #      #  ###  #### ####",
        " # # #      #  # #  # #  # # ",
        " #####      #  ###  #### #  #",
        " #   #     ##   # # ..## #  #",
    ]
    for ry, kline in enumerate(kanji_rows):
        y = 53 + ry
        for rx, ch in enumerate(kline):
            x = 21 + rx
            if ch == "#":
                c.set(x + 1, y + 1, navy[0])  # 1px drop shadow first
        for rx, ch in enumerate(kline):
            x = 21 + rx
            if ch == "#":
                c.set(x, y, white[6] if ry < 4 else cream[6])
            elif ch == ".":
                c.set(x, y, yel[4])

    # E) Panoramic Ticket Window + Warm Lit Ticket Counter Inside (x=9..26, y=63..75)
    c.rect(9, 63, 26, 74, steel[1])
    for wx0, wx1 in [(10, 14), (16, 19), (21, 25)]:
        for wy in range(64, 74):
            for wx in range(wx0, wx1 + 1):
                if wy >= 71:
                    # Warm interior ticket counter & golden lamp glow
                    c.set(wx, wy, cedar[5] if wy == 72 else (yel[5] if (wx + wy) % 3 == 0 else org[4]))
                elif (wx + wy) % 7 in (0, 1):
                    c.set(wx, wy, cw[5] if wy < 68 else glass[5])
                else:
                    c.set(wx, wy, glass[3] if wy < 68 else glass[2])
    # Ticket counter service opening + wooden sill ledge (y=74..75)
    c.hline(8, 27, 75, cedar[6])
    c.hline(8, 27, 76, wood[2])

    # Cedar planter box with mountain boxwood under window (x=9..20, y=76..80)
    c.rect(10, 78, 19, 80, wood[3])
    c.hline(10, 19, 78, cedar[5])
    for bx in range(10, 20):
        c.set(bx, 76, fol[5] if bx % 3 == 0 else fol[4])
        c.set(bx, 77, fol[3] if bx % 2 == 0 else fol[2])

    # Route Map / Timetable Board beside entrance (x=22..27, y=76..80 -> actually x=27..28 or let's put a crisp stand-up board at x=22..27, y=75..80)
    c.rect(22, 74, 27, 79, wood[2])
    c.rect(23, 75, 26, 78, white[6])
    c.set(23, 75, org[4]); c.set(24, 75, org[4]); c.set(25, 76, red[4]); c.set(24, 77, blue[3]); c.set(26, 77, fol[4])

    # F) Double Sliding Glass & Timber Entrance Doors (x=29..49, y=62..79)
    c.rect(29, 62, 49, 79, wood[1])
    c.hline(30, 48, 62, cedar[5])
    # Transom glass above doors (y=63..65)
    for x in range(30, 49):
        c.set(x, 63, glass[2])
        c.set(x, 64, glass[4] if x % 4 != 0 else cw[4])
        c.set(x, 65, wood[2])
    # Left & right sliding doors (x=31..38 and x=40..47, y=66..79)
    c.vline(39, 66, 79, kuro[0])  # center door seam
    for dx0, dx1 in [(31, 38), (40, 47)]:
        c.rect(dx0, 66, dx1, 79, cedar[4])
        # Interior glass panel (dx0+1..dx1-1, y=67..76)
        for dy in range(67, 77):
            for dx in range(dx0 + 1, dx1):
                if dy == 73:
                    c.set(dx, dy, steel[5])  # horizontal stainless push-bar
                elif dy >= 74:
                    c.set(dx, dy, org[3] if dx % 2 == 0 else yel[3])  # warm foyer floor glow
                elif (dx + dy) % 6 == 0:
                    c.set(dx, dy, cw[5])
                else:
                    c.set(dx, dy, glass[2] if dy < 70 else glass[3])
        # Wooden kick-plate at bottom of door (y=77..79)
        c.hline(dx0, dx1, 77, cedar[5])
        c.hline(dx0, dx1, 78, wood[3])
        c.hline(dx0, dx1, 79, dw[1])

    # --- 4) Right Wing: Elevated Cable-Drive Penthouse, Bullwheel & Docking Bay (x=53..92, y=18..80) ---
    # Cast shadow of taller right penthouse onto left station roof (x=50..53, y=29..44)
    for y in range(29, 44):
        c.set(51, y, pave[2])
        c.set(52, y, pave[1])

    # A) Sloped Standing-Seam Kawara-Steel Penthouse Roof (x=53..91, y=18..43)
    c.rect(53, 18, 91, 43, kawara[3])
    c.hline(54, 90, 18, kawara[1])
    c.hline(54, 90, 19, kawara[6])  # bright ridge cap
    c.vline(53, 19, 43, kawara[1])
    c.vline(54, 19, 42, kawara[5])
    c.vline(91, 19, 43, kawara[0])
    for y in range(20, 42):
        for x in range(55, 91):
            is_rib = (x % 4 == 0)
            if is_rib:
                c.set(x, y, kawara[1] if x > 74 else kawara[2])
            else:
                lit_r = 5 if (x < 68 and y < 30) else (4 if x < 80 else 3)
                c.set(x, y, kawara[lit_r])
    # Heavy steel penthouse eave fascia (y=42..44)
    c.hline(53, 91, 42, kawara[6])
    c.hline(53, 91, 43, steel[3])
    c.hline(53, 91, 44, kuro[1])

    # B) Recessed Rooftop Bullwheel Machinery Well & Giant 3/4 Steel Bullwheel (x=60..89, y=21..39)
    c.rect(60, 21, 89, 39, kuro[1])
    c.hline(60, 89, 21, steel[2])
    c.vline(60, 21, 39, steel[2])
    c.rect(61, 22, 88, 38, kuro[0])

    # Steel lattice truss girders spanning machinery well
    for tx in (63, 74, 85):
        c.vline(tx, 22, 38, steel[2])
    c.hline(61, 88, 29, steel[2])

    # Giant Horizontal 3/4 Steel Bullwheel (Drive Sheave: center=(74, 30), rx=10.5, ry=6.0)
    for y in range(23, 38):
        for x in range(62, 87):
            dx = (x - 74.0) / 10.5
            dy = (y - 30.0) / 6.0
            r2 = dx * dx + dy * dy
            if 0.68 <= r2 <= 1.05:
                # Heavy grooved steel pulley rim
                if dy > 0.55:
                    c.set(x, y, steel[1])  # underside shadow rim
                elif dx + dy < -0.35:
                    c.set(x, y, steel[6])  # sunlit top-left steel flange
                elif dx + dy < 0.25:
                    c.set(x, y, steel[5])
                else:
                    c.set(x, y, steel[3])
            elif r2 < 0.68:
                # Radial steel spokes + central drive hub
                if r2 <= 0.12:
                    c.set(x, y, yel[5] if (dx + dy < 0) else red[4])
                elif r2 <= 0.22:
                    c.set(x, y, red[3] if dy < 0 else red[1])
                elif abs(dx) < 0.13 or abs(dy) < 0.16 or abs( abs(dx) - abs(dy) ) < 0.13:
                    c.set(x, y, steel[4] if dy <= 0 else steel[3])

    # Outbound roller guide sheaves at right exit of penthouse (x=85..90, y=24..35)
    for gy in (25, 34):
        c.rect(86, gy, 90, gy + 2, steel[4])
        c.hline(86, 90, gy, steel[6])
        c.set(88, gy + 1, kuro[1])

    # C) Open Gondola Docking Bay, Hazard Header & Boarding Platform (x=54..92, y=45..80)
    # Flanking heavy concrete piers (x=54..57 and x=88..92, y=45..80)
    for px0, px1, is_left in [(54, 57, True), (88, 92, False)]:
        for y in range(45, 80):
            for x in range(px0, px1 + 1):
                if x == px1 and not is_left:
                    c.set(x, y, conc[0])
                elif y >= 73 and ((x + y) % 3 == 0):
                    # Yellow/dark safety bumper stripes at pier base
                    c.set(x, y, yel[4] if is_left else yel[3])
                elif y >= 73:
                    c.set(x, y, kuro[1])
                else:
                    c.set(x, y, conc[5] if (is_left and x <= 55) else (conc[4] if is_left else conc[3]))

    # Overhead Yellow-and-Dark-Steel Safety Clearance Header + Boarding LED Sign (x=58..87, y=45..49)
    for y in range(45, 48):
        for x in range(58, 88):
            stripe = ((x + y) // 2) % 2 == 0
            c.set(x, y, yel[5] if (stripe and x < 74) else (yel[4] if stripe else kuro[1]))
    c.hline(58, 87, 48, kuro[0])
    # Glowing LED departure indicator sign centered on bay header (x=66..79, y=45..48)
    c.rect(66, 45, 79, 48, kuro[0])
    for lx in (68, 70, 72):
        c.set(lx, 46, grn[5]); c.set(lx, 47, fol[5])
    for lx in (75, 77):
        c.set(lx, 46, org[4]); c.set(lx, 47, yel[4])

    # Deep Shadowed Gondola Docking Cavity (x=58..87, y=49..73)
    c.rect(58, 49, 87, 73, kuro[0])
    # Interior structural steel guide rails, rear window glow & rubber dock buffers
    c.hline(59, 86, 52, steel[2])
    c.hline(59, 86, 53, kuro[1])
    for vx in (62, 73, 83):
        c.vline(vx, 50, 72, asph[2])
    # Dimly lit rear operator booth window inside bay (x=64..71, y=58..64)
    c.rect(64, 58, 71, 64, glass[1])
    c.hline(65, 70, 59, glass[3])
    c.set(66, 62, yel[3]); c.set(67, 62, org[3])
    # Curved steel gondola guide rails on left & right of bay (y=66..73)
    c.vline(60, 65, 73, steel[4]); c.vline(85, 65, 73, steel[3])

    # Elevated Concrete Boarding Platform Inside Bay (x=58..87, y=74..79)
    c.rect(58, 74, 87, 76, conc[4])
    c.hline(58, 74, 74, conc[5])
    c.hline(58, 87, 77, yel[5])   # Crisp bright yellow tactile safety line!
    c.hline(76, 87, 77, yel[4])
    c.hline(58, 87, 78, conc[3])
    c.hline(58, 87, 79, conc[1])

    # Stainless-steel passenger boarding gates (left x=59..68, right x=77..86, open center x=69..76)
    for gx0, gx1 in [(59, 68), (77, 86)]:
        c.hline(gx0, gx1, 71, steel[6])
        c.hline(gx0, gx1, 73, steel[4])
        for gx in (gx0, gx0 + 4, gx1):
            c.vline(gx, 71, 76, steel[5] if gx < 75 else steel[4])

    # --- 5) Twin Taut Diagonal Steel Ropeway Cables + Suspended Sightseeing Gondola ---
    def draw_cable(x0: int, y0: int, x1: int, y1: int, primary: bool = True) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            t = i / steps
            cx_f = x0 + (x1 - x0) * t
            cy_f = y0 + (y1 - y0) * t
            ix, iy = int(round(cx_f)), int(round(cy_f))
            # Crisp 2px metallic cable (sunlit upper strand + dark steel underside)
            c.set(ix, iy, steel[6] if primary else steel[4])
            c.set(ix, iy + 1, kuro[2] if primary else kuro[1])

    # Lower return haul cable first (passes behind gondola hanger arm!)
    draw_cable(75, 35, 111, 17, primary=False)
    # Upper main track cable (from bullwheel `(70, 26)` climbing up-right to `(111, 5)`)
    draw_cable(70, 26, 111, 5, primary=True)

    # A) 4-Wheel Steel Roller Bogie Carriage Riding on Upper Cable (x=86..97, y=11..17)
    # Cable height around x=86..97 is y=18..12! Let's align bogie precisely onto Upper Cable:
    # At x=88, y_cable = 26 - 21*(18/41) = 16.8 (~17)
    # At x=92, y_cable = 26 - 21*(22/41) = 14.7 (~15)
    # At x=96, y_cable = 26 - 21*(26/41) = 12.7 (~13)
    bogie_pts = [
        (87, 16, steel[6]), (88, 16, steel[6]), (89, 15, steel[6]), (90, 15, steel[5]),
        (91, 14, yel[5]),   (92, 14, yel[4]),   (93, 13, steel[6]), (94, 13, steel[5]),
        (95, 12, steel[6]), (96, 12, steel[4]),
        # Roller sheaves gripping the cable
        (88, 17, kuro[1]),  (89, 16, steel[3]), (91, 15, steel[4]), (92, 15, kuro[2]),
        (94, 14, steel[3]), (95, 13, kuro[1]),
    ]
    for bx, by, bcol in bogie_pts:
        c.set(bx, by, bcol)

    # Curved steel swan-neck hanger arm descending from bogie (92, 15) to cabin roof (91, 27)
    for hy, hx in [
        (16, 92), (17, 93), (18, 94), (19, 94), (20, 94),
        (21, 93), (22, 92), (23, 91), (24, 91), (25, 91), (26, 91),
    ]:
        c.set(hx - 1, hy, steel[5])
        c.set(hx, hy, steel[3])
        c.set(hx + 1, hy, kuro[1])
    # Roof damper collar & cabin number plate "01" (x=88..94, y=25..27)
    c.rect(88, 25, 94, 27, kuro[2])
    c.hline(89, 93, 25, steel[5])
    c.set(90, 26, yel[5]); c.set(92, 26, yel[5])

    # B) Hero Red-and-Cream Sightseeing Gondola Cabin (x=76..106, y=27..53 — 31x27px 3/4 cabin!)
    # 3/4 geometry:
    #   Left angled front nose: x=76..84
    #   Main panoramic side fuselage: x=85..106
    # 1. Rounded Cream-White 3/4 Cabin Roof (y=27..32, x=78..104)
    c.hline(80, 102, 27, cream[2])
    c.hline(78, 103, 28, white[6])
    c.hline(92, 103, 28, cream[6])
    c.set(78, 28, cream[2]); c.set(104, 28, cream[1])
    for y in (29, 30, 31):
        c.set(77, y, cream[2])
        for x in range(78, 105):
            if y == 29 and x < 92:
                c.set(x, y, white[6])
            elif x < 85:
                c.set(x, y, cream[6])
            elif x < 98:
                c.set(x, y, cream[5])
            else:
                c.set(x, y, cream[4])
        c.set(105, y, cream[1])
    # Rooftop ventilation hatch on cabin roof (x=96..100, y=28..29)
    c.hline(96, 100, 28, steel[5])
    c.hline(96, 100, 29, steel[3])
    c.hline(77, 105, 32, kuro[2])  # crisp upper window drip-rail

    # 2. Panoramic Wrap-Around Sightseeing Glass Windows (y=33..41, x=76..106)
    for y in range(33, 42):
        c.set(76, y, kuro[2])   # front-left corner pillar
        c.set(84, y, kuro[1])   # 3/4 nose-to-side corner mullion!
        c.set(91, y, kuro[1])   # side window mullion 1
        c.set(98, y, kuro[1])   # side window mullion 2
        c.set(105, y, kuro[1])  # rear corner pillar
        c.set(106, y, kuro[0])

    window_bays = [
        (77, 83, True),   # 3/4 front nose windshield
        (85, 90, False),  # side panoramic bay 1
        (92, 97, False),  # side panoramic bay 2
        (99, 104, False), # side panoramic bay 3
    ]
    for wx0, wx1, is_nose in window_bays:
        for wy in range(33, 42):
            for wx in range(wx0, wx1 + 1):
                if wy == 33:
                    c.set(wx, wy, glass[1])  # roof overhang tint
                elif wy == 39:
                    c.set(wx, wy, steel[5] if is_nose else steel[4])  # interior passenger grab-rail!
                elif (wx + wy) % 7 in (0, 1):
                    c.set(wx, wy, cw[5] if wy < 38 else glass[5])    # crisp diagonal sky reflection
                elif wy >= 40:
                    c.set(wx, wy, navy[1] if (wx % 2 == 0) else glass[2])
                else:
                    c.set(wx, wy, glass[4] if is_nose else glass[3])

    # 3. Classic Cream Waistband + Vermilion-Red Gondola Hull (y=42..53, x=76..106)
    # Cream upper waistband (y=42..43)
    for y in (42, 43):
        c.set(76, y, cream[2])
        for x in range(77, 106):
            if x == 84:
                c.set(x, y, cream[4])  # 3/4 corner crease
            elif x < 84:
                c.set(x, y, white[6] if y == 42 else cream[6])
            elif x < 100:
                c.set(x, y, cream[6] if y == 42 else cream[5])
            else:
                c.set(x, y, cream[4] if y == 42 else cream[3])
        c.set(106, y, cream[0])

    # Bright Vermilion-Red Lower Body + Crisp Gold/White Stripe + Headlight (y=44..50)
    for y in range(44, 51):
        c.set(76, y, red[1])
        for x in range(77, 106):
            if y == 46:
                # Classic sightseeing express cream-gold pin-stripe!
                c.set(x, y, yel[5] if x < 84 else (cream[6] if x < 100 else cream[4]))
            elif x < 84:
                # Sunlit 3/4 nose face
                c.set(x, y, red[5] if y <= 45 else (red[4] if y <= 48 else red[3]))
            elif x == 84:
                c.set(x, y, red[4] if y < 48 else red[2])
            elif x < 100:
                c.set(x, y, red[4] if y == 44 else (red[3] if y <= 48 else red[2]))
            else:
                c.set(x, y, red[2] if y <= 48 else red[1])
        c.set(106, y, maple[0])

    # Warm glowing front nose headlight & emblem on gondola nose (x=78..82, y=47..48)
    c.set(78, 47, yel[5]); c.set(79, 47, white[6])
    c.set(82, 47, yel[5]); c.set(83, 47, org[4])
    # Sliding cabin door seam on side hull (x=91 and x=98, y=42..50)
    c.vline(91, 42, 50, red[1])
    c.vline(98, 42, 50, red[1])

    # Dark steel/rubber bottom bumper & tapered gondola undercarriage (y=51..53)
    c.hline(77, 105, 51, kuro[2])
    c.hline(77, 84, 51, kuro[3])
    c.hline(78, 104, 52, kuro[1])
    c.hline(80, 102, 53, kuro[0])

    return c.save("jp-ogv2-rg-ropeway.png")


# =============================================================================
# 5. jp-ogv2-rg-stone-ruin.png (64x48, 4x3) - Mossy Stone Ruin & Fallen Pillar
# =============================================================================
def gen_stone_ruin() -> Path:
    c = Canvas(64, 48)
    stone, flag = R["stone"], R["flagstone"]
    moss, fol = R["moss"], R["foliage"]
    soil, white, yel = R["soil"], R["white"], R["yellow"]

    # --- 1) Grounded Contact Shadow Around Wall Breach & Fallen Pillar (y=37..46) ---
    for y in range(39, 46):
        for x in range(4, 62):
            if y == 45 and (x < 7 or (35 < x < 42) or x > 59):
                continue
            if y >= 44 and 33 <= x <= 40:
                continue
            c.shadow(x, y, inner=(y <= 43 and x <= 59))
    for y in range(33, 42):
        c.shadow(60, y, inner=(y >= 36))
        c.shadow(61, y, inner=False)

    # Helper to draw an individual hand-dressed 3/4 vertical granite ashlar block
    def ashlar_block(x0: int, y0: int, x1: int, y1: int, lit_bias: int = 0, cracked: bool = False) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x == x1 or y == y1:
                    # Recessed mortar joint / bottom-right block shadow
                    c.set(x, y, stone[0] if (x == x1 and y == y1) else stone[1])
                elif y == y0 or x == x0:
                    # Sunlit top-left chiseled bevel
                    idx = min(6, max(3, 5 + lit_bias - (1 if x > x0 + 5 else 0)))
                    c.set(x, y, stone[idx] if (x + y) % 3 != 0 else flag[min(5, idx - 1)])
                else:
                    # Weathered speckled granite face
                    speck = (x * 3 + y * 5) % 7
                    base_i = min(5, max(2, 3 + lit_bias))
                    if speck == 0:
                        col = flag[min(5, base_i + 1)]
                    elif speck in (1, 2):
                        col = flag[max(1, base_i - 1)]
                    else:
                        col = stone[base_i]
                    c.set(x, y, col)
        if cracked and (x1 - x0) >= 6 and (y1 - y0) >= 5:
            cx_m = (x0 + x1) // 2
            c.set(cx_m, y0 + 1, stone[1])
            c.set(cx_m + 1, y0 + 2, stone[1])
            c.set(cx_m + 1, y0 + 3, stone[2])

    # --- 2) Stepped Ruined Ashlar Wall Backing & 3/4 Top Ledges (x=4..45, y=4..41) ---
    # Fill core mortar backing for the 3 stepped ruin heights:
    #   Left tower section: x=4..20, y=5..41
    #   Center fractured step: x=20..33, y=11..41
    #   Right podium terrace: x=33..45, y=18..41
    c.rect(4, 5, 20, 41, stone[0])
    c.rect(20, 11, 33, 41, stone[0])
    c.rect(33, 18, 45, 41, stone[0])

    # Helper to sculpt a 3/4 top stone capstone slab (7-8px deep top plane!)
    def top_slab(x0: int, y0: int, x1: int, y1: int, bright: bool = True) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0 or x == x0:
                    c.set(x, y, stone[2] if y == y0 else stone[5])
                elif x == x1:
                    c.set(x, y, stone[1])
                elif y == y1:
                    # Crisp bright 3/4 front-top brow of capstone
                    c.set(x, y, stone[6] if (bright and x < x1 - 2) else stone[5])
                else:
                    if (x + y * 2) % 6 == 0:
                        c.set(x, y, flag[4] if bright else flag[3])
                    else:
                        c.set(x, y, stone[5] if (bright and x + y < x0 + y0 + 9) else stone[4])

    # A) Upper-Left Wall 3/4 Capstones (x=4..20, y=4..12)
    top_slab(4, 4, 11, 12, bright=True)
    top_slab(12, 4, 20, 12, bright=True)
    # Chipped notch at upper-right of capstone (x=19..20, y=4..5)
    c.set(20, 4, CLEAR); c.set(19, 4, stone[2]); c.set(20, 5, stone[1])

    # B) Mid-Step Broken Wall 3/4 Ledge (x=20..33, y=10..18) + Rubble Core
    # Cast shadow from left taller wall onto x=21..22, y=11..18
    top_slab(20, 10, 27, 18, bright=False)
    top_slab(28, 11, 33, 18, bright=False)
    for y in range(11, 18):
        c.set(21, y, stone[2])
        c.set(22, y, flag[2])

    # C) Right Podium 3/4 Terrace Ledge (x=33..45, y=17..25)
    top_slab(33, 17, 45, 25, bright=False)
    for y in range(18, 25):
        c.set(34, y, stone[2])

    # --- 3) Front Vertical Interlocking Ashlar Courses (y=13..41) ---
    # Course 1 (upper-left only, y=13..19, x=4..20)
    c.vline(4, 5, 41, stone[1])
    ashlar_block(5, 13, 13, 19, lit_bias=1, cracked=True)
    ashlar_block(14, 13, 20, 19, lit_bias=0, cracked=False)

    # Course 2 (left + mid, y=20..26, x=4..33)
    ashlar_block(5, 20, 10, 26, lit_bias=1, cracked=False)
    ashlar_block(11, 20, 20, 26, lit_bias=0, cracked=True)
    ashlar_block(21, 19, 28, 26, lit_bias=0, cracked=False)
    ashlar_block(29, 19, 33, 26, lit_bias=-1, cracked=False)

    # Course 3 (full width, y=27..33, x=4..44)
    ashlar_block(5, 27, 14, 33, lit_bias=0, cracked=False)
    ashlar_block(15, 27, 24, 33, lit_bias=0, cracked=True)
    ashlar_block(25, 27, 34, 33, lit_bias=-1, cracked=False)
    ashlar_block(35, 26, 44, 33, lit_bias=-1, cracked=True)

    # Course 4: Battered Wider Foundation Plinth (y=34..41, x=3..45)
    c.hline(3, 44, 34, stone[5])
    c.hline(25, 44, 34, stone[4])
    c.vline(3, 34, 41, stone[1])
    ashlar_block(4, 35, 12, 41, lit_bias=0, cracked=False)
    ashlar_block(13, 35, 22, 41, lit_bias=0, cracked=False)
    ashlar_block(23, 35, 32, 41, lit_bias=-1, cracked=True)
    ashlar_block(33, 35, 43, 41, lit_bias=-1, cracked=False)
    c.hline(3, 43, 41, stone[0])

    # --- 4) Standing Broken Shrine Pillar Stump on Right Podium (x=35..44, y=9..23) ---
    # Pillar shadow on podium top
    c.rect(42, 19, 45, 23, stone[1])
    # Molded octagonal lotus plinth collar (x=35..43, y=20..23)
    c.hline(36, 42, 20, stone[5])
    c.set(35, 21, stone[3]); c.hline(36, 42, 21, stone[4]); c.set(43, 21, stone[1])
    c.set(35, 22, stone[2]); c.hline(36, 42, 22, stone[2]); c.set(43, 22, stone[0])
    c.hline(36, 42, 23, stone[0])

    # Cylindrical/fluted broken column shaft (x=36..42, y=10..20)
    jagged_top = {36: 12, 37: 10, 38: 9, 39: 10, 40: 11, 41: 10, 42: 12}
    for x, yt in jagged_top.items():
        for y in range(yt, 21):
            if y == yt:
                c.set(x, y, stone[2] if x > 39 else stone[3])
            elif y == yt + 1:
                # Pale freshly fractured granite cross-plane
                c.set(x, y, stone[6] if x <= 39 else stone[5])
            elif x == 36:
                c.set(x, y, stone[3])
            elif x in (37, 38):
                c.set(x, y, stone[6] if x == 37 else stone[5])
            elif x in (39, 40):
                c.set(x, y, stone[4] if x == 39 else flag[3])
            elif x == 41:
                c.set(x, y, stone[2])
            else:
                c.set(x, y, stone[1])

    # --- 5) Toppled Carved Stone Pillar Drum & Tumbled Rubble in Front-Right (x=28..59, y=29..44) ---
    # Tumbled loose rubble block in front of breach (x=28..35, y=36..43)
    c.hline(29, 34, 36, stone[2])
    c.hline(28, 34, 37, stone[6])
    c.set(34, 37, stone[4]); c.set(35, 37, stone[1])
    for ry in range(38, 43):
        for rx in range(28, 36):
            if ry == 42 or rx == 35:
                c.set(rx, ry, stone[0])
            elif rx == 28:
                c.set(rx, ry, stone[2])
            else:
                c.set(rx, ry, stone[4] if rx < 32 and ry < 40 else stone[2])

    # Small tumbled stone at far left foot (x=4..9, y=38..43)
    c.hline(5, 8, 38, stone[5])
    c.rect(4, 39, 8, 42, stone[3])
    c.hline(4, 8, 42, stone[0]); c.vline(9, 39, 42, stone[0])

    # Fallen Cylindrical Stone Pillar Drum (x=39..59, y=29..43)
    # Jagged fractured left end (x=39..41, y=31..40) + horizontal shaft (x=41..54) + 3/4 oval cross-section (x=53..59)
    for y in range(29, 43):
        if y in (29, 42):
            x_start = 42
        elif y in (30, 41):
            x_start = 40
        else:
            x_start = 39
        for x in range(x_start, 55):
            # Carved raised collar ring at x=47..48
            is_ring = x in (47, 48)
            if y == 29:
                c.set(x, y, stone[2])
            elif y == 30:
                c.set(x, y, stone[6] if is_ring else stone[5])
            elif y in (31, 32):
                c.set(x, y, white[5] if (is_ring and y == 31) else (stone[6] if y == 31 else stone[5]))
            elif y in (33, 34):
                c.set(x, y, stone[5] if is_ring else stone[4])
            elif y in (35, 36):
                c.set(x, y, flag[3] if (x + y) % 2 == 0 else stone[3])
            elif y in (37, 38):
                c.set(x, y, stone[2])
            elif y in (39, 40):
                c.set(x, y, stone[1])
            else:
                c.set(x, y, stone[0])
        # Rough fractured left face shading
        if 31 <= y <= 40:
            c.set(x_start, y, stone[2] if y > 35 else stone[3])
            c.set(x_start + 1, y, stone[4] if y < 36 else stone[2])

    # 3/4 Oval Cut End-Face of Fallen Pillar on Right (center=(56, 36), rx=3.2, ry=5.8)
    for y in range(30, 43):
        for x in range(53, 60):
            dx = (x - 56.0) / 3.2
            dy = (y - 36.0) / 5.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.72:
                    # Chiseled circular rim
                    c.set(x, y, stone[5] if (dx + dy < -0.2) else (stone[2] if dx < 0.3 else stone[0]))
                elif 55 <= x <= 57 and 35 <= y <= 37:
                    # Square carved mortise dowel socket (hozo-ana) in center of pillar end!
                    c.set(x, y, stone[0] if (x == 55 or y == 35) else stone[1])
                else:
                    c.set(x, y, stone[4] if dy < 0 else stone[3])

    # --- 6) Lush Creeping Ivy Vines, Velvet Moss Cushions & Tiny Wildflowers ---
    # Thick moss cushions on the 3 horizontal top ledges
    moss_blobs = [
        # Upper-left capstone moss cushion (x=10..18, y=5..12)
        (11, 5, moss[4]), (12, 5, moss[5]), (13, 5, moss[4]), (14, 5, moss[3]),
        (10, 6, moss[4]), (11, 6, fol[5]),  (12, 6, moss[5]), (13, 6, fol[4]), (14, 6, moss[4]), (15, 6, moss[2]),
        (11, 7, moss[3]), (12, 7, moss[4]), (13, 7, moss[3]), (14, 7, fol[3]), (15, 7, moss[3]), (16, 7, moss[2]),
        (13, 8, moss[2]), (14, 8, moss[4]), (15, 8, moss[3]), (16, 8, fol[2]),
        (15, 11, moss[4]), (16, 11, moss[5]), (17, 11, moss[3]),
        (15, 12, fol[4]), (16, 12, moss[4]), (17, 12, fol[3]), (18, 12, moss[2]),

        # Mid-step ledge moss + trailing ivy vine down wall crack (x=17..29, y=12..30)
        (23, 12, moss[4]), (24, 12, moss[5]), (25, 12, moss[3]),
        (22, 13, moss[4]), (23, 13, fol[5]),  (24, 13, moss[4]), (25, 13, fol[3]), (26, 13, moss[2]),
        (23, 14, moss[3]), (24, 14, moss[3]), (25, 14, moss[2]),
        # Hanging ivy vine cascade down vertical stone mortar joint (x=18..22, y=13..29)
        (17, 13, fol[4]), (18, 13, fol[5]), (19, 13, fol[2]),
        (18, 14, fol[3]), (19, 14, fol[4]), (20, 14, fol[1]),
        (18, 15, fol[5]), (19, 15, white[6]), (20, 15, fol[3]),  # tiny white wildflower!
        (17, 16, fol[3]), (18, 16, fol[4]), (19, 16, fol[2]), (20, 16, fol[0]),
        (18, 17, fol[4]), (19, 17, fol[3]), (20, 17, fol[1]),
        (19, 18, fol[5]), (20, 18, fol[3]), (21, 18, fol[1]),
        (19, 19, fol[3]), (20, 19, fol[4]), (21, 19, fol[0]),
        (18, 20, fol[4]), (19, 20, fol[2]), (20, 20, fol[1]),
        (19, 21, fol[4]), (20, 21, fol[3]),
        (20, 22, fol[3]), (21, 22, fol[1]),
        (20, 23, fol[4]), (20, 24, fol[2]), (21, 24, fol[0]),

        # Moss & ivy draped over the fallen stone pillar (x=42..47, y=29..36)
        (43, 29, moss[4]), (44, 29, moss[5]), (45, 29, moss[3]),
        (42, 30, fol[4]),  (43, 30, fol[5]),  (44, 30, moss[4]), (45, 30, yel[5]), (46, 30, fol[3]),
        (43, 31, fol[3]),  (44, 31, fol[4]),  (45, 31, fol[2]),  (46, 31, fol[1]),
        (44, 32, fol[4]),  (45, 32, fol[3]),  (46, 32, fol[0]),
        (44, 33, fol[2]),  (45, 33, fol[1]),

        # Damp base moss & fern tufts along foundation & rubble (y=38..42)
        (10, 39, moss[4]), (11, 39, fol[4]), (12, 39, moss[3]),
        (10, 40, fol[3]),  (11, 40, moss[3]), (12, 40, fol[2]), (13, 40, moss[1]),
        (25, 39, moss[4]), (26, 39, fol[4]), (25, 40, moss[3]), (26, 40, fol[2]), (27, 40, moss[2]),
        (36, 39, fol[4]),  (37, 39, moss[4]), (38, 39, fol[3]),
        (36, 40, fol[2]),  (37, 40, fol[3]),  (38, 40, moss[2]),
    ]
    for mx, my, mcol in moss_blobs:
        c.set(mx, my, mcol)

    return c.save("jp-ogv2-rg-stone-ruin.png")


# =============================================================================
# 6. jp-ogv2-rg-sunflower.png (48x32, 3x2) - Summer Countryside Sunflower Patch
# =============================================================================
def gen_sunflower() -> Path:
    c = Canvas(48, 32)
    yel, org = R["yellow"], R["orange"]
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    soil, earth = R["soil"], R["earth"]

    # --- 1) Grounded Garden Loam Mound & Contact Shadow (y=24..31, x=3..45) ---
    for y in range(27, 32):
        for x in range(4, 46):
            dx = (x - 25.0) / 20.5
            dy = (y - 28.8) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                c.shadow(x, y, inner=(d2 < 0.76))

    # Rich countryside soil mound (x=5..42, y=25..29)
    for y in range(25, 30):
        for x in range(5, 43):
            dx = (x - 23.5) / 18.5
            dy = (y - 27.0) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80 or y == 29:
                    c.set(x, y, soil[0] if y >= 28 else soil[1])
                elif (x * 3 + y) % 5 == 0:
                    c.set(x, y, earth[2] if x < 26 else soil[3])
                else:
                    c.set(x, y, soil[3] if (x < 24 and y <= 27) else soil[2])

    # --- 2) Deep Foliage Core, Fibrous Stems & Broad Cordate Leaves (y=12..28) ---
    # Deep dark-green interior under-leaf shadow pocket (x=6..41, y=15..26)
    for y in range(15, 27):
        x0 = 8 if y < 19 else 6
        x1 = 39 if y < 19 else 41
        for x in range(x0, x1 + 1):
            c.set(x, y, fol[0] if (x + y) % 2 == 0 else grn[0])

    # Helper to draw a broad heart-shaped (cordate) sunflower leaf with central vein
    def broad_leaf(cx: int, cy: int, rx: int, ry: int, tilt: int, bright: bool = True) -> None:
        # 1px dark underside shadow pocket first
        for y in range(cy - ry, cy + ry + 2):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx - (y - cy) * tilt * 0.25) / max(1.0, rx)
                dy = (y - (cy + 1)) / max(1.0, ry)
                if dx * dx + dy * dy <= 1.0:
                    c.set(x, y, fol[0])

        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx = (x - cx - (y - cy) * tilt * 0.25) / max(1.0, rx)
                dy = (y - cy) / max(1.0, ry)
                d2 = dx * dx + dy * dy
                # Pointed leaf tip at outer end
                if d2 <= 0.96:
                    if d2 >= 0.74:
                        c.set(x, y, fol[2] if (dx + dy < -0.2 and bright) else fol[1])
                    elif abs(dx * 0.5 - dy * 0.3 * tilt) < 0.14 and dy <= 0.4:
                        # Central sunlit leaf midrib vein
                        c.set(x, y, moss[5] if bright else fol[5])
                    elif dx + dy < -0.25:
                        c.set(x, y, fol[6] if bright else fol[5])
                    elif dx + dy < 0.25:
                        c.set(x, y, fol[4] if bright else grn[3])
                    else:
                        c.set(x, y, grn[2] if bright else fol[2])

    # Back-row broad leaves
    broad_leaf(6,  21, 4, 3, -1, bright=True)
    broad_leaf(16, 19, 4, 3, -1, bright=True)
    broad_leaf(31, 19, 4, 3,  1, bright=True)
    broad_leaf(41, 21, 4, 3,  1, bright=False)

    # Sturdy fibrous green sunflower stalks rising to the 3 hero blooms + 1 side bud
    stalks = [
        (11, 14, 26),  # Left hero stalk
        (18, 17, 25),  # Golden bud stalk
        (24, 10, 26),  # Center tall hero stalk
        (36, 13, 26),  # Right hero stalk
    ]
    for sx, sy0, sy1 in stalks:
        for y in range(sy0, sy1 + 1):
            c.set(sx - 1, y, fol[1])
            c.set(sx, y, moss[4] if y % 3 == 0 else fol[5])
            c.set(sx + 1, y, fol[3] if y < sy1 - 2 else fol[2])
            c.set(sx + 2, y, fol[0])

    # Front-row broad overlapping cordate leaves along the lower skirt (y=20..28)
    broad_leaf(10, 24, 5, 3, -1, bright=True)
    broad_leaf(23, 24, 5, 3,  0, bright=True)
    broad_leaf(35, 24, 5, 3,  1, bright=False)
    broad_leaf(29, 22, 4, 3, -1, bright=True)

    # --- 3) Tucked Half-Open Golden Sunflower Bud (x=16..21, y=15..19) ---
    # Green pointed calyx cup cradling tight golden-orange petals
    c.set(18, 15, yel[5]); c.set(19, 15, org[4])
    c.set(17, 16, yel[5]); c.set(18, 16, yel[4]); c.set(19, 16, org[4]); c.set(20, 16, org[2])
    c.set(16, 17, fol[5]); c.set(17, 17, fol[4]); c.set(18, 17, org[3]); c.set(19, 17, fol[3]); c.set(20, 17, fol[1])
    c.set(17, 18, fol[4]); c.set(18, 18, fol[3]); c.set(19, 18, fol[2]); c.set(20, 18, fol[0])

    # --- 4) Three Hero Sunlit Golden-Yellow Sunflowers at Staggered Heights ---
    def draw_sunflower(cx: int, cy: int, r_outer: float, r_disc: float, warm_shift: int = 0) -> None:
        # Subtle foliage-shadow cushion directly behind lower-right petals so overlapping blooms pop
        r_bound = int(math.ceil(r_outer)) + 1
        for dy in range(-r_bound, r_bound + 2):
            for dx in range(-r_bound, r_bound + 2):
                if dx + dy > 2:
                    dist = math.hypot(dx - 0.6, (dy - 0.8) * 1.06)
                    if r_outer - 0.8 <= dist <= r_outer + 0.55:
                        px, py = cx + dx, cy + dy
                        if c.get(px, py) != CLEAR:
                            c.set(px, py, fol[0])

        # 12-petal radial scalloped geometry (back-layer amber petals + front-layer bright golden rays)
        for dy in range(-r_bound, r_bound + 1):
            for dx in range(-r_bound, r_bound + 1):
                px, py = cx + dx, cy + dy
                # Slight 3/4 foreshortening vertically
                ey = dy * 1.06
                dist = math.hypot(dx, ey)
                if dist > r_outer + 0.35:
                    continue

                if dist <= r_disc:
                    # Rich seeded dark-brown disc center + outer golden pollen ring
                    if dist >= r_disc - 0.95:
                        # Golden-orange floret pollen ring framing the dark disc
                        if dx + dy < -1:
                            c.set(px, py, yel[4])
                        elif dx + dy < 2:
                            c.set(px, py, org[4])
                        else:
                            c.set(px, py, org[2])
                    else:
                        # Cross-hatched spiral sunflower seed stipple (zero pure black!)
                        seed_pat = (dx + dy) % 2 == 0
                        if dx + dy <= -2:
                            c.set(px, py, wood[4] if seed_pat else cedar[3])
                        elif dx + dy <= 0:
                            c.set(px, py, wood[3] if seed_pat else dw[2])
                        elif dx + dy <= 2:
                            c.set(px, py, cha[2] if seed_pat else dw[1])
                        else:
                            c.set(px, py, dw[1] if seed_pat else dw[0])
                    continue

                # Ray-petal zone (r_disc < dist <= r_outer + 0.35):
                ang = math.atan2(ey, dx)
                # 12 primary pointed ray petals + 12 recessed secondary back-petal tips
                wave_main = math.cos(ang * 12.0)
                petal_reach = r_outer - 0.85 + 1.05 * max(0.0, wave_main)
                back_reach = r_outer - 0.55 + 0.55 * max(0.0, -wave_main)

                in_front_petal = dist <= petal_reach
                in_back_petal = (not in_front_petal) and (dist <= back_reach)

                if not (in_front_petal or in_back_petal):
                    continue

                # Material-tinted warm amber/ochre outer petal tips (never grey/black!)
                is_tip = dist >= (petal_reach - 0.75 if in_front_petal else back_reach - 0.65)
                sun_dot = (-dx * 0.72 - ey * 0.69) / max(1.0, r_outer)  # +1 top-left, -1 bottom-right

                if in_back_petal:
                    if is_tip:
                        col = org[1] if sun_dot < 0 else yel[1]
                    else:
                        col = org[3] if sun_dot > 0.1 else org[2]
                else:
                    if is_tip:
                        if sun_dot > 0.30:
                            col = yel[3] if warm_shift == 0 else org[4]
                        elif sun_dot > -0.15:
                            col = yel[2] if warm_shift == 0 else org[3]
                        else:
                            col = org[1] if sun_dot < -0.45 else yel[1]
                    else:
                        # Inner-to-mid golden ray petal body with top-left sunlight gradient
                        if sun_dot > 0.32:
                            col = yel[5]
                        elif sun_dot > -0.05:
                            col = yel[4] if warm_shift == 0 else org[4]
                        elif sun_dot > -0.42:
                            col = yel[3] if warm_shift == 0 else org[3]
                        else:
                            col = org[3] if warm_shift == 0 else org[2]
                c.set(px, py, col)

    # Render side hero blooms first, then crowning center hero bloom on top for crisp overlap!
    draw_sunflower(11, 13, r_outer=6.8, r_disc=3.1, warm_shift=0)  # Left sunlit bloom
    draw_sunflower(37, 12, r_outer=6.7, r_disc=3.0, warm_shift=1)  # Right golden-amber bloom
    draw_sunflower(24, 8,  r_outer=7.3, r_disc=3.3, warm_shift=0)  # Center-tallest king bloom!

    return c.save("jp-ogv2-rg-sunflower.png")


def main() -> None:
    spec_path = HERE / "batch_spec.json"
    spec_items = {row["new_id"]: (row["px_w"], row["px_h"]) for row in json.loads(spec_path.read_text("utf-8"))}

    outputs = [
        gen_bamboo_clump(),
        gen_kakashi(),
        gen_moss_buddha(),
        gen_ropeway(),
        gen_stone_ruin(),
        gen_sunflower(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            exp = spec_items[p.stem]
            assert im.size == exp, f"Size mismatch for {p.name}: got {im.size}, expected {exp}"
        print(f"Generated {p.relative_to(REPO_ROOT)} ({exp[0]}x{exp[1]})")


if __name__ == "__main__":
    main()
