#!/usr/bin/env python3
"""Pure 1-Pass Carbon Medium generator — Worker W02 Steampunk v3 Vehicles & Carriages.

Outputs 6 strict 3/4 top-down Victorian & Aether-Steam vehicles locked to
`tiledata/steampunk-city/steampunk-fable-master.json` (`pv=0, av=0, pure_black=0`, zero text):
  1. sp-ogv2-v3-steam-omnibus-r.png       (96x48, 6x3 double-decker steam omnibus, right 3/4)
  2. sp-ogv2-v3-hansom-cab-r.png          (64x32, 4x2 car-side, body width 58px, right 3/4)
  3. sp-ogv2-v3-royal-coupe-cobalt-r.png  (64x32, 4x2 car-side, body width 58px, right 3/4)
  4. sp-ogv2-v3-royal-coupe-nose.png      (32x48, 2x3 car-nose, body width 27px, front 3/4)
  5. sp-ogv2-v3-foundry-lorry-copper-r.png(80x32, 5x2 truck-side, Porter-anchored, right 3/4)
  6. sp-ogv2-v3-delivery-tricycle-r.png   (32x32, 2x2 bike-side, postal tricycle, right 3/4)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "tiledata/steampunk-city/steampunk-fable-master.json"
OUT_DIR = ROOT / "tiledata/steampunk-city/ogv2-v3-fullspectrum/pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes]
        for name, hexes in raw.items()
    }


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r, g, b = self.ramps[ramp][idx]
        return (r, g, b, 255)

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = self.c(ramp, idx)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            col = self.c(ramp, idx)
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = col

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            col = self.c(ramp, idx)
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.pix[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, ramp, idx)

    def line(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, ramp, idx)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, ramp: str, idx: int) -> None:
        col = self.c(ramp, idx)
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry)))
        x0 = max(0, int(math.floor(cx - rx)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx)))
        for y in range(y0, y1 + 1):
            ny = (y - cy) / ry if ry > 0 else 0.0
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.pix[x, y] = col

    def poly(self, pts: list[tuple[float, float]], ramp: str, idx: int) -> None:
        col = self.c(ramp, idx)
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            scan_y = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                    xs.append(x1 + (scan_y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(self.w - 1, int(math.floor(xs[i + 1])))
                for x in range(xa, xb + 1):
                    self.pix[x, y] = col

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path, format="PNG")


# =============================================================================
# Shared Steampunk Coachwork, Spoked Brass Wheels, Shadows & Glazed Windows
# =============================================================================

def draw_two_step_shadow(cv: Canvas, x0: int, x1: int, y_base: int, tall: bool = False) -> None:
    """Two-step boiler_soot / asphalt ground contact shadow shifted +1px bottom-right."""
    if tall:
        cv.hline(x0 + 3, x1 - 1, y_base - 2, "asphalt", 0)
        cv.hline(x0 + 1, x1 + 1, y_base - 1, "asphalt", 0)
        cv.hline(x0, x1 + 1, y_base, "asphalt", 0)
        cv.hline(x0 + 2, x1, y_base + 1, "asphalt", 0)
        cv.rect(x0 + 3, y_base - 1, x1 - 1, y_base, "boiler_soot", 0)
        cv.hline(x0 + 5, x1 - 3, y_base + 1, "boiler_soot", 0)
    else:
        cv.hline(x0 + 2, x1 - 1, y_base - 2, "asphalt", 0)
        cv.rect(x0 + 1, y_base - 1, x1, y_base + 1, "asphalt", 0)
        cv.px(x0, y_base, "asphalt", 0)
        cv.px(x1 + 1, y_base, "asphalt", 0)
        cv.rect(x0 + 2, y_base - 1, x1 - 1, y_base, "boiler_soot", 0)
        cv.hline(x0 + 3, x1 - 2, y_base + 1, "boiler_soot", 1)


def draw_spoked_brass_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    dark_back: bool = False,
    heavy_hub: bool = False,
    fender_ramp: str | None = None,
    fender_lit: int = 8,
    fender_mid: int = 5,
) -> None:
    """Round iron-shod tire + spoked gunmetal/silver-steel rim + optional sculpted wheel-arch."""
    if dark_back:
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d = math.hypot(x - cx, y - cy)
                if r - 1.1 <= d <= r + 0.42:
                    cv.px(x, y, "boiler_soot", 0 if y >= cy else 2)
                elif d < r - 1.1 and (x == cx or y == cy or abs(x - cx) == abs(y - cy)):
                    cv.px(x, y, "prussian_iron", 3)
        cv.px(cx, cy, "tarnished_silver", 7)
        return

    # Optional rounded wheel-well shadow gap + curved fender lip above tire
    if fender_ramp is not None:
        arch_r = r + 1.35
        for y in range(cy - r - 2, cy + 2):
            for x in range(cx - r - 2, cx + r + 3):
                d = math.hypot(x - cx, y - cy)
                if r + 0.35 < d <= arch_r:
                    cv.px(x, y, "boiler_soot", 0)
                elif arch_r < d <= arch_r + 1.05 and y <= cy:
                    shade = fender_lit if (y < cy - 1 and x <= cx + 1) else fender_mid
                    cv.px(x, y, fender_ramp, shade)

    # Clear interior disc to deep wheel-well shadow so spokes read crisply
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if math.hypot(x - cx, y - cy) <= r - 0.8:
                cv.px(x, y, "boiler_soot", 0)

    # 8-spoke forged silver-steel & gunmetal star (cardinal + 45-degree diagonals)
    for step in range(-r + 1, r):
        s_idx = 10 if step < 0 else 7
        cv.px(cx + step, cy, "tarnished_silver", s_idx)
        cv.px(cx, cy + step, "tarnished_silver", s_idx)
    diag = max(1, int(round((r - 1) * 0.72)))
    for step in range(-diag, diag + 1):
        cv.px(cx + step, cy + step, "pewter_zinc", 8 if step <= 0 else 5)
        cv.px(cx + step, cy - step, "pewter_zinc", 9 if step <= 0 else 6)

    # Outer vulcanized boiler_soot tire + inner silver-pewter felloe ring
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if r - 0.85 <= d <= r + 0.42:
                if x <= cx and y < cy:
                    cv.px(x, y, "boiler_soot", 3)
                elif y >= cy + r - 1:
                    cv.px(x, y, "boiler_soot", 0)
                else:
                    cv.px(x, y, "boiler_soot", 1)
            elif r - 1.75 <= d < r - 0.85 and r >= 5:
                cv.px(x, y, "tarnished_silver", 10 if (x + y <= cx + cy) else 6)

    # Gleaming silver-steel & copper hubcap
    if heavy_hub or r >= 5:
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, "pewter_zinc", 7)
        cv.px(cx - 1, cy - 1, "tarnished_silver", 12)
        cv.px(cx, cy, "burnished_copper", 9)
        cv.px(cx + 1, cy + 1, "prussian_iron", 3)
    else:
        cv.px(cx, cy, "tarnished_silver", 12)
        cv.px(cx - 1, cy, "pewter_zinc", 9)
        cv.px(cx, cy - 1, "tarnished_silver", 10)


def paint_steampunk_glass(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    gleam_x: int,
    *,
    warm_interior: bool = False,
    seat_velvet: bool = False,
) -> None:
    """Glazed Victorian window with cool sapphire/slate depth & diagonal cyan/white glint."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(x0, x1 + 1):
            if seat_velvet and y >= y1 - 1:
                cv.px(x, y, "burgundy_velvet", 6 if y == y1 - 1 else 4)
            elif warm_interior and y == y0 + 1 and (x - x0) in (2, 3, x1 - x0 - 2):
                cv.px(x, y, "stained_sapphire", 8)
            else:
                cv.px(x, y, "stained_sapphire", 5 if y <= y0 + 1 else 3)

            rel = (x - gleam_x) + dy
            if rel == 0:
                cv.px(x, y, "coolwhite" if y <= y0 + 2 else "aether_cyan", 5 if y <= y0 + 2 else 10)
            elif rel == 1:
                cv.px(x, y, "aether_cyan", 9)
            elif rel == 4:
                cv.px(x, y, "welsh_blue_slate", 8)


