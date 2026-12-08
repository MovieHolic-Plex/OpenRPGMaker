#!/usr/bin/env python3
"""Wild-Frontier Wave 3 — Batch 6: Cozy Village Indoor Furniture & Hateno Ancient Tech Lab Props (20 Props).

Crafts 20 distinct BoTW-inspired 3/4 oblique top-down Cozy Village Indoor (Hateno / Kakariko Inn, Tavern & Cottage)
and Hateno Ancient Tech Lab / Kochi Dye Shop props using genuine `object-gen-v2` Carbon 4 Medium pixel craft
locked 100% to `palettes/fable-city.json` (`pv=0, av=0, #000000=0px`, binary alpha 0|255):

Inn, Tavern & Cottage Living (14):
  1. `inn-quilt-bed.png`                  (32x48, 2x3)
  2. `kakariko-futon-bed.png`             (32x32, 2x2)
  3. `hearth-fireplace.png`               (48x48, 3x3)
  4. `inn-reception-counter.png`          (64x32, 4x2)
  5. `oak-dining-table-set.png`           (48x32, 3x2)
  6. `tavern-round-table.png`             (32x32, 2x2)
  7. `wooden-bookshelf.png`               (32x48, 2x3)
  8. `kakariko-scroll-shelf.png`          (32x48, 2x3)
  9. `wall-weapon-rack.png`               (32x32, 2x2)
 10. `cottage-cooking-stove.png`          (32x32, 2x2)
 11. `shop-display-counter.png`           (48x32, 3x2)
 12. `wooden-wardrobe.png`                (32x48, 2x3)
 13. `woven-village-rug.png`              (48x32, 3x2)
 14. `wooden-stool-chair.png`             (16x16, 1x1)

Hateno Ancient Tech Lab & Dye Craft (6):
 15. `ancient-lab-furnace.png`            (48x48, 3x3)
 16. `purah-research-desk.png`            (48x32, 3x2)
 17. `ancient-blueprint-board.png`        (48x32, 3x2)
 18. `elixir-alchemy-shelf.png`           (32x48, 2x3)
 19. `dye-fabric-loom.png`                (32x32, 2x2)
 20. `sheikah-guidance-pedestal-mini.png` (32x32, 2x2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "village-interior"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w3_vqa/w3_b6_village_interior_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(palette_path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))["ramps"]
    out: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self._px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.R[ramp][idx]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self._px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return CLEAR

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self._px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self._px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self._px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self._px[x, y] = col

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self._px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ascii_stamp(self, x0: int, y0: int, rows: list[str], cmap: dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                col = cmap.get(ch)
                if col is not None and col[3] != 0:
                    self.put(x0 + dx, y0 + dy, col)


def paint_oak_top_plane(
    cv: PixCanvas,
    x0: int,
    y0: int,
    x1: int,
    depth: int,
    *,
    cedar_mode: bool = False,
) -> None:
    """Draws a crisp Class-A 3/4 horizontal wooden top surface of height `depth` (>=5px)
    plus a 1px crisp front highlight lip at `y0 + depth` and 1px under-lip shadow at `y0 + depth + 1`.
    Outer dark border is placed around `x0..x1` cleanly with strictly vertical left/right edges!
    """
    c = cv.c
    if cedar_mode:
        out_c = c("darkwood", 0)
        t_back = c("wood", 3)
        t_mid = c("wood", 4)
        t_lit = c("wood", 5)
        t_lip = c("cedar", 5)
        u_shd = c("darkwood", 1)
    else:
        out_c = c("wood", 0)
        t_back = c("cedar", 3)
        t_mid = c("cedar", 4)
        t_lit = c("cedar", 5)
        t_lip = c("cedar", 6)
        u_shd = c("wood", 1)

    # Top back outline
    cv.hline(x0, x1, y0, out_c)
    # Interior horizontal 3/4 plane (y0+1 .. y0+depth-1)
    for dy in range(1, depth):
        y = y0 + dy
        col = t_back if dy == 1 else (t_lit if dy >= depth - 2 else t_mid)
        cv.hline(x0 + 1, x1 - 1, y, col)
        cv.put(x0, y, out_c)
        cv.put(x1, y, out_c)
        # Subtle plank seam & woodgrain knots
        if dy in (2, depth - 2) and (x1 - x0) >= 16:
            for kx in range(x0 + 4, x1 - 3, 9):
                cv.put(kx, y, t_back if col != t_back else t_mid)
                if kx + 1 < x1 - 1:
                    cv.put(kx + 1, y, t_back if col != t_back else t_mid)
    # 1px crisp bright front edge lip!
    y_lip = y0 + depth
    cv.hline(x0 + 1, x1 - 1, y_lip, t_lip)
    cv.put(x0, y_lip, out_c)
    cv.put(x1, y_lip, out_c)
    # 1px deep under-lip eave shadow!
    y_shd = y0 + depth + 1
    cv.hline(x0 + 1, x1 - 1, y_shd, u_shd)
    cv.put(x0, y_shd, out_c)
    cv.put(x1, y_shd, out_c)


# ===========================================================================
# 1. inn-quilt-bed.png (32x48, 2x3)
# ===========================================================================
def build_inn_quilt_bed(R: Ramps) -> Image.Image:
    """Cozy oak-framed village inn bed (32x48) with carved 3/4 headboard, plump white pillow
    & warm red/gold patchwork quilt + 3/4 footboard & floor drop shadow."""
    cv = PixCanvas(32, 48, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = c("cedar", 3), c("cedar", 4), c("cedar", 5), c("cedar", 6)
    wh2, wh3, wh4, wh5, wh6 = [c("white", i) for i in range(2, 7)]
    r1, r2, r3, r4, r5 = [c("red", i) for i in range(1, 6)]
    yl2, yl3, yl4, yl5 = [c("yellow", i) for i in range(2, 6)]
    or3, or4 = c("orange", 3), c("orange", 4)
    shd = c("ink", 0)

    # Opaque floor drop shadow under bed frame & posts
    cv.rect(4, 44, 29, 46, shd)
    cv.hline(5, 28, 47, shd)

    # Headboard posts (x=3..6 and x=25..28) with 3/4 top caps
    for px0 in (3, 25):
        cv.rect(px0, 2, px0 + 3, 14, w0)
        cv.rect(px0 + 1, 3, px0 + 2, 4, cd5)   # 3/4 post cap top
        cv.hline(px0 + 1, px0 + 2, 5, cd6)     # front lip
        cv.rect(px0 + 1, 6, px0 + 2, 13, w4)

    # Carved oak headboard arch & 3/4 top rail (x=6..25, y=3..14)
    cv.rect(6, 3, 25, 14, w0)
    cv.hline(7, 24, 4, cd4)   # 3/4 headboard top plane
    cv.hline(7, 24, 5, cd5)
    cv.hline(7, 24, 6, cd6)   # crisp front lip
    cv.hline(7, 24, 7, w1)    # under-rail shadow
    cv.rect(7, 8, 24, 13, w3)
    # Recessed headboard vertical panels
    for vx in (9, 13, 17, 21):
        cv.rect(vx, 9, vx + 2, 12, w4)
        cv.put(vx, 9, cd4)

    # Bed side rails & mattress box (x=3..28, y=13..39)
    cv.rect(3, 13, 28, 39, w0)
    cv.rect(4, 14, 27, 20, wh4)  # crisp white bedsheet upper zone
    cv.hline(4, 27, 14, wh2)

    # Plump white inn pillow (x=7..24, y=10..17)
    cv.rect(7, 10, 24, 17, w0)
    cv.rect(8, 11, 23, 16, wh5)
    cv.hline(9, 22, 11, wh6)     # pillow top highlight
    cv.hline(9, 22, 12, wh6)
    cv.hline(8, 23, 16, wh3)     # pillow bottom tuck shadow
    cv.put(7, 10, CLEAR)
    cv.put(24, 10, CLEAR)
    cv.put(8, 10, w0)
    cv.put(23, 10, w0)
    # Soft pillow center dimple
    cv.hline(14, 17, 14, wh4)
    cv.put(11, 15, wh4)
    cv.put(20, 15, wh4)

    # Folded cream/white sheet turn-down collar (y=18..20)
    cv.hline(4, 27, 18, wh6)
    cv.hline(4, 27, 19, wh5)
    cv.hline(4, 27, 20, wh3)

    # Warm Red & Gold Patchwork Quilt across horizontal 3/4 mattress top (x=4..27, y=21..36)
    cv.hline(4, 27, 21, yl4)  # golden stitched top trim
    for qy in range(22, 36):
        by = (qy - 22) // 4
        for qx in range(4, 28):
            bx = (qx - 4) // 4
            is_gold = (bx + by) % 2 == 1
            in_tile_x = (qx - 4) % 4
            in_tile_y = (qy - 22) % 4
            if is_gold:
                col = yl4 if (in_tile_x < 3 and in_tile_y < 3) else yl3
                if in_tile_x == 1 and in_tile_y == 1:
                    col = yl5
            else:
                col = r3 if (in_tile_x < 3 and in_tile_y < 3) else r2
                if in_tile_x == 1 and in_tile_y == 1:
                    col = r4
            # Side drape shading on x=4,5 and x=26,27
            if qx in (4, 27):
                col = yl2 if is_gold else r1
            elif qx == 26:
                col = or3 if is_gold else r2
            cv.put(qx, qy, col)

    # Quilt front lip & draped overhang before footboard
    cv.hline(4, 27, 35, yl4)
    cv.hline(4, 27, 36, r1)

    # 3/4 Oak Footboard (x=3..28, y=35..45) — 3px top rail cap + front lip + carved front panel + legs!
    for px0 in (3, 25):
        cv.rect(px0, 34, px0 + 3, 45, w0)
        cv.rect(px0 + 1, 35, px0 + 2, 36, cd5)
        cv.hline(px0 + 1, px0 + 2, 37, cd6)
        cv.rect(px0 + 1, 38, px0 + 2, 44, w3)

    cv.rect(6, 36, 25, 43, w0)
    cv.hline(7, 24, 37, cd4)   # footboard 3/4 rail top
    cv.hline(7, 24, 38, cd6)   # footboard front lip
    cv.hline(7, 24, 39, w1)    # under-rail shadow
    cv.rect(7, 40, 24, 42, w3)
    for vx in (9, 15, 20):
        cv.rect(vx, 40, vx + 2, 41, cd4)

    return cv.im


# ===========================================================================
# 2. kakariko-futon-bed.png (32x32, 2x2)
# ===========================================================================
def build_kakariko_futon_bed(R: Ramps) -> Image.Image:
    """Traditional Japanese/Kakariko tatami floor futon bedding (32x32) with woven tatami mat,
    indigo-and-cream geometric quilt & cylindrical buckwheat bolster pillow."""
    cv = PixCanvas(32, 32, R)
    c = cv.c
    st0, st1, st2, st3, st4, st5 = [c("straw", i) for i in range(6)]
    nv0, nv1, nv2, nv3, nv4, nv5 = [c("navy", i) for i in range(6)]
    bl2, bl3, bl4 = c("blue", 2), c("blue", 3), c("blue", 4)
    cr1, cr2, cr3, cr4, cr5, cr6 = [c("cream", i) for i in range(1, 7)]
    wh4, wh5, wh6 = c("white", 4), c("white", 5), c("white", 6)
    shd = c("ink", 0)

    # Subtle floor contact shadow
    cv.rect(3, 29, 29, 30, shd)
    cv.vline(29, 5, 29, shd)

    # Tatami straw base mat (x=2..28, y=3..29) with indigo cloth border (heri) on left & right
    cv.rect(2, 3, 28, 29, nv0)
    for ty in range(4, 28):
        for tx in range(3, 28):
            if tx in (3, 4, 26, 27):
                # Woven dark indigo heri border with gold/cream diamond dots
                col = nv2 if (ty % 2 == 0) else nv1
                if tx in (4, 26) and ty % 4 == 1:
                    col = st4
            else:
                # Woven rush tatami ribs
                col = st4 if ((tx + ty) % 2 == 0) else st3
                if ty == 4:
                    col = st5
            cv.put(tx, ty, col)
    cv.hline(3, 27, 28, st1)  # 1px tatami front thickness

    # Plump cream shikibuton lower mattress pad (x=5..25, y=5..27)
    cv.rect(5, 5, 25, 27, cr1)
    cv.rect(6, 6, 24, 25, cr5)
    cv.hline(6, 24, 6, cr6)
    cv.hline(6, 24, 26, cr3)  # front mattress thickness

    # Cylindrical buckwheat pillow (sobakawa makura) at head (x=9..21, y=5..10)
    cv.rect(9, 5, 21, 10, nv0)
    cv.hline(10, 20, 6, cr6)
    cv.hline(10, 20, 7, nv4)   # indigo belly band wrap around cylinder pillow
    cv.hline(10, 20, 8, nv3)
    cv.hline(10, 20, 9, cr3)
    # Circular pleated ends of cylinder pillow
    cv.vline(10, 6, 9, cr4)
    cv.vline(20, 6, 9, cr2)

    # Folded Kakariko Indigo-and-Cream Kakebuton Quilt (x=5..25, y=12..26)
    cv.rect(5, 12, 25, 26, nv0)
    # Crisp white/cream folded sheet collar at top of quilt (y=13..15)
    cv.hline(6, 24, 13, wh6)
    cv.hline(6, 24, 14, wh5)
    cv.hline(6, 24, 15, cr3)

    # Rich indigo body with traditional Kakariko cream geometric lattice/Sheikah diamond stitching (y=16..24)
    for qy in range(16, 25):
        for qx in range(6, 25):
            base = nv3 if qy < 23 else nv2
            if qx in (6, 24):
                base = nv1
            elif qx == 7 and qy < 22:
                base = bl3
            # Cream Sashiko geometric diamond pattern
            dx = (qx - 7) % 6
            dy = (qy - 16) % 4
            if (dx == 2 and dy in (0, 2)) or (dy == 1 and dx in (1, 3)):
                base = cr5 if qy < 23 else cr3
            elif dx == 2 and dy == 1:
                base = bl4
            cv.put(qx, qy, base)

    # Puffy quilt front roll edge at y=25
    cv.hline(6, 24, 25, nv1)

    return cv.im


# ===========================================================================
# 3. hearth-fireplace.png (48x48, 3x3)
# ===========================================================================
def build_hearth_fireplace(R: Ramps) -> Image.Image:
    """Warm stonework cottage hearth fireplace (48x48) following view34-pairs.png RIGHT:
    deep 7px 3/4 timber mantle shelf + stone chimney breast + recessed crackling fire & iron kettle!"""
    cv = PixCanvas(48, 48, R)
    c = cv.c
    s0, s1, s2, s3, s4, s5, s6 = [c("stone", i) for i in range(7)]
    fg1, fg2, fg3, fg4 = [c("flagstone", i) for i in range(1, 5)]
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    st0, st1, st2, st3, st4, st5 = [c("steel", i) for i in range(6)]
    r2, r3, r4 = c("red", 2), c("red", 3), c("red", 4)
    or2, or3, or4, or5 = [c("orange", i) for i in range(2, 6)]
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    k0, k1 = c("kuro", 0), c("kuro", 1)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 45, 45, 46, shd)
    cv.hline(4, 44, 47, shd)

    # Upper tapered stone chimney flue behind mantle (x=13..34, y=1..9)
    cv.rect(13, 1, 34, 9, s0)
    # 4px 3/4 stone chimney cap top (y=2..5)
    cv.rect(14, 2, 33, 4, s4)
    cv.rect(16, 2, 31, 3, k0)      # dark flue opening inside chimney top
    cv.hline(14, 33, 5, s5)        # crisp stone front lip
    cv.rect(14, 6, 33, 9, s3)
    # Course lines on chimney neck
    cv.hline(14, 33, 7, s1)
    cv.vline(20, 6, 7, s1)
    cv.vline(28, 7, 9, s1)

    # Heavy overhanging 3/4 Timber Mantle Shelf (x=3..44, y=9..19) — 7px flat 3/4 top plane!
    paint_oak_top_plane(cv, 3, 9, 44, depth=7, cedar_mode=False)
    # Thick carved timber mantle beam front face (y=17..19) & corbel brackets
    cv.rect(3, 17, 44, 19, w0)
    cv.hline(4, 43, 17, w4)
    cv.hline(4, 43, 18, w2)
    # Cozy items sitting ON the 3/4 mantle top plane: small brass candlestick (left) & clay jar (right)
    # Left brass candle (x=8..10, y=5..12)
    cv.rect(8, 10, 10, 12, c("yellow", 2))
    cv.put(9, 11, yl4)
    cv.vline(9, 7, 9, c("white", 5))
    cv.put(9, 5, yl5)
    cv.put(9, 6, or4)
    # Right ceramic herb pot (x=37..40, y=8..13)
    cv.rect(37, 9, 40, 13, w0)
    cv.rect(38, 10, 39, 12, c("brick", 4))
    cv.hline(38, 39, 9, c("brick", 5))

    # Main Stonework Fireplace Body (x=5..42, y=20..41) — strictly vertical left/right walls!
    cv.rect(5, 20, 42, 41, s0)
    cv.rect(6, 20, 41, 40, s3)
    # Top under-mantle shadow on stone
    cv.hline(6, 41, 20, s1)
    # Ashlar stonework courses & mortar joints
    for row_i, sy in enumerate(range(21, 40, 4)):
        cv.hline(6, 41, sy + 3, s1)
        cv.hline(6, 41, sy, s4 if row_i % 2 == 0 else fg3)
        offset = 3 if (row_i % 2 == 0) else 7
        for sx in range(6 + offset, 41, 8):
            cv.vline(sx, sy, min(39, sy + 3), s1)
            if sx + 1 < 41:
                cv.put(sx + 1, sy + 1, s5)

    # Keystone lintel arch above firebox (x=13..34, y=22..25)
    cv.rect(13, 22, 34, 25, s0)
    for kx in range(14, 34, 4):
        cv.rect(kx, 23, min(33, kx + 2), 24, fg4 if (kx // 4) % 2 == 0 else s4)
    cv.rect(22, 22, 25, 25, s0)
    cv.rect(23, 23, 24, 24, s5)  # central keystone

    # Deep Recessed Hearth Firebox Opening (x=14..33, y=25..40)
    cv.rect(14, 25, 33, 40, k0)
    cv.rect(15, 26, 32, 39, k1)
    # Warm firelight glow on inner brick backwall
    cv.rect(17, 29, 30, 38, c("brick", 1))
    cv.rect(19, 32, 28, 38, r2)

    # Iron Swing Crane Bar & Hanging Cast-Iron Kettle inside right side of hearth!
    cv.hline(16, 31, 27, st2)
    cv.vline(28, 27, 30, st3)
    # Cast-iron kettle (x=25..31, y=30..36)
    cv.rect(26, 31, 30, 35, st0)
    cv.rect(27, 32, 29, 34, st2)
    cv.put(27, 32, st4)          # specular highlight on kettle belly
    cv.hline(27, 29, 30, st3)    # kettle handle arch
    cv.put(25, 32, st3)          # kettle spout
    cv.put(24, 30, c("white", 4))  # puff of warm steam!

    # Split Oak Firewood Logs & Crackling Layered Flame (x=16..26, y=30..39)
    cv.rect(16, 37, 26, 39, w0)
    cv.hline(17, 25, 38, w3)
    cv.put(17, 38, or4)          # glowing ember ends
    cv.put(25, 38, r4)
    cv.put(21, 37, r3)

    flame_rows = [
        "...o...",
        "..oyo..",
        ".ryyyr.",
        ".oyWyo.",
        "royWyor",
        "rryWyrr",
    ]
    cv.ascii_stamp(
        18,
        31,
        flame_rows,
        {
            ".": CLEAR,
            "r": r4,
            "o": or4,
            "y": yl4,
            "W": yl5,
        },
    )

    # Wide 3/4 Flagstone Hearth Plinth Base (x=3..44, y=40..45)
    cv.rect(3, 40, 44, 45, s0)
    cv.hline(4, 43, 41, s5)      # 3/4 hearth slab top plane
    cv.hline(4, 43, 42, s4)
    cv.hline(4, 43, 43, s6)      # 1px crisp stone lip
    cv.hline(4, 43, 44, s2)      # slab front riser face
    # Warm orange hearth bounce glow on stone slab
    cv.hline(16, 29, 41, c("cream", 4))
    cv.hline(18, 26, 42, or5)
    for jx in (11, 19, 28, 36):
        cv.vline(jx, 41, 44, s1)

    return cv.im


# ===========================================================================
# 4. inn-reception-counter.png (64x32, 4x2)
# ===========================================================================
def build_inn_reception_counter(R: Ramps) -> Image.Image:
    """Polished oak inn/shop L-style reception counter (64x32, 4x2) with deep 7px 3/4 top surface,
    open guest ledger book, brass service bell & warm glowing glass lantern."""
    cv = PixCanvas(64, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    dw0, dw1, dw2 = c("darkwood", 0), c("darkwood", 1), c("darkwood", 2)
    yl2, yl3, yl4, yl5 = [c("yellow", i) for i in range(2, 6)]
    or3, or4, or5 = c("orange", 3), c("orange", 4), c("orange", 5)
    cr3, cr4, cr5, cr6 = [c("cream", i) for i in range(3, 7)]
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 29, 61, 30, shd)
    cv.hline(4, 60, 31, shd)

    # L-return wing on left side extending slightly back (x=2..15, y=3..11) + main counter (x=2..61, y=7..29)
    # First paint the left L-return 3/4 top wing (x=2..15, y=3..10)
    paint_oak_top_plane(cv, 2, 3, 15, depth=5, cedar_mode=False)

    # Main 60px-wide Reception Counter 7px 3/4 Top Surface (x=2..61, y=7..15)
    paint_oak_top_plane(cv, 2, 7, 61, depth=7, cedar_mode=False)
    # Seamlessly merge L-return inner corner so L-shape top flows smoothly!
    cv.rect(3, 4, 14, 13, cd4)
    cv.hline(3, 14, 4, cd3)
    cv.hline(3, 60, 13, cd5)
    cv.hline(3, 60, 14, cd6)   # continuous 1px crisp front lip
    cv.hline(3, 60, 15, w1)    # continuous under-lip shadow

    # Front Carved Oak Paneling & Pilasters (x=3..60, y=16..29)
    cv.rect(3, 16, 60, 29, w0)
    cv.rect(4, 16, 59, 27, w3)
    # Recessed wainscot panels along the front face
    panel_spans = [(6, 17), (21, 32), (36, 47), (51, 57)]
    for px0, px1 in panel_spans:
        cv.rect(px0, 17, px1, 25, dw2)
        cv.rect(px0 + 1, 18, px1 - 1, 24, w4)
        cv.hline(px0 + 1, px1 - 1, 18, cd4)
        cv.vline(px0 + 1, 18, 24, cd4)
    # Vertical carved stiles with brass accent studs
    for sx in (4, 19, 34, 49, 58):
        cv.rect(sx, 16, sx + 1, 27, w2)
        cv.put(sx, 17, yl3)
    # Bottom plinth kickboard
    cv.hline(4, 59, 27, dw1)
    cv.hline(3, 60, 28, w2)

    # --- PROPS ON THE 3/4 COUNTERTOP ---
    # 1. Warm Glowing Inn Lantern on left L-corner (x=6..12, y=1..11)
    lantern_rows = [
        "..###..",  # y=1 brass handle ring
        ".#yyy#.",  # y=2 conical brass roof
        "#yy3yy#",  # y=3
        ".#oWo#.",  # y=4 glowing glass globe
        ".#yWy#.",  # y=5 bright flame core
        ".#oyo#.",  # y=6
        ".#333#.",  # y=7 brass base
    ]
    cv.ascii_stamp(
        6,
        3,
        lantern_rows,
        {
            ".": CLEAR,
            "#": w0,
            "y": yl4,
            "3": yl2,
            "o": or4,
            "W": yl5,
        },
    )
    # Warm lantern light pool on oak countertop
    cv.hline(6, 12, 10, cd6)

    # 2. Open Inn Guest Ledger Book & Quill in center (x=23..35, y=8..13)
    cv.rect(23, 8, 34, 13, c("red", 1))     # leather cover
    cv.rect(24, 9, 28, 12, cr6)             # left page
    cv.rect(29, 9, 33, 12, cr5)             # right page
    cv.vline(28, 9, 12, cr3)                # book spine crease
    cv.hline(25, 27, 10, w3)                # ink writing lines
    cv.hline(30, 32, 10, w3)
    cv.hline(25, 27, 11, w3)
    cv.vline(30, 11, 13, c("red", 3))       # red ribbon bookmark hanging over lip!
    # White feather quill + inkpot beside ledger (x=36..39, y=6..11)
    cv.rect(36, 9, 38, 11, c("kuro", 1))
    cv.put(37, 9, c("steel", 4))
    cv.line(37, 9, 40, 5, c("white", 6))
    cv.put(39, 6, c("white", 5))

    # 3. Polished Brass Service Bell on right (x=48..52, y=8..12)
    cv.hline(49, 51, 8, yl5)                # top strike button
    cv.rect(48, 9, 52, 11, yl4)
    cv.put(49, 9, yl5)                      # specular highlight
    cv.put(52, 10, yl2)
    cv.hline(47, 53, 11, dw0)               # dark base rim

    return cv.im


# ===========================================================================
# 5. oak-dining-table-set.png (48x32, 3x2)
# ===========================================================================
def build_oak_dining_table_set(R: Ramps) -> Image.Image:
    """Sturdy long wooden farmhouse dining table (48x32, 3x2) with deep 8px 3/4 tabletop,
    crusty bread loaf, ceramic soup bowls & flanking wooden benches."""
    cv = PixCanvas(48, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    or3, or4, or5 = c("orange", 3), c("orange", 4), c("orange", 5)
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    wh4, wh5, wh6 = c("white", 4), c("white", 5), c("white", 6)
    shd = c("ink", 0)

    # Floor drop shadow under benches & table legs
    cv.rect(2, 27, 45, 29, shd)
    cv.hline(9, 38, 30, shd)

    # Back bench peeking slightly behind table (x=11..36, y=3..6) — 3/4 seat edge
    cv.rect(11, 3, 36, 6, w0)
    cv.hline(12, 35, 4, w4)
    cv.hline(12, 35, 5, cd4)

    # Flanking Left & Right End Stools / Benches tucked at table ends (x=1..7 and x=40..46, y=13..27)
    for bx0 in (1, 40):
        cv.rect(bx0, 13, bx0 + 6, 20, w0)
        cv.rect(bx0 + 1, 14, bx0 + 5, 17, cd4)   # 4px 3/4 bench seat top!
        cv.hline(bx0 + 1, bx0 + 5, 18, cd5)      # crisp front lip
        cv.hline(bx0 + 1, bx0 + 5, 19, w2)       # under-lip apron
        # Two sturdy bench legs
        cv.rect(bx0 + 1, 20, bx0 + 2, 27, w0)
        cv.vline(bx0 + 1, 20, 26, w3)
        cv.rect(bx0 + 4, 20, bx0 + 5, 27, w0)
        cv.vline(bx0 + 4, 20, 26, w2)

    # Main Farmhouse Dining Table — Deep 8px 3/4 Horizontal Tabletop (x=7..40, y=6..15)!
    paint_oak_top_plane(cv, 7, 6, 40, depth=8, cedar_mode=False)
    # Plank joinery grooves across tabletop
    cv.hline(8, 39, 9, cd3)
    cv.hline(8, 39, 12, cd3)

    # Sturdy Table Apron & 4 Legs (y=16..28)
    cv.rect(8, 16, 39, 18, w0)
    cv.hline(9, 38, 17, w3)
    # Front-left & front-right stout oak legs (x=9..12, x=35..38, y=18..28)
    for lx in (9, 35):
        cv.rect(lx, 18, lx + 3, 28, w0)
        cv.vline(lx + 1, 18, 27, w4)
        cv.vline(lx + 2, 18, 27, w2)
    # Recessed back legs + trestle stretcher bar (y=23..24)
    cv.rect(13, 18, 14, 25, w1)
    cv.rect(33, 18, 34, 25, w1)
    cv.hline(12, 35, 23, w0)
    cv.hline(12, 35, 24, w2)

    # Foreground Long Bench in front of table (x=12..35, y=21..30) — 4px 3/4 seat top + legs!
    cv.rect(12, 21, 35, 26, w0)
    cv.hline(13, 34, 22, cd4)
    cv.hline(13, 34, 23, cd5)
    cv.hline(13, 34, 24, cd6)   # crisp front lip
    cv.hline(13, 34, 25, w2)    # bench apron
    for blx in (14, 31):
        cv.rect(blx, 26, blx + 2, 30, w0)
        cv.vline(blx + 1, 26, 29, w3)

    # --- TABLETOP FEAST ITEMS ---
    # 1. Woven table runner cloth down center (x=19..28, y=8..13)
    cv.rect(19, 8, 28, 13, c("cream", 5))
    cv.hline(19, 28, 8, c("red", 3))
    cv.hline(19, 28, 13, c("red", 3))

    # 2. Golden Crusty Bread Loaf on wooden cutting board (x=20..27, y=8..12)
    cv.rect(20, 8, 26, 12, w2)
    cv.rect(21, 8, 25, 11, or3)
    cv.hline(21, 25, 8, or5)
    cv.put(22, 9, yl4)   # baked slash score marks
    cv.put(24, 9, yl4)

    # 3. Two Warm Ceramic Soup Bowls flanking bread (left x=11..15, right x=32..36)
    for sx in (11, 32):
        cv.rect(sx, 9, sx + 4, 12, w0)
        cv.hline(sx + 1, sx + 3, 9, wh6)
        cv.hline(sx + 1, sx + 3, 10, or4)   # hot pumpkin/carrot stew inside bowl!
        cv.hline(sx + 1, sx + 3, 11, wh4)

    return cv.im


# ===========================================================================
# 6. tavern-round-table.png (32x32, 2x2)
# ===========================================================================
def build_tavern_round_table(R: Ramps) -> Image.Image:
    """3/4 elliptical round pub table (32x32, ry/rx ≈ 0.65) topped with foaming wooden mugs & candle."""
    cv = PixCanvas(32, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    or4 = c("orange", 4)
    wh5, wh6 = c("white", 5), c("white", 6)
    shd = c("ink", 0)

    # Elliptical floor shadow
    cv.ellipse_fill(15.5, 27.5, 11.5, 3.2, shd)

    # Sturdy 4-way splayed tavern pedestal & central turned column (y=17..29)
    # Left & right splayed feet
    cv.rect(6, 25, 10, 28, w0)
    cv.hline(7, 9, 26, w4)
    cv.rect(21, 25, 25, 28, w0)
    cv.hline(22, 24, 26, w3)
    # Front foot
    cv.rect(14, 26, 17, 29, w0)
    cv.rect(15, 26, 16, 28, cd4)
    # Central stout turned post (x=13..18, y=18..26)
    cv.rect(13, 18, 18, 26, w0)
    cv.rect(14, 19, 15, 25, w4)
    cv.rect(16, 19, 17, 25, w2)
    cv.hline(14, 17, 22, cd4)  # turned collar ring

    # Thick 3px cylindrical apron rim under elliptical top (cx=15.5, cy=14.0, rx=13.2, ry=8.5)
    cv.ellipse_fill(15.5, 14.2, 13.3, 8.6, w0)
    cv.ellipse_fill(15.5, 13.8, 12.3, 7.7, w2)

    # 3/4 Elliptical Tabletop (rx=13.2, ry=8.5 -> ry/rx = 0.644 ≈ 0.65!)
    cv.ellipse_fill(15.5, 11.5, 13.3, 8.6, w0)
    cv.ellipse_fill(15.5, 11.5, 12.3, 7.6, cd4)
    # Lit upper-left & front highlight lip along lower arc of tabletop
    for x in range(4, 28):
        for y in range(4, 20):
            if cv.get(x, y) == cd4:
                # Plank seams
                if y in (8, 12, 15):
                    cv.put(x, y, cd3)
                # Front 1px bright lip right above dark rim
                if cv.get(x, y + 1) == w0:
                    cv.put(x, y, cd6)
                elif cv.get(x, y + 2) == w0:
                    cv.put(x, y, cd5)

    # --- PUB PROPS ON ROUND TABLETOP ---
    # 1. Wax Candle on small iron saucer in center-back (x=14..17, y=4..10)
    cv.hline(14, 17, 10, c("steel", 2))
    cv.rect(15, 6, 16, 9, wh5)
    cv.put(15, 6, wh6)
    cv.put(15, 4, yl5)
    cv.put(15, 5, or4)

    # 2. Two Foaming Wooden Ale Tankards (left x=8..12, y=7..13; right x=19..23, y=9..15)
    mug_rows = [
        ".WWW.",
        "#WWw#",
        "#432##",
        "#432.#",
        "#432##",
        ".###..",
    ]
    cmap_mug = {
        ".": CLEAR,
        "#": w0,
        "W": wh6,
        "w": wh5,
        "4": cd5,
        "3": w4,
        "2": w2,
    }
    cv.ascii_stamp(7, 7, mug_rows, cmap_mug)
    cv.ascii_stamp(19, 9, mug_rows, cmap_mug)

    return cv.im


# ===========================================================================
# 7. wooden-bookshelf.png (32x48, 2x3)
# ===========================================================================
def build_wooden_bookshelf(R: Ramps) -> Image.Image:
    """Tall oak cottage bookcase (32x48, 2x3) following view34-pairs.png bookshelf RIGHT:
    deep 6px 3/4 top cap + 1px front lip + under-lip shadow + 3 shelves of colorful leather books!"""
    cv = PixCanvas(32, 48, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    dw0, dw1, dw2 = c("darkwood", 0), c("darkwood", 1), c("darkwood", 2)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 45, 29, 46, shd)
    cv.hline(4, 28, 47, shd)

    # Deep 6px 3/4 Horizontal Top Cap Cornice (x=2..29, y=2..9)!
    paint_oak_top_plane(cv, 2, 2, 29, depth=6, cedar_mode=False)

    # Strictly Vertical Bookcase Body (x=3..28, y=10..45)
    cv.rect(3, 10, 28, 45, w0)
    # Left & right vertical oak side stiles (2px wide each: x=4..5, x=26..27)
    cv.rect(4, 10, 5, 43, w4)
    cv.vline(4, 10, 43, cd4)
    cv.rect(26, 10, 27, 43, w3)

    # 3 Recessed Dark Book Bays:
    # Bay 1: y=11..19, Shelf 1 at y=20..21
    # Bay 2: y=22..30, Shelf 2 at y=31..32
    # Bay 3: y=33..41, Base plinth at y=42..44
    bays = [
        (11, 19, [
            (2, "red", 8), (2, "red", 8), (3, "yellow", 7), (2, "blue", 8),
            (2, "green", 7), (2, "cream", 8), (3, "maple", 8), (2, "navy", 7),
        ]),
        (22, 30, [
            (3, "green", 8), (2, "foliage", 8), (2, "cream", 7), (3, "red", 8),
            (2, "orange", 7), (2, "blue", 8), (2, "blue", 8), (3, "cedar", 7),
        ]),
        (33, 41, [
            (3, "navy", 8), (2, "steel", 7), (3, "red", 8), (2, "yellow", 8),
            (3, "teal", 7), (2, "maple", 8), (3, "green", 8),
        ]),
    ]

    for y_top, y_bot, books in bays:
        # Dark recessed cabinet backwall
        cv.rect(6, y_top, 25, y_bot, dw0)
        cv.hline(6, 25, y_top + 1, dw1)
        bx = 6
        for bw, ramp_name, bh in books:
            if bx + bw - 1 > 25:
                break
            b_top = y_bot - bh + 1
            ramp = R[ramp_name]
            c_dark = ramp[1]
            c_mid = ramp[min(3, len(ramp) - 1)]
            c_lit = ramp[min(4, len(ramp) - 1)]
            c_band = c("yellow", 4) if ramp_name in ("red", "navy", "maple", "green") else c("cream", 5)
            # 1px top fore-edge page peek in 3/4 view!
            cv.hline(bx, bx + bw - 1, b_top, c("cream", 5))
            # Book spine body
            for xx in range(bx, bx + bw):
                col = c_lit if xx == bx else (c_dark if xx == bx + bw - 1 else c_mid)
                cv.vline(xx, b_top + 1, y_bot, col)
            # Gold/cream spine headband markings
            cv.hline(bx, bx + bw - 1, b_top + 2, c_band)
            if bh >= 8:
                cv.hline(bx, bx + bw - 1, y_bot - 2, c_band)
            bx += bw

        # Wooden shelf plank below bay (2px thick: crisp lit lip + lower edge)
        cv.hline(6, 25, y_bot + 1, cd5)
        cv.hline(6, 25, y_bot + 2, w2)

    # Bottom carved kickplate & bracket feet (y=43..45)
    cv.hline(4, 27, 43, w3)
    cv.hline(4, 27, 44, dw1)
    cv.rect(8, 44, 23, 45, shd)  # cutout arch under kickplate

    return cv.im


# ===========================================================================
# 8. kakariko-scroll-shelf.png (32x48, 2x3)
# ===========================================================================
def build_kakariko_scroll_shelf(R: Ramps) -> Image.Image:
    """Dark cedar Sheikah/Kakariko tiered chigai-dana shelf (32x48, 2x3) with 6px 3/4 top cap,
    cubby compartments holding rolled parchment scrolls, tea caddy & celadon ceramic vase."""
    cv = PixCanvas(32, 48, R)
    c = cv.c
    dw0, dw1, dw2, dw3, dw4, dw5 = [c("darkwood", i) for i in range(6)]
    w0, w2, w3, w4, w5 = c("wood", 0), c("wood", 2), c("wood", 3), c("wood", 4), c("wood", 5)
    cd4, cd5 = c("cedar", 4), c("cedar", 5)
    cr2, cr3, cr4, cr5, cr6 = [c("cream", i) for i in range(2, 7)]
    tl2, tl3, tl4, tl5 = [c("teal", i) for i in range(2, 6)]
    r3, r4 = c("red", 3), c("red", 4)
    yl4 = c("yellow", 4)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 45, 29, 46, shd)
    cv.hline(4, 28, 47, shd)

    # Deep 6px 3/4 Dark Cedar Top Plane (x=2..29, y=2..9)!
    paint_oak_top_plane(cv, 2, 2, 29, depth=6, cedar_mode=True)
    # Small decorative bonsai/incense bowl on top-left of cedar top cap (x=6..10, y=2..5)
    cv.rect(6, 4, 10, 6, dw0)
    cv.hline(7, 9, 4, tl4)
    cv.hline(7, 9, 5, tl3)

    # Strictly Vertical Dark Cedar Frame (x=3..28, y=10..45)
    cv.rect(3, 10, 28, 45, dw0)
    cv.rect(4, 10, 5, 44, dw4)
    cv.rect(26, 10, 27, 44, dw3)
    # Lattice back interior (warm bamboo/paper screen backwall)
    cv.rect(6, 11, 25, 36, dw1)

    # Tier 1 (y=11..21): Asymmetric Japanese chigai-dana staggered shelves!
    # Left cubby (x=6..16): stacked rolled parchment scrolls (end-on circular spirals + long scroll!)
    cv.vline(17, 11, 21, dw4)
    # Pyramid of 5 rolled scroll ends in left cubby (x=7..15, y=14..20)
    scroll_ends = [(7, 18), (10, 18), (13, 18), (8, 15), (11, 15)]
    for sx, sy in scroll_ends:
        cv.rect(sx, sy, sx + 2, sy + 2, cr4)
        cv.put(sx, sy, cr6)
        cv.put(sx + 1, sy + 1, r3)  # red silk tie/core dot
    # Right cubby (x=18..25, y=11..21): celadon ceramic Kakariko vase!
    vase_rows = [
        ".#43#.",
        "..43..",
        ".4543.",
        "455432",
        "454432",
        ".4432.",
    ]
    cv.ascii_stamp(18, 15, vase_rows, {".": CLEAR, "#": dw0, "5": tl5, "4": tl4, "3": tl3, "2": tl2})

    # Shelf 1 plank (y=21..22)
    cv.hline(6, 25, 21, w4)
    cv.hline(6, 25, 22, dw3)

    # Tier 2 (y=23..33): Left lacquer tea caddy + teacup; Right horizontal tied parchment scrolls!
    cv.vline(14, 23, 33, dw4)
    # Left cubby (x=6..13): red-and-gold lacquer tea caddy (natsume) + small white tea cup
    cv.rect(7, 27, 10, 32, dw0)
    cv.rect(8, 28, 9, 31, r3)
    cv.hline(8, 9, 27, yl4)   # gold lid
    cv.put(8, 29, yl4)
    cv.rect(11, 30, 13, 32, cr5)
    cv.put(12, 30, tl4)       # green matcha inside cup!

    # Right cubby (x=15..25): two horizontal rolled parchment scrolls with crimson silk ribbons
    for sy in (26, 30):
        cv.rect(16, sy, 24, sy + 2, cr5)
        cv.hline(16, 24, sy, cr6)
        cv.hline(16, 24, sy + 2, cr3)
        cv.vline(20, sy, sy + 2, r4)  # red ribbon band
        cv.put(15, sy + 1, yl4)       # wooden roller dowel tips
        cv.put(25, sy + 1, yl4)

    # Shelf 2 plank (y=33..34)
    cv.hline(6, 25, 33, w4)
    cv.hline(6, 25, 34, dw3)

    # Bottom Sliding Shoji/Cedar Drawer Cabinet Base (y=35..43)
    cv.rect(6, 35, 15, 42, dw3)
    cv.rect(7, 36, 14, 41, w3)
    cv.hline(10, 11, 38, yl4)  # brass pull
    cv.rect(16, 35, 25, 42, dw3)
    cv.rect(17, 36, 24, 41, w3)
    cv.hline(20, 21, 38, yl4)

    # Short cedar feet at y=44..45
    cv.rect(7, 44, 24, 45, shd)

    return cv.im


# ===========================================================================
# 9. wall-weapon-rack.png (32x32, 2x2)
# ===========================================================================
def build_wall_weapon_rack(R: Ramps) -> Image.Image:
    """Rustic wall-mounted oak display rack (32x32, 2x2) with 3/4 top ledge holding an iron broadsword,
    wooden traveler's shield & curved hunting bow!"""
    cv = PixCanvas(32, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd4, cd5, cd6 = c("cedar", 4), c("cedar", 5), c("cedar", 6)
    st0, st1, st2, st3, st4, st5, st6 = [c("steel", i) for i in range(7)]
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    bl3, bl4 = c("blue", 3), c("blue", 4)
    r3 = c("red", 3)
    shd = c("ink", 0)

    # Wall drop shadow under wooden mounting plaque
    cv.rect(3, 27, 29, 28, shd)
    cv.vline(29, 6, 27, shd)

    # Oak Wall Mounting Plaque with 4px 3/4 Top Shelf Ledge (x=2..28, y=4..27)
    paint_oak_top_plane(cv, 2, 4, 28, depth=3, cedar_mode=False)
    cv.rect(2, 9, 28, 27, w0)
    cv.rect(3, 9, 27, 26, w3)
    # Horizontal timber slats & iron wall studs
    for sy in (13, 18, 23):
        cv.hline(3, 27, sy, w1)
        cv.hline(3, 27, sy + 1, w4)
    for sx in (4, 26):
        cv.put(sx, 10, st4)
        cv.put(sx, 25, st4)

    # 1. Left Slot: Gleaming Steel Broadsword hanging vertically (x=5..11, y=2..29)
    # Pommel & leather grip above rack ledge
    cv.rect(7, 2, 9, 3, yl4)       # brass pommel
    cv.rect(7, 4, 9, 7, w1)        # dark leather grip
    cv.put(8, 5, cd4)
    # Wide brass crossguard (x=5..11, y=8..9)
    cv.rect(5, 8, 11, 9, w0)
    cv.hline(6, 10, 8, yl5)
    cv.hline(5, 11, 9, yl3)
    # Broad steel blade with central fuller (x=6..10, y=10..27 -> point at y=29)
    cv.rect(6, 10, 10, 26, st0)
    for by in range(10, 26):
        cv.put(7, by, st6 if by < 20 else st5)  # razor lit left bevel
        cv.put(8, by, st3)                      # central fuller groove
        cv.put(9, by, st4)                      # right bevel
    cv.rect(7, 26, 9, 28, st0)
    cv.put(8, 26, st5)
    cv.put(8, 27, st4)
    cv.put(8, 29, st0)

    # 2. Center Slot: Traveler's Wooden & Iron Shield (x=11..21, y=10..24)
    shield_rows = [
        ".#########.",
        "#SSSSsSSSS#",
        "#S44bWb44S#",
        "#S4bbWbb4S#",
        "#S44rYr44S#",
        "#S43YYY34S#",
        "#S433Y334S#",
        ".#S43334S#.",
        ".#SS434SS#.",
        "..#SSSSS#..",
        "...#####...",
    ]
    cv.ascii_stamp(
        11,
        11,
        shield_rows,
        {
            ".": CLEAR,
            "#": st0,
            "S": st4,
            "s": st6,
            "4": cd5,
            "3": w4,
            "b": bl3,
            "W": st6,
            "r": r3,
            "Y": yl4,
        },
    )

    # 3. Right Slot: Curved Ash Traveler's Bow + taut bowstring (x=22..29, y=5..28)
    # Taut cream bowstring on left at x=23
    cv.vline(23, 7, 25, c("cream", 5))
    # Curved wooden bow limbs arching right to x=27..28
    bow_pts = [
        (23, 6), (24, 7), (26, 9), (27, 11), (27, 13), (26, 15),
        (26, 16), (26, 17),  # wrapped leather riser grip
        (27, 19), (27, 21), (26, 23), (24, 25), (23, 26),
    ]
    for bx, by in bow_pts:
        cv.rect(bx, by, bx + 1, by + 1, w0)
    for bx, by in bow_pts:
        col = r3 if 15 <= by <= 17 else cd5
        cv.put(bx, by, col)

    return cv.im


# ===========================================================================
# 10. cottage-cooking-stove.png (32x32, 2x2)
# ===========================================================================
def build_cottage_cooking_stove(R: Ramps) -> Image.Image:
    """Stone-and-cast-iron indoor kitchen stove (32x32, 2x2) with deep 7px 3/4 iron cooktop,
    stovepipe chimney, simmering stew pot & glowing firebox."""
    cv = PixCanvas(32, 32, R)
    c = cv.c
    st0, st1, st2, st3, st4, st5 = [c("steel", i) for i in range(6)]
    s0, s1, s2, s3, s4, s5 = [c("stone", i) for i in range(6)]
    br2, br3, br4, br5 = [c("brick", i) for i in range(2, 6)]
    r3, r4 = c("red", 3), c("red", 4)
    or3, or4, or5 = c("orange", 3), c("orange", 4), c("orange", 5)
    yl4, yl5 = c("yellow", 4), c("yellow", 5)
    wh5, wh6 = c("white", 5), c("white", 6)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 29, 29, 30, shd)
    cv.hline(4, 28, 31, shd)

    # Rear Cast-Iron Stovepipe Flue rising at top-right (x=21..26, y=1..9)
    cv.rect(21, 1, 26, 9, st0)
    cv.hline(22, 25, 2, st4)     # 3/4 pipe rim ellipse
    cv.hline(22, 25, 3, c("kuro", 0))
    cv.rect(22, 4, 23, 8, st3)
    cv.rect(24, 4, 25, 8, st1)

    # Deep 7px 3/4 Cast-Iron Cooktop Slab (x=3..28, y=7..15)!
    cv.rect(3, 7, 28, 15, st0)
    cv.rect(4, 8, 27, 13, st2)
    cv.hline(4, 27, 8, st3)
    # 1px crisp bright front cast-iron lip + under-lip shadow
    cv.hline(4, 27, 14, st4)
    cv.hline(4, 27, 15, st0)

    # Glowing right burner ring on cooktop (x=19..24, y=10..12)
    cv.rect(19, 10, 24, 12, st1)
    cv.hline(20, 23, 11, or4)

    # Simmering Stew Pot on Left Burner (x=6..16, y=3..13)!
    # Glowing burner ember ring underneath pot
    cv.hline(8, 14, 13, or4)
    # Copper/cast-iron pot body
    cv.rect(7, 6, 15, 12, st0)
    cv.rect(8, 8, 14, 11, st2)
    cv.vline(9, 8, 11, st4)      # pot specular highlight
    cv.put(6, 9, st3)            # left pot handle
    cv.put(16, 9, st3)           # right pot handle
    # 3/4 Open Pot Rim & Bubbling Golden-Orange Stew!
    cv.hline(8, 14, 6, st5)
    cv.hline(8, 14, 7, or4)
    cv.put(10, 7, yl5)           # stew bubble
    cv.put(12, 7, r4)            # diced carrot/meat
    # Wisp of fragrant steam above stew pot (y=2..4)
    cv.put(10, 4, wh5)
    cv.put(11, 3, wh6)
    cv.put(13, 4, wh5)

    # Stone & Brick Stove Body (x=4..27, y=16..28) — strictly vertical left/right walls!
    cv.rect(4, 16, 27, 28, s0)
    cv.rect(5, 16, 26, 27, s3)
    # Mortar stonework courses
    cv.hline(5, 26, 19, s1)
    cv.hline(5, 26, 23, s1)
    cv.vline(8, 16, 19, s1)
    cv.vline(23, 20, 23, s1)

    # Left: Glowing Cast-Iron Firebox Grate Door (x=7..16, y=18..26)
    cv.rect(7, 18, 16, 26, st0)
    cv.rect(8, 19, 15, 25, r3)
    # Glowing fire bars behind iron grate!
    for gx in (9, 11, 13):
        cv.vline(gx, 19, 25, yl4 if gx == 11 else or4)
    for gx in (10, 12, 14):
        cv.vline(gx, 19, 25, st1)  # vertical iron grate bars
    cv.put(11, 22, yl5)

    # Right: Cast-Iron Oven Warming Door with brass latch (x=18..25, y=18..26)
    cv.rect(18, 18, 25, 26, st0)
    cv.rect(19, 19, 24, 25, st2)
    cv.hline(19, 24, 19, st3)
    cv.put(20, 22, yl4)           # brass oven handle

    # Stone plinth feet (y=28..29)
    cv.rect(4, 27, 27, 29, s0)
    cv.hline(5, 26, 28, s4)

    return cv.im


