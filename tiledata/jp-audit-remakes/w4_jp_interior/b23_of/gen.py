#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 23 (`b23_of`).

Generates 6 Gold-standard 3/4 top-down RPG corporate office interior objects (`16x32`, `1x2`):
  1. jp-ogv2-in-of-desk-n.png          (16x32, 1x2) - Island office desk (north row, monitor rear at south)
  2. jp-ogv2-in-of-desk-s.png          (16x32, 1x2) - Island office desk (south row, sky-blue screen at north)
  3. jp-ogv2-in-of-desk-w.png          (16x32, 1x2) - Island office desk (west seat, side monitor at east)
  4. jp-ogv2-in-of-directory.png       (16x32, 1x2) - Corporate floor directory board (navy + 6 color rows, no text)
  5. jp-ogv2-in-of-elevator-button.png (16x32, 1x2) - Stainless elevator call panel (lit amber top, unlit bottom)
  6. jp-ogv2-in-of-partition.png       (16x32, 1x2) - Modular blue-grey fabric office partition (aluminum cap & feet)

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


def paint_melamine_top(c: Canvas, y0: int, y1: int) -> None:
    """Paint 16px-wide modular cool light-gray (`연회색`) melamine desktop (x=0..15, y=y0..y1)."""
    cw, white, steel, kaw = R["coolwhite"], R["white"], R["steel"], R["kawara"]
    # Back dark slate outline
    for x in range(16):
        c.set(x, y0, kaw[2] if x < 9 else kaw[1])
    # Cool light-gray melamine top surface with subtle top-left sheen & modular side bevels
    for y in range(y0 + 1, y1):
        for x in range(16):
            if x == 0:
                c.set(x, y, cw[3] if y == y0 + 1 else cw[2])
            elif x == 15:
                c.set(x, y, cw[1])
            else:
                d = (x - 1) + (y - y0)
                if d <= 5:
                    col = cw[5] if (x + y) % 3 == 0 else cw[4]
                elif d <= 12:
                    col = cw[4] if (x * 2 + y) % 4 != 0 else cw[3]
                else:
                    col = cw[3] if (x + y) % 3 != 0 else cw[2]
                c.set(x, y, col)
    # Crisp sunlit front bullnose melamine lip at y1
    for x in range(16):
        if x == 0:
            c.set(x, y1, cw[4])
        elif x == 15:
            c.set(x, y1, cw[2])
        elif x <= 8:
            c.set(x, y1, white[6])
        else:
            c.set(x, y1, cw[5])


