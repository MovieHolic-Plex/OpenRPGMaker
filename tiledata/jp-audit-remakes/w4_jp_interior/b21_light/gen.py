#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 21 (b21_light).

Generates 6 Gold-standard 3/4 top-down Japanese interior objects:
  1. jp-ogv2-in-light-switch.png     (16x32, 1x2) - Waist-high wide wall light switch plate (6x9px)
  2. jp-ogv2-in-mc-autolock.png      (16x32, 1x2) - Brushed stainlessマンション auto-lock intercom pillar
  3. jp-ogv2-in-mc-mailboxes.png     (48x32, 3x2) - 3-bay 6x4 collective stainless apartment mailboxes
  4. jp-ogv2-in-mc-stairwell-down.png(32x48, 2x3) - Mansion exterior-corridor concrete stairwell descending north
  5. jp-ogv2-in-ml-step.png          (16x16, 1x1) - Multiplex cinema aisle step nosing & riser shadow strip
  6. jp-ogv2-in-ml-display-table.png (32x16, 2x1) - Boutique wooden display table (2 folded stacks left, open right)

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
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-light-switch.png (16x32, 1x2) - Japanese Wide Wall Switch Plate
# =============================================================================
def gen_light_switch() -> Path:
    """Compact 6x9px Japanese Cosmo-series wide twin rocker wall switch at waist height."""
    c = Canvas(16, 32)
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    steel, grn, org, ink = R["steel"], R["green"], R["orange"], R["ink"]

    # Crisp 6x9px switch plate (x=5..10, y=18..26) + 1px bottom wall contact shadow (y=27)
    for x in range(6, 10):
        c.set(x, 27, ink[2] if x < 9 else steel[2])

    # Material-tinted crisp outer bezel (x=5..10, y=18..26, zero #000000)
    c.hline(5, 10, 18, steel[2])
    c.set(5, 18, steel[3]); c.set(6, 18, cw[2]); c.set(7, 18, cw[2])
    for y in range(19, 26):
        c.set(5, y, steel[3] if y < 23 else steel[2])
        c.set(10, y, steel[1] if y > 21 else steel[2])
    c.hline(5, 10, 26, steel[1])
    c.set(5, 26, steel[2]); c.set(10, 26, kuro := R["kuro"][1])

    # Pearl-white inner faceplate border & twin wide rockers (x=6..9, y=19..25)
    # Upper wide rocker (y=19..21) with green Panasonic pilot LED pip at (9, 20)
    c.set(6, 19, white[6]); c.set(7, 19, white[6]); c.set(8, 19, cream[6]); c.set(9, 19, white[5])
    c.set(6, 20, white[5]); c.set(7, 20, white[5]); c.set(8, 20, cw[4]);    c.set(9, 20, grn[4])
    c.set(6, 21, cw[3]);    c.set(7, 21, cw[2]);    c.set(8, 21, cw[2]);    c.set(9, 21, grn[2])

    # Crisp micro-seam between upper and lower rockers (y=22)
    c.set(6, 22, steel[3]); c.set(7, 22, cw[1]);    c.set(8, 22, cw[1]);    c.set(9, 22, steel[3])

    # Lower wide rocker (y=23..25) with warm amber indicator pip at (9, 24)
    c.set(6, 23, white[6]); c.set(7, 23, cream[6]); c.set(8, 23, white[5]); c.set(9, 23, cw[4])
    c.set(6, 24, white[5]); c.set(7, 24, cw[4]);    c.set(8, 24, cw[3]);    c.set(9, 24, org[4])
    c.set(6, 25, cw[2]);    c.set(7, 25, cw[2]);    c.set(8, 25, cw[1]);    c.set(9, 25, steel[3])

    return c.save("jp-ogv2-in-light-switch.png")


