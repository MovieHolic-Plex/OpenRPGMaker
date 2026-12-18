#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 36 (b36_st).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`
(Japanese train station & commuter train car interior):
  1. jp-ogv2-in-st-long-seat-s.png     (48x16, 3x1) - Commuter train 7-seat blue long bench (south row, facing north)
  2. jp-ogv2-in-st-pole.png            (16x48, 1x3) - Floor-to-ceiling stainless steel stanchion grab pole
  3. jp-ogv2-in-st-priority-seat-s.png (48x16, 3x1) - Commuter train 7-seat orange priority bench (south row, facing north)
  4. jp-ogv2-in-st-office-window.png   (32x32, 2x2) - Station ticket office glass counter window with IC card & forms
  5. jp-ogv2-in-st-timetable.png       (32x32, 2x2) - Ceiling-hung 2-row LED departure timetable board (no text)
  6. jp-ogv2-in-st-fare-map.png        (48x32, 3x2) - Wall-mounted backlit transit fare & route map board (no text)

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
# Helper for 3x1 South-Row Commuter Bench Geometry (Long Seat & Priority Seat)
# =============================================================================
def _draw_sleeve_partitions(c: Canvas, priority: bool = False) -> None:
    """Draw left (x=0..2) and right (x=45..47) JR curved stainless sleeve partitions."""
    steel, cw, glass, kuro, ink = R["steel"], R["coolwhite"], R["glass"], R["kuro"], R["ink"]
    yel, org = R["yellow"], R["orange"]

    # Left partition (x=0..2, y=0..14) - lit from top-left
    c.set(0, 0, steel[1])
    c.vline(0, 1, 14, steel[0])
    c.set(0, 15, ink[1])

    # Curved tubular grab-rail along x=1 (yellow safety sleeve on priority seat!)
    c.set(1, 0, yel[5] if priority else cw[5])
    for y in range(1, 15):
        if priority and 1 <= y <= 6:
            col = yel[5] if y <= 3 else (yel[4] if y <= 5 else org[4])
        else:
            col = cw[5] if y <= 3 else (steel[6] if y <= 7 else (steel[5] if y <= 11 else steel[3]))
        c.set(1, y, col)

    # Inner frosted glass wind baffle (y=2..6) + brushed aluminum cheek (y=7..14) on x=2
    c.set(2, 0, steel[2])
    c.set(2, 1, steel[5])
    for y in range(2, 7):
        c.set(2, y, glass[5] if y <= 3 else (glass[4] if y <= 5 else glass[3]))
    c.set(2, 7, cw[4])
    c.set(2, 8, steel[5])
    for y in range(9, 14):
        c.set(2, y, steel[3] if y <= 11 else kuro[3])
    c.set(2, 14, kuro[1])

    # Right partition (x=45..47, y=0..14) - shaded right side
    c.set(45, 0, steel[2])
    c.set(45, 1, steel[4])
    for y in range(2, 7):
        c.set(45, y, glass[4] if y <= 3 else (glass[3] if y <= 5 else glass[2]))
    c.set(45, 7, steel[5])
    c.set(45, 8, steel[4])
    for y in range(9, 14):
        c.set(45, y, kuro[3] if y <= 11 else kuro[2])
    c.set(45, 14, kuro[0])

    # Curved right tubular grab-rail along x=46
    c.set(46, 0, yel[4] if priority else steel[5])
    for y in range(1, 15):
        if priority and 1 <= y <= 6:
            col = yel[4] if y <= 3 else (org[4] if y <= 5 else org[3])
        else:
            col = steel[6] if y <= 2 else (steel[5] if y <= 6 else (steel[4] if y <= 10 else steel[2]))
        c.set(46, y, col)

    c.set(47, 0, kuro[1])
    c.vline(47, 1, 14, kuro[0])
    c.set(47, 15, ink[1])


