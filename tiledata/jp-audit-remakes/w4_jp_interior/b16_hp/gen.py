#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b16_hp.

Generates 6 Gold-standard 3/4 top-down RPG interior hospital objects for `jp-city`:
  1. jp-ogv2-in-hp-bench-torn-n.png   (48x32, 3x2) - Torn 3-seat hospital waiting bench (north-facing)
  2. jp-ogv2-in-hp-bench-torn-s.png   (48x32, 3x2) - Torn 3-seat hospital waiting bench (south-facing)
  3. jp-ogv2-in-hp-morgue-drawers.png (48x32, 3x2) - Refrigerated stainless morgue drawer wall (3x2)
  4. jp-ogv2-in-hs-bed-headwall.png   (16x32, 1x2) - Hospital bed headwall outlet & nurse-call strip
  5. jp-ogv2-in-hs-wheelchair.png     (16x32, 1x2) - Folding hospital wheelchair (south-facing)
  6. jp-ogv2-in-hs-ward-bed.png       (16x48, 1x3) - Electric hospital ward bed (rails & sky-blue blanket)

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
# 1. jp-ogv2-in-hp-bench-torn-n.png (48x32, 3x2)
#    찢긴 대기 의자 3인(북향) — 바랜 파란 비닐 좌석, 한 자리가 찢겨 노란 속이 비침, 녹슨 쇠 가로대
# =============================================================================
def gen_bench_torn_n() -> Path:
    c = Canvas(48, 32)
    tile, kaw, blue = R["tile"], R["kawara"], R["blue"]
    steel, kuro, ibu = R["steel"], R["kuro"], R["ibushi"]
    yel, straw, white = R["yellow"], R["straw"], R["white"]
    cha, org, brk = R["cha"], R["orange"], R["brick"]

    # --- Ground Contact Shadow (under beam & bottom-right floor feet, y=26..29) ---
    for y in range(26, 30):
        for x in range(4, 46):
            if y == 29 and (x < 6 or x > 44):
                continue
            c.shadow(x, y, inner=(y <= 28 and 5 <= x <= 44))
    for y in range(22, 27):
        c.shadow(45, y, inner=(y >= 24))

    # --- 3 Pedestal Steel T-Legs & Floor Glides (left x=6..8, mid x=22..24, right x=38..40) ---
    for lx in (6, 22, 38):
        # Vertical column y=24..27
        for y in range(24, 28):
            c.set(lx, y, steel[4] if lx < 30 else steel[3])
            c.set(lx + 1, y, steel[2])
            c.set(lx + 2, y, steel[0])
        # Flanged floor foot pad at y=27..28 (x=lx-1..lx+3)
        c.hline(lx - 1, lx + 3, 27, steel[3])
        c.set(lx - 1, 27, steel[5])
        c.set(lx + 3, 27, steel[1])
        c.hline(lx - 1, lx + 3, 28, kuro[0])
        # Rusted ankle weld spot
        c.set(lx + 1, 26, cha[3])
        c.set(lx + 2, 27, cha[2])

    # --- Heavy Rusted Steel Horizontal Crossbar (녹슨 쇠 가로대, y=22..24, x=3..44) ---
    for x in range(3, 45):
        if x in (3, 44):
            c.set(x, 22, steel[2] if x == 3 else steel[0])
            c.set(x, 23, steel[1] if x == 3 else kuro[0])
            c.set(x, 24, kuro[0])
            continue
        lit = 1 if x < 16 else (0 if x < 33 else -1)
        c.set(x, 22, steel[5 + lit] if (x % 7 != 0) else ibu[5])
        c.set(x, 23, steel[3 + max(-1, lit)])
        c.set(x, 24, steel[0] if x > 28 else steel[1])

    # Corroded rust patches & flaking rust streaks along the steel beam
    rust_spots = [
        (8, 22, cha[4]), (9, 22, org[2]), (9, 23, cha[3]), (10, 23, cha[2]),
        (16, 22, cha[3]), (17, 23, brk[2]),
        (23, 22, org[3]), (24, 22, cha[4]), (24, 23, cha[2]), (25, 23, org[1]), (24, 24, cha[1]),
        (31, 22, cha[3]), (32, 23, cha[2]),
        (37, 22, cha[4]), (38, 23, brk[2]), (39, 23, cha[2]),
    ]
    for rx, ry, rcol in rust_spots:
        c.set(rx, ry, rcol)

    # --- North-Protruding 3 Faded-Blue Vinyl Seat Cushions (y=8..13, jutting north!) ---
    # Sitter faces NORTH (up), so the 3 horizontal seat pads extend northward ahead of the backrests!
    seats = [(5, 16), (18, 29), (31, 42)]
    for idx, (sx0, sx1) in enumerate(seats):
        for y in range(8, 14):
            for x in range(sx0, sx1 + 1):
                if y == 8 and x in (sx0, sx1):
                    continue
                if y == 8 or (y == 9 and x in (sx0, sx1)):
                    # North front edge of seat cushion (facing away)
                    c.set(x, y, tile[1] if x < 30 else tile[0])
                elif x == sx0:
                    c.set(x, y, tile[3] if y < 12 else tile[2])
                elif x == sx1:
                    c.set(x, y, tile[1])
                else:
                    # Weathered faded slate-blue vinyl top plane of seat pad
                    bias = 1 if (idx == 0 and x < 11) else (-1 if idx == 2 and x > 37 else 0)
                    grain = (x * 3 + y) % 6
                    if y == 9:
                        col = tile[min(6, 5 + bias)] if grain != 0 else kaw[5]
                    elif y in (10, 11):
                        col = tile[max(2, 4 + bias)] if grain != 2 else kaw[4]
                    else:
                        # Shaded crease tucking under north face of backrest
                        col = tile[2] if y == 12 else tile[1]
                    c.set(x, y, col)

    # Subtle grime/wear on Seat 1 & Seat 3 north pads
    c.set(8, 10, kaw[3]); c.set(9, 11, kaw[3])
    c.set(36, 10, kaw[3]); c.set(38, 11, kaw[2])

    # TORN SEAT PAD on Middle Seat (x=20..26, y=9..12): ripped vinyl exposing yellow foam!
    tear_n_pad = [
        (21, 9, tile[0]), (22, 9, white[3]), (23, 9, yel[4]), (24, 9, tile[1]),
        (20, 10, tile[1]), (21, 10, yel[5]), (22, 10, yel[4]), (23, 10, straw[4]), (24, 10, yel[3]), (25, 10, tile[0]),
        (21, 11, tile[0]), (22, 11, straw[3]), (23, 11, yel[4]), (24, 11, yel[2]), (25, 11, white[2]), (26, 11, tile[1]),
        (23, 12, tile[0]), (24, 12, straw[2]), (25, 12, tile[0]),
    ]
    for tx, ty, tcol in tear_n_pad:
        c.set(tx, ty, tcol)

    # --- 3 Backrests: 3/4 Top Crest (y=13..15) + Shaded South-Facing Rear Shells (y=16..21) ---
    for idx, (sx0, sx1) in enumerate(seats):
        for y in range(13, 22):
            for x in range(sx0, sx1 + 1):
                if y == 13 and x in (sx0, sx1):
                    c.set(x, y, tile[1])
                    continue
                if x == sx0:
                    c.set(x, y, tile[3] if y <= 16 else tile[2])
                    continue
                if x == sx1:
                    c.set(x, y, tile[0])
                    continue
                if y == 13:
                    # Crisp upper-north rim of backrest top thickness
                    c.set(x, y, tile[2] if x > sx1 - 3 else tile[3])
                elif y == 14:
                    # Bright sunlit 3/4 top crest of vinyl backrest!
                    if idx == 0 and x < 12:
                        c.set(x, y, tile[6])
                    elif idx == 2 and x > 38:
                        c.set(x, y, kaw[5])
                    else:
                        c.set(x, y, tile[5] if (x % 4 != 0) else blue[5])
                elif y == 15:
                    # Rounded upper-south bevel transitioning to shaded rear face
                    c.set(x, y, tile[4] if x < sx0 + 6 else kaw[4])
                elif y == 21:
                    # Bottom rear edge of backrest shell above crossbar gap
                    c.set(x, y, tile[0])
                else:
                    # Shaded south-facing rear vinyl/shell (y=16..20)
                    sh = 0 if (x < sx0 + 5 and y < 19) else -1
                    mottle = (x + y * 2) % 7
                    if mottle == 0:
                        col = kaw[2 if sh < 0 else 3]
                    else:
                        col = tile[3 + sh] if y < 19 else tile[2 + max(-1, sh)]
                    c.set(x, y, col)

        # Vertical steel rear-spine bracket connecting each backrest to the main beam!
        bx = sx0 + 5
        for by in range(16, 23):
            c.set(bx, by, steel[4] if by < 20 else steel[3])
            c.set(bx + 1, by, steel[1] if by < 21 else cha[2])
        # Mounting bolts on spine plate
        c.set(bx, 16, steel[5])
        c.set(bx, 19, cha[3] if idx == 1 else steel[5])

    # Diagonal vinyl slash & exposed yellow foam on rear/crest of Middle Backrest (matching legacy cue!)
    rear_tear = [
        # Nicked crest tear spilling over top of middle backrest
        (21, 13, tile[0]), (22, 13, yel[4]), (23, 13, straw[4]),
        (21, 14, white[3]), (22, 14, yel[5]), (23, 14, yel[3]), (24, 14, tile[1]),
        (22, 15, tile[0]), (23, 15, straw[3]),
        # Diagonal rear slash across left half of middle backrest (x=19..23, y=16..20)
        (19, 16, tile[0]), (20, 16, yel[4]), (21, 16, tile[1]),
        (20, 17, tile[0]), (21, 17, yel[5]), (22, 17, straw[3]),
        (21, 18, white[2]), (22, 18, yel[3]), (23, 18, tile[0]),
        (22, 19, tile[0]), (23, 19, straw[2]),
    ]
    for tx, ty, tcol in rear_tear:
        c.set(tx, ty, tcol)

    # Peeling scuff on right backrest rear
    c.set(39, 17, kaw[2]); c.set(40, 18, kaw[1]); c.set(34, 19, cha[2])

    # --- Tubular Steel End Armrests & Seat Dividers (x=3..4, 17, 30, 43..44) ---
    # Left end loop (x=3..4, y=10..21)
    c.vline(3, 11, 21, steel[2])
    c.vline(4, 10, 21, steel[5])
    c.set(4, 10, steel[6]); c.set(3, 11, steel[4]); c.set(4, 18, cha[3])
    # Center chrome/rusted dividers (x=17, x=30, y=10..21)
    for dx in (17, 30):
        c.vline(dx, 10, 13, steel[4])
        c.vline(dx, 14, 21, steel[2])
        c.set(dx, 14, steel[5])
        c.set(dx, 20, cha[2] if dx == 17 else steel[1])
    # Right end loop (x=43..44, y=10..21)
    c.vline(43, 10, 21, steel[4])
    c.vline(44, 11, 21, steel[1])
    c.set(43, 10, steel[5]); c.set(43, 19, cha[2])

    return c.save("jp-ogv2-in-hp-bench-torn-n.png")


