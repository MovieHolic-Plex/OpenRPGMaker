#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 26 (b26_ox).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-ox-whiteboard-wall.png (48x32, 3x2) - Wall-mounted office whiteboard
  2. jp-ogv2-in-pb-wash-stool.png      (16x16, 1x1) - Sento yellow wash stool & water basin
  3. jp-ogv2-in-pb-bandai.png          (16x32, 1x2) - Sento hinoki bandai attendant booth
  4. jp-ogv2-in-pb-basket-shelf.png    (32x16, 2x1) - 2-bay, 2-tier bamboo basket shelf
  5. jp-ogv2-in-pb-curtain.png         (16x32, 1x2) - Mobile clinic pleated green curtain
  6. jp-ogv2-in-pb-exam-bed.png        (16x32, 1x2) - High clinic exam bed with sky-blue blanket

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
# 1. jp-ogv2-in-ox-whiteboard-wall.png (48x32, 3x2) - Office Wall Whiteboard
# =============================================================================
def gen_whiteboard_wall() -> Path:
    c = Canvas(48, 32)
    steel, kuro = R["steel"], R["kuro"]
    white, cw = R["white"], R["coolwhite"]
    yel, pnk, grn, blue, navy, org, red, teal = (
        R["yellow"], R["pink"], R["green"], R["blue"], R["navy"], R["orange"], R["red"], R["teal"]
    )

    # --- Flush wall depth shadow (right edge & beneath protruding marker tray) ---
    for y in range(5, 25):
        c.shadow(46, y, inner=(y >= 14))
    for x in range(3, 47):
        c.shadow(x, 24, inner=(6 <= x <= 44))
    for x in range(6, 44):
        c.shadow(x, 27, inner=(7 <= x <= 42))
    for x in range(8, 43):
        c.shadow(x, 28, inner=False)
    c.shadow(43, 25, inner=True)
    c.shadow(43, 26, inner=True)
    c.shadow(44, 26, inner=False)

    # --- Brushed Silver Aluminum Frame (x=2..45, y=4..23) ---
    # Top outer dark steel rim & upper brushed aluminum bevel
    c.hline(3, 44, 4, steel[2])
    for x in range(4, 44):
        bevel_col = cw[5] if x < 18 else (steel[6] if x < 34 else steel[5])
        c.set(x, 5, bevel_col)

    # Left & right vertical aluminum frame stiles
    for y in range(6, 22):
        c.set(2, y, steel[2] if y < 16 else steel[1])
        c.set(3, y, cw[5] if y < 12 else steel[6])
        c.set(44, y, steel[5] if y < 12 else steel[4])
        c.set(45, y, steel[1] if y < 16 else steel[0])

    # Bottom frame bar (y=22..23)
    for x in range(4, 44):
        c.set(x, 22, steel[6] if x < 24 else steel[5])
        c.set(x, 23, steel[2] if x < 28 else steel[1])

    # Molded dark-grey corner mounting caps with metallic screw glints
    corners = [(2, 4), (44, 4), (2, 22), (44, 22)]
    for cx, cy in corners:
        c.rect(cx, cy, cx + 1, cy + 1, kuro[2])
        c.set(cx, cy, kuro[4] if cx == 2 else kuro[3])
        c.set(cx + 1, cy + 1, kuro[1])

    # --- Glossy Porcelain-Enamel Whiteboard Surface (x=4..43, y=6..21) ---
    for y in range(6, 22):
        for x in range(4, 44):
            if y == 6:
                # Recessed shadow under top aluminum bezel
                c.set(x, y, cw[2] if x > 28 else cw[3])
            elif x == 4:
                # Recessed shadow beside left aluminum bezel
                c.set(x, y, cw[3] if y < 15 else cw[2])
            elif y == 21:
                c.set(x, y, cw[4] if x > 26 else white[5])
            else:
                # Subtle top-left gloss sheen across porcelain enamel
                diag = x + y * 2
                if diag in (26, 27, 42, 43) and y < 18:
                    col = white[6]
                elif x + y < 34:
                    col = white[6]
                elif x + y < 50:
                    col = white[5]
                else:
                    col = cw[5]
                c.set(x, y, col)

    # Subtle faint dry-erase ghost smudge for realism
    c.set(30, 17, cw[4]); c.set(31, 17, cw[4]); c.set(29, 18, cw[4])

    # --- Cluster of Colorful Sticky Notes on Left (x=6..16, y=8..18) ---
    def sticky_note(sx: int, sy: int, top_c, mid_c, hi_c, curl_c) -> None:
        # 3x3 sticky note with darker adhesive top strip, curled bottom-right corner & 1px shadow
        c.hline(sx + 1, sx + 3, sy + 3, cw[2])
        c.vline(sx + 3, sy + 1, sy + 2, cw[3])
        c.hline(sx, sx + 2, sy, top_c)
        c.set(sx, sy + 1, hi_c)
        c.set(sx + 1, sy + 1, mid_c)
        c.set(sx + 2, sy + 1, mid_c)
        c.set(sx, sy + 2, mid_c)
        c.set(sx + 1, sy + 2, hi_c)
        c.set(sx + 2, sy + 2, curl_c)

    sticky_note(6, 8, yel[3], yel[4], yel[5], white[6])
    sticky_note(10, 8, pnk[3], pnk[4], pnk[5], white[6])
    sticky_note(14, 9, grn[3], grn[4], grn[5], cw[5])
    sticky_note(6, 12, blue[3], blue[4], blue[5], cw[5])
    sticky_note(10, 12, org[3], org[4], yel[5], white[6])
    sticky_note(14, 13, yel[3], yel[4], yel[5], white[6])
    sticky_note(8, 16, pnk[3], pnk[4], pnk[5], white[6])
    sticky_note(12, 17, teal[3], teal[4], teal[5], cw[5])

    # --- Dry-Erase Marker Lines, Flow Diagrams & Arrows (ZERO text/letters) ---
    # 1) Upper-middle schematic bars + red magnet (x=19..27, y=8..13)
    c.set(19, 8, red[4]); c.set(19, 9, red[2])  # glossy red round magnet
    c.hline(21, 27, 9, navy[3])
    c.hline(19, 25, 11, blue[3])
    c.hline(19, 23, 13, blue[4])

    # Blue bottom underline divider on left-center (matching legacy rhythm)
    c.hline(7, 17, 20, navy[3])

    # 2) Crisp diagonal Red Marker Arrow (x=19..28, y=15..19) pointing down-right
    red_arrow = [
        (19, 15, red[3]), (20, 15, red[4]),
        (21, 16, red[3]), (22, 16, red[3]),
        (23, 17, red[3]), (24, 17, red[2]),
        (25, 18, red[3]), (26, 18, red[2]),
        # Arrowhead at (26..28, 17..19)
        (27, 17, red[3]), (27, 18, red[2]), (28, 18, red[2]), (26, 19, red[3]), (27, 19, red[2]),
    ]
    for ax, ay, acol in red_arrow:
        c.set(ax, ay, acol)

    # 3) Right-side workflow header lines + magnets + green cycle loop (x=30..41, y=8..19)
    c.set(30, 8, blue[4]); c.set(30, 9, blue[2])  # blue round magnet
    c.set(40, 8, yel[4]);  c.set(40, 9, yel[2])   # yellow round magnet
    c.hline(32, 38, 9, teal[3])
    c.hline(31, 36, 11, teal[4])

    # Green 4-arrow cycle diagram (x=32..40, y=13..19)
    c.hline(34, 38, 13, grn[2])
    c.set(38, 14, grn[3])  # top-right arrow tick
    c.vline(40, 15, 17, grn[2])
    c.set(39, 17, grn[3])  # bottom-right arrow tick
    c.hline(34, 38, 19, grn[2])
    c.set(34, 18, grn[3])  # bottom-left arrow tick
    c.vline(32, 15, 17, grn[2])
    c.set(33, 15, grn[3])  # top-left arrow tick
    # Small orange target dot in center of cycle
    c.set(36, 16, org[3])

    # --- Thick Protruding Aluminum Pen Tray & 3 Markers (x=5..42, y=22..26) ---
    # Molded dark end brackets of tray (x=5..6 and x=41..42)
    c.rect(5, 23, 6, 26, kuro[2])
    c.set(5, 23, kuro[4]); c.set(5, 26, kuro[0]); c.set(6, 26, kuro[0])
    c.rect(41, 23, 42, 26, kuro[1])
    c.set(41, 23, kuro[3]); c.set(41, 26, kuro[0]); c.set(42, 26, kuro[0])

    # Recessed marker trough (x=7..40, y=22..23)
    c.hline(7, 40, 22, steel[2])
    c.hline(7, 40, 23, steel[3])

    # Three distinct dry-erase markers resting in tray (Red, Blue, Green) + Eraser
    # Marker 1 (Red): x=9..14, y=23
    c.set(9, 23, red[3]); c.set(10, 23, red[4])
    c.hline(11, 14, 23, white[6]); c.set(14, 23, cw[3])
    # Marker 2 (Blue): x=17..22, y=23
    c.set(17, 23, blue[3]); c.set(18, 23, blue[4])
    c.hline(19, 22, 23, white[6]); c.set(22, 23, cw[3])
    # Marker 3 (Green): x=25..30, y=23
    c.set(25, 23, grn[3]); c.set(26, 23, grn[4])
    c.hline(27, 30, 23, white[6]); c.set(30, 23, cw[3])

    # Felt-bottomed magnetic eraser resting on right side of tray (x=34..38, y=22..23)
    c.hline(34, 38, 22, navy[3])
    c.set(34, 22, navy[4]); c.set(38, 22, navy[2])
    c.hline(34, 38, 23, kuro[1])

    # Protruding front metallic lip & thick front face of pen tray (y=24..26)
    for x in range(7, 41):
        c.set(x, 24, cw[5] if x < 20 else (steel[6] if x < 33 else steel[5]))
        c.set(x, 25, steel[4] if x < 24 else steel[3])
        c.set(x, 26, steel[1] if x < 28 else kuro[0])

    return c.save("jp-ogv2-in-ox-whiteboard-wall.png")