# =============================================================================
# 1. jp-ogv2-in-st-long-seat-s.png (48x16, 3x1) - South-Row 7-Person Long Seat
# =============================================================================
def gen_long_seat_s() -> Path:
    c = Canvas(48, 16)
    blue, navy, teal = R["blue"], R["navy"], R["teal"]
    steel, cw, kuro, ink = R["steel"], R["coolwhite"], R["kuro"], R["ink"]

    # Ground contact shadow along south car floor (y=15)
    for x in range(1, 47):
        c.set(x, 15, ink[0] if 2 <= x <= 45 else ink[1])

    # 7 ergonomic contoured commuter seats across x=3..44 (7 * 6px = 42px)
    for idx in range(7):
        sx0 = 3 + idx * 6
        lit_zone = 1 if idx <= 2 else (0 if idx <= 4 else -1)

        # y=0: North-facing scalloped front knee-roll contour
        for dx in range(6):
            x = sx0 + dx
            if dx in (0, 5):
                c.set(x, 0, navy[0])
            else:
                c.set(x, 0, navy[1] if lit_zone >= 0 else navy[0])

        # y=1..2: Plush rounded front knee bolster (top-left lit)
        for dx in range(6):
            x = sx0 + dx
            if dx == 5:
                # Stitched bolster seam between individual seats
                c.set(x, 1, navy[2])
                c.set(x, 2, navy[1])
            elif dx == 0:
                c.set(x, 1, blue[4] if lit_zone >= 0 else blue[3])
                c.set(x, 2, blue[4] if lit_zone >= 0 else blue[3])
            elif dx in (1, 2):
                c.set(x, 1, blue[5] if lit_zone >= 0 else blue[4])
                c.set(x, 2, blue[4] if lit_zone >= 0 else blue[3])
            else:
                c.set(x, 1, blue[4] if lit_zone > 0 else blue[3])
                c.set(x, 2, blue[3] if lit_zone >= 0 else navy[3])

        # y=3..5: Concave ergonomic thigh cushion pan with JR woven moquette jacquard
        for y in range(3, 6):
            for dx in range(6):
                x = sx0 + dx
                if dx == 5:
                    # Tailored upholstery seam groove
                    c.set(x, y, navy[1] if y < 5 else navy[0])
                elif dx == 0:
                    c.set(x, y, blue[3] if y == 3 else navy[3])
                else:
                    # Woven sapphire-teal commuter moquette micro-pattern
                    if dx == 2 and y == 4:
                        col = teal[3] if lit_zone >= 0 else teal[2]
                    elif dx == 3 and y == 3:
                        col = blue[4] if lit_zone >= 0 else blue[3]
                    elif y == 5:
                        col = navy[2] if dx >= 3 else navy[3]
                    else:
                        col = blue[3] if (dx <= 2 and lit_zone >= 0) else navy[3]
                    c.set(x, y, col)

        # y=6: Deep cushioned seat-to-backrest tuck crease
        for dx in range(6):
            x = sx0 + dx
            c.set(x, 6, navy[0] if dx in (4, 5) else navy[1])

        # y=7..8: Raised backrest top ridge (brushed aluminum top trim + padded headrest crest)
        for dx in range(6):
            x = sx0 + dx
            if dx == 5:
                c.set(x, 7, steel[3])
                c.set(x, 8, navy[2])
            else:
                c.set(x, 7, cw[4] if (dx in (1, 2) and lit_zone >= 0) else (steel[6] if lit_zone >= 0 else steel[5]))
                c.set(x, 8, blue[5] if (dx in (0, 1) and lit_zone >= 0) else (blue[4] if dx <= 3 else navy[4]))

        # y=9..14: South-facing rear backrest FRP shell & under-seat stainless heater grille
        for dx in range(6):
            x = sx0 + dx
            # y=9: Overhang shadow directly beneath backrest top lip
            c.set(x, 9, kuro[0] if dx == 5 else navy[0])

            # y=10..12: Molded dark slate-navy rear shell bays with horizontal stiffening rib at y=11
            if dx == 5:
                c.vline(x, 10, 12, kuro[1])
            elif dx == 0:
                c.set(x, 10, kuro[3] if lit_zone >= 0 else kuro[2])
                c.set(x, 11, kuro[4] if lit_zone >= 0 else kuro[3])
                c.set(x, 12, kuro[2])
            else:
                c.set(x, 10, navy[1] if dx <= 2 else kuro[2])
                c.set(x, 11, kuro[3] if dx <= 3 else kuro[2])
                c.set(x, 12, kuro[1] if dx >= 3 else kuro[2])

            # y=13: Recessed stainless-steel commuter heater louver strip
            if dx in (0, 5):
                c.set(x, 13, kuro[1])
            else:
                c.set(x, 13, steel[3] if (dx % 2 == 1) else kuro[0])

            # y=14: Lower seat chassis mounting rail
            c.set(x, 14, kuro[0])

    # Left & right brushed stainless sleeve partitions (sode-shikiri)
    _draw_sleeve_partitions(c, priority=False)

    return c.save("jp-ogv2-in-st-long-seat-s.png")


