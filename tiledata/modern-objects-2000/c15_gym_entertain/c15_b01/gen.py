#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 Batch c15_b01.

Category: c15_gym_entertain — Batch c15_b01 (헬스장 유산소·웨이트·프리웨이트 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
Perspective: Form-Class A/B/C physical-depth 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict binary-alpha, palette-locked integer pixel buffer."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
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

    def border_rect(
        self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: RGBA
    ) -> None:
        ix0 = int(cx - rx - 1)
        ix1 = int(cx + rx + 1)
        iy0 = int(cy - ry - 1)
        iy1 = int(cy + ry + 1)
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: RGBA | None = None) -> None:
        """Paint opaque contact shadow only on currently transparent pixels."""
        sc = c or R["asphalt"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = sc

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


def draw_bumper_disc_v(
    cv: Canvas,
    x0: int,
    x1: int,
    yc: int,
    ry: int,
    ramp: list[RGBA],
    hub_steel: bool = True,
) -> None:
    """Draw a vertical-mounted 3/4 elliptical Olympic weight disc seen nearly edge-on."""
    for y in range(yc - ry, yc + ry + 1):
        dy = y - yc
        if y == yc - ry or y == yc + ry:
            # Rounded top/bottom edge trim
            if x1 - x0 >= 2:
                cv.hline(x0 + 1, x1, y, ramp[0])
            else:
                cv.hline(x0, x1, y, ramp[0])
            continue
        # Left bevel / thickness rim, right bright disc cheek
        cv.set(x0, y, ramp[0])
        for x in range(x0 + 1, x1 + 1):
            if dy < -ry // 2:
                tone = ramp[min(len(ramp) - 1, 4)]
            elif dy <= 1:
                tone = ramp[min(len(ramp) - 1, 3)]
            elif dy <= ry // 2 + 1:
                tone = ramp[2]
            else:
                tone = ramp[1]
            cv.set(x, y, tone)
        # Specular highlight near upper front
        if -ry + 2 <= dy <= -1 and x1 > x0:
            cv.set(x1, y, ramp[min(len(ramp) - 1, 4)])
    if hub_steel:
        cv.set(x1, yc - 1, R["steel"][5])
        cv.set(x1, yc, R["steel"][6])
        cv.set(x1, yc + 1, R["steel"][3])


# ---------------------------------------------------------------------------
# 1. mo2k-c15-treadmill-pro (2x3 = 32x48, Form-Class B)
# ---------------------------------------------------------------------------
def gen_treadmill_pro() -> Path:
    cv = Canvas(32, 48)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    G = R["glass"]
    T = R["teal"]
    RD = R["red"]
    YL = R["yellow"]
    CW = R["coolwhite"]

    # Ground contact shadow (bottom-right offset)
    cv.rect(5, 44, 28, 46, A[1])
    cv.hline(6, 27, 46, A[0])

    # Running deck main chassis (orthographic parallel verticals x=4..27, y=24..44)
    cv.border_rect(4, 24, 27, 43, K[1], K[0])

    # Brushed-silver commercial side foot-rails (x=4..7 and x=24..27, y=25..42)
    for sx0, sx1 in ((4, 7), (24, 27)):
        cv.vline(sx0, 25, 42, S[1])
        cv.vline(sx0 + 1, 25, 42, S[5])
        cv.vline(sx0 + 2, 25, 42, S[4])
        cv.vline(sx1, 25, 42, S[2])
        # Non-slip grip tread ribs + yellow safety stripe
        for ry in range(27, 41, 3):
            cv.set(sx0 + 1, ry, K[2])
            cv.set(sx0 + 2, ry, K[2])
        cv.vline(sx0 + 2 if sx0 == 4 else sx0 + 1, 27, 40, YL[3])

    # Crisp dark running belt track (x=8..23, y=25..41)
    cv.rect(8, 25, 23, 41, A[1])
    cv.vline(8, 25, 41, K[0])
    cv.vline(23, 25, 41, K[0])
    # Subtle belt weave texture & crisp white center motion chevrons
    for by in range(26, 41, 2):
        cv.hline(9, 22, by, A[2])
    for cy in (29, 34, 39):
        cv.set(15, cy - 1, CW[3])
        cv.set(16, cy - 1, CW[3])
        cv.set(14, cy, CW[2])
        cv.set(17, cy, CW[2])
    # Top-left lit belt highlight band
    cv.vline(9, 26, 40, A[3])

    # Rear roller & 3/4 thick front step-up bumper skirt (y=42..44)
    cv.hline(5, 26, 42, S[4])
    cv.hline(8, 23, 42, K[3])
    cv.hline(4, 27, 43, K[1])
    cv.hline(5, 26, 44, K[0])
    # Rear roller end-caps with orange belt-tension bolts
    cv.rect(4, 42, 7, 44, S[2])
    cv.rect(24, 42, 27, 44, S[2])
    cv.set(6, 43, YL[4])
    cv.set(25, 43, YL[4])

    # Motor cover hood at north of deck (Class B thick lower body: 6px 3/4 top plane y=18..23 + front lip y=24..25)
    cv.border_rect(5, 18, 26, 25, K[2], K[0])
    cv.rect(6, 19, 25, 23, K[3])
    cv.hline(6, 25, 19, K[4])
    # Brushed silver center accent strip & side louvers on motor hood top
    cv.rect(12, 20, 19, 22, S[4])
    cv.hline(13, 18, 20, S[6])
    for lx in (7, 8, 9, 22, 23, 24):
        cv.set(lx, 20, K[1])
        cv.set(lx, 22, K[1])
    # Front bevel & eave shadow of motor hood onto belt
    cv.hline(6, 25, 24, S[3])
    cv.hline(6, 25, 25, K[0])

    # Twin heavy tubular steel upright masts (x=5..7 & x=24..26, y=10..23)
    for ux in (5, 24):
        cv.vline(ux, 10, 23, K[0])
        cv.vline(ux + 1, 10, 23, S[5])
        cv.vline(ux + 2, 10, 23, S[3])
    # Side ergonomic handrails projecting forward (y=15..29) with chrome heart-rate grip pads
    for hx in (4, 25):
        cv.vline(hx, 15, 27, K[1])
        cv.vline(hx + 1, 14, 28, K[3])
        cv.vline(hx + 2, 15, 27, K[0])
        # Heart-rate silver contact sensors
        cv.vline(hx + 1, 19, 22, S[6])

    # Heart-rate front crossbar beneath console (x=7..24, y=15..16)
    cv.hline(7, 24, 15, K[3])
    cv.hline(7, 24, 16, K[0])
    cv.hline(10, 13, 15, S[5])
    cv.hline(18, 21, 15, S[5])

    # Commercial Console Head (Class B slim panel: 2px top bezel y=3..4 + glowing workout display y=5..13)
    cv.border_rect(5, 3, 26, 14, K[2], K[0])
    # 2px slim top bevel (strictly Class B — no 5px CRT block!)
    cv.hline(6, 25, 3, S[4])
    cv.hline(6, 25, 4, K[4])

    # Glowing dark-glass LED touchscreen matrix (x=8..23, y=5..10)
    cv.border_rect(7, 5, 24, 11, G[0], K[1])
    cv.rect(8, 6, 23, 10, G[1])
    # Glowing cyan/green interval bar chart & digital speed/pace readouts
    heights = [1, 2, 3, 2, 4, 4, 3, 2, 3, 1]
    for idx, bh in enumerate(heights):
        bx = 9 + idx
        for yy in range(10 - bh + 1, 11):
            cv.set(bx, yy, T[5] if yy == 10 - bh + 1 else T[3])
    # Digital white metric readout top-right
    cv.hline(19, 22, 6, CW[5])
    cv.hline(20, 22, 8, YL[4])
    cv.set(9, 6, R["green"][4])
    cv.set(10, 6, R["green"][5])

    # Console lower deck: twin cup holders (left holds cyan sport bottle!) + red emergency STOP key
    # Left cup recess (x=6..9, y=12..13) with cyan bottle top
    cv.rect(6, 12, 9, 13, K[0])
    cv.rect(7, 11, 8, 13, T[4])
    cv.set(7, 11, T[5])
    # Right cup recess (x=22..25, y=12..13)
    cv.rect(22, 12, 25, 13, K[0])
    cv.set(23, 12, K[1])
    # Center tactile quick-speed buttons & red magnetic emergency STOP switch
    cv.hline(11, 20, 12, K[3])
    cv.rect(15, 12, 16, 13, RD[3])
    cv.set(15, 12, RD[4])
    cv.set(15, 14, RD[2])  # lanyard clip dot
    cv.set(12, 12, S[5])
    cv.set(19, 12, S[5])

    return cv.save("mo2k-c15-treadmill-pro")


# ---------------------------------------------------------------------------
# 2. mo2k-c15-spin-bike-gym (2x2 = 32x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_spin_bike_gym() -> Path:
    cv = Canvas(32, 32)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    RD = R["red"]
    T = R["teal"]
    YL = R["yellow"]
    G = R["glass"]

    # Ground contact shadow bridging rear & front 3/4 floor stabilizer T-bars
    cv.rect(4, 27, 29, 29, A[1])
    cv.hline(6, 28, 30, A[0])

    # 3/4 Depth-Offset Stabilizer Bars (far pads higher/darker at y=24..25, near pads lower/brighter at y=27..29)
    for bx in (5, 21):
        cv.rect(bx - 1, 24, bx + 1, 25, K[1])
        cv.set(bx, 24, K[2])
        cv.line(bx, 25, bx + 4, 28, S[3])
        cv.line(bx + 1, 25, bx + 5, 28, S[5])
        cv.line(bx - 1, 25, bx + 3, 28, K[0])
        cv.rect(bx + 3, 27, bx + 6, 29, K[1])
        cv.set(bx + 4, 27, K[3])
    # Front chrome transport caster rollers
    cv.rect(26, 26, 28, 28, S[4])
    cv.set(27, 27, K[0])

    # Horizontal lower steel spine + rear stay strut linking rear stabilizer cleanly to crank
    cv.hline(7, 23, 26, K[2])
    cv.hline(7, 23, 27, K[0])
    cv.line(7, 25, 12, 21, K[3])
    cv.line(8, 25, 13, 21, K[1])

    # Heavy weighted perimeter Steel Flywheel on right (x=19..28, y=15..25)
    cv.ellipse_fill(23.5, 20.0, 4.8, 5.2, K[0])
    cv.ellipse_fill(23.5, 20.0, 4.0, 4.3, S[3])
    cv.ellipse_fill(23.5, 20.0, 3.3, 3.5, S[5])
    cv.ellipse_fill(23.5, 20.0, 2.2, 2.3, S[2])
    cv.set(22, 17, S[6])
    cv.set(23, 16, S[6])
    cv.set(25, 17, S[6])
    cv.rect(23, 19, 24, 21, K[1])
    cv.set(23, 20, S[6])
    # Crimson upper flywheel fender shroud & magnetic brake caliper (x=20..25, y=14..16)
    cv.hline(20, 24, 14, RD[4])
    cv.hline(20, 25, 15, RD[2])
    cv.set(25, 16, RD[1])

    # Sleek Studio Crimson V-Frame (clean diagonal tubes without blocky horizontal slab)
    # Seat tube rising from crank (14,22) up-left to seat slider (9,12)
    for dy in range(11):
        px = 14 - (dy * 5) // 10
        py = 22 - dy
        cv.set(px - 1, py, K[0])
        cv.set(px, py, RD[4] if dy > 4 else RD[3])
        cv.set(px + 1, py, RD[2])

    # Heavy down tube rising from crank (14,22) up-right to head tube (21,11)
    for dy in range(12):
        px = 14 + (dy * 7) // 11
        py = 22 - dy
        cv.set(px - 1, py, RD[0])
        cv.set(px, py, RD[4])
        cv.set(px + 1, py, RD[3] if dy > 5 else RD[2])
        cv.set(px + 2, py, K[0])

    # Front fork blade descending from head tube (21,12) to flywheel axle (23,20)
    for dy in range(9):
        px = 21 + (dy * 2) // 8
        py = 12 + dy
        cv.set(px, py, K[3])
        cv.set(px + 1, py, K[1])

    # Crimson micro-turn resistance / emergency brake knob on upper down-tube neck (x=17..19, y=11..13)
    cv.vline(18, 12, 14, S[5])
    cv.rect(17, 11, 19, 12, RD[3])
    cv.set(17, 11, RD[5])

    # Cyan Sports Water Bottle seated cleanly in down-tube cage (x=15..17, y=15..18)
    cv.rect(15, 16, 16, 18, T[4])
    cv.set(15, 16, T[5])
    cv.set(16, 15, K[1])  # bottle nozzle

    # Matte-Black Belt Drive Shroud (x=11..20, y=19..24) with 2px 3/4 top bevel
    cv.ellipse_fill(14.5, 21.5, 3.6, 2.8, K[0])
    cv.ellipse_fill(14.5, 21.5, 2.8, 2.1, K[2])
    cv.hline(13, 19, 20, K[4])
    cv.hline(17, 21, 21, K[2])
    cv.hline(17, 21, 22, K[0])
    # Far pedal (up-left offset) & near crank arm + caged SPD pedal (down-right offset)
    cv.rect(11, 17, 12, 18, K[1])
    cv.set(14, 21, S[6])
    cv.line(14, 21, 16, 25, S[5])
    cv.rect(15, 25, 18, 26, K[2])
    cv.set(16, 25, YL[4])

    # Chrome telescoping Seatpost & Sport Saddle (x=4..12, y=8..12) — 3px 3/4 top plane!
    cv.vline(9, 11, 13, S[5])
    cv.vline(10, 11, 13, S[3])
    cv.hline(5, 11, 8, K[3])
    cv.hline(4, 12, 9, K[4])
    cv.hline(4, 12, 10, K[2])
    cv.hline(5, 11, 11, K[0])
    cv.hline(5, 7, 9, RD[3])
    cv.set(9, 9, K[1])

    # Chrome Handlebar Stem & Multi-Grip Bullhorn Aero Bars + Mini Cadence Console (x=19..27, y=4..11)
    cv.vline(21, 7, 11, S[5])
    cv.vline(22, 7, 11, S[3])
    # Far bullhorn loop (y=4..5)
    cv.hline(20, 25, 4, K[2])
    cv.set(25, 3, K[2])
    # Near bullhorn loop (y=7..8) connected smoothly to stem
    cv.hline(19, 26, 7, K[4])
    cv.hline(19, 26, 8, K[1])
    cv.vline(26, 5, 7, K[3])
    cv.set(26, 5, RD[4])
    # Center glowing cadence tablet/console (x=22..24, y=5..6)
    cv.rect(22, 5, 24, 6, G[1])
    cv.set(23, 5, T[5])
    cv.set(22, 6, T[4])

    return cv.save("mo2k-c15-spin-bike-gym")


# ---------------------------------------------------------------------------
# 3. mo2k-c15-rowing-machine (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_rowing_machine() -> Path:
    cv = Canvas(48, 32)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    BL = R["blue"]
    T = R["teal"]
    G = R["glass"]
    CW = R["coolwhite"]

    # Ground contact shadow under front V-leg, monorail projection, and rear pedestal
    cv.rect(5, 27, 17, 29, A[1])
    cv.rect(17, 28, 38, 29, A[1])
    cv.rect(38, 26, 45, 29, A[1])

    # Rear monorail support pedestal (x=39..44) firmly bolted to monorail with 3/4 depth offset feet
    cv.rect(39, 22, 42, 24, K[1])
    cv.border_rect(40, 20, 43, 25, K[2], K[0])
    cv.vline(41, 21, 24, K[3])
    cv.line(40, 24, 43, 27, K[2])
    cv.line(41, 24, 44, 27, K[3])
    cv.rect(41, 26, 45, 28, K[1])
    cv.hline(42, 44, 26, K[3])

    # Front caster support legs (x=6..16) with 3/4 depth offset
    cv.rect(8, 22, 10, 24, K[1])
    cv.line(10, 20, 9, 23, S[3])
    cv.line(12, 20, 14, 27, S[5])
    cv.line(13, 20, 15, 27, S[3])
    cv.line(11, 21, 7, 27, K[2])
    cv.rect(6, 26, 8, 28, K[1])
    cv.rect(13, 26, 16, 28, K[1])
    cv.set(14, 27, S[5])

    # Concept2 Circular Flywheel Fan Cage (x=3..16, y=8..22) with 3/4 drum rim depth!
    cv.ellipse_fill(9.0, 14.5, 5.8, 5.8, K[0])
    cv.ellipse_fill(9.0, 14.5, 5.0, 5.0, K[3])
    cv.ellipse_fill(10.2, 15.5, 5.6, 5.6, K[0])
    cv.ellipse_fill(10.2, 15.5, 4.8, 4.8, K[2])
    cv.ellipse_fill(10.2, 15.5, 3.8, 3.8, K[1])
    for dx, dy in ((-2, -2), (0, -3), (2, -2), (3, 0), (2, 2), (0, 3), (-2, 2), (-3, 0)):
        cv.set(10 + dx, 15 + dy, S[3])
    for yy in range(12, 18):
        cv.set(6, yy, BL[4])
    cv.set(7, 11, BL[5])
    cv.set(7, 19, BL[3])
    cv.rect(9, 14, 11, 16, S[4])
    cv.set(10, 15, CW[5])
    cv.line(11, 15, 14, 13, BL[4])

    # Articulated PM5 Performance Monitor Arm & Backlit Screen (x=14..21, y=2..13)
    cv.line(15, 13, 16, 8, K[2])
    cv.line(16, 13, 17, 8, K[1])
    cv.border_rect(14, 2, 21, 9, K[2], K[0])
    cv.hline(15, 20, 2, K[4])
    cv.rect(15, 3, 19, 7, G[5])
    cv.hline(15, 18, 4, G[2])
    cv.hline(15, 17, 6, T[3])
    cv.set(18, 6, BL[3])
    for by in (3, 5, 7):
        cv.set(20, by, S[5])

    # Enclosed chain neck connecting flywheel to foot stretcher (x=14..21, y=14..18)
    cv.rect(14, 14, 21, 18, K[2])
    cv.hline(14, 21, 14, K[4])
    cv.hline(15, 19, 16, BL[4])

    # Stainless-capped Aluminum Monorail Beam (x=21..44, y=17..21)
    cv.hline(21, 44, 17, S[6])
    cv.hline(21, 44, 18, S[4])
    cv.hline(21, 44, 19, K[2])
    cv.hline(21, 44, 20, K[1])
    cv.hline(21, 44, 21, K[0])
    cv.rect(43, 17, 44, 21, K[1])

    # Foot Stretchers (3/4 twin angled footplates + blue nylon straps at x=18..23, y=13..22)
    cv.rect(18, 13, 20, 17, K[1])
    cv.hline(18, 20, 15, BL[3])
    cv.border_rect(20, 14, 23, 21, K[2], K[0])
    cv.hline(21, 22, 15, K[3])
    cv.hline(20, 23, 17, BL[4])

    # Docked Ergonomic Rowing Handle seated cleanly in handle hook + taut nickel chain (x=15..20, y=11..15)
    cv.hline(15, 19, 13, S[5])   # taut chain entering fan shroud
    cv.vline(19, 11, 15, K[1])   # handle cradle & grip shadow
    cv.vline(20, 11, 15, BL[4])  # ergonomic blue/black rowing handle grip
    cv.set(20, 11, BL[5])
    cv.set(20, 13, K[2])

    # Contoured Sliding Seat Carriage (x=29..36, y=14..20) — 3px 3/4 top cushion!
    cv.rect(30, 18, 35, 20, K[1])
    cv.set(31, 19, S[4])
    cv.set(34, 19, S[4])
    cv.hline(30, 35, 14, K[3])
    cv.hline(29, 36, 15, K[4])
    cv.hline(29, 36, 16, K[2])
    cv.hline(30, 35, 17, K[0])
    cv.set(34, 15, K[2])

    return cv.save("mo2k-c15-rowing-machine")


# ---------------------------------------------------------------------------
# 4. mo2k-c15-bench-press-bar (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_bench_press_bar() -> Path:
    cv = Canvas(48, 32)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    RD = R["red"]
    BL = R["blue"]
    YL = R["yellow"]

    # Ground contact shadows under upright frame, spare plate horns, and forward bench T-foot
    cv.rect(12, 21, 36, 23, A[1])
    cv.rect(7, 22, 12, 24, A[1])
    cv.rect(36, 22, 41, 24, A[1])
    cv.rect(17, 29, 31, 31, A[1])

    # Rear frame horizontal floor stabilizer crossbar (x=13..34, y=19..21)
    cv.border_rect(13, 19, 34, 21, K[2], K[0])
    cv.hline(14, 33, 19, K[3])

    # Spare Olympic change-plate storage pegs on lower outer uprights (x=8..12 & x=35..39, y=17..22)
    cv.hline(8, 13, 19, S[4])
    cv.hline(34, 39, 19, S[4])
    draw_bumper_disc_v(cv, 10, 12, 19, 3, YL, hub_steel=False)
    draw_bumper_disc_v(cv, 35, 37, 19, 3, YL, hub_steel=False)

    # Heavy Square-Tube Black Steel Uprights (x=13..16 and x=31..34, y=3..22)
    for ux in (13, 31):
        cv.border_rect(ux, 3, ux + 3, 22, K[2], K[0])
        cv.rect(ux + 1, 3, ux + 2, 4, S[3])
        cv.vline(ux + 1, 5, 21, K[3])
        cv.rect(ux - 1, 21, ux + 4, 22, K[1])

    # Safety Spotter Arms projecting forward (x=13..16 & x=31..34, y=14..18) with yellow UHMW top pads
    for sx in (13, 31):
        cv.rect(sx, 14, sx + 3, 16, YL[3])
        cv.hline(sx, sx + 3, 14, YL[4])
        cv.rect(sx, 17, sx + 3, 18, K[1])

    # Gleaming 7ft Chrome Olympic Barbell spanning x=2..45 at y=8..10
    cv.hline(2, 45, 8, S[6])
    cv.hline(2, 45, 9, S[4])
    cv.hline(2, 45, 10, S[1])
    for kx in (18, 19, 20, 23, 24, 27, 28, 29):
        cv.set(kx, 9, S[3])
    for jx in (13, 31):
        cv.rect(jx, 10, jx + 3, 11, YL[3])
        cv.vline(jx, 7, 11, YL[4])

    # Loaded Competition Bumper Plates on Left & Right Sleeves!
    draw_bumper_disc_v(cv, 8, 10, 9, 6, RD)
    draw_bumper_disc_v(cv, 37, 39, 9, 6, RD)
    draw_bumper_disc_v(cv, 5, 7, 9, 5, BL)
    draw_bumper_disc_v(cv, 40, 42, 9, 5, BL)
    cv.rect(3, 8, 4, 10, K[2])
    cv.set(4, 8, RD[4])
    cv.rect(43, 8, 44, 10, K[2])
    cv.set(43, 8, RD[4])

    # Flat Weight-Lifting Bench Extending Forward in Strict Orthographic 3/4 (x=19..28, y=12..30)
    cv.rect(22, 25, 25, 29, K[2])
    cv.border_rect(17, 28, 30, 30, S[3], K[0])
    cv.hline(18, 29, 28, S[5])
    cv.rect(17, 28, 19, 30, K[1])
    cv.rect(28, 28, 30, 30, K[1])

    # Plush Padded Black Leatherette Flat Bench Cushion (x=19..28, y=12..27, strict parallel sides!)
    cv.border_rect(19, 12, 28, 27, K[2], K[0])
    cv.rect(20, 13, 27, 24, K[3])
    cv.vline(20, 13, 24, K[4])
    cv.hline(20, 27, 13, K[4])
    cv.hline(20, 27, 16, K[2])  # headrest cushion seam
    for sy in range(14, 25, 2):
        cv.set(20, sy, RD[2])
        cv.set(27, sy, RD[1])
    cv.hline(20, 27, 25, RD[3])
    cv.hline(20, 27, 26, K[1])

    return cv.save("mo2k-c15-bench-press-bar")


# ---------------------------------------------------------------------------
# 5. mo2k-c15-power-rack-squat (3x3 = 48x48, Form-Class C)
# ---------------------------------------------------------------------------
def gen_power_rack_squat() -> Path:
    cv = Canvas(48, 48)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    YL = R["yellow"]
    RD = R["red"]
    BL = R["blue"]

    # Ground contact shadows under rear base, side plate trees, and front uprights
    cv.rect(10, 35, 39, 37, A[1])
    cv.rect(4, 38, 12, 40, A[1])
    cv.rect(36, 38, 44, 40, A[1])
    cv.rect(9, 43, 39, 45, A[1])

    # Rear Horizontal Steel Floor Base Crossbeam (x=13..34, y=33..35)
    cv.border_rect(13, 33, 34, 35, K[2], K[0])
    cv.hline(14, 33, 33, K[3])

    # Rear Cage Vertical Posts visible along inner depth edge (x=12..14 & x=33..35? Keep outer x=10..13 & x=34..37!)
    # Draw rear post inner dark-steel flange at x=13..14 & x=33..34 (y=4..35) so 4-post cage depth reads unmistakably!
    for rx in (12, 33):
        cv.border_rect(rx, 4, rx + 2, 35, K[1], K[0])
        cv.vline(rx + 1, 5, 34, K[2])

    # Rear Top Crossbeam with commercial yellow/black logo header plate (x=10..37, y=3..5)
    cv.border_rect(10, 3, 37, 5, K[2], K[0])
    cv.hline(11, 36, 3, K[4])
    cv.rect(19, 3, 28, 5, YL[3])
    cv.hline(20, 27, 4, K[1])

    # Side Top Connecting Depth Beams (7px 3/4 roof beams y=3..9 bridging rear post to front upright!)
    for tx in (10, 34):
        cv.border_rect(tx, 3, tx + 3, 9, K[2], K[0])
        cv.rect(tx + 1, 4, tx + 2, 8, K[3])
        cv.vline(tx + 1, 4, 8, S[4])

    # Side Weight-Plate Storage Horns on Rear Posts (2 tiers: upper y=24, lower y=33)
    cv.hline(4, 10, 24, S[4])
    cv.hline(37, 43, 24, S[4])
    draw_bumper_disc_v(cv, 6, 8, 24, 4, BL, hub_steel=False)
    draw_bumper_disc_v(cv, 39, 41, 24, 4, BL, hub_steel=False)

    cv.hline(3, 10, 33, S[4])
    cv.hline(37, 44, 33, S[4])
    draw_bumper_disc_v(cv, 5, 8, 33, 5, RD)
    draw_bumper_disc_v(cv, 39, 42, 33, 5, RD)

    # Interior Pin-and-Pipe Safety Spotter Bars bridging rear post (y=26) forward to front upright (y=30)
    cv.rect(12, 26, 14, 30, S[4])
    cv.vline(14, 26, 30, K[0])
    cv.rect(33, 26, 35, 30, S[4])
    cv.vline(33, 26, 30, K[0])

    # Front-to-back floor side runner feet (x=10..13 & x=34..37, y=34..43)
    for fx in (10, 34):
        cv.border_rect(fx, 34, fx + 3, 43, K[2], K[0])
        cv.rect(fx + 1, 35, fx + 2, 42, K[3])

    # Front Safety-Yellow Commercial Uprights (x=10..13 & x=34..37, y=9..43, strictly vertical!)
    for ux in (10, 34):
        cv.border_rect(ux, 9, ux + 3, 43, YL[3], K[0])
        cv.vline(ux + 1, 10, 42, YL[4])
        for hy in range(13, 41, 2):
            cv.set(ux + 2, hy, K[0])
        # Heavy black bolted top gusset & flared rubber floor boot
        cv.rect(ux, 9, ux + 3, 12, K[2])
        cv.hline(ux + 1, ux + 2, 9, S[4])
        cv.set(ux + 1, 11, S[5])
        cv.border_rect(ux - 1, 42, ux + 4, 44, K[1], K[0])
        cv.hline(ux, ux + 3, 42, K[3])

    # Sleek Multi-Grip Arch Pull-Up / Chin-Up Bar on Front Crossbeam (x=13..34, y=7..11)
    cv.hline(13, 34, 9, K[3])
    cv.hline(13, 34, 10, K[0])
    # Raised arch monkey-grip chrome pull-up bar with angled neutral prongs
    cv.hline(17, 30, 7, S[5])
    cv.hline(17, 30, 8, K[1])
    cv.line(15, 9, 17, 7, S[4])
    cv.line(32, 9, 30, 7, S[4])
    # Twin compact knurled neutral-grip handles jutting forward at x=19 & x=28
    for gx in (19, 28):
        cv.vline(gx, 8, 11, S[5])
        cv.set(gx, 11, RD[3])

    # Racked Olympic Squat Barbell on Front Uprights (x=2..45, y=18..20)
    for ux in (10, 34):
        cv.rect(ux, 18, ux + 3, 21, K[1])
        cv.hline(ux, ux + 3, 20, K[3])
    cv.hline(2, 45, 18, S[6])
    cv.hline(2, 45, 19, S[4])
    cv.hline(2, 45, 20, S[1])
    for kx in (16, 17, 18, 23, 24, 29, 30, 31):
        cv.set(kx, 19, S[3])
    # Loaded Yellow 15kg + Dark Iron 20kg Olympic Plates on Barbell Sleeves (y=13..25)
    draw_bumper_disc_v(cv, 6, 8, 19, 6, K)
    draw_bumper_disc_v(cv, 39, 41, 19, 6, K)
    draw_bumper_disc_v(cv, 4, 5, 19, 5, YL, hub_steel=False)
    draw_bumper_disc_v(cv, 42, 43, 19, 5, YL, hub_steel=False)
    cv.rect(3, 18, 3, 20, RD[3])
    cv.rect(44, 18, 44, 20, RD[3])

    return cv.save("mo2k-c15-power-rack-squat")


# ---------------------------------------------------------------------------
# 6. mo2k-c15-dumbbell-rack-2t (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_hex_dumbbell(
    cv: Canvas, x: int, w: int, y_top: int, h_head: int, band_c: RGBA
) -> None:
    """Draw a 3/4 front-to-back commercial rubber hex dumbbell sitting on a rack saddle."""
    K = R["kuro"]
    S = R["steel"]
    # Rear rubber hex head (octagonal/hex chamfered top corners for w>=4)
    cv.rect(x, y_top, x + w - 1, y_top + h_head - 1, K[1])
    if w >= 4:
        cv.hline(x + 1, x + w - 2, y_top, K[3])
        cv.set(x, y_top, K[0])
        cv.set(x + w - 1, y_top, K[0])
    else:
        cv.hline(x, x + w - 1, y_top, K[3])
    # Gleaming chrome knurled handle visible in middle gap (2px tall)
    hx0 = x + (w - 2) // 2
    hy = y_top + h_head
    cv.vline(hx0, hy, hy + 1, S[6])
    cv.vline(hx0 + 1, hy, hy + 1, S[4])
    # Front rubber hex head (hy + 2 .. hy + 2 + h_head)
    fy = hy + 2
    cv.rect(x, fy, x + w - 1, fy + h_head, K[0])
    # Top hexagonal facet (lit) + chamfered left/right hex facets + colored kg dot
    if w >= 4:
        cv.hline(x + 1, x + w - 2, fy, K[4])
        cv.set(x, fy, K[2])
        cv.set(x + w - 1, fy, K[2])
    else:
        cv.hline(x, x + w - 1, fy, K[4])
    cv.hline(x, x + w - 1, fy + 1, K[3])
    cv.hline(x + 1, max(x + 1, x + w - 2), fy + 2, K[2])
    cv.set(x + 1, fy + 2, band_c)
    if w >= 4:
        cv.set(x + w - 2, fy + 2, S[5])


