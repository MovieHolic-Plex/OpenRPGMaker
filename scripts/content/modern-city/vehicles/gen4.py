#!/usr/bin/env python3
"""modern_city 4-direction 3/4 top-down moving transit vehicles (`gen4.py`).

Projects all 15 `MODERN_CITY_TRANSIT_VEHICLES` (`right`, `left`, `up`, `down`) from a single
unified 3D 3/4 top-down model locked to the `fable-city` cool urban palette (binary alpha 0/255,
zero `#000000` pure black, preserved top-left NW lighting across ALL 4 directions including `left`):

  - Horizontal (`right` & `left`, `L*16 x 32`):
      * Cars / Police / Taxi (`48x32`): 8px visible 3/4 roof top plane (`y=4..11`, cylindrical
        top-left specular shading + cant-rail trim + inset dark sunroof or 3D police V-lightbar /
        taxi lantern), 5px 3/4 hood & trunk top planes (`y=11..15`), sloped 3/4 windshield &
        rear glass (`y=5..15`), sculpted side body (`y=16..24`), 8x8 wheels with 4-phase rotating
        alloy spokes (`y=22..29`), and 2-step grounded `asphalt` shadow (`y=27..30`).
      * Van (`48x32`): 10px 3/4 ribbed van roof top plane (`y=3..12`) + raked mono-volume
        windshield/hood + sliding door glass & track.
      * Box Truck (`64x32`): 10px 3/4 ribbed aluminum cargo roof (`y=2..11`) + lower 3/4 cab roof
        (`y=5..11`) & windshield + corrugated box wall.
      * Ambulance (`64x32`): 10px 3/4 high-roof medical module top plane (`y=2..11`) WITH
        foreshortened rooftop red cross & red/blue emergency beacons + side red stripe & cross.
      * Firetruck (`64x32`): 10px 3/4 apparatus top deck (`y=2..11`) showing silver aluminum
        extension ladder rack & dark hose bed on the roof top plane + cab red/blue lightbar +
        3 silver roll-up shutters + pump gauge panel + tandem rear wheels.
      * City Bus (`80x32`): 10px 3/4 cool-silver cylindrical roof (`y=2..11`) with gold/crimson
        cant-rail borders, 2 sculpted 3-louver HVAC pods, and 2 escape hatches + `_open` frame
        showing open front & middle folding doors.
      * Delivery Scooter (`32x32`): 3/4 commuter scooter (no rider) with visible brown insulated
        delivery box top lid, dark stepped seat top plane, clear curved windshield/fairing, and
        rotating wheels across all 4 directions.

  - Vertical (`down` = South front, `up` = North rear, `32 x L*16`):
      * Centered `24..26px` body width matching horizontal visual mass, matching 3/4 roof top
        planes & rooftop equipment, panoramic front windshield + hood + headlamps + grille + plate
        on `down`, and true rear view (rear glass/defroster or rear barn/shutter/engine doors +
        high-mount brake bar + trunk deck + red tail-lamps + rear plate) on `up`.

Usage:
    python3 scripts/content/modern-city/vehicles/gen4.py public/assets/modern-city/vehicles \\
        --board .cache/modern-city-vehicles/qa_transit_4dir.png
"""
from __future__ import annotations

import functools
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Locked `fable-city.json` Palette Ramps (zero #000000 pure black, alpha 0/255)
# ---------------------------------------------------------------------------
PAL = {
    "ink":       ["#1a1226", "#2b203f", "#3d2f52"],
    "kuro":      ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "asphalt":   ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel":     ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "kawara":    ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "white":     ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "glass":     ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "navy":      ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "blue":      ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "teal":      ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "green":     ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "midori":    ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "red":       ["#380a1c", "#64122a", "#941b36", "#c0263e", "#e2384c", "#ff5e6e"],
    "maple":     ["#2c1024", "#4c1428", "#74182c", "#9c2236", "#c23044", "#e44c5c"],
    "aka":       ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
    "pink":      ["#3c1c38", "#6a3050", "#9e3858", "#d44c6a", "#f4788c", "#ffb4c0"],
    "orange":    ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow":    ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "cream":     ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "stone":     ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "wood":      ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar":     ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
}

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


@functools.lru_cache(None)
def C(ramp: str, idx: int) -> RGBA:
    arr = PAL[ramp]
    h = arr[max(0, min(len(arr) - 1, idx))].lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# 7-step per-vehicle body ramps: 0=deepest shadow .. 6=specular crown highlight
BODY = {
    "silver": [C("kawara", 1), C("kawara", 2), C("kawara", 4), C("kawara", 5), C("kawara", 6), C("coolwhite", 5), C("white", 6)],
    "white":  [C("coolwhite", 0), C("coolwhite", 1), C("coolwhite", 3), C("coolwhite", 4), C("coolwhite", 5), C("white", 5), C("white", 6)],
    "black":  [C("ink", 0), C("kuro", 0), C("kuro", 1), C("kuro", 2), C("kawara", 2), C("kawara", 3), C("steel", 5)],
    "navy":   [C("navy", 0), C("navy", 1), C("navy", 2), C("navy", 3), C("blue", 3), C("blue", 4), C("blue", 5)],
    "red":    [C("maple", 0), C("maple", 1), C("red", 2), C("red", 3), C("red", 4), C("red", 5), C("pink", 4)],
    "beige":  [C("stone", 1), C("cream", 1), C("cream", 2), C("cream", 3), C("cream", 4), C("cream", 5), C("cream", 6)],
    "green":  [C("midori", 0), C("midori", 1), C("green", 1), C("green", 2), C("midori", 4), C("midori", 5), C("midori", 6)],
    "taxi":   [C("teal", 0), C("midori", 1), C("teal", 1), C("midori", 2), C("teal", 2), C("teal", 3), C("kawara", 6)],
    "pwhite": [C("coolwhite", 0), C("coolwhite", 2), C("coolwhite", 3), C("coolwhite", 4), C("coolwhite", 5), C("white", 5), C("white", 6)],
    "pdark":  [C("navy", 0), C("kuro", 0), C("navy", 1), C("navy", 2), C("blue", 2), C("blue", 3), C("steel", 5)],
    "truck":  [C("steel", 1), C("steel", 2), C("coolwhite", 2), C("coolwhite", 3), C("coolwhite", 4), C("coolwhite", 5), C("white", 6)],
    "fire":   [C("maple", 0), C("maple", 1), C("maple", 3), C("red", 3), C("red", 4), C("red", 5), C("pink", 4)],
    "bus":    [C("steel", 1), C("steel", 2), C("coolwhite", 2), C("coolwhite", 3), C("coolwhite", 4), C("coolwhite", 5), C("white", 6)],
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: RGBA | None) -> None:
        if col is not None and 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)


# ---------------------------------------------------------------------------
# Shared Ground Shadows, Rotating Wheels, License Plates, Beacons & Signals
# ---------------------------------------------------------------------------

def draw_shadow_ew(cv: Canvas, x0: int, x1: int, y_top: int = 27) -> None:
    """Grounded 2-step opaque `asphalt` shadow (`y=27..30`), shifted +1px south-east in screen coords."""
    cv.hline(x0 + 2, x1, y_top, C("asphalt", 1))
    cv.rect(x0 + 1, y_top + 1, x1 + 1, y_top + 2, C("asphalt", 0))
    cv.set(x0, y_top + 1, C("asphalt", 1))
    cv.set(x1 + 2, y_top + 1, C("asphalt", 1))
    cv.set(x1 + 2, y_top + 2, C("asphalt", 1))
    cv.hline(x0 + 2, x1 + 1, y_top + 3, C("asphalt", 1))


def draw_shadow_ns(cv: Canvas, x_left: int, x_right: int, y_top: int, y_bot: int) -> None:
    """Grounded 2-step `asphalt` right & bottom road contact shadow for vertical `32xH` views."""
    sx0 = x_right + 1
    sx1 = min(cv.w - 1, x_right + 2)
    for y in range(y_top, y_bot + 1):
        cv.set(sx0, y, C("asphalt", 0))
        if y >= y_top + 2 and sx1 > sx0:
            cv.set(sx1, y, C("asphalt", 1))
    cv.hline(x_left + 1, sx0, y_bot, C("asphalt", 0))
    if y_bot + 1 < cv.h:
        cv.hline(x_left + 2, sx1, y_bot + 1, C("asphalt", 1))


def draw_wheel_ew(
    cv: Canvas,
    cx: int,
    ph: int = 0,
    *,
    arch_top: RGBA | None = None,
    arch_side: RGBA | None = None,
    fire_hub: bool = False,
    sport_rim: bool = False,
) -> None:
    """8x8 rounded tire (`y=22..29`) + flared wheel arch + 4-phase rotating spoke rim (`y=24..27`).
    Top-left lighting is strictly screen-space so `left` and `right` share identical illumination!
    """
    tc = arch_top or C("steel", 4)
    sc = arch_side or C("steel", 2)
    cv.hline(cx - 3, cx + 4, 20, tc)
    cv.set(cx - 4, 21, tc)
    cv.set(cx + 5, 21, sc)
    cv.hline(cx - 3, cx + 4, 21, C("kuro", 0))
    for wy in range(22, 26):
        cv.set(cx - 4, wy, C("kuro", 0))
        cv.set(cx + 5, wy, C("kuro", 0))

    spans = {
        22: (cx - 1, cx + 2),
        23: (cx - 2, cx + 3),
        24: (cx - 3, cx + 4),
        25: (cx - 3, cx + 4),
        26: (cx - 3, cx + 4),
        27: (cx - 3, cx + 4),
        28: (cx - 2, cx + 3),
        29: (cx - 1, cx + 2),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 23 and wx <= cx + 1:
                cv.set(wx, wy, C("kuro", 2))
            elif wy == 24 and wx == lx + 1:
                cv.set(wx, wy, C("kuro", 2))
            elif wy >= 28 or wx in (lx, rx):
                cv.set(wx, wy, C("kuro", 0))
            else:
                cv.set(wx, wy, C("kuro", 1))

    # 4x4 rotating spoke pattern (`x=cx-1..cx+2, y=24..27`)
    hi = C("white", 6)
    br = C("steel", 6)
    md = C("steel", 4)
    dk = C("kuro", 1) if not sport_rim else C("kuro", 0)
    hub = C("red", 4) if fire_hub else C("steel", 5)

    p = ph & 3
    if p == 0:  # + cross spokes
        grid = [
            [md, hi, br, md],
            [hi, hub, md, br],
            [br, md, hub, md],
            [dk, br, md, dk],
        ]
    elif p == 1:  # \ diagonal turbine
        grid = [
            [hi, br, dk, md],
            [br, hi, hub, dk],
            [dk, hub, br, md],
            [md, dk, br, md],
        ]
    elif p == 2:  # X spokes
        grid = [
            [hi, dk, md, br],
            [dk, br, hub, dk],
            [dk, hub, br, dk],
            [br, dk, dk, md],
        ]
    else:  # / diagonal turbine
        grid = [
            [md, dk, hi, br],
            [dk, hub, hi, br],
            [br, br, hub, dk],
            [md, br, dk, md],
        ]
    for dy in range(4):
        for dx in range(4):
            cv.set(cx - 1 + dx, 24 + dy, grid[dy][dx])


def draw_scooter_wheel_ew(cv: Canvas, cx: int, ph: int = 0) -> None:
    """Compact 7x7 scooter wheel (`y=22..28`, `cx-3..cx+3`) with 4-phase spoke rotation."""
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r2 = dx * dx + dy * dy
            if r2 > 11:
                continue
            wx, wy = cx + dx, 25 + dy
            if r2 >= 6:
                cv.set(wx, wy, C("kuro", 2) if (dx <= 0 and dy <= -1) else C("kuro", 0))
            else:
                cv.set(wx, wy, C("steel", 3))
    cv.set(cx, 25, C("white", 6))
    sx, sy = [(0, -1), (1, 0), (0, 1), (-1, 0)][ph & 3]
    cv.set(cx + sx, 25 + sy, C("white", 6))
    cv.set(cx - sx, 25 - sy, C("kuro", 1))


def draw_ns_end_tires(cv: Canvas, y0: int, y1: int, lx0: int, lx1: int, rx0: int, rx1: int, ph: int) -> None:
    """Near-end tire bottoms (`y0..y1`) with rolling tread animation (`ph`)."""
    for tx0, tx1, is_left in ((lx0, lx1, True), (rx0, rx1, False)):
        for y in range(y0, y1 + 1):
            for x in range(tx0, tx1 + 1):
                if y == y1 and x in (tx0, tx1):
                    continue
                inner = tx0 + 1 <= x <= tx1 - 1
                tread = inner and ((y + ph) % 2 == 0) and y < y1
                cv.set(x, y, C("kuro", 2 if (tread and is_left) else (1 if tread else 0)))


def draw_ns_flank_tires(cv: Canvas, ys: tuple[int, ...], x_left: int, x_right: int, ph: int) -> None:
    """1-2px outer tire sidewall/tread pokes along vertical vehicle flanks."""
    for ty in ys:
        for dy in range(6):
            y = ty + dy
            tread = ((dy + ph) % 2 == 1) and 1 <= dy <= 4
            cv.set(x_left - 1, y, C("kuro", 2 if tread else 0))
            cv.set(x_right + 1, y, C("kuro", 1 if tread else 0))


def draw_plate_ns(cv: Canvas, x0: int, y0: int, x1: int, commercial: bool = False) -> None:
    """Crisp Korean rectangular license plate (white passenger w/ blue strip, or yellow commercial)."""
    cv.rect(x0 - 1, y0, x1 + 1, y0 + 1, C("kuro", 0))
    if commercial:
        cv.hline(x0, x1, y0, C("yellow", 4))
        cv.hline(x0, x1, y0 + 1, C("yellow", 3))
        for x in range(x0 + 1, x1, 2):
            cv.set(x, y0 + 1, C("kuro", 1))
    else:
        cv.hline(x0, x1, y0, C("white", 6))
        cv.hline(x0, x1, y0 + 1, C("coolwhite", 5))
        cv.set(x0, y0, C("blue", 4))
        cv.set(x0, y0 + 1, C("blue", 3))
        for x in range(x0 + 2, x1, 2):
            cv.set(x, y0 + 1, C("kuro", 1))


def paint_side_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int, headrest_x: int | None = None, teal: bool = False) -> None:
    """Dark-tinted automotive side window with screen-space top-left -> bottom-right sky reflection."""
    xa, xb = min(x0, x1), max(x0, x1)
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(xa, xb + 1):
            if y == y0:
                col = C("teal", 2) if teal else C("glass", 2)
            elif y == y1:
                col = C("navy", 0)
            else:
                col = C("teal", 1) if (teal and y == y0 + 1) else C("glass", 1 if y == y0 + 1 else 0)
            if headrest_x is not None and headrest_x <= x <= headrest_x + 1 and y >= y1 - 1:
                col = C("coolwhite", 3) if y == y1 - 1 else C("navy", 2)
            rel = (x - xa - 2) + dy
            if rel in (1, 2):
                col = C("glass", 6 if (rel == 1 and dy <= 1) else 5)
            elif rel == 3:
                col = C("teal", 3) if teal else C("glass", 3)
            cv.set(x, y, col)