def draw_steam_puff(cv: Canvas, puffs: list[tuple[float, float, float, float]]) -> None:
    """Crisp binary-alpha multi-lobed steam wisp with sunlit white crown & coolwhite base."""
    for cx, cy, rx, ry in puffs:
        cv.ellipse(cx, cy + 0.4, rx, ry, "coolwhite", 2)
        cv.ellipse(cx, cy, rx * 0.85, ry * 0.85, "coolwhite", 4)
        cv.ellipse(cx - 0.3, cy - 0.3, max(0.8, rx * 0.6), max(0.7, ry * 0.6), "white", 6)


def draw_brass_lamp(cv: Canvas, x: int, y: int, right_facing: bool = True) -> None:
    """Compact glowing aether_cyan / coolwhite Victorian silver-pewter arc-lamp headlight."""
    if right_facing:
        cv.rect(x, y, x + 2, y + 2, "pewter_zinc", 7)
        cv.px(x, y, "tarnished_silver", 11)
        cv.px(x, y + 2, "prussian_iron", 3)
        cv.vline(x + 2, y, y + 2, "aether_cyan", 10)
        cv.px(x + 2, y + 1, "coolwhite", 5)
        cv.px(x + 1, y + 1, "aether_cyan", 9)
    else:
        cv.rect(x, y, x + 2, y + 2, "pewter_zinc", 7)
        cv.vline(x, y, y + 2, "aether_cyan", 10)
        cv.px(x, y + 1, "coolwhite", 5)


# =============================================================================
# 1. sp-ogv2-v3-steam-omnibus-r.png (96x48, 6x3 tiles, Right 3/4)
# =============================================================================

