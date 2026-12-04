#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 3 Batch 17 (b17_st-lawn).

Generates 6 Gold-standard 3/4 top-down RPG assets for `jp-city`:
  1. jp-ogv2-st-lawn-accent-3.png    (16x16, 1x1) - Calm low-contrast lawn grass tuft & clover/wildflower decal
  2. jp-ogv2-st-lawn-accent-4.png    (16x16, 1x1) - Calm low-contrast lawn grass & dandelion/white blossom decal
  3. jp-ogv2-st-tarmac-patch-big.png (32x16, 2x1) - Weathered Japanese street asphalt repair patch decal
  4. jp-ogv2-stage-platform.png      (32x64, 2x4) - Outdoor schoolyard/festival timber-and-steel stage platform
  5. jp-ogv2-subway-backwall.png     (16x48, 1x3) - Tokyo Metro glazed tile backwall w/ line band & kickplate
  6. jp-ogv2-subway-sign-exit.png    (48x32, 3x2) - Suspended illuminated yellow-and-black EXIT (出口) sign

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
# 1. jp-ogv2-st-lawn-accent-3.png (16x16, 1x1)
#    Calm low-contrast lawn grass tuft & tiny clover/wildflower accent decal
# =============================================================================
def gen_lawn_accent_3() -> Path:
    c = Canvas(16, 16)
    lawn = R["lawn"]
    fol = R["foliage"]
    moss = R["moss"]
    earth = R["earth"]
    pnk = R["pink"]
    crm = R["cream"]

    # Soft worn-earth & mossy soil peek beneath the clover tuft (zero harsh outlines!)
    earth_dots = [
        (6, 10, earth[3]), (7, 10, earth[4]), (8, 10, earth[2]),
        (5, 11, earth[2]), (6, 11, earth[3]), (7, 11, earth[2]), (9, 11, moss[3]),
        (6, 12, moss[2]), (7, 12, earth[1]),
    ]
    for x, y, col in earth_dots:
        c.set(x, y, col)

    # Low-contrast layered grass tuft & 3-leaf clover mat (outer edges stay soft lawn[2..4])
    blades = [
        # Small upper-right satellite clover trefoil (x=11..13, y=3..4)
        (12, 3, lawn[5]), (11, 4, lawn[4]), (12, 4, lawn[3]), (13, 4, lawn[4]),
        # Upper-left sunlit grass blades
        (4, 4, lawn[5]),
        (3, 5, lawn[4]), (4, 5, fol[6]), (5, 5, lawn[4]), (8, 5, lawn[5]),
        (2, 6, lawn[3]), (3, 6, lawn[5]), (4, 6, lawn[4]), (5, 6, lawn[3]),
        (6, 6, moss[4]), (7, 6, lawn[5]), (8, 6, lawn[4]), (9, 6, lawn[3]), (11, 6, lawn[4]),
        # Mid clover & grass cluster
        (2, 7, lawn[3]), (3, 7, lawn[4]), (4, 7, lawn[3]), (5, 7, lawn[2]), (6, 7, lawn[4]),
        (7, 7, lawn[3]), (8, 7, lawn[5]), (9, 7, lawn[3]), (10, 7, lawn[4]), (11, 7, lawn[3]), (12, 7, moss[3]),
        (3, 8, moss[3]), (4, 8, lawn[4]), (5, 8, lawn[3]), (6, 8, lawn[2]), (7, 8, lawn[3]),
        (8, 8, lawn[2]), (9, 8, lawn[4]), (10, 8, lawn[5]), (11, 8, lawn[3]), (12, 8, lawn[2]),
        # Lower soft clover leaves & tucked leaf-base shade (lawn[1] only tucked inside)
        (3, 9, lawn[2]), (4, 9, lawn[3]), (5, 9, lawn[1]), (6, 9, lawn[3]),
        (8, 9, lawn[1]), (9, 9, lawn[3]), (10, 9, lawn[4]), (11, 9, lawn[2]), (13, 9, lawn[3]),
        (4, 10, lawn[2]), (9, 10, lawn[2]), (10, 10, lawn[3]), (11, 10, moss[3]), (12, 10, lawn[2]),
        (8, 11, lawn[3]), (10, 11, lawn[2]),
        # Small lower-left & lower-right organic stray blades
        (2, 11, lawn[4]), (3, 12, lawn[3]),
        (12, 12, lawn[4]), (11, 13, lawn[3]),
    ]
    for x, y, col in blades:
        c.set(x, y, col)

    # Tiny delicate wild clover blossoms (soft pink-lavender & warm cream, calm contrast)
    c.set(5, 6, pnk[5])
    c.set(6, 7, pnk[4])
    c.set(10, 7, crm[5])
    c.set(10, 8, pnk[4])
    c.set(9, 9, fol[6])

    return c.save("jp-ogv2-st-lawn-accent-3.png")