def beacon_colors(beacon: str) -> tuple[RGBA, RGBA, RGBA, RGBA, RGBA]:
    """Return `(red_main, red_core, center_col, blue_main, blue_core)` for `beacon` in ('off','red','blue')."""
    if beacon == "red":
        return (C("red", 5), C("pink", 5), C("white", 6), C("blue", 2), C("blue", 1))
    if beacon == "blue":
        return (C("maple", 2), C("red", 2), C("white", 6), C("blue", 5), C("glass", 6))
    return (C("red", 3), C("maple", 2), C("coolwhite", 4), C("blue", 3), C("blue", 2))


# ===========================================================================
# FAMILY A: Passenger Cars, Sport Coupes, Police Patrol & Taxi (`L=3`)
# Horizontal: `48x32` | Vertical: `32x48`
# ===========================================================================

def car_ew(sp: dict, facing_right: bool, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(48, 32)
    T = BODY[sp["ramp"]]
    sport = bool(sp.get("sport"))
    police = bool(sp.get("police"))
    taxi = bool(sp.get("taxi"))
    teal = bool(sp.get("teal"))
    chrome = bool(sp.get("chrome")) or police or taxi

    def mx(u: int) -> int:
        return u if facing_right else (47 - u)

    near_sig = (sig == "R") if facing_right else (sig == "L")
    far_sig = (sig == "L") if facing_right else (sig == "R")

    draw_shadow_ew(cv, 3, 43, y_top=27)

    # Canonical horizontal coordinates (`u=0..47`, rear at `u=3`, nose at `u=44`)
    ry0 = 5 if (sport or police or taxi) else 4
    ry1 = 11
    u_r0, u_r1 = (13, 30) if sport else (14, 31)
    u_t1 = 9 if sport else 11    # trunk inner u
    u_h0 = 36                    # hood inner u

    # 1. 5px 3/4 Hood Top Plane (`u=35..44, y=11..15`) & 5px 3/4 Trunk Top Plane (`u=3..11, y=11..15`)
    hood_T = BODY["pdark"] if police else T
    trunk_T = BODY["pdark"] if police else T

    hx0, hx1 = min(mx(35), mx(44)), max(mx(35), mx(44))
    for y in range(11, 16):
        xa = hx0 + (1 if (not facing_right and y == 11) else 0)
        xb = hx1 - (1 if (facing_right and y == 11) else 0)
        for x in range(xa, xb + 1):
            if y == 11:
                col = C("kuro", 0)
            elif x in (xa, xb):
                col = hood_T[4] if x == xa else C("kuro", 0)
            elif y == 12:
                col = hood_T[6] if x < (xa + xb) // 2 + 2 else hood_T[5]
            elif y == 15:
                col = hood_T[5]
            else:
                col = hood_T[4] if x <= (xa + xb) // 2 else hood_T[3]
            cv.set(x, y, col)
    if police:
        cv.set(mx(40), 13, C("yellow", 4))
        cv.set(mx(41), 13, C("blue", 4))

    tx0, tx1 = min(mx(3), mx(11)), max(mx(3), mx(11))
    for y in range(11, 16):
        xa = tx0 + (1 if (facing_right and y == 11) else 0)
        xb = tx1 - (1 if (not facing_right and y == 11) else 0)
        for x in range(xa, xb + 1):
            if y == 11:
                col = C("kuro", 0)
            elif x in (xa, xb):
                col = C("kuro", 0) if x == xa else trunk_T[2]
            elif y == 12:
                col = trunk_T[5]
            elif y == 15:
                col = trunk_T[5]
            else:
                col = trunk_T[4] if x <= (xa + xb) // 2 else trunk_T[3]
            cv.set(x, y, col)

    # 2. Smoothly Raked Cabin Greenhouse, Side Windows (`y=11..15`), Sloped Rear Glass & Sloped 3/4 Windshield!
    for y in range(ry0 + 1, 16):
        t = (y - ry0) / max(1, 15 - ry0)
        ru_out = round(u_r0 - (u_r0 - u_t1 + 1) * t)
        fu_out = round(u_r1 + (u_h0 - u_r1 + 1) * t)
        for u in range(ru_out, fu_out + 1):
            cv.set(mx(u), y, C("kuro", 0))
        # C-pillar painted blade between rear glass and side window
        for u in range(ru_out + 2, ru_out + 4):
            if y >= 10:
                cv.set(mx(u), y, T[5 if y <= 12 else 4])

    # Sloped 3/4 rear backlight glass (`2-3px` wide along rear rake, never overwritten!)
    for y in range(ry0 + 1, 15):
        t = (y - ry0) / max(1, 15 - ry0)
        ru_out = round(u_r0 - (u_r0 - u_t1 + 1) * t)
        cv.set(mx(ru_out), y, C("kuro", 0))
        for u in range(ru_out + 1, ru_out + 3):
            x = mx(u)
            cv.set(x, y, C("glass", 4 if (x + y) % 4 == 0 else (2 if y <= 10 else 1)))

    # Sloped 3/4 front windshield (`3-4px` wide along front A-pillar rake, never overwritten!)
    for y in range(ry0 + 1, 15):
        t = (y - ry0) / max(1, 15 - ry0)
        fu_out = round(u_r1 + (u_h0 - u_r1 + 1) * t)
        cv.set(mx(fu_out), y, C("kuro", 0))
        for u in range(fu_out - 3, fu_out):
            x = mx(u)
            glint = ((x + y) % 5 in (0, 1)) and y <= 12
            cv.set(x, y, C("glass", 6 if glint else (4 if y <= 9 else (3 if not teal else 2))))

    # Near-side front & rear passenger windows (`y=12..14`) + B-pillar
    paint_side_glass(cv, mx(15), 12, mx(21), 14, headrest_x=min(mx(17), mx(18)), teal=teal)
    paint_side_glass(cv, mx(24), 12, mx(31), 14, headrest_x=min(mx(26), mx(27)), teal=teal)
    for u in (22, 23):
        cv.vline(mx(u), 11, 15, C("kuro", 1 if u == 22 else 0))
    if chrome:
        cv.hline(min(mx(13), mx(33)), max(mx(13), mx(33)), 15, C("steel", 6))

    # 3. Broad 8px 3/4 Roof Top Plane (`y=ry0..11`, `u=u_r0..u_r1`)
    rx_left = min(mx(u_r0), mx(u_r1))
    rx_right = max(mx(u_r0), mx(u_r1))
    r_span = max(1, rx_right - rx_left)
    for y in range(ry0, ry1 + 1):
        inset = 2 if y == ry0 else (1 if y == ry0 + 1 else 0)
        lx, rx = rx_left + inset, rx_right - inset
        for x in range(lx, rx + 1):
            if y == ry0 or x in (lx, rx):
                col = C("kuro", 0)
            elif y == ry0 + 1:
                col = T[6] if x < lx + (r_span * 2) // 3 else T[5]
            elif y == ry1 - 1:
                col = C("white", 6) if chrome else T[6]  # Crisp near cant-rail highlight
            elif y == ry1:
                col = C("kuro", 0)
            else:
                d = (x - lx) + (y - ry0) * 2
                col = T[5] if d < 9 else (T[4] if d < 16 else T[3])
            cv.set(x, y, col)

    # Inset dark panoramic sunroof on civilian sedans & sport coupes (instant 3/4 roof cue!)
    if not police and not taxi:
        sx0, sx1 = min(mx(18), mx(27)), max(mx(18), mx(27))
        sy0, sy1 = ry0 + 2, ry1 - 2
        if sy1 > sy0:
            cv.frame(sx0, sy0, sx1, sy1, C("kuro", 0))
            for sy in range(sy0 + 1, sy1 + 1):
                for sx in range(sx0 + 1, sx1):
                    cv.set(sx, sy, C("glass", 4 if (sx - sx0 + sy - sy0) in (2, 3) else 0))

    if sport:
        # Sculpted rear ducktail spoiler wing (`u=3..6, y=10..11`)
        cv.hline(min(mx(3), mx(6)), max(mx(3), mx(6)), 10, T[6])
        cv.hline(min(mx(3), mx(5)), max(mx(3), mx(5)), 11, T[2])
        cv.set(mx(3), 11, C("red", 5) if brake else C("red", 3))

    # Side mirror at A-pillar (`u=32..34, y=14..15`)
    cv.hline(min(mx(32), mx(34)), max(mx(32), mx(34)), 14, T[6])
    cv.hline(min(mx(32), mx(34)), max(mx(32), mx(34)), 15, C("kuro", 0))
    if near_sig:
        cv.set(mx(34), 14, C("yellow", 5))

    # 5. Sculpted Side Body & Beltline (`u=2..45, y=16..24`)
    for y in range(16, 25):
        for u in range(2, 46):
            x = mx(u)
            use_T = BODY["pdark"] if (police and (u <= 13 or u >= 35)) else T
            if u in (2, 45):
                col = C("kuro", 0)
            elif y == 16:
                col = use_T[6] if 8 <= u <= 40 else use_T[5]
            elif y in (17, 18):
                col = use_T[4] if x < 26 else use_T[3]
            elif y == 19:
                col = use_T[2]
            elif y == 20:
                col = use_T[5] if 14 <= u <= 34 else use_T[3]
            elif y in (21, 22):
                col = use_T[3] if y == 21 else use_T[2]
            elif y == 23:
                col = C("steel", 5) if (chrome and 15 <= u <= 33) else use_T[1]
            else:
                col = C("kuro", 0)
            cv.set(x, y, col)

    # Door shutlines & pull handles
    for su in (14, 23, 34):
        cv.vline(mx(su), 16, 23, T[1])
    for hu in (17, 26):
        cv.hline(min(mx(hu), mx(hu + 2)), max(mx(hu), mx(hu + 2)), 17, C("white", 6) if chrome else T[6])

    if taxi:
        # Golden-amber urban taxi waist band + checker accents
        cv.hline(min(mx(4), mx(43)), max(mx(4), mx(43)), 19, C("yellow", 4))
        for cu in range(16, 33, 4):
            cv.set(mx(cu), 20, C("yellow", 3))
        # 3D Rooftop Taxi Lantern (`행등`, `u=21..26, y=2..5`) with SE roof shadow
        lx0, lx1 = min(mx(21), mx(26)), max(mx(21), mx(26))
        cv.hline(lx0 + 1, lx1 + 1, 6, T[2])
        cv.frame(lx0, 2, lx1, 5, C("kuro", 0))
        cv.hline(lx0 + 1, lx1 - 1, 2, C("yellow", 5))
        cv.rect(lx0 + 1, 3, lx1 - 1, 4, C("yellow", 4))
        cv.set(lx0 + 2, 3, C("white", 6))

    if police:
        # Golden patrol shield on front door + front chrome push-bar
        cv.rect(min(mx(27), mx(28)), 18, max(mx(27), mx(28)), 20, C("yellow", 4))
        cv.set(mx(27), 18, C("yellow", 5))
        cv.vline(mx(45), 18, 23, C("steel", 5))
        cv.set(mx(45), 18, C("white", 6))
        # 3D Rooftop Red/White/Blue Police V-Lightbar (`u=19..28, y=2..5`)
        rm, rc, cc, bm, bc = beacon_colors(beacon)
        bx0, bx1 = min(mx(19), mx(28)), max(mx(19), mx(28))
        cv.hline(bx0 + 1, bx1 + 1, 6, T[2])  # SE cast shadow on roof
        cv.hline(bx0, bx1, 5, C("kuro", 0))  # Mounting pylon
        # Rear wing = Red, Center = White takedown, Front wing = Blue
        r0, r1 = min(mx(19), mx(22)), max(mx(19), mx(22))
        c0, c1 = min(mx(23), mx(24)), max(mx(23), mx(24))
        b0, b1 = min(mx(25), mx(28)), max(mx(25), mx(28))
        cv.rect(r0, 2, r1, 4, rm)
        cv.set(r0 + 1, 2, rc)
        cv.rect(c0, 2, c1, 4, cc)
        cv.rect(b0, 2, b1, 4, bm)
        cv.set(b0 + 1, 2, bc)

    # 6. Headlamps, Tail/Brake Lamps & Turn Signals (`_brake`, `_sigL`, `_sigR`)
    # Front projector headlamp (`u=41..44, y=16..18`)
    cv.rect(min(mx(41), mx(44)), 16, max(mx(41), mx(44)), 18, C("kuro", 0))
    cv.hline(min(mx(42), mx(44)), max(mx(42), mx(44)), 16, C("white", 6))
    cv.hline(min(mx(42), mx(44)), max(mx(42), mx(44)), 17, C("glass", 6))
    if police and beacon != "off":
        cv.set(mx(44), 20, C("red", 5) if beacon == "red" else C("blue", 5))

    # Rear ruby tail-lamp (`u=2..6, y=16..18`)
    cv.rect(min(mx(2), mx(5)), 16, max(mx(2), mx(5)), 18, C("red", 5 if brake else 3))
    cv.hline(min(mx(2), mx(5)), max(mx(2), mx(5)), 16, C("pink", 5) if brake else C("red", 5))
    if brake:
        cv.hline(min(mx(2), mx(6)), max(mx(2), mx(6)), 17, C("red", 5))
        # High-mount brake glint tucked cleanly inside the rear backlight glass
        cv.set(mx(u_r0), ry0 + 2, C("pink", 5))
        cv.set(mx(u_r0 - 1), ry0 + 3, C("red", 5))

    # Near-side vs Far-side Amber Turn Signals
    cv.set(mx(43), 18, C("yellow", 5) if near_sig else C("orange", 2))
    cv.set(mx(3), 18, C("yellow", 5) if near_sig else C("orange", 2))
    if near_sig:
        cv.rect(min(mx(43), mx(44)), 18, max(mx(43), mx(44)), 19, C("orange", 4))
        cv.set(mx(44), 18, C("yellow", 5))
        cv.rect(min(mx(2), mx(3)), 18, max(mx(2), mx(3)), 19, C("orange", 4))
        cv.set(mx(2), 18, C("yellow", 5))
    if far_sig:
        # Far-north corner blinkers peeking clearly on the 3/4 hood & trunk far corners!
        cv.rect(min(mx(42), mx(44)), 11, max(mx(42), mx(44)), 12, C("orange", 4))
        cv.set(mx(43), 11, C("yellow", 5))
        cv.rect(min(mx(3), mx(5)), 11, max(mx(3), mx(5)), 12, C("orange", 4))
        cv.set(mx(4), 11, C("yellow", 5))

    # 7. Rotating 8x8 Alloy Wheels (`u=11` and `u=35`)
    arch_T = BODY["pdark"] if police else T
    draw_wheel_ew(cv, mx(11), ph, arch_top=arch_T[4], arch_side=arch_T[2], sport_rim=sport)
    draw_wheel_ew(cv, mx(35), ph, arch_top=arch_T[4], arch_side=arch_T[2], sport_rim=sport)
    return cv.img


def car_ns(sp: dict, view: str, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    """Unified `32x48` 3/4 South (`down` = nose) & North (`up` = true rear) passenger cars (`24..26px` body)."""
    cv = Canvas(32, 48)
    T = BODY[sp["ramp"]]
    sport = bool(sp.get("sport"))
    police = bool(sp.get("police"))
    taxi = bool(sp.get("taxi"))
    teal = bool(sp.get("teal"))
    chrome = bool(sp.get("chrome")) or police or taxi
    down = view == "down"

    # Relative turn signals in viewer screen X (`left_scr` = x near 4, `right_scr` = x near 27)
    left_scr = (sig == "R") if down else (sig == "L")
    right_scr = (sig == "L") if down else (sig == "R")

    draw_shadow_ns(cv, x_left=3, x_right=28, y_top=9, y_bot=45)
    draw_ns_flank_tires(cv, (9, 36), x_left=4, x_right=27, ph=ph)

    def paint_roof(y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(4, 28):
                if x == 4:
                    col = T[2]
                elif x == 27:
                    col = T[0]
                elif x == 5:
                    col = C("steel", 5) if chrome else T[5]
                elif x == 26:
                    col = C("steel", 2) if chrome else T[1]
                elif y in (y0, y1):
                    col = T[6] if x < 18 else T[4]
                else:
                    d = (x - 6) + (y - y0)
                    col = T[5] if d < 10 else (T[4] if x < 20 else T[3])
                cv.set(x, y, col)

        if not police and not taxi:
            # Inset dark tinted sunroof (`x=9..22`) matching EW!
            sy0, sy1 = y0 + 2, y1 - 3
            cv.frame(9, sy0, 22, sy1, C("kuro", 0))
            for sy in range(sy0 + 1, sy1):
                for sx in range(10, 22):
                    cv.set(sx, sy, C("glass", 4 if (sx - 10 + sy - sy0) in (2, 3) else 0))
        elif taxi:
            # 3D Golden Taxi Lantern (`x=11..20`)
            ly = (y0 + y1) // 2 - 2
            cv.rect(12, ly + 1, 21, ly + 4, T[1])
            cv.frame(11, ly, 20, ly + 3, C("kuro", 0))
            cv.hline(12, 19, ly + 1, C("yellow", 5))
            cv.hline(12, 19, ly + 2, C("yellow", 4))
            cv.hline(14, 17, ly + 1, C("white", 6))
        elif police:
            # 3D Transverse V-Lightbar (`x=7..24`)
            rm, rc, cc, bm, bc = beacon_colors(beacon)
            ly = (y0 + y1) // 2 - 2
            cv.rect(8, ly + 1, 25, ly + 4, T[1])
            cv.frame(7, ly, 24, ly + 3, C("kuro", 0))
            # Driver/left vs passenger/right swap between South & North
            l_main, l_core, r_main, r_core = (bm, bc, rm, rc) if down else (rm, rc, bm, bc)
            cv.rect(8, ly + 1, 13, ly + 2, l_main)
            cv.set(9, ly + 1, l_core)
            cv.rect(14, ly + 1, 17, ly + 2, cc)
            cv.rect(18, ly + 1, 23, ly + 2, r_main)
            cv.set(21, ly + 1, r_core)

    if down:
        # --- SOUTH FRONT (`down`): subtle far rear crown -> 3/4 roof -> windshield -> 3/4 hood -> front grille/lamps ---
        end_T = BODY["pdark"] if police else T
        cv.hline(7, 24, 6, C("kuro", 0))
        cv.hline(6, 25, 7, end_T[5] if sport else end_T[4])
        cv.hline(5, 26, 8, C("kuro", 0))
        cv.hline(8, 23, 8, C("glass", 1))
        cv.vline(15, 6, 8, T[5])
        cv.vline(16, 6, 8, C("kuro", 0))

        # 1. 3/4 Roof (`y=9..18, x=4..27`)
        paint_roof(9, 18)

        # 2. Panoramic Sloped Front Windshield (`y=19..27, x=4..27`) + Side Mirrors
        for y in range(19, 28):
            dy = y - 19
            for x in range(4, 28):
                if x == 4:
                    col = T[4]
                elif x == 27:
                    col = T[0]
                elif x in (5, 26) or y == 19:
                    col = C("kuro", 0)
                elif y == 27:
                    col = C("kuro", 3) if x in (8, 9, 10, 18, 19, 20) else C("kuro", 0)
                else:
                    diag = (x - 6) + dy
                    if y >= 25 and 18 <= x <= 22:
                        col = C("kuro", 2) if y == 25 else C("ink", 0)
                    elif diag in (3, 4, 5):
                        col = C("glass", 6 if diag == 4 else 5)
                    elif diag in (10, 11):
                        col = C("glass", 5 if diag == 10 else 4)
                    else:
                        col = C("teal", 2 if y <= 22 else 1) if teal else C("glass", 2 if y <= 22 else 1)
                cv.set(x, y, col)

        # Side mirrors (`x=1..3` & `x=28..30, y=23..25`)
        cv.rect(1, 23, 3, 25, T[4])
        cv.hline(1, 3, 23, T[6])
        cv.hline(2, 4, 25, C("kuro", 0))
        cv.rect(28, 23, 30, 25, T[2])
        cv.hline(28, 30, 23, T[4])
        cv.hline(27, 29, 25, C("kuro", 0))
        if left_scr:
            cv.set(1, 24, C("yellow", 5))
        if right_scr:
            cv.set(30, 24, C("yellow", 5))

        # 3. 3/4 Front Hood Top Plane (`y=28..35, x=3..28`)
        hT = BODY["pdark"] if police else T
        for y in range(28, 36):
            for x in range(3, 29):
                if x == 3:
                    col = hT[2]
                elif x == 28:
                    col = hT[0]
                elif y == 28 and 4 <= x <= 27:
                    col = hT[6] if x < 18 else hT[4]
                elif x == 8:
                    col = hT[6]
                elif x == 23:
                    col = hT[1]
                else:
                    d = (x - 4) + (y - 28) * 2
                    col = hT[5] if d < 14 else (hT[4] if d < 24 else hT[3])
                cv.set(x, y, col)

        if police:
            cv.rect(14, 31, 17, 33, C("yellow", 4))
            cv.hline(15, 16, 31, C("yellow", 5))
        else:
            cv.hline(14, 17, 34, C("steel", 5))

        # 4. Front Fascia, Headlamps, Grille & Plate (`y=36..42, x=3..28`)
        for y in range(36, 43):
            for x in range(3, 29):
                if x in (3, 28) or y == 42:
                    col = C("kuro", 0)
                else:
                    col = hT[3 if x < 16 else 2]
                cv.set(x, y, col)
        if taxi:
            cv.hline(4, 27, 35, C("yellow", 4))

        # Twin Projector LED Headlamps (`x=4..8` & `x=23..27, y=36..38`)
        for hx0, hx1 in ((4, 8), (23, 27)):
            cv.frame(hx0, 36, hx1, 38, C("kuro", 0))
            cv.hline(hx0 + 1, hx1 - 1, 36, C("white", 6))
            cv.hline(hx0 + 1, hx1 - 1, 37, C("glass", 6))

        # Front Turn Indicators
        cv.rect(4, 38, 5, 39, C("yellow", 5) if left_scr else C("orange", 3))
        cv.rect(26, 38, 27, 39, C("yellow", 5) if right_scr else C("orange", 3))

        # Central Radiator Grille (`x=9..22, y=36..40`)
        cv.rect(9, 36, 22, 40, C("kuro", 0))
        if sport:
            for gx in range(10, 22, 2):
                cv.set(gx, 37, C("kuro", 2))
            cv.hline(5, 8, 41, C("kuro", 0))
            cv.hline(23, 26, 41, C("kuro", 0))
        else:
            for gx in range(10, 22, 2):
                cv.vline(gx, 36, 38, C("steel", 5 if chrome else 3))
            if chrome:
                cv.hline(9, 22, 36, C("steel", 6))

        if police:
            if beacon != "off":
                cv.set(11, 37, C("blue", 5) if beacon == "blue" else C("red", 2))
                cv.set(20, 37, C("red", 5) if beacon == "red" else C("blue", 2))
            # Chrome push-bar
            cv.hline(8, 23, 41, C("steel", 5))
            cv.vline(9, 37, 42, C("steel", 5))
            cv.vline(22, 37, 42, C("steel", 4))

        draw_plate_ns(cv, 12, 39, 19, commercial=taxi)

    else:
        # --- NORTH REAR (`up` — driving AWAY from viewer): far hood/windshield -> roof -> rear glass -> trunk -> red tail-lamps ---
        fT = BODY["pdark"] if police else T
        for y in range(5, 13):
            x0 = 7 if y == 5 else (6 if y == 6 else (5 if y <= 8 else 4))
            x1 = 24 if y == 5 else (25 if y == 6 else (26 if y <= 8 else 27))
            ws_top = 10 if 9 <= y else 99
            for x in range(x0, x1 + 1):
                if y == 5:
                    col = fT[1]
                elif x in (x0, x1):
                    col = fT[3] if x == x0 else fT[0]
                elif y >= 10 and 6 <= x <= 25:
                    col = C("kuro", 1) if y == 10 else C("glass", 4 if x in (9, 10) else 2)
                elif x in (9, 22) and 7 <= y <= 9:
                    col = fT[3] if x == 9 else fT[1]
                else:
                    col = fT[5] if x < 16 else fT[4]
                cv.set(x, y, col)

        # Forward side mirrors near front A-pillars (`y=11..13`)
        cv.rect(2, 11, 3, 13, T[4])
        cv.rect(28, 11, 29, 13, T[2])
        if left_scr:
            cv.set(2, 11, C("yellow", 5))
        if right_scr:
            cv.set(29, 11, C("yellow", 5))

        # 2. 3/4 Cabin Roof (`y=13..22, x=4..27`) + Rear Shark-Fin Antenna
        paint_roof(13, 22)
        if not police and not taxi:
            cv.vline(15, 20, 22, T[6])
            cv.vline(16, 20, 22, T[1])

        # 3. Sloped Rear Backlight Window (`y=23..30, x=4..27`) with Defroster Lines & Third Brake Bar
        for y in range(23, 31):
            dy = y - 23
            for x in range(4, 28):
                if x == 4:
                    col = T[2]
                elif x == 27:
                    col = T[0]
                elif x == 5:
                    col = T[5]
                elif x == 26:
                    col = T[2]
                elif x == 6 or y in (23, 30):
                    col = C("kuro", 0)
                else:
                    diag = (x - 7) + dy
                    if diag in (3, 4):
                        col = C("glass", 5 if diag == 3 else 4)
                    elif y in (26, 28):
                        col = C("kawara", 2 if x < 18 else 1)  # Horizontal rear defroster lines
                    else:
                        col = C("teal", 1) if teal else C("glass", 1 if y <= 27 else 0)
                cv.set(x, y, col)
        # Center High-Mount Third Brake Bar (`y=24, x=12..19`)
        cv.hline(12, 19, 24, C("pink", 5) if brake else C("red", 3))
        if brake:
            cv.hline(11, 20, 25, C("red", 5))

        # 4. 3/4 Rear Trunk Decklid (`y=31..35, x=3..28`)
        rT = BODY["pdark"] if police else T
        for y in range(31, 36):
            for x in range(3, 29):
                if x == 3:
                    col = rT[2]
                elif x == 28:
                    col = rT[0]
                elif y == 35 and 5 <= x <= 26:
                    col = rT[6] if sport else rT[5]  # Ducktail spoiler lip
                elif x in (7, 24):
                    col = rT[2] if x == 7 else rT[1]  # Trunk shutlines
                else:
                    col = rT[5] if x < 15 else (rT[4] if x < 21 else rT[3])
                cv.set(x, y, col)
        if sport:
            cv.hline(4, 27, 34, rT[6])
        cv.hline(15, 16, 34, C("steel", 5))

        # 5. Crimson Rear Tail-Lamps, Rear Bumper, Rear Plate & Dual Exhausts (`y=36..42`)
        for y in range(36, 43):
            for x in range(3, 29):
                if x in (3, 28) or y == 42:
                    col = C("kuro", 0)
                elif y >= 40:
                    col = C("kuro", 1 if x < 16 else 0)
                else:
                    col = rT[3 if x < 16 else 2]
                cv.set(x, y, col)
        if taxi:
            cv.hline(4, 27, 39, C("yellow", 4))

        # Connected LED tail-bar (sport) vs Wide wrap-around ruby tail-lamp clusters (sedan/police/taxi)
        tail_hi = C("pink", 5) if brake else C("red", 5)
        tail_md = C("red", 5) if brake else C("red", 4)
        tail_lo = C("red", 4) if brake else C("maple", 2)
        if sport:
            cv.hline(4, 27, 36, tail_lo)
            cv.hline(4, 27, 37, tail_hi if brake else tail_md)
            cv.rect(4, 36, 9, 38, tail_md)
            cv.rect(22, 36, 27, 38, tail_md)
            cv.hline(5, 8, 37, tail_hi)
            cv.hline(23, 26, 37, tail_hi)
        else:
            for tx0, tx1 in ((4, 9), (22, 27)):
                cv.frame(tx0, 36, tx1, 38, tail_lo)
                cv.hline(tx0 + 1, tx1 - 1, 36, tail_hi)
                cv.hline(tx0 + 1, tx1 - 1, 37, tail_md)
            cv.hline(10, 21, 37, C("steel", 5) if chrome else rT[1])
        # Reverse white lamp dots
        cv.set(8, 38, C("white", 6))
        cv.set(23, 38, C("white", 6))

        # Rear Amber Turn Signals
        cv.rect(4, 38, 6, 38, C("yellow", 5) if left_scr else C("orange", 3))
        cv.rect(25, 38, 27, 38, C("yellow", 5) if right_scr else C("orange", 3))
        if left_scr:
            cv.hline(4, 6, 39, C("orange", 4))
        if right_scr:
            cv.hline(25, 27, 39, C("orange", 4))

        draw_plate_ns(cv, 11, 39, 20, commercial=taxi)

        # Dual brushed-chrome exhaust tips (`x=6..7` & `x=24..25, y=41..42`)
        cv.rect(6, 41, 7, 42, C("steel", 5))
        cv.rect(24, 41, 25, 42, C("steel", 4))

    # Near-end Tire Bottoms (`y=43..46`)
    draw_ns_end_tires(cv, 43, 46, 4, 8, 23, 27, ph)
    cv.hline(9, 22, 44, C("ink", 0))
    return cv.img


# ===========================================================================
# FAMILY B: Mono-Volume Van (`mc-veh-van-a`, `L=3`: `48x32` EW, `32x48` NS)
# ===========================================================================

def van_ew(sp: dict, facing_right: bool, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(48, 32)
    T = BODY["truck"]

    def mx(u: int) -> int:
        return u if facing_right else (47 - u)

    near_sig = (sig == "R") if facing_right else (sig == "L")
    far_sig = (sig == "L") if facing_right else (sig == "R")

    draw_shadow_ew(cv, 3, 43, y_top=27)

    # 1. 10px 3/4 Ribbed Van Roof Top Plane (`y=3..12`, `u=4..38`)
    rx0, rx1 = min(mx(4), mx(38)), max(mx(4), mx(38))
    for y in range(3, 13):
        ins = 1 if y in (3, 4) else 0
        lx, rx = rx0 + ins, rx1 - ins
        for x in range(lx, rx + 1):
            if y == 3 or x in (lx, rx):
                col = C("kuro", 0) if y == 3 else (T[6] if x == lx else T[1])
            elif y == 4:
                col = C("white", 6)
            elif y == 11:
                col = C("white", 6)  # Crisp near cant-rail highlight
            elif y == 12:
                col = C("kuro", 0)
            else:
                d = (x - lx) + (y - 4) * 2
                col = T[5] if d < 18 else (T[4] if d < 30 else T[3])
            cv.set(x, y, col)

    # Transverse structural stamped ribs across the 3/4 van roof (`u=10, 17, 24, 31`)
    for ru in (10, 17, 24, 31):
        rx = mx(ru)
        cv.vline(rx, 5, 10, C("steel", 3))
        cv.vline(rx + (1 if rx < 44 else -1), 5, 10, C("white", 6))

    # 2. Raked Mono-Volume 3/4 Windshield (`u=37..43, y=5..15`) & Stubby Hood (`u=41..45, y=13..15`)
    for y in range(5, 16):
        t = (y - 5) / 10.0
        fu0 = round(37 + 3 * t)
        fu1 = round(39 + 5 * t)
        for u in range(fu0, fu1 + 1):
            x = mx(u)
            if u == fu1:
                col = C("kuro", 0)
            else:
                col = C("glass", 6 if (x + y) % 5 == 0 else (3 if y <= 10 else 2))
            cv.set(x, y, col)

    for y in range(13, 16):
        for u in range(42, 46):
            cv.set(mx(u), y, T[1] if u == 45 else (T[6] if y == 14 else T[4]))

    # 3. Van Side Wall, 3 Flush Tinted Windows, Sliding Door Track & Cobalt Stripe (`y=12..24`)
    for y in range(12, 25):
        u_max = 45 if y >= 15 else 40
        for u in range(3, u_max + 1):
            x = mx(u)
            if u in (3, u_max):
                col = C("kuro", 0)
            elif y == 17:
                col = C("white", 6)
            elif y in (20, 21):
                col = C("blue", 4 if y == 20 else 3)  # Fleet cobalt stripe
            elif y == 24:
                col = C("kuro", 0)
            elif y == 23:
                col = T[1]
            else:
                col = T[4] if x < 26 else T[3]
            cv.set(x, y, col)

    # 3 Side windows: rear bay (`u=5..14`), sliding door (`u=17..28`), cab (`u=31..38`)
    for wu0, wu1 in ((5, 14), (17, 28), (31, 38)):
        xa, xb = min(mx(wu0), mx(wu1)), max(mx(wu0), mx(wu1))
        cv.frame(xa, 12, xb, 16, C("kuro", 0))
        paint_side_glass(cv, xa + 1, 13, xb - 1, 15, headrest_x=(xa + xb) // 2 if wu0 >= 17 else None)

    # Sliding door seams (`u=16, 29`), sliding track (`u=6..28, y=18`), pull handle, side mirror
    cv.vline(mx(16), 12, 23, T[1])
    cv.vline(mx(29), 12, 23, T[1])
    cv.hline(min(mx(6), mx(16)), max(mx(6), mx(16)), 18, C("kuro", 1))
    cv.hline(min(mx(26), mx(27)), max(mx(26), mx(27)), 18, C("kuro", 1))
    cv.rect(min(mx(39), mx(40)), 14, max(mx(39), mx(40)), 16, C("kuro", 0))
    cv.set(mx(39), 14, C("yellow", 5) if near_sig else T[6])

    # Lamps & Turn Signals
    cv.rect(min(mx(43), mx(45)), 17, max(mx(43), mx(45)), 19, C("white", 6))
    cv.set(mx(44), 18, C("glass", 6))
    cv.vline(mx(3), 15, 19, C("pink", 5) if brake else C("red", 5))
    cv.vline(mx(4), 16, 19, C("red", 5 if brake else 3))
    if near_sig:
        cv.rect(min(mx(44), mx(45)), 19, max(mx(44), mx(45)), 20, C("yellow", 5))
        cv.rect(min(mx(3), mx(4)), 19, max(mx(3), mx(4)), 20, C("yellow", 5))
    if far_sig:
        cv.rect(min(mx(42), mx(44)), 13, max(mx(42), mx(44)), 14, C("yellow", 5))
        cv.rect(min(mx(4), mx(5)), 4, max(mx(4), mx(5)), 5, C("yellow", 5))

    draw_wheel_ew(cv, mx(11), ph, arch_top=T[5], arch_side=T[2])
    draw_wheel_ew(cv, mx(36), ph, arch_top=T[5], arch_side=T[2])
    return cv.img


def van_ns(sp: dict, view: str, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(32, 48)
    T = BODY["truck"]
    down = view == "down"
    left_scr = (sig == "R") if down else (sig == "L")
    right_scr = (sig == "L") if down else (sig == "R")

    draw_shadow_ns(cv, x_left=3, x_right=28, y_top=6, y_bot=45)
    draw_ns_flank_tires(cv, (8, 36), x_left=3, x_right=28, ph=ph)

    def paint_ribbed_roof(y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            ins = 1 if y == y0 else 0
            lx, rx = 3 + ins, 28 - ins
            for x in range(lx, rx + 1):
                if y == y0 or x in (lx, rx):
                    col = C("kuro", 0)
                elif x in (lx + 1, rx - 1):
                    col = C("glass", 2) if x == lx + 1 else C("navy", 1)  # 1px side-window flank peek
                elif y in (y0 + 1, y1):
                    col = C("white", 6) if x < 20 else T[4]
                else:
                    col = T[5] if x < 14 else (T[4] if x < 22 else T[3])
                cv.set(x, y, col)
        for ry in range(y0 + 4, y1 - 2, 5):
            cv.hline(6, 25, ry, C("steel", 3))
            cv.hline(6, 25, ry + 1, C("white", 6))

    if down:
        paint_ribbed_roof(3, 24)
        # Wide raked mono-volume windshield (`y=25..33, x=3..28`)
        for y in range(25, 34):
            dy = y - 25
            for x in range(3, 29):
                if x in (3, 28) or y in (25, 33):
                    col = C("kuro", 0)
                elif x in (4, 27):
                    col = T[4 if x == 4 else 2]
                else:
                    diag = (x - 5) + dy
                    col = C("glass", 6 if diag in (4, 5) else (4 if diag == 10 else (2 if y <= 29 else 1)))
                cv.set(x, y, col)
        cv.hline(8, 13, 32, C("kuro", 0))
        cv.hline(17, 22, 32, C("kuro", 0))
        cv.rect(1, 28, 2, 31, C("kuro", 0))
        cv.set(1, 28, C("yellow", 5) if left_scr else T[6])
        cv.rect(29, 28, 30, 31, C("kuro", 0))
        cv.set(30, 28, C("yellow", 5) if right_scr else T[4])

        # Stubby 3/4 Van Hood (`y=34..36`) + Front Fascia (`y=37..42`)
        for y in range(34, 37):
            for x in range(3, 29):
                cv.set(x, y, C("kuro", 0) if x in (3, 28) else (T[6] if y == 36 else (T[5] if x < 17 else T[4])))
        for y in range(37, 43):
            for x in range(3, 29):
                if x in (3, 28) or y == 42:
                    col = C("kuro", 0)
                elif y == 39:
                    col = C("blue", 4)
                else:
                    col = T[3 if x < 16 else 2]
                cv.set(x, y, col)
        for hx0, hx1 in ((4, 8), (23, 27)):
            cv.rect(hx0, 37, hx1, 38, C("white", 6))
            cv.hline(hx0, hx1, 38, C("glass", 6))
        cv.rect(9, 37, 22, 39, C("kuro", 0))
        for gx in range(11, 21, 2):
            cv.set(gx, 38, C("steel", 4))
        cv.rect(4, 39, 5, 40, C("yellow", 5) if left_scr else C("orange", 3))
        cv.rect(26, 39, 27, 40, C("yellow", 5) if right_scr else C("orange", 3))
        draw_plate_ns(cv, 12, 40, 19)
    else:
        # Far nose & mirrors
        cv.hline(6, 25, 3, T[3])
        cv.hline(5, 26, 4, C("glass", 3))
        cv.rect(1, 6, 2, 8, T[4])
        cv.rect(29, 6, 30, 8, T[2])
        paint_ribbed_roof(5, 28)

        # Rear Barn Doors (`y=29..42, x=3..28`)
        for y in range(29, 43):
            for x in range(3, 29):
                if x in (3, 28) or y == 42:
                    col = C("kuro", 0)
                elif y in (37, 38):
                    col = C("blue", 4 if y == 37 else 3)
                else:
                    col = T[4 if x < 16 else 3]
                cv.set(x, y, col)
        # High-mount third brake bar
        cv.hline(12, 19, 29, C("pink", 5) if brake else C("red", 4))
        # Twin rear barn-door windows + center seam
        for wx0, wx1 in ((6, 14), (17, 25)):
            cv.frame(wx0, 30, wx1, 35, C("kuro", 0))
            paint_side_glass(cv, wx0 + 1, 31, wx1 - 1, 34)
        cv.vline(15, 29, 41, C("kuro", 0))
        cv.vline(16, 29, 41, T[5])
        # Vertical pillar tail-lamp stacks (`x=4, 27, y=31..38`)
        tc = C("pink", 5) if brake else C("red", 5)
        for lx, on in ((4, left_scr), (27, right_scr)):
            cv.vline(lx, 31, 34, tc)
            cv.vline(lx, 35, 36, C("yellow", 5) if on else C("orange", 3))
            cv.set(lx, 37, C("white", 6))
        draw_plate_ns(cv, 11, 39, 20)

    draw_ns_end_tires(cv, 43, 46, 4, 8, 23, 27, ph)
    return cv.img


# ===========================================================================
# FAMILY C: Box Truck, Ambulance & Firetruck (`L=4`: `64x32` EW, `32x64` NS)
# ===========================================================================

def box_ew(sp: dict, facing_right: bool, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(64, 32)
    kind = sp["kind"]  # 'truck' | 'ambulance' | 'fire'
    T = BODY[sp["ramp"]]

    def mx(u: int) -> int:
        return u if facing_right else (63 - u)

    near_sig = (sig == "R") if facing_right else (sig == "L")
    far_sig = (sig == "L") if facing_right else (sig == "R")

    draw_shadow_ew(cv, 3, 59, y_top=27)

    u_box1 = 44 if kind == "ambulance" else 42
    u_cab0 = u_box1 + 1

    # 1. 10px 3/4 Rear Module / Deck Top Plane (`y=2..11`, `u=3..u_box1`)
    bx0, bx1 = min(mx(3), mx(u_box1)), max(mx(3), mx(u_box1))
    for y in range(2, 12):
        ins = 1 if y == 2 else 0
        lx, rx = bx0 + ins, bx1 - ins
        for x in range(lx, rx + 1):
            if y == 2 or x in (lx, rx):
                col = C("kuro", 0)
            elif kind == "fire":
                if y in (3, 10):
                    col = C("red", 5 if y == 3 else 4)
                elif y == 11:
                    col = C("white", 6)
                else:
                    # Dark recessed top hose bed on fire engine roof!
                    col = C("kuro", 1) if (x + y) % 3 else C("maple", 1)
            else:
                if y in (3, 10):
                    col = C("white", 6)
                elif y == 11:
                    col = C("kuro", 0)
                else:
                    d = (x - lx) + (y - 3) * 2
                    col = C("white", 6) if (kind == "ambulance" and d < 16) else (T[5] if d < 22 else T[4])
            cv.set(x, y, col)

    if kind == "truck":
        # Transverse structural aluminum roof ribs on 3/4 cargo box top plane
        for ru in range(9, u_box1 - 2, 7):
            rx = mx(ru)
            cv.vline(rx, 4, 9, C("steel", 3))
            cv.vline(rx + (1 if rx < 60 else -1), 4, 9, C("white", 6))
        # Amber corner clearance markers
        cv.set(mx(4), 3, C("orange", 4))
        cv.set(mx(u_box1 - 1), 3, C("orange", 4))

    elif kind == "ambulance":
        # Foreshortened Red Cross on the 10px 3/4 high-roof medical module top plane (`y=4..9`)!
        cx0, cx1 = min(mx(19), mx(29)), max(mx(19), mx(29))
        cvx0, cvx1 = min(mx(23), mx(25)), max(mx(23), mx(25))
        cv.rect(cx0, 6, cx1, 7, C("red", 4))
        cv.rect(cvx0, 4, cvx1, 9, C("red", 4))
        cv.hline(cx0 + 1, cx1 - 1, 6, C("red", 5))
        # Ventilator hatch (`u=34..39, y=4..7`)
        vx0, vx1 = min(mx(34), mx(39)), max(mx(34), mx(39))
        cv.frame(vx0, 4, vx1, 7, C("steel", 3))
        cv.rect(vx0 + 1, 5, vx1 - 1, 6, C("white", 6))
        # Rear corner & front module brow Red/Blue Emergency Beacons!
        rm, rc, cc, bm, bc = beacon_colors(beacon)
        # Rear roof corner beacons (`u=4..8, y=2..4`)
        cv.rect(min(mx(4), mx(5)), 2, max(mx(4), mx(5)), 4, rm)
        cv.rect(min(mx(7), mx(8)), 2, max(mx(7), mx(8)), 4, bm)
        # Front module brow aero lightbar (`u=41..46, y=2..5`)
        cv.rect(min(mx(41), mx(42)), 2, max(mx(41), mx(42)), 4, rm)
        cv.set(mx(41), 2, rc)
        cv.vline(mx(43), 2, 4, cc)
        cv.rect(min(mx(44), mx(46)), 2, max(mx(44), mx(46)), 4, bm)
        cv.set(mx(45), 2, bc)

    elif kind == "fire":
        # 3D Silver Aluminum Extension Ladder Rack on top of the 3/4 fire-engine deck (`u=5..37, y=4..9`)!
        lx0, lx1 = min(mx(5), mx(37)), max(mx(5), mx(37))
        cv.hline(lx0, lx1, 4, C("white", 6))   # Far ladder rail
        cv.hline(lx0, lx1, 8, C("steel", 6))   # Near ladder rail
        cv.hline(lx0, lx1, 9, C("kuro", 0))    # Drop shadow in hose bed
        for rx in range(lx0 + 2, lx1 - 1, 3):
            cv.vline(rx, 5, 7, C("steel", 5))
            cv.set(rx, 5, C("white", 6))
        # Red safety end-caps on ladder
        cv.rect(min(mx(5), mx(6)), 4, max(mx(5), mx(6)), 8, C("red", 5))
        # Deck Water Monitor Cannon (`방수포`, `u=38..42, y=3..7`)
        cv.rect(min(mx(38), mx(40)), 4, max(mx(38), mx(40)), 7, C("steel", 4))
        cv.hline(min(mx(39), mx(42)), max(mx(39), mx(42)), 3, C("white", 6))
        cv.set(mx(42), 3, C("yellow", 4))

    # 2. Cargo / Module / Apparatus Side Wall (`u=3..u_box1, y=12..24`)
    for y in range(12, 25):
        for u in range(3, u_box1 + 1):
            x = mx(u)
            if u in (3, u_box1) or y == 24:
                col = C("kuro", 0)
            elif kind == "ambulance":
                if y in (18, 19):
                    col = C("red", 5 if y == 18 else 4)
                elif y == 20:
                    col = C("blue", 4)
                else:
                    col = C("white", 6) if (y <= 15 and x < 34) else C("coolwhite", 5 if y <= 17 else 4)
            elif kind == "fire":
                if y in (21, 22):
                    col = C("white", 6) if y == 21 else C("coolwhite", 5)
                else:
                    col = T[4 if y <= 16 else 3]
            else:
                col = T[4] if x < 28 else T[3]
            cv.set(x, y, col)

    if kind == "truck":
        # Vertical aluminum cargo wall ribs + lower side guard bar
        for pu in range(10, u_box1 - 2, 8):
            cv.vline(mx(pu), 12, 22, C("steel", 3))
            cv.vline(mx(pu + 1), 12, 22, C("white", 6))
        cv.hline(min(mx(20), mx(40)), max(mx(20), mx(40)), 23, C("steel", 5))

    elif kind == "ambulance":
        # Side Red Cross emblem (`u=10..16, y=12..16`) + Frosted medical window (`u=24..38, y=12..16`)
        cv.rect(min(mx(10), mx(16)), 14, max(mx(10), mx(16)), 14, C("red", 4))
        cv.rect(min(mx(12), mx(14)), 12, max(mx(12), mx(14)), 16, C("red", 4))
        cv.set(mx(13), 14, C("red", 5))
        wx0, wx1 = min(mx(24), mx(38)), max(mx(24), mx(38))
        cv.frame(wx0, 12, wx1, 16, C("kuro", 0))
        paint_side_glass(cv, wx0 + 1, 13, wx1 - 1, 15, teal=True)
        cv.hline(wx0 + 1, wx1 - 1, 14, C("white", 6))  # Frosted privacy band
        cv.vline(mx(22), 12, 23, C("steel", 3))

    elif kind == "fire":
        # 3 Silver Roll-Up Compartment Shutters + Dark Pump Control Panel (`u=37..41`)
        for su0, su1 in ((5, 14), (16, 25), (27, 35)):
            xa, xb = min(mx(su0), mx(su1)), max(mx(su0), mx(su1))
            cv.frame(xa, 13, xb, 20, C("kuro", 0))
            for sy in range(14, 20):
                cv.hline(xa + 1, xb - 1, sy, C("steel", 6) if sy % 2 == 0 else C("coolwhite", 3))
            cv.set((xa + xb) // 2, 19, C("yellow", 4))
        px0, px1 = min(mx(37), mx(41)), max(mx(37), mx(41))
        cv.frame(px0, 13, px1, 20, C("kuro", 0))
        cv.rect(px0 + 1, 14, px1 - 1, 19, C("kuro", 1))
        cv.set(mx(38), 15, C("white", 6))
        cv.set(mx(40), 15, C("teal", 4))
        cv.rect(min(mx(38), mx(39)), 17, max(mx(38), mx(39)), 18, C("steel", 6))

    # 3. Lower Cab 3/4 Roof (`y=5..11`, `u=u_cab0..55`), Sloped Windshield (`u=54..60`) & Cab Side (`y=11..24`)
    cry0 = 4 if kind == "fire" else 5
    cx0, cx1 = min(mx(u_cab0), mx(55)), max(mx(u_cab0), mx(55))
    for y in range(cry0, 11):
        ins = 1 if y == cry0 else 0
        for x in range(cx0 + ins, cx1 - ins + 1):
            if y == cry0 or x in (cx0 + ins, cx1 - ins):
                col = C("kuro", 0)
            elif y in (cry0 + 1, 10):
                col = T[6]
            else:
                col = T[5] if x < (cx0 + cx1) // 2 + 2 else T[4]
            cv.set(x, y, col)

    if kind == "truck":
        # Cab aero wind deflector fairing curving up to cargo box
        for dy in range(3):
            cv.hline(min(mx(43), mx(45 + dy)), max(mx(43), mx(45 + dy)), 3 + dy, T[5])

    if kind == "fire":
        # Cab Rooftop Red/White/Blue Emergency Lightbar (`u=49..56, y=2..4`)
        rm, rc, cc, bm, bc = beacon_colors(beacon)
        cv.rect(min(mx(49), mx(51)), 2, max(mx(49), mx(51)), 4, rm)
        cv.set(mx(50), 2, rc)
        cv.vline(mx(52), 2, 4, cc)
        cv.rect(min(mx(53), mx(56)), 2, max(mx(53), mx(56)), 4, bm)
        cv.set(mx(55), 2, bc)

    # Sloped cab windshield (`u=54..60, y=6..15`) + short ambulance hood
    for y in range(6, 16):
        t = (y - 6) / 9.0
        fu0 = round(54 + 2 * t)
        fu1 = round(56 + (3 if kind == "ambulance" else 4) * t)
        for u in range(fu0, min(60, fu1) + 1):
            x = mx(u)
            cv.set(x, y, C("kuro", 0) if u == min(60, fu1) else C("glass", 6 if (x + y) % 5 == 0 else 3))

    for y in range(11, 25):
        u_end = 60 if y >= 15 else 57
        for u in range(u_cab0, u_end + 1):
            x = mx(u)
            if u in (u_cab0, u_end) or y == 24:
                col = C("kuro", 0)
            elif kind == "ambulance" and y in (18, 19):
                col = C("red", 5 if y == 18 else 4)
            elif kind == "ambulance" and y == 20:
                col = C("blue", 4)
            elif kind == "fire" and y in (21, 22):
                col = C("white", 6) if y == 21 else C("coolwhite", 5)
            elif y == 16:
                col = T[6]
            else:
                col = T[4 if y <= 19 else 3]
            cv.set(x, y, col)

    if kind == "ambulance":
        for y in range(13, 16):
            for u in range(57, 61):
                cv.set(mx(u), y, C("kuro", 0) if u == 60 else T[6 if y == 14 else 5])

    # Cab door window + bracket mirror
    cwx0, cwx1 = min(mx(u_cab0 + 2), mx(54)), max(mx(u_cab0 + 2), mx(54))
    cv.frame(cwx0, 11, cwx1, 15, C("kuro", 0))
    paint_side_glass(cv, cwx0 + 1, 12, cwx1 - 1, 14, teal=(kind == "ambulance"))
    cv.vline(mx(55), 16, 23, T[1])
    cv.rect(min(mx(58), mx(59)), 11, max(mx(58), mx(59)), 14, C("steel", 5))
    if near_sig:
        cv.set(mx(59), 13, C("yellow", 5))

    # Headlamps, Tail/Brake Lamps & Turn Signals
    cv.rect(min(mx(58), mx(60)), 17, max(mx(58), mx(60)), 19, C("white", 6))
    cv.set(mx(59), 18, C("glass", 6))
    if kind in ("ambulance", "fire") and beacon != "off":
        cv.set(mx(60), 20, C("red", 5) if beacon == "red" else C("blue", 5))

    cv.vline(mx(3), 16, 20, C("pink", 5) if brake else C("red", 5))
    cv.vline(mx(4), 17, 20, C("red", 5 if brake else 3))
    if near_sig:
        cv.rect(min(mx(59), mx(60)), 20, max(mx(59), mx(60)), 21, C("yellow", 5))
        cv.rect(min(mx(3), mx(4)), 20, max(mx(3), mx(4)), 21, C("yellow", 5))
    if far_sig:
        cv.rect(min(mx(58), mx(60)), 6 if kind != "ambulance" else 13, max(mx(58), mx(60)), 7 if kind != "ambulance" else 14, C("yellow", 5))
        cv.rect(min(mx(3), mx(5)), 3, max(mx(3), mx(5)), 4, C("yellow", 5))

    # Wheels (Tandem rear wheels on firetruck!)
    wheel_us = (11, 21, 51) if kind == "fire" else (14, 51)
    for wu in wheel_us:
        draw_wheel_ew(cv, mx(wu), ph, arch_top=T[5], arch_side=T[2], fire_hub=(kind == "fire"))
    return cv.img


def box_ns(sp: dict, view: str, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(32, 64)
    kind = sp["kind"]
    T = BODY[sp["ramp"]]
    down = view == "down"
    left_scr = (sig == "R") if down else (sig == "L")
    right_scr = (sig == "L") if down else (sig == "R")

    draw_shadow_ns(cv, x_left=3, x_right=28, y_top=6, y_bot=61)
    flanks = (8, 16, 51) if kind == "fire" else (9, 51)
    draw_ns_flank_tires(cv, flanks, x_left=3, x_right=28, ph=ph)

    rm, rc, cc, bm, bc = beacon_colors(beacon)
    l_main, l_core, r_main, r_core = (bm, bc, rm, rc) if down else (rm, rc, bm, bc)

    def paint_box_roof(y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            ins = 1 if y == y0 else 0
            lx, rx = 3 + ins, 28 - ins
            for x in range(lx, rx + 1):
                if y == y0 or x in (lx, rx):
                    col = C("kuro", 0)
                elif kind == "fire":
                    if x in (4, 5):
                        col = C("red", 5)
                    elif x in (26, 27):
                        col = C("red", 3)
                    elif y in (y0 + 1, y1):
                        col = C("red", 4)
                    else:
                        col = C("kuro", 1) if (x + y) % 3 else C("maple", 1)  # Dark hose bed!
                else:
                    if x == lx + 1:
                        col = C("white", 6)
                    elif x == rx - 1:
                        col = T[2]
                    elif y in (y0 + 1, y1):
                        col = C("white", 6) if x < 20 else T[4]
                    else:
                        col = C("white", 6) if (kind == "ambulance" and x < 16) else (T[5] if x < 18 else T[4])
                cv.set(x, y, col)

        if kind == "truck":
            for ry in range(y0 + 5, y1 - 2, 6):
                cv.hline(5, 26, ry, C("steel", 3))
                cv.hline(5, 26, ry + 1, C("white", 6))
        elif kind == "ambulance":
            # Bold centered Red Cross on medical module roof!
            ym = (y0 + y1) // 2
            cv.rect(11, ym - 1, 20, ym + 2, C("red", 4))
            cv.rect(14, ym - 4, 17, ym + 5, C("red", 4))
            cv.rect(12, ym, 19, ym + 1, C("red", 5))
            # Ventilator hatch
            hy = y0 + 5 if down else y1 - 8
            cv.frame(12, hy, 19, hy + 3, C("steel", 3))
            cv.rect(13, hy + 1, 18, hy + 2, C("white", 6))
        elif kind == "fire":
            # Silver Aluminum Extension Ladder Rack lengthwise down the hose bed (`x=10..21`)!
            cv.vline(10, y0 + 2, y1 - 2, C("white", 6))
            cv.vline(11, y0 + 2, y1 - 2, C("steel", 5))
            cv.vline(20, y0 + 2, y1 - 2, C("steel", 6))
            cv.vline(21, y0 + 2, y1 - 2, C("steel", 4))
            for ry in range(y0 + 3, y1 - 2, 3):
                cv.hline(12, 19, ry, C("steel", 5))
                cv.hline(12, 16, ry, C("white", 6))
            # Red safety end-caps + water monitor
            ey = y0 + 2 if down else y1 - 3
            cv.rect(10, ey, 21, ey + 1, C("red", 5))
            wy = y1 - 4 if down else y0 + 3
            cv.rect(14, wy, 17, wy + 2, C("steel", 6))
            cv.set(15, wy, C("yellow", 4))

    if down:
        paint_box_roof(2, 35)
        if kind == "ambulance":
            # Rear roof beacons (`y=3..4`) + Front module brow Red/White/Blue lightbar (`y=33..35`)
            cv.rect(5, 3, 8, 4, l_main)
            cv.rect(23, 3, 26, 4, r_main)
            cv.frame(5, 33, 26, 35, C("kuro", 0))
            cv.rect(6, 34, 12, 34, l_main)
            cv.set(8, 34, l_core)
            cv.rect(13, 34, 18, 34, cc)
            cv.rect(19, 34, 25, 34, r_main)
            cv.set(22, 34, r_core)
        elif kind == "truck":
            # Front cargo bulkhead overhanging cab (`y=36..39`)
            cv.rect(3, 36, 28, 39, T[2])
            cv.hline(4, 27, 36, T[4])
            cv.set(4, 37, C("orange", 4))
            cv.set(27, 37, C("orange", 4))

        # Cab 3/4 Roof (`y=37..44` or `40..44`, `x=4..27`)
        cy0 = 37 if kind != "truck" else 40
        for y in range(cy0, 45):
            for x in range(4, 28):
                cv.set(x, y, C("kuro", 0) if x in (4, 27) else (T[6] if y == 44 else (T[5] if x < 17 else T[4])))
        if kind == "fire":
            cv.frame(6, 37, 25, 39, C("kuro", 0))
            cv.rect(7, 38, 12, 38, l_main)
            cv.set(9, 38, l_core)
            cv.rect(13, 38, 18, 38, cc)
            cv.rect(19, 38, 24, 38, r_main)
            cv.set(21, 38, r_core)

        # Cab Windshield (`y=45..51, x=4..27`) + Bracket Mirrors (`x=1..2, 29..30`)
        for y in range(45, 52):
            dy = y - 45
            for x in range(4, 28):
                if x in (4, 27) or y in (45, 51):
                    col = C("kuro", 0)
                else:
                    diag = (x - 5) + dy
                    col = C("glass", 6 if diag in (4, 5) else (4 if diag == 9 else 2))
                cv.set(x, y, col)
        cv.rect(1, 46, 2, 50, C("steel", 5))
        cv.rect(29, 46, 30, 50, C("steel", 4))
        if left_scr:
            cv.set(1, 48, C("yellow", 5))
        if right_scr:
            cv.set(30, 48, C("yellow", 5))

        # Cab Nose / Hood & Front Fascia (`y=52..58`)
        for y in range(52, 59):
            for x in range(4, 28):
                if x in (4, 27) or y == 58:
                    col = C("kuro", 0)
                elif kind == "ambulance" and y <= 53:
                    col = T[6 if x < 17 else 5]
                elif kind == "ambulance" and y == 55:
                    col = C("red", 5)
                elif kind == "fire" and y == 55:
                    col = C("white", 6)
                else:
                    col = T[4 if x < 16 else 3]
                cv.set(x, y, col)

        for hx0, hx1 in ((5, 8), (23, 26)):
            cv.rect(hx0, 54, hx1, 55, C("white", 6))
            cv.hline(hx0, hx1, 55, C("glass", 6))
        cv.rect(10, 54, 21, 56, C("kuro", 0))
        for gx in range(11, 21, 2):
            cv.vline(gx, 54, 56, C("steel", 5 if kind == "fire" else 4))
        if kind in ("ambulance", "fire") and beacon != "off":
            cv.set(12, 55, l_main)
            cv.set(19, 55, r_main)
        cv.set(5, 56, C("yellow", 5) if left_scr else C("orange", 3))
        cv.set(26, 56, C("yellow", 5) if right_scr else C("orange", 3))
        cv.hline(3, 28, 57, C("steel", 5))
        draw_plate_ns(cv, 12, 57, 19, commercial=(kind == "truck"))

    else:
        # Far-north cab roof + mirrors
        for y in range(2, 8):
            for x in range(4, 28):
                cv.set(x, y, C("kuro", 0) if (y == 2 or x in (4, 27)) else (T[5] if x < 17 else T[4]))
        if kind in ("ambulance", "fire"):
            cv.rect(6, 3, 11, 4, l_main)
            cv.set(8, 3, l_core)
            cv.rect(20, 3, 25, 4, r_main)
            cv.set(22, 3, r_core)
        cv.rect(1, 5, 2, 8, C("steel", 5))
        cv.rect(29, 5, 30, 8, C("steel", 4))

        paint_box_roof(8, 43)
        if kind == "ambulance":
            cv.rect(5, 41, 9, 42, l_main)
            cv.rect(22, 41, 26, 42, r_main)

        # Rear Cargo Shutter / Ambulance Barn Doors / Fire Tailboard (`y=44..58, x=3..28`)
        for y in range(44, 59):
            for x in range(3, 29):
                if x in (3, 28) or y == 58:
                    col = C("kuro", 0)
                elif kind == "ambulance" and y in (52, 53):
                    col = C("red", 5 if y == 52 else 4)
                elif kind == "ambulance" and y == 54:
                    col = C("blue", 4)
                elif kind == "fire" and y == 54:
                    col = C("red", 5) if (x // 2) % 2 == 0 else C("white", 6)  # Safety chevron!
                else:
                    col = T[4 if x < 16 else 3]
                cv.set(x, y, col)

        # High-mount brake bar
        cv.hline(12, 19, 44, C("pink", 5) if brake else C("red", 4))

        if kind == "truck":
            # Corrugated aluminum rear roll-up shutter (`x=6..25, y=45..54`)
            cv.frame(6, 45, 25, 54, C("kuro", 0))
            for sy in range(46, 54):
                cv.hline(7, 24, sy, C("coolwhite", 5) if sy % 2 == 0 else C("steel", 4))
            cv.hline(14, 17, 53, C("yellow", 4))
        elif kind == "ambulance":
            # Twin rear medical barn doors + frosted teal windows
            for wx0, wx1 in ((6, 13), (18, 25)):
                cv.frame(wx0, 46, wx1, 51, C("kuro", 0))
                paint_side_glass(cv, wx0 + 1, 47, wx1 - 1, 50, teal=True)
                cv.hline(wx0 + 1, wx1 - 1, 49, C("white", 6))
            cv.vline(15, 45, 55, C("kuro", 0))
            cv.vline(16, 45, 55, T[5])
        elif kind == "fire":
            # Rear pump roll-up shutter (`x=6..19`) + vertical rear access ladder (`x=21..25`)
            cv.frame(6, 46, 19, 53, C("kuro", 0))
            for sy in range(47, 53):
                cv.hline(7, 18, sy, C("steel", 6) if sy % 2 == 0 else C("coolwhite", 3))
            cv.vline(21, 45, 55, C("white", 6))
            cv.vline(25, 45, 55, C("steel", 5))
            for ly in range(46, 55, 2):
                cv.hline(22, 24, ly, C("steel", 6))
            if beacon != "off":
                cv.rect(5, 45, 7, 45, l_main)
                cv.rect(24, 45, 26, 45, r_main)

        # Rear Tail/Brake/Turn Stacks + Rear Bumper & Plate
        tc = C("pink", 5) if brake else C("red", 5)
        for lx, on in ((4, left_scr), (27, right_scr)):
            cv.vline(lx, 47, 50, tc)
            cv.vline(lx, 51, 52, C("yellow", 5) if on else C("orange", 3))
            cv.set(lx, 53, C("white", 6))
        cv.hline(4, 27, 57, C("steel", 5))
        draw_plate_ns(cv, 12, 55, 19, commercial=(kind == "truck"))

    draw_ns_end_tires(cv, 59, 62, 4, 8, 23, 27, ph)
    return cv.img


# ===========================================================================
# FAMILY D: City Transit Bus (`mc-veh-bus-a`, `L=5`: `80x32` EW + `_open`, `32x80` NS)
# ===========================================================================

def bus_ew(sp: dict, facing_right: bool, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off", open_: bool = False) -> Image.Image:
    cv = Canvas(80, 32)
    T = BODY["bus"]

    def mx(u: int) -> int:
        return u if facing_right else (79 - u)

    near_sig = (sig == "R") if facing_right else (sig == "L")
    far_sig = (sig == "L") if facing_right else (sig == "R")

    draw_shadow_ew(cv, 3, 75, y_top=27)

    # 1. 10px 3/4 Cool-Silver Cylindrical Bus Roof (`y=2..11`, `u=3..75`) with Gold/Crimson Cant-Rail Borders!
    rx0, rx1 = min(mx(3), mx(75)), max(mx(3), mx(75))
    for y in range(2, 12):
        ins = 2 if y == 2 else (1 if y == 3 else 0)
        lx, rx = rx0 + ins, rx1 - ins
        for x in range(lx, rx + 1):
            if y == 2 or x in (lx, rx):
                col = C("kuro", 0)
            elif y == 3:
                col = C("red", 4)                      # Far crimson cant-rail livery border
            elif y == 4:
                col = C("white", 6) if lx + 4 <= x <= rx - 4 else C("yellow", 3)
            elif y in (5, 6):
                col = C("coolwhite", 5) if x < 52 else C("coolwhite", 4)
            elif y in (7, 8):
                col = C("coolwhite", 4) if (x % 16 != 0) else C("coolwhite", 3)
            elif y == 9:
                col = C("yellow", 3)                   # Gold inner cant-rail pin-stripe
            elif y == 10:
                col = C("red", 4) if x < 58 else C("red", 3)  # Near crimson cant-rail border
            else:
                col = C("white", 6)                    # Crisp roof drip-rail highlight
            cv.set(x, y, col)

    # 2 Sculpted Rooftop 3-Louver HVAC Pods (`u=15..31` & `u=47..63`, `y=2..8`) + SE drop shadows
    for pu0, pu1 in ((15, 31), (47, 63)):
        xa, xb = min(mx(pu0), mx(pu1)), max(mx(pu0), mx(pu1))
        cv.rect(xa + 1, 4, xb + 1, 9, C("coolwhite", 2))
        cv.frame(xa, 2, xb, 8, C("steel", 3))
        cv.hline(xa + 1, xb - 1, 3, C("white", 6))
        cv.rect(xa + 1, 4, xb - 1, 6, C("coolwhite", 5))
        cv.hline(xa + 1, xb - 1, 7, C("red", 4))
        for gi in range(3):
            gx = xa + 2 + gi * 5
            if gx + 2 <= xb - 1:
                cv.rect(gx, 4, gx + 2, 5, C("navy", 1))
                cv.hline(gx, gx + 1, 4, C("steel", 4))

    # 2 Rooftop Escape Hatches (`u=36..42` & `u=66..71`, `y=4..7`)
    for hu0, hu1 in ((36, 42), (66, 71)):
        xa, xb = min(mx(hu0), mx(hu1)), max(mx(hu0), mx(hu1))
        cv.rect(xa + 1, 5, xb + 1, 8, C("coolwhite", 2))
        cv.frame(xa, 4, xb, 7, C("steel", 3))
        cv.rect(xa + 1, 5, xb - 1, 6, C("white", 6))

    # 2. Side Wall, Gold/Crimson Transit Livery, Panoramic Windows & Folding Doors (`y=12..24`)
    for y in range(12, 25):
        for u in range(3, 77):
            x = mx(u)
            if u in (3, 76) or y == 24:
                col = C("kuro", 0)
            elif y == 18:
                col = C("white", 6)
            elif y == 19:
                col = C("yellow", 4) if x < 54 else C("yellow", 3)
            elif y in (20, 21):
                col = C("red", 4 if y == 20 else 3)
            elif y == 23:
                col = C("steel", 3)
            else:
                col = T[5] if x < 44 else T[4]
            cv.set(x, y, col)

    # Wraparound front windshield (`u=72..76, y=11..18`), LED header peek & rabbit-ear mirror
    for y in range(11, 19):
        for u in range(72, 77):
            x = mx(u)
            if u in (72, 76) or y in (11, 18):
                col = C("kuro", 0)
            elif y == 12:
                col = C("yellow", 4) if u == 74 else C("teal", 4)
            else:
                col = C("glass", 6 if (x + y) % 5 == 0 else 2)
            cv.set(x, y, col)
    cv.hline(min(mx(76), mx(78)), max(mx(76), mx(78)), 12, C("white", 6))
    cv.vline(mx(78), 13, 16, C("kuro", 0))
    if near_sig:
        cv.set(mx(77), 13, C("yellow", 5))

    # Panoramic Passenger Windows (`y=12..17`)
    for wu0, wu1 in ((5, 15), (17, 27), (29, 37), (49, 63)):
        xa, xb = min(mx(wu0), mx(wu1)), max(mx(wu0), mx(wu1))
        cv.frame(xa, 12, xb, 17, C("kuro", 0))
        paint_side_glass(cv, xa + 1, 13, xb - 1, 16, headrest_x=(xa + xb) // 2)
        if wu0 == 49:
            cv.vline(mx(56), 12, 17, C("kuro", 1))

    # Middle (`u=39..47`) & Front (`u=65..71`) Folding Passenger Doors (`_open` supported!)
    for du0, du1 in ((39, 47), (65, 71)):
        xa, xb = min(mx(du0), mx(du1)), max(mx(du0), mx(du1))
        cv.frame(xa, 12, xb, 23, C("kuro", 0))
        if open_:
            # Open stairwell interior + folded door leaves on jambs + bright grab rail & yellow steps!
            cv.rect(xa + 1, 13, xb - 1, 22, C("ink", 0))
            cv.vline(xa + 1, 13, 22, C("steel", 5))
            cv.vline(xb - 1, 13, 22, C("steel", 4))
            cv.vline((xa + xb) // 2, 14, 21, C("white", 6))
            cv.hline(xa + 2, xb - 2, 20, C("steel", 3))
            cv.hline(xa + 1, xb - 1, 22, C("yellow", 4))
        else:
            mid = (xa + xb) // 2
            for y in range(13, 23):
                for x in range(xa + 1, xb):
                    if x == mid:
                        col = C("kuro", 1)
                    elif y == 18:
                        col = C("steel", 5)
                    elif y == 22:
                        col = C("yellow", 3)
                    else:
                        col = C("glass", 5 if (x + y) % 6 == 0 else (2 if y < 18 else 1))
                    cv.set(x, y, col)

    # Rear engine cooling louver slots (`u=5..9, y=22..23`)
    for u in range(5, 10, 2):
        cv.set(mx(u), 22, C("kuro", 1))

    # Headlamps, Tail/Brake Lamps & Turn Signals
    cv.rect(min(mx(74), mx(76)), 20, max(mx(74), mx(76)), 22, C("white", 6))
    cv.set(mx(75), 21, C("glass", 6))
    cv.vline(mx(3), 16, 20, C("pink", 5) if brake else C("red", 5))
    cv.vline(mx(4), 17, 20, C("red", 5 if brake else 3))
    if near_sig:
        cv.rect(min(mx(75), mx(76)), 22, max(mx(75), mx(76)), 23, C("yellow", 5))
        cv.rect(min(mx(3), mx(4)), 21, max(mx(3), mx(4)), 22, C("yellow", 5))
    if far_sig:
        cv.rect(min(mx(73), mx(75)), 3, max(mx(73), mx(75)), 4, C("yellow", 5))
        cv.rect(min(mx(4), mx(6)), 3, max(mx(4), mx(6)), 4, C("yellow", 5))

    draw_wheel_ew(cv, mx(17), ph, arch_top=C("red", 4), arch_side=C("maple", 2))
    draw_wheel_ew(cv, mx(59), ph, arch_top=C("red", 4), arch_side=C("maple", 2))
    return cv.img


def bus_ns(sp: dict, view: str, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(32, 80)
    T = BODY["bus"]
    down = view == "down"
    left_scr = (sig == "R") if down else (sig == "L")
    right_scr = (sig == "L") if down else (sig == "R")

    draw_shadow_ns(cv, x_left=3, x_right=28, y_top=6, y_bot=77)
    draw_ns_flank_tires(cv, (11, 66), x_left=3, x_right=28, ph=ph)

    def paint_bus_roof(y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            dy_far = (y - y0) if down else (y1 - y)
            ins = 2 if dy_far == 0 else (1 if dy_far in (1, 2) else 0)
            lx, rx = 3 + ins, 28 - ins
            for x in range(lx, rx + 1):
                if x in (lx, rx) or dy_far == 0:
                    col = C("kuro", 0)
                elif x in (lx + 1, rx - 1):
                    col = C("glass", 2) if x == lx + 1 else C("navy", 1)  # 1px side-window flank peek
                elif x == lx + 2:
                    col = C("red", 4)
                elif x == rx - 2:
                    col = C("red", 3)
                elif x == lx + 3:
                    col = C("yellow", 3)
                elif x == rx - 3:
                    col = C("yellow", 2)
                elif (y - y0) in (17, 35):
                    col = C("coolwhite", 3)
                else:
                    col = C("white", 6) if x in (8, 9) else (C("coolwhite", 5) if x < 19 else C("coolwhite", 4))
                cv.set(x, y, col)

        def pod(py0: int, py1: int) -> None:
            cv.rect(10, py0 + 1, 23, py1 + 1, C("coolwhite", 2))
            cv.frame(9, py0, 22, py1, C("steel", 3))
            cv.hline(10, 21, py0 + 1, C("white", 6))
            cv.rect(10, py0 + 2, 21, py1 - 1, C("coolwhite", 5))
            cv.hline(10, 21, py1 - 1 if down else py0 + 1, C("red", 4))
            for fx in (11, 15, 19):
                cv.rect(fx, py0 + 3, fx + 1, py1 - 3, C("navy", 1))
                cv.set(fx, py0 + 3, C("steel", 4))

        def hatch(hy0: int) -> None:
            cv.rect(13, hy0 + 1, 20, hy0 + 4, C("coolwhite", 2))
            cv.frame(12, hy0, 19, hy0 + 3, C("steel", 3))
            cv.rect(13, hy0 + 1, 18, hy0 + 2, C("white", 6))

        if down:
            hatch(y0 + 4)
            pod(y0 + 10, y0 + 20)
            hatch(y0 + 23)
            pod(y0 + 29, y0 + 39)
        else:
            pod(y0 + 5, y0 + 15)
            hatch(y0 + 18)
            pod(y0 + 24, y0 + 34)
            hatch(y0 + 37)

    if down:
        paint_bus_roof(3, 55)
        # Front roof brow + LED Route Destination Header (`y=56..59`)
        cv.rect(3, 56, 28, 59, C("kuro", 0))
        cv.hline(4, 27, 56, C("white", 6))
        cv.set(6, 58, C("red", 4))
        for lx in (9, 11, 13, 16, 18, 21, 23, 25):
            cv.set(lx, 58, C("yellow", 4) if lx < 15 else C("white", 6))

        # Panoramic Transit Windshield (`y=60..68, x=3..28`) + Rabbit-Ear Mirrors (`x=0..2, 29..31`)
        for y in range(60, 69):
            dy = y - 60
            for x in range(3, 29):
                if x in (3, 28) or y in (60, 68):
                    col = C("kuro", 0)
                elif x == 15:
                    col = C("kuro", 1)
                else:
                    diag = (x - 4) + dy
                    col = C("glass", 6 if diag in (4, 5, 16) else (4 if diag in (6, 17) else (2 if y <= 64 else 1)))
                cv.set(x, y, col)
        cv.hline(6, 13, 67, C("kuro", 0))
        cv.hline(17, 24, 67, C("kuro", 0))
        cv.hline(1, 3, 60, C("white", 6))
        cv.rect(0, 61, 1, 64, C("kuro", 0))
        cv.hline(28, 30, 60, C("coolwhite", 4))
        cv.rect(30, 61, 31, 64, C("kuro", 0))

        # Front Gold/Crimson Livery Fascia, Headlamps & Yellow Plate (`y=69..74`)
        for y in range(69, 75):
            for x in range(3, 29):
                if x in (3, 28) or y == 74:
                    col = C("kuro", 0)
                elif y == 69:
                    col = C("white", 6)
                elif y == 70:
                    col = C("yellow", 4)
                elif y == 71:
                    col = C("red", 4)
                else:
                    col = T[4 if x < 16 else 3]
                cv.set(x, y, col)
        for hx0, hx1 in ((4, 8), (23, 27)):
            cv.rect(hx0, 71, hx1, 72, C("white", 6))
            cv.hline(hx0, hx1, 72, C("glass", 6))
        cv.set(4, 73, C("yellow", 5) if left_scr else C("orange", 3))
        cv.set(27, 73, C("yellow", 5) if right_scr else C("orange", 3))
        draw_plate_ns(cv, 12, 72, 19, commercial=True)

    else:
        # Far-north windshield crown & rabbit-ear mirror arms
        cv.hline(6, 25, 2, C("kuro", 0))
        cv.hline(5, 26, 3, C("glass", 4))
        cv.hline(1, 3, 6, C("white", 6))
        cv.rect(0, 6, 1, 8, C("kuro", 0))
        cv.hline(28, 30, 6, C("coolwhite", 4))
        cv.rect(30, 6, 31, 8, C("kuro", 0))
        paint_bus_roof(4, 56)

        # Rear Crown + High-Mount Brake Bar (`y=57..59`)
        cv.rect(3, 57, 28, 59, C("kuro", 0))
        cv.hline(4, 27, 57, C("red", 4))
        cv.hline(9, 22, 58, C("pink", 5) if brake else C("red", 5))

        # Tinted Rear Bus Window (`y=60..65`)
        for y in range(60, 66):
            for x in range(3, 29):
                if x in (3, 28) or y == 65:
                    col = C("kuro", 0)
                elif x in (4, 27):
                    col = C("red", 4 if x == 4 else 3)
                elif x in (5, 26):
                    col = C("yellow", 3)
                else:
                    col = C("glass", 5 if (x + y) % 7 == 0 else 1)
                cv.set(x, y, col)

        # Rear Engine Decklid, Louver Grille, Tall LED Tail-Lamp Stacks & Yellow Plate (`y=66..74`)
        for y in range(66, 75):
            for x in range(3, 29):
                if x in (3, 28) or y == 74:
                    col = C("kuro", 0)
                elif y == 71:
                    col = C("yellow", 4)
                elif y == 72:
                    col = C("red", 4)
                else:
                    col = T[4 if x < 16 else 3]
                cv.set(x, y, col)
        cv.frame(9, 67, 22, 70, C("steel", 2))
        for ly in (68, 69):
            cv.hline(10, 21, ly, C("kuro", 1))
        tc = C("pink", 5) if brake else C("red", 5)
        for tx0, tx1, on in ((4, 6, left_scr), (25, 27, right_scr)):
            cv.frame(tx0, 66, tx1, 72, C("kuro", 0))
            cv.rect(tx0 + 1, 67, tx1 - 1, 69, tc)
            cv.set(tx0 + 1, 70, C("yellow", 5) if on else C("orange", 3))
            cv.set(tx0 + 1, 71, C("white", 6))
        draw_plate_ns(cv, 12, 72, 19, commercial=True)

    draw_ns_end_tires(cv, 75, 78, 4, 8, 23, 27, ph)
    return cv.img


# ===========================================================================
# FAMILY E: 3/4 Delivery Scooter (`mc-veh-scooter-delivery`, `L=2`: `32x32` EW & NS)
# Riderless 3/4 commuter scooter w/ brown insulated box lid, dark seat plane & windshield!
# ===========================================================================

def scooter_ew(sp: dict, facing_right: bool, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(32, 32)
    T = BODY["white"]

    def mx(u: int) -> int:
        return u if facing_right else (31 - u)

    near_sig = (sig == "R") if facing_right else (sig == "L")
    far_sig = (sig == "L") if facing_right else (sig == "R")

    draw_shadow_ew(cv, 4, 26, y_top=27)

    # 1. Insulated Brown Delivery Box on Rear Rack (`u=3..12, y=7..16`) with 4px 3/4 Top Lid (`y=7..10`)!
    bx0, bx1 = min(mx(3), mx(12)), max(mx(3), mx(12))
    cv.frame(bx0, 7, bx1, 16, C("wood", 1))
    # 3/4 Sunlit Brown Lid Top Plane (`y=8..10`)
    cv.hline(bx0 + 1, bx1 - 1, 8, C("cedar", 5))
    cv.rect(bx0 + 1, 9, bx1 - 1, 10, C("wood", 6))
    cv.hline(bx0 + 1, bx1 - 1, 11, C("wood", 2))  # Lid shutline
    # Box Side Wall (`y=12..15`) + Silver Latch & White Reflective Strip
    for y in range(12, 16):
        for x in range(bx0 + 1, bx1):
            cv.set(x, y, C("wood", 5) if x < (bx0 + bx1) // 2 else C("wood", 4))
    cv.hline(bx0 + 2, bx1 - 2, 13, C("white", 5))
    cv.set((bx0 + bx1) // 2, 12, C("steel", 6))
    cv.hline(min(mx(4), mx(13)), max(mx(4), mx(13)), 17, C("steel", 4))  # Rear steel rack

    # 2. Dark 2-Tier Stepped Saddle Top Plane (`u=12..19, y=13..17`)
    sx0, sx1 = min(mx(12), mx(19)), max(mx(12), mx(19))
    cv.rect(sx0, 14, sx1, 17, C("kuro", 1))
    cv.hline(sx0 + 1, sx1 - 1, 13, C("kuro", 3))  # Visible 3/4 seat top surface!
    cv.hline(sx0 + 1, sx1 - 1, 14, C("kuro", 2))

    # 3. Clear 3/4 Curved Windscreen (`u=20..24, y=5..11`), Handlebars & Mirrors
    wx0, wx1 = min(mx(20), mx(24)), max(mx(20), mx(24))
    cv.frame(wx0, 5, wx1, 11, C("kuro", 0))
    for y in range(6, 11):
        for x in range(wx0 + 1, wx1):
            cv.set(x, y, C("glass", 6 if (x + y) % 3 == 0 else 4))
    # Handlebars, dash & mirror stalk connected solidly down into front fairing
    cv.rect(min(mx(19), mx(22)), 10, max(mx(19), mx(22)), 12, C("kuro", 0))
    cv.set(mx(20), 9, C("teal", 5))
    cv.rect(min(mx(20), mx(21)), 7, max(mx(20), mx(21)), 8, C("kuro", 0))

    # 4. Pearl-White Rear Cowling (`u=4..15, y=18..22`), Floorboard (`u=14..21`) & Front Fairing (`u=19..27, y=12..22`)
    rc0, rc1 = min(mx(4), mx(15)), max(mx(4), mx(15))
    cv.frame(rc0, 18, rc1, 22, C("kuro", 0))
    for y in range(19, 22):
        for x in range(rc0 + 1, rc1):
            cv.set(x, y, T[6 if y == 19 else 4])
    cv.rect(min(mx(14), mx(21)), 21, max(mx(14), mx(21)), 23, C("kuro", 0))
    cv.hline(min(mx(15), mx(20)), max(mx(15), mx(20)), 21, C("asphalt", 3))

    ff0, ff1 = min(mx(19), mx(27)), max(mx(19), mx(27))
    cv.frame(ff0, 12, ff1, 22, C("kuro", 0))
    for y in range(13, 22):
        for u in range(20, 27):
            if u == 20 and y >= 15:
                col = C("kuro", 1)  # Inner leg-shield
            else:
                col = T[6 if y <= 15 else (5 if y <= 18 else 4)]
            cv.set(mx(u), y, col)
    # Front white fender (`u=22..28, y=20..22`) with dark edge
    fd0, fd1 = min(mx(22), mx(28)), max(mx(22), mx(28))
    cv.hline(fd0, fd1, 19, C("kuro", 0))
    cv.hline(fd0, fd1, 20, T[6])
    cv.hline(fd0, fd1, 21, T[3])
    cv.set(mx(28), 20, C("kuro", 0))
    cv.set(mx(28), 21, C("kuro", 0))

    # Headlamp, Tail/Brake Lamp & Turn Signals
    cv.rect(min(mx(26), mx(27)), 14, max(mx(26), mx(27)), 16, C("white", 6))
    cv.set(mx(26), 15, C("glass", 6))
    cv.rect(min(mx(3), mx(4)), 18, max(mx(3), mx(4)), 19, C("pink", 5) if brake else C("red", 5))
    if near_sig:
        cv.rect(min(mx(25), mx(26)), 17, max(mx(25), mx(26)), 18, C("yellow", 5))
        cv.rect(min(mx(4), mx(5)), 19, max(mx(4), mx(5)), 20, C("yellow", 5))
    if far_sig:
        cv.rect(min(mx(23), mx(24)), 11, max(mx(23), mx(24)), 12, C("yellow", 5))
        cv.rect(min(mx(3), mx(4)), 8, max(mx(3), mx(4)), 9, C("yellow", 5))

    draw_scooter_wheel_ew(cv, mx(8), ph)
    draw_scooter_wheel_ew(cv, mx(24), ph)
    return cv.img


def scooter_ns(sp: dict, view: str, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off") -> Image.Image:
    cv = Canvas(32, 32)
    T = BODY["white"]
    down = view == "down"
    left_scr = (sig == "R") if down else (sig == "L")
    right_scr = (sig == "L") if down else (sig == "R")

    # Ground shadow (`x=10..22, y=28..30`)
    cv.rect(11, 28, 21, 29, C("asphalt", 0))
    cv.hline(12, 22, 30, C("asphalt", 1))

    if down:
        # 1. Far-North Brown Delivery Box Top Lid (`x=10..21, y=3..8`)
        cv.frame(10, 3, 21, 8, C("wood", 1))
        cv.hline(11, 20, 4, C("cedar", 5))
        cv.rect(11, 5, 20, 6, C("wood", 6))
        cv.hline(11, 20, 7, C("wood", 4))

        # 2. Visible Dark 3/4 Seat Top Plane (`x=11..20, y=8..12`)
        cv.frame(11, 8, 20, 12, C("kuro", 0))
        cv.rect(12, 9, 19, 11, C("kuro", 3))
        cv.hline(12, 16, 9, C("kuro", 4))

        # 3. Handlebars (`x=7..24, y=13..14`), Twin Mirrors & Clear Curved Windshield (`x=12..19, y=11..16`)
        cv.rect(7, 13, 24, 14, C("kuro", 0))
        cv.hline(8, 23, 13, C("steel", 5))
        cv.rect(6, 10, 8, 12, C("kuro", 1))
        cv.set(6, 10, C("white", 6))
        cv.rect(23, 10, 25, 12, C("kuro", 1))
        cv.frame(12, 11, 19, 16, C("steel", 4))
        for y in range(12, 16):
            for x in range(13, 19):
                cv.set(x, y, C("glass", 6 if (x + y) == 28 else 4))

        # 4. Pearl-White Front Nose Fairing (`x=10..21, y=16..23`), Headlamp & Blinkers
        for y in range(16, 24):
            ins = 1 if y >= 22 else 0
            for x in range(10 + ins, 22 - ins):
                if x in (10 + ins, 21 - ins):
                    col = C("kuro", 0)
                else:
                    col = T[6 if x < 16 else 4]
                cv.set(x, y, col)
        cv.rect(13, 17, 18, 19, C("white", 6))
        cv.hline(14, 17, 18, C("glass", 6))
        cv.rect(8, 15, 9, 16, C("yellow", 5) if left_scr else C("orange", 3))
        cv.rect(22, 15, 23, 16, C("yellow", 5) if right_scr else C("orange", 3))
        # White front fender + Front tire (`x=14..17, y=23..29`)
        cv.rect(13, 21, 18, 23, T[5])
        for y in range(23, 30):
            for x in range(14, 18):
                tread = (x in (15, 16)) and ((y + ph) % 2 == 0)
                cv.set(x, y, C("kuro", 2 if tread else 0))

    else:
        # 1. Far-North Clear Windshield (`x=12..19, y=3..7`), Mirrors & Handlebars (`x=7..24, y=8..9`)
        cv.frame(12, 3, 19, 7, C("steel", 4))
        cv.rect(13, 4, 18, 6, C("glass", 5))
        cv.set(14, 4, C("white", 6))
        cv.rect(6, 5, 8, 7, C("kuro", 1))
        cv.rect(23, 5, 25, 7, C("kuro", 1))
        cv.rect(7, 8, 24, 9, C("kuro", 0))
        cv.hline(8, 23, 8, C("steel", 5))

        # 2. Visible Dark 3/4 Seat Top Plane (`x=11..20, y=9..13`)
        cv.frame(11, 9, 20, 13, C("kuro", 0))
        cv.rect(12, 10, 19, 12, C("kuro", 3))
        cv.hline(12, 16, 10, C("kuro", 4))

        # 3. Insulated Brown Delivery Box (`x=9..22, y=14..23`): 5px 3/4 Top Lid (`y=14..18`) + Rear Door (`y=19..23`)!
        cv.frame(9, 14, 22, 23, C("wood", 1))
        cv.hline(10, 21, 15, C("cedar", 5))
        cv.rect(10, 16, 21, 17, C("wood", 6))
        cv.hline(10, 21, 18, C("wood", 2))
        for y in range(19, 23):
            for x in range(10, 22):
                cv.set(x, y, C("wood", 5 if x < 16 else 4))
        cv.hline(11, 20, 21, C("white", 5))
        cv.rect(15, 19, 16, 20, C("steel", 6))

        # 4. Rear Tail/Brake Lamp, Blinkers, Mini Plate & Rear Tire (`y=24..29`)
        cv.rect(11, 24, 20, 25, T[4])
        cv.hline(13, 18, 24, C("pink", 5) if brake else C("red", 5))
        if brake:
            cv.hline(12, 19, 25, C("red", 5))
        cv.rect(9, 24, 10, 25, C("yellow", 5) if left_scr else C("orange", 3))
        cv.rect(21, 24, 22, 25, C("yellow", 5) if right_scr else C("orange", 3))
        cv.rect(14, 25, 17, 26, C("white", 6))
        cv.set(14, 25, C("blue", 4))
        for y in range(26, 30):
            for x in range(14, 18):
                tread = (x in (15, 16)) and ((y + ph) % 2 == 0)
                cv.set(x, y, C("kuro", 2 if tread else 0))
        cv.rect(18, 26, 19, 28, C("steel", 4))  # Exhaust muffler

    return cv.img


# ===========================================================================
# Catalogue, Runtime Sheet Packing & QA Contact Board
# ===========================================================================

VEH = {
    "mc-veh-police-a":         dict(fn="car", ramp="pwhite", police=True, beacon=True, L=3),
    "mc-veh-taxi-b":           dict(fn="car", ramp="taxi", taxi=True, teal=True, chrome=True, L=3),
    "mc-veh-car2-c-red":       dict(fn="car", ramp="red", sport=True, L=3),
    "mc-veh-car2-c-beige":     dict(fn="car", ramp="beige", sport=True, L=3),
    "mc-veh-car2-c-green":     dict(fn="car", ramp="green", sport=True, L=3),
    "mc-veh-sedan-a-navy":     dict(fn="car", ramp="navy", chrome=True, L=3),
    "mc-veh-sedan-a-white":    dict(fn="car", ramp="white", L=3),
    "mc-veh-sedan-a-black":    dict(fn="car", ramp="black", chrome=True, L=3),
    "mc-veh-sedan-a":          dict(fn="car", ramp="silver", chrome=True, L=3),
    "mc-veh-van-a":            dict(fn="van", ramp="truck", L=3),
    "mc-veh-truck-a":          dict(fn="box", kind="truck", ramp="truck", L=4),
    "mc-veh-ambulance-a":      dict(fn="box", kind="ambulance", ramp="white", beacon=True, L=4),
    "mc-veh-firetruck-b":      dict(fn="box", kind="fire", ramp="fire", beacon=True, L=4),
    "mc-veh-bus-a":            dict(fn="bus", ramp="bus", open_door=True, L=5),
    "mc-veh-scooter-delivery": dict(fn="scooter", ramp="white", L=2),
}

EW_FN = dict(car=car_ew, van=van_ew, box=box_ew, bus=bus_ew, scooter=scooter_ew)
NS_FN = dict(car=car_ns, van=van_ns, box=box_ns, bus=bus_ns, scooter=scooter_ns)

# Runtime contract columns: base, _0.._3 (wheel phase + beacon off/red/off/blue), _brake, _sigL, _sigR (+ _open on bus EW)
COLS: list[tuple[str, dict]] = [
    ("",       dict(ph=0, beacon="off")),
    ("_0",     dict(ph=0, beacon="off")),
    ("_1",     dict(ph=1, beacon="red")),
    ("_2",     dict(ph=2, beacon="off")),
    ("_3",     dict(ph=3, beacon="blue")),
    ("_brake", dict(ph=0, beacon="off", brake=True)),
    ("_sigL",  dict(ph=0, beacon="off", sig="L")),
    ("_sigR",  dict(ph=0, beacon="off", sig="R")),
]


def render_frame(vid: str, view: str, *, ph: int = 0, brake: bool = False, sig: str | None = None, beacon: str = "off", open_: bool = False) -> Image.Image:
    sp = VEH[vid]
    b_mode = beacon if sp.get("beacon") else "off"
    if view in ("right", "left"):
        fn = EW_FN[sp["fn"]]
        kw = dict(ph=ph, brake=brake, sig=sig, beacon=b_mode)
        if sp["fn"] == "bus":
            kw["open_"] = open_
        return fn(sp, view == "right", **kw)
    return NS_FN[sp["fn"]](sp, view, ph=ph, brake=brake, sig=sig, beacon=b_mode)


def build_sheet(vid: str) -> Image.Image:
    sp = VEH[vid]
    L = sp["L"]
    ew_w, ew_h = L * 16, 32
    ns_w, ns_h = 32, L * 16
    has_open = bool(sp.get("open_door"))
    W = max(ew_w * (len(COLS) + (1 if has_open else 0)), ns_w * len(COLS))
    H = ew_h * 2 + ns_h * 2
    im = Image.new("RGBA", (W, H), TRANSPARENT)
    y = 0
    for view, cw, ch in (("right", ew_w, ew_h), ("left", ew_w, ew_h), ("up", ns_w, ns_h), ("down", ns_w, ns_h)):
        cols = COLS + ([("_open", dict(ph=0, beacon="off", open_=True))] if (has_open and view in ("right", "left")) else [])
        for i, (_, kw) in enumerate(cols):
            f = render_frame(vid, view, **kw)
            assert f.size == (cw, ch), f"{vid} {view}: got {f.size}, expected {(cw, ch)}"
            im.alpha_composite(f, (i * cw, y))
        y += ch
    return im


def build_board(board_path: str, zoom: int = 2) -> Image.Image:
    """Render QA contact board showing R, L, D (front), U (rear), and active state frames on a 16px road grid."""
    out_p = Path(board_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)

    rows: list[tuple[str, list[Image.Image]]] = []
    for vid, sp in VEH.items():
        if sp.get("beacon"):
            ims = [
                render_frame(vid, "right", ph=1, beacon="red"),
                render_frame(vid, "left", ph=3, beacon="blue"),
                render_frame(vid, "down", ph=1, beacon="red"),
                render_frame(vid, "up", ph=3, beacon="blue", brake=True),
            ]
        elif sp.get("open_door"):
            ims = [
                render_frame(vid, "right"),
                render_frame(vid, "left"),
                render_frame(vid, "right", open_=True),
                render_frame(vid, "down"),
                render_frame(vid, "up", brake=True),
            ]
        else:
            ims = [
                render_frame(vid, "right"),
                render_frame(vid, "left"),
                render_frame(vid, "down"),
                render_frame(vid, "up"),
                render_frame(vid, "up", brake=True, sig="L"),
            ]
        rows.append((vid, ims))

    pad = 8
    label_w = 136
    W = label_w + max(sum(i.width for i in ims) + pad * (len(ims) + 1) for _, ims in rows)
    H = sum(max(i.height for i in ims) + pad for _, ims in rows) + pad
    b = Image.new("RGBA", (W, H), (54, 52, 66, 255))
    d = ImageDraw.Draw(b)
    for gx in range(label_w, W, 16):
        d.line([(gx, 0), (gx, H)], fill=(64, 62, 78, 255))
    for gy in range(0, H, 16):
        d.line([(label_w, gy), (W, gy)], fill=(64, 62, 78, 255))

    y = pad
    for vid, ims in rows:
        rh = max(i.height for i in ims)
        d.text((6, y + rh // 2 - 5), vid.replace("mc-veh-", ""), fill=(220, 226, 240, 255))
        x = label_w + pad
        for im in ims:
            b.alpha_composite(im, (x, y + rh - im.height))
            x += im.width + pad
        y += rh + pad

    scaled = b.resize((W * zoom, H * zoom), Image.NEAREST)
    scaled.save(out_p)
    return scaled


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python3 gen4.py <outdir> [--board board.png] [--manifest manifest.json]")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    man = {}
    for vid, sp in VEH.items():
        im = build_sheet(vid)
        im.save(out / f"{vid}.png")
        man[vid] = dict(
            L=sp["L"],
            size=list(im.size),
            ew=[sp["L"] * 16, 32],
            ns=[32, sp["L"] * 16],
            rows=["right", "left", "up", "down"],
            cols=[n for n, _ in COLS] + (["_open"] if sp.get("open_door") else []),
        )
    if "--manifest" in sys.argv:
        mpath = Path(sys.argv[sys.argv.index("--manifest") + 1])
        mpath.parent.mkdir(parents=True, exist_ok=True)
        mpath.write_text(json.dumps(man, indent=1), encoding="utf-8")
    if "--board" in sys.argv:
        bpath = sys.argv[sys.argv.index("--board") + 1]
        build_board(bpath)
    print(f"wrote {len(man)} unified 3/4 4-dir vehicle sheets to {out}")


if __name__ == "__main__":
    main()