# =============================================================================
# 1. jp-ogv2-in-of-desk-n.png (16x32, 1x2) - Island Office Desk (North Row)
# =============================================================================
def gen_desk_n() -> Path:
    c = Canvas(16, 32)
    cw, white, steel = R["coolwhite"], R["white"], R["steel"]
    kuro, kaw, glass = R["kuro"], R["kawara"], R["glass"]
    teal, dw = R["teal"], R["darkwood"]

    # Ground contact shadow along y=31 (full modular width)
    for x in range(16):
        c.shadow(x, 31, inner=(1 <= x <= 14))

    # --- 3/4 Cool-Gray Melamine Desktop (y=12..26) ---
    paint_melamine_top(c, 12, 26)

    # --- North-Side Keyboard, Mouse & Mug (facing NORTH worker at y=13..17) ---
    # Dark-slate framed keyboard (x=3..10, y=13..16): spacebar at y=13 facing NORTH user!
    c.rect(3, 13, 10, 16, steel[1])
    # y=13: bottom modifier row + bright spacebar facing north worker
    c.set(3, 13, steel[2])
    c.set(4, 13, cw[4])
    c.hline(5, 8, 13, white[6])  # spacebar facing north!
    c.set(9, 13, cw[4])
    c.set(10, 13, steel[2])
    # y=14..15: staggered crisp keycap rows inside dark keybed
    for kx in range(4, 10):
        c.set(kx, 14, white[6] if kx % 2 == 0 else cw[4])
        c.set(kx, 15, cw[5] if kx % 2 == 1 else cw[3])
    # Subtle cyan monitor screen-light bounce on south bezel of keyboard (y=16)
    c.hline(5, 8, 16, glass[5])

    # Dark mousepad (x=11..14, y=14..16) + wireless mouse (x=12..13, y=14..15)
    c.rect(11, 14, 14, 16, kaw[1])
    c.set(12, 14, white[6]); c.set(13, 14, cw[4])
    c.set(12, 15, cw[5]);    c.set(13, 15, steel[4])

    # Ceramic coffee mug on north-west corner (x=1..2, y=14..16)
    c.set(1, 14, white[6]); c.set(2, 14, dw[2])   # dark coffee rim
    c.set(1, 15, teal[4]);  c.set(2, 15, teal[2])
    c.set(1, 16, cw[2]);    c.set(2, 16, cw[2])   # subtle mug shadow

    # --- Monitor Rear Housing Standing at SOUTH Edge (x=2..13, y=17..26, facing NORTH) ---
    # Clamped / mounted right at the south edge (y=26) so it backs directly against desk-s!
    c.vline(14, 19, 25, cw[1])  # subtle desktop shadow right of monitor

    # Monitor outer silhouette (x=2..13, y=17..25)
    c.hline(3, 12, 17, kuro[2])
    c.hline(3, 8, 17, kuro[5])   # top-left bevel catchlight
    c.set(2, 18, kuro[3]); c.set(13, 18, kuro[0])
    c.vline(2, 18, 24, kuro[2])
    c.vline(13, 18, 24, kuro[0])
    c.hline(2, 13, 25, kuro[0])

    # Sculpted curved matte-charcoal rear shell (x=3..12, y=18..24)
    for y in range(18, 25):
        for x in range(3, 13):
            if y == 18:
                col = kuro[4] if x < 9 else kuro[3]
            elif y == 24:
                col = kuro[1] if x > 8 else kuro[2]
            elif x <= 5 and y <= 20:
                col = kuro[4]
            elif x >= 10 or y >= 22:
                col = kuro[2]
            else:
                col = kuro[3]
            c.set(x, y, col)

    # Recessed thermal vent louvers across upper rear housing (y=19)
    for vx in (4, 5, 10, 11):
        c.set(vx, 19, kuro[1])

    # Brushed aluminum VESA hub (x=6..9, y=20..21) & south-edge clamp stand (x=7..8, y=21..26)
    c.rect(6, 20, 9, 21, steel[4])
    c.set(6, 20, steel[6]); c.set(7, 20, steel[5]); c.set(9, 21, steel[2])
    for y in range(21, 26):
        c.set(7, y, white[6] if y == 21 else steel[6])
        c.set(8, y, steel[4] if y < 24 else steel[3])
    # South-edge aluminum clamp base sitting right on the south island seam (x=5..10, y=26)
    c.hline(5, 10, 26, steel[5])
    c.set(5, 26, white[6]); c.set(10, 26, steel[3])
    # Neat power cable routed into south grommet (x=10..11, y=24..26)
    c.set(9, 24, kuro[1]); c.set(11, 26, kuro[1])

    # --- South Island Spine & Steel Modesty Panel (y=27..30, x=0..15) ---
    c.hline(0, 15, 27, kuro[1])  # crisp overhang shadow seam
    for y in range(28, 30):
        for x in range(16):
            if x == 0:
                c.set(x, y, steel[4])
            elif x == 15:
                c.set(x, y, steel[2])
            elif x in (1, 14):
                c.set(x, y, kaw[3])
            else:
                c.set(x, y, kaw[4] if y == 28 and x < 11 else kaw[3])
    c.hline(4, 11, 29, kaw[2])
    c.hline(0, 15, 30, kuro[1])
    c.set(0, 30, steel[2]); c.set(15, 30, kuro[0])

    return c.save("jp-ogv2-in-of-desk-n.png")


