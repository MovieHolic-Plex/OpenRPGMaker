#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b08.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b08
Title: 야생 몬스터 야영지 뼈토템·해골바리케이드·전리품 상자 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left lighting)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wf-w01-mob-tot (2x4 = 32x64, formClass C)
# Wild frontier goblin-camp totem pole lashed with horned beast skull, feathers, and tattered red cloth.
# ---------------------------------------------------------------------------
def make_mob_tot() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    sr = R["straw"]
    rd = R["red"]
    mp = R["maple"]
    st = R["stone"]
    tl = R["teal"]

    # Base mound of stones, packed dirt & small bone offerings (x=6..25, y=52..60)
    c.ellipse(15.5, 57, 9.5, 3.2, R["soil"][2])
    c.ellipse(10, 56, 3.2, 2.0, st[3])
    c.ellipse(21, 56, 3.5, 2.2, st[4])
    c.hline(12, 18, 58, cr[5])  # Offering bone at base

    # Crooked gnarled dark-timber totem pole trunk (y=12..56)
    for y in range(12, 57):
        sway = int(round(1.0 * math.sin((y - 12) / 9.0)))
        x0 = 13 + sway
        x1 = 18 + sway
        c.hline(x0, x1, y, wd[3])
        c.px(x0, y, cd[4])
        c.px(x0 + 1, y, wd[4])
        c.px(x1, y, dw[2])

    # Horizontal giant femur-bone crossarm lashed across pole (x=5..26, y=24..27)
    c.rect(5, 25, 26, 26, cr[4])
    c.hline(5, 26, 25, cr[5])
    c.ellipse(5, 25.5, 1.8, 2.0, cr[5])
    c.ellipse(26, 25.5, 1.8, 2.0, cr[4])

    # Tattered crimson war-cloth banners hanging from left & right crossarm ends (y=27..45)
    c.poly([(6, 27), (10, 27), (10, 41), (8, 45), (6, 42)], rd[3])
    c.vline(7, 27, 42, rd[4])
    c.vline(9, 28, 40, mp[2])
    c.px(8, 34, R["yellow"][4])  # Tribal yellow stripe

    c.poly([(21, 27), (25, 27), (25, 42), (23, 39), (21, 44)], rd[2])
    c.vline(22, 27, 41, rd[3])
    c.px(23, 33, R["yellow"][4])

    # Crisscross rawhide & hemp rope lashings around pole waist & crossarm
    for ly in (24, 26, 28, 36, 38, 47):
        c.hline(13, 18, ly, sr[4])
    # Hanging bone-fang necklace charms mid-pole
    for fx in (12, 15, 19):
        c.vline(fx, 39, 41, cr[5])

    # Wild teal-and-white hawk feathers radiating above crossarm (y=16..23)
    c.line(12, 22, 5, 17, tl[4])
    c.line(12, 21, 6, 16, cr[6])
    c.line(19, 22, 26, 17, tl[3])
    c.line(19, 21, 25, 16, rd[4])

    # Sweeping curved horned beast skull mounted at top of totem (y=4..22)
    # Left & right sweeping bull/ram horns
    horn_l = [(11, 12), (8, 12), (5, 10), (4, 7), (6, 4), (8, 5)]
    horn_r = [(20, 12), (23, 12), (26, 10), (27, 7), (25, 4), (23, 5)]
    for i in range(len(horn_l) - 1):
        c.line(horn_l[i][0], horn_l[i][1], horn_l[i + 1][0], horn_l[i + 1][1], sr[4])
        c.line(horn_r[i][0], horn_r[i][1], horn_r[i + 1][0], horn_r[i + 1][1], sr[3])
    c.px(6, 4, cr[6])
    c.px(25, 4, cr[5])

    # Bleached beast cranium, cheekbones & snout fangs (x=11..20, y=9..22)
    c.ellipse(15.5, 13, 4.8, 3.8, cr[5])
    c.hline(12, 19, 10, cr[6])
    c.poly([(12, 15), (19, 15), (18, 21), (13, 21)], cr[4])
    c.vline(14, 15, 20, cr[5])
    # Red war-paint forehead mark
    c.vline(15, 10, 12, rd[4])
    c.vline(16, 10, 12, rd[3])
    # Hollow dark eye sockets & nasal cavity
    c.rect(12, 13, 13, 14, dw[0])
    c.rect(18, 13, 19, 14, dw[0])
    c.vline(15, 18, 20, dw[1])
    c.px(13, 22, cr[6])
    c.px(18, 22, cr[6])

    c.shadow_under(7, 24, 60, 61, st[1])
    c.outline_silhouette(dw[0])

    # Post-outline eerie glowing amber-orange totem eye sparks
    c.px(13, 14, R["orange"][5])
    c.px(18, 14, R["orange"][5])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-mob-bar (3x2 = 48x32, formClass B)
