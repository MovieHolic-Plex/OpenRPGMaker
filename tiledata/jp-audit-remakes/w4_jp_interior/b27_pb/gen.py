#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 27 (b27_pb).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for Japanese sento
public bathhouse & local clinic (`jp-city` interior):
  1. jp-ogv2-in-pb-massage-chair.png  (16x32, 1x2) - Sento coin-op vinyl massage chair (facing S)
  2. jp-ogv2-in-pb-med-cabinet.png    (16x32, 1x2) - Clinic glass-door medicine cabinet
  3. jp-ogv2-in-pb-office-chair-n.png (16x32, 1x2) - Navy swivel office chair (facing N)
  4. jp-ogv2-in-pb-office-chair-s.png (16x32, 1x2) - Navy swivel office chair (facing S)
  5. jp-ogv2-in-pb-wash-station.png   (16x32, 1x2) - Tiled sento wash station w/ mirror & taps
  6. jp-ogv2-in-pb-doctor-desk.png    (32x32, 2x2) - Wooden clinic doctor desk w/ monitor, chart & stethoscope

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
# 1. jp-ogv2-in-pb-massage-chair.png (16x32, 1x2)
#    Retro Sento Reddish-Brown Vinyl Coin-Op Massage Chair (Facing South)
# =============================================================================
def gen_massage_chair() -> Path:
    c = Canvas(16, 32)
    maple, aka, brk, cha = R["maple"], R["aka"], R["brick"], R["cha"]
    dw, wood = R["darkwood"], R["wood"]
    steel, kuro = R["steel"], R["kuro"]
    red, yel = R["red"], R["yellow"]

    # --- Ground contact shadow (bottom-right & beneath steel base) ---
    for y in range(28, 32):
        for x in range(2, 15):
            if y == 28 and x == 14:
                continue
            if y == 31 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 30 and 3 <= x <= 12))

    # --- Heavy Tubular Steel Base & Legs (y=25..30, x=2..13) ---
    c.rect(4, 25, 11, 27, kuro[1])
    c.hline(3, 12, 26, steel[5])
    c.set(3, 26, steel[6])
    c.set(12, 26, steel[3])
    c.hline(3, 12, 27, steel[2])
    for lx in (3, 11):
        c.vline(lx - 1 if lx == 3 else lx, 26, 29, steel[1])
        c.vline(lx, 26, 29, steel[6] if lx == 3 else steel[4])
        c.vline(lx + 1, 26, 29, steel[3] if lx == 3 else steel[1])
        c.set(lx, 30, kuro[2])
        c.set(lx + 1, 30, kuro[0])

    # --- Padded Calf / Leg-Rest Cushion Hanging Front-Center (x=4..11, y=23..26) ---
    c.vline(4, 23, 25, maple[0])
    c.vline(11, 23, 25, maple[0])
    c.hline(5, 10, 26, maple[0])
    for y in range(23, 26):
        c.set(5, y, aka[5] if y == 23 else maple[4])
        c.set(6, y, maple[4] if y < 25 else maple[3])
        c.set(7, y, maple[1])  # center calf-pad stitch crease
        c.set(8, y, aka[4] if y == 23 else maple[4])
        c.set(9, y, maple[3] if y < 25 else maple[2])
        c.set(10, y, maple[2] if y == 23 else maple[1])

    # --- Tall Reclined Reddish-Brown Oxblood Vinyl Backrest (x=3..12, y=2..16) ---
    c.hline(4, 11, 2, maple[0])
    c.set(3, 3, maple[1])
    c.set(12, 3, maple[0])
    # 3/4 top edge of padded headrest (lit from top-left)
    c.hline(4, 11, 3, aka[5])
    c.set(4, 3, aka[6]); c.set(5, 3, aka[6])
    c.set(10, 3, maple[4]); c.set(11, 3, maple[3])
    c.hline(4, 11, 4, maple[4])
    c.set(4, 4, aka[5]); c.set(5, 4, brk[5]); c.set(11, 4, maple[2])

    # Outer backrest frame
    c.vline(3, 4, 15, maple[1])
    c.vline(12, 4, 15, maple[0])

    # Headrest pillow pad (y=5..7, x=4..11)
    c.hline(4, 11, 5, maple[2])
    for x in range(4, 12):
        c.set(x, 6, aka[6] if x in (5, 6) else (maple[4] if x < 9 else maple[3]))
        c.set(x, 7, maple[3] if x < 8 else maple[2])
    c.hline(4, 11, 8, maple[1])  # deep horizontal tuft crease

    # Upper-back massage roller cushion with dual kneader bulges (y=9..12, x=4..11)
    for y in range(9, 12):
        c.set(4, y, aka[4] if y == 9 else maple[3])
        c.set(11, y, maple[2] if y == 9 else maple[1])
    c.hline(5, 10, 9, maple[3])
    c.set(6, 9, aka[5]); c.set(9, 9, brk[5])
    c.set(5, 10, maple[2]); c.set(6, 10, aka[6]); c.set(7, 10, maple[3])
    c.set(8, 10, maple[2]); c.set(9, 10, aka[5]); c.set(10, 10, maple[1])
    c.set(5, 11, maple[1]); c.set(6, 11, maple[3]); c.set(7, 11, maple[2])
    c.set(8, 11, maple[1]); c.set(9, 11, maple[3]); c.set(10, 11, maple[1])
    c.hline(4, 11, 12, maple[1])  # lumbar crease

    # Plump lumbar cushion (y=13..15, x=4..11)
    for x in range(4, 12):
        c.set(x, 13, brk[5] if x < 8 else maple[4])
        c.set(x, 14, maple[4] if x < 8 else maple[3])
        c.set(x, 15, maple[2] if x < 9 else maple[1])
    c.set(5, 13, aka[6])

    # --- Thick Cushioned Seat Plane in 3/4 View (x=4..11, y=16..22) ---
    # Smooth recessed leather crease at y=16 (no pareidolia dots)
    for x in range(4, 12):
        c.set(x, 16, maple[2] if x < 8 else maple[1])
    # Broad 3/4 oxblood vinyl sitting surface (y=17..20, x=4..11) with center stitch seam
    for y in range(17, 21):
        for x in range(4, 12):
            if x in (7, 8) and y in (18, 19):
                col = maple[3] if x == 7 else maple[2]
            elif x + y < 24:
                col = aka[5] if (x == 5 and y == 18) else brk[5]
            elif x > 9:
                col = maple[3] if y < 19 else maple[2]
            else:
                col = maple[4]
            c.set(x, y, col)
    # Thick front waterfall roll of seat cushion (y=21..22)
    c.hline(4, 11, 21, aka[5])
    c.set(4, 21, aka[6]); c.set(5, 21, aka[6])
    c.set(9, 21, maple[4]); c.set(10, 21, maple[3]); c.set(11, 21, maple[2])
    c.hline(4, 11, 22, maple[1])
    c.set(4, 22, maple[2]); c.set(5, 22, maple[2]); c.set(11, 22, maple[0])

    # --- Chunky Padded Armrests + Classic Sento 100-Yen Coin Box (y=12..23) ---
    # Left armrest (x=1..3, y=12..23)
    c.set(2, 12, maple[1]); c.set(3, 12, maple[2])
    c.vline(1, 13, 22, dw[1])
    for y in range(13, 20):
        c.set(2, y, cha[5] if y < 17 else aka[4])
        c.set(3, y, maple[3] if y < 18 else maple[2])
    c.set(2, 20, aka[6]); c.set(3, 20, aka[4])
    c.set(2, 21, maple[3]); c.set(3, 21, maple[2])
    c.set(2, 22, wood[2]); c.set(3, 22, dw[2])
    c.set(2, 23, dw[1]); c.set(3, 23, dw[0])

    # Right armrest (x=12..14, y=12..23)
    c.set(12, 12, maple[1]); c.set(13, 12, maple[0])
    c.vline(14, 13, 22, dw[0])
    for y in range(13, 20):
        c.set(12, y, aka[4] if y < 17 else maple[3])
        c.set(13, y, maple[2] if y < 18 else maple[1])
    c.set(12, 20, aka[4]); c.set(13, 20, maple[2])
    c.set(12, 21, maple[2]); c.set(13, 21, maple[1])
    c.set(12, 22, dw[2]);  c.set(13, 22, dw[1])
    c.set(12, 23, dw[1]);  c.set(13, 23, dw[0])

    # Retro chrome 100-yen coin box mounted on outer-right armrest (x=13..15, y=15..19)
    c.vline(15, 15, 19, steel[0])
    c.set(13, 15, steel[6]); c.set(14, 15, steel[5])
    c.set(13, 16, steel[5]); c.set(14, 16, yel[4])   # brass coin slot
    c.set(13, 17, steel[4]); c.set(14, 17, red[4])   # red coin-return button
    c.set(13, 18, steel[3]); c.set(14, 18, steel[2])
    c.set(13, 19, steel[1]); c.set(14, 19, steel[0])

    return c.save("jp-ogv2-in-pb-massage-chair.png")


