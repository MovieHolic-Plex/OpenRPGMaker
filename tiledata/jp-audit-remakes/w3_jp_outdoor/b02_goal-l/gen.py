#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 3 Batch 02 (b02_goal-l).

Generates 6 Gold-standard 3/4 top-down RPG outdoor objects for `jp-city`:
  1. jp-ogv2-goal-l.png        (48x80, 3x5) - Schoolyard white steel soccer goal facing RIGHT
  2. jp-ogv2-goal-r.png        (48x80, 3x5) - Schoolyard white steel soccer goal facing LEFT (re-shaded for top-left light)
  3. jp-ogv2-hydrant-sign.png  (16x48, 1x3) - Japanese tall red circular fire hydrant pole sign (消火栓)
  4. jp-ogv2-lot-board.png     (16x48, 1x3) - Coin-parking lot tall illuminated P / rate signboard
  5. jp-ogv2-lot-sandbox.png   (48x32, 3x2) - Neighborhood park timber-curbed children's sandbox
  6. jp-ogv2-mark-lockplate.png(16x16, 1x1) - Coin-parking mechanical wheel-lock flap plate

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Bresenham integer line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


# =============================================================================
# 1 & 2. jp-ogv2-goal-l.png & jp-ogv2-goal-r.png (48x80, 3x5)
#        Japanese Schoolyard Tubular Steel Soccer Goals (Left & Right Ends)
# =============================================================================
def _build_soccer_goal(facing_right: bool, filename: str) -> Path:
    """Render a true 3/4 perspective 48x80 schoolyard soccer goal.

    `facing_right=True`  -> West end of pitch, open mouth on RIGHT facing East (`jp-ogv2-goal-l`).
    `facing_right=False` -> East end of pitch, open mouth on LEFT facing West (`jp-ogv2-goal-r`),
                            explicitly re-shaded for strict top-left lighting & bottom-right shadow!
    """
    c = Canvas(48, 80)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro = R["steel"], R["kuro"]
    cream, straw = R["cream"], R["straw"]
    red, blue = R["red"], R["blue"]

    def mx(x: int) -> int:
        return x if facing_right else (47 - x)

    def mxf(x: float) -> float:
        return x if facing_right else (47.0 - x)

    # Canonical 3D vertices in 3/4 view (defined for goal-l, mirrored in X for goal-r):
    # Front Goal Mouth (painted glossy white 4px tubular steel):
    #   Far (North) post:  top=(39, 5),  ground=(39, 31)
    #   Near (South) post: top=(31, 46), ground=(31, 74)
    # Top Rear Net Roof Shelf (12px deep galvanized steel spreader):
    #   Far top-rear:      (27, 5)
    #   Near top-rear:     (19, 46)
    # Ground Base Runner Frame (24px deep galvanized steel ground frame):
    #   Far ground-rear:   (15, 31)
    #   Near ground-rear:  (7, 74)
    far_top = (mxf(39), 5.0)
    far_gnd = (mxf(39), 31.0)
    near_top = (mxf(31), 46.0)
    near_gnd = (mxf(31), 74.0)

    far_rtop = (mxf(27), 5.0)
    near_rtop = (mxf(19), 46.0)
    far_rgnd = (mxf(15), 31.0)
    near_rgnd = (mxf(7), 74.0)

    # --- 1) Ground Contact & Cast Shadow (strictly bottom-right +dx, +dy for BOTH goals!) ---
    def shadow_seg(p0: tuple[float, float], p1: tuple[float, float], steps: int = 80) -> None:
        for i in range(steps + 1):
            t = i / steps
            bx = round(p0[0] + (p1[0] - p0[0]) * t)
            by = round(p0[1] + (p1[1] - p0[1]) * t)
            # Inner core ground shadow shifted +1..2 right, +1..2 down
            c.shadow(bx + 1, by + 1, inner=True)
            c.shadow(bx + 2, by + 1, inner=True)
            c.shadow(bx + 1, by + 2, inner=True)
            # Soft outer shadow skirt shifted +3 right, +2..3 down
            c.shadow(bx + 3, by + 2, inner=False)
            c.shadow(bx + 2, by + 2, inner=False)

    # Shadows of the 3 ground frame pipes + subtle cast shadow across goal threshold
    shadow_seg(far_rgnd, far_gnd, 60)
    shadow_seg(near_rgnd, near_gnd, 60)
    shadow_seg(far_rgnd, near_rgnd, 90)
    # Subtle ground threshold cast shadow from crossbar/posts toward bottom-right
    for i in range(50):
        t = i / 49.0
        gx = round(far_gnd[0] + (near_gnd[0] - far_gnd[0]) * t)
        gy = round(far_gnd[1] + (near_gnd[1] - far_gnd[1]) * t)
        c.shadow(gx + 2, gy + 1, inner=False)
        c.shadow(gx + 3, gy + 2, inner=False)

    # Footplate base shadows around front posts
    for p_gnd in (far_gnd, near_gnd):
        px_i, py_i = round(p_gnd[0]), round(p_gnd[1])
        for dy in range(0, 4):
            for dx in range(-1, 5):
                if dy == 3 and (dx < 0 or dx > 3):
                    continue
                c.shadow(px_i + dx, py_i + dy, inner=(dy <= 2 and dx <= 3))

    # --- 2) Far (North) Side Trapezoid Net (furthest interior wall, y=6..30) ---
    poly_far_side = [far_rtop, far_top, far_gnd, far_rgnd]
    for y in range(5, 32):
        for x in range(0, 48):
            if point_in_poly(x + 0.5, y + 0.5, poly_far_side):
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    c.set(x, y, cw[2])
                elif d1 or d2:
                    c.set(x, y, cw[1] if y < 18 else steel[3])

    # --- 3) Far Ground Runner Pipe & Far Angled Rear Stanchion (galvanized steel) ---
    def draw_galv_hpipe(x0: int, x1: int, y: int, far: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        c.hline(x0, x1, y - 1, steel[4] if far else steel[6])
        c.hline(x0, x1, y, steel[3] if far else steel[4])
        c.hline(x0, x1, y + 1, steel[1] if far else steel[1])

    def draw_galv_tube(p0: tuple[float, float], p1: tuple[float, float], bright_bias: int = 0) -> None:
        """Draw a 3px-wide galvanized steel support strut shaded from top-left."""
        steps = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * 2) + 1
        pts: list[tuple[int, int]] = []
        seen: set[tuple[int, int]] = set()
        for i in range(steps + 1):
            t = i / steps
            xi = round(p0[0] + (p1[0] - p0[0]) * t)
            yi = round(p0[1] + (p1[1] - p0[1]) * t)
            if (xi, yi) not in seen:
                seen.add((xi, yi))
                pts.append((xi, yi))
        hi = steel[min(6, 5 + bright_bias)]
        mid = steel[max(2, 3 + bright_bias)]
        shd = steel[1]
        for xi, yi in pts:
            c.set(xi - 1, yi, hi)
            c.set(xi, yi, mid)
            c.set(xi + 1, yi, shd)

    draw_galv_hpipe(round(far_rgnd[0]), round(far_gnd[0]), round(far_gnd[1]), far=True)
    draw_galv_tube(far_rtop, far_rgnd, bright_bias=0 if facing_right else -1)

    # Rear ground crossbar connecting far_rgnd -> near_rgnd
    draw_galv_tube(far_rgnd, near_rgnd, bright_bias=0)

    # --- 4) Schoolyard Anti-Tip Sandbag Weights (`転倒防止ウェイト`) on Rear Ground Pipe ---
    # Two canvas sandbag weights strapped across the rear ground bar at t=0.22 and t=0.74
    for wt in (0.22, 0.74):
        wx = round(far_rgnd[0] + (near_rgnd[0] - far_rgnd[0]) * wt)
        wy = round(far_rgnd[1] + (near_rgnd[1] - far_rgnd[1]) * wt)
        # Ground shadow of sandbag
        for sx in range(wx - 2, wx + 5):
            c.shadow(sx, wy + 2, inner=True)
            c.shadow(sx + 1, wy + 3, inner=False)
        # Plump saddlebag canvas weight (6x4 px) shaded from top-left
        for dy in range(-2, 2):
            for dx in range(-3, 3):
                if dy == -2 and dx in (-3, 2):
                    continue
                px_w, py_w = wx + dx, wy + dy
                if dx == -3 or (dy == -2 and dx < 1):
                    col = cream[5] if dy < 0 else cream[4]
                elif dx == 2 or dy == 1:
                    col = straw[0] if dx == 2 else straw[1]
                elif dx == 0:
                    # Blue nylon cinch strap around center of sandbag
                    col = blue[4] if dy < 0 else blue[2]
                else:
                    col = cream[4] if (dx < 0 and dy <= 0) else straw[3]
                c.set(px_w, py_w, col)

    # --- 5) Far (North) Vertical White Goalpost (x=far_top[0], y=5..31) ---
    def draw_white_vpost(xc: int, y0: int, y1: int, is_near: bool) -> None:
        """4px-wide painted glossy white tubular goalpost with strict top-left lighting."""
        # Foot flange plate at base y1
        c.hline(xc - 2, xc + 2, y1, steel[4] if is_near else steel[3])
        c.set(xc - 2, y1, steel[5])
        c.set(xc + 2, y1, steel[1])
        c.hline(xc - 2, xc + 2, y1 + 1, steel[1])

        for y in range(y0, y1):
            # Left lit edge, left-center bright white highlight, right-center cylinder, right dark rim
            c.set(xc - 2, y, cw[1] if is_near else cw[0])
            c.set(xc - 1, y, white[6] if is_near else white[5])
            c.set(xc, y, white[4] if is_near else cw[3])
            c.set(xc + 1, y, steel[1] if is_near else steel[0])
            # Red plastic net-retainer clips every 6px along the rear side of the post
            if (y - y0) % 6 == 3 and y < y1 - 2:
                clip_x = xc - 2 if facing_right else xc + 1
                c.set(clip_x, y, red[3])

        # Rounded top cap
        c.hline(xc - 1, xc, y0 - 1, white[6])
        c.set(xc - 2, y0 - 1, cw[2])
        c.set(xc + 1, y0 - 1, cw[1])

    draw_white_vpost(round(far_top[0]), round(far_top[1]), round(far_gnd[1]), is_near=False)

    # --- 6) Sloped Rear Net Wall (quad: far_rtop -> near_rtop -> near_rgnd -> far_rgnd) ---
    # Notice top-left light hits `goal-l`'s rear slope directly (faces West/up-left),
    # whereas `goal-r`'s rear slope faces East/up-right (away from top-left sun, cooler shade!).
    poly_rear_slope = [far_rtop, near_rtop, near_rgnd, far_rgnd]
    for y in range(5, 75):
        for x in range(0, 48):
            if point_in_poly(x + 0.5, y + 0.5, poly_rear_slope):
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if not (d1 or d2):
                    continue
                # Vertical & horizontal top-left light falloff
                sun_score = (75 - y) + (48 - x) * 0.6
                if facing_right:
                    # Direct top-left sunlight on left-sloping rear net
                    if d1 and d2:
                        col = white[6] if sun_score > 58 else white[4]
                    elif sun_score > 62:
                        col = white[5]
                    elif sun_score > 36:
                        col = cw[4]
                    else:
                        col = cw[2]
                else:
                    # Re-shaded for top-left light: right-sloping rear net is in half-shade!
                    if d1 and d2:
                        col = cw[5] if sun_score > 55 else cw[3]
                    elif sun_score > 58:
                        col = cw[4]
                    elif sun_score > 34:
                        col = cw[2]
                    else:
                        col = cw[1]
                c.set(x, y, col)

    # Rear upper galvanized spreader bar (far_rtop -> near_rtop) & far top shelf bar
    draw_galv_hpipe(round(far_rtop[0]), round(far_top[0]), round(far_top[1]), far=False)
    draw_galv_tube(far_rtop, near_rtop, bright_bias=1 if facing_right else 0)

    # --- 7) Horizontal Top Net Roof Shelf (quad: far_rtop -> far_top -> near_top -> near_rtop) ---
    # 2:1 foreshortened horizontal diamond lattice for unmistakable 3/4 top-plane readability!
    poly_top_roof = [far_rtop, far_top, near_top, near_rtop]
    for y in range(5, 47):
        for x in range(0, 48):
            if point_in_poly(x + 0.5, y + 0.5, poly_top_roof):
                h1 = (x + 2 * y) % 6 in (0, 1)
                h2 = (x - 2 * y) % 6 in (0, 1)
                if h1 and h2:
                    c.set(x, y, white[6])
                elif h1 or h2:
                    c.set(x, y, white[5] if (x + y < 56) else cw[4])

    # --- 8) Near (South / Foreground) Side Trapezoid Net & Frame ---
    poly_near_side = [near_rtop, near_top, near_gnd, near_rgnd]
    for y in range(46, 75):
        for x in range(0, 48):
            if point_in_poly(x + 0.5, y + 0.5, poly_near_side):
                d1 = (x + y) % 4 == 0
                d2 = (x - y) % 4 == 0
                if d1 and d2:
                    c.set(x, y, white[6] if y < 62 else white[4])
                elif d1 or d2:
                    c.set(x, y, white[5] if (x + y < 84) else (cw[3] if y < 68 else cw[2]))

    # Near ground runner bar, near angled rear stanchion, near top depth bar & diagonal elbow brace
    draw_galv_hpipe(round(near_rgnd[0]), round(near_gnd[0]), round(near_gnd[1]), far=False)
    draw_galv_tube(near_rtop, near_rgnd, bright_bias=1 if facing_right else 0)
    # Diagonal steel corner gusset brace at near top-rear elbow
    brace_a = (mxf(24), 46.0)
    brace_b = (
        near_rtop[0] + (near_rgnd[0] - near_rtop[0]) * 0.25,
        near_rtop[1] + (near_rgnd[1] - near_rtop[1]) * 0.25,
    )
    c.line(round(brace_a[0]), round(brace_a[1]), round(brace_b[0]), round(brace_b[1]), steel[5])
    c.line(round(brace_a[0]), round(brace_a[1]) + 1, round(brace_b[0]), round(brace_b[1]) + 1, steel[2])
    draw_galv_hpipe(round(near_rtop[0]), round(near_top[0]), round(near_top[1]), far=False)

    # --- 9) Foreground White Crossbar (far_top -> near_top) & Near Vertical White Goalpost ---
    steps_cb = int(abs(near_top[1] - far_top[1]) * 2) + 1
    cb_rows: dict[int, int] = {}
    for i in range(steps_cb + 1):
        t = i / steps_cb
        yi = round(far_top[1] + (near_top[1] - far_top[1]) * t)
        xi = round(far_top[0] + (near_top[0] - far_top[0]) * t)
        cb_rows[yi] = xi

    for yi, xi in sorted(cb_rows.items()):
        # 4px-wide glossy white crossbar strictly shaded from top-left
        c.set(xi - 2, yi, cw[1])
        c.set(xi - 1, yi, white[6])
        c.set(xi, yi, white[5] if yi < 28 else white[4])
        c.set(xi + 1, yi, cw[2])
        c.set(xi + 2, yi, steel[1])
        # Subtle red net clip dot on inner/back rim every 7px
        if yi % 7 == 2:
            c.set(xi - 2 if facing_right else xi + 2, yi, red[3])

    # Foreground Near Vertical Goalpost (drawn last so corner joint & post sit crisply in front!)
    draw_white_vpost(round(near_top[0]), round(near_top[1]), round(near_gnd[1]), is_near=True)

    # Molded corner elbow bolt caps at near_top and far_top
    for jt in (far_top, near_top):
        jx, jy = round(jt[0]), round(jt[1])
        c.rect(jx - 1, jy - 1, jx, jy, white[6])
        c.set(jx + 1, jy, cw[3])
        c.set(jx, jy + 1, steel[3])

    return c.save(filename)


