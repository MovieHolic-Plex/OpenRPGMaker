#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Modern Objects 2000 — Batch c15_b10 (스포츠·오락·파티 소품 비네트 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, pure_black=0)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


PAL = load_palette()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = PAL[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


class Canvas:
    def __init__(self, tiles_w: int, tiles_h: int) -> None:
        self.w = tiles_w * 16
        self.h = tiles_h * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.p(x, y, col)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c15-gym-bag-shaker (2x1 = 32x16, Class C)
#    Navy sporty duffel bag, protein shaker bottle, jump rope, rolled towel
# ---------------------------------------------------------------------------
def gen_gym_bag_shaker() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 1)

    # Ground contact shadows (lower-right biased, opaque dark floor slate)
    sh = C("pavement", 0)
    cv.hline(3, 19, 14, sh)
    cv.hline(4, 20, 15, sh)
    cv.hline(20, 26, 13, sh)
    cv.hline(23, 30, 14, sh)

    # --- Sporty Navy Cylindrical Duffel Bag (x=2..18, y=3..14) ---
    # Bag main silhouette & end caps (3/4 barrel duffel)
    cv.rect(4, 4, 16, 13, C("navy", 2))
    cv.rect(3, 5, 17, 12, C("navy", 2))
    cv.vline(2, 6, 11, C("kuro", 1))   # left dark mesh pocket end-cap
    cv.vline(18, 6, 11, C("navy", 0))  # right end outline

    # 3/4 Top barrel curvature (y=4..7)
    cv.hline(4, 16, 3, C("navy", 0))
    cv.hline(4, 16, 4, C("navy", 4))
    cv.hline(3, 17, 5, C("navy", 5))
    cv.hline(3, 17, 6, C("navy", 3))
    cv.hline(3, 17, 7, C("navy", 3))
    # Top zipper track + metallic sliders
    cv.hline(5, 15, 5, C("kuro", 1))
    cv.p(9, 5, C("steel", 5))
    cv.p(10, 5, C("white", 6))
    cv.p(11, 5, C("steel", 4))

    # Front cylinder shading (y=8..13)
    cv.hline(3, 17, 8, C("navy", 3))
    cv.hline(3, 17, 9, C("navy", 2))
    cv.hline(3, 17, 10, C("navy", 2))
    cv.hline(3, 17, 11, C("navy", 1))
    cv.hline(3, 17, 12, C("navy", 1))
    cv.hline(4, 16, 13, C("navy", 0))

    # Left mesh end-pocket texture + red pull tab
    cv.vline(3, 6, 11, C("kuro", 2))
    cv.p(3, 7, C("kuro", 4))
    cv.p(3, 9, C("kuro", 4))
    cv.p(2, 7, C("red", 3))

    # Sporty white & sky-blue vertical/angled athletic stripes
    for y in range(4, 13):
        col_w = C("white", 6) if y <= 7 else (C("white", 4) if y <= 10 else C("white", 2))
        cv.p(6, y, col_w)
        cv.p(14, y, col_w)

    # Front zipper pocket & tiny sport logo badge
    cv.hline(8, 12, 9, C("navy", 0))
    cv.p(8, 10, C("yellow", 4))
    cv.p(10, 10, C("white", 5))
    cv.p(11, 10, C("red", 4))

    # Twin black nylon webbing straps & arched carry handle on top
    for sx in (7, 13):
        for y in range(4, 13):
            cv.p(sx, y, C("kuro", 2) if y <= 8 else C("kuro", 1))
    # Top handle arch
    cv.hline(8, 12, 2, C("kuro", 1))
    cv.p(7, 3, C("kuro", 2))
    cv.p(13, 3, C("kuro", 1))
    cv.hline(9, 11, 2, C("red", 3))  # padded red handle wrap!

    # --- Rolled Mint/White Workout Towel tucked front-right (x=12..19, y=10..14) ---
    cv.rect(13, 10, 18, 13, C("teal", 4))
    cv.hline(13, 18, 10, C("teal", 5))
    cv.hline(13, 18, 13, C("teal", 2))
    cv.vline(12, 11, 13, C("teal", 1))
    # Spiral rolled end on right (x=18..19)
    cv.p(18, 11, C("white", 5))
    cv.p(18, 12, C("teal", 2))
    cv.p(19, 11, C("teal", 3))
    cv.p(19, 12, C("teal", 1))
    # White towel band stripe
    cv.vline(15, 10, 13, C("white", 6))

    # --- Protein Shaker Bottle standing upright (x=20..24, y=2..12) ---
    # Flip cap & spout (y=2..4)
    cv.hline(21, 23, 2, C("red", 4))
    cv.p(21, 2, C("orange", 5))  # spout highlight
    cv.hline(20, 24, 3, C("kuro", 3))
    cv.hline(20, 24, 4, C("kuro", 1))
    # Translucent shaker cup body with creamy vanilla/berry shake & BlenderBall hint
    for y in range(5, 12):
        cv.p(20, y, C("glass", 2))
        cv.p(24, y, C("glass", 1))
    # Upper translucent head-space (y=5..6)
    cv.hline(21, 23, 5, C("glass", 5))
    cv.p(21, 6, C("white", 6))
    cv.p(22, 6, C("glass", 4))
    cv.p(23, 6, C("steel", 5))  # wire whisk ball glint
    # Creamy shake liquid below (y=7..11)
    for y in range(7, 12):
        cv.p(21, y, C("cream", 6) if y < 10 else C("cream", 5))
        cv.p(22, y, C("cream", 5) if y < 10 else C("cream", 4))
        cv.p(23, y, C("cream", 3))
    # Measurement tick marks on right
    cv.p(23, 7, C("blue", 2))
    cv.p(23, 9, C("blue", 2))
    cv.hline(21, 23, 12, C("glass", 1))

    # --- Coiled Jump Rope & Twin Handles on right foreground (x=24..30, y=7..14) ---
    # Bright yellow/lime speed-rope loop coiled in 3/4 ellipse
    rope_pts = [
        (26, 7, C("yellow", 4)), (27, 7, C("yellow", 5)), (28, 7, C("yellow", 4)),
        (29, 8, C("yellow", 4)), (30, 9, C("yellow", 3)), (30, 10, C("yellow", 3)),
        (29, 11, C("yellow", 4)), (28, 11, C("yellow", 5)), (27, 11, C("yellow", 4)),
        (25, 8, C("yellow", 3)), (25, 9, C("yellow", 4)),
    ]
    for rx, ry, rc in rope_pts:
        cv.p(rx, ry, rc)
    # Handle 1 (upper/back, x=24..27, y=11..12)
    cv.p(24, 11, C("red", 4))
    cv.p(25, 11, C("kuro", 3))
    cv.p(26, 12, C("kuro", 2))
    cv.p(27, 12, C("kuro", 1))
    # Handle 2 (lower/front, x=25..29, y=13..14)
    cv.p(25, 13, C("red", 4))
    cv.p(26, 13, C("red", 3))
    cv.p(27, 13, C("kuro", 3))
    cv.p(28, 13, C("kuro", 2))
    cv.p(29, 13, C("kuro", 1))

    return ("mo2k-c15-gym-bag-shaker", "C", 2, 1, cv.save("mo2k-c15-gym-bag-shaker"))