# =============================================================================
# 2. jp-ogv2-in-pb-med-cabinet.png (16x32, 1x2)
#    White Enamel & Glass-Door Clinic Medicine Cabinet (3 Bottle Tiers + 2 Lower Doors)
# =============================================================================
def gen_med_cabinet() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, glass, tile = R["steel"], R["glass"], R["tile"]
    red, org, yel = R["red"], R["orange"], R["yellow"]
    grn, teal, blue, wood = R["green"], R["teal"], R["blue"], R["wood"]

    # --- Ground & right-side contact shadow ---
    c.shadow(14, 30, inner=True)
    for x in range(1, 16):
        c.shadow(x, 31, inner=(2 <= x <= 14))
    for y in range(4, 31):
        c.shadow(15, y, inner=(y >= 26))

    # --- 3/4 White Enamel Top Plane (y=1..5, x=0..14) ---
    c.hline(1, 13, 1, cw[0])
    c.set(0, 2, cw[0]); c.set(14, 2, steel[0])
    for y in range(2, 5):
        c.set(0, y, cw[1] if y > 2 else cw[0])
        c.set(14, y, steel[1])
        for x in range(1, 14):
            if y == 2:
                c.set(x, y, white[6] if x < 9 else cw[5])
            elif y == 3:
                c.set(x, y, cw[5] if x < 10 else cw[4])
            else:
                c.set(x, y, white[5] if x < 9 else cw[4])

    # Crisp framed white first-aid box on top-left of cabinet roof (x=2..7, y=0..3)
    c.hline(2, 6, 0, cw[0])
    c.set(1, 1, cw[0]); c.set(7, 1, cw[1])
    c.set(1, 2, cw[0]); c.set(7, 2, cw[2])
    c.hline(2, 6, 1, white[6]); c.set(6, 1, cw[5])
    c.set(2, 2, white[6]); c.set(3, 2, red[4]); c.set(4, 2, red[4]); c.set(5, 2, white[5]); c.set(6, 2, cw[4])
    c.hline(2, 6, 3, cw[3])

    # Bright front cornice lip at y=5
    c.hline(0, 14, 5, white[6])
    c.set(0, 5, cw[1]); c.set(13, 5, cw[4]); c.set(14, 5, steel[1])

    # --- Upper Double Glass-Door Display Section (y=6..19, x=0..14) ---
    # Outer vertical white enamel frame & dark outlines
    c.vline(0, 6, 29, cw[0])
    c.vline(14, 6, 29, steel[0])
    c.vline(1, 6, 19, white[6])   # sunlit left white enamel stile
    c.vline(13, 6, 19, cw[3])     # shaded right white enamel stile
    c.hline(1, 13, 6, cw[2])      # recessed shadow under top cornice

    # Deep cabinet interior behind glass (x=2..12, y=7..18)
    c.rect(2, 7, 12, 18, tile[1])
    # Subtle glass tint variation
    for y in range(7, 19):
        for x in (2, 8):
            c.set(x, y, tile[2])

    # Shelf 1 (top tier: y=7..9, shelf bar at y=10)
    # Left pane (x=2..6): amber bottle w/ red cap (x=2..3) + white bottle w/ blue cap (x=5..6)
    c.set(2, 7, red[4]);   c.set(3, 7, red[2])
    c.set(2, 8, org[4]);   c.set(3, 8, wood[3])
    c.set(2, 9, white[6]); c.set(3, 9, org[2])
    c.set(5, 7, blue[4]);  c.set(6, 7, blue[2])
    c.set(5, 8, white[6]); c.set(6, 8, cw[4])
    c.set(5, 9, white[5]); c.set(6, 9, cw[3])
    # Right pane (x=8..12): green antiseptic bottle (x=8..9) + white gauze box w/ red mark (x=11..12)
    c.set(8, 7, white[6]); c.set(9, 7, cw[3])
    c.set(8, 8, grn[4]);   c.set(9, 8, grn[2])
    c.set(8, 9, grn[3]);   c.set(9, 9, grn[1])
    c.set(11, 7, white[6]); c.set(12, 7, cw[4])
    c.set(11, 8, red[4]);   c.set(12, 8, cw[4])
    c.set(11, 9, white[5]); c.set(12, 9, cw[3])
    c.hline(2, 12, 10, cw[3])  # steel shelf 1

    # Shelf 2 (middle tier: y=11..13, shelf bar at y=14)
    # Left pane (x=2..6): green bottle w/ red cap (x=2..3) + amber bottle w/ yellow cap (x=4..5) + vial (x=6)
    c.set(2, 11, red[4]);   c.set(3, 11, grn[3])
    c.set(2, 12, grn[4]);   c.set(3, 12, grn[2])
    c.set(2, 13, white[5]); c.set(3, 13, grn[1])
    c.set(4, 11, yel[4]);   c.set(5, 11, org[3])
    c.set(4, 12, org[4]);   c.set(5, 12, wood[3])
    c.set(4, 13, org[3]);   c.set(5, 13, wood[2])
    c.set(6, 12, glass[6]); c.set(6, 13, glass[4])
    # Right pane (x=8..12): white jar w/ red cap (x=8..9) + brown bottle w/ white cap (x=11..12)
    c.set(8, 11, red[4]);   c.set(9, 11, red[2])
    c.set(8, 12, white[6]); c.set(9, 12, cw[4])
    c.set(8, 13, white[5]); c.set(9, 13, cw[3])
    c.set(11, 11, white[5]); c.set(12, 11, cw[3])
    c.set(11, 12, wood[5]);  c.set(12, 12, wood[3])
    c.set(11, 13, white[5]); c.set(12, 13, wood[2])
    c.hline(2, 12, 14, cw[3])  # steel shelf 2

    # Shelf 3 (bottom tier: y=15..18)
    # Left pane (x=2..6): white bandage box w/ teal stripe (x=2..4) + brown bottle w/ red cap (x=5..6)
    c.set(2, 15, white[6]); c.set(3, 15, white[5]); c.set(4, 15, cw[3])
    c.set(2, 16, teal[4]);  c.set(3, 16, teal[3]);  c.set(4, 16, teal[2])
    c.set(2, 17, white[6]); c.set(3, 17, white[5]); c.set(4, 17, cw[3])
    c.set(2, 18, cw[4]);    c.set(3, 18, cw[3]);    c.set(4, 18, cw[2])
    c.set(5, 15, red[4]);   c.set(6, 15, red[2])
    c.set(5, 16, org[4]);   c.set(6, 16, wood[3])
    c.set(5, 17, white[5]); c.set(6, 17, wood[2])
    c.set(5, 18, org[2]);   c.set(6, 18, wood[1])
    # Right pane (x=8..12): teal bottle (x=8..9) + green bottle w/ white cap (x=10..11) + white tube (x=12)
    c.set(8, 15, white[6]); c.set(9, 15, teal[3])
    c.set(8, 16, teal[4]);  c.set(9, 16, teal[2])
    c.set(8, 17, white[6]); c.set(9, 17, teal[2])
    c.set(8, 18, teal[3]);  c.set(9, 18, teal[1])
    c.set(10, 15, grn[4]);  c.set(11, 15, grn[2])
    c.set(10, 16, grn[5]);  c.set(11, 16, grn[3])
    c.set(10, 17, grn[3]);  c.set(11, 17, grn[1])
    c.set(10, 18, grn[2]);  c.set(11, 18, grn[1])
    c.set(12, 16, red[3]);  c.set(12, 17, white[5]); c.set(12, 18, cw[3])

    # Crisp diagonal glass door sheen streaks + center vertical mullion (x=7)
    c.vline(7, 6, 19, cw[4])
    c.set(7, 6, cw[2]); c.set(7, 19, cw[2])
    for gx, gy in [(3, 7), (2, 8), (5, 11), (4, 12), (9, 7), (8, 8), (11, 13), (10, 14)]:
        c.set(gx, gy, glass[6])

    # --- Protruding Middle Waist Ledge (y=19..20, x=0..14) ---
    c.hline(1, 13, 19, white[6])
    c.set(12, 19, cw[5]); c.set(13, 19, cw[4])
    c.hline(1, 13, 20, cw[2])

    # --- Lower Closed Twin White Enamel Doors (y=21..28, x=1..13) ---
    for y in range(21, 29):
        c.set(1, y, white[6] if y < 27 else cw[5])
        c.set(13, y, cw[2] if y < 27 else cw[1])
        # Left door (x=2..6)
        for x in range(2, 7):
            if y == 21 or x == 2:
                c.set(x, y, white[6] if x < 6 else cw[5])
            elif y == 28 or x == 6:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, cw[5] if (x + y < 28) else cw[4])
        # Center door seam (x=7)
        c.set(7, y, cw[0] if y in (21, 28) else cw[1])
        # Right door (x=8..12)
        for x in range(8, 13):
            if y == 21 or x == 8:
                c.set(x, y, cw[5])
            elif y == 28 or x == 12:
                c.set(x, y, cw[2])
            else:
                c.set(x, y, cw[4] if y < 25 else cw[3])

    # Vertical chrome door handles + latch keyhole
    c.vline(5, 23, 25, steel[6])
    c.set(5, 26, steel[2])
    c.vline(9, 23, 25, steel[5])
    c.set(9, 26, steel[2])

    # Recessed dark steel kick-plinth & sturdy corner feet (y=29..30)
    c.hline(0, 14, 29, steel[2])
    c.set(0, 29, steel[0]); c.set(14, 29, steel[0])
    c.hline(1, 13, 30, steel[1])
    c.set(1, 30, steel[3]); c.set(2, 30, steel[2])
    c.set(12, 30, steel[2]); c.set(13, 30, steel[0])

    return c.save("jp-ogv2-in-pb-med-cabinet.png")


