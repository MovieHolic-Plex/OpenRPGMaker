#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 2 Batch 4: Sacred Statues, Great Fairy Fountain & Landmarks.

Crafts 6 iconic BoTW 3/4 open-world & sacred hero landmarks locked 100% to
`harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, #000000=0px, binary alpha 0|255):
  1. great-fairy-fountain-bud.png (64x64, 4x4)
  2. goddess-statue-grand.png     (48x64, 3x4)
  3. fox-shrine-statue.png        (16x32, 1x2)
  4. master-sword-pedestal.png    (48x48, 3x3)
  5. stone-brazier-bowl.png       (16x16, 1x1)
  6. wooden-windmill-tower.png    (48x80, 3x5)

Also renders a 4x meadow showcase QA sheet alongside a 24x32 adventurer from FantasyPeople1.png.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = WORKSPACE / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "ruins"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r2_b4_sacred_4x.png"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[RGBA]]):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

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

    def ellipse_shadow(
        self, cx: float, cy: float, rx: float, ry: float, core: RGBA, rim: RGBA
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.78:
                    self.put(x, y, core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 or d <= 0.89:
                        self.put(x, y, rim)


# ==============================================================================
# 1. great-fairy-fountain-bud.png (64x64, 4x4 tiles)
# ==============================================================================
def build_great_fairy_fountain_bud(R: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixCanvas(64, 64, R)
    c = cv.c

    # Grounded meadow & stone contact shadow around fountain rim
    cv.ellipse_shadow(31.5, 45.5, 29.8, 16.5, c("foliage", 0), c("moss", 0))

    # --- 1) OUTER ENCHANTED SPRING STONE & MOSS BASIN RING ---
    # 3/4 oval basin centered at (31.5, 43.0)
    cx, cy = 31.5, 43.0
    for y in range(24, 62):
        for x in range(2, 62):
            nx = (x - cx) / 28.8
            ny = (y - cy) / 16.8
            # Subtle organic stone-lobe modulation around perimeter
            ang = math.atan2(ny, nx)
            lobe = 1.0 + 0.045 * math.cos(ang * 7.0) + 0.03 * math.sin(ang * 5.0 + 0.8)
            r2 = (nx * nx + ny * ny) / (lobe * lobe)
            if r2 > 1.0:
                continue

            # Front vertical rock apron vs 3/4 top boulder rim
            if y > cy + 9.5 and r2 > 0.72:
                # Front outer stone face of spring rim
                if r2 > 0.90:
                    col = c("stone", 0) if y >= 58 else c("stone", 1)
                elif r2 > 0.81:
                    col = c("stone", 2) if x > cx else c("flagstone", 3)
                else:
                    col = c("stone", 4) if x < cx else c("stone", 3)
            else:
                # 3/4 top plane of mossy limestone coping ring
                light = -0.6 * nx - 0.5 * ny
                h = _hash2d(x // 2, y // 2, 17)
                if r2 > 0.90:
                    col = c("stone", 1) if ny > 0 else c("stone", 2)
                elif h < 0.36:
                    # Lush moss mantle over spring boulders
                    if light > 0.15:
                        col = c("moss", 4) if (x + y) % 3 == 0 else c("foliage", 4)
                    elif light > -0.15:
                        col = c("moss", 3) if x % 2 == 0 else c("foliage", 3)
                    else:
                        col = c("moss", 2) if y % 2 == 0 else c("foliage", 2)
                else:
                    if light > 0.25:
                        col = c("cream", 4) if r2 < 0.82 else c("stone", 6)
                    elif light > -0.05:
                        col = c("stone", 5) if (x // 3 + y // 2) % 2 == 0 else c("flagstone", 5)
                    elif light > -0.32:
                        col = c("stone", 4) if x % 4 != 0 else c("stone", 2)
                    else:
                        col = c("stone", 3) if y % 3 != 0 else c("stone", 1)
            cv.put(x, y, col)

    # Sculpted individual accent boulders around the spring rim for crisp 16-bit masonry read
    boulders = [
        (5, 39, 7, 5), (3, 44, 8, 6), (9, 50, 9, 6), (19, 54, 11, 6),
        (31, 55, 11, 6), (43, 52, 10, 6), (51, 46, 8, 6), (53, 39, 7, 5),
        (10, 31, 8, 5), (46, 31, 8, 5),
    ]
    for bx, by, bw, bh in boulders:
        for dy in range(bh):
            for dx in range(bw):
                if dx in (0, bw - 1) and dy in (0, bh - 1):
                    continue
                px, py = bx + dx, by + dy
                if dy == bh - 1:
                    col = c("stone", 0)
                elif dx == 0 or dy == 0:
                    col = c("stone", 5) if bx < 34 else c("stone", 4)
                elif dy == 1 and dx < bw - 2:
                    col = c("cream", 5) if bx < 30 else c("stone", 5)
                elif dx == bw - 1 or dy == bh - 2:
                    col = c("stone", 2) if bx < 32 else c("stone", 1)
                else:
                    col = c("stone", 4) if dx < bw // 2 else c("flagstone", 3)
                cv.put(px, py, col)
        # Moss cap on boulder
        cv.put(bx + 2, by + 1, c("foliage", 4))
        cv.put(bx + 3, by + 1, c("green", 3))
        cv.put(bx + 3, by + 2, c("moss", 3))

    # --- 2) SHIMMERING TURQUOISE ENCHANTED SPRING POOL ---
    wcx, wcy = 31.5, 42.2
    wrx, wry = 23.2, 11.8
    for y in range(29, 55):
        for x in range(7, 56):
            nx = (x - wcx) / wrx
            ny = (y - wcy) / wry
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            d = math.sqrt(d2)
            # Submerged stone shadow along north inner bank
            if ny < -0.72 and d > 0.80:
                col = c("teal", 0) if ny < -0.84 else c("teal", 1)
            elif d > 0.88:
                col = c("teal", 1) if ny < 0 else c("teal", 2)
            else:
                # Concentric enchanted fairy ripples around lotus base (31.5, 39.5)
                rdx = (x - 31.5) / 19.0
                rdy = (y - 40.5) / 9.5
                rd = math.sqrt(rdx * rdx + rdy * rdy)
                if 0.86 <= rd <= 0.94 and (x + y) % 2 == 0:
                    col = c("glass", 5)
                elif 0.66 <= rd <= 0.73:
                    col = c("teal", 5) if x % 2 == 0 else c("glass", 5)
                elif 0.44 <= rd <= 0.52:
                    col = c("glass", 6) if (x + y) % 2 == 0 else c("teal", 5)
                elif rd < 0.44:
                    col = c("teal", 4) if (x + y) % 2 == 0 else c("teal", 5)
                elif d < 0.68:
                    col = c("teal", 3) if y < 43 else c("glass", 4)
                else:
                    col = c("teal", 2) if x > 36 else c("glass", 3)
            cv.put(x, y, col)

    # Floating lily pads & fairy water sparkles on turquoise pool
    lily_pads = [(13, 42), (17, 47), (46, 44), (41, 49), (23, 50)]
    for lx, ly in lily_pads:
        cv.hline(lx - 1, lx + 1, ly, c("green", 3))
        cv.put(lx, ly - 1, c("green", 4))
        cv.put(lx + 1, ly, c("foliage", 2))
    water_sparkles = [
        (15, 39, ("white", 6)), (48, 40, ("teal", 5)), (21, 45, ("white", 6)),
        (43, 46, ("glass", 6)), (28, 51, ("white", 6)), (36, 50, ("teal", 5)),
    ]
    for sx, sy, (rmp, idx) in water_sparkles:
        cv.put(sx, sy, c(rmp, idx))

    # --- 3) CURLED EMERALD SEPAL LEAVES CRADLING THE LOTUS BUD ---
    def draw_sepal_leaf(
        base_x: float, base_y: float, tip_x: float, tip_y: float,
        ctrl_x: float, ctrl_y: float, half_w: float, bright_bias: int = 0
    ) -> None:
        steps = 28
        pts: list[tuple[float, float, float]] = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            px = mt * mt * base_x + 2 * mt * t * ctrl_x + t * t * tip_x
            py = mt * mt * base_y + 2 * mt * t * ctrl_y + t * t * tip_y
            # Leaf swells in middle then tapers to curled pointed tip
            w = half_w * math.sin(math.pi * (0.15 + 0.82 * t)) * (1.0 - 0.35 * t * t)
            pts.append((px, py, max(0.8, w)))

        for i, (px, py, rad) in enumerate(pts):
            t = i / steps
            ix0, ix1 = int(px - rad - 1), int(px + rad + 2)
            iy0, iy1 = int(py - rad * 0.75 - 1), int(py + rad * 0.75 + 2)
            for y in range(iy0, iy1 + 1):
                for x in range(ix0, ix1 + 1):
                    d = math.hypot(x - px, (y - py) / 0.78)
                    if d > rad:
                        continue
                    if d > rad - 0.85:
                        col = c("foliage", 1) if y > py else c("foliage", 2)
                    elif abs(x - px) < 0.75 and 0.15 < t < 0.88:
                        # Bright central sepal midrib vein
                        col = c("foliage", 6) if t > 0.55 else c("green", min(5, 4 + bright_bias))
                    else:
                        top_lit = (y <= py and x <= px + 1) or t > 0.72
                        if top_lit:
                            idx = min(5, 3 + bright_bias + (1 if t > 0.55 else 0))
                            col = c("green", idx) if (x + y) % 2 == 0 else c("foliage", min(6, idx + 1))
                        else:
                            idx = max(2, 2 + bright_bias)
                            col = c("midori", idx + 1) if (x + y) % 3 == 0 else c("foliage", idx)
                    cv.put(x, y, col)
        # Curled emerald leaf tip highlight
        tx, ty = int(round(tip_x)), int(round(tip_y))
        cv.put(tx, ty, c("foliage", 6))
        cv.put(tx, ty - 1, c("green", 5))
        cv.put(tx + (1 if tip_x < 31.5 else -1), ty + 1, c("green", 4))

    # Back sepal leaves (behind lotus bud shoulders)
    draw_sepal_leaf(23, 35, 10, 23, 15, 30, 3.6, bright_bias=0)
    draw_sepal_leaf(40, 35, 53, 23, 48, 30, 3.6, bright_bias=-1)
    # Mid sweeping curled sepal leaves extending out over turquoise water
    draw_sepal_leaf(22, 39, 7, 33, 13, 40, 4.2, bright_bias=1)
    draw_sepal_leaf(41, 39, 56, 33, 50, 40, 4.2, bright_bias=0)

    # --- 4) GIANT SCULPTED LAYERED MAGENTA-PINK & BLUSH LOTUS FLOWER BUD ---
    # Magical golden fairy glow inside the slightly parted bud apex (y: 4..12, x: 28..35)
    for y in range(4, 13):
        hw = max(1, (y - 3) // 2 + 1)
        for x in range(32 - hw, 32 + hw):
            if y <= 6:
                cv.put(x, y, c("white", 6) if abs(x - 31.5) < 1.2 else c("yellow", 5))
            else:
                cv.put(x, y, c("yellow", 5) if abs(x - 31.5) < 1.8 else c("yellow", 4))

    def paint_lotus_petal(
        cx_top: float, cx_mid: float, cx_bot: float,
        y_top: int, y_bot: int,
        max_hw: float, bulge_y: float,
        light_bias: float = 0.0,
    ) -> None:
        """Sculpts one overlapping layered 3D lotus petal with blush rim & rich magenta shadow."""
        span = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / span
            # Smooth 3-point curve for petal centerline
            mt = 1.0 - t
            pcx = mt * mt * cx_top + 2 * mt * t * cx_mid + t * t * cx_bot
            # Pointed lotus tip at top, full rounded belly around bulge_y, tapered tuck at base
            if t < bulge_y:
                u = t / bulge_y
                hw = max_hw * (u ** 0.72)
            else:
                u = (t - bulge_y) / max(0.01, 1.0 - bulge_y)
                hw = max_hw * (1.0 - 0.32 * (u ** 1.5))

            x0 = int(math.ceil(pcx - hw))
            x1 = int(math.floor(pcx + hw))
            if x1 < x0:
                continue
            for x in range(x0, x1 + 1):
                dx = (x - pcx) / max(1.0, hw)
                edge_dist = hw - abs(x - pcx)

                # Outer dark plum-magenta petal contour & overlap crease
                if edge_dist < 0.95 or y == y_bot:
                    if y <= y_top + 2 and dx <= 0.2:
                        col = c("pink", 4)
                    elif dx < -0.2:
                        col = c("pink", 1) if t < 0.75 else c("pink", 0)
                    else:
                        col = c("pink", 0) if t > 0.35 else c("rooftile", 1)
                elif edge_dist < 1.85 and t < 0.84:
                    # Silky pale blush rim hugging each overlapping lotus petal!
                    if dx < 0.35:
                        col = c("white", 6) if t < 0.22 else c("pink", 5)
                    else:
                        col = c("pink", 4) if t < 0.55 else c("pink", 3)
                else:
                    # Smooth 3D cylindrical + vertical lotus shading (sunlit NW -> blush -> magenta -> deep plum)
                    illum = -0.52 * dx + 0.48 * (1.0 - t) + light_bias
                    # Subtle longitudinal petal rib sheen near center-left
                    if -0.28 <= dx <= -0.04 and 0.14 < t < 0.72:
                        illum += 0.16
                    if illum > 0.62:
                        col = c("white", 6) if t < 0.18 else c("pink", 5)
                    elif illum > 0.38:
                        col = c("pink", 5) if (x + y) % 4 != 0 else c("kinari", 4)
                    elif illum > 0.14:
                        col = c("pink", 4)
                    elif illum > -0.10:
                        col = c("pink", 3)
                    elif illum > -0.24:
                        col = c("pink", 2)
                    elif illum > -0.36:
                        col = c("maple", 3) if dx > 0.35 else c("rooftile", 2)
                    else:
                        col = c("rooftile", 1) if dx < 0.55 else c("pink", 1)
                cv.put(x, y, col)

    # Layer A: Upper-back flanking petals framing the glowing crown
    paint_lotus_petal(27.0, 21.0, 23.0, 7, 34, 6.2, 0.55, light_bias=0.06)
    paint_lotus_petal(36.0, 42.0, 40.0, 7, 34, 6.2, 0.55, light_bias=-0.16)

    # Layer B: Broad outer side petals giving the giant bud its iconic plump silhouette
    paint_lotus_petal(22.0, 17.5, 22.0, 13, 39, 6.4, 0.52, light_bias=0.10)
    paint_lotus_petal(41.0, 45.5, 41.0, 13, 39, 6.4, 0.52, light_bias=-0.20)

    # Layer C: Mid-inner overlapping left & right petals curving toward apex
    paint_lotus_petal(29.2, 23.8, 25.5, 5, 39, 6.8, 0.56, light_bias=0.08)
    paint_lotus_petal(33.8, 39.2, 37.5, 5, 39, 6.8, 0.56, light_bias=-0.14)

    # Layer D: Hero Center Tear-Shaped Petal (iconic BoTW Great Fairy bud centerpiece!)
    paint_lotus_petal(31.5, 31.5, 31.5, 5, 40, 7.6, 0.58, light_bias=0.12)

    # Layer E: Lower foreground cradling petals overlapping base of hero petal
    paint_lotus_petal(21.5, 24.5, 27.5, 22, 41, 5.4, 0.48, light_bias=0.04)
    paint_lotus_petal(41.5, 38.5, 35.5, 22, 41, 5.4, 0.48, light_bias=-0.14)

    # Foreground lush curled emerald sepal leaves cradling the lower lotus bud base
    draw_sepal_leaf(25, 42, 13, 37, 19, 43, 3.8, bright_bias=1)
    draw_sepal_leaf(38, 42, 50, 37, 44, 43, 3.8, bright_bias=0)
    draw_sepal_leaf(28.5, 43, 23, 37, 26, 42, 3.1, bright_bias=1)
    draw_sepal_leaf(34.5, 43, 40, 37, 37, 42, 3.1, bright_bias=0)
    draw_sepal_leaf(31.5, 44, 31.5, 36, 31.5, 41, 3.3, bright_bias=1)

    # --- 5) TINY GLOWING FAIRY FLOWERS ON MOSSY RIM & FLOATING FAIRY MOTES ---
    rim_flowers = [
        (7, 37, "cyan"), (12, 51, "pink"), (22, 56, "cyan"), (35, 57, "pink"),
        (47, 53, "cyan"), (56, 42, "pink"), (14, 29, "pink"), (49, 30, "cyan"),
    ]
    for fx, fy, kind in rim_flowers:
        cv.put(fx, fy + 1, c("foliage", 3))
        cv.put(fx + 1, fy + 1, c("green", 3))
        if kind == "cyan":
            cv.put(fx, fy, c("white", 6))
            cv.put(fx - 1, fy, c("teal", 5))
            cv.put(fx + 1, fy, c("glass", 5))
            cv.put(fx, fy - 1, c("blue", 5))
        else:
            cv.put(fx, fy, c("yellow", 5))
            cv.put(fx - 1, fy, c("pink", 5))
            cv.put(fx + 1, fy, c("pink", 4))
            cv.put(fx, fy - 1, c("pink", 5))

    # Glowing golden-pink fairy dust motes rising around the giant bud
    fairy_motes = [
        (14, 14, ("pink", 5), ("white", 6)),
        (49, 12, ("yellow", 5), ("white", 6)),
        (19, 6, ("teal", 5), ("white", 6)),
        (44, 7, ("pink", 5), ("yellow", 5)),
        (10, 22, ("yellow", 5), None),
        (53, 21, ("teal", 5), None),
    ]
    for mx, my, outer_c, core_c in fairy_motes:
        cv.put(mx, my, c(*outer_c))
        if core_c is not None:
            cv.put(mx + 1, my, c(*core_c))
            cv.put(mx, my - 1, c(*outer_c))

    return cv.im


# ==============================================================================
# 2. goddess-statue-grand.png (48x64, 3x4 tiles)
# ==============================================================================
def build_goddess_statue_grand(R: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    # Grounded Temple of Time sanctuary shadow
    cv.ellipse_shadow(23.5, 58.5, 20.5, 4.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) BROAD TIERED CEREMONIAL ALTAR PLINTH (y: 43..61) ---
    # Tier 1: Lower wide dais (x: 4..43, y: 52..61) with 3/4 top terrace & central altar steps
    for y in range(52, 62):
        indent = 2 if y == 52 else (1 if y == 53 else 0)
        x0, x1 = 4 + indent, 43 - indent
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 61:
                col = c("stone", 0) if y >= 55 or x == x1 else c("stone", 1)
            elif y <= 54:
                # 3/4 sunlit top flagstone terrace
                if y == 52:
                    col = c("stone", 5)
                elif x < 28:
                    col = c("cream", 5) if y == 53 else c("stone", 6)
                else:
                    col = c("stone", 5) if y == 53 else c("stone", 4)
            else:
                # Front elevation: central ceremonial steps (x: 17..30) flanked by carved cheek blocks
                if 17 <= x <= 30:
                    step_row = (y - 55) // 2
                    is_tread = (y - 55) % 2 == 0
                    if x in (17, 30):
                        col = c("stone", 1)
                    elif is_tread:
                        col = c("cream", 4) if x < 25 else c("stone", 5)
                    else:
                        col = c("stone", 3) if step_row < 2 else c("stone", 2)
                else:
                    if y == 55:
                        col = c("stone", 4) if x < 17 else c("stone", 3)
                    elif y == 60:
                        col = c("stone", 1)
                    elif x in (9, 13, 34, 38):
                        col = c("stone", 2) if x < 17 else c("stone", 1)
                    else:
                        col = c("stone", 3) if x < 17 else c("concrete", 2)
            cv.put(x, y, col)

    # Tier 2: Sculpted upper altar pedestal (x: 8..39, y: 42..53) with Winged Hylia Crest frieze
    for y in range(42, 54):
        indent = 1 if y == 42 else 0
        x0, x1 = 8 + indent, 39 - indent
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = c("stone", 1) if y <= 45 else c("stone", 0)
            elif y <= 45:
                # 3/4 upper altar table plane
                if y == 42:
                    col = c("stone", 5)
                elif y == 43:
                    col = c("cream", 5) if x < 26 else c("stone", 6)
                else:
                    col = c("stone", 6) if x < 25 else c("stone", 4)
            elif y == 53:
                col = c("stone", 1)
            else:
                # Recessed altar frieze panel (x: 12..35, y: 47..51)
                if 12 <= x <= 35 and 47 <= y <= 51:
                    if x in (12, 35) or y == 47:
                        col = c("stone", 1)
                    else:
                        col = c("stone", 3) if x < 24 else c("stone", 2)
                else:
                    col = c("stone", 4) if x < 24 else c("stone", 3)
            cv.put(x, y, col)

    # Golden-cream carved Winged Hylia Crest relief on upper altar frieze (y: 48..51, x: 16..31)
    crest_px = [
        # Central Loftwing / Triforce diamond
        (23, 48, ("yellow", 5)), (24, 48, ("cream", 5)),
        (22, 49, ("cream", 5)), (23, 49, ("yellow", 4)), (24, 49, ("cream", 4)), (25, 49, ("stone", 5)),
        (23, 50, ("cream", 5)), (24, 50, ("stone", 5)),
        # Outstretched carved relief wings
        (17, 48, ("cream", 5)), (18, 48, ("cream", 5)), (19, 49, ("cream", 5)), (20, 49, ("cream", 4)), (21, 50, ("stone", 5)),
        (30, 48, ("stone", 5)), (29, 48, ("stone", 5)), (28, 49, ("cream", 4)), (27, 49, ("stone", 5)), (26, 50, ("stone", 4)),
    ]
    for rx, ry, (rmp, idx) in crest_px:
        cv.put(rx, ry, c(rmp, idx))

    # --- 2) MAJESTIC SWEEPING SCULPTED STONE ANGEL WINGS (y: 6..43, x: 2..45) ---
    # Grand arched Hylia wings with golden sunlight catchlights on wingtips!
    wing_rows: dict[int, tuple[int, int]] = {
        6: (7, 11),
        7: (5, 13),
        8: (4, 14),
        9: (3, 15),
        10: (2, 16),
        11: (2, 16),
        12: (2, 17),
        13: (2, 17),
        14: (2, 17),
        15: (2, 17),
        16: (2, 17),
        17: (2, 17),
        18: (3, 17),
        19: (3, 17),
        20: (3, 17),
        21: (3, 16),
        22: (4, 16),
        23: (4, 16),
        24: (4, 16),
        25: (5, 16),
        26: (5, 16),
        27: (5, 16),
        28: (6, 15),
        29: (6, 15),
        30: (7, 15),
        31: (7, 15),
        32: (8, 15),
        33: (8, 15),
        34: (9, 15),
        35: (9, 14),
        36: (10, 14),
        37: (10, 14),
        38: (11, 14),
        39: (11, 14),
        40: (12, 14),
        41: (12, 14),
    }
    for y, (lx0, lx1) in wing_rows.items():
        # Left Wing (Sunlit NW upper ridge +golden sunlight catchlight on wingtips + 5 feather tiers)
        for x in range(lx0, lx1 + 1):
            if x == lx0:
                col = c("stone", 2) if y < 22 else c("stone", 1)
            elif y <= 8 and x <= lx0 + 3:
                # Golden sunlight catchlights gleaming on lofty wingtip!
                col = c("yellow", 5) if (y == 6 or x == lx0 + 1) else c("cream", 6)
            elif y <= 11 and x == lx0 + 1:
                col = c("yellow", 5) if y <= 9 else c("cream", 6)
            elif x == lx0 + 1:
                col = c("cream", 5) if y < 30 else c("stone", 5)
            elif x >= lx1 - 1 and y >= 11:
                # Deep ambient occlusion pocket behind Goddess shoulders & waist
                col = c("stone", 0) if x == lx1 else c("stone", 1)
            else:
                # Diagonal carved feather vanes across 5 layered plumage tiers
                vane = (y + (x - lx0) // 2 - 8) % 5
                if vane == 0:
                    col = c("cream", 6) if (y < 18 and x <= lx0 + 4) else c("cream", 5)
                elif vane == 1:
                    col = c("stone", 6) if x <= lx0 + 5 else c("stone", 5)
                elif vane == 2:
                    col = c("stone", 5)
                elif vane == 3:
                    col = c("stone", 4)
                else:
                    col = c("stone", 2)
            cv.put(x, y, col)

        # Right Wing (Mirrored rx = 47 - x, warm golden tip catchlight on top arch + cool shaded plumage)
        rx0, rx1 = 47 - lx1, 47 - lx0
        for x in range(rx0, rx1 + 1):
            if x == rx1:
                col = c("stone", 0)
            elif y == 6 and x < rx1:
                # High sun catchlight grazing the top crest of the right wingtip too!
                col = c("yellow", 4) if x == rx0 else c("cream", 5)
            elif y in (7, 8) and x <= rx0 + 2:
                col = c("cream", 5) if x == rx0 else c("stone", 6)
            elif x <= rx0 + 1 and y >= 11:
                col = c("stone", 0) if x == rx0 else c("stone", 1)
            elif x == rx1 - 1:
                col = c("concrete", 2) if y < 26 else c("stone", 1)
            else:
                vane = (y + (rx1 - x) // 2 - 8) % 5
                if vane == 0:
                    col = c("stone", 6) if x <= rx0 + 4 else c("stone", 5)
                elif vane == 1:
                    col = c("stone", 5) if x <= rx0 + 5 else c("stone", 4)
                elif vane == 2:
                    col = c("stone", 4)
                elif vane == 3:
                    col = c("concrete", 3)
                else:
                    col = c("stone", 2)
            cv.put(x, y, col)

    # --- 3) MONUMENTAL HOODED HYLIA GODDESS HEAD & BROW CATCHLIGHT (y: 2..16) ---
    hood_spans: dict[int, tuple[int, int]] = {
        2: (21, 26),
        3: (19, 28),
        4: (18, 29),
        5: (17, 30),
        6: (17, 30),
        7: (17, 30),
        8: (17, 30),
        9: (17, 30),
        10: (17, 30),
        11: (17, 30),
        12: (17, 30),
        13: (17, 30),
        14: (18, 29),
        15: (18, 29),
    }
    for y, (hx0, hx1) in hood_spans.items():
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                col = c("stone", 2) if y <= 9 else c("stone", 1)
            elif x == hx1:
                col = c("stone", 0)
            elif y == 2:
                # Golden sunlight catchlight crowning the Goddess's brow!
                col = c("yellow", 5) if x <= 23 else c("cream", 6)
            elif y == 3:
                col = c("yellow", 5) if x in (20, 21) else (c("cream", 6) if x <= 24 else c("cream", 4))
            elif y == 4:
                col = c("cream", 6) if x <= 23 else (c("cream", 5) if x <= 26 else c("stone", 5))
            elif y == 5:
                col = c("cream", 5) if x <= 23 else c("stone", 5)
            elif y == 6:
                # Sculpted arched cowl brow ridge with golden sunlight catchlight
                if 20 <= x <= 27:
                    col = c("yellow", 5) if x in (21, 22) else (c("yellow", 4) if x <= 24 else c("cream", 5))
                else:
                    col = c("cream", 5) if x < 20 else c("stone", 4)
            elif y == 7:
                # Arched cowl recess: rounded shadow arch higher in center
                if x in (20, 27):
                    col = c("stone", 1)
                elif 21 <= x <= 26:
                    col = c("stone", 2) if x <= 24 else c("stone", 1)
                else:
                    col = c("cream", 5) if x < 20 else c("stone", 4)
            elif y == 15:
                # Soft curved neck shadow under chin
                col = c("stone", 1) if 21 <= x <= 26 else c("stone", 3)
            else:
                # Serene oval carved face (x: 21..26, y: 8..14) nestled inside arched hood recess (x=20, 27)
                if x in (20, 27):
                    # Inner shadow framing the serene oval face!
                    col = c("stone", 2) if (x == 20 and 9 <= y <= 12) else c("stone", 1)
                elif 21 <= x <= 26:
                    if y == 8:
                        col = c("cream", 4) if x <= 23 else c("stone", 4)
                    elif y == 9:
                        col = c("cream", 5) if x <= 24 else c("stone", 5)
                    elif y == 10:
                        # Serene gentle closed eyes at (21..22) and (25..26), lit nose bridge at (23..24)
                        if x in (21, 26):
                            col = c("stone", 2)
                        elif x in (22, 25):
                            col = c("stone", 3)
                        else:
                            col = c("cream", 6) if x == 23 else c("cream", 5)
                    elif y in (11, 12):
                        col = c("cream", 6) if (y == 11 and x in (22, 23)) else (
                            c("cream", 5) if x <= 24 else c("kinari", 3)
                        )
                    elif y == 13:
                        # Subtle calm carved lips & rounded cheek taper
                        if x in (21, 26):
                            col = c("stone", 3)
                        elif x in (23, 24):
                            col = c("stone", 3)
                        else:
                            col = c("cream", 5) if x == 22 else c("stone", 5)
                    else:
                        # Tapered chin at y=14
                        col = c("stone", 2) if x in (21, 26) else (c("cream", 4) if x <= 23 else c("stone", 4))
                else:
                    if x < 20:
                        col = c("cream", 5) if x == 18 else c("stone", 5)
                    else:
                        col = c("stone", 4) if x == 28 else c("stone", 2)
            cv.put(x, y, col)

    # --- 4) SERENELY DRAPED ROBES, PRAYING HANDS & CEREMONIAL STOLE (y: 16..43) ---
    robe_spans: dict[int, tuple[int, int]] = {
        16: (17, 30),
        17: (16, 31),
        18: (15, 32),
        19: (15, 32),
        20: (15, 32),
        21: (15, 32),
        22: (15, 32),
        23: (15, 32),
        24: (16, 31),
        25: (16, 31),
        26: (17, 30),  # graceful waist taper beneath folded sleeves
        27: (17, 30),
        28: (16, 31),
        29: (16, 31),
        30: (16, 31),
        31: (15, 32),
        32: (15, 32),
        33: (15, 32),
        34: (15, 32),
        35: (14, 33),
        36: (14, 33),
        37: (14, 33),
        38: (14, 33),
        39: (14, 33),
        40: (13, 34),
        41: (13, 34),
        42: (13, 34),
        43: (13, 34),
    }
    for y, (rx0, rx1) in robe_spans.items():
        for x in range(rx0, rx1 + 1):
            if x == rx0:
                col = c("stone", 1)
            elif x == rx1 or y == 43:
                col = c("stone", 0)
            elif 20 <= y <= 24 and 21 <= x <= 26:
                # Clasped praying hands centered over chest!
                if y == 20:
                    col = c("yellow", 5) if x in (22, 23) else c("cream", 6)
                elif y <= 22:
                    col = c("cream", 5) if x <= 23 else c("stone", 5)
                else:
                    col = c("stone", 5) if x <= 23 else c("stone", 3)
            elif y == 25 and 20 <= x <= 27:
                col = c("stone", 1)  # shadow beneath praying hands & draped cuffs
            elif 18 <= y <= 24 and (16 <= x <= 20 or 27 <= x <= 31):
                # Draped wide sleeves sweeping inward toward praying hands
                if x <= 20:
                    if y == 18:
                        col = c("cream", 6) if x <= 18 else c("cream", 5)
                    elif y <= 22:
                        col = c("cream", 5) if x <= 18 else c("stone", 5)
                    else:
                        col = c("stone", 4)
                else:
                    if y <= 20:
                        col = c("stone", 5) if x <= 28 else c("stone", 4)
                    elif y <= 22:
                        col = c("stone", 4) if x <= 28 else c("stone", 3)
                    else:
                        col = c("stone", 2)
            else:
                # Flowing vertical stone drapery folds + ornate central ceremonial stole (x: 22..25)
                if 22 <= x <= 25 and y >= 26:
                    if x in (22, 25) and y == 42:
                        col = c("stone", 3)
                    elif y in (30, 35, 40) and x in (23, 24):
                        # Subtle golden-cream carved Hylia embroidery knots on central stole
                        col = c("yellow", 4) if x == 23 else c("cream", 5)
                    else:
                        col = c("cream", 5) if x <= 23 else c("cream", 4)
                elif x in (21, 26) and y >= 26:
                    col = c("stone", 2)  # deep vertical stole channel
                elif x < 21:
                    if x == rx0 + 1:
                        col = c("cream", 5) if y < 38 else c("stone", 6)
                    elif (x - rx0) % 3 == 0 and y >= 28:
                        col = c("stone", 3)  # soft vertical robe flute
                    else:
                        col = c("stone", 6) if x <= rx0 + 3 else c("stone", 5)
                else:
                    if (rx1 - x) % 3 == 0 and y >= 28:
                        col = c("stone", 1)  # shaded east robe flute
                    elif x <= 28:
                        col = c("stone", 4)
                    else:
                        col = c("concrete", 2) if x < rx1 - 1 else c("stone", 2)
            cv.put(x, y, col)

    # --- 5) REVERENT MOSS MANTLE, ALTAR CANDLES & SILENT PRINCESS OFFERINGS ---
    moss_pts = [
        # Right shoulder & inner wing arch moss mantle
        (28, 17, ("foliage", 5)), (29, 17, ("green", 3)), (30, 18, ("foliage", 4)),
        (29, 18, ("green", 2)), (31, 18, ("moss", 3)), (30, 19, ("foliage", 2)),
        # Upper right wing moss cushion
        (35, 9, ("foliage", 5)), (36, 9, ("green", 4)), (37, 10, ("foliage", 4)),
        (36, 10, ("green", 3)), (38, 10, ("moss", 3)), (37, 11, ("foliage", 2)), (39, 11, ("foliage", 1)),
        # Left wing & tiered plinth moss cushions
        (6, 10, ("foliage", 5)), (7, 10, ("green", 3)), (6, 11, ("foliage", 3)),
        (6, 53, ("foliage", 5)), (7, 53, ("green", 3)), (8, 54, ("moss", 3)), (6, 54, ("foliage", 3)), (7, 55, ("foliage", 2)),
        (39, 53, ("green", 3)), (40, 53, ("moss", 3)), (40, 54, ("foliage", 3)), (41, 55, ("foliage", 2)),
    ]
    for mx, my, (rmp, idx) in moss_pts:
        cv.put(mx, my, c(rmp, idx))

    # Sacred offerings on the upper & lower altar ledges: Silent Princess flowers, Safflina & ritual apples
    offerings = [
        # Sacred red & golden apples at the Goddess's feet (y=42..43)
        (22, 43, ("red", 4)), (23, 43, ("red", 3)), (22, 42, ("green", 4)),
        (25, 43, ("yellow", 5)), (26, 43, ("orange", 4)),
        # Small glowing ritual votive candles flanking the robe hem on upper plinth
        (10, 43, ("cream", 5)), (10, 44, ("cream", 3)), (10, 41, ("yellow", 5)), (10, 42, ("orange", 4)),
        (37, 43, ("cream", 5)), (37, 44, ("cream", 3)), (37, 41, ("yellow", 5)), (37, 42, ("orange", 4)),
        # Lower terrace flower garlands (left: Silent Princess cyan/white, right: Warm Safflina gold/pink)
        (10, 53, ("foliage", 3)), (11, 53, ("green", 3)), (12, 53, ("foliage", 4)), (13, 53, ("green", 3)),
        (10, 52, ("teal", 5)), (11, 52, ("white", 6)), (11, 51, ("blue", 5)), (13, 52, ("teal", 5)), (14, 52, ("white", 6)),
        (33, 53, ("foliage", 4)), (34, 53, ("green", 3)), (35, 53, ("foliage", 3)), (36, 53, ("green", 3)),
        (33, 52, ("yellow", 5)), (34, 52, ("orange", 4)), (34, 51, ("yellow", 5)), (36, 52, ("pink", 5)), (37, 52, ("pink", 4)),
    ]
    for ox, oy, (rmp, idx) in offerings:
        cv.put(ox, oy, c(rmp, idx))

    return cv.im


# ==============================================================================
# 3. fox-shrine-statue.png (16x32, 1x2 tiles)
# ==============================================================================
def build_fox_shrine_statue(R: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    # Grounded Kakariko shrine shadow
    cv.ellipse_shadow(8.0, 29.2, 6.2, 1.8, c("kuro", 0), c("foliage", 0))

    # --- 1) MOSSY CARVED STONE PLINTH (y: 21..29, x: 2..13) ---
    # Plinth 3/4 top cap (y: 21..22, x: 2..13)
    cv.hline(3, 12, 21, c("cream", 5))
    cv.put(2, 21, c("stone", 3))
    cv.put(13, 21, c("stone", 2))
    cv.hline(2, 13, 22, c("stone", 5))
    cv.put(2, 22, c("stone", 2))
    cv.put(13, 22, c("stone", 0))

    # Plinth carved shaft & stepped base (y: 23..29)
    for y in range(23, 30):
        x0, x1 = (2, 13) if y >= 27 else (3, 12)
        for x in range(x0, x1 + 1):
            if x == x0:
                col = c("stone", 1)
            elif x == x1 or y == 29:
                col = c("stone", 0)
            elif y == 23:
                col = c("stone", 2)  # shadow under cap overhang
            elif y == 27:
                col = c("cream", 4) if x < 9 else c("stone", 4)
            elif 5 <= x <= 10 and 24 <= y <= 26:
                # Carved Kakariko recessed front tablet
                col = c("stone", 2) if (x == 10 or y == 24) else c("stone", 3)
            else:
                col = c("stone", 4) if x < 8 else c("stone", 2)
            cv.put(x, y, col)

    # Lush emerald moss draped over right plinth corner + tiny apple offering on left step
    moss = [
        (10, 22, ("foliage", 5)), (11, 22, ("green", 3)), (12, 22, ("moss", 3)),
        (11, 23, ("foliage", 3)), (12, 23, ("green", 2)), (12, 24, ("foliage", 2)),
        (3, 28, ("moss", 3)), (4, 28, ("foliage", 3)),
    ]
    for mx, my, (rmp, idx) in moss:
        cv.put(mx, my, c(rmp, idx))
    # Tiny red apple offering on plinth ledge
    cv.put(3, 26, c("green", 4))
    cv.put(3, 27, c("red", 4))
    cv.put(4, 27, c("red", 3))

    # --- 2) BUSHY CURLED STONE FOX TAIL ON RIGHT FLANK (x: 11..14, y: 12..20) ---
    tail_rows = {
        12: (12, 13),
        13: (11, 14),
        14: (11, 14),
        15: (11, 14),
        16: (11, 14),
        17: (11, 13),
        18: (11, 13),
        19: (10, 12),
        20: (10, 12),
    }
    for y, (tx0, tx1) in tail_rows.items():
        for x in range(tx0, tx1 + 1):
            if x == tx1 or y == 20:
                col = c("stone", 0)
            elif y <= 13 and x < tx1:
                # Pale stone fox tail-tip!
                col = c("cream", 5) if x == tx0 else c("stone", 5)
            elif x == tx0:
                col = c("stone", 4) if y < 17 else c("stone", 2)
            else:
                col = c("stone", 3) if y < 17 else c("stone", 2)
            cv.put(x, y, col)

    # --- 3) SEATED STONE FOX GUARDIAN BODY & FORE-PAWS (y: 12..21, x: 4..11) ---
    for y in range(12, 22):
        bx0, bx1 = (3, 11) if y >= 17 else (4, 11)
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                col = c("stone", 1)
            elif x == bx1:
                col = c("stone", 0)
            elif y == 21:
                # Front stone paws resting on plinth top
                col = c("stone", 1) if x in (3, 7, 11) else (c("cream", 4) if x < 7 else c("stone", 4))
            elif y >= 16 and x == 7:
                # Crisp shadow gap between seated upright forelegs
                col = c("stone", 1) if y < 20 else c("stone", 0)
            elif x <= 6:
                col = c("cream", 5) if x == bx0 + 1 and y < 19 else c("stone", 5)
            else:
                col = c("stone", 4) if x <= 8 else c("stone", 3)
            cv.put(x, y, col)

    # --- 4) ICONIC RED CLOTH BIB (MAEKAKE) TIED AROUND NECK/CHEST (y: 11..16, x: 4..11) ---
    # Tied red collar band (y=11) + triangular vermilion cloth apron (y: 12..16)
    cv.hline(4, 11, 11, c("red", 3))
    cv.put(4, 11, c("red", 1))
    cv.put(5, 11, c("red", 4))
    cv.put(11, 11, c("red", 0))
    bib_spans = {
        12: (4, 10),
        13: (5, 10),
        14: (5, 9),
        15: (6, 9),
        16: (6, 8),
    }
    for y, (rx0, rx1) in bib_spans.items():
        for x in range(rx0, rx1 + 1):
            if y == rx1 or (y == 16):
                col = c("red", 1)
            elif x == rx0:
                col = c("red", 4) if y <= 14 else c("red", 3)
            elif x == rx1:
                col = c("red", 1)
            elif y == 12 and x in (6, 7):
                col = c("orange", 4) if x == 6 else c("red", 4)  # sunlit cloth fold highlight
            else:
                col = c("red", 3) if x <= 7 else c("red", 2)
            cv.put(x, y, col)

    # --- 5) POINTED STONE FOX EARS & SCULPTED GUARDIAN HEAD (y: 2..10, x: 3..11) ---
    # Left Ear (x: 3..6, y: 2..5) & Right Ear (x: 9..11, y: 2..5)
    ear_px = [
        (4, 2, ("cream", 5)), (4, 3, ("cream", 6)), (5, 3, ("stone", 4)),
        (3, 4, ("stone", 2)), (4, 4, ("cream", 5)), (5, 4, ("stone", 1)), (6, 4, ("stone", 3)),
        (3, 5, ("stone", 2)), (4, 5, ("stone", 5)), (5, 5, ("stone", 1)), (6, 5, ("stone", 4)),
        # Right ear
        (10, 2, ("stone", 4)), (9, 3, ("stone", 5)), (10, 3, ("stone", 1)),
        (9, 4, ("stone", 4)), (10, 4, ("stone", 1)), (11, 4, ("stone", 0)),
        (8, 5, ("stone", 4)), (9, 5, ("stone", 3)), (10, 5, ("stone", 1)), (11, 5, ("stone", 0)),
    ]
    for ex, ey, (rmp, idx) in ear_px:
        cv.put(ex, ey, c(rmp, idx))

    # Angular sculpted fox head & tapered muzzle (y: 6..10)
    head_spans = {
        6: (4, 10),
        7: (3, 11),
        8: (3, 11),
        9: (4, 10),
        10: (5, 9),
    }
    for y, (hx0, hx1) in head_spans.items():
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                col = c("stone", 2)
            elif x == hx1:
                col = c("stone", 0)
            elif y == 8 and x in (5, 9):
                # Serene narrow carved fox eyes
                col = c("stone", 0)
            elif y == 10 and x in (7, 8):
                # Carved dark snout tip
                col = c("stone", 0) if x == 8 else c("stone", 1)
            elif y == 6:
                col = c("cream", 5) if x <= 7 else c("stone", 5)
            elif x <= 7:
                col = c("cream", 5) if (x == 6 and y <= 9) else c("stone", 5)
            else:
                col = c("stone", 4) if x == 8 else c("stone", 3)
            cv.put(x, y, col)

    return cv.im


# ==============================================================================
# 4. master-sword-pedestal.png (48x48, 3x3 tiles)
# ==============================================================================
def build_master_sword_pedestal(R: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    # Forest floor contact shadow around circular dais
    cv.ellipse_shadow(23.5, 29.8, 22.0, 14.5, c("foliage", 0), c("moss", 0))

    # --- 1) OUTER STEPPED CIRCULAR WEATHERED STONE DAIS ---
    cx, cy_top = 23.5, 27.0
    rx_out, ry_out = 21.0, 12.8
    riser_out = 4

    # Outer vertical front stone riser (y: cy_top .. cy_top + ry_out + riser_out)
    for y in range(int(cy_top), 45):
        for x in range(2, 46):
            # Check if (x, y - dy) falls inside outer ellipse for front riser thickness
            nx = (x - cx) / rx_out
            if abs(nx) > 1.0:
                continue
            y_rim = cy_top + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y_rim < y <= y_rim + riser_out:
                depth = y - y_rim
                # Front stepped notch in center (x: 19..28)
                is_joint = int(round(x)) in (8, 15, 19, 28, 33, 40)
                if depth > riser_out - 1.0:
                    col = c("stone", 0)
                elif is_joint:
                    col = c("stone", 1) if x < 24 else c("stone", 0)
                elif 19 <= x <= 28 and depth < 2.2:
                    col = c("stone", 5) if depth < 1.2 else c("stone", 3)
                elif x < 20:
                    col = c("stone", 3) if depth < 2.2 else c("stone", 2)
                elif x < 31:
                    col = c("stone", 2) if depth < 2.4 else c("stone", 1)
                else:
                    col = c("stone", 1)
                cv.put(x, y, col)

    # Outer 3/4 top circular stone ring pavement
    for y in range(13, 41):
        for x in range(2, 46):
            nx = (x - cx) / rx_out
            ny = (y - cy_top) / ry_out
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            ang = math.atan2(ny, nx)
            # Radial masonry slab joints every ~40 degrees
            sector = (ang + math.pi) / (2.0 * math.pi) * 10.0
            is_radial_seam = abs(sector - round(sector)) < 0.045 and r2 > 0.48
            if r2 > 0.92:
                col = c("stone", 1) if ny < 0 else (c("cream", 4) if nx < 0.1 else c("stone", 4))
            elif is_radial_seam:
                col = c("stone", 2) if nx < 0.2 else c("stone", 1)
            else:
                light = -0.55 * nx - 0.45 * ny
                h = _hash2d(x // 2, y // 2, 43)
                if h < 0.24 and r2 > 0.56:
                    # Dappled emerald moss patches on outer stone ring
                    col = c("moss", 4) if light > 0.1 else (c("moss", 3) if light > -0.2 else c("moss", 2))
                elif light > 0.25:
                    col = c("cream", 4) if (x + y) % 5 != 0 else c("stone", 6)
                elif light > -0.05:
                    col = c("stone", 5) if (x // 3 + y // 2) % 2 == 0 else c("flagstone", 5)
                elif light > -0.30:
                    col = c("stone", 4)
                else:
                    col = c("stone", 3) if h > 0.5 else c("flagstone", 3)
            cv.put(x, y, col)

    # --- 2) INNER RAISED TRIFORCE SANCTUARY DAIS ---
    cy_in = 24.8
    rx_in, ry_in = 14.5, 8.8
    riser_in = 3

    # Inner front stone riser
    for y in range(int(cy_in), 38):
        for x in range(8, 40):
            nx = (x - cx) / rx_in
            if abs(nx) > 1.0:
                continue
            y_rim = cy_in + ry_in * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y_rim < y <= y_rim + riser_in:
                depth = y - y_rim
                if depth > riser_in - 0.95:
                    col = c("stone", 1) if x < 24 else c("stone", 0)
                elif int(round(x)) in (14, 20, 27, 33):
                    col = c("stone", 1)
                elif x < 21:
                    col = c("stone", 4) if depth < 1.6 else c("stone", 3)
                elif x < 28:
                    col = c("stone", 3) if depth < 1.6 else c("stone", 2)
                else:
                    col = c("stone", 2) if depth < 1.5 else c("stone", 1)
                cv.put(x, y, col)

    # Inner 3/4 top circular sanctuary floor
    for y in range(15, 35):
        for x in range(9, 39):
            nx = (x - cx) / rx_in
            ny = (y - cy_in) / ry_in
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if r2 > 0.89:
                col = c("stone", 2) if ny < -0.2 else (c("cream", 5) if nx < 0.2 else c("stone", 5))
            else:
                light = -0.5 * nx - 0.45 * ny
                if light > 0.20:
                    col = c("stone", 6) if (x + y) % 4 != 0 else c("cream", 5)
                elif light > -0.15:
                    col = c("stone", 5)
                else:
                    col = c("stone", 4) if nx < 0.4 else c("flagstone", 4)
            cv.put(x, y, col)

    # --- 3) WEATHERED TRIFORCE RELIEF ETCHED INTO INNER SANCTUARY FLOOR ---
    def draw_flat_triforce_tri(tcx: int, ty_top: int, rows: int) -> None:
        for r in range(rows):
            y = ty_top + r
            hw = r + 1
            for x in range(tcx - hw, tcx + hw + 1):
                if x in (tcx - hw, tcx + hw) or r == rows - 1:
                    cv.put(x, y, c("yellow", 4) if x <= tcx else c("straw", 4))
                else:
                    cv.put(x, y, c("cream", 5) if r == 1 else c("yellow", 3))
        # Carved dark outline groove on bottom edge for relief read
        cv.hline(tcx - rows, tcx + rows, ty_top + rows, c("stone", 2))

    # Lower-left & lower-right Triforce triangles flanking the central sword block on the dais floor
    draw_flat_triforce_tri(17, 25, 3)
    draw_flat_triforce_tri(30, 25, 3)
    # Front-center sacred triangle emblem on the forecourt slab
    draw_flat_triforce_tri(24, 28, 3)

    # --- 4) CENTRAL SLANTED SACRED PEDESTAL BLOCK & CEREMONIAL SLOT / HILT GLEAM ---
    # Ambient shadow around central stone altar block
    cv.ellipse_shadow(23.5, 25.0, 7.6, 3.4, c("stone", 1), c("concrete", 2))

    # Tapered hexagonal stone pedestal block (x: 17..30, y: 15..25)
    # Slanted 3/4 top face (y: 15..19, x: 18..29)
    top_rows = {
        15: (20, 27),
        16: (19, 28),
        17: (18, 29),
        18: (18, 29),
        19: (19, 28),
    }
    for y, (tx0, tx1) in top_rows.items():
        for x in range(tx0, tx1 + 1):
            if x in (tx0, tx1) or y == 15:
                col = c("stone", 2) if (y == 15 or x == tx1) else c("cream", 5)
            elif y == 19:
                col = c("cream", 6) if x <= 24 else c("cream", 4)
            else:
                col = c("cream", 5) if x <= 23 else c("kinari", 4)
            cv.put(x, y, col)

    # Front & angled side bevels of central pedestal block (y: 20..25, x: 17..30)
    body_rows = {
        20: (18, 29),
        21: (18, 29),
        22: (17, 30),
        23: (17, 30),
        24: (17, 30),
        25: (18, 29),
    }
    for y, (bx0, bx1) in body_rows.items():
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                col = c("stone", 2)
            elif x == bx1 or y == 25:
                col = c("stone", 0)
            elif x <= 20:
                # Sunlit NW angled facet
                col = c("stone", 5) if y <= 22 else c("kinari", 3)
            elif x >= 27:
                # Shaded NE/SE angled facet
                col = c("concrete", 2) if y <= 22 else c("stone", 1)
            else:
                # Front ceremonial face with golden Triforce/wing engraving
                if y == 21 and x in (23, 24):
                    col = c("yellow", 5)
                elif y == 22 and 22 <= x <= 25:
                    col = c("yellow", 4) if x in (22, 25) else c("straw", 2)
                elif y == 23 and 21 <= x <= 26:
                    col = c("cream", 4) if x in (21, 23, 24, 26) else c("stone", 3)
                else:
                    col = c("stone", 4) if x <= 23 else c("stone", 3)
            cv.put(x, y, col)

    # Slender Ceremonial Stone Sword Slot & Sacred Cyan/Gold Hilt Gleam in the center!
    # Recessed dark blade slot on top slanted plane (x: 21..26, y: 17)
    cv.hline(21, 26, 17, c("ink", 0))
    cv.put(20, 17, c("stone", 2))
    cv.put(27, 17, c("stone", 2))
    cv.hline(22, 25, 18, c("glass", 4))

    # Ethereal sacred sanctuary light & slender hilt/slot gleam rising from the slot (y: 8..17, x: 21..26)
    gleam_px = [
        (23, 17, ("white", 6)), (24, 17, ("glass", 6)),
        (22, 16, ("teal", 5)), (23, 16, ("white", 6)), (24, 16, ("white", 6)), (25, 16, ("glass", 5)),
        (23, 15, ("glass", 6)), (24, 15, ("teal", 5)),
        # Crisp sacred winged cross-gleam flare at y=13..14 (echoing a hallowed sword-hilt light!)
        (20, 13, ("blue", 4)), (21, 13, ("glass", 5)), (22, 13, ("teal", 5)), (23, 13, ("white", 6)),
        (24, 13, ("yellow", 5)), (25, 13, ("teal", 5)), (26, 13, ("glass", 5)), (27, 13, ("blue", 3)),
        (23, 14, ("white", 6)), (24, 14, ("glass", 6)),
        (23, 12, ("white", 6)), (24, 12, ("yellow", 5)),
        (23, 11, ("glass", 6)), (24, 11, ("teal", 5)),
        (23, 10, ("teal", 5)), (24, 10, ("glass", 4)),
        (23, 9, ("glass", 5)),
    ]
    for gx, gy, (rmp, idx) in gleam_px:
        cv.put(gx, gy, c(rmp, idx))

    # --- 5) DAPPLED EMERALD MOSS CUSHIONS & SILENT PRINCESS CYAN BLOSSOMS ---
    moss_clusters = [
        (17, 23, ("foliage", 4)), (18, 24, ("green", 3)), (19, 24, ("moss", 3)),
        (29, 23, ("foliage", 3)), (30, 24, ("midori", 3)),
        (7, 21, ("foliage", 5)), (8, 21, ("green", 4)), (6, 22, ("foliage", 3)), (7, 22, ("moss", 4)),
        (39, 22, ("foliage", 4)), (40, 22, ("green", 3)), (40, 23, ("foliage", 2)), (41, 23, ("moss", 3)),
        (10, 34, ("foliage", 4)), (11, 35, ("green", 3)), (12, 35, ("moss", 3)), (11, 36, ("foliage", 2)),
        (35, 34, ("green", 3)), (36, 35, ("foliage", 3)), (37, 35, ("midori", 2)), (36, 36, ("moss", 2)),
    ]
    for mx, my, (rmp, idx) in moss_clusters:
        cv.put(mx, my, c(rmp, idx))

    def plant_silent_princess(fx: int, fy: int) -> None:
        # Dark emerald leaves at base
        cv.put(fx - 1, fy + 1, c("foliage", 2))
        cv.put(fx, fy + 1, c("green", 3))
        cv.put(fx + 1, fy + 1, c("foliage", 3))
        # Luminous cyan-blue & white star petals + golden stamen center
        cv.put(fx, fy, c("yellow", 5))
        cv.put(fx - 1, fy, c("white", 6))
        cv.put(fx + 1, fy, c("teal", 5))
        cv.put(fx, fy - 1, c("white", 6))
        cv.put(fx + 1, fy - 1, c("blue", 5))

    for fx, fy in [(6, 26), (12, 17), (35, 17), (41, 26), (13, 37), (34, 37)]:
        plant_silent_princess(fx, fy)

    return cv.im


# ==============================================================================
# 5. stone-brazier-bowl.png (16x16, 1x1 tile)
# ==============================================================================
def build_stone_brazier_bowl(R: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixCanvas(16, 16, R)
    c = cv.c

    # Grounded shadow beneath stone pedestal foot
    cv.hline(3, 12, 14, c("asphalt", 0))
    cv.hline(4, 11, 15, c("kuro", 0))

    # --- 1) CARVED ANCIENT STONE PEDESTAL FOOT & FLARED BOWL (y: 7..14, x: 2..13) ---
    # Footed base (y: 12..14, x: 4..11)
    cv.hline(4, 11, 14, c("stone", 0))
    for x in range(4, 12):
        cv.put(x, 13, c("stone", 0) if x in (4, 11) else (c("stone", 4) if x <= 7 else c("stone", 2)))
    for x in range(5, 11):
        cv.put(x, 12, c("stone", 1) if x in (5, 10) else (c("stone", 3) if x <= 7 else c("stone", 1)))

    # Flared carved stone fire basin (y: 8..11, x: 2..13)
    bowl_spans = {
        8: (2, 13),
        9: (2, 13),
        10: (3, 12),
        11: (4, 11),
    }
    for y, (bx0, bx1) in bowl_spans.items():
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                col = c("stone", 2) if y <= 9 else c("stone", 1)
            elif x == bx1:
                col = c("stone", 0)
            elif y == 8:
                # Warm firelight kissing the thick carved stone lip!
                if x in (3, 4):
                    col = c("cream", 5)
                elif 5 <= x <= 10:
                    col = c("orange", 4) if x <= 7 else c("rooftile", 4)
                else:
                    col = c("stone", 4)
            elif y == 11:
                col = c("stone", 2) if x <= 7 else c("stone", 1)
            else:
                # Fluted vertical stone ribs on bowl exterior
                if x in (5, 8, 10):
                    col = c("stone", 2) if x >= 8 else c("stone", 3)
                elif x < 7:
                    col = c("stone", 5) if y == 9 else c("stone", 4)
                else:
                    col = c("stone", 3) if y == 9 else c("stone", 2)
            cv.put(x, y, col)

    # Small weathered moss fleck on left stone rim + glowing charcoal bed (y=7..8)
    cv.put(3, 10, c("moss", 3))
    cv.put(4, 10, c("foliage", 3))
    cv.hline(3, 12, 7, c("stone", 1))
    cv.hline(4, 11, 7, c("darkwood", 1))
    cv.put(5, 7, c("red", 3))
    cv.put(10, 7, c("red", 2))

    # --- 2) BLAZING GOLDEN-ORANGE MULTI-TONGUED FLAME (y: 1..7, x: 4..11) ---
    flame_px = [
        # Base roaring flame bed (y=7)
        (4, 7, ("red", 3)), (5, 7, ("orange", 4)), (6, 7, ("yellow", 5)),
        (7, 7, ("white", 6)), (8, 7, ("white", 6)), (9, 7, ("yellow", 5)),
        (10, 7, ("orange", 3)), (11, 7, ("red", 2)),
        # Row y=6
        (4, 6, ("red", 3)), (5, 6, ("orange", 4)), (6, 6, ("yellow", 5)),
        (7, 6, ("white", 6)), (8, 6, ("cream", 6)), (9, 6, ("yellow", 4)),
        (10, 6, ("orange", 3)), (11, 6, ("red", 3)),
        # Row y=5
        (4, 5, ("orange", 3)), (5, 5, ("orange", 5)), (6, 5, ("yellow", 5)),
        (7, 5, ("yellow", 5)), (8, 5, ("yellow", 4)), (9, 5, ("orange", 4)),
        (10, 5, ("red", 4)),
        # Row y=4 (split dancing licks)
        (5, 4, ("red", 4)), (6, 4, ("orange", 5)), (7, 4, ("yellow", 5)),
        (8, 4, ("orange", 4)), (9, 4, ("orange", 3)), (10, 4, ("red", 3)),
        # Row y=3
        (5, 3, ("orange", 3)), (6, 3, ("orange", 4)), (7, 3, ("yellow", 5)),
        (8, 3, ("orange", 4)), (9, 3, ("red", 3)),
        # Row y=2
        (6, 2, ("red", 4)), (7, 2, ("orange", 5)), (8, 2, ("orange", 3)),
        # Row y=1 apex tongue + rising spark
        (7, 1, ("orange", 4)), (10, 2, ("yellow", 5)), (4, 2, ("orange", 4)),
    ]
    for fx, fy, (rmp, idx) in flame_px:
        cv.put(fx, fy, c(rmp, idx))

    return cv.im


# ==============================================================================
# 6. wooden-windmill-tower.png (48x80, 3x5 tiles)
# ==============================================================================
def build_wooden_windmill_tower(R: dict[str, list[RGBA]]) -> Image.Image:
    cv = PixCanvas(48, 80, R)
    c = cv.c

    # Grounded pastoral shadow around cobblestone base & garden shrubs
    cv.ellipse_shadow(24.5, 74.5, 17.5, 4.2, c("kuro", 0), c("foliage", 0))

    # --- 1) BATTERED HATENO COBBLESTONE FOUNDATION TOWER BASE (y: 55..76) ---
    for y in range(55, 77):
        t = (y - 55) / 21.0
        hw = int(round(10.5 + 2.5 * t))  # widens from hw=10..11 at y=55 to hw=13 at y=76
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            dx = (x - 23.5) / max(1.0, hw)
            if x == x0:
                col = c("stone", 1)
            elif x == x1 or y == 76:
                col = c("stone", 0)
            elif y == 55:
                # Stone drip-ledge cornice below timber sill
                col = c("cream", 4) if dx < 0.1 else (c("stone", 4) if dx < 0.5 else c("stone", 2))
            else:
                # Courser cobblestone blocks (brick-staggered courses every 3px)
                course = (y - 56) // 3
                in_row = (y - 56) % 3
                stagger = 2 if (course % 2 == 1) else 0
                is_mortar_h = (in_row == 0)
                is_mortar_v = ((x + stagger) % 5 == 0)
                if is_mortar_h or is_mortar_v:
                    col = c("stone", 2) if dx < 0.0 else c("stone", 1)
                else:
                    h = _hash2d((x + stagger) // 5, course, 71)
                    if dx < -0.35:
                        col = c("stone", 6) if (in_row == 1 and h > 0.4) else c("stone", 5)
                    elif dx < 0.20:
                        col = c("flagstone", 5) if h < 0.45 else c("stone", 4)
                    elif dx < 0.62:
                        col = c("stone", 3) if h < 0.5 else c("flagstone", 3)
                    else:
                        col = c("stone", 2) if in_row == 1 else c("stone", 1)
            cv.put(x, y, col)

    # Arched Heavy Timber Mill Doorway (x: 19..28, y: 63..76)
    for y in range(63, 76):
        arch_in = 2 if y == 63 else (1 if y == 64 else 0)
        dx0, dx1 = 19 + arch_in, 28 - arch_in
        for x in range(dx0, dx1 + 1):
            if x in (dx0, dx1) or y == 63 or (y == 64 and x in (dx0 + 1, dx1 - 1)):
                # Dressed pale limestone Voussoir door arch surround
                col = c("cream", 4) if x < 24 else c("stone", 3)
            elif x in (dx0 + 1, dx1 - 1) or y == 64:
                col = c("wood", 1)
            else:
                # Vertical oak door planks + iron strap hinges
                if y in (67, 72) and x in (21, 22, 23):
                    col = c("steel", 3) if x < 23 else c("steel", 4)
                elif y == 70 and x == 26:
                    col = c("yellow", 4)  # brass door ring
                elif x == 24:
                    col = c("wood", 1)
                else:
                    col = c("cedar", 3) if x < 24 else c("wood", 3)
            cv.put(x, y, col)
    # Stone threshold step in front of mill door
    cv.hline(18, 29, 76, c("stone", 5))
    cv.hline(18, 29, 77, c("stone", 1))

    # --- 2) TAPERED WHITEWASHED PLASTER & TIMBER-FRAMED TOWER BODY (y: 28..54) ---
    for y in range(28, 55):
        t = (y - 28) / 26.0
        hw = int(round(8.5 + 2.0 * t))  # widens from hw=8..9 at eaves (y=28) to hw=10..11 at y=54
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            dx = (x - 23.5) / max(1.0, hw)
            # Horizontal timber ring beams at y=28..29, y=41..42, y=53..54
            is_ring_beam = y in (28, 29, 41, 42, 53, 54)
            # Vertical timber corner & mid posts
            is_post = x in (x0 + 1, x1 - 1) or (x in (19, 28) and not is_ring_beam)
            # Diagonal timber braces in upper & lower plaster bays
            brace_u = (30 <= y <= 40) and (
                abs((x - (x0 + 2)) - (y - 30) * 0.5) < 0.7
                or abs(((x1 - 2) - x) - (y - 30) * 0.5) < 0.7
            )
            if x == x0:
                col = c("wood", 1) if is_ring_beam else c("stone", 2)
            elif x == x1:
                col = c("wood", 0) if is_ring_beam else c("stone", 0)
            elif y <= 30 and not is_ring_beam:
                # Deep eaves shadow cast onto top of whitewashed plaster
                col = c("stone", 3) if dx < 0.1 else c("stone", 2)
            elif is_ring_beam or is_post or brace_u:
                if y in (28, 41, 53) and dx < 0.25:
                    col = c("cedar", 4)
                elif dx < -0.2:
                    col = c("cedar", 3)
                elif dx < 0.35:
                    col = c("wood", 3)
                else:
                    col = c("wood", 1)
            else:
                # Warm Hateno whitewashed stucco cylinder shading
                if dx < -0.38:
                    col = c("cream", 6) if (x + y) % 5 != 0 else c("white", 6)
                elif dx < 0.15:
                    col = c("cream", 5) if (y % 4 != 0) else c("kinari", 5)
                elif dx < 0.55:
                    col = c("kinari", 3) if (x + y) % 4 != 0 else c("cream", 3)
                else:
                    col = c("stone", 3)
            cv.put(x, y, col)

    # Small timber-framed loft window (x: 22..25, y: 45..50)
    cv.rect(21, 45, 26, 50, c("wood", 2))
    cv.hline(21, 26, 50, c("cedar", 4))
    cv.rect(22, 46, 25, 49, c("glass", 1))
    cv.put(22, 46, c("glass", 4))
    cv.put(23, 47, c("glass", 3))

    # Pastoral Hateno touches at mill base: flour sack / wooden barrel (left) & flowering bush (right)
    # Wooden grain barrel (x: 8..12, y: 69..75)
    for y in range(69, 76):
        for x in range(8, 13):
            if x in (8, 12) or y in (69, 75):
                col = c("wood", 1) if (x == 12 or y == 75) else c("cedar", 4)
            elif y in (71, 73):
                col = c("steel", 3) if x < 11 else c("steel", 1)
            else:
                col = c("cedar", 4) if x <= 9 else c("wood", 3)
            cv.put(x, y, col)
    # Lush Hateno flowering shrub at right base (x: 35..41, y: 70..76)
    shrub = [
        (36, 71, ("foliage", 5)), (37, 70, ("green", 4)), (38, 71, ("foliage", 4)), (39, 72, ("green", 3)),
        (35, 72, ("foliage", 4)), (36, 72, ("green", 3)), (37, 72, ("foliage", 3)), (38, 72, ("foliage", 3)),
        (35, 73, ("foliage", 3)), (36, 73, ("foliage", 2)), (37, 73, ("green", 2)), (39, 73, ("foliage", 2)), (40, 73, ("foliage", 2)),
        (36, 74, ("foliage", 1)), (37, 74, ("foliage", 1)), (38, 74, ("foliage", 1)), (39, 74, ("foliage", 0)),
        (36, 71, ("yellow", 5)), (38, 72, ("pink", 5)), (39, 71, ("white", 6)),
    ]
    for sx, sy, (rmp, idx) in shrub:
        cv.put(sx, sy, c(rmp, idx))

    # --- 3) PEAKED TEAL/SLATE CONICAL SHINGLE ROOF & WEATHERVANE FINIAL (y: 9..28) ---
    for y in range(13, 29):
        t = (y - 13) / 15.0
        hw = int(round(1.0 + 10.5 * (t ** 0.86)))
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            dx = (x - 23.5) / max(1.0, hw)
            shingle_row = (y - 13) % 3 == 0
            stagger = ((y - 13) // 3) % 2
            shingle_seam = ((x + stagger * 2) % 4 == 0) and y > 16
            if y == 28:
                # Crisp dark roof eave trim
                col = c("tile", 0) if dx > 0.1 else c("teal", 1)
            elif x == x0:
                col = c("teal", 3) if y < 22 else c("tile", 3)
            elif x == x1:
                col = c("tile", 0)
            elif shingle_row and y > 15:
                col = c("teal", 1) if dx < 0.1 else c("tile", 0)
            elif dx < -0.35:
                col = c("teal", 4) if not shingle_seam else c("teal", 3)
            elif dx < 0.08:
                col = c("tile", 4) if not shingle_seam else c("teal", 2)
            elif dx < 0.50:
                col = c("teal", 2) if not shingle_seam else c("tile", 1)
            else:
                col = c("tile", 1) if not shingle_seam else c("tile", 0)
            cv.put(x, y, col)

    # Wrought-iron roof spire & golden weathervane finial (y: 8..13, x: 22..26)
    cv.vline(23, 8, 13, c("steel", 3))
    cv.vline(24, 9, 13, c("steel", 1))
    cv.put(23, 8, c("yellow", 5))
    cv.hline(21, 26, 10, c("yellow", 4))
    cv.put(21, 10, c("yellow", 5))

    # Projecting timber axle dormer housing under roof peak (x: 20..27, y: 22..28)
    for y in range(22, 29):
        hw = min(4, y - 20)
        for x in range(24 - hw, 24 + hw):
            if y == 22 or x in (24 - hw, 23 + hw):
                cv.put(x, y, c("wood", 1) if x >= 24 else c("cedar", 4))
            else:
                cv.put(x, y, c("cedar", 3) if x < 24 else c("wood", 2))

    # --- 4) BROAD DIAGONAL WOODEN LATTICE WINDMILL SAILS WITH WARM CREAM CLOTH PANELS ---
    # Centered on rotor hub (hcx=23.5, hcy=27.0), 4 broad sails at exact 45-degree diagonals
    hcx, hcy = 23.5, 27.0
    inv_s2 = 1.0 / math.sqrt(2.0)

    # 4 Diagonal Blades: (dir_x, dir_y, perp_x, perp_y, sunlit_cloth)
    # Consistent clockwise aerodynamic pinwheel handedness!
    blades = [
        (-1, -1, +1, -1, True),   # NW blade (cloth trails on upper-right side of spar)
        (+1, -1, +1, +1, True),   # NE blade (cloth trails on lower-right side of spar)
        (+1, +1, -1, +1, False),  # SE blade (cloth trails on lower-left side of spar)
        (-1, +1, -1, -1, True),   # SW blade (cloth trails on upper-left side of spar)
    ]

    # Subtle cast shadow onto whitewashed tower where lower SW & SE sails pass in front
    for y in range(29, 54):
        for x in range(14, 34):
            for dx, dy, px_dir, py_dir, _ in blades[2:]:
                rx = (x - 1.5) - hcx
                ry = (y - 2.0) - hcy
                u = (rx * dx + ry * dy) * inv_s2
                v = (rx * px_dir + ry * py_dir) * inv_s2
                if 3.5 <= u <= 23.5 and -0.8 <= v <= 6.4:
                    cur = cv.get(x, y)
                    if cur in (c("cream", 6), c("white", 6), c("cream", 5), c("kinari", 5)):
                        cv.put(x, y, c("kinari", 3))

    # Analytical gap-free (u, v) rasterization of broad wooden lattice + warm cream cloth panels
    for dx, dy, px_dir, py_dir, is_upper_lit in blades:
        for y in range(2, 54):
            for x in range(1, 47):
                rx = x - hcx
                ry = y - hcy
                u = (rx * dx + ry * dy) * inv_s2
                v = (rx * px_dir + ry * py_dir) * inv_s2

                # 1) Main heavy oak diagonal spar: u in [2.0, 24.5], v in [-0.85, 0.85]
                if 2.0 <= u <= 24.5 and -0.85 <= v <= 0.85:
                    if v < 0.0 and dy < 0:
                        col = c("cedar", 4)
                    elif v < 0.15:
                        col = c("wood", 3) if is_upper_lit else c("wood", 2)
                    else:
                        col = c("wood", 1)
                    cv.put(x, y, col)

                # 2) Broad trailing wooden lattice frame & billowing warm cream cloth panels:
                #    u in [5.2, 23.4] (4 distinct panel bays!), v in [0.85, 6.35] (5.5px broad!)
                elif 5.2 <= u <= 23.4 and 0.85 < v <= 6.35:
                    is_heel_or_tip = (u < 6.05) or (u > 22.55)
                    is_outer_rail = (v > 5.45)
                    is_cross_batten = (
                        abs(u - 10.4) < 0.48
                        or abs(u - 14.7) < 0.48
                        or abs(u - 19.0) < 0.48
                    )
                    is_mid_stringer = (3.05 <= v <= 3.65)

                    if is_outer_rail or is_heel_or_tip:
                        col = c("wood", 1) if (dy > 0 and is_outer_rail) else (
                            c("cedar", 3) if is_upper_lit else c("wood", 2)
                        )
                    elif is_cross_batten or is_mid_stringer:
                        col = c("cedar", 4) if (is_upper_lit and v < 3.8) else c("wood", 3)
                    else:
                        # Smooth billowing warm cream linen cloth panel inside each lattice cell!
                        cell_pos = ((u - 6.0) % 4.3) / 4.3
                        billow = 0.25 * math.sin(cell_pos * math.pi)
                        shade = (1.0 - (v - 0.85) / 5.5) * 0.55 + (0.25 if is_upper_lit else -0.05) + billow
                        if shade > 0.72:
                            col = c("cream", 6)
                        elif shade > 0.46:
                            col = c("cream", 5)
                        elif shade > 0.24:
                            col = c("cream", 4)
                        else:
                            col = c("kinari", 3) if not is_upper_lit else c("straw", 4)
                    cv.put(x, y, col)

    # Central Oak & Wrought-Iron Rotor Hub Boss (cx=23.5, cy=27.0)
    for y in range(25, 30):
        for x in range(21, 27):
            d = math.hypot(x - 23.5, y - 27.0)
            if d <= 2.6:
                if d > 1.8:
                    col = c("wood", 1) if y >= 27 else c("steel", 2)
                elif x <= 23 and y <= 27:
                    col = c("yellow", 5) if (x == 23 and y == 26) else c("steel", 4)
                else:
                    col = c("steel", 3)
                cv.put(x, y, col)

    return cv.im


# ==============================================================================
# 4x Zoomed Meadow Showcase QA Sheet (`r2_b4_sacred_4x.png`)
# ==============================================================================
def build_qa_sheet_4x(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders all 6 sacred & open-world hero landmarks + 24x32 adventurer on meadow grass at 4x."""
    sw, sh = 272, 168
    scene = Image.new("RGBA", (sw, sh), CLEAR)
    R = load_ramps(PALETTE_PATH)

    # Low-contrast clustered Hyrule meadow grass backdrop
    c_g0, c_g1, c_g2, c_gm = R["lawn"][2], R["lawn"][3], R["lawn"][4], R["moss"][3]
    for y in range(0, sh, 2):
        for x in range(0, sw, 3):
            h = _hash2d(x // 3, y // 2, 137)
            col = c_g0 if h < 0.20 else (c_g1 if h < 0.72 else (c_g2 if h < 0.88 else c_gm))
            for dy in range(2):
                for dx in range(3):
                    if x + dx < sw and y + dy < sh:
                        scene.putpixel((x + dx, y + dy), col)

    def paste_sp(sp: Image.Image, x: int, y: int) -> None:
        scene.alpha_composite(sp, (x, y))

    # Layout:
    # Left: Great Fairy Fountain 64x64 (x=10, y=14) + Master Sword Pedestal 48x48 below/center-left (x=18, y=98)
    # Center: Grand Goddess Statue 48x64 (x=92, y=14) + 24x32 Adventurer (x=148, y=42)
    #         + Fox Shrine Statue 16x32 (x=96, y=108) + Stone Brazier Bowl 16x16 (x=128, y=124)
    #         + 2nd scale reference Adventurer near Windmill & Pedestal (x=162, y=112)
    # Right: Hateno Wooden Windmill Tower 48x80 (x=204, y=14)
    paste_sp(sprites["great-fairy-fountain-bud.png"], 10, 14)
    paste_sp(sprites["goddess-statue-grand.png"], 92, 14)
    paste_sp(sprites["wooden-windmill-tower.png"], 204, 14)

    paste_sp(sprites["master-sword-pedestal.png"], 22, 102)
    paste_sp(sprites["fox-shrine-statue.png"], 98, 114)
    paste_sp(sprites["stone-brazier-bowl.png"], 134, 130)

    if CHARSET_PATH.is_file():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero = charset.crop((24, 64, 48, 96))  # 24x32 front-standing RPG character
        paste_sp(hero, 152, 44)
        paste_sp(hero, 170, 114)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed = scene.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)
    zoomed.save(out_path, format="PNG")


def main() -> None:
    R = load_ramps(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("great-fairy-fountain-bud.png", build_great_fairy_fountain_bud),
        ("goddess-statue-grand.png", build_goddess_statue_grand),
        ("fox-shrine-statue.png", build_fox_shrine_statue),
        ("master-sword-pedestal.png", build_master_sword_pedestal),
        ("stone-brazier-bowl.png", build_stone_brazier_bowl),
        ("wooden-windmill-tower.png", build_wooden_windmill_tower),
    ]

    sprites: dict[str, Image.Image] = {}
    all_ok = True
    print("=== Wild-Frontier Wave 1 — R2 Batch 4 (Sacred & Open-World Landmarks) ===")
    for filename, fn in builders:
        im = fn(R)
        out_p = OUT_DIR / filename
        im.save(out_p, format="PNG")
        sprites[filename] = im

        rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"  {filename:30s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"blk={rep.pure_black_pixels} | adj_dL={rep.adj_oklab_dl:5.2f} | {status}"
        )
        if not rep.ok:
            all_ok = False

    build_qa_sheet_4x(sprites, QA_SHEET_PATH)
    print(f"\n4x QA Sheet -> {QA_SHEET_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
