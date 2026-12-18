#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for WF02 batch wf02_b05.

World: wild_frontier (Phase 3K)
Pack: wf02_ancient_shrine_flora_highland / Batch: wf02_b05
Title: 협곡·고원 암석·광맥·온천·폭포 바위·등반 기물 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha 0/255, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects hang:true cliff ladder & decal:true rock scree)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples and binary alpha."""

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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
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
# 1. wf-w02-cyn-ore (2x2 = 32x32, formClass B)
# Jagged dark mineral deposit boulder bursting with gleaming gold veins and faceted ruby crystals
# ---------------------------------------------------------------------------
def make_cyn_ore() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    asp = R["asphalt"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_ellipse(16, 28, 12.5, 3.2, soi[0])

    # Jagged polygonal dark basalt boulder facets (top-left lit slate planes -> deep basalt right/bottom)
    c.poly([(4, 24), (6, 13), (14, 7), (23, 9), (28, 18), (26, 27), (14, 28)], ku[2])
    c.poly([(6, 13), (14, 7), (18, 13), (11, 19), (5, 22)], ku[4])      # Upper-left sunlit basalt plane
    c.poly([(14, 7), (23, 9), (21, 16), (17, 14)], ku[3])                # Top-right mid facet
    c.poly([(18, 14), (27, 18), (25, 27), (15, 28), (13, 20)], ku[1])    # Lower-right deep shadow facet
    c.line(14, 8, 17, 14, ku[5])
    c.line(17, 14, 13, 21, asp[4])

    # Jutting faceted crimson Ruby crystal clusters bursting from upper-left, crown & right
    # Crown ruby prism (x=13..18, y=3..11)
    c.poly([(13, 10), (14, 4), (16, 3), (18, 9)], rd[3])
    c.poly([(13, 10), (14, 4), (16, 3), (15, 10)], rd[4])
    c.poly([(16, 3), (18, 9), (16, 10)], mp[2])
    # Left angled ruby shard (x=5..11, y=9..15)
    c.poly([(5, 11), (8, 9), (11, 13), (9, 15)], rd[3])
    c.line(6, 11, 8, 10, rd[5])
    # Lower-right ruby crystal cluster (x=20..26, y=13..19)
    c.poly([(21, 17), (24, 12), (26, 14), (24, 19)], rd[2])
    c.line(22, 16, 24, 13, rd[4])

    # Gleaming Gold ore veins & nuggets embedded in basalt seams
    gold_veins = [
        (10, 16), (11, 16), (12, 17), (13, 18), (14, 19), (13, 20), (12, 21),
        (18, 15), (19, 16), (20, 16), (19, 17),
        (8, 22), (9, 22), (9, 23),
        (16, 23), (17, 23), (17, 24), (18, 24),
    ]
    for gx, gy in gold_veins:
        c.px(gx, gy, yl[4] if (gx + gy) % 2 == 0 else og[4])

    # Small loose basalt & gold rubble chip at front-left base
    c.rect(5, 26, 7, 27, ku[3])
    c.px(6, 26, yl[4])

    c.outline_silhouette(ku[0])

    # AFTER outline_silhouette: brilliant gold & ruby crystal specular glints
    for gx, gy, gc in (
        (15, 4, wh[6]), (15, 5, pk[5]), (14, 6, rd[5]),
        (7, 10, pk[5]), (24, 13, pk[4]),
        (11, 16, wh[6]), (12, 17, yl[5]), (13, 19, yl[5]),
        (19, 16, yl[5]), (9, 22, yl[5]), (17, 23, yl[5]),
    ):
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-cyn-spr (4x3 = 64x48, formClass C)
# Steaming sky-blue mineral mountain hot-spring pool ringed by warm sandstone boulders and ferns
# ---------------------------------------------------------------------------
def make_cyn_spr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    cr = R["cream"]
    rt = R["rooftile"]
    br = R["brick"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    fol = R["foliage"]
    gn = R["green"]
    mos = R["moss"]
    soi = R["soil"]

    c.shadow_ellipse(32, 43, 27.5, 4.5, soi[0])

    # Outer ring of warm sandstone & highland boulders enclosing geothermal basin
    rim_rocks = [
        (15, 16, 6.5, 4.0, br), (25, 14, 7.0, 3.8, st), (36, 14, 7.0, 3.8, br), (47, 16, 6.5, 4.0, st),
        (9, 23, 5.8, 4.5, st), (55, 23, 5.8, 4.5, br),
        (8, 31, 5.8, 4.5, br), (55, 32, 5.8, 4.5, st),
        (15, 38, 6.8, 4.2, st), (26, 40, 7.2, 3.8, br), (38, 40, 7.2, 3.8, st), (49, 38, 6.5, 4.2, br),
    ]
    for rx, ry, rrx, rry, rr in rim_rocks:
        c.ellipse(rx, ry + 1, rrx, rry, rr[1])
        c.ellipse(rx, ry, rrx * 0.92, rry * 0.88, rr[3])
        c.ellipse(rx - 0.8, ry - 0.6, rrx * 0.64, rry * 0.60, rr[5])

    # Serrated highland fern tufts growing in warm steamy crevices (left-rear & right-front)
    for fx, fy in ((10, 17), (52, 17), (10, 36)):
        for dx, dy, fc in (
            (-2, -1, fol[5]), (-1, -2, gn[4]), (0, -1, fol[5]), (1, -2, fol[4]),
            (-3, 0, fol[4]), (-1, 0, gn[3]), (0, 0, fol[3]), (2, 0, fol[2]),
            (-1, 1, mos[3]), (1, 1, fol[1]),
        ):
            c.px(fx + dx, fy + dy, fc)

    # Mineral travertine crust shelf + steaming sky-blue geothermal spring water (cx=32, cy=28)
    c.ellipse(32, 28, 21.0, 10.2, cr[4])   # Pale mineral sinter lip
    c.ellipse(32, 28.5, 19.8, 9.4, gl[3])  # Submerged north rock shelf wall
    c.ellipse(32, 29.2, 18.8, 8.6, tl[3])
    c.ellipse(32, 29.5, 16.2, 7.3, gl[4])
    c.ellipse(31, 29.5, 12.5, 5.5, gl[5])
    # Submerged soaking boulder ledge on left inside pool
    c.ellipse(20, 29, 4.2, 2.2, tl[3])
    c.ellipse(20, 28.5, 3.2, 1.5, gl[5])

    c.outline_silhouette(st[0])

    # AFTER outline_silhouette: milky sky-blue water ripples & rising white geothermal steam plumes
    c.ellipse_ring(32, 29.5, 14.5, 6.2, gl[6], 52)
    c.hline(26, 35, 27, wh[6])
    c.hline(23, 30, 32, gl[6])
    c.hline(35, 42, 30, gl[6])

    # Three graceful curling geothermal steam wisps rising above water (y=3..26)
    steam_columns = [
        [(23, 25), (22, 23), (22, 21), (23, 19), (24, 17), (23, 15), (22, 13), (22, 11), (23, 9)],
        [(33, 26), (32, 24), (33, 22), (34, 20), (34, 18), (33, 16), (32, 14), (32, 12), (33, 10), (34, 8), (33, 6)],
        [(42, 24), (43, 22), (43, 20), (42, 18), (41, 16), (42, 14), (43, 12), (42, 10)],
    ]
    for col_pts in steam_columns:
        for idx_s, (sx, sy) in enumerate(col_pts):
            c.px(sx, sy, wh[6] if idx_s % 2 == 0 else cw[5])
            if 2 <= idx_s <= len(col_pts) - 3:
                c.px(sx + 1, sy, cw[4])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-cyn-pil (3x4 = 48x64, formClass C)
# Layered terracotta-red canyon hoodoo rock pillar sculpted by highland desert winds
# ---------------------------------------------------------------------------
def make_cyn_pil() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    br = R["brick"]
    rt = R["rooftile"]
    ak = R["aka"]
    cd = R["cedar"]
    cr = R["cream"]
    soi = R["soil"]

    c.shadow_ellipse(25, 59, 17.5, 4.0, soi[0])

    # Profile function for wind-carved hoodoo: wide talus base -> narrow eroded neck -> broad overhang cap
    def hoodoo_span(y: int) -> tuple[int, int]:
        if y < 10:
            hw = 10 + (y - 6) * 2
            cx = 23
        elif y <= 23:
            # Broad overhanging mushroom cap stone
            hw = 16 - abs(y - 16) // 2
            cx = 23
        elif y <= 35:
            # Narrow wind-eroded waist
            hw = 8 + abs(y - 29) // 2
            cx = 24
        elif y <= 48:
            # Mid sedimentary pedestal
            hw = 11 + (y - 35) // 3
            cx = 24
        else:
            # Flared canyon talus base
            hw = 15 + (y - 48) // 2
            cx = 24
        return cx - hw, cx + hw

    # Render stratified terracotta rock layers (y=7..58)
    for y in range(7, 59):
        x0, x1 = hoodoo_span(y)
        # Add jagged chiseled rock edge jitter
        x0 += ((y * 5) % 3) - 1
        x1 -= ((y * 7) % 3) - 1
        span = max(1, x1 - x0)
        # Sedimentary geological strata band selection
        band = (y // 3) % 5
        ramp = [br, rt, ak, br, cd][band]
        for x in range(x0, x1 + 1):
            rel = (x - x0) / span
            # Overhang cast shadow right beneath mushroom cap (y=24..28)
            if 24 <= y <= 27:
                shade = 2 if rel < 0.35 else 1
            elif rel < 0.24:
                shade = min(len(ramp) - 1, 5)
            elif rel < 0.56:
                shade = 4
            elif rel < 0.80:
                shade = 3
            else:
                shade = 1
            # Vertical canyon fracture crack line
            if x == 21 + (y // 6) % 2 and 16 <= y <= 52:
                shade = max(1, shade - 2)
            c.px(x, y, ramp[shade])

    # 3/4 Flat mesa top plane of hoodoo cap (y=5..12) bathed in warm top-left sunlight
    c.ellipse(23, 9, 13.5, 3.8, ak[5])
    c.ellipse(22, 8.5, 10.5, 2.8, rt[5])
    c.ellipse(21, 8, 6.5, 1.8, cr[5])

    # Loose terracotta scree boulders around pillar foot
    for bx, by, brx in ((9, 57, 3.5), (38, 58, 3.2), (16, 59, 2.5)):
        c.ellipse(bx, by, brx, 1.8, br[3])
        c.px(int(bx - 1), by - 1, ak[5])

    c.outline_silhouette(br[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-cyn-bon (4x3 = 64x48, formClass C)
# Colossal bleached stone-age leviathan ribcage and skull fossil half-embedded in canyon soil
# ---------------------------------------------------------------------------
def make_cyn_bon() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cr = R["cream"]
    st = R["stone"]
    er = R["earth"]
    soi = R["soil"]
    br = R["brick"]

    # Canyon red-sand & earth drift mound embedding the fossil (y=28..43)
    c.ellipse(33, 36, 26.5, 7.0, soi[1])
    c.ellipse(33, 35, 25.0, 6.0, er[1])
    c.ellipse(32, 34, 22.0, 4.8, er[3])

    # Segmented fossilized backbone vertebrae running down center-right (x=23..56, y=27..35)
    for vx in range(24, 55, 5):
        vy = 29 + (vx - 24) // 10
        c.rect(vx, vy, vx + 3, vy + 4, cr[3])
        c.hline(vx, vx + 3, vy, wh[5])
        c.vline(vx + 3, vy, vy + 4, st[2])

    # 4 Colossal Curved Bleached Leviathan Rib Arches rising over spine (x=25..57, y=8..39)
    ribs = [
        (28, 9, 8, 38),
        (36, 10, 7, 39),
        (44, 12, 7, 39),
        (52, 15, 6, 38),
    ]
    for rcx, y_apex, span_x, y_foot in ribs:
        # Rear shadow rib half (curving into rear sand)
        for t_i in range(18):
            t = t_i / 17.0
            rx = int(round(rcx + span_x * 0.45 * math.sin(t * math.pi * 0.6)))
            ry = int(round(y_apex + (y_foot - 9 - y_apex) * (t ** 1.5)))
            c.rect(rx, ry, rx + 2, ry + 1, cr[2])
        # Foreground sunlit ivory rib arch curving forward & down into front sand
        for t_i in range(24):
            t = t_i / 23.0
            fx = int(round(rcx - span_x * 0.55 * math.sin(t * math.pi * 0.85)))
            fy = int(round(y_apex + (y_foot - y_apex) * (t ** 1.35)))
            c.rect(fx, fy, fx + 2, fy + 2, cr[4])
            c.px(fx, fy, wh[5] if t < 0.55 else cr[5])
            c.px(fx + 2, fy + 1, st[3])

    # Colossal Horned Leviathan Skull on left (x=5..25, y=13..39)
    # Sweeping backward bone crest horn
    c.poly([(16, 18), (24, 9), (26, 11), (19, 21)], cr[4])
    c.line(16, 17, 24, 9, wh[5])
    # Cranium dome & elongated upper beak/jaw snout extending front-left
    c.poly([(11, 20), (18, 16), (24, 21), (23, 33), (14, 37), (5, 34), (6, 29)], cr[4])
    c.poly([(11, 20), (18, 16), (21, 19), (14, 25), (7, 30)], wh[5])
    c.poly([(6, 34), (15, 37), (22, 33), (15, 33)], cr[2])
    # Cavernous dark fossil eye orbit & nasal cavity + fossil tooth serrations
    c.ellipse(16, 26, 3.2, 2.6, soi[0])
    c.px(10, 30, soi[0])
    c.px(11, 30, soi[0])
    for tx_tooth in (8, 11, 14, 17):
        c.vline(tx_tooth, 35, 37, wh[4])
    # Suture crack on cranium
    c.line(17, 18, 19, 23, st[2])

    # Sand ripples & small red canyon pebbles lapping over lower rib bases
    for sx, sy in ((13, 38), (26, 39), (34, 40), (43, 40), (51, 39)):
        c.hline(sx - 2, sx + 2, sy, er[4])
        c.hline(sx - 1, sx + 2, sy + 1, br[3])

    c.outline_silhouette(soi[0])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-cyn-brg (4x2 = 64x32, formClass B)
# Weathered highland wooden-plank rope suspension bridge braced with taut hemp cables
# ---------------------------------------------------------------------------
def make_cyn_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    st_straw = R["straw"]

    def sag(x: int) -> int:
        norm = (x - 31.5) / 26.0
        return int(round(3.2 * (1.0 - norm * norm)))

    # Stone canyon-lip anchor abutments on left (x=2..9) and right (x=54..61)
    for ax0, ax1 in ((2, 9), (54, 61)):
        c.rect(ax0, 12, ax1, 27, st[3])
        c.hline(ax0, ax1, 12, st[5])
        c.hline(ax0, ax1, 27, st[1])

    # Rear timber anchor bollards (y=3..16)
    for rx_p in (6, 56):
        c.rect(rx_p, 3, rx_p + 2, 16, wd[3])
        c.vline(rx_p, 3, 16, cd[4])
        c.hline(rx_p, rx_p + 2, 3, cd[5])
        c.hline(rx_p, rx_p + 2, 6, st_straw[3])  # rope lashing wrap

    # Rear catenary hemp handrail cable + vertical dropper ropes (drawn behind planks)
    for x in range(8, 56):
        ry_cable = 5 + sag(x)
        c.px(x, ry_cable, st_straw[3])
        c.px(x, ry_cable + 1, cd[2])
        if x % 6 == 2:
            c.vline(x, ry_cable + 2, 13 + sag(x), st_straw[2])

    # Suspended wooden plank deck (x=7..56, 3/4 perspective planks with catenary sag)
    # Twin longitudinal hemp under-cables
    for x in range(6, 58):
        sy = sag(x)
        c.px(x, 14 + sy, st_straw[2])
        c.px(x, 22 + sy, dw[1])

    for px0 in range(8, 55, 4):
        sy = sag(px0 + 1)
        y_top = 13 + sy
        y_bot = 21 + sy
        # Occasional weathered shortened plank for rugged frontier look
        if px0 == 28:
            y_top += 1
        c.rect(px0, y_top, px0 + 2, y_bot, cd[3] if (px0 // 4) % 2 == 0 else wd[4])
        c.vline(px0, y_top, y_bot, cd[5])        # sunlit left plank bevel
        c.hline(px0, px0 + 2, y_bot, wd[2])      # front plank thickness face
        c.px(px0 + 1, y_top + 1, st_straw[4])    # rope knot binding
        c.px(px0 + 1, y_bot - 1, st_straw[3])

    # Foreground timber anchor bollards (y=8..28)
    for fx_p in (4, 57):
        c.rect(fx_p, 8, fx_p + 3, 28, wd[4])
        c.vline(fx_p, 8, 28, cd[5])
        c.vline(fx_p + 3, 8, 28, dw[1])
        c.hline(fx_p, fx_p + 3, 8, cd[6])
        c.rect(fx_p, 11, fx_p + 3, 13, st_straw[4])  # thick coiled hemp lashing

    # Foreground catenary braided hemp handrail cable + vertical dropper ropes
    for x in range(7, 57):
        fy_cable = 11 + sag(x)
        c.px(x, fy_cable, st_straw[5])
        c.px(x, fy_cable + 1, st_straw[3])
        if x % 6 == 4:
            c.vline(x, fy_cable + 2, 20 + sag(x), st_straw[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-cyn-zpl (2x4 = 32x64, formClass C)
# Heavy braced frontier timber zipline anchor tower with iron pulley wheel and taut cable
# ---------------------------------------------------------------------------
def make_cyn_zpl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st_stone = R["stone"]
    sl = R["steel"]
    st_straw = R["straw"]
    rd = R["red"]
    soi = R["soil"]

    c.shadow_ellipse(15, 59, 13.0, 3.4, soi[0])

    # Weighted cut-stone anchor foundation crib (x=4..25, y=49..58)
    c.poly([(6, 49), (23, 49), (25, 52), (4, 52)], st_stone[4])
    c.rect(4, 53, 25, 58, st_stone[2])
    c.hline(4, 25, 53, st_stone[3])
    c.vline(14, 53, 58, st_stone[1])

    # Twin heavy A-frame cedar uprights & diagonal X-bracing (y=9..52)
    # Rear/right upright & front/left upright
    c.rect(7, 8, 10, 51, wd[4])
    c.vline(7, 8, 51, cd[5])
    c.vline(10, 8, 51, dw[1])

    c.rect(18, 9, 21, 51, wd[3])
    c.vline(18, 9, 51, cd[4])
    c.vline(21, 9, 51, dw[1])

    # Diagonal timber X-braces between uprights (y=20..34 and y=36..49)
    for y_a, y_b in ((20, 33), (36, 49)):
        c.line(10, y_a, 18, y_b, cd[3])
        c.line(10, y_a + 1, 18, y_b + 1, wd[2])
        c.line(18, y_a, 10, y_b, cd[4])

    # Mid-height wooden boarding platform deck & short rung ladder on left (y=33..52)
    c.poly([(5, 33), (23, 33), (25, 36), (3, 36)], cd[4])
    c.hline(3, 25, 37, wd[2])
    # Boarding ladder rungs on left side (x=4..7, y=38..54)
    c.vline(4, 37, 55, cd[4])
    for ry in range(40, 54, 4):
        c.hline(5, 7, ry, cd[5])

    # Coiled hemp rope spool hung on side peg (x=21..25, y=38..44)
    c.ellipse(23, 41, 2.2, 3.0, st_straw[4])
    c.px(23, 41, wd[2])

    # Projecting upper cantilevered gallows cross-beam (x=5..28, y=7..11) + diagonal knee brace
    c.line(21, 18, 26, 11, wd[3])
    c.rect(5, 7, 27, 10, wd[4])
    c.hline(5, 27, 7, cd[5])
    c.hline(5, 27, 10, dw[1])
    # Iron bolt plates
    for bx in (8, 19):
        c.rect(bx, 8, bx + 1, 9, sl[4])

    # Large Spoked Cast-Iron Zipline Pulley Sheave Wheel mounted at right cantilever (cx=24, cy=13)
    c.ellipse(24, 13, 4.2, 4.2, sl[2])
    c.ellipse_ring(24, 13, 3.6, 3.6, sl[5], 32)
    c.hline(21, 27, 13, sl[4])
    c.vline(24, 10, 16, sl[4])
    c.rect(23, 12, 25, 14, sl[6])  # Polished steel axle

    # Hanging iron-and-wood grab-handle trolley & red wind streamer (x=21..26, y=18..26)
    c.vline(24, 17, 21, sl[3])
    c.hline(22, 26, 22, cd[5])     # Two-hand wooden zipline handlebar
    c.hline(22, 26, 23, wd[3])
    c.line(18, 8, 15, 13, rd[4])   # Little crimson wind-check ribbon on tower top

    # Taut steel zipline cable anchored from left tie-down through pulley wheel & angling down-right
    c.line(8, 6, 24, 9, sl[4])
    c.line(24, 16, 31, 22, sl[5])
    c.line(24, 17, 31, 23, sl[2])

    c.outline_silhouette(dw[0], 0, 0, 29, 63)
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-cyn-bdr (2x2 = 32x32, formClass B)
# Massive cracked round granite highland rolling boulder flecked with lichen
# ---------------------------------------------------------------------------
def make_cyn_bdr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    co = R["concrete"]
    ib = R["ibushi"]
    mos = R["moss"]
    st_straw = R["straw"]
    soi = R["soil"]

    c.shadow_ellipse(17, 28, 12.0, 3.2, soi[0])

    # Faceted rounded highland granite rolling boulder (cx=15.5, cy=16.5, r=11.5)
    cx, cy, rad = 15.5, 16.5, 11.4
    for y in range(4, 29):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy
            # Slight polygonal rock angularity so it looks chiseled by nature, not a plastic ball
            ang = math.atan2(dy, dx)
            r_mod = rad + 0.55 * math.cos(5.0 * ang + 0.7) + 0.35 * math.sin(3.0 * ang)
            dist = math.hypot(dx, dy)
            if dist <= r_mod:
                # Top-left key light vector (-0.6, -0.75) + planar stone facet quantization
                light = (-0.62 * dx - 0.78 * dy) / rad
                facet = ((x // 3) * 5 + (y // 3) * 7) % 3
                if light > 0.52:
                    col = co[6] if facet == 0 else st[5]
                elif light > 0.16:
                    col = st[4] if facet != 2 else co[4]
                elif light > -0.22:
                    col = st[3] if facet != 1 else ib[3]
                elif light > -0.58:
                    col = st[2] if facet == 0 else ib[2]
                else:
                    col = ib[1]
                c.px(x, y, col)

    # Deep jagged granite impact crack across face + sunlit lower crack lip
    crack_pts = [(9, 13), (11, 14), (13, 16), (15, 16), (17, 18), (19, 19), (21, 22)]
    for kx, ky in crack_pts:
        c.px(kx, ky, ib[0])
        c.px(kx, ky + 1, st[5] if kx < 17 else st[3])
    c.px(13, 15, ib[0])
    c.px(14, 14, ib[1])

    # Pale-green & golden highland crustose lichen patches on upper boulder dome
    for lx, ly, lc in (
        (11, 8, mos[4]), (12, 8, mos[5]), (12, 9, mos[3]), (13, 9, mos[4]),
        (19, 10, st_straw[4]), (20, 10, mos[4]), (20, 11, mos[3]),
        (8, 18, mos[3]), (9, 19, mos[2]),
    ):
        c.px(lx, ly, lc)

    c.outline_silhouette(ib[0])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-cyn-gys (2x2 = 32x32, formClass B)
# Craggy canyon rock vent shooting swirling pale-cyan updraft wind rings into the air
# ---------------------------------------------------------------------------
def make_cyn_gys() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ib = R["ibushi"]
    st = R["stone"]
    ku = R["kuro"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    soi = R["soil"]

    c.shadow_ellipse(16, 28, 12.5, 3.0, soi[0])

    # Craggy volcanic/canyon rock fumarole vent base (x=4..27, y=18..28)
    c.poly([(4, 27), (6, 20), (11, 18), (21, 18), (26, 20), (28, 27), (22, 28), (10, 28)], ib[2])
    # Jagged rock teeth around crater lip
    for tx0, ty_peak, col_t in ((7, 17, st[4]), (12, 16, st[5]), (19, 16, st[4]), (24, 18, ib[3])):
        c.poly([(tx0 - 2, 21), (tx0 + 2, 21), (tx0, ty_peak)], col_t)
    # Sunlit left crater wall & dark fumarole throat aperture (cx=16, cy=22)
    c.poly([(5, 26), (7, 20), (12, 19), (12, 27)], st[4])
    c.ellipse(16, 22, 6.5, 2.6, ku[0])
    c.ellipse(16, 22.5, 4.8, 1.8, tl[1])

    # Outline only the craggy stone vent so the swirling wind rings stay airy and glowing!
    c.outline_silhouette(ku[0], 2, 15, 29, 30)

    # AFTER outline_silhouette: swirling helical pale-cyan & crisp white updraft wind rings + vertical gusts!
    # 3 ascending elliptical wind vortex rings widening as they soar upward
    wind_rings = [
        (16, 20, 5.5, 1.8, tl[4], gl[6]),
        (15, 13, 7.8, 2.3, gl[5], wh[6]),
        (16, 6, 10.2, 2.7, tl[5], wh[6]),
    ]
    for wcx, wcy, wrx, wry, back_col, front_col in wind_rings:
        for i in range(44):
            ang = 2.0 * math.pi * i / 44.0
            # Leave slight aerodynamic breaks so rings read as swirling wind ribbons, not solid hoops
            if i in (8, 9, 29, 30):
                continue
            wx = int(round(wcx + wrx * math.cos(ang)))
            wy = int(round(wcy + wry * math.sin(ang)))
            is_front = math.sin(ang) >= 0
            c.px(wx, wy, front_col if is_front else back_col)
            if is_front and i % 5 == 0:
                c.px(wx, wy + 1, gl[4])

    # Vertical rising wind streaks & glowing cyan air motes shooting out of vent throat
    for sx, sy0, sy1, scol in (
        (13, 8, 21, gl[6]), (16, 3, 22, wh[6]), (19, 9, 21, tl[5]),
        (10, 4, 12, cw[5]), (22, 5, 13, gl[5]),
    ):
        for sy in range(sy0, sy1 + 1, 2):
            c.px(sx, sy, scol)
    for mx, my in ((7, 9), (24, 10), (12, 2), (20, 2)):
        c.px(mx, my, gl[6])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-cyn-lad (2x3 = 32x48, formClass B, hang: true)
# Anchored rustic wooden-and-iron cliffside mountaineering ladder bolted to rock face
# ---------------------------------------------------------------------------
def make_cyn_lad() -> Canvas:
    c = Canvas(2, 3)  # 32x48 (hang:true -> flush cliff-wall mounted, NO ground puddle shadow!)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["steel"]
    st_straw = R["straw"]
    st = R["stone"]

    # Iron cliff-anchor piton brackets bolted into rock fissures (3 pairs at y=7, 23, 39)
    for by in (7, 23, 39):
        # Left piton spike & stone crevice seat
        c.rect(4, by - 1, 8, by + 2, sl[2])
        c.hline(4, 7, by, sl[4])
        c.px(4, by, sl[6])
        c.px(3, by + 1, st[2])
        # Right piton spike & stone crevice seat
        c.rect(23, by - 1, 27, by + 2, sl[2])
        c.hline(24, 27, by, sl[3])
        c.px(26, by, sl[5])
        c.px(28, by + 1, st[1])

    # Cliff-wall drop shadow cast 2px down-right behind ladder rails & rungs
    c.vline(11, 2, 46, st[1])
    c.vline(24, 2, 46, st[1])
    for ry in range(5, 45, 6):
        c.hline(11, 22, ry + 2, st[1])

    # Twin heavy iron-banded cedar vertical stringer rails (left x=8..10, right x=21..23, y=1..46)
    for rx0 in (8, 21):
        c.rect(rx0, 1, rx0 + 2, 46, wd[3])
        c.vline(rx0, 1, 46, cd[5])       # top-left sunlit rail edge
        c.vline(rx0 + 2, 1, 46, dw[1])   # shaded inner/right edge
        # Iron reinforcement straps at top, middle & bottom
        for sy in (3, 23, 43):
            c.hline(rx0, rx0 + 2, sy, sl[4])
            c.hline(rx0, rx0 + 2, sy + 1, sl[2])

    # 7 Sturdy cylindrical cedar & iron-collared climbing rungs (y=5, 11, 17, 23, 29, 35, 41)
    for idx_r, ry in enumerate(range(5, 45, 6)):
        c.hline(10, 21, ry, cd[5] if idx_r != 3 else sl[5])      # Rung top sunlit surface (middle rung iron-clad)
        c.hline(10, 21, ry + 1, wd[3] if idx_r != 3 else sl[3])  # Rung front cylinder belly
        # Iron rung socket collars on rails
        c.px(10, ry, sl[4])
        c.px(21, ry, sl[3])

    # Braided mountaineering safety rope lashed down the left stringer rail with knots
    for y in range(2, 46):
        rx_rope = 7 if (y // 4) % 2 == 0 else 8
        if y % 6 in (0, 1):
            c.px(8, y, st_straw[5])
            c.px(9, y, st_straw[3])
        else:
            c.px(rx_rope, y, st_straw[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-cyn-crk (3x2 = 48x32, formClass B, decal: true)
# Flat cracked sandstone highland rock fissure scattered with loose scree pebbles
# ---------------------------------------------------------------------------
def make_cyn_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (decal:true -> flat sunken rock fissure + loose scree pebbles, walkable)
    er = R["earth"]
    soi = R["soil"]
    st = R["stone"]
    cr = R["cream"]
    lw = R["lawn"]

    # Main diagonal zig-zag canyon rock fissure spine across (x=6..41, y=10..22)
    spine = [
        (6, 19), (9, 18), (12, 16), (15, 16), (18, 14), (21, 15), (24, 17),
        (27, 16), (30, 14), (33, 15), (36, 17), (39, 16), (42, 15),
    ]
    # Secondary branching fractures
    branch_a = [(18, 14), (16, 11), (14, 9), (12, 8)]
    branch_b = [(24, 17), (26, 20), (29, 22), (32, 23)]
    branch_c = [(33, 15), (35, 12), (38, 10)]

    def carve_fissure(pts: list[tuple[int, int]], wide: bool) -> None:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            # Sunken sandstone lip around crack (shaded upper-left inner wall, sunlit lower-right bevel)
            c.line(x0, y0 - 1, x1, y1 - 1, er[1])
            c.line(x0, y0 + 1, x1, y1 + 1, er[4] if wide else er[3])
            if wide:
                c.line(x0, y0 + 2, x1, y1 + 2, cr[3])
                c.line(x0, y0 - 2, x1, y1 - 2, er[2])
        # Deep dark fissure crevice center carved last
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0, x1, y1, soi[0])
            if wide and i % 2 == 1:
                c.px((x0 + x1) // 2, (y0 + y1) // 2 + 1, soi[1])

    carve_fissure(branch_a, wide=False)
    carve_fissure(branch_b, wide=False)
    carve_fissure(branch_c, wide=False)
    carve_fissure(spine, wide=True)

    # Scattered angular highland scree pebbles & sandstone chips around fissure (flat low-profile)
    pebbles = [
        (9, 23, 2), (14, 21, 1), (20, 22, 2), (22, 11, 1), (28, 11, 2),
        (35, 21, 2), (40, 20, 1), (7, 14, 1), (41, 11, 1), (17, 25, 1),
    ]
    for px_x, px_y, sz in pebbles:
        if sz == 2:
            c.rect(px_x, px_y, px_x + 2, px_y + 1, er[3])
            c.px(px_x, px_y, cr[4])
            c.px(px_x + 2, px_y + 1, soi[1])
        else:
            c.px(px_x, px_y, st[4])
            c.px(px_x + 1, px_y, soi[1])

    # Two tiny hardy highland grass blades sprouting from fissure moisture
    c.px(21, 13, lw[3])
    c.px(20, 12, lw[4])
    c.px(32, 17, lw[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-cyn-ore", 2, 2, "Class B", make_cyn_ore),
    ("wf-w02-cyn-spr", 4, 3, "Class C", make_cyn_spr),
    ("wf-w02-cyn-pil", 3, 4, "Class C", make_cyn_pil),
    ("wf-w02-cyn-bon", 4, 3, "Class C", make_cyn_bon),
    ("wf-w02-cyn-brg", 4, 2, "Class B", make_cyn_brg),
    ("wf-w02-cyn-zpl", 2, 4, "Class C", make_cyn_zpl),
    ("wf-w02-cyn-bdr", 2, 2, "Class B", make_cyn_bdr),
    ("wf-w02-cyn-gys", 2, 2, "Class B", make_cyn_gys),
    ("wf-w02-cyn-lad", 2, 3, "Class B (hang)", make_cyn_lad),
    ("wf-w02-cyn-crk", 3, 2, "Class B (decal)", make_cyn_crk),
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
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 400
    hdr_h = 38
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "WF02 Ancient Shrine, Flora & Highland - Batch wf02_b05 Canyon, Ore, Hot-Spring & Climbing (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 31, 42, 255),
            outline=(86, 74, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 54, 255), outline=(122, 106, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 178, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf02_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