# ---------------------------------------------------------------------------
# 2. mo2k-c15-roller-skate-pr (2x1 = 32x16, Class C)
#    Pastel-pink & teal retro quad roller skates with bright wheels & wrist guards
# ---------------------------------------------------------------------------
def draw_quad_skate(cv: Canvas, ox: int, oy: int, bright: bool) -> None:
    """Draw one retro pastel-pink & teal high-top quad skate facing right in 3/4 depth."""
    p_out = C("pink", 0)
    p_sh = C("pink", 2 if bright else 1)
    p_mid = C("pink", 4 if bright else 3)
    p_hi = C("pink", 5 if bright else 4)
    t_mid = C("teal", 4 if bright else 3)
    t_hi = C("teal", 5 if bright else 4)
    t_sh = C("teal", 1)

    # High-top ankle cuff & boot shaft (width ~5px, height ~6px)
    # Top collar (teal padded cuff)
    cv.hline(ox + 1, ox + 4, oy, t_hi)
    cv.hline(ox + 1, ox + 4, oy + 1, t_mid)
    cv.p(ox, oy + 1, t_sh)
    cv.p(ox + 5, oy + 1, C("white", 6))  # tongue top peek

    # Pink leather boot shaft & vamp
    for dy in range(2, 6):
        cv.p(ox, oy + dy, p_out)
        cv.hline(ox + 1, ox + 4, oy + dy, p_mid)
        cv.p(ox + 1, oy + dy, p_hi if dy <= 4 else p_mid)
    # Forefoot toe box extending right (ox+4..ox+9, oy+4..oy+6)
    cv.hline(ox + 5, ox + 8, oy + 4, p_hi)
    cv.hline(ox + 1, ox + 9, oy + 5, p_mid)
    cv.hline(ox + 1, ox + 9, oy + 6, p_sh)
    cv.p(ox + 9, oy + 5, p_hi)
    cv.p(ox + 10, oy + 6, t_mid)  # front teal toe-stop bumper!
    cv.p(ox + 10, oy + 7, t_sh)

    # Teal retro diagonal stripe on side of boot
    cv.p(ox + 2, oy + 5, t_mid)
    cv.p(ox + 3, oy + 4, t_hi)
    cv.p(ox + 4, oy + 3, t_hi)

    # Crisp white criss-cross laces along front edge
    cv.p(ox + 5, oy + 2, C("white", 6))
    cv.p(ox + 5, oy + 3, C("white", 5))
    cv.p(ox + 6, oy + 4, C("white", 6))
    cv.p(ox + 7, oy + 4, C("white", 5))

    # Tan/wood heel & sole plate + silver aluminum skate truck (oy+7..oy+8)
    cv.hline(ox + 1, ox + 9, oy + 7, C("cedar", 4 if bright else 2))
    cv.hline(ox + 2, ox + 8, oy + 8, C("steel", 5 if bright else 3))

    # Pair of bright yellow/gold urethane quad wheels with pink hub nuts (oy+8..oy+10)
    for wx in (ox + 1, ox + 7):
        cv.rect(wx, oy + 8, wx + 2, oy + 10, C("yellow", 4 if bright else 3))
        cv.p(wx, oy + 8, C("yellow", 5 if bright else 4))
        cv.p(wx + 1, oy + 9, C("pink", 3))  # axle nut!
        cv.p(wx + 2, oy + 10, C("yellow", 1))
        cv.hline(wx, wx + 2, oy + 11, C("yellow", 0))  # crisp bottom wheel tire contour


def gen_roller_skate_pr() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 1)
    sh = C("pavement", 0)

    # Ground shadows under back skate, front skate, and wrist guards
    cv.hline(3, 13, 12, sh)
    cv.hline(11, 22, 14, sh)
    cv.hline(12, 22, 15, sh)
    cv.hline(23, 30, 14, sh)

    # Back skate (depth-offset higher & slightly darker, x=2..12, y=1..11)
    draw_quad_skate(cv, 2, 1, bright=False)

    # Front skate (depth-offset lower & brighter, x=10..20, y=3..13)
    draw_quad_skate(cv, 10, 3, bright=True)

    # --- Pair of Neon Retro Wrist Guards on right (x=22..30, y=6..13) ---
    # Back wrist guard (x=22..27, y=6..10)
    cv.rect(23, 6, 26, 9, C("kuro", 2))
    cv.hline(23, 26, 6, C("teal", 4))     # teal velcro top strap
    cv.hline(23, 26, 8, C("pink", 3))     # pink middle strap
    cv.p(24, 7, C("white", 5))            # hard white palm splint
    cv.p(25, 7, C("white", 4))
    cv.p(22, 7, C("kuro", 1))
    cv.p(27, 8, C("kuro", 0))

    # Front wrist guard (x=25..30, y=9..13)
    cv.rect(25, 9, 29, 13, C("kuro", 3))
    cv.hline(25, 29, 9, C("kuro", 1))
    cv.hline(25, 29, 10, C("teal", 5))    # bright teal strap
    cv.hline(25, 29, 12, C("pink", 4))    # pastel pink strap
    cv.hline(26, 28, 11, C("white", 6))   # glossy white splint shell
    cv.hline(25, 29, 13, C("kuro", 0))
    cv.p(30, 11, C("kuro", 1))
    cv.p(30, 12, C("kuro", 0))

    return ("mo2k-c15-roller-skate-pr", "C", 2, 1, cv.save("mo2k-c15-roller-skate-pr"))


# ---------------------------------------------------------------------------
# 3. mo2k-c15-disco-ball-hang (2x2 = 32x32, Class C)
#    Glittering faceted silver-glass ceiling disco mirrorball + cyan/magenta/gold sparkles
# ---------------------------------------------------------------------------
def gen_disco_ball_hang() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 2)

    # Ceiling motor canopy (3/4 ellipse cap at top y=0..3, x=12..19)
    cv.hline(13, 18, 0, C("kuro", 2))
    cv.hline(12, 19, 1, C("steel", 4))
    cv.p(13, 1, C("white", 6))
    cv.p(14, 1, C("steel", 6))
    cv.hline(12, 19, 2, C("kuro", 1))
    cv.hline(14, 17, 3, C("kuro", 0))
    # Chrome swivel chain (y=3..6, x=15..16)
    cv.p(15, 3, C("steel", 5))
    cv.p(16, 3, C("steel", 2))
    cv.p(15, 4, C("white", 6))
    cv.p(16, 4, C("steel", 3))
    cv.p(15, 5, C("steel", 5))
    cv.p(16, 5, C("steel", 1))
    # Top mounting eyelet collar on sphere (y=6, x=14..17)
    cv.hline(14, 17, 6, C("steel", 4))
    cv.p(14, 6, C("white", 6))

    # --- Main Faceted Mirrorball Sphere (center=(15.5, 16.5), radius=9.8) ---
    cx, cy, r = 15.5, 16.5, 9.8
    # Curated color sparkle map by (tile_row, tile_col) for cyan, magenta, gold & white mirror glints
    spark_facets: dict[tuple[int, int], tuple[int, int, int, int]] = {
        (-3, -2): C("white", 6),
        (-2, -3): C("glass", 6),
        (-2, -1): C("white", 6),
        (-2, 1): C("teal", 5),
        (-1, -3): C("teal", 4),
        (-1, -1): C("white", 6),
        (-1, 2): C("pink", 4),
        (0, -4): C("glass", 5),
        (0, -2): C("yellow", 5),
        (0, 0): C("coolwhite", 5),
        (0, 2): C("pink", 5),
        (0, 3): C("pink", 3),
        (1, -3): C("teal", 5),
        (1, -1): C("glass", 6),
        (1, 1): C("yellow", 4),
        (1, 3): C("red", 3),
        (2, -2): C("teal", 3),
        (2, 0): C("pink", 4),
        (2, 2): C("teal", 4),
        (3, -1): C("yellow", 4),
        (3, 1): C("pink", 3),
    }

    for y in range(6, 28):
        for x in range(5, 27):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r:
                continue
            # Outer 1px spherical rim outline (material-matched deep navy/steel, no #000)
            if d2 >= (r - 1.05) ** 2:
                if dx + dy < -2:
                    cv.p(x, y, C("tile", 2))
                elif dx > 2 and dy < 2:
                    cv.p(x, y, C("pink", 1))
                else:
                    cv.p(x, y, C("navy", 0))
                continue

            # Spherical latitude/longitude mirror facet grid (2x2 tiles with curved distortion)
            t_row = round(dy / 2.2)
            lat_scale = max(1.6, 2.3 * (1.0 - 0.25 * (dy / r) ** 2))
            t_col = round(dx / lat_scale)

            # Dark grout seam lines every ~2-3px to make individual square mirror tiles pop!
            is_row_seam = (y - 7) % 3 == 0
            is_col_seam = ((x + (t_row & 1)) - 6) % 3 == 0

            # Directional 3D sphere lighting (upper-left key light + club neon rim)
            illum = (-dx * 0.65 - dy * 0.75) / r  # -1..+1

            if is_row_seam or is_col_seam:
                if illum > 0.35:
                    cv.p(x, y, C("tile", 4))
                elif illum > -0.2:
                    cv.p(x, y, C("tile", 2))
                else:
                    cv.p(x, y, C("navy", 1))
            else:
                key = (t_row, t_col)
                if key in spark_facets:
                    base_c = spark_facets[key]
                    # Top-left pixel of facet gets an extra bright specular hot-spot
                    if (x % 3 == 1) and (y % 3 == 1) and illum > -0.1:
                        cv.p(x, y, C("white", 6))
                    else:
                        cv.p(x, y, base_c)
                else:
                    if illum > 0.55:
                        cv.p(x, y, C("white", 5))
                    elif illum > 0.2:
                        cv.p(x, y, C("coolwhite", 4))
                    elif illum > -0.15:
                        cv.p(x, y, C("tile", 4))
                    elif illum > -0.5:
                        cv.p(x, y, C("tile", 2))
                    else:
                        cv.p(x, y, C("navy", 2))

    # --- Crisp 4-point Starburst Sparkles radiating around the mirrorball ---
    def draw_star(sx: int, sy: int, core: tuple[int, int, int, int], arm: tuple[int, int, int, int], big: bool = False) -> None:
        cv.p(sx, sy, core)
        for d in (-1, 1):
            cv.p(sx + d, sy, arm)
            cv.p(sx, sy + d, arm)
        if big:
            for d in (-2, 2):
                cv.p(sx + d, sy, arm)
                cv.p(sx, sy + d, arm)

    draw_star(3, 10, C("white", 6), C("teal", 5), big=True)      # electric cyan burst left
    draw_star(28, 9, C("white", 6), C("pink", 4), big=True)      # magenta burst upper-right
    draw_star(27, 23, C("yellow", 5), C("yellow", 4), big=False) # gold burst lower-right
    draw_star(4, 22, C("white", 6), C("pink", 5), big=False)     # pink glint lower-left
    draw_star(23, 3, C("yellow", 5), C("orange", 4), big=False)  # warm gold top glint
    cv.p(2, 16, C("teal", 4))
    cv.p(29, 16, C("yellow", 5))

    # Subtle floor-projected disco light dapples & shadow anchor at bottom (y=29..30)
    cv.hline(12, 19, 30, C("navy", 1))
    cv.hline(10, 11, 29, C("teal", 4))
    cv.hline(20, 21, 29, C("pink", 4))
    cv.p(15, 29, C("yellow", 4))

    return ("mo2k-c15-disco-ball-hang", "C", 2, 2, cv.save("mo2k-c15-disco-ball-hang"))