# =============================================================================
# 2. jp-ogv2-in-of-desk-s.png (16x32, 1x2) - Island Office Desk (South Row)
# =============================================================================
def gen_desk_s() -> Path:
    c = Canvas(16, 32)
    cw, white, steel = R["coolwhite"], R["white"], R["steel"]
    kuro, kaw, glass = R["kuro"], R["kawara"], R["glass"]
    blue, navy, teal = R["blue"], R["navy"], R["teal"]
    yel, org, grn = R["yellow"], R["orange"], R["green"]

    # Ground contact shadow along y=31
    for x in range(16):
        c.shadow(x, 31, inner=(1 <= x <= 14 and (x <= 2 or x >= 9)))

    # --- 3/4 Cool-Gray Melamine Desktop (y=17..24) ---
    paint_melamine_top(c, 17, 24)

    # --- North-Edge Widescreen Monitor Facing SOUTH (x=1..14, y=6..18) ---
    c.hline(2, 13, 6, kuro[2])
    c.hline(2, 7, 6, kuro[4])   # top-left catchlight on bezel
    c.set(1, 6, kuro[3]); c.set(14, 6, kuro[1])
    c.vline(1, 7, 15, kuro[2])
    c.vline(14, 7, 15, kuro[0])
    c.hline(1, 14, 15, kuro[1])
    c.set(7, 15, steel[5]); c.set(8, 15, steel[4])  # brand badge
    c.set(13, 15, grn[4])                           # green power LED
    c.hline(2, 13, 16, kuro[0])

    # Glowing Sky-Blue LCD Screen (x=2..13, y=7..14)
    for y in range(7, 14):
        for x in range(2, 14):
            if y == 7:
                col = blue[3] if x < 10 else blue[2]
            elif x + y <= 13:
                col = glass[6] if (x + y) == 11 else glass[5]
            elif x + y <= 18:
                col = glass[4] if y < 11 else blue[4]
            else:
                col = blue[3]
            c.set(x, y, col)
    c.set(12, 7, glass[6])

    # Crisp white spreadsheet/chart window on left of screen (x=3..8, y=8..12)
    c.hline(3, 8, 8, blue[4]); c.set(3, 8, glass[6])
    c.rect(3, 9, 8, 12, white[6])
    c.vline(8, 9, 12, cw[4]); c.hline(3, 8, 12, cw[4])
    c.set(4, 11, blue[4])
    c.set(5, 10, teal[4]); c.set(5, 11, teal[3])
    c.set(6, 11, org[4])
    c.set(7, 9, blue[3]); c.set(7, 10, blue[4]); c.set(7, 11, blue[3])

    # Secondary light-cyan floating widget on right of screen (x=10..12, y=9..11)
    c.hline(10, 12, 9, glass[6])
    c.hline(10, 11, 10, cw[5])
    c.hline(10, 12, 11, glass[5])

    # Dark navy OS taskbar at y=14 (x=2..13)
    c.hline(2, 13, 14, navy[1])
    c.set(2, 14, teal[4]); c.set(4, 14, glass[6]); c.set(6, 14, blue[4])

    # Brushed Aluminum Stand Neck & Base (x=5..10, y=16..18)
    c.set(7, 16, steel[6]); c.set(8, 16, steel[4])
    c.set(7, 17, steel[6]); c.set(8, 17, steel[3])
    c.hline(5, 10, 18, steel[5])
    c.set(5, 18, white[6]); c.set(10, 18, steel[3])
    c.hline(6, 10, 19, cw[1])  # stand shadow

    # --- Desktop Accessories: Sticky Note, Dark-Framed Keyboard & Mouse (y=18..23) ---
    # Yellow sticky note & pen on left (x=1..2, y=18..20)
    c.set(1, 18, yel[5]); c.set(2, 18, yel[4])
    c.set(1, 19, yel[4]); c.set(2, 19, yel[3])
    c.set(1, 21, blue[2]); c.set(2, 22, blue[3])

    # Crisp dark-bezel tenkeyless keyboard facing south user (x=3..10, y=20..23)
    c.rect(3, 20, 10, 23, steel[1])
    for kx in range(4, 10):
        c.set(kx, 20, cw[4] if kx % 2 == 0 else white[5])
        c.set(kx, 21, white[6] if kx % 2 == 1 else cw[4])
    c.set(4, 22, cw[4])
    c.hline(5, 8, 22, white[6])  # bright spacebar facing south user!
    c.set(9, 22, cw[4])

    # Dark slate mousepad & wireless mouse on right (x=11..14, y=20..22)
    c.rect(11, 20, 14, 22, kaw[1])
    c.set(12, 20, white[6]); c.set(13, 20, cw[4])
    c.set(12, 21, cw[5]);    c.set(13, 21, steel[4])

    # --- Under-Desk Front Structure: Left Kneehole + Right 2-Drawer Pedestal (y=25..30) ---
    c.hline(0, 15, 25, kuro[1])

    # Left brushed-steel desk leg (x=0..1, y=26..30)
    for y in range(26, 30):
        c.set(0, y, steel[5] if y < 28 else steel[4])
        c.set(1, y, steel[2])
    c.set(0, 30, kuro[2]); c.set(1, 30, kuro[1])

    # Deep recessed kneehole legroom cavity (x=2..8, y=26..30)
    for y in range(26, 31):
        for x in range(2, 9):
            if y == 26:
                col = kuro[0]
            elif y == 27:
                col = kaw[0]
            elif y <= 29:
                col = kaw[1] if x > 3 else kaw[0]
            else:
                col = R["ink"][0]
            c.set(x, y, col)

    # Right 2-Drawer Steel Pedestal Cabinet (`아래 서랍`, x=9..15, y=26..30)
    c.vline(9, 26, 30, steel[3])
    c.vline(15, 26, 30, steel[1])
    c.hline(10, 14, 26, cw[4])
    c.set(11, 26, white[6]); c.set(12, 26, white[6])  # top drawer chrome pull
    c.set(14, 26, kuro[2])                             # lock cylinder
    c.hline(10, 14, 27, steel[2])
    c.hline(10, 14, 28, cw[4])
    c.set(11, 28, white[6]); c.set(12, 28, white[6]); c.set(13, 28, cw[5])
    c.hline(10, 14, 29, cw[3])
    c.set(13, 29, steel[4]); c.set(14, 29, steel[4])
    c.hline(9, 15, 30, kuro[1])
    c.set(15, 30, kuro[0])

    return c.save("jp-ogv2-in-of-desk-s.png")


