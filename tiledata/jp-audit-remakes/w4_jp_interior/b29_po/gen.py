#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b29_po.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-po-staff-desk.png (32x32, 2x2) - Post office steel staff desk with monitor, file sorter, keyboard & drawers
  2. jp-ogv2-in-rug.png           (48x32, 3x2) - Residential woven carpet with slate-blue border, diamond band & cream fringe
  3. jp-ogv2-in-sc-chair-s.png    (16x16, 1x1) - Japanese school tubular-steel & beechwood chair (facing south)
  4. jp-ogv2-in-sc-lab-stool.png  (16x16, 1x1) - Science lab round wooden stool with bright chamfered rim & 4 splayed legs
  5. jp-ogv2-in-sc-music-chair-n.png (16x16, 1x1) - Music room tubular-steel & beechwood chair (facing north)
  6. jp-ogv2-in-sc-podium.png     (16x16, 1x1) - Horizontally tileable wooden classroom podium with dark front riser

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


# =============================================================================
# 1. jp-ogv2-in-po-staff-desk.png (32x32, 2x2) - Post Office Steel Staff Desk
# =============================================================================
def gen_po_staff_desk() -> Path:
    c = Canvas(32, 32)
    steel, cw, wt = R["steel"], R["coolwhite"], R["white"]
    kuro, ibu, kaw = R["kuro"], R["ibushi"], R["kawara"]
    glass, blue, navy = R["glass"], R["blue"], R["navy"]
    cream, cedar, wood = R["cream"], R["cedar"], R["wood"]
    red, org, yel, grn, mid, teal = (
        R["red"], R["orange"], R["yellow"], R["green"], R["midori"], R["teal"]
    )

    # --- Grounded bottom-right contact shadow ---
    for x in range(2, 32):
        c.shadow(x, 31, inner=(3 <= x <= 30))
    for y in range(24, 31):
        c.shadow(31, y, inner=(y >= 26))

    # --- Front Vertical Face: Left Kneehole & Right 2-Drawer Pedestal (y=24..30) ---
    # Recessed dark modesty panel under left side (x=3..16, y=24..29)
    c.rect(3, 24, 16, 29, steel[2])
    c.hline(3, 16, 24, kuro[0])   # deep overhang cast shadow under desk lip
    c.hline(3, 16, 25, steel[1])  # secondary shadow gradient
    # Subtle vertical pressed-steel stiffening ribs on modesty panel
    for rx in (6, 10, 14):
        c.vline(rx, 26, 28, steel[3])
        c.vline(rx + 1, 26, 28, steel[1])
    c.hline(3, 16, 29, kuro[1])   # recessed bottom flange of modesty panel
    # Floor shadow inside kneehole at y=30
    for x in range(3, 17):
        c.set(x, 30, R["ink"][0] if x >= 14 else R["ink"][1])

    # Left tubular steel desk leg (x=1..2, y=23..30)
    c.vline(1, 23, 29, steel[4])
    c.vline(2, 23, 29, steel[2])
    c.set(1, 24, kuro[1])
    c.set(2, 24, kuro[0])
    c.set(1, 30, kuro[1])  # rubber leveling glide
    c.set(2, 30, kuro[0])

    # Right 2-drawer steel pedestal cabinet (x=17..30, y=24..30)
    c.rect(17, 24, 30, 30, steel[3])
    c.vline(17, 24, 30, steel[4])  # sunlit left edge of pedestal frame
    c.vline(29, 24, 29, steel[2])  # right frame stile
    c.vline(30, 24, 30, steel[0])  # material-tinted dark steel outer edge
    c.hline(17, 29, 24, kuro[1])   # overhang shadow under desk bullnose

    # Upper utility drawer (x=18..28, y=25..26)
    c.hline(18, 28, 25, steel[5])  # top bevel catchlight
    c.set(28, 25, steel[3])
    c.hline(18, 28, 26, steel[4])
    # Recessed chrome pull & cylinder lock on upper drawer
    c.hline(21, 25, 25, kuro[1])
    c.hline(21, 25, 26, cw[4])
    c.set(27, 25, kuro[2])         # keyhole

    # Crisp horizontal drawer gap
    c.hline(18, 28, 27, kuro[1])

    # Lower deep file drawer (x=18..28, y=28..29)
    c.hline(18, 28, 28, steel[4])
    c.hline(18, 28, 29, steel[3])
    c.hline(21, 25, 28, kuro[1])   # recessed pull slot
    c.hline(21, 25, 29, cw[3])     # lower pull lip
    c.set(27, 28, wt[5])           # small white index card tag
    c.set(26, 28, cw[3])

    # Pedestal base kickplate (y=30)
    c.hline(17, 29, 30, kuro[1])
    c.set(17, 30, steel[1])

    # --- 3/4 Steel Desktop Surface (x=1..30, y=15..23) ---
    # Rear dark vinyl bumper trim (y=15) & side bumpers (x=1, x=30)
    c.hline(2, 29, 15, steel[2])
    c.vline(1, 16, 22, steel[3])
    c.vline(30, 16, 22, steel[1])
    c.set(1, 15, steel[2])
    c.set(30, 15, steel[0])

    # Brushed JIS cool-grey steel tabletop gradient (top-left lit -> bottom-right)
    for y in range(16, 22):
        for x in range(2, 30):
            if x + y < 26:
                col = cw[4]
            elif x + y < 36:
                col = cw[3]
            else:
                col = cw[2]
            c.set(x, y, col)

    # Front bullnose highlight & front steel slab thickness (y=22..23)
    c.hline(1, 30, 22, cw[5])      # bright front-top bevel
    c.set(1, 22, cw[4])
    c.set(29, 22, cw[3])
    c.set(30, 22, steel[2])
    c.hline(1, 30, 23, steel[3])   # front steel edge thickness
    c.hline(2, 16, 23, steel[4])   # brighter left half of bullnose
    c.set(30, 23, steel[0])

    # --- Desktop Props: Keyboard, Mouse & Flush Postal Desk Blotter ---
    # Flush dark-green postal desk mat on right work zone (x=18..28, y=17..21)
    c.rect(18, 17, 28, 21, mid[3])
    c.hline(18, 27, 17, mid[4])    # mat top-left highlight
    c.vline(18, 17, 20, mid[4])
    c.hline(18, 28, 21, mid[1])    # subtle 1px flush mat edge
    c.vline(28, 17, 21, mid[1])
    # Tiny corner trim lines on postal blotter
    c.set(19, 18, mid[5])
    c.set(27, 20, mid[2])

    # Small red postal hanko / date-stamper & stamp pad next to sorter (x=16..17, y=16..17)
    c.set(16, 16, red[4])
    c.set(16, 17, red[2])
    c.set(17, 17, kuro[2])

    # Compact office keyboard in front of monitor (x=3..13, y=17..21)
    c.rect(3, 17, 13, 20, cw[5])
    c.hline(3, 13, 21, steel[2])   # 1px bottom-right shadow on desktop
    c.vline(13, 18, 21, steel[2])
    c.vline(3, 17, 20, wt[6])      # sunlit left keyboard bezel
    # Keycap matrix (2 crisp sculpted rows + function/enter accents + spacebar)
    for kx in range(4, 12):
        c.set(kx, 18, wt[5] if kx % 2 == 0 else cw[3])
        c.set(kx, 19, cw[4] if kx % 2 == 1 else steel[4])
    c.set(4, 18, org[4])           # Esc key accent
    c.set(11, 19, blue[4])         # Enter key accent
    c.hline(4, 12, 20, steel[3])   # lower keywell shadow
    c.hline(6, 10, 20, wt[5])      # spacebar highlight

    # Dark-teal mouse pad & optical mouse (x=14..16, y=18..21)
    c.rect(14, 18, 16, 21, teal[1])
    c.set(14, 18, teal[2])
    c.set(15, 18, wt[6])           # mouse front button highlight
    c.set(15, 19, cw[4])           # mouse body
    c.set(15, 20, steel[2])        # mouse base shadow

    # --- Back-Left: LCD Postal Terminal Monitor Facing South (x=3..14, y=2..16) ---
    # Monitor weighted base & neck on rear desktop (x=6..11, y=13..16)
    c.hline(6, 11, 15, steel[4])
    c.hline(6, 11, 16, steel[2])   # base shadow on desktop
    c.set(6, 15, steel[5])
    c.rect(8, 13, 9, 15, steel[3]) # neck post
    c.vline(8, 13, 15, steel[4])

    # 3/4 Monitor housing top thickness (y=2) & outer dark bezel (x=3..14, y=3..12)
    c.hline(4, 13, 2, kuro[4])     # sunlit 3/4 top edge of LCD casing
    c.set(4, 2, kuro[5])
    c.set(13, 2, kuro[3])
    c.rect(3, 3, 14, 12, kuro[1])  # dark charcoal bezel
    c.hline(3, 13, 3, kuro[3])     # front-top bezel catchlight
    c.vline(3, 3, 11, kuro[3])     # left bezel catchlight
    c.vline(14, 3, 12, kuro[0])    # right shaded bezel edge
    c.hline(3, 14, 12, kuro[0])    # bottom chin shadow

    # Illuminated Japan Post terminal screen (x=4..13, y=4..10)
    c.rect(4, 4, 13, 10, glass[1])
    c.hline(4, 13, 4, blue[4])     # postal UI header bar
    c.set(4, 4, red[4])            # tiny crimson Japan Post corner badge
    c.set(5, 4, red[3])
    # Crisp postal tracking data rows & diagonal glass sheen
    c.hline(5, 9, 6, glass[6])
    c.hline(11, 12, 6, yel[4])
    c.hline(5, 11, 8, cw[4])
    c.hline(5, 8, 9, glass[4])
    c.set(11, 9, grn[4])           # active status badge
    c.set(12, 9, grn[3])
    # Diagonal screen specular highlight
    c.set(5, 5, glass[3])
    c.set(6, 5, glass[2])
    # Power LED on lower-right chin (y=11)
    c.hline(4, 13, 11, kuro[2])
    c.set(12, 11, grn[4])

    # --- Back-Right: Steel Document Sorter / Vertical File Box (x=17..29, y=5..16) ---
    # Back & top open rim of steel file box (x=17..29, y=5..6)
    c.hline(18, 28, 5, ibu[3])     # rear steel rim
    c.vline(17, 6, 15, ibu[4])     # sunlit left outer wall
    c.vline(29, 6, 15, ibu[1])     # shaded right outer wall
    c.hline(17, 29, 16, steel[2])  # contact shadow on desktop

    # Upright colorful postal binders & manila folders inside (x=18..28, y=6..12)
    # Slot 1 (x=18..20): Kraft manila parcel ledger
    c.set(18, 6, cream[6]); c.set(19, 6, cream[5]); c.set(20, 6, cedar[3])
    c.rect(18, 7, 19, 11, cedar[5])
    c.vline(18, 7, 11, cedar[6])
    c.vline(20, 7, 11, wood[2])    # divider shadow
    # Slot 2 (x=21..22): Crimson registered-mail binder with white spine label
    c.set(21, 6, red[4]); c.set(22, 6, red[3])
    c.vline(21, 7, 11, red[4])
    c.vline(22, 7, 11, red[2])
    c.set(21, 8, wt[6]); c.set(21, 9, wt[5])
    # Slot 3 (x=23..25): Thick ivory postal forms sheaf
    c.set(23, 5, wt[6]); c.set(24, 5, cream[6]); c.set(25, 5, cream[4])  # taller folder!
    c.vline(23, 6, 11, cream[6])
    c.vline(24, 6, 11, cream[5])
    c.vline(25, 6, 11, cream[2])
    # Slot 4 (x=26..28): Navy tariff binder with yellow index tab
    c.set(26, 6, yel[4])           # protruding top index tab
    c.set(27, 6, navy[4]); c.set(28, 6, navy[3])
    c.vline(26, 7, 11, navy[4])
    c.vline(27, 7, 11, navy[3])
    c.vline(28, 7, 11, navy[1])
    c.set(27, 8, cw[5]); c.set(27, 9, cw[4])

    # Stepped front steel retaining wall of file box (x=17..29, y=12..15)
    c.hline(17, 29, 12, ibu[6])    # sunlit front lip of file box
    c.set(29, 12, ibu[2])
    c.rect(18, 13, 28, 15, ibu[4])
    c.hline(18, 28, 15, ibu[2])
    # White metal label holder on front of file box
    c.rect(22, 13, 25, 14, wt[5])
    c.hline(22, 25, 14, cw[3])
    c.set(21, 13, ibu[2]); c.set(26, 13, ibu[2])

    return c.save("jp-ogv2-in-po-staff-desk.png")


