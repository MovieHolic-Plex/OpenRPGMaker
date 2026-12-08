#!/usr/bin/env python3
"""
Blank-Slate 1-Pass Pixel Art Generator for Modern Objects 2,000
Category: c01_living_dining | Batch: c01_b09 (러그·홈카페·취미·반려동물 거실 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_to_rgba(c) for c in v] for k, v in data["ramps"].items()}


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ==============================================================================
# 1. mo2k-c01-rug-persian-lg (4x3 -> 64x48)
# Flat floor-layer warm rust-and-navy woven Persian living room rug with fringes
# ==============================================================================
def gen_rug_persian_lg() -> Path:
    c = Canvas(4, 3)  # 64x48
    aka = R["aka"]
    brick = R["brick"]
    cha = R["cha"]
    navy = R["navy"]
    tile = R["tile"]
    cream = R["cream"]
    kinari = R["kinari"]
    midori = R["midori"]
    straw = R["straw"]

    # Delicate woven fringes on left (x=1..2) and right (x=61..62), y=3..44
    for y in range(3, 45):
        knot_c = cream[2] if (y % 2 == 0) else kinari[2]
        if y % 5 == 2:
            knot_c = aka[3]
        c.set(2, y, knot_c)
        c.set(61, y, knot_c)
        # Wispy tassel tips with subtle 1px gaps so fringes read airy & delicate
        if y % 4 != 1:
            tip_c = cream[3] if (y % 3 == 0) else kinari[2]
            c.set(1, y, tip_c)
            c.set(62, y, tip_c)

    # Main flat woven carpet body: x=3..60 (58px), y=2..45 (44px) — zero vertical wall
    for y in range(2, 46):
        for x in range(3, 61):
            dx = min(x - 3, 60 - x)  # 0..28
            dy = min(y - 2, 45 - y)  # 0..21
            d = min(dx, dy)

            # Soft rounded corner 1px clip
            if dx == 0 and dy == 0:
                continue

            rx = abs(x - 31.5)
            ry = abs(y - 23.5)
            ix = int(rx)
            iy = int(ry)
            weave = (x + y) % 2

            if d == 0:
                # Flat overcast selvedge yarn
                col = aka[2] if weave == 0 else cha[3]
            elif d in (1, 2):
                # Outer navy guard stripe with subtle S-vine dots
                col = navy[2] if weave == 0 else tile[1]
                if d == 1 and ((x + y) % 4 == 0):
                    col = cream[2]
                elif d == 2 and ((x - y) % 4 == 0):
                    col = aka[4]
            elif d == 3:
                # Sand pin-stripe divider
                col = cream[2] if (x % 2 == 0) else straw[2]
            elif 4 <= d <= 7:
                # Wide cream/sand Herati main floral border
                col = cream[3] if weave == 0 else kinari[2]
                # Repeating blossom & sage leaf motif along perimeter
                p = x if dy < dx else y
                phase = p % 6
                mid_b = d in (5, 6)
                if mid_b and phase in (1, 2):
                    col = aka[4] if (d == 5 and phase == 1) else aka[3]
                elif (d in (4, 7)) and phase in (1, 2):
                    col = navy[3] if phase == 1 else aka[3]
                elif mid_b and phase == 4:
                    col = midori[4] if d == 5 else midori[3]
                elif d == 6 and phase == 5:
                    col = midori[3]
            elif d == 8:
                # Inner navy guard stripe with golden pearls
                col = cream[2] if ((x + y) % 3 == 0) else navy[2]
            else:
                # Inner warm rust field (x=12..51, y=11..36) with vintage abrash weave
                abrash = (y // 3 + x // 11) % 3
                if abrash == 0:
                    col = aka[3] if weave == 0 else brick[4]
                elif abrash == 1:
                    col = aka[4] if weave == 0 else aka[3]
                else:
                    col = brick[4] if weave == 0 else cha[4]

                # Corner spandrels (4 inner corners)
                cdist = (dx - 9) + (dy - 9)
                if cdist <= 7:
                    if cdist == 7:
                        col = cream[3] if weave == 0 else cream[2]
                    elif cdist >= 4:
                        col = navy[2] if weave == 0 else navy[3]
                        if (dx + dy) % 3 == 0:
                            col = midori[4]
                    else:
                        col = cream[2] if cdist == 2 else aka[4]

                # Central multi-lobed Persian medallion + horizontal finials
                m = rx * 0.72 + ry * 1.02
                on_finial = (ry <= 2.0 and 11.5 <= rx <= 16.0)
                if on_finial:
                    if ry <= 1.0 and 12.5 <= rx <= 14.8:
                        col = cream[3] if ix == 13 else navy[3]
                    else:
                        col = cream[2] if weave == 0 else navy[2]
                elif m <= 10.6:
                    if m >= 9.3:
                        # Scalloped sand border around medallion
                        col = cream[3] if ((ix + iy) % 2 == 0) else cream[2]
                    elif m >= 5.4:
                        # Deep navy medallion body with symmetric floral petals
                        col = navy[2] if weave == 0 else navy[3]
                        if (ix in (4, 5) and iy in (2, 3)) or (ix in (2, 3) and iy in (4, 5)):
                            col = aka[4] if weave == 0 else cream[3]
                        elif (ix == 6 and iy <= 1) or (iy == 5 and ix <= 1):
                            col = midori[4]
                    elif m >= 2.6:
                        # Inner golden-sand 8-point rosette
                        col = cream[3] if weave == 0 else straw[3]
                        if ix == iy:
                            col = midori[3]
                    else:
                        # Center jewel knot
                        col = cream[3] if (ix == 0 and iy == 0) else aka[4]
                elif cdist > 7:
                    # Delicate scattered Herati field blossoms in open rust space
                    if (ix in (12, 13) and iy in (6, 7)):
                        col = midori[4] if (ix == 12 and iy == 6) else cream[2]
                    elif (ix == 7 and iy in (8, 9)):
                        col = cream[2] if iy == 8 else navy[3]
                    elif (ix in (16, 17) and iy == 3):
                        col = midori[3] if ix == 17 else cream[2]

            c.set(x, y, col)

    return c.save("mo2k-c01-rug-persian-lg")


# ==============================================================================
# 2. mo2k-c01-rug-checker-mod (3x2 -> 48x32)
# Flat floor-layer cream-and-sage plush checkerboard tufted living room rug
# ==============================================================================
def gen_rug_checker_mod() -> Path:
    c = Canvas(3, 2)  # 48x32
    cream = R["cream"]
    midori = R["midori"]

    row_bounds = [(3, 8), (9, 15), (16, 22), (23, 28)]

    def check_idx(x: int, y: int) -> tuple[int, int]:
        col_i = max(0, min(5, (x - 3) // 7))
        row_i = 0
        for idx, (y0, y1) in enumerate(row_bounds):
            if y <= y1:
                row_i = idx
                break
        return col_i, row_i

    # Flat tufted carpet footprint: x=2..45, y=2..29 (zero vertical box wall)
    for y in range(2, 30):
        for x in range(2, 46):
            dx = min(x - 2, 45 - x)
            dy = min(y - 2, 29 - y)
            if dx == 0 and dy == 0:
                continue  # Soft rounded corners

            ci, ri = check_idx(x, y)
            is_cream = ((ci + ri) % 2 == 0)

            # Whipped yarn binding border
            if x in (2, 45) or y in (2, 29):
                if is_cream:
                    c.set(x, y, cream[2] if ((x + y) % 2 == 0) else cream[1])
                else:
                    c.set(x, y, midori[3] if ((x + y) % 2 == 0) else midori[4])
                continue

            # Local coordinates within this check square
            lx = (x - 3) - ci * 7
            y0, y1 = row_bounds[ri]
            ly = y - y0

            # High-pile bouclé tufted texture (soft low contrast)
            tuft_hash = ((x * 7 + y * 13) ^ (x * 3)) % 7
            if is_cream:
                base = cream[4]
                if lx == 0 or ly == 0:
                    col = cream[3]  # Subtle carved tuft groove
                elif tuft_hash in (0, 1):
                    col = cream[5]
                elif tuft_hash == 2:
                    col = cream[3]
                else:
                    col = base
            else:
                base = midori[5]
                if lx == 0 or ly == 0:
                    col = midori[4]  # Subtle carved tuft groove
                elif tuft_hash in (0, 1):
                    col = midori[6]
                elif tuft_hash == 2:
                    col = midori[4]
                else:
                    col = base

            c.set(x, y, col)

    return c.save("mo2k-c01-rug-checker-mod")


# ==============================================================================
# 3. mo2k-c01-rug-jute-round (2x2 -> 32x32)
# Flat floor-layer braided natural-jute circular rug with concentric texture
# ==============================================================================
def gen_rug_jute_round() -> Path:
    c = Canvas(2, 2)  # 32x32
    straw = R["straw"]
    cedar = R["cedar"]
    earth = R["earth"]
    cream = R["cream"]

    cx, cy = 15.5, 15.5
    rx, ry = 14.2, 13.2  # Clean smooth 3/4 floor ellipse, zero vertical cylinder wall

    for y in range(32):
        for x in range(32):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if r > 1.0:
                continue

            theta = math.atan2(ny, nx)
            if r >= 0.915:
                # Outer braided jute trim cord
                ang_idx = int(((theta + math.pi) / (2 * math.pi)) * 28)
                col = earth[1] if (ang_idx % 2 == 0) else straw[2]
                c.set(x, y, col)
                continue

            # Concentric coiled jute rings (7 rings across radius)
            ring_f = r * 7.2
            ring = int(ring_f)
            frac = ring_f - ring
            spokes = max(10, ring * 8)
            ang_step = int(((theta + math.pi) / (2 * math.pi)) * spokes + (ring % 2) * 0.5)

            if r < 0.14:
                # Tight center spiral rosette
                col = straw[3] if ((x + y) % 2 == 0) else cedar[3]
            elif frac < 0.18:
                # Coiled seam stitch between concentric braids
                col = straw[2] if (ang_step % 2 == 0) else earth[1]
            else:
                if ring in (2, 5):
                    col = cream[3] if (ang_step % 2 == 0) else straw[4]
                elif ring == 4:
                    col = cedar[4] if (ang_step % 2 == 0) else earth[2]
                else:
                    col = straw[4] if (ang_step % 3 == 0) else (straw[3] if (ang_step % 3 == 1) else straw[2])

            c.set(x, y, col)

    return c.save("mo2k-c01-rug-jute-round")


# ==============================================================================
# 4. mo2k-c01-piano-upright (3x3 -> 48x48, Class A)
# Glossy ebony-black upright piano with sheet music, ivory keys, brass pedals & bench
# ==============================================================================
def gen_piano_upright() -> Path:
    c = Canvas(3, 3)  # 48x48
    kuro = R["kuro"]
    steel = R["steel"]
    cream = R["cream"]
    white = R["white"]
    yellow = R["yellow"]
    red = R["red"]
    stone = R["stone"]
    asphalt = R["asphalt"]

    # 1. Grounded opaque floor shadows (top-left light -> right-down projection)
    c.rect(4, 35, 46, 37, asphalt[0])
    c.rect(14, 45, 36, 47, asphalt[0])

    # 2. Main Upright Piano Body (x=3..44, vertical straight outer walls!)
    c.rect(3, 2, 44, 35, kuro[0])

    # Deep 3/4 Top Lid (y=2..8 -> 7px deep top + y=8 bevel + y=9 eave shadow)
    for y in range(3, 8):
        for x in range(4, 44):
            col = kuro[2]
            if y <= 4 and x <= 28:
                col = kuro[3]
            # Crisp diagonal glossy lacquer reflection streaks
            diag = x + y * 2
            if 16 <= diag <= 19 or 36 <= diag <= 38:
                col = kuro[4]
            if diag == 17:
                col = kuro[5]
            c.set(x, y, col)
    # Brass lid hinges along back
    c.hline(10, 11, 3, yellow[3])
    c.hline(36, 37, 3, yellow[3])
    # Front bevel edge & overhang shadow
    c.hline(4, 43, 8, kuro[5])
    c.hline(6, 24, 8, kuro[6])
    c.hline(4, 43, 9, kuro[0])

    # Upper Front Panel (y=10..18)
    c.rect(4, 10, 43, 18, kuro[1])
    # Left & right recessed beveled frames
    for px0, px1 in [(5, 14), (33, 42)]:
        c.rect(px0, 11, px1, 17, kuro[0])
        c.rect(px0 + 1, 12, px1 - 1, 16, kuro[2])
        c.hline(px0 + 1, px1 - 1, 16, kuro[3])
        # Subtle gloss glint
        c.set(px0 + 2, 13, kuro[4])
        c.set(px0 + 3, 12, kuro[4])

    # Music stand ledge & Open 2-Page Sheet Music Book (x=16..31, y=10..18)
    c.hline(15, 32, 18, kuro[3])
    c.set(18, 18, yellow[4])
    c.set(29, 18, yellow[4])
    # Left page & right page
    c.rect(17, 10, 23, 17, cream[6])
    c.rect(24, 10, 30, 17, cream[5])
    c.vline(23, 10, 17, cream[2])  # Center spine fold
    c.hline(17, 22, 10, cream[4])
    c.hline(25, 30, 10, cream[4])
    # Tiny musical staff lines & notes
    for sy in (12, 14, 16):
        c.hline(18, 22, sy, stone[3])
        c.hline(25, 29, sy, stone[3])
    for nx, ny in [(19, 12), (21, 14), (20, 16), (26, 12), (28, 14), (27, 15)]:
        c.set(nx, ny, kuro[1])

    # 3. Projecting Keybed, Side Cheeks & 88-Key Keyboard (y=19..26)
    # Left cheek block (x=3..6) & right cheek block (x=41..44) with mini 3/4 tops
    for cx0, cx1 in [(3, 6), (41, 44)]:
        c.rect(cx0, 19, cx1, 26, kuro[0])
        c.rect(cx0 + 1, 19, cx1 - 1, 22, kuro[3])
        c.hline(cx0 + 1, cx1 - 1, 23, kuro[5])
        c.rect(cx0 + 1, 24, cx1 - 1, 25, kuro[2])

    # Red keybed felt strip at y=20
    c.hline(7, 40, 20, red[2])

    # White ivory keys (x=7..40, y=21..24)
    for x in range(7, 41):
        is_seam = ((x - 7) % 2 == 1)
        c.set(x, 21, white[6])
        c.set(x, 22, white[6] if not is_seam else white[5])
        c.set(x, 23, cream[6] if not is_seam else white[4])
        c.set(x, 24, cream[4] if not is_seam else stone[4])

    # Black ebony sharp/flat keys in authentic 2-3 octave clusters (y=21..22)
    black_key_xs = [8, 10, 13, 15, 17, 20, 22, 25, 27, 29, 32, 34, 37, 39]
    for bx in black_key_xs:
        c.set(bx, 21, kuro[3])
        c.set(bx, 22, kuro[0])

    # Keybed front rail (y=25..26) with tiny gold brand script
    c.hline(4, 43, 25, kuro[2])
    c.hline(4, 43, 26, kuro[0])
    c.hline(23, 24, 25, yellow[4])

    # 4. Lower Soundboard, Toe Columns & 3 Brass Pedals (y=27..36)
    c.rect(4, 27, 43, 34, kuro[1])
    # Framed knee panel
    c.rect(9, 28, 38, 33, kuro[0])
    c.rect(10, 29, 37, 32, kuro[2])
    c.hline(10, 37, 32, kuro[3])
    # Left & right front support leg pillars
    for lx0, lx1 in [(4, 7), (40, 43)]:
        c.rect(lx0, 27, lx1, 36, kuro[0])
        c.rect(lx0 + 1, 27, lx1 - 1, 35, kuro[2])
        c.vline(lx0 + 1, 27, 35, kuro[3])
        c.hline(lx0 + 1, lx1 - 1, 36, yellow[2])  # Brass caster cup

    # Pedal lyre box & 3 gleaming brass pedals (100% visible above bench!)
    c.rect(19, 33, 28, 35, kuro[0])
    for px in (20, 23, 26):
        c.set(px, 34, yellow[3])
        c.set(px, 35, yellow[5])
        c.set(px, 36, yellow[4])

    # 5. Matching Padded Ebony Piano Bench in front (x=13..34, y=37..46)
    # Deep 5px tufted leather seat top (y=37..41)
    c.rect(13, 37, 34, 43, kuro[0])
    for y in range(38, 42):
        for x in range(14, 34):
            col = kuro[3] if (y <= 39 and x <= 27) else kuro[2]
            c.set(x, y, col)
    # Tufted leather button dimples
    for tx in (18, 23, 29):
        c.set(tx, 39, kuro[0])
        c.set(tx, 40, kuro[4])
    # Front cushion edge & bench apron with brass height knobs
    c.hline(14, 33, 42, kuro[4])
    c.hline(14, 33, 43, kuro[1])
    c.set(13, 42, yellow[3])
    c.set(34, 42, yellow[3])
    # Four vertical straight bench legs (front legs lower/brighter, rear legs higher/darker)
    c.rect(17, 44, 18, 45, kuro[0])
    c.rect(29, 44, 30, 45, kuro[0])
    for lx in (14, 32):
        c.rect(lx, 44, lx + 1, 46, kuro[0])
        c.vline(lx, 44, 45, kuro[3])
        c.vline(lx + 1, 44, 45, kuro[2])

    return c.save("mo2k-c01-piano-upright")


# ==============================================================================
# 5. mo2k-c01-guitar-stand-amp (1x2 -> 16x32, Class C)
# Warm spruce acoustic guitar resting on an A-frame stand beside vintage tweed amp
# ==============================================================================
def gen_guitar_stand_amp() -> Path:
    c = Canvas(1, 2)  # 16x32
    straw = R["straw"]
    yellow = R["yellow"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    kuro = R["kuro"]
    steel = R["steel"]
    cream = R["cream"]
    red = R["red"]
    asphalt = R["asphalt"]

    # Grounded shadows for amp (right-back) and guitar stand (left-front)
    c.rect(8, 26, 15, 27, asphalt[0])
    c.rect(1, 29, 10, 30, asphalt[0])

    # --- A. Vintage Tweed Practice Amp (x=8..14, y=14..26, strict 3/4 cube) ---
    c.rect(8, 14, 14, 25, straw[0])
    # 4px 3/4 top surface (y=14..17)
    c.rect(9, 15, 13, 17, straw[3])
    c.hline(9, 13, 15, straw[4])
    # Leather top handle + chrome control strip + glowing red jewel LED
    c.hline(10, 12, 15, kuro[1])
    c.hline(9, 12, 16, steel[4])
    c.set(10, 16, steel[6])
    c.set(13, 16, red[3])
    # Front tweed bevel (y=18) with dark corner protectors
    c.hline(9, 13, 18, yellow[4])
    c.set(8, 18, kuro[1])
    c.set(14, 18, kuro[1])
    # Woven oxblood-brown speaker grille (y=19..24)
    for y in range(19, 25):
        for x in range(9, 14):
            c.set(x, y, cha[2] if ((x + y) % 2 == 0) else cha[3])
    # Tiny silver diagonal amp badge
    c.set(11, 21, steel[5])
    c.set(12, 21, steel[4])
    # Bottom tweed lip & rubber feet
    c.hline(9, 13, 25, straw[2])
    c.set(9, 26, kuro[1])
    c.set(13, 26, kuro[1])

    # --- B. Acoustic Guitar on Black A-Frame Stand (x=0..10, y=1..29) ---
    # Rear stand neck cradle & rear foot
    c.hline(3, 6, 11, kuro[2])
    c.set(5, 28, kuro[1])

    # Headstock (x=4..6, y=1..5) + 6 silver tuning pegs
    c.rect(4, 1, 6, 5, darkwood[1])
    c.vline(5, 2, 4, darkwood[3])
    for py in (2, 4):
        c.set(3, py, steel[5])
        c.set(7, py, steel[5])

    # Ivory nut (y=6) + slender Rosewood neck & strings (y=6..13)
    c.rect(4, 6, 6, 13, darkwood[0])
    c.set(5, 6, cream[6])
    for y in range(7, 14):
        c.set(5, y, cream[3] if (y % 2 == 0) else darkwood[2])
        c.set(6, y, wood[2])

    # Figure-8 Warm Spruce Body (y=13..26) with 3/4 mahogany side depth on right
    body_rows = {
        13: (3, 7),
        14: (2, 8),
        15: (2, 8),
        16: (2, 8),
        17: (3, 7),  # Waist
        18: (2, 8),
        19: (1, 9),
        20: (1, 9),
        21: (1, 9),
        22: (1, 9),
        23: (1, 9),
        24: (1, 9),
        25: (2, 8),
        26: (3, 7),
    }
    for y, (x0, x1) in body_rows.items():
        # Mahogany 3/4 side rim thickness on right
        c.set(x1 + 1, y, wood[1] if y >= 22 else wood[2])
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (13, 26):
                c.set(x, y, wood[1])  # Wood binding outline
            else:
                # Warm honey Sitka spruce top shading
                if x <= 4 and y <= 20:
                    c.set(x, y, cedar[6])
                elif y <= 22:
                    c.set(x, y, cedar[5])
                else:
                    c.set(x, y, floorwood[4])

    # Soundhole & rosette (x=4..6, y=16..18) — clean dark acoustic soundhole
    c.hline(4, 6, 16, floorwood[3])
    c.rect(4, 17, 6, 18, darkwood[0])
    c.set(5, 16, darkwood[0])
    c.set(5, 14, cream[4])
    c.set(5, 15, cream[4])

    # Tortoiseshell teardrop pickguard (x=6..7, y=19..21)
    c.set(7, 18, aka[2])
    c.rect(6, 19, 7, 20, aka[1])
    c.set(7, 21, aka[1])

    # Rosewood bridge & crisp ivory saddle (x=3..7, y=22..23)
    c.hline(3, 7, 23, darkwood[1])
    c.hline(4, 6, 22, cream[6])

    # Front A-frame stand legs & padded bottom cradle hooks
    c.set(2, 26, kuro[3])
    c.set(3, 26, kuro[4])
    c.set(7, 26, kuro[3])
    c.set(8, 26, kuro[4])
    c.set(2, 27, kuro[2])
    c.set(8, 27, kuro[2])
    c.rect(1, 28, 2, 29, kuro[1])
    c.rect(8, 28, 9, 29, kuro[1])

    return c.save("mo2k-c01-guitar-stand-amp")


# ==============================================================================
# 6. mo2k-c01-cat-tower-wood (2x3 -> 32x48, Class C)
# Multi-level birch wood cat tree with sisal posts, clear acrylic bowl & top perch
# ==============================================================================
def gen_cat_tower_wood() -> Path:
    c = Canvas(2, 3)  # 32x48
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    cedar = R["cedar"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    straw = R["straw"]
    midori = R["midori"]
    glass = R["glass"]
    coolwhite = R["coolwhite"]
    stone = R["stone"]
    asphalt = R["asphalt"]

    def draw_sisal_post(x0: int, y0: int, y1: int, shaded: bool = False) -> None:
        # 4px cylindrical sisal rope post with horizontal coil grooves
        for y in range(y0, y1 + 1):
            coil = (y % 2 == 0)
            if shaded:
                c.set(x0, y, straw[0])
                c.set(x0 + 1, y, straw[2] if coil else straw[1])
                c.set(x0 + 2, y, straw[1])
            else:
                c.set(x0, y, straw[1])
                c.set(x0 + 1, y, straw[4] if coil else straw[3])
                c.set(x0 + 2, y, straw[3] if coil else straw[2])
                c.set(x0 + 3, y, straw[1])

    # 1. Grounded floor shadow
    c.rect(5, 45, 29, 46, asphalt[0])

    # 2. Birch Wood Base Plate (x=4..27, y=38..44, strict 3/4 flat board)
    c.rect(4, 38, 27, 44, wood[1])
    c.rect(5, 39, 26, 42, cream[4])
    c.hline(5, 24, 39, cream[5])
    c.hline(5, 26, 43, cream[6])  # Front bright chamfer
    c.hline(5, 26, 44, cedar[4])  # Birch thickness
    # Soft post contact shadows on base
    c.rect(7, 40, 11, 41, cedar[5])
    c.rect(16, 40, 25, 41, cedar[5])

    # 3. Rear-Center Sisal Post supporting the condo from behind (x=15..17, y=27..40)
    draw_sisal_post(15, 27, 40, shaded=True)

    # 4. Right Sisal Post lower & upper segments (x=21..24)
    draw_sisal_post(21, 37, 41)
    draw_sisal_post(17, 17, 26, shaded=True)  # Inner-right post supporting acrylic ring!

    # 5. Tier 1 — Right Birch Cat Condo Cube (x=15..28, y=26..37)
    c.rect(15, 26, 28, 37, wood[1])
    # 3/4 top of condo (y=27..29) + sage felt mat
    c.rect(16, 27, 27, 29, cream[4])
    c.rect(17, 27, 25, 28, midori[5])
    c.hline(16, 27, 30, cream[6])  # Front bevel
    # Front birch panel (y=31..36)
    c.rect(16, 31, 27, 36, cedar[6])
    c.vline(27, 31, 36, cedar[5])
    # Adorable cat-head silhouette entrance cutout (pointy cat ears at x=19, 24 on y=32!)
    c.set(19, 32, darkwood[1])
    c.set(24, 32, darkwood[1])
    c.rect(19, 33, 24, 36, darkwood[1])
    c.hline(20, 23, 36, kinari[3])  # Plush inner cushion visible inside condo!

    # 6. Left Main Tall Sisal Post (x=6..9, y=11..41)
    draw_sisal_post(6, 26, 41)

    # 7. Tier 2 — Mid-Left Stepping Platform (x=2..14, y=22..25)
    c.rect(2, 22, 14, 25, wood[1])
    c.set(2, 22, TRANSPARENT)
    c.set(14, 22, TRANSPARENT)
    c.rect(3, 23, 13, 24, cream[5])
    c.rect(4, 23, 12, 24, kinari[3])  # Cozy felt pad
    c.hline(3, 13, 25, cedar[4])

    # Upper segment of Left Tall Sisal Post rising from platform to top perch
    draw_sisal_post(6, 11, 23)

    # 8. Tier 3 — Right Clear Acrylic Space-Capsule Bowl (x=15..30, y=14..22)
    # Hemispherical clear acrylic bowl hanging below wooden ring (x=19..28, y=17..22)
    dome_widths = {17: (19, 28), 18: (19, 28), 19: (19, 28), 20: (20, 27), 21: (21, 26), 22: (22, 25)}
    for dy, (dx0, dx1) in dome_widths.items():
        for dx in range(dx0, dx1 + 1):
            if dx in (dx0, dx1) or dy == 22:
                c.set(dx, dy, glass[3])
            else:
                c.set(dx, dy, glass[4] if dy <= 19 else glass[3])
    # Crisp curved glass specular reflections on acrylic dome
    for gx, gy in [(20, 18), (20, 19), (21, 20), (22, 21)]:
        c.set(gx, gy, coolwhite[5])
    c.set(21, 18, glass[6])
    c.set(26, 20, glass[5])
    c.set(25, 21, glass[5])

    # Birch wood capsule ring deck anchored to the post at x=15..18 (x=15..30, y=14..17)
    c.rect(16, 14, 29, 17, wood[1])
    c.rect(15, 15, 30, 16, wood[1])
    c.rect(16, 15, 29, 16, cream[5])
    c.hline(17, 28, 17, cedar[4])
    # Inner recessed acrylic rim ellipse inside wooden ring
    c.hline(20, 27, 15, glass[5])
    c.hline(19, 28, 16, glass[6])

    # 9. Tier 4 — Cozy Top Plush Bolster Perch + Dangling Pom-Pom Toy (x=2..17, y=2..11)
    # Dangling toy cord & fluffy pom-pom ball
    c.vline(3, 11, 15, stone[3])
    c.rect(2, 16, 4, 18, kinari[2])
    c.set(2, 16, white[6])
    c.set(3, 16, white[6])
    c.set(3, 17, white[5])

    # Birch wood perch base plate (y=10..11)
    c.rect(3, 10, 16, 11, wood[1])
    c.hline(4, 15, 10, cream[5])
    c.hline(4, 15, 11, cedar[4])

    # Plump cream-bouclé bolstered top cat bed (x=2..17, y=2..9)
    for y in range(2, 10):
        for x in range(2, 18):
            if (x in (2, 17) and y in (2, 9)):
                continue
            if x in (2, 17) or y in (2, 9):
                c.set(x, y, kinari[0])  # Soft textile outline
            else:
                c.set(x, y, white[5] if y <= 5 else kinari[4])
    # Top bolster highlight & cozy recessed sleeping cushion
    c.hline(4, 15, 3, white[6])
    c.rect(5, 4, 14, 6, kinari[2])
    c.hline(5, 14, 6, kinari[3])
    c.hline(4, 15, 8, white[6])

    return c.save("mo2k-c01-cat-tower-wood")


# ==============================================================================
# 7. mo2k-c01-dog-bed-plush (2x1 -> 32x16, Class A)
# Bolstered oatmeal-and-navy plush dog bed with small squeaky bone toy inside
# ==============================================================================
def gen_dog_bed_plush() -> Path:
    c = Canvas(2, 1)  # 32x16
    navy = R["navy"]
    cream = R["cream"]
    kinari = R["kinari"]
    cedar = R["cedar"]
    red = R["red"]
    pink = R["pink"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(3, 14, 30, 15, asphalt[0])

    # Outer rectangular 3/4 bolster body (x=2..29, y=1..13, vertical straight sides!)
    for y in range(1, 14):
        for x in range(2, 30):
            if (x in (2, 29) and y in (1, 13)):
                continue
            c.set(x, y, navy[0])

    # Back bolster roll (x=3..28, y=2..4)
    c.hline(3, 28, 2, navy[4])
    c.hline(3, 28, 3, navy[3])
    c.hline(3, 28, 4, navy[2])
    # Subtle quilting seams along back bolster
    for qx in (9, 15, 22):
        c.vline(qx, 2, 4, navy[2])

    # Left & right side bolster arms (x=3..6 and x=25..28, y=3..12)
    for sx0, sx1 in [(3, 6), (25, 28)]:
        c.rect(sx0, 3, sx1, 9, navy[3])
        c.vline(sx0 if sx0 == 3 else sx0 + 1, 3, 8, navy[4])
        c.hline(sx0, sx1, 10, navy[4])  # Rounded bolster front roll highlight
        c.hline(sx0, sx1, 11, navy[2])
        c.hline(sx0, sx1, 12, navy[1])

    # Inner deep 3/4 oatmeal-fleece plush sleeping cushion (x=7..24, y=5..10 -> 6px deep!)
    for y in range(5, 11):
        for x in range(7, 25):
            fleece = cream[5] if ((x + y) % 3 != 0) else cream[4]
            if (x * 5 + y * 3) % 7 == 0:
                fleece = kinari[3]
            if y == 5 or x == 7:
                fleece = kinari[1]  # Soft tuck shadow under bolster
            c.set(x, y, fleece)

    # Lowered front step-in entry lip (x=7..24, y=11..12) + stitched leather brand tag
    c.hline(7, 24, 10, navy[1])
    c.hline(7, 24, 11, navy[3])
    c.hline(7, 24, 12, navy[2])
    c.hline(15, 16, 12, cedar[4])  # Cute tan leather brand patch

    # Vibrant coral-rose squeaky bone toy tucked inside on the right (x=16..22, y=7..9)
    c.hline(17, 21, 9, kinari[1])  # Toy contact shadow
    c.set(16, 7, pink[4])
    c.set(16, 9, red[3])
    c.set(17, 7, pink[5])
    c.hline(17, 21, 8, red[4])
    c.hline(18, 20, 8, pink[4])
    c.set(22, 7, pink[4])
    c.set(21, 7, pink[5])
    c.set(22, 9, red[3])

    return c.save("mo2k-c01-dog-bed-plush")


# ==============================================================================
# 8. mo2k-c01-homecafe-cart (2x2 -> 32x32, Class A)
# Compact oak home-cafe sideboard with espresso capsule machine, mugs & syrups
# ==============================================================================
def gen_homecafe_cart() -> Path:
    c = Canvas(2, 2)  # 32x32
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    white = R["white"]
    kuro = R["kuro"]
    steel = R["steel"]
    yellow = R["yellow"]
    orange = R["orange"]
    brick = R["brick"]
    midori = R["midori"]
    green = R["green"]
    glass = R["glass"]
    asphalt = R["asphalt"]

    # 1. Grounded shadow
    c.rect(3, 29, 30, 31, asphalt[0])

    # 2. Compact Oak Sideboard Cabinet (x=2..29, y=10..30, strict vertical straight sides!)
    c.rect(2, 10, 29, 28, wood[0])
    # Short oak legs (front bright, rear dark)
    c.rect(6, 28, 7, 29, wood[1])
    c.rect(24, 28, 25, 29, wood[1])
    for lx in (3, 26):
        c.rect(lx, 28, lx + 2, 30, wood[0])
        c.vline(lx + 1, 28, 29, cedar[4])

    # Deep 3/4 Oak Countertop (y=11..15 -> 5px interior + y=10 back + y=16 front bevel = 7px top!)
    for y in range(11, 16):
        for x in range(3, 29):
            col = cedar[5] if ((x + y * 3) % 7 != 0) else cedar[4]
            if y <= 12:
                col = cedar[6] if (x % 5 != 0) else cedar[5]
            c.set(x, y, col)
    # Dark slate barista tamping mat under espresso machine (x=4..13, y=12..15)
    c.rect(4, 12, 13, 15, kuro[2])
    c.hline(4, 13, 12, kuro[3])
    # Countertop front highlight & eave shadow
    c.hline(3, 28, 16, cream[5])
    c.hline(3, 28, 17, wood[1])

    # Cabinet Front Face (y=18..27, x=3..28)
    c.rect(3, 18, 28, 27, cedar[4])
    c.vline(15, 18, 27, wood[2])  # Center divider
    c.hline(3, 28, 27, wood[3])

    # Left Slatted Tambour Oak Door (x=4..14, y=18..26)
    for x in range(4, 15):
        slat_c = cedar[5] if (x % 2 == 0) else wood[4]
        c.vline(x, 18, 26, slat_c)
    c.set(13, 22, yellow[4])  # Brass door knob

    # Right Capsule Drawer (y=18..20) + Open Storage Cubby (y=21..26)
    c.rect(16, 18, 27, 20, cedar[5])
    c.hline(16, 27, 20, wood[2])
    c.hline(20, 23, 19, yellow[4])  # Brass drawer pull
    # Open lower cubby with dark depth, stacked white saucers & matcha tin
    c.rect(16, 21, 27, 26, wood[1])
    c.hline(16, 27, 26, wood[2])
    # Stacked white ceramic plates/cups
    c.hline(17, 21, 26, white[4])
    c.hline(17, 21, 25, white[6])
    c.rect(18, 23, 20, 24, white[5])
    # Green coffee bean canister with brass lid
    c.rect(23, 23, 26, 26, midori[4])
    c.vline(23, 23, 26, midori[5])
    c.hline(23, 26, 22, yellow[4])

    # 3. Countertop Props (y=2..14)
    # A. Retro Cream & Chrome Espresso Capsule Machine (x=4..12, y=3..14)
    c.rect(5, 3, 11, 14, kuro[0])
    # Mini 3/4 chrome & cream machine top (y=3..5) + angled silver capsule lever
    c.rect(6, 3, 10, 5, steel[5])
    c.hline(6, 10, 5, cream[6])
    c.hline(7, 9, 2, steel[6])   # Raised silver capsule lever
    c.set(8, 3, kuro[2])
    c.set(6, 6, green[4])        # Ready LED
    # Upper brew head overhang & black portafilter handle
    c.rect(6, 6, 10, 8, cream[5])
    c.vline(10, 6, 8, cream[3])
    c.rect(7, 7, 9, 8, steel[4])
    c.set(8, 9, steel[5])        # Espresso dual spout
    c.hline(10, 12, 7, kuro[1])  # Portafilter handle sticking out right
    # Dark brew recess + tiny white demitasse cup with crema
    c.rect(6, 9, 10, 12, kuro[2])
    c.rect(7, 10, 9, 12, white[6])
    c.set(10, 11, white[4])      # Cup handle
    c.hline(7, 9, 10, wood[4])   # Rich espresso crema
    # Chrome drip tray at base (y=13..14)
    c.hline(6, 11, 13, steel[6])
    c.hline(6, 11, 14, steel[3])

    # B. Two Ceramic Mugs in center (x=14..21, y=8..14)
    # Terracotta mug (back-left)
    c.rect(14, 8, 17, 13, wood[1])
    c.rect(15, 9, 17, 12, brick[5])
    c.vline(15, 9, 12, brick[6])
    c.hline(15, 17, 8, wood[2])  # Dark coffee inside
    c.set(14, 10, brick[5])      # Handle
    # Sage-green mug (front-right)
    c.rect(17, 10, 20, 14, midori[1])
    c.rect(18, 11, 20, 13, midori[5])
    c.vline(18, 11, 13, midori[6])
    c.hline(18, 20, 10, cream[5])  # Latte foam top
    c.set(21, 12, midori[4])       # Handle

    # C. Two Glass Coffee Syrup Bottles with Gold Pump Dispensers (x=22..28, y=3..14)
    # Rear caramel syrup bottle (x=22..24, y=3..13)
    c.set(23, 3, yellow[4])      # Pump top
    c.set(22, 3, yellow[3])      # Pump nozzle
    c.set(23, 4, kuro[2])        # Collar
    c.rect(22, 5, 24, 13, wood[1])
    c.rect(22, 6, 24, 12, orange[3])
    c.vline(22, 6, 12, orange[4])
    c.rect(22, 8, 24, 10, cream[6])  # Crisp label
    # Front-right vanilla syrup bottle (x=25..27, y=4..14)
    c.set(26, 4, yellow[4])      # Pump top
    c.set(25, 4, yellow[3])      # Pump nozzle
    c.set(26, 5, kuro[2])
    c.rect(25, 6, 27, 14, wood[1])
    c.rect(25, 7, 27, 13, yellow[3])
    c.vline(25, 7, 13, yellow[4])
    c.rect(25, 9, 27, 11, white[6])  # Crisp label
    c.set(26, 10, wood[3])           # Tiny label emblem

    return c.save("mo2k-c01-homecafe-cart")


# ==============================================================================
# 9. mo2k-c01-wine-cooler-mini (1x2 -> 16x32, Class A)
# Matte-black glass-door wine fridge showing glowing warm-lit wooden racks & bottles
# ==============================================================================
def gen_wine_cooler_mini() -> Path:
    c = Canvas(1, 2)  # 16x32
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    cedar = R["cedar"]
    wood = R["wood"]
    orange = R["orange"]
    yellow = R["yellow"]
    red = R["red"]
    cream = R["cream"]
    foliage = R["foliage"]
    maple = R["maple"]
    asphalt = R["asphalt"]

    # Grounded shadow
    c.rect(2, 29, 14, 30, asphalt[0])

    # Strict 3/4 rectangular appliance body (x=2..13, y=3..29, vertical straight outer walls!)
    c.rect(2, 3, 13, 28, kuro[0])
    # Leveling feet
    c.set(3, 29, kuro[1])
    c.set(12, 29, kuro[1])

    # Deep 6px 3/4 Matte-Black Top (y=3..8) + y=9 eave seam
    for y in range(4, 8):
        for x in range(3, 13):
            col = kuro[3] if (x + y <= 11) else kuro[2]
            if y == 4 and x <= 8:
                col = kuro[4]
            c.set(x, y, col)
    c.hline(3, 12, 8, kuro[5])  # Crisp front top bevel
    c.hline(3, 12, 9, kuro[0])  # Door seam shadow

    # Glass Door Bezel (x=3..12, y=10..26) + Digital Temp Display
    c.rect(3, 10, 12, 26, kuro[1])
    # Top digital readout bar with cyan temp LED
    c.set(7, 10, glass[6])
    c.set(8, 10, glass[5])
    # Brushed stainless vertical door handle on right bezel (x=12, y=13..24)
    c.vline(12, 13, 24, steel[5])
    c.set(12, 13, steel[3])
    c.set(12, 24, steel[3])

    # Warm-Lit Tinted Glass Window Interior (x=4..11, y=12..25)
    c.rect(4, 12, 11, 25, wood[1])
    # Warm amber LED ceiling glow inside cabinet
    c.hline(4, 11, 12, orange[3])
    c.hline(5, 10, 12, orange[4])

    # 3 Beechwood Wine Racks (y=16, 20, 24) + Stored Wine Bottles facing front
    shelf_configs = [
        (16, [(5, foliage[1], red[4]), (7, maple[1], yellow[4]), (10, foliage[1], cream[5])]),
        (20, [(5, maple[1], yellow[5]), (8, foliage[1], red[3]), (10, maple[1], yellow[4])]),
        (24, [(5, foliage[1], cream[5]), (7, foliage[1], red[4]), (10, maple[1], red[3])]),
    ]
    for sy, bottles in shelf_configs:
        # Warm amber side glow per shelf
        c.hline(4, 11, sy - 3, wood[2])
        # Wine bottles lying in rack slots (dark bottle shoulder + bright foil capsule neck)
        for bx, body_c, foil_c in bottles:
            c.rect(bx, sy - 2, min(10, bx + 1), sy - 1, body_c)
            c.set(bx, sy - 1, foil_c)
            c.set(bx, sy - 2, orange[2] if foil_c != cream[5] else body_c)
        # Scalloped warm beechwood shelf bar
        for x in range(4, 12):
            c.set(x, sy, cedar[4] if (x in (5, 7, 8, 10)) else cedar[6])

    # Subtle diagonal tinted-glass specular sheen pixels across window
    for gx, gy in [(5, 14), (6, 13), (5, 22), (6, 21), (7, 20)]:
        c.set(gx, gy, glass[5])

    # Bottom louver kickplate (y=27..28)
    c.hline(3, 12, 27, kuro[2])
    for vx in range(4, 12, 2):
        c.set(vx, 27, kuro[0])

    return c.save("mo2k-c01-wine-cooler-mini")


# ==============================================================================
# 10. mo2k-c01-boardgame-table (2x2 -> 32x32, Class A)
# Warm square wood table set mid-game with board map, meeples, dice & snack bowls
# ==============================================================================
def gen_boardgame_table() -> Path:
    c = Canvas(2, 2)  # 32x32
    cedar = R["cedar"]
    wood = R["wood"]
    cream = R["cream"]
    white = R["white"]
    ink = R["ink"]
    blue = R["blue"]
    navy = R["navy"]
    green = R["green"]
    foliage = R["foliage"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    brick = R["brick"]
    teal = R["teal"]
    stone = R["stone"]
    asphalt = R["asphalt"]

    # 1. Grounded floor shadow connecting the 4 legs
    c.rect(3, 27, 29, 30, asphalt[0])

    # 2. Four Square Wooden Table Legs (3/4 depth offset: rear higher/darker, front lower/lit)
    for rx in (6, 23):
        c.rect(rx, 21, rx + 2, 26, wood[0])
        c.vline(rx + 1, 22, 25, wood[2])
    for fx in (3, 26):
        c.rect(fx, 21, fx + 2, 29, wood[0])
        c.vline(fx + 1, 21, 28, cedar[4])
        c.vline(fx + 2, 21, 28, wood[4])
        c.set(fx + 2, 29, wood[0])

    # 3. Square 3/4 Walnut/Oak Tabletop & Front Apron (x=2..29, y=3..21, vertical straight sides!)
    c.rect(2, 3, 29, 21, wood[0])
    # Deep 3/4 wood tabletop (y=4..17 -> 14px deep!)
    for y in range(4, 18):
        for x in range(3, 29):
            plank = (y - 4) // 4
            col = cedar[5] if (plank % 2 == 0) else cedar[4]
            if (x + y * 5) % 9 == 0:
                col = cedar[6] if y <= 11 else wood[4]
            # Slightly recessed gaming table inner surface feel while keeping bright rim
            if x in (3, 28) or y == 4:
                col = cedar[5]
            c.set(x, y, col)

    # Crisp 1px front tabletop chamfer + 2px solid wood edge + 1px dark apron shadow
    c.hline(3, 28, 18, cedar[6])
    c.hline(3, 28, 19, cedar[3])
    c.hline(3, 28, 20, wood[4])
    c.hline(3, 28, 21, wood[1])

    # 4. Mid-Game Tabletop Spread!
    # A. Central Colorful Strategy Island Board Map (x=9..22, y=6..14)
    c.rect(9, 6, 22, 14, navy[1])
    c.rect(10, 7, 21, 13, blue[3])
    # Ocean highlights
    c.set(10, 7, blue[4])
    c.set(21, 12, blue[4])
    # Colorful interlocking island hex terrains inside (x=11..20, y=8..12)
    c.rect(11, 8, 13, 9, green[3])      # Forest
    c.set(12, 8, green[4])
    c.rect(14, 8, 16, 9, yellow[3])     # Wheat field
    c.set(15, 8, yellow[4])
    c.rect(17, 8, 20, 9, stone[3])      # Mountain ore
    c.set(18, 8, stone[5])
    c.rect(11, 10, 14, 12, brick[4])    # Clay hills
    c.set(12, 11, brick[5])
    c.rect(15, 10, 17, 12, foliage[5])  # Pasture
    c.set(16, 10, foliage[6])
    c.rect(18, 10, 20, 12, yellow[4])   # Desert/gold
    # Tiny cream road paths across hexes
    c.hline(13, 17, 10, cream[6])
    c.vline(15, 9, 11, cream[6])

    # B. Standing Wooden Meeples on the Map (2px tall crisp miniature tokens)
    # Red meeple
    c.set(13, 7, red[4])
    c.set(13, 8, red[2])
    # Blue meeple
    c.set(18, 9, blue[5])
    c.set(18, 10, blue[3])
    # Yellow meeple
    c.set(15, 11, yellow[5])
    c.set(15, 12, orange[3])

    # C. Player Resource Cards & Pair of Ivory Dice
    # Front player's neatly laid cards (y=15..16)
    for cx_card, accent in [(11, red[3]), (14, green[4]), (17, blue[4])]:
        c.rect(cx_card, 15, cx_card + 1, 16, cream[6])
        c.set(cx_card, 15, accent)
    # Top player's cards (y=4..5)
    for cx_card, accent in [(12, yellow[4]), (15, red[3]), (18, teal[4])]:
        c.rect(cx_card, 4, cx_card + 1, 5, cream[6])
        c.set(cx_card + 1, 5, accent)

    # Two tiny 2x2 white dice with pips
    for dx, dy in [(6, 12), (24, 7)]:
        c.rect(dx, dy, dx + 1, dy + 1, white[6])
        c.set(dx + 1, dy + 1, cream[4])
        c.set(dx, dy, ink[1])  # Pip dot

    # D. Two Snack Bowls on Opposite Table Corners
    # Upper-left ceramic bowl heaped with golden chips (x=4..7, y=5..8)
    c.hline(4, 7, 9, wood[3])  # Contact shadow on tabletop
    c.rect(4, 6, 7, 8, stone[2])
    c.hline(5, 6, 8, white[4])
    c.hline(4, 7, 7, white[5])
    c.set(4, 6, white[6])
    c.set(7, 6, white[4])
    c.set(5, 5, orange[4])
    c.set(6, 5, yellow[4])
    c.set(5, 6, yellow[5])
    c.set(6, 6, orange[5])

    # Lower-right teal ceramic bowl filled with snacks (x=23..26, y=13..16)
    c.hline(23, 26, 17, wood[3])  # Contact shadow on tabletop
    c.rect(23, 14, 26, 16, teal[1])
    c.hline(24, 25, 16, teal[3])
    c.hline(23, 26, 15, teal[4])
    c.set(23, 14, teal[5])
    c.set(26, 14, teal[3])
    c.set(24, 13, yellow[5])
    c.set(25, 13, orange[4])
    c.set(24, 14, cream[6])
    c.set(25, 14, yellow[4])

    return c.save("mo2k-c01-boardgame-table")


# ==============================================================================
# Render 4x Visual Inspection Preview Sheet (preview_4x.png)
# ==============================================================================
def build_preview_4x(paths: list[Path]) -> Path:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 68 * scale   # Fits up to 64x48 (4x3) comfortably
    cell_h = 56 * scale
    pad = 16
    header_h = 28

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * (cell_h + header_h)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * (cell_h + header_h)

        # Subtle checkerboard tile backdrop inside cell
        for ty in range(0, cell_h, 16):
            for tx in range(0, cell_w, 16):
                chk = (46, 44, 60, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (54, 52, 68, 255)
                draw.rectangle([ox + tx, oy + header_h + ty, ox + tx + 15, oy + header_h + ty + 15], fill=chk)
        draw.rectangle([ox, oy + header_h, ox + cell_w - 1, oy + header_h + cell_h - 1], outline=(88, 84, 106, 255))

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)
        sx = ox + (cell_w - up.width) // 2
        sy = oy + header_h + (cell_h - up.height) // 2
        sheet.alpha_composite(up, (sx, sy))

        label = f"{p.stem.replace('mo2k-c01-', '')} ({sp.width}x{sp.height})"
        draw.text((ox + 6, oy + 6), label, fill=(235, 232, 220, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_rug_persian_lg,
        gen_rug_checker_mod,
        gen_rug_jute_round,
        gen_piano_upright,
        gen_guitar_stand_amp,
        gen_cat_tower_wood,
        gen_dog_bed_plush,
        gen_homecafe_cart,
        gen_wine_cooler_mini,
        gen_boardgame_table,
    ]
    saved = [fn() for fn in generators]
    preview = build_preview_4x(saved)
    print(f"Generated {len(saved)} pieces -> {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