# ===========================================================================
# 11. shop-display-counter.png (48x32, 3x2)
# ===========================================================================
def build_shop_display_counter(R: Ramps) -> Image.Image:
    """Wooden village general-store table (48x32, 3x2) with deep 8px 3/4 tabletop displaying
    glowing red elixirs, basket of fresh red apples, rolled bolts of cloth & folded adventurer tunic!"""
    cv = PixCanvas(48, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    r2, r3, r4, r5 = [c("red", i) for i in range(2, 6)]
    bl2, bl3, bl4, bl5 = [c("blue", i) for i in range(2, 6)]
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    gr3, gr4, gr5 = c("green", 3), c("green", 4), c("green", 5)
    tl3, tl4, tl5 = c("teal", 3), c("teal", 4), c("teal", 5)
    wh6 = c("white", 6)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 28, 44, 29, shd)
    cv.hline(4, 43, 30, shd)

    # Deep 8px 3/4 Merchant Display Tabletop (x=2..45, y=7..16)!
    paint_oak_top_plane(cv, 2, 7, 45, depth=8, cedar_mode=False)

    # Front Open Storage Shelf Under Table + 4 Stout Oak Legs (x=3..44, y=17..29)
    cv.rect(3, 17, 44, 19, w0)
    cv.hline(4, 43, 18, w3)
    for lx in (4, 41):
        cv.rect(lx, 19, lx + 2, 29, w0)
        cv.vline(lx + 1, 19, 28, w4)
    # Lower storage shelf holding extra wooden crate & cloth sack (x=7..40, y=20..27)
    cv.rect(7, 20, 40, 25, c("darkwood", 1))
    cv.hline(7, 40, 25, cd4)
    cv.hline(7, 40, 26, w0)
    # Small crate & rolled cloth under counter
    cv.rect(10, 21, 17, 24, w3)
    cv.outline_rect(10, 21, 17, 24, w0)
    cv.rect(22, 22, 29, 24, bl3)
    cv.rect(32, 21, 38, 24, c("straw", 3))

    # --- MERCHANDISE ON 3/4 DISPLAY COUNTERTOP ---
    # 1. Two Red Elixir Glass Flasks on left (x=5..12, y=4..12)
    for fx, fy in ((5, 5), (9, 6)):
        cv.put(fx + 1, fy, cd5)               # cork stopper
        cv.hline(fx, fx + 2, fy + 1, wh6)     # glass neck rim
        cv.rect(fx, fy + 2, fx + 2, fy + 5, r3)
        cv.put(fx, fy + 2, wh6)               # glass specular highlight
        cv.put(fx + 1, fy + 3, r5)            # glowing ruby core
        cv.hline(fx, fx + 2, fy + 5, r2)

    # 2. Woven Wicker Basket of Fresh Red Apples (x=14..22, y=6..13)
    cv.rect(14, 9, 22, 13, w0)
    cv.rect(15, 10, 21, 12, c("straw", 3))
    cv.hline(15, 21, 10, c("straw", 4))
    # Plump red apples with green leaf specks!
    apples = [(15, 7), (18, 7), (17, 8), (20, 8)]
    for ax, ay in apples:
        cv.rect(ax, ay, ax + 1, ay + 1, r4)
        cv.put(ax, ay, r5)
    cv.put(16, 6, gr4)
    cv.put(19, 6, gr5)

    # 3. Rolled Bolts of Colored Hateno Cloth (crimson, royal blue, gold — x=24..33, y=5..13)
    bolts = [(24, 7, bl2, bl4, bl5), (27, 6, r2, r4, r5), (30, 8, yl3, yl4, yl5)]
    for bx, by, c_dk, c_md, c_lt in bolts:
        cv.rect(bx, by, bx + 3, by + 5, w0)
        cv.rect(bx + 1, by + 1, bx + 2, by + 4, c_md)
        cv.vline(bx + 1, by + 1, by + 4, c_lt)
        cv.put(bx + 1, by, c("cream", 5))     # inner cardboard/cloth roll spiral!

    # 4. Neatly Folded Champion-Cyan / Teal Tunic with Gold Trim on right (x=35..43, y=8..13)
    cv.rect(35, 8, 43, 13, w0)
    cv.rect(36, 9, 42, 12, tl3)
    cv.hline(36, 42, 9, tl4)
    cv.hline(37, 41, 11, yl4)                 # Hylian gold embroidery band
    cv.put(39, 10, yl5)

    return cv.im


