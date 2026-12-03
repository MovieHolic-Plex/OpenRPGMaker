#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 14 (`b14_hp`).

Generates 6 Gold-standard 3/4 top-down RPG abandoned hospital interior props for `jp-city`:
  1. jp-ogv2-in-hp-nurse-station.png   (16x16, 1x1) - Scratched nurse station counter segment
  2. jp-ogv2-in-hp-papers.png          (16x16, 1x1) - Scattered yellowed medical chart papers
  3. jp-ogv2-in-hp-puddle.png          (16x16, 1x1) - Dark ceiling-leak water puddle
  4. jp-ogv2-in-hp-emergency-light.png (16x32, 1x2) - Upper wall emergency luminaire (green panel + red LED)
  5. jp-ogv2-in-hp-op-table.png        (16x48, 1x3) - Surgical operating table (cracked teal vinyl + silver rails)
  6. jp-ogv2-in-hp-bed-overturned.png  (32x32, 2x2) - Overturned hospital bed blocking corridor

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
# 1. jp-ogv2-in-hp-nurse-station.png (16x16, 1x1) - Nurse Station Counter
# =============================================================================
def gen_nurse_station() -> Path:
    c = Canvas(16, 16)
    white, cw = R["white"], R["coolwhite"]
    conc, stone, pav, asp, flag = R["concrete"], R["stone"], R["pavement"], R["asphalt"], R["flagstone"]
    steel, kuro, ink = R["steel"], R["kuro"], R["ink"]
    teal, midori = R["teal"], R["midori"]
    cream, cha = R["cream"], R["cha"]

    # Horizontally tileable 16x16 counter segment (top plane y=0..6, front y=7..14, ground shadow y=15)
    # y=0: Rear counter curb / dark hospital backsplash top edge
    for x in range(16):
        c.set(x, 0, steel[1] if x not in (0, 15) else kuro[2])
    c.set(5, 0, stone[2])
    c.set(6, 0, stone[1])

    # y=1: Low rear backsplash bevel & subtle grime
    for x in range(16):
        c.set(x, 1, cw[3] if x < 8 else cw[2])
    c.set(0, 1, cw[2])
    c.set(15, 1, cw[1])
    c.set(4, 1, cream[3])
    c.set(5, 1, cream[2])

    # y=2..5: 3/4 Scratched & Stained White Hospital Laminate Top Surface
    for y in range(2, 6):
        for x in range(16):
            if x == 15:
                # Subtle modular laminate butt-joint seam for clean horizontal tiling
                c.set(x, y, cw[3] if y < 5 else cw[4])
            elif x + y < 9:
                c.set(x, y, white[5] if ((x + y) % 3 != 0) else cw[5])
            elif y == 5 and x < 10:
                c.set(x, y, white[6])
            elif x > 11 and y < 4:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, white[4] if ((x * 2 + y) % 4 != 0) else cw[4])

    # Old yellowish-brown iodine/coffee ring stain on top left-center (x=3..6, y=3..4)
    c.set(4, 3, cream[3])
    c.set(5, 3, cream[2])
    c.set(3, 4, cream[4])
    c.set(4, 4, cha[6])
    c.set(5, 4, cream[3])
    c.set(6, 4, cream[4])

    # Fine diagonal scratches & catch-light on top right-center (x=10..13, y=2..4)
    c.set(10, 2, cw[2])
    c.set(11, 3, cw[1])
    c.set(12, 3, white[6])
    c.set(12, 4, cw[2])
    c.set(13, 2, stone[4])

    # y=6: Protruding front bullnose laminate edge (bright top-left highlight + chipped nick)
    for x in range(16):
        c.set(x, 6, white[6] if x < 9 else white[5])
    c.set(15, 6, cw[4])
    # Chipped front edge exposing grey core & metal trim
    c.set(10, 6, conc[3])
    c.set(11, 6, steel[3])

    # y=7: Crisp overhang shadow cast onto teal front apron
    c.hline(0, 15, 7, teal[0])
    c.set(0, 7, kuro[1])
    c.set(10, 7, kuro[0])
    c.set(11, 7, kuro[1])
    c.set(15, 7, kuro[1])

    # y=8..12: Teal-green painted front panel with modular stiles & peeling paint patches
    for y in range(8, 13):
        for x in range(16):
            if x == 0:
                c.set(x, y, midori[3] if y < 11 else midori[2])
            elif x == 15:
                c.set(x, y, midori[1] if y < 11 else midori[0])
            elif y == 8:
                c.set(x, y, midori[4] if x < 9 else midori[3])
            elif y == 12:
                c.set(x, y, midori[2] if x < 8 else teal[1])
            elif x == 1:
                c.set(x, y, midori[5] if y < 11 else midori[4])
            elif x == 14:
                c.set(x, y, midori[2] if y < 10 else midori[1])
            else:
                if x + y < 16:
                    c.set(x, y, midori[4] if ((x + y) % 2 == 0) else teal[3])
                elif x > 10 and y >= 10:
                    c.set(x, y, midori[2])
                else:
                    c.set(x, y, midori[3] if (x % 3 != 0) else teal[2])

    # Peeling enamel paint patch 1 (x=3..7, y=9..11): curled paint flake + bare primer & rust fleck
    c.set(4, 9, midori[6])
    c.set(5, 9, midori[5])
    c.set(6, 9, conc[3])
    c.set(3, 10, midori[5])
    c.set(4, 10, conc[3])
    c.set(5, 10, stone[2])
    c.set(6, 10, steel[2])
    c.set(7, 10, cha[3])
    c.set(5, 11, conc[2])
    c.set(6, 11, stone[1])
    c.set(7, 11, midori[1])

    # Smaller chipped scuff 2 near lower right (x=11..12, y=11..12)
    c.set(11, 11, midori[5])
    c.set(12, 11, conc[2])
    c.set(12, 12, stone[1])

    # y=13..14: Recessed dusty vinyl kickplate / baseboard
    for x in range(16):
        c.set(x, 13, pav[1])
        c.set(x, 14, asp[1] if x % 3 != 0 else pav[0])
    # Clumped grey-brown corridor dust along recessed kickplate
    for dx, dc in [(1, stone[3]), (2, flag[2]), (3, stone[2]), (8, flag[2]), (12, stone[3]), (13, conc[3]), (14, stone[2])]:
        c.set(dx, 13, dc)
    for dx, dc in [(2, flag[1]), (3, stone[1]), (11, stone[1]), (12, flag[1]), (13, stone[2])]:
        c.set(dx, 14, dc)

    # y=15: Grounded floor contact shadow
    for x in range(16):
        c.set(x, 15, ink[0] if x not in (2, 13) else pav[0])

    return c.save("jp-ogv2-in-hp-nurse-station.png")


