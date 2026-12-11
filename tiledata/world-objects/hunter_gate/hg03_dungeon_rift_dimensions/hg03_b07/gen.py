#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b07.

World: hunter_gate
Wave: hg03_dungeon_rift_dimensions / Batch: hg03_b07
Title: 고대 유적·골렘 수호자 회랑 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             top-left directional lighting; Class D decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_t = y - y0
            dy_b = y1 - y
            ins = max(0, cut - min(dy_t, dy_b))
            self.hline(x0 + ins, x1 - ins, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def polygon(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        h, w = self.h, self.w
        snap = self.buf[:, :, 3].copy()
        for y in range(h):
            for x in range(w):
                if snap[y, x] == 0:
                    continue
                if (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or snap[y - 1, x] == 0
                    or snap[y + 1, x] == 0
                    or snap[y, x - 1] == 0
                    or snap[y, x + 1] == 0
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Ancient ruin stone & creeping moss helpers
# ---------------------------------------------------------------------------
def fill_ruin_stone(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cedar",
    light_bias: int = 0,
    seed: int = 1,
) -> None:
    """Fill a weathered carved sandstone/limestone plane lit from top-left."""
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round((n - 2) - (0.75 * fx + 0.85 * fy) * 2.4)) + light_bias
            if ((x * 7 + y * 3 + seed) % 13) == 0:
                idx += 1
            elif ((x * 5 + y * 9 + seed) % 17) == 0:
                idx -= 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def dab_moss(c: Canvas, cx: int, cy: int, rx: int, ry: int, vine_len: int = 0) -> None:
    """Paint an organic multi-tone moss pad + optional hanging vine."""
    mos = R["moss"]
    mid = R["midori"]
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            if dx * dx + dy * dy <= 1.0 + 0.15 * ((x + y) % 2):
                if dx + dy < -0.35:
                    col = mos[4]
                elif dx + dy < 0.25:
                    col = mos[3] if (x + y) % 2 == 0 else mid[4]
                else:
                    col = mos[1]
                c.px(x, y, col)
    if vine_len > 0:
        for k in range(1, vine_len + 1):
            vx = cx + (1 if k % 3 == 1 else 0)
            c.px(vx, cy + ry + k, mos[3] if k < vine_len else mos[4])
            c.px(vx + 1, cy + ry + k, mos[1])


# ---------------------------------------------------------------------------
# 1. hg-w03-run-obl — 32x64 (2x4, Class A)
# 고대 사암 룬 오벨리스크
# ---------------------------------------------------------------------------
def make_run_obl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    stn = R["stone"]
    kur = R["kuro"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]

    c.shadow_under(5, 28, 59, 62, kur[0])

    # Stepped weathered sandstone plinth (x=4..27, y=49..60)
    c.chamfer_rect(4, 53, 27, 60, 2, stn[0])
    fill_ruin_stone(c, 5, 54, 26, 59, tone="cedar", light_bias=0, seed=3)
    # Visible 3/4 plinth upper terrace (y=48..53)
    c.chamfer_rect(6, 48, 25, 53, 2, stn[0])
    fill_ruin_stone(c, 7, 49, 24, 52, tone="cedar", light_bias=2, seed=5)
    c.hline(8, 20, 49, R["cedar"][6])

    # Tall carved sandstone obelisk shaft (x=8..23, y=10..49)
    c.rect(8, 10, 23, 49, stn[0])
    fill_ruin_stone(c, 9, 11, 11, 48, tone="cedar", light_bias=2, seed=2)
    fill_ruin_stone(c, 12, 11, 19, 48, tone="cedar", light_bias=0, seed=4)
    fill_ruin_stone(c, 20, 11, 22, 48, tone="cedar", light_bias=-1, seed=8)
    c.vline(12, 11, 48, R["cedar"][6])
    c.vline(19, 11, 48, stn[1])

    # Aged bronze collar bands around shaft (y=17..19 and y=41..43)
    for by in (17, 41):
        c.outline_rect(7, by, 24, by + 2, stn[0])
        c.hline(8, 23, by + 1, cha[6])

    # Visible 3/4 Carved Pyramidion Apex (y=2..11)
    c.polygon([(15, 2), (16, 2), (23, 10), (8, 10)], stn[0])
    c.polygon([(15, 3), (15, 10), (9, 10)], R["cedar"][6])
    c.polygon([(16, 3), (22, 10), (16, 10)], R["cedar"][3])
    c.hline(8, 23, 10, cha[6])  # bronze cap trim

    # Subtle glowing Amber-Blue Arcane Glyphs carved down center face
    glyphs = [
        (22, [14, 15, 16, 17], True),
        (23, [14, 17], True),
        (24, [15, 16], True),
        (27, [14, 16, 18], False),
        (28, [15, 16, 17], False),
        (29, [16], False),
        (32, [14, 15, 16, 17], True),
        (33, [15], True),
        (34, [15, 16, 17], True),
        (37, [14, 17], False),
        (38, [15, 16], False),
    ]
    for gy, gxs, is_cyan in glyphs:
        for gx in gxs:
            c.px(gx, gy, tel[5] if is_cyan else org[5])
            c.px(gx, gy + 1, gls[4] if is_cyan else cha[5])

    # Weathered crack & moss tufts on plinth and lower shaft
    c.line(9, 26, 12, 29, stn[0])
    dab_moss(c, 8, 52, 3, 2, vine_len=3)
    dab_moss(c, 22, 47, 2, 2)

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-run-gol — 48x48 (3x3, Class A)
# 휴면 중인 고대 석조 골렘
# ---------------------------------------------------------------------------
def make_run_gol() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    kur = R["kuro"]

    c.shadow_under(4, 45, 42, 45, kur[0])

    # Half-buried ruin rubble bed around dormant golem waist (x=3..44, y=34..44)
    c.ellipse(23.5, 40.0, 20.5, 4.5, stn[1])
    for rx, ry, rw in ((5, 37, 7), (14, 39, 8), (27, 39, 8), (36, 37, 6)):
        c.outline_rect(rx, ry, rx + rw, ry + 4, stn[0])
        fill_ruin_stone(c, rx + 1, ry + 1, rx + rw - 1, ry + 3, tone="stone", light_bias=1)

    # Massive 3/4 Blocky Stone Shoulder Pauldrons (Left x=5..16, Right x=31..42, y=11..35)
    for sx0, sx1, is_left in ((5, 16, True), (31, 42, False)):
        # Visible 3/4 flat top face of pauldron (y=11..18)
        c.outline_rect(sx0, 11, sx1, 18, stn[0])
        fill_ruin_stone(c, sx0 + 1, 12, sx1 - 1, 17, tone="stone", light_bias=2 if is_left else 1)
        c.hline(sx0 + 1, sx1 - 1, 12, stn[6] if is_left else stn[5])
        # Heavy stone arm & gauntlet resting down into rubble (y=18..38)
        c.outline_rect(sx0 - 1, 18, sx1, 38, stn[0])
        fill_ruin_stone(c, sx0, 19, sx1 - 1, 37, tone="flagstone", light_bias=1 if is_left else -1)
        # Bronze elbow ring & knuckle grooves
        c.hline(sx0, sx1 - 1, 27, cha[5])
        c.hline(sx0, sx1 - 1, 28, stn[0])
        for kx in range(sx0 + 2, sx1 - 1, 3):
            c.vline(kx, 34, 37, stn[0])

    # Massive Armored Stone Torso (x=14..33, y=13..39)
    c.outline_rect(14, 13, 33, 39, stn[0])
    fill_ruin_stone(c, 15, 14, 32, 20, tone="stone", light_bias=2, seed=4)  # 3/4 upper chest shelf
    fill_ruin_stone(c, 15, 21, 32, 38, tone="stone", light_bias=0, seed=9)
    # Dormant Arcane Bronze-and-Cyan Core Ring set into chest center (x=19..28, y=22..31)
    c.ellipse(23.5, 26.5, 4.8, 4.8, stn[0])
    c.ellipse(23.5, 26.5, 3.8, 3.8, cha[5])
    c.ellipse(23.5, 26.5, 2.3, 2.3, gls[3])
    c.rect(23, 26, 24, 27, tel[5])  # faint dormant mana heartbeat

    # Sunken Blocky Stone Golem Head with 3/4 Flat Crown (x=18..29, y=4..17)
    c.outline_rect(18, 4, 29, 10, stn[0])
    fill_ruin_stone(c, 19, 5, 28, 9, tone="stone", light_bias=2)
    c.hline(19, 28, 5, stn[6])
    c.outline_rect(18, 10, 29, 17, stn[0])
    fill_ruin_stone(c, 19, 11, 28, 16, tone="flagstone", light_bias=0)
    # Recessed visor slot with faintly glowing cyan eyes
    c.rect(20, 12, 27, 14, stn[0])
    c.px(21, 13, gls[5])
    c.px(22, 13, tel[5])
    c.px(25, 13, tel[5])
    c.px(26, 13, gls[5])

    # Creeping ancient moss blanketing left shoulder, crown & rubble
    dab_moss(c, 9, 13, 4, 3, vine_len=5)
    dab_moss(c, 26, 6, 3, 2)
    dab_moss(c, 37, 20, 3, 2, vine_len=4)
    dab_moss(c, 16, 39, 3, 2)

    c.outline_silhouette(stn[0])
    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-run-ger — 48x32 (3x2, Class B)
# 회전 마력 톱니 제단
# ---------------------------------------------------------------------------
def draw_34_gear(c: Canvas, cx: float, cy: float, rx: float, ry: float, teeth: int, bronze: bool) -> None:
    """Draw a 3/4 foreshortened interlocking stone-or-bronze cogwheel with thickness."""
    stn = R["stone"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]

    ramp = cha if bronze else stn
    # Protruding radial gear teeth (with 2px vertical 3/4 thickness!)
    for i in range(teeth):
        ang = (2.0 * math.pi * i) / teeth
        tx = int(round(cx + (rx + 1.8) * math.cos(ang)))
        ty = int(round(cy + (ry + 1.1) * math.sin(ang)))
        c.rect(tx - 1, ty, tx + 1, ty + 2, stn[0])
        c.rect(tx - 1, ty - 1, tx + 1, ty + 1, ramp[5] if ty < cy else ramp[3])

    # Gear thickness shadow rim + 3/4 top wheel disc
    c.ellipse(cx, cy + 1.5, rx, ry, stn[0])
    c.ellipse(cx, cy + 0.8, rx - 0.5, ry - 0.3, ramp[2])
    c.ellipse(cx, cy, rx - 0.6, ry - 0.5, ramp[5])
    c.ellipse(cx, cy, rx - 3.0, max(1.2, ry - 1.8), stn[1])
    # Glowing cyan arcane spindle hub
    c.ellipse(cx, cy, 2.2, 1.3, cha[6])
    c.px(int(cx), int(cy), tel[5])
    c.px(int(cx) - 1, int(cy), gls[6])


def make_run_ger() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]

    c.shadow_under(3, 45, 27, 30, kur[0])

    # Low Octagonal Carved Stone Dais — 3/4 Top Mechanism Basin (x=2..45, y=6..22) + Front Plinth (y=22..28)
    c.chamfer_rect(2, 6, 45, 28, 4, stn[0])
    fill_ruin_stone(c, 4, 7, 43, 21, tone="stone", light_bias=1, seed=6)
    c.hline(6, 41, 7, stn[6])
    # Recessed dark gear basin pit inside top face (x=6..41, y=9..19)
    c.chamfer_rect(6, 9, 41, 19, 2, stn[0])
    c.rect(7, 10, 40, 18, kur[1])
    # Glowing cyan mana leyline conduit channel along pit floor
    c.hline(10, 37, 14, gls[4])
    c.hline(14, 33, 14, tel[5])

    # Two Interlocking 3/4 Stone-and-Bronze Arcane Gears inside the dais!
    draw_34_gear(c, 16.5, 13.5, 7.5, 4.0, teeth=10, bronze=True)
    draw_34_gear(c, 31.5, 14.5, 6.5, 3.5, teeth=8, bronze=False)

    # Carved front dais elevation (y=22..28) with glowing cyan rune plaques
    c.hline(3, 44, 22, stn[0])
    fill_ruin_stone(c, 3, 23, 44, 27, tone="flagstone", light_bias=0, seed=3)
    for rx in (11, 18, 25, 32):
        c.rect(rx, 24, rx + 3, 26, stn[0])
        c.hline(rx + 1, rx + 2, 25, tel[5])

    dab_moss(c, 6, 21, 2, 2)
    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-run-pil — 32x64 (2x4, Class A)
# 이끼 낀 고대 회랑 기둥
# ---------------------------------------------------------------------------
def make_run_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    stn = R["stone"]
    kin = R["kinari"]
    kur = R["kuro"]

    c.shadow_under(4, 28, 59, 62, kur[0])

    # Molded square stone plinth & torus base ring (x=5..26, y=49..60)
    c.outline_rect(5, 53, 26, 60, stn[0])
    fill_ruin_stone(c, 6, 54, 25, 59, tone="stone", light_bias=0, seed=2)
    c.outline_rect(6, 49, 25, 54, stn[0])
    fill_ruin_stone(c, 7, 50, 24, 53, tone="kinari", light_bias=1, seed=5)
    c.hline(7, 23, 50, kin[5])

    # Fallen broken stone chunk resting at bottom-right of plinth (x=22..29, y=54..60)
    c.outline_rect(22, 54, 29, 60, stn[0])
    fill_ruin_stone(c, 23, 55, 28, 59, tone="stone", light_bias=0)
    c.hline(23, 28, 55, stn[5])

    # Fluted Classical Limestone Column Shaft (x=8..23, y=12..50)
    for y in range(12, 50):
        c.px(8, y, stn[0])
        c.px(23, y, stn[0])
        for x in range(9, 23):
            # Cylindrical shading + 4 vertical flutes
            rel = x - 8
            if rel in (1, 2):
                col = kin[4]
            elif rel in (3, 4, 5):
                col = kin[5] if rel != 4 else stn[3]
            elif rel in (6, 7, 8):
                col = kin[3] if rel != 7 else stn[2]
            elif rel in (9, 10, 11):
                col = stn[3] if rel != 10 else stn[1]
            else:
                col = stn[2]
            if y in (26, 39):  # masonry drum joints
                col = stn[1]
            c.px(x, y, col)

    # Diagonal Jagged 3/4 Fractured Broken Top Cross-Section Plane! (y=6..16)
    # Clear lighter inner broken limestone core visible from 3/4 overhead
    break_pts = [(8, 12), (12, 7), (18, 6), (23, 10), (23, 15), (17, 17), (11, 16)]
    c.polygon(break_pts, stn[0])
    inner_break = [(9, 12), (12, 8), (18, 7), (22, 10), (22, 14), (17, 16), (11, 15)]
    c.polygon(inner_break, kin[4])
    c.polygon([(10, 12), (13, 8), (18, 8), (15, 13)], kin[5])
    c.px(14, 10, stn[3])
    c.px(18, 12, stn[3])

    # Lush Creeping Moss & Hanging Dark-Emerald Vines draping diagonally down shaft
    dab_moss(c, 12, 14, 4, 2, vine_len=7)
    dab_moss(c, 18, 25, 4, 3, vine_len=8)
    dab_moss(c, 11, 38, 3, 2, vine_len=5)
    dab_moss(c, 8, 52, 3, 2)

    c.outline_silhouette(stn[0])
    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-run-sar — 64x32 (4x2, Class B)
# 봉인된 고대 석관
# ---------------------------------------------------------------------------
def make_run_sar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    kin = R["kinari"]
    cha = R["cha"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    kur = R["kuro"]

    c.shadow_under(3, 61, 27, 30, kur[0])

    # Stepped Carved Limestone Tomb Plinth (x=2..61, y=22..28)
    c.outline_rect(2, 22, 61, 28, stn[0])
    fill_ruin_stone(c, 3, 23, 60, 27, tone="stone", light_bias=0, seed=4)
    c.hline(3, 60, 23, stn[5])

    # Sarcophagus Chest Front Elevation (x=5..58, y=15..24)
    c.outline_rect(5, 15, 58, 24, stn[0])
    fill_ruin_stone(c, 6, 16, 57, 23, tone="stone", light_bias=0, seed=7)
    # Recessed carved stone coffers along front wall
    for cx0, cx1 in ((9, 18), (22, 30), (33, 41), (45, 54)):
        c.outline_rect(cx0, 18, cx1, 22, stn[1])
        c.hline(cx0 + 1, cx1 - 1, 21, stn[4])

    # Broad 3/4 Beveled Relief-Carved Limestone Lid Top Plane (x=4..59, y=5..16, 12px deep!)
    c.outline_rect(4, 5, 59, 16, stn[0])
    fill_ruin_stone(c, 5, 6, 58, 14, tone="kinari", light_bias=2, seed=9)
    c.hline(5, 58, 6, kin[5])
    c.hline(5, 58, 15, stn[4])
    # Raised inner lid table & carved sleeping guardian relief motif on lid top (x=10..53, y=8..13)
    c.outline_rect(9, 7, 54, 13, stn[3])
    # Relief head (left x=12..17) & folded arms/greatsword down center of lid
    c.ellipse(14.5, 10.0, 2.8, 2.0, kin[5])
    c.hline(19, 49, 10, kin[5])
    c.hline(19, 49, 11, stn[3])
    c.vline(22, 8, 12, cha[6])  # bronze hilt crossguard

    # Bronze corner clasps
    for bx in (5, 56):
        c.rect(bx, 6, bx + 2, 8, cha[6])
        c.rect(bx, 14, bx + 2, 16, cha[5])

    # 3 Glowing Blue Arcane Rune-Seal Straps wrapping across BOTH 3/4 lid top and front wall!
    for sx in (19, 31, 43):
        # Top strap segment (y=5..15)
        c.rect(sx - 1, 5, sx + 2, 16, blu[2])
        c.rect(sx, 6, sx + 1, 15, gls[5])
        c.px(sx, 8, wht[6])
        c.px(sx + 1, 12, tel[5])
        # Front vertical strap segment (y=16..24) + bronze seal lock
        c.rect(sx - 1, 16, sx + 2, 24, blu[1])
        c.rect(sx, 16, sx + 1, 23, blu[4])
        c.rect(sx - 1, 19, sx + 2, 21, cha[6])
        c.px(sx, 20, wht[6])

    dab_moss(c, 7, 23, 3, 2)
    dab_moss(c, 54, 7, 3, 2)
    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-run-cnd — 32x48 (2x3, Class A)
# 지맥 마력 도관 기둥
# ---------------------------------------------------------------------------
def make_run_cnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]
    kur = R["kuro"]

    c.shadow_under(5, 27, 43, 46, kur[0])

    # Carved Stone-and-Bronze Base Emitter Pedestal (x=5..26, y=33..44)
    c.chamfer_rect(5, 36, 26, 44, 2, stn[0])
    fill_ruin_stone(c, 6, 37, 25, 43, tone="stone", light_bias=0, seed=4)
    # 3/4 Top Emitter Ring Plane (y=32..37)
    c.ellipse(15.5, 35.0, 9.8, 3.0, stn[0])
    c.ellipse(15.5, 35.0, 8.6, 2.2, cha[5])
    c.ellipse(15.5, 35.0, 6.2, 1.5, gls[5])

    # Twin Slender Carved Stone Side Struts supporting upper relay ring (x=6..8 and x=23..25, y=10..35)
    for sx0, bias in ((6, 1), (23, -1)):
        c.outline_rect(sx0, 10, sx0 + 2, 35, stn[0])
        c.vline(sx0 + 1, 11, 34, stn[4 + bias])
        c.hline(sx0, sx0 + 2, 22, cha[6])

    # Vertical Beam of Brilliant Cyan Leyline Light channeling through open center (x=12..19, y=10..35)
    for y in range(10, 36):
        c.px(12, y, blu[3])
        c.px(19, y, blu[3])
        c.px(13, y, gls[5])
        c.px(18, y, gls[5])
        c.px(14, y, tel[5])
        c.px(17, y, tel[5])
        c.px(15, y, wht[6])
        c.px(16, y, wht[6] if y % 2 == 0 else gls[6])

    # Orbiting cyan mana sparks around the beam
    for px_s, py_s in ((10, 17), (21, 20), (11, 27), (20, 30)):
        c.px(px_s, py_s, tel[5])
        c.px(px_s, py_s + 1, gls[4])

    # Upper Carved Stone-and-Bronze Relay Crown Ring with Visible 3/4 Top Cap (x=5..26, y=3..13)
    c.ellipse(15.5, 8.5, 10.2, 4.2, stn[0])
    c.ellipse(15.5, 9.5, 9.0, 3.2, stn[3])
    # 3/4 Top plane of upper relay ring
    c.ellipse(15.5, 6.8, 9.2, 3.0, stn[0])
    c.ellipse(15.5, 6.8, 8.0, 2.2, stn[5])
    c.ellipse(15.5, 6.8, 5.5, 1.4, cha[6])
    c.ellipse(15.5, 6.8, 3.6, 0.9, wht[6])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-run-plt — 32x32 (2x2, Class C)
# 고대 함정 압력 발판
# ---------------------------------------------------------------------------
def make_run_plt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    kin = R["kinari"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    kur = R["kuro"]

    # Recessed dark stone floor socket housing the trigger mechanism (x=3..28, y=4..28)
    c.chamfer_rect(3, 4, 28, 28, 2, kur[0])
    c.chamfer_rect(4, 5, 27, 27, 1, kur[1])

    # Slightly raised 3px front vertical elevation of stone trigger plate (x=5..26, y=22..25)
    # Visible bronze spring pins in gap underneath (y=26)
    for px_pin in (9, 15, 22):
        c.rect(px_pin, 25, px_pin + 1, 26, cha[6])
    c.outline_rect(5, 22, 26, 25, stn[0])
    c.hline(6, 25, 23, stn[3])
    c.hline(6, 25, 24, stn[2])

    # Broad 3/4 Square Carved Stone Trigger Plate Top Surface (x=5..26, y=5..22)
    c.outline_rect(5, 5, 26, 22, stn[0])
    fill_ruin_stone(c, 6, 6, 25, 21, tone="kinari", light_bias=1, seed=5)
    c.hline(6, 25, 6, kin[5])
    c.vline(6, 6, 21, kin[5])

    # Incised Glowing Rune Border around plate perimeter (x=8..23, y=8..19)
    c.outline_rect(8, 8, 23, 19, gls[4])
    for rx in (8, 13, 18, 23):
        c.px(rx, 8, tel[5])
        c.px(rx, 19, tel[5])

    # Central Bronze & Amber Trigger Medallion Relief (x=12..19, y=11..16)
    c.outline_rect(12, 11, 19, 16, cha[5])
    c.rect(13, 12, 18, 15, cha[6])
    c.rect(15, 13, 16, 14, org[5])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-run-arc — 64x48 (4x3, Class A)
# 무너진 유적 석조 아치
# ---------------------------------------------------------------------------
def make_run_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    kin = R["kinari"]
    cha = R["cha"]
    tel = R["teal"]
    gls = R["glass"]
    kur = R["kuro"]

    c.shadow_under(3, 61, 43, 46, kur[0])

    # --- Left & Right Carved Ruin Piers (x=4..16 and x=47..59, y=12..44) ---
    for px0, px1, is_left in ((4, 16, True), (47, 59, False)):
        # Stepped base plinth (y=39..44)
        c.outline_rect(px0 - 1, 39, px1 + 1, 44, stn[0])
        fill_ruin_stone(c, px0, 40, px1, 43, tone="stone", light_bias=1 if is_left else 0)
        c.hline(px0, px1, 40, stn[5])
        # Pier shaft (y=15..39)
        c.outline_rect(px0, 15, px1, 39, stn[0])
        fill_ruin_stone(c, px0 + 1, 16, px1 - 1, 38, tone="kinari", light_bias=1 if is_left else 0, seed=px0)
        # Masonry block courses
        for my in (22, 30):
            c.hline(px0 + 1, px1 - 1, my, stn[1])
            c.hline(px0 + 1, px1 - 1, my + 1, kin[5] if is_left else kin[4])
        # Faint glowing cyan corridor glyph carved on pier face
        mx = (px0 + px1) // 2
        c.vline(mx, 25, 28, tel[5])
        c.px(mx - 1, 26, gls[5])
        c.px(mx + 1, 26, gls[5])

    # --- Weathered Crumbling Lintel & 3/4 Top Entablature Plane (x=3..60, y=4..17) ---
    # 3/4 Visible stone roof deck of architrave (y=4..10)
    c.outline_rect(3, 4, 60, 10, stn[0])
    fill_ruin_stone(c, 4, 5, 59, 9, tone="kinari", light_bias=2, seed=11)
    c.hline(4, 59, 5, kin[5])
    # Front carved entablature & arch spandrels (y=10..17)
    c.outline_rect(3, 10, 60, 17, stn[0])
    fill_ruin_stone(c, 4, 11, 59, 16, tone="stone", light_bias=1, seed=8)
    c.hline(5, 58, 13, cha[5])  # aged bronze trim band
    # Curved stone corbel haunches under inner arch corners
    c.polygon([(16, 17), (23, 17), (16, 24)], stn[2])
    c.polygon([(47, 17), (40, 17), (47, 24)], stn[1])

    # Crumbling fracture notch broken out of upper-right lintel (x=36..42, y=4..13)!
    for y in range(4, 13):
        span = max(0, 4 - (y - 4) // 2)
        for x in range(39 - span, 39 + span + 1):
            c.px(x, y, None)
    # Fallen keystone block resting on floor under right pier (x=38..45, y=39..44)
    c.outline_rect(38, 39, 45, 44, stn[0])
    fill_ruin_stone(c, 39, 40, 44, 43, tone="kinari", light_bias=1)

    # Lush Creeping Ruin Moss blanketing half the arch & hanging down into doorway
    dab_moss(c, 12, 7, 6, 3, vine_len=9)
    dab_moss(c, 26, 9, 5, 3, vine_len=7)
    dab_moss(c, 52, 8, 5, 3, vine_len=8)
    dab_moss(c, 9, 34, 4, 3)
    dab_moss(c, 42, 40, 3, 2)

    c.outline_silhouette(stn[0])
    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-run-bnc — 48x32 (3x2, Class B)
# 이끼 낀 석조 유적 벤치
# ---------------------------------------------------------------------------
def make_run_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    kin = R["kinari"]
    cha = R["cha"]
    kur = R["kuro"]

    c.shadow_under(4, 45, 26, 29, kur[0])

    # Twin Carved Lion-Paw Stone Pedestal Feet (Left x=6..13, Right x=34..41, y=18..27)
    for fx0, fx1, bias in ((6, 13, 1), (34, 41, 0)):
        c.outline_rect(fx0, 18, fx1, 27, stn[0])
        fill_ruin_stone(c, fx0 + 1, 19, fx1 - 1, 26, tone="stone", light_bias=bias)
        # Carved 3-claw lion paw toes at bottom front (y=25..27)
        for tx in (fx0 + 1, fx0 + 3, fx0 + 5):
            c.rect(tx, 25, tx + 1, 26, kin[4 + bias])
            c.vline(tx + 1, 25, 27, stn[0])

    # Broad 3/4 Carved Limestone Bench Slab: Top Seat Plane (x=3..44, y=8..16) + Front Apron (y=16..20)
    c.outline_rect(3, 8, 44, 16, stn[0])
    fill_ruin_stone(c, 4, 9, 43, 15, tone="kinari", light_bias=2, seed=4)
    c.hline(4, 43, 9, kin[5])
    c.outline_rect(4, 10, 43, 14, stn[3])  # incised top border panel

    # Front carved stone bench frieze (y=16..20)
    c.outline_rect(3, 16, 44, 20, stn[0])
    fill_ruin_stone(c, 4, 17, 43, 19, tone="stone", light_bias=0, seed=6)
    for gx in range(7, 41, 4):
        c.rect(gx, 18, gx + 1, 18, cha[5])

    # Weathered diagonal crack across bench seat
    c.line(23, 9, 27, 19, stn[0])
    c.line(24, 9, 28, 19, kin[5])

    # Creeping moss cushions on top-left corner and right paw foot
    dab_moss(c, 8, 10, 4, 2, vine_len=4)
    dab_moss(c, 39, 23, 3, 2)

    c.outline_silhouette(stn[0])
    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-run-flg — 48x32 (3x2, Class D, decal=True)
# 금이 간 고대 석판 바닥 (Walkable flat decal)
# ---------------------------------------------------------------------------
def make_run_flg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    flg = R["flagstone"]
    stn = R["stone"]
    gls = R["glass"]
    mos = R["moss"]

    # Flat fitted ancient ruin flagstones arranged in irregular patch (no standing wall!)
    pavers = [
        (4, 5, 16, 13, 4),
        (18, 4, 31, 12, 3),
        (33, 6, 43, 14, 3),
        (3, 15, 14, 25, 3),
        (16, 14, 31, 26, 4),
        (33, 16, 44, 25, 2),
    ]
    for x0, y0, x1, y1, lvl in pavers:
        # Mortar bed outline around each flat paver
        c.outline_rect(x0, y0, x1, y1, flg[0])
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                col = flg[lvl]
                if (x * 5 + y * 3) % 11 == 0:
                    col = flg[min(5, lvl + 1)]
                elif (x * 7 + y * 5) % 13 == 0:
                    col = flg[max(1, lvl - 1)]
                c.px(x, y, col)
        # Subtle 1px top-left flat stone edge bevel
        c.hline(x0 + 1, x1 - 1, y0 + 1, flg[min(5, lvl + 1)])

    # Hairline cracks & faint faded cyan arcane floor inlay across center stone
    c.line(8, 7, 13, 12, flg[0])
    c.line(21, 16, 27, 24, flg[0])
    c.outline_rect(20, 17, 27, 22, gls[3])
    c.px(21, 17, gls[5])

    # Flat moss tufts growing inside flagstone mortar joints
    for mx, my in ((17, 13), (18, 13), (17, 14), (32, 15), (32, 16), (15, 20), (15, 21), (30, 13)):
        c.px(mx, my, mos[3] if (mx + my) % 2 == 0 else mos[2])
    c.px(17, 12, mos[4])
    c.px(32, 14, mos[4])

    return c


# ---------------------------------------------------------------------------
# Batch registry, strict verifier & 5x2 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-run-obl", 2, 4, "Class A", make_run_obl),
    ("hg-w03-run-gol", 3, 3, "Class A", make_run_gol),
    ("hg-w03-run-ger", 3, 2, "Class B", make_run_ger),
    ("hg-w03-run-pil", 2, 4, "Class A", make_run_pil),
    ("hg-w03-run-sar", 4, 2, "Class B", make_run_sar),
    ("hg-w03-run-cnd", 2, 3, "Class A", make_run_cnd),
    ("hg-w03-run-plt", 2, 2, "Class C", make_run_plt),
    ("hg-w03-run-arc", 4, 3, "Class A", make_run_arc),
    ("hg-w03-run-bnc", 3, 2, "Class B", make_run_bnc),
    ("hg-w03-run-flg", 3, 2, "Class D (Decal)", make_run_flg),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha values {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b07 Ancient Golem Ruin Corridor (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