# ===========================================================================
# 12. wooden-wardrobe.png (32x48, 2x3)
# ===========================================================================
def build_wooden_wardrobe(R: Ramps) -> Image.Image:
    """Tall carved oak bedroom armoire (32x48, 2x3) following view34-guide.png OK cabinet:
    deep 6px 3/4 cornice top + 1px front lip + under-lip eave shadow + double doors & brass handles!"""
    cv = PixCanvas(32, 48, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    dw0, dw1, dw2 = c("darkwood", 0), c("darkwood", 1), c("darkwood", 2)
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 45, 29, 46, shd)
    cv.hline(4, 28, 47, shd)

    # Deep 6px 3/4 Overhanging Cornice Top Plane (x=2..29, y=2..9)!
    paint_oak_top_plane(cv, 2, 2, 29, depth=6, cedar_mode=False)
    # Carved cornice molding strip at y=10
    cv.rect(3, 10, 28, 11, w0)
    cv.hline(4, 27, 10, w2)
    cv.hline(4, 27, 11, cd4)

    # Strictly Vertical Oak Armoire Body (x=3..28, y=12..44)
    cv.rect(3, 12, 28, 44, w0)
    cv.rect(4, 12, 27, 42, w3)
    # Outer vertical stiles highlighted on left
    cv.vline(4, 12, 42, cd4)

    # Double Armoire Doors (Left door x=6..15, Right door x=16..25, y=13..35)
    cv.vline(15, 13, 35, dw0)   # center door seam
    cv.vline(16, 13, 35, w4)

    for dx0, dx1 in ((6, 14), (17, 25)):
        # Upper tall carved recessed panel (y=14..27)
        cv.outline_rect(dx0, 14, dx1, 27, dw2)
        cv.rect(dx0 + 1, 15, dx1 - 1, 26, w4)
        cv.hline(dx0 + 1, dx1 - 1, 15, cd4)
        cv.vline(dx0 + 1, 15, 26, cd4)
        cv.hline(dx0 + 1, dx1 - 1, 26, w2)
        # Lower square recessed panel (y=29..34)
        cv.outline_rect(dx0, 29, dx1, 34, dw2)
        cv.rect(dx0 + 1, 30, dx1 - 1, 33, w4)
        cv.hline(dx0 + 1, dx1 - 1, 30, cd4)
        # Iron/brass side hinges
        hx = dx0 - 1 if dx0 == 6 else dx1 + 1
        cv.put(hx, 16, yl3)
        cv.put(hx, 31, yl3)

    # Gleaming Brass Double-Door Handles & Escutcheon Plates (x=13..14 and x=17..18, y=22..25)
    cv.rect(13, 22, 14, 25, yl3)
    cv.put(13, 23, yl5)
    cv.rect(17, 22, 18, 25, yl3)
    cv.put(17, 23, yl5)

    # Bottom Blanket Drawer below doors (x=6..25, y=37..41)
    cv.hline(4, 27, 36, dw1)
    cv.outline_rect(6, 37, 25, 41, dw2)
    cv.rect(7, 38, 24, 40, w4)
    cv.hline(7, 24, 38, cd4)
    # Twin brass drawer pulls
    cv.rect(10, 39, 11, 39, yl5)
    cv.rect(20, 39, 21, 39, yl5)

    # Carved bracket feet & recessed apron arch (y=42..45)
    cv.rect(3, 42, 28, 45, w0)
    cv.hline(4, 27, 43, cd4)
    cv.rect(8, 44, 23, 45, shd)

    return cv.im