# =============================================================================
# 2. jp-ogv2-in-pb-wash-stool.png (16x16, 1x1) - Sento Stool & Water Basin
# =============================================================================
def gen_wash_stool() -> Path:
    c = Canvas(16, 16)
    yel, org, wood = R["yellow"], R["orange"], R["wood"]
    blue, navy, glass, white, cw = R["blue"], R["navy"], R["glass"], R["white"], R["coolwhite"]

    # --- Ground Contact Shadow (under low stool legs & bottom-right of basin) ---
    for x in range(1, 8):
        c.shadow(x, 12, inner=(2 <= x <= 6))
    for x in range(2, 7):
        c.shadow(x, 13, inner=(3 <= x <= 5))
    for x in range(8, 15):
        c.shadow(x, 14, inner=(9 <= x <= 13))
    for x in range(9, 15):
        c.shadow(x, 15, inner=False)
    c.shadow(15, 11, inner=False)
    c.shadow(15, 12, inner=False)
    c.shadow(15, 13, inner=False)

    # --- Low Wide Yellow Sento Wash Stool (x=0..8, y=4..13) ---
    # 3/4 Elliptical Top Seat (x=0..8, y=4..8, 9x5 wide low oval!) with central drain hole
    c.set(2, 4, org[1]); c.set(3, 4, org[2]); c.set(4, 4, yel[3]); c.set(5, 4, org[2]); c.set(6, 4, org[1])

    c.set(1, 5, org[1])
    c.set(2, 5, yel[5]); c.set(3, 5, yel[5]); c.set(4, 5, yel[5]); c.set(5, 5, yel[4]); c.set(6, 5, yel[4])
    c.set(7, 5, org[1])

    c.set(0, 6, org[1])
    c.set(1, 6, yel[5]); c.set(2, 6, yel[5])
    c.set(3, 6, org[2]); c.set(4, 6, wood[0]); c.set(5, 6, org[1])  # central oval finger/drain slot!
    c.set(6, 6, yel[4]); c.set(7, 6, yel[3])
    c.set(8, 6, org[0])

    c.set(0, 7, org[2])
    c.set(1, 7, yel[5]); c.set(2, 7, yel[5]); c.set(3, 7, yel[4]); c.set(4, 7, yel[4]); c.set(5, 7, yel[4])
    c.set(6, 7, yel[3]); c.set(7, 7, org[3])
    c.set(8, 7, org[0])

    # Curved front moulded skirt bevel (y=8)
    c.set(0, 8, org[1]); c.set(1, 8, yel[3]); c.set(2, 8, org[2])
    c.set(3, 8, yel[3]); c.set(4, 8, org[3]); c.set(5, 8, org[2])
    c.set(6, 8, yel[3]); c.set(7, 8, org[2])

    # Dark ground shadow in arched gaps between the 3 legs so all 3 legs read unmistakably!
    c.vline(2, 9, 12, R["ink"][0])
    c.vline(5, 9, 12, R["ink"][0])

    # Leg 1: Left Leg (x=0..1, y=9..12)
    for y in range(9, 12):
        c.set(0, y, org[1])
        c.set(1, y, yel[4] if y < 11 else yel[3])
    c.set(0, 12, wood[0]); c.set(1, 12, org[0])

    # Leg 2: Front-Center Leg (x=3..4, y=9..13, closest to viewer in 3/4)
    for y in range(9, 13):
        c.set(3, y, yel[4] if y < 11 else yel[3])
        c.set(4, y, org[3] if y < 11 else org[2])
    c.set(3, 13, org[0]); c.set(4, 13, wood[0])

    # Leg 3: Right Leg (x=6..7, y=9..11, clearly visible right beside basin!)
    for y in range(9, 11):
        c.set(6, y, yel[3] if y == 9 else org[3])
        c.set(7, y, org[1])
    c.set(6, 11, org[0]); c.set(7, 11, wood[0])

    # --- Plump Sky-Blue Water-Filled Sento Wash Basin (x=7..14, y=7..14) ---
    # Back elliptical rim (y=7..8)
    c.set(9, 7, blue[1]); c.set(10, 7, blue[3]); c.set(11, 7, blue[3]); c.set(12, 7, blue[2]); c.set(13, 7, blue[1])

    c.set(8, 8, blue[2])
    c.set(9, 8, glass[5]); c.set(10, 8, white[6]); c.set(11, 8, glass[6]); c.set(12, 8, glass[5]); c.set(13, 8, glass[4])
    c.set(14, 8, blue[1])

    # Wide shimmering clear bathwater surface (y=9..10)
    c.set(7, 9, blue[2])
    c.set(8, 9, glass[5]); c.set(9, 9, glass[6]); c.set(10, 9, white[6]); c.set(11, 9, glass[5]); c.set(12, 9, glass[5]); c.set(13, 9, glass[4])
    c.set(14, 9, blue[1])

    c.set(7, 10, blue[2])
    c.set(8, 10, glass[6]); c.set(9, 10, glass[5]); c.set(10, 10, glass[5]); c.set(11, 10, cw[5]); c.set(12, 10, glass[4]); c.set(13, 10, blue[3])
    c.set(14, 10, blue[0])

    # Bright 3/4 front elliptical sky-blue plastic rim (y=11)
    c.set(7, 11, blue[1])
    c.set(8, 11, blue[5]); c.set(9, 11, cw[5]); c.set(10, 11, blue[5]); c.set(11, 11, blue[5]); c.set(12, 11, blue[4]); c.set(13, 11, blue[3])
    c.set(14, 11, navy[0])

    # Curved sky-blue moulded exterior bowl wall (y=12..13)
    c.set(7, 12, R["ink"][0])
    c.set(8, 12, blue[2]); c.set(9, 12, blue[4]); c.set(10, 12, blue[4]); c.set(11, 12, blue[3]); c.set(12, 12, blue[3]); c.set(13, 12, blue[2])
    c.set(14, 12, navy[0])

    c.set(8, 13, blue[1]); c.set(9, 13, blue[3]); c.set(10, 13, blue[2]); c.set(11, 13, blue[2]); c.set(12, 13, blue[1]); c.set(13, 13, navy[0])
    c.set(14, 13, R["ink"][0])

    # Rounded dark-blue bottom outline (y=14)
    c.hline(9, 12, 14, navy[0])

    return c.save("jp-ogv2-in-pb-wash-stool.png")


