#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b06_prop-iron.

Generates 6 Gold-standard 3/4 top-down RPG objects for `jp-city`:
  1. jp-ogv2-prop-iron-stair-r.png     (32x64, 2x4) - Japanese apartment exterior steel staircase
  2. jp-ogv2-prop-maid-flyer-stand.png (16x16, 1x1) - Akihabara pastel pink/white maid cafe A-frame flyer stand
  3. jp-ogv2-prop-metro-exit.png       (64x64, 4x4) - Tokyo Metro street subway exit pavilion
  4. jp-ogv2-prop-nakamise-back-0.png  (80x96, 5x6) - Asakusa Nakamise wagashi & souvenir stall
  5. jp-ogv2-prop-nakamise-back-1.png  (80x96, 5x6) - Asakusa Nakamise fans, daruma, geta & matcha stall
  6. jp-ogv2-prop-nakamise-back-2.png  (80x96, 5x6) - Asakusa Nakamise ningyo-yaki & senbei live-grill stall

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
Color = tuple[int, int, int, int]


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def bitmap(self, x0: int, y0: int, rows: list[str], col: Color, shadow_col: Color | None = None) -> None:
        """Render a crisp 1-bit character/glyph bitmap with optional 1px bottom-right shadow."""
        if shadow_col is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow_col)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.set(x0 + dx, y0 + dy, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-prop-iron-stair-r.png (32x64, 2x4)
#    Japanese Apartment Exterior Steel Staircase (Mirrored -r Switchback)
# =============================================================================
def gen_iron_stair_r() -> Path:
    c = Canvas(32, 64)
    steel, tile, kuro = R["steel"], R["tile"], R["kuro"]
    conc, cw = R["concrete"], R["coolwhite"]
    brk, org = R["brick"], R["orange"]

    # --- Grounded bottom-right shadow under structure & concrete pad ---
    for y in range(57, 63):
        for x in range(3, 31):
            if y == 62 and (x < 6 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 60 and x <= 29))
    for y in range(49, 58):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    # --- Structural Steel Support Frame & Under-Stair Cross Bracing ---
    # Rear-left column (x=2..3, y=5..58), Center column (x=14..15, y=13..57), Rear-right column (x=26..27, y=5..57)
    for px, y_top, y_bot, lit_c, shd_c in [
        (2, 6, 57, tile[3], tile[1]),
        (14, 13, 57, steel[2], steel[1]),
        (26, 5, 57, tile[2], steel[0]),
    ]:
        c.vline(px, y_top, y_bot, lit_c)
        c.vline(px + 1, y_top, y_bot, shd_c)
    c.vline(1, 7, 57, steel[0])     # left outer steel edge + wall anchor flange
    c.vline(28, 6, 56, steel[0])    # right outer steel edge
    # Wall anchor bolts along left side (building attachment side for -r)
    for wy in (10, 22, 34, 46, 55):
        c.set(1, wy, steel[4])
        c.set(2, wy, steel[5])

    # Horizontal steel tie beams & X-bracing rods in recessed back cavity (x=4..25)
    c.hline(4, 25, 25, kuro[2])
    c.hline(4, 25, 45, kuro[1])
    for i in range(11):
        # Upper-right cavity X-brace (x=15..25, y=25..35)
        c.set(15 + i, 25 + i, kuro[2])
        c.set(25 - i, 25 + i, kuro[1])
        # Lower-left cavity X-brace under mid-landing (x=4..14, y=42..52)
        c.set(4 + i, 42 + i, kuro[2])
        c.set(14 - i, 42 + i, kuro[1])

    # Concrete pier footings under left & center steel columns
    for fx0, fx1 in [(1, 5), (13, 16)]:
        c.hline(fx0, fx1, 57, conc[5])
        c.hline(fx0, fx1, 58, conc[3])
        c.hline(fx0, fx1, 59, conc[1])

    # Street-level precast concrete landing pad at bottom-right exit (x=17..29, y=56..60)
    c.rect(17, 56, 28, 58, conc[5])
    c.hline(17, 28, 56, conc[4])
    c.hline(17, 28, 58, conc[6])
    c.vline(17, 56, 60, conc[2])
    c.vline(29, 56, 60, conc[0])
    c.hline(18, 28, 59, conc[3])
    c.hline(17, 29, 60, conc[0])

    # --- 2F Top Landing Platform (x=2..28, y=2..13) ---
    # Back & right safety railing (open at left x=2..3 for 2F corridor entry)
    c.hline(4, 27, 2, steel[6])
    c.hline(4, 27, 3, steel[2])
    c.hline(4, 27, 5, steel[4])
    for bx in range(4, 28, 4):
        c.vline(bx, 3, 7, steel[4] if bx < 18 else steel[3])
        c.set(bx + 1, 6, kuro[1])
    # Right end railing on top landing
    c.vline(27, 2, 12, steel[5])
    c.vline(28, 3, 12, steel[1])

    # 3/4 Top steel checker-plate landing deck (x=2..27, y=7..11)
    for y in range(7, 12):
        for x in range(2, 28):
            if y == 7:
                col = steel[3] if x > 18 else steel[4]
            elif y == 11:
                col = steel[6] if x < 18 else steel[5]
            else:
                checker = ((x + y) % 3 == 0)
                col = tile[4] if checker else (steel[5] if x < 14 else steel[4])
            c.set(x, y, col)

    # Top landing front C-channel steel fascia girder (y=12..13)
    c.hline(2, 28, 12, tile[3])
    c.hline(2, 28, 13, tile[1])
    for rx in (4, 10, 16, 22, 26):
        c.set(rx, 12, steel[5])
    # Subtle weathered rust streak on steel channel
    c.set(23, 12, brk[3]); c.set(24, 13, org[2]); c.set(9, 13, brk[2])

    # --- Upper Flight (y=14..31, descending right -> left `/` matching before_strip_4x) ---
    # 6 crisp 3/4 steel treads stepping from (x=18..26, y=14) down-left to (x=5..13, y=29)
    for i in range(6):
        sx0 = 18 - round(i * 2.6)
        sx1 = sx0 + 8
        sy = 14 + i * 3
        # Back stringer edge
        c.vline(sx0 - 1, sy - 1, sy + 1, tile[2])
        # Horizontal 3/4 tread top (2px deep) + 1px dark riser
        for x in range(sx0, sx1 + 1):
            is_left = (x - sx0) < 5
            c.set(x, sy, tile[4] if ((x + i) % 2 == 0) else steel[4])
            c.set(x, sy + 1, steel[6] if is_left else steel[5])
            c.set(x, sy + 2, kuro[1] if x < sx1 else tile[1])
        # Front-right diagonal steel stringer (`/` beam)
        c.rect(sx1, sy + 1, sx1 + 1, sy + 3, tile[2])
        c.set(sx1, sy + 1, tile[3])
        c.set(sx1 + 2, sy + 2, steel[0])
        if i in (2, 4):
            c.set(sx1, sy + 2, brk[3])  # weathered rust spot on stringer

    # Upper flight diagonal tubular handrail (`/` slope above front-right stringer)
    for dx in range(16):
        hx = 26 - dx
        hy = 10 + round(dx * 1.15)
        c.set(hx, hy, steel[6] if dx < 10 else steel[5])
        c.set(hx, hy + 1, steel[2])
        if dx % 3 == 1:
            c.vline(hx, hy + 2, hy + 5, steel[3])

    # --- Mid-Landing Turnaround Platform (x=2..16, y=29..37) ---
    # Back-left & outer-left tubular safety rail (wrapping the turnaround!)
    c.hline(2, 11, 26, steel[5])
    c.hline(2, 10, 28, steel[3])
    for bx in (3, 6, 9):
        c.vline(bx, 27, 30, steel[3])

    # 3/4 Checker-plate mid-landing deck (x=2..15, y=30..35)
    for y in range(30, 36):
        for x in range(2, 16):
            if y == 30:
                col = steel[3]
            elif y == 35:
                col = cw[4] if x < 10 else steel[5]
            else:
                col = tile[4] if ((x + y) % 3 == 0) else (steel[5] if x < 9 else steel[4])
            c.set(x, y, col)

    # Left safety rail along mid-landing outer edge (x=1..2, y=26..36)
    c.vline(1, 26, 36, steel[1])
    c.vline(2, 26, 35, steel[6])
    c.set(2, 26, cw[5])

    # Mid-landing front steel C-channel girder (x=2..16, y=36..37)
    c.hline(2, 16, 36, tile[3])
    c.hline(2, 16, 37, tile[1])
    c.set(4, 36, steel[5]); c.set(12, 36, steel[5])
    c.set(7, 36, brk[3]); c.set(8, 37, org[2])  # realistic rust patina

    # --- Lower Foreground Flight (y=37..56, descending left -> right `\` to street pad!) ---
    # Back-right diagonal handrail (`\` slope behind the treads so both rails frame the walk)
    for dx in range(14):
        bx = 14 + dx
        by = 33 + round(dx * 1.35)
        c.set(bx, by, steel[5])
        c.set(bx, by + 1, tile[2])
        if dx % 3 == 1:
            c.vline(bx, by + 2, by + 5, steel[3])

    # 7 wide, bold 3/4 foreground steel steps (10px wide treads!)
    for j in range(7):
        lx0 = 6 + j * 2
        lx1 = lx0 + 9
        ly = 37 + j * 3
        # Far-right stringer trim
        c.set(lx1 + 1, ly + 1, steel[0])
        c.set(lx1, ly, tile[2])
        # Crisp 3/4 tread top + sunlit non-slip nosing + dark perforated riser
        for x in range(lx0, lx1 + 1):
            rel = x - lx0
            c.set(x, ly, steel[5] if rel < 4 else (tile[4] if (x + j) % 2 == 0 else steel[4]))
            c.set(x, ly + 1, cw[4] if rel < 5 else steel[6])
            c.set(x, ly + 2, kuro[0] if (x % 2 == 0) else kuro[1])

    # Heavy foreground diagonal painted-steel stringer (`\` side beam facing viewer!)
    for dx in range(15):
        sx = 4 + dx
        sy = 37 + round(dx * 1.42)
        c.set(sx, sy, tile[4])          # sunlit top flange of diagonal stringer
        c.set(sx, sy + 1, tile[3])      # painted blue-slate web
        c.set(sx, sy + 2, tile[2])
        c.set(sx, sy + 3, steel[0])     # dark lower flange contour
        if dx in (3, 8, 12):
            c.set(sx, sy + 1, steel[5])  # bolted gusset rivet
        if dx in (5, 10):
            c.set(sx, sy + 2, brk[3])    # subtle rust streak

    # Foreground gleaming tubular steel handrail (`\` slope + balusters + gooseneck newel)
    for dx in range(15):
        hx = 4 + dx
        hy = 31 + round(dx * 1.42)
        c.set(hx, hy, cw[5] if dx < 9 else steel[6])
        c.set(hx, hy + 1, steel[3])
        if dx % 3 == 1:
            c.vline(hx, hy + 2, hy + 5, steel[4])
            c.vline(hx + 1, hy + 2, hy + 5, kuro[1])
    # Bottom newel post anchored into concrete pad at (x=18..19, y=51..58)
    c.vline(18, 51, 58, steel[6])
    c.vline(19, 51, 58, steel[2])
    c.hline(17, 20, 58, steel[3])
    # Right-side bottom newel post at (x=27..28, y=51..57)
    c.vline(27, 51, 57, steel[5])
    c.vline(28, 51, 57, steel[1])

    return c.save("jp-ogv2-prop-iron-stair-r.png")


