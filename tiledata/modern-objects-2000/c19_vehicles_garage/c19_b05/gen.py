#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c19_b05
시내버스·마을버스·고속버스·중장비 트럭 (bus-side 6x2/7x3 & bus-nose 2x4) 10종
Blank-slate 1-Pass object-gen-v2 pixel art generator.

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Rules:
  - 100% fable-city.json RGB lock (pv = 0)
  - Binary alpha 0 or 255 only (av = 0)
  - Zero #000000 pure-black pixels (0px)
  - Authentic 3/4 top-down projection (deep roof decks, panoramic diagonal-glint
    windows, material-colored outlines, multi-axle wheel wells & opaque cast shadows)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked pixel art canvas with binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (c[0], c[1], c[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ---------------------------------------------------------------------------
# Shared Urban Commercial Vehicle Helpers
# ---------------------------------------------------------------------------

def draw_ground_shadow_side(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Opaque 3/4 bottom-right ground shadow under a side-view vehicle."""
    sh_outer = P["asphalt"][0]
    sh_inner = P["kuro"][0]
    cv.hline(x0 + 2, x1 + 1, y_base, sh_outer)
    cv.hline(x0 + 1, x1 + 2, y_base + 1, sh_inner)
    cv.hline(x0 + 3, x1 + 1, y_base + 2, sh_outer)


def draw_heavy_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int = 4,
    rim_style: str = "bus",
) -> None:
    """Draw wheel arch cutout + chunky commercial tire + metallic multi-lug hub."""
    arch_c = P["kuro"][0]
    tire_dark = P["kuro"][1]
    tire_mid = P["kuro"][2]
    tire_hi = P["asphalt"][2]

    # Wheel well arch (1px larger semicircle on top)
    ar = r + 1
    for dy in range(-ar, 2):
        for dx in range(-ar, ar + 1):
            if dx * dx + dy * dy <= ar * ar + 1:
                cv.set(cx + dx, cy + dy, arch_c)

    # Tire disc
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r * r + (1 if r == 4 else 2):
                if dy < -r + 2 and dx < 1:
                    col = tire_hi
                elif dy >= r - 1 or dx >= r - 1:
                    col = arch_c
                else:
                    col = tire_mid if (dx + dy) < 0 else tire_dark
                cv.set(cx + dx, cy + dy, col)

    # Rim / Hub
    if r <= 4:
        # 5x5 hub area inside r=4 tire
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if rim_style == "yellow_heavy":
                    col = P["yellow"][4] if (dx + dy) <= 0 else P["yellow"][2]
                elif rim_style == "alloy":
                    col = P["steel"][6] if (dx + dy) < 0 else P["steel"][4]
                else:
                    col = P["steel"][5] if (dx + dy) <= 0 else P["steel"][3]
                cv.set(cx + dx, cy + dy, col)
        # Center lug cap & lug holes
        cv.set(cx, cy, P["kuro"][1] if rim_style != "yellow_heavy" else P["steel"][1])
        if rim_style == "alloy":
            cv.set(cx - 1, cy - 1, P["white"][6])
    else:
        # r = 5 large 7x3 coach/semi/2fl wheel
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 9:
                    if rim_style == "alloy":
                        col = P["steel"][6] if (dx + dy) < 0 else P["steel"][4]
                    else:
                        col = P["steel"][5] if (dx + dy) <= 0 else P["steel"][3]
                    cv.set(cx + dx, cy + dy, col)
        # Lug ring & center hub
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            cv.set(cx + dx, cy + dy, P["steel"][2])
        cv.rect(cx - 1, cy - 1, cx, cy, P["steel"][1])
        cv.set(cx - 1, cy - 1, P["white"][6])


def draw_window_pane(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    glint_offset: int = 2,
    curtain_ramp: str | None = None,
    seat_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Panoramic tinted glass pane with diagonal specular sky reflections."""
    if x1 < x0 or y1 < y0:
        return
    h = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        ry = y - y0
        if ry == 0:
            base = P["glass"][0]
        elif ry < h // 2:
            base = P["glass"][1]
        else:
            base = P["glass"][2]
        cv.hline(x0, x1, y, base)

    # Optional subtle interior seat headrests near bottom of window
    if seat_col is not None and (x1 - x0) >= 5 and h >= 5:
        for sx in range(x0 + 2, x1 - 1, 4):
            cv.rect(sx, y1 - 1, min(sx + 1, x1 - 1), y1, seat_col)

    # Crisp diagonal light glints (top-right to bottom-left slope dx + dy == const)
    w = x1 - x0 + 1
    k1 = glint_offset + (h - 1)
    for y in range(y0 + 1, y1 + 1):
        ry = y - y0
        gx = x0 + (k1 - ry)
        if x0 <= gx <= x1:
            cv.set(gx, y, P["glass"][5])
        if x0 <= gx + 1 <= x1:
            cv.set(gx + 1, y, P["glass"][6] if ry <= h // 2 else P["glass"][4])
        if w >= 10:
            gx2 = gx + 4
            if x0 <= gx2 <= x1:
                cv.set(gx2, y, P["glass"][4])

    # Optional luxury coach pleated curtains at pillar edges
    if curtain_ramp is not None and w >= 6:
        cr = P[curtain_ramp]
        for y in range(y0 + 1, y1):
            ry = y - y0
            w_curt = 2 if ry < h - 2 else 1
            for dx in range(w_curt):
                cv.set(x0 + dx, y, cr[4] if dx == 0 else cr[3])
                cv.set(x1 - dx, y, cr[3] if dx == 0 else cr[4])


def draw_roof_ac_pod(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fans: int = 2,
    shadow_col: tuple[int, int, int, int] | None = None,
) -> None:
    """3/4 rooftop AC condenser housing with dark intake fan grilles."""
    if shadow_col is not None:
        cv.hline(x0 + 1, x1 + 1, y1 + 1, shadow_col)
        cv.vline(x1 + 1, y0 + 1, y1 + 1, shadow_col)
    cv.rect(x0, y0, x1, y1, P["coolwhite"][4])
    cv.hline(x0, x1, y0, P["white"][6])
    cv.vline(x0, y0, y1, P["white"][6])
    cv.hline(x0, x1, y1, P["coolwhite"][2])
    cv.vline(x1, y0, y1, P["coolwhite"][2])

    # Fan grilles
    inner_w = x1 - x0 - 3
    if fans >= 1 and inner_w >= 4 and (y1 - y0) >= 3:
        step = max(4, inner_w // fans)
        for i in range(fans):
            fx0 = x0 + 2 + i * step
            fx1 = min(x1 - 2, fx0 + step - 2)
            if fx1 >= fx0 + 1:
                cv.rect(fx0, y0 + 1, fx1, y1 - 1, P["steel"][1])
                for fx in range(fx0, fx1 + 1, 2):
                    cv.set(fx, y0 + 1, P["steel"][3])


def draw_led_route_box(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Glowing amber route number LED box on side/front of Korean transit buses."""
    cv.rect(x0, y0, x1, y1, P["kuro"][0])
    for x in range(x0 + 1, x1):
        if (x - x0) % 2 == 1:
            cv.set(x, y0 + 1, P["yellow"][5] if (x % 3 == 0) else P["orange"][4])
            if y1 - y0 >= 2:
                cv.set(x, y1 - 1, P["orange"][4])


# ---------------------------------------------------------------------------
# 1. mo2k-c19-bus-seoul-blue-s (6x2 = 96x32, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_bus_seoul_blue_s() -> Image.Image:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 91, 28)

    b = P["blue"]
    cw = P["coolwhite"]

    # Main bus body silhouette (x=3..91, y=3..26) - strict orthogonal 3/4 roof + front windshield rake
    # 3/4 Roof Deck (y=3..9: 7px deep!)
    cv.hline(5, 87, 3, b[1])  # back roof outline
    cv.rect(4, 4, 88, 9, cw[4])  # coolwhite inner roof deck
    cv.hline(5, 87, 4, cw[5])
    # Roof transverse ribs
    for rx in range(12, 84, 12):
        cv.vline(rx, 4, 8, cw[3])
    # Royal-blue cant-rails framing the roof slab
    cv.hline(4, 89, 8, b[4])
    cv.hline(4, 89, 9, b[5])  # bright front roof brow highlight!
    cv.hline(4, 90, 10, b[1])  # eave shadow line

    # CNG & AC Pods on 3/4 roof
    draw_roof_ac_pod(cv, 28, 2, 54, 6, fans=3, shadow_col=cw[2])
    # CNG tank cover pod toward rear-mid
    cv.rect(57, 3, 73, 6, cw[5])
    cv.hline(57, 73, 3, P["white"][6])
    cv.hline(57, 73, 6, cw[2])
    cv.vline(65, 3, 6, cw[3])
    # Emergency roof hatch near rear
    cv.box(14, 4, 20, 7, cw[2], P["white"][5])

    # Window & Door Band (y=11..18) + Front pillar rake (x=89..91)
    cv.rect(3, 11, 90, 18, P["kuro"][0])
    cv.set(90, 11, TRANSPARENT)  # gentle front top curve
    cv.rect(3, 19, 91, 26, b[3])  # lower royal-blue body

    # Material-colored outlines (blue[0], NEVER #000000)
    cv.vline(3, 5, 26, b[0])
    cv.set(4, 4, b[0])
    cv.vline(91, 13, 26, b[0])
    cv.set(90, 11, b[0])
    cv.set(90, 12, b[0])
    cv.hline(4, 90, 26, b[0])

    # Lower body royal-blue shading & Seoul silver transit band
    cv.hline(4, 90, 19, b[5])  # crisp beltline highlight
    cv.hline(4, 90, 20, b[4])
    cv.hline(4, 90, 21, cw[4])  # iconic silver/white Seoul bus accent stripe
    cv.hline(4, 90, 24, b[2])
    cv.hline(4, 90, 25, b[1])

    # Panoramic Passenger Windows (between pillars & twin folding doors)
    # Rear window 1 (x=5..17), Window 2 (x=19..30), Window 3 (x=32..42)
    draw_window_pane(cv, 5, 11, 17, 17, glint_offset=2, seat_col=b[3])
    draw_window_pane(cv, 19, 11, 30, 17, glint_offset=3, seat_col=b[3])
    draw_window_pane(cv, 32, 11, 42, 17, glint_offset=2, seat_col=P["orange"][3])
    # Mid-Rear Folding Exit Door (x=44..52, y=11..25)
    cv.box(44, 11, 52, 25, P["kuro"][0], P["kuro"][2])
    draw_window_pane(cv, 45, 12, 47, 19, glint_offset=1)
    draw_window_pane(cv, 49, 12, 51, 19, glint_offset=1)
    cv.vline(48, 11, 25, P["kuro"][0])  # center rubber folding seal
    cv.rect(45, 21, 47, 23, P["glass"][1])
    cv.rect(49, 21, 51, 23, P["glass"][1])
    cv.hline(45, 51, 24, P["steel"][4])  # aluminum step sill

    # Mid-Front Windows (x=54..65, x=67..76) + Amber Route LED sign!
    draw_window_pane(cv, 54, 11, 65, 17, glint_offset=2, seat_col=P["yellow"][3])
    draw_led_route_box(cv, 55, 15, 61, 17)  # side route number LED!
    draw_window_pane(cv, 67, 11, 76, 17, glint_offset=3, seat_col=b[3])

    # Front Folding Boarding Door (x=78..85, y=11..25)
    cv.box(78, 11, 85, 25, P["kuro"][0], P["kuro"][2])
    draw_window_pane(cv, 79, 12, 81, 21, glint_offset=1)
    draw_window_pane(cv, 83, 12, 84, 21, glint_offset=1)
    cv.vline(82, 11, 25, P["kuro"][0])
    cv.hline(79, 84, 24, P["steel"][4])

    # Front Windshield profile & Glowing Front-Corner Amber LED + Mirror (x=86..93)
    draw_window_pane(cv, 87, 12, 90, 18, glint_offset=0)
    draw_led_route_box(cv, 85, 11, 89, 13)
    # Right protruding transit mirror arm
    cv.hline(91, 93, 12, P["kuro"][0])
    cv.rect(92, 13, 93, 16, P["kuro"][1])
    cv.vline(93, 13, 16, P["kuro"][0])

    # Headlights (right nose) & Taillights + Engine louvers (left rear)
    cv.rect(89, 22, 91, 23, P["white"][6])
    cv.set(88, 22, P["orange"][4])
    cv.set(90, 24, P["yellow"][4])
    # Rear vertical taillight cluster
    cv.vline(3, 19, 21, P["red"][4])
    cv.vline(4, 19, 21, P["red"][3])
    cv.set(3, 22, P["orange"][4])
    cv.set(3, 23, P["white"][5])
    # Rear engine cooling grille louvers
    for gy in (22, 24):
        cv.hline(7, 14, gy, b[0])
    # Side amber reflector markers
    for mx in (16, 36, 62, 86):
        cv.set(mx, 23, P["orange"][4])

    # Commercial Bus Axles (rear cx=23, front cx=71)
    draw_heavy_wheel(cv, 23, 26, r=4, rim_style="bus")
    draw_heavy_wheel(cv, 71, 26, r=4, rim_style="bus")
    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c19-bus-seoul-grn-s (6x2 = 96x32, facing LEFT)
# ---------------------------------------------------------------------------

def gen_bus_seoul_grn_s() -> Image.Image:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 5, 90, 28)

    g = P["green"]
    cw = P["coolwhite"]

    # Nimble Seoul Emerald-Green Feeder / Maeul Bus facing LEFT (x=5..90, y=4..26)
    # 3/4 Roof Deck (y=4..10: 7px deep!)
    cv.hline(8, 89, 4, g[1])
    cv.rect(7, 5, 89, 9, P["white"][5])
    cv.hline(8, 88, 5, P["white"][6])
    for rx in range(18, 85, 13):
        cv.vline(rx, 5, 8, cw[3])
    cv.hline(6, 89, 9, g[4])
    cv.hline(6, 89, 10, g[5])  # front roof highlight edge
    cv.hline(5, 90, 11, g[1])  # eave crease

    # Crisp White Roof AC Unit + Hatch
    draw_roof_ac_pod(cv, 36, 2, 62, 6, fans=2, shadow_col=cw[2])
    cv.box(70, 5, 76, 8, cw[2], P["white"][6])

    # Window & Body Blocks
    cv.rect(5, 12, 90, 18, P["kuro"][0])
    cv.rect(5, 19, 90, 26, g[3])

    # Material-colored outlines (green[0])
    cv.vline(90, 5, 26, g[0])
    cv.vline(5, 13, 26, g[0])
    cv.set(6, 11, g[0])
    cv.set(6, 12, g[0])
    cv.hline(5, 90, 26, g[0])

    # Emerald-green lower body & white lower accent band
    cv.hline(6, 89, 19, g[5])
    cv.hline(6, 89, 20, g[4])
    cv.hline(6, 89, 22, P["white"][5])
    cv.hline(6, 89, 23, cw[4])
    cv.hline(6, 89, 25, g[1])

    # Left Nose Windshield, Protruding Mirror & Orange Route LED
    draw_window_pane(cv, 6, 13, 9, 18, glint_offset=1)
    draw_led_route_box(cv, 7, 12, 12, 14)
    cv.hline(2, 4, 12, P["kuro"][0])
    cv.rect(2, 13, 3, 16, P["kuro"][1])
    cv.vline(2, 13, 16, P["kuro"][0])

    # Front Folding Boarding Door (left side x=11..18, y=12..25)
    cv.box(11, 12, 18, 25, P["kuro"][0], P["kuro"][2])
    draw_window_pane(cv, 12, 13, 14, 21, glint_offset=1)
    draw_window_pane(cv, 16, 13, 17, 21, glint_offset=1)
    cv.vline(15, 12, 25, P["kuro"][0])
    cv.hline(12, 17, 24, P["steel"][4])

    # Wide Passenger Windows + Side Orange LED Display
    draw_window_pane(cv, 20, 12, 31, 18, glint_offset=2, seat_col=g[3])
    draw_led_route_box(cv, 21, 15, 27, 17)
    draw_window_pane(cv, 33, 12, 45, 18, glint_offset=3, seat_col=P["yellow"][3])

    # Middle Sliding/Folding Exit Door (x=47..55, y=12..25)
    cv.box(47, 12, 55, 25, P["kuro"][0], P["kuro"][2])
    draw_window_pane(cv, 48, 13, 50, 20, glint_offset=1)
    draw_window_pane(cv, 52, 13, 54, 20, glint_offset=1)
    cv.vline(51, 12, 25, P["kuro"][0])
    cv.hline(48, 54, 24, P["steel"][4])

    # Rear Passenger Windows (x=57..71, x=73..88)
    draw_window_pane(cv, 57, 12, 71, 18, glint_offset=3, seat_col=g[3])
    draw_window_pane(cv, 73, 12, 88, 18, glint_offset=2, seat_col=g[3])

    # Front Headlights (left) & Rear Engine Grille / Taillights (right)
    cv.rect(5, 22, 7, 23, P["white"][6])
    cv.set(8, 22, P["orange"][4])
    cv.set(6, 24, P["yellow"][4])

    cv.vline(90, 19, 21, P["red"][4])
    cv.vline(89, 19, 21, P["red"][3])
    cv.set(90, 22, P["orange"][4])
    for gy in (21, 24):
        cv.hline(81, 87, gy, g[0])
    for mx in (10, 36, 63, 84):
        cv.set(mx, 21, P["orange"][4])

    # Feeder Bus Axles (front cx=25, rear cx=72)
    draw_heavy_wheel(cv, 25, 26, r=4, rim_style="bus")
    draw_heavy_wheel(cv, 72, 26, r=4, rim_style="bus")
    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c19-bus-red-expr-s (6x2 = 96x32, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_bus_red_expr_s() -> Image.Image:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 3, 92, 28)

    r = P["red"]
    mp = P["maple"]

    # High-Deck Crimson Metropolitan Express Coach facing RIGHT (x=3..92, y=2..26)
    # 3/4 High-Deck Roof Slab (y=2..8: 7px deep!)
    cv.hline(4, 89, 2, r[0])
    cv.rect(4, 3, 89, 7, r[3])
    cv.hline(5, 88, 3, r[4])
    # Flush Roof AC Pod in crimson-trimmed white
    draw_roof_ac_pod(cv, 32, 2, 58, 5, fans=3, shadow_col=r[1])
    # Rear aerodynamic spoiler lip
    cv.rect(3, 2, 6, 5, r[4])
    cv.vline(3, 2, 5, r[0])
    cv.hline(4, 90, 7, r[4])
    cv.hline(4, 90, 8, r[5])  # crisp front roof highlight
    cv.hline(4, 91, 9, r[1])  # eave shadow

    # High-Deck Continuous Dark Tinted Glass Ribbon (y=10..16)
    cv.rect(3, 10, 91, 16, P["kuro"][0])
    # Tall High-Deck Body & Luggage Bay Skirt (y=17..26)
    cv.rect(3, 17, 92, 26, r[2])

    # Material-colored outlines (red[0])
    cv.vline(3, 3, 26, r[0])
    cv.vline(92, 12, 26, r[0])
    cv.set(91, 10, r[0])
    cv.set(91, 11, r[0])
    cv.hline(3, 92, 26, r[0])

    # Sleek High-Deck Windows with crimson interior curtains & diagonal sky glints
    for wx0, wx1 in [(5, 19), (21, 35), (37, 51), (53, 67), (69, 80)]:
        draw_window_pane(cv, wx0, 10, wx1, 16, glint_offset=3, curtain_ramp="red")

    # Single Front Swing-Out Coach Door (ahead of front wheel, x=82..87, y=10..25)
    cv.box(82, 10, 87, 25, P["kuro"][0], r[2])
    draw_window_pane(cv, 83, 11, 86, 18, glint_offset=1)
    cv.hline(83, 86, 19, P["white"][5])
    cv.set(83, 21, P["steel"][5])  # door latch

    # Front Coach Windshield & Glowing Express Route LED + Horn Mirror
    draw_window_pane(cv, 88, 11, 91, 17, glint_offset=0)
    draw_led_route_box(cv, 87, 10, 91, 12)
    # Coach aerodynamic mirror arm
    cv.hline(92, 94, 11, r[3])
    cv.set(94, 11, r[0])
    cv.rect(93, 12, 94, 15, P["kuro"][0])

    # Crimson Coach Livery + Sweeping White & Gold Express Speed Swoosh
    cv.hline(4, 81, 17, r[4])
    cv.hline(4, 81, 18, P["white"][6])
    cv.hline(4, 65, 19, P["yellow"][4])
    # Dynamic upward speed swoosh near front
    for i in range(8):
        cv.set(66 + i * 2, 19 - (i // 3), P["yellow"][4])
        cv.set(67 + i * 2, 19 - (i // 3), P["white"][5])
    cv.hline(4, 91, 25, mp[1])

    # 3 Recessed Underfloor Luggage Bay Doors between axles (x=32..64, y=20..25)
    for bx0, bx1 in [(32, 42), (43, 53), (54, 64)]:
        cv.vline(bx0, 20, 25, r[0])
        cv.vline(bx1, 20, 25, r[1])
        cv.hline(bx0 + 1, bx1 - 1, 20, r[1])
        cv.hline(bx0 + 2, bx0 + 4, 24, P["steel"][5])  # chrome bay latch

    # Rear engine vents, taillights & front projector headlamps
    for gy in (20, 22, 24):
        cv.hline(6, 13, gy, r[0])
    cv.vline(3, 18, 22, r[5])
    cv.vline(4, 18, 22, P["orange"][4])
    cv.rect(89, 22, 92, 23, P["white"][6])
    cv.set(89, 24, P["yellow"][4])

    # High-Deck Alloy Coach Axles (rear cx=23, front cx=73)
    draw_heavy_wheel(cv, 23, 26, r=4, rim_style="alloy")
    draw_heavy_wheel(cv, 73, 26, r=4, rim_style="alloy")
    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c19-bus-seoul-blue-n (2x4 = 32x64, bus-nose facing DOWN)
# ---------------------------------------------------------------------------

def gen_bus_seoul_blue_n() -> Image.Image:
    cv = Canvas(32, 64)

    b = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]

    # Opaque 3/4 right + bottom ground cast shadow (strictly binary alpha!)
    cv.rect(28, 8, 29, 61, P["asphalt"][0])
    cv.vline(28, 9, 60, P["kuro"][0])
    cv.rect(5, 61, 29, 62, P["kuro"][0])
    cv.hline(6, 28, 63, P["asphalt"][0])

    # Bus Main Orthogonal Body (x=4..27, width=24px - ZERO trapezoid taper!)
    # Top rear contour (y=3..4)
    cv.hline(6, 25, 3, b[0])
    cv.hline(5, 26, 4, b[2])
    cv.set(5, 4, b[0])
    cv.set(26, 4, b[0])
    # Rear corner clearance marker lights
    cv.set(6, 4, P["red"][4])
    cv.set(25, 4, P["red"][4])

    # Long 3/4 Roof Deck (y=5..39: 35px deep orthogonal roof plane!)
    cv.vline(4, 5, 59, b[0])   # left vertical outer wall
    cv.vline(27, 5, 59, nv[0])  # right vertical outer wall

    # Left & Right royal-blue cant-rails + subtle side window mullion rhythm at x=4/27
    for y in range(5, 41):
        cv.set(5, y, b[5] if y > 20 else b[4])
        cv.set(6, y, b[4])
        cv.set(25, y, b[3])
        cv.set(26, y, b[2])
        # Subtle side glass glimpse on outer 1px bevel (just like mc-c-campus-school-bus)
        if 8 <= y <= 38 and (y % 5 != 0):
            cv.set(4, y, P["glass"][2])
            cv.set(27, y, P["glass"][0])

    # Silver/coolwhite inner roof deck (x=7..24, y=5..38)
    for y in range(5, 39):
        for x in range(7, 25):
            # Subtle left-top light falloff across roof width
            if x < 13:
                col = cw[5]
            elif x < 20:
                col = cw[4]
            else:
                col = cw[3]
            cv.set(x, y, col)
    # Transverse roof panel seams
    for sy in (9, 22, 31, 37):
        cv.hline(7, 24, sy, cw[2])

    # Large White Rooftop AC Condenser Unit (x=8..23, y=10..20)
    cv.hline(9, 24, 21, cw[1])  # roof cast shadow
    cv.vline(24, 11, 21, cw[1])
    cv.rect(8, 10, 23, 20, P["white"][5])
    cv.hline(8, 23, 10, P["white"][6])
    cv.vline(8, 10, 20, P["white"][6])
    cv.hline(8, 23, 20, cw[2])
    cv.vline(23, 10, 20, cw[2])
    cv.vline(15, 11, 19, cw[3])
    # Twin dark circular/grid condenser fan vents
    for fx0 in (10, 17):
        cv.rect(fx0, 12, fx0 + 4, 17, P["steel"][1])
        for dy in range(12, 18, 2):
            for dx in range(fx0, fx0 + 5, 2):
                cv.set(dx, dy, P["steel"][3])

    # Emergency Roof Escape Hatch (x=11..20, y=24..29)
    cv.hline(12, 21, 30, cw[1])
    cv.vline(21, 25, 30, cw[1])
    cv.box(11, 24, 20, 29, cw[2], P["white"][6])
    cv.hline(14, 17, 26, P["steel"][3])

    # Raised Front CNG Roof Pod (x=9..22, y=32..36)
    cv.hline(10, 23, 37, cw[2])
    cv.rect(9, 32, 22, 36, cw[5])
    cv.hline(9, 22, 32, P["white"][6])
    cv.hline(9, 22, 36, cw[3])

    # Rounded Royal-Blue Front Roof Brow (y=39..40)
    cv.hline(5, 26, 39, b[5])
    cv.hline(5, 26, 40, b[4])
    cv.set(6, 39, P["orange"][4])  # front upper amber marker LED
    cv.set(25, 39, P["orange"][4])

    # Glowing '472' Destination Route LED Header Box (x=6..25, y=41..45)
    cv.rect(5, 41, 26, 45, P["kuro"][0])
    # Trunk Blue Route Badge on left of LED display (x=6..9, y=42..44)
    cv.rect(6, 42, 8, 44, b[4])
    cv.set(7, 43, P["white"][6])

    # Crisp 3x5 pixel numerals '4', '7', '2' in high-contrast glowing yellow/amber!
    yl_hi = P["yellow"][5]
    yl_md = P["yellow"][4]
    digits = {
        "4": ["101", "101", "111", "001", "001"],
        "7": ["111", "001", "001", "010", "010"],
        "2": ["111", "001", "111", "100", "111"],
    }
    for idx, ch in enumerate(["4", "7", "2"]):
        ox = 11 + idx * 4
        pat = digits[ch]
        for ry in range(5):
            for rx in range(3):
                if pat[ry][rx] == "1":
                    cv.set(ox + rx, 41 + ry, yl_hi if ry < 3 else yl_md)

    # Big Panoramic Front Windshield (x=6..25, y=46..53)
    cv.rect(5, 46, 26, 53, P["kuro"][0])
    for y in range(46, 53):
        base = P["glass"][1] if y < 50 else P["glass"][2]
        cv.hline(6, 25, y, base)
    # Twin diagonal sky reflection bands across windshield
    for y in range(46, 53):
        ry = y - 46
        for gx_start, w_band in [(13, 3), (20, 2)]:
            gx = gx_start - ry
            for w in range(w_band):
                if 6 <= gx + w <= 25:
                    cv.set(gx + w, y, P["glass"][6] if w == 0 else P["glass"][5])
    # Driver steering wheel & dashboard silhouette (viewer's right = LHD driver side)
    cv.hline(18, 23, 51, P["kuro"][2])
    cv.rect(19, 52, 23, 52, P["kuro"][1])
    # Green LED card reader / route plaque on left dash
    cv.rect(7, 51, 9, 52, P["green"][4])
    # Twin black pantograph wiper blades at bottom of windshield
    cv.hline(7, 14, 53, P["kuro"][0])
    cv.hline(16, 23, 53, P["kuro"][0])
    cv.set(11, 52, P["kuro"][0])
    cv.set(20, 52, P["kuro"][0])

    # Protruding Transit Side Mirrors on Left (x=1..3) & Right (x=28..30)
    cv.hline(2, 4, 45, P["kuro"][0])
    cv.rect(1, 46, 2, 50, P["kuro"][1])
    cv.vline(1, 46, 50, P["kuro"][0])

    cv.hline(27, 29, 45, P["kuro"][0])
    cv.rect(29, 46, 30, 50, P["kuro"][1])
    cv.vline(30, 46, 50, P["kuro"][0])

    # Royal-Blue Front Fascia, Headlights, Grille & Yellow Commercial Plate (y=54..60)
    cv.hline(5, 26, 54, b[5])
    cv.rect(5, 55, 26, 58, b[3])
    cv.hline(6, 25, 55, b[4])
    # Silver Seoul Bus front emblem bar
    cv.hline(13, 18, 55, cw[5])
    cv.hline(11, 20, 57, b[1])

    # Dual LED Headlight & Amber Turn Clusters
    # Left lamp (x=5..9, y=56..58)
    cv.rect(5, 56, 6, 57, P["orange"][4])
    cv.rect(7, 56, 9, 58, P["white"][6])
    cv.set(9, 58, P["glass"][5])
    # Right lamp (x=22..26, y=56..58)
    cv.rect(25, 56, 26, 57, P["orange"][4])
    cv.rect(22, 56, 24, 58, P["white"][6])
    cv.set(22, 58, P["glass"][5])

    # Dark Lower Bumper + Yellow Korean Commercial License Plate + Fog Lights (y=58..60)
    cv.rect(5, 59, 26, 60, P["kuro"][1])
    cv.set(7, 59, P["yellow"][5])   # left fog lamp
    cv.set(24, 59, P["yellow"][5])  # right fog lamp
    # Commercial yellow plate (x=12..19, y=58..59)
    cv.rect(12, 58, 19, 59, P["yellow"][4])
    for px_x in (13, 15, 17, 18):
        cv.set(px_x, 59, P["yellow"][1])

    # Heavy Front Rubber Bus Tires peeking under bumper (x=5..8, x=23..26, y=60..61)
    cv.rect(5, 60, 8, 61, P["kuro"][1])
    cv.vline(5, 60, 61, P["kuro"][0])
    cv.rect(23, 60, 26, 61, P["kuro"][1])
    cv.vline(26, 60, 61, P["kuro"][0])

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c19-bus-tour-2fl-s (7x3 = 112x48, Open-Top Double-Decker facing RIGHT)
# ---------------------------------------------------------------------------

def gen_bus_tour_2fl_s() -> Image.Image:
    cv = Canvas(112, 48)
    draw_ground_shadow_side(cv, 4, 107, 43)

    r = P["red"]
    cr = P["cream"]

    # Open-Top Crimson Double-Decker City Sightseeing Bus facing RIGHT (x=4..107, y=4..41)
    # A) Front Enclosed Upper Canopy (x=79..105, y=4..18)
    cv.hline(80, 103, 4, r[0])
    cv.rect(79, 5, 104, 10, r[3])  # 6px 3/4 canopy roof slab!
    cv.hline(80, 103, 5, r[4])
    cv.hline(79, 105, 9, r[4])
    cv.hline(79, 105, 10, r[5])  # canopy brow highlight
    # Upper front panoramic wind-screen & side window
    cv.rect(79, 11, 106, 18, P["kuro"][0])
    draw_window_pane(cv, 81, 12, 95, 17, glint_offset=2, seat_col=cr[4])
    draw_window_pane(cv, 97, 12, 105, 17, glint_offset=1)

    # B) Rear & Mid Open-Top Sightseeing Deck (x=5..78, y=5..18) - 3/4 view INTO upper deck!
    # Far-side upper safety rail & crimson parapet (y=5..8)
    cv.hline(6, 78, 5, P["steel"][4])  # chrome top handrail on far side
    for px_x in range(8, 78, 8):
        cv.set(px_x, 6, P["steel"][3])
    cv.hline(5, 78, 6, r[0])
    cv.hline(5, 78, 7, r[3])
    cv.hline(5, 78, 8, r[2])
    # Upper deck floor (y=9..15)
    cv.rect(5, 9, 78, 15, P["pavement"][2])
    cv.hline(6, 77, 12, P["pavement"][1])  # center aisle shadow

    # 8 Neat Rows of Twin Open-Air Sightseeing Seats visible in 3/4!
    for sx in range(9, 75, 8):
        # Back row seat (farther from viewer, y=8..11)
        cv.rect(sx, 8, sx + 4, 11, cr[3])
        cv.hline(sx, sx + 4, 8, cr[5])  # headrest highlight
        cv.vline(sx, 8, 11, P["orange"][2])
        # Near row seat (closer to viewer, y=11..14)
        cv.rect(sx + 1, 11, sx + 5, 14, cr[4])
        cv.hline(sx + 1, sx + 5, 11, cr[6])
        cv.vline(sx + 1, 11, 14, P["orange"][3])

    # Near-side transparent glass safety balustrade + chrome handrail (y=14..18)
    cv.hline(5, 78, 14, P["steel"][6])  # gleaming chrome near handrail
    for y in range(15, 18):
        for x in range(6, 78):
            if (x - 6) % 9 == 0:
                cv.set(x, y, P["steel"][4])  # glass post stanchions
            elif (x + y) % 5 == 0:
                cv.set(x, y, P["glass"][5])  # glass reflection
            else:
                cv.set(x, y, P["glass"][3])

    # Structural crimson roll-arch pillar separating open deck from front canopy (x=78..79)
    cv.vline(78, 5, 18, r[4])
    cv.vline(79, 5, 18, r[1])

    # Inter-deck Crimson Fascia Belt & Readable 'CITY TOUR' Gold Pixel Lettering (y=18..23)
    cv.rect(4, 18, 107, 23, r[3])
    cv.hline(5, 106, 18, r[5])  # bright upper belt highlight
    cv.hline(5, 106, 23, r[1])
    tour_glyphs = {
        "C": ["111", "100", "100", "111"],
        "I": ["111", "010", "010", "111"],
        "T": ["111", "010", "010", "010"],
        "Y": ["101", "101", "010", "010"],
        "O": ["111", "101", "101", "111"],
        "U": ["101", "101", "101", "111"],
        "R": ["110", "101", "110", "101"],
    }
    tx = 22
    for ch in "CITY TOUR":
        if ch == " ":
            tx += 3
            continue
        pat = tour_glyphs[ch]
        for ry in range(4):
            for rx in range(3):
                if pat[ry][rx] == "1":
                    cv.set(tx + rx, 19 + ry, P["yellow"][5] if ry < 2 else P["yellow"][4])
        tx += 4

    # Lower Deck Panoramic Glass, Internal Staircase & Twin Doors (y=24..32)
    cv.rect(4, 24, 107, 32, P["kuro"][0])
    cv.rect(4, 33, 107, 41, r[2])

    # Material-colored outer contour (red[0])
    cv.vline(4, 6, 41, r[0])
    cv.vline(107, 13, 41, r[0])
    cv.set(106, 11, r[0])
    cv.set(106, 12, r[0])
    cv.hline(4, 107, 41, r[0])

    # Lower deck tourist windows
    draw_window_pane(cv, 6, 24, 20, 31, glint_offset=2, seat_col=cr[4])
    draw_window_pane(cv, 22, 24, 36, 31, glint_offset=3, seat_col=cr[4])
    draw_window_pane(cv, 38, 24, 49, 31, glint_offset=2, seat_col=cr[4])
    # Visible spiral staircase window (x=51..59) leading up to open deck!
    cv.rect(51, 24, 59, 31, P["glass"][0])
    for step_i in range(4):
        cv.hline(52 + step_i * 2, 53 + step_i * 2, 30 - step_i * 2, cr[4])
        cv.set(52 + step_i * 2, 29 - step_i * 2, P["steel"][5])

    # Mid Double Exit Door (x=61..70, y=24..39)
    cv.box(61, 24, 70, 39, P["kuro"][0], P["kuro"][2])
    draw_window_pane(cv, 62, 25, 65, 34, glint_offset=1)
    draw_window_pane(cv, 67, 25, 69, 34, glint_offset=1)
    cv.vline(66, 24, 39, P["kuro"][0])
    cv.hline(62, 69, 38, P["steel"][5])

    # Front Lower Window + Front Boarding Door (x=72..91 window, x=93..100 door)
    draw_window_pane(cv, 72, 24, 91, 31, glint_offset=4, seat_col=cr[4])
    cv.box(93, 24, 100, 39, P["kuro"][0], P["kuro"][2])
    draw_window_pane(cv, 94, 25, 96, 35, glint_offset=1)
    draw_window_pane(cv, 98, 25, 99, 35, glint_offset=1)
    cv.vline(97, 24, 39, P["kuro"][0])
    cv.hline(94, 99, 38, P["steel"][5])

    # Lower Driver Windshield + Glowing Amber Tour Route LED + Mirror
    draw_window_pane(cv, 102, 24, 106, 32, glint_offset=1)
    draw_led_route_box(cv, 101, 24, 106, 26)
    cv.hline(107, 109, 25, r[3])
    cv.rect(108, 26, 109, 30, P["kuro"][0])

    # Lower Crimson Livery, Gold Sightseeing Stripe & Lights
    cv.hline(5, 60, 33, r[4])
    cv.hline(71, 92, 33, r[4])
    cv.hline(5, 60, 35, P["yellow"][4])
    cv.hline(71, 92, 35, P["yellow"][4])
    cv.hline(5, 106, 40, r[1])

    cv.rect(104, 36, 107, 37, P["white"][6])
    cv.set(105, 38, P["yellow"][4])
    cv.vline(4, 33, 37, r[5])
    cv.vline(5, 34, 37, P["orange"][4])
    for gy in (35, 37, 39):
        cv.hline(8, 14, gy, r[0])

    # 3-Axle Double-Decker Chassis (twin rear cx=22, cx=35 + front steer cx=84)
    draw_heavy_wheel(cv, 22, 41, r=5, rim_style="alloy")
    draw_heavy_wheel(cv, 35, 41, r=5, rim_style="alloy")
    draw_heavy_wheel(cv, 84, 41, r=5, rim_style="alloy")
    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c19-bus-airport-lm-s (7x3 = 112x48, Airport Limousine facing LEFT)
# ---------------------------------------------------------------------------

def gen_bus_airport_lm_s() -> Image.Image:
    cv = Canvas(112, 48)
    draw_ground_shadow_side(cv, 4, 107, 43)

    cr = P["cream"]
    nv = P["navy"]
    yl = P["yellow"]

    # Luxury Champagne-Gold & Navy Incheon Airport Limousine Coach facing LEFT (x=5..107, y=5..41)
    # 3/4 High-Deck Champagne-Gold Roof Deck (y=5..13: 9px deep!)
    cv.hline(8, 105, 5, cr[0])
    cv.rect(7, 6, 105, 12, cr[4])
    cv.hline(8, 104, 6, cr[6])
    cv.hline(8, 104, 7, cr[5])
    for rx in range(18, 98, 16):
        cv.vline(rx, 6, 11, cr[3])
    cv.hline(6, 106, 12, cr[5])
    cv.hline(6, 106, 13, cr[6])  # bright front roof highlight
    cv.hline(5, 106, 14, cr[1])  # eave shadow

    # Flush Luxury Rooftop Coach Climate Pod (x=40..74, y=4..9)
    cv.hline(41, 75, 10, cr[2])
    cv.rect(40, 4, 74, 9, cr[5])
    cv.hline(40, 74, 4, cr[6])
    cv.hline(40, 74, 9, cr[3])
    for fx0 in (44, 54, 64):
        cv.rect(fx0, 5, fx0 + 6, 8, P["steel"][1])
        cv.hline(fx0 + 1, fx0 + 5, 6, P["steel"][3])

    # Sculpted Navy-and-Gold Rear Roof Spoiler Wing (right rear x=99..107, y=3..9)
    cv.rect(100, 3, 106, 8, nv[2])
    cv.hline(100, 106, 3, nv[4])
    cv.vline(107, 4, 10, nv[0])
    cv.hline(101, 105, 6, yl[4])

    # High-Deck VIP Seamless Privacy Glass Ribbon (y=15..25)
    cv.rect(5, 15, 106, 25, P["kuro"][0])
    cv.hline(6, 105, 25, P["steel"][5])  # chrome lower window trim
    # Champagne-gold & Navy Main Coach Body (y=26..41)
    cv.rect(5, 26, 106, 41, cr[3])

    # Material-colored outlines
    cv.vline(106, 5, 41, nv[0])
    cv.vline(5, 16, 41, nv[0])
    cv.set(6, 14, cr[0])
    cv.set(6, 15, nv[0])
    cv.hline(5, 106, 41, nv[0])

    # Left Nose Curved Windshield, Twin Antenna Coach Mirrors & Glowing '6002' Airport LED
    draw_window_pane(cv, 6, 16, 11, 24, glint_offset=1)
    draw_led_route_box(cv, 7, 15, 14, 17)
    # Sweeping forward luxury coach antenna mirror arms (x=1..4)
    cv.hline(2, 5, 15, cr[5])
    cv.hline(2, 5, 16, nv[1])
    cv.rect(1, 17, 3, 21, P["kuro"][0])
    cv.set(2, 18, cr[4])

    # Front Pneumatic Swing VIP Coach Door (x=13..20, y=16..39)
    cv.box(13, 16, 20, 39, P["kuro"][0], cr[3])
    draw_window_pane(cv, 14, 17, 19, 25, glint_offset=1)
    cv.hline(14, 19, 27, nv[2])
    cv.hline(14, 19, 28, yl[4])
    cv.set(18, 30, P["steel"][5])

    # 5 Wide VIP Tinted Windows with Champagne Pleated Curtains!
    for wx0, wx1 in [(22, 37), (39, 54), (56, 71), (73, 88), (90, 104)]:
        draw_window_pane(cv, wx0, 15, wx1, 24, glint_offset=4, curtain_ramp="cream")

    # Iconic Airport Limousine Champagne-Gold & Deep-Navy Sweeping Wing Livery
    cv.hline(21, 105, 26, cr[5])
    cv.hline(21, 105, 27, cr[4])
    # Deep-navy diagonal wing ribbon sweeping upward toward the rear
    for x in range(21, 106):
        t = (x - 21) / 84.0
        y_top = int(round(32 - 5 * t))
        cv.vline(x, y_top, y_top + 3, nv[2])
        cv.set(x, y_top, yl[4])          # gleaming gold upper pinstripe
        cv.set(x, y_top + 1, nv[3])
        cv.set(x, y_top + 4, yl[3])      # lower gold accent
    # Lower deep-navy skirt band
    cv.rect(6, 37, 105, 40, nv[1])
    cv.hline(6, 105, 37, nv[3])

    # 4 Wide Underfloor Suitcase Luggage Bay Doors (x=35..83, y=30..39)
    for bx0, bx1 in [(35, 46), (47, 58), (59, 70), (71, 82)]:
        cv.vline(bx0, 30, 39, nv[0])
        cv.vline(bx1, 30, 39, cr[1])
        cv.hline(bx0 + 1, bx1 - 1, 30, cr[1])
        cv.hline(bx0 + 4, bx0 + 7, 38, P["steel"][5])  # chrome suitcase bay handle

    # Rear engine cooling grilles, taillights & front LED projector headlights
    for gy in (31, 33, 35):
        cv.hline(96, 103, gy, nv[0])
    cv.vline(106, 31, 36, P["red"][4])
    cv.vline(105, 32, 36, P["orange"][4])

    cv.rect(5, 35, 8, 36, P["white"][6])
    cv.set(9, 35, P["orange"][4])
    cv.set(6, 38, yl[5])

    # Luxury Coach Alcoa Alloy Axles (front cx=27, rear cx=89)
    draw_heavy_wheel(cv, 27, 41, r=5, rim_style="alloy")
    draw_heavy_wheel(cv, 89, 41, r=5, rim_style="alloy")
    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c19-truck-dump-yl-s (6x2 = 96x32, Heavy Dump Truck facing RIGHT)
# ---------------------------------------------------------------------------

def gen_truck_dump_yl_s() -> Image.Image:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 92, 28)

    yl = P["yellow"]
    st = P["stone"]
    cc = P["concrete"]

    # Exposed Heavy Steel Chassis I-Beam Frame & Fuel Tank (y=21..26)
    cv.rect(6, 21, 90, 25, P["kuro"][1])
    cv.hline(6, 90, 21, P["kuro"][2])
    # Cylindrical aluminum fuel tank & air reservoirs between front & rear wheels
    cv.rect(49, 21, 61, 25, P["steel"][3])
    cv.hline(49, 61, 22, P["steel"][5])
    cv.hline(49, 61, 25, P["steel"][1])
    cv.vline(53, 21, 25, P["kuro"][1])
    cv.vline(57, 21, 25, P["kuro"][1])

    # Hydraulic Telescoping Lift Cylinder between cab and tipper bed (x=63..65, y=9..21)
    cv.vline(63, 10, 21, P["steel"][2])
    cv.vline(64, 9, 21, P["steel"][5])
    cv.vline(65, 10, 21, P["steel"][1])

    # A) Heaped Grey Crushed Gravel Mound visible inside 3/4 open dump bed (x=7..60, y=2..9)
    gravel_profile = [
        (9, 23, 3), (12, 20, 2),
        (22, 40, 3), (26, 37, 2),
        (39, 58, 3), (43, 55, 2),
    ]
    cv.rect(7, 4, 60, 8, cc[2])
    for gx0, gx1, gy in gravel_profile:
        cv.rect(gx0, gy, gx1, 8, cc[3])
    # Hand-placed irregular 2~4px crushed stone chunks (zero diagonal modulo striping!)
    pebbles = [
        (8, 5, 3, 2), (12, 3, 3, 2), (16, 2, 4, 2), (15, 5, 3, 2), (20, 4, 3, 2),
        (24, 3, 3, 2), (28, 2, 4, 2), (27, 5, 4, 2), (33, 3, 3, 2), (36, 5, 3, 2),
        (40, 4, 3, 2), (44, 2, 4, 2), (43, 5, 4, 2), (49, 3, 4, 2), (54, 4, 4, 2),
        (10, 6, 4, 2), (19, 6, 3, 2), (31, 6, 4, 2), (47, 6, 4, 2), (56, 6, 3, 2),
    ]
    for px0, py0, pw, ph in pebbles:
        cv.rect(px0, py0, px0 + pw - 1, py0 + ph - 1, st[4])
        cv.hline(px0, px0 + pw - 2, py0, cc[5])       # top-left pebble facet highlight
        cv.set(px0 + pw - 1, py0 + ph - 1, P["pavement"][1])  # bottom-right crevice shadow
    # Dark rocky top silhouette contour (concrete[0])
    for x in range(7, 61):
        for y in range(2, 6):
            if cv.get(x, y)[3] != 0 and cv.get(x, y - 1)[3] == 0:
                if y == 2 or (x % 4 in (0, 1)):
                    cv.set(x, y, cc[0])
                break

    # B) Ribbed Safety-Yellow Steel Tipper Dump Bed (x=4..62, y=7..20)
    # Protective cab headache canopy visor extending right over cab back (x=61..69, y=4..6)
    cv.hline(61, 69, 4, yl[0])
    cv.hline(61, 70, 5, yl[4])
    cv.hline(61, 68, 6, yl[2])

    # Top box-beam rim of dump bed (3/4 near rim at y=8..9)
    cv.hline(5, 62, 8, yl[5])
    cv.hline(5, 62, 9, yl[2])
    cv.rect(5, 10, 62, 20, yl[3])
    cv.hline(5, 62, 20, yl[0])
    cv.vline(62, 6, 20, yl[0])

    # 6 Heavy Vertical Structural Steel Buttress Ribs along dump bed wall
    for rx in (12, 20, 28, 36, 44, 52):
        cv.vline(rx, 9, 19, yl[5])      # lit left face of rib
        cv.vline(rx + 1, 9, 19, yl[4])
        cv.vline(rx + 2, 9, 19, yl[1])  # shaded right face of rib
    # Horizontal mid-reinforcement channel
    for x in range(6, 61):
        if (x - 12) % 8 not in (0, 1, 2):
            cv.set(x, 14, yl[4])
            cv.set(x, 15, yl[1])

    # Angled Rear Hinged Tailgate (x=4..6, y=7..20) with hazard stripes
    cv.vline(4, 8, 20, yl[0])
    for y in range(7, 20):
        cv.set(5, y, yl[4] if (y % 3 != 0) else P["kuro"][1])
        cv.set(6, y, yl[1])
    cv.set(4, 21, P["red"][4])  # rear brake lamp

    # C) Heavy Cab-Over Construction Tractor Cab (x=67..91, y=5..25)
    # 5px 3/4 Cab Roof (y=5..9)
    cv.hline(68, 87, 5, yl[0])
    cv.rect(68, 6, 88, 9, yl[4])
    cv.hline(69, 87, 6, yl[5])
    cv.hline(68, 89, 9, yl[5])   # front cab brow highlight
    cv.hline(68, 89, 10, yl[1])  # cab eave crease
    # Glowing Amber Roof Rotating Strobe Beacon
    cv.rect(76, 3, 79, 5, P["orange"][4])
    cv.set(77, 3, yl[5])

    # Cab Body & Raked Windshield / Side Door Window
    cv.rect(67, 11, 91, 25, yl[3])
    cv.vline(67, 6, 25, yl[0])
    cv.vline(91, 13, 25, yl[0])
    cv.set(90, 11, yl[0])
    cv.set(90, 12, yl[0])
    cv.hline(67, 91, 25, yl[0])

    # Cab side window + windshield pillar
    cv.box(72, 11, 86, 17, P["kuro"][0], P["glass"][1])
    draw_window_pane(cv, 73, 12, 85, 16, glint_offset=2)
    draw_window_pane(cv, 88, 12, 90, 17, glint_offset=0)
    # Protruding heavy mirror + grab bar
    cv.hline(91, 93, 12, P["kuro"][0])
    cv.rect(92, 13, 93, 16, P["kuro"][1])
    cv.hline(73, 75, 19, P["kuro"][0])  # door handle

    # Cab shading, black rugged steel off-road bumper & entry rungs
    cv.hline(68, 90, 18, yl[5])
    cv.hline(68, 88, 24, yl[1])
    # Stepped metal cab boarding rungs
    cv.rect(69, 21, 72, 25, P["kuro"][1])
    cv.hline(70, 71, 22, P["steel"][5])
    cv.hline(70, 71, 24, P["steel"][5])
    # Heavy steel bullbar bumper & headlamp
    cv.rect(88, 21, 92, 25, P["kuro"][1])
    cv.vline(92, 21, 25, P["kuro"][0])
    cv.rect(89, 19, 91, 20, P["white"][6])
    cv.set(88, 19, P["orange"][4])

    # Twin Rear Tandem Off-Road Axles (cx=17, cx=29) + Heavy Front Steer Axle (cx=79)
    draw_heavy_wheel(cv, 17, 25, r=4, rim_style="yellow_heavy")
    draw_heavy_wheel(cv, 29, 25, r=4, rim_style="yellow_heavy")
    draw_heavy_wheel(cv, 79, 25, r=4, rim_style="yellow_heavy")
    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c19-truck-mixer-cm-s (6x2 = 96x32, Concrete Mixer Truck facing RIGHT)
# ---------------------------------------------------------------------------

def gen_truck_mixer_cm_s() -> Image.Image:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 92, 28)

    b = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Heavy Royal-Blue & Dark-Steel Subframe Chassis (x=7..90, y=20..25)
    cv.rect(7, 21, 90, 25, P["kuro"][1])
    cv.hline(8, 67, 20, b[2])
    cv.hline(8, 67, 21, b[1])
    # Pressurized Wash-Water Tank & Drive Gearbox behind Cab (x=61..66, y=7..20)
    cv.rect(62, 7, 66, 15, P["steel"][4])
    cv.hline(62, 66, 7, P["steel"][6])
    cv.vline(66, 7, 15, P["steel"][1])
    cv.rect(59, 15, 65, 20, P["steel"][2])  # hydraulic drum drive mount

    # A) Rotating Tilted Teardrop Blue-and-White Spiral Cement Drum (x=11..60, y=2..20)
    # Tilted axis: higher toward rear discharge mouth (left x=11, axis_y=9.5),
    # lower toward front drive cradle (right x=60, axis_y=13.0)
    for x in range(11, 61):
        t = (x - 11) / 49.0  # 0.0 (rear left) -> 1.0 (front right)
        axis_y = 9.5 + 3.2 * t
        # Authentic asymmetrical teardrop mixer drum radius profile
        if t < 0.22:
            rad = 3.8 + (t / 0.22) * 4.8       # rear cone flare (3.8 -> 8.6)
        elif t < 0.68:
            belly = math.sin(((t - 0.22) / 0.46) * math.pi)
            rad = 8.6 + 0.8 * belly            # wide central mixing belly (~9.4px radius)
        else:
            rad = 8.6 - ((t - 0.68) / 0.32) * 3.4  # front drive taper (8.6 -> 5.2)

        y_min = int(math.ceil(axis_y - rad))
        y_max = int(math.floor(axis_y + rad))
        for y in range(y_min, y_max + 1):
            # Normalized vertical position on cylinder (-1.0 top crown .. +1.0 bottom)
            ny = (y - axis_y) / max(1.0, rad)
            # Bold blue-and-white spiral stripe phase wrapping around the drum!
            spiral = (x + int(round(ny * 6.5))) % 14
            is_blue = spiral < 7

            # Outline & 3D cylindrical top-down lighting (deep lit 3/4 top crown!)
            if y == y_min:
                col = b[1] if is_blue else cw[1]
            elif y == y_max:
                col = b[0] if is_blue else cw[0]
            elif ny < -0.45:
                col = b[5] if is_blue else wh[6]   # gleaming 3/4 top highlight!
            elif ny < 0.05:
                col = b[4] if is_blue else wh[5]
            elif ny < 0.50:
                col = b[3] if is_blue else cw[3]
            else:
                col = b[2] if is_blue else cw[1]   # cylindrical underside shadow
            cv.set(x, y, col)

        # Forged steel roller track ring around rear cone (x=19..20)
        if x in (19, 20):
            for y in range(y_min, y_max + 1):
                ny = (y - axis_y) / max(1.0, rad)
                cv.set(x, y, P["steel"][5] if ny < -0.2 else (P["steel"][3] if ny < 0.4 else P["steel"][1]))

    # End caps of drum
    cv.vline(11, 6, 13, P["steel"][1])
    cv.vline(60, 8, 18, P["steel"][1])

    # B) Rear Charging Hopper Funnel, Steel Ladder & Discharge Chute (x=3..13)
    # Rear A-frame roller pedestal (x=13..18, y=13..20)
    cv.rect(14, 14, 18, 20, b[3])
    cv.vline(14, 14, 20, b[4])
    # Top funnel charging hopper (x=5..11, y=2..8)
    cv.hline(5, 11, 2, b[4])
    cv.hline(5, 11, 3, b[5])
    cv.rect(6, 4, 10, 7, b[3])
    cv.vline(5, 2, 5, b[1])
    cv.vline(11, 2, 7, b[1])
    # Inspection ladder on left (x=6..8, y=8..19)
    cv.vline(6, 8, 19, P["steel"][4])
    cv.vline(8, 8, 19, P["steel"][3])
    for ly in range(9, 19, 3):
        cv.set(7, ly, P["steel"][5])
    # Pivoting concrete discharge chute (x=3..12, y=13..18)
    cv.line(4, 17, 12, 13, P["steel"][5])
    cv.line(4, 18, 12, 14, P["steel"][3])
    cv.line(4, 19, 12, 15, P["steel"][1])
    cv.set(4, 22, P["red"][4])  # rear brake light

    #Rear Tandem Fender Guard & Hydraulic Tank
    cv.hline(11, 36, 19, wh[5])
    cv.hline(11, 36, 20, cw[2])
    cv.rect(45, 21, 55, 25, P["steel"][4])
    cv.hline(45, 55, 21, P["steel"][6])

    # C) Crisp White & Blue Commercial Cab-Over Mixer Cab (x=68..91, y=6..25)
    # 5px 3/4 Cab Roof (y=6..10)
    cv.hline(69, 87, 6, cw[0])
    cv.rect(69, 7, 88, 10, wh[5])
    cv.hline(70, 87, 7, wh[6])
    cv.hline(69, 89, 10, wh[6])  # front cab roof highlight
    cv.hline(69, 89, 11, cw[2])  # eave line
    # Amber roof safety beacon
    cv.rect(77, 4, 80, 6, P["orange"][4])
    cv.set(78, 4, P["yellow"][5])

    # Cab body in white + blue lower door livery
    cv.rect(68, 12, 91, 25, wh[5])
    cv.rect(69, 20, 90, 24, b[3])
    cv.hline(69, 90, 20, b[4])

    cv.vline(68, 7, 25, cw[0])
    cv.vline(91, 13, 25, b[0])
    cv.set(90, 11, cw[0])
    cv.set(90, 12, cw[0])
    cv.hline(68, 91, 25, b[0])

    # Cab glass & side mirror
    cv.box(73, 12, 86, 17, P["kuro"][0], P["glass"][1])
    draw_window_pane(cv, 74, 13, 85, 16, glint_offset=2)
    draw_window_pane(cv, 88, 12, 90, 17, glint_offset=0)
    cv.hline(91, 93, 12, P["kuro"][0])
    cv.rect(92, 13, 93, 16, P["kuro"][1])

    # Bumper, entry steps & headlamp
    cv.rect(70, 21, 72, 25, P["kuro"][1])
    cv.set(71, 22, P["steel"][5])
    cv.set(71, 24, P["steel"][5])
    cv.rect(89, 21, 92, 25, P["kuro"][1])
    cv.rect(89, 19, 91, 20, wh[6])
    cv.set(88, 19, P["orange"][4])

    # Multi-Axle Mixer Wheels (twin rear tandem cx=18, cx=30 + front steer cx=79)
    draw_heavy_wheel(cv, 18, 25, r=4, rim_style="bus")
    draw_heavy_wheel(cv, 30, 25, r=4, rim_style="bus")
    draw_heavy_wheel(cv, 79, 25, r=4, rim_style="bus")
    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c19-truck-semi-ct-s (7x3 = 112x48, Semi Tractor + 40ft Container RIGHT)
# ---------------------------------------------------------------------------

def gen_truck_semi_ct_s() -> Image.Image:
    cv = Canvas(112, 48)
    draw_ground_shadow_side(cv, 4, 108, 43)

    r = P["red"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]

    # A) 40ft Corrugated Crimson Intermodal Shipping Container (x=4..74, y=4..32)
    # Deep 9px 3/4 Container Roof Slab (y=4..12)
    cv.hline(4, 74, 4, r[0])
    for x in range(5, 74):
        rib_col = r[4] if (x % 3 != 0) else r[3]
        cv.vline(x, 5, 11, rib_col)
        if x % 3 == 1:
            cv.set(x, 5, r[5])
    cv.hline(4, 74, 12, r[5])  # bright front roof beam highlight!
    cv.hline(4, 74, 13, r[1])  # eave shadow under top rail

    # Vertical Corrugated Crimson Steel Container Wall (y=14..31)
    for x in range(5, 74):
        phase = (x - 5) % 3
        if phase == 0:
            col = r[3]  # lit ridge
        elif phase == 1:
            col = r[2]  # mid flank
        else:
            col = r[1]  # deep flute shadow
        cv.vline(x, 14, 30, col)
    cv.hline(4, 74, 31, r[0])  # heavy bottom side rail
    cv.vline(4, 4, 31, r[0])
    cv.vline(74, 4, 31, r[0])

    # Yellow/White ISO Corner Twist-Lock Castings at all visible container corners
    for cx0, cy0 in [(4, 4), (72, 4), (4, 11), (72, 11), (4, 29), (72, 29)]:
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, P["yellow"][4])
        cv.set(cx0 + 1, cy0 + 1, r[0])

    # Rear Double Container Doors & Vertical Steel Locking Bars on left end (x=5..9, y=13..30)
    cv.vline(6, 13, 30, P["steel"][5])
    cv.vline(8, 13, 30, P["steel"][4])
    for ly in (15, 22, 28):
        cv.hline(6, 8, ly, P["steel"][6])

    # Bold White Intermodal Shipping Line Stencil Plaque ('OPRN' block + ISO data marks)
    cv.rect(22, 18, 48, 24, r[2])
    # Crisp 4-letter bold white shipping logo 'OPRN' (x=24..45, y=19..23)
    logo = {
        "O": ["1111", "1001", "1001", "1001", "1111"],
        "P": ["1111", "1001", "1111", "1000", "1000"],
        "R": ["1111", "1001", "1110", "1010", "1001"],
        "N": ["1001", "1101", "1011", "1001", "1001"],
    }
    for idx, ch in enumerate(["O", "P", "R", "N"]):
        ox = 25 + idx * 5
        for ry in range(5):
            for rx in range(4):
                if logo[ch][ry][rx] == "1":
                    cv.set(ox + rx, 19 + ry, wh[6])
    # ISO Container ID stencil block near front-top right (x=58..69, y=16..19)
    for sx in range(58, 69, 2):
        cv.set(sx, 16, wh[5])
        cv.set(sx, 18, P["yellow"][4])

    # B) Gooseneck Container Chassis Trailer & Landing Gear (x=4..81, y=32..41)
    cv.rect(4, 32, 81, 35, nv[1])
    cv.hline(5, 75, 32, nv[3])
    cv.hline(5, 75, 35, nv[0])
    # Yellow reflective DOT safety tape markers along trailer beam
    for mx in range(8, 72, 6):
        cv.hline(mx, mx + 2, 34, P["yellow"][4] if (mx % 12 == 8) else r[4])
    # Telescoping Trailer Landing-Gear Support Leg (x=54..57, y=35..41)
    cv.rect(54, 35, 56, 40, P["steel"][2])
    cv.vline(55, 35, 40, P["steel"][4])
    cv.hline(53, 57, 41, P["steel"][1])
    # Rear trailer underrun bumper & brake lamps
    cv.rect(3, 33, 5, 38, P["kuro"][1])
    cv.vline(3, 34, 36, r[5])
    cv.set(3, 37, P["orange"][4])

    # C) High-Roof Highway Semi Tractor Unit (x=76..108, y=5..41)
    # Vertical Chrome Exhaust Stack & Coiled Red/Blue Air Brake Lines behind cab (x=75..78)
    cv.vline(77, 6, 35, P["steel"][4])
    cv.vline(78, 5, 35, P["steel"][6])  # gleaming chrome stack!
    cv.set(79, 5, P["steel"][3])
    # Coiled red & blue pneumatic trailer hoses bridging tractor to container
    for hy in range(25, 31, 2):
        cv.hline(75, 76, hy, r[4])
        cv.hline(75, 76, hy + 1, P["blue"][4])

    # Aerodynamic High-Roof Sleeper Cab + Fairing matching Container Height (x=80..104, y=5..15)
    cv.hline(81, 100, 5, cw[0])
    cv.rect(80, 6, 102, 13, wh[5])   # 8px deep 3/4 high-roof fairing slab!
    cv.hline(81, 101, 6, wh[6])
    cv.hline(81, 101, 9, cw[3])      # spoiler seam
    cv.hline(80, 104, 13, wh[6])     # front cab brow highlight
    cv.hline(80, 105, 14, cw[2])     # sunvisor & eave line
    # Twin chrome roof air horns + amber clearance LEDs
    cv.hline(93, 98, 4, P["steel"][6])
    cv.set(102, 13, P["orange"][4])

    # Tall Tractor Cab Body (x=80..108, y=15..40)
    cv.rect(80, 15, 107, 39, wh[5])
    cv.rect(80, 31, 108, 40, nv[2])  # deep-navy heavy lower skirt & fender
    cv.hline(81, 106, 26, wh[6])
    cv.hline(81, 106, 30, P["blue"][4])

    # Material-colored tractor outlines
    cv.vline(80, 6, 39, cw[0])
    cv.vline(108, 18, 40, nv[0])
    cv.set(106, 15, cw[0])
    cv.set(107, 16, cw[0])
    cv.set(107, 17, cw[0])
    cv.hline(80, 108, 40, nv[0])

    # Sleeper bunk side badge + Tall Cab Door Window + Raked Windshield
    cv.box(82, 18, 86, 23, cw[2], cw[4])
    cv.box(89, 16, 102, 24, P["kuro"][0], P["glass"][1])
    draw_window_pane(cv, 90, 17, 101, 23, glint_offset=3)
    draw_window_pane(cv, 104, 16, 107, 24, glint_offset=1)
    # Heavy commercial mirror bracket on right nose (x=108..110)
    cv.hline(108, 110, 17, P["kuro"][0])
    cv.rect(109, 18, 110, 23, P["kuro"][1])
    cv.vline(110, 18, 23, P["kuro"][0])

    # Multi-bar front tractor grille, LED headlights, step rungs & aluminum fuel tank
    for gy in range(26, 34, 2):
        cv.hline(105, 107, gy, P["kuro"][1])
        cv.hline(105, 107, gy + 1, P["steel"][4])
    cv.rect(105, 35, 108, 37, wh[6])
    cv.set(104, 35, P["orange"][4])
    cv.set(106, 38, P["yellow"][4])

    # Cylindrical aluminum diesel tank under tractor cab (x=83..91, y=34..39)
    cv.rect(83, 34, 91, 39, P["steel"][4])
    cv.hline(83, 91, 35, P["steel"][6])
    cv.hline(83, 91, 39, P["steel"][1])
    cv.vline(86, 34, 39, P["kuro"][1])
    cv.vline(89, 34, 39, P["kuro"][1])

    # 4-Axle Intermodal Rig Wheels:
    # Trailer rear tandems (cx=15, cx=28) + Tractor rear drive axle (cx=74) + Tractor steer axle (cx=98)
    draw_heavy_wheel(cv, 15, 41, r=5, rim_style="bus")
    draw_heavy_wheel(cv, 28, 41, r=5, rim_style="bus")
    draw_heavy_wheel(cv, 74, 41, r=5, rim_style="alloy")
    draw_heavy_wheel(cv, 98, 41, r=5, rim_style="alloy")
    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c19-truck-wingbody-s (6x2 = 96x32, 5-Ton Wing-Body Truck LEFT)
# ---------------------------------------------------------------------------

def gen_truck_wingbody_s() -> Image.Image:
    cv = Canvas(96, 32)
    draw_ground_shadow_side(cv, 4, 92, 28)

    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    b = P["blue"]

    # Chassis Frame, Side Underrun Guard Bars & Stainless Tool Box (x=10..91, y=22..26)
    cv.rect(10, 22, 91, 25, P["kuro"][1])
    # Twin aluminum side safety guard rails between axles (x=31..60, y=22..25)
    cv.hline(31, 60, 23, st[5])
    cv.hline(31, 60, 25, st[4])
    cv.vline(34, 22, 25, st[2])
    cv.vline(57, 22, 25, st[2])
    # Underbody stainless tool box (x=62..67, y=22..25)
    cv.box(62, 22, 67, 25, st[1], st[4])
    cv.set(64, 23, st[6])

    # A) 5-Ton Silver-and-White Aluminum Wing-Body Cargo Box (x=27..92, y=2..21)
    # Deep 7px 3/4 Wing-Body Roof Slab (y=2..8) with central longitudinal wing-hinge spine!
    cv.hline(27, 92, 2, st[1])
    cv.rect(28, 3, 91, 7, cw[4])
    cv.hline(28, 91, 3, cw[5])
    # Signature central hydraulic wing-hinge beam running down middle of roof (y=5)
    cv.hline(28, 91, 5, st[3])
    for hx in range(30, 90, 8):
        cv.set(hx, 5, st[5])
        cv.vline(hx, 3, 7, cw[3])
    cv.hline(27, 92, 8, wh[6])   # bright 3/4 front roof edge highlight!
    cv.hline(27, 92, 9, st[3])   # extruded aluminum upper corner rail

    # Upper Brushed-Silver Anodized Aluminum Wing Panel (y=10..16) with crisp panel seams
    for y in range(10, 17):
        row_c = cw[5] if (y in (10, 11, 15)) else cw[4]
        cv.hline(28, 91, y, row_c)
    for sx in range(38, 90, 11):
        cv.vline(sx, 10, 16, cw[3])
    # Clean Royal-Blue & Teal Commercial Logistics Brand Stripe across wing panel (y=13..14)
    cv.hline(30, 89, 13, b[4])
    cv.hline(30, 82, 14, P["teal"][3])
    cv.hline(83, 89, 14, P["orange"][4])  # parcel express chevron accent

    # Lower Fold-Down White Drop-Side Cargo Gates (y=17..21)
    cv.hline(28, 91, 17, st[2])  # horizontal wing-to-gate rubber seal seam!
    cv.rect(28, 18, 91, 20, wh[5])
    cv.hline(28, 91, 18, wh[6])
    # Center vertical support pillar splitting front & rear drop-gates (x=59..60)
    cv.vline(59, 10, 21, st[4])
    cv.vline(60, 10, 21, st[2])
    # Recessed steel paddle latches on drop-gates
    for lx in (33, 54, 65, 86):
        cv.rect(lx, 19, lx + 1, 20, st[3])
        cv.set(lx, 19, st[1])

    # Box vertical end pillars & yellow reflective rub-rail markers
    cv.vline(27, 2, 21, st[1])
    cv.vline(92, 2, 21, st[1])
    cv.hline(27, 92, 21, st[1])
    for mx in range(30, 91, 7):
        cv.set(mx, 21, P["yellow"][4])
    # Rear tail-lift pillar & red brake lights on right end
    cv.vline(92, 10, 20, st[4])
    cv.vline(91, 22, 25, P["kuro"][0])
    cv.set(92, 22, P["red"][4])
    cv.set(92, 23, P["orange"][4])

    # B) 5-Ton Cab-Over Commercial Tractor Cab + 3D Aerodynamic Roof Fairing facing LEFT (x=4..26)
    # Distinct 3/4 cab roof deck (x=7..25, y=7..10) + sculpted top wind-deflector pod (x=14..26, y=2..8)
    cv.hline(8, 15, 7, cw[0])
    cv.rect(7, 8, 25, 10, wh[5])
    cv.hline(8, 25, 8, wh[6])
    for x in range(14, 27):
        t = (x - 14) / 12.0
        y_top = int(round(7 - 5 * (t ** 0.7)))
        cv.vline(x, y_top, 8, cw[4])
        cv.set(x, y_top, cw[0])
        if y_top + 1 <= 8:
            cv.set(x, y_top + 1, wh[6])
        cv.set(x, 8, cw[2])      # 3D base crease where fairing mounts onto cab roof!
    cv.hline(6, 25, 10, wh[6])   # cab roof brow highlight
    cv.hline(6, 25, 11, cw[2])   # cab eave shadow

    # Cab Body facing LEFT (x=4..26, y=12..25)
    cv.rect(4, 12, 26, 25, wh[5])
    cv.hline(5, 25, 19, wh[6])
    cv.hline(5, 25, 20, b[4])    # matching logistics blue cab door stripe
    cv.hline(5, 25, 24, cw[2])

    cv.vline(26, 3, 25, cw[0])
    cv.vline(4, 14, 25, cw[0])
    cv.set(5, 12, cw[0])
    cv.set(5, 13, cw[0])
    cv.hline(4, 26, 25, P["kuro"][0])

    # Left Windshield + Cab Door Window + Protruding Mirror
    draw_window_pane(cv, 5, 13, 8, 18, glint_offset=1)
    cv.box(10, 12, 22, 18, P["kuro"][0], P["glass"][1])
    draw_window_pane(cv, 11, 13, 21, 17, glint_offset=2)
    cv.hline(2, 4, 13, P["kuro"][0])
    cv.rect(2, 14, 3, 17, P["kuro"][1])
    cv.vline(2, 14, 17, P["kuro"][0])
    cv.hline(20, 22, 21, P["kuro"][1])  # door handle

    # Front Left Headlight, Amber Turn Lamp & Boarding Step
    cv.rect(4, 21, 6, 23, wh[6])
    cv.set(7, 22, P["orange"][4])
    cv.rect(4, 24, 7, 25, P["kuro"][1])
    cv.set(5, 24, P["yellow"][4])

    # 5-Ton Commercial Axles (front steer cx=16, heavy rear drive cx=75)
    draw_heavy_wheel(cv, 16, 25, r=4, rim_style="bus")
    draw_heavy_wheel(cv, 75, 25, r=4, rim_style="bus")
    return cv.img


# ---------------------------------------------------------------------------
# Batch Manifest & 4x Labeled QA Sheet Builder
# ---------------------------------------------------------------------------

ITEMS = [
    ("mo2k-c19-bus-seoul-blue-s", "서울 파란 간선 시내버스 (6x2 →)", 6, 2, gen_bus_seoul_blue_s),
    ("mo2k-c19-bus-seoul-grn-s", "서울 초록 지선·마을버스 (6x2 ←)", 6, 2, gen_bus_seoul_grn_s),
    ("mo2k-c19-bus-red-expr-s", "광역 빨간 직행 좌석버스 (6x2 →)", 6, 2, gen_bus_red_expr_s),
    ("mo2k-c19-bus-seoul-blue-n", "서울 파란 시내버스 정면 472 (2x4 ↓)", 2, 4, gen_bus_seoul_blue_n),
    ("mo2k-c19-bus-tour-2fl-s", "시티투어 2층 빨간 관광버스 (7x3 →)", 7, 3, gen_bus_tour_2fl_s),
    ("mo2k-c19-bus-airport-lm-s", "인천공항 골드 리무진 버스 (7x3 ←)", 7, 3, gen_bus_airport_lm_s),
    ("mo2k-c19-truck-dump-yl-s", "건설현장 대형 덤프트럭 (6x2 →)", 6, 2, gen_truck_dump_yl_s),
    ("mo2k-c19-truck-mixer-cm-s", "공사장 레미콘 믹서트럭 (6x2 →)", 6, 2, gen_truck_mixer_cm_s),
    ("mo2k-c19-truck-semi-ct-s", "항만 대형 컨테이너 트레일러 (7x3 →)", 7, 3, gen_truck_semi_ct_s),
    ("mo2k-c19-truck-wingbody-s", "물류 5톤 화이트 윙바디 트럭 (6x2 ←)", 6, 2, gen_truck_wingbody_s),
]


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/home/main/.local/share/fonts/NanumSquareNeo-cBd.ttf",
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for fp in candidates:
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    return ImageFont.load_default()


def build_preview_4x(rendered: list[tuple[str, str, int, int, Image.Image]]) -> Image.Image:
    scale = 4
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    cell_w = 520
    cell_h = 310
    pad = 24
    header_h = 64

    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 16
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 16 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (26, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    font_title = load_font(20)
    font_id = load_font(14)
    font_sub = load_font(13)

    draw.text(
        (pad, 18),
        "Modern Objects 2000 — c19_b05 (bus-side 6x2/7x3 & bus-nose 2x4) · 4x QA Sheet",
        fill=(242, 238, 234, 255),
        font=font_title,
    )

    for idx, (item_id, name_ko, tw, th, img) in enumerate(rendered):
        r_idx = idx // cols
        c_idx = idx % cols
        cx0 = pad + c_idx * (cell_w + 16)
        cy0 = header_h + r_idx * (cell_h + 16)

        draw.rounded_rectangle(
            [cx0, cy0, cx0 + cell_w, cy0 + cell_h],
            radius=8,
            fill=(38, 36, 52, 255),
            outline=(76, 74, 94, 255),
            width=1,
        )

        # Header labels
        draw.text((cx0 + 14, cy0 + 10), f"{idx + 1:02d}. {item_id}", fill=(160, 192, 224, 255), font=font_id)
        draw.text(
            (cx0 + 14, cy0 + 30),
            f"{name_ko}  [{tw}x{th} tiles = {tw * 16}x{th * 16}px]",
            fill=(220, 216, 224, 255),
            font=font_sub,
        )

        # 4x Stage with 16px*4 = 64px tile grid overlay behind sprite
        up_w, up_h = img.width * scale, img.height * scale
        sx = cx0 + (cell_w - up_w) // 2
        sy = cy0 + 58 + (cell_h - 70 - up_h) // 2

        # Checkerboard + 64px tile boundary lines inside sprite footprint
        for ty in range(th):
            for tx in range(tw):
                bx0 = sx + tx * 16 * scale
                by0 = sy + ty * 16 * scale
                bg = (52, 50, 66, 255) if (tx + ty) % 2 == 0 else (45, 43, 58, 255)
                draw.rectangle([bx0, by0, bx0 + 64 - 1, by0 + 64 - 1], fill=bg)
        draw.rectangle([sx - 1, sy - 1, sx + up_w, sy + up_h], outline=(96, 94, 118, 255), width=1)

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (sx, sy))

        # Also show actual 1x sprite in top-right corner of card
        x1_x = cx0 + cell_w - img.width - 14
        x1_y = cy0 + 12
        draw.rectangle([x1_x - 2, x1_y - 2, x1_x + img.width + 1, x1_y + img.height + 1], fill=(52, 50, 66, 255))
        sheet.alpha_composite(img, (x1_x, x1_y))

    return sheet


def verify_self(img: Image.Image, item_id: str, exp_w: int, exp_h: int) -> None:
    assert img.size == (exp_w, exp_h), f"{item_id}: expected {(exp_w, exp_h)}, got {img.size}"
    px = img.load()
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a} at {(x, y)}"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at {(x, y)}"
                assert (r, g, b) in ALLOWED_RGB, f"{item_id}: palette violation {(r, g, b)} at {(x, y)}"
    assert opaque > 0, f"{item_id}: empty sprite"


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, int, int, Image.Image]] = []

    for item_id, name_ko, tw, th, fn in ITEMS:
        img = fn()
        verify_self(img, item_id, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        rendered.append((item_id, name_ko, tw, th, img))
        print(f"[OK] {item_id}.png ({img.width}x{img.height})")

    sheet = build_preview_4x(rendered)
    sheet.save(PREVIEW_PATH, format="PNG")
    print(f"[OK] preview_4x.png ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    main()