# =============================================================================
# 3. jp-ogv2-in-pb-bandai.png (16x32, 1x2) - Sento Hinoki Bandai Booth
# =============================================================================
def gen_bandai() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari, white, cw = R["cream"], R["kinari"], R["white"], R["coolwhite"]
    blue, red, yel, org, steel, kuro = R["blue"], R["red"], R["yellow"], R["orange"], R["steel"], R["kuro"]

    # --- Ground Contact Shadow (y=29..31, x=2..15 + right edge) ---
    for x in range(2, 15):
        c.shadow(x, 30, inner=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, inner=False)
    for y in range(17, 30):
        c.shadow(15, y, inner=(y >= 24))

    # --- Tall Rear Shoji / Kumiko Partition Screen (x=2..13, y=2..14) ---
    # Projecting hinoki top cap beam (kasagi, y=2..3, x=1..14)
    c.hline(1, 14, 2, dw[1])
    c.hline(2, 13, 3, cedar[5])
    c.set(1, 3, wood[2]); c.set(13, 3, cedar[4]); c.set(14, 3, dw[0])

    # Outer screen frame posts (x=2 and x=13, y=4..14) & center mullion (x=7..8)
    for y in range(4, 15):
        c.set(2, y, wood[1] if y % 4 == 0 else wood[2])
        c.set(13, y, dw[0] if y > 9 else dw[1])
        c.set(7, y, cedar[3] if y < 10 else wood[3])
        c.set(8, y, wood[1])

    # Horizontal lattice rail at y=8 & base frame rail at y=14
    c.hline(3, 12, 8, wood[3])
    c.set(7, 8, cedar[4]); c.set(8, 8, wood[2])
    c.hline(2, 13, 14, dw[1])

    # 4 Translucent Shoji / Frosted Panes: (3..6, 4..7), (9..12, 4..7), (3..6, 9..13), (9..12, 9..13)
    panes = [(3, 6, 4, 7), (9, 12, 4, 7), (3, 6, 9, 13), (9, 12, 9, 13)]
    for x0, x1, y0, y1 in panes:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0:
                    c.set(x, y, cream[4] if x < 8 else cream[3])
                elif x + y < 13:
                    c.set(x, y, cream[6])
                elif x > 10 and y > 10:
                    c.set(x, y, kinari[3])
                else:
                    c.set(x, y, cream[5])

    # Sento bathhouse notices posted on the partition panes (preserving legacy blue & red cue!)
    # Left upper pane: Blue Men's bath rate card (x=4..5, y=5..6)
    c.set(4, 5, blue[4]); c.set(5, 5, blue[3])
    c.set(4, 6, blue[3]); c.set(5, 6, blue[2])
    # Right lower pane: Vermilion Women's bath notice (x=10..11, y=10..11)
    c.set(10, 10, red[4]); c.set(11, 10, red[3])
    c.set(10, 11, red[3]); c.set(11, 11, red[2])

    # --- Elevated 3/4 Hinoki Bandai Counter Top (x=1..14, y=15..20) ---
    for y in range(15, 21):
        for x in range(1, 15):
            if x == 1:
                c.set(x, y, wood[1] if y < 20 else wood[2])
            elif x == 14:
                c.set(x, y, dw[0])
            elif y == 15:
                c.set(x, y, wood[2] if x in (2, 13) else cedar[4])
            elif y == 20:
                # Bright sunlit overhanging front hinoki bullnose lip!
                c.set(x, y, cedar[6] if x < 9 else cedar[5])
            else:
                # Warm hinoki wood planks with subtle top-left sheen
                if y == 17 and x % 4 == 0:
                    c.set(x, y, cedar[4])
                elif x < 8:
                    c.set(x, y, cedar[6] if y in (16, 19) else cedar[5])
                else:
                    c.set(x, y, cedar[5] if y == 16 else cedar[4])

    # Recessed attendant booth seat pocket at back-center (x=6..9, y=15..16) with crimson cushion peek
    c.rect(6, 15, 9, 16, dw[1])
    c.set(7, 15, red[3]); c.set(8, 15, red[2])
    c.set(7, 16, red[4]); c.set(8, 16, red[3])

    # Items placed on top of the Bandai counter:
    # 1) Left: Sento wooden/steel coin tray with brass coins (x=2..5, y=16..18)
    c.rect(2, 16, 5, 18, kuro[2])
    c.hline(2, 5, 16, steel[5])
    c.set(3, 17, yel[5]); c.set(4, 17, yel[3])  # glinting 100-yen coins!
    c.hline(3, 6, 19, cedar[3])                 # subtle shadow on counter

    # 2) Right: Folded crisp white bath towel & orange wooden locker tag (x=9..12, y=16..19)
    c.rect(9, 16, 12, 17, white[6])
    c.set(12, 16, cw[4]); c.hline(9, 12, 18, cw[3])  # towel thickness
    c.set(10, 19, org[4]); c.set(11, 19, yel[5])     # wooden bath token

    # --- Tall Front Hinoki Wood Counter Body (x=1..14, y=21..29) ---
    # Overhang shadow beneath counter bullnose lip (y=21)
    c.hline(1, 14, 21, dw[0])
    c.set(2, 21, wood[1]); c.set(13, 21, dw[0])

    # Framed hinoki woodwork front (y=22..28) with center stile & horizontal mid-rail
    for y in range(22, 29):
        c.set(1, y, wood[1] if y < 26 else dw[1])
        c.set(2, y, cedar[4] if y < 26 else cedar[3])   # sunlit left frame stile
        c.set(7, y, cedar[3] if y < 26 else wood[3])    # center divider stile
        c.set(8, y, wood[2])
        c.set(13, y, wood[2] if y < 26 else wood[1])    # right frame stile
        c.set(14, y, dw[0])

    # Upper frieze drawer bays (y=22..23): left x=3..6, right x=9..12
    for bx0, bx1, lit in [(3, 6, True), (9, 12, False)]:
        c.hline(bx0, bx1, 22, cedar[4] if lit else cedar[3])
        c.hline(bx0, bx1, 23, wood[4] if lit else wood[3])
        # Traditional dark iron cup pull
        c.set(bx0 + 1, 23, kuro[2]); c.set(bx0 + 2, 23, kuro[1])

    # Horizontal mid molding rail (y=24)
    c.hline(2, 13, 24, cedar[5])
    c.set(12, 24, cedar[4]); c.set(13, 24, wood[3])
    c.hline(3, 6, 25, wood[1])
    c.hline(9, 12, 25, wood[1])

    # Lower vertical hinoki wainscot panels (y=26..28)
    for y in range(26, 29):
        for x in (3, 4, 5, 6):
            c.set(x, y, cedar[4] if x % 2 == 1 else wood[4])
        for x in (9, 10, 11, 12):
            c.set(x, y, cedar[3] if x % 2 == 1 else wood[3])

    # Sturdy dark hinoki/zelkova kickplate plinth (y=29)
    c.hline(1, 14, 29, dw[0])
    c.hline(2, 12, 29, dw[1])
    c.set(2, 29, cha[2]); c.set(7, 29, cha[2])

    return c.save("jp-ogv2-in-pb-bandai.png")