# ---------------------------------------------------------------------------
# 4. mo2k-c15-karaoke-mic-std (1x3 = 16x48, Class C)
#    Gleaming vintage chrome Elvis-style vocal microphone on weighted round floor stand
# ---------------------------------------------------------------------------
def gen_karaoke_mic_std() -> tuple[str, str, int, int, Path]:
    cv = Canvas(1, 3)

    # --- Weighted Cast-Iron & Chrome Round Floor Base (3/4 ellipse, x=2..14, y=39..46) ---
    # Drop shadow biased bottom-right
    cv.hline(4, 13, 46, C("pavement", 0))
    cv.p(14, 44, C("pavement", 0))
    cv.p(14, 45, C("pavement", 0))

    # Base lower dark rim (2px physical thickness)
    cv.ellipse_fill(8.0, 43.2, 5.6, 2.5, C("kuro", 0))
    cv.ellipse_fill(8.0, 42.3, 5.5, 2.4, C("kuro", 2))
    # Base 3/4 top surface with chrome/satin metallic sheen on upper-left
    cv.ellipse_fill(8.0, 41.8, 4.8, 1.9, C("kuro", 4))
    cv.hline(5, 9, 40, C("steel", 4))
    cv.hline(4, 8, 41, C("steel", 5))
    cv.hline(4, 7, 42, C("kuro", 5))
    cv.p(6, 41, C("white", 6))
    # Chrome center pole flange collar at base center (x=6..10, y=39..41)
    cv.hline(6, 9, 40, C("steel", 5))
    cv.hline(7, 9, 39, C("steel", 6))
    cv.p(7, 40, C("white", 6))

    # --- Sleek Cylindrical Chrome Stand Shaft (x=7..9, y=15..39) ---
    for y in range(15, 39):
        cv.p(7, y, C("white", 5) if y % 5 != 0 else C("steel", 6))  # bright left cylinder highlight
        cv.p(8, y, C("steel", 4))                                   # mid chrome core
        cv.p(9, y, C("steel", 1))                                   # dark right cylinder edge

    # Mid-shaft black height-adjustment clutch collar (y=26..28, x=6..9)
    cv.rect(6, 26, 9, 28, C("kuro", 1))
    cv.p(7, 26, C("kuro", 4))
    cv.p(7, 27, C("kuro", 3))
    cv.p(8, 27, C("red", 3))  # tiny red lock ring accent

    # Coiled black XLR mic cord wrapping gracefully down the pole + floor tail
    cord_pts = [
        (6, 16), (6, 17), (7, 18), (8, 19), (9, 20), (10, 21),
        (9, 22), (8, 23), (7, 24), (6, 25),
        (9, 29), (10, 30), (9, 31), (8, 32), (7, 33), (6, 34),
        (7, 35), (8, 36), (9, 37), (10, 38), (11, 39), (12, 40),
    ]
    for cx_p, cy_p in cord_pts:
        cv.p(cx_p, cy_p, C("kuro", 0))
    # Red XLR plug strain-relief boot right below mic
    cv.p(6, 15, C("red", 3))
    cv.p(6, 16, C("red", 4))

    # --- Iconic Vintage Chrome "Elvis" Shure-55 Ribbed Vocal Mic (x=4..11, y=3..15) ---
    # Swivel yoke mount (y=13..15)
    cv.hline(6, 9, 14, C("steel", 3))
    cv.p(5, 13, C("steel", 4))
    cv.p(10, 13, C("steel", 2))
    cv.p(7, 14, C("white", 6))

    # Outer mic housing silhouette (x=4..11, y=3..12)
    cv.hline(6, 9, 3, C("steel", 5))
    cv.hline(5, 10, 4, C("white", 6))   # 3/4 rounded chrome crown top cap!
    cv.hline(5, 10, 5, C("steel", 5))
    cv.p(6, 3, C("white", 6))

    # Rib-cage body (y=6..12) with vintage crimson acoustic inner foam & gleaming chrome ribs
    for y in range(6, 13):
        cv.p(4, y, C("steel", 2) if y >= 9 else C("steel", 4))  # left chrome rim
        cv.p(11, y, C("steel", 1))                              # right dark chrome rim
        if y % 2 == 0:
            # Horizontal gleaming chrome grille rib
            cv.hline(5, 10, y, C("steel", 5))
            cv.p(5, y, C("white", 6))
            cv.p(10, y, C("steel", 3))
        else:
            # Dark crimson vintage acoustic silk screen inside ribs!
            cv.hline(5, 10, y, C("red", 1))
            cv.p(6, y, C("red", 2))
            cv.p(9, y, C("kuro", 0))

    # Center vertical chrome spine bar + glowing red ON/OFF toggle switch
    for y in range(5, 13):
        cv.p(7, y, C("white", 6) if y <= 9 else C("steel", 5))
        cv.p(8, y, C("steel", 3))
    cv.p(7, 11, C("red", 4))  # vintage red toggle switch
    cv.hline(5, 10, 13, C("steel", 2))

    return ("mo2k-c15-karaoke-mic-std", "C", 1, 3, cv.save("mo2k-c15-karaoke-mic-std"))


