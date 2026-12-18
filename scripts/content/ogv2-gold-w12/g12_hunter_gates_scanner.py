#!/usr/bin/env python3
"""Gold Standard 1-Pass Generator G12 — Hunter-Gate Dimensional Gates & Scanner Perimeter.

Produces ONLY these 6 authentic 16px-grid 3/4 top-down pixel-art sprites locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0`, `av=0`, `pure_black=0`):

  1. hg-str-red-gate-srank.png        (6x6 = 96x96px)
     Cataclysmic S-Rank Crimson Dimensional Rift Gate: shattered levitating dark-basalt
     & obsidian rock shards (`asphalt`/`stone`) orbiting a swirling spiral crimson-orange-
     magenta abyssal vortex (`red`/`maple`/`orange`/`pink`/`yellow` core), jagged lightning
     arcs & cracked glowing ground pedestal (`stone` + glowing `red` fissures).

  2. hg-str-blue-gate-arank.png       (5x5 = 80x80px)
     A-Rank Azure Dimensional Portal Gate: floating rune-etched stone ring fragments
     (`stone`/`navy`) framing a deep spiraling sapphire-cyan-white mana whirlpool
     (`navy`/`blue`/`teal`/`glass`/`white`) over a stepped containment pad.

  3. hg-str-mana-suppression-pylon.png (2x4 = 32x64px)
     High-tech Hunter Association mana-anchoring emitter tower (`steel`/`navy` armored
     base with yellow/dark-steel hazard chevrons, vertical glowing `teal` crystal
     capacitor core & triple emitter prongs).

  4. hg-veh-gate-scanner-truck.png    (5x2 = 80x32px, `--urban-class truck-side`)
     White-and-navy Hunter Association mobile mana-wave radar command van (`coolwhite`/
     `navy`/`steel` 3/4 cab + box body anchored to `mc-prop-kr-porter-blue-r.png`,
     rooftop rotating parabolic dish & sensor dome, side telemetry screen, diagonal
     windshield reflection, detailed wheel arches).

  5. hg-prop-control-barricade.png    (4x2 = 64x32px)
     Heavy amber-gold & gunmetal Association blast barricade (`steel`/`orange` hazard
     stripes, blinking amber beacon lights `orange`, universal `<< ! >>` warning
     triangle + directional hazard chevrons & weighted rubber feet).

  6. hg-prop-portable-floodlight.png  (2x3 = 32x48px)
     Tactical yellow generator box (`yellow`/`steel`) supporting telescopic mast with
     dual blazing halogen floodlight heads (`coolwhite`/`white`/`yellow`).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata/hunter-gate/ogv2-w12/_stage_g12"


# ==============================================================================
# Palette Loader & Strict Binary-Alpha Pixel Canvas
# ==============================================================================

def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    """Load named color ramps from hunter-gate.json as exact RGB triples."""
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            for h in hexes
        ]
    return ramps


class Canvas:
    """Exact-palette RGBA pixel canvas with zero anti-aliasing (`alpha in {0, 255}`)."""

    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        tones = self.ramps[ramp]
        clamped = 0 if idx < 0 else (len(tones) - 1 if idx >= len(tones) else idx)
        r, g, b = tones[clamped]
        return (r, g, b, 255)

    def has_opaque(self, x: int, y: int) -> bool:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y][3] == 255
        return False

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
            lx = max(0, x0)
            rx = min(self.w - 1, x1)
            for x in range(lx, rx + 1):
                self.pix[x, y] = col

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            col = self.c(ramp, idx)
            ty = max(0, y0)
            by = min(self.h - 1, y1)
            for y in range(ty, by + 1):
                self.pix[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, ramp, idx)

    def line(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        """Integer Bresenham 1px line without anti-aliased alpha."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, ramp, idx)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_spans(self, y0: int, spans: dict[int, tuple[int, int]], ramp: str, idx: int) -> None:
        """Fill explicit per-row `(x_left, x_right)` spans relative to `y0`."""
        for dy, (lx, rx) in spans.items():
            self.hline(lx, rx, y0 + dy, ramp, idx)

    def bitmap_glyph(
        self,
        x0: int,
        y0: int,
        rows: tuple[str, ...],
        fg: tuple[str, int],
        sub: tuple[str, int] | None = None,
        shadow: tuple[str, int] | None = None,
    ) -> int:
        """Render a crisp pixel glyph where '1'=fg, 's'=subtone, '0'/'.'=skip."""
        if shadow is not None:
            sr, si = shadow
            for ry, row in enumerate(rows):
                for rx, ch in enumerate(row):
                    if ch in ("1", "s"):
                        self.px(x0 + rx + 1, y0 + ry + 1, sr, si)
        fr, fi = fg
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "1":
                    self.px(x0 + rx, y0 + ry, fr, fi)
                elif ch == "s" and sub is not None:
                    self.px(x0 + rx, y0 + ry, sub[0], sub[1])
        return len(rows[0]) if rows else 0

    def save(self, out_path: Path, also_x4: bool = False) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path, format="PNG")
        if also_x4:
            x4 = self.im.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4_path = out_path.with_name(f"{out_path.stem}-x4.png")
            x4.save(x4_path, format="PNG")


# ==============================================================================
# Shared Architectural, Material, & Vehicle Sculpting Helpers
# ==============================================================================

def draw_oval_contact_shadow(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    shift_x: int = 1,
    shift_y: int = 1,
) -> None:
    """Two-step soft asphalt ground shadow shifted bottom-right for 3/4 daylight."""
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(cv.h - 1, int(math.ceil(cy + ry + 2)))
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(cv.w - 1, int(math.ceil(cx + rx + 2)))
    for y in range(y_min, y_max + 1):
        ny = (y - (cy + shift_y)) / max(1.0, ry)
        for x in range(x_min, x_max + 1):
            nx = (x - (cx + shift_x)) / max(1.0, rx)
            d2 = nx * nx + ny * ny
            if d2 <= 0.78:
                cv.px(x, y, "asphalt", 0)
            elif d2 <= 1.02:
                cv.px(x, y, "asphalt", 1)


