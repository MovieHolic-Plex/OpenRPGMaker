#!/usr/bin/env python3
"""Agent 8 — Murim / Wuxia Inn & Dojo 3/4 Sprites (object-gen-v2 Carbon Medium 1-Pass).

Generates 6 1x sprites into tiledata/murim-ogv2/pieces/ strictly locked to
harness/object-gen-v2/palettes/fable-city.json with binary alpha {0, 255} and 0 pure black.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/murim-ogv2/pieces"

sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hex_list
        ]
    return ramps


RAMPS = load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    idx = max(0, min(len(arr) - 1, idx))
    return arr[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float) -> None:
        self.ellipse_fill(cx, cy, rx, ry, C("pavement", 1))
        self.ellipse_fill(cx, cy, max(1.0, rx - 1.2), max(1.0, ry - 0.8), C("asphalt", 0))

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out)
        return out


# ==============================================================================
# 1. mr-ogv2-inn-round-table.png (48x48, floor)
# Wuxia Inn Lacquered Octagonal Banquet Table & 4 Carved Drum Stools
# ==============================================================================
def make_inn_round_table() -> Path:
    cv = Canvas(48, 48)

    def draw_drum_stool(cx: int, cy: int, back: bool = False) -> None:
        """Carved Chinese barrel/drum stool (坐墩) in 3/4 perspective."""
        cv.shadow_ellipse(cx + 0.8, cy + 5.2, 5.2, 2.4)
        # Barrel body: y from cy-2 to cy+4, bulging in middle
        widths = [4, 5, 5, 5, 5, 4, 3]
        for i, hw in enumerate(widths):
            y = cy - 2 + i
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if abs(dx) == hw or i == len(widths) - 1:
                    col = C("wood", 0) if dx >= 0 else C("wood", 1)
                else:
                    # Cylindrical shading from top-left
                    t = (dx + hw) / max(1, 2 * hw)
                    if t < 0.28:
                        shade = 5 if not back else 4
                    elif t < 0.58:
                        shade = 4 if not back else 3
                    elif t < 0.82:
                        shade = 3 if not back else 2
                    else:
                        shade = 2 if not back else 1
                    col = C("wood", shade)
                cv.set(x, y, col)
            # Carved side cut-out windows on front stools
            if not back and i in (2, 3):
                cv.set(cx - 2, y, C("darkwood", 0))
                cv.set(cx + 1, y, C("darkwood", 0))
                cv.set(cx, y, C("wood", 4))
            # Brass nailhead studs row
            if i == 1:
                for sx in (-3, -1, 1, 3):
                    cv.set(cx + sx, y, C("yellow", 4 if sx <= 0 else 3))

        # Top circular seat plane
        for dy in range(-3, 2):
            hw = 4 if abs(dy) <= 1 else 3
            for dx in range(-hw, hw + 1):
                x, y = cx + dx, cy - 2 + dy
                if abs(dx) == hw or dy == -3 or dy == 1:
                    cv.set(x, y, C("darkwood", 1 if dy < 0 else 2))
                else:
                    # Red silk brocade cushion or polished burl wood inlay
                    light = (-dx - dy)
                    if light >= 2:
                        cv.set(x, y, C("maple", 5 if not back else 4))
                    elif light >= 0:
                        cv.set(x, y, C("maple", 4 if not back else 3))
                    else:
                        cv.set(x, y, C("maple", 3 if not back else 2))

    # Draw two rear stools first (partially tucked behind octagonal table)
    draw_drum_stool(9, 13, back=True)
    draw_drum_stool(38, 13, back=True)

    # Central table floor shadow
    cv.shadow_ellipse(24.5, 34.5, 13.5, 5.5)

    # Carved pedestal & 4 curved cabriole legs + cross stretchers under table
    # Rear/side legs
    for lx, dir_x in ((15, -1), (32, 1)):
        for dy in range(0, 8):
            x = lx + (dir_x if dy > 4 else 0)
            y = 26 + dy
            cv.set(x - 1, y, C("darkwood", 3 if dir_x < 0 else 2))
            cv.set(x, y, C("darkwood", 2 if dir_x < 0 else 1))
            cv.set(x + 1, y, C("darkwood", 0))
    # Horizontal carved stretcher ring
    cv.hline(15, 32, 31, C("darkwood", 2))
    cv.hline(16, 31, 32, C("darkwood", 0))
    # Central turned pillar
    for y in range(25, 34):
        cv.set(22, y, C("darkwood", 1))
        cv.set(23, y, C("darkwood", 4))
        cv.set(24, y, C("darkwood", 3))
        cv.set(25, y, C("darkwood", 1))
        cv.set(26, y, C("darkwood", 0))
    # Front-left & front-right carved tiger-claw legs
    for lx, is_left in ((18, True), (29, False)):
        for dy in range(0, 9):
            y = 27 + dy
            cv.set(lx - 1, y, C("darkwood", 4 if is_left else 2))
            cv.set(lx, y, C("darkwood", 3 if is_left else 1))
            cv.set(lx + 1, y, C("darkwood", 0))
        # Brass foot cap
        cv.set(lx - 1, 35, C("yellow", 3))
        cv.set(lx, 35, C("yellow", 2))

    # Octagonal scalloped apron (y=21..28) beneath tabletop
    def oct_half_width(dy_from_center: float, rx: float, ry: float) -> int:
        ay = abs(dy_from_center) / ry
        if ay > 1.0:
            return -1
        # Octagonal metric: max(|nx|, |ny|, (|nx|+|ny|)*0.74) <= 1
        w1 = rx * (1.0 - max(0.0, ay - 0.42) * 0.95)
        w2 = rx * math.sqrt(max(0.0, 1.0 - ay * ay * 0.85))
        return int(round(0.65 * w1 + 0.35 * w2))

    cx, cy = 23.5, 19.0
    rx, ry = 15.5, 10.0

    # Apron skirt hanging 4px below front rim
    for y in range(20, 31):
        hw = oct_half_width(y - 3.5 - cy, rx - 1.0, ry)
        if hw < 2:
            continue
        for x in range(int(cx - hw), int(cx + hw) + 1):
            dx = x - cx
            if abs(dx) >= hw - 0.6 or y >= 29:
                cv.set(x, y, C("darkwood", 0))
            else:
                # Recessed crimson lacquer & brass fretwork on apron
                if (x + y) % 5 == 0 and 24 <= y <= 27:
                    cv.set(x, y, C("yellow", 3 if dx < 0 else 2))
                elif 24 <= y <= 27 and abs(dx) < hw - 2:
                    cv.set(x, y, C("maple", 2 if dx < 0 else 1))
                else:
                    cv.set(x, y, C("darkwood", 3 if dx < -3 else (2 if dx < 5 else 1)))

    # Main 3/4 Octagonal Lacquered Tabletop
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        hw = oct_half_width(y - cy, rx, ry)
        if hw < 0:
            continue
        hw_in = oct_half_width(y - cy, rx - 2.2, ry - 1.6)
        hw_gold = oct_half_width(y - cy, rx - 3.2, ry - 2.3)
        for x in range(int(cx - hw), int(cx + hw) + 1):
            dx = x - cx
            dy = y - cy
            # Outer contour
            hw_prev = oct_half_width(y - 1 - cy, rx, ry)
            hw_next = oct_half_width(y + 1 - cy, rx, ry)
            is_outer = (
                abs(dx) >= hw - 0.5
                or hw_prev < abs(dx)
                or hw_next < abs(dx)
            )
            if is_outer:
                cv.set(x, y, C("darkwood", 1 if (dx + dy < -4) else 0))
            elif hw_in < 0 or abs(dx) > hw_in:
                # Carved darkwood / rosewood bevelled rim
                light = (-dx * 0.7 - dy * 1.1)
                if light > 6:
                    cv.set(x, y, C("wood", 5))
                elif light > 1:
                    cv.set(x, y, C("darkwood", 5))
                elif light > -5:
                    cv.set(x, y, C("darkwood", 4))
                else:
                    cv.set(x, y, C("darkwood", 2))
            elif hw_gold < 0 or abs(dx) > hw_gold:
                # Fine inlaid gold/wood pinstripe border
                cv.set(x, y, C("yellow", 3 if (dx + dy < 0) else 1))
            else:
                # Glossy crimson lacquer field (maple[1..5])
                light = (-dx * 0.65 - dy * 1.15)
                if light > 7:
                    col = C("maple", 5)
                elif light > 2:
                    col = C("maple", 4)
                elif light > -4:
                    col = C("maple", 3)
                elif light > -9:
                    col = C("maple", 2)
                else:
                    col = C("maple", 1)
                cv.set(x, y, col)

    # Brass corner clasps on the 8 octagonal vertices
    for bx, by in ((16, 10), (31, 10), (9, 15), (38, 15), (9, 23), (38, 23), (16, 28), (31, 28)):
        cv.set(bx, by, C("yellow", 4 if bx + by < 45 else 3))

    # --- Banquet Feast Props on Tabletop ---
    # A) Bamboo Dim-Sum Steamer (증기 대나무 찜통) at (17, 16)
    scx, scy = 17, 16
    cv.ellipse_fill(scx + 0.6, scy + 1.8, 4.6, 3.0, C("maple", 1))
    # Steamer wall
    for y in range(scy - 1, scy + 4):
        for x in range(scx - 4, scx + 5):
            if (x - scx) ** 2 / 18.0 + (y - scy - 1) ** 2 / 7.0 <= 1.0:
                dx = x - scx
                if abs(dx) >= 4 or y == scy + 3:
                    cv.set(x, y, C("straw", 0))
                elif y == scy + 1:
                    cv.set(x, y, C("wood", 3 if dx < 0 else 2))  # woven band
                else:
                    cv.set(x, y, C("straw", 4 if dx < -1 else (3 if dx < 2 else 2)))
    # Steamer open top rim + 3 white baozi buns inside
    for y in range(scy - 3, scy + 2):
        for x in range(scx - 4, scx + 5):
            d = (x - scx) ** 2 / 16.0 + (y - (scy - 1)) ** 2 / 6.0
            if d <= 1.0:
                if d > 0.62:
                    cv.set(x, y, C("straw", 5 if (x + y < scx + scy) else 3))
                else:
                    cv.set(x, y, C("straw", 1))
    # 3 plump steamed buns (만두/찐빵)
    for bx, by in ((scx - 2, scy - 2), (scx + 1, scy - 2), (scx, scy)):
        cv.set(bx, by, C("white", 6))
        cv.set(bx + 1, by, C("coolwhite", 4))
        cv.set(bx, by + 1, C("coolwhite", 3))

    # B) Braised Meat Platter (동파육/홍소육 청자 접시) at (23, 23)
    pcx, pcy = 23, 23
    cv.ellipse_fill(pcx + 0.5, pcy + 1.2, 5.2, 3.2, C("maple", 1))
    for y in range(pcy - 3, pcy + 4):
        for x in range(pcx - 5, pcx + 6):
            d = (x - pcx) ** 2 / 24.0 + (y - pcy) ** 2 / 8.5
            if d <= 1.0:
                if d > 0.72:
                    cv.set(x, y, C("coolwhite", 5 if (x - pcx + y - pcy < 0) else 2))
                elif d > 0.52:
                    cv.set(x, y, C("blue", 3))
                else:
                    cv.set(x, y, C("coolwhite", 4))
    # Glossy braised pork cubes + green scallion flecks
    meat_pts = [
        (pcx - 2, pcy - 1, C("cha", 4)), (pcx - 1, pcy - 1, C("orange", 4)),
        (pcx, pcy - 1, C("red", 3)), (pcx + 1, pcy - 1, C("cha", 3)),
        (pcx - 2, pcy, C("cha", 2)), (pcx - 1, pcy, C("red", 4)),
        (pcx, pcy, C("orange", 5)), (pcx + 1, pcy, C("cha", 2)),
        (pcx + 2, pcy, C("cha", 1)), (pcx, pcy - 2, C("foliage", 5)),
        (pcx - 1, pcy + 1, C("foliage", 4)),
    ]
    for mx, my, mc in meat_pts:
        cv.set(mx, my, mc)

    # C) Blue-and-White Porcelain Wine Flagon (청화백자 주전자) at (30, 16)
    wcx, wcy = 30, 16
    cv.ellipse_fill(wcx + 0.6, wcy + 2.5, 3.5, 2.0, C("maple", 1))
    # Bulbous porcelain belly
    for y in range(wcy - 2, wcy + 3):
        hw = 3 if y in (wcy, wcy + 1) else 2
        for dx in range(-hw, hw + 1):
            x = wcx + dx
            if abs(dx) == hw or y == wcy + 2:
                cv.set(x, y, C("coolwhite", 1 if dx >= 0 else 2))
            elif y == wcy and abs(dx) <= 1:
                # Blue cobalt floral motif
                cv.set(x, y, C("blue", 3 if dx <= 0 else 2))
            else:
                cv.set(x, y, C("white", 6) if (dx == -1 and y == wcy - 1) else C("coolwhite", 5 if dx <= 0 else 3))
    # Narrow neck + flared lip + red cloth stopper
    cv.set(wcx - 1, wcy - 3, C("coolwhite", 5))
    cv.set(wcx, wcy - 3, C("blue", 3))
    cv.set(wcx + 1, wcy - 3, C("coolwhite", 2))
    cv.set(wcx, wcy - 4, C("red", 4))
    cv.set(wcx - 1, wcy - 4, C("red", 3))
    # Spout (left) & handle (right)
    cv.set(wcx - 3, wcy - 1, C("coolwhite", 4))
    cv.set(wcx - 4, wcy - 2, C("coolwhite", 5))
    cv.set(wcx + 3, wcy - 2, C("coolwhite", 3))
    cv.set(wcx + 3, wcy - 1, C("coolwhite", 2))

    # D) 4 Porcelain Wine Cups + Chopstick pairs around the rim
    for ux, uy in ((14, 21), (20, 12), (28, 12), (33, 21)):
        cv.set(ux, uy, C("coolwhite", 5))
        cv.set(ux + 1, uy, C("blue", 4))
        cv.set(ux, uy + 1, C("coolwhite", 2))
        cv.set(ux + 1, uy + 1, C("blue", 2))
    # Chopstick pairs (cream[5])
    cv.hline(16, 19, 25, C("cream", 5))
    cv.hline(28, 31, 25, C("cream", 5))

    # Draw two front carved drum stools overlapping front edge of banquet scene
    draw_drum_stool(9, 37, back=False)
    draw_drum_stool(38, 37, back=False)

    return cv.save("mr-ogv2-inn-round-table.png")


# ==============================================================================
# 2. mr-ogv2-inn-wine-jars.png (48x32, wall)
# Sealed Ceramic Shaoxing Wine Jars & Tiered Dark-Timber / Bamboo Rack
# ==============================================================================
def make_inn_wine_jars() -> Path:
    cv = Canvas(48, 32)

    def draw_wine_jar(
        cx: int,
        by: int,
        rx: int,
        h: int,
        has_talisman: bool = True,
        shaded: bool = False,
    ) -> None:
        """Bulbous brown-glazed Shaoxing wine jar with crimson cloth cover & '酒' seal."""
        s_off = -1 if shaded else 0
        top_y = by - h + 1
        neck_y = top_y + max(2, h // 5)
        # Jar body (from neck_y to by)
        body_h = max(3, by - neck_y)
        for i in range(body_h + 1):
            y = neck_y + i
            t_v = i / max(1, body_h)
            # Amphora/jar profile: wide shoulder at t_v ~ 0.38, tapered base
            profile = math.sin(min(1.0, t_v * 0.88 + 0.12) * math.pi * 0.82)
            hw = max(2, int(round(rx * (0.58 + 0.44 * profile))))
            if i == body_h:
                hw = max(2, rx - 2)
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if abs(dx) == hw or i == body_h:
                    col = C("cha", 0 if dx >= 0 else 1)
                else:
                    nx = dx / max(1.0, hw)
                    ny = (t_v - 0.32)
                    # Specular highlight on upper-left glazed shoulder
                    dist_spec = (nx + 0.42) ** 2 + (ny + 0.08) ** 2
                    if dist_spec < 0.08 and not shaded:
                        col = C("cha", 7)
                    elif dist_spec < 0.22:
                        col = C("cha", 6 + s_off)
                    elif nx < -0.25 and t_v < 0.72:
                        col = C("cha", 5 + s_off)
                    elif nx < 0.22 and t_v < 0.82:
                        col = C("cha", 4 + s_off)
                    elif nx < 0.62:
                        col = C("cha", 3 + s_off)
                    else:
                        col = C("cha", 2 + s_off)
                cv.set(x, y, col)

        # Pleated crimson cloth cover over mouth & neck + hemp rope tie
        cloth_hw = max(2, rx - 1)
        # Top cloth crown
        for dy in range(0, (neck_y - top_y) + 2):
            y = top_y + dy
            w = cloth_hw - (1 if dy == 0 else 0)
            if dy == (neck_y - top_y) + 1:
                w = cloth_hw + 1  # flared ruffled skirt edge!
            for dx in range(-w, w + 1):
                x = cx + dx
                if dy == (neck_y - top_y):
                    # Hemp twine tie around neck
                    cv.set(x, y, C("straw", 4 if dx <= 0 else 2))
                elif dy == (neck_y - top_y) + 1:
                    # Zigzag pleated cloth lotus ruffle
                    if (dx + cx) % 2 == 0:
                        cv.set(x, y, C("red", 4 if dx <= 0 else 2))
                    else:
                        cv.set(x, y, C("maple", 2 if dx <= 0 else 0))
                else:
                    if abs(dx) == w and dy > 0:
                        cv.set(x, y, C("maple", 1 if dx < 0 else 0))
                    elif dx < 0 and dy <= 1:
                        cv.set(x, y, C("red", 5 if not shaded else 4))
                    elif dx <= 1:
                        cv.set(x, y, C("red", 4 if not shaded else 3))
                    else:
                        cv.set(x, y, C("red", 2))

        # Red diamond paper talisman ('酒' seal) on belly
        if has_talisman and rx >= 4:
            ty = neck_y + max(2, body_h // 2)
            r_d = 2 if rx < 6 else 3
            for ddy in range(-r_d, r_d + 1):
                rem = r_d - abs(ddy)
                for ddx in range(-rem, rem + 1):
                    px_x, px_y = cx + ddx, ty + ddy
                    if abs(ddx) + abs(ddy) == r_d:
                        cv.set(px_x, px_y, C("red", 3 if ddx + ddy <= 0 else 2))
                    else:
                        cv.set(px_x, px_y, C("red", 4))
            # '酒' calligraphy strokes in cream[5] / ink[0]
            cv.set(cx, ty - 1, C("cream", 5))
            cv.set(cx - 1, ty, C("cream", 5))
            cv.set(cx, ty, C("ink", 0))
            cv.set(cx + 1, ty, C("cream", 5))
            cv.set(cx, ty + 1, C("cream", 5))
            if r_d >= 3:
                cv.set(cx - 1, ty - 1, C("yellow", 4))
                cv.set(cx + 1, ty + 1, C("ink", 1))

    # Ground shadows under rack & foreground floor jars
    cv.rect(3, 28, 33, 29, C("pavement", 1))
    cv.rect(4, 28, 32, 28, C("asphalt", 0))
    cv.shadow_ellipse(39.0, 29.2, 6.8, 2.2)
    cv.shadow_ellipse(30.5, 29.8, 4.8, 1.8)

    # --- Tiered Dark-Timber & Bamboo Wine Rack (x=2..33, y=4..29) ---
    # Rear vertical posts (x=5, x=30)
    for px_x in (5, 18, 30):
        for y in range(5, 28):
            cv.set(px_x, y, C("darkwood", 3))
            cv.set(px_x + 1, y, C("darkwood", 1))
    # Dark wall/shadow backing between shelves so jars pop
    for y in range(13, 25):
        for x in range(5, 31):
            if (x + y) % 3 == 0:
                cv.set(x, y, C("darkwood", 0))
            else:
                cv.set(x, y, C("darkwood", 1))

    # Lower shelf 3/4 surface (y=24..26) with bamboo slats
    cv.hline(3, 32, 24, C("straw", 3))
    for x in range(4, 32, 2):
        cv.set(x, 24, C("straw", 4))
    cv.hline(2, 33, 25, C("darkwood", 4))
    cv.hline(2, 33, 26, C("darkwood", 2))
    cv.hline(2, 33, 27, C("darkwood", 0))

    # Lower-shelf jars (nested inside rack, y bottom=24)
    draw_wine_jar(10, 24, rx=4, h=10, has_talisman=True, shaded=True)
    draw_wine_jar(21, 24, rx=4, h=10, has_talisman=True, shaded=True)

    # Upper shelf 3/4 surface (y=11..14) with protruding mortise tenon ends!
    # Tenon pegs jutting left & right (non-boxy carpentry detail)
    cv.rect(1, 12, 2, 13, C("darkwood", 3))
    cv.set(1, 13, C("darkwood", 0))
    cv.rect(33, 12, 34, 13, C("darkwood", 2))
    cv.set(34, 13, C("darkwood", 0))
    # Top plane of upper shelf (bamboo slats)
    cv.hline(3, 32, 10, C("darkwood", 2))
    for x in range(3, 33):
        cv.set(x, 11, C("straw", 5 if x % 2 == 0 else 3))
    cv.hline(2, 33, 12, C("wood", 5))
    cv.hline(2, 33, 13, C("darkwood", 3))
    cv.hline(2, 33, 14, C("darkwood", 0))

    # Front vertical posts of rack (x=3..4 and x=31..32, with carved top finials)
    for fx in (3, 31):
        cv.set(fx, 4, C("wood", 5))
        cv.set(fx + 1, 4, C("darkwood", 3))
        for y in range(5, 29):
            cv.set(fx, y, C("wood", 4 if fx < 20 else 3))
            cv.set(fx + 1, y, C("darkwood", 2 if fx < 20 else 1))
            cv.set(fx + 2 if fx > 20 else fx - 1, y, C("darkwood", 0) if y in (12, 13, 25, 26) else cv.get(fx + 2 if fx > 20 else fx - 1, y))
        # Foot block
        cv.set(fx, 29, C("darkwood", 1))
        cv.set(fx + 1, 29, C("darkwood", 0))

    # 3 Sealed Jars sitting atop the upper shelf (rising to y=1..2!)
    draw_wine_jar(8, 11, rx=4, h=10, has_talisman=True, shaded=False)
    draw_wine_jar(18, 11, rx=4, h=11, has_talisman=True, shaded=False)
    draw_wine_jar(27, 11, rx=4, h=10, has_talisman=True, shaded=False)

    # Woven bamboo wine ladle hanging on left rack post (x=1..3, y=15..22)
    cv.vline(2, 14, 19, C("straw", 4))
    cv.rect(1, 20, 3, 22, C("straw", 3))
    cv.set(1, 20, C("straw", 5))
    cv.set(3, 22, C("straw", 0))

    # --- Foreground Floor Grouping of Bulbous Shaoxing Wine Vats (right side) ---
    # Braided straw ring pad (짚단 받침) under grand master wine vat
    for dx in range(-6, 7):
        cv.set(39 + dx, 28, C("straw", 4 if dx < 0 else 2))
        cv.set(39 + dx, 29, C("straw", 2 if abs(dx) < 5 else 0))

    # Grand master Shaoxing vat (x=33..45, y=10..28)
    draw_wine_jar(39, 28, rx=6, h=18, has_talisman=True, shaded=False)

    # Smaller foreground ceramic jug nestled in front-left of the grand vat (cx=30, by=29)
    draw_wine_jar(30, 29, rx=4, h=11, has_talisman=True, shaded=False)

    return cv.save("mr-ogv2-inn-wine-jars.png")


# ==============================================================================
# 3. mr-ogv2-inn-abacus-counter.png (48x32, floor)
# Innkeeper's Carved Zelkova Wood Counter (Abacus, Blue Ledger, Brush Pot, Scale)
# ==============================================================================
def make_inn_abacus_counter() -> Path:
    cv = Canvas(48, 32)

    # Soft floor contact shadow with open kick-space silhouette under curved feet
    cv.rect(4, 28, 44, 30, C("pavement", 1))
    cv.rect(5, 28, 43, 29, C("asphalt", 0))

    # --- Counter Front Body & Carved Lattice Bays (x=4..43, y=15..28) ---
    # Outer darkwood structural stiles & rails
    cv.rect(4, 15, 43, 27, C("darkwood", 1))
    cv.hline(4, 43, 15, C("darkwood", 0))  # shadow under overhanging countertop
    cv.hline(4, 43, 16, C("darkwood", 3))
    cv.hline(4, 43, 26, C("darkwood", 3))
    cv.hline(4, 43, 27, C("darkwood", 0))

    # Four vertical stiles at x=4..5, 16..17, 30..31, 42..43 + carved bracket feet at y=28..29
    for sx in (4, 16, 30, 42):
        for y in range(15, 28):
            cv.set(sx, y, C("darkwood", 0 if sx == 4 else 4))
            cv.set(sx + 1, y, C("darkwood", 3 if sx < 35 else 0))
        # Carved bracket feet extending down to y=29 (non-boxy bottom silhouette!)
        cv.rect(sx, 28, sx + 2 if sx == 4 else sx + 1, 29, C("darkwood", 2))
        cv.set(sx + (2 if sx == 4 else 1), 29, C("darkwood", 0))
        cv.set(sx, 29, C("darkwood", 0))
        # Brass foot shoes on outer corners
        if sx in (4, 42):
            cv.set(sx + (1 if sx == 4 else 0), 28, C("yellow", 4 if sx == 4 else 3))

    # Scalloped apron brackets adjacent to feet
    for bx in (6, 15, 18, 29, 32, 41):
        cv.set(bx, 28, C("darkwood", 1))

    # Three recessed carved zelkova wood lattice bays: (6..15), (18..29), (32..41), y=17..25
    bays = [(6, 15), (18, 29), (32, 41)]
    for b0, b1 in bays:
        cv.rect(b0, 17, b1, 25, C("darkwood", 0))
        # Inner warm zelkova wood molding
        cv.hline(b0, b1, 17, C("wood", 2))
        cv.hline(b0, b1, 25, C("wood", 4))
        cv.vline(b0, 17, 25, C("wood", 2))
        cv.vline(b1, 17, 25, C("wood", 4))
        # Auspicious geometric lattice ('亞' / diamond fretwork)
        mcx = (b0 + b1) // 2
        mcy = 21
        for y in range(18, 25):
            for x in range(b0 + 1, b1):
                if (x - b0) % 2 == 0 and (y - 17) % 2 == 0:
                    cv.set(x, y, C("wood", 4 if x < mcx else 3))
                elif (x + y) % 2 == 0:
                    cv.set(x, y, C("cedar", 3 if y < mcy else 2))
        # Central carved brass/wood medallion in middle bay
        if b0 == 18:
            cv.rect(mcx - 1, mcy - 1, mcx + 1, mcy + 1, C("yellow", 3))
            cv.set(mcx - 1, mcy - 1, C("yellow", 5))
            cv.set(mcx + 1, mcy + 1, C("yellow", 1))

    # Brass corner fittings on front stiles
    for bx, by in ((5, 16), (42, 16), (5, 26), (42, 26), (17, 16), (30, 16)):
        cv.set(bx, by, C("yellow", 4 if bx < 25 else 3))

    # --- Overhanging 3/4 Zelkova Countertop (x=2..45, y=6..15) ---
    # Slight perspective taper: back x=4..43 at y=6, front x=2..45 at y=13..14
    for y in range(6, 14):
        inset = (13 - y) // 4
        x0, x1 = 2 + inset, 45 - inset
        for x in range(x0, x1 + 1):
            if y == 6 or x == x0 or x == x1:
                cv.set(x, y, C("darkwood", 1 if (y == 6 or x == x0) else 0))
            elif y == 7 or y == 13 or x == x0 + 1 or x == x1 - 1:
                # Mitred darkwood frame around zelkova planks
                cv.set(x, y, C("darkwood", 4 if (y == 7 or x == x0 + 1) else 3))
            else:
                # Warm polished zelkova wood planks with subtle grain
                light = (45 - x) * 0.12 + (13 - y) * 0.45
                if (x + y * 3) % 11 == 0:
                    cv.set(x, y, C("wood", 3))
                elif light > 6.2:
                    cv.set(x, y, C("cedar", 5))
                elif light > 4.4:
                    cv.set(x, y, C("wood", 6))
                elif light > 2.6:
                    cv.set(x, y, C("wood", 5))
                else:
                    cv.set(x, y, C("wood", 4))

    # Front overhanging lip bevel (y=14) with brass corner plates!
    cv.hline(2, 45, 14, C("wood", 3))
    cv.hline(3, 22, 14, C("wood", 5))
    cv.set(2, 14, C("darkwood", 0))
    cv.set(45, 14, C("darkwood", 0))
    # Brass corner wraps on countertop front/back corners
    for cx_b in (3, 4, 43, 44):
        cv.set(cx_b, 13, C("yellow", 5 if cx_b < 20 else 4))
        cv.set(cx_b, 14, C("yellow", 3))
    cv.set(5, 7, C("yellow", 4))
    cv.set(42, 7, C("yellow", 3))

    # Raised carved corner privacy rail on left end of counter (x=3..11, y=4..9) — breaks top silhouette!
    cv.rect(4, 4, 11, 6, C("darkwood", 3))
    cv.hline(4, 11, 4, C("wood", 5))
    cv.set(4, 3, C("yellow", 4))  # brass corner post finial
    cv.set(11, 3, C("wood", 5))
    cv.vline(3, 5, 12, C("darkwood", 4))
    cv.vline(4, 5, 12, C("wood", 4))

    # --- Detailed Props on Countertop ---
    # 1) Celadon Brush Pot + Upright Calligraphy Brushes & Inkstone (x=7..13, y=2..11)
    # Celadon pot (x=7..10, y=6..11)
    for y in range(6, 12):
        cv.set(7, y, C("teal", 4 if y < 10 else 2))
        cv.set(8, y, C("teal", 5 if y == 7 else 3))
        cv.set(9, y, C("teal", 2))
        cv.set(10, y, C("teal", 0))
    cv.hline(7, 10, 6, C("teal", 1))
    # Two bamboo brushes sticking up to y=2!
    cv.line(8, 6, 7, 2, C("straw", 4))
    cv.set(7, 1, C("white", 6))  # goat-hair brush tip
    cv.line(9, 6, 10, 2, C("straw", 3))
    cv.set(10, 1, C("kuro", 1))  # ink-dipped brush tip
    # Dark slate inkstone (벼루) next to pot (x=11..13, y=10..12)
    cv.rect(11, 10, 13, 12, C("kuro", 2))
    cv.set(12, 11, C("kuro", 0))

    # 2) Wooden Bead Abacus (주판, x=15..24, y=8..12)
    cv.rect(15, 8, 24, 12, C("darkwood", 0))
    cv.hline(15, 24, 8, C("darkwood", 3))
    cv.vline(15, 8, 12, C("darkwood", 3))
    # Abacus upper/lower bead decks separated by beam at y=10
    for ax in range(16, 24):
        if ax % 2 == 0:
            cv.set(ax, 9, C("yellow", 5 if ax < 20 else 4))
            cv.set(ax, 10, C("darkwood", 2))
            cv.set(ax, 11, C("yellow", 4 if (ax // 2) % 2 == 0 else 2))
        else:
            cv.set(ax, 9, C("straw", 3))
            cv.set(ax, 10, C("darkwood", 3))
            cv.set(ax, 11, C("yellow", 5 if ax == 19 else 3))

    # 3) Stitched Blue Thread-Bound Ledger Book (선장 장부책, x=26..34, y=7..12)
    # Page block thickness along bottom/left
    cv.hline(26, 34, 12, C("cream", 4))
    cv.vline(26, 8, 12, C("cream", 5))
    # Indigo cloth cover
    cv.rect(27, 7, 34, 11, C("navy", 2))
    cv.hline(27, 34, 7, C("navy", 3))
    # Right-side traditional white thread binding stitches (선장 제본)
    for sy in range(7, 12):
        cv.set(34, sy, C("coolwhite", 5) if sy % 2 == 1 else C("navy", 1))
    # Vertical paper title label strip on cover
    cv.vline(29, 8, 10, C("cream", 6))
    cv.set(29, 9, C("ink", 1))

    # 4) Miniature Brass Balance Scale (전평 저울) & Copper Coin Strings (x=36..43, y=3..12)
    # Upright brass stand rising above counter to y=3!
    cv.rect(38, 11, 40, 12, C("yellow", 2))
    cv.vline(39, 3, 11, C("yellow", 4))
    cv.hline(36, 42, 4, C("yellow", 5))  # balance beam
    cv.set(39, 3, C("yellow", 5))
    # Suspended cords & two tiny golden scale pans
    cv.vline(36, 5, 7, C("straw", 2))
    cv.hline(35, 37, 8, C("yellow", 4))
    cv.set(36, 9, C("yellow", 2))
    cv.vline(42, 5, 8, C("straw", 2))
    cv.hline(41, 43, 9, C("yellow", 4))
    cv.set(42, 10, C("yellow", 2))
    # String of copper cash coins tied with red cord at (35..37, 11..12)
    cv.set(35, 11, C("orange", 4))
    cv.set(36, 11, C("yellow", 4))
    cv.set(37, 11, C("red", 4))
    cv.set(36, 12, C("orange", 3))

    return cv.save("mr-ogv2-inn-abacus-counter.png")


# ==============================================================================
# 4. mr-ogv2-dojo-wooden-dummy.png (32x48, floor)
# Twin Martial-Arts Wooden Dummies (무관 수련용 목인장 2기)
# ==============================================================================
def make_dojo_wooden_dummy() -> Path:
    cv = Canvas(32, 48)

    def draw_single_dummy(cx: int, top_y: int, base_y: int) -> None:
        """Wing-Chun / Wuxia hardwood wooden dummy on cross-beam floor frame."""
        # 1) Ground shadow under cross-beam frame
        cv.shadow_ellipse(cx + 0.5, base_y + 1.2, 7.2, 2.5)

        # 2) Cross-beam floor frame (십자/H자 흑단 받침틀)
        # Two front-to-back side skids (cx-6..cx-4 and cx+4..cx+6)
        for sx in (cx - 5, cx + 5):
            for dy in range(-3, 3):
                y = base_y + dy
                x = sx + (dy // 2)
                cv.set(x - 1, y, C("darkwood", 4 if dy < 0 else 2))
                cv.set(x, y, C("darkwood", 3 if dy < 0 else 1))
                cv.set(x + 1, y, C("darkwood", 0))
        # Rear cross-rail (base_y - 2) & Front cross-rail (base_y + 1)
        cv.hline(cx - 6, cx + 6, base_y - 2, C("darkwood", 4))
        cv.hline(cx - 6, cx + 6, base_y - 1, C("darkwood", 2))
        cv.hline(cx - 6, cx + 7, base_y + 1, C("wood", 4))
        cv.hline(cx - 6, cx + 7, base_y + 2, C("darkwood", 0))
        # Wooden mortise wedge pins
        cv.set(cx - 4, base_y + 1, C("cedar", 5))
        cv.set(cx + 4, base_y + 1, C("cedar", 4))

        # 3) Protruding rear mortise tenon ends (behind trunk at arm levels)
        arm1_y = top_y + 8
        arm2_y = top_y + 14
        cv.rect(cx - 4, arm1_y - 1, cx - 3, arm1_y, C("darkwood", 2))
        cv.rect(cx + 3, arm1_y, cx + 4, arm1_y + 1, C("darkwood", 1))

        # 4) Main Cylindrical Hardwood Trunk (radius 3 -> width 7: cx-3..cx+3)
        trunk_bot = base_y
        for y in range(top_y + 2, trunk_bot + 1):
            is_pad = (top_y + 10 <= y <= top_y + 13) or (top_y + 18 <= y <= top_y + 20)
            for dx in range(-3, 4):
                x = cx + dx
                if is_pad:
                    # Braided hemp rope striking pad (삼줄 타격대)
                    if dx == -3:
                        col = C("straw", 1)
                    elif dx == 3:
                        col = C("straw", 0)
                    else:
                        twist = (x + y) % 2
                        if dx <= -1:
                            col = C("straw", 5 if twist == 0 else 4)
                        elif dx <= 1:
                            col = C("straw", 4 if twist == 0 else 3)
                        else:
                            col = C("straw", 2 if twist == 0 else 1)
                    cv.set(x, y, col)
                else:
                    # Smooth turned hardwood cylinder with rich 6-shade ramp
                    if dx == -3:
                        col = C("wood", 2)
                    elif dx == -2:
                        col = C("cedar", 6 if y < top_y + 10 else 5)
                    elif dx == -1:
                        col = C("cedar", 5 if (y % 7 != 0) else 4)
                    elif dx == 0:
                        col = C("wood", 5)
                    elif dx == 1:
                        col = C("wood", 4)
                    elif dx == 2:
                        col = C("wood", 2)
                    else:
                        col = C("darkwood", 0)
                    cv.set(x, y, col)

        # Slightly wider rope wrap silhouette (1px bulge on sides of striking pads)
        for py in (top_y + 11, top_y + 12, top_y + 19):
            cv.set(cx - 4, py, C("straw", 3))
            cv.set(cx + 4, py, C("straw", 0))

        # 5) 3/4 Elliptical End-Grain Top Cap of Trunk (top_y .. top_y+2)
        for dy in range(0, 3):
            hw = 2 if dy == 0 else 3
            for dx in range(-hw, hw + 1):
                x, y = cx + dx, top_y + dy
                if dy == 0 and abs(dx) == hw:
                    cv.set(x, y, C("wood", 2))
                elif dy == 2 and abs(dx) <= 2:
                    cv.set(x, y, C("wood", 3))  # front rim bevel
                elif dx == 0 and dy == 1:
                    cv.set(x, y, C("wood", 4))  # pith ring center
                else:
                    cv.set(x, y, C("cedar", 6 if dx <= 0 else 4))

        # 6) Three Protruding Offset Wooden Peg Arms!
        # Upper-left arm jutting forward-left (from cx-2, arm1_y to cx-7, arm1_y+3)
        for step in range(0, 6):
            ax = cx - 2 - step
            ay = arm1_y + (step // 2)
            cv.set(ax, ay - 1, C("cedar", 6 if step >= 3 else 5))
            cv.set(ax, ay, C("wood", 4 if step < 5 else 5))
            cv.set(ax, ay + 1, C("darkwood", 1))
        # End-cap of left arm
        cv.set(cx - 8, arm1_y + 2, C("cedar", 5))
        cv.set(cx - 8, arm1_y + 3, C("wood", 2))

        # Upper-right arm jutting forward-right (slightly lower offset, arm1_y+1)
        for step in range(0, 6):
            ax = cx + 2 + step
            ay = arm1_y + 1 + (step // 2)
            cv.set(ax, ay - 1, C("cedar", 5))
            cv.set(ax, ay, C("wood", 3))
            cv.set(ax, ay + 1, C("darkwood", 0))
        cv.set(cx + 8, arm1_y + 3, C("cedar", 4))
        cv.set(cx + 8, arm1_y + 4, C("darkwood", 1))

        # Middle centerline arm jutting straight forward-downward (from cx, arm2_y to cx-1, arm2_y+5)
        for step in range(0, 5):
            ax = cx - (step // 3)
            ay = arm2_y + 1 + step
            cv.set(ax - 1, ay, C("cedar", 6 if step >= 3 else 5))
            cv.set(ax, ay, C("wood", 4))
            cv.set(ax + 1, ay, C("darkwood", 0))
        cv.set(cx - 1, arm2_y + 6, C("cedar", 5))
        cv.set(cx, arm2_y + 6, C("wood", 2))

        # 7) Lower Bent Knee-Kick Leg (하단 굴절 다리, emerging at top_y+23)
        leg_y = top_y + 23
        # Thigh segment angling forward-left
        for step in range(0, 4):
            lx = cx - 1 - (step // 2)
            ly = leg_y + step
            cv.set(lx - 1, ly, C("cedar", 5))
            cv.set(lx, ly, C("wood", 4))
            cv.set(lx + 1, ly, C("darkwood", 0))
        # Shin segment angling steep downward to just above floor!
        knee_x, knee_y = cx - 3, leg_y + 3
        for step in range(0, 6):
            lx = knee_x
            ly = knee_y + step
            cv.set(lx - 1, ly, C("cedar", 4))
            cv.set(lx, ly, C("wood", 3))
            cv.set(lx + 1, ly, C("darkwood", 0))

    # Draw back-left dummy first (cx=9, top=3..38), then front-right dummy (cx=22, top=9..44)
    draw_single_dummy(cx=9, top_y=3, base_y=37)
    draw_single_dummy(cx=22, top_y=9, base_y=43)

    return cv.save("mr-ogv2-dojo-wooden-dummy.png")


# ==============================================================================
# 5. mr-ogv2-dojo-weapon-rack.png (48x32, wall)
# Martial Sect Polearm & Sword Stand (Guan-dao, Red Spear, Dadao, Jade Jian)
# ==============================================================================
def make_dojo_weapon_rack() -> Path:
    cv = Canvas(48, 32)

    # Ground contact shadows under twin rack shoe-feet
    cv.shadow_ellipse(9.5, 29.5, 5.2, 1.8)
    cv.shadow_ellipse(38.5, 29.5, 5.2, 1.8)
    cv.rect(10, 28, 38, 29, C("pavement", 1))

    # --- Carved Darkwood Dragon-Ear Rack Back/Base Elements ---
    # Twin carved shoe-feet at left (x=5..13, y=26..29) and right (x=34..42, y=26..29)
    for fx in (8, 37):
        cv.rect(fx - 3, 27, fx + 4, 28, C("darkwood", 3))
        cv.hline(fx - 4, fx + 5, 29, C("darkwood", 0))
        cv.hline(fx - 3, fx + 4, 28, C("darkwood", 1))
        cv.set(fx - 3, 27, C("wood", 4))
        cv.set(fx + 4, 27, C("wood", 3))
        # Carved scroll bracket flanking upright post
        cv.rect(fx - 2, 24, fx + 3, 26, C("darkwood", 2))
        cv.set(fx - 2, 25, C("yellow", 3))
        cv.set(fx + 3, 25, C("yellow", 2))

    # Uprights at x=8..9 and x=38..39 (from y=13 to y=28)
    for ux in (8, 38):
        for y in range(13, 28):
            cv.set(ux, y, C("wood", 4 if ux < 20 else 3))
            cv.set(ux + 1, y, C("darkwood", 2 if ux < 20 else 0))

    # Lower slotted base beam (x=6..41, y=24..26) with 3/4 top bevel
    cv.hline(6, 41, 24, C("wood", 4))
    cv.hline(6, 41, 25, C("darkwood", 3))
    cv.hline(6, 41, 26, C("darkwood", 0))
    # Decorative central martial apron plaque (x=20..27, y=25..27)
    cv.rect(20, 25, 27, 27, C("maple", 2))
    cv.hline(21, 26, 25, C("maple", 4))
    cv.rect(23, 25, 24, 26, C("yellow", 4))  # gilt boss

    # Upper notched cross-rail (rear half drawn before shafts, front notches after!)
    cv.hline(5, 42, 15, C("wood", 4))
    cv.hline(5, 42, 16, C("darkwood", 3))
    cv.hline(6, 41, 17, C("darkwood", 0))

    # Carved Upturned Dragon-Ear Finials on both ends of upper cross-rail!
    # Left dragon ear (x=2..6, y=12..16)
    dragon_l = [
        (3, 12, C("yellow", 5)), (4, 12, C("yellow", 4)),
        (2, 13, C("yellow", 4)), (3, 13, C("wood", 5)), (4, 13, C("darkwood", 4)),
        (3, 14, C("darkwood", 4)), (4, 14, C("wood", 4)), (5, 14, C("darkwood", 3)),
        (4, 15, C("darkwood", 2)), (3, 15, C("darkwood", 0)),
    ]
    for dx, dy, dc in dragon_l:
        cv.set(dx, dy, dc)
    # Right dragon ear (x=41..45, y=12..16)
    dragon_r = [
        (43, 12, C("yellow", 4)), (44, 12, C("yellow", 3)),
        (43, 13, C("darkwood", 4)), (44, 13, C("wood", 4)), (45, 13, C("yellow", 3)),
        (42, 14, C("darkwood", 3)), (43, 14, C("wood", 3)), (44, 14, C("darkwood", 1)),
        (43, 15, C("darkwood", 0)), (44, 15, C("darkwood", 0)),
    ]
    for dx, dy, dc in dragon_r:
        cv.set(dx, dy, dc)

    # --- Four Vertical Weapons Mounted in Rack ---
    # 1) Crescent Guan-Dao Halberd (청룡언월도, shaft x=13..14)
    for y in range(11, 26):
        cv.set(13, y, C("wood", 5 if y % 4 != 0 else 4))
        cv.set(14, y, C("darkwood", 2))
    # Butt spike cap at y=25..26
    cv.set(13, 25, C("yellow", 4))
    cv.set(14, 25, C("steel", 3))
    # Golden dragon-mouth collar (y=9..11) + crimson tuft
    cv.rect(12, 9, 15, 11, C("yellow", 4))
    cv.set(12, 9, C("yellow", 5))
    cv.set(15, 11, C("yellow", 2))
    cv.set(11, 10, C("red", 4))
    cv.set(10, 11, C("red", 3))
    # Sweeping crescent Guan-dao blade (y=1..9, curving left-edge edge & hooked back-spike!)
    guandao_rows = [
        (1, 13, 14),
        (2, 12, 15),
        (3, 11, 15),
        (4, 10, 15),
        (5, 10, 16),  # notched spine hook at x=16!
        (6, 10, 15),
        (7, 11, 15),
        (8, 12, 15),
    ]
    for y, x0, x1 in guandao_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                # Razor-sharp gleaming curved front edge
                cv.set(x, y, C("white", 6) if y <= 5 else C("coolwhite", 5))
            elif x == x0 + 1:
                cv.set(x, y, C("steel", 6 if y <= 4 else 5))
            elif x == x1:
                cv.set(x, y, C("steel", 1 if y > 3 else 2))
            else:
                cv.set(x, y, C("steel", 4 if y <= 5 else 3))

    # 2) Red-Tasseled Spear (홍영창, shaft x=20..21)
    for y in range(9, 26):
        cv.set(20, y, C("cedar", 5))
        cv.set(21, y, C("wood", 3))
    cv.set(20, 25, C("steel", 5))
    cv.set(21, 25, C("steel", 2))
    # Flared crimson horsehair tassel (y=6..10, x=18..23)
    tassel = [
        (20, 6, C("yellow", 4)), (21, 6, C("yellow", 3)),
        (19, 7, C("red", 5)), (20, 7, C("red", 4)), (21, 7, C("red", 3)), (22, 7, C("red", 2)),
        (18, 8, C("red", 4)), (19, 8, C("red", 5)), (20, 8, C("maple", 3)),
        (21, 8, C("red", 3)), (22, 8, C("maple", 2)), (23, 8, C("maple", 1)),
        (18, 9, C("red", 3)), (19, 9, C("maple", 2)), (22, 9, C("red", 2)), (23, 9, C("maple", 0)),
    ]
    for tx, ty, tc in tassel:
        cv.set(tx, ty, tc)
    # Leaf-shaped double-edged steel spearhead (y=1..5)
    cv.set(20, 1, C("white", 6))
    cv.set(20, 2, C("white", 6))
    cv.set(21, 2, C("steel", 4))
    for sy in (3, 4):
        cv.set(19, sy, C("coolwhite", 5))
        cv.set(20, sy, C("white", 6))
        cv.set(21, sy, C("steel", 4))
        cv.set(22, sy, C("steel", 2))
    cv.set(20, 5, C("steel", 5))
    cv.set(21, 5, C("steel", 2))

    # 3) Broad-Bladed Nine-Ring Dadao Saber (구환 대도, x=26..31)
    # Long two-handed wrapped hilt + ring pommel (y=15..26)
    for y in range(14, 24):
        cv.set(27, y, C("maple", 4 if y % 2 == 0 else 2))
        cv.set(28, y, C("darkwood", 1))
    # Brass ring pommel with crimson sash at bottom (y=24..26)
    cv.rect(26, 24, 28, 25, C("yellow", 4))
    cv.set(27, 25, C("darkwood", 0))
    cv.set(29, 25, C("red", 4))
    # S-curved brass crossguard at y=13
    cv.hline(25, 30, 13, C("yellow", 4))
    cv.set(25, 12, C("yellow", 5))
    cv.set(30, 14, C("yellow", 2))
    # Broad heavy cleaver-tip saber blade (y=2..12) + golden spine rings!
    dadao_rows = [
        (2, 27, 31),
        (3, 26, 31),
        (4, 26, 31),
        (5, 26, 30),
        (6, 26, 30),
        (7, 26, 30),
        (8, 27, 30),
        (9, 27, 30),
        (10, 27, 29),
        (11, 27, 29),
        (12, 27, 29),
    ]
    for y, x0, x1 in dadao_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                # Curved cutting edge facing left
                cv.set(x, y, C("white", 6) if y <= 6 else C("coolwhite", 5))
            elif x == x1:
                # Thick spine on right with golden rings every 2px
                if y in (4, 6, 8, 10):
                    cv.set(x, y, C("yellow", 4))
                    cv.set(x + 1, y, C("yellow", 3))
                else:
                    cv.set(x, y, C("steel", 2))
            else:
                cv.set(x, y, C("steel", 5 if x == x0 + 1 else 3))

    # 4) Jade-Tasseled Jian Sword (옥수 보검, x=34..37)
    # Pommel at top or upright point at top? Upright blade gleaming alongside siblings,
    # with winged jade-and-gold guard at y=18 and swaying jade silk tassel draping from hilt!
    # Hilt & pommel (y=19..24) + resting scabbard/tip block
    for y in range(19, 25):
        cv.set(34, y, C("darkwood", 4 if y % 2 == 0 else 2))
        cv.set(35, y, C("darkwood", 1))
    cv.set(34, 25, C("yellow", 5))
    cv.set(35, 25, C("yellow", 3))
    # Jade bead & celadon silk tassel swaying from guard/hilt (x=36..37, y=19..24)
    cv.set(36, 19, C("teal", 5))  # jade bi bead
    cv.set(36, 20, C("teal", 4))
    cv.set(37, 21, C("teal", 5))
    cv.set(36, 22, C("teal", 3))
    cv.set(37, 22, C("teal", 4))
    cv.set(37, 23, C("teal", 2))
    # Winged cloud-scroll brass guard (y=18)
    cv.hline(33, 36, 18, C("yellow", 4))
    cv.set(33, 17, C("yellow", 5))
    cv.set(36, 17, C("yellow", 3))
    # Straight narrow diamond-section Jian steel blade (y=3..17)
    cv.set(34, 3, C("white", 6))
    for y in range(4, 18):
        cv.set(34, y, C("white", 6) if y < 9 else C("coolwhite", 5))
        cv.set(35, y, C("steel", 3 if y < 12 else 2))

    # Re-stamp front wooden peg locks on rack upper rail (y=15..16) between weapons
    for rx in (11, 16, 17, 24, 31, 32, 37):
        cv.set(rx, 15, C("wood", 5 if rx < 25 else 4))
        cv.set(rx, 16, C("darkwood", 3))

    return cv.save("mr-ogv2-dojo-weapon-rack.png")


# ==============================================================================
# 6. mr-ogv2-dojo-censer-plaque.png (48x48, floor)
# Grand Courtyard Bronze Dragon Tripod Incense Burner (무림 대연무장 청동 대향로)
# ==============================================================================
def make_dojo_censer_plaque() -> Path:
    cv = Canvas(48, 48)

    # 1) Ground shadow beneath octagonal carved stone plinth
    cv.shadow_ellipse(24.0, 44.2, 18.0, 3.2)

    # 2) Carved Octagonal Courtyard Stone Plinth (석재 연화대 기단, y=33..45)
    for y in range(33, 46):
        if y <= 37:
            # 3/4 octagonal top stone slab
            dy = abs(y - 35.5)
            hw = int(round(16.5 - dy * 1.6))
            for x in range(24 - hw, 24 + hw + 1):
                dx = x - 24
                if abs(dx) == hw or y == 33:
                    cv.set(x, y, C("stone", 1 if y == 33 else 0))
                elif y == 37:
                    cv.set(x, y, C("stone", 5 if dx < 4 else 4))  # lit front edge
                else:
                    light = -dx * 0.15 + (36 - y) * 0.6
                    cv.set(x, y, C("stone", 6 if light > 1.2 else (5 if light > -0.8 else 4)))
        elif y <= 41:
            # Recessed waist with carved lotus-petal stone panels & moss crevices
            hw = 15
            for x in range(24 - hw, 24 + hw + 1):
                dx = x - 24
                if abs(dx) == hw:
                    cv.set(x, y, C("stone", 0))
                elif y == 38:
                    cv.set(x, y, C("stone", 1))
                elif (x - 9) % 4 == 0:
                    cv.set(x, y, C("moss", 2 if y == 41 else 1))
                else:
                    cv.set(x, y, C("stone", 4 if dx < -3 else (3 if dx < 6 else 2)))
        else:
            # Wide stepped bottom stone footing (y=42..45)
            hw = 17 if y < 45 else 16
            for x in range(24 - hw, 24 + hw + 1):
                dx = x - 24
                if abs(dx) == hw or y == 45:
                    cv.set(x, y, C("stone", 0))
                elif y == 42:
                    cv.set(x, y, C("stone", 5 if dx < 2 else 4))
                else:
                    if abs(dx) in (10, 11) and y == 44:
                        cv.set(x, y, C("moss", 3))
                    else:
                        cv.set(x, y, C("stone", 3 if dx < 0 else 2))

    # Cast shadows of the 3 bronze tripod legs onto the stone plinth top
    for sx, sy in ((14, 35), (33, 35), (24, 37)):
        cv.ellipse_fill(sx + 1.0, sy + 0.5, 3.0, 1.3, C("stone", 2))

    # 3) Three Muscular Beast-Mask Tripod Legs (Left x=13, Right x=34, Front-Center x=24)
    def draw_tripod_leg(lx: int, top_y: int, bot_y: int, lean: int) -> None:
        for i in range(bot_y - top_y + 1):
            y = top_y + i
            cx_l = lx + (lean if i > 4 else 0)
            hw = 2 if i < 4 else (1 if i < bot_y - top_y else 2)
            for dx in range(-hw, hw + 1):
                x = cx_l + dx
                if i <= 2:
                    # Gilt lion/taotie mask knee boss!
                    if dx == hw:
                        cv.set(x, y, C("cha", 1))
                    elif dx <= 0 and i <= 1:
                        cv.set(x, y, C("yellow", 5 if dx < 0 else 4))
                    else:
                        cv.set(x, y, C("yellow", 3))
                elif i == bot_y - top_y:
                    # Bronze claw paw resting on stone
                    cv.set(x, y, C("midori", 0 if dx >= 0 else 2))
                else:
                    # Patinated bronze leg shaft
                    if dx == -hw:
                        cv.set(x, y, C("midori", 5))
                    elif dx == hw:
                        cv.set(x, y, C("midori", 0))
                    else:
                        cv.set(x, y, C("midori", 3 if dx <= 0 else 2))

    draw_tripod_leg(14, 26, 35, lean=-1)
    draw_tripod_leg(34, 26, 35, lean=1)

    # 4) Twin Towering S-Curved Dragon-Loop Ear Handles (쌍룡 귀 손잡이)
    # Left Dragon Handle (x=5..12, y=11..24)
    for y in range(11, 25):
        for x in range(5, 13):
            # Sculpted C/S-loop ear with open inner cutout at x=8..10, y=15..20
            in_outer = (
                (11 <= y <= 13 and 6 <= x <= 10)
                or (14 <= y <= 21 and 5 <= x <= 11)
                or (22 <= y <= 24 and 7 <= x <= 12)
            )
            in_hole = (15 <= y <= 20 and 8 <= x <= 10)
            if in_outer and not in_hole:
                if x == 5 or y == 11:
                    cv.set(x, y, C("yellow", 5 if y <= 15 else 4))  # gilt outer crest
                elif x == 6 and y <= 18:
                    cv.set(x, y, C("midori", 5))
                elif y == 24 or (in_outer and x >= 10 and y >= 21):
                    cv.set(x, y, C("midori", 0))
                else:
                    cv.set(x, y, C("midori", 3 if y < 18 else 2))
    # Dragon horn & snout detail on left handle top
    cv.set(5, 10, C("yellow", 5))
    cv.set(7, 10, C("midori", 4))

    # Right Dragon Handle (x=35..42, y=11..24)
    for y in range(11, 25):
        for x in range(35, 43):
            in_outer = (
                (11 <= y <= 13 and 37 <= x <= 41)
                or (14 <= y <= 21 and 36 <= x <= 42)
                or (22 <= y <= 24 and 35 <= x <= 40)
            )
            in_hole = (15 <= y <= 20 and 37 <= x <= 39)
            if in_outer and not in_hole:
                if y == 11 or (x == 41 and y <= 13):
                    cv.set(x, y, C("yellow", 4))
                elif x == 42 or y == 24:
                    cv.set(x, y, C("midori", 0))
                elif x == 40 and y <= 19:
                    cv.set(x, y, C("yellow", 3))
                else:
                    cv.set(x, y, C("midori", 3 if x <= 38 else 1))
    cv.set(42, 10, C("yellow", 4))
    cv.set(40, 10, C("midori", 3))

    # 5) Monumental Cauldron Belly (향로 청동 몸체, cx=24, y=15..29)
    for y in range(15, 30):
        t = (y - 15) / 14.0
        # Wide rounded cauldron profile
        hw = int(round(12.5 * math.sin(min(1.0, 0.18 + t * 0.76) * math.pi)))
        hw = max(7, hw)
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            nx = dx / max(1.0, hw)
            if abs(dx) == hw or y == 29:
                cv.set(x, y, C("midori", 0 if dx >= -2 else 1))
            elif y in (16, 17):
                # Gilt bronze rim collar around cauldron mouth
                cv.set(x, y, C("yellow", 5 if nx < -0.3 else (4 if nx < 0.3 else 2)))
            elif 20 <= y <= 23:
                # Raised gilt-and-patina Taotie / cloud-scroll relief band!
                pattern = ((dx + 24) % 4 in (0, 1)) and (y in (20, 22) or (dx % 2 == 0))
                if pattern:
                    cv.set(x, y, C("yellow", 4 if nx < 0.1 else 3))
                else:
                    cv.set(x, y, C("cha", 3 if nx < 0 else 1))
            else:
                # Rich patinated bronze sphere shading (midori[1..6] + cha warm bronze)
                light = -nx * 0.75 - (t - 0.35) * 0.65
                if light > 0.55:
                    cv.set(x, y, C("midori", 6))
                elif light > 0.25:
                    cv.set(x, y, C("midori", 5))
                elif light > -0.08:
                    cv.set(x, y, C("midori", 4))
                elif light > -0.38:
                    cv.set(x, y, C("midori", 3))
                elif light > -0.65:
                    cv.set(x, y, C("cha", 2))
                else:
                    cv.set(x, y, C("midori", 1))

    # Front-center tripod leg overlapping lower front belly (lx=24, y=27..37)
    draw_tripod_leg(24, 27, 37, lean=0)

    # 6) Domed Openwork Bronze-and-Gold Lid (투각 향로 뚜껑, y=8..16)
    for y in range(9, 17):
        t = (y - 9) / 7.0
        hw = int(round(4.0 + 7.5 * math.sin(t * math.pi * 0.52)))
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            nx = dx / max(1.0, hw)
            if y == 16:
                # Lid seating flange
                cv.set(x, y, C("yellow", 4 if dx < 2 else 2))
            elif abs(dx) == hw:
                cv.set(x, y, C("midori", 1 if dx < 0 else 0))
            elif y in (12, 14) and abs(dx) % 3 == 1:
                # Pierced openwork smoke vents — glowing incense embers visible at y=14!
                cv.set(x, y, C("orange", 4) if (y == 14 and abs(dx) <= 4) else C("ink", 0))
            elif abs(dx) in (0, 4, 8):
                # Gilt meridian ribs on dome
                cv.set(x, y, C("yellow", 5 if nx <= 0 else 3))
            else:
                cv.set(x, y, C("midori", 6 if nx < -0.35 else (4 if nx < 0.25 else 2)))

    # Sculpted golden coiled-dragon / flame finial crown on lid (x=21..26, y=6..9)
    finial = [
        (23, 6, C("yellow", 5)), (24, 6, C("yellow", 4)),
        (22, 7, C("yellow", 5)), (23, 7, C("yellow", 4)), (24, 7, C("cha", 4)), (25, 7, C("yellow", 3)),
        (22, 8, C("yellow", 4)), (23, 8, C("cha", 3)), (24, 8, C("yellow", 4)), (25, 8, C("cha", 2)),
    ]
    for fx, fy, fc in finial:
        cv.set(fx, fy, fc)

    # 7) Delicate Curling Incense Smoke Wisps (coolwhite[3..5], binary alpha=255!)
    smoke = [
        (24, 5, C("coolwhite", 4)), (25, 5, C("coolwhite", 3)),
        (25, 4, C("coolwhite", 5)), (26, 4, C("coolwhite", 3)),
        (24, 3, C("coolwhite", 5)), (23, 3, C("coolwhite", 4)),
        (22, 2, C("coolwhite", 4)), (23, 2, C("coolwhite", 5)),
        (24, 1, C("coolwhite", 3)), (25, 1, C("coolwhite", 4)),
    ]
    for sx, sy, sc in smoke:
        cv.set(sx, sy, sc)

    return cv.save("mr-ogv2-dojo-censer-plaque.png")


def main() -> None:
    paths = [
        make_inn_round_table(),
        make_inn_wine_jars(),
        make_inn_abacus_counter(),
        make_dojo_wooden_dummy(),
        make_dojo_weapon_rack(),
        make_dojo_censer_plaque(),
    ]

    allowed = load_palette(PALETTE_PATH)
    print(f"| Sprite | Size | Opaque | Colors | pv | av | pure_black | Status |")
    print(f"|---|---|---|---|---|---|---|---|")
    all_ok = True
    for p in paths:
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"| `{p.name}` | `{rep.width}x{rep.height}` | {rep.opaque_pixels} | "
            f"{rep.unique_colors} | {rep.palette_violations} | {rep.alpha_violations} | "
            f"{rep.pure_black_pixels} | **{status}** |"
        )
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