# =============================================================================
# 2. jp-ogv2-st-lawn-accent-4.png (16x16, 1x1)
#    Calm low-contrast lawn accent decal variant 4 (dandelion/white blossom & grass)
# =============================================================================
def gen_lawn_accent_4() -> Path:
    c = Canvas(16, 16)
    lawn = R["lawn"]
    fol = R["foliage"]
    moss = R["moss"]
    yel = R["yellow"]
    crm = R["cream"]
    cw = R["coolwhite"]

    # Calm fanning soft grass blades across natural sub-tufts (zero harsh outlines!)
    tuft = [
        # Tiny upper-left stray sprout
        (2, 3, lawn[4]), (3, 4, lawn[3]),
        # Main upper-left & right-center soft blades
        (5, 4, lawn[5]), (9, 4, lawn[4]),
        (4, 5, lawn[4]), (5, 5, lawn[4]), (6, 5, moss[4]), (9, 5, lawn[5]), (10, 5, lawn[3]),
        (2, 6, lawn[3]), (3, 6, fol[5]), (4, 6, lawn[4]), (6, 6, lawn[3]),
        (7, 6, lawn[4]), (8, 6, lawn[5]), (9, 6, lawn[3]), (12, 6, lawn[4]),
        # Mid body blades
        (3, 7, lawn[3]), (4, 7, lawn[5]), (5, 7, lawn[3]), (6, 7, lawn[2]),
        (7, 7, lawn[4]), (8, 7, lawn[3]), (9, 7, lawn[4]), (10, 7, moss[4]), (11, 7, lawn[3]), (12, 7, lawn[3]),
        (2, 8, lawn[2]), (3, 8, lawn[4]), (4, 8, lawn[3]), (5, 8, lawn[1]),
        (6, 8, lawn[3]), (7, 8, lawn[2]), (8, 8, lawn[4]), (9, 8, lawn[2]),
        (10, 8, lawn[4]), (11, 8, lawn[5]), (12, 8, lawn[2]), (13, 8, lawn[3]),
        # Soft ground-hugging lower blades
        (3, 9, moss[3]), (4, 9, lawn[2]), (5, 9, lawn[3]), (6, 9, lawn[4]),
        (7, 9, lawn[1]), (8, 9, lawn[3]), (9, 9, lawn[3]), (10, 9, lawn[2]),
        (11, 9, lawn[3]), (12, 9, moss[3]),
        (5, 10, lawn[2]), (6, 10, lawn[3]), (7, 10, moss[3]), (8, 10, lawn[2]),
        (9, 10, lawn[4]), (10, 10, lawn[3]), (11, 10, lawn[2]),
        (6, 11, lawn[3]), (7, 11, lawn[2]), (9, 11, lawn[2]),
        # Subtle lower-right satellite grass & white clover floret
        (12, 11, lawn[4]), (13, 11, crm[5]), (12, 12, lawn[3]), (13, 12, lawn[2]),
    ]
    for x, y, col in tuft:
        c.set(x, y, col)

    # Subtle golden dandelion blossom (upper-left at x=5..6, y=6..7)
    c.set(5, 6, yel[5])
    c.set(6, 6, yel[4])
    c.set(5, 7, yel[3])

    # Delicate white wildflower / dandelion puff blossom (right cluster x=10..11, y=6..7)
    c.set(10, 6, crm[6])
    c.set(11, 6, cw[4])
    c.set(10, 7, moss[5])

    # Tiny secondary white floret bud on lower-left (x=4, y=8)
    c.set(4, 8, crm[5])
    c.set(8, 6, fol[6])

    return c.save("jp-ogv2-st-lawn-accent-4.png")