# =============================================================================
# Helper: Shared 5-Star Chrome & Caster Swivel Base for Office Chairs (y=24..31)
# =============================================================================
def _draw_swivel_base(c: Canvas) -> None:
    steel, kuro = R["steel"], R["kuro"]

    # Ground contact shadow around 5-star caster footprint
    for y in range(28, 32):
        for x in range(2, 15):
            if y == 28 and (x < 4 or x > 12):
                continue
            if y == 31 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y in (29, 30) and 3 <= x <= 12))

    # Under-seat tilt housing (x=6..9, y=23..24)
    c.hline(6, 9, 23, kuro[1])
    c.hline(6, 9, 24, kuro[2])
    c.set(9, 24, kuro[0])

    # Chrome pneumatic lift cylinder (x=7..8, y=25..27)
    for y in range(25, 28):
        c.set(6, y, steel[1])
        c.set(7, y, steel[6])
        c.set(8, y, steel[3])
        c.set(9, y, steel[0])

    # Back two spider legs peeking slightly higher (x=4..5 and x=10..11 at y=27)
    c.set(4, 27, steel[4]); c.set(5, 27, steel[5])
    c.set(10, 27, steel[4]); c.set(11, 27, steel[3])
    c.set(4, 28, kuro[2]); c.set(11, 28, kuro[1])  # back casters

    # Front three spider legs (left x=2..6, center x=7..8, right x=9..13 at y=28)
    c.hline(2, 13, 28, steel[5])
    c.set(2, 28, steel[4]); c.set(7, 28, steel[6])
    c.set(11, 28, steel[4]); c.set(12, 28, steel[3]); c.set(13, 28, steel[2])
    c.hline(3, 12, 29, steel[1])

    # Front left (x=2..3), center-front (x=7..8), front-right (x=12..13) dual-wheel casters
    for cx in (2, 7, 12):
        c.set(cx, 29, kuro[3] if cx < 12 else kuro[2])
        c.set(cx + 1, 29, kuro[1])
        c.set(cx, 30, kuro[1])
        c.set(cx + 1, 30, kuro[0])


