#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G36) — Gothic Manor Architecture B.

Generates ONLY 3 museum-grade 3/4 pixel-art Gothic Manor buildings strictly
locked to `palettes/gothic-manor.json` (pv=0, av=0, zero #000000):

  1. gm-w12-family-mausoleum.png   (80x96,  5x6) — 귀족 가문 석조 영묘 납골당
  2. gm-w12-conservatory-glass.png (112x96, 7x6) — 독초가 자라는 깨진 유리 온실 별채
  3. gm-w12-caretaker-lodge.png    (80x96,  5x6) — 묘지기 석조 오두막

Strict Gold Standard Architectural Directives:
  - Material-colored [0] soft contours (`stone[0]`, `pavement[0]`, `kawara[0]`,
    `kuro[0]`, `wood[0]`, `darkwood[0]`, `glass[0]`, `moss[0]`, `foliage[0]`)
    — ZERO uniform `#000000` black rectangular borders!
  - Unmistakable 3/4 roofs (36-40% vertical roof depth) with clear receding
    north-south ridge spines joining east-west skyline ridges.
  - Deep multi-layered interior scenes behind iron crypt bars, conservatory
    lancet glass (glowing toxic nightshade, Venus flytraps, стеклянные
    alchemical cloches), and diamond-leaded cottage casements.
  - Centered portals (`dx = (w - 2) // 2`: `x=24..55` on 5-wide, `x=40..71`
    on 7-wide) with grounded stone thresholds and organic contact shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g36"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> tuple[dict[str, list[Color]], dict[Color, tuple[str, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    rev: dict[Color, tuple[str, int]] = {}
    for name, hexes in raw.items():
        cols = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
        ramps[name] = cols
        for idx, col in enumerate(cols):
            if col not in rev:
                rev[col] = (name, idx)
    return ramps, rev


R, REV_RAMP = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def step_tone(col: Color, delta: int) -> Color:
    """Shift an existing palette color along its own ramp while keeping pv=0."""
    if col[3] == 0 or col not in REV_RAMP:
        return col
    rname, idx = REV_RAMP[col]
    return C(rname, idx + delta)


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Strict binary-alpha, palette-locked integer pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_if_empty(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def brighten(self, x: int, y: int, delta: int = 1) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            cur = self.px[y][x]
            if cur[3] == 255:
                self.px[y][x] = step_tone(cur, delta)

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h, yb + 1)):
            row = self.px[y]
            for x in range(max(0, xa), min(self.w, xb + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: Color, fill: Color | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bevel_box(
        self, x0: int, y0: int, x1: int, y1: int, outer: Color, hi_tl: Color, sh_br: Color, fill: Color | None = None
    ) -> None:
        if fill is not None:
            self.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill)
        self.box(x0, y0, x1, y1, outer)
        if x1 - x0 >= 2 and y1 - y0 >= 2:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi_tl)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi_tl)
            self.hline(x0 + 1, x1 - 1, y1 - 1, sh_br)
            self.vline(x1 - 1, y0 + 2, y1 - 1, sh_br)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly_fill(self, pts: list[tuple[int, int]], c: Color) -> None:
        if len(pts) < 3:
            return
        ys = [pt[1] for pt in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            yf = y + 0.5
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yf < y1) or (y1 <= yf < y0):
                    t = (yf - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, c)

    def disc(self, cx: int, cy: int, r: float, c: Color) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    self.p(cx + dx, cy + dy, c)

    def radial_glow(
        self,
        cx: int,
        cy: int,
        r_inner: float,
        r_outer: float,
        only_opaque: bool = True,
    ) -> None:
        """Warm/brighten nearby opaque pixels by +1 or +2 steps along their material ramp."""
        ro = int(math.ceil(r_outer))
        for dy in range(-ro, ro + 1):
            for dx in range(-ro, ro + 1):
                d = math.hypot(dx, dy)
                if d > r_outer:
                    continue
                x, y = cx + dx, cy + dy
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                cur = self.px[y][x]
                if only_opaque and cur[3] == 0:
                    continue
                if d <= r_inner:
                    self.brighten(x, y, 2)
                else:
                    self.brighten(x, y, 1)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        img.putdata(flat)
        return img


# ---------------------------------------------------------------------------
# Shared Masonry, Foliage & Botanical Craft Helpers
# ---------------------------------------------------------------------------