# =============================================================================
# 2. jp-ogv2-in-hp-bench-torn-s.png (48x32, 3x2)
#    찢긴 대기 의자 3인(남향) — 바랜 파란 비닐 좌석, 한 자리가 찢겨 노란 속이 비침, 녹슨 쇠 가로대
# =============================================================================
def gen_bench_torn_s() -> Path:
    c = Canvas(48, 32)
    tile, kaw, blue = R["tile"], R["kawara"], R["blue"]
    steel, kuro, ibu = R["steel"], R["kuro"], R["ibushi"]
    yel, straw, white, kin = R["yellow"], R["straw"], R["white"], R["kinari"]
    cha, org, brk = R["cha"], R["orange"], R["brick"]

    # --- Ground Contact Shadow (y=26..29, x=4..46) ---
    for y in range(26, 30):
        for x in range(4, 46):
            if y == 29 and (x < 6 or x > 44):
                continue
            c.shadow(x, y, inner=(y <= 28 and 5 <= x <= 44))
    for y in range(22, 27):
        c.shadow(45, y, inner=(y >= 24))

    # --- 3 Pedestal Steel T-Legs & Floor Glides (left x=6..8, mid x=22..24, right x=38..40) ---
    for lx in (6, 22, 38):
        for y in range(24, 28):
            c.set(lx, y, steel[4] if lx < 30 else steel[3])
            c.set(lx + 1, y, steel[2])
            c.set(lx + 2, y, steel[0])
        c.hline(lx - 1, lx + 3, 27, steel[3])
        c.set(lx - 1, 27, steel[5])
        c.set(lx + 3, 27, steel[1])
        c.hline(lx - 1, lx + 3, 28, kuro[0])
        c.set(lx + 1, 25, cha[3])
        c.set(lx + 2, 26, org[2] if lx == 22 else cha[2])

    # --- Heavy Rusted Steel Horizontal Crossbar (녹슨 쇠 가로대, y=22..24, x=3..44) ---
    for x in range(3, 45):
        if x in (3, 44):
            c.set(x, 22, steel[2] if x == 3 else steel[0])
            c.set(x, 23, steel[1] if x == 3 else kuro[0])
            c.set(x, 24, kuro[0])
            continue
        lit = 1 if x < 15 else (0 if x < 33 else -1)
        c.set(x, 22, steel[4 + lit] if (x % 6 != 0) else ibu[4])
        c.set(x, 23, steel[3 + max(-1, lit)])
        c.set(x, 24, steel[0] if x > 26 else steel[1])

    # Heavy rust patches & drips along crossbar (matching legacy rusted front beam)
    for rx, ry, rcol in [
        (9, 22, cha[4]), (10, 23, cha[3]), (11, 23, org[2]),
        (19, 22, cha[4]), (20, 22, org[3]), (20, 23, cha[3]), (21, 23, brk[2]), (20, 24, cha[1]),
        (26, 22, org[2]), (27, 23, cha[3]), (28, 23, cha[2]),
        (35, 22, cha[4]), (36, 23, cha[2]), (37, 24, cha[1]),
    ]:
        c.set(rx, ry, rcol)

    seats = [(5, 16), (18, 29), (31, 42)]

    # --- 3 Contoured Backrests Rising at North (y=7..15) ---
    for idx, (sx0, sx1) in enumerate(seats):
        for y in range(7, 16):
            for x in range(sx0, sx1 + 1):
                if y == 7 and x in (sx0, sx1):
                    continue
                if y == 7 or (y == 8 and x in (sx0, sx1)):
                    c.set(x, y, tile[1] if x < 32 else tile[0])
                elif x == sx0:
                    c.set(x, y, tile[3] if y < 13 else tile[2])
                elif x == sx1:
                    c.set(x, y, tile[1] if y < 12 else tile[0])
                elif y == 8:
                    # 3/4 sunlit top thickness of backrest!
                    c.set(x, y, tile[6] if (idx == 0 and x < 13) else (tile[5] if x < 36 else kaw[5]))
                elif y == 9:
                    c.set(x, y, blue[5] if (x == sx0 + 2 and idx < 2) else tile[5])
                elif y == 15:
                    # Deep shadow tuck where backrest meets seat pad
                    c.set(x, y, tile[0] if x > sx0 + 4 else tile[1])
                elif y == 13:
                    # Subtle contoured lumbar stitch seam across backrest
                    c.set(x, y, tile[2] if x > sx0 + 3 else tile[3])
                else:
                    # Contoured faded-blue vinyl front face (y=10..14)
                    lit = 1 if (x < sx0 + 5 and y <= 11 and idx < 2) else (-1 if (idx == 2 and x > 37) else 0)
                    wear = (x * 5 + y) % 8
                    if wear == 0:
                        col = kaw[4 + lit]
                    else:
                        col = tile[max(2, min(5, 4 + lit - (1 if y == 14 else 0)))]
                    c.set(x, y, col)

    # Weathered scuffs & hairline vinyl cracks on backrests
    c.set(9, 11, kaw[2]); c.set(10, 12, tile[1])
    c.set(25, 10, kaw[2]); c.set(26, 11, tile[1]); c.set(27, 12, kaw[3])
    c.set(35, 11, kin[2]); c.set(36, 11, tile[1]); c.set(39, 13, kaw[2])

    # --- 3 Plump 3/4 Seat Cushions Jutting Southward (y=16..21) ---
    for idx, (sx0, sx1) in enumerate(seats):
        for y in range(16, 22):
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    c.set(x, y, tile[3] if y < 20 else tile[1])
                    continue
                if x == sx1:
                    c.set(x, y, tile[1] if y < 20 else tile[0])
                    continue
                if y == 21:
                    # Bottom edge of waterfall vinyl front lip above steel crossbar
                    c.set(x, y, tile[1] if (idx == 0 and x < 11) else tile[0])
                elif y == 20:
                    # Plump curved front lip highlight of vinyl seat!
                    c.set(x, y, tile[5] if x < sx0 + 6 else tile[4])
                elif y == 16:
                    # Slight rear seat-pocket shadow right under backrest
                    c.set(x, y, tile[3] if x < sx0 + 5 else tile[2])
                else:
                    # 3/4 horizontal seat cushion top plane (y=17..19)
                    # Subtle dual thigh-contour dip in the vinyl pad
                    in_dip = (sx0 + 2 <= x <= sx0 + 4) or (sx0 + 7 <= x <= sx0 + 9)
                    if idx == 0 and x < 11 and not in_dip:
                        col = tile[5]
                    elif in_dip and y == 18:
                        col = kaw[4] if idx < 2 else kaw[3]
                    else:
                        col = tile[4] if idx < 2 else (tile[4] if x < 36 else kaw[4])
                    c.set(x, y, col)

    # Corner wear on left & right seats
    c.set(7, 19, kaw[3]); c.set(14, 20, tile[2])
    c.set(38, 18, tile[2]); c.set(39, 19, kaw[2]); c.set(40, 20, kin[1])

    # --- PROMINENT RAGGED TEAR on Middle Seat Cushion (x=20..27, y=16..21): Yellow Foam! ---
    tear_s_pad = [
        # Upper tear edge starting near backrest crease
        (20, 16, tile[0]), (21, 16, white[3]), (22, 16, yel[4]), (23, 16, tile[1]),
        # Wide ripped vinyl opening across horizontal seat plane (y=17..19)
        (20, 17, tile[1]), (21, 17, yel[5]), (22, 17, yel[4]), (23, 17, straw[4]), (24, 17, yel[3]), (25, 17, tile[0]),
        (21, 18, tile[0]), (22, 18, straw[4]), (23, 18, yel[5]), (24, 18, yel[4]), (25, 18, straw[3]), (26, 18, white[3]), (27, 18, tile[1]),
        (21, 19, tile[1]), (22, 19, white[2]), (23, 19, yel[4]), (24, 19, straw[3]), (25, 19, yel[5]), (26, 19, yel[3]), (27, 19, tile[0]),
        # Spilling over front waterfall lip of middle seat (y=20..21)
        (22, 20, tile[0]), (23, 20, yel[3]), (24, 20, yel[4]), (25, 20, straw[2]), (26, 20, tile[0]),
        (23, 21, straw[1]), (24, 21, yel[2]), (25, 21, tile[0]),
    ]
    for tx, ty, tcol in tear_s_pad:
        c.set(tx, ty, tcol)

    # --- Tubular Brushed/Rusted Steel End Arm-Loops & Seat Dividers ---
    # Left steel armrest loop (x=3..4, y=12..21)
    c.set(3, 12, steel[4]); c.set(4, 12, steel[6])
    c.set(3, 13, steel[5]); c.set(4, 13, steel[6])
    for y in range(14, 22):
        c.set(3, y, steel[2] if y < 19 else cha[2])
        c.set(4, y, steel[5] if y < 18 else steel[3])
    # Center seat frame dividers (x=17, x=30, y=10..21)
    for dx in (17, 30):
        c.vline(dx, 9, 15, steel[2])
        c.set(dx, 13, steel[4])  # small chrome armrest divider knuckle
        c.set(dx, 14, steel[5])
        c.vline(dx, 16, 21, steel[3] if dx == 17 else steel[2])
        c.set(dx, 20, cha[2])
    # Right steel armrest loop (x=43..44, y=12..21)
    c.set(43, 12, steel[5]); c.set(44, 12, steel[2])
    c.set(43, 13, steel[5]); c.set(44, 13, steel[2])
    for y in range(14, 22):
        c.set(43, y, steel[4] if y < 18 else steel[3])
        c.set(44, y, steel[1] if y < 20 else kuro[0])
    c.set(43, 19, cha[3])

    return c.save("jp-ogv2-in-hp-bench-torn-s.png")