# =============================================================================
# 2. jp-ogv2-in-hp-papers.png (16x16, 1x1) - Scattered Yellowed Hospital Papers
# =============================================================================
def gen_papers() -> Path:
    c = Canvas(16, 16)
    cream, kinari, white, cw = R["cream"], R["kinari"], R["white"], R["coolwhite"]
    conc, stone, pav, straw = R["concrete"], R["stone"], R["pavement"], R["straw"]

    # --- Sheet 1 (bottom-left tilted chart sheet, x=1..8, y=8..13) ---
    for y in range(8, 14):
        for x in range(1, 9):
            if y == 8 and (x < 2 or x > 7):
                continue
            if y == 13 and (x < 2 or x > 7):
                continue
            if x == 1 and y in (8, 13):
                continue
            if x == 8 and y in (8, 13):
                continue
            if x == 1 or y == 8:
                c.set(x, y, conc[5])
            elif y == 13 or x == 8:
                c.set(x, y, cream[3] if y < 13 else stone[4])
            else:
                c.set(x, y, kinari[4] if ((x + y) % 3 != 0) else conc[5])
    # Faint grey ruled lines on Sheet 1
    c.hline(3, 6, 10, conc[3])
    c.hline(3, 5, 12, conc[2])
    # Damp corner stain
    c.set(2, 12, cream[2])
    c.set(3, 13, stone[3])
    # Tight 1px floor contact shadow for Sheet 1
    c.hline(2, 7, 14, pav[1])
    c.set(8, 13, pav[1])

    # --- Sheet 2 (lower-right yellowed form with dog-eared corner, x=7..14, y=6..12) ---
    # Paper-on-paper separation shadow on left edge x=6, y=9..12
    c.vline(6, 9, 12, stone[3])
    for y in range(6, 13):
        for x in range(7, 15):
            if y == 6 and (x < 8 or x > 13):
                continue
            # Cut away bottom-right corner (x=13..14, y=11..12) for dog-ear fold
            if (x == 14 and y >= 11) or (x == 13 and y == 12):
                continue
            if y == 6 or x == 7:
                c.set(x, y, cream[6] if (x + y < 17) else cream[5])
            elif x == 14 or y == 12:
                c.set(x, y, cream[3])
            else:
                c.set(x, y, cream[5] if ((x + y) % 2 == 0) else straw[5])
    # Faint grey ruled lines (non-text) on Sheet 2
    c.hline(9, 12, 8, conc[3])
    c.set(10, 8, cream[3])
    c.hline(9, 11, 10, conc[3])
    # Dog-eared folded corner at bottom-right (x=12..14, y=10..12)
    c.set(12, 11, cream[6])
    c.set(13, 10, cream[6])
    c.set(11, 11, cream[3])  # tiny crease shadow
    c.set(13, 11, stone[1])  # dark shadow under lifted fold
    c.set(14, 11, pav[1])
    c.set(13, 12, pav[0])
    # Tight 1px floor contact shadow for Sheet 2
    c.hline(8, 12, 13, pav[1])
    c.vline(14, 7, 10, pav[1])
    c.set(14, 6, stone[2])

    # --- Sheet 3 (upper-left top medical record with dog-eared top-right corner, x=2..10, y=2..8) ---
    # Cast shadow of Sheet 3 onto Sheet 1 & Sheet 2 below/right
    c.hline(3, 6, 9, stone[3])
    c.hline(7, 10, 9, cream[2])
    c.vline(11, 5, 8, cream[2])
    c.set(11, 4, pav[1])

    for y in range(2, 9):
        for x in range(2, 11):
            # Dog-ear cutout at top-right (9..10, 2) and (10, 3)
            if (y == 2 and x >= 9) or (y == 3 and x == 10):
                continue
            if y == 2 and x == 2:
                continue
            if y == 8 and x in (2, 10):
                c.set(x, y, cream[3])
                continue
            if y == 2 or x == 2:
                c.set(x, y, white[6] if (x + y < 8) else cream[6])
            elif y == 8 or x == 10:
                c.set(x, y, cream[4])
            else:
                c.set(x, y, cream[6] if (x + y < 10) else (cream[5] if (x + y) % 2 == 0 else kinari[5]))

    # Dog-eared top-right flap & cast shadow on Sheet 3 (x=8..10, y=2..4)
    c.set(8, 2, white[6])
    c.set(8, 3, white[6])
    c.set(9, 3, cream[6])
    c.set(8, 4, cream[2])  # crisp flap shadow
    c.set(9, 4, cream[3])
    c.set(9, 2, pav[1])    # tiny floor shadow behind folded corner

    # Non-text horizontal grey chart lines on Sheet 3
    c.hline(4, 6, 4, cw[1])
    c.hline(4, 8, 6, conc[3])
    c.set(6, 6, cream[5])  # column gap
    c.hline(4, 7, 7, conc[3])

    # Subtle outer floor contact shadow on upper/left floor edges for grounding
    c.set(1, 5, pav[2])
    c.set(1, 6, pav[1])
    c.set(1, 7, pav[1])

    return c.save("jp-ogv2-in-hp-papers.png")