def gen_goal_l() -> Path:
    return _build_soccer_goal(facing_right=True, filename="jp-ogv2-goal-l.png")


def gen_goal_r() -> Path:
    return _build_soccer_goal(facing_right=False, filename="jp-ogv2-goal-r.png")


# =============================================================================
# 3. jp-ogv2-hydrant-sign.png (16x48, 1x3) - Japanese Fire Hydrant Pole Sign
# =============================================================================
def gen_hydrant_sign() -> Path:
    c = Canvas(16, 48)
    red, maple = R["red"], R["maple"]
    white, cw = R["white"], R["coolwhite"]
    yel, org = R["yellow"], R["orange"]
    steel, kuro = R["steel"], R["kuro"]
    conc = R["concrete"]
    glass, navy = R["glass"], R["navy"]

    # --- Ground Contact Shadow (bottom-right, y=41..46) ---
    for y in range(42, 47):
        for x in range(4, 15):
            if y == 46 and (x < 6 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 13))
    c.shadow(13, 41, inner=False)
    c.shadow(14, 41, inner=False)

    # --- 3/4 Precast Concrete Base Plinth (x=3..12, y=39..45) ---
    # Top beveled concrete plane (y=39..41)
    c.hline(4, 11, 39, conc[2])
    c.hline(3, 12, 40, conc[5])
    c.set(3, 40, conc[6])
    c.set(12, 40, conc[3])
    c.hline(3, 12, 41, conc[6])
    c.set(11, 41, conc[4])
    c.set(12, 41, conc[2])
    # Front vertical concrete riser (y=42..45)
    for y in range(42, 45):
        for x in range(3, 13):
            if x == 3:
                col = conc[3] if y < 44 else conc[2]
            elif x == 12:
                col = conc[0]
            elif y == 42:
                col = conc[4] if x < 9 else conc[3]
            else:
                col = conc[3] if x < 8 else conc[2]
            c.set(x, y, col)
    c.hline(3, 12, 45, conc[0])

    # Bolted steel pole flange on top of concrete plinth (x=5..10, y=39..41)
    c.rect(5, 39, 10, 40, steel[4])
    c.set(5, 39, steel[6]); c.set(10, 39, steel[2])
    c.set(5, 40, steel[5]); c.set(6, 40, steel[6]); c.set(9, 40, steel[3]); c.set(10, 40, steel[1])
    # Anchor bolt dots
    c.set(5, 41, steel[2]); c.set(10, 41, steel[1])

    # --- White-and-Red Striped Tubular Steel Post (x=6..9, y=15..39) ---
    for y in range(15, 40):
        # 4px-pixel alternating red & white safety bands (y=23..38) + steel clamp zones (15..22, 39)
        if y == 39 or y in (15, 16, 22):
            c.set(6, y, steel[3])
            c.set(7, y, steel[6])
            c.set(8, y, steel[4])
            c.set(9, y, steel[1])
        else:
            is_red_band = ((y - 23) // 4) % 2 == 0
            if is_red_band:
                c.set(6, y, red[2])
                c.set(7, y, red[4] if y % 4 != 0 else red[5])
                c.set(8, y, red[3])
                c.set(9, y, maple[0])
            else:
                c.set(6, y, cw[2])
                c.set(7, y, white[6])
                c.set(8, y, cw[3])
                c.set(9, y, steel[1])

    # --- Small Side Convex Mirror Bracket + Yellow Municipal Advert Plate (y=16..22) ---
    # Side mini convex safety mirror / reflector bracket on left (x=1..3, y=17..20)
    c.set(3, 18, steel[3]); c.set(3, 19, steel[1])
    c.set(1, 17, steel[4]); c.set(2, 17, steel[5])
    c.set(1, 18, glass[6]); c.set(2, 18, glass[4])
    c.set(1, 19, glass[4]); c.set(2, 19, glass[2])
    c.set(1, 20, steel[2]); c.set(2, 20, steel[1])

    # Yellow sponsor/hydrant distance sub-plate (広告板, x=3..12, y=16..21 + 3D right edge x=13)
    c.hline(3, 12, 16, steel[5])       # top metal bezel
    c.set(12, 16, steel[3]); c.set(13, 16, steel[1])
    for y in range(17, 21):
        c.set(3, y, org[2])            # left warm outline
        c.set(12, y, org[1])           # right bezel
        c.set(13, y, steel[0])         # 3/4 cabinet thickness on right!
        for x in range(4, 12):
            c.set(x, y, yel[5] if (x + y < 24) else yel[4])
    c.hline(3, 12, 21, org[0])
    c.set(13, 21, steel[0])
    # Crisp micro-typography & directional red arrow inside yellow plate
    c.hline(4, 8, 18, navy[1])
    c.set(6, 18, yel[5])
    c.hline(4, 7, 19, kuro[2])
    # Red hydrant distance indicator arrow on right of yellow plate
    c.set(10, 18, red[3]); c.set(11, 18, red[3])
    c.set(10, 19, red[2]); c.set(10, 20, red[3])

    # --- Top Iconic Circular Crimson `消火栓` Sign Disc (cx=7.0, cy=8.0, r=6.2, y=2..14) ---
    cx, cy = 7.0, 8.0
    # 3/4 Metallic rear rim thickness on right & bottom-right (+1px offset)
    for y in range(2, 16):
        for x in range(2, 15):
            dx = (x - 1.0) - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if 5.2 <= d <= 6.35 and (dx > 0.5 or dy > 1.5):
                c.set(x, y, steel[1] if dx + dy > 4.0 else steel[3])

    # Front circular disc with white outer ring + crimson enamel face
    for y in range(1, 16):
        for x in range(1, 15):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > 6.3:
                continue
            if d >= 5.35:
                # Outer material-tinted bevel rim (sunlit silver-white top-left, dark crimson-steel bottom-right)
                if dx + dy < -2.0:
                    c.set(x, y, white[6])
                elif dx + dy < 1.5:
                    c.set(x, y, cw[3])
                else:
                    c.set(x, y, maple[0])
            elif d >= 4.45:
                # Crisp white circular inner ring of Japanese 消火栓 sign
                c.set(x, y, white[6] if (dx + dy < 1.0) else cw[4])
            else:
                # Rich crimson enamel interior shaded from top-left
                if dx + dy < -2.2:
                    c.set(x, y, red[4])
                elif dx + dy < 1.8:
                    c.set(x, y, red[3])
                else:
                    c.set(x, y, red[2] if dy < 2.5 else red[1])

    # Crisp 3-kanji `消 火 栓` pixel micro-glyphs across center (y=6..9, x=3..11)
    # `消` (x=3..4, y=6..9)
    c.set(3, 6, white[5]); c.set(4, 6, white[6])
    c.set(3, 7, cw[4]);    c.set(4, 7, white[6])
    c.set(3, 8, white[6]); c.set(4, 8, white[5])
    # `火` (x=6..8, y=6..9)
    c.set(7, 6, white[6])
    c.set(6, 7, white[5]); c.set(7, 7, white[6]); c.set(8, 7, white[5])
    c.set(6, 8, white[6]); c.set(8, 8, cw[4])
    # `栓` (x=10..11, y=6..9)
    c.set(10, 6, white[6]); c.set(11, 6, white[5])
    c.set(10, 7, white[6]); c.set(11, 7, white[6])
    c.set(10, 8, cw[4]);    c.set(11, 8, white[5])

    # Iconic white horizontal rule + downward pointer arrow at bottom of disc (y=10..11)
    c.hline(5, 9, 10, white[6])
    c.hline(6, 8, 11, white[5])
    c.set(7, 12, white[6])

    return c.save("jp-ogv2-hydrant-sign.png")


# =============================================================================
# 4. jp-ogv2-lot-board.png (16x48, 1x3) - Coin-Parking Illuminated P/Rate Board
# =============================================================================
def gen_lot_board() -> Path:
    c = Canvas(16, 48)
    blue, navy = R["blue"], R["navy"]
    yel, org = R["yellow"], R["orange"]
    red, grn, teal = R["red"], R["green"], R["teal"]
    white, cw = R["white"], R["coolwhite"]
    steel, kuro = R["steel"], R["kuro"]
    conc = R["concrete"]

    # --- Ground Contact Shadow (bottom-right, y=42..46) ---
    for y in range(43, 47):
        for x in range(3, 15):
            if y == 46 and (x < 5 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 13))
    c.shadow(13, 42, inner=False)
    c.shadow(14, 42, inner=False)

    # --- 3/4 Bolted Concrete & Steel Base Pad (x=2..12, y=41..45) ---
    c.hline(3, 11, 41, conc[5])
    c.hline(2, 12, 42, conc[6])
    c.set(11, 42, conc[4]); c.set(12, 42, conc[2])
    for y in range(43, 45):
        for x in range(2, 13):
            if x == 2:
                c.set(x, y, conc[3])
            elif x == 12:
                c.set(x, y, conc[0])
            else:
                c.set(x, y, conc[3] if (y == 43 and x < 9) else conc[2])
    c.hline(2, 12, 45, conc[0])

    # Bolted steel anchor plate (x=4..10, y=40..42)
    c.rect(4, 40, 10, 41, steel[4])
    c.hline(4, 9, 40, steel[6])
    c.set(10, 40, steel[2]); c.set(10, 41, steel[1])
    # 4 corner bolts
    c.set(4, 41, kuro[2]); c.set(9, 41, kuro[1])

    # --- Slim Twin/Central Steel Post + Power Conduit Box (y=34..40) ---
    for y in range(34, 41):
        c.set(5, y, steel[2])
        c.set(6, y, steel[6] if y > 34 else steel[3])
        c.set(7, y, steel[4] if y > 34 else steel[2])
        c.set(8, y, steel[2])
        c.set(9, y, steel[0])
    # Side meter/power junction box on right of post (x=9..11, y=35..38)
    c.rect(9, 35, 11, 38, steel[3])
    c.set(9, 35, steel[5]); c.set(10, 35, steel[5])
    c.vline(11, 35, 38, steel[1])
    c.hline(9, 11, 38, steel[0])

    # --- Illuminated 3/4 Sign Cabinet Body (x=1..12 front, x=13..14 3D side depth, y=2..34) ---
    # Top 3/4 Aluminum Weather Hood & Overhead Floodlight Bar (y=2..4, x=1..13)
    c.hline(4, 10, 1, steel[5])        # top LED lamp hood bracket
    c.set(6, 1, white[6]); c.set(7, 1, cw[5])
    c.hline(2, 12, 2, steel[3])
    c.hline(1, 12, 3, steel[6])        # sunlit 3/4 roof plane of cabinet
    c.set(1, 3, white[6]); c.set(12, 3, steel[4]); c.set(13, 3, steel[2])
    c.hline(1, 12, 4, steel[5])        # front hood lip
    c.set(13, 4, steel[2]); c.set(14, 4, steel[0])

    # 3/4 Receding Right Side Metal Cabinet Wall (x=13..14, y=5..33)
    for y in range(5, 34):
        c.set(13, y, steel[2] if y < 18 else steel[1])
        c.set(14, y, steel[0])
    c.hline(1, 13, 34, kuro[0])        # bottom cabinet shadow rim

    # Outer left & right front aluminum bezel (x=1 and x=12, y=5..33)
    for y in range(5, 34):
        c.set(1, y, steel[4] if y < 20 else steel[3])
        c.set(12, y, steel[2] if y < 20 else steel[1])

    # --- Section A: Blue-and-White `P` Header (x=2..11, y=5..12) ---
    for y in range(5, 13):
        for x in range(2, 12):
            if y == 5:
                col = blue[4] if x < 8 else blue[3]
            elif y == 12:
                col = navy[1]
            else:
                col = blue[4] if (x + y < 13) else (blue[3] if (x + y < 18) else blue[2])
            c.set(x, y, col)

    # Bold backlit white `P` glyph (x=3..7, y=6..11)
    c.vline(3, 6, 11, white[6])
    c.vline(4, 6, 11, white[6])
    c.hline(5, 6, 6, white[6])
    c.hline(5, 6, 9, white[5])
    c.set(7, 7, white[6]); c.set(7, 8, white[5])
    # `24h` yellow/orange pill badge on right of P header (x=9..11, y=6..9)
    c.rect(9, 6, 11, 8, yel[5])
    c.set(9, 7, org[3]); c.set(11, 7, org[3])
    c.hline(9, 11, 9, org[2])
    c.hline(9, 10, 10, white[5])

    # --- Section B: Glowing LED Vacancy (`空` / `満`) Display Window (x=2..11, y=13..17) ---
    c.rect(2, 13, 11, 17, kuro[0])
    c.hline(2, 11, 13, kuro[2])
    # Glowing emerald-green `空` (VACANT) LED character on left (x=3..6, y=14..16)
    c.hline(3, 6, 14, grn[5])
    c.set(3, 15, grn[4]); c.set(4, 15, grn[5]); c.set(5, 15, teal[4]); c.set(6, 15, grn[4])
    c.set(3, 16, grn[5]); c.set(5, 16, grn[4]); c.set(6, 16, grn[5])
    # Subtle LED divider + dim unlit red `満` cell on right (x=8..10, y=14..16)
    c.vline(7, 14, 16, kuro[1])
    c.rect(8, 14, 10, 16, red[0])
    c.set(9, 15, red[1])

    # --- Section C: Iconic Yellow-and-Charcoal Fare Tariff Panel (x=2..11, y=18..33) ---
    for y in range(18, 34):
        for x in range(2, 12):
            c.set(x, y, yel[5] if (x + y < 29) else (yel[4] if y < 31 else yel[3]))

    # Crimson `"最大料金"` (Max Rate) banner across top of yellow panel (y=19..20, x=3..10)
    c.hline(3, 10, 19, red[3])
    c.set(4, 19, white[6]); c.set(6, 19, white[5]); c.set(8, 19, white[6]); c.set(9, 19, white[5])
    c.hline(3, 10, 20, red[2])

    # White max-price callout box (`800` yen bold dark kuro digits, y=21..25, x=3..10)
    c.rect(3, 21, 10, 25, white[6])
    c.vline(10, 21, 25, cw[3])
    # Pixel digits `8 0 0` inside white callout (y=22..24)
    c.vline(4, 22, 24, kuro[1]); c.vline(5, 22, 24, kuro[0])
    c.set(7, 22, kuro[1]); c.set(7, 24, kuro[1]); c.vline(6, 22, 24, kuro[1])
    c.vline(9, 22, 24, kuro[1]); c.set(8, 23, red[3])

    # Daytime / Nighttime hourly rate rows (y=27..31, x=3..10)
    # Day row (sun orange icon + dark rate bars)
    c.hline(3, 10, 27, white[5])
    c.hline(3, 10, 28, white[6])
    c.set(3, 27, org[4]); c.set(3, 28, org[3])
    c.hline(5, 9, 27, kuro[1])
    c.hline(5, 8, 28, kuro[2])

    # Night row (navy moon icon + dark rate bars)
    c.hline(3, 10, 30, cw[5])
    c.hline(3, 10, 31, cw[4])
    c.set(3, 30, blue[3]); c.set(3, 31, navy[2])
    c.hline(5, 9, 30, kuro[1])
    c.hline(5, 7, 31, kuro[2])

    # Bottom black-and-yellow hazard/footer stripe (y=32..33, x=2..11)
    for x in range(2, 12):
        col = kuro[1] if (x % 2 == 0) else yel[4]
        c.set(x, 33, col)

    return c.save("jp-ogv2-lot-board.png")


