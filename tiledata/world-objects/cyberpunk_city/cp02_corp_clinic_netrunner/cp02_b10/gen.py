#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp02_corp_clinic_netrunner / cp02_b10.

Batch: 배터리 충전소·전력 변전·광통신 허브 (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, no #000000)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw


BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def _find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "harness/object-gen-v2/palettes/fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate harness/object-gen-v2/palettes/fable-city.json")


REPO_ROOT = _find_repo_root(BATCH_DIR)
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"

Color = tuple[int, int, int, int]


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class Palette:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, cols in raw["ramps"].items():
            rgba_list = [_hex_to_rgba(c) for c in cols]
            self.ramps[name] = rgba_list
            for r, g, b, _ in rgba_list:
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]


class PixelCanvas:
    """Binary-alpha, palette-locked 1x pixel-art canvas."""

    def __init__(self, w: int, h: int, pal: Palette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, color: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                rgb = (color[0], color[1], color[2])
                if rgb not in self.pal.allowed_rgb or rgb == (0, 0, 0):
                    raise ValueError(f"Illegal palette color {rgb}")
                self.px[x, y] = (color[0], color[1], color[2], 255)

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: Color | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: Color | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, fill: Color | None, outline: Color | None = None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        *,
        out: Color,
        top_fill: Color,
        top_hi: Color,
        front_fill: Color,
        front_hi: Color,
        front_sh: Color,
        top_h: int,
        chamfer: bool = False,
    ) -> int:
        """Draw a crisp 3/4 box with visible top plane and front elevation. Returns y_split."""
        y_split = y0 + top_h
        # Top plane
        self.rect(x0, y0, x1, y_split, top_fill, outline=out)
        self.hline(x0 + 1, x1 - 1, y0 + 1, top_hi)
        self.vline(x0 + 1, y0 + 1, y_split - 1, top_hi)
        # Front face
        self.rect(x0, y_split, x1, y1, front_fill, outline=out)
        self.hline(x0 + 1, x1 - 1, y_split, front_hi)
        self.vline(x0 + 1, y_split + 1, y1 - 1, front_hi)
        self.vline(x1 - 1, y_split + 1, y1 - 1, front_sh)
        self.hline(x0 + 1, x1 - 1, y1 - 1, front_sh)
        if chamfer:
            for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                self.set(cx, cy, None)
            self.set(x0 + 1, y0 + 1, out)
            self.set(x1 - 1, y0 + 1, out)
            self.set(x0 + 1, y1 - 1, out)
            self.set(x1 - 1, y1 - 1, out)
        return y_split

    def hazard_band(self, x0: int, y0: int, x1: int, y1: int, c_yel: Color, c_yel_hi: Color, c_dark: Color, period: int = 4) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                phase = (x + y) % period
                if phase < period // 2:
                    self.set(x, y, c_yel_hi if y == y0 else c_yel)
                else:
                    self.set(x, y, c_dark)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. cp-w02-pwr-chg.png — 48x48 (3x3, Class A)