# ---------------------------------------------------------------------------
# 5. mo2k-c15-foam-roller-mat (2x1 = 32x16, Class C)
#    Unrolled mint yoga mat, ridged blue foam roller, pastel dumbbells, water bottle
# ---------------------------------------------------------------------------
def gen_foam_roller_mat() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 1)
    sh = C("pavement", 0)

    # Floor contact shadows
    cv.hline(2, 24, 14, sh)
    cv.hline(25, 30, 13, sh)

    # --- Unrolled Mint-Teal Yoga Mat in 3/4 Orthographic View (x=1..23, y=4..13) ---
    # Flat mat top plane (y=5..12)
    cv.rect(4, 5, 22, 12, C("teal", 4))
    cv.hline(4, 22, 4, C("teal", 2))     # back edge
    cv.hline(4, 22, 5, C("teal", 5))     # bright upper highlight edge
    # Subtle lighter yoga alignment line & center lotus dot on mat
    cv.hline(6, 20, 11, C("teal", 5))
    cv.vline(21, 6, 11, C("teal", 5))
    # 1px front thickness lip (y=13)
    cv.hline(3, 22, 13, C("teal", 1))
    cv.vline(23, 5, 13, C("teal", 1))

    # Rolled/curled left end of yoga mat (x=1..5, y=4..13) showing spiral cylinder!
    cv.rect(2, 4, 4, 12, C("teal", 5))
    cv.vline(1, 5, 12, C("teal", 2))
    cv.vline(5, 5, 12, C("teal", 2))
    # Spiral end cross-section at bottom of roll (y=11..13, x=2..4)
    cv.p(2, 12, C("teal", 1))
    cv.p(3, 11, C("teal", 2))
    cv.p(3, 12, C("white", 5))
    cv.p(4, 12, C("teal", 1))
    cv.p(2, 13, C("teal", 0))
    cv.p(3, 13, C("teal", 0))

    # --- Ridged Royal-Blue EVA Foam Roller resting on upper mat (x=8..20, y=2..7) ---
    # Cast shadow of roller onto mint mat
    cv.hline(9, 21, 8, C("teal", 2))
    # Cylindrical roller body
    cv.hline(9, 19, 2, C("blue", 1))
    cv.hline(8, 19, 3, C("blue", 5))
    cv.hline(8, 19, 4, C("blue", 4))
    cv.hline(8, 19, 5, C("blue", 3))
    cv.hline(8, 19, 6, C("blue", 2))
    cv.hline(9, 19, 7, C("blue", 0))
    cv.vline(8, 3, 6, C("blue", 2))
    # 3D massage trigger-point grid ridges along the roller!
    for rx in (10, 12, 14, 16, 18):
        cv.p(rx, 3, C("white", 5))
        cv.p(rx, 4, C("blue", 5))
        cv.p(rx, 5, C("blue", 2))
        cv.p(rx, 6, C("blue", 1))
    # Hollow dark-core circular end cap on right (x=19..20, y=3..6)
    cv.vline(20, 3, 6, C("blue", 1))
    cv.p(19, 4, C("kuro", 2))
    cv.p(19, 5, C("kuro", 1))
    cv.p(20, 4, C("kuro", 4))
    cv.p(20, 5, C("kuro", 2))

    # --- Pair of Pastel Neoprene Dumbbells on foreground (distinct separated hex silhouettes) ---
    # Back dumbbell: pastel lavender-white/blue (x=6..11, y=8..11)
    cv.hline(6, 11, 11, C("teal", 1))     # crisp shadow on mint mat
    cv.rect(6, 8, 7, 10, C("blue", 4))
    cv.p(6, 8, C("blue", 5))
    cv.p(7, 10, C("blue", 2))
    cv.hline(8, 9, 9, C("white", 5))      # chrome/pastel grip bar
    cv.rect(10, 8, 11, 10, C("blue", 4))
    cv.p(10, 8, C("blue", 5))
    cv.p(11, 10, C("blue", 2))

    # Front dumbbell: pastel coral-pink (x=13..19, y=10..13)
    cv.hline(13, 19, 14, sh)
    cv.rect(13, 10, 14, 13, C("pink", 4))
    cv.p(13, 10, C("pink", 5))
    cv.hline(13, 14, 13, C("pink", 1))
    cv.hline(15, 17, 11, C("pink", 5))
    cv.hline(15, 17, 12, C("pink", 2))
    cv.rect(18, 10, 19, 13, C("pink", 4))
    cv.p(18, 10, C("pink", 5))
    cv.hline(18, 19, 13, C("pink", 1))

    # --- Pastel Pink & Stainless Insulated Gym Water Bottle on right (x=25..29, y=2..12) ---
    # Carry loop & teal straw lid (y=2..4)
    cv.hline(26, 28, 2, C("kuro", 2))
    cv.p(28, 2, C("teal", 5))  # flip straw nozzle
    cv.hline(25, 29, 3, C("teal", 4))
    cv.hline(25, 29, 4, C("steel", 5))  # stainless steel neck ring
    cv.p(26, 4, C("white", 6))
    # Powder-coated pastel pink bottle cylinder (y=5..12)
    for y in range(5, 12):
        cv.p(25, y, C("pink", 2))
        cv.p(26, y, C("pink", 5))
        cv.p(27, y, C("pink", 4))
        cv.p(28, y, C("pink", 3))
        cv.p(29, y, C("pink", 1))
    cv.hline(26, 28, 12, C("pink", 1))

    return ("mo2k-c15-foam-roller-mat", "C", 2, 1, cv.save("mo2k-c15-foam-roller-mat"))