# =============================================================================
# 3. jp-ogv2-in-pb-office-chair-n.png (16x32, 1x2)
#    Navy Swivel Office Chair (Facing North — Backrest Rear Shell Occludes Seat)
# =============================================================================
def gen_office_chair_n() -> Path:
    c = Canvas(16, 32)
    navy, blue = R["navy"], R["blue"]
    kuro, steel = R["kuro"], R["steel"]

    _draw_swivel_base(c)

    # --- Front Edge of Navy Seat Cushion Peeking Ahead on North Side (y=11..14, x=3..12) ---
    c.hline(4, 11, 11, navy[0])
    c.hline(4, 11, 12, navy[4])
    c.set(5, 12, blue[4]); c.set(10, 12, navy[3]); c.set(11, 12, navy[2])

    # Curved charcoal loop armrests peeking on left (x=2..3) and right (x=12..13), y=13..20
    for y in range(13, 21):
        # Left armrest
        c.set(2, y, kuro[1] if y in (13, 20) else (kuro[5] if y < 16 else kuro[3]))
        c.set(3, y, navy[3] if y in (16, 17) else kuro[2])
        # Right armrest
        c.set(12, y, navy[2] if y in (16, 17) else kuro[2])
        c.set(13, y, kuro[0] if y in (13, 20) else (kuro[4] if y < 16 else kuro[1]))

    # --- Ergonomic Navy Backrest — Rear View (y=13..23, x=3..12) ---
    # Rounded top crest of backrest (y=13..14)
    c.hline(4, 11, 13, navy[0])
    c.set(3, 14, navy[0]); c.set(12, 14, navy[0])
    c.hline(4, 11, 14, navy[5])
    c.set(4, 14, blue[5]); c.set(5, 14, blue[4])
    c.set(10, 14, navy[4]); c.set(11, 14, navy[3])

    # Rear upholstered body + molded charcoal vertical spine (y=15..22, x=3..12)
    for y in range(15, 23):
        c.set(3, y, navy[1] if y < 19 else navy[0])
        c.set(12, y, navy[0])
        for x in range(4, 12):
            if y == 22:
                c.set(x, y, kuro[1] if x in (6, 7, 8, 9) else navy[0])
                continue
            # Molded charcoal rear spine & lumbar T-plate (unmistakable rear-view cue!)
            if (y == 17 and 5 <= x <= 10) or (17 <= y <= 21 and x in (7, 8)):
                if y == 17:
                    c.set(x, y, kuro[4] if x < 8 else kuro[3])
                else:
                    c.set(x, y, kuro[3] if x == 7 else kuro[1])
                continue
            if y in (18, 21) and x in (6, 9):
                c.set(x, y, kuro[1])
                continue
            # Woven navy rear fabric shading (lit top-left)
            if x + y < 22:
                c.set(x, y, navy[4] if (x + y) % 2 == 0 else blue[3])
            elif x > 9 or y > 20:
                c.set(x, y, navy[1])
            else:
                c.set(x, y, navy[3] if x < 7 else navy[2])

    # Specular bolt dot on rear spine bracket
    c.set(7, 19, steel[5])

    return c.save("jp-ogv2-in-pb-office-chair-n.png")


