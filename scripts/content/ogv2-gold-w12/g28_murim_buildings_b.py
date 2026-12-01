#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G28) — Murim-Wuxia Sect Buildings B & River Ferry Dock.

Handcrafted 3/4 East Asian / Jianghu pixel-art generator strictly locked to
`palettes/murim-wuxia.json` with zero pure-black pixels (`#000000`), material-colored
`[0]` ramp outlines (`kawara[0]`, `wood[0]`, `teal[0]`, `midori[0]`, `stone[0]`,
`aka[0]`, `yellow[0]`), genuine stroke-by-stroke carved Hanja & Bagua trigram
emblems (zero fake 3x3 squiggles), sweeping upturned 3/4 flying eaves (`비첨`),
and rich illuminated interior/surface storytelling.

Generates ONLY these 4 sprites:
  1. mu-w12-herb-drying-pavilion.png (6x6 =  96x96px)  — 약왕곡 약초 건조 정자 공방
  2. mu-w12-river-ferry-dock.png     (6x4 =  96x64px)  — 강호 나루터 목조 선착장 (서측 안벽 밀착·투명 수면)
  3. mu-w12-sutra-pagoda.png         (6x9 = 96x144px)  — 장경각 삼층 목탑
  4. mu-w12-alchemy-furnace-hall.png (6x6 =  96x96px)  — 단약방 팔괘 연단전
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "_stage_g28"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with ramp-aware shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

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

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, max(floor_idx, idx - steps))

    def brighten(self, x: int, y: int, steps: int = 1) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, idx + steps)

    def darken_rect(
        self, x0: int, y0: int, x1: int, y1: int, steps: int = 1, floor_idx: int = 0
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.darken(x, y, steps=steps, floor_idx=floor_idx)

    def ground_shadow_box(
        self, x0: int, y0: int, x1: int, y1: int, shift_x: int = 3, shift_y: int = 2
    ) -> None:
        """Soft 2-tone bottom-right contact shadow on transparent ground pixels."""
        inner = C("pavement", 0)
        outer = C("pavement", 1)
        for y in range(y0, y1 + shift_y + 1):
            for x in range(x0 - 1, x1 + shift_x + 1):
                if (x in (x0 - 1, x1 + shift_x)) and (y in (y0, y1 + shift_y)):
                    continue
                is_edge = (
                    x <= x0
                    or x >= x1 + shift_x - 1
                    or y >= y1 + shift_y - 1
                )
                self.p_under(x, y, outer if is_edge else inner)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        img.putdata(flat)
        img.save(path, format="PNG")


# ==============================================================================
# Shared Authentic Murim Architectural & Calligraphic Helpers
# ==============================================================================

def draw_medicine_gourd_ginseng_plaque(cv: Canvas) -> None:
    """Jade Medicine Gourd & 5-Leaf Ginseng Plaque Emblem (`x=34..61, y=28..40`)."""
    cv.rect(34, 28, 61, 40, C("wood", 0))
    cv.rect(35, 29, 60, 39, C("cha", 5))
    cv.hline(35, 60, 29, C("orange", 5))
    cv.vline(35, 29, 39, C("orange", 4))
    cv.p(35, 29, C("orange", 5))
    cv.p(60, 29, C("orange", 5))
    cv.p(35, 39, C("orange", 4))
    cv.p(60, 39, C("cha", 4))
    cv.rect(36, 30, 59, 38, C("darkwood", 0))

    # Inner field: x=36..59 (24px), y=30..38 (9px)
    rows = [
        "...yy........F..G..F....",  # y=30: gold gourd cork + 3 upper ginseng leaflet tips
        "..tWTt......fFF.G.FFf...",  # y=31: upper jade gourd bulb + 5-leaflet ginseng fan
        "...tTd.....fFFFGFFFFf...",  # y=32: gourd neck + lush emerald-jade ginseng canopy
        "..rRRRr.....ffFGGGFff...",  # y=33: crimson waist tie + leaflet base
        ".tWTTTt.......rYYYr.....",  # y=34: lower celadon-jade gourd shoulder + scarlet ginseng berries!
        ".tTTTTTd.......cYc......",  # y=35: luminous jade belly + pale ginseng crown (`뇌두`)
        ".tTTTTTd.......cYc......",  # y=36: lower jade belly + golden-cream taproot
        "..tTTTd.......c..c......",  # y=37: gourd base + forked ginseng root legs
        "...ddd.......c....c.....",  # y=38: shadow + root tips
    ]
    legend = {
        "W": C("white", 6),
        "T": C("teal", 4),
        "t": C("teal", 5),
        "d": C("teal", 2),
        "Y": C("orange", 5),
        "y": C("orange", 4),
        "R": C("red", 4),
        "r": C("red", 3),
        "F": C("foliage", 6),
        "f": C("foliage", 4),
        "G": C("green", 5),
        "c": C("cha", 7),
    }
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in legend:
                cv.p(36 + dx, 30 + dy, legend[ch])


def draw_ferry_wave_oar_plaque(cv: Canvas) -> None:
    """Carved Ferry Plaque with Diagonal Wooden Oar & Curling River Waves (`x=17..31, y=7..16`)."""
    cv.rect(17, 7, 31, 16, C("wood", 0))
    cv.hline(17, 31, 7, C("cedar", 4))
    cv.rect(18, 8, 30, 15, C("darkwood", 0))
    cv.hline(18, 30, 8, C("cha", 5))
    # Inner 11x7 field (x=19..29, y=9..15): Ferryman's Oar crossing Curling White/Celadon Waves
    rows = [
        "........yY.",  # y=9: T-grip oar handle top-right
        ".......yG..",  # y=10: oar shaft
        "..WW..yG...",  # y=11: curling wave foam crest + oar shaft
        ".WTtYyG.WW.",  # y=12: wave crest + oar throat + 2nd wave crest
        "..yyGGtWTt.",  # y=13: wide flared golden-cedar oar blade dipping into wave!
        ".tyyGTtttT.",  # y=14: oar blade tip + rolling celadon river swell
        "ttttddttdd.",  # y=15: deep river wave trough
    ]
    legend = {
        "Y": C("orange", 5),
        "y": C("cha", 7),
        "G": C("cha", 5),
        "W": C("white", 6),
        "T": C("glass", 6),
        "t": C("teal", 4),
        "d": C("teal", 2),
    }
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in legend:
                cv.p(19 + dx, 9 + dy, legend[ch])


def draw_pagoda_dharma_lotus_plaque(cv: Canvas) -> None:
    """1F Royal-Indigo & Gold Plaque bearing Sacred Dharma Wheel & Twin Lotuses (`x=30..65, y=96..109`)."""
    cv.rect(30, 96, 65, 109, C("wood", 0))
    cv.rect(31, 97, 64, 108, C("cha", 5))
    cv.hline(31, 64, 97, C("orange", 5))
    cv.vline(31, 97, 108, C("orange", 4))
    cv.hline(31, 64, 108, C("cha", 3))
    cv.p(31, 97, C("orange", 5))
    cv.p(64, 97, C("orange", 5))
    cv.rect(32, 98, 63, 107, C("navy", 0))
    cv.hline(32, 63, 98, C("navy", 1))

    # Inner 32x10 field (x=32..63, y=98..107): Twin Sacred Lotuses flanking 8-Spoked Golden Dharma Wheel
    rows = [
        "..............yYYy..............",  # y=98: top Dharma finial spokes
        "....W......y.yGGGGy.y......W....",  # y=99: lotus buds + wheel outer rim & diagonal spokes
        "..pPWPp.....yGyYYyGg.....pPWPp..",  # y=100: blooming pink-white lotus crowns + wheel spokes
        ".pPRYRPp...yGYy..yYGg...pPRYRPp.",  # y=101: lotus golden hearts + wheel rim
        "..pPRPp...YGGyYYYYyGGY...pPRPp..",  # y=102: horizontal wheel axis & radiant golden hub
        ".fFPPPff..YGGyYYYYyGGg..ffPPPFf.",  # y=103: jade lotus leaves + golden hub
        "..ffFff....yGYy..yYGg....ffFff..",  # y=104: lotus leaf pads + lower wheel rim
        "............yGyYYyGg............",  # y=105: lower spokes
        "...........y.yGGGGg.g...........",  # y=106: lower wheel rim & diagonal finials
        "..............gggg..............",  # y=107: gilded base bevel
    ]
    legend = {
        "Y": C("orange", 5),
        "y": C("orange", 4),
        "G": C("cha", 6),
        "g": C("cha", 4),
        "W": C("white", 6),
        "P": C("pink", 5),
        "p": C("pink", 3),
        "R": C("red", 4),
        "F": C("teal", 5),
        "f": C("foliage", 4),
    }
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in legend:
                cv.p(32 + dx, 98 + dy, legend[ch])


def draw_bronze_wind_bell(cv: Canvas, cx: int, top_y: int) -> None:
    """Draw a delicate pagoda/pavilion corner bronze wind-bell (`풍경`) + fish clapper."""
    cv.p(cx, top_y, C("wood", 1))
    cv.p(cx, top_y + 1, C("yellow", 4))
    cv.hline(cx - 1, cx + 1, top_y + 2, C("yellow", 3))
    cv.p(cx - 1, top_y + 2, C("yellow", 5))
    cv.p(cx + 1, top_y + 2, C("yellow", 1))
    cv.hline(cx - 1, cx + 1, top_y + 3, C("yellow", 2))
    cv.p(cx - 1, top_y + 3, C("yellow", 4))
    cv.p(cx + 1, top_y + 3, C("yellow", 0))
    # Tiny crimson fish/leaf clapper swaying beneath
    cv.p(cx, top_y + 4, C("red", 4))
    cv.p(cx + 1, top_y + 4, C("red", 2))
    cv.p(cx, top_y + 5, C("yellow", 4))


def draw_vermilion_column(
    cv: Canvas, x0: int, y0: int, y1: int, width: int = 4, bronze_bands: bool = False
) -> None:
    """Sculpt a cylindrical vermilion lacquer pillar with carved granite lotus drum base."""
    base_top = y1 - 2
    # Carved stone drum plinth (`주초석`)
    cv.rect(x0 - 1, base_top, x0 + width, y1, C("stone", 3))
    cv.hline(x0 - 1, x0 + width, base_top, C("stone", 5))
    cv.p(x0 - 1, base_top, C("stone", 6))
    cv.p(x0 + width, base_top, C("stone", 1))
    cv.hline(x0 - 1, x0 + width, y1, C("stone", 0))
    cv.p(x0 - 1, base_top + 1, C("stone", 0))
    cv.p(x0 + width, base_top + 1, C("stone", 0))

    # Cylindrical lacquered shaft (`주칠 기둥`)
    for y in range(y0, base_top):
        if width == 4:
            cv.p(x0, y, C("aka", 1))
            cv.p(x0 + 1, y, C("red", 4) if y > y0 + 2 else C("aka", 2))
            cv.p(x0 + 2, y, C("red", 3) if y > y0 + 2 else C("aka", 1))
            cv.p(x0 + 3, y, C("aka", 0))
        else:
            cv.p(x0, y, C("red", 4) if y > y0 + 2 else C("aka", 2))
            cv.p(x0 + 1, y, C("red", 2))
            cv.p(x0 + 2, y, C("aka", 0))

    # Optional gilded bronze reinforcement collars
    if bronze_bands:
        for by in (y0 + 2, base_top - 2):
            if y0 <= by < base_top:
                cv.hline(x0, x0 + width - 1, by, C("yellow", 3))
                cv.p(x0, by, C("yellow", 5))
                cv.p(x0 + width - 1, by, C("yellow", 0))


def draw_ashlar_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    mossy: bool = True,
    seed: int = 11,
) -> None:
    """Render a dressed bluestone/granite ashlar foundation (`기단`) with top coping."""
    # Outer material-colored stone[0] contour
    cv.rect(x0, y0, x1, y1, C("stone", 0))
    # Sunlit top coping slab (`갑석`)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("stone", 6))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, C("stone", 4))
    cv.p(x1 - 1, y0 + 1, C("stone", 3))
    # Molded undercut beneath coping
    cv.hline(x0 + 1, x1 - 1, y0 + 3, C("flagstone", 1))

    # Staggered ashlar stone courses
    course_h = 4
    for y in range(y0 + 4, y1):
        rel_y = y - (y0 + 4)
        course = rel_y // course_h
        in_course = rel_y % course_h
        stagger = 6 if (course % 2 == 1) else 0
        for x in range(x0 + 1, x1):
            is_mortar = (in_course == course_h - 1) or ((x + stagger) % 12 == 0)
            east_shade = 1 if x > (x0 + x1) // 2 + 12 else 0
            if is_mortar:
                c = C("flagstone", max(1, 2 - east_shade))
            else:
                h = _hnoise(x // 4, course, seed)
                tone = 4 if in_course == 0 else 3
                if h > 195:
                    tone += 1
                elif h < 55:
                    tone -= 1
                tone = max(2, min(5, tone - east_shade))
                c = C("flagstone", tone) if (h & 1) else C("stone", tone)
                if mossy and y >= y1 - 3 and _hnoise(x, y, seed + 7) > 210:
                    c = C("moss", 2 if in_course > 1 else 3)
            cv.p(x, y, c)

    # Bottom plinth sill
    cv.hline(x0, x1, y1, C("stone", 0))


def draw_centered_stairs(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, steps: int = 5
) -> None:
    """Draw centered granite entrance stairs with carved `소매돌` cheek blocks."""
    cheek_w = 3
    # Left & right cheek blocks (`소매돌`)
    for side_x0, side_x1, lit in (
        (x0, x0 + cheek_w - 1, True),
        (x1 - cheek_w + 1, x1, False),
    ):
        for y in range(y0 - 1, y1 + 1):
            t = (y - (y0 - 1)) / max(1, (y1 - y0 + 1))
            for x in range(side_x0, side_x1 + 1):
                if x in (side_x0, side_x1) or y in (y0 - 1, y1):
                    cv.p(x, y, C("stone", 0))
                else:
                    tone = 6 if (y <= y0 + 1 and lit) else (5 if t < 0.4 else 3)
                    if not lit:
                        tone = max(2, tone - 1)
                    cv.p(x, y, C("stone", tone))
        # Carved scroll cap on top of cheek stone
        cv.hline(side_x0, side_x1, y0 - 1, C("stone", 0))
        cv.p(side_x0 + 1, y0, C("stone", 6 if lit else 5))

    # Stepped granite treads & risers
    sx0 = x0 + cheek_w
    sx1 = x1 - cheek_w
    total_h = y1 - y0 + 1
    for i in range(steps):
        ty0 = y0 + (i * total_h) // steps
        ty1 = y0 + ((i + 1) * total_h) // steps - 1
        if i == steps - 1:
            ty1 = y1
        for y in range(ty0, ty1 + 1):
            is_tread = y == ty0
            is_bottom = y == y1
            for x in range(sx0, sx1 + 1):
                east_dim = 1 if x > (sx0 + sx1) // 2 + 5 else 0
                if is_bottom:
                    cv.p(x, y, C("stone", 0))
                elif is_tread:
                    cv.p(x, y, C("stone", max(4, 6 - east_dim)))
                else:
                    cv.p(x, y, C("stone", max(2, 3 - east_dim)))


def draw_sweeping_pagoda_roof_tier(
    cv: Canvas,
    cx: float,
    y_top: int,
    y_eave: int,
    top_half_w: float,
    eave_half_w: float,
    ramp_main: str = "kawara",
    ramp_accent: str = "kawara",
    upturn_px: int = 4,
    ridge_ornament: bool = True,
    seed: int = 31,
) -> tuple[int, int]:
    """Sculpt a concave-flared 3/4 upturned East Asian roof tier with cylindrical tile ribs.

    Returns `(left_tip_x, right_tip_x)` for hanging corner wind-bells.
    """
    h = max(4, y_eave - y_top)
    left_tip_x = int(round(cx - eave_half_w))
    right_tip_x = int(round(cx + eave_half_w))

    for y in range(y_top - upturn_px, y_eave + 3):
        for x in range(0, cv.w):
            dx = x - cx
            adx = abs(dx)
            # Compute concave roof span at this y, or upturned wing profile near tips
            # Normal roof y-progress t in [0..1]
            t_raw = (y - y_top) / h
            # Concave flare curve: steeper near ridge, sweeping wide near eaves
            if -0.25 <= t_raw <= 1.25:
                t_clamped = max(0.0, min(1.0, t_raw))
                span_at_t = top_half_w + (eave_half_w - top_half_w) * (t_clamped ** 1.42)
            else:
                continue

            # Upturned flying eave curve (`비첨`): outer corners lift upward!
            wing_frac = max(0.0, (adx - (eave_half_w - 11.0)) / 11.0)
            lift = upturn_px * (wing_frac ** 1.75)

            # Effective vertical bounds at column x:
            # Find minimum y where roof begins for this adx
            if adx <= top_half_w:
                col_y_min = float(y_top)
            elif adx <= eave_half_w:
                norm_x = (adx - top_half_w) / max(1.0, eave_half_w - top_half_w)
                col_y_min = y_top + h * (norm_x ** (1.0 / 1.42)) - lift
            else:
                continue

            col_y_eave = y_eave - lift
            if y < int(round(col_y_min)) or y > int(round(col_y_eave)) + 1:
                continue

            y_min_i = int(round(col_y_min))
            y_max_i = int(round(col_y_eave)) + 1

            # Hip ridge diagonal (`추녀마루`) position at row y
            hip_x = top_half_w - 2.0 + (eave_half_w - top_half_w + 2.0) * max(
                0.0, min(1.0, (y + lift - y_top) / h)
            )
            dist_hip = abs(adx - hip_x)

            # Contour outline (`[0]` of roof material)
            is_outer_edge = (
                y == y_min_i
                or y == y_max_i
                or adx >= eave_half_w - 0.6
            )
            if is_outer_edge:
                cv.p(x, y, C(ramp_main, 0))
                continue

            # Drip-line round lotus end-tiles (`수막새` / `암막새`)
            if y == y_max_i - 1:
                rib = int(round(dx)) % 3 == 0
                lit = 1 if dx < 2 else 0
                if rib:
                    cv.p(x, y, C(ramp_accent, min(6, 4 + lit)))
                else:
                    cv.p(x, y, C(ramp_main, 1 + lit))
                continue

            # Diagonal hip rib (`추녀마루`)
            if dist_hip <= 1.25:
                tone = 6 if dx < 0 and dist_hip < 0.7 else (4 if dx < 0 else 3)
                cv.p(x, y, C(ramp_accent, tone))
                continue

            # Perspective-fanned cylindrical tile courses (`수키와` ribs fan subtly toward wide eaves!)
            prog_r = max(0.0, min(1.0, (y + lift - y_top) / h))
            fan_u = dx / (0.80 + 0.24 * prog_r)
            course_row = (y - y_top + int(round(lift * 0.5))) % 4
            is_rib = (int(math.floor(fan_u + 128.5)) % 3) == 0
            # Top-left directional sunlight across left hip, front slope, and right shaded hip
            if dx < -hip_x + 1:
                base_tone = 5  # sunlit west facet
            elif dx < -4:
                base_tone = 4  # sunlit left-front slope
            elif dx <= hip_x - 1:
                base_tone = 3  # right-front slope
            else:
                base_tone = 2  # shaded east hip facet

            tone = base_tone + (1 if is_rib else -1)
            if course_row == 3:
                tone -= 1  # horizontal tile overlap shadow
            elif course_row == 0 and is_rib:
                tone += 1  # sunlit tile lip highlight

            hn = _hnoise(x, y, seed)
            if hn > 236:
                tone += 1
            elif hn < 22:
                tone -= 1

            # Subtle mossy patina speck on older shaded crevices
            if hn == 128 and course_row == 3 and ramp_main == "kawara":
                cv.p(x, y, C("moss", 3 if dx < 0 else 2))
            else:
                cv.p(x, y, C(ramp_main, max(1, min(6, tone))))

    # Horizontal main ridge beam (`용마루`) & upturned `치미` finials
    if ridge_ornament:
        rx0 = int(round(cx - top_half_w))
        rx1 = int(round(cx + top_half_w))
        cv.hline(rx0, rx1, y_top - 1, C(ramp_accent, 0))
        cv.hline(rx0 + 1, rx1 - 1, y_top, C(ramp_accent, 6))
        cv.hline(rx0 + 1, rx1 - 1, y_top + 1, C(ramp_accent, 4))
        cv.hline(rx0 + 1, rx1 - 1, y_top + 2, C(ramp_accent, 1))
        for x in range(rx0 + 2, rx1 - 1, 3):
            cv.p(x, y_top, C(ramp_accent, 7 if len(R[ramp_accent]) > 7 else 5))
        # Left & right upturned dragon-tail `치미` finials
        for side_x, sgn in ((rx0, -1), (rx1, 1)):
            cv.vline(side_x, y_top - 3, y_top + 1, C(ramp_accent, 0))
            cv.vline(side_x - sgn, y_top - 2, y_top + 1, C(ramp_accent, 5 if sgn < 0 else 4))
            cv.p(side_x, y_top - 3, C("yellow", 4))
            cv.p(side_x - sgn, y_top - 3, C(ramp_accent, 0))

    return left_tip_x, right_tip_x


# ==============================================================================
# 1. mu-w12-herb-drying-pavilion.png (6x6 = 96x96px)
#    Medicine-King Valley Herb Pavilion (`약왕곡 약초 건조 정자 공방`)
# ==============================================================================

def build_herb_drying_pavilion() -> Canvas:
    cv = Canvas(96, 96)

    # 1. Soft 2-tone ground contact shadow
    cv.ground_shadow_box(7, 89, 89, 92, shift_x=3, shift_y=2)

    # 2. Dressed mountain-granite ashlar plinth (`기단`, y=78..91) & centered steps (dx=2..3)
    draw_ashlar_plinth(cv, 6, 78, 89, 91, mossy=True, seed=101)
    draw_centered_stairs(cv, 33, 78, 62, 92, steps=5)

    # 3. Timber Apothecary Hall Interior & Wing Walls (`y=39..77, x=9..86`)
    # Recessed interior backdrop behind open central apothecary doorway (`x=32..63`)
    cv.rect(10, 39, 85, 77, C("wood", 0))
    # Warm timber floor planks inside entrance hall (`y=69..77, x=32..63`)
    for y in range(69, 78):
        tone = 4 if (y % 2 == 0) else 3
        for x in range(32, 64):
            cv.p(x, y, C("floorwood", max(1, tone - (1 if x > 54 else 0))))
    cv.hline(32, 63, 77, C("wood", 1))

    # Deep warm interior shadow ceiling & back wall (`x=33..62, y=41..68`)
    cv.rect(33, 41, 62, 68, C("darkwood", 1))
    # Warm ceiling lantern glow inside apothecary
    for y in range(42, 50):
        for x in range(48, 59):
            d = math.hypot(x - 53.5, y - 45.0)
            if d < 2.2:
                cv.p(x, y, C("yellow", 5))
            elif d < 4.2:
                cv.p(x, y, C("orange", 4))
            elif d < 6.0:
                cv.p(x, y, C("darkwood", 3))

    # Iconic Multi-Drawer Apothecary Cabinet (`百子櫃 / 백자장`, x=36..58, y=45..67)
    cv.rect(36, 45, 58, 67, C("darkwood", 0))
    cv.hline(36, 58, 45, C("cedar", 4))
    # 5 rows x 5 columns of walnut herb drawers with tiny brass pulls & white herb labels!
    for r_idx in range(5):
        dy0 = 47 + r_idx * 4
        for c_idx in range(5):
            dx0 = 37 + c_idx * 4
            cv.rect(dx0, dy0, dx0 + 3, dy0 + 2, C("wood", 3 if c_idx < 3 else 2))
            cv.hline(dx0, dx0 + 3, dy0, C("cedar", 3 if c_idx < 3 else 2))
            # White paper herb label + tiny golden brass pull
            cv.p(dx0 + 1, dy0 + 1, C("cream", 5))
            cv.p(dx0 + 2, dy0 + 1, C("yellow", 4))

    # Apothecary Dispensing Counter (`약재 조제대`, x=36..50, y=66..75) — leaves right half walkable!
    cv.rect(36, 67, 50, 75, C("wood", 0))
    cv.hline(36, 50, 67, C("cedar", 5))
    cv.hline(36, 50, 68, C("cedar", 3))
    for y in range(69, 75):
        for x in range(37, 50):
            cv.p(x, y, C("wood", 3 if (x % 3 != 0) else 2))
    # Blue-and-white porcelain medicine jar (`청화백자 약단지`) on left of counter
    cv.rect(38, 63, 41, 66, C("white", 5))
    cv.p(38, 64, C("white", 6))
    cv.p(39, 65, C("blue", 3))
    cv.p(40, 64, C("blue", 4))
    cv.hline(38, 41, 62, C("red", 3))  # crimson cloth lid seal
    # Brass precision herb scale (`약저울`) on counter
    cv.vline(46, 62, 66, C("yellow", 4))
    cv.hline(44, 48, 63, C("yellow", 5))
    cv.p(44, 65, C("yellow", 3))
    cv.p(48, 65, C("yellow", 3))

    # Left & Right Lime-Plaster + Cedar Wainscot Wing Walls (`x=13..29` and `x=66..82`)
    for wx0, wx1, east_wing in ((13, 29, False), (66, 82, True)):
        shade = 1 if east_wing else 0
        # Upper warm lime-plaster wall (`회벽`)
        for y in range(43, 62):
            for x in range(wx0, wx1 + 1):
                hn = _hnoise(x, y, 205)
                t = 5 - shade - (1 if y < 45 else 0) - (1 if hn < 35 else 0)
                cv.p(x, y, C("cream", max(2, t)))
        # Lower carved cedar wainscoting (`머름`)
        cv.hline(wx0, wx1, 62, C("wood", 1))
        cv.hline(wx0, wx1, 63, C("cedar", 4 - shade))
        for y in range(64, 77):
            for x in range(wx0, wx1 + 1):
                is_stile = ((x - wx0) % 4 == 0)
                cv.p(x, y, C("wood", (2 if is_stile else 4) - shade))
        # Carved wooden lattice apothecary window (`완자창`, glowing warmly from inside)
        win_x0, win_x1 = wx0 + 3, wx1 - 3
        win_y0, win_y1 = 46, 58
        cv.rect(win_x0 - 1, win_y0 - 1, win_x1 + 1, win_y1 + 1, C("wood", 0))
        cv.rect(win_x0, win_y0, win_x1, win_y1, C("wood", 2))
        for y in range(win_y0 + 1, win_y1):
            for x in range(win_x0 + 1, win_x1):
                on_mullion = ((x - win_x0) % 3 == 0) or ((y - win_y0) % 3 == 0)
                if on_mullion:
                    cv.p(x, y, C("cedar", 2 if east_wing else 3))
                else:
                    glow = 5 if (y < win_y0 + 6 and not east_wing) else 4
                    cv.p(x, y, C("yellow", glow) if (x + y) % 2 == 0 else C("orange", glow))
        # Projecting wooden window sill
        cv.hline(win_x0 - 2, win_x1 + 2, win_y1 + 1, C("cedar", 4 - shade))
        cv.hline(win_x0 - 2, win_x1 + 2, win_y1 + 2, C("wood", 0))

    # Folded-open carved cedar lattice doors flanking centered entrance (`x=33..35` & `x=60..62`)
    for dx0 in (33, 60):
        cv.rect(dx0, 44, dx0 + 2, 76, C("wood", 1))
        for y in range(45, 75, 2):
            cv.p(dx0 + 1, y, C("cedar", 4 if dx0 < 50 else 3))

    # 4 Sturdy Vermilion/Cedar Structural Columns & Dancheong Bracket Frieze
    for col_x in (9, 29, 63, 83):
        draw_vermilion_column(cv, col_x, 40, 77, width=4, bronze_bands=False)

    # Dancheong painted crossbeam & `두공` brackets (`y=39..43`)
    cv.hline(9, 86, 39, C("midori", 0))
    cv.hline(9, 86, 40, C("midori", 3))
    cv.hline(9, 86, 41, C("aka", 3))
    cv.hline(9, 86, 42, C("wood", 1))
    for bx in range(11, 86, 8):
        cv.rect(bx - 1, 39, bx + 1, 41, C("midori", 5))
        cv.p(bx, 40, C("yellow", 4))

    # Hanging Medicinal Herb Bundles suspended under front eaves (`y=43..50`)
    herb_hangers = [
        (16, "foliage", 4, "foliage", 2),   # Jade Artemisia bundle
        (22, "yellow", 5, "yellow", 3),     # Golden Chrysanthemum bundle
        (27, "red", 4, "red", 2),           # Dried Jujube / Chili string
        (39, "teal", 4, "midori", 3),       # Blue-green Mint / Perilla
        (56, "pink", 4, "pink", 2),         # Dried Peony / Bellflower blossoms
        (69, "foliage", 5, "midori", 3),    # Mountain Mugwort
        (75, "orange", 4, "red", 3),        # Dried Tangerine Peel (`진피`)
        (80, "yellow", 4, "straw", 3),      # Licorice / Astragalus roots
    ]
    for hx, r_hi, i_hi, r_lo, i_lo in herb_hangers:
        cv.vline(hx, 42, 44, C("straw", 4))
        cv.p(hx - 1, 45, C(r_hi, i_hi))
        cv.p(hx, 45, C(r_hi, i_hi))
        cv.p(hx + 1, 45, C(r_lo, i_lo))
        cv.hline(hx - 1, hx + 1, 46, C(r_lo, i_lo))
        cv.p(hx - 1, 46, C(r_hi, i_hi))
        cv.p(hx, 47, C(r_lo, i_lo))
        cv.p(hx, 48, C(r_lo, max(0, i_lo - 1)))

    # 4. Iconic Hanging Golden Double-Gourd Apothecary Sign (`약왕 호리병 간판`, right eave x=84..94)
    cv.hline(84, 94, 38, C("wood", 0))
    cv.hline(84, 94, 39, C("cedar", 4))
    cv.vline(90, 40, 42, C("red", 3))  # crimson hanging cord
    # Upper gourd bulb (`cx=90, cy=45`)
    for y in range(42, 48):
        for x in range(87, 94):
            d = math.hypot(x - 90.0, y - 45.0)
            if d <= 2.9:
                if d >= 2.1:
                    cv.p(x, y, C("yellow", 0))
                elif x <= 89 and y <= 44:
                    cv.p(x, y, C("yellow", 5))
                elif x <= 90:
                    cv.p(x, y, C("yellow", 4))
                else:
                    cv.p(x, y, C("orange", 3))
    # Crimson silk waist ribbon + fluttering tie ends
    cv.hline(88, 92, 48, C("red", 4))
    cv.p(93, 48, C("red", 3))
    cv.p(94, 49, C("red", 2))
    # Lower larger gourd bulb (`cx=90, cy=52`)
    for y in range(49, 56):
        for x in range(86, 95):
            d = math.hypot(x - 90.0, y - 52.2)
            if d <= 3.9:
                if d >= 3.0:
                    cv.p(x, y, C("yellow", 0))
                elif x <= 89 and y <= 51:
                    cv.p(x, y, C("yellow", 5))
                elif x <= 90:
                    cv.p(x, y, C("yellow", 4))
                elif x <= 92:
                    cv.p(x, y, C("yellow", 3))
                else:
                    cv.p(x, y, C("orange", 2))
    # Hanging crimson tassel beneath gourd
    cv.vline(90, 56, 59, C("red", 3))
    cv.p(90, 56, C("yellow", 4))

    # 5. Sweeping Jade-Green & Grey Glazed Hip-and-Gable 3/4 Roof (`y=4..39`, 40% height!)
    l_tip, r_tip = draw_sweeping_pagoda_roof_tier(
        cv,
        cx=47.5,
        y_top=6,
        y_eave=38,
        top_half_w=27.0,
        eave_half_w=44.5,
        ramp_main="midori",
        ramp_accent="kawara",
        upturn_px=5,
        ridge_ornament=True,
        seed=409,
    )
    # Enrich sunlit celadon-jade glaze sheen (`teal` highlights blended on sunlit slope!)
    for y in range(9, 36):
        for x in range(12, 54):
            cur = cv.get(x, y)
            if cur in (C("midori", 5), C("midori", 6)) and ((x + y) % 3 == 0):
                cv.p(x, y, C("teal", 4 if cur == C("midori", 5) else 5))
    draw_bronze_wind_bell(cv, l_tip + 1, 36)
    draw_bronze_wind_bell(cv, r_tip - 1, 36)

    # Centraljade-and-gold lotus gourd finial crowning the main ridge (`x=45..50, y=1..6`)
    cv.rect(45, 5, 50, 6, C("kawara", 2))
    cv.hline(46, 49, 4, C("yellow", 4))
    cv.rect(46, 2, 49, 3, C("teal", 4))
    cv.p(46, 2, C("teal", 5))
    cv.p(49, 3, C("midori", 1))
    cv.hline(47, 48, 1, C("yellow", 5))

    # Central Front Gablet & Carved Jade-Gourd + Ginseng Plaque (`x=34..61, y=28..40`)
    # Ornamental `kawara` gable arch over plaque
    for dy in range(0, 7):
        gx0 = 47 - dy * 2 - 1
        gx1 = 48 + dy * 2 + 1
        wy = 23 + dy
        cv.hline(gx0, gx1, wy, C("kawara", 0))
        cv.hline(gx0 + 1, gx1 - 1, wy, C("kawara", 5 if dy < 3 else 3))
    draw_medicine_gourd_ginseng_plaque(cv)

    # 6. Forecourt Sloped Bamboo Sun-Drying Racks (`채반 가대`) Flanking Entrance Stairs!
    def draw_herb_tray(
        cx: int, cy: int, rx: int, ry: int, kind: str
    ) -> None:
        """Draw a woven round rattan `채반` tray overflowing with distinct medicinal herbs."""
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                nx = (x - cx) / (rx + 0.5)
                ny = (y - cy) / (ry + 0.5)
                d2 = nx * nx + ny * ny
                if d2 > 1.08:
                    continue
                if d2 >= 0.78:
                    # Woven bamboo rim
                    rim_t = 5 if (x < cx and y <= cy) else (3 if y <= cy else 1)
                    if d2 >= 0.94 and y > cy:
                        cv.p(x, y, C("straw", 0))
                    else:
                        cv.p(x, y, C("straw", rim_t))
                else:
                    # Woven mat base inside tray
                    cv.p(x, y, C("straw", 3 if (x + y) % 2 == 0 else 2))

        # Populate distinct recognizable herbs on top of tray!
        if kind == "red_ginseng":
            # Forked scarlet/amber Red Ginseng roots (`홍삼`)
            for gx in (cx - 3, cx, cx + 3):
                cv.p(gx, cy - 2, C("yellow", 4))  # ginseng crown (`뇌두`)
                cv.vline(gx, cy - 1, cy + 1, C("red", 4))
                cv.p(gx - 1, cy, C("red", 5))
                cv.p(gx - 1, cy + 2, C("red", 3))  # forked leg 1
                cv.p(gx + 1, cy + 2, C("orange", 3))  # forked leg 2
        elif kind == "golden_herbs":
            # Sun-dried Golden Chrysanthemum & Astragalus (`황기·감초·국화`)
            for dy in range(-ry + 2, ry - 1):
                for dx in range(-rx + 2, rx - 1):
                    if (dx * dx) / max(1, (rx - 1) ** 2) + (dy * dy) / max(1, (ry - 1) ** 2) <= 0.9:
                        h = _hnoise(cx + dx, cy + dy, 77)
                        cv.p(cx + dx, cy + dy, C("yellow", 5 if h > 150 else (4 if h > 70 else 2)))
        elif kind == "lingzhi":
            # Glossy Kidney-Capped Purple-Crimson Lingzhi Mushrooms (`영지버섯` with golden rims!)
            caps = [(cx - 3, cy - 1), (cx + 3, cy - 1), (cx, cy + 2)]
            for lx, ly in caps:
                cv.hline(lx - 1, lx + 1, ly - 2, C("yellow", 5))  # pale-gold outer growth rim
                cv.hline(lx - 2, lx + 1, ly - 1, C("red", 4))
                cv.p(lx - 1, ly - 1, C("red", 5))
                cv.p(lx + 1, ly - 1, C("maple", 3))
                cv.hline(lx - 1, lx, ly, C("maple", 1))
                cv.p(lx, ly + 1, C("wood", 2))  # short lacquered stem
        elif kind == "jade_leaves":
            # Aromatic Jade-Green Perilla / Angelica Leaves (`당귀·약쑥`)
            for dy in range(-ry + 2, ry - 1):
                for dx in range(-rx + 2, rx - 1):
                    if (dx * dx) / max(1, (rx - 1) ** 2) + (dy * dy) / max(1, (ry - 1) ** 2) <= 0.9:
                        h = _hnoise(cx + dx, cy + dy, 93)
                        cv.p(
                            cx + dx,
                            cy + dy,
                            C("foliage", 5 if h > 165 else (4 if h > 85 else 2)),
                        )

    # Left 2-Tier Sloped Bamboo Sun-Drying Rack (`x=7..32, y=61..89`)
    cv.rect(8, 63, 31, 78, C("wood", 1))
    # Bamboo A-frame legs & horizontal rails
    for lx in (8, 31):
        cv.vline(lx, 62, 88, C("straw", 1))
        cv.vline(lx + (1 if lx == 8 else -1), 62, 88, C("straw", 4))
    for ry_rail in (65, 73, 81):
        cv.hline(8, 31, ry_rail, C("straw", 4))
        cv.hline(8, 31, ry_rail + 1, C("straw", 1))
    # 4 Woven Herb Trays on Left Rack
    draw_herb_tray(14, 66, 5, 4, "red_ginseng")
    draw_herb_tray(25, 66, 5, 4, "golden_herbs")
    draw_herb_tray(14, 76, 5, 4, "jade_leaves")
    draw_herb_tray(25, 76, 5, 4, "red_ginseng")

    # Right Bamboo Lingzhi Rack (`x=64..78, y=62..88`) + Decoction Stove & Stone Mortar (`x=79..89`)
    for lx in (64, 77):
        cv.vline(lx, 62, 88, C("straw", 1))
        cv.vline(lx + (1 if lx == 64 else -1), 62, 88, C("straw", 4))
    cv.hline(64, 77, 66, C("straw", 4))
    cv.hline(64, 77, 76, C("straw", 4))
    draw_herb_tray(70, 66, 6, 4, "lingzhi")
    draw_herb_tray(70, 76, 6, 4, "golden_herbs")

    # Clay Herb-Decoction Brazier (`약탕 화로` + simmering `약탕기`, x=79..87, y=65..78)
    cv.rect(79, 71, 87, 77, C("brick", 0))
    cv.rect(80, 72, 86, 76, C("brick", 3))
    cv.hline(80, 86, 72, C("brick", 5))
    # Glowing firebox opening (`아궁이 불꽃`)
    cv.rect(82, 74, 84, 76, C("orange", 4))
    cv.p(83, 75, C("yellow", 5))
    # Dark glazed earthenware decoction pot (`약탕관`) with white paper lid & spout
    cv.rect(80, 67, 86, 71, C("cha", 1))
    cv.rect(81, 67, 85, 70, C("cha", 3))
    cv.p(81, 68, C("cha", 5))
    cv.p(79, 68, C("cha", 2))  # side pouring spout
    cv.hline(81, 85, 66, C("white", 6))  # traditional folded hanji paper cover!
    cv.p(83, 65, C("white", 5))
    # Gentle herbal steam wisps
    cv.p(82, 63, C("coolwhite", 4))
    cv.p(84, 61, C("coolwhite", 5))

    # Boat-shaped granite herb roller (`약연`, x=79..88, y=81..87) on right terrace
    cv.hline(80, 87, 83, C("stone", 5))
    cv.hline(79, 88, 84, C("stone", 4))
    cv.hline(80, 87, 85, C("stone", 2))
    cv.hline(81, 86, 86, C("stone", 0))
    # Iron grinding wheel (`약연 바퀴`) + wooden axle handle
    cv.rect(83, 80, 84, 84, C("steel", 3))
    cv.hline(81, 86, 81, C("cedar", 4))

    return cv


# ==============================================================================
# 2. mu-w12-river-ferry-dock.png (6x4 = 96x64px)
#    Jianghu Timber River Ferry Pier (`강호 나루터 목조 선착장`)
#    CRITICAL: Flush against WEST stone quay (`x=0`), juts EAST (`x=0..95`) over
#    100% transparent river water (NO opaque water background)!
# ==============================================================================

def build_river_ferry_dock() -> Canvas:
    cv = Canvas(96, 64)

    # 1. Submerged Dark-Oak Pilings (`교각 말뚝`), Knee-Braces & Subtle Water-Line Ripples
    #    Drawn BEFORE the upper deck overhang; water bays remain strictly TRANSPARENT!
    piling_xs = [6, 24, 44, 64, 81]
    # Compact 45° timber knee-braces (`귀잡이 버팀목`) under piling caps — keeps water spans clean!
    for px0 in piling_xs:
        if px0 >= 12:
            cv.line(px0 - 4, 46, px0, 50, C("wood", 2))
            cv.line(px0 - 3, 46, px0, 49, C("darkwood", 1))
        if px0 <= 78:
            cv.line(px0 + 7, 46, px0 + 3, 50, C("darkwood", 1))
            cv.line(px0 + 6, 46, px0 + 3, 49, C("wood", 2))

    # Rear-row pilings peeking faintly behind front pilings for true 3/4 depth!
    for rpx in (15, 34, 54, 73):
        for y in range(46, 55):
            cv.p(rpx, y, C("darkwood", 0))
            cv.p(rpx + 1, y, C("darkwood", 2 if y < 51 else 1))
            cv.p(rpx + 2, y, C("darkwood", 0))
        cv.hline(rpx, rpx + 2, 53, C("moss", 1))
        cv.hline(rpx - 1, rpx + 3, 55, C("teal", 3))

    # Front-row heavy cylindrical oak pilings (`width=4`, `y=45..59`)
    for px0 in piling_xs:
        for y in range(45, 59):
            if y >= 54 and y <= 56:
                # Damp green river-moss / algae waterline band (`수초/이끼 띠`)
                cv.p(px0, y, C("moss", 1))
                cv.p(px0 + 1, y, C("moss", 3 if y == 54 else 2))
                cv.p(px0 + 2, y, C("midori", 2))
                cv.p(px0 + 3, y, C("midori", 0))
            elif y >= 57:
                # Wet dark submerged timber foot
                cv.p(px0, y, C("darkwood", 0))
                cv.p(px0 + 1, y, C("darkwood", 1))
                cv.p(px0 + 2, y, C("darkwood", 1))
                cv.p(px0 + 3, y, C("darkwood", 0))
            else:
                cv.p(px0, y, C("wood", 0))
                cv.p(px0 + 1, y, C("wood", 3 if y > 47 else 1))
                cv.p(px0 + 2, y, C("wood", 2 if y > 47 else 1))
                cv.p(px0 + 3, y, C("darkwood", 0))

        # Subtle binary-alpha water-line ripple glints hugging piling base (NO opaque water fill!)
        cv.hline(px0 - 2, px0 + 5, 58, C("teal", 4))
        cv.p(px0 - 1, 58, C("glass", 6))
        cv.p(px0 + 1, 59, C("glass", 5))
        cv.p(px0 + 2, 59, C("glass", 6))
        cv.p(px0 + 4, 58, C("glass", 5))
        if px0 in (24, 64, 81):
            cv.hline(px0 - 1, px0 + 4, 60, C("teal", 3))
            cv.p(px0 + 2, 60, C("glass", 5))

    # 2. West Stone Quay Abutment / Corbelled Sill (`서측 석조 안벽 결구부`, flush at x=0!)
    #    Starts strictly at x=0 (`y=15..52`) so it locks seamlessly onto a straight west stone quay!
    for y in range(15, 53):
        w_quay = 6 if y < 44 else (5 if y < 49 else 4)
        for x in range(0, w_quay):
            if y in (15, 52) or x == w_quay - 1:
                cv.p(x, y, C("stone", 0))
            elif y in (16, 17):
                cv.p(x, y, C("stone", 6 if y == 16 else 4))
            elif y >= 48:
                cv.p(x, y, C("moss", 2 if (x + y) % 2 == 0 else 1))
            else:
                course = (y - 18) // 5
                in_c = (y - 18) % 5
                mortar = (in_c == 4) or ((x + (course % 2) * 3) == 3)
                cv.p(x, y, C("flagstone", 2 if mortar else (4 if in_c == 0 else 3)))

    # 3. Sturdy 3/4 Cedar & Aged-Oak Plank Pier Boardwalk (`x=0..89, y=18..46`)
    #    Flush at `x=0..81` full deck, stepping down 2 boat-boarding treads at `x=82..89`!
    for x in range(0, 82):
        plank_idx = x // 4
        in_plank = x % 4
        is_seam = (in_plank == 3) and (x > 0)
        # Alternate subtle plank warmth between cedar & aged wood
        use_cedar = (_hnoise(plank_idx, 3, 511) & 1) == 0
        joint_y = 24 + (_hnoise(plank_idx, 9, 511) % 12)

        for y in range(18, 42):
            if y == 18:
                # North timber curb edge (`북측 난간 턱`)
                cv.p(x, y, C("wood", 0 if is_seam else 4))
                continue
            if is_seam or y == joint_y:
                cv.p(x, y, C("wood", 1 if y < 39 else 0))
                continue

            # Sunlit top-left to weathered east-edge gradient
            tone = 5 if (in_plank == 0 and y < 34) else 4
            if x > 68:
                tone -= 1  # slightly damp weathered planks near eastern landing
            if y >= 39:
                tone = max(2, tone - 1)
            hn = _hnoise(x, y, 517)
            if hn < 30:
                tone = max(2, tone - 1)
            elif hn > 228 and x < 64:
                tone = min(6, tone + 1)

            cv.p(x, y, C("cedar" if use_cedar else "wood", tone))

        # Iron deck spikes (`쇠못`) near top & bottom stringers
        if in_plank == 1:
            cv.p(x, 20, C("steel", 2))
            cv.p(x, 39, C("steel", 1))

    # Front Heavy Structural Fascia Beam (`남측 전면 대들보/멍에목`, x=0..82, y=42..46)
    cv.hline(0, 82, 42, C("cedar", 5))
    cv.hline(0, 82, 43, C("wood", 3))
    cv.hline(0, 82, 44, C("wood", 2))
    cv.hline(0, 82, 45, C("wood", 1))
    cv.hline(0, 82, 46, C("wood", 0))
    # Iron bolt-plates along the front fascia
    for bx in range(7, 80, 18):
        cv.rect(bx, 43, bx + 1, 45, C("steel", 3))
        cv.p(bx, 43, C("steel", 5))

    # Eastern Boat-Boarding Stepped Landing Apron (`동측 나룻배 승선 계단`, x=82..90, y=21..48)
    # Step 1 (`x=82..85, y=20..44`) + Step 2 (`x=86..89, y=22..46`) + Timber fender bumper (`x=90`)
    for step_i, (sx0, sx1, sy0, sy1) in enumerate(((82, 85, 20, 44), (86, 89, 22, 46))):
        base_t = 4 - step_i
        cv.rect(sx0, sy0, sx1, sy1, C("wood", 0))
        for y in range(sy0 + 1, sy1 - 2):
            for x in range(sx0, sx1):
                cv.p(x, y, C("cedar", base_t + (1 if x == sx0 else 0)))
        cv.hline(sx0, sx1, sy1 - 2, C("wood", 3 - step_i))
        cv.hline(sx0, sx1, sy1 - 1, C("wood", 1))
        cv.hline(sx0, sx1, sy1, C("wood", 0))
    # Straw/hemp boat-bumper fender tied on eastern pier nose (`x=89..91, y=25..43`)
    for y in range(26, 43, 4):
        cv.rect(89, y, 91, y + 2, C("straw", 3 if y < 36 else 2))
        cv.p(89, y, C("straw", 5))
        cv.p(91, y + 2, C("straw", 0))

    # 4. North Timber Guardrail (`북측 목조 난간`, x=3..77, y=11..19)
    #    Leaves x=0..2 flush/clear at quay entry & x=78..90 open for boat boarding!
    cv.hline(3, 77, 12, C("wood", 0))
    cv.hline(3, 77, 13, C("cedar", 5))
    cv.hline(3, 77, 14, C("wood", 2))
    cv.hline(3, 77, 16, C("cedar", 4))
    cv.hline(3, 77, 17, C("wood", 1))
    for rx in range(4, 78, 12):
        cv.rect(rx, 10, rx + 2, 19, C("wood", 0))
        cv.vline(rx + 1, 11, 18, C("cedar", 4))
        cv.hline(rx, rx + 2, 10, C("cedar", 5))

    # 5. Upturned-Eave Tile & Bamboo Waiting/Ticket Shelter Canopy (`x=6..42, y=2..38`)
    # Cast soft deck shadow under shelter (`x=10..41, y=20..37`)
    cv.darken_rect(10, 20, 41, 37, steps=1, floor_idx=1)

    # Rear shelter posts (`x=10..11` & `x=36..37`)
    for px in (10, 36):
        cv.vline(px, 16, 25, C("wood", 4))
        cv.vline(px + 1, 16, 25, C("wood", 1))

    # Wooden Ferry Passenger Bench (`대기 장의자`, x=14..28, y=21..27)
    cv.rect(14, 21, 28, 25, C("wood", 0))
    cv.hline(15, 27, 21, C("cedar", 5))
    cv.hline(15, 27, 23, C("cedar", 6))
    cv.hline(15, 27, 24, C("cedar", 4))
    cv.vline(16, 25, 27, C("wood", 1))
    cv.vline(26, 25, 27, C("wood", 1))

    #Jianghu Travel Cargo on Deck under Canopy (`청주 술독 & 삿갓 행장`, x=29..36, y=22..31)
    # Blue-glazed ceramic Jianghu wine jar with crimson cloth stopper
    for y in range(24, 30):
        hw = 2 if y in (24, 29) else 3
        for x in range(32 - hw, 32 + hw + 1):
            if abs(x - 32) == hw or y == 29:
                cv.p(x, y, C("tile", 0))
            else:
                cv.p(x, y, C("tile", 5 if x <= 31 and y <= 26 else (4 if x <= 32 else 2)))
    cv.hline(31, 33, 23, C("red", 4))
    cv.p(32, 22, C("red", 5))
    # Conical woven bamboo `삿갓` hat resting beside bench (`x=24..30, y=27..31`)
    cv.hline(26, 28, 27, C("straw", 5))
    cv.hline(25, 29, 28, C("straw", 4))
    cv.hline(24, 30, 29, C("straw", 3))
    cv.hline(24, 30, 30, C("straw", 0))

    # Front shelter posts (`x=10..11` & `x=36..37`, reaching down to front deck edge `y=17..38`)
    for px in (10, 36):
        cv.vline(px, 17, 38, C("cedar", 4))
        cv.vline(px + 1, 17, 38, C("wood", 1))
        cv.hline(px - 1, px + 2, 38, C("stone", 3))  # small stone post shoe
    # Posted Ferry Fare & Schedule Wooden Tablet (`운임 방문패`, x=11..16, y=19..26)
    cv.rect(11, 19, 16, 26, C("wood", 0))
    cv.rect(12, 20, 15, 25, C("cream", 5))
    cv.hline(12, 15, 21, C("red", 3))
    cv.p(13, 23, C("ink", 1))
    cv.p(14, 24, C("ink", 1))

    # Sweeping Upturned `kawara` + `midori` Bamboo-Tile Canopy Roof (`x=6..42, y=2..18`)
    l_can, r_can = draw_sweeping_pagoda_roof_tier(
        cv,
        cx=24.0,
        y_top=4,
        y_eave=17,
        top_half_w=10.0,
        eave_half_w=18.0,
        ramp_main="kawara",
        ramp_accent="midori",
        upturn_px=3,
        ridge_ornament=True,
        seed=523,
    )
    # Carved Wooden Ferry Plaque with Wave-Oar Pictogram (`x=17..31, y=7..16`)
    draw_ferry_wave_oar_plaque(cv)

    # 6. South Mooring Bollards & Coiled Hemp Ropes (`삼베 계류 밧줄`, y=33..45)
    for bx in (45, 74):
        cv.rect(bx, 33, bx + 4, 43, C("wood", 0))
        cv.rect(bx + 1, 34, bx + 3, 42, C("wood", 3))
        cv.vline(bx + 1, 34, 42, C("cedar", 5))
        cv.hline(bx + 1, bx + 3, 33, C("cedar", 6))
        # Thick hemp rope wrapped 3 turns around bollard waist!
        cv.hline(bx - 1, bx + 5, 36, C("straw", 5))
        cv.hline(bx - 1, bx + 5, 37, C("straw", 3))
        cv.hline(bx - 1, bx + 5, 38, C("straw", 1))
    # Draped hemp rope swag linking the two bollards (`x=50..73`)
    for x in range(50, 74):
        sag = int(round(3.0 * math.sin(math.pi * (x - 50) / 23.0)))
        cv.p(x, 37 + sag, C("straw", 4))
        cv.p(x, 38 + sag, C("straw", 1))

    # Spiral Coiled Hemp Rope Bundle resting on Pier Deck (`x=65..72, y=34..40`)
    for y in range(34, 41):
        for x in range(65, 73):
            d = math.hypot((x - 68.5) * 0.9, (y - 37.0) * 1.25)
            if d <= 3.8:
                if d >= 3.0:
                    cv.p(x, y, C("straw", 0))
                else:
                    ring = int(round(d * 1.8)) % 2
                    cv.p(x, y, C("straw", 5 if (ring == 0 and y <= 37) else 3))

    # Taut mooring line trailing off eastern bollard toward water (`x=79..87, y=38..49`)
    cv.line(79, 38, 86, 48, C("straw", 4))
    cv.line(79, 39, 86, 49, C("straw", 1))

    # 7. Tall Eastern Pier-Head Lantern Crane & Brass Ferry Call-Gong (`x=80..95, y=3..39`)
    # Timber mast (`x=82..84, y=3..38`) + east crane arm (`x=80..93, y=5..6`) + knee brace
    cv.vline(82, 3, 38, C("wood", 0))
    cv.vline(83, 3, 38, C("cedar", 4))
    cv.vline(84, 3, 38, C("wood", 1))
    cv.hline(80, 93, 5, C("cedar", 5))
    cv.hline(80, 93, 6, C("wood", 1))
    cv.line(84, 11, 89, 6, C("cedar", 3))
    cv.line(84, 12, 90, 6, C("wood", 0))

    # Hanging Glowing Crimson Ferry Lantern (`강호 홍등`, x=88..94, y=7..20)
    cv.vline(91, 7, 8, C("straw", 4))
    cv.hline(89, 93, 9, C("wood", 0))  # upper wooden lantern cap
    for y in range(10, 16):
        hw = 2 if y in (10, 15) else 3
        for x in range(91 - hw, 91 + hw + 1):
            dist = abs(x - 91)
            if dist == hw:
                cv.p(x, y, C("red", 1))
            elif dist == 0 and y in (12, 13):
                cv.p(x, y, C("yellow", 5))  # bright candle core
            elif dist <= 1 and y in (11, 12, 13, 14):
                cv.p(x, y, C("orange", 5 if x <= 91 else 4))
            else:
                cv.p(x, y, C("red", 4 if x < 91 else 3))
    cv.hline(89, 93, 16, C("wood", 0))  # lower wooden cap
    cv.p(91, 17, C("yellow", 4))        # gold tassel knot
    cv.vline(91, 18, 20, C("red", 3))   # swaying crimson silk tassel
    cv.p(92, 20, C("red", 2))

    # Hanging Round Brass Ferry Call-Gong (`나루터 호출 징`, x=78..82, y=21..27)
    cv.hline(78, 82, 20, C("wood", 2))
    cv.vline(80, 20, 21, C("straw", 3))
    for y in range(22, 27):
        for x in range(78, 83):
            d = math.hypot(x - 80.0, y - 24.0)
            if d <= 2.5:
                if d >= 1.9:
                    cv.p(x, y, C("yellow", 1))
                elif d <= 0.8:
                    cv.p(x, y, C("orange", 4))  # raised central boss
                else:
                    cv.p(x, y, C("yellow", 5 if x <= 80 and y <= 24 else 3))

    return cv


# ==============================================================================
# 3. mu-w12-sutra-pagoda.png (6x9 = 96x144px)
#    Towering 3-Story Martial Library Pagoda (`장경각 삼층 목탑`)
# ==============================================================================

def _draw_pagoda_balustrade(cv: Canvas, x0: int, x1: int, y0: int) -> None:
    """Draw a carved vermilion wooden pagoda balcony railing (`평난간`, height 5px)."""
    # Bottom sill beam (`하방`) + top handrail (`두겁대`)
    cv.hline(x0, x1, y0, C("aka", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("red", 4))
    cv.hline(x0, x1, y0 + 4, C("aka", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 3, C("red", 3))
    # Open lattice balusters (`하엽동자`) & golden lotus post finials (`호두`)
    for x in range(x0 + 1, x1):
        rel = (x - x0) % 6
        if rel == 0:
            cv.vline(x, y0 - 1, y0 + 4, C("red", 4))
            cv.p(x, y0 - 1, C("yellow", 4))
            cv.p(x + 1, y0, C("aka", 0))
        elif rel in (2, 4):
            cv.p(x, y0 + 2, C("red", 2))
        else:
            cv.p(x, y0 + 2, C("darkwood", 0))
    cv.vline(x0, y0 - 1, y0 + 4, C("aka", 1))
    cv.p(x0, y0 - 1, C("yellow", 5))
    cv.vline(x1, y0 - 1, y0 + 4, C("aka", 0))
    cv.p(x1, y0 - 1, C("yellow", 3))


def _draw_pagoda_sutra_window(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, east_side: bool = False
) -> None:
    """Draw a carved wooden `완자살` lattice window revealing warm candlelit sutra shelves."""
    cv.rect(x0, y0, x1, y1, C("wood", 0))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            is_frame = ((x - x0) % 3 == 0) or ((y - y0) % 3 == 0)
            if is_frame:
                cv.p(x, y, C("cedar", 2 if east_side else 3))
            else:
                # Warm golden lantern glow + horizontal sutra scroll stacks inside!
                lit = 4 if east_side else 5
                if (y - y0) % 3 == 1:
                    cv.p(x, y, C("yellow", lit))
                else:
                    cv.p(x, y, C("orange", max(3, lit - 1)))


def build_sutra_pagoda() -> Canvas:
    cv = Canvas(96, 144)

    # 1. Ground Contact Shadow (`y=139..143`)
    cv.ground_shadow_box(9, 139, 87, 141, shift_x=4, shift_y=2)

    # 2. Carved White-Granite Stone Lotus Plinth (`연화대석 기단`, x=8..87, y=129..141)
    cv.rect(8, 129, 87, 141, C("stone", 0))
    cv.hline(9, 86, 130, C("stone", 6))  # sunlit top coping
    cv.hline(9, 86, 131, C("stone", 4))
    # Sculpted Lotus Petal Waist (`앙련/복련 연꽃잎 부조`, y=132..136)
    for x in range(9, 87):
        petal_pos = (x - 9) % 5
        east_dim = 1 if x > 56 else 0
        if petal_pos in (1, 2, 3):
            # Rounded sunlit lotus petal lobe
            cv.p(x, 132, C("stone", max(3, 5 - east_dim)))
            cv.p(x, 133, C("stone", max(4, (6 if petal_pos == 2 else 5) - east_dim)))
            cv.p(x, 134, C("stone", max(3, 4 - east_dim)))
            cv.p(x, 135, C("stone", max(2, 3 - east_dim)))
        else:
            # Deep carved interstices between petals
            cv.vline(x, 132, 135, C("stone", 1))
            cv.p(x, 133, C("stone", 2))
    # Plinth lower ashlar step (`하대석`, y=136..140)
    cv.hline(9, 86, 136, C("flagstone", 2))
    for y in range(137, 141):
        for x in range(9, 87):
            mortar = (y == 139) or ((x % 10) == 0)
            cv.p(x, y, C("flagstone", 2 if mortar else (4 if y == 137 else 3)))
    cv.hline(8, 87, 141, C("stone", 0))

    # Centered 5-Step Sanctuary Staircase (`dx=2..3` -> `x=34..61, y=129..142`)
    draw_centered_stairs(cv, 34, 129, 61, 142, steps=5)
    # Miniature Bronze Guardian Lotus Finials on Stair Newels (`x=35`, `x=60`)
    for nx in (35, 60):
        cv.rect(nx - 1, 125, nx + 1, 127, C("yellow", 3))
        cv.p(nx, 124, C("yellow", 5))
        cv.p(nx - 1, 125, C("yellow", 5))
        cv.p(nx + 1, 126, C("yellow", 1))

    # 3. FIRST STORY — Grand Sanctuary Hall & Centered Monastery Doors (`y=110..129, x=14..81`)
    cv.rect(14, 110, 81, 129, C("wood", 0))
    # Warm lime-plaster & stone-dado walls on left (`x=19..35`) and right (`x=60..76`) bays
    for wx0, wx1, east in ((19, 35, False), (60, 76, True)):
        dim = 1 if east else 0
        cv.rect(wx0, 114, wx1, 125, C("cream", 5 - dim))
        cv.rect(wx0, 126, wx1, 128, C("cedar", 3 - dim))
        _draw_pagoda_sutra_window(cv, wx0 + 2, 115, wx1 - 2, 125, east_side=east)

    # Centered Heavy Boss-Studded Monastery Double Doors (`dx=2..3`, `x=39..56, y=114..129`)
    cv.rect(39, 113, 56, 129, C("wood", 0))
    for leaf_x0, leaf_x1, east_leaf in ((40, 47, False), (48, 55, True)):
        for y in range(114, 129):
            for x in range(leaf_x0, leaf_x1 + 1):
                if x in (leaf_x0, leaf_x1) or y in (114, 128):
                    cv.p(x, y, C("aka", 1))
                else:
                    cv.p(x, y, C("red", 3 if not east_leaf else 2))
        # 3 rows of 3 golden `문못` boss nails!
        for ny in (116, 119, 125):
            for nx in (leaf_x0 + 2, leaf_x0 + 4, leaf_x0 + 6):
                cv.p(nx, ny, C("yellow", 5 if not east_leaf else 4))
    # Center door seam & twin brass dragon-ring knockers (`문고리`)
    cv.vline(47, 114, 129, C("darkwood", 0))
    for kx in (45, 50):
        cv.rect(kx - 1, 121, kx, 122, C("yellow", 5))
        cv.p(kx, 123, C("yellow", 3))

    # 4 Grand 1F Vermilion Columns (`x=15, 35, 57, 77`) + Dancheong Multi-Bracket Eaves
    for cx0 in (15, 35, 57, 77):
        draw_vermilion_column(cv, cx0, 111, 129, width=4, bronze_bands=True)
    cv.hline(14, 81, 110, C("kawara", 0))
    cv.hline(14, 81, 111, C("midori", 2))
    cv.hline(14, 81, 112, C("aka", 3))
    cv.hline(14, 81, 113, C("wood", 1))
    for bx in range(17, 80, 7):
        cv.rect(bx - 1, 111, bx + 1, 112, C("midori", 5))
        cv.p(bx, 111, C("yellow", 4))

    # 1F Grand Sweeping `kawara` Roof (`y=88..110`, `x=2..93`)
    l1, r1 = draw_sweeping_pagoda_roof_tier(
        cv,
        cx=47.5,
        y_top=88,
        y_eave=109,
        top_half_w=30.0,
        eave_half_w=45.0,
        ramp_main="kawara",
        ramp_accent="kawara",
        upturn_px=5,
        ridge_ornament=False,
        seed=601,
    )
    draw_bronze_wind_bell(cv, l1 + 1, 107)
    draw_bronze_wind_bell(cv, r1 - 1, 107)

    # Grand Royal Plaque bearing Sacred Dharma Wheel & Twin Lotuses (`x=30..65, y=96..109`)
    draw_pagoda_dharma_lotus_plaque(cv)

    # Hanging Crimson Palace Lanterns flanking 1F Sanctuary Entrance (`x=33` & `x=62`, `y=111..117`)
    for lx in (33, 62):
        cv.p(lx, 111, C("yellow", 4))
        cv.rect(lx - 1, 112, lx + 1, 115, C("red", 3))
        cv.p(lx, 113, C("yellow", 5))
        cv.p(lx, 114, C("orange", 4))
        cv.p(lx, 116, C("red", 2))

    # 4. SECOND STORY — Vermilion Core, Illuminated Sutra Windows & Balcony (`y=52..88`)
    cv.rect(20, 72, 75, 87, C("wood", 0))
    cv.rect(23, 75, 72, 86, C("cream", 4))
    # 3 Bays of 2F Illuminated Sutra Lattice Windows (`x=25..34`, `x=42..53`, `x=61..70`)
    _draw_pagoda_sutra_window(cv, 25, 75, 34, 84, east_side=False)
    _draw_pagoda_sutra_window(cv, 42, 75, 53, 84, east_side=False)
    _draw_pagoda_sutra_window(cv, 61, 75, 70, 84, east_side=True)
    # 4 Vermilion 2F Columns (`x=21, 37, 55, 71`) + Dancheong Frieze
    for cx0 in (21, 37, 55, 71):
        draw_vermilion_column(cv, cx0, 73, 86, width=4, bronze_bands=False)
    cv.hline(20, 75, 72, C("kawara", 0))
    cv.hline(20, 75, 73, C("midori", 3))
    cv.hline(20, 75, 74, C("aka", 3))
    for bx in range(23, 74, 7):
        cv.p(bx, 73, C("midori", 5))
        cv.p(bx + 1, 73, C("yellow", 4))
    # 2F Wrap-Around Carved Vermilion Balustrade (`평난간`, x=16..79, y=83..87)
    _draw_pagoda_balustrade(cv, 16, 79, 83)

    # 2F Sweeping `kawara` Roof (`y=52..72`, `x=8..87`)
    l2, r2 = draw_sweeping_pagoda_roof_tier(
        cv,
        cx=47.5,
        y_top=52,
        y_eave=71,
        top_half_w=24.0,
        eave_half_w=39.0,
        ramp_main="kawara",
        ramp_accent="kawara",
        upturn_px=4,
        ridge_ornament=False,
        seed=607,
    )
    draw_bronze_wind_bell(cv, l2 + 1, 69)
    draw_bronze_wind_bell(cv, r2 - 1, 69)

    # 5. THIRD STORY — Upper Sacred Manual Vault & Crown Roof (`y=20..51`)
    cv.rect(25, 38, 70, 51, C("wood", 0))
    cv.rect(28, 41, 67, 50, C("cream", 4))
    # 3 Bays of 3F Sacred Scroll Vault Lattice Windows
    _draw_pagoda_sutra_window(cv, 30, 41, 37, 48, east_side=False)
    _draw_pagoda_sutra_window(cv, 44, 41, 51, 48, east_side=False)
    _draw_pagoda_sutra_window(cv, 58, 41, 65, 48, east_side=True)
    # 4 Vermilion 3F Columns (`x=26, 39, 53, 66`) + Bracket Frieze
    for cx0 in (26, 39, 53, 66):
        draw_vermilion_column(cv, cx0, 39, 50, width=3, bronze_bands=False)
    cv.hline(25, 70, 38, C("kawara", 0))
    cv.hline(25, 70, 39, C("midori", 3))
    cv.hline(25, 70, 40, C("aka", 3))
    # 3F Carved Vermilion Balustrade (`x=22..73, y=47..51`)
    _draw_pagoda_balustrade(cv, 22, 73, 47)

    # 3F Crown Sweeping Hipped `kawara` Roof (`y=20..38`, `x=14..81`)
    l3, r3 = draw_sweeping_pagoda_roof_tier(
        cv,
        cx=47.5,
        y_top=20,
        y_eave=37,
        top_half_w=15.5,
        eave_half_w=33.5,
        ramp_main="kawara",
        ramp_accent="kawara",
        upturn_px=4,
        ridge_ornament=True,
        seed=613,
    )
    draw_bronze_wind_bell(cv, l3 + 1, 35)
    draw_bronze_wind_bell(cv, r3 - 1, 35)

    # 6. Golden Spire Finial (`상륜부: 노반·복발·앙화·보륜·보주·사슬`, y=1..20)
    # Diagonal golden wind-chains (`찰주 사슬`) from spire top to 3F ridge ends (`x=32, 63`)
    cv.line(46, 6, 33, 19, C("yellow", 2))
    cv.line(49, 6, 62, 19, C("yellow", 2))
    for step_x, step_y in ((43, 9), (39, 13), (36, 16)):
        cv.p(step_x, step_y, C("yellow", 4))
    for step_x, step_y in ((52, 9), (56, 13), (59, 16)):
        cv.p(step_x, step_y, C("yellow", 3))

    # Carved `노반` (Dew Basin, `x=41..54, y=17..20`) & `복발/앙화` Lotus Bowl (`y=14..16`)
    cv.rect(41, 17, 54, 20, C("yellow", 0))
    cv.hline(42, 53, 17, C("yellow", 5))
    cv.hline(42, 53, 18, C("yellow", 3))
    cv.hline(42, 53, 19, C("kawara", 2))
    # Upturned gilded lotus bowl (`앙화`)
    cv.hline(43, 52, 16, C("yellow", 3))
    cv.hline(42, 53, 15, C("yellow", 5))
    cv.p(53, 15, C("yellow", 1))
    cv.hline(44, 51, 14, C("orange", 3))

    # Central golden `찰주` mast (`x=47..48, y=4..14`) + 5 Graduated Sacred `보륜` Rings!
    cv.vline(47, 4, 14, C("yellow", 4))
    cv.vline(48, 4, 14, C("yellow", 2))
    ring_specs = [
        (13, 4),
        (11, 4),
        (9, 3),
        (7, 3),
        (5, 2),
    ]
    for ry, hw in ring_specs:
        rx0 = 47 - hw
        rx1 = 48 + hw
        cv.hline(rx0, rx1, ry, C("yellow", 4))
        cv.p(rx0, ry, C("yellow", 5))
        cv.p(rx0 + 1, ry, C("yellow", 5))
        cv.p(rx1, ry, C("yellow", 1))

    # Radiant Flame-Jewel `보주` (`x=46..49, y=1..4`)
    cv.rect(46, 2, 49, 3, C("yellow", 5))
    cv.p(46, 2, C("white", 6))  # pure sunlight glint on apex jewel
    cv.p(49, 3, C("orange", 4))
    cv.hline(47, 48, 1, C("yellow", 5))

    return cv


# ==============================================================================
# 4. mu-w12-alchemy-furnace-hall.png (6x6 = 96x96px)
#    Eight-Trigram Pill Alchemy Hall (`단약방 팔괘 연단전`)
# ==============================================================================

def _draw_octagonal_alchemy_roof(cv: Canvas) -> tuple[int, int]:
    """Sculpt a multi-faceted octagonal copper-and-azure glazed 3/4 roof (`y=20..49`)."""
    cx = 47.5
    y_top = 21
    y_eave = 48
    h = y_eave - y_top
    top_hw = 17.5
    eave_hw = 44.5
    upturn_px = 4

    for y in range(y_top - upturn_px, y_eave + 3):
        for x in range(0, cv.w):
            dx = x - cx
            adx = abs(dx)
            wing_frac = max(0.0, (adx - (eave_hw - 10.0)) / 10.0)
            lift = upturn_px * (wing_frac ** 1.75)

            if adx <= top_hw:
                col_y_min = float(y_top)
            elif adx <= eave_hw:
                norm_x = (adx - top_hw) / max(1.0, eave_hw - top_hw)
                col_y_min = y_top + h * (norm_x ** 0.72) - lift
            else:
                continue

            col_y_eave = y_eave - lift
            y_min_i = int(round(col_y_min))
            y_max_i = int(round(col_y_eave)) + 1
            if y < y_min_i or y > y_max_i:
                continue

            # Octagonal facet hip ribs: inner front-octagonal ribs + outer hip ribs!
            prog = max(0.0, min(1.0, (y + lift - y_top) / h))
            inner_rib_x = 8.5 + 13.5 * prog    # separates central front facet from 45° side facets
            outer_rib_x = top_hw - 1.5 + (eave_hw - top_hw + 1.5) * prog

            # Material-colored `[0]` contour (`teal[0]`)
            if y == y_min_i or y == y_max_i or adx >= eave_hw - 0.6:
                cv.p(x, y, C("teal", 0))
                continue

            # Burnished copper-gold drip-line `막새` end-tiles along eave!
            if y == y_max_i - 1:
                is_end_cap = (int(round(dx)) % 3 == 0)
                if is_end_cap:
                    cv.p(x, y, C("yellow", 5 if dx < 0 else 4))
                else:
                    cv.p(x, y, C("teal", 2 if dx < 0 else 1))
                continue

            # Burnished Copper-Gold Octagonal Hip Ribs (`구리/황동 우진각 마루`)
            if abs(adx - inner_rib_x) <= 0.95 or abs(adx - outer_rib_x) <= 1.1:
                if dx < 0:
                    cv.p(x, y, C("yellow", 5 if abs(adx - inner_rib_x) < 0.5 else 4))
                else:
                    cv.p(x, y, C("yellow", 3) if abs(adx - inner_rib_x) < 0.5 else C("orange", 3))
                continue

            # Azure-Teal Glazed Cylindrical Tile Courses (`청유리 기와`, perspective-fanned!)
            fan_u = dx / (0.78 + 0.24 * prog)
            course_row = (y - y_top + int(round(lift * 0.4))) % 4
            is_rib = (int(math.floor(fan_u + 128.5)) % 3) == 0

            # 3 visible octagonal roof facets: sunlit west, bright front, shaded east
            if dx < -inner_rib_x:
                base_t = 4  # sunlit 45° west facet
            elif dx <= inner_rib_x:
                base_t = 3 if dx <= 3 else 2  # central front facet
            else:
                base_t = 1  # shaded 45° east facet

            t_val = base_t + (1 if is_rib else 0)
            if course_row == 3:
                t_val -= 1
            elif course_row == 0 and is_rib and dx < inner_rib_x:
                t_val += 1

            hn = _hnoise(x, y, 733)
            if hn > 235:
                t_val += 1
            elif hn < 25:
                t_val -= 1

            t_clamped = max(1, min(5, t_val))
            # Subtle deep-indigo `tile` / `kawara` cross-glaze depth in shaded troughs
            if not is_rib and t_clamped <= 2 and (hn & 1):
                cv.p(x, y, C("tile", t_clamped + 1))
            else:
                cv.p(x, y, C("teal", t_clamped))

    return int(round(cx - eave_hw)), int(round(cx + eave_hw))


def _draw_bagua_medallion(cv: Canvas, cx: float, cy: float) -> None:
    """Sculpt an authentic octagonal Bagua (`팔괘`) & Yin-Yang (`태극`) gilded emblem."""
    # Octagonal gilded frame (`22x22` around cx, cy)
    for y in range(int(cy - 10), int(cy + 11)):
        for x in range(int(cx - 11), int(cx + 12)):
            dx = abs(x - cx)
            dy = abs(y - cy)
            oct_d = max(dx, dy, (dx + dy) * 0.71)
            if oct_d > 10.6:
                continue
            if oct_d >= 9.6:
                cv.p(x, y, C("wood", 0))
            elif oct_d >= 8.2:
                lit = (x < cx) and (y < cy)
                cv.p(x, y, C("yellow", 5 if lit else (3 if x <= cx + 2 else 1)))
            elif oct_d >= 4.4:
                # Deep crimson-lacquer trigram ring field
                cv.p(x, y, C("aka", 1 if (x + y) % 2 == 0 else 0))
            else:
                # Inner Yin-Yang (`태극`) circle (`r <= 4.4`)
                # S-curve division between sunlit White-Jade Yang & Deep-Indigo Yin
                ang_s = (x - cx) + 1.6 * math.sin((y - cy) * 0.75)
                if ang_s <= 0:
                    cv.p(x, y, C("white", 6 if y < cy else 5))
                else:
                    cv.p(x, y, C("navy", 0 if y > cy else 1))

    # Opposite 1px Taiji eyes (`어안`)!
    icx, icy = int(round(cx)), int(round(cy))
    cv.p(icx - 1, icy - 2, C("navy", 0))   # dark eye in upper-left white Yang
    cv.p(icx + 1, icy + 2, C("white", 6))  # bright eye in lower-right dark Yin

    # Authentic 8 Bagua Trigrams (`☰ ☷ ☲ ☵` cardinal + 4 diagonal bar clusters in gold!)
    gold = C("yellow", 5)
    gold_dim = C("yellow", 4)
    # North (`☰` Qian — 3 solid bars)
    cv.hline(icx - 2, icx + 1, icy - 7, gold)
    cv.hline(icx - 2, icx + 1, icy - 5, gold_dim)
    # South (`☷` Kun — broken bars)
    cv.p(icx - 2, icy + 6, gold)
    cv.p(icx + 1, icy + 6, gold)
    cv.p(icx - 2, icy + 8, gold_dim)
    cv.p(icx + 1, icy + 8, gold_dim)
    # West (`☲` Li — solid, broken, solid vertical bars)
    cv.vline(icx - 7, icy - 2, icy + 1, gold)
    cv.p(icx - 5, icy - 2, gold_dim)
    cv.p(icx - 5, icy + 1, gold_dim)
    # East (`☵` Kan — broken, solid, broken vertical bars)
    cv.p(icx + 6, icy - 2, gold_dim)
    cv.p(icx + 6, icy + 1, gold_dim)
    cv.vline(icx + 8, icy - 1, icy, gold)
    # 4 Diagonal Trigram strokes (NW, NE, SW, SE)
    for sx, sy in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        cv.p(icx + sx, icy + sy, gold)
        cv.p(icx + sx + (1 if sx < 0 else -1), icy + sy, gold_dim)
        cv.p(icx + sx, icy + sy + (1 if sy < 0 else -1), gold_dim)


def _draw_bronze_tripod_censer(cv: Canvas, cx: int, base_y: int) -> None:
    """Draw a 3-legged Taoist bronze pill cauldron/censer (`삼족 청동 향로`) with live embers."""
    # 3 curved bronze legs resting on stone plinth
    cv.vline(cx - 3, base_y - 3, base_y, C("cha", 2))
    cv.vline(cx, base_y - 2, base_y, C("cha", 1))
    cv.vline(cx + 3, base_y - 3, base_y, C("cha", 0))
    cv.p(cx - 3, base_y, C("wood", 0))
    cv.p(cx + 3, base_y, C("wood", 0))
    # Rounded antique bronze cauldron belly with verdigris patina
    for y in range(base_y - 8, base_y - 2):
        hw = 3 if y in (base_y - 8, base_y - 3) else 4
        for x in range(cx - hw, cx + hw + 1):
            if abs(x - cx) == hw or y == base_y - 3:
                cv.p(x, y, C("cha", 0))
            elif y == base_y - 6 and abs(x - cx) <= 2:
                cv.p(x, y, C("teal", 3 if x <= cx else 2))  # verdigris trigram band!
            else:
                cv.p(x, y, C("cha", 5 if x < cx else (3 if x == cx else 2)))
    # Upright loop handles (`양쪽 귀`) + glowing amber pill fire & mystic smoke
    cv.vline(cx - 4, base_y - 10, base_y - 8, C("yellow", 4))
    cv.vline(cx + 4, base_y - 10, base_y - 8, C("yellow", 2))
    cv.hline(cx - 2, cx + 2, base_y - 9, C("orange", 4))
    cv.hline(cx - 1, cx + 1, base_y - 9, C("yellow", 5))
    cv.p(cx, base_y - 11, C("coolwhite", 4))
    cv.p(cx + 1, base_y - 13, C("coolwhite", 5))


def build_alchemy_furnace_hall() -> Canvas:
    cv = Canvas(96, 96)

    # 1.Chamfered Octagonal Granite Plinth (`팔각 석조 기단`, x=7..88, y=79..91)
    #    Outer left (`x=7..25`) & outer right (`x=70..88`) chamfer cleanly at corners!
    draw_ashlar_plinth(cv, 7, 79, 88, 91, mossy=False, seed=809)
    # Carve octagonal corner chamfers on far west/east ends (`x=7..10` and `x=85..88`)
    for step in range(3):
        for x_clear in (7 + step, 88 - step):
            for y_clear in range(91 - (2 - step), 92):
                cv.px[y_clear][x_clear] = TRANSPARENT
            cv.p(x_clear, 90 - (2 - step), C("stone", 0))
    # Smooth 2-tone contact shadow hugging the octagonal chamfered base
    cv.ground_shadow_box(11, 91, 84, 92, shift_x=3, shift_y=2)

    # Centered Granite Staircase (`dx=2..3`, `x=34..61, y=79..92`)
    draw_centered_stairs(cv, 34, 79, 61, 92, steps=5)

    # 3. True 3D Octagonal Sanctuary Walls, Glowing Furnace Windows & Double Doors (`y=49..78`)
    cv.rect(10, 49, 85, 78, C("wood", 0))

    # Left (`x=14..25`) & Right (`x=70..81`) 45° Angled Octagonal Facet Walls
    for wx0, wx1, east_facet in ((14, 25, False), (70, 81, True)):
        base_c = 3 if east_facet else 5
        for y in range(52, 78):
            for x in range(wx0, wx1 + 1):
                if y >= 72:
                    cv.p(x, y, C("flagstone", 2 if east_facet else 3))
                else:
                    cv.p(x, y, C("cream", max(2, base_c - (1 if (x + y) % 7 == 0 else 0))))

        # Blazing Octagonal Amber Furnace Window (`연단로 화광 팔각창`, height 15px, y=55..69)
        fx0, fx1, fy0, fy1 = wx0 + 2, wx1 - 2, 55, 69
        wcx, wcy = (fx0 + fx1) / 2.0, (fy0 + fy1) / 2.0
        for y in range(fy0, fy1 + 1):
            for x in range(fx0, fx1 + 1):
                dx = abs(x - wcx)
                dy = abs(y - wcy)
                if dx + dy * 0.7 > 6.6:
                    continue
                if dx >= 3.5 or dy >= 6.5 or dx + dy * 0.7 >= 5.7:
                    cv.p(x, y, C("teal", 0))  # dark patinated bronze window frame
                elif int(round(x - fx0)) == 4 or int(round(y - fy0)) in (5, 10):
                    cv.p(x, y, C("wood", 1))  # bronze lattice fretwork
                else:
                    # Roaring Pill-Furnace Firelight (`yellow[5]` core -> `orange[4..5]` -> `red[3]`)
                    d_fire = math.hypot(x - wcx, (y - (fy1 - 3)) * 0.75)
                    if d_fire < 2.3:
                        cv.p(x, y, C("yellow", 5))
                    elif d_fire < 4.5:
                        cv.p(x, y, C("orange", 5 if not east_facet else 4))
                    else:
                        cv.p(x, y, C("red", 4 if not east_facet else 3))

    # Central Flat Front Facet Flanking Panels (`x=29..34` and `x=61..66`)
    for px0, px1, east_p in ((29, 34, False), (61, 66, True)):
        cv.rect(px0, 52, px1, 78, C("cream", 4 if east_p else 5))
        cv.rect(px0, 72, px1, 78, C("flagstone", 3 if not east_p else 2))
        # Narrow glowing furnace lancet slit (`x=px0+1..px1-1, y=56..68`)
        cv.rect(px0 + 1, 56, px1 - 1, 68, C("teal", 0))
        for y in range(57, 68):
            if y in (60, 64):
                cv.hline(px0 + 2, px1 - 2, y, C("wood", 1))
            else:
                cv.hline(
                    px0 + 2,
                    px1 - 2,
                    y,
                    C("yellow", 5) if y >= 65 else C("orange", 4),
                )

    # Centered Heavy Patinated-Bronze & Gilded Double Alchemy Doors (`dx=2..3`, `x=39..56, y=53..78`)
    cv.rect(39, 53, 56, 78, C("wood", 0))
    cv.hline(39, 56, 53, C("yellow", 4))  # gilded door lintel
    for lx0, lx1, east_l in ((40, 47, False), (48, 55, True)):
        for y in range(54, 78):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y in (54, 65, 77):
                    cv.p(x, y, C("yellow", 3 if not east_l else 2))
                else:
                    # Antique patinated bronze panels (`teal` / `midori`)
                    cv.p(x, y, C("teal", 2 if (not east_l and y < 65) else 1))
        # Gilded trigram bars embossed on upper & lower bronze door panels!
        for gy in (57, 59, 61):
            cv.hline(lx0 + 2, lx1 - 2, gy, C("yellow", 4 if not east_l else 3))
        # Glowing furnace vent louver at bottom of door (`y=71..74`)!
        for vy in (71, 73):
            cv.hline(lx0 + 2, lx1 - 2, vy, C("orange", 5 if vy == 73 else 4))
            cv.p(lx0 + 3, vy, C("yellow", 5))
    # Warm golden furnace light spilling through the center door crack & bottom threshold!
    cv.vline(47, 55, 77, C("orange", 4))
    cv.vline(47, 68, 77, C("yellow", 5))
    cv.hline(40, 55, 78, C("orange", 5))
    # Twin gilded `태극` boss ring knockers
    for kx in (45, 50):
        cv.rect(kx - 1, 66, kx, 67, C("yellow", 5))
        cv.p(kx, 68, C("yellow", 3))

    # 6 Bronze-Banded Vermilion Columns (`x=10, 25, 35, 57, 67, 82`) + Taoist Dancheong Frieze
    for col_x in (10, 25, 35, 57, 67, 82):
        draw_vermilion_column(cv, col_x, 50, 78, width=4, bronze_bands=True)
    cv.hline(10, 85, 49, C("teal", 0))
    cv.hline(10, 85, 50, C("teal", 3))
    cv.hline(10, 85, 51, C("aka", 3))
    cv.hline(10, 85, 52, C("wood", 1))
    for bx in range(13, 84, 7):
        cv.rect(bx - 1, 50, bx + 1, 51, C("yellow", 4))
        cv.p(bx, 50, C("teal", 5))

    # 4. Octagonal Hipped Copper-and-Azure Glazed 3/4 Roof (`y=20..49, x=3..92`)
    l_alc, r_alc = _draw_octagonal_alchemy_roof(cv)
    draw_bronze_wind_bell(cv, l_alc + 1, 46)
    draw_bronze_wind_bell(cv, r_alc - 1, 46)

    # Pair of Secondary Hexagonal Bronze Flue Vents on Left & Right Roof Hips (`x=21..25` & `x=70..74`)
    for vx0, east_v in ((21, False), (70, True)):
        cv.rect(vx0, 22, vx0 + 4, 29, C("teal", 0))
        cv.rect(vx0 + 1, 23, vx0 + 3, 28, C("teal", 2 if east_v else 3))
        cv.p(vx0 + 2, 25, C("orange", 5))  # glowing ember slit
        cv.hline(vx0 - 1, vx0 + 5, 21, C("yellow", 4 if not east_v else 3))
        cv.hline(vx0, vx0 + 4, 20, C("yellow", 5 if not east_v else 4))

    # 5. Carved Octagonal Bagua Eight-Trigram Medallion (`팔괘 태극경`, cx=47.5, cy=41.5)
    _draw_bagua_medallion(cv, 47.5, 41.5)

    # 6. Crowning Smoking Gourd-Shaped Bronze Vent Chimney (`호리병 청동 연단 배기탑`, y=3..22)
    # Octagonal bronze & jade lotus collar (`x=36..59, y=19..22`)
    cv.rect(36, 19, 59, 22, C("teal", 0))
    cv.hline(37, 58, 19, C("yellow", 5))
    cv.hline(37, 58, 20, C("teal", 3))
    cv.hline(37, 58, 21, C("cha", 2))

    # Waisted Double-Gourd Antique Copper/Bronze Cupola (`y=5..18, cx=47.5`)
    for y in range(5, 19):
        if y >= 12:
            # Lower wide gourd belly (`hw = 7.0`)
            t_b = (y - 15.0) / 3.8
            hw = 7.2 - 1.4 * (t_b * t_b)
        elif y in (10, 11):
            # Constricted bronze gourd waist (`hw = 4.5`)
            hw = 4.6
        else:
            # Upper gourd bulb (`y=5..9, hw = 5.6`)
            t_u = (y - 7.2) / 2.8
            hw = 5.6 - 1.5 * (t_u * t_u)

        x_min = int(round(47.5 - hw))
        x_max = int(round(47.5 + hw))
        for x in range(x_min, x_max + 1):
            if x in (x_min, x_max):
                cv.p(x, y, C("cha", 0))
            elif y == 11:
                # Gilded waist band with verdigris stud
                cv.p(x, y, C("yellow", 5 if x < 48 else 3))
            elif y in (13, 14, 15) and (x in (44, 47, 48, 51)):
                # Blazing golden furnace vent louvers (`연단 화구`)!
                cv.p(x, y, C("yellow", 5) if y == 14 else C("orange", 5))
            else:
                # Burnished antique bronze shading + subtle teal verdigris highlight
                if x <= 44:
                    cv.p(x, y, C("yellow", 4) if y < 9 else C("orange", 4))
                elif x <= 48:
                    cv.p(x, y, C("cha", 5 if y % 2 == 0 else 4))
                elif x <= 51:
                    cv.p(x, y, C("cha", 3))
                else:
                    cv.p(x, y, C("teal", 1) if y > 13 else C("cha", 2))

    # Slotted Bronze Pagoda Smoke Cap (`x=41..54, y=3..5`)
    cv.hline(41, 54, 5, C("yellow", 4))
    cv.hline(43, 52, 4, C("yellow", 5))
    cv.hline(46, 49, 3, C("yellow", 5))
    cv.p(47, 2, C("white", 6))

    # Mystic Alchemical Elixir Smoke Wisps (`연단 영기/연기`, binary-alpha crisp pixel puffs!)
    smoke_puffs = [
        (51, 2, 1.6, "white", 6),
        (55, 1, 2.1, "coolwhite", 5),
        (60, 1, 2.3, "coolwhite", 4),
        (65, 2, 1.8, "coolwhite", 3),
    ]
    for sx, sy, sr, sramp, sidx in smoke_puffs:
        for y in range(max(0, int(sy - sr - 1)), int(sy + sr + 2)):
            for x in range(int(sx - sr - 1), int(sx + sr + 2)):
                if math.hypot(x - sx, y - sy) <= sr:
                    cv.p_under(x, y, C(sramp, sidx if y <= sy else max(2, sidx - 1)))

    # 7. Forecourt Props: Twin Bronze Tripod Pill Censers & Celadon Elixir Gourd Rack!
    _draw_bronze_tripod_censer(cv, 20, 88)
    _draw_bronze_tripod_censer(cv, 75, 88)

    # Small wooden stand of sealed jade/celadon elixir gourd bottles (`단약 옥병 가대`, x=26..32, y=74..80)
    cv.rect(26, 77, 32, 80, C("wood", 1))
    cv.hline(26, 32, 77, C("cedar", 4))
    for gx in (27, 30):
        cv.rect(gx, 74, gx + 1, 76, C("teal", 4))
        cv.p(gx, 74, C("teal", 5))
        cv.p(gx, 73, C("red", 4))  # crimson talisman stopper

    return cv


# ==============================================================================
# CLI Entrypoint & Built-In Strict Palette/Alpha Verification
# ==============================================================================

BUILDERS = [
    ("mu-w12-herb-drying-pavilion.png", build_herb_drying_pavilion, (96, 96)),
    ("mu-w12-river-ferry-dock.png", build_river_ferry_dock, (96, 64)),
    ("mu-w12-sutra-pagoda.png", build_sutra_pagoda, (96, 144)),
    ("mu-w12-alchemy-furnace-hall.png", build_alchemy_furnace_hall, (96, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output directory for generated 1x PNGs",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    all_ok = True
    for filename, builder, expected_size in BUILDERS:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, (
            f"{filename}: {(cv.w, cv.h)} != {expected_size}"
        )
        out_path = out_dir / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