def gen_dumbbell_rack_2t() -> Path:
    cv = Canvas(48, 32)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    T = R["teal"]
    BL = R["blue"]
    YL = R["yellow"]
    OR = R["orange"]
    RD = R["red"]

    # Ground contact shadow beneath heavy end legs & under-rack floor shadow
    cv.rect(4, 28, 45, 30, A[1])
    cv.hline(5, 44, 27, A[2])

    # Heavy Dark-Steel Vertical End Stanchions (strictly parallel Class A x=3..5 & x=42..44, y=6..28)
    for sx in (3, 42):
        cv.border_rect(sx, 6, sx + 2, 28, K[2], K[0])
        cv.rect(sx + 1, 6, sx + 1, 11, S[4])
        cv.vline(sx + 1, 12, 27, K[3])
        cv.border_rect(sx - 1, 27, sx + 3, 29, K[1], K[0])
        cv.hline(sx, sx + 2, 27, S[3])

    # Center Vertical Support Leg (x=23..24, y=14..28)
    cv.rect(23, 14, 24, 28, K[1])
    cv.vline(23, 24, 27, K[2])

    # --- UPPER TIER TRAY (Class A: 7px deep 3/4 top cradle y=6..12 + 1px steel edge y=13 + 1px shadow y=14) ---
    cv.border_rect(6, 6, 41, 14, K[2], K[0])
    cv.rect(6, 7, 41, 12, S[1])
    cv.hline(6, 41, 6, S[3])
    cv.hline(6, 41, 13, S[5])
    cv.hline(6, 41, 14, K[0])

    # 7 Graduated Light-to-Mid Hex Dumbbells across Upper Tier (x=7..40, smoothly increasing size!)
    upper_specs = [
        (7, 3, T[4]), (11, 3, T[4]),
        (15, 4, BL[4]), (20, 4, BL[4]),
        (25, 4, YL[4]), (30, 5, YL[4]),
        (36, 5, OR[4]),
    ]
    for dx, dw, bc in upper_specs:
        draw_hex_dumbbell(cv, dx, dw, 5, 2, bc)

    # --- LOWER TIER TRAY (Class A: 7px deep 3/4 top cradle y=16..22 + 1px steel edge y=23 + 3px front fascia y=24..26) ---
    cv.border_rect(6, 16, 41, 26, K[2], K[0])
    cv.rect(6, 17, 41, 22, S[1])
    cv.hline(6, 41, 16, S[2])
    cv.hline(6, 41, 23, S[5])
    cv.hline(6, 41, 24, K[0])
    cv.hline(6, 41, 25, K[2])
    for lx in (9, 16, 23, 30, 37):
        cv.hline(lx, lx + 1, 25, S[5])

    # 6 Chunky Heavy Pro Hex Dumbbells across Lower Tier (graduated 4px -> 5px -> 6px wide hex heads!)
    lower_specs = [
        (7, 4, OR[4]), (12, 5, OR[4]),
        (18, 5, RD[3]), (24, 5, RD[3]),
        (30, 5, RD[4]), (36, 5, RD[4]),
    ]
    for dx, dw, bc in lower_specs:
        draw_hex_dumbbell(cv, dx, dw, 16, 3, bc)

    return cv.save("mo2k-c15-dumbbell-rack-2t")