def draw_hazard_chevron_band(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    period: int = 6,
    bright_top: bool = True,
) -> None:
    """45-degree yellow-and-gunmetal industrial hazard stripe band (zero pure black)."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(x0, x1 + 1):
            phase = (x - x0 + dy) % period
            if phase < period // 2:
                if bright_top and y == y0:
                    cv.px(x, y, "yellow", 5)
                elif y == y1:
                    cv.px(x, y, "yellow", 3)
                else:
                    cv.px(x, y, "yellow", 4)
            else:
                if bright_top and y == y0:
                    cv.px(x, y, "steel", 2)
                else:
                    cv.px(x, y, "asphalt", 1)


def draw_lightning_arc(
    cv: Canvas,
    pts: Iterable[tuple[int, int]],
    core: tuple[str, int],
    glow: tuple[str, int],
) -> None:
    """Draw a crisp 1px jagged lightning arc with selective cardinal glow nodes."""
    seq = list(pts)
    # Sparse glow accents only at bend vertices so bolt stays razor-sharp
    for bx, by in seq[1:-1]:
        for gx, gy in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
            if 0 <= gx < cv.w and 0 <= gy < cv.h:
                cv.px(gx, gy, glow[0], glow[1])
    for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
        cv.line(x0, y0, x1, y1, core[0], core[1])


def draw_levitating_basalt_shard(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    under_glow_side: str = "bottom",
    crimson: bool = True,
    slant: int = 1,
) -> None:
    """Sculpt an angular 3/4 cleaved dark-basalt/obsidian shard with mana rim-light.

    Uses asymmetric diagonal cleavage planes (`slant` in {-1, 0, +1}) so every
    orbiting shard reads as a jagged shattered obsidian fragment rather than a pill.
    """
    glow_ramp = "red" if crimson else "blue"
    hot_ramp = "orange" if crimson else "teal"
    rim_dark = "red" if crimson else "navy"
    apex_shift = (w * 2 // 3) if slant >= 0 else (w // 3)
    tail_shift = (w // 3) if slant >= 0 else (w * 2 // 3)

    for dy in range(h):
        y = y0 + dy
        # Angular asymmetric diamond/pentagon rock fracture spans
        if dy < h // 3:
            t = (dy + 1) / max(1, h // 3 + 1)
            lx = x0 + int(round((1.0 - t) * apex_shift * 0.7))
            rx = x0 + w - 1 - int(round((1.0 - t) * (w - 1 - apex_shift) * 0.7))
        elif dy >= h - max(2, h // 3):
            rem = h - 1 - dy
            t = (rem + 1) / max(1, max(2, h // 3) + 1)
            lx = x0 + int(round((1.0 - t) * tail_shift * 0.8))
            rx = x0 + w - 1 - int(round((1.0 - t) * (w - 1 - tail_shift) * 0.8))
        else:
            lx = x0 + (1 if (dy % 3 == 0 and slant < 0 and w >= 8) else 0)
            rx = x0 + w - 1 - (1 if (dy % 3 == 1 and slant > 0 and w >= 8) else 0)

        if lx > rx:
            continue

        for x in range(lx, rx + 1):
            # Sloped 3/4 top cleavage ridge runs diagonally across the shard
            ridge_y = max(2, h * 2 // 5) + ((x - lx) * slant // max(2, w // 2))
            is_edge = (x == lx or x == rx or dy == 0 or dy == h - 1)
            if is_edge:
                if dy == h - 1 and under_glow_side == "bottom":
                    cv.px(x, y, glow_ramp, 3)
                elif x == rx and under_glow_side == "right":
                    cv.px(x, y, glow_ramp, 3)
                elif x == lx and under_glow_side == "left":
                    cv.px(x, y, glow_ramp, 3)
                else:
                    cv.px(x, y, "stone" if dy < ridge_y else rim_dark, 0)
                continue

            # 3/4 Top Cleaved Plane (sunlit top-left)
            if dy < ridge_y:
                if dy <= 1 or x == lx + 1:
                    cv.px(x, y, "stone", 5)
                elif x <= lx + (rx - lx) * 2 // 3:
                    cv.px(x, y, "stone", 4)
                else:
                    cv.px(x, y, "asphalt", 4)
            elif dy == ridge_y:
                cv.px(x, y, "stone" if x <= (lx + rx) // 2 else "asphalt", 5 if x <= (lx + rx) // 2 else 3)
            # Lower Cleaved Obsidian Facets + Rift Under-Lighting
            else:
                if dy >= h - 2 and under_glow_side == "bottom":
                    cv.px(x, y, hot_ramp if (x == (lx + rx) // 2) else glow_ramp, 4)
                elif x == rx - 1 and under_glow_side == "right":
                    cv.px(x, y, glow_ramp, 4)
                elif x == lx + 1 and under_glow_side == "left":
                    cv.px(x, y, glow_ramp, 4)
                elif x == lx + 1:
                    cv.px(x, y, "asphalt", 3)
                elif x <= (lx + rx) // 2:
                    cv.px(x, y, "asphalt", 2)
                else:
                    cv.px(x, y, "asphalt", 1)


# ==============================================================================
# 1. hg-str-red-gate-srank.png (6x6 = 96x96px)
#    Cataclysmic S-Rank Crimson Dimensional Rift Gate
# ==============================================================================

def _draw_srank_pedestal_and_fissures(cv: Canvas) -> None:
    """Sculpt the ruptured 3/4 stone/basalt crater & magma-red mana fissures (y=65..94)."""
    # Broad 2-step ground contact shadow under the shattered crater
    draw_oval_contact_shadow(cv, cx=48.0, cy=82.5, rx=42.5, ry=11.5, shift_x=1, shift_y=1)

    # Outer broken stone/asphalt crater base (3/4 perspective oval: top deck y=66..86, riser y=84..93)
    cx, cy = 48.0, 79.0
    rx_outer, ry_outer = 41.5, 11.5
    for y in range(66, 94):
        for x in range(5, 91):
            nx = (x - cx) / rx_outer
            ny = (y - cy) / ry_outer
            # Slight organic craggy perturbation by angle sector so crater isn't a smooth ellipse
            ang = math.atan2(ny, nx)
            jag = 0.045 * math.sin(ang * 7.0 + 0.6) + 0.03 * math.cos(ang * 11.0 - 0.4)
            r2 = nx * nx + ny * ny + jag

            if r2 <= 1.0:
                # Front vertical slab fracture riser on the southern crescent
                riser_band = (ny > 0.42 and r2 > 0.66)
                if r2 > 0.90:
                    cv.px(x, y, "stone" if nx < 0 else "asphalt", 0)
                elif riser_band:
                    # Vertical cleaved stone riser with sunlit left slabs and shaded right slabs
                    slab_joint = ((x + (y // 2)) % 13 == 0)
                    if slab_joint:
                        cv.px(x, y, "red", 2 if ny > 0.72 else 3)
                    elif nx < -0.25:
                        cv.px(x, y, "stone", 2)
                    elif nx < 0.25:
                        cv.px(x, y, "stone", 1)
                    else:
                        cv.px(x, y, "asphalt", 1)
                elif r2 < 0.34:
                    # Sunken inner magma-mana pool directly beneath the abyssal vortex
                    if r2 < 0.14:
                        cv.px(x, y, "orange", 4)
                    elif r2 < 0.24:
                        cv.px(x, y, "red", 4)
                    else:
                        cv.px(x, y, "red", 2)
                else:
                    # 3/4 Shattered Stone & Basalt Top Deck Slabs
                    light_bias = -nx * 0.45 - ny * 0.55
                    if light_bias > 0.22:
                        cv.px(x, y, "stone", 5)
                    elif light_bias > -0.02:
                        cv.px(x, y, "stone", 4)
                    elif light_bias > -0.24:
                        cv.px(x, y, "stone", 3)
                    else:
                        cv.px(x, y, "asphalt", 3)

    # Crisp radial & zig-zag glowing crimson fissures tearing across the stone pedestal
    fissures: list[list[tuple[int, int]]] = [
        [(48, 79), (41, 82), (34, 85), (27, 88), (22, 90)],
        [(48, 79), (46, 84), (44, 88), (45, 91)],
        [(48, 79), (55, 83), (62, 86), (69, 88), (74, 90)],
        [(38, 76), (29, 78), (20, 80), (13, 82)],
        [(58, 76), (67, 78), (76, 80), (83, 82)],
        [(43, 74), (35, 72), (28, 70)],
        [(53, 74), (61, 72), (68, 70)],
    ]
    for path in fissures:
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            cv.line(x0, y0 - 1, x1, y1 - 1, "red", 1)
            cv.line(x0, y0 + 1, x1, y1 + 1, "stone", 2)
            cv.line(x0, y0, x1, y1, "red", 4)
        # Hot incandescent nodes near the inner rift basin
        hx, hy = path[1]
        cv.px(hx, hy, "orange", 5)
        cv.px(hx + 1, hy, "red", 5)

    # Individual tilted 3/4 broken flagstone blocks pushed upward around the crater lip
    tilted_slabs = [
        # (x0, y0, w, top_h, riser_h, sunlit_left)
        (17, 82, 13, 4, 3, True),
        (33, 85, 14, 4, 4, True),
        (50, 85, 14, 4, 4, False),
        (66, 82, 13, 4, 3, False),
    ]
    for sx, sy, sw, th, rh, left_lit in tilted_slabs:
        cv.hline(sx + 1, sx + sw - 2, sy, "stone", 5 if left_lit else 4)
        for dy in range(1, th):
            cv.hline(sx, sx + sw - 1, sy + dy, "stone", 4 if left_lit else 3)
            cv.px(sx, sy + dy, "stone", 0)
            cv.px(sx + sw - 1, sy + dy, "stone", 0)
        #Glowing red magma seam peeking under the lifted inner edge
        cv.hline(sx + 2, sx + sw - 3, sy - 1, "red", 4)
        cv.px(sx + sw // 2, sy - 1, "orange", 4)
        # Front vertical fracture face
        for dy in range(th, th + rh):
            cv.hline(sx, sx + sw - 1, sy + dy, "stone" if left_lit else "asphalt", 2 if left_lit else 1)
            cv.px(sx, sy + dy, "stone", 0)
            cv.px(sx + sw - 1, sy + dy, "asphalt", 0)
        cv.hline(sx + 1, sx + sw - 2, sy + th + rh, "asphalt", 0)


def _draw_srank_abyssal_vortex(cv: Canvas) -> None:
    """Render the cataclysmic spiral crimson-orange-magenta abyssal vortex (cx=48, cy=43)."""
    cx, cy = 48.0, 43.0
    rx, ry = 31.0, 34.5

    for y in range(6, 79):
        for x in range(13, 83):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)

            # Torn, non-circular dimensional rift silhouette with flame/void tendrils
            rim_mod = (
                1.0
                + 0.065 * math.sin(theta * 5.0 + 0.8)
                + 0.048 * math.cos(theta * 9.0 - 1.1)
                + 0.032 * math.sin(theta * 13.0 + 2.0)
            )
            if r > rim_mod:
                continue

            # Outer dimensional tear corona (material-colored maple[0]/red[0] — zero black box)
            if r > rim_mod - 0.055:
                cv.px(x, y, "maple" if ((x + y) & 1 == 0) else "red", 0)
                continue
            if r > rim_mod - 0.115:
                shimmer = math.sin(theta * 6.0 - r * 8.0)
                if shimmer > 0.35:
                    cv.px(x, y, "pink", 2)
                elif shimmer > -0.25:
                    cv.px(x, y, "maple", 2)
                else:
                    cv.px(x, y, "maple", 1)
                continue

            # Terrifying abyssal eye core + incandescent accretion ring
            if r < 0.135:
                # Deep dimensional void eye (`ink[0]` / `maple[0]`, never #000000)
                if r < 0.045 and x <= 48 and y <= 43:
                    cv.px(x, y, "pink", 5)
                elif r < 0.095:
                    cv.px(x, y, "ink", 0)
                else:
                    cv.px(x, y, "maple", 0)
                continue

            if r < 0.215:
                # Blazing yellow-white event-horizon ring around the singularity
                ring_wave = math.sin(theta * 3.0 + r * 22.0)
                if r < 0.165 and ring_wave > 0.1:
                    cv.px(x, y, "white", 6)
                elif ring_wave > -0.35:
                    cv.px(x, y, "yellow", 5)
                else:
                    cv.px(x, y, "orange", 5)
                continue

            # 4-Arm Logarithmic Spiral Abyssal Whirlpool (crimson / orange / magenta / void)
            spiral_phase = theta * 3.0 + 6.8 * math.log(max(0.12, r))
            arm = math.sin(spiral_phase)
            sub_arm = math.cos(spiral_phase * 2.0 - r * 4.0)

            if r < 0.38:
                if arm > 0.45:
                    cv.px(x, y, "yellow" if r < 0.28 else "orange", 5)
                elif arm > 0.0:
                    cv.px(x, y, "orange", 4)
                elif arm > -0.45:
                    cv.px(x, y, "red", 4)
                else:
                    cv.px(x, y, "pink" if sub_arm > 0.3 else "red", 3 if sub_arm > 0.3 else 2)
            elif r < 0.62:
                if arm > 0.52:
                    cv.px(x, y, "orange", 4)
                elif arm > 0.12:
                    cv.px(x, y, "red", 4)
                elif arm > -0.28:
                    cv.px(x, y, "pink" if sub_arm > 0.35 else "red", 3)
                elif arm > -0.65:
                    cv.px(x, y, "maple", 3)
                else:
                    cv.px(x, y, "maple", 1)
            else:
                if arm > 0.58:
                    cv.px(x, y, "red", 4)
                elif arm > 0.22:
                    cv.px(x, y, "pink" if sub_arm > 0.25 else "red", 2 if sub_arm > 0.25 else 3)
                elif arm > -0.20:
                    cv.px(x, y, "maple", 2)
                elif arm > -0.58:
                    cv.px(x, y, "maple", 1)
                else:
                    cv.px(x, y, "ink", 1 if sub_arm > 0.0 else 0)


def _draw_srank_obsidian_monolith_spire(
    cv: Canvas,
    base_x: int,
    base_y: int,
    w: int,
    h: int,
    rift_on_right: bool,
) -> None:
    """Sculpt a 3/4 faceted obsidian & dark-basalt monolith spire erupting beside the gate.

    Outer face catches cool daylight (`stone[3..5]` / `asphalt[3..4]`), central cleavage
    shows dark obsidian (`asphalt[1..2]`), and the inner face turned toward the S-Rank
    vortex blazes with reflected crimson-orange rim light (`red[3..5]`, `orange[4]`).
    """
    apex_x = base_x + (w * 2 // 3 if rift_on_right else w // 3)
    apex_y = base_y - h
    shoulder_y = base_y - (h * 2 // 3)

    for y in range(apex_y, base_y + 1):
        if y < shoulder_y:
            t = (y - apex_y) / max(1, shoulder_y - apex_y)
            lx = int(round(apex_x - t * (apex_x - (base_x + 1))))
            rx = int(round(apex_x + t * ((base_x + w - 2) - apex_x)))
        else:
            # Slight craggy basal flare toward the ruptured stone pedestal
            flare = 1 if y >= base_y - (h // 3) else 0
            lx = base_x + (0 if flare else 1 if rift_on_right else 0)
            rx = base_x + w - 1 - (0 if flare else 0 if rift_on_right else 1)

        if lx > rx:
            continue
        mid_x = (lx + rx) // 2

        for x in range(lx, rx + 1):
            # Angled 3/4 diagonal cleavage ridge instead of a flat horizontal band
            diag_offset = (rx - x) if rift_on_right else (x - lx)
            ridge_y = shoulder_y - (diag_offset // 2)
            is_left_edge = (x == lx)
            is_right_edge = (x == rx)
            is_bottom = (y == base_y)
            is_top_tip = (y <= apex_y + 1)

            if is_top_tip:
                cv.px(x, y, "red" if rift_on_right else "stone", 0)
                continue
            if is_bottom:
                cv.px(x, y, "asphalt", 0)
                continue
            if is_left_edge:
                cv.px(x, y, "stone" if rift_on_right else "red", 0)
                continue
            if is_right_edge:
                cv.px(x, y, "red" if rift_on_right else "asphalt", 0)
                continue

            # Upper 3/4 sloped crystal bevel (above diagonal ridge_y)
            if y < ridge_y:
                if rift_on_right:
                    if x <= mid_x:
                        cv.px(x, y, "stone", 4 if x == lx + 1 else 3)
                    elif x >= rx - 2:
                        cv.px(x, y, "orange" if x == rx - 1 and y < ridge_y - 1 else "red", 4)
                    else:
                        cv.px(x, y, "maple", 3)
                else:
                    if x <= lx + 2:
                        cv.px(x, y, "orange" if x == lx + 1 and y < ridge_y - 1 else "red", 4)
                    elif x <= mid_x:
                        cv.px(x, y, "red", 3)
                    else:
                        cv.px(x, y, "stone", 3 if x == mid_x + 1 else 2)
            # Diagonal cleavage ridge & lower vertical obsidian shaft
            else:
                if y == ridge_y:
                    cv.px(
                        x,
                        y,
                        "orange" if (rift_on_right and x >= mid_x) or (not rift_on_right and x <= mid_x) else "stone",
                        4,
                    )
                elif rift_on_right:
                    if x == lx + 1:
                        cv.px(x, y, "stone", 3)
                    elif x < mid_x:
                        cv.px(x, y, "asphalt", 3)
                    elif x == mid_x:
                        cv.px(x, y, "asphalt", 1)
                    elif x >= rx - 2:
                        cv.px(x, y, "red", 4 if x == rx - 1 else 3)
                    else:
                        cv.px(x, y, "maple", 2)
                else:
                    if x <= lx + 2:
                        cv.px(x, y, "red", 4 if x == lx + 1 else 3)
                    elif x < mid_x:
                        cv.px(x, y, "maple", 2)
                    elif x == mid_x:
                        cv.px(x, y, "asphalt", 1)
                    elif x == mid_x + 1:
                        cv.px(x, y, "asphalt", 3)
                    else:
                        cv.px(x, y, "asphalt", 2)


def gen_red_gate_srank(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """Generate `hg-str-red-gate-srank.png` (96x96, 6x6)."""
    cv = Canvas(96, 96, ramps)

    # 1. Cracked 3/4 Stone & Basalt Crater Pedestal + Glowing Crimson Fissures
    _draw_srank_pedestal_and_fissures(cv)

    # 2. Swirling Spiral Crimson-Orange-Magenta Abyssal Vortex
    _draw_srank_abyssal_vortex(cv)

    # 3. Flanking 3/4 Obsidian & Basalt Monolith Clusters Erupting from the Crater
    # Left cluster (3 stepped spires)
    _draw_srank_obsidian_monolith_spire(cv, base_x=11, base_y=79, w=11, h=42, rift_on_right=True)
    _draw_srank_obsidian_monolith_spire(cv, base_x=18, base_y=84, w=11, h=33, rift_on_right=True)
    _draw_srank_obsidian_monolith_spire(cv, base_x=6, base_y=82, w=8, h=22, rift_on_right=True)

    # Right cluster (3 stepped spires)
    _draw_srank_obsidian_monolith_spire(cv, base_x=74, base_y=79, w=11, h=40, rift_on_right=False)
    _draw_srank_obsidian_monolith_spire(cv, base_x=67, base_y=84, w=11, h=31, rift_on_right=False)
    _draw_srank_obsidian_monolith_spire(cv, base_x=82, base_y=82, w=8, h=21, rift_on_right=False)

    # 4. Shattered Levitating Dark-Basalt & Obsidian Rock Shards Orbiting the Rift Crown
    orbiting_shards = [
        # (x0, y0, w, h, under_glow_side, slant)
        (43, 2, 10, 10, "bottom", 1),    # Crown keystone shard at top apex
        (26, 5, 10, 8, "bottom", -1),    # Upper-left angular arch shard
        (60, 5, 10, 8, "bottom", 1),     # Upper-right angular arch shard
        (13, 14, 10, 9, "right", -1),    # High-left cleaved basalt chunk
        (73, 15, 10, 9, "left", 1),      # High-right cleaved basalt chunk
        (7, 27, 9, 8, "right", -1),      # Mid-left outer satellite shard
        (80, 28, 9, 8, "left", 1),       # Mid-right outer satellite shard
        (22, 23, 7, 6, "bottom", -1),    # Inner-left vortex-skimming fragment
        (67, 24, 7, 6, "bottom", 1),     # Inner-right vortex-skimming fragment
        (36, 10, 5, 6, "bottom", -1),    # Small crown splinter left
        (55, 10, 5, 6, "bottom", 1),     # Small crown splinter right
    ]
    for sx, sy, sw, sh, glow_side, sl in orbiting_shards:
        draw_levitating_basalt_shard(cv, sx, sy, sw, sh, under_glow_side=glow_side, crimson=True, slant=sl)

    # Carve glowing crimson rune-cracks across the crown keystone shard (x=43..52, y=3..11)
    cv.line(47, 5, 49, 8, "orange", 5)
    cv.px(48, 9, "red", 5)

    # 5. Jagged Crimson-Gold Dimensional Lightning Arcs Bridging Shards & Vortex
    bolts = [
        # Left upper arc: monolith tip -> high-left shard -> upper-left shard -> crown
        ([(16, 38), (13, 33), (18, 22), (24, 16), (31, 12)], ("yellow", 5), ("red", 4)),
        # Right upper arc: monolith tip -> high-right shard -> upper-right shard
        ([(79, 40), (82, 34), (76, 23), (70, 17), (64, 12)], ("yellow", 5), ("red", 4)),
        # Inner left abyssal discharge from vortex core rim to inner shard
        ([(36, 36), (31, 31), (26, 29)], ("orange", 5), ("pink", 3)),
        # Inner right abyssal discharge
        ([(60, 37), (65, 32), (69, 29)], ("orange", 5), ("pink", 3)),
        # Crown keystone discharge into top of vortex
        ([(48, 12), (46, 16), (50, 19), (48, 23)], ("yellow", 5), ("orange", 4)),
        # Lower crater surge arcs
        ([(28, 69), (33, 66), (37, 68)], ("orange", 5), ("red", 3)),
        ([(68, 69), (63, 66), (59, 68)], ("orange", 5), ("red", 3)),
    ]
    for pts, core_c, glow_c in bolts:
        draw_lightning_arc(cv, pts, core=core_c, glow=glow_c)

    # 6. Crisp Floating Crimson-Magenta Mana Embers & Sparks
    embers = [
        (21, 9, "orange", 5), (39, 5, "yellow", 5), (57, 5, "yellow", 5),
        (75, 10, "orange", 5), (10, 44, "red", 5), (86, 45, "red", 5),
        (33, 20, "pink", 4), (63, 21, "pink", 4), (48, 68, "yellow", 5),
        (39, 71, "orange", 5), (57, 71, "orange", 5),
    ]
    for ex, ey, er, ei in embers:
        cv.px(ex, ey, er, ei)

    return cv


# ==============================================================================
# 2. hg-str-blue-gate-arank.png (5x5 = 80x80px)
#    A-Rank Azure Dimensional Portal Gate
# ==============================================================================

def _draw_arank_containment_pad(cv: Canvas) -> None:
    """Sculpt the 3/4 stepped stone & navy-steel Hunter Association containment pad (y=56..77)."""
    draw_oval_contact_shadow(cv, cx=40.0, cy=68.5, rx=34.5, ry=9.2, shift_x=1, shift_y=1)

    cx, cy = 40.0, 65.5
    # Tier 1: Wide 3/4 Octagonal Stone Containment Plinth (x=6..73, y=57..76)
    for y in range(57, 77):
        for x in range(6, 74):
            nx = (x - cx) / 33.5
            ny = (y - cy) / 9.2
            oct_d = max(abs(nx) * 0.88 + abs(ny) * 0.48, math.hypot(nx, ny))
            if oct_d > 1.0:
                continue

            is_riser = (ny > 0.44 and oct_d > 0.68)
            if oct_d > 0.91:
                cv.px(x, y, "stone" if nx < 0.2 else "navy", 0)
            elif is_riser:
                # Stepped stone front vertical riser + steel anchor rivets
                if (x in (20, 40, 60)) and y >= 71:
                    cv.px(x, y, "navy", 1)
                elif nx < -0.2:
                    cv.px(x, y, "stone", 3)
                elif nx < 0.25:
                    cv.px(x, y, "stone", 2)
                else:
                    cv.px(x, y, "stone", 1)
            else:
                # 3/4 Stone Top Deck with radial masonry joints & sunlit top-left bevel
                if abs(nx) < 0.02 or abs(ny) < 0.06:
                    cv.px(x, y, "stone", 3)
                elif nx + ny < -0.35:
                    cv.px(x, y, "stone", 6)
                elif nx + ny < 0.15:
                    cv.px(x, y, "stone", 5)
                else:
                    cv.px(x, y, "stone", 4)

    # Tier 2: Recessed Navy-Steel Mana Conduit Ring & Glowing Cyan Rune Channel
    for y in range(59, 71):
        for x in range(15, 65):
            nx = (x - cx) / 24.5
            ny = (y - 64.5) / 5.5
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.86:
                    cv.px(x, y, "navy", 1)
                elif d > 0.68:
                    # Glowing cyan mana channel groove
                    cv.px(x, y, "teal" if ((x + y) & 1 == 0) else "glass", 5)
                elif d > 0.52:
                    cv.px(x, y, "navy", 3 if ny < 0 else 2)
                else:
                    cv.px(x, y, "blue", 3 if d > 0.3 else 4)

    # 4 Heavy Steel/Navy Portal Anchor Clamps around the Pad Perimeter
    clamps = [
        (12, 62, True),   # Front-left clamp
        (63, 62, False),  # Front-right clamp
        (22, 57, True),   # Back-left clamp
        (53, 57, False),  # Back-right clamp
    ]
    for cx0, cy0, left_side in clamps:
        cv.rect(cx0, cy0, cx0 + 4, cy0 + 5, "navy", 2)
        cv.hline(cx0, cx0 + 4, cy0, "steel", 5 if left_side else 4)
        cv.hline(cx0, cx0 + 4, cy0 + 1, "steel", 4 if left_side else 3)
        cv.vline(cx0, cy0, cy0 + 5, "navy", 0)
        cv.vline(cx0 + 4, cy0, cy0 + 5, "navy", 0)
        cv.hline(cx0, cx0 + 4, cy0 + 5, "navy", 0)
        # Glowing cyan indicator node on top of clamp
        cv.px(cx0 + 2, cy0 + 1, "teal", 5)
        cv.px(cx0 + (3 if left_side else 1), cy0 + 3, "glass", 5)


def _draw_arank_mana_whirlpool(cv: Canvas) -> None:
    """Render the deep spiraling sapphire-cyan-white mana whirlpool (cx=40, cy=35)."""
    cx, cy = 40.0, 35.0
    rx, ry = 22.5, 25.5

    for y in range(8, 62):
        for x in range(16, 65):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)

            # Subtle mana ripple around outer boundary
            edge = 1.0 + 0.035 * math.sin(theta * 6.0 - 0.5)
            if r > edge:
                continue

            if r > edge - 0.06:
                cv.px(x, y, "navy", 0)
                continue
            if r > edge - 0.13:
                cv.px(x, y, "navy", 2 if math.sin(theta * 8.0) > 0 else 1)
                continue

            # Luminous white-cyan calm eye of the A-Rank whirlpool
            if r < 0.14:
                cv.px(x, y, "white", 6)
                continue
            if r < 0.23:
                cv.px(x, y, "glass" if ((x + y) & 1 == 0) else "teal", 6 if ((x + y) & 1 == 0) else 5)
                continue

            # 4-Arm Clockwise Sapphire-Cyan-White Spiral Mana Whirlpool
            spiral = -theta * 4.0 + 6.4 * math.log(max(0.14, r))
            wave = math.sin(spiral)
            foam = math.cos(spiral * 2.0 + r * 5.0)

            if r < 0.44:
                if wave > 0.62:
                    cv.px(x, y, "white", 6)
                elif wave > 0.22:
                    cv.px(x, y, "glass", 6)
                elif wave > -0.20:
                    cv.px(x, y, "teal", 5 if foam > 0 else 4)
                elif wave > -0.60:
                    cv.px(x, y, "blue", 4)
                else:
                    cv.px(x, y, "blue", 3)
            elif r < 0.72:
                if wave > 0.66:
                    cv.px(x, y, "glass", 6)
                elif wave > 0.28:
                    cv.px(x, y, "teal", 4)
                elif wave > -0.15:
                    cv.px(x, y, "blue", 4 if foam > 0.2 else 3)
                elif wave > -0.58:
                    cv.px(x, y, "blue", 2)
                else:
                    cv.px(x, y, "navy", 3)
            else:
                if wave > 0.60:
                    cv.px(x, y, "blue", 5)
                elif wave > 0.20:
                    cv.px(x, y, "blue", 3)
                elif wave > -0.25:
                    cv.px(x, y, "navy", 3)
                else:
                    cv.px(x, y, "navy", 1 if foam < 0 else 2)


def _draw_arank_rune_ring_fragments(cv: Canvas) -> None:
    """Sculpt 8 floating 3/4 rune-etched stone & navy ring segments framing the whirlpool."""
    cx, cy = 40.0, 35.0
    # Ring annulus in normalized portal coordinates: inner r=0.80, outer r=1.08 (rx=26, ry=29.5)
    rx, ry = 26.5, 29.8

    # 8 evenly spaced levitation gaps around the portal clock (zero sliver fragments!)
    gap_centers = [
        -math.pi * 0.84,
        -math.pi * 0.62,
        -math.pi * 0.36,
        -math.pi * 0.13,
        math.pi * 0.13,
        math.pi * 0.36,
        math.pi * 0.62,
        math.pi * 0.84,
    ]
    gap_half_width = 0.082

    for y in range(4, 65):
        for x in range(11, 69):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            if r < 0.77 or r > 1.04:
                continue

            theta = math.atan2(dy, dx)
            # Check if inside a levitation gap between stone arch blocks
            in_gap = False
            min_gap_dist = 9.0
            for gc in gap_centers:
                diff = abs((theta - gc + math.pi) % (2.0 * math.pi) - math.pi)
                if diff < min_gap_dist:
                    min_gap_dist = diff
                if diff < gap_half_width:
                    in_gap = True
                    break

            if in_gap:
                # Glowing azure mana bridge mist leaking through the broken ring gap
                if 0.84 <= r <= 0.95 and ((x + y) % 2 == 0):
                    cv.px(x, y, "glass" if r < 0.90 else "blue", 5 if r < 0.90 else 4)
                continue

            # Fragment edge contours (stone[0] on sunlit upper-left, navy[0] on shaded lower-right)
            is_frag_border = (
                r < 0.805
                or r > 1.005
                or min_gap_dist < gap_half_width + 0.032
            )
            if is_frag_border:
                if r < 0.805 and ((x + y) % 3 == 0):
                    # Inner mana-lit bevel facing the whirlpool
                    cv.px(x, y, "blue", 4)
                else:
                    cv.px(x, y, "stone" if (dx + dy < 0.1) else "navy", 0)
                continue

            # 3/4 Thickness Plane on Outer Rim vs Carved Navy-Slate Rune Channel in Middle
            light = -dx * 0.55 - dy * 0.65
            if r > 0.94:
                # 3/4 Outer stone bevel thickness
                if light > 0.25:
                    cv.px(x, y, "stone", 6)
                elif light > -0.10:
                    cv.px(x, y, "stone", 5)
                elif light > -0.40:
                    cv.px(x, y, "stone", 4)
                else:
                    cv.px(x, y, "stone", 2)
            elif 0.855 <= r <= 0.915:
                # Inset navy-slate arcane band holding etched runes
                cv.px(x, y, "navy", 3 if light > 0.0 else 2)
            else:
                # Inner beveled stone lip
                cv.px(x, y, "stone", 4 if light > 0.05 else 3)

    # Crown Keystone Monumental Fragment at Top Apex (x=35..45, y=2..11)
    for dy in range(10):
        y = 2 + dy
        half = min(5, 1 + dy * 2 // 3) if dy < 6 else 5 - (dy - 6) // 2
        lx, rx_k = int(40 - half), int(40 + half)
        for x in range(lx, rx_k + 1):
            if x == lx or x == rx_k or dy == 0 or dy == 9:
                cv.px(x, y, "navy" if x > 40 else "stone", 0)
            elif x < 40:
                cv.px(x, y, "stone", 5 if dy <= 4 else 4)
            elif x == 40:
                cv.px(x, y, "white" if 3 <= dy <= 6 else "teal", 6 if 3 <= dy <= 6 else 5)
            else:
                cv.px(x, y, "navy", 3 if dy <= 4 else 2)
    cv.hline(38, 42, 5, "teal", 5)
    cv.px(40, 5, "white", 6)

    # Crisp Etched Glowing Cyan/White Arcane Rune Glyphs on the 6 Main Arch Fragments
    rune_stamps: list[tuple[int, int, tuple[str, ...]]] = [
        # Upper-left fragment rune
        (23, 12, ("101", "111", "010", "101")),
        # Upper-right fragment rune
        (54, 12, ("010", "111", "101", "111")),
        # Mid-left fragment rune
        (14, 31, ("110", "011", "110", "011")),
        # Mid-right fragment rune
        (63, 31, ("011", "110", "011", "110")),
        # Lower-left fragment rune
        (19, 49, ("101", "010", "111", "010")),
        # Lower-right fragment rune
        (58, 49, ("010", "111", "010", "101")),
    ]
    for rx0, ry0, pat in rune_stamps:
        for py, row in enumerate(pat):
            for px_i, ch in enumerate(row):
                if ch == "1":
                    is_core = (py in (1, 2) and px_i == 1)
                    cv.px(rx0 + px_i, ry0 + py, "white" if is_core else "teal", 6 if is_core else 5)


def _draw_arank_mana_crystals(cv: Canvas, base_x: int, base_y: int, w: int, h: int, left_side: bool) -> None:
    """Sculpt faceted 3/4 azure/cyan mana crystal prisms flanking the containment pad."""
    apex_x = base_x + (w // 3 if left_side else w * 2 // 3)
    apex_y = base_y - h
    mid_y = base_y - (h * 3 // 5)
    for y in range(apex_y, base_y + 1):
        if y < mid_y:
            t = (y - apex_y) / max(1, mid_y - apex_y)
            lx = int(round(apex_x - t * (apex_x - base_x)))
            rx = int(round(apex_x + t * ((base_x + w - 1) - apex_x)))
        else:
            lx, rx = base_x, base_x + w - 1
        for x in range(lx, rx + 1):
            diag_y = mid_y - ((rx - x) // 2 if left_side else (x - lx) // 2)
            if x == lx or x == rx or y == apex_y or y == base_y:
                cv.px(x, y, "navy", 0)
            elif y < diag_y:
                if x <= (lx + rx) // 2:
                    cv.px(x, y, "white" if (x == lx + 1 and y < diag_y - 1) else "glass", 6)
                else:
                    cv.px(x, y, "teal", 4)
            elif y == diag_y:
                cv.px(x, y, "glass", 6)
            else:
                if x <= (lx + rx) // 2:
                    cv.px(x, y, "teal" if left_side else "blue", 4)
                else:
                    cv.px(x, y, "blue", 2)


def gen_blue_gate_arank(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """Generate `hg-str-blue-gate-arank.png` (80x80, 5x5)."""
    cv = Canvas(80, 80, ramps)

    # 1. Stepped 3/4 Stone & Navy-Steel Containment Pad
    _draw_arank_containment_pad(cv)

    # 2. Deep Spiraling Sapphire-Cyan-White Mana Whirlpool
    _draw_arank_mana_whirlpool(cv)

    # 3. Floating Rune-Etched Stone Ring Fragments
    _draw_arank_rune_ring_fragments(cv)

    # 4. Flanking Crystalline Azure Mana Clusters & Orbiting Satellite Stones
    _draw_arank_mana_crystals(cv, base_x=9, base_y=63, w=8, h=22, left_side=True)
    _draw_arank_mana_crystals(cv, base_x=15, base_y=65, w=6, h=15, left_side=True)
    _draw_arank_mana_crystals(cv, base_x=63, base_y=63, w=8, h=22, left_side=False)
    _draw_arank_mana_crystals(cv, base_x=59, base_y=65, w=6, h=15, left_side=False)

    # Small levitating stone-and-mana satellite shards outside upper corners
    draw_levitating_basalt_shard(cv, 8, 16, 6, 6, under_glow_side="right", crimson=False)
    draw_levitating_basalt_shard(cv, 66, 16, 6, 6, under_glow_side="left", crimson=False)

    # Delicate azure/cyan mana motes rising around the portal
    motes = [
        (17, 9, "glass", 6), (27, 5, "teal", 5), (53, 5, "teal", 5),
        (63, 9, "glass", 6), (7, 29, "blue", 5), (72, 29, "blue", 5),
        (33, 63, "white", 6), (40, 64, "white", 6), (47, 63, "white", 6),
    ]
    for mx, my, mr, mi in motes:
        cv.px(mx, my, mr, mi)

    return cv


# ==============================================================================
# 3. hg-str-mana-suppression-pylon.png (2x4 = 32x64px)
#    High-Tech Hunter Association Mana-Anchoring Emitter Tower
# ==============================================================================

def gen_mana_suppression_pylon(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """Generate `hg-str-mana-suppression-pylon.png` (32x64, 2x4)."""
    cv = Canvas(32, 64, ramps)

    # 1. Two-step oval contact shadow under the splayed stabilizer base
    draw_oval_contact_shadow(cv, cx=15.5, cy=58.0, rx=13.0, ry=4.2, shift_x=1, shift_y=1)

    # 2. Rear Stabilizer Outrigger Pads & Coiled High-Voltage Mana Conduit (y=46..56)
    # Rear-left foot (x=4..8, y=48..52) & rear-right foot (x=23..27, y=48..52)
    for fx0, left_f in ((4, True), (23, False)):
        cv.rect(fx0, 48, fx0 + 4, 52, "steel", 3 if left_f else 2)
        cv.hline(fx0 + 1, fx0 + 3, 47, "steel", 4 if left_f else 3)
        cv.vline(fx0, 48, 52, "steel", 0)
        cv.vline(fx0 + 4, 48, 52, "steel", 0)

    # Heavy armored power cable looping out from right collar into ground anchor (x=24..29, y=41..55)
    cable_pts = [(23, 41), (26, 42), (28, 45), (28, 49), (27, 53), (25, 55)]
    for (x0, y0), (x1, y1) in zip(cable_pts, cable_pts[1:]):
        cv.line(x0, y0, x1, y1, "asphalt", 1)
        cv.px(x0, y0 - 1, "steel", 3)

    # 3. Heavy Octagonal 3/4 Armored Base Plinth & Hazard Chevron Skirt (y=44..59, x=6..25)
    # 3/4 Sloped & Flat Top Deck of Base Plinth (y=44..49)
    base_top_spans = {
        0: (9, 22),   # y=44 back contour
        1: (8, 23),   # y=45 sunlit rear deck bevel
        2: (7, 24),   # y=46 deck mid
        3: (6, 25),   # y=47 deck wide
        4: (6, 25),   # y=48 front top bevel
        5: (6, 25),   # y=49 front overhang lip
    }
    for dy, (lx, rx) in base_top_spans.items():
        y = 44 + dy
        for x in range(lx, rx + 1):
            if dy == 0 or x == lx or x == rx:
                cv.px(x, y, "steel" if x <= 16 else "navy", 0)
            elif dy == 1:
                cv.px(x, y, "steel", 6 if x <= 16 else 5)
            elif dy in (2, 3):
                cv.px(x, y, "navy" if 10 <= x <= 21 else "steel", 3 if 10 <= x <= 21 else 4)
            elif dy == 4:
                cv.px(x, y, "steel", 5 if x <= 17 else 4)
            else:
                cv.px(x, y, "navy", 2)

    # Front Vertical Blast Skirt with 45-degree Yellow/Dark-Steel Hazard Chevrons (y=50..58, x=6..25)
    cv.rect(6, 50, 25, 58, "navy", 1)
    cv.vline(6, 50, 58, "steel", 0)
    cv.vline(25, 50, 58, "navy", 0)
    cv.hline(7, 24, 50, "steel", 4)
    draw_hazard_chevron_band(cv, 8, 51, 23, 56, period=6, bright_top=True)
    cv.hline(7, 24, 57, "steel", 2)
    cv.hline(7, 24, 58, "navy", 0)

    # Front-Left & Front-Right Heavy Stabilizer Outriggers + Glowing Teal Mana Ground Stakes
    for fx0, left_f in ((3, True), (24, False)):
        cv.hline(fx0 + 1, fx0 + 3, 52, "steel", 0)
        cv.hline(fx0, fx0 + 4, 53, "steel", 5 if left_f else 4)
        cv.rect(fx0, 54, fx0 + 4, 59, "steel", 3 if left_f else 2)
        cv.vline(fx0, 53, 59, "steel", 0)
        cv.vline(fx0 + 4, 53, 59, "navy", 0)
        cv.hline(fx0, fx0 + 4, 60, "asphalt", 0)
        # Glowing cyan ground-anchoring plasma spike driven into earth
        cv.rect(fx0 + 1, 57, fx0 + 3, 59, "teal", 4)
        cv.px(fx0 + 2, 58, "white", 6)
        cv.px(fx0 + 2, 59, "teal", 5)

    # 4. Control Console Collar & Mana Telemetry Readout (y=35..44, x=7..24)
    cv.hline(8, 23, 35, "steel", 0)
    cv.hline(7, 24, 36, "steel", 5)
    cv.rect(7, 37, 24, 44, "navy", 2)
    cv.vline(7, 36, 44, "steel", 0)
    cv.vline(8, 37, 43, "navy", 3)
    cv.vline(23, 37, 43, "navy", 1)
    cv.vline(24, 36, 44, "navy", 0)
    # Recessed dark OLED telemetry screen (x=10..18, y=38..42)
    cv.rect(10, 38, 18, 42, "glass", 0)
    cv.hline(11, 17, 39, "teal", 5)
    cv.hline(11, 15, 41, "green", 4)
    cv.px(17, 41, "teal", 3)
    # Status LEDs on right of console (x=20..21)
    cv.px(20, 39, "orange", 5)
    cv.px(21, 39, "orange", 3)
    cv.px(20, 41, "teal", 5)
    cv.px(21, 41, "teal", 3)
    cv.hline(8, 23, 44, "steel", 2)

    # 5. Vertical Glowing Teal Crystal Capacitor Core & 3/4 Armored Struts (y=16..34, x=7..24)
    for y in range(16, 35):
        # Left sunlit 3/4 heavy steel/navy containment strut (x=7..10)
        cv.px(7, y, "steel", 0)
        cv.px(8, y, "steel", 6 if y < 26 else 5)
        cv.px(9, y, "steel", 4)
        cv.px(10, y, "teal" if (y % 5 != 0) else "navy", 3 if (y % 5 != 0) else 2)

        # Right shaded 3/4 heavy steel/navy containment strut (x=21..24)
        cv.px(21, y, "teal" if (y % 5 != 0) else "navy", 2)
        cv.px(22, y, "steel", 3)
        cv.px(23, y, "navy", 2)
        cv.px(24, y, "navy", 0)

        # Faceted Hexagonal Teal-Cyan-White Crystal Capacitor Column (x=11..20)
        cv.px(11, y, "teal", 2)
        cv.px(12, y, "glass", 4)
        cv.px(13, y, "teal", 4)
        cv.px(14, y, "teal", 5)
        # Blazing central plasma core spine (x=15..16)
        cv.px(15, y, "white", 6)
        cv.px(16, y, "white" if (y % 2 == 0) else "glass", 6)
        cv.px(17, y, "glass", 6)
        cv.px(18, y, "teal", 4)
        cv.px(19, y, "blue", 3)
        cv.px(20, y, "teal", 1)

    # 3 Curved 3/4 Brass/Gold Capacitor Stabilizer Rings Clamping the Crystal (y=20, 25, 30)
    for ry in (20, 25, 30):
        cv.hline(10, 21, ry, "yellow", 4)
        cv.hline(12, 16, ry, "yellow", 5)
        cv.px(10, ry, "yellow", 2)
        cv.px(20, ry, "orange", 3)
        cv.px(21, ry, "yellow", 1)
        # 1px cast ring shadow on crystal below
        cv.hline(11, 20, ry + 1, "teal", 2)
        cv.hline(14, 17, ry + 1, "teal", 4)

    # 6. Upper 3/4 Octagonal Emitter Crown & Triple Prongs (y=1..15, x=5..26)
    crown_spans = {
        9:  (9, 22),   # Rear crown edge
        10: (7, 24),   # 3/4 top plate back
        11: (6, 25),   # 3/4 top plate mid (with recessed teal vent)
        12: (5, 26),   # 3/4 top plate front highlight
        13: (5, 26),   # Front vertical crown fascia
        14: (6, 25),   # Crown lower bevel
        15: (7, 24),   # Collar transition shadow
    }
    for y, (lx, rx) in crown_spans.items():
        for x in range(lx, rx + 1):
            if y == 9 or x == lx or x == rx:
                cv.px(x, y, "steel" if x <= 16 else "navy", 0)
            elif y == 10:
                cv.px(x, y, "steel", 6 if x <= 16 else 5)
            elif y == 11:
                if 11 <= x <= 20:
                    cv.px(x, y, "white" if 14 <= x <= 17 else "teal", 6 if 14 <= x <= 17 else 5)
                else:
                    cv.px(x, y, "navy", 4 if x <= 16 else 3)
            elif y == 12:
                cv.px(x, y, "steel", 5 if x <= 17 else 4)
            elif y == 13:
                cv.px(x, y, "navy", 3 if x <= 16 else 2)
            elif y == 14:
                cv.px(x, y, "steel", 3 if x <= 16 else 2)
            else:
                cv.px(x, y, "navy", 0)

    # Triple Mana-Anchoring Emitter Prongs Rising from the 3/4 Crown Deck
    # Left Prong (x=8..10, y=3..10)
    for y in range(4, 11):
        cv.px(8, y, "steel", 0)
        cv.px(9, y, "steel", 5)
        cv.px(10, y, "navy", 2)
    cv.px(9, 2, "white", 6)
    cv.px(9, 3, "teal", 5)
    cv.px(8, 3, "teal", 4)

    # Right Prong (x=21..23, y=3..10)
    for y in range(4, 11):
        cv.px(21, y, "teal" if y <= 6 else "steel", 3)
        cv.px(22, y, "steel", 4)
        cv.px(23, y, "navy", 0)
    cv.px(22, 2, "white", 6)
    cv.px(22, 3, "teal", 5)
    cv.px(23, 3, "teal", 4)

    # Taller Central Main Suppression Spire (x=14..17, y=0..10)
    for y in range(3, 11):
        cv.px(14, y, "steel", 0)
        cv.px(15, y, "steel", 6)
        cv.px(16, y, "steel", 4)
        cv.px(17, y, "navy", 0)
    cv.hline(14, 17, 6, "yellow", 4)
    cv.hline(15, 16, 0, "teal", 4)
    cv.px(14, 1, "teal", 4)
    cv.hline(15, 16, 1, "white", 6)
    cv.px(17, 1, "teal", 4)
    cv.hline(14, 17, 2, "teal", 5)
    cv.px(15, 2, "white", 6)

    # Delicate Corona Mana Arcs Linking the Triple Prongs
    cv.px(11, 3, "glass", 5)
    cv.px(12, 2, "teal", 4)
    cv.px(19, 2, "teal", 4)
    cv.px(20, 3, "glass", 5)

    return cv


# ==============================================================================
# 4. hg-veh-gate-scanner-truck.png (5x2 = 80x32px, `--urban-class truck-side`)
#    Hunter Association Mobile Mana-Wave Radar Command Van
#    Anchored 1:1 to `references/mc-prop-kr-porter-blue-r.png` (facing RIGHT)
# ==============================================================================

def _draw_porter_scanner_wheel(cv: Canvas, cx: int) -> None:
    """Sculpt a 9px heavy-duty truck radial tire (x=cx-4..cx+4, y=21..29) + 5x5 alloy hub."""
    # Flared dark wheel-well arch (zero #000000; uses kuro[0]/navy[0]/asphalt[1])
    cv.hline(cx - 3, cx + 3, 19, "navy", 0)
    cv.hline(cx - 4, cx + 4, 20, "kuro", 0)
    for wy in range(21, 26):
        cv.px(cx - 5, wy, "kuro", 0)
        cv.px(cx + 5, wy, "kuro", 0)

    tire_spans = {
        21: (cx - 2, cx + 2),
        22: (cx - 3, cx + 3),
        23: (cx - 4, cx + 4),
        24: (cx - 4, cx + 4),
        25: (cx - 4, cx + 4),
        26: (cx - 4, cx + 4),
        27: (cx - 4, cx + 4),
        28: (cx - 3, cx + 3),
        29: (cx - 2, cx + 2),
    }
    for wy, (lx, rx) in tire_spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 23 and wx <= cx:
                cv.px(wx, wy, "kuro", 2)  # Sunlit upper-left tire shoulder sheen
            elif wy >= 28 or wx == lx or wx == rx:
                cv.px(wx, wy, "kuro", 0)
            else:
                cv.px(wx, wy, "kuro", 1)

    # Crisp 5x5 Heavy-Duty Silver Steel Lug Hub (x=cx-2..cx+2, y=23..27)
    for hy in range(23, 28):
        for hx in range(cx - 2, cx + 3):
            dx_h = abs(hx - cx)
            dy_h = abs(hy - 25)
            if dx_h == 2 and dy_h == 2:
                continue  # Rounded 5x5 hub corners
            if dx_h == 0 and dy_h == 0:
                cv.px(hx, hy, "kuro", 1)   # Center axle cap
            elif (dx_h + dy_h) == 1:
                cv.px(hx, hy, "steel", 6 if (hx <= cx and hy <= 25) else 4)
            else:
                cv.px(hx, hy, "steel", 5 if (hx <= cx and hy <= 25) else 3)


def _draw_rooftop_radar_and_dome(cv: Canvas) -> None:
    """Sculpt the 3D rotating parabolic mana-wave dish, sensor radome & whip antenna (y=0..7)."""
    # A. Rotating Parabolic Mana-Wave Radar Dish (x=9..23, y=0..7)
    # Armored elevation gimbal pedestal mounted on 3/4 roof deck (x=13..18, y=5..7)
    cv.rect(13, 5, 18, 7, "steel", 2)
    cv.hline(14, 17, 5, "steel", 4)
    cv.vline(13, 5, 7, "steel", 0)
    cv.vline(18, 5, 7, "steel", 0)
    cv.hline(12, 19, 7, "navy", 1)

    # Concave 3/4 parabolic reflector dish tilted up-right toward dimensional rifts (x=9..20, y=0..6)
    dish_rows = {
        0: (13, 18),
        1: (11, 19),
        2: (10, 19),
        3: (10, 18),
        4: (11, 17),
        5: (12, 16),
    }
    for y, (lx, rx) in dish_rows.items():
        for x in range(lx, rx + 1):
            if y == 0 or x == lx:
                cv.px(x, y, "coolwhite", 0)
            elif x == rx:
                cv.px(x, y, "steel", 4 if y <= 2 else 2)
            elif x <= lx + 2:
                # Shaded exterior back curve of parabolic dish
                cv.px(x, y, "coolwhite", 3 if y <= 2 else 2)
            elif y <= 2:
                # Sunlit upper concave bowl
                cv.px(x, y, "white", 6)
            else:
                # Lower concave reflector interior with subtle rib
                cv.px(x, y, "coolwhite", 5 if x >= 15 else 4)

    # Diagonal focal feedhorn strut + glowing cyan mana-wave LNB sensor tip
    cv.line(16, 3, 22, 1, "steel", 4)
    cv.px(21, 2, "steel", 2)
    cv.px(22, 1, "white", 6)
    cv.px(23, 1, "teal", 5)
    cv.px(22, 2, "teal", 4)

    # B. 3/4 Aerodynamic Mana-Spectrum Sensor Radome (x=30..42, y=2..7)
    dome_rows = {
        2: (33, 39),
        3: (31, 41),
        4: (30, 42),
        5: (30, 42),
        6: (30, 42),
    }
    for y, (lx, rx) in dome_rows.items():
        for x in range(lx, rx + 1):
            if y == 2 or x == lx or x == rx:
                cv.px(x, y, "coolwhite" if x <= 38 else "navy", 0)
            elif y == 3:
                cv.px(x, y, "white" if x <= 37 else "coolwhite", 6 if x <= 37 else 4)
            elif y == 4:
                cv.px(x, y, "coolwhite", 5 if x <= 36 else 3)
            elif y == 5:
                # Equatorial dark navy optical mana-slit with active cyan sweep
                if 34 <= x <= 38:
                    cv.px(x, y, "white" if x == 36 else "teal", 6 if x == 36 else 5)
                else:
                    cv.px(x, y, "navy", 2)
            else:
                # Steel mounting ring on roof
                cv.px(x, y, "steel", 4 if x <= 36 else 2)
    cv.hline(31, 41, 7, "navy", 1)

    # C. High-Gain Telemetry Whip Antenna (x=46, y=1..7)
    cv.vline(46, 2, 6, "steel", 4)
    cv.px(46, 5, "steel", 2)
    cv.px(46, 7, "navy", 0)
    cv.px(46, 1, "orange", 5)


def gen_gate_scanner_truck(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """Generate `hg-veh-gate-scanner-truck.png` (80x32, 5x2 `truck-side`)."""
    cv = Canvas(80, 32, ramps)

    # 1. Porter-Standard 2-Step Ground Contact Shadow (y=27..30, x=4..78)
    cv.hline(6, 76, 26, "asphalt", 1)
    cv.rect(5, 27, 77, 29, "asphalt", 0)
    cv.px(4, 28, "asphalt", 1)
    cv.px(78, 28, "asphalt", 1)
    cv.px(78, 29, "asphalt", 1)
    cv.hline(6, 76, 30, "asphalt", 1)

    # 2. Mobile Mana-Wave Command Box Module on Left (x=3..51, y=5..23)
    # 3/4 Visible Box Roof Slab (y=5..9, 30%+ top visibility matching Porter tarp/box standard)
    cv.hline(5, 50, 5, "coolwhite", 0)
    cv.hline(4, 51, 6, "white", 6)
    cv.rect(4, 7, 51, 8, "coolwhite", 4)
    for rx in (12, 26, 40):
        cv.vline(rx, 6, 8, "coolwhite", 3)   # Stamped roof structural ribs
    cv.hline(3, 51, 9, "steel", 5)          # Anodized aluminum roof cant-rail
    cv.hline(6, 29, 9, "white", 6)          # Sunlit specular cant-rail highlight
    cv.px(4, 9, "red", 4)                   # Rear corner clearance LED
    cv.px(50, 9, "orange", 4)               # Front corner clearance LED

    # Rooftop Parabolic Dish, Sensor Radome & Whip Antenna (drawn over roof deck)
    _draw_rooftop_radar_and_dome(cv)

    # Command Box Side Wall: Coolwhite Upper + Teal/Blue Association Livery + Navy Armor Skirt
    cv.rect(4, 10, 51, 17, "coolwhite", 4)
    cv.hline(4, 50, 10, "white", 6)         # Crisp highlight below cant-rail
    cv.hline(4, 51, 18, "teal", 4)          # Hunter Association cyan-teal stripe
    cv.hline(4, 51, 19, "blue", 4)          # Hunter Association sapphire stripe
    cv.rect(4, 20, 51, 22, "navy", 2)       # Heavy navy lower armor skirt
    cv.hline(4, 51, 20, "navy", 3)
    cv.hline(3, 51, 23, "steel", 3)         # Lower aluminum rub-rail
    # Rear vertical corner post & tail-lamp cluster (x=3..4)
    cv.vline(3, 6, 23, "coolwhite", 0)
    cv.vline(4, 10, 17, "steel", 5)
    cv.px(3, 18, "orange", 4)
    cv.px(4, 18, "orange", 5)
    cv.rect(3, 19, 4, 21, "red", 4)
    cv.px(4, 20, "red", 5)
    cv.vline(51, 6, 23, "coolwhite", 2)

    # Golden Hunter Association Hex-Shield Emblem on Rear Quarter (x=6..11, y=11..16)
    cv.rect(6, 11, 11, 16, "navy", 1)
    cv.hline(7, 10, 11, "navy", 3)
    cv.hline(7, 10, 16, "navy", 0)
    cv.hline(7, 10, 13, "yellow", 5)        # Golden winged crossbar
    cv.vline(8, 12, 15, "yellow", 5)
    cv.vline(9, 12, 15, "yellow", 4)
    cv.px(7, 12, "yellow", 4)
    cv.px(10, 12, "yellow", 4)

    # Recessed Side Mana-Wave Telemetry Oscilloscope Screen (x=14..31, y=11..17)
    cv.rect(14, 11, 31, 17, "steel", 1)     # Armored weatherproof bezel
    cv.hline(14, 31, 11, "steel", 3)        # Top rain visor lip
    cv.rect(15, 12, 30, 16, "glass", 0)     # Deep dark OLED screen
    # Subtle grid dots
    for gx in (18, 22, 26):
        cv.px(gx, 13, "navy", 2)
        cv.px(gx, 15, "navy", 2)
    # Vivid multi-peak mana-wave telemetry trace + S-Rank spike alert
    wave_y = [15, 15, 14, 13, 15, 16, 14, 12, 13, 15, 14, 13, 14, 15]
    for idx_w, wy in enumerate(wave_y):
        wx = 16 + idx_w
        if wy == 12:
            cv.px(wx, wy, "orange", 5)      # High-mana resonance peak alert
            cv.px(wx, wy + 1, "yellow", 4)
        elif wy == 13:
            cv.px(wx, wy, "white", 6)
        else:
            cv.px(wx, wy, "teal", 5 if (idx_w % 2 == 0) else 4)
    cv.px(29, 12, "orange", 5)              # Recording indicator LED

    # Crew Tech Access Door & Louvered Generator Cooling Vents (x=34..49, y=11..22)
    cv.vline(34, 10, 22, "coolwhite", 2)
    cv.vline(42, 10, 22, "coolwhite", 2)
    cv.vline(34, 20, 22, "navy", 1)
    cv.vline(42, 20, 22, "navy", 1)
    # Tinted door porthole window with diagonal gleam (x=36..40, y=12..15)
    cv.rect(36, 12, 40, 15, "navy", 0)
    cv.rect(37, 13, 39, 14, "glass", 2)
    cv.px(37, 13, "glass", 5)
    cv.px(38, 14, "glass", 4)
    cv.hline(35, 36, 17, "steel", 1)        # Recessed door latch
    # Louvered equipment bay vents (x=44..49, y=11..16)
    for ly in (11, 13, 15):
        cv.hline(44, 49, ly, "steel", 2)
        cv.hline(44, 49, ly + 1, "coolwhite", 3)

    # Structural Shadow Gap Between Command Box & Tilt-Cab (x=52, y=8..24)
    cv.vline(52, 8, 24, "navy", 0)

    # 3. Cab-Over-Engine 3/4 White & Navy Tactical Cab on Right (x=53..76, y=4..25)
    # Direct match to `mc-prop-kr-porter-blue-r.png` cab proportions & 3/4 roof/windshield!
    # Dual-color Hunter Association emergency lightbar on cab roof (x=57..64, y=4..6)
    cv.hline(57, 64, 6, "steel", 1)
    cv.rect(57, 4, 59, 5, "blue", 4)
    cv.px(58, 4, "blue", 5)
    cv.rect(60, 4, 61, 5, "white", 6)
    cv.rect(62, 4, 64, 5, "orange", 4)
    cv.px(63, 4, "yellow", 5)

    # 3/4 Sunlit Cab Roof (x=53..69, y=6..10)
    cv.hline(54, 67, 6, "coolwhite", 0)
    cv.hline(53, 68, 7, "white", 6)
    for y in range(8, 11):
        rx_cab = 68 + ((y - 7) // 2)
        cv.hline(53, rx_cab, y, "coolwhite", 4)
        if y == 8:
            cv.hline(56, 65, y, "coolwhite", 3)  # Stamped Porter roof rib
        if y == 10:
            cv.hline(53, rx_cab, y, "white", 6)  # Near roof drip-rail highlight

    # Raked 3/4 Front Windshield on Right (x=68..75, y=7..16)
    for y in range(7, 17):
        wy_off = y - 7
        wx0 = 68 + (wy_off // 2)
        wx1 = wx0 + 2
        cv.px(wx1 + 1, y, "navy", 0)             # Far-right A-pillar contour
        for wx in range(wx0, wx1 + 1):
            if wy_off in (2, 3, 4) and wx == wx0 + 1:
                cv.px(wx, y, "white" if wy_off == 2 else "glass", 6)
            elif wx == wx0:
                cv.px(wx, y, "glass", 4)
            else:
                cv.px(wx, y, "glass", 2)

    # Side Cab Door Frame & Dipped Porter Window with Diagonal Reflection (x=53..70, y=11..16)
    cv.rect(53, 11, 69, 16, "coolwhite", 4)
    cv.vline(53, 7, 24, "coolwhite", 2)
    # Recessed dark window seal (x=56..66, y=11..16, with dipped right corner)
    cv.rect(56, 11, 66, 15, "navy", 0)
    cv.rect(63, 15, 66, 16, "navy", 0)
    cv.rect(57, 12, 65, 14, "glass", 1)
    cv.rect(63, 14, 65, 15, "glass", 1)
    # Crisp 45-degree twin diagonal glass reflections (exact Porter signature!)
    cv.line(58, 14, 60, 12, "glass", 6)
    cv.line(59, 14, 61, 12, "glass", 4)
    cv.line(62, 14, 64, 12, "glass", 5)

    # Protruding Commercial Black/Steel Side Mirror Assembly at A-Pillar (x=66..68, y=13..16)
    cv.rect(66, 13, 68, 16, "kuro", 0)
    cv.vline(67, 14, 15, "steel", 3)

    # Lower Cab Body, Livery Continuity, Door Handle, Headlamp & Steel Bumper (x=53..76, y=17..25)
    cv.hline(53, 73, 17, "white", 6)
    cv.hline(53, 74, 18, "coolwhite", 4)
    cv.hline(53, 74, 19, "teal", 4)
    cv.hline(53, 74, 20, "blue", 4)
    cv.rect(53, 21, 74, 23, "navy", 2)
    cv.rect(53, 24, 72, 25, "navy", 1)
    cv.vline(67, 17, 23, "coolwhite", 2)    # Front cab door shutline
    cv.hline(56, 58, 18, "steel", 1)        # Horizontal Porter door handle
    cv.hline(68, 69, 20, "orange", 4)       # Side amber turn-signal repeater

    # Vertical Stacked COE Headlamp on Right Nose (x=73..75, y=16..20)
    cv.rect(73, 16, 75, 16, "orange", 4)
    cv.px(74, 16, "yellow", 5)
    cv.rect(73, 17, 75, 20, "coolwhite", 5)
    cv.px(74, 18, "white", 6)
    cv.px(75, 19, "glass", 5)
    cv.vline(76, 16, 21, "navy", 0)

    # Heavy Front Bumper & Yellow Fog Lamp (x=71..76, y=22..25)
    cv.rect(71, 22, 76, 25, "kuro", 1)
    cv.hline(71, 75, 22, "steel", 3)
    cv.px(74, 23, "yellow", 5)
    cv.px(73, 23, "orange", 4)
    cv.vline(76, 22, 25, "kuro", 0)

    # 4. Underbody Auxiliary Battery Pod, Side Underrun Guard & Porter Heavy Wheels
    cv.hline(5, 51, 24, "kuro", 1)
    cv.rect(28, 23, 45, 26, "steel", 3)     # Stainless battery/stabilizer pod between axles
    cv.hline(28, 45, 24, "steel", 5)
    cv.vline(28, 23, 26, "kuro", 0)
    cv.vline(45, 23, 26, "kuro", 0)
    cv.vline(36, 23, 26, "steel", 1)
    # Rear mudflap & bumperette (x=5..8, y=24..26)
    cv.rect(5, 24, 8, 26, "kuro", 1)
    cv.vline(11, 23, 27, "kuro", 0)

    # Detailed 9px Heavy-Duty Wheels + 5x5 Steel Hubs (rear cx=18, front cx=62)
    _draw_porter_scanner_wheel(cv, cx=18)
    _draw_porter_scanner_wheel(cv, cx=62)

    return cv


# ==============================================================================
# 5. hg-prop-control-barricade.png (4x2 = 64x32px)
#    Heavy Amber-Gold & Gunmetal Hunter Association Blast Barricade (`<< ! >>`)
# ==============================================================================

def _draw_amber_hazard_band(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    period: int = 6,
    bright_top: bool = True,
) -> None:
    """45-degree high-visibility amber-yellow & gunmetal hazard stripe band."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(x0, x1 + 1):
            phase = (x - x0 + dy) % period
            if phase < period // 2:
                if bright_top and y == y0:
                    cv.px(x, y, "orange", 5)
                elif y == y1:
                    cv.px(x, y, "orange", 3)
                else:
                    cv.px(x, y, "orange", 4)
            else:
                if bright_top and y == y0:
                    cv.px(x, y, "steel", 2)
                else:
                    cv.px(x, y, "asphalt", 1)


