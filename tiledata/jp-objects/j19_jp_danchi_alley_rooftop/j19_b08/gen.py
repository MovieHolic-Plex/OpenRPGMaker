#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J19 batch j19_b08 (10 sprites).

Suburban Japanese House Yard, Carport, Engawa & Sheds (`j19_jp_danchi_alley_rooftop`).
Palette-locked 100% to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`, `av=0`, `#000000=0px`).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps() -> tuple[dict[str, list[Color]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[Color] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()


class Canvas:
    """Exact integer-grid RGBA pixel canvas with zero anti-aliasing."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            v = self.buf[y, x]
            return (int(v[0]), int(v[1]), int(v[2]), int(v[3]))
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        if xa <= xb:
            self.buf[y, xa : xb + 1] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if ya <= yb:
            self.buf[ya : yb + 1, x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: Color, border: Color) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.frame(x0, y0, x1, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: Color | None = None) -> None:
        """Draw rounded ground contact shadow only onto currently transparent pixels."""
        sc = c or R["asphalt"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = sc

    def save(self, out_path: Path) -> Image.Image:
        # Strict self-verification before writing
        alpha = self.buf[:, :, 3]
        assert np.all((alpha == 0) | (alpha == 255)), f"Alpha violation in {out_path.name}"
        opaque_ys, opaque_xs = np.where(alpha == 255)
        for y, x in zip(opaque_ys.tolist(), opaque_xs.tolist()):
            rgb = (int(self.buf[y, x, 0]), int(self.buf[y, x, 1]), int(self.buf[y, x, 2]))
            assert rgb != (0, 0, 0), f"Pure black at ({x},{y}) in {out_path.name}"
            assert rgb in ALLOWED_RGB, f"Off-palette RGB {rgb} at ({x},{y}) in {out_path.name}"
        im = Image.fromarray(self.buf, mode="RGBA")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_path)
        return im


# ---------------------------------------------------------------------------
# 1. jp-j19-yard-steel-shd (4x3 = 64x48, Class A)
#    Iconic Japanese suburban corrugated-steel garden storage shed (Inaba monooki)
# ---------------------------------------------------------------------------
def gen_yard_steel_shd() -> Canvas:
    cv = Canvas(4, 3)
    kw = R["kawara"]
    tl = R["tile"]
    cw = R["coolwhite"]
    cn = R["concrete"]
    st = R["steel"]
    pv = R["pavement"]
    bl = R["blue"]

    # Ground drop shadow (bottom-right offset, top-left light)
    cv.shadow_under(5, 43, 61, 46, R["asphalt"][1])
    cv.shadow_under(57, 17, 60, 44, R["asphalt"][1])

    # Dark air gap beneath raised shed floor sill
    cv.rect(8, 42, 55, 44, R["asphalt"][0])

    # Three precast concrete foundation blocks (kiso block)
    for bx in (6, 28, 49):
        cv.box(bx, 42, bx + 8, 45, pv[3], pv[0])
        cv.hline(bx + 1, bx + 7, 42, cn[5])
        cv.hline(bx + 1, bx + 7, 43, cn[4])
        cv.px(bx + 2, 44, pv[1])
        cv.px(bx + 6, 44, pv[1])

    # Main shed body (vertical sides x=6..57, y=14..42, zero trapezoid)
    cv.box(6, 14, 57, 42, cn[5], st[1])

    # Fixed corrugated side wall panels (left x=7..12, right x=51..56)
    cv.rect(7, 15, 12, 40, cn[5])
    cv.rect(51, 15, 56, 40, cn[4])
    for sy in range(19, 40, 5):
        cv.hline(7, 12, sy, cn[3])
        cv.hline(7, 12, sy + 1, cn[6])
        cv.hline(51, 56, sy, cn[2])
        cv.hline(51, 56, sy + 1, cn[5])
    # Right outer wall shade column
    cv.vline(56, 15, 40, cn[3])

    # Center dual sliding door bay (x=13..50, y=15..40)
    cv.vline(12, 15, 40, st[2])
    cv.vline(51, 15, 40, st[1])
    # Top sliding door rail housing
    cv.rect(13, 15, 50, 17, st[3])
    cv.hline(13, 50, 17, st[1])

    # Left sliding door leaf (x=13..31, recessed 1px behind right leaf)
    cv.rect(13, 18, 31, 40, cw[3])
    cv.vline(13, 18, 40, cw[4])
    for rx in (16, 19, 22, 25, 28):
        cv.vline(rx, 22, 39, cw[2])
        cv.vline(rx + 1, 22, 39, cw[5])
    # Top vent louvers on left door
    for vy in (19, 20):
        cv.hline(16, 21, vy, st[2])
        cv.hline(23, 28, vy, st[2])

    # Right sliding door leaf (x=32..50, overlapping front leaf)
    cv.rect(32, 18, 50, 40, cw[4])
    cv.vline(31, 18, 40, cw[0])  # overlap drop shadow on left door
    cv.vline(32, 18, 40, cw[5])  # front leaf leading edge highlight
    for rx in (35, 38, 41, 44, 47):
        cv.vline(rx, 22, 39, cw[2])
        cv.vline(rx + 1, 22, 39, cw[5])
    for vy in (19, 20):
        cv.hline(35, 40, vy, st[2])
        cv.hline(42, 47, vy, st[2])

    # Recessed vertical latch handles + locks on both sliding doors
    for hx in (28, 33):
        cv.box(hx, 26, hx + 2, 33, st[1], st[2])
        cv.vline(hx + 1, 27, 31, st[5])
        cv.px(hx + 1, 32, R["yellow"][4])

    # Bottom brushed-aluminum threshold track (y=40..42)
    cv.hline(7, 56, 40, st[2])
    cv.hline(6, 57, 41, st[5])
    cv.hline(6, 57, 42, st[1])

    # Under-eave cast shadow across upper wall (y=15..16)
    cv.hline(7, 12, 15, cn[2])
    cv.hline(7, 12, 16, cn[3])
    cv.hline(13, 50, 15, st[1])
    cv.hline(51, 56, 15, cn[1])
    cv.hline(51, 56, 16, cn[2])

    # Overhanging corrugated steel roof (x=3..60, y=2..14 -> 9px deep visible 3/4 top!)
    cv.box(3, 2, 60, 14, kw[4], kw[0])
    # Top-left lit roof gradient on visible 3/4 top deck (y=3..11)
    cv.rect(4, 3, 59, 5, kw[5])
    cv.rect(4, 6, 59, 9, kw[4])
    cv.rect(4, 10, 59, 11, kw[3])
    # Rear ridge cap strip
    cv.hline(4, 59, 3, kw[6])
    # Corrugated standing-seam ribs running front-to-back across 3/4 roof plane
    for rx in range(7, 58, 5):
        cv.vline(rx, 3, 11, kw[6])
        cv.vline(rx + 1, 3, 11, kw[2])
    # Front roof trim fascia & stylish Inaba slate-blue accent band (y=12..14)
    cv.hline(4, 59, 12, kw[7])
    cv.hline(4, 59, 13, tl[3])
    cv.hline(4, 30, 13, tl[4])
    cv.hline(3, 60, 14, kw[0])
    # Iconic blue-and-white manufacturer badge plate on top-right roof fascia
    cv.rect(51, 12, 57, 13, bl[3])
    cv.px(52, 12, R["white"][6])
    cv.px(54, 12, R["white"][6])
    cv.px(56, 12, R["white"][5])

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j19-yard-bike-cvr (3x2 = 48x32, Class A)
#    Suburban bicycle parked under translucent carport canopy, draped in silver cover
# ---------------------------------------------------------------------------
def gen_yard_bike_cvr() -> Canvas:
    cv = Canvas(3, 2)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    kr = R["kuro"]
    nv = R["navy"]
    pv = R["pavement"]

    # Concrete parking pad strip & ground contact shadow
    cv.shadow_under(4, 27, 44, 30, R["asphalt"][1])
    cv.rect(6, 27, 42, 29, pv[2])
    cv.hline(6, 42, 27, pv[4])
    cv.hline(9, 39, 28, R["asphalt"][1])

    # Back aluminum carport support posts (x=5..6, x=41..42, y=10..28)
    for px0 in (5, 41):
        cv.vline(px0, 10, 27, st[4])
        cv.vline(px0 + 1, 10, 27, st[2])
        cv.vline(px0 - 1 if px0 == 5 else px0 + 2, 10, 27, st[0])
        # Base plate
        cv.rect(px0 - 1, 27, px0 + 2, 28, st[3])
    # Diagonal corner knee braces
    cv.line(7, 13, 10, 10, st[2])
    cv.line(40, 13, 37, 10, st[2])

    # Front & rear bicycle wheels peeking out beneath silver cover (y=21..28)
    for wcx in (14, 34):
        cv.ellipse(wcx, 24.5, 4.4, 4.2, kr[1])
        cv.ellipse(wcx, 24.5, 3.3, 3.1, kr[2])
        cv.ellipse(wcx, 24.5, 2.3, 2.2, st[4])
        cv.ellipse(wcx, 24.5, 1.3, 1.3, pv[1])
        cv.px(wcx, 25, st[5])
        cv.px(wcx - 2, 25, st[5])
        cv.px(wcx + 2, 25, st[3])
    # Rear kickstand
    cv.line(30, 25, 28, 29, st[2])
    cv.px(29, 27, st[4])

    # Silver waterproof tarpaulin bicycle cover (x=8..39, y=11..25)
    # Distinct mamachari silhouette: left basket + handlebars, center dip, saddle hump, rear rack
    top_profile = {}
    for x in range(8, 40):
        if x <= 10:
            top_profile[x] = 14  # front basket nose
        elif x <= 14:
            top_profile[x] = 13  # front basket top
        elif x <= 17:
            top_profile[x] = 11  # handlebar crown
        elif x <= 23:
            top_profile[x] = 15  # step-through frame dip
        elif x <= 29:
            top_profile[x] = 12  # saddle hump
        elif x <= 37:
            top_profile[x] = 14  # rear carrier basket
        else:
            top_profile[x] = 16  # rear fender drape

    bot_profile = {}
    for x in range(8, 40):
        if 11 <= x <= 17:
            bot_profile[x] = 24
        elif 18 <= x <= 29:
            bot_profile[x] = 25
        else:
            bot_profile[x] = 24

    # Fill silver fabric body
    cover_mask = np.zeros((cv.h, cv.w), dtype=bool)
    for x in range(8, 40):
        yt, yb = top_profile[x], bot_profile[x]
        for y in range(yt, yb + 1):
            cover_mask[y, x] = True
            if y <= yt + 3:
                # 3/4 top plane of draped cover catching skylight
                cv.px(x, y, wh[5] if x < 30 else cw[4])
            elif y <= yt + 5:
                cv.px(x, y, cw[4] if x < 28 else cw[3])
            else:
                cv.px(x, y, cw[3] if x < 31 else cw[2])

    # Seal entire silver cover silhouette with crisp dark material contour (cw[0] / st[1])
    for y in range(10, 27):
        for x in range(8, 40):
            if not cover_mask[y, x]:
                continue
            is_border = (
                x == 8 or x == 39
                or not cover_mask[y - 1, x]
                or not cover_mask[y + 1, x]
                or not cover_mask[y, x - 1]
                or not cover_mask[y, x + 1]
            )
            if is_border:
                cv.px(x, y, st[1] if y >= 23 else cw[0])

    # 3/4 top plane highlights on basket, handlebars, saddle, rear rack
    cv.hline(10, 13, 14, wh[6])  # basket 3/4 top highlight
    cv.hline(16, 16, 12, wh[6])  # handlebar crown highlight
    cv.hline(15, 17, 13, wh[6])
    cv.hline(26, 28, 13, wh[6])  # saddle 3/4 top highlight
    cv.hline(31, 36, 15, cw[5])  # rear rack 3/4 top highlight

    # Natural diagonal cloth drape folds & creases
    cv.line(15, 14, 18, 23, cw[1])
    cv.line(16, 14, 19, 23, cw[4])
    cv.line(21, 17, 20, 24, cw[1])
    cv.line(26, 15, 24, 24, cw[1])
    cv.line(27, 15, 25, 24, cw[5])
    cv.line(32, 17, 34, 23, cw[1])
    cv.line(33, 17, 35, 23, cw[4])

    # Navy windproof cinch strap & buckle at center belly + orange reflective hem tab
    cv.rect(22, 20, 23, 25, nv[2])
    cv.px(22, 22, nv[4])
    cv.rect(9, 22, 10, 23, R["orange"][4])

    # Mini translucent polycarbonate carport canopy roof (x=2..45, y=1..10, 9px tall 3/4 top!)
    cv.box(2, 1, 45, 10, gl[3], st[0])
    # Outer anodized aluminum frame
    cv.hline(3, 44, 2, st[5])
    cv.vline(3, 2, 8, st[5])
    cv.vline(44, 2, 8, st[3])
    # 4 smoked sky-blue polycarbonate roof bays (y=3..8 -> 6px clear top panels + frame)
    bay_xs = [(4, 13), (15, 23), (25, 33), (35, 43)]
    for bx0, bx1 in bay_xs:
        cv.rect(bx0, 3, bx1, 4, gl[3])
        cv.rect(bx0, 5, bx1, 7, gl[4])
        cv.hline(bx0, bx1, 8, gl[5])
        # Diagonal sky specular gleam across each polycarbonate panel
        cv.line(bx0 + 1, 7, bx0 + 5, 3, gl[5])
        cv.line(bx0 + 2, 7, bx0 + 6, 3, gl[6])
        cv.line(bx0 + 5, 7, min(bx1, bx0 + 8), 4, gl[5])
    # Internal aluminum roof rafters
    for rx in (14, 24, 34):
        cv.vline(rx, 2, 8, st[4])
    # Front aluminum gutter fascia (y=9..10)
    cv.hline(3, 44, 9, st[5])
    cv.hline(3, 22, 9, st[6])
    cv.hline(2, 45, 10, st[1])

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j19-yard-engawa-wn (4x3 = 64x48, Class A)
#    Suburban sliding glass patio window (sashi) opening onto wooden engawa deck
# ---------------------------------------------------------------------------
def gen_yard_engawa_wn() -> Canvas:
    cv = Canvas(4, 3)
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    gl = R["glass"]
    kw = R["kawara"]
    sn = R["stone"]

    # Ground shadow under engawa & stepping stone
    cv.shadow_under(5, 43, 60, 46, R["asphalt"][1])

    # Stucco house exterior wall background (x=3..60, y=7..37)
    cv.box(3, 7, 60, 37, cr[4], cr[0])
    cv.rect(4, 8, 8, 35, cr[5])
    cv.rect(55, 8, 59, 35, cr[3])
    # Subtle stucco mortar grain
    for gx, gy in ((5, 14), (7, 22), (5, 29), (56, 13), (58, 20), (57, 28)):
        cv.px(gx, gy, cr[2])

    # Top metal/tile window awning (hisashi, x=2..61, y=1..8 -> 6px 3/4 sloped top!)
    cv.box(2, 1, 61, 7, kw[3], kw[0])
    cv.hline(3, 60, 2, kw[5])
    cv.rect(3, 3, 60, 4, kw[4])
    cv.rect(3, 5, 60, 5, kw[3])
    for rx in range(5, 59, 4):
        cv.vline(rx, 2, 5, kw[5])
        cv.vline(rx + 1, 2, 5, kw[2])
    cv.hline(3, 60, 6, kw[6])
    cv.hline(2, 61, 7, kw[0])
    # Under-eave cast shadow across stucco & top window frame
    cv.hline(4, 59, 8, cr[1])

    # Wide 2-panel aluminum-framed sliding patio window (x=9..54, y=9..33)
    cv.box(9, 9, 54, 33, st[2], dw[1])
    cv.frame(10, 10, 53, 32, st[4])

    # Left sliding glass leaf (x=11..31, y=11..31)
    cv.box(11, 11, 31, 31, gl[2], st[3])
    # Warm indoor lace curtain valance at top + tatami/wood warm glow at bottom
    cv.rect(12, 12, 30, 16, cr[4])
    for cx in range(13, 30, 3):
        cv.vline(cx, 12, 16, cr[6])
        cv.vline(cx + 1, 13, 16, cr[2])
    cv.rect(12, 17, 30, 27, gl[2])
    cv.rect(12, 28, 30, 30, wd[2])
    cv.hline(12, 30, 28, cd[3])
    # Crisp diagonal sky reflections on left glass pane
    cv.line(14, 26, 24, 16, gl[5])
    cv.line(15, 26, 25, 16, gl[6])
    cv.line(20, 28, 28, 20, gl[4])

    # Right sliding glass leaf + amido mesh screen (x=32..52, y=11..31)
    cv.box(32, 11, 52, 31, gl[1], st[3])
    # Warm interior curtain + floor behind screen
    cv.rect(33, 12, 51, 15, cr[3])
    cv.rect(33, 16, 51, 27, gl[2])
    cv.rect(33, 28, 51, 30, wd[1])
    # Fine amido mosquito-screen mesh texture + horizontal mid-rail bar
    for my in range(13, 30, 2):
        for mx in range(34 + (my % 2), 51, 2):
            cv.px(mx, my, R["teal"][2])
    cv.line(36, 26, 46, 16, gl[4])
    cv.line(37, 26, 47, 16, gl[5])
    cv.hline(33, 51, 21, st[4])
    cv.hline(33, 51, 22, st[1])

    # Center meeting stiles & crescent lock latch
    cv.vline(31, 11, 31, st[4])
    cv.vline(32, 11, 31, st[2])
    cv.px(31, 21, st[6])
    cv.px(31, 22, R["yellow"][4])

    # Dark air shadow beneath wooden engawa veranda
    cv.rect(8, 41, 55, 44, R["asphalt"][0])

    # Wooden Engawa / Nure-en veranda deck (x=5..58, y=32..44 -> 7px deep 3/4 top deck!)
    cv.box(5, 32, 58, 41, cd[4], cd[0])
    # 3 lengthwise cedar deck planks on visible 3/4 top plane (y=33..38)
    cv.hline(6, 57, 33, cd[5])
    cv.hline(6, 57, 34, cd[4])
    cv.hline(6, 57, 35, cd[2])  # plank gap 1
    cv.hline(6, 57, 36, cd[5])
    cv.hline(6, 57, 37, cd[2])  # plank gap 2
    cv.hline(6, 57, 38, cd[5])
    # Top-left warm sunlight highlight on left half of deck
    cv.hline(6, 36, 33, cd[6])
    cv.hline(6, 32, 36, cd[6])
    # Plank end-butt joints
    for jx in (18, 35, 46):
        cv.px(jx, 33, cd[2])
        cv.px(jx, 34, cd[2])
    for jx in (12, 27, 49):
        cv.px(jx, 36, cd[2])
    # Crisp 1px front edge bevel & shaded front apron skirt
    cv.hline(6, 57, 39, cd[6])
    cv.hline(42, 57, 39, cd[5])
    cv.hline(6, 57, 40, cd[2])
    cv.hline(5, 58, 41, cd[0])

    # 4 sturdy wooden engawa support legs on stone pads
    for lx in (7, 21, 40, 54):
        cv.rect(lx, 41, lx + 2, 44, cd[2])
        cv.vline(lx, 41, 44, cd[4])
        cv.vline(lx + 2, 41, 44, cd[0])
        cv.hline(lx, lx + 2, 45, sn[3])

    # Granite stepping stone (kutsunugi-ishi) in front center with empty garden sandals
    cv.box(24, 42, 39, 46, sn[4], sn[0])
    cv.rect(25, 43, 38, 44, sn[5])
    cv.hline(25, 38, 45, sn[3])
    # Neat pair of tiny unoccupied straw/red-strap garden zori sandals
    for sx in (28, 33):
        cv.rect(sx, 43, sx + 2, 44, R["straw"][4])
        cv.px(sx + 1, 43, R["red"][3])
        cv.px(sx, 44, R["red"][4])
        cv.px(sx + 2, 44, R["red"][4])

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j19-yard-doghouse (3x2 = 48x32, Class A)
#    Wooden doghouse with sloped red shingle roof, arched entrance (EMPTY!), empty steel bowl
# ---------------------------------------------------------------------------
def gen_yard_doghouse() -> Canvas:
    cv = Canvas(3, 2)
    rd = R["red"]
    bk = R["brick"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    st = R["steel"]

    # Ground contact shadows
    cv.shadow_under(4, 27, 35, 30, R["asphalt"][1])
    cv.shadow_under(35, 26, 45, 29, R["asphalt"][1])

    # Raised timber skid feet under cabin
    cv.rect(9, 27, 28, 28, R["asphalt"][0])
    for fx in (7, 27):
        cv.box(fx, 27, fx + 3, 29, wd[3], wd[0])
        cv.hline(fx + 1, fx + 2, 27, cd[4])

    # Cedar wooden cabin walls (x=6..31, y=12..27)
    cv.box(6, 12, 31, 27, cd[4], wd[0])
    # Horizontal cedar clapboard siding
    for cy in range(15, 27, 3):
        cv.hline(7, 30, cy, cd[2])
        cv.hline(7, 22, cy + 1, cd[5])
    # Right side slight shade gradient
    cv.rect(26, 13, 30, 26, cd[3])
    for cy in range(15, 27, 3):
        cv.hline(26, 30, cy, cd[1])
    # Cream-white corner trim boards
    cv.rect(7, 13, 8, 26, cr[5])
    cv.rect(29, 13, 30, 26, cr[3])

    # Arched doorway entrance (x=13..24, y=15..27) — STRICTLY 100% EMPTY INTERIOR!
    # Cream arched trim frame
    cv.rect(13, 17, 24, 26, cr[5])
    cv.rect(14, 16, 23, 16, cr[5])
    cv.hline(15, 22, 15, cr[6])
    cv.vline(13, 17, 26, cr[6])
    cv.vline(24, 17, 26, cr[3])
    # Interior arched cutout (x=15..22, y=17..26): empty shaded wood floor & back wall
    cv.rect(15, 18, 22, 22, dw[1])
    cv.hline(16, 21, 17, dw[0])
    # Clean empty interior floor planks clearly visible at bottom of doorway
    cv.rect(15, 23, 22, 26, wd[2])
    cv.hline(15, 22, 23, wd[1])
    cv.hline(15, 22, 25, wd[1])
    cv.hline(15, 19, 24, wd[3])
    cv.hline(14, 23, 27, wd[0])

    # Small wooden nameplate plaque above arch (bone/dot motif, no face/character)
    cv.box(15, 12, 22, 14, cr[5], wd[1])
    cv.hline(16, 21, 13, cr[6])
    cv.hline(17, 20, 13, wd[3])

    # Sloped Red Shingle Roof (x=3..34, y=2..13 -> 10px deep visible 3/4 roof plane!)
    cv.box(3, 2, 34, 12, rd[3], rd[0])
    # Ridge cap along y=3..4
    cv.hline(4, 33, 3, rd[5])
    cv.hline(4, 24, 3, bk[6])
    cv.hline(4, 33, 4, rd[4])
    # 3 overlapping scalloped red shingle courses across 3/4 roof top (y=5..10)
    for course_idx, sy in enumerate((5, 7, 9)):
        base_c = rd[4] if course_idx == 0 else rd[3]
        cv.hline(4, 33, sy, base_c)
        cv.hline(4, 20, sy, rd[4])
        cv.hline(26, 33, sy, rd[2])
        cv.hline(4, 33, sy + 1, rd[1])  # shingle course drop shadow
        offset = (course_idx % 2) * 2
        for tx in range(5 + offset, 33, 4):
            cv.px(tx, sy, rd[1])
            if tx + 1 <= 32:
                cv.px(tx + 1, sy, rd[5] if tx < 22 else rd[3])
    # Cream front bargeboard fascia trim (y=11..12) + under-eave shadow (y=13)
    cv.hline(4, 33, 11, cr[6])
    cv.hline(25, 33, 11, cr[4])
    cv.hline(3, 34, 12, wd[0])
    cv.hline(7, 30, 13, wd[1])

    # Empty Stainless-Steel Pet Food Bowl beside doghouse (x=35..44, y=22..28)
    # Continuous flared trapezoidal non-tip steel pet dish
    cv.hline(37, 42, 22, st[1])  # top back outer rim edge
    cv.px(36, 23, st[1])
    cv.px(43, 23, st[1])
    cv.px(36, 24, st[1])
    cv.px(43, 24, st[1])
    for sy in (25, 26, 27):
        cv.px(35, sy, st[0])
        cv.px(44, sy, st[0])
    cv.hline(35, 44, 28, R["kuro"][1])  # non-slip rubber base ring
    # Brushed stainless-steel flared outer wall (y=25..27)
    cv.rect(36, 25, 43, 27, st[4])
    cv.rect(36, 25, 38, 27, st[6])  # bright metallic specular band on left
    cv.rect(41, 25, 43, 27, st[2])  # right cylinder shade
    # 3/4 elliptical top rim & visibly EMPTY brushed-steel interior well (y=23..25)
    cv.hline(37, 42, 23, st[2])     # empty recessed inner steel back wall
    cv.hline(37, 42, 24, st[3])     # empty recessed inner steel bottom
    cv.px(39, 24, st[5])            # clean metallic inner highlight (zero kibble!)
    cv.hline(37, 42, 25, st[6])     # crisp front top rim highlight
    cv.px(42, 25, st[4])

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j19-yard-birdbath (2x3 = 32x48, Class A)
#    Moss-flecked carved stone garden birdbath beside compact Japanese stone lantern
# ---------------------------------------------------------------------------
def gen_yard_birdbath() -> Canvas:
    cv = Canvas(2, 3)
    sn = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    gl = R["glass"]
    tl = R["teal"]
    cr = R["cream"]

    # Ground shadow & mossy stone garden bed base
    cv.shadow_under(2, 41, 30, 46, R["asphalt"][1])
    cv.ellipse(23.5, 40.5, 5.5, 2.2, fg[1])
    cv.ellipse(9.5, 43.5, 6.8, 2.3, sn[1])

    # --- RIGHT/BACK: Compact Traditional Japanese Stone Lantern (Ishidoro, x=17..30, y=4..41) ---
    # Curved base legs & lower pedestal (y=26..40)
    cv.box(19, 36, 28, 40, fg[3], fg[0])
    cv.hline(20, 27, 36, fg[4])
    cv.px(22, 40, R["asphalt"][1])
    cv.px(25, 40, R["asphalt"][1])
    # Pedestal post (sao, x=21..26, y=26..35)
    cv.box(21, 26, 26, 35, fg[3], fg[0])
    cv.vline(22, 27, 34, fg[4])
    cv.vline(25, 27, 34, fg[2])
    # Moss creeping up lantern base
    cv.px(20, 37, ms[3])
    cv.px(21, 38, ms[4])
    cv.px(26, 39, ms[2])

    # Middle platform ledge (chudai, x=19..28, y=23..25)
    cv.box(19, 23, 28, 25, fg[4], fg[0])
    cv.hline(20, 26, 23, fg[5])
    cv.hline(20, 27, 25, fg[1])

    # Firebox chamber (hibukuro, x=20..27, y=15..22)
    cv.box(20, 15, 27, 22, fg[3], fg[0])
    cv.vline(21, 16, 21, fg[4])
    # Hollowed lattice window showing warm unlit stone/washi interior
    cv.rect(22, 16, 25, 21, cr[4])
    cv.vline(23, 16, 21, fg[2])
    cv.hline(22, 25, 18, fg[2])
    cv.px(22, 17, cr[5])

    # 3/4 Umbrella Stone Roof (kasa, x=17..30, y=7..14 -> 8px tall 3/4 pyramidal roof!)
    roof_rows = [
        (21, 26, 7),
        (20, 27, 8),
        (19, 28, 9),
        (18, 29, 10),
        (17, 30, 11),
        (17, 30, 12),
        (17, 30, 13),
    ]
    for rx0, rx1, ry in roof_rows:
        cv.hline(rx0, rx1, ry, fg[0])
        if rx1 - rx0 >= 2:
            mid = (rx0 + rx1) // 2
            cv.hline(rx0 + 1, mid, ry, fg[5] if ry <= 10 else fg[4])
            cv.hline(mid + 1, rx1 - 1, ry, fg[3] if ry <= 10 else fg[2])
    # Front roof eave lip & under-shadow
    cv.hline(18, 24, 12, fg[5])
    cv.hline(18, 29, 13, fg[2])
    cv.hline(19, 28, 14, fg[0])
    # Upturned warabi-te corner scrolls + moss patch on roof
    cv.px(17, 11, fg[4])
    cv.px(30, 11, fg[3])
    cv.px(26, 9, ms[4])
    cv.px(27, 10, ms[3])
    cv.px(25, 10, ms[3])

    # Top lotus-bud finial (hoju, x=22..25, y=4..6)
    cv.box(22, 4, 25, 6, fg[4], fg[0])
    cv.px(23, 4, fg[5])
    cv.px(23, 5, fg[5])

    # --- LEFT/FRONT: Moss-Flecked Carved Stone Garden Birdbath (x=2..17, y=16..45) ---
    # Stepped carved granite plinth base (x=4..15, y=40..44)
    cv.box(4, 40, 15, 44, sn[3], sn[0])
    cv.hline(5, 14, 40, sn[5])  # 3/4 top step plane
    cv.hline(5, 12, 41, sn[6])
    cv.hline(5, 14, 42, sn[3])
    cv.hline(5, 14, 43, sn[2])
    cv.px(5, 43, ms[3])
    cv.px(6, 43, ms[4])
    cv.px(13, 42, ms[2])

    # Carved granite pedestal column (x=6..13, y=28..39)
    cv.box(6, 28, 13, 39, sn[3], sn[0])
    cv.rect(7, 29, 9, 38, sn[5])
    cv.vline(10, 29, 38, sn[4])
    cv.rect(11, 29, 12, 38, sn[2])
    # Decorative chiseled collar ring at top of column
    cv.hline(6, 13, 28, sn[5])
    cv.hline(7, 12, 29, sn[1])
    # Moss patches on pedestal shaft
    cv.px(7, 35, ms[4])
    cv.px(8, 36, ms[3])
    cv.px(11, 32, ms[2])

    # Sculpted stone bowl underside belly tapering smoothly into pedestal (x=3..16, y=24..28)
    cv.hline(4, 15, 25, sn[0])
    cv.hline(5, 10, 25, sn[4])
    cv.hline(11, 14, 25, sn[2])
    cv.hline(5, 14, 26, sn[0])
    cv.hline(6, 10, 26, sn[3])
    cv.hline(11, 13, 26, sn[2])
    cv.hline(6, 13, 27, sn[1])

    # Wide 3/4 Elliptical Carved Stone Water Basin (x=2..17, y=16..24 -> 9px deep top ellipse!)
    cv.ellipse(9.5, 20.0, 7.8, 4.4, sn[0])
    cv.ellipse(9.5, 20.0, 6.8, 3.5, sn[5])
    # Shade bottom-right of stone rim, brighten top-left
    for y in range(16, 25):
        for x in range(2, 18):
            if cv.get(x, y) == sn[5]:
                if y >= 22 and x >= 9:
                    cv.px(x, y, sn[3])
                elif x <= 8 and y <= 20:
                    cv.px(x, y, sn[6])
    # Clear tranquil garden water surface inside basin (x=4..15, y=18..22 -> 5px water ellipse)
    cv.ellipse(9.5, 20.0, 5.2, 2.2, tl[3])
    # Inner back rim shadow cast onto water + sky shimmer highlights
    cv.hline(6, 13, 18, sn[2])
    cv.hline(6, 13, 19, gl[3])
    cv.hline(5, 14, 20, gl[4])
    cv.hline(6, 13, 21, tl[4])
    cv.hline(7, 10, 19, gl[6])  # crisp water surface glint
    cv.hline(10, 12, 21, gl[5])
    # Organic moss flecks along chiseled rim
    cv.px(3, 21, ms[4])
    cv.px(4, 22, ms[3])
    cv.px(15, 19, ms[4])
    cv.px(14, 18, ms[5])

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j19-yard-util-sink (3x2 = 48x32, Class A)
#    Suburban outdoor tiled garden washbasin (tachisuisen) + brass tap, brush & watering can
# ---------------------------------------------------------------------------
def gen_yard_util_sink() -> Canvas:
    cv = Canvas(3, 2)
    tl = R["tile"]
    wh = R["white"]
    cw = R["coolwhite"]
    cn = R["concrete"]
    st = R["steel"]
    yl = R["yellow"]
    gn = R["green"]
    sw = R["straw"]

    # Ground contact shadows
    cv.shadow_under(3, 27, 33, 30, R["asphalt"][1])
    cv.shadow_under(33, 26, 46, 30, R["asphalt"][1])

    # --- Tiled Outdoor Garden Washbasin Pan (Garden Pan, x=4..31, y=15..29, Class A) ---
    cv.box(4, 15, 31, 29, tl[4], tl[0])
    # 3/4 Top mosaic-tiled rim (y=15..24, 10px deep basin top, cohesive retro pastel tile contrast!)
    for y in range(16, 24):
        for x in range(5, 31):
            is_tile_a = ((x // 2) + (y // 2)) % 2 == 0
            cv.px(x, y, wh[5] if is_tile_a else tl[6])
    # Sunken interior basin cutout (x=7..28, y=17..22)
    # Visible inner back wall (y=17..18)
    for x in range(7, 29):
        cv.px(x, 17, tl[1])
        cv.px(x, 18, tl[2] if (x // 2) % 2 == 0 else tl[3])
    # Recessed mosaic basin floor (y=19..22, distinctly shaded below top rim!)
    for y in range(19, 23):
        for x in range(7, 29):
            is_tile_a = ((x // 2) + (y // 2)) % 2 == 0
            cv.px(x, y, tl[4] if is_tile_a else tl[3])
    cv.vline(7, 17, 22, tl[1])
    cv.vline(28, 17, 22, tl[2])
    # Stainless-steel drain strainer & small water puddle gleam inside basin
    cv.rect(15, 20, 18, 21, st[3])
    cv.px(16, 20, st[5])
    cv.px(17, 21, st[1])
    cv.hline(19, 21, 20, R["glass"][5])

    # Crisp 1px front top rim highlight (y=24) & mosaic front exterior wall (y=25..28)
    cv.hline(5, 30, 24, wh[6])
    for y in range(25, 29):
        for x in range(5, 31):
            is_tile_a = ((x // 2) + (y // 2)) % 2 == 0
            if x >= 25:
                cv.px(x, y, tl[3] if is_tile_a else tl[2])
            else:
                cv.px(x, y, cw[3] if is_tile_a else tl[4])
    cv.hline(4, 31, 29, tl[0])

    # --- Vertical Mosaic-Tiled Standpipe Pillar (Tachisuisen, x=11..17, y=2..18) ---
    cv.box(11, 2, 17, 18, wh[4], tl[0])
    # 4px deep 3/4 square concrete/tile top cap (y=2..5)
    cv.rect(12, 3, 16, 4, wh[6])
    cv.hline(12, 16, 5, cn[5])
    # Tiled pillar shaft (y=6..17)
    for y in range(6, 18):
        for x in range(12, 17):
            is_tile_a = ((x // 2) + (y // 2)) % 2 == 0
            if x == 16:
                cv.px(x, y, tl[2] if is_tile_a else cw[1])
            else:
                cv.px(x, y, wh[5] if is_tile_a else tl[5])
    # Pillar contact shadow on basin floor
    cv.hline(12, 18, 18, tl[1])

    # Gleaming Brass Faucet Tap jutting right from pillar (x=15..21, y=9..15)
    cv.rect(15, 11, 16, 13, yl[2])  # wall escutcheon flange
    cv.hline(16, 20, 12, yl[4])     # brass pipe body
    cv.hline(16, 19, 11, yl[5])     # top brass highlight
    cv.px(20, 13, yl[4])            # downward nozzle curve
    cv.px(20, 14, yl[3])
    cv.hline(16, 19, 9, yl[5])      # T-handle bar
    cv.px(17, 10, yl[3])            # valve stem
    # Falling water droplet
    cv.px(20, 16, R["glass"][6])
    cv.px(20, 17, R["glass"][4])

    # --- Kamenoko Tawashi Scrub Brush resting on right basin rim (x=23..29, y=14..17) ---
    cv.box(23, 14, 29, 17, sw[3], R["wood"][1])
    cv.hline(24, 28, 15, sw[5])
    cv.hline(24, 28, 16, R["cedar"][4])
    cv.px(25, 15, R["cedar"][3])
    cv.px(27, 15, R["cedar"][3])

    # --- Suburban Green Garden Watering Can beside sink (x=33..46, y=13..28) ---
    # Curved top-to-left handle loop (x=32..39, y=13..23)
    cv.hline(34, 38, 13, gn[0])
    cv.hline(34, 38, 14, gn[4])
    cv.vline(33, 14, 22, gn[4])
    cv.vline(32, 15, 22, gn[0])
    cv.px(34, 22, gn[2])

    # Cylindrical watering can body (x=34..42, y=16..28)
    cv.box(34, 16, 42, 28, gn[3], gn[0])
    # 4px tall 3/4 elliptical top cap (y=16..19): half-hooded shield + dark fill hole
    cv.hline(35, 41, 17, gn[5])
    cv.hline(35, 38, 18, gn[4])
    cv.rect(38, 18, 40, 18, gn[1])  # open water fill hole
    cv.hline(35, 41, 19, gn[5])
    # Lit left vs shaded right cylinder wall (y=20..27)
    cv.rect(35, 20, 37, 27, gn[4])
    cv.vline(36, 20, 27, gn[5])
    cv.rect(40, 20, 41, 27, gn[2])

    # Angled watering spout + brass/silver sprinkler rose nozzle (x=42..46, y=14..24)
    cv.line(41, 24, 45, 16, gn[0])
    cv.line(41, 23, 44, 16, gn[4])
    cv.line(42, 24, 45, 17, gn[2])
    # Sprinkler rose cone head
    cv.box(44, 14, 46, 17, st[5], st[1])
    cv.px(45, 15, yl[4])
    cv.px(46, 15, st[6])

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j19-yard-trellis-v (3x3 = 48x48, Class B)
#    Cream-painted wooden garden lattice trellis with thick lower planter + vines & blossoms
# ---------------------------------------------------------------------------
def gen_yard_trellis_v() -> Canvas:
    cv = Canvas(3, 3)
    cr = R["cream"]
    kn = R["kinari"]
    sl = R["soil"]
    fl = R["foliage"]
    gn = R["green"]
    wh = R["white"]
    yl = R["yellow"]

    # Ground contact shadow
    cv.shadow_under(5, 43, 44, 46, R["asphalt"][1])

    # --- UPPER SLIM WOODEN LATTICE TRELLIS (x=7..40, y=2..32, Class B slim frame) ---
    # Open diagonal wooden lattice bars inside (x=10..37, y=7..31) — genuine alpha=0 holes!
    for y in range(7, 32):
        for x in range(10, 38):
            d1 = (x + y) % 6
            d2 = (x - y + 60) % 6
            if d1 in (0, 1) or d2 in (0, 1):
                if d1 == 0 or d2 == 0:
                    cv.px(x, y, cr[5])
                else:
                    cv.px(x, y, cr[3])
            elif d1 == 2 or d2 == 2:
                # Crisp 1px dark outline only adjacent to lattice slats? Keep airy: use soft edge on bottom of intersections
                pass

    # Add subtle crisp dark wood outline on bottom-right edge of each lattice bar so open holes read sharply
    lattice_copy = cv.buf.copy()
    for y in range(7, 32):
        for x in range(10, 38):
            if lattice_copy[y, x, 3] == 0:
                if (x > 10 and lattice_copy[y, x - 1, 3] == 255) or (y > 7 and lattice_copy[y - 1, x, 3] == 255):
                    cv.px(x, y, cr[1])

    # Outer cream wooden trellis posts (x=7..9, x=38..40) & top cap rail (y=4..6)
    for px0 in (7, 38):
        cv.box(px0, 4, px0 + 2, 32, cr[4], cr[0])
        cv.vline(px0 + 1, 5, 31, cr[5] if px0 == 7 else cr[4])
        # Post finial cap (y=2..4)
        cv.box(px0, 2, px0 + 2, 4, cr[6], cr[0])
    # Top horizontal cap rail (3px tall: 2px 3/4 top + 1px front)
    cv.box(9, 4, 38, 7, cr[4], cr[0])
    cv.hline(10, 37, 5, cr[6])
    cv.hline(10, 37, 6, cr[4])

    # --- LOWER THICK WOODEN PLANTER BOX (x=6..41, y=31..45, 7px deep 3/4 top!) ---
    cv.box(6, 31, 41, 44, cr[4], cr[0])
    # Corner post feet extending to y=45
    cv.box(6, 38, 9, 45, cr[4], cr[0])
    cv.vline(7, 39, 44, cr[5])
    cv.box(38, 38, 41, 45, cr[3], cr[0])
    cv.vline(39, 39, 44, cr[4])
    # Dark gap under planter center apron
    cv.hline(10, 37, 44, R["asphalt"][0])
    # Slatted front planter panel (x=10..37, y=38..43)
    cv.rect(10, 38, 37, 42, cr[4])
    cv.hline(10, 37, 38, cr[1])  # under-lip eave shadow
    for sx in range(13, 37, 4):
        cv.vline(sx, 39, 42, cr[2])
        cv.vline(sx + 1, 39, 42, cr[5])
    cv.hline(10, 37, 43, cr[0])

    # Deep 3/4 top planter rim & dark potting soil bed (y=31..37, 7px deep!)
    cv.rect(7, 32, 40, 36, cr[5])
    cv.hline(7, 40, 37, cr[6])  # bright front rim bevel
    # Rich dark garden soil inside (x=9..38, y=33..35)
    cv.box(8, 32, 39, 36, sl[2], cr[1])
    cv.hline(9, 38, 33, sl[1])
    for sx in range(10, 38, 3):
        cv.px(sx, 34, sl[3])
        cv.px(sx + 1, 35, sl[4])

    # --- LUSH CLIMBING GREEN VINES & WHITE GARDEN BLOSSOMS ---
    # Main twining vine stems rising from soil up across lattice
    stem_pts = [
        (14, 34, 12, 24),
        (12, 24, 18, 14),
        (18, 14, 15, 7),
        (25, 34, 28, 23),
        (28, 23, 22, 13),
        (22, 13, 29, 6),
        (34, 34, 35, 21),
        (35, 21, 32, 10),
    ]
    for x0, y0, x1, y1 in stem_pts:
        cv.line(x0, y0, x1, y1, fl[1])
        cv.line(x0 + 1, y0, x1 + 1, y1, fl[3])

    # Multi-layered 2~4px organic leaf clusters along diagonal twining paths (leaving lattice visible at corners!)
    leaf_clusters = [
        (13, 32, 3, 2), (20, 33, 3, 2), (27, 32, 3, 2), (34, 32, 3, 2),
        (12, 27, 3, 2), (18, 28, 3, 2), (27, 26, 3, 3), (34, 26, 2, 2),
        (15, 22, 3, 2), (22, 21, 3, 3), (31, 21, 3, 2),
        (18, 16, 3, 3), (25, 16, 3, 2), (33, 15, 2, 2),
        (14, 11, 2, 2), (21, 11, 3, 2), (28, 10, 3, 2),
        (25, 7, 3, 2), (18, 7, 2, 2),
    ]
    for cx, cy, rx, ry in leaf_clusters:
        cv.ellipse(cx, cy, rx + 0.4, ry + 0.4, fl[1])
        cv.ellipse(cx - 0.3, cy - 0.2, rx - 0.3, ry - 0.3, fl[3])
        cv.ellipse(cx - 0.7, cy - 0.6, max(1.0, rx - 1.1), max(1.0, ry - 0.9), fl[5])
        cv.px(cx - 1, cy - 1, fl[6])
        cv.px(cx + 1, cy, gn[3])

    # Crisp white clematis/jasmine blossoms (4-petal cross + yellow stamen center)
    blossoms = [
        (13, 27), (27, 26), (22, 21), (31, 21),
        (18, 16), (26, 15), (21, 11), (28, 10), (25, 7), (20, 32),
    ]
    for bx, by in blossoms:
        cv.px(bx, by, yl[4])
        cv.px(bx - 1, by, wh[6])
        cv.px(bx + 1, by, wh[5])
        cv.px(bx, by - 1, wh[6])
        cv.px(bx, by + 1, kn[4])
        cv.px(bx - 1, by - 1, wh[5])

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j19-yard-patio-set (4x2 = 64x32, Class A)
#    Round white wrought-iron patio tea table + teapot, flanked by 2 folding chairs (3/4 view!)
# ---------------------------------------------------------------------------
def gen_yard_patio_set() -> Canvas:
    cv = Canvas(4, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gn = R["green"]

    # Ground contact shadows under left chair, table, right chair
    cv.shadow_under(5, 27, 19, 30, R["asphalt"][1])
    cv.shadow_under(22, 27, 42, 30, R["asphalt"][1])
    cv.shadow_under(44, 27, 58, 30, R["asphalt"][1])

    # --- Helper for 3/4 inward-facing folding wrought-iron chair (5px deep seat top!) ---
    def draw_chair(x0: int, facing_right: bool) -> None:
        # Backrest arch frame (7px wide, positioned on outer back side, angled 3/4)
        bx0 = x0 if facing_right else x0 + 6
        bx1 = bx0 + 7
        # Back legs & folding X-legs separated in 3/4 depth!
        if facing_right:
            # Back legs (higher & shaded)
            cv.vline(x0 + 1, 18, 27, cw[1])
            cv.vline(x0 + 8, 19, 26, cw[1])
            # Front legs (lower & brighter, with crisp X-cross)
            cv.line(x0 + 3, 20, x0 + 5, 29, cw[0])
            cv.line(x0 + 4, 20, x0 + 6, 29, wh[4])
            cv.line(x0 + 11, 20, x0 + 13, 29, cw[0])
            cv.line(x0 + 12, 20, x0 + 13, 28, wh[5])
            cv.line(x0 + 11, 20, x0 + 6, 27, cw[2])
        else:
            cv.vline(x0 + 12, 18, 27, cw[1])
            cv.vline(x0 + 5, 19, 26, cw[1])
            cv.line(x0 + 10, 20, x0 + 8, 29, cw[0])
            cv.line(x0 + 9, 20, x0 + 7, 29, wh[4])
            cv.line(x0 + 2, 20, x0 + 0, 29, cw[0])
            cv.line(x0 + 1, 20, x0 + 0, 28, wh[5])
            cv.line(x0 + 2, 20, x0 + 7, 27, cw[2])

        # Backrest arched white wrought-iron scrollwork (y=5..16)
        cv.vline(bx0, 7, 16, cw[0])
        cv.vline(bx0 + 1, 6, 16, wh[6])
        cv.vline(bx1, 7, 16, cw[0])
        cv.vline(bx1 - 1, 6, 16, cw[3])
        cv.hline(bx0 + 1, bx1 - 1, 5, cw[0])
        cv.hline(bx0 + 2, bx1 - 2, 6, wh[6])
        # Delicate vertical iron scrollwork spindles with transparent air gaps
        cv.vline(bx0 + 3, 7, 15, cw[4])
        cv.vline(bx0 + 5, 7, 15, cw[3])
        cv.hline(bx0 + 2, bx1 - 2, 10, wh[5])

        # Deep 3/4 Seat Plane (y=15..19 -> 5px deep slatted white seat + 1px apron!)
        sx0 = x0 + 2 if facing_right else x0
        sx1 = sx0 + 11
        cv.box(sx0, 15, sx1, 20, wh[5], cw[0])
        cv.hline(sx0 + 1, sx1 - 1, 16, wh[6])
        cv.hline(sx0 + 1, sx1 - 1, 17, cw[3])  # seat slat groove
        cv.hline(sx0 + 1, sx1 - 1, 18, wh[6])
        cv.hline(sx0 + 1, sx1 - 1, 19, wh[4])  # front seat lip
        cv.hline(sx0, sx1, 20, cw[0])          # under-seat frame border

    draw_chair(4, facing_right=True)
    draw_chair(46, facing_right=False)

    # --- CENTER: Round White Wrought-Iron Patio Table (x=21..42, y=6..29, Class A) ---
    # Back iron legs (darker, ending higher at y=27)
    cv.vline(27, 18, 27, cw[1])
    cv.vline(36, 18, 27, cw[1])
    # Circular lower stretcher ring (y=23..24)
    cv.hline(25, 38, 24, cw[2])
    cv.hline(26, 37, 23, cw[4])
    # Graceful cabriole front wrought-iron legs (y=18..29)
    cv.line(24, 18, 22, 29, cw[0])
    cv.line(25, 18, 23, 29, wh[5])
    cv.line(39, 18, 41, 29, cw[0])
    cv.line(38, 18, 40, 29, cw[4])
    # Center decorative finial stem
    cv.vline(31, 18, 24, cw[2])
    cv.vline(32, 18, 24, cw[3])

    # Deep 3/4 Elliptical Tabletop (x=21..42, y=9..18 -> 9px tall top plane + front rim!)
    cv.ellipse(31.5, 14.0, 10.6, 4.4, cw[0])   # lower front skirt outline
    cv.ellipse(31.5, 13.0, 10.6, 4.4, cw[0])   # upper rim outline
    cv.ellipse(31.5, 13.8, 9.6, 3.6, cw[3])    # front iron rim thickness
    cv.ellipse(31.5, 12.8, 9.6, 3.5, wh[5])    # bright 3/4 white tabletop
    # Lacy pierced wrought-iron mesh pattern on tabletop
    for ty in range(11, 16):
        for tx in range(24, 40):
            if cv.get(tx, ty) == wh[5]:
                if (tx + ty) % 3 == 0:
                    cv.px(tx, ty, cw[3])
                elif ty <= 12 and tx <= 33:
                    cv.px(tx, ty, wh[6])

    # Ceramic Teapot & 2 Porcelain Teacups on tabletop
    # Teapot shadow
    cv.hline(28, 34, 13, cw[2])
    # Pastel teal ceramic teapot (x=28..34, y=5..12)
    cv.box(28, 8, 34, 12, tl[4], tl[0])
    cv.rect(29, 9, 31, 11, tl[5])
    cv.hline(28, 34, 7, cw[0])   # lid rim outline
    cv.hline(29, 33, 7, wh[6])   # white porcelain lid
    cv.hline(29, 33, 6, cw[1])   # lid top outline
    cv.px(31, 6, tl[4])          # lid knob
    cv.px(31, 5, tl[0])          # knob top outline
    cv.px(27, 9, tl[1])          # handle loop
    cv.px(27, 10, tl[1])
    cv.px(35, 9, tl[4])          # spout tip
    cv.px(35, 8, tl[0])
    cv.px(35, 10, tl[1])

    # Two tiny white teacups with green tea inside
    for cx, cy in ((24, 12), (36, 12)):
        cv.box(cx, cy - 1, cx + 3, cy + 2, wh[6], cw[1])
        cv.px(cx + 1, cy, gn[3])
        cv.px(cx + 2, cy, gn[2])

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j19-yard-tool-rack (3x2 = 48x32, Class A)
#    Wooden garden rack holding rake, pruning shears, soil bags + bright-blue wheelbarrow
# ---------------------------------------------------------------------------
def gen_yard_tool_rack() -> Canvas:
    cv = Canvas(3, 2)
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    rd = R["red"]
    wh = R["white"]
    gn = R["green"]
    yl = R["yellow"]
    bl = R["blue"]
    sl = R["soil"]
    kr = R["kuro"]

    # Ground contact shadows
    cv.shadow_under(3, 27, 26, 30, R["asphalt"][1])
    cv.shadow_under(26, 26, 46, 30, R["asphalt"][1])

    # --- LEFT: Wooden Garden Tool Rack & Shelf Unit (x=3..24, y=3..29, Class A) ---
    # Back posts & horizontal slat rails
    cv.box(4, 8, 6, 28, cd[3], wd[0])
    cv.vline(5, 9, 27, cd[4])
    cv.box(21, 8, 23, 28, cd[2], wd[0])
    cv.box(5, 11, 22, 13, cd[3], wd[0])
    cv.hline(6, 21, 12, cd[4])
    cv.box(5, 17, 22, 19, cd[2], wd[0])

    # Lower 3/4 wooden slatted storage deck (x=3..24, y=22..28 -> 5px 3/4 deck + skirt)
    cv.box(3, 22, 24, 28, cd[3], wd[0])
    cv.rect(4, 23, 23, 25, cd[4])
    cv.hline(4, 23, 26, cd[5])  # front deck lip
    cv.hline(4, 23, 27, wd[2])

    # Top 3/4 Wooden Canopy/Shelf Cap (x=3..24, y=3..8 -> 6px deep 3/4 top!)
    cv.box(3, 3, 24, 8, cd[4], wd[0])
    cv.rect(4, 4, 23, 6, cd[5])
    cv.hline(4, 18, 4, cd[6])
    cv.hline(4, 23, 7, cd[6])   # front bevel edge
    cv.hline(3, 24, 8, wd[0])
    cv.hline(5, 22, 9, wd[1])   # under-shelf shadow

    # Standing Long-Handled Steel Garden Rake (x=5..11, y=1..27)
    cv.vline(8, 5, 26, cd[5])
    cv.vline(9, 5, 26, wd[1])
    # Steel rake crossbar & 4 crisp outlined upright prongs at top (y=1..5)
    cv.box(5, 4, 12, 5, st[4], st[0])
    for px_tine in (5, 7, 10, 12):
        cv.vline(px_tine, 1, 3, st[5] if px_tine <= 7 else st[4])
        cv.px(px_tine, 0, st[1])
    cv.px(8, 4, st[6])

    # Hanging Red-Handled Pruning Shears on center peg (x=11..15, y=10..17)
    cv.px(13, 10, st[2])  # peg
    cv.line(11, 11, 12, 13, rd[4])
    cv.line(15, 11, 14, 13, rd[3])
    cv.px(13, 14, st[5])  # pivot bolt
    cv.line(13, 15, 12, 17, st[5])
    cv.line(13, 15, 14, 17, st[3])

    # Two Stacked Potting Soil Bags on right side of rack base (x=14..24, y=15..27)
    # Bottom bag (y=22..27)
    cv.box(14, 22, 24, 27, wh[3], st[1])
    cv.hline(15, 23, 24, gn[3])
    cv.hline(15, 23, 25, wh[4])
    # Top plump 3/4 pillow bag (y=15..22 -> 6px visible 3/4 printed top face!)
    cv.box(14, 15, 24, 22, wh[5], st[1])
    cv.rect(15, 16, 23, 19, wh[6])
    # Colorful Japanese soil bag graphics (green header + yellow sun + brown soil icon)
    cv.hline(16, 22, 17, gn[3])
    cv.hline(16, 19, 18, yl[4])
    cv.hline(20, 22, 18, sl[3])
    cv.hline(15, 23, 20, wh[4])  # front rounded bag crease
    cv.hline(15, 23, 21, gn[4])

    # --- RIGHT: Bright-Blue Steel Wheelbarrow (Ichirinsha / Neko-guruma, x=24..46, y=11..29, Class A) ---
    # Single front rubber tire at right nose (cx=43, cy=25)
    cv.ellipse(43.0, 25.0, 3.0, 3.3, kr[0])
    cv.ellipse(43.0, 25.0, 2.2, 2.5, kr[2])
    cv.rect(42, 24, 44, 26, st[4])
    cv.px(43, 25, yl[4])  # yellow wheel axle cap

    # Continuous galvanized steel tubular undercarriage frame from rear handles -> V-leg -> front wheel axle!
    # Back handle & frame rail (upper/shaded in 3/4 depth)
    cv.line(25, 15, 42, 24, st[2])
    cv.box(24, 14, 26, 15, rd[3], rd[0])  # rear handle red rubber grip
    # Rear support leg (higher in 3/4 depth)
    cv.line(29, 20, 28, 27, st[2])
    # Front handle & main steel frame rail running cleanly under tub straight to wheel hub!
    cv.line(25, 18, 43, 25, st[1])
    cv.line(25, 17, 43, 24, st[5])
    cv.box(24, 17, 26, 19, rd[5], rd[1])  # front handle red rubber grip
    # Front V-support stand leg (y=21..29)
    cv.line(30, 20, 31, 29, st[1])
    cv.line(31, 20, 32, 29, st[5])
    cv.line(32, 29, 36, 22, st[4])
    cv.line(33, 29, 37, 22, st[1])

    # Asymmetric Wheelbarrow Blue Steel Hopper Tray (steep rear at left x=27, long sloped pouring nose to right x=44!)
    tray_rows = [
        (27, 44, 15),
        (27, 43, 16),
        (28, 42, 17),
        (28, 41, 18),
        (29, 40, 19),
        (29, 39, 20),
        (30, 38, 21),
    ]
    for tx0, tx1, ty in tray_rows:
        cv.hline(tx0, tx1, ty, bl[0])
        mid = tx0 + (tx1 - tx0) * 3 // 5
        cv.hline(tx0 + 1, mid, ty, bl[3] if ty <= 18 else bl[2])
        cv.hline(mid + 1, tx1 - 1, ty, bl[2] if ty <= 18 else bl[1])
    cv.hline(29, 37, 17, bl[4])  # sunlit upper-front steel highlight

    # Open 3/4 Rolled-Rim Rectangular-Nose Top Opening (x=27..44, y=11..16 -> 6px deep 3/4 opening!)
    top_rim = [
        (28, 42, 11),
        (27, 43, 12),
        (27, 44, 13),
        (27, 44, 14),
        (28, 43, 15),
        (29, 42, 16),
    ]
    for rx0, rx1, ry in top_rim:
        cv.hline(rx0, rx1, ry, bl[0])
        cv.hline(rx0 + 1, rx1 - 1, ry, bl[5] if ry in (12, 15) else bl[4])
    cv.hline(29, 41, 16, bl[4])  # front rolled lip

    # Rich dark garden potting soil mounded inside open wheelbarrow tray (x=29..41, y=13..15)
    cv.rect(29, 13, 41, 14, sl[2])
    cv.hline(30, 39, 12, sl[1])
    cv.hline(30, 40, 14, sl[3])
    cv.px(33, 13, sl[4])
    cv.px(35, 14, sl[4])
    # Small hand trowel resting on soil inside wheelbarrow
    cv.hline(36, 38, 13, st[5])
    cv.hline(39, 40, 13, R["orange"][4])

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j19-yard-brick-dc (4x2 = 64x32, Class C)
#     Flat walkable ground decal of warm terracotta-brick stepping stones in trimmed lawn
# ---------------------------------------------------------------------------
def gen_yard_brick_dc() -> Canvas:
    cv = Canvas(4, 2)
    lw = R["lawn"]
    ms = R["moss"]
    bk = R["brick"]
    er = R["earth"]
    wh = R["white"]

    # Organic scalloped suburban lawn patch silhouette (flat walkable decal, alpha=0 corners)
    # Build union of soft overlapping turf lobes across 64x32
    turf_lobes = [
        (11, 16, 9.5, 11.5),
        (24, 14, 11.0, 11.5),
        (38, 17, 11.5, 11.5),
        (52, 15, 9.8, 11.5),
        (18, 20, 9.0, 8.5),
        (45, 12, 9.0, 8.5),
    ]
    mask = np.zeros((32, 64), dtype=bool)
    for cx, cy, rx, ry in turf_lobes:
        for y in range(2, 30):
            for x in range(2, 62):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    mask[y, x] = True

    # Fill calm Beodeul-style 2~4px lawn leaf clusters (lawn[2..4] + moss[3], soft lawn[1] outer edge)
    for y in range(32):
        for x in range(64):
            if not mask[y, x]:
                continue
            # Check if outer grass border pixel
            is_edge = (
                x == 0 or x == 63 or y == 0 or y == 31
                or not mask[y - 1, x] or not mask[y + 1, x]
                or not mask[y, x - 1] or not mask[y, x + 1]
            )
            if is_edge:
                cv.px(x, y, lw[1] if (x + y) % 3 != 0 else lw[2])
            else:
                # 3x2 calm organic grass clusters (no 1px salt-and-pepper noise!)
                cid = ((x // 3) * 7 + (y // 2) * 13) % 11
                if cid in (0, 1, 2, 3):
                    cv.px(x, y, lw[2])
                elif cid in (4, 5, 6, 7):
                    cv.px(x, y, lw[3])
                elif cid in (8, 9):
                    cv.px(x, y, lw[4])
                else:
                    cv.px(x, y, ms[3])

    # Soft recessed turf pocket around each stepping pad (flush walkable decal, zero vertical wall!)
    pads = [
        (6, 10),
        (20, 7),
        (34, 12),
        (48, 8),
    ]
    for idx, (px0, py0) in enumerate(pads):
        px1, py1 = px0 + 10, py0 + 11
        cv.frame(px0 - 1, py0 - 1, px1 + 1, py1 + 1, lw[1])
        cv.hline(px0, px1, py0 - 1, er[1])
        cv.vline(px0 - 1, py0, py1, er[1])

        # Mortar bed fill
        cv.rect(px0, py0, px1, py1, er[3])
        # Round corners by restoring turf pixels at the 4 outer corners of pad
        for cx, cy in ((px0, py0), (px1, py0), (px0, py1), (px1, py1)):
            cv.px(cx, cy, lw[2])

        # Basketweave 2x2 brick pairs inside the 11x12 pad:
        # Top-left quadrant (5x5): 2 horizontal bricks; Top-right (5x5): 2 vertical bricks
        # Bottom-left (5x5): 2 vertical bricks; Bottom-right (5x5): 2 horizontal bricks
        even = idx % 2 == 0
        if even:
            bricks = [
                # TL horizontal pair
                (px0, py0, px0 + 4, py0 + 1, bk[4]),
                (px0, py0 + 3, px0 + 4, py0 + 4, bk[5]),
                # TR vertical pair
                (px0 + 6, py0, px0 + 7, py0 + 4, bk[5]),
                (px0 + 9, py0, px0 + 10, py0 + 4, bk[3]),
                # BL vertical pair
                (px0, py0 + 6, px0 + 1, py0 + 11, bk[4]),
                (px0 + 3, py0 + 6, px0 + 4, py0 + 11, bk[3]),
                # BR horizontal pair
                (px0 + 6, py0 + 6, px0 + 10, py0 + 8, bk[4]),
                (px0 + 6, py0 + 10, px0 + 10, py0 + 11, bk[3]),
            ]
        else:
            bricks = [
                # TL vertical pair
                (px0, py0, px0 + 1, py0 + 4, bk[5]),
                (px0 + 3, py0, px0 + 4, py0 + 4, bk[4]),
                # TR horizontal pair
                (px0 + 6, py0, px0 + 10, py0 + 1, bk[4]),
                (px0 + 6, py0 + 3, px0 + 10, py0 + 4, bk[3]),
                # BL horizontal pair
                (px0, py0 + 6, px0 + 4, py0 + 8, bk[4]),
                (px0, py0 + 10, px0 + 4, py0 + 11, bk[3]),
                # BR vertical pair
                (px0 + 6, py0 + 6, px0 + 7, py0 + 11, bk[5]),
                (px0 + 9, py0 + 6, px0 + 10, py0 + 11, bk[3]),
            ]

        for bx0, by0, bx1, by1, bcol in bricks:
            cv.rect(bx0, by0, bx1, by1, bcol)
            # Subtle warm top-left sunbaked brick highlight & bottom edge tone
            cv.px(bx0, by0, bk[5])
            cv.px(bx1, by1, bk[2])

        # Tiny grass blades & moss speck slightly overlapping pad edge so it sits inside the lawn
        cv.px(px0 + 2, py1, lw[3])
        cv.px(px0 + 8, py1, lw[2])
        cv.px(px0 + 5, py0 + 5, ms[3])

    # Tiny cheerful white garden clover flecks in the trimmed grass
    for wx, wy in ((15, 24), (30, 23), (44, 7), (58, 21)):
        cv.px(wx, wy, wh[5])
        cv.px(wx + 1, wy, lw[4])

    return cv


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x Nearest-Neighbor + 1x Inset)
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("jp-j19-yard-steel-shd", 4, 3, "A", gen_yard_steel_shd),
    ("jp-j19-yard-bike-cvr", 3, 2, "A", gen_yard_bike_cvr),
    ("jp-j19-yard-engawa-wn", 4, 3, "A", gen_yard_engawa_wn),
    ("jp-j19-yard-doghouse", 3, 2, "A", gen_yard_doghouse),
    ("jp-j19-yard-birdbath", 2, 3, "A", gen_yard_birdbath),
    ("jp-j19-yard-util-sink", 3, 2, "A", gen_yard_util_sink),
    ("jp-j19-yard-trellis-v", 3, 3, "B", gen_yard_trellis_v),
    ("jp-j19-yard-patio-set", 4, 2, "A", gen_yard_patio_set),
    ("jp-j19-yard-tool-rack", 3, 2, "A", gen_yard_tool_rack),
    ("jp-j19-yard-brick-dc", 4, 2, "C", gen_yard_brick_dc),
]


def _draw_checkerboard(canvas: Image.Image, x0: int, y0: int, w: int, h: int, tile: int = 8) -> None:
    dr = ImageDraw.Draw(canvas)
    c1 = (44, 50, 64, 255)
    c2 = (36, 41, 53, 255)
    for yy in range(0, h, tile):
        for xx in range(0, w, tile):
            col = c1 if ((xx // tile) + (yy // tile)) % 2 == 0 else c2
            dr.rectangle([x0 + xx, y0 + yy, min(x0 + w - 1, x0 + xx + tile - 1), min(y0 + h - 1, y0 + yy + tile - 1)], fill=col)
    dr.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + h], outline=(78, 88, 110, 255))


def build_preview_4x(rendered: Sequence[tuple[str, int, int, str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 316, 290
    header_h = 34
    pad = 8
    sheet_w = cols * cell_w + pad * 2
    sheet_h = header_h + rows * cell_h + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 24, 33, 255))
    dr = ImageDraw.Draw(sheet)

    title = (
        "J19 Japanese Danchi, Alley & Rooftop - Batch j19_b08 Suburban Yard, Carport, Engawa & Sheds "
        "(4x QA + 1x | fable-city.json)"
    )
    dr.text((12, 10), title, fill=(226, 232, 244, 255))

    for idx, (item_id, wt, ht, fcls, im) in enumerate(rendered, 1):
        c = (idx - 1) % cols
        r = (idx - 1) // cols
        cx0 = pad + c * cell_w
        cy0 = header_h + r * cell_h
        dr.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5],
            fill=(28, 33, 45, 255),
            outline=(58, 66, 84, 255),
        )

        # 4x nearest-neighbor stage
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        st_w, st_h = im4.width + 16, im4.height + 16
        sx = cx0 + (cell_w - st_w) // 2
        sy = cy0 + 16 + (cell_h - 76 - st_h) // 2
        _draw_checkerboard(sheet, sx, sy, st_w, st_h, tile=12)
        sheet.alpha_composite(im4, (sx + 8, sy + 8))

        # 1x actual-size inset box at bottom-right
        in_w, in_h = im.width + 12, im.height + 12
        ix = cx0 + cell_w - in_w - 12
        iy = cy0 + cell_h - in_h - 12
        _draw_checkerboard(sheet, ix, iy, in_w, in_h, tile=6)
        sheet.alpha_composite(im, (ix + 6, iy + 6))

        # Labels at bottom-left
        short_name = item_id.removeprefix("jp-j19-")
        dr.text((cx0 + 12, cy0 + cell_h - 40), f"{idx}. {short_name}", fill=(235, 240, 250, 255))
        dr.text(
            (cx0 + 12, cy0 + cell_h - 24),
            f"{wt}x{ht} ({im.width}x{im.height}px) | Class {fcls}",
            fill=(148, 160, 184, 255),
        )

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, wt, ht, fcls, fn in ITEMS_META:
        cv = fn()
        assert (cv.w, cv.h) == (wt * 16, ht * 16), f"Size mismatch for {item_id}"
        out_png = PIECES_DIR / f"{item_id}.png"
        im = cv.save(out_png)
        rendered.append((item_id, wt, ht, fcls, im))
        print(f"Generated {out_png.relative_to(REPO_ROOT)} ({im.width}x{im.height})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Generated {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
