#!/usr/bin/env python3
"""1-Pass pixel-art generator for WF01 batch wf01_b04.

Slug: wf01_stable_camp_outpost_craft / Batch: wf01_b04
Title: 레인저 감시초소·방책·봉화대·화살과녁·경계탑 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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
# 1. wf-w01-out-twr (3x5 = 48x80, Class C)
# Stilted timber frontier ranger lookout watchtower with slatted parapet, ladder, and fluttering green pennant.
# ---------------------------------------------------------------------------
def make_out_twr() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    md = R["midori"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]

    # Rear stilt legs & rear X-cross bracing (y=44..71)
    c.line(12, 43, 10, 70, wd[2])
    c.line(35, 43, 37, 70, wd[2])
    c.line(11, 46, 36, 67, dw[2])
    c.line(36, 46, 11, 67, dw[2])

    # Mossy stone footing pads for front & rear stilts
    for fx, fy in ((10, 70), (37, 70), (8, 74), (39, 74)):
        c.ellipse(fx, fy, 3.5, 1.8, sn[3])
        c.px(fx - 1, fy - 1, sn[5])
    c.px(7, 74, ms[4])
    c.px(38, 74, ms[3])

    # Front splayed peeled-log stilts + heavy X-brace & rope lashings (y=43..74)
    c.line(11, 43, 7, 73, wd[3])
    c.line(12, 43, 8, 73, cd[5])
    c.line(35, 43, 39, 73, wd[3])
    c.line(36, 43, 40, 73, cd[4])
    # Front diagonal cross-braces + horizontal girt tie
    c.line(10, 47, 38, 70, wd[3])
    c.line(37, 47, 9, 70, cd[4])
    c.hline(9, 38, 58, cd[4])
    c.rect(22, 57, 25, 59, sw[4])  # Center X-lashing

    # Wooden access ladder climbing front-left of tower (x=15..21, y=42..75)
    c.line(16, 42, 14, 75, cd[5])
    c.line(21, 42, 19, 75, cd[4])
    for ry in range(46, 74, 4):
        shift = (ry - 42) // 16
        c.hline(16 - shift, 20 - shift, ry, cd[6])

    # Lookout cabin rear posts & dark interior shade (y=21..36)
    c.rect(10, 21, 11, 35, wd[2])
    c.rect(36, 21, 37, 35, wd[2])
    c.rect(11, 31, 36, 35, dw[1])  # Visible 3/4 deck floor interior

    # Front cabin roof support posts
    c.rect(8, 21, 9, 36, cd[5])
    c.rect(38, 21, 39, 36, cd[4])

    # 3/4 Lookout platform floor joists & slatted timber parapet wall (x=6..41, y=33..44)
    c.hline(7, 40, 33, cd[6])  # Top handrail
    c.rect(7, 34, 40, 42, wd[3])
    for px0 in range(8, 40, 4):
        c.rect(px0, 35, px0 + 2, 41, cd[4])
        c.vline(px0, 35, 41, cd[5])
    # Heavy cantilevered deck floor beam ledge
    c.rect(6, 42, 41, 44, wd[2])
    c.hline(6, 41, 42, cd[5])

    # Glowing brass watch lantern suspended from front-right eave (x=40..43, y=23..29)
    c.hline(39, 42, 22, R["steel"][3])
    c.rect(40, 24, 42, 27, og[4])
    c.hline(40, 42, 23, yl[3])

    # Pitched 4-slope cedar-shingle lookout roof (x=4..43, y=10..22)
    c.poly([(16, 10), (31, 10), (43, 21), (4, 21)], cd[4])
    c.poly([(16, 10), (24, 10), (24, 21), (4, 21)], cd[5])  # Sunlit left slope
    for sy in (13, 16, 19):
        c.hline(16 - (sy - 10), 31 + (sy - 10), sy, wd[3])
    c.hline(4, 43, 21, wd[2])

    # Fluttering forest-green & gold ranger pennant at roof peak (y=3..10)
    c.vline(23, 3, 10, wd[3])
    c.poly([(24, 3), (35, 5), (31, 7), (35, 9), (24, 9)], md[4])
    c.hline(24, 32, 4, fl[5])
    c.px(26, 6, yl[5])

    c.shadow_under(6, 41, 75, 76, sn[1])
    c.outline_silhouette(dw[0])

    # Post-outline watch lantern flame highlight
    c.px_if_opaque(41, 25, cr_hi := R["cream"][6])
    c.px_if_opaque(41, 26, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w01-out-bcn (3x3 = 48x48, Class B)
# Stone-platform frontier ridge warning beacon brazier stacked high with blazing orange signal flames.
# ---------------------------------------------------------------------------
def make_out_bcn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sn = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    st = R["steel"]
    kr = R["kuro"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]

    # Stepped mossy fieldstone beacon plinth (x=6..41, y=28..43)
    # 3/4 Top stone platform plane (y=28..34)
    c.poly([(10, 28), (37, 28), (41, 34), (6, 34)], sn[4])
    c.hline(10, 37, 28, sn[6])
    # Coursed stone masonry front & battered plinth base (y=35..43)
    c.poly([(6, 35), (41, 35), (43, 43), (4, 43)], sn[3])
    c.hline(6, 41, 35, sn[5])
    c.hline(5, 42, 39, sn[2])
    for vx in (13, 22, 31):
        c.vline(vx, 35, 38, sn[1])
        c.vline(vx + 4, 39, 43, sn[1])
    # Moss patches on cool lower blocks
    c.rect(7, 40, 10, 42, ms[3])
    c.px(8, 40, ms[4])
    c.rect(35, 41, 38, 42, ms[2])

    # Wrought-iron brazier legs & heavy riveted iron cage basket (x=12..35, y=18..32)
    for lx in (15, 23, 31):
        c.rect(lx, 28, lx + 1, 32, kr[2])
    c.poly([(12, 19), (35, 19), (32, 28), (15, 28)], kr[2])
    c.hline(12, 35, 19, st[4])
    c.hline(14, 33, 24, st[3])
    c.hline(15, 32, 28, st[2])

    # Stacked pitch-pine signal logs & red-hot ember bed inside cage
    c.line(15, 25, 31, 20, wd[3])
    c.line(16, 20, 32, 25, cd[4])
    c.ellipse(23.5, 23, 7, 3, rd[3])

    # Roaring multi-tongued orange-gold warning beacon flames rising high (y=4..22)
    c.poly([(14, 20), (17, 10), (21, 14), (24, 4), (27, 13), (31, 9), (33, 20)], rd[3])
    c.poly([(16, 20), (18, 12), (21, 15), (24, 6), (27, 14), (30, 11), (31, 20)], og[4])
    c.poly([(19, 20), (21, 13), (24, 9), (27, 14), (29, 20)], yl[4])

    # Vertical iron cage ribs overlapping lower fire base for authentic brazier depth
    for rx in (15, 19, 24, 28, 32):
        c.vline(rx, 19, 28, kr[1])
        c.px(rx, 19, st[5])

    c.shadow_under(4, 43, 43, 45, sn[1])
    c.outline_silhouette(kr[0])

    # Post-outline blazing white-hot/gold beacon flame core & flying sparks
    for fx, fy, fcol in (
        (24, 8, yl[5]), (24, 11, R["cream"][6]), (23, 13, R["cream"][6]), (25, 14, yl[5]),
        (22, 16, yl[5]), (26, 16, yl[5]), (18, 14, yl[4]), (29, 13, yl[4]),
        (20, 22, og[5]), (24, 22, yl[5]), (27, 22, og[5]),
        (21, 6, og[5]), (28, 7, og[4]),
    ):
        c.px_if_opaque(fx, fy, fcol)
    return c


# ---------------------------------------------------------------------------
# 3. wf-w01-out-bar (3x2 = 48x32, Class B)
# Rugged lashed sharpened-log frontier outpost palisade defense barrier reinforced with rope.
# ---------------------------------------------------------------------------
def make_out_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    sw = R["straw"]
    sn = R["stone"]

    # Rear diagonal brace struts anchoring barricade to ground (y=12..26)
    for bx in (10, 23, 36):
        c.line(bx, 13, bx + 4, 26, wd[2])
        c.line(bx + 1, 13, bx + 5, 26, dw[2])

    # Row of 8 angled sharpened cedar palisade logs pointing forward-upward (x=5..42, y=4..27)
    stake_xs = [6, 11, 16, 21, 26, 31, 36, 40]
    for idx, sx in enumerate(stake_xs):
        y_tip = 5 + (idx % 2)
        # Log bark shaft tilting slightly up-left from base (sx+2, 27) to (sx, y_tip+4)
        for dy in range(y_tip + 4, 27):
            off = (dy - (y_tip + 4)) // 7
            c.px(sx + off, dy, cd[4])
            c.px(sx + off + 1, dy, wd[3])
            c.px(sx + off + 2, dy, wd[2])
        # Whittled pale heartwood conical spike tip
        c.poly([(sx + 1, y_tip), (sx + 3, y_tip + 4), (sx, y_tip + 4)], cd[6])
        c.px(sx + 1, y_tip, cr[5])

    # Horizontal cross-log binder lashed tightly across front of stakes (y=17..19)
    c.rect(4, 17, 43, 19, cd[4])
    c.hline(4, 43, 17, cd[5])
    c.hline(4, 43, 19, wd[2])
    # Heavy X-pattern hemp rope lashings at every stake intersection
    for sx in stake_xs:
        c.rect(sx + 1, 16, sx + 2, 20, sw[4])
        c.px(sx + 1, 17, sw[5])

    # Wedged fieldstones along base
    for rx in (8, 20, 34):
        c.ellipse(rx, 27, 2.5, 1.5, sn[3])
        c.px(rx - 1, 26, sn[5])

    c.shadow_under(5, 43, 28, 29, sn[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w01-out-tgt (2x2 = 32x32, Class B)
# Round coiled-straw frontier archery target painted with red-and-white rings pierced by three feathered arrows.
# ---------------------------------------------------------------------------
def make_out_tgt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    wh = R["white"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]

    # Tripod timber easel legs (rear prop leg + twin front legs)
    c.line(16, 7, 24, 26, wd[2])
    c.line(11, 19, 7, 28, wd[3])
    c.line(12, 19, 8, 28, cd[5])
    c.line(19, 19, 22, 28, wd[3])
    c.line(20, 19, 23, 28, cd[4])

    # Thick 3/4 coiled-straw target disc (back straw thickness at cx=16.5, front painted face at cx=15)
    c.ellipse(16.5, 14.5, 8.5, 8.5, sw[2])
    c.ellipse(15.5, 14, 8.5, 8.5, sw[4])
    # Concentric painted archery rings: White -> Blue -> Red -> Gold bullseye
    c.ellipse(15, 14, 7.2, 7.2, wh[5])
    c.ellipse(15, 14, 5.4, 5.4, bl[3])
    c.ellipse(15, 14, 3.6, 3.6, rd[3])
    c.ellipse(15, 14, 1.8, 1.8, yl[4])
    c.px(15, 14, yl[5])

    # Wooden support ledge under target disc
    c.hline(7, 23, 22, cd[4])

    # Three feathered arrows embedded into bullseye & inner red ring from right/front-right
    arrows = [
        (15, 14, 24, 10, rd[4]),
        (14, 16, 23, 14, wh[6]),
        (16, 12, 25, 7, wh[6]),
    ]
    for x_hit, y_hit, x_tail, y_tail, fcol in arrows:
        c.px(x_hit, y_hit, dw[0])  # Impact puncture hole
        c.line(x_hit + 1, y_hit, x_tail, y_tail, cd[5])
        c.px(x_tail, y_tail - 1, fcol)
        c.px(x_tail - 1, y_tail + 1, fcol)

    c.shadow_under(6, 25, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w01-out-rck (2x2 = 32x32, Class B)
# Heavy weathered timber ranger garrison rack holding steel spears, broadswords, and kite shields.
# ---------------------------------------------------------------------------
def make_out_rck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    yl = R["yellow"]
    md = R["midori"]

    # Heavy notched oak A-frame rack uprights, bottom tray & upper notched rail
    for px0 in (5, 25):
        c.rect(px0, 9, px0 + 1, 27, wd[3])
        c.vline(px0, 9, 27, cd[5])
    c.rect(4, 13, 27, 14, cd[4])
    c.rect(4, 24, 27, 26, wd[3])
    c.hline(4, 27, 24, cd[4])

    # Two tall steel-tipped ranger spears on left (x=8, 12, y=3..24)
    for sx in (8, 12):
        c.vline(sx, 7, 24, cd[5])
        c.poly([(sx, 2), (sx + 1, 6), (sx - 1, 6)], st[4])
        c.vline(sx, 3, 6, st[6])

    # Two ranger steel broadswords with brass crossguards in middle slots (x=16, 20)
    for bx in (16, 20):
        c.vline(bx, 11, 24, st[4])
        c.vline(bx, 11, 18, st[5])
        c.hline(bx - 1, bx + 1, 10, yl[4])  # Brass crossguard
        c.vline(bx, 8, 9, R["cha"][3])      # Leather grip
        c.px(bx, 7, yl[4])                  # Pommel

    # Heraldic green-and-gold frontier kite shield leaning against front-right (x=19..27, y=15..27)
    c.poly([(19, 16), (27, 16), (26, 23), (23, 27), (20, 23)], st[4])
    c.poly([(20, 17), (26, 17), (25, 22), (23, 25), (21, 22)], md[3])
    c.vline(23, 17, 25, yl[4])
    c.hline(20, 26, 20, yl[4])

    c.shadow_under(4, 28, 27, 28, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(8, 4, R["white"][6])
    c.px_if_opaque(23, 20, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w01-out-flg (2x4 = 32x64, Class C)
# Tall peeled-pine frontier garrison flagpole flying a royal-blue and gold crest swallowtail banner.
# ---------------------------------------------------------------------------
def make_out_flg() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sn = R["stone"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    cr = R["cream"]

    # Stepped octagonal masonry & timber garrison plinth at base (x=4..16, y=51..59)
    c.rect(4, 55, 16, 59, sn[3])
    c.hline(4, 16, 55, sn[5])
    c.rect(6, 51, 14, 54, sn[4])
    c.hline(6, 14, 51, sn[6])
    c.px(5, 58, R["moss"][3])

    # Tall straight peeled-pine flagpole (x=9..11, y=5..50) + golden spearhead finial
    c.rect(9, 5, 11, 50, wd[3])
    c.vline(9, 5, 50, cd[5])
    c.vline(10, 5, 50, cd[4])
    # Halyard rope & cleat on lower mast
    c.vline(12, 8, 42, cr[4])
    c.hline(11, 13, 42, R["steel"][4])
    # Brass finial
    c.poly([(10, 2), (12, 5), (8, 5)], yl[4])

    # Sweeping royal-blue & gold swallowtail frontier knight banner (x=12..28, y=7..31)
    for x in range(12, 29):
        wave = int(round(1.3 * math.sin((x - 12) / 3.2)))
        y0 = 8 + wave
        # Swallowtail V-cut on outer fly edge (x >= 24)
        y1 = 23 + wave
        for y in range(y0, y1 + 1):
            if x >= 24 and abs((y - y0) - 7) <= (x - 23):
                continue
            # Gold top/bottom border, sunlit/shaded royal blue field
            if y == y0 or y == y1:
                col = yl[4]
            elif (x - 12) % 8 < 4:
                col = bl[4] if y < y0 + 8 else bl[3]
            else:
                col = bl[3] if y < y0 + 8 else nv[3]
            c.px(x, y, col)

    # Embroidered golden knight sun/sword crest on banner hoist field (x=15..20, y=12..19)
    c.vline(17, 12, 19, yl[5])
    c.hline(15, 19, 15, yl[5])
    c.px(16, 14, cr[6])
    c.px(18, 16, yl[4])

    c.shadow_under(4, 17, 59, 60, sn[1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(10, 3, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w01-out-bth (3x3 = 48x48, Class B)
# Small frontier road checkpoint timber booth with shingled awning, lantern, and drop-bar post.
# ---------------------------------------------------------------------------
def make_out_bth() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    sn = R["stone"]

    # Guard booth stone base & timber cabin walls on left (x=5..27, y=15..42)
    c.rect(5, 40, 27, 42, sn[3])
    c.rect(6, 16, 26, 39, wd[3])
    for vx in range(7, 26, 4):
        c.vline(vx, 16, 39, cd[4])

    # Open guard inspection window with wooden sill shelf & ledger (x=9..23, y=19..28)
    c.rect(9, 19, 23, 27, dw[0])
    c.rect(8, 27, 24, 29, cd[5])  # Window counter sill
    c.rect(11, 26, 15, 27, cr[5])  # Checkpoint passbook

    # Sloped cedar-shingle booth roof & front awning (x=3..29, y=7..17)
    c.poly([(7, 7), (25, 7), (29, 16), (3, 16)], cd[4])
    c.poly([(7, 7), (16, 7), (16, 16), (3, 16)], cd[5])
    c.hline(6, 26, 10, wd[3])
    c.hline(4, 28, 13, wd[3])
    c.hline(3, 29, 16, wd[2])

    # Glowing brass checkpoint lantern hung on right corner of booth (x=27..30, y=18..24)
    c.hline(26, 29, 17, R["steel"][3])
    c.rect(28, 19, 30, 22, og[4])
    c.hline(28, 30, 18, yl[3])

    # Road checkpoint pivot post & striped red-and-cream drop-bar barrier on right (x=29..45, y=28..42)
    c.rect(30, 29, 33, 42, wd[3])
    c.vline(30, 29, 42, cd[5])
    # Stone counterweight block on left end of bar + striped barrier pole extending right
    c.rect(27, 32, 29, 35, sn[4])
    for x in range(29, 45):
        col = rd[4] if ((x - 29) // 3) % 2 == 0 else cr[6]
        c.px(x, 33, col)
        c.px(x, 34, rd[3] if col == rd[4] else cr[4])
    c.px(31, 33, R["steel"][5])  # Iron pivot bolt

    c.shadow_under(5, 35, 42, 44, sn[1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(29, 20, cr[6])
    c.px_if_opaque(29, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w01-out-hrn (2x2 = 32x32, Class B)
# Timber watchpost stand holding an oversized carved warhorn and hide-head alarm signal drum.
# ---------------------------------------------------------------------------
def make_out_hrn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # Timber watchpost frame: left & center Y-cradle posts + drum platform (y=7..28)
    c.rect(4, 25, 27, 27, wd[3])
    c.hline(4, 27, 25, cd[4])
    for px0 in (6, 17):
        c.rect(px0, 10, px0 + 1, 25, wd[3])
        c.vline(px0, 10, 25, cd[5])

    # Oversized curved carved ivory-and-bronze warhorn cradled across upper Y-posts (x=4..22, y=4..14)
    # Sweeping horn arc from narrow mouthpiece (4, 9) dipping to (12, 12) and flaring to wide bell (21, 7)
    c.poly([(4, 9), (11, 10), (19, 5), (21, 11), (12, 13), (4, 10)], cr[5])
    c.line(5, 9, 18, 6, cr[6])
    # Bronze mouthpiece, middle strap band & flared bell rim
    c.vline(4, 9, 10, yl[4])
    c.vline(12, 10, 13, yl[4])
    c.line(19, 5, 21, 11, yl[4])
    c.ellipse(20.5, 8, 1.5, 3, og[3])
    c.px(21, 8, dw[0])  # Hollow horn bell interior

    # Rawhide-head frontier alarm signal drum on right side of stand (x=17..28, y=15..26)
    c.rect(18, 17, 27, 25, rd[3])
    c.rect(18, 17, 22, 25, rd[4])
    # Zigzag rawhide tension cords across red drum shell
    for dx in range(18, 26, 2):
        c.line(dx, 18, dx + 2, 24, cr[4])
    # Taut circular 3/4 hide drumhead + padded beater mallet
    c.ellipse(22.5, 17, 4.8, 2.2, cr[5])
    c.ellipse(22, 16.8, 3.2, 1.3, cr[6])
    c.line(21, 17, 26, 13, cd[5])
    c.ellipse(21, 17, 1.5, 1.2, R["cha"][3])

    c.shadow_under(4, 28, 27, 28, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(19, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w01-out-bnt (3x3 = 48x48, Class B)
# Shingled wooden trailhead ranger noticeboard covered with monster-hunt bounties and region maps.
# ---------------------------------------------------------------------------
def make_out_bnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    kn = R["kinari"]
    rd = R["red"]
    md = R["midori"]
    gl = R["glass"]
    sn = R["stone"]
    yl = R["yellow"]
    og = R["orange"]

    # Mossy stone collars & twin heavy cedar support posts (x=7..10 & 37..40, y=12..43)
    for bx in (8, 38):
        c.ellipse(bx + 0.5, 42, 4, 2, sn[3])
        c.rect(bx, 12, bx + 2, 41, wd[3])
        c.vline(bx, 12, 41, cd[5])

    # Framed wooden noticeboard backing panel (x=9..38, y=14..33)
    c.rect(9, 14, 38, 33, wd[2])
    c.rect(11, 16, 36, 31, fw[2])
    c.hline(9, 38, 33, cd[5])  # Lower rain ledge

    # Pinned notices:
    # 1) Left: Region trail map parchment (x=12..20, y=17..25)
    c.rect(12, 17, 20, 25, cr[5])
    c.rect(13, 18, 19, 24, md[4])
    c.line(13, 23, 19, 19, gl[4])  # Blue river on map
    c.px(16, 17, rd[4])            # Red tack

    # 2) Center: Large Monster-Hunt Bounty Poster with beast silhouette & red wax seal (x=22..29, y=17..28)
    c.rect(22, 17, 29, 28, cr[6])
    c.rect(23, 19, 28, 23, dw[1])  # Wanted beast portrait box
    c.px(24, 20, yl[5])            # Glowing monster eyes sketch
    c.px(27, 20, yl[5])
    c.hline(23, 27, 25, wd[3])
    c.px(28, 27, rd[4])            # Crimson wax seal

    # 3) Right & Bottom-Left: Smaller reward bills (x=31..35, y=18..24 & x=14..19, y=26..30)
    c.rect(31, 18, 35, 24, kn[4])
    c.hline(32, 34, 20, wd[3])
    c.px(33, 18, rd[3])
    c.rect(14, 27, 19, 30, cr[4])
    c.px(16, 27, yl[4])

    # Hanging trail lantern on left post (x=4..6, y=18..24)
    c.hline(5, 7, 17, R["steel"][3])
    c.rect(4, 19, 6, 22, og[4])
    c.hline(4, 6, 18, yl[3])

    # Wide pitched cedar-shingle shelter roof (x=4..43, y=4..14)
    c.poly([(9, 4), (38, 4), (43, 14), (4, 14)], cd[4])
    c.hline(9, 38, 4, cd[6])
    c.hline(7, 40, 8, wd[3])
    c.hline(6, 41, 11, wd[3])
    c.hline(4, 43, 14, wd[2])

    c.shadow_under(5, 42, 43, 44, sn[1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(5, 20, cr[6])
    c.px_if_opaque(5, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w01-out-sgn (2x3 = 32x48, Class B)
# Crossroads timber wayfinding signpost pointing four painted directional arrow boards.
# ---------------------------------------------------------------------------
def make_out_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    md = R["midori"]
    bl = R["blue"]
    rd = R["red"]
    sn = R["stone"]
    ms = R["moss"]

    # Mossy crossroads stone cairn & carved milestone at base (x=7..23, y=37..44)
    c.ellipse(15, 42, 7, 2.5, sn[3])
    c.ellipse(14, 41, 5.5, 2, sn[4])
    c.rect(17, 37, 21, 42, sn[5])  # Small carved stone mile-marker
    c.px(10, 41, ms[4])
    c.px(11, 42, ms[3])

    # Sturdy central peeled-cedar post (x=14..16, y=5..41) + wooden cap finial
    c.rect(14, 6, 16, 41, wd[3])
    c.vline(14, 6, 41, cd[5])
    c.rect(13, 4, 17, 5, cd[6])

    # 1) Upper-Left arrow board (forest green — ranger trail, y=8..12, x=4..14)
    c.poly([(4, 10), (7, 8), (14, 8), (14, 12), (7, 12)], md[4])
    c.hline(7, 13, 8, md[5])
    c.hline(8, 12, 10, cr[6])

    # 2) Upper-Right arrow board (warm cedar — town/stables, y=13..17, x=16..27)
    c.poly([(16, 13), (24, 13), (27, 15), (24, 17), (16, 17)], cd[4])
    c.hline(17, 24, 13, cd[6])
    c.hline(18, 23, 15, cr[6])

    # 3) Lower-Left arrow board (royal blue — river/shrine, y=19..23, x=5..14)
    c.poly([(5, 21), (8, 19), (14, 19), (14, 23), (8, 23)], bl[4])
    c.hline(8, 13, 21, cr[6])

    # 4) Lower-Right arrow board (crimson/amber — highland pass, y=24..28, x=16..26)
    c.poly([(16, 24), (23, 24), (26, 26), (23, 28), (16, 28)], rd[3])
    c.hline(17, 23, 24, rd[4])
    c.hline(18, 22, 26, cr[5])

    c.shadow_under(8, 23, 43, 44, sn[1])
    c.outline_silhouette(dw[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w01-out-twr", 3, 5, "Class C", make_out_twr),
    ("wf-w01-out-bcn", 3, 3, "Class B", make_out_bcn),
    ("wf-w01-out-bar", 3, 2, "Class B", make_out_bar),
    ("wf-w01-out-tgt", 2, 2, "Class B", make_out_tgt),
    ("wf-w01-out-rck", 2, 2, "Class B", make_out_rck),
    ("wf-w01-out-flg", 2, 4, "Class C", make_out_flg),
    ("wf-w01-out-bth", 3, 3, "Class B", make_out_bth),
    ("wf-w01-out-hrn", 2, 2, "Class B", make_out_hrn),
    ("wf-w01-out-bnt", 3, 3, "Class B", make_out_bnt),
    ("wf-w01-out-sgn", 2, 3, "Class B", make_out_sgn),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 21, 18, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "WF01 Wild Frontier - Batch wf01_b04 Ranger Watchtower, Beacon & Outpost Defenses (4x QA | fable-city.json)",
        fill=(244, 236, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 32, 28, 255),
            outline=(86, 76, 66, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 326
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 48, 44, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 58, 52, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 78, 70, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 78, 70, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 106, 92, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 36, 255), outline=(126, 112, 96, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(190, 176, 158, 255))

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
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