def gen_steam_omnibus_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(96, 48, ramps)

    # 1) 2-Step Ground Contact Shadow (y=41..45)
    draw_two_step_shadow(cv, 6, 91, 44, tall=True)

    # 2) Far-side wheels & copper/iron steam undercarriage (3/4 depth)
    draw_spoked_brass_wheel(cv, 24, 37, 5, dark_back=True)
    draw_spoked_brass_wheel(cv, 74, 38, 4, dark_back=True)
    cv.rect(18, 36, 80, 39, "boiler_soot", 1)
    cv.hline(20, 78, 36, "prussian_iron", 2)
    # Underslung russet-copper steam cylinder & gleaming piston rod between axles
    cv.rect(38, 37, 52, 40, "burnished_copper", 5)
    cv.hline(39, 51, 38, "burnished_copper", 9)
    cv.hline(38, 52, 40, "burnished_copper", 2)
    cv.vline(42, 37, 40, "tarnished_silver", 10)
    cv.vline(48, 37, 40, "tarnished_silver", 10)
    cv.hline(53, 66, 38, "tarnished_silver", 11)
    cv.hline(53, 66, 39, "pewter_zinc", 5)

    # 3) Curved 3/4 Upper Open-Top Deck (y=5..16 — 12px visible 3/4 deck plane!)
    # Slanted 3/4 deck floor (north edge x=15..71 y=7, south edge x=17..74 y=15)
    cv.poly([(15, 7), (71, 7), (74, 15), (16, 15)], "walnut_burl", 5)
    cv.hline(16, 70, 8, "walnut_burl", 7)
    cv.hline(16, 72, 11, "walnut_burl", 4)
    cv.hline(17, 73, 14, "walnut_burl", 6)

    # Far-side (north) ornate wrought-iron & silver-steel safety railing (y=5..7)
    cv.hline(16, 70, 5, "tarnished_silver", 10)
    cv.hline(16, 70, 6, "prussian_iron", 4)
    for rx in range(17, 71, 4):
        cv.vline(rx, 5, 7, "pewter_zinc", 8)
    cv.px(16, 4, "tarnished_silver", 13)
    cv.px(70, 4, "tarnished_silver", 13)

    # 4 Rows of angled 3/4 walnut_burl passenger benches on upper deck (x=23, 34, 45, 56)
    for bx in (23, 34, 45, 56):
        # Bench seat cushion/slats visible from 3/4 top-down
        cv.poly([(bx + 1, 8), (bx + 6, 8), (bx + 8, 13), (bx + 3, 13)], "walnut_burl", 6)
        cv.line(bx + 2, 9, bx + 4, 13, "walnut_burl", 8)
        # Angled backrest with sunlit top rail
        cv.line(bx, 7, bx + 2, 13, "walnut_burl", 3)
        cv.line(bx + 1, 7, bx + 3, 13, "teak_varnish", 8)
        cv.line(bx + 2, 7, bx + 4, 13, "walnut_burl", 9)
        # Silver-steel armrest bracket
        cv.px(bx + 4, 12, "tarnished_silver", 11)
        cv.px(bx + 5, 13, "pewter_zinc", 8)

    # Front curved upper-deck wind-deflector apron (x=66..75, y=6..15)
    cv.poly([(67, 6), (72, 7), (75, 14), (70, 15)], "crimson_enamel", 7)
    cv.line(71, 7, 75, 14, "crimson_enamel", 9)
    cv.line(72, 7, 76, 14, "tarnished_silver", 11)
    cv.line(67, 6, 71, 7, "tarnished_silver", 12)

    # Near-side (south) ornate silver-steel & wrought-iron safety railing & crimson valance (y=12..17)
    cv.hline(18, 74, 12, "tarnished_silver", 12)
    cv.hline(18, 74, 13, "prussian_iron", 5)
    for rx in range(19, 74, 3):
        cv.vline(rx, 12, 15, "pewter_zinc", 9 if rx % 6 == 1 else 6)
        if rx + 1 < 74:
            cv.px(rx + 1, 14, "tarnished_silver", 10)
    cv.px(18, 11, "coolwhite", 5)
    cv.px(46, 11, "tarnished_silver", 13)
    cv.px(74, 11, "coolwhite", 5)
    # Beveled crimson cornice board with silver filigree dots (zero text!)
    cv.hline(17, 75, 15, "crimson_enamel", 8)
    cv.hline(16, 75, 16, "crimson_enamel", 5)
    for fx in range(21, 72, 4):
        cv.px(fx, 15, "coolwhite", 4)
        cv.px(fx + 2, 16, "tarnished_silver", 9)
    cv.hline(16, 75, 17, "tarnished_silver", 11)

    # 4) Lower Saloon — Coolwhite Window Band (y=18..28) & Crimson Belly (y=29..38)
    # Coolwhite & Portland-Ivory upper coach body (x=15..76, y=18..28)
    cv.rect(16, 18, 75, 27, "coolwhite", 4)
    cv.hline(16, 75, 18, "coolwhite", 5)
    cv.hline(16, 75, 27, "coolwhite", 2)
    cv.vline(15, 17, 28, "portland_ivory", 1)
    cv.vline(76, 18, 28, "portland_ivory", 2)

    # 4 Arched Glazed Saloon Windows (x=19..28, 31..40, 43..52, 55..64, y=19..26)
    for wx0 in (19, 31, 43, 55):
        wx1 = wx0 + 9
        # Wrought-iron & silver arched window frame
        cv.rect(wx0, 19, wx1, 26, "prussian_iron", 3)
        cv.hline(wx0 + 1, wx1 - 1, 19, "pewter_zinc", 9)
        # Beveled Victorian arch corners in coolwhite
        cv.px(wx0, 19, "coolwhite", 3)
        cv.px(wx1, 19, "coolwhite", 2)
        paint_steampunk_glass(
            cv,
            wx0 + 1,
            20,
            wx1 - 1,
            25,
            gleam_x=wx0 + 3,
            warm_interior=True,
            seat_velvet=True,
        )
        # Upper arched transom muntin bar in wrought-iron
        cv.hline(wx0 + 1, wx1 - 1, 21, "prussian_iron", 4)
        cv.px(wx0 + 1, 20, "pewter_zinc", 7)
        cv.px(wx1 - 1, 20, "pewter_zinc", 7)

    # Front Driver's Open/Glazed Cab Bay (x=67..75, y=19..27)
    cv.rect(67, 19, 74, 26, "boiler_soot", 1)
    paint_steampunk_glass(cv, 68, 20, 73, 24, gleam_x=69)
    # Raked front glass windshield edge (x=74..76, y=19..25)
    for wy in range(19, 26):
        cv.px(75, wy, "aether_cyan" if wy <= 21 else "glass", 10 if wy <= 21 else 4)
        cv.px(76, wy, "tarnished_silver", 10)
    # Teak & steel helm wheel inside driver cab
    cv.line(70, 26, 72, 22, "tarnished_silver", 11)
    cv.line(71, 22, 73, 23, "teak_varnish", 9)
    draw_brass_lamp(cv, 74, 24, right_facing=True)

    # Forged silver waist rail + Royal Crimson beveled tumblehome lower saloon (y=28..38)
    cv.hline(15, 76, 28, "tarnished_silver", 12)
    cv.hline(15, 76, 29, "crimson_enamel", 9)
    cv.hline(15, 76, 30, "crimson_enamel", 8)
    cv.rect(15, 31, 76, 34, "crimson_enamel", 6)
    cv.hline(16, 75, 35, "crimson_enamel", 4)
    cv.hline(17, 75, 36, "crimson_enamel", 2)
    cv.hline(18, 74, 37, "crimson_enamel", 0)
    # Recessed Victorian coachwork molding panels (pure geometric trim, zero text)
    for px0, px1 in [(34, 48), (50, 64)]:
        cv.rect(px0, 31, px1, 34, "crimson_enamel", 5)
        cv.hline(px0 + 1, px1 - 1, 31, "tarnished_silver", 10)
        cv.hline(px0 + 1, px1 - 1, 34, "pewter_zinc", 6)
        cv.vline(px0, 31, 34, "tarnished_silver", 9)
        cv.vline(px1, 31, 34, "pewter_zinc", 6)
        cv.hline(px0 + 3, px1 - 3, 32, "coolwhite", 5)

    # 5) Rear Curved Boarding Platform, Spiral Staircase & Steel Grab-Pole (x=4..17, y=11..38)
    # Open rear conductor platform & lower stepboard (x=5..16, y=35..38)
    cv.rect(5, 35, 16, 37, "walnut_burl", 5)
    cv.hline(5, 16, 35, "teak_varnish", 9)
    cv.hline(4, 16, 38, "crimson_enamel", 0)
    cv.vline(4, 34, 37, "crimson_enamel", 2)
    # Rear saloon entry doorway arch (x=11..15, y=19..34)
    cv.rect(11, 19, 15, 34, "walnut_burl", 2)
    cv.rect(12, 20, 14, 27, "stained_sapphire", 5)
    cv.px(13, 21, "aether_cyan", 10)

    # Sweeping curved staircase stringer & stepped teak treads spiraling up (x=5..16, y=13..35)
    stair_steps = [
        (6, 11, 33),
        (7, 12, 30),
        (8, 13, 27),
        (9, 14, 24),
        (11, 16, 21),
        (13, 17, 18),
        (14, 18, 15),
    ]
    for sx0, sx1, sy in stair_steps:
        cv.hline(sx0, sx1, sy, "teak_varnish", 9)
        cv.hline(sx0, sx1, sy + 1, "crimson_enamel", 6)
        cv.px(sx0 - 1, sy, "crimson_enamel", 0)
        cv.px(sx0 - 1, sy + 1, "crimson_enamel", 0)
    # Curved outer crimson modesty shield & sweeping silver-steel handrail
    cv.line(5, 33, 14, 14, "crimson_enamel", 7)
    cv.line(5, 30, 14, 12, "tarnished_silver", 12)
    cv.line(6, 30, 15, 12, "pewter_zinc", 8)
    # Vertical floor-to-ceiling forged-silver conductor grab-pole (x=15, y=16..37)
    cv.vline(15, 16, 37, "tarnished_silver", 12)
    cv.vline(16, 18, 36, "pewter_zinc", 6)
    # Rear ruby tail-lantern
    cv.rect(4, 31, 5, 33, "stained_ruby", 9)
    cv.px(4, 32, "stained_ruby", 12)

    # 6) Sculpted Front Russet-Copper Boiler Nose, Copper Chimney & Steam Puff (x=76..91)
    # Trailing multi-lobed white steam puffs drifting back-left (x=66..82, y=2..8)
    draw_steam_puff(
        cv,
        [
            (79.5, 6.2, 2.2, 1.5),
            (75.5, 4.6, 3.2, 2.0),
            (70.5, 3.6, 2.6, 1.7),
            (66.5, 3.2, 1.6, 1.2),
        ],
    )

    # Tall Flared Terracotta/Oxblood Copper Chimney Stack (x=81..85, y=8..23)
    cv.rect(81, 10, 85, 23, "terracotta_ornament", 6)
    cv.vline(81, 10, 23, "oxblood_brick", 4)
    cv.vline(82, 10, 23, "terracotta_ornament", 9)
    cv.vline(83, 10, 23, "burnished_copper", 10)
    cv.vline(85, 10, 23, "oxblood_brick", 2)
    cv.hline(80, 86, 16, "tarnished_silver", 10)
    cv.px(82, 16, "coolwhite", 5)
    # Flared Victorian crown with 3/4 oval soot bore
    cv.rect(79, 8, 87, 10, "terracotta_ornament", 8)
    cv.hline(80, 86, 8, "boiler_soot", 0)
    cv.hline(79, 87, 9, "tarnished_silver", 11)
    cv.hline(80, 86, 10, "oxblood_brick", 4)

    # 3/4 Cylindrical Russet-Copper & Oxblood Boiler Bonnet (x=76..90, y=22..36)
    # Top 3/4 curved boiler plane (y=22..26)
    cv.poly([(76, 22), (88, 23), (90, 26), (76, 26)], "terracotta_ornament", 8)
    cv.hline(77, 87, 23, "burnished_copper", 10)
    cv.hline(78, 88, 24, "terracotta_ornament", 10)
    cv.hline(77, 87, 22, "oxblood_brick", 0)
    # Side cylindrical russet-copper belly & silver-steel boiler straps (y=27..36)
    cv.rect(76, 27, 89, 35, "terracotta_ornament", 6)
    cv.hline(76, 89, 27, "burnished_copper", 9)
    cv.hline(76, 89, 28, "terracotta_ornament", 7)
    cv.hline(76, 89, 33, "oxblood_brick", 5)
    cv.hline(76, 89, 35, "oxblood_brick", 3)
    cv.hline(76, 89, 36, "oxblood_brick", 0)
    for bx in (79, 86):
        cv.vline(bx, 23, 35, "tarnished_silver", 10)
        cv.px(bx, 24, "coolwhite", 5)
        cv.px(bx, 28, "tarnished_silver", 12)
    # Louvered side vents & red-ember furnace firebox peephole
    for lx in (81, 83, 84):
        cv.vline(lx, 29, 32, "oxblood_brick", 2)
    cv.rect(77, 30, 78, 32, "boiler_soot", 0)
    cv.px(77, 31, "furnace_ember", 9)
    cv.px(78, 31, "furnace_ember", 7)

    # Arched Gunmetal/Silver-Steel Radiator Nose & Cool Arc-Lamp Headlamps (x=88..92, y=24..36)
    cv.rect(88, 25, 90, 35, "pewter_zinc", 8)
    cv.vline(89, 26, 34, "boiler_soot", 1)
    cv.vline(90, 25, 35, "tarnished_silver", 12)
    cv.vline(91, 26, 35, "prussian_iron", 3)
    draw_brass_lamp(cv, 89, 26, right_facing=True)
    cv.hline(89, 92, 35, "tarnished_silver", 10)

    # 7) Sculpted Fender Wheel-Arches & Spoked Brass Wheels
    draw_spoked_brass_wheel(
        cv, 26, 38, 6, heavy_hub=True, fender_ramp="crimson_enamel", fender_lit=9, fender_mid=5
    )
    draw_spoked_brass_wheel(
        cv, 80, 39, 5, heavy_hub=True, fender_ramp="crimson_enamel", fender_lit=9, fender_mid=5
    )
    return cv


# =============================================================================
# 2. sp-ogv2-v3-hansom-cab-r.png (64x32, 4x2 car-side, body width 58px: x=3..60)
# =============================================================================