# ---------------------------------------------------------------------------
# 7. mo2k-c15-cable-crossover (4x3 = 64x48, Form-Class C)
# ---------------------------------------------------------------------------
def draw_pulley_tower(cv: Canvas, x0: int, side: str) -> None:
    """Draw one 15px-wide commercial weight-stack pulley tower (x0..x0+14, y=5..44)."""
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    YL = R["yellow"]
    RD = R["red"]
    G = R["glass"]

    x1 = x0 + 14
    # Ground contact shadow
    cv.rect(x0, 43, x1 + 2, 45, A[1])

    # 3/4 Base Stabilizer Feet (rear stabilizer pad higher at y=39..41, front stabilizer pad at y=42..44)
    cv.border_rect(x0, 39, x1, 41, K[1], K[0])
    cv.border_rect(x0 - 1 if side == "left" else x0, 41, x1 if side == "left" else x1 + 1, 44, K[2], K[0])
    cv.hline(x0, x1, 42, S[3])

    # Vertical Tower Steel Columns (strictly vertical outer & inner posts!)
    cv.border_rect(x0, 5, x1, 42, K[1], K[0])
    # Open interior cavity showing chrome guide rods & weight stack (x0+3 .. x1-3, y=11..40)
    cv.rect(x0 + 3, 11, x1 - 3, 40, A[0])

    # Outer frame upright & inner perforated chrome/steel pulley upright
    outer_x = x0 + 1 if side == "left" else x1 - 2
    inner_x = x1 - 2 if side == "left" else x0 + 1
    cv.rect(outer_x, 10, outer_x + 1, 41, K[2])
    # Brushed chrome adjustable pulley column on inner side with laser index holes
    cv.rect(inner_x, 10, inner_x + 1, 41, S[4])
    for hy in range(13, 39, 3):
        cv.set(inner_x, hy, K[0])

    # Top Tower Shroud Cap (5px 3/4 top surface y=5..9 + 1px front bevel y=10)
    cv.border_rect(x0, 5, x1, 10, K[2], K[0])
    cv.rect(x0 + 1, 6, x1 - 1, 8, K[3])
    cv.hline(x0 + 1, x1 - 1, 6, K[4])
    cv.hline(x0 + 1, x1 - 1, 9, S[4])
    # Top pulley wheel & yellow safety badge
    px_badge = x0 + 3 if side == "left" else x1 - 5
    cv.rect(px_badge, 7, px_badge + 2, 8, YL[3])

    # Twin Gleaming Chrome Guide Rods inside cavity (y=11..21 visible above weight stack)
    r1 = x0 + 5
    r2 = x0 + 9
    cv.vline(r1, 11, 21, S[5])
    cv.vline(r2, 11, 21, S[5])
    # Black braided lift cable down center
    cv.vline(x0 + 7, 11, 21, K[3])

    # Segmented 10-Plate Black Steel Weight Stack (x0+4 .. x0+10, y=21..39)
    for py in range(21, 40, 2):
        cv.hline(x0 + 4, x0 + 10, py, K[3])
        cv.set(x0 + 4, py, S[4])  # white/silver kg sticker on plate edge
        cv.hline(x0 + 4, x0 + 10, py + 1, K[0])
    # Bright Yellow Magnetic Weight-Selector Pin inserted at mid-stack (y=29)
    cv.rect(x0 + 6, 29, x0 + 8, 29, YL[4])

    # Smoked translucent placard accent strip on outer frame edge (instruction chart decal)
    chart_x = x0 + 1 if side == "left" else x1 - 1
    cv.vline(chart_x, 15, 24, G[3])
    cv.set(chart_x, 16, S[6])
    cv.set(chart_x, 20, YL[4])

    # Adjustable Hi-Lo Yellow Pulley Wheel & Hanging Stirrup Cable Handle on inner edge!
    hx = x1 + 1 if side == "left" else x0 - 3
    # Carriage bracket & yellow pop-pin at y=16..19
    carr_x = x1 - 2 if side == "left" else x0
    cv.rect(carr_x, 16, carr_x + 2, 19, K[2])
    cv.set(carr_x + (0 if side == "left" else 2), 17, YL[4])
    # Yellow pulley sheave protruding inward
    pul_x = x1 + 1 if side == "left" else x0 - 2
    cv.rect(pul_x, 15, pul_x + 1, 18, YL[3])
    cv.set(pul_x, 16, YL[4])
    # Cable & D-ring stirrup handle hanging down (y=19..26)
    cab_x = x1 + 1 if side == "left" else x0 - 2
    cv.vline(cab_x, 19, 23, K[1])
    cv.border_rect(cab_x - 1, 23, cab_x + 1, 26, K[2], K[0])
    cv.hline(cab_x - 1, cab_x + 1, 26, RD[3])  # red rubber grip sleeve