# ---------------------------------------------------------------------------
# 6. mo2k-c15-ticket-eater-arc (1x2 = 16x32, Class A)
#    Cheerful blue-and-yellow arcade ticket-counting kiosk chewing paper tickets + LED counter
# ---------------------------------------------------------------------------
def gen_ticket_eater_arc() -> tuple[str, str, int, int, Path]:
    cv = Canvas(1, 2)

    # Right/bottom ground contact shadow
    cv.hline(3, 14, 30, C("pavement", 0))
    cv.vline(14, 27, 30, C("pavement", 0))

    # --- STRICT CLASS A 3/4 ORTHOGRAPHIC CABINET (x=2..13, y=2..29) ---
    # Parallel vertical side edges (x=2..13, zero trapezoid, zero side-face)
    # 1) Deep 6px 3/4 Top Plane (y=2..7)
    cv.hline(2, 13, 2, C("navy", 0))      # rear top outline
    cv.rect(3, 3, 12, 6, C("blue", 4))    # blue top deck
    cv.hline(3, 12, 3, C("blue", 5))      # upper-left highlight on top slab
    # Bright yellow left & right T-molding rails along top edges
    cv.vline(2, 3, 7, C("yellow", 4))
    cv.vline(13, 3, 7, C("yellow", 3))
    cv.p(2, 3, C("yellow", 5))
    # Receipt printer top slot & status beacon on top deck
    cv.hline(5, 9, 5, C("navy", 1))
    cv.hline(6, 8, 4, C("white", 6))      # tiny printed receipt tip peeking out!
    cv.p(11, 4, C("green", 5))

    # 2) Crisp 1px Bright Front Top Edge (y=7) + 1px Eave Overhang Shadow (y=8)
    cv.hline(3, 12, 7, C("yellow", 5))
    cv.hline(3, 12, 8, C("navy", 0))

    # 3) Vertical Front Elevation Body (y=9..29, bounded by yellow T-molding at x=2, x=13)
    for y in range(9, 29):
        cv.p(2, y, C("yellow", 4) if y < 22 else C("yellow", 3))
        cv.p(13, y, C("yellow", 2))
    cv.rect(3, 9, 12, 28, C("blue", 3))

    # Glowing LED Score Counter Bezel (x=3..12, y=9..15)
    cv.rect(3, 9, 12, 15, C("navy", 0))
    cv.rect(4, 10, 11, 14, C("kuro", 0))
    # Crisp 3x5 7-segment LED digits "75" inside LED window!
    # Digit '7' (x=4..6, y=10..14):
    cv.hline(4, 6, 10, C("yellow", 5))
    cv.p(4, 11, C("yellow", 3))
    cv.vline(6, 11, 14, C("yellow", 5))
    # Digit '5' (x=8..10, y=10..14):
    cv.hline(8, 10, 10, C("yellow", 5))
    cv.p(8, 11, C("yellow", 5))
    cv.hline(8, 10, 12, C("yellow", 5))
    cv.p(10, 13, C("yellow", 5))
    cv.hline(8, 10, 14, C("yellow", 4))
    # Glowing red status dot at x=11, y=14
    cv.p(11, 14, C("red", 4))

    # Cheerful Yellow Ticket-Muncher Faceplate (x=3..12, y=16..20)
    cv.rect(3, 16, 12, 19, C("yellow", 4))
    cv.hline(3, 12, 16, C("yellow", 5))
    cv.hline(3, 12, 20, C("blue", 1))
    # Glowing green "INSERT" indicator & red arcade button
    cv.p(4, 17, C("green", 5))
    cv.p(11, 17, C("red", 4))
    # Wide dark ticket-eater chomping slot (x=5..10, y=17..18)
    cv.rect(5, 17, 10, 18, C("kuro", 0))

    # Lower Blue Cabinet Service Door (y=21..28)
    cv.rect(4, 21, 11, 27, C("blue", 2))
    cv.vline(4, 21, 27, C("blue", 4))
    cv.vline(11, 21, 27, C("blue", 1))
    cv.p(10, 24, C("steel", 5))  # chrome key lock
    # Star arcade decal on lower left
    cv.p(5, 25, C("yellow", 4))
    cv.p(6, 25, C("yellow", 5))
    cv.p(5, 26, C("orange", 4))

    # Dark recessed kickplate base (y=28..29)
    cv.hline(2, 13, 28, C("navy", 1))
    cv.hline(2, 13, 29, C("kuro", 0))

    # --- Wavy Strip of Paper Arcade Tickets Being Chewed! (x=6..11, y=18..27) ---
    # Cascading zig-zag accordion strip of cream/orange tickets with red perforation lines
    ticket_rows = [
        (6, 9, 18, C("cream", 5), C("orange", 4)),
        (6, 9, 19, C("cream", 6), C("red", 4)),      # perforation line
        (7, 10, 20, C("orange", 5), C("orange", 4)),
        (7, 10, 21, C("cream", 6), C("orange", 5)),
        (6, 9, 22, C("cream", 5), C("red", 4)),      # perforation line
        (6, 9, 23, C("orange", 5), C("yellow", 5)),
        (7, 10, 24, C("cream", 6), C("orange", 4)),
        (8, 11, 25, C("cream", 5), C("red", 4)),     # perforation line
        (8, 11, 26, C("orange", 5), C("cream", 6)),
        (9, 11, 27, C("orange", 3), C("orange", 4)),
    ]
    for tx0, tx1, ty, c_main, c_acc in ticket_rows:
        cv.hline(tx0, tx1, ty, c_main)
        cv.p(tx0 + 1, ty, c_acc)
        cv.p(tx1 + 1, ty, C("navy", 0))  # crisp drop shadow of paper strip on front door!

    return ("mo2k-c15-ticket-eater-arc", "A", 1, 2, cv.save("mo2k-c15-ticket-eater-arc"))


# ---------------------------------------------------------------------------
# 7. mo2k-c15-bowling-ball-bag (2x2 = 32x32, Class A)
#    Sporty black-and-red wheeled 2-ball bowling roller bag with clear top window & swirled balls
# ---------------------------------------------------------------------------
def gen_bowling_ball_bag() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 2)
    sh = C("pavement", 0)

    # Ground contact shadow
    cv.hline(4, 29, 29, sh)
    cv.hline(5, 29, 30, sh)

    # --- Retractable Telescoping Pull Handle rising behind bag (x=11..20, y=2..8) ---
    # Ergonomic black-and-red top grip bar (y=2..3)
    cv.hline(12, 19, 2, C("kuro", 3))
    cv.hline(11, 20, 3, C("kuro", 1))
    cv.hline(14, 17, 2, C("red", 4))  # red push-button release grip
    # Twin chrome telescoping tubes (x=12..13 and x=18..19, y=4..8)
    for y in range(4, 9):
        cv.p(12, y, C("white", 6)); cv.p(13, y, C("steel", 2))
        cv.p(18, y, C("white", 6)); cv.p(19, y, C("steel", 2))

    # --- STRICT CLASS A 3/4 BOX ROLLER BAG BODY (x=3..27, y=8..28) ---
    # Parallel vertical side edges at x=3 and x=27 (zero trapezoid, zero iso side face)
    # 1) Deep 8px 3/4 Top Lid Face (y=8..15)
    cv.rect(3, 8, 27, 15, C("kuro", 2))
    cv.hline(4, 26, 8, C("red", 3))       # sporty red rear piping
    cv.vline(3, 8, 15, C("red", 4))       # left top red piping
    cv.vline(27, 8, 15, C("red", 2))      # right top red piping

    # Clear Vinyl Top Window (x=5..25, y=9..14) showcasing 2 glossy swirled bowling balls!
    cv.rect(5, 9, 25, 14, C("kuro", 0))   # dark padded interior cavity

    # Ball 1 (Left, x=7..13, y=9..14): Swirled Royal-Blue & Electric Cyan Marble Ball
    cv.ellipse_fill(10.0, 11.7, 3.3, 2.7, C("blue", 3))
    cv.p(8, 10, C("teal", 5)); cv.p(9, 10, C("white", 6)); cv.p(10, 10, C("blue", 5))
    cv.p(9, 11, C("teal", 4)); cv.p(11, 11, C("teal", 5)); cv.p(12, 12, C("blue", 4))
    cv.p(8, 12, C("blue", 5)); cv.p(10, 13, C("teal", 4))
    # 3 finger holes on Ball 1
    cv.p(10, 11, C("navy", 0)); cv.p(11, 12, C("navy", 0)); cv.p(9, 12, C("navy", 0))

    # Padded foam center divider between the two balls (x=15, y=9..14)
    cv.vline(15, 9, 14, C("red", 2))

    # Ball 2 (Right, x=17..23, y=9..14): Swirled Crimson-Magenta & Gold Marble Ball
    cv.ellipse_fill(20.0, 11.7, 3.3, 2.7, C("red", 3))
    cv.p(18, 10, C("yellow", 5)); cv.p(19, 10, C("white", 6)); cv.p(20, 10, C("orange", 5))
    cv.p(19, 11, C("pink", 4)); cv.p(21, 11, C("yellow", 4)); cv.p(22, 12, C("red", 4))
    cv.p(18, 12, C("orange", 4)); cv.p(20, 13, C("yellow", 4))
    # 3 finger holes on Ball 2
    cv.p(20, 11, C("red", 0)); cv.p(21, 12, C("red", 0)); cv.p(19, 12, C("red", 0))

    # Clear vinyl window specular sheen & stitched frame border
    cv.hline(5, 25, 9, C("glass", 4))
    cv.p(6, 10, C("white", 6)); cv.p(7, 9, C("white", 6))
    cv.p(16, 10, C("glass", 5)); cv.p(24, 9, C("glass", 5))

    # 2) Crisp 1px Front Zipper Rim (y=16) + 1px Overhang Shadow (y=17)
    cv.hline(3, 27, 16, C("red", 4))
    cv.p(4, 16, C("red", 5))
    # Twin metallic zipper pulls on front rim
    cv.p(13, 16, C("white", 6)); cv.p(14, 16, C("steel", 5))
    cv.p(16, 16, C("steel", 5)); cv.p(17, 16, C("white", 6))
    cv.hline(3, 27, 17, C("kuro", 0))

    # 3) Vertical Front Elevation Body (y=18..27)
    cv.rect(3, 18, 27, 27, C("kuro", 2))
    cv.vline(3, 18, 27, C("kuro", 1))
    cv.vline(27, 18, 27, C("kuro", 0))
    cv.hline(3, 27, 27, C("kuro", 0))

    # Sporty Crimson-Red Front Accessory Pocket (x=5..21, y=19..25)
    cv.rect(5, 19, 21, 25, C("red", 3))
    cv.hline(5, 21, 19, C("red", 4))
    cv.hline(5, 21, 20, C("kuro", 1))  # pocket zipper line
    cv.p(8, 20, C("steel", 6))         # pocket zipper pull
    cv.hline(5, 21, 25, C("red", 1))
    # Bold white & yellow tournament logo badge on front pocket
    cv.hline(10, 16, 22, C("white", 6))
    cv.hline(11, 15, 23, C("yellow", 4))
    cv.p(9, 23, C("white", 4))

    # Microfiber Cyan/Blue Bowling Ball Towel clipped on right side (x=22..28, y=17..24)
    cv.p(24, 17, C("steel", 5))  # metal carabiner clip!
    cv.rect(23, 18, 27, 24, C("teal", 4))
    cv.vline(23, 18, 23, C("teal", 5))
    cv.vline(25, 19, 24, C("teal", 3))  # soft fabric fold
    cv.vline(27, 19, 24, C("teal", 2))
    cv.hline(23, 26, 24, C("white", 5)) # white hem stripe on towel

    # Heavy-duty Urethane Roller Wheels & Skid Bumpers at bottom corners (y=26..29)
    # Left roller wheel housing (x=4..8, y=26..29)
    cv.rect(4, 26, 8, 29, C("kuro", 1))
    cv.rect(5, 27, 7, 29, C("red", 3))
    cv.p(6, 28, C("steel", 5))
    # Right inline skate roller wheels housing (x=22..27, y=26..29)
    cv.rect(22, 26, 27, 29, C("kuro", 1))
    cv.rect(24, 27, 26, 29, C("red", 4))  # bright red urethane roller wheel!
    cv.p(25, 28, C("white", 6))           # chrome wheel bearing axle

    return ("mo2k-c15-bowling-ball-bag", "A", 2, 2, cv.save("mo2k-c15-bowling-ball-bag"))


