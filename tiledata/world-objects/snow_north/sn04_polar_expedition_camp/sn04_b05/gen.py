#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN04 batch sn04_b05.

Slug: sn04_polar_expedition_camp / Batch: sn04_b05
Title: 극지 쇄빙선 갑판 소품·구명보트·방한 깃발·빙하 등대 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. sn-w04-shp-lht (3x5 = 48x80, Class A)
# Red-and-white banded polar iron-and-stone lighthouse beaming warm golden beacon light.
# ---------------------------------------------------------------------------
def make_shp_lht() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]
    sn = R["stone"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    ch = R["cha"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ik = R["ink"]

    cx = 23.5
    # Snow-drifted glacier cliff & cut granite masonry plinth (y=59..76)
    c.ellipse(cx, 72.5, 19.5, 4.8, cw[3])
    c.ellipse(cx, 71.8, 18.5, 4.0, wh[5])

    # Circular/octagonal dressed granite foundation base (x=9..38, y=58..73)
    for y in range(58, 74):
        for x in range(9, 39):
            nx = (x - cx) / 14.8
            if abs(nx) > 1.0:
                continue
            curve_b = 70.0 + 3.2 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > curve_b:
                continue
            is_h_joint = (y in (62, 66, 70))
            is_v_joint = ((x + (y // 4) * 3) % 6 == 0)
            if is_h_joint or is_v_joint:
                col = sn[1]
            elif nx < -0.30:
                col = sn[5]
            elif nx < 0.25:
                col = sn[3]
            else:
                col = sn[2]
            c.px(x, y, col)
    # Snow ledge capping the stone masonry plinth collar (y=58..60)
    c.ellipse(cx, 58.5, 14.8, 2.6, cw[4])
    c.ellipse(cx - 1.5, 58.0, 12.5, 2.0, wh[6])

    # Heavy arched keeper doorway & snow-covered granite threshold step (x=19..28, y=62..74)
    c.rect(19, 63, 28, 73, sn[4])
    c.rect(20, 64, 27, 73, wd[2])
    c.rect(21, 65, 26, 72, ch[4])
    c.hline(21, 26, 64, sn[5])
    c.px(25, 69, og[4])  # brass doorknob
    c.rect(18, 73, 29, 74, wh[5])

    # Tapering cylindrical riveted-iron tower shaft (y=22..58, banded Red - White - Red - White)
    for y in range(22, 59):
        t = (y - 22) / 36.0  # 0 at top gallery .. 1 at stone plinth
        rad = 8.8 + 4.4 * t
        # Curved band index (drooping slightly forward in 3/4 view)
        for x in range(9, 39):
            nx = (x - cx) / rad
            if abs(nx) > 1.0:
                continue
            curve_y = y - 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
            band_idx = int((curve_y - 21.0) // 9.0)
            is_red = (band_idx % 2 == 0)
            is_rivet_seam = abs(curve_y - (21.0 + band_idx * 9.0)) < 0.55 or (abs(nx + 0.35) < 0.07 and y % 3 == 0)

            if is_red:
                if is_rivet_seam:
                    col = mp[1]
                elif nx < -0.40:
                    col = rd[5]
                elif nx < 0.15:
                    col = rd[4]
                elif nx < 0.55:
                    col = rd[3]
                else:
                    col = mp[2]
            else:
                if is_rivet_seam:
                    col = cw[2]
                elif nx < -0.35:
                    col = wh[6]
                elif nx < 0.25:
                    col = wh[5]
                elif nx < 0.60:
                    col = cw[3]
                else:
                    col = cw[1]
            c.px(x, y, col)

    # Recessed tower porthole windows + tiny cyan frost icicles underneath (y=35, y=48)
    for wy in (35, 48):
        c.rect(22, wy, 25, wy + 3, kr[2])
        c.hline(21, 26, wy + 4, wh[6])
        c.px(22, wy + 5, gl[5])
        c.px(25, wy + 5, gl[6])

    # Corbeled dark-iron gallery deck & safety railing (x=12..35, y=17..23)
    c.ellipse(cx, 22.0, 11.2, 2.5, kr[1])
    c.ellipse(cx, 20.8, 11.8, 2.6, kr[3])
    c.ellipse(cx, 20.2, 11.2, 2.2, wh[5])  # snow ring on gallery deck
    # Iron safety railing posts & top rail (y=17..20)
    c.hline(12, 35, 17, st[4])
    for rx in range(12, 36, 3):
        c.vline(rx, 17, 20, kr[3] if rx > 24 else st[5])

    # Glazed cylindrical lantern room housing (x=16..31, y=9..19)
    c.rect(16, 10, 31, 19, kr[2])
    # Placeholder dark glass panes before outline
    c.rect(17, 10, 30, 17, og[2])

    # Crimson-and-copper cupola dome roof, brass ventilator sphere & lightning spire (y=2..10)
    c.poly([(14, 10), (18, 6), (29, 6), (33, 10)], rd[3])
    c.poly([(15, 10), (19, 6), (24, 6), (23, 10)], rd[5])
    c.hline(14, 33, 10, kr[2])
    c.hline(15, 22, 9, wh[6])  # snow crust on windward cupola eave
    # Brass ventilator ball & lightning rod at apex (y=2..6)
    c.rect(22, 4, 25, 6, og[4])
    c.px(22, 4, yl[5])
    c.vline(23, 2, 4, og[5])

    c.outline_silhouette(ik[0], 3, 1, 44, 77)
    c.shadow_under(8, 39, 75, 76, cw[0])

    # AFTER outlining: brilliant warm golden Fresnel beacon core & side light flares + window glow!
    c.rect(17, 11, 30, 16, og[4])
    c.rect(19, 11, 28, 16, og[5])
    c.rect(21, 12, 26, 15, yl[5])
    # Dark iron mullion bars framing the blazing Fresnel lens
    for mx in (19, 24, 28):
        c.vline(mx, 10, 17, kr[2])
    # Crisp opaque golden beacon rays beaming left & right from lantern room
    c.hline(11, 14, 13, og[5])
    c.hline(13, 15, 12, yl[5])
    c.hline(13, 15, 14, og[4])
    c.hline(33, 36, 13, og[5])
    c.hline(32, 34, 12, yl[5])
    c.hline(32, 34, 14, og[4])
    # Warm keeper's lamp glow inside the two tower portholes
    c.rect(23, 36, 24, 37, og[5])
    c.rect(23, 49, 24, 50, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w04-shp-bot (4x2 = 64x32, Class B)
# Sturdy cream-and-red clinker-built expedition lifeboat resting on icy timber chocks.
# ---------------------------------------------------------------------------
def make_shp_bot() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow apron & two notched oak boat-chock cradles (x=15..21 and x=42..48, y=21..27)
    c.ellipse(31.5, 26.5, 24.5, 3.2, cw[3])
    c.ellipse(31.5, 25.8, 23.0, 2.5, wh[5])
    for cx_k in (17, 45):
        c.rect(cx_k - 3, 22, cx_k + 3, 26, wd[3])
        c.hline(cx_k - 3, cx_k + 3, 25, cd := R["cedar"][4])
        c.px(cx_k - 3, 22, wh[6])
        c.px(cx_k + 2, 24, gl[5])  # frozen sea-spray icicle

    # Double-ended clinker-built polar lifeboat hull (x=4..59, y=6..24)
    # 1) Open 3/4 interior boat cavity & rower thwarts drawn first (x=9..54, y=8..15)
    c.poly([(9, 10), (20, 8), (43, 8), (54, 10), (50, 15), (13, 15)], wd[2])
    # Four oak rowing thwarts (benches) spanning across interior
    for tx in (18, 26, 34, 42):
        c.line(tx, 8, tx - 2, 14, ch[6])
        c.line(tx + 1, 8, tx - 1, 14, ch[5])
    # Stowed spruce oars resting lengthwise along interior thwarts
    c.hline(16, 46, 11, yl[5])
    c.hline(18, 44, 12, ch[6])
    # Back gunwale oak rail (y=7..9)
    c.line(7, 9, 20, 7, ch[5])
    c.hline(20, 43, 7, ch[6])
    c.line(43, 7, 56, 9, ch[5])

    # 2) Front clinker-planked outer hull wall with graceful sheer curve (x=5..58, y=9..24)
    for x in range(5, 59):
        u = (x - 31.5) / 27.0
        # Swept-up bow & stern sheer curve + curved keel rockering at ends
        y_sheer = int(round(13.2 - 4.5 * (u ** 2)))
        y_keel = int(round(23.5 - 4.2 * (u ** 4)))
        if x in (5, 6, 57, 58):
            # Upright oak stempost & sternpost
            for y in range(y_sheer - 1, y_keel + 1):
                c.px(x, y, ch[5] if x > 31 else wd[3])
            continue

        for y in range(y_sheer, y_keel + 1):
            dy = y - y_sheer
            if dy == 0:
                # Oak gunwale rub-rail
                col = ch[6] if u < 0.4 else ch[4]
            elif dy <= 4:
                # Cream-white clinker upper topsides with overlapping strake shadow line at dy==3
                if dy == 3:
                    col = cw[3]
                else:
                    col = wh[6] if (u < 0.2 and dy == 1) else (cr[6] if u < 0.45 else cr[4])
            elif dy == 5:
                # Bold expedition crimson sheer stripe
                col = rd[4] if u < 0.4 else rd[3]
            else:
                # Crimson-red anti-fouling lower clinker hull
                col = rd[3] if (dy < y_keel - y_sheer - 1 and u < 0.35) else mp[2]
            c.px(x, y, col)

    # White canvas bow frost-apron cover over forward peak (x=47..56, y=8..11) + coiled bow painter
    c.poly([(47, 8), (56, 9), (53, 12), (46, 11)], wh[6])
    c.px(52, 10, cw[4])

    # Festooned white grab-lifeline beckets looped along the lifeboat hull side
    for lx in range(14, 47, 8):
        c.px(lx, 15, wh[5])
        c.hline(lx + 1, lx + 5, 17, yl[5])
        c.px(lx + 6, 15, wh[5])

    # Frost & rime ice dusting along keel & bow stem
    c.hline(20, 43, 24, cw[4])
    c.px(57, 13, gl[6])
    c.px(57, 14, wh[6])

    c.outline_silhouette(ik[0], 2, 4, 61, 29)
    c.shadow_under(11, 52, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w04-shp-cap (2x2 = 32x32, Class B)
# Heavy wrought-iron and oak ship capstan drum wound with frozen anchor chain.
# ---------------------------------------------------------------------------
def make_shp_cap() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Frosted circular cast-iron ratchet bedplate on deck (cx=15.0, cy=23.5)
    c.ellipse(15.0, 24.0, 11.5, 3.8, kr[1])
    c.ellipse(15.0, 23.3, 10.8, 3.3, kr[3])
    c.ellipse(15.0, 23.0, 9.5, 2.7, st[3])
    # Snow & rime patches around ratchet pawl ring
    c.ellipse(8.0, 24.0, 3.0, 1.2, wh[6])
    c.ellipse(21.5, 24.5, 3.2, 1.2, cw[4])

    # Flared lower capstan skirt with vertical iron whelp ribs (x=9..21, y=18..23)
    c.poly([(11, 18), (19, 18), (21, 23), (9, 23)], kr[2])
    for wx in (11, 14, 17, 19):
        c.vline(wx, 18, 23, st[4] if wx < 16 else kr[1])

    # Waisted capstan barrel wound tightly with heavy frozen anchor chain (x=10..20, y=11..19)
    c.rect(11, 11, 19, 19, kr[2])
    for cy in (13, 15, 17):
        c.hline(10, 20, cy, kr[1])
        # Individual heavy chain links + cyan ice frost glaze
        for lx in range(10, 20, 3):
            c.hline(lx, lx + 1, cy, st[5] if lx < 16 else st[3])
        c.px(12, cy + 1, gl[6])
        c.px(16, cy, wh[6])

    # Heavy frozen anchor chain paying out across deck to front-right (x=17..28, y=20..26)
    for cx_l, cy_l in ((18, 20), (20, 21), (22, 22), (24, 23), (26, 24), (28, 25)):
        c.rect(cx_l, cy_l, cx_l + 1, cy_l + 1, kr[2])
        c.px(cx_l, cy_l, st[5])
    c.px(23, 22, gl[6])
    c.px(25, 23, wh[6])

    # Flared octagonal capstan drumhead & two inserted oak heave-bars (y=6..12)
    # Left & right oak capstan bars jutting out from square drumhead sockets
    c.thick_line(3, 10, 11, 9, 0.9, ch[6])
    c.line(3, 11, 11, 10, wd[3])
    c.thick_line(19, 9, 27, 10, 0.9, ch[5])
    c.line(19, 10, 27, 11, wd[2])

    # Drumhead rim & brass center cap (cx=15.0, cy=8.8)
    c.ellipse(15.0, 9.6, 6.8, 2.6, kr[2])
    c.ellipse(15.0, 8.6, 6.8, 2.5, st[4])
    c.ellipse(15.0, 8.3, 5.5, 1.9, ch[5])
    # Square bar sockets around drumhead skirt
    for sx in (10, 13, 16, 19):
        c.px(sx, 10, kr[0])
    # Central polished brass capstan plate + frost patch
    c.ellipse(15.0, 8.2, 2.4, 0.9, og[5])
    c.px(14, 8, yl[5])
    c.hline(10, 13, 7, wh[6])

    c.outline_silhouette(ik[0], 1, 4, 30, 28)
    c.shadow_under(6, 27, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w04-shp-whl (2x3 = 32x48, Class A)
# Weathered brass-rimmed ship helm wheel mounted beside a frosted binnacle compass.
# ---------------------------------------------------------------------------
def make_shp_whl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ch = R["cha"]
    wd = R["wood"]
    fw = R["floorwood"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Icy timber bridge grating platform at base (x=3..28, y=38..44)
    c.poly([(6, 38), (26, 38), (28, 43), (3, 43)], fw[3])
    c.hline(6, 26, 38, fw[5])
    c.hline(3, 28, 43, wd[2])
    # Blown snow drifts on left & right corners of platform
    c.ellipse(7.0, 42.0, 3.5, 1.5, wh[6])
    c.ellipse(24.5, 42.5, 3.5, 1.3, cw[4])

    # 1) Steering gear pedestal housing on left (x=8..15, y=24..41)
    c.rect(9, 25, 14, 41, wd[3])
    c.vline(9, 25, 41, ch[5])
    c.vline(14, 25, 41, wd[1])
    c.rect(8, 39, 15, 41, kr[2])

    # Large spoked mahogany-and-brass ship's helm wheel (cx=11.5, cy=19.5, rx=7.5, ry=8.5)
    wcx, wcy = 11.5, 19.5
    # 8 radiating spokes + outer turned wooden grip handles!
    for i in range(8):
        ang = i * (math.pi / 4.0)
        x_in = int(round(wcx + 1.5 * math.cos(ang)))
        y_in = int(round(wcy + 1.5 * math.sin(ang)))
        x_rim = int(round(wcx + 6.5 * math.cos(ang)))
        y_rim = int(round(wcy + 7.2 * math.sin(ang)))
        x_tip = int(round(wcx + 9.0 * math.cos(ang)))
        y_tip = int(round(wcy + 9.8 * math.sin(ang)))
        c.line(x_in, y_in, x_rim, y_rim, ch[5] if math.cos(ang) < 0.3 else wd[3])
        c.line(x_rim, y_rim, x_tip, y_tip, ch[6] if math.sin(ang) < 0.2 else ch[4])
        c.px(x_tip, y_tip, og[4])  # brass handle tip cap

    # Mahogany wheel rim + inlaid gleaming brass strengthening ring
    c.ellipse_ring(wcx, wcy, 6.8, 7.5, wd[2], steps=64)
    c.ellipse_ring(wcx, wcy, 6.2, 6.8, ch[5], steps=64)
    c.ellipse_ring(wcx, wcy, 5.6, 6.2, og[4], steps=56)
    # Snow & rime frost crusted over top arc of wheel
    c.hline(9, 14, 12, wh[6])
    c.px(8, 13, wh[5])
    # Central polished brass wheel hub
    c.ellipse(wcx, wcy, 2.0, 2.2, og[4])
    c.px(11, 19, yl[5])

    # 2) Frosted brass binnacle compass pillar standing on right (x=19..27, y=18..41)
    # Teak octagonal binnacle stand (x=20..25, y=26..41)
    c.rect(20, 26, 25, 41, ch[4])
    c.vline(20, 26, 41, ch[6])
    c.vline(25, 26, 41, wd[2])
    c.hline(19, 26, 26, st[4])
    c.rect(19, 39, 26, 41, kr[2])
    # Port (red, left) & Starboard (green, right) iron quadrantal corrector spheres on brackets!
    c.rect(18, 23, 19, 25, rd[4])
    c.rect(26, 23, 27, 25, gr[4])
    # Domed polished brass binnacle helmet hood (x=20..25, y=18..25)
    c.chamfer_rect(20, 18, 25, 25, 2, og[4])
    c.vline(21, 19, 24, og[5])
    c.hline(21, 24, 18, wh[6])  # frost cap on binnacle dome
    c.px(25, 20, gl[5])  # tiny icicle
    # Dark viewing window recess before outline
    c.rect(21, 21, 24, 24, kr[1])

    c.outline_silhouette(ik[0], 1, 8, 30, 45)
    c.shadow_under(4, 27, 44, 45, cw[0])

    # AFTER outlining: illuminated warm binnacle compass card & night-lamp inside brass hood!
    c.rect(21, 21, 24, 23, og[5])
    c.hline(22, 23, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w04-shp-fun (2x3 = 32x48, Class A)
# Riveted dark-steel and red-banded deck ventilator cowl dusted with sea frost.
# ---------------------------------------------------------------------------
def make_shp_fun() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow-banked bolted steel deck coaming flange (cx=15.0, cy=41.0)
    c.ellipse(15.0, 41.8, 10.5, 3.4, cw[3])
    c.ellipse(15.0, 41.0, 9.5, 2.8, kr[2])
    c.ellipse(15.0, 40.5, 8.5, 2.3, st[3])
    for bx in (8, 11, 15, 19, 22):
        c.px(bx, 41, st[5])
    c.ellipse(9.5, 42.2, 3.5, 1.3, wh[6])

    # Cylindrical riveted dark-steel ventilator trunk (x=10..20, y=21..41)
    for y in range(21, 41):
        is_red_band = (27 <= y <= 32)
        for x in range(10, 21):
            off = x - 15
            if is_red_band:
                col = rd[5] if off <= -3 else (rd[4] if off <= 0 else (rd[3] if off <= 3 else mp[2]))
            else:
                col = kr[4] if off <= -3 else (st[4] if off == -2 else (kr[3] if off <= 1 else kr[1]))
            c.px(x, y, col)
        # Vertical rivet seam & horizontal collar rings
        if y % 3 == 0:
            c.px(12, y, wh[5] if is_red_band else st[5])
    c.hline(9, 21, 26, st[4])
    c.hline(9, 21, 33, kr[2])

    # Bulbous swan-neck dorade ventilator cowl helmet (x=8..24, y=4..22)
    # Back & top curved dark-steel helmet hood
    c.ellipse(14.5, 13.5, 6.8, 8.5, kr[2])
    c.ellipse(14.0, 12.5, 6.0, 7.5, kr[3])
    c.ellipse(12.5, 11.0, 4.0, 5.5, st[4])
    # Flared oval trumpet intake mouth facing front-right (cx=18.2, cy=13.5, rx=5.8, ry=7.2)
    c.ellipse(18.2, 13.5, 6.0, 7.4, st[4])
    # Traditional vermilion-crimson painted ventilator throat interior!
    c.ellipse(18.4, 13.5, 5.0, 6.3, rd[4])
    c.ellipse(17.8, 14.0, 3.8, 5.0, rd[3])
    c.ellipse(17.0, 14.8, 2.5, 3.5, mp[1])
    # Brass rim bead along sunlit left lip of cowl mouth
    for ay in range(8, 19):
        c.px(13 if 10 <= ay <= 17 else 14, ay, st[6])

    # Thick sea-frost snow cap atop cowl crown + hanging cyan icicles under lower lip!
    c.poly([(10, 8), (14, 5), (20, 6), (18, 9), (12, 9)], wh[6])
    c.hline(11, 18, 9, cw[4])
    # Icicles hanging from bottom lip of trumpet cowl (x=17..22, y=20..24)
    c.vline(18, 20, 23, gl[6])
    c.vline(21, 20, 24, wh[6])
    c.px(21, 24, gl[5])

    c.outline_silhouette(ik[0], 3, 3, 28, 45)
    c.shadow_under(7, 23, 44, 45, cw[0])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w04-shp-buo (2x3 = 32x48, Class A)
# Heavy riveted red steel polar channel bell buoy encrusted with icicles.
# ---------------------------------------------------------------------------
def make_shp_buo() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    rd = R["red"]
    mp = R["maple"]
    kr = R["kuro"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Dark polar sea ring & jagged broken ice-floe collar around floating buoy (cy=41)
    c.ellipse(15.5, 41.5, 12.5, 3.8, gl[2])
    c.ellipse(15.5, 41.2, 10.5, 3.0, gl[1])
    # Broken sea-ice chunks floating around waterline
    c.poly([(4, 41), (9, 39), (12, 42), (6, 43)], wh[6])
    c.poly([(20, 42), (25, 39), (28, 41), (24, 43)], cw[4])
    c.hline(12, 19, 43, wh[5])

    # Heavy riveted crimson-steel cylindrical float body (x=7..24, y=28..41)
    for y in range(28, 41):
        for x in range(7, 25):
            off = x - 15.5
            if abs(off) > 8.5:
                continue
            if y >= 39 and abs(off) > 7.0:
                continue
            if off < -4.0:
                col = rd[5]
            elif off < 1.0:
                col = rd[4]
            elif off < 5.0:
                col = rd[3]
            else:
                col = mp[2]
            c.px(x, y, col)
    # Riveted top deck of buoy float (cx=15.5, cy=28.0) + white channel mark
    c.ellipse(15.5, 28.0, 8.5, 2.5, rd[4])
    c.rect(13, 33, 18, 37, wh[5])  # white channel stencil block
    c.vline(15, 34, 36, mp[2])

    # Heavy sea-ice glaze & hanging cyan icicles along float shoulder (y=27..34)
    c.ellipse(14.5, 27.8, 7.8, 1.8, wh[6])
    for ix, ilen in ((8, 32), (10, 34), (12, 31), (19, 33), (22, 35), (23, 32)):
        c.vline(ix, 28, ilen, wh[6] if ix < 16 else cw[4])
        c.px(ix, ilen + 1, gl[5])

    # Tapering 4-strut red steel bell-cage tower above float (y=9..28)
    # Back struts
    c.line(15, 9, 11, 27, mp[2])
    c.line(16, 9, 20, 27, mp[1])
    # Horizontal steel cage rings at y=15 and y=23
    c.hline(12, 19, 15, kr[3])
    c.hline(10, 21, 23, kr[3])

    # Suspended polished brass sea fog-bell inside cage (x=13..18, y=17..22)
    c.rect(14, 17, 17, 19, og[4])
    c.hline(13, 18, 20, og[5])
    c.hline(13, 18, 21, og[3])
    c.px(14, 18, yl[5])
    c.px(15, 22, kr[2])  # clapper

    # Front red steel lattice struts + frozen icicles on crossbar
    c.thick_line(14, 9, 8, 28, 0.7, rd[4])
    c.line(13, 9, 7, 28, rd[5])
    c.thick_line(17, 9, 23, 28, 0.7, rd[3])
    c.px(11, 16, gl[6])
    c.px(19, 16, wh[6])

    # Top lantern cage housing at apex (x=13..18, y=4..9)
    c.rect(13, 8, 18, 9, kr[2])
    c.rect(14, 5, 17, 8, og[2])
    c.hline(13, 18, 4, rd[4])
    c.px(15, 3, st[5])

    c.outline_silhouette(ik[0], 2, 1, 29, 45)
    c.shadow_under(6, 25, 44, 45, ik[1])

    # AFTER outlining: glowing warm golden channel-beacon lamp at buoy top!
    c.rect(14, 5, 17, 7, og[5])
    c.rect(15, 5, 16, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w04-shp-sig (2x4 = 32x64, Class A)
# Guyed white-painted timber flagpole flying a navy-and-gold northern expedition flag.
# ---------------------------------------------------------------------------
def make_shp_sig() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    og = R["orange"]
    yl = R["yellow"]
    wd = R["wood"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    ik = R["ink"]

    # Snow-banked timber mast tabernacle & deck base (y=51..60)
    c.ellipse(14.5, 57.5, 12.0, 3.8, cw[3])
    c.ellipse(14.5, 56.8, 11.0, 3.0, wh[5])
    c.rect(9, 50, 16, 57, wd[3])
    c.rect(10, 50, 15, 56, ch[4])
    c.hline(9, 16, 50, wh[6])  # snow cap on tabernacle box

    # Taut steel guy-shrouds anchored to deck pad-eyes at left (3, 57) & right (26, 57)
    c.line(11, 26, 3, 57, st[4])
    c.line(14, 26, 26, 57, st[3])
    c.rect(2, 56, 4, 58, kr[2])
    c.rect(25, 56, 27, 58, kr[2])

    # Tall white-painted timber signal flagpole (x=11..13, y=4..51)
    c.vline(11, 4, 50, wh[6])
    c.vline(12, 4, 50, wh[5])
    c.vline(13, 4, 50, cw[3])
    # Steel mast band & brass belaying cleat with coiled halyard rope (y=26, y=43..47)
    c.hline(11, 13, 26, st[4])
    c.px(14, 44, og[4])
    c.ellipse(14.8, 46.0, 1.5, 2.2, yl[4])
    # Vertical halyard line running down mast
    c.vline(14, 18, 44, yl[3])
    # Golden ball truck finial at masthead (x=11..13, y=2..4)
    c.rect(11, 2, 13, 4, og[4])
    c.px(11, 2, yl[5])

    # Rippling navy-and-gold Northern Expedition Flag flying to the right (x=14..29, y=5..17)
    for dx in range(0, 16):
        x = 14 + dx
        wave = int(round(math.sin(dx * 0.55) * 1.1))
        y0 = 5 + wave
        y1 = 16 + wave
        fold_shade = math.cos(dx * 0.55) < -0.3
        for y in range(y0, y1 + 1):
            ry = y - y0
            # Golden Nordic cross (vertical bar at dx=4..5, horizontal bar at ry=5..6) + gold top/bottom border
            is_gold_border = (ry == 0 or ry == 11 or dx == 15)
            is_gold_cross = (dx in (4, 5)) or (ry in (5, 6))
            if is_gold_cross:
                col = yl[5] if not fold_shade else og[4]
            elif is_gold_border:
                col = og[4] if not fold_shade else og[3]
            else:
                col = nv[2] if fold_shade else (nv[4] if ry < 5 else nv[3])
            c.px(x, y, col)
    # Bright polar star diamond at cross intersection
    c.px(18, 10, wh[6])
    c.px(19, 11, yl[5])

    c.outline_silhouette(ik[0], 1, 0, 30, 61)
    c.shadow_under(5, 25, 59, 60, cw[0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w04-shp-bel (2x2 = 32x32, Class B)
# Polished brass ship fog-bell hung inside a snow-dusted oak deck frame.
# ---------------------------------------------------------------------------
def make_shp_bel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Frosted deck sill base & oak belfry shoe beams (x=4..27, y=23..27)
    c.ellipse(15.5, 26.2, 12.5, 2.8, cw[3])
    c.rect(5, 24, 26, 26, wd[3])
    c.hline(5, 26, 24, ch[5])
    c.hline(4, 8, 26, wh[6])
    c.hline(23, 27, 26, cw[4])

    # Twin stout oak belfry posts (left x=6..8, right x=23..25, y=7..25) + iron corner gussets
    for px_p in (6, 23):
        c.rect(px_p, 7, px_p + 2, 25, ch[4])
        c.vline(px_p, 7, 24, ch[6])
        c.vline(px_p + 2, 7, 24, wd[2])
        c.rect(px_p, 23, px_p + 2, 25, kr[2])  # iron base bracket
    # Arched/peaked heavy oak lintel crossbeam at top (x=4..27, y=5..9)
    c.chamfer_rect(4, 5, 27, 9, 1, wd[3])
    c.chamfer_rect(5, 5, 26, 8, 1, ch[5])
    # Thick snow cap & tiny frost icicles hanging off oak belfry lintel
    c.hline(6, 24, 4, wh[6])
    c.hline(5, 21, 5, wh[5])
    c.px(9, 9, gl[6])
    c.px(21, 9, wh[6])
    c.px(21, 10, gl[5])

    # Wrought-iron suspension shackle at center of beam (x=15..16, y=9..11)
    c.rect(15, 9, 16, 11, kr[2])
    c.px(15, 10, st[5])

    # Large polished brass ship's fog-bell (x=10..21, y=11..21)
    # Domed crown (y=11..14), waist (y=15..17), flared mouth rim (x=10..21, y=18..20)
    bell_rows = [
        (11, 13, 18),
        (12, 12, 19),
        (13, 12, 19),
        (14, 12, 19),
        (15, 12, 19),
        (16, 11, 20),
        (17, 11, 20),
        (18, 10, 21),
        (19, 10, 21),
    ]
    for by, bx0, bx1 in bell_rows:
        for bx in range(bx0, bx1 + 1):
            off = bx - 15.5
            if off <= -3.5:
                col = og[3]
            elif off <= -1.0:
                col = yl[5] if by in (13, 14, 15, 18) else og[5]
            elif off <= 1.5:
                col = og[4]
            elif off <= 3.5:
                col = og[3]
            else:
                col = og[2]
            c.px(bx, by, col)
    # Dark interior bell cavity under lip + iron clapper ball + white braided bell-rope lanyard!
    c.hline(11, 20, 20, og[1])
    c.rect(15, 20, 16, 21, kr[3])
    c.px(15, 21, st[5])
    # Braided white cotton bell-rope hanging from clapper down to right
    c.line(16, 21, 18, 24, wh[6])
    c.px(18, 25, yl[5])

    c.outline_silhouette(ik[0], 2, 2, 29, 28)
    c.shadow_under(5, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w04-shp-win (3x2 = 48x32, Class B)
# Compact dark-iron deck winch drum with gears and frosted steel cable.
# ---------------------------------------------------------------------------
def make_shp_win() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Frosted deck planks & heavy bolted cast-iron winch bedplate (x=4..43, y=22..27)
    c.poly([(7, 22), (41, 22), (43, 27), (4, 27)], fw[2])
    c.rect(7, 21, 40, 25, kr[1])
    c.hline(7, 40, 21, kr[3])
    for bx in range(9, 39, 6):
        c.px(bx, 24, st[5])
    # Snow patches at bedplate corners
    c.hline(4, 9, 26, wh[6])
    c.hline(38, 43, 26, cw[4])

    # Left steam drive cylinder, copper steam pipe & red stop-valve handwheel (x=5..12, y=11..23)
    c.rect(6, 14, 11, 23, kr[2])
    c.vline(7, 14, 22, kr[4])
    c.hline(6, 11, 14, st[4])
    # Copper steam supply pipe & crimson valve wheel + small white steam wisp
    c.vline(8, 10, 14, og[4])
    c.hline(6, 10, 10, rd[4])
    c.px(8, 10, og[5])
    c.px(5, 8, cw[4])
    c.rect(4, 6, 5, 7, wh[6])

    # Left & right cast-iron A-frame drum bearings (x=12..14 and x=31..33, y=9..23)
    for ax in (12, 31):
        c.rect(ax, 9, ax + 2, 23, kr[2])
        c.vline(ax, 9, 22, kr[4])
        c.px(ax + 1, 14, og[4])  # brass axle bushing

    # Wide central winch drum wound tightly with frosted braided steel cable (x=15..30, y=10..20)
    for x in range(15, 31):
        groove = ((x - 15) % 2 == 0)
        for y in range(10, 21):
            if y <= 11:
                col = wh[6] if groove else st[5]
            elif y <= 14:
                col = st[6] if groove else st[4]
            elif y <= 18:
                col = st[4] if groove else kr[3]
            else:
                col = kr[2]
            c.px(x, y, col)
    # Rime frost & ice crystals across upper cable wraps + cable paying out forward
    c.hline(17, 24, 10, wh[6])
    c.hline(25, 29, 11, gl[6])
    c.line(21, 20, 24, 26, st[5])
    c.line(22, 20, 25, 26, kr[3])

    # Large toothed cast-iron bull gear on right (cx=35.5, cy=15.0, rx=3.5, ry=6.0) + gypsy warping head (x=38..42)
    c.ellipse(35.5, 15.0, 3.5, 6.0, kr[2])
    c.ellipse(35.2, 15.0, 2.5, 4.8, kr[4])
    # Gear teeth notches around rim
    for gy in range(9, 22, 2):
        c.px(35, gy, st[5])
        c.px(38, gy, kr[3])
    # Flared iron warping capstan end sticking out right (x=38..42, y=13..18)
    c.poly([(38, 14), (42, 13), (42, 18), (38, 17)], kr[3])
    c.hline(38, 42, 13, st[5])

    c.outline_silhouette(ik[0], 2, 4, 45, 29)
    c.shadow_under(6, 42, 28, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w04-shp-lfg (2x2 = 32x32, Class B)
# Timber wharf post holding red-and-white lifebuoy ring and long wooden ice-hook pole.
# ---------------------------------------------------------------------------
def make_shp_lfg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow-banked wharf deck apron
    c.ellipse(15.0, 26.0, 11.5, 3.0, cw[3])
    c.ellipse(14.5, 25.3, 10.5, 2.4, wh[5])

    # Stout weathered spruce wharf bollard/post (x=12..17, y=5..25)
    c.rect(12, 5, 17, 25, wd[3])
    c.vline(12, 5, 24, cd[5])
    c.vline(13, 5, 24, cd[4])
    c.vline(17, 5, 24, wd[1])
    # Snow cap perched atop post head + iron mounting hook
    c.ellipse(14.5, 5.0, 3.2, 1.3, wh[6])
    c.hline(12, 17, 6, cw[4])
    c.px(14, 9, kr[2])

    # Classic circular Red-and-White quartered lifebuoy ring hung on post front (cx=14.5, cy=16.5)
    lcx, lcy = 14.5, 16.5
    for y in range(9, 25):
        for x in range(7, 23):
            dx = x - lcx
            dy = y - lcy
            r = math.sqrt(dx * dx + dy * dy)
            if 2.3 <= r < 3.2:
                # Crisp dark inner ring contour so the lifebuoy center hole reads clearly against the post
                c.px(x, y, wd[0])
            elif 3.2 <= r <= 6.8:
                # Diagonal quartering: top & bottom red, left & right white!
                is_red_q = abs(dy) >= abs(dx)
                light = (-dx - dy) / 10.0
                if abs(abs(dx) - abs(dy)) < 0.8:
                    # Canvas whipping band between quarters
                    col = cw[3]
                elif is_red_q:
                    col = rd[5] if light > 0.2 else (rd[4] if light > -0.2 else mp[2])
                else:
                    col = wh[6] if light > 0.1 else (wh[5] if light > -0.25 else cw[3])
                c.px(x, y, col)
    # Looped hemp grab-line beckets around outer perimeter of lifebuoy
    for gx, gy in ((14, 9), (22, 16), (15, 24), (7, 17)):
        c.px(gx, gy, yl[4])

    # Long ash-wood polar ice-hook / gaff pole leaning diagonally across right side (from (7,26) up-right to (24,4))
    c.thick_line(7, 26, 22, 7, 0.8, ch[6])
    c.line(8, 26, 23, 7, wd[3])
    # Forged steel boat-hook pike spike & curved ice-gaff hook at top-right (x=21..26, y=3..8)
    c.line(22, 7, 24, 3, st[6])  # straight ice pike point
    c.px(24, 3, wh[6])
    c.line(22, 6, 26, 7, st[5])  # curved side gaff hook
    c.px(26, 8, st[4])
    c.px(21, 8, kr[3])  # steel socket ferrule

    c.outline_silhouette(ik[0], 3, 1, 29, 28)
    c.shadow_under(6, 24, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# Batch registry & strict QA verification
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w04-shp-lht", 3, 5, "Class A", make_shp_lht),
    ("sn-w04-shp-bot", 4, 2, "Class B", make_shp_bot),
    ("sn-w04-shp-cap", 2, 2, "Class B", make_shp_cap),
    ("sn-w04-shp-whl", 2, 3, "Class A", make_shp_whl),
    ("sn-w04-shp-fun", 2, 3, "Class A", make_shp_fun),
    ("sn-w04-shp-buo", 2, 3, "Class A", make_shp_buo),
    ("sn-w04-shp-sig", 2, 4, "Class A", make_shp_sig),
    ("sn-w04-shp-bel", 2, 2, "Class B", make_shp_bel),
    ("sn-w04-shp-win", 3, 2, "Class B", make_shp_win),
    ("sn-w04-shp-lfg", 2, 2, "Class B", make_shp_lfg),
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
    cell_w, cell_h = 340, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN04 Polar Expedition Camp - Batch sn04_b05 Icebreaker Deck, Lifeboat & Lighthouse (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 54, 255),
            outline=(68, 88, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 92, 120, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 92, 120, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(106, 132, 162, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 48, 68, 255), outline=(112, 140, 172, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 175, 194, 255))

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

    verify_against_catalog("sn04_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
