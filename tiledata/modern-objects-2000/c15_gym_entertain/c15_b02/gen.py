#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c15_b02 (복싱·무술도장·필라테스·요가·클라이밍 10종).

Blank-slate 1-Pass Carbon Medium (`gemini-4-carbon`, `medium`) pixel-art generator.
- 100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`)
- Binary alpha (`0` or `255`, `av=0`)
- Zero pure black (`#000000` = 0px)
- Form-Class A/B/C physical-depth 3/4 orthographic projection
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse_fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.02:
                    self.p(x, y, c)

    def ellipse_shaded_sphere(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: list[tuple[int, int, int, int]],
        idxs: tuple[int, int, int, int, int],
        rib: bool = False,
    ) -> None:
        """Shaded 3D sphere using 5 ramp indices (outline, deep, mid, lit, spec)."""
        i_out, i_sh, i_mid, i_lit, i_sp = idxs
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.8, (x1 - x0 + 1) / 2.0)
        ry = max(0.8, (y1 - y0 + 1) / 2.0)
        lx = cx - rx * 0.34
        ly = cy - ry * 0.36
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 > 1.03:
                    continue
                if d2 >= 0.80:
                    self.p(x, y, ramp[i_out] if (nx + ny > 0.1) else ramp[i_sh])
                    continue
                ld = math.hypot((x - lx) / rx, (y - ly) / ry)
                if ld < 0.28:
                    c = ramp[i_sp]
                elif ld < 0.62:
                    c = ramp[i_lit]
                elif ld < 1.05:
                    c = ramp[i_mid]
                else:
                    c = ramp[i_sh]
                if rib and int(round((y - y0) + 0.25 * (x - cx) ** 2 / max(1.0, rx))) % 3 == 0 and ld >= 0.30:
                    c = ramp[i_sh] if c == ramp[i_mid] else (ramp[i_mid] if c == ramp[i_lit] else c)
                self.p(x, y, c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque bottom-right grounding shadow (only over transparent pixels)."""
        c_core = R["asphalt"][0]
        c_soft = R["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y) == TRANSPARENT:
                    edge = (x == x0 or x == x1 or y == y0 or y == y1)
                    self.p(x, y, c_soft if edge else c_core)

    def wood_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: list[tuple[int, int, int, int]],
        base_i: int,
        horiz: bool = True,
        seed: int = 7,
    ) -> None:
        """Warm textured wood fill with subtle grain streaks."""
        lo = max(0, base_i - 1)
        hi = min(len(ramp) - 1, base_i + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                v = ((x * 13 + y * 29 + seed * 17) ^ (y * 7 if horiz else x * 11)) % 11
                if horiz:
                    row_mod = (y + seed) % 3
                    c = ramp[base_i]
                    if row_mod == 0 and v < 4:
                        c = ramp[hi]
                    elif row_mod == 2 and v < 3:
                        c = ramp[lo]
                else:
                    col_mod = (x + seed) % 3
                    c = ramp[base_i]
                    if col_mod == 0 and v < 4:
                        c = ramp[hi]
                    elif col_mod == 2 and v < 3:
                        c = ramp[lo]
                self.p(x, y, c)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path)


# ==============================================================================
# 1. mo2k-c15-boxing-ring-cor (4x3 = 64x48, Form-Class C)
# Classic red-corner boxing ring turnbuckle post and triple taut red/white/blue
# tension ropes atop canvas apron
# ==============================================================================
def gen_boxing_ring_cor() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    st, ku, rd, bl, nv, wh, cw, yl, og = (
        R["steel"], R["kuro"], R["red"], R["blue"], R["navy"],
        R["white"], R["coolwhite"], R["yellow"], R["orange"]
    )

    # Grounding drop shadow under ring stairs + elevated platform apron
    cv.ground_shadow(2, 43, 62, 46)
    cv.ground_shadow(13, 44, 63, 47)

    # --- Left 2-step steel ring access stairs (x=2..12, y=25..45) ---
    # Back tubular steel handrail
    cv.vline(3, 24, 38, st[1])
    cv.vline(4, 24, 38, st[4])
    cv.hline(4, 11, 24, st[4])
    cv.hline(4, 11, 25, st[2])
    cv.vline(11, 24, 32, st[2])
    # Upper step (y=31..36: 4px 3/4 tread + 2px riser)
    cv.rect(6, 31, 12, 34, st[3])
    for x in range(7, 12, 2):
        cv.p(x, 32, st[5])
        cv.p(x + 1 if x + 1 <= 11 else x, 33, st[4])
    cv.hline(6, 12, 34, st[5])  # front lip
    cv.rect(6, 35, 12, 36, ku[2])
    cv.box_outline(5, 31, 12, 36, ku[0])
    # Lower step (y=37..44: 4px 3/4 tread + front riser + rubber feet)
    cv.rect(2, 37, 11, 40, st[3])
    for x in range(3, 11, 2):
        cv.p(x, 38, st[5])
        cv.p(x, 39, st[4])
    cv.hline(2, 11, 40, st[5])  # front lip
    cv.rect(2, 41, 11, 43, ku[2])
    cv.box_outline(2, 37, 11, 43, ku[0])
    # Stair feet
    cv.rect(3, 44, 5, 45, ku[1])
    cv.rect(9, 44, 11, 45, ku[1])

    # --- Elevated Ring Canvas Top Deck (x=12..62, y=14..30, 17px deep 3/4 slab!) ---
    cv.rect(13, 15, 61, 29, cw[4])
    # Subtle canvas weave & top-left warmth
    for y in range(15, 30):
        for x in range(13, 62):
            if (x + y) % 5 == 0:
                cv.p(x, y, cw[5])
            elif (x * 3 + y * 7) % 13 == 0:
                cv.p(x, y, cw[3])
    # Red-corner inner painted mat triangle/zone + crisp blue & red fight lines
    for y in range(16, 26):
        span = max(0, 26 - y)
        cv.hline(17, min(30, 17 + span), y, rd[4] if (y % 2 == 0) else rd[3])
    # Crisp white corner line border around red corner mat zone
    cv.hline(17, 60, 17, wh[6])
    cv.hline(23, 60, 27, bl[3])
    cv.hline(23, 60, 26, wh[6])
    # Center ring star/circle logo hint entering on right side of mat (x=49..61, y=19..24)
    cv.ellipse_fill(50, 19, 60, 24, bl[4])
    cv.ellipse_fill(52, 20, 58, 23, wh[6])
    cv.rect(54, 21, 56, 22, rd[3])

    # Rope cast shadows on canvas mat (y=28..29)
    cv.hline(24, 61, 28, cw[2])
    cv.hline(18, 26, 29, cw[1])

    # Canvas deck borders + 1px taut white canvas front overhang lip (y=30)
    cv.hline(12, 62, 14, cw[1])
    cv.vline(12, 14, 30, ku[1])
    cv.vline(62, 14, 44, nv[0])
    cv.hline(13, 61, 30, wh[6])  # crisp front lip
    cv.hline(13, 61, 31, nv[0])  # under-lip eave shadow

    # --- Ring Apron Skirt & Corner Steel Under-Leg (x=12..62, y=32..44) ---
    for y in range(32, 44):
        for x in range(17, 62):
            pleat = (x - 17) % 7
            tone = nv[2] if pleat in (1, 2, 3) else (nv[3] if pleat == 0 else nv[1])
            if y >= 42:
                tone = nv[0] if tone == nv[1] else nv[1]
            cv.p(x, y, tone)
    # Championship crimson & gold apron trim stripes
    cv.hline(17, 61, 33, rd[3])
    cv.hline(17, 61, 34, yl[4])
    cv.hline(17, 61, 41, yl[3])
    cv.hline(12, 62, 44, ku[0])

    # Bold Championship Emblem / "PRO GYM" pixel graphic on apron (x=31..53, y=36..39)
    cv.rect(31, 35, 53, 40, nv[0])
    cv.box_outline(31, 35, 53, 40, yl[3])
    # Gold crown/belt motif in center (x=40..44) + white block letters flanking
    cv.rect(40, 36, 44, 39, yl[4])
    cv.p(42, 36, wh[6])
    cv.p(41, 38, rd[3])
    cv.p(43, 38, rd[3])
    for bx in (33, 36, 47, 50):
        cv.rect(bx, 37, bx + 1, 38, wh[5])

    # Heavy black steel corner support column under canvas corner (x=12..17, y=31..45)
    for y in range(31, 45):
        cv.p(12, y, ku[0])
        cv.p(13, y, ku[3])
        cv.p(14, y, ku[4])
        cv.p(15, y, ku[2])
        cv.p(16, y, ku[1])
        cv.p(17, y, ku[0])
    cv.rect(12, 44, 17, 45, st[2])
    cv.box_outline(12, 44, 17, 45, ku[0])

    # --- Heavy Red Corner Post (x=12..18, y=4..29) with proud 4px Elliptical Cap ---
    for y in range(6, 29):
        cv.p(12, y, rd[0])
        cv.p(13, y, rd[3])
        cv.p(14, y, rd[4])
        cv.p(15, y, rd[3])
        cv.p(16, y, rd[2])
        cv.p(17, y, rd[1])
        cv.p(18, y, ku[0])
    # Bolted base flange on canvas corner
    cv.ellipse_fill(11, 27, 19, 30, st[2])
    cv.ellipse_fill(12, 27, 18, 29, st[4])
    cv.hline(12, 18, 30, ku[0])
    # Proud 4px tall 3/4 elliptical chrome-and-red top cap on corner post
    cv.ellipse_fill(12, 4, 18, 7, ku[0])
    cv.ellipse_fill(13, 4, 17, 6, st[5])
    cv.hline(14, 16, 4, wh[6])

    # --- Tall Padded Red Corner Cushion Pad (x=17..23, y=7..27) ---
    for y in range(8, 27):
        cv.p(17, y, rd[0])
        cv.p(18, y, rd[3])
        cv.p(19, y, rd[5] if y % 6 != 0 else wh[5])
        cv.p(20, y, rd[4])
        cv.p(21, y, rd[3])
        cv.p(22, y, rd[2])
        cv.p(23, y, rd[0])
    # Elliptical top of corner cushion pad
    cv.hline(18, 22, 7, rd[0])
    cv.hline(18, 22, 8, og[4])
    cv.hline(18, 22, 27, rd[0])
    # White sponsor/strap bands across corner pad
    for sy in (11, 17, 23):
        cv.hline(18, 22, sy, wh[5])
        cv.p(19, sy, wh[6])

    # --- 3 Turnbuckles & Triple Taut Red / White / Blue Ropes (x=23..62) ---
    rope_specs = [
        (9, (rd[0], rd[2], rd[4], og[4]), rd[3]),     # Top: Red rope (y=9..11)
        (15, (cw[1], cw[3], wh[5], wh[6]), cw[4]),    # Mid: White rope (y=15..17)
        (21, (bl[0], bl[2], bl[4], bl[5]), bl[3]),    # Bot: Blue rope (y=21..23)
    ]
    for ry, (c_bot, c_mid, c_top, c_spec), tb_col in rope_specs:
        # Steel turnbuckle link + padded sleeve (x=23..27)
        cv.hline(23, 27, ry, st[2])
        cv.hline(23, 25, ry + 1, tb_col)
        cv.p(24, ry, wh[6])
        cv.rect(26, ry, 27, ry + 1, st[5])
        cv.p(26, ry + 2, ku[1])
        # Taut horizontal tension rope (x=28..62, 3px thick cylinder with spiral tape texture)
        for x in range(28, 63):
            twist = (x % 4 == 0)
            cv.p(x, ry, c_spec if twist else c_top)
            cv.p(x, ry + 1, c_top if twist else c_mid)
            cv.p(x, ry + 2, c_bot)

    # Twin vertical white canvas rope-spacer straps binding all 3 ropes (x=39..40, x=53..54)
    for sx in (39, 53):
        for y in range(9, 24):
            cv.p(sx, y, wh[6])
            cv.p(sx + 1, y, cw[3])
        for ry in (9, 15, 21):
            cv.hline(sx, sx + 1, ry - 1 if ry > 9 else ry, cw[2])
            cv.hline(sx, sx + 1, ry + 2, cw[1])

    return cv


# ==============================================================================
# 2. mo2k-c15-heavy-bag-stand (2x3 = 32x48, Form-Class C)
# Heavy black-and-red leather hanging boxing punching bag suspended on steel
# frame beside red boxing gloves (plus speed-bag rebound drum!)
# ==============================================================================
def gen_heavy_bag_stand() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    ku, st, rd, og, wh, cd, wd, yl = (
        R["kuro"], R["steel"], R["red"], R["orange"],
        R["white"], R["cedar"], R["wood"], R["yellow"]
    )

    # Grounding shadow under base legs and heavy bag
    cv.ground_shadow(3, 42, 29, 46)

    # --- 3/4 Heavy Steel Floor Stabilizer Base (depth-offset back vs front legs) ---
    # Back stabilizer bar (higher & darker: y=37..39)
    cv.rect(6, 38, 25, 39, ku[2])
    cv.hline(6, 25, 37, ku[3])
    cv.hline(6, 25, 40, ku[0])
    # Iron counter-weight plate stacked on rear leg (elliptical 3/4 weight disc x=14..22, y=35..39)
    cv.ellipse_fill(14, 36, 22, 39, ku[0])
    cv.ellipse_fill(14, 35, 22, 38, st[2])
    cv.ellipse_fill(15, 35, 21, 37, st[4])
    cv.p(18, 36, ku[0])  # center hole

    # Diagonal 3/4 side legs coming forward from center mast to front stabilizer feet
    cv.line(16, 39, 4, 44, ku[2])
    cv.line(16, 38, 4, 43, st[4])
    cv.line(15, 40, 5, 45, ku[0])

    cv.line(18, 39, 28, 44, ku[2])
    cv.line(18, 38, 28, 43, st[4])
    cv.line(18, 40, 27, 45, ku[0])

    # Front rubberized end-cap stabilizer feet (yellow/dark safety end caps)
    for fx in (2, 26):
        cv.rect(fx, 43, fx + 3, 45, ku[1])
        cv.hline(fx, fx + 3, 43, yl[4])
        cv.box_outline(fx, 42, fx + 3, 45, ku[0])

    # --- Main Vertical Steel Mast (x=15..18, y=3..42) ---
    for y in range(4, 43):
        cv.p(15, y, ku[0])
        cv.p(16, y, st[4])
        cv.p(17, y, ku[3])
        cv.p(18, y, ku[0])
    # Base gusset plate
    cv.rect(14, 39, 19, 43, ku[2])
    cv.vline(15, 39, 43, st[3])
    cv.box_outline(14, 39, 19, 43, ku[0])

    # --- Left Overhead Steel Boom Arm (x=5..18, y=2..6) ---
    cv.hline(5, 18, 2, ku[0])
    cv.hline(5, 18, 3, st[5])   # 3/4 top highlight face
    cv.hline(5, 18, 4, st[3])   # 3/4 top face
    cv.hline(5, 18, 5, ku[2])   # front vertical face
    cv.hline(5, 15, 6, ku[0])
    cv.vline(5, 3, 5, ku[0])
    # Diagonal steel gusset brace under boom
    cv.line(11, 6, 15, 10, st[3])
    cv.line(12, 6, 15, 9, ku[1])

    # --- Right Speed-Bag Rebound Drum & Red Teardrop Speed Bag ---
    # Bracket arm (x=18..26, y=7..9)
    cv.hline(18, 26, 7, st[4])
    cv.hline(18, 26, 8, ku[2])
    # Circular wooden speed-bag drum (x=19..30, y=9..13: 4px tall 3/4 ellipse top!)
    cv.ellipse_fill(19, 10, 30, 13, wd[1])
    cv.ellipse_fill(19, 9, 30, 12, cd[4])
    cv.ellipse_fill(20, 9, 29, 11, cd[6])
    cv.box_outline(19, 10, 19, 12, wd[0])
    # Swivel + hanging red leather teardrop speed bag (x=22..27, y=13..21)
    cv.rect(24, 13, 25, 14, st[5])
    cv.ellipse_fill(22, 15, 27, 21, rd[0])
    cv.ellipse_fill(23, 15, 26, 20, rd[3])
    cv.p(23, 16, rd[5])
    cv.p(24, 16, og[5])
    cv.p(24, 17, rd[4])
    cv.vline(25, 16, 20, rd[2])

    # --- Hanging Red Boxing Gloves on Mast Peg (x=19..29, y=25..36) ---
    cv.hline(19, 22, 25, st[4])  # peg
    # White laces hanging from peg
    cv.line(21, 26, 22, 28, wh[5])
    cv.line(22, 26, 25, 28, wh[4])
    # Back glove (x=23..29, y=28..35)
    cv.rect(24, 28, 27, 29, wh[5])  # wrist cuff
    cv.ellipse_fill(23, 29, 29, 35, rd[0])
    cv.ellipse_fill(24, 30, 28, 34, rd[2])
    cv.p(25, 31, rd[4])
    # Front glove (x=19..26, y=29..36)
    cv.rect(20, 28, 23, 30, wh[6])  # bright white cuff
    cv.hline(20, 23, 29, rd[3])     # red cuff label stripe
    cv.ellipse_fill(19, 30, 26, 36, rd[0])
    cv.ellipse_fill(20, 30, 25, 35, rd[3])
    cv.rect(21, 31, 22, 32, rd[5])
    cv.p(21, 31, og[5])             # glossy leather highlight
    cv.rect(24, 31, 25, 33, rd[2])  # tucked thumb

    # --- Heavy Black & Red Leather Cylindrical Punching Bag (x=3..14, y=11..38) ---
    # Center swivel eye + 4 silver suspension chains (y=6..12)
    cv.rect(8, 6, 9, 7, st[5])
    cv.line(8, 7, 4, 12, st[4])
    cv.line(8, 8, 7, 12, st[5])
    cv.line(9, 8, 10, 12, st[3])
    cv.line(9, 7, 13, 12, st[2])

    # Bag cylindrical body (x=3..14, y=13..37)
    for y in range(14, 37):
        in_red = (20 <= y <= 30)
        for x in range(3, 15):
            dx = x - 3  # 0..11
            if dx in (0, 11):
                c = rd[0] if in_red else ku[0]
            elif dx == 1:
                c = rd[3] if in_red else ku[3]
            elif dx in (2, 3):
                c = (og[4] if dx == 2 and y % 2 == 0 else rd[4]) if in_red else ku[5]
            elif dx in (4, 5, 6):
                c = rd[3] if in_red else ku[3]
            elif dx in (7, 8):
                c = rd[2] if in_red else ku[2]
            else:
                c = rd[1] if in_red else ku[1]
            cv.p(x, y, c)

    # Seam lines between black leather collars and crimson strike zone
    cv.hline(4, 13, 20, rd[0])
    cv.hline(4, 13, 30, ku[0])

    # Crisp white pro-brand patch on red strike zone (x=6..11, y=23..26)
    cv.rect(6, 23, 11, 26, wh[6])
    cv.box_outline(6, 23, 11, 26, rd[1])
    cv.hline(7, 10, 24, ku[1])
    cv.hline(7, 9, 25, rd[3])

    # 5px tall 3/4 Elliptical Top Cap of Heavy Bag (x=3..14, y=11..15)
    cv.ellipse_fill(3, 11, 14, 15, ku[0])
    cv.ellipse_fill(4, 12, 13, 14, ku[4])
    cv.hline(5, 11, 12, st[4])  # stitched top highlight
    # 4 metal D-ring tabs on rim
    for dx in (4, 7, 10, 13):
        cv.p(dx, 12, st[6])

    # Rounded elliptical bottom cap + floor tie-down strap
    cv.ellipse_fill(3, 35, 14, 38, ku[0])
    cv.ellipse_fill(4, 35, 13, 37, ku[2])
    cv.hline(5, 8, 36, ku[3])
    cv.vline(8, 39, 43, ku[1])
    cv.p(8, 39, st[4])

    return cv


# ==============================================================================
# 3. mo2k-c15-pilates-reformer (3x2 = 48x32, Form-Class A)
# Refined pale-maple Pilates reformer bed with cream leather carriage, spring
# tension bar, straps, and wooden tower
# ==============================================================================
def gen_pilates_reformer() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    cd, wd, cr, ki, wh, st, ku, rd, yl, bl, gn = (
        R["cedar"], R["wood"], R["cream"], R["kinari"], R["white"],
        R["steel"], R["kuro"], R["red"], R["yellow"], R["blue"], R["green"]
    )

    # Grounding shadow under entire maple reformer frame
    cv.ground_shadow(4, 27, 45, 30)

    # --- Back Legs (higher & darker 3/4 depth offset: y=23..26) ---
    for lx in (7, 40):
        cv.rect(lx, 23, lx + 2, 26, wd[2])
        cv.vline(lx, 23, 26, wd[1])

    # --- Left Back Riser Pulley Post (x=5..6, y=2..10) ---
    cv.vline(5, 2, 10, st[5])
    cv.vline(6, 2, 10, st[2])
    cv.rect(5, 2, 7, 4, ku[1])  # upper pulley wheel
    cv.p(6, 3, st[6])

    # --- Class A 3/4 Maple Reformer Frame Top Plane (x=3..44, y=9..19, 11px deep!) ---
    # Recessed dark interior glide well (x=5..42, y=11..18)
    cv.rect(5, 11, 42, 18, ku[1])
    # Aluminum inner glide tracks
    cv.hline(6, 39, 11, st[4])
    cv.hline(6, 39, 17, st[3])

    # Outer Maple Frame Top Rails (back rail y=9..10, left rail x=3..5, right platform x=39..44, front rail y=18..19)
    cv.rect(3, 9, 44, 10, cd[5])
    cv.hline(3, 44, 9, wd[2])
    cv.rect(3, 10, 6, 19, cd[5])
    cv.rect(39, 10, 44, 19, cd[5])
    # Non-slip standing platform pad at right end (x=40..43, y=11..17)
    cv.rect(40, 11, 43, 17, ku[2])
    for py in range(12, 17, 2):
        cv.p(41, py, ku[4])
        cv.p(42, py, ku[3])

    # --- 5 Color-Coded Pilates Tension Springs (x=28..38, y=12..16) ---
    # Chrome gearbar anchor at x=37..38
    cv.vline(37, 11, 17, st[5])
    cv.vline(38, 11, 17, ku[2])
    spring_colors = [rd[4], yl[4], bl[4], rd[3], gn[4]]
    for idx, sy in enumerate(range(12, 17)):
        sc = spring_colors[idx]
        for sx in range(28, 37):
            cv.p(sx, sy, st[5] if (sx + idx) % 2 == 0 else sc)

    # --- Plush Cream Leather Padded Carriage (x=9..28, y=10..18, 9px deep 3/4 cushion!) ---
    cv.rect(9, 10, 28, 17, cr[5])
    # Subtle soft leather shading + center stitch crease
    cv.hline(10, 27, 10, cr[6])
    cv.hline(16, 27, 14, cr[4])
    cv.hline(9, 28, 17, cr[3])   # front cushion bevel
    cv.vline(28, 10, 17, cr[2])  # right carriage thickness
    cv.vline(9, 10, 17, cr[3])

    # Raised Cream Headrest Cushion at left of carriage (x=9..12, y=12..16)
    cv.rect(9, 12, 12, 15, wh[6])
    cv.hline(9, 12, 16, cr[3])
    cv.vline(12, 12, 15, cr[4])

    # Twin 3/4 Padded Shoulder Blocks + Posts (back y=8..11, front y=14..17 at x=13..15)
    for by in (8, 14):
        cv.rect(13, by, 15, by + 2, wh[5])
        cv.hline(13, by, 15, wh[6])
        cv.hline(13, by + 3, 15, ku[2])
        cv.vline(16, by + 1, by + 3, cr[3])  # cast shadow on carriage

    # Taut subtle pulley ropes + twin black double-loop straps resting neatly on carriage
    cv.line(6, 4, 11, 9, R["coolwhite"][2])
    cv.line(5, 8, 9, 13, R["coolwhite"][2])
    cv.rect(17, 11, 20, 12, ku[2])  # back strap loop on carriage
    cv.p(18, 11, st[5])             # strap D-ring clip
    cv.rect(17, 15, 20, 16, ku[2])  # front strap loop on carriage
    cv.p(18, 15, st[5])

    # --- Front Maple Top Rail + 1px Bright Front Edge + 4px Vertical Maple Apron ---
    cv.hline(3, 44, 18, cd[5])
    cv.hline(3, 44, 19, cr[6])   # 1px crisp front edge highlight
    cv.hline(3, 44, 20, wd[3])   # 1px under-lip groove
    cv.wood_panel(3, 21, 44, 24, cd, 4, horiz=True, seed=3)
    cv.hline(3, 44, 24, wd[2])
    cv.vline(3, 9, 24, wd[1])
    cv.vline(44, 9, 24, wd[1])
    # Studio metal brand plaque + hardware bolts on front maple apron
    cv.rect(21, 22, 26, 23, ku[2])
    cv.hline(22, 25, 22, st[5])
    for bx in (6, 38, 42):
        cv.p(bx, 22, st[4])

    # --- Front Solid Maple Legs (x=4..6, x=23..25, x=41..43, y=25..29) ---
    for lx in (4, 23, 41):
        cv.rect(lx, 25, lx + 2, 28, cd[4])
        cv.vline(lx, 25, 28, cd[5])
        cv.vline(lx + 2, 25, 28, wd[2])
        cv.hline(lx, lx + 2, 29, ku[1])  # dark rubber floor pad

    # --- Left Front Riser Pulley Post (x=3..4, y=5..19) ---
    cv.vline(3, 5, 19, st[5])
    cv.vline(4, 5, 19, ku[2])
    cv.rect(3, 5, 5, 7, ku[1])
    cv.p(4, 6, st[6])

    # --- Right Angled Padded Black Footbar Arch in 3/4 (x=35..41, y=4..18) ---
    # Back support arm (anchored at x=37, y=9)
    cv.line(37, 9, 35, 4, st[3])
    cv.line(38, 9, 36, 4, ku[2])
    # Front support arm (anchored at x=37, y=18)
    cv.line(37, 18, 35, 6, st[5])
    cv.line(38, 18, 36, 6, ku[2])
    # Padded black foam top crossbar (y=4..6, angled slightly for 3/4 depth x=34..37)
    cv.rect(34, 4, 37, 5, ku[4])
    cv.hline(34, 37, 3, ku[2])
    cv.hline(34, 37, 6, ku[0])

    return cv


# ==============================================================================
# 4. mo2k-c15-yoga-mat-cubby (3x3 = 48x48, Form-Class A)
# Warm birch wellness-studio rack neatly stocked with rolled sage/lavender yoga
# mats, cork blocks, and teal stability balls
# ==============================================================================
def gen_yoga_mat_cubby() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    cd, wd, cr, wh, md, pk, tl, ti, nv, og, br, yl, st = (
        R["cedar"], R["wood"], R["cream"], R["white"], R["midori"],
        R["pink"], R["teal"], R["tile"], R["navy"], R["orange"],
        R["brick"], R["yellow"], R["steel"]
    )

    # Grounding shadow
    cv.ground_shadow(4, 44, 46, 47)

    # --- Strict Class A Warm Birch Cabinet Body (x=3..44, y=6..45) ---
    # 7px deep 3/4 rectangular birch top plane (y=6..12)
    cv.wood_panel(4, 7, 43, 11, cd, 5, horiz=True, seed=11)
    cv.hline(3, 44, 6, wd[2])     # back top edge
    cv.hline(4, 43, 12, cr[6])    # 1px bright front cornice edge
    cv.hline(4, 43, 13, wd[2])    # 1px under-eave shadow

    # Strictly vertical left/right outer walls + plinth base
    cv.wood_panel(3, 14, 44, 44, cd, 5, horiz=False, seed=5)
    cv.vline(3, 6, 45, wd[1])
    cv.vline(44, 6, 45, wd[1])
    cv.hline(4, 43, 43, cd[6])
    cv.hline(4, 43, 44, cd[4])
    cv.hline(3, 44, 45, wd[1])

    # --- Top Wellness Studio Props resting on the 7px Birch Top (y=1..10) ---
    # 1) Potted sage studio plant (x=6..12, y=1..10)
    cv.ellipse_fill(7, 9, 11, 10, wd[3])  # pot shadow on top
    cv.rect(7, 6, 11, 9, br[4])
    cv.vline(7, 6, 9, br[5])
    cv.vline(11, 6, 9, br[2])
    cv.hline(6, 12, 5, br[5])
    # Sage leaves cluster (no lollipop circle — organic pixel leaves!)
    leaves = [
        (9, 1, md[6]), (8, 2, md[5]), (9, 2, md[4]), (10, 2, md[6]),
        (6, 3, md[5]), (7, 3, md[4]), (9, 3, md[3]), (11, 3, md[5]), (12, 3, md[4]),
        (7, 4, md[3]), (8, 4, md[5]), (9, 4, md[2]), (10, 4, md[4]), (11, 4, md[3]),
    ]
    for lx, ly, lc in leaves:
        cv.p(lx, ly, lc)

    # 2) Stacked natural cork yoga bricks on top center (x=16..26, y=4..10)
    # Bottom cork block (x=16..25, y=7..10: 2px 3/4 top + 2px front)
    cv.rect(16, 7, 25, 8, cd[5])
    cv.rect(16, 9, 25, 10, og[3])
    cv.p(18, 9, cd[3])
    cv.p(22, 9, cd[6])
    cv.box_outline(15, 7, 25, 10, wd[2])
    # Upper angled/offset cork block (x=17..24, y=4..7)
    cv.rect(17, 4, 24, 5, cr[5])
    cv.rect(17, 6, 24, 7, og[4])
    cv.p(19, 6, og[2])
    cv.p(22, 6, cr[6])
    cv.box_outline(16, 4, 24, 7, wd[2])

    # 3) Golden Tibetan singing bowl + wooden striker on crimson cushion (x=31..39, y=5..10)
    cv.rect(31, 9, 38, 10, R["red"][3])
    cv.hline(31, 38, 10, R["red"][1])
    cv.ellipse_fill(32, 6, 37, 8, yl[3])
    cv.hline(33, 36, 6, yl[5])
    cv.hline(33, 36, 5, wd[2])
    cv.line(37, 4, 39, 7, wd[4])  # wooden mallet resting in bowl

    # --- Left Section (x=5..23, y=14..42): 3-Tier Rolled Yoga Mat & Cork Block Cubbies ---
    def draw_rolled_mat_end(cx: int, cy: int, ramp: list[tuple[int, int, int, int]]) -> None:
        """5x5 rolled yoga mat spiral cross-section seen in 3/4."""
        cv.rect(cx - 2, cy - 2, cx + 2, cy + 2, ramp[2])
        # Round corners
        for rx, ry in ((cx - 2, cy - 2), (cx + 2, cy - 2), (cx - 2, cy + 2), (cx + 2, cy + 2)):
            cv.p(rx, ry, wd[0])
        # Bright top-left 3/4 roll highlight + spiral core
        cv.hline(cx - 1, cx + 1, cy - 2, ramp[5])
        cv.vline(cx - 2, cy - 1, cy + 1, ramp[4])
        cv.p(cx - 1, cy - 1, ramp[5])
        cv.p(cx + 1, cy - 1, ramp[3])
        cv.p(cx - 1, cy + 1, ramp[3])
        cv.p(cx + 1, cy + 1, ramp[1])
        cv.p(cx, cy, wd[0])  # hollow rolled core!

    # Tier 1 cubbies (y=14..21: 3 square cubbies at x=5..10, 12..17, 19..23)
    cv.rect(5, 14, 23, 21, wd[0])
    cv.vline(11, 14, 21, cd[4])
    cv.vline(18, 14, 21, cd[4])
    draw_rolled_mat_end(8, 18, md)    # Sage green mat
    draw_rolled_mat_end(14, 18, pk)   # Lavender-rose mat
    draw_rolled_mat_end(21, 18, ti)   # Slate-blue mat

    # Birch shelf 1 (y=22..23)
    cv.hline(5, 23, 22, cr[5])
    cv.hline(5, 23, 23, cd[3])

    # Tier 2 cubbies (y=24..31: 3 square cubbies)
    cv.rect(5, 24, 23, 31, wd[0])
    cv.vline(11, 24, 31, cd[4])
    cv.vline(18, 24, 31, cd[4])
    draw_rolled_mat_end(8, 28, tl)    # Teal mat
    draw_rolled_mat_end(14, 28, cr)   # Cream natural mat
    draw_rolled_mat_end(21, 28, pk)   # Dusty pink mat

    # Birch shelf 2 (y=32..33)
    cv.hline(5, 23, 32, cr[5])
    cv.hline(5, 23, 33, cd[3])

    # Tier 3 wide cubby (y=34..42): Cork yoga blocks + folded pastel studio blankets
    cv.rect(5, 34, 23, 42, wd[0])
    # 2x2 neat cork yoga blocks on left (x=6..14, y=36..42)
    for bx in (6, 11):
        for by in (36, 39):
            cv.rect(bx, by, bx + 3, by + 2, og[3])
            cv.hline(bx, bx + 3, by, cd[6])
            cv.p(bx + 1, by + 1, cd[4])
            cv.vline(bx + 3, by, by + 2, wd[2])
    # Folded sage & cream yoga blankets on right (x=16..22, y=36..42)
    cv.rect(16, 36, 22, 38, cr[5])
    cv.hline(16, 22, 36, wh[6])
    cv.hline(16, 22, 38, cr[3])
    cv.rect(16, 39, 22, 42, md[4])
    cv.hline(16, 22, 39, md[6])
    cv.hline(16, 22, 42, md[2])

    # Center vertical birch partition (x=24..25)
    cv.vline(24, 14, 42, cd[5])
    cv.vline(25, 14, 42, wd[2])

    # --- Right Section (x=26..42, y=14..42): Stability Ball & Foam Roller Cradle ---
    # Upper bay (y=14..25)
    cv.rect(26, 14, 42, 25, wd[1])
    cv.hline(26, 42, 14, wd[0])
    # Upright ribbed navy/teal trigger-point foam roller (x=27..31, y=15..25)
    for y in range(16, 25):
        rib = (y % 2 == 0)
        cv.p(27, y, nv[0])
        cv.p(28, y, nv[4] if rib else nv[3])
        cv.p(29, y, nv[5] if rib else nv[4])
        cv.p(30, y, nv[2])
        cv.p(31, y, nv[0])
    cv.hline(28, 30, 15, wh[5])  # white hollow EVA core top!
    # Medium Dusty-Lavender Pilates Ball (x=33..41, y=16..24)
    cv.ellipse_shaded_sphere(33, 16, 41, 24, pk, (0, 1, 3, 4, 5), rib=True)
    # Brushed steel upper retaining bar (y=23)
    cv.hline(26, 42, 23, st[5])
    cv.hline(26, 42, 24, st[2])

    # Middle birch cradle shelf (y=26..27)
    cv.hline(26, 42, 26, cr[5])
    cv.hline(26, 42, 27, cd[3])

    # Lower bay (y=28..42): Large Ribbed Teal Swiss Stability Ball (x=27..41, y=28..42)
    cv.rect(26, 28, 42, 42, wd[0])
    cv.ellipse_shaded_sphere(27, 28, 41, 42, tl, (0, 1, 3, 4, 5), rib=True)
    cv.p(31, 31, wh[6])  # bright specular studio glint
    # Brushed steel lower retaining cradle rail across front of ball (y=39..40)
    cv.hline(26, 42, 39, st[5])
    cv.hline(26, 42, 40, ku_c := R["kuro"][2])

    return cv


# ==============================================================================
# 5. mo2k-c15-boulder-wall-sm (3x3 = 48x48, Form-Class B)
# Textured plywood indoor climbing gym bouldering wall studded with vibrant red,
# yellow, teal, and purple climbing holds + thick projecting floor crash-pad mat
# ==============================================================================
def gen_boulder_wall_sm() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    ku, st, sn, cn, cr, wh, rd, yl, tl, pk, mp, nv, bl = (
        R["kuro"], R["steel"], R["stone"], R["concrete"], R["cream"], R["white"],
        R["red"], R["yellow"], R["teal"], R["pink"], R["maple"], R["navy"], R["blue"]
    )

    # Grounding shadow under thick floor crash pad
    cv.ground_shadow(3, 44, 46, 47)

    # --- Class B Upper Faceted Bouldering Wall (x=3..44, y=2..34) ---
    # 4px 3/4 Structural Steel/Wood Header Top Cap & Top-Out Lip (y=2..5)
    cv.rect(3, 2, 44, 4, ku[3])
    cv.hline(3, 44, 2, ku[0])
    cv.hline(4, 43, 3, st[4])
    cv.hline(4, 43, 5, st[6])   # crisp 1px top-out front lip
    cv.hline(4, 43, 6, sn[2])   # under-lip overhang shadow

    # Strictly vertical dark-steel side frame columns (x=3..4, x=43..44) — zero trapezoid!
    for sx in (3, 43):
        cv.vline(sx, 2, 35, ku[0])
        cv.vline(sx + 1, 3, 35, ku[2] if sx == 43 else st[3])

    # Geometric multi-faceted plywood climbing wall interior (x=5..42, y=7..34)
    for y in range(7, 35):
        for x in range(5, 43):
            # Subtle modern bouldering wall angular facets inside the vertical frame
            if x + y < 31:
                c = cr[5] if (x * 5 + y * 3) % 11 != 0 else cr[4]
            elif x - y > 14:
                c = cn[4] if (x * 7 + y * 5) % 13 != 0 else cn[3]
            elif y > 24 and x < 24:
                c = sn[4] if (x + y) % 7 != 0 else sn[3]
            else:
                c = sn[5] if (x * 3 + y * 11) % 13 != 0 else cr[4]
            # Tiny T-nut bolt grid every 6px
            if (x - 7) % 6 == 0 and (y - 9) % 6 == 0:
                c = sn[2]
            cv.p(x, y, c)

    # Crisp 1px panel seam lines between geometric plywood facets
    cv.line(5, 26, 24, 7, sn[2])
    cv.line(24, 7, 24, 34, sn[2])
    cv.line(24, 17, 42, 29, sn[2])

    # --- 3D Triangular Charcoal Fiberglass Volume mounted mid-wall (x=17..28, y=16..27) ---
    for y in range(16, 28):
        half = (y - 16) // 2
        lx = 22 - half
        rx = 22 + half + 1
        for x in range(lx, rx + 1):
            if x == lx or y == 27 or x == rx:
                cv.p(x, y, ku[1])
            elif x <= 22:
                cv.p(x, y, ku[4] if y < 22 else ku[3])
            else:
                cv.p(x, y, ku[2])
    cv.line(22, 16, 22, 26, st[4])  # volume ridge highlight

    # Helper to draw rich 3D sculptural climbing holds + drop shadow + optional route tape
    def draw_hold(hx: int, hy: int, shape: str, ramp: list[tuple[int, int, int, int]], tape: int = 0) -> None:
        if shape == "jug":  # 5x3 chunky jug
            cv.hline(hx + 1, hx + 5, hy + 3, sn[1])  # wall cast shadow
            cv.rect(hx, hy, hx + 4, hy + 2, ramp[3])
            cv.hline(hx + 1, hx + 3, hy, ramp[5])
            cv.p(hx, hy, ramp[4])
            cv.hline(hx, hx + 4, hy + 2, ramp[1])
            cv.p(hx + 4, hy + 1, ramp[1])
        elif shape == "sloper":  # 4x4 bulbous sloper
            cv.rect(hx + 1, hy + 1, hx + 4, hy + 4, sn[1])
            cv.ellipse_fill(hx, hy, hx + 3, hy + 3, ramp[2])
            cv.rect(hx, hy, hx + 2, hy + 1, ramp[4])
            cv.p(hx + 1, hy, ramp[5])
        elif shape == "pinch":  # 3x4 vertical pinch
            cv.vline(hx + 3, hy + 1, hy + 4, sn[1])
            cv.rect(hx, hy, hx + 2, hy + 3, ramp[3])
            cv.vline(hx, hy, hy + 2, ramp[5])
            cv.vline(hx + 2, hy + 1, hy + 3, ramp[1])
        else:  # "chip" 3x2 foothold
            cv.hline(hx + 1, hx + 3, hy + 2, sn[1])
            cv.rect(hx, hy, hx + 2, hy + 1, ramp[3])
            cv.p(hx, hy, ramp[5])
            cv.p(hx + 2, hy + 1, ramp[1])

        # White V-grade start / top tape tags!
        if tape == 2:  # 2 start tape strips
            cv.vline(hx - 1, hy + 2, hy + 3, wh[6])
            cv.vline(hx + 1, hy + 3, hy + 4, wh[6])
        elif tape == 1:  # finish top tape
            cv.hline(hx + 5, hx + 6, hy + 1, wh[6])

    # Red Route (overhanging center-left power problem!)
    draw_hold(10, 31, "chip", rd)
    draw_hold(12, 24, "jug", rd, tape=2)       # Start jug with twin white tapes!
    draw_hold(20, 20, "chip", rd)              # Screwed onto the 3D charcoal volume!
    draw_hold(16, 13, "sloper", rd)
    draw_hold(20, 7, "jug", rd, tape=1)        # Top finish jug!

    # Yellow Route (right technical route!)
    draw_hold(30, 31, "chip", yl)
    draw_hold(34, 25, "pinch", yl, tape=2)
    draw_hold(28, 18, "jug", yl)
    draw_hold(36, 13, "sloper", yl)
    draw_hold(32, 7, "jug", yl, tape=1)

    # Teal Route (left sweeping arête route!)
    draw_hold(6, 28, "chip", tl, tape=2)
    draw_hold(7, 19, "sloper", tl)
    draw_hold(12, 10, "pinch", tl)
    draw_hold(7, 7, "jug", tl, tape=1)

    # Magenta / Purple Route (diagonal volume traverse!)
    draw_hold(23, 29, "chip", pk)
    draw_hold(23, 24, "pinch", mp, tape=2)
    draw_hold(26, 13, "chip", pk)
    draw_hold(38, 20, "chip", mp)

    # --- Thick Class-A Projecting Safety Crash-Pad Floor Mat (x=2..45, y=34..45) ---
    # 7px deep 3/4 vinyl crash-pad top surface (y=34..40)
    cv.rect(3, 34, 44, 40, bl[3])
    for y in range(35, 40):
        for x in range(3, 45):
            if (x + y) % 6 == 0:
                cv.p(x, y, bl[4])
    cv.hline(2, 45, 34, nv[1])    # mat back wall seam
    cv.vline(24, 35, 40, nv[2])   # modular crash-pad join seam
    # White chalk scuff footprints near center of crash pad!
    for cx, cy in ((19, 37), (20, 37), (21, 38), (15, 38), (29, 37)):
        cv.p(cx, cy, R["coolwhite"][4])

    # 1px bright royal-blue vinyl piping edge (y=41) + 4px thick vertical front mat skirt (y=42..45)
    cv.hline(3, 44, 41, bl[5])
    cv.rect(3, 42, 44, 44, nv[2])
    cv.vline(24, 42, 44, nv[0])
    cv.box_outline(2, 34, 45, 45, nv[0])
    cv.vline(2, 35, 44, nv[1])
    cv.vline(45, 35, 44, nv[0])
    # Yellow/red safety warning label patch on left front of crash pad
    cv.rect(6, 43, 10, 44, yl[4])
    cv.p(7, 43, rd[3])
    cv.p(9, 43, ku[1])

    # --- Climber's Chalk Bag & Wooden Brush sitting on right of Crash Pad (x=36..42, y=33..39) ---
    cv.rect(36, 39, 40, 39, nv[1])  # shadow
    cv.rect(36, 35, 39, 38, rd[3])
    cv.vline(36, 35, 38, rd[4])
    cv.vline(39, 35, 38, rd[1])
    cv.hline(36, 39, 34, wh[6])     # white chalk-dusted fleece rim!
    cv.hline(36, 39, 33, ku[2])
    cv.line(40, 38, 42, 36, R["cedar"][5])  # wooden boulder brush beside chalk bag
    cv.p(42, 35, wh[5])

    return cv


# ==============================================================================
# 6. mo2k-c15-taekwondo-pad-rk (2x3 = 32x48, Form-Class A)
# Martial-arts dojang wooden gear rack holding red/blue chest protectors,
# kicking shields, headgear, and stacked wood boards
# ==============================================================================
def gen_taekwondo_pad_rk() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    fw, wd, cd, cr, wh, bl, rd, yl, gn, ku = (
        R["floorwood"], R["wood"], R["cedar"], R["cream"], R["white"],
        R["blue"], R["red"], R["yellow"], R["green"], R["kuro"]
    )

    # Grounding shadow
    cv.ground_shadow(3, 44, 30, 47)

    # --- Strict Class A Solid Amber-Oak Dojang Gear Rack (x=2..29, y=5..45) ---
    # 6px deep 3/4 rectangular wood top plane (y=5..10)
    cv.wood_panel(3, 6, 28, 9, cd, 5, horiz=True, seed=9)
    cv.hline(2, 29, 5, wd[1])     # top back edge
    cv.hline(3, 28, 10, cr[5])    # 1px bright front cornice lip
    cv.hline(3, 28, 11, wd[1])    # 1px under-eave shadow

    # Strictly vertical left & right solid timber posts + plinth base
    cv.wood_panel(2, 12, 29, 44, fw, 4, horiz=False, seed=4)
    cv.vline(2, 5, 45, wd[0])
    cv.vline(29, 5, 45, wd[0])
    cv.vline(3, 12, 44, fw[5])
    cv.vline(28, 12, 44, fw[2])
    cv.hline(3, 28, 44, fw[3])
    cv.hline(2, 29, 45, wd[0])

    # --- Top Shelf Props: Blue & Red Taekwondo Headgear + Folded Dobok/Black Belt (y=1..9) ---
    # Blue sparring headgear (x=4..10, y=2..8)
    cv.ellipse_fill(4, 2, 10, 8, bl[1])
    cv.ellipse_fill(5, 2, 9, 7, bl[4])
    cv.p(6, 3, bl[5])
    cv.rect(6, 5, 8, 6, wd[2])     # open face visor cutout
    cv.hline(6, 8, 8, wh[5])       # white chin strap
    # Red sparring headgear (x=12..18, y=2..8)
    cv.ellipse_fill(12, 2, 18, 8, rd[1])
    cv.ellipse_fill(13, 2, 17, 7, rd[4])
    cv.p(14, 3, rd[5])
    cv.rect(14, 5, 16, 6, wd[2])   # open face visor cutout
    cv.hline(14, 16, 8, wh[5])
    # Crisp folded white Taekwondo Dobok + Black Belt with Gold Dan Bars (x=20..27, y=4..9)
    cv.rect(20, 5, 27, 8, wh[6])
    cv.hline(20, 27, 8, R["coolwhite"][3])
    cv.box_outline(20, 4, 27, 8, R["coolwhite"][2])
    cv.hline(20, 27, 6, ku[1])     # tied black belt
    cv.p(25, 6, yl[4])             # gold dan embroidery bar!
    cv.p(26, 6, yl[4])

    # --- Upper Hanging Bay (x=4..27, y=12..25): Blue (청) & Red (홍) Taekwondo Hogu ---
    cv.rect(4, 12, 27, 25, wd[0])
    # Hanging pegs / hanger bar
    cv.hline(4, 27, 13, wd[3])

    def draw_hogu(x0: int, ramp: list[tuple[int, int, int, int]], dot_c: tuple[int, int, int, int]) -> None:
        """10x12 padded Taekwondo Hogu chest protector vest."""
        # Shoulder straps (w=2 each)
        cv.rect(x0 + 1, 13, x0 + 2, 16, ramp[3])
        cv.rect(x0 + 7, 13, x0 + 8, 16, ramp[2])
        # Main padded chest/rib shield (x0..x0+9, y=16..24)
        cv.rect(x0, 16, x0 + 9, 24, ramp[3])
        cv.vline(x0, 16, 24, ramp[1])
        cv.vline(x0 + 1, 16, 23, ramp[4])
        cv.vline(x0 + 9, 16, 24, ramp[0])
        cv.hline(x0 + 1, x0 + 8, 24, ramp[1])
        # White vinyl neck/armhole trim binding
        cv.hline(x0 + 3, x0 + 6, 16, wh[6])
        cv.p(x0 + 2, 15, wh[5])
        cv.p(x0 + 7, 15, wh[5])
        # Scoring target circle spots on front + rib segmentation lines
        cv.hline(x0 + 2, x0 + 7, 20, ramp[2])
        cv.rect(x0 + 2, 18, x0 + 3, 19, wh[6])
        cv.p(x0 + 2, 18, dot_c)
        cv.rect(x0 + 6, 18, x0 + 7, 19, wh[6])
        cv.p(x0 + 7, 18, dot_c)

    draw_hogu(5, bl, rd[4])    # Left: Blue Hogu (청호구)
    draw_hogu(17, rd, bl[4])   # Right: Red Hogu (홍호구)

    # Middle wooden shelf (y=26..27)
    cv.hline(4, 27, 26, cd[5])
    cv.hline(4, 27, 27, wd[2])

    # --- Middle Bay (x=4..27, y=28..35): Twin Kicking Paddles (쌍미트) & Curved Thai Shield ---
    cv.rect(4, 28, 27, 35, wd[0])
    # Red & Blue Double Kicking Target Paddles (쌍미트, x=5..14, y=28..35)
    # Blue paddle
    cv.ellipse_fill(5, 29, 9, 33, bl[4])
    cv.p(6, 30, bl[5])
    cv.rect(6, 33, 7, 35, ku[2])  # handle
    # Red paddle
    cv.ellipse_fill(10, 29, 14, 33, rd[4])
    cv.p(11, 30, rd[5])
    cv.rect(11, 33, 12, 35, ku[2])  # handle

    # Heavy Black & Yellow Curved Kicking Shield Pad (빅미트, x=16..26, y=28..35)
    cv.rect(16, 28, 25, 35, ku[2])
    cv.vline(16, 28, 35, ku[4])
    cv.vline(25, 28, 35, ku[0])
    cv.rect(17, 30, 24, 32, yl[4])  # bold yellow strike target band
    cv.p(20, 31, rd[3])             # center bullseye dot
    cv.vline(26, 30, 33, wh[4])     # side grip handle

    # Lower wooden shelf (y=36..37)
    cv.hline(4, 27, 36, cd[5])
    cv.hline(4, 27, 37, wd[2])

    # --- Lower Bay (x=4..27, y=38..43): Stacked Pine Breaking Boards (격파 송판) & Belts ---
    cv.rect(4, 38, 27, 43, wd[0])
    # Two neat 3/4 stacks of pale pine breaking boards (x=5..11 and x=13..19)
    for sx in (5, 13):
        # 2px 3/4 pale pine top face
        cv.rect(sx, 38, sx + 5, 39, cr[6])
        cv.p(sx + 2, 38, cd[5])
        # Alternating layered pine board edges (y=40..43)
        cv.hline(sx, sx + 5, 40, cr[4])
        cv.hline(sx, sx + 5, 41, cd[3])
        cv.hline(sx, sx + 5, 42, cr[5])
        cv.hline(sx, sx + 5, 43, cd[4])
    # Rolled colored Taekwondo rank belts on right (x=21..26, y=39..43)
    belt_cols = [(21, 39, yl[4]), (24, 39, gn[4]), (21, 41, bl[4]), (24, 41, ku[3])]
    for bx, by, bc in belt_cols:
        cv.rect(bx, by, bx + 2, by + 1, bc)
        cv.p(bx, by, wh[5] if bc != ku[3] else yl[4])

    return cv


# ==============================================================================
# 7. mo2k-c15-ballet-barre-mir (4x3 = 64x48, Form-Class B)
# Bright dance-rehearsal studio full-wall mirror fronted by a polished
# double-height wooden ballet barre rail
# ==============================================================================
def gen_ballet_barre_mir() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    st, ku, gl, cw, wh, cd, wd, ki, pk, tl = (
        R["steel"], R["kuro"], R["glass"], R["coolwhite"], R["white"],
        R["cedar"], R["wood"], R["kinari"], R["pink"], R["teal"]
    )

    # Grounding shadow under wall baseboard, forward-projecting barre pedestals, and studio props
    cv.ground_shadow(3, 40, 61, 42)
    cv.ground_shadow(7, 44, 57, 46)

    # --- Class B Full-Wall Dance Mirror Unit (x=3..60, y=3..40) ---
    # 4px 3/4 Architectural Studio Lighting Header Valance (y=3..6)
    cv.rect(3, 3, 60, 5, ku[3])
    cv.hline(3, 60, 3, ku[0])
    cv.hline(4, 59, 4, st[4])     # 3/4 top highlight
    cv.hline(4, 59, 6, st[6])     # 1px crisp front trim edge
    # Strictly vertical dark-steel outer mirror frame (x=3..4, x=59..60)
    cv.vline(3, 3, 40, ku[0])
    cv.vline(4, 4, 38, st[3])
    cv.vline(59, 4, 38, ku[2])
    cv.vline(60, 3, 40, ku[0])

    # --- 3-Panel Luminous Full-Wall Studio Mirror (x=5..58, y=7..37) ---
    for y in range(7, 38):
        for x in range(5, 59):
            if y == 7:
                # Recessed warm studio LED valance shadow + 3 downlight cones
                in_spot = (11 <= x <= 16) or (29 <= x <= 34) or (47 <= x <= 52)
                cv.p(x, y, wh[6] if in_spot else cw[2])
                continue
            if y < 29:
                # Upper reflected studio wall & ceiling daylight
                base = cw[5] if y < 18 else cw[4]
                # Soft diagonal glass reflection gleams (no X-crosses!)
                diag = (x + y * 2) % 23
                if diag in (0, 1, 2):
                    base = wh[6]
                elif diag in (3, 4):
                    base = gl[6]
                elif diag in (12, 13):
                    base = gl[5]
                cv.p(x, y, base)
            elif y == 29:
                # Reflected white studio skirting board across room inside mirror
                cv.p(x, y, wh[5])
            else:
                # Reflected warm oak dance-studio hardwood floor inside mirror (y=30..37)
                plank = ((x * 3 + y * 5) % 7 == 0)
                c = ki[4] if y < 34 else ki[3]
                if plank:
                    c = cd[6] if y < 34 else ki[2]
                if (x + y * 2) % 23 in (0, 1):
                    c = wh[5]  # specular floor reflection gleam
                cv.p(x, y, c)

    # Reflected ceiling track lights near top of mirror (y=10)
    for lx in (10, 26, 44):
        cv.hline(lx, lx + 5, 10, wh[6])
        cv.hline(lx + 1, lx + 4, 11, gl[6])

    # Subtle ghost reflection of the double ballet barre inside the mirror (y=19, y=27)
    cv.hline(7, 56, 19, ki[2])
    cv.hline(7, 56, 27, ki[2])

    # Ultra-slim 1px silver vertical mirror panel seams at x=22 and x=41
    for mx in (22, 41):
        cv.vline(mx, 7, 37, cw[2])
        cv.vline(mx + 1, 8, 37, wh[6])

    # Warm Maple Studio Baseboard Molding at bottom of mirror wall (x=3..60, y=38..40)
    cv.hline(4, 59, 38, cd[6])
    cv.hline(4, 59, 39, cd[4])
    cv.hline(3, 60, 40, wd[1])

    # --- Forward-Projecting Double-Height Maple Ballet Barre (x=6..57, y=20..45) ---
    # 3 floor-and-wall stanchions projecting 5px forward from mirror baseboard (y=40 -> y=45!)
    stanchions = (11, 31, 51)
    for sx in stanchions:
        # 3/4 wall-anchor spacer brackets going back into mirror at y=19..20 and y=27..28
        cv.rect(sx, 18, sx + 1, 20, ku[2])
        cv.rect(sx, 26, sx + 1, 28, ku[2])
        # Elliptical dark-steel floor flange plate at y=43..45
        cv.ellipse_fill(sx - 2, 43, sx + 3, 45, ku[0])
        cv.ellipse_fill(sx - 1, 43, sx + 2, 44, st[4])
        # Vertical tubular steel upright post (y=20..44)
        cv.vline(sx, 20, 43, st[5])
        cv.vline(sx + 1, 20, 43, ku[2])

    # Upper Polished Maple Barre Rail (x=6..57, y=20..22, 3px cylindrical wood bar)
    # & Lower Polished Maple Barre Rail (x=6..57, y=28..30)
    for ry in (20, 28):
        cv.hline(6, 57, ry, R["cream"][6])  # gleaming top highlight
        cv.hline(6, 57, ry + 1, cd[4])      # warm maple core
        cv.hline(6, 57, ry + 2, wd[2])      # underside cylinder shadow
        # Chrome end caps + steel collar sleeves at stanchions
        for ex in (6, 57):
            cv.vline(ex, ry, ry + 2, st[5])
        for sx in stanchions:
            cv.rect(sx, ry, sx + 1, ry + 2, st[4])
            cv.p(sx, ry, wh[6])

    # --- Studio Floor Vignette Props at Left & Right Ends ---
    # Left (x=3..8, y=41..45): Pair of pastel-pink satin ballet pointe shoes + ribbons!
    cv.ellipse_fill(3, 42, 5, 45, pk[3])
    cv.p(4, 42, pk[5])
    cv.p(4, 41, pk[4])  # ankle ribbon
    cv.ellipse_fill(6, 42, 8, 45, pk[4])
    cv.p(7, 42, pk[5])
    cv.p(6, 41, wh[5])

    # Right (x=54..61, y=38..45): Studio Bluetooth rehearsal speaker box + teal water bottle!
    # Mini Class-A 3/4 speaker box (x=55..61, y=39..45)
    cv.rect(55, 39, 61, 40, ku[4])  # 2px 3/4 top
    cv.hline(55, 61, 41, st[5])     # front lip
    cv.rect(55, 42, 61, 44, ku[1])  # speaker grille front
    cv.p(57, 43, st[3])             # left driver cone
    cv.p(59, 43, st[3])             # right driver cone
    cv.p(56, 40, tl[5])             # cyan power LED
    cv.box_outline(55, 39, 61, 45, ku[0])
    # Teal studio water bottle beside speaker (x=53..54, y=40..45)
    cv.rect(53, 41, 54, 45, tl[3])
    cv.vline(53, 41, 44, tl[5])
    cv.hline(53, 54, 40, wh[5])

    return cv


# ==============================================================================
# 8. mo2k-c15-golf-sim-bay (4x2 = 64x32, Form-Class A)
# Iconic Korean indoor screen-golf hitting bay with emerald turf mat, auto
# tee-up ball tray, golf bag, and launch sensor
# ==============================================================================
def gen_golf_sim_bay() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    ku, st, gn, lw, fo, wh, cw, cr, tl, rd, bl, nv, gl = (
        R["kuro"], R["steel"], R["green"], R["lawn"], R["foliage"],
        R["white"], R["coolwhite"], R["cream"], R["teal"], R["red"],
        R["blue"], R["navy"], R["glass"]
    )

    # Grounding shadow under hitting platform and tour golf bag
    cv.ground_shadow(3, 27, 62, 30)

    # --- Rear Floor Launch Sensor & Touch Control Pod behind platform (y=2..9) ---
    # 1) Left-back touchscreen swing/course kiosk monitor pod (x=6..15, y=2..9)
    cv.rect(9, 7, 12, 9, ku[2])
    cv.rect(6, 2, 15, 7, ku[1])
    cv.hline(6, 15, 2, st[4])     # 3/4 top bevel
    cv.rect(7, 3, 14, 6, gl[5])   # vivid course fairway screen
    cv.hline(7, 14, 5, gn[3])
    cv.hline(8, 13, 6, gn[4])
    cv.p(11, 4, wh[6])            # flagstick/ball flight dot
    cv.box_outline(6, 2, 15, 7, ku[0])

    # 2) Center-right Optical Floor Launch Monitor Sensor Box (x=30..43, y=3..9)
    cv.rect(30, 3, 43, 5, st[3])  # 3px 3/4 metallic top face
    cv.hline(31, 42, 4, st[5])
    cv.rect(30, 6, 43, 8, ku[1])  # optical sensor front face
    cv.p(33, 7, rd[4])            # IR sensor lens 1
    cv.p(36, 7, gn[4])            # READY status LED
    cv.p(40, 7, rd[4])            # IR sensor lens 2
    cv.box_outline(30, 3, 43, 8, ku[0])

    # --- Class A Raised Screen-Golf Hitting Platform Deck (x=2..47, y=8..28) ---
    # 16px deep 3/4 rectangular rubber-trimmed platform top (y=8..23)
    cv.rect(2, 8, 47, 23, ku[2])
    cv.hline(3, 46, 9, ku[3])
    cv.vline(3, 9, 23, ku[3])

    # 1px crisp front bevel lip (y=24) + 4px front step riser (y=25..28) with cyan courtesy LED!
    cv.hline(3, 46, 24, st[4])
    cv.rect(3, 25, 46, 27, ku[1])
    cv.hline(11, 38, 26, tl[5])   # iconic glowing screen-golf step LED strip!
    cv.hline(10, 10, 26, tl[3])
    cv.hline(39, 39, 26, tl[3])
    cv.box_outline(2, 8, 47, 28, ku[0])

    # --- Emerald Artificial Turf Stance Mat (x=5..29, y=10..22) ---
    for y in range(10, 23):
        for x in range(5, 30):
            v = (x * 7 + y * 13) % 5
            c = gn[2] if v == 0 else (lw[3] if v in (1, 2) else lw[2])
            cv.p(x, y, c)
    cv.box_outline(5, 10, 29, 22, fo[1])
    # Crisp white stance alignment cross lines on turf
    cv.hline(7, 27, 16, wh[5])
    cv.vline(17, 12, 20, wh[5])
    # Iconic Korean Golfzon toe-tap control buttons (red & blue rubber buttons at x=24..28, y=11..12)
    cv.rect(24, 11, 25, 12, bl[4])
    cv.rect(27, 11, 28, 12, rd[4])

    # --- Hitting Strip, Rough/Bunker Pads & Auto Tee-Up (x=31..38, y=10..22) ---
    # Upper fairway hitting turf strip (x=31..38, y=10..17)
    for y in range(10, 18):
        for x in range(31, 39):
            cv.p(x, y, gn[4] if (x + y) % 3 == 0 else gn[3])
    # Auto Tee-Up rubber ring + gleaming white golf ball perched on tee (x=34..35, y=12..15)
    cv.ellipse_fill(33, 13, 36, 15, ku[1])  # recessed auto-tee pop-up ring
    cv.p(34, 14, wh[4])                      # white rubber tee stem
    cv.rect(34, 12, 35, 13, wh[6])           # bright white golf ball on tee!
    cv.p(35, 13, cw[3])

    # Lower dual practice patches: Dark rough turf (x=31..34, y=18..22) + Sand bunker pad (x=35..38, y=18..22)
    for y in range(18, 23):
        for x in range(31, 35):
            cv.p(x, y, fo[1] if (x + y) % 2 == 0 else fo[2])
        for x in range(35, 39):
            cv.p(x, y, cr[5] if (x * 3 + y) % 3 == 0 else cr[4])
    cv.hline(31, 38, 18, ku[1])

    # --- Recessed Stainless Auto-Ball Feeder Trough (x=40..44, y=10..22) ---
    cv.rect(40, 10, 44, 22, ku[0])
    cv.rect(41, 11, 43, 21, st[2])
    # Neat row of 4 white golf balls queued in the feeder channel
    for by in (12, 14, 17, 19):
        cv.rect(41, by, 42, by + 1, wh[6])
        cv.p(42, by + 1, cw[3])

    # --- Right Side: Upright White/Navy/Red Tour Leather Golf Bag & Clubs (x=49..61, y=1..28) ---
    # Protruding Drivers & Chrome Irons at top (y=1..9)
    # Big crimson/black Driver headcover (x=50..53, y=1..6)
    cv.ellipse_fill(50, 1, 53, 5, rd[3])
    cv.p(51, 2, rd[5])
    cv.vline(52, 5, 8, st[4])
    # Navy Fairway Wood headcover (x=54..56, y=2..7)
    cv.ellipse_fill(54, 2, 56, 5, nv[4])
    cv.p(54, 3, wh[6])
    cv.vline(55, 5, 8, st[5])
    # 3 gleaming chrome iron shafts & heads fanning right (x=56..60, y=3..8)
    for ix, iy in ((57, 3), (59, 4), (60, 6)):
        cv.line(56, 8, ix, iy, st[5])
        cv.rect(ix - 1, iy, ix, iy + 1, st[6])

    # Cylindrical Tour Caddy Bag Body (x=50..59, y=8..28)
    # 4px 3/4 elliptical padded top divider collar (y=8..11)
    cv.ellipse_fill(50, 8, 59, 11, ku[0])
    cv.ellipse_fill(51, 8, 58, 10, ku[3])
    cv.hline(52, 57, 9, ku[1])

    # Bag leather panels: white bolster + deep navy side + sporty red accent stripe
    for y in range(11, 27):
        cv.p(50, y, nv[0])
        cv.p(51, y, wh[5])
        cv.p(52, y, wh[6])
        cv.p(53, y, cw[4] if y < 19 else rd[4])
        cv.p(54, y, nv[3] if y < 18 else rd[3])
        cv.p(55, y, nv[3])
        cv.p(56, y, nv[2])
        cv.p(57, y, wh[5] if 14 <= y <= 23 else nv[2])  # side pocket trim
        cv.p(58, y, nv[1])
        cv.p(59, y, nv[0])

    # Padded carry strap handle on right side of bag (x=59..61, y=13..22)
    cv.vline(60, 13, 21, nv[3])
    cv.vline(61, 14, 20, nv[1])
    cv.p(59, 13, st[5])
    cv.p(59, 21, st[5])

    # Molded rubber base of golf bag (y=27..28)
    cv.ellipse_fill(50, 26, 59, 28, ku[0])
    cv.hline(51, 58, 27, ku[2])

    return cv


# ==============================================================================
# 9. mo2k-c15-locker-gym-wood (3x3 = 48x48, Form-Class A)
# Upscale gym changing-room walnut-and-charcoal tall lockers fronted by a
# cushioned bench and gym duffel bag
# ==============================================================================
def gen_locker_gym_wood() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    wd, dw, cd, ku, st, sn, ki, wh, nv, rd, tl, gn, og = (
        R["wood"], R["darkwood"], R["cedar"], R["kuro"], R["steel"],
        R["stone"], R["kinari"], R["white"], R["navy"], R["red"],
        R["teal"], R["green"], R["orange"]
    )

    # Grounding shadow under locker cabinet and front bench
    cv.ground_shadow(4, 37, 45, 39)
    cv.ground_shadow(6, 44, 43, 47)

    # --- Back Unit: Class A Tall Walnut & Charcoal Locker Bank (x=3..44, y=2..37) ---
    # 7px deep 3/4 rectangular walnut top plane (y=2..8)
    cv.wood_panel(4, 3, 43, 7, wd, 4, horiz=True, seed=13)
    cv.hline(3, 44, 2, dw[0])     # back top outline
    cv.hline(4, 43, 8, cd[5])     # 1px bright front walnut cornice edge
    cv.hline(4, 43, 9, dw[0])     # 1px under-eave shadow

    # Neat Wire/Wood Towel Basket with Rolled White Towels on Top-Right (x=31..41, y=1..6)
    cv.rect(31, 4, 41, 6, dw[2])
    cv.box_outline(31, 3, 41, 6, dw[0])
    for tx in (32, 35, 38):
        cv.rect(tx, 1, tx + 2, 3, wh[6])
        cv.p(tx + 2, 2, R["coolwhite"][3])
        cv.hline(tx, tx + 2, 1, wh[5])

    # Matte-charcoal locker carcass & strictly vertical side walls (x=3..44, y=10..37)
    cv.rect(3, 10, 44, 37, ku[1])
    cv.vline(3, 2, 37, dw[0])
    cv.vline(4, 10, 36, ku[3])
    cv.vline(43, 10, 36, ku[1])
    cv.vline(44, 2, 37, dw[0])
    cv.hline(3, 44, 37, ku[0])

    # 4 Columns x 2 Tiers of Oiled Walnut Locker Doors
    cols_x = [(5, 13), (15, 22), (25, 32), (34, 42)]
    tiers_y = [(11, 23), (25, 35)]
    for c_idx, (x0, x1) in enumerate(cols_x):
        for t_idx, (y0, y1) in enumerate(tiers_y):
            cv.wood_panel(x0, y0, x1, y1, wd, 4, horiz=False, seed=c_idx * 5 + t_idx)
            # Top & left door bevel highlight + right/bottom shadow
            cv.hline(x0, x1, y0, cd[4])
            cv.vline(x0, y0, y1, wd[5])
            cv.vline(x1, y0, y1, dw[2])
            cv.hline(x0, x1, y1, dw[1])
            # 2 horizontal ventilation louver slits near top
            cv.hline(x0 + 2, x1 - 2, y0 + 2, dw[1])
            cv.hline(x0 + 2, x1 - 2, y0 + 4, dw[1])
            if t_idx == 0:
                # Silver number plate at upper-left
                cv.rect(x0 + 1, y0 + 6, x0 + 2, y0 + 7, wh[5])
                # Matte-black RFID smart lock keypad + glowing status LED
                cv.rect(x1 - 2, y0 + 6, x1 - 1, y0 + 9, ku[0])
                led = rd[4] if c_idx == 1 else tl[5]
                cv.p(x1 - 2, y0 + 7, led)
                # Orange coiled locker key wristband hanging on locker #2!
                if c_idx == 1:
                    cv.p(x1 - 1, y0 + 10, og[4])
                    cv.p(x1 - 2, y0 + 11, og[5])
                    cv.p(x1 - 1, y0 + 11, og[3])
            else:
                # Lower tier RFID lock at upper-right of lower door
                cv.rect(x1 - 2, y0 + 2, x1 - 1, y0 + 4, ku[0])
                cv.p(x1 - 2, y0 + 3, tl[5] if c_idx != 2 else rd[4])

    # --- Front Unit: Class A Cushioned Locker-Room Bench (x=6..41, y=31..45) ---
    # 5px deep 3/4 upholstered stone-cream seat cushion top (y=31..35)
    cv.rect(7, 31, 40, 35, ki[4])
    cv.hline(6, 41, 31, sn[2])    # cushion back edge against lockers
    # Tufted stitch dimples on bench cushion
    for tx in (11, 17, 23):
        cv.p(tx, 33, sn[3])
        cv.p(tx + 1, 33, ki[5])
    # 1px bright front cushion lip (y=36) + 2px walnut apron rail (y=37..38)
    cv.hline(7, 40, 36, ki[5])
    cv.hline(7, 40, 37, wd[4])
    cv.hline(6, 41, 38, dw[1])
    cv.vline(6, 31, 38, dw[1])
    cv.vline(41, 31, 38, dw[1])

    # Slatted steel under-bench shoe rack (y=42..43) + Matte-black steel square legs (y=39..45)
    cv.hline(8, 39, 42, st[3])
    cv.hline(8, 39, 43, ku[2])
    for lx in (7, 23, 39):
        cv.rect(lx, 39, lx + 1, 45, ku[2])
        cv.vline(lx, 39, 44, st[3])
        cv.p(lx, 45, ku[0])
        cv.p(lx + 1, 45, ku[0])

    # Pair of crisp White & Red Running Sneakers tucked on shoe shelf (x=11..18, y=40..43)
    for sx in (11, 15):
        cv.rect(sx, 41, sx + 2, 42, wh[6])
        cv.p(sx + 1, 41, rd[4])   # sporty red swoosh stripe
        cv.hline(sx, sx + 2, 43, wh[5])

    # --- Sporty Navy & Crimson Gym Duffel Bag + Protein Shaker on Bench (x=22..39, y=25..35) ---
    # Lime-green protein shaker bottle sitting beside duffel (x=22..24, y=28..34)
    cv.rect(22, 30, 24, 34, ku[2])
    cv.vline(22, 30, 34, st[3])
    cv.hline(22, 24, 29, gn[4])   # neon green shaker lid!
    cv.p(23, 28, gn[5])           # flip cap

    # Plump Cylindrical Navy & Crimson Duffel Bag (x=26..39, y=26..34)
    cv.rect(26, 35, 39, 35, sn[2])  # bag contact shadow on bench cushion
    cv.ellipse_fill(26, 26, 39, 34, nv[0])
    cv.rect(27, 27, 38, 33, nv[3])
    cv.hline(28, 37, 27, nv[4])     # 3/4 top cylinder highlight
    cv.hline(27, 38, 33, nv[1])
    # Crimson zippered end-cap pocket on right (x=36..39, y=27..33)
    cv.ellipse_fill(36, 27, 39, 33, rd[3])
    cv.p(37, 28, rd[5])
    cv.vline(36, 27, 33, wh[5])     # white piping seam
    # Twin white webbed carry straps wrapping over duffel
    for sx in (30, 34):
        cv.vline(sx, 26, 33, wh[6])
    cv.hline(30, 34, 25, wh[5])     # top carry handle arch

    return cv


# ==============================================================================
# 10. mo2k-c15-boxing-timer-bell (2x2 = 32x32, Form-Class B)
# Wall-mounted gym digital LED round timer glowing red '02:59' beside a
# gleaming brass boxing ring bell
# ==============================================================================
def gen_boxing_timer_bell() -> Canvas:
    cv = Canvas(2, 2)  # 32x32
    ku, st, rd, og, yl, cr, gn, wh, wd, dw, pv = (
        R["kuro"], R["steel"], R["red"], R["orange"], R["yellow"],
        R["cream"], R["green"], R["white"], R["wood"], R["darkwood"], R["pavement"]
    )

    # Subtle wall drop shadow beneath timer & gong plaque
    cv.ground_shadow(2, 25, 22, 27)
    cv.ground_shadow(23, 25, 30, 27)

    # --- Left/Main Unit: Pro Digital LED Gym Round Timer (x=1..21, y=4..25) ---
    # Class B 4px 3/4 Top Housing Depth (y=4..7) + 1px Bright Front Bezel (y=8)
    cv.rect(1, 4, 21, 7, ku[3])
    cv.hline(1, 21, 4, ku[0])
    cv.hline(2, 20, 5, st[4])     # 3/4 top metallic highlight
    cv.hline(2, 20, 8, st[5])     # 1px crisp front bezel edge

    # Matte-charcoal front housing frame (x=1..21, y=9..25)
    cv.rect(1, 9, 21, 25, ku[2])
    cv.box_outline(1, 4, 21, 25, ku[0])
    cv.vline(2, 9, 24, ku[3])

    # Deep dark recessed LED screen glass (x=2..20, y=10..22 — ZERO #000000, uses kuro[0]!)
    cv.rect(2, 10, 20, 22, ku[0])
    cv.hline(2, 20, 22, ku[1])

    # Top status indicator LEDs (y=11..12): Green "R1" round LEDs + Amber "FIGHT" + Red dot
    cv.rect(3, 11, 4, 12, gn[5])   # green ROUND LED
    cv.p(6, 11, gn[4])
    cv.rect(10, 11, 12, 11, yl[4]) # amber WORK indicator bar
    cv.p(19, 11, rd[4])            # red active dot

    # --- Crisp 7-Segment Glowing Red LED '02:59' (x=3..19, y=14..20, 3x7 per digit!) ---
    glyphs_3x7 = {
        "0": [
            "111",
            "101",
            "101",
            "101",
            "101",
            "101",
            "111",
        ],
        "2": [
            "111",
            "001",
            "001",
            "111",
            "100",
            "100",
            "111",
        ],
        "5": [
            "111",
            "100",
            "100",
            "111",
            "001",
            "001",
            "111",
        ],
        "9": [
            "111",
            "101",
            "101",
            "111",
            "001",
            "001",
            "111",
        ],
    }

    def draw_led_digit(dx: int, dy: int, ch: str) -> None:
        pat = glyphs_3x7[ch]
        for ry, row in enumerate(pat):
            for rx, bit in enumerate(row):
                if bit == "1":
                    hot = (ry in (0, 3, 6) and rx == 1)
                    cv.p(dx + rx, dy + ry, og[5] if hot else rd[4])

    # Exact coordinates with full 1px dark gap between every character:
    # x=3..5 ('0'), x=7..9 ('2'), x=11 (':'), x=13..15 ('5'), x=17..19 ('9')
    draw_led_digit(3, 14, "0")
    draw_led_digit(7, 14, "2")
    # Colon ':' at x=11
    cv.p(11, 16, og[5])
    cv.p(11, 18, og[5])
    draw_led_digit(13, 14, "5")
    draw_led_digit(17, 14, "9")

    # Bottom timer control buttons & coiled power cord stub
    cv.p(4, 24, gn[4])   # start button
    cv.p(6, 24, rd[4])   # stop/reset button
    cv.p(8, 24, yl[4])   # mode button
    cv.hline(14, 18, 24, st[4])  # speaker buzzer grille
    cv.vline(11, 26, 29, ku[1])  # coiled power lead

    # --- Right Unit: Walnut Plaque & Gleaming Brass Boxing Ring Bell (x=22..30, y=6..28) ---
    # 3px 3/4 walnut mounting backboard top (y=6..8) + plaque front (y=9..24)
    cv.rect(22, 6, 30, 8, wd[5])
    cv.hline(22, 30, 6, dw[0])
    cv.hline(23, 29, 8, R["cedar"][5])
    cv.wood_panel(23, 9, 29, 23, dw, 3, horiz=False, seed=2)
    cv.box_outline(22, 6, 30, 24, dw[0])

    # Domed 7x7 Gleaming Golden-Brass Boxing Gong Bell (x=23..29, y=10..16)
    cv.ellipse_shaded_sphere(23, 10, 29, 16, yl, (0, 1, 3, 4, 5), rib=False)
    cv.p(25, 11, cr[6])           # dazzling brass specular shine!
    cv.p(26, 13, st[6])           # center chrome mounting rivet boss!

    # Spring-loaded steel striker lever + brass hammer + braided pull lanyard cord
    cv.hline(24, 28, 18, st[4])   # spring lever arm
    cv.p(25, 17, yl[5])           # brass clapper hammer poised under gong rim!
    cv.rect(27, 18, 28, 19, st[5])
    # Hanging white/red braided pull cord + red wooden toggle grip (x=27..28, y=20..28)
    for cy in range(20, 27):
        cv.p(27, cy, wh[6] if cy % 2 == 0 else rd[4])
    cv.rect(26, 27, 28, 28, rd[3])
    cv.p(27, 27, rd[5])

    return cv


GENERATORS = [
    ("mo2k-c15-boxing-ring-cor", "C", 4, 3, gen_boxing_ring_cor),
    ("mo2k-c15-heavy-bag-stand", "C", 2, 3, gen_heavy_bag_stand),
    ("mo2k-c15-pilates-reformer", "A", 3, 2, gen_pilates_reformer),
    ("mo2k-c15-yoga-mat-cubby", "A", 3, 3, gen_yoga_mat_cubby),
    ("mo2k-c15-boulder-wall-sm", "B", 3, 3, gen_boulder_wall_sm),
    ("mo2k-c15-taekwondo-pad-rk", "A", 2, 3, gen_taekwondo_pad_rk),
    ("mo2k-c15-ballet-barre-mir", "B", 4, 3, gen_ballet_barre_mir),
    ("mo2k-c15-golf-sim-bay", "A", 4, 2, gen_golf_sim_bay),
    ("mo2k-c15-locker-gym-wood", "A", 3, 3, gen_locker_gym_wood),
    ("mo2k-c15-boxing-timer-bell", "B", 2, 2, gen_boxing_timer_bell),
]


def build_preview_4x(items_meta: list[tuple[str, str, int, int, Path]]) -> None:
    """Render a crisp true-4x nearest-neighbor QA sheet with 16px tile grid & labels."""
    cols = 5
    rows = (len(items_meta) + cols - 1) // cols
    scale = 4
    cell_w, cell_h = 300, 248
    pad = 12
    header_h = 34
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + header_h + pad), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad + 4, 10),
        "Modern Objects 2000 - c15_b02 (Boxing / Martial Arts / Pilates / Yoga / Climbing) - 4x QA Sheet",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, fcls, wt, ht, png_path) in enumerate(items_meta):
        c, r = idx % cols, idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + r * cell_h
        box_x0, box_y0 = x0 + 6, y0 + 24
        box_x1, box_y1 = x0 + cell_w - 6, y0 + cell_h - 8
        draw.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(40, 45, 58, 255), outline=(72, 80, 100, 255))

        im = Image.open(png_path).convert("RGBA")
        w_px, h_px = im.size
        short_id = item_id.replace("mo2k-c15-", "")
        label = f"{idx + 1}. {short_id} [{wt}x{ht} | {w_px}x{h_px} | Cls {fcls}]"
        draw.text((x0 + 8, y0 + 6), label, fill=(225, 232, 245, 255))

        scaled = im.resize((w_px * scale, h_px * scale), Image.NEAREST)
        px = box_x0 + ((box_x1 - box_x0) - scaled.width) // 2
        py = box_y0 + ((box_y1 - box_y0) - scaled.height) // 2

        # Draw subtle checkerboard + 16px*4 tile grid behind sprite
        tile_s = 16 * scale
        for ty in range(ht):
            for tx in range(wt):
                gx0 = px + tx * tile_s
                gy0 = py + ty * tile_s
                bg = (48, 54, 68, 255) if (tx + ty) % 2 == 0 else (43, 49, 62, 255)
                draw.rectangle([gx0, gy0, gx0 + tile_s - 1, gy0 + tile_s - 1], fill=bg, outline=(58, 65, 82, 255))

        sheet.alpha_composite(scaled, (px, py))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: it for it in catalog["batches"]["c15_b02"]["items"]}
    assert len(cat_items) == len(GENERATORS) == 10

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered_meta: list[tuple[str, str, int, int, Path]] = []

    for item_id, fcls, wt, ht, fn in GENERATORS:
        spec = cat_items[item_id]
        assert spec["w"] == wt and spec["h"] == ht, f"Size mismatch for {item_id}"
        assert spec["formClass"] == fcls, f"FormClass mismatch for {item_id}"
        cv = fn()
        assert cv.im.size == (wt * 16, ht * 16)
        out_png = PIECES_DIR / f"{item_id}.png"
        cv.save(out_png)
        rendered_meta.append((item_id, fcls, wt, ht, out_png))
        print(f"Generated {out_png.name} ({wt * 16}x{ht * 16}, Class {fcls})")

    build_preview_4x(rendered_meta)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