# =============================================================================
# 2. jp-ogv2-in-st-pole.png (16x48, 1x3) - Floor-to-Ceiling Stanchion Pole
# =============================================================================
def gen_pole() -> Path:
    c = Canvas(16, 48)
    steel, cw, white, tile, kuro, ink = (
        R["steel"], R["coolwhite"], R["white"], R["tile"], R["kuro"], R["ink"]
    )

    # --- Overhead Horizontal Ceiling Grab-Rail (x=0..15, y=0..2) ---
    for x in range(16):
        c.set(x, 0, white[6] if x < 6 else (cw[5] if x < 12 else steel[6]))
        c.set(x, 1, steel[5] if x < 10 else steel[4])
        c.set(x, 2, steel[1] if x < 10 else kuro[1])

    # Cast-aluminum ceiling T-joint socket clamp (x=5..10, y=0..4)
    c.vline(5, 0, 3, steel[1])
    c.vline(10, 0, 3, kuro[0])
    c.set(6, 0, white[6]); c.set(7, 0, cw[5]); c.set(8, 0, steel[5]); c.set(9, 0, steel[3])
    c.set(6, 1, kuro[2]);  c.set(7, 1, white[6]); c.set(8, 1, steel[5]); c.set(9, 1, kuro[1])  # hex bolts
    c.set(6, 2, steel[6]); c.set(7, 2, cw[5]); c.set(8, 2, steel[4]); c.set(9, 2, steel[2])
    # Flared T-collar lower lip at y=3..4
    c.set(5, 3, steel[1]); c.set(6, 3, steel[6]); c.set(7, 3, white[6])
    c.set(8, 3, steel[5]); c.set(9, 3, steel[2]); c.set(10, 3, kuro[0])
    c.set(5, 4, kuro[1]);  c.set(6, 4, steel[2]); c.set(7, 4, steel[4])
    c.set(8, 4, steel[2]); c.set(9, 4, kuro[1]);  c.set(10, 4, kuro[0])

    # --- Main Vertical Brushed Stainless Pole Shaft (x=5..10, y=5..40) ---
    for y in range(5, 41):
        # Subtle environment band variations along polished vertical chrome
        in_grip_zone = 15 <= y <= 26
        just_below_collar = y in (5, 15, 29)

        c.set(5, y, steel[1] if y < 28 else steel[0])
        if just_below_collar:
            c.set(6, y, steel[3])
            c.set(7, y, cw[4])
            c.set(8, y, steel[2])
            c.set(9, y, kuro[2])
        else:
            c.set(6, y, cw[4] if (y < 18 and not in_grip_zone) else steel[5])
            # Continuous gleaming vertical specular highlight streak ("세로 빛 줄")
            c.set(7, y, white[6] if (y % 7 != 0) else cw[5])
            c.set(8, y, tile[5] if (in_grip_zone and y % 2 == 0) else steel[4])
            c.set(9, y, steel[2] if (y % 3 != 0) else kuro[3])
        c.set(10, y, kuro[0])

    # --- Two Intermediate Machined Grip-Ring Collars (y=13..14 and y=27..28, x=4..11) ---
    for cy in (13, 27):
        # Upper sunlit bevel of collar ring
        collar_top = [steel[1], steel[5], cw[5], white[6], cw[5], steel[4], steel[2], kuro[0]]
        collar_bot = [kuro[1], steel[2], steel[4], steel[5], steel[3], kuro[3], kuro[1], kuro[0]]
        for dx, col in enumerate(collar_top):
            c.set(4 + dx, cy, col)
        for dx, col in enumerate(collar_bot):
            c.set(4 + dx, cy + 1, col)

    # --- 3/4 Rounded Stepped Floor Pedestal Base ("아래 둥근 받침", y=40..45, x=2..13) ---
    # Ground contact shadow first (bottom-right biased, y=44..46)
    for x in range(3, 14):
        c.shadow(x, 46, inner=(4 <= x <= 11))
    c.shadow(13, 44, inner=False)
    c.shadow(13, 45, inner=True)
    c.shadow(14, 45, inner=False)

    # Ankle ring transition (y=40..41, x=4..11)
    ankle_40 = [steel[1], steel[5], cw[5], white[6], steel[5], steel[3], steel[2], kuro[0]]
    ankle_41 = [kuro[1], steel[3], steel[5], cw[4], steel[4], steel[2], kuro[2], kuro[0]]
    for dx, col in enumerate(ankle_40):
        c.set(4 + dx, 40, col)
    for dx, col in enumerate(ankle_41):
        c.set(4 + dx, 41, col)

    # Domed elliptical stainless floor flange (y=42..45)
    row_42 = [steel[1], steel[5], cw[5], white[6], cw[5], steel[5], steel[4], steel[3], steel[2], kuro[0]]
    for dx, col in enumerate(row_42):
        c.set(3 + dx, 42, col)

    # Widest ring with recessed anchor bolts at x=4 and x=11
    row_43 = [
        steel[1], steel[5], kuro[2], white[6], cw[5], steel[6],
        steel[5], steel[4], steel[3], kuro[2], steel[2], kuro[0],
    ]
    for dx, col in enumerate(row_43):
        c.set(2 + dx, 43, col)

    # Front vertical edge of flange
    row_44 = [
        kuro[1], steel[2], steel[4], steel[5], steel[5], steel[4],
        steel[3], steel[2], kuro[2], kuro[1], kuro[1], kuro[0],
    ]
    for dx, col in enumerate(row_44):
        c.set(2 + dx, 44, col)

    # Dark rubber anti-vibration floor gasket ring (y=45, x=3..12)
    for x in range(3, 13):
        c.set(x, 45, kuro[0] if x >= 9 else kuro[1])

    return c.save("jp-ogv2-in-st-pole.png")