# =============================================================================
# 5. jp-ogv2-lot-sandbox.png (48x32, 3x2) - Park Timber-Curbed Children's Sandbox
# =============================================================================
def gen_lot_sandbox() -> Path:
    c = Canvas(48, 32)
    cedar, wood, dw = R["cedar"], R["wood"], R["darkwood"]
    cream, straw, soil = R["cream"], R["straw"], R["soil"]
    red, maple = R["red"], R["maple"]
    blue, yel, white = R["blue"], R["yellow"], R["white"]
    steel, conc = R["steel"], R["concrete"]

    # --- Ground Contact Shadow (bottom-right, x=4..46, y=28..30 & right wall x=45..46) ---
    for y in range(28, 31):
        for x in range(4, 47):
            if y == 30 and (x < 6 or x > 45):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 45))
    for y in range(6, 29):
        c.shadow(45, y, inner=(y >= 8))
        if y >= 9:
            c.shadow(46, y, inner=False)

    # --- Sunken Warm Sand Interior (x=6..40, y=7..21) ---
    # Sculpted organic sand bed with curb cast shadow on North/West + gentle dunes & scooped hollows
    for y in range(7, 22):
        for x in range(6, 41):
            # Cast shadow inside North (y=7..8) & West (x=6..7) inner timber walls
            if y == 7 or x == 6:
                col = cream[1] if (y == 7 and x < 34) else straw[1]
            elif y == 8 or x == 7:
                col = cream[2] if ((x + y) % 3 != 0) else cream[3]
            else:
                # Smooth sculpted sand ripples (NO 1px polka-dot noise!)
                wave = (x * 2 + y * 5) % 17
                lit_zone = (x + y) < 34
                if wave in (0, 1, 2):
                    col = cream[6] if lit_zone else cream[5]
                elif wave in (8, 9):
                    col = cream[3] if lit_zone else straw[3]
                else:
                    col = cream[5] if lit_zone else cream[4]
            c.set(x, y, col)

    # Soft sculpted sand dune crest sweeping gently in upper-right & lower-left
    for dx in range(8):
        c.set(22 + dx, 10 + (dx // 4), cream[6])
        c.set(23 + dx, 11 + (dx // 4), cream[5])
        c.set(8 + dx, 19 + (dx // 5), cream[6])

    # --- Hero Prop 1: Molded Sandcastle Turret (`砂のお城`, x=10..21, y=9..18) ---
    # Scooped sand moat hollow around castle base
    for y in range(15, 19):
        for x in range(10, 22):
            if (x in (10, 21)) and y in (15, 18):
                continue
            c.set(x, y, cream[2] if x < 16 else straw[2])
    # Cast shadow of sandcastle to bottom-right (x=18..22, y=13..18)
    for y in range(14, 18):
        for x in range(18, 22):
            if x + y <= 38:
                c.set(x, y, cream[1] if x <= 20 else cream[2])

    # Lower molded rampart wall (x=11..19, y=13..17)
    for y in range(13, 18):
        for x in range(11, 20):
            if y == 13 and x in (11, 19):
                continue
            if x <= 13:
                col = cream[6] if y < 16 else cream[5]
            elif x <= 16:
                col = cream[4] if y < 17 else cream[3]
            else:
                col = straw[3] if x == 17 else straw[2]
            c.set(x, y, col)
    # Tiny dark arched sandcastle gate tunnel (x=14..16, y=15..17)
    c.set(15, 15, soil[2])
    c.rect(14, 16, 16, 17, soil[1])
    c.set(15, 17, soil[0])

    # Upper bucket-molded crenellated turret (x=13..17, y=9..13)
    # 3 tiny battlements at y=9 (x=13, 15, 17)
    c.set(13, 9, cream[6]); c.set(15, 9, cream[5]); c.set(17, 9, straw[3])
    for y in range(10, 14):
        c.set(13, y, cream[6])
        c.set(14, y, cream[5])
        c.set(15, y, cream[4])
        c.set(16, y, straw[3])
        c.set(17, y, straw[2])
    # Tiny turret window slit
    c.set(15, 11, soil[2])

    # --- Hero Prop 2: Tiny Plastic Blue Shovel (`青いスコップ`, x=22..28, y=15..20) ---
    # Little mound of freshly dug sand under shovel blade
    c.rect(21, 18, 24, 20, cream[5])
    c.set(22, 18, cream[6]); c.set(24, 20, cream[3])
    # Cast shadow under shovel handle
    c.line(24, 19, 28, 17, cream[1])
    # Concave blue plastic scoop blade (x=22..24, y=17..19)
    c.set(22, 18, blue[5]); c.set(23, 18, blue[4]); c.set(24, 18, blue[3])
    c.set(22, 19, blue[4]); c.set(23, 19, blue[2]); c.set(24, 19, blue[1])
    c.set(23, 17, blue[5])
    # Diagonal shaft & D-grip handle (x=25..28, y=15..17)
    c.set(25, 17, blue[4]); c.set(26, 16, blue[4])
    c.set(27, 15, blue[5]); c.set(28, 15, blue[3])
    c.set(28, 16, blue[2]); c.set(27, 16, cream[4])  # open D-handle loop!

    # --- Hero Prop 3: Tiny Plastic Red Bucket (`赤いバケツ`, x=30..36, y=10..17) ---
    # Bucket cast shadow onto sand bottom-right (x=35..38, y=14..17)
    c.rect(35, 15, 37, 17, cream[1])
    c.set(38, 16, cream[2])
    # Tapered glossy red bucket body (y=12..17, x=30..35)
    for y in range(12, 18):
        x_l = 30 if y <= 14 else 31
        x_r = 35 if y <= 15 else 34
        for x in range(x_l, x_r + 1):
            if y == 17:
                col = maple[1] if x < 33 else maple[0]
            elif x == x_l:
                col = red[4]
            elif x == x_l + 1:
                col = red[5]  # crisp glossy vertical highlight!
            elif x == x_r:
                col = maple[1] if y < 15 else maple[0]
            else:
                col = red[3] if y < 15 else red[2]
            c.set(x, y, col)

    # 3/4 Open Bucket Rim + Heaped Sand Inside Mouth (x=30..35, y=10..12)
    c.hline(31, 34, 10, red[4])
    c.set(30, 11, red[5]); c.set(35, 11, red[2])
    # Warm sand heaped inside the red bucket mouth!
    c.hline(31, 34, 11, cream[6])
    c.set(33, 11, cream[5]); c.set(34, 11, cream[4])
    c.hline(31, 34, 12, red[5])
    c.set(34, 12, red[3])
    # Curved white/yellow plastic bail handle resting to the side (x=29..31, y=12..14)
    c.set(29, 12, white[6]); c.set(29, 13, yel[5]); c.set(30, 14, yel[4])

    # --- 3/4 Beveled Timber Park Sandbox Curbing (`木枠縁石`, x=2..44, y=3..28) ---
    # 1) Back (North) Timber Beam (x=2..44, y=3..6)
    c.hline(3, 43, 3, wood[1])
    c.set(2, 3, CLEAR); c.set(44, 3, CLEAR)  # chamfered outer corners
    for x in range(2, 45):
        # Plank joints at x=16, 30
        if x in (16, 30):
            c.set(x, 4, wood[2])
            c.set(x, 5, wood[1])
        elif x in (2, 44):
            c.set(x, 4, wood[2] if x == 2 else wood[0])
            c.set(x, 5, wood[1] if x == 2 else wood[0])
        else:
            c.set(x, 4, cedar[6] if x < 24 else cedar[5])
            c.set(x, 5, cedar[5] if x < 28 else cedar[4])
    # Inner South-facing vertical step of back beam (y=6, x=5..41)
    for x in range(5, 42):
        c.set(x, 6, wood[2] if x < 26 else wood[1])

    # 2) Left (West) Timber Beam (x=2..5, y=4..24)
    for y in range(4, 25):
        c.set(2, y, wood[1] if y < 18 else wood[0])
        if y == 14:
            c.set(3, y, wood[2]); c.set(4, y, wood[2])
        else:
            c.set(3, y, cedar[6] if y < 15 else cedar[5])
            c.set(4, y, cedar[5] if y < 16 else cedar[4])
        if 6 <= y <= 21:
            c.set(5, y, wood[2] if y < 15 else wood[1])  # inner vertical wall

    # 3) Right (East) Timber Beam (x=41..44, y=4..24)
    for y in range(4, 25):
        if 6 <= y <= 21:
            # Inner West-facing wall catches top-left sunlight!
            c.set(41, y, cedar[5] if y < 16 else wood[5])
        if y == 14:
            c.set(42, y, wood[2]); c.set(43, y, wood[1])
        else:
            c.set(42, y, cedar[4] if y < 16 else cedar[3])
            c.set(43, y, cedar[3] if y < 14 else wood[4])
        c.set(44, y, wood[0])

    # 4) Front (South) Timber Beam: Broad 3/4 Seating Top (y=22..24) + Front Vertical Face (y=25..28)
    c.hline(5, 41, 22, wood[3])
    for x in range(2, 45):
        if x in (2, 44):
            c.set(x, 23, wood[2] if x == 2 else wood[0])
            c.set(x, 24, wood[1] if x == 2 else wood[0])
        elif x in (16, 30):
            c.set(x, 23, wood[3])
            c.set(x, 24, wood[2])
        else:
            c.set(x, 23, cedar[6] if x < 28 else cedar[5])
            c.set(x, 24, cedar[5] if x < 24 else cedar[4])

    # Shaded vertical front timber face (y=25..27) + recessed concrete curb footing (y=28)
    for y in range(25, 28):
        for x in range(2, 45):
            if y == 27 and x in (2, 44):
                continue
            if x == 2:
                col = wood[1]
            elif x == 44:
                col = dw[0]
            elif x in (16, 30):
                col = dw[1]
            elif y == 25:
                col = wood[4] if x < 24 else wood[3]
            elif y == 26:
                col = wood[3] if x < 20 else wood[2]
            else:
                col = wood[1] if x < 28 else dw[1]
            c.set(x, y, col)

    # Precast concrete park curb stones peeking along base y=28 (x=3..43)
    for x in range(3, 44):
        c.set(x, 28, conc[1] if (x in (16, 30) or x > 36) else conc[2])

    # Chamfered galvanized corner bolt brackets on the 4 timber joints
    for bx, by in [(3, 4), (42, 4), (3, 23), (42, 23)]:
        c.set(bx, by, steel[5])
        c.set(bx + 1, by, steel[3])

    return c.save("jp-ogv2-lot-sandbox.png")


# =============================================================================
# 6. jp-ogv2-mark-lockplate.png (16x16, 1x1) - Coin-Parking Wheel-Lock Flap Plate
# =============================================================================
def gen_mark_lockplate() -> Path:
    c = Canvas(16, 16)
    steel, kuro, asph = R["steel"], R["kuro"], R["asphalt"]
    yel, org = R["yellow"], R["orange"]

    # --- Ground Contact Shadow (bottom-right, x=2..15, y=13..14 & right edge x=14) ---
    for x in range(2, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for y in range(5, 14):
        c.shadow(14, y, inner=(y <= 12))

    # --- Heavy Chamfered Steel Ground Baseplate (x=1..13, y=4..13) ---
    # Top sloped drive-over steel bevel (y=4, x=2..12)
    c.hline(2, 12, 4, steel[5])
    c.set(2, 4, steel[6]); c.set(11, 4, steel[4]); c.set(12, 4, steel[2])

    # Main steel deck body (x=1..13, y=5..12)
    for y in range(5, 13):
        for x in range(1, 14):
            if x == 1:
                col = steel[5] if y < 10 else steel[4]
            elif x == 13:
                col = steel[1] if y < 10 else steel[0]
            elif y == 12:
                # Front sunlit steel bevel lip
                col = steel[5] if x < 8 else steel[4]
            else:
                # Subtle brushed steel deck + oil-stained center well
                col = steel[4] if (x + y < 12) else steel[3]
            c.set(x, y, col)

    # Bottom 1px steel baseplate thickness edge (y=13, x=1..13)
    c.hline(2, 12, 13, steel[0])
    c.set(1, 13, steel[1]); c.set(13, 13, kuro[0])

    # Left-side hydraulic actuator housing & glowing sensor indicator (x=2..3, y=5..11)
    c.rect(2, 6, 3, 10, steel[4])
    c.set(2, 6, steel[6])
    c.set(2, 8, org[4])   # glowing amber/orange lock-active LED!
    c.set(3, 8, kuro[2])
    # 4 recessed corner anchor bolts on baseplate
    for bx, by in [(2, 5), (12, 5), (2, 11), (12, 11)]:
        c.set(bx, by, steel[1])

    # Recessed dark oil/grease well & hydraulic cylinder strut under raised flap (x=4..11, y=8..11)
    c.rect(4, 9, 11, 11, asph[1])
    c.hline(5, 11, 11, kuro[0])  # deep cast shadow under raised flap
    # Central silver hydraulic piston rod propping flap up
    c.set(7, 9, steel[6]); c.set(8, 9, steel[3])
    c.set(7, 10, steel[5]); c.set(8, 10, steel[2])

    # --- Raised 3/4 Angled Wheel-Lock Flap with Yellow/Charcoal Hazard Stripes (x=4..12, y=2..8) ---
    # Top rounded yellow/silver tire-stop bar (y=2, x=4..11)
    c.hline(4, 11, 2, yel[5])
    c.set(4, 2, steel[6]); c.set(11, 2, yel[4]); c.set(12, 2, org[1])

    # Diagonal hazard-striped flap face (`虎模様`, y=3..8, x=4..11) + 3D right flap thickness (x=12)
    for y in range(3, 9):
        c.set(12, y, kuro[0] if y > 4 else steel[1])  # 3D side edge of raised steel flap
        for x in range(4, 12):
            if y == 8:
                # Bottom hinge knuckle barrel
                col = steel[3] if (x % 2 == 0) else steel[1]
            else:
                # Crisp 2px diagonal yellow & dark-charcoal hazard stripes (zero #000000!)
                is_yellow = ((x + y) % 4) < 2
                if is_yellow:
                    col = yel[5] if (x + y < 11) else (yel[4] if x < 10 else yel[3])
                else:
                    col = kuro[2] if (x + y < 10) else kuro[1]
            c.set(x, y, col)

    return c.save("jp-ogv2-mark-lockplate.png")


def main() -> None:
    outputs = [
        gen_goal_l(),
        gen_goal_r(),
        gen_hydrant_sign(),
        gen_lot_board(),
        gen_lot_sandbox(),
        gen_mark_lockplate(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