# =============================================================================
# 4. jp-ogv2-in-pb-office-chair-s.png (16x32, 1x2)
#    Navy Swivel Office Chair (Facing South — Tall Backrest Behind Cushioned Seat)
# =============================================================================
def gen_office_chair_s() -> Path:
    c = Canvas(16, 32)
    navy, blue = R["navy"], R["blue"]
    kuro = R["kuro"]

    _draw_swivel_base(c)

    # --- Tall Navy Backrest Rising at North Side — Front Cushioned Face (y=5..15, x=3..12) ---
    c.hline(5, 10, 5, navy[0])
    c.set(4, 6, navy[0]); c.set(11, 6, navy[0])
    # 3/4 top rim highlight
    c.hline(5, 10, 6, navy[5])
    c.set(5, 6, blue[5]); c.set(6, 6, blue[4]); c.set(10, 6, navy[4])

    # Contoured front backrest pad (y=7..14, x=4..11)
    for y in range(7, 15):
        c.set(3, y, navy[1] if y < 11 else navy[0])
        c.set(12, y, navy[0])
        for x in range(4, 12):
            if y == 14:
                c.set(x, y, navy[0])
            elif y == 10 and 5 <= x <= 10:
                # Ergonomic horizontal lumbar stitch seam
                c.set(x, y, navy[2] if x < 8 else navy[1])
            elif x in (4, 11):
                # Contoured side bolsters
                c.set(x, y, navy[4] if (x == 4 and y < 11) else (navy[3] if x == 4 else navy[1]))
            else:
                if x + y < 15:
                    col = blue[4] if (x == 5 and y in (7, 8)) else navy[4]
                elif y == 11 and x < 9:
                    col = navy[4]  # lumbar puff highlight
                elif x > 9 or y > 12:
                    col = navy[2]
                else:
                    col = navy[3]
                c.set(x, y, col)

    # Vertical rear strut & shaded seat recess connecting backrest to seat pan (x=4..11, y=15)
    c.hline(4, 11, 15, navy[0])
    c.set(6, 15, kuro[1]); c.set(7, 15, kuro[3]); c.set(8, 15, kuro[2]); c.set(9, 15, kuro[0])

    # --- Cushioned Navy Waterfall Seat Facing South (y=16..22, x=3..12) ---
    c.hline(4, 11, 16, navy[1])  # back seat recess
    for y in range(17, 21):
        c.set(3, y, navy[2] if y < 19 else navy[1])
        c.set(12, y, navy[0])
        for x in range(4, 12):
            if x + y < 24:
                col = navy[5] if (x in (5, 6) and y == 18) else navy[4]
            elif x > 9:
                col = navy[2]
            else:
                col = navy[3] if y < 20 else navy[4]
            c.set(x, y, col)

    # Plump waterfall front cushion edge (y=21..22)
    c.hline(3, 12, 21, navy[5])
    c.set(3, 21, navy[3]); c.set(4, 21, blue[4])
    c.set(10, 21, navy[4]); c.set(11, 21, navy[3]); c.set(12, 21, navy[1])
    c.hline(3, 12, 22, navy[1])
    c.set(4, 22, navy[2]); c.set(5, 22, navy[2]); c.set(12, 22, navy[0])

    # --- Loop Armrests Framing Left & Right of Seat (x=2..3 and x=12..13, y=14..21) ---
    # Left armrest
    c.set(2, 14, kuro[2]); c.set(3, 14, kuro[4])
    for y in range(15, 19):
        c.set(2, y, kuro[5] if y < 17 else kuro[4])
        c.set(3, y, kuro[3] if y < 17 else kuro[2])
    c.set(2, 19, kuro[3]); c.set(3, 19, kuro[1])
    c.set(2, 20, kuro[2]); c.set(2, 21, kuro[1])

    # Right armrest
    c.set(12, 14, kuro[3]); c.set(13, 14, kuro[1])
    for y in range(15, 19):
        c.set(12, y, kuro[4] if y < 17 else kuro[3])
        c.set(13, y, kuro[2] if y < 17 else kuro[1])
    c.set(12, 19, kuro[2]); c.set(13, 19, kuro[0])
    c.set(13, 20, kuro[1]); c.set(13, 21, kuro[0])

    return c.save("jp-ogv2-in-pb-office-chair-s.png")