def gen_hansom_cab_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)

    # 1) 2-Step Ground Contact Shadow (y=27..30, within x=4..60)
    draw_two_step_shadow(cv, 5, 59, 29)

    # Far-side wheels & iron axle peeking in 3/4 depth
    draw_spoked_brass_wheel(cv, 19, 22, 4, dark_back=True)
    draw_spoked_brass_wheel(cv, 47, 23, 3, dark_back=True)
    cv.rect(14, 23, 53, 25, "boiler_soot", 1)
    cv.hline(25, 45, 24, "pewter_zinc", 7)

    # 2) Rear Vertical Burnished-Copper Micro-Boiler & Pressure Gauge (x=3..16, y=4..24)
    # Steam wisp above micro-boiler flue (x=3..8, y=3..6)
    draw_steam_puff(cv, [(7.5, 5.0, 1.5, 1.1), (4.8, 3.8, 1.8, 1.2)])
    # Slim silver-pewter flue pipe (x=8..10, y=6..11)
    cv.rect(8, 6, 10, 11, "pewter_zinc", 8)
    cv.vline(9, 6, 11, "tarnished_silver", 12)
    cv.hline(7, 11, 6, "tarnished_silver", 10)

    # Round Silver Pressure Gauge at (x=12..15, y=7..10)
    cv.rect(12, 7, 15, 10, "tarnished_silver", 9)
    cv.rect(13, 8, 14, 9, "white", 6)
    cv.px(13, 8, "crimson_enamel", 7)
    cv.px(12, 7, "coolwhite", 5)

    # Boiler support bracket at x=3..16, y=22..24 (starts strictly at x=3!)
    cv.rect(3, 22, 16, 24, "prussian_iron", 1)
    cv.hline(3, 15, 22, "tarnished_silver", 9)
    cv.vline(3, 21, 24, "prussian_iron", 0)

    # Vertical cylindrical burnished_copper micro-boiler (x=5..14, y=10..22)
    cv.ellipse(9.5, 11.5, 4.6, 2.0, "burnished_copper", 8)
    cv.hline(7, 12, 10, "burnished_copper", 10)
    cv.hline(7, 12, 9, "burnished_copper", 0)
    cv.rect(5, 12, 14, 21, "burnished_copper", 6)
    cv.vline(5, 12, 21, "burnished_copper", 1)
    cv.vline(6, 12, 21, "burnished_copper", 8)
    cv.vline(7, 12, 21, "burnished_copper", 10)
    cv.vline(8, 12, 21, "burnished_copper", 11)
    cv.vline(12, 12, 21, "burnished_copper", 4)
    cv.vline(13, 12, 21, "burnished_copper", 2)
    cv.vline(14, 12, 21, "burnished_copper", 0)
    # Riveted silver-steel boiler bands & firebox ember grate
    for by in (13, 18, 21):
        cv.hline(5, 14, by, "tarnished_silver", 10)
        cv.px(7, by, "coolwhite", 5)
        cv.px(11, by, "pewter_zinc", 8)
    cv.rect(7, 19, 10, 20, "boiler_soot", 0)
    cv.px(8, 19, "furnace_ember", 9)
    cv.px(9, 20, "furnace_ember", 7)

    # 3) Curved 3/4 Oiled-Leather Folding Hood Top-Plane (x=16..42, y=3..11 — 9px top plane!)
    cv.poly([(18, 3), (38, 3), (42, 10), (15, 10)], "oiled_leather", 7)
    cv.hline(18, 38, 3, "oiled_leather", 0)
    cv.hline(18, 38, 4, "oiled_leather", 11)
    cv.hline(17, 39, 5, "oiled_leather", 10)
    cv.hline(17, 40, 6, "oiled_leather", 9)
    cv.line(18, 3, 15, 10, "oiled_leather", 0)
    cv.line(38, 3, 42, 10, "oiled_leather", 1)
    # Angled 3/4 stitched folding hood ribs
    for rx in (23, 29, 35):
        cv.line(rx, 4, rx - 1, 9, "oiled_leather", 4)
        cv.line(rx + 1, 4, rx, 9, "oiled_leather", 10)
    # Scalloped burgundy_velvet & silver front canopy valance (y=10..11)
    cv.hline(16, 42, 10, "tarnished_silver", 11)
    for vx in range(16, 43):
        cv.px(vx, 11, "burgundy_velvet", 8 if vx % 2 == 0 else 4)

    # 4) Sculpted Burgundy-Velvet & Walnut-Burl Cab Cabin (x=15..44, y=11..25)
    # Curved coachwork silhouette (swept rounded back at x=15..17, curved apron front x=41..44)
    cv.poly([(16, 11), (41, 11), (44, 18), (43, 24), (17, 24), (15, 18)], "walnut_burl", 6)
    cv.line(16, 11, 15, 18, "walnut_burl", 0)
    cv.line(15, 18, 17, 24, "burgundy_velvet", 0)

    # Silver-steel folding S-iron landau bar on rear leather pillar (x=17..21, y=8..14)
    cv.line(18, 8, 21, 13, "tarnished_silver", 11)
    cv.px(18, 8, "coolwhite", 5)
    cv.px(21, 13, "tarnished_silver", 12)

    # Beveled Silver-Framed Cabin Window (x=22..33, y=12..17) + Open Front Arch (x=35..41)
    cv.rect(22, 12, 33, 17, "pewter_zinc", 8)
    cv.hline(23, 32, 12, "tarnished_silver", 11)
    cv.px(22, 12, "walnut_burl", 7)
    cv.px(33, 12, "walnut_burl", 5)
    paint_steampunk_glass(cv, 23, 13, 32, 16, gleam_x=25, warm_interior=True, seat_velvet=True)

    # Open front passenger aperture under hood (x=35..41, y=12..17)
    cv.rect(35, 12, 40, 17, "boiler_soot", 1)
    # Plush burgundy velvet backrest & silver grab-rail visible inside
    cv.rect(35, 14, 37, 17, "burgundy_velvet", 7)
    cv.px(36, 14, "burgundy_velvet", 9)
    cv.vline(34, 12, 18, "walnut_burl", 8)
    cv.vline(41, 11, 18, "tarnished_silver", 11)

    # Lower Sculpted Burgundy-Velvet Belly & Walnut Frame (x=17..44, y=18..24)
    cv.hline(17, 43, 18, "tarnished_silver", 11)
    cv.hline(17, 44, 19, "burgundy_velvet", 8)
    cv.rect(17, 20, 43, 22, "burgundy_velvet", 6)
    cv.hline(18, 43, 23, "burgundy_velvet", 3)
    cv.hline(19, 42, 24, "burgundy_velvet", 0)
    # Walnut burl inlaid scroll panel on lower door (x=26..39, y=20..22)
    cv.rect(27, 20, 38, 22, "walnut_burl", 5)
    cv.hline(28, 37, 20, "walnut_burl", 8)
    cv.hline(29, 36, 21, "tarnished_silver", 10)

    # Cool arc-lamp carriage lamp mounted on cab brow pillar (x=41..44, y=12..15)
    draw_brass_lamp(cv, 42, 12, right_facing=True)
    cv.px(43, 15, "tarnished_silver", 9)

    # 5) Front Clockwork Steering Cowl & Nose Lamp (x=44..60, y=15..24 — exact right edge x=60!)
    # 3/4 Sloped Walnut & Silver Clockwork Bonnet Top-Plane (x=44..58, y=15..18)
    cv.poly([(44, 15), (56, 16), (59, 18), (44, 18)], "walnut_burl", 7)
    cv.hline(45, 55, 16, "walnut_burl", 9)
    cv.hline(45, 57, 17, "tarnished_silver", 10)
    cv.hline(45, 56, 15, "walnut_burl", 0)

    # Side Clockwork Gear Escapement Bay & Curved Steel Dash Scroll (x=44..60, y=19..24)
    cv.rect(44, 19, 58, 23, "walnut_burl", 4)
    cv.hline(44, 57, 24, "walnut_burl", 0)
    # Visible recessed silver-steel clockwork gearwheel & russet-copper spring coil (x=46..53, y=19..22)
    cv.rect(46, 19, 53, 22, "boiler_soot", 0)
    cv.rect(47, 20, 50, 21, "tarnished_silver", 10)
    cv.px(48, 19, "coolwhite", 5)
    cv.px(48, 22, "pewter_zinc", 7)
    cv.px(51, 20, "burnished_copper", 9)
    cv.px(52, 21, "burnished_copper", 7)
    # Swept front forged-silver swan-neck bumper & cool front carriage lamp (ending at x=60!)
    cv.vline(58, 17, 23, "tarnished_silver", 11)
    cv.vline(59, 18, 23, "pewter_zinc", 6)
    draw_brass_lamp(cv, 58, 17, right_facing=True)  # x=58..60!
    cv.px(60, 22, "tarnished_silver", 12)
    cv.px(59, 23, "pewter_zinc", 8)

    # 6) Fender Arches & Classic Hansom Spoked Silver-Steel Wheels (rear r=5, front r=4)
    draw_spoked_brass_wheel(
        cv, 21, 24, 5, heavy_hub=True, fender_ramp="burgundy_velvet", fender_lit=9, fender_mid=5
    )
    draw_spoked_brass_wheel(
        cv, 50, 25, 4, heavy_hub=False, fender_ramp="burgundy_velvet", fender_lit=9, fender_mid=5
    )
    return cv


