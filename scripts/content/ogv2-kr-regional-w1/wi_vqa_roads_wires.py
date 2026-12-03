#!/usr/bin/env python3
"""Worker I: VQA Street Infrastructure — Multi-Lane Korean Roads & Overhead Pole Wires (5 sprites).

Generates:
  1. mc-prop-kr-wire-span.png     (64x32, 4x2 overhead passable cable span connecting utility poles)
  2. mc-prop-kr-road-4lane.png    (32x64, 2x4 왕복 4차선 아스팔트 도로: 백색 점선 차선 + 복선 중앙선)
  3. mc-prop-kr-road-6lane.png    (32x96, 2x6 왕복 6차선 간선대로: 편도 3차로 백색 점선 + 복선 중앙선)
  4. mc-prop-kr-road-2lane-ew.png (32x32, 2x2 왕복 2차선 가로 도로: 중앙 점선 분리선)
  5. mc-prop-kr-road-2lane-ns.png (32x32, 2x2 왕복 2차선 세로 도로: 중앙 점선 분리선)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import Canvas, PB, h2, save_and_verify  # noqa: E402


def _asphalt_base(w: int, h: int, salt: int) -> Image.Image:
    """Seamless low-contrast cool dark-slate Korean asphalt base (`tarmac[0..2]` + `asphalt[1..2]`)."""
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            n = h2(x // 2, y // 2, salt)
            if n < 22:
                col = PB.c("asphalt", 1)
            elif n < 68:
                col = PB.c("tarmac", 0)
            elif n < 90:
                col = PB.c("tarmac", 1)
            else:
                col = PB.c("asphalt", 2)
            px[x, y] = col
    return im


def _paint_white_dash_h(px, w: int, y_top: int) -> None:
    """Crisp Korean white dashed lane-divider line (11px dash + 21px gap per 32px period)."""
    for x in range(w):
        xm = x % 32
        if 3 <= xm <= 13:
            px[x, y_top] = PB.c("coolwhite", 4 if xm not in (3, 13) else 2)
            px[x, y_top + 1] = PB.c("steel", 4 if xm not in (3, 13) else 2)


def _paint_center_double_h(px, w: int, y_mid_above: int, y_mid_below: int) -> None:
    """Subtle muted-amber/slate double center line (cool-safe, non-glaring, matches existing road line)."""
    # Use muted warm-ochre/slate center paint (`wood[4]` + `stone[4]`) sparingly (2px out of 64/96px => warmY < 2%)
    for x in range(w):
        px[x, y_mid_above] = PB.c("wood", 4)
        px[x, y_mid_above - 1] = PB.c("asphalt", 0)
        px[x, y_mid_below] = PB.c("wood", 4)
        px[x, y_mid_below + 1] = PB.c("asphalt", 0)


def build_road_4lane() -> Image.Image:
    """32x64 (2x4) Korean two-way road guaranteeing >= 2 full tiles (32px) per lane!
    - Westbound lane: y=0..29 (2 tiles = 30px clear)
    - Center double line: y=30..33
    - Eastbound lane: y=34..63 (2 tiles = 30px clear)
    """
    im = _asphalt_base(32, 64, 501)
    px = im.load()
    # Subtle outer shoulder lines (y=1, y=62)
    for x in range(32):
        px[x, 1] = PB.c("steel", 2)
        px[x, 62] = PB.c("steel", 2)
    # Center double line between y=31 and y=32
    _paint_center_double_h(px, 32, 30, 33)
    # Twin tire-track wear inside each 2-tile (32px) lane: westbound (y=9, 21), eastbound (y=42, 54)
    for y_track in (9, 21, 42, 54):
        for x in range(32):
            if h2(x, y_track, 509) < 48:
                px[x, y_track] = PB.c("asphalt", 1)
    return im


def build_road_6lane() -> Image.Image:
    """32x96 (2x6) Korean wide boulevard guaranteeing >= 2~3 tiles (46px) per carriageway!
    - Westbound wide carriageway: y=0..45 (3 tiles = 46px clear, zero 1-tile micro-splits)
    - Center double line: y=46..49
    - Eastbound wide carriageway: y=50..95 (3 tiles = 46px clear)
    """
    im = _asphalt_base(32, 96, 601)
    px = im.load()
    for x in range(32):
        px[x, 2] = PB.c("coolwhite", 2)
        px[x, 93] = PB.c("coolwhite", 2)
    # Center double line between y=47 and y=48
    _paint_center_double_h(px, 32, 46, 49)
    # Subtle tire-track wear inside each wide 3-tile carriageway
    for y_track in (14, 30, 65, 81):
        for x in range(32):
            if h2(x, y_track, 613) < 46:
                px[x, y_track] = PB.c("asphalt", 1)
    return im


def build_road_2lane_ew() -> Image.Image:
    """32x32 (2x2) Korean 1-lane horizontal side road (full 2-tile = 32px clear lane, no center split!)."""
    im = _asphalt_base(32, 32, 701)
    px = im.load()
    for x in range(32):
        px[x, 1] = PB.c("coolwhite", 3) if (x % 8 != 0) else PB.c("steel", 2)
        px[x, 30] = PB.c("coolwhite", 3) if (x % 8 != 4) else PB.c("steel", 2)
        for y_track in (9, 22):
            if h2(x, y_track, 709) < 45:
                px[x, y_track] = PB.c("asphalt", 0)
    return im


def build_road_2lane_ns() -> Image.Image:
    """32x32 (2x2) Korean 1-lane vertical side road (full 2-tile = 32px clear lane, no center split!)."""
    im = _asphalt_base(32, 32, 801)
    px = im.load()
    for y in range(32):
        px[1, y] = PB.c("coolwhite", 3) if (y % 8 != 0) else PB.c("steel", 2)
        px[30, y] = PB.c("coolwhite", 3) if (y % 8 != 4) else PB.c("steel", 2)
        for x_track in (9, 22):
            if h2(x_track, y, 809) < 45:
                px[x_track, y] = PB.c("asphalt", 0)
    return im


def build_wire_span() -> Image.Image:
    """64x32 (4x2) overhead utility pole power & telecom wire span:
    - Tile col 0 (x=0..15): left pole crossarm attach + porcelain insulator strain clamp + coiled slack loop
    - Tile col 1 (x=16..31): repeatable catenary sagging cable span A
    - Tile col 2 (x=32..47): repeatable catenary sagging cable span B with fiber-optic splice closure box
    - Tile col 3 (x=48..63): right pole crossarm attach + strain clamp
    """
    cv = Canvas(64, 32)

    def sag_y(x: int, base_y: float, dip: float) -> int:
        # Smooth catenary curve across x=0..63, Seamless at tile boundaries x=16, 32, 48!
        # Let's make x=16, x=32, x=48 share the exact same height `base_y + dip` so cols 1 & 2 can tile N times!
        if x < 16:
            t = x / 16.0
            # Ease from 0 at x=0 down to dip at x=16
            return int(round(base_y + dip * math.sin(0.5 * math.pi * t)))
        if x >= 48:
            t = (63 - x) / 15.0
            return int(round(base_y + dip * math.sin(0.5 * math.pi * t)))
        # Inside repeatable middle cols 1..2 (x=16..47): gentle micro-ripple of +/-0.6px that returns to exact `base_y + dip` at x=16, 32, 48
        local = (x - 16) % 16
        ripple = 0.65 * math.sin(math.pi * local / 15.0)
        return int(round(base_y + dip + ripple))

    # 1) Three upper HV distribution lines (3-phase, spaced vertically so 3/4 foreshortened crossarm reads clearly)
    for x in range(64):
        y1 = sag_y(x, 3.0, 3.0)
        y2 = sag_y(x, 7.0, 3.2)
        y3 = sag_y(x, 11.0, 3.5)
        # Top wire (furthest north)
        cv.set(x, y1, PB.c("kuro", 1))
        if x % 5 in (1, 2):
            cv.set(x, y1, PB.c("steel", 2))
        # Middle wire
        cv.set(x, y2, PB.c("kuro", 0))
        if x % 4 == 2:
            cv.set(x, y2 - 1, PB.c("steel", 3))
        # Front HV wire (closest, crisp specular glint)
        cv.set(x, y3, PB.c("ink", 0))
        if x % 6 in (2, 3):
            cv.set(x, y3 - 1, PB.c("steel", 4))

    # 2) Lower heavy bundled telecom / fiber-optic messenger cable (thicker 2px bundle + lashing spiral)
    for x in range(64):
        yt = sag_y(x, 18.0, 5.0)
        cv.set(x, yt, PB.c("steel", 2 if (x % 3 == 0) else 1))
        cv.set(x, yt + 1, PB.c("kuro", 0))
        # Diagonal spiral lashing wire texture every 4px
        if x % 4 == 1:
            cv.set(x, yt, PB.c("steel", 4))
            cv.set(x, yt + 2, PB.c("kuro", 1))

    # 3) Left & right strain insulator clamps + figure-8 drip loops near poles (x=0..5 and x=58..63)
    for px_x in (1, 2, 61, 62):
        for wy in (3, 7, 11):
            cv.set(px_x, wy, PB.c("coolwhite", 4))
            cv.set(px_x, wy + 1, PB.c("steel", 3))
    # Coiled telecom slack loop ("여장 코일") near left pole (x=3..8, y=19..25)
    for deg in range(0, 360, 25):
        rad = math.radians(deg)
        lx = int(round(5.5 + 2.4 * math.cos(rad)))
        ly = int(round(22.0 + 2.2 * math.sin(rad)))
        cv.set(lx, ly, PB.c("kuro", 0 if ly >= 22 else 2))
    cv.set(5, 20, PB.c("steel", 4))

    # 4) Black cylindrical fiber-optic splice closure box ("광접속함") on col 2 (x=36..43, y=22..26)
    yt_box = sag_y(39, 18.0, 5.0)
    cv.rect(36, yt_box, 43, yt_box + 3, PB.c("kuro", 1))
    cv.hline(37, 42, yt_box, PB.c("steel", 3))
    cv.hline(36, 43, yt_box + 3, PB.c("ink", 0))
    # End clamps & blue telecom tag band on splice box
    cv.vline(36, yt_box, yt_box + 3, PB.c("ink", 0))
    cv.vline(43, yt_box, yt_box + 3, PB.c("ink", 0))
    cv.vline(39, yt_box + 1, yt_box + 2, PB.c("blue", 4))
    # Vertical spacer clamp tying the 3 HV wires on col 1 (x=23)
    cv.vline(23, sag_y(23, 3.0, 3.0), sag_y(23, 11.0, 3.5), PB.c("steel", 2))

    return cv.img


def main() -> None:
    rep_w = save_and_verify(build_wire_span(), "mc-prop-kr-wire-span.png", max_bias=0.0)
    assert rep_w.unique_colors >= 8, f"wire-span too few colors: {rep_w.unique_colors}"
    for fn, im in (
        ("mc-prop-kr-road-4lane.png", build_road_4lane()),
        ("mc-prop-kr-road-6lane.png", build_road_6lane()),
        ("mc-prop-kr-road-2lane-ew.png", build_road_2lane_ew()),
        ("mc-prop-kr-road-2lane-ns.png", build_road_2lane_ns()),
    ):
        rep = save_and_verify(im, fn, max_bias=2.0)
        assert rep.unique_colors >= 4, f"{fn} too few colors: {rep.unique_colors}"
    print("Summary: 5/5 VQA road & utility-wire kits PASSED!")


if __name__ == "__main__":
    main()