# =============================================================================
# 3. jp-ogv2-st-tarmac-patch-big.png (32x16, 2x1)
#    Weathered Japanese street asphalt repair patch decal (organic tarred edges)
# =============================================================================
def gen_tarmac_patch_big() -> Path:
    c = Canvas(32, 16)
    tar = R["tarmac"]
    asp = R["asphalt"]
    pav = R["pavement"]
    lane = R["lane"]

    # Asymmetric Japanese street utility-trench repair patch (notched saw-cut + rolled cold-patch)
    # Left utility bay sits slightly higher (y=2..12), right cold-patch jogs slightly lower (y=3..13)
    row_spans: dict[int, tuple[int, int]] = {
        2: (4, 19),
        3: (2, 27),
        4: (2, 29),
        5: (1, 29),
        6: (1, 30),
        7: (1, 30),
        8: (2, 30),
        9: (2, 29),
        10: (2, 29),
        11: (3, 28),
        12: (5, 28),
        13: (15, 26),
    }

    for y, (x0, x1) in row_spans.items():
        y_prev = row_spans.get(y - 1)
        y_next = row_spans.get(y + 1)
        for x in range(x0, x1 + 1):
            is_left = (x == x0)
            is_right = (x == x1)
            is_top = (y_prev is None) or (x < y_prev[0]) or (x > y_prev[1])
            is_bot = (y_next is None) or (x < y_next[0]) or (x > y_next[1])

            if is_top or is_bot or is_left or is_right:
                # Calm bitumen/tar sealant joint (intermittent tar[0] beads + soft tar[1..2] blend)
                edge_hash = (x * 5 + y * 3) % 6
                if edge_hash == 0:
                    c.set(x, y, asp[0])
                elif edge_hash in (1, 2, 3):
                    c.set(x, y, tar[0] if (is_top or is_left) else tar[1])
                else:
                    c.set(x, y, tar[1] if (is_top or is_left) else tar[2])
                continue

            # Subtle top-left compacted-asphalt rim highlight just inside the tar joint
            if (y == 3 and 4 <= x <= 18) or (y == 4 and 20 <= x <= 26):
                c.set(x, y, tar[4] if x % 3 != 0 else tar[3])
                continue
            if x == x0 + 1 and 4 <= y <= 10:
                c.set(x, y, tar[4] if y < 8 else tar[3])
                continue

            # Two-stage municipal road repair: weathered rolled tarmac (left) + newer cold-patch (right)
            h = (x * 7 + y * 13 + (x ^ y)) % 17
            if x >= 19 and y >= 4:
                if h == 0:
                    col = tar[4]
                elif h in (1, 2, 3, 4):
                    col = tar[2]
                elif h == 5:
                    col = tar[0]
                else:
                    col = tar[1]
            else:
                if h == 0:
                    col = lane[0]
                elif h in (1, 2):
                    col = tar[5]
                elif h in (3, 4, 5):
                    col = tar[4]
                elif h in (6, 7):
                    col = tar[1]
                elif h == 8:
                    col = pav[2]
                else:
                    col = tar[2] if (x + y) % 2 == 0 else tar[3]
            c.set(x, y, col)

    # Stepped internal tarred saw-cut joint between the two repair pours (x=18..19, y=3..12)
    for y in range(3, 13):
        jx = 18 if y < 8 else 19
        c.set(jx, y, tar[0] if y % 2 == 0 else tar[1])
        c.set(jx + 1, y, tar[3] if y < 9 else tar[2])

    # Subtle weathered hairline crack & crushed-granite aggregate flecks
    for cx, cy in [(7, 6), (8, 7), (9, 7), (10, 8)]:
        c.set(cx, cy, tar[0])
    for ax, ay, acol in [
        (6, 5, lane[1]), (13, 5, tar[5]), (15, 8, lane[0]),
        (7, 10, tar[5]), (13, 10, pav[3]), (23, 7, tar[4]), (25, 10, lane[0]),
    ]:
        c.set(ax, ay, acol)

    # Feathered outer asphalt edge crumbs so decal melts organically into street tile
    for fx, fy in [(3, 2), (20, 2), (28, 3), (0, 6), (30, 9), (4, 12), (14, 13), (27, 13)]:
        c.set(fx, fy, tar[2])

    return c.save("jp-ogv2-st-tarmac-patch-big.png")