# =============================================================================
# 3. jp-ogv2-in-st-priority-seat-s.png (48x16, 3x1) - South-Row Priority Seat
# =============================================================================
def gen_priority_seat_s() -> Path:
    c = Canvas(48, 16)
    org, red, yel, rt = R["orange"], R["red"], R["yellow"], R["rooftile"]
    cream, white, kinari = R["cream"], R["white"], R["kinari"]
    cha, wood, dw = R["cha"], R["wood"], R["darkwood"]
    steel, kuro, ink = R["steel"], R["kuro"], R["ink"]

    # Ground contact shadow along south car floor (y=15)
    for x in range(1, 47):
        c.set(x, 15, ink[0] if 2 <= x <= 45 else ink[1])

    # 7 warm orange moquette priority seats across x=3..44 (7 * 6px = 42px)
    for idx in range(7):
        sx0 = 3 + idx * 6
        lit_zone = 1 if idx <= 2 else (0 if idx <= 4 else -1)

        # y=0: North-facing scalloped cushion front contour
        for dx in range(6):
            x = sx0 + dx
            if dx in (0, 5):
                c.set(x, 0, org[0])
            else:
                c.set(x, 0, red[1] if lit_zone >= 0 else org[0])

        # y=1..2: Plump sunlit warm-orange knee bolster
        for dx in range(6):
            x = sx0 + dx
            if dx == 5:
                c.set(x, 1, org[2])
                c.set(x, 2, org[1])
            elif dx == 0:
                c.set(x, 1, org[4] if lit_zone >= 0 else org[3])
                c.set(x, 2, org[4] if lit_zone >= 0 else org[3])
            elif dx in (1, 2):
                c.set(x, 1, org[5] if lit_zone >= 0 else org[4])
                c.set(x, 2, org[4] if lit_zone >= 0 else org[3])
            else:
                c.set(x, 1, yel[4] if (dx == 3 and lit_zone > 0) else org[4])
                c.set(x, 2, org[3] if lit_zone >= 0 else rt[3])

        # y=3..5: Contoured priority seat cushion pan with woven safety-motif jacquard
        for y in range(3, 6):
            for dx in range(6):
                x = sx0 + dx
                if dx == 5:
                    c.set(x, y, org[1] if y < 5 else org[0])
                elif dx == 0:
                    c.set(x, y, org[4] if y == 3 else org[3])
                else:
                    # Subtle woven cream/amber priority-seat diagonal jacquard dots
                    if dx == 2 and y == 4:
                        col = yel[5] if lit_zone >= 0 else yel[4]
                    elif dx == 3 and y == 3:
                        col = cream[5] if (idx % 2 == 0) else org[5]
                    elif y == 5:
                        col = red[2] if dx >= 3 else rt[3]
                    else:
                        col = org[3] if (dx <= 2 and lit_zone >= 0) else rt[4]
                    c.set(x, y, col)

        # y=6: Deep upholstered seat-to-backrest tuck crease
        for dx in range(6):
            x = sx0 + dx
            c.set(x, 6, org[0] if dx in (4, 5) else red[1])

        # y=7..8: Classic JR Priority Seat white/ivory antimacassar headrest cover + orange piping
        for dx in range(6):
            x = sx0 + dx
            if dx == 5:
                c.set(x, 7, cha[3])
                c.set(x, 8, org[2])
            elif dx == 0:
                c.set(x, 7, org[4])
                c.set(x, 8, org[4] if lit_zone >= 0 else org[3])
            else:
                c.set(x, 7, white[6] if (dx <= 2 and lit_zone >= 0) else cream[6])
                c.set(x, 8, cream[5] if dx <= 2 else kinari[3])

        # y=9..14: South-facing warm dark bronze-mahogany rear backrest shell & heater vents
        for dx in range(6):
            x = sx0 + dx
            c.set(x, 9, dw[0])

            if dx == 5:
                c.vline(x, 10, 12, dw[1])
            elif dx == 0:
                c.set(x, 10, cha[3] if lit_zone >= 0 else cha[2])
                c.set(x, 11, cha[4] if lit_zone >= 0 else cha[3])
                c.set(x, 12, cha[2])
            else:
                c.set(x, 10, wood[2] if dx <= 2 else cha[2])
                c.set(x, 11, cha[3] if dx <= 3 else wood[2])
                c.set(x, 12, dw[2] if dx >= 3 else cha[1])

            # y=13: Under-seat heater louver grille
            if dx in (0, 5):
                c.set(x, 13, dw[1])
            else:
                c.set(x, 13, steel[3] if (dx % 2 == 1) else dw[0])

            c.set(x, 14, dw[0])

    # Left & right partitions with yellow-amber priority grab-rail sleeves
    _draw_sleeve_partitions(c, priority=True)

    return c.save("jp-ogv2-in-st-priority-seat-s.png")