# =============================================================================
# 3. jp-ogv2-in-of-desk-w.png (16x32, 1x2) - Island Office Desk (West Seat)
# =============================================================================
def gen_desk_w() -> Path:
    c = Canvas(16, 32)
    cw, white, steel = R["coolwhite"], R["white"], R["steel"]
    kuro, kaw, glass = R["kuro"], R["kawara"], R["glass"]
    blue, navy, teal = R["blue"], R["navy"], R["teal"]
    yel, pnk = R["yellow"], R["pink"]

    # Ground contact shadow along y=31
    for x in range(16):
        c.shadow(x, 31, inner=(1 <= x <= 14))

    # --- 3/4 Cool-Gray Melamine Desktop (y=17..24) ---
    paint_melamine_top(c, 17, 24)

    # --- Westward Screen Light Glow Spilled onto East Desktop (x=8..10, y=18..22) ---
    for y in range(18, 23):
        c.set(9, y, glass[6])
        if 19 <= y <= 21:
            c.set(8, y, glass[5])

    # --- East-Edge Monitor in 3/4 Side Profile Facing WEST (x=9..15, y=7..22) ---
    # Angled 3/4 top bezel (tapered at y=7 so angled west-facing screen reads immediately!)
    c.hline(11, 14, 7, kuro[4])
    c.set(15, 7, kuro[2])
    c.set(10, 8, kuro[4]); c.set(9, 8, kuro[2])
    c.vline(9, 9, 19, kuro[2])    # thin front-west bezel edge
    c.hline(9, 14, 20, kuro[1])

    # Foreshortened Sky-Blue LCD Screen Face (x=10..12, y=8..19, facing WEST!)
    for y in range(8, 20):
        for x in range(10, 13):
            if y == 8 and x == 10:
                continue
            if y == 8:
                col = blue[3]
            elif y == 19:
                col = navy[2]
            elif y in (10, 11, 14) and x in (10, 11):
                col = white[6]
            elif y == 12 and x == 11:
                col = teal[4]
            elif x == 10:
                col = glass[6] if y < 14 else glass[5]
            elif x == 11:
                col = glass[5] if y < 15 else blue[4]
            else:
                col = blue[4] if y < 15 else blue[3]
            c.set(x, y, col)

    # Monitor Dark Rear Shell & Aluminum Stand at East Seam (x=13..15, y=8..22)
    for y in range(8, 20):
        c.set(13, y, kuro[3] if y < 13 else kuro[2])
        c.set(14, y, kuro[2] if y < 13 else steel[5])
        c.set(15, y, kuro[1] if y < 13 else steel[3])  # flush east back meets desk-e!
    c.set(13, 10, kuro[1]); c.set(13, 12, kuro[1])
    # Aluminum stand foot on east desktop (x=11..15, y=21..22)
    c.hline(11, 15, 21, steel[5])
    c.set(11, 21, white[6]); c.set(15, 21, steel[3])
    c.hline(11, 15, 22, steel[3])
    c.hline(11, 14, 23, cw[1])

    # --- West-Side Rotated Keyboard, Memo Pad & Sticky Notes (`서쪽에 키보드·메모`) ---
    # Crisp dark-bezel rotated keyboard (x=4..7, y=18..23) facing west-seated user!
    c.rect(4, 18, 7, 23, steel[1])
    # x=4..5: bright spacebar & home column facing west user; x=6: alpha/fn column
    c.vline(4, 19, 21, white[6])  # vertical spacebar on west side!
    c.set(4, 22, cw[4])
    for ky in range(19, 23):
        c.set(5, ky, white[6] if ky % 2 == 1 else cw[4])
        c.set(6, ky, cw[5] if ky % 2 == 0 else cw[3])

    # Crisp white memo sheet + blue pen + yellow sticky note on west edge (x=1..3, y=18..23)
    c.rect(1, 18, 2, 20, white[6])
    c.set(1, 18, blue[4])          # memo header stripe
    c.set(2, 19, cw[3])            # ruled note text hint
    c.set(3, 19, blue[2]); c.set(3, 20, blue[3])  # ballpoint pen
    c.set(1, 22, yel[5]);  c.set(2, 22, yel[4])   # yellow sticky note
    c.set(7, 18, pnk[4])                          # pink tab note

    # --- South Side Panel & West Pedestal Drawer (x=0..15, y=25..30) ---
    c.hline(0, 15, 25, kuro[1])

    # Left/West 2-drawer pedestal face (x=0..7, y=26..30)
    c.vline(0, 26, 30, steel[4])
    c.vline(7, 26, 30, steel[3])
    c.hline(1, 6, 26, cw[4])
    c.set(3, 26, white[6]); c.set(4, 26, white[6])
    c.set(6, 26, kuro[2])
    c.hline(1, 6, 27, steel[2])
    c.hline(1, 6, 28, cw[4])
    c.set(3, 28, white[6]); c.set(4, 28, white[6]); c.set(5, 28, cw[5])
    c.hline(1, 6, 29, cw[3])
    c.hline(0, 7, 30, kuro[1])

    # Right/East architectural recessed steel desk side-frame (x=8..15, y=26..30)
    for y in range(26, 30):
        for x in range(8, 16):
            if x == 8:
                col = steel[4]
            elif x == 15:
                col = steel[2]
            elif y == 26:
                col = kaw[2]
            elif y == 29:
                col = kaw[4] if x < 14 else kaw[3]
            else:
                col = kaw[3] if x < 13 else kaw[2]
            c.set(x, y, col)
    c.hline(8, 15, 30, kuro[1])
    c.set(15, 30, kuro[0])

    return c.save("jp-ogv2-in-of-desk-w.png")