# =============================================================================
# 3. jp-ogv2-in-hp-morgue-drawers.png (48x32, 3x2)
#    냉장 서랍 벽(영안실) — 스테인리스 3x2 문, 쇠 레버 손잡이, 색 점 번호판(숫자 없음),
#    오른쪽 위 문 반쯤 열려 빈 어둠, 녹물과 찌그러짐
# =============================================================================
def gen_morgue_drawers() -> Path:
    c = Canvas(48, 32)
    steel, cw, kuro, ibu = R["steel"], R["coolwhite"], R["kuro"], R["ibushi"]
    ink, asph = R["ink"], R["asphalt"]
    cha, org, brk, soil = R["cha"], R["orange"], R["brick"], R["soil"]
    yel, blue, teal, mid = R["yellow"], R["blue"], R["teal"], R["midori"]

    # --- Ground Contact Shadow (bottom & right side, y=28..31, x=4..46) ---
    for y in range(29, 31):
        for x in range(4, 46):
            if y == 30 and (x < 6 or x > 44):
                continue
            c.shadow(x, y, inner=(y == 29 and x <= 44))
    for y in range(7, 30):
        c.shadow(45, y, inner=(y >= 16))
        if y >= 18:
            c.shadow(46, y, inner=False)

    # --- 3/4 Top Plane: Brushed Stainless Refrigeration Housing & Cornice (y=3..10, x=3..44) ---
    for y in range(3, 11):
        for x in range(3, 45):
            if y == 3 and x in (3, 44):
                continue
            if y == 3 or (y == 4 and x in (3, 44)):
                c.set(x, y, steel[2] if x < 28 else steel[1])
            elif x == 3:
                c.set(x, y, steel[4] if y < 9 else steel[5])
            elif x == 44:
                c.set(x, y, steel[1] if y < 9 else steel[0])
            elif y == 9:
                # Sunlit front-top overhanging stainless header edge!
                c.set(x, y, cw[5] if x < 16 else (steel[6] if x < 34 else steel[5]))
            elif y == 10:
                # Header fascia thickness before shadow under-lip
                c.set(x, y, steel[4] if x < 22 else steel[3])
            else:
                # 3/4 receding stainless top deck (y=4..8) with subtle brushed grain
                if x in (17, 30):
                    # Modular stainless cabinet seam lines on top deck
                    c.set(x, y, steel[3] if y < 7 else steel[4])
                elif x + y < 22:
                    c.set(x, y, steel[6] if ((x + y) % 3 != 0) else cw[4])
                elif x > 35:
                    c.set(x, y, steel[4] if y < 7 else ibu[5])
                else:
                    c.set(x, y, steel[5] if ((x * 2 + y) % 4 != 0) else ibu[6])

    # Twin recessed cooling unit louver grates on the 3/4 top deck (x=7..14 and x=21..28, y=5..7)
    for gx0 in (7, 21):
        c.rect(gx0, 5, gx0 + 7, 7, steel[2])
        for lx in range(gx0 + 1, gx0 + 7, 2):
            c.set(lx, 5, steel[1]); c.set(lx, 6, steel[4]); c.set(lx, 7, steel[3])
        c.hline(gx0, gx0 + 7, 7, steel[5])
    # Rust/condensation stain near right cooling seam on top deck
    c.set(31, 6, soil[3]); c.set(32, 7, cha[3]); c.set(31, 7, cha[4])

    # --- Main Stainless Morgue Frame, Mullions & Stained Kickplate (y=11..29, x=3..44) ---
    c.rect(3, 11, 44, 29, steel[2])
    # Under-cornice shadow across y=11
    c.hline(3, 44, 11, steel[1])
    # Outer vertical stainless stiles (x=3..4, x=43..44) & vertical mullions (x=17, x=30)
    c.vline(3, 11, 28, steel[3])
    c.vline(4, 11, 28, steel[5])
    c.vline(17, 11, 28, steel[4])
    c.vline(30, 11, 28, steel[3])
    c.vline(43, 11, 28, steel[3])
    c.vline(44, 11, 29, steel[0])
    # Horizontal mid-rail between upper & lower vault tiers (y=19)
    c.hline(4, 43, 19, steel[4])
    c.set(4, 19, steel[5]); c.set(43, 19, steel[2])
    # Recessed stained stainless kickplate / plinth (y=28..29)
    c.hline(3, 43, 28, kuro[2])
    c.hline(3, 44, 29, kuro[0])
    for rx in (8, 9, 21, 22, 34, 35, 36):
        c.set(rx, 28, cha[2] if rx % 2 == 0 else soil[1])

    # --- Helper for Closed Insulated Stainless Vault Doors (12px x 7px: dx=0..11, dy=0..6) ---
    def draw_closed_door(x0: int, y0: int, dot_hi: tuple[int, int, int, int], dot_lo: tuple[int, int, int, int], lit_bias: int = 0) -> None:
        # Dark rubber airtight perimeter gasket around door (x0..x0+11, y0..y0+6)
        c.rect(x0, y0, x0 + 11, y0 + 6, kuro[1])
        # Raised insulated stainless door panel (x0+1..x0+10, y0+1..y0+5)
        for dy in range(1, 6):
            for dx in range(1, 11):
                px, py = x0 + dx, y0 + dy
                if dy == 1 and dx < 10:
                    # Sunlit top stainless bevel
                    c.set(px, py, cw[4] if (dx < 6 and lit_bias >= 0) else steel[6])
                elif dx == 1 and dy < 5:
                    # Sunlit left stainless bevel
                    c.set(px, py, steel[6] if lit_bias >= 0 else steel[5])
                elif dy == 5 or dx == 10:
                    # Shaded bottom-right bevel of thick door
                    c.set(px, py, steel[2] if lit_bias >= 0 else steel[1])
                else:
                    # Brushed diagonal metallic sheen across center face
                    diag = (dx + dy) % 5
                    idx = min(6, max(3, 4 + lit_bias + (1 if diag in (0, 1) else 0) - (1 if dx > 7 else 0)))
                    c.set(px, py, steel[idx] if diag != 3 else ibu[idx])

        # Left heavy stainless barrel hinges (2 hinges at dx=0, dy=1 and dy=4)
        c.set(x0, y0 + 1, steel[5]); c.set(x0, y0 + 2, steel[2])
        c.set(x0, y0 + 4, steel[5]); c.set(x0, y0 + 5, steel[2])

        # Color-dot nameplate (색 점 번호판 — 숫자 없음!) at upper-left (dx=2..5, dy=2..3)
        c.rect(x0 + 2, y0 + 2, x0 + 5, y0 + 3, steel[1])
        c.set(x0 + 3, y0 + 2, dot_hi)
        c.set(x0 + 4, y0 + 2, dot_lo)
        c.set(x0 + 3, y0 + 3, dot_lo)
        c.set(x0 + 4, y0 + 3, steel[2])

        # Heavy steel compression lever handle (쇠 레버 손잡이) on right side (dx=8..10, dy=3..5)
        c.set(x0 + 9, y0 + 3, cw[5])      # chrome pivot boss highlight
        c.set(x0 + 10, y0 + 3, steel[4])  # latch catch
        c.set(x0 + 8, y0 + 4, steel[6])   # angled lever handle grip
        c.set(x0 + 9, y0 + 4, steel[3])
        c.set(x0 + 8, y0 + 5, kuro[1])    # crisp 1px drop shadow of lever!
        c.set(x0 + 9, y0 + 5, kuro[1])

    # 5 Closed Doors:
    # Row 0 (y=12..18): Col 0 (x=5..16), Col 1 (x=18..29)
    draw_closed_door(5, 12, yel[4], yel[2], lit_bias=1)
    draw_closed_door(18, 12, blue[4], blue[2], lit_bias=0)
    # Row 1 (y=20..26, plus y=27 gasket): Col 0 (x=5..16), Col 1 (x=18..29), Col 2 (x=31..42)
    draw_closed_door(5, 20, teal[4], teal[2], lit_bias=0)
    draw_closed_door(18, 20, mid[5], mid[3], lit_bias=0)
    draw_closed_door(31, 20, org[4], org[2], lit_bias=-1)
    # Extra shadow line under bottom row doors at y=27
    c.hline(5, 16, 27, kuro[0])
    c.hline(18, 29, 27, kuro[0])
    c.hline(31, 42, 27, kuro[0])

    # --- Top-Right Compartment (x=31..42, y=12..18): HALF-OPEN DOOR & EMPTY DARKNESS! ---
    # Deep hollow refrigerated chamber interior (빈 어둠 — strictly non-black ink[0]/kuro[0]!)
    c.rect(31, 12, 39, 18, kuro[0])
    c.rect(32, 13, 38, 17, ink[0])
    # Subtle cold stainless inner vault lip on left/bottom + faint empty slide-rail glint inside
    c.vline(31, 12, 18, steel[1])
    c.hline(31, 39, 18, asph[0])
    c.hline(33, 37, 17, steel[1])  # recessed empty stretcher roller track deep inside!
    c.set(33, 17, steel[2])
    # Slight rust drip inside left inner jamb (matching legacy vertical rust line inside/near opening)
    c.set(32, 13, cha[2]); c.set(32, 14, cha[1]); c.set(32, 15, soil[0])

    # Half-open thick insulated stainless door swung outward on right hinges (x=39..45, y=11..19)!
    # Inner black-rubber gasket & thick insulated stainless door edge facing left (x=39..40)
    c.vline(39, 12, 18, kuro[1])
    c.vline(40, 11, 19, cw[4])     # bright sunlit thickness edge of open stainless door!
    c.set(40, 11, steel[5]); c.set(40, 19, steel[2])
    # Protruding steel latch hook jutting left from open door edge (x=38..39, y=15)
    c.set(38, 15, steel[5]); c.set(39, 15, steel[3]); c.set(38, 16, kuro[0])
    # Foreshortened angled stainless door face swung forward (x=41..44, y=11..19)
    for y in range(11, 20):
        for x in range(41, 45):
            if y in (11, 19):
                c.set(x, y, steel[2] if y == 11 else kuro[0])
            elif x == 44:
                c.set(x, y, steel[1])
            else:
                c.set(x, y, steel[4] if (x + y) % 3 != 0 else steel[3])
    # Foreshortened red/amber dot tag & outer lever on the angled open door!
    c.set(41, 13, brk[4]); c.set(41, 14, brk[2])
    c.set(42, 15, steel[6]); c.set(42, 16, kuro[1])

    # --- Weathered Rust Streaks (녹물) & Sheet-Metal Dents (찌그러짐) ---
    # 1) Long weeping brown-orange rust streak down upper-left door & across mid-rail (matching legacy!)
    rust_morgue = [
        (10, 12, cha[3]), (10, 13, org[2]), (10, 14, cha[4]), (10, 15, cha[3]),
        (10, 16, cha[2]), (10, 17, brk[2]), (10, 18, cha[3]), (10, 19, cha[2]), (10, 20, soil[2]),
        # Rust bleeding under bottom-right door & open chamber sill
        (35, 18, cha[2]), (35, 19, cha[3]), (36, 19, org[2]),
        (40, 25, cha[3]), (40, 26, cha[2]), (41, 26, brk[2]), (40, 27, cha[1]),
        (16, 25, cha[2]), (17, 26, cha[3]), (17, 27, soil[1]),
    ]
    for rx, ry, rcol in rust_morgue:
        c.set(rx, ry, rcol)

    # 2) Sharp diagonal sheet-metal dent on bottom-center door (x=21..25, y=22..25)
    #    Dark concave crease paired with bright bent lower-right catch-light!
    dent_pixels = [
        (21, 22, steel[2]), (22, 22, cw[4]),
        (22, 23, steel[1]), (23, 23, cw[5]),
        (23, 24, steel[1]), (24, 24, steel[6]),
        (24, 25, steel[2]), (25, 25, steel[5]),
        # Smaller impact dent on upper-center door (x=24..25, y=15..16)
        (24, 15, steel[2]), (25, 15, cw[4]),
        (24, 16, steel[5]),
    ]
    for dx, dy, dcol in dent_pixels:
        c.set(dx, dy, dcol)

    return c.save("jp-ogv2-in-hp-morgue-drawers.png")


