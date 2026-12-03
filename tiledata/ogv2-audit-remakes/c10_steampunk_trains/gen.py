#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) pixel-art generator for c10_steampunk_trains.

Generates 6 true 3/4 top-down RPG steampunk vehicles/trains strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` with binary alpha (0 or 255)
and zero pure-black (#000000) pixels:
  1. sp-ogv2-locomotive.png       (80x48, 5x3)
  2. sp-ogv2-coach.png            (64x48, 4x3)
  3. sp-ogv2-tender.png           (48x48, 3x3)
  4. sp-ogv2-steam-tram.png       (64x48, 4x3)
  5. sp-ogv2-canal-coal-barge.png (96x48, 6x3)
  6. sp-ogv2-handcart-tools.png   (32x32, 2x2)
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Iterable

from PIL import Image

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps(palette_path: Path) -> dict[str, list[Color]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw["ramps"].items():
        cols: list[Color] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Unexpected #000000 in {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[Color] = [CLEAR] * (width * height)

    def px(self, x: int, y: int, c: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = CLEAR if c is None else c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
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

    def oval(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def poly_scan(self, pts: Iterable[tuple[float, float]], c: Color) -> None:
        verts = list(pts)
        min_y = max(0, int(math.floor(min(y for _, y in verts))))
        max_y = min(self.h - 1, int(math.ceil(max(y for _, y in verts))))
        n = len(verts)
        for y in range(min_y, max_y + 1):
            py = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x0, y0 = verts[i]
                x1, y1 = verts[(i + 1) % n]
                if (y0 <= py < y1) or (y1 <= py < y0):
                    t = (py - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.49))
                xb = int(math.floor(xs[i + 1] + 0.49))
                self.hline(xa, xb, y, c)

    def save(self, out_path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_path)


def draw_ground_shadow(cv: Canvas, x0: int, x1: int, y0: int, y1: int, P: dict[str, list[Color]]) -> None:
    """Opaque 2-tone ground contact shadow shifted bottom-right (binary alpha)."""
    outer = P["asphalt"][0]
    inner = P["ink"][0]
    for y in range(y0, y1 + 1):
        inset = 0
        if y == y0:
            inset = 3
        elif y == y0 + 1:
            inset = 1
        elif y == y1:
            inset = 2
        cv.hline(x0 + inset, x1 - inset, y, outer)
        if y0 < y < y1:
            cv.hline(x0 + inset + 2, x1 - inset - 2, y, inner)


def draw_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    P: dict[str, list[Color]],
    spoke_dark: Color,
    spoke_light: Color,
    hub_col: Color,
    hub_hi: Color,
) -> None:
    """True 3/4 spoked railway/cart wheel with steel tire rim thickness & hub."""
    # 1px 3/4 tire thickness shifted right-down
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 2):
            dx_b = x - (cx + 1)
            dy_b = y - cy
            if dx_b * dx_b + dy_b * dy_b <= r * r + 1:
                cv.px(x, y, P["kuro"][0])

    # Wheel dark interior void + outer steel tire
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= r * r + 1:
                if d2 >= (r - 1) ** 2:
                    # Steel tire shaded from upper-left
                    if x + y < cx + cy - 1:
                        col = P["steel"][5]
                    elif x + y <= cx + cy + 2:
                        col = P["steel"][3]
                    else:
                        col = P["kuro"][2]
                    cv.px(x, y, col)
                else:
                    cv.px(x, y, P["ink"][0])

    # Spokes (+ and x depending on radius)
    if r >= 5:
        for step in range(1, r - 1):
            cv.px(cx - step, cy, spoke_light)
            cv.px(cx + step, cy, spoke_dark)
            cv.px(cx, cy - step, spoke_light)
            cv.px(cx, cy + step, spoke_dark)
        dmax = max(1, int((r - 1) * 0.7))
        for step in range(1, dmax + 1):
            cv.px(cx - step, cy - step, spoke_light)
            cv.px(cx + step, cy - step, spoke_light if step == 1 else spoke_dark)
            cv.px(cx - step, cy + step, spoke_dark)
            cv.px(cx + step, cy + step, spoke_dark)
    else:
        for step in range(1, r):
            if (step) < r - 0:
                if (cx - step - cx) ** 2 < (r - 1) ** 2 + 1:
                    cv.px(cx - step, cy, spoke_light)
                    cv.px(cx + step, cy, spoke_dark)
                    cv.px(cx, cy - step, spoke_light)
                    cv.px(cx, cy + step, spoke_dark)
        if r == 4:
            cv.px(cx - 2, cy - 2, spoke_light)
            cv.px(cx + 2, cy - 2, spoke_dark)
            cv.px(cx - 2, cy + 2, spoke_dark)
            cv.px(cx + 2, cy + 2, spoke_dark)

    # Central axle hub
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, hub_col)
    cv.px(cx, cy, hub_hi)
    if r >= 5:
        cv.px(cx - 1, cy - 1, hub_hi)
        cv.px(cx + 1, cy + 1, spoke_dark)


def draw_warm_arched_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    P: dict[str, list[Color]],
    *,
    curtain: Color | None = None,
    mullion: bool = True,
) -> None:
    """Brass-framed Victorian arched window with warm amber-cream interior glow."""
    fr_hi = P["yellow"][4]
    fr_mid = P["yellow"][3]
    fr_dk = P["yellow"][1]

    # Outer brass frame with 1px arched corner bevel
    cv.rect(x0, y0 + 1, x1, y1, fr_mid)
    cv.hline(x0 + 1, x1 - 1, y0, fr_hi)
    cv.vline(x0, y0 + 1, y1 - 1, fr_hi)
    cv.hline(x0, x1, y1, fr_dk)
    cv.vline(x1, y0 + 1, y1, fr_dk)

    # Interior glowing glass
    gx0, gy0, gx1, gy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    for y in range(gy0, gy1 + 1):
        for x in range(gx0, gx1 + 1):
            t = ((x - gx0) + (y - gy0) * 1.4) / max(1.0, (gx1 - gx0) + (gy1 - gy0) * 1.4)
            if t < 0.28:
                c = P["cream"][6]
            elif t < 0.58:
                c = P["yellow"][5]
            elif t < 0.82:
                c = P["yellow"][4]
            else:
                c = P["orange"][4]
            cv.px(x, y, c)

    if curtain is not None and gx1 - gx0 >= 3:
        cv.px(gx0, gy0, curtain)
        cv.px(gx0 + 1, gy0, curtain)
        cv.px(gx0, gy0 + 1, curtain)
        cv.px(gx1, gy0, curtain)
        cv.px(gx1, gy0 + 1, curtain)

    if mullion and gx1 - gx0 >= 4:
        mx = (gx0 + gx1) // 2
        cv.vline(mx, gy0, gy1, P["orange"][2])


def fill_faceted_coal(
    cv: Canvas,
    cx0: int,
    cx1: int,
    top_profile: dict[int, int],
    bot_profile: dict[int, int],
    P: dict[str, list[Color]],
    *,
    seed: int,
) -> None:
    """Render chunky 3x2 / 4x3 faceted anthracite coal nuggets (no noisy dithering)."""
    rng = random.Random(seed)
    # Base deep coal bed
    for x in range(cx0, cx1 + 1):
        ty = top_profile[x]
        by = bot_profile[x]
        if ty <= by:
            cv.vline(x, ty, by, P["kuro"][0])
            if ty + 1 <= by:
                cv.vline(x, ty + 1, min(by, ty + 3), P["kuro"][1])

    # Layer polygonal coal chunks from top to bottom so front nuggets overlap back ones
    min_y = min(top_profile.values())
    max_y = max(bot_profile.values())
    for ny in range(min_y, max_y + 1, 2):
        x = cx0 + rng.randint(0, 1)
        while x <= cx1 - 1:
            cw = rng.choice((3, 3, 4))
            ch = rng.choice((2, 3))
            # Check bounds inside coal silhouette
            mx = min(cx1, x + cw - 1)
            valid = True
            for tx in range(x, mx + 1):
                if ny < top_profile[tx] or ny > bot_profile[tx]:
                    valid = False
                    break
            if valid:
                by = min(ny + ch - 1, min(bot_profile[tx] for tx in range(x, mx + 1)))
                # Shadow crease under & right of chunk
                cv.hline(x, min(cx1, mx + 1), min(max_y, by + 1), P["kuro"][0])
                # Chunk body
                body_c = P["kuro"][2] if (ny - top_profile[x]) < 6 else P["kuro"][1]
                cv.rect(x, ny, mx, by, body_c)
                # Upper-left lit anthracite facet
                facet_c = (
                    rng.choice((P["steel"][3], P["tile"][3], P["kuro"][4]))
                    if rng.random() < 0.42
                    else P["kuro"][3]
                )
                cv.px(x, ny, facet_c)
                if x + 1 <= mx:
                    cv.px(x + 1, ny, P["kuro"][3])
                if ny + 1 <= by:
                    cv.px(x, ny + 1, P["kuro"][2])
                # Lower-right facet shade
                cv.px(mx, by, P["kuro"][0])
            x += cw - rng.randint(0, 1)


def draw_brass_chimney(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_base: int,
    half_w: int,
    P: dict[str, list[Color]],
    *,
    iron_shaft: bool = False,
) -> None:
    """3/4 cylindrical chimney with flared brass crown & visible elliptical dark bore."""
    # Base bolted saddle flange sitting ON the roof/boiler surface
    cv.oval(cx, y_base, half_w + 1.6, 1.8, P["kuro"][1])
    cv.oval(cx, y_base - 0.5, half_w + 1.0, 1.3, P["yellow"][2] if not iron_shaft else P["kuro"][3])

    # Cylindrical vertical shaft
    for y in range(y_top + 2, y_base):
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if iron_shaft:
                if dx == -half_w:
                    c = P["kuro"][1]
                elif dx == -half_w + 1:
                    c = P["kuro"][4]
                elif dx <= 0:
                    c = P["kuro"][3]
                elif dx < half_w:
                    c = P["kuro"][2]
                else:
                    c = P["kuro"][0]
            else:
                if dx == -half_w:
                    c = P["yellow"][1]
                elif dx == -half_w + 1:
                    c = P["yellow"][5]
                elif dx <= 0:
                    c = P["yellow"][4]
                elif dx < half_w:
                    c = P["yellow"][2]
                else:
                    c = P["orange"][1]
            cv.px(x, y, c)

    # Flared Victorian brass crown + elliptical 3/4 dark opening on top
    cw = half_w + 1
    cv.hline(cx - cw + 1, cx + cw - 1, y_top, P["yellow"][4])
    cv.hline(cx - cw, cx + cw, y_top + 1, P["yellow"][5])
    cv.hline(cx - cw, cx + cw, y_top + 2, P["yellow"][3])
    cv.px(cx + cw, y_top + 1, P["yellow"][2])
    cv.px(cx + cw, y_top + 2, P["yellow"][1])
    # Dark interior bore proving 3/4 top-down camera angle
    cv.hline(cx - half_w + 1, cx + half_w - 1, y_top + 1, P["kuro"][0])
    if half_w >= 2:
        cv.px(cx - half_w, y_top + 1, P["yellow"][5])
        cv.px(cx + half_w, y_top + 1, P["yellow"][3])


# ---------------------------------------------------------------------------
# 1. sp-ogv2-locomotive.png (80x48, 5x3)
# ---------------------------------------------------------------------------
def build_locomotive(P: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(80, 48)
    draw_ground_shadow(cv, 6, 77, 41, 45, P)

    # Far-side undercarriage & far-wheel silhouettes for 3/4 chassis width
    cv.rect(11, 33, 66, 40, P["kuro"][0])
    cv.rect(14, 34, 62, 38, P["kuro"][1])

    # Rear tender coupler on left
    cv.rect(2, 34, 6, 36, P["kuro"][2])
    cv.hline(2, 5, 34, P["steel"][4])
    cv.vline(2, 33, 37, P["red"][2])
    cv.px(2, 34, P["red"][4])

    # --- 3/4 Cylindrical Boiler + Front Riveted Smokebox (x=27..71, y=11..27) ---
    # Notice: y=11..21 (11px) is the sunlit curved 3/4 TOP of the boiler!
    for x in range(27, 71):
        is_smokebox = x >= 58
        for y in range(11, 28):
            # Slight cylindrical curve at front/back transitions
            if is_smokebox:
                if y == 11:
                    c = P["kuro"][1]
                elif y == 12:
                    c = P["steel"][3]
                elif y in (13, 14):
                    c = P["kuro"][5] if (x + y) % 5 != 0 else P["steel"][4]
                elif y in (15, 16):
                    c = P["kuro"][4]
                elif y in (17, 18, 19):
                    c = P["kuro"][3]
                elif y in (20, 21, 22):
                    c = P["kuro"][2]
                elif y in (23, 24, 25):
                    c = P["kuro"][1]
                else:
                    c = P["kuro"][0]
            else:
                # Grand Victorian Dark-Emerald Enamel Boiler
                if y == 11:
                    c = P["green"][0]
                elif y == 12:
                    c = P["midori"][4]
                elif y == 13:
                    c = P["green"][4]
                elif y == 14:
                    c = P["green"][3]
                elif y in (15, 16):
                    c = P["midori"][3] if y == 15 else P["green"][2]
                elif y in (17, 18, 19):
                    c = P["green"][2]
                elif y in (20, 21, 22):
                    c = P["green"][1]
                elif y in (23, 24, 25):
                    c = P["midori"][1]
                else:
                    c = P["green"][0]
            cv.px(x, y, c)

    # Rivet seam between emerald boiler and iron smokebox
    for y in range(12, 27, 2):
        cv.px(58, y, P["steel"][4] if y < 18 else P["kuro"][3])
        cv.px(65, y, P["steel"][3] if y < 18 else P["kuro"][2])

    # 3 Curved Gleaming Brass Boiler Bands wrapping in 3/4 perspective
    for bx in (35, 46, 55):
        for y in range(11, 27):
            curve_dx = 1 if 15 <= y <= 22 else 0
            x = bx + curve_dx
            if y == 11:
                bc = P["yellow"][1]
            elif y in (12, 13):
                bc = P["cream"][6] if y == 13 else P["yellow"][5]
            elif y in (14, 15, 16):
                bc = P["yellow"][4]
            elif y in (17, 18, 19, 20):
                bc = P["yellow"][3]
            elif y in (21, 22, 23):
                bc = P["yellow"][2]
            else:
                bc = P["yellow"][0]
            cv.px(x, y, bc)
            cv.px(x + 1, y, P["yellow"][2] if y < 19 else P["yellow"][0])

    # 3/4 Foreshortened Smokebox Dished Front Door (x=67..73, y=12..26)
    cv.oval(69.5, 19.0, 3.2, 7.0, P["kuro"][1])
    cv.oval(70.0, 19.0, 2.6, 6.2, P["kuro"][3])
    cv.oval(70.2, 18.5, 1.8, 4.8, P["kuro"][4])
    # Brass central dog-wheel latch & hinges on front smokebox door
    cv.hline(67, 70, 16, P["steel"][4])
    cv.hline(67, 70, 22, P["steel"][3])
    cv.rect(70, 18, 71, 20, P["yellow"][4])
    cv.px(70, 19, P["cream"][6])

    # Victorian Brass Headlamp mounted ahead of smokebox top-front (x=70..75, y=11..16)
    cv.rect(70, 12, 74, 16, P["yellow"][3])
    cv.hline(70, 74, 11, P["yellow"][5])
    cv.hline(70, 74, 16, P["yellow"][1])
    cv.vline(74, 12, 15, P["yellow"][5])
    cv.vline(75, 12, 15, P["cream"][6])
    cv.px(75, 15, P["yellow"][4])

    # --- Elevated 3/4 Boiler Top Fixtures (seated INSIDE boiler top plane!) ---
    # 1) Grand Brass Steam Dome (x=38..45, y=4..14)
    cv.oval(41.5, 13.0, 4.2, 1.8, P["yellow"][1])
    cv.oval(41.5, 12.4, 3.8, 1.5, P["yellow"][3])
    for y in range(6, 13):
        hw = 3 if y >= 7 else 2
        for x in range(42 - hw, 42 + hw):
            dx = x - 41.5
            if dx < -1.2:
                c = P["yellow"][2]
            elif dx < 0.4:
                c = P["yellow"][5] if y <= 8 else P["yellow"][4]
            elif dx < 1.8:
                c = P["yellow"][3]
            else:
                c = P["yellow"][1]
            cv.px(x, y, c)
    cv.hline(40, 43, 5, P["yellow"][5])
    cv.hline(41, 42, 4, P["cream"][6])
    cv.px(40, 6, P["cream"][6])

    # 2) Brass Sand Dome & Twin Whistle Valves (x=49..54, y=6..14)
    cv.oval(51.5, 13.0, 3.0, 1.5, P["yellow"][1])
    cv.rect(49, 8, 53, 12, P["yellow"][3])
    cv.vline(50, 7, 12, P["yellow"][5])
    cv.hline(50, 52, 7, P["yellow"][5])
    cv.vline(53, 8, 12, P["yellow"][1])
    # Brass steam whistle beside dome
    cv.vline(32, 8, 12, P["yellow"][4])
    cv.px(32, 7, P["cream"][6])

    # 3) Tall Flared Victorian Smokestack (cx=64, y=2..13)
    draw_brass_chimney(cv, 64, 2, 13, 2, P, iron_shaft=True)

    # Polished brass handrail running along boiler side
    cv.hline(29, 65, 19, P["yellow"][4])
    for sx in (31, 41, 51, 62):
        cv.px(sx, 20, P["yellow"][2])

    # --- 3/4 Angled Engineer's Cab (x=4..30, y=5..34) ---
    # Wide 3/4 Cab Roof seen from above (y=6..18, 13px tall top surface!)
    cab_roof = [(4, 8), (27, 8), (30, 18), (6, 18)]
    cv.poly_scan(cab_roof, P["kuro"][3])
    for y in range(8, 18):
        shift = (y - 8) * 2 // 10
        x_l = 4 + shift
        x_r = 27 + shift
        if y == 8:
            rc = P["kuro"][1]
        elif y in (9, 10):
            rc = P["midori"][4]
        elif y in (11, 12, 13):
            rc = P["midori"][3]
        elif y in (14, 15):
            rc = P["midori"][2]
        else:
            rc = P["green"][1]
        cv.hline(x_l, x_r, y, rc)
        # Longitudinal weatherboard rib lines on cab roof
        if y in (11, 14):
            cv.hline(x_l + 1, x_r - 1, y, P["midori"][4] if y == 11 else P["green"][2])
        cv.px(x_l, y, P["green"][0])
        cv.px(x_r, y, P["yellow"][3])

    # Raised 3/4 Cab Roof Vent Hatch (x=12..22, y=5..10)
    cv.rect(12, 6, 22, 9, P["midori"][4])
    cv.hline(12, 22, 5, P["green"][0])
    cv.hline(13, 21, 6, P["green"][4])
    cv.hline(12, 22, 10, P["green"][1])
    # Gleaming brass cab roof cornice gutter
    cv.hline(6, 30, 18, P["yellow"][4])
    cv.hline(6, 30, 19, P["yellow"][2])

    # Cab Walls (x=5..29, y=19..34)
    cv.rect(5, 19, 28, 34, P["green"][2])
    cv.vline(5, 19, 34, P["green"][0])
    cv.vline(28, 19, 34, P["green"][1])
    cv.hline(5, 28, 34, P["green"][0])
    # Open rear cab entry arch (x=6..9, y=21..32) showing warm firebox glow
    cv.rect(6, 21, 8, 32, P["kuro"][1])
    cv.rect(7, 25, 8, 31, P["orange"][3])
    cv.px(8, 27, P["yellow"][4])
    cv.px(8, 28, P["orange"][4])
    cv.vline(6, 20, 33, P["yellow"][4])  # Brass grab handrail

    # Gold pinstripe panel border on cab
    cv.box(10, 20, 27, 32, P["yellow"][3])
    cv.hline(10, 27, 20, P["yellow"][4])
    # Two warm glowing arched cab windows
    draw_warm_arched_window(cv, 11, 21, 17, 27, P, mullion=False)
    draw_warm_arched_window(cv, 20, 21, 26, 27, P, mullion=False)
    # Brass number plaque on lower cab waist
    cv.rect(15, 29, 22, 31, P["red"][2])
    cv.box(15, 29, 22, 31, P["yellow"][4])
    cv.px(17, 30, P["cream"][6])
    cv.px(20, 30, P["cream"][6])

    # --- 3/4 Running Board / Footplate Walkway (x=8..72, y=26..29) ---
    cv.rect(28, 26, 72, 27, P["steel"][4])
    cv.hline(28, 72, 26, P["steel"][5])
    cv.hline(8, 72, 28, P["yellow"][4])  # Brass safety edge
    cv.hline(8, 72, 29, P["red"][2])     # Crimson chassis valence

    # --- Crimson Spoked Driving Wheels, Cylinders, Rods & 3/4 Cowcatcher ---
    # Rear trailing wheel
    draw_spoked_wheel(
        cv, 13, 38, 4, P=P,
        spoke_dark=P["red"][2], spoke_light=P["red"][4],
        hub_col=P["yellow"][3], hub_hi=P["yellow"][5],
    )
    # Grand Crimson Driving Wheels (r=6)
    for wcx in (28, 42):
        # Emerald splasher fender arch above top of big wheel
        cv.oval(wcx, 31, 6.5, 3.0, P["yellow"][3])
        cv.oval(wcx, 31.5, 5.5, 2.3, P["green"][2])
        draw_spoked_wheel(
            cv, wcx, 36, 6, P=P,
            spoke_dark=P["red"][2], spoke_light=P["red"][4],
            hub_col=P["yellow"][3], hub_hi=P["cream"][6],
        )

    # Front pilot truck wheels (r=4)
    for pcx in (56, 65):
        draw_spoked_wheel(
            cv, pcx, 39, 4, P=P,
            spoke_dark=P["red"][1], spoke_light=P["red"][3],
            hub_col=P["steel"][4], hub_hi=P["steel"][6],
        )

    # Horizontal Steam Cylinder Chest (x=49..59, y=32..38)
    cv.rect(49, 32, 59, 38, P["green"][1])
    cv.hline(49, 59, 32, P["green"][3])
    cv.hline(49, 59, 38, P["green"][0])
    cv.vline(50, 32, 38, P["yellow"][4])
    cv.vline(58, 32, 38, P["yellow"][3])
    cv.rect(52, 34, 56, 36, P["green"][2])

    # Gleaming Steel Coupling & Connecting Rods + Valve Gear
    cv.hline(26, 49, 36, P["steel"][6])
    cv.hline(26, 49, 37, P["steel"][3])
    cv.line(39, 34, 49, 34, P["steel"][5])  # Upper eccentric valve rod
    cv.rect(27, 35, 29, 37, P["yellow"][4])
    cv.rect(41, 35, 43, 37, P["yellow"][4])

    # Crimson Front Buffer Beam + 3/4 Angled Iron & Brass Cowcatcher (x=67..78, y=28..41)
    cv.rect(67, 28, 74, 31, P["red"][3])
    cv.hline(67, 74, 28, P["red"][4])
    cv.hline(67, 74, 31, P["red"][1])
    cv.px(69, 29, P["yellow"][5])
    cv.px(73, 29, P["yellow"][4])

    # 3/4 wedge cowcatcher bars sweeping forward-right to point at (78, 40)
    cv.poly_scan([(68, 32), (73, 32), (78, 40), (69, 41)], P["kuro"][1])
    for sx, ex in ((69, 71), (71, 74), (73, 77)):
        cv.line(sx, 32, ex, 40, P["steel"][4])
    cv.line(73, 32, 78, 40, P["yellow"][4])
    cv.hline(69, 78, 40, P["steel"][5])
    cv.hline(69, 77, 41, P["kuro"][2])

    return cv


# ---------------------------------------------------------------------------
# 2. sp-ogv2-coach.png (64x48, 4x3)
# ---------------------------------------------------------------------------
def build_coach(P: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(64, 48)
    draw_ground_shadow(cv, 4, 61, 41, 45, P)

    # Underbody dark chassis & far-side wheel silhouettes
    cv.rect(9, 35, 55, 40, P["kuro"][0])
    cv.rect(27, 36, 36, 40, P["kuro"][2])  # Central brake cylinder
    cv.hline(28, 35, 37, P["yellow"][3])

    # --- Clerestory Arched Roof Top (y=4..20, 17px tall = 38% of coach height!) ---
    # Main barrel-arched roof deck seen from 3/4 above (x=5..59, y=9..20)
    roof_poly = [(5, 10), (56, 10), (59, 19), (6, 19)]
    cv.poly_scan(roof_poly, P["ibushi"][3])
    for y in range(9, 20):
        shift = (y - 9) * 3 // 10
        xl = 5 + (1 if y == 9 else 0)
        xr = 56 + shift
        if y == 9:
            rc = P["ibushi"][1]
        elif y in (10, 11):
            rc = P["ibushi"][6]
        elif y in (12, 13):
            rc = P["ibushi"][5]
        elif y in (14, 15, 16):
            rc = P["ibushi"][4]
        elif y in (17, 18):
            rc = P["ibushi"][3]
        else:
            rc = P["ibushi"][2]
        cv.hline(xl, xr, y, rc)
        cv.px(xl, y, P["ibushi"][1])
        cv.px(xr, y, P["ibushi"][1])

    # Subtle transverse roof canvas seam ribs across the 3/4 deck
    for rx in range(13, 53, 8):
        for y in range(10, 19):
            sx = rx + (y - 10) // 4
            cv.px(sx, y, P["ibushi"][2] if y >= 15 else P["ibushi"][4])

    # Raised Central Clerestory Monitor Roof (x=10..53, y=4..12)
    cv.rect(10, 5, 52, 9, P["ibushi"][5])
    cv.hline(11, 51, 4, P["ibushi"][1])
    cv.hline(11, 51, 5, P["ibushi"][6])
    cv.hline(10, 52, 8, P["ibushi"][4])
    cv.vline(10, 5, 11, P["ibushi"][1])
    cv.vline(52, 5, 11, P["ibushi"][2])
    # Clerestory front mahogany ledge with warm glowing transom strip (y=9..11)
    cv.rect(10, 9, 52, 11, P["maple"][1])
    cv.hline(10, 52, 9, P["yellow"][3])
    for tx in range(13, 50, 5):
        cv.hline(tx, tx + 2, 10, P["yellow"][5])
        cv.px(tx + 1, 10, P["cream"][6])
    # 4 Brass Roof Ventilators along clerestory top
    for vx in (16, 26, 36, 46):
        cv.rect(vx - 1, 4, vx + 1, 6, P["yellow"][3])
        cv.hline(vx - 1, vx + 1, 4, P["yellow"][5])
        cv.px(vx, 4, P["cream"][6])
        cv.px(vx + 1, 6, P["yellow"][1])

    # Ornate Gilded Brass Cornice Gutter along roof edge (y=20)
    cv.hline(6, 59, 20, P["yellow"][4])
    cv.hline(54, 59, 20, P["yellow"][2])

    # --- Victorian Burgundy & Gold Coach Body (x=9..55, y=21..36) ---
    # Front Facade (x=9..51)
    cv.rect(9, 21, 51, 36, P["maple"][2])
    cv.hline(9, 51, 21, P["maple"][3])
    cv.hline(9, 51, 36, P["maple"][0])
    cv.vline(9, 21, 36, P["maple"][0])

    # 4 Warm Lit Arched Brass-Framed Passenger Windows
    for wx in (11, 21, 31, 41):
        draw_warm_arched_window(
            cv, wx, 22, wx + 7, 29, P,
            curtain=P["red"][2], mullion=True,
        )

    # Gold Waist Molding & Gilded Lower Panels (y=30..35)
    cv.hline(9, 51, 30, P["yellow"][4])
    cv.rect(10, 31, 50, 35, P["maple"][1])
    for px0, px1 in ((11, 25), (35, 49)):
        cv.box(px0, 31, px1, 35, P["yellow"][3])
        cv.hline(px0 + 1, px1 - 1, 31, P["yellow"][4])
        cv.rect(px0 + 1, 32, px1 - 1, 34, P["red"][1])
    # Central Victorian Royal Brass Crest Emblem
    cv.rect(28, 31, 32, 35, P["yellow"][3])
    cv.rect(29, 32, 31, 34, P["yellow"][5])
    cv.px(30, 33, P["cream"][6])

    # 3/4 Foreshortened Right End Wall (x=51..55, y=21..36) showing vestibule door!
    cv.rect(51, 21, 55, 36, P["maple"][1])
    cv.vline(51, 21, 36, P["yellow"][2])
    cv.vline(55, 21, 36, P["maple"][0])
    cv.rect(52, 23, 54, 34, P["wood"][2])  # Mahogany end door
    cv.rect(53, 24, 54, 28, P["yellow"][4])  # Lit oval door glass
    cv.px(53, 25, P["cream"][6])

    # --- Open End Balconies / Vestibule Platforms (Left x=2..8, Right x=55..61) ---
    # Left 3/4 balcony deck & wrought-iron/brass railing
    cv.rect(3, 31, 8, 35, P["wood"][3])
    cv.hline(3, 8, 31, P["wood"][5])
    cv.hline(3, 8, 35, P["wood"][1])
    cv.vline(5, 19, 31, P["yellow"][3])  # Canopy stanchion
    cv.hline(3, 8, 26, P["yellow"][4])   # Brass top rail
    for bx in (3, 5, 7):
        cv.vline(bx, 27, 31, P["kuro"][1])
    cv.rect(4, 36, 8, 38, P["wood"][2])  # Boarding steps
    cv.hline(4, 7, 37, P["steel"][4])
    # Left coupling buffer
    cv.rect(1, 34, 3, 36, P["red"][2])
    cv.px(1, 34, P["red"][4])

    # Right 3/4 balcony deck & railing (wider 3/4 view on facing end!)
    cv.rect(55, 30, 61, 35, P["wood"][3])
    cv.hline(56, 61, 30, P["wood"][5])
    cv.hline(55, 60, 32, P["wood"][4])
    cv.hline(55, 61, 35, P["wood"][1])
    cv.vline(59, 20, 31, P["yellow"][4])  # Front-right brass stanchion
    cv.vline(56, 20, 30, P["yellow"][2])  # Back-right brass stanchion
    cv.hline(55, 61, 26, P["yellow"][4])  # Brass handrail
    for bx in (56, 58, 60):
        cv.vline(bx, 27, 31, P["kuro"][1])
    cv.rect(55, 36, 59, 39, P["wood"][2])  # Stepped entry stairs
    cv.hline(55, 58, 37, P["steel"][4])
    cv.hline(56, 59, 39, P["steel"][3])
    # Right coupling buffer
    cv.rect(60, 34, 62, 36, P["red"][2])
    cv.px(62, 34, P["red"][4])

    # --- Twin 2-Axle Wheel Bogies (y=35..43) ---
    for b_left, b_right in ((13, 22), (40, 49)):
        draw_spoked_wheel(
            cv, b_left, 39, 4, P=P,
            spoke_dark=P["steel"][2], spoke_light=P["steel"][4],
            hub_col=P["yellow"][3], hub_hi=P["yellow"][5],
        )
        draw_spoked_wheel(
            cv, b_right, 39, 4, P=P,
            spoke_dark=P["steel"][2], spoke_light=P["steel"][4],
            hub_col=P["yellow"][3], hub_hi=P["yellow"][5],
        )
        # Bogie equalizer beam & brass axle journal boxes
        cv.hline(b_left - 2, b_right + 2, 37, P["kuro"][3])
        cv.hline(b_left - 1, b_right + 1, 38, P["steel"][2])
        cv.rect(b_left - 1, 38, b_left, 39, P["yellow"][4])
        cv.rect(b_right, 38, b_right + 1, 39, P["yellow"][4])

    return cv


# ---------------------------------------------------------------------------
# 3. sp-ogv2-tender.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_tender(P: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(48, 48)
    draw_ground_shadow(cv, 4, 45, 41, 45, P)

    # Dark undercarriage & couplers
    cv.rect(8, 34, 40, 40, P["kuro"][0])
    cv.rect(2, 34, 5, 36, P["red"][2])
    cv.px(2, 34, P["red"][4])
    cv.rect(43, 34, 46, 36, P["red"][2])
    cv.px(45, 34, P["red"][4])

    # --- Open 3/4 Hopper & Rear Water-Tank Deck Seen From Above (x=5..43, y=5..22) ---
    # 18px tall top structure (~43% of car height) proving unmistakable 3/4 view!
    deck_poly = [(5, 9), (40, 9), (43, 21), (6, 21)]
    cv.poly_scan(deck_poly, P["midori"][3])

    # Rear left flat water-tank deck (x=5..14, y=9..21)
    for y in range(9, 22):
        cv.hline(5 + (1 if y >= 17 else 0), 14, y, P["midori"][3] if y < 16 else P["green"][2])
    cv.hline(5, 40, 8, P["green"][0])
    cv.hline(5, 40, 9, P["yellow"][4])  # Far/north brass rail trim
    cv.hline(5, 13, 7, P["yellow"][4])  # Rear water-deck safety rail
    cv.vline(6, 7, 10, P["yellow"][3])
    cv.vline(12, 7, 10, P["yellow"][3])
    # 3/4 Elliptical Brass Water-Fill Hatch Lid on rear deck
    cv.oval(9.5, 15.0, 2.8, 2.2, P["green"][0])
    cv.oval(9.5, 14.6, 2.4, 1.8, P["yellow"][3])
    cv.hline(8, 10, 14, P["yellow"][5])
    cv.px(9, 14, P["cream"][6])

    # Sunken Riveted Iron Hopper Interior Walls before coal heap
    cv.rect(13, 10, 40, 20, P["kuro"][1])
    cv.hline(13, 40, 10, P["steel"][3])
    cv.vline(13, 10, 20, P["steel"][2])

    # Heaped Glistening Faceted Dark Coal Mound rising above hopper (x=14..39, y=5..20)
    top_prof: dict[int, int] = {}
    bot_prof: dict[int, int] = {}
    for x in range(14, 40):
        # Natural twin-peaked coal mound peaking at y=5..6
        dist1 = abs(x - 23)
        dist2 = abs(x - 32)
        h_off = min(dist1 * 0.55, dist2 * 0.5 + 0.5)
        top_prof[x] = max(5, min(12, int(round(5.0 + h_off))))
        bot_prof[x] = 20
    fill_faceted_coal(cv, 14, 39, top_prof, bot_prof, P, seed=103)

    # Fireman's wooden-handled iron coal shovel resting diagonally on coal heap
    cv.line(15, 12, 20, 16, P["cedar"][5])
    cv.px(15, 11, P["cedar"][3])
    cv.rect(20, 16, 22, 18, P["steel"][4])
    cv.px(21, 16, P["steel"][6])

    # Near/south Flared Brass Hopper Rail Trim (y=20..22) & 3/4 Right Lip
    cv.hline(6, 43, 21, P["yellow"][5])
    cv.hline(6, 43, 22, P["yellow"][3])
    cv.line(40, 9, 43, 21, P["yellow"][4])
    cv.line(39, 10, 42, 21, P["green"][3])

    # --- Dark-Emerald & Riveted Iron Side Body + 3/4 Right End Wall (y=23..36) ---
    cv.rect(6, 23, 38, 35, P["green"][2])
    cv.hline(6, 38, 23, P["green"][3])
    cv.hline(6, 38, 34, P["green"][1])
    cv.hline(6, 43, 35, P["kuro"][2])
    cv.hline(6, 43, 36, P["kuro"][1])
    cv.vline(6, 21, 35, P["green"][0])

    # Gold gilt panel framing + vertical steel rivet seams
    cv.box(8, 24, 36, 33, P["yellow"][3])
    cv.hline(9, 35, 24, P["yellow"][4])
    for rx in (18, 27):
        cv.vline(rx, 25, 32, P["green"][1])
        for ry in range(25, 33, 2):
            cv.px(rx + 1, ry, P["yellow"][3])

    # 3/4 Foreshortened Right Coal-Gate End Bulkhead (x=39..43, y=21..35)
    cv.rect(39, 22, 43, 35, P["green"][1])
    cv.vline(39, 22, 35, P["yellow"][2])
    cv.vline(43, 21, 35, P["green"][0])
    # Iron coal-chute door & corner ladder rungs
    cv.rect(40, 25, 42, 33, P["kuro"][2])
    cv.hline(40, 42, 25, P["steel"][4])
    for ly in (23, 26, 29, 32):
        cv.hline(42, 43, ly, P["steel"][5])

    # --- 3 Heavy Spoked Iron/Crimson Wheels (y=35..43) ---
    for wcx in (12, 24, 36):
        draw_spoked_wheel(
            cv, wcx, 39, 4, P=P,
            spoke_dark=P["red"][2], spoke_light=P["red"][4],
            hub_col=P["yellow"][3], hub_hi=P["yellow"][5],
        )
        # Leaf spring hanger above axle
        cv.hline(wcx - 3, wcx + 3, 36, P["steel"][3])
        cv.rect(wcx - 1, 37, wcx + 1, 38, P["yellow"][4])

    return cv


# ---------------------------------------------------------------------------
# 4. sp-ogv2-steam-tram.png (64x48, 4x3)
# ---------------------------------------------------------------------------
def build_steam_tram(P: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(64, 48)
    draw_ground_shadow(cv, 4, 60, 41, 45, P)

    # --- Curved 3/4 Cream-and-Brass Roof Top (x=6..57, y=7..20, 14px = 35% height!) ---
    roof_poly = [(7, 8), (54, 8), (57, 19), (6, 19)]
    cv.poly_scan(roof_poly, P["cream"][4])
    for y in range(7, 20):
        shift = (y - 7) * 3 // 12
        xl = 7 - (1 if y >= 13 else 0) + (2 if y == 7 else 0)
        xr = 54 + shift - (2 if y == 7 else 0)
        if y == 7:
            rc = P["cream"][0]
        elif y in (8, 9):
            rc = P["cream"][6]
        elif y in (10, 11, 12):
            rc = P["cream"][5]
        elif y in (13, 14, 15):
            rc = P["cream"][4]
        elif y in (16, 17):
            rc = P["cream"][3]
        else:
            rc = P["cream"][2]
        cv.hline(xl, xr, y, rc)
        cv.px(xl, y, P["cream"][0])
        cv.px(xr, y, P["cream"][1])

    # Teak duckboard roof walkway slats along center of 3/4 roof deck (x=12..50, y=10..15)
    for ry in (10, 12, 14):
        cv.hline(12, 50, ry, P["cedar"][4] if ry == 10 else P["cedar"][3])
    for rx in range(14, 50, 6):
        cv.vline(rx, 10, 14, P["cedar"][2])

    # Ornate Brass Destination Board along front roof edge (x=13..49, y=17..20)
    cv.rect(13, 17, 49, 19, P["navy"][1])
    cv.box(13, 17, 49, 19, P["yellow"][4])
    cv.hline(14, 48, 17, P["yellow"][5])
    for lx in range(17, 46, 3):
        cv.px(lx, 18, P["cream"][6] if lx % 2 == 1 else P["yellow"][4])
    cv.hline(6, 58, 20, P["yellow"][3])

    # Central Brass Steam Chimney piercing center of roof (cx=31, y=2..14)
    draw_brass_chimney(cv, 31, 2, 13, 2, P, iron_shaft=False)

    # Gleaming Brass Warning Bell (x=46..50, y=5..11) + Brass Steam Whistle (x=21..23)
    cv.vline(46, 7, 11, P["kuro"][2])
    cv.vline(50, 7, 11, P["kuro"][2])
    cv.hline(46, 50, 6, P["kuro"][3])
    cv.rect(47, 7, 49, 9, P["yellow"][4])
    cv.px(48, 6, P["yellow"][5])
    cv.px(47, 7, P["cream"][6])
    cv.hline(46, 50, 10, P["yellow"][5])
    # Steam whistle left of chimney
    cv.vline(22, 6, 11, P["yellow"][4])
    cv.px(22, 5, P["cream"][6])
    cv.px(23, 8, P["yellow"][2])

    # --- Cream Upper Window Band & 5 Warm Glowing Arched Tram Windows (y=21..30) ---
    cv.rect(11, 21, 49, 30, P["cream"][5])
    cv.vline(11, 21, 30, P["cream"][1])
    cv.vline(49, 21, 30, P["cream"][2])
    for wx in (13, 20, 27, 34, 41):
        draw_warm_arched_window(cv, wx, 22, wx + 5, 29, P, mullion=False)

    # --- Left & Right Open Driver Platforms + 3/4 Curved Brass Dash ---
    # Left rear entry platform (x=4..11, y=20..41)
    cv.vline(6, 20, 34, P["yellow"][4])  # Brass canopy pole
    cv.rect(5, 31, 10, 35, P["wood"][3])
    cv.hline(5, 10, 27, P["yellow"][4])
    cv.rect(4, 28, 9, 34, P["orange"][3])
    cv.box(4, 28, 9, 34, P["yellow"][3])
    # Left entry steps descending in 3/4 view
    cv.rect(4, 35, 10, 41, P["kuro"][1])
    cv.hline(4, 9, 36, P["wood"][4])
    cv.hline(3, 9, 38, P["wood"][5])
    cv.hline(3, 9, 40, P["steel"][4])
    cv.vline(10, 25, 39, P["yellow"][5])  # Curved brass boarding grab-rail

    # Right 3/4 front driver platform & curved brass dash apron (x=49..59)
    cv.rect(49, 28, 56, 33, P["wood"][3])  # Visible 3/4 cab floor
    cv.vline(52, 23, 30, P["yellow"][4])   # Driver's brass controller column
    cv.hline(51, 53, 23, P["yellow"][5])   # Controller handwheel
    cv.vline(56, 20, 29, P["yellow"][5])   # Front-right brass canopy post
    cv.vline(53, 20, 28, P["yellow"][2])   # Far-right canopy post
    # 3/4 Curved Brass & Copper Front Apron (x=53..59, y=27..36)
    cv.poly_scan([(52, 28), (58, 27), (59, 35), (52, 36)], P["orange"][3])
    cv.vline(58, 27, 35, P["yellow"][4])
    cv.vline(59, 28, 35, P["yellow"][2])
    cv.hline(52, 58, 27, P["yellow"][5])
    # Glowing Brass Street-Tram Headlamp on front dash (x=57..61, y=29..33)
    cv.rect(57, 29, 60, 33, P["yellow"][3])
    cv.hline(57, 60, 29, P["yellow"][5])
    cv.vline(60, 30, 32, P["yellow"][5])
    cv.vline(61, 30, 32, P["cream"][6])

    # Right entry steps (x=49..56, y=35..41)
    cv.rect(49, 35, 56, 41, P["kuro"][1])
    cv.hline(50, 55, 36, P["wood"][4])
    cv.hline(50, 56, 38, P["wood"][5])
    cv.hline(51, 57, 40, P["steel"][4])
    cv.vline(49, 25, 39, P["yellow"][5])

    # --- Burnished Brass Waist & Riveted Iron Street Skirt (x=11..49, y=30..41) ---
    cv.hline(11, 49, 30, P["yellow"][5])
    cv.rect(11, 31, 49, 34, P["orange"][3])
    for px0, px1 in ((13, 23), (25, 35), (37, 47)):
        cv.box(px0, 31, px1, 34, P["yellow"][4])
        cv.hline(px0 + 1, px1 - 1, 32, P["yellow"][3])
        cv.hline(px0 + 1, px1 - 1, 33, P["orange"][2])

    # Protective Riveted Iron Valve-Gear Skirt (y=35..41) + Visible Lower Tram Wheels
    cv.rect(11, 35, 49, 41, P["steel"][2])
    cv.hline(11, 49, 35, P["yellow"][3])
    cv.hline(11, 49, 36, P["steel"][3])
    cv.hline(11, 49, 41, P["kuro"][1])
    for rx in range(13, 49, 3):
        cv.px(rx, 37, P["steel"][4])
        cv.px(rx, 40, P["kuro"][3])
    for sx in (23, 37):
        cv.vline(sx, 36, 40, P["kuro"][1])

    # Semicircular wheel cutouts in skirt showing spoked tram wheels underneath!
    for wcx in (18, 42):
        cv.oval(wcx, 40.5, 4.2, 3.2, P["kuro"][0])
        draw_spoked_wheel(
            cv, wcx, 40, 3, P=P,
            spoke_dark=P["steel"][2], spoke_light=P["steel"][5],
            hub_col=P["yellow"][4], hub_hi=P["cream"][6],
        )
        # Re-trim upper skirt arch cleanly over top of wheel
        cv.hline(wcx - 3, wcx + 3, 37, P["yellow"][3])

    return cv


# ---------------------------------------------------------------------------
# 5. sp-ogv2-canal-coal-barge.png (96x48, 6x3)
# ---------------------------------------------------------------------------
def build_canal_barge(P: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(96, 48)

    # --- Subtle Binary-Alpha Water-Edge Shadow & Canal Wake Rim (y=36..45) ---
    for y in range(36, 46):
        xl = 4 + max(0, (y - 39) * 2)
        xr = 92 - max(0, (y - 38) * 3)
        cv.hline(xl, xr, y, P["glass"][0])
        if 38 <= y <= 43:
            cv.hline(xl + 2, xr - 2, y, P["teal"][0])
    # Crisp 1px broken water-edge specular ripples at bow & stern
    cv.hline(84, 89, 41, P["glass"][2])
    cv.hline(88, 92, 39, P["glass"][3])
    cv.px(91, 39, P["glass"][5])
    cv.hline(5, 11, 42, P["glass"][2])
    cv.hline(34, 41, 44, P["glass"][1])
    cv.hline(61, 68, 44, P["glass"][1])

    # --- Wide 3/4 Riveted Iron & Timber Hull Seen From Above (x=4..92, y=12..41) ---
    # Top deck plane polygon (y=12..30, 19px wide = ~45% of total height!)
    deck_pts = [
        (6, 13), (77, 13), (86, 15), (91, 20),
        (91, 24), (85, 29), (76, 30), (5, 30), (4, 21),
    ]
    cv.poly_scan(deck_pts, P["wood"][3])

    # Plank seams & weathered oak deck shading across foredeck, stern & catwalks
    for y in range(13, 31):
        for x in range(4, 92):
            if cv.get(x, y) != CLEAR:
                if y in (13, 14):
                    c = P["steel"][4] if y == 13 else P["wood"][4]
                elif y % 3 == 0:
                    c = P["wood"][2]
                else:
                    c = P["cedar"][3] if (x + y) % 7 != 0 else P["wood"][4]
                cv.px(x, y, c)

    # Outer north (far) & bow steel gunwale coaming
    cv.line(6, 12, 77, 12, P["kuro"][1])
    cv.line(77, 12, 86, 14, P["kuro"][1])
    cv.line(86, 14, 91, 19, P["kuro"][1])
    cv.line(6, 13, 77, 13, P["steel"][4])
    cv.line(77, 13, 86, 15, P["steel"][5])

    # Riveted Iron Hull Side Elevation + Curved Blunt Canal Bow (y=21..41)
    hull_side = [
        (4, 22), (5, 30), (76, 30), (85, 29), (91, 24),
        (91, 31), (84, 37), (75, 40), (8, 40), (4, 35),
    ]
    cv.poly_scan(hull_side, P["kuro"][2])

    for x in range(4, 92):
        # Find top & bottom of hull side at column x
        ys = [y for y in range(20, 42) if cv.get(x, y) == P["kuro"][2]]
        if not ys:
            continue
        yt, yb = min(ys), max(ys)
        for y in range(yt, yb + 1):
            if y == yt:
                c = P["steel"][4] if x < 84 else P["steel"][5]  # Near gunwale steel rubbing strake
            elif y == yt + 1:
                c = P["yellow"][3] if 10 <= x <= 84 else P["steel"][3]  # Brass/ochre pinstripe
            elif y >= yb - 2:
                c = P["brick"][2] if y == yb - 2 else P["brick"][1]     # Red-lead oxide waterline belt
            elif x >= 82:
                c = P["kuro"][3] if y < yt + 5 else P["kuro"][2]        # Curved sunlit bow plates
            else:
                c = P["kuro"][2] if y < yt + 6 else P["kuro"][1]
            cv.px(x, y, c)
        cv.px(x, yb, P["kuro"][0])

    # Vertical iron hull plate seams & rivets
    for sx in range(14, 82, 11):
        for y in range(31, 39):
            if cv.get(x := sx, y) != CLEAR:
                cv.px(x, y, P["kuro"][0])
                if y % 2 == 0:
                    cv.px(x + 1, y, P["steel"][3])

    # Stern rudder & brass propeller guard on left (x=2..5, y=31..39)
    cv.rect(2, 32, 4, 38, P["wood"][2])
    cv.vline(2, 32, 38, P["kuro"][1])
    cv.hline(2, 4, 34, P["yellow"][3])

    # Twin Brass Mooring Bollards & Coiled Rope on Foredeck (x=78..88)
    cv.rect(83, 17, 86, 20, P["yellow"][3])
    cv.px(83, 16, P["yellow"][5])
    cv.px(86, 16, P["yellow"][5])
    cv.oval(80.5, 24.5, 2.5, 1.8, P["straw"][2])
    cv.oval(80.5, 24.2, 1.6, 1.1, P["straw"][4])
    # Stern brass bollard
    cv.rect(6, 23, 8, 26, P["yellow"][3])
    cv.px(6, 22, P["yellow"][5])
    cv.px(8, 22, P["yellow"][5])

    # --- Sunken Riveted Cargo Hold Heaped High with Dark Coal (x=29..73, y=8..28) ---
    # Raised riveted iron coaming walls seen in 3/4
    cv.rect(29, 14, 73, 28, P["kuro"][0])  # Deep sunken hold interior
    cv.hline(29, 73, 14, P["steel"][4])     # Far coaming top
    cv.hline(29, 73, 15, P["kuro"][3])      # Far coaming inner wall visible!
    cv.vline(29, 14, 28, P["steel"][3])
    cv.vline(73, 14, 28, P["steel"][4])

    # Twin industrial mounds of faceted glistening dark coal inside & above hold
    top_coal: dict[int, int] = {}
    bot_coal: dict[int, int] = {}
    for x in range(31, 72):
        d1 = abs(x - 42) * 0.42
        d2 = abs(x - 60) * 0.45
        y_peak = min(8.0 + d1, 9.0 + d2)
        top_coal[x] = max(8, min(16, int(round(y_peak))))
        bot_coal[x] = 27
    fill_faceted_coal(cv, 31, 71, top_coal, bot_coal, P, seed=505)

    # Near/south coaming wall overlapping front base of coal heap (proving sunken hold!)
    cv.rect(29, 26, 73, 28, P["steel"][2])
    cv.hline(29, 73, 26, P["steel"][5])
    for rx in range(31, 73, 4):
        cv.px(rx, 27, P["kuro"][4])
    # Brass corner brackets on hold coaming
    for cx_b, cy_b in ((29, 14), (72, 14), (29, 26), (72, 26)):
        cv.rect(cx_b, cy_b, cx_b + 1, cy_b + 1, P["yellow"][4])

    # 3 Hanging Timber/Rope Canal Fenders along hull side
    for fx in (37, 52, 66):
        cv.vline(fx, 29, 31, P["straw"][3])
        cv.rect(fx - 1, 32, fx + 1, 36, P["wood"][4])
        cv.vline(fx + 1, 32, 36, P["wood"][1])

    # --- Steampunk Iron & Brass Derrick Winch Crane (x=55..79, y=3..26) ---
    # Turntable gear base on deck between hold and bow
    cv.oval(75.5, 22.5, 3.5, 2.2, P["kuro"][1])
    cv.oval(75.5, 21.8, 3.0, 1.7, P["yellow"][3])
    # Vertical copper/brass steam-winch drum
    cv.rect(74, 15, 78, 21, P["orange"][3])
    cv.vline(75, 15, 21, P["yellow"][4])
    cv.hline(74, 78, 15, P["yellow"][5])
    # Brass spur gear on winch side
    cv.rect(72, 18, 74, 21, P["yellow"][4])
    cv.px(73, 19, P["kuro"][1])

    # Angled Iron Lattice Jib Boom reaching up-left over coal hold to (58, 4)
    cv.line(75, 16, 58, 4, P["kuro"][1])
    cv.line(76, 15, 59, 4, P["steel"][5])
    cv.line(76, 17, 59, 5, P["steel"][3])
    # Stay cable from mast post (76, 8) to boom tip (59, 4)
    cv.vline(76, 7, 15, P["steel"][4])
    cv.px(76, 7, P["yellow"][5])
    cv.line(76, 8, 59, 4, P["steel"][3])
    # Brass tip pulley sheave + hoist cable + open iron coal-grab bucket
    cv.rect(57, 3, 59, 5, P["yellow"][4])
    cv.px(58, 4, P["cream"][6])
    cv.vline(58, 6, 12, P["steel"][4])
    # Clamshell coal grab bucket suspended over coal
    cv.rect(55, 12, 61, 16, P["steel"][3])
    cv.hline(55, 61, 12, P["yellow"][4])
    cv.hline(56, 60, 13, P["kuro"][0])  # Coal inside bucket!
    cv.vline(55, 12, 16, P["steel"][5])
    cv.vline(61, 12, 16, P["kuro"][1])

    # --- Rear Brass-Trimmed Wheelhouse Cabin with Small Smokestack (x=9..27, y=2..28) ---
    # 3/4 Mahogany & Copper Cabin Roof clearly seen from above (x=9..27, y=8..16)
    cab_roof = [(9, 9), (24, 9), (27, 16), (10, 16)]
    cv.poly_scan(cab_roof, P["cha"][4])
    for y in range(9, 17):
        sh = (y - 9) * 3 // 7
        xl, xr = 9 + (1 if y >= 14 else 0), 24 + sh
        rc = P["cha"][6] if y == 10 else (P["cha"][5] if y <= 12 else P["cha"][3])
        if y == 9:
            rc = P["cha"][1]
        cv.hline(xl, xr, y, rc)
    cv.hline(10, 27, 16, P["yellow"][4])  # Brass roof cornice

    # Brass navigation lantern on front-right of cabin roof
    cv.rect(24, 7, 26, 10, P["yellow"][4])
    cv.px(25, 8, P["cream"][6])
    cv.px(25, 9, P["orange"][4])

    # Small Iron & Brass Cabin Smokestack (cx=13, y=2..11)
    draw_brass_chimney(cv, 13, 2, 11, 1, P, iron_shaft=True)

    # Cabin Front Wall (x=10..23, y=17..28) + 3/4 Angled Forward Bulkhead (x=23..27)
    cv.rect(10, 17, 23, 28, P["teal"][1])
    cv.vline(10, 17, 28, P["teal"][0])
    cv.hline(10, 23, 28, P["wood"][1])
    # Warm glowing brass-framed wheelhouse windows
    draw_warm_arched_window(cv, 16, 18, 22, 23, P, mullion=True)
    # Round Brass Porthole on rear cabin side
    cv.rect(11, 19, 14, 22, P["yellow"][4])
    cv.rect(12, 20, 13, 21, P["glass"][4])
    cv.px(12, 20, P["glass"][6])
    # Red-and-cream life buoy ring hung on cabin side
    cv.rect(12, 24, 15, 27, P["red"][3])
    cv.px(12, 25, P["cream"][6])
    cv.px(15, 25, P["cream"][6])
    cv.rect(13, 25, 14, 26, P["teal"][1])

    # 3/4 Foreshortened Forward Cabin Wall facing coal hold (x=23..27, y=17..28)
    cv.rect(23, 17, 27, 28, P["teal"][0])
    cv.vline(23, 17, 28, P["yellow"][3])
    cv.rect(24, 18, 26, 22, P["yellow"][4])  # Forward pilot window
    cv.px(25, 19, P["cream"][6])
    cv.px(25, 20, P["orange"][4])
    cv.rect(24, 23, 26, 27, P["wood"][2])    # Cabin door

    return cv


# ---------------------------------------------------------------------------
# 6. sp-ogv2-handcart-tools.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_handcart_tools(P: dict[str, list[Color]]) -> Canvas:
    cv = Canvas(32, 32)
    draw_ground_shadow(cv, 4, 27, 25, 29, P)

    # Far-side spoked wheel peeking slightly behind upper-right of cart axle
    draw_spoked_wheel(
        cv, 15, 20, 4, P=P,
        spoke_dark=P["wood"][1], spoke_light=P["wood"][3],
        hub_col=P["yellow"][2], hub_hi=P["yellow"][4],
    )

    # Twin 3/4 Wooden Push Handles jutting right (far handle y=10..12, near y=15..17)
    cv.line(21, 11, 28, 10, P["wood"][4])
    cv.line(21, 12, 28, 11, P["wood"][2])
    cv.rect(28, 10, 29, 11, P["yellow"][4])  # Far brass grip ferrule

    # --- Open 3/4 Timber Bed Clearly Seen From Above (x=3..23, y=6..21) ---
    # Open bed top spans y=6..18 (13px = ~48% of cart height!)
    bed_poly = [(4, 7), (20, 7), (23, 17), (5, 17)]
    cv.poly_scan(bed_poly, P["wood"][2])
    # Interior plank floor lines
    cv.hline(5, 20, 10, P["darkwood"][1])
    cv.hline(5, 21, 13, P["darkwood"][1])
    cv.hline(6, 22, 16, P["darkwood"][2])

    # Far/north wooden side rail & left tailboard seen from 3/4 above
    cv.hline(4, 20, 6, P["wood"][0])
    cv.hline(4, 20, 7, P["cedar"][5])
    cv.hline(4, 20, 8, P["wood"][3])
    cv.vline(3, 7, 19, P["wood"][0])
    cv.vline(4, 7, 19, P["cedar"][4])
    cv.vline(5, 8, 17, P["wood"][3])

    # Right 3/4 angled front board
    cv.line(20, 7, 23, 17, P["cedar"][4])
    cv.line(21, 8, 23, 19, P["wood"][2])

    # --- Engineer's Tools Packed Visibly Inside Open Timber Bed ---
    # 1) Crimson & Brass Engineer's Toolbox (x=6..11, y=7..13)
    cv.rect(6, 8, 11, 13, P["red"][2])
    cv.hline(6, 11, 7, P["red"][4])   # 3/4 sunlit top lid of toolbox
    cv.hline(6, 11, 8, P["red"][3])
    cv.hline(6, 11, 13, P["red"][0])
    cv.px(8, 7, P["yellow"][4])       # Top brass handle
    cv.px(9, 7, P["yellow"][4])
    cv.px(9, 10, P["yellow"][5])      # Front brass clasp

    # 2) Interlocking Brass Gear Cogs (x=12..17, y=8..14)
    cv.oval(14.5, 11.0, 2.6, 2.4, P["yellow"][3])
    cv.px(14, 8, P["yellow"][5])
    cv.px(12, 11, P["yellow"][5])
    cv.px(17, 11, P["yellow"][2])
    cv.px(14, 14, P["yellow"][2])
    cv.px(13, 9, P["cream"][6])       # Specular brass tooth glint
    cv.px(16, 9, P["yellow"][4])
    cv.rect(14, 10, 15, 11, P["darkwood"][1])  # Center gear bore

    # 3) Copper/Brass Long-Spout Oil Can (x=18..21, y=5..13)
    cv.vline(20, 5, 8, P["yellow"][5])         # Thin brass oil spout
    cv.px(21, 5, P["cream"][6])
    cv.rect(18, 9, 20, 13, P["orange"][4])     # Conical copper reservoir
    cv.vline(18, 9, 13, P["yellow"][5])
    cv.vline(20, 10, 13, P["orange"][2])
    cv.px(17, 10, P["yellow"][3])              # Finger loop handle

    # 4) Gleaming Steel Open-Jaw Wrench resting across foreground (x=8..17, y=14..16)
    cv.line(10, 15, 17, 14, P["steel"][6])
    cv.line(10, 16, 17, 15, P["steel"][3])
    # Open C-jaw head on left
    cv.px(8, 14, P["steel"][5])
    cv.px(9, 14, P["steel"][6])
    cv.px(8, 16, P["steel"][4])
    cv.px(9, 16, P["steel"][4])

    # Near/south Wooden Side Wall overlapping lower tool bases (x=4..23, y=17..21)
    cv.rect(4, 17, 22, 21, P["wood"][3])
    cv.hline(4, 22, 17, P["cedar"][5])  # Sunlit top rim of front plank
    cv.hline(4, 22, 19, P["wood"][2])   # Horizontal plank seam
    cv.hline(4, 22, 21, P["wood"][0])
    cv.vline(23, 17, 21, P["wood"][1])
    # Gleaming Brass Corner Brackets & Straps on wooden cart
    for bx in (4, 13, 21):
        cv.vline(bx, 17, 21, P["yellow"][4])
        cv.px(bx, 17, P["yellow"][5])
        cv.px(bx, 21, P["yellow"][1])

    # Near Wooden Push Handle & Crossbar + Curved Iron Rest Leg
    cv.line(22, 16, 29, 15, P["cedar"][5])
    cv.line(22, 17, 29, 16, P["wood"][3])
    cv.rect(29, 15, 30, 16, P["yellow"][5])  # Near brass handle ferrule
    cv.line(27, 11, 28, 15, P["wood"][3])    # Wooden handle crossbar

    # Iron rest leg under front of cart (x=20..22, y=21..26)
    cv.vline(21, 21, 26, P["steel"][3])
    cv.vline(22, 22, 26, P["kuro"][1])
    cv.hline(21, 23, 26, P["steel"][4])

    # Prominent Front Spoked Iron-Rimmed Wheel (cx=12, cy=22, r=5)
    draw_spoked_wheel(
        cv, 12, 22, 5, P=P,
        spoke_dark=P["wood"][3], spoke_light=P["cedar"][5],
        hub_col=P["yellow"][4], hub_hi=P["cream"][6],
    )

    return cv


def main() -> None:
    batch_dir = Path(__file__).resolve().parent
    repo_root = batch_dir.parents[2]
    palette_path = repo_root / "harness/object-gen-v2/palettes/fable-city.json"
    out_dir = batch_dir / "pieces"

    ramps = load_ramps(palette_path)
    targets = [
        ("sp-ogv2-locomotive.png", build_locomotive(ramps), (80, 48)),
        ("sp-ogv2-coach.png", build_coach(ramps), (64, 48)),
        ("sp-ogv2-tender.png", build_tender(ramps), (48, 48)),
        ("sp-ogv2-steam-tram.png", build_steam_tram(ramps), (64, 48)),
        ("sp-ogv2-canal-coal-barge.png", build_canal_barge(ramps), (96, 48)),
        ("sp-ogv2-handcart-tools.png", build_handcart_tools(ramps), (32, 32)),
    ]

    for filename, canvas, expected_size in targets:
        assert (canvas.w, canvas.h) == expected_size, f"{filename}: got {(canvas.w, canvas.h)}"
        out_path = out_dir / filename
        canvas.save(out_path)
        print(f"Generated {out_path.relative_to(repo_root)} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
