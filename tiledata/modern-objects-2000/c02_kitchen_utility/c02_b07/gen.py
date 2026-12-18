#!/usr/bin/env python3
"""1-Pass blank-slate generator for Batch c02_b07 (세탁기·건조기·다용도실 가전 10종).

All sprites strictly adhere to:
- 3/4 top-down orthographic projection (strictly vertical sides on Class A boxes; no 1-point trapezoid or iso side wall)
- Form-Class A (5-7px horizontal top plane + 1px front lip + 1px eave shadow) & Form-Class C (slender poles/X-frame with depth offset & ground shadow)
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, tiles_w: int, tiles_h: int) -> None:
        self.w = tiles_w * 16
        self.h = tiles_h * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.im.save(out)
        return out


def draw_drum_door(
    cv: Canvas,
    cx: float,
    cy: float,
    r_out: float,
    *,
    rim_hi: tuple[int, int, int, int],
    rim_mid: tuple[int, int, int, int],
    rim_lo: tuple[int, int, int, int],
    rim_edge: tuple[int, int, int, int],
    mode: str = "wash",
) -> None:
    """Draw a clean symmetric pixel-art circular front-load drum door (half-integer cx, cy eliminates 1px cardinal pimples)."""
    x_min = int(math.floor(cx - r_out - 1))
    x_max = int(math.ceil(cx + r_out + 1))
    y_min = int(math.floor(cy - r_out - 1))
    y_max = int(math.ceil(cy + r_out + 1))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r_out:
                continue
            if d > r_out - 0.85:
                cv.set(x, y, rim_edge)
            elif d > r_out - 2.15:
                light_dir = dx + dy
                if light_dir < -2.0:
                    cv.set(x, y, rim_hi)
                elif light_dir < 1.8:
                    cv.set(x, y, rim_mid)
                else:
                    cv.set(x, y, rim_lo)
            elif d > r_out - 2.85:
                cv.set(x, y, P["kuro"][0])
            else:
                if mode == "wash":
                    wave_y = cy + 0.9 + (0.6 if (x % 3 == 0) else 0.0)
                    if dy < -1.8:
                        cv.set(x, y, P["kuro"][1])
                    elif y >= wave_y:
                        if abs(y - wave_y) < 0.9:
                            cv.set(x, y, P["glass"][5])
                        else:
                            cv.set(x, y, P["blue"][3] if dx < 1 else P["glass"][2])
                    else:
                        cv.set(x, y, P["glass"][0] if (dx + dy > 0) else P["glass"][1])
                elif mode == "dry_warm":
                    if dy < -1.6:
                        cv.set(x, y, P["kuro"][0])
                    elif dy > 0.8:
                        cv.set(x, y, P["cream"][4] if dx < 0 else P["pink"][3])
                    else:
                        cv.set(x, y, P["kuro"][1] if dx < 0 else P["kuro"][0])
                else:
                    if dy < -1.6:
                        cv.set(x, y, P["kuro"][0])
                    elif dy > 1.0:
                        cv.set(x, y, P["cream"][3] if dx < 0.5 else P["stone"][2])
                    else:
                        cv.set(x, y, P["glass"][0] if dx < 0 else P["kuro"][0])

                # Diagonal glass specular reflection across upper-left quadrant
                diag = (x - (cx - 1.3)) + (y - (cy - 1.2))
                if -0.7 <= diag <= 0.6 and d <= r_out - 3.0 and dy < 1.8:
                    cv.set(x, y, P["glass"][6] if mode == "wash" else P["ibushi"][6])
                elif 1.8 <= diag <= 2.4 and d <= r_out - 3.2 and dy < 0.6:
                    cv.set(x, y, P["glass"][4] if mode == "wash" else P["ibushi"][4])

    # Recessed door handle pocket on right rim
    hx = int(math.floor(cx + r_out - 0.8))
    hy0 = int(math.floor(cy - 0.5))
    for hy in (hy0, hy0 + 1):
        cv.set(hx, hy, P["kuro"][1])
        cv.set(hx - 1, hy, rim_lo)


# 1. mo2k-c02-washer-tower-kr (2x3 = 32x48, Class A)
def gen_washer_tower_kr() -> Path:
    cv = Canvas(2, 3)
    x0, x1 = 3, 28

    # Ground contact shadow (bottom-right)
    cv.rect(x0 + 2, 46, x1 + 2, 47, P["pavement"][0])
    cv.rect(x1 + 1, 43, x1 + 2, 46, P["pavement"][1])

    # --- Upper Forest-Green Dryer Unit (y=2..24) ---
    # 6px horizontal top plane (y=2..7) + 1px front lip (y=8) + 1px eave shadow (y=9)
    cv.hline(x0, x1, 2, P["midori"][0])
    cv.rect(x0 + 1, 3, x1 - 1, 7, P["midori"][5])
    cv.rect(x0 + 1, 3, x0 + 9, 6, P["midori"][6])  # top-left warm light sheen
    cv.hline(x0 + 2, x1 - 2, 4, P["midori"][4])    # recessed top service seam
    cv.hline(x0 + 1, x1 - 1, 8, P["midori"][7])    # 1px crisp front lip
    cv.hline(x0 + 1, x1 - 1, 9, P["midori"][1])    # 1px eave shadow

    # Upper front vertical face (y=10..24)
    cv.rect(x0 + 1, 10, x1 - 1, 24, P["midori"][4])
    cv.vline(x0 + 1, 10, 24, P["midori"][5])       # left light bevel
    cv.rect(21, 10, x1 - 1, 24, P["midori"][3])    # right shading
    cv.vline(x1 - 1, 10, 24, P["midori"][2])       # right inner edge
    cv.vline(x0, 2, 24, P["midori"][0])            # strictly vertical left wall
    cv.vline(x1, 2, 24, P["midori"][0])            # strictly vertical right wall

    # Upper drum door (symmetric 12x12 pixel circle at 15.5, 16.5)
    draw_drum_door(
        cv, 15.5, 16.5, 6.1,
        rim_hi=P["ibushi"][6],
        rim_mid=P["ibushi"][4],
        rim_lo=P["kuro"][2],
        rim_edge=P["midori"][0],
        mode="tower_top",
    )

    # --- Signature Unified Center Control Touch Bar (y=25..27) ---
    cv.rect(x0, 25, x1, 27, P["kuro"][0])
    cv.hline(x0 + 1, x1 - 1, 25, P["kuro"][2])
    cv.set(6, 26, P["white"][6])
    cv.set(8, 26, P["glass"][5])
    cv.set(9, 26, P["glass"][6])
    cv.set(11, 26, P["teal"][4])
    cv.set(15, 26, P["kuro"][3])
    cv.set(16, 26, P["kuro"][3])
    cv.set(20, 26, P["orange"][4])
    cv.set(21, 26, P["yellow"][5])
    cv.set(23, 26, P["white"][5])
    cv.set(25, 26, P["teal"][5])

    # --- Lower Matte-Cream Washer Unit (y=28..45) ---
    cv.hline(x0 + 1, x1 - 1, 28, P["cream"][2])
    cv.rect(x0 + 1, 29, x1 - 1, 44, P["cream"][5])
    cv.vline(x0 + 1, 29, 44, P["cream"][6])
    cv.rect(21, 29, x1 - 1, 44, P["cream"][4])
    cv.vline(x1 - 1, 29, 44, P["cream"][3])
    cv.vline(x0, 28, 45, P["cream"][0])            # strictly vertical left wall
    cv.vline(x1, 28, 45, P["cream"][0])            # strictly vertical right wall

    # Lower drum door (symmetric 12x12 pixel circle at 15.5, 35.5)
    draw_drum_door(
        cv, 15.5, 35.5, 6.1,
        rim_hi=P["white"][6],
        rim_mid=P["steel"][5],
        rim_lo=P["steel"][2],
        rim_edge=P["cream"][1],
        mode="wash",
    )

    # Bottom-right drain pump filter flap & leveling feet
    cv.box_outline(23, 41, 26, 43, P["cream"][2])
    cv.hline(x0 + 1, x1 - 1, 45, P["kuro"][1])
    cv.rect(5, 45, 7, 46, P["kuro"][2])
    cv.rect(24, 45, 26, 46, P["kuro"][2])
    return cv.save("mo2k-c02-washer-tower-kr")


# 2. mo2k-c02-washer-front-load (2x2 = 32x32, Class A)
def gen_washer_front_load() -> Path:
    cv = Canvas(2, 2)
    x0, x1 = 3, 28

    # Ground shadow
    cv.rect(x0 + 2, 30, x1 + 2, 31, P["pavement"][1])
    cv.rect(x1 + 1, 27, x1 + 2, 30, P["pavement"][1])

    # 6px clean horizontal top plane (y=2..7) + 1px front lip (y=8) + 1px eave shadow (y=9)
    cv.hline(x0, x1, 2, P["coolwhite"][0])
    cv.rect(x0 + 1, 3, x1 - 1, 7, P["white"][5])
    cv.rect(x0 + 1, 3, 14, 6, P["white"][6])
    cv.rect(22, 3, x1 - 1, 7, P["coolwhite"][4])
    cv.hline(x0 + 2, x1 - 2, 4, P["coolwhite"][4])
    cv.hline(x0 + 1, x1 - 1, 8, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 9, P["coolwhite"][2])

    # Front vertical walls
    cv.rect(x0 + 1, 10, x1 - 1, 29, P["white"][5])
    cv.vline(x0 + 1, 10, 29, P["white"][6])
    cv.rect(22, 10, x1 - 1, 29, P["coolwhite"][4])
    cv.vline(x1 - 1, 10, 29, P["coolwhite"][3])
    cv.vline(x0, 2, 29, P["coolwhite"][0])
    cv.vline(x1, 2, 29, P["coolwhite"][0])

    # Control fascia (y=10..13)
    cv.box_outline(4, 10, 11, 13, P["coolwhite"][3])
    cv.hline(6, 9, 12, P["coolwhite"][1])
    cv.hline(6, 9, 11, P["white"][6])
    cv.rect(14, 10, 16, 12, P["steel"][5])
    cv.set(14, 10, P["white"][6])
    cv.set(16, 12, P["steel"][2])
    cv.set(15, 11, P["white"][6])
    cv.rect(19, 10, 26, 12, P["kuro"][0])
    cv.set(20, 11, P["teal"][5])
    cv.set(22, 11, P["glass"][6])
    cv.set(23, 11, P["glass"][5])
    cv.set(25, 11, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 14, P["coolwhite"][3])

    # Subtle side stamped ribs
    cv.vline(5, 16, 27, P["coolwhite"][4])
    cv.vline(26, 16, 27, P["coolwhite"][3])

    # Iconic symmetric 12x12 chrome-rimmed glass porthole
    draw_drum_door(
        cv, 15.5, 21.5, 6.1,
        rim_hi=P["white"][6],
        rim_mid=P["steel"][5],
        rim_lo=P["steel"][2],
        rim_edge=P["coolwhite"][1],
        mode="wash",
    )

    # Drain filter hatch & rubber feet
    cv.box_outline(23, 26, 26, 28, P["coolwhite"][2])
    cv.hline(x0 + 1, x1 - 1, 29, P["coolwhite"][1])
    cv.rect(5, 29, 7, 30, P["kuro"][1])
    cv.rect(24, 29, 26, 30, P["kuro"][1])
    return cv.save("mo2k-c02-washer-front-load")


# 3. mo2k-c02-dryer-heatpump (2x2 = 32x32, Class A)
def gen_dryer_heatpump() -> Path:
    cv = Canvas(2, 2)
    x0, x1 = 3, 28

    # Ground shadow
    cv.rect(x0 + 2, 30, x1 + 2, 31, P["pavement"][1])
    cv.rect(x1 + 1, 27, x1 + 2, 30, P["pavement"][1])

    # 6px brushed matte-silver top plane (y=4..9) + 1px front lip (y=10) + 1px eave shadow (y=11)
    cv.hline(x0, x1, 4, P["steel"][0])
    cv.rect(x0 + 1, 5, x1 - 1, 9, P["steel"][5])
    cv.rect(x0 + 1, 5, 12, 8, P["steel"][6])
    cv.rect(21, 5, x1 - 1, 9, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, 10, P["white"][5])
    cv.hline(x0 + 1, x1 - 1, 11, P["steel"][1])

    # Woven laundry basket with folded pastel towels resting on right-center of top plane (x=13..25, y=1..8)
    cv.hline(14, 26, 9, P["steel"][2])
    cv.rect(13, 5, 25, 8, P["cedar"][4])
    cv.box_outline(13, 5, 25, 8, P["cedar"][1])
    cv.hline(14, 24, 5, P["cedar"][6])
    for bx in range(14, 25):
        for by in (6, 7):
            cv.set(bx, by, P["cedar"][5] if (bx + by) % 2 == 0 else P["cedar"][3])
    # Lower coral-pink folded towel (y=3..4)
    cv.rect(14, 3, 24, 4, P["pink"][4])
    cv.hline(14, 23, 3, P["pink"][5])
    cv.hline(16, 23, 4, P["pink"][3])
    cv.vline(14, 3, 4, P["pink"][2])
    cv.vline(24, 3, 4, P["pink"][2])
    # Upper crisp cream towel (y=1..2)
    cv.rect(15, 1, 23, 2, P["cream"][6])
    cv.hline(15, 22, 2, P["cream"][4])
    cv.set(14, 2, P["cream"][2])
    cv.set(23, 1, P["cream"][3])

    # Brushed matte-silver front body (y=12..29)
    cv.rect(x0 + 1, 12, x1 - 1, 29, P["steel"][4])
    cv.rect(x0 + 1, 12, 9, 29, P["steel"][5])
    cv.vline(x0 + 1, 12, 29, P["steel"][6])
    cv.rect(22, 12, x1 - 1, 29, P["steel"][3])
    cv.vline(x1 - 1, 12, 29, P["steel"][2])
    cv.vline(x0, 4, 29, P["steel"][0])
    cv.vline(x1, 4, 29, P["steel"][0])

    # Control fascia (y=12..15)
    cv.box_outline(4, 12, 11, 15, P["steel"][2])
    cv.hline(6, 9, 13, P["steel"][6])
    cv.rect(14, 12, 16, 14, P["kuro"][1])
    cv.set(14, 12, P["white"][6])
    cv.set(15, 13, P["orange"][4])
    cv.set(16, 14, P["steel"][5])
    cv.rect(19, 12, 26, 14, P["kuro"][0])
    cv.set(20, 13, P["orange"][4])
    cv.set(21, 13, P["yellow"][5])
    cv.set(23, 13, P["white"][6])
    cv.set(25, 13, P["glass"][5])
    cv.hline(x0 + 1, x1 - 1, 16, P["steel"][2])

    # Dark tinted symmetric circular door (15.5, 22.5)
    draw_drum_door(
        cv, 15.5, 22.5, 6.1,
        rim_hi=P["kuro"][6],
        rim_mid=P["kuro"][4],
        rim_lo=P["kuro"][1],
        rim_edge=P["steel"][1],
        mode="dry_warm",
    )

    # Heat-pump lower louver vents (bottom-left) & feet
    for ly in (26, 28):
        cv.hline(5, 8, ly, P["steel"][1])
    cv.hline(x0 + 1, x1 - 1, 29, P["steel"][1])
    cv.rect(5, 29, 7, 30, P["kuro"][1])
    cv.rect(24, 29, 26, 30, P["kuro"][1])
    return cv.save("mo2k-c02-dryer-heatpump")


# 4. mo2k-c02-washer-top-load (2x2 = 32x32, Class A)
def gen_washer_top_load() -> Path:
    cv = Canvas(2, 2)
    x0, x1 = 3, 28

    # Ground shadow
    cv.rect(x0 + 2, 30, x1 + 2, 31, P["pavement"][1])
    cv.rect(x1 + 1, 27, x1 + 2, 30, P["pavement"][1])

    # Classic Korean top-loader raised rear control console (y=2..5)
    cv.hline(x0, x1, 2, P["coolwhite"][0])
    cv.rect(x0 + 1, 3, x1 - 1, 5, P["coolwhite"][4])
    cv.rect(5, 3, 26, 4, P["tile"][0])
    cv.set(7, 3, P["blue"][4])
    cv.set(9, 3, P["teal"][5])
    cv.set(11, 3, P["blue"][5])
    cv.rect(14, 3, 17, 4, P["kuro"][0])
    cv.set(15, 3, P["red"][4])
    cv.set(16, 4, P["red"][4])
    cv.set(20, 3, P["yellow"][4])
    cv.set(22, 3, P["pink"][4])
    cv.set(24, 4, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 5, P["coolwhite"][2])

    # 7px horizontal top deck with translucent smoked-glass top lid (y=6..11) + 1px front lip (y=12) + eave shadow (y=13)
    cv.rect(x0 + 1, 6, x1 - 1, 11, P["white"][5])
    cv.rect(22, 6, x1 - 1, 11, P["coolwhite"][4])

    # Smoked-glass soft-close top lid (x=6..25, y=6..10)
    cv.box_outline(6, 6, 25, 10, P["kuro"][2])
    cv.rect(7, 7, 24, 9, P["glass"][0])
    # Elliptical stainless inner tub rim + blue wash water visible through smoked glass
    cv.hline(10, 21, 7, P["steel"][3])
    cv.hline(9, 22, 8, P["tile"][2])
    cv.hline(11, 20, 9, P["blue"][2])
    # Crisp diagonal glass reflection streaks
    cv.line(8, 9, 12, 7, P["glass"][5])
    cv.line(9, 9, 13, 7, P["glass"][6])
    cv.line(16, 9, 19, 7, P["glass"][4])

    # Recessed front lid pull handle + crisp 1px front lip (y=12) + 1px eave shadow (y=13)
    cv.hline(12, 19, 11, P["coolwhite"][2])
    cv.hline(13, 18, 10, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, 12, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 13, P["coolwhite"][1])

    # Sculpted vertical front body (y=14..29)
    cv.rect(x0 + 1, 14, x1 - 1, 27, P["coolwhite"][5])
    cv.rect(x0 + 1, 14, 15, 27, P["white"][5])
    cv.vline(x0 + 1, 14, 28, P["white"][6])
    cv.rect(21, 14, x1 - 1, 27, P["coolwhite"][4])
    cv.vline(x1 - 1, 14, 28, P["coolwhite"][3])

    # Sculpted side recessed grooves, center badge & lower horizontal accent crease
    cv.vline(6, 15, 26, P["coolwhite"][4])
    cv.vline(7, 15, 26, P["white"][6])
    cv.vline(25, 15, 26, P["coolwhite"][3])
    cv.hline(14, 17, 15, P["tile"][4])
    cv.set(15, 15, P["white"][6])
    cv.hline(7, 24, 25, P["coolwhite"][4])

    # Lower recessed plinth kickplate & strictly vertical walls
    cv.hline(x0 + 1, x1 - 1, 27, P["coolwhite"][3])
    cv.hline(x0 + 1, x1 - 1, 28, P["coolwhite"][2])
    cv.hline(x0 + 1, x1 - 1, 29, P["kuro"][2])
    cv.vline(x0, 2, 29, P["coolwhite"][0])
    cv.vline(x1, 2, 29, P["coolwhite"][0])
    cv.rect(5, 29, 7, 30, P["kuro"][1])
    cv.rect(24, 29, 26, 30, P["kuro"][1])
    return cv.save("mo2k-c02-washer-top-load")


# 5. mo2k-c02-styler-clothing (2x3 = 32x48, Class A)
def gen_styler_clothing() -> Path:
    cv = Canvas(2, 3)
    x0, x1 = 6, 25  # Tall couture 20px-wide Korean Styler monolith

    # Ground shadow
    cv.rect(x0 + 2, 46, x1 + 3, 47, P["pavement"][1])
    cv.rect(x1 + 1, 42, x1 + 2, 46, P["pavement"][1])

    # 6px horizontal dark champagne-bronze top plane (y=2..6) + 1px front lip (y=7) + 1px eave shadow (y=8)
    cv.hline(x0, x1, 2, P["darkwood"][0])
    cv.rect(x0 + 1, 3, x1 - 1, 6, P["stone"][2])
    cv.rect(x0 + 1, 3, 15, 5, P["earth"][2])
    cv.hline(x0 + 2, x1 - 2, 4, P["stone"][1])
    cv.hline(x0 + 1, x1 - 1, 7, P["cream"][3])
    cv.hline(19, x1 - 1, 7, P["stone"][4])
    cv.hline(x0 + 1, x1 - 1, 8, P["darkwood"][0])

    # Smooth single-sweep luxury mirror-bronze tinted glass door (y=9..44)
    # Uses one calm architectural mirror sheen + thin secondary glint (no zebra stripes!)
    for y in range(9, 45):
        for x in range(x0 + 1, x1):
            sheen = x * 1.35 + y * 0.48
            if 26.5 <= sheen <= 28.4:
                c = P["cream"][4]                   # primary champagne mirror highlight
            elif 24.0 <= sheen < 26.5 or 28.4 < sheen <= 30.8:
                c = P["earth"][3]                   # warm bronze mirror glow
            elif 33.0 <= sheen <= 34.3:
                c = P["stone"][4]                   # thin secondary mirror glint
            elif 20.5 <= sheen < 24.0 or 30.8 < sheen <= 37.5:
                c = P["soil"][2]                    # rich mid-bronze tint
            elif x >= 21:
                c = P["darkwood"][1]                # deep bronze right falloff
            else:
                c = P["darkwood"][2] if y < 30 else P["soil"][1]
            cv.set(x, y, c)

    # Metallic champagne door edge bevels & strictly vertical walls
    cv.vline(x0 + 1, 9, 44, P["earth"][4])
    cv.vline(x1 - 1, 9, 44, P["darkwood"][1])
    cv.vline(x0, 2, 45, P["darkwood"][0])
    cv.vline(x1, 2, 45, P["darkwood"][0])

    # Left recessed vertical pocket handle slot (x=8..9, y=18..31)
    cv.vline(8, 18, 31, P["darkwood"][0])
    cv.vline(9, 18, 31, P["cream"][4])

    # Flush vertical glowing touch bar integrated directly in the mirror glass (x=15..17, y=14..27)
    # Subtle dark glass halo 1px around icons so they read crisply
    for gy in range(14, 28):
        for gx in range(14, 18):
            cv.set(gx, gy, P["darkwood"][1])
    # Glowing coat-hanger steam icon (y=15..16)
    cv.set(15, 15, P["cream"][6])
    cv.set(16, 15, P["cream"][6])
    cv.hline(14, 17, 16, P["yellow"][4])
    # Glowing white/cyan vertical touch indicator strip (y=18..26)
    cv.set(15, 18, P["white"][6])
    cv.set(16, 18, P["glass"][6])
    cv.set(15, 20, P["white"][6])
    cv.set(16, 20, P["cream"][5])
    cv.vline(15, 22, 24, P["cream"][6])
    cv.set(16, 23, P["teal"][5])
    cv.set(15, 26, P["yellow"][5])

    # Lower portable water-tank compartment seam (y=38) & plinth base
    cv.hline(x0 + 1, x1 - 1, 38, P["darkwood"][0])
    cv.hline(x0 + 2, x1 - 2, 39, P["earth"][3])
    cv.hline(x0 + 1, x1 - 1, 45, P["kuro"][0])
    cv.hline(14, 17, 46, P["cream"][4])
    cv.rect(8, 45, 10, 46, P["kuro"][1])
    cv.rect(21, 45, 23, 46, P["kuro"][1])
    return cv.save("mo2k-c02-styler-clothing")


# 6. mo2k-c02-laundry-counter-cab (3x2 = 48x32, Class A)
def gen_laundry_counter_cab() -> Path:
    cv = Canvas(3, 2)

    # Ground shadow
    cv.rect(3, 30, 46, 31, P["pavement"][1])
    cv.rect(45, 26, 46, 30, P["pavement"][1])

    # --- Warm Oak Folding Countertop (x=1..45, y=7..14: 6px top + 1px front lip + 1px thickness + eave shadow) ---
    cv.hline(1, 45, 7, P["cedar"][1])
    cv.rect(2, 8, 44, 12, P["cedar"][5])
    cv.rect(2, 8, 22, 10, P["cedar"][6])
    cv.hline(3, 20, 9, P["cedar"][4])
    cv.hline(24, 43, 11, P["cedar"][4])
    cv.hline(2, 44, 13, P["cream"][5])
    cv.hline(2, 44, 14, P["cedar"][3])
    cv.vline(1, 7, 14, P["cedar"][0])
    cv.vline(45, 7, 14, P["cedar"][0])

    # 1) Left Tall Stack of 3 Folded Pastel Bath Towels (x=4..11, y=2..11)
    cv.hline(5, 12, 12, P["cedar"][3])
    cv.rect(4, 9, 11, 11, P["blue"][4])
    cv.hline(4, 11, 9, P["blue"][5])
    cv.hline(5, 10, 10, P["blue"][3])
    cv.vline(4, 9, 11, P["blue"][2])
    cv.vline(11, 9, 11, P["blue"][2])
    cv.rect(4, 6, 11, 8, P["pink"][4])
    cv.hline(4, 11, 6, P["pink"][5])
    cv.hline(5, 10, 7, P["pink"][3])
    cv.vline(4, 6, 8, P["pink"][2])
    cv.vline(11, 6, 8, P["pink"][2])
    cv.rect(5, 2, 10, 3, P["cream"][6])
    cv.rect(4, 3, 11, 5, P["cream"][5])
    cv.hline(5, 10, 4, P["cream"][3])
    cv.vline(4, 3, 5, P["cream"][2])
    cv.vline(11, 3, 5, P["cream"][2])

    # 2) Second Stack of 2 Sage-Mint Towels (x=13..19, y=5..11)
    cv.hline(14, 20, 12, P["cedar"][3])
    cv.rect(13, 9, 19, 11, P["teal"][4])
    cv.hline(13, 19, 9, P["teal"][5])
    cv.hline(14, 18, 10, P["teal"][2])
    cv.vline(13, 9, 11, P["teal"][1])
    cv.vline(19, 9, 11, P["teal"][1])
    cv.rect(14, 5, 18, 6, P["white"][6])
    cv.rect(13, 6, 19, 8, P["white"][5])
    cv.hline(14, 18, 7, P["coolwhite"][3])
    cv.vline(13, 6, 8, P["coolwhite"][1])
    cv.vline(19, 6, 8, P["coolwhite"][1])

    # 3) Center Small Straw Basket with Laundry Pods (x=22..27, y=6..11)
    cv.hline(23, 28, 12, P["cedar"][3])
    cv.rect(22, 7, 27, 11, P["straw"][3])
    cv.box_outline(22, 7, 27, 11, P["wood"][2])
    cv.hline(23, 26, 7, P["straw"][5])
    cv.set(23, 6, P["white"][6])
    cv.set(24, 6, P["teal"][5])
    cv.set(25, 6, P["orange"][4])
    cv.set(26, 6, P["white"][5])

    # 4) Blue Liquid Detergent Jug with Molded Handle & Measuring Cap (x=31..36, y=2..11)
    cv.hline(32, 37, 12, P["cedar"][3])
    cv.rect(32, 2, 34, 3, P["orange"][4])
    cv.set(32, 2, P["orange"][5])
    cv.rect(31, 4, 36, 11, P["blue"][4])
    cv.vline(31, 4, 11, P["blue"][1])
    cv.vline(36, 5, 11, P["blue"][1])
    cv.hline(31, 35, 4, P["blue"][5])
    cv.vline(32, 5, 10, P["blue"][5])
    cv.set(35, 6, P["cedar"][5])
    cv.set(35, 7, P["cedar"][5])
    cv.rect(32, 7, 34, 9, P["white"][6])
    cv.set(33, 8, P["yellow"][4])
    cv.hline(31, 36, 11, P["blue"][1])

    # 5) Pastel Pink Fabric Softener Bottle (x=38..42, y=4..11)
    cv.hline(39, 43, 12, P["cedar"][3])
    cv.rect(39, 4, 41, 5, P["white"][6])
    cv.rect(38, 6, 42, 11, P["pink"][4])
    cv.vline(38, 6, 11, P["pink"][1])
    cv.vline(42, 6, 11, P["pink"][1])
    cv.vline(39, 6, 10, P["pink"][5])
    cv.rect(39, 8, 41, 9, P["white"][6])
    cv.set(40, 8, P["pink"][3])
    cv.hline(38, 42, 11, P["pink"][1])

    # --- Lower White Shaker Cabinets & Drawers (x=2..44, y=15..30) ---
    cv.hline(2, 44, 15, P["coolwhite"][1])
    cv.rect(3, 16, 43, 28, P["white"][5])
    cv.vline(2, 15, 29, P["coolwhite"][0])
    cv.vline(44, 15, 29, P["coolwhite"][0])

    for dx0, dx1, hx in ((4, 16, 14), (17, 29, 19)):
        cv.box_outline(dx0, 16, dx1, 28, P["coolwhite"][3])
        cv.rect(dx0 + 2, 18, dx1 - 2, 26, P["coolwhite"][5])
        cv.hline(dx0 + 2, dx1 - 2, 18, P["coolwhite"][3])
        cv.vline(dx0 + 2, 18, 26, P["coolwhite"][3])
        cv.hline(dx0 + 2, dx1 - 2, 26, P["white"][6])
        cv.vline(hx, 20, 23, P["steel"][3])
        cv.set(hx, 20, P["steel"][6])

    for dy0, dy1 in ((16, 21), (22, 28)):
        cv.box_outline(30, dy0, 42, dy1, P["coolwhite"][3])
        cv.rect(32, dy0 + 1, 40, dy1 - 1, P["coolwhite"][5])
        cv.hline(32, 40, dy0 + 1, P["coolwhite"][3])
        hy = (dy0 + dy1) // 2
        cv.hline(35, 38, hy, P["steel"][3])
        cv.set(35, hy, P["steel"][6])

    cv.rect(3, 29, 43, 30, P["kuro"][1])
    cv.hline(3, 43, 29, P["kuro"][0])
    return cv.save("mo2k-c02-laundry-counter-cab")


# 7. mo2k-c02-boiler-wall-kr (1x2 = 16x32, Class A)
def gen_boiler_wall_kr() -> Path:
    cv = Canvas(1, 2)
    x0, x1 = 2, 13

    # Subtle wall drop shadow on right
    cv.vline(14, 6, 23, P["pavement"][2])

    # 5px horizontal top plane (y=4..7) + 1px front lip (y=8) + 1px eave shadow (y=9)
    cv.hline(x0, x1, 4, P["coolwhite"][0])
    cv.rect(x0 + 1, 5, x1 - 1, 7, P["white"][5])
    cv.rect(x0 + 1, 5, 7, 7, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 8, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 9, P["coolwhite"][2])

    # Top stainless coaxial exhaust flue duct (x=6..9, y=0..6)
    cv.rect(5, 5, 10, 6, P["kuro"][2])
    cv.hline(6, 9, 6, P["steel"][3])
    for y in range(0, 6):
        cv.set(6, y, P["steel"][1])
        cv.set(7, y, P["white"][6] if y > 0 else P["steel"][5])
        cv.set(8, y, P["steel"][4])
        cv.set(9, y, P["steel"][1])
    cv.hline(6, 9, 0, P["steel"][2])

    # White rectangular boiler front body (y=10..22)
    cv.rect(x0 + 1, 10, x1 - 1, 21, P["white"][5])
    cv.vline(x0 + 1, 10, 21, P["white"][6])
    cv.vline(x1 - 1, 10, 21, P["coolwhite"][4])
    cv.vline(x0, 4, 22, P["coolwhite"][0])
    cv.vline(x1, 4, 22, P["coolwhite"][0])
    cv.hline(x0, x1, 22, P["coolwhite"][0])

    # Brand stripe & orange combustion status flame LED
    cv.hline(4, 6, 11, P["blue"][4])
    cv.set(10, 11, P["orange"][4])
    cv.set(11, 11, P["yellow"][4])

    # Digital temperature controller & backlit LCD (x=4..11, y=13..18)
    # Asymmetric digital readout + dial so it reads strictly as an appliance controller (zero face pareidolia!)
    cv.rect(4, 13, 11, 18, P["kuro"][1])
    cv.rect(5, 14, 8, 16, P["teal"][5])             # left backlit LCD window
    cv.hline(6, 7, 15, P["teal"][2])                # temperature readout bar
    cv.set(5, 14, P["glass"][6])                    # LCD corner glint
    cv.rect(9, 14, 10, 15, P["steel"][5])           # right mini temp rotary dial
    cv.set(9, 14, P["white"][6])
    cv.set(5, 17, P["orange"][4])                   # power button
    cv.set(7, 17, P["white"][6])
    cv.set(9, 17, P["teal"][4])

    # Small round water pressure gauge (bottom-right of casing)
    cv.rect(9, 19, 11, 20, P["steel"][3])
    cv.set(10, 19, P["white"][6])

    # Copper & insulated water/gas pipes underneath (y=23..30)
    cv.rect(3, 23, 12, 24, P["pavement"][1])
    for y in range(23, 31):
        cv.set(3, y, P["cha"][1])
        cv.set(4, y, P["orange"][4])
        cv.set(6, y, P["steel"][5])
        cv.set(7, y, P["steel"][2])
        cv.set(9, y, P["orange"][4])
        cv.set(10, y, P["cha"][2])
        cv.set(11, y, P["orange"][3])
        cv.set(12, y, P["cha"][1])

    for px in (4, 6, 9, 11):
        cv.set(px, 24, P["yellow"][4])
    cv.hline(3, 5, 26, P["red"][3])
    cv.hline(6, 7, 27, P["blue"][4])
    cv.hline(8, 10, 26, P["yellow"][4])
    cv.set(9, 25, P["yellow"][5])
    return cv.save("mo2k-c02-boiler-wall-kr")


# 8. mo2k-c02-shoe-dryer-cab (1x2 = 16x32, Class A)
def gen_shoe_dryer_cab() -> Path:
    cv = Canvas(1, 2)
    x0, x1 = 2, 13

    # Ground shadow
    cv.rect(3, 30, 14, 31, P["pavement"][1])
    cv.vline(14, 27, 30, P["pavement"][1])

    # 5px horizontal matte-white top plane (y=2..5) + 1px front lip (y=6) + 1px eave shadow (y=7)
    cv.hline(x0, x1, 2, P["coolwhite"][0])
    cv.rect(x0 + 1, 3, x1 - 1, 5, P["white"][5])
    cv.rect(x0 + 1, 3, 8, 4, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 6, P["white"][6])
    cv.hline(x0 + 1, x1 - 1, 7, P["coolwhite"][2])

    # Matte-white cabinet frame & strictly vertical walls (y=8..29)
    cv.rect(x0 + 1, 8, x1 - 1, 28, P["white"][5])
    cv.vline(x0 + 1, 8, 28, P["white"][6])
    cv.vline(x1 - 1, 8, 28, P["coolwhite"][4])
    cv.vline(x0, 2, 29, P["coolwhite"][0])
    cv.vline(x1, 2, 29, P["coolwhite"][0])

    # Top dark UV sterilize touch strip (y=8..9)
    cv.rect(3, 8, 12, 9, P["kuro"][0])
    cv.set(5, 8, P["glass"][5])
    cv.set(6, 8, P["teal"][5])
    cv.set(7, 8, P["glass"][6])
    cv.set(10, 8, P["white"][6])

    # Tinted UV-lit glass front window (x=4..11, y=11..26)
    cv.box_outline(4, 11, 11, 26, P["kuro"][2])
    cv.rect(5, 12, 10, 25, P["navy"][0])
    cv.hline(5, 10, 12, P["glass"][5])
    cv.hline(5, 10, 19, P["glass"][4])

    # Upper shelf (y=17) with sporty crimson-red & white sneakers
    cv.hline(5, 10, 17, P["steel"][4])
    for sx in (5, 8):
        cv.rect(sx, 14, sx + 1, 15, P["red"][4])
        cv.set(sx + 1, 14, P["white"][6])
        cv.hline(sx, sx + 1, 16, P["white"][6])

    # Lower shelf (y=24) with sky-blue & white sneakers
    cv.hline(5, 10, 24, P["steel"][4])
    for sx in (5, 8):
        cv.rect(sx, 21, sx + 1, 22, P["blue"][4])
        cv.set(sx + 1, 21, P["white"][6])
        cv.hline(sx, sx + 1, 23, P["white"][6])

    # Glass pane glint + recessed side handle
    cv.set(5, 13, P["glass"][6])
    cv.set(6, 13, P["glass"][5])
    cv.set(5, 20, P["glass"][5])
    cv.vline(12, 16, 19, P["steel"][3])

    cv.hline(x0 + 1, x1 - 1, 29, P["kuro"][1])
    cv.set(4, 30, P["kuro"][2])
    cv.set(11, 30, P["kuro"][2])
    return cv.save("mo2k-c02-shoe-dryer-cab")


# 9. mo2k-c02-steamer-garment (1x2 = 16x32, Class C)
def gen_steamer_garment() -> Path:
    cv = Canvas(1, 2)

    # Ground contact shadow & wide wheeled base (y=29..31)
    cv.rect(3, 30, 12, 31, P["pavement"][1])
    cv.hline(4, 11, 29, P["pavement"][0])
    cv.rect(3, 28, 4, 29, P["kuro"][1])             # left caster wheel
    cv.rect(11, 28, 12, 29, P["kuro"][1])           # right caster wheel

    # Compact sculpted steamer base unit (x=4..11, y=24..28) with 3/4 elliptical top
    cv.hline(5, 10, 24, P["cream"][6])
    cv.rect(4, 25, 11, 28, P["cream"][4])
    cv.vline(4, 25, 27, P["cream"][2])
    cv.vline(11, 25, 27, P["cream"][1])
    cv.hline(4, 11, 28, P["kuro"][2])
    cv.set(5, 25, P["cream"][6])
    cv.rect(6, 26, 9, 27, P["glass"][4])
    cv.hline(6, 8, 26, P["glass"][6])
    cv.set(5, 27, P["orange"][4])

    # Slender upright telescopic silver pole (x=7..8, y=3..24)
    for y in range(3, 25):
        cv.set(7, y, P["steel"][6])
        cv.set(8, y, P["steel"][3])

    # Integrated top garment hanger (y=4..5)
    cv.hline(5, 10, 4, P["steel"][4])
    cv.set(4, 5, P["steel"][3])
    cv.set(11, 5, P["steel"][3])

    # Hanging crisp sky-blue collared dress shirt (y=5..18)
    cv.rect(4, 6, 10, 17, P["blue"][4])
    cv.rect(4, 6, 6, 16, P["blue"][5])
    cv.vline(9, 7, 17, P["blue"][3])
    cv.vline(4, 6, 17, P["blue"][1])
    cv.vline(10, 6, 17, P["blue"][1])
    cv.hline(4, 10, 18, P["blue"][1])
    # Left sleeve (x=2..3, y=6..13)
    cv.rect(2, 7, 3, 13, P["blue"][5])
    cv.vline(2, 7, 13, P["blue"][1])
    cv.set(3, 6, P["blue"][1])
    cv.set(3, 14, P["blue"][1])
    # Right sleeve (x=11..12, y=6..12)
    cv.rect(11, 7, 12, 12, P["blue"][3])
    cv.vline(12, 7, 12, P["blue"][1])
    cv.set(11, 6, P["blue"][1])
    # Collar & button placket
    cv.set(6, 5, P["blue"][5])
    cv.set(9, 5, P["blue"][4])
    cv.rect(7, 5, 8, 6, P["white"][6])
    cv.vline(7, 7, 17, P["blue"][3])
    for by in (9, 12, 15):
        cv.set(7, by, P["white"][6])

    # Flexible braided steam hose looping visibly from base right (10, 24) up to nozzle (11..13, 10..12)
    hose_pts = [(10, 24), (12, 23), (13, 20), (13, 16), (12, 13)]
    for i in range(len(hose_pts) - 1):
        cv.line(hose_pts[i][0], hose_pts[i][1], hose_pts[i + 1][0], hose_pts[i + 1][1], P["steel"][3])
    cv.vline(14, 16, 21, P["kuro"][1])              # dark outer shadow on braided hose

    # Handheld steamer nozzle head at (11..13, 10..12)
    cv.rect(11, 10, 13, 12, P["white"][5])
    cv.set(11, 10, P["white"][6])
    cv.set(13, 12, P["coolwhite"][2])
    cv.set(11, 11, P["steel"][4])

    # Gentle white binary-alpha steam puff rising above nozzle (x=11..15, y=1..8)
    cv.set(12, 8, P["coolwhite"][4])
    cv.set(13, 8, P["white"][6])
    cv.hline(12, 14, 7, P["white"][6])
    cv.rect(11, 5, 14, 6, P["white"][5])
    cv.hline(12, 14, 4, P["white"][6])
    cv.set(11, 5, P["white"][6])
    cv.set(15, 5, P["coolwhite"][4])
    cv.set(14, 6, P["coolwhite"][3])
    cv.hline(13, 14, 2, P["white"][5])
    cv.set(13, 1, P["white"][6])
    cv.set(14, 1, P["coolwhite"][5])
    return cv.save("mo2k-c02-steamer-garment")


# 10. mo2k-c02-ironing-board-set (2x2 = 32x32, Class C)
def gen_ironing_board_set() -> Path:
    cv = Canvas(2, 2)

    # Ground contact shadow anchoring front/rear X-frame foot depth (y=27..30)
    cv.hline(7, 25, 29, P["pavement"][1])
    cv.hline(8, 24, 30, P["pavement"][0])
    cv.hline(9, 12, 27, P["pavement"][2])
    cv.hline(20, 23, 27, P["pavement"][2])

    # --- Slim X-Frame Metal Legs (Class C: rear struts higher & darker, front struts lower & brighter) ---
    cv.line(10, 15, 21, 27, P["steel"][2])
    cv.line(21, 15, 10, 27, P["steel"][2])
    cv.rect(9, 26, 10, 27, P["kuro"][1])
    cv.rect(21, 26, 22, 27, P["kuro"][1])

    cv.line(8, 15, 23, 29, P["steel"][1])
    cv.line(8, 14, 23, 28, P["steel"][5])
    cv.line(23, 15, 8, 29, P["steel"][1])
    cv.line(23, 14, 8, 28, P["steel"][5])
    cv.rect(15, 21, 16, 22, P["white"][6])
    cv.rect(7, 28, 9, 29, P["kuro"][0])
    cv.set(8, 28, P["kuro"][3])
    cv.rect(22, 28, 24, 29, P["kuro"][0])
    cv.set(23, 28, P["kuro"][3])

    # --- Metal Wire Iron-Rest Tray on Right End (x=23..30, y=10..15) ---
    cv.box_outline(23, 10, 30, 14, P["steel"][3])
    cv.hline(24, 29, 10, P["steel"][5])
    cv.hline(24, 30, 15, P["steel"][1])
    cv.hline(24, 29, 12, P["steel"][4])

    # --- Padded Striped Ironing Board Top (x=2..23, y=9..15) ---
    for x in range(2, 24):
        if x == 2:
            y_top, y_bot = 11, 13
        elif x in (3, 4):
            y_top, y_bot = 10, 13
        elif x in (5, 6):
            y_top, y_bot = 10, 14
        else:
            y_top, y_bot = 9, 14

        is_blue = ((x - 2) // 3) % 2 == 1
        c_edge = P["blue"][1] if is_blue else P["coolwhite"][1]
        c_top = P["blue"][5] if is_blue else P["cream"][6]
        c_lip = P["blue"][3] if is_blue else P["cream"][4]

        cv.set(x, y_top, c_edge)
        for y in range(y_top + 1, y_bot):
            cv.set(x, y, c_top)
        cv.set(x, y_bot, c_lip)
        if x >= 5:
            cv.set(x, y_bot + 1, P["steel"][1])

    cv.vline(1, 11, 13, P["coolwhite"][1])
    cv.vline(23, 9, 14, P["coolwhite"][1])

    # --- Sculpted Cordless Steam Iron Resting on End on Cradle (x=24..29, y=3..13) ---
    # Angled pointed silver soleplate on left side (x=24..25) + teal tank + arched white handle loop on right
    cv.set(25, 3, P["white"][6])                    # pointed soleplate nose tip
    cv.vline(24, 5, 12, P["steel"][2])
    cv.vline(25, 4, 12, P["steel"][6])              # gleaming soleplate edge
    # Teal translucent water tank body (x=26..27, y=4..12)
    cv.vline(26, 4, 12, P["teal"][5])
    cv.vline(27, 5, 12, P["teal"][3])
    cv.set(26, 8, P["glass"][6])                    # water level glint
    # Arched white ergonomic handle on right (x=28..29, y=5..12)
    cv.set(27, 4, P["white"][6])
    cv.set(28, 5, P["white"][6])
    cv.vline(29, 6, 11, P["white"][5])
    cv.set(28, 11, P["white"][6])
    cv.vline(28, 7, 10, P["kuro"][0])               # open handle grip hole!
    # Dark charging/heel base sitting squarely in wire cradle
    cv.hline(24, 29, 13, P["kuro"][1])
    cv.set(29, 12, P["kuro"][2])
    # Crisp white steam puffs rising off soleplate tip
    cv.hline(22, 23, 3, P["white"][6])
    cv.set(23, 2, P["coolwhite"][5])
    cv.set(21, 1, P["white"][5])
    return cv.save("mo2k-c02-ironing-board-set")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 5x2 4x nearest-neighbor contact sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 220, 224
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, sp in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(46, 52, 66, 255),
            outline=(76, 86, 106, 255),
        )
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        short = sp.stem.replace("mo2k-c02-", "")
        draw.text((x0 + 8, y0 + 5), f"{idx + 1}. {short} ({w}x{h})", fill=(232, 238, 248, 255))
        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 22 + ((cell_h - 28) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))
    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_washer_tower_kr,
        gen_washer_front_load,
        gen_dryer_heatpump,
        gen_washer_top_load,
        gen_styler_clothing,
        gen_laundry_counter_cab,
        gen_boiler_wall_kr,
        gen_shoe_dryer_cab,
        gen_steamer_garment,
        gen_ironing_board_set,
    ]
    paths = [fn() for fn in generators]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview sheet: {preview}")


if __name__ == "__main__":
    main()