# =============================================================================
# 2. jp-ogv2-in-rug.png (48x32, 3x2) - Residential Slate & Cream Diamond Rug
# =============================================================================
def gen_rug() -> Path:
    c = Canvas(48, 32)
    kaw, tile = R["kawara"], R["tile"]
    cream, kin = R["cream"], R["kinari"]
    ink = R["ink"]

    # --- 1. North & South Braided Cream Fringe (y=0..1 and y=30..31, x=3..44) ---
    # 14 plump 2px cotton tassels spaced every 3px (3..44 -> symmetric: 3px margin each side!)
    for tx in range(3, 45, 3):
        if tx + 1 > 44:
            break
        # North fringe (sunlit tips)
        c.set(tx, 0, cream[6])
        c.set(tx + 1, 0, cream[4])
        c.set(tx, 1, cream[5])
        c.set(tx + 1, 1, cream[3])
        if tx + 2 <= 44:
            c.set(tx + 2, 1, kaw[3])   # recessed heading cord between tassels

        # South fringe (warm cream tassels + subtle floor shadow at roots/gaps)
        c.set(tx, 30, cream[5])
        c.set(tx + 1, 30, cream[4])
        c.set(tx, 31, cream[4])
        c.set(tx + 1, 31, cream[2])
        if tx + 2 <= 45:
            c.set(tx + 2, 30, kaw[2])
            c.set(tx + 2, 31, ink[1])  # tiny grounded shadow between tassel tips
    c.set(2, 1, kaw[3])
    c.set(45, 1, kaw[2])
    c.set(2, 30, kaw[2])
    c.set(45, 30, kaw[1])

    # --- 2. Flush 1px Right-Side Pile Contact Shadow (x=47, y=3..29) ---
    for y in range(3, 30):
        c.set(47, y, ink[1])

    # --- 3. Calm Slate-Blue Woven Border (x=1..46, y=2..29) ---
    for y in range(2, 30):
        for x in range(1, 47):
            # Subtle diagonal wool twill texture
            twill = (x + y) % 3
            if y >= 27 or x >= 44:
                col = kaw[3] if twill != 0 else tile[3]
            else:
                col = kaw[4] if twill != 0 else tile[4]
            c.set(x, y, col)

    # Outer serged wool binding (sunlit top/left, shaded pile edge bottom/right)
    for x in range(1, 46):
        c.set(x, 2, tile[5] if x % 2 == 0 else kaw[5])
    for y in range(2, 29):
        c.set(1, y, tile[5] if y % 2 == 0 else kaw[5])
    for x in range(1, 47):
        c.set(x, 29, kaw[1] if x % 2 == 0 else tile[1])
    for y in range(3, 30):
        c.set(46, y, kaw[2] if y % 2 == 0 else tile[2])
    c.set(46, 2, kaw[3])
    c.set(1, 29, kaw[2])
    c.set(46, 29, kaw[1])

    # Woven mitered corner stitches in the slate border
    for cx, cy in [(3, 4), (44, 4), (3, 27), (44, 27)]:
        c.set(cx, cy, cream[4])
        c.set(cx + (1 if cx < 20 else -1), cy, tile[5])

    # --- 4. Inner Guard Pinstripe (x=6..41, y=6..25) ---
    for x in range(6, 42):
        c.set(x, 6, cream[3] if x % 4 == 0 else kaw[2])
        c.set(x, 25, cream[3] if x % 4 == 2 else kaw[2])
    for y in range(6, 26):
        c.set(6, y, cream[3] if y % 4 == 0 else kaw[2])
        c.set(41, y, cream[3] if y % 4 == 2 else kaw[2])

    # --- 5. Pale Cream Woven Wool Field (x=7..40, y=7..24) ---
    # Calm low-contrast 3px horizontal tuft weave so characters read clearly when walking over
    for y in range(7, 25):
        for x in range(7, 41):
            tuft = ((x // 2) + y) % 4
            if x + y < 28:
                col = cream[6] if tuft != 0 else kin[5]
            elif x + y > 48:
                col = cream[4] if tuft == 0 else cream[5]
            else:
                col = cream[6] if tuft in (0, 1) else cream[5]
            c.set(x, y, col)

    # Subtle 1px warm-oatmeal inner field hairline & small slate-blue corner florets
    c.hline(8, 39, 8, cream[4])
    c.hline(8, 39, 23, cream[4])
    for fx, fy in [(9, 9), (38, 9), (9, 22), (38, 22)]:
        c.set(fx, fy, tile[4])
        c.set(fx + (1 if fx < 24 else -1), fy, kaw[5])
        c.set(fx, fy + (1 if fy < 16 else -1), kaw[5])

    # --- 6. Center Slate-Blue Diamond Stripe Band (y=12..19, x=8..39) ---
    # Runner border lines at y=12 and y=19
    for x in range(8, 40):
        c.set(x, 12, kaw[4] if x % 2 == 0 else cream[4])
        c.set(x, 19, kaw[4] if x % 2 == 1 else cream[4])

    # 5 symmetrical woven kilim lozenge diamonds across x=9..38, y=13..18
    T2, T3, T4, T5 = tile[2], tile[3], tile[4], tile[5]
    K3, K4, K5 = kaw[3], kaw[4], kaw[5]
    C5, C6 = cream[5], cream[6]
    diamond_rows = [
        [None, None, T4,   K4,   None, None],
        [None, T4,   C6,   C5,   T3,   None],
        [T4,   C6,   T5,   K4,   C5,   T3  ],
        [K4,   C5,   K4,   T3,   C5,   T2  ],
        [None, K4,   C5,   C5,   T3,   None],
        [None, None, K4,   T3,   None, None],
    ]
    for cx0 in (9, 15, 21, 27, 33):
        for dy, drow in enumerate(diamond_rows):
            for dx, dcol in enumerate(drow):
                if dcol is not None:
                    c.set(cx0 + dx, 13 + dy, dcol)

    # Delicate woven cross-stitches linking adjacent diamonds & end caps
    for lx in (8, 14, 20, 26, 32, 38):
        if lx not in (8, 38):
            c.set(lx, 15, K5)
            c.set(lx + 1, 16, K5)
        else:
            c.set(8, 15, K4)
            c.set(8, 16, K4)
            c.set(39, 15, K3)
            c.set(39, 16, K3)

    return c.save("jp-ogv2-in-rug.png")


# =============================================================================
# 3. jp-ogv2-in-sc-chair-s.png (16x16, 1x1) - School Chair (South-Facing)
# =============================================================================
def gen_sc_chair_s() -> Path:
    c = Canvas(16, 16)
    S0, S1, S2, S3, S4, S5, S6 = R["steel"]
    W0, W1, W2, W3, W4, W5, W6 = R["wood"]
    C2, C3, C4, C5, C6 = R["cedar"][2], R["cedar"][3], R["cedar"][4], R["cedar"][5], R["cedar"][6]
    CR5 = R["cream"][5]
    K0, K1 = R["kuro"][0], R["kuro"][1]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid = [
        # y=0: Top rounded beechwood backrest rail & steel side tube caps (x=3..12)
        [_,  _,  _, S2, W2, C6, C6, C6, C5, C5, C4, W2, S1,  _,  _,  _],
        # y=1: Sunlit upper plywood backrest face
        [_,  _,  _, S4, C6, C6, C5, C5, C5, C4, C4, C3, S2,  _,  _,  _],
        # y=2: Mid backrest face with twin silver mounting rivets at x=4, 11
        [_,  _,  _, S3, S6, C5, C4, C4, C5, C4, C3, S4, S1,  _,  _,  _],
        # y=3: Lower curved backrest face
        [_,  _,  _, S3, W4, C4, W4, W4, W3, W3, W3, W2, S1,  _,  _,  _],
        # y=4: Crisp dark wood underside of backrest
        [_,  _,  _, S4, W1, W1, W1, W1, W1, W1, W0, W0, S2,  _,  _,  _],
        # y=5: Open air gap between backrest & seat; tubular steel uprights at x=3..4, 11..12
        [_,  _,  _, S5, S2,  _,  _,  _,  _,  _,  _, S3, S1,  _,  _,  _],
        # y=6: Lower open gap descending to seat pan
        [_,  _,  _, S4, S2,  _,  _,  _,  _,  _,  _, S2, S1,  _,  _,  _],
        # y=7: Rear rim of moulded beechwood seat pan
        [_,  _,  _, S3, W2, C4, C4, C3, C3, C3, W3, W2, S1,  _,  _,  _],
        # y=8: Sunlit 3/4 seat pan upper-mid
        [_,  _,  _, W2, C6, C6, C5, C5, C5, C4, C4, W3, W1,  _,  _,  _],
        # y=9: Ergonomic contoured seat scoop
        [_,  _,  _, W2, C6, C5, C4, C4, C4, C4, C5, W3, W1,  _,  _,  _],
        # y=10: Waterfall front edge catchlight of wooden seat
        [_,  _,  _, W2, CR5, C6, C6, C6, C5, C5, C4, W3, W1,  _,  _,  _],
        # y=11: Front vertical slab thickness of plywood seat
        [_,  _,  _, W1, W4, W4, W3, W3, W3, W2, W2, W1, W0,  _,  _,  _],
        # y=12: Under-seat steel apron rail
        [_,  _,  _, S4, S2, K1, S1, S1, S1, S1, K1, S2, S1, I1,  _,  _],
        # y=13: Front tubular steel legs + welded horizontal stretcher + rear leg tips (x=5, 10)
        [_,  _,  _, S5, S2, S2, S4, S3, S3, S2, S1, S3, S1, I0,  _,  _],
        # y=14: Lower front steel legs + floor shadow
        [_,  _,  _, S4, S2, I1,  _,  _,  _,  _, I1, S2, S0, I0,  _,  _],
        # y=15: Dark rubber floor ferrules + grounded contact shadow
        [_,  _,  _, K1, K0, I0, I1,  _,  _,  _, I1, K1, K0, I0,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-in-sc-chair-s.png")


# =============================================================================
# 4. jp-ogv2-in-sc-lab-stool.png (16x16, 1x1) - Science Room Round Wooden Stool
# =============================================================================
def gen_sc_lab_stool() -> Path:
    c = Canvas(16, 16)
    W0, W1, W2, W3, W4, W5, W6 = R["wood"]
    C3, C4, C5, C6 = R["cedar"][3], R["cedar"][4], R["cedar"][5], R["cedar"][6]
    D0, D1, D2, D3 = R["darkwood"][0], R["darkwood"][1], R["darkwood"][2], R["darkwood"][3]
    CR5, CR6 = R["cream"][5], R["cream"][6]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid = [
        # y=0..2: Backless low stool headroom
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=3: Top-back arc of round wooden seat with bright chamfered rim
        [_,  _,  _,  _,  _, W2, CR6, CR5, C6, C5, W2,  _,  _,  _,  _,  _],
        # y=4: Upper elliptical top plane (bright chamfered outer rim + honey wood interior)
        [_,  _,  _,  _, W2, CR6, C5, C5, C4, C5, CR5, W1,  _,  _,  _,  _],
        # y=5: Full 10px width with bright rim & classic center finger carry-hole (x=7..8)
        [_,  _,  _, W2, CR5, C5, C4, D1, W1, C4, C5, C6, W1,  _,  _,  _],
        # y=6: Bright chamfered front rim catching top-left light
        [_,  _,  _, W2, C6, CR6, CR5, C6, C6, CR5, C5, W3, W1,  _,  _,  _],
        # y=7: Turned solid-wood seat slab vertical thickness (cylindrical left->right shade)
        [_,  _,  _, W1, W4, C4, W4, W4, W3, W3, W2, W1, D1,  _,  _,  _],
        # y=8: Rounded underside shadow of round seat & upper leg tenons
        [_,  _,  _,  _, D2, W2, W1, D1, D1, D1, W1, D1,  _,  _,  _,  _],
        # y=9: Four wooden legs (front legs x=4..5 & 10..11; recessed back legs x=6 & 9)
        [_,  _,  _,  _, C5, W3, D3,  _,  _, D2, W3, W1,  _,  _,  _,  _],
        # y=10: Upper-mid legs + recessed rear horizontal stretcher bar (x=6..9)
        [_,  _,  _,  _, C5, W3, W2, D3, D2, D2, W3, W1,  _,  _,  _,  _],
        # y=11: Splayed outer front legs (x=3..4 & 11..12) & separated inner back legs (x=6, 9)
        [_,  _,  _, W3, C5,  _, D3,  _,  _, D2,  _, W3, W1,  _,  _,  _],
        # y=12: Prominent front horizontal wooden footrest rung (x=3..12)
        [_,  _,  _, C4, C5, C5, C4, C4, W4, W3, W2, W3, W1,  _,  _,  _],
        # y=13: Rung underside + rear leg feet touching floor (x=6, 9) + lower front legs
        [_,  _,  _, C5, W3, I1, D1, I1, I1, D0, I1, W2, D1, I1,  _,  _],
        # y=14: Splayed front leg tips + floor contact shadow
        [_,  _,  _, W4, W2, I0, I1,  _,  _, I1, I0, W2, D1, I0,  _,  _],
        # y=15: Grounded wooden leg feet + bottom-right shadow
        [_,  _,  _, D2, D1, I0,  _,  _,  _,  _, I1, D1, D0, I0,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-in-sc-lab-stool.png")


# =============================================================================
# 5. jp-ogv2-in-sc-music-chair-n.png (16x16, 1x1) - Music Chair (North-Facing)
# =============================================================================
def gen_sc_music_chair_n() -> Path:
    c = Canvas(16, 16)
    S0, S1, S2, S3, S4, S5, S6 = R["steel"]
    W0, W1, W2, W3, W4, W5, W6 = R["wood"]
    C3, C4, C5, C6 = R["cedar"][3], R["cedar"][4], R["cedar"][5], R["cedar"][6]
    D1, D2, D3, D4 = R["darkwood"][1], R["darkwood"][2], R["darkwood"][3], R["darkwood"][4]
    CR5 = R["cream"][5]
    K0, K1 = R["kuro"][0], R["kuro"][1]
    I0, I1 = R["ink"][0], R["ink"][1]
    _ = CLEAR

    grid = [
        # y=0..2: Clear headroom above north-protruding seat
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        [_,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _,  _],
        # y=3: North-facing rounded waterfall front edge of beechwood seat (x=4..11)
        [_,  _,  _,  _, W2, C6, C6, C5, C5, C4, C4, W2,  _,  _,  _,  _],
        # y=4: Sunlit 3/4 beechwood seat surface jutting north in front of backrest
        [_,  _,  _, W2, CR5, C6, C6, C5, C5, C5, C4, C3, W1,  _,  _,  _],
        # y=5: Shaded rear of seat tucked right behind the rising foreground backrest
        [_,  _,  _, W1, W4, W3, W3, W3, W2, W2, W2, W1, W0,  _,  _,  _],
        # y=6: Sunlit top edge of foreground wooden backrest + steel side tube caps!
        [_,  _,  _, S5, CR5, C6, C6, C6, C5, C5, C5, C4, S3,  _,  _,  _],
        # y=7: Upper rear face of wooden backrest (shaded vertical plane)
        [_,  _,  _, S4, W4, W4, C3, W4, W3, W3, W3, W2, S2,  _,  _,  _],
        # y=8: Rear face of backrest with twin steel spine brackets & bright rivets (x=5, 10)
        [_,  _,  _, S4, W3, S6, W3, W3, W2, W2, S4, W2, S1,  _,  _,  _],
        # y=9: Lower rear backrest panel & vertical steel mounting straps
        [_,  _,  _, S3, D4, S3, D4, D4, D3, D3, S2, D3, S1,  _,  _,  _],
        # y=10: Crisp dark bottom rim of backrest panel
        [_,  _,  _, S4, D1, S2, D1, D1, D1, D1, S1, D1, S2, I1,  _,  _],
        # y=11: Exposed rear seat frame & tubular steel side joints
        [_,  _,  _, S5, S3, W2, W2, W2, W1, W1, S2, S2, S1, I1,  _,  _],
        # y=12: Horizontal rear tubular steel brace bar
        [_,  _,  _, S4, S3, S4, S4, S3, S3, S2, S2, S2, S1, I0,  _,  _],
        # y=13: Rear steel pipe legs + recessed north leg tips peeking at x=5, 10
        [_,  _,  _, S5, S2, S1,  _,  _,  _,  _, S0, S3, S1, I0,  _,  _],
        # y=14: Lower rear steel pipe legs + floor shadow
        [_,  _,  _, S4, S2, I1,  _,  _,  _,  _, I1, S2, S0, I0,  _,  _],
        # y=15: Rubber floor ferrules + grounded contact shadow
        [_,  _,  _, K1, K0, I0, I1,  _,  _,  _, I1, K1, K0, I0,  _,  _],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-in-sc-music-chair-n.png")


# =============================================================================
# 6. jp-ogv2-in-sc-podium.png (16x16, 1x1) - Seamless Classroom Wooden Podium
# =============================================================================
def gen_sc_podium() -> Path:
    c = Canvas(16, 16)
    W2, W3, W4, W5 = R["wood"][2], R["wood"][3], R["wood"][4], R["wood"][5]
    C3, C4, C5, C6 = R["cedar"][3], R["cedar"][4], R["cedar"][5], R["cedar"][6]
    D1, D2, D3, D4, D5 = (
        R["darkwood"][1], R["darkwood"][2], R["darkwood"][3], R["darkwood"][4], R["darkwood"][5]
    )
    I0 = R["ink"][0]

    # 100% horizontally tileable (x=15 flows cleanly into x=0 on every row)
    grid = [
        # y=0: Rear trim along blackboard wall
        [W2, W3, W3, W3, W2, W2, W3, W2, W2, D2, W3, W3, W2, W2, W3, W2],
        # y=1..2: Plank Course 1 (joint at x=9 with recessed brad nails at x=8, 10)
        [C4, C5, C5, C4, C4, C5, C4, C4, W3, D2, C5, C5, C4, C4, C5, C4],
        [C3, C4, C4, W4, C4, C4, C3, W4, W3, D2, C4, C4, W4, C3, C4, C3],
        # y=3: Horizontal tongue-and-groove seam 1
        [W2, W2, W3, W2, W2, W2, W3, W2, W2, D2, W2, W2, W3, W2, W2, W2],
        # y=4..5: Plank Course 2 (joint at x=3; warm foot-worn sheen across middle)
        [C4, C4, W3, D2, C5, C5, C5, C4, C5, C5, C4, C4, C5, C4, C4, C4],
        [C3, W4, W3, D2, C4, C5, C4, W4, C4, C4, W4, C3, C4, C3, W4, C3],
        # y=6: Horizontal tongue-and-groove seam 2
        [W2, W2, W2, D2, W2, W3, W2, W2, W2, W3, W2, W2, W2, W2, W2, W2],
        # y=7..8: Plank Course 3 (joint at x=12)
        [C4, C5, C5, C4, C4, C5, C5, C4, C4, C5, C4, W3, D2, C5, C5, C4],
        [W4, C4, C4, W4, C3, C4, W4, C3, W4, C4, W4, W3, D2, C4, W4, W4],
        # y=9: Sunlit chamfered front bullnose nosing with milled anti-slip tread
        [C5, C6, C5, C6, C5, C6, C5, C6, C5, C6, C5, C6, C5, C6, C5, C6],
        # y=10: Crisp overhang shadow directly beneath front step bullnose
        [D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1],
        # y=11..13: Dark stained vertical front riser (wainscot bay with seamless x=15|0 stile)
        [D4, D2, D2, D2, D2, D2, D2, D2, D2, D2, D2, D2, D2, D2, D2, D3],
        [D4, D3, D5, D4, D4, D5, D4, D4, D5, D4, D4, D5, D4, D4, D3, D3],
        [D3, D2, D4, D3, D3, D4, D3, D3, D4, D3, D3, D4, D3, D3, D2, D2],
        # y=14: Dark base kick-plinth of riser
        [D2, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1, D1],
        # y=15: Grounded floor contact shadow
        [I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0, I0],
    ]
    for y, row in enumerate(grid):
        for x, col in enumerate(row):
            c.set(x, y, col)

    return c.save("jp-ogv2-in-sc-podium.png")


def main() -> None:
    outputs = [
        gen_po_staff_desk(),
        gen_rug(),
        gen_sc_chair_s(),
        gen_sc_lab_stool(),
        gen_sc_music_chair_n(),
        gen_sc_podium(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