def gen_cable_crossover() -> Path:
    cv = Canvas(64, 48)
    K = R["kuro"]
    S = R["steel"]
    YL = R["yellow"]
    RD = R["red"]

    # Twin Weight-Stack Pulley Towers on Left (x=3..17) and Right (x=46..60)
    draw_pulley_tower(cv, 3, "left")
    draw_pulley_tower(cv, 46, "right")

    # High Overhead Crossover Structural Bridge Beam (x=17..46, y=4..10)
    # 4px 3/4 Top Beam Surface (y=4..7) + 1px silver bevel (y=8) + 2px front fascia (y=9..10)
    cv.border_rect(17, 4, 46, 10, K[2], K[0])
    cv.rect(18, 5, 45, 7, K[3])
    cv.hline(18, 45, 5, K[4])
    cv.hline(18, 45, 8, S[4])
    # Center commercial brand nameplate on bridge fascia (x=27..36, y=7..9)
    cv.border_rect(27, 6, 36, 9, K[1], S[3])
    cv.hline(29, 34, 7, YL[4])
    cv.set(28, 8, RD[4])

    # Central Dual Multi-Angle Chin-Up / Pull-Up Handles (x=21..26 & x=37..42, y=9..14)
    # Mounting gussets
    cv.rect(23, 10, 24, 12, S[4])
    cv.rect(39, 10, 40, 12, S[4])
    # Wide angled pull-up bars + vertical neutral grips
    cv.hline(20, 26, 12, S[5])
    cv.hline(37, 43, 12, S[5])
    cv.line(20, 12, 19, 14, K[1])
    cv.line(43, 12, 44, 14, K[1])
    cv.set(19, 14, RD[3])  # red end-cap ring
    cv.set(44, 14, RD[3])
    # Inner parallel neutral-grip prongs
    cv.vline(25, 11, 14, K[1])
    cv.set(25, 14, RD[3])
    cv.vline(38, 11, 14, K[1])
    cv.set(38, 14, RD[3])

    # Hanging Braided Tricep Rope Attachment on Accessory Hook (x=21..22, y=11..19)
    cv.set(21, 11, S[5])
    for ry in range(12, 18):
        cv.set(21, ry, K[2] if ry % 2 == 0 else K[1])
        cv.set(22, ry, K[1] if ry % 2 == 0 else K[3])
    cv.rect(20, 18, 21, 19, K[0])  # rubber rope stopper knobs
    cv.rect(22, 18, 23, 19, K[0])

    return cv.save("mo2k-c15-cable-crossover")