# ---------------------------------------------------------------------------
# 8. mo2k-c15-dart-chalk-board (2x2 = 32x32, Class B)
#    Open wooden pub dartboard cabinet framing green/red/cream sisal dartboard + 3 darts
# ---------------------------------------------------------------------------
def gen_dart_chalk_board() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 2)

    # Wall drop shadow under cabinet & open doors (no pure black)
    cv.hline(2, 30, 29, C("wood", 0))
    cv.hline(7, 25, 30, C("pavement", 0))

    # --- Center Walnut Cabinet Housing (x=7..24, y=2..28) ---
    # CLASS B 5px 3/4 Top Ledge (y=2..6) + 1px Front Moulding Edge (y=7) + 1px Eave Shadow (y=8)
    cv.hline(7, 24, 2, C("wood", 1))
    cv.rect(7, 3, 24, 6, C("wood", 5))
    cv.hline(8, 23, 3, C("cedar", 5))     # warm highlight on top wood plane
    cv.hline(8, 23, 5, C("wood", 4))      # wood grain streak
    cv.vline(7, 3, 7, C("wood", 2))
    cv.vline(24, 3, 7, C("wood", 1))
    cv.hline(7, 24, 7, C("cedar", 6))     # crisp 1px front top cornice edge
    cv.hline(8, 23, 8, C("darkwood", 0))  # inner cabinet overhang shadow

    # Center Cabinet Frame Sides & Dark Velvet Backboard (x=7..24, y=8..27)
    cv.rect(8, 9, 23, 26, C("darkwood", 1))
    cv.vline(7, 8, 27, C("wood", 3))
    cv.vline(24, 8, 27, C("wood", 2))

    # Bottom Protruding Chalk & Duster Ledge (x=7..24, y=27..28)
    cv.hline(7, 24, 27, C("cedar", 5))
    cv.hline(7, 24, 28, C("wood", 2))
    # Tiny white chalk sticks & red felt eraser resting on tray
    cv.hline(10, 12, 26, C("white", 6))
    cv.hline(19, 21, 26, C("red", 4))
    cv.hline(19, 21, 27, C("cedar", 4))

    # --- Open Left & Right Chalkboard Cabinet Wings (Class B slim 2px top edge) ---
    for wx0, wx1 in ((1, 6), (25, 30)):
        # Slim 2px 3/4 door top thickness (y=5..6)
        cv.hline(wx0, wx1, 5, C("cedar", 5))
        cv.hline(wx0, wx1, 6, C("wood", 4))
        # Walnut door frame (y=7..28)
        cv.rect(wx0, 7, wx1, 28, C("wood", 3))
        cv.vline(wx0, 6, 28, C("wood", 1))
        cv.vline(wx1, 6, 28, C("wood", 1))
        cv.hline(wx0, wx1, 28, C("wood", 1))
        # Dark slate chalkboard inset (wx0+1 .. wx1-1, y=8..25)
        cv.rect(wx0 + 1, 8, wx1 - 1, 25, C("midori", 0))
        # Chalk header divider & pub score tallies ("501" / "301" / X marks)
        cv.hline(wx0 + 1, wx1 - 1, 11, C("midori", 3))
        cv.p(wx0 + 2, 9, C("cream", 5)); cv.p(wx0 + 3, 9, C("cream", 5))
        cv.p(wx0 + 2, 13, C("white", 5)); cv.p(wx0 + 4, 13, C("yellow", 4))
        cv.p(wx0 + 2, 15, C("white", 4)); cv.p(wx0 + 3, 15, C("white", 5))
        cv.p(wx0 + 2, 18, C("white", 5)); cv.p(wx0 + 4, 18, C("white", 4))
        cv.p(wx0 + 3, 21, C("cream", 5))
        # Spare dart slots at bottom of wing
        cv.p(wx0 + 2, 26, C("yellow", 4)); cv.p(wx0 + 4, 26, C("yellow", 4))

    # Brass hinges between center box and wings (x=6..7 and x=24..25)
    for hy in (10, 23):
        cv.hline(6, 7, hy, C("yellow", 4))
        cv.hline(24, 25, hy, C("yellow", 4))

    # --- Regulation Sisal Bristle Dartboard (center=(15.5, 17.5), radius=7.5) ---
    bcx, bcy = 15.5, 17.5
    import math
    for y in range(10, 26):
        for x in range(8, 24):
            dx = x - bcx
            dy = y - bcy
            dist = math.hypot(dx, dy)
            if dist > 7.55:
                continue
            # 8 broad 45-degree pie wedges so concentric rings & cream/dark sectors read cleanly at 1x!
            ang = (math.atan2(dy, dx) + math.pi + math.pi / 8) / (2 * math.pi)
            sector = int(ang * 8) % 2

            if dist > 6.45:
                # Outer black number ring with cardinal wire markers
                is_card = (abs(dx) < 0.7 or abs(dy) < 0.7)
                cv.p(x, y, C("cream", 5) if is_card else C("kuro", 0))
            elif dist > 5.25:
                # Double outer ring (red / green)
                cv.p(x, y, C("red", 4) if sector == 0 else C("green", 4))
            elif dist > 3.65:
                # Broad sisal single bed (cream / dark charcoal)
                cv.p(x, y, C("cream", 5) if sector == 0 else C("kuro", 1))
            elif dist > 2.55:
                # Inner triple ring (red / green)
                cv.p(x, y, C("red", 3) if sector == 0 else C("green", 3))
            elif dist > 1.55:
                # Inner single bed
                cv.p(x, y, C("cream", 5) if sector == 0 else C("kuro", 1))
            elif dist > 0.75:
                # Crisp green outer bull ring (25)
                cv.p(x, y, C("green", 4))
            else:
                # Bright crimson center bullseye!
                cv.p(x, y, C("red", 4))

    # Guarantee razor-sharp 2x2 center bullseye + green outer bull cross
    for bx, by in ((15, 17), (16, 17), (15, 18), (16, 18)):
        cv.p(bx, by, C("green", 4))
    cv.p(15, 17, C("red", 4))
    cv.p(16, 18, C("red", 3))

    # --- 3 Embedded Feathered Darts (clean shafts + bright flights) ---
    # Dart 1: Bullseye hit! (tip at (16, 17), cyan flight up-right at (18, 15))
    cv.p(17, 16, C("white", 6))   # steel needle/barrel
    cv.p(18, 15, C("teal", 5)); cv.p(19, 15, C("teal", 4))

    # Dart 2: Top-20 triple hit! (tip at (15, 14), bright crimson flight at (16, 12))
    cv.p(15, 13, C("white", 6))
    cv.p(16, 12, C("red", 5)); cv.p(16, 11, C("red", 4))

    # Dart 3: Lower-left wedge hit! (tip at (13, 19), gold flight at (11..12, 20))
    cv.p(12, 19, C("white", 6))
    cv.p(11, 20, C("yellow", 5)); cv.p(11, 19, C("orange", 4))

    return ("mo2k-c15-dart-chalk-board", "B", 2, 2, cv.save("mo2k-c15-dart-chalk-board"))