# =============================================================================
# 2. jp-ogv2-in-mc-autolock.png (16x32, 1x2) - Stainless Auto-Lock Pedestal
# =============================================================================
def gen_mc_autolock() -> Path:
    """Stainless-steel mansion auto-lock bollard: camera dot, sky-blue screen, 3x4 keypad, keyhole."""
    c = Canvas(16, 32)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    kuro, glass, grn, teal, yel = R["kuro"], R["glass"], R["green"], R["teal"], R["yellow"]

    # --- Ground contact shadow (bottom-right) ---
    for x in range(3, 15):
        c.shadow(x, 31, inner=(x <= 12))
    for y in range(28, 31):
        c.shadow(14, y, inner=False)
    for y in range(10, 28):
        c.shadow(13, y, inner=False)

    # --- 3/4 Slanted Brushed Stainless-Steel Top Cap (x=3..12, y=2..7) ---
    c.hline(4, 11, 2, steel[2])
    c.set(3, 3, steel[2]); c.set(12, 3, steel[1])
    for y in range(3, 7):
        for x in range(3, 13):
            if x == 3:
                c.set(x, y, steel[3] if y > 3 else steel[2])
            elif x == 12:
                c.set(x, y, steel[1])
            else:
                # Diagonal brushed stainless specular sheen across top face
                d = x + y
                if d in (8, 9):
                    col = cw[5]
                elif d in (7, 10, 11):
                    col = steel[6]
                elif d in (12, 13):
                    col = steel[5]
                else:
                    col = steel[4]
                c.set(x, y, col)
    # Crisp bright front bevel lip of stainless top cap (y=7)
    c.set(3, 7, steel[3])
    for x in range(4, 12):
        c.set(x, 7, cw[5] if x < 9 else steel[6])
    c.set(12, 7, steel[2])

    # --- Main Vertical Brushed Stainless Column (x=3..12, y=8..27) ---
    for y in range(8, 28):
        for x in range(3, 13):
            if x == 3:
                c.set(x, y, steel[2] if y < 20 else steel[1])
            elif x == 4:
                # Sunlit left brushed stainless cheek
                c.set(x, y, cw[4] if (y % 4 == 0 and y < 22) else steel[5])
            elif x == 11:
                c.set(x, y, steel[3] if y < 18 else steel[2])
            elif x == 12:
                # 3/4 right shaded stainless side thickness
                c.set(x, y, steel[1] if y < 18 else kuro[1])
            elif y == 8:
                c.set(x, y, steel[2])
            else:
                # Brushed hairline steel front plate
                c.set(x, y, steel[4] if ((x + y) % 3 != 0) else steel[5])

    # --- Upper Camera & Speaker Module (x=5..10, y=9..10) ---
    c.rect(5, 9, 10, 10, kuro[2])
    c.set(5, 9, grn[4])       # tiny power status LED dot
    c.set(7, 9, kuro[0])      # pinhole camera lens housing
    c.set(8, 9, glass[5])     # tiny optical lens glint
    c.set(10, 9, steel[3])    # mic/speaker grille dot
    c.hline(5, 10, 10, steel[3])
    c.set(7, 10, kuro[1])

    # --- Recessed Dark Display with Sky-Blue Backlight (x=5..10, y=11..14, zero text) ---
    c.hline(5, 10, 11, glass[0])
    for y in range(12, 15):
        c.set(5, y, glass[1])
        c.set(10, y, glass[0])
    # Luminous sky-blue glass glow inside x=6..9, y=12..14
    c.set(6, 12, glass[6]); c.set(7, 12, glass[5]); c.set(8, 12, glass[4]); c.set(9, 12, glass[3])
    c.set(6, 13, glass[5]); c.set(7, 13, glass[4]); c.set(8, 13, glass[3]); c.set(9, 13, glass[2])
    c.set(6, 14, glass[3]); c.set(7, 14, glass[3]); c.set(8, 14, glass[2]); c.set(9, 14, glass[1])

    # Separator bevel below screen (y=15)
    c.hline(5, 10, 15, steel[3])

    # --- 3x4 Metallic Keypad Button Dots (cols x=5,7,9; rows y=16,18,20,22; zero digits) ---
    c.rect(5, 16, 10, 23, kuro[3])
    for r_idx, by in enumerate((16, 18, 20, 22)):
        for c_idx, bx in enumerate((5, 7, 9)):
            if r_idx == 3 and c_idx == 2:
                # Call / confirm button subtly accented in cool sky/teal
                c.set(bx, by, glass[6])
                c.set(bx, by + 1, teal[2])
            else:
                c.set(bx, by, white[5] if c_idx == 0 else cw[5])
                c.set(bx, by + 1, kuro[1])

    # --- Lower IC Card Pad + Machined Keyhole Cylinder (y=24..27) ---
    c.hline(5, 10, 24, steel[4])
    # Left contactless IC reader pad (x=5..6, y=25..26)
    c.set(5, 25, glass[2]); c.set(6, 25, kuro[2])
    c.set(5, 26, kuro[2]);  c.set(6, 26, glass[1])
    # Right rotary key cylinder + dark vertical keyhole slot (x=8..10, y=24..26)
    c.set(8, 24, yel[4]);   c.set(9, 24, yel[5]);   c.set(10, 24, yel[2])
    c.set(8, 25, yel[4]);   c.set(9, 25, kuro[0]);  c.set(10, 25, yel[2])
    c.set(8, 26, steel[4]); c.set(9, 26, kuro[0]);  c.set(10, 26, steel[2])

    # --- Heavy Stepped Stainless Base Flange (x=2..13, y=28..30) ---
    c.hline(2, 13, 28, steel[5])
    c.set(2, 28, steel[3]); c.set(3, 28, cw[5]); c.set(11, 28, steel[6]); c.set(12, 28, steel[3]); c.set(13, 28, steel[1])
    c.hline(2, 13, 29, steel[2])
    c.set(3, 29, steel[3]); c.set(13, 29, kuro[1])
    c.hline(2, 13, 30, kuro[1])
    c.set(2, 30, steel[1]); c.set(13, 30, steel[0])

    return c.save("jp-ogv2-in-mc-autolock.png")