# =============================================================================
# 3. jp-ogv2-in-hp-puddle.png (16x16, 1x1) - Dark Ceiling-Leak Water Puddle
# =============================================================================
def gen_puddle() -> Path:
    c = Canvas(16, 16)
    pav, asp = R["pavement"], R["asphalt"]
    glass, tile, kawara, midori = R["glass"], R["tile"], R["kawara"], R["midori"]

    # Asymmetric 3/4 horizontal puddle spans: y -> (x_left, x_right)
    spans: dict[int, tuple[int, int]] = {
        5: (4, 9),
        6: (2, 11),
        7: (1, 13),
        8: (1, 14),
        9: (1, 14),
        10: (2, 14),
        11: (2, 13),
        12: (4, 11),
        13: (5, 9),
    }

    # 1) Damp outer floor absorption rim ("젖은 테두리") + dark water interior
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            up_in = (y - 1 in spans) and (spans[y - 1][0] <= x <= spans[y - 1][1])
            dn_in = (y + 1 in spans) and (spans[y + 1][0] <= x <= spans[y + 1][1])
            lf_in = (x - 1 >= x0)
            rt_in = (x + 1 <= x1)
            is_rim = not (up_in and dn_in and lf_in and rt_in)

            if is_rim:
                # Wet darkened linoleum/concrete rim
                if not dn_in or not rt_in:
                    c.set(x, y, asp[0] if y >= 11 else pav[0])
                else:
                    c.set(x, y, pav[1] if (x + y) % 2 == 0 else asp[1])
            else:
                # Stagnant dark hospital water interior with depth meniscus
                up2_in = (y - 2 in spans) and (spans[y - 2][0] + 1 <= x <= spans[y - 2][1] - 1)
                dn2_in = (y + 2 in spans) and (spans[y + 2][0] + 1 <= x <= spans[y + 2][1] - 1)
                if not up2_in:
                    # Deep upper meniscus shadow
                    c.set(x, y, glass[0] if x < 9 else kawara[0])
                elif not dn2_in:
                    # Subtle ambient rebound along lower-left meniscus
                    c.set(x, y, tile[2] if x < 9 else kawara[2])
                else:
                    # Deep cold slate-teal water core
                    c.set(x, y, glass[1] if ((x + y) % 3 != 0) else (midori[0] if x > 9 else tile[1]))

    # Extra organic indentation on upper-right neck (x=10..11, y=6)
    c.set(10, 6, pav[1])
    c.set(11, 6, CLEAR)
    c.set(12, 7, pav[1])

    # 2) Subtle ceiling-drip concentric ripple around (9, 9) + faint reflection streaks ("희미한 반사 줄")
    c.set(8, 9, glass[2])
    c.set(10, 9, glass[2])
    c.set(9, 8, tile[2])
    c.set(9, 10, tile[2])

    # Primary faint ceiling-fixture reflection streak (x=4..7, y=7..8)
    c.set(4, 7, tile[4])
    c.set(5, 7, glass[5])
    c.set(6, 7, tile[5])
    c.set(7, 7, kawara[4])
    c.set(3, 8, tile[3])
    c.set(4, 8, glass[3])

    # Secondary faint reflection glint in right lobe (x=10..12, y=9..10)
    c.set(10, 10, tile[3])
    c.set(11, 10, tile[4])
    c.set(12, 9, kawara[3])

    # 3) Tiny separate splash droplet at top-right (x=12..13, y=3..4)
    c.set(12, 3, pav[1])
    c.set(13, 3, asp[1])
    c.set(12, 4, tile[4])
    c.set(13, 4, glass[1])

    return c.save("jp-ogv2-in-hp-puddle.png")