# =============================================================================
# 5. jp-ogv2-in-pb-wash-station.png (16x32, 1x2)
#    Traditional Sento Tiled Wash Station (Mirror, Red/Blue Kalan Taps, Tile Shelf)
#    Horizontally seamless across x=0..15 ("가로로 줄지어 붙는다")
# =============================================================================
def gen_wash_station() -> Path:
    c = Canvas(16, 32)
    tile, glass, blue = R["tile"], R["glass"], R["blue"]
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    red, grn, ink = R["red"], R["green"], R["ink"]

    # --- 3/4 Glazed Cap-Tile Wall Top Ledge (y=0..2, x=0..15, 4px repeat) ---
    c.hline(0, 15, 0, tile[0])
    for x in range(16):
        is_grout = (x % 4 == 3)
        c.set(x, 1, tile[5] if is_grout else white[6])
        c.set(x, 2, tile[4] if is_grout else cw[5])

    # --- Upper Ceramic Tile Partition Wall (y=3..19, x=0..15) ---
    for y in range(3, 20):
        h_grout = (y in (6, 10, 14, 18))
        for x in range(16):
            v_grout = (x % 4 == 3)
            if h_grout or v_grout:
                c.set(x, y, tile[3] if y < 15 else tile[2])
            else:
                # Subtle glazed tile sheen inside each 4x4 tile
                in_tl = (x % 4 == 0) and ((y - 3) % 4 == 0)
                if y < 15:
                    c.set(x, y, tile[6] if in_tl else tile[5])
                else:
                    c.set(x, y, tile[5] if in_tl else tile[4])

    # --- Tall Chrome-Framed Sento Mirror (x=2..13, y=3..14) ---
    # 1px wall drop-shadow right & bottom of mirror frame
    c.hline(3, 14, 15, tile[1])
    c.vline(14, 4, 15, tile[2])

    # Brushed steel mirror frame
    c.hline(2, 13, 3, steel[6])
    c.set(13, 3, steel[4])
    c.vline(2, 3, 14, steel[6])
    c.vline(13, 4, 14, steel[2])
    c.hline(2, 13, 14, steel[2])
    c.set(2, 14, steel[4])

    # Steam-wiped reflective mirror glass (x=3..12, y=4..13)
    for y in range(4, 14):
        for x in range(3, 13):
            d = x + y
            if d < 11:
                col = glass[5]
            elif d < 16:
                col = glass[4]
            elif d < 20:
                col = tile[4]
            else:
                col = glass[3]
            c.set(x, y, col)

    # Crisp diagonal white specular streaks across mirror glass
    for rx, ry in [(4, 8), (5, 7), (6, 6), (7, 5), (8, 4)]:
        c.set(rx, ry, white[6])
    for rx, ry in [(6, 10), (7, 9), (8, 8), (9, 7)]:
        c.set(rx, ry, glass[6])

    # --- Dual Hot (Red) & Cold (Blue) Sento Push-Tap Faucets (y=16..19) ---
    # Left Hot-Water Kalan Tap (x=3..6, y=16..19)
    c.set(3, 17, steel[3]); c.set(6, 17, tile[1])  # wall flange + shadow
    c.set(4, 16, red[5]);   c.set(5, 16, red[3])   # red hot push-button top
    c.set(4, 17, steel[6]); c.set(5, 17, steel[4]) # chrome body
    c.set(4, 18, steel[5]); c.set(5, 18, steel[2]) # downward spout
    c.set(4, 19, glass[6])                         # glistening water droplet

    # Right Cold-Water Kalan Tap (x=9..12, y=16..19)
    c.set(9, 17, steel[3]);  c.set(12, 17, tile[1])
    c.set(10, 16, blue[5]);  c.set(11, 16, blue[3])  # blue cold push-button top
    c.set(10, 17, steel[6]); c.set(11, 17, steel[4]) # chrome body
    c.set(10, 18, steel[5]); c.set(11, 18, steel[2]) # downward spout
    c.set(10, 19, glass[5])

    # --- Protruding 3/4 White-Tiled Wash Shelf / Counter (y=20..24, x=0..15) ---
    c.hline(0, 15, 20, tile[2])  # wall-to-shelf back joint
    for y in range(21, 24):
        for x in range(16):
            if x % 4 == 3:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, white[6] if y == 21 else cw[5])
    # Bullnose front counter lip at y=24
    for x in range(16):
        c.set(x, y := 24, cw[4] if x % 4 == 3 else white[6])

    # Sento green bar soap in white soap dish on left shelf (x=1..5, y=20..22)
    c.set(2, 20, grn[5]);   c.set(3, 20, grn[4]);   c.set(4, 20, grn[3])
    c.set(2, 21, grn[4]);   c.set(3, 21, grn[3]);   c.set(4, 21, grn[2]); c.set(5, 21, cw[2])
    c.set(1, 21, white[5]); c.set(2, 22, white[6]); c.set(3, 22, cw[4]);  c.set(4, 22, cw[3])

    # Classic Japanese hinoki wooden washbasin (oke / 湯桶) w/ clear water under right tap (x=8..13, y=20..23)
    cedar, wood = R["cedar"], R["wood"]
    c.set(9, 20, cedar[6]); c.set(10, 20, glass[6]); c.set(11, 20, glass[5]); c.set(12, 20, cedar[4])
    c.set(8, 21, cedar[5]); c.set(9, 21, glass[5]);  c.set(10, 21, glass[4]); c.set(11, 21, glass[4]); c.set(12, 21, cedar[4]); c.set(13, 21, wood[2])
    c.set(8, 22, wood[4]);  c.set(9, 22, cedar[5]);  c.set(10, 22, cedar[4]); c.set(11, 22, wood[4]);  c.set(12, 22, wood[3]);  c.set(13, 22, cw[2])
    c.hline(9, 12, 23, cw[3])  # subtle cast shadow of oke on tiled counter

    # --- Lower Mosaic-Tiled Sento Base Apron (y=25..30, x=0..15) ---
    c.hline(0, 15, 25, tile[0])  # crisp overhang shadow under shelf lip
    # Classic Japanese bathhouse cobalt & aqua ceramic mosaic courses (2px x 2px tiles)
    for y in range(26, 30):
        for x in range(16):
            tx = (x // 2) % 2
            ty = ((y - 26) // 2) % 2
            is_top_left_px = (x % 2 == 0) and ((y - 26) % 2 == 0)
            if y == 26:
                c.set(x, y, glass[5] if is_top_left_px else blue[4])
            elif y in (27, 28):
                if (tx + ty) % 2 == 0:
                    c.set(x, y, blue[4] if is_top_left_px else blue[3])
                else:
                    c.set(x, y, glass[4] if is_top_left_px else tile[3])
            else:
                c.set(x, y, blue[2] if (x % 2 == 0) else tile[2])

    # Wet stone base plinth & floor drain groove (y=30..31, seamless x=0..15)
    for x in range(16):
        c.set(x, 30, tile[1] if x % 4 != 3 else tile[0])
        c.set(x, 31, ink[0] if x % 2 == 0 else ink[1])

    return c.save("jp-ogv2-in-pb-wash-station.png")


# =============================================================================
# 6. jp-ogv2-in-pb-doctor-desk.png (32x32, 2x2)
#    2-Tile Wooden Clinic Doctor's Desk w/ Monitor, Keyboard, Medical Chart & Stethoscope
# =============================================================================
def gen_doctor_desk() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    white, cw, steel = R["white"], R["coolwhite"], R["steel"]
    navy, blue, glass, teal = R["navy"], R["blue"], R["glass"], R["teal"]
    red, grn, yel, kuro = R["red"], R["green"], R["yellow"], R["kuro"]

    # --- Ground Contact Shadow (bottom & right edge, y=29..31, x=1..31) ---
    for y in range(29, 32):
        for x in range(1, 32):
            if y == 31 and (x < 2 or x > 30):
                continue
            c.shadow(x, y, inner=(y <= 30 and 2 <= x <= 29))
    for y in range(15, 30):
        c.shadow(31, y, inner=False)

    # --- 2-Tile Warm Keyaki/Oak Wooden Desk Body (x=1..30, y=13..30) ---
    # 1) Front Under-Desk Architecture: Left Leg + Recessed Kneehole + Right 2-Drawer Pedestal (y=24..30)
    c.hline(1, 30, 24, dw[0])  # deep shadow directly under overhanging desktop lip

    # Left wooden leg panel (x=1..3, y=25..30)
    for y in range(25, 31):
        c.set(1, y, dw[1])
        c.set(2, y, cedar[4] if y < 29 else wood[3])
        c.set(3, y, wood[2])
    c.set(2, 30, steel[4]); c.set(3, 30, steel[2])  # metal leveling foot

    # Recessed kneehole & dark wood modesty panel (x=4..16, y=25..30)
    for y in range(25, 29):
        for x in range(4, 17):
            if y == 25 or x in (4, 16):
                c.set(x, y, dw[1])
            elif y == 28:
                c.set(x, y, dw[0])
            else:
                c.set(x, y, dw[3] if ((x + y) % 4 != 0) else dw[2])
    # Deep floor shadow inside kneehole cavity (y=29..30, x=4..16)
    c.rect(4, 29, 16, 30, R["ink"][0])

    # Right 2-drawer locking pedestal (x=17..30, y=25..30)
    for y in range(25, 31):
        c.set(17, y, wood[2] if y < 30 else dw[1])
        c.set(29, y, wood[2] if y < 30 else dw[1])
        c.set(30, y, dw[0])
    c.hline(17, 29, 30, dw[1])
    c.set(18, 30, steel[3]); c.set(28, 30, steel[2])  # pedestal feet

    # Top shallow instrument drawer (x=18..28, y=25..26)
    for x in range(18, 29):
        c.set(x, 25, cedar[4] if x < 26 else wood[4])
        c.set(x, 26, wood[3])
    c.hline(22, 24, 25, steel[6])  # silver drawer pull
    c.set(27, 25, yel[4])          # brass lock cylinder

    # Drawer divider seam at y=27
    c.hline(18, 28, 27, dw[1])

    # Bottom deep file drawer (x=18..28, y=28..29)
    for x in range(18, 29):
        c.set(x, 28, cedar[4] if x < 25 else wood[4])
        c.set(x, 29, wood[3] if x < 25 else wood[2])
    c.hline(22, 24, 28, steel[6])  # silver drawer pull

    # 2) Wide 3/4 Wooden Desktop Plane (y=13..23, x=1..30)
    c.hline(2, 29, 13, dw[1])
    c.set(1, 14, dw[1]); c.set(30, 14, dw[0])
    for y in range(14, 22):
        c.set(1, y, wood[2] if y < 19 else wood[1])
        c.set(30, y, dw[0])
        for x in range(2, 30):
            # Rich warm plank woodgrain with top-left illumination
            grain = ((x // 3) + y * 2) % 5
            if x + y < 26:
                col = cedar[6] if grain == 0 else cedar[5]
            elif x > 24 and y > 18:
                col = wood[4] if grain == 2 else cedar[3]
            else:
                col = cedar[5] if grain in (0, 3) else (cedar[4] if grain != 2 else wood[5])
            c.set(x, y, col)

    # Thick 2px front desktop bullnose overhang (y=22..23, x=1..30)
    c.hline(1, 30, 22, cedar[6])
    c.set(1, 22, wood[2])
    for x in range(20, 30):
        c.set(x, 22, cedar[5])
    c.set(30, 22, dw[1])
    c.hline(1, 30, 23, wood[3])
    c.set(1, 23, dw[1]); c.set(30, 23, dw[0])

    # --- Clinic EMR Monitor Rising on North/Wall Side (x=4..16, y=3..15) ---
    # Monitor stand base & cast shadow on wood desktop (x=7..14, y=13..15)
    c.hline(8, 14, 15, wood[2])
    c.hline(7, 13, 14, cw[4])
    c.set(7, 14, white[6]); c.set(13, 14, cw[2])
    c.set(9, 13, cw[3]); c.set(10, 13, cw[5]); c.set(11, 13, cw[2])  # swivel neck

    # 3/4 Top casing thickness of monitor (y=3..4, x=5..15)
    c.hline(5, 15, 3, steel[1])
    c.hline(5, 15, 4, white[6])
    c.set(4, 4, steel[1]); c.set(15, 4, cw[4]); c.set(16, 4, steel[0])

    # Monitor outer bezel (x=4..16, y=5..12)
    for y in range(5, 13):
        c.set(4, y, steel[1])
        c.set(5, y, white[6] if y < 11 else cw[5])
        c.set(15, y, cw[3] if y < 10 else cw[2])
        c.set(16, y, steel[0])
    c.hline(5, 15, 12, cw[3])
    c.hline(4, 16, 13, steel[1])
    c.set(14, 12, grn[5])  # glowing green power LED

    # Recessed dark clinic EMR screen (x=6..14, y=5..11)
    c.rect(6, 5, 14, 11, navy[0])
    # Top EMR window title bar (y=5..6)
    c.hline(6, 14, 5, glass[1])
    c.hline(7, 13, 6, blue[4])
    c.set(13, 6, red[4])
    # Crisp white chart rows + green vital waveform on right
    c.hline(7, 11, 8, white[6])
    c.hline(7, 10, 10, cw[4])
    c.set(12, 8, teal[4]); c.set(13, 7, grn[5]); c.set(13, 8, grn[4]); c.set(14, 9, teal[4])
    # Subtle glass glint on top-left corner of screen
    c.set(6, 6, glass[5]); c.set(6, 7, glass[3])

    # --- Compact White Keyboard & Mouse on Left Desktop (x=4..16, y=17..20) ---
    # Keyboard cast shadow
    c.hline(5, 13, 21, wood[3])
    c.vline(13, 18, 20, wood[3])
    # Keyboard body (x=4..12, y=17..20)
    c.rect(4, 17, 12, 20, white[6])
    c.hline(4, 12, 17, cw[3])
    c.vline(12, 17, 20, cw[3])
    c.hline(4, 12, 20, cw[4])
    # Textured keycap rows + spacebar
    for kx in range(5, 12):
        c.set(kx, 18, cw[2] if kx % 2 == 1 else white[5])
        c.set(kx, 19, cw[3] if kx in (7, 8, 9) else (cw[2] if kx % 2 == 0 else white[5]))

    # Teal clinic mousepad & white corded mouse (x=14..16, y=18..20)
    c.rect(14, 18, 16, 20, teal[2])
    c.set(14, 18, teal[3])
    c.set(15, 18, white[6]); c.set(15, 19, cw[4])  # mouse

    # --- Upright Clinic Pen/Instrument Cup at Back-Right Edge (x=25..28, y=9..15) ---
    # Gives vertical balance on the wall side without floating objects
    c.set(25, 10, red[4]); c.set(25, 11, red[3])     # red pen nib
    c.set(26, 9, blue[4]); c.set(26, 10, blue[3])    # blue pen
    c.set(27, 10, yel[5]); c.set(27, 11, cedar[6])   # wooden tongue depressor / thermometer
    # White ceramic clinic cup (x=25..28, y=11..15)
    c.vline(24, 11, 14, steel[2])
    c.vline(28, 11, 14, steel[1])
    for y in range(11, 15):
        c.set(25, y, white[6])
        c.set(26, y, white[5] if y != 13 else red[4])  # tiny red clinic cross dot on cup!
        c.set(27, y, cw[3])
    c.hline(25, 28, 15, wood[2])  # shadow on desk

    # --- Medical Chart Clipboard ("서류") on Right Desktop (x=17..23, y=14..20) ---
    # Angled/stacked chart folder + white patient sheet
    c.hline(18, 23, 20, wood[2])  # shadow under clipboard
    c.vline(23, 15, 20, wood[2])
    c.rect(17, 14, 22, 19, wood[3])  # brown clipboard backing
    c.rect(18, 15, 22, 19, white[6])
    c.vline(22, 15, 19, cw[4])
    c.hline(18, 22, 19, cw[4])
    # Silver metal clip at top of clipboard (x=19..21, y=14)
    c.set(19, 14, steel[6]); c.set(20, 14, steel[5]); c.set(21, 14, steel[3])
    # Tiny chart text lines + red hanko seal dot
    c.hline(19, 21, 16, cw[2])
    c.hline(19, 20, 17, cw[2])
    c.set(21, 18, red[4])

    # --- Doctor's Stethoscope ("청진기") Curled on Right Desktop (x=23..29, y=16..21) ---
    # Silver binaural earpieces (U-prong) at x=25..28, y=16..17
    c.set(25, 16, white[6]); c.set(28, 16, steel[6])
    c.set(26, 17, steel[6]); c.set(27, 17, steel[5]); c.set(28, 17, steel[3])
    # High-contrast dark navy/kuro flexible stethoscope tubing looping across x=25..29, y=18..20
    for tx, ty, tcol in [
        (27, 18, kuro[1]), (28, 18, kuro[0]),
        (28, 19, kuro[0]), (27, 20, kuro[0]),
        (26, 20, kuro[1]), (25, 19, kuro[1]),
    ]:
        c.set(tx, ty, tcol)
    # Round silver chestpiece / diaphragm resting at x=23..25, y=19..21
    c.set(24, 19, white[6]); c.set(25, 19, steel[4])
    c.set(23, 20, steel[6]); c.set(24, 20, steel[5]); c.set(25, 20, steel[2])
    c.set(24, 21, kuro[1]);  c.set(25, 21, wood[2])

    return c.save("jp-ogv2-in-pb-doctor-desk.png")


def main() -> None:
    paths = [
        gen_massage_chair(),
        gen_med_cabinet(),
        gen_office_chair_n(),
        gen_office_chair_s(),
        gen_wash_station(),
        gen_doctor_desk(),
    ]
    for p in paths:
        print(f"Generated: {p.relative_to(REPO_ROOT)} ({Image.open(p).size})")


if __name__ == "__main__":
    main()