# =============================================================================
# 4. jp-ogv2-in-pb-basket-shelf.png (32x16, 2x1) - Sento Bamboo Basket Shelf
# =============================================================================
def gen_basket_shelf() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    straw, cream = R["straw"], R["cream"]
    white, cw, blue, pnk = R["white"], R["coolwhite"], R["blue"], R["pink"]

    # --- Ground Contact Shadow (y=14..15, x=2..31 + right edge) ---
    for x in range(2, 31):
        c.shadow(x, 15, inner=(3 <= x <= 29))
    for y in range(6, 15):
        c.shadow(31, y, inner=(y >= 11))

    # --- 3/4 Top Wooden Shelf Board (x=1..30, y=1..4) ---
    c.hline(2, 29, 1, wood[1])
    c.set(1, 1, wood[2]); c.set(30, 1, dw[0])
    for x in range(1, 31):
        if x == 1:
            c.set(x, 2, wood[1]); c.set(x, 3, wood[2]); c.set(x, 4, wood[2])
        elif x == 30:
            c.set(x, 2, dw[0]); c.set(x, 3, dw[0]); c.set(x, 4, dw[0])
        else:
            # Sunlit hinoki top surface with subtle plank seam & center joint at x=15..16
            grain = (x * 3) % 7
            c.set(x, 2, cedar[5] if (x < 18 and grain != 0) else cedar[4])
            c.set(x, 3, wood[4] if grain == 2 else (cedar[6] if x < 14 else cedar[5]))
            # Bright front-top shelf lip (y=4)
            c.set(x, 4, cedar[6] if x < 17 else cedar[5])

    # Subtle mortise-tenon joinery accents above the 3 vertical posts on top board
    for tx in (2, 15, 29):
        c.set(tx, 2, wood[3])

    # --- Dark Recessed Shelf Cavities (y=5..13, x=3..28) ---
    c.rect(3, 5, 28, 13, dw[0])

    # --- Vertical Hinoki Timber Posts: Left (x=1..2), Center Divider (x=15..16), Right (x=29..30) ---
    # Splits shelf cleanly into 2 bays (Left bay x=3..14, Right bay x=17..28)!
    for y in range(5, 15):
        # Left post
        c.set(1, y, wood[1] if y < 12 else dw[1])
        c.set(2, y, cedar[4] if y < 11 else cedar[3])
        # Center post dividing the 2 bays
        c.set(15, y, cedar[4] if y < 11 else cedar[3])
        c.set(16, y, wood[2] if y < 11 else wood[1])
        # Right post
        c.set(29, y, wood[3] if y < 11 else wood[2])
        c.set(30, y, dw[0])

    # --- Middle Shelf Plank (y=9) & Bottom Base Plank (y=14) ---
    for x in range(2, 30):
        if x in (15, 16):
            continue
        c.set(x, 9, cedar[5] if x < 16 else cedar[4])
    c.set(15, 9, cedar[5]); c.set(16, 9, cedar[3])

    for x in range(2, 30):
        c.set(x, 14, cedar[4] if x < 16 else wood[4])
    c.set(1, 14, dw[1]); c.set(15, 14, cedar[4]); c.set(16, 14, wood[2]); c.set(30, 14, dw[0])

    # --- Helper: Woven Open-Top Bamboo Changing Basket (4x4 px) ---
    def bamboo_basket(bx: int, by: int, peek: tuple[tuple[int, int, int, int], tuple[int, int, int, int]] | None = None) -> None:
        # Row 0 (by): Angled back rim + open hollow interior peek!
        c.set(bx, by, straw[3])
        if peek is not None:
            # Folded towel/cloth peeking inside the hollow basket
            c.set(bx + 1, by, peek[0])
            c.set(bx + 2, by, peek[1])
        else:
            # Deep hollow woven interior visible over front rim
            c.set(bx + 1, by, wood[1])
            c.set(bx + 2, by, dw[1])
        c.set(bx + 3, by, straw[1])

        # Row 1 (by + 1): Bright curved front bamboo rim
        c.set(bx, by + 1, straw[4])
        c.set(bx + 1, by + 1, straw[5])
        c.set(bx + 2, by + 1, straw[4])
        c.set(bx + 3, by + 1, straw[1])

        # Row 2 (by + 2): Woven checkerboard bamboo belly (upper)
        c.set(bx, by + 2, straw[3])
        c.set(bx + 1, by + 2, cedar[5])
        c.set(bx + 2, by + 2, straw[3])
        c.set(bx + 3, by + 2, wood[1])

        # Row 3 (by + 3): Woven checkerboard bamboo belly (lower)
        c.set(bx, by + 3, straw[2])
        c.set(bx + 1, by + 3, straw[3])
        c.set(bx + 2, by + 3, cedar[4])
        c.set(bx + 3, by + 3, dw[1])

    # Tier 1 (y=5..8): 3 baskets in Bay 1 (x=3, 7, 11) + 3 baskets in Bay 2 (x=17, 21, 25)
    bamboo_basket(3, 5, None)
    bamboo_basket(7, 5, (white[6], cw[4]))   # crisp white towel peeking inside
    bamboo_basket(11, 5, None)
    bamboo_basket(17, 5, None)
    bamboo_basket(21, 5, (blue[5], blue[3]))  # folded sky-blue yukata peeking inside
    bamboo_basket(25, 5, None)

    # Tier 2 (y=10..13): 3 baskets in Bay 1 (x=3, 7, 11) + 3 baskets in Bay 2 (x=17, 21, 25)
    bamboo_basket(3, 10, (pnk[4], pnk[3]))   # soft pink towel peeking inside
    bamboo_basket(7, 10, None)
    bamboo_basket(11, 10, None)
    bamboo_basket(17, 10, (cream[6], cream[4]))
    bamboo_basket(21, 10, None)
    bamboo_basket(25, 10, None)

    return c.save("jp-ogv2-in-pb-basket-shelf.png")


