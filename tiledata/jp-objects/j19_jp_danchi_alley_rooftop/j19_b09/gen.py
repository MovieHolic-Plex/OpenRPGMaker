#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J19 batch j19_b09.

Slug: j19_jp_danchi_alley_rooftop / j19_b09
Theme: 주택가 공터(Akichi)·동네 놀이터·하천 둑길 (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (strictly locked, binary alpha, no #000000)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def _hex_to_rgba(h: str) -> RGBA:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def _load_ramps() -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = [_hex_to_rgba(hx) for hx in hexes]
        ramps[name] = cols
        for r, g, b, _ in cols:
            if (r, g, b) != (0, 0, 0):
                allowed.add((r, g, b))
    return ramps, allowed


P, ALLOWED_RGB = _load_ramps()


class Canvas:
    """Integer RGBA pixel-art canvas with inclusive coordinate helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return CLEAR

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        if xa <= xb:
            self.buf[y, xa : xb + 1] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if ya <= yb:
            self.buf[ya : yb + 1, x] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = col

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        # Strict validation prior to write
        alphas = set(np.unique(self.buf[:, :, 3]).tolist())
        assert alphas.issubset({0, 255}), f"Non-binary alpha in {path.name}: {alphas}"
        # Zero RGB on transparent pixels for clean deterministic hashes
        mask0 = self.buf[:, :, 3] == 0
        self.buf[mask0] = (0, 0, 0, 0)
        opaque = self.buf[self.buf[:, :, 3] == 255][:, :3]
        for rgb in np.unique(opaque.reshape(-1, 3), axis=0):
            t = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
            assert t != (0, 0, 0), f"Pure black #000000 forbidden in {path.name}"
            assert t in ALLOWED_RGB, f"Off-palette color {t} in {path.name}"
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_weed_tuft(
    c: Canvas,
    cx: int,
    by: int,
    *,
    wide: int = 4,
    flower: RGBA | None = None,
) -> None:
    """Clustered 2-4px Japanese vacant-lot/park grass & clover tuft."""
    fol = P["foliage"]
    lwn = P["lawn"]
    c.hline(cx - wide, cx + wide, by, fol[1])
    c.hline(cx - wide + 1, cx + wide - 1, by - 1, lwn[2])
    c.hline(cx - wide + 1, cx - 1, by - 2, lwn[4])
    c.hline(cx, cx + wide - 1, by - 2, lwn[3])
    # Leaf blades
    c.px(cx - wide, by - 1, fol[2])
    c.px(cx - wide + 2, by - 3, lwn[5])
    c.px(cx - 1, by - 3, lwn[4])
    c.px(cx + 1, by - 3, lwn[3])
    c.px(cx + wide - 2, by - 3, fol[3])
    c.px(cx, by - 4, lwn[5])
    if wide >= 4:
        c.px(cx - 3, by - 3, lwn[4])
        c.px(cx + 3, by - 2, fol[2])
    if flower is not None:
        c.px(cx - 1, by - 3, flower)


# ---------------------------------------------------------------------------
# 1. jp-j19-akichi-pipes-3 (4x3 = 64x48, Class A)
#    일본 공터(아키치) 3단 콘크리트 토관
# ---------------------------------------------------------------------------
def gen_akichi_pipes_3() -> Canvas:
    c = Canvas(64, 48)
    con = P["concrete"]
    asp = P["asphalt"]
    mos = P["moss"]
    wd = P["wood"]
    ced = P["cedar"]
    yel = P["yellow"]
    wh = P["white"]
    ink = P["ink"]

    # Ground contact shadow & weedy vacant-lot base
    c.fill_ellipse(32.5, 43.0, 27.5, 3.6, asp[0])
    c.rect(10, 41, 55, 45, asp[0])
    c.hline(12, 53, 46, asp[1])

    # Rear weeds peeking behind pipes
    draw_weed_tuft(c, 8, 39, wide=4)
    draw_weed_tuft(c, 55, 39, wide=4, flower=wh[5])

    def draw_dokkan(cx: int, mouth_cy: int, rx: int, ry: int, barrel_len: int) -> None:
        """3/4 orthographic concrete Hume pipe facing South (deep top barrel + socketed front bell)."""
        b_rx = rx - 1
        b_ry = ry - 1
        y_back = mouth_cy - barrel_len

        # Rounded rear cap + straight vertical cylinder walls (zero isometric skew)
        for y in range(y_back - b_ry, mouth_cy + 1):
            for dx in range(-b_rx, b_rx + 1):
                x = cx + dx
                if y < y_back:
                    # Rear elliptical arch cap
                    dy_back = (y - y_back) / float(b_ry)
                    if (dx / float(b_rx)) ** 2 + dy_back**2 > 1.0:
                        continue
                    is_back_edge = ((dx / float(b_rx - 0.9)) ** 2 + ((y - y_back) / float(b_ry - 0.9)) ** 2) > 1.0
                else:
                    is_back_edge = False

                # Outer vertical outline
                if abs(dx) == b_rx or is_back_edge:
                    c.px(x, y, con[0])
                    continue

                # Cylindrical top shading (light from top-left)
                nd = dx / float(b_rx)
                if nd < -0.68:
                    col = con[3]
                elif nd < -0.22:
                    col = con[6] if (y > y_back - 2 and (x + y) % 5 != 0) else con[5]
                elif nd < 0.22:
                    col = con[5] if y < mouth_cy - 5 else con[4]
                elif nd < 0.58:
                    col = con[3]
                else:
                    col = con[2] if nd < 0.80 else con[1]
                c.px(x, y, col)

        # Concrete mold seam halfway along the top barrel (curved arch line)
        y_seam = mouth_cy - (barrel_len // 2) - 1
        for dx in range(-b_rx + 2, b_rx - 1):
            arch_y = y_seam - int(round(math.sqrt(max(0.0, 1.0 - (dx / float(b_rx)) ** 2)) * 3.2))
            c.px(cx + dx, arch_y, con[2])
            if dx < 3:
                c.px(cx + dx, arch_y + 1, con[5])

        # Weathering speckles & damp moss patches on cylinder flank
        c.px(cx - 4, mouth_cy - barrel_len + 2, con[4])
        c.px(cx + 2, mouth_cy - barrel_len + 4, con[2])
        c.px(cx + b_rx - 2, mouth_cy - 6, mos[2])
        c.px(cx + b_rx - 3, mouth_cy - 5, mos[3])
        c.px(cx - b_rx + 2, mouth_cy - 5, mos[2])

        # Socketed front bell flange (slightly wider collar ring)
        # Back shoulder shadow just behind the bell lip
        for dx in range(-b_rx + 1, b_rx):
            bell_top_y = int(round(mouth_cy - ry * math.sqrt(max(0.0, 1.0 - (dx / float(rx)) ** 2))))
            c.px(cx + dx, bell_top_y - 1, con[1])

        in_rx = rx - 4
        in_ry = ry - 4
        for y in range(mouth_cy - ry - 1, mouth_cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = x - cx
                dy = y - mouth_cy
                d_out = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
                if d_out > 1.0:
                    continue
                d_out_inner = (dx / float(rx - 1.05)) ** 2 + (dy / float(ry - 1.05)) ** 2
                d_in = (dx / float(in_rx)) ** 2 + (dy / float(in_ry)) ** 2

                if d_out_inner > 1.0:
                    # Outer contour of front concrete bell
                    c.px(x, y, con[0])
                elif d_in > 1.0:
                    # Thick front concrete wall face
                    d_in_rim = (dx / float(in_rx + 1.0)) ** 2 + (dy / float(in_ry + 1.0)) ** 2
                    if d_in_rim <= 1.0:
                        # Crisp inner bore edge
                        c.px(x, y, con[1] if (dx + dy) < 0 else con[0])
                    else:
                        # Lit top-left bevel vs shaded bottom-right rim
                        ang = dx * 0.7 + dy * 0.9
                        if ang < -3.5:
                            c.px(x, y, con[6])
                        elif ang < 0.5:
                            c.px(x, y, con[5])
                        elif ang < 4.5:
                            c.px(x, y, con[4])
                        else:
                            c.px(x, y, con[3] if ang < 7.0 else con[2])
                else:
                    # Hollow interior pipe tunnel!
                    # Deep dark roof at top, curved concrete invert floor visible at bottom
                    if dy <= -1:
                        c.px(x, y, ink[0])
                    elif dy <= 1:
                        c.px(x, y, asp[0] if dx >= -1 else asp[1])
                    elif dy <= 3:
                        c.px(x, y, asp[2] if abs(dx) <= 3 else asp[1])
                    else:
                        c.px(x, y, con[2] if dx <= 1 else con[1])

    # Bottom-left and bottom-right pipes
    draw_dokkan(19, 34, rx=11, ry=9, barrel_len=11)
    draw_dokkan(44, 34, rx=11, ry=9, barrel_len=11)

    # Dark crevice occlusion & timber chock wedges under bottom pipes
    c.rect(30, 26, 33, 42, asp[0])
    # Left timber wedge chock
    c.rect(7, 40, 11, 43, wd[1])
    c.hline(8, 11, 40, ced[4])
    c.hline(8, 10, 41, ced[3])
    # Right timber wedge chock
    c.rect(52, 40, 56, 43, wd[1])
    c.hline(52, 55, 40, ced[4])
    c.hline(53, 55, 41, ced[2])

    # Cast saddle shadow from top pipe onto shoulders of the two lower pipes
    for y in range(18, 30):
        for x in range(21, 43):
            cur = c.get(x, y)
            if cur[3] == 255 and cur != con[0]:
                c.px(x, y, con[1] if y < 25 else con[2])

    # Top-center pipe resting in the pyramid saddle
    draw_dokkan(31, 20, rx=11, ry=9, barrel_len=10)

    # Extra moss & weed tufts overlapping the base
    draw_weed_tuft(c, 11, 45, wide=4, flower=yel[5])
    draw_weed_tuft(c, 31, 45, wide=4, flower=yel[4])
    draw_weed_tuft(c, 53, 45, wide=4)
    c.px(16, 42, mos[3])
    c.px(17, 43, mos[2])
    c.px(47, 42, mos[2])
    return c


# ---------------------------------------------------------------------------
# 2. jp-j19-park-eleph-sld (4x3 = 64x48, Class A)
#    동네 공원 노란 코끼리 미끄럼틀 (100% unmanned, zero face/eyes)
# ---------------------------------------------------------------------------
def gen_park_eleph_sld() -> Canvas:
    c = Canvas(64, 48)
    yel = P["yellow"]
    ora = P["orange"]
    stl = P["steel"]
    cwh = P["coolwhite"]
    brk = P["brick"]
    asp = P["asphalt"]
    con = P["concrete"]
    tl = P["teal"]

    # Ground contact shadow
    c.rect(8, 40, 23, 43, asp[0])
    c.rect(22, 42, 54, 46, asp[0])

    # Flush terracotta rubber landing cushion mat at foot of slide chute (flat ground pad)
    c.rect(25, 41, 50, 45, brk[1])
    c.rect(26, 41, 49, 44, brk[4])
    c.hline(26, 49, 41, brk[5])

    # Steel support legs under upper platform (x=11, 20, 25, 49)
    for lx, ly_bot in ((11, 40), (20, 40), (25, 38), (49, 38)):
        c.rect(lx, 14, lx + 2, ly_bot, stl[1])
        c.vline(lx + 1, 14, ly_bot - 1, stl[3])
        c.rect(lx - 1, ly_bot - 1, lx + 3, ly_bot + 1, con[3])
        c.hline(lx - 1, lx + 3, ly_bot - 1, con[5])

    # Left-rear vertical 3/4 access stair-ladder bay (x=9..21, y=7..41)
    for rx in (9, 20):
        c.rect(rx, 5, rx + 2, 41, tl[0])
        c.vline(rx + 1, 6, 40, tl[4] if rx == 9 else tl[3])
    # Top arched safety grab-bar at top of ladder
    c.hline(9, 22, 3, tl[0])
    c.hline(10, 21, 4, tl[4])
    c.vline(9, 4, 6, tl[3])
    c.vline(21, 4, 6, tl[2])

    # 6 horizontal 3/4 steps (2px lit top tread + 1px front riser)
    for sy in (14, 19, 24, 29, 34, 38):
        c.rect(11, sy, 19, sy + 1, yel[4])
        c.hline(11, 19, sy, yel[5])
        c.hline(11, 19, sy + 2, ora[2])
        c.hline(11, 19, sy + 3, tl[0])

    # Rear safety guardrail along back edge of upper platform (y=2..6, behind deck y=6..13!)
    c.rect(22, 2, 51, 6, ora[0])
    c.hline(23, 50, 3, yel[5])
    c.hline(23, 50, 4, yel[3])
    for bx in range(25, 50, 4):
        c.px(bx, 5, asp[1])
        c.px(bx + 1, 5, asp[1])

    # Raised 3/4 Top Platform Deck (x=10..51, y=6..14 -> full 7px visible flat top plane!)
    c.rect(10, 6, 51, 14, stl[0])
    c.rect(11, 7, 50, 12, stl[4])
    c.hline(11, 50, 7, stl[5])
    for py in (8, 10, 11):
        for px_i in range(13, 49, 4):
            c.px(px_i + (py % 2), py, stl[6] if py < 11 else stl[3])
    # Yellow front platform fascia
    c.hline(10, 51, 12, yel[5])
    c.hline(10, 51, 13, yel[3])
    c.hline(10, 23, 14, ora[1])

    # Wide Sloping Stainless-Steel Chute descending South (x=27..47, y=13..42)
    for y in range(13, 43):
        for x in range(27, 48):
            dx_edge = min(x - 27, 47 - x)
            cx_norm = (x - 37.0) / 10.0
            curve_dip = int(round(1.4 * (1.0 - cx_norm * cx_norm)))  # concave U-trough curve

            if y == 42:
                col = ora[0]
            elif y in (40, 41):
                # Rolled front yellow chute lip above landing pad
                col = yel[5] if y == 40 else ora[2]
            elif 35 <= y <= 39:
                # 5px horizontal bottom rollout sitting tray (3/4 flat top plane!)
                if dx_edge == 0:
                    col = stl[2]
                elif y == 39:
                    col = cwh[5]
                else:
                    col = stl[5] if (x + y) % 7 != 0 else cwh[4]
            elif 13 <= y <= 15:
                # Curved entry rollover lip from top platform into chute
                col = cwh[5] if y == 13 else (stl[4] if y == 14 else stl[2])
            else:
                # Sloping concave stainless slide bed with diagonal reflection & curved panel seams
                diag = (x - 27) + ((y - 16) // 2)
                is_seam = (y == 22 + curve_dip) or (y == 29 + curve_dip)
                if dx_edge == 0:
                    col = stl[1]
                elif dx_edge <= 2:
                    col = stl[2] if x < 37 else stl[3]
                elif is_seam:
                    col = stl[3]
                elif diag in (7, 8, 9, 17, 18):
                    col = cwh[5] if diag in (8, 17) else stl[6]
                else:
                    col = stl[5] if x <= 39 else stl[4]
            c.px(x, y, col)

    # Short front support feet under chute rollout lip (x=28..30, x=44..46, y=42..43)
    c.rect(28, 42, 30, 43, stl[1])
    c.rect(44, 42, 46, 43, stl[1])

    # Retro Painted-Yellow Elephant-Ear & Curled-Trunk Side Walls flanking chute (zero face/eyes!)
    def draw_elephant_cheek_wall(x_in: int, sign: int) -> None:
        for y in range(8, 43):
            if 10 <= y <= 23:
                # Rounded retro scalloped elephant-ear panel at upper sides
                bulge = 8 if 13 <= y <= 19 else (7 if 11 <= y <= 21 else 5)
            elif 8 <= y <= 9:
                bulge = 4
            elif 24 <= y <= 34:
                bulge = 4
            else:
                # Curled elephant-trunk tip rollout at bottom of slide (y=35..42)
                bulge = 6 if 36 <= y <= 40 else (5 if y in (35, 41) else 4)

            xa = x_in + sign * bulge if sign < 0 else x_in
            xb = x_in if sign < 0 else x_in + sign * bulge

            for x in range(xa, xb + 1):
                dist_in = abs(x - x_in)
                dist_out = bulge - dist_in
                if y == 8 or y == 42 or dist_out == 0 or dist_in == 0:
                    c.px(x, y, ora[0])
                elif y <= 10 or (dist_out == 1 and y <= 23) or (y in (35, 36) and dist_out <= 2):
                    # Thick 3/4 sunlit top rim of steel elephant ear & trunk curl
                    c.px(x, y, yel[5])
                elif 13 <= y <= 20 and 2 <= dist_in <= bulge - 2:
                    # Embossed decorative orange inner ear oval (geometric plate, NO eyes/face!)
                    c.px(x, y, ora[3] if y > 14 else ora[2])
                elif 37 <= y <= 40 and 2 <= dist_in <= 4:
                    # Trunk-curl spiral recess accent
                    c.px(x, y, ora[3] if dist_in < 4 else ora[2])
                else:
                    if sign < 0:
                        c.px(x, y, yel[4] if dist_in >= 2 else yel[3])
                    else:
                        c.px(x, y, yel[4] if dist_in <= 2 else yel[3])

            # Continuous bright top handrail highlight along inner chute cheek
            rail_x = x_in + sign * 1
            if 9 <= y <= 41:
                c.px(rail_x, y, yel[5])

    draw_elephant_cheek_wall(26, -1)
    draw_elephant_cheek_wall(48, +1)

    # Overhead teal sit-down safety bar across top chute entrance
    c.hline(25, 49, 10, tl[0])
    c.hline(25, 49, 11, tl[4])
    c.hline(26, 48, 12, tl[1])

    # Small park weeds at outer bases
    draw_weed_tuft(c, 7, 42, wide=3)
    draw_weed_tuft(c, 57, 42, wide=3)
    return c


# ---------------------------------------------------------------------------
# 3. jp-j19-park-swing-2 (4x3 = 64x48, Class A)
#    동네 공원 2인용 철제 그네 (Teal & Yellow A-frame, 2 empty plank seats)
# ---------------------------------------------------------------------------
def gen_park_swing_2() -> Canvas:
    c = Canvas(64, 48)
    tl = P["teal"]
    yel = P["yellow"]
    ora = P["orange"]
    stl = P["steel"]
    ced = P["cedar"]
    wd = P["wood"]
    tar = P["tarmac"]
    asp = P["asphalt"]
    con = P["concrete"]

    # Two flush dark rubber ground wear-mats under seats (flat ground plane, not raised boxes)
    for mx0, mx1 in ((15, 29), (34, 48)):
        c.rect(mx0, 39, mx1, 44, tar[1])
        c.rect(mx0 + 1, 39, mx1 - 1, 43, tar[3])
        c.hline(mx0 + 2, mx1 - 2, 41, tar[2])
        # Crisp cast shadow of empty swing seat in center of mat
        c.rect(mx0 + 3, 40, mx1 - 3, 42, asp[0])

    # Rear concrete footing pads (planted higher at y=34..37 for true 3/4 front/back depth!)
    for rfx in (10, 49):
        c.rect(rfx, 34, rfx + 4, 37, con[0])
        c.rect(rfx + 1, 34, rfx + 3, 35, con[4])
        c.hline(rfx + 1, rfx + 3, 36, con[2])

    # Rear A-frame legs (darker shaded teal[1..2] receding northward to y=35)
    for y in range(8, 36):
        t = (y - 8) / 27.0
        xl = int(round(9 + t * 3.0))
        c.px(xl - 1, y, tl[0])
        c.px(xl, y, tl[2])
        c.px(xl + 1, y, tl[1])
        c.px(xl + 2, y, tl[0])

        xr = int(round(54 - t * 3.0))
        c.px(xr - 1, y, tl[0])
        c.px(xr, y, tl[2])
        c.px(xr + 1, y, tl[1])
        c.px(xr + 2, y, tl[0])

    # Horizontal steel tie-brace linking front & rear leg on each side (at y=21..23)
    c.rect(8, 22, 12, 23, tl[1])
    c.hline(8, 12, 21, tl[3])
    c.rect(51, 22, 55, 23, tl[1])
    c.hline(51, 55, 21, tl[3])

    # Front concrete footing pads (planted lower at y=41..45!)
    for ffx in (5, 54):
        c.rect(ffx - 1, 43, ffx + 6, 45, asp[0])
        c.rect(ffx, 41, ffx + 5, 45, con[0])
        c.rect(ffx + 1, 41, ffx + 4, 43, con[5])
        c.hline(ffx + 1, ffx + 4, 44, con[2])

    # Front A-frame legs (brightly lit 3-4px cylindrical teal steel pipes!)
    for y in range(8, 43):
        t = (y - 8) / 34.0
        xl = int(round(9 - t * 2.0))
        c.px(xl - 1, y, tl[0])
        c.px(xl, y, tl[4])
        c.px(xl + 1, y, tl[3])
        c.px(xl + 2, y, tl[0])

        xr = int(round(54 + t * 2.0))
        c.px(xr - 1, y, tl[0])
        c.px(xr, y, tl[4])
        c.px(xr + 1, y, tl[2])
        c.px(xr + 2, y, tl[0])

    # Yellow steel base collars on front legs
    c.rect(6, 39, 9, 41, ora[1])
    c.hline(6, 9, 39, yel[4])
    c.rect(55, 39, 58, 41, ora[1])
    c.hline(55, 58, 39, yel[4])

    # Thick Top Horizontal Cylindrical Header Beam (x=6..57, y=4..9 -> 6px tall cylinder)
    c.rect(6, 4, 57, 9, tl[0])
    c.hline(7, 56, 5, tl[5])
    c.hline(7, 56, 6, tl[4])
    c.hline(7, 56, 7, tl[3])
    c.hline(7, 56, 8, tl[1])

    # Yellow end joint gussets & end caps
    for jx in (6, 54):
        c.rect(jx, 4, jx + 4, 10, ora[0])
        c.rect(jx + 1, 5, jx + 3, 8, yel[4])
        c.hline(jx + 1, jx + 3, 5, yel[5])

    # Two Empty Hanging Plank Swing Seats (x=16..28 and x=35..47)
    for sx0, sx1 in ((16, 28), (35, 47)):
        c_left = sx0 + 1
        c_right = sx1 - 1
        for cx_h in (c_left, c_right):
            c.rect(cx_h - 1, 4, cx_h + 1, 10, ora[0])
            c.vline(cx_h, 5, 9, yel[4])
            c.px(cx_h, 5, yel[5])
            for cy in range(11, 30):
                if cy % 2 == 1:
                    c.px(cx_h, cy, stl[5])
                    c.px(cx_h + 1, cy, stl[1])
                else:
                    c.px(cx_h, cy, stl[3])
                    c.px(cx_h - 1, cy, stl[1])

        # Empty Wooden Plank Seat (4px deep 3/4 top seat plane + 1px front edge + 2px thickness!)
        c.rect(sx0, 29, sx1, 35, wd[0])
        c.rect(sx0 + 1, 30, sx1 - 1, 32, ced[4])
        c.hline(sx0 + 1, sx1 - 1, 30, ced[5])
        c.px(sx0 + 4, 31, ced[3])
        c.px(sx1 - 4, 31, ced[3])
        c.hline(sx0 + 1, sx1 - 1, 33, ced[6])
        c.hline(sx0 + 1, sx1 - 1, 34, wd[2])
        for cx_h in (c_left, c_right):
            c.rect(cx_h, 29, cx_h, 32, stl[5])
            c.px(cx_h, 33, stl[3])

    draw_weed_tuft(c, 3, 44, wide=2)
    draw_weed_tuft(c, 60, 44, wide=2)
    return c


# ---------------------------------------------------------------------------
# 4. jp-j19-park-jungle-gm (4x3 = 64x48, Class A)
#    동네 공원 파란 철제 정글짐 (Stepped cubic blue & red steel-pipe lattice)
# ---------------------------------------------------------------------------
def gen_park_jungle_gm() -> Canvas:
    c = Canvas(64, 48)
    blu = P["blue"]
    red = P["red"]
    yel = P["yellow"]
    asp = P["asphalt"]
    con = P["concrete"]

    # Strict 3/4 orthographic 3D projection:
    # X main columns (4 bays): x = 8, 20, 32, 44, 56
    # Z depth planes (back -> mid -> front): z_off = 0, 6, 12 (12px deep airy 3/4 top lattice!)
    x_cols = [8, 20, 32, 44, 56]
    x_sub_top = [14, 26, 38, 50]
    z_offs = [0, 6, 12]

    # Crisp open lattice shadow on ground
    for z in z_offs:
        c.hline(7, 57, 32 + z, asp[0])
    for xc in x_cols:
        c.rect(xc - 1, 31, xc + 1, 45, asp[0])

    def h_pipe(x0: int, x1: int, y: int, ramp: list[RGBA], level: str) -> None:
        if level == "back":
            c.hline(x0, x1, y - 1, ramp[0])
            c.hline(x0, x1, y, ramp[2])
            c.hline(x0, x1, y + 1, ramp[0])
        elif level == "mid":
            c.hline(x0, x1, y - 1, ramp[0])
            c.hline(x0, x1, y, ramp[3])
            c.hline(x0, x1, y + 1, ramp[0])
        elif level == "top_roof":
            c.hline(x0, x1, y - 1, ramp[0])
            c.hline(x0, x1, y, ramp[5])
            c.hline(x0, x1, y + 1, ramp[0])
        else:  # front elevation beam (slightly thicker 4px front pipe)
            c.hline(x0, x1, y - 1, ramp[0])
            c.hline(x0, x1, y, ramp[5])
            c.hline(x0, x1, y + 1, ramp[3])
            c.hline(x0, x1, y + 2, ramp[0])

    def v_pipe(x: int, y0: int, y1: int, ramp: list[RGBA], level: str) -> None:
        if level == "back":
            c.vline(x - 1, y0, y1, ramp[0])
            c.vline(x, y0, y1, ramp[1])
            c.vline(x + 1, y0, y1, ramp[0])
        elif level == "mid":
            c.vline(x - 1, y0, y1, ramp[0])
            c.vline(x, y0, y1, ramp[3])
            c.vline(x + 1, y0, y1, ramp[0])
        elif level == "top_roof":
            c.vline(x - 1, y0, y1, ramp[0])
            c.vline(x, y0, y1, ramp[5])
            c.vline(x + 1, y0, y1, ramp[0])
        else:  # front elevation post
            c.vline(x - 1, y0, y1, ramp[0])
            c.vline(x, y0, y1, ramp[5])
            c.vline(x + 1, y0, y1, ramp[3])
            c.vline(x + 2, y0, y1, ramp[0])

    # 1) Back & Mid vertical elevation planes first (dark recessed interior climbing bars)
    for z_idx in (0, 1):
        z = z_offs[z_idx]
        lvl = "back" if z_idx == 0 else "mid"
        yg = 31 + z
        y_rung = 23 + z
        y_deck = 14 + z
        y_crown = 3 + z

        for xc in x_cols:
            pad_c = con[3] if z_idx == 0 else con[4]
            c.rect(xc - 2, yg - 1, xc + 2, yg + 1, con[0])
            c.hline(xc - 1, xc + 1, yg, pad_c)

        h_pipe(x_cols[0], x_cols[-1], y_rung, red, lvl)
        for ci, xc in enumerate(x_cols):
            v_pipe(xc, y_crown if 1 <= ci <= 3 else y_deck, yg, blu, lvl)

    # 2) Main 4-bay 3/4 Horizontal Roof Lattice Plane (y = 14..26 across x = 8..56, airy open cells!)
    for xs in (x_cols + x_sub_top):
        v_pipe(xs, 14, 26, blu, "top_roof")
    for z in (0, 6):
        h_pipe(x_cols[0], x_cols[-1], 14 + z, blu, "top_roof")

    # 3) Front Vertical Elevation Posts & Front Red Climbing Rung (z = 12 -> deck y=26, rung y=35, ground y=43)
    for xc in x_cols:
        c.rect(xc - 2, 42, xc + 3, 45, con[0])
        c.rect(xc - 1, 43, xc + 2, 44, con[5])
    h_pipe(x_cols[0], x_cols[-1], 35, red, "front")
    for ci, xc in enumerate(x_cols):
        v_pipe(xc, 15 if 1 <= ci <= 3 else 26, 43, blu, "front")
    h_pipe(x_cols[0], x_cols[-1], 26, blu, "front")

    # 4) Raised Central 2-Bay Red Tower Crown (x = 20..44: top plane y = 3..15)
    for xc in (x_cols[1], x_cols[2], x_cols[3]):
        v_pipe(xc, 3, 15, red, "back")
    for xs in (20, 26, 32, 38, 44):
        v_pipe(xs, 3, 15, red, "top_roof")
    for z in (0, 6):
        h_pipe(20, 44, 3 + z, red, "top_roof")
    for xc in (20, 32, 44):
        v_pipe(xc, 15, 26, red, "front")
    h_pipe(20, 44, 15, red, "front")

    # 5) Crisp Yellow Spherical Pipe-Knuckle Joints on front & top corners
    for xc in x_cols:
        c.rect(xc - 1, 25, xc + 1, 27, yel[4])
        c.px(xc, 26, yel[5])
        c.px(xc, 14, yel[4])
    for xc in (20, 32, 44):
        c.rect(xc - 1, 14, xc + 1, 16, yel[4])
        c.px(xc, 15, yel[5])
        c.rect(xc - 1, 2, xc + 1, 4, yel[4])
        c.px(xc, 3, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. jp-j19-park-fountain (2x3 = 32x48, Class A)
#    공원 콘크리트 음수대·손씻기 수도
# ---------------------------------------------------------------------------
def gen_park_fountain() -> Canvas:
    c = Canvas(32, 48)
    con = P["concrete"]
    tl = P["tile"]
    gls = P["glass"]
    cwh = P["coolwhite"]
    wh = P["white"]
    stl = P["steel"]
    blu = P["blue"]
    yel = P["yellow"]
    ora = P["orange"]
    asp = P["asphalt"]
    mos = P["moss"]

    # Ground contact shadow (bottom-right)
    c.rect(5, 42, 29, 46, asp[0])

    # Lower sunken concrete catch-basin & drain grate apron (x=4..27, y=34..45 -> 8px 3/4 depth)
    c.rect(4, 34, 27, 45, con[0])
    c.rect(5, 35, 26, 42, con[4])
    c.hline(5, 26, 35, con[5])
    c.hline(5, 26, 42, con[6])
    c.hline(5, 26, 43, con[3])
    c.hline(5, 26, 44, con[2])
    # Sunken drain pit & steel grate (x=7..24, y=37..41)
    c.rect(7, 37, 24, 41, stl[0])
    c.rect(8, 38, 23, 40, stl[2])
    for gx in range(9, 23, 2):
        c.vline(gx, 38, 40, stl[4])
    c.px(15, 39, gls[3])
    c.px(16, 39, gls[2])

    # Vertical Mosaic-Tiled Concrete Pillar Shaft (x=8..23, y=16..38)
    c.rect(8, 16, 23, 38, tl[0])
    for y in range(17, 38):
        for x in range(9, 23):
            is_mortar = ((x - 9) % 3 == 2) or ((y - 17) % 3 == 2)
            if x <= 18:
                if is_mortar:
                    col = tl[4]
                else:
                    col = cwh[5] if (x + y) % 4 == 0 else tl[6]
            else:
                col = tl[2] if is_mortar else tl[3]
                if x == 22:
                    col = tl[2]
            c.px(x, y, col)

    c.px(9, 37, mos[3])
    c.px(10, 37, mos[2])
    c.px(22, 37, mos[2])

    # Underside eave shadow directly beneath overhanging top drinking bowl (y=17..18)
    c.hline(9, 22, 17, tl[1])
    c.hline(9, 22, 18, tl[2])

    # Lower Front Hand-Washing Chrome/Brass Faucet (sleek T-valve & spout with crisp dark outline!)
    c.rect(14, 24, 16, 26, stl[0])
    c.hline(14, 16, 25, yel[5])     # dainty 3px brass T-handle
    c.px(15, 25, blu[4])            # cold-water blue cap
    c.rect(14, 26, 17, 29, stl[0])
    c.rect(15, 27, 16, 28, stl[5])  # chrome tap body
    c.px(15, 27, wh[6])
    c.px(15, 29, stl[5])            # downward nozzle tip
    c.px(15, 30, stl[1])
    c.px(17, 29, tl[2])             # cast shadow on tiles
    c.px(17, 30, tl[2])
    # Glistening water drop falling toward lower grate
    c.px(15, 32, gls[6])
    c.px(15, 34, wh[6])

    # Overhanging Upper Drinking Basin Head (x=5..26, y=4..16 -> 9px deep 3/4 top plane + 3px front lip!)
    c.rect(5, 4, 26, 16, con[0])
    c.px(5, 4, CLEAR)
    c.px(26, 4, CLEAR)
    c.px(6, 4, con[0])
    c.px(25, 4, con[0])

    c.rect(6, 5, 25, 12, cwh[5])
    c.hline(6, 25, 5, wh[6])
    c.vline(6, 5, 12, wh[6])
    c.vline(25, 5, 12, cwh[3])

    c.hline(6, 25, 13, wh[6])
    c.hline(6, 25, 14, cwh[4])
    c.hline(6, 25, 15, cwh[2])

    # Recessed Inner Water Bowl inside the 3/4 top plane (x=8..23, y=6..11)
    c.rect(8, 6, 23, 11, tl[2])
    c.hline(8, 23, 6, tl[1])
    c.vline(8, 6, 11, tl[1])
    c.rect(9, 7, 22, 11, tl[4])
    c.rect(10, 8, 21, 10, gls[5])
    c.hline(10, 21, 11, gls[6])

    # Central chrome drain strainer inside bowl
    c.rect(14, 9, 16, 10, stl[1])
    c.px(15, 9, stl[4])

    # Silver Chrome Bubbler Drinking Nozzle on right side of bowl (x=20..22, y=6..9)
    c.rect(20, 7, 22, 9, stl[1])
    c.px(21, 7, stl[6])
    c.px(21, 8, stl[4])
    c.px(20, 6, wh[6])
    c.px(18, 7, gls[6])
    c.px(16, 8, wh[6])

    return c


# ---------------------------------------------------------------------------
# 6. jp-j19-river-emb-str (4x3 = 64x48, Class A)
#    하천 둑길(도테) 잔디 콘크리트 계단
# ---------------------------------------------------------------------------
def gen_river_emb_str() -> Canvas:
    c = Canvas(64, 48)
    con = P["concrete"]
    stl = P["steel"]
    cwh = P["coolwhite"]
    lwn = P["lawn"]
    fol = P["foliage"]
    mos = P["moss"]
    yel = P["yellow"]
    wh = P["white"]
    asp = P["asphalt"]

    # Base ground contact shadow across toe of embankment & stairs
    c.hline(2, 61, 46, asp[0])
    c.hline(14, 49, 45, asp[0])

    # Left (x=1..13) & Right (x=50..62) Grassy Dote Embankment Flanks
    for side_x0, side_x1, is_left_flank in ((1, 13, True), (50, 62, False)):
        # Top concrete levee crown path edge (y=2..5)
        c.rect(side_x0, 2, side_x1, 5, con[0])
        c.rect(side_x0 + 1, 3, side_x1 - 1, 4, con[5])
        c.hline(side_x0 + 1, side_x1 - 1, 3, con[6])
        c.hline(side_x0 + 1, side_x1 - 1, 5, con[2])

        # Sloping lush grassy bank (y=6..40) with natural tufted outer grass silhouette!
        for y in range(6, 41):
            # Organic 1px grass tuft notch along outer edge so it doesn't look like a rigid card border
            inset = 1 if (y in (11, 12, 21, 22, 31, 32)) else 0
            xa = side_x0 + inset if is_left_flank else side_x0
            xb = side_x1 if is_left_flank else side_x1 - inset
            base_g = lwn[4] if y < 17 else (lwn[3] if y < 29 else lwn[2])
            if not is_left_flank and y > 25:
                base_g = lwn[2] if y < 34 else fol[2]
            c.hline(xa, xb, y, base_g)
            # Soft dark foliage outline pixel only on the outer grass contour
            if is_left_flank:
                c.px(xa, y, fol[1] if y < 22 else fol[0])
            else:
                c.px(xb, y, fol[1] if y < 18 else fol[0])
        c.hline(side_x0 + 1, side_x1 - 1, 6, lwn[5])

        # Structured 3-4px grass clusters & clover/dandelion accents
        clusters = [
            (3, 11, lwn[5]), (8, 13, lwn[5]), (4, 18, lwn[4]), (8, 22, mos[4]),
            (3, 25, lwn[4]), (7, 28, lwn[3]), (4, 33, fol[3]), (8, 36, fol[2]),
        ]
        for dx, cy, gcol in clusters:
            gx = side_x0 + dx
            c.hline(gx, min(side_x1 - 1, gx + 2), cy, gcol)
            c.hline(gx + 1, min(side_x1 - 1, gx + 3), cy + 1, gcol)
            c.px(gx + 1, cy + 2, fol[2])

        c.px(side_x0 + 4, 15, wh[5])
        c.px(side_x0 + 9, 20, yel[5])
        c.px(side_x0 + 6, 31, wh[5])

        # Concrete retaining toe-curb at foot of grassy bank (y=41..45)
        c.rect(side_x0, 40, side_x1, 45, con[0])
        c.hline(side_x0 + 1, side_x1 - 1, 41, con[5])
        c.hline(side_x0 + 1, side_x1 - 1, 42, con[3])
        c.hline(side_x0 + 1, side_x1 - 1, 43, con[2])
        c.hline(side_x0 + 1, side_x1 - 1, 44, con[1])

    # Stepped Concrete Cheek Walls flanking the staircase (x=14..17 and x=46..49)
    cheek_tiers = [(2, 16, 7), (15, 30, 20), (29, 45, 34)]
    for wx0, wx1, is_left in ((14, 17, True), (46, 49, False)):
        c.rect(wx0, 2, wx1, 45, con[0])
        for ty0, ty1, cap_end in cheek_tiers:
            c.rect(wx0 + 1, ty0 + 1, wx1 - 1, cap_end, con[5] if is_left else con[4])
            c.hline(wx0 + 1, wx1 - 1, ty0 + 1, con[6])
            c.hline(wx0 + 1, wx1 - 1, cap_end, con[6])
            c.rect(wx0 + 1, cap_end + 1, wx1 - 1, ty1 - 1, con[3] if is_left else con[2])
            c.hline(wx0 + 1, wx1 - 1, ty1 - 1, con[1])

    # Central Concrete Staircase (x=18..45, y=2..45)
    c.rect(18, 2, 45, 45, con[0])
    c.rect(18, 3, 45, 8, con[5])
    c.hline(18, 45, 3, con[6])
    c.hline(18, 45, 8, con[6])
    c.hline(18, 45, 9, con[2])

    for i in range(6):
        sy = 10 + i * 6
        c.rect(18, sy, 45, sy + 2, con[4] if i % 2 == 1 else con[5])
        c.hline(18, 45, sy, con[3])
        c.hline(18, 45, sy + 3, con[6])
        c.hline(18, 45, sy + 4, con[2])
        c.hline(18, 45, sy + 5, con[1])
        c.rect(18, sy, 19, sy + 3, con[3])
        if i in (2, 4, 5):
            c.px(44, sy + 4, mos[2])

    # Sleek Central Steel Pipe Handrail (x=30..32, y=1..42)
    # Cast shadow of rail & stanchions across the concrete treads to the right (x=33..35)
    for py_bot in (7, 24, 41):
        c.hline(32, 35, py_bot, con[2])
    for sy_sh in range(6, 42, 2):
        c.px(33, sy_sh, con[3])

    # Continuous brushed-stainless central handrail bar with neat bottom stanchion flange
    c.rect(30, 1, 32, 41, stl[1])
    c.vline(31, 2, 40, cwh[5])
    c.px(31, 1, stl[5])
    # Stanchion collar joints at top, middle, and bottom steps
    for jy in (7, 24, 41):
        c.hline(30, 32, jy, stl[3])
        c.px(31, jy, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. jp-j19-river-guard-m (4x2 = 64x32, Class A)
#    하천 둑길 흰 가드레일·거리 표지주
# ---------------------------------------------------------------------------
def gen_river_guard_m() -> Canvas:
    c = Canvas(64, 32)
    con = P["concrete"]
    wh = P["white"]
    cwh = P["coolwhite"]
    stl = P["steel"]
    ora = P["orange"]
    red = P["red"]
    blu = P["blue"]
    asp = P["asphalt"]
    kuro = P["kuro"]

    # Ground contact shadow under guardrail curb and marker post
    c.rect(3, 27, 48, 30, asp[0])
    c.rect(50, 27, 62, 30, asp[0])

    # --- Left: White Riverside Cycling-Path Steel Guardrail on Concrete Curb (x=2..46) ---
    # Concrete curb plinth (4px 3/4 top plane y=21..24 + 4px front curb face y=25..28)
    c.rect(2, 20, 46, 29, con[0])
    c.rect(3, 21, 45, 24, con[5])
    c.hline(3, 45, 21, con[6])
    c.hline(3, 45, 24, con[6])      # front nosing
    c.rect(3, 25, 45, 28, con[3])
    c.hline(3, 45, 28, con[2])
    # Curb expansion seams
    for sx in (17, 31):
        c.vline(sx, 21, 24, con[3])
        c.vline(sx, 25, 28, con[1])

    # Three sturdy vertical white steel posts bolted to curb top (x=7, 24, 41)
    post_xs = [7, 24, 41]
    for px_c in post_xs:
        # Steel anchor base plate on 3/4 curb top + small cast shadow rightward
        c.rect(px_c - 2, 21, px_c + 2, 23, stl[1])
        c.hline(px_c - 1, px_c + 1, 22, stl[4])
        c.hline(px_c + 2, px_c + 4, 23, con[3])
        # Vertical post shaft (y=7..22)
        c.rect(px_c - 1, 7, px_c + 2, 22, cwh[0])
        c.vline(px_c, 8, 21, wh[6])
        c.vline(px_c + 1, 8, 21, cwh[3])

    # Lower secondary horizontal white steel pipe crossbar (x=7..42, y=14..17)
    c.rect(7, 14, 42, 17, cwh[0])
    c.hline(8, 41, 15, wh[5])
    c.hline(8, 41, 16, cwh[3])

    # Intermediate vertical baluster spindles between main posts
    for bx in (13, 18, 30, 35):
        c.vline(bx, 10, 21, cwh[0])
        c.vline(bx + 1, 10, 21, wh[4])

    # Thick Top Horizontal White Pipe Rail with rounded end knuckles (x=4..44, y=6..10 -> 5px cylinder)
    c.rect(4, 6, 44, 10, cwh[0])
    c.px(4, 6, CLEAR)
    c.px(44, 6, CLEAR)
    c.px(5, 6, cwh[0])
    c.px(43, 6, cwh[0])
    c.hline(5, 43, 7, wh[6])        # bright top specular highlight
    c.hline(5, 43, 8, wh[5])        # crisp white cylinder body
    c.hline(5, 43, 9, cwh[3])       # shaded underside

    # Orange/red retro-reflective safety bands near both ends of top rail
    for rx in (8, 39):
        c.rect(rx, 7, rx + 2, 9, red[3])
        c.hline(rx, rx + 2, 7, ora[5])
        c.hline(rx, rx + 2, 8, ora[4])

    # Re-brighten post cap joints along top rail
    for px_c in post_xs:
        c.px(px_c, 7, wh[6])
        c.px(px_c + 1, 8, wh[5])

    # --- Right: Riverside Kilometer Distance Marker Post (河川距離標, x=49..61) ---
    # Concrete footing block (4px 3/4 top pad y=21..24 + front y=25..28)
    c.rect(49, 20, 61, 29, con[0])
    c.rect(50, 21, 60, 24, con[5])
    c.hline(50, 60, 21, con[6])
    c.hline(50, 60, 24, con[6])
    c.rect(50, 25, 60, 28, con[3])
    c.hline(50, 60, 28, con[2])

    # Square kilometer marker pillar (x=52..58, y=3..23)
    c.rect(52, 3, 58, 23, cwh[0])
    # 4px deep 3/4 Blue River-Ministry Top Cap (y=4..7)
    c.rect(52, 3, 58, 8, blu[0])
    c.rect(53, 4, 57, 6, blu[4])
    c.hline(53, 57, 4, blu[5])
    c.hline(53, 57, 7, blu[3])      # 1px front lip of blue cap
    # Crisp white marker shaft (y=9..22)
    c.rect(53, 9, 56, 22, wh[6])
    c.vline(57, 9, 22, cwh[3])      # shaded right column edge
    # Red distance band & dark pixel kilometer digits ("12.5k" micro-glyphs)
    c.hline(53, 57, 10, red[3])
    c.px(54, 10, red[4])
    c.px(54, 13, kuro[1])
    c.px(56, 13, kuro[1])
    c.hline(54, 56, 15, blu[2])
    c.px(54, 17, kuro[1])
    c.px(56, 17, kuro[1])
    c.px(55, 19, kuro[2])

    # Riverside clover tufts at base
    draw_weed_tuft(c, 12, 29, wide=3)
    draw_weed_tuft(c, 48, 29, wide=2)
    return c


# ---------------------------------------------------------------------------
# 8. jp-j19-akichi-fence-w (4x2 = 64x32, Class A)
#    공터 '출입금지' 목재 말뚝·쇠사슬 울타리
# ---------------------------------------------------------------------------
def gen_akichi_fence_w() -> Canvas:
    c = Canvas(64, 32)
    wd = P["wood"]
    ced = P["cedar"]
    cha = P["cha"]
    stl = P["steel"]
    wh = P["white"]
    cwh = P["coolwhite"]
    red = P["red"]
    kuro = P["kuro"]
    mos = P["moss"]
    asp = P["asphalt"]
    yel = P["yellow"]

    post_xs = [5, 20, 38, 53]  # each post 6px wide (x..x+5)

    # Ground contact shadows & dirt/weed bases under each post
    for px0 in post_xs:
        c.rect(px0 - 1, 26, px0 + 7, 29, asp[0])
    # Faint chain/sign ground shadow in center
    c.hline(11, 52, 28, asp[1])

    # Draw 4 weathered square timber posts (y=4..28)
    for idx, px0 in enumerate(post_xs):
        px1 = px0 + 5
        c.rect(px0, 4, px1, 28, wd[0])
        # 4px deep 3/4 wood end-grain top cap (y=5..7 + front bevel y=8)
        c.rect(px0 + 1, 5, px1 - 1, 7, ced[4])
        c.hline(px0 + 1, px1 - 1, 5, ced[5])
        c.px(px0 + 2, 6, wd[3])     # tree-ring heartwood pit in end grain
        c.px(px0 + 3, 6, ced[3])
        c.hline(px0 + 1, px1 - 1, 8, ced[6])  # 1px sunlit front-top wood bevel

        # Vertical weathered wood shaft (y=9..27)
        for y in range(9, 28):
            c.px(px0 + 1, y, wd[5] if (y + idx) % 5 != 0 else ced[4])
            c.px(px0 + 2, y, wd[4])
            c.px(px0 + 3, y, wd[3] if (y + idx) % 4 != 0 else wd[2])
            c.px(px0 + 4, y, wd[2] if y < 23 else wd[1])

        # Vertical weather crack & damp green moss near bottom of post
        c.vline(px0 + 2, 13, 17, wd[2])
        c.px(px0 + 1, 25, mos[3])
        c.px(px0 + 2, 26, mos[2])
        c.px(px0 + 4, 25, mos[1])

        # Iron eye-bolts on post sides at y=11 and y=19
        if idx > 0:
            c.px(px0 - 1, 11, stl[3])
            c.px(px0 - 1, 19, stl[2])
        if idx < 3:
            c.px(px1 + 1, 11, stl[4])
            c.px(px1 + 1, 19, stl[2])

    def draw_rusty_chain(xa: int, xb: int, y_end: int, sag: float) -> None:
        """Sagging rusty iron link chain with alternating lit/dark link texture."""
        span = max(1, xb - xa)
        for i, x in enumerate(range(xa, xb + 1)):
            t = (x - xa) / float(span)
            dy = int(round(4.0 * sag * t * (1.0 - t)))
            y = y_end + dy
            # Alternating chain link orientation & rust/steel tones
            if i % 2 == 0:
                c.px(x, y - 1, cha[1])
                c.px(x, y, cha[5] if i % 4 == 0 else stl[4])
                c.px(x, y + 1, cha[2])
            else:
                c.px(x, y, cha[3])
                c.px(x, y + 1, cha[0])

    # Left span (x=11..19): upper & lower sagging rusty chains
    draw_rusty_chain(11, 19, 11, 3.0)
    draw_rusty_chain(11, 19, 19, 2.2)

    # Center span (x=26..37): upper chain holding the Keep-Out placard + lower chain behind
    draw_rusty_chain(26, 37, 10, 1.6)
    draw_rusty_chain(26, 37, 20, 2.2)

    # Right span (x=44..52): upper & lower sagging rusty chains
    draw_rusty_chain(44, 52, 11, 3.0)
    draw_rusty_chain(44, 52, 19, 2.2)

    # Hanging White-and-Red Japanese "立入禁止" (Keep Out) Placard in Center Span (x=24..39, y=11..22)
    # Two small steel hanging rings attaching sign to upper chain
    c.vline(27, 10, 12, stl[5])
    c.vline(36, 10, 12, stl[5])

    # Sign plate with 2px visible 3/4 top edge + crisp white & red warning frame
    c.rect(24, 11, 39, 22, kuro[0])
    c.hline(25, 38, 12, cwh[5])     # 3/4 top thickness edge of enameled steel plate!
    c.rect(25, 13, 38, 21, wh[6])
    # Red warning header bar & red inner border
    c.hline(25, 38, 13, red[3])
    c.hline(25, 38, 14, red[4])
    c.hline(25, 38, 21, red[3])
    c.vline(25, 13, 21, red[3])
    c.vline(38, 13, 21, red[2])
    # Bold 4-character pixel glyph blocks ("立入禁止") inside white field (y=16..19)
    # Char 1
    c.hline(27, 28, 16, kuro[1])
    c.hline(27, 28, 18, kuro[1])
    c.px(27, 17, red[2])
    # Char 2
    c.px(30, 16, kuro[1])
    c.px(30, 17, kuro[1])
    c.px(31, 18, kuro[1])
    # Char 3
    c.hline(33, 34, 16, red[3])
    c.hline(33, 34, 18, kuro[1])
    c.px(33, 17, kuro[1])
    # Char 4
    c.vline(36, 16, 18, kuro[1])
    c.px(37, 18, kuro[1])
    # Subtle rust streak at bottom-right corner of placard
    c.px(37, 20, cha[5])

    # Vacant-lot weeds & dandelion tufts around post bases
    draw_weed_tuft(c, 4, 29, wide=3, flower=yel[5])
    draw_weed_tuft(c, 22, 29, wide=3)
    draw_weed_tuft(c, 42, 29, wide=3, flower=wh[5])
    draw_weed_tuft(c, 58, 29, wide=3)
    return c


# ---------------------------------------------------------------------------
# 9. jp-j19-park-clock-tw (2x4 = 32x64, Class A)
#    동네 공원 원형 시계탑 기둥
# ---------------------------------------------------------------------------
def gen_park_clock_tw() -> Canvas:
    c = Canvas(32, 64)
    mid = P["midori"]
    grn = P["green"]
    yel = P["yellow"]
    ora = P["orange"]
    wh = P["white"]
    cwh = P["coolwhite"]
    con = P["concrete"]
    stl = P["steel"]
    kuro = P["kuro"]
    red = P["red"]
    asp = P["asphalt"]

    # Ground contact shadow extending right
    c.rect(6, 58, 29, 62, asp[0])
    c.hline(8, 27, 63, asp[1])

    # Stepped Concrete Foundation Pad (x=5..26, y=52..61 -> 5px deep 3/4 top plane + 4px front face)
    c.rect(5, 52, 26, 61, con[0])
    c.px(5, 52, CLEAR)
    c.px(26, 52, CLEAR)
    c.px(6, 52, con[0])
    c.px(25, 52, con[0])
    c.rect(6, 53, 25, 56, con[5])
    c.hline(6, 25, 53, con[6])
    c.hline(6, 25, 57, con[6])      # front nosing
    c.rect(6, 58, 25, 60, con[3])
    c.hline(6, 25, 60, con[2])
    # Cast shadow of green iron base onto right half of concrete top
    c.rect(20, 54, 24, 56, con[3])

    # Fluted Verdigris-Green Cast-Iron Pedestal Base (x=9..22, y=42..55)
    # Bolted bottom octagon flange (x=9..22, y=52..55)
    c.rect(9, 52, 22, 55, mid[0])
    c.hline(10, 21, 53, mid[5])
    c.hline(10, 21, 54, mid[3])
    c.px(11, 53, stl[6])            # anchor bolts
    c.px(20, 53, stl[4])

    # Tapered fluted bell pedestal (x=10..21, y=45..52)
    c.rect(10, 45, 21, 52, mid[0])
    for y in range(46, 52):
        c.px(11, y, mid[4])
        c.px(12, y, mid[6])
        c.px(13, y, mid[3])
        c.px(14, y, mid[5])
        c.px(15, y, mid[4])
        c.px(16, y, mid[2])
        c.px(17, y, mid[4])
        c.px(18, y, mid[2])
        c.px(19, y, mid[1])
        c.px(20, y, mid[1])

    # 3/4 Molded Neck Collar Ring above pedestal (x=11..20, y=42..45)
    c.rect(11, 42, 20, 45, mid[0])
    c.hline(12, 19, 43, mid[6])
    c.hline(12, 19, 44, mid[3])

    # Slender Cylindrical Green Column Pole (x=13..18, y=24..42)
    c.rect(13, 24, 18, 42, mid[0])
    for y in range(24, 43):
        c.px(14, y, mid[5])
        c.px(15, y, mid[4])
        c.px(16, y, mid[3])
        c.px(17, y, mid[1])

    # Mid-column brass ring & tiny park plaque
    c.rect(12, 33, 19, 35, mid[0])
    c.hline(13, 18, 34, yel[4])
    c.px(14, 34, yel[5])
    c.rect(14, 37, 17, 39, yel[3])
    c.px(15, 38, ora[2])

    # Ornate Vintage Scrollwork Cross-Bracket below Clock Head (x=8..23, y=22..25)
    c.rect(10, 22, 21, 24, mid[0])
    c.hline(11, 20, 23, mid[5])
    # Left & right decorative iron scroll volutes
    for sx, col_hi in ((8, mid[5]), (22, mid[3])):
        c.rect(sx, 22, sx + 1, 25, mid[0])
        c.px(sx + (1 if sx < 15 else 0), 23, col_hi)
        c.px(sx, 25, yel[4])

    # --- Top Round Analog Clock Housing with 3/4 Cylindrical Drum Depth! ---
    # Brass spire acorn finial at top (x=14..17, y=1..4)
    c.rect(14, 1, 17, 4, ora[0])
    c.vline(15, 1, 3, yel[5])
    c.vline(16, 2, 3, yel[3])

    # 3/4 Cylindrical Green Drum Top Hood visible above/behind front bezel (y=3..11)
    c.fill_ellipse(15.5, 11.0, 9.6, 8.2, mid[0])
    for y in range(3, 12):
        for x in range(6, 26):
            if c.get(x, y) == mid[0]:
                # Keep 1px outer outline, shade curved 3/4 top hood inside
                d_in = ((x - 15.5) / 8.5) ** 2 + ((y - 11.2) / 7.1) ** 2
                if d_in <= 1.0:
                    if x < 14:
                        c.px(x, y, mid[6] if y <= 6 else mid[5])
                    elif x < 19:
                        c.px(x, y, mid[5] if y <= 6 else mid[4])
                    else:
                        c.px(x, y, mid[3] if y <= 6 else mid[2])

    # Circular Front Clock Bezel & Crisp White Analog Dial (centered at cx=15.5, cy=14.0, r=9.2)
    cx, cy = 15.5, 14.0
    for y in range(5, 24):
        for x in range(6, 26):
            r2 = (x - cx) ** 2 + (y - cy) ** 2
            r = math.sqrt(r2)
            if r > 9.3:
                continue
            elif r > 8.1:
                # Outer dark green contour
                c.px(x, y, mid[0])
            elif r > 6.9:
                # Painted verdigris green front bezel ring
                ang = (x - cx) + (y - cy)
                c.px(x, y, mid[5] if ang < -2 else (mid[4] if ang < 3 else mid[2]))
            elif r > 5.9:
                # Warm polished brass inner bezel trim
                ang = (x - cx) + (y - cy)
                c.px(x, y, yel[5] if ang < 0 else (yel[4] if ang < 4 else ora[2]))
            else:
                # Off-white clock dial face with 1px top-left sunken bezel shadow
                if (x - cx) + (y - cy) < -4.2:
                    c.px(x, y, cwh[3])
                elif abs((x - cx) + (y - cy) + 1.0) <= 0.9 and x < 16:
                    # Crisp glass highlight sheen
                    c.px(x, y, wh[6])
                else:
                    c.px(x, y, wh[5] if x >= 16 and y >= 15 else wh[6])

    # Cardinal 12 / 3 / 6 / 9 dark hour markers on white dial
    c.px(15, 9, kuro[1])
    c.px(16, 9, kuro[1])
    c.px(15, 19, kuro[1])
    c.px(16, 19, kuro[1])
    c.px(10, 14, kuro[1])
    c.px(21, 14, kuro[1])
    # Diagonal hour tick dots
    for tx, ty in ((12, 10), (19, 10), (12, 18), (19, 18)):
        c.px(tx, ty, cwh[1])

    # Crisp clock hands set to 10:10 + red/brass center pin
    c.line(15, 14, 12, 12, kuro[0])  # hour hand (10 o'clock)
    c.line(16, 14, 19, 11, kuro[0])  # minute hand (2 o'clock)
    c.px(15, 14, red[3])
    c.px(16, 14, kuro[0])

    # Tiny clover tuft at bottom-left of plinth
    draw_weed_tuft(c, 5, 61, wide=2, flower=wh[5])
    return c


# ---------------------------------------------------------------------------
# 10. jp-j19-park-chalk-dc (3x2 = 48x32, Class C)
#     공원 흙바닥 분필 땅따먹기 낙서(바닥) — flat walkable ground decal!
# ---------------------------------------------------------------------------
def gen_park_chalk_dc() -> Canvas:
    c = Canvas(48, 32)
    ear = P["earth"]
    sol = P["soil"]
    stn = P["stone"]
    lwn = P["lawn"]
    wh = P["white"]
    cwh = P["coolwhite"]
    pnk = P["pink"]
    yel = P["yellow"]
    tl = P["teal"]

    # Organic calm low-contrast packed park dirt patch (binary alpha, no dark border box!)
    for y in range(2, 30):
        for x in range(2, 46):
            # Rounded-rectangle / organic superellipse distance
            nx = (x - 23.5) / 21.2
            ny = (y - 15.5) / 13.0
            wobble = 0.05 * math.sin(x * 0.45 + y * 0.3) + 0.04 * math.cos(y * 0.7 - x * 0.2)
            d = (abs(nx) ** 2.6 + abs(ny) ** 2.6) + wobble
            if d > 1.0:
                continue

            # Calm 2-4px clustered packed earth tones (earth[1..4], low contrast!)
            cx_blk = (x // 3) * 7 + (y // 2) * 13
            if d > 0.86:
                col = ear[2] if (cx_blk % 3 != 0) else ear[1]
            else:
                v = (cx_blk + (x + y) // 2) % 5
                if v == 0:
                    col = ear[4]
                elif v in (1, 2):
                    col = ear[3]
                else:
                    col = ear[2]
            c.px(x, y, col)

    # Subtle tiny park pebbles & 2 tiny edge grass tufts (flat walkable ground detail)
    for px_i, py_i, pcol in (
        (6, 22, stn[4]), (12, 6, stn[3]), (31, 5, stn[4]),
        (41, 10, stn[3]), (17, 26, sol[2]), (35, 26, stn[4]),
    ):
        c.px(px_i, py_i, pcol)
    c.px(5, 9, lwn[3])
    c.px(6, 9, lwn[2])
    c.px(42, 21, lwn[3])
    c.px(41, 22, lwn[2])

    def chalk_stroke_box(x0: int, y0: int, x1: int, y1: int, hi: RGBA, soft: RGBA) -> None:
        """Hand-drawn dusty chalk rectangle on packed dirt (slightly broken textured strokes)."""
        for x in range(x0, x1 + 1):
            c.px(x, y0, hi if (x + y0) % 4 != 0 else soft)
            c.px(x, y1, hi if (x + y1) % 3 != 0 else soft)
        for y in range(y0, y1 + 1):
            c.px(x0, y, hi if (x0 + y) % 4 != 0 else soft)
            c.px(x1, y, hi if (x1 + y) % 3 != 0 else soft)

    # Horizontal Hopscotch Course across packed park dirt:
    # [1] -> [2]/[3] -> [4] -> [5]/[6] -> (GOAL DOME 7)
    # Square 1 (single, pastel pink chalk: x=6..12, y=12..19)
    chalk_stroke_box(6, 12, 12, 19, pnk[5], pnk[3])
    c.vline(9, 14, 17, pnk[5])      # chalk '1'

    # Squares 2 & 3 (paired vertical, sunny yellow & pastel sky-blue: x=13..19)
    chalk_stroke_box(13, 8, 19, 15, yel[5], yel[3])
    c.hline(15, 17, 10, yel[5])     # chalk '2'
    c.px(17, 11, yel[4])
    c.hline(15, 17, 12, yel[5])
    c.px(15, 13, yel[4])

    chalk_stroke_box(13, 16, 19, 23, cwh[5], cwh[3])
    c.hline(15, 17, 18, cwh[5])     # chalk '3'
    c.px(17, 19, cwh[4])
    c.hline(16, 17, 20, cwh[5])
    c.hline(15, 17, 21, cwh[4])

    # Square 4 (single, pastel mint/teal chalk: x=20..26, y=12..19)
    chalk_stroke_box(20, 12, 26, 19, tl[5], tl[3])
    c.vline(22, 14, 16, tl[4])      # chalk '4'
    c.hline(22, 24, 16, tl[5])
    c.vline(24, 14, 17, tl[5])

    # Squares 5 & 6 (paired vertical, cream-white & pastel pink: x=27..33)
    chalk_stroke_box(27, 8, 33, 15, wh[5], cwh[3])
    c.hline(29, 31, 10, wh[5])      # chalk '5'
    c.px(29, 11, cwh[4])
    c.hline(29, 31, 12, wh[5])
    c.px(31, 13, wh[4])

    chalk_stroke_box(27, 16, 33, 23, pnk[5], pnk[3])
    c.vline(29, 18, 21, pnk[4])     # chalk '6'
    c.hline(29, 31, 20, pnk[5])
    c.hline(29, 31, 21, pnk[4])

    # Semi-circular Goal Arch [7] at right end (x=34..40, y=10..21, sunny yellow chalk)
    c.vline(34, 10, 21, yel[5])
    for y in range(10, 22):
        for x in range(34, 41):
            d = ((x - 34.0) / 6.0) ** 2 + ((y - 15.5) / 5.5) ** 2
            if 0.72 <= d <= 1.12 and x >= 34:
                c.px(x, y, yel[5] if (x + y) % 3 != 0 else yel[3])
    # Tiny chalk crown/star emblem inside goal arch (no face!)
    c.hline(36, 38, 15, wh[5])
    c.px(37, 14, wh[5])
    c.px(37, 16, wh[4])

    # Cheerful geometric chalk doodles on surrounding dirt (star & 5-petal blossom, zero faces!)
    # Small chalk star top-left (x=8, y=7)
    c.px(8, 6, yel[5])
    c.hline(7, 9, 7, yel[5])
    c.px(8, 8, yel[4])
    # Small 5-petal chalk flower bottom-right (x=38, y=25)
    c.px(38, 25, yel[5])
    for fx, fy in ((38, 24), (38, 26), (37, 25), (39, 25)):
        c.px(fx, fy, pnk[5])
    # Swirl chalk spiral top-right (x=38, y=7)
    c.hline(37, 39, 6, tl[4])
    c.px(39, 7, tl[5])
    c.hline(37, 38, 8, tl[4])

    # Two tiny stubby sidewalk chalk sticks left on the dirt (x=22..25, y=24..25)
    c.hline(21, 22, 24, pnk[5])
    c.px(22, 25, sol[2])
    c.hline(24, 25, 25, tl[5])
    c.px(25, 26, sol[2])

    return c


ITEMS = [
    ("jp-j19-akichi-pipes-3", 4, 3, "A", gen_akichi_pipes_3),
    ("jp-j19-park-eleph-sld", 4, 3, "A", gen_park_eleph_sld),
    ("jp-j19-park-swing-2", 4, 3, "A", gen_park_swing_2),
    ("jp-j19-park-jungle-gm", 4, 3, "A", gen_park_jungle_gm),
    ("jp-j19-park-fountain", 2, 3, "A", gen_park_fountain),
    ("jp-j19-river-emb-str", 4, 3, "A", gen_river_emb_str),
    ("jp-j19-river-guard-m", 4, 2, "A", gen_river_guard_m),
    ("jp-j19-akichi-fence-w", 4, 2, "A", gen_akichi_fence_w),
    ("jp-j19-park-clock-tw", 2, 4, "A", gen_park_clock_tw),
    ("jp-j19-park-chalk-dc", 3, 2, "C", gen_park_chalk_dc),
]


def build_preview_4x(paths: list[Path]) -> Path:
    """Render true 4x nearest-neighbor + 1x inset QA contact sheet to preview_4x.png."""
    cols = 5
    rows = (len(paths) + cols - 1) // cols
    cell_w, cell_h = 300, 300
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(paths):
        col_i, row_i = idx % cols, idx // cols
        x0, y0 = col_i * cell_w, row_i * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(40, 45, 58, 255),
            outline=(72, 80, 98, 255),
        )
        # Subtle checkerboard stage background inside card
        for cy in range(y0 + 28, y0 + cell_h - 10, 16):
            for cx in range(x0 + 10, x0 + cell_w - 10, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, x0 + cell_w - 11), min(cy + 15, y0 + cell_h - 11)],
                        fill=(46, 52, 66, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(232, 236, 246, 255))

        # True 4x nearest-neighbor render
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 30 + ((cell_h - 42) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of card
        ix1 = x0 + cell_w - 10
        iy0 = y0 + 28
        ix0 = ix1 - (w + 8)
        iy1 = iy0 + (h + 8)
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(24, 28, 36, 255), outline=(105, 118, 145, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for item_id, tw, th, _fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (tw * 16, th * 16), (
            f"Dimension mismatch for {item_id}: got {canvas.w}x{canvas.h}, expected {tw*16}x{th*16}"
        )
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        written.append(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(written)
    print(f"Wrote QA preview: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
