#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 1 Batch 8 (b08_in_shop_furniture).

Generates 5 Gold-standard 3/4 top-down RPG objects for `sengoku_edo`:
  1. se-ogv2-in-shop-counter.png (32x32, 2x2) - Edo merchant ledger counter (choba + choba-goshi)
  2. se-ogv2-in-cash-box.png     (16x32, 1x2) - Edo iron-banded zelkova strongbox (zenibako/senryobako)
  3. se-ogv2-in-writing-desk.png (16x32, 1x2) - Edo scholar's low writing desk (fuzukue)
  4. se-ogv2-in-tansu.png        (32x32, 2x2) - Edo zelkova chest of drawers (isho-dansu/choba-dansu)
  5. se-ogv2-in-window-shoji.png (32x32, 2x2) - Edo interior cypress shoji lattice window (shoji-mado)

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


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            allowed_rgb.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed_rgb


R, ALLOWED_RGB = load_ramps()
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
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}) in {filename}: {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y}) in {filename}"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}) in {filename}: {(r,g,b)}"
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. se-ogv2-in-shop-counter.png (32x32, 2x2)
#    Edo Merchant Ledger Counter (Choba + Folding Lattice Screen Choba-Goshi)
# =============================================================================
def gen_shop_counter() -> Path:
    c = Canvas(32, 32)
    dw, wood, cedar, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    kuro, steel, yel = R["kuro"], R["steel"], R["yellow"]
    white, cream, kinari = R["white"], R["cream"], R["kinari"]
    navy, ink, stone, straw, red = R["navy"], R["ink"], R["stone"], R["straw"], R["red"]

    # --- Ground Contact Shadow (bottom y=29..31 & right x=29..30) ---
    for y in range(29, 32):
        for x in range(2, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(7, 30):
        c.shadow(29, y, inner=(y >= 16))
        if y >= 17:
            c.shadow(30, y, inner=False)

    # --- 3/4 Interior Dark-Timber Low Desk (choba-zukue, x=4..26, y=6..16) ---
    # Rear bevel & outline of low desk (clerk sits behind y=6 between side lattice wings)
    c.hline(4, 26, 6, dw[1])
    c.hline(5, 25, 7, cha[3])
    for y in range(8, 17):
        for x in range(4, 27):
            # Right wing casts 1px shadow onto right edge of desk
            if x == 26:
                c.set(x, y, dw[0])
                continue
            # Rich dark zelkova/walnut plank grain with top-left warm sheen
            plank_seam = (y in (10, 13))
            grain = (x * 3 + y * 2) % 7
            if plank_seam:
                col = dw[2] if x < 16 else dw[1]
            elif x + y < 20:
                col = cha[4] if grain in (1, 4) else (dw[5] if grain != 0 else cha[3])
            elif x + y > 32:
                col = dw[2] if grain != 2 else dw[3]
            else:
                col = dw[4] if grain in (0, 3, 5) else cha[3]
            c.set(x, y, col)

    # --- Props on Choba Desk ---
    # A) Open Paper Account Ledger Book (daifukucho, x=5..13, y=8..14)
    # Cast shadow on desk right & bottom
    c.hline(6, 14, 15, dw[0])
    c.vline(14, 9, 14, dw[1])
    # Dark indigo cloth cover rim peeking around pages
    c.rect(5, 8, 13, 14, navy[1])
    c.hline(5, 13, 8, navy[2])
    c.vline(5, 8, 13, navy[2])
    c.hline(5, 13, 14, navy[0])
    # Open left & right kozo-washi pages (x=6..8 and x=10..12, y=8..13)
    for py in range(8, 14):
        for px in (6, 7, 8):
            c.set(px, py, white[6] if (px < 8 and py < 12) else (cream[6] if px < 8 else cream[4]))
        for px in (10, 11, 12):
            c.set(px, py, cream[6] if (px == 11 and py < 12) else (white[5] if px == 10 else cream[5]))
    # Page fore-edge thickness at y=14
    c.hline(6, 8, 14, cream[3])
    c.hline(10, 12, 14, cream[3])
    # Center stitched binding spine (x=9, y=8..14)
    c.vline(9, 8, 14, kinari[2])
    c.set(9, 9, white[6])   # white paper cord tie 1
    c.set(9, 12, white[6])  # white paper cord tie 2
    # Clean non-text vertical ledger ink strokes & vermilion seal dot
    for lx, ly, lcol in [
        (6, 9, stone[2]), (6, 10, ink[2]),
        (7, 9, ink[2]), (7, 11, stone[2]), (7, 12, ink[2]),
        (11, 9, ink[2]), (11, 10, stone[2]), (11, 12, ink[2]),
        (12, 9, stone[2]), (12, 11, ink[2]),
        (6, 12, red[3]),  # tiny red merchant hanko stamp
    ]:
        c.set(lx, ly, lcol)

    # B) Wooden Abacus (soroban, x=15..21, y=9..13)
    c.hline(16, 22, 14, dw[0])
    c.vline(22, 10, 13, dw[1])
    # Ebony/boxwood outer frame
    c.rect(15, 9, 21, 13, dw[1])
    c.hline(15, 20, 9, wood[2])
    c.set(15, 9, cha[4])
    c.hline(15, 21, 13, dw[0])
    # Interior bead deck (x=16..20, y=10..12)
    # Row y=10: upper heaven beads (go-dama)
    for bx, bcol in [(16, yel[5]), (17, cedar[6]), (18, dw[0]), (19, yel[4]), (20, cedar[5])]:
        c.set(bx, 10, bcol)
    # Row y=11: central dividing beam (hari)
    c.hline(16, 20, 11, cha[4])
    c.set(20, 11, wood[3])
    # Row y=12: lower earth beads (ichi-dama)
    for bx, bcol in [(16, cedar[6]), (17, dw[0]), (18, yel[5]), (19, yel[4]), (20, cedar[5])]:
        c.set(bx, 12, bcol)

    # C) Black Inkstone (suzuri, x=22..24, y=10..14) & Calligraphy Brush (fude, x=25, y=8..14)
    # Suzuri stone body
    c.rect(22, 10, 24, 14, kuro[1])
    c.hline(22, 24, 10, kuro[3])
    c.vline(22, 10, 13, kuro[2])
    c.hline(22, 24, 14, kuro[0])
    # Wet sumi ink pool + specular glint
    c.set(23, 11, steel[5])
    c.set(23, 12, ink[0])
    c.set(23, 13, kuro[0])
    # Tiny celadon brush rest under brush at (24..25, 11)
    c.set(24, 11, R["teal"][4])
    # Bamboo calligraphy brush resting along x=25, y=8..14
    c.set(25, 8, straw[5])
    c.set(25, 9, straw[4])
    c.set(25, 10, cedar[5])
    c.set(25, 11, straw[4])
    c.set(25, 12, dw[1])      # dark horn ferrule
    c.set(25, 13, white[6])   # white bristle tuft
    c.set(25, 14, ink[0])     # sumi-dipped tip

    # --- 3-Sided Folding Lattice Screen (choba-goshi) ---
    # 1) Left receding wing (x=2..4, y=4..17) & Right receding wing (x=26..28, y=4..17)
    for wy in range(4, 18):
        # Left wing: outer outline x=1..2, sunlit top cap x=2..3, inner rim x=4
        c.set(2, wy, dw[1] if wy == 4 else cha[5])
        c.set(3, wy, dw[2] if wy == 4 else cha[6] if wy < 12 else cha[5])
        c.set(4, wy, dw[1] if wy in (4, 17) else wood[3])
        c.set(1, wy, dw[1] if wy < 14 else dw[0])
        # Right wing: inner rim x=26, top cap x=27, outer dark edge x=28
        c.set(26, wy, dw[1] if wy == 4 else wood[2])
        c.set(27, wy, dw[1] if wy == 4 else cha[4] if wy < 11 else cha[3])
        c.set(28, wy, dw[0])

    # Brass corner caps on back ends of side lattice wings (y=4..5)
    c.set(2, 4, yel[4]); c.set(3, 4, yel[5]); c.set(2, 5, yel[3])
    c.set(27, 4, yel[4]); c.set(28, 4, yel[2]); c.set(27, 5, yel[3])

    # 2) Front Top Rail of Choba-Goshi (kasagi, x=1..28, y=16..18)
    c.hline(2, 27, 16, cha[6])
    c.hline(18, 27, 16, cha[5])
    c.hline(2, 27, 17, cha[4])
    c.hline(19, 27, 17, cha[3])
    c.set(1, 16, dw[1]); c.set(1, 17, dw[1])
    c.set(28, 16, dw[0]); c.set(28, 17, dw[0])
    # Brass corner L-plates & folding panel hinge pins along top rail
    c.set(2, 16, yel[5]); c.set(3, 16, yel[4]); c.set(2, 17, yel[3])
    c.set(26, 16, yel[4]); c.set(27, 16, yel[3]); c.set(27, 17, yel[2])
    c.set(10, 16, yel[5]); c.set(10, 17, yel[3])
    c.set(19, 16, yel[4]); c.set(19, 17, yel[2])

    # Under-rail overhang shadow at y=18
    c.hline(2, 27, 18, dw[0])
    c.set(1, 18, dw[1]); c.set(28, 18, dw[0])

    # 3) Front Vertical Folding Lattice Panels (y=19..27, x=1..28)
    # Recessed interior backing behind lattice (dark shadow + warm glimpse of desk drawers)
    c.rect(3, 19, 26, 27, dw[0])
    c.hline(5, 24, 20, dw[2])
    c.hline(5, 24, 21, dw[1])
    c.set(14, 20, yel[2])  # subtle glint of inner desk drawer pull behind lattice

    # Outer & folding panel stiles at x=1..2, x=10, x=19, x=27..28
    for y in range(19, 28):
        c.set(1, y, dw[1] if y < 25 else dw[0])
        c.set(2, y, cha[4] if y < 24 else cha[3])
        c.set(10, y, wood[3] if y < 24 else wood[2])
        c.set(19, y, wood[2] if y < 24 else wood[1])
        c.set(27, y, cha[2] if y < 24 else dw[2])
        c.set(28, y, dw[0])

    # Horizontal lattice cross-rails (nuki) at y=22 and y=25
    for ry in (22, 25):
        for x in range(3, 27):
            if x in (10, 19):
                continue
            c.set(x, ry, cha[3] if x < 16 else wood[2])

    # Fine vertical wooden lattice spindles (koshi-ko) inside the 3 folding bays:
    # Left bay (x=3..9): bars at 4, 6, 8
    # Center bay (x=11..18): bars at 12, 14, 16, 18 -> let's space evenly at 11, 13, 15, 17
    # Right bay (x=20..26): bars at 21, 23, 25
    spindle_xs = [4, 6, 8, 11, 13, 15, 17, 21, 23, 25]
    for sx in spindle_xs:
        for y in range(19, 28):
            if y == 19:
                col = cedar[3] if sx < 16 else wood[2]
            elif y in (22, 25):
                col = cedar[5] if sx < 16 else cedar[4]
            else:
                col = cedar[5] if (sx < 12 and y < 24) else (cedar[4] if sx < 20 else wood[4])
            c.set(sx, y, col)

    # Brass/iron folding hinges on panel joints (x=10, x=19 at y=20 and y=26)
    for hx in (10, 19):
        c.set(hx, 20, yel[3])
        c.set(hx, 26, kuro[3])

    # 4) Stepped Heavy Timber Base Sill (dodai, y=28..29, x=1..28) & Iron Corner Brackets
    c.hline(1, 28, 28, cha[4])
    c.hline(18, 28, 28, cha[3])
    c.hline(1, 28, 29, dw[1])
    c.hline(16, 28, 29, dw[0])
    # Wrought-iron corner shoes & mid-joint brackets
    for bx in (1, 10, 19, 27):
        c.set(bx, 28, steel[4] if bx < 15 else kuro[3])
        c.set(bx + (1 if bx < 27 else 0), 28, kuro[2])
        c.set(bx, 29, kuro[1] if bx < 15 else kuro[0])

    return c.save("se-ogv2-in-shop-counter.png")


# =============================================================================
# 2. se-ogv2-in-cash-box.png (16x32, 1x2)
#    Traditional Edo Merchant Strongbox / Coin Chest (Zenibako / Senryobako)
# =============================================================================
def gen_cash_box() -> Path:
    c = Canvas(16, 32)
    dw, wood, cha = R["darkwood"], R["wood"], R["cha"]
    kuro, steel, yel, ink = R["kuro"], R["steel"], R["yellow"], R["ink"]

    # --- Ground Contact Shadow (y=28..30, x=2..15 & right edge x=14..15) ---
    for y in range(28, 31):
        for x in range(2, 16):
            if y == 30 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 14))
    for y in range(13, 29):
        c.shadow(14, y, inner=(y >= 18))
        if y >= 20:
            c.shadow(15, y, inner=False)

    # --- 3/4 Top Lid Face (y=10..17, x=1..13; 8px top of 19px chest = 42% top face) ---
    # Aged dark zelkova wood (keyaki) lid planks
    for y in range(10, 18):
        for x in range(1, 14):
            if y == 10 and x in (1, 13):
                continue  # slight 1px perspective corner chamfer
            if y == 10:
                c.set(x, y, dw[1] if x < 9 else dw[0])
            elif x == 1:
                c.set(x, y, dw[2] if y < 15 else dw[1])
            elif x == 13:
                c.set(x, y, dw[0])
            elif y == 17:
                # Slight top bevel highlight along front lip of heavy lid
                c.set(x, y, cha[5] if x < 8 else cha[4])
            else:
                # Rich dark aged zelkova wood grain (top-left lit)
                grain = (x * 2 + y) % 5
                if x + y < 17:
                    col = cha[4] if grain == 1 else dw[5]
                elif x + y > 23:
                    col = dw[2] if grain != 0 else dw[3]
                else:
                    col = dw[4] if grain in (0, 2) else cha[3]
                c.set(x, y, col)

    # Heavy Wrought-Iron Straps (obisugane) & Corner Brackets on Top Lid
    # Left iron strap (x=3..4, y=10..17) & Right iron strap (x=10..11, y=10..17)
    for sx in (3, 10):
        lit_strap = (sx == 3)
        c.set(sx, 10, kuro[2] if lit_strap else kuro[1])
        c.set(sx + 1, 10, kuro[1])
        for y in range(11, 17):
            c.set(sx, y, steel[4] if (lit_strap and y in (11, 14)) else (kuro[3] if lit_strap else kuro[2]))
            c.set(sx + 1, y, kuro[2] if lit_strap else kuro[1])
        # Front bevel highlight where iron straps wrap over y=17
        c.set(sx, 17, steel[5] if lit_strap else steel[4])
        c.set(sx + 1, 17, kuro[3] if lit_strap else kuro[2])

    # Wrought-iron corner brackets (kado-kanagu) on all 4 corners of lid
    # Back-left (x=1..2, y=11..12)
    c.set(1, 11, kuro[3]); c.set(2, 11, steel[4]); c.set(1, 12, kuro[2])
    # Back-right (x=12..13, y=11..12)
    c.set(12, 11, kuro[2]); c.set(13, 11, kuro[0]); c.set(12, 12, kuro[1])
    # Front-left (x=1..2, y=16..17)
    c.set(1, 16, kuro[3]); c.set(2, 16, steel[4]); c.set(1, 17, steel[4]); c.set(2, 17, kuro[3])
    # Front-right (x=12..13, y=16..17)
    c.set(12, 16, kuro[2]); c.set(13, 16, kuro[1]); c.set(12, 17, steel[3]); c.set(13, 17, kuro[1])

    # Zenibako wrought-iron coin-drop slot plate in center of lid (x=6..8, y=13..14)
    c.hline(6, 8, 13, ink[0])     # dark beveled coin slot opening
    c.set(5, 13, kuro[3]); c.set(9, 13, kuro[1])
    c.hline(5, 9, 14, kuro[2])
    c.set(6, 14, steel[4])        # metallic rim catchlight

    # --- Shaded Front Vertical Chest Body (y=18..28, x=1..13) ---
    # Deep lid overhang seam at y=18
    c.hline(1, 13, 18, dw[0])
    c.set(3, 18, kuro[0]); c.set(4, 18, kuro[1])
    c.set(10, 18, kuro[0]); c.set(11, 18, kuro[0])

    # Aged dark zelkova wood front face (y=19..26)
    for y in range(19, 27):
        for x in range(1, 14):
            if x == 1:
                c.set(x, y, kuro[1] if y in (19, 26) else dw[1])
            elif x == 13:
                c.set(x, y, kuro[0] if y in (19, 26) else dw[0])
            else:
                if x < 6:
                    col = dw[4] if (y % 3 == 1) else cha[2]
                elif x < 10:
                    col = dw[3] if (y % 2 == 0) else dw[2]
                else:
                    col = dw[2] if y < 23 else dw[1]
                c.set(x, y, col)

    # Vertical Wrought-Iron Straps & Rivets continuing down front face (x=3..4 and x=10..11)
    for sx in (3, 10):
        lit_s = (sx == 3)
        for y in range(19, 27):
            is_rivet = (y in (20, 24))
            c.set(sx, y, steel[4] if (is_rivet and lit_s) else (steel[3] if is_rivet else (kuro[2] if lit_s else kuro[1])))
            c.set(sx + 1, y, kuro[1] if lit_s else kuro[0])

    # Horizontal wrought-iron mid-band across x=1..13 at y=22
    for x in range(2, 13):
        if x not in (3, 4, 10, 11):
            c.set(x, 22, kuro[2] if x < 7 else kuro[1])

    # Side iron carrying bail ring peeking on left & right (x=0, x=14 at y=21..22)
    c.set(0, 21, kuro[2]); c.set(0, 22, kuro[1])
    c.set(14, 21, kuro[1]); c.set(14, 22, kuro[0])

    # Ornate Front Iron Lockplate (maekanagu) & Gleaming Brass Keyhole (x=5..9, y=19..24)
    c.rect(5, 19, 9, 24, kuro[1])
    c.hline(5, 9, 19, kuro[3])
    c.set(5, 19, steel[4])
    c.set(5, 24, dw[2]); c.set(9, 24, dw[1])  # lobed shield bottom corners
    c.hline(6, 8, 24, kuro[0])
    # Brass keyhole boss (x=6..8, y=20..23)
    c.set(6, 20, yel[5]); c.set(7, 20, yel[4]); c.set(8, 20, yel[3])
    c.set(6, 21, yel[4]); c.set(7, 21, ink[0]); c.set(8, 21, yel[2])  # dark upper keyhole
    c.set(6, 22, yel[3]); c.set(7, 22, ink[0]); c.set(8, 22, yel[2])  # keyhole slot
    c.set(7, 23, yel[3])                                              # brass clasp tip

    # Heavy Iron-Shod Base Skids / Corner Feet (y=27..28)
    c.hline(1, 13, 27, dw[1])
    c.hline(8, 13, 27, dw[0])
    # Left iron-shod foot (x=1..4, y=27..28)
    c.set(1, 27, kuro[2]); c.set(2, 27, steel[3]); c.set(3, 27, kuro[2]); c.set(4, 27, kuro[1])
    c.hline(1, 4, 28, kuro[0])
    # Right iron-shod foot (x=10..13, y=27..28)
    c.set(10, 27, kuro[1]); c.set(11, 27, kuro[2]); c.set(12, 27, kuro[1]); c.set(13, 27, kuro[0])
    c.hline(10, 13, 28, kuro[0])
    # Recessed floor shadow gap between feet (x=5..9, y=28)
    c.hline(5, 9, 28, ink[0])

    return c.save("se-ogv2-in-cash-box.png")


