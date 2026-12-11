#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b03.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b03
Title: 부글거리는 타르 웅덩이·아스팔트 늪·매몰 뼈대 (10)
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 80) -> None:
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def tar_bubble(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Glossy domed blue-black tar gas blister with concentric ripple & crisp specular glint."""
        ink = R["ink"]
        til = R["tile"]
        gls = R["glass"]
        whi = R["white"]
        self.ellipse_ring(cx, cy + 1.0, rx + 2.2, ry * 0.65 + 1.0, ink[2], steps=48)
        self.ellipse(cx, cy, rx, ry, ink[0])
        self.ellipse(cx - 0.3, cy - 0.3, rx * 0.82, ry * 0.82, til[1])
        self.ellipse(cx - 0.7, cy - 0.7, rx * 0.52, ry * 0.52, til[3])
        self.px(int(round(cx - rx * 0.38)), int(round(cy - ry * 0.38)), gls[5])
        if rx >= 3.0:
            self.px(int(round(cx - rx * 0.38)) + 1, int(round(cy - ry * 0.38)), whi[6])

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def outline_mask(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    has_nb = (
                        (x > 0 and snap[y, x - 1] > 0)
                        or (x + 1 < self.w and snap[y, x + 1] > 0)
                        or (y > 0 and snap[y - 1, x] > 0)
                        or (y + 1 < self.h and snap[y + 1, x] > 0)
                    )
                    if has_nb:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-tar-pit (4x3 = 64x48, Class B)
# Wide glossy dark-ink tar pit bubbling with domed blisters and half-sunk logs.
# ---------------------------------------------------------------------------
def make_tar_pit() -> Canvas:
    c = Canvas(4, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    gls = R["glass"]
    sol = R["soil"]
    wod = R["wood"]
    ced = R["cedar"]

    # Hardened asphalt & crusted earth outer basin rim (x=3..60, y=10..42)
    c.ellipse(32.0, 27.5, 28.0, 13.5, sol[1])
    c.ellipse(31.5, 26.5, 26.5, 12.5, asp[2])
    c.ellipse(31.0, 25.5, 24.8, 11.2, asp[3])
    # 3/4 North inner asphalt bank step
    c.ellipse(32.0, 26.0, 22.8, 9.8, kur[1])

    # Deep glossy dark-ink liquid bitumen pool
    c.ellipse(32.0, 27.2, 22.0, 9.0, kur[0])
    c.ellipse(32.0, 27.5, 19.5, 7.8, ink[0])

    # Glossy liquid tar surface sheen bands
    c.hline(17, 29, 24, til[1])
    c.hline(20, 27, 25, til[3])
    c.hline(34, 46, 29, til[1])
    c.hline(37, 43, 30, gls[4])

    # Half-sunken prehistoric log tilting down into the sticky tar on left-back
    c.poly([(13, 15), (17, 13), (26, 23), (21, 25)], wod[3])
    c.line(14, 15, 24, 23, ced[4])
    # Sticky black tar creeping up the submerged lower end of the log
    c.poly([(20, 21), (26, 23), (25, 26), (19, 25)], kur[0])
    c.hline(19, 26, 25, ink[2])

    # Three domed swelling tar gas blisters
    c.tar_bubble(37.0, 24.0, 4.2, 3.0)
    c.tar_bubble(26.0, 30.0, 3.4, 2.4)
    c.tar_bubble(45.0, 27.0, 2.5, 1.8)

    c.outline_mask(kur[0])
    c.shadow_ellipse(32.5, 39.5, 28.0, 5.2, kur[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-tar-tsk (3x3 = 48x48, Class B)
# Dark tar pool with gleaming curved ivory tusks and skull crown jutting upward.
# ---------------------------------------------------------------------------
def make_tar_tsk() -> Canvas:
    c = Canvas(3, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    sol = R["soil"]
    crm = R["cream"]
    yel = R["yellow"]
    whi = R["white"]
    dkw = R["darkwood"]

    # Sticky asphalt & mud-crusted tar pool base (y=24..43)
    c.ellipse(24.0, 34.5, 20.0, 8.8, sol[1])
    c.ellipse(23.5, 33.8, 18.5, 7.8, asp[2])
    c.ellipse(24.0, 34.5, 16.2, 6.4, kur[0])
    c.ellipse(24.0, 34.8, 14.0, 5.4, ink[0])
    c.hline(14, 22, 33, til[2])
    c.tar_bubble(33.0, 35.0, 2.8, 2.0)

    # Half-submerged bleached mammoth skull crown & forehead dome (x=17..30, y=20..34)
    c.poly([(18, 33), (17, 24), (21, 20), (27, 20), (30, 25), (29, 33)], crm[3])
    c.poly([(19, 25), (21, 21), (26, 21), (27, 25)], crm[5])  # sunlit 3/4 skull crown top
    c.rect(22, 26, 25, 28, dkw[0])  # central mammoth nasal cavity
    # Tar stain meniscus coating lower skull
    c.hline(18, 29, 32, dkw[1])
    c.hline(17, 30, 33, kur[0])

    # Pair of grand sweeping curved ivory tusks arching skyward in 3/4 view!
    for sign, base_x, tip_x in [(-1, 19, 8), (1, 28, 40)]:
        steps = 26
        for i in range(steps + 1):
            t = i / steps
            # Smooth upward & outward mammoth spiral curve
            tx = base_x + (tip_x - base_x) * (t ** 0.85)
            ty = 32 - 8 * math.sin(t * 1.1) - 18 * (t ** 1.35)
            rad = max(0.9, 2.4 * (1.0 - 0.65 * t))
            if t < 0.16:
                col_lo, col_hi = dkw[1], crm[2]  # tar-stained tusk root
            else:
                col_lo, col_hi = yel[3], crm[5]
            c.ellipse(tx, ty + 0.5, rad, rad, col_lo)
            c.ellipse(tx - 0.4, ty - 0.3, rad * 0.75, rad * 0.75, col_hi)
            if t > 0.35:
                c.px(int(round(tx - 0.5)), int(round(ty - 0.6)), whi[6])
        # Viscous black tar strand dripping from mid-tusk down to pool
        drip_x = int(round(base_x + sign * 4))
        c.vline(drip_x, 27, 34, kur[0])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 42.0, 20.0, 4.2, kur[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-tar-rib (4x3 = 64x48, Class B)
# Sticky asphalt mire trapping curved pale dinosaur ribs and half-submerged vertebrae.
# ---------------------------------------------------------------------------
def make_tar_rib() -> Canvas:
    c = Canvas(4, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    sol = R["soil"]
    crm = R["cream"]
    stw = R["straw"]
    whi = R["white"]
    dkw = R["darkwood"]

    # Sticky asphalt mire basin (x=3..60, y=16..43)
    c.ellipse(32.0, 30.5, 28.0, 12.0, sol[1])
    c.ellipse(31.5, 29.8, 26.2, 11.0, asp[2])
    c.ellipse(32.0, 30.5, 23.8, 9.6, kur[0])
    c.ellipse(32.0, 30.8, 21.5, 8.4, ink[0])
    c.hline(14, 24, 29, til[2])
    c.hline(40, 50, 33, til[2])

    # Half-submerged articulated dinosaur spine vertebrae running along mire center
    for vx in range(17, 48, 5):
        vy = 29 + int(round(1.2 * math.sin((vx - 17) * 0.2)))
        c.rect(vx - 1, vy - 2, vx + 2, vy + 1, stw[3])
        c.hline(vx - 1, vx + 1, vy - 2, crm[5])
        c.hline(vx - 1, vx + 2, vy + 1, kur[0])

    # Five pairs of curved bleached dinosaur ribs jutting out of the sticky tar
    rib_x_positions = [19, 25, 31, 37, 43]
    for idx, rx0 in enumerate(rib_x_positions):
        h_arch = 13 + (2 - abs(idx - 2)) * 2
        # Back-row rib tip & front-row rib arch
        for side, y_base, lean in [(-1, 27, -3), (1, 32, 3)]:
            steps = 18
            for s in range(steps + 1):
                t = s / steps
                px = rx0 + lean * t + side * 2.0 * math.sin(t * math.pi)
                py = y_base - h_arch * math.sin(t * 1.35)
                if t < 0.18:
                    col = dkw[1]  # tar-stained bone base
                elif t < 0.75:
                    col = crm[5] if side == -1 else crm[4]
                else:
                    col = whi[5]
                c.rect(int(px), int(py), int(px) + 1, int(py) + 1, stw[2])
                c.px(int(px), int(py), col)
            # Sticky black tar thread stretched beneath front ribs
            if side == 1 and idx in (1, 3):
                c.vline(rx0 + 2, y_base - 6, y_base, kur[0])

    c.tar_bubble(48.0, 28.0, 2.8, 2.0)
    c.outline_mask(kur[0])
    c.shadow_ellipse(32.5, 41.0, 28.0, 4.8, kur[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-tar-sab (2x2 = 32x32, Class B)
# Tar-stained sabertooth skull with long curved fangs resting on black asphalt crust.
# ---------------------------------------------------------------------------
def make_tar_sab() -> Canvas:
    c = Canvas(2, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    crm = R["cream"]
    yel = R["yellow"]
    stw = R["straw"]
    whi = R["white"]
    dkw = R["darkwood"]

    # Hardened black asphalt crust & glossy seep puddle underneath (x=3..28, y=16..28)
    c.ellipse(16.0, 22.5, 12.5, 5.8, asp[1])
    c.ellipse(16.5, 23.0, 10.2, 4.4, kur[0])
    c.hline(9, 15, 24, til[2])

    # Sculptural 3/4 Smilodon (sabertooth) skull facing front-right (x=7..24, y=7..22)
    # Cranium & sagittal crest back-left + snout front-right
    c.poly([(7, 15), (9, 9), (17, 7), (23, 11), (24, 17), (17, 19), (9, 19)], stw[3])
    # Clear 3/4 sunlit cranial dome & nasal bridge top plane
    c.poly([(9, 12), (11, 8), (17, 8), (22, 11), (19, 14), (11, 14)], crm[5])
    c.hline(12, 17, 9, whi[5])
    # Deep dark orbital eye socket & nasal aperture
    c.rect(14, 12, 17, 15, kur[0])
    c.rect(21, 13, 23, 15, dkw[0])
    # Tar-stained lower zygomatic & jaw rim sinking into asphalt
    c.hline(9, 19, 19, dkw[1])
    c.hline(10, 18, 20, ink[0])

    # Twin sweeping curved sabertooth maxillary fangs!
    # Back-right fang (x=23..25, y=16..24)
    c.line(23, 16, 25, 21, crm[4])
    c.line(25, 21, 23, 25, yel[4])
    # Hero foreground left saber fang (x=18..20, y=16..26)
    c.poly([(18, 16), (20, 16), (20, 22), (18, 26), (17, 22)], crm[5])
    c.vline(18, 16, 24, whi[6])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.5, 25.0, 12.5, 4.2, kur[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-tar-bbl (2x2 = 32x32, Class B)
# Small viscous tar seep swelling with a glossy dark-blue-black gas bubble.
# ---------------------------------------------------------------------------
def make_tar_bbl() -> Canvas:
    c = Canvas(2, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    nav = R["navy"]
    til = R["tile"]
    gls = R["glass"]
    whi = R["white"]
    sol = R["soil"]

    # Compact hardened asphalt & earth seep collar (x=3..28, y=12..28)
    c.ellipse(16.0, 20.5, 12.5, 7.2, sol[1])
    c.ellipse(15.8, 20.0, 11.0, 6.2, asp[2])
    c.ellipse(16.0, 20.5, 9.2, 5.0, kur[0])
    c.ellipse_ring(16.0, 20.5, 8.0, 4.0, ink[2], steps=48)

    # Large hemispherical glossy blue-black tar gas dome swelling upward (cx=16, cy=16.5)
    cx, cy, rx, ry = 16.0, 16.5, 6.2, 5.8
    for y in range(int(cy - ry - 1), int(cy + ry + 1)):
        for x in range(int(cx - rx - 1), int(cx + rx + 1)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                lit = -dx * 0.65 - dy * 0.72
                if r2 > 0.80:
                    col = ink[0]
                elif lit > 0.45:
                    col = til[4]
                elif lit > 0.15:
                    col = nav[2]
                elif lit > -0.25:
                    col = nav[1]
                else:
                    col = ink[0]
                c.px(x, y, col)

    # Viscous stretched bitumen skirt merging bubble into pool
    c.hline(10, 22, 21, ink[1])
    c.hline(12, 20, 22, til[2])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.5, 25.0, 12.5, 4.5, kur[0])

    # Razor-sharp curved liquid specular reflection arc on top-left of dome (AFTER outline)
    for gx, gy, col in [
        (13, 13, whi[6]), (14, 12, whi[6]), (15, 12, gls[5]),
        (12, 14, gls[6]), (12, 15, til[5]), (18, 19, til[3]),
    ]:
        c.px(gx, gy, col)

    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-tar-oil (3x2 = 48x32, Class B, decal=True)
# Shallow dark oil-seep puddle reflecting iridescent teal, purple, and amber rings.
# ---------------------------------------------------------------------------
def make_tar_oil() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    ink = R["ink"]
    sol = R["soil"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    rft = R["rooftile"]
    nav = R["navy"]
    org = R["orange"]

    # Flat irregular oil-soaked earth margin + dark crude oil puddle (decal: true)
    cx, cy = 24.0, 16.0
    for y in range(4, 28):
        for x in range(4, 44):
            dx = (x - cx) / 19.2
            dy = (y - cy) / 10.5
            ang = math.atan2(dy, dx)
            wobble = 0.10 * math.sin(ang * 3.0 + 0.5) + 0.06 * math.cos(ang * 5.0)
            r = math.sqrt(dx * dx + dy * dy) + wobble
            if r <= 1.0:
                if r > 0.88:
                    col = sol[0] if (x + y) % 2 == 0 else sol[1]
                else:
                    # Concentric deformed thin-film interference oil-slick bands!
                    sx = (x - 21.0) / 14.0
                    sy = (y - 15.0) / 7.5
                    film = math.sqrt(sx * sx + sy * sy) + 0.14 * math.sin(sx * 4.0 + sy * 3.0)
                    band = int(film * 11.0) % 7
                    if r > 0.76 or band in (0, 6):
                        col = kur[0] if (x + y) % 3 != 0 else ink[0]
                    elif band == 1:
                        col = nav[2]
                    elif band == 2:
                        col = pnk[2] if x > 22 else rft[1]
                    elif band == 3:
                        col = org[3] if y > 14 else rft[4]
                    elif band == 4:
                        col = tel[3]
                    else:
                        col = gls[4]
                c.px(x, y, col)

    # Crisp horizontal liquid oil mirror highlights
    c.hline(17, 25, 13, gls[5])
    c.hline(23, 30, 18, org[4])
    c.px(20, 13, gls[6])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-tar-trp (3x3 = 48x48, Class A)
# Blackened tar-coated dead snag leaning awkwardly out of a hardened asphalt rim.
# ---------------------------------------------------------------------------
def make_tar_trp() -> Canvas:
    c = Canvas(3, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    sol = R["soil"]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]

    # Hardened asphalt rim & sticky tar puddle base (x=5..42, y=29..43)
    c.ellipse(24.0, 36.5, 18.5, 6.8, sol[1])
    c.ellipse(23.5, 35.8, 16.8, 5.8, asp[2])
    c.ellipse(24.0, 36.5, 14.2, 4.6, kur[0])
    c.ellipse(24.0, 36.8, 11.8, 3.6, ink[0])
    c.hline(15, 22, 36, til[2])

    # Awkwardly leaning deadwood snag jutting diagonally up-right from the tar (y=6..37)
    for y in range(10, 38):
        t = (37 - y) / 27.0
        cx = 20.0 + 9.5 * t
        rx = 4.6 * (1.0 - 0.52 * t)
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        for x in range(x0, x1 + 1):
            rel = (x - cx) / max(1.0, rx)
            if y > 24:
                # Tar-soaked blackened lower trunk with glossy vertical pitch sheen
                if -0.35 < rel < 0.05:
                    col = til[2]
                elif rel < 0.35:
                    col = ink[1]
                else:
                    col = kur[0]
            else:
                # Sun-bleached upper deadwood snag above the tar line
                if rel < -0.3:
                    col = ced[5]
                elif rel < 0.25:
                    col = ced[3]
                else:
                    col = wod[2]
            c.px(x, y, col)

    # Jagged splintered dead branches & 3/4 broken branch stub top
    c.poly([(27, 13), (36, 6), (37, 8), (29, 16)], ced[4])
    c.poly([(24, 19), (14, 11), (13, 13), (22, 22)], wod[3])
    c.line(14, 11, 23, 19, ced[5])

    # Thick viscous black tar strands dripping down from the leaning trunk into the mire
    for dx, y_top, y_bot in [(26, 22, 36), (30, 17, 35), (18, 16, 35), (23, 25, 37)]:
        c.vline(dx, y_top, y_bot, kur[0])
        c.px(dx, y_top + 2, til[3])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 42.0, 19.0, 4.0, kur[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-tar-jaw (3x2 = 48x32, Class B)
# Serrated giant jawbone protruding at an angle from glossy dark tar.
# ---------------------------------------------------------------------------
def make_tar_jaw() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    sol = R["soil"]
    crm = R["cream"]
    stw = R["straw"]
    whi = R["white"]
    dkw = R["darkwood"]

    # Glossy dark tar seep basin (x=4..43, y=15..28)
    c.ellipse(24.0, 22.0, 19.5, 6.5, sol[1])
    c.ellipse(23.5, 21.5, 17.8, 5.6, asp[2])
    c.ellipse(24.0, 22.0, 15.5, 4.6, kur[0])
    c.ellipse(24.0, 22.3, 13.2, 3.8, ink[0])
    c.hline(27, 35, 23, til[2])

    # Giant curved theropod lower jawbone jutting diagonally up-right (x=11..36, y=6..23)
    c.poly([(11, 22), (14, 17), (33, 8), (37, 10), (35, 14), (19, 23)], stw[3])
    # 3/4 Upper alveolar bone shelf + sunlit lateral ridge
    c.poly([(13, 18), (33, 8), (36, 9), (16, 19)], crm[5])
    # Mandibular fenestra opening near lower base + dark tar stain at waterline
    c.poly([(16, 19), (21, 17), (21, 19), (17, 21)], kur[0])
    c.hline(11, 21, 22, dkw[1])
    c.hline(11, 22, 23, kur[0])

    # Serrated row of sharp gleaming ivory theropod teeth along the angled jaw!
    teeth = [(18, 15, 3), (21, 14, 4), (24, 12, 4), (27, 11, 4), (30, 9, 4), (33, 8, 3)]
    for tx, ty, th in teeth:
        c.poly([(tx - 1, ty), (tx, ty - th), (tx + 1, ty)], crm[4])
        c.vline(tx, ty - th, ty, whi[6])

    # Sticky black tar threads pulled taut beneath the jawbone
    for sx, y0 in [(24, 18), (28, 16), (32, 14)]:
        c.vline(sx, y0, 22, kur[0])
        c.px(sx, y0 + 2, til[2])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 26.0, 19.8, 4.0, kur[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-tar-stp (3x2 = 48x32, Class B, decal=True)
# Treacherous stepping path of sunken boulders and bleached femurs across tar.
# ---------------------------------------------------------------------------
def make_tar_stp() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    ink = R["ink"]
    til = R["tile"]
    stn = R["stone"]
    pav = R["pavement"]
    crm = R["cream"]
    stw = R["straw"]
    whi = R["white"]

    # Flat irregular sticky tar mire puddle decal (decal: true)
    lobes = [(15.0, 16.5, 11.5, 8.5), (25.0, 15.5, 13.0, 9.2), (35.0, 17.0, 10.5, 8.0)]
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx, ly, rx + 1.2, ry + 1.0, asp[1])
        c.ellipse(lx, ly + 0.3, rx, ry, kur[0])
        c.ellipse(lx, ly + 0.5, rx - 1.8, ry - 1.2, ink[0])

    c.hline(18, 25, 11, til[2])
    c.hline(28, 36, 21, til[2])

    # Stepping stone #1 (left flat-topped sunken basalt boulder, x=7..15, y=13..20)
    c.ellipse(11.0, 17.0, 4.8, 3.2, kur[2])
    c.ellipse(11.0, 16.2, 4.2, 2.5, pav[3])
    c.ellipse(10.6, 15.8, 3.2, 1.8, stn[4])

    # Stepping bone #2 (thick bleached dinosaur femur laid across tar, x=17..26, y=11..20)
    c.line(18, 19, 24, 12, stw[3])
    c.line(19, 19, 25, 12, crm[5])
    c.line(18, 18, 24, 11, whi[5])
    # Bulbous femur condyle joint ends
    for jx, jy in [(18, 19), (25, 12)]:
        c.ellipse(jx, jy, 2.2, 1.6, crm[4])
        c.px(jx - 1, jy - 1, whi[6])

    # Stepping stone #3 (center-right flat boulder, x=26..34, y=14..21)
    c.ellipse(30.0, 18.0, 4.5, 3.0, kur[2])
    c.ellipse(30.0, 17.2, 3.9, 2.3, pav[3])
    c.ellipse(29.5, 16.8, 2.8, 1.6, stn[4])

    # Stepping bone #4 (right bleached femur bone, x=35..42, y=11..19)
    c.line(36, 12, 41, 18, stw[3])
    c.line(37, 12, 42, 18, crm[5])
    for jx, jy in [(36, 12), (41, 18)]:
        c.ellipse(jx, jy, 2.0, 1.5, crm[4])
        c.px(jx, jy - 1, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-tar-sep (2x3 = 32x48, Class A)
# Cracked cliff boulder weeping thick glossy dark asphalt streaks onto gravel.
# ---------------------------------------------------------------------------
def make_tar_sep() -> Canvas:
    c = Canvas(2, 3)
    stn = R["stone"]
    cha = R["cha"]
    ear = R["earth"]
    kur = R["kuro"]
    ink = R["ink"]
    til = R["tile"]
    gls = R["glass"]

    # Tall 3/4 fractured sedimentary cliff boulder (x=4..27, y=6..42)
    c.poly([(4, 39), (9, 42), (23, 42), (27, 38), (26, 13), (21, 7), (10, 6), (5, 12)], cha[3])
    # Right shaded rock face
    c.poly([(18, 14), (26, 13), (27, 38), (23, 42), (17, 42)], ear[0])
    # Sunlit left-front rock cheek
    c.poly([(5, 13), (17, 14), (16, 40), (6, 39)], ear[2])

    # Clear 3/4 sunlit flat-stepped upper boulder top plane (y=6..15)
    c.poly([(7, 12), (11, 7), (20, 7), (25, 12), (20, 15), (10, 15)], ear[3])
    c.poly([(9, 11), (12, 8), (19, 8), (22, 11), (18, 13), (11, 13)], ear[5])
    c.hline(11, 19, 14, stn[5])

    # Deep horizontal & vertical rock fissure weeping thick glossy black asphalt streaks!
    c.line(10, 19, 22, 21, kur[0])
    seep_streams = [
        (12, 19, 41, 2),
        (16, 20, 42, 3),
        (20, 21, 41, 2),
    ]
    for sx, y0, y1, w in seep_streams:
        c.rect(sx, y0, sx + w - 1, y1, kur[0])
        if w >= 2:
            c.vline(sx, y0 + 1, y1 - 1, ink[1])
            # Glossy wet vertical bitumen specular droplets
            for gy in range(y0 + 3, y1 - 2, 6):
                c.px(sx, gy, til[4])
                c.px(sx, gy + 1, gls[5])

    # Sticky pooled tar puddle & pale gravel cobbles at cliff foot (y=39..44)
    c.ellipse(16.0, 42.0, 10.5, 2.8, kur[0])
    c.ellipse(16.0, 42.2, 8.5, 2.0, ink[0])
    c.hline(12, 19, 42, til[2])
    for gx, gy in [(6, 41), (8, 43), (24, 42), (26, 40)]:
        c.px(gx, gy, stn[4])
        c.px(gx + 1, gy, stn[2])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.5, 43.5, 13.0, 3.2, kur[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-tar-pit", 4, 3, "Class B", make_tar_pit),
    ("ph-w03-tar-tsk", 3, 3, "Class B", make_tar_tsk),
    ("ph-w03-tar-rib", 4, 3, "Class B", make_tar_rib),
    ("ph-w03-tar-sab", 2, 2, "Class B", make_tar_sab),
    ("ph-w03-tar-bbl", 2, 2, "Class B", make_tar_bbl),
    ("ph-w03-tar-oil", 3, 2, "Class B (decal)", make_tar_oil),
    ("ph-w03-tar-trp", 3, 3, "Class A", make_tar_trp),
    ("ph-w03-tar-jaw", 3, 2, "Class B", make_tar_jaw),
    ("ph-w03-tar-stp", 3, 2, "Class B (decal)", make_tar_stp),
    ("ph-w03-tar-sep", 2, 3, "Class A", make_tar_sep),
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
            raise ValueError(f"{name}: pure #000000 pixel!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 344, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b03 Bubbling Tar Pits & Trapped Skeletons (4x QA | prehistoric.json)",
        fill=(238, 236, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 30, 38, 255), outline=(70, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        stage_area_h = 232
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(56, 54, 68, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 72, 92, 255))

        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(list(box4), outline=(98, 94, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        footer_top = y0 + 12 + stage_area_h + 10
        ix = x0 + cell_w - sw - 16
        iy = footer_top + max(0, (64 - sh) // 2)
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box1[0] > box4[2] or box1[3] < box4[1] or box1[1] > box4[3])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 52, 255), outline=(102, 96, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 14, footer_top + 12), f"{idx + 1}. {short_id}", fill=(242, 240, 248, 255))
        draw.text((x0 + 14, footer_top + 30), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(174, 168, 194, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
