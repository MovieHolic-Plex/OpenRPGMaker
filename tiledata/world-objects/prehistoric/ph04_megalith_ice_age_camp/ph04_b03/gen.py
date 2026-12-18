#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH04 batch ph04_b03.

Slug: ph04_megalith_ice_age_camp / Batch: ph04_b03
Title: 원시 이동수단·통나무 뗏목·트라보아 끌개·밧줄 다리·도르래 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def outline_opaque(
        self,
        col: tuple[int, int, int, int],
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if snap[y, x] == 255:
                    touch_clear = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if not (0 <= nx < self.w and 0 <= ny < self.h) or snap[ny, nx] == 0:
                            touch_clear = True
                            break
                    if touch_clear:
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w04-veh-rft (4x3 = 64x48, Class B)
# Broad buoyant raft of lashed cedar logs fitted with a steering pole and reed supply pack.
# ---------------------------------------------------------------------------
def make_veh_rft() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sw = R["straw"]
    cha = R["cha"]
    fol = R["foliage"]
    md = R["midori"]
    aka = R["aka"]
    ink = R["ink"]

    # Buoyant water/ground contact shadow
    c.shadow_ellipse(32.0, 39.5, 27.5, 5.0, ink[0])

    # 6 Parallel heavy buoyant cedar logs arranged front-to-back in 3/4 view (y=14..38)
    log_specs = [
        (14, 7, 56),
        (18, 5, 58),
        (22, 4, 59),
        (26, 6, 57),
        (30, 4, 58),
        (34, 6, 56),
    ]
    for idx_l, (ly, lx0, lx1) in enumerate(log_specs):
        for dy in range(4):
            y = ly + dy
            for x in range(lx0, lx1 + 1):
                g = (x * 17 + idx_l * 29) % 11
                if dy == 0:
                    col = cd[5] if g < 7 else cd[4]
                elif dy == 1:
                    col = cd[4] if g < 6 else wd[4]
                elif dy == 2:
                    col = wd[3] if g < 7 else wd[2]
                else:
                    col = dw[2] if idx_l < 5 else dw[1]
                c.px(x, y, col)
        # Front-most log shows extra 2px wet submerged hull front elevation (y=38..39)
        if idx_l == 5:
            c.hline(lx0 + 1, lx1 - 1, 38, wd[2])
            c.hline(lx0 + 2, lx1 - 2, 39, dw[1])
        # Cut cedar end-grain hearts on left & right ends of each log!
        for ex in (lx0, lx0 + 1):
            c.px(ex, ly + 1, cd[6])
            c.px(ex, ly + 2, cd[5])
        for ex in (lx1 - 1, lx1):
            c.px(ex, ly + 1, cd[5])
            c.px(ex, ly + 2, cd[4])

    # Two transverse cross-bracing logs lashed across the 6 main logs (x=14..17 and x=46..49, y=13..38)
    for cx0 in (14, 46):
        for y in range(13, 39):
            c.px(cx0, y, cd[5])
            c.px(cx0 + 1, y, cd[4])
            c.px(cx0 + 2, y, wd[3])
            c.px(cx0 + 3, y, dw[2])
        # Cross-beam front end-grain at y=37..38
        c.rect(cx0, 37, cx0 + 2, 38, cd[6])
        c.px(cx0 + 1, 38, wd[4])

    # Woven reed & hide supply pack strapped in center-back of raft deck (x=22..38, y=9..23)
    for y in range(9, 24):
        ins = 2 if y == 9 else (1 if y in (10, 23) else 0)
        for x in range(22 + ins, 38 - ins + 1):
            weave = (x + y) % 2
            if y <= 14:
                # 3/4 Top of woven reed chest/pack
                col = sw[5] if (weave == 0 and x < 33) else sw[4]
            elif y == 15:
                col = cha[5]  # leather lid trim
            else:
                # Front woven wall of supply pack
                col = sw[3] if (weave == 0 and x < 34) else sw[2]
            c.px(x, y, col)
    # Terracotta water gourd lashed beside the reed pack (x=38..43, y=16..23)
    c.ellipse(40.5, 20.5, 2.8, 2.6, aka[4])
    c.ellipse(40.2, 19.8, 1.8, 1.6, aka[6])
    c.rect(40, 16, 41, 17, sw[4])  # cork stopper

    c.outline_opaque(dw[0], 0, 0, 63, 41)

    # Braided emerald vine knots at every cross-log intersection + long steering pole AFTER outlining!
    for cx0 in (14, 46):
        for ly, _, _ in log_specs:
            c.px(cx0, ly + 1, fol[4])
            c.px(cx0 + 1, ly + 2, md[5])
            c.px(cx0 + 2, ly + 1, fol[3])

    # Cargo bindings on reed supply pack
    c.vline(26, 10, 22, cha[3])
    c.vline(34, 10, 22, cha[3])
    c.hline(23, 37, 15, cha[4])

    # Long hardwood steering pole / sweep oar resting diagonally across front deck (x=15..53, y=27..35)
    c.line(15, 34, 45, 28, fw[4])
    c.line(15, 35, 45, 29, fw[2])
    # Broad carved steering paddle blade on right end (x=45..53, y=26..30)
    for bx in range(45, 54):
        c.vline(bx, 27, 29, fw[5] if bx < 50 else fw[4])
    c.hline(46, 52, 30, dw[1])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w04-veh-can (4x2 = 64x32, Class B)
# Sleek fire-hollowed dark cedar dugout canoe holding wooden paddles and wicker creel.
# ---------------------------------------------------------------------------
def make_veh_can() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sw = R["straw"]
    yl = R["yellow"]
    kr = R["kuro"]
    ink = R["ink"]

    # Ground/water shadow beneath sleek hull
    c.shadow_ellipse(32.0, 25.0, 27.5, 4.0, ink[0])

    # Sleek tapered dugout cedar canoe hull (x=3..60, y=8..25)
    for x in range(3, 61):
        nx = (x - 31.5) / 28.5  # -1..1
        # Bow & stern sheer curve upward at ends!
        sheer = int(round((nx * nx) * 3.5))
        half_h = max(1.2, 5.8 * math.sqrt(max(0.04, 1.0 - nx * nx * 0.94)))
        y_top = int(round(14.5 - half_h * 0.75 - sheer * 0.8))
        y_rim_front = int(round(15.0 + half_h * 0.55 - sheer * 0.45))
        y_keel = int(round(19.5 + half_h * 0.72 - sheer * 0.55))

        for y in range(y_top, y_keel + 1):
            g = (x * 17 + y * 13) % 9
            if abs(nx) > 0.84:
                # Solid carved cedar bow & stern prows
                col = cd[5] if y <= y_top + 1 else (wd[4] if y < y_keel - 1 else dw[2])
            elif y <= y_top + 1:
                # Back adze-carved cedar gunwale rim (3/4 top edge)
                col = cd[5] if x < 46 else cd[4]
            elif y < y_rim_front - 1:
                # Fire-hollowed charred dark interior cavity!
                col = kr[1] if (y == y_top + 2 or g < 3) else dw[0]
            elif y <= y_rim_front:
                # Front cedar gunwale lip catching top-left light!
                col = cd[6] if (y == y_rim_front - 1 and x < 48) else cd[4]
            else:
                # Rounded adze-hewn exterior cedar hull flank
                rel_d = (y - y_rim_front) / max(1, y_keel - y_rim_front)
                if rel_d < 0.45:
                    col = wd[4] if g < 6 else cd[3]
                elif rel_d < 0.8:
                    col = wd[3] if g < 6 else wd[2]
                else:
                    col = dw[1]
            c.px(x, y, col)

    # 3 Carved transverse wooden thwart seats spanning the hollowed cavity
    for tx in (18, 32, 45):
        c.vline(tx, 11, 17, cd[4])
        c.vline(tx + 1, 11, 17, wd[3])

    # Woven willow wicker fish-creel basket resting inside center compartment (x=23..29, y=9..16)
    for y in range(9, 17):
        ins = 1 if y in (9, 16) else 0
        for x in range(23 + ins, 29 - ins + 1):
            if y <= 11:
                col = yl[4] if (x + y) % 2 == 0 else sw[4]
            else:
                col = sw[3] if (x + y) % 2 == 0 else sw[2]
            c.px(x, y, col)
    c.px(26, 10, dw[1])  # creel slot hole on top lid

    c.outline_opaque(dw[0], 0, 0, 63, 27)

    # Two carved wooden paddles resting inside/across the dugout gunwales AFTER outlining!
    # Paddle 1 (shaft left-to-right, leaf blade on right x=35..43, y=13..15)
    c.line(15, 16, 35, 14, fw[4])
    c.rect(35, 13, 42, 15, fw[5])
    c.hline(36, 41, 15, fw[3])
    # Paddle 2 (angled across stern x=37..52, blade at x=47..53, y=9..11)
    c.line(36, 15, 47, 11, fw[3])
    c.hline(47, 52, 10, fw[5])
    c.hline(48, 53, 11, fw[4])

    # Braided bow mooring rope coil at left prow
    c.px(7, 12, sw[5])
    c.px(8, 13, sw[4])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w04-veh-trv (3x2 = 48x32, Class B)
# A-frame twin drag-poles laced with rawhide netting laden with fur bundles and clay jars.
# ---------------------------------------------------------------------------
def make_veh_trv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sw = R["straw"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    ink = R["ink"]

    # Ground contact shadow under dragging pole ends & cargo
    c.shadow_ellipse(27.0, 24.5, 17.5, 4.0, ink[0])

    # Twin A-frame debarked sapling drag-poles converging at front-left hitch (x=4,y=11)
    # and splaying apart to drag at bottom-right (back pole -> x=44,y=20; front pole -> x=42,y=27)
    # Back pole
    c.line(5, 13, 44, 19, cd[4])
    c.line(5, 14, 44, 20, wd[3])
    # Front pole (crosses over back pole tip at x=8, y=12!)
    c.line(4, 10, 42, 26, cd[6])
    c.line(4, 11, 42, 27, cd[4])

    # Two lashed wooden cross-struts forming the cargo cradle between poles (x=15..36)
    c.line(15, 15, 19, 14, wd[4])
    c.line(33, 23, 37, 18, wd[4])

    # Woven rawhide lattice netting stretched across the A-frame cradle
    for nx_step in range(16, 35, 3):
        y_f = 10 + int((nx_step - 4) * 16 / 38)
        y_b = 13 + int((nx_step - 5) * 6 / 39)
        c.line(nx_step, y_b, nx_step - 1, y_f, sw[4])
        c.line(nx_step - 1, y_b, nx_step + 1, y_f, sw[3])

    # Cargo 1: Rolled stitched fur bundle strapped on upper-left of cradle (x=15..26, y=7..18)
    for y in range(7, 19):
        ins = 2 if y in (7, 18) else (1 if y in (8, 17) else 0)
        for x in range(15 + ins, 26 - ins + 1):
            g = (x * 13 + y * 19) % 7
            if y <= 11:
                col = cha[6] if (x < 22 and g < 5) else cha[5]
            else:
                col = cha[4] if (x < 22 and g < 5) else cha[3]
            c.px(x, y, col)

    # Cargo 2: Two prehistoric cord-marked terracotta clay jars nestled on lower-right (x=25..36, y=10..22)
    # Back smaller jar (cx=32, cy=14)
    c.ellipse(32.0, 14.5, 3.2, 3.5, aka[4])
    c.ellipse(31.5, 13.8, 2.0, 2.2, aka[6])
    c.hline(31, 33, 10, aka[5])  # jar rim
    c.px(32, 11, dw[1])          # jar mouth
    # Front rounder jar (cx=28.5, cy=17.5)
    c.ellipse(28.5, 17.5, 3.8, 4.0, aka[3])
    c.ellipse(27.8, 16.8, 2.6, 2.8, aka[5])
    c.px(27, 16, aka[7])         # specular highlight
    c.hline(27, 30, 13, aka[6])  # jar rim
    c.hline(28, 29, 14, dw[1])   # dark mouth

    c.outline_opaque(dw[0], 0, 0, 47, 29)

    # Rawhide hitch binding, cargo tie-down cords, & red-ochre jar band AFTER outlining!
    c.rect(7, 11, 9, 13, red[4])  # front A-frame apex rawhide binding
    c.line(4, 12, 2, 15, sw[4])   # pull harness strap loop
    c.line(2, 15, 5, 16, sw[3])
    # Sinew tie-downs over fur pack & jars
    c.line(18, 8, 17, 17, sw[5])
    c.line(22, 8, 21, 17, sw[5])
    c.hline(26, 31, 18, red[3])   # red-ochre painted band on clay jar!
    c.line(25, 19, 34, 15, sw[4]) # retaining cord across jars

    return c


# ---------------------------------------------------------------------------
# 4. ph-w04-veh-rol (4x2 = 64x32, Class B)
# Heavy chiseled megalith slab strapped atop parallel debarked cedar log rollers.
# ---------------------------------------------------------------------------
def make_veh_rol() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sw = R["straw"]
    md = R["midori"]
    ms = R["moss"]
    ink = R["ink"]

    # Ground shadow beneath the 4 log rollers & stone slab
    c.shadow_ellipse(32.5, 25.5, 27.0, 3.8, ink[0])

    # 4 Parallel debarked cedar log rollers extending transversely under the megalith (3/4 angle!)
    roller_xs = [13, 24, 36, 47]
    for rx_c in roller_xs:
        # Back tip of roller peeking out behind top edge of slab (y=5..6)
        c.rect(rx_c + 2, 4, rx_c + 5, 6, cd[4])
        # Front body & circular log end-grain sticking out in front of slab (y=20..26)
        for dy in range(20, 26):
            c.hline(rx_c - 2, rx_c + 2, dy, wd[3] if dy < 23 else wd[2])
        # Bright circular debarked cedar cut face on front of each roller (cx=rx_c, cy=24)
        c.ellipse(rx_c, 24.0, 2.6, 2.4, wd[2])
        c.ellipse(rx_c, 24.0, 2.0, 1.8, cd[5])
        c.px(rx_c, 24, cd[6])  # heartwood center

    # Massive chiseled granite megalith slab sitting atop the rollers (x=9..53, y=5..21)
    # 1) 3/4 Flat chiseled top plane: y=5..13 (9px deep rectangular stone top!)
    for y in range(5, 14):
        ins = 1 if y in (5, 13) else 0
        for x in range(9 + ins, 53 - ins + 1):
            g = (x * 17 + y * 13) % 11
            if y in (5, 13):
                col = st[6] if x < 40 else st[5]
            else:
                col = st[5] if (x < 38 and g < 7) else (st[4] if g < 10 else fl[3])
            c.px(x, y, col)
    # Chisel quarry marks & small moss patch on megalith top
    c.hline(15, 22, 8, st[3])
    c.hline(29, 36, 10, st[3])
    c.px(47, 7, ms[3])
    c.px(48, 7, ms[4])
    c.px(48, 8, ms[2])

    # 2) Thick vertical chiseled stone front slab elevation: y=14..20
    for y in range(14, 21):
        for x in range(9, 54):
            g = (x * 23 + y * 19) % 10
            if y == 14:
                col = fl[3] if x < 40 else st[2]
            elif y == 20:
                col = kr[1]
            elif x < 14:
                col = st[4]
            elif x > 48:
                col = st[1]
            else:
                col = st[3] if g < 7 else fl[2]
            c.px(x, y, col)

    # Heavy wooden pry-lever pole wedged under the rear-right corner of the stone! (x=51..60, y=13..23)
    c.line(51, 21, 60, 13, cd[5])
    c.line(51, 22, 60, 14, wd[3])
    # Fulcrum stone block under pry-lever
    c.rect(54, 21, 57, 24, st[3])
    c.hline(54, 57, 21, st[5])

    c.outline_opaque(kr[0], 0, 0, 63, 28)

    # Thick braided vine & hemp hauling harnesses strapped around megalith + pull ropes AFTER outlining!
    for hx in (19, 41):
        # Across 3/4 top plane
        c.vline(hx, 5, 13, sw[5])
        c.vline(hx + 1, 5, 13, md[4])
        # Down front cliff face
        c.vline(hx, 14, 20, sw[4])
        c.vline(hx + 1, 14, 20, md[3])
    # Horizontal girth strap linking the two harnesses across the stone front (y=17)
    c.hline(10, 42, 17, sw[4])
    c.hline(10, 42, 18, sw[2])
    # Twin heavy braided pulling ropes trailing off to front-left (x=3..10, y=17..23)
    c.line(9, 17, 3, 21, sw[5])
    c.line(9, 18, 4, 23, sw[4])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w04-veh-brg (4x2 = 64x32, Class B)
# Horizontal span of lashed rough planks suspended between vine rope handrails.
# ---------------------------------------------------------------------------
def make_veh_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sw = R["straw"]
    fol = R["foliage"]
    md = R["midori"]
    ink = R["ink"]

    # Ground shadows under left & right bridgehead anchor posts
    c.shadow_ellipse(6.5, 26.5, 4.5, 2.5, ink[0])
    c.shadow_ellipse(57.5, 26.5, 4.5, 2.5, ink[0])

    def sag(x: int) -> int:
        nx = (x - 31.5) / 26.0
        return int(round(2.6 * (1.0 - nx * nx)))

    # 1) Back anchor posts (depth-offset higher: x=4..6 and x=57..59, y=4..20)
    for bx in (4, 57):
        c.rect(bx, 5, bx + 2, 20, wd[3])
        c.vline(bx, 5, 20, cd[4])
        c.hline(bx, bx + 2, 4, cd[5])  # 3/4 post top cap

    # 2) Back vine handrail cable & vertical vine suspenders (y=6..16)
    for x in range(6, 58):
        sy = 6 + sag(x)
        c.px(x, sy, sw[3])
        c.px(x, sy + 1, md[3])
        if x in (13, 21, 29, 35, 43, 50):
            c.vline(x, sy + 2, 14 + sag(x), md[2])

    # 3) Main lower suspension vine cables running under the planks (y=16..24)
    for x in range(6, 58):
        sy_b = 15 + sag(x)
        sy_f = 22 + sag(x)
        c.px(x, sy_b, sw[3])
        c.px(x, sy_f, sw[4])
        c.px(x, sy_f + 1, dw[2])

    # 4) 11 Rough-hewn split wooden bridge planks (3/4 top deck y=14..23, 8px deep!)
    # 1px transparent gaps between planks for authentic suspended rope-bridge feel!
    for px0 in range(8, 55, 4):
        sy = sag(px0 + 1)
        y0 = 14 + sy
        y1 = 22 + sy
        jitter = ((px0 // 4) % 2)
        for dx in range(3):
            x = px0 + dx
            for y in range(y0 + jitter, y1 + 1):
                if y == y0 + jitter:
                    col = cd[6] if dx < 2 else cd[5]
                elif y >= y1 - 1:
                    # Plank front thickness edge
                    col = wd[3] if y == y1 - 1 else dw[2]
                else:
                    col = cd[5] if dx == 0 else (cd[4] if dx == 1 else wd[4])
                c.px(x, y, col)

    # 5) Front anchor posts (depth-offset lower & brighter in foreground: x=5..7 and x=56..58, y=8..26)
    for fx in (5, 56):
        c.rect(fx, 9, fx + 2, 26, wd[4])
        c.vline(fx, 9, 26, cd[5])
        c.vline(fx + 2, 9, 26, wd[2])
        c.hline(fx, fx + 2, 8, cd[6])  # 3/4 post top cap

    # 6) Front vine rope handrail & foreground suspender drops (overlapping deck in true 3/4!)
    for x in range(7, 57):
        sy = 10 + sag(x)
        c.px(x, sy, sw[5] if x % 2 == 0 else fol[4])
        c.px(x, sy + 1, sw[3] if x % 2 == 0 else md[3])

    c.outline_opaque(dw[0], 0, 0, 63, 28)

    # Crisp foreground vine suspender lines, handrail knots, & hanging vine leaves AFTER outlining!
    for x in (13, 21, 29, 37, 45, 51):
        sy_rail = 11 + sag(x)
        sy_deck = 22 + sag(x)
        c.vline(x, sy_rail, sy_deck, sw[4])
        c.px(x, sy_rail, fol[4])      # emerald vine knot on handrail
        c.px(x, sy_deck, fol[4])      # vine lashing on plank tip
        if x in (21, 37, 51):
            c.px(x + 1, sy_rail + 2, fol[5])  # small jungle leaf sprout!
            c.px(x + 1, sy_rail + 3, fol[3])

    # Vine anchor wraps around front post heads
    c.rect(5, 10, 7, 11, fol[4])
    c.rect(56, 10, 58, 11, fol[4])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w04-veh-crn (3x4 = 48x64, Class A)
# Sturdy lashed A-frame timber hoist with braided vine sling lifting a carved stone block.
# ---------------------------------------------------------------------------
def make_veh_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["stone"]
    fl = R["flagstone"]
    cr = R["cream"]
    sw = R["straw"]
    fol = R["foliage"]
    md = R["midori"]
    ink = R["ink"]

    # Ground shadows under left foot, right foot, rear tripod foot, AND directly beneath suspended stone block!
    c.shadow_ellipse(10.0, 58.0, 6.0, 2.5, ink[0])
    c.shadow_ellipse(38.0, 58.0, 6.0, 2.5, ink[0])
    c.shadow_ellipse(24.0, 49.5, 4.5, 2.0, ink[0])
    c.shadow_ellipse(24.0, 56.5, 7.5, 2.8, ink[0])  # cast shadow of floating stone block!

    # 1) Recessed 3rd tripod shear-leg going backward (x=23..25, y=9..49) for true 3/4 tripod depth!
    c.vline(23, 9, 49, wd[2])
    c.vline(24, 9, 49, wd[1])
    c.ellipse(24.0, 49.0, 3.5, 1.8, st[2])  # rear anchor stone

    # 2) Horizontal timber windlass winch drum mounted across legs at y=44..47 (x=11..36)
    for y in range(44, 48):
        c.hline(12, 36, y, cd[5] if y == 44 else (wd[4] if y == 45 else wd[2]))
    # Coiled haul rope wound around center of windlass drum (x=21..27, y=43..48)
    for rx in range(21, 28):
        c.vline(rx, 43, 48, sw[4] if rx % 2 == 0 else sw[3])
    # Spoked wooden crank handles on right end of winch (x=35..39)
    c.line(36, 41, 38, 50, fw[4])
    c.line(34, 47, 40, 44, fw[5])

    # 3) Upper horizontal A-frame cross-beam (x=16..31, y=20..22)
    c.hline(16, 32, 20, cd[5])
    c.hline(16, 32, 21, wd[3])
    c.hline(16, 32, 22, dw[2])

    # 4) Twin heavy front A-frame shear-legs (apex x=24,y=5 down to left x=8,y=57 and right x=40,y=57)
    for step in range(54):
        y = 5 + step
        lx = int(round(23.0 - step * 15.0 / 52.0))
        rx = int(round(25.0 + step * 15.0 / 52.0))
        # Left leg (3px thick cylindrical log)
        c.px(lx - 1, y, cd[5])
        c.px(lx, y, cd[4])
        c.px(lx + 1, y, wd[2])
        # Right leg (3px thick cylindrical log)
        c.px(rx - 1, y, cd[5])
        c.px(rx, y, wd[4])
        c.px(rx + 1, y, wd[2])

    # Heavy wedging stones anchoring both front leg bases (y=55..59)
    for bx in (9, 39):
        c.ellipse(bx, 57.5, 4.5, 2.2, st[2])
        c.ellipse(bx - 0.5, 57.0, 3.5, 1.6, st[4])

    # 5) Wooden pulley wheel block hanging below apex lashing (cx=24, cy=14, r=2.5)
    c.rect(22, 12, 26, 16, fw[3])
    c.px(24, 14, cd[6])

    # 6) Carved megalithic stone block SUSPENDED MID-AIR (x=17..31, y=28..40 — 9px clear air above winch/ground!)
    # 3/4 Top plane of suspended stone block: y=28..32 (5px deep!)
    for y in range(28, 33):
        ins = 1 if y in (28, 32) else 0
        for x in range(17 + ins, 31 - ins + 1):
            c.px(x, y, st[6] if y in (28, 32) and x < 27 else st[4])
    # Front chiseled face of suspended stone block: y=33..40
    for y in range(33, 41):
        for x in range(17, 32):
            c.px(x, y, st[4] if x < 20 else (st[3] if x < 28 else st[1]))

    # Hoist ropes connecting pulley (y=16) down to stone sling (y=28) and down to windlass (y=43)
    c.vline(24, 16, 27, sw[5])
    c.vline(25, 16, 43, sw[3])  # tensioned haul line running behind/beside block to winch!
    c.line(24, 24, 18, 29, sw[4])
    c.line(24, 24, 30, 29, sw[4])

    c.outline_opaque(dw[0], 0, 0, 47, 60)

    # Multi-wrap apex vine lashing, stone sling ropes, & carved stone glyph AFTER outlining!
    # Apex vine & rawhide binding collar (x=21..27, y=7..11)
    for y in range(7, 12):
        c.hline(21, 27, y, sw[5] if y % 2 == 1 else fol[4])
    # Crossbar vine lashings at y=20..21
    c.rect(17, 20, 19, 21, fol[4])
    c.rect(29, 20, 31, 21, fol[4])

    # Braided vine sling wrapping tightly around suspended stone block
    for sx in (20, 28):
        c.vline(sx, 28, 40, sw[5])
        c.px(sx, 32, fol[4])
    c.hline(18, 30, 36, sw[4])
    # Pale carved spiral dot in center of suspended stone block
    c.px(24, 35, cr[5])
    c.px(25, 35, cr[4])
    c.px(24, 37, fl[4])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w04-veh-wgn (3x2 = 48x32, Class B)
# Early heavy solid-disk wooden wheel cart packed with stone slabs and firewood.
# ---------------------------------------------------------------------------
def make_veh_wgn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["stone"]
    sw = R["straw"]
    ink = R["ink"]

    # Ground contact shadow under wheels & draft tongue
    c.shadow_ellipse(26.5, 27.5, 17.0, 3.0, ink[0])

    # Draft tongue poles & front rawhide yoke extending out front-left (x=3..14, y=17..22)
    c.line(4, 20, 14, 18, cd[4])
    c.line(5, 22, 15, 20, cd[5])
    c.line(3, 18, 6, 23, wd[4])  # wooden yoke bar at tip

    # Back-side solid wheels peeking slightly higher/darker at y=17..24
    c.ellipse(17.0, 21.0, 4.0, 4.0, wd[2])
    c.ellipse(34.0, 21.0, 4.0, 4.0, wd[2])

    # Cargo packed INSIDE the 3/4 cart bed (x=13..41, y=6..17):
    # Left half: Two stacked chiseled gray megalith building slabs (x=14..27, y=7..16)
    c.rect(14, 7, 27, 11, st[5])   # 3/4 top of top stone slab
    c.hline(14, 27, 7, st[6])
    c.rect(14, 12, 27, 15, st[3])  # stone front face
    c.hline(14, 27, 13, st[1])     # seam between 2 stacked slabs
    # Right half: Stacked bundle of cut cedar firewood logs (x=28..41, y=7..16)
    for ly in (8, 11, 14):
        c.hline(28, 39, ly, cd[4])
        c.hline(28, 39, ly + 1, wd[3])
        # Cut circular log ends facing right-front!
        for lx_e in (38, 40):
            c.px(lx_e, ly, cd[6])
            c.px(lx_e, ly + 1, cd[5])

    # 3/4 Slat-sided wooden cart bed & stake rails (x=11..42, y=12..21)
    # Back rail peek
    c.hline(12, 41, 11, wd[3])
    # Front side plank wall & vertical stakes (y=14..21)
    c.rect(12, 15, 42, 20, wd[3])
    c.hline(12, 42, 15, cd[5])  # top lip of front rail
    c.hline(12, 42, 18, dw[2])  # plank seam
    for sx in (13, 20, 27, 34, 41):
        c.vline(sx, 13, 21, cd[4])

    # Two heavy Neolithic SOLID THREE-PLANK DISK WOODEN WHEELS in foreground!
    # Left front wheel (cx=18.5, cy=23.0, r=5.0) & Right front wheel (cx=35.5, cy=23.0, r=5.0)
    for wx in (18.5, 35.5):
        c.ellipse(wx, 23.0, 5.2, 5.2, dw[1])
        c.ellipse(wx, 23.0, 4.4, 4.4, fw[3])
        c.ellipse(wx - 0.4, 22.6, 3.6, 3.6, fw[4])
        # Three-plank join seams & wooden cross-cleat braces across solid disk wheel!
        ix = int(round(wx))
        c.vline(ix - 2, 19, 27, fw[2])
        c.vline(ix + 2, 19, 27, fw[2])
        c.hline(ix - 3, ix + 3, 22, cd[5])
        c.hline(ix - 3, ix + 3, 24, wd[2])
        # Protruding square wooden axle hub & linchpin!
        c.rect(ix - 1, 22, ix + 1, 24, dw[2])
        c.px(ix, 23, cd[6])

    c.outline_opaque(dw[0], 0, 0, 47, 29)

    # Rawhide lashings on yoke & cargo tie-down cord AFTER outlining!
    c.px(5, 20, sw[5])
    c.vline(33, 7, 15, sw[5])
    c.vline(21, 7, 15, sw[4])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w04-veh-cor (2x2 = 32x32, Class B)
# Round willow-framed coracle boat waterproofed with dark pitch-coated animal hide.
# ---------------------------------------------------------------------------
def make_veh_cor() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    kr = R["kuro"]
    cha = R["cha"]
    cd = R["cedar"]
    fw = R["floorwood"]
    sw = R["straw"]
    ink = R["ink"]

    # Ground/water shadow
    c.shadow_ellipse(16.0, 25.0, 12.5, 4.0, ink[0])

    # Round bowl-shaped exterior waterproofed in dark pitch-coated bison hide (cx=15.5, cy=17.5, rx=12, ry=8.5)
    for y in range(9, 26):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 17.0) / 8.5
            if dx * dx + dy * dy <= 1.0:
                g = (x * 17 + y * 13) % 9
                if y >= 23:
                    col = kr[0]
                elif dx < -0.35 and dy < 0.35:
                    # Subtle pitch-hide sheen on top-left curve
                    col = dw[4] if g < 5 else kr[3]
                elif -0.15 <= dx <= 0.35 and 0.25 <= dy <= 0.72:
                    # Stitched brown leather repair patch on front hull!
                    col = cha[3] if g < 6 else cha[2]
                else:
                    col = dw[2] if g < 6 else kr[1]
                c.px(x, y, col)

    # Deep 3/4 oval concave interior basketry cavity (cx=15.5, cy=13.8, rx=10.2, ry=5.6)
    for y in range(8, 20):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 13.8) / 5.6
            if dx * dx + dy * dy <= 1.0:
                # Dark concave pitch-backed interior + intersecting woven pale willow lath ribs!
                rib_x = (x - 6) % 4 == 0
                rib_y = (y - 9) % 3 == 0
                if rib_x or rib_y:
                    col = cd[4] if dy > -0.2 else cd[3]
                else:
                    col = dw[1] if dy > 0 else dw[0]
                c.px(x, y, col)

    # Central wooden thwart seat plank spanning across inside of coracle (x=14..17, y=9..18)
    for y in range(9, 19):
        c.px(14, y, cd[5])
        c.px(15, y, cd[4])
        c.px(16, y, cd[4])
        c.px(17, y, fw[2])

    # Thick braided willow-wicker gunwale collar encircling the 3/4 oval rim!
    for i in range(72):
        ang = 2.0 * math.pi * i / 72.0
        rx_p = int(round(15.5 + 10.6 * math.cos(ang)))
        ry_p = int(round(13.8 + 5.9 * math.sin(ang)))
        braid = sw[5] if (i % 3 == 0) else (fw[4] if (i % 3 == 1) else sw[3])
        c.px(rx_p, ry_p, braid)
        if math.sin(ang) > 0:
            c.px(rx_p, ry_p + 1, fw[2] if i % 2 == 0 else sw[3])

    c.outline_opaque(kr[0], 0, 0, 31, 27)

    # Stitched rawhide ticks on hull patch & wooden paddle resting diagonally across rim AFTER outlining!
    for sx_p in (14, 16, 18):
        c.px(sx_p, 19, sw[4])
    # Short wooden coracle paddle resting diagonally from top-left to front-right (x=8..25, y=8..18)
    c.line(8, 9, 20, 15, fw[4])
    c.rect(20, 15, 24, 17, fw[5])
    c.hline(20, 24, 17, fw[3])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w04-veh-lad (2x4 = 32x64, Class A)
# Tall lashed sapling cliff ladder with irregular vine-bound wooden rungs.
# ---------------------------------------------------------------------------
def make_veh_lad() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sw = R["straw"]
    fol = R["foliage"]
    md = R["midori"]
    st = R["stone"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground contact shadow & anchor stones at base of cliff ladder
    c.shadow_ellipse(16.0, 59.5, 10.5, 2.8, ink[0])

    # Top braided vine cliff-anchor mooring loops (y=2..6)
    c.line(9, 6, 7, 2, sw[4])
    c.line(10, 6, 9, 2, fol[4])
    c.line(21, 6, 22, 2, sw[4])
    c.line(22, 6, 24, 2, fol[4])

    # Twin tall hand-hewn sapling side rails (x=8..11 and x=20..23, y=5..59)
    # Slight organic sapling crook + 3/4 cylindrical depth shading + 3/4 oval pole tops!
    for y in range(5, 60):
        crook_l = 1 if 24 <= y <= 38 else 0
        crook_r = -1 if 18 <= y <= 31 else 0
        lx = 8 + crook_l
        rx = 20 + crook_r
        # Left sapling pole (4px wide)
        c.px(lx, y, cd[5])
        c.px(lx + 1, y, cd[4])
        c.px(lx + 2, y, wd[3])
        c.px(lx + 3, y, dw[2])
        # Right sapling pole (4px wide)
        c.px(rx, y, cd[5])
        c.px(rx + 1, y, cd[4])
        c.px(rx + 2, y, wd[3])
        c.px(rx + 3, y, dw[2])
    # 3/4 Cut top end-grain caps on both vertical rails (y=5..6)
    c.rect(8, 5, 10, 6, cd[6])
    c.rect(20, 5, 22, 6, cd[6])

    # 8 Irregular sapling wooden rungs spaced down the ladder (y=10..55)
    rung_specs = [
        (10, 0), (16, 1), (23, 0), (29, -1),
        (36, 0), (42, 1), (49, 0), (55, 0),
    ]
    for ry, tilt in rung_specs:
        for x in range(6, 26):
            yy = ry + (tilt if x > 16 else 0)
            c.px(x, yy - 1, cd[5])
            c.px(x, yy, wd[4])
            c.px(x, yy + 1, dw[2])
        # Bright cut sapling end-grain on protruding rung tips
        c.px(6, ry - 1, cd[6])
        c.px(25, ry + tilt - 1, cd[6])

    # Base stone chocks & driven bone stakes securing the ladder foot (y=57..60)
    c.ellipse(8.0, 59.0, 3.0, 1.8, st[3])
    c.px(7, 58, st[5])
    c.ellipse(23.5, 59.0, 3.0, 1.8, st[3])
    c.px(23, 58, st[5])

    c.outline_opaque(dw[0], 0, 0, 31, 61)

    # Crisscross emerald jungle-vine & rawhide lashings at every rung joint + leafy vine tendril AFTER outlining!
    for ry, tilt in rung_specs:
        crook_l = 1 if 24 <= ry <= 38 else 0
        crook_r = -1 if 18 <= ry <= 31 else 0
        lx = 9 + crook_l
        rx = 21 + crook_r
        # Left joint vine X-lashing
        c.px(lx, ry - 1, fol[4])
        c.px(lx + 1, ry, sw[5])
        c.px(lx, ry + 1, md[4])
        c.px(lx + 1, ry - 1, sw[4])
        # Right joint vine X-lashing
        ry_r = ry + tilt
        c.px(rx, ry_r - 1, fol[4])
        c.px(rx + 1, ry_r, sw[5])
        c.px(rx, ry_r + 1, md[4])
        c.px(rx + 1, ry_r - 1, sw[4])

    # Living leafy vine tendril spiraling up the right rail (y=26..35) + bone anchor pin at foot
    for vy, vx in ((26, 22), (27, 23), (28, 23), (32, 22), (33, 23)):
        c.px(vx, vy, fol[5])
    c.px(24, 27, fol[4])
    c.vline(12, 57, 59, cr[5])  # driven bone peg

    return c


# ---------------------------------------------------------------------------
# 10. ph-w04-veh-sig (3x3 = 48x48, Class A)
# Driven timber anchor post with wooden rope wheel and hanging woven basket.
# ---------------------------------------------------------------------------
def make_veh_sig() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["stone"]
    fl = R["flagstone"]
    cr = R["cream"]
    sw = R["straw"]
    yl = R["yellow"]
    fol = R["foliage"]
    ink = R["ink"]

    # Ground contact shadow under anchor post cairn AND separate drop shadow under suspended basket!
    c.shadow_ellipse(15.0, 42.0, 10.5, 3.5, ink[0])
    c.shadow_ellipse(33.5, 42.0, 6.5, 2.5, ink[0])

    # Stacked stone anchor cairn bracing the base of the timber post (x=5..24, y=33..43)
    cairn_stones = [
        (11, 36, 4, 2.5), (18, 36, 4, 2.5),
        (8, 40, 3.5, 2.5), (14, 41, 4.2, 2.5), (20, 40, 4.0, 2.5),
    ]
    for sx, sy, rx, ry in cairn_stones:
        c.ellipse(sx, sy, rx, ry, st[1])
        c.ellipse(sx - 0.5, sy - 0.4, rx - 0.6, ry - 0.5, st[3] if sx < 17 else fl[2])
        c.hline(sx - 1, sx + 1, int(sy - ry + 1), st[5])

    # Driven heavy vertical timber anchor post (x=12..17, y=5..38)
    for y in range(6, 39):
        c.px(12, y, cd[5])
        c.px(13, y, cd[4])
        c.px(14, y, wd[4])
        c.px(15, y, wd[3])
        c.px(16, y, wd[2])
        c.px(17, y, dw[2])
    # 3/4 Oval post top cap (y=5..6)
    c.rect(12, 5, 17, 6, cd[6])
    c.hline(13, 16, 6, cd[5])

    # Diagonal lower brace strut (x=17..23, y=24..37) & upper knee brace supporting jib (x=17..26, y=13..21)
    c.line(17, 25, 22, 37, cd[4])
    c.line(18, 25, 23, 37, wd[3])
    c.line(17, 20, 26, 13, cd[5])
    c.line(17, 21, 27, 13, wd[3])

    # Horizontal cantilevered jib beam extending right (x=9..37, y=9..13)
    # 3/4 Top wood plane: y=9..10
    c.rect(9, 9, 37, 10, cd[5])
    c.hline(9, 36, 9, cd[6])
    # Front beam face: y=11..12
    c.rect(9, 11, 37, 12, wd[3])
    c.hline(9, 37, 13, dw[2])

    # Wooden belay cleat peg on left of main post with coiled reserve rope (x=8..11, y=24..29)
    c.hline(8, 11, 25, fw[4])
    c.rect(9, 24, 11, 28, sw[4])

    # Grooved solid hardwood pulley wheel mounted at jib end (cx=33.5, cy=14.5, r=3.8)
    c.ellipse(33.5, 14.5, 3.8, 3.8, fw[2])
    c.ellipse(33.2, 14.2, 3.0, 3.0, fw[4])
    c.px(33, 14, cd[6])  # wooden axle pin
    c.px(34, 14, cd[5])

    # Taut haul rope running from belay cleat -> up to jib -> over pulley wheel -> down to hanging basket!
    c.line(11, 24, 31, 12, sw[4])
    c.vline(33, 18, 24, sw[5])
    c.vline(36, 15, 43, sw[3])  # downhaul guide rope dropping past right side to ridge below!

    # Hanging woven reed & willow cargo basket (x=27..39, y=25..37, floating clearly above y=42 shadow!)
    # 3-point rope bridle from pulley line (x=33,y=21) to basket rim (y=26)
    c.line(33, 21, 28, 26, sw[4])
    c.line(33, 21, 38, 26, sw[4])
    c.vline(33, 21, 26, sw[5])
    # Basket body (tapered woven bucket y=26..37)
    for y in range(26, 38):
        taper = (y - 26) // 4
        for x in range(27 + taper, 39 - taper + 1):
            if y <= 28:
                # 3/4 Oval braided basket rim & pale flint/ore cargo inside!
                if 29 <= x <= 37 and y in (26, 27):
                    col = cr[5] if x % 3 == 0 else st[4]  # flint/stone nodules inside basket!
                else:
                    col = yl[4] if x % 2 == 0 else sw[4]
            else:
                weave = (x + y) % 2
                col = sw[4] if (weave == 0 and x < 35) else (sw[3] if weave == 0 else sw[2])
            c.px(x, y, col)

    c.outline_opaque(dw[0], 0, 0, 47, 44)

    # Heavy vine lashings on post/jib joint & gleaming cargo highlights inside basket AFTER outlining!
    for y in range(9, 14):
        c.hline(12, 17, y, fol[4] if y % 2 == 0 else sw[5])
    c.px(31, 26, cr[6])
    c.px(34, 26, st[5])
    c.hline(28, 38, 28, yl[5])  # crisp front braided basket rim highlight!

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w04-veh-rft", 4, 3, "Class B", make_veh_rft),
    ("ph-w04-veh-can", 4, 2, "Class B", make_veh_can),
    ("ph-w04-veh-trv", 3, 2, "Class B", make_veh_trv),
    ("ph-w04-veh-rol", 4, 2, "Class B", make_veh_rol),
    ("ph-w04-veh-brg", 4, 2, "Class B", make_veh_brg),
    ("ph-w04-veh-crn", 3, 4, "Class A", make_veh_crn),
    ("ph-w04-veh-wgn", 3, 2, "Class B", make_veh_wgn),
    ("ph-w04-veh-cor", 2, 2, "Class B", make_veh_cor),
    ("ph-w04-veh-lad", 2, 4, "Class A", make_veh_lad),
    ("ph-w04-veh-sig", 3, 3, "Class A", make_veh_sig),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> tuple[int, int]:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: shape {buf.shape} != {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque_mask = buf[:, :, 3] == 255
    opaque = buf[opaque_mask][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    uniq = np.unique(opaque, axis=0)
    for r, g, b in uniq:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel detected")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")
    return int(len(opaque)), int(len(uniq))


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)
    stage_box_h = max(260, max_sp4_h + 12)
    footer_h = max(78, max_sp_h + 24)
    cell_w = 324
    cell_h = 16 + stage_box_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "PH04 Megalith & Ice-Age Camp - Batch ph04_b03 Primitive Vehicles, Log Rafts, Hoists & Bridges (4x QA | prehistoric.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 44, 255),
            outline=(58, 68, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        stage_rect = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(stage_rect), outline=(84, 98, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + 14 + stage_box_h + (footer_h - sh - 12) // 2
        inset_rect = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        if not (
            inset_rect[2] < stage_rect[0]
            or inset_rect[0] > stage_rect[2]
            or inset_rect[3] < stage_rect[1]
            or inset_rect[1] > stage_rect[3]
        ):
            raise ValueError(f"{item_id}: 1x inset {inset_rect} overlaps 4x stage {stage_rect}")

        draw.rectangle(list(inset_rect), fill=(40, 47, 60, 255), outline=(88, 102, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w04-", "")
        text_y = y0 + 16 + stage_box_h
        draw.text((x0 + 12, text_y), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, text_y + 18), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 168, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: (it["w"], it["h"]) for it in cat["batches"]["ph04_b03"]["items"]}
    if len(ITEMS) != 10 or {it[0] for it in ITEMS} != set(cat_items.keys()):
        raise ValueError("ITEMS mismatch against catalog.json ph04_b03")

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        if (wt, ht) != cat_items[item_id]:
            raise ValueError(f"{item_id}: tile size {(wt, ht)} != catalog {cat_items[item_id]}")
        canvas = fn()
        opaque_cnt, uniq_cnt = verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name}: {canvas.w}x{canvas.h}px | opaque={opaque_cnt} colors={uniq_cnt} pv=0 av=0 blk=0")

    build_preview_4x(generated)
    if not PREVIEW_PATH.is_file():
        raise ValueError("preview_4x.png was not created")
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