# ===========================================================================
# 13. woven-village-rug.png (48x32, 3x2)
# ===========================================================================
def build_woven_village_rug(R: Ramps) -> Image.Image:
    """Ornate woven red-gold-indigo fringed floor carpet (48x32, 3x2 — flat walkable floor overlay!)."""
    cv = PixCanvas(48, 32, R)
    c = cv.c
    r1, r2, r3, r4 = c("red", 1), c("red", 2), c("red", 3), c("red", 4)
    ak1, ak2, ak3, ak4 = c("aka", 1), c("aka", 2), c("aka", 3), c("aka", 4)
    nv1, nv2, nv3, nv4 = c("navy", 1), c("navy", 2), c("navy", 3), c("navy", 4)
    yl2, yl3, yl4, yl5 = c("yellow", 2), c("yellow", 3), c("yellow", 4), c("yellow", 5)
    cr3, cr4, cr5, cr6 = [c("cream", i) for i in range(3, 7)]

    # Transparent 1px outer margin + cream/gold knotted fringes on left (x=1..3) and right (x=44..46)!
    for fy in range(3, 29):
        if fy % 2 == 1:
            cv.hline(1, 3, fy, cr5 if (fy % 4 == 1) else yl4)
            cv.put(1, fy, cr3)
            cv.hline(44, 46, fy, cr5 if (fy % 4 == 1) else yl4)
            cv.put(46, fy, cr3)
        else:
            cv.put(3, fy, cr3)
            cv.put(44, fy, cr3)

    # Carpet outer dark crimson-indigo selvedge binding (x=4..43, y=2..29)
    cv.rect(4, 2, 43, 29, ak1)
    # 1px subtle floor contact edge at y=29
    cv.hline(4, 43, 29, nv1)

    # Outer Gold & Indigo Greek-key / geometric border frame (x=5..42, y=3..28)
    cv.rect(5, 3, 42, 28, nv2)
    cv.outline_rect(5, 3, 42, 28, yl4)
    cv.outline_rect(7, 5, 40, 26, yl3)
    # Alternating gold/red border knots inside navy band (y=4, y=27, x=6, x=41)
    for bx in range(6, 42, 2):
        col = yl5 if (bx // 2) % 2 == 0 else r4
        cv.put(bx, 4, col)
        cv.put(bx, 27, col)
    for by in range(5, 27, 2):
        col = yl5 if (by // 2) % 2 == 0 else r4
        cv.put(6, by, col)
        cv.put(41, by, col)

    # Rich Crimson-Red Woven Inner Field (x=8..39, y=6..25) with subtle warp/weft grain!
    for ry in range(6, 26):
        for rx in range(8, 40):
            weave = r3 if ((rx + ry) % 2 == 0) else ak3
            cv.put(rx, ry, weave)

    # Four Corner Indigo & Gold Spandrel Triangles
    for cx0, sgn_x in ((8, 1), (39, -1)):
        for cy0, sgn_y in ((6, 1), (25, -1)):
            for d in range(5):
                for k in range(5 - d):
                    px = cx0 + sgn_x * k
                    py = cy0 + sgn_y * d
                    cv.put(px, py, yl4 if (k + d == 4) else nv3)

    # Central Hateno/Kakariko Diamond Medallion (cx=23.5, cy=15.5)
    for ry in range(8, 24):
        for rx in range(14, 34):
            md = abs(rx - 23.5) * 0.75 + abs(ry - 15.5) * 1.1
            if md <= 2.0:
                cv.put(rx, ry, yl5)
            elif md <= 3.3:
                cv.put(rx, ry, r4)
            elif md <= 4.6:
                cv.put(rx, ry, cr5)
            elif md <= 6.2:
                cv.put(rx, ry, nv2)
            elif md <= 7.3:
                cv.put(rx, ry, yl4)

    # Flanking side mini-diamonds at x=13 and x=34, y=15..16
    for scx in (13, 34):
        cv.rect(scx - 1, 15, scx + 1, 16, yl4)
        cv.put(scx, 14, yl4)
        cv.put(scx, 17, yl4)
        cv.put(scx, 15, nv3)

    return cv.im


# ===========================================================================
# 14. wooden-stool-chair.png (16x16, 1x1)
# ===========================================================================
def build_wooden_stool_chair(R: Ramps) -> Image.Image:
    """Sturdy 3/4 oak tavern stool (16x16, 1x1) matching view34-guide.png 'OK: seat top 5 + legs'."""
    cv = PixCanvas(16, 16, R)
    c = cv.c
    w0, w1, w2, w3, w4 = [c("wood", i) for i in range(5)]
    cd4, cd5, cd6 = c("cedar", 4), c("cedar", 5), c("cedar", 6)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 14, 13, 15, shd)

    # 5px 3/4 Oak Seat Top Plane (x=2..13, y=2..7) + 1px bright lip (y=7) + 2px apron (y=8..9)!
    cv.rect(2, 2, 13, 9, w0)
    cv.hline(3, 12, 3, cd4)    # row 1 of 5px seat top
    cv.hline(3, 12, 4, cd5)    # row 2
    cv.hline(3, 12, 5, cd4)    # row 3 (plank seam)
    cv.hline(3, 12, 6, cd5)    # row 4
    cv.hline(3, 12, 7, cd6)    # row 5: crisp bright front lip!
    cv.hline(3, 12, 8, w2)     # under-lip seat apron

    # 4 Legs: 2 foreground corner legs (x=3..4 and x=11..12, y=9..14) + 2 recessed inner back legs (x=5, x=10, y=9..12)
    # Recessed back legs + horizontal rung stretcher
    cv.vline(6, 9, 12, w1)
    cv.vline(9, 9, 12, w1)
    cv.hline(4, 11, 11, w0)
    cv.hline(5, 10, 12, w2)

    # Foreground left & right stout legs
    cv.rect(3, 9, 5, 14, w0)
    cv.vline(4, 9, 13, w4)
    cv.rect(10, 9, 12, 14, w0)
    cv.vline(11, 9, 13, w3)

    return cv.im


# ===========================================================================
# 15. ancient-lab-furnace.png (48x48, 3x3)
# ===========================================================================
def build_ancient_lab_furnace(R: Ramps) -> Image.Image:
    """Hateno Ancient Tech Lab iconic bronze-and-slate Sheikah furnace (48x48, 3x3)
    with deep 7px 3/4 bronze/slate dome cap, exhaust chimney pipes, ornate bronze C-scroll ribs,
    and crackling glowing cyan Blue Flame!"""
    cv = PixCanvas(48, 48, R)
    c = cv.c
    k0, k1, k2, k3, k4 = [c("kuro", i) for i in range(5)]
    tm1, tm2, tm3 = c("tarmac", 1), c("tarmac", 2), c("tarmac", 3)
    ch2, ch3, ch4, ch5, ch6 = [c("cha", i) for i in range(2, 7)]
    yl2, yl3, yl4, yl5 = [c("yellow", i) for i in range(2, 6)]
    gl1, gl2, gl3, gl4, gl5, gl6 = [c("glass", i) for i in range(1, 7)]
    tl3, tl4, tl5 = c("teal", 3), c("teal", 4), c("teal", 5)
    cw5 = c("coolwhite", 5)
    wh6 = c("white", 6)
    shd = c("ink", 0)

    # Heavy floor drop shadow
    cv.rect(4, 44, 44, 46, shd)
    cv.hline(6, 42, 47, shd)

    # 1. Twin Ancient Bronze & Slate Exhaust Chimney Pipes at Top-Right & Top-Center (y=1..12)
    # Main Right Exhaust Stack (x=31..39, y=1..13) with 3/4 elliptical pipe mouth & brass flange!
    cv.rect(31, 2, 39, 13, k0)
    cv.hline(32, 38, 1, k0)
    cv.hline(32, 38, 2, ch5)        # 3/4 bronze rim highlight
    cv.hline(33, 37, 3, gl3)        # faint blue-flame exhaust glow inside flue!
    cv.hline(32, 38, 4, yl4)        # front pipe lip
    cv.rect(32, 5, 34, 12, ch4)
    cv.rect(35, 5, 38, 12, ch2)
    cv.hline(31, 39, 8, yl3)        # riveted brass pipe collar ring
    # Secondary Left Pressure Relief Vent Pipe (x=10..16, y=3..11)
    cv.rect(10, 4, 16, 11, k0)
    cv.hline(11, 15, 4, ch5)
    cv.hline(12, 14, 5, k1)
    cv.rect(11, 6, 13, 10, k3)
    cv.rect(14, 6, 15, 10, k2)
    cv.hline(10, 16, 8, ch4)

    # 2. Deep 7px 3/4 Ancient Slate & Bronze Furnace Cap Deck (x=6..41, y=9..17)!
    cv.rect(6, 9, 41, 17, k0)
    cv.rect(7, 10, 40, 15, k3)
    cv.hline(7, 40, 10, k4)
    # Concentric Ancient Bronze Ring & Glowing Cyan Rune Conduit inlaid in 3/4 Top Plane!
    cv.outline_rect(10, 11, 37, 14, ch4)
    cv.hline(14, 33, 12, gl4)
    cv.hline(18, 29, 13, gl6)       # glowing cyan energy ring on top deck!
    # 1px crisp bright bronze front cornice lip + 1px under-lip shadow
    cv.hline(7, 40, 16, yl4)
    cv.hline(7, 40, 17, k0)

    # 3. Main Sheikah Slate & Bronze Furnace Chassis (x=7..40, y=18..40) — strictly vertical side pilasters!
    cv.rect(7, 18, 40, 40, k0)
    cv.rect(8, 18, 39, 39, k2)

    # Flanking Ancient Bronze Ribbed Pillars (left x=8..12, right x=35..39) with glowing cyan circuit slits!
    for px0, lit in ((8, True), (35, False)):
        cv.rect(px0, 18, px0 + 4, 39, k0)
        cv.rect(px0 + 1, 18, px0 + 3, 38, ch4 if lit else ch3)
        if lit:
            cv.vline(px0 + 1, 18, 38, yl4)
        # Horizontal ribbed ancient coil rings + glowing cyan nodes
        for ry in (21, 26, 31, 36):
            cv.hline(px0 + 1, px0 + 3, ry, ch2)
            cv.put(px0 + 2, ry + 1, gl5)

    # Sheikah Eye Brow Crest above Combustion Chamber (x=14..33, y=18..22)
    cv.rect(14, 19, 33, 22, ch3)
    cv.hline(15, 32, 19, yl4)
    cv.rect(22, 19, 25, 22, k0)
    cv.rect(23, 20, 24, 21, gl6)    # glowing cyan Sheikah crest jewel!

    # 4. Recessed Obsidian Combustion Chamber Crackling with Iconic Cyan BLUE FLAME! (x=14..33, y=23..38)
    cv.rect(14, 23, 33, 38, k0)
    cv.rect(15, 24, 32, 37, gl1)    # deep midnight-blue firelight chamber glow
    cv.rect(17, 27, 30, 36, gl2)

    # Ancient bronze grate cradle at base of Blue Flame (x=16..31, y=35..37)
    cv.hline(16, 31, 36, ch4)
    for gx in range(17, 31, 3):
        cv.vline(gx, 35, 37, yl4)

    # Multi-layered roaring Cyan Blue Flame (asymmetric lively tongues!)
    blue_flame_rows = [
        ".......5........",  # y=23 tall central-left flame tip!
        "......464..5....",  # y=24 floating cyan sparks!
        ".....35W5.463...",  # y=25
        "...3.46WW45W53..",  # y=26 dancing asymmetric Blue Flame tongues
        "..3545WWW6WW64..",  # y=27
        ".2466WWWWWWW652.",  # y=28 brilliant white-cyan core!
        ".356WWWWWWWWW53.",  # y=29
        "245cWWWWWWWWWc42",  # y=30
        "356ccWWWWWWWcc53",  # y=31
        "245cccWWWWWccc42",  # y=32
    ]
    cv.ascii_stamp(
        16,
        23,
        blue_flame_rows,
        {
            ".": CLEAR,
            "2": gl3,
            "3": gl4,
            "4": tl4,
            "5": gl5,
            "6": gl6,
            "c": cw5,
            "W": wh6,
        },
    )

    # Side Copper/Bronze Manifold Pipes feeding furnace (left x=3..7, right x=40..44, y=25..37)
    for mx0, dir_l in ((3, True), (40, False)):
        cv.rect(mx0, 26, mx0 + 4, 29, k0)
        cv.hline(mx0 + 1, mx0 + 3, 27, yl4 if dir_l else ch4)
        cv.hline(mx0 + 1, mx0 + 3, 28, ch3)
        cv.rect(mx0, 29, mx0 + 3 if dir_l else mx0 + 4, 41, k0)
        vx = mx0 + 1 if dir_l else mx0 + 2
        cv.vline(vx, 29, 40, ch4)
        cv.vline(vx + 1, 29, 40, ch2)
        cv.put(vx, 34, gl5)         # cyan sight-glass gauge on pipe!

    # 5. Stepped 3/4 Slate & Bronze Pedestal Plinth Base (x=4..43, y=39..45)
    cv.rect(4, 39, 43, 45, k0)
    cv.hline(5, 42, 40, k4)         # 3/4 plinth top shelf
    cv.hline(5, 42, 41, ch4)        # bronze trim lip
    cv.hline(16, 31, 40, gl5)       # bright cyan Blue Flame bounce light on hearth lip!
    cv.hline(18, 29, 41, gl6)
    cv.rect(5, 42, 42, 44, k2)
    # Glowing cyan rune slots along base plinth
    for rx in (9, 15, 23, 31, 37):
        cv.hline(rx, rx + 1, 43, gl5)

    return cv.im


# ===========================================================================
# 16. purah-research-desk.png (48x32, 3x2)
# ===========================================================================
def build_purah_research_desk(R: Ramps) -> Image.Image:
    """Cluttered scientist's oak desk (48x32, 3x2) with deep 8px 3/4 oak desktop covered in
    glowing cyan Sheikah Slate diagnostic monitor, stacked notebooks, parchment scroll & brass gears!"""
    cv = PixCanvas(48, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    dw0, dw1, dw2 = c("darkwood", 0), c("darkwood", 1), c("darkwood", 2)
    k0, k1, k2, k3 = [c("kuro", i) for i in range(4)]
    gl3, gl4, gl5, gl6 = [c("glass", i) for i in range(3, 7)]
    yl2, yl3, yl4, yl5 = [c("yellow", i) for i in range(2, 6)]
    cr4, cr5, cr6 = c("cream", 4), c("cream", 5), c("cream", 6)
    wh6 = c("white", 6)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 29, 45, 30, shd)
    cv.hline(4, 44, 31, shd)

    # Deep 8px 3/4 Oak Scientist Desktop (x=2..45, y=7..16)!
    paint_oak_top_plane(cv, 2, 7, 45, depth=8, cedar_mode=False)

    # Twin Pedestal Drawer Cabinets (left x=3..15, right x=32..44, y=17..29) + Center Kneehole Drawer!
    # Center kneehole recessed shadow & upper pencil drawer (x=16..31, y=17..22)
    cv.rect(15, 17, 32, 28, dw0)
    cv.rect(16, 22, 31, 28, shd)    # open kneehole space under desk!
    cv.rect(16, 17, 31, 21, w3)
    cv.hline(17, 30, 18, cd4)
    cv.hline(22, 25, 19, yl4)       # center brass drawer handle

    # Left & Right 3-drawer oak pedestal stacks
    for px0, px1 in ((3, 15), (32, 44)):
        cv.rect(px0, 17, px1, 29, w0)
        cv.rect(px0 + 1, 17, px1 - 1, 28, w3)
        for dy in (18, 22, 25):
            cv.outline_rect(px0 + 2, dy, px1 - 2, dy + 2, dw2)
            cv.hline(px0 + 3, px1 - 3, dy + 1, w4)
            mx = (px0 + px1) // 2
            cv.put(mx, dy + 1, yl4)  # brass knob

    # --- PURAH'S ANCIENT TECH RESEARCH CLUTTER ON 3/4 DESKTOP ---
    # 1. Center-Left: Angled Ancient Bronze & Slate Sheikah Diagnostic Monitor glowing Cyan! (x=16..27, y=2..13)
    cv.rect(16, 2, 27, 11, k0)
    cv.outline_rect(17, 3, 26, 10, c("cha", 4))   # bronze Sheikah bezel
    cv.hline(17, 26, 3, yl4)
    cv.rect(18, 4, 25, 9, gl2 := c("glass", 2))   # dark cyan screen
    # Glowing cyan Sheikah Eye waveform & telemetry bars on monitor!
    cv.hline(19, 24, 5, gl5)
    cv.rect(21, 5, 22, 7, wh6)                    # bright cyan Sheikah pupil
    cv.put(21, 8, gl6)                            # Sheikah teardrop!
    cv.put(19, 7, gl4)
    cv.put(24, 7, gl4)
    # Bronze pedestal stand + glowing cyan slate cable across desk (y=11..13)
    cv.rect(20, 11, 23, 13, k0)
    cv.hline(19, 24, 12, yl3)
    cv.hline(16, 27, 13, gl5)                     # cyan screen bounce glow on oak desk!

    # 2. Left Stack: Purah's Stacked Research Notebooks (red & blue journals, x=4..13, y=5..13)
    # Bottom blue tome
    cv.rect(4, 9, 13, 13, w0)
    cv.rect(5, 10, 12, 12, c("blue", 3))
    cv.hline(5, 12, 11, cr5)                      # page edges
    # Top crimson diary (slightly offset)
    cv.rect(5, 6, 12, 10, w0)
    cv.rect(6, 7, 11, 8, c("red", 3))
    cv.hline(6, 11, 7, c("red", 4))
    cv.hline(6, 11, 9, cr6)
    cv.put(8, 7, yl4)                             # gold emblem on cover

    # 3. Center-Right: Unrolled Schematic Parchment Note (x=28..35, y=9..14)
    cv.rect(28, 9, 35, 14, cr5)
    cv.hline(28, 35, 9, cr6)
    cv.hline(29, 34, 11, gl4)                     # cyan ink rune sketch on paper!
    cv.put(31, 12, gl5)

    # 4. Far Right: Two Ancient Brass Gears / Cogs & Small Cyan Core Vial (x=36..43, y=6..13)
    gear_rows = [
        ".y.y.",
        "yYYYy",
        ".Y#Y.",
        "yY3Yy",
        ".y.y.",
    ]
    cv.ascii_stamp(36, 8, gear_rows, {".": CLEAR, "y": yl3, "Y": yl5, "3": yl4, "#": w0})
    # Ancient glowing cyan core crystal vial at (41..43, 6..11)
    cv.rect(41, 6, 43, 11, k0)
    cv.put(42, 6, yl4)
    cv.vline(42, 7, 10, gl6)
    cv.put(42, 8, wh6)

    return cv.im


# ===========================================================================
# 17. ancient-blueprint-board.png (48x32, 3x2)
# ===========================================================================
def build_ancient_blueprint_board(R: Ramps) -> Image.Image:
    """Wall-mounted dark-slate schematic chalkboard (48x32, 3x2) with 3/4 cedar-and-brass frame
    & chalk ledge, sketched with cyan Stalker Guardian & Sheikah Tower blueprints!"""
    cv = PixCanvas(48, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4 = [c("wood", i) for i in range(5)]
    cd4, cd5, cd6 = c("cedar", 4), c("cedar", 5), c("cedar", 6)
    k0, k1, k2, k3 = [c("kuro", i) for i in range(4)]
    tm1, tm2 = c("tarmac", 1), c("tarmac", 2)
    gl3, gl4, gl5, gl6 = [c("glass", i) for i in range(3, 7)]
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    wh5, wh6 = c("white", 5), c("white", 6)
    cr5, cr6 = c("cream", 5), c("cream", 6)
    r4 = c("red", 4)
    shd = c("ink", 0)

    # Wall drop shadow below chalk tray
    cv.rect(3, 28, 45, 29, shd)
    cv.vline(45, 4, 28, shd)

    # 3/4 Top Cedar Frame Ledge (3px top depth + 1px front lip: x=2..44, y=2..6)
    paint_oak_top_plane(cv, 2, 2, 44, depth=3, cedar_mode=False)

    # Main Framed Dark-Slate Schematic Board (x=2..44, y=6..26)
    cv.rect(2, 6, 44, 26, w0)
    cv.rect(3, 6, 43, 25, w3)
    # Brass corner brackets on board frame
    for bx, by in ((3, 6), (42, 6), (3, 24), (42, 24)):
        cv.rect(bx, by, bx + 1, by + 1, yl4)

    # Deep Dark-Slate Chalkboard Surface (x=5..41, y=7..24) with faint blueprint grid lines!
    cv.rect(5, 7, 41, 24, k1)
    for gx in range(9, 41, 6):
        for gy in range(8, 24, 2):
            cv.put(gx, gy, k2)
    for gy in range(10, 24, 5):
        for gx in range(6, 41, 2):
            cv.put(gx, gy, k2)

    # --- LEFT SCHEMATIC (x=7..23, y=8..23): Stalker Guardian Blueprint in Glowing Cyan Chalk! ---
    guardian_bp = [
        "....5555....",  # y=9  domed Guardian head
        "...56WW65...",  # y=10 glowing cyan targeting eye!
        "...554455...",  # y=11 neck ring
        "..56544565..",  # y=12 flared bell chassis
        "..54566545..",  # y=13 core reactor diagram
        "..55555555..",  # y=14 base skirt
        ".5.5....5.5.",  # y=15 articulated claw legs
        "5..5....5..5",  # y=16
        "5.5......5.5",  # y=17
    ]
    cv.ascii_stamp(
        8,
        9,
        guardian_bp,
        {".": CLEAR, "4": gl4, "5": gl5, "6": gl6, "W": wh6},
    )
    # Red chalk weak-point targeting reticle & callout line pointing to Guardian eye!
    cv.put(7, 10, r4)
    cv.hline(8, 10, 10, r4)
    cv.hline(7, 12, 20, wh5)    # chalk annotation notes below Guardian
    cv.hline(7, 10, 22, gl4)

    # Vertical dashed divider line at x=23
    for dy in range(8, 24, 2):
        cv.put(23, dy, gl3)

    # --- RIGHT SCHEMATIC (x=25..34, y=8..23): Sheikah Resurrection Tower Blueprint! ---
    tower_bp = [
        "..6W6..",  # y=8  Sheikah Tower crown terminal & side horns
        ".56665.",  # y=9
        "..545..",  # y=10 upper platform overhang
        "..565..",  # y=11 lattice shaft
        "..454..",  # y=12
        "..565..",  # y=13
        "..454..",  # y=14
        ".56565.",  # y=15 flared tower base buttresses
        ".54545.",  # y=16
        "55...55",  # y=17
    ]
    cv.ascii_stamp(25, 8, tower_bp, {".": CLEAR, "4": gl4, "5": gl5, "6": gl6, "W": wh6})
    cv.hline(25, 32, 20, gl5)
    cv.hline(25, 30, 22, wh5)

    # Far-Right Pinned Cream Parchment Note with Red Tack Pin (x=35..40, y=9..16)
    cv.rect(35, 9, 40, 15, cr5)
    cv.hline(35, 40, 9, cr6)
    cv.put(37, 9, r4)           # red thumbtack!
    cv.hline(36, 39, 11, w3)
    cv.hline(36, 38, 13, gl4)

    # 3/4 Protruding Bottom Chalk & Scroll Ledge Tray (x=2..44, y=25..28)
    cv.rect(2, 25, 44, 28, w0)
    cv.hline(3, 43, 25, cd5)    # tray top plane
    cv.hline(3, 43, 26, cd6)    # crisp 1px front lip!
    cv.hline(3, 43, 27, w2)
    # White & cyan chalk sticks resting on tray
    cv.hline(12, 14, 25, wh6)
    cv.hline(28, 30, 25, gl6)
    cv.rect(35, 24, 38, 25, yl4)  # small brass compass/eraser

    return cv.im


# ===========================================================================
# 18. elixir-alchemy-shelf.png (32x48, 2x3)
# ===========================================================================
def build_elixir_alchemy_shelf(R: Ramps) -> Image.Image:
    """Apothecary wooden shelf (32x48, 2x3) with deep 6px 3/4 top cap, crammed with glowing
    crimson, emerald & cyan glass potion flasks, mortar & dried Hateno herbs!"""
    cv = PixCanvas(32, 48, R)
    c = cv.c
    w0, w1, w2, w3, w4 = [c("wood", i) for i in range(5)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    dw0, dw1, dw2 = c("darkwood", 0), c("darkwood", 1), c("darkwood", 2)
    r2, r3, r4, r5 = [c("red", i) for i in range(2, 6)]
    gr2, gr3, gr4, gr5 = [c("green", i) for i in range(2, 6)]
    gl2, gl3, gl4, gl5, gl6 = [c("glass", i) for i in range(2, 7)]
    tl4, tl5 = c("teal", 4), c("teal", 5)
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    wh5, wh6 = c("white", 5), c("white", 6)
    fo2, fo3, fo4 = c("foliage", 2), c("foliage", 3), c("foliage", 4)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 45, 29, 46, shd)
    cv.hline(4, 28, 47, shd)

    # Deep 6px 3/4 Apothecary Cabinet Top Cap (x=2..29, y=2..9)!
    paint_oak_top_plane(cv, 2, 2, 29, depth=6, cedar_mode=False)
    # Stone mortar & pestle + small amber vial sitting on top cap (x=20..25, y=2..6)
    cv.rect(20, 4, 25, 6, c("stone", 1))
    cv.hline(21, 24, 4, c("stone", 5))
    cv.hline(21, 24, 5, c("stone", 3))
    cv.line(23, 4, 25, 2, cr5 := c("cream", 5))  # pestle

    # Strictly Vertical Oak Apothecary Frame (x=3..28, y=10..45)
    cv.rect(3, 10, 28, 45, w0)
    cv.rect(4, 10, 5, 43, w4)
    cv.vline(4, 10, 43, cd4)
    cv.rect(26, 10, 27, 43, w3)

    def draw_flask(x: int, y_bot: int, style: str, shape: str = "round") -> None:
        if style == "crimson":
            c_dk, c_md, c_lt, c_core = r2, r3, r4, r5
        elif style == "emerald":
            c_dk, c_md, c_lt, c_core = gr2, gr3, gr4, gr5
        elif style == "cyan":
            c_dk, c_md, c_lt, c_core = gl3, gl4, gl5, gl6
        else:  # golden stamina/hasty elixir!
            c_dk, c_md, c_lt, c_core = yl3, yl4, yl5, wh6

        if shape == "round":
            # 5px wide x 7px tall bulbous round alchemist flask
            cv.put(x + 2, y_bot - 6, cd5)             # cork stopper
            cv.hline(x + 1, x + 3, y_bot - 5, wh5)    # glass neck lip
            cv.rect(x + 1, y_bot - 4, x + 3, y_bot, c_md)
            cv.rect(x, y_bot - 3, x + 4, y_bot - 1, c_md)
            cv.vline(x + 4, y_bot - 3, y_bot - 1, c_dk)
            cv.hline(x + 1, x + 3, y_bot, c_dk)
            cv.put(x + 1, y_bot - 3, wh6)             # specular glass glint
            cv.rect(x + 1, y_bot - 2, x + 2, y_bot - 1, c_core)
            cv.put(x + 2, y_bot - 2, c_lt)
        else:
            # 4px wide x 8px tall tall cylindrical/conical vial
            cv.hline(x + 1, x + 2, y_bot - 7, cd5)    # cork
            cv.hline(x + 1, x + 2, y_bot - 6, wh5)
            cv.rect(x, y_bot - 5, x + 3, y_bot, c_md)
            cv.vline(x + 3, y_bot - 5, y_bot, c_dk)
            cv.vline(x, y_bot - 4, y_bot - 1, c_lt)
            cv.put(x, y_bot - 5, wh6)
            cv.put(x + 1, y_bot - 3, c_core)

    # Shelf Bay 1 (y=11..19): Glowing Crimson, Cyan & Emerald Round Flasks + Hanging Herb Bundle!
    cv.rect(6, 11, 25, 19, dw0)
    draw_flask(6, 19, "crimson", "round")
    draw_flask(12, 19, "cyan", "tall")
    draw_flask(17, 19, "emerald", "round")
    # Hanging dried sage/silent-princess herb bundle at right (x=23..25, y=11..17)
    cv.put(24, 11, yl4)   # twine tie
    cv.rect(23, 12, 25, 15, fo3)
    cv.vline(24, 12, 16, fo4)
    cv.put(23, 16, gl5)   # blue herb blossom tip!
    cv.put(25, 16, gl6)
    cv.hline(6, 25, 20, cd5)
    cv.hline(6, 25, 21, w2)

    # Shelf Bay 2 (y=22..30): Emerald Tall Vial, Glowing Cyan Round Elixir, Crimson Flask, Golden Vial!
    cv.rect(6, 22, 25, 30, dw0)
    draw_flask(6, 30, "emerald", "tall")
    draw_flask(11, 30, "cyan", "round")
    draw_flask(17, 30, "crimson", "tall")
    draw_flask(21, 30, "gold", "tall")
    cv.hline(6, 25, 31, cd5)
    cv.hline(6, 25, 32, w2)

    # Shelf Bay 3 (y=33..41): Apothecary Herb Jars + Cyan & Crimson Elixirs!
    cv.rect(6, 33, 25, 41, dw0)
    draw_flask(6, 41, "cyan", "round")
    # Dried herb apothecary jar with parchment label (x=12..16, y=34..41)
    cv.hline(13, 15, 34, cd5)
    cv.rect(12, 35, 16, 41, fo2)
    cv.vline(12, 35, 40, fo4)
    cv.rect(13, 37, 15, 39, cr5)   # paper label!
    cv.put(14, 38, r3)
    draw_flask(18, 41, "crimson", "round")
    # Small bundle of green medicinal leaves
    cv.rect(23, 38, 25, 41, fo3)
    cv.hline(23, 25, 38, tl5)

    # Base plinth & feet (y=42..45)
    cv.hline(4, 27, 42, cd5)
    cv.hline(4, 27, 43, w2)
    cv.rect(8, 44, 23, 45, shd)

    return cv.im


# ===========================================================================
# 19. dye-fabric-loom.png (32x32, 2x2)
# ===========================================================================
def build_dye_fabric_loom(R: Ramps) -> Image.Image:
    """Kochi Dye Shop / Hateno wooden craftsman weaving loom (32x32, 2x2) in 3/4 view with
    5px 3/4 top timber crossbeam, wound red/blue/gold yarn spools & woven tri-color fabric sheet!"""
    cv = PixCanvas(32, 32, R)
    c = cv.c
    w0, w1, w2, w3, w4, w5 = [c("wood", i) for i in range(6)]
    cd3, cd4, cd5, cd6 = [c("cedar", i) for i in range(3, 7)]
    r2, r3, r4, r5 = [c("red", i) for i in range(2, 6)]
    bl2, bl3, bl4, bl5 = [c("blue", i) for i in range(2, 6)]
    yl2, yl3, yl4, yl5 = [c("yellow", i) for i in range(2, 6)]
    cr4, cr5, cr6 = c("cream", 4), c("cream", 5), c("cream", 6)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(3, 29, 29, 30, shd)
    cv.hline(4, 28, 31, shd)

    # 5px 3/4 Top Oak Heddle Crossbeam Cap (x=3..28, y=2..8)!
    paint_oak_top_plane(cv, 3, 2, 28, depth=5, cedar_mode=False)

    # Three Wound Yarn Spools Mounted on Upper Rack (Red, Royal Blue, Gold: y=8..12)
    spools = [
        (7, 11, r2, r4, r5),
        (13, 18, bl2, bl4, bl5),
        (20, 24, yl2, yl4, yl5),
    ]
    cv.hline(6, 25, 10, w0)   # iron/oak spindle rod
    for sx0, sx1, c_dk, c_md, c_lt in spools:
        cv.rect(sx0, 9, sx1, 12, c_md)
        cv.hline(sx0, sx1, 9, c_lt)
        cv.hline(sx0, sx1, 12, c_dk)

    # Left & Right Strictly Vertical Oak Loom Side Uprights (x=3..6 and x=25..28, y=8..29)
    for px0, lit in ((3, True), (25, False)):
        cv.rect(px0, 8, px0 + 3, 29, w0)
        cv.rect(px0 + 1, 9, px0 + 2, 28, w4 if lit else w3)
        if lit:
            cv.vline(px0 + 1, 9, 28, cd4)

    # 3/4 Horizontal/Sloped Warp Bed & Beater Bar (x=7..24, y=13..22)
    # Crisp warp threads descending from yarn spools into beater bar (y=13..15)
    for wx in range(7, 25):
        if wx <= 12:
            tcol = r4 if wx % 2 == 0 else cr5
        elif wx <= 18:
            tcol = bl4 if wx % 2 == 0 else cr5
        else:
            tcol = yl4 if wx % 2 == 0 else cr5
        cv.vline(wx, 13, 15, tcol)

    # Wooden Reed / Beater Frame Bar across middle (x=6..25, y=15..16)
    cv.hline(6, 25, 15, cd6)
    cv.hline(6, 25, 16, w1)

    # Colorful Woven Red / Blue / Gold Hateno Tapestry Fabric on 3/4 Breast Beam & Hanging Front Roll (y=17..25)!
    for fy in range(17, 25):
        for fx in range(7, 25):
            if fx <= 12:
                col = r4 if (fx + fy) % 2 == 0 else r3
                if fy == 20:
                    col = yl4   # gold weft stripe!
            elif fx <= 18:
                col = bl4 if (fx + fy) % 2 == 0 else bl3
                if fy == 20:
                    col = cr6   # white weft stripe!
            else:
                col = yl4 if (fx + fy) % 2 == 0 else yl3
                if fy == 20:
                    col = r4    # crimson weft stripe!
            if fy == 21:
                # 1px bright front highlight lip as cloth wraps over front breast roller!
                col = r5 if fx <= 12 else (bl5 if fx <= 18 else yl5)
            elif fy >= 23:
                col = r2 if fx <= 12 else (bl2 if fx <= 18 else yl2)
            cv.put(fx, fy, col)

    # Wooden Weaving Shuttle resting on warp cloth at (11..16, 18..19)
    cv.hline(11, 16, 18, w0)
    cv.hline(12, 15, 18, cd6)
    cv.put(13, 18, r4)

    # Front Breast Beam Roller & Foot Treadle Pedals at Base (y=25..29)
    cv.hline(6, 25, 25, w0)
    cv.hline(7, 24, 26, w3)
    # Foot treadle pedals on floor (x=10..12, x=15..17, x=20..22, y=27..29)
    for tx in (10, 15, 20):
        cv.rect(tx, 27, tx + 2, 29, w0)
        cv.put(tx + 1, 27, cd5)
        cv.put(tx + 1, 28, w3)

    return cv.im


# ===========================================================================
# 20. sheikah-guidance-pedestal-mini.png (32x32, 2x2)
# ===========================================================================
def build_sheikah_guidance_pedestal_mini(R: Ramps) -> Image.Image:
    """Indoor Hateno Lab ancient Sheikah Slate upgrade Guidance Stone terminal (32x32, 2x2)
    with 6px 3/4 slate/bronze top cap, suspended glowing teardrop distilling nozzle
    dripping radiant cyan rune energy onto the 3/4 Sheikah Slate cradle!"""
    cv = PixCanvas(32, 32, R)
    c = cv.c
    k0, k1, k2, k3, k4 = [c("kuro", i) for i in range(5)]
    ch2, ch3, ch4, ch5 = [c("cha", i) for i in range(2, 6)]
    yl3, yl4, yl5 = c("yellow", 3), c("yellow", 4), c("yellow", 5)
    gl2, gl3, gl4, gl5, gl6 = [c("glass", i) for i in range(2, 7)]
    tl4, tl5 = c("teal", 4), c("teal", 5)
    cw5 = c("coolwhite", 5)
    wh6 = c("white", 6)
    shd = c("ink", 0)

    # Floor drop shadow
    cv.rect(4, 29, 27, 30, shd)
    cv.hline(6, 25, 31, shd)

    # 1. Upper Arching Guidance Stone Hood & 5px 3/4 Crown Cap (x=5..26, y=2..12)
    # Sculpted bronze Sheikah ear-scroll horns on upper sides (x=5..7, x=24..26, y=4..8)
    cv.rect(5, 4, 7, 8, k0)
    cv.vline(6, 5, 7, yl4)
    cv.put(6, 4, ch5)
    cv.rect(24, 4, 26, 8, k0)
    cv.vline(25, 5, 7, ch4)
    cv.put(25, 4, yl4)

    cv.rect(8, 2, 23, 8, k0)
    cv.rect(9, 3, 22, 6, k3)
    cv.hline(9, 22, 3, k4)
    # Glowing cyan circular rune ring inlaid on top cap!
    cv.hline(12, 19, 4, gl5)
    cv.hline(14, 17, 5, wh6)
    # 1px crisp bronze front lip on crown cap
    cv.hline(9, 22, 7, yl4)
    cv.hline(8, 23, 8, k0)

    # Left & Right Bronze C-Scroll Support Arms flanking the dripping cyan core (x=6..10 and x=21..25, y=8..17)
    for ax0, lit in ((6, True), (21, False)):
        cv.rect(ax0, 8, ax0 + 4, 17, k0)
        cv.rect(ax0 + 1, 9, ax0 + 3, 16, ch4 if lit else ch3)
        if lit:
            cv.vline(ax0 + 1, 9, 16, yl4)
        cv.vline(ax0 + 2, 10, 15, gl5)   # glowing cyan vein down support arm!

    # Dark recessed alcove behind dripping teardrop nozzle (x=11..20, y=9..17)
    cv.rect(11, 9, 20, 17, k0)
    cv.rect(12, 9, 19, 16, gl2)

    # Iconic Sheikah Guidance Stone Inverted Teardrop Nozzle & Falling Cyan Energy Drop! (x=13..18, y=9..16)
    nozzle_rows = [
        ".4664.",  # y=9  bronze-rimmed upper emitter collar
        ".5WW5.",  # y=10 incandescent white-cyan core
        "..6W6.",  # y=11 tapering guidance teardrop
        "..56..",  # y=12 nozzle tip!
        "......",  # y=13 gap!
        "..6W..",  # y=14 mid-air falling cyan rune droplet!
        "..56..",  # y=15 splash halo above slate!
    ]
    cv.ascii_stamp(13, 9, nozzle_rows, {".": CLEAR, "4": yl4, "5": gl5, "6": gl6, "W": wh6})

    # 2. Deep 5px 3/4 Horizontal Slate Upgrade Cradle Deck (x=6..25, y=16..21)!
    cv.rect(6, 16, 25, 21, k0)
    cv.rect(7, 17, 24, 19, k3)
    # Docked Sheikah Slate resting flat in cradle slot (x=11..20, y=17..19) glowing bright cyan!
    cv.rect(11, 17, 20, 19, ch4)
    cv.rect(12, 17, 19, 18, gl6)
    cv.hline(14, 17, 18, wh6)            # splash impact glow on Sheikah Slate screen!
    # 1px crisp bronze front cradle lip + under-lip shadow
    cv.hline(7, 24, 20, yl4)
    cv.hline(7, 24, 21, k0)

    # 3. Lower Flared Pedestal Column with Glowing Cyan Constellation Circuit Veins (x=7..24, y=22..29)
    cv.rect(7, 22, 24, 27, k0)
    cv.rect(8, 22, 23, 26, k2)
    # Bronze trim & glowing cyan Sheikah rune conduits on pedestal front face
    cv.vline(9, 22, 26, ch4)
    cv.vline(22, 22, 26, ch3)
    cv.vline(15, 22, 26, gl6)
    cv.vline(16, 22, 26, cw5)
    cv.hline(11, 20, 24, gl5)
    cv.put(11, 25, gl6)
    cv.put(20, 25, gl6)

    # Stepped bronze & slate octagonal base plinth (x=5..26, y=27..29)
    cv.rect(5, 27, 26, 29, k0)
    cv.hline(6, 25, 27, k4)
    cv.hline(6, 25, 28, ch4)
    cv.hline(13, 18, 28, gl5)

    return cv.im


# ===========================================================================
# 4x VISUAL QA SHEET BUILDER (20 Individual Cards + Cozy Village Inn & Hateno Tech Lab Mini-Room!)
# ===========================================================================
def load_rpg_character(charset_path: Path) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    # Front-facing 24x32 RPG hero from FantasyPeople1.png
    return sheet.crop((24, 64, 48, 96))


def paint_split_interior_room_bg(
    R: Ramps,
    dio_w: int,
    dio_h: int,
    split_x: int,
) -> Image.Image:
    """Paints a 3/4 cozy interior dual-room diorama background:
    - Left wing (0..split_x-1): Warm Hateno/Kakariko Village Inn & Cottage (plaster/timber back wall + warm oak plank floor)
    - Right wing (split_x..dio_w-1): Hateno Ancient Tech Lab & Dye Workshop (slate/timber lab wall + flagstones)
    Strictly uses colors from `R` (`fable-city.json`).
    """
    im = Image.new("RGBA", (dio_w, dio_h), R["floorwood"][2])
    px = im.load()

    wall_h = 32  # 2-tile tall interior north back wall (y=0..31)
    for y in range(dio_h):
        for x in range(dio_w):
            is_lab = x >= split_x
            if y < 4:
                # Top wall ceiling timber cornice
                col = R["darkwood"][1] if is_lab else R["wood"][1]
            elif y < wall_h - 4:
                # Cream plaster / slate wainscot interior wall
                if is_lab:
                    col = R["stone"][3] if ((x // 16 + y // 8) % 2 == 0) else R["stone"][2]
                    if y % 8 == 0 or x % 16 == 0:
                        col = R["stone"][1]
                else:
                    col = R["cream"][4] if ((x + y) % 7 != 0) else R["cream"][3]
                    if x % 32 in (0, 1):
                        col = R["wood"][3]   # vertical timber wall posts!
            elif y < wall_h:
                # Wooden baseboard molding
                col = R["kuro"][2] if is_lab else R["wood"][2]
                if y == wall_h - 4:
                    col = R["cha"][4] if is_lab else R["cedar"][4]
            else:
                # Floor! Warm oak floorboards on Left Inn; Slate flagstone floor on Right Ancient Tech Lab
                if is_lab:
                    tx, ty = x % 16, y % 16
                    col = R["pavement"][2] if ((x // 16 + y // 16) % 2 == 0) else R["tarmac"][3]
                    if tx == 0 or ty == 0:
                        col = R["pavement"][1]
                    elif tx == 1 and ty == 1:
                        col = R["pavement"][3]
                else:
                    plank_row = (y - wall_h) // 6
                    seam_x = (x + plank_row * 13) % 24
                    col = R["floorwood"][3] if (plank_row % 2 == 0) else R["cedar"][3]
                    if (y - wall_h) % 6 == 0 or seam_x == 0:
                        col = R["floorwood"][1]
                    elif (y - wall_h) % 6 == 1:
                        col = R["floorwood"][4]
            px[x, y] = col

    # Dividing interior timber partition wall pillar between Cozy Inn & Ancient Tech Lab (x=split_x-2..split_x+1)
    for y in range(dio_h):
        if 80 <= y <= 116:
            continue  # open doorway threshold connecting Inn & Tech Lab!
        for dx, col in ((-2, R["wood"][0]), (-1, R["cedar"][4]), (0, R["wood"][3]), (1, R["wood"][0])):
            if 0 <= split_x + dx < dio_w:
                px[split_x + dx, y] = col

    return im


def render_qa_sheet(
    written: list[tuple[str, Path]],
    R: Ramps,
    out_path: Path,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4
    actor = load_rpg_character(CHARSET_PATH)
    imgs: dict[str, Image.Image] = {name: Image.open(p).convert("RGBA") for name, p in written}

    # --- TOP SECTION: Assembled Cozy Village Inn & Hateno Ancient Tech Lab Mini-Room (4x!) ---
    # 24x10 tiles = 384x160 native -> 1536x640 at 4x!
    dio_w, dio_h = 384, 160
    split_x = 240  # Left 15 tiles (240px) = Cozy Village Inn/Cottage; Right 9 tiles (144px) = Hateno Ancient Tech Lab
    dio = paint_split_interior_room_bg(R, dio_w, dio_h, split_x)

    # All 20 props assembled into a lived-in Cozy Inn & Ancient Tech Lab + 24x32 Hero actors for scale check!
    placements: list[tuple[Image.Image, int, int]] = [
        # 0. Walkable Floor Overlay Rug first!
        (imgs["woven-village-rug"], 96, 84),

        # --- LEFT ROOM: Cozy Village Inn, Tavern & Cottage (x=0..238) ---
        # Back wall row: Bookshelf, Hearth Fireplace, Wall Weapon Rack, Kakariko Scroll Shelf, Wooden Wardrobe!
        (imgs["wooden-bookshelf"], 6, 4),
        (imgs["kakariko-scroll-shelf"], 40, 4),
        (imgs["hearth-fireplace"], 88, 0),
        (imgs["wall-weapon-rack"], 144, 2),
        (imgs["wooden-wardrobe"], 180, 4),
        (imgs["cottage-cooking-stove"], 206, 16),

        # Upper-mid bedroom & tatami corner (left) + Reception Counter (right-mid)
        (imgs["inn-quilt-bed"], 6, 58),
        (imgs["kakariko-futon-bed"], 42, 66),
        (imgs["inn-reception-counter"], 148, 56),
        (actor, 120, 62),  # Hero warming up by the hearth & rug!

        # Foreground Tavern & Shop zone: Oak Dining Table Set, Tavern Round Table + Stools, Shop Display Counter!
        (imgs["oak-dining-table-set"], 8, 118),
        (imgs["tavern-round-table"], 72, 118),
        (imgs["wooden-stool-chair"], 56, 126),
        (imgs["wooden-stool-chair"], 106, 126),
        (imgs["shop-display-counter"], 156, 118),
        (actor, 130, 116),

        # --- RIGHT ROOM: Hateno Ancient Tech Lab & Dye Craft (x=242..383) ---
        # Back wall row: Ancient Blueprint Board, Elixir Alchemy Shelf, Iconic Blue-Flame Lab Furnace!
        (imgs["ancient-blueprint-board"], 246, 2),
        (imgs["elixir-alchemy-shelf"], 298, 4),
        (imgs["ancient-lab-furnace"], 332, 2),

        # Mid Lab floor: Purah's Research Desk + Stool + Hero inspecting Sheikah Monitor!
        (imgs["purah-research-desk"], 248, 60),
        (imgs["wooden-stool-chair"], 264, 92),
        (actor, 302, 62),

        # Foreground Lab & Dye Craft corner: Sheikah Guidance Pedestal Mini + Kochi Dye Fabric Loom!
        (imgs["sheikah-guidance-pedestal-mini"], 338, 66),
        (imgs["dye-fabric-loom"], 252, 118),
        (actor, 304, 116),
    ]

    for im, px_x, px_y in placements:
        dio.alpha_composite(im, (px_x, px_y))

    dio_4x = dio.resize((dio_w * scale, dio_h * scale), Image.Resampling.NEAREST)

    # --- BOTTOM SECTION: All 20 Individual Props at 4x beside 24x32 Hero Reference! (5 cols x 4 rows) ---
    cols = 5
    rows_n = (len(written) + cols - 1) // cols
    cell_w, cell_h = 384, 236

    chk_a = R["tarmac"][0]
    chk_b = R["tarmac"][1]
    chk_bdr = R["steel"][2]
    actor_4x = actor.resize((actor.width * scale, actor.height * scale), Image.Resampling.NEAREST)

    sheet_w = max(cols * cell_w + 16, dio_4x.width + 24)
    top_dio_block_h = 36 + dio_4x.height + 16
    sheet_h = top_dio_block_h + 28 + rows_n * cell_h + 16

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (12, 10),
        "Wild-Frontier Wave 3 Batch 6 (4x QA) -- 20 Cozy Village Indoor Furniture & Hateno Ancient Tech Lab Props (fable-city locked)",
        fill=(242, 238, 234, 255),
    )
    dio_x0 = (sheet_w - dio_4x.width) // 2
    sheet.paste(dio_4x, (dio_x0, 32))
    draw.rectangle(
        [dio_x0 - 1, 31, dio_x0 + dio_4x.width, 32 + dio_4x.height],
        outline=chk_bdr,
    )

    grid_y0 = top_dio_block_h
    draw.text(
        (12, grid_y0 + 4),
        "Individual 4x Prop Cards (Each shown beside 24x32 FantasyPeople1 Hero for 3/4 Top-Face & Scale Inspection):",
        fill=(196, 224, 228, 255),
    )

    for idx, (name, _) in enumerate(written):
        im = imgs[name]
        col_i, row_i = idx % cols, idx // cols
        x0 = 8 + col_i * cell_w
        y0 = grid_y0 + 26 + row_i * cell_h
        bx0, by0, bx1, by1 = x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 6

        draw.rectangle([bx0, by0, bx1, by1], fill=chk_a, outline=chk_bdr)
        for cy_i in range(by0 + 2, by1 - 1, 16):
            for cx_i in range(bx0 + 2, bx1 - 1, 16):
                if ((cx_i // 16) + (cy_i // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx_i, cy_i, min(bx1 - 2, cx_i + 15), min(by1 - 2, cy_i + 15)],
                        fill=chk_b,
                    )

        draw.text(
            (x0 + 8, y0 + 5),
            f"{idx + 1:02d}. {name} ({im.width}x{im.height})",
            fill=(236, 219, 149, 255) if idx >= 14 else (228, 234, 244, 255),
        )

        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        gap = 10
        pair_w = up.width + gap + actor_4x.width
        start_x = bx0 + max(4, ((bx1 - bx0) - pair_w) // 2)
        base_y = by0 + ((by1 - by0) + max(up.height, actor_4x.height)) // 2

        sheet.alpha_composite(up, (start_x, base_y - up.height))
        sheet.alpha_composite(actor_4x, (start_x + up.width + gap, base_y - actor_4x.height))

    sheet.save(out_path)
    return out_path


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], Callable[[Ramps], Image.Image]]] = [
        # Inn, Tavern & Cottage Living (14)
        ("inn-quilt-bed", (32, 48), build_inn_quilt_bed),
        ("kakariko-futon-bed", (32, 32), build_kakariko_futon_bed),
        ("hearth-fireplace", (48, 48), build_hearth_fireplace),
        ("inn-reception-counter", (64, 32), build_inn_reception_counter),
        ("oak-dining-table-set", (48, 32), build_oak_dining_table_set),
        ("tavern-round-table", (32, 32), build_tavern_round_table),
        ("wooden-bookshelf", (32, 48), build_wooden_bookshelf),
        ("kakariko-scroll-shelf", (32, 48), build_kakariko_scroll_shelf),
        ("wall-weapon-rack", (32, 32), build_wall_weapon_rack),
        ("cottage-cooking-stove", (32, 32), build_cottage_cooking_stove),
        ("shop-display-counter", (48, 32), build_shop_display_counter),
        ("wooden-wardrobe", (32, 48), build_wooden_wardrobe),
        ("woven-village-rug", (48, 32), build_woven_village_rug),
        ("wooden-stool-chair", (16, 16), build_wooden_stool_chair),
        # Hateno Ancient Tech Lab & Dye Craft (6)
        ("ancient-lab-furnace", (48, 48), build_ancient_lab_furnace),
        ("purah-research-desk", (48, 32), build_purah_research_desk),
        ("ancient-blueprint-board", (48, 32), build_ancient_blueprint_board),
        ("elixir-alchemy-shelf", (32, 48), build_elixir_alchemy_shelf),
        ("dye-fabric-loom", (32, 32), build_dye_fabric_loom),
        ("sheikah-guidance-pedestal-mini", (32, 32), build_sheikah_guidance_pedestal_mini),
    ]

    written: list[tuple[str, Path]] = []
    for name, expected_sz, builder in specs:
        im = builder(R)
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{name}.png failed verify_sprite: {rep.errors}")
        if (rep.width, rep.height) != expected_sz:
            raise AssertionError(f"{name}.png size {(rep.width, rep.height)} != {expected_sz}")
        if rep.opaque_pixels >= rep.width * rep.height:
            raise AssertionError(f"{name}.png must have transparent RGBA background")
        written.append((name, out_p))
        print(
            f"PASS | {out_p.name:36s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} #000={rep.pure_black_pixels}"
        )

    qa_p = render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"QA_SHEET | {qa_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

