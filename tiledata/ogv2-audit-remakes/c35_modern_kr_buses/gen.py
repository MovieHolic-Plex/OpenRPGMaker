#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) pixel-art generator for c35_modern_kr_buses.

Generates 6 Korean modern_city street buses & 119 fire pumper truck in elevated
3/4 RPG top-down view facing RIGHT (east), strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, zero #000000):

  1. mc-ogv2-prop-kr-city-bus-blue-r.png (80x48, 5x3) — Seoul cobalt low-floor trunk bus
  2. mc-ogv2-prop-kr-city-bus-r.png      (96x32, 6x2) — Seoul cobalt standard trunk bus
  3. mc-ogv2-prop-kr-express-bus-r.png   (96x48, 6x3) — Luxury highway express coach
  4. mc-ogv2-prop-kr-intercity-bus-r.png (96x32, 6x2) — Silver & cobalt intercity bus
  5. mc-ogv2-prop-kr-maeul-bus-r.png     (80x32, 5x2) — Emerald green neighborhood shuttle
  6. mc-ogv2-prop-kr-firetruck-r.png     (96x32, 6x2) — Korean 119 red fire pumper truck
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


def load_ramps(path: Path) -> dict[str, list[Color]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[Color] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    return R[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[Color] = [CLEAR] * (w * h)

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
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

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

    def save(self, out_path: Path) -> None:
        for px in self.buf:
            assert px[3] in (0, 255), f"Non-binary alpha {px}"
            if px[3] == 255:
                assert px[:3] != (0, 0, 0), "Pure black #000000 forbidden"
        os.makedirs(out_path.parent, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(out_path)


# -----------------------------------------------------------------------------
# Shared 3/4 Axonometric Bus Geometry & Detail Helpers
# -----------------------------------------------------------------------------
def dy_step(u: int, dx_d: int, dy_d: int) -> int:
    """Vertical Northward shift (-y) for East-depth column u in 0..dx_d."""
    return (u * dy_d + dx_d // 2) // dx_d


def ux_for_dy(dy: int, dx_d: int, dy_d: int) -> int:
    """Horizontal Eastward shift (+x) for roof row dy=y_rn-y in 0..dy_d."""
    return (dy * dx_d + dy_d // 2) // dy_d


def draw_34_shadow(
    cv: Canvas,
    x_l: int,
    x_r_nose: int,
    y_bot: int,
    dx_d: int,
    dy_d: int,
    sh_h: int,
) -> None:
    """Grounded 2-tone contact shadow matching South flank + 3/4 receding East bumper."""
    # Main under-body & South-flank drop shadow
    for sy in range(0, sh_h + 1):
        y = y_bot + sy
        inl = 3 if sy == sh_h else (1 if sy == sh_h - 1 else 0)
        inr = 2 if sy == sh_h else 0
        outer = C("asphalt", 0) if sy >= sh_h - 1 else C("ink", 0)
        cv.hline(x_l + 2 + inl, x_r_nose + 1 - inr, y, outer)
        if sy < sh_h - 1:
            cv.hline(x_l + 4 + inl, x_r_nose - 1 - inr, y, C("kuro", 0))

    # Angled 3/4 shadow wedge under the receding East front bumper
    for u in range(0, dx_d + 1):
        yb = y_bot - dy_step(u, dx_d, dy_d)
        for sy in range(1, sh_h + 1):
            col = C("asphalt", 0) if sy == sh_h or u >= dx_d - 1 else C("kuro", 0)
            cv.px(x_r_nose + u, yb + sy, col)
            if sy < sh_h:
                cv.px(x_r_nose + u + 1, yb + sy, C("asphalt", 0))


def draw_roof_slab(
    cv: Canvas,
    x_l: int,
    x_r: int,
    y_rn: int,
    dx_d: int,
    dy_d: int,
    *,
    palette_mode: str = "white",
    rib_xs: tuple[int, ...] = (),
    round_corners: bool = False,
) -> None:
    """Render broad planar/slightly-crowned 3/4 roof deck (30-40% vehicle height)."""
    for dy in range(0, dy_d + 1):
        y = y_rn - dy
        sx = ux_for_dy(dy, dx_d, dy_d)
        xl = x_l + sx
        xr = x_r + sx
        if round_corners and dy in (0, dy_d):
            xl += 1
            xr -= 1

        t = dy / max(1, dy_d)
        if palette_mode == "silver":
            if dy == dy_d:
                col = C("steel", 1)
            elif dy == dy_d - 1:
                col = C("coolwhite", 5)
            elif dy == 0:
                col = C("coolwhite", 5)
            elif t > 0.55:
                col = C("steel", 6)
            elif t > 0.25:
                col = C("steel", 5)
            else:
                col = C("steel", 4)
            edge_l, edge_r = C("steel", 1), C("steel", 2)
            rib_c = C("steel", 3)
        elif palette_mode == "pearl":
            if dy == dy_d:
                col = C("white", 1)
            elif dy == dy_d - 1:
                col = C("white", 6)
            elif dy == 0:
                col = C("cream", 6)
            elif t > 0.55:
                col = C("white", 6)
            elif t > 0.22:
                col = C("white", 5)
            else:
                col = C("cream", 5)
            edge_l, edge_r = C("white", 1), C("white", 2)
            rib_c = C("white", 3)
        elif palette_mode == "cream":
            if dy == dy_d:
                col = C("green", 0)
            elif dy == dy_d - 1:
                col = C("white", 6)
            elif dy == 0:
                col = C("cream", 6)
            elif t > 0.45:
                col = C("cream", 6)
            else:
                col = C("cream", 5)
            edge_l, edge_r = C("green", 0), C("cream", 2)
            rib_c = C("cream", 3)
        elif palette_mode == "crimson":
            if dy == dy_d:
                col = C("maple", 0)
            elif dy == dy_d - 1:
                col = C("red", 5)
            elif dy == 0:
                col = C("red", 5)
            elif t > 0.48:
                col = C("red", 4)
            else:
                col = C("red", 3)
            edge_l, edge_r = C("maple", 0), C("maple", 1)
            rib_c = C("red", 2)
        elif palette_mode == "treadplate":
            if dy == dy_d:
                col = C("kuro", 1)
            elif dy == 0:
                col = C("steel", 6)
            else:
                col = C("steel", 4) if dy % 2 == 0 else C("steel", 3)
            edge_l, edge_r = C("kuro", 1), C("kuro", 2)
            rib_c = C("steel", 5)
        else:
            # Default cool-white Seoul transit roof
            if dy == dy_d:
                col = C("coolwhite", 0)
            elif dy == dy_d - 1:
                col = C("white", 6)
            elif dy == 0:
                col = C("white", 6)
            elif t > 0.52:
                col = C("coolwhite", 5)
            elif t > 0.20:
                col = C("coolwhite", 4)
            else:
                col = C("coolwhite", 3)
            edge_l, edge_r = C("coolwhite", 0), C("coolwhite", 1)
            rib_c = C("coolwhite", 2)

        cv.hline(xl, xr, y, col)
        if palette_mode == "treadplate" and 1 <= dy <= dy_d - 1:
            for tx in range(xl + 2, xr - 1, 3):
                if (tx + dy) % 2 == 0:
                    cv.px(tx, y, C("steel", 5))
        for rx in rib_xs:
            if xl + 1 < rx + sx < xr - 1 and 1 <= dy <= dy_d - 1:
                cv.px(rx + sx, y, rib_c)
        cv.px(xl, y, edge_l)
        cv.px(xr, y, edge_r)


def draw_roof_box_34(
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
    east_col: Color,
    rim_dark: Color,
    fans: int = 0,
    louvers: bool = False,
) -> None:
    """Render a true 3-face 3/4 rooftop module (HVAC condenser, CNG pod, hatch)."""
    # 1px contact shadow along South & East base on roof
    yb_south = y_rn - dy_step(u0, dx_d, dy_d)
    cv.hline(bx0 + u0, bx1 + u0 + 1, yb_south + 1, rim_dark)
    for u in range(u0, u1 + 1):
        yb = y_rn - dy_step(u, dx_d, dy_d)
        cv.px(bx1 + u + 1, yb, rim_dark)

    # East receding front wall
    for u in range(u0, u1 + 1):
        yb = y_rn - dy_step(u, dx_d, dy_d)
        cv.vline(bx1 + u, yb - bh, yb, east_col)
        cv.px(bx1 + u, yb - bh, top_hi if u == u0 else rim_dark)

    # South facing side wall
    cv.rect(bx0 + u0, yb_south - bh + 1, bx1 + u0 - 1, yb_south, south_col)
    cv.vline(bx0 + u0, yb_south - bh + 1, yb_south, rim_dark)
    if louvers and bh >= 2:
        for lx in range(bx0 + u0 + 2, bx1 + u0 - 2, 2):
            cv.px(lx, yb_south - 1, C("kuro", 2))

    # Sunlit top deck of rooftop module
    for u in range(u0, u1 + 1):
        yt = y_rn - dy_step(u, dx_d, dy_d) - bh
        if u == u1:
            c = rim_dark
        elif u == u1 - 1 or u == u0:
            c = top_hi
        else:
            c = top_mid
        cv.hline(bx0 + u, bx1 + u, yt, c)
        cv.px(bx0 + u, yt, rim_dark if u == u1 else top_hi)

    # Circular condenser fan grilles foreshortened on top plane
    if fans > 0 and (u1 - u0) >= 3:
        uc = (u0 + u1) // 2
        yc = y_rn - dy_step(uc, dx_d, dy_d) - bh
        span = (bx1 - bx0) - 2
        for fi in range(fans):
            fcx = bx0 + 2 + uc + int((fi + 0.5) * span / fans)
            cv.hline(fcx - 1, fcx + 1, yc, C("kuro", 1))
            if u1 - u0 >= 4:
                cv.hline(fcx - 1, fcx + 1, yc + 1, C("kuro", 2))
            cv.px(fcx, yc, C("steel", 3))


def tint_glass_px(cv: Canvas, x: int, y: int, phase: int = 0, dark_bias: bool = False) -> None:
    """Crisp diagonal sky-sheen reflection on tinted bus glass."""
    d = (x + y * 2 + phase) % 13
    if d == 0:
        c = C("glass", 5) if not dark_bias else C("glass", 4)
    elif d in (1, 2):
        c = C("glass", 4) if not dark_bias else C("glass", 3)
    elif d == 5:
        c = C("glass", 3)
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
    curtain_col: Color | None = None,
    hand_straps: bool = False,
) -> None:
    """Recessed dark-framed passenger window bay with sky glint & interior cues."""
    cv.box(x0, y0, x1, y1, C("kuro", 0))
    cv.hline(x0 + 1, x1 - 1, y1, C("kuro", 1))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            tint_glass_px(cv, x, y, phase=phase, dark_bias=(y > (y0 + y1) // 2))

    if transom and (y1 - y0) >= 6:
        ty = y0 + 2
        cv.hline(x0 + 1, x1 - 1, ty, C("kuro", 1))

    if sliding_mullion and (x1 - x0) >= 6:
        mx = (x0 + x1) // 2
        cv.vline(mx, y0 + 1, y1 - 1, C("kuro", 1))

    if curtain_col is not None and (x1 - x0) >= 6:
        cv.px(x0 + 1, y0 + 1, curtain_col)
        cv.px(x0 + 2, y0 + 1, curtain_col)
        cv.px(x0 + 1, y0 + 2, curtain_col)
        cv.px(x1 - 1, y0 + 1, curtain_col)
        cv.px(x1 - 2, y0 + 1, curtain_col)
        cv.px(x1 - 1, y0 + 2, curtain_col)

    if hand_straps and (y1 - y0) >= 6:
        for sx in range(x0 + 2, x1 - 1, 3):
            cv.px(sx, y0 + 3, C("yellow", 3))


def draw_bifold_door(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    frame_col: Color,
    body_col: Color,
) -> None:
    """Korean city/shuttle bus bi-fold transit door with tall twin glass leaves & step."""
    cv.rect(x0, y0, x1, y1, frame_col)
    cv.box(x0, y0, x1, y1, C("kuro", 0))
    mx = (x0 + x1) // 2
    # Lower kick-panel & step well
    kick_y = y1 - 3 if (y1 - y0) >= 14 else y1 - 2
    cv.rect(x0 + 1, kick_y, x1 - 1, y1 - 1, body_col)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C("steel", 3))  # aluminum boarding step

    # Left & right vertical glass leaves
    for lx0, lx1 in ((x0 + 1, mx - 1), (mx + 1, x1 - 1)):
        if lx0 <= lx1:
            for y in range(y0 + 1, kick_y):
                for x in range(lx0, lx1 + 1):
                    tint_glass_px(cv, x, y, phase=3)
            # Yellow interior safety grab rail visible through lower glass
            if kick_y - y0 >= 6:
                cv.px(lx0, kick_y - 2, C("yellow", 4))

    # Central rubber door seal
    cv.vline(mx, y0 + 1, y1 - 1, C("kuro", 0))


def draw_east_front_cab(
    cv: Canvas,
    x_r: int,
    y_rn: int,
    h_side: int,
    dx_d: int,
    dy_d: int,
    *,
    max_rake: int,
    z_sign: int,
    z_belt: int,
    brow_col: Color,
    nose_hi: Color,
    nose_mid: Color,
    nose_dk: Color,
    bumper_col: Color,
    outline_col: Color,
    led_sign: bool = True,
    led_accent: Color | None = None,
    mirror_col: Color | None = None,
    fire_trim: bool = False,
) -> None:
    """Render full-width 3/4 receding East front face (LED board, windshield, headlights, mirrors)."""

    def rake_at(z: int) -> int:
        if z <= z_sign:
            return 0
        if z <= z_belt:
            span = max(1, z_belt - z_sign)
            return ((z - z_sign) * max_rake + span // 2) // span
        return max_rake

    for u in range(0, dx_d + 1):
        yt = y_rn - dy_step(u, dx_d, dy_d)
        for z in range(0, h_side + 1):
            rx = rake_at(z)
            prev_rx = rake_at(z - 1) if z > 0 else 0
            x = x_r + u + rx
            y = yt + z

            if u == 0:
                # Near-South front corner / A-pillar
                if z <= z_belt:
                    col = C("kuro", 0)
                elif z >= h_side - 1:
                    col = bumper_col
                else:
                    col = nose_hi
            elif u == dx_d:
                # Far-North right silhouette outline
                col = outline_col if z > z_belt else C("kuro", 0)
            else:
                # Interior of East front face (u = 1 .. dx_d - 1)
                if z == 0:
                    col = brow_col
                elif 1 <= z <= z_sign:
                    if led_sign:
                        col = C("kuro", 0)
                        if (z == z_sign or z == max(1, z_sign - 1)) and 2 <= u <= dx_d - 2:
                            if u == 2 and led_accent is not None:
                                col = led_accent
                            elif u % 2 == 1:
                                col = C("yellow", 5) if z < z_sign else C("orange", 4)
                            else:
                                col = C("orange", 3) if z == z_sign else C("kuro", 0)
                    else:
                        # Firetruck crimson forehead with white 119 pips
                        col = nose_mid
                        if z == z_sign and u in (dx_d // 2 - 1, dx_d // 2, dx_d // 2 + 1):
                            col = C("white", 6)
                elif z <= z_belt:
                    # Panoramic 3/4 front windshield
                    if z == z_belt:
                        # Dashboard & wiper cowl base
                        col = C("kuro", 0) if u % 3 == 0 else C("kuro", 1)
                    elif z == z_belt - 1 and u in (2, dx_d - 2):
                        col = C("kuro", 1)  # wiper blades
                    else:
                        d = (u * 2 + z) % 9
                        if d in (0, 1):
                            col = C("glass", 6) if d == 0 else C("glass", 5)
                        elif d in (2, 3):
                            col = C("glass", 4)
                        elif d in (4, 5):
                            col = C("glass", 3)
                        else:
                            col = C("glass", 2)
                elif z <= h_side - 2:
                    # Front nose panel, headlights, grille & commercial plate
                    hl_z0 = z_belt + max(1, (h_side - 2 - z_belt) // 2)
                    hl_z1 = min(h_side - 2, hl_z0 + 1)
                    if hl_z0 <= z <= hl_z1 and u in (1, 2):
                        # Near headlight cluster
                        col = C("white", 6) if u == 2 and z == hl_z0 else (
                            C("orange", 4) if u == 1 and z == hl_z1 else C("yellow", 5)
                        )
                    elif hl_z0 <= z <= hl_z1 and u in (dx_d - 2, dx_d - 1):
                        # Far headlight cluster
                        col = C("white", 6) if u == dx_d - 2 and z == hl_z0 else C("yellow", 5)
                    elif z == z_belt + 1 and 2 <= u <= dx_d - 2:
                        # Chrome/white front garnish bar
                        col = C("white", 6) if fire_trim else C("coolwhite", 4)
                    elif fire_trim and hl_z0 - 1 <= z <= hl_z1 and 3 <= u <= dx_d - 3:
                        # Firetruck radiator grille slats + red grille strobes
                        if u in (3, dx_d - 3) and z == hl_z0:
                            col = C("red", 5)
                        else:
                            col = C("steel", 4) if z % 2 == 0 else C("kuro", 1)
                    elif z == hl_z1 and (dx_d // 2 - 1) <= u <= (dx_d // 2 + 1):
                        # Yellow commercial Korean bus license plate (or white 119 plate)
                        col = C("white", 5) if fire_trim else C("yellow", 4)
                    else:
                        col = nose_mid if z < hl_z1 else nose_dk
                else:
                    # Heavy 3/4 front bumper
                    if z == h_side:
                        col = outline_col
                    else:
                        col = C("steel", 4) if fire_trim else bumper_col

            if prev_rx < rx:
                cv.px(x - 1, y, col if u > 0 else nose_hi)
            cv.px(x, y, col)

    # Transit rabbit-ear side-view mirrors (near left-down & far right-up)
    m_c = mirror_col if mirror_col is not None else C("kuro", 1)
    m_hi = C("white", 5) if mirror_col is not None else C("kuro", 3)
    # Near mirror jutting out from near A-pillar top
    ny = y_rn + z_sign + 1
    cv.hline(x_r - 2, x_r, ny, C("kuro", 0))
    cv.vline(x_r - 2, ny + 1, ny + (3 if h_side >= 18 else 2), m_c)
    cv.px(x_r - 2, ny + 1, m_hi)
    # Far mirror jutting out to the right of far A-pillar top
    fy = y_rn - dy_d + z_sign + 1
    fx = x_r + dx_d + 1
    cv.hline(fx - 1, fx + 1, fy, C("kuro", 0))
    cv.vline(fx + 1, fy + 1, fy + (3 if h_side >= 18 else 2), m_c)
    cv.px(fx + 1, fy + 1, m_hi)


def draw_bus_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    alloy: bool = False,
    red_hub: bool = False,
) -> None:
    """Deep-set 3/4 rubber bus/truck tire with dark wheel arch & multi-lug steel/alloy hub."""
    # Dark recessed wheel arch cutout
    for dy in range(-ry - 1, 2):
        for dx in range(-rx - 1, rx + 2):
            d = (dx * dx) / ((rx + 1.2) ** 2) + (dy * dy) / ((ry + 1.2) ** 2)
            if d <= 1.0:
                cv.px(cx + dx, cy + dy, C("kuro", 0))

    # Rubber tire + metallic wheel hub
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx * dx) / ((rx + 0.35) ** 2) + (dy * dy) / ((ry + 0.35) ** 2)
            if d <= 1.0:
                if d > 0.46:
                    if dy < 0 and dx <= 1:
                        col = C("kuro", 2)
                    elif dx < 0 and dy <= 1:
                        col = C("kuro", 1)
                    else:
                        col = C("kuro", 0)
                else:
                    if dx == 0 and dy == 0:
                        col = C("red", 3) if red_hub else C("kuro", 1)
                    elif dx <= 0 and dy <= 0:
                        col = C("white", 5) if alloy else C("steel", 5)
                    elif dx + dy <= 1:
                        col = C("steel", 5) if alloy else C("steel", 4)
                    else:
                        col = C("steel", 3) if alloy else C("steel", 2)
                cv.px(cx + dx, cy + dy, col)


# =============================================================================
# 1. mc-ogv2-prop-kr-city-bus-blue-r.png (80x48, 5x3)
# Seoul cobalt-blue low-floor trunk city bus (한국 파란 간선 저상 시내버스 동향 3/4)
# =============================================================================
def gen_city_bus_blue_80x48() -> None:
    cv = Canvas(80, 48)
    x_l, x_r = 3, 65
    y_rn = 17
    dx_d, dy_d = 8, 11   # Roof spans y=6..17 (12px deck + 3px CNG pod = 15px roof zone!)
    h_side = 22          # South body y=17..39
    y_bot = y_rn + h_side
    max_rake = 2

    draw_34_shadow(cv, x_l, x_r + max_rake, y_bot, dx_d, dy_d, sh_h=5)

    # 1A. Broad 3/4 Roof Deck (y=6..17)
    draw_roof_slab(
        cv, x_l, x_r, y_rn, dx_d, dy_d,
        palette_mode="white",
        rib_xs=(16, 36, 58),
    )

    # Rear roof escape hatch (3D low-profile lid)
    draw_roof_box_34(
        cv, 8, 13, y_rn, dx_d, dy_d, u0=3, u1=6, bh=1,
        top_hi=C("white", 6), top_mid=C("coolwhite", 4),
        south_col=C("coolwhite", 2), east_col=C("coolwhite", 1),
        rim_dark=C("coolwhite", 0),
    )
    # Mid-rear HVAC AC condenser unit with 3 circular fans
    draw_roof_box_34(
        cv, 18, 34, y_rn, dx_d, dy_d, u0=2, u1=6, bh=2,
        top_hi=C("white", 6), top_mid=C("coolwhite", 4),
        south_col=C("coolwhite", 2), east_col=C("coolwhite", 1),
        rim_dark=C("coolwhite", 0), fans=3, louvers=True,
    )
    # Forward Seoul Low-Floor Rooftop CNG Tank Fairing Hump (taller 3px aerodynamic pod!)
    draw_roof_box_34(
        cv, 38, 57, y_rn, dx_d, dy_d, u0=2, u1=6, bh=3,
        top_hi=C("white", 6), top_mid=C("coolwhite", 5),
        south_col=C("blue", 3), east_col=C("blue", 2),
        rim_dark=C("blue", 0), louvers=True,
    )
    # Crisp white upper shell cap on CNG hump South face
    yb_cng = y_rn - dy_step(2, dx_d, dy_d)
    cv.hline(40, 58, yb_cng - 2, C("coolwhite", 4))

    # 1B. South Side Facade (x=3..67, y=18..39)
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + (0 if z <= 3 else (1 if z <= 7 else max_rake))
        if y == 18:
            col = C("blue", 4)      # sunlit cobalt cantrail highlight
        elif y == 19:
            col = C("blue", 3)
        elif 20 <= y <= 28:
            col = C("kuro", 1)      # continuous black low-floor window band
        elif y in (29, 30):
            col = C("coolwhite", 5) if y == 29 else C("cream", 5)  # crisp cream-silver belt stripe
        elif 31 <= y <= 34:
            col = C("blue", 3) if y <= 32 else C("blue", 2)        # Seoul trunk cobalt blue
        elif 35 <= y <= 38:
            col = C("blue", 2) if y <= 36 else C("blue", 1)
        else:
            col = C("blue", 0)
        cv.hline(x_l, xr_y, y, col)

    # Rear vertical outline, engine vents & tail light cluster
    cv.vline(x_l, y_rn, y_bot, C("blue", 0))
    for vy in range(32, 37, 2):
        cv.hline(6, 10, vy, C("blue", 0))
    cv.rect(3, 29, 4, 35, C("red", 4))
    cv.px(4, 29, C("orange", 4))
    cv.px(4, 34, C("white", 5))

    # Low-floor wide tinted passenger windows (y=20..28)
    draw_window_bay(cv, 5, 20, 13, 28, phase=1, transom=True, hand_straps=True)
    draw_window_bay(cv, 14, 20, 22, 28, phase=4, transom=True, hand_straps=True)
    draw_window_bay(cv, 23, 20, 30, 28, phase=7, transom=True)
    draw_window_bay(cv, 40, 20, 48, 28, phase=2, transom=True, hand_straps=True)
    draw_window_bay(cv, 49, 20, 55, 28, phase=6, transom=True)

    # Middle & Front Low-Floor Bi-Fold Doors (reaching all the way down to y=38 curb!)
    draw_bifold_door(cv, 31, 20, 39, 38, frame_col=C("kuro", 1), body_col=C("blue", 2))
    draw_bifold_door(cv, 56, 20, 63, 38, frame_col=C("kuro", 1), body_col=C("blue", 2))

    # Seoul trunk route number stencil ("370" micro-glyphs) & wheelchair low-floor badge
    cv.rect(28, 30, 29, 31, C("yellow", 4))  # wheelchair / boarding bell badge beside mid door
    for gx in (42, 45, 48):
        cv.hline(gx, gx + 1, 32, C("white", 5))
        cv.px(gx + 1, 33, C("coolwhite", 4))
    # Side amber marker lamps
    cv.px(11, 37, C("orange", 4))
    cv.px(43, 37, C("orange", 4))
    cv.px(64, 37, C("orange", 4))

    # 1C. Receding 3/4 East Front Face (LED route sign, panoramic windshield, headlights, mirrors)
    draw_east_front_cab(
        cv, x_r, y_rn, h_side, dx_d, dy_d,
        max_rake=max_rake, z_sign=3, z_belt=12,
        brow_col=C("coolwhite", 4),
        nose_hi=C("blue", 4), nose_mid=C("blue", 3), nose_dk=C("blue", 2),
        bumper_col=C("kuro", 1), outline_col=C("blue", 0),
        led_sign=True, led_accent=C("teal", 4),
    )

    # 1D. Dual-Axle Low-Floor Bus Wheels
    draw_bus_wheel(cv, 17, 38, rx=5, ry=5)
    draw_bus_wheel(cv, 49, 38, rx=5, ry=5)

    cv.save(OUT_DIR / "mc-ogv2-prop-kr-city-bus-blue-r.png")


# =============================================================================
# 2. mc-ogv2-prop-kr-city-bus-r.png (96x32, 6x2)
# Longer 6-tile Seoul blue trunk city bus (한국 파란 간선 시내버스 동향 3/4)
# =============================================================================
def gen_city_bus_96x32() -> None:
    cv = Canvas(96, 32)
    x_l, x_r = 3, 81
    y_rn = 11
    dx_d, dy_d = 7, 8    # Roof deck y=3..11 + AC pod to y=2 -> 10px top zone (~38.5% height!)
    h_side = 14          # South body y=11..25
    y_bot = y_rn + h_side
    max_rake = 2

    draw_34_shadow(cv, x_l, x_r + max_rake, y_bot, dx_d, dy_d, sh_h=5)

    # 2A. Crisp 3/4 Roof Slab (y=3..11) + AC Pod & Twin Hatches
    draw_roof_slab(
        cv, x_l, x_r, y_rn, dx_d, dy_d,
        palette_mode="white",
        rib_xs=(15, 31, 47, 63, 75),
    )
    draw_roof_box_34(
        cv, 17, 23, y_rn, dx_d, dy_d, u0=2, u1=5, bh=1,
        top_hi=C("white", 6), top_mid=C("coolwhite", 4),
        south_col=C("coolwhite", 2), east_col=C("coolwhite", 1),
        rim_dark=C("coolwhite", 0),
    )
    draw_roof_box_34(
        cv, 43, 65, y_rn, dx_d, dy_d, u0=2, u1=5, bh=2,
        top_hi=C("white", 6), top_mid=C("coolwhite", 4),
        south_col=C("coolwhite", 2), east_col=C("coolwhite", 1),
        rim_dark=C("coolwhite", 0), fans=4, louvers=True,
    )
    draw_roof_box_34(
        cv, 70, 75, y_rn, dx_d, dy_d, u0=2, u1=5, bh=1,
        top_hi=C("white", 6), top_mid=C("coolwhite", 4),
        south_col=C("coolwhite", 2), east_col=C("coolwhite", 1),
        rim_dark=C("coolwhite", 0),
    )

    # 2B. South Side Facade (x=3..83, y=12..25)
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + (0 if z <= 2 else (1 if z <= 5 else max_rake))
        if y == 12:
            col = C("blue", 4)
        elif 13 <= y <= 17:
            col = C("kuro", 1)
        elif y == 18:
            col = C("coolwhite", 5)  # crisp silver-cream Seoul belt stripe
        elif 19 <= y <= 21:
            col = C("blue", 3)
        elif 22 <= y <= 24:
            col = C("blue", 2) if y <= 23 else C("blue", 1)
        else:
            col = C("blue", 0)
        cv.hline(x_l, xr_y, y, col)

    cv.vline(x_l, y_rn, y_bot, C("blue", 0))
    # Rear engine vents & tail lights
    cv.hline(6, 11, 20, C("blue", 0))
    cv.hline(6, 11, 22, C("blue", 0))
    cv.rect(3, 19, 4, 23, C("red", 4))
    cv.px(4, 19, C("orange", 4))

    # 6-tile panoramic city bus windows (y=13..17)
    for wx0, wx1, ph in ((5, 14, 0), (15, 25, 3), (26, 36, 6), (47, 58, 2), (59, 70, 5)):
        draw_window_bay(cv, wx0, 13, wx1, 17, phase=ph, sliding_mullion=True)

    # Middle & Front Bi-Fold Doors
    draw_bifold_door(cv, 38, 13, 45, 24, frame_col=C("kuro", 1), body_col=C("blue", 2))
    draw_bifold_door(cv, 72, 13, 79, 24, frame_col=C("kuro", 1), body_col=C("blue", 2))

    # Route decals & amber side repeaters
    for gx in (50, 53, 56):
        cv.px(gx, 20, C("white", 5))
    cv.px(36, 19, C("orange", 4))
    cv.px(60, 23, C("orange", 4))

    # 2C. Receding 3/4 East Front Face
    draw_east_front_cab(
        cv, x_r, y_rn, h_side, dx_d, dy_d,
        max_rake=max_rake, z_sign=2, z_belt=7,
        brow_col=C("coolwhite", 4),
        nose_hi=C("blue", 4), nose_mid=C("blue", 3), nose_dk=C("blue", 2),
        bumper_col=C("kuro", 1), outline_col=C("blue", 0),
        led_sign=True, led_accent=C("blue", 4),
    )

    # 2D. Bus Wheels
    draw_bus_wheel(cv, 21, 24, rx=4, ry=4)
    draw_bus_wheel(cv, 64, 24, rx=4, ry=4)

    cv.save(OUT_DIR / "mc-ogv2-prop-kr-city-bus-r.png")


# =============================================================================
# 3. mc-ogv2-prop-kr-express-bus-r.png (96x48, 6x3)
# Tall luxury Korean highway express coach (한국 우등 고속버스 동향 3/4)
# =============================================================================
def gen_express_bus_96x48() -> None:
    cv = Canvas(96, 48)
    x_l, x_r = 3, 80
    y_rn = 17
    dx_d, dy_d = 8, 11   # Streamlined roof y=6..17 + AC pod to y=3 -> 15px top zone (39.5%!)
    h_side = 22          # High-decker coach side y=17..39
    y_bot = y_rn + h_side
    max_rake = 3         # Aerodynamic highway coach rake

    draw_34_shadow(cv, x_l, x_r + max_rake, y_bot, dx_d, dy_d, sh_h=5)

    # 3A. Broad Pearl-White & Silver Streamlined Roof (y=6..17)
    draw_roof_slab(
        cv, x_l, x_r, y_rn, dx_d, dy_d,
        palette_mode="pearl",
        rib_xs=(18, 35, 50),
        round_corners=True,
    )
    # Subtle rear high-decker roof spoiler lip (x=4..6 across 3/4 roof)
    for dy in range(1, dy_d):
        sx = ux_for_dy(dy, dx_d, dy_d)
        cv.px(x_l + sx + 1, y_rn - dy, C("red", 3))

    # Rear emergency hatch + Sleek forward Universe rooftop HVAC pod
    draw_roof_box_34(
        cv, 20, 27, y_rn, dx_d, dy_d, u0=3, u1=6, bh=1,
        top_hi=C("white", 6), top_mid=C("white", 4),
        south_col=C("white", 3), east_col=C("white", 2),
        rim_dark=C("white", 1),
    )
    draw_roof_box_34(
        cv, 51, 73, y_rn, dx_d, dy_d, u0=2, u1=6, bh=3,
        top_hi=C("white", 6), top_mid=C("coolwhite", 5),
        south_col=C("white", 3), east_col=C("white", 2),
        rim_dark=C("white", 1), fans=3, louvers=True,
    )

    # 3B. High-Decker Pearl-White South Flank + Gold/Crimson Sweeping Wave Livery (y=18..39)
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + ((z - 3) * max_rake // 9 if 3 < z <= 12 else (0 if z <= 3 else max_rake))
        for x in range(x_l, xr_y + 1):
            if y == 18:
                col = C("white", 6)
            elif 19 <= y <= 27:
                col = C("kuro", 0)  # frameless flush VIP tinted glass ribbon
            else:
                # Base pearl-white & warm cream body
                if y <= 31:
                    col = C("white", 5)
                elif y <= 35:
                    col = C("cream", 5) if y <= 33 else C("white", 4)
                elif y <= 38:
                    col = C("white", 3) if y <= 37 else C("white", 2)
                else:
                    col = C("white", 0)

                # Classic Korean Express Bus Dynamic Gold & Crimson Wave Ribbon!
                # Sweeps gracefully upward toward the rear (left) and dips near front wheel
                wave_center = 29.2 + 6.2 * ((x - x_l) / 76.0) - 1.2 * math.sin((x - x_l) / 14.0)
                dy_w = y - wave_center
                if -1.6 <= dy_w <= -0.3:
                    col = C("yellow", 5) if dy_w < -1.0 else C("yellow", 4)   # warm gold upper crest
                elif -0.3 < dy_w <= 1.5:
                    col = C("red", 4) if dy_w < 0.6 else C("red", 3)         # crimson express ribbon
                elif 1.5 < dy_w <= 2.4:
                    col = C("orange", 4)                                     # warm gold-orange trim
            cv.px(x, y, col)

    cv.vline(x_l, y_rn, y_bot, C("white", 0))

    # 5 Tall Panoramic VIP Tinted Windows with warm gold pleated curtains (y=19..27)
    curtain_c = C("yellow", 4)
    for wx0, wx1, ph in ((5, 17, 0), (18, 31, 3), (32, 45, 6), (46, 59, 2), (60, 72, 5)):
        draw_window_bay(cv, wx0, 19, wx1, 27, phase=ph, curtain_col=curtain_c)
    # Sleek red/gold roof-pillar aero swoop behind front door (Universe signature!)
    cv.line(72, 27, 74, 18, C("red", 3))
    cv.line(73, 27, 75, 18, C("yellow", 4))

    # Forward VIP Swing Coach Entry Door (x=75..80, y=20..38)
    cv.box(75, 20, 80, 38, C("white", 1))
    for y in range(21, 29):
        for x in range(76, 80):
            tint_glass_px(cv, x, y, phase=4)
    cv.hline(76, 79, 29, C("kuro", 1))
    cv.px(76, 32, C("steel", 3))  # recessed coach door handle

    # 3 Under-Floor Belly Luggage Bay Doors (x=25..60, y=31..38)
    for bx in (25, 37, 49, 60):
        cv.vline(bx, 31, 38, C("white", 1))
    cv.hline(25, 60, 31, C("white", 2))
    for hx in (30, 42, 54):
        cv.hline(hx, hx + 2, 37, C("kuro", 1))
        cv.px(hx + 1, 37, C("steel", 5))

    # Rear engine louver grilles & tall vertical express coach tail lamps
    for vy in range(32, 38, 2):
        cv.hline(6, 11, vy, C("white", 1))
    cv.rect(3, 27, 5, 35, C("red", 4))
    cv.vline(4, 28, 30, C("orange", 5))
    cv.px(4, 34, C("white", 6))

    # 3C. Receding 3/4 East Front Face (express LED matrix, raked windshield, white coach mirrors)
    draw_east_front_cab(
        cv, x_r, y_rn, h_side, dx_d, dy_d,
        max_rake=max_rake, z_sign=3, z_belt=12,
        brow_col=C("white", 5),
        nose_hi=C("white", 6), nose_mid=C("white", 5), nose_dk=C("red", 3),
        bumper_col=C("white", 3), outline_col=C("white", 0),
        led_sign=True, led_accent=C("red", 4),
        mirror_col=C("white", 4),
    )

    # 3D. Highway Coach Chrome-Alloy Wheels
    draw_bus_wheel(cv, 18, 38, rx=5, ry=5, alloy=True)
    draw_bus_wheel(cv, 67, 38, rx=5, ry=5, alloy=True)

    cv.save(OUT_DIR / "mc-ogv2-prop-kr-express-bus-r.png")


# =============================================================================
# 4. mc-ogv2-prop-kr-intercity-bus-r.png (96x32, 6x2)
# Sleek silver & cobalt-blue intercity highway bus (한국 은색·코발트 시외직행 우등버스 동향 3/4)
# =============================================================================
def gen_intercity_bus_96x32() -> None:
    cv = Canvas(96, 32)
    x_l, x_r = 3, 80
    y_rn = 11
    dx_d, dy_d = 7, 8    # Silver roof y=3..11 + twin AC pods to y=2 -> 10px top zone (~38.5%!)
    h_side = 14          # South body y=11..25
    y_bot = y_rn + h_side
    max_rake = 3

    draw_34_shadow(cv, x_l, x_r + max_rake, y_bot, dx_d, dy_d, sh_h=5)

    # 4A. Metallic Silver Roof Plane (y=3..11) + Twin Rooftop AC Pods
    draw_roof_slab(
        cv, x_l, x_r, y_rn, dx_d, dy_d,
        palette_mode="silver",
        rib_xs=(18, 44, 70),
        round_corners=True,
    )
    draw_roof_box_34(
        cv, 11, 16, y_rn, dx_d, dy_d, u0=2, u1=5, bh=1,
        top_hi=C("coolwhite", 5), top_mid=C("steel", 5),
        south_col=C("steel", 3), east_col=C("steel", 2),
        rim_dark=C("steel", 1),
    )
    # Twin HVAC AC units (rear-mid & front-mid)
    for ax0, ax1 in ((24, 39), (51, 66)):
        draw_roof_box_34(
            cv, ax0, ax1, y_rn, dx_d, dy_d, u0=2, u1=5, bh=2,
            top_hi=C("coolwhite", 5), top_mid=C("steel", 5),
            south_col=C("steel", 3), east_col=C("steel", 2),
            rim_dark=C("steel", 1), fans=2, louvers=True,
        )

    # 4B. Silver & Deep Cobalt-Blue Intercity Flank (y=12..25)
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + ((z - 2) * max_rake // 5 if 2 < z <= 7 else (0 if z <= 2 else max_rake))
        for x in range(x_l, xr_y + 1):
            if y == 12:
                col = C("steel", 6)
            elif 13 <= y <= 17:
                col = C("kuro", 0)
            elif y in (18, 19, 20):
                # Deep cobalt intercity belt band with bright dynamic diagonal slash!
                slash = x - (y - 18) * 3
                if 62 <= slash <= 66:
                    col = C("coolwhite", 5) if slash <= 63 else C("teal", 4)
                elif 12 <= slash <= 15:
                    col = C("blue", 4)
                else:
                    col = C("blue", 3) if y == 18 else C("blue", 2)
            elif 21 <= y <= 24:
                col = C("steel", 5) if y == 21 else (C("steel", 4) if y <= 23 else C("steel", 2))
            else:
                col = C("steel", 0)
            cv.px(x, y, col)

    cv.vline(x_l, y_rn, y_bot, C("steel", 0))

    # Flush panoramic dark tinted highway windows (y=13..17)
    for wx0, wx1, ph in ((5, 17, 1), (18, 31, 4), (32, 45, 0), (46, 59, 3), (60, 72, 6)):
        draw_window_bay(cv, wx0, 13, wx1, 17, phase=ph)

    # Forward Swing Coach Door (x=74..79, y=13..24)
    cv.box(74, 13, 79, 24, C("steel", 1))
    for y in range(14, 18):
        for x in range(75, 79):
            tint_glass_px(cv, x, y, phase=2)
    cv.px(75, 20, C("kuro", 1))

    # Under-body baggage bay seams & latches (x=27..60, y=20..24)
    for bx in (27, 38, 49, 60):
        cv.vline(bx, 20, 24, C("steel", 1))
    for hx in (32, 43, 54):
        cv.px(hx, 23, C("kuro", 1))

    # Rear engine louvers & tail lamps
    cv.hline(6, 11, 21, C("steel", 1))
    cv.hline(6, 11, 23, C("steel", 1))
    cv.rect(3, 19, 4, 23, C("red", 4))
    cv.px(4, 19, C("orange", 4))

    # 4C. Receding 3/4 East Front Face
    draw_east_front_cab(
        cv, x_r, y_rn, h_side, dx_d, dy_d,
        max_rake=max_rake, z_sign=2, z_belt=7,
        brow_col=C("steel", 5),
        nose_hi=C("steel", 6), nose_mid=C("blue", 3), nose_dk=C("steel", 4),
        bumper_col=C("steel", 2), outline_col=C("steel", 0),
        led_sign=True, led_accent=C("orange", 4),
        mirror_col=C("blue", 2),
    )

    # 4D. Alloy Coach Wheels
    draw_bus_wheel(cv, 19, 24, rx=4, ry=4, alloy=True)
    draw_bus_wheel(cv, 66, 24, rx=4, ry=4, alloy=True)

    cv.save(OUT_DIR / "mc-ogv2-prop-kr-intercity-bus-r.png")


# =============================================================================
# 5. mc-ogv2-prop-kr-maeul-bus-r.png (80x32, 5x2)
# Compact Korean emerald/meadow-green neighborhood shuttle bus (한국 초록 마을버스 동향 3/4)
# =============================================================================
def gen_maeul_bus_80x32() -> None:
    cv = Canvas(80, 32)
    x_l, x_r = 5, 65     # Compact Hyundai County / Green City 5-tile proportions
    y_rn = 11
    dx_d, dy_d = 6, 8    # Light cream roof y=3..11 + AC box to y=2 -> 10px top zone (~38.5%!)
    h_side = 14          # Cozy shuttle flank y=11..25
    y_bot = y_rn + h_side
    max_rake = 2

    draw_34_shadow(cv, x_l, x_r + max_rake, y_bot, dx_d, dy_d, sh_h=5)

    # 5A. Light Cream-White Roof Plane (y=3..11) + Compact AC Box & Vent Hatch
    draw_roof_slab(
        cv, x_l, x_r, y_rn, dx_d, dy_d,
        palette_mode="cream",
        rib_xs=(23, 51),
        round_corners=True,
    )
    draw_roof_box_34(
        cv, 14, 19, y_rn, dx_d, dy_d, u0=2, u1=4, bh=1,
        top_hi=C("white", 6), top_mid=C("cream", 5),
        south_col=C("cream", 3), east_col=C("cream", 2),
        rim_dark=C("green", 0),
    )
    draw_roof_box_34(
        cv, 30, 46, y_rn, dx_d, dy_d, u0=2, u1=5, bh=2,
        top_hi=C("white", 6), top_mid=C("cream", 6),
        south_col=C("cream", 3), east_col=C("cream", 2),
        rim_dark=C("green", 0), fans=2, louvers=True,
    )

    # 5B. Fresh Meadow-Green & Pale Cream South Flank (y=12..25)
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + (0 if z <= 2 else (1 if z <= 5 else max_rake))
        if y == 12:
            col = C("green", 4)     # sunlit meadow-green shoulder
        elif 13 <= y <= 17:
            col = C("green", 2)     # body-colored pillars around cozy County windows
        elif y in (18, 19):
            col = C("cream", 6) if y == 18 else C("cream", 5)  # pale cream neighborhood band!
        elif 20 <= y <= 22:
            col = C("green", 3) if y == 20 else C("green", 2)
        elif y in (23, 24):
            col = C("green", 1)
        else:
            col = C("green", 0)
        cv.hline(x_l, xr_y, y, col)

    cv.vline(x_l, y_rn, y_bot, C("green", 0))
    # Rear grille & compact tail lights
    cv.hline(7, 10, 21, C("green", 0))
    cv.rect(5, 19, 6, 23, C("red", 4))
    cv.px(6, 19, C("orange", 4))

    # Cozy neighborhood shuttle sliding windows + driver window
    for wx0, wx1, ph in ((7, 16, 1), (18, 27, 4), (29, 37, 0)):
        draw_window_bay(cv, wx0, 13, wx1, 17, phase=ph, sliding_mullion=True)
    # Driver side window ahead of folding door
    draw_window_bay(cv, 49, 13, 63, 17, phase=3, sliding_mullion=True)

    # Mid-front Bi-Fold Shuttle Door (classic Hyundai County layout at x=39..46!)
    draw_bifold_door(cv, 39, 13, 46, 24, frame_col=C("green", 1), body_col=C("green", 2))

    # Cute village-bus route badge ("03" pips) on cream stripe & green lower panel
    cv.hline(23, 26, 18, C("green", 3))
    cv.px(31, 21, C("cream", 6))
    cv.px(33, 21, C("cream", 6))
    cv.px(59, 22, C("orange", 4))

    # 5C. Receding 3/4 East Front Face
    draw_east_front_cab(
        cv, x_r, y_rn, h_side, dx_d, dy_d,
        max_rake=max_rake, z_sign=2, z_belt=7,
        brow_col=C("cream", 5),
        nose_hi=C("green", 4), nose_mid=C("green", 3), nose_dk=C("green", 2),
        bumper_col=C("kuro", 2), outline_col=C("green", 0),
        led_sign=True, led_accent=C("green", 4),
    )

    # 5D. Shorter-Wheelbase Compact Shuttle Wheels
    draw_bus_wheel(cv, 18, 24, rx=4, ry=4)
    draw_bus_wheel(cv, 54, 24, rx=4, ry=4)

    cv.save(OUT_DIR / "mc-ogv2-prop-kr-maeul-bus-r.png")


# =============================================================================
# 6. mc-ogv2-prop-kr-firetruck-r.png (96x32, 6x2)
# Korean 119 red fire pumper truck facing right in 3/4 top-down (한국 119 소방펌프차 동향 3/4)
# =============================================================================
def gen_firetruck_96x32() -> None:
    cv = Canvas(96, 32)
    x_l, x_pumper_r = 3, 56
    x_cab_l, x_r = 58, 82
    y_rn = 11
    dx_d, dy_d = 7, 8    # Roof deck y=3..11 + lightbar/nozzle to y=1..2 -> 10px top zone (~38.5%!)
    h_side = 14          # Truck body y=11..25
    y_bot = y_rn + h_side
    max_rake = 2

    draw_34_shadow(cv, x_l, x_r + max_rake + 1, y_bot, dx_d, dy_d, sh_h=5)

    # 6A. Rear Pumper Aluminum Treadplate Roof Deck (x=3..56, y=3..11) + Hose Bed, Monitor & Ladder!
    draw_roof_slab(
        cv, x_l, x_pumper_r, y_rn, dx_d, dy_d,
        palette_mode="treadplate",
    )
    # Crimson upper perimeter coaming along pumper roof edges
    cv.hline(x_l, x_pumper_r, y_rn, C("red", 4))
    cv.hline(x_l + dx_d, x_pumper_r + dx_d, y_rn - dy_d, C("maple", 0))

    # Coiled Canvas Fire Hose Bed in 3/4 on rear-left roof deck (x=8..25, u=3..6)
    draw_roof_box_34(
        cv, 7, 24, y_rn, dx_d, dy_d, u0=3, u1=6, bh=2,
        top_hi=C("cream", 5), top_mid=C("straw", 4),
        south_col=C("red", 2), east_col=C("maple", 1),
        rim_dark=C("maple", 0),
    )
    # Individual packed fire-hose folds + brass nozzle couplings on hose bed top
    for u in range(3, 6):
        yh = y_rn - dy_step(u, dx_d, dy_d) - 2
        for hx in range(8 + u, 24 + u, 2):
            cv.px(hx, yh, C("cream", 6) if u == 4 else C("straw", 3))
            cv.px(hx + 1, yh, C("straw", 2))
        cv.px(23 + u, yh, C("yellow", 5))

    # Chrome Roof Water Monitor / Deluge Cannon & Red Valve Wheel (x=28..37, y=2..7)
    ym = y_rn - dy_step(4, dx_d, dy_d)
    cv.rect(29, ym - 3, 33, ym - 1, C("steel", 4))
    cv.hline(30, 37, ym - 4, C("steel", 6))  # chrome monitor nozzle pointing East!
    cv.px(37, ym - 4, C("yellow", 5))        # brass nozzle tip
    cv.hline(28, 30, ym - 2, C("red", 4))    # red valve handwheel

    # Folded Aluminum Extension Ladder resting along near half of roof deck (x=18..57, y=7..10)
    cv.hline(19, 57, 10, C("kuro", 0))       # 1px drop shadow on deck
    cv.hline(18, 57, 7, C("steel", 5))       # far aluminum ladder rail
    cv.hline(18, 56, 9, C("white", 6))       # near sunlit aluminum ladder rail
    for rx in range(20, 56, 4):
        cv.vline(rx, 7, 9, C("steel", 6))    # ladder rungs
        cv.px(rx + 1, 8, C("kuro", 1))

    # Structural shadow gap between pumper tank body & double crew cab (x=57)
    for dy in range(0, dy_d + 1):
        sx = ux_for_dy(dy, dx_d, dy_d)
        cv.px(57 + sx, y_rn - dy, C("kuro", 0))
    cv.vline(57, y_rn + 1, y_bot - 1, C("kuro", 0))

    # 6B. Double-Cab Crimson Roof (x=58..82, y=3..11) + Full-Width Red/Blue Flashing Lightbar!
    draw_roof_slab(
        cv, x_cab_l, x_r, y_rn, dx_d, dy_d,
        palette_mode="crimson",
    )
    # White "119" aerial ID markings on crimson crew-cab roof
    y_id = y_rn - dy_step(3, dx_d, dy_d)
    for ix in (64, 66, 68):
        cv.vline(ix, y_id - 1, y_id, C("white", 6))

    # Full-width 3/4 Emergency Flashing Lightbar tilted across cab roof front (x_base=75..78, u=1..6)
    for u in range(1, dx_d):
        yl = y_rn - dy_step(u, dx_d, dy_d)
        bx = 75 + u
        # Plinth shadow
        cv.hline(bx, bx + 2, yl, C("maple", 0))
        if u <= 2:
            # Near half: blazing crimson 119 strobe
            cv.hline(bx, bx + 2, yl - 2, C("red", 5))
            cv.hline(bx, bx + 2, yl - 1, C("red", 4))
            cv.px(bx + 1, yl - 2, C("orange", 5))
        elif u == 3:
            # Center piercing white strobe
            cv.hline(bx, bx + 2, yl - 2, C("white", 6))
            cv.hline(bx, bx + 2, yl - 1, C("coolwhite", 4))
        else:
            # Far half: bright cobalt-blue emergency strobe!
            cv.hline(bx, bx + 2, yl - 2, C("blue", 5))
            cv.hline(bx, bx + 2, yl - 1, C("blue", 3))
            cv.px(bx + 1, yl - 2, C("glass", 6))

    # 6C. South Side Facade: Rear Pumper Shutters & Pump Manifold + Right Double Crew Cab (y=12..25)
    for y in range(y_rn + 1, y_bot + 1):
        z = y - y_rn
        xr_y = x_r + (0 if z <= 2 else (1 if z <= 5 else max_rake))
        for x in range(x_l, xr_y + 1):
            if x == 57:
                continue
            if y == 12:
                col = C("red", 5) if x >= x_cab_l else C("red", 4)
            elif y in (18, 19) and x >= x_cab_l:
                # Reflective white Korean 119 stripe across double cab!
                col = C("white", 6) if y == 18 else C("coolwhite", 4)
            elif y == 23 and x < x_pumper_r:
                # Aluminum diamond-plate lower step valance along pumper body
                col = C("steel", 5) if x % 2 == 0 else C("steel", 3)
            elif y <= 17:
                col = C("red", 3)
            elif y <= 22:
                col = C("red", 3) if y <= 20 else C("red", 2)
            elif y == 24:
                col = C("maple", 2)
            else:
                col = C("maple", 0)
            cv.px(x, y, col)

    cv.vline(x_l, y_rn, y_bot, C("maple", 0))
    # Rear red/white high-visibility chevrons & rear beacon
    for y in range(13, 23):
        cv.px(4, y, C("white", 6) if (y // 2) % 2 == 0 else C("red", 4))
    cv.px(3, 13, C("red", 5))
    cv.px(3, 20, C("orange", 4))

    # 3 Silver Roll-Up Aluminum Equipment Shutters on pumper body (y=14..22)
    for sx0, sx1 in ((6, 17), (31, 42), (44, 55)):
        cv.box(sx0, 14, sx1, 22, C("kuro", 1))
        for sy in range(15, 21):
            slat_c = C("steel", 6) if sy % 2 == 1 else C("steel", 4)
            cv.hline(sx0 + 1, sx1 - 1, sy, slat_c)
        # Yellow/chrome bottom shutter pull bar
        cv.hline(sx0 + 1, sx1 - 1, 21, C("yellow", 4))
        cv.px((sx0 + sx1) // 2, 21, C("orange", 4))

    # Mid-ship Chrome Pump Manifold & Pressure Gauge Panel (x=19..29, y=14..22)
    cv.rect(19, 14, 29, 22, C("kuro", 0))
    cv.box(19, 14, 29, 22, C("steel", 2))
    # Top row: pressure gauges
    for gx in (21, 24, 27):
        cv.px(gx, 15, C("white", 6))
        cv.px(gx, 16, C("steel", 4))
    # Color-coded pump valve levers
    cv.px(21, 18, C("red", 4))
    cv.px(24, 18, C("blue", 4))
    cv.px(27, 18, C("yellow", 4))
    # Chrome large-diameter hose intake/discharge couplings
    cv.rect(20, 20, 22, 21, C("steel", 6))
    cv.rect(25, 20, 27, 21, C("steel", 5))
    cv.px(21, 20, C("yellow", 4))

    # Scene floodlights along upper pumper valance (y=12..13)
    for lx in (11, 36, 49):
        cv.hline(lx, lx + 1, 13, C("white", 6))

    # Double Crew Cab Windows, Door Seams & Chrome Grab Bars (x=58..83)
    draw_window_bay(cv, 60, 13, 68, 17, phase=2)   # Rear firefighter crew window
    draw_window_bay(cv, 71, 13, 81, 17, phase=5)   # Front driver/officer window
    cv.vline(69, 13, 23, C("maple", 0))            # Crew door seam
    cv.vline(59, 15, 21, C("steel", 5))            # Chrome vertical grab rail
    cv.vline(70, 18, 21, C("steel", 5))
    # Red "119" stencil breaking the white reflective stripe on front door!
    cv.px(75, 18, C("red", 4))
    cv.px(77, 18, C("red", 4))
    cv.px(79, 18, C("red", 4))

    # 6D. Receding 3/4 East Front Cab + Extended Heavy Steel Winch Bumper
    draw_east_front_cab(
        cv, x_r, y_rn, h_side, dx_d, dy_d,
        max_rake=max_rake, z_sign=2, z_belt=7,
        brow_col=C("red", 4),
        nose_hi=C("red", 5), nose_mid=C("red", 3), nose_dk=C("red", 2),
        bumper_col=C("steel", 4), outline_col=C("maple", 0),
        led_sign=False, fire_trim=True,
    )
    # Extended heavy steel front pump/winch bumper jutting 1px East
    for u in range(0, dx_d + 1):
        yb = y_bot - dy_step(u, dx_d, dy_d)
        bx = x_r + max_rake + u + 1
        cv.px(bx, yb - 1, C("steel", 5) if u < dx_d else C("kuro", 1))
        cv.px(bx, yb, C("kuro", 1))

    # 6E. Heavy-Duty Firetruck Wheels with Crimson Axle Hubs
    draw_bus_wheel(cv, 17, 24, rx=5, ry=4, red_hub=True)
    draw_bus_wheel(cv, 68, 24, rx=5, ry=4, red_hub=True)

    cv.save(OUT_DIR / "mc-ogv2-prop-kr-firetruck-r.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    gen_city_bus_blue_80x48()
    gen_city_bus_96x32()
    gen_express_bus_96x48()
    gen_intercity_bus_96x32()
    gen_maeul_bus_80x32()
    gen_firetruck_96x32()
    print(f"Generated 6 Korean modern buses & 119 firetruck -> {OUT_DIR}")


if __name__ == "__main__":
    main()