# =============================================================================
# 4. jp-ogv2-in-hp-emergency-light.png (16x32, 1x2) - Upper Wall Emergency Light
# =============================================================================
def gen_emergency_light() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro, ink, stone = R["steel"], R["kuro"], R["ink"], R["stone"]
    green, teal, midori = R["green"], R["teal"], R["midori"]
    red, pink = R["red"], R["pink"]

    # Mounted high on the upper tile (y=0..16), keeping y=17..31 clean & transparent
    # 1) Thin surface-mounted steel electrical conduit from ceiling (x=7..8, y=0..2)
    for y in range(0, 3):
        c.set(7, y, steel[4] if y > 0 else steel[3])
        c.set(8, y, steel[2])
        c.set(9, y, ink[1])  # subtle conduit wall shadow

    # 2) 3/4 White Metal/Resin Box Casing (x=2..13, y=3..14) + wall cast shadow
    # Right-side cast shadow onto wall (x=14, y=5..15)
    for y in range(5, 16):
        c.set(14, y, ink[0] if y < 14 else ink[1])

    # y=3: Rear top wall-mount lip + conduit flange
    c.hline(3, 12, 3, cw[0])
    c.set(12, 3, steel[1])
    c.set(6, 3, steel[3])
    c.set(7, 3, steel[5])
    c.set(8, 3, steel[2])

    # y=4..5: 3/4 Top plane of white casing (dusty off-white metal top)
    for y in (4, 5):
        c.set(2, y, cw[1])
        c.set(13, y, steel[1])
        for x in range(3, 13):
            if x < 8:
                c.set(x, y, white[5] if y == 5 else cw[4])
            else:
                c.set(x, y, cw[3] if (x + y) % 3 != 0 else stone[4])
    # Small metal test-switch stud on top right (x=11, y=4)
    c.set(11, 4, steel[4])

    # y=6: Crisp sunlit front-top casing ridge bevel
    c.set(2, 6, cw[2])
    for x in range(3, 13):
        c.set(x, 6, white[6] if x < 9 else white[5])
    c.set(13, 6, steel[2])

    # y=7..13: Front vertical face of white housing
    for y in range(7, 14):
        c.set(2, y, cw[2] if y < 12 else cw[1])
        c.set(3, y, white[4] if y < 11 else cw[3])
        c.set(13, y, steel[1] if y < 12 else kuro[1])

    # Top front bezel row y=7 (subtle pale green glow bounce above diffuser x=5..8)
    for x in range(4, 13):
        c.set(x, 7, white[4] if x < 10 else cw[3])
    for x in range(5, 9):
        c.set(x, 7, midori[7])

    # Faintly glowing green diffuser panel (x=4..9, y=8..12) — NO icon, NO text!
    green_panel = [
        # y=8: recessed upper acrylic rim
        [green[2], green[3], green[3], green[3], teal[2], green[1]],
        # y=9: soft luminous phosphor core (top-left biased)
        [green[4], green[5], green[5], green[4], green[4], green[3]],
        # y=10: eerie mid-green glow
        [green[4], green[5], green[4], green[4], green[3], teal[3]],
        # y=11: gentle lower falloff
        [green[3], green[4], green[4], green[3], teal[3], green[2]],
        # y=12: bottom acrylic edge
        [green[2], green[3], green[3], green[2], green[2], teal[1]],
    ]
    for dy, row_cols in enumerate(green_panel):
        for dx, col in enumerate(row_cols):
            c.set(4 + dx, 8 + dy, col)

    # Right-side status/battery faceplate (x=10..12, y=8..12) with red blinking LED dot
    for y in range(8, 13):
        c.set(10, y, cw[2] if y < 11 else cw[1])
        c.set(11, y, white[4] if y < 11 else cw[2])
        c.set(12, y, cw[3] if y < 11 else cw[1])

    # Red blinking indicator LED ("빨간 점멸 점") at (11, 9..10) + warm halo glint
    c.set(11, 8, pink[4])
    c.set(12, 8, pink[2])
    c.set(11, 9, red[4])   # bright red LED core
    c.set(12, 9, red[2])   # recessed LED bezel
    c.set(11, 10, red[3])  # warm red lower glow
    c.set(11, 12, steel[3])  # tiny inspection button/vent

    # y=13: Bottom white bezel lip catching eerie green spill under panel (x=4..9)
    c.set(4, 13, midori[5])
    c.set(5, 13, green[4])
    c.set(6, 13, green[4])
    c.set(7, 13, midori[5])
    c.set(8, 13, midori[4])
    c.set(9, 13, midori[3])
    c.set(10, 13, cw[2])
    c.set(11, 13, cw[2])
    c.set(12, 13, cw[1])

    # y=14..15: Underside housing shadow + attached eerie green wall-wash shadow
    c.set(2, 14, kuro[2])
    c.set(3, 14, kuro[1])
    for x in range(4, 10):
        c.set(x, 14, green[1] if x in (5, 6, 7) else green[0])
    for x in range(10, 14):
        c.set(x, 14, kuro[1])

    c.hline(3, 13, 15, ink[1])
    for x in range(5, 9):
        c.set(x, 15, midori[0])

    # Short pull-cord switch hanging neatly under right side (x=11, y=15..16)
    c.set(11, 15, cw[2])
    c.set(11, 16, white[4])
    c.set(12, 16, ink[1])

    return c.save("jp-ogv2-in-hp-emergency-light.png")