# =============================================================================
# 4. jp-ogv2-in-of-directory.png (16x32, 1x2) - Corporate Floor Directory Board
# =============================================================================
def gen_directory() -> Path:
    c = Canvas(16, 32)
    navy, steel, cw, white = R["navy"], R["steel"], R["coolwhite"], R["white"]
    kuro = R["kuro"]
    red, blue, grn = R["red"], R["blue"], R["green"]
    yel, org, pnk = R["yellow"], R["orange"], R["pink"]

    # --- Subtle 3/4 Wall & Floor Contact Shadow (x=15 & y=31) ---
    for y in range(4, 31):
        c.shadow(15, y, inner=(y >= 28))
    for x in range(2, 16):
        c.shadow(x, 31, inner=(3 <= x <= 14))

    # --- 3/4 Brushed Stainless Top Cap (x=1..13, y=1..3) + Extruded Right Side (x=14) ---
    c.hline(1, 13, 1, steel[2])
    c.set(13, 1, steel[1])
    for x in range(1, 14):
        if x == 1:
            c.set(x, 2, steel[5])
        elif x <= 7:
            c.set(x, 2, white[6])
        elif x <= 12:
            c.set(x, 2, cw[5])
        else:
            c.set(x, 2, steel[4])
    for x in range(1, 14):
        c.set(x, 3, cw[5] if x <= 6 else (steel[6] if x <= 11 else steel[4]))

    # Extruded right-side aluminum depth edge (x=14, y=2..30)
    for y in range(2, 31):
        c.set(14, y, steel[2] if y < 15 else (steel[1] if y < 28 else kuro[0]))

    # Left & Right Brushed Stainless Frame Stiles (x=1 and x=13, y=4..27)
    for y in range(4, 28):
        c.set(1, y, steel[6] if y < 12 else (steel[5] if y < 21 else steel[4]))
        c.set(13, y, steel[4] if y < 12 else (steel[3] if y < 21 else steel[2]))

    # --- Deep Navy Tempered-Glass Board Interior (x=2..12, y=4..27) ---
    for y in range(4, 28):
        for x in range(2, 13):
            if y == 4 or x == 2:
                col = navy[0]
            elif (x + y) in (14, 15, 24):
                col = navy[2]  # subtle diagonal glass specular band
            elif x + y < 19:
                col = navy[1]
            else:
                col = navy[0]
            c.set(x, y, col)

    # --- 6 Symmetrical Color-Coded Floor Rows (y=5..26, NO text/numbers!) ---
    rows = [
        (5,  red[4],  red[2],  11, 9),
        (9,  blue[5], blue[3], 10, 8),
        (13, grn[4],  grn[2],  9,  8),
        (17, yel[5],  yel[3],  11, 9),
        (21, org[4],  org[2],  10, 8),
        (25, pnk[4],  pnk[2],  9,  8),
    ]
    for ry, c_hi, c_lo, w_end, sub_end in rows:
        # 2x2 lit tenant color swatch (x=3..4, y=ry..ry+1)
        c.set(3, ry, c_hi);     c.set(4, ry, c_hi)
        c.set(3, ry + 1, c_hi); c.set(4, ry + 1, c_lo)
        # Crisp white primary bar (y=ry, x=6..w_end)
        for bx in range(6, w_end + 1):
            c.set(bx, ry, white[6] if bx < w_end else cw[4])
        # Muted slate-blue secondary bar (y=ry+1, x=6..sub_end)
        for bx in range(6, sub_end + 1):
            c.set(bx, ry + 1, navy[4] if bx < sub_end else navy[3])
        # Subtle etched floor divider hairline between rows
        if ry < 25:
            for dx in range(3, 12):
                if c.get(dx, ry + 3) == navy[0]:
                    c.set(dx, ry + 3, navy[1])

    # --- Stepped Brushed-Steel & Dark Anodized Lobby Plinth Base (y=28..30, x=1..14) ---
    c.hline(1, 13, 28, steel[5])
    c.set(1, 28, white[6]); c.set(13, 28, steel[3])
    c.hline(1, 13, 29, kuro[3])
    c.set(1, 29, kuro[4]); c.set(13, 29, kuro[2])
    c.hline(1, 14, 30, kuro[1])
    c.set(14, 30, kuro[0])

    return c.save("jp-ogv2-in-of-directory.png")


