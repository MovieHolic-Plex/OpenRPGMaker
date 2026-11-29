#!/usr/bin/env python3
"""OGv2 Wizarding World v2 Worker WZ-W4 — Scottish Highland Terrain & Magical Nature.

Generates 8 strict 16px-grid 3/4 top-down pixel-art sprites into
`tiledata/wizarding-ogv2-v2/pieces/`, strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0`, `av=0`, `pure_black=0`):

  1. wz-v2-ter-highland-grass.png   (32x32, 2x2 seamless across quadrants, 100% opaque = 1024 px)
  2. wz-v2-ter-castle-courtyard.png (32x32, 2x2 seamless across quadrants, 100% opaque = 1024 px)
  3. wz-v2-ter-snow-cobble.png      (32x32, 2x2 seamless across quadrants, 100% opaque = 1024 px)
  4. wz-v2-ter-quidditch-turf.png   (32x32, 2x2 seamless across quadrants, 100% opaque = 1024 px)
  5. wz-v2-ter-black-lake.png       (32x32, 2x2 seamless across quadrants, 100% opaque = 1024 px)
  6. wz-v2-nat-whomping-willow.png  (64x64, 4x4 giant knotted willow tree, transparent corners)
  7. wz-v2-nat-forbidden-pine.png   (48x64, 3x4 Highland conifer / fir tree, transparent corners)
  8. wz-v2-nat-pumpkin-patch.png    (48x32, 3x2 Hagrid's giant pumpkin patch, transparent corners)
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def wpx(self, x: int, y: int, c: Color) -> None:
        """Modulo-wrapped pixel write across the whole canvas."""
        self.buf[y % self.h][x % self.w] = c

    def qpx(self, qx: int, qy: int, dx: int, dy: int, c: Color) -> None:
        """Quadrant-local modulo-16 write within a 16x16 quadrant (qx, qy in {0, 16})."""
        self.buf[qy + (dy % 16)][qx + (dx % 16)] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x][3]
        return 0

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def cluster2x2(self, x: int, y: int, c: Color) -> None:
        self.rect(x, y, x + 1, y + 1, c)

    def cluster3x2(self, x: int, y: int, c: Color) -> None:
        self.rect(x, y, x + 2, y + 1, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im


# ==============================================================================
# 1. wz-v2-ter-highland-grass.png (32x32, 2x2 seamless-tileable, 1024 opaque)
# ==============================================================================
def build_highland_grass() -> Canvas:
    c = Canvas(32, 32)
    lawn = R["lawn"]
    fol = R["foliage"]
    moss = R["moss"]
    grn = R["green"]
    mid = R["midori"]
    cream = R["cream"]

    # 1) Strictly 16-periodic lush Scottish Highland emerald/moss base field
    # so all four 16x16 quadrants share identical boundary profiles on x/y seams!
    tau = 2.0 * math.pi
    for y in range(32):
        dy = y % 16
        for x in range(32):
            dx = x % 16
            wave = (
                math.sin(tau * dx / 16.0 + 0.35) * 0.48
                + math.cos(tau * dy / 16.0 - 0.40) * 0.46
                + math.sin(tau * (dx + dy) / 16.0 + 0.20) * 0.32
                + math.cos(tau * (dx - dy) / 16.0 + 0.85) * 0.22
            )
            if wave < -0.68:
                col = fol[2]
            elif wave < -0.22:
                col = lawn[2]
            elif wave < 0.32:
                col = lawn[3]
            elif wave < 0.72:
                col = moss[3] if ((dx + dy) % 5 == 0) else lawn[4]
            else:
                col = lawn[4]
            c.px(x, y, col)

    # 2) Shared seam-bridging grass tufts (modulo-16 identical in all 4 quadrants
    # so cross-variant slicing at 16px boundaries never clips a blade!)
    for qy in (0, 16):
        for qx in (0, 16):
            # Left/right seam bridge around dx=15..0, dy=6..7
            c.qpx(qx, qy, 15, 7, fol[2])
            c.qpx(qx, qy, 0, 7, lawn[2])
            c.qpx(qx, qy, 15, 6, lawn[4])
            c.qpx(qx, qy, 0, 6, lawn[5])
            c.qpx(qx, qy, 0, 5, fol[5])
            # Top/bottom seam bridge around dx=9..10, dy=15..0
            c.qpx(qx, qy, 9, 15, lawn[4])
            c.qpx(qx, qy, 10, 15, lawn[5])
            c.qpx(qx, qy, 9, 0, fol[2])
            c.qpx(qx, qy, 10, 0, lawn[2])

    def draw_tuft(x: int, y: int, moss_tint: bool = False, tall: bool = False) -> None:
        """Crisp 3/4 Highland grass blade fan kept inside quadrant interior."""
        root = moss[1] if moss_tint else fol[2]
        mid_c = moss[3] if moss_tint else grn[2]
        lit_c = moss[4] if moss_tint else lawn[5]
        tip_c = moss[5] if moss_tint else (fol[6] if tall else grn[4])
        c.px(x, y + 1, root)
        c.px(x + 1, y + 1, root)
        c.px(x - 1, y, mid_c)
        c.px(x, y, lit_c)
        c.px(x + 1, y, mid_c)
        c.px(x - 1, y - 1, lit_c)
        c.px(x + 1, y - 1, lawn[4] if not moss_tint else moss[3])
        if tall:
            c.px(x, y - 1, tip_c)

    def draw_clover(x: int, y: int, blossom: bool = False) -> None:
        """Subtle 3-leaf Highland clover cluster with optional tiny white clover bud."""
        c.px(x, y + 1, grn[1])
        c.px(x - 1, y, grn[3])
        c.px(x + 1, y, grn[3])
        c.px(x, y, grn[2])
        c.px(x, y - 1, grn[4])
        c.px(x - 1, y - 1, grn[4])
        if blossom:
            c.px(x + 1, y - 1, cream[5])
            c.px(x + 2, y, mid[6])

    # 3) Quadrant-varied interior Highland grass blades, moss cushions & clover (dx,dy in 2..13)
    # Q(0,0)
    c.cluster3x2(3, 3, moss[3])
    c.px(4, 3, moss[4])
    draw_tuft(5, 4, moss_tint=True, tall=True)
    draw_tuft(11, 5, moss_tint=False, tall=False)
    draw_clover(7, 10, blossom=True)
    draw_tuft(12, 11, moss_tint=True, tall=False)

    # Q(16,0)
    c.cluster3x2(20, 10, moss[3])
    c.px(21, 10, moss[4])
    draw_tuft(20, 4, moss_tint=False, tall=True)
    draw_clover(27, 4, blossom=False)
    draw_tuft(22, 11, moss_tint=True, tall=True)
    draw_tuft(28, 10, moss_tint=False, tall=False)

    # Q(0,16)
    draw_clover(4, 20, blossom=False)
    draw_tuft(10, 19, moss_tint=True, tall=True)
    c.cluster3x2(8, 25, moss[3])
    c.px(9, 25, moss[4])
    draw_tuft(4, 27, moss_tint=False, tall=True)
    draw_clover(12, 26, blossom=True)

    # Q(16,16)
    draw_tuft(19, 20, moss_tint=True, tall=False)
    c.cluster3x2(25, 19, moss[3])
    c.px(26, 19, moss[4])
    draw_tuft(27, 21, moss_tint=False, tall=True)
    draw_clover(21, 26, blossom=True)
    draw_tuft(27, 27, moss_tint=True, tall=False)

    return c


# ==============================================================================
# 2. wz-v2-ter-castle-courtyard.png (32x32, 2x2 seamless-tileable, 1024 opaque)
# ==============================================================================
def build_castle_courtyard() -> Canvas:
    c = Canvas(32, 32)
    stone = R["stone"]
    conc = R["concrete"]
    pav = R["pavement"]
    flg = R["flagstone"]
    cream = R["cream"]
    kaw = R["kawara"]
    moss = R["moss"]

    # Every 16x16 quadrant uses two 8px ashlar courses:
    #   Course A (dy=0..7): vertical mortar at dx=7 and dx=15 (two 7px dressed slabs: 0..6, 8..14).
    #   Course B (dy=8..15): staggered running bond! Vertical mortar at dx=3 and dx=11.
    #     Notice slab (dx=12..15 -> dx=0..2) wraps across x=16/32 boundaries; keeping its edge
    #     profile matched in all 4 quadrants makes ANY 16x16 slice tile seamlessly with ANY other!

    def slab_colors(tone: str) -> tuple[Color, Color, Color, Color, Color]:
        """Returns (hi_top, hi_left, face_main, face_cloud, sh_edge)."""
        if tone == "limestone_warm":
            return (cream[5], stone[6], stone[5], cream[3], stone[3])
        if tone == "limestone_mid":
            return (stone[6], conc[5], conc[4], stone[4], stone[3])
        if tone == "limestone_aged":
            return (conc[5], flg[5], flg[4], stone[4], flg[2])
        # "pale_slate"
        return (kaw[6], pav[5], pav[4], kaw[5], pav[2])

    quad_tones = {
        (0, 0): ("limestone_warm", "pale_slate", "limestone_aged"),
        (16, 0): ("pale_slate", "limestone_mid", "limestone_warm"),
        (0, 16): ("limestone_aged", "limestone_warm", "pale_slate"),
        (16, 16): ("limestone_mid", "pale_slate", "limestone_aged"),
    }

    for qy in (0, 16):
        for qx in (0, 16):
            t_a0, t_a1, t_b_mid = quad_tones[(qx, qy)]

            # --- Course A (dy = 0..7): slabs [0..6] and [8..14], mortar at dx=7, 15 and dy=7 ---
            for s_start, s_end, tone in [(0, 6, t_a0), (8, 14, t_a1)]:
                hi_t, hi_l, main_c, cloud_c, sh_c = slab_colors(tone)
                sw = s_end - s_start + 1
                for dy in range(7):
                    for sdx in range(sw):
                        dx = s_start + sdx
                        if dy == 0 and sdx == 0:
                            col = cream[6] if "limestone" in tone else kaw[7]
                        elif dy == 0:
                            col = hi_t if sdx < sw - 1 else main_c
                        elif sdx == 0:
                            col = hi_l if dy < 5 else main_c
                        elif dy == 6 or sdx == sw - 1:
                            col = sh_c
                        else:
                            col = cloud_c if (sdx + dy * 2) <= 5 else main_c
                        c.px(qx + dx, qy + dy, col)

            # Course A mortar lines (dx=7, dx=15, dy=7)
            for dy in range(7):
                c.px(qx + 7, qy + dy, stone[1] if dy > 0 else stone[2])
                c.px(qx + 15, qy + dy, pav[1] if dy > 0 else stone[2])
            for dx in range(16):
                c.px(qx + dx, qy + 7, stone[1] if dx not in (7, 15) else stone[0])

            # --- Course B (dy = 8..15): interior slab [4..10], shared wrap slab [12..15 + 0..2] ---
            # 1) Interior slab dx=4..10
            hi_t, hi_l, main_c, cloud_c, sh_c = slab_colors(t_b_mid)
            for rdy in range(7):
                dy = 8 + rdy
                for sdx in range(7):
                    dx = 4 + sdx
                    if rdy == 0 and sdx == 0:
                        col = cream[6] if "limestone" in t_b_mid else kaw[7]
                    elif rdy == 0:
                        col = hi_t if sdx < 6 else main_c
                    elif sdx == 0:
                        col = hi_l if rdy < 5 else main_c
                    elif rdy == 6 or sdx == 6:
                        col = sh_c
                    else:
                        col = cloud_c if (sdx + rdy * 2) <= 5 else main_c
                    c.px(qx + dx, qy + dy, col)

            # 2) Wrap-around limestone slab (sdx=0..6 mapped to dx=(12+sdx)%16)
            whi_t, whi_l, wmain_c, wcloud_c, wsh_c = slab_colors("limestone_mid")
            for rdy in range(7):
                dy = 8 + rdy
                for sdx in range(7):
                    dx = (12 + sdx) % 16
                    if rdy == 0 and sdx == 0:
                        col = cream[5]
                    elif rdy == 0:
                        col = whi_t if sdx < 6 else wmain_c
                    elif sdx == 0:
                        col = whi_l if rdy < 5 else wmain_c
                    elif rdy == 6 or sdx == 6:
                        col = wsh_c
                    else:
                        col = wcloud_c if (sdx + rdy) <= 4 else wmain_c
                    c.px(qx + dx, qy + dy, col)

            # Course B mortar lines (dx=3, dx=11, dy=15)
            for rdy in range(7):
                dy = 8 + rdy
                c.px(qx + 3, qy + dy, stone[1] if rdy > 0 else stone[2])
                c.px(qx + 11, qy + dy, pav[1] if rdy > 0 else stone[2])
            for dx in range(16):
                c.px(qx + dx, qy + 15, stone[1] if dx not in (3, 11) else stone[0])

    # Subtle Hogwarts weathered stone cracks & chisel marks inside quadrants
    for cx, cy, col in [
        (3, 2, stone[3]), (4, 3, stone[3]), (4, 2, cream[5]),
        (26, 3, stone[3]), (27, 4, conc[3]), (27, 3, cream[5]),
        (9, 27, pav[2]), (10, 28, pav[2]), (10, 27, kaw[6]),
        (22, 19, stone[3]), (23, 20, flg[2]),
    ]:
        c.px(cx, cy, col)

    # Tiny moss flecks nestled in interior mortar T-junctions (away from outer 16px seams)
    for mx, my in [(7, 7), (27, 7), (19, 15), (11, 23), (23, 23), (3, 30)]:
        c.px(mx, my, moss[2])
        if mx + 1 < 32 and (mx + 1) % 16 != 0:
            c.px(mx + 1, my, moss[3])
        if my - 1 >= 0 and (my - 1) % 16 != 15:
            c.px(mx, my - 1, moss[4])
        if mx - 1 >= 0 and (mx - 1) % 16 != 0:
            c.px(mx - 1, my, moss[1])

    return c


# ==============================================================================
# 3. wz-v2-ter-snow-cobble.png (32x32, 2x2 seamless-tileable, 1024 opaque)
# ==============================================================================
def build_snow_cobble() -> Canvas:
    c = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    kaw = R["kawara"]
    tile = R["tile"]
    steel = R["steel"]

    # 1) Fill 32x32 mortar bed with 16-periodic Hogsmeade frost-white & pale-blue snow drifts
    tau = 2.0 * math.pi
    for y in range(32):
        dy = y % 16
        for x in range(32):
            dx = x % 16
            drift = (
                math.sin(tau * dx / 16.0 + 0.5) * 0.5
                + math.cos(tau * dy / 16.0 - 0.3) * 0.5
            )
            if drift > 0.38:
                col = wh[6]
            elif drift > -0.20:
                col = cw[5]
            elif drift > -0.62:
                col = cw[4]
            else:
                col = tile[6]
            c.px(x, y, col)

    def draw_cobble_q(qx: int, qy: int, dx0: int, dy0: int, w: int, h: int, variant: int) -> None:
        """Draws a rounded blue-grey cobblestone inside quadrant (qx,qy) wrapping dx mod 16."""
        if variant == 0:
            c_top, c_mid, c_sh, c_rim = kaw[5], kaw[4], kaw[2], kaw[1]
        elif variant == 1:
            c_top, c_mid, c_sh, c_rim = tile[5], tile[3], tile[2], tile[1]
        else:
            c_top, c_mid, c_sh, c_rim = steel[5], kaw[3], steel[2], kaw[1]

        for rdy in range(h):
            for rdx in range(w):
                # Leave the 4 extreme corners untouched so snow rounds each cobble naturally!
                if rdy in (0, h - 1) and rdx in (0, w - 1):
                    continue
                if rdy == 0:
                    col = cw[5] if rdx == 1 else c_top
                elif rdy == h - 1:
                    col = c_rim if rdx >= w // 2 else c_sh
                elif rdx == 0:
                    col = c_top
                elif rdx == w - 1:
                    col = c_sh
                else:
                    col = c_top if (rdx == 1 and rdy == 1) else c_mid
                c.qpx(qx, qy, dx0 + rdx, dy0 + rdy, col)

    # 2) 4 staggered rows of rounded cobbles per 16x16 quadrant:
    #    Row 0 (dy=0..2), Row 1 (dy=4..6, wraps dx=13..2!), Row 2 (dy=8..10), Row 3 (dy=12..14, wraps dx=13..2!)
    #    Note: wrapped cobbles use identical variant on the seam so ANY 16x16 slice matches seamlessly!
    for qy in (0, 16):
        for qx in (0, 16):
            q_seed = (qx // 16) + 2 * (qy // 16)
            # Row 0 (interior dx=1..6 and dx=9..14)
            draw_cobble_q(qx, qy, 1, 0, 6, 3, (q_seed + 0) % 3)
            draw_cobble_q(qx, qy, 9, 0, 6, 3, (q_seed + 1) % 3)
            # Row 1 (wrapped seam cobble dx=13..18 -> 13,14,15,0,1,2 in variant 0; interior dx=5..10)
            draw_cobble_q(qx, qy, 13, 4, 6, 3, 0)
            draw_cobble_q(qx, qy, 5, 4, 6, 3, (q_seed + 2) % 3)
            # Row 2 (interior dx=1..6 and dx=9..14)
            draw_cobble_q(qx, qy, 1, 8, 6, 3, (q_seed + 1) % 3)
            draw_cobble_q(qx, qy, 9, 8, 6, 3, (q_seed + 2) % 3)
            # Row 3 (wrapped seam cobble dx=13..18 in variant 1; interior dx=5..10)
            draw_cobble_q(qx, qy, 13, 12, 6, 3, 1)
            draw_cobble_q(qx, qy, 5, 12, 6, 3, (q_seed + 0) % 3)

    # 3) Cozy soft snow-drift caps dusting select interior cobble shoulders (away from 16px seams)
    snow_patches = [
        # Q(0,0)
        (2, 0, wh[6]), (3, 0, wh[6]), (2, 1, cw[5]),
        (7, 5, wh[6]), (8, 4, wh[6]), (10, 8, wh[6]), (11, 8, cw[5]),
        # Q(16,0)
        (26, 0, wh[6]), (27, 0, cw[5]),
        (21, 4, wh[6]), (22, 4, wh[6]), (22, 5, cw[5]),
        (18, 8, wh[6]), (23, 12, wh[6]),
        # Q(0,16)
        (10, 16, wh[6]), (11, 16, wh[6]), (10, 17, cw[5]),
        (6, 20, wh[6]), (3, 24, wh[6]), (4, 24, cw[5]),
        (7, 28, wh[6]), (8, 28, cw[5]),
        # Q(16,16)
        (18, 16, wh[6]), (19, 16, cw[5]),
        (26, 24, wh[6]), (27, 24, wh[6]), (27, 25, cw[5]),
        (22, 28, wh[6]), (23, 28, cw[5]),
    ]
    for sx, sy, scol in snow_patches:
        c.px(sx, sy, scol)

    return c


# ==============================================================================
# 4. wz-v2-ter-quidditch-turf.png (32x32, 2x2 seamless-tileable, 1024 opaque)
# ==============================================================================
def build_quidditch_turf() -> Canvas:
    c = Canvas(32, 32)
    lawn = R["lawn"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    wh = R["white"]
    cream = R["cream"]

    # 1) Crisp manicured Quidditch pitch mower-rolled emerald turf (16-periodic across all quadrants!)
    #    Two velvety 8px groundskeepers' mower bands per 16px with organic 1px blade interdigitation
    #    so sliced 16x16 variants tile cleanly in any order without artificial flat bars.
    serration = [0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0]
    for y in range(32):
        dy = y % 16
        for x in range(32):
            dx = x % 16
            s = serration[dx]
            in_light_band = (1 <= dy <= 6) or (dy == 0 and s == 1) or (dy == 7 and s == 0)
            fine = ((dx * 3 + dy * 5) % 7 == 0)
            shade_fleck = ((dx * 5 + dy * 3) % 11 == 0)
            if in_light_band:
                if fine:
                    col = fol[5]
                elif shade_fleck:
                    col = grn[3]
                else:
                    col = lawn[5] if (dx + dy) % 3 == 0 else lawn[4]
            else:
                if fine:
                    col = lawn[4]
                elif shade_fleck:
                    col = grn[2]
                else:
                    col = grn[3] if (dx + dy) % 3 == 0 else lawn[3]
            c.px(x, y, col)

    # 2) Neat short clipped turf-blade pairs inside quadrants (dx,dy in 2..13)
    clipped_tufts = [
        (4, 3, lawn[5], fol[6]), (11, 4, lawn[5], grn[4]),
        (6, 11, lawn[4], grn[3]), (12, 12, lawn[4], lawn[5]),
        (19, 2, lawn[5], fol[6]), (27, 5, lawn[5], grn[4]),
        (21, 10, lawn[4], grn[3]), (28, 13, lawn[4], lawn[5]),
        (3, 19, lawn[5], grn[4]), (10, 21, lawn[5], fol[6]),
        (5, 27, lawn[4], lawn[5]), (13, 26, lawn[4], grn[3]),
        (20, 18, lawn[5], fol[6]), (26, 20, lawn[5], grn[4]),
        (19, 26, lawn[4], grn[3]), (27, 28, lawn[4], lawn[5]),
    ]
    for tx, ty, c_base, c_tip in clipped_tufts:
        c.px(tx, ty, c_base)
        c.px(tx, ty - 1, c_tip)

    # 3) Subtle chalk-white Quidditch pitch lime-dust flecks nestled on clipped grass blades
    chalk_flecks = [
        (8, 5, cream[6]), (9, 5, mid[7]), (8, 6, grn[4]),
        (24, 11, mid[7]), (25, 11, mid[6]),
        (7, 25, mid[7]), (8, 25, cream[5]),
        (23, 21, wh[5]), (24, 21, mid[7]), (23, 22, grn[4]),
    ]
    for fx, fy, fcol in chalk_flecks:
        c.px(fx, fy, fcol)

    return c


# ==============================================================================
# 5. wz-v2-ter-black-lake.png (32x32, 2x2 seamless-tileable, 1024 opaque)
# ==============================================================================
def build_black_lake() -> Canvas:
    c = Canvas(32, 32)
    glass = R["glass"]
    navy = R["navy"]
    teal = R["teal"]
    blue = R["blue"]

    # 1) Strictly 16-periodic deep Scottish loch sapphire & dark-teal undulating water surface
    tau = 2.0 * math.pi
    for y in range(32):
        dy = y % 16
        for x in range(32):
            dx = x % 16
            swell = (
                math.sin(tau * dy / 16.0 + 0.30) * 0.52
                + math.sin(tau * (dx + 2 * dy) / 16.0 - 0.45) * 0.34
                + math.cos(tau * (dx - dy) / 16.0 + 0.25) * 0.22
            )
            if swell < -0.58:
                col = navy[0]
            elif swell < -0.20:
                col = glass[0]
            elif swell < 0.18:
                col = teal[0] if (dx + dy) % 3 == 0 else glass[1]
            elif swell < 0.56:
                col = blue[1] if (dx % 4 == 0) else glass[1]
            else:
                col = teal[1] if (dy % 3 == 0) else glass[2]
            c.px(x, y, col)

    # 2) Shared seam-bridging subtle water swells (modulo-16 identical in all 4 quadrants)
    for qy in (0, 16):
        for qx in (0, 16):
            for sdx, sdy, scol in [
                (14, 11, glass[2]), (15, 11, glass[3]), (0, 11, glass[3]), (1, 11, glass[2]),
                (15, 12, navy[0]), (0, 12, glass[0]),
                (6, 15, glass[2]), (7, 15, teal[1]), (6, 0, glass[0]), (7, 0, navy[0]),
            ]:
                c.qpx(qx, qy, sdx, sdy, scol)

    def draw_moon_ripple(x: int, y: int, span: int, bright: bool = True) -> None:
        """Gentle horizontal curved moonlight specular ripple with deep loch trough below."""
        for i in range(span):
            arch = -1 if (span >= 4 and 1 <= i <= span - 2) else 0
            ry = y + arch
            if bright and i == span // 2:
                col = glass[5]
            elif bright and 1 <= i <= span - 2:
                col = glass[4]
            else:
                col = glass[3] if bright else teal[2]
            c.px(x + i, ry, col)
            c.px(x + i, ry + 1, navy[0] if (i == span // 2) else glass[0])

    # 3) Quadrant-varied interior moonlight ripples (ZERO flowers or lilypads — pure open lake!)
    # Q(0,0)
    draw_moon_ripple(3, 4, 5, bright=True)
    draw_moon_ripple(9, 9, 4, bright=False)
    c.px(5, 3, glass[6])  # tiny crisp moonlit pinpoint on main crest

    # Q(16,0)
    draw_moon_ripple(21, 5, 4, bright=False)
    draw_moon_ripple(19, 10, 5, bright=True)
    c.px(21, 9, glass[6])

    # Q(0,16)
    draw_moon_ripple(8, 20, 5, bright=True)
    draw_moon_ripple(3, 26, 4, bright=False)
    c.px(10, 19, glass[6])

    # Q(16,16)
    draw_moon_ripple(19, 20, 4, bright=False)
    draw_moon_ripple(23, 25, 5, bright=True)
    c.px(25, 24, glass[6])

    return c


# ==============================================================================
# 6. wz-v2-nat-whomping-willow.png (64x64, 4x4, transparent corners)
# ==============================================================================
def _draw_bark_limb(
    c: Canvas,
    pts: list[tuple[float, float, float]],
    steps: int = 48,
) -> None:
    """Sculpts a gnarled twisted darkwood/wood limb with top-left ridge lighting & bark furrows."""
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    for i in range(steps + 1):
        u = i / steps * (len(pts) - 1)
        idx = min(len(pts) - 2, int(math.floor(u)))
        f = u - idx
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        cx = x0 + (x1 - x0) * f
        cy = y0 + (y1 - y0) * f
        rad = r0 + (r1 - r0) * f
        ix0 = int(math.floor(cx - rad - 0.5))
        ix1 = int(math.ceil(cx + rad + 0.5))
        iy0 = int(math.floor(cy - rad * 0.9 - 0.5))
        iy1 = int(math.ceil(cy + rad * 0.9 + 0.5))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / max(0.75, rad)
                dy = (y - cy) / max(0.75, rad * 0.9)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    furrow = ((x + y * 2) % 5 == 0) and abs(dx) < 0.62
                    if d2 >= 0.72 and (dx > 0.22 or dy > 0.28):
                        col = dw[0]
                    elif d2 >= 0.78:
                        col = dw[1]
                    elif dx < -0.32 and dy < 0.20:
                        col = ced[3] if not furrow else wd[3]
                    elif dx < 0.15 and dy < 0.25:
                        col = wd[4] if not furrow else dw[3]
                    elif furrow:
                        col = dw[1]
                    else:
                        col = dw[4] if dx < 0.45 else dw[2]
                    c.px(x, y, col)


def _draw_willow_cluster(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    sun_bias: int = 0,
    autumn_touch: bool = True,
) -> None:
    """Draws a layered 3/4 autumn-olive & Highland forest willow foliage cluster with drooping locks."""
    moss = R["moss"]
    fol = R["foliage"]
    straw = R["straw"]
    org = R["orange"]
    ink = R["ink"]

    for y in range(cy - ry - 1, cy + ry + 3):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            ang = math.atan2(ny, nx)
            # Scalloped willow crown + drooping lower curtain locks
            droop = 0.16 * abs(math.sin((x - cx) * 0.85)) if ny > 0.15 else 0.0
            scallop = 0.09 * math.cos(ang * 6.0) + droop
            d2 = nx * nx + ny * ny
            if d2 <= (1.0 + scallop) ** 2:
                illum = -0.52 * nx - 0.62 * ny + 0.14 * sun_bias
                if d2 > 0.84 and (nx > 0.20 or ny > 0.32):
                    col = fol[0] if (x + y) % 3 != 0 else ink[0]
                elif illum < -0.30:
                    col = moss[0] if (x + y) % 2 == 0 else fol[1]
                elif illum < -0.02:
                    col = fol[2] if (x % 3 == 0) else moss[1]
                elif illum < 0.26:
                    col = moss[2] if (x + y) % 3 != 0 else fol[3]
                elif illum < 0.52:
                    col = moss[3]
                else:
                    col = moss[4] if sun_bias >= 1 else straw[3]
                c.px(x, y, col)

    # Painterly 2-3px sunlit olive & golden-autumn leaf clusters on upper-left crown
    tufts = [
        (-rx // 2, -ry // 2, 2),
        (-rx // 5, -ry // 2, 2),
        (rx // 4, -ry // 3, 1),
        (-rx // 2, 0, 1),
        (0, 0, 1),
        (rx // 3, ry // 4, 0),
    ]
    for dx, dy, tier in tufts:
        tx, ty = cx + dx, cy + dy
        if tier + sun_bias >= 2:
            c.cluster3x2(tx, ty, moss[4])
            c.px(tx, ty, moss[5] if not autumn_touch else straw[4])
            if autumn_touch:
                c.px(tx + 2, ty + 1, org[3])
        elif tier + sun_bias == 1:
            c.cluster2x2(tx, ty, moss[3])
            c.px(tx, ty, straw[3] if autumn_touch else moss[4])
        else:
            c.cluster2x2(tx, ty, moss[2])
            c.px(tx + 1, ty + 1, fol[1])


def build_whomping_willow() -> Canvas:
    c = Canvas(64, 64)
    asp = R["asphalt"]
    ink = R["ink"]
    soil = R["soil"]
    moss = R["moss"]
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    straw = R["straw"]
    org = R["orange"]

    # 1) Grounded root contact shadow & mossy Highland earth mound (y=49..62, x=9..55)
    c.ellipse_fill(32.5, 56.5, 22.0, 5.2, asp[0])
    c.ellipse_fill(32.0, 56.0, 18.5, 4.2, ink[0])
    c.ellipse_fill(31.5, 54.2, 13.5, 3.2, soil[1])
    c.ellipse_fill(31.0, 53.6, 10.5, 2.4, moss[1])
    c.cluster3x2(21, 54, moss[2])
    c.cluster3x2(38, 54, moss[2])
    # Scattered fallen autumn willow leaves on root turf
    for lx, ly, lcol in [
        (14, 56, straw[3]), (15, 56, org[3]),
        (23, 58, org[3]), (24, 58, straw[4]),
        (39, 58, straw[3]), (40, 58, moss[4]),
        (46, 55, org[3]), (47, 56, straw[3]),
    ]:
        c.px(lx, ly, lcol)

    # 2) Deep background foliage clusters (behind upper gnarled limbs for 3/4 volume)
    _draw_willow_cluster(c, 18, 20, 11, 7, sun_bias=0, autumn_touch=False)
    _draw_willow_cluster(c, 45, 21, 11, 7, sun_bias=-1, autumn_touch=False)
    _draw_willow_cluster(c, 32, 12, 14, 8, sun_bias=0, autumn_touch=True)

    # 3) Massive Gnarled Trunk, Clawed Roots & Pollarded Crown Knuckle
    # Sprawling gnarled surface roots
    _draw_bark_limb(c, [(26.5, 49.5, 3.2), (19.5, 53.5, 2.2), (13.5, 56.5, 1.3)], steps=32)
    _draw_bark_limb(c, [(29.5, 51.0, 2.8), (25.5, 56.0, 2.0), (22.5, 59.0, 1.2)], steps=28)
    _draw_bark_limb(c, [(34.5, 51.0, 2.8), (38.5, 56.0, 2.0), (41.5, 59.0, 1.2)], steps=28)
    _draw_bark_limb(c, [(37.0, 49.5, 3.2), (44.0, 53.0, 2.2), (50.0, 56.0, 1.3)], steps=32)

    # Heavy S-twisted muscular trunk rising to swollen pollarded crown
    _draw_bark_limb(
        c,
        [
            (32.0, 51.5, 6.4),
            (29.0, 44.5, 5.8),
            (28.5, 37.5, 5.4),
            (31.5, 31.0, 5.8),
            (32.0, 26.5, 6.6),
        ],
        steps=56,
    )

    # Prominent Dark Hollow Knot / Secret Root-Tunnel Crevice at trunk base (x=29..35, y=45..52)
    c.ellipse_fill(32.0, 48.8, 3.4, 3.8, dw[1])
    c.ellipse_fill(32.2, 49.2, 2.4, 2.9, ink[0])
    c.ellipse_fill(32.2, 49.6, 1.7, 2.2, dw[0])
    # Gnarled wooden brow arch around the hollow knot
    c.line(29, 46, 32, 45, wd[4])
    c.line(32, 45, 35, 46, dw[4])
    c.line(28, 47, 28, 51, ced[3])
    c.line(36, 47, 36, 51, dw[1])

    # Upper bark scar/burl eye on the pollarded knuckle (x=30..33, y=33..35)
    c.cluster3x2(30, 33, wd[4])
    c.cluster2x2(31, 34, dw[0])

    # 4) Dynamic Sweeping Club-Like Branches (narrower elbows flaring into heavy bulbous clubs!)
    # Upper & mid boughs into canopy
    _draw_bark_limb(c, [(29.0, 25.5, 3.0), (21.0, 18.0, 2.1), (15.0, 12.5, 2.8)], steps=32)
    _draw_bark_limb(c, [(35.0, 25.5, 3.0), (43.0, 18.0, 2.1), (49.0, 13.0, 2.8)], steps=32)
    _draw_bark_limb(c, [(32.0, 24.0, 3.0), (31.5, 14.5, 2.2), (32.0, 9.5, 2.6)], steps=28)

    # Foreground Whipping Club Arms (left & right menacing clubbed knuckles!)
    _draw_bark_limb(
        c,
        [
            (28.0, 29.5, 3.2),
            (19.5, 28.5, 2.2),
            (11.5, 31.5, 1.9),
            (6.5, 34.0, 3.3),
        ],
        steps=40,
    )
    _draw_bark_limb(
        c,
        [
            (36.0, 29.5, 3.2),
            (45.0, 28.0, 2.2),
            (52.5, 30.5, 1.9),
            (57.5, 33.0, 3.3),
        ],
        steps=40,
    )
    # Secondary mid-whipping clubbed limbs
    _draw_bark_limb(c, [(27.5, 27.0, 2.5), (16.5, 22.5, 1.7), (9.0, 22.0, 2.7)], steps=32)
    _draw_bark_limb(c, [(36.5, 27.0, 2.5), (47.5, 22.5, 1.7), (55.0, 21.5, 2.7)], steps=32)

    # Knotted wooden spikes/knobs on the foreground club fists
    for kx, ky, kcol in [
        (4, 32, ced[4]), (5, 31, wd[5]), (7, 30, wd[4]), (4, 36, dw[3]),
        (58, 30, wd[5]), (59, 31, wd[4]), (60, 33, dw[3]), (56, 36, dw[2]),
        (7, 20, ced[4]), (8, 19, wd[5]), (56, 19, wd[4]), (57, 20, dw[3]),
    ]:
        c.px(kx, ky, kcol)

    # 5) Foreground Layered Autumn-Olive & Forest Willow Canopy Clusters
    #    Positioned so the twisted trunk, hollow knot & lower clubbed arms read unmistakably!
    _draw_willow_cluster(c, 15, 14, 10, 6, sun_bias=1, autumn_touch=True)
    _draw_willow_cluster(c, 48, 15, 10, 6, sun_bias=0, autumn_touch=True)
    _draw_willow_cluster(c, 24, 21, 9, 5, sun_bias=1, autumn_touch=False)
    _draw_willow_cluster(c, 40, 21, 9, 5, sun_bias=0, autumn_touch=False)
    _draw_willow_cluster(c, 31, 9, 13, 6, sun_bias=2, autumn_touch=True)
    _draw_willow_cluster(c, 32, 17, 10, 5, sun_bias=1, autumn_touch=True)

    return c


# ==============================================================================
# 7. wz-v2-nat-forbidden-pine.png (48x64, 3x4, transparent corners)
# ==============================================================================
def _draw_conifer_tier(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    n_lobes: int,
) -> None:
    """Draws a heavy drooping 3/4 Highland spruce/fir bough tier with top-left sunlight."""
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    teal = R["teal"]
    ink = R["ink"]

    # 1) Deep shadowed spruce under-skirt (drooping serrated bough silhouette)
    for y in range(cy - ry, cy + ry + 4):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            # Conical taper above cy, drooping fan skirt below cy
            local_ry = ry * (0.85 if y < cy else 1.25)
            ny = (y - cy) / max(1.0, float(local_ry))
            lobe_wave = 0.18 * math.cos(nx * math.pi * n_lobes) if y >= cy - 1 else 0.0
            if nx * nx + (ny - lobe_wave * 0.45) ** 2 <= 1.02:
                if ny > 0.62 or nx > 0.72:
                    col = ink[0] if (x + y) % 3 == 0 else fol[0]
                elif nx > 0.28:
                    col = teal[0] if (x + y) % 2 == 0 else mid[0]
                else:
                    col = grn[0] if (y % 2 == 0) else fol[1]
                c.px(x, y, col)

    # 2) Sculpted radiating 3/4 fir needle bough lobes (sunlit upper-left, misty spruce right)
    for i in range(n_lobes):
        frac = (i / max(1, n_lobes - 1)) * 2.0 - 1.0  # -1.0 (left) .. +1.0 (right)
        lx = int(round(cx + frac * (rx - 2.2)))
        ly = int(round(cy + 0.8 + (1.0 - abs(frac) * 0.35) * (ry * 0.35)))
        lobe_rx = max(2.4, rx / max(2.2, n_lobes * 0.68))
        lobe_ry = max(2.0, ry * 0.62)

        if frac < -0.20:
            c_dark, c_mid, c_lit, c_hi = fol[1], grn[2], fol[4], fol[5]
        elif frac < 0.25:
            c_dark, c_mid, c_lit, c_hi = grn[1], mid[2], grn[3], mid[4]
        else:
            c_dark, c_mid, c_lit, c_hi = teal[0], teal[1], mid[2], mid[3]

        c.ellipse_fill(lx, ly, lobe_rx, lobe_ry, c_dark)
        c.ellipse_fill(lx - 0.5, ly - 0.7, lobe_rx * 0.78, lobe_ry * 0.75, c_mid)
        c.cluster3x2(lx - 1, ly - 2, c_lit)
        if frac <= 0.35:
            c.cluster2x2(lx - 2, ly - 2, c_hi)
        # Drooping needle tips at bottom of lobe
        c.px(lx - 1, int(round(ly + lobe_ry)), c_dark)
        c.px(lx + 1, int(round(ly + lobe_ry)), fol[0] if frac < 0 else teal[0])


def build_forbidden_pine() -> Canvas:
    c = Canvas(48, 64)
    asp = R["asphalt"]
    ink = R["ink"]
    soil = R["soil"]
    moss = R["moss"]
    stone = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    teal = R["teal"]
    dw = R["darkwood"]
    wd = R["wood"]

    # 1) Ground shadow & mossy Forbidden Forest root mound (y=50..62, x=8..40)
    c.ellipse_fill(25.0, 58.2, 15.0, 3.8, asp[0])
    c.ellipse_fill(24.5, 57.6, 12.2, 2.9, ink[0])
    c.ellipse_fill(24.0, 56.0, 9.5, 2.5, soil[1])
    c.ellipse_fill(23.5, 55.4, 7.6, 1.9, moss[1])

    # Small mossy Highland boulder tucked beside left root
    c.ellipse_fill(14.5, 56.5, 3.2, 2.0, stone[1])
    c.cluster3x2(13, 55, stone[4])
    c.px(13, 55, stone[5])
    c.cluster2x2(15, 55, moss[3])

    # 2) Rugged Furrowed Conifer Trunk & Mossy Buttress Roots (x=16..31, y=41..58)
    _draw_bark_limb(c, [(22.0, 49.5, 2.5), (18.0, 54.5, 1.8), (15.5, 57.5, 1.1)], steps=24)
    _draw_bark_limb(c, [(24.0, 50.0, 2.4), (24.0, 56.0, 1.7), (24.0, 58.5, 1.1)], steps=20)
    _draw_bark_limb(c, [(26.0, 49.5, 2.5), (30.0, 54.5, 1.8), (32.5, 57.5, 1.1)], steps=24)
    _draw_bark_limb(c, [(24.0, 51.0, 3.6), (24.0, 42.0, 3.1), (24.0, 16.0, 1.8)], steps=44)

    # Lush Highland forest moss creeping up the left root flare
    c.cluster3x2(19, 53, moss[2])
    c.cluster2x2(20, 52, moss[4])
    c.px(20, 51, moss[5])
    c.cluster2x2(26, 55, moss[2])

    # 3) 5 Overlapping Conical 3/4 Spruce/Fir Bough Tiers (bottom-up!)
    _draw_conifer_tier(c, 24, 44, rx=19, ry=5, n_lobes=6)
    _draw_conifer_tier(c, 24, 35, rx=16, ry=5, n_lobes=5)
    # Subtle dark redwood trunk glimpse in central shadow pocket
    c.rect(23, 30, 24, 32, dw[1])
    c.px(23, 31, wd[3])

    _draw_conifer_tier(c, 24, 26, rx=13, ry=4, n_lobes=5)
    c.rect(23, 21, 24, 23, dw[1])
    c.px(23, 22, wd[3])

    _draw_conifer_tier(c, 24, 18, rx=10, ry=4, n_lobes=4)
    _draw_conifer_tier(c, 24, 11, rx=7, ry=3, n_lobes=3)

    # 4) Pointed Highland Fir Spire Leader (y=2..9, x=20..28)
    spire_rows = [
        (2, 24, 24),
        (3, 23, 24),
        (4, 23, 25),
        (5, 22, 26),
        (6, 21, 27),
        (7, 20, 28),
        (8, 19, 29),
    ]
    for y, x0, x1 in spire_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = fol[5] if y <= 5 else fol[4]
            elif x <= 24:
                col = grn[3] if y % 2 == 0 else fol[3]
            elif x == x1:
                col = fol[0]
            else:
                col = teal[1] if x < x1 - 1 else teal[0]
            c.px(x, y, col)

    # Crisp sunlit spruce-needle tuft accents on left bough shoulders
    for sx, sy in [(8, 42), (11, 33), (14, 24), (17, 16), (20, 10)]:
        c.px(sx, sy, fol[5])
        c.px(sx + 1, sy, mid[4])

    return c


# ==============================================================================
# 8. wz-v2-nat-pumpkin-patch.png (48x32, 3x2, transparent corners)
# ==============================================================================
def _draw_fieldstone(c: Canvas, cx: int, cy: int, rx: float, ry: float, warm: bool = True) -> None:
    """Draws a rounded 3/4 Scottish dry-stone border cobble with top-left bevel & shadow."""
    stone = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    ink = R["ink"]

    c_hi = stone[6] if warm else kaw[6]
    c_mid = stone[4] if warm else kaw[4]
    c_sh = flg[2] if warm else kaw[2]
    c_rim = stone[0] if warm else ink[0]

    x0, x1 = int(math.floor(cx - rx)), int(math.ceil(cx + rx))
    y0, y1 = int(math.floor(cy - ry)), int(math.ceil(cy + ry))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(0.8, rx)
            ny = (y - cy) / max(0.8, ry)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.74 and (ny > 0.20 or nx > 0.30):
                    col = c_rim
                elif ny < -0.32 and nx < 0.25:
                    col = c_hi
                elif nx < 0.15 and ny < 0.25:
                    col = c_mid
                else:
                    col = c_sh
                c.px(x, y, col)


def _draw_ribbed_pumpkin(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    stem_lean: int = 1,
) -> None:
    """Draws a plump 3/4 oversized magical ribbed orange pumpkin with top dimple & curly stem."""
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    roof = R["rooftile"]
    soil = R["soil"]
    ink = R["ink"]
    moss = R["moss"]
    wd = R["wood"]

    # 1) Grounded contact shadow on garden loam
    c.ellipse_fill(cx + 1.2, cy + ry * 0.78, rx * 0.92, ry * 0.45, soil[0])
    c.ellipse_fill(cx + 0.8, cy + ry * 0.72, rx * 0.76, ry * 0.35, ink[0])

    # 2) Plump multi-lobed 3/4 pumpkin body with 5 sculpted vertical curved ribs!
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            # Subtle 5-lobe top/bottom scalloped pumpkin contour
            lobe_bulge = 0.07 * math.cos(nx * math.pi * 2.5)
            d2 = nx * nx + ((ny) / (1.0 + lobe_bulge)) ** 2
            if d2 <= 1.0:
                # Curved rib coordinate: ribs bow outward with spherical 3D curvature!
                rib_u = nx * (1.0 - 0.22 * (ny * ny))
                # Groove positions around rib_u in {-0.56, -0.18, +0.20, +0.58}
                groove_dist = min(
                    abs(rib_u - (-0.56)),
                    abs(rib_u - (-0.18)),
                    abs(rib_u - 0.20),
                    abs(rib_u - 0.58),
                )
                is_groove = groove_dist < (0.065 if rx >= 8 else 0.085) and ny > -0.68
                # 3/4 recessed top crown dimple around (0, -0.52)
                in_dimple = (nx * nx * 2.8 + (ny + 0.52) ** 2 * 6.5) <= 0.36

                illum = -0.48 * nx - 0.58 * ny
                if d2 >= 0.82 and (ny > 0.22 or nx > 0.28):
                    col = org[0]
                elif d2 >= 0.86:
                    col = org[1]
                elif in_dimple:
                    col = org[1] if ny < -0.50 else org[2]
                elif is_groove:
                    if illum > 0.20:
                        col = org[2]
                    elif illum > -0.18:
                        col = roof[3]
                    else:
                        col = red[1] if ny > 0.25 else org[1]
                else:
                    # Smooth convex sunlit rib surface
                    if illum > 0.52:
                        col = yel[4] if rx >= 7 else org[5]
                    elif illum > 0.28:
                        col = org[5]
                    elif illum > -0.02:
                        col = org[4]
                    elif illum > -0.30:
                        col = org[3]
                    elif illum > -0.55:
                        col = org[2]
                    else:
                        col = org[1]
                c.px(x, y, col)

    # 3) Thick twisted woody/green stem emerging from the 3/4 crown dimple
    sx = cx
    sy = int(round(cy - ry * 0.52))
    c.px(sx - 1, sy, moss[1])
    c.px(sx, sy, moss[2])
    c.px(sx + 1, sy, wd[2])
    c.px(sx, sy - 1, moss[3])
    c.px(sx + stem_lean, sy - 1, wd[3])
    c.px(sx, sy - 2, moss[4])
    c.px(sx + stem_lean, sy - 2, wd[4])
    if rx >= 7:
        c.px(sx + stem_lean, sy - 3, moss[4])
        c.px(sx + stem_lean * 2, sy - 3, wd[5])
        c.px(sx + stem_lean * 2, sy - 4, moss[3])


def build_pumpkin_patch() -> Canvas:
    c = Canvas(48, 32)
    asp = R["asphalt"]
    ink = R["ink"]
    soil = R["soil"]
    earth = R["earth"]
    straw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    lawn = R["lawn"]
    moss = R["moss"]
    maple = R["maple"]
    roof = R["rooftile"]
    yel = R["yellow"]

    # 1) Rounded garden patch footprint + outer contact shadow (all 4 corners strictly TRANSPARENT!)
    c.ellipse_fill(24.5, 20.0, 21.5, 10.2, asp[0])
    c.ellipse_fill(24.0, 19.2, 20.5, 9.5, ink[0])

    # Rich dark tilled Scottish loam & straw mulch bed
    c.ellipse_fill(24.0, 17.8, 19.5, 8.6, soil[1])
    c.ellipse_fill(23.5, 17.2, 17.5, 7.4, soil[2])
    for mx, my, mcol in [
        (11, 16, earth[1]), (12, 16, straw[2]), (13, 17, straw[3]),
        (27, 12, earth[1]), (28, 12, straw[2]),
        (19, 23, straw[2]), (20, 23, straw[3]), (31, 22, earth[1]), (32, 22, straw[2]),
    ]:
        c.px(mx, my, mcol)

    # Back low garden stones & lush pumpkin foliage framing the rear border
    for bx, by, brx, bry, bwarm in [
        (9, 11, 2.8, 1.8, True),
        (26, 9, 3.0, 1.8, False),
        (39, 11, 2.8, 1.8, True),
    ]:
        _draw_fieldstone(c, bx, by, brx, bry, warm=bwarm)

    # Broad scalloped green pumpkin leaves & creeping vine bed under the pumpkins
    leaf_pads = [
        (8, 16, 4.2, 2.6, grn[1], fol[3], fol[4]),
        (13, 21, 4.5, 2.6, fol[1], grn[2], grn[4]),
        (25, 12, 4.2, 2.5, fol[1], fol[3], lawn[5]),
        (40, 17, 4.2, 2.6, grn[1], grn[2], fol[4]),
        (31, 22, 4.4, 2.5, fol[1], fol[3], grn[4]),
    ]
    for lx, ly, lrx, lry, c_sh, c_mid, c_hi in leaf_pads:
        c.ellipse_fill(lx, ly, lrx, lry, c_sh)
        c.ellipse_fill(lx - 0.5, ly - 0.4, lrx * 0.72, lry * 0.72, c_mid)
        c.cluster2x2(int(lx - 1), int(ly - 1), c_hi)

    # 2) 3 Oversized Ribbed Magical Pumpkins of Varying Sizes (back-to-front painter's order!)
    # (A) Colossal Hero Pumpkin (back-left, ~19x15 px)
    _draw_ribbed_pumpkin(c, cx=16, cy=13, rx=9, ry=7, stem_lean=1)

    # (B) Large Plump Pumpkin (mid-right, ~15x13 px)
    _draw_ribbed_pumpkin(c, cx=34, cy=15, rx=7, ry=6, stem_lean=-1)

    # (C) Squat Young Pumpkin (foreground center, ~11x9 px)
    _draw_ribbed_pumpkin(c, cx=24, cy=20, rx=5, ry=4, stem_lean=1)

    # 3) Low Scottish Dry-Stone / Fieldstone Border curving around front & sides
    front_stones = [
        (5, 18, 2.6, 2.0, False),
        (7, 22, 3.0, 2.1, True),
        (12, 25, 3.3, 2.1, False),
        (18, 27, 3.5, 2.1, True),
        (25, 27, 3.6, 2.1, False),
        (32, 26, 3.4, 2.1, True),
        (38, 24, 3.2, 2.1, False),
        (42, 20, 2.8, 2.0, True),
    ]
    for sx, sy, srx, sry, swarm in front_stones:
        _draw_fieldstone(c, sx, sy, srx, sry, warm=swarm)

    # Moss cushions nestled between fieldstones
    for mx, my in [(9, 23), (21, 27), (35, 25), (41, 21)]:
        c.px(mx, my, moss[2])
        c.px(mx + 1, my, moss[4])

    # 4) Foreground Curly Green Tendril Vines & Scattered Autumn Leaves
    # Curling vine tendrils snaking from between the pumpkins & draping over front stone!
    vine_pixels = [
        (19, 17, grn[2]), (20, 16, lawn[4]), (21, 15, lawn[5]), (22, 15, fol[6]), (22, 16, grn[3]),
        (28, 19, grn[2]), (29, 18, lawn[4]), (30, 19, lawn[5]), (31, 20, fol[5]),
        (14, 23, grn[2]), (15, 24, lawn[4]), (15, 25, lawn[5]), (16, 25, fol[6]),
        (36, 21, grn[2]), (37, 22, lawn[4]), (38, 22, fol[5]),
    ]
    for vx, vy, vcol in vine_pixels:
        c.px(vx, vy, vcol)

    # Crisp russet & amber autumn leaves tucked in patch corners & beside curb
    autumn_leaves = [
        (9, 19, maple[4]), (10, 19, roof[5]), (10, 20, maple[3]),
        (29, 23, roof[4]), (30, 23, yel[4]), (30, 24, roof[5]),
        (39, 14, maple[4]), (40, 14, roof[5]),
        (21, 25, maple[3]), (22, 25, roof[5]),
    ]
    for ax, ay, acol in autumn_leaves:
        c.px(ax, ay, acol)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("wz-v2-ter-highland-grass.png", (32, 32), build_highland_grass, True),
        ("wz-v2-ter-castle-courtyard.png", (32, 32), build_castle_courtyard, True),
        ("wz-v2-ter-snow-cobble.png", (32, 32), build_snow_cobble, True),
        ("wz-v2-ter-quidditch-turf.png", (32, 32), build_quidditch_turf, True),
        ("wz-v2-ter-black-lake.png", (32, 32), build_black_lake, True),
        ("wz-v2-nat-whomping-willow.png", (64, 64), build_whomping_willow, False),
        ("wz-v2-nat-forbidden-pine.png", (48, 64), build_forbidden_pine, False),
        ("wz-v2-nat-pumpkin-patch.png", (48, 32), build_pumpkin_patch, False),
    ]

    with tempfile.TemporaryDirectory() as tmp:
        stage_dir = Path(tmp)
        all_ok = True
        for filename, expected_size, fn, must_be_full_opaque in builders:
            canvas = fn()
            im = canvas.to_image()
            assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
            staged = stage_dir / filename
            im.save(staged, format="PNG")

            rep = verify_sprite(staged, allowed_rgb, forbid_pure_black=True)
            total_px = rep.width * rep.height
            if must_be_full_opaque:
                opaque_ok = rep.opaque_pixels == 1024 and total_px == 1024
            else:
                # Verify transparent sky/corners explicitly as well as opaque < width*height
                corners_transparent = all(
                    im.getpixel(pt)[3] == 0
                    for pt in [
                        (0, 0),
                        (rep.width - 1, 0),
                        (0, rep.height - 1),
                        (rep.width - 1, rep.height - 1),
                    ]
                )
                opaque_ok = (rep.opaque_pixels < total_px) and corners_transparent

            ok = rep.ok and opaque_ok
            status = "PASS" if ok else f"FAIL({'; '.join(rep.errors)} opaque_ok={opaque_ok})"
            print(
                f"{filename:34s} | {rep.width:2d}x{rep.height:2d} | "
                f"opaque={rep.opaque_pixels:4d}/{total_px:<4d} | colors={rep.unique_colors:2d} | "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256[:12]} | {status}"
            )
            if not ok:
                all_ok = False

        if not all_ok:
            raise SystemExit(1)

        for filename, _, _, _ in builders:
            shutil.copy2(stage_dir / filename, OUT_DIR / filename)


if __name__ == "__main__":
    main()
