#!/usr/bin/env python3
"""Strict 1-Pass generator for farm_valley / fm03_ranch_forest_mine_harbor / fm03_b08.

Produces 10 village clinic, herbalist apothecary, and rural veterinary 3/4 pixel-art objects
locked 100% to `harness/object-gen-v2/palettes/farm-valley.json` (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(h: str) -> RGBA:
    s = h.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is forbidden")
    return (r, g, b, 255)


class LockedPalette:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {
            name: [_hex_to_rgba(c) for c in cols]
            for name, cols in raw["ramps"].items()
        }

    def __call__(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range (0..{len(arr) - 1})")
        return arr[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def fill(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im


# ---------------------------------------------------------------------------
# 1. fm-w03-cln-bed.png (48x32) — 시골 진료소 흰색 철제 진찰 침대
# ---------------------------------------------------------------------------
def draw_cln_bed(P: LockedPalette) -> Image.Image:
    cv = Canvas(48, 32)
    out = P("steel", 1)       # #30303f crisp warm-cool iron outline
    out_soft = P("stone", 1)  # #3b424b
    w_hi = P("white", 6)      # #f7faff
    w_lt = P("white", 5)      # #eaeff6
    w_md = P("white", 4)      # #dce2ea
    w_sh = P("white", 3)      # #c8cfd8
    cw_md = P("coolwhite", 3) # #c1cbd7
    cw_sh = P("coolwhite", 2) # #a2adba
    cw_dk = P("coolwhite", 1) # #7e8a98
    brass_hi = P("yellow", 5)
    brass_md = P("cha", 6)
    brass_sh = P("cha", 4)

    # Rear legs (partially visible under frame)
    for lx in (7, 39):
        cv.fill(lx, 25, lx + 1, 27, cw_dk)
        cv.px(lx, 28, P("asphalt", 1))
        cv.px(lx + 1, 28, P("asphalt", 1))

    # Headboard (left, 3/4 perspective: back post x=2..3, front post x=4..5)
    cv.fill(2, 4, 3, 26, out)
    cv.px(3, 4, w_hi)
    cv.vline(2, 5, 25, out)
    cv.vline(3, 5, 25, w_lt)
    # Arch rail from back post (3,3) to front post (5,5)
    cv.hline(3, 5, 3, out)
    cv.hline(3, 5, 4, w_hi)
    cv.px(6, 4, out)
    # Inner headboard spindles
    cv.hline(3, 5, 11, cw_md)
    cv.hline(3, 5, 19, cw_sh)
    # Brass finials on headboard posts
    cv.px(3, 2, brass_hi)
    cv.px(2, 2, brass_md)
    cv.px(5, 4, brass_hi)
    cv.px(5, 5, brass_md)

    # Mattress & bed body (x=5..42, y=8..25)
    cv.frame(5, 8, 42, 25, out)
    # Top face of white sheet (y=9..17)
    cv.fill(6, 9, 41, 17, w_lt)
    cv.hline(6, 36, 9, w_hi)
    cv.vline(6, 9, 16, w_hi)
    # Subtle crisp linen creases on top face
    cv.line(17, 10, 21, 14, w_md)
    cv.line(22, 12, 25, 16, w_md)
    cv.hline(15, 26, 17, w_md)
    # Mattress top-to-front crease & front face (y=18..22)
    cv.hline(6, 41, 18, w_hi)
    cv.hline(6, 41, 19, w_md)
    cv.fill(6, 20, 41, 21, w_sh)
    cv.hline(6, 41, 22, cw_sh)

    # White-enamel steel side frame rail (y=23..24)
    cv.hline(6, 41, 23, w_lt)
    cv.hline(6, 41, 24, cw_md)
    cv.hline(6, 41, 25, out)
    # Rivet details on steel rail
    cv.px(8, 24, cw_dk)
    cv.px(39, 24, cw_dk)

    # Plump white clinic pillow (x=6..14, y=9..16)
    cv.frame(6, 9, 14, 16, cw_sh)
    cv.fill(7, 10, 13, 15, w_lt)
    cv.hline(7, 12, 10, w_hi)
    cv.vline(7, 10, 14, w_hi)
    cv.fill(8, 11, 11, 13, w_hi)
    cv.hline(8, 13, 15, w_sh)
    cv.vline(13, 11, 15, w_md)
    # Pillow cast shadow on sheet
    cv.vline(15, 10, 16, w_sh)
    cv.hline(8, 14, 17, w_sh)

    # Folded sage-green wool blanket draped across right half (x=27..39, y=8..23)
    m_out = P("moss", 1)   # #31453d
    m_dk = P("moss", 2)    # #496555
    m_md = P("moss", 3)    # #668771
    m_lt = P("moss", 4)    # #86a98f
    m_hi = P("moss", 5)    # #acc9b1
    stripe = P("kinari", 5)
    stripe_sh = P("midori", 6)

    # Top face of blanket (y=8..18)
    cv.hline(27, 39, 8, m_out)
    cv.fill(27, 9, 39, 17, m_lt)
    cv.vline(27, 9, 17, m_md)
    cv.vline(28, 9, 17, m_hi)
    cv.hline(28, 38, 9, m_hi)
    cv.vline(39, 9, 17, m_md)
    # Woven cream/herbal clinic stripes on blanket top
    cv.vline(30, 9, 17, stripe)
    cv.vline(37, 9, 17, stripe)
    # Fold line along middle of blanket
    cv.vline(33, 10, 17, m_md)
    cv.vline(34, 9, 16, m_hi)
    # Blanket front overhang (y=18..23)
    cv.hline(27, 39, 18, m_hi)
    cv.fill(27, 19, 39, 22, m_md)
    cv.vline(27, 18, 22, m_dk)
    cv.vline(39, 18, 22, m_dk)
    cv.vline(30, 18, 22, stripe_sh)
    cv.vline(37, 18, 22, stripe_sh)
    cv.vline(33, 19, 22, m_dk)
    cv.hline(27, 39, 22, m_dk)
    cv.hline(27, 39, 23, m_out)
    # Cast shadow on left of blanket onto white sheet
    cv.vline(26, 9, 21, cw_sh)

    # Front post of headboard (x=4..5, y=6..29) overlapping front corner
    cv.vline(4, 6, 28, out)
    cv.vline(5, 6, 28, w_hi)
    cv.vline(6, 23, 28, cw_dk)
    cv.fill(4, 29, 5, 30, P("asphalt", 1))

    # Footboard (right, 3/4 overlap: back post x=41..42 y=6..26, front post x=43..45 y=8..30)
    cv.vline(41, 6, 8, out)
    cv.vline(42, 6, 17, w_lt)
    cv.hline(42, 44, 6, out)
    cv.hline(42, 44, 7, w_hi)
    cv.px(42, 5, brass_hi)
    cv.px(41, 5, brass_sh)
    # Vertical spindles of footboard
    for sy in (11, 15, 19):
        cv.hline(42, 43, sy, cw_md)
    cv.vline(43, 8, 28, cw_md)
    cv.vline(44, 8, 28, w_hi)
    cv.vline(45, 8, 28, out)
    cv.px(44, 7, brass_hi)
    cv.px(44, 8, brass_md)
    cv.fill(43, 29, 44, 30, P("asphalt", 1))

    # Patient step-stool tucked in front center (x=15..24, y=24..30)
    cv.frame(15, 24, 24, 28, out_soft)
    # Non-slip charcoal rubber top mat
    cv.fill(16, 25, 23, 26, P("asphalt", 2))
    for rx in range(17, 23, 2):
        cv.px(rx, 25, P("asphalt", 4))
        cv.px(rx + 1, 26, P("asphalt", 3))
    # White enamel stool rim
    cv.hline(16, 23, 27, w_lt)
    # Stool legs
    cv.fill(15, 28, 16, 30, out_soft)
    cv.px(16, 29, w_lt)
    cv.fill(23, 28, 24, 30, out_soft)
    cv.px(23, 29, cw_md)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. fm-w03-cln-cab.png (32x48) — 진료소 유리문 약병·붕대 캐비닛
# ---------------------------------------------------------------------------
def draw_cln_cab(P: LockedPalette) -> Image.Image:
    cv = Canvas(32, 48)
    out = P("stone", 1)       # #3b424b
    cr_hi = P("white", 6)     # #f7faff
    cr_lt = P("cream", 6)     # #f1f3f5
    cr_md = P("cream", 5)     # #e6e8eb
    cr_s1 = P("cream", 4)     # #d3d6da
    cr_s2 = P("cream", 3)     # #bbbec3
    cr_dk = P("cream", 2)     # #989ca2

    # 3/4 Top roof plane & cornice (x=3..28, y=4..10)
    cv.frame(3, 4, 28, 10, out)
    cv.fill(4, 5, 27, 8, cr_md)
    cv.hline(4, 26, 5, cr_hi)
    cv.vline(4, 5, 8, cr_hi)
    cv.fill(5, 6, 17, 7, cr_lt)
    # Molded front cornice lip
    cv.hline(4, 27, 9, cr_hi)
    cv.hline(4, 27, 10, cr_s2)

    # Props resting on top of cabinet:
    # Left: White enamel first-aid box with red cross (x=6..12, y=2..7)
    cv.frame(6, 2, 12, 7, out)
    cv.hline(7, 11, 3, cr_hi)
    cv.fill(7, 4, 11, 6, cr_lt)
    cv.vline(11, 4, 6, cr_s1)
    cv.px(9, 4, P("red", 3))
    cv.hline(8, 10, 5, P("red", 3))
    cv.px(9, 6, P("red", 3))
    # Right: Amber glass apothecary jar with cork (x=20..24, y=2..7)
    cv.hline(21, 23, 2, P("cedar", 3))
    cv.frame(20, 3, 24, 7, P("cha", 2))
    cv.fill(21, 4, 23, 6, P("cha", 5))
    cv.px(21, 4, P("yellow", 5))
    cv.px(22, 5, P("kinari", 5))
    cv.px(23, 6, P("cha", 3))

    # Main upper hutch body (x=4..27, y=11..30)
    cv.frame(4, 11, 27, 30, out)
    cv.fill(5, 11, 26, 30, cr_md)
    cv.vline(5, 11, 29, cr_hi)
    cv.vline(26, 11, 29, cr_s2)
    # Center double-door meeting stiles (x=15..16)
    cv.vline(15, 11, 29, cr_s1)
    cv.vline(16, 11, 29, cr_lt)

    # Glass door openings: Left (x=6..14, y=12..28), Right (x=17..25, y=12..28)
    for gx0, gx1 in ((6, 14), (17, 25)):
        cv.frame(gx0, 12, gx1, 28, cr_dk)
        cv.fill(gx0 + 1, 13, gx1 - 1, 27, P("glass", 1))
        cv.hline(gx0 + 1, gx1 - 1, 13, P("glass", 0))
        # Interior cedar shelf (y=20..21)
        cv.hline(gx0 + 1, gx1 - 1, 20, P("cedar", 4))
        cv.hline(gx0 + 1, gx1 - 1, 21, P("wood", 2))

    # --- Top shelf medicine bottles (y=14..19) ---
    # Left pane: cobalt blue bottle (x=7..8), green tonic (x=10..11), amber vial (x=13)
    cv.px(7, 14, P("kinari", 4))
    cv.fill(7, 15, 8, 19, P("blue", 3))
    cv.vline(7, 15, 18, P("blue", 5))
    cv.hline(7, 8, 17, cr_hi)

    cv.px(10, 14, P("cedar", 4))
    cv.fill(10, 15, 11, 19, P("teal", 3))
    cv.px(10, 16, P("teal", 5))
    cv.px(10, 18, P("kinari", 5))

    cv.px(13, 16, P("yellow", 4))
    cv.vline(13, 17, 19, P("cha", 5))

    # Right pane: tall amber syrup (x=18..19), white ointment jar (x=21..22), rose bottle (x=24)
    cv.px(18, 13, P("cedar", 3))
    cv.fill(18, 14, 19, 19, P("cha", 4))
    cv.vline(18, 14, 18, P("cha", 6))
    cv.hline(18, 19, 16, P("kinari", 5))
    cv.px(18, 17, P("red", 3))

    cv.hline(21, 22, 15, P("steel", 5))
    cv.fill(21, 16, 22, 19, cr_hi)
    cv.vline(22, 16, 19, cr_s1)
    cv.px(21, 17, P("red", 3))

    cv.px(24, 15, cr_lt)
    cv.vline(24, 16, 19, P("pink", 4))

    # --- Bottom shelf gauze & bandages (y=22..27) ---
    # Left pane: sterile white gauze rolls & blue first-aid carton
    cv.fill(7, 23, 9, 27, cr_lt)
    cv.vline(7, 23, 27, cr_hi)
    cv.vline(9, 23, 27, P("coolwhite", 2))
    cv.hline(7, 9, 25, P("red", 3))
    cv.fill(11, 24, 13, 27, P("blue", 4))
    cv.hline(11, 13, 24, P("blue", 5))
    cv.px(12, 26, cr_hi)

    # Right pane: glass cotton-ball jar & red-cross tin
    cv.hline(18, 20, 22, P("glass", 5))
    cv.fill(18, 23, 20, 27, cr_hi)
    cv.vline(20, 23, 27, P("coolwhite", 3))
    cv.px(18, 23, P("glass", 6))
    cv.fill(22, 24, 24, 27, cr_lt)
    cv.px(23, 25, P("red", 3))
    cv.hline(22, 24, 26, P("red", 3))

    # Crisp diagonal specular glass highlights
    cv.line(7, 14, 9, 16, P("glass", 6))
    cv.line(11, 22, 13, 24, P("glass", 5))
    cv.line(18, 14, 20, 16, P("glass", 6))
    cv.line(22, 22, 24, 24, P("glass", 5))

    # Brass glass-door knobs
    cv.px(14, 21, P("yellow", 5))
    cv.px(17, 21, P("cha", 5))

    # Middle counter waist lip (x=3..28, y=31..32)
    cv.frame(3, 31, 28, 32, out)
    cv.hline(4, 27, 31, cr_hi)
    cv.hline(4, 27, 32, cr_s2)

    # Lower cabinet body (x=4..27, y=33..44)
    cv.frame(4, 33, 27, 44, out)
    cv.fill(5, 33, 26, 43, cr_md)
    cv.vline(5, 33, 43, cr_hi)
    cv.vline(26, 33, 43, cr_s2)

    # Two apothecary drawers (y=34..36)
    for dx0, dx1 in ((6, 14), (17, 25)):
        cv.fill(dx0, 34, dx1, 35, cr_lt)
        cv.hline(dx0, dx1, 34, cr_hi)
        cv.hline(dx0, dx1, 36, cr_dk)
        mx = (dx0 + dx1) // 2
        cv.hline(mx - 1, mx, 35, P("cha", 5))
        cv.px(mx - 1, 35, P("yellow", 5))

    # Two lower recessed-panel cupboard doors (y=38..43)
    cv.vline(15, 37, 43, cr_dk)
    cv.vline(16, 37, 43, cr_lt)
    for dx0, dx1 in ((6, 14), (17, 25)):
        cv.frame(dx0, 38, dx1, 42, cr_s2)
        cv.fill(dx0 + 1, 39, dx1 - 1, 41, cr_s1)
        cv.hline(dx0 + 1, dx1 - 1, 38, cr_dk)
        cv.vline(dx0, 38, 42, cr_dk)
        cv.hline(dx0 + 1, dx1 - 1, 42, cr_hi)
    cv.px(13, 40, P("yellow", 5))
    cv.px(18, 40, P("cha", 5))

    # Base plinth & bracket feet (y=44..46)
    cv.hline(3, 28, 44, out)
    cv.hline(4, 27, 44, cr_s2)
    cv.fill(4, 45, 7, 46, out)
    cv.hline(5, 6, 45, cr_s1)
    cv.fill(24, 45, 27, 46, out)
    cv.hline(25, 26, 45, cr_s2)
    cv.hline(8, 23, 45, P("stone", 0))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. fm-w03-cln-desk.png (48x32) — 마을 의사 진료 책상·청진기·차트
# ---------------------------------------------------------------------------
def draw_cln_desk(P: LockedPalette) -> Image.Image:
    cv = Canvas(48, 32)
    out = P("wood", 0)        # #1d151e
    out_md = P("wood", 1)     # #30222b
    oak_hi = P("cha", 7)      # #e8c890
    oak_lt = P("cha", 6)      # #d0a068
    oak_md = P("cha", 5)      # #b47a4c
    oak_sh = P("cha", 4)      # #95593f
    oak_dk = P("cha", 3)      # #77423a
    wd_recess = P("wood", 2)  # #443135
    wd_back = P("wood", 3)    # #594242

    # Front desk pedestals & recessed center kneehole (x=3..44, y=19..30)
    # Recessed modesty panel in center kneehole (x=15..32, y=19..27)
    cv.fill(15, 19, 32, 26, wd_back)
    cv.hline(15, 32, 19, out_md)
    cv.hline(15, 32, 20, wd_recess)
    cv.hline(15, 32, 27, out)
    # Center slim pencil drawer (x=16..31, y=19..21)
    cv.fill(16, 19, 31, 21, oak_sh)
    cv.hline(16, 31, 22, out_md)
    cv.hline(23, 24, 20, P("yellow", 4))

    # Left & Right drawer pedestals (x=3..15 and x=32..44, y=19..28)
    for px0, px1 in ((3, 15), (32, 44)):
        cv.frame(px0, 19, px1, 28, out)
        cv.fill(px0 + 1, 19, px1 - 1, 27, oak_sh)
        cv.vline(px0 + 1, 19, 27, oak_md)
        cv.vline(px1 - 1, 19, 27, oak_dk)
        # Two stacked drawers per pedestal
        for dy0, dy1 in ((20, 22), (24, 26)):
            cv.frame(px0 + 2, dy0, px1 - 2, dy1, oak_dk)
            cv.fill(px0 + 3, dy0, px1 - 3, dy1 - 1, oak_md)
            cv.hline(px0 + 3, px1 - 3, dy0, oak_lt)
            mx = (px0 + px1) // 2
            cv.px(mx, dy0 + 1, P("yellow", 5))
            cv.px(mx + 1, dy0 + 1, P("cha", 5))
        # Turned oak feet
        for fx in (px0 + 1, px1 - 2):
            cv.fill(fx, 28, fx + 1, 30, out)
            cv.px(fx, 29, oak_md)

    # 3/4 Broad Warm Oak Desktop (x=2..45, y=6..18)
    cv.frame(2, 6, 45, 18, out)
    cv.fill(3, 7, 44, 16, oak_lt)
    cv.hline(3, 43, 7, oak_hi)
    cv.vline(3, 7, 16, oak_hi)
    # Subtle horizontal woodgrain lines
    cv.hline(4, 43, 10, oak_md)
    cv.hline(5, 42, 13, oak_md)
    cv.vline(44, 8, 16, oak_md)
    # Front beveled edge of desktop (y=17..18)
    cv.hline(3, 44, 17, oak_md)
    cv.hline(3, 44, 18, oak_dk)

    # Warm light pool under banker's lamp on left desktop
    cv.fill(6, 8, 12, 11, oak_hi)

    # --- Prop 1: Emerald & Brass Banker's Lamp (x=5..12, y=2..13) ---
    # Weighted brass base (x=6..10, y=11..13)
    cv.frame(6, 11, 10, 13, out_md)
    cv.hline(7, 9, 11, P("yellow", 5))
    cv.hline(7, 9, 12, P("cha", 5))
    # Brass neck
    cv.vline(7, 6, 10, P("yellow", 4))
    cv.vline(8, 7, 10, P("cha", 4))
    # Emerald green glass shade (x=5..12, y=2..6)
    cv.hline(6, 11, 2, P("foliage", 1))
    cv.frame(5, 3, 12, 6, P("foliage", 1))
    cv.fill(6, 3, 11, 5, P("foliage", 4))
    cv.hline(6, 10, 3, P("foliage", 5))
    cv.hline(6, 8, 4, P("foliage", 6))
    # Warm bulb glow peeking beneath shade
    cv.hline(7, 10, 6, P("yellow", 5))

    # --- Prop 2: Leather Blotter & Open Patient Chart Ledger (x=14..29, y=8..16) ---
    cv.frame(14, 8, 29, 16, P("moss", 0))
    cv.fill(15, 9, 28, 15, P("moss", 2))
    # Open chart ledger (x=16..27, y=9..15)
    cv.fill(16, 9, 21, 14, P("kinari", 5))   # left lit page
    cv.fill(22, 9, 27, 14, P("kinari", 4))   # right page
    cv.vline(21, 9, 14, P("kinari", 2))      # center spine
    cv.hline(16, 27, 15, P("kinari", 2))     # page thickness
    # Red cross medical header + ruled patient notes
    cv.px(17, 10, P("red", 3))
    cv.px(18, 10, P("red", 3))
    cv.hline(17, 20, 12, P("stone", 2))
    cv.hline(17, 19, 13, P("stone", 3))
    # Right page chart vitals curve + stamp
    cv.px(23, 11, P("blue", 3))
    cv.px(24, 10, P("blue", 3))
    cv.px(25, 11, P("blue", 3))
    cv.px(26, 10, P("blue", 4))
    cv.hline(23, 26, 13, P("stone", 3))
    # Fountain pen on blotter right edge
    cv.line(28, 10, 28, 14, P("darkwood", 1))
    cv.px(28, 14, P("yellow", 5))

    # --- Prop 3: Coiled Doctor's Stethoscope & Depressor Cup (x=31..43, y=5..16) ---
    # Silver diaphragm chest-piece (x=31..33, y=13..15)
    cv.fill(31, 13, 33, 15, P("steel", 5))
    cv.px(31, 13, P("steel", 6))
    cv.px(32, 14, P("steel", 3))
    # Dark rubber acoustic tubing loop
    tube = P("asphalt", 1)
    for tx, ty in ((34, 14), (35, 14), (36, 13), (37, 12), (37, 11), (36, 10), (35, 9), (34, 9)):
        cv.px(tx, ty, tube)
    # Chrome binaural ear tubes & white eartips
    cv.px(33, 9, P("steel", 6))
    cv.px(32, 9, P("steel", 5))
    cv.px(31, 10, P("white", 6))
    cv.px(33, 11, P("steel", 5))
    cv.px(32, 11, P("white", 6))

    # Turned wooden cup with birch tongue depressors (x=39..42, y=5..12)
    cv.vline(39, 5, 7, P("straw", 5))
    cv.vline(40, 6, 7, P("straw", 4))
    cv.vline(41, 5, 7, P("red", 3))  # clinic marking pencil
    cv.frame(39, 8, 42, 12, out_md)
    cv.fill(40, 8, 41, 11, P("cedar", 4))
    cv.vline(40, 8, 11, P("cedar", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. fm-w03-cln-vet.png (48x32) — 동물병원 반려동물 진료 스테인리스 대
# ---------------------------------------------------------------------------
def draw_cln_vet(P: LockedPalette) -> Image.Image:
    cv = Canvas(48, 32)
    out = P("steel", 1)       # #30303f
    st_hi = P("coolwhite", 5) # #eaf2fb
    st_lt = P("steel", 6)     # #cdd2d0
    st_md = P("steel", 5)     # #a8aeb0
    st_sh = P("steel", 4)     # #848a92
    st_dk = P("steel", 3)     # #646874

    # Under-table horizontal stretcher & heavy tubular steel legs
    cv.hline(7, 40, 27, st_dk)
    cv.hline(7, 40, 28, out)
    for lx in (5, 40):
        cv.frame(lx, 20, lx + 2, 30, out)
        cv.vline(lx + 1, 21, 28, st_lt)
        cv.fill(lx, 29, lx + 2, 30, P("asphalt", 1))

    # Central under-table white veterinary supply cabinet (x=13..34, y=20..29)
    cv.frame(13, 20, 34, 29, out)
    cv.fill(14, 21, 33, 28, P("white", 5))
    cv.vline(14, 21, 28, P("white", 6))
    cv.vline(33, 21, 28, P("coolwhite", 3))
    cv.vline(23, 21, 28, P("coolwhite", 2))
    # Cute blue paw emblem on left vet cupboard door
    cv.fill(17, 24, 19, 26, P("blue", 4))
    cv.px(16, 23, P("blue", 3))
    cv.px(18, 22, P("blue", 3))
    cv.px(20, 23, P("blue", 3))
    # Two supply drawers on right side
    cv.frame(25, 22, 32, 24, P("coolwhite", 2))
    cv.hline(28, 29, 23, st_dk)
    cv.frame(25, 25, 32, 28, P("coolwhite", 2))
    cv.hline(28, 29, 26, st_dk)

    # 3/4 Brushed Stainless Exam Table Top & Front Apron (x=3..44, y=7..20)
    cv.frame(3, 7, 44, 20, out)
    # Raised perimeter anti-drip rim
    cv.hline(4, 43, 8, st_hi)
    cv.vline(4, 8, 17, st_hi)
    cv.vline(43, 8, 17, st_sh)
    # Brushed steel inner deck (x=5..42, y=9..16)
    cv.fill(5, 9, 42, 16, st_md)
    for sx in (8, 16, 26, 35):
        cv.line(sx, 9, sx - 4, 13, st_lt)
        cv.line(sx + 1, 9, sx - 3, 13, st_hi)
    cv.hline(4, 43, 17, st_lt)
    # Front stainless apron (y=18..19)
    cv.hline(4, 43, 18, st_sh)
    cv.hline(4, 43, 19, st_dk)

    # Stainless L-shaped grooming/tether post at back-left corner (x=4..11, y=2..9)
    cv.fill(4, 7, 6, 9, st_dk)
    cv.vline(5, 2, 7, st_lt)
    cv.vline(6, 2, 7, out)
    cv.hline(5, 11, 2, st_hi)
    cv.hline(6, 11, 3, out)
    # Soft blue comfort tether loop hanging down
    cv.vline(10, 4, 5, P("blue", 4))
    cv.px(9, 6, P("blue", 3))
    cv.px(11, 6, P("blue", 3))
    cv.px(10, 7, P("blue", 3))

    # --- Prop 1: Soft Teal Ribbed Pet Towel Mat (x=8..25, y=9..16) ---
    cv.frame(8, 9, 25, 16, P("teal", 2))
    cv.fill(9, 10, 24, 15, P("teal", 4))
    cv.hline(9, 23, 10, P("teal", 5))
    cv.vline(9, 10, 15, P("teal", 5))
    for rx in range(11, 24, 3):
        cv.vline(rx, 11, 14, P("teal", 3))
    # Tiny golden dog-biscuit treat on mat
    cv.hline(12, 14, 13, P("cha", 6))
    cv.px(12, 12, P("cha", 7))
    cv.px(14, 14, P("cha", 5))

    # --- Prop 2: Compact Pet Cradle Scale (x=27..35, y=5..15) ---
    # Curved white weighing cradle (y=5..9)
    cv.hline(27, 35, 6, P("coolwhite", 2))
    cv.fill(27, 7, 35, 8, P("white", 6))
    cv.px(27, 6, P("white", 6))
    cv.px(35, 6, P("white", 5))
    cv.hline(28, 34, 9, P("coolwhite", 3))
    # Scale base & dial readout (x=29..33, y=10..15)
    cv.frame(28, 10, 34, 15, out)
    cv.fill(29, 11, 33, 14, P("cream", 5))
    cv.fill(30, 12, 32, 13, P("ink", 1))
    cv.px(30, 12, P("white", 6))
    cv.px(31, 12, P("red", 3))  # dial needle

    # --- Prop 3: Stainless Kidney Tray & Ear-Check Otoscope (x=37..42, y=11..16) ---
    cv.frame(37, 11, 42, 16, st_dk)
    cv.fill(38, 12, 41, 15, st_lt)
    # Otoscope tool (dark ear speculum cone + chrome handle + lens dot)
    cv.px(38, 12, P("asphalt", 1))
    cv.px(39, 12, P("yellow", 5))
    cv.hline(39, 41, 13, P("asphalt", 2))
    # Pet thermometer
    cv.hline(38, 40, 14, P("white", 6))
    cv.px(41, 14, P("red", 3))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. fm-w03-cln-scale.png (16x48) — 진료소 신장·체중 측정 빈티지 저울
# ---------------------------------------------------------------------------
def draw_cln_scale(P: LockedPalette) -> Image.Image:
    cv = Canvas(16, 48)
    out = P("stone", 1)       # #3b424b
    cr_hi = P("white", 6)     # #f7faff
    cr_lt = P("cream", 6)     # #f1f3f5
    cr_md = P("cream", 5)     # #e6e8eb
    cr_sh = P("cream", 3)     # #bbbec3
    cr_dk = P("cream", 2)     # #989ca2
    st_hi = P("steel", 6)     # #cdd2d0
    st_md = P("steel", 4)     # #848a92
    st_dk = P("steel", 2)     # #484a58

    # Telescoping chrome height-measuring rod & hinged headpiece (x=5..12, y=2..34)
    cv.hline(5, 11, 2, st_hi)
    cv.hline(5, 10, 3, st_dk)
    cv.px(5, 3, st_md)
    cv.px(11, 2, P("yellow", 5))  # brass pivot joint
    cv.vline(11, 3, 33, st_hi)
    cv.vline(12, 3, 33, st_dk)
    for ty in range(5, 33, 3):
        cv.px(11, ty, st_md)

    # Upper balance-beam head housing (x=2..13, y=6..13)
    cv.frame(2, 6, 13, 13, out)
    cv.hline(3, 12, 7, cr_hi)
    cv.fill(3, 8, 12, 12, cr_md)
    cv.vline(3, 7, 12, cr_hi)
    cv.hline(3, 12, 12, cr_sh)
    # Recessed dark beam slot (x=4..11, y=8..11)
    cv.fill(4, 8, 11, 11, P("ink", 1))
    # Dual graduated steel beams & sliding brass poise weights
    cv.hline(4, 11, 9, st_hi)
    cv.hline(4, 10, 11, st_md)
    # Upper fine weight & lower kg weight
    cv.px(6, 9, P("yellow", 5))
    cv.px(6, 8, P("cha", 5))
    cv.fill(8, 10, 9, 11, P("cha", 6))
    cv.px(8, 10, P("yellow", 5))
    # Balance sight-window indicator on right end
    cv.px(12, 9, P("red", 3))

    # Tall cream-painted vertical column (x=5..10, y=14..33)
    cv.vline(5, 14, 33, out)
    cv.vline(6, 14, 33, cr_hi)
    cv.vline(7, 14, 33, cr_lt)
    cv.vline(8, 14, 33, cr_md)
    cv.vline(9, 14, 33, cr_sh)
    cv.vline(10, 14, 33, out)
    # Vintage clinic red-and-brass manufacturer badge
    cv.fill(7, 17, 8, 18, P("red", 3))
    cv.px(7, 17, P("yellow", 5))

    # Bottom 3/4 weighing platform & rubber footmat (x=2..13, y=34..46)
    cv.frame(2, 34, 13, 45, out)
    # 3/4 Top platform border
    cv.fill(3, 35, 12, 42, cr_lt)
    cv.hline(3, 12, 35, cr_hi)
    cv.vline(3, 35, 42, cr_hi)
    # Non-slip charcoal ribbed rubber mat (x=4..11, y=36..41)
    cv.fill(4, 36, 11, 41, P("asphalt", 1))
    for ry in (37, 39, 41):
        cv.hline(5, 10, ry, P("asphalt", 3))
    cv.px(6, 38, P("asphalt", 4))
    cv.px(9, 38, P("asphalt", 4))
    # Front skirt thickness of platform (y=43..44)
    cv.hline(3, 12, 43, cr_md)
    cv.hline(3, 12, 44, cr_dk)
    # Four corner rubber feet touching floor (y=46)
    cv.fill(3, 46, 4, 46, P("asphalt", 1))
    cv.fill(11, 46, 12, 46, P("asphalt", 1))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. fm-w03-cln-herb.png (48x32) — 약초방 건조 약재 서랍·약탕기 대
# ---------------------------------------------------------------------------
def draw_cln_herb(P: LockedPalette) -> Image.Image:
    cv = Canvas(48, 32)
    out = P("darkwood", 1)    # #20151c
    frm = P("darkwood", 3)    # #402d31
    top_hi = P("cedar", 5)    # #c1afa2
    top_md = P("cedar", 4)    # #a79286
    top_sh = P("wood", 5)     # #8d7369
    top_edge = P("wood", 3)   # #594242

    # 3/4 Seasoned Herbalist Countertop (x=2..45, y=6..16)
    cv.frame(2, 6, 45, 16, out)
    cv.fill(3, 7, 44, 14, top_md)
    cv.hline(3, 43, 7, top_hi)
    cv.vline(3, 7, 14, top_hi)
    cv.hline(4, 43, 11, top_sh)
    # Thick counter front lip (y=15..16)
    cv.hline(3, 44, 15, P("wood", 4))
    cv.hline(3, 44, 16, top_edge)

    # Front Multi-Drawer Apothecary Herb Chest (x=3..44, y=17..30)
    cv.frame(3, 17, 44, 29, out)
    cv.fill(4, 17, 43, 28, frm)

    # 3 rows x 6 columns of labeled herb drawers (18 drawers)
    col_ranges = ((4, 9), (11, 16), (18, 23), (25, 30), (32, 37), (39, 43))
    row_ranges = ((18, 20), (22, 24), (26, 28))
    for ry0, ry1 in row_ranges:
        for cx0, cx1 in col_ranges:
            cv.fill(cx0, ry0, cx1, ry1, P("cha", 3))
            cv.hline(cx0, cx1, ry0, P("cha", 4))
            cv.vline(cx0, ry0, ry1, P("cha", 4))
            # Crisp cream hanji label on drawer upper half
            lx = cx0 + (cx1 - cx0 - 1) // 2
            cv.hline(lx, lx + 1, ry0 + 1, P("kinari", 5))
            # Gleaming 1px brass ring pull below
            cv.px(lx, ry1, P("yellow", 4))

    # Solid darkwood feet (y=30)
    cv.fill(4, 30, 7, 30, out)
    cv.fill(22, 30, 25, 30, out)
    cv.fill(40, 30, 43, 30, out)

    # --- Prop 1: Herb Chopping Board, Fresh Leaves & Sliced Roots (x=4..14, y=8..13) ---
    cv.frame(4, 8, 14, 13, P("cha", 2))
    cv.fill(5, 9, 13, 12, P("cha", 6))
    cv.hline(5, 13, 9, P("cha", 7))
    # Chopped medicinal green herbs
    cv.fill(5, 10, 8, 11, P("foliage", 4))
    cv.px(6, 9, P("foliage", 5))
    cv.px(7, 10, P("moss", 5))
    # Sliced dried ginseng/ginger roots
    cv.px(9, 10, P("yellow", 5))
    cv.px(10, 11, P("straw", 5))
    cv.px(10, 9, P("yellow", 4))
    # Small herb knife resting on board right
    cv.vline(12, 9, 11, P("steel", 6))
    cv.px(12, 12, P("darkwood", 1))

    # --- Prop 2: Stone Mortar & Pestle (x=16..21, y=7..13) ---
    # Pestle protruding top-right
    cv.line(19, 9, 21, 7, P("stone", 6))
    cv.px(21, 8, P("stone", 4))
    # Heavy stone mortar bowl
    cv.hline(17, 20, 9, P("stone", 5))
    cv.hline(18, 19, 9, P("foliage", 4))  # crushed green herb inside
    cv.fill(16, 10, 21, 12, P("stone", 4))
    cv.vline(16, 10, 12, P("stone", 5))
    cv.vline(21, 10, 12, P("stone", 2))
    cv.hline(17, 20, 13, P("stone", 1))

    # --- Prop 3: Folded Paper Herb Packets (약첩) & Jujube Jar (x=23..32, y=7..13) ---
    for px0, py0 in ((23, 9), (26, 10)):
        cv.fill(px0, py0, px0 + 2, py0 + 2, P("kinari", 5))
        cv.px(px0 + 2, py0 + 2, P("straw", 4))
        # Red cotton twine cross tie
        cv.px(px0 + 1, py0, P("red", 3))
        cv.hline(px0, px0 + 2, py0 + 1, P("red", 3))
        cv.px(px0 + 1, py0 + 2, P("red", 3))
    # Glass jar of dried red jujubes (x=30..32, y=7..12)
    cv.hline(30, 32, 7, P("cedar", 3))
    cv.fill(30, 8, 32, 12, P("brick", 3))
    cv.px(30, 8, P("glass", 6))
    cv.px(31, 9, P("brick", 5))
    cv.px(30, 10, P("brick", 4))

    # --- Prop 4: Traditional Clay Decoction Pot on Charcoal Brazier (약탕기, x=34..43, y=2..14) ---
    # Charcoal clay brazier base (x=35..41, y=11..14)
    cv.frame(35, 11, 41, 14, P("ibushi", 1))
    cv.fill(36, 11, 40, 13, P("ibushi", 3))
    # Glowing warm embers in brazier air-vent
    cv.px(37, 12, P("orange", 5))
    cv.px(38, 12, P("red", 4))
    cv.px(39, 12, P("orange", 4))
    # Bulbous glazed terracotta decoction pot (x=35..41, y=4..10)
    cv.frame(35, 5, 41, 10, P("brick", 0))
    cv.fill(36, 5, 40, 9, P("brick", 3))
    cv.fill(36, 6, 38, 8, P("cha", 4))
    cv.px(36, 6, P("orange", 5))  # ceramic glaze highlight
    cv.px(37, 6, P("orange", 4))
    # Pot pouring spout on left & loop handle on right
    cv.px(34, 6, P("brick", 4))
    cv.px(34, 7, P("brick", 1))
    cv.px(42, 6, P("brick", 3))
    cv.px(43, 7, P("brick", 2))
    cv.px(42, 8, P("brick", 1))
    # Domed clay lid & top knob (y=2..4)
    cv.hline(36, 40, 4, P("cha", 5))
    cv.hline(37, 39, 3, P("brick", 4))
    cv.hline(37, 38, 2, P("orange", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. fm-w03-cln-screen.png (48x32) — 진료실 하얀 천 3단 접이식 칸막이
# ---------------------------------------------------------------------------
def draw_cln_screen(P: LockedPalette) -> Image.Image:
    cv = Canvas(48, 32)
    out = P("wood", 1)        # #30222b
    wd_hi = P("cha", 7)       # #e8c890
    wd_lt = P("cedar", 6)     # #d7cabe
    wd_md = P("cha", 5)       # #b47a4c
    wd_sh = P("cedar", 3)     # #8a746c
    wd_dk = P("wood", 3)      # #594242

    cl_hi = P("white", 6)     # #f7faff
    cl_lt = P("cream", 6)     # #f1f3f5
    cl_md = P("cream", 5)     # #e6e8eb
    cl_pleat = P("cream", 4)  # #d3d6da

    sh_lt = P("coolwhite", 4) # #d9e3ed
    sh_md = P("coolwhite", 3) # #c1cbd7
    sh_pleat = P("coolwhite", 2)

    def _draw_angled_panel(
        x0: int,
        x1: int,
        y_left: int,
        y_right: int,
        height: int,
        lit: bool,
    ) -> None:
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            yt = round(y_left + t * (y_right - y_left))
            yb = yt + height
            is_stile = (x <= x0 + 1) or (x >= x1 - 1)
            # Top & bottom outline
            cv.px(x, yt, out)
            cv.px(x, yb, out)
            # 2px 3/4 top rail bevel + front rail
            cv.px(x, yt + 1, wd_hi if lit else wd_lt)
            cv.px(x, yt + 2, wd_md if lit else wd_sh)
            # Bottom wooden rail
            cv.px(x, yb - 2, wd_md if lit else wd_sh)
            cv.px(x, yb - 1, wd_sh if lit else wd_dk)

            if is_stile:
                if x == x0 or x == x1:
                    cv.vline(x, yt, yb, out)
                else:
                    stile_col = wd_lt if (lit and x == x0 + 1) else (wd_md if lit else wd_sh)
                    cv.vline(x, yt + 2, yb - 2, stile_col)
            else:
                # Linen fabric interior
                y_cloth0 = yt + 3
                y_cloth1 = yb - 3
                rel_x = x - (x0 + 2)
                if lit:
                    base = cl_hi if rel_x <= 1 else cl_lt
                    if rel_x in (2, 5, 7):
                        base = cl_pleat
                    elif rel_x in (3, 6):
                        base = cl_md
                else:
                    base = sh_lt
                    if rel_x in (2, 5, 7):
                        base = sh_pleat
                    elif rel_x in (3, 6):
                        base = sh_md
                cv.vline(x, y_cloth0, y_cloth1, base)
                # Top inner frame shadow
                cv.px(x, y_cloth0, cl_pleat if lit else sh_pleat)
                # Woven sage-green clinic header & footer band on linen
                cv.px(x, y_cloth0 + 2, P("moss", 4) if lit else P("moss", 3))
                cv.px(x, y_cloth0 + 3, P("moss", 3) if lit else P("moss", 2))
                cv.px(x, y_cloth1 - 2, P("moss", 3) if lit else P("moss", 2))

    # Draw 3 zig-zag hinged panels in 3/4 space:
    # Panel 1 (Left, forward-angled: y=2 -> y=4)
    _draw_angled_panel(4, 17, 2, 4, 23, lit=True)
    # Panel 2 (Center, receding back-angled: y=4 -> y=2)
    _draw_angled_panel(17, 30, 4, 2, 23, lit=False)
    # Panel 3 (Right, forward-angled: y=2 -> y=4)
    _draw_angled_panel(30, 43, 2, 4, 23, lit=True)

    # Small sage clinic cross motif centered on Panels 1 & 3
    for cx, cy in ((11, 14), (37, 14)):
        cv.px(cx, cy - 1, P("moss", 3))
        cv.hline(cx - 1, cx + 1, cy, P("moss", 3))
        cv.px(cx, cy + 1, P("moss", 3))

    # Brass double-action hinges between panels
    for hx in (17, 30):
        for hy in (9, 21):
            cv.px(hx, hy, P("yellow", 5))
            cv.px(hx, hy + 1, P("cha", 5))

    # 3/4 Splayed wooden trestle stabilizer feet on floor plane (y=25..30)
    # Outer left foot (y=25..28)
    cv.fill(3, 26, 6, 28, out)
    cv.hline(4, 5, 27, wd_md)
    # Front-jutting hinge 1 foot (x=15..19, y=27..30)
    cv.fill(15, 28, 19, 30, out)
    cv.hline(16, 18, 28, wd_hi)
    cv.hline(16, 18, 29, wd_md)
    # Rear-jutting hinge 2 foot (x=28..32, y=25..28)
    cv.fill(28, 26, 32, 28, out)
    cv.hline(29, 31, 27, wd_sh)
    # Outer right front foot (x=41..45, y=27..30)
    cv.fill(41, 28, 44, 30, out)
    cv.hline(42, 43, 28, wd_lt)
    cv.hline(42, 43, 29, wd_md)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. fm-w03-cln-wait.png (48x32) — 진료소 대기실 잡지·화분 원목 의자
# ---------------------------------------------------------------------------
def draw_cln_wait(P: LockedPalette) -> Image.Image:
    cv = Canvas(48, 32)
    out = P("wood", 0)        # #1d151e
    out_md = P("wood", 1)     # #30222b
    oak_hi = P("cha", 7)      # #e8c890
    oak_lt = P("cha", 6)      # #d0a068
    oak_md = P("cha", 5)      # #b47a4c
    oak_sh = P("cha", 4)      # #95593f
    oak_dk = P("cha", 3)      # #77423a

    # --- Left/Center: Cozy 2-Seater Oak Waiting Bench (x=2..30, y=7..30) ---
    # Rear legs & stretcher
    cv.hline(5, 27, 26, P("wood", 3))
    cv.fill(5, 24, 6, 28, out_md)
    cv.fill(26, 24, 27, 28, out_md)

    # Backrest top 3/4 rail (x=3..29, y=7..9)
    cv.frame(3, 7, 29, 16, out)
    cv.hline(4, 28, 8, oak_hi)
    cv.hline(4, 28, 9, oak_md)
    # Vertical slatted oak backrest (y=10..15)
    cv.fill(4, 10, 28, 15, P("wood", 2))
    for sx in range(5, 28, 3):
        cv.vline(sx, 10, 15, oak_lt)
        cv.vline(sx + 1, 10, 15, oak_md)

    # Sage-green padded seat cushion (x=4..28, y=16..21)
    cv.hline(4, 28, 16, P("moss", 5))
    cv.fill(4, 17, 28, 19, P("moss", 4))
    cv.vline(4, 16, 19, P("moss", 5))
    # Center seat seam & tufted buttons
    cv.vline(16, 16, 21, P("moss", 2))
    cv.px(10, 18, P("moss", 2))
    cv.px(22, 18, P("moss", 2))
    # Cushion front thickness (y=20..21)
    cv.hline(4, 28, 20, P("moss", 3))
    cv.hline(4, 28, 21, P("moss", 1))

    # Wooden front seat apron (y=22..23)
    cv.hline(4, 28, 22, oak_md)
    cv.hline(4, 28, 23, out)

    # Left & Right 3/4 Oak Armrests + Front Legs (x=2..4 and x=28..30, y=13..30)
    for ax in (2, 28):
        cv.frame(ax, 13, ax + 2, 16, out)
        cv.px(ax + 1, 14, oak_hi)
        cv.px(ax + 1, 15, oak_md)
        cv.frame(ax, 17, ax + 2, 30, out)
        cv.vline(ax + 1, 17, 29, oak_lt if ax == 2 else oak_md)

    # --- Right: Small Oak Magazine Side Table & Potted Fern (x=32..45, y=3..30) ---
    # Lower table legs & magazine rack shelf (y=20..30)
    for lx in (33, 43):
        cv.frame(lx, 20, lx + 1, 30, out)
        cv.vline(lx, 21, 29, oak_md)
    # Lower magazine shelf (x=34..43, y=25..27)
    cv.hline(34, 43, 26, oak_md)
    cv.hline(34, 43, 27, out)
    # Stacked colorful waiting-room magazines on lower shelf (y=23..25)
    cv.hline(35, 39, 25, P("red", 3))
    cv.hline(36, 40, 24, P("kinari", 5))
    cv.hline(38, 42, 25, P("yellow", 4))

    # 3/4 Tabletop (x=32..45, y=14..20)
    cv.frame(32, 14, 45, 20, out)
    cv.fill(33, 15, 44, 18, oak_lt)
    cv.hline(33, 44, 15, oak_hi)
    cv.vline(33, 15, 18, oak_hi)
    cv.hline(33, 44, 19, oak_sh)

    # Health magazine fanned on tabletop left (x=33..37, y=15..18)
    cv.fill(34, 15, 37, 18, P("blue", 4))
    cv.hline(34, 36, 15, P("white", 6))
    cv.px(35, 17, P("blue", 5))

    # Terracotta pot on tabletop right (x=38..43, y=11..17)
    cv.frame(38, 11, 43, 13, P("brick", 1))
    cv.hline(39, 42, 11, P("soil", 1))
    cv.hline(39, 42, 12, P("orange", 4))
    cv.frame(39, 13, 42, 17, P("brick", 1))
    cv.fill(39, 13, 41, 16, P("orange", 3))
    cv.vline(39, 13, 16, P("orange", 4))
    cv.vline(42, 13, 16, P("brick", 2))

    # Lush arching Boston fern fronds (x=34..45, y=3..11)
    f_dk = P("foliage", 2)
    f_md = P("foliage", 4)
    f_lt = P("foliage", 5)
    f_hi = P("foliage", 6)

    # Dense leafy center crown
    cv.fill(38, 8, 42, 10, f_dk)
    cv.fill(39, 7, 41, 9, f_md)
    # Left-arching fronds
    for fx, fy, fc in (
        (37, 9, f_md), (36, 8, f_lt), (35, 8, f_hi), (34, 9, f_lt),
        (38, 7, f_lt), (37, 6, f_hi), (36, 6, f_lt), (35, 7, f_md),
    ):
        cv.px(fx, fy, fc)
    # Top-arching fronds
    for fx, fy, fc in (
        (39, 6, f_lt), (38, 5, f_hi), (38, 4, f_lt),
        (40, 6, f_md), (40, 5, f_lt), (41, 4, f_hi), (41, 3, f_lt), (42, 3, f_hi),
    ):
        cv.px(fx, fy, fc)
    # Right-arching fronds
    for fx, fy, fc in (
        (42, 8, f_lt), (43, 7, f_hi), (44, 7, f_lt), (45, 8, f_md),
        (42, 6, f_md), (43, 5, f_lt), (44, 5, f_hi), (43, 9, f_md), (44, 10, f_dk),
    ):
        cv.px(fx, fy, fc)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. fm-w03-cln-chart.png (32x32) — 진료소 벽면 시력검사표·인체도
# ---------------------------------------------------------------------------
def draw_cln_chart(P: LockedPalette) -> Image.Image:
    cv = Canvas(32, 32)
    out = P("wood", 1)        # #30222b
    fr_hi = P("cha", 7)       # #e8c890
    fr_lt = P("cha", 5)       # #b47a4c
    fr_sh = P("wood", 3)      # #594242

    # --- Left Frame: Vintage Snellen Eye-Test Wall Chart (x=2..15, y=2..25) ---
    # Brass nail & hanging wire peak
    cv.px(8, 2, P("yellow", 5))
    cv.px(7, 3, P("stone", 2))
    cv.px(9, 3, P("stone", 2))
    # 3/4 Wooden frame with 2px visible top thickness (y=4..5)
    cv.frame(2, 4, 15, 25, out)
    cv.hline(3, 14, 4, fr_hi)
    cv.hline(3, 14, 5, fr_lt)
    cv.vline(3, 5, 24, fr_lt)
    cv.vline(14, 5, 24, fr_sh)
    cv.hline(3, 14, 24, fr_sh)

    # Crisp off-white chart paper (x=4..13, y=6..23)
    cv.fill(4, 6, 13, 23, P("kinari", 5))
    cv.hline(4, 13, 6, P("kinari", 3))  # recessed top frame shadow

    # Snellen Eye-Chart Optotype Pyramid:
    ink1 = P("ink", 1)
    ink2 = P("ink", 2)
    # Row 1: Big bold top 'E' (x=7..10, y=7..10)
    cv.vline(7, 7, 10, ink1)
    cv.hline(7, 10, 7, ink1)
    cv.hline(7, 9, 9, ink1)
    cv.hline(7, 10, 10, ink1)
    # Row 2: Two medium optotypes (y=12..14)
    cv.fill(5, 12, 6, 14, ink2)
    cv.px(6, 13, P("kinari", 5))
    cv.fill(10, 12, 11, 14, ink2)
    cv.px(10, 13, P("kinari", 5))
    # Red 20/30 acuity bar (y=16)
    cv.hline(5, 12, 16, P("red", 3))
    # Row 3: Three smaller optotypes (y=17..18)
    for ox in (5, 8, 11):
        cv.px(ox, 17, P("stone", 1))
        cv.px(ox + 1, 18, P("stone", 2))
        cv.px(ox, 18, P("stone", 2))
    # Green 20/20 acuity bar (y=20)
    cv.hline(5, 12, 20, P("green", 3))
    # Row 4: Four tiny 1px test marks (y=22)
    for ox in (5, 7, 9, 11):
        cv.px(ox, 22, P("stone", 2))

    # --- Right Frame: Anatomical & Botanical Medicinal Chart (x=17..30, y=2..25) ---
    cv.px(23, 2, P("yellow", 5))
    cv.px(22, 3, P("stone", 2))
    cv.px(24, 3, P("stone", 2))
    cv.frame(17, 4, 30, 25, out)
    cv.hline(18, 29, 4, fr_hi)
    cv.hline(18, 29, 5, fr_lt)
    cv.vline(18, 5, 24, fr_lt)
    cv.vline(29, 5, 24, fr_sh)
    cv.hline(18, 29, 24, fr_sh)

    # Warm vintage parchment paper (x=19..28, y=6..23)
    cv.fill(19, 6, 28, 23, P("straw", 5))
    cv.hline(19, 28, 6, P("straw", 3))

    # Anatomical human torso & organ meridian diagram (x=20..24, y=8..16)
    cv.fill(21, 8, 22, 9, P("orange", 4))     # head
    cv.hline(20, 23, 11, P("orange", 4))      # shoulders
    cv.fill(20, 12, 23, 16, P("orange", 3))   # torso silhouette
    cv.px(21, 12, P("brick", 4))              # lungs
    cv.px(22, 12, P("brick", 4))
    cv.px(22, 13, P("red", 3))                # heart
    cv.vline(21, 14, 16, P("blue", 3))        # meridian / vessel line
    # Callout annotation ticks on right
    for cy in (9, 12, 15):
        cv.hline(25, 27, cy, P("stone", 2))

    # Botanical medicinal herb inset at bottom of right chart (x=20..27, y=18..22)
    cv.hline(20, 27, 17, P("straw", 3))
    cv.vline(23, 19, 22, P("foliage", 3))
    cv.px(22, 19, P("foliage", 5))
    cv.px(24, 20, P("foliage", 5))
    cv.px(21, 21, P("foliage", 4))
    cv.px(23, 18, P("pink", 3))  # medicinal blossom
    cv.hline(25, 27, 21, P("stone", 2))

    # --- Bottom 3/4 Protruding Wooden Wall-Rail & Doctor's Pointer Stick (x=2..30, y=27..30) ---
    cv.frame(2, 27, 30, 30, out)
    cv.hline(3, 29, 28, fr_hi)
    cv.hline(3, 29, 29, fr_lt)
    # Slender wooden exam pointer rod with brass ferrule & red tip resting on ledge
    cv.px(6, 27, P("yellow", 5))
    cv.hline(7, 24, 27, P("cedar", 6))
    cv.px(25, 27, P("red", 3))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. fm-w03-cln-cage.png (32x32) — 동물병원 회복실 아늑한 반려동물 장
# ---------------------------------------------------------------------------
def draw_cln_cage(P: LockedPalette) -> Image.Image:
    cv = Canvas(32, 32)
    out = P("stone", 1)       # #3b424b
    w_hi = P("white", 6)      # #f7faff
    w_lt = P("white", 5)      # #eaeff6
    w_md = P("white", 4)      # #dce2ea
    cw_md = P("coolwhite", 3) # #c1cbd7
    cw_sh = P("coolwhite", 2) # #a2adba
    cw_dk = P("coolwhite", 1) # #7e8a98

    # 3/4 Top white-enamel kennel roof housing (x=2..29, y=4..10)
    cv.frame(2, 4, 29, 10, out)
    cv.fill(3, 5, 28, 8, w_lt)
    cv.hline(3, 27, 5, w_hi)
    cv.vline(3, 5, 8, w_hi)
    # Molded top front overhang
    cv.hline(3, 28, 9, w_hi)
    cv.hline(3, 28, 10, cw_md)

    # Cozy supplies resting on top of kennel (y=2..7):
    # Left: Folded pastel-pink towel (x=5..12, y=2..6)
    cv.frame(5, 2, 12, 6, P("pink", 2))
    cv.hline(6, 11, 3, P("pink", 5))
    cv.fill(6, 4, 11, 5, P("pink", 4))
    # Right: Green pet recovery clipboard (x=18..25, y=3..7)
    cv.frame(18, 3, 25, 7, P("wood", 2))
    cv.fill(19, 4, 24, 6, P("kinari", 5))
    cv.hline(20, 23, 4, P("steel", 5))
    cv.px(20, 5, P("green", 3))
    cv.hline(22, 23, 5, P("stone", 2))

    # Main kennel body & base plinth (x=2..29, y=11..30)
    cv.frame(2, 11, 29, 29, out)
    cv.fill(3, 11, 28, 28, w_lt)
    cv.vline(3, 11, 28, w_hi)
    cv.vline(28, 11, 28, cw_md)

    # Right side: Ventilation & Pet ID card panel (x=22..27, y=11..26)
    cv.vline(22, 11, 26, cw_sh)
    cv.fill(23, 12, 27, 26, w_md)
    # Clip-on patient ID card with cute blue heart/paw (x=23..26, y=12..16)
    cv.fill(24, 12, 26, 16, P("kinari", 5))
    cv.px(25, 12, P("steel", 4))
    cv.px(25, 14, P("blue", 4))
    cv.px(24, 15, P("stone", 3))
    cv.px(26, 15, P("stone", 3))
    # Louvered vents & warm green status badge
    for vy in (19, 21, 23):
        cv.hline(24, 26, vy, cw_dk)
    cv.px(25, 25, P("green", 4))

    # Main recessed kennel recovery bay (x=5..21, y=11..26)
    cv.frame(4, 11, 21, 26, cw_dk)
    # Shaded clean interior walls (y=12..18)
    cv.fill(5, 12, 20, 18, cw_sh)
    cv.hline(5, 20, 12, cw_dk)
    cv.vline(5, 12, 18, cw_dk)

    # Plush quilted sky-blue blanket lining kennel floor (x=5..20, y=18..25)
    bl_hi = P("blue", 5)  # #a0c0e0
    bl_md = P("blue", 4)  # #6c98cc
    bl_sh = P("blue", 3)  # #4470b0
    bl_dk = P("blue", 2)  # #2c4c90

    cv.fill(5, 19, 20, 25, bl_md)
    cv.hline(5, 20, 19, bl_hi)
    # Rolled soft blue bolster cushion on left side of bay (x=5..10, y=17..23)
    cv.fill(6, 17, 10, 22, bl_hi)
    cv.hline(6, 9, 17, w_hi)
    cv.vline(10, 18, 22, bl_sh)
    cv.hline(6, 10, 23, bl_sh)
    # Quilt stitch lines
    cv.line(12, 20, 14, 24, bl_sh)
    cv.hline(5, 20, 25, bl_dk)

    # Cheerful coral-red ceramic water bowl filled with fresh water (x=15..19, y=21..24)
    cv.hline(16, 19, 21, P("red", 4))
    cv.fill(15, 22, 19, 24, P("red", 3))
    cv.hline(16, 18, 22, P("glass", 5))
    cv.px(16, 22, P("glass", 6))  # sparkling water highlight
    cv.hline(16, 18, 24, P("red", 2))

    # Crisp stainless wire-grille front door (wide 3px spacing so interior reads clearly!)
    bar_hi = P("steel", 6)
    bar_md = P("steel", 5)
    cv.hline(5, 20, 11, bar_hi)
    cv.hline(5, 20, 26, bar_md)
    for bx in (8, 12, 16):
        cv.vline(bx, 12, 19, bar_hi)
        cv.vline(bx, 20, 25, bar_md)
    # Horizontal mid stiffening wire & brass safety slide-latch
    cv.hline(5, 20, 18, bar_md)
    cv.fill(20, 17, 21, 19, P("yellow", 4))
    cv.px(20, 18, P("yellow", 5))

    # Base plinth & dark slate feet (y=27..30)
    cv.hline(3, 28, 27, w_hi)
    cv.hline(3, 28, 28, cw_md)
    cv.fill(3, 30, 6, 30, out)
    cv.fill(25, 30, 28, 30, out)

    return cv.to_image()


# ---------------------------------------------------------------------------
# Manifest & 5x2 Contact Sheet (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, Callable[[LockedPalette], Image.Image]]] = [
    ("fm-w03-cln-bed.png", 48, 32, draw_cln_bed),
    ("fm-w03-cln-cab.png", 32, 48, draw_cln_cab),
    ("fm-w03-cln-desk.png", 48, 32, draw_cln_desk),
    ("fm-w03-cln-vet.png", 48, 32, draw_cln_vet),
    ("fm-w03-cln-scale.png", 16, 48, draw_cln_scale),
    ("fm-w03-cln-herb.png", 48, 32, draw_cln_herb),
    ("fm-w03-cln-screen.png", 48, 32, draw_cln_screen),
    ("fm-w03-cln-wait.png", 48, 32, draw_cln_wait),
    ("fm-w03-cln-chart.png", 32, 32, draw_cln_chart),
    ("fm-w03-cln-cage.png", 32, 32, draw_cln_cage),
]


def build_preview_4x(saved_paths: list[Path], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 236, 236
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 31, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(saved_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Stage card with checkerboard floor tile cue
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(40, 46, 58, 255), outline=(72, 82, 100, 255))
        for cy in range(sy0 + 2, sy1 - 1, 16):
            for cx in range(sx0 + 2, sx1 - 1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 2), min(cy + 15, sy1 - 2)],
                        fill=(46, 53, 66, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(232, 238, 248, 255))

        # 4x NEAREST main render centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2 - 6
        sheet.alpha_composite(im4, (px, py))

        # 1x true-scale inset in bottom-right corner of cell
        ix1, iy1 = sx1 - 5, sy1 - 5
        ix0, iy0 = ix1 - (w + 10), iy1 - (h + 10)
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(28, 33, 43, 255), outline=(96, 108, 128, 255))
        sheet.alpha_composite(im, (ix0 + 5, iy0 + 5))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    pal = LockedPalette(PALETTE_PATH)
    saved: list[Path] = []

    for filename, exp_w, exp_h, fn in ITEMS:
        im = fn(pal)
        if im.size != (exp_w, exp_h):
            raise AssertionError(f"{filename}: expected {exp_w}x{exp_h}, got {im.size}")
        out_p = PIECES_DIR / filename
        im.save(out_p)
        saved.append(out_p)

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(saved, preview_path)
    print(f"Generated {len(saved)} pieces -> {PIECES_DIR}")
    print(f"Generated 4x+1x preview -> {preview_path}")


if __name__ == "__main__":
    main()
