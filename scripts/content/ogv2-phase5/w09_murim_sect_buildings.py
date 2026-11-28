#!/usr/bin/env python3
"""OGv2 Phase 5 Worker P5-09 — Wuxia Martial-Arts Sect & Jianghu Inn Buildings (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Wuxia architectural sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha, zero #000000, zero modern text):
  1. mu-ogv2-bld-sect-main-hall.png  (112x112, 7x7) — Grand Wuxia Righteous Sect Main Hall (dx=3)
  2. mu-ogv2-bld-inn-keshe.png       (96x112,  6x7) — Two-story Jianghu Crossroads Inn & Tavern (dx=2..3)
  3. mu-ogv2-bld-pavilion-sword.png  (64x80,   4x5) — Hexagonal Mountain-Peak Sword Meditation Pavilion
  4. mu-ogv2-bld-scripture-tower.png (80x128,  5x8) — Three-story Octagonal Martial Scripture Pagoda (dx=2)
  5. mu-ogv2-bld-biaoju-gate.png     (96x80,   6x5) — Jianghu Armed Escort Agency Compound Gate (dx=2..3)
  6. mu-ogv2-bld-elixir-hall.png     (80x96,   5x6) — Sect Alchemy & Healing Pavilion (dx=2)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-p5" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def disc(self, cx: int, cy: int, r: int, c: Color) -> None:
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im


# ==============================================================================
# Shared Wuxia Architectural Primitives
# ==============================================================================
def _draw_vermilion_column(
    c: Canvas, x: int, y0: int, y1: int, width: int = 3, *, white_plinth: bool = False
) -> None:
    red = R["red"]
    yel = R["yellow"]
    ib = R["ibushi"]
    wh = R["white"]
    kuro = R["kuro"]
    for y in range(y0, y1 + 1):
        under_shadow = y < y0 + 2
        c.px(x, y, red[0])
        if width == 3:
            c.px(x + 1, y, red[2] if under_shadow else red[4])
            c.px(x + 2, y, red[1] if under_shadow else red[2])
        else:
            c.px(x + 1, y, red[2] if under_shadow else red[5])
            c.px(x + 2, y, red[1] if under_shadow else red[3])
            c.px(x + 3, y, red[0])
    # Brass collar ring above plinth
    c.hline(x, x + width - 1, y1 - 2, yel[3])
    # Carved stone drum plinth
    px0, px1 = x - 1, x + width
    if white_plinth:
        c.hline(px0 + 1, px1 - 1, y1 - 1, wh[5])
        c.hline(px0, px1, y1, wh[3])
        c.hline(px0, px1, y1 + 1, wh[1])
    else:
        c.hline(px0 + 1, px1 - 1, y1 - 1, ib[5])
        c.hline(px0, px1, y1, ib[3])
        c.hline(px0, px1, y1 + 1, kuro[1])


def _draw_red_lantern(c: Canvas, cx: int, y_top: int, *, large: bool = False) -> None:
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    kuro = R["kuro"]
    c.px(cx, y_top, kuro[1])
    if large:
        c.hline(cx - 1, cx + 1, y_top + 1, yel[4])
        c.rect(cx - 2, y_top + 2, cx + 2, y_top + 5, red[3])
        c.vline(cx - 2, y_top + 2, y_top + 5, red[1])
        c.vline(cx + 2, y_top + 2, y_top + 5, red[1])
        c.rect(cx - 1, y_top + 2, cx + 1, y_top + 5, red[4])
        c.vline(cx, y_top + 3, y_top + 4, ora[5])
        c.px(cx, y_top + 3, yel[5])
        c.hline(cx - 1, cx + 1, y_top + 6, yel[3])
        c.px(cx, y_top + 7, red[4])
        c.px(cx, y_top + 8, yel[4])
    else:
        c.px(cx, y_top + 1, yel[4])
        c.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, red[3])
        c.px(cx - 1, y_top + 3, red[4])
        c.px(cx, y_top + 3, ora[5])
        c.px(cx, y_top + 2, yel[5])
        c.px(cx, y_top + 5, yel[3])
        c.px(cx, y_top + 6, red[4])


def _draw_wind_bell(c: Canvas, x: int, y_eave: int) -> None:
    yel = R["yellow"]
    ora = R["orange"]
    c.px(x, y_eave + 1, yel[5])
    c.px(x - 1, y_eave + 2, yel[3])
    c.px(x, y_eave + 2, yel[4])
    c.px(x + 1, y_eave + 2, ora[2])
    c.px(x, y_eave + 3, ora[4])


def _draw_dougong_band(
    c: Canvas, x0: int, x1: int, y: int, *, jade_gold: bool = False
) -> None:
    """Under-eave bracket set (두공) frieze."""
    dw = R["darkwood"]
    ced = R["cedar"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    c.hline(x0, x1, y, dw[0])
    c.hline(x0, x1, y + 1, dw[1])
    c.hline(x0, x1, y + 2, red[2] if jade_gold else ced[2])
    for bx in range(x0 + 3, x1 - 2, 6):
        if jade_gold:
            c.hline(bx - 1, bx + 1, y, mid[4])
            c.px(bx, y + 1, yel[4])
            c.px(bx - 1, y + 1, red[4])
            c.px(bx + 1, y + 1, red[3])
        else:
            c.hline(bx - 1, bx + 1, y, ced[4])
            c.px(bx, y + 1, ced[5])
            c.px(bx - 1, y + 1, ced[2])


def _draw_wuxia_sweeping_roof(
    c: Canvas,
    rx0: int,
    rx1: int,
    y_ridge: int,
    ex0: int,
    ex1: int,
    y_eave: int,
    style: str = "charcoal",
    *,
    lift_max: int = 4,
    wing_w: int = 14,
    draw_ridge: bool = True,
    gold_trim: bool = False,
) -> None:
    """Draw a deep 3/4 Wuxia tiled roof with upturned flying eaves (비첨) and hip ridges."""
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    mid = R["midori"]
    teal = R["teal"]
    yel = R["yellow"]
    dw = R["darkwood"]

    if style == "jade":
        # Jade-slate & dark-charcoal glazed tiles
        shades = [mid[0], mid[1], mid[2], mid[3], mid[4], mid[5], teal[4]]
        acc = [kuro[1], teal[1], teal[2], teal[3], mid[5]]
        outline = mid[0]
    elif style == "teal":
        shades = [teal[0], mid[1], teal[1], mid[3], teal[3], teal[4], teal[5]]
        acc = [kuro[1], mid[1], mid[2], teal[2], mid[5]]
        outline = teal[0]
    elif style == "pagoda":
        shades = [kuro[0], kaw[0], kaw[1], kaw[2], kaw[3], kaw[4], kaw[5]]
        acc = [kuro[0], kuro[1], kuro[2], ib[3], ib[5]]
        outline = kuro[0]
    else:
        # Dark charcoal & weathered grey tiles (inn, biaoju)
        shades = [kuro[0], kuro[1], kuro[2], ib[2], ib[3], ib[4], ib[5]]
        acc = [kuro[0], kaw[1], kaw[2], kuro[4], ib[6]]
        outline = kuro[0]

    cx = (ex0 + ex1) / 2.0
    span_h = max(1, y_eave - y_ridge)

    def eave_y_at(x: int) -> int:
        d_left = x - ex0
        d_right = ex1 - x
        d = min(d_left, d_right)
        if d < wing_w:
            u = (wing_w - d) / float(wing_w)
            return y_eave - int(round(lift_max * (u ** 1.65)))
        return y_eave

    def top_y_at(x: int) -> int:
        if x < rx0:
            u = (rx0 - x) / float(max(1, rx0 - ex0))
            e_end = eave_y_at(ex0)
            return int(round(y_ridge + (e_end - 2 - y_ridge) * (u ** 0.88)))
        if x > rx1:
            u = (x - rx1) / float(max(1, ex1 - rx1))
            e_end = eave_y_at(ex1)
            return int(round(y_ridge + (e_end - 2 - y_ridge) * (u ** 0.88)))
        return y_ridge

    # Fill 3/4 sloped tile plane column by column
    for x in range(ex0, ex1 + 1):
        yt = top_y_at(x)
        ye = eave_y_at(x)
        if ye < yt:
            ye = yt
        lit = 1 if x < cx - 2 else (0 if x < cx + 10 else -1)
        for y in range(yt, ye + 1):
            t = (y - y_ridge) / float(span_h)
            # Fanning tile rib spacing
            fan = (x - cx) / (0.86 + 0.22 * t)
            rib_mod = int(round(fan + 200)) % 3
            course = (y - ye) % 4 == 0
            if y == yt:
                c.px(x, y, outline)
                continue
            if y == ye:
                # Round drip-tile eave pearls (수막새)
                if rib_mod == 0:
                    c.px(x, y, yel[4] if gold_trim else shades[6])
                elif rib_mod == 1:
                    c.px(x, y, shades[4])
                else:
                    c.px(x, y, shades[1])
                continue

            base_idx = 2 if t < 0.25 else (3 if t < 0.65 else 4)
            idx = max(1, min(6, base_idx + lit + (1 if rib_mod == 0 else (-1 if rib_mod == 2 else 0))))
            if course and rib_mod != 0:
                idx = max(1, idx - 1)
            col = acc[min(4, max(1, idx - 1))] if ((x + y * 3) % 11 == 0) else shades[idx]
            c.px(x, y, col)

        # Crisp dark eave lip + under-eave shadow
        c.px(x, ye + 1, outline)
        if ex0 + 2 <= x <= ex1 - 2:
            c.px(x, ye + 2, dw[0])

    # Sweeping diagonal hip ridges (추녀마루) from ridge ends to upturned wing horns
    ey_l = eave_y_at(ex0)
    ey_r = eave_y_at(ex1)
    c.line(rx0, y_ridge + 1, ex0, ey_l, ib[5] if not gold_trim else yel[3])
    c.line(rx0 + 1, y_ridge + 2, ex0 + 2, ey_l, kuro[2])
    c.line(rx1, y_ridge + 1, ex1, ey_r, ib[4] if not gold_trim else yel[2])
    c.line(rx1 - 1, y_ridge + 2, ex1 - 2, ey_r, kuro[1])

    # Upturned flying eave horn tips (비첨 귀솟음) + tiny guardian ridge beasts
    c.px(ex0 - 1, ey_l - 1, outline)
    c.px(ex0, ey_l - 1, yel[4] if gold_trim else ib[6])
    c.px(ex0 + 2, ey_l - 1, shades[5])
    c.px(ex1 + 1, ey_r - 1, outline)
    c.px(ex1, ey_r - 1, yel[3] if gold_trim else ib[5])
    c.px(ex1 - 2, ey_r - 1, shades[4])

    # Main horizontal ridge (용마루) & curled dragon-tail finials (치미)
    if draw_ridge:
        c.hline(rx0, rx1, y_ridge - 3, outline)
        c.hline(rx0, rx1, y_ridge - 2, ib[6] if not gold_trim else yel[4])
        for x in range(rx0 + 1, rx1):
            c.px(x, y_ridge - 1, ib[4] if x % 2 == 0 else kuro[3])
        c.hline(rx0, rx1, y_ridge, kuro[1])
        c.hline(rx0 + 1, rx1 - 1, y_ridge + 1, outline)

        # Left dragon-tail Chimi (치미)
        c.vline(rx0 - 1, y_ridge - 6, y_ridge - 1, outline)
        c.vline(rx0, y_ridge - 7, y_ridge - 2, yel[4] if gold_trim else shades[5])
        c.vline(rx0 + 1, y_ridge - 6, y_ridge - 2, shades[4])
        c.px(rx0 + 2, y_ridge - 6, yel[5] if gold_trim else ib[6])
        c.px(rx0 + 2, y_ridge - 4, shades[3])

        # Right dragon-tail Chimi (치미)
        c.vline(rx1 + 1, y_ridge - 6, y_ridge - 1, outline)
        c.vline(rx1, y_ridge - 7, y_ridge - 2, yel[3] if gold_trim else shades[4])
        c.vline(rx1 - 1, y_ridge - 6, y_ridge - 2, shades[3])
        c.px(rx1 - 2, y_ridge - 6, yel[4] if gold_trim else ib[5])
        c.px(rx1 - 2, y_ridge - 4, shades[2])


def _draw_poly_faceted_roof(
    c: Canvas,
    tx0: int,
    tx1: int,
    y_top: int,
    ex0: int,
    ix0: int,
    ix1: int,
    ex1: int,
    y_eave: int,
    side_step: int,
    style: str = "pagoda",
    *,
    wind_bells: bool = False,
) -> None:
    """Draw a 3-facet hexagonal/octagonal Wuxia roof tier with curved eaves and radiating hips."""
    kuro = R["kuro"]
    kaw = R["kawara"]
    ib = R["ibushi"]
    mid = R["midori"]
    teal = R["teal"]
    dw = R["darkwood"]

    if style == "jade":
        left_s = [mid[1], mid[3], mid[4], mid[5], teal[4]]
        mid_s = [mid[0], mid[2], mid[3], mid[4], teal[3]]
        right_s = [teal[0], mid[1], mid[2], teal[2], mid[3]]
        outline = mid[0]
        hip_l, hip_r = mid[6], mid[4]
    else:
        left_s = [kuro[1], kaw[2], kaw[3], kaw[4], ib[5]]
        mid_s = [kuro[0], kaw[1], kaw[2], kaw[3], ib[4]]
        right_s = [kuro[0], kuro[1], kaw[1], kuro[3], kaw[2]]
        outline = kuro[0]
        hip_l, hip_r = ib[5], ib[3]

    cx = (ex0 + ex1) / 2.0

    def facet_bounds(x: int) -> tuple[int, int, list[Color]]:
        if x < ix0:
            u = (ix0 - x) / float(max(1, ix0 - ex0))
            # Outer side eave rises smoothly + extra upturned horn at tip
            horn = 2 if x <= ex0 + 2 else (1 if x <= ex0 + 5 else 0)
            ye = int(round(y_eave - side_step * u)) - horn
            yt = int(round(y_top + (ye - 2 - y_top) * max(0.0, (tx0 - x) / float(max(1, tx0 - ex0 + 2)))))
            if x >= tx0:
                yt = y_top
            return yt, ye, left_s
        if x > ix1:
            u = (x - ix1) / float(max(1, ex1 - ix1))
            horn = 2 if x >= ex1 - 2 else (1 if x >= ex1 - 5 else 0)
            ye = int(round(y_eave - side_step * u)) - horn
            yt = int(round(y_top + (ye - 2 - y_top) * max(0.0, (x - tx1) / float(max(1, ex1 - tx1 + 2)))))
            if x <= tx1:
                yt = y_top
            return yt, ye, right_s
        # Central front facet: slight Wuxia upward curve near inner hip spurs
        d_hip = min(x - ix0, ix1 - x)
        spur = 1 if d_hip <= 2 else 0
        ye = y_eave - spur
        return y_top, ye, mid_s

    for x in range(ex0, ex1 + 1):
        yt, ye, pal = facet_bounds(x)
        if ye < yt:
            ye = yt
        for y in range(yt, ye + 1):
            if y == yt:
                c.px(x, y, outline)
                continue
            if y == ye:
                c.px(x, y, pal[4] if (x % 3 == 0) else pal[2])
                continue
            rib = int(round((x - cx) / 1.0)) % 3
            course = (y - ye) % 4 == 0
            idx = 3 if rib == 0 else (1 if rib == 2 else 2)
            if course and rib != 0:
                idx = max(1, idx - 1)
            c.px(x, y, pal[idx])
        c.px(x, ye + 1, outline)
        if ex0 + 2 <= x <= ex1 - 2:
            c.px(x, ye + 2, dw[0])

    # 4 radiating hip ridges defining the hexagonal/octagonal 3D geometry
    ey_l = facet_bounds(ex0)[1]
    ey_r = facet_bounds(ex1)[1]
    t_mid_l = tx0 + max(1, (tx1 - tx0) // 3)
    t_mid_r = tx1 - max(1, (tx1 - tx0) // 3)
    c.line(tx0, y_top, ex0, ey_l, hip_l)
    c.line(t_mid_l, y_top, ix0, y_eave - 1, hip_l)
    c.line(t_mid_r, y_top, ix1, y_eave - 1, hip_r)
    c.line(tx1, y_top, ex1, ey_r, hip_r)

    # Upturned horn tips at outer corners
    c.px(ex0 - 1, ey_l - 1, outline)
    c.px(ex0, ey_l - 1, hip_l)
    c.px(ex1 + 1, ey_r - 1, outline)
    c.px(ex1, ey_r - 1, hip_r)

    if wind_bells:
        _draw_wind_bell(c, ex0 + 1, ey_l + 1)
        _draw_wind_bell(c, ex1 - 1, ey_r + 1)
        _draw_wind_bell(c, ix0, y_eave + 1)
        _draw_wind_bell(c, ix1, y_eave + 1)


# ==============================================================================
# 1. mu-ogv2-bld-sect-main-hall.png (112x112, 7x7 tiles)
# ==============================================================================
def build_sect_main_hall() -> Canvas:
    c = Canvas(112, 112)
    kuro = R["kuro"]
    ib = R["ibushi"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    mid = R["midori"]
    teal = R["teal"]
    navy = R["navy"]
    pav = R["pavement"]

    # Ground contact shadow (top-left sun -> heavier on right & bottom)
    c.rect(9, 95, 105, 100, pav[1])
    c.rect(11, 96, 104, 99, pav[0])
    c.rect(43, 105, 70, 110, pav[1])
    c.rect(45, 107, 68, 109, pav[0])

    # --------------------------------------------------------------------------
    # Raised White-Stone Sumeru Terrace (수미좌 기단, x=8..103, y=87..97)
    # --------------------------------------------------------------------------
    c.rect(8, 87, 103, 97, cw[0])
    c.hline(9, 102, 87, wh[6])   # crisp 3/4 terrace top lip
    c.hline(9, 102, 88, wh[4])
    c.hline(9, 102, 89, cw[2])
    # Carved recessed lotus/cloud waist panels across white stone base
    for y in range(90, 96):
        for x in range(9, 103):
            col = wh[4] if x < 56 else wh[3]
            if y in (90, 95):
                col = cw[2] if x < 56 else cw[1]
            elif (x % 14) in (0, 13):
                col = cw[1]
            elif y == 92 and (x % 14) in (5, 6, 7, 8):
                col = wh[6] if x < 56 else wh[5]
            c.px(x, y, col)
    c.hline(8, 103, 96, cw[0])
    c.hline(8, 103, 97, kuro[1])

    # --------------------------------------------------------------------------
    # 1F Grand Colonnade & Sanctuary Facade (x=12..99, y=58..87)
    # --------------------------------------------------------------------------
    c.rect(12, 58, 99, 87, dw[0])
    # Vermilion upper architrave beam & golden cloud spots
    c.rect(13, 59, 98, 62, red[2])
    c.hline(13, 98, 59, red[4])
    for x in range(18, 95, 8):
        c.px(x, 60, yel[4])
        c.px(x + 1, 60, mid[4])

    # 4 Flanking Lattice Window Bays: (17..28), (33..44), (67..78), (83..94)
    for bx0, bx1 in ((17, 28), (33, 44), (67, 78), (83, 94)):
        # Lower carved white-stone & grey-brick wainscot (y=79..86)
        c.rect(bx0, 79, bx1, 86, ib[3] if bx0 < 56 else ib[2])
        c.hline(bx0, bx1, 79, wh[5])
        c.rect(bx0 + 2, 81, bx1 - 2, 84, wh[3] if bx0 < 56 else cw[2])
        # Crimson & cedar geometric lattice window (y=63..78)
        c.rect(bx0, 63, bx1, 78, dw[1])
        c.box_outline(bx0, 63, bx1, 78, red[3])
        for lx in range(bx0 + 2, bx1, 3):
            c.vline(lx, 64, 77, ced[4] if bx0 < 56 else ced[3])
        for ly in (67, 71, 75):
            c.hline(bx0 + 1, bx1 - 1, ly, ced[3])
        # Subtle warm interior candle sheen in inner bays
        if bx0 in (33, 67):
            c.px(bx0 + 4, 69, ora[3])
            c.px(bx0 + 7, 69, ora[3])

    # Central Grand Sanctuary Portal at dx=3 (tile x=48..63 -> x=49..62, y=62..87)
    c.rect(48, 62, 63, 87, dw[0])
    c.box_outline(49, 62, 62, 87, red[4])
    # Open folding crimson-gold lattice door leaves on left (49..52) and right (59..62)
    for dx0, dx1 in ((49, 52), (59, 62)):
        c.rect(dx0, 63, dx1, 86, red[2])
        for ly in range(65, 85, 3):
            c.hline(dx0 + 1, dx1 - 1, ly, yel[3])
    # Deep lit sanctuary interior (x=53..58, y=63..86) with ceremonial bronze tripod censer & altar glow
    c.rect(53, 63, 58, 86, dw[0])
    c.hline(53, 58, 64, red[3])
    c.rect(54, 70, 57, 73, ora[3])
    c.hline(54, 57, 70, yel[4])
    # Tripod incense censer silhouette at threshold interior
    c.rect(54, 78, 57, 81, yel[3])
    c.hline(54, 57, 78, yel[5])
    c.px(54, 82, yel[2])
    c.px(57, 82, yel[2])
    c.px(55, 75, cw[4])
    c.px(56, 73, cw[3])
    c.hline(50, 61, 86, wh[4])  # marble door sill

    # 6 Majestic Vermilion Columns on white marble plinths
    for col_x in (13, 29, 45, 64, 80, 96):
        _draw_vermilion_column(c, col_x, 59, 86, width=3, white_plinth=True)

    # Hanging Red Sect Lanterns in flanking inner bays
    _draw_red_lantern(c, 38, 61, large=True)
    _draw_red_lantern(c, 72, 61, large=True)

    # Carved White-Stone Terrace Balustrades (석난간, left x=9..45, right x=66..102, y=82..88)
    for rx0, rx1 in ((9, 45), (66, 102)):
        c.hline(rx0, rx1, 83, wh[6])  # top jade-white handrail
        c.hline(rx0, rx1, 84, cw[3])
        for px in range(rx0, rx1 + 1, 6):
            c.vline(px, 82, 87, wh[5])
            c.px(px, 81, wh[6])       # carved lotus post cap (망주석)
            if px + 3 <= rx1:
                c.rect(px + 2, 85, px + 4, 86, cw[2])

    # --------------------------------------------------------------------------
    # Lower Roof Tier (2nd-tier sweeping jade-slate & dark-charcoal eaves, y=38..58)
    # --------------------------------------------------------------------------
    _draw_dougong_band(c, 11, 100, 56, jade_gold=True)
    _draw_wuxia_sweeping_roof(
        c,
        rx0=16, rx1=95, y_ridge=38,
        ex0=2, ex1=109, y_eave=54,
        style="jade", lift_max=5, wing_w=16,
        draw_ridge=False, gold_trim=True,
    )

    # Upper story recessed clerestory gallery & columns (x=22..89, y=31..39)
    c.rect(22, 31, 89, 39, dw[1])
    for ux in (24, 36, 74, 86):
        c.vline(ux, 31, 39, red[3])
        c.vline(ux + 1, 31, 39, red[4])
    for wx in range(28, 84, 3):
        if not (41 <= wx <= 70):
            c.vline(wx, 33, 38, ced[4])

    # --------------------------------------------------------------------------
    # Upper Roof Tier (1st-tier sweeping jade-slate roof + dragon-tail Chimi, y=2..34)
    # --------------------------------------------------------------------------
    _draw_dougong_band(c, 20, 91, 30, jade_gold=True)
    _draw_wuxia_sweeping_roof(
        c,
        rx0=25, rx1=86, y_ridge=10,
        ex0=10, ex1=101, y_eave=28,
        style="jade", lift_max=4, wing_w=14,
        draw_ridge=True, gold_trim=True,
    )
    # Central Golden Flame/Pearl Treasure Finial (보주) on main ridge (x=54..57, y=2..7)
    c.vline(55, 2, 6, yel[5])
    c.vline(56, 3, 6, yel[4])
    c.rect(54, 4, 57, 6, yel[4])
    c.px(55, 4, wh[6])
    c.hline(53, 58, 7, ora[3])

    # --------------------------------------------------------------------------
    # Grand Golden Plaque with Taiji & Upright Sword Emblem (현판, x=43..68, y=30..39)
    # --------------------------------------------------------------------------
    c.rect(43, 30, 68, 39, kuro[0])
    c.box_outline(44, 31, 67, 38, yel[4])
    c.px(44, 31, yel[5])
    c.px(67, 31, yel[5])
    c.rect(45, 32, 66, 37, navy[0])
    # Central Taiji circle + crossed/upright golden martial sword emblem (zero text!)
    c.disc(55, 34, 2, teal[4])
    c.px(54, 33, wh[6])
    c.px(55, 33, wh[6])
    c.px(56, 35, mid[1])
    c.px(55, 35, yel[5])
    # Flanking ornamental golden sword/cloud seal flourishes
    c.vline(49, 33, 36, yel[5])
    c.hline(48, 50, 34, yel[4])
    c.vline(61, 33, 36, yel[5])
    c.hline(60, 62, 34, yel[4])

    # --------------------------------------------------------------------------
    # Carved White-Stone Balustrade Stairway at dx=3 (x=46..65, y=87..109)
    # --------------------------------------------------------------------------
    for step in range(7):
        sy = 88 + step * 3
        c.hline(48, 63, sy, wh[6])       # lit white marble step tread
        c.hline(48, 63, sy + 1, wh[4])
        c.hline(48, 63, sy + 2, cw[2])   # step riser
        # Central carved cloud-dragon spirit stone ramp (답도, x=53..58)
        c.hline(53, 58, sy, cw[4])
        c.hline(54, 57, sy + 1, wh[5] if step % 2 == 0 else cw[3])
        c.px(55, sy, wh[6])
        # Stepped white-marble flanking balustrades (x=46..47 and x=64..65)
        c.rect(46, sy - 2, 47, sy + 2, wh[5])
        c.px(46, sy - 2, wh[6])
        c.rect(64, sy - 2, 65, sy + 2, wh[4])
        c.px(65, sy + 1, cw[1])

    # Bottom carved marble newel posts (망주석) flanking foot of stairs
    for nx in (45, 64):
        c.rect(nx, 103, nx + 2, 109, wh[5])
        c.box_outline(nx, 103, nx + 2, 109, cw[1])
        c.hline(nx, nx + 2, 102, wh[6])
        c.px(nx + 1, 101, yel[4])
    c.hline(45, 66, 109, kuro[1])

    return c


# ==============================================================================
# 2. mu-ogv2-bld-inn-keshe.png (96x112, 6x7 tiles)
# ==============================================================================
def build_inn_keshe() -> Canvas:
    c = Canvas(96, 112)
    kuro = R["kuro"]
    ib = R["ibushi"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    br = R["brick"]
    moss = R["moss"]
    st = R["straw"]
    fl = R["flagstone"]
    pav = R["pavement"]
    wh = R["white"]

    # Ground shadow around stone plinth, wine jars & dx=2..3 threshold
    c.rect(6, 100, 88, 106, pav[1])
    c.rect(8, 101, 86, 105, pav[0])
    c.rect(30, 105, 65, 109, pav[1])

    # Stone foundation plinth (x=7..82, y=97..103) + central flagstone step at dx=2..3 (x=32..63)
    c.rect(7, 97, 82, 103, kuro[1])
    for y in range(98, 103):
        for x in range(8, 82):
            c.px(x, y, ib[4] if (x + y * 5) % 9 != 0 else ib[2])
    c.hline(8, 81, 97, ib[5])
    # Wide welcoming flagstone step across dx=2..3 (x=32..63, y=101..107)
    for si, sy in enumerate((101, 104)):
        c.hline(32 - si, 63 + si, sy, fl[5])
        c.hline(32 - si, 63 + si, sy + 1, fl[3])
        c.hline(32 - si, 63 + si, sy + 2, kuro[1])

    # --------------------------------------------------------------------------
    # 1F Open Timber Dining Front (x=9..80, y=71..97, threshold at dx=2..3)
    # --------------------------------------------------------------------------
    c.rect(9, 71, 80, 97, dw[0])

    # Left Bay (x=11..30, y=73..96): Tavern Liquor Counter (술청) & Bottle Rack
    c.rect(11, 73, 30, 85, dw[1])
    # Shelves with turquoise/white porcelain wine flasks
    for sy in (77, 82):
        c.hline(12, 29, sy, ced[3])
        for fx in range(14, 29, 4):
            c.rect(fx, sy - 3, fx + 1, sy - 1, wh[5] if fx % 8 == 2 else R["teal"][4])
            c.px(fx, sy - 4, red[3])
    # Wooden counter front (y=85..96)
    c.hline(11, 30, 85, fw[5])
    c.hline(11, 30, 86, fw[4])
    for x in range(11, 31):
        c.vline(x, 87, 96, ced[3] if x % 3 != 0 else wd[2])

    # Central Open Dining Portal across dx=2..3 (x=32..63, y=72..97)
    c.rect(32, 72, 63, 97, dw[0])
    # Rolled bamboo blind (주렴) across top of open portal (y=73..77)
    for y in range(73, 78):
        for x in range(33, 63):
            c.px(x, y, st[4] if (x + y) % 2 == 0 else st[2])
    c.hline(33, 62, 78, red[3])
    # Warm lit tavern floor & wooden table/benches visible inside
    c.rect(34, 88, 61, 96, dw[2])
    # Wooden dining table inside (x=40..55, y=85..93) with wine pot & bowls
    c.hline(40, 55, 85, fw[5])
    c.hline(40, 55, 86, fw[3])
    c.vline(42, 87, 93, wd[3])
    c.vline(53, 87, 93, wd[3])
    c.hline(36, 39, 89, ced[4])  # left bench
    c.hline(56, 59, 89, ced[4])  # right bench
    c.rect(46, 82, 48, 84, R["teal"][4])  # celadon wine pot
    c.px(43, 84, wh[6])                   # bowl
    c.px(51, 84, wh[6])                   # bowl
    # Warm lantern glow overhead inside
    c.disc(47, 80, 1, yel[5])

    # Right Bay (x=65..78, y=73..96): Lattice Window & Wooden Planks
    c.rect(65, 73, 78, 87, cr[4])
    c.rect(67, 75, 76, 85, dw[1])
    c.box_outline(67, 75, 76, 85, ced[4])
    for lx in (70, 73):
        c.vline(lx, 76, 84, ced[4])
    c.hline(68, 75, 80, ced[4])
    c.px(69, 78, ora[4])
    c.px(74, 78, ora[3])
    for x in range(65, 79):
        c.vline(x, 88, 96, wd[3] if x % 3 != 0 else wd[1])

    # 1F Heavy Timber Columns
    for px in (9, 30, 63, 78):
        for y in range(71, 97):
            c.px(px, y, wd[0])
            c.px(px + 1, y, ced[4])
            c.px(px + 2, y, wd[2])

    # Plump Glazed Terracotta Wine Jars (술독 / 주단지) with Red Cloth Seals!
    def draw_wine_jar(jx: int, jy: int) -> None:
        # Round belly 7x8 with red cloth lid tied with straw cord
        c.disc(jx, jy, 3, cha[3])
        c.disc(jx - 1, jy - 1, 2, cha[5])
        c.px(jx - 1, jy - 1, cha[6])
        c.vline(jx + 3, jy - 1, jy + 2, cha[1])
        c.hline(jx - 2, jx + 2, jy + 3, dw[0])
        # Red cloth seal cap on mouth
        c.hline(jx - 2, jx + 2, jy - 4, red[4])
        c.hline(jx - 3, jx + 3, jy - 3, red[3])
        c.hline(jx - 2, jx + 2, jy - 2, st[4])  # straw tie cord

    draw_wine_jar(13, 98)
    draw_wine_jar(20, 100)
    draw_wine_jar(26, 99)
    draw_wine_jar(70, 99)
    draw_wine_jar(77, 101)

    # --------------------------------------------------------------------------
    # 1F Tiled Pent Roof Skirt (층간 차양 지붕, x=4..85, y=62..71)
    # --------------------------------------------------------------------------
    _draw_wuxia_sweeping_roof(
        c,
        rx0=9, rx1=80, y_ridge=62,
        ex0=4, ex1=85, y_eave=70,
        style="charcoal", lift_max=3, wing_w=10,
        draw_ridge=False,
    )

    # --------------------------------------------------------------------------
    # 2F Open Timber Balcony with Red Lanterns & Railing (x=9..82, y=35..62)
    # --------------------------------------------------------------------------
    c.rect(10, 35, 80, 61, dw[1])
    # Cream plaster back wall + 3 warm lit lattice doors opening onto balcony
    c.rect(12, 37, 78, 55, cr[4])
    for wx0, wx1 in ((15, 27), (37, 52), (62, 74)):
        c.rect(wx0, 39, wx1, 55, dw[1])
        c.box_outline(wx0, 39, wx1, 55, ced[3])
        # Warm amber candlelight inside 2F guest rooms
        c.rect(wx0 + 2, 42, wx1 - 2, 52, ora[2])
        c.rect(wx0 + 3, 44, wx1 - 3, 50, ora[4])
        c.px((wx0 + wx1) // 2, 46, yel[5])
        for lx in range(wx0 + 3, wx1, 3):
            c.vline(lx, 40, 54, ced[4])
        c.hline(wx0 + 1, wx1 - 1, 45, ced[3])
        c.hline(wx0 + 1, wx1 - 1, 50, ced[3])

    # 2F Timber Balcony Posts
    for bx in (10, 31, 56, 78):
        for y in range(35, 61):
            c.px(bx, y, wd[1])
            c.px(bx + 1, y, ced[5])
            c.px(bx + 2, y, wd[3])

    # 2F Open Timber Balcony Railing (난간, x=8..82, y=52..61)
    c.hline(8, 82, 52, fw[5])    # bright cedar top handrail
    c.hline(8, 82, 53, ced[3])
    for rx in range(9, 82):
        if rx % 4 == 0:
            c.vline(rx, 54, 59, ced[5])
        elif rx % 2 == 0:
            c.px(rx, 56, ced[4])
            c.px(rx, 54, dw[0])
            c.px(rx, 58, dw[0])
        else:
            c.vline(rx, 54, 58, dw[0])
    c.hline(8, 82, 59, ced[5])   # balcony deck slab
    c.hline(8, 82, 60, wd[2])
    # Projecting timber joist ends under balcony
    for jx in range(10, 81, 5):
        c.rect(jx, 61, jx + 1, 62, ced[4])

    # 3 Glowing Red Silk Lanterns hanging along 2F balcony eave
    for lx in (21, 45, 68):
        _draw_red_lantern(c, lx, 36, large=True)

    # --------------------------------------------------------------------------
    # Main 3/4 Dark Grey-Tile Roof (y=5..35, x=2..87)
    # --------------------------------------------------------------------------
    _draw_dougong_band(c, 9, 81, 34, jade_gold=False)
    _draw_wuxia_sweeping_roof(
        c,
        rx0=15, rx1=75, y_ridge=10,
        ex0=2, ex1=87, y_eave=32,
        style="charcoal", lift_max=4, wing_w=13,
        draw_ridge=True,
    )
    # Weathered green moss touches on old crossroads inn roof
    for mx, my in ((22, 24), (23, 25), (61, 27), (62, 27)):
        c.px(mx, my, moss[3])

    # --------------------------------------------------------------------------
    # Tall Bamboo Pole Flying a Golden Gourd Tavern Pennant (x=76..94, y=13..104)
    # --------------------------------------------------------------------------
    # Stone socket at foot (x=83..87, y=100..105)
    c.rect(83, 100, 87, 105, ib[4])
    c.box_outline(83, 100, 87, 105, kuro[1])
    # Segmented green-gold bamboo pole (x=85..86, y=13..100)
    for y in range(13, 101):
        joint = (y % 9 == 0)
        c.px(85, y, st[5] if joint else moss[4])
        c.px(86, y, moss[2] if joint else moss[3])
    c.px(85, 12, yel[4])
    # Horizontal bamboo crossbar (x=74..94, y=18..19) + red tassel cord
    c.hline(74, 94, 18, st[4])
    c.hline(74, 94, 19, wd[3])
    c.px(74, 20, red[4])
    c.px(94, 20, red[4])

    # Fluttering Saffron-Gold Tavern Pennant with Crimson Border & Gourd Emblem (x=75..93, y=20..47)
    for y in range(20, 48):
        wave = 1 if 27 <= y <= 36 else 0
        px0 = 75 + wave
        px1 = 92 + wave
        # Swallowtail V-notch at bottom (y=43..47)
        for x in range(px0, px1 + 1):
            if y >= 43 and abs(x - (px0 + px1) // 2) < (y - 42):
                continue
            border = x in (px0, px1) or y == 20 or y >= 42
            if border:
                c.px(x, y, red[3] if x < 86 else red[2])
            else:
                c.px(x, y, yel[4] if (x + y) % 5 != 0 else yel[3])

    # Crisp Golden/Bronze Wine Gourd Silhouette Emblem centered on pennant (zero text!)
    gx, gy = 84, 31
    c.rect(gx - 1, gy - 6, gx + 1, gy - 5, red[2])       # gourd stopper
    c.disc(gx, gy - 3, 2, red[1])                        # upper gourd bulb outline
    c.disc(gx, gy - 3, 1, ora[5])                        # upper gourd bulb
    c.hline(gx - 2, gx + 2, gy, red[3])                  # red waist ribbon
    c.disc(gx, gy + 4, 3, red[1])                        # lower gourd bulb outline
    c.disc(gx, gy + 4, 2, ora[4])                        # lower gourd bulb
    c.px(gx - 1, gy + 3, yel[5])                         # specular gleam on gourd

    return c


# ==============================================================================
# 3. mu-ogv2-bld-pavilion-sword.png (64x80, 4x5 tiles)
# ==============================================================================
def build_pavilion_sword() -> Canvas:
    c = Canvas(64, 80)
    kuro = R["kuro"]
    ib = R["ibushi"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    ced = R["cedar"]
    wd = R["wood"]
    mid = R["midori"]
    teal = R["teal"]
    pav = R["pavement"]
    steel = R["steel"]

    # Ground contact shadow around hexagonal stone base & steps
    c.rect(6, 65, 58, 72, pav[1])
    c.rect(9, 67, 56, 71, pav[0])
    c.rect(20, 72, 44, 77, pav[1])

    # --------------------------------------------------------------------------
    # Carved Hexagonal Stone Platform (3/4 top deck + faceted stone base, y=52..71)
    # --------------------------------------------------------------------------
    # Hexagonal top stone floor deck: outer x=6..57 at y=58, back x=16..47 at y=52, front x=18..45 at y=64
    for y in range(52, 65):
        if y <= 58:
            t = (y - 52) / 6.0
            x0 = int(round(16 - 10 * t))
            x1 = int(round(47 + 10 * t))
        else:
            t = (y - 58) / 6.0
            x0 = int(round(6 + 12 * t))
            x1 = int(round(57 - 12 * t))
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (52, 64)
            seam = (x + y * 2) % 8 == 0 or x == 31
            if edge:
                c.px(x, y, cw[4] if y < 60 else wh[5])
            elif seam:
                c.px(x, y, cw[2])
            else:
                c.px(x, y, wh[4] if x < 32 else cw[3])

    # Front-left (x=6..18), center (x=18..45), front-right (x=45..57) vertical stone facets
    for x in range(6, 58):
        if x < 18:
            yf = int(round(58 + (x - 6) * 6 / 12.0))
            pal_top, pal_body = wh[4], cw[2]
        elif x <= 45:
            yf = 64
            pal_top, pal_body = wh[5], cw[3]
        else:
            yf = int(round(64 - (x - 45) * 6 / 12.0))
            pal_top, pal_body = cw[2], cw[0]
        c.px(x, yf, pal_top)
        for dy in range(1, 7):
            c.px(x, yf + dy, kuro[1] if dy == 6 else (cw[1] if (x % 7 == 0) else pal_body))

    # Back two columns (darker for open-air depth) + low back rail
    for bx in (16, 45):
        for y in range(34, 53):
            c.px(bx, y, red[0])
            c.px(bx + 1, y, red[2])
    c.hline(18, 44, 49, red[2])
    c.hline(18, 44, 51, ced[3])

    # Note: y=37..48 between columns remains genuinely TRANSPARENT open mountain air!

    # --------------------------------------------------------------------------
    # Low Stone Sword-Meditation Table & Stools Inside Pavilion (x=21..42, y=47..60)
    # --------------------------------------------------------------------------
    # Left & right round carved stone stools (석좌)
    for sx in (22, 41):
        c.rect(sx - 1, 53, sx + 1, 57, cw[2])
        c.hline(sx - 1, sx + 1, 53, wh[5])
        c.hline(sx - 1, sx + 1, 57, kuro[1])

    # Central carved stone table (석탁, x=26..37, y=49..58)
    c.rect(26, 50, 37, 53, cw[3])
    c.box_outline(26, 50, 37, 53, cw[1])
    c.hline(27, 36, 50, wh[6])
    c.rect(28, 54, 30, 58, cw[1])
    c.rect(33, 54, 35, 58, cw[0])
    # Resting Wuxia Sword in Jade/Gold Scabbard + Tiny Incense Burner on tabletop!
    c.line(27, 52, 36, 50, mid[1])    # scabbard body
    c.px(27, 52, yel[4])              # golden chape
    c.px(35, 50, yel[5])              # golden sword guard (검격)
    c.px(37, 50, red[4])              # crimson sword tassel
    c.px(30, 49, yel[4])              # tiny brass incense burner
    c.px(30, 47, cw[4])               # delicate incense wisp dot

    # Outer-left & outer-right columns (x=7..9 and x=54..56) + angled bench railings
    _draw_vermilion_column(c, 7, 30, 57, width=3, white_plinth=True)
    _draw_vermilion_column(c, 54, 30, 57, width=3, white_plinth=True)
    c.line(9, 53, 19, 59, red[4])
    c.line(9, 55, 19, 61, ced[4])
    c.line(54, 53, 44, 59, red[2])
    c.line(54, 55, 44, 61, ced[2])

    # Front two main vermilion columns (x=18..20 and x=43..45)
    _draw_vermilion_column(c, 18, 34, 63, width=3, white_plinth=True)
    _draw_vermilion_column(c, 43, 34, 63, width=3, white_plinth=True)

    # Ornate open-work hanging lattice frieze (걸연) under front & side eaves
    c.hline(21, 42, 36, red[4])
    c.hline(21, 42, 37, yel[3])
    c.px(22, 38, red[3])
    c.px(23, 38, yel[4])
    c.px(40, 38, yel[4])
    c.px(41, 38, red[3])

    # --------------------------------------------------------------------------
    # Sweeping 6-Sided Dark-Jade Tiled Roof + Golden Finial (y=2..35, x=2..61)
    # --------------------------------------------------------------------------
    _draw_poly_faceted_roof(
        c,
        tx0=29, tx1=34, y_top=10,
        ex0=3, ix0=19, ix1=44, ex1=60,
        y_eave=34, side_step=5,
        style="jade", wind_bells=False,
    )
    # Gleaming Golden Lotus & Sword-Tip Finial at hexagonal apex (x=29..34, y=2..10)
    c.vline(31, 2, 9, yel[5])
    c.vline(32, 3, 9, yel[4])
    c.hline(30, 33, 6, yel[4])
    c.disc(31, 7, 2, yel[4])
    c.px(31, 6, wh[6])
    c.hline(29, 34, 9, ora[3])
    c.hline(28, 35, 10, teal[4])

    # Carved front stone steps (x=21..42, y=65..76)
    for si, sy in enumerate((65, 68, 71, 74)):
        c.hline(22, 41, sy, wh[6])
        c.hline(22, 41, sy + 1, cw[3])
        c.hline(21, 42, sy + 2, cw[1] if si < 3 else kuro[1])
        c.vline(21, sy - 1, sy + 1, wh[5])
        c.vline(42, sy - 1, sy + 1, cw[2])

    return c


# ==============================================================================
# 4. mu-ogv2-bld-scripture-tower.png (80x128, 5x8 tiles)
# ==============================================================================
def build_scripture_tower() -> Canvas:
    c = Canvas(80, 128)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    navy = R["navy"]
    pav = R["pavement"]

    # Ground shadow around octagonal stone pedestal & dx=2 steps (x=32..47)
    c.rect(8, 114, 73, 121, pav[1])
    c.rect(11, 116, 71, 120, pav[0])
    c.rect(28, 121, 52, 126, pav[1])

    # --------------------------------------------------------------------------
    # Octagonal Carved Stone Pedestal (y=112..120, x=10..69)
    # --------------------------------------------------------------------------
    for x in range(10, 70):
        if x < 22:
            yt = int(round(112 - (22 - x) * 3 / 12.0))
            sh_top, sh_body = ib[5], ib[3]
        elif x <= 57:
            yt = 112
            sh_top, sh_body = wh[5], ib[4]
        else:
            yt = int(round(112 - (x - 57) * 3 / 12.0))
            sh_top, sh_body = ib[3], ib[2]
        c.px(x, yt, sh_top)
        for dy in range(1, 8):
            c.px(x, yt + dy, kuro[1] if dy == 7 else (ib[2] if x % 8 == 0 else sh_body))

    def draw_oct_story_walls(
        wx0: int, ix0: int, ix1: int, wx1: int, y0: int, y1: int, *, has_balcony: bool, is_1f: bool = False
    ) -> None:
        # Left angled facet
        for x in range(wx0, ix0):
            c.vline(x, y0, y1, cr[4] if (x - wx0) > 1 else red[3])
        # Right angled facet
        for x in range(ix1 + 1, wx1 + 1):
            c.vline(x, y0, y1, cr[2] if (wx1 - x) > 1 else red[1])
        # Center facet
        c.rect(ix0, y0, ix1, y1, dw[1])
        # Angled lattice windows on left & right facets
        if ix0 - wx0 >= 7:
            c.rect(wx0 + 2, y0 + 3, ix0 - 2, y1 - 3, dw[1])
            c.box_outline(wx0 + 2, y0 + 3, ix0 - 2, y1 - 3, ced[4])
            c.vline((wx0 + ix0) // 2, y0 + 4, y1 - 4, ced[5])
        if wx1 - ix1 >= 7:
            c.rect(ix1 + 2, y0 + 3, wx1 - 2, y1 - 3, dw[0])
            c.box_outline(ix1 + 2, y0 + 3, wx1 - 2, y1 - 3, ced[2])
            c.vline((ix1 + wx1) // 2, y0 + 4, y1 - 4, ced[3])

        if is_1f:
            # Heavy brass-studded Scripture Vault Doors centered on dx=2 (x=32..47 -> x=33..46)
            c.rect(ix0 + 2, y0 + 2, 31, y1, cr[4])
            c.rect(48, y0 + 2, ix1 - 2, y1, cr[3])
            # Small side lattice windows next to vault door
            for sx0, sx1 in ((ix0 + 3, 30), (49, ix1 - 3)):
                if sx1 - sx0 >= 3:
                    c.rect(sx0, y0 + 4, sx1, y1 - 4, dw[1])
                    c.box_outline(sx0, y0 + 4, sx1, y1 - 4, ced[4])
            # Central vault doors (x=33..46)
            c.rect(33, y0 + 2, 46, y1, red[2])
            c.box_outline(33, y0 + 2, 46, y1, ced[5])
            c.vline(39, y0 + 2, y1, dw[0])
            c.vline(40, y0 + 2, y1, red[1])
            # Upper lattice transom + lower brass studs & ring knockers
            for lx in range(35, 46, 2):
                c.vline(lx, y0 + 3, y0 + 7, ced[4])
            for sy in (y0 + 9, y0 + 12, y0 + 15):
                if sy < y1:
                    for sx in (35, 37, 42, 44):
                        c.px(sx, sy, yel[4])
            c.px(38, y0 + 11, yel[5])
            c.px(41, y0 + 11, yel[5])
        else:
            # Upper story intricately latticed timber windows showing golden scroll shelves inside!
            win_x0, win_x1 = ix0 + 3, ix1 - 3
            c.rect(win_x0, y0 + 2, win_x1, y1 - 2, dw[0])
            c.box_outline(win_x0, y0 + 2, win_x1, y1 - 2, ced[4])
            # Scroll shelves gleaming behind lattice
            for sy in range(y0 + 4, y1 - 3, 3):
                for sx in range(win_x0 + 2, win_x1 - 1, 3):
                    c.px(sx, sy, yel[4] if (sx + sy) % 2 == 0 else cr[5])
            # Fine diamond/vertical timber lattice bars
            for lx in range(win_x0 + 2, win_x1, 2):
                c.vline(lx, y0 + 3, y1 - 3, ced[4] if lx < 40 else ced[3])
            c.hline(win_x0 + 1, win_x1 - 1, (y0 + y1) // 2, ced[5])

        # Vermilion octagonal corner pillars
        for px in (wx0, ix0, ix1 - 1, wx1 - 1):
            c.vline(px, y0, y1, red[3] if px < 40 else red[2])
            c.vline(px + 1, y0, y1, red[4] if px < 40 else red[1])

        if has_balcony:
            c.hline(wx0 - 2, wx1 + 2, y1 - 2, ced[6])
            for bx in range(wx0 - 1, wx1 + 2, 3):
                c.vline(bx, y1 - 1, y1, ced[4])
            c.hline(wx0 - 2, wx1 + 2, y1 + 1, wd[2])

    # --------------------------------------------------------------------------
    # Build 1F -> 2F -> 3F Bottom-to-Top for Clean Overhang Layering
    # --------------------------------------------------------------------------
    # 1F Octagonal Hall (y=94..112, x=14..65)
    draw_oct_story_walls(14, 26, 53, 65, 94, 112, has_balcony=False, is_1f=True)

    # 1F Tiered Octagonal Roof + Brass Wind-Bells (y=79..95, x=3..76)
    _draw_dougong_band(c, 13, 66, 94, jade_gold=False)
    _draw_poly_faceted_roof(
        c,
        tx0=16, tx1=63, y_top=79,
        ex0=3, ix0=21, ix1=58, ex1=76,
        y_eave=93, side_step=5,
        style="pagoda", wind_bells=True,
    )

    # 2F Octagonal Scripture Gallery (y=63..79, x=17..62)
    draw_oct_story_walls(17, 28, 51, 62, 63, 79, has_balcony=True, is_1f=False)

    # 2F Tiered Octagonal Roof + Brass Wind-Bells (y=47..63, x=7..72)
    _draw_dougong_band(c, 16, 63, 62, jade_gold=False)
    _draw_poly_faceted_roof(
        c,
        tx0=20, tx1=59, y_top=47,
        ex0=7, ix0=24, ix1=55, ex1=72,
        y_eave=61, side_step=5,
        style="pagoda", wind_bells=True,
    )

    # 3F Top Octagonal Vault Story (y=32..47, x=21..58)
    draw_oct_story_walls(21, 30, 49, 58, 32, 47, has_balcony=True, is_1f=False)
    # Golden-framed Plaque under 3F eave (장경각 현판, ornamental seal emblem, zero text!)
    c.rect(34, 32, 45, 37, kuro[0])
    c.box_outline(35, 33, 44, 36, yel[4])
    c.rect(36, 34, 43, 35, navy[0])
    c.px(37, 34, yel[5])
    c.px(39, 35, yel[4])
    c.px(40, 34, yel[5])
    c.px(42, 35, yel[4])

    # 3F Top Octagonal Pyramidal Roof + Brass Wind-Bells (y=13..32, x=11..68)
    _draw_dougong_band(c, 20, 59, 31, jade_gold=False)
    _draw_poly_faceted_roof(
        c,
        tx0=36, tx1=43, y_top=13,
        ex0=11, ix0=27, ix1=52, ex1=68,
        y_eave=30, side_step=5,
        style="pagoda", wind_bells=True,
    )

    # Tall Golden-Bronze Pagoda Spire Finial (찰주 / 보주, x=36..43, y=2..13)
    c.vline(39, 2, 12, yel[5])
    c.vline(40, 2, 12, yel[3])
    c.px(39, 2, wh[6])
    for ry in (5, 7, 9):
        c.hline(37, 42, ry, yel[4])
        c.px(37, ry, yel[5])
        c.px(42, ry, ora[3])
    c.hline(36, 43, 11, ora[4])
    c.hline(35, 44, 12, yel[3])

    # Central Carved Stone Steps at dx=2 (x=32..47 -> x=31..48, y=113..125)
    for si in range(4):
        sy = 113 + si * 3
        c.hline(32, 47, sy, wh[6])
        c.hline(32, 47, sy + 1, ib[5])
        c.hline(31, 48, sy + 2, ib[2] if si < 3 else kuro[1])
        c.vline(31, sy - 1, sy + 1, wh[5])
        c.vline(48, sy - 1, sy + 1, ib[4])
    c.rect(30, 121, 32, 125, wh[5])
    c.rect(47, 121, 49, 125, ib[4])
    c.hline(30, 49, 125, kuro[1])

    return c


# ==============================================================================
# 5. mu-ogv2-bld-biaoju-gate.png (96x80, 6x5 tiles)
# ==============================================================================
def build_biaoju_gate() -> Canvas:
    c = Canvas(96, 80)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    wh = R["white"]
    cw = R["coolwhite"]
    st_r = R["stone"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    ora = R["orange"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    navy = R["navy"]
    steel = R["steel"]
    fl = R["flagstone"]
    pav = R["pavement"]

    # Ground shadow across compound walls, stone lions, banner mast & dx=2..3 threshold
    c.rect(3, 68, 92, 74, pav[1])
    c.rect(5, 69, 90, 73, pav[0])
    c.rect(31, 73, 64, 78, pav[1])

    # --------------------------------------------------------------------------
    # Flanking Fortified Compound Walls (담장, left x=2..21, right x=74..92, y=38..69)
    # --------------------------------------------------------------------------
    for wx0, wx1 in ((2, 21), (74, 91)):
        # Tiled wall coping (기와 담장 지붕, y=38..43)
        c.hline(wx0, wx1, 38, kuro[0])
        for x in range(wx0, wx1 + 1):
            c.px(x, 39, ib[5] if x % 3 == 0 else kaw[3])
            c.px(x, 40, kaw[2] if x % 3 != 0 else kuro[3])
            c.px(x, 41, ib[6] if x % 3 == 0 else kuro[2])
        c.hline(wx0, wx1, 42, kuro[0])
        # White plaster upper frieze + grey fortress brick wall + stone plinth
        c.rect(wx0 + 1, 43, wx1 - 1, 61, wh[4] if wx0 < 48 else cw[3])
        c.hline(wx0 + 1, wx1 - 1, 43, cw[2])
        # Decorative grey-brick border & diamond lattice vent
        c.rect(wx0 + 1, 61, wx1 - 1, 69, ib[3] if wx0 < 48 else ib[2])
        for y in range(62, 69, 2):
            c.hline(wx0 + 1, wx1 - 1, y, ib[2] if wx0 < 48 else kuro[2])
        c.hline(wx0, wx1, 69, kuro[0])
        vx = (wx0 + wx1) // 2
        c.disc(vx, 51, 3, ib[3])
        c.px(vx, 50, dw[1])
        c.px(vx - 1, 51, dw[1])
        c.px(vx + 1, 51, dw[1])
        c.px(vx, 52, dw[1])

    # --------------------------------------------------------------------------
    # Central Gatehouse Masonry & Heavy Studded Crimson Double Doors (dx=2..3: x=32..63)
    # --------------------------------------------------------------------------
    # Gatehouse wall body (x=19..76, y=37..71)
    c.rect(19, 37, 76, 71, ib[3])
    for y in range(39, 71):
        for x in range(20, 76):
            seam = (x + (y // 3) * 5) % 8 == 0 or (y % 3 == 0)
            c.px(x, y, ib[2] if seam else (ib[4] if x < 48 else ib[3]))
    # Vermilion gatehouse corner pilasters
    _draw_vermilion_column(c, 20, 38, 70, width=3)
    _draw_vermilion_column(c, 73, 38, 70, width=3)
    _draw_vermilion_column(c, 31, 38, 70, width=3)
    _draw_vermilion_column(c, 62, 38, 70, width=3)

    # Stone architrave frame around double doors (x=34..61, y=44..71)
    c.rect(34, 44, 61, 71, ib[5])
    c.box_outline(34, 44, 61, 71, kuro[1])

    # Heavy Studded Crimson Double Doors squarely inside dx=2..3 (x=36..59, y=46..70)
    c.rect(36, 46, 59, 70, red[2])
    # Left leaf (x=36..47) slightly brighter, right leaf (x=48..59) deeper crimson
    c.rect(36, 46, 47, 70, red[3])
    c.rect(48, 46, 59, 70, red[2])
    c.vline(36, 46, 70, red[4])
    c.vline(47, 46, 70, dw[0])
    c.vline(48, 46, 70, red[0])
    c.vline(59, 46, 70, aka[1])
    c.hline(36, 59, 46, aka[5])
    # 4 rows of gleaming golden door studs (문못) on both crimson leaves!
    for sy in (49, 53, 63, 67):
        for sx in (38, 41, 44, 51, 54, 57):
            c.px(sx, sy, yel[5] if sx < 48 else yel[4])
    # Twin golden beast-head door knockers (포수 문고리, y=56..60)
    for kx in (44, 51):
        c.rect(kx - 1, 56, kx + 1, 58, yel[4])
        c.px(kx, 56, yel[5])
        c.box_outline(kx - 1, 58, kx + 1, 60, yel[3])
        c.px(kx, 59, red[1])

    # Threshold sill & wide stone steps across dx=2..3 (x=32..63, y=71..76)
    c.hline(34, 61, 70, wh[4])
    for si, sy in enumerate((71, 74)):
        c.hline(33 - si, 62 + si, sy, fl[5])
        c.hline(33 - si, 62 + si, sy + 1, fl[3])
        c.hline(33 - si, 62 + si, sy + 2, kuro[1])

    # Hanging Red Escort Lanterns flanking the portal
    _draw_red_lantern(c, 26, 39, large=True)
    _draw_red_lantern(c, 69, 39, large=True)

    # --------------------------------------------------------------------------
    # Tiled Gatehouse Roof + Golden Biaoju Plaque (x=10..85, y=8..38)
    # --------------------------------------------------------------------------
    _draw_dougong_band(c, 18, 77, 36, jade_gold=False)
    _draw_wuxia_sweeping_roof(
        c,
        rx0=22, rx1=73, y_ridge=14,
        ex0=10, ex1=85, y_eave=34,
        style="charcoal", lift_max=4, wing_w=13,
        draw_ridge=True, gold_trim=False,
    )
    # Central Black-Lacquer & Gold Biaoju Plaque (표국 현판, x=38..57, y=35..43)
    c.rect(38, 35, 57, 43, kuro[0])
    c.box_outline(39, 36, 56, 42, yel[4])
    c.rect(40, 37, 55, 41, navy[0])
    # Crossed golden halberd/dart & shield emblem (zero text!)
    c.line(43, 40, 52, 38, yel[4])
    c.line(43, 38, 52, 40, yel[3])
    c.rect(46, 38, 49, 40, yel[5])
    c.px(47, 39, red[4])

    # --------------------------------------------------------------------------
    # Pair of Carved Grey-Stone Guardian Lions (석사자, left x=21..30, right x=65..74)
    # --------------------------------------------------------------------------
    def draw_stone_lion(lx: int, facing_right: bool) -> None:
        # Carved stone pedestal (lx..lx+9, y=67..75)
        c.rect(lx, 67, lx + 9, 75, ib[4])
        c.box_outline(lx, 67, lx + 9, 75, kuro[1])
        c.hline(lx + 1, lx + 8, 67, wh[5])
        c.rect(lx + 2, 70, lx + 7, 73, st_r[3])
        # Seated sculpted guardian lion body & curly mane (y=53..66)
        c.rect(lx + 2, 59, lx + 7, 66, ib[4])
        c.vline(lx + 1, 61, 66, kuro[1])
        c.vline(lx + 8, 61, 66, kuro[1])
        # Broad lion head & curly mane (y=53..59)
        c.rect(lx + 1, 54, lx + 8, 59, ib[5])
        c.hline(lx + 2, lx + 7, 53, wh[5])
        c.vline(lx + 1, 54, 59, ib[6] if facing_right else ib[3])
        c.vline(lx + 8, 54, 59, ib[2])
        #Mane curls, fierce eyes, open snout & red neck ribbon with brass bell
        c.px(lx + 3, 55, kuro[0])
        c.px(lx + 6, 55, kuro[0])
        c.hline(lx + 3, lx + 6, 57, st_r[5])
        c.hline(lx + 3, lx + 6, 58, kuro[1])  # open guardian mouth
        c.hline(lx + 2, lx + 7, 60, red[3])   # red collar ribbon
        c.px(lx + 4 if facing_right else lx + 5, 60, yel[4])  # brass chest bell
        # Muscular chest & front paws + carved stone brocade ball under inner paw!
        c.vline(lx + 3, 61, 66, ib[6])
        c.vline(lx + 6, 61, 66, ib[5])
        ball_x = lx + 7 if facing_right else lx + 2
        c.disc(ball_x, 65, 1, wh[5])
        c.px(ball_x, 66, st_r[2])

    draw_stone_lion(21, facing_right=True)
    draw_stone_lion(65, facing_right=False)

    # --------------------------------------------------------------------------
    # Tall Timber Banner Mast Flying a Golden-Bordered Escort Pennant (x=77..94, y=2..74)
    # --------------------------------------------------------------------------
    # Twin stone-and-timber clamp buttresses (협주, x=77..83, y=56..74)
    c.rect(77, 57, 78, 74, wd[2])
    c.rect(82, 57, 83, 74, wd[1])
    c.hline(77, 83, 60, steel[3])
    c.hline(77, 83, 67, steel[3])
    c.rect(76, 72, 84, 75, ib[4])
    c.hline(76, 84, 75, kuro[1])

    # Tall heavy dark-timber mast rising to y=5 (x=79..81)
    for y in range(6, 73):
        band = (y % 11 == 0)
        c.px(79, y, steel[4] if band else ced[5])
        c.px(80, y, steel[3] if band else wd[4])
        c.px(81, y, kuro[1] if band else wd[1])
    # Gleaming golden spearhead finial & red horsehair tassel at y=2..8
    c.px(80, 2, wh[6])
    c.vline(80, 3, 5, yel[5])
    c.hline(79, 81, 5, yel[4])
    c.hline(78, 82, 7, red[4])
    c.px(78, 8, red[3])
    c.px(82, 8, red[3])

    # Crossbar & Golden-Bordered Escort Pennant (표기, x=82..94, y=9..33)
    c.hline(80, 94, 9, ced[5])
    for y in range(10, 34):
        wave = 1 if 17 <= y <= 25 else 0
        px0 = 82
        px1 = min(94, 93 + wave)
        # Serrated flame/swallowtail golden border on flying right edge
        if y % 3 == 1:
            px1 = min(95, px1 + 1)
        for x in range(px0, px1 + 1):
            if y >= 30 and (x - px0) > (33 - y) * 3:
                continue
            is_gold_border = (
                x == px0 or x >= px1 - 1 or y in (10, 11) or y >= 31
            )
            if is_gold_border:
                c.px(x, y, yel[5] if (x + y) % 2 == 0 else yel[3])
            else:
                c.px(x, y, navy[1] if x < 89 else navy[0])

    # Central Golden Escort Shield & Dart Emblem on pennant (zero text!)
    c.box_outline(85, 16, 89, 23, yel[4])
    c.rect(86, 17, 88, 22, red[3])
    c.vline(87, 15, 24, yel[5])
    c.hline(85, 89, 19, yel[5])

    return c


# ==============================================================================
# 6. mu-ogv2-bld-elixir-hall.png (80x96, 5x6 tiles)
# ==============================================================================
def build_elixir_hall() -> Canvas:
    c = Canvas(80, 96)
    kuro = R["kuro"]
    ib = R["ibushi"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    teal = R["teal"]
    mid = R["midori"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    cha = R["cha"]
    st = R["straw"]
    fol = R["foliage"]
    moss = R["moss"]
    pink = R["pink"]
    pav = R["pavement"]

    # Ground shadow around foundation, stone steps (dx=2), mortar & herb drying racks
    c.rect(6, 81, 76, 88, pav[1])
    c.rect(8, 82, 74, 87, pav[0])
    c.rect(29, 87, 50, 92, pav[1])
    c.rect(52, 87, 76, 93, pav[1])

    # Stone foundation base (x=7..72, y=77..84)
    c.rect(7, 77, 72, 84, kuro[1])
    for y in range(78, 84):
        for x in range(8, 72):
            c.px(x, y, ib[4] if (x + y * 3) % 8 != 0 else ib[2])
    c.hline(8, 71, 77, ib[5])

    # --------------------------------------------------------------------------
    # 1F Alchemy Hall Wall, Moon-Window (월문), Doors (dx=2) & Apothecary Bay
    # --------------------------------------------------------------------------
    c.rect(9, 46, 70, 77, cr[5])
    for y in range(47, 77):
        for x in range(10, 70):
            c.px(x, y, cr[5] if x < 42 else cr[4])
    # Grey-brick lower dado wainscot (y=71..76)
    c.rect(10, 71, 69, 76, ib[3])
    c.hline(10, 69, 71, ib[5])

    # Left Bay (x=11..28): Round Carved Cedar Moon-Window (월문 lattice, center (19, 60), r=6)
    c.disc(19, 60, 7, wd[1])
    c.disc(19, 60, 6, ced[4])
    c.disc(19, 60, 5, dw[0])
    # Warm amber pill-furnace sheen + delicate geometric moon-window lattice inside!
    c.disc(19, 61, 2, ora[2])
    for lx in (16, 19, 22):
        for ly in range(55, 66):
            if (lx - 19) ** 2 + (ly - 60) ** 2 <= 25:
                c.px(lx, ly, ced[5])
    for ly in (57, 60, 63):
        for lx in range(14, 25):
            if (lx - 19) ** 2 + (ly - 60) ** 2 <= 25:
                c.px(lx, ly, ced[4])
    c.px(16, 56, ced[6])  # top-left rim highlight

    # Right Bay Wall (x=51..68): Open Apothecary Window showing Medicine Drawer Chest (약장)
    c.rect(52, 53, 67, 68, dw[1])
    c.box_outline(52, 53, 67, 68, ced[4])
    for dy in range(55, 67, 3):
        for dx_i in range(54, 66, 3):
            c.rect(dx_i, dy, dx_i + 1, dy + 1, wd[4])
            c.px(dx_i, dy, yel[4])  # tiny brass drawer pull
    # Hanging dried herb bundles under right eave (x=53..66, y=47..52)
    for hx in (54, 58, 62, 66):
        c.px(hx, 47, st[4])
        c.vline(hx, 48, 51, moss[3] if hx % 4 == 2 else st[3])
        c.px(hx - 1, 50, red[4] if hx == 58 else fol[4])

    # Central Wooden Alchemy Doors at dx=2 (x=32..47 -> x=33..46, y=51..77)
    c.rect(32, 50, 47, 77, wd[1])
    c.rect(33, 51, 39, 76, ced[3])
    c.rect(40, 51, 46, 76, wd[4])
    c.vline(39, 51, 76, dw[0])
    # Warm furnace glow behind upper door lattice (y=52..62)
    for sx0, sx1 in ((34, 38), (41, 45)):
        c.rect(sx0, 53, sx1, 62, ora[2])
        c.rect(sx0 + 1, 55, sx1 - 1, 60, ora[4])
        for lx in range(sx0, sx1 + 1, 2):
            c.vline(lx, 53, 62, ced[5])
        c.hline(sx0, sx1, 57, ced[4])
    # Brass gourd ring handles on doors
    c.px(38, 66, yel[5])
    c.px(41, 66, yel[4])
    # Small bronze gourd plaque above door (x=35..44, y=46..50, zero text!)
    c.rect(35, 46, 44, 50, dw[0])
    c.box_outline(35, 46, 44, 50, yel[3])
    c.px(39, 47, yel[5])
    c.hline(38, 41, 48, ora[4])
    c.hline(39, 40, 49, yel[4])

    # Timber Columns framing bays
    for cx_col in (9, 29, 48, 68):
        for y in range(46, 77):
            c.px(cx_col, y, wd[1])
            c.px(cx_col + 1, y, ced[4])
            c.px(cx_col + 2, y, wd[2])

    # Central Stone Steps at dx=2 (x=32..47 -> x=31..48, y=78..89)
    for si, sy in enumerate((78, 81, 84, 87)):
        c.hline(32, 47, sy, wh[5])
        c.hline(32, 47, sy + 1, ib[4])
        c.hline(31, 48, sy + 2, ib[2] if si < 3 else kuro[1])
        c.vline(31, sy - 1, sy + 1, ib[6])
        c.vline(48, sy - 1, sy + 1, ib[3])

    # Left Forecourt: Stone Herb Mortar & Pestle + Celadon Herb Jar (x=11..25, y=78..88)
    c.disc(16, 84, 4, ib[4])
    c.disc(16, 83, 3, ib[2])
    c.px(15, 83, fol[4])
    c.px(16, 83, moss[4])
    c.line(17, 83, 20, 79, st[5])   # wooden pestle
    # Small glazed celadon elixir jar beside mortar
    c.disc(24, 84, 2, teal[3])
    c.px(23, 83, teal[5])
    c.hline(23, 25, 81, red[3])

    # Right Forecourt: Two-Tier Bamboo Herb Drying Rack (약초 건조대, x=51..75, y=68..91)
    # Angled bamboo A-frame legs
    c.vline(52, 68, 89, wd[2])
    c.vline(53, 69, 90, ced[5])
    c.vline(73, 68, 89, wd[2])
    c.vline(74, 69, 90, ced[4])
    # Upper & lower tilted woven bamboo trays (채반) filled with colorful medicinal herbs!
    for ty, herb_mode in ((70, 0), (80, 1)):
        c.rect(52, ty, 74, ty + 6, wd[2])
        c.box_outline(52, ty, 74, ty + 6, ced[5])
        c.rect(53, ty + 1, 73, ty + 5, st[4])
        # 3 woven round herb baskets on each rack tier
        for bi, bx in enumerate((57, 63, 69)):
            c.disc(bx, ty + 3, 2, st[2])
            if (herb_mode + bi) % 3 == 0:
                # Green medicinal leaves (쑥/영지)
                c.px(bx - 1, ty + 2, fol[5])
                c.px(bx, ty + 3, fol[4])
                c.px(bx + 1, ty + 3, moss[3])
            elif (herb_mode + bi) % 3 == 1:
                # Crimson goji / cinnabar berries (구기자/주사)
                c.px(bx - 1, ty + 2, red[4])
                c.px(bx, ty + 3, red[3])
                c.px(bx + 1, ty + 2, ora[4])
            else:
                # Golden chrysanthemum & purple spirit-root (감국/자초)
                c.px(bx - 1, ty + 2, yel[5])
                c.px(bx, ty + 3, yel[4])
                c.px(bx + 1, ty + 3, pink[3])

    # --------------------------------------------------------------------------
    # 3/4 Dark-Teal Tiled Roof + Gleaming Bronze Gourd Finial & Incense Smoke
    # --------------------------------------------------------------------------
    _draw_dougong_band(c, 9, 70, 44, jade_gold=False)
    _draw_wuxia_sweeping_roof(
        c,
        rx0=17, rx1=62, y_ridge=18,
        ex0=3, ex1=76, y_eave=42,
        style="teal", lift_max=4, wing_w=13,
        draw_ridge=True, gold_trim=False,
    )

    # Gleaming Double-Bulb Bronze Alchemy Gourd Finial at Ridge Center (x=36..43, y=6..16)
    c.hline(36, 43, 15, cha[3])     # lotus base on ridge
    c.disc(39, 13, 3, cha[4])       # lower bronze gourd bulb
    c.disc(39, 13, 2, yel[3])
    c.px(38, 12, yel[5])            # bright bronze gleam
    c.hline(37, 41, 10, red[3])     # crimson talisman cord around gourd waist
    c.disc(39, 8, 2, cha[5])        # upper bronze gourd bulb
    c.px(39, 8, yel[5])
    c.px(39, 5, yel[5])             # gourd tip spire
    c.px(39, 6, yel[4])

    # Small Bronze Pill-Furnace Roof Vent & Graceful Curling Wisp of Incense Smoke (binary alpha!)
    c.rect(53, 14, 56, 19, cha[2])
    c.hline(52, 57, 13, yel[3])
    c.hline(53, 56, 14, cha[5])
    # Delicate curling celadon-white elixir smoke puffs rising y=1..12 (100% opaque palette pixels)
    smoke_pts = [
        (54, 11, cw[3]), (55, 11, wh[5]),
        (55, 10, wh[6]), (56, 9, cw[4]),
        (55, 8, wh[5]),  (54, 7, wh[6]), (53, 7, cw[3]),
        (54, 6, cw[4]),  (55, 5, wh[6]), (56, 4, cw[4]),
        (55, 3, cw[3]),  (54, 2, wh[5]), (55, 1, cw[4]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("mu-ogv2-bld-sect-main-hall.png", build_sect_main_hall),
        ("mu-ogv2-bld-inn-keshe.png", build_inn_keshe),
        ("mu-ogv2-bld-pavilion-sword.png", build_pavilion_sword),
        ("mu-ogv2-bld-scripture-tower.png", build_scripture_tower),
        ("mu-ogv2-bld-biaoju-gate.png", build_biaoju_gate),
        ("mu-ogv2-bld-elixir-hall.png", build_elixir_hall),
    ]

    all_ok = True
    for filename, fn in builders:
        canvas = fn()
        out_path = OUT_DIR / filename
        canvas.to_image().save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{filename:34s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
