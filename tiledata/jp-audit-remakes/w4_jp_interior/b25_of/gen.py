#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 25 (b25_of).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-of-whiteboard.png      (32x48, 2x3) - Mobile office whiteboard on casters
  2. jp-ogv2-in-oshiire.png            (32x32, 2x2) - Japanese built-in oshiire futon closet
  3. jp-ogv2-in-ox-desk-wagon.png      (16x16, 1x1) - Under-desk 3-drawer mobile wagon
  4. jp-ogv2-in-ox-projector-screen.png (32x32, 2x2) - Pulled-down ceiling projector screen
  5. jp-ogv2-in-ox-security-desk.png   (32x32, 2x2) - Lobby security guard desk with CCTV & radio
  6. jp-ogv2-in-ox-standing-table.png  (32x32, 2x2) - High standing table with notebook, mug & footrest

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


# =============================================================================
# 1. jp-ogv2-in-of-whiteboard.png (32x48, 2x3) - Mobile Office Whiteboard
# =============================================================================
def gen_whiteboard() -> Path:
    c = Canvas(32, 48)
    steel, kuro, ink = R["steel"], R["kuro"], R["ink"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    red, blue, navy, grn, teal, org, yel = (
        R["red"], R["blue"], R["navy"], R["green"], R["teal"], R["orange"], R["yellow"]
    )

    # --- Ground contact shadow beneath both caster T-feet & stand ---
    for lx0, lx1 in [(3, 10), (22, 29)]:
        for y in range(43, 47):
            for x in range(lx0, lx1 + 1):
                if y == 46 and (x == lx0 or x == lx1):
                    continue
                c.shadow(x, y, inner=(y <= 45 and lx0 < x < lx1))
    # Subtle connecting shadow bar under stand
    for x in range(10, 23):
        c.shadow(x, 45, inner=False)

    # --- Two Tubular Steel Stand Uprights & Lower Crossbar (y=31..42) ---
    # Left leg column x=5..7, Right leg column x=24..26
    for y in range(31, 42):
        # Left column (top-left lit)
        c.set(5, y, steel[2] if y < 37 else steel[1])
        c.set(6, y, steel[5] if y < 38 else steel[4])
        c.set(7, y, steel[1])
        # Right column
        c.set(24, y, steel[2])
        c.set(25, y, steel[4] if y < 38 else steel[3])
        c.set(26, y, steel[0])

    # Cast shadow immediately below marker tray onto legs
    c.hline(5, 7, 31, kuro[1])
    c.hline(24, 26, 31, kuro[0])

    # Horizontal stabilizer crossbar (y=37..38, x=8..23)
    c.hline(8, 23, 37, steel[5])
    c.hline(17, 23, 37, steel[4])
    c.hline(8, 23, 38, steel[2])
    # Corner gusset bolts
    c.set(8, 37, kuro[3]); c.set(8, 38, kuro[1])
    c.set(23, 37, kuro[2]); c.set(23, 38, kuro[0])

    # --- 3/4 T-Shaped Mobile Caster Feet & Dual Swivel Wheels (y=40..45) ---
    for fx0, fx1, is_left in [(3, 9, True), (22, 28, False)]:
        # 3/4 top plane of horizontal steel foot tube (y=40..41)
        c.hline(fx0 + 1, fx1 - 1, 40, steel[2])
        c.hline(fx0, fx1, 41, steel[6] if is_left else steel[5])
        c.set(fx0, 41, steel[4]); c.set(fx1, 41, steel[2])
        # Front face of horizontal foot tube (y=42)
        c.hline(fx0, fx1, 42, steel[3] if is_left else steel[2])
        c.set(fx0, 42, kuro[2]); c.set(fx1, 42, kuro[1])
        # Center column weld collar
        cx = fx0 + 3
        c.set(cx, 40, steel[5]); c.set(cx, 41, steel[6])

        # Twin swivel casters under left & right ends of each T-foot (y=43..45)
        for wx in (fx0, fx1 - 1):
            c.set(wx, 43, steel[4])       # chrome caster fork glint
            c.set(wx + 1, 43, kuro[2])    # brake lever tab
            c.set(wx, 44, kuro[2])        # wheel left highlight
            c.set(wx + 1, 44, kuro[0])    # wheel dark rubber
            c.set(wx, 45, kuro[1])
            c.set(wx + 1, 45, kuro[0])

    # --- Extruded Aluminum Whiteboard Frame & 3/4 Top Bezel (x=3..28, y=4..28) ---
    # 3/4 Top rail (y=4..6)
    c.hline(4, 27, 4, steel[2])
    c.set(3, 4, kuro[2]); c.set(28, 4, kuro[1])  # molded corner caps
    # Sunlit 3/4 top bezel surface (y=5)
    for x in range(4, 28):
        c.set(x, 5, steel[6] if x < 16 else (steel[5] if x < 23 else steel[4]))
    c.set(3, 5, steel[5]); c.set(28, 5, steel[3])
    # Front lip of top frame (y=6)
    for x in range(4, 28):
        c.set(x, 6, steel[4] if x < 18 else steel[3])
    c.set(3, 6, kuro[3]); c.set(28, 6, kuro[1])

    # Left & Right vertical aluminum stiles (y=7..27)
    for y in range(7, 28):
        c.set(3, y, steel[2] if y < 20 else steel[1])
        c.set(4, y, steel[6] if y < 16 else steel[5])
        c.set(27, y, steel[4] if y < 16 else steel[3])
        c.set(28, y, steel[1] if y < 18 else kuro[1])

    # Side swivel clamp knobs (y=16..18) at x=2 and x=29
    c.set(2, 16, steel[4]); c.set(2, 17, kuro[2]); c.set(2, 18, kuro[1])
    c.set(29, 16, steel[3]); c.set(29, 17, kuro[1]); c.set(29, 18, kuro[0])

    # --- Glossy Porcelain-White Board Surface (x=5..26, y=7..27) ---
    for y in range(7, 28):
        for x in range(5, 27):
            if y == 7 or x == 5:
                # Crisp recessed frame inner shadow
                c.set(x, y, cw[3] if (x + y < 22) else cw[2])
            else:
                s = x + y
                if s < 23:
                    col = white[6]
                elif 25 <= s <= 28:
                    # Subtle diagonal glossy porcelain sheen
                    col = white[6]
                elif s < 38:
                    col = white[5] if ((x + y) % 3 != 0) else cw[5]
                elif s < 45:
                    col = cw[5]
                else:
                    col = cw[4]
                c.set(x, y, col)

    # --- Colored Marker Diagrams (NO text/letters, NO arrows!) ---
    # 1) Upper-left: Clean multi-segment trend line chart (x=7..14, y=9..14)
    c.vline(7, 9, 14, cw[2])
    c.hline(7, 14, 14, cw[2])
    line_pts = [
        (8, 13, blue[3]), (9, 12, blue[3]), (10, 11, navy[3]),
        (11, 12, blue[3]), (12, 11, blue[3]), (13, 10, navy[3]), (14, 9, blue[2]),
    ]
    for lx, ly, lcol in line_pts:
        c.set(lx, ly, lcol)
    # Crisp colored data node dots (no arrowheads)
    c.set(8, 13, red[3])
    c.set(10, 11, teal[3])
    c.set(14, 9, red[3])

    # 2) Lower-left: Clean horizontal color legend bars (x=7..12, y=17..23)
    c.hline(7, 12, 17, red[3]); c.set(7, 17, red[4])
    c.hline(7, 11, 20, navy[3]); c.set(7, 20, blue[4])
    c.hline(7, 10, 23, teal[3]); c.set(7, 23, grn[4])

    # 3) Upper-right: Pinned memo note + colored round magnets (x=18..24, y=9..12)
    c.set(18, 9, blue[4])    # blue magnet
    c.set(18, 11, grn[4])    # green magnet
    # Small yellow sticky/memo note pinned by red magnet
    c.rect(20, 9, 24, 11, yel[5])
    c.hline(20, 24, 11, cream[4])
    c.hline(21, 24, 12, cw[3])  # note drop shadow
    c.set(22, 9, red[3])        # round red magnet holding note

    # 4) Right / Bottom-right: 4-Column Colored Bar Graph (x=14..25, y=15..25)
    # Matching legacy layout with rich 2px shaded bars + baseline
    # Bar 1: Red (x=15..16, y=20..24)
    c.vline(15, 20, 24, red[4]); c.vline(16, 20, 24, red[2]); c.set(15, 20, red[5])
    # Bar 2: Blue (x=18..19, y=17..24)
    c.vline(18, 17, 24, blue[4]); c.vline(19, 17, 24, blue[2]); c.set(18, 17, blue[5])
    # Bar 3: Green (x=21..22, y=21..24)
    c.vline(21, 21, 24, grn[4]); c.vline(22, 21, 24, grn[2]); c.set(21, 21, grn[5])
    # Bar 4: Coral/Orange (x=24..25, y=15..24)
    c.vline(24, 15, 24, org[4]); c.vline(25, 15, 24, red[3]); c.set(24, 15, org[5])
    # Crisp chart baseline (y=25, x=14..25)
    c.hline(14, 25, 25, navy[2])

    # --- Protruding 3/4 Marker Tray / Pen Ledge (y=28..30, x=2..29) ---
    # Back trough seam & resting eraser + colored dry-erase markers (y=27..28)
    c.hline(3, 28, 28, steel[2])
    # Magnetic whiteboard eraser (x=6..9, y=27..28)
    c.hline(6, 9, 27, org[4]); c.set(6, 27, yel[4])
    c.hline(6, 9, 28, kuro[1])
    # Resting red, blue, and dark markers in tray
    c.set(11, 28, red[3]); c.set(12, 28, white[6]); c.set(13, 28, white[4])
    c.set(15, 28, blue[3]); c.set(16, 28, white[6]); c.set(17, 28, white[4])
    c.set(20, 28, grn[3]); c.set(21, 28, white[5])

    # Protruding 3/4 tray top lip (y=29) & shaded front fascia (y=30)
    for x in range(3, 29):
        c.set(x, 29, steel[6] if x < 18 else steel[5])
        c.set(x, 30, steel[3] if x < 16 else steel[2])
    c.set(2, 29, kuro[3]); c.set(2, 30, kuro[1])
    c.set(29, 29, kuro[2]); c.set(29, 30, kuro[0])

    return c.save("jp-ogv2-in-of-whiteboard.png")


# =============================================================================
# 2. jp-ogv2-in-oshiire.png (32x32, 2x2) - Built-In Japanese Oshiire Closet
# =============================================================================
def gen_oshiire() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari, straw = R["cream"], R["kinari"], R["straw"]
    white, cw = R["white"], R["coolwhite"]
    navy, blue, red, aka = R["navy"], R["blue"], R["red"], R["aka"]

    # --- Ground & Wall Contact Shadow (bottom y=30..31 & right x=30) ---
    for y in range(29, 32):
        for x in range(3, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(4, 30):
        c.shadow(30, y, inner=(y >= 16))

    # --- Outer Timber Frame & 3/4 Top Wooden Crown Ledge (x=2..29, y=2..29) ---
    # 3/4 Top timber crown/lintel (y=2..5)
    c.hline(3, 28, 2, dw[1])
    c.set(2, 2, dw[0]); c.set(29, 2, dw[0])
    for x in range(3, 29):
        # Sunlit top cedar plane (y=3)
        c.set(x, 3, cedar[5] if (x < 18 and x % 5 != 0) else (cedar[6] if x < 12 else cedar[4]))
        # Crisp sunlit front-top lintel bevel (y=4)
        c.set(x, 4, cedar[6] if x < 19 else cedar[5])
        # Upper lintel front face & sliding track groove (y=5)
        c.set(x, 5, wood[3] if x < 16 else wood[2])
    c.set(2, 3, wood[2]); c.set(29, 3, dw[1])
    c.set(2, 4, cedar[4]); c.set(29, 4, wood[2])
    c.set(2, 5, wood[2]); c.set(29, 5, dw[0])

    # Left & Right vertical posts (hashira, x=2..3 and x=28..29, y=6..28)
    for y in range(6, 29):
        c.set(2, y, dw[1] if y < 22 else dw[0])
        c.set(3, y, cedar[4] if (y % 4 != 0) else wood[4])
        c.set(28, y, wood[3] if (y % 5 != 0) else wood[2])
        c.set(29, y, dw[0])

    # Center vertical mullion post (nakabashira, x=15..16, y=6..28)
    for y in range(6, 29):
        c.set(15, y, wood[4] if y < 16 else wood[3])
        c.set(16, y, dw[2] if y < 16 else wood[2])

    # Helper to paint textured traditional Japanese washi/karakami fusuma panel
    def paint_fusuma(x0: int, y0: int, x1: int, y1: int, pull_side: str) -> None:
        # Thin inner cedar frame stile around the fusuma leaf
        c.rect(x0, y0, x1, y1, cedar[3])
        c.hline(x0, x1, y0, wood[2])       # recessed track shadow at top
        c.hline(x0, x1, y1, wood[3])       # bottom rail
        c.vline(x0, y0, y1, cedar[4])      # lit left stile
        c.vline(x1, y0, y1, wood[2])       # shaded right stile

        # Textured cream/kinari washi paper interior
        ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        for y in range(iy0, iy1 + 1):
            is_lower_motif = (y >= iy1 - 2)
            for x in range(ix0, ix1 + 1):
                if is_lower_motif:
                    # Delicate woven sand/gold mist band along lower third of fusuma
                    if (x + y) % 2 == 0:
                        col = cream[3] if y == iy1 else cream[4]
                    else:
                        col = straw[4] if x < (ix0 + ix1) // 2 else kinari[3]
                else:
                    s = (x - ix0) + (y - iy0)
                    if s < 5:
                        col = cream[6]
                    elif s < 11:
                        col = cream[5] if ((x * 3 + y) % 4 != 0) else kinari[5]
                    else:
                        col = cream[4] if ((x + y) % 3 != 0) else kinari[3]
                c.set(x, y, col)

        # Recessed dark-lacquer hikite finger pull
        py = (iy0 + iy1) // 2
        px = (ix1 - 1) if pull_side == "right" else (ix0 + 1)
        c.set(px, py - 1, cha[2])
        c.set(px, py, dw[0])
        c.set(px, py + 1, dw[1])
        # Subtle brass/wood rim glint next to pull
        c.set(px - 1 if pull_side == "right" else px + 1, py, cream[3])

    # --- Upper-Left Bay: Closed Upper Cupboard Fusuma (x=4..14, y=6..14) ---
    paint_fusuma(4, 6, 14, 14, pull_side="right")

    # --- Upper-Right Bay: OPEN Closet Revealing Stacked Japanese Futons (x=17..27, y=6..14) ---
    # Deep recessed closet ceiling & back wall shadow
    c.rect(17, 6, 27, 14, dw[0])
    c.hline(17, 27, 7, dw[1])
    # 3/4 inner left wall thickness & slid-back door edge at x=17
    c.vline(17, 6, 14, wood[1])
    c.vline(18, 7, 9, dw[1])

    # Stacked Folded Futon Bedding (x=18..27, y=8..14):
    # 1) Top Layer (y=8..10): Plump folded white cotton shikibuton + 3/4 top surface!
    c.hline(19, 26, 8, cw[4])         # 3/4 receding top plane of white futon
    c.hline(19, 23, 8, white[5])      # lit left half of top plane
    c.hline(18, 26, 9, white[6])      # puffy rounded front fold highlight
    c.set(18, 9, white[5]); c.set(26, 9, cw[4])
    c.hline(18, 26, 10, cw[3])        # soft fold underside crease
    c.set(18, 10, white[4]); c.set(22, 10, cw[4])

    # 2) Middle Layer (y=11..12): Indigo patterned kakebuton quilt
    c.hline(18, 26, 11, blue[3])
    c.set(18, 11, blue[4]); c.set(20, 11, white[5]); c.set(23, 11, blue[4]); c.set(25, 11, white[5])
    c.hline(18, 26, 12, navy[2])
    c.set(19, 12, navy[3]); c.set(26, 12, navy[1])

    # 3) Bottom Layer (y=13..14): Crimson/vermilion quilted blanket resting on shelf
    c.hline(18, 26, 13, red[3])
    c.set(18, 13, red[4]); c.set(21, 13, aka[6]); c.set(24, 13, aka[5])  # woven gold-thread dots
    c.hline(18, 26, 14, red[1])
    c.set(19, 14, red[2]); c.set(23, 14, red[2])

    # --- Protruding 3/4 Middle Shelf (nakadana, y=15..17, x=3..28) ---
    for x in range(3, 28):
        # 3/4 top lip of middle shelf
        c.set(x, 15, cedar[6] if (16 < x < 26 or x < 10) else cedar[5])
        # Front vertical timber face of middle shelf
        c.set(x, 16, wood[4] if x < 17 else wood[3])
    # Overhang cast shadow onto lower fusuma doors (y=17)
    c.hline(4, 14, 17, dw[1])
    c.hline(17, 27, 17, dw[1])

    # --- Lower Tier: Pair of Closed Fusuma Doors (y=18..27) ---
    paint_fusuma(4, 18, 14, 27, pull_side="right")
    paint_fusuma(17, 18, 27, 27, pull_side="left")

    # --- Bottom Grooved Wooden Track Sill (shikii, y=28..29, x=2..29) ---
    for x in range(3, 29):
        c.set(x, 28, cedar[5] if x < 17 else cedar[4])
        c.set(x, 29, dw[1] if x < 18 else dw[0])
    c.set(2, 28, wood[2]); c.set(29, 28, dw[0])
    c.set(2, 29, dw[1]); c.set(29, 29, dw[0])

    return c.save("jp-ogv2-in-oshiire.png")


# =============================================================================
# 3. jp-ogv2-in-ox-desk-wagon.png (16x16, 1x1) - Under-Desk Mobile Wagon
# =============================================================================
def gen_desk_wagon() -> Path:
    c = Canvas(16, 16)
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    navy, blue, red, yel = R["navy"], R["blue"], R["red"], R["yellow"]

    # --- Ground contact shadow (y=14..15 & right edge x=14) ---
    for x in range(3, 15):
        c.shadow(x, 15, inner=(4 <= x <= 12))
    for y in range(4, 15):
        c.shadow(14, y, inner=(y >= 12))

    # --- 3/4 White Powder-Coated Steel Top Surface (x=2..13, y=1..6) ---
    c.hline(3, 12, 1, steel[2])
    c.set(2, 2, steel[2]); c.set(13, 2, steel[1])
    for y in range(2, 6):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, steel[3] if y < 5 else steel[2])
            elif x == 13:
                c.set(x, y, steel[1])
            else:
                c.set(x, y, white[6] if (x + y < 11) else (white[5] if x < 10 else cw[4]))
    # Sunlit front-top steel bevel lip (y=6)
    for x in range(3, 13):
        c.set(x, 6, white[6] if x < 10 else cw[5])
    c.set(2, 6, steel[3]); c.set(13, 6, steel[1])

    # --- Pen Case / Stationery Tray on Top Surface (x=4..11, y=2..5) ---
    # Compact navy-blue pen case/tray with colorful pen caps peeking on right
    c.hline(4, 9, 2, blue[4])
    c.set(10, 2, steel[3])
    c.set(4, 3, navy[3]); c.set(5, 3, blue[3]); c.set(6, 3, white[6]); c.set(7, 3, white[5])
    c.set(8, 3, yel[4]); c.set(9, 3, blue[2]); c.set(10, 3, red[4])  # red marker/pen cap!
    c.hline(4, 10, 4, navy[1])
    c.set(10, 4, red[2])
    # Subtle 1px drop shadow of pen case on white steel top
    c.hline(5, 11, 5, cw[3])

    # --- Front Vertical Face: 3 Drawers + Recessed Pull Lines (y=7..13, x=2..13) ---
    for y in range(7, 13):
        c.set(2, y, steel[2])
        c.set(13, y, steel[1] if y < 10 else kuro[1])

    # Drawer 1 (top shallow drawer, y=7..8) + lock cylinder on right
    for x in range(3, 13):
        c.set(x, 7, white[5] if x < 9 else cw[4])
        c.set(x, 8, cw[4] if x < 9 else cw[3])
    c.hline(6, 9, 7, steel[3])       # recessed pull shadow
    c.hline(6, 9, 8, steel[5])       # brushed aluminum pull lip
    c.set(11, 7, kuro[2])            # cylinder keyhole dot!

    # Drawer 2 (middle shallow drawer, y=9..10)
    c.hline(3, 12, 9, cw[2])         # drawer gap seam
    c.hline(6, 9, 9, steel[2])       # recessed handle pocket
    for x in range(3, 13):
        c.set(x, 10, cw[4] if x < 9 else cw[3])
    c.hline(6, 9, 10, steel[5])      # handle highlight

    # Drawer 3 (bottom deeper file drawer, y=11..13)
    c.hline(3, 12, 11, cw[2])        # drawer gap seam
    c.hline(6, 9, 11, steel[2])      # recessed handle pocket
    for x in range(3, 13):
        c.set(x, 12, cw[3] if x < 9 else cw[2])
    c.hline(6, 9, 12, steel[4])      # handle highlight
    c.hline(2, 13, 13, steel[1])     # bottom steel chassis edge

    # --- Compact Twin-Wheel Swivel Casters Underneath (y=14) ---
    # Left caster (x=3..4) & Right caster (x=11..12)
    c.set(3, 14, kuro[3]); c.set(4, 14, kuro[1])
    c.set(11, 14, kuro[2]); c.set(12, 14, kuro[0])
    # Under-chassis shadow between casters
    for x in range(5, 11):
        c.shadow(x, 14, inner=True)
    c.shadow(13, 14, inner=True)

    return c.save("jp-ogv2-in-ox-desk-wagon.png")


# =============================================================================
# 4. jp-ogv2-in-ox-projector-screen.png (32x32, 2x2) - Ceiling Projector Screen
# =============================================================================
def gen_projector_screen() -> Path:
    c = Canvas(32, 32)
    white, cw, steel, kuro, ink = R["white"], R["coolwhite"], R["steel"], R["kuro"], R["ink"]

    # --- Subtle Wall Depth Shadow (right of housing, screen & below weight bar) ---
    for y in range(3, 9):
        c.shadow(30, y, inner=False)
    for y in range(9, 26):
        c.shadow(28, y, inner=(y >= 16))
    for x in range(4, 30):
        c.shadow(x, 28, inner=(5 <= x <= 28))
    c.shadow(18, 29, inner=False)
    c.shadow(17, 30, inner=False)

    # --- Ceiling/Wall Mounting Brackets (y=1..2, x=5..6 & x=25..26) ---
    for bx in (5, 25):
        c.set(bx, 1, steel[4]); c.set(bx + 1, 1, kuro[2])

    # --- Top Cylindrical Roller Case (x=2..29, y=2..7: bright top, shaded underside) ---
    # Dark molded end caps (x=2..3 and x=28..29)
    for y in range(2, 8):
        c.set(2, y, kuro[2] if y < 5 else kuro[1])
        c.set(3, y, kuro[3] if y == 3 else (kuro[2] if y < 6 else kuro[0]))
        c.set(28, y, kuro[2] if y == 3 else (kuro[1] if y < 6 else kuro[0]))
        c.set(29, y, kuro[1] if y < 5 else kuro[0])

    # Cylindrical enameled steel barrel (x=4..27, y=2..7)
    for x in range(4, 28):
        c.set(x, 2, steel[3] if x < 20 else steel[2])                 # top-back contour
        c.set(x, 3, white[6] if x < 22 else cw[5])                    # sunlit upper facet
        c.set(x, 4, white[6] if x < 16 else (white[5] if x < 24 else cw[4]))  # specular ridge
        c.set(x, 5, cw[4] if x < 18 else cw[3])                       # lower front curve
        c.set(x, 6, steel[5] if x < 14 else steel[4])                 # shaded underside curve
        c.set(x, 7, kuro[1] if x < 20 else kuro[0])                   # deep slot shadow

    # --- Black-Bordered Matte White Projection Fabric (x=4..27, y=8..24) ---
    # Top black leader drop (y=8..9)
    c.hline(4, 27, 8, kuro[0])   # cast shadow from cylindrical housing
    c.hline(4, 27, 9, kuro[1])
    c.set(4, 9, kuro[2])

    # Left & Right matte dark masking borders (x=4..5 and x=26..27, y=8..24)
    for y in range(8, 25):
        c.set(4, y, kuro[2] if y < 19 else kuro[1])
        c.set(5, y, kuro[1])
        c.set(26, y, kuro[1])
        c.set(27, y, kuro[0])

    # Bottom masking border (y=24)
    c.hline(4, 27, 24, kuro[1])
    c.set(27, 24, kuro[0])

    # Luminous Matte-White Viewing Area (x=6..25, y=10..23)
    for y in range(10, 24):
        for x in range(6, 26):
            if y == 10:
                c.set(x, y, cw[3] if x >= 22 else cw[4])
            elif x == 6:
                c.set(x, y, cw[4] if y < 18 else cw[5])
            elif x >= 24:
                # Gentle right-side fabric roll curl shading
                c.set(x, y, cw[3] if x == 25 else cw[4])
            elif x == 23 and y > 13:
                c.set(x, y, cw[4])
            else:
                s = x + y
                if 19 <= s <= 28:
                    col = white[6]
                elif s < 19:
                    col = white[6] if ((x + y) % 3 != 0) else white[5]
                elif s < 36:
                    col = white[5] if ((x * 2 + y) % 3 != 0) else cw[5]
                else:
                    col = cw[5]
                c.set(x, y, col)

    # --- Bottom Weighted Tension Bar & Pull Ring (y=25..30) ---
    # Cylindrical aluminum weight bar (x=3..28, y=25..27)
    c.set(3, 25, kuro[2]); c.set(3, 26, kuro[2]); c.set(3, 27, kuro[1])
    c.set(28, 25, kuro[1]); c.set(28, 26, kuro[1]); c.set(28, 27, kuro[0])
    for x in range(4, 28):
        c.set(x, 25, steel[6] if x < 19 else steel[5])   # bright 3/4 top edge
        c.set(x, 26, steel[4] if x < 19 else steel[3])   # front face
        c.set(x, 27, steel[1] if x < 19 else kuro[1])    # underside

    # Center metal pull handle ring & clasp (x=14..17, y=27..30)
    c.set(15, 27, steel[5]); c.set(16, 27, steel[3])
    c.set(14, 28, steel[4]); c.set(15, 28, steel[6]); c.set(16, 28, steel[5]); c.set(17, 28, steel[2])
    c.set(14, 29, steel[4]); c.set(15, 29, ink[1]);   c.set(16, 29, ink[1]);   c.set(17, 29, steel[2])
    c.set(15, 30, steel[5]); c.set(16, 30, steel[3])

    return c.save("jp-ogv2-in-ox-projector-screen.png")


# =============================================================================
# 5. jp-ogv2-in-ox-security-desk.png (32x32, 2x2) - Lobby Security Guard Desk
# =============================================================================
def gen_security_desk() -> Path:
    c = Canvas(32, 32)
    conc, pave, cw, white = R["concrete"], R["pavement"], R["coolwhite"], R["white"]
    steel, kuro = R["steel"], R["kuro"]
    dw, wood, cedar, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    red, grn, blue = R["red"], R["green"], R["blue"]

    # --- Ground Contact Shadow (bottom y=29..31 & right x=30) ---
    for y in range(29, 32):
        for x in range(3, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(13, 30):
        c.shadow(30, y, inner=(y >= 22))

    # --- 3/4 Light-Gray Polished Stone Countertop (x=2..29, y=11..19) ---
    c.hline(3, 28, 11, pave[2])
    for y in range(12, 18):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, conc[3] if y < 16 else conc[2])
            elif x == 29:
                c.set(x, y, conc[1])
            else:
                # Subtle natural light-gray granite mottling
                if (x * 5 + y * 3) % 11 == 0:
                    col = conc[4]
                elif x + y < 26:
                    col = cw[5] if ((x + y) % 3 != 0) else conc[6]
                elif x > 23:
                    col = conc[5] if ((x + y) % 2 == 0) else cw[3]
                else:
                    col = cw[4] if ((x + y) % 2 == 0) else conc[6]
                c.set(x, y, col)

    # Sunlit front stone bullnose bevel (y=18) & thick slab lip (y=19)
    for x in range(3, 29):
        c.set(x, 18, white[5] if x < 18 else conc[6])
        c.set(x, 19, conc[4] if x < 19 else conc[3])
    c.set(2, 18, conc[4]); c.set(29, 18, conc[2])
    c.set(2, 19, conc[2]); c.set(29, 19, conc[1])

    # --- North Edge: Twin CCTV Surveillance Monitors — Rear 3/4 View (y=4..14) ---
    # Monitor 1: x=4..13, Monitor 2: x=14..23
    for mx0 in (4, 14):
        mx1 = mx0 + 9
        # Top-back outer edge (y=4) & 3/4 top bezel thickness (y=5)
        c.hline(mx0 + 1, mx1 - 1, 4, kuro[1])
        for x in range(mx0, mx1 + 1):
            if x in (mx0, mx1):
                c.set(x, 5, kuro[2] if x == mx0 else kuro[0])
            else:
                c.set(x, 5, kuro[4] if x < mx0 + 6 else kuro[3])

        # Molded dark-charcoal rear monitor shell (y=6..11)
        for y in range(6, 12):
            for x in range(mx0, mx1 + 1):
                if x == mx0:
                    c.set(x, y, kuro[3] if y < 9 else kuro[2])
                elif x == mx1:
                    c.set(x, y, kuro[0])
                elif y == 11:
                    c.set(x, y, kuro[0])
                elif y == 7 and (mx0 + 2 <= x <= mx1 - 2):
                    # Horizontal cooling louver vents on rear casing
                    c.set(x, y, kuro[0] if x % 2 == 0 else kuro[2])
                else:
                    c.set(x, y, kuro[2] if x < mx0 + 5 else kuro[1])

        # Raised VESA spine & heavy monitor stand neck + base on stone counter (y=8..13)
        sx = mx0 + 4
        for y in range(8, 13):
            c.set(sx, y, kuro[3])
            c.set(sx + 1, y, kuro[1])
        # Stand foot resting on stone (y=13) + cast shadow
        c.hline(sx - 1, sx + 2, 13, kuro[1])
        c.set(sx - 1, 13, kuro[2])
        c.hline(sx, sx + 3, 14, conc[3])

    # Guard's compact dark console keyboard peeking in front of left monitor (x=5..12, y=15..16)
    c.hline(5, 12, 15, kuro[2])
    c.set(6, 15, steel[3]); c.set(8, 15, steel[3]); c.set(10, 15, steel[3])
    c.hline(5, 12, 16, kuro[1])

    # --- Visitor Sign-In Clipboard / Log Pad (x=15..21, y=14..17) ---
    c.rect(15, 14, 21, 17, cedar[4])
    c.vline(21, 14, 17, wood[3])
    c.hline(15, 21, 17, wood[3])
    # Crisp white log sheet & silver metal clip at top
    c.rect(16, 15, 20, 16, white[6])
    c.set(17, 15, cw[3]); c.set(18, 15, cw[3]); c.set(19, 15, cw[3])  # ruled lines
    c.set(17, 16, cw[3]); c.set(18, 16, cw[3])
    c.hline(17, 19, 14, steel[6]); c.set(19, 14, steel[4])            # clipboard clip
    # Ballpoint pen beside clipboard (x=22, y=15..17)
    c.set(22, 15, blue[3]); c.set(22, 16, blue[2]); c.set(22, 17, steel[5])

    # --- Security Transceiver / Walkie-Talkie with Antenna (x=24..27, y=6..17) ---
    # Whip antenna rising on right with red/orange tip cap
    c.set(26, 6, red[4])
    c.set(26, 7, red[3])
    c.vline(26, 8, 11, kuro[1])
    c.set(24, 11, kuro[3])  # rotary channel knob
    # Rugged handheld radio body (x=24..27, y=12..16)
    for y in range(12, 17):
        c.set(24, y, kuro[3] if y < 15 else kuro[2])
        c.set(25, y, kuro[2] if y % 2 == 0 else kuro[1])
        c.set(26, y, kuro[1])
        c.set(27, y, kuro[0])
    # Glowing green ready/receive LED!
    c.set(26, 14, grn[4])
    # Desktop charging cradle base (x=23..27, y=16..17)
    c.hline(23, 27, 16, kuro[2]); c.set(27, 16, kuro[0])
    c.hline(23, 27, 17, kuro[0])

    # --- Front Vertical Apron: Dark Wood Vertical Grain & Baseboard (y=20..29, x=2..29) ---
    # Deep counter overhang shadow (y=20)
    c.hline(2, 29, 20, dw[0])

    # Corner dark-walnut pilasters (x=2..3 and x=28..29, y=21..26)
    for y in range(21, 27):
        c.set(2, y, dw[2])
        c.set(3, y, dw[4] if y < 25 else dw[3])
        c.set(28, y, dw[2])
        c.set(29, y, dw[0])

    # 6 Fluted vertical dark-wood staves (x=4..27, y=21..26, 4px rhythm)
    for sx in range(4, 28, 4):
        lit_left = sx < 18
        for y in range(21, 27):
            # Deep vertical groove at sx
            c.set(sx, y, dw[1] if y < 25 else dw[0])
            # Lit wood-grain shoulder at sx+1
            c.set(sx + 1, y, cha[3] if (lit_left and y < 24) else dw[4])
            # Rich walnut mid-grain at sx+2
            c.set(sx + 2, y, dw[4] if ((sx + y) % 3 == 0 and lit_left) else dw[3])
            # Shaded stave edge at sx+3
            c.set(sx + 3, y, dw[2])

    # Recessed Dark Slate/Steel Kickplate Baseboard (걸레받이, y=27..29, x=2..29)
    for x in range(2, 30):
        c.set(x, 27, kuro[2] if x < 16 else kuro[1])
        c.set(x, 28, kuro[1] if x < 14 else kuro[0])
        c.set(x, 29, kuro[0])

    return c.save("jp-ogv2-in-ox-security-desk.png")


# =============================================================================
# 6. jp-ogv2-in-ox-standing-table.png (32x32, 2x2) - High Standing Table
# =============================================================================
def gen_standing_table() -> Path:
    c = Canvas(32, 32)
    white, cw, conc = R["white"], R["coolwhite"], R["concrete"]
    steel, kuro = R["steel"], R["kuro"]
    cream, yel, navy, blue, teal, dw, wood = (
        R["cream"], R["yellow"], R["navy"], R["blue"], R["teal"], R["darkwood"], R["wood"]
    )

    # --- Ground Contact Shadow under both sled feet & high frame (y=29..31) ---
    for fx0, fx1 in [(3, 12), (20, 29)]:
        for y in range(29, 32):
            for x in range(fx0, fx1 + 1):
                if y == 31 and (x == fx0 or x == fx1):
                    continue
                c.shadow(x, y, inner=(y <= 30 and fx0 < x < fx1))
    # Subtle soft floor shadow connecting the two legs
    for x in range(12, 21):
        c.shadow(x, 30, inner=False)

    # --- Tall Black Steel Legs, Footrest Bar & 3/4 Sled Bases (y=15..29) ---
    # Under-table black steel apron beam (y=15, x=4..27)
    c.hline(4, 27, 15, kuro[1])
    c.hline(5, 14, 15, kuro[2])

    # Left vertical black-steel leg (x=6..8, y=16..26) & Right leg (x=23..25, y=16..26)
    for y in range(16, 27):
        # Left column
        c.set(6, y, kuro[1])
        c.set(7, y, kuro[3] if y < 23 else kuro[2])  # crisp powder-coated steel sheen
        c.set(8, y, kuro[0])
        # Right column
        c.set(23, y, kuro[1])
        c.set(24, y, kuro[3] if y < 22 else kuro[2])
        c.set(25, y, kuro[0])
    # Top shadow right under apron
    c.hline(6, 8, 16, kuro[0])
    c.hline(23, 25, 16, kuro[0])

    # Horizontal Tubular Footrest Bar (발 받침 봉, y=23..24, x=8..23)
    c.set(8, 23, kuro[2]); c.set(8, 24, kuro[0])
    c.set(23, 23, kuro[2]); c.set(23, 24, kuro[0])
    for x in range(9, 23):
        c.set(x, 23, steel[5] if x < 17 else steel[4])   # brushed steel top glint
        c.set(x, 24, kuro[2] if x < 17 else kuro[1])     # dark steel underside

    # 3/4 Black Steel T-Base Sled Feet (y=27..29, left x=3..11, right x=20..28)
    for bx0, bx1, is_left in [(3, 11, True), (20, 28, False)]:
        # 3/4 sunlit top plane of black steel foot (y=27)
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1):
                c.set(x, 27, kuro[2] if x == bx0 else kuro[1])
            else:
                c.set(x, 27, kuro[4] if (is_left and x < bx0 + 6) else kuro[3])
        # Front vertical edge of steel foot (y=28)
        for x in range(bx0, bx1 + 1):
            c.set(x, 28, kuro[2] if (x < bx0 + 5 and is_left) else kuro[1])
        c.set(bx1, 28, kuro[0])
        # Leveling rubber floor glides at ends (y=29)
        c.set(bx0 + 1, 29, kuro[0]); c.set(bx0 + 2, 29, kuro[1])
        c.set(bx1 - 2, 29, kuro[1]); c.set(bx1 - 1, 29, kuro[0])

    # --- Wide 3/4 White Melamine Tabletop & Thick Front Edge (x=2..29, y=3..14) ---
    c.hline(3, 28, 3, steel[2])
    for y in range(4, 12):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, steel[3] if y < 9 else steel[2])
            elif x == 29:
                c.set(x, y, steel[1])
            else:
                s = x + y
                if s < 20:
                    col = white[6]
                elif s < 32:
                    col = white[5] if ((x + y) % 3 != 0) else cw[5]
                else:
                    col = cw[4]
                c.set(x, y, col)

    # Crisp sunlit front-top bevel (y=12) + Thick laminated front edge (y=13..14)
    for x in range(3, 29):
        c.set(x, 12, white[6] if x < 20 else white[5])
        c.set(x, 13, cw[4] if x < 18 else cw[3])
        c.set(x, 14, conc[5] if x < 17 else steel[4])
    c.set(2, 12, steel[4]); c.set(29, 12, steel[2])
    c.set(2, 13, steel[3]); c.set(29, 13, steel[1])
    c.set(2, 14, steel[2]); c.set(29, 14, kuro[1])

    # --- Props on Tabletop: Open Work Notebook + Pen & Ceramic Coffee Mug ---
    # 1) Open Two-Page Work Notebook (x=5..15, y=5..10)
    c.rect(5, 6, 15, 10, navy[2])           # dark-blue cover overhang & bottom edge
    c.vline(15, 6, 10, navy[1])
    c.rect(6, 5, 14, 9, cream[6])           # open ivory pages
    # Center spiral spine (x=10, y=5..9)
    for sy in range(5, 10):
        c.set(10, sy, steel[3] if sy % 2 == 1 else cream[3])
    # Neat ruled header & lines on left/right pages (no text)
    c.hline(7, 9, 6, blue[4])
    c.hline(7, 9, 8, cw[3])
    c.hline(11, 13, 6, cw[3])
    c.hline(11, 13, 8, cw[3])
    # Yellow sticky tab protruding on right page + pen resting beside notebook
    c.set(15, 7, yel[4])
    c.set(17, 6, steel[5]); c.set(17, 7, navy[3]); c.set(17, 8, navy[2]); c.set(17, 9, steel[4])

    # 2) Ceramic Coffee Mug with Dark Roasted Coffee & Handle on Cork Coaster (x=21..26, y=5..10)
    # Warm cork/wood coaster & tabletop shadow (y=10, x=21..25)
    c.hline(21, 24, 10, R["cedar"][4])
    c.set(25, 10, cw[2])
    # Top oval ceramic rim & rich dark coffee inside (y=5..6)
    c.set(21, 5, teal[3]); c.set(22, 5, teal[4]); c.set(23, 5, teal[3]); c.set(24, 5, teal[2])
    c.set(21, 6, teal[4]); c.set(22, 6, dw[0]);   c.set(23, 6, wood[2]); c.set(24, 6, teal[2])
    # Front lip glint + glazed ceramic cylinder body (y=7..9)
    c.set(21, 7, teal[5]); c.set(22, 7, white[6]); c.set(23, 7, teal[4]); c.set(24, 7, teal[2])
    c.set(21, 8, teal[4]); c.set(22, 8, teal[4]);  c.set(23, 8, teal[3]); c.set(24, 8, teal[1])
    c.set(21, 9, teal[3]); c.set(22, 9, teal[2]);  c.set(23, 9, teal[2]); c.set(24, 9, teal[0])
    # Curved mug handle on right (x=25, y=6..8)
    c.set(25, 6, teal[3]); c.set(25, 7, cw[3]); c.set(25, 8, teal[1])

    return c.save("jp-ogv2-in-ox-standing-table.png")


def main() -> None:
    generated = [
        gen_whiteboard(),
        gen_oshiire(),
        gen_desk_wagon(),
        gen_projector_screen(),
        gen_security_desk(),
        gen_standing_table(),
    ]
    for p in generated:
        im = Image.open(p)
        print(f"Generated {p.name:36s} {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
