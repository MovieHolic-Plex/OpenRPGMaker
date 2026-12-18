#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c01_b10
(거실 생활 소품·쿠션·스툴·파티션 10종).

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha 0 or 255 (av=0), zero #000000 pixels
- Strict 3/4 orthographic perspective with Form-Class A/B/C physical depth
- Material-colored dark outlines and grounded bottom-right cast shadows
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c01-folding-screen (3x3 = 48x48, Class B)
#    3-panel arched oak-and-cane rattan folding room divider in gentle zig-zag
# ---------------------------------------------------------------------------
def gen_folding_screen() -> Path:
    c = Canvas(3, 3)  # 48x48
    cedar = R["cedar"]
    wood = R["wood"]
    straw = R["straw"]
    cream = R["cream"]
    yellow = R["yellow"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Panels:
    # Panel 1 (left, forward): x=4..16 (13px wide), y_top=6..y_bot=44
    # Panel 2 (center, stepped back 3px in zig-zag recess): x=17..30 (14px wide), y_top=3..y_bot=41
    # Panel 3 (right, forward): x=31..43 (13px wide), y_top=6..y_bot=44

    # Grounded zig-zag cast shadow beneath panels & feet
    c.rect(5, 43, 18, 45, sh)
    c.rect(17, 40, 32, 42, sh)
    c.rect(31, 43, 45, 45, sh)
    c.hline(6, 17, 44, sh2)
    c.hline(18, 30, 41, sh2)
    c.hline(32, 44, 44, sh2)

    def draw_panel(x0: int, x1: int, y_top: int, y_bot: int, recessed: bool) -> None:
        w = x1 - x0 + 1
        mid_x = (x0 + x1) / 2.0
        # Tone selection: sunlit forward vs shaded recessed fold
        out_c = wood[1] if not recessed else wood[0]
        top_hi = cedar[6] if not recessed else cedar[4]
        frame_hi = cedar[5] if not recessed else cedar[3]
        frame_mid = cedar[4] if not recessed else cedar[2]
        frame_sh = cedar[2] if not recessed else wood[2]

        # Arch curve offsets across panel width
        def arch_dy(x: int) -> int:
            nx = abs(x - mid_x) / (w / 2.0)
            if nx > 0.85:
                return 3
            if nx > 0.62:
                return 2
            if nx > 0.36:
                return 1
            return 0

        # Draw vertical oak stiles & arched top rail (slim 2px Class B 3/4 top edge)
        for x in range(x0, x1 + 1):
            ay = y_top + arch_dy(x)
            # Outer top contour + 2px slim 3/4 top thickness + front arch rail
            c.set(x, ay, out_c)
            c.set(x, ay + 1, top_hi if x < mid_x + 2 else frame_hi)
            c.set(x, ay + 2, frame_mid)
            c.set(x, ay + 3, frame_sh)
            # Fill body down to y_bot - 3 (above legs)
            for y in range(ay + 4, y_bot - 2):
                c.set(x, y, frame_mid)

        # Outer left & right stiles (2px wide each)
        for x, col_in, col_out in [
            (x0, out_c, out_c),
            (x0 + 1, frame_hi, frame_hi),
            (x1 - 1, frame_mid, frame_sh),
            (x1, out_c, out_c),
        ]:
            ay = y_top + arch_dy(x)
            for y in range(ay + 1, y_bot + 1):
                if y <= y_bot - 2 or x in (x0, x0 + 1, x1 - 1, x1):
                    c.set(x, y, col_out if x in (x0, x1) else col_in)

        # Bottom horizontal rail (above 2px legs)
        rail_y = y_bot - 3
        c.hline(x0 + 1, x1 - 1, rail_y - 1, frame_mid)
        c.hline(x0 + 1, x1 - 1, rail_y, frame_sh)
        c.hline(x0 + 2, x1 - 2, rail_y + 1, out_c)
        # Foot tips
        c.set(x0, y_bot, out_c)
        c.set(x0 + 1, y_bot, out_c)
        c.set(x1 - 1, y_bot, out_c)
        c.set(x1, y_bot, out_c)

        # Mid cross-rail separating upper cane window and lower carved kickboard
        mid_rail_y = y_bot - 12
        c.hline(x0 + 2, x1 - 2, mid_rail_y - 1, out_c)
        c.hline(x0 + 2, x1 - 2, mid_rail_y, frame_hi)
        c.hline(x0 + 2, x1 - 2, mid_rail_y + 1, frame_mid)
        c.hline(x0 + 2, x1 - 2, mid_rail_y + 2, out_c)

        # Upper arched cane rattan woven mesh window (warm golden cane weave, smooth contrast)
        r_hi = cream[5] if not recessed else cream[3]
        r_mid = straw[5] if not recessed else straw[3]
        r_dk = straw[3] if not recessed else straw[2]
        r_pore = cedar[3] if not recessed else wood[3]

        for x in range(x0 + 2, x1 - 1):
            ay = y_top + arch_dy(x) + 4
            # 1px inner rabbet shadow under arch and along left inner stile
            c.set(x, ay, frame_sh)
            for y in range(ay + 1, mid_rail_y - 1):
                if x == x0 + 2:
                    c.set(x, y, r_dk)
                    continue
                # Crisp warm cane mesh weave without harsh dark speckle
                p = ((x - x0) + (y - y_top)) % 2
                q = ((x - x0) * 3 + (y - y_top)) % 4
                if p == 0:
                    c.set(x, y, r_hi if (x + y) % 4 == 0 else r_mid)
                else:
                    c.set(x, y, r_pore if q == 1 else r_dk)

        # Lower kickboard: vertical fluted oak slats
        slat_top = mid_rail_y + 3
        slat_bot = rail_y - 2
        for x in range(x0 + 2, x1 - 1):
            dx = (x - (x0 + 2)) % 3
            for y in range(slat_top, slat_bot + 1):
                if y == slat_top:
                    c.set(x, y, frame_sh)
                elif dx == 0:
                    c.set(x, y, frame_hi)
                elif dx == 1:
                    c.set(x, y, frame_mid)
                else:
                    c.set(x, y, frame_sh)

    # Draw recessed center panel first, then forward left & right panels
    draw_panel(17, 30, 3, 41, recessed=True)
    draw_panel(4, 16, 6, 44, recessed=False)
    draw_panel(31, 43, 6, 44, recessed=False)

    # Brass double hinges joining panel 1<->2 (x=16..17) and panel 2<->3 (x=30..31)
    for hx in (16, 30):
        for hy in (14, 33):
            c.set(hx, hy, yellow[4])
            c.set(hx + 1, hy, yellow[3])
            c.set(hx, hy + 1, yellow[2])
            c.set(hx + 1, hy + 1, yellow[1])

    return c.save("mo2k-c01-folding-screen")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-floor-cushion-set (2x2 = 32x32, Class A)
#    Low round Korean/Japanese tea table flanked by indigo & mustard cushions
# ---------------------------------------------------------------------------
def gen_floor_cushion_set() -> Path:
    c = Canvas(2, 2)  # 32x32
    wood = R["wood"]
    fwood = R["floorwood"]
    cedar = R["cedar"]
    navy = R["navy"]
    blue = R["blue"]
    yellow = R["yellow"]
    orange = R["orange"]
    cream = R["cream"]
    white = R["white"]
    midori = R["midori"]
    green = R["green"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # --- 1) Low Round Soban / Chabudai Tea Table (center-back: x=7..24, y=2..18) ---
    # Floor shadow under low table
    c.ellipse_fill(16.0, 16.8, 7.8, 3.0, sh)
    c.ellipse_fill(16.2, 16.8, 6.5, 2.2, sh2)

    # Four short curved soban legs (rear legs higher/darker, front legs lower/brighter)
    # Rear legs
    c.rect(11, 13, 12, 15, wood[1])
    c.rect(19, 13, 20, 15, wood[1])
    # Front curved legs + stretcher
    for lx in (8, 22):
        c.set(lx, 13, wood[2])
        c.set(lx + 1, 13, wood[3])
        c.set(lx, 14, wood[1])
        c.set(lx + 1, 14, fwood[3])
        c.set(lx, 15, wood[1])
        c.set(lx + 1, 15, fwood[2])
        c.set(lx, 16, wood[0])
        c.set(lx + 1, 16, wood[1])
    c.hline(10, 21, 14, wood[1])

    # Table cylindrical front apron/rim thickness (2px beneath elliptical top)
    table_rows = [
        (2, 12, 19),
        (3, 10, 21),
        (4, 8, 23),
        (5, 7, 24),
        (6, 7, 24),
        (7, 7, 24),
        (8, 7, 24),
        (9, 8, 23),
        (10, 10, 21),
        (11, 12, 19),
    ]
    # Draw 2px front apron thickness shifted +1,+2 in y first
    for dy_off, col_ap in [(2, wood[1]), (1, fwood[1])]:
        for y, x0, x1 in table_rows:
            if y >= 6:
                for x in range(x0, x1 + 1):
                    c.set(x, y + dy_off, wood[1] if x in (x0, x1) else col_ap)

    # Crisp 3/4 Elliptical Tabletop (y=2..11 -> 10px deep Class A elliptical top!)
    for idx_r, (y, x0, x1) in enumerate(table_rows):
        next_x0, next_x1 = table_rows[idx_r + 1][1:] if idx_r + 1 < len(table_rows) else (99, -1)
        prev_x0, prev_x1 = table_rows[idx_r - 1][1:] if idx_r > 0 else (99, -1)
        for x in range(x0, x1 + 1):
            is_top_outline = (y == 2) or (x < prev_x0 and y <= 6) or (x > prev_x1 and y <= 6)
            is_side_outline = (x == x0 or x == x1) and y <= 8
            is_front_bevel = (y == 11) or (y >= 8 and (x < next_x0 or x > next_x1))
            if is_top_outline or is_side_outline:
                c.set(x, y, wood[1])
            elif is_front_bevel:
                c.set(x, y, cedar[5] if x <= 17 else cedar[4])
            elif y == 3 or (y == 4 and x <= 13):
                c.set(x, y, cedar[5])
            else:
                grain = ((y * 5 + x) % 8 == 0)
                if x + y <= 21:
                    c.set(x, y, fwood[4] if not grain else cedar[4])
                else:
                    c.set(x, y, fwood[3] if not grain else fwood[2])

    # Miniature Celadon Teapot & 2 Teacups on the low table
    # Teapot (x=12..15, y=4..8)
    c.rect(13, 5, 15, 7, midori[4])
    c.set(13, 5, midori[6])
    c.set(14, 4, cedar[5])  # lid knob
    c.set(12, 6, wood[2])   # side handle
    c.set(16, 6, midori[5]) # spout
    c.hline(13, 15, 8, wood[2])  # pot shadow on table
    # Cup 1 (x=18..19, y=5..6) & Cup 2 (x=17..18, y=8..9)
    c.set(18, 5, white[6]); c.set(19, 5, green[4])
    c.set(18, 6, white[4]); c.set(19, 6, white[3])
    c.set(10, 7, white[6]); c.set(11, 7, green[4])
    c.set(10, 8, white[4]); c.set(11, 8, white[3])

    # --- 2) Helper to draw plump Class-A square/rounded 3/4 floor cushion ---
    def draw_cushion(x0: int, y0: int, ramp: list, acc_hi: tuple, pip_c: tuple, tassel_c: tuple) -> None:
        # 13px wide (x0..x0+12) x 12px tall (y0..y0+11):
        #   - Top cushion plane: y0..y0+6 (7px deep 3/4 top)
        #   - Piped seam ridge: y0+7 (1px)
        #   - Plump front bolster face: y0+8..y0+10 (3px)
        #   - Soft dark contour + cast shadow: y0+11..y0+12
        # Cast shadow
        c.rect(x0 + 2, y0 + 10, x0 + 13, y0 + 12, sh)
        c.hline(x0 + 2, x0 + 12, y0 + 11, sh2)

        # Rounded cushion top + front block
        for dy in range(0, 11):
            y = y0 + dy
            inset = 1 if dy in (0, 10) else 0
            for dx in range(inset, 13 - inset):
                x = x0 + dx
                is_border = (
                    dy == 0
                    or dy == 10
                    or dx == inset
                    or dx == 12 - inset
                )
                if is_border:
                    c.set(x, y, ramp[0])
                elif dy <= 5:
                    # 3/4 Top surface (rows 1..5 inside top outline + row 6 front bevel = 6px inner + outline)
                    if dx + dy <= 5:
                        c.set(x, y, acc_hi)
                    elif dx <= 9 and dy <= 4:
                        c.set(x, y, ramp[4])
                    else:
                        c.set(x, y, ramp[3])
                elif dy == 6:
                    # Piped front top seam highlight
                    c.set(x, y, pip_c if 2 <= dx <= 10 else ramp[3])
                elif dy == 7:
                    # Cushion overhang crease
                    c.set(x, y, ramp[2])
                else:
                    # Plump front thickness (dy=8,9)
                    c.set(x, y, ramp[2] if dx < 7 else ramp[1])

        # Center tufted dimple & stitch folds on 3/4 top plane
        tx, ty = x0 + 6, y0 + 3
        c.set(tx, ty, ramp[1])
        c.set(tx - 1, ty, ramp[2])
        c.set(tx + 1, ty, acc_hi)
        c.set(tx, ty - 1, ramp[2])
        c.set(tx, ty + 1, acc_hi)
        # Subtle radiating fold creases
        c.set(tx - 2, ty - 1, ramp[3])
        c.set(tx + 2, ty + 1, ramp[3])
        # Corner tassels
        c.set(x0, y0 + 7, tassel_c)
        c.set(x0 + 12, y0 + 7, tassel_c)

    # Left plump Indigo floor cushion (x=1..13, y=17..28)
    draw_cushion(1, 17, navy, blue[4], blue[5], cream[5])
    # Right plump Mustard-Ochre floor cushion (x=18..30, y=17..28)
    draw_cushion(18, 17, yellow, yellow[5], cream[5], cream[6])

    return c.save("mo2k-c01-floor-cushion-set")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-basket-blanket (1x1 = 16x16, Class A)
#    Woven seagrass basket overflowing with folded chunky knit cream blanket
# ---------------------------------------------------------------------------
def gen_basket_blanket() -> Path:
    c = Canvas(1, 1)  # 16x16
    straw = R["straw"]
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    white = R["white"]
    kinari = R["kinari"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded cast shadow (bottom-right)
    c.hline(4, 13, 14, sh2)
    c.hline(5, 14, 15, sh)
    c.set(14, 13, sh)
    c.set(14, 14, sh)

    # Basket cylindrical body (x=2..13, y=5..14)
    # Top elliptical rim: y=3..7 (5px deep 3/4 elliptical opening)
    # Woven seagrass cylinder: y=6..13, rounded bottom at y=14
    for y in range(6, 15):
        x0, x1 = (3, 12) if y == 14 else (2, 13)
        for x in range(x0, x1 + 1):
            if y == 14 or x == x0 or x == x1:
                c.set(x, y, wood[1] if x >= 10 or y == 14 else straw[0])
                continue
            # Two-tone seagrass weave: natural straw upper (y<=10), warm cedar/earth base (y>=11)
            checker = (x + y) % 2 == 0
            if y <= 10:
                if x <= 5:
                    col = straw[4] if checker else straw[3]
                elif x <= 9:
                    col = straw[3] if checker else straw[2]
                else:
                    col = straw[2] if checker else straw[1]
            else:
                if x <= 5:
                    col = cedar[4] if checker else cedar[3]
                elif x <= 9:
                    col = cedar[3] if checker else cedar[2]
                else:
                    col = cedar[2] if checker else wood[2]
            c.set(x, y, col)

    # Side woven loop handles at x=1..2 and x=13..14 (y=5..7)
    c.set(1, 5, straw[0]); c.set(1, 6, straw[3]); c.set(1, 7, straw[0])
    c.set(14, 5, wood[1]); c.set(14, 6, straw[2]); c.set(14, 7, wood[1])

    # Back seagrass rim & dark interior cavity (y=3..7, x=3..12)
    c.hline(4, 11, 2, straw[0])
    c.hline(3, 12, 3, straw[3])
    c.rect(3, 4, 12, 6, wood[1])  # interior hollow
    # Front braided rim lip at y=7 (visible on right side x=8..12)
    c.hline(8, 12, 6, straw[4])
    c.hline(8, 12, 7, straw[1])

    # Overflowing folded chunky-knit cream blanket mounded in top & draping over front-left!
    # Blanket mound top (x=3..11, y=2..6 -> 5px deep chunky folded textile top)
    c.hline(5, 10, 1, kinari[1])
    c.hline(4, 10, 2, white[6])
    c.rect(3, 3, 11, 5, cream[5])
    # Top knit cable ribs & folds
    c.set(5, 3, white[6]); c.set(7, 3, white[6]); c.set(9, 3, cream[6])
    c.set(4, 4, cream[6]); c.set(6, 4, kinari[3]); c.set(8, 4, cream[6]); c.set(10, 4, kinari[2])
    c.set(11, 3, kinari[1]); c.set(11, 4, kinari[2]); c.set(11, 5, kinari[1])
    c.set(3, 2, kinari[1]); c.set(2, 3, kinari[1]); c.set(2, 4, kinari[1])

    # Draped blanket flap hanging over front-left rim (x=3..8, y=6..10)
    c.rect(4, 6, 7, 9, cream[5])
    c.vline(3, 6, 8, kinari[1])
    c.vline(8, 6, 8, kinari[1])
    c.hline(4, 7, 6, white[6])  # bright fold crest over basket rim
    c.set(5, 7, kinari[3]); c.set(7, 7, cream[4])
    c.set(4, 8, cream[6]); c.set(6, 8, kinari[3])
    c.hline(4, 7, 9, kinari[2])  # soft hem shadow
    c.set(4, 9, cream[4]); c.set(6, 9, cream[4])
    c.hline(4, 7, 10, cedar[2])  # cast shadow on basket weave below blanket hem

    return c.save("mo2k-c01-basket-blanket")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-stool-wooden (1x1 = 16x16, Class A)
#    Minimalist round birch 4-legged stool with crisp 5px top seat & angled legs
# ---------------------------------------------------------------------------
def gen_stool_wooden() -> Path:
    c = Canvas(1, 1)  # 16x16
    cedar = R["cedar"]
    cream = R["cream"]
    wood = R["wood"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded shadow connecting the 4 legs on the floor
    c.hline(4, 13, 14, sh)
    c.hline(5, 12, 13, sh)
    c.set(4, 14, sh2); c.set(12, 14, sh2); c.set(13, 14, sh2)

    # Rear two birch legs (stepped 2px higher & shaded darker for 3/4 depth: y=8..12)
    for rx in (5, 10):
        for y in range(8, 13):
            c.set(rx, y, wood[2])
            c.set(rx + (1 if rx == 5 else -1), y, wood[1])

    # Front two slightly angled L-bent birch legs (y=7..14)
    # Left front leg: x=3..4 at top -> x=2..3 at bottom
    for y in range(8, 15):
        lx = 3 if y < 11 else 2
        c.set(lx, y, wood[2])
        c.set(lx + 1, y, cedar[5] if y < 13 else cedar[4])
        if y == 14:
            c.set(lx, y, wood[1])
            c.set(lx + 1, y, wood[2])

    # Right front leg: x=11..12 at top -> x=12..13 at bottom
    for y in range(8, 15):
        rx = 11 if y < 11 else 12
        c.set(rx, y, cedar[4] if y < 13 else cedar[3])
        c.set(rx + 1, y, wood[1])
        if y == 14:
            c.set(rx, y, wood[2])
            c.set(rx + 1, y, wood[1])

    # Under-seat laminated birch rim & eave shadow (y=7..8 -> 2px front seat thickness)
    c.hline(3, 12, 7, cedar[3])
    c.set(3, 7, wood[2]); c.set(4, 7, cedar[4]); c.set(11, 7, cedar[2]); c.set(12, 7, wood[1])
    c.hline(3, 12, 8, wood[2])
    c.set(3, 8, wood[1]); c.set(12, 8, wood[1])

    # Crisp 5px Elliptical Round Birch Top Seat (y=2..6, x=2..13)!
    # Matches view34-guide "OK: seat top 5 + legs"
    rows = [
        (2, 5, 10),
        (3, 3, 12),
        (4, 2, 13),
        (5, 2, 13),
        (6, 3, 12),
    ]
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                c.set(x, y, wood[2] if x < 9 else wood[1])
            elif y == 6:
                # Crisp front seat bevel highlight
                c.set(x, y, cream[5] if x <= 9 else cedar[5])
            elif y == 3:
                c.set(x, y, cream[6] if x <= 8 else cream[5])
            else:
                # Smooth horizontal birch wood grain across seat top
                if y == 4 and 5 <= x <= 9:
                    c.set(x, y, cream[6])
                elif y == 5 and 6 <= x <= 10:
                    c.set(x, y, cream[4])
                else:
                    c.set(x, y, cream[5] if x <= 10 else cream[4])

    return c.save("mo2k-c01-stool-wooden")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-massage-chair (2x3 = 32x48, Class A)
#    Sculpted champagne-and-espresso full-body robotic massage chair
# ---------------------------------------------------------------------------
def gen_massage_chair() -> Path:
    c = Canvas(2, 3)  # 32x48
    cream = R["cream"]
    kinari = R["kinari"]
    dwood = R["darkwood"]
    wood = R["wood"]
    yellow = R["yellow"]
    kuro = R["kuro"]
    glass = R["glass"]
    green = R["green"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded floor cast shadow (y=43..46)
    c.rect(5, 43, 28, 46, sh)
    c.rect(7, 44, 26, 45, sh2)
    c.hline(8, 25, 46, sh)

    # Heavy recessed robotic base plinth (x=6..25, y=41..44)
    c.box(6, 41, 25, 44, kuro[0], kuro[2])
    c.hline(7, 24, 42, kuro[3])

    # --- Upper Capsule Hood (Class A 7px 3/4 top shell: y=3..9, x=6..25) ---
    hood_rows = [
        (3, 9, 22),
        (4, 7, 24),
        (5, 6, 25),
        (6, 6, 25),
        (7, 5, 26),
        (8, 5, 26),
        (9, 5, 26),
    ]
    for y, x0, x1 in hood_rows:
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0 or x == x1:
                c.set(x, y, cream[0])
            elif y <= 5:
                c.set(x, y, cream[6] if x < 17 else cream[5])
            elif y <= 7:
                c.set(x, y, cream[5] if x < 18 else cream[4])
            elif y == 8:
                # Front hood rim highlight
                c.set(x, y, cream[6] if x < 19 else cream[4])
            else:
                # Eave shadow above backrest cavity
                c.set(x, y, cream[1])

    # --- Capsule Outer Wing Walls & Espresso Quilted Backrest Cavity (y=10..23) ---
    for y in range(10, 24):
        # Left champagne capsule wing (x=5..7)
        c.set(5, y, cream[0])
        c.set(6, y, cream[5])
        c.set(7, y, cream[3])
        # Right champagne capsule wing (x=24..26)
        c.set(24, y, cream[3])
        c.set(25, y, cream[2])
        c.set(26, y, cream[0])
        # Interior espresso leather cavity (x=8..23)
        for x in range(8, 24):
            c.set(x, y, dwood[2])

    # Multi-pillow espresso leather headrest (x=10..21, y=10..15)
    c.box(10, 10, 21, 15, dwood[0], dwood[4])
    c.hline(11, 20, 11, wood[5])  # top pillow highlight
    c.rect(12, 12, 19, 14, dwood[3])  # ergonomic neck cradle
    c.hline(13, 18, 13, dwood[5])

    # Shoulder airbag bolsters (left x=8..10, right x=21..23, y=14..20)
    c.box(8, 14, 10, 20, dwood[0], dwood[3])
    c.vline(9, 15, 19, wood[4])
    c.box(21, 14, 23, 20, dwood[0], dwood[2])
    c.vline(22, 15, 19, dwood[4])

    # Quilted lumbar massage roller ribs (x=11..20, y=16..23)
    for ry in (16, 19, 22):
        c.hline(11, 20, ry, dwood[1])
        c.hline(11, 20, ry + 1, wood[4])
        if ry + 2 <= 23:
            c.hline(11, 20, ry + 2, dwood[3])
    # Center spine roller seam
    c.vline(15, 16, 23, dwood[1])
    c.vline(16, 16, 23, dwood[2])

    # --- Deep 3/4 Espresso Seat Cushion (y=23..29 -> 7px deep seat plane, x=9..22) ---
    c.box(9, 23, 22, 30, dwood[0], dwood[3])
    c.rect(10, 24, 21, 27, dwood[4])
    c.hline(10, 19, 24, wood[4])   # sunlit seat top
    c.hline(10, 21, 28, wood[5])   # front thigh bolster highlight
    c.hline(10, 21, 29, dwood[2])  # front bolster thickness

    # --- Sculpted Full-Body Capsule Side Armpods (Class A: 6px top y=19..24 + front y=25..38) ---
    for side, ax0, ax1 in [("L", 3, 8), ("R", 23, 28)]:
        # 6px 3/4 Armrest top plane (y=19..24)
        for y in range(19, 25):
            for x in range(ax0, ax1 + 1):
                if y == 19 or x == ax0 or x == ax1:
                    c.set(x, y, cream[0])
                elif y == 24:
                    c.set(x, y, cream[6] if side == "L" else cream[5])
                else:
                    # Inner espresso forearm slot
                    if (side == "L" and x in (6, 7)) or (side == "R" and x in (24, 25)):
                        c.set(x, y, dwood[3] if y < 22 else dwood[2])
                    else:
                        c.set(x, y, cream[5] if side == "L" else cream[4])

        # Armpod sculpted front/outer cowling (y=25..38)
        for y in range(25, 39):
            for x in range(ax0, ax1 + 1):
                if y == 38 or x == ax0 or x == ax1:
                    c.set(x, y, cream[0])
                elif y == 25:
                    c.set(x, y, cream[2])  # 1px eave shadow under armrest lip
                elif y == 31:
                    # Brushed gold/champagne accent trim strip
                    c.set(x, y, yellow[4] if x < ax1 - 1 else yellow[3])
                else:
                    if side == "L":
                        c.set(x, y, cream[5] if x <= ax0 + 2 else cream[3])
                    else:
                        c.set(x, y, cream[4] if x <= ax0 + 2 else cream[2])

    # Side Smart Touchscreen Remote Controller mounted on right armpod (x=26..30, y=14..19)
    c.vline(27, 18, 20, kuro[2])  # stalk
    c.box(25, 13, 30, 18, kuro[0], kuro[1])
    c.rect(26, 14, 29, 17, glass[2])
    c.set(26, 14, glass[6]); c.set(27, 14, glass[5])
    c.set(28, 15, green[4]); c.set(26, 16, yellow[4]); c.set(28, 16, glass[5])

    # --- Twin Calf & Footrest Ottoman Module (x=8..23, y=30..43) ---
    # Sleek espresso-and-charcoal sculpted legrest with outer champagne side cheeks
    c.box(8, 30, 23, 43, dwood[0], dwood[2])
    c.vline(8, 31, 41, cream[4])   # outer champagne cheek trim
    c.vline(23, 31, 41, cream[2])  # outer champagne cheek trim
    c.hline(9, 22, 30, dwood[1])   # knee hinge recess
    c.hline(9, 22, 31, dwood[4])   # upper calf bolster lip
    c.vline(15, 31, 42, dwood[3])  # sculpted espresso center divider
    c.vline(16, 31, 42, dwood[1])
    # Twin recessed calf & foot massage wells (left: x=10..14, right: x=17..21, y=32..42)
    for wx0, wx1 in [(10, 14), (17, 21)]:
        c.rect(wx0, 32, wx1, 42, dwood[0])
        # Quilted airbag calf rollers inside open U-channel
        c.vline(wx0, 32, 38, dwood[3])
        c.rect(wx0 + 1, 33, wx1 - 1, 37, dwood[2])
        c.hline(wx0 + 1, wx1 - 1, 35, dwood[1])
        c.vline(wx1, 32, 38, dwood[2])
        # Enclosed plush foot-massage toe hood at bottom (y=38..42)
        c.hline(wx0, wx1, 38, wood[4])
        c.rect(wx0, 39, wx1, 41, dwood[3])
        c.hline(wx0 + 1, wx1 - 1, 39, wood[3])
        c.hline(wx0, wx1, 42, cream[3])  # subtle champagne toe-bumper trim

    return c.save("mo2k-c01-massage-chair")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-diffuser-tray (1x1 = 16x16, Class B)
#    Small oval marble tray holding reed diffuser, lit pillar candle, mini dish
# ---------------------------------------------------------------------------
def gen_diffuser_tray() -> Path:
    c = Canvas(1, 1)  # 16x16
    white = R["white"]
    cwhite = R["coolwhite"]
    cream = R["cream"]
    yellow = R["yellow"]
    orange = R["orange"]
    glass = R["glass"]
    cedar = R["cedar"]
    straw = R["straw"]
    pink = R["pink"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded cast shadow under oval marble tray
    c.hline(3, 13, 14, sh2)
    c.hline(4, 14, 15, sh)
    c.set(14, 13, sh)

    # Oval White Carrara Marble Tray (x=1..14, y=8..14 -> 6px 3/4 oval bed + 1px front rim)
    tray_rows = [
        (8, 4, 11),
        (9, 2, 13),
        (10, 1, 14),
        (11, 1, 14),
        (12, 2, 13),
        (13, 3, 12),
    ]
    for y, x0, x1 in tray_rows:
        for x in range(x0, x1 + 1):
            if y == 8 or x == x0 or x == x1:
                c.set(x, y, cwhite[1])
            elif y == 13:
                # Front raised marble rim
                c.set(x, y, white[3] if x < 9 else cwhite[2])
            elif y == 12:
                # Top edge of front marble lip
                c.set(x, y, white[6] if x < 10 else white[5])
            else:
                # Subtle grey marble veining
                vein = (x + y * 2) in (25, 29)
                c.set(x, y, cwhite[3] if vein else (white[5] if x < 9 else white[4]))
    # Bottom contour of marble tray
    c.hline(4, 11, 14, cwhite[0])

    # Item 1 (Left, x=3..6): Reed Diffuser Apothecary Glass Bottle + Fanning Reeds
    # 3 crisp separated wooden reeds fanning at y=1..4
    c.set(2, 2, straw[5]); c.set(3, 3, cedar[5]); c.set(4, 4, cedar[4])  # left reed
    c.set(4, 1, straw[5]); c.set(4, 2, straw[4]); c.set(4, 3, cedar[5])  # center reed
    c.set(6, 2, straw[4]); c.set(5, 3, cedar[4]); c.set(5, 4, cedar[3])  # right reed
    # Brass collar neck (x=4..5, y=5)
    c.set(4, 5, yellow[5]); c.set(5, 5, yellow[3])
    # Frosted teal-glass bottle with amber fragrance oil inside (x=3..6, y=6..11)
    c.box(3, 6, 6, 11, glass[1], glass[4])
    c.set(4, 7, glass[6])   # glass specular glint
    c.set(5, 7, glass[5])
    c.rect(4, 8, 5, 10, yellow[3])  # golden fragrance oil visible through glass
    c.set(4, 8, yellow[4])

    # Item 2 (Center-Right, x=7..10): Lit Cream Pillar Candle
    # Warm glowing flame (y=3..5, x=8..9)
    c.set(8, 3, orange[4])
    c.set(8, 4, yellow[5]); c.set(9, 4, orange[4])
    c.set(8, 5, cream[6])   # bright wax pool around wick
    # Cream wax cylinder (x=7..10, y=6..11)
    c.hline(7, 10, 6, cream[6])  # elliptical candle top
    c.rect(7, 7, 10, 11, cream[4])
    c.vline(7, 7, 11, cream[5])  # sunlit left side
    c.vline(10, 7, 11, cream[2]) # shaded right side
    c.hline(7, 10, 11, cream[1]) # base contact on tray

    # Item 3 (Front-Right, x=10..13, y=10..12): Miniature Rose-Ceramic Ring Dish
    c.hline(11, 12, 10, pink[5])
    c.set(10, 11, pink[2]); c.set(11, 11, yellow[5]); c.set(12, 11, pink[4]); c.set(13, 11, pink[1])
    c.hline(11, 12, 12, pink[1])

    return c.save("mo2k-c01-diffuser-tray")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-globe-stand (1x2 = 16x32, Class C)
#    Floor-standing brass-meridian vintage world globe on turned walnut tripod
# ---------------------------------------------------------------------------
def gen_globe_stand() -> Path:
    c = Canvas(1, 2)  # 16x32
    teal = R["teal"]
    glass = R["glass"]
    straw = R["straw"]
    moss = R["moss"]
    yellow = R["yellow"]
    wood = R["wood"]
    dwood = R["darkwood"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded 3/4 elliptical cast shadow connecting the 3 tripod legs (y=28..30)
    c.ellipse_fill(8.5, 29.0, 5.2, 1.6, sh)
    c.hline(5, 12, 29, sh2)

    # --- Class C Turned Walnut Tripod Stand (y=15..29) ---
    # Rear 3rd leg stepped higher & darker in 3/4 depth (x=7..8, y=24..27)
    c.rect(7, 24, 8, 27, dwood[1])
    c.set(7, 27, dwood[0]); c.set(8, 27, dwood[0])

    # Turned walnut central baluster column (x=7..8, y=15..24)
    baluster = [
        (15, wood[5], wood[3]),   # top collar under brass gimbal
        (16, wood[3], dwood[2]),  # narrow neck
        (17, wood[6], wood[4]),   # wide turned bead (x=6..9)
        (18, wood[5], wood[3]),
        (19, wood[3], dwood[2]),  # spool waist
        (20, wood[5], wood[3]),   # lower baluster swell
        (21, wood[6], wood[4]),   # wide hub (x=6..9)
        (22, wood[4], dwood[3]),
        (23, wood[3], dwood[2]),  # tripod junction hub
    ]
    for y, cl, cr in baluster:
        c.set(7, y, cl)
        c.set(8, y, cr)
        if y in (17, 21):
            c.set(6, y, wood[4])
            c.set(9, y, dwood[2])

    # Brass stretcher ring at y=25
    c.hline(5, 10, 25, yellow[2])
    c.set(7, 25, yellow[4]); c.set(8, 25, yellow[3])

    # Two graceful cabriole front walnut tripod legs (y=23..29) + brass ferrule feet
    # Left front leg: x=6 -> x=3
    left_pts = [(6, 23), (5, 24), (4, 25), (4, 26), (3, 27), (3, 28)]
    for lx, ly in left_pts:
        c.set(lx, ly, wood[5])
        c.set(lx + 1, ly, wood[2])
    c.set(3, 29, yellow[4]); c.set(4, 29, yellow[2])  # brass foot tip

    # Right front leg: x=9 -> x=12
    right_pts = [(9, 23), (10, 24), (11, 25), (11, 26), (12, 27), (12, 28)]
    for rx, ry in right_pts:
        c.set(rx - 1, ry, wood[4])
        c.set(rx, ry, dwood[2])
    c.set(11, 29, yellow[4]); c.set(12, 29, yellow[2])  # brass foot tip

    # --- Brass Meridian Ring & Vintage Spherical World Globe (y=2..15) ---
    # Brass meridian outer C-ring curving from top axis (x=7, y=2) around right (x=13, y=4..12)
    # down to bottom gimbal cradle (x=7..8, y=14)
    meridian_pts = [
        (7, 2, yellow[5]), (8, 2, yellow[4]),
        (9, 2, yellow[5]), (10, 3, yellow[4]), (11, 3, yellow[4]),
        (12, 4, yellow[4]), (13, 5, yellow[3]), (13, 6, yellow[4]),
        (13, 7, yellow[3]), (13, 8, yellow[3]), (13, 9, yellow[2]),
        (13, 10, yellow[2]), (12, 11, yellow[2]), (12, 12, yellow[2]),
        (11, 13, yellow[3]), (10, 13, yellow[2]),
        (9, 14, yellow[3]), (8, 14, yellow[4]), (7, 14, yellow[4]), (6, 14, yellow[2]),
        (5, 13, yellow[2]),
    ]
    for mx, my, mc in meridian_pts:
        c.set(mx, my, mc)
    # Top brass finial knob (x=6, y=2)
    c.set(6, 2, yellow[5])

    # Spherical Globe (center=(7.0, 8.0), radius=4.8 -> x=2..11, y=3..12)
    # Continents mask in globe local coords for unmistakable vintage world map look
    continents = {
        # Americas / western landmass
        (4, 5), (5, 5), (4, 6), (5, 6), (5, 7), (5, 8), (6, 9), (5, 9), (5, 10),
        # Eurasia & Africa landmass
        (7, 4), (8, 4), (9, 4),
        (7, 5), (8, 5), (9, 5), (10, 5),
        (8, 6), (9, 6), (10, 6),
        (7, 7), (8, 7), (9, 7),
        (8, 8), (9, 8), (8, 9), (8, 10),
    }
    cx, cy, rad = 7.0, 8.0, 4.7
    for y in range(3, 14):
        for x in range(2, 13):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= rad:
                # Material-colored soft outline on sphere rim
                if dist > rad - 0.85:
                    c.set(x, y, teal[0] if (dx + dy) > 0 else teal[1])
                    continue
                # Lighting term (top-left light at (-0.65, -0.65))
                light = (-dx * 0.65 - dy * 0.65) / rad  # roughly -0.9..+0.9
                is_land = (x, y) in continents
                if is_land:
                    if light > 0.35:
                        c.set(x, y, straw[5])
                    elif light > -0.1:
                        c.set(x, y, moss[4])
                    elif light > -0.45:
                        c.set(x, y, moss[3])
                    else:
                        c.set(x, y, moss[1])
                else:
                    if light > 0.52:
                        c.set(x, y, glass[6])  # specular ocean sheen
                    elif light > 0.18:
                        c.set(x, y, teal[4])
                    elif light > -0.22:
                        c.set(x, y, teal[3])
                    else:
                        c.set(x, y, teal[1])

    # Subtle brass equator band glint across globe
    c.set(4, 8, straw[4]); c.set(10, 8, yellow[2])

    return c.save("mo2k-c01-globe-stand")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-trash-bin-modern (1x1 = 16x16, Class A)
#    Sleek brushed-steel rectangular smart trash bin with dark sensor lid
# ---------------------------------------------------------------------------
def gen_trash_bin_modern() -> Path:
    c = Canvas(1, 1)  # 16x16
    steel = R["steel"]
    kuro = R["kuro"]
    teal = R["teal"]
    green = R["green"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded cast shadow (bottom-right)
    c.hline(4, 13, 14, sh2)
    c.hline(5, 14, 15, sh)
    c.rect(13, 12, 14, 14, sh)

    # --- Class A 5px 3/4 Top Dark Sensor Lid (y=2..6, x=3..12) ---
    for y in range(2, 7):
        inset = 1 if y == 2 else 0
        for x in range(3 + inset, 13 - inset):
            if y == 2 or x == 3 + inset or x == 12 - inset:
                c.set(x, y, kuro[0])
            elif y == 6:
                # Crisp front edge of dark sensor lid
                c.set(x, y, kuro[4] if x <= 9 else kuro[3])
            else:
                # Matte charcoal sensor lid plane with butterfly split seam at y=4
                if y == 4 and 5 <= x <= 10:
                    c.set(x, y, kuro[1])
                else:
                    c.set(x, y, kuro[3] if x <= 8 else kuro[2])

    # Motion sensor IR window & glowing cyan/green smart LED on front of lid (y=5..6)
    c.set(6, 5, kuro[0]); c.set(7, 5, green[4]); c.set(8, 5, teal[5]); c.set(9, 5, kuro[0])

    # 1px lid collar & overhang shadow (y=7)
    c.hline(3, 12, 7, steel[1])
    c.set(3, 7, kuro[0]); c.set(12, 7, kuro[0])

    # --- Sleek Brushed Stainless-Steel Front Body (y=8..13, x=3..12) ---
    # Vertical cylindrical-corner brushed specular band at x=5..6
    col_map = {
        3: steel[0],
        4: steel[4],
        5: steel[6],  # specular brushed vertical highlight
        6: steel[5],
        7: steel[4],
        8: steel[4],
        9: steel[3],
        10: steel[2],
        11: steel[1],
        12: steel[0],
    }
    for y in range(8, 14):
        for x in range(3, 13):
            col = col_map[x]
            # Subtle brushed horizontal micro-sheen variation
            if y == 10 and x in (6, 7):
                col = steel[5]
            c.set(x, y, col)

    # Dark non-slip rubberized base trim (y=14, x=4..11)
    c.hline(4, 11, 14, kuro[0])
    c.set(3, 13, kuro[0]); c.set(12, 13, kuro[0])

    return c.save("mo2k-c01-trash-bin-modern")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-wall-intercom (1x1 = 16x16, Class B)
#    Flush-mounted modern Korean apartment smart home wallpad screen
# ---------------------------------------------------------------------------
def gen_wall_intercom() -> Path:
    c = Canvas(1, 1)  # 16x16
    steel = R["steel"]
    cwhite = R["coolwhite"]
    white = R["white"]
    kuro = R["kuro"]
    glass = R["glass"]
    navy = R["navy"]
    green = R["green"]
    yellow = R["yellow"]
    orange = R["orange"]
    teal = R["teal"]
    blue = R["blue"]
    sh = R["concrete"][0]

    # Subtle flush-mount wall drop shadow on bottom & right (1px)
    c.hline(2, 14, 13, sh)
    c.vline(14, 4, 13, sh)

    # Slim Class B flush brushed-silver wallpad housing (x=1..13, y=3..12)
    c.box(1, 3, 13, 12, steel[1], kuro[0])
    c.hline(2, 12, 3, cwhite[5])  # slim 1px sunlit top aluminum edge
    c.vline(1, 4, 11, steel[5])   # slim sunlit left aluminum edge
    c.vline(13, 4, 11, steel[2])  # slim shaded right aluminum edge
    c.hline(2, 12, 12, steel[4])  # brushed aluminum chin bar
    c.set(7, 12, blue[5])         # tiny status LED on chin

    # Inner black glass bezel (x=2..12, y=4..11)
    c.rect(2, 4, 12, 11, kuro[0])

    # Glowing Smart Home UI Touchscreen (x=3..9, y=5..10 -> 7x6 crisp display)
    c.rect(3, 5, 9, 10, navy[1])
    # Left Weather/Time hero widget card (x=3..5, y=5..8)
    c.rect(3, 5, 5, 8, glass[3])
    c.set(3, 5, glass[6]); c.set(4, 5, glass[5])  # clock/sky glint
    c.set(4, 6, yellow[5])                         # sunny weather icon
    c.hline(3, 5, 9, glass[4])                     # bottom status bar
    c.hline(3, 5, 10, navy[2])

    # Right 2x2 Smart Control Icon Grid (x=6..9, y=5..10)
    # Top-left icon: Front-door camera / visitor (green)
    c.rect(6, 5, 7, 6, green[3]); c.set(6, 5, green[5])
    # Top-right icon: Living room lights (warm amber)
    c.rect(8, 5, 9, 6, yellow[3]); c.set(8, 5, yellow[5])
    # Bottom-left icon: Heating / thermostat (coral orange)
    c.rect(6, 8, 7, 9, orange[3]); c.set(6, 8, orange[5])
    # Bottom-right icon: Elevator / energy (cyan teal)
    c.rect(8, 8, 9, 9, teal[3]); c.set(8, 8, teal[5])

    # Right Hardware Strip inside glass bezel (x=11, y=5..10)
    c.set(11, 5, glass[5])   # pinhole camera lens
    c.set(11, 7, teal[5])    # illuminated call/door unlock touch button
    c.set(11, 8, white[5])
    c.set(11, 10, steel[3])  # speaker mic dot

    return c.save("mo2k-c01-wall-intercom")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-tea-set-tray (1x1 = 16x16, Class B)
#     Rectangular walnut serving tray with teapot, 2 teacups, wagashi plate
# ---------------------------------------------------------------------------
def gen_tea_set_tray() -> Path:
    c = Canvas(1, 1)  # 16x16
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    midori = R["midori"]
    cream = R["cream"]
    white = R["white"]
    pink = R["pink"]
    moss = R["moss"]
    green = R["green"]
    sh = R["pavement"][0]
    sh2 = R["asphalt"][0]

    # Grounded cast shadow under rectangular walnut tray
    c.hline(2, 14, 14, sh2)
    c.hline(3, 15, 15, sh)
    c.vline(15, 6, 14, sh)

    # Rectangular Walnut Serving Tray (x=1..14, y=4..13)
    # Back raised rim (y=4)
    c.hline(2, 13, 4, wood[4])
    c.set(1, 4, dwood[1]); c.set(14, 4, dwood[1])
    # Recessed walnut tray bed (x=2..13, y=5..11)
    for y in range(5, 12):
        for x in range(2, 14):
            if y == 5 or x == 2:
                c.set(x, y, dwood[2])  # inner rim shadow
            else:
                grain = ((x + y * 2) % 5 == 0)
                c.set(x, y, wood[3] if not grain else dwood[4])
    # Side handle rails (x=1 and x=14, y=5..12)
    for y in range(5, 13):
        c.set(1, y, wood[5] if y != 8 else dwood[1])   # cutout grip at y=8
        c.set(14, y, wood[2] if y != 8 else dwood[0])
    # Front 2px raised walnut tray rim (y=12 top bevel, y=13 front thickness)
    c.hline(2, 13, 12, cedar[5])
    c.set(1, 12, wood[3]); c.set(14, 12, dwood[2])
    c.hline(1, 14, 13, dwood[2])
    c.set(1, 13, dwood[0]); c.set(14, 13, dwood[0])

    # --- 1) Top-Left: Round Celadon Ceramic Kyusu Teapot (x=2..8, y=2..8) ---
    # Plump teapot body (x=3..7, y=3..8)
    c.hline(4, 6, 3, midori[6])
    c.rect(3, 4, 7, 7, midori[4])
    c.set(3, 4, midori[5]); c.set(4, 4, midori[6])  # top-left ceramic sheen
    c.vline(7, 5, 7, midori[2])                     # shaded right curve
    c.hline(4, 6, 8, midori[1])                     # pot base
    c.set(5, 2, cedar[6])                           # wooden lid finial knob
    c.set(2, 5, cedar[5]); c.set(2, 6, wood[3])     # side kyusu wooden handle
    c.set(8, 5, midori[5])                          # pouring spout

    # --- 2) Top-Right: Matching Teacup #1 (x=10..12, y=4..6) ---
    c.set(10, 4, cream[6]); c.set(11, 4, green[3]); c.set(12, 4, cream[5])  # rim + green tea
    c.set(10, 5, midori[5]); c.set(11, 5, midori[4]); c.set(12, 5, midori[2])
    c.hline(10, 12, 6, dwood[1])

    # --- 3) Bottom-Right: Matching Teacup #2 (x=10..12, y=8..10) ---
    c.set(10, 8, cream[6]); c.set(11, 8, moss[4]); c.set(12, 8, cream[5])   # rim + green tea
    c.set(10, 9, midori[5]); c.set(11, 9, midori[4]); c.set(12, 9, midori[2])
    c.hline(10, 12, 10, dwood[1])

    # --- 4) Bottom-Left: Small White Porcelain Plate + Pink Sakura Wagashi (x=3..8, y=9..11) ---
    c.hline(4, 7, 9, white[5])
    c.hline(3, 8, 10, white[6])
    c.set(8, 10, white[3])
    c.hline(4, 7, 11, white[3])
    # Pink wagashi sweet + tiny matcha leaf on plate
    c.set(5, 9, pink[5]); c.set(6, 9, pink[4])
    c.set(5, 10, pink[4]); c.set(6, 10, pink[3])
    c.set(7, 9, green[4])

    return c.save("mo2k-c01-tea-set-tray")


# ---------------------------------------------------------------------------
# 4x Preview Contact Sheet Generator
# ---------------------------------------------------------------------------
def render_preview_4x(paths: list[Path]) -> Path:
    scale = 4
    pad = 20
    cell_w = 220
    cell_h = 240
    cols = 5
    rows = 2
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (42, 44, 56, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h

        # Card backdrop (checkerboard tile grid to inspect silhouette & alpha cleanly)
        draw.rectangle([ox + 4, oy + 4, ox + cell_w - 6, oy + cell_h - 6], fill=(54, 57, 72, 255), outline=(82, 86, 106, 255))

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        # Draw 16px-tile subtle grid box behind the 4x sprite
        gx = ox + (cell_w - up.width) // 2
        gy = oy + 16 + (180 - up.height) // 2
        for ty in range(0, up.height, 16 * scale):
            for tx in range(0, up.width, 16 * scale):
                chk = ((tx // (16 * scale)) + (ty // (16 * scale))) % 2 == 0
                bg = (64, 68, 84, 255) if chk else (58, 62, 78, 255)
                draw.rectangle([gx + tx, gy + ty, gx + tx + 16 * scale - 1, gy + ty + 16 * scale - 1], fill=bg)
        draw.rectangle([gx - 1, gy - 1, gx + up.width, gy + up.height], outline=(98, 104, 126, 255))

        sheet.alpha_composite(up, (gx, gy))

        short_id = p.stem.replace("mo2k-c01-", "")
        label = f"{short_id} ({sp.width}x{sp.height})"
        draw.text((ox + 12, oy + cell_h - 26), label, fill=(230, 232, 240, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        gen_folding_screen(),
        gen_floor_cushion_set(),
        gen_basket_blanket(),
        gen_stool_wooden(),
        gen_massage_chair(),
        gen_diffuser_tray(),
        gen_globe_stand(),
        gen_trash_bin_modern(),
        gen_wall_intercom(),
        gen_tea_set_tray(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