# =============================================================================
# 5. jp-ogv2-in-of-elevator-button.png (16x32, 1x2) - Stainless Call Button Panel
# =============================================================================
def gen_elevator_button() -> Path:
    c = Canvas(16, 32)
    steel, cw, white = R["steel"], R["coolwhite"], R["white"]
    ibushi, kuro = R["ibushi"], R["kuro"]
    yel, org, cream = R["yellow"], R["orange"], R["cream"]

    # Flush wall-mounted depth shadow (1px right & bottom)
    for y in range(11, 26):
        c.shadow(12, y, inner=False)
    for x in range(4, 13):
        c.shadow(x, 26, inner=False)

    # --- Flush 3/4 Stainless Faceplate Frame (x=3..11, y=10..25) ---
    c.set(3, 10, steel[3])
    for x in range(4, 11):
        c.set(x, 10, white[6] if x <= 7 else cw[4])
    c.set(11, 10, steel[2])

    for y in range(11, 25):
        c.set(3, y, steel[2] if y < 18 else steel[1])
        c.set(11, y, steel[1] if y < 18 else kuro[1])
    c.hline(3, 11, 25, kuro[1])
    c.set(3, 25, steel[1])

    # Brushed hairline stainless steel interior (x=4..10, y=11..24)
    for y in range(11, 25):
        for x in range(4, 11):
            d = (x - 4) + (y - 11)
            if d in (3, 4):
                col = white[6]
            elif d <= 6:
                col = cw[5]
            elif d <= 11:
                col = steel[6] if y % 2 == 0 else cw[4]
            elif d <= 15:
                col = steel[5]
            else:
                col = steel[4]
            c.set(x, y, col)

    # 4 tiny recessed corner hex rivets
    for rx, ry in [(4, 11), (10, 11), (4, 24), (10, 24)]:
        c.set(rx, ry, steel[3])

    # --- Upper Round Call Button: LIT AMBER (x=5..9, y=12..16, NO text/arrows!) ---
    # Warm amber halo glow on surrounding corner pixels (preserves crisp round circle!)
    c.set(5, 12, cream[5]); c.set(9, 12, cream[4])
    c.set(5, 16, cream[4]); c.set(9, 16, steel[4])

    # Circular illuminated amber bezel ring (5x5 minus corners)
    c.set(6, 12, org[4]); c.set(7, 12, yel[4]); c.set(8, 12, org[3])
    c.set(5, 13, org[4]); c.set(5, 14, org[4]); c.set(5, 15, org[3])
    c.set(9, 13, org[3]); c.set(9, 14, org[2]); c.set(9, 15, org[1])
    c.set(6, 16, org[2]); c.set(7, 16, org[2]); c.set(8, 16, org[1])

    # Glowing convex amber lens core (x=6..8, y=13..15)
    c.set(6, 13, white[6])  # incandescent hotspot
    c.set(7, 13, yel[5])
    c.set(8, 13, yel[4])
    c.set(6, 14, yel[5])
    c.set(7, 14, yel[5])
    c.set(8, 14, org[4])
    c.set(6, 15, yel[4])
    c.set(7, 15, org[4])
    c.set(8, 15, org[3])

    # Note: y=17 stays untouched brushed stainless steel separator strip!

    # --- Lower Round Call Button: UNLIT (x=5..9, y=18..22, NO text/arrows!) ---
    c.set(6, 18, steel[2]); c.set(7, 18, steel[2]); c.set(8, 18, steel[2])
    c.set(5, 19, steel[2]); c.set(5, 20, steel[2]); c.set(5, 21, steel[1])
    c.set(9, 19, steel[1]); c.set(9, 20, steel[1]); c.set(9, 21, kuro[1])
    c.set(6, 22, steel[1]); c.set(7, 22, kuro[1]);  c.set(8, 22, kuro[1])

    # Unlit satin-silver convex button cap (x=6..8, y=19..21)
    c.set(6, 19, cw[5])
    c.set(7, 19, ibushi[6])
    c.set(8, 19, ibushi[4])
    c.set(6, 20, ibushi[6])
    c.set(7, 20, ibushi[5])
    c.set(8, 20, ibushi[3])
    c.set(6, 21, ibushi[4])
    c.set(7, 21, ibushi[3])
    c.set(8, 21, steel[2])

    return c.save("jp-ogv2-in-of-elevator-button.png")