# =============================================================================
# 4. jp-ogv2-in-hs-bed-headwall.png (16x32, 1x2)
#    침대 머리맡 벽 단자 띠 — 위 작은 등, 산소(초록)·흡인(흰) 둥근 꼭지, 호출 버튼 줄,
#    아래로 늘어진 호출 줄. 위 테 밝게, 아래 그늘.
# =============================================================================
def gen_bed_headwall() -> Path:
    c = Canvas(16, 32)
    cream, kin = R["cream"], R["kinari"]
    steel, kuro = R["steel"], R["kuro"]
    white, cw = R["white"], R["coolwhite"]
    grn, red, yel, blue = R["green"], R["red"], R["yellow"], R["blue"]

    # --- Subtle Flush Wall Depth Shadow (아래 그늘 & 우측 1px 벽 그림자) ---
    for x in range(3, 15):
        c.shadow(x, 21, inner=(x <= 13))
    c.shadow(4, 22, inner=False)
    c.shadow(12, 22, inner=False)
    for y in range(5, 21):
        c.shadow(14, y, inner=(y >= 12))

    # --- Main Cream Medical Headwall Console Box (x=2..13, y=3..20) ---
    # Top wall seam & bright sunlit 3/4 upper ledge (위 테 밝게: y=3..4)
    c.hline(2, 13, 3, cream[2])
    c.set(13, 3, cream[1])
    c.hline(2, 13, 4, cream[6])   # crisp bright cream top rim!
    c.set(2, 4, cream[5]); c.set(12, 4, cream[5]); c.set(13, 4, cream[3])

    # Console body fill & subtle weathered cream vertical gradient (y=5..19)
    for y in range(5, 20):
        for x in range(2, 14):
            if x == 2:
                # Brushed aluminum/cream left vertical trim rail catching top-left light
                c.set(x, y, cream[5] if y < 14 else cream[4])
            elif x == 13:
                # Shaded right vertical trim rail
                c.set(x, y, cream[1] if y < 15 else cream[0])
            elif y == 19:
                # Shaded lower bezel above bottom shadow
                c.set(x, y, cream[2] if x < 9 else cream[1])
            else:
                if x + y < 14:
                    col = cream[5]
                elif x > 10 or y > 16:
                    col = cream[3] if ((x + y) % 5 != 0) else kin[3]
                else:
                    col = cream[4]
                c.set(x, y, col)

    # Bottom dark console rim (y=20)
    c.hline(2, 13, 20, cream[0])
    c.set(2, 20, cream[1])

    # Corner mounting screws on console face
    c.set(3, 5, steel[4]); c.set(12, 5, steel[3])

    # 1) Upper Recessed Over-Bed Reading Light (위 작은 등, x=4..11, y=5..8)
    c.hline(4, 11, 5, steel[3])  # metallic upper reflector hood
    for x in range(4, 12):
        if x in (4, 11):
            c.set(x, 6, steel[4] if x == 4 else steel[2])
            c.set(x, 7, steel[3] if x == 4 else steel[1])
        else:
            # Warm frosted acrylic hospital lamp diffuser
            c.set(x, 6, yel[5] if x < 9 else yel[4])
            c.set(x, 7, cream[6] if x in (6, 7) else yel[4])
    c.hline(4, 11, 8, cream[5])  # warm light spill on lower lamp lip!
    c.hline(3, 12, 9, cream[2])  # horizontal modular seam groove

    # 2) Medical Gas Outlets (산소(초록)·흡인(흰) 둥근 꼭지, y=10..14)
    #    Left: Green Oxygen (산소) round coupler at x=4..7, y=10..13
    c.rect(4, 10, 7, 13, steel[4])         # brushed metal wall plate
    c.set(4, 10, cw[4]); c.set(7, 13, steel[2])
    # Round green O2 quick-connect port
    c.set(5, 10, grn[4]); c.set(6, 10, grn[3])
    c.set(4, 11, grn[4]); c.set(5, 11, grn[5]); c.set(6, 11, grn[0]); c.set(7, 11, grn[2])
    c.set(4, 12, grn[3]); c.set(5, 12, grn[2]); c.set(6, 12, grn[2]); c.set(7, 12, grn[1])
    c.set(5, 13, grn[1]); c.set(6, 13, steel[2])

    #    Right: White Vacuum/Suction (흡인) round coupler at x=8..11, y=10..13
    c.rect(8, 10, 11, 13, steel[3])        # brushed metal wall plate
    c.set(11, 13, steel[1])
    # Round white suction quick-connect port
    c.set(9, 10, white[6]); c.set(10, 10, cw[4])
    c.set(8, 11, white[6]); c.set(9, 11, white[6]); c.set(10, 11, steel[1]); c.set(11, 11, cw[3])
    c.set(8, 12, cw[4]);    c.set(9, 12, white[5]); c.set(10, 12, cw[3]);    c.set(11, 12, cw[2])
    c.set(9, 13, cw[2]);    c.set(10, 13, steel[2])

    # 3) Nurse-Call & Service Button Strip (호출 버튼 줄, x=3..12, y=15..18)
    c.hline(3, 12, 15, cream[2])  # recessed channel top shadow
    c.rect(3, 16, 12, 18, kin[2])
    # Red Nurse-Call Socket (x=4..5, y=16..17)
    c.set(4, 16, red[4]); c.set(5, 16, red[3])
    c.set(4, 17, red[2]); c.set(5, 17, red[1])
    # Amber Reset/Staff Presence Button (x=7..8, y=16..17)
    c.set(7, 16, yel[4]); c.set(8, 16, yel[3])
    c.set(7, 17, yel[2]); c.set(8, 17, yel[1])
    # Blue Auxiliary Monitor Port (x=10..11, y=16..17)
    c.set(10, 16, blue[4]); c.set(11, 16, blue[3])
    c.set(10, 17, blue[2]); c.set(11, 17, blue[1])

    # 4) Dangling Nurse-Call Cord & Handheld Pendant (아래로 늘어진 호출 줄, y=18..29)
    # Molded strain-relief plug boot plugged into the red nurse-call jack at x=5
    c.set(5, 18, steel[4]); c.set(6, 18, cream[1])
    # Draped flexible gray-white medical cord with subtle S-sway (y=19..24) + wall shadow
    cord_pts = [
        (5, 19, cw[3]), (5, 20, steel[4]), (5, 21, steel[3]),
        (5, 22, cw[3]), (6, 23, cw[3]),    (5, 24, steel[4]),
    ]
    for cx, cy, ccol in cord_pts:
        c.set(cx, cy, ccol)
        if cy >= 22:
            c.shadow(cx + 1, cy, inner=False)

    # Ergonomic White Handheld Nurse-Call Pendant (x=4..6, y=25..28) + Red Thumb Button!
    c.set(4, 25, cw[3]);    c.set(5, 25, white[6]); c.set(6, 25, cw[2])
    c.set(4, 26, white[6]); c.set(5, 26, red[4]);   c.set(6, 26, cw[3])   # red call button!
    c.set(4, 27, white[5]); c.set(5, 27, red[2]);   c.set(6, 27, cw[2])
    c.set(4, 28, cw[2]);    c.set(5, 28, cw[3]);    c.set(6, 28, steel[2])
    # Subtle drop shadow of pendant against lower wall (y=26..29)
    c.shadow(7, 26, inner=False)
    c.shadow(7, 27, inner=False)
    c.shadow(7, 28, inner=False)
    c.shadow(5, 29, inner=True)
    c.shadow(6, 29, inner=False)

    return c.save("jp-ogv2-in-hs-bed-headwall.png")