# =============================================================================
# 5. jp-ogv2-in-hp-op-table.png (16x48, 1x3) - Surgical Operating Table
# =============================================================================
def gen_op_table() -> Path:
    c = Canvas(16, 48)
    teal, midori = R["teal"], R["midori"]
    steel, kuro, ink, cw = R["steel"], R["kuro"], R["ink"], R["coolwhite"]
    cream, straw, cha = R["cream"], R["straw"], R["cha"]

    # --- 1) 3-Section Dark Teal Vinyl Cushion Pad (x=3..12, y=7..33) ---
    # Divided by TWO horizontal articulation seams (y=15 and y=25)
    c.hline(4, 11, 7, teal[0])
    for y in range(8, 33):
        if y in (15, 25):
            # Deep articulation seam line + side hinge pins
            c.set(3, y, steel[3])
            c.hline(4, 11, y, teal[0])
            c.set(12, y, steel[2])
            continue

        c.set(3, y, teal[1] if y < 30 else midori[1])
        c.set(12, y, teal[0])
        is_section_top = y in (8, 16, 26)
        for x in range(4, 12):
            if is_section_top:
                c.set(x, y, teal[3] if x < 9 else midori[3])
            elif x == 4:
                c.set(x, y, teal[3] if y < 29 else midori[3])
            elif x == 11:
                c.set(x, y, teal[1] if y % 2 == 0 else midori[1])
            elif x >= 9:
                c.set(x, y, midori[2] if (x + y) % 2 == 0 else teal[1])
            else:
                c.set(x, y, teal[2] if (x + y) % 3 != 0 else midori[3])

    # Subtle recessed headrest contour (x=6..9, y=10..11)
    c.hline(6, 9, 10, midori[2])
    c.hline(6, 8, 11, teal[3])

    # Cracked/split vinyl tear on middle torso section ("갈라짐", x=6..10, y=18..22)
    # Dark split outline + curled teal lip + exposed yellowed foam stuffing
    c.set(6, 18, teal[0])
    c.set(7, 18, teal[4])
    c.set(6, 19, cream[4])
    c.set(7, 19, straw[4])
    c.set(8, 19, teal[0])
    c.set(7, 20, teal[0])
    c.set(8, 20, straw[3])
    c.set(9, 20, cream[3])
    c.set(10, 20, midori[4])
    c.set(8, 21, teal[0])
    c.set(9, 21, cha[4])  # dried rusty stain on torn foam edge
    c.set(10, 21, teal[0])
    c.set(9, 22, midori[1])

    # Small secondary crack on lower leg pad (x=5..6, y=29)
    c.set(5, 29, teal[0])
    c.set(6, 29, cream[3])
    c.set(7, 29, midori[4])

    # Front 3/4 vertical thickness of vinyl pad (y=33) + stainless table deck chassis (y=34..35)
    c.hline(4, 8, 32, teal[3])
    c.set(3, 33, kuro[1])
    c.hline(4, 8, 33, teal[1])
    c.hline(9, 11, 33, teal[0])
    c.set(12, 33, kuro[0])

    c.set(3, 34, steel[2])
    c.hline(4, 7, 34, steel[5])
    c.hline(8, 11, 34, steel[4])
    c.set(12, 34, steel[1])

    c.hline(4, 8, 35, steel[2])
    c.hline(9, 11, 35, steel[1])

    # --- 2) Silver Accessory Side Rails on Both Sides ("양옆 은색 레일", x=1..2 & x=13..14) ---
    for y in range(10, 33):
        # Left silver rail (x=1) + standoffs/gap (x=2)
        if y in (10, 32):
            c.set(1, y, steel[3])
        elif y in (11, 21, 31):
            c.set(1, y, cw[5])
            c.set(2, y, steel[4])  # standoff bracket
        else:
            c.set(1, y, steel[6] if y < 19 else steel[5])
            c.set(2, y, kuro[1])   # crisp gap shadow between rail & cushion

        # Right silver rail (x=14) + standoffs/gap (x=13)
        if y in (10, 32):
            c.set(14, y, steel[2])
        elif y in (11, 21, 31):
            c.set(13, y, steel[3])  # standoff bracket
            c.set(14, y, steel[5])
        else:
            c.set(13, y, kuro[1])   # crisp gap shadow
            c.set(14, y, steel[5] if y < 18 else steel[4])

    # --- 3) Single Central Steel Column & Wide Heavy Base ("가운데 쇠 기둥 하나와 넓은 받침") ---
    # Under-table shadow & hydraulic tilt lever (y=36..37)
    c.hline(5, 10, 36, kuro[0])
    c.set(4, 37, steel[5])  # foot/tilt release lever tip
    c.set(5, 37, steel[3])

    # Central cylindrical hydraulic column (x=6..9, y=37..41)
    for y in range(37, 42):
        if y == 39:
            # Rubber bellows collar ring
            c.set(6, y, kuro[1])
            c.set(7, y, steel[4])
            c.set(8, y, kuro[2])
            c.set(9, y, kuro[0])
        else:
            c.set(6, y, steel[2])
            c.set(7, y, steel[6] if y < 40 else steel[5])
            c.set(8, y, steel[4] if y < 40 else steel[3])
            c.set(9, y, steel[1])
    c.set(9, 40, cha[2])  # subtle oxidation speck

    # Wide heavy stainless base (x=2..13, y=42..45) + grounded contact shadow (y=43..46)
    for y in range(43, 46):
        c.set(14, y, ink[0])
    c.hline(3, 14, 46, ink[0])
    c.set(3, 46, ink[1])
    c.set(14, 46, ink[1])

    # y=42: Stepped column flange & rear edge of wide base
    c.hline(3, 12, 42, steel[2])
    c.set(5, 42, steel[3])
    c.set(6, 42, steel[5])
    c.set(7, 42, steel[5])
    c.set(8, 42, steel[4])
    c.set(9, 42, steel[2])

    # y=43: 3/4 Top brushed-steel surface of wide pedestal base
    c.set(2, 43, steel[2])
    c.hline(3, 6, 43, steel[5])
    c.hline(7, 9, 43, steel[4])
    c.set(10, 43, cha[4])  # small rust stain on base
    c.hline(11, 12, 43, steel[3])
    c.set(13, 43, steel[1])

    # y=44: Bright front bevel of heavy base
    c.set(2, 44, steel[1])
    c.hline(3, 7, 44, steel[6])
    c.hline(8, 12, 44, steel[3])
    c.set(13, 44, kuro[1])

    # y=45: Dark rubber base bumper & corner leveling pads
    c.hline(2, 13, 45, kuro[1])
    c.hline(6, 9, 45, ink[0])
    c.set(3, 45, kuro[0])
    c.set(4, 45, kuro[0])
    c.set(11, 45, kuro[0])
    c.set(12, 45, kuro[0])

    return c.save("jp-ogv2-in-hp-op-table.png")