# =============================================================================
# 3. se-ogv2-in-writing-desk.png (16x32, 1x2)
#    Edo Scholar's Low Writing Desk (Fuzukue)
# =============================================================================
def gen_writing_desk() -> Path:
    c = Canvas(16, 32)
    dw, wood, cedar, cha, fw = R["darkwood"], R["wood"], R["cedar"], R["cha"], R["floorwood"]
    white, cream = R["white"], R["cream"]
    kuro, steel, ink, yel = R["kuro"], R["steel"], R["ink"], R["yellow"]
    teal, straw, red = R["teal"], R["straw"], R["red"]

    # --- Ground Contact Shadow under Left & Right Trestle Legs (y=27..30) ---
    for x in range(2, 15):
        c.shadow(x, 29, inner=(x <= 5 or x >= 11))
    for x in range(11, 16):
        c.shadow(x, 28, inner=(x <= 14))
    c.shadow(3, 28, inner=True); c.shadow(4, 28, inner=True)
    for x in range(3, 6):
        c.shadow(x, 30, inner=False)
    for x in range(11, 15):
        c.shadow(x, 30, inner=False)
    for y in range(19, 29):
        c.shadow(14, y, inner=(y >= 22))
        if y >= 24:
            c.shadow(15, y, inner=False)

    # --- 3/4 Warm Polished Wood Tabletop (x=2..12, y=11..18; 8px of 18px = 44% top face) ---
    c.hline(2, 12, 11, wood[2])  # crisp rear tabletop edge
    for y in range(12, 18):
        for x in range(2, 13):
            grain = (x * 3 + y) % 6
            if x + y < 18:
                col = cedar[5] if grain != 0 else cha[6]
            elif x + y > 25:
                col = cha[4] if grain != 2 else fw[3]
            else:
                col = cha[5] if grain in (1, 3, 4) else fw[4]
            c.set(x, y, col)

    # Bevelled front lip of tabletop (y=18..19)
    c.hline(2, 12, 18, cedar[6])
    c.hline(8, 12, 18, cha[6])
    c.hline(2, 12, 19, wood[2])
    c.hline(8, 12, 19, wood[1])

    # Bevelled Upturned Scroll Ends (fudegae / 筆返し) at Left (x=0..1) & Right (x=13..14)
    # Left upturned scroll wing (rises 1px higher at y=10..19)
    c.set(1, 10, wood[2])
    for y in range(11, 18):
        c.set(0, y, wood[2] if y < 15 else wood[1])
        c.set(1, y, cedar[6] if y < 15 else cha[6])
    # Front spiral scroll end on left (y=18..19)
    c.set(0, 18, wood[3]); c.set(1, 18, cedar[6])
    c.set(0, 19, wood[1]); c.set(1, 19, cha[4])

    # Right upturned scroll wing (x=13..14, y=10..19)
    c.set(13, 10, wood[2])
    for y in range(11, 18):
        c.set(13, y, cha[5] if y < 15 else cha[4])
        c.set(14, y, wood[1] if y < 15 else dw[1])
    # Front spiral scroll end on right (y=18..19)
    c.set(13, 18, cedar[5]); c.set(14, 18, wood[1])
    c.set(13, 19, wood[2]); c.set(14, 19, dw[0])

    # --- Stationery on Scholar's Tabletop ---
    # 1) Unrolled White Washi Paper Sheet (x=3..7, y=12..17)
    c.vline(8, 13, 17, cha[3])  # subtle paper edge shadow
    for y in range(12, 18):
        for x in range(3, 8):
            if y == 12:
                # Slight top scroll roll highlight
                c.set(x, y, white[6] if x < 6 else cream[6])
            elif y == 17:
                # Lower unrolled edge curl
                c.set(x, y, cream[4] if x > 4 else cream[5])
            else:
                c.set(x, y, white[6] if (x + y < 19) else white[5])
    # Delicate non-text sumi brush marks + tiny red seal on washi
    c.set(4, 13, ink[2]); c.set(4, 14, ink[1])
    c.set(6, 13, ink[1]); c.set(6, 15, ink[2])
    c.set(4, 16, red[3])

    # 2) Small Ceramic Water Dropper (suiteki, x=9..10, y=12..13)
    c.set(9, 12, white[6])    # porcelain specular dot
    c.set(10, 12, teal[4])
    c.set(9, 13, teal[3])
    c.set(10, 13, teal[1])

    # 3) Black Inkstone (suzuri, x=10..12, y=14..17)
    c.rect(10, 14, 12, 17, kuro[1])
    c.hline(10, 12, 14, kuro[2])
    c.vline(10, 14, 16, kuro[2])
    c.hline(10, 12, 17, kuro[0])
    c.set(11, 15, steel[4])   # wet ink sheen
    c.set(11, 16, ink[0])     # deep black sumi well

    # 4) Calligraphy Brush (fude, x=8, y=12..17)
    c.set(8, 12, straw[5])
    c.set(8, 13, straw[4])
    c.set(8, 14, cedar[5])
    c.set(8, 15, dw[1])       # dark horn collar
    c.set(8, 16, white[6])    # white hair tuft
    c.set(8, 17, ink[0])      # ink-dipped tip

    # --- Tucked Twin Drawers & Sculpted Trestle Legs (y=20..28, x=1..13) ---
    # Overhang shadow beneath tabletop (y=20)
    c.hline(1, 13, 20, dw[0])

    # Twin tucked shallow drawers (hikidashi, y=21..23): Left x=3..6, Right x=8..11
    c.vline(7, 21, 24, dw[1])  # center drawer divider
    for dx0, dx1 in [(3, 6), (8, 11)]:
        lit_d = (dx0 == 3)
        c.hline(dx0, dx1, 21, cha[4] if lit_d else cha[3])
        for x in range(dx0, dx1 + 1):
            c.set(x, 22, wood[4] if lit_d else wood[3])
        c.hline(dx0, dx1, 23, dw[1])
        # Tiny wrought-iron & brass drawer pull
        px = dx0 + 1
        c.set(px, 22, yel[3])
        c.set(px + 1, 22, kuro[0])
    # Bottom drawer apron molding at y=24 (x=3..11)
    c.hline(3, 11, 24, dw[0])

    # Left Trestle Leg Assembly (x=1..3, y=20..28)
    for y in range(20, 29):
        c.set(1, y, wood[1] if y < 26 else dw[1])
        c.set(2, y, cha[4] if y < 26 else cha[3])
        if y >= 24:
            c.set(3, y, wood[2] if y < 27 else dw[1])
    # Left foot runner shoe (y=27..28, x=1..3)
    c.set(1, 27, cha[3]); c.set(2, 27, cedar[4]); c.set(3, 27, wood[2])
    c.hline(1, 3, 28, dw[0])

    # Right Trestle Leg Assembly (x=11..13, y=20..28)
    for y in range(20, 29):
        if y >= 24:
            c.set(11, y, wood[2] if y < 27 else dw[1])
        c.set(12, y, cha[3] if y < 26 else wood[2])
        c.set(13, y, dw[1] if y < 25 else dw[0])
    # Right foot runner shoe (y=27..28, x=11..13)
    c.set(11, 27, wood[2]); c.set(12, 27, cha[3]); c.set(13, 27, dw[0])
    c.hline(11, 13, 28, dw[0])

    # Open kneeling space under drawers (x=4..10, y=25..28):
    # Subtle 1px shadow cast just beneath apron at y=25, leaving y=26..27 genuinely open!
    c.hline(4, 10, 25, ink[1])

    return c.save("se-ogv2-in-writing-desk.png")