# =============================================================================
# 5. jp-ogv2-in-hs-wheelchair.png (16x32, 1x2)
#    휠체어(접이식·남향) — 남색 천 좌판을 위에서 보고, 등받이가 뒤로 솟고,
#    양옆 큰 은색 바퀴(손잡이 테)와 앞 발판
# =============================================================================
def gen_wheelchair() -> Path:
    c = Canvas(16, 32)
    navy, blue = R["navy"], R["blue"]
    steel, cw, white, kuro = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    ink = R["ink"]

    # --- Ground Contact Shadow (under wheels, X-frame & front footplates, y=25..29) ---
    for y in range(26, 29):
        for x in range(2, 15):
            if y == 28 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 27 and 3 <= x <= 13))
    c.shadow(1, 25, inner=False)
    c.shadow(14, 25, inner=True)
    c.shadow(15, 24, inner=False)
    c.shadow(15, 25, inner=False)

    # --- Rear Rubber Push Handles & Chrome Upright Posts (y=5..14) ---
    # Angled dark-gray grip handles at top of rear frame (x=3..4 and x=11..12, y=5..7)
    c.set(3, 5, kuro[3]); c.set(4, 5, kuro[2])
    c.set(3, 6, kuro[4]); c.set(4, 6, kuro[1])
    c.set(11, 5, kuro[3]); c.set(12, 5, kuro[1])
    c.set(11, 6, kuro[2]); c.set(12, 6, kuro[0])
    # Gleaming tubular chrome vertical backrest posts (x=3 and x=12, y=7..14)
    for y in range(7, 15):
        c.set(3, y, cw[5] if y < 11 else steel[5])
        c.set(12, y, steel[5] if y < 10 else steel[3])

    # --- Tall Slung Navy Canvas Backrest (등받이가 뒤로 솟고, x=4..11, y=7..14) ---
    for y in range(7, 15):
        for x in range(4, 12):
            if y == 7:
                # Slight natural hammock dip in middle of slung canvas top edge!
                if x in (4, 11):
                    c.set(x, y, navy[2])
                elif x in (5, 10):
                    c.set(x, y, navy[1])
                else:
                    continue
            elif y == 8:
                # Curved top canvas hem catching top-left light
                c.set(x, y, navy[4] if x in (5, 6, 7) else (navy[3] if x < 10 else navy[2]))
            elif y == 14:
                # Deep crease where backrest meets horizontal seat canvas
                c.set(x, y, navy[0])
            elif y == 11 and x in (5, 6, 9, 10):
                # Subtle horizontal reinforcement strap stitch across backrest
                c.set(x, y, navy[2])
            else:
                # Taut vertical navy fabric with center folding vertical crease at x=7..8
                if x == 7:
                    col = navy[2]
                elif x == 8:
                    col = navy[3] if y < 12 else navy[2]
                elif x < 7 and y < 12:
                    col = navy[3] if x != 4 else navy[4]
                elif x > 9 or y == 13:
                    col = navy[1]
                else:
                    col = navy[2]
                c.set(x, y, col)

    # --- 3/4 Horizontal Navy Sling Seat (남색 천 좌판을 위에서 보고, x=4..11, y=15..20) ---
    for y in range(15, 21):
        for x in range(4, 12):
            if y == 20:
                # Crisp front hem of seat sling + chrome seat-tube tips at x=4, 11
                if x in (4, 11):
                    c.set(x, y, steel[5] if x == 4 else steel[4])
                else:
                    c.set(x, y, navy[1] if x > 7 else navy[2])
            elif y == 19:
                # Sunlit front roll of horizontal navy seat canvas!
                c.set(x, y, blue[4] if x in (5, 6) else (navy[4] if x < 9 else navy[3]))
            else:
                # 3/4 top seat plane (y=15..18) with center folding seam (접이식 주름)
                if x == 7:
                    col = navy[1] if y in (16, 17) else navy[2]
                elif x == 8:
                    col = blue[3] if y in (16, 17) else navy[3]
                elif x <= 6:
                    col = navy[4] if (y >= 16 and x == 5) else navy[3]
                else:
                    col = navy[3] if y >= 17 else navy[2]
                c.set(x, y, col)

    # --- Padded Desk-Length Armrests in 3/4 (x=2..3 and x=12..13, y=12..16) ---
    # Left armrest: padded dark-charcoal top receding north-to-south + chrome support tube
    c.set(2, 12, kuro[4]); c.set(3, 12, kuro[5])
    c.set(2, 13, kuro[4]); c.set(3, 13, kuro[3])
    c.set(2, 14, kuro[3]); c.set(3, 14, kuro[2])
    c.set(3, 15, steel[5]); c.set(3, 16, steel[4])
    # Right armrest
    c.set(12, 12, kuro[4]); c.set(13, 12, kuro[2])
    c.set(12, 13, kuro[3]); c.set(13, 13, kuro[1])
    c.set(12, 14, kuro[2]); c.set(13, 14, kuro[1])
    c.set(12, 15, steel[4]); c.set(12, 16, steel[3])

    # --- Under-Seat Folding Chrome X-Brace (접이식 X자 프레임, x=5..10, y=21..24) ---
    c.rect(5, 21, 10, 23, ink[0])
    # Diagonal crossing tubular steel bars!
    x_brace = [
        (5, 21, steel[5]), (6, 21, steel[3]), (9, 21, steel[4]), (10, 21, steel[2]),
        (6, 22, steel[4]), (7, 22, cw[5]),    (8, 22, steel[5]), (9, 22, steel[2]),
        (5, 23, steel[3]), (6, 23, steel[4]), (9, 23, steel[4]), (10, 23, steel[2]),
    ]
    for bx, by, bcol in x_brace:
        c.set(bx, by, bcol)

    # --- Large Side Silver Rear Wheels + Handrims (양옆 큰 은색 바퀴(손잡이 테), y=13..24) ---
    # Left Big Wheel (x=1..2, axle at y=18..19)
    left_wheel = [
        (2, 13, kuro[2]),
        (1, 14, kuro[2]), (2, 14, steel[5]),
        (1, 15, steel[6]), (2, 15, kuro[2]),   # gleaming outer silver handrim (손잡이 테)!
        (1, 16, cw[5]),    (2, 16, steel[4]),
        (1, 17, steel[6]), (2, 17, kuro[1]),
        (1, 18, cw[5]),    (2, 18, white[6]),  # bright chrome hub cap
        (1, 19, steel[5]), (2, 19, steel[5]),
        (1, 20, steel[5]), (2, 20, kuro[1]),
        (1, 21, steel[4]), (2, 21, steel[3]),
        (1, 22, steel[3]), (2, 22, kuro[2]),
        (1, 23, kuro[2]),  (2, 23, steel[4]),
        (2, 24, kuro[1]),
    ]
    for wx, wy, wcol in left_wheel:
        c.set(wx, wy, wcol)

    # Right Big Wheel (x=13..14, axle at y=18..19)
    right_wheel = [
        (13, 13, kuro[2]),
        (13, 14, steel[5]), (14, 14, kuro[1]),
        (13, 15, kuro[2]),  (14, 15, steel[5]),  # gleaming silver handrim!
        (13, 16, steel[4]), (14, 16, steel[6]),
        (13, 17, kuro[1]),  (14, 17, steel[5]),
        (13, 18, steel[6]), (14, 18, steel[4]),  # chrome hub cap
        (13, 19, steel[4]), (14, 19, steel[3]),
        (13, 20, kuro[1]),  (14, 20, steel[4]),
        (13, 21, steel[3]), (14, 21, steel[3]),
        (13, 22, kuro[1]),  (14, 22, kuro[2]),
        (13, 23, steel[3]), (14, 23, kuro[1]),
        (13, 24, kuro[0]),
    ]
    for wx, wy, wcol in right_wheel:
        c.set(wx, wy, wcol)

    # --- Front Leg Hangers, Small Caster Wheels & Flip-Up Footplates (앞 발판, y=21..27) ---
    # Vertical chrome front leg tubes (x=4 and x=11, y=21..24)
    for y in range(21, 25):
        c.set(4, y, cw[5] if y < 23 else steel[5])
        c.set(11, y, steel[4] if y < 23 else steel[3])

    # Small front caster forks & dark rubber caster wheels (x=3, y=24..27 and x=12, y=24..27)
    c.set(3, 24, steel[5]); c.set(3, 25, kuro[3]); c.set(3, 26, kuro[2]); c.set(3, 27, kuro[0])
    c.set(12, 24, steel[4]); c.set(12, 25, kuro[2]); c.set(12, 26, kuro[1]); c.set(12, 27, kuro[0])

    # Twin Flip-Up Ribbed Footplates (앞 발판: left x=4..6, right x=9..11, y=24..26; 2px gap at x=7..8!)
    # Left footplate
    c.set(4, 24, steel[5]); c.set(5, 24, steel[4]); c.set(6, 24, steel[3])
    c.set(4, 25, steel[6]); c.set(5, 25, kuro[3]);  c.set(6, 25, steel[4])
    c.set(4, 26, kuro[1]);  c.set(5, 26, kuro[2]);  c.set(6, 26, kuro[1])
    # Right footplate
    c.set(9, 24, steel[4]); c.set(10, 24, steel[4]); c.set(11, 24, steel[3])
    c.set(9, 25, steel[5]); c.set(10, 25, kuro[3]);  c.set(11, 25, steel[3])
    c.set(9, 26, kuro[1]);  c.set(10, 26, kuro[1]);  c.set(11, 26, kuro[0])

    return c.save("jp-ogv2-in-hs-wheelchair.png")