# =============================================================================
# 5. jp-ogv2-in-pb-curtain.png (16x32, 1x2) - Clinic Mobile Privacy Curtain
# =============================================================================
def gen_curtain() -> Path:
    c = Canvas(16, 32)
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]
    grn, teal, mid = R["green"], R["teal"], R["midori"]

    # --- Ground Contact Shadow & Deep Under-Curtain Floor Shadow (zero holes!) ---
    for y in range(24, 30):
        for x in range(3, 14):
            c.shadow(x, y, inner=(y <= 28))
    for x in range(1, 16):
        c.shadow(x, 30, inner=(2 <= x <= 14))
    c.shadow(15, 28, inner=False)
    c.shadow(15, 29, inner=False)

    # --- Mobile Chrome Frame: Top Rail, Side Uprights, Lower Stretcher & Casters ---
    # Top chrome rod (x=1..14, y=2..3)
    c.hline(2, 13, 2, steel[1])
    c.set(1, 2, steel[2]); c.set(14, 2, steel[0])
    for x in range(2, 14):
        c.set(x, 3, cw[5] if x < 8 else (steel[6] if x < 11 else steel[5]))
    c.set(1, 3, steel[2]); c.set(14, 3, steel[1])

    # Side tubular steel uprights (left x=1..2, right x=13..14, y=4..28)
    for y in range(4, 29):
        c.set(1, y, steel[1] if y < 22 else kuro[1])
        c.set(2, y, cw[5] if y < 10 else (steel[5] if y < 20 else steel[4]))
        c.set(13, y, steel[4] if y < 14 else steel[3])
        c.set(14, y, steel[0] if y < 22 else kuro[0])

    # Lower stabilizing steel stretcher bar at y=28 (glinting softly below wavy curtain hem)
    c.hline(3, 12, 28, steel[2])
    c.hline(5, 9, 28, steel[3])

    # Curtain rings sliding on top rail (y=4, x=3..12) against recessed dark rod shadow
    for x in range(3, 13):
        if x in (3, 6, 9, 12):
            c.set(x, 4, white[6] if x < 10 else steel[6])
        else:
            c.set(x, 4, kuro[1])

    # --- Pleated Soft Mint-Green Clinic Curtain Panel (x=3..12, y=5..27) ---
    # Smooth sinusoidal bottom wave across x=3..12:
    #   Crests dip forward to y=27 (x=3..4, x=6..7, x=9..10)
    #   Valleys curve back/up to y=25 (x=5, x=8, x=11..12)
    bottom_wave = {
        3: 26, 4: 27,
        5: 25,
        6: 26, 7: 27,
        8: 25,
        9: 26, 10: 27,
        11: 25, 12: 26,
    }

    for x in range(3, 13):
        y_end = bottom_wave[x]
        is_crest_hi = x in (3, 6, 9)
        is_crest_mid = x in (4, 7, 10)
        is_deep_valley = x in (5, 8, 11)

        for y in range(5, y_end + 1):
            if y == 5:
                # Top stitched header tape with metal eyelet grommets
                col = mid[6] if is_crest_hi else (grn[5] if is_crest_mid else mid[4])
            elif y in (6, 7, 8):
                # Upper clinic ventilation mesh weave band
                mesh = (x + y) % 2 == 0
                if is_crest_hi:
                    col = grn[5] if mesh else mid[6]
                elif is_crest_mid:
                    col = grn[4] if mesh else teal[4]
                elif is_deep_valley:
                    col = grn[2] if mesh else teal[2]
                else:
                    col = grn[3]
            elif y == 9:
                # Horizontal stitched seam below mesh header
                col = grn[4] if is_crest_hi else (grn[3] if is_crest_mid else grn[1])
            elif y == y_end:
                # Crisp dark-green material-tinted bottom hem outline following the wave!
                col = grn[1] if (is_crest_hi and x < 8) else grn[0]
            elif y == y_end - 1:
                # Sunlit scalloped hem fold edge highlighting the wave contour!
                col = grn[5] if (is_crest_hi or is_crest_mid) else grn[2]
            else:
                # Main vertical drape with top-left illumination & soft fabric falloff
                lit_zone = (x + y // 3) < 11
                low_zone = y > 21
                if is_crest_hi:
                    col = grn[5] if (not low_zone or x == 3) else grn[4]
                elif is_crest_mid:
                    col = grn[5] if (lit_zone and y < 14) else (grn[4] if not low_zone else teal[3])
                elif is_deep_valley:
                    col = grn[2] if y < 18 else grn[1]
                else:
                    # x=12 right tucked edge
                    col = grn[3] if y < 16 else grn[2]
            c.set(x, y, col)

    # --- Mobile T-Feet & Twin Caster Wheels (y=28..29) ---
    c.hline(1, 4, 28, steel[5])
    c.set(1, 28, steel[2]); c.set(4, 28, steel[3])
    c.set(1, 29, kuro[1]); c.set(2, 29, kuro[3])  # left outer wheel
    c.set(4, 29, kuro[1])                         # left inner wheel

    c.hline(11, 14, 28, steel[4])
    c.set(11, 28, steel[3]); c.set(14, 28, steel[1])
    c.set(11, 29, kuro[1])                        # right inner wheel
    c.set(13, 29, kuro[2]); c.set(14, 29, kuro[0])  # right outer wheel

    return c.save("jp-ogv2-in-pb-curtain.png")


# =============================================================================
# 6. jp-ogv2-in-pb-exam-bed.png (16x32, 1x2) - Clinic High Exam Bed
# =============================================================================
def gen_exam_bed() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    blue, glass, navy = R["blue"], R["glass"], R["navy"]
    steel, kuro = R["steel"], R["kuro"]

    # --- Ground Contact Shadow (deep shadow under high frame + right edge) ---
    for y in range(26, 30):
        for x in range(3, 14):
            c.shadow(x, y, inner=(4 <= x <= 12 and y <= 28))
    for x in range(2, 15):
        c.shadow(x, 30, inner=(3 <= x <= 13))
    for y in range(5, 30):
        c.shadow(14, y, inner=(y >= 18))

    # --- Tubular Chrome Headboard Rail Peek (x=2..13, y=1..2) ---
    c.hline(3, 12, 1, steel[1])
    c.set(2, 2, steel[1])
    for x in range(3, 13):
        c.set(x, 2, cw[5] if x < 8 else steel[5])
    c.set(13, 2, steel[0])

    # --- Crisp White Sheet Mattress Top (x=2..13, y=3..13) ---
    for y in range(3, 14):
        c.set(2, y, cw[2] if y < 10 else cw[1])
        c.set(13, y, cw[0])
        for x in range(3, 13):
            if y == 3:
                c.set(x, y, white[6] if x < 9 else white[5])
            elif (x + y == 19 or x + y == 20) and y >= 10:
                # Subtle taut diagonal hospital-linen crease
                c.set(x, y, cw[4] if x + y == 19 else white[6])
            elif x < 8 and y < 11:
                c.set(x, y, white[6])
            elif x >= 11:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, white[5])

    # --- Plump White Clinic Pillow at Head (x=4..11, y=3..8) ---
    c.hline(5, 10, 3, cw[2])
    # y=4: puffy sunlit upper pillow roll
    c.set(4, 4, cw[2]); c.hline(5, 8, 4, white[6]); c.hline(9, 10, 4, white[5]); c.set(11, 4, cw[1])
    # y=5: soft central head cradle dimple
    c.set(4, 5, cw[2]); c.set(5, 5, white[6]); c.hline(6, 8, 5, cw[5]); c.set(9, 5, white[5]); c.set(10, 5, cw[4]); c.set(11, 5, cw[1])
    # y=6: plump lower pillow ridge
    c.set(4, 6, cw[2]); c.hline(5, 7, 6, white[6]); c.hline(8, 9, 6, white[5]); c.set(10, 6, cw[3]); c.set(11, 6, cw[1])
    # y=7: shaded pillow front underside
    c.set(4, 7, cw[1]); c.hline(5, 9, 7, cw[3]); c.set(10, 7, cw[2]); c.set(11, 7, cw[0])
    # y=8: 1px soft cast shadow of pillow onto white sheet
    c.hline(5, 11, 8, cw[3])
    c.set(10, 8, cw[2]); c.set(11, 8, cw[2])

    # --- Neatly Folded Sky-Blue Blanket Across Lower Half (x=2..13, y=14..21) ---
    # y=14..15: Turned-back top folded collar cuff of the sky-blue blanket
    c.set(2, 14, blue[2]); c.hline(3, 9, 14, glass[6]); c.hline(10, 12, 14, blue[5]); c.set(13, 14, blue[1])
    c.set(2, 15, blue[3]); c.hline(3, 8, 15, blue[5]);  c.hline(9, 12, 15, glass[5]); c.set(13, 15, blue[1])
    # y=16: Crisp shadow crease beneath the folded cuff (proving layered fold!)
    c.set(2, 16, blue[1]); c.hline(3, 12, 16, blue[3]); c.set(3, 16, blue[4]); c.set(13, 16, navy[0])

    # y=17..20: Main folded sky-blue blanket body with gentle fabric folds
    for y in range(17, 21):
        c.set(2, y, blue[2] if y < 19 else blue[1])
        c.set(13, y, navy[0])
        for x in range(3, 13):
            crease = (x + y * 2) % 7
            if x < 6 and y < 19:
                col = glass[6] if crease == 1 else blue[5]
            elif crease == 0:
                col = blue[3]
            elif x >= 11:
                col = blue[3] if y >= 19 else blue[4]
            else:
                col = blue[5] if y == 17 else blue[4]
            c.set(x, y, col)

    # y=21: Lower hem of folded sky-blue blanket
    c.set(2, 21, blue[1]); c.hline(3, 11, 21, blue[2]); c.set(12, 21, blue[1]); c.set(13, 21, navy[0])

    # --- Exposed White Sheet Foot & 3/4 Padded Mattress Front (x=2..13, y=22..24) ---
    # y=22: Crisp white sheet foot peeking below folded blanket (matching legacy!)
    c.set(2, 22, cw[1]); c.hline(3, 8, 22, white[6]); c.hline(9, 12, 22, white[5]); c.set(13, 22, cw[0])
    # y=23: 3/4 vertical front edge of padded white mattress
    c.set(2, 23, cw[1]); c.hline(3, 7, 23, white[5]); c.hline(8, 11, 23, cw[4]); c.set(12, 23, cw[3]); c.set(13, 23, cw[0])
    # y=24: Shaded bottom mattress piping
    c.set(2, 24, steel[1]); c.hline(3, 9, 24, cw[2]); c.hline(10, 12, 24, cw[1]); c.set(13, 24, steel[0])

    # --- High Front Steel Bed Frame & Tubular Legs (x=2..13, y=25..29) ---
    # Horizontal enameled/brushed steel frame rail (y=25..26)
    c.set(2, 25, steel[2])
    for x in range(3, 13):
        c.set(x, 25, cw[5] if x < 7 else (steel[6] if x < 10 else steel[4]))
    c.set(13, 25, steel[0])

    c.hline(2, 13, 26, steel[2])
    c.set(2, 26, steel[1]); c.set(3, 26, steel[5]); c.set(12, 26, steel[4]); c.set(13, 26, steel[0])

    # Recessed lower steel H-stretcher crossbar under the high bed (y=27, x=4..11)
    c.hline(4, 11, 27, steel[2])
    c.hline(5, 8, 27, steel[3])

    # Two sturdy front tubular steel legs (Left x=2..3, Right x=12..13, y=27..29)
    for y in (27, 28):
        c.set(2, y, steel[1])
        c.set(3, y, steel[6] if y == 27 else steel[5])
        c.set(12, y, steel[4] if y == 27 else steel[3])
        c.set(13, y, steel[0])

    # White/dark-rubber non-slip clinic floor glides at y=29
    c.set(2, 29, kuro[1]); c.set(3, 29, cw[4])
    c.set(12, 29, steel[4]); c.set(13, 29, kuro[0])

    return c.save("jp-ogv2-in-pb-exam-bed.png")


def main() -> None:
    outputs = [
        gen_whiteboard_wall(),
        gen_wash_stool(),
        gen_bandai(),
        gen_basket_shelf(),
        gen_curtain(),
        gen_exam_bed(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