# =============================================================================
# 3. jp-ogv2-in-mc-mailboxes.png (48x32, 3x2) - 3-Bay 6x4 Apartment Mailboxes
# =============================================================================
def gen_mc_mailboxes() -> Path:
    """3-bay brushed silver collective mailbox bank: 6 cols x 4 rows, dial & color nameplate dots, top flyer rim."""
    c = Canvas(48, 32)
    steel, cw, white, cream = R["steel"], R["coolwhite"], R["white"], R["cream"]
    kuro, glass, pnk, grn, yel, org = R["kuro"], R["glass"], R["pink"], R["green"], R["yellow"], R["orange"]

    # --- Ground & right-side contact shadow ---
    for x in range(1, 48):
        c.shadow(x, 31, inner=(2 <= x <= 45))
    for y in range(4, 31):
        c.shadow(47, y, inner=False)

    # --- 3/4 Top Ledge with Raised Flyer Retainer Rim ("위 윗면에 전단 올려 두는 턱", y=1..8, x=0..46) ---
    # Back raised retainer lip (y=1..2)
    c.hline(1, 45, 1, steel[2])
    c.set(0, 1, steel[2]); c.set(46, 1, steel[1])
    c.hline(1, 45, 2, cw[5])
    for x in range(30, 46):
        c.set(x, 2, steel[6] if x < 39 else steel[5])

    # Recessed brushed-aluminum flyer tray (y=3..7, x=0..46)
    for y in range(3, 8):
        for x in range(0, 47):
            if x == 0:
                c.set(x, y, steel[2])
            elif x == 1:
                # Left raised tray rim inner bevel
                c.set(x, y, cw[5] if y < 7 else steel[6])
            elif x == 45:
                # Right raised tray rim
                c.set(x, y, steel[3])
            elif x == 46:
                c.set(x, y, steel[1])
            elif x in (15, 30):
                # Subtle 3-bay join seam across the top counter
                c.set(x, y, steel[3])
            elif y == 3:
                # Crisp shadow directly under back retainer lip
                c.set(x, y, steel[3] if x < 28 else steel[2])
            else:
                # Diagonal brushed silver sheen across tray floor
                band = (x + y * 2) % 11
                if x < 18 and band in (0, 1, 2):
                    col = cw[4]
                elif band in (3, 4):
                    col = steel[6]
                elif x > 34 and y > 5:
                    col = steel[4]
                else:
                    col = steel[5]
                c.set(x, y, col)

    # Small neat stack of flyers/leaflets resting inside the top flyer rim (left bay x=4..9, y=4..6)
    c.rect(5, 5, 10, 6, steel[3])  # subtle cast shadow on tray
    c.hline(4, 8, 4, white[6])
    c.set(9, 4, glass[5])
    c.set(4, 5, white[5]); c.set(5, 5, glass[5]); c.set(6, 5, white[6]); c.set(7, 5, pnk[4]); c.set(8, 5, white[4])
    c.hline(4, 8, 6, cw[3])
    # Single folded flyer on 3rd bay tray (x=35..38, y=5..6)
    c.set(35, 5, cream[6]); c.set(36, 5, org[4]); c.set(37, 5, cream[5]); c.set(38, 5, steel[3])
    c.hline(35, 37, 6, cw[3])

    # Crisp overhanging front lip of top counter (y=8, x=0..46)
    c.set(0, 8, steel[3])
    for x in range(1, 46):
        if x in (15, 30):
            c.set(x, 8, steel[5])
        else:
            c.set(x, 8, cw[5] if x < 31 else steel[6])
    c.set(46, 8, steel[1])

    # --- Main 3-Bay Stainless Cabinet Frame (y=9..29, x=0..46) ---
    c.rect(0, 9, 46, 29, steel[2])
    # Under-overhang shadow line at y=9
    c.hline(1, 45, 9, kuro[2])
    c.set(0, 9, steel[2]); c.set(46, 9, steel[0])

    # Outer stiles & 3-bay vertical mullions:
    # Left frame x=0..1, Bay1=2..14, Mullion1=15..16, Bay2=17..29, Mullion2=30..31, Bay3=32..44, Right frame=45..46
    for y in range(10, 29):
        c.set(0, y, steel[2])
        c.set(1, y, cw[4] if y < 20 else steel[5])
        # Bay Mullion 1 (between bay 1 and bay 2)
        c.set(15, y, steel[5] if y < 22 else steel[4])
        c.set(16, y, steel[2])
        # Bay Mullion 2 (between bay 2 and bay 3)
        c.set(30, y, steel[5] if y < 22 else steel[4])
        c.set(31, y, steel[2])
        # Right cabinet frame + 3/4 side edge
        c.set(45, y, steel[3] if y < 20 else steel[2])
        c.set(46, y, steel[1] if y < 22 else kuro[1])

    # --- 6 Columns x 4 Rows = 24 Individual Mailbox Doors ---
    col_x0s = [2, 9, 17, 24, 32, 39]   # each 6px wide (dx=0..5)
    row_y0s = [10, 15, 20, 25]         # each 4px tall (dy=0..3)

    # Subtle color-coded nameplate dots (zero text — realistic tenant sticker / label tones)
    tag_palette = [
        cream[6], glass[5], cream[5], grn[4],   pnk[4],   cream[6],
        yel[4],   cream[6], cw[5],    cream[5], glass[5], org[4],
        cream[5], pnk[4],   cream[6], yel[4],   grn[4],   cream[5],
        glass[5], cream[6], org[4],   cream[5], cw[5],    cream[6],
    ]

    for r_i, y0 in enumerate(row_y0s):
        for c_i, x0 in enumerate(col_x0s):
            idx = r_i * 6 + c_i
            tag_col = tag_palette[idx]
            lit_door = (c_i < 4 and r_i < 3)

            # dy=0: Top door bevel + recessed mail slot flap
            c.set(x0 + 0, y0 + 0, cw[5] if lit_door else steel[6])
            c.set(x0 + 1, y0 + 0, kuro[2])   # mail slot left
            c.set(x0 + 2, y0 + 0, kuro[3])   # mail slot center
            c.set(x0 + 3, y0 + 0, steel[2])  # mail slot right
            c.set(x0 + 4, y0 + 0, cw[4] if lit_door else steel[5])
            c.set(x0 + 5, y0 + 0, steel[4])
            # Subtle white letter corner peeking in 2 slots for lived-in realism
            if (r_i == 0 and c_i == 2) or (r_i == 2 and c_i == 4):
                c.set(x0 + 2, y0 + 0, white[6])

            # dy=1: Brushed face + color nameplate holder dot (dx=1..2) + dial top
            c.set(x0 + 0, y0 + 1, cw[4] if lit_door else steel[5])
            c.set(x0 + 1, y0 + 1, tag_col)
            c.set(x0 + 2, y0 + 1, white[5] if tag_col != cream[6] else cw[4])
            c.set(x0 + 3, y0 + 1, steel[5])
            c.set(x0 + 4, y0 + 1, steel[3])
            c.set(x0 + 5, y0 + 1, steel[4] if lit_door else steel[3])

            # dy=2: Lower brushed face + rotary combination dial dot (dx=4)
            c.set(x0 + 0, y0 + 2, steel[5])
            c.set(x0 + 1, y0 + 2, steel[4])
            c.set(x0 + 2, y0 + 2, steel[5] if lit_door else steel[4])
            c.set(x0 + 3, y0 + 2, cw[5])     # metallic glint beside dial
            c.set(x0 + 4, y0 + 2, kuro[0])   # crisp dark rotary dial knob dot
            c.set(x0 + 5, y0 + 2, steel[3])

            # dy=3: Bottom door bevel
            c.set(x0 + 0, y0 + 3, steel[4])
            c.set(x0 + 1, y0 + 3, steel[3])
            c.set(x0 + 2, y0 + 3, steel[3])
            c.set(x0 + 3, y0 + 3, steel[3])
            c.set(x0 + 4, y0 + 3, steel[2])
            c.set(x0 + 5, y0 + 3, steel[2])

    # Bottom cabinet frame rail (y=29) & recessed dark stainless plinth (y=30)
    c.hline(0, 46, 29, steel[3])
    c.set(1, 29, steel[4]); c.set(15, 29, steel[4]); c.set(30, 29, steel[4]); c.set(46, 29, steel[1])
    c.hline(1, 46, 30, kuro[1])
    for x in (2, 16, 31, 44):
        c.set(x, 30, steel[1])
    c.set(46, 30, kuro[0])

    return c.save("jp-ogv2-in-mc-mailboxes.png")