# ---------------------------------------------------------------------------
# 8. mo2k-c15-leg-press-mach (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_leg_press_mach() -> Path:
    cv = Canvas(48, 32)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    YL = R["yellow"]
    RD = R["red"]

    # Ground contact shadow underneath 3/4 rectangular base frame
    cv.rect(5, 27, 45, 30, A[1])
    cv.hline(7, 44, 30, A[0])

    # 3/4 Rectangular Base Frame (Rear rail y=22..23, Crossbars, Front rail y=26..28)
    # Rear steel base rail
    cv.border_rect(6, 22, 42, 24, K[1], K[0])
    cv.hline(7, 41, 22, K[2])
    # Front-to-back 3/4 floor cross-members at left, center, right
    for cx in (7, 24, 39):
        cv.line(cx, 23, cx + 2, 27, K[2])
        cv.line(cx + 1, 23, cx + 3, 27, K[3])
    # Left diagonal A-frame support stanchions bracing the 45-degree rails (x=7..14, y=11..26)
    cv.line(9, 12, 7, 23, K[2])
    cv.line(10, 12, 8, 23, K[1])
    cv.line(12, 14, 10, 27, K[3])
    cv.line(13, 14, 11, 27, K[2])
    cv.line(14, 14, 12, 27, K[0])

    # Front steel base rail (x=6..44, y=26..28) with rubber leveling boots
    cv.border_rect(6, 26, 44, 28, K[2], K[0])
    cv.hline(7, 43, 26, S[4])
    for fx in (6, 24, 41):
        cv.rect(fx, 27, fx + 3, 29, K[1])

    # Twin Parallel 45-Degree Chrome Linear Guide Rods (far rod higher, near rod lower!)
    # Slope: from top-left (8, 7) down-right to (26, 22)
    for i in range(18):
        # Far chrome guide rod
        cv.set(9 + i, 6 + (i * 14) // 17, S[3])
        cv.set(9 + i, 7 + (i * 14) // 17, S[2])
        # Near gleaming chrome guide rod (+4px down in 3/4 depth)
        ny = 10 + (i * 15) // 17
        cv.set(10 + i, ny - 1, K[0])
        cv.set(10 + i, ny, S[6])
        cv.set(10 + i, ny + 1, S[4])
        cv.set(10 + i, ny + 2, K[0])

    # Far Weight Horn & Loaded Yellow 20kg Olympic Discs (behind carriage at x=6..13, y=2..10)
    cv.ellipse_fill(10.0, 6.5, 3.6, 4.2, YL[0])
    cv.ellipse_fill(10.0, 6.5, 2.8, 3.4, YL[3])
    cv.ellipse_fill(10.0, 6.5, 1.4, 1.8, YL[2])
    cv.set(9, 4, YL[4])
    cv.set(10, 6, S[5])

    # Sliding Weight Sled Carriage & Angled 45-Degree Diamond-Tread Footplate (x=12..23, y=8..21)
    # Sled frame spine
    for i in range(9):
        cv.rect(12 + i, 9 + i, 16 + i, 12 + i, K[2])
    # Wide 3/4 Diamond-Plate Footboard facing down-right toward athlete (x=16..23, y=10..20)
    for fy in range(10, 21):
        fx0 = 15 + (fy - 10) // 2
        fx1 = fx0 + 5
        cv.hline(fx0, fx1, fy, S[2])
        cv.set(fx0, fy, K[0])
        cv.set(fx1, fy, K[0])
        # Stippled diamond-plate checker glints
        for xx in range(fx0 + 1, fx1):
            if (xx + fy) % 2 == 0:
                cv.set(xx, fy, S[4])
            elif xx == fx0 + 1:
                cv.set(xx, fy, S[5])

    # Near Weight Horn Loaded with Twin Bright Yellow 25kg Olympic Discs (x=10..18, y=6..16)
    # Inner yellow plate
    cv.ellipse_fill(13.2, 11.0, 3.8, 4.8, YL[0])
    cv.ellipse_fill(13.2, 11.0, 3.0, 4.0, YL[3])
    # Outer stacked yellow plate (+2px forward-left along horn!)
    cv.ellipse_fill(11.8, 11.5, 3.8, 4.8, YL[0])
    cv.ellipse_fill(11.8, 11.5, 3.0, 4.0, YL[4])
    cv.ellipse_fill(11.8, 11.5, 2.1, 2.8, YL[3])
    # Specular rim highlight & chrome Olympic sleeve hub sticking through center
    cv.set(10, 8, YL[5])
    cv.set(11, 8, YL[5])
    cv.rect(11, 11, 12, 12, S[5])
    cv.set(10, 12, S[6])  # protruding chrome sleeve tip

    # Yellow Racking Safety Lockout Handles beside hip sled (x=24..27, y=18..23)
    cv.line(25, 23, 24, 18, K[1])
    cv.rect(23, 17, 25, 18, YL[4])

    # Reclined Padded Black Seat & Angled Backrest Cushion on Right (x=26..43, y=12..26)
    # Under-seat steel frame cradle
    cv.line(27, 25, 41, 18, K[1])
    cv.vline(39, 18, 26, K[2])
    cv.vline(40, 18, 26, K[1])

    # Padded Hip Seat Cushion (4px 3/4 top surface x=26..33, y=21..25)
    cv.border_rect(26, 21, 33, 25, K[2], K[0])
    cv.rect(27, 22, 32, 23, K[4])
    cv.hline(27, 32, 24, K[2])

    # Angled Reclined Backrest & Headrest Pad (x=33..43, y=12..23 — 5px wide 3/4 cushion face!)
    for i in range(11):
        by = 22 - i
        bx0 = 33 + (i * 5) // 10
        bx1 = bx0 + 5
        cv.set(bx0 - 1, by, K[0])
        # 3/4 plush cushion top face (lit) + side upholstery bolster
        cv.hline(bx0, bx1 - 2, by, K[4] if i >= 7 else K[3])
        cv.set(bx1 - 1, by, K[2])
        cv.set(bx1, by, K[1])
        cv.set(bx1 + 1, by, K[0])
        if i in (3, 7):
            cv.hline(bx0, bx1 - 2, by, K[2])  # tufted seam crease
    # Top edge of headrest cushion & yellow trim stitch
    cv.hline(38, 43, 11, K[0])
    cv.set(39, 12, YL[3])

    return cv.save("mo2k-c15-leg-press-mach")


# ---------------------------------------------------------------------------
# 9. mo2k-c15-kettlebell-box (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_kettlebell(
    cv: Canvas, cx: int, y_bottom: int, rx: int, ry: int, bell_ramp: list[RGBA]
) -> None:
    """Draw a competition/cast-iron kettlebell with arched handle and spherical 3/4 bell."""
    K = R["kuro"]
    CW = R["coolwhite"]
    yc = y_bottom - ry
    # Arched cast-iron handle above bell
    hy0 = yc - ry - 3
    cv.hline(cx - rx + 1, cx + rx - 1, hy0, K[3])
    cv.hline(cx - rx + 1, cx + rx - 1, hy0 + 1, K[1])
    cv.vline(cx - rx + 1, hy0 + 1, yc - ry + 1, K[2])
    cv.vline(cx - rx, hy0 + 1, yc - ry + 1, K[0])
    cv.vline(cx + rx - 1, hy0 + 1, yc - ry + 1, K[1])
    cv.vline(cx + rx, hy0 + 1, yc - ry + 1, K[0])

    # Spherical 3/4 bell body
    cv.ellipse_fill(cx, yc, rx + 0.3, ry + 0.2, bell_ramp[0])
    cv.ellipse_fill(cx, yc, rx - 0.5, ry - 0.6, bell_ramp[2])
    cv.ellipse_fill(cx - 0.6, yc - 0.7, max(1.2, rx - 1.3), max(1.2, ry - 1.3), bell_ramp[3])
    # Top-left specular highlight & flat base bottom
    cv.set(cx - 1, yc - ry + 2, bell_ramp[min(len(bell_ramp) - 1, 5)])
    cv.set(cx, yc - ry + 2, bell_ramp[min(len(bell_ramp) - 1, 4)])
    cv.hline(cx - rx + 1, cx + rx - 1, y_bottom, bell_ramp[0])
    # Crisp competition weight stripe dot
    cv.set(cx, yc + 1, CW[5])


def gen_kettlebell_box() -> Path:
    cv = Canvas(48, 32)
    K = R["kuro"]
    A = R["asphalt"]
    CD = R["cedar"]
    CR = R["cream"]
    WD = R["wood"]
    GR = R["green"]
    YL = R["yellow"]
    RD = R["red"]
    OR = R["orange"]

    # Ground contact shadows under wooden plyo box, kettlebells, and battle rope coil
    cv.rect(5, 28, 25, 30, A[1])
    cv.rect(25, 23, 46, 30, A[1])

    # --- CLASS A BIRCH PLYWOOD 3-HEIGHT PLYO JUMP BOX (x=4..23, y=5..28, strict vertical sides!) ---
    # Outer wood contour (wood[0] / cedar[0], zero #000000!)
    cv.border_rect(4, 5, 23, 28, CD[4], WD[0])

    # 8px Deep 3/4 Birch Top Plane (y=6..12)
    cv.rect(5, 6, 22, 12, CR[4])
    # Subtle horizontal wood grain streaks on top surface
    cv.hline(6, 14, 8, CR[3])
    cv.hline(11, 21, 10, CR[5])
    cv.hline(7, 18, 11, CR[3])
    # CNC finger-joint puzzle tabs along top left/right/back edges
    for tx in range(6, 22, 3):
        cv.set(tx, 6, CD[3])
    for ty in (7, 10):
        cv.set(5, ty, CD[3])
        cv.set(22, ty, CD[3])

    # 1px Bright Front Chamfer Bevel (y=13) + 1px subtle bevel transition (y=14)
    cv.hline(5, 22, 13, CR[6])
    cv.hline(5, 22, 14, CD[3])

    # Front Vertical Birch Plywood Face (y=15..27)
    cv.rect(5, 15, 22, 27, CR[3])
    cv.vline(5, 15, 27, CR[4])
    cv.vline(22, 15, 27, CD[4])
    # Finger-joint interlocking wood tabs along vertical edges & internal cross-brace screws
    for fy in range(16, 28, 3):
        cv.set(5, fy, CD[2])
        cv.set(22, fy, CD[2])
    for sy in (16, 22, 26):
        cv.set(19, sy, CD[2])
    # Sanded rounded handhold cutout slot (x=10..17, y=17..19) showing dark box interior
    cv.rect(10, 17, 17, 19, WD[1])
    cv.hline(11, 16, 18, WD[0])
    cv.hline(10, 17, 20, CR[5])  # bottom rim highlight of cutout

    # Burned laser stencil '24"' height mark at bottom-left of front face (x=7..13, y=22..26)
    # '2'
    cv.hline(7, 8, 22, WD[1])
    cv.set(8, 23, WD[1])
    cv.hline(7, 8, 24, WD[1])
    cv.set(7, 25, WD[1])
    cv.hline(7, 8, 26, WD[1])
    # '4'
    cv.set(10, 22, WD[1])
    cv.set(10, 23, WD[1])
    cv.hline(10, 11, 24, WD[1])
    cv.vline(11, 22, 26, WD[1])
    # '"' inch ticks
    cv.set(13, 22, WD[1])
    cv.set(13, 23, CD[2])

    # --- COLORFUL COMPETITION KETTLEBELL TRIO (x=25..37, y=11..29) ---
    # 1. Back-left 24kg Emerald Green Kettlebell
    draw_kettlebell(cv, 28, 23, 3, 3, GR)
    # 2. Back-right 16kg Bright Yellow Kettlebell
    draw_kettlebell(cv, 34, 24, 3, 3, YL)
    # 3. Foreground 32kg Crimson Red Kettlebell
    draw_kettlebell(cv, 30, 29, 3, 3, RD)

    # --- COILED HEAVY BLACK BATTLE ROPE WITH HEAT-SHRINK END GRIPS (x=36..45, y=18..29) ---
    # Outer & inner concentric 3/4 elliptical coils of thick braided black rope
    cv.ellipse_fill(40.5, 23.5, 4.6, 4.2, K[0])
    cv.ellipse_fill(40.5, 23.5, 3.8, 3.3, K[2])
    cv.ellipse_fill(40.5, 23.5, 2.5, 2.0, K[0])
    cv.ellipse_fill(40.5, 23.5, 1.7, 1.2, K[3])
    cv.set(40, 23, A[1])  # center hole of coil
    # Braided diagonal rope twist highlights around the coil
    for rx, ry in ((38, 20), (40, 20), (42, 20), (44, 22), (43, 25), (40, 26), (37, 25), (37, 22)):
        cv.set(rx, ry, K[4])
    # Twin heavy rope tails jutting forward-left with bright Red/Orange heat-shrink grips!
    cv.rect(35, 26, 38, 27, OR[4])
    cv.hline(35, 38, 27, RD[3])
    cv.rect(37, 28, 40, 29, RD[4])
    cv.hline(37, 40, 29, RD[2])

    return cv.save("mo2k-c15-kettlebell-box")


# ---------------------------------------------------------------------------
# 10. mo2k-c15-gym-water-towel (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_rolled_towel(cv: Canvas, x: int, y: int) -> None:
    """Draw one 4x4 3/4 rolled grey/white cotton gym towel (spiral front face + top roll)."""
    CW = R["coolwhite"]
    W = R["white"]
    # Cylindrical top extending back 2px
    cv.hline(x + 1, x + 3, y, W[5])
    cv.hline(x, x + 3, y + 1, CW[4])
    # Circular front spiral face (y+1 .. y+3)
    cv.rect(x, y + 1, x + 3, y + 3, CW[3])
    cv.set(x + 1, y + 1, W[6])
    cv.set(x + 2, y + 2, CW[1])  # spiral tuck shadow
    cv.set(x + 1, y + 2, W[5])
    cv.hline(x, x + 3, y + 3, CW[1])


def draw_shaker_bottle(cv: Canvas, x: int, y_top: int, body_ramp: list[RGBA]) -> None:
    """Draw a 3x7 gym protein shaker bottle with black screw lid & flip spout."""
    K = R["kuro"]
    CW = R["coolwhite"]
    # Flip-cap spout & wide black screw lid
    cv.set(x + 1, y_top, body_ramp[4])
    cv.hline(x, x + 2, y_top + 1, K[3])
    cv.hline(x, x + 2, y_top + 2, K[1])
    # Translucent vibrant shaker cup body with white measurement ticks
    for yy in range(y_top + 3, y_top + 7):
        cv.set(x, yy, body_ramp[4])
        cv.set(x + 1, yy, body_ramp[3])
        cv.set(x + 2, yy, body_ramp[1])
    cv.set(x + 1, y_top + 4, CW[5])
    cv.set(x + 1, y_top + 5, body_ramp[2])


def gen_gym_water_towel() -> Path:
    cv = Canvas(48, 32)
    K = R["kuro"]
    S = R["steel"]
    A = R["asphalt"]
    CW = R["coolwhite"]
    W = R["white"]
    WD = R["wood"]
    CD = R["cedar"]
    T = R["teal"]
    OR = R["orange"]
    RD = R["red"]
    GR = R["green"]
    BL = R["blue"]
    NV = R["navy"]

    # Ground contact shadow
    cv.rect(4, 28, 45, 30, A[1])
    cv.hline(5, 44, 30, A[0])

    # --- CLASS A MODERN FITNESS CLUB AMENITY COUNTER (x=3..44, y=7..28, strict vertical sides!) ---
    # 8px Deep 3/4 Quartz/Slate Countertop (y=7..14) + 1px front bullnose (y=15) + 1px eave shadow (y=16)
    cv.border_rect(3, 7, 44, 15, CW[4], S[1])
    cv.rect(4, 8, 43, 14, CW[4])
    cv.hline(4, 43, 8, W[5])     # back top highlight
    cv.hline(4, 43, 15, W[6])    # crisp 1px front quartz bullnose edge
    cv.hline(3, 44, 16, K[0])    # 1px under-counter eave shadow

    # Front Millwork Cabinet Body (x=3..44, y=17..28)
    cv.border_rect(3, 17, 44, 28, K[2], K[0])
    # Brushed steel toe-kick plinth along bottom (y=27..28)
    cv.hline(4, 43, 27, S[2])
    cv.hline(4, 43, 28, K[0])

    # Left Cabinet Bay (x=5..18, y=18..26): Open Recessed Cubby stocked with Folded Towels & Workout Kits!
    cv.border_rect(5, 18, 18, 26, K[0], K[1])
    # Left stack: folded grey/white bath towels
    for ty, tc in ((20, W[5]), (21, CW[3]), (22, W[5]), (23, CW[2]), (24, W[4]), (25, CW[2])):
        cv.hline(6, 11, ty, tc)
    # Right stack: folded navy/blue club workout shirts & shorts
    for ty, tc in ((21, NV[5]), (22, NV[3]), (23, BL[4]), (24, NV[2]), (25, BL[3])):
        cv.hline(13, 17, ty, tc)

    # Center Cabinet Bay (x=20..29, y=18..26): Matte Charcoal Panel with Glowing Cyan Club Badge & Towel Chute
    cv.border_rect(20, 18, 29, 26, K[2], K[1])
    # Used-towel return mail-slot opening + glowing cyan fitness icon
    cv.rect(22, 19, 27, 20, K[0])
    cv.hline(22, 27, 21, S[4])
    cv.rect(23, 23, 26, 24, T[4])
    cv.set(24, 23, T[5])

    # Right Cabinet Bay (x=31..42, y=18..26): Warm Architectural Walnut Wood-Slat Accent Panel
    cv.border_rect(31, 18, 42, 26, WD[1], K[1])
    for wx in range(32, 42, 2):
        cv.vline(wx, 19, 25, CD[4])
        cv.vline(wx + 1, 19, 25, WD[2])

    # --- COUNTERTOP PROPS ON THE 8PX 3/4 TOP PLANE (y=2..14) ---
    # 1. Left (x=5..17): Crisp 3-2-1 Pyramid Stack of Rolled Cotton Gym Towels!
    # Bottom row of 3 rolled towels (y=10..13)
    draw_rolled_towel(cv, 5, 10)
    draw_rolled_towel(cv, 9, 10)
    draw_rolled_towel(cv, 13, 10)
    # Middle row of 2 rolled towels (y=7..10)
    draw_rolled_towel(cv, 7, 7)
    draw_rolled_towel(cv, 11, 7)
    # Crown top rolled towel (y=4..7)
    draw_rolled_towel(cv, 9, 4)

    # 2. Center (x=19..29, y=9..14): Dark-Slate Locker Key Wristband Tray & RFID Scanner
    cv.border_rect(19, 9, 29, 14, K[1], K[0])
    cv.hline(20, 28, 10, K[2])
    # Neat rows of cyan & orange coiled locker-key wristbands with silver tags
    for kx, kc in ((20, T[4]), (22, T[5]), (24, OR[4]), (26, OR[4])):
        cv.set(kx, 11, kc)
        cv.set(kx, 12, S[5])
    # Mini RFID key-check pad on right corner of tray with green ready LED
    cv.rect(27, 11, 28, 13, K[3])
    cv.set(28, 11, GR[5])

    # 3. Right (x=31..42, y=4..14): Acrylic Step Riser Display with 3 Colorful Protein Shakers!
    cv.border_rect(31, 10, 42, 14, S[4], S[2])
    cv.hline(32, 41, 11, CW[5])
    draw_shaker_bottle(cv, 32, 5, RD)   # Crimson whey shaker
    draw_shaker_bottle(cv, 36, 4, GR)   # Lime BCAA shaker (slightly elevated center)
    draw_shaker_bottle(cv, 40, 5, BL)   # Cobalt hydration shaker

    return cv.save("mo2k-c15-gym-water-towel")


ITEMS = [
    ("mo2k-c15-treadmill-pro", "Class B | 2x3", gen_treadmill_pro),
    ("mo2k-c15-spin-bike-gym", "Class C | 2x2", gen_spin_bike_gym),
    ("mo2k-c15-rowing-machine", "Class C | 3x2", gen_rowing_machine),
    ("mo2k-c15-bench-press-bar", "Class C | 3x2", gen_bench_press_bar),
    ("mo2k-c15-power-rack-squat", "Class C | 3x3", gen_power_rack_squat),
    ("mo2k-c15-dumbbell-rack-2t", "Class A | 3x2", gen_dumbbell_rack_2t),
    ("mo2k-c15-cable-crossover", "Class C | 4x3", gen_cable_crossover),
    ("mo2k-c15-leg-press-mach", "Class C | 3x2", gen_leg_press_mach),
    ("mo2k-c15-kettlebell-box", "Class A | 3x2", gen_kettlebell_box),
    ("mo2k-c15-gym-water-towel", "Class A | 3x2", gen_gym_water_towel),
]


def build_preview(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 284, 260
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h + 36), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "Modern Objects 2000 - c15_b01 (Gym Cardio, Weight Machines & Free Weights 10) | 4x QA Sheet",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, meta, png_path) in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0 = col * cell_w
        y0 = 36 + row * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 34, x0 + cell_w - 6, y0 + cell_h - 8],
            fill=(44, 50, 64, 255),
            outline=(76, 86, 108, 255),
        )
        stage_x0, stage_y0 = x0 + 12, y0 + 40
        stage_x1, stage_y1 = x0 + cell_w - 12, y0 + cell_h - 14
        for ty in range(stage_y0, stage_y1, 16):
            for tx in range(stage_x0, stage_x1, 16):
                shade = (54, 61, 76, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 54, 68, 255)
                draw.rectangle([tx, ty, min(tx + 15, stage_x1), min(ty + 15, stage_y1)], fill=shade)

        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        short = item_id.replace("mo2k-c15-", "")
        draw.text((x0 + 8, y0 + 4), f"{idx + 1}. {short}", fill=(240, 244, 252, 255))
        draw.text((x0 + 8, y0 + 18), f"{meta} ({w}x{h}px)", fill=(164, 184, 212, 255))

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 38 + ((cell_h - 46) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        p = fn()
        generated.append((item_id, meta, p))
        print(f"Generated {p.relative_to(ROOT)}")
    prev = build_preview(generated)
    print(f"Generated 4x preview -> {prev.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