# =============================================================================
# 3. sp-ogv2-v3-royal-coupe-cobalt-r.png (64x32, 4x2 car-side, body width 58px: x=3..60)
# =============================================================================

def gen_royal_coupe_cobalt_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)

    # 1) 2-Step Ground Contact Shadow (y=27..30, x=4..60)
    draw_two_step_shadow(cv, 4, 59, 29)

    # Far-side spoked wheels peeking
    draw_spoked_brass_wheel(cv, 13, 23, 3, dark_back=True)
    draw_spoked_brass_wheel(cv, 47, 23, 3, dark_back=True)

    # 2) 3/4 Portland-Ivory Coach Roof Top-Plane (x=14..38, y=5..10 — crisp 3/4 roof!)
    cv.hline(16, 36, 5, "portland_ivory", 2)
    cv.hline(15, 37, 6, "portland_ivory", 11)
    for y, lx, rx in [(7, 14, 38), (8, 13, 39), (9, 12, 40)]:
        cv.hline(lx, rx, y, "portland_ivory", 9 if y <= 8 else 8)
        cv.px(lx - 1, y, "portland_ivory", 2)
        cv.px(rx + 1, y, "portland_ivory", 2)
    cv.hline(12, 40, 10, "portland_ivory", 11)
    # Ornate silver-steel roof luggage rail & finials
    cv.hline(18, 33, 5, "tarnished_silver", 11)
    for rx in (19, 25, 32):
        cv.px(rx, 6, "pewter_zinc", 7)
    cv.px(18, 4, "coolwhite", 5)
    cv.px(33, 4, "coolwhite", 5)

    # 3) Glazed Coupe Greenhouse & Raked Front Windshield (x=12..42, y=7..16)
    for y in range(11, 17):
        dy = y - 11
        cv.hline(11 - dy // 3, 40 + dy // 2, y, "portland_ivory", 8)
        cv.px(10 - dy // 3, y, "cobalt_enamel", 0)

    # Angled 3/4 front windshield (x=37..43, y=7..15) with cyan/white specular glint
    for y in range(7, 16):
        wy = y - 7
        fx0 = 37 + wy // 2
        fx1 = 39 + (wy * 3) // 4
        for wx in range(fx0, fx1 + 1):
            is_glint = (wx == fx0 + 1 and y <= 12)
            cv.px(wx, y, "aether_cyan" if is_glint else "glass", 10 if is_glint else 2)
        cv.px(fx1 + 1, y, "tarnished_silver", 10)

    # Silver-trimmed coupe door window (x=20..36, y=11..15) + oval opera window (x=14..17)
    cv.rect(19, 11, 37, 15, "pewter_zinc", 8)
    paint_steampunk_glass(cv, 20, 12, 36, 15, gleam_x=24, warm_interior=True)
    cv.rect(14, 12, 17, 15, "pewter_zinc", 8)
    cv.rect(15, 13, 16, 14, "aether_cyan", 8)
    cv.px(15, 13, "coolwhite", 5)
    cv.hline(12, 42, 16, "tarnished_silver", 11)

    # 4) Rear Boat-Tail Deck (x=3..11, y=13..24) & Sleek Tapered Cobalt Hood (x=42..60, y=12..24)
    # Rear tapered boat-tail trunk in cobalt_enamel (starts strictly at x=3!)
    cv.hline(5, 10, 13, "cobalt_enamel", 0)
    cv.hline(4, 11, 14, "cobalt_enamel", 9)
    cv.rect(4, 15, 11, 16, "cobalt_enamel", 7)
    cv.vline(3, 15, 22, "cobalt_enamel", 0)
    # Silver trunk strap & ruby tail-lantern
    cv.vline(7, 14, 17, "tarnished_silver", 10)
    cv.rect(3, 16, 5, 18, "stained_ruby", 9)
    cv.px(4, 17, "stained_ruby", 12)

    # Sleek Tapered 3/4 Cobalt-Enamel Hood Top-Plane (x=42..58, y=12..16)
    cv.hline(43, 56, 12, "cobalt_enamel", 0)
    cv.hline(42, 57, 13, "cobalt_enamel", 10)
    cv.hline(42, 58, 14, "tarnished_silver", 12)  # Central silver hood hinge spine
    cv.hline(42, 58, 15, "cobalt_enamel", 8)
    cv.hline(42, 59, 16, "cobalt_enamel", 9)
    # Winged silver radiator mascot at (57, 11..12)
    cv.px(57, 11, "coolwhite", 5)
    cv.px(56, 12, "tarnished_silver", 12)

    # 5) Main Cobalt-Enamel Roadster Flank, Aether Sight-Glass, Steel Louvers & Copper Manifold
    cv.hline(4, 59, 17, "cobalt_enamel", 9)
    cv.rect(4, 18, 59, 22, "cobalt_enamel", 6)
    cv.hline(5, 58, 23, "cobalt_enamel", 3)
    cv.hline(6, 57, 24, "cobalt_enamel", 0)
    cv.vline(60, 15, 23, "cobalt_enamel", 0)

    # Door shutlines & silver pull handle
    cv.vline(19, 17, 23, "cobalt_enamel", 2)
    cv.vline(36, 17, 23, "cobalt_enamel", 2)
    cv.hline(22, 24, 18, "tarnished_silver", 12)

    # Glowing aether_cyan Core Sight-Glass on Cowl Flank (x=37..42, y=17..20)
    cv.rect(37, 17, 42, 20, "pewter_zinc", 8)
    cv.hline(38, 41, 17, "tarnished_silver", 12)
    cv.rect(38, 18, 41, 19, "aether_cyan", 9)
    cv.hline(39, 40, 18, "aether_cyan", 11)
    cv.px(38, 19, "aether_cyan", 6)

    # Gunmetal/silver hood louvers (x=45..53, y=17..18) & 3 External Burnished-Copper Exhaust Manifold Pipes!
    for lx in (45, 47, 49, 51, 53):
        cv.vline(lx, 17, 18, "prussian_iron", 3)
    for px_pipe in (45, 48, 51):
        cv.line(px_pipe, 19, px_pipe - 2, 23, "burnished_copper", 9)
        cv.px(px_pipe, 19, "burnished_copper", 11)
    # Underslung burnished_copper collector pipe & silver running board (x=21..44, y=23..25)
    cv.hline(21, 44, 23, "tarnished_silver", 10)
    cv.hline(22, 45, 24, "burnished_copper", 8)
    cv.hline(22, 44, 25, "burnished_copper", 3)

    # Front Silver-Steel Radiator Nose & Cool Arc-Lamp Headlamp (ending strictly at x=60!)
    cv.vline(58, 14, 23, "tarnished_silver", 11)
    cv.vline(59, 15, 23, "pewter_zinc", 7)
    draw_brass_lamp(cv, 57, 15, right_facing=True)
    cv.px(60, 22, "tarnished_silver", 10)

    # 6) Sweeping Roadster Fenders & Spoked Brass Wheels (cx=14 & cx=49, cy=25, r=4)
    draw_spoked_brass_wheel(
        cv, 14, 25, 4, heavy_hub=False, fender_ramp="cobalt_enamel", fender_lit=9, fender_mid=5
    )
    draw_spoked_brass_wheel(
        cv, 49, 25, 4, heavy_hub=False, fender_ramp="cobalt_enamel", fender_lit=9, fender_mid=5
    )
    return cv


# =============================================================================
# 4. sp-ogv2-v3-royal-coupe-nose.png (32x48, 2x3 car-nose, body width 27px: x=2..28)
# =============================================================================

def gen_royal_coupe_nose(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(32, 48, ramps)

    # Ground contact shadow & 1px bottom-right shadow (matching mc-prop-kr-porter-nose)
    cv.rect(3, 44, 28, 46, "asphalt", 0)
    cv.rect(5, 44, 26, 45, "boiler_soot", 0)
    cv.vline(29, 14, 45, "asphalt", 0)

    # 1) Rear Boat-Tail Trunk Deck & Brass-Strapped Spare Peek (y=5..9, x=6..24)
    cv.hline(8, 22, 5, "british_racing_green", 0)
    cv.hline(6, 24, 6, "british_racing_green", 9)
    cv.rect(5, 7, 25, 8, "british_racing_green", 6)
    cv.px(4, 7, "british_racing_green", 0)
    cv.px(26, 7, "british_racing_green", 0)
    cv.px(4, 8, "british_racing_green", 0)
    cv.px(26, 8, "british_racing_green", 0)
    # Silver luggage strap & ruby corner taillights
    cv.vline(11, 6, 8, "tarnished_silver", 10)
    cv.vline(19, 6, 8, "pewter_zinc", 8)
    cv.px(5, 7, "stained_ruby", 10)
    cv.px(25, 7, "stained_ruby", 9)

    # 2) Rear Window Sliver (y=9..11, x=5..25)
    cv.rect(5, 9, 25, 11, "boiler_soot", 0)
    cv.rect(6, 10, 24, 11, "stained_sapphire", 5)
    cv.hline(8, 12, 10, "aether_cyan", 9)
    for y in range(9, 12):
        cv.px(4, y, "british_racing_green", 0)
        cv.px(26, y, "british_racing_green", 0)

    # 3) Clear 3/4 Cab Roof Top-Plane (y=12..21, x=4..26 — 10px deep roof top!)
    for y in range(12, 22):
        cv.px(3, y, "british_racing_green", 0)
        cv.px(4, y, "glass", 2)                        # Left side window sliver
        cv.px(5, y, "british_racing_green", 9)         # Sunlit left roof cant-rail
        cv.hline(6, 16, y, "british_racing_green", 7)
        cv.hline(17, 24, y, "british_racing_green", 5)
        cv.px(25, y, "british_racing_green", 3)        # Shaded right roof cant-rail
        cv.px(26, y, "glass", 1)                       # Right side window sliver
        cv.px(27, y, "british_racing_green", 0)
    cv.hline(5, 25, 12, "british_racing_green", 10)
    cv.hline(5, 25, 21, "tarnished_silver", 11)        # Silver front roof brow molding
    # Stitched oiled_leather landau roof inset framed in silver beading (x=8..22, y=14..19)
    cv.rect(8, 14, 22, 19, "oiled_leather", 5)
    cv.hline(8, 22, 14, "oiled_leather", 8)
    cv.hline(9, 21, 16, "oiled_leather", 6)
    cv.vline(8, 14, 19, "tarnished_silver", 9)
    cv.vline(22, 14, 19, "pewter_zinc", 7)

    # 4) Silver-Steel Framed Front Windshield (y=22..29, x=4..26) + Side Cowl Lamps (x=2..28 = 27px!)
    cv.rect(4, 22, 26, 29, "pewter_zinc", 8)
    cv.hline(4, 26, 22, "tarnished_silver", 12)
    for y in range(23, 29):
        dy = y - 23
        cv.px(3, y, "british_racing_green", 0)
        cv.px(4, y, "tarnished_silver", 11)
        cv.px(26, y, "pewter_zinc", 6)
        cv.px(27, y, "british_racing_green", 0)
        for x in range(5, 26):
            cv.px(x, y, "stained_sapphire", 5 if y <= 25 else 3)
            # Twin crisp diagonal specular sky/cyan reflections
            s = (x - 6) + dy
            if s in (3, 4, 5):
                cv.px(x, y, "coolwhite" if s == 4 else "aether_cyan", 5 if s == 4 else 9)
            elif s in (10, 11):
                cv.px(x, y, "aether_cyan", 8 if s == 10 else 6)
    # Teak steering wheel rim peek & silver wiper bar
    cv.hline(18, 22, 27, "teak_varnish", 8)
    cv.hline(18, 22, 28, "boiler_soot", 0)
    cv.hline(6, 24, 29, "tarnished_silver", 9)

    # Twin side silver cowl mirrors/arc-lamps at x=2..3 and x=27..28 (exact 27px span x=2..28!)
    cv.rect(2, 25, 3, 27, "tarnished_silver", 10)
    cv.px(2, 26, "aether_cyan", 11)
    cv.rect(27, 25, 28, 27, "pewter_zinc", 8)
    cv.px(28, 26, "aether_cyan", 10)

    # 5) Tapered 3/4 British-Racing-Green Hood Top-Plane (y=30..36, narrowing toward grille)
    cv.hline(4, 26, 30, "british_racing_green", 9)
    for y in range(31, 37):
        taper = (y - 31) // 2
        hx0 = 5 + taper
        hx1 = 25 - taper
        cv.hline(hx0, 14, y, "british_racing_green", 8 if y <= 33 else 7)
        cv.hline(16, hx1, y, "british_racing_green", 6 if y <= 33 else 5)
        cv.px(15, y, "tarnished_silver", 12)               # Central silver hood hinge spine!
        cv.px(hx0 - 1, y, "british_racing_green", 2)
        cv.px(hx1 + 1, y, "british_racing_green", 2)
    # External copper exhaust headers peeking in fender valleys (x=6..7 & x=23..24, y=33..36)
    cv.vline(6, 33, 36, "burnished_copper", 9)
    cv.vline(24, 33, 36, "burnished_copper", 7)

    # 6) Flared Front Mudguards (x=2..8 and x=22..28, y=31..41 — exact 27px width x=2..28!)
    for y in range(31, 42):
        # Left flared mudguard (x=2..7)
        lx0 = 3 if y in (31, 41) else 2
        cv.px(lx0, y, "british_racing_green", 0)
        cv.hline(lx0 + 1, 6, y, "british_racing_green", 8 if y <= 35 else 5)
        if y <= 34:
            cv.px(4, y, "british_racing_green", 10)
        cv.px(7, y, "british_racing_green", 1)

        # Right flared mudguard (x=23..28)
        rx1 = 27 if y in (31, 41) else 28
        cv.px(rx1, y, "british_racing_green", 0)
        cv.hline(24, rx1 - 1, y, "british_racing_green", 6 if y <= 35 else 4)
        if y <= 34:
            cv.px(25, y, "british_racing_green", 8)
        cv.px(23, y, "british_racing_green", 1)

    # 7) Arched Vertical-Slat Gunmetal & Silver-Steel Radiator Grille (x=9..21, y=35..42)
    cv.hline(11, 19, 35, "tarnished_silver", 12)
    cv.px(15, 34, "coolwhite", 5)                       # Winged silver radiator cap ornament
    cv.rect(9, 36, 21, 42, "pewter_zinc", 9)
    cv.vline(9, 36, 42, "tarnished_silver", 12)
    cv.vline(21, 36, 42, "gunmetal_blue", 6)
    for gx in range(10, 21):
        for gy in range(37, 42):
            if gx % 2 == 0:
                cv.px(gx, gy, "tarnished_silver", 9 if gx < 16 else 7)
            else:
                cv.px(gx, gy, "boiler_soot", 0)

    # 8) Twin Round Cool Aether-Cyan & Coolwhite Arc-Lamp Headlamps (x=4..8 & x=22..26, y=36..40)
    for lx in (4, 22):
        cv.rect(lx, 36, lx + 4, 40, "pewter_zinc", 8)
        cv.px(lx, 36, "british_racing_green", 4)
        cv.px(lx + 4, 36, "british_racing_green", 3)
        cv.px(lx, 40, "british_racing_green", 2)
        cv.px(lx + 4, 40, "british_racing_green", 2)
        cv.hline(lx + 1, lx + 3, 36, "tarnished_silver", 12)
        cv.rect(lx + 1, 37, lx + 3, 39, "aether_cyan", 9)
        cv.px(lx + 2, 38, "coolwhite", 5)
        cv.px(lx + 1, 37, "aether_cyan", 11)

    # 9) Tubular Forged-Silver Front Bumper Bar, Treaded Tires & Axle (y=41..45)
    cv.hline(3, 27, 41, "tarnished_silver", 12)
    cv.hline(4, 26, 42, "pewter_zinc", 6)
    cv.px(15, 43, "tarnished_silver", 9)                # Starting crank handle

    # Left & Right Front Tires (x=3..7 and x=23..27, y=42..45)
    for tx0 in (3, 23):
        cv.rect(tx0, 42, tx0 + 4, 45, "boiler_soot", 0)
        cv.vline(tx0 + 1, 42, 44, "boiler_soot", 3)
        cv.vline(tx0 + 2, 43, 44, "boiler_soot", 1)
    cv.hline(8, 22, 43, "boiler_soot", 1)
    return cv


# =============================================================================
# 5. sp-ogv2-v3-foundry-lorry-copper-r.png (80x32, 5x2 truck-side, Porter-anchored)
# =============================================================================

def gen_foundry_lorry_copper_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(80, 32, ramps)

    # 1) 2-Step Ground Contact Shadow matching mc-prop-kr-porter-blue-r (x=4..77, y=27..30)
    draw_two_step_shadow(cv, 4, 76, 29)

    # 2) Cargo Load on Left Stake-Bed (x=5..49, y=4..16 — tiered Porter cargo silhouette!)
    # Right/Center Cargo: Roped royal_navy_cloth Heavy Tarp (x=21..49, y=4..16)
    # 3/4 Tarp Top-Plane (y=4..9)
    cv.hline(23, 47, 4, "royal_navy_cloth", 0)
    cv.hline(22, 48, 5, "royal_navy_cloth", 9)
    cv.rect(21, 6, 48, 9, "royal_navy_cloth", 7)
    for fx in (26, 32, 39, 44):
        cv.vline(fx, 5, 9, "royal_navy_cloth", 5)
        cv.vline(fx + 1, 5, 8, "royal_navy_cloth", 8)
    # Tarp Vertical Side Face (y=10..16)
    cv.rect(21, 10, 48, 16, "royal_navy_cloth", 5)
    for fx in (25, 31, 38, 44):
        cv.vline(fx, 10, 16, "royal_navy_cloth", 3)
        cv.vline(fx + 2, 10, 15, "royal_navy_cloth", 6)
    cv.vline(20, 6, 16, "royal_navy_cloth", 0)
    cv.vline(49, 6, 16, "royal_navy_cloth", 0)
    # Crisscrossing oiled_leather / straw tie-down ropes (matching Porter X-lashing!)
    for rx in (26, 35, 44):
        cv.vline(rx, 5, 16, "oiled_leather", 11 if rx < 40 else 9)
    cv.line(23, 16, 35, 11, "oiled_leather", 11)
    cv.line(35, 11, 47, 16, "oiled_leather", 10)

    # Left Cargo: Wooden Foundry Crate (x=5..13, y=8..16) + Gleaming Burnished-Copper Pipe Coils (x=13..20, y=6..16)
    # Wooden crate with 3/4 lid & cross-brace
    cv.hline(6, 12, 8, "teak_varnish", 0)
    cv.hline(5, 12, 9, "teak_varnish", 10)
    cv.rect(5, 10, 12, 11, "teak_varnish", 8)
    cv.rect(5, 12, 12, 16, "teak_varnish", 6)
    cv.line(6, 12, 11, 16, "teak_varnish", 8)
    cv.vline(5, 9, 16, "teak_varnish", 2)
    cv.vline(9, 9, 16, "oiled_leather", 9)

    # Stacked bundle of gleaming burnished_copper steam pipes & coil (x=13..20, y=6..16)
    cv.hline(14, 19, 6, "burnished_copper", 0)
    for py, p_lit, p_mid in [(7, 11, 8), (10, 10, 7), (13, 9, 6)]:
        cv.hline(13, 20, py, "burnished_copper", p_lit)
        cv.hline(13, 20, py + 1, "burnished_copper", p_mid)
        cv.hline(13, 20, py + 2, "burnished_copper", 3)
        # 3/4 circular copper pipe-mouth bores on left end (x=13..14)
        cv.px(13, py + 1, "burnished_copper", 1)
        cv.px(14, py, "burnished_copper", 11)
    # Silver strapping bands around copper pipe bundle
    cv.vline(16, 7, 16, "tarnished_silver", 11)
    cv.vline(19, 7, 16, "pewter_zinc", 8)

    # 3) Walnut-Burl Slatted Stake-Bed on Left (x=3..49, y=16..22 — Porter bed anchor!)
    cv.hline(4, 49, 16, "walnut_burl", 10)             # Sunlit top bed rail
    for by, b_idx in [(17, 7), (18, 5), (19, 8), (20, 5), (21, 7), (22, 3)]:
        cv.hline(4, 49, by, "walnut_burl", b_idx)
    cv.vline(3, 16, 22, "walnut_burl", 0)
    # Vertical prussian_iron & silver stake-posts along bed
    for sx in (4, 15, 27, 38, 49):
        cv.vline(sx, 16, 22, "prussian_iron", 5)
        cv.px(sx, 17, "tarnished_silver", 11)
        cv.px(sx, 21, "pewter_zinc", 8)
    # Rear ruby tail-lantern at left corner (x=3..4, y=21..23)
    cv.rect(3, 21, 4, 23, "stained_ruby", 9)
    cv.px(3, 22, "stained_ruby", 12)

    # 4) Russet-Copper & Gunmetal Boiler Smokestack & Steam Puff behind/beside Cab (x=46..53, y=1..17)
    draw_steam_puff(cv, [(49.5, 2.5, 1.8, 1.2), (46.5, 1.8, 1.5, 1.0)])
    cv.rect(50, 4, 52, 17, "burnished_copper", 7)
    cv.vline(51, 4, 17, "burnished_copper", 10)
    cv.vline(50, 4, 17, "burnished_copper", 4)
    cv.hline(49, 53, 4, "tarnished_silver", 11)
    cv.hline(50, 52, 3, "boiler_soot", 0)
    cv.hline(49, 53, 9, "pewter_zinc", 9)

    # 5) Riveted Prussian-Iron Cab with 3/4 Roof on Right (x=52..77, y=5..24)
    # 3/4 Cab Roof Top-Plane (x=53..68, y=5..10 — exact Porter COE roof depth!)
    cv.hline(53, 66, 5, "prussian_iron", 0)
    cv.hline(53, 67, 6, "prussian_iron", 10)
    for y in range(7, 11):
        rx = 67 + (y - 6) // 2
        cv.hline(53, rx, y, "prussian_iron", 8 if y <= 8 else 7)
        if y in (7, 9):
            cv.hline(55, 65, y, "prussian_iron", 6)    # Stamped iron roof ribs
    # Silver-steel roof rivets
    for rx in (54, 58, 62, 66):
        cv.px(rx, 6, "tarnished_silver", 11)

    # Raked front windshield (x=67..73, y=6..15)
    for y in range(6, 16):
        wy = y - 6
        fx0 = 67 + wy // 2
        fx1 = fx0 + 2
        for wx in range(fx0, fx1 + 1):
            is_glint = (wy in (2, 3, 4) and wx == fx0 + 1)
            cv.px(wx, y, "aether_cyan" if is_glint else "glass", 10 if is_glint else 2)
        cv.px(fx1 + 1, y, "prussian_iron", 0)

    # Cab Side Window & Riveted Door (x=53..71, y=11..24)
    cv.rect(53, 11, 71, 16, "prussian_iron", 6)
    cv.rect(55, 11, 67, 16, "pewter_zinc", 8)
    paint_steampunk_glass(cv, 56, 12, 66, 15, gleam_x=59)
    # Silver-steel commercial side mirror at A-pillar (x=68..70, y=13..15)
    cv.rect(68, 13, 70, 15, "pewter_zinc", 9)
    cv.px(69, 14, "tarnished_silver", 12)

    # Lower Riveted Prussian-Iron Cab & Snub Burnished-Copper Boiler Nose (x=53..77, y=17..24)
    cv.hline(53, 73, 17, "prussian_iron", 9)
    cv.rect(53, 18, 73, 21, "prussian_iron", 6)
    cv.rect(53, 22, 73, 23, "prussian_iron", 4)
    cv.hline(53, 74, 24, "prussian_iron", 1)
    cv.vline(52, 6, 24, "prussian_iron", 0)
    # Silver door handle & iron rivets
    cv.hline(56, 58, 18, "tarnished_silver", 12)
    for ry in (19, 22):
        cv.px(54, ry, "prussian_iron", 9)
        cv.px(68, ry, "prussian_iron", 9)

    # Snub Burnished-Copper Boiler Nose-Cone & Arc-Lamp Headlamp (x=72..77, y=15..24)
    cv.rect(72, 16, 76, 23, "burnished_copper", 7)
    cv.hline(72, 76, 15, "burnished_copper", 10)
    cv.vline(77, 16, 23, "burnished_copper", 0)
    cv.px(73, 20, "furnace_ember", 9)
    draw_brass_lamp(cv, 74, 17, right_facing=True)
    cv.rect(73, 22, 77, 24, "prussian_iron", 2)

    # 6) Undercarriage Copper Steam Accumulator, Piston & Spoked Heavy Foundry Wheels
    cv.hline(6, 51, 23, "prussian_iron", 1)
    # Horizontal copper steam cylinder + steel piston rod between wheels (x=26..48, y=23..26)
    cv.rect(28, 23, 39, 26, "burnished_copper", 6)
    cv.hline(29, 38, 24, "burnished_copper", 9)
    cv.vline(31, 23, 26, "tarnished_silver", 10)
    cv.vline(36, 23, 26, "tarnished_silver", 10)
    cv.hline(40, 47, 24, "tarnished_silver", 11)
    cv.hline(40, 47, 25, "pewter_zinc", 5)

    draw_spoked_brass_wheel(
        cv, 18, 25, 4, heavy_hub=True, fender_ramp="prussian_iron", fender_lit=8, fender_mid=4
    )
    draw_spoked_brass_wheel(
        cv, 63, 25, 4, heavy_hub=True, fender_ramp="prussian_iron", fender_lit=9, fender_mid=5
    )
    return cv


# =============================================================================
# 6. sp-ogv2-v3-delivery-tricycle-r.png (32x32, 2x2 bike-side, Right 3/4)
# =============================================================================

def gen_delivery_tricycle_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(32, 32, ramps)

    # 1) Crisp 2-Step Ground Contact Shadow (x=3..29, y=27..30)
    draw_two_step_shadow(cv, 3, 28, 29)

    # 2) Far-Side Twin Rear Tricycle Wheel Peek (cx=12, cy=22, r=4 — unmistakable tricycle!)
    draw_spoked_brass_wheel(cv, 12, 22, 4, dark_back=True)
    # Rear carrier frame & forged-steel differential axle bar
    cv.rect(4, 20, 15, 22, "prussian_iron", 2)
    cv.hline(4, 15, 20, "pewter_zinc", 8)

    # 3) Crimson-Enamel & Oiled-Leather Silver-Strapped Parcel Trunk on Rear Axle (x=2..13, y=9..20)
    # 3/4 Domed/Beveled Trunk Top Lid (x=3..13, y=9..13 — 5px top plane!)
    cv.hline(4, 12, 9, "crimson_enamel", 0)
    cv.hline(3, 13, 10, "crimson_enamel", 10)
    cv.rect(3, 11, 13, 12, "crimson_enamel", 8)
    cv.hline(2, 13, 13, "tarnished_silver", 11)         # Silver lid seam rim
    # Trunk Front/Side Body (x=2..13, y=14..19)
    cv.rect(3, 14, 13, 18, "crimson_enamel", 6)
    cv.hline(3, 13, 19, "crimson_enamel", 3)
    cv.vline(2, 10, 19, "crimson_enamel", 0)
    cv.vline(13, 10, 19, "crimson_enamel", 2)
    # Twin oiled_leather parcel straps & silver buckles (x=5 & x=10)
    for sx in (5, 10):
        cv.vline(sx, 10, 19, "oiled_leather", 8)
        cv.px(sx, 10, "oiled_leather", 11)
        cv.px(sx, 14, "tarnished_silver", 12)
    # Silver corner brackets & postal crest medallion (zero text!)
    cv.px(3, 14, "tarnished_silver", 10)
    cv.px(12, 14, "pewter_zinc", 9)
    cv.rect(7, 15, 8, 16, "coolwhite", 4)

    # 4) Compact Burnished-Copper Micro-Boiler & Tiny White Steam Wisp (x=14..19, y=5..23)
    draw_steam_puff(cv, [(13.5, 6.8, 1.3, 1.0), (11.2, 5.2, 1.5, 1.1)])
    # Slim silver whistle flue (x=15..16, y=8..13)
    cv.vline(15, 8, 13, "tarnished_silver", 12)
    cv.vline(16, 9, 13, "pewter_zinc", 6)
    # Cylindrical burnished_copper boiler in center frame (x=14..19, y=13..22)
    cv.hline(15, 18, 13, "burnished_copper", 10)
    cv.rect(14, 14, 19, 21, "burnished_copper", 6)
    cv.vline(14, 14, 21, "burnished_copper", 1)
    cv.vline(15, 14, 21, "burnished_copper", 9)
    cv.vline(16, 14, 21, "burnished_copper", 10)
    cv.vline(19, 14, 21, "burnished_copper", 0)
    cv.hline(14, 19, 17, "tarnished_silver", 11)
    cv.hline(14, 19, 21, "pewter_zinc", 8)
    cv.px(17, 19, "furnace_ember", 9)                  # Glowing pilot ember

    # 5) Oiled-Leather Saddle, Tubular Frame & Swept Silver-Steel Handlebars (x=13..27, y=7..24)
    # Sprung oiled_leather saddle (x=13..17, y=10..12)
    cv.hline(13, 17, 10, "oiled_leather", 11)
    cv.hline(13, 17, 11, "oiled_leather", 7)
    cv.px(14, 12, "tarnished_silver", 10)

    # Tubular prussian_iron & silver-steel frame + front steering fork
    cv.line(16, 22, 22, 13, "prussian_iron", 7)
    cv.line(17, 22, 22, 14, "prussian_iron", 4)
    cv.line(21, 10, 24, 24, "tarnished_silver", 10)
    cv.line(22, 11, 25, 24, "prussian_iron", 3)

    # Swept-back silver-steel handlebars, leather grip & silver bell (x=18..23, y=7..10)
    cv.line(21, 9, 19, 8, "tarnished_silver", 12)
    cv.hline(18, 19, 8, "oiled_leather", 8)
    cv.px(22, 7, "coolwhite", 5)                       # Silver handlebar bell
    # Front cool aether_cyan arc-lamp headlamp (x=23..25, y=11..13)
    draw_brass_lamp(cv, 23, 11, right_facing=True)

    # Steel chain-drive sprocket linking micro-boiler to rear axle (x=9..16, y=23..25)
    cv.hline(9, 16, 23, "pewter_zinc", 8)
    cv.hline(9, 16, 25, "prussian_iron", 3)

    # 6) Spoked Brass Near-Rear & Front Wheels (r=4, cy=24) with Crimson/Brass Mudguards
    draw_spoked_brass_wheel(
        cv, 8, 24, 4, heavy_hub=False, fender_ramp="crimson_enamel", fender_lit=9, fender_mid=5
    )
    draw_spoked_brass_wheel(
        cv, 24, 24, 4, heavy_hub=False, fender_ramp="crimson_enamel", fender_lit=9, fender_mid=5
    )
    return cv


# =============================================================================
# Entrypoint & Programmatic Verification
# =============================================================================

TARGETS: list[tuple[str, object, str | None]] = [
    ("sp-ogv2-v3-steam-omnibus-r.png", gen_steam_omnibus_r, None),
    ("sp-ogv2-v3-hansom-cab-r.png", gen_hansom_cab_r, "car-side"),
    ("sp-ogv2-v3-royal-coupe-cobalt-r.png", gen_royal_coupe_cobalt_r, "car-side"),
    ("sp-ogv2-v3-royal-coupe-nose.png", gen_royal_coupe_nose, "car-nose"),
    ("sp-ogv2-v3-foundry-lorry-copper-r.png", gen_foundry_lorry_copper_r, "truck-side"),
    ("sp-ogv2-v3-delivery-tricycle-r.png", gen_delivery_tricycle_r, "bike-side"),
]


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    failed = 0
    for filename, builder, uclass in TARGETS:
        cv = builder(ramps)  # type: ignore[operator]
        out_path = OUT_DIR / filename
        cv.save(out_path)

        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
        )
        # Also verify opaque horizontal body span for car-side / car-nose targets
        alpha_bbox = cv.im.getchannel("A").getbbox()
        span_w = (alpha_bbox[2] - alpha_bbox[0]) if alpha_bbox else 0
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        u_str = uclass or "6x3-omnibus"
        err_str = f" | ERRORS: {rep.errors}" if rep.errors else ""
        print(
            f"[{status}] {filename:38s} {rep.width:2d}x{rep.height:<2d} ({u_str:11s}) "
            f"bbox_w={span_w:2d}px colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha={rep.pixel_sha256[:12]}{err_str}"
        )

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
