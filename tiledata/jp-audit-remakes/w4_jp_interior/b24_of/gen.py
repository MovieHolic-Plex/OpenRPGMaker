#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior / b24_of.

Generates 6 Gold-standard 3/4 top-down RPG corporate office objects for `jp-city`:
  1. jp-ogv2-in-of-boss-desk-e.png    (16x48, 1x3) - Kacho desk (island west end, facing east)
  2. jp-ogv2-in-of-boss-desk-w.png    (16x48, 1x3) - Kacho desk (island east end, facing west)
  3. jp-ogv2-in-of-boss-desk.png      (32x32, 2x2) - Kacho desk (island north end, facing south)
  4. jp-ogv2-in-of-mailbox-wall.png   (32x32, 2x2) - 4x4 steel lobby tenant mailbox bank
  5. jp-ogv2-in-of-window-blind.png   (32x32, 2x2) - Aluminum 2-pane window with 2/3 Venetian blinds
  6. jp-ogv2-in-of-stairwell-down.png (32x48, 2x3) - Concrete stairwell floor opening & steel rails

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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def _paint_vertical_walnut_desk_base(c: Canvas) -> None:
    """Shared 16x48 dark walnut executive desk body (y=16..47, x=0..15) with top-left lighting."""
    dw, wood, cha, cedar = R["darkwood"], R["wood"], R["cha"], R["cedar"]
    steel, kuro = R["steel"], R["kuro"]

    # Grounded bottom contact shadow (y=47)
    for x in range(1, 16):
        c.shadow(x, 47, inner=(2 <= x <= 14))
    c.shadow(0, 47, inner=False)

    # --- 3/4 Executive Walnut Tabletop (y=16..39, x=0..15) ---
    for y in range(16, 40):
        for x in range(0, 16):
            # Outer material-tinted dark walnut outlines
            if y == 16:
                c.set(x, y, dw[1] if 1 <= x <= 10 else dw[0])
                continue
            if x == 0:
                c.set(x, y, dw[2] if y < 30 else dw[1])
                continue
            if x == 15:
                c.set(x, y, dw[0])
                continue
            if y == 39:
                # Crisp sunlit front-top chamfered walnut edge
                if x <= 6:
                    c.set(x, y, cedar[5])
                elif x <= 11:
                    c.set(x, y, cha[5])
                else:
                    c.set(x, y, cha[4])
                continue
            if y == 17:
                # Subtle lit inner north bevel
                c.set(x, y, cha[4] if x <= 8 else cha[3])
                continue
            if x == 1:
                # Sunlit west bevel of polished walnut slab
                c.set(x, y, cha[5] if y <= 27 else cha[4])
                continue
            if x == 14:
                # Shaded east edge bevel
                c.set(x, y, dw[3] if y <= 28 else dw[2])
                continue

            # Rich vertical walnut plank grain (planks 3px wide, warm top-left falloff)
            dist = (x - 1) + (y - 17) * 0.45
            grain = ((x * 5 + y) % 7 == 0) or (x in (5, 9, 12) and (y % 5 == 2))
            seam = x in (5, 10)
            if seam:
                col = dw[3] if dist < 11 else dw[2]
            elif grain:
                col = cha[4] if dist < 9 else (wood[3] if dist < 16 else dw[3])
            else:
                if dist < 7.5:
                    col = cha[4] if (y % 3 != 0) else wood[5]
                elif dist < 13.5:
                    col = cha[3] if ((x + y) % 4 != 0) else wood[4]
                else:
                    col = wood[3] if (y % 4 != 0) else dw[4]
            c.set(x, y, col)

    # Subtle center island joinery line at y=28 (since it spans 2 island rows)
    for x in range(2, 14):
        c.set(x, 28, dw[2] if x > 8 else dw[3])

    # --- South Executive Paneled Walnut Side Apron (y=40..46, x=0..15) ---
    # Deep overhang shadow directly beneath tabletop bullnose lip
    c.hline(0, 15, 40, dw[0])

    # Outer stiles & recessed mitered walnut panel (y=41..45)
    for y in range(41, 46):
        c.set(0, y, dw[1] if y < 44 else dw[0])
        c.set(1, y, cha[2] if y < 44 else dw[2])
        c.set(14, y, dw[1])
        c.set(15, y, dw[0])
        for x in range(2, 14):
            if y == 41:
                c.set(x, y, dw[1])  # sunken panel top groove
            elif x == 2:
                c.set(x, y, dw[1])  # sunken panel left groove
            elif x == 13:
                c.set(x, y, cha[2])
            elif y == 45:
                c.set(x, y, cha[3] if x <= 9 else cha[2])  # lower molding catchlight
            elif y == 42:
                # Brushed aluminum/brass executive inlay accent bar
                c.set(x, y, steel[4] if x <= 8 else steel[3])
            else:
                c.set(x, y, wood[3] if (x + y) % 3 != 0 else dw[3])

    # Recessed dark kickplate plinth & chrome leveling glides at y=46
    c.hline(0, 15, 46, dw[0])
    c.set(2, 46, steel[4])
    c.set(13, 46, steel[3])


