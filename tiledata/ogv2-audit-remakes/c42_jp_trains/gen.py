#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) pixel-art generator for c42_jp_trains.

Authors all 7 `jp_city` Tokyo JR commuter train remake sprites (E231/E233-style
brushed stainless-steel EMUs in 8-tile 128x64 and 10-tile 160x64 variants) in
elevated 3/4 RPG top-down perspective facing East (right).

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`:
  - Palette violations: pv = 0
  - Binary alpha only (0 or 255): av = 0
  - Pure black (#000000) pixels: 0
  - Broad 3/4 roof deck (~36-40% of train height) with longitudinal ribs,
    modular AU726 HVAC condenser pods, folded diamond pantograph on porcelain
    insulators, roof ventilators, and digital JR radio antennas.
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in R.values()
    for c in cols
}


def C(ramp: str, idx: int) -> Color:
    return R[ramp][idx]


@dataclass(frozen=True)
class JRLivery:
    """Locked fable-city.json color specification for a Tokyo JR commuter line."""

    code: str
    line_name: str
    stripe_hi: Color     # Top sunlit edge of waist stripe
    stripe_mid: Color    # Primary vivid JR line band color
    stripe_dk: Color     # Lower shaded bevel of waist stripe
    stripe_deep: Color   # Deep shadow / East nose far edge of stripe
    header_hi: Color     # Upper header band highlight
    header_mid: Color    # Upper header band main tone
    badge_col: Color     # Front LED headsign route badge accent
    pinstripe: Color | None = None  # Optional crisp accent line


LIVERIES: dict[str, JRLivery] = {
    # Classic Chuo Line Rapid — Vermilion-Orange (中央線快速)
    "orange": JRLivery(
        code="orange",
        line_name="Chuo Line Vermilion-Orange",
        stripe_hi=C("orange", 4),
        stripe_mid=C("red", 4),
        stripe_dk=C("orange", 3),
        stripe_deep=C("red", 2),
        header_hi=C("orange", 4),
        header_mid=C("red", 4),
        badge_col=C("orange", 4),
        pinstripe=C("white", 6),
    ),
    # Keihin-Tohoku Line — Sky Blue (京浜東北線)
    "blue": JRLivery(
        code="blue",
        line_name="Keihin-Tohoku Line Sky-Blue",
        stripe_hi=C("blue", 5),
        stripe_mid=C("blue", 4),
        stripe_dk=C("blue", 3),
        stripe_deep=C("blue", 2),
        header_hi=C("blue", 5),
        header_mid=C("blue", 4),
        badge_col=C("blue", 4),
        pinstripe=C("white", 6),
    ),
    # Yamanote Line — Fresh Uguisu Emerald-Lime Green (山手線)
    "green": JRLivery(
        code="green",
        line_name="Yamanote Line Emerald-Lime",
        stripe_hi=C("foliage", 6),
        stripe_mid=C("foliage", 5),
        stripe_dk=C("green", 3),
        stripe_deep=C("green", 2),
        header_hi=C("foliage", 6),
        header_mid=C("foliage", 5),
        badge_col=C("foliage", 5),
        pinstripe=C("white", 6),
    ),
    # Chuo-Sobu Line Local — Canary Yellow (総武緩行線)
    "yellow": JRLivery(
        code="yellow",
        line_name="Sobu Line Canary-Yellow",
        stripe_hi=C("yellow", 5),
        stripe_mid=C("yellow", 4),
        stripe_dk=C("yellow", 3),
        stripe_deep=C("yellow", 2),
        header_hi=C("yellow", 5),
        header_mid=C("yellow", 4),
        badge_col=C("yellow", 4),
        pinstripe=C("coolwhite", 5),
    ),
}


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

    def save(self, out_path: Path) -> None:
        for idx, px in enumerate(self.buf):
            assert px[3] in (0, 255), f"Non-binary alpha {px} at {idx}"
            if px[3] == 255:
                rgb = (px[0], px[1], px[2])
                assert rgb != (0, 0, 0), f"Pure black #000000 at {idx}"
                assert rgb in ALLOWED_RGB, f"Palette violation {rgb} at {idx}"
        os.makedirs(out_path.parent, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(out_path)


# -----------------------------------------------------------------------------
# 3/4 Axonometric Projection Helpers (Facing East / Right)
# -----------------------------------------------------------------------------
DX_D = 11   # Eastward depth shift across train width
DY_D = 16   # Northward vertical roof span (17px roof slab y=9..25!)
Y_RN = 25   # South roof cantrail row
H_SIDE = 23 # South stainless side wall height (y=26..48)
Y_BOT = Y_RN + H_SIDE  # y=48 lower body sill


def ux_for_dy(dy: int, dx_d: int = DX_D, dy_d: int = DY_D) -> int:
    """Eastward pixel shift (+x) for roof row dy in 0..dy_d."""
    return (dy * dx_d + dy_d // 2) // dy_d


def dy_min_for_u(u: int, dx_d: int = DX_D, dy_d: int = DY_D) -> int:
    """Lowest roof dy matching column u so roof and East nose meet watertight."""
    matches = [dy for dy in range(dy_d + 1) if ux_for_dy(dy, dx_d, dy_d) == u]
    if matches:
        return min(matches)
    return (u * dy_d + dx_d // 2) // dx_d


def draw_train_ground_shadow(
    cv: Canvas,
    x_l: int,
    x_r_nose: int,
    y_wheel_bot: int,
) -> None:
    """Opaque 3-tone grounded railway shadow (binary alpha, zero #000000)."""
    # Main trackbed & under-carriage drop shadow (y = 54 .. 60)
    sh_top = y_wheel_bot - 2
    sh_bot = y_wheel_bot + 4
    for y in range(sh_top, sh_bot + 1):
        dy = y - sh_top
        inl = 0 if dy <= 3 else (2 if dy == 4 else (4 if dy == 5 else 7))
        inr = 0 if dy <= 3 else (1 if dy == 4 else (3 if dy == 5 else 5))
        outer = C("asphalt", 0) if dy >= 5 else C("ink", 0)
        cv.hline(x_l + inl, x_r_nose + 1 - inr, y, outer)
        if 1 <= dy <= 4:
            cv.hline(x_l + 3 + inl, x_r_nose - 2 - inr, y, C("kuro", 0))

    # Swept 3/4 shadow wedge under the receding East V-skirt cowcatcher
    for u in range(0, DX_D + 1):
        dy_u = dy_min_for_u(u)
        yb = (Y_BOT - dy_u) + 3
        for sy in range(0, 5):
            col = C("asphalt", 0) if sy >= 3 or u >= DX_D - 1 else C("ink", 0)
            if 1 <= sy <= 2 and u <= DX_D - 3:
                col = C("kuro", 0)
            cv.px(x_r_nose + u, yb + sy, col)
            if sy <= 3:
                cv.px(x_r_nose + u + 1, yb + sy, C("asphalt", 0))


# -----------------------------------------------------------------------------
# Underframe Bogie Wheel Trucks & Equipment
# -----------------------------------------------------------------------------
def draw_rail_wheel(cv: Canvas, cx: int, cy: int) -> None:
    """7x7 steel railway wheel with bright steel tread & dark recessed center."""
    r = 3
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= 11:
                if d2 >= 7:
                    # Machined steel wheel flange/tread lit from upper-left
                    if dx + dy <= -1:
                        col = C("steel", 5)
                    elif dx + dy <= 2:
                        col = C("steel", 3)
                    else:
                        col = C("kuro", 2)
                else:
                    col = C("kuro", 1) if (dx <= 0 and dy <= 0) else C("kuro", 0)
                cv.px(cx + dx, cy + dy, col)
    # Axle bearing cap
    cv.rect(cx - 1, cy - 1, cx, cy, C("steel", 4))
    cv.px(cx - 1, cy - 1, C("coolwhite", 4))


def draw_emu_bogie(cv: Canvas, wx1: int, wx2: int, y_sill: int) -> None:
    """Modern JR bolsterless DT71/TR255 commuter bogie with twin axles & air spring."""
    cy = y_sill + 5  # y=53, wheel spans y=50..56
    # Far-side dark under-chassis void behind bogie
    cv.rect(wx1 - 4, y_sill + 1, wx2 + 4, cy + 2, C("kuro", 0))

    # Twin steel rail wheels
    draw_rail_wheel(cv, wx1, cy)
    draw_rail_wheel(cv, wx2, cy)

    # Sculpted bolsterless bogie side frame beam linking the two axleboxes
    cv.hline(wx1 - 3, wx2 + 3, y_sill + 2, C("kuro", 3))
    cv.hline(wx1 - 3, wx2 + 3, y_sill + 3, C("kuro", 2))
    cv.hline(wx1 - 2, wx2 + 2, y_sill + 4, C("kuro", 1))
    # Axlebox coil-spring / damper housings over each wheel
    for wx in (wx1, wx2):
        cv.rect(wx - 2, y_sill + 2, wx + 2, y_sill + 4, C("steel", 2))
        cv.hline(wx - 2, wx + 1, y_sill + 2, C("steel", 4))
        cv.px(wx - 2, y_sill + 3, C("steel", 3))

    # Central pneumatic air-spring bolster cushion & yaw damper
    mid_x = (wx1 + wx2) // 2
    cv.rect(mid_x - 2, y_sill + 1, mid_x + 2, y_sill + 4, C("kuro", 2))
    cv.hline(mid_x - 2, mid_x + 1, y_sill + 1, C("steel", 4))
    cv.hline(mid_x - 1, mid_x + 1, y_sill + 2, C("steel", 3))
    cv.hline(wx1 + 2, mid_x - 2, y_sill + 4, C("steel", 3))  # yaw damper rod


def draw_underframe_equipment(cv: Canvas, x0: int, x1: int, y_sill: int) -> None:
    """VVVF inverter louver boxes, SIV power supply & air reservoirs under carbody."""
    cv.rect(x0, y_sill + 1, x1, y_sill + 4, C("kuro", 0))
    span = x1 - x0
    if span >= 26:
        # Left VVVF IGBT inverter box with cooling mesh grilles
        b1_r = x0 + span // 2 - 2
        cv.rect(x0 + 1, y_sill + 1, b1_r, y_sill + 4, C("kuro", 2))
        cv.hline(x0 + 1, b1_r, y_sill + 1, C("steel", 3))
        for gx in range(x0 + 3, b1_r - 1, 4):
            cv.rect(gx, y_sill + 2, gx + 1, y_sill + 3, C("kuro", 1))
            cv.px(gx, y_sill + 2, C("steel", 2))
        cv.px(x0 + 2, y_sill + 3, C("yellow", 4))  # HV caution stencil

        # Right air-brake reservoir cylinders & SIV box
        b2_l = b1_r + 3
        cv.rect(b2_l, y_sill + 1, x1 - 1, y_sill + 4, C("kuro", 2))
        cv.hline(b2_l, x1 - 1, y_sill + 1, C("steel", 3))
        cv.hline(b2_l + 2, min(x1 - 2, b2_l + 7), y_sill + 2, C("steel", 4))
        cv.px(x1 - 3, y_sill + 2, C("red", 4))  # brake release cock
    else:
        # Compact motor equipment box
        cv.rect(x0 + 1, y_sill + 1, x1 - 1, y_sill + 4, C("kuro", 2))
        cv.hline(x0 + 1, x1 - 1, y_sill + 1, C("steel", 3))
        for gx in range(x0 + 3, x1 - 2, 3):
            cv.px(gx, y_sill + 2, C("kuro", 1))
        cv.px(x0 + 2, y_sill + 3, C("yellow", 4))


# -----------------------------------------------------------------------------
# Broad 3/4 Roof Deck & Rooftop Equipment (AU726 HVAC, Pantograph, Antennas)
# -----------------------------------------------------------------------------
def draw_emu_roof_slab(
    cv: Canvas,
    x_l: int,
    x_r: int,
    *,
    seam_xs: tuple[int, ...] = (),
    front_frp_cap: bool = True,
) -> None:
    """Render broad 3/4 insulated silver-grey JR EMU roof with longitudinal beading ribs."""
    # Longitudinal raised roof ribs (ビード) characteristic of JR East stainless cars
    rib_hi_dys = {4, 8, 12}
    rib_sh_dys = {3, 7, 11}

    for dy in range(0, DY_D + 1):
        y = Y_RN - dy
        sx = ux_for_dy(dy)
        xl = x_l + sx
        xr = x_r + sx

        if dy == DY_D:
            # Far North roof outline — soft dark slate, ZERO #000000
            col = C("steel", 1)
        elif dy == DY_D - 1:
            col = C("coolwhite", 5)
        elif dy >= 12:
            col = C("coolwhite", 4)
        elif dy >= 7:
            col = C("coolwhite", 3)
        elif dy >= 3:
            col = C("steel", 5)
        elif dy == 2:
            col = C("steel", 4)
        elif dy == 1:
            # Sunlit South cantrail shoulder highlight
            col = C("coolwhite", 5)
        else:
            # Cantrail rain-gutter seam
            col = C("steel", 2)

        if dy in rib_hi_dys:
            col = C("white", 6) if dy >= 8 else C("coolwhite", 4)
        elif dy in rib_sh_dys:
            col = C("steel", 4) if dy >= 7 else C("steel", 3)

        cv.hline(xl, xr, y, col)

        # Transverse welded roof panel seams
        if 2 <= dy <= DY_D - 2:
            for sm_x in seam_xs:
                if xl + 2 < sm_x + sx < xr - 4:
                    cv.px(sm_x + sx, y, C("steel", 3))

        # Bright white FRP aerodynamic cab hood cap at East end of lead car
        if front_frp_cap and 1 <= dy <= DY_D - 1:
            cap_w = 4
            cap_c = C("white", 6) if dy in (1, DY_D - 1) or dy >= 10 else C("coolwhite", 5)
            cv.hline(max(xl + 1, xr - cap_w), xr - 1, y, cap_c)
            cv.px(max(xl + 1, xr - cap_w - 1), y, C("steel", 3))

        # Crisp West/East roof slab edges
        cv.px(xl, y, C("steel", 1))
        cv.px(xr, y, C("steel", 2) if not front_frp_cap else C("coolwhite", 1))


def draw_hvac_au726_34(cv: Canvas, bx0: int, bx1: int) -> None:
    """JR East AU726 centralized rooftop silver AC unit with twin circular fans."""
    u0, u1 = 3, 8
    bh = 3

    # 1px contact shadow along South & East footprint on the roof
    dy0 = dy_min_for_u(u0)
    yb_south = Y_RN - dy0
    cv.hline(bx0 + u0 + 1, bx1 + u0 + 1, yb_south + 1, C("steel", 2))
    for u in range(u0, u1 + 1):
        yb = Y_RN - dy_min_for_u(u)
        cv.px(bx1 + u + 1, yb, C("steel", 2))

    # East receding end fairing of AC pod
    for u in range(u0, u1 + 1):
        yb = Y_RN - dy_min_for_u(u)
        cv.vline(bx1 + u, yb - bh + 1, yb, C("coolwhite", 2))
        cv.px(bx1 + u, yb - bh, C("white", 6) if u == u0 else C("steel", 2))

    # South vertical side wall with intake louver grilles
    cv.rect(bx0 + u0, yb_south - bh + 1, bx1 + u0 - 1, yb_south, C("coolwhite", 3))
    cv.hline(bx0 + u0 + 1, bx1 + u0 - 1, yb_south - bh + 1, C("coolwhite", 5))
    cv.vline(bx0 + u0, yb_south - bh + 1, yb_south, C("steel", 1))
    mid_s = (bx0 + bx1) // 2 + u0
    cv.vline(mid_s, yb_south - bh + 1, yb_south, C("steel", 3))
    for lx in range(bx0 + u0 + 3, bx1 + u0 - 2, 3):
        if lx != mid_s:
            cv.px(lx, yb_south - 1, C("kuro", 2))
            cv.px(lx + 1, yb_south - 1, C("steel", 2))

    # Sunlit 3/4 top deck of AU726 pod (beveled aerodynamic ends)
    for dy in range(dy_min_for_u(u0), dy_min_for_u(u1) + 1):
        sx = ux_for_dy(dy)
        yt = Y_RN - dy - bh
        is_far = dy == dy_min_for_u(u1)
        is_near = dy == dy_min_for_u(u0)
        inl = 1 if (is_far or is_near) else 0
        c = C("steel", 1) if is_far else (C("white", 6) if dy >= 9 or is_near else C("coolwhite", 5))
        cv.hline(bx0 + sx + inl, bx1 + sx - inl, yt, c)
        if not is_far:
            cv.px(bx0 + sx + inl, yt, C("steel", 2))
            cv.px(bx1 + sx - inl, yt, C("coolwhite", 2))
            # Center inspection seam across top of pod
            cv.px((bx0 + bx1) // 2 + sx, yt, C("coolwhite", 3))

    # Twin foreshortened circular dark mesh condenser fans on top plane
    span = bx1 - bx0
    for frac in (0.28, 0.72):
        fx_base = bx0 + int(round(span * frac))
        for fdy, hw in ((5, 2), (6, 3), (7, 3), (8, 2)):
            sx = ux_for_dy(fdy)
            fy = Y_RN - fdy - bh
            fcx = fx_base + sx
            cv.hline(fcx - hw, fcx + hw, fy, C("kuro", 1))
            if hw == 3:
                cv.px(fcx - 3, fy, C("steel", 2))
                cv.px(fcx + 3, fy, C("steel", 2))
                cv.px(fcx, fy, C("steel", 4))  # central fan hub spinner
                cv.px(fcx - 1, fy, C("kuro", 3))


def draw_roof_vent_pod(cv: Canvas, bx0: int, bx1: int) -> None:
    """Compact 3/4 JR rooftop box ventilator / resistor hood."""
    u0, u1 = 4, 7
    bh = 2
    yb_south = Y_RN - dy_min_for_u(u0)
    cv.hline(bx0 + u0, bx1 + u0 + 1, yb_south + 1, C("steel", 2))
    cv.rect(bx0 + u0, yb_south - 1, bx1 + u0, yb_south, C("steel", 4))
    cv.vline(bx0 + u0, yb_south - 1, yb_south, C("steel", 1))
    for lx in range(bx0 + u0 + 2, bx1 + u0, 2):
        cv.px(lx, yb_south, C("kuro", 2))
    for dy in range(dy_min_for_u(u0), dy_min_for_u(u1) + 1):
        sx = ux_for_dy(dy)
        yt = Y_RN - dy - bh
        is_far = dy == dy_min_for_u(u1)
        cv.hline(
            bx0 + sx,
            bx1 + sx,
            yt,
            C("steel", 1) if is_far else C("coolwhite", 5),
        )


def draw_pantograph_34(cv: Canvas, bx0: int, bx1: int, hv_to_x: int | None = None) -> None:
    """3/4 JR commuter pantograph on 4 white porcelain insulators + HV busbar."""
    u_near, u_far = 3, 8
    dy_near = dy_min_for_u(u_near)
    dy_far = dy_min_for_u(u_far)
    y_pad_s = Y_RN - dy_near
    y_pad_n = Y_RN - dy_far

    # High-voltage roof busbar conduit + lightning arrester cylinder
    if hv_to_x is not None:
        dy_hv = 5
        sx_hv = ux_for_dy(dy_hv)
        y_hv = Y_RN - dy_hv - 1
        x_start = bx1 + sx_hv
        x_end = hv_to_x + sx_hv
        cv.hline(x_start, x_end, y_hv, C("steel", 3))
        cv.hline(x_start, x_end, y_hv + 1, C("steel", 2))
        for ix in range(min(x_start, x_end) + 2, max(x_start, x_end), 5):
            cv.px(ix, y_hv - 1, C("white", 6))  # HV stand-off insulator pip
        # Lightning arrester (避雷器) beside pantograph
        la_x = bx1 + 2 + ux_for_dy(8)
        la_y = Y_RN - 8
        cv.rect(la_x, la_y - 3, la_x + 1, la_y - 1, C("coolwhite", 4))
        cv.px(la_x, la_y - 3, C("white", 6))

    # Dark base shadow under pantograph frame
    for dy in range(dy_near, dy_far + 1):
        sx = ux_for_dy(dy)
        cv.hline(bx0 + sx + 1, bx1 + sx - 1, Y_RN - dy, C("steel", 3))

    # 4 white ribbed porcelain stand-off insulators at corners of mounting frame
    for ix_base in (bx0 + 1, bx1 - 1):
        for dy_ins in (dy_near, dy_far):
            sx = ux_for_dy(dy_ins)
            iy = Y_RN - dy_ins
            cv.px(ix_base + sx, iy, C("coolwhite", 2))
            cv.px(ix_base + sx, iy - 1, C("white", 6))

    # Steel pantograph mounting bed frame
    cv.hline(bx0 + 1 + u_near, bx1 - 1 + u_near, y_pad_s - 1, C("steel", 2))
    cv.hline(bx0 + 1 + u_far, bx1 - 1 + u_far, y_pad_n - 1, C("steel", 1))

    # Raised/semi-folded PS28/PS33 linkage arms in 3/4 depth (far arm first, near arm in front)
    mid_base = (bx0 + bx1) // 2
    for is_near, dy_arm in ((False, dy_far - 1), (True, dy_near + 1)):
        sx = ux_for_dy(dy_arm)
        yb = Y_RN - dy_arm - 1
        arm_hi = C("coolwhite", 5) if is_near else C("steel", 4)
        arm_dk = C("steel", 2) if is_near else C("steel", 1)
        cx = mid_base + sx
        lx = bx0 + 2 + sx
        rx = bx1 - 2 + sx
        # Lower V-arms rising outward from central cylinder to elbow joints
        cv.line(cx - 2, yb, lx, yb - 3, arm_dk)
        cv.line(cx + 2, yb, rx, yb - 3, arm_dk)
        cv.line(cx - 1, yb, lx + 1, yb - 3, arm_hi)
        cv.line(cx + 1, yb, rx - 1, yb - 3, arm_hi)
        # Upper V-arms converging from elbows up to collector head
        cv.line(lx, yb - 3, cx - 2, yb - 6, arm_hi)
        cv.line(rx, yb - 3, cx + 2, yb - 6, arm_hi)
        cv.px(lx, yb - 3, C("white", 6) if is_near else C("steel", 5))
        cv.px(rx, yb - 3, C("steel", 5) if is_near else C("steel", 3))

    # Twin transverse contact horn strips (集電舟) spanning 3/4 roof width at top!
    for dx_pan in (-2, 1):
        for dy in range(dy_near, dy_far + 1):
            sx = ux_for_dy(dy)
            hy = Y_RN - dy - 7
            hx = mid_base + dx_pan + sx
            if dy in (dy_near, dy_far):
                # Curved metallic pantograph horn tips
                cv.px(hx, hy + 1, C("white", 6))
            else:
                # Copper/carbon collector strip + bright aluminum bow
                cv.px(hx, hy, C("orange", 4) if dx_pan == -2 else C("coolwhite", 5))
                cv.px(hx + 1, hy, C("steel", 5) if dx_pan == -2 else C("steel", 2))


def draw_cab_radio_antennas(cv: Canvas, x_r: int) -> None:
    """Twin JR East L-fin digital train radio antennas & signal flare on cab roof."""
    for bx, dy_ant in ((x_r - 14, 10), (x_r - 7, 6)):
        sx = ux_for_dy(dy_ant)
        ax = bx + sx
        ay = Y_RN - dy_ant
        # Shadow base on roof
        cv.hline(ax, ax + 3, ay, C("steel", 2))
        # Inverted-L aerodynamic white antenna fin
        cv.hline(ax, ax + 2, ay - 1, C("coolwhite", 3))
        cv.hline(ax, ax + 2, ay - 2, C("white", 6))
        cv.hline(ax, ax + 1, ay - 3, C("white", 6))
        cv.px(ax + 2, ay - 2, C("coolwhite", 4))

    # Small cylindrical cab emergency signal-flare tube (発炎筒)
    sx_f = ux_for_dy(13)
    fx = x_r - 5 + sx_f
    fy = Y_RN - 13
    cv.vline(fx, fy - 2, fy - 1, C("coolwhite", 5))
    cv.px(fx, fy - 2, C("orange", 4))


# -----------------------------------------------------------------------------
# Brushed Stainless-Steel Side Wall, Tinted Windows & Twin Sliding Doors
# -----------------------------------------------------------------------------
def tint_emu_glass(cv: Canvas, x: int, y: int, phase: int = 0) -> None:
    """Greenish-blue heat-absorbing JR UV glass with crisp sky reflection sheen."""
    d = (x + y * 2 + phase) % 12
    if d == 0:
        c = C("glass", 5)
    elif d in (1, 2):
        c = C("glass", 4)
    elif d == 5:
        c = C("glass", 3)
    elif d in (8, 9):
        c = C("glass", 2)
    else:
        c = C("glass", 1) if y <= 34 else C("glass", 0)
    cv.px(x, y, c)


def draw_stainless_carbody(
    cv: Canvas,
    x_l: int,
    x_r: int,
    livery: JRLivery,
    *,
    has_cab_cheek: bool,
) -> None:
    """Render brushed stainless-steel JR carbody with corrugated beads & line stripes."""
    cheek_x0 = x_r - 4 if has_cab_cheek else x_r + 10

    for y in range(Y_RN + 1, Y_BOT + 1):
        if y == 26:
            # Sunlit upper stainless cantrail band
            col = C("coolwhite", 4)
        elif y == 27:
            # Upper JR line-color header band (top highlight)
            col = livery.header_hi
        elif y == 28:
            # Upper JR line-color header band (main tone)
            col = livery.header_mid
        elif 29 <= y <= 39:
            # Brushed stainless window-pillar band (smooth satin steel)
            if y == 29:
                col = C("coolwhite", 4)
            elif y <= 33:
                col = C("steel", 6)
            elif y <= 37:
                col = C("steel", 5)
            else:
                col = C("steel", 4)
        elif y == 40:
            # Signature JR line-color waist band — upper pinstripe / highlight
            col = livery.pinstripe if livery.pinstripe is not None else livery.stripe_hi
        elif y == 41:
            col = livery.stripe_hi
        elif y in (42, 43):
            col = livery.stripe_mid if y == 42 else livery.stripe_dk
        elif 44 <= y <= 47:
            # Lower corrugated brushed stainless-steel skirt (fluted horizontal ribs!)
            if y == 44:
                col = C("coolwhite", 4)
            elif y == 45:
                col = C("steel", 4)
            elif y == 46:
                col = C("steel", 6)
            else:
                col = C("steel", 3)
        else:
            # y == 48: Bottom stainless sill outline — deep slate, ZERO #000000
            col = C("steel", 1)

        cv.hline(x_l, x_r, y, col)

        # FRP White/Silver aerodynamic cab wraparound cheek at East front of KuHa car
        if has_cab_cheek and 26 <= y <= 47:
            if y in (40, 41, 42, 43):
                # Livery band continues cleanly into cab cheek
                pass
            elif y == 26 or y == 29 or y == 44:
                cv.hline(cheek_x0, x_r, y, C("white", 6))
            else:
                cv.hline(cheek_x0, x_r, y, C("coolwhite", 5) if y < 39 else C("coolwhite", 4))
            cv.px(cheek_x0 - 1, y, C("steel", 3))

    # Crisp West vertical carbody corner bevel
    cv.vline(x_l, Y_RN + 1, Y_BOT, C("steel", 1))
    cv.vline(x_l + 1, Y_RN + 1, Y_BOT - 1, C("coolwhite", 4))
    cv.px(x_l + 1, 27, livery.header_hi)
    cv.px(x_l + 1, 28, livery.header_mid)
    for wy, wc in ((40, livery.stripe_hi), (41, livery.stripe_hi), (42, livery.stripe_mid), (43, livery.stripe_dk)):
        cv.px(x_l + 1, wy, wc)


def draw_side_led_board(cv: Canvas, x0: int, x1: int) -> None:
    """Side-wall digital LED destination board (行先表示器) embedded in header."""
    cv.rect(x0, 27, x1, 28, C("kuro", 0))
    for x in range(x0 + 1, x1):
        if (x - x0) % 2 == 1:
            cv.px(x, 27, C("orange", 4))
            cv.px(x, 28, C("yellow", 4))
        else:
            cv.px(x, 28, C("orange", 2))


def draw_commuter_window(
    cv: Canvas,
    x0: int,
    x1: int,
    *,
    phase: int = 0,
    seat_col: Color,
) -> None:
    """Recessed dark-tinted JR passenger window with mullion, straps & bench seats."""
    y0, y1 = 30, 38
    # Dark anodized window rubber gasket frame + bright lower stainless sill
    cv.box(x0, y0, x1, y1, C("kuro", 1))
    cv.hline(x0, x1, y0, C("kuro", 0))
    cv.hline(x0 + 1, x1 - 1, y1 + 1, C("coolwhite", 5))

    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            tint_emu_glass(cv, x, y, phase=phase)

    w = x1 - x0
    # Horizontal upper drop-sash transom bar
    cv.hline(x0 + 1, x1 - 1, y0 + 2, C("kuro", 1))

    # Hanging white/amber commuter hand straps (つり革) visible inside upper cabin
    for sx in range(x0 + 2, x1 - 1, 3):
        cv.px(sx, y0 + 1, C("coolwhite", 3))
        cv.px(sx, y0 + 3, C("white", 5) if sx % 2 == 0 else C("yellow", 4))

    # Subtle longitudinal commuter plush bench seat backs & stainless grab stanchion
    cv.hline(x0 + 1, x1 - 1, y1 - 1, seat_col)
    if w >= 10:
        mx = (x0 + x1) // 2
        # Central vertical window mullion
        cv.vline(mx, y0 + 1, y1, C("kuro", 0))
        if w >= 14:
            cv.vline(mx + 1, y0 + 1, y1, C("steel", 2))
        # Interior vertical stainless handrail post glimmering beside mullion
        cv.vline(mx - 3, y0 + 3, y1 - 1, C("steel", 4))


def draw_twin_commuter_door(
    cv: Canvas,
    x0: int,
    x1: int,
    livery: JRLivery,
) -> None:
    """Twin sliding JR stainless commuter doors (両開きドア) with twin glass leaves."""
    y0, y1 = 29, 46
    mx = (x0 + x1) // 2

    # Recessed door pocket surround frame
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C("steel", 5))
    cv.box(x0, y0, x1, y1, C("steel", 2))
    cv.hline(x0, x1, y0, C("kuro", 1))
    cv.hline(x0 + 1, x1 - 1, y1, C("coolwhite", 5))  # bright aluminum door threshold

    # Continuation of JR line-color waist band across both sliding door leaves
    cv.hline(x0 + 1, x1 - 1, 40, livery.pinstripe if livery.pinstripe else livery.stripe_hi)
    cv.hline(x0 + 1, x1 - 1, 41, livery.stripe_hi)
    cv.hline(x0 + 1, x1 - 1, 42, livery.stripe_mid)
    cv.hline(x0 + 1, x1 - 1, 43, livery.stripe_dk)
    # Brushed stainless lower kick-plate shading
    cv.hline(x0 + 1, x1 - 1, 44, C("steel", 5))
    cv.hline(x0 + 1, x1 - 1, 45, C("steel", 4))

    # Twin symmetrical rounded-bevel door windows (left leaf & right leaf)
    for lx0, lx1 in ((x0 + 1, mx - 1), (mx + 2, x1 - 1)):
        if lx0 <= lx1:
            cv.box(lx0, 30, lx1, 38, C("kuro", 1))
            for wy in range(31, 38):
                for wx in range(lx0, lx1 + 1):
                    if wx in (lx0, lx1) and wy in (30, 38):
                        continue
                    tint_emu_glass(cv, wx, wy, phase=2)
            # Yellow safety sticker dot on door glass
            cv.px((lx0 + lx1) // 2, 36, C("yellow", 4))

    # Center vertical rubber meeting seal between the twin sliding leaves
    cv.vline(mx, y0 + 1, y1 - 1, C("kuro", 0))
    cv.vline(mx + 1, y0 + 1, y1 - 1, C("steel", 3))


def draw_crew_cab_door(cv: Canvas, x0: int, x1: int, livery: JRLivery) -> None:
    """Narrow recessed driver/crew cab door (乗務員室扉) with silver grab rails."""
    y0, y1 = 29, 46
    cv.rect(x0, y0, x1, y1, C("steel", 4))
    cv.box(x0, y0, x1, y1, C("steel", 2))
    # Crew drop-window
    for wy in range(31, 37):
        for wx in range(x0 + 1, x1):
            tint_emu_glass(cv, wx, wy, phase=5)
    cv.box(x0 + 1, 30, x1 - 1, 37, C("kuro", 1))
    # Livery stripe across crew door
    cv.hline(x0 + 1, x1 - 1, 40, livery.stripe_hi)
    cv.hline(x0 + 1, x1 - 1, 41, livery.stripe_mid)
    cv.hline(x0 + 1, x1 - 1, 42, livery.stripe_dk)
    # Bright vertical stainless crew handrails flanking door + lower step stirrup
    cv.vline(x0 - 1, 32, 45, C("white", 6))
    cv.vline(x1 + 1, 32, 45, C("coolwhite", 5))
    cv.hline(x0, x1, 47, C("kuro", 1))
    cv.hline(x0 + 1, x1 - 1, 48, C("steel", 5))


def draw_jr_logo_and_car_markings(cv: Canvas, x_jr: int) -> None:
    """Micro-pixel JR emblem & stainless car number plate on side wall."""
    # Crisp white/slate JR micro-glyph right below window sill / on lower skirt
    cv.px(x_jr, 45, C("white", 6))
    cv.px(x_jr + 1, 45, C("white", 6))
    cv.px(x_jr + 2, 45, C("coolwhite", 4))
    cv.px(x_jr, 46, C("coolwhite", 5))
    cv.px(x_jr + 2, 46, C("white", 6))


# -----------------------------------------------------------------------------
# West Gangway End & Inter-Car Flexible Accordion Coupler Seam (幌)
# -----------------------------------------------------------------------------
def draw_west_gangway_end(cv: Canvas, x_l: int) -> None:
    """Flexible dark pleated rubber gangway diaphragm (幌) & coupler on West car end."""
    # Top angled gangway hood step following lower 3/4 roof curve
    for dy in range(1, 7):
        sx = ux_for_dy(dy)
        cv.hline(x_l - 2 + sx, x_l - 1 + sx, Y_RN - dy + 1, C("kuro", 2))
    # Vertical pleated rubber bellows on West end
    cv.rect(x_l - 2, 27, x_l - 1, 46, C("kuro", 1))
    cv.vline(x_l - 2, 27, 46, C("kuro", 0))
    for py in range(28, 46, 2):
        cv.px(x_l - 1, py, C("kuro", 3))
    # West mechanical coupler bar under sill
    cv.rect(x_l - 3, 50, x_l, 52, C("kuro", 2))
    cv.hline(x_l - 3, x_l - 1, 50, C("steel", 4))


def draw_intercar_gangway_seam(
    cv: Canvas,
    x_end_a: int,
    x_start_b: int,
    livery: JRLivery,
) -> None:
    """True 3/4 inter-car flexible accordion gangway coupler seam between 2 EMU cars."""
    # 1. Exposed 3/4 East end wall of Car A (x_end_a .. x_end_a + u) before Car B overlaps!
    for u in range(1, DX_D):
        dy_u = dy_min_for_u(u)
        yt = Y_RN - dy_u
        yb = Y_BOT - dy_u
        cv.vline(x_end_a + u, yt + 1, yb, C("steel", 3) if u <= 3 else C("steel", 2))

    # 2. Recessed flexible accordion rubber gangway hood (幌) spanning across 3/4 roof gap
    for dy in range(1, DY_D - 1):
        sx = ux_for_dy(dy)
        yg = Y_RN - dy + 1  # recessed 1px below car roof plane!
        for gx in range(x_end_a + 1 + sx, x_start_b + sx):
            pleat = (gx - sx) % 2 == 0
            if dy >= DY_D - 3:
                col = C("kuro", 1)
            else:
                col = C("kuro", 3) if pleat else C("kuro", 1)
            cv.px(gx, yg, col)
            cv.px(gx, yg + 1, C("kuro", 2) if pleat else C("kuro", 0))

    # Inter-car high-voltage roof jumper cable arching across the coupler gap
    dy_j = 11
    sx_j = ux_for_dy(dy_j)
    yj = Y_RN - dy_j
    cv.hline(x_end_a + sx_j - 1, x_start_b + sx_j + 1, yj, C("kuro", 1))
    cv.hline(x_end_a + sx_j, x_start_b + sx_j, yj - 1, C("steel", 3))

    # 3. Side-view pleated dark gangway bellows + livery fall-prevention plates (転落防止幌)
    cv.rect(x_end_a + 1, 27, x_start_b - 1, 47, C("kuro", 0))
    for gx in range(x_end_a + 2, x_start_b - 1):
        pleat_c = C("kuro", 2) if gx % 2 == 0 else C("kuro", 1)
        cv.vline(gx, 28, 46, pleat_c)
        cv.px(gx, 28, C("kuro", 3))

    # Safety fall-prevention vertical fins painted with JR line stripe on both car ends
    for fx in (x_end_a + 1, x_start_b - 1):
        cv.vline(fx, 28, 46, C("steel", 4))
        cv.px(fx, 40, livery.stripe_hi)
        cv.px(fx, 41, livery.stripe_mid)
        cv.px(fx, 42, livery.stripe_dk)

    # 4. Lower Shibata tightlock inter-car coupler & looped air hoses (y=49..53)
    cv.rect(x_end_a, 49, x_start_b, 53, C("kuro", 0))
    cv.hline(x_end_a, x_start_b, 50, C("steel", 4))
    cv.hline(x_end_a, x_start_b, 51, C("kuro", 2))
    mid_g = (x_end_a + x_start_b) // 2
    cv.rect(mid_g - 1, 49, mid_g + 1, 52, C("steel", 3))
    cv.px(mid_g, 50, C("coolwhite", 4))


# -----------------------------------------------------------------------------
# Angled 3/4 East Front Cab Face (E233 / E231 Modern Tokyo JR Commuter EMU)
# -----------------------------------------------------------------------------
def draw_jr_east_cab_front(
    cv: Canvas,
    x_r: int,
    livery: JRLivery,
) -> int:
    """Render angled 3/4 JR East E233/E231 front cab face & silver V-skirt cowcatcher.

    Returns maximum nose projection `x_r + max_rake` for ground shadow alignment.
    """
    max_rake = 3

    def rake_at(z: int) -> int:
        if z <= 0:
            return 0
        if z <= 3:
            return 1  # Recessed upper LED headsign brow
        if z <= 6:
            return 1 if z == 4 else 2  # Upper sloped panoramic cab windshield
        if z <= 11:
            return 2 if z <= 8 else 3  # Lower sloped windshield
        if z <= 16:
            return 3  # Aerodynamic FRP nose & livery chest band
        if z == 17:
            return 2  # Chin transition above V-skirt
        # z = 18..23: Sculpted silver V-plow cowcatcher skirt (排障器)
        return 2 if z <= 20 else 1

    for u in range(0, DX_D + 1):
        dy_u = dy_min_for_u(u)
        yt = Y_RN - dy_u

        for z in range(0, H_SIDE + 3):
            # Cowcatcher skirt extends 2px lower than carbody sill (z=24..25 -> y=49..50 at u=0)
            if z > H_SIDE and (u == 0 or u == DX_D):
                continue
            rx = rake_at(z)
            prev_rx = rake_at(z - 1) if z > 0 else 0
            x = x_r + u + rx
            y = yt + z

            if u == 0:
                # Near-South FRP cab corner & A-pillar trim
                if z == 0:
                    col = C("white", 6)
                elif 1 <= z <= 11:
                    col = C("white", 6) if z <= 5 else C("coolwhite", 5)
                elif 12 <= z <= 15:
                    col = livery.stripe_hi if z == 12 else (
                        livery.stripe_mid if z <= 14 else livery.stripe_dk
                    )
                elif z <= 17:
                    col = C("coolwhite", 4)
                else:
                    col = C("steel", 5) if z <= 21 else C("steel", 2)
            elif u == DX_D:
                # Far-North right outer silhouette — soft slate/navy, NEVER #000000
                if z <= 11:
                    col = C("kuro", 1)
                elif z <= 15:
                    col = livery.stripe_deep
                else:
                    col = C("steel", 1)
            elif u in (1, DX_D - 1) and z <= 16:
                # Crisp white FRP wrap-around vertical mask frame on left & right of cab face
                if z in (12, 13, 14, 15):
                    col = livery.stripe_mid if u == 1 else livery.stripe_dk
                else:
                    col = C("white", 6) if u == 1 else C("coolwhite", 3)
            else:
                # Interior of 3/4 East cab face (u = 2 .. DX_D - 2)
                if z == 0:
                    col = C("white", 6) if u <= 6 else C("coolwhite", 4)
                elif 1 <= z <= 3:
                    # Recessed dark LED headsign bezel + route badge + amber LED kanji + train no.
                    col = C("kuro", 0)
                    if z in (2, 3):
                        if u in (2, 3):
                            # Line-color route symbol square on headsign left
                            col = livery.badge_col if z == 2 else livery.stripe_dk
                        elif 4 <= u <= 7:
                            # Glowing amber/orange LED destination characters (e.g. 東京 / 快速)
                            col = C("yellow", 5) if (u + z) % 2 == 0 else C("orange", 4)
                        elif u == 9 and z == 2:
                            # Crisp white LED train number digits on right
                            col = C("white", 6)
                elif 4 <= z <= 11:
                    # Recessed dark panoramic cab windshield with diagonal sky sheen & twin wipers
                    if z == 11:
                        col = C("kuro", 0) if u % 3 != 1 else C("kuro", 2)  # wiper cowl
                    elif z == 10 and u in (3, 7):
                        col = C("kuro", 0)  # angled wiper arms
                    elif z == 9 and u in (4, 8):
                        col = C("kuro", 1)  # wiper blades
                    else:
                        d = (u * 2 + z) % 9
                        if d == 0:
                            col = C("glass", 6)
                        elif d in (1, 2):
                            col = C("glass", 5) if d == 1 else C("glass", 4)
                        elif d in (3, 4):
                            col = C("glass", 3)
                        elif d == 5:
                            col = C("glass", 2)
                        else:
                            col = C("glass", 1) if z < 8 else C("glass", 0)
                elif 12 <= z <= 15:
                    # Signature JR Front Chest Livery Band + Twin Bright Headlights & Red Markers!
                    if z in (12, 13) and u in (2, 3):
                        # Near-side bright HID/LED headlight + red tail marker
                        col = C("white", 6) if u == 2 and z == 12 else (
                            C("yellow", 5) if u == 2 else C("red", 5)
                        )
                    elif z in (12, 13) and u in (DX_D - 3, DX_D - 2):
                        # Far-side bright HID/LED headlight + red tail marker
                        col = C("white", 6) if u == DX_D - 2 and z == 12 else (
                            C("yellow", 5) if u == DX_D - 2 else C("red", 4)
                        )
                    elif z == 12:
                        col = livery.pinstripe if livery.pinstripe else livery.stripe_hi
                    elif z == 13:
                        col = livery.stripe_hi
                    elif z == 14:
                        col = livery.stripe_mid
                    else:
                        col = livery.stripe_dk
                elif z in (16, 17):
                    # Sculpted FRP white-silver lower nose chin
                    col = C("coolwhite", 5) if z == 16 else C("coolwhite", 3)
                else:
                    # Heavy Silver V-Skirt Cowcatcher (排障器) + Central Coupler Cutout (z = 18..25)
                    if 4 <= u <= 7 and z >= 20:
                        # Dark coupler recess pocket
                        col = C("kuro", 0) if z <= 23 else C("kuro", 1)
                    elif z == 18:
                        col = C("kuro", 1)  # shadow gap between cab body and V-skirt
                    elif z >= H_SIDE + 2:
                        col = C("steel", 1)  # bottom V-skirt lip outline
                    else:
                        # Angled brushed-silver V-plow plates (sunlit left half, shaded right half)
                        if u <= 4:
                            col = C("coolwhite", 5) if z <= 20 else C("steel", 5)
                        elif u >= 8:
                            col = C("steel", 4) if z <= 20 else C("steel", 3)
                        else:
                            col = C("steel", 5)
                        # Structural vertical struts on V-skirt
                        if u in (3, 8) and 19 <= z <= 23:
                            col = C("steel", 2)

            # Watertight horizontal fill across rake steps
            if rx > prev_rx:
                for fill_x in range(x - (rx - prev_rx), x):
                    cv.px(fill_x, y, col if u > 0 else C("white", 6))
            elif rx < prev_rx:
                for fill_x in range(x + 1, x + (prev_rx - rx) + 1):
                    if u == DX_D:
                        cv.px(fill_x, y - 1, C("steel", 1))
            cv.px(x, y, col)

    # Protruding Shibata tightlock automatic coupler (密着連結器) jutting from V-skirt pocket
    for u in range(4, 8):
        dy_u = dy_min_for_u(u)
        yc = Y_RN - dy_u + 22
        xc = x_r + u + 3
        cv.px(xc - 1, yc, C("steel", 4))
        cv.px(xc, yc, C("coolwhite", 4) if u <= 5 else C("steel", 3))
        cv.px(xc - 1, yc + 1, C("kuro", 2))
        cv.px(xc, yc + 1, C("steel", 2))

    return x_r + max_rake


# -----------------------------------------------------------------------------
# Complete 8-Tile (128x64) & 10-Tile (160x64) Tokyo JR EMU Builders
# -----------------------------------------------------------------------------
def build_jr_train_8tile(livery: JRLivery) -> Canvas:
    """Build 128x64 (8x4 tiles) 3/4 top-down Tokyo JR commuter EMU car."""
    cv = Canvas(128, 64)
    x_l, x_r = 5, 109
    seat_col = C("blue", 3) if livery.code != "blue" else C("teal", 3)

    # 1. Grounded 3/4 contact shadow
    draw_train_ground_shadow(cv, x_l - 1, x_r + 3, y_wheel_bot=56)

    # 2. Underframe equipment & twin bolsterless DT71/TR255 bogie wheel trucks
    draw_underframe_equipment(cv, 35, 79, Y_BOT)
    draw_emu_bogie(cv, 17, 28, Y_BOT)
    draw_emu_bogie(cv, 86, 97, Y_BOT)
    # Forward cab ATC receiver box under nose
    cv.rect(102, Y_BOT + 1, 107, Y_BOT + 3, C("kuro", 2))
    cv.hline(102, 107, Y_BOT + 1, C("steel", 3))

    # 3. West-end flexible rubber gangway diaphragm & rear coupler
    draw_west_gangway_end(cv, x_l)

    # 4. Broad 3/4 roof slab (y=9..25) + Pantograph + AU726 HVAC + Vents + Antennas
    draw_emu_roof_slab(
        cv, x_l, x_r,
        seam_xs=(26, 46, 78, 98),
        front_frp_cap=True,
    )
    draw_pantograph_34(cv, 11, 26, hv_to_x=6)
    draw_roof_vent_pod(cv, 33, 39)
    draw_hvac_au726_34(cv, 44, 74)
    draw_roof_vent_pod(cv, 80, 86)
    draw_cab_radio_antennas(cv, x_r)

    # 5. Brushed stainless-steel South side wall + JR livery bands
    draw_stainless_carbody(cv, x_l, x_r, livery, has_cab_cheek=True)
    draw_side_led_board(cv, 62, 72)

    # Commuter windows, 3 twin sliding passenger doors & driver crew cab door
    draw_commuter_window(cv, 7, 12, phase=1, seat_col=seat_col)
    draw_twin_commuter_door(cv, 15, 24, livery)
    draw_commuter_window(cv, 27, 44, phase=4, seat_col=seat_col)
    draw_twin_commuter_door(cv, 47, 56, livery)
    draw_commuter_window(cv, 59, 76, phase=8, seat_col=seat_col)
    draw_twin_commuter_door(cv, 79, 88, livery)
    draw_commuter_window(cv, 91, 97, phase=2, seat_col=seat_col)
    draw_jr_logo_and_car_markings(cv, 92)
    draw_crew_cab_door(cv, 100, 104, livery)

    # 6. Angled 3/4 East cab front (panoramic windshield, LED sign, V-skirt, lights)
    draw_jr_east_cab_front(cv, x_r, livery)

    return cv


def build_jr_train_10tile(livery: JRLivery) -> Canvas:
    """Build 160x64 (10x4 tiles) coupled 3/4 Tokyo JR commuter EMU with gangway seam."""
    cv = Canvas(160, 64)
    x_a_l, x_a_r = 5, 46     # Coupled West MoHa motor car section
    x_b_l, x_b_r = 52, 141   # Lead East KuHa cab car
    seat_col = C("blue", 3) if livery.code != "blue" else C("teal", 3)

    # 1. Grounded 3/4 contact shadow spanning entire 10-tile consist
    draw_train_ground_shadow(cv, x_a_l - 1, x_b_r + 3, y_wheel_bot=56)

    # 2. Underframe equipment & bogie wheel trucks across both coupled sections
    draw_emu_bogie(cv, 15, 26, Y_BOT)
    draw_underframe_equipment(cv, 32, 44, Y_BOT)

    draw_emu_bogie(cv, 62, 73, Y_BOT)
    draw_underframe_equipment(cv, 80, 112, Y_BOT)
    draw_emu_bogie(cv, 119, 130, Y_BOT)
    cv.rect(135, Y_BOT + 1, 139, Y_BOT + 3, C("kuro", 2))
    cv.hline(135, 139, Y_BOT + 1, C("steel", 3))

    # 3. West-end flexible gangway diaphragm & rear coupler
    draw_west_gangway_end(cv, x_a_l)

    # 4A. Rear Motor Section (MoHa): Roof Slab + Pantograph + Side Wall
    draw_emu_roof_slab(
        cv, x_a_l, x_a_r,
        seam_xs=(19, 32),
        front_frp_cap=False,
    )
    draw_pantograph_34(cv, 11, 26, hv_to_x=44)
    draw_roof_vent_pod(cv, 34, 41)

    draw_stainless_carbody(cv, x_a_l, x_a_r, livery, has_cab_cheek=False)
    draw_side_led_board(cv, 34, 42)
    draw_commuter_window(cv, 7, 17, phase=2, seat_col=seat_col)
    draw_twin_commuter_door(cv, 20, 29, livery)
    draw_commuter_window(cv, 32, 43, phase=6, seat_col=seat_col)
    cv.vline(x_a_r, Y_RN + 1, Y_BOT, C("steel", 2))

    # 4B. Recessed 3/4 Inter-Car Flexible Accordion Gangway Coupler Seam (x=47..51)
    draw_intercar_gangway_seam(cv, x_a_r, x_b_l, livery)

    # 4C. Lead Cab Car (KuHa): Broad 3/4 Roof + AU726 HVAC + Vents + Radio Antennas
    draw_emu_roof_slab(
        cv, x_b_l, x_b_r,
        seam_xs=(66, 95, 124),
        front_frp_cap=True,
    )
    draw_roof_vent_pod(cv, 57, 63)
    draw_hvac_au726_34(cv, 74, 106)
    draw_roof_vent_pod(cv, 113, 119)
    draw_cab_radio_antennas(cv, x_b_r)

    # Lead Cab Car Side Wall: 3 Twin Commuter Doors + Wide Windows + Crew Cab Door
    draw_stainless_carbody(cv, x_b_l, x_b_r, livery, has_cab_cheek=True)
    draw_side_led_board(cv, 98, 108)

    draw_twin_commuter_door(cv, 55, 64, livery)
    draw_commuter_window(cv, 67, 81, phase=1, seat_col=seat_col)
    draw_twin_commuter_door(cv, 84, 93, livery)
    draw_commuter_window(cv, 96, 110, phase=7, seat_col=seat_col)
    draw_twin_commuter_door(cv, 113, 122, livery)
    draw_commuter_window(cv, 125, 130, phase=3, seat_col=seat_col)
    draw_jr_logo_and_car_markings(cv, 126)
    draw_crew_cab_door(cv, 132, 136, livery)

    # 5. Angled 3/4 East Cab Front
    draw_jr_east_cab_front(cv, x_b_r, livery)

    return cv


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    targets = [
        ("jp-ogv2-prop-train8.png", build_jr_train_8tile(LIVERIES["orange"])),
        ("jp-ogv2-prop-train8-b.png", build_jr_train_8tile(LIVERIES["blue"])),
        ("jp-ogv2-prop-train8-g.png", build_jr_train_8tile(LIVERIES["green"])),
        ("jp-ogv2-prop-train8-y.png", build_jr_train_8tile(LIVERIES["yellow"])),
        ("jp-ogv2-prop-train10.png", build_jr_train_10tile(LIVERIES["orange"])),
        ("jp-ogv2-prop-train10-b.png", build_jr_train_10tile(LIVERIES["blue"])),
        ("jp-ogv2-prop-train10-y.png", build_jr_train_10tile(LIVERIES["yellow"])),
    ]
    for filename, canvas in targets:
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Saved {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