# =============================================================================
# 4. jp-ogv2-stage-platform.png (32x64, 2x4)
#    Japanese schoolyard/festival raised wooden-and-steel outdoor assembly podium
# =============================================================================
def gen_stage_platform() -> Path:
    c = Canvas(32, 64)
    cedar = R["cedar"]
    wood = R["wood"]
    fw = R["floorwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]

    # --- Ground Contact Shadow (under steel base & protruding front step risers) ---
    for y in range(52, 56):
        for x in range(1, 31):
            c.shadow(x, y, inner=(y <= 54 and 2 <= x <= 29))
    for y in range(56, 62):
        for x in range(5, 28):
            if y == 61 and (x < 7 or x > 25):
                continue
            c.shadow(x, y, inner=(y <= 60 and 6 <= x <= 26))

    # --- Rear Low Galvanized-Steel Safety Stop-Rail & Corner Stanchions (y=2..7) ---
    c.hline(2, 29, 2, steel[1])
    c.hline(1, 30, 3, steel[5])
    c.hline(3, 18, 3, steel[6])
    c.hline(1, 30, 4, steel[2])
    for sx in (1, 15, 29):
        c.vline(sx, 3, 7, steel[5] if sx < 20 else steel[4])
        c.vline(sx + 1, 3, 7, steel[2] if sx < 29 else steel[1])
    c.hline(0, 31, 6, steel[1])
    c.hline(1, 30, 7, steel[4])
    c.set(0, 7, steel[2])
    c.set(31, 7, steel[1])

    # --- 3/4 Slatted Timber Stage Deck Top (y=8..37, x=0..31) ---
    for y in range(8, 38):
        c.set(0, y, steel[2] if y % 8 != 0 else steel[1])
        c.set(1, y, steel[5] if y < 26 else steel[4])
        c.set(30, y, steel[3] if y < 22 else steel[2])
        c.set(31, y, steel[1] if y % 8 != 0 else steel[0])
        if y in (10, 18, 26, 34):
            c.set(1, y, steel[6])
            c.set(30, y, steel[4])

    c.hline(2, 29, 8, wood[2])

    # 9 courses of crisp 3px-high slatted hinoki/cedar deck planks (y=9..35, x=2..29)
    plank_seams = [10, 22, 7, 19, 13, 25, 9, 21, 15]
    for idx in range(9):
        py = 9 + idx * 3
        seam_x = plank_seams[idx]
        for x in range(2, 30):
            lit = (x + idx * 2) < 24
            shd = (x + idx * 2) > 36
            if x == seam_x:
                c.set(x, py, wood[2])
                c.set(x, py + 1, wood[1])
            else:
                if lit:
                    top_col = cedar[6] if ((x + idx) % 7 != 0) else cedar[5]
                elif shd:
                    top_col = cedar[4]
                else:
                    top_col = cedar[5]
                grain = (x * 3 + idx * 5) % 6
                if lit:
                    mid_col = cedar[5] if grain in (0, 1) else (fw[5] if grain == 2 else cedar[4])
                elif shd:
                    mid_col = wood[5] if grain != 0 else cedar[3]
                else:
                    mid_col = cedar[4] if grain in (0, 2, 4) else fw[4]
                c.set(x, py, top_col)
                c.set(x, py + 1, mid_col)

            if x in (6, 25) and (idx % 2 == 1):
                c.set(x, py + 1, steel[3])

            c.set(x, py + 2, wood[2] if (lit and x % 4 != 0) else wood[1])

    # Front Stage Bullnose Edge: grooved yellow safety nosing + heavy steel front apron (y=36..38)
    for x in range(0, 32):
        if x in (0, 31):
            c.set(x, 36, steel[2])
            c.set(x, 37, steel[1])
        elif x in (1, 30):
            c.set(x, 36, steel[6] if x == 1 else steel[4])
            c.set(x, 37, steel[3])
        else:
            c.set(x, 36, yel[5] if (x < 18 and x % 2 == 0) else (yel[4] if x % 2 == 0 else cedar[5]))
            c.set(x, 37, steel[5] if x < 20 else steel[4])
    c.hline(0, 31, 38, kuro[0])

    # --- Raised Stage Front Elevation: Steel Truss Legs + Pleated Festival Skirting (y=39..53) ---
    c.rect(2, 49, 29, 52, kuro[0])
    c.hline(2, 29, 50, steel[2])
    c.hline(2, 29, 51, kuro[1])
    c.set(3, 49, steel[3]); c.set(4, 50, steel[3])
    c.set(28, 49, steel[2]); c.set(27, 50, steel[2])

    for y in range(39, 53):
        c.set(0, y, kuro[1])
        c.set(1, y, steel[5] if y < 48 else steel[4])
        c.set(2, y, steel[2])
        c.set(29, y, steel[3] if y < 47 else steel[2])
        c.set(30, y, steel[1])
        c.set(31, y, kuro[0])
    c.hline(0, 3, 53, steel[3]); c.set(0, 53, kuro[1])
    c.hline(28, 31, 53, steel[2]); c.set(31, 53, kuro[0])

    # Draped Ceremonial Pleated Crimson Stage Skirting (x=3..28, y=39..48)
    for x in range(3, 29):
        c.set(x, 39, yel[4] if (x % 2 == 0) else yel[2])
    for y in range(40, 49):
        for x in range(3, 29):
            pleat = (x - 3) % 3
            lit_side = x < 16
            if y == 48:
                c.set(x, y, yel[3] if pleat == 0 else maple[1])
            elif pleat == 0:
                c.set(x, y, red[4] if (lit_side and y < 45) else red[3])
            elif pleat == 1:
                c.set(x, y, red[2] if y < 46 else maple[2])
            else:
                c.set(x, y, maple[1] if y < 44 else maple[0])

    # --- Protruding 2-Step Steel-and-Timber Front Stair Assembly (x=6..25, y=43..59) ---
    c.vline(5, 44, 52, maple[0])
    c.vline(26, 44, 53, kuro[0])

    def draw_step(x0: int, x1: int, y_tread: int, y_riser_bot: int, seam_x: int) -> None:
        for sy in range(y_tread, y_riser_bot + 1):
            c.set(x0, sy, kuro[1])
            c.set(x0 + 1, sy, steel[5] if sy <= y_tread + 3 else steel[3])
            c.set(x1 - 1, sy, steel[3] if sy <= y_tread + 3 else steel[2])
            c.set(x1, sy, kuro[0])

        c.hline(x0 + 1, x1 - 1, y_tread, wood[1])
        for sx in range(x0 + 2, x1 - 1):
            c.set(sx, y_tread + 1, cedar[6] if sx < 18 else cedar[5])
            c.set(sx, y_tread + 2, cedar[3] if sx == seam_x else (cedar[4] if sx % 3 != 0 else fw[4]))
            c.set(sx, y_tread + 3, cedar[5] if sx < 17 else cedar[4])
        for sx in range(x0 + 1, x1):
            c.set(sx, y_tread + 4, yel[4] if (sx % 2 == 0) else steel[5])
        c.hline(x0 + 1, x1 - 1, y_tread + 5, kuro[0])
        for ry in range(y_tread + 6, y_riser_bot + 1):
            for sx in range(x0 + 2, x1 - 1):
                if ry == y_riser_bot:
                    c.set(sx, ry, kuro[0])
                elif ry == y_tread + 6:
                    c.set(sx, ry, steel[2] if sx < 17 else steel[1])
                else:
                    c.set(sx, ry, kuro[1])

    draw_step(6, 25, 43, 50, seam_x=12)
    draw_step(6, 25, 51, 59, seam_x=19)
    c.set(6, 59, kuro[1]); c.set(7, 59, steel[4])
    c.set(24, 59, steel[3]); c.set(25, 59, kuro[0])

    return c.save("jp-ogv2-stage-platform.png")


# =============================================================================
# 5. jp-ogv2-subway-backwall.png (16x48, 1x3)
#    Tokyo Metro underground tiled station backwall (seamless horizontally!)
# =============================================================================
def gen_subway_backwall() -> Path:
    c = Canvas(16, 48)
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    grn = R["green"]
    tile = R["tile"]
    asp = R["asphalt"]

    # 1) Overhead Ceiling Soffit Channel & Indirect Fluorescent Cove Strip (y=0..3)
    for x in range(16):
        c.set(x, 0, kuro[1])
        c.set(x, 1, steel[2] if x in (0, 8) else (steel[4] if x % 8 < 4 else steel[3]))
        c.set(x, 2, cw[5] if x % 8 in (2, 3, 4, 5) else cw[4])
        c.set(x, 3, cw[2] if x % 8 in (2, 3, 4, 5) else cw[1])

    # 2) Upper Glazed Ceramic Subway Wall Tiles (y=4..26) — seamless 8px running bond
    courses = [
        (4, 7, 8, {0, 8}, "cove"),
        (9, 12, 13, {4, 12}, "upper"),
        (14, 17, 18, {0, 8}, "main"),
        (19, 22, 23, {4, 12}, "main"),
        (24, 26, None, {0, 8}, "trim"),
    ]

    for y0, y1, y_grout, joints, mode in courses:
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(16):
                if x in joints:
                    if mode == "cove":
                        c.set(x, y, cw[0] if y <= 5 else cw[1])
                    else:
                        c.set(x, y, cw[2] if dy == 0 else white[2])
                    continue

                prev_joint = max([j for j in joints if j < x], default=max(joints) - 16)
                tx = x - prev_joint - 1
                tile_parity = ((prev_joint % 16) // 4) % 2

                if mode == "cove":
                    if dy == 0:
                        col = cw[1] if tx < 6 else cw[0]
                    elif dy == 1:
                        col = cw[2] if tx < 5 else cw[1]
                    elif dy == 2:
                        col = cw[4] if tx == 0 else cw[3]
                    else:
                        col = white[5] if tx in (0, 1) else cw[4]
                else:
                    base = white[5] if tile_parity == 0 else cw[4]
                    if dy == 0 and tx < 6:
                        col = white[6]
                    elif tx == 0 and dy < (y1 - y0):
                        col = white[6] if tile_parity == 0 else cw[5]
                    elif dy == (y1 - y0) or tx == 6:
                        col = cw[3] if tile_parity == 0 else white[3]
                    elif (tx == 2 and dy == 1) or (tx == 3 and dy == 2 and tile_parity == 0):
                        col = white[6]
                    else:
                        col = base
                c.set(x, y, col)

        if y_grout is not None:
            grout_col = cw[1] if mode == "cove" else white[2]
            for x in range(16):
                c.set(x, y_grout, cw[1] if x in joints else grout_col)

    # 3) Horizontal Tokyo Metro Line-Color Accent Band (y=27..34)
    for x in range(16):
        c.set(x, 27, steel[3] if x == 0 else (steel[6] if x in (3, 4, 11, 12) else steel[5]))
        c.set(x, 28, white[6])
        if x == 0:
            c.set(x, 29, grn[3])
            c.set(x, 30, grn[2])
            c.set(x, 31, grn[2])
            c.set(x, 32, grn[1])
        else:
            gleam = x in (3, 4, 5)
            c.set(x, 29, grn[5] if gleam else grn[4])
            c.set(x, 30, grn[4] if (gleam or x == 6) else grn[3])
            c.set(x, 31, grn[4] if x == 5 else grn[3])
            c.set(x, 32, grn[2])
        c.set(x, 33, white[5])
        c.set(x, 34, tile[0])

    # 4) Lower Dado Glazed Ceramic Course (y=35..40)
    dado_courses = [
        (35, 37, 38, {4, 12}),
        (39, 40, None, {0, 8}),
    ]
    for y0, y1, y_grout, joints in dado_courses:
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(16):
                if x in joints:
                    c.set(x, y, cw[0])
                    continue
                prev_joint = max([j for j in joints if j < x], default=max(joints) - 16)
                tx = x - prev_joint - 1
                if dy == 0 and tx < 6:
                    c.set(x, y, cw[4])
                elif tx == 0:
                    c.set(x, y, cw[3])
                elif tx == 6 or dy == (y1 - y0):
                    c.set(x, y, cw[1])
                else:
                    c.set(x, y, cw[2])
        if y_grout is not None:
            for x in range(16):
                c.set(x, y_grout, cw[0] if x in joints else cw[1])

    # 5) Sleek Brushed Stainless-Steel Kickplate & Concourse Base Plinth (y=41..47)
    for x in range(16):
        if x == 0:
            # Clean 16px modular stainless panel hair-seam
            c.set(x, 41, steel[4])
            c.set(x, 42, steel[3])
            c.set(x, 43, steel[2])
            c.set(x, 44, steel[2])
            c.set(x, 45, steel[1])
        else:
            gleam = x in (4, 5, 6)
            c.set(x, 41, steel[6])
            c.set(x, 42, steel[6] if gleam else steel[5])
            c.set(x, 43, steel[5] if (gleam or x == 7) else steel[4])
            c.set(x, 44, steel[4] if x in (5, 6, 7) else steel[3])
            c.set(x, 45, steel[2])
        c.set(x, 46, kuro[1])
        c.set(x, 47, asp[0])

    # Subtle flush stainless rivets near panel corners (x=2, 14)
    c.set(2, 42, steel[3])
    c.set(14, 42, steel[3])

    return c.save("jp-ogv2-subway-backwall.png")


# =============================================================================
# 6. jp-ogv2-subway-sign-exit.png (48x32, 3x2)
#    Suspended illuminated yellow-and-black subway EXIT (出口) hanging sign
# =============================================================================
def gen_subway_sign_exit() -> Path:
    c = Canvas(48, 32)
    yel = R["yellow"]
    crm = R["cream"]
    kuro = R["kuro"]
    steel = R["steel"]
    ink = R["ink"]

    # --- 1) Dual Brushed-Steel Ceiling Suspension Rods & Flanges (x=10..12, x=35..37, y=0..8) ---
    for rx in (10, 35):
        c.hline(rx - 1, rx + 3, 0, kuro[1])
        c.set(rx - 1, 1, steel[2])
        c.set(rx, 1, steel[6])
        c.set(rx + 1, 1, steel[4])
        c.set(rx + 2, 1, steel[3])
        c.set(rx + 3, 1, kuro[1])
        for y in range(2, 7):
            c.set(rx, y, steel[5] if y > 2 else steel[6])
            c.set(rx + 1, y, steel[3])
            c.set(rx + 2, y, kuro[2])
        c.hline(rx - 1, rx + 3, 7, kuro[2])
        c.set(rx, 7, steel[5])
        c.set(rx + 1, 7, steel[3])
        c.hline(rx - 1, rx + 3, 8, kuro[1])
        c.set(rx, 8, steel[4])

    # --- 2) 3/4 Extruded Dark-Steel & Aluminum Lightbox Housing (x=2..45, y=8..28) ---
    c.hline(3, 44, 8, kuro[1])
    for x in range(2, 45):
        if x in (2, 44):
            c.set(x, 9, kuro[1])
        elif x in (10, 11, 12, 35, 36, 37):
            c.set(x, 9, kuro[2])
        elif 5 <= x <= 28:
            c.set(x, 9, steel[4] if x < 18 else kuro[4])
        else:
            c.set(x, 9, kuro[3])
    for x in range(2, 45):
        if x in (2, 44):
            c.set(x, 10, kuro[1])
        elif 4 <= x <= 24:
            c.set(x, 10, steel[5] if x < 14 else kuro[4])
        else:
            c.set(x, 10, kuro[3])
    c.hline(2, 45, 11, kuro[0])
    c.set(2, 11, kuro[2])

    for y in range(11, 28):
        c.set(2, y, kuro[2] if y < 22 else kuro[1])
        c.set(3, y, kuro[0])
        c.set(44, y, kuro[0])
        c.set(45, y, ink[0] if y > 14 else kuro[1])

    c.hline(2, 45, 27, kuro[0])
    c.hline(3, 44, 28, kuro[2])
    c.hline(8, 39, 28, kuro[3])
    c.set(45, 28, ink[0])

    # --- 3) Backlit Glowing Yellow Acrylic Face (x=4..43, y=12..26) ---
    for y in range(12, 27):
        for x in range(4, 44):
            if y == 12 or y == 26 or x in (4, 43):
                col = yel[3]
            elif 16 <= y <= 21 and 7 <= x <= 39:
                col = crm[6] if (y in (17, 18) and (x + y) % 5 == 0) else yel[5]
            elif 14 <= y <= 23 and 5 <= x <= 41:
                col = yel[5] if (x + y < 38) else yel[4]
            else:
                col = yel[4]
            c.set(x, y, col)

    def glow(gx: int, gy: int) -> None:
        if 5 <= gx <= 42 and 13 <= gy <= 25:
            cur = c.get(gx, gy)
            if cur in (yel[3], yel[4], yel[5]):
                c.set(gx, gy, crm[6] if 15 <= gy <= 22 else yel[5])

    dark = kuro[0]  # #14121f — deep signage black, ZERO #000000!

    def ink_px(gx: int, gy: int) -> None:
        c.set(gx, gy, dark)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            glow(gx + dx, gy + dy)

    # Symmetric 2px spacing across x=4..43 (40px):
    # [4..5] 2px | [6..11] 6px Arrow | [12..13] 2px | [14..22] 9px Exit Pictogram |
    # [23..24] 2px | [25..33] 9px 出 | [34..35] 2px | [36..41] 6px 口 | [42..43] 2px

    # --- 4A) Bold Left Directional Arrow `←` (x=6..11, y=16..22) ---
    arrow_pts = [
        (9, 16),
        (8, 17), (9, 17),
        (7, 18), (8, 18), (9, 18), (10, 18), (11, 18),
        (6, 19), (7, 19), (8, 19), (9, 19), (10, 19), (11, 19),
        (7, 20), (8, 20), (9, 20), (10, 20), (11, 20),
        (8, 21), (9, 21),
        (9, 22),
    ]
    for ax, ay in arrow_pts:
        ink_px(ax, ay)

    # --- 4B) Crisp 9x11 Japanese JIS Exit Pictogram Badge (x=14..22, y=14..24) ---
    # Dark square badge with glowing open doorway (left) & clearly separated striding figure (right)
    bx0, by0 = 14, 14
    for dy in range(11):
        for dx in range(9):
            c.set(bx0 + dx, by0 + dy, dark)
    for x in range(14, 23):
        glow(x, 13)
        glow(x, 25)
    for y in range(14, 25):
        glow(13, y)
        glow(23, y)

    # Glowing open doorway portal on left (dx=1..2, dy=1..9)
    for dy in range(1, 10):
        c.set(bx0 + 1, by0 + dy, crm[6])
        c.set(bx0 + 2, by0 + dy, crm[6] if dy < 8 else yel[5])

    # Striding exit person silhouette (detached head, reaching front arm, bent back arm, split legs)
    pictogram_lit = [
        (5, 2, crm[6]),  # detached round head (1px clear dark gap all around!)
        (3, 4, crm[6]),  # front hand reaching into open doorway
        (4, 4, crm[6]),  # front arm
        (5, 4, crm[6]),  # shoulder
        (6, 4, yel[5]),  # back upper arm
        (7, 5, yel[5]),  # bent back forearm
        (5, 5, crm[6]),  # chest/torso
        (5, 6, crm[6]),  # waist/hip
        (4, 7, crm[6]),  # striding front thigh
        (3, 8, yel[5]),  # front foot crossing doorway threshold
        (6, 7, crm[6]),  # trailing back thigh
        (7, 8, yel[5]),  # trailing lower leg
    ]
    for dx, dy, pcol in pictogram_lit:
        c.set(bx0 + dx, by0 + dy, pcol)

    # --- 4C) Crisp Kanji `出` (x=25..33, y=14..24, center spine at x=29) ---
    kanji_shutsu: list[tuple[int, int]] = []
    for y in range(14, 24):
        kanji_shutsu.append((29, y))
    for y in range(15, 19):
        kanji_shutsu.append((26, y))
        kanji_shutsu.append((32, y))
    for x in range(26, 33):
        kanji_shutsu.append((x, 18))
    for y in range(20, 24):
        kanji_shutsu.append((25, y))
        kanji_shutsu.append((33, y))
    for x in range(25, 34):
        kanji_shutsu.append((x, 23))
    kanji_shutsu.append((33, 24))

    for kx, ky in kanji_shutsu:
        ink_px(kx, ky)

    # --- 4D) Crisp Kanji `口` (x=36..41, y=15..24) ---
    kanji_guchi: list[tuple[int, int]] = []
    for x in range(36, 42):
        kanji_guchi.append((x, 15))
        kanji_guchi.append((x, 23))
    for y in range(15, 25):
        kanji_guchi.append((36, y))
        kanji_guchi.append((41, y))

    for kx, ky in kanji_guchi:
        ink_px(kx, ky)

    return c.save("jp-ogv2-subway-sign-exit.png")


def main() -> None:
    outputs = [
        gen_lawn_accent_3(),
        gen_lawn_accent_4(),
        gen_tarmac_patch_big(),
        gen_stage_platform(),
        gen_subway_backwall(),
        gen_subway_sign_exit(),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