# =============================================================================
# 6. jp-ogv2-in-hs-ward-bed.png (16x48, 1x3)
#    병실 침대(난간·하늘색 이불) — 크림 머리판, 흰 시트·베개 위에 하늘색 이불 접혀 덮임,
#    위쪽 양옆 은색 사이드 난간, 발치 판과 바퀴
# =============================================================================
def gen_ward_bed() -> Path:
    c = Canvas(16, 48)
    cream, kin = R["cream"], R["kinari"]
    white, cw = R["white"], R["coolwhite"]
    blue, glass, tile = R["blue"], R["glass"], R["tile"]
    steel, kuro, red = R["steel"], R["kuro"], R["red"]

    # --- Ground Contact Shadow (bottom casters & right side, y=44..47, x=2..15) ---
    for y in range(44, 47):
        for x in range(2, 15):
            if y == 46 and (x < 4 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 45 and 3 <= x <= 13))
    for y in range(10, 45):
        c.shadow(14, y, inner=(y >= 29))
        if y >= 30:
            c.shadow(15, y, inner=False)

    # --- 1) Cream Molded Hospital Headboard (크림 머리판이 벽 앞에 솟고, x=2..13, y=3..11) ---
    c.hline(3, 12, 3, cream[1])
    # Corner roller bumpers at top-north corners (x=2, 13, y=4)
    c.set(2, 4, tile[4]); c.set(13, 4, tile[2])
    # Bright sunlit 3/4 top rim of headboard (y=4, x=3..12)
    for x in range(3, 13):
        c.set(x, 4, cream[6] if x < 10 else cream[5])

    # Molded headboard face with 2 horizontal ergonomic hospital grip slots (y=5..10)
    for y in range(5, 11):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, cream[4] if y < 9 else cream[3])
            elif x == 13:
                c.set(x, y, cream[0])
            elif y in (6, 8) and 4 <= x <= 11:
                # Recessed horizontal molded grooves!
                c.set(x, y, cream[2] if x < 9 else kin[1])
            elif y in (5, 7, 9):
                c.set(x, y, cream[5] if x < 9 else cream[4])
            else:
                c.set(x, y, cream[3] if x < 9 else cream[2])

    # --- 2) Upper White Fitted Hospital Sheet & Plump Pillow (흰 시트·베개, x=2..13, y=10..19) ---
    for y in range(11, 19):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, cw[2])
            elif x == 13:
                c.set(x, y, cw[0])
            elif y == 11:
                # Slight shadow right in front of cream headboard
                c.set(x, y, cw[3] if x < 9 else cw[2])
            else:
                c.set(x, y, white[6] if x < 8 else (white[5] if x < 11 else cw[4]))

    # Plump White Hospital Pillow (x=4..11, y=10..15) + 1px cast shadow at y=16
    c.hline(5, 10, 10, cw[2])
    # y=11: sunlit upper pillow crown
    c.set(4, 11, cw[3]);    c.set(5, 11, white[6]); c.set(6, 11, white[6]); c.set(7, 11, white[6])
    c.set(8, 11, white[6]); c.set(9, 11, white[5]); c.set(10, 11, white[5]); c.set(11, 11, cw[2])
    # y=12..13: plump pillow belly with subtle head-rest dimple in center
    c.set(4, 12, white[5]); c.set(5, 12, white[6]); c.set(6, 12, cw[5]);    c.set(7, 12, cw[4])
    c.set(8, 12, cw[4]);    c.set(9, 12, white[5]); c.set(10, 12, cw[4]);    c.set(11, 12, cw[2])
    c.set(4, 13, white[5]); c.set(5, 13, white[5]); c.set(6, 13, white[6]); c.set(7, 13, white[5])
    c.set(8, 13, cw[4]);    c.set(9, 13, cw[4]);    c.set(10, 13, cw[3]);    c.set(11, 13, cw[1])
    # y=14..15: shaded plump lower pillow edge + cast shadow on white sheet at y=15..16
    c.set(4, 14, cw[2]);    c.set(5, 14, cw[3]);    c.set(6, 14, cw[3]);    c.set(7, 14, cw[3])
    c.set(8, 14, cw[2]);    c.set(9, 14, cw[2]);    c.set(10, 14, cw[2]);    c.set(11, 14, cw[1])
    c.hline(5, 11, 15, cw[1])  # crisp pillow cast shadow onto crisp white sheet!

    # --- 3) Folded-Back White Top Sheet Collar (x=2..13, y=18..21) ---
    c.hline(3, 12, 18, cw[3])
    for x in range(2, 14):
        if x == 2:
            c.set(x, 19, cw[3]); c.set(x, 20, cw[2])
        elif x == 13:
            c.set(x, 19, cw[1]); c.set(x, 20, cw[0])
        else:
            c.set(x, 19, white[6] if x < 10 else white[5])
            c.set(x, 20, white[5] if x < 8 else cw[4])
    # Gentle natural turn-down sheet overlap onto sky-blue blanket at y=21
    for x in range(2, 14):
        if x in (4, 5, 6):
            c.set(x, 21, white[5])
        elif x in (2, 13):
            c.set(x, 21, blue[1])
        else:
            c.set(x, 21, blue[3] if x < 9 else blue[2])

    # --- 4) Folded Sky-Blue Hospital Blanket (하늘색 이불이 접혀 덮였다, x=2..13, y=22..36) ---
    for y in range(22, 37):
        for x in range(2, 14):
            if y == 36:
                # Crisp white lower mattress sheet peeking at foot tuck!
                if x in (2, 13):
                    c.set(x, y, cw[1])
                else:
                    c.set(x, y, white[5] if x < 9 else cw[3])
                continue
            if x == 2:
                # Tucked left blanket drop
                c.set(x, y, blue[3] if y < 32 else blue[2])
                continue
            if x == 13:
                # Shaded right tucked blanket side
                c.set(x, y, blue[1])
                continue
            if x == 12:
                # Rounded right mattress edge falloff
                c.set(x, y, blue[3] if y < 29 else blue[2])
                continue

            # Horizontal folded-over blanket cuff/layer across mid-lower bed (y=29..30)!
            if y == 29:
                c.set(x, y, blue[3] if x < 9 else blue[2])
                continue
            if y == 30:
                c.set(x, y, glass[6] if x < 7 else (blue[5] if x < 11 else blue[4]))
                continue

            # Soft 3D diagonal hospital blanket drape folds (top-left sunlit sky-blue!)
            diag_a = (x + y - 28 == 0) and (23 <= y <= 27) and (4 <= x <= 9)
            diag_b = (x + y - 37 == 0) and (31 <= y <= 34) and (4 <= x <= 8)
            if diag_a or diag_b:
                col = blue[3]  # soft fabric crease trough
            elif ((x + y - 29 == 0) and (23 <= y <= 27)) or ((x + y - 38 == 0) and (31 <= y <= 34)):
                col = glass[6] if x <= 6 else blue[5]  # sunlit ridge beside crease!
            elif x <= 6 and y <= 27:
                col = blue[5] if ((x + y) % 4 != 0) else glass[6]
            elif y == 35:
                col = blue[3]  # tucked foot crease before footboard
            else:
                col = blue[4] if x < 10 else blue[3]
            c.set(x, y, col)

    # --- 5) Silver Collapsible Side Safety Rails on Upper Flanks (위쪽 양옆 은색 사이드 난간) ---
    # Left Side Rail (x=1..2, y=13..27) & Right Side Rail (x=13..14, y=13..27)
    # Rounded end knuckles at y=13 & y=27 + gleaming chrome top bar + vertical stanchions!
    c.set(1, 13, steel[4]); c.set(2, 13, steel[5])
    c.set(13, 13, steel[5]); c.set(14, 13, steel[2])
    for y in range(14, 27):
        # Left rail: bright chrome top bar along x=1, slotted rail stanchions at x=2 every 4px
        c.set(1, y, cw[5] if y < 21 else steel[6])
        if y in (15, 19, 23, 26):
            c.set(2, y, steel[4])  # chrome rail cross-stanchion post!
        # Right rail: chrome top bar along x=13, dark metallic outer edge at x=14
        c.set(13, y, steel[6] if y < 20 else steel[5])
        c.set(14, y, steel[2] if y < 22 else steel[1])
        if y in (15, 19, 23, 26):
            c.set(12, y, steel[3])  # inner stanchion bracket
    c.set(1, 27, steel[3]); c.set(2, 27, steel[2])
    c.set(13, 27, steel[3]); c.set(14, 27, steel[1])

    # --- 6) Molded Cream Footboard, Chart Holder & Locking Casters (발치 판과 바퀴, y=37..45) ---
    # Footboard 3/4 top edge rising cleanly at foot of bed (y=37..38, x=2..13)
    c.hline(2, 13, 37, cream[2])
    c.set(2, 38, tile[4]); c.set(13, 38, tile[2])  # corner blue roller bumpers
    for x in range(3, 13):
        c.set(x, 38, cream[6] if x < 10 else cream[5])

    # Shaded front face of molded cream footboard (y=39..41, x=2..13)
    for y in range(39, 42):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, cream[4] if y < 41 else cream[3])
            elif x == 13:
                c.set(x, y, cream[0])
            elif y == 41:
                c.set(x, y, cream[2] if x < 9 else cream[1])
            else:
                c.set(x, y, cream[4] if (y == 39 and x < 9) else cream[3])

    # Clip-on Patient Medical Chart / Bed-Card Holder centered on footboard (x=6..9, y=39..41)
    c.rect(6, 39, 9, 41, steel[3])
    c.set(7, 39, blue[3]); c.set(8, 39, blue[3])   # blue hospital chart header bar
    c.set(7, 40, white[6]); c.set(8, 40, cw[4])    # crisp white patient card

    # Electric bed steel lower bumper chassis (y=42, x=2..13)
    for x in range(2, 14):
        if x == 2:
            c.set(x, 42, steel[4])
        elif x == 13:
            c.set(x, 42, kuro[1])
        else:
            c.set(x, 42, steel[4] if x < 8 else steel[3])
    c.hline(5, 10, 43, kuro[0])  # recessed actuator bar under chassis

    # Twin Hospital Locking Swivel Casters (바퀴: left x=3..4, right x=11..12, y=43..45)
    # Left caster + tiny red central brake tab at (5, 43)
    c.set(3, 43, cw[5]);    c.set(4, 43, steel[4]); c.set(5, 43, red[3])
    c.set(3, 44, kuro[3]);  c.set(4, 44, steel[5])
    c.set(3, 45, kuro[1]);  c.set(4, 45, kuro[0])
    # Right caster + red brake tab at (10, 43)
    c.set(10, 43, red[2]);  c.set(11, 43, steel[4]); c.set(12, 43, steel[2])
    c.set(11, 44, steel[4]); c.set(12, 44, kuro[2])
    c.set(11, 45, kuro[1]);  c.set(12, 45, kuro[0])

    return c.save("jp-ogv2-in-hs-ward-bed.png")


def main() -> None:
    outputs = [
        gen_bench_torn_n(),
        gen_bench_torn_s(),
        gen_morgue_drawers(),
        gen_bed_headwall(),
        gen_wheelchair(),
        gen_ward_bed(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
