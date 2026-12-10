#!/usr/bin/env python3
"""1-Pass Blank-Slate 3/4 pixel-art generator for SF01 batch sf01_b06.

Slug: sf01_bridge_medbay_lab / Batch: sf01_b06
Title: 기관실·워프 코어·발전기·배관 설비 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked RGBA, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane 25-45% height + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def oct_rect(
        self, x0: int, y0: int, x1: int, y1: int, cut: int, col: tuple[int, int, int, int]
    ) -> None:
        """Filled chamfered rectangle (octagonal silhouette, never a flat rectangle)."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w01-eng-warp (3x4 = 48x64, Class A)
# Monumental vertical plasma-warp column ringed with glowing cyan containment coils.
# ---------------------------------------------------------------------------
def make_eng_warp() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    ora = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right octagonal contact shadow
    c.shadow_ellipse(25.0, 56.5, 20.5, 6.2, asp[0])
    c.shadow_ellipse(24.5, 57.5, 19.0, 5.2, asp[1])

    # --- Heavy octagonal armored deck pedestal base (y=44..60, x=4..43) ---
    c.oct_rect(4, 44, 43, 60, 6, kur[0])  # dark-ramp outline
    # Front beveled armor skirt (y=51..59)
    c.oct_rect(5, 50, 42, 59, 5, kur[2])
    c.rect(10, 52, 23, 58, kur[3])  # top-left lit left facet
    c.rect(24, 52, 37, 58, kur[1])  # shaded right facet
    c.rect(15, 53, 32, 59, kur[2])  # center front facet
    c.hline(15, 32, 53, stl[4])     # front facet bevel lip
    # Recessed glowing cyan status bar & hazard clamps on front pedestal skirt
    c.rect(19, 55, 28, 57, gls[1])
    c.hline(20, 27, 56, gls[5])
    c.px(22, 56, whi[6])
    c.px(25, 56, whi[6])
    # Anchor shoes with yellow-orange hazard stripes at 4 corners
    for ax0, ax1 in ((5, 11), (36, 42)):
        c.rect(ax0, 54, ax1, 58, kur[1])
        c.hline(ax0 + 1, ax1 - 1, 54, ora[4])
        c.px(ax0 + 2, 55, ora[5])
        c.px(ax0 + 4, 55, ora[3])
        c.px(ax0 + 1, 57, stl[4])

    # Visible 3/4 top plane of pedestal ring (y=44..52)
    c.ellipse(23.5, 48.5, 18.2, 4.8, stl[2])
    c.ellipse(23.5, 48.3, 17.2, 4.2, stl[4])
    c.ellipse(23.0, 48.0, 15.5, 3.6, stl[5])  # top-left lit deck ring
    c.ellipse(23.5, 48.5, 13.0, 2.9, gls[2])  # recessed cyan plasma moat
    c.ellipse(23.5, 48.5, 12.2, 2.4, gls[5])
    # Radial deck panel seams on pedestal top
    for sx in (9, 38):
        c.hline(sx, sx + 2 if sx < 24 else sx - 2, 48, kur[2])

    # --- Left & right vertical structural stabilizer pylons (y=13..50) ---
    # Left pylon (sunlit outer edge, x=6..11)
    c.rect(6, 13, 11, 50, kur[0])
    c.vline(7, 14, 49, stl[5])
    c.vline(8, 14, 49, stl[3])
    c.vline(9, 14, 49, kur[2])
    # Orange high-pressure plasma feeder pipe tucked along left strut
    c.vline(10, 15, 48, ora[4])
    c.vline(11, 15, 48, ora[2])

    # Right pylon (shaded outer edge, x=36..41)
    c.rect(36, 13, 41, 50, kur[0])
    c.vline(36, 15, 48, ora[3])
    c.vline(37, 15, 48, ora[1])
    c.vline(38, 14, 49, stl[3])
    c.vline(39, 14, 49, kur[3])
    c.vline(40, 14, 49, kur[1])

    # --- Central glowing sapphire-cyan plasma warp column (x=13..34, y=13..49) ---
    for y in range(13, 50):
        # Cylindrical glass containment shading
        c.px(13, y, gls[0])
        c.px(14, y, gls[2])
        c.px(15, y, gls[3])
        c.px(16, y, gls[4])
        c.px(17, y, tea[3])
        c.px(18, y, tea[4])
        c.px(19, y, gls[5])
        c.px(20, y, tea[5])
        # Bright pulsing helical plasma core (x=21..26)
        wave = int(round(math.sin(y * 0.45) * 1.5))
        for x in range(21, 27):
            c.px(x, y, gls[6])
        c.px(23 + wave, y, whi[6])
        c.px(24 + wave, y, whi[6])
        c.px(22 - wave // 2, y, whi[5])
        # Right inner glow tapering to dark glass wall
        c.px(27, y, tea[5])
        c.px(28, y, gls[5])
        c.px(29, y, tea[3])
        c.px(30, y, gls[4])
        c.px(31, y, gls[3])
        c.px(32, y, gls[2])
        c.px(33, y, gls[1])
        c.px(34, y, gls[0])
        # Left glass specular reflection line
        if y % 5 != 0:
            c.px(16, y, gls[6])

    # Intense plasma pinch nodes between containment coils
    for ny in (17, 27, 37, 45):
        c.ellipse(23.5, ny, 4.8, 1.8, gls[6])
        c.ellipse(23.5, ny, 3.0, 1.1, whi[6])

    # --- Three 3/4 toroidal magnetic containment coils (yc = 21, 31, 41) ---
    for yc in (21, 31, 41):
        # Under-coil shadow on glass column
        for x in range(14, 34):
            bow = int(round(1.6 * math.sqrt(max(0.0, 1.0 - ((x - 23.5) / 14.0) ** 2))))
            c.px(x, yc + bow + 2, gls[1])

        # Draw 3/4 forward-curving toroid band spanning x=8..39
        for x in range(8, 40):
            nx = (x - 23.5) / 15.5
            bow = int(round(2.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            yt = yc - 2 + bow
            # 1) Dark top rear edge
            c.px(x, yt - 1, kur[0])
            # 2) Visible 3/4 sunlit top bevel of coil ring
            top_col = stl[6] if x < 21 else (stl[4] if x < 31 else stl[3])
            c.px(x, yt, top_col)
            # 3) Main armored ring face
            mid_col = kur[4] if x < 22 else (kur[3] if x < 32 else kur[2])
            c.px(x, yt + 1, mid_col)
            c.px(x, yt + 2, kur[1])
            c.px(x, yt + 3, kur[0])

            # Glowing cyan emitter slots spaced around the front of the coil
            if x in (14, 15, 19, 20, 23, 24, 27, 28, 32, 33):
                c.px(x, yt + 1, gls[6] if x in (19, 23, 24, 28) else tea[4])
                if x in (23, 24):
                    c.px(x, yt + 1, whi[6])

        # Heavy copper-orange magnetic field couplers clamping pylons at coil ends
        for lx0, lx1, lit in ((5, 10, True), (37, 42, False)):
            c.rect(lx0, yc - 2, lx1, yc + 2, kur[0])
            c.rect(lx0 + 1, yc - 1, lx1 - 1, yc + 1, ora[4] if lit else ora[2])
            c.hline(lx0 + 1, lx1 - 1, yc - 1, ora[5] if lit else ora[3])
            c.px(lx0 + 2, yc, gls[5])

    # --- Upper 3/4 reactor crown dome & injector manifold (y=1..15) ---
    # Front collar under top cap (y=10..15, x=9..38)
    c.oct_rect(8, 9, 39, 15, 3, kur[0])
    c.rect(9, 10, 38, 14, kur[2])
    c.rect(10, 10, 23, 13, kur[4])
    for ix in (12, 17, 23, 29, 34):
        c.vline(ix, 11, 14, stl[4] if ix < 26 else kur[1])
        c.px(ix, 12, ora[4] if ix in (12, 34) else gls[5])

    # True 3/4 elliptical top manifold plane (y=2..12 -> crisp 11px top surface!)
    c.ellipse(23.5, 7.0, 17.2, 5.3, kur[0])
    c.ellipse(23.5, 7.0, 16.2, 4.6, stl[3])
    c.ellipse(22.8, 6.7, 14.8, 4.0, stl[5])  # sunlit brushed titanium top plane
    c.ellipse(21.5, 6.0, 10.5, 2.8, stl[6])  # top-left highlight zone
    # Inner slate-blue containment bezel on top deck
    c.ellipse(23.5, 7.0, 11.2, 3.2, til[2])
    c.ellipse(23.5, 7.0, 10.2, 2.7, til[4])
    # Radial busbar spokes across top deck
    c.hline(8, 14, 7, kur[2])
    c.hline(33, 39, 7, kur[1])
    c.vline(23, 3, 5, kur[2])
    c.vline(24, 9, 11, stl[6])  # front lip glint
    # Central glowing cyan plasma apex emitter on top plane
    c.ellipse(23.5, 7.0, 6.8, 1.9, gls[3])
    c.ellipse(23.5, 7.0, 5.2, 1.4, gls[6])
    c.ellipse(23.2, 6.9, 2.8, 0.9, whi[6])
    # Corner top warning beacons
    c.px(10, 6, ora[5])
    c.px(37, 7, ora[4])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w01-eng-gen (3x2 = 48x32, Class A)
# Heavy dark-steel generator housing with copper heat-fins, gauges, and glowing blue core.
# ---------------------------------------------------------------------------
def make_eng_gen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    blu = R["blue"]
    gls = R["glass"]
    whi = R["white"]
    ora = R["orange"]
    cha = R["cha"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.shadow_under(5, 45, 28, 30, asp[0])
    c.shadow_under(7, 44, 30, 31, asp[1])

    # Shock-mounted steel skid feet (non-rectangular open under-clearance!)
    for fx0, fx1 in ((4, 12), (19, 28), (35, 43)):
        c.rect(fx0, 26, fx1, 29, kur[0])
        c.rect(fx0 + 1, 26, fx1 - 1, 28, kur[3])
        c.hline(fx0 + 1, fx1 - 1, 27, ora[4])  # hazard stripe on skid mount
        c.px(fx0 + 2, 27, kur[1])
        c.px(fx1 - 2, 27, kur[1])

    # --- Left/Center Main Fusion Turbine Housing (x=3..32, y=3..26) ---
    c.oct_rect(3, 3, 32, 26, 3, kur[0])

    # Visible 3/4 arched top plane (y=4..12 -> 9px top deck = 34% of body height!)
    c.oct_rect(4, 4, 31, 12, 2, kur[3])
    c.rect(5, 5, 30, 11, stl[4])
    c.hline(6, 29, 4, stl[5])     # top-left sunlit rear bevel
    c.hline(6, 25, 5, stl[6])     # specular ridge on curved cowling
    c.hline(5, 30, 12, stl[5])    # crisp front eave highlight
    c.hline(4, 31, 13, kur[1])    # overhang seam

    # Bolted turbine top inspection hatch (x=18..29, y=6..10)
    c.rect(18, 6, 29, 10, til[3])
    c.hline(19, 28, 6, til[5])
    for bx, by in ((19, 7), (28, 7), (19, 9), (28, 9)):
        c.px(bx, by, stl[6])
    # Top lifting lug
    c.rect(22, 2, 25, 4, kur[0])
    c.hline(23, 24, 3, stl[5])

    # Front elevation of main turbine housing (y=14..25)
    c.rect(4, 14, 31, 25, kur[2])
    c.vline(4, 14, 24, kur[4])  # sunlit left chamfer

    # Copper heat-sink cooling fin array wrapping from 3/4 top (y=5..12) down front (y=13..24)!
    c.rect(6, 5, 16, 24, kur[0])
    for fx in (7, 9, 11, 13, 15):
        # Top plane edge of each copper fin (bright sunlit copper/gold!)
        c.vline(fx, 5, 11, ora[4])
        c.px(fx, 6, ora[5])
        c.px(fx, 12, ora[5])  # front corner turn glint
        # Front vertical fin blade
        c.vline(fx, 13, 23, ora[3])
        c.vline(fx, 14, 17, cha[6])
        c.px(fx, 23, ora[1])
    # Horizontal steel clamp strap across front of copper fins
    c.hline(6, 16, 18, stl[3])
    c.hline(6, 16, 19, kur[1])

    # Central protruding octagonal glowing blue fusion core viewport (cx=24, cy=19)
    c.oct_rect(18, 13, 30, 25, 3, kur[0])
    # Bolted bronze/copper containment bezel
    c.oct_rect(19, 14, 29, 24, 2, ora[2])
    c.hline(21, 27, 14, ora[4])
    c.vline(19, 16, 22, ora[4])
    for bx, by in ((20, 15), (28, 15), (20, 23), (28, 23)):
        c.px(bx, by, cha[7])
    # Glowing sapphire-blue & cyan fusion core chamber
    c.oct_rect(20, 15, 28, 23, 2, blu[1])
    c.oct_rect(21, 16, 27, 22, 1, blu[3])
    c.rect(22, 17, 26, 21, blu[4])
    c.rect(23, 18, 25, 20, gls[6])
    c.px(24, 19, whi[6])  # white-hot fusion center
    c.px(22, 17, whi[5])  # glass reflection
    # Protective cross-bar over core glass
    c.hline(20, 28, 19, kur[2])
    c.px(24, 19, whi[6])

    # --- Right Stepped Control & Manifold Unit (x=32..45, y=6..26) ---
    c.oct_rect(32, 6, 45, 26, 2, kur[0])
    # Visible 3/4 top plane (y=7..13)
    c.rect(33, 7, 44, 12, til[3])
    c.hline(34, 43, 7, til[5])
    c.hline(33, 44, 12, stl[5])
    c.hline(33, 44, 13, kur[1])
    # Brass pressure relief valve & exhaust stub on top-right
    c.rect(36, 4, 39, 7, kur[0])
    c.rect(37, 5, 38, 7, ora[4])
    c.px(37, 4, ora[5])
    c.rect(41, 8, 43, 10, kur[1])

    # Front diagnostic gauges & breaker bay (y=14..25)
    c.rect(33, 14, 44, 25, kur[2])
    c.rect(34, 15, 43, 20, kur[0])  # recessed gauge panel
    # Twin circular analog gauges
    c.rect(35, 16, 37, 18, whi[5])
    c.px(36, 17, blu[3])
    c.px(35, 16, whi[6])
    c.rect(39, 16, 41, 18, whi[5])
    c.px(40, 17, ora[3])
    c.px(39, 16, whi[6])
    # Status LEDs & red emergency cutoff switch
    c.px(35, 22, grn[4])
    c.px(37, 22, grn[5])
    c.px(39, 22, ora[4])
    c.rect(41, 21, 43, 23, red[2])
    c.px(42, 22, red[4])
    # Heavy armored power conduit stub protruding from right side
    c.rect(45, 17, 46, 22, kur[0])
    c.vline(45, 18, 21, stl[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w01-eng-pipe (3x2 = 48x32, Class A)
# Horizontal industrial manifold of slate and orange pressurized pipes with red shutoff wheels.
# ---------------------------------------------------------------------------
def make_eng_pipe() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    ora = R["orange"]
    red = R["red"]
    mapl = R["maple"]
    gls = R["glass"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath rack legs and pipe run (open clearance between legs!)
    c.shadow_under(3, 46, 28, 30, asp[0])
    for lx in (5, 21, 37):
        c.shadow_under(lx, lx + 6, 30, 31, asp[1])

    # Three A-frame steel stanchion legs & bolted deck footplates (x=5..10, 21..26, 37..42)
    for lx in (5, 21, 37):
        # Bolted 3/4 deck footplate (y=25..29)
        c.rect(lx, 25, lx + 5, 29, kur[0])
        c.rect(lx + 1, 25, lx + 4, 27, stl[4])
        c.hline(lx + 1, lx + 4, 28, kur[2])
        c.px(lx + 1, 26, stl[6])
        c.px(lx + 4, 26, stl[2])
        # Vertical steel support column (y=4..25)
        c.rect(lx + 1, 4, lx + 4, 25, kur[1])
        c.vline(lx + 2, 4, 25, stl[3])

    # --- Pipe 1 (Upper-rear): Thick slate-blue pressurized coolant trunk (x=1..46, y=3..9) ---
    # Visible 3/4 cylindrical top surface (y=4..6) + shaded underside (y=7..8)
    c.hline(2, 45, 3, til[0])
    c.hline(2, 45, 4, til[5])
    c.hline(2, 45, 5, til[6])  # bright top-left specular highlight
    c.hline(2, 45, 6, til[4])
    c.hline(2, 45, 7, til[3])
    c.hline(2, 45, 8, til[1])
    c.hline(2, 45, 9, kur[0])
    # Glowing cyan inline coolant sight-glass section (x=12..18, y=4..8)
    c.rect(12, 4, 18, 8, gls[2])
    c.hline(13, 17, 5, gls[6])
    c.hline(13, 17, 6, gls[5])
    c.px(15, 5, whi[6])
    c.vline(12, 3, 9, stl[4])
    c.vline(18, 3, 9, stl[3])

    # --- Pipe 2 (Upper-front): Insulated hazard-orange pressurized thermal pipe (x=1..46, y=9..15) ---
    c.hline(2, 45, 9, ora[0])
    c.hline(2, 45, 10, ora[4])
    c.hline(2, 45, 11, ora[5])  # bright cylindrical top highlight
    c.hline(2, 45, 12, ora[3])
    c.hline(2, 45, 13, ora[2])
    c.hline(2, 45, 14, ora[1])
    c.hline(2, 45, 15, ora[0])
    # Dark steel corrugated expansion bellows joint (x=28..32, y=9..15)
    for bx in range(28, 33):
        col_t = stl[5] if bx % 2 == 0 else kur[2]
        col_b = stl[3] if bx % 2 == 0 else kur[1]
        c.vline(bx, 10, 12, col_t)
        c.vline(bx, 13, 14, col_b)

    # --- Pipe 3 (Lower front): Heavy brushed-steel return manifold (x=2..45, y=19..24) ---
    c.hline(2, 45, 19, kur[0])
    c.hline(2, 45, 20, stl[5])
    c.hline(2, 45, 21, stl[4])
    c.hline(2, 45, 22, stl[3])
    c.hline(2, 45, 23, stl[1])
    c.hline(2, 45, 24, kur[0])

    # Protruding bolted end coupling flanges on left (x=1..3) and right (x=44..46)
    for fx0, fx1 in ((1, 3), (44, 46)):
        for fy0, fy1 in ((2, 9), (9, 15), (18, 25)):
            c.rect(fx0, fy0, fx1, fy1, kur[0])
            c.vline(fx0 + 1, fy0 + 1, fy1 - 1, stl[5])
            c.px(fx0 + 1, fy0 + 1, stl[6])
            c.vline(fx1 if fx0 == 1 else fx0, fy0 + 1, fy1 - 1, kur[2])

    # Vertical cross-over manifold T-risers connecting upper & lower pipes (x=14..16, x=33..35)
    for rx in (14, 33):
        c.rect(rx - 1, 14, rx + 2, 20, kur[0])
        c.vline(rx, 14, 20, stl[5])
        c.vline(rx + 1, 14, 20, stl[3])

    # Heavy steel saddle clamps over the 3 support stanchions (wrapping 3/4 top to front)
    for cx0 in (6, 22, 38):
        c.rect(cx0, 3, cx0 + 3, 15, kur[0])
        c.vline(cx0 + 1, 3, 15, stl[5])
        c.vline(cx0 + 2, 3, 15, stl[3])
        c.px(cx0 + 1, 4, stl[6])
        c.px(cx0 + 1, 10, stl[6])
        c.rect(cx0, 19, cx0 + 3, 24, kur[0])
        c.vline(cx0 + 1, 19, 24, stl[5])
        c.vline(cx0 + 2, 19, 24, stl[2])

    # Circular pressure manometer dial on center stanchion (x=22..26, y=13..17)
    c.rect(22, 13, 26, 17, kur[0])
    c.rect(23, 14, 25, 16, whi[6])
    c.px(24, 15, red[3])

    # TWO crimson-red spoked circular shutoff valve handwheels!
    for wx, wy in ((15, 16), (34, 19)):
        # Outer dark crimson outline (9x9 circle/octagon)
        c.ellipse(wx, wy, 4.3, 4.3, mapl[0])
        c.ellipse(wx, wy, 3.5, 3.5, red[3])
        # Sunlit top-left arc of red wheel rim
        for dx, dy in ((-2, -3), (-1, -3), (0, -3), (-3, -2), (-3, -1), (-2, -2)):
            c.px(wx + dx, wy + dy, red[4])
        c.px(wx - 2, wy - 2, red[5])
        # 4 dark quadrant cutouts between wheel spokes
        for qx, qy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            c.px(wx + qx, wy + qy, kur[1])
        # Central brass valve stem nut
        c.px(wx, wy, ora[5])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w01-eng-panel (2x3 = 32x48, Class A, hang=True)
# Wall-mounted heavy grey electrical breaker cabinet with glowing green-amber load bars.
# ---------------------------------------------------------------------------
def make_eng_panel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    grn = R["green"]
    ora = R["orange"]
    red = R["red"]
    whi = R["white"]

    # Clean wall-mount shadow (right & bottom 1-2px cast onto bulkhead, no floor stand)
    c.rect(28, 9, 29, 42, ink[0])
    c.rect(6, 42, 29, 43, ink[0])

    # Upper wall mounting bracket & twin vertical armored power conduits (y=1..6)
    c.rect(6, 3, 25, 5, kur[1])
    c.hline(7, 24, 3, stl[4])
    for cx in (9, 19):
        c.rect(cx, 1, cx + 3, 6, kur[0])
        c.vline(cx + 1, 1, 6, stl[5])
        c.vline(cx + 2, 1, 6, stl[3])
        c.hline(cx, cx + 3, 5, ora[3])  # brass gland collar

    # Side bolted wall-mounting lugs (non-rectangular silhouette!)
    for ly in (14, 33):
        c.rect(2, ly, 4, ly + 3, kur[0])
        c.px(3, ly + 1, stl[5])
        c.rect(27, ly, 29, ly + 3, kur[0])
        c.px(28, ly + 1, stl[3])

    # Lower armored cable loops feeding back into wall port (y=41..46)
    for lx in (8, 19):
        c.rect(lx, 41, lx + 4, 45, kur[0])
        c.vline(lx + 1, 41, 44, kur[4])
        c.vline(lx + 2, 41, 44, kur[2])
        c.hline(lx + 1, lx + 3, 41, ora[3])

    # --- Main Heavy Grey Wall Cabinet Body (x=4..27, y=6..41) ---
    c.oct_rect(4, 6, 27, 41, 2, kur[0])

    # Visible 3/4 protruding cabinet top plane (y=7..14 -> 8px deep top hood!)
    c.oct_rect(5, 7, 26, 14, 1, ibu[4])
    c.rect(6, 8, 25, 13, stl[5])
    c.hline(6, 25, 7, stl[6])   # rear top-left bevel highlight
    c.hline(5, 26, 14, whi[4])  # crisp front top overhang lip
    c.hline(5, 26, 15, kur[1])  # shadow line below top lip
    # Recessed top cooling louver slots
    for vx in (12, 15, 18, 21):
        c.hline(vx, vx + 1, 10, kur[2])
        c.hline(vx, vx + 1, 11, stl[6])
    # Glowing amber status beacon mounted on top-left corner of hood (x=7..9, y=5..9)
    c.rect(6, 5, 10, 9, kur[0])
    c.rect(7, 6, 9, 8, ora[4])
    c.px(7, 6, ora[5])
    c.px(8, 9, stl[3])

    # Front cabinet elevation (y=16..40)
    c.rect(5, 16, 26, 40, ibu[3])
    c.vline(5, 16, 39, stl[5])   # sunlit left cabinet bezel
    c.vline(26, 16, 39, ibu[1])  # shaded right cabinet bezel
    c.hline(5, 26, 40, ibu[1])

    # Center vertical door split seam
    c.vline(16, 16, 39, kur[0])
    c.vline(17, 16, 39, stl[4])

    # --- Left Door: Telemetry & Glowing Green-Amber Load Bars (x=6..15, y=17..39) ---
    # Upper cyan digital load frequency window
    c.rect(7, 17, 14, 21, ink[0])
    c.hline(8, 13, 18, gls[5])
    c.px(9, 19, gls[6])
    c.px(11, 19, gls[6])
    c.px(12, 18, whi[6])

    # Main load-bar meter window (x=7..13, y=23..37)
    c.rect(7, 23, 13, 37, ink[0])
    # 6 horizontal segmented glowing load bars (amber peak at top, emerald green below)
    bar_specs = [
        (24, 11, ora[5], ora[3]),  # 85% amber peak
        (26, 12, ora[4], ora[3]),  # 100% amber
        (28, 12, grn[5], grn[3]),  # green
        (30, 11, grn[5], grn[3]),  # green
        (32, 12, grn[4], grn[2]),  # green
        (34, 12, grn[4], grn[2]),  # green
    ]
    for by, bx1, c_hi, c_lo in bar_specs:
        c.hline(8, bx1, by, c_hi)
        if bx1 < 12:
            c.hline(bx1 + 1, 12, by, kur[1])
        c.px(8, by, whi[5] if by == 24 else c_hi)
        c.px(bx1, by, c_lo)

    # Chrome T-latch on left door
    c.vline(14, 27, 31, stl[5])
    c.px(14, 27, whi[6])

    # --- Right Bay: Master Breaker & Toggle Switch Bank (x=18..25, y=17..39) ---
    # Red master breaker throw switch at top
    c.rect(18, 17, 24, 21, kur[0])
    c.rect(19, 18, 23, 20, red[3])
    c.hline(19, 22, 18, red[4])
    c.px(21, 19, whi[5])

    # 4 heavy industrial breaker toggles with status LEDs (y=23..31)
    for ty, led in ((23, grn[5]), (25, grn[4]), (27, ora[4]), (29, grn[4])):
        c.rect(18, ty, 22, ty + 1, kur[1])
        c.hline(19, 21, ty, stl[5])
        c.px(24, ty, led)

    # Crisp yellow-orange high-voltage warning plaque (x=19..24, y=33..38)
    c.rect(19, 33, 24, 38, kur[0])
    c.rect(20, 34, 23, 37, ora[4])
    c.px(20, 34, ora[5])
    c.px(21, 35, kur[0])  # lightning bolt zig-zag
    c.px(22, 36, kur[0])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w01-eng-bench (3x2 = 48x32, Class A)
# Sturdy steel mechanic workbench cluttered with plasma torch, wrenches, and spare circuit boards.
# ---------------------------------------------------------------------------
def make_eng_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    ora = R["orange"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 46, 29, 30, asp[0])
    c.shadow_under(5, 20, 30, 31, asp[1])
    c.shadow_under(40, 45, 30, 31, asp[1])

    # --- Under-bench Asymmetric Industrial Frame (y=17..30) ---
    # Right rear steel leg & lower storage shelf (x=20..42, y=17..28)
    c.rect(36, 17, 38, 27, kur[1])  # rear right leg in shadow
    # Lower steel shelf between drawer unit & right leg (y=23..26)
    c.rect(19, 23, 42, 26, kur[0])
    c.hline(20, 41, 24, stl[3])
    c.hline(20, 41, 25, kur[2])
    # Orange spare-parts bin & coiled cyan coolant hose on lower shelf
    c.rect(22, 19, 29, 24, ora[0])
    c.rect(23, 20, 28, 23, ora[3])
    c.hline(23, 28, 20, ora[4])
    c.ellipse(34.0, 22.5, 2.8, 1.8, gls[2])
    c.ellipse(34.0, 22.5, 1.8, 1.0, gls[5])

    # Front-right sturdy steel leg (x=41..44, y=17..30)
    c.rect(41, 17, 44, 30, kur[0])
    c.vline(42, 18, 29, stl[4])
    c.vline(43, 18, 29, kur[2])
    c.hline(41, 44, 29, ora[3])  # rubber foot pad

    # Left 3-drawer heavy mechanic tool cabinet (x=4..19, y=17..30)
    c.rect(4, 17, 19, 29, kur[0])
    c.rect(5, 18, 18, 28, kur[2])
    c.vline(5, 18, 28, stl[3])
    for dy in (18, 22, 25):
        c.hline(6, 17, dy, ora[3])      # orange mechanic drawer trim
        c.hline(6, 17, dy + 1, kur[3])
        c.hline(10, 13, dy + 1, stl[5]) # chrome drawer pull
        if dy < 25:
            c.hline(6, 17, dy + 3, kur[0])
    # Left front & rear feet
    c.rect(4, 28, 7, 30, kur[0])
    c.hline(5, 6, 29, ora[3])
    c.rect(16, 28, 19, 30, kur[0])
    c.hline(17, 18, 29, ora[2])

    # --- Low Perforated Steel Rear Backsplash Lip (x=3..44, y=2..5) ---
    c.rect(3, 2, 44, 5, kur[0])
    c.hline(4, 43, 3, stl[5])
    c.hline(4, 43, 4, ibu[3])
    for px_x in range(8, 41, 6):
        c.px(px_x, 4, kur[1])

    # --- Wide 3/4 Brushed-Steel Workbench Tabletop (x=2..45, y=5..17 -> 12px top plane = 38%!) ---
    c.oct_rect(2, 5, 45, 17, 1, kur[0])
    c.rect(3, 6, 44, 14, ibu[4])
    c.hline(3, 44, 6, stl[5])      # rear bevel highlight
    c.vline(3, 6, 14, stl[6])      # left sunlit bevel
    # Subtle brushed-steel sheen & welding scuff marks on tabletop
    c.hline(6, 20, 8, stl[5])
    c.hline(25, 40, 12, ibu[3])
    c.px(18, 13, kur[2])
    c.px(19, 12, kur[3])
    # Thick steel front apron lip of tabletop (y=15..16)
    c.hline(3, 44, 15, stl[6])     # crisp front edge highlight
    c.hline(3, 44, 16, kur[3])     # front apron thickness
    # Corner rivets
    for rx in (4, 23, 43):
        c.px(rx, 16, stl[5])

    # --- Clutter 1 (Left, x=5..20): Plasma Welder Power Unit & Glowing Plasma Torch ---
    c.rect(5, 4, 13, 11, kur[0])
    c.rect(6, 5, 12, 7, til[5])    # 3/4 top of welder box
    c.rect(6, 8, 12, 10, til[3])   # front of welder box
    c.px(8, 9, gls[6])             # cyan power dial
    c.px(10, 9, ora[4])            # amber heat LED
    # Curved orange insulated torch lead on table (x=12..16, y=10..13)
    c.px(12, 11, ora[3])
    c.px(13, 12, ora[4])
    c.px(14, 12, ora[4])
    # Angled plasma welding torch with glowing cyan-white plasma emitter tip (x=15..20, y=8..12)
    c.line(15, 12, 18, 9, kur[1])
    c.line(15, 11, 17, 9, stl[5])
    c.px(19, 8, gls[6])
    c.px(20, 8, whi[6])            # hot plasma tip!
    c.px(19, 9, tea[4])

    # --- Clutter 2 (Center, x=21..33): ESD Mat & Spare Green Circuit Boards ---
    c.rect(21, 7, 33, 14, kur[1])  # dark anti-static mat
    c.hline(21, 33, 7, kur[2])
    # Primary green PCB with IC microchips & gold edge pins (x=22..31, y=8..13)
    c.rect(22, 8, 30, 12, fol[2])
    c.rect(23, 8, 29, 11, grn[3])
    c.px(23, 8, grn[4])
    # Microchips & cyan capacitor on PCB
    c.rect(24, 9, 25, 10, kur[0])
    c.rect(27, 9, 28, 10, kur[0])
    c.px(26, 11, gls[6])
    # Gold PCI-style edge connector pins along bottom of PCB
    for gx in range(23, 30, 2):
        c.px(gx, 12, ora[5])
        c.px(gx + 1, 12, ora[3])
    # Second smaller overlapping daughterboard at top-right of mat
    c.rect(29, 6, 33, 9, tea[2])
    c.rect(30, 7, 32, 8, tea[4])
    c.px(31, 7, ora[4])

    # --- Clutter 3 (Right, x=34..44): Chrome Spanner Wrenches & Clamped Bench Vise ---
    # Two angled chrome wrenches lying on steel surface
    c.line(35, 7, 39, 11, stl[6])
    c.px(34, 7, whi[6])            # open wrench jaw 1
    c.px(35, 8, kur[2])
    c.line(34, 11, 38, 8, stl[5])
    c.px(38, 7, whi[5])            # open wrench jaw 2
    # Heavy blue-slate bench vise clamped to front-right edge (x=39..44, y=10..17)
    c.rect(39, 10, 44, 15, kur[0])
    c.rect(40, 11, 43, 12, til[5]) # 3/4 vise jaws top
    c.hline(40, 43, 13, kur[1])    # jaw gap
    c.rect(40, 14, 43, 15, til[3]) # front movable jaw
    c.vline(41, 15, 17, stl[5])    # protruding vise T-screw handle
    c.hline(40, 42, 17, stl[6])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w01-eng-cell (2x2 = 32x32, Class A)
# Steel battery dock holding four removable glowing cyan cylindrical power cells.
# ---------------------------------------------------------------------------
def make_eng_cell() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    ora = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 30, 28, 30, asp[0])
    c.shadow_under(6, 29, 30, 31, asp[1])

    # --- Heavy Chamfered 2x2 Charging Dock Cradle (x=2..29, y=8..29) ---
    c.oct_rect(2, 8, 29, 29, 3, kur[0])
    # Visible 3/4 top deck of battery dock (y=9..18 -> 10px top deck = 36%!)
    c.oct_rect(3, 9, 28, 18, 2, ibu[3])
    c.rect(5, 10, 26, 17, stl[4])
    c.hline(5, 26, 9, stl[5])
    c.hline(4, 27, 18, stl[5])  # front top lip

    # Hazard yellow-orange corner shock bumpers on dock
    for bx0, bx1, by in ((3, 5, 10), (26, 28, 10), (3, 6, 26), (25, 28, 26)):
        c.rect(bx0, by, bx1, by + 2, ora[3])
        c.px(bx0, by, ora[5])
        c.px(bx0 + 1, by + 1, kur[1])

    # Front lower dock housing with twin open vertical charging bays (y=19..28)
    c.rect(3, 19, 28, 28, kur[2])
    c.vline(3, 19, 25, stl[4])
    c.vline(15, 19, 26, stl[4])  # center divider pillar
    c.vline(16, 19, 26, kur[1])

    def draw_power_cell(cx: int, y_top: int, y_bot: int) -> None:
        """Render one removable cylindrical glowing cyan plasma power cell in 3/4."""
        # Socket shadow ring around base
        c.hline(cx - 4, cx + 4, y_bot + 1, kur[0])
        # Cell outer dark-glass / titanium outline (width 9px: cx-4..cx+4)
        c.oct_rect(cx - 4, y_top + 1, cx + 4, y_bot, 1, kur[0])
        # Glowing cyan cylindrical plasma jacket (y_top+4 .. y_bot-1)
        for y in range(y_top + 4, y_bot):
            c.px(cx - 3, y, gls[3])
            c.px(cx - 2, y, gls[5])
            c.px(cx - 1, y, tea[5])
            c.px(cx, y, whi[6])      # white-hot vertical core filament
            c.px(cx + 1, y, gls[6])
            c.px(cx + 2, y, tea[3])
            c.px(cx + 3, y, gls[2])
        # Mid-cylinder steel containment band
        ym = (y_top + 4 + y_bot) // 2
        c.hline(cx - 3, cx + 3, ym, kur[2])
        c.px(cx - 2, ym, stl[5])
        c.px(cx, ym, gls[6])
        # Bottom metallic contact shoe
        c.hline(cx - 3, cx + 3, y_bot - 1, stl[3])
        c.px(cx - 2, y_bot - 1, stl[5])
        # 3/4 elliptical top metallic cap (y_top+1 .. y_top+4)
        c.rect(cx - 3, y_top + 1, cx + 3, y_top + 3, stl[4])
        c.hline(cx - 2, cx + 2, y_top + 1, stl[6])
        c.hline(cx - 3, cx + 3, y_top + 4, kur[1])
        # Glowing cyan charge terminal pip in center of cap + top pull-handle arch
        c.px(cx, y_top + 2, gls[6])
        c.px(cx - 1, y_top + 2, tea[5])
        c.hline(cx - 2, cx + 2, y_top, kur[0])
        c.hline(cx - 1, cx + 1, y_top, stl[6])

    # Back row of 2 removable plasma cells (seated in upper 3/4 sockets)
    draw_power_cell(10, 2, 13)
    draw_power_cell(21, 2, 13)

    # Front row of 2 removable plasma cells (seated in front open cradle bays!)
    draw_power_cell(10, 8, 24)
    draw_power_cell(21, 8, 24)

    # Front bottom dock status apron (y=25..28): 4 individual cell charge LEDs + power bus
    c.rect(6, 26, 25, 28, kur[1])
    c.hline(7, 9, 27, grn[5])   # cell 1 full
    c.hline(11, 13, 27, grn[4]) # cell 2 full
    c.hline(18, 20, 27, grn[5]) # cell 3 full
    c.hline(22, 24, 27, ora[4]) # cell 4 charging amber
    c.rect(14, 26, 17, 29, kur[0])
    c.hline(15, 16, 27, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w01-eng-vent (2x2 = 32x32, Class A)
# Recessed heavy metallic ventilation shaft housing angled steel exhaust fan blades.
# ---------------------------------------------------------------------------
def make_eng_vent() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    tea = R["teal"]
    ora = R["orange"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 30, 28, 30, asp[0])
    c.shadow_under(6, 29, 30, 31, asp[1])

    # Side duct flange ears (non-rectangular silhouette!)
    c.rect(1, 13, 2, 23, kur[0])
    c.vline(1, 14, 22, stl[4])
    c.rect(29, 13, 30, 23, kur[0])
    c.vline(29, 14, 22, kur[2])

    # --- Heavy Chamfered Octagonal Duct Housing (x=2..29, y=2..29) ---
    c.oct_rect(2, 2, 29, 29, 3, kur[0])

    # Visible 3/4 top duct cowling (y=3..11 -> 9px top surface = 32%!)
    c.oct_rect(3, 3, 28, 11, 2, ibu[4])
    c.rect(5, 4, 26, 10, stl[5])
    c.hline(5, 26, 3, stl[6])   # top-left sunlit rear edge
    c.hline(4, 27, 11, whi[4])  # crisp front top bezel lip
    c.hline(3, 28, 12, kur[1])  # overhang seam
    # Ribbed duct stiffening seams & bolted top service hatch
    c.vline(8, 4, 10, ibu[3])
    c.vline(9, 4, 10, stl[6])
    c.vline(22, 4, 10, ibu[2])
    c.vline(23, 4, 10, stl[5])
    c.rect(11, 5, 20, 9, til[3])
    c.hline(12, 19, 6, kur[1])  # top pressure-relief louver slit 1
    c.hline(12, 19, 8, kur[1])  # top pressure-relief louver slit 2
    # Glowing teal airflow indicator LED on top-left
    c.rect(5, 5, 6, 6, tea[5])

    # --- Front Octagonal Faceplate & Recessed Circular Fan Tunnel (y=13..28) ---
    c.oct_rect(3, 13, 28, 28, 2, ibu[3])
    c.vline(3, 14, 26, stl[5])
    c.vline(28, 14, 26, kur[2])
    # Corner mounting bolts on front faceplate
    for bx, by in ((5, 14), (26, 14), (5, 25), (26, 25)):
        c.px(bx, by, stl[6])
        c.px(bx, by + 1, kur[1])

    # Hazard yellow-and-slate safety stripe kickplate at base (y=27..28)
    for x in range(5, 27):
        col = ora[4] if ((x + 1) // 2) % 2 == 0 else kur[1]
        c.px(x, 27, col)
        c.px(x, 28, ora[3] if col == ora[4] else kur[0])

    # Deep recessed circular turbine intake shaft (cx=15.5, cy=20.0, r=7.2)
    cx, cy = 15.5, 20.0
    c.ellipse(cx, cy, 7.6, 6.8, kur[1])
    # Inner cylindrical shroud: dark shadow at top-left, sunlit metallic inner rim at bottom-right
    for y in range(13, 27):
        for x in range(8, 24):
            dx = (x - cx) / 7.2
            dy = (y - cy) / 6.4
            d2 = dx * dx + dy * dy
            if 0.72 <= d2 <= 1.0:
                if dx + dy > 0.2:
                    c.px(x, y, stl[5])  # sunlit bottom-right inner duct wall
                else:
                    c.px(x, y, kur[0])  # shadowed top-left overhang
            elif d2 < 0.72:
                c.px(x, y, ink[0])      # deep dark exhaust shaft void

    # 6 sharply angled brushed-steel turbine exhaust fan blades
    for deg in (15, 75, 135, 195, 255, 315):
        rad = math.radians(deg)
        rad_trail = math.radians(deg + 24)
        for step in (2.2, 3.2, 4.2, 5.2):
            lx = int(round(cx + math.cos(rad) * step))
            ly = int(round(cy + math.sin(rad) * step * 0.88))
            tx = int(round(cx + math.cos(rad_trail) * (step - 0.3)))
            ty = int(round(cy + math.sin(rad_trail) * (step - 0.3) * 0.88))
            c.px(tx, ty, ibu[2])  # shaded blade pitch
            c.px(lx, ly, stl[6] if ly <= cy else stl[4])  # sunlit leading blade edge

    # Subtle thin protective cross-wire guard & central metallic spinner nose cone
    c.hline(9, 22, 20, kur[3])
    c.vline(16, 14, 26, kur[3])
    c.ellipse(cx, cy, 2.3, 2.1, kur[0])
    c.ellipse(cx, cy, 1.6, 1.5, stl[5])
    c.px(15, 19, whi[6])  # nose cone highlight
    c.px(16, 20, ora[4])  # amber spinner ring accent

    return c


# ---------------------------------------------------------------------------
# 8. sf-w01-eng-crane (2x3 = 32x48, Class A)
# Yellow-and-steel gantry winch frame suspending a heavy turbine component.
# ---------------------------------------------------------------------------
def make_eng_crane() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    ora = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadows under left/right skids AND directly beneath suspended turbine!
    c.shadow_under(2, 10, 44, 46, asp[0])
    c.shadow_under(22, 30, 44, 46, asp[0])
    c.shadow_ellipse(16.0, 43.5, 5.5, 2.0, asp[0])
    c.shadow_ellipse(16.0, 43.5, 3.5, 1.2, asp[1])

    # --- Left & Right Splayed 3/4 Gantry Skid Feet & Uprights (y=11..45) ---
    for side in ("L", "R"):
        sx0, sx1 = (1, 9) if side == "L" else (22, 30)
        ux0, ux1 = (3, 6) if side == "L" else (25, 28)
        # 3/4 splayed floor outrigger skid (y=40..44)
        c.oct_rect(sx0, 40, sx1, 44, 1, kur[0])
        c.rect(sx0 + 1, 41, sx1 - 1, 42, stl[4])
        c.hline(sx0 + 1, sx1 - 1, 43, kur[2])
        # Hazard yellow-orange end bumpers on skid
        c.px(sx0 + 1, 42, ora[4])
        c.px(sx1 - 1, 42, ora[4])
        # Vertical steel gantry column (y=10..41)
        c.rect(ux0, 10, ux1, 41, kur[0])
        c.vline(ux0 + 1, 11, 40, stl[5] if side == "L" else stl[4])
        c.vline(ux0 + 2, 11, 40, kur[3] if side == "L" else kur[2])
        # Yellow-orange diagonal knee gussets at top (y=11..15) & bottom (y=36..40)
        gx = ux1 + 1 if side == "L" else ux0 - 1
        c.vline(gx, 11, 14, ora[4])
        c.px(gx + (1 if side == "L" else -1), 11, ora[5])
        c.vline(gx, 37, 40, ora[3])

    # --- Overhead 3/4 Hazard-Yellow Gantry I-Beam (x=1..30, y=4..11) ---
    c.rect(1, 4, 30, 11, kur[0])
    # Visible 3/4 top flange of gantry I-beam (y=5..7)
    for x in range(2, 30):
        stripe = ((x + 1) // 3) % 2 == 0
        c.px(x, 5, ora[5] if stripe else kur[2])
        c.px(x, 6, ora[4] if stripe else kur[1])
        c.px(x, 7, cha[7] if stripe else stl[4])  # crisp front flange lip
    # Front I-beam web & lower rail (y=8..10)
    c.hline(2, 29, 8, ora[2])
    c.hline(2, 29, 9, ora[3])
    c.hline(2, 29, 10, stl[3])

    # --- Motorized Winch Trolley Perched on Center of Beam (x=10..21, y=1..13) ---
    c.oct_rect(10, 1, 21, 13, 2, kur[0])
    # Visible 3/4 top housing of winch motor (y=2..6)
    c.rect(11, 2, 20, 6, til[4])
    c.hline(12, 19, 2, stl[6])
    c.hline(11, 20, 6, stl[5])
    # Front coiled steel cable drum & side gear drive (y=7..12)
    c.rect(11, 7, 20, 12, kur[2])
    for wx in range(13, 19):
        c.vline(wx, 8, 11, stl[5] if wx % 2 == 0 else kur[3])
    c.px(11, 9, ora[4])  # winch power indicator

    # Hanging operator push-button pendant cord along left column (x=8, y=12..25)
    c.vline(8, 12, 21, kur[1])
    c.rect(7, 21, 9, 25, kur[0])
    c.vline(8, 22, 24, ora[4])
    c.px(8, 22, ora[5])

    # --- Twin Hoist Cables, Hook Block & Suspended Fusion Turbine Rotor (y=13..38) ---
    c.vline(14, 13, 18, stl[4])
    c.vline(17, 13, 18, stl[3])
    # Yellow pulley hook block (x=13..18, y=18..21)
    c.rect(13, 18, 18, 21, kur[0])
    c.rect(14, 19, 17, 20, ora[4])
    c.px(14, 19, ora[5])
    c.vline(15, 21, 23, stl[6])  # steel crane hook
    c.px(16, 22, stl[4])

    # Suspended heavy cylindrical turbine rotor core (x=10..21, y=23..38)
    c.oct_rect(10, 23, 21, 38, 2, kur[0])
    # Visible 3/4 elliptical top face of suspended turbine (y=24..27)
    c.ellipse(15.5, 25.5, 5.0, 2.0, stl[4])
    c.ellipse(15.2, 25.3, 3.8, 1.4, stl[6])
    c.px(15, 25, kur[1])  # central rotor bore
    c.px(16, 25, kur[1])
    # Cylindrical turbine body (y=28..37): copper induction band + glowing cyan stator slots!
    for y in range(28, 38):
        c.px(11, y, stl[4])
        c.px(12, y, stl[5])
        c.px(13, y, kur[3])
        c.px(14, y, kur[4])
        c.px(15, y, kur[3])
        c.px(16, y, kur[2])
        c.px(17, y, kur[2])
        c.px(18, y, kur[1])
        c.px(19, y, kur[1])
        c.px(20, y, kur[0])
    # Copper coil collar (y=29..30)
    c.hline(11, 19, 29, ora[4])
    c.hline(11, 19, 30, ora[2])
    c.px(12, 29, ora[5])
    # Glowing cyan plasma rotor vents (y=32..34)
    for vx in (12, 15, 18):
        c.vline(vx, 32, 34, gls[6] if vx == 15 else tea[4])
    c.px(15, 33, whi[6])
    # Lower steel flange lip (y=36)
    c.hline(11, 19, 36, stl[4])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w01-eng-drum (2x2 = 32x32, Class A)
# Cluster of ribbed steel and orange hazard-striped industrial space-fuel drums.
# ---------------------------------------------------------------------------
def make_eng_drum() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    ora = R["orange"]
    gls = R["glass"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Clustered curved ground contact shadow
    c.shadow_ellipse(10.5, 23.5, 7.5, 3.0, asp[0])
    c.shadow_ellipse(23.0, 25.0, 7.5, 3.0, asp[0])
    c.shadow_ellipse(16.5, 28.5, 8.0, 3.0, asp[0])
    c.shadow_ellipse(17.5, 29.5, 6.5, 2.0, asp[1])

    def draw_drum(
        x0: int,
        x1: int,
        y_top: int,
        y_bot: int,
        body_cols: list[tuple[int, int, int, int]],
        rim_cols: list[tuple[int, int, int, int]],
        band_y0: int,
        band_y1: int,
        band_cols: list[tuple[int, int, int, int]],
        hazard_stripes: bool = False,
    ) -> None:
        w = x1 - x0 + 1
        cx = (x0 + x1) / 2.0
        rx = (w - 1) / 2.0

        # Cylindrical body with rounded bottom curve
        for y in range(y_top + 3, y_bot - 1):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    c.px(x, y, body_cols[0])
                else:
                    # Top-left directional cylindrical shading across barrel
                    t = (x - (x0 + 1)) / max(1, w - 3)
                    shade_idx = [3, 4, 5, 4, 4, 3, 2, 2, 1][min(8, int(t * 8.99))]
                    cols = band_cols if band_y0 <= y <= band_y1 else body_cols
                    if hazard_stripes and band_y0 <= y <= band_y1:
                        stripe = ((x + y) // 2) % 2 == 0
                        cols = ora if stripe else kur
                    c.px(x, y, cols[min(len(cols) - 1, shade_idx)])

        # Raised horizontal rolling ribs above & below center band
        for ry in (band_y0 - 1, band_y1 + 1):
            c.px(x0, ry, body_cols[0])
            c.px(x1, ry, body_cols[0])
            for x in range(x0 + 1, x1):
                t = (x - (x0 + 1)) / max(1, w - 3)
                hi = 5 if t < 0.45 else (4 if t < 0.75 else 2)
                c.px(x, ry, rim_cols[min(len(rim_cols) - 1, hi)])

        # Curved 3/4 bottom base ellipse
        c.ellipse(cx, y_bot - 2.0, rx, 2.0, body_cols[0])
        c.ellipse(cx, y_bot - 2.3, rx - 1.0, 1.5, body_cols[2])

        # Visible 3/4 elliptical top lid (5.5px tall top plane!)
        c.ellipse(cx, y_top + 2.5, rx, 2.6, rim_cols[0])
        c.ellipse(cx, y_top + 2.5, rx - 0.8, 2.0, rim_cols[5])
        c.ellipse(cx, y_top + 2.4, rx - 1.8, 1.4, body_cols[3])  # recessed drum head
        # Sunlit front inner lip of drum chimb
        c.hline(int(cx - rx + 2), int(cx + rx - 2), y_top + 4, rim_cols[5])

    # 1) Back-left slate-blue cryo-coolant drum (x=2..14, y=3..24)
    draw_drum(2, 14, 3, 24, til, stl, 12, 16, til, hazard_stripes=False)
    # Glowing cyan pressure seal on top + vertical cyan sight-gauge on front
    c.rect(6, 4, 7, 5, gls[6])
    c.px(10, 5, stl[6])
    c.rect(7, 11, 9, 18, kur[0])
    c.vline(8, 12, 17, gls[6])
    c.px(8, 13, whi[6])

    # 2) Back-right brushed dark-steel drum with diagonal orange-slate hazard band (x=17..29, y=4..26)
    draw_drum(17, 29, 4, 26, stl, stl, 13, 18, ora, hazard_stripes=True)
    # Brass pressure bung cap on top head
    c.rect(21, 5, 22, 6, ora[5])
    c.px(25, 6, kur[1])

    # 3) Front-center hazard-orange space-fuel canister drum overlapping both (x=9..22, y=9..29)
    draw_drum(9, 22, 9, 29, ora, stl, 18, 22, kur, hazard_stripes=False)
    # Red emergency vent cap & chrome clamp latch on front drum top
    c.rect(13, 10, 14, 11, red[4])
    c.px(18, 11, whi[6])
    # Crisp white-and-orange fuel hazard placard on dark center band
    c.rect(14, 19, 17, 21, whi[5])
    c.px(15, 20, ora[4])
    c.px(16, 20, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w01-eng-haz-dc (4x1 = 64x16, Class C, decal=True)
# Walkable industrial floor decal of crisp yellow-and-slate safety hazard stripes.
# ---------------------------------------------------------------------------
def make_eng_haz_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    kur = R["kuro"]
    stl = R["steel"]
    ora = R["orange"]
    cha = R["cha"]
    gls = R["glass"]

    # Flat walkable flush deck border rails (y=2..3 top trim, y=12..13 bottom trim; x=0..63 tileable!)
    c.hline(0, 63, 2, stl[4])
    c.hline(0, 63, 3, kur[3])
    c.hline(0, 63, 12, stl[3])
    c.hline(0, 63, 13, kur[2])

    # Recessed seating groove (y=4) & sunlit lower inner lip (y=11)
    c.hline(0, 63, 4, kur[0])
    c.hline(0, 63, 11, stl[4])

    # Crisp 45-degree yellow-and-slate safety hazard stripes across y=5..10 (period 8px -> seamless 64px wrap!)
    for y in range(5, 11):
        for x in range(64):
            phase = (x + y) % 8
            if phase < 4:
                # Golden-yellow safety stripe (ora[4..5] / cha[7], shaded edge at phase==3)
                if y == 5:
                    col = ora[5] if phase < 3 else ora[4]
                elif y == 10:
                    col = ora[3]
                else:
                    col = ora[4] if phase in (1, 2) else (ora[5] if phase == 0 else ora[3])
            else:
                # Dark gunmetal-slate stripe (kur[1..3])
                if y == 5:
                    col = kur[3] if phase == 4 else kur[2]
                else:
                    col = kur[1] if phase in (5, 6) else kur[2]
            c.px(x, y, col)

    # Modular 16px deck-plate joints, corner rivets & subtle recessed cyan guide pips
    for seg in range(4):
        sx = seg * 16
        # Vertical plate seam across border rails & subtle seam tick on hazard strip
        c.vline(sx, 2, 3, kur[1])
        c.vline(sx, 12, 13, kur[1])
        c.px(sx + 1, 2, stl[5])
        c.px(sx + 1, 12, stl[4])
        # Corner flush hex-bolts inside border rails
        c.px(sx + 2, 3, stl[5])
        c.px(sx + 13, 3, stl[5])
        c.px(sx + 2, 12, stl[5])
        c.px(sx + 13, 12, stl[5])
        # Tiny recessed cyan alignment guide LEDs centered on each 16px plate rail
        c.hline(sx + 7, sx + 8, 2, gls[5])
        c.hline(sx + 7, sx + 8, 13, gls[4])

    # Subtle realistic walkable deck tread wear specks
    for wx, wy, wc in [
        (6, 7, cha[7]), (11, 8, kur[3]), (19, 6, kur[2]), (27, 9, cha[6]),
        (35, 7, kur[3]), (44, 8, cha[7]), (52, 6, kur[2]), (59, 9, kur[3]),
    ]:
        c.px(wx, wy, wc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w01-eng-warp", 3, 4, "Class A", make_eng_warp),
    ("sf-w01-eng-gen", 3, 2, "Class A", make_eng_gen),
    ("sf-w01-eng-pipe", 3, 2, "Class A", make_eng_pipe),
    ("sf-w01-eng-panel", 2, 3, "Class A (hang)", make_eng_panel),
    ("sf-w01-eng-bench", 3, 2, "Class A", make_eng_bench),
    ("sf-w01-eng-cell", 2, 2, "Class A", make_eng_cell),
    ("sf-w01-eng-vent", 2, 2, "Class A", make_eng_vent),
    ("sf-w01-eng-crane", 2, 3, "Class A", make_eng_crane),
    ("sf-w01-eng-drum", 2, 2, "Class A", make_eng_drum),
    ("sf-w01-eng-haz-dc", 4, 1, "Class C (decal)", make_eng_haz_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF01 Bridge, Medbay & Lab - Batch sf01_b06 Engine Room, Warp Core, Generators & Pipes (4x QA + 1x | hunter-gate.json)",
        fill=(228, 235, 245, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 36, 48, 255), outline=(58, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 61, 79, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 50, 65, 255), outline=(88, 100, 124, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 241, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 166, 190, 255))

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