# ---------------------------------------------------------------------------
# 9. mo2k-c15-gacha-capsule-p (2x1 = 32x16, Class C)
#    Clear arcade basket overflowing with cute plush keychain, rainbow capsules, gold tokens
# ---------------------------------------------------------------------------
def gen_gacha_capsule_p() -> tuple[str, str, int, int, Path]:
    cv = Canvas(2, 1)
    sh = C("pavement", 0)

    # Floor/counter contact shadows
    cv.hline(3, 21, 14, sh)
    cv.hline(4, 21, 15, sh)
    cv.hline(22, 30, 14, sh)

    # --- Overflowing Contents INSIDE / ABOVE Basket (drawn first for rim overlap) ---
    # 1) Cute Pastel Cream-Pink Bunny/Bear Plush Keychain (x=5..11, y=1..8)
    # Two cute round ears with soft outline
    cv.rect(5, 1, 6, 2, C("cream", 5))
    cv.p(4, 2, C("wood", 2)); cv.p(6, 2, C("pink", 4))
    cv.rect(10, 1, 11, 2, C("cream", 5))
    cv.p(12, 2, C("wood", 2)); cv.p(10, 2, C("pink", 4))
    # Round plush head (x=5..11, y=3..7)
    cv.rect(5, 3, 11, 7, C("cream", 6))
    cv.hline(7, 9, 2, C("cream", 4))
    cv.vline(4, 3, 6, C("cream", 2))
    cv.vline(12, 3, 6, C("cream", 2))
    # Cute dot eyes, rosy cheeks & tiny snout
    cv.p(6, 5, C("ink", 0))
    cv.p(10, 5, C("ink", 0))
    cv.p(5, 6, C("pink", 4))
    cv.p(11, 6, C("pink", 4))
    cv.p(8, 5, C("wood", 3))

    # 2) Gacha Capsule A (Red & White dome, x=12..15, y=3..6)
    cv.rect(12, 3, 15, 4, C("red", 4))
    cv.p(13, 3, C("white", 6))
    cv.rect(12, 5, 15, 6, C("white", 5))

    # 3) Gacha Capsule B (Mint-Teal & Clear Yellow dome, x=16..19, y=2..6)
    cv.rect(16, 2, 19, 3, C("glass", 5))
    cv.p(17, 2, C("white", 6))
    cv.rect(16, 4, 19, 6, C("teal", 4))
    cv.p(17, 4, C("teal", 5))

    # 4) Lower colorful prizes visible inside mesh basket (x=5..19, y=8..13)
    cv.rect(5, 8, 9, 12, C("pink", 4))     # pink plush body/capsule
    cv.rect(10, 8, 14, 12, C("yellow", 4)) # golden prize capsule
    cv.rect(15, 8, 19, 12, C("blue", 4))   # blue gacha ball

    # --- Translucent Cyan-Tinted Clear Arcade Basket (x=3..21, y=5..13) ---
    # Back inner rim (y=5)
    cv.hline(4, 20, 5, C("glass", 3))
    # Left & right teal carry handles (x=2..3 and x=21..22, y=6..8)
    cv.rect(2, 6, 3, 8, C("teal", 4))
    cv.p(2, 6, C("teal", 5))
    cv.rect(21, 6, 22, 8, C("teal", 3))
    cv.p(21, 6, C("teal", 5))

    # Front 3/4 basket lip (y=7..8)
    cv.hline(3, 21, 7, C("white", 6))
    cv.hline(3, 21, 8, C("glass", 5))

    # Translucent vertical mesh ribs & bottom frame (y=9..13)
    cv.vline(3, 8, 12, C("glass", 4))
    cv.vline(21, 8, 12, C("glass", 2))
    for mx in (6, 9, 12, 15, 18):
        cv.vline(mx, 9, 12, C("glass", 5))
    cv.hline(4, 20, 11, C("glass", 4))  # horizontal mid-band
    cv.hline(4, 20, 13, C("glass", 3))  # basket bottom rim

    # Dangling gold ball-chain keychain tag hanging over front-left of basket!
    cv.p(7, 7, C("yellow", 5))
    cv.p(7, 8, C("yellow", 4))
    cv.p(8, 9, C("yellow", 5))
    cv.p(8, 10, C("orange", 4))

    # --- Foreground Right Spillover: Popped Rainbow Capsule & Gold Arcade Tokens (x=22..30) ---
    # Popped-open magenta/clear gacha capsule (x=23..26, y=6..9)
    cv.rect(23, 6, 26, 7, C("glass", 6))   # clear dome top half tilted
    cv.rect(23, 8, 26, 9, C("pink", 4))    # magenta bottom half
    cv.p(24, 7, C("yellow", 5))            # tiny gold star charm inside!

    # Neat stack of 3 gleaming Gold Arcade Tokens (x=27..30, y=9..13)
    for sy_off in (12, 11, 10):
        cv.hline(27, 29, sy_off, C("orange", 2 if sy_off == 11 else 3))
        cv.p(30, sy_off, C("yellow", 0))
    cv.hline(27, 29, 9, C("yellow", 5))    # top coin bright gold face
    cv.p(28, 9, C("orange", 4))            # stamped star center

    # Single flat gold token lying in front (x=22..25, y=11..13)
    cv.hline(22, 25, 11, C("yellow", 5))
    cv.hline(22, 25, 12, C("yellow", 4))
    cv.p(23, 12, C("orange", 4))
    cv.hline(22, 25, 13, C("yellow", 1))
    cv.p(26, 12, C("yellow", 0))           # crisp dark separation between coin & stack

    return ("mo2k-c15-gacha-capsule-p", "C", 2, 1, cv.save("mo2k-c15-gacha-capsule-p"))


# ---------------------------------------------------------------------------
# 10. mo2k-c15-neon-arcade-sgn (3x1 = 48x16, Class B)
#     Electric glowing arcade wall neon sign reading 'PLAY · GAME' + pixel joystick icon
# ---------------------------------------------------------------------------
GLYPHS: dict[str, list[str]] = {
    "P": [
        "###",
        "#.#",
        "###",
        "#..",
        "#..",
    ],
    "L": [
        "#..",
        "#..",
        "#..",
        "#..",
        "###",
    ],
    "A": [
        ".#.",
        "#.#",
        "###",
        "#.#",
        "#.#",
    ],
    "Y": [
        "#.#",
        "#.#",
        ".#.",
        ".#.",
        ".#.",
    ],
    "G": [
        "####",
        "#...",
        "#.##",
        "#..#",
        "####",
    ],
    "M": [
        "#...#",
        "##.##",
        "#.#.#",
        "#...#",
        "#...#",
    ],
    "E": [
        "###",
        "#..",
        "###",
        "#..",
        "###",
    ],
}