# =============================================================================
# 1. jp-ogv2-in-of-boss-desk-e.png (16x48, 1x3) - Kacho Desk (East-Facing)
# =============================================================================
def gen_boss_desk_e() -> Path:
    """Placed at west end of island; kacho sits on west facing east.
    Monitor stands on east edge (x=9..14) facing west toward kacho.
    """
    c = Canvas(16, 48)
    _paint_vertical_walnut_desk_base(c)

    dw, cha = R["darkwood"], R["cha"]
    kuro, steel = R["kuro"], R["steel"]
    glass, blue = R["glass"], R["blue"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    red, yel = R["red"], R["yellow"]

    # --- 1) Executive Dark Leather Desk Blotter Pad (west side x=2..8, y=18..27) ---
    for y in range(18, 28):
        for x in range(2, 9):
            if y in (18, 27) or x in (2, 8):
                c.set(x, y, kuro[2] if (x + y) % 2 == 0 else kuro[1])
            else:
                c.set(x, y, kuro[2] if x + y < 26 else kuro[1])
    # Cool cyan LCD screen light spilling onto blotter pad next to monitor (x=8, y=18..23)
    for y in range(18, 24):
        c.set(8, y, blue[2] if y in (18, 23) else glass[3])

    # --- 2) Compact Keyboard & Mouse on Blotter (x=3..7, y=19..27, facing west user) ---
    # Keyboard frame (x=4..7, y=19..24)
    c.rect(4, 19, 7, 24, kuro[1])
    for ky in range(19, 25):
        # West column (x=4): spacebar & modifier keys closest to kacho
        c.set(4, ky, cw[4] if ky in (21, 22) else steel[4])
        # Middle/east keycap columns (x=5..6)
        c.set(5, ky, white[4] if ky % 2 == 1 else steel[3])
        c.set(6, ky, cw[3] if ky % 2 == 0 else kuro[3])
    # Wireless ergonomic mouse south of keyboard (x=5..6, y=26..27)
    c.set(5, 26, cw[5]); c.set(6, 26, steel[4])
    c.set(5, 27, steel[3]); c.set(6, 27, kuro[2])

    # --- 3) East-Edge Widescreen Monitor in 3/4 Side Profile (x=9..14, y=11..26) ---
    # Weighted brushed-steel stand base on desk (x=10..14, y=24..26) + shadow y=27
    c.hline(10, 14, 27, dw[1])
    c.rect(10, 24, 14, 26, steel[3])
    c.hline(10, 13, 24, steel[5])
    c.set(14, 25, steel[2])
    c.hline(10, 14, 26, kuro[2])

    # Monitor panel & slim chassis rising into overhang (y=11..23, x=9..14)
    # Top outline & sunlit top bezel (y=11..12)
    c.hline(9, 13, 11, kuro[1])
    c.set(9, 12, glass[5])
    c.set(10, 12, steel[5])
    c.set(11, 12, steel[4])
    c.set(12, 12, kuro[3])
    c.set(13, 12, kuro[1])

    # Vertical screen face (x=9..10, angled west) & dark metallic rear shell (x=11..13)
    for y in range(13, 23):
        # Glowing LCD display edge facing west toward the kacho
        if y in (13, 14):
            c.set(9, y, glass[6])
            c.set(10, y, glass[5])
        elif y in (15, 16, 17):
            c.set(9, y, white[6] if y == 15 else glass[5])  # crisp spreadsheet/window highlight
            c.set(10, y, blue[4])
        elif y in (18, 19, 20):
            c.set(9, y, glass[5] if y == 18 else blue[5])
            c.set(10, y, glass[3])
        else:
            c.set(9, y, blue[4])
            c.set(10, y, glass[2])

        # Slim charcoal-steel side bezel & sculpted rear spine
        c.set(11, y, kuro[3] if y < 18 else kuro[2])
        c.set(12, y, kuro[2] if y % 2 == 0 else kuro[1])
        c.set(13, y, kuro[0])

    # Monitor bottom chin bezel (y=23) + green power indicator LED
    c.hline(9, 13, 23, kuro[1])
    c.set(9, 23, R["green"][4])

    # Brushed-aluminum stand neck curving behind monitor on east side (x=13..14, y=17..24)
    c.vline(13, 17, 24, steel[4])
    c.vline(14, 18, 24, kuro[1])
    c.set(13, 17, steel[5])

    # --- 4) 2-Tier Kessai Approval Document Tray (결재 서류함, x=2..8, y=29..36) ---
    # Cast shadow right & bottom
    c.vline(9, 30, 36, dw[1])
    c.hline(3, 9, 37, dw[1])

    # Upper tray tier (y=29..32, x=2..8)
    c.rect(2, 29, 8, 32, dw[2])
    c.hline(2, 8, 29, cha[3])  # wooden tray north rim
    c.vline(8, 29, 32, dw[1])  # back/east tray stopper
    # Crisp A4 approval papers open toward west user + red hanko seal + sticky flag
    c.rect(2, 30, 7, 31, white[6])
    c.hline(3, 6, 30, cw[4])   # tiny document header rule
    c.set(6, 31, red[3])       # vermilion hanko stamp!
    c.set(2, 30, yel[4])       # yellow approval tab sticking out toward kacho

    # Lower tray tier peeking south (y=33..36, x=2..8)
    c.rect(2, 33, 8, 36, dw[1])
    c.hline(2, 8, 33, cha[2])
    c.rect(2, 34, 7, 35, cream[6])
    c.hline(3, 7, 35, white[5])
    c.set(5, 34, blue[3])      # blue folder edge
    c.set(6, 35, red[2])       # second hanko mark
    c.hline(2, 8, 36, cha[4])  # sunlit south wooden rim of tray

    # --- 5) Corporate IP Desk Telephone (전화, x=10..14, y=30..37) ---
    # Cast shadow
    c.hline(11, 14, 38, dw[1])
    # Sculpted charcoal phone body (x=10..14, y=31..37)
    c.rect(10, 31, 14, 37, kuro[2])
    c.hline(10, 14, 31, kuro[3])
    c.vline(14, 31, 37, kuro[0])
    c.hline(10, 14, 37, kuro[0])
    # Lit cyan caller-ID LCD screen (x=10..11, y=32)
    c.set(10, 32, glass[6]); c.set(11, 32, glass[4])
    # Micro numeric keypad dots (x=10..11, y=34..36)
    for py in (34, 35, 36):
        c.set(10, py, cw[4] if py != 36 else red[3])
        c.set(11, py, steel[5])
    # Raised handset resting vertically on cradle (x=12..13, y=30..36)
    c.vline(12, 30, 36, kuro[4])
    c.vline(13, 30, 36, kuro[1])
    c.set(12, 30, steel[4])  # earpiece highlight
    c.set(12, 36, steel[4])  # mouthpiece highlight

    return c.save("jp-ogv2-in-of-boss-desk-e.png")


# =============================================================================
# 2. jp-ogv2-in-of-boss-desk-w.png (16x48, 1x3) - Kacho Desk (West-Facing)
# =============================================================================
def gen_boss_desk_w() -> Path:
    """Placed at east end of island; kacho sits on east facing west.
    Monitor stands on west edge (x=1..6) facing east toward kacho.
    Top-left lighting strictly preserved (never blindly horizontally flipped).
    """
    c = Canvas(16, 48)
    _paint_vertical_walnut_desk_base(c)

    dw, cha = R["darkwood"], R["cha"]
    kuro, steel = R["kuro"], R["steel"]
    glass, blue = R["glass"], R["blue"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    red, yel = R["red"], R["yellow"]

    # --- 1) Executive Dark Leather Desk Blotter Pad (east side x=7..13, y=18..27) ---
    for y in range(18, 28):
        for x in range(7, 14):
            if y in (18, 27) or x in (7, 13):
                c.set(x, y, kuro[2] if (x + y) % 2 == 0 else kuro[1])
            else:
                c.set(x, y, kuro[2] if x + y < 30 else kuro[1])
    # Cool cyan LCD screen light spilling onto blotter pad from west monitor (x=7, y=18..23)
    for y in range(18, 24):
        c.set(7, y, blue[2] if y in (18, 23) else glass[3])

    # --- 2) Compact Keyboard & Mouse on Blotter (x=8..11, y=19..27, facing east user) ---
    c.rect(8, 19, 11, 24, kuro[1])
    for ky in range(19, 25):
        # West/middle keycap rows (x=8..10, lit from top-left)
        c.set(8, ky, cw[4] if ky % 2 == 0 else steel[4])
        c.set(9, ky, white[4] if ky % 2 == 1 else steel[3])
        # East column (x=10..11): spacebar closest to kacho on east
        c.set(10, ky, cw[4] if ky in (21, 22) else kuro[3])
    # Wireless mouse south of keyboard (x=9..10, y=26..27)
    c.set(9, 26, cw[5]); c.set(10, 26, steel[4])
    c.set(9, 27, steel[3]); c.set(10, 27, kuro[2])

    # --- 3) West-Edge Widescreen Monitor in 3/4 Side Profile (x=1..6, y=11..26) ---
    # Weighted brushed-steel stand base on desk (x=1..5, y=24..26) + shadow y=27
    c.hline(2, 6, 27, dw[1])
    c.rect(1, 24, 5, 26, steel[3])
    c.hline(1, 4, 24, steel[5])
    c.set(5, 25, steel[2])
    c.hline(1, 5, 26, kuro[2])

    # Monitor panel & slim chassis rising into overhang (y=11..23, x=2..6)
    c.hline(2, 6, 11, kuro[1])
    c.set(2, 12, steel[5])  # top-left sunlit rear bezel!
    c.set(3, 12, steel[4])
    c.set(4, 12, kuro[3])
    c.set(5, 12, glass[5])
    c.set(6, 12, kuro[1])

    # Sunlit dark metallic rear shell on west (x=2..4) & glowing LCD screen facing east (x=5..6)
    for y in range(13, 23):
        # Top-left lit rear spine & charcoal side bezel
        c.set(2, y, kuro[3] if y < 19 else kuro[2])
        c.set(3, y, kuro[2] if y % 2 == 0 else kuro[3])
        c.set(4, y, kuro[1])

        # Glowing LCD display facing east toward the kacho
        if y in (13, 14):
            c.set(5, y, glass[5])
            c.set(6, y, glass[6])
        elif y in (15, 16, 17):
            c.set(5, y, blue[4])
            c.set(6, y, white[6] if y == 15 else glass[5])
        elif y in (18, 19, 20):
            c.set(5, y, glass[3])
            c.set(6, y, glass[5] if y == 18 else blue[5])
        else:
            c.set(5, y, glass[2])
            c.set(6, y, blue[4])

    # Monitor bottom chin bezel (y=23) + green power LED on east screen corner
    c.hline(2, 6, 23, kuro[1])
    c.set(6, 23, R["green"][4])

    # Brushed-aluminum stand neck on west back side (x=1..2, y=17..24, top-left lit!)
    c.vline(1, 18, 24, steel[5])
    c.vline(2, 17, 24, steel[3])
    c.set(2, 17, steel[5])

    # --- 4) Corporate IP Desk Telephone (전화, west-south x=2..6, y=30..37) ---
    c.hline(3, 7, 38, dw[1])
    c.vline(7, 32, 37, dw[1])
    c.rect(2, 31, 6, 37, kuro[2])
    c.hline(2, 6, 31, kuro[3])
    c.vline(6, 31, 37, kuro[0])
    c.hline(2, 6, 37, kuro[0])
    # Raised handset on west cradle (x=2..3, y=30..36, top-left lit)
    c.vline(2, 30, 36, kuro[4])
    c.vline(3, 30, 36, kuro[1])
    c.set(2, 30, steel[5])
    c.set(2, 36, steel[4])
    # Lit cyan caller-ID LCD & keypad facing east user (x=4..5, y=32..36)
    c.set(4, 32, glass[6]); c.set(5, 32, glass[4])
    for py in (34, 35, 36):
        c.set(4, py, steel[5])
        c.set(5, py, cw[4] if py != 36 else red[3])

    # --- 5) 2-Tier Kessai Approval Document Tray (결재 서류함, east-south x=8..13, y=29..36) ---
    c.hline(8, 14, 37, dw[1])
    # Upper tray tier (y=29..32, x=8..13)
    c.rect(8, 29, 13, 32, dw[2])
    c.hline(8, 13, 29, cha[3])
    c.vline(8, 29, 32, cha[2])  # west tray stopper lit from left
    # Crisp A4 approval sheets open toward east user + red hanko seal + yellow sticky tab
    c.rect(9, 30, 13, 31, white[6])
    c.hline(9, 12, 30, cw[4])
    c.set(10, 31, red[3])       # vermilion hanko stamp
    c.set(13, 30, yel[4])       # yellow tab sticking out toward east kacho

    # Lower tray tier (y=33..36, x=8..13)
    c.rect(8, 33, 13, 36, dw[1])
    c.hline(8, 13, 33, cha[2])
    c.rect(9, 34, 13, 35, cream[6])
    c.hline(9, 12, 35, white[5])
    c.set(10, 34, blue[3])
    c.set(11, 35, red[2])
    c.hline(8, 13, 36, cha[4])

    return c.save("jp-ogv2-in-of-boss-desk-w.png")


# =============================================================================
# 3. jp-ogv2-in-of-boss-desk.png (32x32, 2x2) - Kacho Desk (South-Facing)
# =============================================================================
def gen_boss_desk() -> Path:
    """Placed at north end of 2-column island; kacho sits north facing south.
    Viewer sees rich walnut top, back of widescreen monitor, approval tray, IP phone,
    executive brass plaque, and twin-paneled dark walnut south modesty panel.
    """
    c = Canvas(32, 32)
    dw, wood, cha, cedar = R["darkwood"], R["wood"], R["cha"], R["cedar"]
    kuro, steel = R["kuro"], R["steel"]
    glass, blue = R["glass"], R["blue"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    red, yel = R["red"], R["yellow"]

    # Ground contact shadow along south plinth (y=31)
    for x in range(0, 32):
        c.shadow(x, 31, inner=(2 <= x <= 29))

    # --- 1) 3/4 Polished Walnut Executive Tabletop (y=15..22, x=0..31) ---
    for y in range(15, 23):
        for x in range(0, 32):
            if y == 15:
                c.set(x, y, dw[1] if x < 20 else dw[0])
                continue
            if x == 0:
                c.set(x, y, dw[2] if y < 20 else dw[1])
                continue
            if x == 31:
                c.set(x, y, dw[0])
                continue
            if y == 22:
                # Crisp chamfered front walnut bullnose lip
                if x < 12:
                    c.set(x, y, cedar[5])
                elif x < 23:
                    c.set(x, y, cha[5])
                else:
                    c.set(x, y, cha[4])
                continue
            if x == 1:
                c.set(x, y, cha[5] if y < 20 else cha[4])
                continue
            if x == 30:
                c.set(x, y, dw[2])
                continue

            # Horizontal polished walnut grain with top-left illumination
            lit_val = x + (y - 15) * 1.4
            grain = ((x + y * 5) % 8 == 0) or (y in (17, 20) and (x % 6 == 3))
            if grain:
                col = cha[5] if lit_val < 16 else (wood[4] if lit_val < 26 else dw[3])
            elif lit_val < 14:
                col = cha[4] if (x % 4 != 0) else wood[5]
            elif lit_val < 25:
                col = cha[3] if ((x + y) % 3 != 0) else wood[4]
            else:
                col = wood[3] if (x % 3 != 0) else dw[4]
            c.set(x, y, col)

    # Subtle cyan upward screen glow along north rim behind monitor (screen faces north!)
    for x in range(11, 21):
        c.set(x, 15, blue[2] if x in (11, 20) else glass[3])

    # --- 2) Twin-Bay Paneled Dark Walnut Modesty Front (남쪽 앞판은 나무 판, y=23..30) ---
    # Deep overhang shadow right beneath tabletop bullnose
    c.hline(0, 31, 23, dw[0])

    for y in range(24, 30):
        for x in range(0, 32):
            # Outer left/right walnut stiles & center divider stile (x=15..16)
            if x == 0:
                c.set(x, y, dw[1])
            elif x == 1:
                c.set(x, y, cha[2] if y < 28 else dw[2])
            elif x == 30:
                c.set(x, y, dw[1])
            elif x == 31:
                c.set(x, y, dw[0])
            elif x == 15:
                c.set(x, y, cha[2] if y < 28 else dw[2])
            elif x == 16:
                c.set(x, y, dw[1])
            else:
                # Left recessed walnut bay (x=2..14) & Right recessed walnut bay (x=17..29)
                in_left = (x < 15)
                bx0 = 2 if in_left else 17
                bx1 = 14 if in_left else 29
                if y == 24 or x == bx0:
                    # Sunken mitered inner shadow groove
                    c.set(x, y, dw[1])
                elif y == 29:
                    # Lit bottom molding ledge of sunken panel
                    c.set(x, y, cha[3] if in_left else cha[2])
                elif x == bx1:
                    c.set(x, y, cha[2] if in_left else dw[3])
                elif y == 25:
                    # Warm walnut grain + subtle brushed steel executive trim line
                    c.set(x, y, steel[4] if (in_left and 4 <= x <= 12) else (steel[3] if (not in_left and 19 <= x <= 27) else dw[3]))
                else:
                    # Rich horizontal dark walnut veneer grain
                    is_streak = ((x + y * 3) % 5 == 0)
                    if in_left:
                        c.set(x, y, cha[3] if is_streak else wood[2])
                    else:
                        c.set(x, y, wood[2] if is_streak else dw[3])

    # Plinth base rail & chrome leveling glides at y=30
    c.hline(0, 31, 30, dw[0])
    for gx in (2, 14, 17, 29):
        c.set(gx, 30, steel[4] if gx < 20 else steel[3])

    # --- 3) Left Side: 2-Tier Kessai Approval Document Tray (서류함, x=2..9, y=12..19) ---
    # Cast shadow on walnut desk right & south
    c.vline(10, 15, 19, dw[1])
    c.hline(3, 10, 20, dw[1])

    # Outer dark-lacquer tray walls (open toward north kacho)
    c.rect(2, 12, 9, 19, dw[2])
    c.vline(2, 12, 19, cha[3])     # sunlit west wall of tray
    c.vline(9, 12, 19, dw[0])      # shaded east wall of tray
    c.hline(2, 9, 19, cha[4])      # sunlit south front lip of upper tray
    c.hline(2, 9, 16, dw[1])       # tier separation shadow

    # Crisp stacked A4 documents peeking inside upper & lower trays (x=3..8, y=12..18)
    c.rect(3, 12, 8, 15, white[6])
    c.hline(3, 8, 12, cw[4])       # north paper stack edge
    c.hline(4, 7, 14, cw[3])       # micro line hint
    c.set(7, 13, red[3])           # vermilion hanko stamp!
    c.set(3, 13, yel[4])           # yellow urgent approval tab
    c.set(8, 14, blue[4])          # blue folder tab
    # Lower tier paper edges peeking between tiers (y=17..18)
    c.hline(3, 8, 17, cream[6])
    c.hline(3, 8, 18, white[4])

    # --- 4) Center: Widescreen Monitor Rear View (모니터 뒷면, x=10..21, y=6..19) ---
    # Brushed-aluminum trapezoidal stand base on desk (x=12..19, y=18..19) + shadow y=20
    c.hline(12, 20, 20, dw[1])
    c.hline(13, 18, 18, steel[5])
    c.hline(12, 19, 19, steel[3])
    c.set(12, 19, steel[5]); c.set(19, 19, kuro[2])

    # Main monitor rear housing (x=10..21, y=6..16)
    for y in range(6, 17):
        for x in range(10, 22):
            if y == 6 and x in (10, 21):
                continue  # crisp micro-beveled upper corners
            if y == 6:
                # Subtle cyan screen top glow + dark top rim
                c.set(x, y, glass[4] if 12 <= x <= 19 else kuro[1])
            elif y == 7:
                # Sunlit top bevel of charcoal monitor shell
                c.set(x, y, steel[4] if x < 16 else kuro[4])
            elif y == 16:
                c.set(x, y, kuro[0])
            elif x == 10:
                c.set(x, y, kuro[3] if y < 13 else kuro[2])
            elif x == 21:
                c.set(x, y, kuro[0])
            elif y == 9 and 12 <= x <= 19:
                # Recessed horizontal cooling vent louvres on monitor back
                c.set(x, y, kuro[0] if x % 2 == 0 else kuro[2])
            else:
                # Matte charcoal sculpted rear shell with top-left gradient
                c.set(x, y, kuro[3] if (x + y < 25) else (kuro[2] if x < 18 else kuro[1]))

    # Central VESA mount boss & telescoping aluminum stand spine (x=14..17, y=11..18)
    c.rect(14, 11, 17, 13, kuro[1])
    c.hline(14, 17, 11, steel[4])
    c.vline(15, 12, 18, steel[5])  # lit left edge of aluminum stand arm
    c.vline(16, 12, 18, steel[3])  # shaded right edge of stand arm
    # Neat power cord tucked into desktop grommet at (18, 17..18)
    c.set(17, 16, kuro[1]); c.set(18, 17, kuro[0]); c.set(18, 18, kuro[1])

    # --- 5) Right Side: Corporate IP Phone & Brass Kacho Plaque (전화, x=22..29, y=14..20) ---
    # Phone cast shadow
    c.hline(23, 29, 19, dw[1])
    c.vline(29, 15, 18, dw[1])
    # Sculpted dark business telephone seen from rear-3/4 (x=23..28, y=14..18)
    c.rect(23, 14, 28, 18, kuro[2])
    c.hline(23, 28, 14, kuro[4])   # handset resting across north cradle
    c.set(23, 14, steel[4])        # handset earpiece specular
    c.hline(23, 28, 15, kuro[1])   # cradle recess
    c.hline(24, 27, 16, kuro[3])   # sloped phone body back
    c.set(24, 16, glass[4])        # tiny status LED reflection
    c.vline(28, 14, 18, kuro[0])
    c.hline(23, 28, 18, kuro[0])
    # Coiled handset cord detail on left of phone (x=22, y=16..17)
    c.set(22, 16, kuro[2]); c.set(22, 17, kuro[0])

    # Executive brass-on-walnut nameplate facing south visitors (x=21..25, y=19..20)
    c.hline(21, 25, 19, dw[1])
    c.set(21, 20, yel[5]); c.set(22, 20, yel[4]); c.set(23, 20, yel[5]); c.set(24, 20, yel[3]); c.set(25, 20, dw[0])

    return c.save("jp-ogv2-in-of-boss-desk.png")


# =============================================================================
# 4. jp-ogv2-in-of-mailbox-wall.png (32x32, 2x2) - 4x4 Steel Lobby Mailbox Wall
# =============================================================================
def gen_mailbox_wall() -> Path:
    """4-column x 4-tier brushed steel corporate lobby mailbox bank (集合ポスト).
    3/4 top steel deck clearly visible (y=0..6), 16 recessed doors with mail slots,
    blank white acrylic nameplates (zero text), rotary combination dials, and grounded plinth.
    """
    c = Canvas(32, 32)
    steel, kuro = R["steel"], R["kuro"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]

    # Right & bottom grounded contact shadow (x=31, y=3..31 and y=31, x=1..31)
    for y in range(3, 32):
        c.shadow(31, y, inner=(y >= 6 and y <= 30))
    for x in range(1, 31):
        c.shadow(x, 31, inner=(2 <= x <= 29))

    # --- 1) 3/4 Brushed-Steel Cabinet Top Face (윗면이 보인다, y=0..6, x=0..30) ---
    for y in range(0, 7):
        for x in range(0, 31):
            if y == 0 and x in (0, 30):
                continue
            if y == 0:
                c.set(x, y, steel[1] if x < 18 else kuro[1])  # back wall-edge steel rim
            elif x == 0:
                c.set(x, y, steel[2] if y < 5 else steel[1])
            elif x == 30:
                c.set(x, y, kuro[1])
            elif y == 6:
                # Crisp bright front-top overhanging stainless steel lip
                if x < 12:
                    c.set(x, y, white[5])
                elif x < 22:
                    c.set(x, y, steel[6])
                else:
                    c.set(x, y, steel[5])
            elif y == 1:
                # Wall mounting flange groove along rear of top deck
                c.set(x, y, steel[3] if x < 16 else steel[2])
            else:
                # Brushed stainless top deck with diagonal specular sheen from top-left
                diag = x + y * 2
                if 7 <= diag <= 12 or 16 <= diag <= 18:
                    col = cw[5] if x < 18 else steel[6]
                elif diag < 20:
                    col = steel[5] if (x % 3 != 0) else cw[4]
                elif diag < 30:
                    col = steel[4]
                else:
                    col = steel[3]
                c.set(x, y, col)

    # --- 2) Main Steel Cabinet Frame & Dividers (y=7..30, x=0..30) ---
    # Fill structural frame background first
    c.rect(0, 7, 30, 30, steel[2])
    c.vline(0, 7, 30, kuro[1])      # outer left dark-steel outline
    c.vline(1, 7, 29, steel[5])     # sunlit left stainless frame stile
    c.vline(29, 7, 29, steel[3])    # shaded right stainless frame stile
    c.vline(30, 7, 30, kuro[0])     # outer right dark-steel outline

    # Vertical column dividers at x=8, 15, 22
    for vx in (8, 15, 22):
        c.vline(vx, 7, 29, steel[2] if vx < 20 else kuro[2])
    # Horizontal tier dividers at y=12, 18, 24
    for hy in (12, 18, 24):
        c.hline(1, 29, hy, kuro[2])
        c.set(1, hy, steel[4])

    # Heavy dark-steel bottom cabinet plinth at y=30
    c.hline(0, 30, 30, kuro[1])
    for mx in (2, 14, 16, 28):
        c.set(mx, 30, steel[3])

    # --- 3) 4 Columns x 4 Rows = 16 Individual Steel Mailboxes ---
    # Columns: (2..7), (9..14), (16..21), (23..28) -> each 6px wide
    # Rows:    (7..11), (13..17), (19..23), (25..29) -> each 5px tall
    col_starts = [2, 9, 16, 23]
    row_starts = [7, 13, 19, 25]

    for r_idx, ry in enumerate(row_starts):
        for c_idx, cx in enumerate(col_starts):
            # Global lighting bias across the 4x4 bank (top-left brighter, bottom-right deeper)
            lit = (r_idx + c_idx) <= 2
            shd = (r_idx + c_idx) >= 5

            # dy=0: Top mail-slot hood / under-overhang shadow on row 0
            if r_idx == 0:
                # Slight shadow cast by the y=6 cabinet top lip onto top of row 0
                c.hline(cx, cx + 5, ry, steel[3] if lit else steel[2])
            else:
                c.hline(cx, cx + 5, ry, cw[4] if lit else (steel[5] if not shd else steel[4]))
                c.set(cx + 5, ry, steel[3])

            # dy=1: Recessed dark mail slot (투입구 줄, dx=1..4) with hinged flap rim
            c.set(cx, ry + 1, steel[5] if lit else steel[4])
            c.hline(cx + 1, cx + 4, ry + 1, kuro[0])
            c.set(cx + 5, ry + 1, steel[3] if not shd else steel[2])
            # Subtle 1px peeking mail corner in 2 boxes for lived-in corporate realism
            if (r_idx, c_idx) == (1, 0):
                c.set(cx + 2, ry + 1, white[6])
                c.set(cx + 3, ry + 1, cream[5])
            elif (r_idx, c_idx) == (2, 2):
                c.set(cx + 3, ry + 1, cream[5])

            # dy=2: Brushed enamel-steel door face below slot
            door_hi = cw[3] if lit else (steel[5] if not shd else steel[4])
            door_mid = steel[4] if not shd else steel[3]
            c.set(cx, ry + 2, door_hi)
            c.set(cx + 1, ry + 2, door_hi)
            c.set(cx + 2, ry + 2, door_mid)
            c.set(cx + 3, ry + 2, door_mid)
            c.set(cx + 4, ry + 2, door_mid)
            c.set(cx + 5, ry + 2, steel[3] if not shd else steel[2])

            # dy=3: Blank acrylic nameplate (빈 이름표, dx=1..3, NO text) + rotary dial lock (dx=4)
            c.set(cx, ry + 3, steel[4] if not shd else steel[3])
            # Crisp blank white/ivory label strip
            c.set(cx + 1, ry + 3, white[6] if not shd else white[5])
            c.set(cx + 2, ry + 3, white[5] if not shd else cw[4])
            c.set(cx + 3, ry + 3, cw[4] if not shd else cw[3])
            # Tiny round black-and-chrome dial lock on right of nameplate
            c.set(cx + 4, ry + 3, kuro[1])
            c.set(cx + 5, ry + 3, steel[2])

            # dy=4: Bottom door bevel & finger-pull lip
            c.hline(cx, cx + 5, ry + 4, steel[3] if lit else steel[2])
            c.set(cx, ry + 4, steel[4] if lit else steel[3])
            c.set(cx + 4, ry + 4, steel[5] if not shd else steel[4])  # chrome lock rim glint

    return c.save("jp-ogv2-in-of-mailbox-wall.png")


# =============================================================================
# 5. jp-ogv2-in-of-window-blind.png (32x32, 2x2) - Aluminum Window w/ Blinds
# =============================================================================
def gen_window_blind() -> Path:
    """2-tile wall-mounted aluminum frame office window (y=1..28, x=0..31).
    White horizontal Venetian blinds pulled 2/3 down (y=3..18), bright daytime sky
    with soft clouds & glass reflections visible in lower 1/3 (y=19..24),
    protruding 3/4 anodized aluminum windowsill (y=25..27) + subtle wall shadow (y=28).
    """
    c = Canvas(32, 32)
    steel, kuro = R["steel"], R["kuro"]
    white, cw = R["white"], R["coolwhite"]
    glass, blue, tile = R["glass"], R["blue"], R["tile"]

    # Subtle flush wall shadow directly beneath protruding windowsill (y=28)
    for x in range(1, 32):
        c.shadow(x, 28, inner=(2 <= x <= 29))

    # --- 1) Outer Anodized Aluminum Frame & Central Mullion (x=0..31, y=1..27) ---
    # Top frame header (y=1..2)
    c.hline(0, 31, 1, steel[1])
    for x in range(1, 31):
        c.set(x, 2, cw[5] if x < 16 else steel[5])
    c.set(0, 2, steel[2]); c.set(31, 2, kuro[1])

    # Left casing (x=0..1), Right casing (x=30..31), Center Mullion (x=15..16) for y=3..25
    for y in range(3, 26):
        c.set(0, y, steel[1])
        c.set(1, y, steel[5] if y < 18 else steel[4])
        # Center aluminum mullion bar separating the 2 panes
        c.set(15, y, steel[5] if y < 16 else steel[4])
        c.set(16, y, steel[2])
        # Right casing
        c.set(30, y, steel[4] if y < 14 else steel[3])
        c.set(31, y, kuro[1])

    # --- 2) Two Window Bays: Left (x=2..14) and Right (x=17..29), y=3..24 ---
    for bay_idx, (bx0, bx1) in enumerate([(2, 14), (17, 29)]):
        # A) Blind Headrail Valance (y=3..4)
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                c.set(x, 3, cw[2]); c.set(x, 4, cw[3])
            else:
                c.set(x, 3, white[5] if bay_idx == 0 else cw[5])
                c.set(x, 4, cw[3])

        # B) Upper 2/3 Pulled-Down White Horizontal Venetian Blinds (y=5..17, 13px)
        # 6 crisp horizontal louvered slats (2px per slat) + bottom weighted rail at y=18
        ladder_xs = (bx0 + 2, bx1 - 2)
        for y in range(5, 18):
            is_slat_lit = (y % 2 == 1)  # odd y = sunlit angled slat face, even y = louver shadow crease
            for x in range(bx0, bx1 + 1):
                if x == bx0:
                    # Inner left window jamb cast shadow onto blind edge
                    c.set(x, y, cw[2] if is_slat_lit else cw[1])
                    continue
                if is_slat_lit:
                    # Bright crisp white slat catching daylight
                    if x in ladder_xs:
                        col = white[6]  # woven vertical ladder tape highlight
                    elif bay_idx == 0 and x < bx0 + 8:
                        col = white[6]
                    elif bay_idx == 1 and x > bx0 + 8:
                        col = cw[5]
                    else:
                        col = white[5]
                else:
                    # Cool blue-gray louver shadow underside between slats
                    if x in ladder_xs:
                        col = cw[3]     # vertical ladder string crossing shadow
                    elif bay_idx == 1 and x > bx0 + 7:
                        col = cw[1]
                    else:
                        col = cw[2]
                c.set(x, y, col)

        # Weighted bottom blind bar at y=18
        for x in range(bx0, bx1 + 1):
            c.set(x, 18, cw[4] if x > bx0 else cw[2])

        # C) Lower 1/3 Clear Daytime Sky View Below Blinds (y=19..24, 6px)
        for y in range(19, 25):
            for x in range(bx0, bx1 + 1):
                # Recessed inner left jamb shadow at x=bx0, sunlit inner right jamb at x=bx1
                if x == bx0:
                    c.set(x, y, tile[2] if y == 19 else tile[3])
                    continue
                if y == 19:
                    # Crisp cast shadow of blind bottom rail onto glass/sky
                    c.set(x, y, blue[2] if x < bx0 + 5 else blue[3])
                elif y == 20:
                    c.set(x, y, blue[4])
                elif y == 21:
                    c.set(x, y, blue[5])
                elif y == 22:
                    c.set(x, y, glass[5] if (x + bay_idx) % 4 != 0 else blue[5])
                elif y == 23:
                    c.set(x, y, glass[6])
                else:
                    # Horizon haze + faint pale-blue distant Tokyo skyline blocks
                    is_skyline = (x in (bx0 + 2, bx0 + 3, bx0 + 7, bx0 + 8, bx0 + 9))
                    c.set(x, y, tile[5] if is_skyline else cw[5])

        # Soft sunlit cloud wisps in sky (y=21..22)
        if bay_idx == 0:
            c.hline(bx0 + 3, bx0 + 6, 21, white[6])
            c.hline(bx0 + 2, bx0 + 7, 22, cw[5])
        else:
            c.hline(bx0 + 5, bx0 + 9, 21, white[6])
            c.hline(bx0 + 4, bx0 + 10, 22, cw[5])

        # Diagonal specular window-glass reflection streak across sky pane
        gx = bx0 + 9 if bay_idx == 0 else bx0 + 3
        c.set(gx + 1, 20, glass[6])
        c.set(gx, 21, white[6])
        c.set(gx - 1, 22, glass[6])

        # Delicate blind pull cord & clear tilt wand hanging on right side of each bay (x=bx1-1)
        wand_x = bx1 - 1
        for wy in range(5, 21):
            if wy % 2 == 0:
                c.set(wand_x, wy, cw[4] if wy < 18 else glass[6])
        c.set(wand_x, 21, white[6])  # tiny white cord tassel drop against blue sky!

    # Inner aluminum bottom sash rail + silver crescent window lock at y=25
    c.hline(1, 30, 25, steel[3])
    c.set(8, 25, steel[6])   # left sash lock latch
    c.set(23, 25, steel[6])  # right sash lock latch

    # --- 3) Protruding 3/4 Anodized Aluminum Windowsill Ledge (y=26..27, x=0..31) ---
    # y=26: Bright sunlit horizontal top surface of interior sill
    for x in range(0, 32):
        if x == 0:
            c.set(x, 26, steel[2])
        elif x == 31:
            c.set(x, 26, kuro[1])
        elif x < 14:
            c.set(x, 26, white[5] if x % 5 != 0 else cw[5])
        elif x < 24:
            c.set(x, 26, steel[6])
        else:
            c.set(x, 26, steel[5])

    # y=27: Shaded front vertical lip of aluminum windowsill
    c.hline(0, 31, 27, steel[2])
    c.set(0, 27, kuro[1]); c.set(31, 27, kuro[0])
    c.hline(2, 14, 27, steel[3])

    return c.save("jp-ogv2-in-of-window-blind.png")


# =============================================================================
# 6. jp-ogv2-in-of-stairwell-down.png (32x48, 2x3) - Emergency Stairwell Down
# =============================================================================
def gen_stairwell_down() -> Path:
    """2x2 concrete stairwell opening in upper floor (y=7..45, x=0..31):
    - Row 0 (y=0..15, overhang '..'): North tubular steel guardrail rising above floor opening,
      with transparent gaps between vertical balusters.
    - Row 1 (y=16..31, blocked 'XX'): Concrete opening curb + descending concrete steps
      dropping into deep shadow under the north floor beam + west/east steel guardrails.
    - Row 2 (y=32..47, walkable '..'): Open south entrance with yellow tactile safety strip,
      first descending concrete treads, and bolted south steel railing newel posts.
    """
    c = Canvas(32, 48)
    conc, pav, asp = R["concrete"], R["pavement"], R["asphalt"]
    steel, kuro = R["steel"], R["kuro"]
    cw = R["coolwhite"]
    yel, org = R["yellow"], R["orange"]

    # Right & south threshold grounded contact shadows
    for y in range(18, 45):
        c.shadow(31, y, inner=(y < 43))
    for x in range(2, 30):
        c.shadow(x, 45, inner=(4 <= x <= 27))

    # --- 1) Poured-Concrete Floor Slab Curb (북·동·서 콘크리트 턱, y=16..44, x=1..30) ---
    # North concrete curb (y=16..19, x=1..30)
    c.hline(1, 30, 16, pav[1])
    for x in range(1, 31):
        if x == 1:
            c.set(x, 17, conc[4]); c.set(x, 18, conc[3]); c.set(x, 19, pav[1])
        elif x == 30:
            c.set(x, 17, pav[1]); c.set(x, 18, pav[0]); c.set(x, 19, pav[0])
        else:
            # Sunlit top concrete coping at y=17..18 + inner slab thickness at y=19
            c.set(x, 17, conc[5] if x < 18 else conc[4])
            c.set(x, 18, conc[4] if (x % 6 != 0) else conc[3])
            c.set(x, 19, pav[0])  # sharp north slab soffit lip above dark abyss

    # West concrete curb (x=1..4, y=19..43) & East concrete curb (x=27..30, y=19..43)
    for y in range(19, 44):
        joint = (y in (26, 34))
        # West curb
        c.set(1, y, pav[1])
        c.set(2, y, conc[3] if joint else (conc[5] if y < 32 else conc[4]))
        c.set(3, y, conc[2] if joint else conc[4])
        c.set(4, y, pav[1])  # inner west shaft edge
        # East curb
        c.set(27, y, pav[2] if y > 32 else pav[1])  # inner east shaft edge
        c.set(28, y, conc[2] if joint else conc[4])
        c.set(29, y, conc[2] if joint else conc[3])
        c.set(30, y, pav[0])

    # --- 2) Inner Concrete Cheek Walls & Northward-Descending Treads (x=5..26, y=20..41) ---
    # Deep stairwell abyss at north under the floor slab (y=20..22, x=5..26)
    for y in range(20, 23):
        for x in range(5, 27):
            if y == 20:
                c.set(x, y, kuro[0])
            elif y == 21:
                c.set(x, y, kuro[0] if x < 23 else asp[0])
            else:
                c.set(x, y, asp[0] if x > 9 else kuro[0])

    # 6 Concrete Steps stepping DOWN from south (y=41) toward north (y=23):
    # Each step has a bright/grooved north nosing edge + horizontal tread behind it,
    # getting progressively darker as it descends northward!
    steps = [
        # (y_nosing, y_back, nosing_col, tread_col, tread_alt, shd_col, west_shd_w)
        (23, 25, asp[2],  asp[1],  asp[1],  kuro[0], 6),  # Step 6 (deepest visible)
        (26, 28, pav[2],  asp[2],  asp[1],  asp[0],  5),  # Step 5
        (29, 31, pav[3],  pav[2],  asp[3],  asp[1],  4),  # Step 4
        (32, 34, conc[3], pav[3],  pav[2],  pav[1],  3),  # Step 3 (walkable/blocked seam)
        (35, 37, conc[4], conc[3], pav[4],  pav[2],  2),  # Step 2 (walkable Row 2)
        (38, 41, conc[5], conc[4], conc[3], pav[2],  1),  # Step 1 (top walkable step)
    ]

    for y_nose, y_back, nose_c, tr_c, tr_alt, shd_c, w_shd in steps:
        for y in range(y_nose, y_back + 1):
            for x in range(5, 27):
                # Inner concrete cheek walls (x=5 west shaded wall, x=26 east lit wall)
                if x == 5:
                    c.set(x, y, kuro[0] if y < 29 else asp[1])
                    continue
                if x == 26:
                    c.set(x, y, pav[1] if y < 28 else (conc[3] if y < 35 else conc[4]))
                    continue

                in_west_shadow = (x < 6 + w_shd)
                if y == y_nose:
                    # Crisp grooved anti-slip stair nosing along the drop-off edge
                    if in_west_shadow:
                        c.set(x, y, shd_c)
                    else:
                        # Subtle metal/grooved anti-slip teeth rhythm on nosing
                        c.set(x, y, nose_c if (x % 2 == 0) else tr_c)
                elif y == y_back and y_nose >= 26:
                    # Subtle shadow crease at base of upper step's drop-off
                    c.set(x, y, shd_c if in_west_shadow else tr_alt)
                else:
                    # Textured poured-concrete tread surface
                    speckle = ((x * 3 + y * 5) % 9 == 0)
                    if in_west_shadow:
                        c.set(x, y, shd_c)
                    else:
                        c.set(x, y, tr_alt if speckle else tr_c)

    # Diagonal wall-mounted tubular steel handrail descending along east inner wall (x=25..26, y=24..40)
    for hy in range(24, 41):
        rail_x = 25 if hy < 34 else 26
        if hy < 27:
            c.set(rail_x, hy, steel[2])
        elif hy < 33:
            c.set(rail_x, hy, steel[4])
        else:
            c.set(rail_x, hy, steel[5])

    # --- 3) Open South Landing Threshold & Yellow Tactile Warning Strip (y=42..44, x=3..28) ---
    # Concrete threshold flush with landing floor (open on south!)
    for x in range(3, 29):
        c.set(x, 42, conc[5] if x < 20 else conc[4])
        c.set(x, 43, conc[4] if x < 20 else conc[3])
        c.set(x, 44, pav[2])

    # Japanese tactile safety warning tiles (点字ブロック, x=6..25, y=42..43) before step-down!
    for x in range(6, 26):
        if x == 15 or x == 16:
            # Subtle tile seam between the two 16px floor columns
            c.set(x, 42, yel[2]); c.set(x, 43, org[1])
        else:
            c.set(x, 42, yel[5] if (x % 2 == 0) else yel[3])
            c.set(x, 43, yel[4] if (x % 2 == 1) else org[2])

    # --- 4) North, West & East Tubular Steel Safety Guardrails (북·동·서 철 난간, y=7..44) ---
    # A) North Railing rising into overhang tile (y=7..16, x=1..30)
    # Top tubular pipe rail (y=7..9: dark top outline, specular highlight, shaded underside)
    c.hline(1, 30, 7, kuro[1])
    for x in range(1, 31):
        c.set(x, 8, cw[5] if x < 18 else steel[5])
    c.set(1, 8, steel[4]); c.set(30, 8, kuro[2])
    c.hline(2, 29, 9, kuro[2])

    # Horizontal mid-rail at y=12..13 (leaving 2px transparent gaps at y=10..11 and y=14..15!)
    c.hline(2, 29, 12, steel[4])
    c.hline(2, 29, 13, kuro[2])

    # Corner newel posts (x=1..2 and x=29..30, y=7..17)
    for py in range(7, 18):
        c.set(1, py, kuro[1]); c.set(2, py, steel[5] if py > 7 else kuro[1])
        c.set(29, py, steel[4] if py > 7 else kuro[1]); c.set(30, py, kuro[0])

    # 6 Vertical steel balusters across north rail (x=6, 10, 14, 17, 21, 25, y=9..16)
    for bx in (6, 10, 14, 17, 21, 25):
        for py in range(9, 17):
            c.set(bx, py, steel[5] if bx < 18 else steel[4])
            c.set(bx + 1, py, kuro[1])
        # Bolted steel post shoe on north concrete curb at y=17
        c.set(bx, 17, steel[3]); c.set(bx + 1, 17, kuro[2])

    # B) West & East Side Guardrails running north-south (x=1..2 and x=29..30, y=17..41)
    for py in range(17, 42):
        # West top pipe rail in 3/4 view
        c.set(1, py, kuro[1])
        c.set(2, py, cw[4] if (py % 6 != 0) else steel[5])
        if py in (22, 28, 34):
            # Side stanchion post bracket bolted into west curb
            c.set(3, py, steel[3]); c.set(3, py + 1, kuro[1])

        # East top pipe rail in 3/4 view
        c.set(29, py, steel[5] if (py % 6 != 0) else steel[4])
        c.set(30, py, kuro[0])
        if py in (22, 28, 34):
            c.set(28, py, steel[3]); c.set(28, py + 1, kuro[1])

    # C) Sturdy South End-Posts (Newels) flanking the Open South Entrance (y=39..44)
    # West south newel post + steel baseplate (x=1..3, y=39..44)
    c.rect(1, 39, 3, 44, kuro[1])
    c.set(2, 39, cw[5])         # polished stainless end-cap!
    c.vline(2, 40, 43, steel[5])
    c.hline(1, 3, 43, steel[4])  # bolted steel base flange

    # East south newel post + steel baseplate (x=28..30, y=39..44)
    c.rect(28, 39, 30, 44, kuro[0])
    c.set(29, 39, cw[5])        # polished stainless end-cap!
    c.vline(29, 40, 43, steel[4])
    c.hline(28, 30, 43, steel[3])

    return c.save("jp-ogv2-in-of-stairwell-down.png")


def main() -> None:
    generators = [
        gen_boss_desk_e,
        gen_boss_desk_w,
        gen_boss_desk,
        gen_mailbox_wall,
        gen_window_blind,
        gen_stairwell_down,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.name} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