# =============================================================================
# 4. se-ogv2-in-tansu.png (32x32, 2x2)
#    Traditional Edo Wooden Chest of Drawers (Isho-Dansu / Choba-Dansu)
# =============================================================================
def gen_tansu() -> Path:
    c = Canvas(32, 32)
    dw, wood, cha, aka, brk = R["darkwood"], R["wood"], R["cha"], R["aka"], R["brick"]
    kuro, steel, yel = R["kuro"], R["steel"], R["yellow"]

    # --- Ground Contact Shadow (y=29..31, x=3..30 & right edge x=29..30) ---
    for y in range(29, 32):
        for x in range(3, 31):
            if y == 31 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(5, 30):
        c.shadow(29, y, inner=(y >= 12))
        if y >= 14:
            c.shadow(30, y, inner=False)

    # --- 3/4 Top Plane: Warm Red-Brown Zelkova/Paulownia Top (y=2..10, x=2..28; 9px/28px = 32%) ---
    c.hline(2, 28, 2, aka[0])
    for y in range(3, 10):
        for x in range(2, 29):
            if x == 2:
                c.set(x, y, aka[2] if y < 7 else aka[1])
                continue
            if x == 28:
                c.set(x, y, dw[0])
                continue
            # Rich warm red-brown keyaki wood grain with sunlit top-left sheen
            plank_seam = (y == 6)
            swirl = (x * 3 + y * 2) % 7
            if plank_seam:
                col = aka[3] if x < 18 else aka[2]
            elif x + y < 17:
                col = cha[6] if swirl in (1, 4) else aka[5]
            elif x + y > 29:
                col = aka[3] if swirl != 2 else brk[3]
            else:
                col = aka[4] if swirl in (0, 3, 5) else cha[5]
            c.set(x, y, col)

    # Crisp sunlit front-top bevel lip at y=10
    c.hline(2, 28, 10, aka[6])
    c.hline(17, 28, 10, aka[5])
    c.set(2, 10, cha[6]); c.set(28, 10, aka[2])

    # Wrought-Iron Corner Hardware (kado-kanagu) on 3/4 Top Plane
    # Back-left (x=2..4, y=2..3) & Back-right (x=26..28, y=2..3)
    c.set(2, 2, kuro[2]); c.set(3, 2, steel[4]); c.set(4, 2, kuro[2]); c.set(2, 3, kuro[2]); c.set(3, 3, kuro[1])
    c.set(26, 2, kuro[2]); c.set(27, 2, kuro[1]); c.set(28, 2, kuro[0]); c.set(27, 3, kuro[1]); c.set(28, 3, kuro[0])
    # Front-left (x=2..4, y=9..10) & Front-right (x=26..28, y=9..10) + Mid-divider clip (x=18)
    c.set(2, 9, kuro[3]); c.set(3, 9, kuro[2]); c.set(2, 10, steel[5]); c.set(3, 10, steel[4]); c.set(4, 10, kuro[2])
    c.set(26, 10, kuro[2]); c.set(27, 9, kuro[2]); c.set(27, 10, steel[4]); c.set(28, 9, kuro[1]); c.set(28, 10, kuro[1])
    c.set(18, 9, kuro[2]); c.set(18, 10, steel[4])

    # --- Front Vertical Cabinet Face (y=11..29, x=2..28) ---
    # Top overhang shadow seam at y=11
    c.hline(2, 28, 11, dw[0])

    # Cabinet frame background & outer stiles
    c.rect(2, 12, 28, 28, aka[2])
    for y in range(12, 29):
        c.set(2, y, aka[1] if y < 22 else dw[1])
        c.set(3, y, aka[4] if y < 22 else aka[3])
        c.set(18, y, aka[2] if y < 22 else dw[2])  # asymmetrical vertical stile!
        c.set(27, y, aka[2] if y < 22 else aka[1])
        c.set(28, y, dw[0])

    # Modular two-piece stacking rail (kasane-dansu seam) at y=17
    c.hline(3, 27, 17, dw[1])
    # Side wrought-iron carrying bail handles (tesage-kanagu) peeking at x=1 and x=29 (y=15..17)
    c.set(1, 15, steel[3]); c.set(1, 16, kuro[2]); c.set(1, 17, kuro[1])
    c.set(29, 15, kuro[2]); c.set(29, 16, kuro[1]); c.set(29, 17, kuro[0])
    # Iron corner clips on front stiles (top y=12, mid-stack y=17, base y=27)
    for cy in (12, 17, 27):
        c.set(2, cy, kuro[2]); c.set(3, cy, steel[4] if cy < 27 else kuro[3])
        c.set(27, cy, kuro[2]); c.set(28, cy, kuro[0])

    # Helper to render an Edo zelkova/paulownia drawer with grain, iron lockplate & warabite pulls
    def draw_drawer(x0: int, y0: int, x1: int, y1: int, twin_pulls: bool = True) -> None:
        # Top sunlit wood bevel & bottom drawer recess seam
        for x in range(x0, x1 + 1):
            c.set(x, y0, cha[5] if x < 16 else aka[5])
            c.set(x, y1, dw[0])
        # Warm red-brown wood grain interior
        for y in range(y0 + 1, y1):
            for x in range(x0, x1 + 1):
                if x == x0:
                    c.set(x, y, aka[4])
                elif x == x1:
                    c.set(x, y, aka[2])
                else:
                    g = (x * 2 + y) % 5
                    if x < 15:
                        col = aka[4] if g in (0, 2, 3) else (cha[4] if g == 1 else brk[4])
                    else:
                        col = aka[3] if g != 1 else cha[3]
                    c.set(x, y, col)

        mid_x = (x0 + x1) // 2
        lock_y = y0 + 1
        # Decorative wrought-iron lockplate + brass keyhole dot
        c.set(mid_x, lock_y, kuro[1])
        c.set(mid_x + 1, lock_y, yel[4])
        if y1 - y0 >= 4:
            c.set(mid_x, lock_y + 1, kuro[2])
            c.set(mid_x + 1, lock_y + 1, kuro[0])

        pull_y = y1 - 1 if (y1 - y0) >= 4 else y0 + 2
        if twin_pulls:
            for px in (x0 + 2, x1 - 3):
                c.set(px, pull_y - 1, steel[4])      # iron mount glint
                c.set(px + 1, pull_y - 1, kuro[2])
                c.set(px, pull_y, kuro[0])           # U-shaped warabite bail handle
                c.set(px + 1, pull_y, kuro[1])
        else:
            # Single centered pull below keyhole
            c.set(mid_x - 1, pull_y, steel[4])
            c.set(mid_x, pull_y, kuro[0])
            c.set(mid_x + 1, pull_y, kuro[1])

    # 1) Upper-Left Wide Drawer (x=4..17, y=12..16)
    draw_drawer(4, 12, 17, 16, twin_pulls=True)
    # 2) Upper-Right Small Drawer (x=19..26, y=12..16)
    draw_drawer(19, 12, 26, 16, twin_pulls=False)
    # 3) Middle-Left Deep Drawer (x=4..17, y=18..22)
    draw_drawer(4, 18, 17, 22, twin_pulls=True)
    # 4) Lower-Left Deep Drawer (x=4..17, y=23..27)
    draw_drawer(4, 23, 17, 27, twin_pulls=True)

    # 5) Hinged Side Safe Cabinet Door (hiraki-do / katabiraki, x=19..26, y=18..27)
    c.rect(19, 18, 26, 27, dw[0])  # recessed door gap
    for y in range(18, 27):
        for x in range(19, 26):
            if y == 18:
                c.set(x, y, cha[5] if x < 23 else aka[4])
            elif x == 19:
                c.set(x, y, aka[4])
            else:
                # Rich zelkova burl grain inside hinged door panel
                burl = ((x - 22) * (x - 22) + (y - 22) * (y - 22)) % 4
                c.set(x, y, cha[5] if burl == 0 else (aka[4] if burl in (1, 2) else brk[4]))
    # Twin wrought-iron strap hinges (chotsugai) on right side of door (y=19..20 and y=25..26)
    for hy in (19, 25):
        c.set(24, hy, steel[4]); c.set(25, hy, kuro[2]); c.set(26, hy, kuro[1])
        c.set(25, hy + 1, kuro[1]); c.set(26, hy + 1, kuro[0])
    # Ornate lobed wrought-iron lock medallion + brass keyhole on left of door (x=20..22, y=21..24)
    c.rect(20, 21, 22, 24, kuro[1])
    c.set(20, 21, steel[5])
    c.set(21, 22, yel[5])   # gleaming brass keyhole boss
    c.set(21, 23, R["ink"][0])
    c.set(20, 23, steel[3]) # small iron pull ring

    # --- Heavy Base Plinth (daiwa) & Wrought-Iron Corner Shoes (y=28..29) ---
    c.hline(2, 28, 28, aka[3])
    c.hline(17, 28, 28, aka[2])
    # Left iron shoe (x=2..5, y=28..29), Mid foot (x=17..19), Right iron shoe (x=25..28)
    c.set(2, 28, kuro[3]); c.set(3, 28, steel[4]); c.set(4, 28, kuro[2])
    c.hline(2, 5, 29, kuro[1])
    c.hline(17, 19, 29, dw[0])
    c.set(26, 28, kuro[2]); c.set(27, 28, kuro[1]); c.set(28, 28, kuro[0])
    c.hline(25, 28, 29, kuro[0])
    # Recessed floor cutout under plinth bays (y=29)
    c.hline(6, 16, 29, R["ink"][0])
    c.hline(20, 24, 29, R["ink"][0])

    return c.save("se-ogv2-in-tansu.png")