def _draw_amber_beacon_dome(cv: Canvas, x0: int, y0: int) -> None:
    """Sculpt a 5x5 caged blinking amber strobe beacon (`orange`/`cha`/`white`)."""
    # Mounting collar at y0+4
    cv.hline(x0, x0 + 4, y0 + 4, "steel", 2)
    cv.px(x0 + 1, y0 + 4, "steel", 4)
    # Amber lens dome (y0..y0+3) with material-colored orange[0]/red[0] cage contour
    cv.hline(x0 + 1, x0 + 3, y0, "orange", 0)
    for dy in (1, 2, 3):
        cv.px(x0, y0 + dy, "orange", 0)
        cv.px(x0 + 4, y0 + dy, "red", 0)
    cv.px(x0 + 1, y0 + 1, "white", 6)
    cv.px(x0 + 2, y0 + 1, "orange", 5)
    cv.px(x0 + 3, y0 + 1, "orange", 4)
    cv.px(x0 + 1, y0 + 2, "orange", 5)
    cv.px(x0 + 2, y0 + 2, "white", 6)
    cv.px(x0 + 3, y0 + 2, "orange", 5)
    cv.hline(x0 + 1, x0 + 3, y0 + 3, "orange", 3)
    cv.px(x0 + 2, y0 + 3, "orange", 4)