# =============================================================================
# 4. jp-ogv2-in-mc-stairwell-down.png (32x48, 2x3) - Mansion Stairwell Down
# =============================================================================
def gen_mc_stairwell_down() -> Path:
    """2x2 concrete floor stairwell shaft + north overhang railing (32x48):
    North/East/West steel railings, open South entrance, yellow non-slip nosing per tread,
    descending & darkening northward.
    """
    c = Canvas(32, 48)
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    steel, cw, kuro, ink = R["steel"], R["coolwhite"], R["kuro"], R["ink"]
    yel, straw, org = R["yellow"], R["straw"], R["orange"]

    # --- Exterior ground contact shadow along East curb & front newel posts ---
    for y in range(17, 43):
        c.shadow(31, y, inner=(y < 41))
    c.shadow(1, 43, inner=False)
    c.shadow(2, 43, inner=True)
    c.shadow(29, 43, inner=True)
    c.shadow(30, 43, inner=False)

    # --- 1) Stairwell Shaft Interior & 6 Steps Descending Northward (x=4..27, y=18..43) ---
    # Deep shaft abyss at the north pit (y=18..21, x=4..27)
    c.rect(4, 18, 27, 21, ink[0])
    c.hline(4, 27, 18, kuro[0])
    c.hline(5, 26, 19, asph[0])
    c.hline(5, 26, 20, asph[0])
    c.hline(5, 26, 21, asph[1])

    # 6 Concrete Steps descending from South entrance (y=43, brightest/highest) to North (y=22, deepest/darkest).
    # Each step's NORTH edge is its drop-off nose ("디딤판 코"), carrying a yellow non-slip strip!
    steps = [
        # (y_nose, y_tread_end, nose_bright, nose_dim, tread_main, tread_alt, drop_shadow)
        (22, 24, straw[1],  yel[0],   asph[2], pave[1], asph[1]),
        (25, 28, yel[2],    yel[1],   pave[2], conc[1], pave[1]),
        (29, 32, yel[3],    yel[2],   conc[2], pave[3], conc[1]),
        (33, 36, yel[4],    yel[2],   conc[3], conc[4], conc[2]),
        (37, 40, yel[5],    yel[3],   conc[4], conc[5], conc[2]),
        (41, 43, yel[5],    yel[4],   conc[5], conc[6], conc[4]),
    ]

    for s_idx, (y_nose, y_end, nb, nd, tm, ta, dsh) in enumerate(steps):
        for y in range(y_nose, y_end + 1):
            for x in range(6, 26):
                # Cast diagonal shadow from West curb onto left side of shaft
                in_west_shadow = (x < 9 - (s_idx // 2))
                if y == y_nose:
                    # Ribbed yellow non-slip nosing strip along the north edge of each tread
                    if in_west_shadow:
                        col = nd
                    else:
                        col = nb if (x % 3 != 0) else nd
                elif y == y_end and s_idx < 5:
                    # Crisp overhang drop shadow cast by the higher step immediately to the south!
                    col = asph[0] if s_idx == 0 else dsh
                else:
                    # Textured concrete tread with subtle aggregate speckle
                    if in_west_shadow:
                        col = dsh
                    elif (x * 3 + y * 5) % 7 == 0:
                        col = ta
                    else:
                        col = tm
                c.set(x, y, col)

    # Flush South Entrance Threshold (y=42..43, x=4..27) - open South entrance!
    for x in range(4, 28):
        c.set(x, 42, conc[5] if x < 22 else conc[4])
        c.set(x, 43, conc[3] if (x % 4 != 0) else conc[2])
    # Subtle expansion seam down center of concrete steps
    for y in range(26, 43):
        if y not in (29, 33, 37, 41):
            cur = c.get(16, y)
            if cur == conc[5]:
                c.set(16, y, conc[4])
            elif cur == conc[4]:
                c.set(16, y, conc[3])

    # --- 2) Recessed Inner Concrete Cheek Walls (Side Stringers: x=4..5 West, x=26..27 East) ---
    for y in range(18, 42):
        # West inner wall faces East (in shadow from top-left light)
        w_col = asph[0] if y < 24 else (pave[1] if y < 33 else conc[2])
        c.set(4, y, w_col)
        c.set(5, y, asph[1] if y < 26 else (pave[2] if y < 35 else conc[3]))
        # East inner wall faces West (catches top-left diagonal light!)
        e_col = pave[2] if y < 24 else (conc[3] if y < 32 else conc[4])
        c.set(26, y, e_col)
        c.set(27, y, pave[1] if y < 25 else conc[2])

    # Sloping stainless inner wall handrail pipes descending northward (y=39 -> y=22)
    for dy in range(16):
        hy = 38 - dy
        c.set(5, hy, steel[3] if dy > 8 else steel[4])
        c.set(26, hy, cw[4] if dy < 7 else steel[5])

    # --- 3) Raised Concrete Perimeter Curb on North, West & East ("북·동·서 턱", y=16..42) ---
    # North concrete curb top (y=16..17, x=1..30) + south-facing slab thickness (y=18, x=4..27)
    c.hline(1, 30, 16, conc[5])
    c.hline(1, 30, 17, conc[4])
    for x in range(4, 28):
        c.set(x, 18, pave[1] if x < 20 else pave[0])
    # Concrete curb mortar joints on north curb
    for jx in (8, 16, 24):
        c.set(jx, 16, conc[3]); c.set(jx, 17, conc[2])

    # West concrete curb (x=1..3, y=16..42) & East concrete curb (x=28..30, y=16..42)
    for y in range(16, 43):
        # West curb (flush at x=1 so outer profile aligns cleanly with North/West railing)
        c.set(1, y, pave[1] if y == 42 else (conc[4] if (y % 6 != 0) else conc[3]))
        c.set(2, y, conc[4] if y < 38 else conc[5])
        c.set(3, y, pave[1])
        # East curb
        c.set(28, y, conc[3])
        c.set(29, y, conc[4] if (y % 6 != 0) else conc[2])
        c.set(30, y, pave[0])
    # Curb south end caps (y=42, x=1..3 and x=28..30)
    c.hline(1, 3, 42, pave[1])
    c.hline(28, 30, 42, pave[0])

    # --- 4) Painted-Steel Balustrade Railings on North, West & East (y=8..41) ---
    # North top handrail bar (y=8..9, x=1..30) — rises above bottom wall row!
    c.hline(1, 30, 8, cw[4])
    c.set(1, 8, steel[4]); c.set(30, 8, kuro[2])
    for x in range(21, 30):
        c.set(x, 8, steel[5])
    c.hline(1, 30, 9, kuro[1])
    # Lower horizontal north rail bar at y=15
    c.hline(2, 29, 15, steel[3])

    # Vertical North balusters (y=10..15) with transparent gaps between bars!
    for bx in (1, 5, 9, 13, 17, 21, 25, 29):
        for y in range(10, 16):
            c.set(bx, y, steel[5] if bx < 22 else steel[4])
            if bx == 1:
                c.set(2, y, kuro[1])
            elif bx == 29:
                c.set(30, y, kuro[1])
            else:
                c.set(bx + 1, y, kuro[1])

    # West & East 3/4 side handrails running south (y=9..40) + intermediate stanchions
    for y in range(9, 40):
        # West handrail tube at x=1..2
        c.set(1, y, cw[4] if y < 26 else steel[5])
        c.set(2, y, kuro[2])
        # East handrail tube at x=28..29
        c.set(28, y, steel[5] if y < 28 else steel[4])
        c.set(29, y, kuro[1])
        # Anchor post collars along side curbs
        if y in (24, 32):
            c.set(3, y, kuro[1])
            c.set(28, y, kuro[2])

    # Sturdy South Terminal Newel Posts (West x=1..2, East x=28..29, y=38..41) with amber reflector caps
    for px0 in (1, 28):
        c.set(px0, 38, cw[5]);     c.set(px0 + 1, 38, steel[5])
        c.set(px0, 39, org[4]);    c.set(px0 + 1, 39, yel[4])   # safety reflector band
        c.set(px0, 40, steel[4]);  c.set(px0 + 1, 40, kuro[1])
        c.set(px0, 41, kuro[2]);   c.set(px0 + 1, 41, kuro[0])

    return c.save("jp-ogv2-in-mc-stairwell-down.png")


# =============================================================================
# 5. jp-ogv2-in-ml-step.png (16x16, 1x1) - Cinema Aisle Step Nosing & Shadow
# =============================================================================
def gen_ml_step() -> Path:
    """Multiplex theater aisle step strip at top of 16x16 cell (y=0..4); y=5..15 transparent carpet."""
    c = Canvas(16, 16)
    steel, cw, kuro, ink = R["steel"], R["coolwhite"], R["kuro"], R["ink"]
    maple, aka, yel = R["maple"], R["aka"], R["yellow"]

    # y=0: Continuous brushed-silver aluminum non-slip nosing top bevel
    for x in range(16):
        if x % 4 == 0:
            c.set(x, 0, steel[4])
        else:
            c.set(x, 0, cw[5] if x < 11 else steel[6])

    # y=1: Ribbed silver/rubber non-slip tread bar + subtle recessed step-edge indicator pip on left
    for x in range(16):
        if x == 1:
            c.set(x, 1, yel[5])
        elif x == 2:
            c.set(x, 1, yel[3])
        elif x % 2 == 0:
            c.set(x, 1, steel[5] if x < 12 else steel[4])
        else:
            c.set(x, 1, kuro[3])

    # y=2: Overhanging metallic front lip of step nosing
    for x in range(16):
        c.set(x, 2, steel[2] if (x % 3 == 0) else kuro[2])

    # y=3: Shaded burgundy carpet riser ("챌면")
    for x in range(16):
        if x in (1, 2):
            c.set(x, 3, aka[2])
        else:
            c.set(x, 3, maple[1] if (x < 10 and x % 2 == 0) else maple[0])

    # y=4: Crisp riser cast shadow line ("그늘 줄"); y=5..15 stays 100% CLEAR for aisle carpet!
    for x in range(16):
        c.set(x, 4, ink[0] if (1 <= x <= 14) else ink[1])

    return c.save("jp-ogv2-in-ml-step.png")


# =============================================================================
# 6. jp-ogv2-in-ml-display-table.png (32x16, 2x1) - Boutique Display Table
# =============================================================================
def gen_ml_display_table() -> Path:
    """2x1 wooden retail display table: bright wood top, 2 folded clothing stacks on left (x=2..14),
    open tabletop on right (x=16..29) for placing items, front apron & 4 timber legs.
    """
    c = Canvas(32, 16)
    cream, cedar, wood, dw = R["cream"], R["cedar"], R["wood"], R["darkwood"]
    yel, org, white = R["yellow"], R["orange"], R["white"]
    grn, teal, fol = R["green"], R["teal"], R["foliage"]

    # --- Ground & right-side contact shadows (only behind solid tabletop/apron & under feet!) ---
    for y in range(4, 12):
        c.shadow(31, y, inner=False)
    for lx in (1, 2, 3, 4):
        c.shadow(lx, 15, inner=(lx in (2, 3)))
    c.shadow(4, 14, inner=False)
    for rx in (27, 28, 29, 30):
        c.shadow(rx, 15, inner=(rx in (28, 29)))
    c.shadow(30, 14, inner=False)

    # --- 1) Bright Natural Ash/Hinoki Tabletop (x=0..30, y=2..8) ---
    c.hline(1, 29, 2, cedar[3])
    c.set(0, 2, cedar[2]); c.set(30, 2, wood[2])

    for y in range(3, 8):
        for x in range(0, 31):
            if x == 0:
                c.set(x, y, cedar[4] if y < 6 else cedar[3])
            elif x == 30:
                c.set(x, y, wood[2])
            else:
                # Warm blond wood planks across entire tabletop (right half x=16..29 stays 100% clear!)
                is_plank_seam = (y == 5)
                if is_plank_seam:
                    col = cedar[5] if ((x + 2) % 7 != 0) else cedar[4]
                elif x + y < 22:
                    col = cream[6] if ((x * 3 + y) % 5 != 0) else cream[5]
                elif x > 25 and y > 5:
                    col = cedar[6]
                else:
                    col = cream[5] if ((x + y) % 4 != 0) else cedar[6]
                c.set(x, y, col)

    # Crisp sunlit front beveled edge of tabletop (y=8, x=0..30)
    c.set(0, 8, cedar[4])
    for x in range(1, 30):
        c.set(x, 8, cream[6] if x < 21 else cedar[6])
    c.set(30, 8, wood[3])

    # --- 2) Front Wooden Joinery Apron ("앞판", x=0..30, y=9..11) ---
    c.hline(0, 30, 9, wood[2])
    c.set(30, 9, wood[1])
    for x in range(0, 31):
        if x == 0:
            c.set(x, 10, cedar[3])
        elif x == 30:
            c.set(x, 10, wood[1])
        elif x in (3, 15, 27):
            # Mortise joinery stile lines
            c.set(x, 10, wood[3])
        else:
            c.set(x, 10, cedar[4] if x < 18 else wood[5])
    c.hline(0, 30, 11, wood[1])
    c.set(0, 11, wood[2]); c.set(30, 11, wood[0])

    # --- 3) Sturdy Timber Legs ("다리", y=12..15) ---
    # Recessed back legs peeking in shadow
    for y in (12, 13):
        c.set(5, y, dw[2]); c.set(6, y, dw[0])
        c.set(24, y, dw[1]); c.set(25, y, dw[0])
    # Front-left leg (x=1..3, y=12..14) + dark wood foot
    for y in range(12, 15):
        c.set(1, y, cedar[4] if y < 14 else wood[2])
        c.set(2, y, wood[4] if y < 14 else wood[1])
        c.set(3, y, wood[1] if y < 14 else wood[0])
    # Front-right leg (x=27..29, y=12..14) + dark wood foot
    for y in range(12, 15):
        c.set(27, y, wood[4] if y < 14 else wood[2])
        c.set(28, y, wood[3] if y < 14 else wood[1])
        c.set(29, y, wood[0])

    # --- 4) Two Neatly Folded Clothing Stacks on Left Half ONLY (x=2..14, y=1..7) ---
    # Tabletop contact shadows cast to the right of each stack
    for y in range(3, 8):
        c.set(8, y, cedar[3])
        c.set(15, y, cedar[3] if y < 7 else wood[4])

    # Stack A (x=2..7, y=1..7): Warm Ochre / Ivory / Terracotta-Mustard Folded Knits
    # Top garment 3/4 face (y=1..2) + plump front fold (y=3)
    c.hline(3, 6, 1, org[3])
    c.set(3, 1, yel[4]); c.set(4, 1, yel[5])
    c.set(2, 2, yel[3]); c.set(3, 2, yel[5]); c.set(4, 2, white[6]); c.set(5, 2, yel[5]); c.set(6, 2, yel[4]); c.set(7, 2, org[3])
    c.set(2, 3, yel[4]); c.set(3, 3, yel[4]); c.set(4, 3, yel[3]);   c.set(5, 3, yel[4]); c.set(6, 3, org[4]); c.set(7, 3, org[2])
    # Middle folded cream sweater (y=4..5)
    c.set(2, 4, cream[4]); c.set(3, 4, cream[6]); c.set(4, 4, cream[6]); c.set(5, 4, cream[5]); c.set(6, 4, cream[4]); c.set(7, 4, cream[2])
    c.set(2, 5, cream[2]); c.set(3, 5, cream[4]); c.set(4, 5, cream[3]); c.set(5, 5, cream[4]); c.set(6, 5, cream[3]); c.set(7, 5, cream[1])
    # Bottom folded amber-terracotta knit (y=6..7)
    c.set(2, 6, org[3]); c.set(3, 6, org[4]); c.set(4, 6, org[5]); c.set(5, 6, org[4]); c.set(6, 6, org[3]); c.set(7, 6, org[2])
    c.set(2, 7, org[1]); c.set(3, 7, org[2]); c.set(4, 7, org[2]); c.set(5, 7, org[3]); c.set(6, 7, org[2]); c.set(7, 7, org[1])

    # Stack B (x=9..14, y=1..7): Sage / Seafoam-Teal / Deep Emerald Folded Shirts
    # Top garment 3/4 face (y=1..2) + plump front fold (y=3)
    c.hline(10, 13, 1, grn[2])
    c.set(10, 1, grn[4]); c.set(11, 1, grn[5])
    c.set(9, 2, grn[3]);  c.set(10, 2, grn[5]); c.set(11, 2, white[6]); c.set(12, 2, grn[4]); c.set(13, 2, grn[4]); c.set(14, 2, grn[2])
    c.set(9, 3, grn[3]);  c.set(10, 3, grn[4]); c.set(11, 3, grn[3]);   c.set(12, 3, grn[3]); c.set(13, 3, grn[2]); c.set(14, 3, grn[1])
    # Middle folded seafoam-teal shirt (y=4..5)
    c.set(9, 4, teal[3]); c.set(10, 4, teal[5]); c.set(11, 4, teal[5]); c.set(12, 4, teal[4]); c.set(13, 4, teal[3]); c.set(14, 4, teal[2])
    c.set(9, 5, teal[2]); c.set(10, 5, teal[3]); c.set(11, 5, teal[2]); c.set(12, 5, teal[3]); c.set(13, 5, teal[2]); c.set(14, 5, teal[1])
    # Bottom folded deep forest knit (y=6..7)
    c.set(9, 6, fol[2]);  c.set(10, 6, grn[3]);  c.set(11, 6, grn[3]);  c.set(12, 6, grn[2]);  c.set(13, 6, fol[2]);  c.set(14, 6, grn[1])
    c.set(9, 7, grn[0]);  c.set(10, 7, grn[1]);  c.set(11, 7, grn[2]);  c.set(12, 7, grn[1]);  c.set(13, 7, grn[1]);  c.set(14, 7, grn[0])

    return c.save("jp-ogv2-in-ml-display-table.png")


def main() -> None:
    generated = [
        gen_light_switch(),
        gen_mc_autolock(),
        gen_mc_mailboxes(),
        gen_mc_stairwell_down(),
        gen_ml_step(),
        gen_ml_display_table(),
    ]
    for p in generated:
        im = Image.open(p)
        print(f"Generated {p.name:34s} size={im.size}")


if __name__ == "__main__":
    main()
