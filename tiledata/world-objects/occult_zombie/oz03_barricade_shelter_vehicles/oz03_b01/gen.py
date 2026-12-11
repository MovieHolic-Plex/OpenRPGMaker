#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b01.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b01
Title: 생존자 바리케이드·함정·거점 방어물 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult zombie survival RPG top-down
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def outline_opaque(self, col: RGBA) -> None:
        """Ensure a crisp 4-neighbor outer outline around existing opaque pixels."""
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if not orig[y, x]:
                    if (
                        (x > 0 and orig[y, x - 1])
                        or (x + 1 < self.w and orig[y, x + 1])
                        or (y > 0 and orig[y - 1, x])
                        or (y + 1 < self.h and orig[y + 1, x])
                    ):
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_sandbag(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Draw a 3/4 top-down plump burlap sandbag with top plane + shaded belly."""
    ink = R["ink"]
    strw = R["straw"]
    yel = R["yellow"]
    soil = R["soil"]
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    c.rect(x0, y0, x1, y1, ink[0])
    c.px(x0, y0, None)
    c.px(x1, y0, None)
    # 3/4 top plane
    for x in range(x0 + 1, x1):
        c.px(x, y0 + 1, yel[4] if x < x0 + w // 2 else strw[4])
        if h >= 5:
            c.px(x, y0 + 2, strw[3] if x < x0 + (w * 2) // 3 else strw[2])
    # Front rounded belly
    fy_start = y0 + (3 if h >= 5 else 2)
    for y in range(fy_start, y1):
        for x in range(x0 + 1, x1):
            col = strw[2] if y == fy_start else soil[2]
            if x == x0 + 1:
                col = strw[3]
            elif x == x1 - 1:
                col = soil[1]
            c.px(x, y, col)
    # Tied neck crease on right end
    if w >= 7:
        c.px(x1 - 2, y0 + h // 2, ink[0])
        c.px(x0 + w // 2, y0 + 2, yel[2])


def draw_tire_flat_34(c: Canvas, cx: float, cy: float, rx: float, ry: float, thickness: int) -> None:
    """Draw a 3/4 horizontal rubber car tire with visible top tread ring, dark inner well, and front tread wall."""
    ink = R["ink"]
    kur = R["kuro"]
    tar = R["tarmac"]
    stl = R["steel"]

    # Bottom outline & front sidewall cylinder
    for dy in range(thickness, -1, -1):
        col = ink[0] if dy == thickness else kur[1]
        c.ellipse(cx, cy + dy, rx + 0.6, ry + 0.6, col)

    # Front rubber wall shading + vertical tread lugs
    for y in range(int(cy), int(cy + thickness) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            dxn = (x - cx) / max(rx, 1.0)
            if abs(dxn) <= 0.96 and c.get_alpha(x, y) == 255:
                tread = (x % 2 == 0)
                if dxn < -0.35:
                    col = tar[3] if tread else kur[2]
                elif dxn < 0.35:
                    col = tar[2] if tread else kur[1]
                else:
                    col = kur[1] if tread else kur[0]
                c.px(x, y, col)
    # Re-enforce bottom silhouette outline
    c.ellipse_ring(cx, cy + thickness, rx + 0.7, ry + 0.7, rx - 0.5, ry - 0.5, ink[0])

    # 3/4 Top plane of tire
    c.ellipse(cx, cy, rx + 0.6, ry + 0.6, ink[0])
    c.ellipse(cx, cy, rx - 0.4, ry - 0.4, tar[3])
    # Top-left highlight arc on rubber shoulder
    for x in range(int(cx - rx + 1), int(cx + 2)):
        for y in range(int(cy - ry + 1), int(cy + 1)):
            dxn = (x - cx) / max(rx - 0.5, 1.0)
            dyn = (y - cy) / max(ry - 0.5, 1.0)
            d2 = dxn * dxn + dyn * dyn
            if 0.42 <= d2 <= 0.95:
                c.px(x, y, tar[5] if (x + y) % 2 == 0 else tar[4])
    # Inner dark wheel hole / steel hub
    c.ellipse(cx, cy + 0.2, rx * 0.46, ry * 0.46, ink[0])
    c.ellipse(cx, cy + 0.5, rx * 0.34, ry * 0.34, stl[2])
    c.px(int(cx - 1), int(cy), stl[4])


# ---------------------------------------------------------------------------
# 1. oz-w03-bar-junk — 64x32px (4x2, Class A)
# 가구·철판·타이어 엮은 생존자 바리케이드 — Sturdy improvised survivor street
# barricade built from plywood, tires, and rebar.
# ---------------------------------------------------------------------------
def make_bar_junk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    asp = R["asphalt"]
    kur = R["kuro"]
    tar = R["tarmac"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    yel = R["yellow"]

    # Ground contact shadow across full barricade footprint
    c.ellipse(31.5, 28.0, 29.5, 3.2, ink[0])
    c.rect(4, 26, 59, 29, ink[0])
    c.rect(6, 27, 57, 28, asp[0])

    # --- Back Layer: Jutting Rusty Rebar Rods & Angled Timber Beams (y=2..14) ---
    rebar_specs = [
        (9, 13, 6, 3),
        (14, 12, 13, 2),
        (26, 11, 24, 2),
        (31, 11, 33, 2),
        (43, 12, 45, 3),
        (51, 14, 55, 4),
    ]
    for x0, y0, x1, y1 in rebar_specs:
        c.line(x0 - 1, y0, x1 - 1, y1, ink[0])
        c.line(x0 + 1, y0, x1 + 1, y1, ink[0])
        c.line(x0, y0, x1, y1, aka[4] if x0 % 2 == 0 else stl[4])
        c.px(x1, y1, cha[6] if x0 % 2 == 0 else stl[6])

    # Angled 2x4 timber strut jutting behind center-left (x=18..23, y=3..12)
    c.polygon([(17, 12), (20, 3), (23, 4), (20, 13)], ink[0])
    c.line(18, 11, 21, 4, ced[5])
    c.line(19, 11, 22, 4, wod[4])

    # --- Left-Center: Overturned Broken Wooden Desk / Cabinet Carcass (x=5..24, y=7..26) ---
    c.rect(5, 7, 24, 26, ink[0])
    # 3/4 Top plane of overturned cabinet side (y=8..12)
    for y in range(8, 13):
        for x in range(6, 24):
            col = fwd[4] if y <= 9 else fwd[3]
            if x in (11, 17):
                col = wod[3]
            if y == 8 and x < 20:
                col = fwd[5]
            c.px(x, y, col)
    # Front face of cabinet: two drawer bays (one missing/smashed, one ajar)
    c.rect(6, 13, 23, 25, wod[2])
    c.hline(6, 23, 13, fwd[4])  # crisp top-front bevel ridge
    # Upper smashed drawer cavity (x=7..15, y=15..19)
    c.rect(7, 15, 15, 19, dwd[0])
    c.rect(8, 16, 14, 18, dwd[1])
    c.hline(8, 12, 18, wod[3])  # splintered inner rail
    # Lower drawer face slightly tilted (x=7..15, y=20..24)
    c.rect(7, 20, 15, 24, fwd[2])
    c.hline(7, 15, 20, fwd[3])
    c.hline(10, 12, 22, yel[4])  # brass drawer pull
    # Right cabinet door panel (x=17..22, y=15..24)
    c.rect(17, 15, 22, 24, wod[3])
    c.frame(17, 15, 22, 24, dwd[2])
    c.px(18, 19, yel[4])

    # --- Center-Right: Welded Corrugated Galvanized Steel Sheet (x=23..46, y=8..28) ---
    c.rect(23, 8, 46, 28, ink[0])
    # 3/4 Top crimped edge of corrugated sheet (y=9..10)
    for x in range(24, 46):
        rib = (x - 24) % 3
        c.px(x, 9, ibu[6] if rib == 0 else (ibu[5] if rib == 1 else ibu[3]))
        c.px(x, 10, ibu[5] if rib == 0 else (ibu[4] if rib == 1 else ibu[2]))
    # Vertical corrugated front ribs (y=11..27)
    for y in range(11, 28):
        for x in range(24, 46):
            rib = (x - 24) % 3
            if rib == 0:
                col = ibu[5] if y < 21 else ibu[4]
            elif rib == 1:
                col = ibu[3] if y < 22 else ibu[2]
            else:
                col = ibu[1]
            # Rust patches & grime near bottom and weld seam
            if (x in (27, 28, 38, 39) and y > 21) or (y == 19 and x % 4 == 0):
                col = aka[3] if rib == 0 else cha[2]
            c.px(x, y, col)

    # Spray-painted red/white warning diagonal band across corrugated iron (x=26..43, y=13..22)
    for y in range(14, 22):
        for x in range(26, 43):
            rib = (x - 24) % 3
            band = (x + y) % 6
            if band in (0, 1):
                c.px(x, y, red[4] if rib == 0 else (red[2] if rib == 1 else red[1]))
            elif band in (3, 4) and 15 <= y <= 20:
                c.px(x, y, wht[5] if rib == 0 else (crm[3] if rib == 1 else crm[1]))

    # --- Diagonal Nailed Plywood Plank Slapped Across Left-Center Gap (x=14..31, y=14..27) ---
    ply_pts = [(14, 17), (29, 13), (31, 22), (16, 26)]
    c.polygon([(13, 16), (30, 12), (32, 23), (15, 27)], ink[0])
    c.polygon(ply_pts, ced[3])
    # 3/4 Top plank thickness highlight along top edge of plywood
    c.line(14, 16, 29, 12, ced[6])
    c.line(14, 17, 29, 13, ced[5])
    # Wood grain streaks, blood splatter & nails on plywood
    c.line(16, 20, 28, 17, ced[4])
    c.line(17, 23, 29, 20, wod[3])
    for nx, ny in [(16, 18), (17, 24), (28, 15), (29, 20)]:
        c.px(nx, ny, ink[0])
        c.px(nx, ny - 1, stl[5])
    c.px(22, 18, red[2])
    c.px(23, 19, red[1])
    c.px(22, 20, red[1])

    # --- Left Flank: Stacked Rubber Car Tires (x=2..17, y=14..29) ---
    draw_tire_flat_34(c, 9.5, 23.0, 7.0, 3.3, 4)
    draw_tire_flat_34(c, 10.5, 18.0, 6.5, 3.0, 4)

    # --- Right Flank: Heavy Stacked & Leaning Truck Tires (x=43..61, y=12..29) ---
    draw_tire_flat_34(c, 52.0, 23.0, 7.5, 3.4, 4)
    # Angled upper tire leaning against corrugated sheet (x=44..58, y=11..23)
    c.ellipse(51.0, 17.0, 6.8, 5.6, ink[0])
    c.ellipse(51.5, 17.0, 5.6, 4.6, tar[2])
    c.ellipse(50.5, 16.5, 5.2, 4.2, tar[4])
    # Tire tread notches along leaning tire rim
    for ty in range(13, 22, 2):
        c.px(46, ty, kur[1])
        c.px(56, ty, kur[0])
    # Steel wheel rim visible inside leaning tire
    c.ellipse(51.2, 17.2, 2.8, 2.3, ink[0])
    c.ellipse(51.2, 17.2, 2.0, 1.6, stl[3])
    c.px(51, 17, stl[5])

    # Small foreground sandbag wedged at center foot (x=31..41, y=23..29)
    draw_sandbag(c, 31, 23, 11, 6)

    # Steel binding wire & chain lashing across barricade joints
    c.line(16, 19, 25, 17, stl[4])
    c.line(43, 16, 48, 18, stl[5])
    c.px(24, 17, stl[6])
    c.px(45, 17, stl[6])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-bar-wire — 48x32px (3x2, Class A)
# 말뚝에 감은 촘촘한 가시철조망 방벽 — Crossed timber posts strung tightly
# with gleaming coiled razor-wire loops.
# ---------------------------------------------------------------------------
def make_bar_wire() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    red = R["red"]
    crm = R["cream"]

    # Ground contact shadow across cheval-de-frise span
    c.ellipse(23.5, 28.0, 21.5, 2.8, ink[0])
    c.rect(4, 27, 43, 29, ink[0])
    c.hline(6, 41, 28, asp[0])

    # Sandbag anchors at outer bases
    draw_sandbag(c, 3, 23, 9, 6)
    draw_sandbag(c, 36, 23, 9, 6)

    # Rear horizontal tie-pole connecting X-frames (x=6..41, y=16..18)
    c.rect(6, 16, 41, 18, ink[0])
    c.hline(7, 40, 16, ced[4])
    c.hline(7, 40, 17, wod[2])

    # --- Back Arcs of Concertina Razor-Wire Coils (behind posts for 3D depth) ---
    coil_centers = [10, 15, 20, 24, 28, 33, 38]
    for cx in coil_centers:
        # Upper coil back half
        for a_deg in range(150, 390, 12):
            rad = math.radians(a_deg)
            px = int(round(cx + 4.2 * math.cos(rad)))
            py = int(round(15.0 + 6.8 * math.sin(rad)))
            c.px(px, py, stl[1])
            c.px(px, py - 1, stl[2])
        # Lower apron coil back half
        for a_deg in range(160, 380, 15):
            rad = math.radians(a_deg)
            px = int(round(cx + 3.5 * math.cos(rad)))
            py = int(round(21.5 + 4.8 * math.sin(rad)))
            c.px(px, py, stl[1])

    # --- Three Sturdy X-Crossed Timber Post Trestles (x=8, 24, 39) ---
    for px_c in (9, 24, 39):
        # Back-sloping leg (\) from top-left to bottom-right
        for step in range(21):
            lx = px_c - 4 + (step * 8) // 20
            ly = 7 + step
            c.rect(lx - 1, ly, lx + 2, ly + 1, ink[0])
        for step in range(20):
            lx = px_c - 4 + (step * 8) // 20
            ly = 7 + step
            c.px(lx, ly, ced[4])
            c.px(lx + 1, ly, wod[2])
        # 3/4 beveled top cap of (\) post
        c.rect(px_c - 4, 6, px_c - 3, 7, ced[6])

        # Front-sloping leg (/) from top-right to bottom-left
        for step in range(21):
            lx = px_c + 3 - (step * 8) // 20
            ly = 6 + step
            c.rect(lx - 1, ly, lx + 2, ly + 1, ink[0])
        for step in range(20):
            lx = px_c + 3 - (step * 8) // 20
            ly = 6 + step
            c.px(lx, ly, ced[5] if step < 8 else ced[4])
            c.px(lx + 1, ly, wod[3] if step < 8 else dwd[2])
        # 3/4 beveled top cap of (/) post
        c.rect(px_c + 3, 5, px_c + 4, 6, ced[6])
        c.px(px_c + 2, 5, ink[0])
        c.px(px_c + 5, 5, ink[0])

        # Heavy iron wire binding at X intersection
        c.rect(px_c - 2, 15, px_c + 2, 18, ink[0])
        c.hline(px_c - 1, px_c + 1, 16, stl[5])
        c.hline(px_c - 1, px_c + 1, 17, stl[3])

    # Taut central barbed strand running top & mid
    c.hline(5, 42, 9, stl[3])
    c.hline(4, 43, 21, stl[3])

    # --- Front Gleaming Arcs of Concertina Razor-Wire Loops + Razor Barbs ---
    for idx, cx in enumerate(coil_centers):
        for a_deg in range(-30, 165, 10):
            rad = math.radians(a_deg)
            px = int(round(cx + 4.2 * math.cos(rad)))
            py = int(round(15.0 + 6.8 * math.sin(rad)))
            c.px(px, py + 1, ink[0])
            col = stl[6] if py <= 15 else (stl[5] if py <= 19 else stl[4])
            c.px(px, py, col)
        # Top loop arch highlight so full helical ring reads clearly
        c.px(cx - 1, 8, stl[5])
        c.px(cx, 8, cwh[5])
        c.px(cx + 1, 8, stl[4])

        # Foreground lower apron coil loops
        for a_deg in range(-20, 170, 12):
            rad = math.radians(a_deg)
            px = int(round(cx + 3.5 * math.cos(rad)))
            py = int(round(21.5 + 4.8 * math.sin(rad)))
            c.px(px, py + 1, ink[0])
            c.px(px, py, stl[5] if py < 24 else stl[3])

        # Gleaming razor-blade cross barbs
        bx = cx + (2 if idx % 2 == 0 else -2)
        by = 11 if idx % 2 == 0 else 18
        c.px(bx, by, wht[6])
        c.px(bx - 1, by - 1, stl[5])
        c.px(bx + 1, by + 1, stl[4])

    # Gritty survival details: snagged cloth strip & dried blood on barbs
    c.rect(16, 12, 18, 15, crm[3])
    c.px(17, 12, crm[5])
    c.px(17, 15, red[2])
    c.px(29, 11, red[2])
    c.px(30, 12, red[1])
    c.px(13, 20, cha[4])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-bar-spik — 48x32px (3x2, Class A)
# 좀비 저지용 뾰족 철근 목책 방벽 — Angled sharpened timber and steel rebar
# anti-zombie stake wall.
# ---------------------------------------------------------------------------
def make_bar_spik() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    asp = R["asphalt"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]

    # Ground contact shadow
    c.ellipse(23.5, 28.0, 22.0, 3.0, ink[0])
    c.rect(3, 26, 44, 29, ink[0])
    c.hline(5, 42, 28, asp[0])

    # Rear diagonal A-frame brace struts behind the stake wall
    for sx in (10, 24, 37):
        c.line(sx, 13, sx - 2, 26, ink[0])
        c.line(sx + 1, 13, sx - 1, 26, dwd[2])
        c.line(sx + 2, 13, sx, 26, ink[0])

    # Sandbags anchoring the base behind/between stakes
    draw_sandbag(c, 4, 22, 11, 7)
    draw_sandbag(c, 18, 23, 12, 6)
    draw_sandbag(c, 33, 22, 11, 7)

    # Heavy horizontal notched sleeper beam at base (x=3..44, y=19..24)
    c.rect(3, 19, 44, 24, ink[0])
    c.hline(4, 43, 20, fwd[4])  # 3/4 top face of horizontal brace log
    c.hline(4, 43, 21, fwd[3])
    c.hline(4, 43, 22, wod[3])  # front face of log
    c.hline(4, 43, 23, dwd[2])

    # --- Interwoven Rusty Sharpened Steel Rebar Spikes ---
    rebar_stakes = [
        (9, 25, 7, 5),
        (15, 25, 14, 4),
        (21, 25, 21, 3),
        (27, 25, 28, 4),
        (33, 25, 34, 4),
        (39, 25, 41, 5),
    ]
    for bx, by, tx, ty in rebar_stakes:
        c.line(bx - 1, by, tx - 1, ty + 1, ink[0])
        c.line(bx + 1, by, tx + 1, ty + 1, ink[0])
        c.line(bx, by, tx, ty, aka[4] if bx % 2 == 1 else stl[3])
        c.px(tx, ty, stl[6])      # honed sharpened steel point!
        c.px(tx, ty + 1, stl[5])
        c.px(tx, ty - 1, ink[0])

    # --- Row of 7 Heavy Angled Sharpened Timber Palisade Stakes ---
    stake_specs = [
        (5, 5, False),
        (11, 3, True),
        (17, 4, False),
        (24, 3, True),
        (30, 4, False),
        (36, 3, False),
        (42, 5, True),
    ]
    for sx, tip_y, bloodied in stake_specs:
        # Angled forward-leaning stake body from base (sx+1, 27) up to tip (sx, tip_y)
        for y in range(tip_y + 4, 28):
            ox = sx + (1 if y > 17 else 0)
            c.px(ox - 2, y, ink[0])
            c.px(ox - 1, y, ced[4] if y < 18 else wod[4])  # left top-lit face
            c.px(ox, y, wod[3] if y < 20 else wod[2])      # center timber grain
            c.px(ox + 1, y, dwd[2] if y < 21 else dwd[1])  # right shaded cylinder
            c.px(ox + 2, y, ink[0])
        c.hline(sx - 1, sx + 2, 28, ink[0])

        # Crisp whittled 3/4 conical wood point (tip_y .. tip_y+4)
        c.px(sx, tip_y - 1, ink[0])
        c.px(sx - 1, tip_y, ink[0])
        c.px(sx, tip_y, ced[6])
        c.px(sx + 1, tip_y, ink[0])

        c.px(sx - 1, tip_y + 1, ink[0])
        c.px(sx, tip_y + 1, ced[6])
        c.px(sx + 1, tip_y + 1, ced[4])
        c.px(sx + 2, tip_y + 1, ink[0])

        for wy in (tip_y + 2, tip_y + 3):
            c.px(sx - 2, wy, ink[0])
            c.px(sx - 1, wy, ced[5])
            c.px(sx, wy, cha[6] if not bloodied else red[2])
            c.px(sx + 1, wy, cha[4] if not bloodied else brk[1])
            c.px(sx + 2, wy, ink[0])

        if bloodied:
            c.px(sx, tip_y + 1, red[3])
            c.px(sx, tip_y + 4, brk[2])
            c.px(sx + 1, tip_y + 5, red[0])

    # Front cross-bar & twisted iron wire lashing binding all stakes tightly (y=15..17)
    c.rect(3, 15, 44, 17, ink[0])
    for x in range(4, 44):
        on_knot = any(abs(x - sx) <= 1 for sx, _, _ in stake_specs)
        if on_knot:
            c.px(x, 15, stl[5])
            c.px(x, 16, stl[3])
        else:
            c.px(x, 15, ced[4])
            c.px(x, 16, wod[2])
    # Extra barbed wire strand across upper mid-stakes (y=10..11)
    for x in range(5, 43):
        wy = 10 + (1 if (x // 3) % 2 == 1 else 0)
        c.px(x, wy, stl[4] if x % 2 == 0 else stl[2])
        if x % 6 == 0:
            c.px(x, wy - 1, stl[6])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-bar-gate — 64x48px (4x3, Class A)
# 골판 철판 용접 생존자 거점 슬라이드 문 — Reinforced corrugated-steel
# settlement gate spray-painted with white warning stripes.
# ---------------------------------------------------------------------------
def make_bar_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    asp = R["asphalt"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]

    # Ground contact shadow & embedded steel sliding track rail (y=42..46)
    c.rect(2, 43, 61, 46, ink[0])
    c.hline(3, 60, 43, stl[4])  # 3/4 top flange of ground track
    c.hline(3, 60, 44, kur[0])  # dark track channel groove
    c.hline(3, 60, 45, stl[2])  # front lip of ground track
    c.hline(5, 58, 46, asp[0])

    # --- Top Barbed-Wire Anti-Climb Coil Along Gate Header (x=10..53, y=2..8) ---
    for cx in range(12, 53, 5):
        c.ellipse_ring(cx, 5.5, 2.8, 2.6, 1.3, 1.2, stl[3])
        c.px(cx - 1, 3, stl[6])
        c.px(cx, 3, cwh[5])
        c.px(cx + 1, 4, stl[5])
    c.hline(10, 53, 5, stl[4])

    # --- Main Sliding Welded Steel Gate Panel (x=9..55, y=8..42) ---
    c.rect(9, 8, 55, 42, ink[0])

    # 3/4 Top horizontal box-beam header of sliding gate (y=8..11)
    c.hline(10, 54, 9, stl[6])   # top-left lit upper plane
    c.hline(10, 54, 10, stl[4])  # 3/4 top surface
    c.hline(10, 54, 11, stl[2])  # front upper weld seam
    c.hline(10, 54, 12, ink[0])

    # Outer vertical & bottom heavy square-tube welded steel frame
    for y in range(11, 41):
        c.px(10, y, stl[5])
        c.px(11, y, stl[3])
        c.px(12, y, ink[0])
        c.px(52, y, ink[0])
        c.px(53, y, stl[4])
        c.px(54, y, stl[2])
    c.hline(10, 54, 39, ink[0])
    c.hline(10, 54, 40, stl[4])  # bottom rail top bevel
    c.hline(10, 54, 41, stl[2])

    # Two heavy steel roller wheel housings under gate frame (x=14..19, x=45..50)
    for wx in (14, 45):
        c.rect(wx, 40, wx + 5, 44, ink[0])
        c.rect(wx + 1, 41, wx + 4, 43, stl[3])
        c.px(wx + 2, 41, stl[5])
        c.px(wx + 2, 43, kur[2])

    # --- Corrugated Galvanized Steel Infill Sheets (x=13..51, y=13..38) ---
    for y in range(13, 39):
        for x in range(13, 52):
            rib = (x - 13) % 3
            if rib == 0:
                col = ibu[5] if y < 27 else ibu[4]
            elif rib == 1:
                col = ibu[3] if y < 29 else ibu[2]
            else:
                col = ibu[1]
            # Horizontal sheet-weld seam at y=26 with rust drips
            if y == 26:
                col = stl[1] if rib == 2 else cha[3]
            elif y in (27, 28) and (x in (17, 18, 29, 41, 42)):
                col = aka[3] if rib == 0 else cha[2]
            elif y >= 36 and (x + y) % 3 == 0:
                col = cha[2]
            c.px(x, y, col)

    # --- Bold White Spray-Painted Diagonal Warning Stripes Over Corrugated Ribs ---
    # Upper & lower chevron/diagonal warning stripes wrapping across the 3D corrugations
    for y in range(16, 36):
        for x in range(15, 50):
            rib = (x - 13) % 3
            # Diagonal hazard stripe pattern
            diag = (x + y) % 8
            in_band = (21 <= y <= 33) and (diag in (0, 1, 2))
            if in_band:
                # Modulate white spray paint brightness by corrugation ridge/trough!
                if rib == 0:
                    col = wht[6] if diag == 1 else wht[5]
                elif rib == 1:
                    col = wht[4]
                else:
                    col = cwh[2]
                # Paint overspray feathering at top/bottom edge of band
                if y in (21, 33) and (x % 2 == 1):
                    continue
                c.px(x, y, col)

    # Red spray-painted survivor keep-out stencil accent on upper-left panel (x=16..23, y=14..19)
    c.line(16, 15, 21, 19, red[3])
    c.line(21, 15, 16, 19, red[3])
    c.px(18, 17, red[4])
    c.px(19, 17, red[4])

    # Diagonal welded flat-steel reinforcement brace bar across gate (x=13..51, y=27..38)
    for x in range(13, 52):
        by = 27 + ((x - 13) * 11) // 38
        c.px(x, by - 1, stl[5])
        c.px(x, by, stl[3])
        c.px(x, by + 1, ink[0])
    # Rivet / weld spots on steel gusset corners
    for rx, ry in [(14, 14), (50, 14), (14, 37), (50, 37), (32, 26)]:
        c.px(rx, ry, cha[6])
        c.px(rx + 1, ry, stl[1])

    # Protruding 3/4 Armored Guard Peep-Slit Hatch (x=31..40, y=15..20)
    c.rect(31, 15, 40, 20, ink[0])
    c.hline(32, 39, 15, stl[6])  # 3/4 top hood plane
    c.hline(32, 39, 16, stl[4])
    c.rect(32, 17, 39, 19, stl[3])
    c.hline(33, 38, 18, ink[0])  # dark viewing slot
    c.px(35, 18, aka[5])         # faint survivor lantern glint inside

    # --- Left Guide H-Beam Pillar & Concrete Bollard Block (x=2..10, y=6..45) ---
    c.rect(3, 6, 9, 44, ink[0])
    # 3/4 top cap of H-beam post
    c.rect(4, 7, 8, 8, stl[5])
    c.hline(4, 8, 7, stl[6])
    for y in range(9, 34):
        c.px(4, y, stl[4])
        c.px(5, y, stl[5])
        c.px(6, y, stl[2])
        c.px(7, y, stl[3])
        c.px(8, y, stl[1])
    # Guide roller bracket holding top of sliding gate (x=7..12, y=11..14)
    c.rect(7, 11, 12, 14, ink[0])
    c.rect(8, 12, 11, 13, cha[5])
    # Heavy concrete anchor block at base of left post (x=2..10, y=33..45)
    c.rect(2, 33, 10, 45, ink[0])
    c.rect(3, 34, 9, 36, con[5])  # 3/4 concrete top plane
    c.hline(3, 9, 34, con[6])
    for y in range(37, 45):
        for x in range(3, 10):
            c.px(x, y, con[3] if x <= 6 else con[2])
    c.px(4, 39, con[1])
    c.px(5, 40, con[1])

    # --- Right Receiver Steel Post, Chain Latch & Red Lock Box (x=54..61, y=7..45) ---
    c.rect(55, 7, 60, 44, ink[0])
    c.rect(56, 8, 59, 9, stl[5])  # 3/4 top cap
    c.hline(56, 59, 8, stl[6])
    for y in range(10, 44):
        c.px(56, y, stl[4])
        c.px(57, y, stl[3])
        c.px(58, y, stl[2])
        c.px(59, y, stl[1])
    # Heavy red slam-latch lock box & chain securing gate shut (x=51..58, y=23..29)
    c.rect(53, 23, 58, 29, ink[0])
    c.hline(54, 57, 24, red[4])  # 3/4 top of latch housing
    c.rect(54, 25, 57, 28, red[2])
    c.px(54, 26, red[3])
    # Chain & padlock linking gate stile to post
    c.hline(50, 55, 26, stl[5])
    c.hline(50, 55, 27, ink[0])
    c.px(52, 28, cha[6])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-bar-twr — 48x48px (3x3, Class A)
# 비계 파이프로 세운 간이 감시 망루 받침 — Scaffold-frame survivor lookout
# post with sandbags, binoculars, and floodlight.
# ---------------------------------------------------------------------------
def make_bar_twr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    mos = R["moss"]

    # Ground contact shadow uniting the 4 scaffold legs & sandbag ballast
    c.ellipse(23.5, 43.0, 19.5, 3.5, ink[0])
    c.rect(6, 41, 41, 45, asp[0])
    c.ellipse_ring(23.5, 43.0, 19.5, 3.5, 17.5, 2.2, ink[0])

    # --- Rear Scaffold Pipes & Rear X-Brace (x=10..37, y=18..41) ---
    # Rear-left vertical pipe (x=10..12, y=18..40) & Rear-right (x=35..37, y=18..40)
    for rx in (10, 35):
        c.rect(rx, 18, rx + 2, 40, ink[0])
        c.vline(rx + 1, 18, 39, stl[2])
        # Base plate
        c.rect(rx - 1, 39, rx + 3, 41, ink[0])
        c.hline(rx, rx + 2, 40, stl[3])

    # Rear diagonal X-brace pipes
    c.line(12, 22, 35, 38, stl[1])
    c.line(35, 22, 12, 38, stl[2])
    # Side ledger pipes connecting rear legs to front legs in 3/4 depth
    c.line(8, 34, 11, 31, stl[2])
    c.line(39, 34, 36, 31, stl[2])

    # Ballast sandbags stacked inside/under left scaffold base (x=9..23, y=35..43)
    draw_sandbag(c, 10, 38, 10, 5)
    draw_sandbag(c, 18, 39, 9, 5)
    draw_sandbag(c, 12, 35, 9, 5)

    # --- Front Diagonal X-Brace & Horizontal Scaffold Ledger (y=23..42) ---
    c.line(8, 24, 39, 41, ink[0])
    c.line(8, 25, 39, 42, stl[3])
    c.line(39, 24, 8, 41, ink[0])
    c.line(39, 25, 8, 42, stl[4])
    c.px(23, 33, cha[5])  # center swivel coupler clamp

    # Front horizontal mid-transom pipe (y=33..34)
    c.rect(7, 33, 40, 35, ink[0])
    c.hline(8, 39, 34, stl[4])

    # --- Front-Left & Front-Right Galvanized Scaffold Columns (x=6..8, x=39..41) ---
    for fx in (6, 39):
        c.rect(fx - 1, 9, fx + 2, 45, ink[0])
        for y in range(10, 44):
            c.px(fx, y, stl[5])      # top-left highlight cylinder edge
            c.px(fx + 1, y, stl[3])  # shaded right side
        # 3/4 Steel screw-jack base plate (y=43..45)
        c.rect(fx - 2, 43, fx + 3, 46, ink[0])
        c.hline(fx - 1, fx + 2, 44, stl[5])
        c.hline(fx - 1, fx + 2, 45, stl[3])
        # Scaffold coupler clamps at joints
        for cy in (11, 21, 34):
            c.rect(fx - 1, cy, fx + 2, cy + 1, cha[5])
            c.px(fx, cy, cha[6])

    # --- Bolted Steel Climbing Ladder on Front-Right Bay (x=29..36, y=21..45) ---
    for lx in (29, 35):
        c.vline(lx - 1, 21, 45, ink[0])
        c.vline(lx, 21, 45, stl[5])
        c.vline(lx + 1, 21, 45, ink[0])
    for ry in range(24, 44, 4):
        c.hline(30, 34, ry - 1, ink[0])
        c.hline(30, 34, ry, stl[4])
        c.hline(30, 34, ry + 1, ink[0])

    # --- Elevated 3/4 Wooden Plank Lookout Deck (x=5..42, y=15..23) ---
    c.rect(5, 15, 42, 23, ink[0])
    # 3/4 Top surface of 3 horizontal scaffold planks (y=16..20)
    for y in range(16, 21):
        for x in range(6, 42):
            if y in (17, 19):
                col = dwd[2] if x % 5 != 0 else dwd[1]  # plank gap lines
            else:
                col = ced[5] if x < 26 else ced[4]
                if (x + y) % 7 == 0:
                    col = fwd[3]
            c.px(x, y, col)
    # Front vertical plank thickness + steel ledger pipe (y=21..22)
    c.hline(6, 41, 21, wod[3])
    c.hline(6, 41, 22, stl[4])

    # Rear & Side Upper Guardrail Pipes around Lookout Deck (y=8..16)
    c.rect(9, 8, 37, 10, ink[0])
    c.hline(10, 36, 9, stl[4])
    # Side guardrails sloping forward in 3/4 perspective
    c.line(10, 9, 7, 11, stl[5])
    c.line(36, 9, 40, 11, stl[4])

    # Olive/moss canvas wind-tarp lashed on left guardrail corner (x=6..14, y=10..19)
    c.rect(6, 10, 14, 19, ink[0])
    for y in range(11, 19):
        for x in range(7, 14):
            col = mos[3] if y <= 13 else (mos[2] if x <= 11 else mos[1])
            c.px(x, y, col)
    c.hline(7, 13, 11, mos[4])

    # --- Stacked Sandbag Parapet on Front-Left Platform Edge (x=11..29, y=11..21) ---
    draw_sandbag(c, 11, 15, 9, 6)
    draw_sandbag(c, 19, 15, 10, 6)
    draw_sandbag(c, 14, 11, 10, 5)

    # Front safety waist-rail pipe passing at y=11..12 (right of sandbags to ladder opening)
    c.rect(23, 11, 40, 13, ink[0])
    c.hline(24, 39, 12, stl[5])

    # --- Field Binoculars Resting on Top Sandbag (x=21..27, y=9..13) ---
    c.rect(21, 9, 27, 13, ink[0])
    # Twin barrels in 3/4 angle pointing forward-left
    c.rect(22, 10, 23, 12, kur[3])
    c.rect(25, 10, 26, 12, kur[2])
    c.px(24, 10, stl[4])  # central focus bridge
    c.px(22, 12, gls[5])  # cyan lens glint 1
    c.px(25, 12, gls[5])  # cyan lens glint 2

    # --- Clamp-Mounted Industrial Halogen Floodlight on Front-Right Post (x=35..44, y=2..13) ---
    # Pipe mount mast
    c.rect(38, 7, 41, 12, ink[0])
    c.vline(39, 7, 11, stl[5])
    c.vline(40, 7, 11, stl[3])
    # Floodlight rectangular housing tilted slightly forward-left (x=35..44, y=2..8)
    c.rect(35, 2, 44, 8, ink[0])
    # 3/4 Top yellow/orange industrial metal hood (y=3..4)
    c.hline(36, 43, 3, cha[7])
    c.hline(36, 43, 4, cha[5])
    # Bright halogen glass reflector face (x=36..42, y=5..7) + shaded right side (x=43)
    c.rect(36, 5, 42, 7, cwh[4])
    c.rect(37, 5, 41, 6, wht[6])
    c.px(36, 7, gls[5])
    c.px(42, 7, gls[5])
    c.vline(43, 4, 7, cha[3])
    # Black power cable coiled down right column with red electrical tape
    for cy in (15, 19, 26, 31, 38):
        c.px(41, cy, kur[0])
        c.px(41, cy + 1, red[3] if cy in (19, 31) else kur[1])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-bar-can — 48x16px (3x1, Class A)
# 접근 경보용 깡통 줄 함정 말뚝 — Low tripwire strung between stakes hung
# with clattering tin cans and flare.
# ---------------------------------------------------------------------------
def make_bar_can() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    asp = R["asphalt"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    soil = R["soil"]
    stn = R["stone"]

    # Ground contact shadows under stakes & subtle shadow ticks under cans
    c.ellipse(7.0, 14.0, 4.5, 1.5, ink[0])
    c.ellipse(40.5, 14.0, 4.5, 1.5, ink[0])
    for sx in (15, 20, 25, 30, 35):
        c.hline(sx - 1, sx + 1, 14, asp[0])

    # --- Left Driven Wooden Stake + Wired Red Trip-Flare (x=4..11, y=1..14) ---
    c.rect(4, 1, 8, 14, ink[0])
    # 3/4 Beveled stake top (y=2..3)
    c.hline(5, 7, 2, ced[6])
    c.hline(5, 7, 3, ced[4])
    for y in range(4, 14):
        c.px(5, y, ced[4])
        c.px(6, y, wod[3])
        c.px(7, y, wod[1])
    # Wire wrap & soil mound at foot
    c.hline(5, 7, 5, stl[5])
    c.hline(4, 8, 13, soil[2])
    c.px(5, 13, soil[3])

    # Strapped Red Pull-Pin Trip Flare on inner face of left stake (x=8..11, y=4..12)
    c.rect(8, 4, 11, 12, ink[0])
    c.hline(9, 10, 5, stl[5])     # top striker cap
    for y in range(6, 12):
        c.px(9, y, red[4])
        c.px(10, y, mapl[3])
    c.px(9, 8, wht[5])            # hazard band on flare
    c.px(11, 6, cha[6])           # pull-pin trigger ring hooked to tripwire!

    # --- Right Driven Angle-Iron & Timber Stake (x=39..44, y=1..14) ---
    c.rect(39, 1, 43, 14, ink[0])
    c.hline(40, 42, 2, stl[6])    # 3/4 top cap
    c.hline(40, 42, 3, stl[4])
    for y in range(4, 14):
        c.px(40, y, stl[5])
        c.px(41, y, stl[3])
        c.px(42, y, stl[1])
    c.hline(40, 42, 5, cha[5])    # wire tie collar
    # Anchor rock wedged at right base (x=42..45, y=11..14)
    c.rect(42, 11, 45, 14, ink[0])
    c.rect(43, 12, 44, 13, stn[3])
    c.px(43, 12, stn[5])

    # --- Taut Metallic Tripwire with Slight Catenary Sag (x=11..39, y=5..6) ---
    for x in range(11, 40):
        wy = 5 if (x < 16 or x > 34) else 6
        c.px(x, wy + 1, ink[0])
        c.px(x, wy, cwh[5] if x % 3 == 0 else stl[4])

    # --- 5 Clattering Hanging Tin Cans Along the Tripwire ---
    # (cx, top_y, label_ramp)
    cans = [
        (14, 7, red),
        (19, 8, cha),
        (24, 7, blu),
        (29, 8, red),
        (34, 7, cha),
    ]
    for cx, ty, lramp in cans:
        # Short wire hanger hook up to tripwire
        c.px(cx + 1, ty - 1, stl[5])
        # Can silhouette (4x6 px)
        c.rect(cx - 1, ty, cx + 3, ty + 5, ink[0])
        # 3/4 Top open tin rim
        c.px(cx, ty, stl[6])
        c.px(cx + 1, ty, stl[5])
        c.px(cx + 2, ty, stl[3])
        # Can body with colored Korean food label band + shiny bottom tin rim
        c.px(cx, ty + 1, stl[5])
        c.px(cx + 1, ty + 1, stl[3])
        c.px(cx + 2, ty + 1, stl[2])
        for ly in (ty + 2, ty + 3):
            c.px(cx, ly, lramp[4])
            c.px(cx + 1, ly, wht[5] if ly == ty + 2 else lramp[3])
            c.px(cx + 2, ly, lramp[2])
        c.px(cx, ty + 4, stl[5])
        c.px(cx + 1, ty + 4, stl[4])
        c.px(cx + 2, ty + 4, stl[2])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-bar-drum — 48x32px (3x2, Class A)
# 불 붙여 굴리는 기름 드럼통 방어선 — Row of chained red fuel drums rigged
# with cloth fuses as a chokepoint barrier.
# ---------------------------------------------------------------------------
def draw_upright_fuel_drum(c: Canvas, x0: int, y0: int) -> None:
    """Draw a crisp 14x23 3/4 upright red 200L fuel drum with white hazard stripe."""
    ink = R["ink"]
    red = R["red"]
    mapl = R["maple"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]

    # Outer silhouette (w=14, h=23: x0..x0+13, y0..y0+22)
    c.rect(x0, y0 + 2, x0 + 13, y0 + 21, ink[0])
    c.ellipse(x0 + 6.5, y0 + 3.0, 6.6, 3.0, ink[0])
    c.ellipse(x0 + 6.5, y0 + 20.5, 6.6, 2.5, ink[0])

    # Cylindrical front body (y0+4 .. y0+20)
    for y in range(y0 + 4, y0 + 21):
        is_stripe = (y0 + 10 <= y <= y0 + 14)
        is_rib = y in (y0 + 9, y0 + 15)
        for dx in range(1, 13):
            x = x0 + dx
            if is_stripe:
                if dx <= 3:
                    col = wht[6]
                elif dx <= 8:
                    col = wht[4]
                elif dx <= 10:
                    col = cwh[2]
                else:
                    col = cwh[1]
            elif is_rib:
                col = red[4] if dx <= 5 else (mapl[3] if dx <= 9 else mapl[1])
            else:
                if dx <= 2:
                    col = red[3]
                elif dx <= 5:
                    col = red[4]
                elif dx <= 8:
                    col = mapl[3]
                elif dx <= 10:
                    col = mapl[2]
                else:
                    col = mapl[1]
            c.px(x, y, col)

    # Red/orange hazard flame diamond stencil on white center band
    c.px(x0 + 6, y0 + 11, red[3])
    c.hline(x0 + 5, x0 + 7, y0 + 12, cha[6])
    c.px(x0 + 6, y0 + 12, red[4])
    c.px(x0 + 6, y0 + 13, red[3])

    # Dark oil spill drip down front
    c.vline(x0 + 9, y0 + 5, y0 + 11, kur[1])
    c.px(x0 + 9, y0 + 12, kur[2])

    # 3/4 Elliptical Top Drum Lid + Raised Chime Rim
    c.ellipse(x0 + 6.5, y0 + 3.0, 5.6, 2.2, red[4])
    c.ellipse(x0 + 6.5, y0 + 3.2, 4.5, 1.5, mapl[2])
    c.hline(x0 + 3, x0 + 8, y0 + 1, red[5])  # bright top-left rim highlight
    # Steel bung ports on top lid
    c.px(x0 + 4, y0 + 3, stl[5])
    c.px(x0 + 9, y0 + 3, kur[0])


def make_bar_drum() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    asp = R["asphalt"]
    red = R["red"]
    mapl = R["maple"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    cha = R["cha"]
    aka = R["aka"]
    stl = R["steel"]
    kur = R["kuro"]
    ced = R["cedar"]
    wod = R["wood"]

    # Ground contact shadow + dark leaked oil pool under drums
    c.ellipse(23.5, 28.0, 22.0, 3.2, ink[0])
    c.rect(4, 26, 43, 29, ink[0])
    c.ellipse(24.0, 28.5, 14.0, 2.0, kur[0])
    c.hline(12, 20, 29, asp[1])

    # Left & Right Upright 200L Red Fuel Drums (x=3..16, x=31..44, y=5..28)
    draw_upright_fuel_drum(c, 3, 5)
    draw_upright_fuel_drum(c, 31, 5)

    # --- Center Roll-Ready Horizontal Red Fuel Drum on Quick-Release Chocks (x=15..32, y=9..28) ---
    # 3/4 curved upper barrel receding slightly back-upward (y=9..24) + circular/elliptical front head (y=13..27)
    c.rect(16, 10, 31, 26, ink[0])
    c.ellipse(23.5, 12.5, 7.6, 3.3, ink[0])
    c.ellipse(23.5, 20.5, 7.6, 7.2, ink[0])

    # Upper 3/4 visible barrel top surface (y=10..16)
    for y in range(10, 17):
        for x in range(17, 31):
            is_white = (11 <= y <= 13)
            if is_white:
                col = wht[6] if x < 23 else (wht[4] if x < 28 else cwh[2])
            else:
                col = red[4] if x < 23 else (mapl[3] if x < 28 else mapl[2])
            c.px(x, y, col)
    c.hline(19, 27, 10, red[5])  # top barrel crown highlight

    # Front circular/elliptical 3/4 drum head facing zombies (cx=23.5, cy=20.5)
    c.ellipse(23.5, 20.5, 6.6, 6.2, red[4])
    c.ellipse(23.5, 20.8, 5.3, 4.9, mapl[2])
    c.ellipse(23.0, 20.3, 4.3, 3.9, mapl[3])
    # Stenciled white hazard bar across front lid
    c.rect(19, 19, 28, 21, wht[4])
    c.hline(20, 26, 19, wht[5])
    c.px(23, 20, red[3])
    c.px(24, 20, red[3])
    # Open bung hole at top-right of front head with oil leak + stuffed cloth fuse!
    c.rect(25, 16, 27, 18, kur[0])
    c.px(25, 16, stl[5])
    c.vline(26, 19, 24, kur[1])

    # Wooden quick-release wheel-chock wedges braced under center drum (x=16..20, x=27..31, y=25..29)
    for wx in (16, 27):
        c.rect(wx, 25, wx + 4, 29, ink[0])
        c.hline(wx + 1, wx + 3, 26, ced[5])
        c.hline(wx + 1, wx + 3, 27, wod[3])
        c.hline(wx + 1, wx + 3, 28, wod[2])

    # --- Heavy Iron Chain Lashing Across All Three Drums + Quick-Pin Padlock ---
    for x in range(4, 44):
        cy = 17 + (1 if 15 <= x <= 32 else 0)
        c.px(x, cy + 1, ink[0])
        c.px(x, cy, stl[5] if x % 2 == 0 else stl[3])
        if x % 2 == 0:
            c.px(x, cy - 1, ink[0])
    # Brass quick-release padlock at x=16, y=18..20
    c.rect(15, 18, 17, 21, ink[0])
    c.rect(16, 19, 16, 20, cha[6])

    # --- Oil-Soaked Cloth Rag Fuses + Lit Glowing Spark on Center Fuse ---
    # Left drum rag fuse (x=10..14, y=2..8)
    c.line(12, 8, 13, 4, crm[4])
    c.line(13, 4, 15, 5, cha[5])
    c.px(12, 3, crm[6])
    c.px(14, 6, aka[4])
    # Right drum rag fuse (x=38..42, y=2..8)
    c.line(40, 8, 41, 4, crm[4])
    c.px(42, 4, cha[5])
    c.px(42, 5, aka[3])
    # Center horizontal drum cloth fuse with lit smoldering ember! (x=25..30, y=13..18)
    c.line(26, 17, 28, 14, crm[4])
    c.px(27, 15, cha[5])
    c.px(29, 13, aka[6])  # glowing orange spark
    c.px(29, 12, wht[6])  # hot ember core
    c.px(28, 12, red[4])
    c.px(30, 13, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-bar-shld — 32x32px (2x2, Class A)
# 차량 문짝 떼어 만든 엄폐 방패벽 — Salvaged car doors welded onto steel
# stands as makeshift street cover.
# ---------------------------------------------------------------------------
def make_bar_shld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    asp = R["asphalt"]
    stl = R["steel"]
    kur = R["kuro"]
    til = R["tile"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    wht = R["white"]
    con = R["concrete"]

    # Ground contact shadow
    c.ellipse(15.5, 28.0, 13.5, 2.8, ink[0])
    c.rect(4, 26, 27, 29, ink[0])
    c.hline(6, 25, 28, asp[0])

    # Welded 3/4 Steel Skid Stand Feet & Concrete Counterweight (y=24..29)
    for fx in (6, 22):
        c.rect(fx - 1, 25, fx + 3, 29, ink[0])
        c.hline(fx, fx + 2, 26, stl[5])  # 3/4 protruding top of angle-iron foot
        c.hline(fx, fx + 2, 27, stl[3])
        c.hline(fx, fx + 2, 28, stl[2])
    # Small concrete block weighting center-left foot (x=11..16, y=25..29)
    c.rect(11, 25, 16, 29, ink[0])
    c.hline(12, 15, 26, con[5])
    c.rect(12, 27, 15, 28, con[3])

    # --- Left Salvaged Slate-Blue Sedan Front Door (x=3..17, y=5..26) ---
    c.polygon([(5, 5), (16, 5), (17, 13), (17, 26), (3, 26), (3, 13)], ink[0])
    # 3/4 Top window-frame thickness (y=5..6)
    c.hline(6, 15, 5, til[6])
    c.hline(5, 15, 6, til[4])
    # Window pillar frame & open window hole (y=7..13)
    for y in range(7, 14):
        x_left = 5 if y < 10 else 4
        c.px(x_left, y, til[5])
        c.px(x_left + 1, y, kur[1])
        c.px(15, y, til[3])
        c.px(14, y, kur[1])
        # Transparent / dark backing? Keep open glass interior mostly transparent + jagged glass shards & rebar!
        for gx in range(x_left + 2, 14):
            c.px(gx, y, None)
    # Re-outline inner window opening crisply
    c.hline(6, 14, 7, kur[0])
    c.hline(5, 15, 13, ink[0])
    c.vline(5, 8, 12, kur[0])
    c.vline(14, 8, 12, kur[0])
    # Jagged shattered window glass shards + welded steel firing-slot bar inside left window
    c.hline(6, 13, 10, stl[4])
    c.hline(6, 13, 11, ink[0])
    for gx, gy, gcol in [(6, 12, gls[5]), (7, 12, gls[6]), (8, 12, wht[6]), (12, 8, gls[5]), (13, 8, gls[4]), (13, 9, gls[6])]:
        c.px(gx, gy, gcol)

    # Broken side-view mirror stub on left A-pillar (x=2..4, y=11..13)
    c.rect(2, 11, 4, 13, ink[0])
    c.px(3, 12, kur[3])

    # Lower sheet-metal sedan door panel (x=4..16, y=14..25)
    c.hline(4, 16, 14, til[6])  # crisp 3/4 beltline top ledge!
    for y in range(15, 26):
        for x in range(4, 16):
            col = til[4] if y < 19 else (til[3] if y < 23 else til[2])
            if x == 4:
                col = til[5]
            c.px(x, y, col)
    # Black rubber side molding & recessed door handle
    c.hline(5, 15, 20, kur[1])
    c.hline(5, 15, 21, til[5])
    c.rect(11, 16, 14, 17, kur[0])
    c.hline(12, 13, 16, stl[5])
    # Claw/bullet scratch marks on blue paint
    c.line(6, 16, 9, 19, stl[6])
    c.line(7, 16, 10, 19, ink[0])

    # --- Right Overlapping Salvaged Ochre-Orange Korean Taxi Door (x=15..28, y=4..26) ---
    c.rect(15, 4, 28, 26, ink[0])
    c.px(27, 4, None)
    c.px(28, 4, None)
    c.px(28, 5, None)
    # 3/4 Top window-frame edge (y=5)
    c.hline(16, 26, 5, cha[7])
    c.hline(16, 27, 6, cha[5])
    # Window opening (x=17..25, y=7..12)
    c.rect(18, 7, 25, 12, None)
    c.vline(16, 6, 13, cha[6])
    c.vline(17, 7, 12, kur[0])
    c.vline(26, 7, 12, kur[0])
    c.vline(27, 6, 13, cha[4])
    c.hline(17, 26, 6, kur[0])
    c.hline(16, 27, 13, ink[0])
    # Welded expanded-steel mesh bars across right window + jagged glass corner
    for mx in (19, 22, 24):
        c.vline(mx, 7, 12, stl[4])
        c.vline(mx + 1, 7, 12, ink[0])
    c.hline(18, 25, 9, stl[5])
    c.px(18, 12, gls[5])
    c.px(19, 12, wht[6])

    # Lower taxi door sheet-metal body (x=16..27, y=14..25)
    c.hline(16, 27, 14, cha[7])  # 3/4 beltline top ledge!
    for y in range(15, 26):
        for x in range(16, 28):
            col = cha[6] if y < 18 else (cha[5] if y < 22 else cha[4])
            if x >= 26:
                col = cha[3]
            c.px(x, y, col)
    # Checkered / white taxi stripe remnant & pull handle
    for x in range(17, 27):
        c.px(x, 19, wht[5] if (x % 2 == 0) else kur[1])
    c.hline(17, 26, 20, kur[1])
    c.rect(22, 16, 25, 17, kur[0])
    c.hline(23, 24, 16, stl[5])

    # Heavy Welded Steel Gusset Plates Joining the Two Car Doors at x=14..17
    for wy in (14, 22):
        c.rect(14, wy, 17, wy + 3, ink[0])
        c.rect(15, wy + 1, 16, wy + 2, stl[4])
        c.px(15, wy + 1, aka[6])  # fresh weld heat spot

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-bar-sign — 32x32px (2x2, Class A)
# 스프레이로 쓴 '감염자 주의·생존자 있음' 판자 — Weathered plywood warning
# board scrawled with bold red survivor paint.
# ---------------------------------------------------------------------------
def make_bar_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    asp = R["asphalt"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    stl = R["steel"]
    con = R["concrete"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    wht = R["white"]
    kur = R["kuro"]

    # Ground contact shadow
    c.ellipse(15.5, 28.0, 12.5, 2.6, ink[0])
    c.rect(5, 26, 26, 29, ink[0])
    c.hline(7, 24, 28, asp[0])

    # Rear diagonal A-frame prop legs peeking behind outer edges (x=5..6, x=25..26, y=19..27)
    c.line(7, 19, 5, 27, ink[0])
    c.line(8, 19, 6, 27, dwd[2])
    c.line(24, 19, 26, 27, ink[0])
    c.line(23, 19, 25, 27, dwd[2])

    # Wooden skid feet + concrete rubble weights at base (y=24..29)
    for px_post in (8, 22):
        c.rect(px_post - 2, 25, px_post + 3, 29, ink[0])
        c.hline(px_post - 1, px_post + 2, 26, ced[5])
        c.hline(px_post - 1, px_post + 2, 27, wod[3])
        c.hline(px_post - 1, px_post + 2, 28, dwd[2])
    # Concrete chunk weight across center-right foot (x=13..19, y=24..28)
    c.rect(13, 24, 19, 28, ink[0])
    c.hline(14, 18, 25, con[5])
    c.rect(14, 26, 18, 27, con[3])

    # --- Two Vertical Timber Support Posts (x=8..10, x=21..23, y=2..27) ---
    for px_post in (8, 21):
        c.rect(px_post - 1, 2, px_post + 2, 27, ink[0])
        # 3/4 Top cut face of timber post protruding above board (y=3..4)
        c.hline(px_post, px_post + 1, 3, ced[6])
        c.hline(px_post, px_post + 1, 4, ced[4])
        for y in range(5, 27):
            c.px(px_post, y, ced[4])
            c.px(px_post + 1, y, wod[2])

    # --- Main Weathered Plywood Warning Board (x=4..27, y=5..23) ---
    c.rect(4, 5, 27, 23, ink[0])
    # Broken/notched upper-right corner for gritty salvaged feel
    c.px(27, 5, None)
    c.px(27, 6, None)
    c.px(26, 5, None)
    c.px(25, 5, ink[0])
    c.px(26, 6, ink[0])
    c.px(27, 7, ink[0])

    # 3/4 Top edge thickness of plywood board (y=6)
    c.hline(5, 24, 6, ced[6])
    c.px(25, 6, fwd[4])

    # Weathered plywood front face (x=5..26, y=7..22)
    for y in range(7, 23):
        for x in range(5, 27):
            if x == 26 and y <= 7:
                continue
            col = ced[4] if y < 14 else (ced[3] if y < 19 else fwd[2])
            if x in (5, 6) and y < 18:
                col = ced[5]
            elif (x + y * 3) % 11 == 0:
                col = fwd[3]
            elif y >= 21 and x % 3 != 0:
                col = wod[2]  # damp bottom edge rot
            c.px(x, y, col)

    # Nail heads fastening plywood to the two vertical posts
    for nx in (8, 22):
        c.px(nx, 8, stl[2])
        c.px(nx, 21, stl[2])

    # --- Bold Red & White Survivor Spray-Painted Korean Warning Sign ---
    # Left warning hazard triangle / exclamation mark (x=6..10, y=9..14)
    c.px(8, 9, red[3])
    c.hline(7, 9, 10, red[3])
    c.hline(6, 10, 11, red[2])
    c.hline(6, 10, 12, cha[7])
    c.hline(6, 10, 13, red[2])
    c.px(8, 11, kur[0])
    c.px(8, 13, kur[0])

    # Top row bold red spray-painted blocky Hangul strokes ('감염자 주의') (x=12..25, y=9..13)
    # Syllable blocks separated cleanly at 1px pixel scale
    c.hline(12, 14, 9, red[3])
    c.vline(14, 9, 11, red[2])
    c.rect(12, 12, 14, 13, mapl[3])  # '감'
    c.rect(16, 9, 17, 11, red[3])
    c.vline(18, 9, 13, red[2])
    c.hline(16, 18, 13, mapl[3])     # '염'
    c.hline(20, 22, 9, red[3])
    c.px(21, 10, red[3])
    c.px(20, 11, red[2])
    c.px(22, 11, red[2])
    c.vline(24, 9, 12, red[3])       # '주의!'
    c.px(24, 14, red[2])             # red spray drip!
    c.px(14, 14, red[2])

    # Lower banner: white spray-painted backing strip + bold '생존자 →' arrow (x=11..25, y=16..20)
    c.rect(11, 16, 25, 20, wht[4])
    c.hline(11, 24, 16, wht[5])
    # Dark charcoal/red scrawled strokes + right-pointing safe-zone arrow
    c.vline(12, 17, 19, kur[1])
    c.px(13, 18, kur[1])
    c.vline(14, 17, 19, kur[1])
    c.hline(16, 18, 17, kur[1])
    c.px(17, 18, kur[1])
    c.hline(16, 18, 19, kur[1])
    # Bold red directional arrow '→' (x=20..24, y=17..19)
    c.hline(20, 24, 18, red[3])
    c.px(23, 17, red[3])
    c.px(23, 19, red[3])

    # Taped fluttering paper survivor note on lower-left corner (x=5..9, y=16..21)
    c.rect(5, 16, 9, 21, wht[5])
    c.hline(6, 8, 16, cha[6])  # masking tape strip
    c.hline(6, 8, 18, red[3])
    c.hline(6, 7, 20, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-bar-trap — 48x32px (3x2, C, decal)
# 바닥 못 판자·깨진 유리 지연 함정(바닥) — Walkable scattered jagged scrap
# metal and nail-studded plank hazard patch.
# ---------------------------------------------------------------------------
def draw_flat_plank(
    c: Canvas,
    pts: list[tuple[float, float]],
    nails: list[tuple[int, int]],
    blood_pts: list[tuple[int, int]],
) -> None:
    """Draw a flat walkable ground plank with 1px contact edge & glinting upward nails."""
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    stl = R["steel"]
    wht = R["white"]
    red = R["red"]
    brk = R["brick"]

    # 1px ground-hugging contact thickness (shifted +1px in y)
    shadow_pts = [(x, y + 1.0) for x, y in pts]
    c.polygon(shadow_pts, ink[0])
    # Expand outline 1px horizontally for crisp decal separation
    c.polygon([(x - 0.8, y) for x, y in pts], ink[0])
    c.polygon([(x + 0.8, y) for x, y in pts], ink[0])
    c.polygon([(x, y - 0.8) for x, y in pts], ink[0])

    # Flat top face of wooden plank
    c.polygon(pts, ced[3])
    # Wood grain texture & lit upper edge inside plank
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if tuple(c.buf[y, x]) == ced[3]:
                if tuple(c.buf[y - 1, x]) == ink[0]:
                    c.px(x, y, ced[5])
                elif tuple(c.buf[y + 1, x]) == ink[0]:
                    c.px(x, y, wod[2])
                elif (x + y * 2) % 5 == 0:
                    c.px(x, y, fwd[3])
                elif (x * 3 + y) % 9 == 0:
                    c.px(x, y, dwd[3])

    for bx, by in blood_pts:
        c.px(bx, by, red[1])
        c.px(bx + 1, by, brk[1])

    # Upward-pointing sharpened nails (3px tall spike with bright steel tip)
    for nx, ny in nails:
        c.px(nx, ny, dwd[0])          # dark puncture base in wood
        c.px(nx + 1, ny, ink[0])      # tiny cast shadow on plank
        c.px(nx, ny - 1, stl[4])      # nail shaft
        c.px(nx, ny - 2, wht[6])      # razor-sharp glinting nail point
        c.px(nx - 1, ny - 1, ink[0])  # crisp side contrast


def make_bar_trap() -> Canvas:
    c = Canvas(3, 2)  # 48x32, Class C walkable flat floor decal
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    brk = R["brick"]

    # --- 1. Jagged Torn Corrugated Scrap-Metal Caltrop Plate (upper-right, x=26..43, y=4..14) ---
    metal_pts = [(27, 6), (36, 4), (43, 8), (40, 13), (30, 14), (26, 10)]
    c.polygon([(x, y + 1) for x, y in metal_pts], ink[0])
    c.polygon([(x - 1, y) for x, y in metal_pts], ink[0])
    c.polygon([(x + 1, y) for x, y in metal_pts], ink[0])
    c.polygon([(x, y - 1) for x, y in metal_pts], ink[0])
    c.polygon(metal_pts, ibu[2])
    # Corrugated diagonal ridges & rust on flat metal scrap
    for y in range(5, 14):
        for x in range(27, 43):
            if tuple(c.buf[y, x]) == ibu[2]:
                rib = (x + y) % 3
                if rib == 0:
                    c.px(x, y, ibu[5])
                elif rib == 1:
                    c.px(x, y, ibu[3])
                if (x * 2 + y) % 7 == 0:
                    c.px(x, y, aka[3])
    # Bent-up sharp triangular metal caltrop teeth catching top-left light
    for tx, ty in [(30, 8), (35, 7), (38, 10), (33, 11)]:
        c.px(tx, ty, ink[0])
        c.px(tx, ty - 1, stl[5])
        c.px(tx - 1, ty - 1, wht[6])

    # --- 2. Three Criss-Crossed Nail-Studded Wooden Planks ---
    # Plank A (upper-left angled down-right, x=4..25, y=5..13)
    draw_flat_plank(
        c,
        [(4, 7), (23, 5), (25, 10), (6, 12)],
        nails=[(7, 9), (11, 9), (15, 8), (19, 8), (22, 7)],
        blood_pts=[(12, 9), (19, 9)],
    )

    # Plank B (lower-right angled up-right, x=20..44, y=16..26)
    draw_flat_plank(
        c,
        [(20, 21), (42, 16), (44, 21), (22, 26)],
        nails=[(24, 22), (28, 21), (32, 20), (36, 19), (40, 18)],
        blood_pts=[(29, 21), (36, 20)],
    )

    # Plank C (lower-left shorter splintered plank, x=5..19, y=19..28)
    draw_flat_plank(
        c,
        [(5, 20), (18, 22), (17, 27), (4, 25)],
        nails=[(7, 23), (11, 23), (15, 24)],
        blood_pts=[(11, 24)],
    )

    # --- 3. Broken Green Korean Soju Bottle Neck & Jagged Glass Shards ---
    # Broken green soju bottle neck at center-left (x=14..21, y=14..18)
    c.rect(14, 14, 20, 18, ink[0])
    c.px(14, 15, stl[5])          # aluminum screw cap
    c.px(14, 16, stl[3])
    c.hline(15, 17, 15, grn[4])   # lit green glass neck
    c.hline(15, 18, 16, fol[3])
    c.px(16, 15, wht[6])          # specular glint
    c.px(19, 15, grn[5])          # jagged broken crown point 1
    c.px(18, 17, fol[5])          # jagged broken crown point 2
    c.px(20, 16, None)            # hollow broken mouth notch

    # Scattered green soju glass shards around center
    green_shards = [(22, 14), (24, 16), (11, 16), (19, 27)]
    for sx, sy in green_shards:
        c.rect(sx, sy, sx + 2, sy + 2, ink[0])
        c.px(sx + 1, sy + 1, grn[4])
        c.px(sx, sy, fol[5])

    # Scattered clear/cyan window glass shards & handmade 4-point iron caltrops
    glass_shards = [
        (4, 14, 3),
        (9, 15, 2),
        (27, 15, 3),
        (36, 25, 3),
        (42, 13, 2),
        (24, 27, 2),
    ]
    for gx, gy, sz in glass_shards:
        c.rect(gx, gy, gx + sz, gy + 2, gls[0])
        c.hline(gx + 1, gx + sz - 1, gy + 1, gls[5])
        c.px(gx + 1, gy, cwh[5])
        if sz == 3:
            c.px(gx + 2, gy + 1, wht[6])

    # Two small welded rebar caltrops on floor (x=31, y=26 and x=16, y=11)
    for cx, cy in [(31, 26), (42, 25)]:
        c.px(cx, cy, stl[3])
        c.px(cx - 1, cy + 1, ink[0])
        c.px(cx + 1, cy + 1, stl[2])
        c.px(cx, cy - 1, wht[6])
        c.px(cx + 1, cy, ink[0])

    # Subtle dried blood/rust drops flat on pavement spaces near spikes
    c.px(26, 18, brk[1])
    c.px(27, 19, red[0])
    c.px(14, 11, cha[2])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-bar-junk", 4, 2, "Class A", make_bar_junk),
    ("oz-w03-bar-wire", 3, 2, "Class A", make_bar_wire),
    ("oz-w03-bar-spik", 3, 2, "Class A", make_bar_spik),
    ("oz-w03-bar-gate", 4, 3, "Class A", make_bar_gate),
    ("oz-w03-bar-twr", 3, 3, "Class A", make_bar_twr),
    ("oz-w03-bar-can", 3, 1, "Class A", make_bar_can),
    ("oz-w03-bar-drum", 3, 2, "Class A", make_bar_drum),
    ("oz-w03-bar-shld", 2, 2, "Class A", make_bar_shld),
    ("oz-w03-bar-sign", 2, 2, "Class A", make_bar_sign),
    ("oz-w03-bar-trap", 3, 2, "Class C (decal)", make_bar_trap),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b01 Survivor Barricades & Traps (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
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