# Jagged spiked-branch monster camp barricade reinforced with looted dented shields and bones.
# ---------------------------------------------------------------------------
def make_mob_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    sr = R["straw"]
    rd = R["red"]
    bl = R["blue"]
    sl = R["steel"]

    # Rear diagonal brace legs (3/4 depth behind stakes)
    for rx in (9, 22, 36):
        c.line(rx, 13, rx + 3, 24, dw[2])

    # Seven jagged sharpened timber stakes thrusting upward & forward across barricade
    stakes = [
        (7, 27, 4, 6),
        (13, 28, 11, 4),
        (19, 28, 18, 5),
        (24, 28, 24, 3),
        (30, 28, 31, 5),
        (35, 28, 37, 4),
        (40, 27, 43, 7),
    ]
    for bx, by, tx, ty in stakes:
        c.line(bx, by, tx, ty + 3, wd[3])
        c.line(bx - 1, by, tx - 1, ty + 3, cd[4])
        c.line(bx + 1, by, tx + 1, ty + 4, dw[2])
        # Freshly whittled sharp pale wood spear-tips
        c.line(tx - 1, ty + 3, tx, ty, cr[4])
        c.line(tx, ty + 3, tx, ty, cr[5])

    # Twin horizontal lashed cross-logs binding the stakes (y=15..17 and y=22..24)
    c.rect(4, 15, 43, 17, wd[4])
    c.hline(4, 43, 15, cd[5])
    c.rect(5, 22, 42, 24, wd[3])
    for lx in (8, 14, 20, 25, 31, 37):
        c.rect(lx - 1, 15, lx, 17, sr[4])

    # Left-center looted dented crimson round buckler shield (cx=15, cy=19, r=4.8)
    c.ellipse(15, 19, 4.8, 4.8, sl[2])
    c.ellipse(15, 19, 3.6, 3.6, rd[3])
    c.px(13, 17, rd[4])
    c.rect(14, 18, 16, 20, sl[4])  # Iron shield boss
    c.line(13, 21, 17, 17, dw[1])   # Battle slash dent

    # Right-center looted battered blue knight kite-shield (x=29..36, y=14..24)
    c.poly([(29, 14), (36, 14), (35, 20), (32, 24), (30, 20)], sl[3])
    c.poly([(30, 15), (35, 15), (34, 19), (32, 22), (31, 19)], bl[3])
    c.vline(32, 15, 21, R["yellow"][4])
    c.hline(30, 34, 18, R["yellow"][4])

    # Lashed beast jawbone / skull trophy in center (x=21..26, y=13..20)
    c.ellipse(23.5, 16, 2.5, 2.5, cr[5])
    c.px(22, 16, dw[0])
    c.px(25, 16, dw[0])
    c.px(23, 19, cr[6])
    c.px(24, 19, cr[6])

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-mob-twr (3x4 = 48x64, formClass C)
# Rickety crooked-timber monster lookout platform perched on lashed logs with lookout horn.
# ---------------------------------------------------------------------------
def make_mob_twr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    sr = R["straw"]
    rd = R["red"]
    cr = R["cream"]
    yl = R["yellow"]

    # Rear two crooked stilt legs & X-bracing (3/4 depth, y=24..54)
    c.line(13, 24, 11, 54, dw[3])
    c.line(14, 24, 12, 54, wd[2])
    c.line(34, 24, 36, 54, dw[3])
    c.line(33, 24, 35, 54, wd[2])
    c.line(12, 30, 35, 48, dw[2])
    c.line(35, 30, 12, 48, dw[2])

    # Front two heavy splayed log stilt legs (y=26..59)
    c.line(10, 26, 7, 59, cd[4])
    c.line(11, 26, 8, 59, wd[4])
    c.line(12, 26, 9, 59, wd[2])

    c.line(37, 26, 40, 59, cd[3])
    c.line(36, 26, 39, 59, wd[3])
    c.line(35, 26, 38, 59, dw[2])

    # Front X-brace poles & rope lashing knots
    c.line(9, 34, 38, 52, wd[3])
    c.line(38, 34, 9, 52, cd[4])
    c.rect(23, 42, 25, 44, sr[4])

    # Tattered crimson goblin war-banner hanging beneath platform apron (x=25..32, y=27..39)
    c.poly([(25, 27), (32, 27), (31, 37), (28, 34), (26, 39)], rd[3])
    c.vline(26, 27, 36, rd[4])
    c.px(28, 30, cr[5])
    c.px(29, 31, cr[5])

    # Rickety lashed-rung wooden ladder leaning up front-left (x=13..20, y=26..60)
    c.line(15, 26, 12, 60, cd[5])
    c.line(20, 26, 17, 60, wd[4])
    for step in range(7):
        ly = 30 + step * 4
        lx = 15 - int(round(3 * step / 6.0))
        c.line(lx, ly, lx + 5, ly + (step % 2 - 1), sr[4] if step % 2 == 0 else cd[4])

    # Rear spiked railing behind lookout platform deck (y=8..17)
    for sx in range(9, 39, 4):
        top_y = 8 + (sx % 3)
        c.vline(sx, top_y, 17, wd[3])
        c.px(sx, top_y, cr[4])
    c.hline(8, 39, 13, wd[2])

    # 3/4 Slatted crooked-plank lookout deck (y=16..26)
    c.poly([(9, 16), (38, 16), (41, 24), (6, 24)], cd[4])
    for py in (18, 21):
        c.hline(8, 39, py, fw[3])
    c.rect(6, 25, 41, 27, wd[3])
    c.hline(6, 41, 24, cd[5])

    # Front jagged palisade stakes & horned skull mounted over ladder gap (y=13..25)
    for sx in (7, 10, 23, 27, 31, 35, 39):
        top_y = 12 + (sx % 3)
        c.rect(sx, top_y + 1, sx + 1, 25, wd[4])
        c.vline(sx, top_y + 1, 25, cd[5])
        c.px(sx, top_y, cr[5])
    c.hline(6, 12, 19, sr[4])
    c.hline(22, 40, 19, sr[4])

    # Beast skull emblem nailed to front parapet (x=27..31, y=18..23)
    c.ellipse(29, 20, 2.2, 2.0, cr[5])
    c.px(28, 20, dw[0])
    c.px(30, 20, dw[0])

    # Oversized curved bronze-and-bone alarm warhorn on forked post at right of deck (x=33..43, y=4..17)
    c.vline(36, 9, 18, wd[4])
    # Sweeping curved horn bell opening up-right
    c.poly([(33, 10), (38, 9), (42, 5), (43, 9), (38, 12)], sr[4])
    c.line(34, 10, 41, 6, cr[5])
    c.ellipse(42.5, 7, 1.5, 2.5, yl[4])  # Brass horn rim
    c.px(43, 7, dw[1])

    c.shadow_under(6, 19, 60, 61, R["stone"][1])
    c.shadow_under(35, 41, 59, 60, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-mob-pit (3x2 = 48x32, formClass B)
# Wide scorched bone-rimmed monster camp firepit roasting a massive drumstick over fierce flames.
# ---------------------------------------------------------------------------
def make_mob_pit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pv = R["pavement"]
    ap = R["asphalt"]
    cr = R["cream"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    rt = R["rooftile"]
    br = R["brick"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]

    # Scorched stone & bone-ribbed oval firepit basin (cx=23.5, cy=22, rx=16.5, ry=6)
    c.ellipse(23.5, 22.5, 16.5, 5.8, pv[2])
    c.ellipse(23.5, 22.5, 13.8, 4.2, ap[1])  # Charred ash & coal bed
    c.ellipse(23.5, 22.5, 10.5, 2.8, rd[2])  # Glowing coal core

    # Ring of scorched rocks & curved white beast rib-bones around perimeter
    pit_stones = [(9, 22), (13, 26), (20, 27), (27, 27), (34, 26), (38, 22), (14, 18), (33, 18)]
    for sx, sy in pit_stones:
        c.ellipse(sx, sy, 2.5, 1.6, pv[3])
        c.px(sx - 1, sy - 1, pv[4])
    # Curved white rib-bones jutting from pit rim
    for bx, dir_x in ((11, -1), (17, -1), (30, 1), (36, 1)):
        c.line(bx, 25, bx + dir_x, 21, cr[4])
        c.px(bx + dir_x, 20, cr[6])

    # Charred split logs & leaping campfire flame tongues under spit
    c.line(15, 24, 30, 21, dw[2])
    c.line(17, 21, 31, 24, dw[1])
    c.poly([(16, 23), (19, 15), (22, 23)], rd[3])
    c.poly([(20, 24), (24, 14), (28, 24)], og[3])
    c.poly([(25, 23), (28, 15), (31, 23)], rd[4])
    c.poly([(21, 23), (24, 16), (27, 23)], og[4])

    # Left & right Y-forked wooden spit supports (x=6, 41, y=9..24) + horizontal roasting pole
    for px0 in (6, 41):
        c.rect(px0, 12, px0 + 1, 24, wd[3])
        c.vline(px0, 12, 24, cd[4])
        c.px(px0 - 1, 10, cd[5])
        c.px(px0 - 1, 11, wd[4])
        c.px(px0 + 2, 10, wd[4])
        c.px(px0 + 2, 11, wd[3])
    c.hline(6, 41, 11, cd[4])
    c.hline(6, 41, 12, wd[2])

    # Massive sizzling glazed monster meat drumstick skewered on spit (x=13..33, y=5..16)
    # Thick white marrow joint bone protruding on left (x=12..17, y=9..12)
    c.rect(13, 10, 17, 11, cr[5])
    c.ellipse(12.5, 9.5, 1.5, 1.5, cr[6])
    c.ellipse(12.5, 12.0, 1.5, 1.5, cr[4])
    # Plump tapered meat haunch (wider on right x=17..33, y=5..16)
    c.ellipse(25.5, 10.5, 8.0, 5.2, br[2])
    c.ellipse(25.0, 10.0, 7.2, 4.4, rt[3])
    c.ellipse(24.5, 9.0, 5.8, 3.2, rt[4])
    c.ellipse(23.5, 8.0, 4.0, 2.0, og[4])
    # Grill sear marks across haunch
    for gx in (21, 25, 29):
        c.line(gx, 7, gx + 1, 13, br[1])

    c.shadow_under(6, 41, 28, 29, pv[0])
    c.outline_silhouette(dw[0])

    # Post-outline fierce blazing flames, embers & sizzling meat glaze highlights
    for fx, fy, fcol in (
        (23, 21, yl[5]), (24, 20, R["white"][6]), (24, 18, yl[5]), (22, 19, og[5]),
        (19, 20, yl[4]), (28, 20, yl[4]), (21, 22, og[5]), (26, 22, og[5]),
        (18, 23, rd[4]), (29, 23, og[4]), (23, 7, yl[5]), (25, 8, rt[5]),
    ):
        c.px(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-mob-chs (2x2 = 32x32, formClass B)
# Heavy iron-studded monster-camp loot chest sealed with a glowing amber skull padlock.
# ---------------------------------------------------------------------------
def make_mob_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    mp = R["maple"]
    sl = R["steel"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]

    # Curved white horn/fang finials jutting from top rear corners of boss chest
    c.poly([(4, 9), (7, 9), (3, 5)], cr[5])
    c.poly([(24, 9), (27, 9), (28, 5)], cr[4])

    # 3/4 Heavy vaulted crimson-stained darkwood lid (y=7..15)
    c.poly([(6, 7), (25, 7), (28, 15), (3, 15)], mp[2])
    c.hline(6, 25, 7, mp[4])
    c.hline(5, 26, 9, mp[3])
    c.hline(4, 27, 12, dw[3])
    c.hline(3, 28, 15, sl[3])

    # Front vertical chest body (x=4..27, y=16..27)
    c.rect(4, 16, 27, 27, dw[2])
    c.rect(6, 17, 25, 25, mp[1])
    c.hline(4, 27, 16, dw[0])

    # Thick forged dark-steel bands, corner claws & iron studs
    for sx0, sx1 in ((4, 5), (9, 10), (21, 22), (26, 27)):
        c.rect(sx0, 8, sx1, 27, sl[1])
        c.vline(sx0, 8, 27, sl[3])
    c.hline(4, 27, 26, sl[2])
    c.rect(3, 26, 6, 28, sl[2])
    c.rect(25, 26, 28, 28, sl[2])
    # Protruding steel spikes/rivets along straps
    for rx, ry in ((5, 11), (10, 11), (21, 11), (26, 11), (5, 21), (26, 21)):
        c.px(rx, ry, sl[5])

    # Oversized golden-bone skull padlock sealing the chest center (cx=15.5, cy=18)
    c.hline(14, 17, 13, sl[4])  # Padlock shackle
    c.ellipse(15.5, 17.5, 4.0, 3.6, yl[2])
    c.ellipse(15.5, 17.0, 3.3, 2.8, cr[4])
    c.hline(14, 17, 15, cr[5])
    c.rect(14, 20, 17, 21, cr[3])  # Skull teeth jaw

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline glowing amber-gold skull eye sockets & magic seal core
    c.px(14, 17, yl[5])
    c.px(17, 17, yl[5])
    c.px(14, 18, og[5])
    c.px(17, 18, og[5])
    c.px(15, 20, og[4])
    c.px(16, 20, og[4])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-mob-rck (2x2 = 32x32, formClass B)
# Rough bone-and-timber camp weapon rack holding spiked clubs, stone axes, and crude bucklers.
# ---------------------------------------------------------------------------
def make_mob_rck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    pv = R["pavement"]
    sl = R["steel"]
    rd = R["red"]
    sr = R["straw"]

    # Timber & bone A-frame rack base + horizontal femur-bone weapon bar (x=4..27, y=10..28)
    c.poly([(5, 25), (26, 25), (27, 27), (4, 27)], wd[3])
    c.line(6, 11, 4, 27, cd[4])
    c.line(7, 11, 5, 27, wd[3])
    c.line(25, 11, 27, 27, cd[3])
    c.line(24, 11, 26, 27, wd[2])
    # Femur-bone crossbar at y=13..14
    c.hline(5, 26, 13, cr[5])
    c.hline(5, 26, 14, cr[3])
    c.rect(5, 12, 7, 14, sr[4])
    c.rect(24, 12, 26, 14, sr[4])

    # Weapon 1 (Left x=8..11, y=4..25): Heavy knotted goblin war-club studded with iron spikes
    c.vline(9, 12, 25, wd[4])
    c.ellipse(9.5, 8.5, 2.2, 4.5, wd[4])
    c.vline(9, 5, 12, cd[5])
    for sx, sy in ((7, 6), (12, 7), (7, 10), (12, 10), (9, 4)):
        c.px(sx, sy, sl[5])

    # Weapon 2 (Center x=14..18, y=4..25): Chipped dark-stone battleaxe on bone haft
    c.vline(15, 5, 25, cr[4])
    c.vline(16, 5, 25, cr[3])
    c.poly([(16, 6), (20, 4), (21, 8), (19, 11), (16, 9)], pv[3])
    c.line(20, 5, 21, 8, pv[5])  # Sharp chipped flint edge
    c.poly([(15, 6), (12, 5), (12, 9), (15, 8)], pv[2])
    c.rect(15, 7, 16, 8, rd[3])  # Red sinew binding

    # Weapon 3 (Right x=22..24, y=3..25): Barbed bone-tipped monster spear with red feather
    c.vline(22, 8, 25, wd[4])
    c.poly([(22, 2), (24, 7), (22, 8), (20, 7)], cr[5])
    c.vline(22, 3, 7, cr[6])
    c.hline(20, 21, 9, rd[4])

    # Crude spiked hide-and-wood buckler leaning at front-right base (cx=22, cy=22, r=5)
    c.ellipse(22, 22, 4.8, 4.8, wd[3])
    c.ellipse(22, 22, 3.6, 3.6, R["rooftile"][3])
    c.line(19, 20, 25, 24, sr[4])  # Rawhide cross-stitch
    c.rect(21, 21, 23, 23, sl[3])
    c.px(22, 22, sl[6])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-mob-tnt (3x3 = 48x48, formClass B)
# Patched brown-and-crimson animal-hide frontier bandit yurt tent topped with bone spikes.
# ---------------------------------------------------------------------------
def make_mob_tnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    sl_r = R["soil"]
    dw = R["darkwood"]
    rd = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    sr = R["straw"]

    # Crossed bone & wooden tent poles protruding out of top smoke hole (x=17..30, y=2..10)
    c.line(18, 3, 24, 10, cr[5])
    c.line(29, 3, 23, 10, cr[4])
    c.line(21, 2, 24, 9, cd[4])
    c.line(26, 2, 23, 9, wd[3])

    # Domed conical 3/4 patchwork animal-hide yurt body (y=9..42)
    for y in range(9, 43):
        t = (y - 9) / 33.0
        half_w = 5.5 + 13.5 * (t ** 0.78)
        xl = int(round(23.5 - half_w))
        xr = int(round(23.5 + half_w))
        for x in range(xl, xr + 1):
            nx = (x - 23.5) / max(1.0, half_w)
            # Crimson war-painted hide bands vs tanned brown pelt panels
            is_crimson = (15 <= y <= 21 and abs(nx) < 0.72) or (y >= 22 and -0.82 < nx < -0.35 and y < 35)
            if is_crimson:
                col_t = rd[4] if nx < -0.2 else (rd[3] if nx < 0.35 else mp[2])
            else:
                if nx < -0.35:
                    col_t = cd[5] if y < 24 else cd[4]
                elif nx < 0.25:
                    col_t = sl_r[4] if y < 26 else cd[3]
                else:
                    col_t = sl_r[2] if nx < 0.65 else wd[2]
            c.px(x, y, col_t)

    # Dark 3/4 oval smoke vent collar at top (cx=23.5, cy=9.5)
    c.ellipse(23.5, 9.5, 5.5, 2.0, wd[2])
    c.ellipse(23.5, 9.5, 3.8, 1.2, R["kuro"][0])
    # Bone spikes lashed around upper yurt collar
    for bx in (15, 19, 28, 32):
        c.line(bx, 14, bx + (-2 if bx < 24 else 2), 11, cr[5])

    # Coarse pale rawhide stitch seams joining pelt patches
    c.line(14, 15, 10, 36, sr[4])
    c.line(32, 15, 37, 36, sr[3])
    for sy in range(18, 36, 4):
        c.hline(11, 13, sy, cr[4])
        c.hline(34, 36, sy, cr[3])

    # Open arched hide doorway at front center revealing warm firelit interior (x=17..30, y=25..42)
    c.poly([(19, 26), (28, 26), (30, 42), (17, 42)], dw[0])
    # Rolled-back crimson doorway hide flaps + hanging bone fangs over lintel
    c.line(19, 26, 16, 42, rd[3])
    c.line(18, 26, 15, 42, cd[4])
    c.line(28, 26, 31, 42, mp[2])
    c.hline(18, 29, 25, cr[4])
    for fx in (20, 23, 26):
        c.vline(fx, 26, 28, cr[5])
    # Glowing interior firepit embers inside tent doorway
    c.hline(21, 26, 40, rd[3])
    c.hline(22, 25, 39, R["orange"][4])

    # Perimeter wooden tent stakes & anchor rocks around base
    for px0 in (5, 12, 35, 42):
        c.vline(px0, 40, 43, cd[4])

    c.shadow_under(5, 42, 43, 44, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline warm interior campfire glow
    c.px(23, 39, R["yellow"][5])
    c.px(24, 39, R["orange"][5])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-mob-keg (2x2 = 32x32, formClass B)
# Volatile stack of crimson-painted frontier blast barrels with coiled fuses and skull stencils.
# ---------------------------------------------------------------------------
def make_mob_keg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rd = R["red"]
    mp = R["maple"]
    sl = R["steel"]
    pv = R["pavement"]
    cr = R["cream"]
    sr = R["straw"]
    wd = R["wood"]

    def draw_blast_keg(cx: int, y_top: int, y_bot: int, rx: int, skull: bool = True) -> None:
        for y in range(y_top + 2, y_bot):
            t = (y - y_top) / max(1, y_bot - y_top)
            bulge = 1.0 if 0.25 <= t <= 0.78 else 0.0
            w_row = int(round(rx + bulge))
            for dx in range(-w_row, w_row + 1):
                if dx < -w_row // 3:
                    col_k = rd[4]
                elif dx <= w_row // 3:
                    col_k = rd[3]
                else:
                    col_k = mp[2]
                c.px(cx + dx, y, col_k)
        # Iron barrel hoops
        c.hline(cx - rx, cx + rx, y_top + 4, sl[2])
        c.hline(cx - rx, cx + rx, y_bot - 3, sl[1])
        c.px(cx - rx + 1, y_top + 4, sl[4])
        # 3/4 Dark gunpowder-stained wooden top head
        c.ellipse(cx, y_top + 2, rx, 2.0, rd[4])
        c.ellipse(cx, y_top + 2, rx - 1, 1.3, pv[2])
        if skull:
            my = (y_top + y_bot) // 2 + 1
            c.rect(cx - 1, my - 1, cx + 1, my, cr[5])
            c.px(cx - 1, my, dw_col)
            c.px(cx + 1, my, dw_col)
            c.px(cx, my + 1, cr[4])

    dw_col = R["darkwood"][0]
    # Timber chock wedge under barrels
    c.rect(5, 26, 26, 28, wd[2])

    # Lower-left & lower-right crimson blast barrels
    draw_blast_keg(10, 13, 27, 5, skull=True)
    draw_blast_keg(21, 14, 28, 5, skull=True)
    # Upper-center stacked crimson blast barrel
    draw_blast_keg(15, 4, 16, 4, skull=True)

    # Coiled hemp blasting fuse snaking from top barrel bung down to front-left floor
    fuse_pts = [(15, 5), (12, 4), (9, 7), (8, 12), (5, 18), (4, 24), (6, 27)]
    for i in range(len(fuse_pts) - 1):
        c.line(fuse_pts[i][0], fuse_pts[i][1], fuse_pts[i + 1][0], fuse_pts[i + 1][1], sr[4])

    c.shadow_under(5, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw_col)

    # Post-outline live sputtering fuse spark at front-left fuse tip (x=6, y=27)
    c.px(6, 27, R["white"][6])
    c.px(5, 26, R["yellow"][5])
    c.px(7, 26, R["orange"][5])
    c.px(6, 25, R["yellow"][4])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-mob-cag (3x3 = 48x48, formClass B)
# Crude lashed-log frontier camp prisoner cage secured with rusty iron chain.
# ---------------------------------------------------------------------------
def make_mob_cag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sr = R["straw"]
    sl = R["steel"]
    rt = R["rooftile"]

    # 3/4 Slatted cage floor platform + scattered prisoner straw (x=7..40, y=31..42)
    c.poly([(10, 31), (37, 31), (41, 40), (6, 40)], dw[2])
    c.rect(6, 41, 41, 42, wd[2])
    # Scattered dirty straw & ceramic water bowl inside cage floor
    for sx, sy in ((13, 36), (14, 36), (15, 37), (16, 35), (29, 37), (30, 37), (31, 36)):
        c.px(sx, sy, sr[3])
    c.ellipse(33, 38, 2.2, 1.3, R["stone"][3])

    # Rear vertical prison log bars (darker shade for unmistakable 3D cage depth, y=9..33)
    for rx in range(11, 38, 5):
        c.rect(rx, 9, rx + 1, 32, dw[3])
    # Side depth bars on left & right walls
    for sy_bar, sx_l, sx_r in ((10, 9, 38), (12, 8, 39)):
        c.vline(sx_l, sy_bar, sy_bar + 25, wd[2])
        c.vline(sx_r, sy_bar, sy_bar + 25, dw[2])

    # 3/4 Lashed-log lattice roof grid (x=5..42, y=5..15)
    # Front-to-back roof rafters
    for rx_top, rx_front in ((10, 7), (17, 15), (24, 24), (31, 32), (37, 40)):
        c.line(rx_top, 6, rx_front, 14, cd[4])
        c.line(rx_top + 1, 6, rx_front + 1, 14, wd[3])
    # Transverse roof logs across top plane
    for ry, xl, xr in ((6, 8, 39), (10, 7, 40), (14, 5, 42)):
        c.hline(xl, xr, ry, cd[5])
        c.hline(xl, xr, ry + 1, wd[3])

    # Front vertical peeled-log prison bars (y=15..42)
    front_bars = [7, 12, 17, 22, 26, 31, 36, 40]
    for bx in front_bars:
        c.rect(bx, 15, bx + 1, 42, wd[4])
        c.vline(bx, 15, 42, cd[4])
        # Hemp rope lashing at top rail
        c.hline(bx, bx + 1, 15, sr[4])

    # Center cage door horizontal crossbars (x=17..31, y=20 and y=36)
    c.hline(17, 32, 20, cd[4])
    c.hline(17, 32, 36, wd[3])

    # Heavy rusty iron chain & padlock wrapping cage door bars (x=25..33, y=26..31)
    c.line(25, 27, 32, 29, sl[3])
    c.line(25, 28, 32, 30, rt[3])  # Rust patina links
    c.rect(28, 29, 30, 32, sl[2])
    c.px(28, 29, R["yellow"][4])

    # Corner rope lashings on upper roof corners
    c.rect(6, 13, 8, 15, sr[4])
    c.rect(39, 13, 41, 15, sr[4])

    c.shadow_under(6, 41, 43, 44, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-mob-bon (3x2 = 48x32, formClass B, decal=True)
# Flat scatter of gnawed animal bones, cracked wood splinters, and soot smudges on dirt.
# ---------------------------------------------------------------------------
def make_mob_bon() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal: True (flat multi-cluster camp debris decal)
    sl_r = R["soil"]
    pv = R["pavement"]
    cr = R["cream"]
    sr = R["straw"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    sl = R["steel"]

    # Cluster 1 (Left x=5..19, y=8..23): Soot smudge + crossed gnawed femur & curved rib bone
    c.ellipse(12, 16, 6.5, 4.0, sl_r[2])
    c.ellipse(12, 16, 4.5, 2.5, pv[1])  # Soot smudge
    # Diagonal large femur bone
    c.line(7, 19, 17, 12, cr[4])
    c.line(7, 18, 17, 11, cr[5])
    c.ellipse(6.5, 19, 1.6, 1.6, cr[5])
    c.ellipse(17.5, 11.5, 1.6, 1.6, cr[6])
    # Curved rib bone beside femur
    for rx, ry in ((10, 10), (12, 9), (14, 10), (15, 12), (14, 14)):
        c.px(rx, ry, cr[4])

    # Cluster 2 (Upper-center x=22..32, y=5..13): Flat cracked horned skull fragment on dirt
    c.ellipse(27, 9, 4.2, 2.6, sl_r[2])
    c.poly([(24, 8), (29, 7), (30, 11), (25, 12)], cr[5])
    c.line(24, 7, 22, 5, sr[4])  # Broken horn
    c.line(29, 7, 32, 6, sr[3])
    c.px(26, 9, sl_r[0])
    c.px(28, 9, sl_r[0])

    # Cluster 3 (Lower-right x=26..42, y=16..27): Shattered wooden buckler half & wood splinters
    c.ellipse(34, 22, 7.0, 4.2, sl_r[2])
    c.poly([(28, 21), (36, 18), (39, 22), (33, 25)], wd[3])
    c.line(29, 21, 35, 19, rd[3])  # Faded crimson shield paint
    c.line(36, 18, 39, 22, sl[3])  # Broken iron rim arc
    # Loose wood splinters & small knuckle bone
    c.line(37, 25, 42, 24, cd[4])
    c.line(25, 24, 28, 26, cd[5])
    c.hline(19, 22, 24, cr[5])

    # Soft flush soil[0] contour around each debris cluster
    c.outline_silhouette(sl_r[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-mob-tot", 2, 4, "formClass C", make_mob_tot),
    ("wf-w01-mob-bar", 3, 2, "formClass B", make_mob_bar),
    ("wf-w01-mob-twr", 3, 4, "formClass C", make_mob_twr),
    ("wf-w01-mob-pit", 3, 2, "formClass B", make_mob_pit),
    ("wf-w01-mob-chs", 2, 2, "formClass B", make_mob_chs),
    ("wf-w01-mob-rck", 2, 2, "formClass B", make_mob_rck),
    ("wf-w01-mob-tnt", 3, 3, "formClass B", make_mob_tnt),
    ("wf-w01-mob-keg", 2, 2, "formClass B", make_mob_keg),
    ("wf-w01-mob-cag", 3, 3, "formClass B", make_mob_cag),
    ("wf-w01-mob-bon", 3, 2, "formClass B | decal", make_mob_bon),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 392
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 Monster Camp Outpost - Batch wf01_b08 Bone Totem, Barricade & Loot (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("wf01_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