def draw_moss_tuft(
    cv: Canvas,
    cx: int,
    cy: int,
    size: int = 3,
    seed: int = 1,
    lush: bool = False,
) -> None:
    """Clustered 2-4px Beodeul-style moss/lichen cushion with moss[0] contour."""
    c_out = C("foliage", 0) if lush else C("moss", 0)
    c_sh = C("foliage", 2) if lush else C("moss", 1)
    c_mid = C("foliage", 3) if lush else C("moss", 2)
    c_hi = C("foliage", 4) if lush else C("moss", 3)
    c_tip = C("foliage", 5) if lush else C("moss", 4)

    offsets: list[tuple[int, int]] = []
    for dy in range(-size, size + 1):
        for dx in range(-size - 1, size + 2):
            n = _hnoise(cx + dx, cy + dy, seed)
            dist = abs(dx) * 0.85 + abs(dy) * 1.15
            if dist <= size - 0.25 + (n % 3) * 0.32:
                offsets.append((dx, dy))

    occ = set(offsets)
    for dx, dy in offsets:
        x, y = cx + dx, cy + dy
        is_edge = any(
            (dx + ex, dy + ey) not in occ
            for ex, ey in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge and (dx > 0 or dy > 0):
            cv.p(x, y, c_out)
        elif is_edge:
            cv.p(x, y, c_sh)
        elif dx <= 0 and dy <= 0:
            cv.p(x, y, c_tip if (dx + dy <= -2 and size >= 3) else c_hi)
        elif dx + dy <= 1:
            cv.p(x, y, c_mid)
        else:
            cv.p(x, y, c_sh)


def draw_creeping_ivy(
    cv: Canvas,
    pts: list[tuple[int, int]],
    seed: int = 7,
    thorny_purple: bool = False,
) -> None:
    """Organic creeping vine stem with multi-pixel leaf clusters along path."""
    stem_dark = C("ink", 0) if thorny_purple else C("foliage", 0)
    stem_mid = C("maple", 2) if thorny_purple else C("moss", 2)
    leaf_sh = C("foliage", 1)
    leaf_mid = C("green", 2) if thorny_purple else C("foliage", 3)
    leaf_hi = C("green", 4) if thorny_purple else C("foliage", 4)

    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cv.line(x0, y0, x1, y1, stem_dark)
        cv.p(x0, y0 - 1, stem_mid)

    for idx, (lx, ly) in enumerate(pts):
        n = _hnoise(lx, ly, seed + idx)
        side = -1 if idx % 2 == 0 else 1
        bx = lx + side * (1 + (n % 2))
        by = ly + ((n >> 2) % 3 - 1)
        # 2x2 / 3x2 clustered leaf lobe
        cv.p(bx, by + 1, stem_dark)
        cv.p(bx + side, by + 1, leaf_sh)
        cv.p(bx, by, leaf_mid)
        cv.p(bx + side, by, leaf_mid)
        cv.p(bx, by - 1, leaf_hi)
        if thorny_purple and idx % 2 == 1:
            # Tiny pale thorn barb
            cv.p(lx - side, ly, C("straw", 4))


def draw_dressed_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    course_h: int = 6,
    block_w: int = 11,
    seed: int = 11,
    cool_right_from: int = 44,
) -> None:
    """Weathered Gothic dressed limestone ashlar with top-left bevel & damp base."""
    for y in range(y0, y1 + 1):
        rel_y = y - y0
        course = rel_y // course_h
        in_y = rel_y % course_h
        damp = 1 if y >= y1 - 8 else 0
        stagger = (course % 2) * (block_w // 2)

        for x in range(x0, x1 + 1):
            rel_x = x - x0 + stagger
            b_idx = rel_x // block_w
            in_x = rel_x % block_w
            bn = _hnoise(b_idx, course, seed)
            pn = _hnoise(x, y, seed + 31)

            right_shade = 1 if x >= cool_right_from else 0
            use_pave = (bn % 3 == 0) or right_shade == 1

            # Horizontal & vertical mortar joints
            if in_y == course_h - 1:
                col = C("pavement", 1) if (use_pave or damp) else C("stone", 1)
                cv.p(x, y, col)
                continue
            if in_x == block_w - 1:
                col = C("pavement", 1) if use_pave else C("stone", 2 - damp)
                cv.p(x, y, col)
                continue

            base_idx = 3 - damp - right_shade + (1 if bn % 5 == 0 else 0)
            if bn % 7 == 0:
                base_idx -= 1
            base_idx = max(1, min(5, base_idx))

            ramp = "pavement" if use_pave else ("concrete" if bn % 6 == 1 else "stone")
            col = C(ramp, base_idx)

            # Crisp partial top-left stone bevel highlight
            if in_y == 0 and 1 <= in_x <= block_w - 3 and not damp:
                if (bn + in_x) % 3 != 0:
                    col = C(ramp, min(5, base_idx + 1))
            elif in_x == 0 and 1 <= in_y <= course_h - 3 and not damp and not right_shade:
                col = C(ramp, min(5, base_idx + 1))
            # Subtle surface pitting / hair crack
            elif pn % 29 == 0:
                col = C(ramp, max(1, base_idx - 1))

            cv.p(x, y, col)


def draw_fieldstone_masonry(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int = 23,
    cool_x: int = 50,
) -> None:
    """Irregular coursed Tudor-Gothic grey-brown fieldstone rubble wall."""
    # Fill warm lime-earth mortar bed first
    for y in range(y0, y1 + 1):
        damp = y >= y1 - 7
        for x in range(x0, x1 + 1):
            n = _hnoise(x, y, seed + 5)
            if damp:
                cv.p(x, y, C("soil", 1 if n % 2 == 0 else 2))
            else:
                cv.p(x, y, C("soil", 2 if n % 3 != 0 else 3))

    # Lay staggered organic fieldstone courses (heights 4..6px)
    cy = y0
    row_idx = 0
    while cy <= y1 - 2:
        ch = 5 if row_idx % 3 != 1 else 4
        if cy + ch - 1 > y1:
            ch = y1 - cy + 1
        cx = x0 - ((row_idx % 2) * 4)
        col_idx = 0
        while cx <= x1:
            n = _hnoise(col_idx, row_idx, seed)
            bw = 6 + (n % 5)  # 6..10 px wide boulder
            sx0 = max(x0, cx)
            sx1 = min(x1, cx + bw - 2)
            sy0 = cy
            sy1 = min(y1, cy + ch - 2)
            if sx1 - sx0 >= 2 and sy1 - sy0 >= 2:
                damp = sy1 >= y1 - 6
                shaded = sx0 >= cool_x
                ramp = (
                    "flagstone"
                    if n % 3 == 0
                    else ("stone" if n % 3 == 1 else "soil")
                )
                base_i = 3 - (1 if damp else 0) - (1 if shaded and ramp != "soil" else 0)
                if ramp == "soil":
                    base_i = max(2, min(4, base_i + 1))
                else:
                    base_i = max(1, min(4, base_i))

                c_body = C(ramp, base_i)
                c_hi = C(ramp, min(len(R[ramp]) - 2, base_i + 1))
                c_sh = C(ramp, max(1, base_i - 1))

                for py in range(sy0, sy1 + 1):
                    for px in range(sx0, sx1 + 1):
                        # Rounded boulder corners
                        is_corner = (px in (sx0, sx1)) and (py in (sy0, sy1))
                        if is_corner and (bw >= 7 or ch >= 5):
                            continue
                        if py == sy0 and px < sx1:
                            cv.p(px, py, c_hi)
                        elif px == sx0 and py < sy1 and not shaded:
                            cv.p(px, py, c_hi)
                        elif py == sy1 or px == sx1:
                            cv.p(px, py, c_sh)
                        else:
                            pn = _hnoise(px, py, seed + 99)
                            cv.p(px, py, c_sh if pn % 13 == 0 else c_body)

            cx += bw
            col_idx += 1
        cy += ch
        row_idx += 1


# ===========================================================================
# BUILDING 1: gm-w12-family-mausoleum.png (5x6 tiles = 80x96 px)
# Weathered Neoclassical-Gothic Noble Family Stone Mausoleum & Crypt
# ===========================================================================


def _draw_mausoleum_urn(cv: Canvas, cx: int, y_base: int, shaded_side: bool = False) -> None:
    """Carved stone funerary urn finial atop corner acroterion pedestal."""
    s_out = C("pavement", 0) if shaded_side else C("stone", 0)
    s_dark = C("pavement", 1) if shaded_side else C("stone", 2)
    s_mid = C("pavement", 3) if shaded_side else C("stone", 4)
    s_hi = C("pavement", 4) if shaded_side else C("stone", 5)
    s_top = C("stone", 5) if shaded_side else C("stone", 6)

    # Square acroterion pedestal (7px wide, 6px tall: y_base-5 .. y_base)
    cv.box(cx - 3, y_base - 5, cx + 3, y_base, s_out, s_mid)
    cv.hline(cx - 3, cx + 3, y_base - 5, s_top)
    cv.hline(cx - 2, cx + 1, y_base - 4, s_hi)
    cv.vline(cx + 2, y_base - 4, y_base - 1, s_dark)
    cv.hline(cx - 4, cx + 4, y_base - 5, s_out)
    cv.hline(cx - 3, cx + 2, y_base - 5, s_top)

    # Urn foot & stem (y_base-8 .. y_base-6)
    cv.hline(cx - 2, cx + 2, y_base - 6, s_out)
    cv.hline(cx - 1, cx + 1, y_base - 6, s_mid)
    cv.p(cx - 1, y_base - 7, s_out)
    cv.p(cx, y_base - 7, s_hi)
    cv.p(cx + 1, y_base - 7, s_out)

    # Gadrooned funerary urn bowl + side handles (y_base-13 .. y_base-8)
    for dy, hw in ((-8, 2), (-9, 3), (-10, 3), (-11, 3), (-12, 2)):
        yy = y_base + dy
        cv.hline(cx - hw, cx + hw, yy, s_out)
        if hw >= 2:
            cv.hline(cx - hw + 1, cx + hw - 1, yy, s_mid)
            cv.p(cx - hw + 1, yy, s_hi)
            if hw == 3:
                cv.p(cx + hw - 1, yy, s_dark)
    # Mourning swag drape across urn belly
    cv.p(cx - 1, y_base - 10, s_top)
    cv.p(cx, y_base - 9, s_hi)
    cv.p(cx + 1, y_base - 10, s_dark)

    # Conical lid & carved stone flame finial (y_base-16 .. y_base-13)
    cv.hline(cx - 2, cx + 2, y_base - 13, s_out)
    cv.hline(cx - 1, cx + 1, y_base - 13, s_top)
    cv.p(cx - 1, y_base - 14, s_out)
    cv.p(cx, y_base - 14, s_top)
    cv.p(cx + 1, y_base - 14, s_out)
    cv.p(cx, y_base - 15, s_hi)
    cv.p(cx, y_base - 16, s_out)


def _draw_mausoleum_acroterion_cross(cv: Canvas, cx_l: int, y_apex: int) -> None:
    """Central Gothic-Neoclassical stepped plinth & stone cross/obelisk finial."""
    # cx_l = 39 (center pair 39..40)
    s_out = C("stone", 0)
    s_sh = C("pavement", 2)
    s_mid = C("stone", 4)
    s_hi = C("stone", 6)
    s_glint = C("coolwhite", 5)

    # Molded saddle block straddling pediment apex (y_apex-3 .. y_apex+1)
    cv.box(cx_l - 2, y_apex - 3, cx_l + 3, y_apex + 1, s_out, s_mid)
    cv.hline(cx_l - 1, cx_l + 1, y_apex - 2, s_hi)
    cv.vline(cx_l + 2, y_apex - 2, y_apex, s_sh)

    # Vertical Gothic stone cross shaft (y_apex-12 .. y_apex-3, x=38..41)
    cv.rect(cx_l - 1, y_apex - 12, cx_l + 2, y_apex - 4, s_out)
    cv.vline(cx_l, y_apex - 11, y_apex - 4, s_hi)
    cv.vline(cx_l + 1, y_apex - 11, y_apex - 4, s_mid)

    # Cross arms (y_apex-9 .. y_apex-7, x=35..44)
    cv.rect(cx_l - 4, y_apex - 9, cx_l + 5, y_apex - 7, s_out)
    cv.hline(cx_l - 3, cx_l + 4, y_apex - 8, s_mid)
    cv.hline(cx_l - 3, cx_l, y_apex - 8, s_hi)
    # Trefoil/diamond boss at crossing
    cv.p(cx_l, y_apex - 8, s_glint)
    cv.p(cx_l + 1, y_apex - 8, s_hi)
    cv.p(cx_l, y_apex - 12, s_hi)
    cv.p(cx_l + 1, y_apex - 12, s_out)


def _draw_tympanum_winged_skull_hourglass(cv: Canvas) -> None:
    """Crisp bas-relief of a Winged Skull + Hourglass inside the mausoleum pediment."""
    s_cut = C("ink", 0)
    s_undercut = C("stone", 0)
    s_sh = C("pavement", 2)
    s_mid = C("stone", 4)
    s_hi = C("stone", 5)
    s_bright = C("stone", 6)
    s_bone = C("coolwhite", 4)

    # --- 1. Spread 3-Tier Carved Stone Wings (Left x=20..35, Right x=44..59, y=24..35) ---
    # Left wing (sunlit top-left edge)
    left_feathers = [
        # Upper primary sweep
        ((35, 26), (21, 24), s_bright, s_hi),
        ((35, 28), (20, 27), s_hi, s_mid),
        # Middle secondary row
        ((35, 30), (22, 30), s_hi, s_mid),
        ((35, 32), (25, 33), s_mid, s_sh),
        # Lower tertial feathers
        ((36, 33), (29, 35), s_mid, s_sh),
    ]
    for (x0, y0), (x1, y1), col_top, col_low in left_feathers:
        cv.line(x0, y0, x1, y1, col_top)
        cv.line(x0, y0 + 1, x1 + 1, y1 + 1, col_low)
        cv.p(x1 - 1, y1, s_undercut)
        cv.p(x1, y1 + 1, s_undercut)

    # Right wing (cooler 3/4 relief shade)
    right_feathers = [
        ((44, 26), (58, 24), s_hi, s_mid),
        ((44, 28), (59, 27), s_mid, s_sh),
        ((44, 30), (57, 30), s_mid, s_sh),
        ((44, 32), (54, 33), s_sh, C("pavement", 1)),
        ((43, 33), (50, 35), s_sh, C("pavement", 1)),
    ]
    for (x0, y0), (x1, y1), col_top, col_low in right_feathers:
        cv.line(x0, y0, x1, y1, col_top)
        cv.line(x0, y0 + 1, x1 - 1, y1 + 1, col_low)
        cv.p(x1 + 1, y1, s_undercut)
        cv.p(x1, y1 + 1, s_undercut)

    # Vertical feather-cleft notches on both wings so individual plumes read at 1x
    for fx in (24, 28, 32):
        cv.p(fx, 26, s_undercut)
        cv.p(fx + 1, 29, s_undercut)
        cv.p(fx + 2, 32, s_undercut)
    for fx in (47, 51, 55):
        cv.p(fx, 26, s_undercut)
        cv.p(fx - 1, 29, s_undercut)
        cv.p(fx - 2, 32, s_undercut)

    # --- 2. Carved Noble Skull (x=36..43, y=20..28) ---
    # Undercut drop-shadow halo around cranium
    cv.box(35, 20, 44, 28, s_undercut)
    # Cranium dome (y=21..24, x=36..43)
    cv.hline(37, 42, 21, s_bone)
    cv.hline(36, 43, 22, s_bright)
    cv.p(43, 22, s_mid)
    cv.hline(36, 43, 23, s_hi)
    cv.p(36, 23, s_bone)
    cv.p(43, 23, s_sh)

    # Brow & deep dark eye sockets (y=24..25)
    cv.hline(36, 43, 24, s_hi)
    cv.hline(36, 43, 25, s_mid)
    # Left socket (x=37..38, y=24..25) & Right socket (x=41..42, y=24..25)
    cv.rect(37, 24, 38, 25, s_cut)
    cv.rect(41, 24, 42, 25, s_cut)
    # Nasal bridge between sockets
    cv.p(39, 24, s_bright)
    cv.p(40, 24, s_hi)

    # Cheekbones & triangular nasal cavity (y=26)
    cv.p(36, 26, s_hi)
    cv.p(37, 26, s_bright)
    cv.p(38, 26, s_mid)
    cv.p(39, 26, s_cut)
    cv.p(40, 26, s_cut)
    cv.p(41, 26, s_mid)
    cv.p(42, 26, s_sh)
    cv.p(43, 26, s_undercut)

    # Maxilla & carved teeth (y=27..28, x=37..42)
    cv.hline(37, 42, 27, s_hi)
    cv.p(42, 27, s_sh)
    for tx in range(37, 43):
        cv.p(tx, 28, s_bright if tx % 2 == 1 else s_undercut)

    # --- 3. Carved Hourglass Emblem Below Skull (x=36..43, y=29..36) ---
    # Top brass/stone frame (y=29) & bottom frame (y=36)
    cv.hline(36, 43, 29, C("straw", 4))
    cv.p(36, 29, C("straw", 5))
    cv.p(43, 29, C("straw", 2))
    cv.hline(36, 43, 36, C("straw", 4))
    cv.p(36, 36, C("straw", 5))
    cv.p(43, 36, C("straw", 2))

    # Side spindles (x=36 & x=43, y=30..35)
    cv.vline(36, 30, 35, C("straw", 3))
    cv.vline(43, 30, 35, C("straw", 1))

    # Upper glass bulb (y=30..32) narrowing to waist (y=32..33)
    cv.hline(38, 41, 30, C("glass", 5))
    cv.p(37, 30, s_cut)
    cv.p(42, 30, s_cut)
    cv.p(38, 31, C("glass", 4))
    cv.p(39, 31, C("straw", 4))  # remaining golden sand
    cv.p(40, 31, C("straw", 3))
    cv.p(41, 31, C("glass", 2))
    # Narrow hourglass waist (y=32..33)
    cv.p(39, 32, C("glass", 5))
    cv.p(40, 32, C("straw", 5))
    cv.p(39, 33, C("straw", 5))
    cv.p(40, 33, C("glass", 3))
    # Lower glass bulb (y=34..35) with mounded sand
    cv.p(38, 34, C("glass", 4))
    cv.p(39, 34, C("straw", 5))
    cv.p(40, 34, C("straw", 4))
    cv.p(41, 34, C("glass", 2))
    cv.hline(38, 41, 35, C("straw", 4))
    cv.p(38, 35, C("straw", 5))
    cv.p(41, 35, C("straw", 2))


def _draw_funerary_wreath(cv: Canvas, cx: int, cy: int, seed: int = 3) -> None:
    """9x10 dark yew & crimson mourning rose wreath with purple ribbon tails."""
    # Ribbon tails hanging below wreath (cy+4 .. cy+9)
    cv.line(cx - 1, cy + 3, cx - 3, cy + 8, C("pink", 1))
    cv.line(cx - 2, cy + 4, cx - 3, cy + 9, C("maple", 1))
    cv.line(cx + 1, cy + 3, cx + 3, cy + 8, C("pink", 0))
    cv.p(cx, cy + 4, C("pink", 2))  # bow knot

    # Circular foliage ring (outer r=4.3, inner hole r=1.7)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d = math.hypot(dx, dy)
            if 1.65 <= d <= 4.35:
                n = _hnoise(cx + dx, cy + dy, seed)
                if d >= 3.7 and (dx > 0 or dy > 0):
                    col = C("foliage", 0)
                elif dx <= 0 and dy <= 0:
                    col = C("foliage", 4 if n % 3 == 0 else 3)
                elif dx + dy <= 1:
                    col = C("moss", 2 if n % 2 == 0 else 3)
                else:
                    col = C("foliage", 1 if n % 2 == 0 else 2)
                cv.p(cx + dx, cy + dy, col)

    # 4 Crimson mourning roses nestled in the wreath
    for rx, ry in ((cx - 2, cy - 2), (cx + 2, cy - 2), (cx - 3, cy + 1), (cx + 2, cy + 2)):
        cv.p(rx, ry, C("red", 4))
        cv.p(rx + 1, ry, C("red", 2))
        cv.p(rx, ry + 1, C("maple", 2))
    cv.p(cx - 2, cy - 2, C("red", 5))


def _draw_wall_torch(cv: Canvas, cx: int, cy_cup: int) -> None:
    """Wrought-iron wall sconce torch casting warm flickering light onto ashlar."""
    # Warm glow on surrounding masonry BEFORE drawing iron bracket
    cv.radial_glow(cx, cy_cup - 3, 2.5, 6.0, only_opaque=True)

    # Iron wall plate & angled shaft (cy_cup .. cy_cup+6)
    cv.vline(cx, cy_cup + 1, cy_cup + 6, C("kuro", 0))
    cv.vline(cx - 1, cy_cup + 2, cy_cup + 5, C("kuro", 2))
    cv.hline(cx - 2, cx + 2, cy_cup, C("kuro", 1))
    cv.p(cx - 2, cy_cup - 1, C("kuro", 3))
    cv.p(cx + 2, cy_cup - 1, C("kuro", 0))
    cv.hline(cx - 1, cx + 1, cy_cup + 1, C("kuro", 2))

    # Flickering tallow/pitch flame (cy_cup-5 .. cy_cup-1)
    cv.hline(cx - 1, cx + 1, cy_cup - 1, C("orange", 4))
    cv.p(cx, cy_cup - 1, C("yellow", 5))
    cv.hline(cx - 1, cx + 1, cy_cup - 2, C("orange", 3))
    cv.p(cx, cy_cup - 2, C("yellow", 5))
    cv.p(cx, cy_cup - 3, C("yellow", 4))
    cv.p(cx - 1, cy_cup - 3, C("orange", 3))
    cv.p(cx, cy_cup - 4, C("orange", 4))
    cv.p(cx + 1, cy_cup - 5, C("red", 3))


def build_family_mausoleum() -> Canvas:
    """Build `gm-w12-family-mausoleum.png` (80x96, 5x6)."""
    W, H = 80, 96
    cv = Canvas(W, H)

    # ------------------------------------------------------------------
    # 1. Grounded Contact Shadow (y=93..95, subtle & organic)
    # ------------------------------------------------------------------
    cv.hline(4, 75, 94, C("pavement", 0))
    cv.hline(6, 73, 93, C("pavement", 0))
    cv.hline(23, 56, 95, C("ink", 0))

    # ------------------------------------------------------------------
    # 2. Heavy 3/4 Stepped Stone Slab Gable Roof (y=4..37, ~36% height!)
    #    Unmistakable horizontal/sloped roof tiers + receding north ridge
    # ------------------------------------------------------------------
    # Rear north ridge finial & north coping (y=4..7, x=13..66)
    cv.box(38, 3, 41, 6, C("stone", 0), C("stone", 5))
    cv.p(39, 4, C("stone", 6))

    cv.hline(13, 66, 6, C("stone", 0))
    cv.hline(13, 39, 7, C("stone", 5))
    cv.hline(40, 66, 7, C("pavement", 4))
    cv.p(12, 7, C("stone", 0))
    cv.p(67, 7, C("pavement", 0))

    # 5 heavy stepped limestone/slate roof slab tiers from y=8 down to y=36
    tiers = [
        (8, 12, 12, 67, 0),
        (13, 18, 10, 69, 4),
        (19, 24, 9, 70, 2),
        (25, 30, 7, 72, 6),
        (31, 36, 6, 73, 1),
    ]
    for ty0, ty1, tx0, tx1, j_off in tiers:
        # Outer roof step contours
        cv.vline(tx0, ty0, ty1, C("stone", 0))
        cv.vline(tx1, ty0, ty1, C("pavement", 0))
        for y in range(ty0, ty1 + 1):
            is_lip = y == ty0
            is_riser = y == ty1
            for x in range(tx0 + 1, tx1):
                left_plane = x < 39
                bn = _hnoise(x // 9, ty0, 41)
                pn = _hnoise(x, y, 43)
                is_joint = ((x + j_off) % 9 == 0) and not is_lip

                if left_plane:
                    if is_lip:
                        col = C("stone", 6 if (x + ty0) % 5 != 0 else 5)
                    elif is_riser:
                        col = C("pavement", 1) if pn % 4 == 0 else C("stone", 2)
                    elif is_joint:
                        col = C("stone", 2)
                    else:
                        idx = 4 + (1 if bn % 3 == 0 else 0) - (1 if pn % 11 == 0 else 0)
                        col = C("stone" if bn % 4 != 0 else "pavement", idx)
                else:
                    if is_lip:
                        col = C("pavement", 4 if (x + ty0) % 4 != 0 else 3)
                    elif is_riser:
                        col = C("pavement", 1)
                    elif is_joint:
                        col = C("kawara", 1)
                    else:
                        idx = 3 - (1 if bn % 4 == 0 else 0) - (1 if pn % 13 == 0 else 0)
                        ramp = "pavement" if bn % 3 != 0 else "kawara"
                        col = C(ramp, max(1, idx))
                cv.p(x, y, col)

    # Prominent Central Receding North-South Ridge Spine (x=38..41, y=6..16)
    for ry in range(6, 17):
        if ry % 3 == 0:
            # Transverse saddle joint across the ridge spine
            cv.hline(38, 41, ry, C("stone", 2))
            cv.p(38, ry, C("stone", 4))
            cv.p(41, ry, C("pavement", 1))
        else:
            cv.p(37, ry, C("stone", 2))
            cv.p(38, ry, C("stone", 6))
            cv.p(39, ry, C("stone", 5))
            cv.p(40, ry, C("pavement", 4))
            cv.p(41, ry, C("pavement", 2))
            cv.p(42, ry, C("pavement", 1))

    # Weathering moss cushions on stepped stone roof slabs
    draw_moss_tuft(cv, 16, 13, size=3, seed=101)
    draw_moss_tuft(cv, 13, 24, size=2, seed=102)
    draw_moss_tuft(cv, 62, 18, size=3, seed=103)
    draw_moss_tuft(cv, 66, 25, size=2, seed=104)

    # Corner draped funerary stone urn finials (left x=10, right x=69, base y=25)
    _draw_mausoleum_urn(cv, 10, 25, shaded_side=False)
    _draw_mausoleum_urn(cv, 69, 25, shaded_side=True)

    # ------------------------------------------------------------------
    # 3. Projecting Triangular Tympanum Pediment & Entablature (y=14..44)
    # ------------------------------------------------------------------
    # Fill dark slate-stone recessed tympanum field first
    cv.poly_fill([(39, 16), (40, 16), (73, 38), (6, 38)], C("pavement", 1))
    # Subtle carved radial stone texture inside tympanum
    for ty in range(17, 38):
        half_w = int((ty - 15) * 33 / 23)
        for tx in range(40 - half_w, 40 + half_w):
            n = _hnoise(tx, ty, 55)
            if ty <= 20 or tx <= 40 - half_w + 2:
                # Deep undercut shadow cast by raking cornice
                cv.p(tx, ty, C("concrete", 0))
            elif n % 5 == 0:
                cv.p(tx, ty, C("concrete", 1))
            elif n % 9 == 0 and tx < 40:
                cv.p(tx, ty, C("pavement", 2))

    # Carve Winged-Skull & Hourglass Bas-Relief inside tympanum
    _draw_tympanum_winged_skull_hourglass(cv)

    # Molded raking stone cornices of pediment (3px thick: outer contour, lit cyma, fillet)
    # Left slope: (39, 14) -> (3, 38)
    cv.line(39, 14, 3, 38, C("stone", 0))
    cv.line(39, 15, 4, 38, C("stone", 6))
    cv.line(39, 16, 5, 38, C("stone", 5))
    cv.line(39, 17, 7, 38, C("stone", 3))
    cv.line(39, 18, 9, 38, C("stone", 0))

    # Right slope: (40, 14) -> (76, 38)
    cv.line(40, 14, 76, 38, C("pavement", 0))
    cv.line(40, 15, 75, 38, C("stone", 4))
    cv.line(40, 16, 74, 38, C("pavement", 3))
    cv.line(40, 17, 72, 38, C("pavement", 2))
    cv.line(40, 18, 70, 38, C("pavement", 0))

    # Central Cross / Obelisk Acroterion crowning the apex
    _draw_mausoleum_acroterion_cross(cv, 39, 14)

    # Horizontal Entablature, Carved Gothic Frieze & Dentil Cornice (y=38..45, x=3..76)
    cv.box(3, 38, 76, 44, C("stone", 0), C("stone", 3))
    cv.hline(4, 48, 39, C("stone", 6))
    cv.hline(49, 75, 39, C("stone", 4))
    # Frieze band (y=40..42) with triglyphs & incised noble family tablet
    cv.rect(5, 40, 74, 42, C("pavement", 2))
    for gx in (9, 17, 25, 54, 62, 70):
        cv.vline(gx, 40, 42, C("stone", 4 if gx < 40 else 3))
        cv.vline(gx + 1, 40, 42, C("pavement", 1))
    # Central carved Latin epitaph plaque (x=29..50, y=40..42)
    cv.box(29, 40, 50, 42, C("pavement", 1), C("stone", 4))
    for lx in range(31, 49, 2):
        cv.p(lx, 41, C("stone", 1))
    # Dentil molding (y=43) + deep cornice soffit shadow (y=44..45)
    for dx in range(5, 75):
        cv.p(dx, 43, C("stone", 5 if dx < 45 else 3) if dx % 2 == 0 else C("pavement", 1))
    cv.hline(4, 75, 44, C("stone", 0))
    cv.hline(6, 73, 45, C("pavement", 0))

    # ------------------------------------------------------------------
    # 4. Main Crypt Facade, Fluted Doric/Gothic Pilasters, Wreaths & Torches
    # ------------------------------------------------------------------
    # Outer wall contours + subtle 1px right stone chamfer return (x=74)
    cv.vline(6, 45, 88, C("stone", 0))
    cv.vline(73, 45, 88, C("pavement", 0))
    cv.vline(74, 46, 88, C("pavement", 1))
    cv.vline(75, 47, 88, C("pavement", 0))

    # Coursed weathered limestone ashlar across facade (x=7..72, y=46..87)
    draw_dressed_ashlar(cv, 7, 46, 72, 87, course_h=6, block_w=10, seed=19, cool_right_from=45)
    # Cornice cast shadow top 2px of wall
    for sx in range(7, 73):
        cv.brighten(sx, 46, -1)
        if sx % 2 == 0:
            cv.brighten(sx, 47, -1)

    # Left & Right Fluted Doric/Gothic Corner Pilasters (x=6..14 & x=65..73, y=45..87)
    for px0, shaded in ((6, False), (65, True)):
        p_out = C("pavement", 0) if shaded else C("stone", 0)
        p_flute = C("pavement", 1) if shaded else C("stone", 2)
        p_arris = C("pavement", 4) if shaded else C("stone", 5)
        p_hi = C("stone", 4) if shaded else C("stone", 6)
        p_mid = C("pavement", 3) if shaded else C("stone", 4)

        # Pilaster shaft
        cv.box(px0, 46, px0 + 8, 87, p_out, p_mid)
        # Molded Doric/Gothic capital (y=46..49)
        cv.box(px0 - 1, 46, px0 + 9, 48, p_out, p_arris)
        cv.hline(px0, px0 + 7, 47, p_hi)
        cv.hline(px0, px0 + 8, 49, p_flute)
        # Vertical flutes (3 crisp recessed channels)
        for fx in (px0 + 2, px0 + 4, px0 + 6):
            cv.vline(fx, 50, 82, p_flute)
            cv.vline(fx - 1, 50, 82, p_arris)
        if not shaded:
            cv.vline(px0 + 1, 50, 82, p_hi)
        # Molded Attic pilaster base (y=83..87)
        cv.hline(px0, px0 + 8, 83, p_hi)
        cv.hline(px0, px0 + 8, 84, p_flute)
        cv.box(px0 - 1, 85, px0 + 9, 87, p_out, p_mid)
        cv.hline(px0, px0 + 7, 86, p_arris)

    # Funerary Wreaths (y=70) & Flickering Wall Sconce Torches (y=56)
    _draw_wall_torch(cv, 19, 57)
    _draw_wall_torch(cv, 60, 57)
    _draw_funerary_wreath(cv, 19, 71, seed=71)
    _draw_funerary_wreath(cv, 60, 71, seed=79)

    # ------------------------------------------------------------------
    # 5. Heavy Wrought-Iron Barred Crypt Double Portal (dx=2, x=24..55, y=47..88)
    #    Revealing dark descending crypt staircase & pale eerie candlelight!
    # ------------------------------------------------------------------
    # Molded Gothic segmental-arched stone portal surround (x=24..55, y=47..88)
    cv.box(24, 50, 55, 88, C("stone", 0), C("stone", 3))
    cv.hline(26, 53, 48, C("stone", 0))
    cv.hline(25, 54, 49, C("stone", 0))
    cv.rect(26, 49, 53, 51, C("stone", 4))

    # Radiating dressed voussoir blocks & chamfered jamb piers
    for vy in range(50, 88):
        is_joint = (vy % 5 == 0)
        # Left jamb pier (x=25..28) — sunlit inner bevel
        cv.p(25, vy, C("stone", 2 if is_joint else 5))
        cv.p(26, vy, C("stone", 2 if is_joint else 4))
        cv.p(27, vy, C("stone", 3 if not is_joint else 1))
        cv.p(28, vy, C("stone", 0))
        # Right jamb pier (x=51..54) — shaded
        cv.p(51, vy, C("pavement", 0))
        cv.p(52, vy, C("pavement", 3 if not is_joint else 1))
        cv.p(53, vy, C("pavement", 3 if not is_joint else 1))
        cv.p(54, vy, C("pavement", 2 if not is_joint else 1))

    # Arch lintel & central carved keystone (x=37..42, y=47..51)
    for ax in range(26, 54):
        is_vjoint = (ax - 26) % 5 == 0
        col_top = C("stone", 5 if ax < 40 else 4)
        col_low = C("stone", 3 if ax < 40 else 2)
        cv.p(ax, 49, C("stone", 1) if is_vjoint else col_top)
        cv.p(ax, 50, C("stone", 1) if is_vjoint else col_low)
        cv.p(ax, 51, C("stone", 0))
    cv.bevel_box(37, 47, 42, 51, C("stone", 0), C("stone", 6), C("pavement", 2), C("stone", 4))
    cv.vline(39, 48, 50, C("coolwhite", 4))

    # --- Deep Crypt Interior Behind Iron Bars (x=29..50, y=52..87) ---
    cv.rect(29, 52, 50, 87, C("ink", 0))
    # Recessed crypt vault ribs in deep shadow
    cv.line(29, 60, 39, 53, C("asphalt", 1))
    cv.line(50, 60, 40, 53, C("asphalt", 1))
    cv.rect(31, 55, 48, 69, C("asphalt", 0))
    cv.rect(34, 57, 45, 68, C("ink", 0))

    # Receding Stone Staircase Descending into the Underground Crypt (y=70..87)
    stair_steps = [
        # (y_top, y_bot, x_l, x_r, tread_col, riser_col) — front (brightest) to deepest
        (85, 87, 30, 49, C("pavement", 3), C("asphalt", 2)),
        (82, 84, 31, 48, C("asphalt", 4), C("asphalt", 1)),
        (79, 81, 32, 47, C("asphalt", 3), C("asphalt", 1)),
        (76, 78, 33, 46, C("asphalt", 2), C("ink", 1)),
        (73, 75, 34, 45, C("asphalt", 1), C("ink", 0)),
        (70, 72, 35, 44, C("ink", 2), C("ink", 0)),
    ]
    for sy0, sy1, sxl, sxr, c_tread, c_riser in stair_steps:
        cv.hline(sxl, sxr, sy0, c_tread)
        cv.rect(sxl, sy0 + 1, sxr, sy1, c_riser)
        # Subtle eerie cyan-pale candlelight rim along inner stair edges
        cv.p(sxl + 1, sy0, C("tile", 3))
        cv.p(sxr - 1, sy0, C("tile", 2))

    # Pale Eerie Candlelight Tapers inside Crypt Alcoves (x=32 & x=47, y=61..68)
    for cx_c in (32, 47):
        # Eerie spectral cyan-blue halo on crypt inner wall
        cv.disc(cx_c, 62, 3.2, C("glass", 1))
        cv.disc(cx_c, 62, 2.0, C("teal", 2))
        # Stone niche ledge
        cv.hline(cx_c - 1, cx_c + 1, 68, C("asphalt", 3))
        # Melted bone-white wax taper
        cv.vline(cx_c, 64, 67, C("white", 5))
        cv.p(cx_c + 1, 66, C("white", 3))
        # Pale eerie flame (white-yellow core + spectral cyan tip!)
        cv.p(cx_c, 63, C("yellow", 5))
        cv.p(cx_c, 62, C("coolwhite", 5))
        cv.p(cx_c, 61, C("teal", 4))

    # --- Heavy Wrought-Iron Barred Double Gates (x=29..50, y=52..87) ---
    # Horizontal wrought-iron rails
    for ry in (56, 70, 83, 87):
        cv.hline(29, 50, ry, C("kuro", 1))
        cv.hline(29, 50, ry - 1, C("steel", 2) if ry in (56, 70) else C("kuro", 2))

    # Ornamental iron scroll rings in upper transom (y=52..55)
    for rx in (31, 35, 43, 47):
        cv.box(rx, 52, rx + 2, 55, C("kuro", 2))
        cv.p(rx, 52, C("steel", 3))

    # Vertical iron spear-bars (spaced every 3px so candles & stairs shine clearly!)
    bar_xs = [29, 31, 34, 37, 39, 40, 42, 45, 48, 50]
    for bx in bar_xs:
        is_center = bx in (39, 40)
        cv.vline(bx, 53 if not is_center else 52, 87, C("kuro", 0 if bx >= 40 else 1))
        # Cold moonlight glint on upper/mid iron bars
        for gy in range(57, 83, 4):
            cv.p(bx, gy, C("steel", 3 if bx < 40 else 2))
        # Spearhead finials at top of bars
        if bx not in (29, 50):
            cv.p(bx, 52, C("steel", 4))

    # Ornate central wrought-iron lockbox & brass keyhole (x=37..42, y=68..73)
    cv.bevel_box(37, 68, 42, 73, C("kuro", 0), C("steel", 4), C("kuro", 1), C("steel", 2))
    cv.p(39, 70, C("straw", 5))
    cv.p(39, 71, C("kuro", 0))

    # ------------------------------------------------------------------
    # 6. Stepped Granite Stereobate Plinth & Creeping Ivy/Moss (y=88..94)
    # ------------------------------------------------------------------
    # Tier 1 plinth (x=4..75, y=88..90)
    cv.bevel_box(4, 88, 75, 90, C("stone", 0), C("stone", 5), C("pavement", 1), C("stone", 3))
    for jx in range(12, 72, 10):
        cv.vline(jx, 89, 90, C("pavement", 1))

    # Tier 2 lower stereobate (x=2..77, y=91..93)
    cv.bevel_box(2, 91, 77, 93, C("pavement", 0), C("stone", 4), C("pavement", 1), C("pavement", 2))
    for jx in range(9, 74, 11):
        cv.vline(jx, 92, 93, C("pavement", 1))

    # Central worn crypt threshold steps (dx=2, x=24..55, y=88..94)
    cv.bevel_box(25, 88, 54, 91, C("stone", 0), C("stone", 6), C("pavement", 2), C("stone", 4))
    cv.bevel_box(23, 91, 56, 94, C("stone", 0), C("stone", 5), C("pavement", 1), C("stone", 3))
    # Foot-worn center hollow on threshold
    cv.hline(34, 45, 89, C("pavement", 3))
    cv.hline(33, 46, 92, C("pavement", 2))

    # Creeping ivy & damp cemetery moss up corners
    draw_creeping_ivy(
        cv,
        [(7, 90), (8, 84), (10, 78), (9, 71), (11, 65), (9, 59)],
        seed=201,
    )
    draw_creeping_ivy(
        cv,
        [(71, 38), (69, 44), (71, 50), (68, 55)],
        seed=202,
    )
    draw_moss_tuft(cv, 8, 90, size=3, seed=203, lush=True)
    draw_moss_tuft(cv, 69, 89, size=3, seed=204)
    draw_moss_tuft(cv, 24, 92, size=2, seed=205)

    return cv


# ===========================================================================
# BUILDING 2: gm-w12-conservatory-glass.png (7x6 tiles = 112x96 px)
# Haunted Victorian Cast-Iron & Curved-Glass Toxic Conservatory Annex
# ===========================================================================


def _conservatory_roof_bounds(y: int) -> tuple[int, int]:
    """Curved Victorian barrel/hipped roof horizontal span for y in 12..41."""
    t = max(0.0, min(1.0, (y - 12) / 29.0))
    flare = int(round(13.0 * (1.0 - (1.0 - t) ** 1.85)))
    return 18 - flare, 93 + flare


def _conservatory_rib_x(rib_idx: int, y: int) -> int:
    """Curved longitudinal cast-iron rib x coordinate from ridge (y=12) to eave (y=41)."""
    top_xs = [18, 29, 40, 51, 60, 71, 82, 93]
    bot_xs = [5, 19, 33, 47, 64, 78, 92, 106]
    t = max(0.0, min(1.0, (y - 12) / 29.0))
    curve_t = 1.0 - (1.0 - t) ** 1.65
    return int(round(top_xs[rib_idx] + (bot_xs[rib_idx] - top_xs[rib_idx]) * curve_t))


def _draw_venus_flytrap(cv: Canvas, cx: int, cy: int, flip: bool = False) -> None:
    """Toothed carnivorous Venus flytrap head (green outer lobes, crimson maw, white teeth)."""
    d = -1 if flip else 1
    # Outer green curved trap jaw
    cv.disc(cx, cy, 4.2, C("foliage", 0))
    cv.disc(cx, cy, 3.3, C("green", 3))
    cv.disc(cx - d, cy - 1, 2.2, C("green", 4))
    # Crimson digestive interior maw
    cv.rect(cx - 2, cy - 2, cx + 2, cy + 1, C("maple", 2))
    cv.hline(cx - 1, cx + 1, cy - 1, C("red", 3))
    cv.p(cx, cy, C("red", 4))
    # Interlocking pale marginal teeth along open jaw rim
    for tx in (cx - 3, cx - 1, cx + 1, cx + 3):
        cv.p(tx, cy - 2, C("coolwhite", 5))
    for tx in (cx - 2, cx, cx + 2):
        cv.p(tx, cy + 1, C("coolwhite", 4))


def _draw_belladonna_cluster(cv: Canvas, cx: int, cy: int, purple: bool = True) -> None:
    """Drooping toxic Atropa belladonna bell-flower + glossy crimson berries."""
    # Calyx cap
    cv.hline(cx - 1, cx + 1, cy - 2, C("foliage", 3))
    cv.p(cx, cy - 3, C("foliage", 4))
    # Bell corolla
    if purple:
        cv.hline(cx - 1, cx + 1, cy - 1, C("pink", 3))
        cv.hline(cx - 2, cx + 2, cy, C("pink", 4))
        cv.p(cx + 2, cy, C("pink", 2))
        cv.p(cx - 2, cy + 1, C("pink", 5))
        cv.p(cx, cy + 1, C("yellow", 5))  # toxic stamen
        cv.p(cx + 2, cy + 1, C("pink", 3))
    else:
        cv.hline(cx - 1, cx + 1, cy - 1, C("red", 3))
        cv.hline(cx - 2, cx + 2, cy, C("red", 4))
        cv.p(cx - 1, cy, C("red", 5))
        cv.p(cx, cy + 1, C("yellow", 5))
        cv.p(cx - 2, cy + 1, C("red", 4))
        cv.p(cx + 2, cy + 1, C("maple", 3))
    # Glossy poison berry pair nearby
    cv.p(cx + 3, cy - 1, C("red", 4))
    cv.p(cx + 3, cy - 2, C("red", 5))


def _draw_alchemical_cloche(
    cv: Canvas,
    x0: int,
    y_top: int,
    w: int,
    h: int,
    glow_ramp: str,
) -> None:
    """Victorian glass bell-jar cloche (`стеклянные клоши`) with bioluminescent plant."""
    x1 = x0 + w - 1
    y_bot = y_top + h - 1
    cx = (x0 + x1) // 2

    # Subtle interior glass tint
    cv.rect(x0 + 1, y_top + 2, x1 - 1, y_bot - 1, C("glass", 1))
    cv.hline(x0 + 2, x1 - 2, y_top + 1, C("glass", 2))

    # Glowing botanical specimen inside cloche
    cv.vline(cx, y_bot - 4, y_bot - 1, C("foliage", 3))
    cv.p(cx - 1, y_bot - 3, C("green", 3))
    cv.p(cx + 1, y_bot - 3, C("foliage", 4))
    cv.disc(cx, y_top + 4, 1.8, C(glow_ramp, 3))
    cv.p(cx, y_top + 4, C(glow_ramp, 5))
    cv.p(cx - 1, y_top + 3, C("yellow", 5) if glow_ramp == "pink" else C("coolwhite", 5))

    # Crisp curved glass dome outline & specular highlight
    cv.hline(x0 + 2, x1 - 2, y_top, C("coolwhite", 4))
    cv.p(cx, y_top - 1, C("coolwhite", 5))  # glass knob handle
    cv.vline(x0, y_top + 2, y_bot - 1, C("glass", 5))
    cv.vline(x1, y_top + 2, y_bot - 1, C("glass", 3))
    cv.p(x0 + 1, y_top + 1, C("coolwhite", 5))
    cv.p(x1 - 1, y_top + 1, C("glass", 4))
    # Specular vertical glass streak on left side
    cv.vline(x0 + 1, y_top + 3, y_bot - 3, C("coolwhite", 4))

    # Tarnished brass cloche base ring
    cv.hline(x0 - 1, x1 + 1, y_bot, C("straw", 3))
    cv.hline(x0, cx, y_bot, C("straw", 5))


def _draw_shattered_roof_breach(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int,
) -> None:
    """Jagged broken glass pane opening into dark greenhouse void + sharp glass shards."""
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    rx = (x1 - x0) / 2.0
    ry = (y1 - y0) / 2.0

    # 1. Dark interior void
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            n = _hnoise(x * 2, y * 2, seed)
            jag = (n % 5) * 0.09
            d = math.hypot(nx, ny)
            if d <= 0.78 + jag:
                cv.p(x, y, C("ink", 0) if (x + y) % 3 != 0 else C("foliage", 0))
            elif d <= 0.98 + jag:
                # Sharp jagged broken glass shards clinging to frame!
                cv.p(x, y, C("coolwhite", 5) if (x + y + n) % 2 == 0 else C("glass", 5))

    # Extra crisp triangular shard teeth jutting inward
    shard_spikes = [
        (x0 + 2, y0 + 1, x0 + 5, y0 + 4),
        (x1 - 2, y0 + 2, x1 - 5, y0 + 5),
        (x0 + 3, y1 - 1, x0 + 6, y1 - 4),
        (x1 - 3, y1 - 2, x1 - 6, y1 - 4),
        (cx, y0, cx + 1, y0 + 3),
    ]
    for sx0, sy0, sx1, sy1 in shard_spikes:
        cv.line(sx0, sy0, sx1, sy1, C("coolwhite", 5))
        cv.p(sx1, sy1 + 1, C("glass", 6))


def build_conservatory_glass() -> Canvas:
    """Build `gm-w12-conservatory-glass.png` (112x96, 7x6)."""
    W, H = 112, 96
    cv = Canvas(W, H)

    # ------------------------------------------------------------------
    # 1. Grounded Contact Shadow (y=93..95)
    # ------------------------------------------------------------------
    cv.hline(4, 107, 94, C("pavement", 0))
    cv.hline(6, 105, 93, C("pavement", 0))
    cv.hline(38, 73, 95, C("ink", 0))

    # ------------------------------------------------------------------
    # 2. Victorian Filigree Cresting & Glazed Ridge Lantern (y=2..12, x=18..93)
    # ------------------------------------------------------------------
    # Corner verdigris-bronze finials (x=18 & x=93, y=1..6)
    for fx in (18, 93):
        cv.vline(fx, 1, 6, C("kuro", 0))
        cv.p(fx, 2, C("teal", 4))
        cv.hline(fx - 1, fx + 1, 4, C("teal", 3))
        cv.p(fx, 6, C("teal", 2))

    # Delicate Victorian wrought-iron ridge cresting (y=3..6, x=19..92)
    cv.hline(18, 93, 6, C("kuro", 1))
    cv.hline(19, 92, 4, C("kuro", 2))
    for cx in range(22, 91, 6):
        cv.vline(cx, 2, 6, C("kuro", 0))
        cv.p(cx, 2, C("teal", 4))
        cv.p(cx - 2, 5, C("teal", 2))
        cv.p(cx + 2, 5, C("kuro", 2))

    # Raised 3/4 Clerestory Glass Ridge Lantern (y=7..11, x=18..93)
    cv.box(18, 7, 93, 11, C("kuro", 0), C("glass", 3))
    cv.hline(19, 92, 7, C("teal", 3))
    for y in range(8, 11):
        for x in range(19, 93):
            if (x - 18) % 6 == 0:
                cv.p(x, y, C("kuro", 1))
            elif (x - 18) % 6 == 1 and y == 8:
                cv.p(x, y, C("coolwhite", 4))
            else:
                col = C("glass", 4 if x < 56 else 2)
                if (x + y) % 7 == 0:
                    col = C("blue", 4 if x < 56 else 3)
                cv.p(x, y, col)

    # ------------------------------------------------------------------
    # 3. 3/4 Segmented Curved Barrel/Hipped Glass Roof (y=12..41, ~38% depth!)
    # ------------------------------------------------------------------
    purlin_ys = {12, 13, 19, 26, 33, 40, 41}

    # Fill curved glass roof panes with sky gradients, interior flora & diagonal glints
    for y in range(12, 42):
        xl, xr = _conservatory_roof_bounds(y)
        cv.p(xl, y, C("kuro", 0))
        cv.p(xr, y, C("kuro", 0))
        cv.p(xl + 1, y, C("teal", 3))
        cv.p(xr - 1, y, C("kuro", 1))

        for x in range(xl + 2, xr - 1):
            # Subtle interior silhouettes visible beneath lower roof glass (y=31..39)
            n = _hnoise(x, y, 301)
            horiz_t = (x - xl) / max(1, xr - xl)
            vert_t = (y - 12) / 29.0
            shade_score = horiz_t * 0.55 + vert_t * 0.45

            if y >= 31 and (math.sin(x * 0.35) + math.cos(y * 0.5) > 0.45):
                # Dim emerald/purple toxic canopy glowing softly under roof glass
                col = C("teal", 1 if horiz_t < 0.5 else 0)
                if n % 6 == 0:
                    col = C("foliage", 2)
            else:
                if shade_score < 0.32:
                    col = C("glass", 4 if n % 4 != 0 else 5)
                elif shade_score < 0.55:
                    col = C("glass", 3) if (x + y) % 5 != 0 else C("blue", 3)
                elif shade_score < 0.78:
                    col = C("glass", 2) if n % 3 != 0 else C("tile", 2)
                else:
                    col = C("glass", 1) if n % 3 != 0 else C("navy", 1)

            # Diagonal moonlit sky reflection bands across glass panes
            diag = (x + y * 2) % 19
            if diag in (0, 1) and y not in purlin_ys:
                col = C("coolwhite", 4) if shade_score < 0.48 else C("glass", 5)
            elif diag == 4 and shade_score < 0.65:
                col = C("glass", 5 if shade_score < 0.38 else 4)

            cv.p(x, y, col)

    # Horizontal cast-iron & verdigris-bronze purlins
    for py in (12, 19, 26, 33, 40):
        xl, xr = _conservatory_roof_bounds(py)
        cv.hline(xl + 1, xr - 1, py, C("teal", 2 if py in (19, 26) else 3))
        if py + 1 <= 41:
            xl2, xr2 = _conservatory_roof_bounds(py + 1)
            cv.hline(xl2 + 1, xr2 - 1, py + 1, C("kuro", 1))

    # Curved longitudinal cast-iron & verdigris structural ribs (8 ribs)
    for r_i in range(8):
        for y in range(12, 42):
            rx = _conservatory_rib_x(r_i, y)
            if r_i == 0:
                cv.p(rx, y, C("kuro", 0))
                cv.p(rx + 1, y, C("teal", 3))
            elif r_i == 7:
                cv.p(rx - 1, y, C("teal", 2))
                cv.p(rx, y, C("kuro", 0))
            else:
                cv.p(rx, y, C("teal", 3 if r_i < 4 else 2))
                cv.p(rx + 1, y, C("kuro", 0))

    # 2 Shattered Jagged Glass Roof Panes!
    # Breach #1: Upper-left bay (x=20..35, y=15..30)
    _draw_shattered_roof_breach(cv, 20, 15, 35, 30, seed=311)
    # Breach #2: Mid-right bay (x=75..91, y=21..36)
    _draw_shattered_roof_breach(cv, 75, 21, 91, 36, seed=317)

    # Bursting Thorny Purple-and-Emerald Vines + Venus Flytrap + Crimson Belladonna!
    # Eruption #1 from Breach #1 onto left roof
    draw_creeping_ivy(
        cv,
        [(27, 26), (23, 21), (18, 17), (15, 13)],
        seed=321,
        thorny_purple=True,
    )
    draw_creeping_ivy(
        cv,
        [(29, 25), (34, 22), (38, 27), (40, 33)],
        seed=322,
        thorny_purple=True,
    )
    _draw_venus_flytrap(cv, 26, 19, flip=False)
    _draw_belladonna_cluster(cv, 19, 26, purple=False)
    _draw_belladonna_cluster(cv, 35, 28, purple=True)

    # Eruption #2 from Breach #2 cascading over right roof eave!
    draw_creeping_ivy(
        cv,
        [(82, 30), (77, 24), (73, 19)],
        seed=331,
        thorny_purple=True,
    )
    draw_creeping_ivy(
        cv,
        [(85, 31), (90, 35), (94, 40), (97, 46)],
        seed=332,
        thorny_purple=True,
    )
    _draw_venus_flytrap(cv, 84, 26, flip=True)
    _draw_belladonna_cluster(cv, 77, 32, purple=True)
    _draw_belladonna_cluster(cv, 92, 37, purple=False)

    # ------------------------------------------------------------------
    # 4. Eave Cornice, Tall Arched Lancet Glass Walls & Toxic Interior (y=41..75)
    # ------------------------------------------------------------------
    # Cast-iron & verdigris eave cornice gutter (x=4..107, y=41..43)
    cv.box(4, 41, 107, 43, C("kuro", 0), C("kuro", 2))
    cv.hline(5, 65, 41, C("teal", 4))
    cv.hline(66, 106, 41, C("teal", 3))
    cv.hline(5, 106, 42, C("teal", 2))

    # --- Deep Conservatory Interior Behind Glass Facade (x=6..105, y=44..74) ---
    cv.vline(6, 44, 75, C("kuro", 0))
    cv.vline(105, 44, 75, C("kuro", 0))
    cv.vline(106, 45, 90, C("kuro", 1))
    cv.rect(7, 44, 104, 74, C("navy", 0))

    # Misty nocturnal interior depth gradient + distant iron roof rafters
    for y in range(44, 75):
        for x in range(8, 104):
            if y < 52:
                cv.p(x, y, C("glass", 0) if (x + y) % 3 != 0 else C("navy", 1))
            elif y < 62:
                cv.p(x, y, C("glass", 1) if (x + y) % 4 == 0 else C("navy", 0))
            else:
                cv.p(x, y, C("ink", 0))
    for rx in range(14, 100, 14):
        cv.line(rx, 44, rx + 5, 55, C("teal", 0))

    # --- LEFT WING INTERIOR (x=8..38, y=46..74): Giant Nightshade + 2 Glass Cloches ---
    # Background fern canopy
    for fx, fy, sz in ((12, 57, 4), (22, 53, 5), (32, 56, 4), (18, 63, 4), (27, 62, 4)):
        draw_moss_tuft(cv, fx, fy, size=sz, seed=fx * 7, lush=True)

    # Giant Purple-and-Crimson Nightshade bush (x=16..28, y=48..67)
    cv.line(22, 68, 21, 52, C("maple", 2))
    cv.line(22, 62, 27, 55, C("maple", 2))
    cv.line(21, 60, 16, 54, C("maple", 2))
    _draw_belladonna_cluster(cv, 21, 52, purple=True)
    _draw_belladonna_cluster(cv, 16, 56, purple=False)
    _draw_belladonna_cluster(cv, 26, 57, purple=True)

    # Dark oak potting bench (x=8..38, y=69..74) + 2 glowing alchemical glass cloches!
    cv.rect(8, 70, 38, 74, C("darkwood", 1))
    cv.hline(8, 38, 69, C("wood", 3))
    _draw_alchemical_cloche(cv, 9, 59, w=7, h=11, glow_ramp="teal")
    _draw_alchemical_cloche(cv, 29, 60, w=7, h=10, glow_ramp="pink")

    # --- RIGHT WING INTERIOR (x=73..103, y=46..74): Venus Flytraps, Cloche & Cracked Pane ---
    for fx, fy, sz in ((77, 56, 4), (83, 62, 5), (96, 55, 4), (99, 63, 4)):
        draw_moss_tuft(cv, fx, fy, size=sz, seed=fx * 5, lush=True)

    # Giant potted Venus Flytrap & Crimson Pitcher tangle (x=74..85, y=50..74)
    cv.rect(76, 69, 82, 74, C("brick", 3))
    cv.hline(75, 83, 69, C("rooftile", 4))
    cv.line(79, 68, 77, 55, C("green", 3))
    cv.line(80, 68, 83, 58, C("foliage", 4))
    _draw_venus_flytrap(cv, 78, 54, flip=False)
    _draw_belladonna_cluster(cv, 83, 61, purple=False)

    # Stone pedestal + tall alchemical specimen cloche #3 (x=85..92, y=56..74)
    cv.rect(86, 69, 91, 74, C("pavement", 2))
    cv.hline(85, 92, 69, C("stone", 4))
    _draw_alchemical_cloche(cv, 85, 56, w=8, h=13, glow_ramp="pink")

    # --- Foreground Tall Arched Mullion Lancet Frames (Left 3 bays, Right 3 bays) ---
    bay_spans = [(8, 17), (18, 28), (29, 39), (72, 82), (83, 93), (94, 103)]
    for b_idx, (bx0, bx1) in enumerate(bay_spans):
        # Vertical cast-iron mullions (2px wide with verdigris glint)
        cv.vline(bx0, 44, 74, C("teal", 2 if b_idx < 3 else 1))
        cv.vline(bx0 + 1, 44, 74, C("kuro", 1))
        cv.vline(bx1, 44, 74, C("kuro", 0))

        # Horizontal transom bar at y=51..52
        cv.hline(bx0 + 1, bx1 - 1, 51, C("teal", 2))
        cv.hline(bx0 + 1, bx1 - 1, 52, C("kuro", 1))

        # Victorian arched cusped head in upper lancet (y=44..50)
        b_mid = (bx0 + bx1) // 2
        cv.hline(bx0 + 1, bx1 - 1, 44, C("kuro", 1))
        cv.line(bx0 + 1, 49, b_mid, 45, C("teal", 2))
        cv.line(bx1 - 1, 49, b_mid + 1, 45, C("kuro", 2))
        cv.p(bx0 + 2, 45, C("kuro", 2))
        cv.p(bx1 - 2, 45, C("kuro", 2))

        # Subtle partial glass reflection streaks (skip right-most cracked lower pane!)
        cv.line(bx0 + 3, 48, bx0 + 5, 46, C("coolwhite", 4))
        if b_idx != 5:
            cv.line(bx0 + 3, 57, bx0 + 6, 54, C("glass", 5))
            cv.line(bx0 + 3, 60, bx0 + 7, 56, C("coolwhite", 4))
            # Thin middle sash bar at y=63
            cv.hline(bx0 + 2, bx1 - 1, 63, C("kuro", 2))

    # Cracked lower right window pane (bay 5: x=95..102, y=56..70) + escaping tendril!
    cv.poly_fill([(96, 57), (101, 59), (100, 66), (96, 64)], C("ink", 0))
    cv.line(95, 55, 102, 59, C("coolwhite", 5))
    cv.line(102, 59, 99, 67, C("coolwhite", 4))
    cv.line(96, 65, 95, 57, C("glass", 5))
    draw_creeping_ivy(
        cv,
        [(98, 62), (100, 68), (98, 74), (101, 79)],
        seed=351,
        thorny_purple=True,
    )
    _draw_belladonna_cluster(cv, 98, 72, purple=False)

    # ------------------------------------------------------------------
    # 5. Low Mossy Brick-and-Ashlar Knee Wall (y=75..92, left & right wings)
    # ------------------------------------------------------------------
    for wx0, wx1, shaded in ((5, 39, False), (72, 106, True)):
        # Beveled limestone windowsill coping (y=75..76)
        cv.box(wx0, 75, wx1, 76, C("stone", 0))
        cv.hline(wx0 + 1, wx1 - 1, 75, C("stone", 5 if not shaded else 4))
        cv.hline(wx0 + 1, wx1 - 1, 76, C("stone", 3 if not shaded else 2))

        # Red-brick running-bond knee wall (y=77..89)
        bx0, bx1 = wx0 + 1, wx1 - 1
        cv.box(bx0, 77, bx1, 89, C("brick", 0), C("brick", 2))
        for y in range(78, 89):
            course = (y - 78) // 3
            in_y = (y - 78) % 3
            stagger = (course % 2) * 3
            damp = 1 if y >= 86 else 0
            for x in range(bx0 + 1, bx1):
                if in_y == 2:
                    cv.p(x, y, C("soil", 1))
                elif (x + stagger) % 6 == 0:
                    cv.p(x, y, C("brick", 1))
                else:
                    bn = _hnoise((x + stagger) // 6, course, 377)
                    idx = 4 - (1 if shaded else 0) - damp - (1 if bn % 4 == 0 else 0)
                    idx = max(1, min(5, idx))
                    col = C("brick" if bn % 5 != 0 else "aka", idx)
                    if in_y == 0 and not damp and bn % 3 == 0:
                        col = C("brick", min(5, idx + 1))
                    cv.p(x, y, col)

        # Dressed stone corner piers framing the brick panels
        for px in (bx0, bx1 - 3):
            cv.bevel_box(
                px,
                77,
                px + 3,
                89,
                C("stone", 0),
                C("stone", 5 if not shaded else 4),
                C("pavement", 1),
                C("stone", 3 if not shaded else 2),
            )
            cv.hline(px + 1, px + 2, 81, C("pavement", 1))
            cv.hline(px + 1, px + 2, 85, C("pavement", 1))

        # Molded granite base plinth (y=90..92)
        cv.bevel_box(
            wx0,
            90,
            wx1,
            92,
            C("pavement", 0),
            C("stone", 4),
            C("pavement", 1),
            C("pavement", 2),
        )

    # Damp creeping moss along knee walls
    draw_moss_tuft(cv, 13, 88, size=3, seed=381, lush=True)
    draw_moss_tuft(cv, 32, 77, size=2, seed=382)
    draw_moss_tuft(cv, 79, 89, size=3, seed=383)
    draw_moss_tuft(cv, 99, 87, size=3, seed=384, lush=True)

    # ------------------------------------------------------------------
    # 6. Central Ornate Cast-Iron & Glass Entrance Pavilion (dx=3, x=40..71)
    # ------------------------------------------------------------------
    # Receding north-south ridge spine connecting front portico apex (y=15) to ridge lantern (y=7)!
    for ry in range(7, 16):
        cv.p(54, ry, C("kuro", 1))
        cv.p(55, ry, C("teal", 4))
        cv.p(56, ry, C("teal", 2))
        cv.p(57, ry, C("kuro", 0))

    # Projecting glazed triangular front gable tympanum (apex x=55..56, y=15 -> eaves x=38..73, y=41)
    cv.poly_fill([(55, 16), (56, 16), (73, 41), (38, 41)], C("glass", 2))
    # Subtle glass shading inside gable tympanum
    for gy in range(17, 41):
        hw = int((gy - 15) * 17 / 26)
        for gx in range(56 - hw, 56 + hw):
            if (gx + gy * 2) % 13 in (0, 1):
                cv.p(gx, gy, C("glass", 5 if gx < 56 else 4))
            elif gx >= 56:
                cv.p(gx, gy, C("tile", 2))

    # Ornate Victorian Rose-Wheel Iron Fanlight Tracery (center 55..56, y=31, r=7)
    rcx, rcy = 55, 31
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            d = math.hypot(dx - 0.5, dy)
            if 5.8 <= d <= 7.2:
                cv.p(rcx + dx, rcy + dy, C("teal", 3 if dx <= 0 else 1))
            elif d < 5.8:
                # Stained jewel glass wedges + radial iron spokes
                if dx in (0, 1) or dy == 0 or abs(dx) == abs(dy):
                    cv.p(rcx + dx, rcy + dy, C("kuro", 1))
                elif d <= 2.3:
                    cv.p(rcx + dx, rcy + dy, C("pink", 4))
                else:
                    cv.p(rcx + dx, rcy + dy, C("teal", 3) if (dx + dy) % 2 == 0 else C("glass", 4))

    # Raking bronze-iron gable cornice & apex finial spike (y=11..41)
    cv.vline(55, 11, 15, C("teal", 4))
    cv.vline(56, 11, 15, C("kuro", 0))
    cv.hline(54, 57, 13, C("teal", 3))

    cv.line(55, 15, 37, 41, C("kuro", 0))
    cv.line(55, 16, 38, 41, C("teal", 4))
    cv.line(55, 17, 39, 41, C("teal", 2))
    cv.line(55, 18, 40, 41, C("kuro", 1))

    cv.line(56, 15, 74, 41, C("kuro", 0))
    cv.line(56, 16, 73, 41, C("teal", 3))
    cv.line(56, 17, 72, 41, C("kuro", 2))
    cv.line(56, 18, 71, 41, C("kuro", 0))
    cv.hline(38, 73, 41, C("teal", 3))
    cv.hline(38, 73, 42, C("kuro", 0))

    # Central Portal Surround & Cast-Iron Colonnettes (strictly dx=3: x=40..71, y=43..90)
    cv.box(40, 43, 71, 90, C("kuro", 0), C("kuro", 1))
    # Left & Right clustered cast-iron columns (x=40..43 & x=68..71)
    for col_x, lit in ((40, True), (68, False)):
        cv.rect(col_x, 43, col_x + 3, 89, C("kuro", 0))
        cv.vline(col_x + 1, 45, 87, C("teal", 3 if lit else 2))
        cv.vline(col_x + 2, 45, 87, C("kuro", 2 if lit else 1))
        # Capital & base rings
        cv.hline(col_x, col_x + 3, 44, C("teal", 4 if lit else 3))
        cv.hline(col_x, col_x + 3, 51, C("teal", 3))
        cv.hline(col_x, col_x + 3, 88, C("teal", 3))

    # Segmental-arched glazed transom above double doors (x=44..67, y=44..50)
    cv.rect(44, 44, 67, 50, C("glass", 2))
    cv.line(44, 49, 55, 45, C("teal", 3))
    cv.line(67, 49, 56, 45, C("teal", 2))
    for tx in (48, 52, 59, 63):
        cv.vline(tx, 46, 50, C("kuro", 1))
    cv.hline(44, 67, 51, C("teal", 3))
    cv.hline(44, 67, 52, C("kuro", 0))

    # Ornate Wrought-Iron & Glass Double Doors (Left leaf x=44..55, Right leaf x=56..67, y=53..89)
    for lx0, lx1, is_left in ((44, 55, True), (56, 67, False)):
        cv.bevel_box(
            lx0,
            53,
            lx1,
            89,
            C("kuro", 0),
            C("teal", 2) if is_left else C("kuro", 3),
            C("kuro", 1),
            C("kuro", 2),
        )
        # Upper glazed door window (y=55..75) showing glowing toxic conservatory interior!
        gx0, gx1 = lx0 + 2, lx1 - 2
        cv.box(gx0, 55, gx1, 75, C("kuro", 0), C("glass", 1))
        # Lush glowing interior flora visible through door glass
        draw_moss_tuft(cv, (gx0 + gx1) // 2, 69, size=3, seed=lx0, lush=True)
        cv.p((gx0 + gx1) // 2, 64, C("pink", 4 if is_left else 3))
        cv.p((gx0 + gx1) // 2 + 1, 65, C("red", 4))
        # Diagonal glass glint + ornate wrought-iron S-scroll security grille
        cv.line(gx0 + 1, 60, gx0 + 4, 57, C("coolwhite", 4))
        mid_g = (gx0 + gx1) // 2
        cv.vline(mid_g, 56, 74, C("kuro", 1))
        for sy in (59, 65, 71):
            cv.hline(gx0 + 1, gx1 - 1, sy, C("kuro", 2))
            cv.p(mid_g, sy, C("steel", 3))

        # Lower embossed cast-iron kick panel (y=77..87)
        cv.bevel_box(
            gx0,
            77,
            gx1,
            87,
            C("kuro", 0),
            C("kuro", 3),
            C("kuro", 1),
            C("kuro", 2),
        )

    # Tarnished brass lever handles & escutcheon plates at center meeting stiles
    cv.vline(54, 72, 76, C("straw", 4))
    cv.p(53, 74, C("yellow", 4))
    cv.vline(57, 72, 76, C("straw", 3))
    cv.p(58, 74, C("straw", 5))

    # Thorny purple vine curling around right entrance column
    draw_creeping_ivy(
        cv,
        [(70, 89), (69, 82), (71, 75), (69, 69)],
        seed=395,
        thorny_purple=True,
    )

    # Wide stepped granite conservatory threshold (x=39..72, y=90..94)
    cv.bevel_box(40, 90, 71, 92, C("stone", 0), C("stone", 6), C("pavement", 2), C("stone", 4))
    cv.bevel_box(38, 92, 73, 94, C("pavement", 0), C("stone", 5), C("pavement", 1), C("stone", 3))

    return cv


# ===========================================================================
# BUILDING 3: gm-w12-caretaker-lodge.png (5x6 tiles = 80x96 px)
# Atmospheric Groundskeeper's Tudor-Gothic Stone Cottage
# ===========================================================================


def _draw_lodge_chimney_and_smoke(cv: Canvas) -> None:
    """Tall rough-hewn fieldstone chimney on the right puffing pale night smoke."""
    # 1. Pale Night Smoke Wisps (y=0..6, x=60..77) — binary alpha, clustered pixel puffs
    smoke_puffs = [
        (62, 5, 2.0),
        (65, 3, 2.4),
        (70, 2, 2.5),
        (75, 1, 1.8),
    ]
    for scx, scy, sr in smoke_puffs:
        ri = int(math.ceil(sr))
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= sr * sr:
                    if dy < 0 or dx < 0:
                        col = C("coolwhite", 4 if dy < 0 and dx <= 0 else 3)
                    else:
                        col = C("ibushi", 4 if dy == 0 else 3)
                    cv.p(scx + dx, scy + dy, col)
    # Soft dark smoke contour pixels only on bottom-right edge so wisps read on bright or dark maps
    for sx, sy in ((64, 6), (67, 5), (72, 4), (76, 2)):
        cv.p(sx, sy, C("coolwhite", 1))

    # 2. Twin Octagonal Terracotta Chimney Pots (y=6..9, x=59..62 & x=64..67)
    for px0 in (59, 64):
        cv.box(px0, 6, px0 + 3, 9, C("brick", 0), C("brick", 3))
        cv.vline(px0 + 1, 7, 9, C("rooftile", 4))
        cv.hline(px0, px0 + 3, 6, C("rooftile", 5))
        cv.hline(px0 + 1, px0 + 2, 6, C("kuro", 0))  # soot-blackened flue mouth

    # 3. Projecting Weathered Stone Drip-Cap (x=56..69, y=10..12)
    cv.bevel_box(56, 10, 69, 12, C("stone", 0), C("stone", 5), C("pavement", 1), C("stone", 3))

    # 4. Rough-Hewn Fieldstone Chimney Shaft (x=57..68, y=13..36)
    cv.box(57, 13, 68, 36, C("stone", 0), C("soil", 2))
    draw_fieldstone_masonry(cv, 58, 13, 67, 35, seed=401, cool_x=64)
    # Stepped lead/mortar flashing at base of chimney on roof (y=35..37)
    cv.hline(56, 69, 36, C("ibushi", 2))
    cv.hline(56, 69, 37, C("kawara", 0))
    draw_moss_tuft(cv, 58, 35, size=2, seed=405)


def _draw_mossy_slate_roof(cv: Canvas) -> None:
    """Steep 3/4 weathered mossy blue-slate & dark-timber roof (y=11..46, ~38% depth)."""
    # Main east-west north ridge roll (y=11..13, x=11..56, chimney occupies 57..68)
    cv.hline(11, 68, 11, C("kawara", 0))
    cv.hline(11, 56, 12, C("kawara", 5))
    cv.hline(11, 56, 13, C("ibushi", 3))

    # 3/4 Sloped Scalloped/Staggered Slate Shingles (y=14..45, flaring x=11..68 -> x=4..75)
    for y in range(14, 46):
        t = (y - 14) / 31.0
        xl = int(round(11 - 7 * t))
        xr = int(round(68 + 7 * t))

        course = (y - 14) // 4
        in_c = (y - 14) % 4
        stagger = (course % 2) * 3

        # Outer dark-oak rake bargeboards (3px wide on left & right)
        for bx in range(xl, xl + 3):
            cv.p(bx, y, C("darkwood", 0) if bx == xl else C("wood", 3 if bx == xl + 1 else 1))
        for bx in range(xr - 2, xr + 1):
            cv.p(bx, y, C("darkwood", 0) if bx == xr else C("darkwood", 2 if bx == xr - 2 else 1))

        # Slate shingle body between bargeboards
        for x in range(xl + 3, xr - 2):
            sx = x + stagger
            shingle_id = sx // 6
            in_s = sx % 6
            sn = _hnoise(shingle_id, course, 419)
            pn = _hnoise(x, y, 421)

            # Shadow cast by tall right chimney onto right roof slope
            in_chimney_shadow = (x >= 52 and y <= 39) or x >= 58

            if in_c == 3:
                # Overlapping scalloped slate bottom shadow lip
                if in_s in (0, 5):
                    col = C("kawara", 0)
                else:
                    col = C("kawara", 1 if not in_chimney_shadow else 0)
            elif in_s == 0:
                # Vertical gap between adjacent slates
                col = C("kawara", 1 if x < 42 else 0)
            else:
                base_i = 4 if x < 38 else (3 if not in_chimney_shadow else 2)
                if sn % 4 == 0:
                    base_i += 1
                elif sn % 5 == 0:
                    base_i -= 1
                base_i = max(1, min(5, base_i))
                ramp = "kawara" if sn % 3 != 0 else "ibushi"
                col = C(ramp, base_i)
                # Crisp top-left slate edge highlight
                if in_c == 0 and 1 <= in_s <= 4 and not in_chimney_shadow and sn % 3 != 1:
                    col = C(ramp, min(6, base_i + 1))
                elif pn % 23 == 0:
                    # Pale lichen fleck
                    col = C("ibushi", min(5, base_i + 1))

            cv.p(x, y, col)

    # Eave fascia & carved bargeboard drop-finials (y=46..47)
    cv.hline(4, 75, 46, C("darkwood", 1))
    cv.hline(5, 74, 47, C("darkwood", 0))
    for fx in (5, 74):
        cv.vline(fx, 46, 49, C("darkwood", 0))
        cv.p(fx, 47, C("wood", 3))

    # Rich mossy cushions thriving on damp slate shingles (before painting chimney & front gable!)
    draw_moss_tuft(cv, 15, 22, size=3, seed=431)
    draw_moss_tuft(cv, 12, 36, size=3, seed=432, lush=True)
    draw_moss_tuft(cv, 18, 42, size=2, seed=433)
    draw_moss_tuft(cv, 62, 41, size=3, seed=434)
    draw_moss_tuft(cv, 69, 43, size=2, seed=435, lush=True)


def _draw_tudor_half_timber_gable(cv: Canvas) -> None:
    """Projecting central Tudor half-timbered cross-gable + receding north ridge."""
    # 1. Receding North-South Ridge Spine (x=39..40, y=11..16) joining main north ridge!
    for ry in range(11, 17):
        cv.p(38, ry, C("kawara", 1))
        cv.p(39, ry, C("kawara", 6))
        cv.p(40, ry, C("ibushi", 4))
        cv.p(41, ry, C("kawara", 1))
    # Lead valley flashing lines flanking the cross-gable
    cv.line(38, 15, 21, 41, C("ibushi", 2))
    cv.line(41, 15, 58, 41, C("kawara", 1))

    # 2. Fill Aged Cream Lime-Plaster Gable Triangle (apex 39..40, y=17 -> x=21..58, y=43)
    cv.poly_fill([(39, 17), (40, 17), (58, 43), (21, 43)], C("cream", 4))
    for y in range(18, 43):
        hw = int((y - 16) * 18 / 27)
        for x in range(40 - hw, 40 + hw):
            n = _hnoise(x, y, 441)
            if x >= 44:
                col = C("cream", 3 if n % 4 != 0 else 2)
            elif x < 34 and n % 3 == 0:
                col = C("cream", 5)
            else:
                col = C("cream", 4) if n % 5 != 0 else C("kinari", 3)
            # Subtle hairline plaster crack on right panel
            if (x, y) in ((48, 36), (49, 37), (49, 38), (50, 39)):
                col = C("cream", 1)
            cv.p(x, y, col)

    # 3. Authentic Pegged Dark-Oak Timber Framing (`wood` & `darkwood`)
    t_out = C("darkwood", 0)
    t_dark = C("darkwood", 2)
    t_mid = C("wood", 2)
    t_hi = C("wood", 4)
    t_peg = C("cedar", 5)

    # Horizontal collar beam (y=32..33, x=28..51)
    cv.hline(28, 51, 32, t_hi)
    cv.hline(28, 51, 33, t_dark)
    # Lower horizontal bressummer beam overhanging stone wall (y=42..44, x=19..60)
    cv.box(19, 42, 60, 44, t_out, t_mid)
    cv.hline(20, 48, 42, t_hi)
    cv.hline(20, 59, 43, t_mid)
    # 4 Carved oak corbel brackets supporting jetty overhang (y=45..47)
    for cx_b in (22, 32, 47, 57):
        cv.rect(cx_b, 45, cx_b + 1, 47, t_out)
        cv.p(cx_b, 45, t_hi)
        cv.p(cx_b, 46, t_mid)

    # Vertical king-post & queen-posts + diagonal Tudor wind-braces
    cv.vline(39, 18, 24, t_hi)
    cv.vline(40, 18, 24, t_dark)
    for qx in (33, 46):
        cv.vline(qx, 26, 41, t_hi if qx < 40 else t_mid)
        cv.vline(qx + 1, 26, 41, t_dark)
    # Diagonal braces in lower plaster panels
    cv.line(25, 41, 32, 34, t_mid)
    cv.line(26, 41, 32, 35, t_dark)
    cv.line(54, 41, 48, 34, t_mid)
    cv.line(53, 41, 48, 35, t_dark)
    # Wooden trenail pegs
    for px, py in ((33, 33), (46, 33), (26, 43), (33, 43), (46, 43), (53, 43)):
        cv.p(px, py, t_peg)

    # 4. Small Attic Diamond-Leaded Lancet Window (x=36..43, y=24..32)
    cv.box(36, 24, 43, 32, t_out, C("orange", 3))
    cv.rect(37, 25, 42, 31, C("orange", 4))
    cv.rect(38, 26, 41, 30, C("yellow", 4))
    # Diamond lead lattice inside attic window
    cv.line(37, 28, 40, 25, C("wood", 2))
    cv.line(39, 31, 42, 28, C("wood", 2))
    cv.line(37, 28, 40, 31, C("wood", 2))
    cv.line(39, 25, 42, 28, C("wood", 2))
    cv.hline(35, 44, 32, C("stone", 4))

    # 5. Heavy Raking Dark-Oak Bargeboards & Apex Finial Spike
    cv.vline(39, 13, 17, t_hi)
    cv.vline(40, 13, 17, t_out)
    cv.p(39, 12, t_out)

    cv.line(39, 15, 18, 43, t_out)
    cv.line(39, 16, 19, 43, t_hi)
    cv.line(39, 17, 20, 43, t_mid)
    cv.line(39, 18, 21, 43, t_out)

    cv.line(40, 15, 61, 43, t_out)
    cv.line(40, 16, 60, 43, t_mid)
    cv.line(40, 17, 59, 43, t_dark)
    cv.line(40, 18, 58, 43, t_out)


def _draw_leaded_diamond_casement(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Warm amber Tudor leaded-diamond double-casement window with stone lintel & sill."""
    # Warm interior glow spilled onto adjacent fieldstone
    cv.radial_glow((x0 + x1) // 2, (y0 + y1) // 2, 5.0, 11.5, only_opaque=True)

    # Rough-hewn stone lintel (y0-2 .. y0)
    cv.bevel_box(x0 - 1, y0 - 2, x1 + 1, y0, C("stone", 0), C("stone", 5), C("flagstone", 1), C("stone", 3))
    cv.vline((x0 + x1) // 2, y0 - 2, y0, C("stone", 1))

    # Dark oak outer casement frame & center mullion
    cv.box(x0, y0 + 1, x1, y1 - 2, C("darkwood", 0), C("darkwood", 2))
    mid_x = (x0 + x1) // 2
    for px0, px1 in ((x0 + 2, mid_x - 1), (mid_x + 2, x1 - 2)):
        py0, py1 = y0 + 3, y1 - 4
        cv.box(px0 - 1, py0 - 1, px1 + 1, py1 + 1, C("darkwood", 0))
        # Glowing warm amber-gold interior gradient
        pcx = (px0 + px1) / 2.0
        pcy = (py0 + py1) / 2.0
        for y in range(py0, py1 + 1):
            for x in range(px0, px1 + 1):
                d = abs(x - pcx) * 0.7 + abs(y - pcy) * 0.45
                if d <= 1.3:
                    col = C("yellow", 5)
                elif d <= 2.4:
                    col = C("yellow", 4)
                elif d <= 3.5:
                    col = C("orange", 4)
                else:
                    col = C("orange", 3)
                # Crisp diagonal diamond lead cames!
                if ((x + y) % 4 == 0) or ((x - y) % 4 == 0):
                    col = C("orange", 1) if d <= 2.4 else C("wood", 2)
                cv.p(x, y, col)

    # Center wooden mullion post
    cv.vline(mid_x, y0 + 2, y1 - 3, C("wood", 3))
    cv.vline(mid_x + 1, y0 + 2, y1 - 3, C("darkwood", 1))

    # Projecting weathered stone windowsill + golden reflection + moss tuft
    cv.bevel_box(x0 - 1, y1 - 1, x1 + 1, y1 + 1, C("stone", 0), C("cream", 5), C("flagstone", 1), C("stone", 4))
    draw_moss_tuft(cv, x0 + 1, y1 + 1, size=2, seed=455)


def _draw_stacked_firewood_and_shovel(cv: Canvas) -> None:
    """Stacked split firewood under right timber lean-to eaves + grave-digger's iron shovel."""
    # 1. Rustic Timber Firewood Lean-To Rack (x=56..73, y=70..89)
    # Sloped dark-plank shelter rooflet (y=70..73)
    cv.poly_fill([(55, 71), (74, 73), (74, 74), (55, 73)], C("darkwood", 2))
    cv.line(55, 70, 74, 72, C("wood", 4))
    cv.line(55, 71, 74, 73, C("wood", 2))
    cv.hline(55, 74, 74, C("darkwood", 0))
    draw_moss_tuft(cv, 67, 71, size=2, seed=461)

    # Dark recess behind firewood logs + oak side posts
    cv.rect(56, 75, 73, 89, C("darkwood", 0))
    cv.vline(56, 74, 89, C("wood", 2))
    cv.vline(57, 74, 89, C("darkwood", 1))
    cv.vline(72, 74, 89, C("wood", 1))
    cv.vline(73, 74, 89, C("darkwood", 0))

    # 4 Tightly Stacked Rows of Split Cordwood End-Grains (x=58..71, y=75..89)
    log_rows = [
        (86, [58, 62, 66, 69]),
        (82, [59, 63, 67]),
        (79, [58, 62, 66, 69]),
        (76, [60, 64, 68]),
    ]
    for ly, lxs in log_rows:
        for i, lx in enumerate(lxs):
            lw = 3 if lx <= 67 else 2
            # Bark contour around split log end
            cv.box(lx, ly, lx + lw, ly + 3, C("darkwood", 1))
            # Pale warm cedar/oak split heartwood end-grain!
            c_heart = C("cedar", 5 if (i + ly) % 2 == 0 else 4)
            c_ring = C("floorwood", 3)
            cv.rect(lx + 1, ly + 1, lx + lw - 1, ly + 2, c_heart)
            cv.p(lx + lw - 1, ly + 2, c_ring)

    # 2. Leaning Grave-Digger's Shovel (x=49..55, y=63..90)
    # Crisp wooden D-grip handle at top (x=51..55, y=63..67)
    cv.box(51, 63, 55, 66, C("wood", 0))
    cv.hline(52, 54, 63, C("cedar", 5))
    cv.vline(51, 64, 65, C("wood", 4))
    cv.vline(55, 64, 65, C("wood", 2))
    cv.hline(52, 54, 66, C("wood", 3))
    # Open 1px hole inside D-grip (shows stone wall behind!)
    cv.p(53, 64, C("stone", 2))
    cv.p(53, 65, C("soil", 2))

    # Diagonal ash-wood shovel shaft (from (53,67) down-left to (51,80))
    for sy in range(67, 81):
        sx = 53 - (sy - 67) // 6
        cv.p(sx - 1, sy, C("wood", 0))
        cv.p(sx, sy, C("cedar", 4 if sy < 75 else 3))
        cv.p(sx + 1, sy, C("wood", 2))

    # Pointed Forged-Iron Grave Spade Blade at bottom (x=49..54, y=81..90)
    cv.hline(49, 54, 81, C("steel", 0))
    cv.hline(50, 53, 81, C("steel", 5))  # foot-tread top lip
    for by in range(82, 88):
        cv.p(49, by, C("steel", 0))
        cv.p(50, by, C("steel", 4))
        cv.p(51, by, C("steel", 3))
        cv.p(52, by, C("steel", 2))
        cv.p(53, by, C("steel", 1))
        cv.p(54, by, C("kuro", 0))
    # Central forged socket spine
    cv.vline(51, 82, 85, C("steel", 5))
    # Pointed V-tip of grave shovel + damp graveyard soil smudges!
    cv.hline(50, 53, 88, C("soil", 2))
    cv.p(49, 88, C("steel", 0))
    cv.p(54, 88, C("kuro", 0))
    cv.hline(50, 53, 89, C("steel", 0))
    cv.hline(51, 52, 89, C("soil", 3))
    cv.hline(51, 52, 90, C("soil", 0))


def _draw_arched_oak_door_and_lantern(cv: Canvas) -> None:
    """Centered (`dx=2`, x=24..55) Tudor-Gothic arched pegged-oak cottage door + brass oil lantern."""
    # 1. Dressed Stone Voussoir Arch Surround (x=27..50, y=49..89)
    # Arched stone hood & voussoirs
    for y in range(49, 90):
        for x in range(27, 51):
            dx = x - 38.5
            dy = y - 57.0
            if y < 57:
                r = math.hypot(dx, dy * 1.15)
                if 7.2 <= r <= 11.6:
                    angle_seg = int((math.atan2(dy, dx) + 3.15) * 4.5)
                    is_joint = (int(r * 2) == 15) and (angle_seg % 2 == 0)
                    col = C("stone", 1 if is_joint else (5 if dx < 0 else 3))
                    if r >= 10.7:
                        col = C("stone", 0)
                    cv.p(x, y, col)
            else:
                # Stone jambs (x=27..31 and x=46..50)
                if 27 <= x <= 31:
                    is_j = (y % 6 == 0)
                    if x in (27, 31):
                        cv.p(x, y, C("stone", 0))
                    else:
                        cv.p(x, y, C("stone", 2 if is_j else (5 if x == 28 else 4)))
                elif 46 <= x <= 50:
                    is_j = (y % 6 == 3)
                    if x in (46, 50):
                        cv.p(x, y, C("pavement", 0))
                    else:
                        cv.p(x, y, C("flagstone", 1 if is_j else 3))

    # 2. Arched Pegged-Oak Cottage Door (x=32..45, y=52..89)
    for y in range(52, 90):
        for x in range(32, 46):
            if y < 57:
                r = math.hypot(x - 38.5, (y - 57.0) * 1.15)
                if r > 7.3:
                    continue
            # Deep 1px top-left reveal shadow inside stone arch
            if x == 32 or (y < 57 and math.hypot(x - 38.5, (y - 57.0) * 1.15) >= 6.2):
                cv.p(x, y, C("darkwood", 0))
                continue
            if x == 45:
                cv.p(x, y, C("darkwood", 1))
                continue

            # Vertical weathered oak planks (seams at x=35, 38, 41)
            if x in (35, 38, 41):
                cv.p(x, y, C("darkwood", 1))
            else:
                pn = _hnoise(x, y // 3, 477)
                base_w = 3 if x < 40 else 2
                if pn % 4 == 0:
                    base_w += 1
                col = C("wood", min(5, base_w))
                if x in (33, 36, 39, 42):
                    col = C("wood", min(5, base_w + 1))
                cv.p(x, y, col)

    # Wooden trenail pegs along upper & lower oak rails
    for px in (34, 37, 40, 43):
        cv.p(px, 60, C("cedar", 5))
        cv.p(px, 82, C("cedar", 4))

    # Small barred iron peep-grille in upper door (x=37..41, y=57..60)
    cv.box(37, 57, 41, 60, C("kuro", 0), C("orange", 3))
    cv.vline(39, 57, 60, C("kuro", 1))
    cv.p(38, 58, C("yellow", 4))

    # 2 Heavy Wrought-Iron Fleur-de-Lis Strap Hinges (y=63..64 & y=79..80)
    for hy in (63, 79):
        cv.hline(32, 42, hy, C("kuro", 1))
        cv.hline(33, 41, hy - 1, C("steel", 2))
        cv.p(42, hy - 1, C("kuro", 2))
        cv.p(42, hy + 1, C("kuro", 0))
        cv.p(43, hy, C("steel", 3))

    # Forged-iron ring latch / knocker on right stile (x=42..44, y=70..73)
    cv.p(43, 70, C("steel", 4))
    cv.box(42, 71, 44, 73, C("kuro", 1))
    cv.p(42, 72, C("steel", 4))

    # 3. Hanging Brass Oil Lantern on Left Stone Jamb (x=24..29, y=52..63)
    # Cast warm golden lantern glow onto stone arch, upper-left oak door & masonry!
    cv.radial_glow(27, 59, 4.0, 10.5, only_opaque=True)

    # Wrought-iron scroll wall bracket (x=25..29, y=52..54)
    cv.hline(25, 29, 52, C("kuro", 1))
    cv.p(29, 53, C("kuro", 0))
    cv.p(28, 53, C("kuro", 2))
    cv.p(27, 54, C("straw", 4))  # brass hanging ring

    # Tarnished brass lantern hood, cage & glowing oil flame (x=25..29, y=55..62)
    cv.hline(26, 28, 55, C("straw", 5))
    cv.hline(25, 29, 56, C("straw", 3))
    cv.p(26, 56, C("yellow", 4))
    # Glowing lantern glass body (y=57..60)
    cv.box(25, 57, 29, 61, C("straw", 2), C("orange", 4))
    cv.rect(26, 57, 28, 60, C("yellow", 4))
    cv.p(27, 58, C("white", 6))
    cv.p(27, 59, C("yellow", 5))
    # Brass base pan
    cv.hline(25, 29, 61, C("straw", 4))
    cv.hline(26, 28, 62, C("straw", 1))


def build_caretaker_lodge() -> Canvas:
    """Build `gm-w12-caretaker-lodge.png` (80x96, 5x6)."""
    W, H = 80, 96
    cv = Canvas(W, H)

    # ------------------------------------------------------------------
    # 1. Grounded Contact Shadow (y=93..95)
    # ------------------------------------------------------------------
    cv.hline(5, 75, 94, C("pavement", 0))
    cv.hline(7, 73, 93, C("pavement", 0))
    cv.hline(23, 73, 95, C("ink", 0))

    # ------------------------------------------------------------------
    # 2. Coursed Grey-Brown Fieldstone Lower Walls (y=46..89, x=6..73)
    # ------------------------------------------------------------------
    cv.vline(6, 46, 89, C("soil", 0))
    cv.vline(73, 46, 89, C("stone", 0))
    cv.vline(74, 48, 89, C("flagstone", 1))  # subtle 3D chimney-side stone return
    cv.vline(75, 49, 89, C("stone", 0))

    draw_fieldstone_masonry(cv, 7, 46, 72, 89, seed=409, cool_x=50)

    # Stout corner stone quoins on left corner (x=6..10) & chimney buttress seam (x=65)
    for qy in range(48, 88, 8):
        qw = 4 if (qy // 8) % 2 == 0 else 3
        cv.bevel_box(6, qy, 6 + qw, qy + 3, C("stone", 0), C("stone", 5), C("flagstone", 1), C("stone", 3))
    cv.vline(65, 47, 70, C("soil", 1))

    # Eave shadow directly under roof & Tudor jetty overhang
    for sx in range(7, 73):
        cv.brighten(sx, 47, -1)
        if 20 <= sx <= 59:
            cv.brighten(sx, 48, -1)

    # ------------------------------------------------------------------
    # 3. Steep 3/4 Mossy Slate Roof, Tall Fieldstone Chimney & Tudor Gable
    # ------------------------------------------------------------------
    _draw_mossy_slate_roof(cv)
    _draw_lodge_chimney_and_smoke(cv)
    _draw_tudor_half_timber_gable(cv)

    # ------------------------------------------------------------------
    # 4. Left Casement Window, Centered Oak Portal + Lantern, Right Woodpile + Shovel
    # ------------------------------------------------------------------
    _draw_leaded_diamond_casement(cv, 9, 54, 22, 74)
    _draw_arched_oak_door_and_lantern(cv)
    _draw_stacked_firewood_and_shovel(cv)

    # ------------------------------------------------------------------
    # 5. Mossy Stone Plinth & Centered Flagstone Threshold (`dx=2`, x=24..55)
    # ------------------------------------------------------------------
    cv.bevel_box(5, 90, 75, 92, C("stone", 0), C("flagstone", 4), C("stone", 1), C("flagstone", 2))
    for jx in range(13, 72, 11):
        cv.vline(jx, 91, 92, C("stone", 1))

    # Centered caretaker cottage flagstone doorstep (dx=2: x=24..55, y=89..93)
    cv.bevel_box(26, 89, 52, 91, C("stone", 0), C("stone", 5), C("flagstone", 2), C("stone", 4))
    cv.bevel_box(24, 91, 55, 94, C("stone", 0), C("stone", 4), C("flagstone", 1), C("flagstone", 3))
    cv.hline(34, 44, 90, C("flagstone", 3))

    # Damp groundskeeper moss & weed tufts along base
    draw_moss_tuft(cv, 8, 89, size=3, seed=491, lush=True)
    draw_moss_tuft(cv, 22, 89, size=2, seed=492)
    draw_moss_tuft(cv, 73, 90, size=2, seed=493)

    return cv


# ===========================================================================
# CLI Entrypoint & Programmatic Verification
# ===========================================================================


BUILDERS = [
    ("gm-w12-family-mausoleum.png", (80, 96), build_family_mausoleum),
    ("gm-w12-conservatory-glass.png", (112, 96), build_conservatory_glass),
    ("gm-w12-caretaker-lodge.png", (80, 96), build_caretaker_lodge),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G36 Gothic Manor Buildings B.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output staging directory for 1x PNGs.",
    )
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    all_ok = True
    for filename, expected_dims, fn in BUILDERS:
        cv = fn()
        img = cv.to_image()
        if img.size != expected_dims:
            print(f"[FAIL] {filename}: size {img.size} != {expected_dims}", file=sys.stderr)
            all_ok = False
            continue
        out_path = out_dir / filename
        img.save(out_path, format="PNG")
        res = verify_sprite(out_path, pal, forbid_pure_black=True)
        pv = res.palette_violations
        av = res.alpha_violations
        pb = res.pure_black_pixels
        status = "PASS" if res.ok else "FAIL"
        print(f"[{status}] {filename} ({img.width}x{img.height}) pv={pv} av={av} pb={pb}")
        if not res.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