# =============================================================================
# 5. se-ogv2-in-window-shoji.png (32x32, 2x2)
#    Traditional Edo Interior Wall Shoji Lattice Window (Shoji-Mado)
# =============================================================================
def gen_window_shoji() -> Path:
    c = Canvas(32, 32)
    dw, wood, cedar, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    white, cream, kinari, yel = R["white"], R["cream"], R["kinari"], R["yellow"]
    moss, midori = R["moss"], R["midori"]

    # --- Cast & Contact Shadow of Protruding Sill & Window Box (y=29..30, x=29..30) ---
    for y in range(29, 31):
        for x in range(2, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 29))
    for y in range(4, 30):
        c.shadow(29, y, inner=(y >= 23))
        if y >= 24:
            c.shadow(30, y, inner=False)

    # --- 1) 3/4 Top Plane of Deep Cypress Window Lintel / Canopy Box (y=2..9, x=2..28) ---
    c.hline(3, 27, 2, wood[2])  # rear wall seam
    for y in range(3, 8):
        for x in range(2, 29):
            if x == 2:
                c.set(x, y, wood[2] if y < 6 else wood[1])
                continue
            if x == 28:
                c.set(x, y, wood[0])
                continue
            # Mitered corner joint lines at left (x==y) and right (29-x==y)
            if x - 1 == y or (29 - x) == y:
                c.set(x, y, cedar[4] if x < 16 else cedar[3])
                continue
            # Warm Japanese hinoki/cypress horizontal grain (sunlit top-left)
            g = (x * 3 + y) % 6
            if x + y < 16:
                col = cream[5] if g == 1 else cedar[6]
            elif x + y > 28:
                col = cedar[4] if g != 0 else wood[4]
            else:
                col = cedar[5] if g != 2 else cedar[6]
            c.set(x, y, col)

    # Crisp sunlit front nose bevel of top cypress lintel (y=8) + front fascia (y=9)
    c.hline(2, 28, 8, cedar[6])
    c.hline(18, 28, 8, cedar[5])
    c.set(2, 8, wood[2]); c.set(28, 8, wood[0])
    c.hline(2, 28, 9, wood[3])
    c.hline(18, 28, 9, wood[2])
    c.set(2, 9, wood[1]); c.set(28, 9, wood[0])

    # --- 2) Vertical Cypress Jamb Posts & 3/4 Inner Jamb Reveal (y=10..22) ---
    for y in range(10, 23):
        # Left post: outline x=2, sunlit front stile x=3, 3/4 recessed inner jamb wall x=4
        c.set(2, y, wood[1])
        c.set(3, y, cedar[5] if y < 18 else cedar[4])
        c.set(4, y, cedar[3] if y < 16 else wood[3])  # inner jamb reveal warmed by shoji glow!
        # Right post: front stile x=26, shaded side x=27, outline x=28
        c.set(26, y, cedar[4] if y < 17 else cedar[3])
        c.set(27, y, wood[2])
        c.set(28, y, wood[0])

    # --- 3) Luminous Translucent Washi Panes + Exterior Bamboo/Pine Silhouette (x=5..25, y=10..22) ---
    # Base luminous warm-daylight gradient across translucent washi paper (y=11..21, x=5..25)
    for y in range(11, 22):
        for x in range(5, 26):
            dist = (x - 8) + (y - 11) * 1.4
            if dist < 7:
                col = white[6]
            elif dist < 12:
                # Subtle warm golden morning sunbeam tint
                col = yel[5] if ((x + y) % 5 == 0 and y <= 15) else cream[6]
            elif dist < 19:
                col = cream[5]
            else:
                col = kinari[5] if x < 20 else cream[4]
            c.set(x, y, col)

    # Soft Diffused Exterior Bamboo / Pine Silhouette behind the backlit washi paper!
    # Uses gentle paper-filtered sage & warm taupe tones (never harsh dark outlines)
    # Main diagonal bamboo culm rising across right sash + secondary stalk & leaf clusters
    bamboo_culm = [
        (24, 21, cream[3]), (23, 20, moss[5]), (23, 19, cream[3]),
        (22, 18, cream[3]), (22, 17, moss[5]), (21, 16, cream[3]),
        (21, 15, moss[5]),  (20, 14, cream[3]), (20, 13, moss[5]),
        (19, 12, cream[3]), (19, 11, midori[7]),
        # Secondary slender pine/bamboo branch in upper-right
        (25, 15, cream[3]), (24, 14, midori[7]), (23, 13, moss[5]),
    ]
    bamboo_leaves = [
        # Upper-left spray from culm (x=16..18, y=12..13)
        (18, 12, moss[5]), (17, 12, midori[7]), (16, 13, midori[7]), (17, 13, cream[4]),
        # Upper-right spray (x=21..24, y=11..12)
        (21, 12, midori[7]), (22, 11, moss[5]), (23, 11, midori[7]), (24, 12, cream[4]),
        # Mid-left leaf cluster (x=17..20, y=16..17)
        (20, 16, moss[5]), (18, 16, midori[7]), (17, 17, midori[7]), (18, 17, cream[4]),
        # Lower-left delicate pine/bamboo tips peeking into left sash (x=12..14, y=19..20)
        (13, 19, cream[4]), (12, 20, midori[7]), (13, 20, cream[4]),
    ]
    for bx, by, bcol in bamboo_culm + bamboo_leaves:
        c.set(bx, by, bcol)

    # Subtle vertical shadow at x=14 where front-sliding right sash (x=15..25) overlaps left sash
    for y in range(11, 22):
        c.set(14, y, cream[4] if y < 17 else cream[3])

    # Shoji Sash Perimeter Rails & Delicate Kumiko Wooden Lattice Grid (drawn cleanly in front!)
    c.hline(5, 25, 10, wood[2])     # recessed top sash rail under lintel shadow
    c.hline(5, 25, 22, cedar[3])    # bottom sash rail (shita-zan)
    c.hline(5, 14, 22, wood[3])     # left sash slightly deeper

    # Horizontal 1px kumiko lattice bars at y=14 and y=18 (creating 3 rows of panes)
    for ky in (14, 18):
        for x in range(5, 26):
            c.set(x, ky, cedar[4] if x >= 15 else cha[5])

    # Vertical 1px kumiko lattice bars:
    # Left sash: x=8, 11 | Center overlapping meeting stile: x=15 | Right sash: x=19, 22
    for y in range(11, 22):
        c.set(8, y, cha[5] if y < 18 else cedar[4])
        c.set(11, y, cha[5] if y < 18 else cedar[4])
        c.set(15, y, cedar[4] if y < 17 else cedar[3])  # central sash meeting stile
        c.set(19, y, cedar[4] if y < 18 else cha[4])
        c.set(22, y, cedar[4] if y < 18 else cha[4])

    # Small recessed wooden finger-pulls (hikite) on outer edges of sashes at y=16..17
    c.set(5, 16, wood[3]); c.set(5, 17, wood[2])
    c.set(25, 16, wood[3]); c.set(25, 17, wood[2])

    # --- 4) Deep Protruding 3/4 Cypress Sill Ledge (mado-dai, y=23..28, x=1..29) ---
    # Wooden sliding track groove (hikimizo) at y=23
    for x in range(2, 29):
        c.set(x, 23, wood[2] if (x % 2 == 0) else cedar[3])

    # Sunlit 3/4 horizontal top surface of protruding cypress sill (y=24..25, x=1..29)
    # Warm daylight from the shoji panes reflects softly across x=6..24!
    for y in (24, 25):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, wood[2])
            elif x == 29:
                c.set(x, y, wood[0])
            elif 6 <= x <= 24 and y == 24:
                c.set(x, y, cream[5] if (x % 4 != 0) else cedar[6])
            elif 7 <= x <= 22 and y == 25:
                c.set(x, y, cedar[6])
            else:
                c.set(x, y, cedar[5] if x < 18 else cedar[4])

    # Crisp front nose bevel of sill ledge (y=26) + shaded front edge (y=27)
    c.hline(1, 29, 26, cedar[6])
    c.hline(19, 28, 26, cedar[5])
    c.set(1, 26, wood[2]); c.set(29, 26, wood[0])

    c.hline(1, 29, 27, wood[3])
    c.hline(18, 28, 27, wood[2])
    c.set(1, 27, wood[1]); c.set(29, 27, dw[0])

    # Under-sill shadow apron & twin cypress corbel brackets (mado-uke) at y=28..29
    c.hline(2, 28, 28, dw[0])
    for bx in (5, 24):
        c.set(bx, 28, cedar[4]); c.set(bx + 1, 28, wood[2])
        c.set(bx, 29, wood[2]);  c.set(bx + 1, 29, dw[1])

    return c.save("se-ogv2-in-window-shoji.png")


def main() -> None:
    outputs = [
        gen_shop_counter(),
        gen_cash_box(),
        gen_writing_desk(),
        gen_tansu(),
        gen_window_shoji(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