# =============================================================================
# 6. jp-ogv2-in-of-partition.png (16x32, 1x2) - Modular Fabric Office Partition
# =============================================================================
def gen_partition() -> Path:
    c = Canvas(16, 32)
    tile, kaw = R["tile"], R["kawara"]
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]

    # --- 3/4 Extruded Anodized Aluminum Top Cap (`위 알루미늄 갓`, y=8..12, x=0..15) ---
    c.hline(0, 15, 8, kaw[1])
    for x in range(16):
        if x == 0:
            c.set(x, 9, steel[5])
            c.set(x, 10, steel[5])
        elif x == 15:
            c.set(x, 9, steel[3])
            c.set(x, 10, steel[3])
        else:
            c.set(x, 9, white[6] if 2 <= x <= 7 else cw[5])
            c.set(x, 10, steel[5] if x % 3 != 0 else steel[4])
    for x in range(16):
        if x == 0:
            c.set(x, 11, cw[5])
        elif x == 15:
            c.set(x, 11, steel[4])
        elif x <= 9:
            c.set(x, 11, white[6])
        else:
            c.set(x, 11, cw[5])
    c.hline(0, 15, 12, tile[0])
    c.set(0, 12, kaw[3]); c.set(15, 12, kaw[1])

    # --- Blue-Grey Woven Acoustic Fabric Panel (`회청색 천 칸막이 판`, y=13..25) ---
    # Cohesive padded blue-grey fabric with subtle acoustic stitch seam at y=19
    for y in range(13, 26):
        c.set(0, y, steel[5] if y < 20 else steel[4])
        c.set(15, y, steel[2] if y < 20 else steel[1])

        for x in range(1, 15):
            if y == 25:
                col = tile[1] if x > 3 else tile[2]
            elif y == 19:
                # Subtle horizontal upholstered acoustic stitch groove
                col = tile[2] if x > 7 else tile[3]
            elif y == 20:
                col = tile[5] if x <= 6 else tile[4]
            elif y == 13:
                col = tile[5] if x <= 9 else tile[4]
            elif x == 1:
                col = tile[5] if y < 20 else tile[4]
            elif x == 14:
                col = tile[1] if y > 17 else tile[2]
            else:
                d = x + (y - 13)
                weave = (x * 3 + y * 2) % 5
                if d <= 8:
                    col = tile[5] if weave == 0 else (tile[4] if weave != 3 else kaw[5])
                elif d <= 15:
                    col = tile[4] if weave in (0, 2) else (tile[3] if weave != 4 else kaw[4])
                else:
                    col = tile[3] if weave in (0, 2) else (tile[2] if weave != 4 else kaw[3])
            c.set(x, y, col)

    # --- Bottom Aluminum Raceway Baseboard (y=26..28, x=0..15) ---
    for x in range(16):
        c.set(x, 26, cw[4] if x <= 8 else steel[5])
        c.set(x, 27, steel[4] if x <= 10 else steel[3])
        c.set(x, 28, kuro[1])
    c.set(0, 26, steel[5]); c.set(15, 26, steel[3])
    c.set(15, 27, steel[2]); c.set(15, 28, kuro[0])
    c.set(7, 27, steel[2]); c.set(8, 27, steel[2])

    # --- Stabilizer Steel T-Feet (`아래 발`, x=2..4 & x=11..13, y=29..30) + Shadows ---
    for fx in (2, 11):
        c.set(fx, 29, steel[5])
        c.set(fx + 1, 29, white[6] if fx == 2 else cw[4])
        c.set(fx + 2, 29, steel[3])
        c.set(fx, 30, kuro[2])
        c.set(fx + 1, 30, steel[4])
        c.set(fx + 2, 30, kuro[1])
        for sx in range(fx, fx + 4):
            c.shadow(sx, 31, inner=(sx < fx + 3))
        c.shadow(fx + 3, 30, inner=False)

    for sx in range(5, 11):
        c.shadow(sx, 29, inner=False)

    return c.save("jp-ogv2-in-of-partition.png")


def main() -> None:
    generated = [
        gen_desk_n(),
        gen_desk_s(),
        gen_desk_w(),
        gen_directory(),
        gen_elevator_button(),
        gen_partition(),
    ]
    for p in generated:
        print(f"Generated {p.relative_to(REPO_ROOT)} ({Image.open(p).size})")


if __name__ == "__main__":
    main()