# =============================================================================
# 4. jp-ogv2-in-st-office-window.png (32x32, 2x2) - Station Office Window
# =============================================================================
def gen_office_window() -> Path:
    c = Canvas(32, 32)
    steel, cw, white, kuro, ink = R["steel"], R["coolwhite"], R["white"], R["kuro"], R["ink"]
    glass, tile = R["glass"], R["tile"]
    grn, teal, blue, navy, red, yel = R["green"], R["teal"], R["blue"], R["navy"], R["red"], R["yellow"]
    cream, cedar, wood, dw = R["cream"], R["cedar"], R["wood"], R["darkwood"]

    # --- Upper Section (y=0..16, x=0..31): 2-Bay Station Ticket Office Glass Window ---
    # Top brushed aluminum wall-frame cap (y=0)
    c.hline(0, 31, 0, steel[2])
    c.hline(1, 29, 0, cw[4])
    c.set(30, 0, steel[4]); c.set(31, 0, kuro[1])

    # JR Ticket Office ("Midori-no-madoguchi") green transom stripe at y=1 + steel trim y=2
    c.set(0, 1, kuro[1]); c.set(31, 1, kuro[0])
    c.set(1, 1, steel[5]); c.set(30, 1, steel[3])
    for x in range(2, 30):
        c.set(x, 1, grn[4] if x < 16 else grn[3])
    # Non-text graphic station window emblem squares on green header
    c.set(4, 1, white[6]); c.set(5, 1, grn[5]); c.set(7, 1, white[5])

    c.set(0, 2, kuro[1]); c.set(31, 2, kuro[0])
    c.hline(1, 30, 2, steel[4])
    c.hline(1, 15, 2, steel[5])

    # Vertical window frame stiles & center mullion (y=3..16)
    c.vline(0, 3, 16, kuro[1])
    c.vline(1, 3, 15, steel[5])
    c.vline(2, 3, 15, steel[3])
    c.vline(15, 3, 15, steel[5])   # center mullion lit left
    c.vline(16, 3, 15, steel[2])   # center mullion shaded right
    c.vline(29, 3, 15, steel[3])
    c.vline(30, 3, 15, steel[2])
    c.vline(31, 3, 16, kuro[0])

    # Interior office room depth behind Left Glass (x=3..14, y=3..15) & Right Glass (x=17..28, y=3..15)
    for px0, px1 in [(3, 14), (17, 28)]:
        for y in range(3, 16):
            for x in range(px0, px1 + 1):
                if y == 3:
                    col = glass[0]
                elif y <= 6:
                    col = glass[1] if ((x + y) % 3 != 0) else tile[1]
                elif y <= 11:
                    col = tile[2] if y <= 9 else glass[2]
                else:
                    # Interior office desk plane visible behind lower glass
                    col = tile[1] if y == 12 else glass[1]
                c.set(x, y, col)

    # Left pane interior silhouette: Attendant computer terminal & desk lamp shadow
    c.rect(4, 7, 8, 10, kuro[1])
    c.rect(5, 8, 7, 9, tile[3])     # faint glowing monitor screen behind glass
    c.set(5, 8, teal[2])
    c.vline(6, 11, 12, kuro[1])     # monitor stand
    c.rect(4, 12, 13, 15, kuro[1])  # interior desk silhouette
    c.hline(4, 12, 12, tile[2])

    # Right pane interior silhouette: Filing shelf & stacked ledger documents behind glass
    c.rect(19, 6, 27, 11, tile[1])
    # Dimmed binder spines (blue, red, cream) behind tinted glass
    c.vline(20, 7, 10, blue[2])
    c.vline(21, 7, 10, glass[3])
    c.vline(22, 7, 10, red[1])
    c.rect(23, 8, 26, 11, cream[2])  # stacked document tray
    c.hline(23, 26, 8, cream[3])
    c.rect(18, 12, 27, 15, kuro[1])
    c.hline(18, 27, 12, tile[2])

    # Crisp diagonal glass specular reflections on both panes
    for gx, gy, gcol in [
        (4, 4, glass[6]), (5, 4, glass[5]), (4, 5, glass[5]), (5, 6, glass[4]), (6, 5, glass[4]),
        (4, 8, glass[4]), (5, 7, glass[5]),
        (18, 4, glass[6]), (19, 4, glass[5]), (18, 5, glass[5]), (19, 6, glass[4]), (20, 5, glass[4]),
        (18, 8, glass[4]), (19, 7, glass[5]),
    ]:
        c.set(gx, gy, gcol)

    # Circular stainless-steel voice speaking ports ("가운데 말하는 구멍") + arched pass-slots
    for cx in (8, 22):
        # 4x4 circular silver speaking louver at x=cx..cx+3, y=9..12
        c.hline(cx + 1, cx + 2, 9, cw[5])
        c.hline(cx + 1, cx + 2, 12, steel[3])
        c.vline(cx, 10, 11, steel[5])
        c.vline(cx + 3, 10, 11, steel[3])
        # Perforated acoustic center holes
        c.set(cx + 1, 10, glass[0]); c.set(cx + 2, 10, steel[4])
        c.set(cx + 1, 11, steel[4]); c.set(cx + 2, 11, glass[0])

    # Central pass-through opening at base of glass above recessed counter dish (x=12..19, y=14..15)
    c.rect(12, 14, 14, 15, glass[0])
    c.rect(17, 14, 19, 15, glass[0])
    c.hline(12, 14, 13, steel[3])
    c.hline(17, 19, 13, steel[3])

    # Window bottom aluminum sill (y=16)
    c.hline(1, 30, 16, steel[5])
    c.hline(12, 19, 16, kuro[2])  # sill cutout over ticket slot

    # --- Lower Section (y=17..31, x=0..31): Light-Wood Counter, Tray, IC Card & Forms ---
    # 3/4 Bright Hinoki/Ash Wooden Counter Top (y=17..23, x=0..31)
    for y in range(17, 24):
        for x in range(32):
            if x == 0:
                c.set(x, y, wood[1])
            elif x == 31:
                c.set(x, y, wood[0])
            elif y == 17:
                # Shadow tuck beneath window sill
                c.set(x, y, cedar[2] if x < 16 else wood[2])
            elif y == 23:
                # Sunlit rounded bullnose front lip of wooden counter
                c.set(x, y, cream[6] if x < 18 else cedar[6])
            else:
                # Fine horizontal light-wood grain with top-left sunlit warmth
                grain = (x // 3 + y * 2) % 4
                if x + y < 34:
                    col = cream[5] if grain in (0, 1) else (cream[4] if grain == 2 else cedar[6])
                else:
                    col = cedar[6] if grain == 0 else (cream[4] if grain in (1, 2) else cedar[5])
                c.set(x, y, col)

    # Recessed Stainless Ticket/Cash Pass-Through Tray ("표 주고받는 홈", x=12..19, y=17..20)
    c.rect(12, 17, 19, 20, steel[1])
    c.hline(12, 19, 17, kuro[0])          # deep back shadow under window slot
    c.vline(12, 18, 20, cedar[3])         # wooden recess left bevel
    c.vline(19, 18, 20, wood[2])          # wooden recess right bevel
    c.hline(13, 18, 18, steel[2])         # sloped stainless dish upper
    c.hline(13, 18, 19, steel[4])         # brushed stainless dish bottom catching light
    c.set(14, 19, cw[4]); c.set(15, 19, steel[5])
    c.hline(12, 19, 20, cream[6])         # crisp sunlit front wood rim of recess

    # Paper Document / Application Form + Pen on Left Counter ("서류", x=3..10, y=18..22)
    c.rect(4, 18, 8, 21, white[6])
    c.hline(4, 8, 18, grn[3])             # green JR form header rule
    c.hline(5, 7, 19, cw[3])              # micro form line (no text)
    c.hline(5, 8, 20, white[4])
    c.hline(4, 8, 21, white[5])
    c.vline(9, 19, 21, cedar[4])          # 1px paper shadow on wood
    c.hline(5, 9, 22, cedar[4])
    # Ballpoint pen beside form (x=10, y=19..21)
    c.set(10, 19, navy[1]); c.set(10, 20, navy[3]); c.set(10, 21, cw[5])

    # Contactless IC Card Reader Pad + Green IC Card on Right Counter ("IC 카드", x=21..28, y=18..22)
    c.rect(21, 18, 27, 21, navy[1])       # dark blue IC touch terminal pad
    c.hline(21, 27, 18, kuro[1])
    c.set(22, 19, teal[5])                # glowing cyan/teal reader ready LED!
    c.vline(28, 19, 21, cedar[3])         # pad shadow on wood
    c.hline(22, 28, 22, cedar[3])
    # Green & White Suica/ICOCA IC Card resting at a slight angle on reader (x=23..26, y=19..20)
    c.set(23, 19, white[6]); c.set(24, 19, grn[5]); c.set(25, 19, grn[4]); c.set(26, 19, grn[4])
    c.set(23, 20, grn[4]);   c.set(24, 20, grn[3]); c.set(25, 20, yel[4]); c.set(26, 20, white[5])

    # Counter Front Vertical Architectural Apron (y=24..29, x=0..31)
    c.hline(0, 31, 24, wood[1])           # crisp overhang shadow under wooden counter lip
    c.set(0, 24, dw[0]); c.set(31, 24, dw[0])

    # Dual brushed white/steel station counter front panels (y=25..28)
    for y in range(25, 29):
        c.set(0, y, kuro[1])
        c.set(1, y, steel[4])
        c.set(15, y, steel[3])
        c.set(16, y, steel[4])
        c.set(30, y, steel[2])
        c.set(31, y, kuro[0])
        for px0, px1 in [(2, 14), (17, 29)]:
            for x in range(px0, px1 + 1):
                if y == 25:
                    col = white[5] if x < 20 else cw[4]
                elif y == 28:
                    col = cw[2]
                elif x == px0:
                    col = white[5]
                elif x == px1:
                    col = cw[2]
                else:
                    col = cw[4] if (x + y < 40) else cw[3]
                c.set(x, y, col)

    # Recessed dark steel kickbase (y=29) + customer-side floor contact shadow (y=30..31)
    c.hline(0, 31, 29, kuro[0])
    c.hline(2, 29, 29, kuro[1])
    c.hline(0, 31, 30, ink[0])
    c.hline(1, 30, 31, ink[1])

    return c.save("jp-ogv2-in-st-office-window.png")


# =============================================================================
# 5. jp-ogv2-in-st-timetable.png (32x32, 2x2) - Hanging LED Departure Board
# =============================================================================
def gen_timetable() -> Path:
    c = Canvas(32, 32)
    steel, cw, white, kuro, asp, ink = (
        R["steel"], R["coolwhite"], R["white"], R["kuro"], R["asphalt"], R["ink"]
    )
    org, grn, yel, teal, fol = R["orange"], R["green"], R["yellow"], R["teal"], R["foliage"]

    # --- Twin Short Ceiling Suspension Rods ("짧은 봉 둘로 위에서 매단다", y=0..3) ---
    for rx in (5, 24):
        # Ceiling mounting plate at y=0 (5px wide)
        c.set(rx - 1, 0, steel[2])
        c.set(rx, 0, steel[5])
        c.set(rx + 1, 0, cw[5])
        c.set(rx + 2, 0, steel[4])
        c.set(rx + 3, 0, kuro[1])
        # Cylindrical hanger rod y=1..3 (3px wide: rx..rx+2)
        for y in range(1, 4):
            c.set(rx, y, steel[2])
            c.set(rx + 1, y, white[6] if rx == 5 else cw[5])
            c.set(rx + 2, y, kuro[0])

    # --- 3/4 Top Anodized Aluminum Housing Plane (y=3..5, x=0..31) ---
    # y=3: Back-top chassis rim + rod mounting brackets
    c.hline(0, 30, 3, kuro[1])
    for rx in (5, 24):
        c.set(rx, 3, steel[4]); c.set(rx + 1, 3, cw[4]); c.set(rx + 2, 3, steel[2])

    # y=4: Visible 3/4 top deck of sign housing with cooling louver slots
    c.set(0, 4, kuro[1]); c.set(30, 4, kuro[2]); c.set(31, 4, kuro[0])
    for x in range(1, 30):
        if x in (10, 12, 18, 20):
            c.set(x, 4, kuro[2])  # recessed top heat-vent slots
        else:
            c.set(x, 4, steel[5] if x < 16 else steel[4])

    # y=5: Crisp sunlit front-top aluminum bezel lip
    c.set(0, 5, kuro[2]); c.set(30, 5, steel[3]); c.set(31, 5, kuro[0])
    for x in range(1, 30):
        c.set(x, 5, cw[5] if x < 15 else steel[6])

    # --- Main Sign Chassis & Recessed Dark-Glass LED Matrix (y=6..19, x=0..31) ---
    # 3/4 right-side housing depth wall (x=30..31, y=6..19)
    for y in range(6, 20):
        c.set(30, y, kuro[3] if y < 13 else kuro[2])
        c.set(31, y, kuro[0])

    # Front brushed dark-steel bezel (x=0..29, y=6..19)
    c.vline(0, 6, 19, kuro[0])
    c.vline(1, 6, 18, steel[3])
    c.vline(29, 6, 18, kuro[2])
    c.hline(1, 29, 6, kuro[0])   # anti-glare sun visor overhang shadow

    # Recessed dark glass LED matrix background (x=2..28, y=7..17) - zero #000000!
    for y in range(7, 18):
        for x in range(2, 29):
            c.set(x, y, asp[0] if ((x + y) % 4 != 0) else kuro[0])

    # Subtle horizontal structural divider mullion between Row 1 and Row 2 (y=12)
    c.hline(2, 28, 12, kuro[2])
    c.hline(3, 18, 12, kuro[3])

    def led_block(x0: int, x1: int, y0: int, y1: int, ramp: list[tuple[int, int, int, int]], alt_hi: tuple[int, int, int, int] | None = None) -> None:
        """Draw a glowing dot-matrix LED color cell with zero text characters."""
        hi = alt_hi if alt_hi is not None else ramp[5]
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                if yy == y0 and xx < x1:
                    col = hi if ((xx + yy) % 2 == 0) else ramp[4]
                elif yy == y1 and xx == x1:
                    col = ramp[2]
                elif (xx + yy) % 2 == 0:
                    col = ramp[4]
                else:
                    col = ramp[3]
                c.set(xx, yy, col)
        # Subtle 1px ambient glow spill onto adjacent dark glass
        if y0 - 1 >= 7:
            for xx in range(x0, x1 + 1):
                if c.get(xx, y0 - 1) in (asp[0], kuro[0]):
                    c.set(xx, y0 - 1, ramp[0])

    # --- Row 1 (y=8..10): Express / Rapid Departure Line (Green + Orange + Yellow + Green) ---
    led_block(3, 4, 8, 10, grn, fol[6])       # Track number cell (green)
    led_block(6, 10, 8, 10, org, yel[5])      # Rapid train type cell (vivid orange)
    # Segmented departure time color cells (yellow/amber, no digits)
    led_block(12, 13, 8, 10, yel)
    led_block(15, 16, 8, 10, yel)
    led_block(18, 18, 8, 10, org)
    # Destination & car-formation status cells (emerald/teal green)
    led_block(20, 22, 8, 10, grn, fol[6])
    led_block(24, 25, 8, 10, grn)
    led_block(27, 27, 8, 10, teal)

    # --- Row 2 (y=13..15): Local / Next Departure Line (Yellow + Green + Orange + Yellow) ---
    led_block(3, 4, 13, 15, yel)              # Track number cell (yellow)
    led_block(6, 10, 13, 15, grn, fol[6])     # Local train type cell (vivid green)
    # Segmented departure time color cells (orange)
    led_block(12, 13, 13, 15, org, yel[5])
    led_block(15, 16, 13, 15, org)
    led_block(18, 18, 13, 15, yel)
    # Destination & status cells (warm yellow & orange)
    led_block(20, 22, 13, 15, yel)
    led_block(24, 25, 13, 15, yel)
    led_block(27, 27, 13, 15, org)

    # Subtle diagonal glass sheen on dark bottom margin y=16..17
    c.set(4, 16, kuro[2]); c.set(5, 17, kuro[2]); c.set(22, 16, kuro[1])

    # Bottom chassis bezel (y=18..19) + subtle underside shadow (y=20)
    # y=21..31 intentionally remains 100% transparent so actors walk underneath!
    c.hline(1, 29, 18, kuro[4])
    c.hline(3, 25, 18, grn[2])    # subtle JR station green trim rule along lower chin
    c.set(27, 18, grn[4])         # power indicator LED dot
    c.hline(0, 30, 19, kuro[0])
    c.hline(1, 31, 20, ink[1])
    c.hline(3, 29, 20, ink[0])

    return c.save("jp-ogv2-in-st-timetable.png")


# =============================================================================
# 6. jp-ogv2-in-st-fare-map.png (48x32, 3x2) - Wall-Mounted Station Fare Map
# =============================================================================
def gen_fare_map() -> Path:
    c = Canvas(48, 32)
    steel, cw, white, conc, kuro, ink = (
        R["steel"], R["coolwhite"], R["white"], R["concrete"], R["kuro"], R["ink"]
    )
    grn, fol, teal, org, navy, glass = (
        R["green"], R["foliage"], R["teal"], R["orange"], R["navy"], R["glass"]
    )

    # --- 3/4 Wall-Mounted Backlit Lightbox Frame (x=0..47, y=0..18) ---
    # y=19..31 remains 100% transparent so 2-3 ticket vending machines sit cleanly below!
    # y=0: Visible 3/4 top housing plane
    c.set(0, 0, steel[2]); c.set(47, 0, kuro[1])
    for x in range(1, 47):
        c.set(x, 0, steel[5] if x < 30 else steel[4])

    # y=1: Crisp sunlit front-top aluminum bezel lip
    c.set(0, 1, steel[3]); c.set(47, 1, kuro[0])
    for x in range(1, 47):
        c.set(x, 1, white[6] if x < 24 else (cw[5] if x < 38 else steel[6]))

    # Side frame jambs & 3/4 right-side housing depth wall (y=2..17)
    c.vline(0, 2, 17, steel[2])
    c.vline(1, 2, 16, steel[5])
    c.vline(46, 2, 16, steel[3])
    c.vline(47, 2, 17, kuro[0])

    # y=2..3: Commuter Station Navy/Green Header Banner (non-text graphic blocks)
    for y in (2, 3):
        for x in range(2, 46):
            c.set(x, y, navy[3] if (y == 2 and x < 28) else navy[2])
    # Green JR symbol badge on header left + gray/white graphic bars (zero text!)
    c.rect(3, 2, 5, 3, grn[4])
    c.set(3, 2, fol[6])
    c.hline(7, 14, 2, white[6])
    c.hline(16, 21, 2, cw[4])
    c.hline(38, 44, 2, cw[3])

    # --- Backlit Luminous White Acrylic Map Face (x=2..45, y=4..16) ---
    for y in range(4, 17):
        for x in range(2, 46):
            if y == 4:
                # Subtle canopy shadow under header frame
                col = cw[4] if x < 30 else cw[3]
            elif y == 16:
                col = white[4] if x > 28 else white[5]
            else:
                # Soft backlit acrylic gradient + pale geographic river band around x=31..33
                if x - (y // 3) in (30, 31):
                    col = glass[6]
                elif x + y < 38:
                    col = white[6]
                else:
                    col = white[5]
            c.set(x, y, col)

    # Mini Fare-Zone Legend Key Box in upper-right corner (x=35..44, y=5..7)
    c.rect(35, 5, 44, 7, cw[4])
    c.rect(36, 5, 43, 6, white[5])
    c.hline(36, 37, 5, fol[5]); c.hline(39, 42, 5, conc[3])
    c.hline(36, 37, 6, org[4]); c.hline(39, 42, 6, conc[3])

    # --- Transit Network Lines (Zero Text: 2 Green Main Lines + 1 Orange Branch Line) ---
    # 1) Orange Branch Line ("주황 지선"): runs along y=6 from x=5..20, then angles down to transfer hub x=23!
    c.hline(5, 20, 6, org[4])
    c.set(21, 6, org[3])
    c.set(21, 7, org[4]); c.set(22, 7, org[3])
    c.set(22, 8, org[4])

    # 3 White-Square Branch Stations along Orange Line (centers at x=7, 13, 19, y=6)
    for bx in (7, 13, 19):
        c.rect(bx - 1, 5, bx + 1, 7, org[1])
        c.set(bx, 6, white[6])  # crisp white square dot inside!
        # Tiny gray non-text station bar beside/above
        c.hline(bx + 2, bx + 3, 5, conc[3])

    # 2) Two Parallel Green Main Trunk Lines ("초록 노선 두 줄", spanning x=3..44):
    # Upper green line at y=9 (vivid commuter emerald) + 1px crisp white separation y=10
    # + Lower green line at y=11 (deep viridian/teal green)
    for x in range(3, 45):
        c.set(x, 9, fol[5] if x < 26 else grn[4])
        c.set(x, 10, white[6])
        c.set(x, 11, grn[3] if x < 26 else teal[3])

    # --- 7 Main White-Square Station Nodes ("역마다 흰 네모 점") + Gray Bars ("회색 막대") ---
    # 7 stations centered at sx = 5, 11, 17, 23 (major orange/green transfer!), 29, 35, 41
    station_xs = [5, 11, 17, 23, 29, 35, 41]
    for idx, sx in enumerate(station_xs):
        is_hub = (sx == 23)
        # Crisp 3x5 station interchange box (x=sx-1..sx+1, y=8..12) framing a bright white square core!
        border_top = org[2] if is_hub else grn[1]
        c.rect(sx - 1, 8, sx + 1, 12, kuro[1])
        c.hline(sx - 1, sx + 1, 8, border_top)
        # Bright pure-white interior square/bar ("흰 네모 점")
        c.vline(sx, 9, 11, white[6])
        if is_hub:
            # Slightly wider 4px major transfer hub at x=22..25 so orange branch docks cleanly
            c.rect(sx - 1, 8, sx + 2, 12, kuro[1])
            c.hline(sx - 1, sx + 1, 8, org[2])
            c.rect(sx, 9, sx + 1, 11, white[6])

        # Clean 2-tier non-text gray fare & station label bars ("회색 막대(글자 없음)") below each station
        bar_x0 = sx - 1
        bar_x1 = sx + 2 if is_hub else sx + 1
        c.hline(bar_x0, bar_x1, 14, conc[2] if (idx % 2 == 0) else steel[3])
        c.hline(bar_x0, bar_x0 + 1, 15, conc[4])

    # Bottom brushed aluminum frame rail (y=17) + crisp wall drop shadow (y=18)
    c.set(0, 17, kuro[1])
    for x in range(1, 47):
        c.set(x, 17, steel[4] if x < 24 else steel[3])
    c.set(47, 17, kuro[0])

    c.set(1, 18, ink[1]); c.set(47, 18, ink[1])
    c.hline(2, 46, 18, ink[0])

    return c.save("jp-ogv2-in-st-fare-map.png")


def main() -> None:
    funcs = [
        gen_long_seat_s,
        gen_pole,
        gen_priority_seat_s,
        gen_office_window,
        gen_timetable,
        gen_fare_map,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