# =============================================================================
# 2. jp-ogv2-prop-maid-flyer-stand.png (16x16, 1x1)
#    Akihabara Pastel Pink/White Maid Cafe A-Frame Flyer Stand
# =============================================================================
def gen_maid_flyer_stand() -> Path:
    c = Canvas(16, 16)
    pnk, red, yel = R["pink"], R["red"], R["yellow"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    blue, glass = R["blue"], R["glass"]

    # --- Grounded bottom-right shadow (opaque ink[0..1]) ---
    for x in range(3, 15):
        c.shadow(x, 14, inner=(x <= 12))
    for x in range(4, 14):
        c.shadow(x, 15, inner=False)
    c.shadow(14, 12, inner=False)
    c.shadow(14, 13, inner=False)

    # --- 3/4 Back A-Frame Support Leg & Brass Hinge Stay (x=11..13, y=4..13) ---
    c.set(11, 4, pnk[2]); c.set(12, 4, pnk[0])
    c.set(11, 5, pnk[2]); c.set(12, 5, pnk[1])
    for y in range(6, 10):
        c.set(12, y, pnk[2] if y < 8 else pnk[1])
        c.set(13, y, pnk[0])
    for y in range(10, 14):
        c.set(13, y, pnk[1] if y < 12 else pnk[0])
    # Brass folding stay bar connecting front & back easel legs
    c.set(11, 9, yel[4]); c.set(12, 9, yel[3])

    # --- Top Maid-Headband White Lace Ruffle & Pink Crown (x=1..11, y=1..3) ---
    # Scalloped lace frill along y=1..2
    for x in range(2, 11):
        c.set(x, 1, white[6] if (x % 2 == 1) else cw[3])
    c.set(1, 2, pnk[1]); c.set(11, 2, pnk[0])
    for x in range(2, 11):
        c.set(x, 2, white[6] if x < 8 else white[5])
    # Cute pink center ribbon bow on the lace headband!
    c.set(5, 2, pnk[4]); c.set(6, 2, red[4]); c.set(7, 2, pnk[3])

    # 3/4 Top pink wood easel rail (y=3, x=1..11)
    c.set(1, 3, pnk[1])
    for x in range(2, 11):
        c.set(x, 3, pnk[5] if x < 8 else pnk[4])
    c.set(11, 3, pnk[1])

    # --- Front Slanted Pastel-Pink Easel Frame (x=1..11, y=4..14) ---
    # Outer tinted contours (zero pure black!)
    c.vline(1, 4, 14, pnk[0])
    c.vline(11, 4, 14, pnk[0])
    # Left sunlit pink wood stile & leg (x=2) + Right shaded pink stile & leg (x=10)
    c.vline(2, 4, 14, pnk[5])
    c.set(2, 14, pnk[3])
    c.vline(3, 12, 14, pnk[3])
    c.vline(10, 4, 14, pnk[3])
    c.set(10, 14, pnk[1])
    c.vline(9, 12, 14, pnk[2])

    # Open gap under easel crossbar (y=12..13, x=4..8) -> ground shadow visible between legs!
    for x in range(4, 9):
        c.shadow(x, 13, inner=True)

    # --- Cream-White Poster Face (x=3..9, y=4..10) ---
    for y in range(4, 11):
        for x in range(3, 10):
            if x + y < 10:
                col = white[6]
            elif x + y < 15:
                col = cream[6]
            else:
                col = pnk[5]
            c.set(x, y, col)

    # Crisp 5x4 Pixel Heart (x=3..7, y=5..8) with specular glint!
    c.set(3, 5, pnk[3]); c.set(4, 5, red[4]); c.set(6, 5, red[3]); c.set(7, 5, red[2])
    c.set(3, 6, white[6]); c.set(4, 6, red[4]); c.set(5, 6, red[3]); c.set(6, 6, red[3]); c.set(7, 6, red[2])
    c.set(4, 7, red[4]); c.set(5, 7, red[3]); c.set(6, 7, red[2])
    c.set(5, 8, red[2])

    # Golden star/ribbon accent at top-right of poster (x=8..9, y=4..6)
    c.set(8, 4, yel[5]); c.set(9, 4, yel[4])
    c.set(8, 5, yel[3]); c.set(9, 6, pnk[3])

    # Mini Take-Out Flyer Pocket (x=6..9, y=8..10) with pastel flyers peeking out!
    c.set(7, 8, blue[5]); c.set(8, 8, yel[5]); c.set(9, 8, pnk[4])
    c.set(6, 9, white[6]); c.set(7, 9, blue[4]); c.set(8, 9, white[6]); c.set(9, 9, red[4])
    # Clear acrylic flyer holder front lip at y=10
    for x in range(6, 10):
        c.set(x, 10, glass[6] if x < 8 else cw[4])

    # Lower painted-white/pink easel ledge rail (y=11, x=2..10)
    for x in range(2, 11):
        c.set(x, 11, white[6] if x < 6 else pnk[4])

    return c.save("jp-ogv2-prop-maid-flyer-stand.png")


# =============================================================================
# 3. jp-ogv2-prop-metro-exit.png (64x64, 4x4)
#    Tokyo Metro Street Subway Exit Pavilion
# =============================================================================
def gen_metro_exit() -> Path:
    c = Canvas(64, 64)
    steel, tile, glass, kuro = R["steel"], R["tile"], R["glass"], R["kuro"]
    conc, pave, asph = R["concrete"], R["pavement"], R["asphalt"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    blue, yel, stone, ink = R["blue"], R["yellow"], R["stone"], R["ink"]

    # --- Grounded bottom-right contact shadow (x=5..62, y=58..62 + right side) ---
    for y in range(59, 63):
        for x in range(5, 62):
            if y == 62 and (x < 8 or x > 60):
                continue
            c.shadow(x, y, inner=(y <= 61 and x <= 60))
    for y in range(23, 60):
        c.shadow(60, y, inner=True)
        c.shadow(61, y, inner=False)
        if y >= 32:
            c.shadow(62, y, inner=False)

    # --- 1. Sloped Silver-Slate Glass & Metal Canopy Roof (y=2..21, ~31% height) ---
    # Rear brushed-aluminum ridge beam (y=2..4, x=6..56)
    c.hline(6, 56, 2, steel[1])
    for x in range(6, 57):
        c.set(x, 3, steel[6] if x < 36 else steel[5])
        c.set(x, 4, steel[3] if x < 40 else steel[2])
    c.set(6, 3, steel[2]); c.set(56, 3, steel[1])

    # Sloped 5-bay laminated glass & slate-metal roof deck (y=5..18, flaring from 5..57 to 3..59)
    mullion_xs = (15, 26, 36, 47)
    for y in range(5, 19):
        flare = (y - 4) // 5  # 0 -> 2px gentle 3/4 canopy flare
        lx = 5 - flare
        rx = 57 + flare
        for x in range(lx, rx + 1):
            # Outer aluminum side curbs
            if x == lx:
                c.set(x, y, steel[2] if y < 12 else steel[1])
                continue
            if x == rx:
                c.set(x, y, steel[0])
                continue
            if x == lx + 1:
                c.set(x, y, cw[5] if y < 15 else steel[6])
                continue
            if x == rx - 1:
                c.set(x, y, steel[3])
                continue
            # Standing-seam silver mullions dividing the 5 glass bays
            if x in mullion_xs:
                c.set(x, y, steel[6] if x < 36 else steel[5])
                continue
            if (x - 1) in mullion_xs:
                c.set(x, y, steel[2])
                continue
            # Horizontal structural purlins visible through the tinted glass
            if y in (9, 14):
                c.set(x, y, tile[1] if x > 32 else glass[2])
                continue
            # Tinted tempered safety glass with crisp diagonal sky reflections (top-left lit)
            diag = (x + y * 2)
            if x < 26 and (diag % 13 in (0, 1)):
                col = cw[5] if diag % 13 == 0 else glass[6]
            elif x < 38 and (diag % 11 in (2, 3)):
                col = glass[5]
            elif x < 28:
                col = glass[4] if y < 13 else tile[4]
            elif x < 44:
                col = tile[4] if y < 11 else glass[3]
            else:
                col = tile[3] if y < 12 else tile[2]
            c.set(x, y, col)

    # Cantilevered brushed-silver fascia nose (y=19..21, x=3..59)
    c.hline(3, 59, 19, steel[2])
    for x in range(3, 60):
        if x in (3, 59):
            c.set(x, 20, steel[1])
            c.set(x, 21, steel[0])
        else:
            c.set(x, 20, cw[5] if x < 34 else steel[6])
            c.set(x, 21, steel[4] if x < 34 else steel[3])

    # --- 2. Right 3/4 Exterior Glazed Side Wall (x=58..59, y=22..57) ---
    for y in range(22, 58):
        c.set(58, y, glass[3] if (y % 6 not in (0, 5)) else steel[3])
        c.set(59, y, steel[0])
    # Granite side dado at bottom of right side wall
    for y in range(52, 58):
        c.set(58, y, kuro[2])
        c.set(59, y, kuro[0])

    # --- 3. Illuminated Tokyo Metro Fascia Signboard (y=22..33, x=4..57) ---
    c.hline(4, 57, 22, kuro[0])  # deep eave shadow under canopy nose
    c.rect(4, 23, 57, 33, steel[1])
    c.hline(4, 57, 23, steel[3])
    c.hline(4, 57, 33, kuro[0])
    c.vline(4, 23, 33, steel[2])
    c.vline(57, 23, 33, kuro[0])

    # Left Sky-Blue Metro Emblem Badge (x=6..14, y=24..31)
    c.rect(6, 24, 14, 31, blue[4])
    c.hline(6, 14, 24, blue[5])
    c.hline(6, 14, 31, blue[2])
    # Crisp white Metro 'M' ring motif (7x6 at x=7..13, y=25..30)
    m_logo = [
        ".##.##.",
        "#..#..#",
        "#..#..#",
        "#..#..#",
        "#.....#",
        ".##.##.",
    ]
    c.bitmap(7, 25, m_logo, white[6], shadow_col=blue[2])

    # Center Illuminated Blue Backlit Sign (x=16..45, y=24..32)
    for y in range(24, 33):
        for x in range(16, 46):
            if y == 24:
                col = cw[4] if 18 <= x <= 43 else blue[5]  # top fluorescent tube rim
            elif y == 32 or x in (16, 45):
                col = blue[1]
            elif 20 <= x <= 41 and 25 <= y <= 30:
                col = blue[3] if ((x + y) % 4 != 0) else blue[4]
            else:
                col = blue[2]
            c.set(x, y, col)

    # Crisp Kanji `出口` (Exit) on center backlit panel!
    kanji_shutsu = [
        "...#...",
        ".#.#.#.",
        ".#.#.#.",
        ".#####.",
        "...#...",
        "#..#..#",
        "#######",
    ]
    kanji_guchi = [
        "#######",
        "#.....#",
        "#.....#",
        "#.....#",
        "#.....#",
        "#######",
        "#.....#",
    ]
    c.bitmap(21, 25, kanji_shutsu, white[6], shadow_col=blue[1])
    c.bitmap(32, 25, kanji_guchi, white[6], shadow_col=blue[1])

    # Right Yellow Exit Code Badge `A1` (x=47..55, y=24..31)
    c.rect(47, 24, 55, 31, yel[5])
    c.hline(47, 55, 31, yel[3])
    c.vline(55, 24, 31, yel[4])
    glyph_a1 = [
        ".##...#.",
        "#..#.##.",
        "####..#.",
        "#..#..#.",
        "#..#..#.",
        "#..#.###",
    ]
    c.bitmap(48, 25, glyph_a1, ink[0])

    # --- 4. Tiled Entrance Cheek Pillars (y=34..58, left x=4..11, right x=50..57) ---
    for px0, px1, is_left in [(4, 11, True), (50, 57, False)]:
        for y in range(34, 59):
            for x in range(px0, px1 + 1):
                if x == 4 and is_left:
                    c.set(x, y, conc[1])
                    continue
                if x == 57 and not is_left:
                    c.set(x, y, kuro[1])
                    continue
                # Dark polished granite base plinth (y=54..58)
                if y >= 54:
                    c.set(x, y, kuro[3] if y == 54 else (kuro[2] if is_left else kuro[1]))
                    continue
                # Ceramic subway tile courses (3px high)
                is_h_joint = ((y - 34) % 3 == 0)
                v_shift = 2 if (((y - 34) // 3) % 2 == 1) else 0
                is_v_joint = ((x + v_shift) % 4 == 0)
                if is_h_joint or is_v_joint:
                    c.set(x, y, conc[3] if is_left else conc[2])
                else:
                    c.set(x, y, conc[6] if (is_left and y < 46) else (conc[5] if is_left else conc[4]))

    # Left pillar brushed-steel neighbourhood map frame (x=6..9, y=39..46)
    c.rect(6, 39, 9, 46, steel[3])
    c.rect(7, 40, 8, 45, white[5])
    c.hline(7, 8, 40, blue[4])
    c.set(7, 43, R["green"][4]); c.set(8, 44, R["red"][4])

    # Right pillar vertical station nameplate (x=52..55, y=38..48)
    c.rect(52, 38, 55, 48, steel[2])
    c.rect(53, 39, 54, 47, cw[5])
    c.hline(53, 54, 39, blue[4])
    for ty in (41, 43, 45):
        c.set(53, ty, ink[1])

    # --- 5. Descending Underground Stairwell & Triple Stainless Handrails (x=12..49, y=34..57) ---
    # Deep underground tunnel throat & warm station ceiling light strip (y=34..37)
    c.rect(12, 34, 49, 37, ink[0])
    c.hline(19, 42, 35, cream[5])
    c.hline(22, 39, 35, yel[5])
    c.hline(18, 43, 36, asph[2])

    # Inner sloped tiled stairwell side cheeks:
    # Left cheek (x=12..15) is in cast shadow; Right cheek (x=46..49) catches top-left light!
    for y in range(35, 58):
        inward = (57 - y) // 6  # 0 at street y=57 -> 3 at tunnel throat y=35
        lx_inner = 12 + inward
        rx_inner = 49 - inward
        for x in range(12, lx_inner + 1):
            c.set(x, y, pave[1] if (y % 3 != 0) else pave[0])
        for x in range(rx_inner, 50):
            c.set(x, y, conc[5] if (y % 3 != 0) else conc[3])

    # 7 Descending Concrete Steps (from street threshold y=55..57 down into tunnel y=37..39)
    # s=0 is street top step (brightest), s=6 is deepest underground step (darkest)
    step_tones = [
        (conc[5], conc[6], pave[2]),
        (conc[4], conc[5], pave[1]),
        (conc[3], conc[4], pave[1]),
        (pave[3], pave[4], pave[0]),
        (pave[2], pave[3], asph[1]),
        (asph[2], pave[2], asph[0]),
        (asph[1], asph[2], ink[0]),
    ]
    for s in range(7):
        y_top = 55 - s * 3
        inward = (s + 1) // 2
        sx0 = 12 + inward
        sx1 = 49 - inward
        tread_col, nose_col, riser_col = step_tones[s]
        for x in range(sx0, sx1 + 1):
            # Cast shadow from left cheek wall onto left 4px of treads
            in_left_shd = (x < sx0 + 4)
            c.set(x, y_top, riser_col)  # step drop riser shadow facing viewer/pit
            c.set(x, y_top + 1, pave[max(0, 3 - s)] if in_left_shd else tread_col)
            c.set(x, y_top + 2, tread_col if in_left_shd else nose_col)
        # Yellow safety tactile edge strip on the very top street step (s=0)
        if s == 0:
            for x in range(sx0 + 1, sx1):
                if x % 2 == 0:
                    c.set(x, y_top + 2, yel[4])

    # Left & Right Wall Stainless Handrails plunging down into the stairwell
    for dy in range(19):
        y = 38 + dy
        inward = (57 - y) // 6
        lx_r = 13 + inward
        rx_r = 48 - inward
        c.set(lx_r, y, steel[5]); c.set(lx_r + 1, y, steel[2])
        c.set(rx_r, y, cw[5]);    c.set(rx_r - 1, y, steel[3])

    # Iconic Center Double-Lane Stainless Divider Handrail (x=30..31, y=36..57)
    for y in range(36, 57):
        c.set(30, y, cw[5] if y > 42 else steel[5])
        c.set(31, y, steel[3] if y > 42 else steel[2])
        # Stanchion posts anchored into concrete treads
        if y in (41, 48, 55):
            c.set(29, y + 1, kuro[1])
            c.set(32, y + 1, kuro[0])
    # Curved top stanchion loop at street threshold (y=52..57)
    c.set(30, 52, white[6]); c.set(31, 52, cw[5])
    c.hline(29, 32, 57, steel[4])

    # --- 6. Street Threshold Granite Curb & Yellow Tenji Tactile Blocks (y=58..60) ---
    # Granite pillar aprons left (4..11) & right (50..57)
    c.hline(4, 11, 58, stone[4]); c.hline(4, 11, 59, stone[2]); c.hline(4, 11, 60, stone[0])
    c.hline(50, 57, 58, stone[3]); c.hline(50, 57, 59, stone[1]); c.hline(50, 57, 60, stone[0])

    # Bright Yellow Tenji Tactile Warning Paving (`点字ブロック`, x=12..49, y=58..59)
    for x in range(12, 50):
        is_seam = ((x - 12) % 4 == 0)
        c.set(x, 58, yel[3] if is_seam else (yel[5] if x % 2 == 0 else yel[4]))
        c.set(x, 59, yel[2] if is_seam else (yel[4] if x % 2 == 1 else yel[5]))
    c.hline(12, 49, 60, conc[2])
    c.set(4, 60, stone[0]); c.set(57, 60, stone[0])

    return c.save("jp-ogv2-prop-metro-exit.png")


# =============================================================================
# Shared Architectural Helpers for Asakusa Nakamise 80x96 Temple-Street Stalls
# =============================================================================
def _paint_nakamise_shell(c: Canvas, variant: int) -> None:
    """Paint grounded shadow, 3/4 ibushi tiled roof, hisashi awning, vermilion outer posts & stone plinth."""
    ibushi, kawara, kuro = R["ibushi"], R["kawara"], R["kuro"]
    red, maple, yel = R["red"], R["maple"], R["yellow"]
    stone, flag, moss, fol = R["stone"], R["flagstone"], R["moss"], R["foliage"]

    # --- Grounded bottom-right shadow (x=4..79, y=91..95 + right side x=77..79) ---
    for y in range(91, 95):
        for x in range(4, 79):
            if y == 94 and (x < 7 or x > 77):
                continue
            c.shadow(x, y, inner=(y <= 93 and x <= 77))
    for y in range(36, 93):
        c.shadow(77, y, inner=True)
        c.shadow(78, y, inner=False)
        if y >= 58:
            c.shadow(79, y, inner=False)

    # --- 1. Main 3/4 Ibushi-Gawara Clay Tile Gable Roof (y=1..33, x=2..76) ---
    # Sculpted Onigawara ridge end-tiles (left x=2..6, right x=72..76, y=1..6)
    for ox0, is_left in [(2, True), (72, False)]:
        c.hline(ox0 + 1, ox0 + 3, 1, ibushi[1])
        c.rect(ox0, 2, ox0 + 4, 6, ibushi[3] if is_left else ibushi[2])
        c.vline(ox0, 2, 6, ibushi[5] if is_left else ibushi[2])
        c.vline(ox0 + 4, 2, 6, ibushi[1] if is_left else ibushi[0])
        c.hline(ox0, ox0 + 4, 6, ibushi[1])
        c.set(ox0 + 1, 2, ibushi[6] if is_left else ibushi[5])
        c.set(ox0 + 2, 3, yel[4])  # gold temple-street crest stud on onigawara!
        c.set(ox0 + 1, 5, ibushi[2]); c.set(ox0 + 3, 5, ibushi[1])

    # Stacked horizontal Munagi ridge courses (x=7..71, y=2..6)
    c.hline(7, 71, 2, ibushi[1])
    for x in range(7, 72):
        joint = ((x - 7) % 6 == 0)
        c.set(x, 3, ibushi[3] if joint else (ibushi[6] if x < 48 else ibushi[5]))
        c.set(x, 4, ibushi[2] if ((x - 4) % 6 == 0) else ibushi[4])
        c.set(x, 5, ibushi[5] if x < 44 else ibushi[4])
    c.hline(7, 71, 6, ibushi[1])

    # 6 Overlapping Courses of Curved Hon-Gawara Clay Tiles (y=7..31, x=2..76)
    for y in range(7, 32):
        course = (y - 7) // 4
        dy = (y - 7) % 4
        for x in range(2, 77):
            # Left & right gable keraba verge tiles
            if x == 2:
                c.set(x, y, ibushi[1])
                continue
            if x == 3:
                c.set(x, y, ibushi[6] if dy < 3 else ibushi[3])
                continue
            if x == 75:
                c.set(x, y, ibushi[3] if dy < 3 else ibushi[1])
                continue
            if x == 76:
                c.set(x, y, ibushi[0])
                continue

            tcol = (x - 4) // 4
            dx = (x - 4) % 4
            # Deterministic weathered tile variation per stall variant
            hval = (tcol * 17 + course * 31 + variant * 13) % 19
            lit_bias = 1 if (x + y < 56) else (-1 if (x + y > 88) else 0)
            if hval == 0:
                lit_bias += 1  # occasional sun-bleached replacement tile
            elif hval in (1, 2):
                lit_bias -= 1  # darker aged smoke-cured tile

            if dy == 3:
                # Overlapping horizontal course shadow lip
                col = ibushi[1] if dx in (0, 1) else ibushi[2]
            elif dx == 0:
                # Concave pan trough shadow
                idx = max(1, min(5, 2 + lit_bias))
                col = kawara[idx] if (hval % 3 == 0) else ibushi[idx]
            elif dx == 1:
                # Concave pan mid-tone
                idx = max(2, min(6, 3 + lit_bias))
                col = ibushi[idx]
            elif dx == 2:
                # Convex marugawara sunlit left rib!
                idx = max(4, min(7, 5 + lit_bias))
                col = ibushi[idx]
            else:
                # Convex marugawara right slope
                idx = max(2, min(6, 4 + lit_bias))
                col = kawara[idx] if (hval % 4 == 0) else ibushi[idx]
            c.set(x, y, col)

    # Round Nokigawara Eave-End Tiles (y=32..33, x=2..76)
    for x in range(2, 77):
        if x in (2, 76):
            c.set(x, 32, ibushi[0]); c.set(x, 33, kuro[0])
            continue
        dx = (x - 4) % 4
        if dx in (2, 3):
            c.set(x, 32, ibushi[6] if dx == 2 else ibushi[5])
            c.set(x, 33, ibushi[4] if dx == 2 else ibushi[2])
        else:
            c.set(x, 32, ibushi[1])
            c.set(x, 33, kuro[0])

    # Variant-specific roof accents (moss, sparrows, finial, or baker's vent hood)
    if variant == 0:
        # Delicate temple moss clusters + perched pair of sparrows (like tabako reference!)
        for mx, my, mc in [
            (13, 26, moss[4]), (14, 27, moss[5]), (15, 27, moss[3]), (12, 27, fol[3]),
            (31, 29, moss[4]), (32, 30, moss[5]), (33, 30, moss[2]),
            (58, 25, moss[4]), (59, 26, moss[3]),
        ]:
            c.set(mx, my, mc)
        # Cute 2 sparrows chatting on the sunlit roof tiles (x=44..51, y=16..18)
        sparrow_px = [
            (44, 17, R["cha"][3]), (45, 16, R["cha"][5]), (46, 16, R["cha"][4]),
            (45, 17, R["white"][6]), (46, 17, R["cha"][5]), (47, 17, yel[4]),
            (49, 17, yel[4]), (50, 16, R["cha"][5]), (50, 17, R["white"][5]), (51, 17, R["cha"][2]),
        ]
        for sx, sy, sc in sparrow_px:
            c.set(sx, sy, sc)
    elif variant == 1:
        # Ornate bronze/verdigris ridge crest ornament (x=37..41, y=0..4) + moss patches
        midori = R["midori"]
        c.set(39, 0, yel[5])
        c.hline(38, 40, 1, midori[5]); c.set(39, 1, yel[4])
        c.hline(37, 41, 2, midori[4]); c.set(38, 2, midori[6]); c.set(41, 2, midori[2])
        c.hline(38, 40, 3, midori[2])
        for mx, my, mc in [
            (18, 28, moss[5]), (19, 28, moss[3]), (20, 29, moss[4]),
            (61, 27, moss[4]), (62, 28, moss[5]), (63, 28, moss[2]),
        ]:
            c.set(mx, my, mc)
    else:
        # Baker's sheet-metal roof exhaust vent hood (x=54..60, y=8..19, like teishoku!)
        st = R["steel"]
        c.hline(55, 59, 8, st[1])
        c.hline(54, 60, 9, R["coolwhite"][5]); c.set(60, 9, st[3])
        c.hline(54, 60, 10, st[4]); c.set(54, 10, st[6]); c.set(60, 10, st[1])
        c.hline(55, 59, 11, kuro[0])  # vent louver slot
        for vy in range(12, 19):
            c.set(54, vy, st[1])
            c.set(55, vy, st[6])
            c.set(56, vy, st[5] if vy != 15 else st[3])
            c.set(57, vy, st[4] if vy != 15 else st[2])
            c.set(58, vy, st[3])
            c.set(59, vy, st[1])
            c.set(60, vy, kuro[1])
        c.hline(54, 60, 19, ibushi[1])
        # Subtle warm baking steam wisp above vent!
        c.set(56, 6, R["coolwhite"][4]); c.set(57, 5, R["white"][6]); c.set(58, 3, R["coolwhite"][3])
        for mx, my, mc in [(16, 27, moss[4]), (17, 28, moss[3]), (43, 29, moss[4])]:
            c.set(mx, my, mc)

    # --- 2. Upper Eave Shadow & Vermilion Fascia Tie-Beam (y=34..36, x=2..76) ---
    c.hline(2, 76, 34, kuro[0])
    c.hline(2, 76, 35, red[3])
    c.hline(2, 76, 36, maple[2])
    c.set(2, 35, maple[0]); c.set(76, 35, maple[0])
    c.set(2, 36, maple[0]); c.set(76, 36, maple[0])

    # Outer Vermilion Corner Pillars (x=2..5 left, x=73..76 right, y=35..89)
    for y in range(35, 90):
        c.set(2, y, maple[0])
        c.set(3, y, red[4] if y < 78 else red[3])
        c.set(4, y, red[3])
        c.set(5, y, maple[2])
        c.set(73, y, red[3])
        c.set(74, y, maple[2])
        c.set(75, y, maple[1])
        c.set(76, y, maple[0])

    # Gold kugikakushi nail-head covers on outer vermilion posts
    for gy in (36, 54, 63):
        c.set(4, gy, yel[4]); c.set(74, gy, yel[3])

    # --- 3. Projecting Lower Shopfront Hisashi Pent-Roof (y=55..61, x=1..77) ---
    c.hline(2, 76, 54, maple[1])
    c.hline(1, 77, 55, ibushi[2])
    for y in range(56, 60):
        dy = (y - 56) % 2
        for x in range(1, 78):
            if x in (1, 77):
                c.set(x, y, ibushi[0])
                continue
            dx = (x - 2) % 3
            if dy == 1 and dx == 0:
                c.set(x, y, ibushi[2])
            elif dx == 1:
                c.set(x, y, ibushi[6] if x < 50 else ibushi[5])
            else:
                c.set(x, y, ibushi[4] if x < 50 else ibushi[3])
    # Hisashi round eave caps (y=60) + protruding vermilion/cedar rafter tails (y=61)
    for x in range(1, 78):
        if x in (1, 77):
            c.set(x, 60, kuro[0]); c.set(x, 61, R["darkwood"][0])
        elif (x - 2) % 3 == 1:
            c.set(x, 60, ibushi[6])
            c.set(x, 61, red[4] if x < 52 else red[3])
        else:
            c.set(x, 60, kuro[0])
            c.set(x, 61, R["darkwood"][0] if (x - 2) % 3 == 0 else R["cedar"][4])

    # --- 4. Carved Stone Pillar Plinths & Granite Shopfront Curb (y=89..91) ---
    # Left & right pillar tsuka-ishi foundation stones
    for sx0 in (2, 72):
        c.hline(sx0, sx0 + 4, 89, stone[5] if sx0 == 2 else stone[4])
        c.hline(sx0, sx0 + 4, 90, stone[3] if sx0 == 2 else stone[2])
        c.hline(sx0, sx0 + 4, 91, stone[0])
    # Continuous granite step threshold across shopfront (x=7..71, y=90..91)
    for x in range(7, 72):
        seam = ((x - 7) % 13 == 0)
        c.set(x, 90, flag[2] if seam else (flag[5] if x < 45 else flag[4]))
        c.set(x, 91, flag[0] if seam else flag[1])


def _draw_chochin(c: Canvas, cx: int, y_top: int, height: int = 10) -> None:
    """Draw a plump glowing crimson Asakusa chochin paper lantern centered at cx."""
    red, org, yel, kuro = R["red"], R["orange"], R["yellow"], R["kuro"]
    c.set(cx, y_top - 1, kuro[2])          # hanging iron hook
    c.hline(cx - 1, cx + 1, y_top, kuro[1])  # top black lacquer ring
    body_h = height - 2
    for i in range(body_h):
        y = y_top + 1 + i
        half_w = 2 if i in (0, body_h - 1) else 3
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if abs(dx) == half_w:
                col = red[2] if dx < 0 else red[1]
            elif abs(dx) == half_w - 1:
                col = org[4] if (i % 2 == 0) else red[3]
            else:
                # Warm glowing core + vertical black kanji brushstroke accent!
                if dx == 0 and (1 < i < body_h - 2) and (i % 2 == 1):
                    col = kuro[0]
                else:
                    col = yel[5] if i < body_h - 2 else org[4]
            c.set(x, y, col)
    c.hline(cx - 1, cx + 1, y_top + height - 1, kuro[1])  # bottom lacquer ring
    c.set(cx, y_top + height, yel[4])                     # gold silk tassel


def _draw_vermilion_post(c: Canvas, px: int, y0: int, y1: int) -> None:
    """Draw an interior 2px vermilion bay-dividing timber pillar."""
    for y in range(y0, y1 + 1):
        c.set(px, y, R["red"][4] if y < 80 else R["red"][3])
        c.set(px + 1, y, R["maple"][2])
    c.set(px, y1, R["stone"][4]); c.set(px + 1, y1, R["stone"][2])


# =============================================================================
# 4. jp-ogv2-prop-nakamise-back-0.png (80x96, 5x6)
#    Asakusa Nakamise Variant 0: Wagashi & Souvenir Stall, Red Lanterns & White/Blue Noren
# =============================================================================
def gen_nakamise_0() -> Path:
    c = Canvas(80, 96)
    _paint_nakamise_shell(c, variant=0)

    cream, wood, cedar, dw, flw = R["cream"], R["wood"], R["cedar"], R["darkwood"], R["floorwood"]
    red, maple, yel, org = R["red"], R["maple"], R["yellow"], R["orange"]
    white, cw, blue, navy = R["white"], R["coolwhite"], R["blue"], R["navy"]
    pnk, grn, fol = R["pink"], R["green"], R["foliage"]

    # --- Upper Mezzanine: Lime-Plaster Shikkui, Koshi Windows & `みやげ` Signboard (y=37..53) ---
    for y in range(37, 54):
        for x in range(6, 73):
            c.set(x, y, cream[6] if (x < 35 and y < 46) else (cream[5] if x < 55 else cream[4]))
    # Upper vermilion stiles at x=23..24 and x=54..55
    for sx in (23, 54):
        c.vline(sx, 37, 53, red[3])
        c.vline(sx + 1, 37, 53, maple[2])

    # Left & Right Latticed Koshi Mezzanine Windows (x=8..20 and x=58..70, y=39..49)
    for wx0, wx1 in [(8, 20), (58, 70)]:
        c.rect(wx0, 39, wx1, 49, dw[1])
        for wy in range(40, 48):
            for wx in range(wx0 + 1, wx1):
                if (wx - wx0) % 2 == 0:
                    c.set(wx, wy, cedar[4] if wx < 40 else cedar[3])
                else:
                    c.set(wx, wy, yel[5] if wy in (42, 43) else cream[5])
        c.hline(wx0 - 1, wx1 + 1, 49, cedar[5])
        c.hline(wx0 - 1, wx1 + 1, 50, wood[2])

    # Center Framed Dark-Lacquer Signboard `みやげ` (Souvenirs, x=25..53, y=41..52)
    c.rect(25, 41, 53, 52, dw[0])
    c.hline(25, 53, 41, cedar[5]); c.hline(25, 53, 52, wood[2])
    c.vline(25, 41, 52, cedar[5]); c.vline(53, 41, 52, wood[1])
    c.rect(26, 42, 52, 51, maple[1])
    c.hline(26, 52, 42, red[2])
    for gx, gy in [(26, 42), (52, 42), (26, 51), (52, 51)]:
        c.set(gx, gy, yel[4])

    kana_miyage = [
        ".###....#..#.....#..#.#",
        "..#.....####.##..#.####",
        "..###..####..#...#...#.",
        ".#..#..#..#..#...#...#.",
        "#...#...#.#......#...#.",
        ".###.....#........#.#..",
    ]
    c.bitmap(28, 44, kana_miyage, white[6], shadow_col=maple[0])

    # --- 1F Open Nakamise Shopfront (x=6..72, y=62..89) ---
    c.rect(6, 62, 72, 89, dw[0])
    _draw_vermilion_post(c, 46, 62, 89)

    # White-and-blue ichimatsu checkered valance over display bay (x=13..45, y=63..65)
    for y in range(63, 66):
        for x in range(13, 46):
            chk = ((x // 2) + y) % 2 == 0
            c.set(x, y, white[6] if chk else blue[3])

    # Warm glowing shop interior back wall & ceiling lantern above wagashi shelves (x=13..45, y=66..71)
    c.rect(13, 66, 45, 71, dw[2])
    c.hline(27, 32, 66, yel[5]); c.hline(26, 33, 67, org[4])

    # Tier 1 Shelf (y=68..71): Maneki-neko lucky cats, Kokeshi dolls & mini red pagodas
    c.hline(13, 45, 71, cedar[5])
    # Two white Maneki-neko lucky cats (x=15..18 and x=39..42)
    for mx in (15, 39):
        c.rect(mx, 68, mx + 2, 70, white[6])
        c.set(mx, 67, white[6]); c.set(mx + 2, 67, red[4])  # ears
        c.set(mx + 1, 69, red[3])                            # red collar
        c.set(mx + 1, 70, yel[5])                            # golden koban coin!
    # Kokeshi wooden dolls & souvenir trinkets (x=21..36)
    for kx, col_body in [(21, pnk[4]), (25, red[4]), (30, blue[4]), (34, grn[4])]:
        c.set(kx, 68, cream[6]); c.set(kx + 1, 68, dw[0])
        c.rect(kx, 69, kx + 1, 70, col_body)

    # Tier 2 Shelf (y=72..76): Colorful wrapped Asakusa Wagashi Gift Boxes
    c.rect(13, 72, 45, 75, dw[1])
    c.hline(13, 45, 76, cedar[5])
    boxes_t2 = [
        (14, 18, pnk[5], pnk[3], white[6]),     # Sakura mochi box
        (20, 25, white[6], cw[4], red[3]),      # Noshi gift box with red mizuhiki ribbon
        (27, 32, grn[5], grn[3], yel[4]),       # Matcha kusa-mochi box
        (34, 39, yel[5], org[4], red[4]),       # Kaminari-okoshi box
        (41, 44, blue[5], blue[3], white[6]),   # Edo kiriko / sweet tin
    ]
    for bx0, bx1, top_c, front_c, rib_c in boxes_t2:
        c.hline(bx0, bx1, 73, top_c)
        c.rect(bx0, 74, bx1, 75, front_c)
        c.vline((bx0 + bx1) // 2, 73, 75, rib_c)

    # Tier 3 Slanted Front Counter Deck (y=77..82): Open Wagashi Trays & Hanami Dango!
    c.rect(12, 77, 45, 82, cedar[4])
    c.hline(12, 45, 82, cedar[6])
    c.hline(12, 45, 83, wood[2])
    # Tray A (x=14..22): Tri-color Hanami Dango skewers (pink, white, green!)
    c.rect(14, 78, 22, 81, white[5])
    for dx in range(0, 8, 3):
        c.set(15 + dx, 78, pnk[4])
        c.set(15 + dx, 79, white[6])
        c.set(15 + dx, 80, grn[4])
    # Tray B (x=24..33): Golden Kaminari-Okoshi & Dorayaki mounds
    c.rect(24, 78, 33, 81, wood[2])
    for x in range(25, 33):
        c.set(x, 78, yel[5] if x % 2 == 0 else org[4])
        c.set(x, 79, org[4] if x % 2 == 0 else cedar[5])
        c.set(x, 80, org[3])
    # Tray C (x=35..44): Crimson & Indigo Brocade Omamori / Ningyo gift pouches
    c.rect(35, 78, 44, 81, cream[5])
    for ox, oc in [(36, red[4]), (39, navy[3]), (42, pnk[4])]:
        c.rect(ox, 78, ox + 1, 80, oc)
        c.set(ox, 78, yel[5])

    # Lower Counter Apron (x=6..45, y=84..89): Vermilion-framed cedar vertical wainscoting
    c.rect(6, 84, 45, 89, red[2])
    for y in range(85, 89):
        for x in range(8, 44):
            c.set(x, y, wood[2] if (x % 3 == 0) else (cedar[5] if x < 28 else cedar[4]))

    # --- Right Shop Entrance with Crisp White-and-Blue Noren (`白藍暖簾`, x=48..65, y=63..89) ---
    # Warm lit shop interior behind noren (x=48..65, y=72..89)
    c.rect(48, 72, 56, 86, dw[2])
    c.rect(48, 86, 56, 89, flw[3])
    c.hline(50, 54, 74, yel[4])  # warm interior shelf glow
    # Half-open cedar lattice sliding door (x=57..65, y=72..89)
    c.rect(57, 72, 65, 89, cedar[4])
    for y in range(73, 88):
        for x in range(58, 65):
            if x % 2 == 0 or y in (78, 84):
                c.set(x, y, wood[2])
            else:
                c.set(x, y, R["glass"][4] if y < 78 else cedar[3])

    # Noren hanging rod (y=63, x=48..65) + 4 alternating White & Indigo-Blue Noren panels (y=64..72)
    c.hline(48, 65, 63, cedar[5])
    noren_panels = [
        (48, 51, True),
        (53, 56, False),
        (58, 61, True),
        (63, 65, False),
    ]
    for nx0, nx1, is_white in noren_panels:
        for y in range(64, 73):
            for x in range(nx0, nx1 + 1):
                if is_white:
                    col = blue[3] if y == 71 else (white[6] if x < nx1 else cw[4])
                else:
                    col = white[5] if y == 71 else (blue[3] if x == nx0 else navy[2])
                c.set(x, y, col)
        # Wave / circle crest on each noren panel
        mid_x = (nx0 + nx1) // 2
        crest_c = blue[3] if is_white else white[6]
        c.set(mid_x, 67, crest_c); c.set(mid_x - 1, 68, crest_c); c.set(mid_x + 1, 68, crest_c); c.set(mid_x, 69, crest_c)

    # --- Twin Hanging Red Chochin Lanterns (Left x=6..12, Right x=66..72, y=64..74) ---
    c.rect(6, 75, 12, 83, dw[1])
    c.rect(66, 75, 72, 89, red[2])
    for y in range(85, 89):
        for x in range(67, 72):
            c.set(x, y, cedar[3] if x % 2 == 0 else wood[2])
    _draw_chochin(c, 9, 64, height=10)
    _draw_chochin(c, 69, 64, height=10)

    return c.save("jp-ogv2-prop-nakamise-back-0.png")


# =============================================================================
# 5. jp-ogv2-prop-nakamise-back-1.png (80x96, 5x6)
#    Asakusa Nakamise Variant 1: Folding Fans, Daruma Dolls, Wooden Geta & Matcha Sweets
# =============================================================================
def gen_nakamise_1() -> Path:
    c = Canvas(80, 96)
    _paint_nakamise_shell(c, variant=1)

    aka, red, maple, yel, org = R["aka"], R["red"], R["maple"], R["yellow"], R["orange"]
    wood, cedar, dw, straw = R["wood"], R["cedar"], R["darkwood"], R["straw"]
    white, cream, ink = R["white"], R["cream"], R["ink"]
    blue, navy, pnk = R["blue"], R["navy"], R["pink"]
    grn, fol, midori, moss = R["green"], R["foliage"], R["midori"], R["moss"]

    # --- Upper Mezzanine: Bengara Red-Oxide Vertical Siding, Fan Crest & `浅草` Signboard (y=37..53) ---
    for y in range(37, 54):
        for x in range(6, 73):
            if (x - 6) % 3 == 0:
                c.set(x, y, aka[1])
            else:
                c.set(x, y, aka[4] if (x < 38 and y < 46) else aka[3])

    # Left & Right Renji Clerestory Lattice Windows (x=9..21 and x=57..69, y=39..46)
    for wx0, wx1 in [(9, 21), (57, 69)]:
        c.rect(wx0, 39, wx1, 46, dw[0])
        c.hline(wx0, wx1, 39, cedar[4]); c.hline(wx0, wx1, 46, cedar[5])
        for wx in range(wx0 + 1, wx1):
            for wy in range(40, 46):
                c.set(wx, wy, cedar[4] if (wx % 2 == 0) else dw[1])

    # Golden Folding-Fan Medallion above center signboard (x=35..43, y=37..41)
    for dy, row in enumerate([
        "..#####..",
        ".#######.",
        "#########",
        "..#####..",
        "....#....",
    ]):
        for dx, ch in enumerate(row):
            if ch == "#":
                c.set(35 + dx, 37 + dy, yel[5] if dy < 2 else (red[3] if dy == 2 else yel[4]))

    # Center Hinoki Cypress Signboard `浅草` (Asakusa, x=25..53, y=42..52)
    c.rect(25, 42, 53, 52, dw[1])
    c.hline(25, 53, 42, wood[3]); c.hline(25, 53, 52, dw[0])
    c.rect(26, 43, 52, 51, cream[5])
    c.hline(26, 52, 43, cream[6])
    for gx, gy in [(26, 43), (52, 43), (26, 51), (52, 51)]:
        c.set(gx, gy, yel[4])

    kanji_asakusa = [
        "#..###....#.#..",
        "..#####..#####.",
        "#.#####...###..",
        "..#####..#####.",
        "#..#.#....###..",
        "#.#...#.#######",
        "#..###.....#...",
    ]
    c.bitmap(29, 44, kanji_asakusa, ink[0], shadow_col=cedar[4])
    # Red vermilion hanko seal on right of hinoki plaque!
    c.rect(49, 48, 50, 50, red[3])

    # --- 1F 3-Bay Nakamise Craft & Matcha Bazaar (x=6..72, y=62..89) ---
    c.rect(6, 62, 72, 89, dw[0])
    _draw_vermilion_post(c, 27, 62, 89)
    _draw_vermilion_post(c, 50, 62, 89)

    # ================= BAY 1 (x=6..26): Folding Fans (`扇子`) & Wooden Geta (`下駄`) =================
    c.hline(6, 26, 63, red[3]); c.hline(6, 26, 64, yel[4])
    c.rect(6, 65, 26, 74, dw[1])

    # 3 Spread Semicircular Folding Fans on display backing!
    def draw_fan(cx: int, cy: int, rim_c: Color, mid_c: Color) -> None:
        fan_shape = [
            ".#####.",
            "#######",
            "#######",
            ".#####.",
            "...#...",
        ]
        for dy, row in enumerate(fan_shape):
            for dx, ch in enumerate(row):
                if ch == "#":
                    px, py = cx - 3 + dx, cy + dy
                    if dy == 4:
                        c.set(px, py, straw[5])  # bamboo pivot
                    elif dy == 0 or dx in (0, 6):
                        c.set(px, py, rim_c)
                    elif dy == 3:
                        c.set(px, py, straw[4] if dx % 2 == 1 else mid_c)
                    else:
                        c.set(px, py, mid_c)

    draw_fan(10, 66, yel[5], red[4])     # Crimson & gold leaf fan
    draw_fan(16, 65, white[6], blue[4])  # Mt. Fuji azure & snow fan
    draw_fan(22, 67, yel[4], pnk[4])     # Sakura pink & gold fan

    # Stepped Wooden Geta Sandal Rack (x=6..26, y=75..83)
    c.rect(6, 75, 26, 83, wood[1])
    c.hline(6, 26, 79, cedar[4])
    c.hline(6, 26, 83, cedar[5])
    geta_specs = [
        (7, 76, red[4]), (12, 76, navy[3]), (17, 76, pnk[4]), (22, 76, grn[4]),
        (7, 80, yel[4]), (12, 80, red[3]),  (17, 80, blue[4]), (22, 80, red[4]),
    ]
    for gx, gy, strap_c in geta_specs:
        # Pair of rectangular paulownia wood geta blocks (3x3) with V-strap hanao
        c.rect(gx, gy, gx + 2, gy + 2, cedar[5])
        c.set(gx + 1, gy, strap_c)
        c.set(gx, gy + 1, strap_c); c.set(gx + 2, gy + 1, strap_c)

    # Paulownia storage drawers at base (x=6..26, y=84..89)
    c.rect(6, 84, 26, 89, wood[3])
    for dx0, dx1 in [(7, 15), (17, 25)]:
        c.rect(dx0, 85, dx1, 88, cedar[4])
        c.set((dx0 + dx1) // 2, 86, yel[4])

    # ================= BAY 2 (x=29..49): Lucky Red Daruma Dolls (`だるま`) =================
    # Red-and-white kohaku festoon + center mini red lantern
    for x in range(29, 50):
        c.set(x, 63, white[6] if (x // 2) % 2 == 0 else red[4])
        c.set(x, 64, red[2] if (x // 2) % 2 == 0 else cream[4])
    _draw_chochin(c, 39, 64, height=6)

    # Crimson Hi-Mosen Felt Display Tiers (y=71..83)
    c.rect(29, 70, 49, 83, maple[1])
    c.hline(29, 49, 76, red[3])
    c.hline(29, 49, 83, red[4])

    def draw_daruma(cx: int, y_bot: int, big: bool, body_hi: Color, body_lo: Color) -> None:
        if big:
            # Plump 7x6 Prize Daruma
            for dy in range(6):
                y = y_bot - 5 + dy
                hw = 2 if dy in (0, 5) else 3
                for dx in range(-hw, hw + 1):
                    c.set(cx + dx, y, body_hi if dx <= 0 else body_lo)
            # Cream face + fierce ink brows/eyes + gold belly stripes
            c.rect(cx - 1, y_bot - 4, cx + 1, y_bot - 3, cream[6])
            c.set(cx - 1, y_bot - 4, ink[0]); c.set(cx + 1, y_bot - 4, ink[0])
            c.set(cx - 1, y_bot - 3, ink[0]); c.set(cx + 1, y_bot - 3, cream[5])  # 1 eye painted for wish!
            c.hline(cx - 1, cx + 1, y_bot - 1, yel[5])
            c.set(cx, y_bot, yel[4])
        else:
            # Cute 3x4 Mini Daruma
            c.rect(cx - 1, y_bot - 3, cx + 1, y_bot, body_hi)
            c.vline(cx + 1, y_bot - 3, y_bot, body_lo)
            c.set(cx, y_bot - 2, cream[6])
            c.set(cx - 1, y_bot - 2, ink[0])
            c.set(cx, y_bot, yel[4])

    # Top tier: White Daruma, Giant Crimson Daruma, Golden Daruma
    draw_daruma(32, 75, False, white[6], R["coolwhite"][3])
    draw_daruma(39, 76, True, red[4], red[2])
    draw_daruma(46, 75, False, yel[5], org[4])
    # Bottom tier: 4 colorful lucky Darumas in a row!
    draw_daruma(31, 82, False, red[4], red[2])
    draw_daruma(36, 82, False, red[4], maple[2])
    draw_daruma(42, 82, False, pnk[4], pnk[2])
    draw_daruma(47, 82, False, red[4], red[2])

    # Lacquered base apron with gold diamond crest (x=29..49, y=84..89)
    c.rect(29, 84, 49, 89, dw[1])
    c.hline(29, 49, 84, red[3])
    c.set(39, 86, yel[5]); c.set(38, 87, yel[4]); c.set(40, 87, yel[4]); c.set(39, 88, yel[3])

    # ================= BAY 3 (x=52..72): Uji Green Matcha Sweets Counter (`抹茶甘味`) =================
    # 3-panel Matcha-Green Noren (x=52..72, y=63..71)
    c.hline(52, 72, 63, cedar[5])
    for nx0, nx1 in [(52, 57), (59, 65), (67, 72)]:
        for y in range(64, 72):
            for x in range(nx0, nx1 + 1):
                if y == 71:
                    col = midori[5]
                elif x == nx0:
                    col = midori[4]
                elif x == nx1:
                    col = midori[1]
                else:
                    col = midori[3] if y < 69 else midori[2]
                c.set(x, y, col)
        # Crisp white Uji tea-blossom 3-dot crest (`∴`)
        mx = (nx0 + nx1) // 2
        c.set(mx, 66, white[6]); c.set(mx - 1, 68, white[6]); c.set(mx + 1, 68, white[6])

    # Bright Matcha Sweets Counter & Tea Canisters (x=52..72, y=72..83)
    c.rect(52, 72, 72, 77, dw[2])
    c.hline(55, 68, 72, yel[5])  # warm display spotlight
    c.rect(52, 78, 72, 83, cedar[5])
    c.hline(52, 72, 83, cedar[6])

    # Porcelain platter of bright green Matcha Roll Cakes & Warabi-Mochi (x=53..60, y=78..81)
    c.rect(53, 78, 60, 81, white[6])
    for x in range(54, 60):
        c.set(x, 78, fol[6] if x % 2 == 0 else grn[4])
        c.set(x, 79, cream[6] if x in (55, 58) else grn[5])
        c.set(x, 80, grn[3])

    # Green Tea Tins on back shelf & Matcha Parfait / Soft-Serve Stand!
    for tx in (54, 58, 62):
        c.rect(tx, 74, tx + 2, 77, midori[4])
        c.hline(tx, tx + 2, 74, yel[4])  # brass tea canister lid
    # Iconic swirled Green Matcha Soft-Serve Figurine (x=67..70, y=73..82)!
    c.set(68, 73, fol[6])
    c.hline(68, 69, 74, grn[5])
    c.hline(67, 70, 75, fol[5]); c.set(67, 75, fol[6])
    c.hline(67, 70, 76, grn[4]); c.set(68, 76, fol[6])
    c.hline(67, 70, 77, org[4])  # golden waffle cone rim
    c.hline(68, 69, 78, org[4])
    c.hline(68, 69, 79, cedar[5])
    c.set(68, 80, org[3])
    c.hline(67, 70, 81, white[5])  # white stand base

    # Woven bamboo takegaki counter front (x=52..72, y=84..89)
    c.rect(52, 84, 72, 89, moss[2])
    for y in range(85, 89):
        for x in range(53, 72):
            c.set(x, y, moss[4] if ((x + y) % 2 == 0) else straw[3])

    return c.save("jp-ogv2-prop-nakamise-back-1.png")


# =============================================================================
# 6. jp-ogv2-prop-nakamise-back-2.png (80x96, 5x6)
#    Asakusa Nakamise Variant 2: Ningyo-Yaki & Senbei Stall, Warm Grill, Glass Case & Striped Valance
# =============================================================================
def gen_nakamise_2() -> Path:
    c = Canvas(80, 96)
    _paint_nakamise_shell(c, variant=2)

    wood, cedar, dw, straw, cha = R["wood"], R["cedar"], R["darkwood"], R["straw"], R["cha"]
    red, maple, org, yel, brk, rtile = R["red"], R["maple"], R["orange"], R["yellow"], R["brick"], R["rooftile"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    glass, steel, kuro, midori, moss = R["glass"], R["steel"], R["kuro"], R["midori"], R["moss"]

    # --- Upper Mezzanine: Stained Cedar Weatherboards, Sudare Blinds & `せんべい` Red Plaque (y=37..53) ---
    for y in range(37, 54):
        is_seam = ((y - 37) % 3 == 2)
        for x in range(6, 73):
            if is_seam:
                c.set(x, y, wood[1])
            else:
                c.set(x, y, wood[4] if (x < 40 and y < 46) else wood[3])

    # Copper verdigris rainwater downpipe along right wall (x=70..71, y=35..54, inspired by tabako!)
    for y in range(35, 55):
        if y in (39, 46, 52):
            c.set(70, y, kuro[3]); c.set(71, y, kuro[1])
        else:
            c.set(70, y, midori[5]); c.set(71, y, midori[3])

    # Left & Right Loft Windows with Rolled Bamboo Sudare Blinds (x=8..19 and x=57..68, y=38..49)
    for wx0, wx1 in [(8, 19), (57, 68)]:
        c.rect(wx0, 38, wx1, 49, dw[0])
        for wy in range(39, 48):
            for wx in range(wx0 + 1, wx1):
                if wy < 44:
                    c.set(wx, wy, straw[5] if (wy % 2 == 0) else straw[3])
                else:
                    c.set(wx, wy, yel[4] if (wx in (wx0 + 3, wx1 - 3) and wy == 46) else dw[1])
        c.hline(wx0, wx1, 44, red[3])  # crimson sudare blind hem
        c.hline(wx0 - 1, wx1 + 1, 49, cedar[5])

    # Center Crimson-Lacquer Signboard `せんべい` (Senbei Rice Crackers, x=22..55, y=42..52)
    c.rect(22, 42, 55, 52, dw[0])
    c.hline(22, 55, 42, cedar[5]); c.hline(22, 55, 52, wood[2])
    c.vline(22, 42, 52, cedar[5]); c.vline(55, 42, 52, wood[1])
    c.rect(23, 43, 54, 51, red[2])
    c.hline(23, 54, 43, red[3])
    for gx, gy in [(24, 47), (53, 47)]:
        c.set(gx, gy, yel[4])  # brass mounting rivets like tabako!

    kana_senbei = [
        ".#..#.....#.....#...#.#....",
        "######....#....#.#....#..#.",
        ".#..#....#....#...#.#....#.",
        ".#..#...#.###....#..#....#.",
        ".#......##..#.......#...#..",
        "..###...#...#........##....",
    ]
    c.bitmap(26, 44, kana_senbei, white[6], shadow_col=maple[0])

    # --- 1F Live-Grill & Senbei Showcase Shopfront (x=6..72, y=62..89) ---
    c.rect(6, 62, 72, 89, dw[0])

    # Full-Width Red-and-White Striped Fabric Valance (`紅白縞テント幕`, x=6..72, y=62..67)
    for y in range(62, 68):
        for x in range(6, 73):
            stripe_red = (((x - 6) // 3) % 2 == 0)
            if y == 67:
                # Scalloped valance bottom edge!
                if ((x - 6) % 3) == 1:
                    c.set(x, y, red[2] if stripe_red else cream[3])
                continue
            if stripe_red:
                c.set(x, y, red[4] if (y < 66 and x < 48) else red[3])
            else:
                c.set(x, y, white[6] if (y < 66 and x < 48) else cream[5])

    _draw_vermilion_post(c, 38, 67, 89)

    # ================= LEFT BAY (x=6..37): Live Ningyo-Yaki & Senbei Grill (`実演手焼き炉`) =================
    # Warm incandescent fire-lit brick baking hearth (x=7..36, y=68..80)
    for y in range(68, 80):
        for x in range(7, 37):
            dist = abs(x - 18) + abs(y - 75) * 2
            if dist < 8:
                col = yel[5] if ((x + y) % 2 == 0) else org[5]
            elif dist < 14:
                col = org[4] if y > 71 else red[3]
            elif dist < 21:
                col = brk[4] if ((x + y) % 3 != 0) else red[2]
            else:
                col = brk[1] if (y % 2 == 0) else dw[1]
            c.set(x, y, col)

    # Cast-iron ningyo-yaki flip molds & round wire senbei grill rack over glowing coals (x=9..26, y=75..79)
    c.hline(9, 26, 76, kuro[1])
    c.hline(9, 26, 78, kuro[0])
    for gx in range(10, 26, 3):
        c.set(gx, 75, org[5])        # golden senbei/ningyo-yaki baking on the iron!
        c.set(gx + 1, 75, yel[5])
        c.set(gx, 77, yel[5])        # glowing charcoal ember between grate bars
        c.set(gx + 1, 77, red[4])

    # Fragrant white baking steam wisps curling up under the striped valance!
    for sx, sy, sc in [
        (13, 72, cw[5]), (12, 70, white[6]), (13, 69, cw[4]),
        (21, 73, cw[5]), (22, 71, white[6]), (21, 69, cw[4]),
    ]:
        c.set(sx, sy, sc)

    # Front Wooden Warming Tray of Fresh Golden Ningyo-Yaki + Takeaway Bags (x=6..37, y=79..83)
    c.rect(6, 79, 37, 83, cedar[5])
    c.hline(6, 37, 83, cedar[6])
    # Tray of golden-brown Ningyo-yaki sponge cakes (x=8..25, y=79..82)
    c.rect(8, 79, 25, 82, wood[2])
    for y in range(79, 82):
        for x in range(9, 25):
            c.set(x, y, yel[5] if ((x + y) % 3 == 0) else (org[5] if (x + y) % 2 == 0 else cha[6]))
    # Stacked paper takeaway bags with red seal (x=28..36, y=77..82)
    for bx in (28, 33):
        c.rect(bx, 77, bx + 3, 82, cream[6])
        c.vline(bx + 3, 77, 82, cream[4])
        c.set(bx + 1, 79, red[3]); c.set(bx + 2, 79, red[4])

    # Warm Glazed Terracotta Tile Counter Front (x=6..37, y=84..89)
    for y in range(84, 90):
        for x in range(6, 38):
            if (y - 84) % 2 == 0 or (x - 6) % 4 == 0:
                c.set(x, y, brk[2])
            else:
                # Warm grill glow reflected on upper center tiles!
                c.set(x, y, rtile[5] if (y == 85 and 10 <= x <= 26) else rtile[4])

    # ================= RIGHT BAY (x=40..72): Glass Display Case of Senbei + Red Lantern =================
    # Framed Glass Showcase (`硝子陳列ケース`, x=41..64, y=70..83)
    c.rect(41, 70, 64, 83, dw[1])
    # Brass/cedar outer frame & mid shelf
    c.hline(41, 64, 70, cedar[6])
    c.hline(41, 64, 76, cedar[5])
    c.hline(41, 64, 83, cedar[6])
    c.vline(41, 70, 83, cedar[6])
    c.vline(64, 70, 83, cedar[4])
    c.vline(52, 71, 82, steel[4])  # center sliding-glass mullion

    # Top Shelf (y=71..75): 4 Round Glass Senbei Jars (`地球瓶`) with silver lids!
    jar_specs = [
        (43, org[4], cha[6]),      # Soy-glazed shoyu senbei
        (48, kuro[1], org[4]),     # Black nori-wrapped senbei
        (54, white[6], org[4]),    # Sugar-frosted yuki-no-yado senbei
        (59, moss[4], straw[4]),   # Green aonori seaweed senbei
    ]
    for jx, col_a, col_b in jar_specs:
        c.hline(jx + 1, jx + 2, 71, steel[6])  # aluminum jar lid
        for jy in range(72, 76):
            for dx in range(4):
                c.set(jx + dx, jy, glass[5] if dx == 0 else (col_a if (dx + jy) % 2 == 0 else col_b))

    # Bottom Shelf (y=77..82): Wicker Baskets of Large Round Te-Yaki Senbei + White Price Tags
    for sx0, c_main, c_sub in [(43, org[5], cha[5]), (48, kuro[1], org[4]), (54, org[4], yel[4]), (59, cha[6], cream[5])]:
        c.rect(sx0, 78, sx0 + 3, 81, c_main)
        c.set(sx0 + 1, 79, c_sub); c.set(sx0 + 2, 80, c_sub)
        c.hline(sx0, sx0 + 3, 82, straw[3])  # woven bamboo tray rim
        c.set(sx0 + 1, 77, white[6])         # crisp white price card

    # Diagonal Glass Specular Reflection Streaks across the showcase front!
    for rx, ry in [
        (43, 72), (44, 73), (45, 74),
        (55, 72), (56, 73), (57, 74), (58, 75),
        (47, 78), (48, 79), (49, 80),
        (60, 78), (61, 79),
    ]:
        c.set(rx, ry, cw[5] if (rx + ry) % 2 == 0 else glass[6])

    # Hanging Red Chochin Lantern on far right (x=66..71, y=69..78) + Gift Tins below
    _draw_chochin(c, 69, 69, height=9)
    c.rect(66, 80, 71, 83, white[6])
    c.hline(66, 71, 81, red[4])  # red noshi band on senbei gift tin

    # Lower Right Counter Wainscoting (x=40..72, y=84..89): Warm Cedar Slats
    c.rect(40, 84, 72, 89, wood[2])
    for y in range(85, 89):
        for x in range(41, 72):
            c.set(x, y, wood[1] if (x % 3 == 0) else (cedar[5] if x < 56 else cedar[4]))

    return c.save("jp-ogv2-prop-nakamise-back-2.png")


def main() -> None:
    outputs = [
        gen_iron_stair_r(),
        gen_maid_flyer_stand(),
        gen_metro_exit(),
        gen_nakamise_0(),
        gen_nakamise_1(),
        gen_nakamise_2(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
