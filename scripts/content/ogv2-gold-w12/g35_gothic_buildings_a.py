#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G35) — Gothic-Manor Grand Gothic Architecture A.

Generates ONLY 3 Landmark Museum-Grade 3/4 Pixel-Art Gothic Buildings
strictly locked to `palettes/gothic-manor.json` (pv=0, av=0, zero #000000):

  1. gm-w12-manor-main-wing.png (160x128, 10x8) — 폭풍의 고딕 대저택 본관
     Victorian-Gothic aristocratic mansion main wing with steep 3/4 Mansard
     blue-grey fish-scale slate roof, wrought-iron widow's-walk cresting,
     2 tall corbeled stone chimneys, flanking octagonal corner turrets with
     pointed spirelets & lucarnes, central 3/4 gabled attic pediment with
     jewel-toned Gothic rose window, 2-story rusticated ashlar stone facade
     divided by quoins & pilasters, lit pointed mullion windows with crimson
     velvet drapes & candelabra, and a projecting columned stone portico at
     bottom center (dx=4..5, x=64..95) with double arched oak doors, brass
     knockers, twin gaslight sconces & cascading stone steps.

  2. gm-w12-crimson-chapel.png  (128x144,  8x9) — 핏빛 스테인드글라스 고딕 예배당
     Soaring High-Gothic family chapel with steep 3/4 dark-slate nave roof,
     central north/front belfry spire crowned by an ornate wrought-iron Gothic
     cross finial, stepped flying & engaged stone buttresses with crocketed
     pinnacles along both flanks, giant central crimson-and-sapphire Gothic
     Rose Stained-Glass Window, flanking tall pointed lancet stained-glass
     windows, perched stone gargoyle waterspouts at the eaves, and a deeply
     recessed pointed-arch tympanum portal at bottom center (dx=3..4, x=48..79)
     with iron-studded double oak doors & flickering wrought-iron braziers.

  3. gm-w12-clock-belltower.png ( 80x144,  5x9) — 자정 괘종 종탑 별관
     Haunted midnight Gothic clock & belltower annex with steep 4-sided 3/4
     swept witch-hat dark-slate spire roof, verdigris copper lightning rod &
     spire dormer vents, open stone belfry arcade revealing a heavy cast-bronze
     bell & 4 corner perched stone gargoyles, giant illuminated circular
     Victorian clock face (backlit cream/amber dial, crisp Roman numeral tick
     marks & midnight hands pointing to XII), narrow vertical stairwell slit
     windows along the coursed-stone shaft, and arched iron-bound oak base door
     (dx=2, x=24..55) with worn stone steps & glowing gas lantern.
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
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g35"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    # Semantic Gothic aliases composed strictly of existing gothic-manor.json colors:
    ramps["slate"] = list(ramps["ibushi"])
    ramps["brass"] = list(ramps["yellow"])
    ramps["purple"] = [
        ramps["ink"][0],
        ramps["ink"][1],
        ramps["ink"][2],
        ramps["pink"][1],
        ramps["pink"][2],
        ramps["navy"][4],
    ]
    ramps["warm"] = [
        ramps["orange"][1],
        ramps["orange"][2],
        ramps["orange"][3],
        ramps["orange"][4],
        ramps["yellow"][4],
        ramps["yellow"][5],
        ramps["cream"][6],
    ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Exact integer RGBA pixel canvas with binary alpha and material primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_if_empty(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outer: Color,
        hi_tl: Color,
        sh_br: Color,
        fill: Color | None = None,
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
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def sprite(self, x0: int, y0: int, rows: list[str], cmap: dict[str, Color]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.p(x0 + dx, y0 + dy, cmap[ch])

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Shared Victorian & High-Gothic Architectural Craft Library
# ==============================================================================


def slate_shingle_pixel(
    x: int,
    y: int,
    y0: int,
    tone_shift: int = 0,
    diamond: bool = True,
    seed: int = 11,
) -> Color:
    """Compute a crisp fish-scale / diamond blue-slate roof pixel in kawara/tile/teal."""
    ry = y - y0
    course = ry // 4
    in_y = ry % 4
    stagger = (course % 2) * 3
    sx = (x + stagger) % 6
    h = _hnoise(x // 3, course, seed)

    # Bottom scalloped / diamond overlap shadow of each slate course
    if diamond:
        # Diamond / pointed fish-scale tail: dips at sx in (2, 3) on row 3, steps on row 2
        if (in_y == 3 and sx in (2, 3)) or (in_y == 2 and sx in (1, 4)) or (
            in_y == 1 and sx in (0, 5)
        ):
            idx = max(0, 1 + min(0, tone_shift))
            return C("kawara", idx)
        # Vertical seam at top of diamond
        if in_y == 0 and sx == 0:
            return C("kawara", max(1, 2 + tone_shift))
    else:
        if in_y == 3:
            return C("kawara", max(0, 1 + min(0, tone_shift)))
        if sx == 0 and in_y < 3:
            return C("kawara", max(1, 2 + tone_shift))

    base = 3 + tone_shift
    if h < 26:
        base -= 1
    elif h > 218:
        base += 1

    # Sunlit upper bevel on individual slate tabs
    if in_y == 0 and sx in (2, 3) and tone_shift >= 0:
        base += 1

    # Occasional weathered verdigris / storm-wet blue-slate tile
    if h in (71, 72) and base >= 2:
        return C("teal", min(3, max(1, base - 1)))
    if h in (140, 141, 142):
        return C("tile", min(5, max(1, base)))

    return C("kawara", max(0, min(6, base)))


def fill_trapezoid_slate_roof(
    cv: Canvas,
    y0: int,
    y1: int,
    top_x0: float,
    top_x1: float,
    bot_x0: float,
    bot_x1: float,
    diamond: bool = True,
    seed: int = 17,
    verdigris_ridge: bool = True,
) -> None:
    """Render a steep 3/4 trapezoidal blue-grey slate roof with top-left daylight."""
    span_y = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = (y - y0) / span_y
        lx = int(round(top_x0 + (bot_x0 - top_x0) * t))
        rx = int(round(top_x1 + (bot_x1 - top_x1) * t))
        mid_x = (lx + rx) * 0.5
        half_w = max(1.0, (rx - lx) * 0.5)
        for x in range(lx, rx + 1):
            if x == lx:
                cv.p(x, y, C("kawara", 0))
            elif x == rx:
                cv.p(x, y, C("kawara", 0))
            elif x == lx + 1:
                cv.p(x, y, C("kawara", 5))
            elif x == rx - 1:
                cv.p(x, y, C("kawara", 1))
            else:
                rel = (x - mid_x) / half_w
                shift = 1 if rel < -0.35 else (-1 if rel > 0.42 else 0)
                if y < y0 + 5:
                    shift = min(2, shift + 1)
                cv.p(x, y, slate_shingle_pixel(x, y, y0, shift, diamond=diamond, seed=seed))

    # Oxidized copper north ridge roll
    if verdigris_ridge:
        rx0 = int(round(top_x0))
        rx1 = int(round(top_x1))
        cv.hline(rx0, rx1, y0, C("kawara", 0))
        cv.hline(rx0 + 1, rx1 - 1, y0 + 1, C("teal", 4))
        cv.hline(rx0 + 1, rx1 - 1, y0 + 2, C("teal", 2))
        for x in range(rx0 + 3, rx1 - 2, 5):
            cv.p(x, y0 + 1, C("teal", 5))

    # Crisp drip-edge dentils along south eaves
    bx0 = int(round(bot_x0))
    bx1 = int(round(bot_x1))
    cv.hline(bx0, bx1, y1 - 1, C("kawara", 4))
    cv.hline(bx0, bx1, y1, C("kawara", 0))
    for x in range(bx0 + 2, bx1 - 1, 3):
        cv.p(x, y1 - 1, C("kawara", 6))


def draw_iron_widows_walk_cresting(
    cv: Canvas, x0: int, x1: int, y_base: int
) -> None:
    """Ornate Victorian wrought-iron roof cresting (fleur-de-lis finials & scrollwork)."""
    # Horizontal top & bottom wrought-iron rails
    cv.hline(x0, x1, y_base, C("kuro", 1))
    cv.hline(x0, x1, y_base - 3, C("kuro", 1))
    for x in range(x0, x1 + 1):
        dx = (x - x0) % 6
        if dx == 0:
            # Tall spear post with fleur-de-lis tip & oxidized brass/copper pinpoint
            cv.vline(x, y_base - 6, y_base, C("kuro", 0))
            cv.p(x, y_base - 7, C("steel", 3))
            cv.p(x - 1, y_base - 5, C("kuro", 2))
            cv.p(x + 1, y_base - 5, C("kuro", 1))
        elif dx == 3:
            # Secondary short Gothic cusp picket
            cv.vline(x, y_base - 4, y_base, C("kuro", 1))
            cv.p(x, y_base - 5, C("teal", 3))
        elif dx in (1, 5):
            # Delicate iron arch scroll between posts
            cv.p(x, y_base - 2, C("kuro", 2))


def draw_ashlar_masonry(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    course_h: int = 5,
    base_idx: int = 3,
    rusticated: bool = False,
    moss_rows: int = 0,
    seed: int = 31,
) -> None:
    """Sculpt coursed Victorian-Gothic grey limestone/ashlar blocks with mortar & moss."""
    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // course_h
        in_y = ry % course_h
        block_w = 9 if (course % 3 != 1) else 8
        stagger = (course * 5) % block_w

        for x in range(x0, x1 + 1):
            bx = (x - x0 + stagger) // block_w
            in_x = (x - x0 + stagger) % block_w
            h = _hnoise(bx + x0, course + y0, seed)

            # Horizontal mortar bed
            if in_y == course_h - 1:
                c = C("pavement", max(0, base_idx - 2)) if rusticated else C("stone", max(1, base_idx - 1))
                cv.p(x, y, c)
                continue

            # Vertical mortar joint
            if in_x == 0:
                cv.p(x, y, C("pavement", max(1, base_idx - 2)))
                continue

            # Block face tone
            idx = base_idx
            use_pavement = (h % 5 == 0)
            if h < 38:
                idx = max(1, base_idx - 1)
            elif h > 214:
                idx = min(5, base_idx + 1)

            # Top-left sunlit arris highlight on individual dressed stone blocks
            if in_y == 0 and in_x >= 1 and in_x <= block_w - 2:
                if rusticated or (h % 3 != 0):
                    idx = min(6, idx + 1)
            elif rusticated and in_y == course_h - 2:
                idx = max(1, idx - 1)

            # Subtle surface stone grain
            grain = _hnoise(x, y, seed + 9)
            if grain < 18:
                idx = max(1, idx - 1)
            elif grain > 242:
                idx = min(6, idx + 1)

            # Damp creeping moss near foundation rows
            dist_bot = y1 - y
            if moss_rows > 0 and dist_bot < moss_rows:
                mh = _hnoise(x, y, seed + 55)
                thresh = int(165 * (1.0 - dist_bot / max(1, moss_rows)))
                if mh < thresh:
                    m_idx = 1 if in_y >= course_h - 2 else (3 if mh < thresh // 3 else 2)
                    cv.p(x, y, C("moss", m_idx))
                    continue

            ramp = "pavement" if use_pavement else "stone"
            cv.p(x, y, C(ramp, idx))


def draw_corner_quoins(
    cv: Canvas,
    x_edge: int,
    y0: int,
    y1: int,
    side: str = "left",
    long_w: int = 6,
    short_w: int = 4,
    step_h: int = 5,
    tone_bias: int = 0,
) -> None:
    """Draw alternating long-and-short dressed Gothic corner quoins."""
    course = 0
    for y in range(y0, y1 + 1, step_h):
        ye = min(y1, y + step_h - 1)
        w = long_w if (course % 2 == 0) else short_w
        if side == "left":
            qx0, qx1 = x_edge, x_edge + w - 1
        else:
            qx0, qx1 = x_edge - w + 1, x_edge

        face = C("stone", max(2, min(5, 4 + tone_bias)))
        hi = C("stone", max(3, min(6, 5 + tone_bias)))
        sh = C("pavement", max(1, min(4, 2 + tone_bias)))

        cv.rect(qx0, y, qx1, ye, face)
        cv.hline(qx0, qx1, y, hi)
        cv.hline(qx0, qx1, ye, sh)
        if side == "left":
            cv.vline(qx0, y, ye, C("stone", 0))
            if qx0 + 1 <= qx1:
                cv.vline(qx0 + 1, y, ye - 1, hi)
            cv.vline(qx1, y, ye, sh)
        else:
            cv.vline(qx1, y, ye, C("stone", 0))
            cv.vline(qx0, y, ye - 1, hi)
            if qx1 - 1 >= qx0:
                cv.vline(qx1 - 1, y + 1, ye, sh)
        course += 1


def draw_corbeled_chimney(
    cv: Canvas, x0: int, y_top: int, y_base: int, w: int = 11, seed: int = 41
) -> None:
    """Draw a tall Victorian-Gothic stone chimney with corbel necking & clay pots."""
    x1 = x0 + w - 1
    # Main coursed stone chimney shaft (3/4 lit left, shaded right 3px cheek)
    shaft_y0 = y_top + 6
    draw_ashlar_masonry(cv, x0 + 1, shaft_y0, x1 - 1, y_base, course_h=4, base_idx=3, seed=seed)
    # 3/4 shaded right side return of chimney
    for y in range(shaft_y0, y_base + 1):
        cv.p(x0, y, C("stone", 0))
        cv.p(x0 + 1, y, C("stone", 5) if (y % 4 != 3) else C("stone", 2))
        cv.p(x1 - 2, y, C("pavement", 2))
        cv.p(x1 - 1, y, C("pavement", 1))
        cv.p(x1, y, C("stone", 0))

    # Stepped corbel stone cap at top of shaft
    cv.hline(x0 - 1, x1 + 1, shaft_y0, C("stone", 0))
    cv.hline(x0 - 1, x1 + 1, shaft_y0 - 1, C("stone", 4))
    cv.hline(x0, x1, shaft_y0 - 2, C("stone", 6))
    cv.hline(x0, x1, shaft_y0 - 3, C("stone", 0))
    cv.p(x0 - 1, shaft_y0 - 2, C("stone", 0))
    cv.p(x1 + 1, shaft_y0 - 2, C("stone", 0))
    cv.p(x1, shaft_y0 - 1, C("pavement", 2))

    # Twin octagonal terracotta chimney pots
    pot_xs = [x0 + 2, x1 - 4]
    for px in pot_xs:
        cv.rect(px, y_top, px + 2, shaft_y0 - 4, C("brick", 3))
        cv.vline(px, y_top, shaft_y0 - 4, C("brick", 5))
        cv.vline(px + 2, y_top, shaft_y0 - 4, C("brick", 1))
        cv.hline(px, px + 2, y_top, C("rooftile", 5))
        cv.p(px + 1, y_top - 1, C("kuro", 1))

    # Subtle storm-wind smoke curl drifting right
    cv.p_if_empty(pot_xs[0] + 2, y_top - 2, C("coolwhite", 2))
    cv.p_if_empty(pot_xs[0] + 3, y_top - 3, C("coolwhite", 1))
    cv.p_if_empty(pot_xs[1] + 2, y_top - 2, C("coolwhite", 2))

    # Verdigris copper roof flashing & 3/4 diagonal shadow cast onto roof slates
    cv.hline(x0, x1, y_base, C("teal", 3))
    cv.hline(x0 + 1, x1 + 1, y_base + 1, C("kawara", 0))
    for dy in range(0, 5):
        cv.p(x1 + 1, y_base - 4 + dy, C("kawara", 0))
        cv.p(x1 + 2, y_base - 3 + dy, C("kawara", 1))


def draw_3d_spire_lucarne(
    cv: Canvas, cx: int, y_apex: int, w: int = 9, h: int = 12, glow: str = "warm"
) -> None:
    """Draw a miniature 3/4 Gothic hooded spire dormer (lucarne) with receding ridge."""
    hw = w // 2
    x0, x1 = cx - hw, cx + hw
    y_eave = y_apex + 5
    y_bot = y_apex + h

    # 3/4 receding north ridge tie-back into spire slope
    for ry in range(y_apex - 2, y_apex + 1):
        cv.p(cx - 1, ry, C("teal", 4))
        cv.p(cx, ry, C("kawara", 5))
        cv.p(cx + 1, ry, C("kawara", 1))

    # Tiny finial pin
    cv.p(cx, y_apex - 3, C("brass", 4))

    # Sloped gable roof cheeks & stone raking coping
    for dy in range(0, y_eave - y_apex + 1):
        y = y_apex + dy
        span = int(round(dy * hw / max(1, y_eave - y_apex)))
        cv.hline(cx - span - 1, cx, y, C("stone", 5))
        cv.hline(cx, cx + span + 1, y, C("stone", 3))
        if span >= 2:
            cv.hline(cx - span + 1, cx + span - 1, y, C("stone", 3))
        cv.p(cx - span - 1, y, C("stone", 0))
        cv.p(cx + span + 1, y, C("stone", 0))

    # Dormer stone cheeks & warm glowing lancet opening
    cv.rect(x0, y_eave + 1, x1, y_bot, C("stone", 3))
    cv.vline(x0, y_eave + 1, y_bot, C("stone", 0))
    cv.vline(x0 + 1, y_eave + 1, y_bot - 1, C("stone", 5))
    cv.vline(x1 - 1, y_eave + 1, y_bot - 1, C("pavement", 2))
    cv.vline(x1, y_eave + 1, y_bot, C("stone", 0))

    # Pointed lancet slit inside lucarne
    wx0, wx1 = cx - max(1, hw - 2), cx + max(1, hw - 2)
    wy0, wy1 = y_eave + 1, y_bot - 2
    for y in range(wy0, wy1 + 1):
        for x in range(wx0, wx1 + 1):
            if y == wy0 and (x == wx0 or x == wx1) and (wx1 - wx0 >= 2):
                cv.p(x, y, C("stone", 1))
            else:
                if glow == "warm":
                    c = (
                        C("cream", 6)
                        if (x == cx and y >= wy1 - 2)
                        else (C("yellow", 4) if y >= (wy0 + wy1) // 2 else C("orange", 3))
                    )
                else:
                    c = C("navy", 1) if y < wy1 - 1 else C("orange", 3)
                cv.p(x, y, c)
    if wx1 - wx0 >= 2:
        cv.vline(cx, wy0, wy1, C("kuro", 1))

    # Projecting stone sill + cast shadow
    cv.hline(x0 - 1, x1 + 1, y_bot - 1, C("stone", 5))
    cv.hline(x0, x1, y_bot, C("stone", 0))


def draw_manor_lancet_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    candelabra: bool = True,
    seed: int = 61,
) -> None:
    """Sculpt a Victorian-Gothic pointed mullion window with crimson drapes & candlelight.

    w is typically 9..11px, h is typically 22..26px.
    """
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    cx = (x0 + x1) // 2
    arch_h = max(4, w // 2 + 1)
    y_spring = y0 + arch_h

    # 1) Pointed Gothic arch mask & outer sculpted stone hoodmold (dripstone + label stops)
    for y in range(y0 - 1, y1 + 2):
        for x in range(x0 - 1, x1 + 2):
            if y < y_spring:
                dy = y_spring - y
                max_dx = max(0.0, (w * 0.5 + 0.6) * (1.0 - (dy / (arch_h + 1.2)) ** 1.35))
                dist = abs(x - (x0 + x1) * 0.5)
                if dist <= max_dx + 1.15 and dist > max_dx:
                    # Stone dripstone hoodmold
                    c = C("stone", 5) if x <= cx else C("stone", 3)
                    if y == y0 - 1:
                        c = C("stone", 6)
                    cv.p(x, y, c)
                elif dist <= max_dx and dist > max_dx - 1.05:
                    cv.p(x, y, C("stone", 0))

    # Label-stop corbels at arch springing line
    cv.p(x0 - 1, y_spring, C("stone", 5))
    cv.p(x0 - 1, y_spring + 1, C("stone", 2))
    cv.p(x1 + 1, y_spring, C("stone", 4))
    cv.p(x1 + 1, y_spring + 1, C("pavement", 1))

    # Vertical stone jambs
    for y in range(y_spring, y1 - 1):
        cv.p(x0, y, C("stone", 0))
        cv.p(x1, y, C("stone", 0))
        cv.p(x0 - 1, y, C("stone", 5) if y % 4 != 3 else C("stone", 3))
        cv.p(x1 + 1, y, C("pavement", 2))

    # 2) Lit Interior Fill: Deep dark room + Parted Crimson Velvet Drapes + Warm Candelabra
    ix0, ix1 = x0 + 1, x1 - 1
    iy0, iy1 = y0 + 1, y1 - 2
    tie_y = iy0 + int((iy1 - iy0) * 0.58)

    for y in range(iy0, iy1 + 1):
        if y < y_spring:
            dy = y_spring - y
            max_dx = max(0.0, (w * 0.5 - 0.5) * (1.0 - (dy / (arch_h + 0.5)) ** 1.35))
        else:
            max_dx = w * 0.5

        for x in range(ix0, ix1 + 1):
            if abs(x - (x0 + x1) * 0.5) > max_dx:
                continue

            # Upper pointed tympanum: dark blue leaded diamond quarry glass
            if y < y_spring - 1:
                q = (x + y) % 3
                cv.p(x, y, C("navy", 2) if q == 0 else C("glass", 1))
                continue

            # Crimson velvet drapes sweeping down left & right jambs, gathered at tie_y
            dist_side = min(x - ix0, ix1 - x)
            drape_w = 2 if y <= tie_y else (1 if y <= tie_y + 3 else 2)
            if w <= 9:
                drape_w = 1 if y > tie_y - 1 else 2

            if dist_side < drape_w:
                if y == tie_y and dist_side == drape_w - 1:
                    # Gold/brass curtain tassel tie-back!
                    cv.p(x, y, C("brass", 4))
                else:
                    fold = (x + (y // 3)) % 2
                    is_left_curtain = (x - ix0) < (ix1 - x)
                    tone = 3 if (is_left_curtain and fold == 0) else (2 if fold == 0 else 1)
                    if y >= iy1 - 3 and dist_side == drape_w - 1:
                        tone = min(4, tone + 1)  # Warm candle glow catching velvet edge
                    cv.p(x, y, C("red" if tone >= 3 else "maple", tone))
                continue

            # Center room depth & warm flickering candelabra glow in lower half
            rel_y = (y - y_spring) / max(1, iy1 - y_spring)
            if candelabra and rel_y > 0.35:
                d_center = abs(x - cx)
                if y >= iy1 - 2 and x == cx:
                    cv.p(x, y, C("brass", 2))  # Brass candelabrum stem
                elif y == iy1 - 4 and d_center <= 1:
                    cv.p(x, y, C("cream", 6) if x == cx else C("yellow", 5))  # Candle flames
                elif y == iy1 - 3 and d_center <= 1:
                    cv.p(x, y, C("yellow", 4) if x == cx else C("brass", 3))  # Candelabra arms
                elif rel_y > 0.62:
                    cv.p(x, y, C("orange", 4) if d_center <= 1 else C("orange", 2))
                else:
                    cv.p(x, y, C("orange", 2) if d_center <= 1 else C("red", 0))
            else:
                # Deep shadowy Victorian parlor ceiling / wainscoting
                cv.p(x, y, C("ink", 1) if (_hnoise(x, y, seed) % 4 == 0) else C("darkwood", 1))

    # 3) Crisp Gothic Stone / Lead Y-Tracery Mullions
    if w >= 9:
        cv.vline(cx, y_spring - 1, iy1, C("kuro", 1))
        # Upper Y-fork tracery meeting the pointed arch
        cv.p(cx - 1, y_spring - 2, C("kuro", 1))
        cv.p(cx + 1, y_spring - 2, C("kuro", 1))
        cv.p(cx - 2, y_spring - 3, C("kuro", 1))
        cv.p(cx + 2, y_spring - 3, C("kuro", 1))
    transom_y = y_spring + (iy1 - y_spring) // 2 - 1
    cv.hline(ix0, ix1, transom_y, C("kuro", 1))

    # 4) Projecting Molded Stone Window Sill + Corbel Blocks
    cv.hline(x0 - 1, x1 + 1, y1 - 1, C("stone", 6))
    cv.hline(x0 - 1, x1 + 1, y1, C("stone", 3))
    cv.p(x0 - 2, y1 - 1, C("stone", 0))
    cv.p(x1 + 2, y1 - 1, C("stone", 0))
    cv.hline(x0, x1, y1 + 1, C("pavement", 0))
    cv.p(x0 + 1, y1 + 1, C("stone", 2))
    cv.p(x1 - 1, y1 + 1, C("stone", 2))


def draw_gothic_rose_window(
    cv: Canvas,
    cx: float,
    cy: float,
    radius: int,
    petals: int = 8,
    crimson_dominant: bool = False,
) -> None:
    """Sculpt a jewel-toned Gothic Rose Stained-Glass Window with radial lead tracery."""
    r_out = radius + 2.2
    ix0 = int(math.floor(cx - r_out - 1))
    ix1 = int(math.ceil(cx + r_out + 1))
    iy0 = int(math.floor(cy - r_out - 1))
    iy1 = int(math.ceil(cy + r_out + 1))

    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r_out:
                continue

            # Outer sculpted circular stone archivolt moulding (top-left sunlit, bottom-right recessed)
            if d > radius + 1.15:
                cv.p(x, y, C("stone", 0))
                continue
            if d > radius - 0.15:
                lit = (-dx - dy) / max(1.0, d)
                if lit > 0.35:
                    cv.p(x, y, C("stone", 6))
                elif lit > -0.25:
                    cv.p(x, y, C("stone", 4))
                else:
                    # Subtle warm crimson/gold stained-glass light reflecting on lower stone sill!
                    if crimson_dominant and dy > radius * 0.55 and abs(dx) < radius * 0.6:
                        cv.p(x, y, C("aka", 4))
                    else:
                        cv.p(x, y, C("pavement", 2))
                continue
            if d > radius - 1.15:
                cv.p(x, y, C("kuro", 0))
                continue

            # Radiant central quatrefoil hub
            if d <= 1.6:
                cv.p(x, y, C("cream", 6) if d < 0.9 else C("yellow", 5))
                continue
            if d <= 2.55:
                cv.p(x, y, C("kuro", 0))
                continue

            # Radial angle & petal sector
            ang = (math.atan2(dy, dx) + math.pi * 2.5) % (math.pi * 2.0)
            sector_span = (math.pi * 2.0) / petals
            sector = int(ang / sector_span)
            in_ang = abs((ang % sector_span) - sector_span * 0.5)

            # Radial lead tracery spokes & concentric Gothic cusping ring
            arc_len = d * in_ang
            ring_r = radius * 0.54
            if arc_len < 0.58 or abs(d - ring_r) < 0.52:
                cv.p(x, y, C("kuro", 0))
                continue

            # Outer trefoil cusp tips near perimeter
            if d > radius - 2.3 and in_ang > sector_span * 0.32:
                cv.p(x, y, C("kuro", 1))
                continue

            # Jewel-toned stained glass segments glowing from within
            inner = d < ring_r
            bright = 1 if (arc_len > 1.35 and (-dx * 0.3 - dy * 0.3) > -1.5) else 0
            if crimson_dominant:
                # Chapel rose window: intense blood-crimson, royal sapphire & fiery gold
                if inner:
                    if sector % 2 == 0:
                        cv.p(x, y, C("yellow", 4 + bright))
                    else:
                        cv.p(x, y, C("red", 3 + bright))
                else:
                    mod = sector % 4
                    if mod in (0, 2):
                        cv.p(x, y, C("red", 3 + bright) if d < radius - 2.5 else C("maple", 3 + bright))
                    elif mod == 1:
                        cv.p(x, y, C("blue", 3 + bright))
                    else:
                        cv.p(x, y, C("orange", 4 + bright))
            else:
                # Manor gable rose window: ruby, amethyst, sapphire, gold
                if inner:
                    cv.p(x, y, C("yellow", 4 + bright) if sector % 2 == 0 else C("orange", 3 + bright))
                else:
                    mod = sector % 4
                    if mod == 0:
                        cv.p(x, y, C("red", 3 + bright))
                    elif mod == 1:
                        cv.p(x, y, C("purple", 3 + bright))
                    elif mod == 2:
                        cv.p(x, y, C("blue", 3 + bright))
                    else:
                        cv.p(x, y, C("yellow", 3 + bright))


def draw_gaslight_sconce(cv: Canvas, cx: int, cy: int, bracket_dir: int = 0) -> None:
    """Draw a Victorian wrought-iron & brass gaslight wall sconce with warm halo."""
    # Subtle warm gaslight glow on surrounding stone blocks (without breaking alpha)
    for gy in range(cy - 3, cy + 5):
        for gx in range(cx - 3, cx + 4):
            d = abs(gx - cx) + abs(gy - cy)
            if d in (3, 4):
                old = cv.get(gx, gy)
                if old in (C("stone", 2), C("stone", 3), C("pavement", 2), C("pavement", 3)):
                    cv.p(gx, gy, C("cream", 2) if d == 3 else C("stone", 4))

    # Wrought-iron top finial & pagoda hood
    cv.p(cx, cy - 3, C("kuro", 0))
    cv.hline(cx - 2, cx + 2, cy - 2, C("kuro", 0))
    cv.hline(cx - 1, cx + 1, cy - 2, C("brass", 3))

    # Glowing glass lantern cage
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, C("yellow", 5))
    cv.p(cx, cy, C("cream", 6))
    cv.p(cx - 1, cy + 1, C("orange", 4))
    cv.p(cx + 1, cy + 1, C("orange", 4))
    cv.vline(cx - 2, cy - 1, cy + 1, C("kuro", 0))
    cv.vline(cx + 2, cy - 1, cy + 1, C("kuro", 0))

    # Bottom brass cup & wrought-iron scroll bracket
    cv.hline(cx - 1, cx + 1, cy + 2, C("brass", 2))
    cv.p(cx, cy + 3, C("kuro", 0))
    cv.p(cx, cy + 4, C("kuro", 1))
    if bracket_dir != 0:
        cv.p(cx + bracket_dir, cy + 2, C("kuro", 0))
        cv.p(cx + bracket_dir, cy + 3, C("kuro", 0))


def draw_perched_gargoyle(
    cv: Canvas, x_anchor: int, y_cornice: int, side: str = "left", small: bool = False
) -> None:
    """Sculpt a crouching Gothic horned/winged stone gargoyle waterspout at the eaves."""
    cmap = {
        "O": C("stone", 0),
        "D": C("pavement", 1),
        "M": C("stone", 3),
        "L": C("stone", 4),
        "H": C("stone", 5),
        "E": C("red", 3),
        "G": C("moss", 2),
    }
    if small:
        rows_l = [
            "...OHL..",
            "..OHMML.",
            "OOHLEDMO",
            ".OO.MDMO",
            "....OOOO",
        ]
    else:
        rows_l = [
            "....OHL..OH.",
            "...OHLHHOHL.",
            "..OHLMMMLMMO",
            "OOHMMEMMDMMO",
            "ODDDDMMMDGDO",
            "..OO..OOOOOO",
        ]
    if side == "left":
        cv.sprite(x_anchor, y_cornice - len(rows_l) + 1, rows_l, cmap)
    else:
        # Mirror horizontally and adjust top-left lighting to right-facing gargoyle
        cmap_r = {
            "O": C("stone", 0),
            "D": C("pavement", 1),
            "M": C("pavement", 3),
            "L": C("stone", 3),
            "H": C("stone", 5),
            "E": C("red", 3),
            "G": C("moss", 2),
        }
        rows_r = [row[::-1] for row in rows_l]
        cv.sprite(x_anchor, y_cornice - len(rows_r) + 1, rows_r, cmap_r)


# ==============================================================================
# BUILDING 1: gm-w12-manor-main-wing.png (160x128, 10x8 tiles)
# 폭풍의 고딕 대저택 본관 — Imposing Victorian-Gothic Aristocratic Mansion Main Wing
# ==============================================================================


def _draw_octagonal_turret_cone(
    cv: Canvas, cx: int, y_apex: int, y_eave: int, half_w_eave: int, seed: int
) -> None:
    """Sculpt a steep 3-facet octagonal Victorian-Gothic turret spirelet with finial."""
    # 1) Verdigris copper orb & wrought-iron Gothic cross/weathervane finial (y_apex-5..y_apex)
    cv.vline(cx, y_apex - 5, y_apex, C("kuro", 0))
    cv.hline(cx - 2, cx + 2, y_apex - 3, C("kuro", 0))
    cv.p(cx, y_apex - 5, C("brass", 4))
    cv.p(cx - 2, y_apex - 3, C("teal", 3))
    cv.p(cx + 2, y_apex - 3, C("teal", 2))
    # Copper finial ball at apex
    cv.rect(cx - 1, y_apex - 1, cx + 1, y_apex, C("teal", 3))
    cv.p(cx - 1, y_apex - 1, C("teal", 5))
    cv.p(cx + 1, y_apex, C("teal", 1))

    # 2) Steep 3-facet octagonal slate cone (NW sunlit facet, S mid facet, NE shaded facet)
    h = max(1, y_eave - y_apex)
    for y in range(y_apex + 1, y_eave + 1):
        t = (y - y_apex) / h
        # Slight Victorian flared kick at lowest 4 rows of eave
        flare = 1.0 if y < y_eave - 3 else 1.0 + (y - (y_eave - 3)) * 0.045
        hw = int(round(half_w_eave * (t**0.94) * flare))
        lx, rx = cx - hw, cx + hw
        # Octagonal hip ribs at roughly -0.38 and +0.38 of half-width
        rib_l = cx - max(1, int(round(hw * 0.40)))
        rib_r = cx + max(1, int(round(hw * 0.40)))

        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.p(x, y, C("kawara", 0))
            elif x == lx + 1:
                cv.p(x, y, C("kawara", 6) if y % 3 != 0 else C("teal", 4))
            elif x == rx - 1:
                cv.p(x, y, C("kuro", 0))
            elif hw >= 4 and x == rib_l:
                # Sunlit copper/slate octagonal hip rib
                cv.p(x, y, C("kawara", 5) if (y - y_apex) % 4 != 3 else C("teal", 3))
            elif hw >= 4 and x == rib_r:
                # Shaded octagonal hip rib
                cv.p(x, y, C("kawara", 1))
            elif x < rib_l:
                # Sunlit left-angled octagonal facet
                cv.p(x, y, slate_shingle_pixel(x, y, y_apex, tone_shift=1, diamond=True, seed=seed))
            elif x <= rib_r:
                # Front octagonal facet
                cv.p(x, y, slate_shingle_pixel(x, y, y_apex, tone_shift=0, diamond=True, seed=seed + 3))
            else:
                # Deep storm-shadowed right octagonal facet
                c = slate_shingle_pixel(x, y, y_apex, tone_shift=-2, diamond=True, seed=seed + 7)
                if c == C("kawara", 2) and (x + y) % 2 == 0:
                    c = C("kuro", 1)
                cv.p(x, y, c)

    # Eave dentils & copper drip flashing
    cv.hline(cx - half_w_eave - 1, cx + half_w_eave + 1, y_eave - 1, C("kawara", 4))
    for x in range(cx - half_w_eave + 1, cx + half_w_eave, 3):
        cv.p(x, y_eave - 1, C("teal", 4) if x < cx else C("kawara", 5))
    cv.hline(cx - half_w_eave - 1, cx + half_w_eave + 1, y_eave, C("kawara", 0))

    # Hooded spire lucarne dormer glowing with warm attic candlelight
    draw_3d_spire_lucarne(cv, cx, y_apex + 17, w=9, h=13, glow="warm")


def _draw_octagonal_turret_shaft(
    cv: Canvas, cx: int, y_top: int, y_bot: int, half_w: int, seed: int
) -> None:
    """Sculpt a 3-facet octagonal ashlar stone turret shaft with corbeled cornice."""
    x0, x1 = cx - half_w, cx + half_w
    rib_l = cx - int(round(half_w * 0.54))
    rib_r = cx + int(round(half_w * 0.54))

    # Left angled sunlit facet, center front facet, right angled shaded facet
    draw_ashlar_masonry(cv, x0 + 1, y_top, rib_l - 1, y_bot, course_h=5, base_idx=4, moss_rows=7, seed=seed)
    draw_ashlar_masonry(cv, rib_l + 1, y_top, rib_r - 1, y_bot, course_h=5, base_idx=3, moss_rows=7, seed=seed + 5)
    draw_ashlar_masonry(cv, rib_r + 1, y_top, x1 - 1, y_bot, course_h=5, base_idx=2, moss_rows=7, seed=seed + 9)

    # Outer material-colored stone contours & octagonal vertical angle ribs
    cv.vline(x0, y_top, y_bot, C("stone", 0))
    cv.vline(x1, y_top, y_bot, C("stone", 0))
    for y in range(y_top, y_bot + 1):
        cv.p(x0 + 1, y, C("stone", 5) if y % 5 != 4 else C("stone", 3))
        cv.p(rib_l, y, C("stone", 5) if y % 5 != 4 else C("stone", 2))
        cv.p(rib_r, y, C("pavement", 1) if y % 5 != 4 else C("stone", 0))
        cv.p(x1 - 1, y, C("pavement", 1))

    # Corbeled stone machicolation cornice directly beneath the turret cone (y_top..y_top+4)
    cv.hline(x0 - 1, x1 + 1, y_top, C("stone", 6))
    cv.hline(x0 - 1, x1 + 1, y_top + 1, C("stone", 4))
    cv.p(x0 - 2, y_top, C("stone", 0))
    cv.p(x1 + 2, y_top, C("stone", 0))
    cv.p(x0 - 2, y_top + 1, C("stone", 0))
    cv.p(x1 + 2, y_top + 1, C("stone", 0))
    cv.hline(x0 - 1, x1 + 1, y_top + 2, C("pavement", 1))
    # Corbel brackets every 4px
    for bx in range(x0 + 1, x1, 4):
        tone = 5 if bx < cx else 3
        cv.rect(bx, y_top + 2, bx + 1, y_top + 3, C("stone", tone))
        cv.p(bx + 2, y_top + 3, C("pavement", 0))


def build_manor_main_wing() -> Canvas:
    """Build gm-w12-manor-main-wing.png (160x128, 10x8 tiles)."""
    cv = Canvas(160, 128)

    # ------------------------------------------------------------------
    # 1. Deep 3/4 Mansard Blue-Grey Slate Roof + Widow's Walk Cresting
    # ------------------------------------------------------------------
    # Wrought-iron widow's-walk balustrade on top flat Mansard deck (x=33..126, y=5..13)
    draw_iron_widows_walk_cresting(cv, 34, 125, y_base=12)
    # Oxidized copper & lead Mansard upper deck curb (y=13..15)
    cv.hline(32, 127, 13, C("kawara", 0))
    cv.hline(33, 126, 14, C("teal", 4))
    cv.hline(33, 126, 15, C("kawara", 5))

    # Upper Mansard slope (y=15..28) & Lower steep Mansard skirt (y=29..48)
    fill_trapezoid_slate_roof(
        cv,
        y0=15,
        y1=28,
        top_x0=32,
        top_x1=127,
        bot_x0=28,
        bot_x1=131,
        diamond=True,
        seed=101,
        verdigris_ridge=False,
    )
    # Molded copper Mansard curb rib at y=28..29
    cv.hline(28, 131, 28, C("teal", 4))
    cv.hline(28, 131, 29, C("kawara", 1))
    fill_trapezoid_slate_roof(
        cv,
        y0=30,
        y1=48,
        top_x0=28,
        top_x1=131,
        bot_x0=25,
        bot_x1=134,
        diamond=True,
        seed=109,
        verdigris_ridge=False,
    )

    # 2 Tall Corbeled Stone Chimneys rising through the Mansard roof (x=44..54 & x=105..115)
    draw_corbeled_chimney(cv, x0=44, y_top=3, y_base=24, w=11, seed=121)
    draw_corbeled_chimney(cv, x0=105, y_top=3, y_base=24, w=11, seed=131)

    # Twin 3/4 Dormer Gables on the recessed Mansard bays (x=46 & x=113, y=30..45)
    draw_3d_spire_lucarne(cv, cx=46, y_apex=31, w=9, h=14, glow="warm")
    draw_3d_spire_lucarne(cv, cx=113, y_apex=31, w=9, h=14, glow="warm")

    # ------------------------------------------------------------------
    # 2. Recessed Curtain Bays & Central Grand Pavilion Facade (y=48..122)
    # ------------------------------------------------------------------
    # Molded stone eaves cornice across recessed wings (x=34..125, y=48..51)
    cv.hline(34, 125, 48, C("stone", 6))
    cv.hline(34, 125, 49, C("stone", 4))
    cv.hline(34, 125, 50, C("pavement", 1))
    for dx in range(36, 124, 4):
        cv.p(dx, 50, C("stone", 4))

    # Recessed Curtain Walls (x=36..57 & x=102..123): slightly darker tone for 3D setback!
    draw_ashlar_masonry(cv, 36, 51, 57, 84, course_h=5, base_idx=2, seed=201)
    draw_ashlar_masonry(cv, 102, 51, 123, 84, course_h=5, base_idx=2, seed=205)
    draw_ashlar_masonry(
        cv, 36, 88, 57, 117, course_h=5, base_idx=2, rusticated=True, moss_rows=6, seed=211
    )
    draw_ashlar_masonry(
        cv, 102, 88, 123, 117, course_h=5, base_idx=2, rusticated=True, moss_rows=6, seed=215
    )
    # Vertical shadow cast by projecting turrets & central pavilion onto recessed bays
    cv.vline(37, 51, 117, C("pavement", 0))
    cv.vline(38, 51, 117, C("pavement", 1))
    cv.vline(103, 51, 117, C("pavement", 0))
    cv.vline(104, 51, 117, C("pavement", 1))

    # Central Grand Gabled Pavilion Wall (x=56..103, y=50..118)
    draw_ashlar_masonry(cv, 56, 50, 103, 84, course_h=5, base_idx=3, seed=221)
    draw_ashlar_masonry(
        cv, 56, 88, 103, 118, course_h=5, base_idx=3, rusticated=True, moss_rows=5, seed=225
    )

    # ------------------------------------------------------------------
    # 3. Central 3/4 Gabled Attic Pediment & Gothic Rose Window (x=52..107, y=13..51)
    # ------------------------------------------------------------------
    # TRUE 3/4 Gable Projection: Receding north ridge & visible sloped slate roof cheeks!
    # North ridge runs from y=14 (main roof deck) forward to gable apex at y=19 (cx=79..80)
    for ry in range(14, 20):
        cv.hline(78, 81, ry, C("teal", 4))
        cv.p(78, ry, C("kawara", 0))
        cv.p(81, ry, C("kawara", 0))
    # Stone pinnacle finial crowning the central gable apex (x=78..81, y=10..18)
    cv.vline(79, 10, 14, C("kuro", 0))
    cv.vline(80, 11, 14, C("steel", 3))
    cv.hline(78, 81, 12, C("kuro", 0))
    cv.rect(78, 15, 81, 18, C("stone", 5))
    cv.vline(78, 15, 18, C("stone", 0))
    cv.vline(81, 15, 18, C("stone", 0))
    cv.p(80, 16, C("stone", 3))

    # 3/4 Sloped Slate Roof Cheeks behind the front stone raking coping + front ashlar tympanum
    gable_apex_y = 19
    gable_eave_y = 49
    half_span_eave = 27  # x = 52..107
    for y in range(gable_apex_y, gable_eave_y + 1):
        t = (y - gable_apex_y) / (gable_eave_y - gable_apex_y)
        span = int(round(2 + (half_span_eave - 2) * t))
        lx = 79 - span
        rx = 80 + span

        # Visible 3/4 sloped roof planes receding 5px northward on each flank of gable!
        cheek_w = 5
        for cx_l in range(lx - cheek_w, lx):
            if y >= 15:
                if cx_l == lx - cheek_w:
                    cv.p(cx_l, y, C("kawara", 0))
                else:
                    cv.p(cx_l, y, slate_shingle_pixel(cx_l, y, 15, tone_shift=2, diamond=True, seed=77))
        for cx_r in range(rx + 1, rx + cheek_w + 1):
            if y >= 15:
                if cx_r == rx + cheek_w:
                    cv.p(cx_r, y, C("kawara", 0))
                else:
                    cv.p(cx_r, y, slate_shingle_pixel(cx_r, y, 15, tone_shift=-2, diamond=True, seed=79))

        # Interior ashlar stone tympanum of central gable
        if rx - lx >= 4:
            draw_ashlar_masonry(cv, lx + 2, y, rx - 2, y, course_h=5, base_idx=3, seed=233)

        # Molded raking stone coping + Gothic crockets every 4 rows
        cv.p(lx, y, C("stone", 0))
        cv.p(lx + 1, y, C("stone", 6))
        cv.p(lx + 2, y, C("stone", 4))
        cv.p(rx - 2, y, C("stone", 4))
        cv.p(rx - 1, y, C("stone", 3))
        cv.p(rx, y, C("stone", 0))
        # Cast shadow under raking coping onto tympanum
        if lx + 3 < rx - 3:
            cv.p(lx + 3, y, C("pavement", 2))
        if (y - gable_apex_y) % 5 == 2 and y < gable_eave_y - 3:
            # Carved stone crocket buds along gable slopes
            cv.p(lx - 1, y - 1, C("stone", 6))
            cv.p(rx + 1, y - 1, C("stone", 4))

    # Horizontal Attic Pediment Stringcourse with dentils (x=53..106, y=49..51)
    cv.hline(53, 106, 49, C("stone", 5))
    cv.hline(53, 106, 50, C("pavement", 1))
    for x in range(56, 104, 4):
        cv.p(x, 50, C("stone", 4))

    # Jewel-Toned Gothic Rose Window in Central Attic Pediment (cx=79.5, cy=36.5, r=9)
    draw_gothic_rose_window(cv, cx=79.5, cy=36.5, radius=9, petals=8, crimson_dominant=False)

    # Fluted Gothic Pilasters & Alternating Quoins framing Central Pavilion (x=56..60 & x=99..103)
    draw_corner_quoins(cv, 56, 51, 84, side="left", long_w=5, short_w=3, step_h=5)
    draw_corner_quoins(cv, 103, 51, 84, side="right", long_w=5, short_w=3, step_h=5)
    draw_corner_quoins(cv, 56, 88, 118, side="left", long_w=5, short_w=3, step_h=5)
    draw_corner_quoins(cv, 103, 88, 118, side="right", long_w=5, short_w=3, step_h=5)

    # ------------------------------------------------------------------
    # 4. Flanking Octagonal Corner Turrets (Left cx=21, Right cx=138)
    # ------------------------------------------------------------------
    _draw_octagonal_turret_shaft(cv, cx=21, y_top=46, y_bot=119, half_w=15, seed=301)
    _draw_octagonal_turret_shaft(cv, cx=138, y_top=46, y_bot=119, half_w=15, seed=311)
    _draw_octagonal_turret_cone(cv, cx=21, y_apex=6, y_eave=46, half_w_eave=17, seed=321)
    _draw_octagonal_turret_cone(cv, cx=138, y_apex=6, y_eave=46, half_w_eave=17, seed=331)

    # ------------------------------------------------------------------
    # 5. Inter-Story Molded Stone Belt Course & Plinth Water-Table
    # ------------------------------------------------------------------
    # Continuous projecting belt course at 2F/1F division (y=85..87) following 3D projections
    for seg_x0, seg_x1, hi_idx in ((5, 37, 6), (37, 56, 5), (55, 104, 6), (103, 122, 5), (122, 154, 6)):
        cv.hline(seg_x0, seg_x1, 85, C("stone", hi_idx))
        cv.hline(seg_x0, seg_x1, 86, C("stone", hi_idx - 2))
        cv.hline(seg_x0, seg_x1, 87, C("pavement", 0))
        cv.p(seg_x0, 85, C("stone", 0))
        cv.p(seg_x1, 85, C("stone", 0))

    # Heavy Chamfered Granite/Ashlar Foundation Plinth (y=117..123)
    for seg_x0, seg_x1 in ((5, 37), (37, 59), (100, 122), (122, 154)):
        cv.hline(seg_x0, seg_x1, 117, C("stone", 5))
        draw_ashlar_masonry(
            cv, seg_x0 + 1, 118, seg_x1 - 1, 122, course_h=3, base_idx=2, moss_rows=4, seed=401
        )
        cv.vline(seg_x0, 117, 123, C("stone", 0))
        cv.vline(seg_x1, 117, 123, C("stone", 0))
        cv.hline(seg_x0, seg_x1, 123, C("stone", 0))

    # ------------------------------------------------------------------
    # 6. Lit 2F & 1F Pointed Mullion Windows (Crimson Drapes & Candelabra)
    # ------------------------------------------------------------------
    # Left Turret Windows (2F & 1F twin narrow lancets)
    draw_manor_lancet_window(cv, x0=10, y0=54, w=9, h=25, candelabra=True, seed=501)
    draw_manor_lancet_window(cv, x0=23, y0=54, w=9, h=25, candelabra=True, seed=502)
    draw_manor_lancet_window(cv, x0=10, y0=91, w=9, h=23, candelabra=True, seed=503)
    draw_manor_lancet_window(cv, x0=23, y0=91, w=9, h=23, candelabra=True, seed=504)

    # Recessed Curtain Bay Windows (2F & 1F)
    draw_manor_lancet_window(cv, x0=42, y0=56, w=10, h=24, candelabra=True, seed=505)
    draw_manor_lancet_window(cv, x0=108, y0=56, w=10, h=24, candelabra=True, seed=506)
    draw_manor_lancet_window(cv, x0=42, y0=92, w=10, h=22, candelabra=True, seed=507)
    draw_manor_lancet_window(cv, x0=108, y0=92, w=10, h=22, candelabra=True, seed=508)

    # Central Pavilion Flanking 2F Windows + Heraldic Manor Crest Shield
    draw_manor_lancet_window(cv, x0=61, y0=52, w=9, h=19, candelabra=True, seed=509)
    draw_manor_lancet_window(cv, x0=90, y0=52, w=9, h=19, candelabra=True, seed=510)

    # Carved Aristocratic Heraldic Coat-of-Arms Shield at center 2F (x=76..83, y=54..63)
    cv.box(76, 54, 83, 60, C("stone", 0), C("stone", 4))
    cv.hline(76, 83, 54, C("stone", 6))
    cv.rect(77, 55, 79, 59, C("red", 3))
    cv.rect(80, 55, 82, 59, C("navy", 3))
    cv.hline(77, 82, 61, C("red", 2))
    cv.hline(78, 81, 62, C("stone", 0))
    cv.p(79, 57, C("brass", 4))
    cv.p(80, 57, C("brass", 4))

    # Right Turret Windows (2F & 1F twin narrow lancets)
    draw_manor_lancet_window(cv, x0=127, y0=54, w=9, h=25, candelabra=True, seed=511)
    draw_manor_lancet_window(cv, x0=140, y0=54, w=9, h=25, candelabra=True, seed=512)
    draw_manor_lancet_window(cv, x0=127, y0=91, w=9, h=23, candelabra=True, seed=513)
    draw_manor_lancet_window(cv, x0=140, y0=91, w=9, h=23, candelabra=True, seed=514)

    # ------------------------------------------------------------------
    # 7. Grand Projecting Columned Stone Portico Entrance (dx=4..5, x=60..99)
    # ------------------------------------------------------------------
    # True 3/4 Portico Pitched Slate Roof & Pediment projecting forward (y=72..86)
    # Receding north ridge from central facade (y=72) forward to portico pediment apex (y=76)
    fill_trapezoid_slate_roof(
        cv,
        y0=72,
        y1=84,
        top_x0=65,
        top_x1=94,
        bot_x0=59,
        bot_x1=100,
        diamond=True,
        seed=601,
        verdigris_ridge=True,
    )
    # Portico front stone raking pediment (apex x=79..80, y=75 -> eaves x=59..100, y=85)
    for y in range(75, 86):
        span = int(round(1 + 19 * (y - 75) / 10.0))
        lx, rx = 79 - span, 80 + span
        if rx - lx >= 4:
            cv.hline(lx + 2, rx - 2, y, C("stone", 4) if y % 3 != 0 else C("stone", 3))
        cv.p(lx, y, C("stone", 0))
        cv.p(lx + 1, y, C("stone", 6))
        cv.p(rx - 1, y, C("stone", 3))
        cv.p(rx, y, C("stone", 0))
    # Carved crimson/gold rosette relief in portico tympanum (x=78..81, y=78..82)
    cv.box(78, 78, 81, 82, C("stone", 2), C("red", 3))
    cv.p(79, 80, C("brass", 4))
    cv.p(80, 80, C("brass", 4))
    # Portico entablature cornice (x=59..100, y=85..88)
    cv.hline(59, 100, 85, C("stone", 6))
    cv.hline(59, 100, 86, C("stone", 4))
    cv.hline(60, 99, 87, C("pavement", 1))
    cv.hline(60, 99, 88, C("stone", 0))

    # Deep vaulted porch recess & Clustered Gothic Stone Columns (x=60..99, y=89..118)
    cv.rect(66, 89, 93, 118, C("pavement", 0))
    draw_ashlar_masonry(cv, 67, 89, 92, 118, course_h=4, base_idx=1, seed=611)

    # Paired Clustered Stone Columns on Left (x=60..66) & Right (x=93..99)
    for col_x0, is_left in ((60, True), (93, False)):
        col_x1 = col_x0 + 6
        # Foliate Gothic capital (y=89..92)
        cv.rect(col_x0, 89, col_x1, 91, C("stone", 5 if is_left else 4))
        cv.hline(col_x0, col_x1, 89, C("stone", 6))
        cv.hline(col_x0 + 1, col_x1 - 1, 92, C("pavement", 2))
        cv.vline(col_x0, 89, 118, C("stone", 0))
        cv.vline(col_x1, 89, 118, C("stone", 0))
        # Fluted column shaft (y=93..113)
        for y in range(93, 114):
            cv.p(col_x0 + 1, y, C("stone", 6 if is_left else 5))
            cv.p(col_x0 + 2, y, C("stone", 4))
            cv.p(col_x0 + 3, y, C("pavement", 2))  # Central cluster flute
            cv.p(col_x0 + 4, y, C("stone", 4))
            cv.p(col_x0 + 5, y, C("pavement", 2 if is_left else 1))
        # Molded pedestal base (y=114..118)
        cv.hline(col_x0, col_x1, 114, C("stone", 6))
        cv.rect(col_x0 + 1, 115, col_x1 - 1, 118, C("stone", 4 if is_left else 3))

    # Pointed Stone Entrance Archivolt & Double Arched Carved Oak Doors (x=69..90, y=91..118)
    # Stone pointed arch surround
    for y in range(91, 100):
        dy = 100 - y
        span = max(2, int(round(11 * (1.0 - (dy / 10.0) ** 1.4))))
        cv.hline(79 - span - 1, 80 + span + 1, y, C("stone", 4))
        cv.p(79 - span - 1, y, C("stone", 5))
        cv.p(80 + span + 1, y, C("pavement", 2))
        # Glowing leaded amber-gold Gothic fanlight transom inside arch!
        if span >= 3:
            for fx in range(80 - span + 1, 80 + span):
                spoke = (fx in (79, 80)) or (abs(fx - 79.5) == (100 - y))
                if spoke:
                    cv.p(fx, y, C("kuro", 1))
                else:
                    cv.p(fx, y, C("cream", 6) if abs(fx - 79.5) < 3 else C("yellow", 4))

    # Transom oak lintel bar (y=100)
    cv.hline(70, 89, 100, C("wood", 0))
    cv.hline(71, 88, 101, C("wood", 4))

    # Heavy Double Carved Oak Doors (x=70..89, y=102..118, centered strictly in dx=4..5 = x=64..95!)
    cv.box(70, 102, 89, 118, C("wood", 0), C("darkwood", 3))
    # Central meeting stile
    cv.vline(79, 102, 118, C("wood", 0))
    cv.vline(80, 102, 118, C("wood", 4))
    # Recessed Gothic linenfold oak panels on Left Leaf (72..77) & Right Leaf (82..87)
    for lx0, lx1 in ((72, 77), (82, 87)):
        cv.bevel_box(lx0, 103, lx1, 109, C("darkwood", 1), C("darkwood", 2), C("wood", 4), C("darkwood", 2))
        cv.bevel_box(lx0, 111, lx1, 116, C("darkwood", 1), C("darkwood", 2), C("wood", 4), C("darkwood", 2))
    # Wrought-iron strap hinges
    for hy in (104, 114):
        cv.hline(71, 75, hy, C("kuro", 1))
        cv.p(75, hy, C("steel", 3))
        cv.hline(84, 88, hy, C("kuro", 1))
        cv.p(84, hy, C("steel", 3))
    # Gleaming Brass Lion-Head Ring Knockers!
    cv.p(77, 109, C("brass", 5))
    cv.p(77, 110, C("brass", 3))
    cv.p(82, 109, C("brass", 5))
    cv.p(82, 110, C("brass", 3))

    # Twin Wrought-Iron & Brass Gaslight Sconces mounted on Portico Columns!
    draw_gaslight_sconce(cv, cx=63, cy=97, bracket_dir=0)
    draw_gaslight_sconce(cv, cx=96, cy=97, bracket_dir=0)

    # Wide Cascading 4-Tier Stone Steps + Cheek-Wall Orb Finials (x=58..101, y=118..125)
    steps = [
        (63, 96, 119),
        (61, 98, 121),
        (59, 100, 123),
        (58, 101, 125),
    ]
    for sx0, sx1, sy in steps:
        cv.hline(sx0, sx1, sy - 1, C("stone", 6))
        cv.hline(sx0, sx1, sy, C("stone", 3))
        cv.p(sx0, sy - 1, C("stone", 0))
        cv.p(sx1, sy - 1, C("stone", 0))
        cv.p(sx0, sy, C("stone", 0))
        cv.p(sx1, sy, C("stone", 0))
        # Subtle warm porch gaslight pool across central step treads
        cv.hline(73, 86, sy - 1, C("cream", 5))

    # Sculpted stone step cheek-walls with round orb finials (x=58..62 & x=97..101, y=115..124)
    for ch_x0, is_left in ((58, True), (97, False)):
        cv.box(ch_x0, 118, ch_x0 + 4, 124, C("stone", 0), C("stone", 4 if is_left else 3))
        cv.hline(ch_x0 + 1, ch_x0 + 3, 118, C("stone", 6))
        # Carved stone ball finial atop cheek pedestal
        cv.rect(ch_x0 + 1, 115, ch_x0 + 3, 117, C("stone", 5 if is_left else 4))
        cv.p(ch_x0 + 1, 115, C("stone", 6))
        cv.p(ch_x0 + 3, 117, C("pavement", 2))

    # ------------------------------------------------------------------
    # 8. Grounded 3/4 Contact Shadows & Right-Flank Cast Shadow
    # ------------------------------------------------------------------
    # Right-side 2px 3/4 cast shadow along east turret shaft (x=154..156, y=50..124)
    cv.vline(154, 49, 124, C("pavement", 0))
    cv.vline(155, 51, 124, C("kuro", 0))
    # Continuous grounded contact shadow along south plinth & portico steps
    cv.hline(6, 57, 124, C("kuro", 0))
    cv.hline(7, 57, 125, C("pavement", 0))
    cv.hline(102, 155, 124, C("kuro", 0))
    cv.hline(102, 154, 125, C("pavement", 0))
    cv.hline(58, 101, 126, C("kuro", 0))
    cv.hline(60, 99, 127, C("pavement", 0))

    return cv


# ==============================================================================
# BUILDING 2: gm-w12-crimson-chapel.png (128x144, 8x9 tiles)
# 핏빛 스테인드글라스 고딕 예배당 — Soaring High-Gothic Family Chapel
# ==============================================================================


def _draw_ornate_gothic_cross_finial(cv: Canvas, cx: int, y_top: int) -> None:
    """Sculpt an unmistakable High-Gothic wrought-iron & gilded cross finial (y_top..y_top+11)."""
    # Vertical iron shaft (cx..cx+1)
    cv.vline(cx, y_top + 1, y_top + 11, C("kuro", 0))
    cv.vline(cx + 1, y_top + 1, y_top + 11, C("steel", 3))
    # Trefoil top bud
    cv.hline(cx - 1, cx + 2, y_top + 1, C("kuro", 0))
    cv.p(cx, y_top, C("brass", 5))
    cv.p(cx + 1, y_top, C("brass", 4))

    # Wide crossarm with trefoil tips (y = y_top + 4..5)
    cv.hline(cx - 4, cx + 5, y_top + 4, C("kuro", 0))
    cv.hline(cx - 3, cx + 4, y_top + 5, C("steel", 2))
    cv.p(cx - 4, y_top + 3, C("brass", 4))
    cv.p(cx - 4, y_top + 5, C("kuro", 0))
    cv.p(cx + 5, y_top + 3, C("brass", 3))
    cv.p(cx + 5, y_top + 5, C("kuro", 0))

    # Celtic/Gothic iron nimbus ring around intersection
    cv.p(cx - 2, y_top + 2, C("kuro", 1))
    cv.p(cx + 3, y_top + 2, C("kuro", 1))
    cv.p(cx - 2, y_top + 7, C("kuro", 1))
    cv.p(cx + 3, y_top + 7, C("kuro", 1))
    # Radiant gilded intersection jewel
    cv.rect(cx, y_top + 4, cx + 1, y_top + 5, C("brass", 5))

    # Verdigris copper mounting orb at spire apex (y_top + 9..11)
    cv.rect(cx - 1, y_top + 9, cx + 2, y_top + 11, C("teal", 3))
    cv.p(cx - 1, y_top + 9, C("teal", 5))
    cv.p(cx, y_top + 9, C("teal", 5))
    cv.p(cx + 2, y_top + 11, C("teal", 1))


def _draw_chapel_belfry_spire(cv: Canvas, cx_l: int, cx_r: int) -> None:
    """Sculpt the central north/front Gothic belfry spire & open bell lantern (y=1..47)."""
    # 1) Ornate wrought-iron Gothic cross finial (y=1..12)
    _draw_ornate_gothic_cross_finial(cv, cx=cx_l, y_top=1)

    # 2) Steep octagonal dark-slate spire cone (y=13..34, flaring from x=62..65 to x=49..78)
    y_apex, y_eave = 13, 34
    for y in range(y_apex, y_eave + 1):
        t = (y - y_apex) / (y_eave - y_apex)
        flare = 1.0 if y < y_eave - 2 else 1.08
        span = int(round((1.5 + 13.0 * (t**0.95)) * flare))
        lx, rx = cx_l - span, cx_r + span
        rib_l = cx_l - max(1, int(round(span * 0.38)))
        rib_r = cx_r + max(1, int(round(span * 0.38)))

        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.p(x, y, C("kawara", 0))
            elif x == lx + 1:
                cv.p(x, y, C("kawara", 5) if y % 2 == 0 else C("teal", 4))
            elif x == rx - 1:
                cv.p(x, y, C("kuro", 0))
            elif span >= 4 and x == rib_l:
                cv.p(x, y, C("teal", 4) if y % 3 == 0 else C("kawara", 5))
            elif span >= 4 and x == rib_r:
                cv.p(x, y, C("kawara", 1))
            elif x < rib_l:
                cv.p(x, y, slate_shingle_pixel(x, y, y_apex, tone_shift=1, diamond=True, seed=701))
            elif x <= rib_r:
                cv.p(x, y, slate_shingle_pixel(x, y, y_apex, tone_shift=-1, diamond=True, seed=703))
            else:
                cv.p(x, y, C("kuro", 1) if (x + y) % 3 != 0 else C("kawara", 1))

    # Belfry spire eave cornice (y=34..35)
    cv.hline(48, 79, 34, C("stone", 6))
    cv.hline(48, 79, 35, C("stone", 3))
    cv.p(48, 34, C("stone", 0))
    cv.p(79, 34, C("stone", 0))

    # 3) Open Gothic Stone Belfry Lantern Stage (x=50..77, y=36..47)
    draw_ashlar_masonry(cv, 50, 36, 77, 47, course_h=4, base_idx=3, seed=709)
    cv.vline(50, 36, 47, C("stone", 0))
    cv.vline(51, 36, 47, C("stone", 5))
    cv.vline(76, 36, 47, C("pavement", 2))
    cv.vline(77, 36, 47, C("stone", 0))

    # Twin pointed belfry louver openings (left x=54..61, right x=66..73, y=37..45)
    for bx0, bx1 in ((54, 61), (66, 73)):
        bcx = (bx0 + bx1) // 2
        for y in range(37, 46):
            for x in range(bx0, bx1 + 1):
                if y == 37 and (x <= bx0 + 1 or x >= bx1 - 1):
                    cv.p(x, y, C("stone", 4))
                elif y == 38 and (x == bx0 or x == bx1):
                    cv.p(x, y, C("stone", 2))
                else:
                    cv.p(x, y, C("kuro", 0))
        # Gleaming cast-bronze chapel bells visible inside the belfry arches!
        cv.hline(bcx - 1, bcx + 2, 40, C("brass", 3))
        cv.rect(bcx - 1, 41, bcx + 2, 43, C("brass", 4))
        cv.vline(bcx - 1, 41, 43, C("brass", 5))
        cv.vline(bcx + 2, 41, 43, C("orange", 2))
        cv.hline(bcx - 2, bcx + 3, 44, C("brass", 5))
        cv.p(bcx, 45, C("cream", 6))


def _draw_crocketed_pinnacle(
    cv: Canvas, cx: int, y_finial: int, y_base: int, half_w: int = 4, side: str = "left"
) -> None:
    """Sculpt a Gothic crocketed stone pinnacle spirelet crowning a buttress pier."""
    # Iron finial cross-tip
    cv.vline(cx, y_finial, y_finial + 2, C("kuro", 0))
    cv.p(cx, y_finial, C("brass", 4))
    cv.hline(cx - 1, cx + 1, y_finial + 1, C("kuro", 1))

    y_cone0 = y_finial + 3
    span_h = max(1, y_base - y_cone0)
    for y in range(y_cone0, y_base + 1):
        t = (y - y_cone0) / span_h
        hw = int(round(half_w * t))
        lx, rx = cx - hw, cx + hw
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.p(x, y, C("stone", 0))
            elif x <= cx:
                cv.p(x, y, C("stone", 5 if side == "left" else 4))
            else:
                cv.p(x, y, C("stone", 3 if side == "left" else 2))
        # Carved Gothic crocket spurs every 4 rows
        if (y - y_cone0) % 4 == 2 and hw >= 1 and y < y_base - 1:
            cv.p(lx - 1, y, C("stone", 6 if side == "left" else 5))
            cv.p(rx + 1, y, C("stone", 3))

    # Molded gablet collar at pinnacle base
    cv.hline(cx - half_w - 1, cx + half_w + 1, y_base, C("stone", 6))
    cv.hline(cx - half_w - 1, cx + half_w + 1, y_base + 1, C("pavement", 1))
    cv.p(cx - half_w - 1, y_base, C("stone", 0))
    cv.p(cx + half_w + 1, y_base, C("stone", 0))


def _draw_stepped_buttress_pier(
    cv: Canvas, x_inner: int, y_top: int, y_bot: int, side: str = "left", seed: int = 731
) -> None:
    """Sculpt a 3-tier stepped High-Gothic stone buttress pier with mossy weatherings."""
    # Buttress steps outward by 2px at each sloped stone weathering!
    tiers = [
        (y_top, 75, 8),
        (76, 99, 10),
        (100, 121, 11),
        (122, y_bot, 12),
    ]
    for idx, (ty0, ty1, width) in enumerate(tiers):
        if side == "left":
            bx0, bx1 = x_inner - width + 1, x_inner
        else:
            bx0, bx1 = x_inner, x_inner + width - 1

        base_tone = 4 if side == "left" else 3
        moss_r = 7 if idx == len(tiers) - 1 else 2
        draw_ashlar_masonry(
            cv, bx0 + 1, ty0 + 3, bx1 - 1, ty1, course_h=5, base_idx=base_tone, moss_rows=moss_r, seed=seed + idx
        )
        cv.vline(bx0, ty0 + 2, ty1, C("stone", 0))
        cv.vline(bx1, ty0 + 2, ty1, C("stone", 0) if side == "right" else C("pavement", 1))
        if side == "left":
            cv.vline(bx0 + 1, ty0 + 3, ty1, C("stone", 5))
        else:
            cv.vline(bx1 - 1, ty0 + 3, ty1, C("pavement", 1))

        # Sloped stone water-shedding weathering cap at top of each buttress step!
        cv.hline(bx0, bx1, ty0, C("stone", 0))
        cv.hline(bx0, bx1, ty0 + 1, C("stone", 6 if side == "left" else 5))
        cv.hline(bx0, bx1, ty0 + 2, C("stone", 4 if side == "left" else 3))
        # Subtle green moss tuft in the damp nook of the sloped weathering
        if idx >= 1:
            mx = bx0 + 2 if side == "left" else bx1 - 2
            cv.p(mx, ty0 + 2, C("moss", 2))
            cv.p(mx + (1 if side == "left" else -1), ty0 + 2, C("moss", 3))


def _draw_chapel_stained_lancet(
    cv: Canvas, x0: int, y0: int, w: int, h: int, seed: int = 751
) -> None:
    """Sculpt a tall 2-light High-Gothic pointed stained-glass lancet window (15x51px)."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    cx = (x0 + x1) // 2
    arch_h = 9
    y_spring = y0 + arch_h

    # 1) Recessed two-order pointed stone archivolts & hoodmold
    for y in range(y0 - 1, y1 + 1):
        for x in range(x0 - 1, x1 + 2):
            if y < y_spring:
                dy = y_spring - y
                max_dx = max(0.0, (w * 0.5 + 0.4) * (1.0 - (dy / (arch_h + 1.2)) ** 1.35))
                dist = abs(x - cx)
                if dist <= max_dx + 1.25 and dist > max_dx + 0.15:
                    cv.p(x, y, C("stone", 6 if x <= cx else 3))
                elif dist <= max_dx + 0.15 and dist > max_dx - 0.95:
                    cv.p(x, y, C("stone", 0))
            else:
                if x == x0 - 1:
                    cv.p(x, y, C("stone", 5) if y % 5 != 4 else C("stone", 3))
                elif x == x1 + 1:
                    cv.p(x, y, C("pavement", 1))
                elif x in (x0, x1):
                    cv.p(x, y, C("stone", 0))

    # 2) Glowing Jewel-Toned Stained Glass Mosaic (Crimson, Sapphire, Gold, Emerald)
    ix0, ix1 = x0 + 1, x1 - 1
    iy0, iy1 = y0 + 1, y1 - 2
    for y in range(iy0, iy1 + 1):
        if y < y_spring:
            dy = y_spring - y
            max_dx = max(0.0, (w * 0.5 - 0.8) * (1.0 - (dy / (arch_h + 0.4)) ** 1.35))
        else:
            max_dx = w * 0.5

        for x in range(ix0, ix1 + 1):
            if abs(x - cx) > max_dx:
                continue

            # Upper tracery roselet / quatrefoil in arch tympanum
            if y < y_spring - 1:
                d_top = math.hypot(x - cx, y - (y0 + 5))
                if d_top < 1.3:
                    cv.p(x, y, C("cream", 6))
                elif d_top < 2.6:
                    cv.p(x, y, C("red", 4) if (x + y) % 2 == 0 else C("yellow", 5))
                else:
                    cv.p(x, y, C("kuro", 0))
                continue

            # Central stone mullion dividing into twin slender sub-lancets
            if x == cx:
                cv.p(x, y, C("kuro", 0) if y == y_spring - 1 else C("stone", 1))
                continue

            # Horizontal wrought-iron saddle-bars every 8px
            panel = (y - y_spring) // 8
            in_py = (y - y_spring) % 8
            if in_py == 0:
                cv.p(x, y, C("kuro", 0))
                continue

            # Diagonal lead came lattice + saintly crimson/sapphire/gold mosaic medallions!
            sub_cx = (ix0 + cx - 1) * 0.5 if x < cx else (cx + 1 + ix1) * 0.5
            medallion_d = abs(x - sub_cx) + abs(in_py - 4) * 0.65

            if (x + y) % 6 == 0 and medallion_d > 2.0:
                cv.p(x, y, C("kuro", 0))
            elif medallion_d < 1.35:
                # Radiant central medallion jewel inside each lancet panel
                if panel % 2 == 0:
                    cv.p(x, y, C("yellow", 5) if in_py in (3, 4) else C("orange", 4))
                else:
                    cv.p(x, y, C("red", 4) if in_py in (3, 4) else C("maple", 4))
            elif medallion_d < 2.35:
                if (panel + (0 if x < cx else 1)) % 2 == 0:
                    cv.p(x, y, C("red", 3) if in_py < 5 else C("maple", 3))
                else:
                    cv.p(x, y, C("blue", 4) if in_py < 5 else C("blue", 3))
            else:
                # Deep sapphire & emerald stained border quarries
                h = _hnoise(x, y, seed)
                if h % 5 == 0:
                    cv.p(x, y, C("teal", 3))
                elif h % 3 == 0:
                    cv.p(x, y, C("maple", 2))
                else:
                    cv.p(x, y, C("blue", 2 if in_py > 5 else 3))

    # Sub-lancet pointed cusps right at y_spring
    cv.p(ix0, y_spring - 1, C("kuro", 0))
    cv.p(cx - 1, y_spring - 1, C("kuro", 0))
    cv.p(cx + 1, y_spring - 1, C("kuro", 0))
    cv.p(ix1, y_spring - 1, C("kuro", 0))

    # Sloped weathered stone sill + mossy drip shadow
    cv.hline(x0 - 1, x1 + 1, y1 - 1, C("stone", 6))
    cv.hline(x0 - 1, x1 + 1, y1, C("stone", 3))
    cv.p(x0 + 1, y1, C("aka", 4))  # Subtle crimson light tint on sill
    cv.p(x1 - 2, y1, C("moss", 2))
    cv.hline(x0, x1, y1 + 1, C("pavement", 0))


def _draw_flickering_brazier(cv: Canvas, cx: int, y_bot: int) -> None:
    """Sculpt a wrought-iron tripod sanctuary brazier with roaring multi-tongue flames."""
    # Warm firelight halo tinting nearby ashlar wall stones
    for gy in range(y_bot - 19, y_bot - 7):
        for gx in range(cx - 5, cx + 6):
            d = abs(gx - cx) + abs(gy - (y_bot - 14))
            if 3 <= d <= 6:
                old = cv.get(gx, gy)
                if old in (C("stone", 2), C("stone", 3), C("pavement", 2), C("pavement", 1)):
                    cv.p(gx, gy, C("cream", 2) if d <= 4 else C("stone", 4))

    # Stone plinth block at base (y_bot-2..y_bot)
    cv.box(cx - 3, y_bot - 2, cx + 3, y_bot, C("stone", 0), C("stone", 3))
    cv.hline(cx - 2, cx + 2, y_bot - 2, C("stone", 5))

    # Wrought-iron tripod legs & central stem (y_bot-8..y_bot-3)
    cv.vline(cx, y_bot - 8, y_bot - 3, C("kuro", 0))
    cv.line(cx - 1, y_bot - 8, cx - 2, y_bot - 3, C("kuro", 0))
    cv.line(cx + 1, y_bot - 8, cx + 2, y_bot - 3, C("kuro", 1))
    cv.p(cx - 1, y_bot - 6, C("steel", 2))

    # Ribbed cast-iron fire bowl (y_bot-11..y_bot-8)
    cv.hline(cx - 3, cx + 3, y_bot - 11, C("kuro", 0))
    cv.hline(cx - 3, cx + 3, y_bot - 10, C("steel", 2))
    cv.hline(cx - 2, cx + 2, y_bot - 9, C("kuro", 0))
    cv.p(cx - 3, y_bot - 10, C("kuro", 0))
    cv.p(cx + 3, y_bot - 10, C("kuro", 0))
    # Glowing red coals at bowl rim
    cv.hline(cx - 2, cx + 2, y_bot - 11, C("red", 4))

    # Leaping asymmetric pixel flames (y_bot-18..y_bot-12)
    flame_rows = [
        "...R...",
        "..OY...",
        "..YCY..",
        ".OYCYO.",
        ".RYCCYR",
        ".OYYYYO",
        "..OOOO.",
    ]
    fmap = {
        "R": C("red", 3),
        "O": C("orange", 4),
        "Y": C("yellow", 5),
        "C": C("cream", 6),
    }
    cv.sprite(cx - 3, y_bot - 18, flame_rows, fmap)


def build_crimson_chapel() -> Canvas:
    """Build gm-w12-crimson-chapel.png (128x144, 8x9 tiles)."""
    cv = Canvas(128, 144)

    # ------------------------------------------------------------------
    # 1. Steep 3/4 Dark-Slate High-Gothic Nave Roof & Cresting (y=23..66)
    # ------------------------------------------------------------------
    # Wrought-iron Gothic ridge cresting along the north nave ridge (x=26..101, y=22..27)
    draw_iron_widows_walk_cresting(cv, 27, 100, y_base=27)

    # Main steep 3/4 pitched dark-slate nave roof visible on both sides of front gable!
    fill_trapezoid_slate_roof(
        cv,
        y0=28,
        y1=61,
        top_x0=25,
        top_x1=102,
        bot_x0=16,
        bot_x1=111,
        diamond=True,
        seed=801,
        verdigris_ridge=True,
    )
    # Lower side-aisle lean-to slate roofs (x=15..25 & x=102..112, y=60..70)
    fill_trapezoid_slate_roof(
        cv,
        y0=60,
        y1=69,
        top_x0=17,
        top_x1=38,
        bot_x0=15,
        bot_x1=38,
        diamond=True,
        seed=805,
        verdigris_ridge=False,
    )
    fill_trapezoid_slate_roof(
        cv,
        y0=60,
        y1=69,
        top_x0=89,
        top_x1=110,
        bot_x0=89,
        bot_x1=112,
        diamond=True,
        seed=807,
        verdigris_ridge=False,
    )

    # ------------------------------------------------------------------
    # 2. Soaring Central North/Front Belfry Spire + Cross Finial (y=1..47)
    # ------------------------------------------------------------------
    _draw_chapel_belfry_spire(cv, cx_l=63, cx_r=64)

    # ------------------------------------------------------------------
    # 3. Side Aisle & Central Nave Ashlar Grey-Stone Walls (y=64..136)
    # ------------------------------------------------------------------
    # Side aisle walls (x=17..40 & x=87..110, y=69..135)
    draw_ashlar_masonry(cv, 17, 69, 40, 134, course_h=5, base_idx=2, moss_rows=8, seed=811)
    draw_ashlar_masonry(cv, 87, 69, 110, 134, course_h=5, base_idx=2, moss_rows=8, seed=815)
    # Central soaring nave front facade (x=39..88, y=58..136)
    draw_ashlar_masonry(cv, 39, 58, 88, 135, course_h=5, base_idx=3, moss_rows=7, seed=821)

    # ------------------------------------------------------------------
    # 4. Steep 3/4 Central Nave Front Gable + Receding Ridge (y=45..67)
    # ------------------------------------------------------------------
    # Molded stone sill below the belfry lantern bells + receding 3/4 ridge tie-back
    cv.hline(49, 78, 46, C("stone", 6))
    cv.hline(50, 77, 47, C("pavement", 1))
    gable_apex = 46
    gable_eave = 66
    for y in range(gable_apex, gable_eave + 1):
        t = (y - gable_apex) / (gable_eave - gable_apex)
        span = int(round(2 + 37 * t))  # Reaches x=24..103 at y=66
        lx, rx = 63 - span, 64 + span

        # Visible 3/4 sloped dark-slate gable roof cheeks receding 4px back
        for cx_l in range(lx - 4, lx):
            if cx_l == lx - 4:
                cv.p(cx_l, y, C("kawara", 0))
            else:
                cv.p(cx_l, y, slate_shingle_pixel(cx_l, y, 42, tone_shift=2, diamond=True, seed=823))
        for cx_r in range(rx + 1, rx + 5):
            if cx_r == rx + 4:
                cv.p(cx_r, y, C("kawara", 0))
            else:
                cv.p(cx_r, y, slate_shingle_pixel(cx_r, y, 42, tone_shift=-2, diamond=True, seed=825))

        # Gable stone masonry tympanum
        if rx - lx >= 4:
            draw_ashlar_masonry(cv, lx + 2, y, rx - 2, y, course_h=5, base_idx=3, seed=829)

        # Crocketed raking stone coping
        cv.p(lx, y, C("stone", 0))
        cv.p(lx + 1, y, C("stone", 6))
        cv.p(lx + 2, y, C("stone", 4))
        cv.p(rx - 2, y, C("stone", 4))
        cv.p(rx - 1, y, C("stone", 3))
        cv.p(rx, y, C("stone", 0))
        if (y - gable_apex) % 5 == 2 and y < gable_eave - 2:
            cv.p(lx - 1, y - 1, C("stone", 6))
            cv.p(rx + 1, y - 1, C("stone", 4))

    # Upper Gable Pointed Trefoil Stained-Glass Vent above the Rose Window (x=61..66, y=50..56)
    for y in range(50, 56):
        span = min(2, max(1, (y - 49) // 2))
        cv.hline(63 - span, 64 + span, y, C("stone", 0))
        if y >= 51:
            for gx in range(64 - span, 64 + span):
                cv.p(gx, y, C("red", 4) if (gx + y) % 2 == 0 else C("blue", 4))
    cv.hline(61, 66, 56, C("stone", 5))

    # ------------------------------------------------------------------
    # 5. Flying & Engaged Stepped Stone Buttresses + Pinnacles + Gargoyles
    # ------------------------------------------------------------------
    # Curved Flying Buttress Flyer Arches spanning from outer piers (x=17/110) up to nave wall!
    for dx in range(0, 10):
        arc_y = int(round(63 - dx * 0.65 - math.sin(dx / 9.0 * math.pi) * 2.2))
        # Left flying buttress flyer (x = 17 + dx)
        lx = 17 + dx
        cv.p(lx, arc_y - 1, C("stone", 0))
        cv.p(lx, arc_y, C("stone", 6))
        cv.p(lx, arc_y + 1, C("stone", 4))
        cv.p(lx, arc_y + 2, C("pavement", 2))
        cv.p(lx, arc_y + 3, C("stone", 0))
        # Right flying buttress flyer (x = 110 - dx)
        rx = 110 - dx
        cv.p(rx, arc_y - 1, C("stone", 0))
        cv.p(rx, arc_y, C("stone", 5))
        cv.p(rx, arc_y + 1, C("stone", 3))
        cv.p(rx, arc_y + 2, C("pavement", 1))
        cv.p(rx, arc_y + 3, C("stone", 0))

    # Outer Flanking Stepped Stone Buttresses (x=6..17 left & x=110..121 right) + Pinnacles
    _draw_stepped_buttress_pier(cv, x_inner=17, y_top=54, y_bot=138, side="left", seed=831)
    _draw_stepped_buttress_pier(cv, x_inner=110, y_top=54, y_bot=138, side="right", seed=837)
    _draw_crocketed_pinnacle(cv, cx=13, y_finial=31, y_base=53, half_w=4, side="left")
    _draw_crocketed_pinnacle(cv, cx=114, y_finial=31, y_base=53, half_w=4, side="right")

    # Inner Engaged Nave Buttress Piers framing the Rose Window & Portal (x=38..45 & x=82..89)
    for bx0, side_name, seed_i in ((38, "left", 841), (82, "right", 845)):
        bx1 = bx0 + 7
        draw_ashlar_masonry(
            cv, bx0 + 1, 56, bx1 - 1, 135, course_h=5, base_idx=4 if side_name == "left" else 3, moss_rows=6, seed=seed_i
        )
        cv.vline(bx0, 56, 135, C("stone", 0))
        cv.vline(bx1, 56, 135, C("stone", 0))
        cv.vline(bx0 + 1, 56, 135, C("stone", 5 if side_name == "left" else 4))
        cv.vline(bx1 - 1, 56, 135, C("pavement", 2 if side_name == "left" else 1))
        # Intermediate buttress sloped stone weatherings at y=86..88 and y=114..116
        for wy in (86, 114):
            cv.hline(bx0 - 1, bx1 + 1, wy, C("stone", 6))
            cv.hline(bx0 - 1, bx1 + 1, wy + 1, C("stone", 3))
            cv.hline(bx0, bx1, wy + 2, C("pavement", 0))
        _draw_crocketed_pinnacle(cv, cx=(bx0 + bx1) // 2, y_finial=41, y_base=55, half_w=3, side=side_name)

    # Perched Crouching Stone Gargoyle Waterspouts projecting from both Eaves!
    draw_perched_gargoyle(cv, x_anchor=2, y_cornice=56, side="left", small=False)
    draw_perched_gargoyle(cv, x_anchor=114, y_cornice=56, side="right", small=False)

    # ------------------------------------------------------------------
    # 6. Giant Central Crimson & Sapphire Gothic Rose Window + Lancets
    # ------------------------------------------------------------------
    # Giant Crimson-and-Sapphire Rose Window (cx=63.5, cy=73.5, radius=13 -> 28px wide!)
    draw_gothic_rose_window(cv, cx=63.5, cy=73.5, radius=13, petals=12, crimson_dominant=True)

    # Flanking Tall Pointed Lancet Stained-Glass Windows (x=21..35 & x=92..106, y=71..121)
    _draw_chapel_stained_lancet(cv, x0=21, y0=71, w=15, h=51, seed=851)
    _draw_chapel_stained_lancet(cv, x0=92, y0=71, w=15, h=51, seed=857)

    # Molded stone foundation plinth along side aisles (y=131..138)
    for px0, px1 in ((6, 45), (82, 121)):
        cv.hline(px0, px1, 131, C("stone", 5))
        draw_ashlar_masonry(cv, px0 + 1, 132, px1 - 1, 137, course_h=3, base_idx=2, moss_rows=5, seed=861)
        cv.vline(px0, 131, 138, C("stone", 0))
        cv.vline(px1, 131, 138, C("stone", 0))
        cv.hline(px0, px1, 138, C("stone", 0))

    # ------------------------------------------------------------------
    # 7. Deeply Recessed Pointed-Arch Tympanum Portal (dx=3..4, x=48..79)
    # ------------------------------------------------------------------
    # Steep Crocketed Gothic Wimberg Canopy Gablet crowning the Portal (y=89..104)
    cv.vline(63, 88, 91, C("stone", 6))
    cv.vline(64, 88, 91, C("stone", 4))
    cv.hline(62, 65, 89, C("stone", 6))
    for y in range(91, 105):
        span = int(round(1 + 16 * (y - 91) / 13.0))
        lx, rx = 63 - span, 64 + span
        cv.p(lx - 1, y, C("stone", 0))
        cv.p(lx, y, C("stone", 6))
        cv.p(lx + 1, y, C("stone", 4))
        cv.p(rx - 1, y, C("stone", 4))
        cv.p(rx, y, C("stone", 3))
        cv.p(rx + 1, y, C("stone", 0))
        if (y - 91) % 4 == 2 and y < 103:
            cv.p(lx - 1, y - 1, C("stone", 6))
            cv.p(rx + 1, y - 1, C("stone", 4))

    # 3 Concentric Stepped Pointed Stone Archivolts (x=48..79, y=95..136)
    y_spring_p = 112
    for y in range(95, 136):
        for x in range(48, 80):
            if y < y_spring_p:
                dy = y_spring_p - y
                max_dx = 15.8 * (1.0 - (dy / 17.5) ** 1.35)
                dist = abs(x - 63.5)
                if dist > max_dx:
                    continue
                ring = max_dx - dist
            else:
                dist = abs(x - 63.5)
                ring = 15.8 - dist

            if ring < 1.2:
                cv.p(x, y, C("stone", 0))
            elif ring < 2.6:
                cv.p(x, y, C("stone", 5 if x < 64 else 3))
            elif ring < 3.5:
                cv.p(x, y, C("pavement", 1))
            elif ring < 5.0:
                cv.p(x, y, C("stone", 4 if x < 64 else 2))
            elif ring < 6.1:
                cv.p(x, y, C("stone", 0))
            else:
                # Inside deep portal tympanum (y < 112) or oak doors (y >= 112)
                if y < 111:
                    # Sculpted Crimson & Gold Stained-Glass / Relief Tympanum!
                    d_chalice = abs(x - 63.5)
                    if y in (104, 105) and d_chalice < 3.6:
                        cv.p(x, y, C("brass", 5))  # Radiant crossarm in tympanum
                    elif d_chalice < 1.2 and 101 <= y <= 109:
                        cv.p(x, y, C("cream", 6) if y == 104 else C("brass", 5))
                    elif (int(abs(x - 63.5)) + y) % 3 == 0:
                        cv.p(x, y, C("red", 3))
                    else:
                        cv.p(x, y, C("maple", 2))
                elif y == 111:
                    cv.p(x, y, C("stone", 4))  # Carved stone portal trumeau lintel

    # Heavy Iron-Studded Double Oak Sanctuary Doors (x=54..73, y=112..135)
    cv.box(54, 112, 73, 135, C("wood", 0), C("darkwood", 2))
    cv.vline(63, 112, 135, C("wood", 0))
    cv.vline(64, 112, 135, C("wood", 3))
    # Vertical oak plank seams
    for px in (57, 60, 67, 70):
        cv.vline(px, 113, 134, C("darkwood", 1))
        cv.vline(px + 1, 113, 134, C("wood", 3))
    # Ornate wrought-iron scrolled Gothic strap hinges & iron nail studs
    for hy in (115, 123, 131):
        cv.hline(55, 61, hy, C("kuro", 1))
        cv.p(61, hy - 1, C("steel", 3))
        cv.p(61, hy + 1, C("steel", 2))
        cv.hline(66, 72, hy, C("kuro", 1))
        cv.p(66, hy - 1, C("steel", 3))
        cv.p(66, hy + 1, C("steel", 2))
    for sy in (119, 127):
        for sx in (56, 59, 68, 71):
            cv.p(sx, sy, C("steel", 4))
    # Sanctuary brass ring handles
    cv.p(61, 125, C("brass", 5))
    cv.p(61, 126, C("brass", 3))
    cv.p(66, 125, C("brass", 5))
    cv.p(66, 126, C("brass", 3))

    # Wide 3-Tier Worn Flagstone Chapel Steps (x=41..86, y=135..141)
    chapel_steps = [
        (46, 81, 136),
        (43, 84, 138),
        (41, 86, 140),
    ]
    for sx0, sx1, sy in chapel_steps:
        cv.hline(sx0, sx1, sy - 1, C("stone", 6))
        cv.hline(sx0, sx1, sy, C("stone", 3))
        cv.p(sx0, sy - 1, C("stone", 0))
        cv.p(sx1, sy - 1, C("stone", 0))
        cv.p(sx0, sy, C("stone", 0))
        cv.p(sx1, sy, C("stone", 0))
        # Warm brazier firelight reflecting on outer step treads & crimson glow at center!
        cv.hline(sx0 + 2, sx0 + 7, sy - 1, C("cream", 5))
        cv.hline(sx1 - 7, sx1 - 2, sy - 1, C("cream", 5))
        cv.hline(59, 68, sy - 1, C("kinari", 4))

    # Twin Flickering Wrought-Iron Tripod Braziers flanking the Chapel Portal!
    _draw_flickering_brazier(cv, cx=43, y_bot=137)
    _draw_flickering_brazier(cv, cx=84, y_bot=137)

    # ------------------------------------------------------------------
    # 8. Grounded 3/4 Contact Shadows & Stepped Right-Flank Cast Shadow
    # ------------------------------------------------------------------
    for ty0, ty1, sx in ((57, 75, 118), (76, 99, 120), (100, 121, 121), (122, 139, 122)):
        cv.vline(sx, ty0, ty1, C("pavement", 0))
        cv.vline(sx + 1, ty0 + 1, ty1, C("kuro", 0))
    cv.hline(6, 40, 139, C("kuro", 0))
    cv.hline(7, 40, 140, C("pavement", 0))
    cv.hline(87, 123, 139, C("kuro", 0))
    cv.hline(87, 122, 140, C("pavement", 0))
    cv.hline(41, 86, 141, C("kuro", 0))
    cv.hline(43, 84, 142, C("pavement", 0))

    return cv


# ==============================================================================
# BUILDING 3: gm-w12-clock-belltower.png (80x144, 5x9 tiles)
# 자정 괘종 종탑 별관 — Haunted Midnight Gothic Clock & Belltower Annex
# ==============================================================================


def _draw_copper_lightning_rod_weathervane(cv: Canvas, cx_l: int, cx_r: int) -> None:
    """Sculpt an oxidized verdigris copper lightning rod & Gothic crescent weathervane (y=1..12)."""
    # Sharp gilded lightning-arrestor needle tip (y=1..2)
    cv.p(cx_l, 1, C("brass", 5))
    cv.p(cx_l, 2, C("brass", 4))
    cv.p(cx_r, 2, C("teal", 4))

    # Vertical copper & wrought-iron mast (y=3..12)
    cv.vline(cx_l, 3, 12, C("kuro", 0))
    cv.vline(cx_r, 3, 12, C("teal", 3))

    # Ornate wrought-iron directional arrow & crescent weathervane (x=34..45, y=5..7)
    cv.hline(cx_l - 5, cx_r + 5, 6, C("kuro", 0))
    # Arrowhead on left
    cv.p(cx_l - 5, 5, C("brass", 4))
    cv.p(cx_l - 5, 7, C("kuro", 1))
    cv.p(cx_l - 4, 5, C("teal", 4))
    cv.p(cx_l - 4, 7, C("teal", 2))
    # Gothic banner/crescent tail on right
    cv.rect(cx_r + 3, 5, cx_r + 5, 7, C("teal", 3))
    cv.p(cx_r + 5, 6, C("kuro", 0))
    cv.p(cx_r + 3, 5, C("brass", 4))

    # Bulbous oxidized verdigris copper finial orb at spire peak (y=9..12)
    cv.rect(cx_l - 1, 9, cx_r + 1, 11, C("teal", 3))
    cv.p(cx_l - 1, 9, C("teal", 5))
    cv.p(cx_l, 9, C("teal", 5))
    cv.p(cx_r + 1, 11, C("teal", 1))
    cv.hline(cx_l - 1, cx_r + 1, 12, C("kawara", 0))


def _draw_witch_hat_spire_roof(cv: Canvas) -> None:
    """Sculpt a steep 4-sided 3/4 swept 'witch-hat' dark-slate spire roof (y=12..52)."""
    _draw_copper_lightning_rod_weathervane(cv, cx_l=39, cx_r=40)

    y_apex, y_eave = 13, 51
    span_h = y_eave - y_apex
    for y in range(y_apex, y_eave + 1):
        t = (y - y_apex) / span_h
        # Graceful concave 'witch-hat' sweep: slender upper needle flaring out dramatically near eaves!
        curve = 0.62 * t + 0.38 * (t**2.35)
        if y >= y_eave - 3:
            curve += (y - (y_eave - 3)) * 0.032
        hw = int(round(1 + 31.5 * curve))  # Reaches x = 7..72 at y=51
        lx, rx = 39 - hw, 40 + hw

        # 4-sided 3/4 pyramid/broach hip ribs: left sunlit cheek, center front face, right midnight face
        rib_l = 39 - max(1, int(round(hw * 0.44)))
        rib_r = 40 + max(1, int(round(hw * 0.44)))

        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.p(x, y, C("kawara", 0))
            elif x == lx + 1:
                cv.p(x, y, C("kawara", 5) if y % 3 != 0 else C("teal", 4))
            elif x == rx - 1:
                cv.p(x, y, C("kuro", 0))
            elif hw >= 4 and x == rib_l:
                cv.p(x, y, C("kawara", 5) if (y - y_apex) % 4 != 3 else C("teal", 3))
            elif hw >= 4 and x == rib_r:
                cv.p(x, y, C("kuro", 1))
            elif x < rib_l:
                # Sunlit NW/W dark-slate slope
                cv.p(x, y, slate_shingle_pixel(x, y, y_apex, tone_shift=1, diamond=True, seed=901))
            elif x <= rib_r:
                # Center-front midnight-blue slate slope
                c = slate_shingle_pixel(x, y, y_apex, tone_shift=-1, diamond=True, seed=905)
                cv.p(x, y, c)
            else:
                # Deep haunted midnight-shadowed E/SE slope in kuro/kawara
                ry = (y - y_apex) % 4
                sx = (x + ((y - y_apex) // 4) * 2) % 5
                if ry == 3 and sx in (1, 2):
                    cv.p(x, y, C("kuro", 0))
                elif (x + y) % 4 == 0:
                    cv.p(x, y, C("kawara", 1))
                else:
                    cv.p(x, y, C("kuro", 1) if ry >= 2 else C("kuro", 2))

    # Scalloped witch-hat slate drip trim & copper eave flashing (x=7..72, y=50..52)
    cv.hline(7, 72, 50, C("kawara", 4))
    for x in range(9, 71, 3):
        cv.p(x, 50, C("teal", 3) if x < 40 else C("kawara", 5))
    cv.hline(7, 72, 51, C("kawara", 1))
    cv.hline(8, 71, 52, C("kawara", 0))

    # Central hooded spire dormer vent (cx=39, y=27..39) + 2 tiny side vent lucarnes!
    draw_3d_spire_lucarne(cv, cx=39, y_apex=27, w=9, h=12, glow="warm")

    # Miniature flanking louvered belfry-attic vent dormers (left x=21..25, right x=54..58, y=38..44)
    for vx0, is_l in ((21, True), (54, False)):
        vcx = vx0 + 2
        cv.p(vcx, 37, C("teal", 4 if is_l else 2))
        cv.hline(vx0 + 1, vx0 + 3, 38, C("stone", 5 if is_l else 3))
        cv.box(vx0, 39, vx0 + 4, 44, C("stone", 0), C("kuro", 1))
        cv.vline(vx0 + 1, 40, 43, C("stone", 4 if is_l else 2))
        cv.p(vcx, 41, C("orange", 3))
        cv.p(vcx, 43, C("kuro", 0))
        cv.hline(vx0, vx0 + 4, 44, C("stone", 4 if is_l else 2))


def _draw_belfry_arcade_and_bronze_bell(cv: Canvas) -> None:
    """Sculpt the machicolated cornice, 4 corner gargoyles, open stone arcade & bronze bell."""
    # 1) Rear/Upper NW & NE corner gargoyle silhouettes peeking at 3/4 back corners (y=46..50)
    draw_perched_gargoyle(cv, x_anchor=4, y_cornice=49, side="left", small=True)
    draw_perched_gargoyle(cv, x_anchor=68, y_cornice=49, side="right", small=True)

    # 2) Projecting Machicolated Stone Corbel Cornice (x=10..69, y=52..57)
    cv.hline(10, 69, 52, C("stone", 6))
    cv.hline(10, 69, 53, C("stone", 4))
    cv.p(10, 52, C("stone", 0))
    cv.p(69, 52, C("stone", 0))
    cv.hline(11, 68, 54, C("pavement", 1))
    # Carved stone corbel brackets & dark machicolation shadow pockets (y=54..56)
    cv.rect(12, 55, 67, 56, C("pavement", 0))
    for bx in range(13, 66, 4):
        tone = 5 if bx < 40 else 3
        cv.rect(bx, 54, bx + 1, 56, C("stone", tone))
    cv.hline(12, 67, 57, C("stone", 4))

    # Front SW & SE Full Crouching Winged Stone Gargoyles at the Eaves Corners!
    draw_perched_gargoyle(cv, x_anchor=1, y_cornice=56, side="left", small=False)
    draw_perched_gargoyle(cv, x_anchor=67, y_cornice=56, side="right", small=False)

    # 3) Open Stone Belfry Stage (x=13..66, y=58..80)
    draw_ashlar_masonry(cv, 13, 58, 66, 80, course_h=5, base_idx=3, seed=911)
    draw_corner_quoins(cv, 13, 58, 80, side="left", long_w=5, short_w=3, step_h=5)
    draw_corner_quoins(cv, 66, 58, 80, side="right", long_w=5, short_w=3, step_h=5)

    # Vaulted Open Belfry Arcade Opening (x=21..58, y=59..77)
    # Three-cusped Gothic stone arch (wide central bell arch x=29..50 + narrow side arches x=21..27 & x=52..58)
    for y in range(59, 77):
        for x in range(21, 59):
            # Side lancet arches (x=21..27 -> center 24, x=52..58 -> center 55)
            in_left_arch = (21 <= x <= 27) and (
                y >= 64 or abs(x - 24) <= 3.3 * (1.0 - ((64 - y) / 5.5) ** 1.4)
            )
            in_right_arch = (52 <= x <= 58) and (
                y >= 64 or abs(x - 55) <= 3.3 * (1.0 - ((64 - y) / 5.5) ** 1.4)
            )
            # Central grand bell arch (x=30..49 -> center 39.5)
            in_center_arch = (30 <= x <= 49) and (
                y >= 65 or abs(x - 39.5) <= 9.8 * (1.0 - ((65 - y) / 6.8) ** 1.4)
            )
            if in_left_arch or in_right_arch or in_center_arch:
                # Deep midnight belfry vault interior (with subtle far-wall stonework hints)
                cv.p(x, y, C("ink", 0) if (x + y) % 5 == 0 else C("kuro", 0))

    # Slender carved Gothic stone colonnettes dividing the belfry arcade (x=28..29 & x=50..51)
    for col_x in (28, 50):
        cv.vline(col_x, 62, 76, C("stone", 5 if col_x < 40 else 4))
        cv.vline(col_x + 1, 62, 76, C("pavement", 2))
        cv.hline(col_x - 1, col_x + 2, 63, C("stone", 6))  # Foliate colonnette capital

    # Timber louver slats inside the two narrow side arches
    for ly in range(66, 75, 2):
        cv.hline(22, 27, ly, C("darkwood", 2))
        cv.hline(52, 57, ly, C("darkwood", 1))

    # 4) Heavy Cast-Bronze Sanctuary/Clock Bell suspended in Center Arch (x=31..48, y=60..75)!
    # Heavy oak headstock yoke & iron ringing wheel (y=60..63)
    cv.rect(35, 61, 44, 62, C("wood", 3))
    cv.hline(36, 43, 61, C("wood", 5))
    cv.vline(39, 59, 62, C("kuro", 1))
    cv.vline(40, 59, 62, C("steel", 3))
    # Iron ringing wheel on right side of yoke (x=45..47, y=60..64)
    cv.box(45, 60, 47, 64, C("steel", 2))
    cv.p(46, 62, C("kuro", 0))

    # Sculpted Cast-Bronze Bell Profile (y=63..73, flaring to wide sound-bow at y=72..73)
    bell_widths = {
        63: (36, 43),
        64: (35, 44),
        65: (34, 45),
        66: (34, 45),
        67: (33, 46),
        68: (33, 46),
        69: (33, 46),
        70: (32, 47),
        71: (31, 48),
        72: (30, 49),
        73: (30, 49),
    }
    for by, (bx0, bx1) in bell_widths.items():
        w_b = max(1, bx1 - bx0)
        for bx in range(bx0, bx1 + 1):
            rel = (bx - bx0) / w_b
            if bx == bx0 or bx == bx1:
                cv.p(bx, by, C("brass", 0))
            elif rel < 0.22:
                cv.p(bx, by, C("brass", 3))
            elif rel < 0.42:
                # Bright specular golden-bronze highlight strip along left-front curve!
                cv.p(bx, by, C("cream", 6) if by in (65, 72) else C("brass", 5))
            elif rel < 0.68:
                cv.p(bx, by, C("brass", 4) if by != 66 else C("straw", 4))
            elif rel < 0.85:
                cv.p(bx, by, C("orange", 2) if by >= 70 else C("brass", 2))
            else:
                cv.p(bx, by, C("brass", 1))
    # Engraved inscription band & heavy sound-bow lip highlight
    cv.hline(34, 45, 65, C("brass", 5))
    cv.hline(31, 48, 72, C("brass", 5))
    # Heavy bronze clapper ball & bell rope hanging below sound-bow (y=74..75)
    cv.rect(39, 74, 40, 75, C("brass", 5))
    cv.p(40, 75, C("orange", 3))

    # Pierced Gothic Stone Balustrade along bottom of belfry arcade (x=20..59, y=76..79)
    cv.hline(20, 59, 76, C("stone", 6))
    for x in range(21, 59):
        cv.p(x, 77, C("kuro", 0) if (x % 3 == 1) else C("stone", 4))
        cv.p(x, 78, C("stone", 3))
    cv.hline(12, 67, 79, C("stone", 6))
    cv.hline(12, 67, 80, C("stone", 3))
    cv.hline(13, 66, 81, C("pavement", 0))


def _draw_midnight_victorian_clock_stage(cv: Canvas) -> None:
    """Sculpt the giant illuminated circular Victorian clock face pointing to XII Midnight."""
    # 1) Coursed Stone Clock Stage & Recessed Slate Spandrel Frame (x=13..66, y=82..111)
    draw_ashlar_masonry(cv, 13, 82, 66, 111, course_h=5, base_idx=3, seed=921)
    draw_corner_quoins(cv, 13, 82, 111, side="left", long_w=5, short_w=3, step_h=5)
    draw_corner_quoins(cv, 66, 82, 111, side="right", long_w=5, short_w=3, step_h=5)

    # Square recessed dark-slate clock housing (x=19..60, y=83..110)
    cv.bevel_box(
        19,
        83,
        60,
        110,
        outer=C("stone", 0),
        hi_tl=C("pavement", 1),
        sh_br=C("stone", 5),
        fill=C("kawara", 1),
    )
    # Subtle diagonal slate spandrel panelling + 4 gilded brass corner trefoil rosettes!
    for rx0, ry0 in ((21, 85), (56, 85), (21, 106), (56, 106)):
        cv.rect(rx0, ry0, rx0 + 2, ry0 + 2, C("brass", 3))
        cv.p(rx0 + 1, ry0, C("brass", 5))
        cv.p(rx0, ry0 + 1, C("brass", 5))
        cv.p(rx0 + 1, ry0 + 1, C("orange", 3))

    # 2) Giant Illuminated Circular Victorian Clock Face (cx=39.5, cy=96.5, outer r=13.2)
    cx, cy = 39.5, 96.5
    for y in range(82, 112):
        for x in range(25, 55):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > 13.4:
                continue
            if d > 12.35:
                # Outer wrought-iron bezel contour
                cv.p(x, y, C("kuro", 0))
            elif d > 10.95:
                # Moulded gilded brass bezel ring (sunlit top-left, shaded bottom-right)
                lit = (-dx - dy) / max(1.0, d)
                if lit > 0.35:
                    cv.p(x, y, C("brass", 5))
                elif lit > -0.25:
                    cv.p(x, y, C("brass", 4))
                else:
                    cv.p(x, y, C("brass", 2))
            elif d > 10.05:
                # Crisp dark inner chapter-ring border
                cv.p(x, y, C("kuro", 0))
            else:
                # Backlit glowing Victorian opal-glass dial (cream[6] -> yellow[5] -> yellow[4] -> orange[4])
                if d < 3.6:
                    cv.p(x, y, C("cream", 6))
                elif d < 6.8:
                    cv.p(x, y, C("cream", 5) if (x + y) % 2 == 0 else C("yellow", 5))
                elif d < 8.8:
                    cv.p(x, y, C("yellow", 5) if (-dx - dy) > 0 else C("yellow", 4))
                else:
                    cv.p(x, y, C("yellow", 4) if (-dx - dy) > -2 else C("orange", 4))

    # 3) Crisp Roman Numeral Tick Marks around the Chapter Ring (kuro[0])!
    # XII at top (y=87..89, x=38..41): crisp miniature Roman XII / double-pillar mark
    cv.vline(38, 87, 88, C("kuro", 0))
    cv.vline(40, 87, 88, C("kuro", 0))
    cv.vline(41, 87, 88, C("kuro", 1))
    # III at right (x=47..49, y=96..97)
    cv.hline(47, 49, 96, C("kuro", 0))
    cv.hline(47, 49, 97, C("kuro", 1))
    # VI at bottom (x=39..40, y=104..106)
    cv.vline(39, 104, 106, C("kuro", 0))
    cv.vline(40, 104, 106, C("kuro", 0))
    # IX at left (x=30..32, y=96..97)
    cv.hline(30, 32, 96, C("kuro", 0))
    cv.hline(30, 32, 97, C("kuro", 1))

    # 8 non-cardinal hour tick marks (1, 2, 4, 5, 7, 8, 10, 11 o'clock)
    for hr in (1, 2, 4, 5, 7, 8, 10, 11):
        ang = -math.pi * 0.5 + hr * (math.pi / 6.0)
        tx = int(round(cx + math.cos(ang) * 8.7))
        ty = int(round(cy + math.sin(ang) * 8.7))
        cv.p(tx, ty, C("kuro", 0))

    # Subtle inner filigree circle at r=5.2 in warm gold
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        fx = int(round(cx + math.cos(rad) * 5.2))
        fy = int(round(cy + math.sin(rad) * 5.2))
        if fy >= 93:  # Keep XII midnight hands super crisp above center!
            cv.p(fx, fy, C("orange", 3))

    # 4) Ornate Victorian Spear Hands Pointing Straight Up to XII MIDNIGHT (12:00)!
    # Long minute hand + overlapped Gothic spade hour hand pointing straight to XII
    cv.vline(39, 88, 98, C("kuro", 0))
    cv.vline(40, 89, 98, C("kuro", 0))
    # Ornate Gothic diamond/spade boss on hour hand at y=91..92
    cv.hline(38, 41, 92, C("kuro", 0))
    cv.p(39, 87, C("kuro", 0))  # Razor-sharp minute tip touching XII!
    # Gleaming brass & ruby center arbor pin at (39..40, 96..97)
    cv.p(39, 96, C("brass", 5))
    cv.p(40, 96, C("red", 3))
    cv.p(39, 97, C("brass", 3))


def _draw_narrow_gothic_slit_window(
    cv: Canvas, x0: int, y0: int, h: int = 14, lit: bool = True
) -> None:
    """Sculpt a narrow vertical chamfered Gothic stairwell slit window (6px wide)."""
    x1 = x0 + 5
    y1 = y0 + h - 1
    # Chamfered stone surround (sunlit top-left chamfer, dark inner slit)
    cv.vline(x0, y0 + 2, y1 - 1, C("stone", 5))
    cv.vline(x1, y0 + 2, y1 - 1, C("pavement", 2))
    cv.hline(x0 + 1, x1 - 1, y0, C("stone", 5))
    cv.p(x0 + 2, y0 + 1, C("stone", 0))
    cv.p(x0 + 3, y0 + 1, C("stone", 0))

    # Narrow 2px vertical slit opening (x0+2..x0+3)
    for y in range(y0 + 2, y1):
        cv.p(x0 + 1, y, C("stone", 0))
        cv.p(x0 + 4, y, C("stone", 0))
        if lit and y >= y0 + h // 2:
            # Warm stairwell torchlight glowing up from spiral stone steps
            cv.p(x0 + 2, y, C("yellow", 4) if y >= y1 - 3 else C("orange", 3))
            cv.p(x0 + 3, y, C("orange", 4) if y >= y1 - 3 else C("red", 2))
        else:
            cv.p(x0 + 2, y, C("kuro", 0))
            cv.p(x0 + 3, y, C("ink", 1))
    # Horizontal iron security bar mid-slit
    cv.hline(x0 + 1, x0 + 4, y0 + h // 2, C("kuro", 0))
    # Sloped stone sill
    cv.hline(x0, x1, y1, C("stone", 6))
    cv.hline(x0 + 1, x1 - 1, y1 + 1, C("pavement", 0))


def build_clock_belltower() -> Canvas:
    """Build gm-w12-clock-belltower.png (80x144, 5x9 tiles)."""
    cv = Canvas(80, 144)

    # ------------------------------------------------------------------
    # 1. Steep 4-Sided 3/4 Swept Witch-Hat Dark-Slate Spire Roof (y=1..52)
    # ------------------------------------------------------------------
    _draw_witch_hat_spire_roof(cv)

    # ------------------------------------------------------------------
    # 2. Machicolated Cornice, 4 Gargoyles & Open Bronze-Bell Arcade (y=46..81)
    # ------------------------------------------------------------------
    _draw_belfry_arcade_and_bronze_bell(cv)

    # ------------------------------------------------------------------
    # 3. Giant Illuminated Midnight Victorian Clock Stage (y=82..111)
    # ------------------------------------------------------------------
    _draw_midnight_victorian_clock_stage(cv)

    # ------------------------------------------------------------------
    # 4. Coursed-Stone Lower Tower Shaft, Slit Windows & Base Plinth (y=112..140)
    # ------------------------------------------------------------------
    # Molded stone stringcourse below clock stage (x=11..68, y=111..113)
    cv.hline(11, 68, 111, C("stone", 6))
    cv.hline(11, 68, 112, C("stone", 4))
    cv.hline(12, 67, 113, C("pavement", 0))
    cv.p(11, 111, C("stone", 0))
    cv.p(68, 111, C("stone", 0))

    # Tall coursed-stone lower shaft with damp moss along base (x=12..67, y=114..134)
    draw_ashlar_masonry(cv, 12, 114, 67, 134, course_h=5, base_idx=3, moss_rows=8, seed=931)
    draw_corner_quoins(cv, 12, 114, 134, side="left", long_w=5, short_w=3, step_h=5)
    draw_corner_quoins(cv, 67, 114, 134, side="right", long_w=5, short_w=3, step_h=5)

    # Battered Flared Stone Plinth Base (x=9..70, y=134..140)
    cv.hline(10, 69, 134, C("stone", 5))
    draw_ashlar_masonry(cv, 10, 135, 69, 139, course_h=3, base_idx=2, moss_rows=5, seed=937)
    cv.vline(9, 135, 140, C("stone", 0))
    cv.vline(10, 135, 139, C("stone", 5))
    cv.vline(69, 135, 139, C("pavement", 1))
    cv.vline(70, 135, 140, C("stone", 0))
    cv.hline(9, 70, 140, C("stone", 0))

    # Staggered Narrow Vertical Gothic Stairwell Slit Windows on Left & Right Flanks!
    _draw_narrow_gothic_slit_window(cv, x0=17, y0=117, h=14, lit=True)
    _draw_narrow_gothic_slit_window(cv, x0=57, y0=115, h=14, lit=True)

    # ------------------------------------------------------------------
    # 5. Arched Iron-Bound Oak Base Door (dx=2, x=24..55) + Steps + Gas Lantern
    # ------------------------------------------------------------------
    # Heavy Pointed Stone Voussoir Entrance Arch (x=28..51, y=115..137, keystone at x=39..40)
    y_spring_d = 123
    for y in range(115, 138):
        for x in range(28, 52):
            if y < y_spring_d:
                dy = y_spring_d - y
                max_dx = 11.6 * (1.0 - (dy / 8.8) ** 1.35)
                dist = abs(x - 39.5)
                if dist > max_dx:
                    continue
                ring = max_dx - dist
            else:
                dist = abs(x - 39.5)
                ring = 11.6 - dist

            if ring < 1.15:
                cv.p(x, y, C("stone", 0))
            elif ring < 3.4:
                # Alternating dressed stone voussoirs around arch!
                v_step = (x + y) // 3
                if x in (39, 40) and y <= 118:
                    cv.p(x, y, C("stone", 6))  # Prominent carved keystone
                elif x < 40:
                    cv.p(x, y, C("stone", 5 if v_step % 2 == 0 else 4))
                else:
                    cv.p(x, y, C("stone", 3 if v_step % 2 == 0 else 2))
            elif ring < 4.4:
                cv.p(x, y, C("wood", 0))
            else:
                # Heavy Aged Iron-Bound Oak Door (x=32..47, y=119..137)
                plank = (x - 32) % 3
                tone = 3 if plank == 1 else (2 if plank == 0 else 1)
                cv.p(x, y, C("wood" if tone == 3 else "darkwood", tone))

    # Central door split seam
    cv.vline(39, 119, 137, C("wood", 0))
    cv.vline(40, 119, 137, C("wood", 3))

    # Heavy Wrought-Iron Horizontal Reinforcement Bands + Steel Rivets
    for hy in (124, 130, 135):
        cv.hline(32, 47, hy, C("kuro", 0))
        for rx in (33, 36, 43, 46):
            cv.p(rx, hy, C("steel", 4))

    # Small barred iron peep-grille in upper right door leaf glowing warm amber inside
    cv.box(42, 120, 45, 123, C("kuro", 0), C("orange", 4))
    cv.p(43, 121, C("yellow", 5))
    cv.vline(44, 120, 123, C("kuro", 0))

    # Heavy brass/iron ring handle on door
    cv.p(37, 128, C("brass", 5))
    cv.p(37, 129, C("brass", 3))

    # Wrought-Iron Gas Lantern mounted beside the stone arch (cx=25, cy=123)!
    draw_gaslight_sconce(cv, cx=25, cy=123, bracket_dir=2)

    # 3-Tier Worn Stone Steps across dx=2..center (x=24..55, y=137..141)
    tower_steps = [
        (28, 51, 138),
        (26, 53, 139),
        (24, 55, 141),
    ]
    for sx0, sx1, sy in tower_steps:
        cv.hline(sx0, sx1, sy - 1, C("stone", 6))
        cv.hline(sx0, sx1, sy, C("stone", 3))
        cv.p(sx0, sy - 1, C("stone", 0))
        cv.p(sx1, sy - 1, C("stone", 0))
        cv.p(sx0, sy, C("stone", 0))
        cv.p(sx1, sy, C("stone", 0))
        # Warm gas-lantern glow on left half of steps
        cv.hline(sx0 + 2, 38, sy - 1, C("cream", 5))

    # ------------------------------------------------------------------
    # 6. Grounded 3/4 Contact Shadows & Flush Stepped Right-Flank Shadow
    # ------------------------------------------------------------------
    cv.vline(67, 58, 78, C("pavement", 0))
    cv.vline(68, 60, 78, C("kuro", 0))
    cv.vline(67, 82, 110, C("pavement", 0))
    cv.vline(68, 82, 110, C("kuro", 0))
    cv.vline(68, 114, 133, C("pavement", 0))
    cv.vline(69, 114, 133, C("kuro", 0))
    cv.vline(71, 136, 140, C("kuro", 0))
    cv.hline(9, 23, 141, C("kuro", 0))
    cv.hline(10, 23, 142, C("pavement", 0))
    cv.hline(56, 71, 141, C("kuro", 0))
    cv.hline(56, 70, 142, C("pavement", 0))
    cv.hline(24, 55, 142, C("kuro", 0))
    cv.hline(26, 53, 143, C("pavement", 0))

    return cv


# ==============================================================================
# Batch Entry Point & Programmatic Palette / Binary-Alpha Verification
# ==============================================================================
BUILDERS = [
    ("gm-w12-manor-main-wing.png", build_manor_main_wing),
    ("gm-w12-crimson-chapel.png", build_crimson_chapel),
    ("gm-w12-clock-belltower.png", build_clock_belltower),
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G35 Gold Standard Gothic-Manor Grand Architecture A (3 PNGs)"
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination directory for generated 1x PNGs (default: _stage_g35)",
    )
    args = parser.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for filename, builder_fn in BUILDERS:
        cv = builder_fn()
        out_path = out_dir / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        print(
            f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
        )
        for err in rep.errors:
            print(f"   ERROR: {err}", file=sys.stderr)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
