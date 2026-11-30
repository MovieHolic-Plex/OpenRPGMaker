#!/usr/bin/env python3
"""OGv2 Steampunk v3 Full-Spectrum Worker W01 — Victorian-Steampunk Buildings A (Pure 1-Pass).

Generates 6 high-craft 16px-grid 3/4 Victorian-Steampunk commercial & industrial buildings
into `tiledata/steampunk-city/ogv2-v3-fullspectrum/pieces/`, strictly locked to
`tiledata/steampunk-city/steampunk-fable-master.json` (binary alpha 0/255, pv=0, av=0,
pure_black=0, zero English/Latin/Roman text, material-colored soft contours):

  1. sp-ogv2-v3-bld-royal-apothecary.png     (80x96,  5x6, dx=2)    — Royal Racing-Green & Gilded-Brass Alchemical Apothecary
  2. sp-ogv2-v3-bld-crimson-tavern.png       (96x96,  6x6, dx=2..3) — The Brass Griffin Victorian Taproom & Pub
  3. sp-ogv2-v3-bld-cobalt-telegraph.png     (80x112, 5x7, dx=2)    — Imperial Cobalt-Enamel Telegraph & Pneumatic Exchange
  4. sp-ogv2-v3-bld-bathstone-bakery.png     (80x96,  5x6, dx=2)    — Bath Honey-Stone Steam Patisserie & Salon de The
  5. sp-ogv2-v3-bld-prussian-haberdasher.png (80x96,  5x6, dx=2)    — Savile Row Prussian-Iron & Velvet Tailor
  6. sp-ogv2-v3-bld-copper-foundry-hall.png  (96x96,  6x6, dx=2..3) — Burnished-Copper & Clerestory Boiler Foundry
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v3-fullspectrum" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Architectural, Material & Steampunk Craft Helpers
# ---------------------------------------------------------------------------


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def draw_contact_shadow(
    cv: Canvas,
    x0: int,
    y_base: int,
    x1: int,
    right_ext: int = 3,
    y_top_right: int | None = None,
    warm: bool = False,
) -> None:
    """Soft 2-step bottom + right-side 3/4 ground shadow without pure black."""
    c_deep = rc("soot_mortar", 0)
    c_edge = rc("coal_smoke_haze", 2) if not warm else rc("soot_mortar", 2)
    cv.hline(x0 + 1, x1 + right_ext - 1, y_base, c_deep)
    if y_base + 1 < cv.h:
        cv.hline(x0 + 2, x1 + right_ext, y_base + 1, c_edge)
    if y_top_right is not None:
        for y in range(y_top_right, y_base + 1):
            span = 1 if y < y_top_right + 9 else right_ext
            for dx in range(1, span + 1):
                cv.px(x1 + dx, y, c_deep if dx == 1 else c_edge)


def draw_steam_plume(
    cv: Canvas,
    blobs: list[tuple[int, int, int]],
    tint: str = "steam",
) -> None:
    """Multi-lobe billowing pixel-art steam/smoke puff with sunlit crown and non-black contour."""
    pts: set[tuple[int, int]] = set()
    for bx, by, br in blobs:
        for y in range(by - br - 1, by + br + 2):
            for x in range(bx - br - 1, bx + br + 2):
                if (x - bx) ** 2 + (y - by) ** 2 <= br * br + 1:
                    if 0 <= x < cv.w and 0 <= y < cv.h:
                        pts.add((x, y))
    if not pts:
        return
    min_x = min(p[0] for p in pts)
    min_y = min(p[1] for p in pts)
    max_x = max(p[0] for p in pts)
    max_y = max(p[1] for p in pts)
    span = max(1, (max_x - min_x) + (max_y - min_y))
    for x, y in pts:
        edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        shade = ((x - min_x) + (y - min_y)) / span
        if tint == "coal":
            if edge:
                c = rc("coal_smoke_haze", 7 if shade < 0.35 else (4 if shade < 0.72 else 2))
            elif shade < 0.26:
                c = rc("portland_ivory", 10)
            elif shade < 0.52:
                c = rc("coal_smoke_haze", 11)
            elif shade < 0.78:
                c = rc("coal_smoke_haze", 8)
            else:
                c = rc("coal_smoke_haze", 5)
        elif tint == "alchem":
            if edge:
                c = rc("verdigris_mint", 8 if shade < 0.35 else (5 if shade < 0.7 else 3))
            elif shade < 0.28:
                c = rc("white", 6)
            elif shade < 0.55:
                c = rc("gas_wash_emerald", 12)
            elif shade < 0.80:
                c = rc("verdigris_mint", 9)
            else:
                c = rc("verdigris_mint", 6)
        else:
            if edge:
                c = rc("tarnished_silver", 9 if shade < 0.35 else (6 if shade < 0.72 else 4))
            elif shade < 0.28:
                c = rc("white", 6)
            elif shade < 0.54:
                c = rc("portland_ivory", 11)
            elif shade < 0.78:
                c = rc("tarnished_silver", 11)
            else:
                c = rc("tarnished_silver", 8)
        cv.px(x, y, c)


def draw_tapered_shingle_roof(
    cv: Canvas,
    x_top_l: int,
    x_top_r: int,
    x_bot_l: int,
    x_bot_r: int,
    y0: int,
    y1: int,
    ramp: str,
    style: str = "fishscale",
    seed: int = 37,
) -> None:
    """Tapered 3/4 trapezoidal shingle/scallop roof with top-left light and ramp[0] contour."""
    n = len(R[ramp])
    hi = min(n - 2, max(6, int(n * 0.72)))
    mid = max(4, int(n * 0.52))
    lo = max(2, int(n * 0.32))
    deep = max(1, int(n * 0.16))
    h = max(1, y1 - y0)

    for y in range(y0, y1 + 1):
        t = (y - y0) / h
        xl = int(round(x_top_l + (x_bot_l - x_top_l) * t))
        xr = int(round(x_top_r + (x_bot_r - x_top_r) * t))
        ry = y - y0
        course_h = 4 if style == "scallop" else 3
        row_i = ry // course_h
        in_r = ry % course_h
        stagger = (row_i % 2) * 3
        span = max(1, xr - xl)

        for x in range(xl, xr + 1):
            rx = x - xl
            grad = (rx * 100) // span
            col_i = (rx + stagger) // 6
            in_c = (rx + stagger) % 6
            hv = _hash2(col_i, row_i, seed)

            if x in (xl, xr) or y in (y0, y1):
                c = rc(ramp, 0)
            elif x == xl + 1:
                c = rc(ramp, min(n - 1, hi + 1))
            elif x == xr - 1:
                c = rc(ramp, deep)
            else:
                base = hi if grad < 30 else (mid if grad < 68 else lo)
                if hv > 205:
                    base = min(n - 2, base + 1)
                elif hv < 42:
                    base = max(1, base - 1)

                if style == "scallop":
                    # Rounded ceramic scallop tile overlaps with glossy glaze highlight
                    if in_r == course_h - 1 and in_c in (2, 3):
                        idx = max(1, base - 2)
                    elif in_r == course_h - 2 and in_c in (0, 5):
                        idx = max(1, base - 2)
                    elif in_r == 0 and in_c in (2, 3) and grad < 65:
                        idx = min(n - 1, base + 2)
                    elif in_c == 0 and in_r < 2:
                        idx = max(1, base - 1)
                    else:
                        idx = base
                elif style == "fishscale":
                    if in_r == 2:
                        idx = max(1, base - (2 if in_c in (1, 2, 3, 4) else 1))
                    elif in_c == 0:
                        idx = max(1, base - 1)
                    elif in_r == 0 and grad < 58:
                        idx = min(n - 1, base + 1)
                    else:
                        idx = base
                else:
                    # Crisp rectangular Welsh/plum slate courses
                    if in_r == 2 or in_c == 0:
                        idx = max(1, base - 2)
                    elif in_r == 0 and grad < 55:
                        idx = min(n - 1, base + 1)
                    else:
                        idx = base
                c = rc(ramp, idx)
            cv.px(x, y, c)


def draw_masonry_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str,
    mortar_ramp: str,
    course_h: int = 4,
    block_w: int = 7,
    seed: int = 53,
) -> None:
    """Coursed Victorian brick or dressed stone wall with top-left illumination & ramp[0] outline."""
    n = len(R[ramp])
    hi = min(n - 2, max(6, int(n * 0.72)))
    mid = max(4, int(n * 0.54))
    lo = max(2, int(n * 0.38))
    w = max(1, x1 - x0)

    for y in range(y0, y1 + 1):
        ry = y - y0
        row_i = ry // course_h
        in_r = ry % course_h
        stagger = (row_i % 2) * (block_w // 2)
        for x in range(x0, x1 + 1):
            rx = x - x0
            grad = (rx * 100) // w
            col_i = (rx + stagger) // block_w
            in_c = (rx + stagger) % block_w
            hv = _hash2(col_i, row_i, seed)

            if x in (x0, x1) or y in (y0, y1):
                c = rc(ramp, 0)
            elif in_r == course_h - 1:
                c = rc(mortar_ramp, 5 if grad < 50 else 3)
            elif in_c == 0:
                c = rc(mortar_ramp, 4 if grad < 50 else 2)
            else:
                idx = hi if grad < 32 else (mid if grad < 72 else lo)
                if in_r == 0 and grad < 65:
                    idx = min(n - 1, idx + 1)
                if hv > 205:
                    idx = min(n - 2, idx + 1)
                elif hv < 45:
                    idx = max(1, idx - 1)
                c = rc(ramp, idx)
            cv.px(x, y, c)


def draw_pipe_v(
    cv: Canvas,
    x: int,
    y0: int,
    y1: int,
    w: int = 3,
    ramp: str = "burnished_copper",
    flange_step: int = 9,
) -> None:
    n = len(R[ramp])
    hi = min(n - 2, int(n * 0.80))
    mid = int(n * 0.56)
    lo = max(1, int(n * 0.30))
    for y in range(y0, y1 + 1):
        flange = flange_step > 0 and (y - y0) % flange_step == 0 and y0 + 1 < y < y1 - 1
        xa = x - (1 if flange else 0)
        xb = x + w - 1 + (1 if flange else 0)
        tot = max(1, xb - xa)
        for px_x in range(xa, xb + 1):
            rel = px_x - xa
            if rel in (0, tot):
                c = rc(ramp, 0)
            elif rel == 1:
                c = rc(ramp, min(n - 1, hi + (1 if flange else 0)))
            elif rel == tot - 1:
                c = rc(ramp, lo)
            else:
                c = rc(ramp, mid)
            cv.px(px_x, y, c)


def draw_pipe_h(
    cv: Canvas,
    x0: int,
    x1: int,
    y: int,
    h: int = 3,
    ramp: str = "burnished_copper",
    flange_step: int = 10,
) -> None:
    n = len(R[ramp])
    hi = min(n - 2, int(n * 0.80))
    mid = int(n * 0.56)
    lo = max(1, int(n * 0.30))
    for x in range(x0, x1 + 1):
        flange = flange_step > 0 and (x - x0) % flange_step == 0 and x0 + 1 < x < x1 - 1
        ya = y - (1 if flange else 0)
        yb = y + h - 1 + (1 if flange else 0)
        tot = max(1, yb - ya)
        for py in range(ya, yb + 1):
            rel = py - ya
            if rel in (0, tot):
                c = rc(ramp, 0)
            elif rel == 1:
                c = rc(ramp, min(n - 1, hi + (1 if flange else 0)))
            elif rel == tot - 1:
                c = rc(ramp, lo)
            else:
                c = rc(ramp, mid)
            cv.px(x, py, c)


def draw_brass_gear(
    cv: Canvas,
    cx: float,
    cy: float,
    r_out: float,
    r_rim: float,
    teeth: int = 8,
    phase: float = 0.0,
    ramp: str = "burnished_copper",
) -> None:
    n = len(R[ramp])
    r_hole = max(1.6, r_rim * 0.46)
    for y in range(int(cy - r_out - 1), int(cy + r_out + 2)):
        for x in range(int(cx - r_out - 1), int(cx + r_out + 2)):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r_out + 0.35:
                continue
            ang = math.atan2(dy, dx) + phase
            tooth_wave = math.cos(ang * teeth)
            in_tooth = d <= r_rim or (d <= r_out and tooth_wave > 0.18)
            if not in_tooth:
                continue
            on_spoke = abs(math.sin(ang * 2.0)) < 0.28 or d <= 2.0
            if r_hole < d < r_rim - 1.3 and not on_spoke:
                continue
            light = (-dx - dy) / max(1.0, r_out * 1.4)
            if d >= r_out - 0.80 or (d >= r_rim - 0.55 and tooth_wave <= 0.18):
                c = rc(ramp, int(n * 0.18) if light < 0 else int(n * 0.34))
            elif d <= 1.25:
                c = rc(ramp, n - 2)
            else:
                frac = 0.78 if light > 0.32 else (0.58 if light > -0.22 else 0.38)
                if light > 0.58:
                    frac = 0.90
                c = rc(ramp, int(n * frac))
            cv.px(x, y, c)


def draw_wall_lantern(cv: Canvas, x: int, y_top: int, glow_ramp: str = "aether_cyan") -> None:
    """Victorian wrought-iron & silver-pewter wall sconce lantern with cool arc/mantle glow."""
    n = len(R[glow_ramp])
    hi_idx = min(n - 1, 10) if glow_ramp == "furnace_ember" else n - 1
    lo_idx = max(0, hi_idx - 2)
    cv.px(x, y_top, rc("prussian_iron", 1))
    cv.px(x, y_top + 1, rc("tarnished_silver", 10))
    cv.px(x, y_top + 2, rc("coolwhite", 5) if glow_ramp == "aether_cyan" else rc(glow_ramp, hi_idx))
    cv.px(x, y_top + 3, rc(glow_ramp, lo_idx))
    cv.px(x, y_top + 4, rc("tarnished_silver", 6))


# ---------------------------------------------------------------------------
# 1) sp-ogv2-v3-bld-royal-apothecary.png (80x96, 5x6, door on dx=2 = x=32..47)
# ---------------------------------------------------------------------------


def make_royal_apothecary() -> Canvas:
    cv = Canvas(80, 96)

    # Soft bottom & right contact shadow (dx=2 = x=32..47)
    draw_contact_shadow(cv, 6, 92, 72, right_ext=3, y_top_right=40, warm=False)

    # Alchemical emerald-tinted vapor rising from rooftop copper alembic condenser
    draw_steam_plume(cv, [(62, 6, 2), (67, 4, 3), (72, 3, 2)], tint="alchem")

    # --- 1) Tapered 3/4 Prussian-Iron & Verdigris-Mint Mansard Roof (y=7..40) ---
    # Upper 3/4 flat mansard deck (x=14..65 -> 12..67, y=10..18)
    for y in range(10, 19):
        t = (y - 10) / 8.0
        xl = int(round(14 - t * 2))
        xr = int(round(65 + t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (10, 18):
                c = rc("verdigris_mint", 0)
            elif x <= xl + 2 or x >= xr - 2 or y in (11, 17):
                c = rc("verdigris_mint", 7 if x < 44 and y < 16 else 4)
            else:
                c = rc("prussian_iron", 5 if (x + y) % 4 != 0 else 7)
            cv.px(x, y, c)

    # Ornate wrought-iron & silver-pewter apothecary roof cresting (y=7..9, x=15..64)
    cv.hline(15, 64, 9, rc("prussian_iron", 1))
    for fx in range(16, 65, 4):
        cv.vline(fx, 7, 9, rc("prussian_iron", 3))
        cv.px(fx, 7, rc("tarnished_silver", 11))
        if fx + 2 <= 63:
            cv.px(fx + 2, 8, rc("verdigris_mint", 8))

    # Glowing Alchemical Skylight on upper mansard deck (x=21..39, y=12..17)
    cv.frame(21, 12, 39, 17, rc("pewter_zinc", 5))
    for y in range(13, 17):
        for x in range(22, 39):
            if x in (27, 33):
                c = rc("pewter_zinc", 8)
            else:
                d_gl = abs(x - 29) + abs(y - 14)
                c = rc("alchem_emerald", 10 if d_gl < 3 else (8 if d_gl < 6 else 6))
                if (x, y) in ((23, 13), (28, 13), (34, 13)):
                    c = rc("aether_cyan", 11)
            cv.px(x, y, c)

    # Rooftop Burnished-Copper Alembic Retort & Swan-Neck Condenser Vent (x=51..63, y=6..18)
    cv.disc(54.5, 14.5, 3.2, rc("burnished_copper", 5))
    cv.disc(54.0, 14.0, 2.1, rc("burnished_copper", 9))
    cv.px(53, 13, rc("coolwhite", 5))
    cv.line(55, 11, 58, 8, rc("burnished_copper", 8))
    cv.line(56, 11, 59, 8, rc("burnished_copper", 4))
    draw_pipe_v(cv, 59, 6, 18, w=3, ramp="burnished_copper", flange_step=5)
    cv.hline(58, 62, 6, rc("tarnished_silver", 10))

    # Steep 3/4 Prussian-Iron Fishscale Mansard Slope (x=12..67 -> 5..74, y=19..38)
    draw_tapered_shingle_roof(cv, 12, 67, 5, 74, 19, 38, "prussian_iron", style="fishscale", seed=107)
    # Verdigris-mint hip ribs & oxidized copper flashing seams
    for dy in range(20):
        t = dy / 19.0
        xl = int(round(12 - t * 7))
        xr = int(round(67 + t * 7))
        y = 19 + dy
        cv.px(xl, y, rc("verdigris_mint", 0))
        cv.px(xl + 1, y, rc("verdigris_mint", 8))
        cv.px(xl + 2, y, rc("verdigris_mint", 5))
        cv.px(xr, y, rc("verdigris_mint", 0))
        cv.px(xr - 1, y, rc("verdigris_mint", 4))
        cv.px(xr - 2, y, rc("verdigris_mint", 6))

    # Twin Verdigris-Hooded Mansard Dormers (left x=14..24, right x=55..65, y=22..36)
    for dx0 in (14, 55):
        cv.hline(dx0 + 3, dx0 + 7, 22, rc("verdigris_mint", 9))
        cv.hline(dx0 + 1, dx0 + 9, 23, rc("verdigris_mint", 7))
        cv.hline(dx0, dx0 + 10, 24, rc("verdigris_mint", 4))
        cv.rect(dx0 + 1, 25, dx0 + 9, 35, rc("walnut_burl", 1))
        cv.frame(dx0 + 2, 26, dx0 + 8, 34, rc("portland_ivory", 10))
        for y in range(27, 34):
            for x in range(dx0 + 3, dx0 + 8):
                if x == dx0 + 5 or y == 30:
                    c = rc("walnut_burl", 2)
                elif y >= 31 and x in (dx0 + 3, dx0 + 7):
                    c = rc("alchem_emerald", 9)
                elif (x + y) % 4 == 0 and y < 30:
                    c = rc("aether_cyan", 10)
                else:
                    c = rc("stained_sapphire", 7 if y < 30 else 5)
                cv.px(x, y, c)
        cv.hline(dx0, dx0 + 10, 35, rc("portland_ivory", 9))

    # Central Rooftop Copper & Verdigris Alembic-Sun Guild Medallion (x=34..45, y=21..35)
    cv.rect(34, 21, 45, 35, rc("british_racing_green", 1))
    cv.frame(34, 21, 45, 35, rc("tarnished_silver", 9))
    cv.frame(35, 22, 44, 34, rc("british_racing_green", 4))
    draw_brass_gear(cv, 39.5, 28.0, r_out=4.4, r_rim=3.1, teeth=8, phase=0.2, ramp="burnished_copper")
    cv.disc(39.5, 28.0, 1.8, rc("alchem_emerald", 9))
    cv.px(39, 27, rc("alchem_emerald", 11))

    # Molded Silver-Pewter & Burnished-Copper Eaves Cornice (y=38..40)
    cv.hline(5, 74, 38, rc("tarnished_silver", 10))
    cv.hline(5, 74, 39, rc("burnished_copper", 6))
    cv.hline(6, 73, 40, rc("walnut_burl", 0))

    # --- 2) Sage-Stucco & Walnut-Burl Half-Timber Upper Story (y=41..62, x=7..72) ---
    for y in range(41, 63):
        for x in range(7, 73):
            if x in (7, 72) or y in (41, 62):
                c = rc("walnut_burl", 0)
            elif x in (8, 9, 31, 32, 47, 48, 70, 71) or y in (42, 60, 61):
                c = rc("walnut_burl", 6 if x < 44 else 4)
            else:
                hv = _hash2(x // 2, y // 2, 19)
                base = 9 if x < 38 else (8 if x < 56 else 7)
                if hv > 210:
                    base = min(11, base + 1)
                elif hv < 40:
                    base = max(5, base - 1)
                c = rc("sage_stucco", base)
            cv.px(x, y, c)

    # Carved diagonal half-timber braces on outer stucco bays
    cv.line(9, 43, 12, 50, rc("walnut_burl", 3))
    cv.line(69, 43, 66, 50, rc("walnut_burl", 2))
    # Exterior vertical copper reagent return pipe on right pilaster
    draw_pipe_v(cv, 70, 41, 90, w=3, ramp="burnished_copper", flange_step=10)

    # Upper Mullioned Leaded-Glass Herbarium Windows (left x=12..29, right x=50..67, y=44..57)
    for wx0, wx1 in ((12, 29), (50, 67)):
        cv.rect(wx0, 44, wx1, 57, rc("walnut_burl", 0))
        cv.frame(wx0 + 1, 45, wx1 - 1, 56, rc("portland_ivory", 10))
        for y in range(46, 56):
            for x in range(wx0 + 2, wx1 - 1):
                if (x - wx0) % 5 == 0 or y == 50:
                    c = rc("walnut_burl", 2)
                elif y >= 53 and (x - wx0) % 5 in (2, 3):
                    # Coloured apothecary specimen jars on upper sill
                    jar_r = "alchem_emerald" if (x // 5) % 2 == 0 else "voltaic_violet"
                    c = rc(jar_r, 9 if y == 53 else 7)
                elif (x + y) % 5 == 0 and y < 50:
                    c = rc("coolwhite", 5) if y == 46 else rc("aether_cyan", 10)
                else:
                    c = rc("stained_sapphire", 7 if y < 50 else 5) if y < 51 else rc("prussian_iron", 5)
                cv.px(x, y, c)
        # Window sill + lush English ivy herb box
        cv.hline(wx0 - 1, wx1 + 1, 57, rc("walnut_burl", 7))
        for hx in range(wx0 + 1, wx1):
            cv.px(hx, 58, rc("terracotta_ornament", 6 if hx % 2 == 0 else 4))
            cv.px(hx, 56, rc("english_ivy", 10 if (hx % 3 == 0) else 7))
            if hx % 4 == 1:
                cv.px(hx, 56, rc("lavender_bloom", 10))

    # Central Hanging Copper/Silver Mortar-&-Emerald-Vial Trade Emblem (cx=39.5, y=43..59, zero text!)
    cv.hline(34, 45, 44, rc("prussian_iron", 1))
    cv.px(35, 43, rc("tarnished_silver", 10))
    cv.px(44, 43, rc("tarnished_silver", 10))
    cv.vline(36, 45, 47, rc("tarnished_silver", 8))
    cv.vline(43, 45, 47, rc("tarnished_silver", 8))
    # Dark emerald-framed oval trade shield behind mortar & vial
    cv.disc(39.5, 52.5, 5.6, rc("british_racing_green", 0))
    cv.disc(39.5, 52.5, 4.7, rc("british_racing_green", 3))
    # Pestle diagonal shaft sticking out top-right of russet-copper mortar
    cv.line(39, 50, 42, 47, rc("tarnished_silver", 12))
    cv.px(43, 47, rc("coolwhite", 5))
    # Sculpted Burnished-Copper Mortar cup (x=36..41, y=51..56)
    cv.hline(36, 41, 51, rc("burnished_copper", 10))
    cv.rect(37, 52, 40, 54, rc("burnished_copper", 8))
    cv.px(37, 52, rc("burnished_copper", 11))
    cv.hline(37, 40, 55, rc("burnished_copper", 9))
    # Glowing Emerald Elixir Vial right beside mortar (x=41..43, y=50..55)
    cv.px(42, 50, rc("tarnished_silver", 11))
    cv.rect(41, 52, 43, 55, rc("alchem_emerald", 9))
    cv.px(41, 52, rc("alchem_emerald", 11))
    cv.px(42, 54, rc("aether_cyan", 10))

    # --- 3) British-Racing-Green Enameled Ground Storefront & Bay Windows (y=63..92) ---
    for y in range(63, 92):
        for x in range(6, 72):
            if x in (6, 71) or y == 91:
                c = rc("british_racing_green", 0)
            else:
                c = rc("british_racing_green", 5 if x < 42 else 3)
            cv.px(x, y, c)

    # Silver-Pewter & Emerald-Cabochon Storefront Frieze (y=63..66, zero letters!)
    cv.hline(6, 71, 63, rc("tarnished_silver", 11))
    cv.rect(7, 64, 70, 65, rc("british_racing_green", 2))
    cv.hline(6, 71, 66, rc("tarnished_silver", 8))
    for rx_f in range(10, 69, 6):
        cv.px(rx_f, 64, rc("tarnished_silver", 12))
        cv.px(rx_f + 1, 64, rc("alchem_emerald", 10 if rx_f % 12 == 10 else 8))
        cv.px(rx_f, 65, rc("verdigris_mint", 8))

    # Twin Projecting 3-Facet Bay Windows (left x=8..30, right x=49..70, y=67..91)
    for side_i, (bx0, bx1) in enumerate(((8, 30), (49, 70))):
        # 3/4 Sloped Verdigris-Mint & Racing-Green Copper Canopy (y=67..71)
        for y in range(67, 72):
            in_x = 71 - y
            for x in range(bx0 + in_x, bx1 - in_x + 1):
                if y == 71:
                    c = rc("tarnished_silver", 10)
                elif x in (bx0 + in_x, bx1 - in_x):
                    c = rc("british_racing_green", 0)
                elif (x - bx0) % 4 == 0:
                    c = rc("verdigris_mint", 9)
                else:
                    c = rc("verdigris_mint", 7 if x < (bx0 + bx1) // 2 else 5)
                cv.px(x, y, c)

        # 3-Facet Pewter & Racing-Green Bay Window Showcase (y=72..84)
        cv.rect(bx0, 72, bx1, 84, rc("british_racing_green", 0))
        cv.frame(bx0 + 1, 72, bx1 - 1, 84, rc("tarnished_silver", 9))
        cv.rect(bx0 + 2, 73, bx1 - 2, 83, rc("prussian_iron", 1))
        cv.hline(bx0 + 2, bx1 - 2, 78, rc("walnut_burl", 5))
        cv.hline(bx0 + 2, bx1 - 2, 82, rc("teak_varnish", 7))

        if side_i == 0:
            # Left Bay: Glowing Alchem-Emerald Retort, Voltaic-Violet Cylinder & Silver Scale
            cv.disc(bx0 + 7.0, 80.0, 2.5, rc("alchem_emerald", 8))
            cv.px(bx0 + 6, 79, rc("alchem_emerald", 11))
            cv.line(bx0 + 8, 78, bx0 + 11, 75, rc("alchem_emerald", 10))
            # Tall Voltaic-Violet elixir bottle (center-right)
            cv.rect(bx0 + 13, 75, bx0 + 15, 81, rc("voltaic_violet", 8))
            cv.vline(bx0 + 13, 75, 80, rc("voltaic_violet", 11))
            cv.px(bx0 + 14, 74, rc("tarnished_silver", 12))
            # Small Aether-Cyan vial on right facet
            cv.rect(bx0 + 17, 79, bx0 + 19, 81, rc("aether_cyan", 9))
            cv.px(bx0 + 18, 78, rc("aether_cyan", 11))
            # Top shelf petite sapphire & ruby vials
            cv.rect(bx0 + 6, 75, bx0 + 7, 77, rc("stained_sapphire", 10))
            cv.rect(bx0 + 17, 75, bx0 + 18, 77, rc("stained_ruby", 10))
        else:
            # Right Bay: Spherical Aether-Cyan Alembic, Stained-Ruby Decanter & Copper Flask
            cv.disc(bx0 + 7.5, 79.5, 2.6, rc("aether_cyan", 8))
            cv.px(bx0 + 6, 78, rc("aether_cyan", 11))
            cv.vline(bx0 + 7, 75, 77, rc("aether_cyan", 10))
            cv.px(bx0 + 7, 74, rc("tarnished_silver", 12))
            # Glowing Stained-Ruby bell decanter (center)
            cv.disc(bx0 + 13.0, 80.0, 2.3, rc("stained_ruby", 9))
            cv.px(bx0 + 12, 79, rc("stained_ruby", 12))
            cv.vline(bx0 + 13, 76, 78, rc("stained_ruby", 11))
            cv.px(bx0 + 13, 75, rc("tarnished_silver", 12))
            # Alchem-Emerald & Voltaic-Violet flasks on right facet
            cv.rect(bx0 + 16, 79, bx0 + 18, 81, rc("alchem_emerald", 9))
            cv.px(bx0 + 16, 79, rc("alchem_emerald", 11))
            cv.rect(bx0 + 16, 75, bx0 + 17, 77, rc("voltaic_violet", 10))

        # 3-Facet vertical silver-pewter bay mullions + diagonal glass glint
        cv.vline(bx0 + 4, 72, 84, rc("pewter_zinc", 7))
        cv.vline(bx1 - 4, 72, 84, rc("pewter_zinc", 7))
        cv.line(bx0 + 2, 76, bx0 + 5, 73, rc("aether_cyan", 11))
        cv.px(bx0 + 3, 74, rc("coolwhite", 5))

        # Paneled Racing-Green & Silver-Pewter Dado Wainscoting below bay (y=85..91)
        cv.rect(bx0, 85, bx1, 91, rc("british_racing_green", 3))
        cv.frame(bx0, 85, bx1, 91, rc("british_racing_green", 0))
        cv.frame(bx0 + 2, 86, bx1 - 2, 90, rc("pewter_zinc", 7))
        for gx in range(bx0 + 4, bx1 - 3, 3):
            cv.px(gx, 88, rc("verdigris_mint", 9))

    # Central Apothecary Entrance on dx=2 (x=32..47, y=67..92)
    cv.rect(32, 67, 47, 91, rc("british_racing_green", 1))
    cv.frame(32, 67, 47, 91, rc("tarnished_silver", 9))
    # Leaded Alchem-Emerald & Stained-Sapphire fanlight transom (y=68..72)
    for y in range(68, 73):
        for x in range(34, 46):
            if x in (39, 40):
                c = rc("walnut_burl", 1)
            elif (x + y) % 3 == 0:
                c = rc("alchem_emerald", 10)
            else:
                c = rc("stained_sapphire", 9)
            cv.px(x, y, c)
    cv.hline(33, 46, 73, rc("tarnished_silver", 10))

    # Carved Walnut-Burl & Racing-Green Apothecary Door (x=34..45, y=74..90)
    for y in range(74, 91):
        for x in range(34, 46):
            if x in (34, 45) or y == 90:
                c = rc("walnut_burl", 0)
            elif y >= 89:
                c = rc("tarnished_silver", 8)
            else:
                c = rc("walnut_burl", 6 if x < 40 else 4)
            cv.px(x, y, c)
    # Beveled emerald-glass oval door pane + silver handle
    cv.rect(37, 76, 42, 82, rc("tarnished_silver", 9))
    cv.rect(38, 77, 41, 81, rc("alchem_emerald", 8))
    cv.px(38, 77, rc("aether_cyan", 11))
    cv.frame(36, 84, 43, 87, rc("walnut_burl", 2))
    cv.rect(43, 82, 44, 83, rc("tarnished_silver", 12))

    # Flanking cool Aether-Cyan apothecary globe lanterns
    draw_wall_lantern(cv, 31, 72, "aether_cyan")
    draw_wall_lantern(cv, 48, 72, "aether_cyan")

    # Granite-Blue & Portland-Ivory plinth + centered stone doorstep spanning dx=2 (x=32..47)
    cv.hline(6, 71, 91, rc("granite_blue", 5))
    cv.rect(32, 91, 47, 93, rc("portland_ivory", 9))
    cv.hline(33, 46, 91, rc("portland_ivory", 11))
    cv.hline(32, 47, 93, rc("granite_blue", 2))

    return cv


# ---------------------------------------------------------------------------
# 2) sp-ogv2-v3-bld-crimson-tavern.png (96x96, 6x6, double door dx=2..3 = x=32..63)
# ---------------------------------------------------------------------------


def make_crimson_tavern() -> Canvas:
    cv = Canvas(96, 96)

    # Warm cobblestone contact shadow (double door on dx=2..3 = x=32..63)
    draw_contact_shadow(cv, 6, 92, 89, right_ext=3, y_top_right=40, warm=True)

    # Twin warm coal-steam puffs rising from terracotta chimney pots
    draw_steam_plume(cv, [(16, 6, 2), (20, 4, 3), (24, 3, 2)], tint="coal")
    draw_steam_plume(cv, [(79, 6, 2), (83, 4, 3), (88, 3, 2)], tint="coal")

    # --- 1) Twin Chimney-Terracotta Stacks + Tapered 3/4 Plum-Slate Roof (y=7..40) ---
    # Left & Right Oxblood-Brick Chimney Stacks with Twin Terracotta Pots (x=11..20, x=75..84)
    for cx0 in (11, 75):
        draw_masonry_wall(cv, cx0, 13, cx0 + 9, 25, "oxblood_brick", "portland_ivory", course_h=3, block_w=5, seed=29)
        cv.hline(cx0 - 1, cx0 + 10, 13, rc("lavender_ashlar", 10))
        cv.hline(cx0 - 1, cx0 + 10, 14, rc("lavender_ashlar", 6))
        # Twin octagonal chimney_terracotta pots
        for px0 in (cx0 + 1, cx0 + 6):
            for y in range(8, 13):
                cv.px(px0, y, rc("chimney_terracotta", 10))
                cv.px(px0 + 1, y, rc("chimney_terracotta", 7))
                cv.px(px0 + 2, y, rc("chimney_terracotta", 3))
            cv.hline(px0, px0 + 2, 7, rc("chimney_terracotta", 11))

    # Silver-Pewter & Plum-Slate ridge cresting (x=21..74, y=11..14)
    cv.hline(20, 75, 14, rc("plum_slate", 1))
    cv.hline(20, 75, 15, rc("tarnished_silver", 9))
    for rx_c in range(22, 74, 4):
        cv.vline(rx_c, 12, 14, rc("plum_slate", 3))
        cv.px(rx_c, 11, rc("tarnished_silver", 12))

    # Steep 3/4 Tapered Plum-Slate Pitched Roof (x=14..81 -> 5..90, y=16..37)
    draw_tapered_shingle_roof(cv, 14, 81, 5, 90, 16, 37, "plum_slate", style="slate", seed=211)
    # Cool Lavender-Ashlar coped gable parapets on left & right roof slopes
    for dy in range(22):
        t = dy / 21.0
        xl = int(round(14 - t * 9))
        xr = int(round(81 + t * 9))
        y = 16 + dy
        cv.px(xl, y, rc("lavender_ashlar", 0))
        cv.px(xl + 1, y, rc("lavender_ashlar", 10))
        cv.px(xl + 2, y, rc("lavender_ashlar", 7))
        cv.px(xr, y, rc("lavender_ashlar", 0))
        cv.px(xr - 1, y, rc("lavender_ashlar", 5))
        cv.px(xr - 2, y, rc("lavender_ashlar", 8))

    # Subtle heather_moss weathering tufts near lower slate eaves
    for mx, my in ((18, 35), (19, 36), (31, 36), (65, 35), (78, 36), (79, 36)):
        cv.px(mx, my, rc("heather_moss", 8))

    # Flanking Petite Plum-Slate Hooded Dormers (left x=19..28, right x=67..76, y=23..34)
    for dx0 in (19, 67):
        cv.hline(dx0 + 2, dx0 + 7, 23, rc("burnished_copper", 9))
        cv.hline(dx0 + 1, dx0 + 8, 24, rc("burnished_copper", 6))
        cv.rect(dx0 + 1, 25, dx0 + 8, 34, rc("walnut_burl", 1))
        cv.frame(dx0 + 2, 26, dx0 + 7, 33, rc("portland_ivory", 10))
        for y in range(27, 33):
            for x in range(dx0 + 3, dx0 + 7):
                if x == dx0 + 4 or y == 30:
                    c = rc("walnut_burl", 2)
                elif (x + y) % 4 == 0 and y < 30:
                    c = rc("aether_cyan", 10)
                else:
                    c = rc("stained_sapphire", 8 if y < 30 else 6)
                cv.px(x, y, c)
        cv.hline(dx0, dx0 + 9, 34, rc("lavender_ashlar", 9))

    # Central Steep Victorian Gable Dormer (x=36..59, y=14..36)
    for y in range(15, 25):
        half = int(round(2 + (y - 15) * 1.0))
        xl, xr = 47 - half, 48 + half
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                c = rc("lavender_ashlar", 1)
            elif x in (xl + 1, xr - 1):
                c = rc("lavender_ashlar", 10 if x < 48 else 7)
            else:
                c = rc("oxblood_brick", 7 if x < 48 else 5)
            cv.px(x, y, c)
    cv.vline(47, 11, 14, rc("tarnished_silver", 12))
    cv.vline(48, 12, 14, rc("tarnished_silver", 8))
    cv.rect(38, 25, 57, 36, rc("oxblood_brick", 4))
    cv.frame(38, 25, 57, 36, rc("lavender_ashlar", 9))
    cv.frame(41, 26, 54, 35, rc("walnut_burl", 1))
    for y in range(27, 35):
        for x in range(42, 54):
            if x in (45, 49) or y == 30:
                c = rc("walnut_burl", 2)
            elif y < 30:
                c = rc("stained_ruby", 10 if (x + y) % 2 == 0 else 8)
            else:
                c = rc("aether_cyan", 10) if (x + y) % 4 == 0 else rc("stained_sapphire", 8 if (x + y) % 2 == 0 else 6)
            cv.px(x, y, c)

    # Carved Dove-Grey / Lavender-Ashlar & Oxblood Dentil Cornice (y=38..40)
    cv.hline(5, 90, 38, rc("portland_ivory", 10))
    for x in range(6, 90):
        cv.px(x, 39, rc("lavender_ashlar", 8 if x % 3 != 0 else 4))
    cv.hline(6, 89, 40, rc("oxblood_brick", 0))

    # --- 2) Dove-Grey / Lavender-Ashlar Plaster Upper Story + Oxblood-Brick Quoins (y=41..61, x=6..89) ---
    draw_masonry_wall(cv, 6, 41, 89, 61, "lavender_ashlar", "soot_mortar", course_h=4, block_w=7, seed=73)

    # Alternating Long-and-Short Dressed Oxblood-Brick & Stone Corner Quoins
    for ry in range(0, 20, 4):
        y0_q = 41 + ry
        long_q = (ry // 4) % 2 == 0
        qw = 5 if long_q else 3
        cv.rect(7, y0_q, 7 + qw, min(60, y0_q + 2), rc("oxblood_brick", 7))
        cv.hline(7, 7 + qw, y0_q, rc("oxblood_brick", 9))
        cv.rect(88 - qw, y0_q, 88, min(60, y0_q + 2), rc("oxblood_brick", 5))
        cv.hline(88 - qw, 88, y0_q, rc("oxblood_brick", 7))

    # Twin Upper Arched Stained-Glass Pub Sash Windows (left x=15..31, right x=64..80, y=44..57)
    for wx0, wx1 in ((15, 31), (64, 80)):
        # Dove-grey stone flat-arched lintel + central keystone
        cv.rect(wx0 - 1, 43, wx1 + 1, 44, rc("stone", 5))
        cv.rect((wx0 + wx1) // 2 - 1, 42, (wx0 + wx1) // 2 + 1, 44, rc("portland_ivory", 11))
        cv.rect(wx0, 45, wx1, 57, rc("walnut_burl", 0))
        cv.frame(wx0 + 1, 45, wx1 - 1, 56, rc("portland_ivory", 10))
        for y in range(46, 56):
            for x in range(wx0 + 2, wx1 - 1):
                if (x - wx0) % 5 == 0 or y == 50:
                    c = rc("walnut_burl", 2)
                elif y < 50:
                    c = rc("stained_ruby", 10) if (x + y) % 3 == 0 else rc("stained_sapphire", 9)
                elif (x + y) % 5 == 0:
                    c = rc("coolwhite", 5) if y == 51 else rc("aether_cyan", 10)
                else:
                    c = rc("prussian_iron", 6 if (x + y) % 2 == 0 else 4)
                cv.px(x, y, c)
        cv.hline(wx0 - 1, wx1 + 1, 57, rc("portland_ivory", 10))
        # Lush ivy & crimson geranium window-box
        for fx in range(wx0 + 1, wx1):
            cv.px(fx, 58, rc("walnut_burl", 3))
            cv.px(fx, 56, rc("english_ivy", 9 if fx % 2 == 0 else 6))
            if fx % 3 == 1:
                cv.px(fx, 56, rc("crimson_enamel", 10))

    # Central Heraldic Copper/Silver-Griffin & Tankard Relief Plaque (x=38..57, y=43..58, zero letters!)
    cv.rect(38, 43, 57, 58, rc("stone", 2))
    cv.frame(38, 43, 57, 58, rc("portland_ivory", 10))
    cv.rect(40, 45, 55, 56, rc("burgundy_velvet", 2))
    cv.frame(40, 45, 55, 56, rc("tarnished_silver", 9))
    # Sculpted Rampant Russet-Copper & Silver Griffin silhouette (facing left, wings raised, x=42..53, y=46..55)
    cv.line(48, 51, 53, 47, rc("tarnished_silver", 12))  # upper feathered wing
    cv.line(49, 52, 53, 49, rc("burnished_copper", 10))  # secondary wing feathers
    cv.line(49, 53, 52, 51, rc("burnished_copper", 8))
    cv.rect(45, 49, 49, 53, rc("burnished_copper", 9))   # lion/eagle torso
    cv.rect(44, 47, 46, 49, rc("burnished_copper", 11))  # eagle head & crest
    cv.px(43, 48, rc("tarnished_silver", 13))            # hooked silver beak
    cv.px(45, 47, rc("stained_ruby", 11))                # ruby eye
    cv.line(45, 53, 43, 55, rc("burnished_copper", 8))   # front talon
    cv.line(49, 53, 51, 55, rc("burnished_copper", 7))   # hind leg
    cv.px(52, 54, rc("burnished_copper", 10))            # tufted tail

    # Projecting Wrought-Iron & Pewter Foaming-Tankard Bracket Sign on right corner (x=89..95, y=45..57)
    cv.hline(88, 94, 46, rc("prussian_iron", 1))
    cv.px(94, 45, rc("tarnished_silver", 11))
    cv.px(91, 47, rc("prussian_iron", 4))
    cv.px(93, 47, rc("prussian_iron", 4))
    # Foaming pewter/copper ale tankard hanging at x=90..94, y=48..55
    cv.hline(90, 93, 48, rc("white", 6))
    cv.hline(90, 94, 49, rc("coolwhite", 4))
    cv.rect(90, 50, 93, 55, rc("pewter_zinc", 9))
    cv.vline(90, 50, 55, rc("tarnished_silver", 12))
    cv.hline(90, 93, 55, rc("burnished_copper", 7))
    cv.vline(94, 51, 54, rc("pewter_zinc", 6))           # tankard handle

    # --- 3) Oxblood-Brick & Burgundy-Velvet Pub Front + Crimson/Coolwhite Awning + Double Doors (y=62..92) ---
    for y in range(62, 92):
        for x in range(6, 90):
            if x in (6, 89) or y == 91:
                c = rc("walnut_burl", 0)
            elif x < 10 or x > 85:
                c = rc("oxblood_brick", 6 if x < 48 else 4)
            else:
                c = rc("burgundy_velvet", 4 if x < 48 else 3)
            cv.px(x, y, c)

    # Royal Burgundy-Velvet & Pewter-Copper Pub Fascia (y=62..66, embossed hop & cask frieze, zero text!)
    cv.hline(6, 89, 62, rc("tarnished_silver", 11))
    cv.rect(7, 63, 88, 65, rc("oxblood_brick", 3))
    cv.hline(6, 89, 66, rc("burnished_copper", 8))
    for bx_f in range(11, 86, 7):
        cv.rect(bx_f, 63, bx_f + 2, 65, rc("burnished_copper", 9))
        cv.px(bx_f + 1, 64, rc("stained_ruby", 11))
        if bx_f + 4 <= 86:
            cv.px(bx_f + 4, 64, rc("english_ivy", 10))

    # Twin Projecting 3-Facet Pub Bay Windows + Scalloped Crimson/Coolwhite Canopies
    for side_i, (bx0, bx1) in enumerate(((8, 30), (65, 87))):
        # Scalloped Crimson-Enamel & Coolwhite Striped Canopy (y=67..72)
        for y in range(67, 73):
            in_x = max(0, 71 - y)
            for x in range(bx0 + in_x, bx1 - in_x + 1):
                stripe = ((x - bx0) // 3) % 2 == 0
                if y == 72:
                    # Scalloped valance with silver beads
                    c = rc("tarnished_silver", 11) if (x - bx0) % 3 == 1 else (
                        rc("crimson_enamel", 6) if stripe else rc("coolwhite", 4)
                    )
                elif x in (bx0 + in_x, bx1 - in_x):
                    c = rc("crimson_enamel", 1)
                else:
                    c = rc("crimson_enamel", 8 if y < 70 else 6) if stripe else rc("coolwhite", 5 if y < 70 else 3)
                cv.px(x, y, c)

        # 3-Facet Stained-Glass & Copper-Taproom Bay Window (y=73..84)
        cv.rect(bx0, 73, bx1, 84, rc("walnut_burl", 0))
        cv.frame(bx0 + 1, 73, bx1 - 1, 84, rc("tarnished_silver", 9))
        # Upper stained-glass diamond transom (y=74..76)
        for y in range(74, 77):
            for x in range(bx0 + 2, bx1 - 1):
                c = rc("stained_ruby", 10) if (x + y) % 3 == 0 else rc("stained_sapphire", 9)
                cv.px(x, y, c)
        cv.hline(bx0 + 2, bx1 - 2, 77, rc("walnut_burl", 2))
        # Cool shadowed taproom interior counter (y=78..83)
        cv.rect(bx0 + 2, 78, bx1 - 2, 83, rc("prussian_iron", 1))
        cv.hline(bx0 + 2, bx1 - 2, 82, rc("walnut_burl", 7))

        if side_i == 0:
            # Left Bay: Gleaming Triple Burnished-Copper Ale Taps & Foaming Pewter Pint Mugs
            for tx in (bx0 + 7, bx0 + 11, bx0 + 15):
                cv.vline(tx, 79, 81, rc("burnished_copper", 9))
                cv.px(tx, 78, rc("tarnished_silver", 12))
                cv.px(tx + 1, 80, rc("burnished_copper", 6))
            # Foaming ruby-stout pint glass on right of bar
            cv.rect(bx0 + 17, 80, bx0 + 18, 81, rc("stained_ruby", 9))
            cv.hline(bx0 + 17, bx0 + 18, 79, rc("coolwhite", 5))
        else:
            # Right Bay: Horizontal Oak Ale Cask with Iron Hoops + Twin Copper Taps
            cv.rect(bx0 + 6, 79, bx0 + 12, 81, rc("teak_varnish", 7))
            cv.vline(bx0 + 7, 79, 81, rc("tarnished_silver", 10))
            cv.vline(bx0 + 11, 79, 81, rc("tarnished_silver", 10))
            for tx in (bx0 + 15, bx0 + 18):
                cv.vline(tx, 79, 81, rc("burnished_copper", 9))
                cv.px(tx, 78, rc("tarnished_silver", 12))

        # 3-Facet vertical pewter mullions + diagonal glass glint
        cv.vline(bx0 + 4, 73, 84, rc("pewter_zinc", 7))
        cv.vline(bx1 - 4, 73, 84, rc("pewter_zinc", 7))
        cv.line(bx0 + 2, 80, bx0 + 5, 78, rc("coolwhite", 5))

        # Carved Burgundy-Velvet & Walnut Wainscoting below bay (y=85..91)
        cv.rect(bx0, 85, bx1, 91, rc("burgundy_velvet", 3))
        cv.frame(bx0, 85, bx1, 91, rc("walnut_burl", 0))
        cv.frame(bx0 + 2, 86, bx1 - 2, 90, rc("pewter_zinc", 7))
        for gx in range(bx0 + 4, bx1 - 3, 3):
            cv.px(gx, 88, rc("burnished_copper", 9))

    # Grand Double Pub Portal on dx=2..3 (x=32..63, y=67..92)
    cv.rect(32, 67, 63, 91, rc("walnut_burl", 1))
    cv.frame(32, 67, 63, 91, rc("lavender_ashlar", 9))
    cv.frame(33, 68, 62, 90, rc("tarnished_silver", 9))

    # Arched Stained-Ruby & Stained-Sapphire Leaded Fanlight (x=35..60, y=69..73)
    for y in range(69, 74):
        for x in range(35, 61):
            if x in (43, 47, 48, 52):
                c = rc("walnut_burl", 2)
            elif (x + y) % 3 == 0:
                c = rc("stained_ruby", 11)
            else:
                c = rc("stained_sapphire", 9)
            cv.px(x, y, c)
    cv.hline(34, 61, 74, rc("tarnished_silver", 10))

    # Twin Carved Walnut-Burl Double Doors with Cool Etched Sapphire Glass (left x=35..47, right x=48..60)
    for lx0, lx1 in ((35, 47), (48, 60)):
        for y in range(75, 91):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y == 90:
                    c = rc("walnut_burl", 0)
                elif y >= 89:
                    c = rc("tarnished_silver", 9)
                else:
                    c = rc("walnut_burl", 6 if x < (lx0 + lx1) // 2 else 4)
                cv.px(x, y, c)
        # Cool etched stained_sapphire glass upper door light + lower carved panel
        cv.frame(lx0 + 2, 76, lx1 - 2, 82, rc("portland_ivory", 10))
        cv.rect(lx0 + 3, 77, lx1 - 3, 81, rc("stained_sapphire", 8))
        cv.line(lx0 + 3, 79, lx0 + 5, 77, rc("aether_cyan", 11))
        cv.px(lx0 + 3, 77, rc("coolwhite", 5))
        cv.frame(lx0 + 2, 84, lx1 - 2, 87, rc("walnut_burl", 2))
    # Twin central silver-pewter push-plates
    cv.vline(46, 81, 84, rc("tarnished_silver", 12))
    cv.vline(49, 81, 84, rc("tarnished_silver", 12))

    # Twin cool Aether-Cyan lanterns flanking portal
    draw_wall_lantern(cv, 31, 73, "aether_cyan")
    draw_wall_lantern(cv, 64, 73, "aether_cyan")

    # Dove-Grey Stone & Lavender-Ashlar plinth + broad pub doorstep spanning dx=2..3 (x=32..63)
    cv.hline(6, 89, 91, rc("stone", 4))
    cv.rect(32, 91, 63, 93, rc("lavender_ashlar", 9))
    cv.hline(33, 62, 91, rc("portland_ivory", 11))
    cv.hline(32, 63, 93, rc("lavender_ashlar", 2))

    return cv


# ---------------------------------------------------------------------------
# 3) sp-ogv2-v3-bld-cobalt-telegraph.png (80x112, 5x7, door on dx=2 = x=32..47)
# ---------------------------------------------------------------------------


def make_cobalt_telegraph() -> Canvas:
    cv = Canvas(80, 112)

    # Soft bottom & right contact shadow (dx=2 = x=32..47, height=112)
    draw_contact_shadow(cv, 6, 108, 72, right_ext=3, y_top_right=51, warm=False)

    # --- 1) Porcelain-Insulator Telegraph Mast & Sparking Aether-Cyan Voltaic Coil (y=1..19) ---
    # Central silver-steel & gunmetal lattice mast (x=38..41, y=2..19)
    cv.vline(39, 1, 19, rc("tarnished_silver", 12))
    cv.vline(40, 2, 19, rc("prussian_iron", 3))
    cv.px(39, 1, rc("aether_cyan", 11))
    cv.px(40, 1, rc("coolwhite", 5))
    # Upper & lower cross-arms with crisp Portland-Ivory porcelain bell insulators
    for cy_arm, ax0, ax1 in ((6, 23, 56), (12, 27, 52)):
        cv.hline(ax0, ax1, cy_arm, rc("prussian_iron", 2))
        cv.hline(ax0 + 1, ax1 - 1, cy_arm - 1, rc("tarnished_silver", 9))
        for ix in (ax0 + 1, ax0 + 6, ax1 - 6, ax1 - 1):
            cv.rect(ix, cy_arm - 3, ix + 1, cy_arm - 2, rc("portland_ivory", 11))
            cv.px(ix + 1, cy_arm - 2, rc("cobalt_enamel", 7))

    # Central Voltaic Toroid Coil & Crackling Aether-Cyan Arc Sparks (y=7..16)
    cv.hline(36, 43, 9, rc("burnished_copper", 9))
    cv.hline(36, 43, 14, rc("burnished_copper", 8))
    # Jagged cyan & violet lightning arcs jumping from mast to insulators
    for sx, sy, c_arc in (
        (34, 8, rc("aether_cyan", 11)),
        (35, 9, rc("aether_cyan", 9)),
        (32, 7, rc("voltaic_violet", 10)),
        (44, 9, rc("aether_cyan", 11)),
        (45, 8, rc("aether_cyan", 9)),
        (47, 7, rc("voltaic_violet", 10)),
        (37, 4, rc("aether_cyan", 10)),
        (42, 4, rc("aether_cyan", 11)),
    ):
        cv.px(sx, sy, c_arc)

    # --- 2) Domed Burnished-Copper & Verdigris Cupola + Tapered Mansard Roof (y=18..52) ---
    # Tapered 3/4 Welsh-Blue-Slate & Verdigris Mansard flanking the dome (x=13..66 -> 5..74, y=33..49)
    draw_tapered_shingle_roof(cv, 13, 66, 5, 74, 33, 49, "welsh_blue_slate", style="fishscale", seed=313)
    for dy in range(17):
        t = dy / 16.0
        xl = int(round(13 - t * 8))
        xr = int(round(66 + t * 8))
        y = 33 + dy
        cv.px(xl, y, rc("verdigris_mint", 0))
        cv.px(xl + 1, y, rc("verdigris_mint", 8))
        cv.px(xr, y, rc("verdigris_mint", 0))
        cv.px(xr - 1, y, rc("verdigris_mint", 5))

    # Flanking Copper-Hooded Mansard Dormers (left x=11..19, right x=60..68, y=37..47)
    for dx0 in (11, 60):
        cv.hline(dx0 + 2, dx0 + 6, 37, rc("verdigris_mint", 9))
        cv.hline(dx0 + 1, dx0 + 7, 38, rc("burnished_copper", 7))
        cv.rect(dx0 + 1, 39, dx0 + 7, 47, rc("portland_ivory", 8))
        cv.rect(dx0 + 2, 40, dx0 + 6, 46, rc("aether_cyan", 8))
        cv.vline(dx0 + 4, 40, 46, rc("cobalt_enamel", 2))
        cv.px(dx0 + 2, 40, rc("aether_cyan", 11))

    # Central Domed Burnished-Copper & Verdigris-Mint Cupola (x=25..54, y=18..36)
    cv.rect(28, 18, 51, 20, rc("tarnished_silver", 10))
    cv.frame(28, 18, 51, 20, rc("burnished_copper", 2))
    for y in range(20, 33):
        t = (y - 20) / 12.0
        half = int(round(9 + math.sin(t * math.pi * 0.52) * 5.5))
        xl, xr = 39 - half, 40 + half
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            rib = (x - 39) % 5 == 0
            if x in (xl, xr) or y == 20:
                c = rc("burnished_copper", 0)
            elif rib:
                c = rc("verdigris_mint", 9 if rel < 0.5 else 6)
            elif y >= 30 and (x + y) % 3 == 0:
                c = rc("verdigris_mint", 7)
            else:
                idx = 10 if rel < 0.28 else (8 if rel < 0.58 else (5 if rel < 0.82 else 3))
                c = rc("burnished_copper", idx)
            cv.px(x, y, c)
    # Glowing Aether-Cyan Oculus Porthole in center of copper dome (cx=39.5, cy=26.5)
    cv.disc(39.5, 26.5, 3.3, rc("tarnished_silver", 10))
    cv.disc(39.5, 26.5, 2.1, rc("aether_cyan", 9))
    cv.px(39, 26, rc("aether_cyan", 11))

    # Classical Portland-Ivory & Cobalt-Enamel Cupola Drum Balustrade (x=24..55, y=33..37)
    cv.rect(24, 33, 55, 37, rc("portland_ivory", 9))
    cv.frame(24, 33, 55, 37, rc("portland_ivory", 1))
    for bx_d in range(26, 54, 3):
        cv.rect(bx_d, 34, bx_d + 1, 36, rc("cobalt_enamel", 6))

    # Crisp Classical Portland-Ivory & Pewter Modillion Cornice (y=49..52)
    cv.hline(5, 74, 49, rc("portland_ivory", 11))
    for x in range(5, 75):
        cv.px(x, 50, rc("portland_ivory", 9 if x % 3 != 0 else 5))
    cv.hline(6, 73, 51, rc("pewter_zinc", 9))
    cv.hline(6, 73, 52, rc("portland_ivory", 1))

    # --- 3) Portland-Ivory Ashlar + Cobalt-Enamel & Pewter Spandrel Upper Story (y=53..79) ---
    draw_masonry_wall(cv, 7, 53, 72, 79, "portland_ivory", "soot_mortar", course_h=4, block_w=8, seed=91)

    # Fluted Portland-Ivory Classical Pilasters with Silver-Pewter Capitals
    for px0 in (8, 30, 47, 68):
        cv.rect(px0, 54, px0 + 2, 78, rc("portland_ivory", 10 if px0 < 45 else 8))
        cv.vline(px0 + 1, 55, 77, rc("portland_ivory", 6))
        cv.hline(px0 - 1, px0 + 3, 54, rc("tarnished_silver", 11))
        cv.hline(px0, px0 + 2, 78, rc("tarnished_silver", 9))

    # Cobalt-Enamel & Silver-Pewter Spandrel Panels above & below arched windows
    for sx0, sx1 in ((12, 28), (34, 45), (51, 66)):
        cv.rect(sx0, 54, sx1, 56, rc("cobalt_enamel", 5))
        cv.frame(sx0, 54, sx1, 56, rc("pewter_zinc", 8))
        cv.px((sx0 + sx1) // 2, 55, rc("tarnished_silver", 12))
        cv.rect(sx0, 75, sx1, 78, rc("cobalt_enamel", 4))
        cv.frame(sx0, 75, sx1, 78, rc("pewter_zinc", 8))
        for rx_s in range(sx0 + 2, sx1 - 1, 3):
            cv.px(rx_s, 76, rc("tarnished_silver", 11))

    # Three Arched Classical Upper Exchange Windows (left x=12..28, mid x=34..45, right x=51..66, y=58..73)
    for wx0, wx1 in ((12, 28), (34, 45), (51, 66)):
        mid_x = (wx0 + wx1) // 2
        # Semicircular arched stone head + silver keystone
        cv.hline(wx0 + 2, wx1 - 2, 57, rc("portland_ivory", 11))
        cv.px(mid_x, 57, rc("tarnished_silver", 12))
        cv.rect(wx0, 58, wx1, 73, rc("cobalt_enamel", 1))
        cv.frame(wx0 + 1, 58, wx1 - 1, 73, rc("portland_ivory", 10))
        for y in range(59, 73):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid_x or y == 65:
                    c = rc("prussian_iron", 3)
                elif y < 65:
                    c = rc("aether_cyan", 9 if (x + y) % 3 == 0 else 7)
                else:
                    c = rc("stained_sapphire", 7) if (x + y) % 4 != 0 else rc("welsh_blue_slate", 9)
                cv.px(x, y, c)
        cv.px(wx0 + 2, 59, rc("coolwhite", 5))
        cv.px(wx0 + 3, 60, rc("aether_cyan", 11))
        cv.hline(wx0 - 1, wx1 + 1, 74, rc("portland_ivory", 11))

    # Twin Burnished-Copper Pneumatic Dispatch Tubes running down right facade (x=70..73)
    draw_pipe_v(cv, 70, 52, 106, w=3, ramp="burnished_copper", flange_step=11)

    # --- 4) Cobalt-Enamel Ground Exchange, Lightning-Gear Emblem & Pneumatic Bays (y=80..108) ---
    for y in range(80, 108):
        for x in range(6, 72):
            if x in (6, 71) or y == 107:
                c = rc("cobalt_enamel", 0)
            else:
                c = rc("cobalt_enamel", 5 if x < 42 else 4)
            cv.px(x, y, c)

    # Silver-Pewter & Cobalt-Enamel Imperial Frieze + Central Lightning-Gear Medallion (zero text!)
    cv.hline(6, 71, 80, rc("tarnished_silver", 11))
    cv.rect(7, 81, 70, 82, rc("cobalt_enamel", 2))
    cv.hline(6, 71, 83, rc("pewter_zinc", 8))
    for fx_e in range(10, 68, 5):
        if not (34 <= fx_e <= 45):
            cv.px(fx_e, 81, rc("tarnished_silver", 12))
            cv.px(fx_e + 1, 82, rc("aether_cyan", 9))

    # Central Projecting Silver/Copper Telegraph Lightning-Gear Crest (cx=39.5, y=76..85)
    cv.disc(39.5, 80.5, 5.2, rc("cobalt_enamel", 0))
    cv.disc(39.5, 80.5, 4.3, rc("cobalt_enamel", 3))
    draw_brass_gear(cv, 39.5, 80.5, r_out=4.0, r_rim=2.9, teeth=8, phase=0.4, ramp="tarnished_silver")
    # Crisp cyan lightning bolt diagonal through the silver gear hub
    cv.line(41, 78, 38, 81, rc("aether_cyan", 11))
    cv.line(39, 81, 41, 81, rc("aether_cyan", 11))
    cv.line(40, 81, 38, 83, rc("aether_cyan", 10))

    # Twin Projecting 3-Facet Pneumatic-Dispatch Bay Windows (left x=8..30, right x=49..70, y=84..107)
    for side_i, (bx0, bx1) in enumerate(((8, 30), (49, 70))):
        # 3/4 Sloped Burnished-Copper & Verdigris Canopy (y=84..88)
        for y in range(84, 89):
            in_x = 88 - y
            for x in range(bx0 + in_x, bx1 - in_x + 1):
                if y == 88:
                    c = rc("tarnished_silver", 10)
                elif x in (bx0 + in_x, bx1 - in_x):
                    c = rc("burnished_copper", 0)
                elif (x - bx0) % 5 == 0:
                    c = rc("verdigris_mint", 8)
                else:
                    c = rc("burnished_copper", 8 if x < (bx0 + bx1) // 2 else 6)
                cv.px(x, y, c)

        # 3-Facet Silver-Pewter & Cobalt Showcase Window (y=89..101)
        cv.rect(bx0, 89, bx1, 101, rc("cobalt_enamel", 0))
        cv.frame(bx0 + 1, 89, bx1 - 1, 101, rc("tarnished_silver", 9))
        cv.rect(bx0 + 2, 90, bx1 - 2, 100, rc("prussian_iron", 1))
        cv.hline(bx0 + 2, bx1 - 2, 99, rc("walnut_burl", 6))

        if side_i == 0:
            # Left Bay: Vertical Copper & Pewter Pneumatic Dispatch Tubes with Glowing Cyan Capsules
            for tx_p, r_p in ((bx0 + 6, "burnished_copper"), (bx0 + 11, "tarnished_silver"), (bx0 + 16, "burnished_copper")):
                cv.vline(tx_p, 90, 99, rc(r_p, 9))
                cv.vline(tx_p + 1, 90, 99, rc(r_p, 5))
                # Glowing glass inspection chamber mid-tube
                cv.rect(tx_p, 93, tx_p + 1, 96, rc("aether_cyan", 10))
                cv.px(tx_p, 94, rc("white", 6))
                cv.hline(tx_p - 1, tx_p + 2, 92, rc("tarnished_silver", 11))
                cv.hline(tx_p - 1, tx_p + 2, 97, rc("tarnished_silver", 11))
        else:
            # Right Bay: Glass-Domed Copper Telegraph Ticker + Voltaic Vacuum Valves
            cv.rect(bx0 + 6, 96, bx0 + 12, 98, rc("walnut_burl", 5))
            cv.rect(bx0 + 7, 92, bx0 + 11, 95, rc("aether_cyan", 6))
            cv.px(bx0 + 7, 92, rc("aether_cyan", 11))
            cv.rect(bx0 + 8, 93, bx0 + 10, 95, rc("burnished_copper", 9))
            # Glowing Voltaic-Violet & Aether-Cyan vacuum tubes on right
            cv.rect(bx0 + 15, 93, bx0 + 16, 98, rc("voltaic_violet", 10))
            cv.px(bx0 + 15, 93, rc("voltaic_violet", 11))
            cv.rect(bx0 + 18, 94, bx0 + 19, 98, rc("aether_cyan", 10))

        # 3-Facet vertical pewter mullions + diagonal glass glint
        cv.vline(bx0 + 4, 89, 101, rc("pewter_zinc", 7))
        cv.vline(bx1 - 4, 89, 101, rc("pewter_zinc", 7))
        cv.line(bx0 + 2, 93, bx0 + 5, 90, rc("aether_cyan", 11))

        # Portland-Ivory & Cobalt Dado with Pewter Dispatch Slot (y=102..107)
        cv.rect(bx0, 102, bx1, 107, rc("portland_ivory", 9))
        cv.frame(bx0, 102, bx1, 107, rc("cobalt_enamel", 0))
        cv.rect(bx0 + 4, 104, bx1 - 4, 105, rc("tarnished_silver", 10))
        cv.hline(bx0 + 6, bx1 - 6, 104, rc("cobalt_enamel", 1))

    # Central Imperial Exchange Door on dx=2 (x=32..47, y=85..108)
    cv.rect(32, 85, 47, 107, rc("portland_ivory", 8))
    cv.frame(32, 85, 47, 107, rc("tarnished_silver", 9))
    for y in range(86, 90):
        for x in range(34, 46):
            c = rc("prussian_iron", 3) if x in (39, 40) else rc("aether_cyan", 10 if (x + y) % 2 == 0 else 8)
            cv.px(x, y, c)
    cv.hline(33, 46, 90, rc("tarnished_silver", 11))

    # Glazed Walnut & Cobalt Exchange Door Leaf (x=34..45, y=91..106)
    for y in range(91, 107):
        for x in range(34, 46):
            if x in (34, 45) or y == 106:
                c = rc("walnut_burl", 0)
            elif y >= 105:
                c = rc("tarnished_silver", 9)
            else:
                c = rc("cobalt_enamel", 4 if x < 40 else 3)
            cv.px(x, y, c)
    cv.frame(36, 92, 43, 99, rc("tarnished_silver", 10))
    cv.rect(37, 93, 42, 98, rc("aether_cyan", 8))
    cv.px(37, 93, rc("coolwhite", 5))
    cv.frame(36, 101, 43, 104, rc("pewter_zinc", 7))
    cv.rect(43, 99, 44, 100, rc("tarnished_silver", 12))

    # Flanking Aether-Cyan electric globe sconces
    draw_wall_lantern(cv, 31, 90, "aether_cyan")
    draw_wall_lantern(cv, 48, 90, "aether_cyan")

    # Granite-Blue & Portland-Ivory plinth + doorstep spanning dx=2 (x=32..47)
    cv.hline(6, 71, 107, rc("granite_blue", 5))
    cv.rect(32, 107, 47, 109, rc("portland_ivory", 10))
    cv.hline(33, 46, 107, rc("portland_ivory", 11))
    cv.hline(32, 47, 109, rc("granite_blue", 2))

    return cv


# ---------------------------------------------------------------------------
# 4) sp-ogv2-v3-bld-bathstone-bakery.png (80x96, 5x6, door on dx=2 = x=32..47)
# ---------------------------------------------------------------------------


def make_bathstone_bakery() -> Canvas:
    cv = Canvas(80, 96)

    # Cool Victorian limestone contact shadow (dx=2 = x=32..47)
    draw_contact_shadow(cv, 6, 92, 72, right_ext=3, y_top_right=40, warm=False)

    # Fluffy white baker's steam puff billowing from rooftop copper steam-oven flue
    draw_steam_plume(cv, [(61, 6, 2), (66, 4, 3), (71, 3, 2)], tint="steam")

    # --- 1) Tapered 3/4 Verdigris-Mint Copper Mansard Roof + Copper Oven Flue (y=7..40) ---
    # Upper 3/4 Cool Limestone & Verdigris ridge deck (x=14..65 -> 12..67, y=10..17)
    for y in range(10, 18):
        t = (y - 10) / 7.0
        xl = int(round(14 - t * 2))
        xr = int(round(65 + t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (10, 17):
                c = rc("lavender_ashlar", 1)
            elif y in (11, 16) or x in (xl + 1, xr - 1):
                c = rc("portland_ivory", 10 if x < 44 else 8)
            else:
                c = rc("glazed_emerald", 7 if (x + y) % 3 != 0 else 9)
            cv.px(x, y, c)

    # Delicate Victorian Limestone & Silver-Pewter roof cresting (y=8..10, x=15..55)
    for fx in range(16, 56, 4):
        cv.vline(fx, 8, 10, rc("portland_ivory", 10))
        cv.px(fx, 8, rc("tarnished_silver", 12))

    # Burnished-Copper Steam-Oven Flue Stack + Silver Pressure Gauge (x=57..63, y=6..19)
    draw_pipe_v(cv, 58, 6, 19, w=4, ramp="burnished_copper", flange_step=6)
    cv.hline(57, 62, 6, rc("tarnished_silver", 11))
    cv.disc(56.0, 13.0, 1.8, rc("tarnished_silver", 9))
    cv.px(56, 13, rc("coolwhite", 5))

    # Steep 3/4 Verdigris-Mint Copper Mansard Scallop Roof (x=12..67 -> 5..74, y=18..38)
    draw_tapered_shingle_roof(cv, 12, 67, 5, 74, 18, 38, "verdigris_mint", style="scallop", seed=409)
    # Carved Cool Limestone hip moldings along outer roof edges
    for dy in range(21):
        t = dy / 20.0
        xl = int(round(12 - t * 7))
        xr = int(round(67 + t * 7))
        y = 18 + dy
        cv.px(xl, y, rc("lavender_ashlar", 0))
        cv.px(xl + 1, y, rc("coolwhite", 4))
        cv.px(xr, y, rc("lavender_ashlar", 0))
        cv.px(xr - 1, y, rc("lavender_ashlar", 8))

    # Twin Scroll-Pediment Lavender-Ashlar Dormers (left x=14..24, right x=55..65, y=22..35)
    for dx0 in (14, 55):
        cv.hline(dx0 + 3, dx0 + 7, 22, rc("coolwhite", 4))
        cv.hline(dx0 + 1, dx0 + 9, 23, rc("lavender_ashlar", 10))
        cv.rect(dx0 + 1, 24, dx0 + 9, 35, rc("lavender_ashlar", 8))
        cv.frame(dx0 + 1, 24, dx0 + 9, 35, rc("walnut_burl", 1))
        for y in range(26, 34):
            for x in range(dx0 + 3, dx0 + 8):
                if x == dx0 + 5 or y == 29:
                    c = rc("walnut_burl", 3)
                elif y >= 31 and x in (dx0 + 3, dx0 + 7):
                    c = rc("rose_petal", 9)
                elif (x + y) % 4 == 0 and y < 29:
                    c = rc("coolwhite", 5)
                else:
                    c = rc("stained_sapphire", 8 if y < 30 else 6)
                cv.px(x, y, c)
        cv.hline(dx0, dx0 + 10, 35, rc("portland_ivory", 11))

    # Central Victorian Limestone & Copper Rose-Medallion Cartouche (cx=39.5, cy=28)
    cv.disc(39.5, 28.0, 5.5, rc("walnut_burl", 1))
    cv.disc(39.5, 28.0, 4.5, rc("portland_ivory", 10))
    cv.disc(39.5, 28.0, 3.1, rc("burnished_copper", 9))
    cv.disc(39.5, 28.0, 1.8, rc("rose_petal", 9))
    cv.px(39, 27, rc("rose_petal", 11))

    # Carved Coolwhite / Lavender-Ashlar Egg-and-Dart Cornice (y=38..40)
    cv.hline(5, 74, 38, rc("coolwhite", 4))
    for x in range(6, 74):
        cv.px(x, 39, rc("lavender_ashlar", 9 if x % 2 == 0 else 6))
    cv.hline(6, 73, 40, rc("walnut_burl", 0))

    # --- 2) Lavender-Ashlar & Pale Limestone Upper Salon de The (y=41..62, x=7..72) ---
    draw_masonry_wall(cv, 7, 41, 72, 62, "lavender_ashlar", "portland_ivory", course_h=4, block_w=7, seed=512)

    # Carved Pale Stone / Coolwhite Fluted Pilasters
    for px0 in (8, 30, 48, 69):
        cv.rect(px0, 42, px0 + 1, 61, rc("coolwhite", 4) if px0 < 45 else rc("portland_ivory", 9))

    # Twin Arched French Salon Windows with Wrought-Iron Juliet Balconies (x=12..28, x=51..67, y=44..58)
    for wx0, wx1 in ((12, 28), (51, 67)):
        cv.hline(wx0 + 2, wx1 - 2, 43, rc("coolwhite", 5))
        cv.rect(wx0, 44, wx1, 57, rc("walnut_burl", 0))
        cv.frame(wx0 + 1, 44, wx1 - 1, 57, rc("portland_ivory", 11))
        for y in range(45, 57):
            for x in range(wx0 + 2, wx1 - 1):
                if x == (wx0 + wx1) // 2 or y == 50:
                    c = rc("walnut_burl", 3)
                elif x in (wx0 + 2, wx1 - 2) and y < 53:
                    c = rc("rose_petal", 9)  # silk tea-salon drapes
                elif (x + y) % 5 == 0 and y < 50:
                    c = rc("coolwhite", 5) if y == 46 else rc("aether_cyan", 10)
                else:
                    c = rc("stained_sapphire", 7 if y < 50 else 5)
                cv.px(x, y, c)
        # Wrought-iron & silver Juliet balcony rail + pastel rose flower box
        cv.hline(wx0, wx1, 55, rc("prussian_iron", 2))
        for rx_b in range(wx0 + 2, wx1, 3):
            cv.vline(rx_b, 55, 57, rc("prussian_iron", 3))
            cv.px(rx_b, 55, rc("tarnished_silver", 11))
            cv.px(rx_b - 1, 57, rc("rose_petal", 10))
            cv.px(rx_b + 1, 57, rc("english_ivy", 9))
        cv.hline(wx0 - 1, wx1 + 1, 58, rc("portland_ivory", 11))

    # Central Hanging Russet Croissant & Copper Teapot Guild Emblem (cx=39.5, y=43..59, zero letters!)
    cv.hline(34, 45, 44, rc("prussian_iron", 1))
    cv.px(35, 43, rc("tarnished_silver", 11))
    cv.px(44, 43, rc("tarnished_silver", 11))
    cv.disc(39.5, 52.0, 5.5, rc("burgundy_velvet", 1))
    cv.disc(39.5, 52.0, 4.6, rc("burgundy_velvet", 5))
    # Miniature Burnished-Copper Teapot (upper half of medallion, y=48..52)
    cv.rect(38, 49, 41, 51, rc("burnished_copper", 9))
    cv.px(39, 48, rc("tarnished_silver", 12))
    cv.px(37, 50, rc("burnished_copper", 10))   # spout
    cv.px(42, 50, rc("tarnished_silver", 10))   # handle
    # Warm Russet-Baked Crescent Croissant (lower arc, x=36..43, y=53..55)
    cv.hline(37, 42, 54, rc("oiled_leather", 11))
    cv.hline(38, 41, 55, rc("teak_varnish", 10))
    cv.px(36, 53, rc("oiled_leather", 12))
    cv.px(43, 53, rc("oiled_leather", 12))

    # --- 3) Striped Crimson/Coolwhite Canopies + Patisserie Bay Windows (y=63..92) ---
    for y in range(63, 92):
        for x in range(6, 72):
            if x in (6, 71) or y == 91:
                c = rc("walnut_burl", 0)
            else:
                c = rc("stone", 6 if x < 42 else 5)
            cv.px(x, y, c)

    # Carved Burgundy-Velvet & Walnut Medallion Frieze (y=63..65, zero letters!)
    cv.hline(6, 71, 63, rc("tarnished_silver", 11))
    cv.hline(7, 70, 64, rc("burgundy_velvet", 5))
    cv.hline(6, 71, 65, rc("walnut_burl", 3))
    for mx_f in range(11, 68, 6):
        cv.px(mx_f, 64, rc("verdigris_mint", 9 if mx_f % 12 == 11 else 7))
        cv.px(mx_f + 2, 64, rc("coolwhite", 5))

    # Twin Projecting 3-Facet Patisserie Bay Windows + Striped Crimson/Coolwhite Canopies
    for side_i, (bx0, bx1) in enumerate(((8, 30), (49, 70))):
        # Striped Crimson-Enamel & Coolwhite Scalloped Canopy (y=66..71)
        for y in range(66, 72):
            in_x = max(0, 70 - y)
            for x in range(bx0 + in_x, bx1 - in_x + 1):
                stripe = ((x - bx0) // 3) % 2 == 0
                if y == 71:
                    c = rc("crimson_enamel", 7) if stripe else rc("coolwhite", 4)
                    if (x - bx0) % 3 == 1:
                        c = rc("tarnished_silver", 12)
                elif x in (bx0 + in_x, bx1 - in_x):
                    c = rc("crimson_enamel", 1)
                else:
                    c = rc("crimson_enamel", 9 if y < 69 else 7) if stripe else rc("coolwhite", 5 if y < 69 else 3)
                cv.px(x, y, c)

        # Walnut-Burl & Silver 3-Facet Patisserie Display Window (y=72..84)
        cv.rect(bx0, 72, bx1, 84, rc("walnut_burl", 0))
        cv.frame(bx0 + 1, 72, bx1 - 1, 84, rc("tarnished_silver", 9))
        cv.rect(bx0 + 2, 73, bx1 - 2, 83, rc("prussian_iron", 2))
        cv.hline(bx0 + 2, bx1 - 2, 82, rc("coolwhite", 4))  # lace-draped marble counter

        if side_i == 0:
            # Left Bay: 3-Tier Silver Cake Stand with Berry Tarts, Russet Pies & Cream Puffs
            cv.vline(bx0 + 9, 74, 81, rc("tarnished_silver", 10))
            cv.hline(bx0 + 6, bx0 + 12, 80, rc("tarnished_silver", 12))
            cv.hline(bx0 + 7, bx0 + 11, 77, rc("tarnished_silver", 12))
            # Berry tarts & cream puffs on tiers
            for tx_t in (bx0 + 6, bx0 + 9, bx0 + 11):
                cv.px(tx_t, 79, rc("teak_varnish", 9))
                cv.px(tx_t, 78, rc("stained_ruby", 11))
            cv.hline(bx0 + 8, bx0 + 10, 76, rc("rose_petal", 10))
            cv.px(bx0 + 9, 75, rc("coolwhite", 5))
            # Russet-baked lattice pie on right display platter
            cv.rect(bx0 + 14, 80, bx0 + 18, 81, rc("teak_varnish", 8))
            cv.hline(bx0 + 15, bx0 + 17, 79, rc("oiled_leather", 11))
        else:
            # Right Bay: Gleaming Burnished-Copper Steam Samovar + Tiered Rose Gateau
            cv.vline(bx0 + 8, 80, 81, rc("tarnished_silver", 10))
            cv.disc(bx0 + 8.0, 77.5, 2.6, rc("burnished_copper", 8))
            cv.px(bx0 + 7, 76, rc("burnished_copper", 11))
            cv.hline(bx0 + 7, bx0 + 9, 74, rc("tarnished_silver", 12))
            cv.px(bx0 + 11, 78, rc("tarnished_silver", 11))  # silver spigot
            # Tiered Rose-Petal & Coolwhite Wedding Gateau on right
            cv.rect(bx0 + 13, 79, bx0 + 18, 81, rc("rose_petal", 9))
            cv.hline(bx0 + 13, bx0 + 18, 79, rc("coolwhite", 5))
            cv.rect(bx0 + 14, 76, bx0 + 17, 78, rc("rose_petal", 11))
            cv.px(bx0 + 15, 75, rc("stained_ruby", 11))

        # 3-Facet vertical silver-pewter mullions + diagonal glass glint
        cv.vline(bx0 + 4, 72, 84, rc("pewter_zinc", 7))
        cv.vline(bx1 - 4, 72, 84, rc("pewter_zinc", 7))
        cv.line(bx0 + 2, 76, bx0 + 5, 73, rc("coolwhite", 5))

        # Burgundy-Velvet & Verdigris Tiled Dado below bay (y=85..91)
        cv.rect(bx0, 85, bx1, 91, rc("burgundy_velvet", 4))
        cv.frame(bx0, 85, bx1, 91, rc("walnut_burl", 0))
        cv.rect(bx0 + 2, 87, bx1 - 2, 89, rc("verdigris_mint", 6))
        for gx in range(bx0 + 3, bx1 - 2, 3):
            cv.px(gx, 88, rc("verdigris_mint", 10))

    # Central Patisserie Door on dx=2 (x=32..47, y=66..92)
    cv.rect(32, 66, 47, 91, rc("lavender_ashlar", 9))
    cv.frame(32, 66, 47, 91, rc("walnut_burl", 1))
    # Rose-Petal & Aether-Cyan scalloped fanlight (y=68..72)
    for y in range(68, 73):
        for x in range(34, 46):
            c = rc("walnut_burl", 3) if x in (39, 40) else (
                rc("rose_petal", 10) if (x + y) % 3 == 0 else rc("aether_cyan", 9)
            )
            cv.px(x, y, c)
    cv.hline(33, 46, 73, rc("tarnished_silver", 10))

    # Dark Walnut-Burl & Oval-Glass Salon Door (x=34..45, y=74..90)
    for y in range(74, 91):
        for x in range(34, 46):
            if x in (34, 45) or y == 90:
                c = rc("walnut_burl", 0)
            elif y >= 89:
                c = rc("tarnished_silver", 10)
            else:
                c = rc("walnut_burl", 6 if x < 40 else 4)
            cv.px(x, y, c)
    cv.disc(39.5, 79.0, 3.2, rc("tarnished_silver", 10))
    cv.disc(39.5, 79.0, 2.0, rc("aether_cyan", 9))
    cv.px(39, 78, rc("coolwhite", 5))
    cv.frame(36, 84, 43, 87, rc("burgundy_velvet", 4))
    cv.rect(43, 82, 44, 83, rc("tarnished_silver", 12))

    draw_wall_lantern(cv, 31, 72, "aether_cyan")
    draw_wall_lantern(cv, 48, 72, "aether_cyan")

    # Pale Stone & Portland-Ivory plinth + centered doorstep spanning dx=2 (x=32..47)
    cv.hline(6, 71, 91, rc("stone", 3))
    cv.rect(32, 91, 47, 93, rc("portland_ivory", 10))
    cv.hline(33, 46, 91, rc("coolwhite", 4))
    cv.hline(32, 47, 93, rc("lavender_ashlar", 2))

    return cv


# ---------------------------------------------------------------------------
# 5) sp-ogv2-v3-bld-prussian-haberdasher.png (80x96, 5x6, door on dx=2 = x=32..47)
# ---------------------------------------------------------------------------


def make_prussian_haberdasher() -> Canvas:
    cv = Canvas(80, 96)

    # Soft bottom & right contact shadow (dx=2 = x=32..47)
    draw_contact_shadow(cv, 6, 92, 72, right_ext=3, y_top_right=40, warm=False)

    # Subtle steam-press wisp from copper tailor's vent on right roof
    draw_steam_plume(cv, [(65, 5, 2), (70, 3, 2)], tint="steam")

    # --- 1) 3/4 Welsh-Blue-Slate Mansard Roof + Ornate Wrought-Iron Cresting (y=5..40) ---
    # Ornate Savile Row Wrought-Iron & Silver-Pewter Filigree Cresting (x=15..64, y=5..9)
    cv.hline(15, 64, 9, rc("prussian_iron", 1))
    cv.hline(16, 63, 7, rc("prussian_iron", 3))
    for cx_f in range(16, 65, 4):
        cv.vline(cx_f, 5, 9, rc("prussian_iron", 2))
        cv.px(cx_f, 5, rc("tarnished_silver", 12))
        if cx_f + 2 <= 63:
            cv.px(cx_f + 2, 8, rc("pewter_zinc", 9))

    # Burnished-Copper steam-iron exhaust vent on right mansard deck
    draw_pipe_v(cv, 62, 5, 18, w=3, ramp="burnished_copper", flange_step=6)

    # Upper 3/4 Pewter-Zinc & Welsh-Slate Mansard Deck + Tailor's Skylight (x=14..65 -> 12..67, y=10..18)
    for y in range(10, 19):
        t = (y - 10) / 8.0
        xl = int(round(14 - t * 2))
        xr = int(round(65 + t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (10, 18):
                c = rc("welsh_blue_slate", 0)
            elif x <= xl + 2 or x >= xr - 2 or y in (11, 17):
                c = rc("pewter_zinc", 9 if x < 44 else 6)
            else:
                c = rc("welsh_blue_slate", 6 if (x + y) % 3 != 0 else 8)
            cv.px(x, y, c)

    # North-light Atelier Skylight (x=25..52, y=12..17)
    cv.frame(25, 12, 52, 17, rc("tarnished_silver", 9))
    for y in range(13, 17):
        for x in range(26, 52):
            if (x - 26) % 6 == 0:
                c = rc("prussian_iron", 2)
            elif (x + y) % 5 == 0:
                c = rc("glass", 6)
            else:
                c = rc("glass", 4 if y < 15 else 3)
            cv.px(x, y, c)

    # Steep 3/4 Welsh-Blue-Slate Mansard Slope (x=12..67 -> 5..74, y=19..38)
    draw_tapered_shingle_roof(cv, 12, 67, 5, 74, 19, 38, "welsh_blue_slate", style="fishscale", seed=619)
    # Prussian-Iron & Silver-Pewter corner hip-ribs
    for dy in range(20):
        t = dy / 19.0
        xl = int(round(12 - t * 7))
        xr = int(round(67 + t * 7))
        y = 19 + dy
        cv.px(xl, y, rc("prussian_iron", 0))
        cv.px(xl + 1, y, rc("prussian_iron", 8))
        cv.px(xl + 2, y, rc("pewter_zinc", 9))
        cv.px(xr, y, rc("prussian_iron", 0))
        cv.px(xr - 1, y, rc("prussian_iron", 4))
        cv.px(xr - 2, y, rc("pewter_zinc", 6))

    # Twin Pedimented Prussian-Iron Dormers (left x=14..24, right x=55..65, y=22..35)
    for dx0 in (14, 55):
        cv.hline(dx0 + 3, dx0 + 7, 22, rc("tarnished_silver", 11))
        cv.hline(dx0 + 1, dx0 + 9, 23, rc("prussian_iron", 7))
        cv.rect(dx0 + 1, 24, dx0 + 9, 35, rc("prussian_iron", 2))
        cv.frame(dx0 + 2, 25, dx0 + 8, 34, rc("pewter_zinc", 9))
        for y in range(26, 34):
            for x in range(dx0 + 3, dx0 + 8):
                if x == dx0 + 5 or y == 29:
                    c = rc("prussian_iron", 1)
                elif y < 28:
                    c = rc("burgundy_velvet", 8)
                elif (x + y) % 4 == 0:
                    c = rc("aether_cyan", 10)
                else:
                    c = rc("stained_sapphire", 7 if y < 31 else 5)
                cv.px(x, y, c)
        cv.hline(dx0, dx0 + 10, 35, rc("pewter_zinc", 9))

    # Central Burgundy-Velvet & Silver-Pewter Crowned Atelier Crest (x=34..45, y=21..35)
    cv.rect(34, 21, 45, 35, rc("prussian_iron", 1))
    cv.frame(34, 21, 45, 35, rc("tarnished_silver", 10))
    cv.rect(36, 23, 43, 33, rc("burgundy_velvet", 4))
    # Silver crown & copper spool motif inside rooftop crest
    cv.hline(37, 42, 27, rc("tarnished_silver", 11))
    for kx in (37, 39, 42):
        cv.px(kx, 25, rc("coolwhite", 5))
        cv.px(kx, 26, rc("tarnished_silver", 11))
    cv.rect(38, 29, 41, 32, rc("burnished_copper", 8))
    cv.hline(38, 41, 30, rc("rose_petal", 10))

    # Riveted Prussian-Iron & Silver-Pewter Eaves Cornice (y=38..40)
    cv.hline(5, 74, 38, rc("tarnished_silver", 11))
    cv.hline(5, 74, 39, rc("prussian_iron", 5))
    cv.hline(6, 73, 40, rc("prussian_iron", 0))

    # --- 2) Prussian-Iron & Silver-Pewter Riveted Upper Gallery (y=41..62, x=7..72) ---
    for y in range(41, 63):
        for x in range(7, 73):
            if x in (7, 72) or y in (41, 62):
                c = rc("prussian_iron", 0)
            elif x in (8, 9, 31, 32, 47, 48, 70, 71):
                c = rc("prussian_iron", 6 if x < 44 else 4)
            else:
                c = rc("prussian_iron", 4 if y % 4 != 0 else 3)
            cv.px(x, y, c)

    # Silver-steel rivets along cast-iron pilasters & spandrels
    for ry_r in range(43, 61, 4):
        for rx_r in (8, 31, 48, 70):
            cv.px(rx_r, ry_r, rc("tarnished_silver", 11))

    # Twin Cast-Iron Atelier Gallery Windows with Burgundy Velvet Swags (x=12..29, x=50..67, y=44..58)
    for wx0, wx1 in ((12, 29), (50, 67)):
        cv.rect(wx0, 44, wx1, 58, rc("prussian_iron", 0))
        cv.frame(wx0 + 1, 44, wx1 - 1, 58, rc("pewter_zinc", 9))
        for y in range(45, 58):
            for x in range(wx0 + 2, wx1 - 1):
                if (x - wx0) % 5 == 0 or y == 51:
                    c = rc("prussian_iron", 2)
                elif y <= 47:
                    c = rc("burgundy_velvet", 8 if (x + y) % 2 == 0 else 6)
                elif y == 48 and (x - wx0) % 5 in (2, 3):
                    c = rc("tarnished_silver", 12)  # silver tassel fringe
                elif (x + y) % 5 == 0 and y > 48:
                    c = rc("coolwhite", 5) if y == 49 else rc("aether_cyan", 10)
                else:
                    c = rc("stained_sapphire", 7 if y < 52 else 5)
                cv.px(x, y, c)

    # Wrought-Iron & Silver-Steel Upper Gallery Balustrade (y=59..62)
    cv.hline(8, 71, 59, rc("tarnished_silver", 11))
    for bx_g in range(9, 71, 3):
        cv.vline(bx_g, 60, 61, rc("pewter_zinc", 8))

    # Central Hanging Silk Top-Hat & Crossed Silver-Shears Emblem (cx=39.5, y=43..58, zero letters!)
    cv.hline(34, 45, 44, rc("prussian_iron", 1))
    cv.px(35, 43, rc("tarnished_silver", 11))
    cv.px(44, 43, rc("tarnished_silver", 11))
    cv.disc(39.5, 51.5, 5.4, rc("royal_navy_cloth", 0))
    cv.disc(39.5, 51.5, 4.5, rc("portland_ivory", 10))
    # Silk Top Hat (upper emblem, x=37..42, y=47..51)
    cv.rect(38, 47, 41, 50, rc("royal_navy_cloth", 2))
    cv.vline(38, 47, 49, rc("royal_navy_cloth", 6))  # silk sheen
    cv.hline(38, 41, 50, rc("burgundy_velvet", 9))   # crimson hatband
    cv.hline(36, 43, 51, rc("royal_navy_cloth", 1))  # curved brim
    # Crossed Forged-Silver Tailor's Shears below top hat (x=37..42, y=52..55)
    cv.line(37, 55, 42, 52, rc("tarnished_silver", 12))
    cv.line(37, 52, 42, 55, rc("steel", 6))
    cv.px(37, 55, rc("burnished_copper", 8))
    cv.px(42, 55, rc("burnished_copper", 8))

    # --- 3) Royal-Navy-Cloth & Walnut-Burl Ground Arcade + Twin Showcases (y=63..92) ---
    for y in range(63, 92):
        for x in range(6, 72):
            if x in (6, 71) or y == 91:
                c = rc("walnut_burl", 0)
            else:
                c = rc("royal_navy_cloth", 4 if x < 42 else 3)
            cv.px(x, y, c)

    # Savile Row Silver-Pewter & Walnut Frieze with Copper/Silver Button Motifs (y=63..66, zero letters!)
    cv.hline(6, 71, 63, rc("tarnished_silver", 11))
    cv.rect(7, 64, 70, 65, rc("walnut_burl", 3))
    cv.hline(6, 71, 66, rc("pewter_zinc", 8))
    for bx_s in range(10, 69, 5):
        cv.rect(bx_s, 64, bx_s + 1, 65, rc("tarnished_silver", 11) if bx_s % 10 == 0 else rc("burnished_copper", 9))

    # Twin Projecting 3-Facet Tailor Showcases (left x=8..30, right x=49..70, y=67..91)
    for side_i, (bx0, bx1) in enumerate(((8, 30), (49, 70))):
        # 3/4 Sloped Royal-Navy & Silver-Braid Canopy (y=67..71)
        for y in range(67, 72):
            in_x = 71 - y
            for x in range(bx0 + in_x, bx1 - in_x + 1):
                if y == 71:
                    c = rc("tarnished_silver", 11)
                elif x in (bx0 + in_x, bx1 - in_x):
                    c = rc("royal_navy_cloth", 0)
                elif (x - bx0) % 4 == 0:
                    c = rc("coolwhite", 4)
                else:
                    c = rc("royal_navy_cloth", 7 if x < (bx0 + bx1) // 2 else 5)
                cv.px(x, y, c)

        # Cool Reflective 3-Facet Haberdasher Showcase (y=72..84)
        cv.rect(bx0, 72, bx1, 84, rc("walnut_burl", 0))
        cv.frame(bx0 + 1, 72, bx1 - 1, 84, rc("tarnished_silver", 9))
        cv.rect(bx0 + 2, 73, bx1 - 2, 83, rc("lavender_ashlar", 4))
        cv.hline(bx0 + 2, bx1 - 2, 82, rc("walnut_burl", 6))

        if side_i == 0:
            # Left Showcase: Tailored Burgundy-Velvet Frock Coat + Silk Top Hat on Stand
            cv.vline(bx0 + 8, 74, 81, rc("walnut_burl", 4))
            cv.rect(bx0 + 6, 75, bx0 + 10, 80, rc("burgundy_velvet", 7))
            cv.vline(bx0 + 6, 75, 80, rc("burgundy_velvet", 9))
            cv.vline(bx0 + 8, 75, 77, rc("coolwhite", 5))  # crisp white shirt front
            cv.px(bx0 + 8, 78, rc("tarnished_silver", 12))
            cv.px(bx0 + 8, 79, rc("tarnished_silver", 12))
            # Silk Top Hat on silver stand (right side of left bay)
            cv.vline(bx0 + 16, 78, 81, rc("tarnished_silver", 10))
            cv.rect(bx0 + 15, 75, bx0 + 17, 77, rc("royal_navy_cloth", 2))
            cv.px(bx0 + 15, 75, rc("royal_navy_cloth", 6))
            cv.hline(bx0 + 14, bx0 + 18, 77, rc("royal_navy_cloth", 1))
        else:
            # Right Showcase: Rose-Petal Gown on Linen Dress Form + Bolts of Cobalt & Emerald Cloth
            cv.vline(bx0 + 8, 74, 81, rc("walnut_burl", 3))
            cv.rect(bx0 + 7, 75, bx0 + 9, 77, rc("rose_petal", 10))
            cv.rect(bx0 + 6, 78, bx0 + 10, 81, rc("rose_petal", 8))
            cv.vline(bx0 + 6, 78, 81, rc("rose_petal", 11))
            cv.hline(bx0 + 7, bx0 + 9, 77, rc("coolwhite", 5))  # silver-silk sash
            # Stacked fabric bolts (cobalt_enamel, burgundy_velvet & verdigris_mint brocade)
            cv.rect(bx0 + 14, 80, bx0 + 18, 81, rc("cobalt_enamel", 8))
            cv.rect(bx0 + 14, 78, bx0 + 18, 79, rc("burgundy_velvet", 8))
            cv.rect(bx0 + 15, 76, bx0 + 18, 77, rc("verdigris_mint", 9))

        # 3-Facet vertical pewter mullions + diagonal glass glint
        cv.vline(bx0 + 4, 72, 84, rc("pewter_zinc", 7))
        cv.vline(bx1 - 4, 72, 84, rc("pewter_zinc", 7))
        cv.line(bx0 + 2, 76, bx0 + 5, 73, rc("coolwhite", 5))

        # Carved Walnut-Burl & Pewter Wainscoting below bay (y=85..91)
        cv.rect(bx0, 85, bx1, 91, rc("walnut_burl", 5))
        cv.frame(bx0, 85, bx1, 91, rc("walnut_burl", 0))
        cv.frame(bx0 + 2, 86, bx1 - 2, 90, rc("pewter_zinc", 8))

    # Central Savile Row Door on dx=2 (x=32..47, y=67..92)
    cv.rect(32, 67, 47, 91, rc("walnut_burl", 2))
    cv.frame(32, 67, 47, 91, rc("tarnished_silver", 9))
    for y in range(68, 73):
        for x in range(34, 46):
            c = rc("walnut_burl", 1) if x in (39, 40) else rc("stained_sapphire", 9 if (x + y) % 2 == 0 else 7)
            cv.px(x, y, c)
    cv.hline(33, 46, 73, rc("tarnished_silver", 11))

    # Paneled Royal-Navy & Walnut Tailor Door (x=34..45, y=74..90)
    for y in range(74, 91):
        for x in range(34, 46):
            if x in (34, 45) or y == 90:
                c = rc("walnut_burl", 0)
            elif y >= 89:
                c = rc("tarnished_silver", 9)
            else:
                c = rc("walnut_burl", 6 if x < 40 else 4)
            cv.px(x, y, c)
    cv.frame(36, 75, 43, 82, rc("tarnished_silver", 9))
    cv.rect(37, 76, 42, 81, rc("glass", 4))
    cv.line(37, 78, 39, 76, rc("glass", 6))
    cv.frame(36, 84, 43, 87, rc("walnut_burl", 2))
    cv.rect(43, 82, 44, 83, rc("tarnished_silver", 12))

    draw_wall_lantern(cv, 31, 72, "aether_cyan")
    draw_wall_lantern(cv, 48, 72, "aether_cyan")

    # Granite-Blue & Portland-Ivory doorstep spanning dx=2 (x=32..47)
    cv.hline(6, 71, 91, rc("granite_blue", 4))
    cv.rect(32, 91, 47, 93, rc("portland_ivory", 9))
    cv.hline(33, 46, 91, rc("portland_ivory", 11))
    cv.hline(32, 47, 93, rc("granite_blue", 2))

    return cv


# ---------------------------------------------------------------------------
# 6) sp-ogv2-v3-bld-copper-foundry-hall.png (96x96, 6x6, double door dx=2..3 = x=32..63)
# ---------------------------------------------------------------------------


def make_copper_foundry_hall() -> Canvas:
    cv = Canvas(96, 96)

    # Heavy industrial contact shadow (double door on dx=2..3 = x=32..63)
    draw_contact_shadow(cv, 5, 92, 90, right_ext=3, y_top_right=41, warm=False)

    # Twin billowing coal-and-steam plumes rising from twin brass foundry smokestacks
    draw_steam_plume(cv, [(17, 6, 2), (22, 4, 3), (27, 2, 2)], tint="coal")
    draw_steam_plume(cv, [(78, 6, 2), (83, 4, 3), (89, 2, 2)], tint="coal")

    # --- 1) Twin Copper Smokestacks + Cool Clerestory Monitor + Copper Roof (y=6..41) ---
    # Twin Riveted Burnished-Copper & Gunmetal Smokestacks (left x=13..19, right x=75..81, y=6..24)
    for sx0 in (13, 75):
        draw_pipe_v(cv, sx0 + 1, 7, 24, w=5, ramp="burnished_copper", flange_step=6)
        cv.hline(sx0, sx0 + 6, 7, rc("gunmetal_blue", 3))
        cv.hline(sx0 + 1, sx0 + 5, 6, rc("furnace_ember", 9))  # hot flue glow rim
        cv.line(sx0, 14, sx0 - 3, 24, rc("gunmetal_blue", 5))  # iron guy-rod

    # Raised Central Clerestory Lantern Monitor (x=23..72, y=10..23)
    for y in range(10, 15):
        t = (y - 10) / 4.0
        xl = int(round(25 - t * 2))
        xr = int(round(70 + t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 10:
                c = rc("burnished_copper", 0)
            elif (x - xl) % 5 == 0:
                c = rc("verdigris_mint", 8)
            else:
                c = rc("burnished_copper", 9 if x < 48 else 6)
            cv.px(x, y, c)
    cv.hline(22, 73, 15, rc("gunmetal_blue", 2))
    # Cool Reflective Industrial Clerestory Windows (x=24..71, y=16..22)
    cv.rect(24, 16, 71, 22, rc("gunmetal_blue", 1))
    for y in range(17, 22):
        for x in range(25, 71):
            if (x - 25) % 5 == 0:
                c = rc("gunmetal_blue", 4)
            elif (x + y) % 5 == 0:
                c = rc("aether_cyan", 9) if y < 19 else rc("glass", 5)
            else:
                c = rc("prussian_iron", 6 if y < 19 else 4)
            cv.px(x, y, c)

    # Main Tapered 3/4 Burnished-Copper Standing-Seam Roof with Verdigris Patina Ribs (y=23..39)
    for y in range(23, 40):
        t = (y - 23) / 16.0
        xl = int(round(11 - t * 7))
        xr = int(round(84 + t * 7))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            rx = x - xl
            grad = (rx * 100) // span
            seam = rx % 6
            hv = _hash2(rx // 6, y, 811)
            if x in (xl, xr) or y in (23, 39):
                c = rc("burnished_copper", 0)
            elif seam == 0:
                # Standing-seam rib with verdigris patina toward eaves
                c = rc("verdigris_mint", 8 if grad < 55 else 6) if (y > 33 or hv > 165) else rc("burnished_copper", 10)
            elif seam == 1:
                c = rc("burnished_copper", 3 if grad > 55 else 4)
            elif y >= 36 and (hv + x * 13) % 5 == 0:
                c = rc("verdigris_mint", 7 if grad < 55 else 5)
            else:
                idx = 9 if grad < 30 else (7 if grad < 68 else 5)
                if y in (24, 31) and seam == 3:
                    idx = max(3, idx - 2)  # horizontal copper cross-welt
                c = rc("burnished_copper", idx)
            cv.px(x, y, c)

    # Riveted Gunmetal-Blue & Silver-Steel Box-Girder Eaves (y=39..41)
    cv.hline(4, 91, 39, rc("tarnished_silver", 10))
    cv.hline(4, 91, 40, rc("gunmetal_blue", 5))
    cv.hline(5, 90, 41, rc("gunmetal_blue", 0))

    # --- 2) Riveted Gunmetal-Blue & Copper Buttressed Facade + Arched Forge Windows (y=42..92) ---
    draw_masonry_wall(cv, 6, 42, 89, 91, "warm_gas_brick", "soot_mortar", course_h=4, block_w=7, seed=701)

    # Heavy Stepped Riveted Gunmetal-Blue Structural Buttresses
    for bx_p in (5, 29, 63, 86):
        bw = 4
        for y in range(42, 92):
            for x in range(bx_p, bx_p + bw):
                if x in (bx_p, bx_p + bw - 1):
                    c = rc("gunmetal_blue", 0)
                elif x == bx_p + 1:
                    c = rc("gunmetal_blue", 8 if bx_p < 50 else 6)
                else:
                    c = rc("gunmetal_blue", 4)
                cv.px(x, y, c)
            if (y - 42) % 5 == 2:
                cv.px(bx_p + 1, y, rc("tarnished_silver", 11))

    # Horizontal Riveted Gunmetal-Blue & Burnished-Copper Crane-Girder Belt (y=61..65)
    cv.rect(5, 61, 90, 65, rc("gunmetal_blue", 3))
    cv.hline(5, 90, 61, rc("burnished_copper", 9))
    cv.hline(5, 90, 65, rc("gunmetal_blue", 0))
    for rx_g in range(8, 89, 5):
        cv.px(rx_g, 63, rc("tarnished_silver", 11))

    # Upper Arched Industrial Windows with Cool Factory Glass & Deep Red Forge Hearth (left x=11..26, right x=69..84)
    for wx0, wx1 in ((11, 26), (69, 84)):
        mid_x = (wx0 + wx1) // 2
        cv.hline(wx0 + 2, wx1 - 2, 44, rc("gunmetal_blue", 8))
        cv.rect(wx0, 45, wx1, 59, rc("gunmetal_blue", 0))
        cv.frame(wx0 + 1, 45, wx1 - 1, 58, rc("burnished_copper", 8))
        for y in range(46, 58):
            for x in range(wx0 + 2, wx1 - 1):
                if x in (mid_x - 2, mid_x + 2) or y in (50, 54):
                    c = rc("gunmetal_blue", 2)
                elif y >= 55:
                    c = rc("furnace_ember", 8 if (x + y) % 2 == 0 else 6)
                elif (x + y) % 5 == 0:
                    c = rc("aether_cyan", 10) if y < 50 else rc("glass", 5)
                else:
                    c = rc("welsh_blue_slate", 7 if y < 50 else 5)
                cv.px(x, y, c)
        cv.hline(wx0 - 1, wx1 + 1, 59, rc("gunmetal_blue", 7))

    # Central Foundry Copper-Gear-&-Silver-Anvil Guild Medallion above Portal (x=36..59, y=44..59, zero letters!)
    cv.rect(36, 44, 59, 59, rc("gunmetal_blue", 1))
    cv.frame(36, 44, 59, 59, rc("burnished_copper", 8))
    cv.rect(38, 46, 57, 57, rc("boiler_soot", 2))
    draw_brass_gear(cv, 47.5, 51.5, r_out=5.2, r_rim=3.7, teeth=8, phase=0.2, ramp="burnished_copper")
    # Gunmetal & silver blacksmith anvil silhouette centered over the copper gear
    cv.hline(44, 51, 51, rc("tarnished_silver", 12))
    cv.rect(45, 52, 50, 53, rc("gunmetal_blue", 7))
    cv.hline(45, 50, 54, rc("gunmetal_blue", 9))

    # --- 3) Ground Forge Windows, Steam Pipe Manifold, Spoked Steel Flywheel & Double Doors ---
    # Left Bay (x=10..28, y=67..91): Boiler Window + Multi-Pipe Copper & Pewter Manifold
    cv.rect(11, 68, 27, 82, rc("gunmetal_blue", 0))
    cv.frame(12, 68, 26, 82, rc("burnished_copper", 8))
    for y in range(69, 82):
        for x in range(13, 26):
            if x in (17, 21) or y == 75:
                c = rc("gunmetal_blue", 2)
            elif y > 76:
                c = rc("furnace_ember", 9 if (x + y) % 3 == 0 else 7)
            else:
                c = rc("prussian_iron", 5 if (x + y) % 2 == 0 else 4)
            cv.px(x, y, c)
    cv.line(13, 73, 16, 70, rc("coolwhite", 5))
    # Exterior Copper & Pewter Steam Pipe Manifold + Crimson/Emerald Valve Wheels (y=81..91)
    draw_pipe_h(cv, 10, 28, 83, h=3, ramp="burnished_copper", flange_step=6)
    draw_pipe_h(cv, 10, 28, 88, h=3, ramp="pewter_zinc", flange_step=6)
    draw_pipe_v(cv, 13, 79, 91, w=3, ramp="burnished_copper", flange_step=0)
    draw_pipe_v(cv, 22, 79, 91, w=3, ramp="pewter_zinc", flange_step=0)
    cv.disc(14.0, 84.0, 2.0, rc("crimson_enamel", 9))
    cv.px(14, 84, rc("tarnished_silver", 12))
    cv.disc(23.0, 84.0, 2.0, rc("alchem_emerald", 9))
    cv.px(23, 84, rc("tarnished_silver", 12))

    # Right Bay (x=67..88, y=66..91): Forge Backdrop + Massive Exterior Spoked Steel/Copper Flywheel
    cv.rect(69, 68, 84, 82, rc("gunmetal_blue", 0))
    cv.frame(70, 68, 83, 82, rc("burnished_copper", 7))
    cv.rect(71, 69, 82, 81, rc("prussian_iron", 2))
    # Articulated overhead & vertical copper steam feed pipe to flywheel cylinder
    draw_pipe_v(cv, 87, 42, 82, w=3, ramp="burnished_copper", flange_step=9)
    draw_pipe_h(cv, 67, 88, 66, h=3, ramp="burnished_copper", flange_step=7)

    # Massive Exterior Spoked Forged-Steel & Copper Flywheel (cx=76.5, cy=79.5, r=8.2) + Pillow-Block Pedestal
    cv.rect(71, 86, 82, 91, rc("gunmetal_blue", 4))
    cv.frame(71, 86, 82, 91, rc("gunmetal_blue", 0))
    for y in range(70, 90):
        for x in range(67, 86):
            dx = x - 76.5
            dy = y - 79.5
            d = math.hypot(dx, dy)
            if d > 8.4:
                continue
            ang = math.atan2(dy, dx)
            spoke = abs(math.sin(ang * 3.0)) < 0.22
            light = (-dx - dy) / 11.5
            if d >= 7.5:
                c = rc("gunmetal_blue", 1 if light < 0 else 4)
            elif d >= 5.8:
                c = rc("tarnished_silver", 12 if light > 0.35 else (9 if light > -0.2 else 6))
                if int(round((ang + math.pi) * 6)) % 2 == 0 and 6.4 <= d <= 7.1:
                    c = rc("burnished_copper", 8)
            elif d <= 2.3:
                c = rc("burnished_copper", 9) if d > 1.2 else rc("tarnished_silver", 13)
            elif spoke:
                c = rc("pewter_zinc", 9 if light > 0 else 6)
            else:
                continue
            cv.px(x, y, c)
    # Horizontal steel piston rod driving the flywheel crankpin
    cv.hline(67, 75, 80, rc("tarnished_silver", 11))
    cv.hline(67, 75, 81, rc("gunmetal_blue", 3))

    # Heavy Riveted Double Boiler-Plate Doors on dx=2..3 (x=32..63, y=65..92)
    cv.rect(32, 65, 63, 91, rc("gunmetal_blue", 1))
    cv.frame(32, 65, 63, 91, rc("burnished_copper", 8))
    # Semicircular Cool Industrial Glass & Grate Transom (x=35..60, y=67..72)
    for y in range(67, 73):
        for x in range(35, 61):
            if x in (41, 47, 48, 54):
                c = rc("gunmetal_blue", 2)
            else:
                c = rc("stained_sapphire", 7) if (x + y) % 3 != 0 else rc("aether_cyan", 9)
            cv.px(x, y, c)
    cv.hline(34, 61, 73, rc("tarnished_silver", 10))

    # Twin Burnished-Copper & Gunmetal-Blue Riveted Foundry Doors (left x=35..47, right x=48..60)
    for lx0, lx1 in ((35, 47), (48, 60)):
        for y in range(74, 91):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y == 90:
                    c = rc("gunmetal_blue", 0)
                elif x in (lx0 + 1, lx1 - 1) or y in (74, 82, 89):
                    c = rc("gunmetal_blue", 5)
                else:
                    c = rc("burnished_copper", 7 if x < (lx0 + lx1) // 2 else 5)
                cv.px(x, y, c)
        # Glowing ruby/ember furnace inspection porthole on each door leaf
        cx_p = (lx0 + lx1) / 2.0
        cv.disc(cx_p, 78.5, 2.6, rc("tarnished_silver", 10))
        cv.disc(cx_p, 78.5, 1.5, rc("furnace_ember", 9))
        # Diagonal iron X-brace on lower panel
        cv.line(lx0 + 2, 83, lx1 - 2, 88, rc("gunmetal_blue", 6))
        cv.line(lx0 + 2, 88, lx1 - 2, 83, rc("gunmetal_blue", 4))
    # Central forged-silver locking handwheel
    cv.disc(46.0, 82.0, 1.8, rc("tarnished_silver", 11))
    cv.px(49, 82, rc("tarnished_silver", 12))

    # Twin Caged Furnace-Ember Bulkhead Lamps flanking portal
    draw_wall_lantern(cv, 31, 72, "furnace_ember")
    draw_wall_lantern(cv, 64, 72, "furnace_ember")

    # Heavy Granite-Blue threshold ramp spanning dx=2..3 (x=32..63)
    cv.hline(5, 90, 91, rc("granite_blue", 3))
    cv.rect(32, 91, 63, 93, rc("granite_blue", 7))
    cv.hline(33, 62, 91, rc("granite_blue", 9))
    cv.hline(32, 63, 93, rc("granite_blue", 1))

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Mechanical Verification
# ---------------------------------------------------------------------------


SPRITES = [
    ("sp-ogv2-v3-bld-royal-apothecary.png", (80, 96), make_royal_apothecary),
    ("sp-ogv2-v3-bld-crimson-tavern.png", (96, 96), make_crimson_tavern),
    ("sp-ogv2-v3-bld-cobalt-telegraph.png", (80, 112), make_cobalt_telegraph),
    ("sp-ogv2-v3-bld-bathstone-bakery.png", (80, 96), make_bathstone_bakery),
    ("sp-ogv2-v3-bld-prussian-haberdasher.png", (80, 96), make_prussian_haberdasher),
    ("sp-ogv2-v3-bld-copper-foundry-hall.png", (96, 96), make_copper_foundry_hall),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True
    passed = 0

    for filename, expected_size, builder in SPRITES:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        ok = rep.ok and rep.unique_colors >= 45
        if ok:
            passed += 1
        else:
            all_ok = False
        status = "PASS" if ok else f"FAIL({rep.errors}, colors={rep.unique_colors})"
        print(
            f"{status} | {filename:38s} | {rep.width:3d}x{rep.height:<3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )

    print(f"Summary: {passed}/{len(SPRITES)} PASS")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