# Sleek dual-port cyber EV charging pillar with glowing cyan coils & cables
# ---------------------------------------------------------------------------
def draw_pwr_chg(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    out = pal.c("kuro", 0)

    # Heavy 3/4 street charging island curb pad (x=3..44, y=35..46)
    cv.bevel_box(
        3, 35, 44, 46,
        out=out,
        top_fill=pal.c("asphalt", 3),
        top_hi=pal.c("asphalt", 4),
        front_fill=pal.c("asphalt", 1),
        front_hi=pal.c("asphalt", 2),
        front_sh=pal.c("asphalt", 0),
        top_h=6,
        chamfer=True,
    )
    # Corner yellow safety bumper blocks on curb front
    cv.hazard_band(5, 42, 13, 44, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)
    cv.hazard_band(34, 42, 42, 44, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)
    # Glowing cyan underglow strip along center curb apron
    cv.hline(16, 31, 43, pal.c("glass", 5))
    cv.hline(17, 30, 44, pal.c("teal", 3))
    # Anchor bolts on island deck
    for bx in (6, 41):
        cv.set(bx, 37, pal.c("steel", 5))
        cv.set(bx, 38, pal.c("kuro", 1))

    # Main dual-port charging monolith body (x=11..36, y=4..40)
    # Angled sleek 3/4 canopy crown (y=2..11)
    cv.bevel_box(
        10, 2, 37, 12,
        out=out,
        top_fill=pal.c("kawara", 4),
        top_hi=pal.c("kawara", 6),
        front_fill=pal.c("kawara", 2),
        front_hi=pal.c("kawara", 5),
        front_sh=pal.c("kawara", 1),
        top_h=6,
        chamfer=True,
    )
    # Roof heat-sink ribs + dual neon beacon bars (cyan left, magenta right)
    for rx in range(14, 34, 3):
        cv.hline(rx, rx + 1, 4, pal.c("kawara", 2))
        cv.hline(rx, rx + 1, 5, pal.c("kawara", 5))
    cv.hline(13, 21, 9, pal.c("glass", 6))
    cv.hline(13, 21, 10, pal.c("teal", 4))
    cv.hline(26, 34, 9, pal.c("pink", 5))
    cv.hline(26, 34, 10, pal.c("pink", 3))

    # Lower pillar body (x=11..36, y=12..40)
    cv.rect(11, 12, 36, 40, pal.c("kuro", 2), outline=out)
    cv.vline(12, 13, 39, pal.c("kawara", 4))
    cv.vline(13, 13, 39, pal.c("kuro", 3))
    cv.vline(35, 13, 39, pal.c("kuro", 1))
    cv.hline(12, 35, 39, pal.c("kuro", 1))
    # Pillar base flange collar
    cv.rect(10, 38, 37, 40, pal.c("steel", 2), outline=out)
    cv.hline(11, 36, 38, pal.c("steel", 4))

    # Upper holographic charge monitor & tariff HUD (x=14..33, y=13..20)
    cv.rect(14, 13, 33, 20, pal.c("navy", 0), outline=pal.c("steel", 1))
    cv.hline(15, 32, 14, pal.c("glass", 2))
    # Dual port status meters inside HUD
    # Port A (left): 100% charged cyan-green bar
    cv.hline(16, 22, 16, pal.c("glass", 6))
    cv.hline(16, 22, 17, pal.c("teal", 4))
    cv.hline(16, 20, 18, pal.c("green", 4))
    # Divider
    cv.vline(23, 14, 19, pal.c("navy", 2))
    cv.vline(24, 14, 19, pal.c("navy", 1))
    # Port B (right): active fast-charge amber/magenta pulse
    cv.hline(25, 31, 16, pal.c("yellow", 5))
    cv.hline(25, 29, 17, pal.c("orange", 4))
    cv.hline(25, 31, 18, pal.c("pink", 4))

    # Center armored spine between the twin induction coil bays
    cv.rect(22, 21, 25, 37, pal.c("kuro", 3), outline=out)
    cv.vline(23, 22, 36, pal.c("steel", 4))
    # Card tap / NFC reader in center spine
    cv.rect(23, 25, 24, 27, pal.c("teal", 4))

    # Twin glowing cyan induction coil chambers (left x=14..21, right x=26..33, y=22..36)
    for cx0, cx1 in ((14, 21), (26, 33)):
        cv.rect(cx0, 22, cx1, 36, pal.c("glass", 0), outline=out)
        # Glowing plasma induction coil windings (4 stacked luminous rings)
        for ry in (24, 27, 30, 33):
            cv.hline(cx0 + 1, cx1 - 1, ry, pal.c("glass", 4))
            cv.hline(cx0 + 2, cx1 - 2, ry, pal.c("glass", 6))
            cv.set(cx0 + 3, ry, pal.c("white", 6))
            cv.hline(cx0 + 1, cx1 - 1, ry + 1, pal.c("teal", 2))
        # Vertical glass reflection highlight on left of coil tube
        cv.vline(cx0 + 1, 23, 35, pal.c("glass", 3))

    # Left & right side holster pods + heavy EV charging guns (x=6..11 & x=36..41)
    # Left holster pod (3/4 top + front)
    cv.bevel_box(
        6, 18, 11, 29,
        out=out,
        top_fill=pal.c("steel", 4),
        top_hi=pal.c("steel", 5),
        front_fill=pal.c("steel", 2),
        front_hi=pal.c("steel", 3),
        front_sh=pal.c("steel", 1),
        top_h=3,
    )
    # Left charging gun handle (yellow/orange grip + cyan power LED)
    cv.rect(5, 21, 8, 27, pal.c("yellow", 3), outline=out)
    cv.vline(6, 22, 26, pal.c("yellow", 5))
    cv.set(7, 22, pal.c("glass", 6))

    # Right holster pod
    cv.bevel_box(
        36, 18, 41, 29,
        out=out,
        top_fill=pal.c("steel", 3),
        top_hi=pal.c("steel", 4),
        front_fill=pal.c("steel", 1),
        front_hi=pal.c("steel", 2),
        front_sh=pal.c("kuro", 1),
        top_h=3,
    )
    # Right charging gun handle
    cv.rect(39, 21, 42, 27, pal.c("orange", 3), outline=out)
    cv.vline(40, 22, 26, pal.c("orange", 5))
    cv.set(40, 22, pal.c("glass", 6))

    # Heavy armored charging cables looping down from guns to pillar lower couplers
    # Left cable loop
    left_pts = [(6, 28), (5, 31), (5, 35), (6, 39), (8, 41), (10, 40), (11, 36), (11, 33)]
    for i in range(len(left_pts) - 1):
        cv.line(left_pts[i][0], left_pts[i][1], left_pts[i + 1][0], left_pts[i + 1][1], out)
    for cx, cy in ((6, 29), (6, 32), (6, 35), (7, 38), (9, 40), (10, 38), (10, 35)):
        cv.set(cx, cy, pal.c("kuro", 3))
        cv.set(cx - 1, cy, out)
        cv.set(cx + 1, cy, out)
    cv.set(6, 33, pal.c("glass", 5))
    cv.set(8, 39, pal.c("glass", 4))

    # Right cable loop
    right_pts = [(41, 28), (42, 31), (42, 35), (41, 39), (39, 41), (37, 40), (36, 36), (36, 33)]
    for i in range(len(right_pts) - 1):
        cv.line(right_pts[i][0], right_pts[i][1], right_pts[i + 1][0], right_pts[i + 1][1], out)
    for cx, cy in ((41, 29), (41, 32), (41, 35), (40, 38), (38, 40), (37, 38), (37, 35)):
        cv.set(cx, cy, pal.c("kuro", 2))
        cv.set(cx - 1, cy, out)
        cv.set(cx + 1, cy, out)
    cv.set(41, 33, pal.c("orange", 4))
    cv.set(39, 39, pal.c("orange", 3))

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w02-pwr-xfrm.png — 48x48 (3x3, Class A)
# Armored industrial grey substation transformer with ceramic insulators
# ---------------------------------------------------------------------------
def draw_pwr_xfrm(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    out = pal.c("kuro", 0)

    # Concrete & heavy steel transformer foundation slab (x=2..45, y=38..46)
    cv.bevel_box(
        2, 38, 45, 46,
        out=out,
        top_fill=pal.c("concrete", 3),
        top_hi=pal.c("concrete", 4),
        front_fill=pal.c("concrete", 1),
        front_hi=pal.c("concrete", 2),
        front_sh=pal.c("concrete", 0),
        top_h=4,
        chamfer=True,
    )
    # Hazard stripe apron embedded across front concrete curb
    cv.hazard_band(5, 43, 42, 45, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=6)

    # Left & Right external radiator cooling fin banks (x=3..9 & x=38..44, y=17..41)
    for rx0, rx1, is_left in ((3, 9, True), (38, 44, False)):
        cv.bevel_box(
            rx0, 17, rx1, 41,
            out=out,
            top_fill=pal.c("steel", 4 if is_left else 3),
            top_hi=pal.c("steel", 5 if is_left else 4),
            front_fill=pal.c("steel", 2 if is_left else 1),
            front_hi=pal.c("steel", 3 if is_left else 2),
            front_sh=pal.c("kuro", 1),
            top_h=5,
        )
        # Vertical radiator cooling fins (alternating highlight plate + deep shadow slot)
        for fx in range(rx0 + 1, rx1, 2):
            cv.vline(fx, 23, 39, pal.c("steel", 4 if is_left else 3))
            if fx + 1 < rx1:
                cv.vline(fx + 1, 23, 39, pal.c("kuro", 1))
        # Horizontal manifold tie-bars
        cv.hline(rx0 + 1, rx1 - 1, 26, pal.c("steel", 2))
        cv.hline(rx0 + 1, rx1 - 1, 35, pal.c("steel", 2))

    # Main armored industrial grey substation transformer tank (x=9..38, y=13..42)
    cv.bevel_box(
        9, 13, 38, 42,
        out=out,
        top_fill=pal.c("steel", 4),
        top_hi=pal.c("steel", 6),
        front_fill=pal.c("steel", 3),
        front_hi=pal.c("steel", 5),
        front_sh=pal.c("steel", 1),
        top_h=9,
    )
    # Extra structural corner armor ribs on tank front
    cv.rect(10, 23, 12, 41, pal.c("steel", 4))
    cv.rect(35, 23, 37, 41, pal.c("steel", 2))
    # Bolted top inspection hatch & pressure relief valve on 3/4 roof deck
    cv.rect(26, 15, 35, 19, pal.c("steel", 3), outline=pal.c("steel", 1))
    cv.hline(27, 34, 16, pal.c("steel", 5))

    # Cylindrical oil conservator expansion drum mounted on upper-left roof (x=10..22, y=8..14)
    cv.rect(12, 13, 13, 15, pal.c("kuro", 2))
    cv.rect(19, 13, 20, 15, pal.c("kuro", 2))
    cv.rect(10, 8, 22, 13, pal.c("steel", 3), outline=out)
    cv.hline(11, 21, 9, pal.c("steel", 6))
    cv.hline(11, 21, 10, pal.c("steel", 4))
    cv.hline(11, 21, 12, pal.c("steel", 1))
    # Oil sight glass on conservator end-cap
    cv.vline(11, 9, 11, pal.c("yellow", 4))

    # Three tall ribbed ceramic HV bushings / insulators on top deck (cx = 15, 24, 33)
    # Connect upper HV copper/cyan busbar line across insulator tips
    cv.hline(15, 33, 3, pal.c("orange", 4))
    cv.hline(15, 33, 4, pal.c("orange", 2))
    for cx in (15, 24, 33):
        # Mounting flange on transformer top
        cv.rect(cx - 2, 14, cx + 2, 16, pal.c("kuro", 2), outline=out)
        cv.hline(cx - 1, cx + 1, 14, pal.c("steel", 4))
        # Ribbed brown-terracotta / porcelain ceramic insulator sheds (4 stacked discs)
        for sy in (6, 8, 10, 12):
            cv.hline(cx - 3, cx + 3, sy, out)
            cv.hline(cx - 2, cx + 2, sy, pal.c("brick", 4))
            cv.set(cx - 2, sy, pal.c("brick", 6))
            cv.set(cx - 1, sy, pal.c("coolwhite", 4))
            cv.set(cx + 2, sy, pal.c("brick", 2))
            cv.hline(cx - 2, cx + 2, sy + 1, pal.c("brick", 1))
            cv.set(cx - 3, sy + 1, out)
            cv.set(cx + 3, sy + 1, out)
        # Brass/amber HV terminal spike at top (y=1..5)
        cv.rect(cx - 1, 2, cx + 1, 5, pal.c("yellow", 3), outline=out)
        cv.vline(cx, 1, 4, pal.c("yellow", 5))
        cv.set(cx, 1, pal.c("glass", 6))  # corona arc glint

    # Front tank industrial details (y=23..41)
    # Recessed armored control & meter door (x=14..27, y=24..36)
    cv.rect(14, 24, 27, 36, pal.c("steel", 2), outline=pal.c("steel", 0))
    cv.hline(15, 26, 25, pal.c("steel", 4))
    # High-voltage warning triangle / yellow hazard badge on door
    cv.rect(16, 26, 21, 31, pal.c("yellow", 3), outline=out)
    cv.set(18, 27, pal.c("yellow", 5))
    cv.set(19, 28, pal.c("kuro", 0))
    cv.set(18, 29, pal.c("kuro", 0))
    cv.set(19, 30, pal.c("yellow", 5))
    # Digital load & temp LEDs next to warning placard
    cv.rect(23, 26, 25, 31, pal.c("navy", 0), outline=pal.c("steel", 1))
    cv.set(24, 27, pal.c("glass", 6))
    cv.set(24, 29, pal.c("green", 4))
    cv.set(24, 30, pal.c("orange", 4))
    # Stencil hazard stripe bar along bottom of tank front
    cv.hazard_band(14, 38, 33, 40, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)

    # Heavy secondary HV junction box on right front (x=29..34, y=25..36)
    cv.bevel_box(
        29, 25, 34, 35,
        out=out,
        top_fill=pal.c("kawara", 4),
        top_hi=pal.c("kawara", 5),
        front_fill=pal.c("kawara", 2),
        front_hi=pal.c("kawara", 3),
        front_sh=pal.c("kawara", 1),
        top_h=2,
    )
    # Heavy armored cable dropping from junction box into concrete slab
    cv.rect(31, 35, 32, 41, pal.c("orange", 3))
    cv.vline(30, 35, 41, out)
    cv.vline(33, 35, 41, out)

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w02-pwr-batt.png — 48x48 (3x3, Class A)
# Heavy steel bay storing six glowing green-and-yellow cylindrical energy cores
# ---------------------------------------------------------------------------
def draw_pwr_batt(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    out = pal.c("kuro", 0)

    # Heavy modular steel rack bay (x=4..43, y=3..46)
    # 3/4 Top canopy & power busbar header (x=4..43, y=3..13)
    cv.bevel_box(
        4, 3, 43, 14,
        out=out,
        top_fill=pal.c("kuro", 4),
        top_hi=pal.c("kuro", 6),
        front_fill=pal.c("kuro", 2),
        front_hi=pal.c("kuro", 4),
        front_sh=pal.c("kuro", 1),
        top_h=7,
        chamfer=True,
    )
    # Top deck power busbar conduits & cooling exhaust vents
    cv.rect(8, 5, 39, 7, pal.c("kuro", 2), outline=pal.c("kuro", 1))
    cv.hline(9, 38, 6, pal.c("orange", 3))
    for vx in range(10, 38, 4):
        cv.hline(vx, vx + 1, 8, pal.c("kuro", 1))
    # Header status strip (green + cyan telemetry LEDs)
    cv.hline(9, 22, 12, pal.c("green", 4))
    cv.hline(25, 31, 12, pal.c("glass", 5))
    cv.hline(34, 38, 12, pal.c("yellow", 4))

    # Main bay structural frame & recessed dark cradle backplane (x=4..43, y=14..41)
    cv.rect(4, 14, 43, 41, pal.c("kuro", 1), outline=out)
    # Left & right heavy vertical steel stanchions with yellow safety bumper stripes
    cv.rect(4, 14, 7, 41, pal.c("kuro", 3), outline=out)
    cv.vline(5, 15, 40, pal.c("kuro", 5))
    cv.hazard_band(5, 24, 6, 31, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)

    cv.rect(40, 14, 43, 41, pal.c("kuro", 2), outline=out)
    cv.vline(41, 15, 40, pal.c("kuro", 4))
    cv.hazard_band(41, 24, 42, 31, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)

    # Middle horizontal steel shelf divider (y=26..28)
    cv.rect(7, 26, 40, 28, pal.c("steel", 2), outline=out)
    cv.hline(8, 39, 27, pal.c("steel", 4))
    # Vertical slot dividers
    for vx in (18, 29):
        cv.rect(vx, 14, vx + 1, 40, pal.c("kuro", 2))

    # Base heavy steel forklift skid (x=3..44, y=41..46)
    cv.bevel_box(
        3, 41, 44, 46,
        out=out,
        top_fill=pal.c("steel", 3),
        top_hi=pal.c("steel", 5),
        front_fill=pal.c("kuro", 2),
        front_hi=pal.c("steel", 3),
        front_sh=pal.c("kuro", 1),
        top_h=2,
    )
    # Forklift pockets in base skid
    cv.rect(10, 43, 17, 45, out)
    cv.rect(30, 43, 37, 45, out)
    cv.hline(11, 16, 44, pal.c("kuro", 1))
    cv.hline(31, 36, 44, pal.c("kuro", 1))

    # Six cylindrical glowing green-and-yellow mega energy cores (3 cols x 2 rows)
    col_ranges = [(9, 17), (19, 28), (30, 38)]
    row_ranges = [(15, 25), (29, 39)]
    for r_idx, (ry0, ry1) in enumerate(row_ranges):
        for c_idx, (cx0, cx1) in enumerate(col_ranges):
            # Core #5 (bottom-right) is at 75% yellow-amber fast-charging; others full green-yellow!
            amber_mode = (r_idx == 1 and c_idx == 2)
            # Top 3/4 locking cap collar of cylinder
            cv.rect(cx0 + 1, ry0, cx1 - 1, ry0 + 2, pal.c("steel", 3), outline=out)
            cv.hline(cx0 + 2, cx1 - 2, ry0 + 1, pal.c("steel", 5))
            # Pull-handle bar on front of core cap
            cv.hline(cx0 + 3, cx1 - 3, ry0, pal.c("yellow", 4))

            # Glowing cylindrical energy vessel body (ry0+3 .. ry1-2)
            for y in range(ry0 + 3, ry1 - 1):
                cv.set(cx0 + 1, y, out)
                cv.set(cx1 - 1, y, out)
                if amber_mode:
                    cv.set(cx0 + 2, y, pal.c("orange", 3))
                    cv.set(cx0 + 3, y, pal.c("yellow", 5))
                    for mx in range(cx0 + 4, cx1 - 2):
                        cv.set(mx, y, pal.c("yellow", 4))
                    cv.set(cx1 - 2, y, pal.c("orange", 2))
                else:
                    # Luminous green-and-yellow plasma gradient across cylinder diameter
                    cv.set(cx0 + 2, y, pal.c("green", 3))
                    cv.set(cx0 + 3, y, pal.c("foliage", 6))  # bright yellow-green core highlight
                    cv.set(cx0 + 4, y, pal.c("yellow", 5) if (y - ry0) % 3 != 0 else pal.c("green", 5))
                    for mx in range(cx0 + 5, cx1 - 2):
                        cv.set(mx, y, pal.c("foliage", 5))
                    cv.set(cx1 - 2, y, pal.c("green", 2))

            # Metallic containment rings wrapping cylinder mid-section
            mid_y = (ry0 + ry1) // 2 + 1
            cv.hline(cx0 + 2, cx1 - 2, mid_y, pal.c("kuro", 2))
            cv.set(cx0 + 3, mid_y, pal.c("steel", 5))
            # Specular glass spark pixel
            cv.set(cx0 + 3, ry0 + 4, pal.c("white", 6))

            # Bottom metallic socket base of cylinder
            cv.rect(cx0 + 1, ry1 - 1, cx1 - 1, ry1, pal.c("steel", 2), outline=out)
            cv.hline(cx0 + 2, cx1 - 2, ry1 - 1, pal.c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w02-pwr-hub.png — 32x48 (2x3, Class A)
# Weatherproof street telecom hub open slightly to show glowing cyan fiber patches
# ---------------------------------------------------------------------------
def draw_pwr_hub(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, pal)
    out = pal.c("kuro", 0)

    # Raised street concrete & dark-steel plinth (x=3..28, y=38..46)
    cv.bevel_box(
        3, 38, 28, 46,
        out=out,
        top_fill=pal.c("concrete", 3),
        top_hi=pal.c("concrete", 4),
        front_fill=pal.c("pavement", 1),
        front_hi=pal.c("pavement", 2),
        front_sh=pal.c("pavement", 0),
        top_h=3,
        chamfer=True,
    )
    # Underground fiber conduit pipes & hazard corner bolts
    cv.rect(7, 41, 10, 45, pal.c("steel", 2), outline=out)
    cv.vline(8, 42, 44, pal.c("steel", 4))
    cv.rect(12, 42, 14, 45, pal.c("orange", 3), outline=out)
    cv.set(5, 40, pal.c("yellow", 4))
    cv.set(26, 40, pal.c("yellow", 4))

    # Optical uplink micro-antenna & status beacon on top-left of roof (y=1..5)
    cv.vline(8, 1, 5, out)
    cv.vline(7, 2, 5, pal.c("steel", 5))
    cv.set(7, 1, pal.c("glass", 6))
    cv.set(8, 1, pal.c("teal", 4))

    # Overhanging weatherproof 3/4 sloped rain-hood roof (x=3..27, y=4..13)
    cv.bevel_box(
        3, 4, 27, 13,
        out=out,
        top_fill=pal.c("kawara", 5),
        top_hi=pal.c("kawara", 7),
        front_fill=pal.c("kawara", 3),
        front_hi=pal.c("kawara", 5),
        front_sh=pal.c("kawara", 1),
        top_h=6,
        chamfer=True,
    )
    # Roof weather-seal ribs & solar trickle panel
    cv.rect(11, 6, 23, 8, pal.c("navy", 1), outline=pal.c("kawara", 2))
    cv.hline(12, 22, 7, pal.c("blue", 3))
    # Carrier status LEDs under roof drip lip
    cv.hline(6, 10, 11, pal.c("glass", 5))
    cv.set(23, 11, pal.c("pink", 4))
    cv.set(24, 11, pal.c("yellow", 4))

    # Main weatherproof cabinet chassis (x=4..25, y=13..39)
    cv.rect(4, 13, 25, 39, pal.c("kawara", 3), outline=out)
    cv.vline(5, 14, 38, pal.c("kawara", 5))
    cv.hline(5, 24, 38, pal.c("kawara", 1))

    # Left fixed armored panel (x=5..13, y=14..37)
    cv.rect(6, 15, 12, 36, pal.c("kawara", 2), outline=pal.c("kawara", 1))
    cv.vline(7, 16, 35, pal.c("kawara", 4))
    # Louver vents on left panel
    for ly in range(18, 27, 2):
        cv.hline(8, 11, ly, pal.c("kuro", 0))
        cv.hline(8, 11, ly + 1, pal.c("kawara", 4))
    # Cyber telecom logo / high-speed optical badge on lower left door
    cv.rect(8, 30, 11, 33, pal.c("yellow", 3))
    cv.set(9, 31, pal.c("kuro", 0))
    cv.set(10, 32, pal.c("yellow", 5))

    # Interior dark patch-bay cavity revealed because right door is swung slightly ajar! (x=13..20, y=14..37)
    cv.rect(13, 14, 20, 37, pal.c("navy", 0), outline=out)
    # Glowing fiber-optic patch panels & draped luminous cyan/teal/magenta fiber jumpers!
    for py in (16, 20, 24, 28):
        # Rack unit bezel
        cv.hline(14, 19, py, pal.c("kuro", 3))
        # Tiny laser transceiver ports (cyan, white-cyan, teal, magenta)
        cv.set(14, py + 1, pal.c("glass", 6))
        cv.set(15, py + 1, pal.c("white", 6))
        cv.set(16, py + 1, pal.c("teal", 4))
        cv.set(17, py + 1, pal.c("glass", 5))
        cv.set(18, py + 1, pal.c("pink", 4) if py == 20 else pal.c("teal", 5))
    # Curved glowing cyan fiber-optic patch cords cascading inside cavity
    cv.line(15, 18, 17, 23, pal.c("glass", 5))
    cv.line(17, 23, 15, 27, pal.c("glass", 6))
    cv.line(15, 27, 18, 34, pal.c("teal", 4))
    cv.line(18, 18, 16, 32, pal.c("glass", 4))
    cv.set(16, 35, pal.c("yellow", 4))
    cv.set(18, 35, pal.c("glass", 6))

    # Right cabinet door swung slightly open toward viewer-right in 3/4 perspective (x=19..29, y=13..40)
    # Visible dark rubber gasket / inner door edge at x=19..20
    cv.rect(19, 14, 20, 39, pal.c("kuro", 1), outline=out)
    cv.vline(20, 15, 38, pal.c("glass", 4))  # cyan interior light catching inner door bevel!
    # Outer face of ajar door shifted 1px lower/forward on right for crisp 3/4 swing angle
    cv.rect(21, 14, 29, 40, pal.c("kawara", 3), outline=out)
    cv.hline(22, 28, 14, pal.c("kawara", 6))  # top edge of ajar door
    cv.vline(22, 15, 39, pal.c("kawara", 5))
    cv.vline(28, 15, 39, pal.c("kawara", 1))
    # Vertical swing-handle latch & keylock on ajar door
    cv.rect(22, 23, 23, 29, pal.c("steel", 5), outline=out)
    cv.set(22, 25, pal.c("yellow", 4))
    # Weather louver slots on right door
    for ly in (18, 20, 32, 34):
        cv.hline(24, 27, ly, pal.c("kawara", 1))
        cv.hline(24, 27, ly + 1, pal.c("kawara", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w02-pwr-ctrl.png — 48x32 (3x2, Class A)
# Rugged yellow-trimmed control console with glowing analog-digital load gauges
# ---------------------------------------------------------------------------
def draw_pwr_ctrl(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    out = pal.c("kuro", 0)

    # Heavy steel console pedestal base (x=4..43, y=18..30)
    cv.rect(4, 18, 43, 30, pal.c("kuro", 2), outline=out)
    cv.hline(5, 42, 19, pal.c("kuro", 4))
    # Recessed dark toe-kick at bottom (y=28..30)
    cv.rect(6, 28, 41, 30, pal.c("kuro", 1), outline=out)
    # Rugged yellow-trimmed vertical armor bumpers on left & right flanks (x=3..6 & x=41..44)
    for bx0, bx1, is_left in ((3, 6, True), (41, 44, False)):
        cv.rect(bx0, 5, bx1, 29, pal.c("yellow", 3 if is_left else 2), outline=out)
        cv.vline(bx0 + 1, 6, 28, pal.c("yellow", 5 if is_left else 4))
        cv.vline(bx1 - 1, 6, 28, pal.c("yellow", 1))
        # Black/dark-slate industrial bumper stripes near bottom
        cv.hline(bx0 + 1, bx1 - 1, 22, pal.c("kuro", 1))
        cv.hline(bx0 + 1, bx1 - 1, 25, pal.c("kuro", 1))

    # Front service access doors & ventilation grilles on pedestal (y=20..27)
    for px0, px1 in ((9, 22), (25, 38)):
        cv.rect(px0, 20, px1, 27, pal.c("kuro", 3), outline=pal.c("kuro", 1))
        cv.hline(px0 + 1, px1 - 1, 21, pal.c("steel", 4))
        for vy in (23, 25):
            cv.hline(px0 + 3, px1 - 3, vy, pal.c("kuro", 1))
        # Yellow latch tab
        cv.set(px0 + 1, 23, pal.c("yellow", 4))

    # Top rear flat hood of substation console (x=6..41, y=2..7)
    cv.rect(6, 2, 41, 7, pal.c("steel", 4), outline=out)
    cv.hline(7, 40, 3, pal.c("steel", 6))
    cv.hline(7, 40, 6, pal.c("yellow", 4))  # crisp yellow trim accent across hood brow!
    # Top-left amber/cyan status beacon turret (x=8..11, y=0..3)
    cv.rect(8, 0, 11, 3, pal.c("orange", 4), outline=out)
    cv.set(9, 1, pal.c("yellow", 5))
    cv.set(10, 1, pal.c("orange", 5))

    # Angled upper instrument gauge fascia (x=6..41, y=7..14)
    cv.rect(6, 7, 41, 14, pal.c("kuro", 1), outline=out)
    # Gauge 1 & Gauge 2: Glowing analog dial volt/amp gauges (x=8..14 & x=16..22, y=8..13)
    for gx0 in (8, 16):
        cv.rect(gx0, 8, gx0 + 6, 13, pal.c("cream", 5), outline=pal.c("steel", 2))
        cv.hline(gx0 + 1, gx0 + 5, 9, pal.c("white", 6))
        # Green normal arc + red overload zone
        cv.set(gx0 + 1, 10, pal.c("green", 4))
        cv.set(gx0 + 5, 9, pal.c("red", 4))
        cv.set(gx0 + 5, 10, pal.c("red", 3))
        # Dark needle pointing up-right
        cv.set(gx0 + 3, 12, pal.c("kuro", 0))
        cv.set(gx0 + 4, 11, pal.c("kuro", 0))
        cv.set(gx0 + 4, 10, pal.c("red", 2) if gx0 == 16 else pal.c("kuro", 0))

    # Gauge 3: Wide digital cyan/green load waveform & bargraph display (x=24..39, y=8..13)
    cv.rect(24, 8, 39, 13, pal.c("navy", 0), outline=pal.c("steel", 2))
    # Glowing cyan sine/load trace
    wave_y = [11, 10, 9, 10, 11, 12, 11, 9, 9, 10, 11, 10, 9, 10]
    for idx, wy in enumerate(wave_y):
        cv.set(25 + idx, wy, pal.c("glass", 6) if wy <= 10 else pal.c("teal", 4))
    cv.set(32, 9, pal.c("white", 6))

    # Projecting 3/4 horizontal operator control deck / keyboard shelf (x=5..42, y=14..19)
    cv.rect(5, 14, 42, 19, pal.c("steel", 3), outline=out)
    cv.hline(6, 41, 15, pal.c("steel", 5))
    cv.hline(6, 41, 18, pal.c("yellow", 3))  # yellow front bumper lip on desk!
    # Illuminated breaker switches, rotary voltage dial, & red E-stop mushroom button
    for sx, col in ((8, pal.c("green", 4)), (11, pal.c("green", 5)), (14, pal.c("glass", 5)), (17, pal.c("yellow", 4))):
        cv.set(sx, 16, col)
        cv.set(sx, 17, pal.c("kuro", 1))
    # Keypad matrix (x=21..30, y=16..17)
    cv.rect(21, 16, 30, 17, pal.c("kuro", 2))
    for kx in range(22, 30, 2):
        cv.set(kx, 16, pal.c("glass", 4))
    # Rotary dial + Emergency Stop button on yellow ring (x=33..39)
    cv.rect(33, 16, 34, 17, pal.c("steel", 6))
    cv.rect(37, 15, 40, 17, pal.c("yellow", 4))
    cv.rect(38, 15, 39, 16, pal.c("red", 4))
    cv.set(38, 15, pal.c("red", 5))

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w02-pwr-cool.png — 48x48 (3x3, Class A)
# Vertical industrial heat-exchanger unit with spinning twin ventilation fans
# ---------------------------------------------------------------------------
def draw_pwr_cool(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    out = pal.c("kuro", 0)

    # Heavy steel mounting skid & vibration damper pads (x=4..43, y=41..46)
    cv.bevel_box(
        4, 41, 43, 46,
        out=out,
        top_fill=pal.c("steel", 3),
        top_hi=pal.c("steel", 4),
        front_fill=pal.c("kuro", 2),
        front_hi=pal.c("kuro", 3),
        front_sh=pal.c("kuro", 1),
        top_h=2,
        chamfer=True,
    )
    cv.hazard_band(6, 44, 14, 45, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)
    cv.hazard_band(33, 44, 41, 45, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)

    # External insulated copper/orange coolant supply & return pipes on left flank (x=3..8, y=14..42)
    cv.rect(3, 15, 6, 41, pal.c("orange", 3), outline=out)
    cv.vline(4, 16, 40, pal.c("orange", 5))
    # Pipe flange collars + red shutoff handwheel valve
    for fy in (19, 29, 37):
        cv.hline(3, 6, fy, pal.c("steel", 4))
    cv.rect(2, 23, 5, 26, pal.c("red", 3), outline=out)
    cv.set(3, 24, pal.c("red", 5))

    # Main vertical heat-exchanger tower body (x=7..42, y=3..42)
    # 3/4 Top header manifold deck (y=3..12)
    cv.bevel_box(
        7, 3, 42, 13,
        out=out,
        top_fill=pal.c("kawara", 4),
        top_hi=pal.c("kawara", 6),
        front_fill=pal.c("kawara", 2),
        front_hi=pal.c("kawara", 4),
        front_sh=pal.c("kawara", 1),
        top_h=7,
    )
    # Top coolant expansion header tubes & pressure filler cap
    cv.rect(11, 5, 32, 8, pal.c("steel", 2), outline=pal.c("kuro", 1))
    cv.hline(12, 31, 6, pal.c("steel", 5))
    cv.rect(35, 5, 38, 8, pal.c("yellow", 3), outline=out)
    cv.set(36, 6, pal.c("yellow", 5))
    # Cyan thermal load bar on upper header brow
    cv.hline(19, 36, 11, pal.c("glass", 5))
    cv.hline(19, 30, 11, pal.c("glass", 6))

    # Front elevation chassis (x=7..42, y=13..42)
    cv.rect(7, 13, 42, 42, pal.c("steel", 2), outline=out)
    cv.vline(8, 14, 41, pal.c("steel", 5))
    cv.vline(41, 14, 41, pal.c("kuro", 1))

    # Left vertical heat-exchanger radiator fin column + glowing cyan coolant sight-gauge (x=9..15, y=15..40)
    cv.rect(9, 15, 15, 40, pal.c("kuro", 1), outline=pal.c("steel", 1))
    for ry in range(16, 40, 2):
        cv.hline(10, 12, ry, pal.c("cha", 5))  # copper-bronze heat exchanger fins!
        cv.hline(10, 12, ry + 1, pal.c("kuro", 0))
    # Glowing vertical cyan coolant sight tube (x=13..14)
    cv.vline(13, 16, 39, pal.c("glass", 5))
    cv.vline(14, 16, 39, pal.c("teal", 3))
    cv.set(13, 20, pal.c("white", 6))
    cv.set(13, 31, pal.c("white", 6))

    # Twin stacked circular spinning ventilation fans on main front bay (cx=28, cy=20 & cy=34, r=6)
    for cy in (20, 34):
        cx = 28
        r_out = 6
        for dy in range(-r_out, r_out + 1):
            for dx in range(-r_out, r_out + 1):
                d2 = dx * dx + dy * dy
                px, py = cx + dx, cy + dy
                if d2 <= r_out * r_out + 2:
                    if d2 >= (r_out - 1) * (r_out - 1) + 2:
                        # Beveled steel shroud ring (top-left lit, bottom-right shaded)
                        rim_c = pal.c("steel", 5) if (dx + dy) < 0 else pal.c("kuro", 1)
                        cv.set(px, py, rim_c)
                    else:
                        # Dark fan duct well
                        cv.set(px, py, pal.c("kuro", 0))

        # Spinning swept rotor blades + motion blur glint inside fan duct
        blade_pts = [
            # 4 curved swept blades + motion sheen arcs
            (-4, -2, pal.c("steel", 4)), (-3, -2, pal.c("steel", 5)), (-2, -1, pal.c("steel", 4)),
            (-3, -3, pal.c("glass", 4)), (-2, -4, pal.c("steel", 3)),
            (2, -4, pal.c("steel", 5)), (2, -3, pal.c("steel", 4)), (1, -2, pal.c("steel", 4)),
            (3, -3, pal.c("white", 5)),
            (4, 2, pal.c("steel", 3)), (3, 2, pal.c("steel", 4)), (2, 1, pal.c("steel", 3)),
            (3, 3, pal.c("glass", 3)), (2, 4, pal.c("steel", 2)),
            (-2, 4, pal.c("steel", 3)), (-2, 3, pal.c("steel", 4)), (-1, 2, pal.c("steel", 3)),
            (-3, 3, pal.c("steel", 2)),
        ]
        for bdx, bdy, bc in blade_pts:
            cv.set(cx + bdx, cy + bdy, bc)

        # Protective crosshair wire-guard mesh across fan opening
        for g in range(-5, 6):
            if g % 2 == 0:
                cv.set(cx + g, cy, pal.c("steel", 3))
                cv.set(cx, cy + g, pal.c("steel", 3))

        # Central spinning conical rotor hub
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, pal.c("steel", 4))
        cv.set(cx - 1, cy - 1, pal.c("white", 6))
        cv.set(cx, cy, pal.c("yellow", 4))

        # Yellow corner mounting clips around each fan shroud
        for sx, sy in ((-5, -5), (5, -5), (-5, 5), (5, 5)):
            cv.set(cx + sx, cy + sy, pal.c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w02-pwr-reel.png — 32x32 (2x2, Class A)
# Massive industrial spool wound tightly with thick orange armored power cable
# ---------------------------------------------------------------------------
def draw_pwr_reel(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 32, pal)
    out = pal.c("kuro", 0)

    # Heavy steel wheel-chock cradle blocks grounding the drum (x=3..28, y=26..30)
    cv.rect(3, 27, 27, 30, pal.c("kuro", 2), outline=out)
    cv.hline(4, 26, 28, pal.c("steel", 3))
    # Yellow chock wedges front-left & front-right
    cv.rect(4, 26, 8, 29, pal.c("yellow", 3), outline=out)
    cv.hline(5, 7, 27, pal.c("yellow", 5))
    cv.rect(22, 26, 26, 29, pal.c("yellow", 2), outline=out)
    cv.hline(23, 25, 27, pal.c("yellow", 4))

    # 3/4 Horizontal-axis massive cable drum:
    # Right (far) circular wood-and-steel flange rim (cx=24, cy=15, rx=4, ry=12)
    for y in range(2, 29):
        dy = (y - 15.0) / 12.2
        if abs(dy) <= 1.0:
            hw = int(round(4.2 * math.sqrt(max(0.0, 1.0 - dy * dy))))
            x0, x1 = 24 - hw, 25 + hw
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or abs(dy) > 0.90:
                    cv.set(x, y, out)
                elif x == x1 - 1 or abs(dy) > 0.78:
                    cv.set(x, y, pal.c("steel", 3) if y < 14 else pal.c("steel", 1))
                else:
                    cv.set(x, y, pal.c("cedar", 3) if y < 15 else pal.c("wood", 2))

    # Wide central barrel wound tightly with 6 fat coils of thick orange armored HV power cable (x=9..24)
    for coil_idx, cx in enumerate(range(10, 25, 2)):
        for y in range(4, 27):
            dy = (y - 15.0) / 10.5
            if abs(dy) <= 1.0:
                # 3D cylindrical curvature x-shift for crisp 3/4 wrap!
                curve_shift = int(round(1.6 * math.sqrt(max(0.0, 1.0 - dy * dy))))
                px = cx + curve_shift - 1
                if abs(dy) > 0.91:
                    cv.set(px, y, out)
                    cv.set(px + 1, y, out)
                else:
                    # Top-left directional cylindrical shading across the thick orange cable wraps
                    if dy < -0.55:
                        c_main, c_groove = pal.c("orange", 5), pal.c("orange", 3)
                    elif dy < -0.15:
                        c_main, c_groove = pal.c("orange", 4), pal.c("orange", 2)
                    elif dy < 0.35:
                        c_main, c_groove = pal.c("orange", 3), pal.c("orange", 1)
                    elif dy < 0.72:
                        c_main, c_groove = pal.c("orange", 2), pal.c("orange", 0)
                    else:
                        c_main, c_groove = pal.c("orange", 1), pal.c("ink", 0)
                    cv.set(px, y, c_main)
                    # Deep inter-cable coil groove + subtle armored helical stripe
                    if (y + coil_idx) % 4 == 0 and -0.4 <= dy <= 0.4:
                        cv.set(px + 1, y, pal.c("kuro", 1))
                    else:
                        cv.set(px + 1, y, c_groove)

    # Left (near) reinforced wood-and-steel circular flange face in 3/4 ellipse (cx=8, cy=15, rx=5, ry=12)
    for y in range(2, 29):
        dy = (y - 15.0) / 12.2
        if abs(dy) <= 1.0:
            hw = int(round(5.2 * math.sqrt(max(0.0, 1.0 - dy * dy))))
            x0, x1 = 8 - hw, 8 + hw + 1
            for x in range(x0, x1 + 1):
                dx_n = (x - 8.3) / 5.3
                r2 = dx_n * dx_n + dy * dy
                if x in (x0, x1) or r2 >= 0.92:
                    cv.set(x, y, out)
                elif r2 >= 0.72:
                    # Heavy rolled steel outer tire rim around wood flange
                    cv.set(x, y, pal.c("steel", 5) if (dx_n + dy) < -0.2 else pal.c("steel", 2))
                else:
                    # Heavy timber drum planks with vertical plank seams & top-left lighting
                    plank_sh = (x % 3 == 0)
                    if plank_sh:
                        cv.set(x, y, pal.c("wood", 2))
                    elif (dx_n + dy) < -0.15:
                        cv.set(x, y, pal.c("cedar", 5))
                    elif (dx_n + dy) < 0.35:
                        cv.set(x, y, pal.c("cedar", 3))
                    else:
                        cv.set(x, y, pal.c("wood", 3))

    # Central heavy steel axle plate & 4 tie-rod bolts on the left flange face (cx=8, cy=15)
    cv.rect(6, 13, 10, 17, pal.c("steel", 3), outline=out)
    cv.set(7, 14, pal.c("steel", 5))
    cv.rect(7, 14, 9, 16, pal.c("kuro", 1))
    cv.set(7, 14, pal.c("steel", 4))
    for bx, by in ((6, 9), (10, 9), (6, 21), (10, 21)):
        cv.set(bx, by, pal.c("steel", 5))
        cv.set(bx, by + 1, pal.c("kuro", 1))

    # Loose heavy orange HV cable tail snaking forward onto floor with armored brass/cyan coupler plug!
    tail = [(16, 25), (17, 27), (19, 28), (22, 29), (25, 29), (27, 28)]
    for tx, ty in tail:
        cv.rect(tx - 1, ty - 1, tx + 1, ty + 1, out)
    for tx, ty in tail:
        cv.set(tx, ty, pal.c("orange", 4))
        cv.set(tx, ty - 1, pal.c("orange", 5))
    # Heavy industrial HV plug connector at cable tip (x=27..30, y=26..29)
    cv.rect(27, 26, 30, 29, pal.c("steel", 4), outline=out)
    cv.set(28, 27, pal.c("glass", 6))  # glowing smart-coupler pin
    cv.set(29, 27, pal.c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w02-pwr-sign.png — 16x32 (1x2, Class A)
# Yellow steel warning stanchion with glowing lightning-bolt high-voltage icon
# ---------------------------------------------------------------------------
def draw_pwr_sign(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(16, 32, pal)
    out = pal.c("kuro", 0)

    # Heavy weighted 3/4 steel & concrete stanchion base (x=2..13, y=24..30)
    cv.bevel_box(
        2, 24, 13, 30,
        out=out,
        top_fill=pal.c("steel", 3),
        top_hi=pal.c("steel", 5),
        front_fill=pal.c("kuro", 2),
        front_hi=pal.c("steel", 3),
        front_sh=pal.c("kuro", 1),
        top_h=3,
        chamfer=True,
    )
    # Yellow/dark hazard toe stripes on stanchion base front
    cv.hazard_band(4, 28, 11, 29, pal.c("yellow", 3), pal.c("yellow", 4), pal.c("kuro", 1), period=4)

    # Sturdy vertical steel stanchion post (x=6..9, y=18..25)
    cv.rect(6, 18, 9, 25, pal.c("steel", 2), outline=out)
    cv.vline(7, 19, 24, pal.c("yellow", 4))
    cv.vline(8, 19, 24, pal.c("kuro", 2))

    # Top glowing amber/red warning strobe beacon (x=6..9, y=0..2)
    cv.rect(6, 0, 9, 2, out)
    cv.set(7, 1, pal.c("yellow", 5))
    cv.set(8, 1, pal.c("red", 4))

    # 3/4 High-voltage neon signboard housing (x=1..14, y=2..18)
    cv.bevel_box(
        1, 2, 14, 18,
        out=out,
        top_fill=pal.c("yellow", 4),
        top_hi=pal.c("yellow", 5),
        front_fill=pal.c("yellow", 3),
        front_hi=pal.c("yellow", 4),
        front_sh=pal.c("yellow", 1),
        top_h=2,
        chamfer=True,
    )

    # High-contrast dark neon display cavity inside yellow steel frame (x=3..12, y=5..16)
    cv.rect(3, 5, 12, 16, pal.c("navy", 0), outline=pal.c("kuro", 1))
    # Subtle cyan/amber neon inner border glow corners
    cv.set(4, 6, pal.c("glass", 4))
    cv.set(11, 6, pal.c("glass", 4))
    cv.hline(4, 11, 15, pal.c("orange", 2))

    # Crisp jagged glowing high-voltage lightning-bolt icon (y=6..15)
    glow_pts = [
        (8, 6), (7, 7), (6, 8), (5, 9), (5, 10),
        (10, 10), (9, 11), (8, 12), (7, 13), (6, 14),
    ]
    for gx, gy in glow_pts:
        cv.set(gx, gy, pal.c("orange", 4))
    bolt_pts = [
        (9, 6), (8, 7), (7, 8), (6, 9),
        (7, 10), (8, 10), (9, 10),
        (8, 11), (7, 12), (6, 13), (7, 14),
    ]
    for bx, by in bolt_pts:
        cv.set(bx, by, pal.c("yellow", 5))
    # Hot white-hot plasma core pixels along bolt spine
    for wx, wy in ((8, 7), (7, 9), (8, 10), (7, 12)):
        cv.set(wx, wy, pal.c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w02-pwr-cage.png — 48x16 (3x1, Class A)
# Heavy tubular safety-yellow steel bumper rail bolted to concrete anchors
# ---------------------------------------------------------------------------
def draw_pwr_cage(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 16, pal)
    out = pal.c("kuro", 0)

    # Three heavy beveled concrete floor anchor blocks (left, center, right)
    anchors = [(2, 11), (19, 28), (36, 45)]
    for ax0, ax1 in anchors:
        cv.bevel_box(
            ax0, 10, ax1, 15,
            out=out,
            top_fill=pal.c("concrete", 3),
            top_hi=pal.c("concrete", 5),
            front_fill=pal.c("concrete", 1),
            front_hi=pal.c("concrete", 2),
            front_sh=pal.c("concrete", 0),
            top_h=2,
        )
        # Bolted steel base flange plate on top of concrete anchor
        mid = (ax0 + ax1) // 2
        cv.rect(mid - 3, 10, mid + 3, 12, pal.c("kuro", 2), outline=out)
        cv.set(mid - 2, 11, pal.c("steel", 5))
        cv.set(mid + 2, 11, pal.c("steel", 5))

    # Lower secondary knee-height tubular steel bumper rail (x=4..43, y=7..9)
    cv.hline(4, 43, 7, out)
    cv.hline(4, 43, 8, pal.c("yellow", 3))
    cv.hline(4, 43, 9, out)
    # Dark hazard tick bands on lower rail
    for hx in (13, 14, 32, 33):
        cv.set(hx, 8, pal.c("kuro", 1))

    # Three vertical heavy tubular steel posts rising from concrete anchors
    for px0 in (5, 22, 39):
        cv.rect(px0, 2, px0 + 3, 11, pal.c("yellow", 3), outline=out)
        cv.vline(px0 + 1, 3, 10, pal.c("yellow", 5))
        cv.vline(px0 + 2, 3, 10, pal.c("yellow", 2))

    # Upper thick main tubular safety-yellow bumper rail (x=1..46, y=1..6)
    cv.rect(1, 1, 46, 6, pal.c("yellow", 3), outline=out)
    # Rounded end-caps
    for cy in (1, 6):
        cv.set(1, cy, None)
        cv.set(46, cy, None)
    cv.set(2, 2, out)
    cv.set(45, 2, out)
    cv.set(2, 5, out)
    cv.set(45, 5, out)

    # Crisp cylindrical 3/4 top highlight + underside shadow along main tubular rail
    cv.hline(3, 44, 2, pal.c("yellow", 5))
    cv.hline(3, 44, 3, pal.c("yellow", 4))
    cv.hline(3, 44, 4, pal.c("yellow", 3))
    cv.hline(3, 44, 5, pal.c("yellow", 1))

    # Diagonal dark-slate high-visibility hazard bands along the main rail spans
    for span_x0, span_x1 in ((10, 18), (29, 37)):
        for y in range(2, 6):
            for x in range(span_x0, span_x1 + 1):
                if ((x + y) % 4) >= 2:
                    cv.set(x, y, pal.c("kuro", 2) if y == 2 else pal.c("kuro", 1))

    # Bolted collar clamps + tiny cyan reflector pips at the 3 post joints
    for jx in (5, 22, 39):
        cv.rect(jx, 1, jx + 3, 6, pal.c("kuro", 3), outline=out)
        cv.vline(jx + 1, 2, 5, pal.c("steel", 5))
        cv.set(jx + 2, 3, pal.c("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w02-pwr-grd.png — 48x32 (3x2, Class C, decal=true)
# Walkable concrete floor decal with bold yellow-and-black HV hazard stripes
# ---------------------------------------------------------------------------
def draw_pwr_grd(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    edge = pal.c("asphalt", 0)

    # Flat walkable floor decal slab (x=1..46, y=1..30) with chamfered corners (0px vertical extrusion)
    cv.rect(1, 1, 46, 30, pal.c("pavement", 2), outline=edge)
    for cx, cy in ((1, 1), (46, 1), (1, 30), (46, 30)):
        cv.set(cx, cy, None)
    cv.set(2, 2, edge)
    cv.set(45, 2, edge)
    cv.set(2, 29, edge)
    cv.set(45, 29, edge)

    # Bold 45-degree yellow-and-dark-slate hazard stripe perimeter border (width 4px: x=2..45, y=2..29)
    for y in range(2, 30):
        for x in range(2, 46):
            if (x <= 5 or x >= 42 or y <= 5 or y >= 26) and cv.get(x, y)[3] == 255 and cv.get(x, y) != edge:
                phase = (x + y) % 6
                if phase < 3:
                    # Walkable muted-bold safety yellow
                    cv.set(x, y, pal.c("yellow", 3) if phase == 1 else pal.c("yellow", 2))
                else:
                    cv.set(x, y, pal.c("asphalt", 1) if phase == 4 else pal.c("asphalt", 0))

    # Inner recessed substation concrete floor pad (x=6..41, y=6..25)
    cv.rect(6, 6, 41, 25, pal.c("asphalt", 2), outline=pal.c("asphalt", 0))
    # Subtle expansion joint grid lines & calm concrete aggregate speckles
    cv.vline(16, 7, 24, pal.c("asphalt", 1))
    cv.vline(31, 7, 24, pal.c("asphalt", 1))
    cv.hline(7, 40, 15, pal.c("asphalt", 1))
    speckles = [
        (9, 9, 3), (12, 12, 1), (10, 20, 3), (14, 22, 1),
        (34, 9, 3), (38, 12, 1), (35, 21, 3), (39, 19, 1),
        (20, 8, 3), (28, 23, 3),
    ]
    for sx, sy, s_idx in speckles:
        cv.set(sx, sy, pal.c("asphalt", s_idx))

    # Corner floor grommet bolts inside pad
    for gx, gy in ((8, 8), (39, 8), (8, 23), (39, 23)):
        cv.set(gx, gy, pal.c("steel", 3))
        cv.set(gx + 1, gy, pal.c("asphalt", 0))

    # Central stenciled yellow High-Voltage diamond/frame & lightning bolt floor emblem (x=18..29, y=8..23)
    cv.rect(19, 9, 28, 22, pal.c("asphalt", 1), outline=pal.c("yellow", 2))
    cv.set(19, 9, pal.c("asphalt", 2))
    cv.set(28, 9, pal.c("asphalt", 2))
    cv.set(19, 22, pal.c("asphalt", 2))
    cv.set(28, 22, pal.c("asphalt", 2))
    # Painted lightning bolt stencil in center
    bolt = [
        (25, 11), (24, 12), (23, 13), (22, 14),
        (22, 15), (23, 15), (24, 15), (25, 15),
        (24, 16), (23, 17), (22, 18), (23, 19), (22, 20),
    ]
    for bx, by in bolt:
        cv.set(bx, by, pal.c("yellow", 4))
    cv.set(24, 13, pal.c("yellow", 3))
    cv.set(23, 18, pal.c("yellow", 3))

    # Left & right painted stencil caution bars ("HV-ZONE" micro-bars)
    for y_bar in (12, 14, 17, 19):
        cv.hline(10, 13, y_bar, pal.c("yellow", 2))
        cv.hline(34, 37, y_bar, pal.c("yellow", 2))

    return cv


ITEMS: list[tuple[str, int, int, str, Callable[[Palette], PixelCanvas]]] = [
    ("cp-w02-pwr-chg.png", 48, 48, "Class A", draw_pwr_chg),
    ("cp-w02-pwr-xfrm.png", 48, 48, "Class A", draw_pwr_xfrm),
    ("cp-w02-pwr-batt.png", 48, 48, "Class A", draw_pwr_batt),
    ("cp-w02-pwr-hub.png", 32, 48, "Class A", draw_pwr_hub),
    ("cp-w02-pwr-ctrl.png", 48, 32, "Class A", draw_pwr_ctrl),
    ("cp-w02-pwr-cool.png", 48, 48, "Class A", draw_pwr_cool),
    ("cp-w02-pwr-reel.png", 32, 32, "Class A", draw_pwr_reel),
    ("cp-w02-pwr-sign.png", 16, 32, "Class A", draw_pwr_sign),
    ("cp-w02-pwr-cage.png", 48, 16, "Class A", draw_pwr_cage),
    ("cp-w02-pwr-grd.png", 48, 32, "Class C decal", draw_pwr_grd),
]


def build_preview_4x(saved_paths: list[tuple[Path, str]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (sp, cls_label) in enumerate(saved_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(36, 36, 54, 255),
            outline=(72, 78, 104, 255),
        )
        st_x0, st_y0, st_x1, st_y1 = x0 + 12, y0 + 28, x0 + cell_w - 13, y0 + cell_h - 13
        tile = 12
        for ty in range(st_y0, st_y1, tile):
            for tx in range(st_x0, st_x1, tile):
                even = ((tx - st_x0) // tile + (ty - st_y0) // tile) % 2 == 0
                fill_c = (44, 46, 66, 255) if even else (38, 40, 58, 255)
                draw.rectangle([tx, ty, min(tx + tile - 1, st_x1), min(ty + tile - 1, st_y1)], fill=fill_c)
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], outline=(62, 68, 92, 255))

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        header = f"{idx + 1}. {sp.stem} ({w}x{h}, {cls_label})"
        draw.text((x0 + 12, y0 + 11), header[:40], fill=(228, 234, 246, 255))

        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px4 = st_x0 + ((st_x1 - st_x0) - im4.width) // 2
        py4 = st_y0 + ((st_y1 - st_y0) - im4.height) // 2
        sheet.alpha_composite(im4, (px4, py4))

        in_w, in_h = w + 10, h + 16
        ix0 = st_x1 - in_w - 4
        iy0 = st_y0 + 4
        draw.rectangle(
            [ix0, iy0, ix0 + in_w, iy0 + in_h],
            fill=(26, 28, 42, 255),
            outline=(92, 138, 168, 255),
        )
        draw.text((ix0 + 3, iy0 + 1), "1x", fill=(164, 220, 192, 255))
        sheet.alpha_composite(im, (ix0 + 5, iy0 + 12))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    pal = Palette(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[Path, str]] = []
    for fname, exp_w, exp_h, cls_label, builder in ITEMS:
        cv = builder(pal)
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / fname
        cv.save(out_p)
        saved.append((out_p, cls_label))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(saved, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