def gen_neon_arcade_sgn() -> tuple[str, str, int, int, Path]:
    cv = Canvas(3, 1)

    # --- CLASS B Wall-Mounted Smoked-Acrylic & Brushed-Steel Sign Box (x=1..46, y=1..14) ---
    # Wall drop shadow (bottom & right)
    cv.hline(2, 47, 15, C("navy", 0))
    cv.vline(47, 3, 15, C("navy", 0))

    # Slim 2px 3/4 Top Housing Bezel (y=1..2, Class B thin wall-panel depth!)
    cv.hline(1, 46, 1, C("kuro", 4))
    cv.hline(1, 46, 2, C("kuro", 2))
    # Two top wall-mount steel hanging brackets + power cord transformer nub
    for bx in (8, 39):
        cv.hline(bx, bx + 2, 0, C("steel", 4))
        cv.p(bx + 1, 0, C("white", 5))

    # Front Dark Indigo Night Acrylic Faceplate (x=1..46, y=3..14 — zero #000000!)
    cv.rect(1, 3, 46, 14, C("navy", 0))
    cv.vline(1, 2, 14, C("kuro", 2))
    cv.vline(46, 2, 14, C("kuro", 1))
    cv.hline(1, 46, 14, C("kuro", 1))

    # Dual-tone Electric Neon Border Tube (Cyan left/top, Magenta right/bottom)
    # Soft inner ambient glow first
    cv.hline(3, 24, 4, C("glass", 1))
    cv.hline(25, 44, 4, C("pink", 0))
    cv.hline(3, 24, 12, C("glass", 1))
    cv.hline(25, 44, 12, C("pink", 0))
    # Crisp neon border tube (x=2..45, y=3..13) with corner mounting clips
    cv.hline(3, 24, 3, C("glass", 5))
    cv.hline(25, 44, 3, C("pink", 4))
    cv.hline(3, 23, 13, C("teal", 4))
    cv.hline(24, 44, 13, C("pink", 4))
    cv.vline(2, 4, 12, C("glass", 6))
    cv.vline(45, 4, 12, C("pink", 5))
    # Black insulated neon tube tie-offs at corners & mid split
    for cx_clip, cy_clip in ((2, 3), (45, 3), (2, 13), (45, 13), (24, 3), (23, 13)):
        cv.p(cx_clip, cy_clip, C("kuro", 2))

    # --- Glowing Pixel Arcade Joystick Icon on Left (x=4..8, y=5..11) ---
    # Cyan neon control deck base (x=4..8, y=10..11)
    cv.hline(4, 8, 10, C("teal", 5))
    cv.hline(4, 8, 11, C("teal", 3))
    # Yellow & magenta arcade action buttons (x=7..8, y=9)
    cv.p(8, 9, C("yellow", 5))
    # Chrome/white stick shaft (x=5, y=8..9)
    cv.vline(5, 8, 9, C("white", 6))
    # Glowing hot-red/magenta ball top tilted slightly left (x=4..6, y=5..7)
    cv.rect(4, 5, 6, 7, C("red", 4))
    cv.p(4, 5, C("white", 6))
    cv.p(5, 5, C("pink", 5))
    cv.p(6, 7, C("red", 2))

    # --- Crisp 1x-Readable Neon Text: "PLAY · GAME" (y=6..10) ---
    def draw_neon_word(
        word: str,
        start_x: int,
        top_y: int,
        core_hi: tuple[int, int, int, int],
        core_mid: tuple[int, int, int, int],
        halo: tuple[int, int, int, int],
    ) -> int:
        cur_x = start_x
        # Pass 1: subtle 4-neighbor neon glow halo on dark backboard
        positions: list[tuple[int, int, int]] = []
        for ch in word:
            rows = GLYPHS[ch]
            gw = len(rows[0])
            for ry, row in enumerate(rows):
                for rx, cell in enumerate(row):
                    if cell == "#":
                        positions.append((cur_x + rx, top_y + ry, ry))
            cur_x += gw + 1

        for px_x, px_y, _ in positions:
            for nx, ny in ((px_x - 1, px_y), (px_x + 1, px_y), (px_x, px_y - 1), (px_x, px_y + 1)):
                if 3 <= nx <= 44 and 4 <= ny <= 12:
                    cv.p(nx, ny, halo)

        # Pass 2: crisp bright neon tube strokes
        for px_x, px_y, ry in positions:
            cv.p(px_x, px_y, core_hi if ry <= 1 else core_mid)

        return cur_x

    # "PLAY" in electric cyan neon (x=10..24)
    nx = draw_neon_word("PLAY", 10, 6, C("white", 6), C("glass", 6), C("glass", 2))

    # Center glowing gold interpunct star "·" at x=25, y=8
    cv.p(25, 7, C("orange", 3))
    cv.p(25, 9, C("orange", 3))
    cv.p(25, 8, C("yellow", 5))

    # "GAME" in electric hot-magenta neon (x=27..44)
    draw_neon_word("GAME", 27, 6, C("pink", 5), C("pink", 4), C("pink", 1))

    return ("mo2k-c15-neon-arcade-sgn", "B", 3, 1, cv.save("mo2k-c15-neon-arcade-sgn"))


# ---------------------------------------------------------------------------
# 4x Labeled QA Sheet Generator (preview_4x.png)
# ---------------------------------------------------------------------------
def build_preview_4x(items: list[tuple[str, str, int, int, Path]]) -> Path:
    scale = 4
    cols = 2
    rows = (len(items) + cols - 1) // cols
    cell_w = 284
    cell_h = 256
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c15_b10 (Sports / Arcade / Party Vignettes 10)  [4x QA + 1x Inset | fable-city]",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, fclass, tw, th, path) in enumerate(items):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card box
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(76, 74, 90, 255),
            width=1,
        )

        # Label header
        label = f"{idx + 1:02d}. {item_id}"
        meta = f"{tw}x{th} ({tw*16}x{th*16}px) | Class {fclass}"
        draw.text((cx0 + 12, cy0 + 10), label, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 12, cy0 + 24), meta, fill=(160, 192, 224, 255), font=font)

        spr = Image.open(path).convert("RGBA")
        up = spr.resize((spr.width * scale, spr.height * scale), Image.NEAREST)

        # Center 4x sprite in card preview area
        area_top = cy0 + 42
        area_h = cell_h - 52
        sx = cx0 + (cell_w - 44 - up.width) // 2 + 6
        sy = area_top + (area_h - up.height) // 2

        # Checkerboard + 16px tile boundary grid behind 4x sprite
        for gy in range(0, up.height, 8):
            for gx in range(0, up.width, 8):
                chk = (54, 52, 68, 255) if ((gx // 8 + gy // 8) % 2 == 0) else (48, 46, 62, 255)
                draw.rectangle([sx + gx, sy + gy, sx + gx + 7, sy + gy + 7], fill=chk)
        for tx in range(0, tw + 1):
            gx = sx + tx * 16 * scale
            draw.line([(gx, sy), (gx, sy + up.height)], fill=(90, 84, 108, 255), width=1)
        for ty in range(0, th + 1):
            gy = sy + ty * 16 * scale
            draw.line([(sx, gy), (sx + up.width, gy)], fill=(90, 84, 108, 255), width=1)

        sheet.alpha_composite(up, (sx, sy))

        # 1x actual-size preview inset on right of card
        ix = cx0 + cell_w - 54
        iy = cy0 + 48
        draw.text((ix, iy - 12), "1x", fill=(148, 142, 152, 255), font=font)
        draw.rectangle([ix - 2, iy - 2, ix + spr.width + 1, iy + spr.height + 1], fill=(32, 30, 46, 255), outline=(76, 74, 90, 255))
        sheet.alpha_composite(spr, (ix, iy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_gym_bag_shaker,
        gen_roller_skate_pr,
        gen_disco_ball_hang,
        gen_karaoke_mic_std,
        gen_foam_roller_mat,
        gen_ticket_eater_arc,
        gen_bowling_ball_bag,
        gen_dart_chalk_board,
        gen_gacha_capsule_p,
        gen_neon_arcade_sgn,
    ]
    results = [fn() for fn in generators]
    preview = build_preview_4x(results)
    print(f"Generated {len(results)} pieces into {PIECES_DIR}")
    print(f"Generated 4x QA sheet at {preview}")


if __name__ == "__main__":
    main()