def gen_control_barricade(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """Generate `hg-prop-control-barricade.png` (64x32, 4x2)."""
    cv = Canvas(64, 32, ramps)

    # 1. Ground Contact Shadow Shifted +1px Bottom-Right (y=27..30, x=3..61)
    cv.hline(5, 59, 27, "asphalt", 1)
    cv.rect(4, 28, 60, 29, "asphalt", 0)
    cv.px(3, 29, "asphalt", 1)
    cv.px(61, 29, "asphalt", 1)
    cv.hline(5, 59, 30, "asphalt", 1)

    # 2. Three Weighted Rubber-and-Steel 3/4 Anti-Ram Stabilizer Feet (y=24..29)
    feet_x = [(3, 13), (27, 36), (50, 60)]
    for fx0, fx1 in feet_x:
        # 3/4 Top sloped rubber pad bevel (y=25..26)
        cv.hline(fx0 + 1, fx1 - 1, 25, "asphalt", 4)
        cv.hline(fx0, fx1, 26, "asphalt", 3)
        cv.px(fx0, 26, "asphalt", 0)
        cv.px(fx1, 26, "asphalt", 0)
        # Heavy front rubber block + amber-gold high-vis toe stripe (y=27..29)
        cv.rect(fx0, 27, fx1, 28, "asphalt", 1)
        cv.hline(fx0, fx1, 29, "asphalt", 0)
        cv.px(fx0, 27, "asphalt", 0)
        cv.px(fx1, 27, "asphalt", 0)
        cv.hline(fx0 + 3, fx1 - 3, 27, "orange", 5)

    # Horizontal steel under-truss bar linking the three weighted feet (y=25..26)
    cv.hline(14, 26, 25, "steel", 3)
    cv.hline(14, 26, 26, "steel", 1)
    cv.hline(37, 49, 25, "steel", 3)
    cv.hline(37, 49, 26, "steel", 1)

    # 3. 3/4 Sloped Gunmetal Blast Top Deck & Diagonal Amber/Steel Hazard Lip (x=9..54, y=6..10)
    cv.hline(9, 54, 6, "steel", 0)
    cv.hline(9, 54, 7, "steel", 6)          # Sunlit rear-top armor bevel
    cv.hline(9, 54, 8, "steel", 4)          # 3/4 top blast plate
    for rx in (16, 26, 37, 47):
        cv.px(rx, 8, "steel", 2)            # Top armor bolt rivets
    # Beveled front-top 45-degree amber-yellow/gunmetal hazard stripe band (y=9..10)
    _draw_amber_hazard_band(cv, 10, 9, 53, 10, period=6, bright_top=True)
    # Subtle warm amber light spill from beacons onto outer ends of top deck
    cv.hline(10, 12, 7, "orange", 5)
    cv.hline(51, 53, 7, "orange", 4)

    # 4. Left & Right Heavy Octagonal Gunmetal End-Pylons (x=4..9 and x=54..59, y=6..25)
    for px0, left_post in ((4, True), (54, False)):
        # 3/4 Pylon top cap (y=6..8)
        cv.hline(px0 + 1, px0 + 4, 6, "steel", 0)
        cv.hline(px0, px0 + 5, 7, "steel", 6 if left_post else 5)
        cv.hline(px0, px0 + 5, 8, "steel", 5 if left_post else 4)
        # Vertical armored column shaft (y=9..24)
        for y in range(9, 25):
            cv.px(px0, y, "steel", 0)
            cv.px(px0 + 1, y, "steel", 5 if left_post else 4)
            cv.px(px0 + 2, y, "steel", 4 if left_post else 3)
            cv.px(px0 + 3, y, "steel", 3 if left_post else 2)
            cv.px(px0 + 4, y, "navy", 2 if left_post else 1)
            cv.px(px0 + 5, y, "steel", 0)
        # Bolted horizontal reinforcement collars at y=11 and y=22
        cv.hline(px0 + 1, px0 + 4, 11, "steel", 2)
        cv.hline(px0 + 1, px0 + 4, 22, "steel", 2)
        cv.hline(px0, px0 + 5, 25, "steel", 0)

    # 5. Dual Blinking Amber Strobe Beacons Mounted on the End-Pylons (y=1..5)
    _draw_amber_beacon_dome(cv, x0=5, y0=1)
    _draw_amber_beacon_dome(cv, x0=54, y0=1)

    # 6. Recessed Armored Control Sign: Universal `<< ! >>` Warning Triangle + Hazard Chevrons
    # Structural bezel around front sign (x=10..53, y=11..24)
    cv.hline(10, 53, 11, "steel", 2)
    cv.rect(10, 12, 53, 21, "kuro", 0)
    # Crisp dark navy/slate LED matrix interior (x=11..52, y=12..21) with amber corner rivets
    for y in range(12, 22):
        for x in range(11, 53):
            cv.px(x, y, "navy" if (x + y) % 4 != 0 else "kuro", 0)
    for rx in (11, 52):
        cv.px(rx, 12, "orange", 4)
        cv.px(rx, 21, "orange", 3)

    # Centered Bold Warning Exclamation Triangle (`!`) at x=26..37, y=12..21 (12w x 10h)
    tri_spans = {
        12: (31, 32),
        13: (30, 33),
        14: (29, 34),
        15: (29, 34),
        16: (28, 35),
        17: (28, 35),
        18: (27, 36),
        19: (27, 36),
        20: (26, 37),
    }
    for ty, (lx, rx) in tri_spans.items():
        # 1px dark drop shadow at right/bottom for crisp 3D depth
        cv.px(rx + 1, ty + 1, "ink", 0)
        for tx in range(lx, rx + 1):
            if tx == lx or ty == 12:
                cv.px(tx, ty, "orange", 5)
            elif tx == rx or ty == 20:
                cv.px(tx, ty, "orange", 3)
            else:
                cv.px(tx, ty, "orange", 5 if ty <= 16 else 4)
    # Specular highlight on upper-left apex bevel
    cv.px(31, 13, "white", 6)
    cv.px(30, 14, "cha", 7)
    # Bold 2px-wide dark exclamation mark (`!`) inside triangle
    cv.rect(31, 14, 32, 17, "ink", 0)
    cv.rect(31, 19, 32, 19, "ink", 0)

    # Flanking Directional Hazard Chevrons: Left `<<` (x=13..23) & Right `>>` (x=40..50), y=13..20
    # Left chevrons pointing outward-left (`< <`): apex at y=16..17
    for c_idx, base_x in enumerate((13, 19)):
        tone_hi = 5 if c_idx == 0 else 4
        for dy_arm in range(4):
            y_up = 16 - dy_arm
            y_dn = 17 + dy_arm
            ax = base_x + dy_arm
            # 2px thick crisp LED chevron stroke + subtle warm glow
            for xx, ti in ((ax, tone_hi), (ax + 1, tone_hi), (ax + 2, 3)):
                cv.px(xx, y_up, "orange", ti)
                cv.px(xx, y_dn, "orange", ti)
        # Hot core gleam at chevron tip
        cv.px(base_x, 16, "white" if c_idx == 0 else "cha", 6 if c_idx == 0 else 7)
        cv.px(base_x + 1, 16, "orange", 5)

    # Right chevrons pointing outward-right (`> >`): mirror-symmetric at x=40..50
    for c_idx, tip_x in enumerate((50, 44)):
        tone_hi = 5 if c_idx == 0 else 4
        for dy_arm in range(4):
            y_up = 16 - dy_arm
            y_dn = 17 + dy_arm
            ax = tip_x - dy_arm
            for xx, ti in ((ax, tone_hi), (ax - 1, tone_hi), (ax - 2, 3)):
                cv.px(xx, y_up, "orange", ti)
                cv.px(xx, y_dn, "orange", ti)
        cv.px(tip_x, 16, "white" if c_idx == 0 else "cha", 6 if c_idx == 0 else 7)
        cv.px(tip_x - 1, 16, "orange", 5)

    # Lower steel sill + Amber-and-Gunmetal Hazard Kickplate (y=22..24)
    cv.hline(10, 53, 22, "steel", 4)
    _draw_amber_hazard_band(cv, 10, 23, 53, 24, period=6, bright_top=False)

    return cv


# ==============================================================================
# 6. hg-prop-portable-floodlight.png (2x3 = 32x48px)
#    Tactical Yellow Generator Box + Telescopic Mast + Dual Blazing Floodlights
# ==============================================================================

def _draw_floodlight_head_34(cv: Canvas, x0: int, y0: int) -> None:
    """Sculpt a 13w x 11h 3/4 die-cast halogen floodlight head with blazing lens (`x0..x0+12, y0..y0+10`).

    Features a visible 3/4 angled cooling-fin top visor (`y0..y0+3`), yellow corner
    bumper guards, 1px shaded 3/4 right side casing (`x0+12`), and a blazing halogen
    parabolic reflector (`coolwhite`/`white`/`yellow` filament core).
    """
    # 3/4 Top Visor & Cooling Fins (y0..y0+3)
    cv.hline(x0 + 1, x0 + 11, y0, "steel", 0)
    cv.hline(x0 + 1, x0 + 11, y0 + 1, "steel", 5)
    # Cooling fin ribs across 3/4 top hood
    for fx in range(x0 + 2, x0 + 11, 2):
        cv.px(fx, y0 + 1, "steel", 3)
        cv.px(fx, y0 + 2, "steel", 2)
    cv.hline(x0, x0 + 11, y0 + 2, "steel", 4)
    cv.hline(x0, x0 + 11, y0 + 3, "steel", 6)  # Crisp sunlit front visor brow

    # Tactical yellow corner impact bumpers on top corners
    cv.rect(x0, y0 + 1, x0 + 1, y0 + 2, "yellow", 4)
    cv.px(x0, y0 + 1, "yellow", 5)
    cv.rect(x0 + 10, y0 + 1, x0 + 11, y0 + 2, "yellow", 4)

    # Outer die-cast frame + 3/4 right side depth wall (y0+3..y0+10)
    cv.rect(x0, y0 + 4, x0 + 11, y0 + 9, "steel", 1)
    cv.vline(x0, y0 + 3, y0 + 9, "steel", 0)
    cv.vline(x0 + 11, y0 + 3, y0 + 9, "steel", 2)
    cv.vline(x0 + 12, y0 + 2, y0 + 9, "steel", 0)  # 3/4 right housing contour
    cv.hline(x0 + 1, x0 + 11, y0 + 10, "steel", 0)

    # Blazing Halogen Parabolic Reflector & Tempered Lens (x0+1..x0+10, y0+4..y0+9)
    cv.rect(x0 + 1, y0 + 4, x0 + 10, y0 + 9, "coolwhite", 4)
    cv.hline(x0 + 1, x0 + 10, y0 + 4, "glass", 6)
    cv.hline(x0 + 1, x0 + 10, y0 + 9, "coolwhite", 3)
    # Inner incandescent white halogen reflector bowl
    cv.rect(x0 + 2, y0 + 5, x0 + 9, y0 + 8, "white", 6)
    cv.px(x0 + 2, y0 + 5, "coolwhite", 5)
    cv.px(x0 + 9, y0 + 8, "coolwhite", 5)
    # Warm tungsten-halogen filament tube at center (y0+6..y0+7)
    cv.hline(x0 + 4, x0 + 7, y0 + 6, "yellow", 5)
    cv.hline(x0 + 4, x0 + 7, y0 + 7, "cream", 6)
    cv.px(x0 + 3, y0 + 6, "yellow", 4)
    cv.px(x0 + 8, y0 + 6, "yellow", 4)


def gen_portable_floodlight(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """Generate `hg-prop-portable-floodlight.png` (32x48, 2x3)."""
    cv = Canvas(32, 48, ramps)

    # 1. Oval Contact Shadow Under Outrigger Footprint (y=41..46, x=2..30)
    draw_oval_contact_shadow(cv, cx=15.5, cy=43.0, rx=13.0, ry=3.2, shift_x=1, shift_y=1)

    # 2. Splayed Steel Tripod / Outrigger Stabilizer Legs + Rubber Feet (y=38..46)
    # Left splayed stabilizer leg (x=2..7, y=40..44)
    cv.line(7, 40, 3, 43, "steel", 4)
    cv.line(7, 41, 3, 44, "steel", 1)
    cv.rect(2, 43, 5, 44, "asphalt", 0)
    cv.px(3, 43, "yellow", 4)

    # Right splayed stabilizer leg extending from mast collar (x=23..29, y=38..44)
    cv.line(23, 38, 28, 42, "steel", 4)
    cv.line(23, 39, 28, 43, "steel", 1)
    cv.rect(26, 42, 29, 44, "asphalt", 0)
    cv.px(28, 42, "yellow", 4)

    # Front-center leveling foot beneath generator frame (x=13..17, y=43..46)
    cv.rect(13, 43, 17, 45, "steel", 2)
    cv.hline(14, 16, 44, "steel", 5)
    cv.hline(13, 17, 46, "asphalt", 0)

    # 3. Tactical Yellow 3/4 Generator Box (`yellow`/`steel`, x=5..25, y=28..42)
    # Sculpted with genuine 3/4 top hood (y=28..32), front face (x=6..20, y=33..41),
    # and shaded right 3/4 side panel (x=21..25, y=29..40)!
    # 3/4 Top Hood Deck (y=28..32, cleanly receding +4px right over 4px height)
    cv.hline(10, 24, 28, "yellow", 0)
    cv.hline(9, 24, 29, "yellow", 5)
    cv.hline(8, 23, 30, "yellow", 4)
    cv.hline(7, 22, 31, "yellow", 4)
    cv.hline(6, 20, 32, "yellow", 5)        # Sunlit front-top hood crease

    # Red fuel filler cap on top-left of hood (x=9..11, y=29..30) + steel exhaust cap (x=19..21)
    cv.rect(9, 29, 11, 30, "red", 4)
    cv.px(10, 29, "red", 5)
    cv.px(11, 30, "red", 1)
    cv.rect(19, 29, 21, 30, "steel", 2)
    cv.px(20, 29, "steel", 4)

    # Front Control & Cooling Grille Face (x=6..20, y=33..41)
    cv.rect(6, 33, 20, 40, "yellow", 3)
    cv.hline(6, 20, 33, "yellow", 4)
    cv.hline(6, 20, 40, "yellow", 2)
    cv.hline(6, 20, 41, "yellow", 0)
    cv.vline(5, 31, 41, "steel", 0)         # Tubular steel roll-cage left upright
    cv.vline(6, 32, 40, "steel", 3)

    # Recessed dark cooling louver grille (x=8..13, y=35..39)
    cv.rect(8, 35, 13, 39, "asphalt", 0)
    cv.hline(9, 12, 36, "steel", 3)
    cv.hline(9, 12, 38, "steel", 3)

    # Digital power meter & breaker switch panel (x=15..19, y=35..39)
    cv.rect(15, 35, 19, 39, "steel", 1)
    cv.px(16, 36, "teal", 5)                # Green/cyan generator active LED
    cv.px(17, 36, "teal", 4)
    cv.px(18, 36, "orange", 5)              # Load indicator LED
    cv.hline(16, 18, 38, "steel", 4)

    # Shaded Right 3/4 Side Panel of Generator (x=21..24, receding diagonally top & bottom)
    for sx in range(21, 25):
        dx_s = sx - 20
        y_top = 32 - dx_s
        y_bot = 41 - dx_s
        for sy in range(y_top, y_bot + 1):
            if sx == 24 or sy == y_bot:
                cv.px(sx, sy, "yellow" if sy < y_bot else "asphalt", 0)
            elif sx == 21:
                cv.px(sx, sy, "steel", 2)   # Front-right roll-cage corner post
            else:
                cv.px(sx, sy, "yellow", 2 if sy <= y_top + 4 else 1)
    # Recoil pull-cord housing on shaded right side (x=22..23, y=33..36)
    cv.rect(22, 33, 23, 36, "steel", 1)
    cv.px(22, 34, "steel", 3)

    # 4. Telescopic Chrome Steel Mast + Locking Collars + Coiled Power Cord (y=15..28)
    for y in range(15, 29):
        cv.px(13, y, "steel", 0)
        cv.px(14, y, "steel", 6)            # Sunlit left chrome highlight
        cv.px(15, y, "steel", 4)
        cv.px(16, y, "steel", 2)            # Shaded right cylinder
        cv.px(17, y, "steel", 0)

    # Two high-visibility yellow telescopic twist-lock collars (y=19 and y=24)
    for cy_lock in (19, 24):
        cv.hline(12, 18, cy_lock, "yellow", 4)
        cv.px(13, cy_lock, "yellow", 5)
        cv.px(14, cy_lock, "yellow", 5)
        cv.px(18, cy_lock, "orange", 3)
        cv.px(12, cy_lock, "yellow", 1)

    # Spiral black/steel insulated power cord winding alongside the mast (x=18..20, y=15..28)
    for cy_cord in range(15, 29):
        cx_cord = 18 + (1 if (cy_cord % 3 == 0) else 0)
        cv.px(cx_cord, cy_cord, "asphalt", 1)
        if cy_cord % 3 == 1:
            cv.px(cx_cord + 1, cy_cord, "asphalt", 0)

    # 5. Horizontal Steel T-Bar Crossarm & U-Yoke Brackets (x=6..25, y=12..15)
    cv.hline(6, 25, 13, "steel", 5)
    cv.hline(6, 25, 14, "steel", 2)
    cv.hline(7, 24, 15, "steel", 0)
    cv.px(5, 13, "steel", 0)
    cv.px(26, 13, "steel", 0)
    # Center T-junction weatherproof splitter box (x=13..18, y=12..15)
    cv.rect(13, 12, 18, 14, "steel", 3)
    cv.hline(14, 17, 12, "steel", 5)
    cv.px(15, 13, "orange", 4)
    # Left & Right swivel U-bracket posts (x=8, x=23)
    cv.vline(8, 12, 13, "steel", 4)
    cv.vline(23, 12, 13, "steel", 4)

    # 6. Dual Blazing 3/4 Die-Cast Halogen Floodlight Heads (y=2..12)
    _draw_floodlight_head_34(cv, x0=2, y0=2)    # Left floodlight head (x=2..14, y=2..12)
    _draw_floodlight_head_34(cv, x0=17, y0=2)   # Right floodlight head (x=17..29, y=2..12)

    return cv


# ==============================================================================
# Batch Entry Point
# ==============================================================================

SPRITE_BUILDERS = (
    ("hg-str-red-gate-srank.png", gen_red_gate_srank),
    ("hg-str-blue-gate-arank.png", gen_blue_gate_arank),
    ("hg-str-mana-suppression-pylon.png", gen_mana_suppression_pylon),
    ("hg-veh-gate-scanner-truck.png", gen_gate_scanner_truck),
    ("hg-prop-control-barricade.png", gen_control_barricade),
    ("hg-prop-portable-floodlight.png", gen_portable_floodlight),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate G12 Hunter-Gate Dimensional Gates & Scanner Perimeter (6 PNGs)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output staging directory for 1x PNGs (default: tiledata/hunter-gate/ogv2-w12/_stage_g12)",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE,
        help="Locked palette JSON path (default: harness/object-gen-v2/palettes/hunter-gate.json)",
    )
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Comma-separated filenames or stems to emit (empty = all 6).",
    )
    parser.add_argument(
        "--x4",
        action="store_true",
        help="Also emit *-x4.png nearest-neighbor previews alongside 1x PNGs",
    )
    return parser.parse_args()


def main() -> int:
    import shutil
    import sys
    import tempfile

    sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))
    from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

    args = parse_args()
    ramps = load_ramps(args.palette)
    allowed_rgb = load_palette(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    only_set = {s.strip().removesuffix(".png") for s in args.only.split(",") if s.strip()}

    failed = False
    with tempfile.TemporaryDirectory(prefix="stage_g12_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for filename, builder in SPRITE_BUILDERS:
            if only_set and filename.removesuffix(".png") not in only_set:
                continue
            stg_path = stage_dir / filename
            out_path = args.out_dir / filename
            cv = builder(ramps)
            cv.save(stg_path, also_x4=False)
            rep = verify_sprite(stg_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
            print(
                f"[{status}] {filename} ({rep.width}x{rep.height}) "
                f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                failed = True
            else:
                staged.append((stg_path, out_path))
                if args.x4:
                    x4 = cv.im.resize((cv.w * 4, cv.h * 4), resample=Image.Resampling.NEAREST)
                    x4.save(out_path.with_name(f"{out_path.stem}-x4.png"), format="PNG")

        if not failed:
            for stg_path, out_path in staged:
                shutil.copy2(stg_path, out_path)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
