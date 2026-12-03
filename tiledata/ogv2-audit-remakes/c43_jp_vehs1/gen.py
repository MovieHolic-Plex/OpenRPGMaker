#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) pixel-art generator for c43_jp_vehs1.

Generates 7 Japanese city & rural (`jp_city` / `jp_inaka`) street vehicles in
elevated 3/4 RPG top-down perspective (broad 30-40% top roof/hood/cargo planes,
sloped 3/4 windshields & cab fronts, shaded side panels, clean material-tinted
dark-slate outlines, horizontal wheel baselines, and grounded contact shadows),
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(pv=0, av=0, zero #000000):

  1. jp-ogv2-prop-bus.png            (144x64, 9x4) — Tokyo Toei Bus facing LEFT
  2. jp-ogv2-prop-ad-truck.png       (96x64,  6x4) — Akihabara/Shibuya LED ad-truck facing LEFT
  3. jp-ogv2-prop-van-white.png      (80x48,  5x3) — Japanese HiAce white van facing LEFT
  4. jp-ogv2-prop-van-silver-r.png   (80x48,  5x3) — Japanese HiAce silver van facing RIGHT
  5. jp-ogv2-inaka-keitora-white.png (64x48,  4x3) — Rural white kei-truck facing RIGHT
  6. jp-ogv2-inaka-red-tractor.png   (64x64,  4x4) — Rural red Kubota-style tractor facing RIGHT
  7. jp-ogv2-prop-ricksha-cart.png   (64x32,  4x2) — Asakusa jinrikisha rickshaw cart
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

from PIL import Image

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> tuple[dict[str, list[Color]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[Color] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    return R[ramp][idx]


class Canvas:
    """Strict palette-locked, binary-alpha RGBA pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[Color] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, c: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is None or c[3] == 0:
                self.buf[y * self.w + x] = CLEAR
            else:
                rgb = c[:3]
                if rgb not in ALLOWED_RGB or rgb == (0, 0, 0):
                    raise ValueError(f"Illegal color {c}")
                self.buf[y * self.w + x] = (rgb[0], rgb[1], rgb[2], 255)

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
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def rrect(self, x0: int, y0: int, x1: int, y1: int, c: Color, cut: int = 1) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            self.hline(x0 + inset, x1 - inset, y, c)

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

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out_path = OUT_DIR / filename
        for p in self.buf:
            assert p[3] in (0, 255), f"Non-binary alpha {p}"
            if p[3] == 255:
                assert p[:3] != (0, 0, 0) and p[:3] in ALLOWED_RGB, f"Forbidden color {p}"
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(out_path)
        return out_path


# =============================================================================
# Shared 3/4 Perspective Geometry, Glass, Roof & Wheel Craft Helpers
# =============================================================================
def dy_step(u: int, dx_d: int, dy_d: int) -> int:
    """Northward (-y) foreshortening shift for depth column u in 0..dx_d."""
    if dx_d <= 0:
        return 0
    return (u * dy_d + dx_d // 2) // dx_d


def ux_for_dy(dy: int, dx_d: int, dy_d: int) -> int:
    """Horizontal depth shift for roof row dy in 0..dy_d."""
    if dy_d <= 0:
        return 0
    return (dy * dx_d + dy_d // 2) // dy_d


def draw_shadow_west(
    cv: Canvas,
    x_f_nose: int,
    x_r: int,
    y_bot: int,
    dx_d: int,
    dy_d: int,
    sh_h: int = 5,
) -> None:
    """Grounded 2-tone contact shadow for a WEST (left) facing 3/4 vehicle."""
    for sy in range(0, sh_h + 1):
        y = y_bot + sy
        inl = 2 if sy == sh_h else (1 if sy == sh_h - 1 else 0)
        inr = 3 if sy == sh_h else (1 if sy == sh_h - 1 else 0)
        outer = C("asphalt", 1) if sy == sh_h else C("asphalt", 0)
        cv.hline(x_f_nose - 1 + inl, x_r - 1 - inr, y, outer)
        if sy < sh_h - 1:
            cv.hline(x_f_nose + 1 + inl, x_r - 3 - inr, y, C("kuro", 0))

    # 3/4 wedge under the receding West front bumper
    for u in range(0, dx_d + 1):
        yb = y_bot - dy_step(u, dx_d, dy_d)
        for sy in range(1, sh_h + 1):
            col = C("asphalt", 0) if sy >= sh_h - 1 or u >= dx_d - 1 else C("kuro", 0)
            cv.px(x_f_nose - u, yb + sy, col)
            if sy < sh_h:
                cv.px(x_f_nose - u - 1, yb + sy, C("asphalt", 0))


def draw_shadow_east(
    cv: Canvas,
    x_l: int,
    x_r_nose: int,
    y_bot: int,
    dx_d: int,
    dy_d: int,
    sh_h: int = 5,
) -> None:
    """Grounded 2-tone contact shadow for an EAST (right) facing 3/4 vehicle."""
    for sy in range(0, sh_h + 1):
        y = y_bot + sy
        inl = 3 if sy == sh_h else (1 if sy == sh_h - 1 else 0)
        inr = 2 if sy == sh_h else (1 if sy == sh_h - 1 else 0)
        outer = C("asphalt", 1) if sy == sh_h else C("asphalt", 0)
        cv.hline(x_l + 2 + inl, x_r_nose + 1 - inr, y, outer)
        if sy < sh_h - 1:
            cv.hline(x_l + 4 + inl, x_r_nose - 1 - inr, y, C("kuro", 0))

    for u in range(0, dx_d + 1):
        yb = y_bot - dy_step(u, dx_d, dy_d)
        for sy in range(1, sh_h + 1):
            col = C("asphalt", 0) if sy >= sh_h - 1 or u >= dx_d - 1 else C("kuro", 0)
            cv.px(x_r_nose + u, yb + sy, col)
            if sy < sh_h:
                cv.px(x_r_nose + u + 1, yb + sy, C("asphalt", 0))


def tint_glass_px(cv: Canvas, x: int, y: int, phase: int = 0, dark_bias: bool = False) -> None:
    """Crisp diagonal sky-sheen reflection on tinted vehicle glass."""
    d = (x + y * 2 + phase) % 13
    if d == 0:
        c = C("glass", 6) if not dark_bias else C("glass", 4)
    elif d in (1, 2):
        c = C("glass", 4) if not dark_bias else C("glass", 3)
    elif d in (4, 5):
        c = C("glass", 3) if not dark_bias else C("glass", 2)
    elif d in (8, 9):
        c = C("glass", 2)
    else:
        c = C("glass", 1) if not dark_bias else C("glass", 0)
    cv.px(x, y, c)


def draw_window_bay(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    phase: int = 0,
    transom: bool = False,
    sliding_mullion: bool = False,
    hand_straps: bool = False,
    frame_col: Color | None = None,
) -> None:
    """Recessed dark-slate framed window bay with diagonal sky sheen & interior details."""
    fr = frame_col if frame_col is not None else C("kuro", 1)
    cv.box(x0, y0, x1, y1, fr)
    cv.hline(x0 + 1, x1 - 1, y1, C("kuro", 2))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            tint_glass_px(cv, x, y, phase=phase, dark_bias=(y > (y0 + y1) // 2))

    if transom and (y1 - y0) >= 7:
        ty = y0 + 3
        cv.hline(x0 + 1, x1 - 1, ty, fr)

    if sliding_mullion and (x1 - x0) >= 6:
        mx = (x0 + x1) // 2
        cv.vline(mx, y0 + 1, y1 - 1, fr)

    if hand_straps and (y1 - y0) >= 6:
        for sx in range(x0 + 2, x1 - 1, 3):
            cv.px(sx, y0 + 4 if transom else y0 + 2, C("yellow", 4))


def draw_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    alloy: bool = False,
    white_rim: bool = False,
) -> None:
    """Deep-set 3/4 rubber tire with dark-slate arch & metallic multi-lug hub."""
    # Recessed wheel well arch
    for dy in range(-ry - 1, 2):
        for dx in range(-rx - 1, rx + 2):
            d = (dx * dx) / ((rx + 1.25) ** 2) + (dy * dy) / ((ry + 1.25) ** 2)
            if d <= 1.0:
                cv.px(cx + dx, cy + dy, C("kuro", 0) if dy >= -ry + 1 else C("kuro", 1))

    # Tire ring + hub
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx * dx) / ((rx + 0.35) ** 2) + (dy * dy) / ((ry + 0.35) ** 2)
            if d <= 1.0:
                if d > 0.44:
                    if dy < 0 and dx <= 1:
                        col = C("kuro", 3)
                    elif dx < 0 and dy <= 1:
                        col = C("kuro", 2)
                    else:
                        col = C("kuro", 1)
                else:
                    if dx == 0 and dy == 0:
                        col = C("kuro", 2)
                    elif white_rim:
                        col = C("white", 6) if (dx <= 0 and dy <= 0) else C("coolwhite", 4)
                    elif alloy:
                        col = C("coolwhite", 5) if (dx <= 0 and dy <= 0) else (
                            C("steel", 5) if dx + dy <= 1 else C("steel", 3)
                        )
                    else:
                        col = C("steel", 5) if (dx <= 0 and dy <= 0) else (
                            C("steel", 4) if dx + dy <= 1 else C("steel", 2)
                        )
                cv.px(cx + dx, cy + dy, col)


def draw_roof_slab_34(
    cv: Canvas,
    x_near_l: int,
    x_near_r: int,
    y_rn: int,
    dx_d: int,
    dy_d: int,
    *,
    facing_east: bool,
    mode: str = "white",
    rib_xs: tuple[int, ...] = (),
    round_ends: bool = True,
) -> None:
    """Render a broad, sunlit 3/4 roof deck (30-40% of vehicle height) with clean slate rims."""
    sign = 1 if facing_east else -1
    for dy in range(0, dy_d + 1):
        y = y_rn - dy
        sx = sign * ux_for_dy(dy, dx_d, dy_d)
        xl = x_near_l + sx
        xr = x_near_r + sx
        if round_ends and dy in (0, dy_d):
            xl += 1
            xr -= 1

        t = dy / max(1, dy_d)
        if mode == "toei_white":
            if dy == dy_d:
                col = C("coolwhite", 1)
            elif dy == dy_d - 1:
                col = C("white", 6)
            elif dy == 0:
                col = C("cream", 6)
            elif t > 0.58:
                col = C("white", 6)
            elif t > 0.25:
                col = C("white", 5)
            else:
                col = C("coolwhite", 4)
            edge_l, edge_r = C("coolwhite", 1), C("coolwhite", 1)
            rib_c = C("coolwhite", 3)
        elif mode == "silver":
            if dy == dy_d:
                col = C("tile", 1)
            elif dy == dy_d - 1:
                col = C("coolwhite", 5)
            elif dy == 0:
                col = C("coolwhite", 5)
            elif t > 0.58:
                col = C("steel", 6)
            elif t > 0.28:
                col = C("steel", 5)
            else:
                col = C("steel", 4)
            edge_l, edge_r = C("tile", 1), C("steel", 2)
            rib_c = C("steel", 3)
        elif mode == "alu_box":
            if dy == dy_d:
                col = C("tile", 1)
            elif dy == dy_d - 1:
                col = C("coolwhite", 5)
            elif dy == 0:
                col = C("steel", 6)
            elif t > 0.55:
                col = C("coolwhite", 4)
            elif t > 0.25:
                col = C("steel", 5)
            else:
                col = C("steel", 4)
            edge_l, edge_r = C("tile", 1), C("tile", 2)
            rib_c = C("steel", 3)
        else:
            # Clean pearl/cool-white commercial roof
            if dy == dy_d:
                col = C("coolwhite", 0)
            elif dy == dy_d - 1:
                col = C("white", 6)
            elif dy == 0:
                col = C("white", 6)
            elif t > 0.55:
                col = C("white", 6)
            elif t > 0.22:
                col = C("coolwhite", 5)
            else:
                col = C("coolwhite", 4)
            edge_l, edge_r = C("coolwhite", 0), C("coolwhite", 1)
            rib_c = C("coolwhite", 3)

        cv.hline(xl, xr, y, col)
        for rx in rib_xs:
            if xl + 1 < rx + sx < xr - 1 and 1 <= dy <= dy_d - 1:
                cv.px(rx + sx, y, rib_c)
        cv.px(xl, y, edge_l)
        cv.px(xr, y, edge_r)


def draw_roof_pod_west(
    cv: Canvas,
    bx0: int,
    bx1: int,
    y_rn: int,
    dx_d: int,
    dy_d: int,
    u0: int,
    u1: int,
    bh: int,
    *,
    top_hi: Color,
    top_mid: Color,
    south_col: Color,
    west_col: Color,
    rim_col: Color,
    fans: int = 0,
    louvers: bool = False,
) -> None:
    """3-face 3/4 rooftop module (AC condenser / hatch / PA pod) on a WEST-facing roof."""
    yb_south = y_rn - dy_step(u0, dx_d, dy_d)
    # Subtle roof contact shadow on South & East base
    cv.hline(bx0 - u0, bx1 - u0 + 1, yb_south + 1, C("coolwhite", 2))

    # Receding West front face of pod
    for u in range(u0, u1 + 1):
        yb = y_rn - dy_step(u, dx_d, dy_d)
        cv.vline(bx0 - u, yb - bh, yb, west_col)
        cv.px(bx0 - u, yb - bh, top_hi if u == u0 else rim_col)

    # South side wall of pod
    cv.rect(bx0 - u0 + 1, yb_south - bh + 1, bx1 - u0, yb_south, south_col)
    cv.vline(bx1 - u0, yb_south - bh + 1, yb_south, rim_col)
    if louvers and bh >= 2:
        for lx in range(bx0 - u0 + 3, bx1 - u0 - 2, 2):
            cv.px(lx, yb_south - 1, C("tile", 2))

    # Sunlit top deck of pod
    for u in range(u0, u1 + 1):
        yt = y_rn - dy_step(u, dx_d, dy_d) - bh
        if u == u1:
            c = rim_col
        elif u in (u0, u1 - 1):
            c = top_hi
        else:
            c = top_mid
        cv.hline(bx0 - u, bx1 - u, yt, c)
        cv.px(bx1 - u, yt, rim_col)

    # Foreshortened circular condenser fan grilles on top plane
    if fans > 0 and (u1 - u0) >= 3:
        uc = (u0 + u1) // 2
        yc = y_rn - dy_step(uc, dx_d, dy_d) - bh
        span = (bx1 - bx0) - 4
        for fi in range(fans):
            fcx = (bx0 - uc + 2) + int((fi + 0.5) * span / fans)
            cv.hline(fcx - 1, fcx + 1, yc, C("kuro", 2))
            if u1 - u0 >= 5:
                cv.hline(fcx - 1, fcx + 1, yc + 1, C("tile", 1))
            cv.px(fcx, yc, C("steel", 4))


# =============================================================================
# 1. jp-ogv2-prop-bus.png (144x64, 9x4 tiles) — Classic Tokyo Toei Bus (LEFT/WEST)
# =============================================================================
def gen_toei_bus_144x64() -> Path:
    cv = Canvas(144, 64)
    x_f, x_r = 18, 139   # Near-South roof span; West nose recedes to x=4
    y_rn = 22            # Roof deck y=6..22 (17px) + AC pods to y=3 => 20px roof zone (~37% height!)
    dx_d, dy_d = 11, 16
    h_side = 32          # South body y=22..54
    y_bot = y_rn + h_side
    max_rake = 3

    draw_shadow_west(cv, x_f - max_rake, x_r, y_bot, dx_d, dy_d, sh_h=5)

    # 1A. Broad Pale-White 3/4 Roof Deck (y=6..22)
    draw_roof_slab_34(
        cv, x_f, x_r, y_rn, dx_d, dy_d,
        facing_east=False,
        mode="toei_white",
        rib_xs=(32, 54, 78, 102, 124),
    )

    # Front escape/ventilation hatch
    draw_roof_pod_west(
        cv, 24, 31, y_rn, dx_d, dy_d, u0=3, u1=7, bh=1,
        top_hi=C("white", 6), top_mid=C("coolwhite", 5),
        south_col=C("coolwhite", 3), west_col=C("coolwhite", 2),
        rim_col=C("coolwhite", 0),
    )
    # Forward primary Denso rooftop AC condenser pod (4 circular fans + side louvers)
    draw_roof_pod_west(
        cv, 37, 71, y_rn, dx_d, dy_d, u0=2, u1=8, bh=3,
        top_hi=C("white", 6), top_mid=C("coolwhite", 5),
        south_col=C("coolwhite", 3), west_col=C("coolwhite", 2),
        rim_col=C("coolwhite", 0),
        fans=4, louvers=True,
    )
    # Rear secondary rooftop AC condenser pod (3 circular fans)
    draw_roof_pod_west(
        cv, 89, 117, y_rn, dx_d, dy_d, u0=2, u1=8, bh=3,
        top_hi=C("white", 6), top_mid=C("coolwhite", 5),
        south_col=C("coolwhite", 3), west_col=C("coolwhite", 2),
        rim_col=C("coolwhite", 0),
        fans=3, louvers=True,
    )
    # Rear roof escape hatch
    draw_roof_pod_west(
        cv, 123, 130, y_rn, dx_d, dy_d, u0=3, u1=7, bh=1,
        top_hi=C("white", 6), top_mid=C("coolwhite", 5),
        south_col=C("coolwhite", 3), west_col=C("coolwhite", 2),
        rim_col=C("coolwhite", 0),
    )

    # Cap the angled right-rear 3/4 roof-to-tail bevel cleanly (x_r-dx_d..x_r)
    for dy in range(1, dy_d):
        sx = ux_for_dy(dy, dx_d, dy_d)
        cv.vline(x_r - sx, y_rn - dy, y_rn, C("cream", 3) if dy < 5 else C("coolwhite", 1))

    # 1B. South Side Facade — Classic Tokyo Toei Bus Cream + Emerald + Amber Livery
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xf_y = x_f - (0 if z <= 4 else (1 if z <= 9 else (2 if z <= 14 else max_rake)))
        if y == 23:
            col = C("cream", 6)       # sunlit ivory cantrail highlight
        elif y in (24, 25):
            col = C("green", 3) if y == 24 else C("green", 2)  # Toei upper emerald trim band
        elif y == 26:
            col = C("cream", 5)
        elif 27 <= y <= 39:
            col = C("kuro", 1)        # continuous dark-slate window sash band
        elif y == 40:
            col = C("cream", 6)       # bright cream sill highlight
        elif y in (41, 42):
            col = C("orange", 4) if y == 41 else C("orange", 3)  # iconic Toei amber-orange waist stripe!
        elif y in (43, 44, 45):
            col = C("green", 3) if y == 43 else C("green", 2)    # crisp Toei emerald-green waist band!
        elif 46 <= y <= 50:
            col = C("cream", 5) if y <= 48 else C("cream", 4)    # lower warm cream body panel
        elif 51 <= y <= 53:
            col = C("green", 2) if y <= 52 else C("green", 1)    # emerald lower skirt
        else:
            col = C("green", 0)       # material-tinted dark emerald bottom edge
        cv.hline(xf_y, x_r, y, col)

    # Clean rear vertical edge, engine intake louvers & Tokyo rear tail-light stack
    cv.vline(x_r, y_rn + 1, y_bot, C("green", 0))
    cv.vline(x_r - 1, y_rn + 1, y_bot - 1, C("cream", 3))
    for vy in range(46, 52, 2):
        cv.hline(125, 134, vy, C("kuro", 2))
        cv.hline(125, 134, vy + 1, C("cream", 3))
    cv.rect(137, 41, 139, 50, C("kuro", 1))
    cv.rect(138, 42, 139, 44, C("orange", 4))
    cv.rect(138, 45, 139, 48, C("red", 4))
    cv.px(138, 49, C("white", 6))

    # Front 2-leaf bi-fold boarding door (left-hand curb side, x=21..31, y=27..53)
    for dx0, dx1 in ((21, 31), (70, 83)):
        cv.rect(dx0, 27, dx1, 53, C("kuro", 2))
        cv.box(dx0, 27, dx1, 53, C("kuro", 1))
        mx = (dx0 + dx1) // 2
        # Lower cream/green door kick panel & aluminum step well
        cv.rect(dx0 + 1, 47, dx1 - 1, 51, C("cream", 4))
        cv.hline(dx0 + 1, dx1 - 1, 43, C("green", 3))
        cv.hline(dx0 + 1, dx1 - 1, 52, C("steel", 5))
        for lx0, lx1 in ((dx0 + 1, mx - 1), (mx + 1, dx1 - 1)):
            for gy in range(28, 47):
                for gx in range(lx0, lx1 + 1):
                    tint_glass_px(cv, gx, gy, phase=2)
            # Yellow interior safety grab bars visible through lower door glass
            cv.vline(lx0 + 1, 41, 45, C("yellow", 4))
        cv.vline(mx, 28, 52, C("kuro", 1))

    # Side amber LED route board window right beside front door (x=33..41, y=28..33)
    cv.rect(33, 27, 41, 39, C("kuro", 1))
    for gy in range(33, 39):
        for gx in range(34, 40):
            tint_glass_px(cv, gx, gy, phase=5)
    for lx in range(34, 41, 2):
        cv.px(lx, 29, C("yellow", 5))
        cv.px(lx, 30, C("orange", 4))

    # Large Shaded Passenger Window Bays (y=27..39)
    draw_window_bay(cv, 42, 27, 54, 39, phase=1, transom=True, hand_straps=True)
    draw_window_bay(cv, 55, 27, 68, 39, phase=4, transom=True, hand_straps=True)
    draw_window_bay(cv, 85, 27, 98, 39, phase=2, transom=True, hand_straps=True)
    draw_window_bay(cv, 99, 27, 112, 39, phase=6, transom=True, hand_straps=True)
    draw_window_bay(cv, 113, 27, 125, 39, phase=9, transom=True, hand_straps=True)
    draw_window_bay(cv, 126, 27, 136, 39, phase=3, transom=True)

    # Toei Ginkgo Leaf Crest & Accessibility Badges + Side Marker Lamps
    # Green ginkgo crest on cream panel near front & mid
    cv.rect(35, 47, 37, 48, C("green", 3))
    cv.px(36, 46, C("green", 4))
    # Blue wheelchair + stroller accessibility decals beside middle gliding door
    cv.rect(66, 47, 68, 49, C("blue", 4))
    cv.px(67, 48, C("white", 6))
    cv.rect(85, 47, 87, 49, C("teal", 3))
    cv.px(86, 48, C("white", 6))
    # Subtle pixel lettering ("都営バス" motif) on cream panel
    for gx in (94, 98, 102, 106):
        cv.hline(gx, gx + 1, 47, C("green", 1))
        cv.px(gx, 48, C("green", 2))
    # Amber side marker reflectors
    for mx in (19, 58, 95, 132):
        cv.px(mx, 51, C("orange", 4))

    # 1C. Receding 3/4 West (Left) Front Cab Face (Amber LED Sign, Windshield, Quad Headlights)
    z_sign, z_belt = 4, 17

    def rake_bus(z: int) -> int:
        if z <= z_sign:
            return 0
        if z <= z_belt:
            span = z_belt - z_sign
            return ((z - z_sign) * max_rake + span // 2) // span
        return max_rake

    for u in range(0, dx_d + 1):
        yt = y_rn - dy_step(u, dx_d, dy_d)
        for z in range(0, h_side + 1):
            rx = rake_bus(z)
            prev_rx = rake_bus(z - 1) if z > 0 else 0
            x = x_f - u - rx
            y = yt + z

            if u == 0:
                if z <= z_belt:
                    col = C("kuro", 1)
                elif 19 <= z <= 20:
                    col = C("orange", 4)
                elif 21 <= z <= 23:
                    col = C("green", 3)
                elif z >= h_side - 2:
                    col = C("steel", 2)
                else:
                    col = C("cream", 6)
            elif u == dx_d:
                col = C("green", 0) if z > z_belt else C("kuro", 1)
            else:
                if z == 0:
                    col = C("white", 5)
                elif 1 <= z <= z_sign:
                    # Overhead Amber LED Destination Sign ("都01 渋谷駅前")
                    col = C("kuro", 0)
                    if z in (2, 3) and 2 <= u <= dx_d - 2:
                        if u == dx_d - 2:
                            col = C("green", 4)  # Toei route prefix badge
                        elif (u + z) % 2 == 0:
                            col = C("yellow", 5) if z == 2 else C("orange", 4)
                        else:
                            col = C("orange", 3) if z == 3 else C("kuro", 1)
                elif z <= z_belt:
                    if z == z_belt:
                        col = C("kuro", 1)
                    elif z == z_belt - 1 and u in (3, 7):
                        col = C("kuro", 2)  # twin windshield wipers
                    else:
                        d = (u * 2 + z) % 10
                        if d in (0, 1):
                            col = C("glass", 6) if d == 0 else C("glass", 5)
                        elif d in (2, 3):
                            col = C("glass", 4)
                        elif d in (4, 5):
                            col = C("glass", 3)
                        else:
                            col = C("glass", 2)
                elif z <= h_side - 3:
                    # Front nose livery: cream + orange/emerald apron + headlights + green Tokyo plate
                    if z in (18, 19):
                        col = C("cream", 5)
                    elif z == 20:
                        col = C("orange", 4)
                    elif z in (21, 22, 23):
                        col = C("green", 3) if u != dx_d // 2 else C("white", 6)  # silver ginkgo crest
                    elif 24 <= z <= 26 and u in (1, 2, 3):
                        col = C("white", 6) if z == 24 else (C("orange", 4) if u == 1 else C("yellow", 5))
                    elif 24 <= z <= 26 and u in (dx_d - 3, dx_d - 2):
                        col = C("white", 6) if z == 24 else C("yellow", 5)
                    elif 26 <= z <= 28 and 4 <= u <= dx_d - 4:
                        # Japanese commercial dark-green license plate with white digits
                        col = C("green", 1)
                        if z == 27 and u in (5, 7):
                            col = C("white", 5)
                    else:
                        col = C("cream", 4) if z < 28 else C("green", 2)
                else:
                    col = C("green", 0) if z == h_side else C("steel", 3)

            if prev_rx < rx:
                cv.px(x + 1, y, col)
            cv.px(x, y, col)

    # Transit rabbit-ear mirrors (near-South & far-North)
    cv.hline(x_f - 1, x_f + 2, y_rn + 5, C("kuro", 1))
    cv.vline(x_f + 2, y_rn + 6, y_rn + 9, C("kuro", 2))
    cv.px(x_f + 2, y_rn + 6, C("steel", 5))
    fy = y_rn - dy_d + 4
    fx = x_f - dx_d - 2
    cv.hline(fx, fx + 2, fy, C("kuro", 1))
    cv.vline(fx, fy + 1, fy + 4, C("kuro", 2))
    cv.px(fx, fy + 1, C("steel", 4))

    # 1D. Horizontal-Baseline Front & Rear Dual-Axle Bus Wheels
    draw_wheel(cv, 44, 53, rx=6, ry=6)
    draw_wheel(cv, 110, 53, rx=6, ry=6)

    return cv.save("jp-ogv2-prop-bus.png")


# =============================================================================
# 2. jp-ogv2-prop-ad-truck.png (96x64, 6x4 tiles) — Akihabara/Shibuya Ad-Truck (LEFT)
# =============================================================================
def gen_ad_truck_96x64() -> Path:
    cv = Canvas(96, 64)
    # Cab on LEFT (x_cf=14..29), Tall Illuminated Billboard Box behind it (x=29..92)
    x_cf, x_cr = 14, 29
    x_bl, x_br = 29, 92
    y_box_rn = 20        # Cargo box silver roof y=5..20 (16px = 32% of 50px box height!)
    dx_b, dy_b = 9, 15
    y_cab_rn = 27        # Cab roof y=16..27 (12px wide 3/4 cab roof!)
    dx_c, dy_c = 8, 11
    y_bot = 54
    max_rake = 2

    draw_shadow_west(cv, x_cf - max_rake, x_br, y_bot, dx_c, dy_c, sh_h=5)

    # 2A. Tall Billboard Cargo Box — Broad Silver Aluminum 3/4 Roof Slab (y=5..20)
    draw_roof_slab_34(
        cv, x_bl, x_br, y_box_rn, dx_b, dy_b,
        facing_east=False,
        mode="alu_box",
        rib_xs=(38, 48, 58, 68, 78, 86),
        round_ends=False,
    )
    # Glowing neon LED cornice frame around the silver roof perimeter!
    for u in range(0, dx_b + 1):
        yt = y_box_rn - dy_step(u, dx_b, dy_b)
        cv.px(x_bl - u, yt, C("teal", 5) if u % 2 == 0 else C("pink", 5))
    cv.hline(x_bl - dx_b + 1, x_br - dx_b - 1, y_box_rn - dy_b + 1, C("teal", 4))
    cv.hline(x_bl, x_br, y_box_rn, C("yellow", 5))
    cv.hline(x_bl, x_br, y_box_rn + 1, C("pink", 4))

    # Rooftop PA Audio Speaker Pods (classic Shibuya promo sound-truck roof speakers)
    draw_roof_pod_west(
        cv, 38, 48, y_box_rn, dx_b, dy_b, u0=3, u1=6, bh=2,
        top_hi=C("coolwhite", 5), top_mid=C("steel", 4),
        south_col=C("steel", 2), west_col=C("kuro", 2),
        rim_col=C("tile", 1), louvers=True,
    )
    draw_roof_pod_west(
        cv, 68, 78, y_box_rn, dx_b, dy_b, u0=3, u1=6, bh=2,
        top_hi=C("coolwhite", 5), top_mid=C("steel", 4),
        south_col=C("steel", 2), west_col=C("kuro", 2),
        rim_col=C("tile", 1), louvers=True,
    )

    # West-facing Upper Front Brow of Billboard Box rising above Cab Roof (y=5..27)
    for u in range(0, dx_b + 1):
        yt = y_box_rn - dy_step(u, dx_b, dy_b)
        for z in range(1, 14):
            y = yt + z
            x = x_bl - u
            if u in (0, dx_b) or z == 13:
                c = C("steel", 4) if u == 0 else C("tile", 1)
            elif z in (1, 12):
                c = C("teal", 5) if (u + z) % 2 == 0 else C("pink", 4)
            else:
                # Glowing mini front LED header above cab
                c = C("pink", 3) if z < 6 else C("navy", 2)
                if z in (5, 6) and 2 <= u <= dx_b - 2:
                    c = C("yellow", 5) if u % 2 == 1 else C("white", 6)
            cv.px(x, y, c)

    # Cap right-rear bevel of cargo box
    for dy in range(1, dy_b):
        sx = ux_for_dy(dy, dx_b, dy_b)
        cv.vline(x_br - sx, y_box_rn - dy, y_box_rn, C("steel", 3) if dy < 5 else C("tile", 1))

    # 2B. South Side of Illuminated Glass/LED Billboard Box (x=29..92, y=21..53)
    # Brushed silver outer frame + lower side skirt
    cv.rect(x_bl, 21, x_br, 50, C("steel", 5))
    cv.box(x_bl, 21, x_br, 50, C("tile", 1))
    cv.hline(x_bl + 1, x_br - 1, 21, C("coolwhite", 5))
    # Lower silver/slate aerodynamic chassis skirt (y=50..54)
    cv.rect(x_bl, 50, x_br, 53, C("steel", 3))
    cv.hline(x_bl, x_br, 50, C("steel", 5))
    cv.hline(x_bl, x_br, 54, C("tile", 0))
    for mx in (34, 52, 86):
        cv.px(mx, 52, C("orange", 4))  # side LED marker pips
    # Rear tail light on right corner
    cv.rect(91, 47, 92, 52, C("red", 4))
    cv.px(91, 47, C("orange", 4))

    # Inner Glowing LED Perimeter Tube (x=31..90, y=22..48)
    px0, py0, px1, py1 = 31, 22, 90, 48
    cv.box(px0, py0, px1, py1, C("navy", 0))
    for x in range(px0 + 1, px1):
        cv.px(x, py0 + 1, C("teal", 5) if (x // 3) % 2 == 0 else C("white", 6))
        cv.px(x, py1 - 1, C("pink", 5) if (x // 3) % 2 == 0 else C("yellow", 5))
    for y in range(py0 + 1, py1):
        cv.px(px0 + 1, y, C("teal", 4))
        cv.px(px1 - 1, y, C("pink", 4))

    # Vivid Akihabara/Shibuya Backlit Graphic Poster Canvas (x=33..88, y=24..46)
    gx0, gy0, gx1, gy1 = 33, 24, 88, 46
    for y in range(gy0, gy1 + 1):
        for x in range(gx0, gx1 + 1):
            # Diagonal magenta -> midnight-blue -> electric-cyan concert backdrop
            v = (x - gx0) + (y - gy0) * 2
            if v < 28:
                c = C("pink", 3) if (x + y) % 5 != 0 else C("pink", 4)
            elif v < 46:
                c = C("pink", 2) if y < 34 else C("navy", 3)
            elif v < 66:
                c = C("navy", 2) if (x + y) % 6 != 0 else C("blue", 4)
            elif v < 84:
                c = C("teal", 2) if y > 35 else C("blue", 3)
            else:
                c = C("teal", 3) if (x + y) % 4 != 0 else C("teal", 4)
            cv.px(x, y, c)

    # Electric Cyan Synthwave Horizon Grid & Laser Rays on Poster
    cv.hline(gx0, gx1, 41, C("teal", 5))
    cv.hline(gx0, gx1, 44, C("teal", 4))
    for lx in range(36, 87, 8):
        cv.line(60, 35, lx, 46, C("teal", 4))
    cv.line(35, 25, 55, 36, C("pink", 5))
    cv.line(86, 25, 65, 36, C("glass", 6))

    # Radiant Golden Starburst Emblem on Left-Center of Billboard (cx=46, cy=34)
    cv.oval(46, 34, 7.2, 7.2, C("pink", 4))
    cv.oval(46, 34, 5.5, 5.5, C("orange", 4))
    cv.oval(46, 34, 3.8, 3.8, C("yellow", 5))
    cv.hline(38, 54, 34, C("yellow", 5))
    cv.vline(46, 26, 42, C("yellow", 5))
    cv.line(41, 29, 51, 39, C("white", 6))
    cv.line(41, 39, 51, 29, C("white", 6))
    cv.oval(46, 34, 1.8, 1.8, C("white", 6))

    # Bold Pixel Graphic Banner Ribbons & Sparkle Stars on Right Half (x=57..85)
    # Top cyan-white neon pill badge
    cv.rrect(58, 26, 84, 30, C("navy", 0), cut=1)
    cv.rrect(59, 27, 83, 29, C("teal", 4), cut=1)
    for bx in range(61, 82, 3):
        cv.hline(bx, bx + 1, 28, C("white", 6))

    # Main glowing gold & magenta headline bars (graphic blocks, brand-free)
    cv.rect(57, 32, 85, 38, C("pink", 1))
    cv.hline(57, 85, 32, C("pink", 5))
    cv.hline(57, 85, 38, C("yellow", 4))
    for bx in (59, 64, 69, 75, 80):
        cv.rect(bx, 34, bx + 3, 36, C("yellow", 5))
        cv.hline(bx, bx + 3, 34, C("white", 6))
        cv.px(bx + 1, 35, C("orange", 4))

    # Sub-banner magenta/white equalizer bars at bottom-right
    for ex, eh in ((59, 3), (62, 5), (65, 2), (68, 4), (71, 5), (74, 3), (77, 4), (80, 2), (83, 5)):
        cv.vline(ex, 45 - eh, 45, C("pink", 5) if ex % 2 == 0 else C("teal", 5))
        cv.px(ex, 45 - eh, C("white", 6))

    # Diagonal Backlit Glass Specular Sheen Streaks across Billboard
    cv.line(37, 46, 56, 24, C("glass", 6))
    cv.line(38, 46, 57, 24, C("white", 6))
    cv.line(70, 46, 86, 27, C("glass", 5))

    # Overhead Floodlight Reflector Lamps along top billboard frame
    for fx in (38, 52, 66, 80):
        cv.rect(fx - 1, 21, fx + 2, 22, C("steel", 2))
        cv.hline(fx, fx + 1, 22, C("white", 6))
        cv.hline(fx - 1, fx + 2, 23, C("yellow", 5))

    # 2C. Compact Isuzu Elf-Style Cab-Over Truck Cab on LEFT (x=4..29, y=16..54)
    draw_roof_slab_34(
        cv, x_cf, x_cr, y_cab_rn, dx_c, dy_c,
        facing_east=False,
        mode="white",
        rib_xs=(19, 25),
    )
    # Aerodynamic white wind-deflector fairing rising from cab roof to billboard box
    for u in range(1, dx_c):
        yt = y_cab_rn - dy_step(u, dx_c, dy_c)
        cv.line(x_cr - u - 4, yt, x_cr - u, yt - 4, C("coolwhite", 5) if u < 5 else C("white", 6))
        cv.vline(x_cr - u, yt - 4, yt, C("coolwhite", 3))

    # Cab South Door & Window (x=14..28, y=28..53)
    h_cab = y_bot - y_cab_rn
    for y in range(y_cab_rn + 1, y_bot + 1):
        z = y - y_cab_rn
        xf_y = x_cf - (0 if z <= 2 else (1 if z <= 7 else max_rake))
        if y == 28:
            col = C("white", 6)
        elif 29 <= y <= 38:
            col = C("coolwhite", 4)
        elif y == 39:
            col = C("white", 6)       # crisp beltline highlight
        elif 40 <= y <= 46:
            col = C("coolwhite", 5) if y <= 43 else C("coolwhite", 4)
        elif 47 <= y <= 50:
            col = C("coolwhite", 3)
        elif 51 <= y <= 53:
            col = C("steel", 2)       # dark-slate bumper/step skirt
        else:
            col = C("tile", 0)
        cv.hline(xf_y, x_cr - 1, y, col)

    cv.vline(x_cr - 1, y_cab_rn, y_bot, C("tile", 1))  # cab-to-box gap seam
    # Cab driver/passenger window with angled front sill
    draw_window_bay(cv, 16, 29, 26, 38, phase=3)
    cv.vline(27, 29, 50, C("coolwhite", 2))   # door shutline
    cv.hline(24, 26, 41, C("kuro", 2))        # vertical door handle
    cv.px(15, 48, C("orange", 4))             # side turn repeater

    # Receding 3/4 West Front Face of Truck Cab (Windshield, Vertical Headlights, Grille)
    for u in range(0, dx_c + 1):
        yt = y_cab_rn - dy_step(u, dx_c, dy_c)
        for z in range(0, h_cab + 1):
            rx = 0 if z <= 2 else (1 if z <= 7 else max_rake)
            prev_rx = 0 if z <= 3 else (1 if z <= 8 else max_rake)
            x = x_cf - u - rx
            y = yt + z
            if u == 0:
                col = C("kuro", 1) if z <= 11 else (C("steel", 2) if z >= h_cab - 2 else C("white", 6))
            elif u == dx_c:
                col = C("tile", 0) if z > 11 else C("kuro", 1)
            else:
                if z <= 1:
                    col = C("white", 6)
                elif z <= 11:
                    if z == 11:
                        col = C("kuro", 1)
                    elif z == 10 and u in (2, 6):
                        col = C("kuro", 2)
                    else:
                        d = (u * 2 + z) % 9
                        col = C("glass", 6) if d == 0 else (C("glass", 4) if d <= 2 else C("glass", 2))
                elif z <= h_cab - 3:
                    # Vertical commercial truck headlight stacks + chrome grille + green plate
                    if 17 <= z <= 21 and u in (1, 2):
                        col = C("orange", 4) if z == 17 else C("white", 6)
                    elif 17 <= z <= 21 and u == dx_c - 1:
                        col = C("yellow", 5) if z >= 19 else C("white", 6)
                    elif 18 <= z <= 21 and 3 <= u <= dx_c - 2:
                        col = C("steel", 4) if z % 2 == 0 else C("kuro", 2)
                    elif 22 <= z <= 23 and 3 <= u <= 5:
                        col = C("green", 2)  # commercial Tokyo plate
                    else:
                        col = C("coolwhite", 4) if z < 20 else C("coolwhite", 3)
                else:
                    col = C("tile", 0) if z == h_cab else C("steel", 2)
            if prev_rx < rx:
                cv.px(x + 1, y, col)
            cv.px(x, y, col)

    # Cab side mirrors
    cv.vline(x_cf + 1, y_cab_rn + 3, y_cab_rn + 6, C("kuro", 2))
    cv.px(x_cf + 1, y_cab_rn + 3, C("steel", 5))
    cv.vline(x_cf - dx_c - 1, y_cab_rn - dy_c + 3, y_cab_rn - dy_c + 6, C("kuro", 2))

    # 2D. Horizontal-Baseline Truck Wheels
    draw_wheel(cv, 22, 53, rx=5, ry=5)
    draw_wheel(cv, 72, 53, rx=5, ry=5)

    return cv.save("jp-ogv2-prop-ad-truck.png")


# =============================================================================
# 3. jp-ogv2-prop-van-white.png (80x48, 5x3 tiles) — White HiAce Van (LEFT/WEST)
# =============================================================================
def gen_van_white_80x48() -> Path:
    cv = Canvas(80, 48)
    x_f, x_r = 16, 75
    y_rn = 17            # Roof deck y=5..17 (13px) + rack bars at y=4 => 14px roof zone (~38% height!)
    dx_d, dy_d = 9, 12
    h_side = 22          # South body y=17..39
    y_bot = y_rn + h_side
    max_rake = 4         # Semi-bonnet sloped HiAce nose!

    draw_shadow_west(cv, x_f - max_rake, x_r, y_bot, dx_d, dy_d, sh_h=4)

    # 3A. Broad Sunlit White Roof Plane (y=5..17) + Twin Roof Rack Bars
    draw_roof_slab_34(
        cv, x_f, x_r, y_rn, dx_d, dy_d,
        facing_east=False,
        mode="white",
        rib_xs=(26, 38, 50, 62),
    )
    # Longitudinal dark-slate roof rack side rails & 3 brushed-aluminum crossbars
    for u_rail in (1, dy_d - 2):
        sx = ux_for_dy(u_rail, dx_d, dy_d)
        ry = y_rn - u_rail - 1
        cv.hline(23 - sx, 68 - sx, ry, C("steel", 2) if u_rail > 2 else C("steel", 3))
    for rbx in (28, 47, 65):
        for dy in range(1, dy_d - 1):
            sx = ux_for_dy(dy, dx_d, dy_d)
            cv.px(rbx - sx, y_rn - dy - 1, C("steel", 5) if dy < dy_d - 3 else C("steel", 3))
            cv.px(rbx - sx + 1, y_rn - dy - 1, C("kuro", 2))

    # Cap right-rear roof-to-tailgate bevel cleanly
    for dy in range(1, dy_d):
        sx = ux_for_dy(dy, dx_d, dy_d)
        cv.vline(x_r - sx, y_rn - dy, y_rn, C("coolwhite", 3) if dy < 4 else C("coolwhite", 1))

    # 3B. South Side Facade — Boxy Japanese HiAce Van
    def rake_van(z: int) -> int:
        if z <= 1:
            return 0
        if z <= 9:
            return ((z - 1) * 3 + 4) // 8
        if z <= 13:
            return 4
        return 4

    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xf_y = x_f - rake_van(z)
        if y == 18:
            col = C("white", 6)       # sunlit roof gutter
        elif 19 <= y <= 27:
            col = C("kuro", 1)        # flush dark-tinted glass belt
        elif y == 28:
            col = C("white", 6)       # crisp sunlit shoulder crease
        elif 29 <= y <= 33:
            col = C("white", 5) if y <= 31 else C("coolwhite", 4)
        elif y == 34:
            col = C("coolwhite", 3)   # lower body character line
        elif 35 <= y <= 37:
            col = C("coolwhite", 4) if y == 35 else C("coolwhite", 3)
        elif y == 38:
            col = C("steel", 2)       # dark-slate rocker sill
        else:
            col = C("coolwhite", 0)
        cv.hline(xf_y, x_r, y, col)

    # Rear tailgate vertical seam & tall ruby-red HiAce tail lamp cluster
    cv.vline(x_r, y_rn + 1, y_bot, C("coolwhite", 0))
    cv.rect(74, 24, 75, 33, C("red", 3))
    cv.px(74, 25, C("red", 5))
    cv.px(74, 29, C("white", 6))
    cv.px(74, 30, C("orange", 4))
    cv.rect(73, 37, 76, 39, C("steel", 2))  # rear bumper corner

    # Flush Dark-Tinted Side Windows: Front cab door, Middle sliding door, Rear cargo glass
    # Sloped A-pillar front cab window (x=14..28, y=19..27)
    for gy in range(19, 28):
        z = gy - y_rn
        gx0 = x_f - rake_van(z) + 2
        for gx in range(gx0, 29):
            if gy in (19, 27) or gx in (gx0, 28):
                cv.px(gx, gy, C("kuro", 1))
            else:
                tint_glass_px(cv, gx, gy, phase=1)
    draw_window_bay(cv, 31, 19, 51, 27, phase=4, sliding_mullion=True)
    draw_window_bay(cv, 53, 19, 73, 27, phase=8)

    # Front door seam, Sliding Side Door Vertical Seam & Rear Track Groove!
    cv.vline(29, 19, 37, C("coolwhite", 1))   # B-pillar / front-to-sliding door seam
    cv.vline(52, 19, 37, C("coolwhite", 1))   # C-pillar / sliding door rear seam
    cv.hline(52, 71, 29, C("kuro", 2))        # iconic HiAce horizontal sliding door track!
    cv.hline(25, 27, 29, C("kuro", 2))        # front door handle
    cv.hline(32, 34, 29, C("kuro", 2))        # sliding door handle

    # 3C. Sloped Left (West) Windshield, Short Semi-Bonnet Hood Nose, Headlights & Bumper
    for u in range(0, dx_d + 1):
        yt = y_rn - dy_step(u, dx_d, dy_d)
        for z in range(0, h_side + 1):
            rx = rake_van(z)
            prev_rx = rake_van(z - 1) if z > 0 else 0
            x = x_f - u - rx
            y = yt + z
            if u == 0:
                col = C("kuro", 1) if z <= 9 else (C("steel", 2) if z >= h_side - 2 else C("white", 6))
            elif u == dx_d:
                col = C("coolwhite", 0) if z > 9 else C("kuro", 1)
            else:
                if z == 0:
                    col = C("white", 6)
                elif z <= 9:
                    # Sloped panoramic 3/4 windshield
                    if z == 9:
                        col = C("kuro", 1)
                    elif z == 8 and u in (2, 6):
                        col = C("kuro", 2)
                    else:
                        d = (u * 2 + z) % 9
                        col = C("glass", 6) if d == 0 else (C("glass", 4) if d <= 2 else C("glass", 2))
                elif z <= 12:
                    # Short sloped sunlit white hood nose top plane!
                    col = C("white", 6) if z <= 11 else C("coolwhite", 5)
                    if z == 12 and u == dx_d // 2:
                        col = C("steel", 4)  # silver nose emblem
                elif z <= h_side - 3:
                    # Crystal wraparound headlights + horizontal grille + white number plate
                    if 13 <= z <= 16 and u in (1, 2):
                        col = C("white", 6) if z <= 14 else (C("orange", 4) if u == 1 else C("yellow", 5))
                    elif 13 <= z <= 16 and u in (dx_d - 2, dx_d - 1):
                        col = C("white", 6) if z <= 14 else C("yellow", 5)
                    elif 14 <= z <= 16 and 3 <= u <= dx_d - 3:
                        col = C("steel", 5) if z == 14 else C("kuro", 2)
                    elif 17 <= z <= 18 and 3 <= u <= 5:
                        col = C("white", 6)  # white commercial/passenger plate
                    else:
                        col = C("coolwhite", 3)
                else:
                    # Dark-slate front bumper + fog lamp pips
                    if z == h_side - 2 and u in (2, dx_d - 2):
                        col = C("yellow", 4)
                    else:
                        col = C("tile", 0) if z == h_side else C("steel", 2)
            if prev_rx < rx:
                cv.px(x + 1, y, col)
            cv.px(x, y, col)

    # Folded wing mirrors (near & far)
    cv.rect(x_f - 1, y_rn + 7, x_f, y_rn + 9, C("kuro", 2))
    cv.px(x_f - 1, y_rn + 7, C("white", 5))
    cv.rect(x_f - dx_d - 2, y_rn - dy_d + 6, x_f - dx_d - 1, y_rn - dy_d + 8, C("kuro", 2))

    # 3D. Horizontal-Baseline Van Wheels
    draw_wheel(cv, 23, 38, rx=5, ry=5, alloy=True)
    draw_wheel(cv, 61, 38, rx=5, ry=5, alloy=True)

    return cv.save("jp-ogv2-prop-van-white.png")


# =============================================================================
# 4. jp-ogv2-prop-van-silver-r.png (80x48, 5x3 tiles) — Silver HiAce Van (RIGHT/EAST)
# =============================================================================
def gen_van_silver_r_80x48() -> Path:
    cv = Canvas(80, 48)
    x_l, x_r = 4, 63
    y_rn = 17            # Metallic silver roof y=5..17 (13px) + luggage rails at y=4 (~38% height!)
    dx_d, dy_d = 9, 12
    h_side = 22          # South body y=17..39
    y_bot = y_rn + h_side
    max_rake = 4

    draw_shadow_east(cv, x_l, x_r + max_rake, y_bot, dx_d, dy_d, sh_h=4)

    # 4A. Sleek Metallic Silver Roof Plane (y=5..17) + Dark Slate-Blue Luggage Rails
    draw_roof_slab_34(
        cv, x_l, x_r, y_rn, dx_d, dy_d,
        facing_east=True,
        mode="silver",
        rib_xs=(16, 28, 40, 52),
    )
    # Dark slate-blue longitudinal luggage rails + gleaming silver crossbars
    for u_rail in (1, dy_d - 2):
        sx = ux_for_dy(u_rail, dx_d, dy_d)
        ry = y_rn - u_rail - 1
        cv.hline(11 + sx, 56 + sx, ry, C("tile", 1) if u_rail > 2 else C("tile", 2))
    for rbx in (15, 33, 51):
        for dy in range(1, dy_d - 1):
            sx = ux_for_dy(dy, dx_d, dy_d)
            cv.px(rbx + sx, y_rn - dy - 1, C("coolwhite", 5) if dy > 3 else C("steel", 5))
            cv.px(rbx + sx - 1, y_rn - dy - 1, C("tile", 1))

    # Cap left-rear roof-to-tailgate bevel cleanly
    for dy in range(1, dy_d):
        sx = ux_for_dy(dy, dx_d, dy_d)
        cv.vline(x_l + sx, y_rn - dy, y_rn, C("steel", 3) if dy < 4 else C("tile", 1))

    # 4B. South Side Facade — Metallic Silver-Grey with Dark Slate-Blue Trim
    def rake_van_r(z: int) -> int:
        if z <= 1:
            return 0
        if z <= 9:
            return ((z - 1) * 3 + 4) // 8
        return 4

    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + rake_van_r(z)
        if y == 18:
            col = C("coolwhite", 5)   # bright silver roof drip molding
        elif 19 <= y <= 27:
            col = C("tile", 0)        # dark slate-blue window sash belt
        elif y == 28:
            col = C("coolwhite", 5)   # sharp metallic shoulder highlight!
        elif 29 <= y <= 32:
            col = C("steel", 5) if y <= 30 else C("steel", 4)
        elif y == 33:
            col = C("tile", 2)        # sleek dark slate-blue side body accent molding!
        elif y in (34, 35, 36):
            col = C("steel", 3) if y <= 35 else C("ibushi", 3)
        elif y in (37, 38):
            col = C("tile", 1)        # dark slate-blue lower cladding trim
        else:
            col = C("tile", 0)
        cv.hline(x_l, xr_y, y, col)

    # Left rear tailgate edge & LED ruby/clear tail lamp stack
    cv.vline(x_l, y_rn + 1, y_bot, C("tile", 0))
    cv.rect(4, 24, 5, 33, C("red", 3))
    cv.px(5, 25, C("red", 5))
    cv.px(5, 29, C("coolwhite", 5))
    cv.px(5, 30, C("orange", 4))
    cv.rect(3, 37, 6, 39, C("tile", 1))

    # Tinted Side Windows: Rear quarter glass, Middle sliding door, Right-hand driver cab door
    draw_window_bay(cv, 7, 19, 26, 27, phase=2, frame_col=C("tile", 0))
    draw_window_bay(cv, 28, 19, 48, 27, phase=6, sliding_mullion=True, frame_col=C("tile", 0))
    for gy in range(19, 28):
        z = gy - y_rn
        gx1 = x_r + rake_van_r(z) - 2
        for gx in range(50, gx1 + 1):
            if gy in (19, 27) or gx in (50, gx1):
                cv.px(gx, gy, C("tile", 0))
            else:
                tint_glass_px(cv, gx, gy, phase=4)
    # Subtle RHD steering wheel silhouette inside front-right cab glass
    cv.line(60, 26, 62, 24, C("kuro", 2))

    # Door seams, handles & rear sliding track in dark slate-blue
    cv.vline(27, 19, 37, C("tile", 2))
    cv.vline(49, 19, 37, C("tile", 2))
    cv.hline(8, 27, 29, C("tile", 1))         # rear sliding door track
    cv.hline(45, 47, 29, C("tile", 0))        # sliding door handle
    cv.hline(52, 54, 29, C("tile", 0))        # front driver door handle

    # 4C. Sloped Right (East) Cab Windshield, Silver Nose, Dark Slate-Blue Grille & Xenon Lights
    for u in range(0, dx_d + 1):
        yt = y_rn - dy_step(u, dx_d, dy_d)
        for z in range(0, h_side + 1):
            rx = rake_van_r(z)
            prev_rx = rake_van_r(z - 1) if z > 0 else 0
            x = x_r + u + rx
            y = yt + z
            if u == 0:
                col = C("tile", 0) if z <= 9 else (C("tile", 1) if z >= h_side - 2 else C("coolwhite", 5))
            elif u == dx_d:
                col = C("tile", 0)
            else:
                if z == 0:
                    col = C("coolwhite", 5)
                elif z <= 9:
                    if z == 9:
                        col = C("tile", 0)
                    elif z == 8 and u in (2, 6):
                        col = C("tile", 1)
                    else:
                        d = (u * 2 + z) % 9
                        col = C("glass", 6) if d == 0 else (C("glass", 4) if d <= 2 else C("glass", 2))
                elif z <= 12:
                    # Sloped metallic silver hood nose top plane!
                    col = C("coolwhite", 5) if z <= 10 else C("steel", 5)
                    if z == 12 and u == dx_d // 2:
                        col = C("coolwhite", 5)
                elif z <= h_side - 3:
                    # Cool xenon-white headlights + dark slate-blue sport grille + white plate
                    if 13 <= z <= 16 and u in (1, 2):
                        col = C("white", 6) if z <= 14 else (C("orange", 4) if u == 1 else C("glass", 6))
                    elif 13 <= z <= 16 and u in (dx_d - 2, dx_d - 1):
                        col = C("white", 6) if z <= 14 else C("glass", 6)
                    elif 14 <= z <= 16 and 3 <= u <= dx_d - 3:
                        col = C("steel", 5) if z == 14 else C("tile", 1)
                    elif 17 <= z <= 18 and 3 <= u <= 5:
                        col = C("coolwhite", 5)  # Japanese white passenger plate
                    else:
                        col = C("steel", 3)
                else:
                    if z == h_side - 2 and u in (2, dx_d - 2):
                        col = C("yellow", 5)
                    else:
                        col = C("tile", 0) if z == h_side else C("tile", 1)
            if prev_rx < rx:
                cv.px(x - 1, y, col)
            cv.px(x, y, col)

    # Dark slate-blue wing mirrors
    cv.rect(x_r, y_rn + 7, x_r + 1, y_rn + 9, C("tile", 1))
    cv.px(x_r + 1, y_rn + 7, C("steel", 5))
    cv.rect(x_r + dx_d + 1, y_rn - dy_d + 6, x_r + dx_d + 2, y_rn - dy_d + 8, C("tile", 1))

    # 4D. Horizontal-Baseline Sport Alloy Wheels
    draw_wheel(cv, 19, 38, rx=5, ry=5, alloy=True)
    draw_wheel(cv, 57, 38, rx=5, ry=5, alloy=True)

    return cv.save("jp-ogv2-prop-van-silver-r.png")


# =============================================================================
# 5. jp-ogv2-inaka-keitora-white.png (64x48, 4x3 tiles) — Rural Kei-Truck (RIGHT/EAST)
# =============================================================================
def gen_keitora_white_64x48() -> Path:
    cv = Canvas(64, 48)
    # Open rear flatbed on LEFT (x=4..38), compact cab-over white cab on RIGHT (x=38..58)
    x_bl, x_br = 4, 38
    x_cl, x_cr = 38, 52
    y_cab_rn = 17        # Cab roof y=7..17 (11px top plane!)
    dx_c, dy_c = 7, 10
    y_bed_near = 27      # Open flatbed interior spans y=17..27 (11px deep 3/4 cargo plane!)
    y_bot = 38
    max_rake = 3

    draw_shadow_east(cv, x_bl, x_cr + max_rake, y_bot, dx_c, dy_c, sh_h=4)

    # 5A. Open Rear Flatbed Cargo Bed in 3/4 Top-Down (x=4..38, y=15..34)
    # Far-North white steel drop-side bed wall (y=15..18, shifted +dx_c East)
    cv.rect(x_bl + dx_c, 15, x_br + dx_c, 18, C("coolwhite", 3))
    cv.hline(x_bl + dx_c, x_br + dx_c, 15, C("coolwhite", 0))
    cv.hline(x_bl + dx_c + 1, x_br + dx_c - 1, 16, C("white", 5))

    # Broad Horizontal Ribbed Steel Flatbed Floor (y=17..27) visible from above!
    for dy in range(0, 11):
        y = y_bed_near - dy
        sx = (dy * dx_c + 5) // 10
        xl = x_bl + sx
        xr = x_br + sx
        floor_c = C("coolwhite", 3) if dy % 2 == 0 else C("steel", 4)
        cv.hline(xl, xr, y, floor_c)
        cv.px(xl, y, C("coolwhite", 1))
        cv.px(xr, y, C("coolwhite", 2))

    # Cargo Left: Folded Royal-Blue Vinyl Tarp ("ブルーシート") strapped on rear bed (x=8..21, y=17..26)
    cv.rrect(8, 18, 21, 26, C("blue", 1), cut=1)
    cv.rect(9, 18, 20, 22, C("blue", 4))     # sunlit 3/4 top folds of blue tarp!
    cv.hline(10, 19, 19, C("blue", 5))
    cv.hline(9, 20, 21, C("blue", 3))
    cv.rect(9, 23, 20, 25, C("blue", 2))     # shaded front fold face
    # Criss-cross orange/straw tie-down rope over tarp
    cv.vline(12, 18, 25, C("orange", 4))
    cv.vline(17, 18, 25, C("orange", 4))
    cv.hline(9, 20, 20, C("straw", 4))

    # Cargo Right: 2 Wooden Produce Crates Brimming with Mikan & Daikon Greens (x=21..38, y=13..26)
    # Back-far crate (mikan oranges, x=23..33, y=13..21)
    cv.rect(23, 13, 33, 21, C("wood", 2))
    cv.rect(24, 14, 32, 17, C("orange", 2))
    for ox, oy, oc in (
        (24, 15, C("orange", 4)), (25, 14, C("orange", 5)), (27, 15, C("yellow", 4)),
        (28, 14, C("orange", 4)), (30, 15, C("orange", 5)), (31, 14, C("foliage", 4)),
        (26, 16, C("orange", 5)), (29, 16, C("orange", 4)), (31, 16, C("orange", 3)),
    ):
        cv.px(ox, oy, oc)
    cv.hline(24, 32, 18, C("cedar", 5))
    cv.hline(24, 32, 20, C("cedar", 3))

    # Front-near crate (fresh green daikon/cabbage produce, x=25..36, y=17..26)
    cv.rect(25, 17, 36, 26, C("wood", 1))
    cv.rect(26, 17, 35, 21, C("foliage", 2))
    for fx, fy, fc in (
        (26, 18, C("foliage", 5)), (27, 17, C("foliage", 6)), (29, 18, C("foliage", 4)),
        (30, 17, C("white", 6)), (31, 18, C("white", 5)), (33, 17, C("foliage", 5)),
        (34, 18, C("foliage", 6)), (28, 19, C("foliage", 5)), (32, 19, C("foliage", 4)),
        (27, 20, C("red", 4)), (34, 20, C("foliage", 5)),
    ):
        cv.px(fx, fy, fc)
    # Slatted cedar crate front face
    cv.hline(26, 35, 22, C("cedar", 5))
    cv.hline(26, 35, 23, C("cedar", 3))
    cv.hline(26, 35, 24, C("wood", 2))
    cv.hline(26, 35, 25, C("cedar", 4))

    # Chrome Roll Bar / Torii Cab Guard Rack ("鳥居") behind cab (x=37..43, y=10..26)
    cv.vline(37, 13, 26, C("steel", 5))
    cv.vline(38, 13, 26, C("steel", 2))
    cv.vline(43, 9, 18, C("steel", 4))
    cv.line(37, 13, 43, 9, C("coolwhite", 5))
    cv.line(37, 16, 43, 12, C("steel", 4))

    # Near-South White Steel Drop-Side Bed Panel & Rope Hooks (x=4..38, y=26..34)
    cv.hline(x_bl, x_br, 26, C("white", 6))       # rolled top lip highlight!
    cv.rect(x_bl, 27, x_br, 32, C("white", 5))
    cv.hline(x_bl + 1, x_br - 1, 29, C("coolwhite", 3))  # stamped side rib
    cv.hline(x_bl, x_br, 33, C("coolwhite", 1))
    # Vertical latches & rope tie hooks along drop-side panel
    for hx in (7, 15, 23, 31, 36):
        cv.vline(hx, 28, 31, C("coolwhite", 2))
        cv.px(hx, 32, C("steel", 4))
    # Rear tail light & black mudflap + exposed steel chassis frame under bed
    cv.rect(4, 33, 6, 35, C("red", 4))
    cv.px(5, 33, C("orange", 4))
    cv.rect(7, 34, 9, 37, C("kuro", 1))           # rear mudflap
    cv.rect(20, 34, 37, 36, C("kuro", 2))         # under-bed battery/spare-tire frame
    cv.hline(23, 32, 34, C("steel", 3))

    # 5B. Compact Cab-Over White Front Cab on RIGHT (x=38..59, y=7..38)
    draw_roof_slab_34(
        cv, x_cl, x_cr, y_cab_rn, dx_c, dy_c,
        facing_east=True,
        mode="white",
        rib_xs=(43, 48),
    )

    h_cab = y_bot - y_cab_rn
    def rake_kei(z: int) -> int:
        if z <= 1:
            return 0
        if z <= 9:
            return ((z - 1) * max_rake + 4) // 8
        return max_rake

    # Cab South Driver Door & Lower Wheel Arch Skirt
    for y in range(y_cab_rn + 1, y_bot + 1):
        z = y - y_cab_rn
        xr_y = x_cr + rake_kei(z)
        if y == 18:
            col = C("white", 6)
        elif 19 <= y <= 26:
            col = C("white", 5)
        elif y == 27:
            col = C("white", 6)       # crisp kei-truck belt crease
        elif 28 <= y <= 33:
            col = C("white", 5) if y <= 30 else C("coolwhite", 4)
        elif 34 <= y <= 36:
            col = C("coolwhite", 3)
        else:
            col = C("steel", 2)       # front bumper / step skirt
        cv.hline(x_cl, xr_y, y, col)

    cv.vline(x_cl, y_cab_rn, 36, C("coolwhite", 1))
    # Cab side driver window with angled front pillar & quarter vent glass
    for gy in range(19, 27):
        z = gy - y_cab_rn
        gx1 = x_cr + rake_kei(z) - 2
        for gx in range(40, gx1 + 1):
            if gy in (19, 26) or gx in (40, gx1, gx1 - 3):
                cv.px(gx, gy, C("kuro", 1))
            else:
                tint_glass_px(cv, gx, gy, phase=2)
    cv.hline(41, 43, 28, C("kuro", 2))            # door handle
    cv.px(52, 31, C("orange", 4))                 # side amber turn lamp

    # Receding 3/4 East Front Face of Kei-Truck (Sloped Windshield, Cute Round Headlights, Yellow Kei Plate!)
    for u in range(0, dx_c + 1):
        yt = y_cab_rn - dy_step(u, dx_c, dy_c)
        for z in range(0, h_cab + 1):
            rx = rake_kei(z)
            prev_rx = rake_kei(z - 1) if z > 0 else 0
            x = x_cr + u + rx
            y = yt + z
            if u == 0:
                col = C("kuro", 1) if z <= 9 else (C("steel", 2) if z >= h_cab - 2 else C("white", 6))
            elif u == dx_c:
                col = C("coolwhite", 0) if z > 9 else C("kuro", 1)
            else:
                if z == 0:
                    col = C("white", 6)
                elif z <= 9:
                    if z == 9:
                        col = C("kuro", 1)
                    elif z == 8 and u in (2, 5):
                        col = C("kuro", 2)
                    else:
                        d = (u * 2 + z) % 8
                        col = C("glass", 6) if d == 0 else (C("glass", 4) if d <= 2 else C("glass", 2))
                elif z <= h_cab - 3:
                    # Cute squircle kei headlights + black air intake + YELLOW kei license plate!
                    if 12 <= z <= 15 and u in (1, 2):
                        col = C("orange", 4) if z == 12 and u == 1 else (C("white", 6) if z <= 13 else C("yellow", 5))
                    elif 12 <= z <= 15 and u == dx_c - 1:
                        col = C("white", 6) if z <= 13 else C("yellow", 5)
                    elif 14 <= z <= 16 and 3 <= u <= dx_c - 2:
                        col = C("kuro", 2) if z != 15 else C("steel", 3)
                    elif 17 <= z <= 18 and 2 <= u <= 4:
                        col = C("yellow", 4)  # authentic yellow Japanese kei-vehicle plate!
                    else:
                        col = C("white", 5) if z < 16 else C("coolwhite", 4)
                else:
                    col = C("coolwhite", 0) if z == h_cab else C("steel", 2)
            if prev_rx < rx:
                cv.px(x - 1, y, col)
            cv.px(x, y, col)

    # Compact black kei wing mirrors
    cv.rect(x_cr, y_cab_rn + 6, x_cr + 1, y_cab_rn + 8, C("kuro", 2))
    cv.px(x_cr + dx_c + 1, y_cab_rn - dy_c + 6, C("kuro", 2))
    cv.px(x_cr + dx_c + 1, y_cab_rn - dy_c + 7, C("kuro", 1))

    # 5C. Tiny 12-Inch Rural Kei-Truck Steel Wheels on Horizontal Baseline
    draw_wheel(cv, 15, 37, rx=4, ry=4, white_rim=True)
    draw_wheel(cv, 46, 37, rx=4, ry=4, white_rim=True)

    return cv.save("jp-ogv2-inaka-keitora-white.png")


# =============================================================================
# 6. jp-ogv2-inaka-red-tractor.png (64x64, 4x4 tiles) — Kubota Red Tractor (RIGHT/EAST)
# =============================================================================
def gen_red_tractor_64x64() -> Path:
    cv = Canvas(64, 64)
    # Horizontal wheel baseline at y=55! Generous 3/4 canopy roof, glass cab w/ seat & wheel,
    # crimson engine hood top plane + exhaust stack on right, rotary tiller hitch on left!
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    asp = R["asphalt"]

    # 6A. Grounded 2-tone contact shadow (y=53..59)
    for sy in range(0, 6):
        y = 53 + sy
        inl = 3 if sy >= 4 else (1 if sy == 3 else 0)
        cv.hline(4 + inl, 60 - inl, y, asp[1] if sy == 5 else asp[0])
        if sy <= 3:
            cv.hline(14 + inl, 57 - inl, y, kur[0])

    # 6B. Far-Side 3/4 Rear & Front Tire Shoulders Peeking Behind Body!
    # Far-left big rear tire crown (x=19..32, y=24..32)
    cv.rrect(19, 24, 32, 32, kur[1], cut=2)
    cv.rrect(20, 25, 31, 30, kur[2], cut=1)
    for lx in range(21, 31, 2):
        cv.px(lx, 25, asp[4])
        cv.px(lx + 1, 26, kur[1])
    # Far-right smaller front tire crown (x=47..56, y=33..40)
    cv.rrect(47, 33, 56, 40, kur[1], cut=2)
    cv.hline(48, 55, 34, kur[2])
    for lx in (49, 51, 53):
        cv.px(lx, 34, asp[4])

    # 6C. Rear 3-Point Hydraulic Hitch & Red Rotary Paddy Tiller ("ロータリー") on Left (x=2..16, y=37..52)
    # Steel 3-point linkage arms connecting tractor rear axle to tiller
    cv.line(10, 40, 16, 42, stl[4])
    cv.line(9, 45, 16, 45, stl[3])
    cv.line(9, 46, 16, 46, kur[2])
    # 3/4 Top Shield Plane of Red Rotary Tiller (x=2..13, y=39..45 -> clear 7px top plane!)
    cv.rrect(2, 39, 13, 45, mpl[0], cut=1)
    cv.rect(3, 40, 12, 43, red[4])
    cv.hline(4, 11, 40, org[4])       # sunlit top edge of rotary hood
    cv.hline(3, 12, 42, red[3])
    cv.rect(3, 44, 12, 47, red[2])    # shaded rear/side skirt flap
    cv.hline(3, 12, 47, mpl[1])
    # Curved steel rotary tiller tines underneath shield (y=48..52)
    for tx in (4, 7, 10):
        cv.line(tx, 48, tx - 1, 51, stl[4])
        cv.px(tx, 51, stl[5])
        cv.px(tx + 1, 49, kur[2])

    # 6D. Elevated 3/4 Glass-Enclosed ROPS Cab + Seat & Steering Wheel Visible from Above!
    # Interior floor & dark cast-iron transmission chassis (x=17..49, y=35..48)
    cv.rect(18, 35, 49, 47, kur[2])
    cv.hline(19, 48, 37, stl[2])
    cv.hline(19, 48, 46, kur[1])

    # Cab Glass Interior Box (x=16..37, y=17..35)
    cv.rect(16, 17, 36, 34, gls[0])
    for gy in range(18, 34):
        for gx in range(17, 36):
            tint_glass_px(cv, gx, gy, phase=2, dark_bias=(gy > 27))

    # Driver Seat Cushion & Backrest Clearly Visible from Above inside Cab (x=19..27, y=22..31)
    cv.rrect(19, 22, 24, 29, kur[1], cut=1)
    cv.rect(20, 23, 23, 26, kur[3])          # backrest
    cv.rrect(21, 27, 28, 31, kur[1], cut=1)  # 3/4 horizontal seat cushion top!
    cv.rect(22, 27, 27, 29, kur[4])
    cv.hline(22, 26, 28, stl[3])
    # Orange hydraulic control lever beside seat
    cv.vline(27, 25, 29, kur[2])
    cv.px(27, 24, org[4])

    # Tilted Steering Column & Circular Steering Wheel Visible from Above (x=29..35, y=23..31)
    cv.line(33, 31, 30, 26, stl[2])
    cv.oval(30.5, 25.5, 2.8, 1.8, kur[2])
    cv.hline(29, 32, 24, stl[4])             # sunlit top rim of steering wheel!
    cv.px(30, 25, org[4])                    # Kubota orange center cap

    # Slanted 3/4 Front Windshield & Dark-Slate ROPS Cab Pillars
    for y in range(17, 33):
        wx_end = 34 + (y - 17) // 3
        cv.px(wx_end, y, kur[2])
        cv.px(wx_end + 1, y, kur[1])
        if 19 <= y <= 30:
            cv.px(wx_end - 2, y, gls[5] if y < 25 else gls[3])  # diagonal windshield glint
    cv.vline(16, 17, 33, kur[1])             # rear cab post
    cv.vline(17, 17, 33, kur[2])
    cv.vline(27, 17, 33, kur[1])             # central B-pillar mullion
    # Side cab work mirror
    cv.rect(36, 20, 38, 24, kur[1])
    cv.vline(37, 21, 23, stl[4])

    # Broad 3/4 Crimson Canopy Roof TOP PLANE (x=14..38, y=7..18 -> 12px deep top plane!)
    dx_r, dy_r = 6, 9
    for dy in range(0, dy_r + 1):
        y = 17 - dy
        sx = (dy * dx_r + dy_r // 2) // dy_r
        xl = 14 + sx
        xr = 33 + sx
        if dy in (0, dy_r):
            xl += 1
            xr -= 1
        if dy == dy_r:
            c = mpl[0]
        elif dy == dy_r - 1:
            c = org[4]
        elif dy == 0:
            c = red[4]
        elif dy >= 5:
            c = red[4]
        else:
            c = red[3]
        cv.hline(xl, xr, y, c)
        # Cream/white stamped central roof sun-panel rib
        if 2 <= dy <= dy_r - 2:
            cv.hline(xl + 3, xr - 3, y, wht[5] if dy >= 5 else crm[5])
        cv.px(xl, y, mpl[0])
        cv.px(xr, y, mpl[1])
    # Crimson roof fascia lip & amber rotary beacon on top
    cv.hline(14, 34, 18, mpl[1])
    cv.rect(31, 6, 33, 8, org[3])
    cv.px(32, 6, R["yellow"][5])
    cv.px(32, 7, org[4])

    # 6E. Crimson Engine Hood TOP PLANE + Exhaust Stack on Right (x=35..59, y=24..44)
    # Broad 3/4 Engine Hood Top Plane (y=26..34 -> 9px wide horizontal/receding top surface!)
    dx_h, dy_h = 5, 8
    for dy in range(0, dy_h + 1):
        y = 34 - dy
        sx = (dy * dx_h + dy_h // 2) // dy_h
        xl = 35 + sx
        xr = 53 + sx
        if dy == dy_h:
            c = mpl[0]
        elif dy == dy_h - 1:
            c = red[5]
        elif dy >= 4:
            c = red[4]
        else:
            c = red[3]
        cv.hline(xl, xr, y, c)
        cv.px(xr, y, mpl[1])
    # Raised center hood ridge highlight & silver radiator cap
    cv.hline(38, 54, 30, red[5])
    cv.hline(39, 53, 31, org[4])
    cv.rect(51, 28, 52, 29, stl[5])

    # Engine Hood South Side Cowling, White-Gold Stripe & Dark Louver Slits (y=35..43)
    cv.rect(35, 35, 55, 43, red[2])
    cv.hline(35, 55, 35, red[4])
    # Signature Kubota white + amber-gold horizontal stripe
    cv.hline(36, 54, 36, wht[6])
    cv.hline(36, 54, 37, org[4])
    # Recessed dark engine ventilation louvers
    cv.rect(38, 38, 49, 41, kur[1])
    for vx in range(39, 49, 2):
        cv.vline(vx, 38, 41, stl[3])
    cv.hline(35, 55, 43, mpl[0])

    # Slanted 3/4 Front Grille, Twin Glowing Headlights & Cast-Iron Front Weights (x=53..61)
    cv.rrect(54, 29, 59, 42, kur[1], cut=1)
    for gy in range(31, 41, 2):
        cv.hline(55, 58, gy, stl[3])
    # Far-right corner headlight + Near-side headlight
    cv.rect(58, 31, 60, 33, stl[4])
    cv.px(59, 32, R["yellow"][5])
    cv.px(60, 32, wht[6])
    cv.rect(53, 34, 56, 37, stl[3])
    cv.rect(54, 35, 55, 36, R["yellow"][5])
    cv.px(55, 35, wht[6])
    # Heavy front cast-iron suitcase weights bumper (x=55..61, y=42..46)
    cv.rect(55, 42, 61, 46, kur[1])
    for wx in (56, 58, 60):
        cv.vline(wx, 42, 45, stl[3])

    # Vertical Muffler Exhaust Stack + Rain-Cap on Right Hood (x=42..45, y=12..29)
    cv.rect(42, 27, 45, 29, kur[1])
    cv.vline(43, 13, 28, stl[4])
    cv.vline(44, 13, 28, kur[2])
    cv.rect(42, 17, 45, 24, kur[2])          # muffler barrel
    cv.vline(43, 17, 24, stl[4])
    cv.hline(41, 44, 12, stl[5])             # curved rain-flap cap!
    cv.px(41, 13, stl[3])

    # 6F. Broad 3/4 Curved Crimson Rear Fender Top Plane + Cab Step Ladder
    for x in range(13, 34):
        dx = (x - 23.5) / 10.5
        fy = int(round(32 + 4.2 * dx * dx))
        cv.px(x, fy, mpl[0])
        cv.px(x, fy + 1, red[5] if x < 26 else red[4])
        cv.px(x, fy + 2, red[4])
        cv.px(x, fy + 3, red[3])
        cv.px(x, fy + 4, red[1])
    cv.px(13, 37, org[4])                    # rear safety blinker on fender
    # Steel boarding step ladder between wheels (x=34..38, y=43..50)
    cv.vline(34, 43, 50, stl[2])
    cv.vline(38, 43, 50, stl[2])
    cv.hline(34, 38, 46, stl[5])
    cv.hline(34, 38, 49, stl[5])

    # 6G. Oversized Deep-Tread Rear Tire & Smaller Front Tire (SAME HORIZONTAL FLOOR y=55!)
    # Massive rear tire: center (24.0, 45.5), ry=9.5 -> bottom touches y=55!
    cv.oval(24.0, 45.5, 9.8, 9.6, kur[0])
    cv.oval(23.2, 45.5, 9.0, 9.0, kur[2])    # 3/4 left rubber tread thickness
    cv.oval(24.5, 45.5, 8.2, 8.6, kur[1])
    for deg in range(0, 360, 24):
        rad = math.radians(deg)
        lx = int(round(24.0 + 8.7 * math.cos(rad)))
        ly = int(round(45.5 + 8.6 * math.sin(rad)))
        cv.px(lx, ly, asp[4] if (deg // 24) % 2 == 0 else kur[1])
        if math.cos(rad) < -0.25:
            cv.px(lx - 1, ly, kur[3])
    # Bright cream/white dish rim + crimson Kubota planetary hub
    cv.oval(24.6, 45.6, 5.2, 5.2, crm[3])
    cv.oval(24.8, 45.6, 4.3, 4.3, wht[5])
    cv.oval(24.8, 45.6, 2.2, 2.2, red[3])
    cv.px(25, 45, stl[5])

    # Smaller front steering tire: center (49.5, 49.0), ry=6.0 -> bottom ALSO touches y=55!
    cv.oval(49.5, 49.0, 6.4, 6.2, kur[0])
    cv.oval(48.8, 49.0, 5.8, 5.7, kur[2])
    cv.oval(49.8, 49.0, 5.1, 5.4, kur[1])
    for deg in range(0, 360, 36):
        rad = math.radians(deg)
        lx = int(round(49.5 + 5.5 * math.cos(rad)))
        ly = int(round(49.0 + 5.4 * math.sin(rad)))
        cv.px(lx, ly, asp[4] if (deg // 36) % 2 == 0 else kur[1])
    cv.oval(49.8, 49.0, 3.1, 3.1, wht[5])
    cv.rect(49, 48, 50, 49, red[3])
    cv.px(50, 48, stl[5])

    return cv.save("jp-ogv2-inaka-red-tractor.png")


# =============================================================================
# 7. jp-ogv2-prop-ricksha-cart.png (64x32, 4x2 tiles) — Asakusa Jinrikisha
# =============================================================================
def gen_ricksha_cart_64x32() -> Path:
    cv = Canvas(64, 32)
    kur = R["kuro"]
    nvy = R["navy"]
    mpl = R["maple"]
    red = R["red"]
    ylw = R["yellow"]
    org = R["orange"]
    wd = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    asp = R["asphalt"]

    # 7A. Grounded floor shadow under wheels, prop stand & pulling shafts (y=26..30)
    for sy in range(0, 5):
        y = 26 + sy
        inl = 2 if sy == 4 else (1 if sy == 3 else 0)
        cv.hline(9 + inl, 57 - inl, y, asp[1] if sy == 4 else asp[0])
    cv.hline(14, 30, 28, kur[0])
    cv.hline(43, 49, 28, kur[0])

    # 7B. Far-Side Spoked Jinrikisha Wheel Top Peeking Behind Hood & Seat (3/4 depth!)
    far_cx, far_cy, far_r = 25.0, 16.5, 7.2
    for deg in range(195, 345, 8):
        rad = math.radians(deg)
        ox = int(round(far_cx + far_r * math.cos(rad)))
        oy = int(round(far_cy + far_r * math.sin(rad)))
        cv.px(ox, oy, kur[2])
        cv.px(ox, oy + 1, ced[3])
    for sdeg in (220, 255, 290, 320):
        rad = math.radians(sdeg)
        cv.line(25, 15, int(round(25 + 6 * math.cos(rad))), int(round(16 + 6 * math.sin(rad))), wd[3])

    # 7C. Folded-Back Dark-Indigo & Lacquer-Crimson Canvas Canopy Hood ("幌") in 3/4 Top-Down!
    # Shows broad 3/4 arched top folds (x=5..26, y=2..14 -> ~40% of carriage body height!)
    for dy in range(0, 9):
        y = 10 - dy
        sx = (dy * 5 + 4) // 8
        xl = 6 + sx
        xr = 21 + sx
        if dy in (0, 8):
            xl += 1
            xr -= 1
        # Pleated accordion canvas ribs alternating sunlit indigo, slate, and crimson trim!
        if dy in (0, 8):
            c = nvy[0]
        elif dy in (2, 5):
            c = nvy[3]  # sunlit top pleat crown!
        elif dy in (3, 6):
            c = nvy[4]
        else:
            c = nvy[2]
        cv.hline(xl, xr, y, c)
        cv.px(xl, y, nvy[1])
        cv.px(xr, y, mpl[3] if dy in (2, 5, 6) else mpl[2])  # crimson inner lining rim!

    # Folded hood side fan wedge & gleaming brass scissor-hinge arms ("幌骨")
    for y in range(6, 15):
        cv.hline(6 + (y - 6) // 2, 22, y, nvy[1] if y % 2 == 0 else kur[2])
    cv.line(14, 14, 7, 7, stl[5])
    cv.line(15, 14, 11, 5, stl[4])
    cv.px(14, 14, ylw[4])  # brass pivot rosette

    # 7D. Cushioned Crimson Velvet Passenger Seat & Footwell Viewed from Above!
    # Far-side curved black lacquer armrest (x=19..33, y=8..10)
    cv.hline(19, 32, 8, kur[3])
    cv.hline(19, 33, 9, kur[1])
    cv.px(33, 9, ylw[4])

    # Tufted Crimson Velvet Backrest & Wide Horizontal Seat Cushion Top (x=15..33, y=9..17)
    cv.rrect(15, 9, 23, 15, mpl[1], cut=1)
    cv.rect(16, 10, 22, 13, red[4])          # sunlit plush crimson backrest!
    cv.px(18, 11, mpl[2])                    # velvet diamond tuft button
    cv.px(21, 11, mpl[2])
    # Horizontal 3/4 seat cushion top plane (x=19..33, y=12..16)
    cv.rrect(19, 12, 33, 16, mpl[1], cut=1)
    cv.rect(20, 13, 32, 15, red[4])
    cv.hline(21, 31, 13, red[5])             # bright plush velvet cushion highlight!
    cv.px(24, 14, mpl[2])
    cv.px(28, 14, mpl[2])

    # 3/4 Angled Passenger Footboard & Red Carpeted Floor Deck (x=29..40, y=14..20)
    for dy in range(0, 6):
        y = 19 - dy
        sx = dy // 2
        cv.hline(30 + sx, 38 + sx, y, mpl[2] if dy in (2, 3) else kur[2])
        cv.px(38 + sx, y, kur[3])
    # Raised curved front splash-guard dashboard ("前蹴込み")
    cv.line(38, 19, 40, 13, kur[3])
    cv.line(39, 19, 41, 14, kur[1])
    cv.px(40, 13, ylw[4])

    # Near-Side Black-and-Gold Lacquered Carriage Body Panel (x=11..38, y=15..21)
    cv.rrect(11, 15, 37, 21, kur[0], cut=1)
    cv.rect(12, 16, 36, 20, kur[1])
    cv.hline(13, 34, 15, kur[3])             # curved near armrest top rail
    # Traditional Asakusa gold lacquer pinstripe & decorative crest ("紋")
    cv.box(14, 17, 34, 19, ylw[2])
    cv.px(29, 18, ylw[5])
    cv.px(30, 18, org[4])
    # Hanging traditional paper chochin lantern under front-right of carriage!
    cv.rect(36, 19, 38, 22, red[4])
    cv.hline(36, 38, 19, kur[1])
    cv.px(37, 20, ylw[5])
    cv.px(37, 21, org[4])

    # 7E. Twin Long Lacquered Pulling Shafts ("梶棒") & Front Crossbar Extending Forward-Right!
    # Far shaft (higher, x=38..59, y=14..17)
    cv.line(38, 15, 58, 17, wd[2])
    cv.line(38, 16, 58, 18, ced[4])
    # Near shaft (lower, x=36..60, y=19..22)
    cv.line(36, 19, 59, 21, kur[1])
    cv.line(36, 20, 59, 22, ced[5])
    cv.line(36, 21, 59, 23, wd[2])
    # Curved front wooden/brass crossbar ("先手木") uniting the two shaft tips in 3/4!
    cv.line(58, 17, 60, 22, ced[5])
    cv.line(59, 17, 61, 22, wd[2])
    cv.px(58, 16, ylw[5])                    # gleaming brass shaft end-caps!
    cv.px(60, 22, ylw[5])
    cv.px(61, 23, ylw[3])
    # Resting support stand struts ("駐輪脚") touching ground at x=45..47, y=21..27
    cv.line(45, 21, 46, 27, kur[2])
    cv.line(47, 21, 46, 27, stl[3])
    cv.hline(45, 47, 27, kur[1])

    # 7F. Tall Spoked Wooden/Iron Jinrikisha Wheel + Curved Lacquered Fender Wing
    wcx, wcy, wrx, wry = 21.5, 20.5, 7.6, 7.8
    icx, icy = 22, 21
    # Curved black/gold mudguard fender wing over top-left of wheel
    for deg in range(185, 315, 7):
        rad = math.radians(deg)
        fx = int(round(wcx + (wrx + 1.3) * math.cos(rad)))
        fy = int(round(wcy + (wry + 1.3) * math.sin(rad)))
        cv.px(fx, fy, kur[3] if deg < 260 else ylw[3])

    # 10 crisp slender wooden/steel spokes (open background kept around spokes, dark rim!)
    for sdeg in range(0, 360, 36):
        rad = math.radians(sdeg)
        sx1 = int(round(wcx + (wrx - 1.2) * math.cos(rad)))
        sy1 = int(round(wcy + (wry - 1.2) * math.sin(rad)))
        cv.line(icx, icy, sx1, sy1, ced[4] if math.sin(rad) < 0 else wd[3])

    # Outer rubber/iron tire + crimson-gold felloe ring + 3/4 wheel rim thickness
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        ox = int(round(wcx + wrx * math.cos(rad)))
        oy = int(round(wcy + wry * math.sin(rad)))
        fx = int(round(wcx + (wrx - 1.0) * math.cos(rad)))
        fy = int(round(wcy + (wry - 1.0) * math.sin(rad)))
        cv.px(fx, fy, ylw[3] if (deg // 20) % 2 == 0 else red[3])
        cv.px(ox, oy, stl[3] if math.sin(rad) < -0.2 else kur[1])
        if math.cos(rad) < -0.35:
            cv.px(ox - 1, oy, kur[2])

    # Gleaming brass center wheel hub
    cv.rect(icx - 1, icy - 1, icx + 1, icy + 1, kur[2])
    cv.px(icx, icy, ylw[5])
    cv.px(icx - 1, icy, ylw[4])

    return cv.save("jp-ogv2-prop-ricksha-cart.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    paths = [
        gen_toei_bus_144x64(),
        gen_ad_truck_96x64(),
        gen_van_white_80x48(),
        gen_van_silver_r_80x48(),
        gen_keitora_white_64x48(),
        gen_red_tractor_64x64(),
        gen_ricksha_cart_64x32(),
    ]
    for p in paths:
        im = Image.open(p)
        print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