# =============================================================================
# 6. jp-ogv2-in-hp-bed-overturned.png (32x32, 2x2) - Overturned Hospital Bed
# =============================================================================
def gen_bed_overturned() -> Path:
    c = Canvas(32, 32)
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    steel, ibushi, kuro, ink = R["steel"], R["ibushi"], R["kuro"], R["ink"]
    pav, asp, stone = R["pavement"], R["asphalt"], R["stone"]
    teal, midori, cha = R["teal"], R["midori"], R["cha"]

    # --- 1) Ground Contact Shadow under tipped bed & foreground protruding wheels ---
    for y in range(25, 29):
        for x in range(3, 30):
            c.shadow(x, y, inner=(y <= 27 and x <= 28))
    # Shadow under protruding foreground caster wheels (left x=1..7, right x=25..31, y=27..30)
    for y in range(27, 31):
        for x in range(2, 8):
            c.shadow(x, y, inner=(y <= 29 and x <= 6))
        for x in range(25, 31):
            c.shadow(x, y, inner=(y <= 29 and x <= 29))
    # Right-side shadow behind footboard & fallen mattress
    for y in range(7, 27):
        c.shadow(29, y, inner=(y >= 12))

    # --- 2) Fallen Mattress & Crooked Pillow Peeking Behind Frame ("뒤로 떨어진 매트 끝이 위로 보인다") ---
    # Mattress slab tumbled onto floor behind the upturned rail (x=10..27, y=5..10)
    for y in range(5, 11):
        for x in range(10, 28):
            if y == 5 and (x < 13 or x > 25):
                continue
            if y == 6 and x > 26:
                continue
            if y == 5 or (y == 6 and x in (10, 11, 12, 26)):
                c.set(x, y, cw[0] if x > 20 else cw[1])
            elif x == 27:
                c.set(x, y, cw[0])
            elif y >= 9:
                # Shadow cast backward by upturned steel bed frame onto fallen mattress
                c.set(x, y, cw[1] if x < 21 else cw[0])
            else:
                # Ticking stripes & dusty hospital mattress surface
                stripe = ((x + y) % 4 == 0)
                if x < 18:
                    c.set(x, y, cw[3] if stripe else white[5])
                else:
                    c.set(x, y, cw[2] if stripe else cw[4])

    # Damp yellowish stain on fallen mattress (x=19..21, y=6..8)
    c.set(19, 6, cream[4])
    c.set(20, 7, cream[3])
    c.set(21, 7, cream[4])
    c.set(20, 8, stone[3])

    # Crooked dislodged white hospital pillow at top-left behind headboard (x=5..13, y=3..9)
    for y in range(3, 10):
        for x in range(5, 14):
            if y == 3 and (x < 7 or x > 11):
                continue
            if y == 4 and (x < 6 or x > 12):
                continue
            if y == 9 and x in (5, 13):
                continue
            if y == 3 or (y == 4 and x in (6, 12)) or x == 5:
                c.set(x, y, cw[1] if x < 10 else cw[0])
            elif x == 13:
                c.set(x, y, cw[1])
            elif y == 9:
                c.set(x, y, cw[2])
            elif x + y < 14:
                c.set(x, y, white[6])
            else:
                c.set(x, y, white[5] if (x + y) % 2 == 0 else cw[4])
    # Pillow crease & smudge
    c.set(9, 6, cw[3])
    c.set(10, 6, cream[3])
    c.set(14, 7, cw[2])  # pillow shadow on mattress

    # --- 3) Tipped Steel Bed Frame & Exposed Wire-Grid Underside (x=2..28, y=8..26) ---
    # Folded chrome safety guard rail along top edge (x=9..22, y=8..9)
    c.hline(10, 21, 8, steel[2])
    c.hline(9, 22, 9, steel[6])
    c.set(9, 9, steel[3])
    c.set(22, 9, steel[3])
    for rx in (10, 14, 18, 21):
        c.set(rx, 10, steel[4])

    # Left Headboard standing sideways (x=2..5, y=8..25)
    c.hline(3, 4, 8, cw[1])
    for y in range(9, 26):
        c.set(2, y, cw[1] if y > 20 else cw[2])
        c.set(3, y, white[5] if y < 18 else cw[4])  # tubular painted steel post
        # Inset hospital teal headboard panel seen in 3/4 profile (x=4)
        if 10 <= y <= 23:
            c.set(4, y, teal[3] if y < 16 else (teal[2] if y < 21 else midori[1]))
        else:
            c.set(4, y, cw[3])
        c.set(5, y, steel[2] if y < 20 else steel[1])
    c.set(3, 9, white[6])
    c.set(4, 9, white[5])

    # Right Footboard standing sideways (x=25..28, y=9..25)
    c.hline(26, 27, 9, cw[1])
    for y in range(10, 26):
        c.set(25, y, steel[2] if y < 19 else steel[1])
        if 11 <= y <= 23:
            c.set(26, y, teal[2] if y < 17 else midori[1])
        else:
            c.set(26, y, cw[2])
        c.set(27, y, cw[4] if y < 17 else cw[3])
        c.set(28, y, steel[1] if y < 18 else kuro[1])
    c.set(27, 10, white[5])

    # Upturned Top Steel Bed-Deck Rail (x=5..25, y=10..12)
    c.hline(5, 25, 10, steel[1])
    for x in range(5, 26):
        c.set(x, 11, steel[6] if x < 14 else (steel[5] if x < 21 else steel[4]))
        c.set(x, 12, steel[2] if x < 18 else steel[1])
    # Chipped rust spots on top angle-iron rail
    c.set(15, 11, cha[4])
    c.set(16, 11, cha[3])

    # Floor-Resting Bottom Steel Bed-Deck Rail (x=5..25, y=24..26)
    for x in range(5, 26):
        c.set(x, 24, steel[4] if x < 15 else steel[3])
        c.set(x, 25, steel[1])
        c.set(x, 26, kuro[0])
    c.set(12, 24, cha[3])
    c.set(20, 24, cha[2])
    c.hline(2, 5, 26, kuro[1])
    c.hline(25, 28, 26, kuro[0])

    # --- Exposed Steel Wire-Grid Underside ("바닥 쪽 쇠 격자 밑판이 앞을 보고", x=6..24, y=13..23) ---
    # Recessed dark backing behind the wire lattice (glimpse of shadowed mattress underside & floor gap)
    for y in range(13, 24):
        for x in range(6, 25):
            if y == 13 or x >= 21:
                c.set(x, y, kuro[0] if (y == 13 or x >= 23) else kuro[1])
            elif x + y < 28:
                c.set(x, y, stone[1] if (x + y) % 2 == 0 else pav[1])
            else:
                c.set(x, y, pav[0] if (x + y) % 3 != 0 else kuro[1])

    # Crisp crisscross steel spring/wire mesh across underside (horizontal y=15,18,21; vertical x=8,15,22)
    for wy in (15, 18, 21):
        for x in range(6, 25):
            c.set(x, wy, steel[3] if x < 16 else ibushi[3])
    for wx in (8, 15, 22):
        for y in range(13, 24):
            c.set(wx, y, steel[2] if y > 13 else steel[1])
        for wy in (15, 18, 21):
            c.set(wx, wy, steel[5] if wx < 20 else steel[4])

    # Two heavy structural vertical steel cross-braces (x=11..12 and x=18..19, y=13..23)
    for bx in (11, 18):
        for y in range(13, 24):
            c.set(bx, y, steel[4] if y > 13 else steel[2])
            c.set(bx + 1, y, steel[1])
    # Central rusted crank/tension box & localized weld rust (not blobby!)
    c.rect(14, 17, 16, 19, steel[2])
    c.set(14, 17, steel[4])
    c.set(15, 18, cha[4])
    c.set(16, 18, cha[3])
    c.set(8, 21, cha[4])
    c.set(19, 15, cha[3])

    # --- 4) Four Legs & Swivel Caster Wheels Protruding Toward Viewer ("다리와 바퀴가 이쪽으로 튀어나왔다") ---
    def draw_protruding_leg_wheel(lx: int, ly: int, left_side: bool, upper: bool) -> None:
        # Drop shadow onto bed frame behind upper suspended wheels
        if upper:
            sx = lx + 2 if left_side else lx + 1
            for dy in range(1, 5):
                c.set(sx, ly + dy, kuro[0])
                if left_side:
                    c.set(sx + 1, ly + dy, kuro[1])

        # Foreshortened steel leg tube jutting toward viewer (2px tall stem)
        c.set(lx + 1, ly, steel[5])
        c.set(lx + 2, ly, steel[3])
        c.set(lx, ly + 1, steel[6] if left_side else steel[4])
        c.set(lx + 1, ly + 1, steel[5])
        c.set(lx + 2, ly + 1, steel[2])

        # Chrome swivel fork hood (ly + 2)
        c.set(lx, ly + 2, steel[5])
        c.set(lx + 1, ly + 2, cw[5])
        c.set(lx + 2, ly + 2, steel[4])
        c.set(lx + 3, ly + 2, steel[1])

        # Round dark rubber hospital caster wheel (3x3 at lx..lx+3, ly+3..ly+5)
        c.set(lx, ly + 3, pav[3])       # lit rubber tire shoulder
        c.set(lx + 1, ly + 3, steel[5]) # wheel axle hub glint
        c.set(lx + 2, ly + 3, asp[2])
        c.set(lx + 3, ly + 3, kuro[0])

        c.set(lx, ly + 4, asp[2])
        c.set(lx + 1, ly + 4, kuro[2])
        c.set(lx + 2, ly + 4, kuro[1])
        c.set(lx + 3, ly + 4, kuro[0])

        c.set(lx + 1, ly + 5, kuro[0])
        c.set(lx + 2, ly + 5, kuro[0])

    # Upper-left & upper-right legs/wheels sticking forward in air from upturned corners
    draw_protruding_leg_wheel(1, 11, left_side=True, upper=True)
    draw_protruding_leg_wheel(26, 11, left_side=False, upper=True)

    # Lower-left & lower-right legs/wheels jutting forward along corridor floor
    draw_protruding_leg_wheel(1, 24, left_side=True, upper=False)
    draw_protruding_leg_wheel(26, 24, left_side=False, upper=False)

    return c.save("jp-ogv2-in-hp-bed-overturned.png")


def main() -> None:
    funcs = [
        gen_nurse_station,
        gen_papers,
        gen_puddle,
        gen_emergency_light,
        gen_op_table,
        gen_bed_overturned,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(HERE)} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
