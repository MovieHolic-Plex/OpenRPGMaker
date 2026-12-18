#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — Batch c15_b08.

Theme: 수영장·워터파크·테니스·야구연습장 10종
Locked Palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for k, cols in data["ramps"].items():
        ramps[k] = [hex_to_rgba(c) for c in cols]
    return ramps


R = load_ramps()
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in R.values() for c in cols}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in allowed palette"
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-locked RGBA canvas with bounds-safe 1x pixel primitives."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or R["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)

    def draw_bitmap(self, x0: int, y0: int, rows: list[str], mapping: dict[str, tuple[int, int, int, int]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in mapping:
                    self.set(x0 + dx, y0 + dy, mapping[ch])

    def save(self, path: Path) -> None:
        # Enforce strict validation prior to saving
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r, g, b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
        self.im.save(path)


# ---------------------------------------------------------------------------
# 1. mo2k-c15-pool-start-block (2x2 = 32x32, Form-Class A)
# Crisp white-and-blue competitive swimming-pool numbered starting block
# beside floating red-and-white lane buoys
# ---------------------------------------------------------------------------
def gen_pool_start_block() -> Canvas:
    cv = Canvas(2, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    rd = R["red"]
    pv = R["pavement"]
    gl = R["glass"]

    # Ground shadow (bottom-right offset)
    cv.rect(4, 28, 19, 30, pv[0])
    cv.rect(20, 27, 30, 30, pv[0])

    # --- Deck flange base of starting block (x=3..18, y=25..29) ---
    cv.rect(3, 25, 18, 28, st[1])
    cv.hline(4, 17, 25, st[4])
    cv.hline(4, 17, 26, st[5])
    cv.hline(4, 17, 27, st[3])
    cv.hline(3, 18, 28, st[0])
    # Stainless anchor bolts
    for bx in (5, 16):
        cv.set(bx, 26, st[6])
        cv.set(bx, 27, st[2])

    # --- Front vertical fiberglass column (x=5..16, y=14..25) ---
    cv.rect(5, 14, 16, 25, wh[1])
    cv.rect(6, 14, 15, 24, wh[5])
    cv.vline(6, 15, 24, wh[6])
    cv.vline(14, 15, 24, cw[3])
    cv.vline(15, 14, 24, cw[2])
    # Under-platform eave shadow (2px crisp separation)
    cv.hline(5, 16, 14, nv[1])
    cv.hline(6, 15, 15, cw[2])

    # Backstroke horizontal stainless grab handles protruding left/right & front
    # Left & right bar loops (x=2..5, x=16..19 at y=15..18)
    cv.rect(2, 15, 4, 18, st[1])
    cv.hline(3, 4, 15, st[5])
    cv.vline(2, 16, 17, st[4])
    cv.hline(3, 4, 18, st[2])

    cv.rect(17, 15, 19, 18, st[1])
    cv.hline(17, 18, 15, st[5])
    cv.vline(19, 16, 17, st[3])
    cv.hline(17, 18, 18, st[1])

    # Royal-blue lane number plaque on front face (x=7..14, y=16..24)
    cv.rect(7, 16, 14, 23, bl[1])
    cv.rect(8, 17, 13, 22, bl[3])
    cv.hline(8, 13, 17, bl[4])
    # Bold crisp number '4' in white
    num4 = [
        "W.W",
        "W.W",
        "WWW",
        "..W",
        "..W",
    ]
    cv.draw_bitmap(9, 17, num4, {"W": wh[6]})

    # --- Class A 3/4 Thick Top Platform (x=2..19, y=4..13 -> 10px deep!) ---
    # Outer dark outline
    cv.rect(2, 4, 19, 13, nv[0])
    # White fiberglass deck shell
    cv.rect(3, 5, 18, 11, wh[5])
    cv.hline(3, 18, 5, wh[6])
    cv.vline(3, 5, 11, wh[6])
    cv.vline(18, 5, 11, cw[3])
    # 1px crisp front edge lip + 1px front bevel
    cv.hline(3, 18, 12, wh[6])
    cv.hline(3, 18, 13, bl[2])

    # Non-slip royal-blue track pad inlaid on top plane (x=4..17, y=6..11 -> 6px deep)
    cv.rect(4, 6, 17, 11, bl[2])
    cv.rect(5, 6, 16, 10, bl[3])
    cv.hline(5, 16, 6, bl[4])
    # Grip tread dots on pad
    for gy in (8, 10):
        for gx in range(6, 16, 2):
            cv.set(gx, gy, bl[4])
            cv.set(gx + 1, gy, bl[1])
    # Front track-start blue lip strip
    cv.hline(4, 17, 11, bl[5])

    # Rear angled track-start kick wedge mounted on back of top platform (x=5..16, y=2..6)
    cv.rect(5, 2, 16, 6, nv[0])
    cv.rect(6, 3, 15, 5, bl[4])
    cv.hline(6, 15, 3, bl[5])
    cv.hline(6, 15, 5, bl[2])
    # Stainless side brackets of kick wedge
    cv.vline(6, 3, 6, st[5])
    cv.vline(15, 3, 6, st[3])

    # --- Right side: Floating/Coiled Red-and-White Anti-Wave Pool Lane Buoys (x=19..30, y=10..29) ---
    # Stainless lane-line tension hook bracket at pool wall (x=21..25, y=9..11)
    cv.rect(21, 9, 25, 11, st[0])
    cv.hline(22, 24, 9, st[6])
    cv.hline(22, 24, 10, st[4])

    # S-curved/coiled lane rope of alternating red & white ribbed barrel buoys resting on pool edge
    # Each buoy shows rounded 3D cylindrical form along a curved cable path!
    buoy_nodes = [
        (23, 12, rd),
        (25, 15, wh),
        (26, 18, rd),
        (25, 21, wh),
        (23, 24, rd),
        (26, 26, bl),
        (21, 27, wh),
    ]
    for bx, by, ramp in buoy_nodes:
        if ramp is wh:
            hi, mid, sh, dk = wh[6], wh[5], cw[3], cw[0]
        else:
            hi, mid, sh, dk = ramp[5], ramp[4], ramp[2], ramp[0]
        # 5x4 barrel buoy oriented along rope curve
        cv.rect(bx - 2, by - 1, bx + 2, by + 2, dk)
        cv.hline(bx - 1, bx + 1, by - 1, hi)
        cv.hline(bx - 1, bx + 1, by, hi)
        cv.hline(bx - 1, bx + 1, by + 1, mid)
        cv.set(bx + 1, by + 1, sh)
        # Ribbed center spindle ring
        cv.set(bx, by, mid if ramp is not wh else cw[4])

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c15-pool-ladder-deck (2x2 = 32x32, Form-Class C)
# Polished chrome poolside curved grab-rail ladder beside a bright orange
# rescue buoy and kickboard stack
# ---------------------------------------------------------------------------
def gen_pool_ladder_deck() -> Canvas:
    cv = Canvas(2, 2)
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    or_ = R["orange"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    tl = R["teal"]
    pv = R["pavement"]
    nv = R["navy"]

    # Ground shadows
    cv.rect(2, 13, 16, 15, pv[0])   # Rear deck anchor shadow
    cv.rect(3, 28, 16, 30, pv[0])   # Front ladder drop shadow
    cv.rect(17, 27, 30, 30, pv[0])  # Kickboards & buoy shadow

    # --- Left: Form-Class C Polished Chrome Swan-Neck Pool Ladder (x=1..16) ---
    # Rear deck escutcheon anchor flanges (offset left-up for unmistakable 3/4 swan-neck arch!)
    for ax in (1, 9):
        cv.rect(ax, 11, ax + 3, 14, st[0])
        cv.rect(ax + 1, 12, ax + 2, 13, st[4])
        cv.set(ax + 1, 12, st[5])

    # Helper to draw a curved 3/4 swan-neck tubular chrome grab rail:
    # Rear stem rises at ax+1 (y=4..11), arches right across top (y=2..4) to front vertical rail fx (y=5..29)
    def draw_rail(ax: int, fx: int) -> None:
        # Rear rising stem (darker chrome for 3/4 depth)
        cv.vline(ax + 1, 4, 11, st[0])
        cv.vline(ax + 2, 4, 11, st[4])
        cv.vline(ax + 3, 5, 11, st[1])
        # Graceful curved top arch connecting rear stem (ax+2) -> front drop (fx+1)
        cv.hline(ax + 2, fx + 1, 2, st[0])
        cv.hline(ax + 2, fx + 1, 3, wh[6])  # Bright chrome specular highlight along top curve!
        cv.hline(ax + 2, fx + 2, 4, st[4])
        cv.hline(ax + 3, fx, 5, st[1])
        # Front vertical drop rail (fx..fx+2, y=4..29) — brighter & lower!
        cv.vline(fx, 5, 29, st[1])
        cv.vline(fx + 1, 4, 29, wh[6])
        cv.vline(fx + 2, 4, 29, st[4])
        cv.vline(fx + 3, 5, 29, st[0])
        # Rubber wall-bumper foot at bottom
        cv.rect(fx, 28, fx + 3, 29, st[0])
        cv.hline(fx + 1, fx + 2, 28, st[3])

    draw_rail(1, 5)
    draw_rail(9, 13)

    # 3 Horizontal Non-Slip Chrome + Blue Tread Steps between front rails (x=7..13, y=15, 20, 25)
    for sy in (15, 20, 25):
        cv.hline(7, 13, sy - 1, st[1])
        cv.hline(7, 13, sy, st[6])
        cv.hline(8, 12, sy, bl[3])       # Blue anti-slip tread insert
        cv.set(9, sy, bl[4])
        cv.set(11, sy, bl[4])
        cv.hline(7, 13, sy + 1, wh[6])   # Crisp chrome front edge
        cv.hline(7, 13, sy + 2, st[0])

    # --- Right Back/Bottom: Neat 3/4 Stack of Colorful EVA Swim Kickboards (x=18..30, y=19..29) ---
    # 3 stacked boards: bottom teal (y=26..28), middle yellow (y=24..26), top royal-blue (y=19..25 with 5px 3/4 top!)
    cv.rect(18, 20, 30, 29, nv[0])
    # Bottom board front edge (Teal)
    cv.hline(19, 29, 27, tl[4])
    cv.hline(19, 29, 28, tl[2])
    # Middle board front edge (Sunny Yellow)
    cv.hline(19, 29, 25, yl[5])
    cv.hline(19, 29, 26, yl[3])
    # Top board (Royal Blue) — 5px 3/4 top surface (y=19..23) + 1px bright lip (y=24)
    cv.hline(20, 28, 18, bl[0])
    cv.rect(19, 19, 29, 23, bl[4])
    cv.hline(20, 28, 19, bl[5])
    # Ergonomic hand-grip cutouts on top kickboard
    cv.hline(21, 23, 22, bl[1])
    cv.hline(25, 27, 22, bl[1])
    cv.hline(19, 29, 24, bl[5])

    # --- Right Foreground/Upper: Bright Orange-and-White Ring Rescue Life Buoy (x=17..29, y=5..19) ---
    # Classic round ring buoy leaning upright against wall/stack
    cx, cy = 23.0, 12.0
    # Outer dark outline ring
    for y in range(5, 20):
        for x in range(16, 31):
            d2 = ((x - cx) / 6.6) ** 2 + ((y - cy) / 6.8) ** 2
            if 0.22 <= d2 <= 1.0:
                cv.set(x, y, or_[0])
    # Inner body orange ring + 4 crisp white reflective bands (top, bottom, left, right)
    for y in range(5, 20):
        for x in range(16, 31):
            d2 = ((x - cx) / 5.7) ** 2 + ((y - cy) / 5.9) ** 2
            hole = ((x - cx) / 2.6) ** 2 + ((y - cy) / 2.7) ** 2
            if hole > 1.0 and d2 <= 1.0:
                is_white_band = (abs(x - cx) <= 1.3) or (abs(y - cy) <= 1.3)
                if is_white_band:
                    tone = wh[6] if (x + y < cx + cy) else cw[3]
                else:
                    if x + y < cx + cy - 2:
                        tone = or_[5]
                    elif x + y < cx + cy + 2:
                        tone = or_[4]
                    else:
                        tone = or_[3]
                cv.set(x, y, tone)
            elif 0.72 <= hole <= 1.0:
                cv.set(x, y, or_[0])

    # White grab-rope loops around buoy perimeter corners
    for rx, ry in ((18, 7), (28, 7), (18, 17), (28, 17)):
        cv.set(rx, ry, wh[5])

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c15-tennis-umpire-ch (2x3 = 32x48, Form-Class C)
# Elevated green-and-white tennis court umpire highchair beside a rolling
# chrome basket overflowing with neon tennis balls
# ---------------------------------------------------------------------------
def gen_tennis_umpire_ch() -> Canvas:
    cv = Canvas(2, 3)
    gr = R["green"]
    fo = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    yl = R["yellow"]
    pv = R["pavement"]
    kr = R["kuro"]

    # Ground shadows
    cv.rect(3, 39, 19, 41, pv[0])   # Rear leg shadow bridge
    cv.rect(3, 44, 20, 46, pv[0])   # Front legs shadow
    cv.rect(19, 43, 30, 46, pv[0])  # Rolling ball basket shadow

    # --- Left: Elevated Green & White Tennis Umpire Highchair (x=2..20, y=2..45) ---
    # Rear support legs (x=4..5 and x=16..17, anchored higher at y=39, darker green for 3/4 depth)
    for rx in (4, 16):
        cv.vline(rx, 13, 39, gr[0])
        cv.vline(rx + 1, 13, 39, gr[2])
        cv.rect(rx, 38, rx + 2, 39, gr[0])
    # Rear cross-brace bars
    cv.hline(5, 16, 23, gr[1])
    cv.hline(5, 16, 33, gr[1])

    # Tournament forest-green sponsor/court nameplate placard mid-frame (x=5..16, y=16..21)
    cv.rect(5, 16, 16, 21, gr[0])
    cv.rect(6, 17, 15, 20, gr[2])
    cv.hline(7, 14, 18, wh[6])
    cv.hline(8, 13, 19, yl[4])

    # Front ladder legs (x=2..4 and x=17..19, anchored lower at y=44, brighter green!)
    for fx in (2, 17):
        cv.vline(fx, 11, 44, gr[0])
        cv.vline(fx + 1, 11, 44, gr[4])
        cv.vline(fx + 2, 11, 44, gr[2])
        # White non-marking court rubber feet
        cv.rect(fx, 43, fx + 2, 44, gr[0])
        cv.hline(fx + 1, fx + 2, 44, wh[5])

    # 4 Crisp White-Topped Climbing Steps on front ladder (y=23, 28, 33, 38)
    for sy in (23, 28, 33, 38):
        cv.hline(4, 17, sy, wh[6])      # 3/4 step top plane
        cv.hline(4, 17, sy + 1, cw[3])  # Step front lip
        cv.hline(4, 17, sy + 2, gr[0])  # Underside shadow

    # Elevated Umpire Bucket Seat & Fold-Out Tablet Desk at Top (x=3..20, y=2..15)
    # White slatted backrest (x=5..16, y=2..8) clearly separated from seat cushion!
    cv.rect(4, 2, 17, 8, cw[0])
    cv.rect(5, 3, 16, 7, wh[5])
    cv.hline(5, 16, 3, wh[6])
    cv.hline(5, 16, 4, gr[3])       # Forest-green tournament stripe on backrest
    for sx in (8, 11, 13):
        cv.vline(sx, 5, 7, cw[2])
    # Open lumbar gap / dark green frame bar between backrest & seat pan (y=9)
    cv.hline(4, 17, 9, gr[1])

    # Seat pan: 4px 3/4 top surface (y=10..13) + 1px white front lip (y=14)
    cv.rect(4, 10, 17, 14, gr[0])
    cv.rect(5, 10, 16, 13, wh[5])
    cv.hline(5, 16, 10, wh[6])
    cv.hline(5, 16, 14, cw[3])
    cv.hline(4, 17, 15, gr[0])

    # Distinct green tubular armrests on left (x=2..4) and right + white score tablet desk (x=17..20)
    cv.rect(2, 7, 4, 12, gr[0])
    cv.vline(3, 8, 11, gr[4])
    cv.rect(17, 7, 20, 11, gr[0])
    cv.rect(18, 8, 19, 10, wh[6])  # Fold-over umpire score tablet
    # Gooseneck umpire microphone curving up on left
    cv.vline(6, 5, 8, kr[1])
    cv.set(7, 5, kr[2])

    # --- Right Foreground: Rolling Chrome Basket Overflowing with Neon Tennis Balls (x=19..30, y=25..45) ---
    # Wire stand legs & 4 small caster wheels (y=36..44)
    cv.line(21, 36, 20, 43, st[3])
    cv.line(28, 36, 29, 43, st[3])
    cv.line(22, 36, 21, 41, st[1])  # Rear leg higher/darker
    cv.line(27, 36, 28, 41, st[1])
    for wx, wy in ((20, 44), (29, 44), (21, 42), (28, 42)):
        cv.rect(wx, wy - 1, wx + 1, wy, kr[1])
        cv.set(wx, wy - 1, st[4])

    # Wire hopper basket body (x=20..29, y=27..37)
    cv.rect(20, 27, 29, 37, st[1])
    # Fill interior with clustered neon chartreuse/yellow tennis balls!
    ball_tones = [fo[6], yl[4], yl[5], fo[5]]
    for by in range(26, 37):
        for bx in range(21, 29):
            t = ball_tones[(bx * 3 + by * 5) % len(ball_tones)]
            cv.set(bx, by, t)
    # Mound of overflowing neon tennis balls at 3/4 open top rim (y=24..28)
    for bx, by, c1, c2 in (
        (22, 25, yl[5], fo[6]),
        (24, 24, fo[6], yl[4]),
        (26, 25, yl[5], fo[5]),
        (23, 26, fo[6], wh[6]),
        (27, 26, fo[6], yl[5]),
    ):
        cv.rect(bx, by, bx + 1, by + 1, c1)
        cv.set(bx + 1, by + 1, c2)

    # Chrome wire cage bars & 3/4 top rim around the balls so wire structure reads super clearly
    cv.hline(20, 29, 27, st[6])   # Front top chrome rim
    cv.hline(21, 28, 25, st[3])   # Rear top chrome rim
    cv.hline(20, 29, 32, st[5])   # Mid horizontal wire
    cv.hline(20, 29, 37, st[4])   # Bottom chrome frame
    for vx in (20, 23, 26, 29):
        cv.vline(vx, 27, 37, st[5] if vx in (20, 23) else st[3])

    # Two stray neon tennis balls resting on the court beside the basket
    for sx, sy in ((15, 42), (24, 43)):
        cv.rect(sx, sy, sx + 1, sy + 1, fo[6])
        cv.set(sx, sy, yl[5])
        cv.set(sx + 1, sy + 1, fo[4])

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c15-tennis-net-post (4x2 = 64x32, Form-Class C)
# Crisp black diamond-mesh tennis court net with white headband stretched
# between forest-green steel crank posts (+ leaning tennis racket & balls)
# ---------------------------------------------------------------------------
def gen_tennis_net_post() -> Canvas:
    cv = Canvas(4, 2)
    gr = R["green"]
    fo = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    rd = R["red"]
    pv = R["pavement"]

    # Ground shadow along net line and under both posts
    cv.rect(2, 27, 9, 30, pv[0])
    cv.rect(54, 27, 62, 30, pv[0])
    cv.hline(8, 55, 28, pv[0])
    cv.hline(9, 54, 29, pv[1])

    # --- Crisp Dark Charcoal Diamond-Mesh Net (x=8..55, y=10..26) ---
    # Top steel tension cable under headband & bottom dark vinyl binding tape
    cv.hline(8, 55, 25, kr[1])
    cv.hline(8, 55, 26, kr[0])

    # Authentic open diamond-lattice mesh (transparent holes so floor tiles show through!)
    for y in range(10, 25):
        for x in range(8, 56):
            # Side vertical bindings next to posts
            if x in (8, 9, 54, 55):
                cv.set(x, y, kr[1] if x in (9, 54) else kr[0])
            else:
                # Crisp diagonal diamond weave: (x + y) % 2 == 0 creates 1px mesh strands with transparent openings!
                if (x + y) % 2 == 0:
                    shade = kr[2] if (y < 16 and (x % 4 == 0)) else kr[1]
                    cv.set(x, y, shade)

    # --- Taut Crisp White Canvas Headband across top of net (x=7..56, y=6..9) ---
    # 2px 3/4 top edge + 2px front canvas fold + subtle stitch line
    cv.hline(7, 56, 5, cw[1])
    cv.hline(7, 56, 6, wh[6])     # Bright 3/4 top of headband
    cv.hline(7, 56, 7, wh[5])     # Upper front fold
    cv.hline(7, 56, 8, cw[4])     # Lower front fold
    for sx in range(9, 55, 3):
        cv.set(sx, 8, cw[2])      # Canvas stitch detail
    cv.hline(7, 56, 9, kr[0])     # Clean shadow under headband

    # --- Center White Net Tension Strap & Ground Anchor (x=30..33, y=6..28) ---
    cv.rect(30, 6, 33, 27, cw[1])
    cv.rect(31, 6, 32, 26, wh[6])
    cv.vline(32, 8, 26, cw[4])
    # Brass/steel center buckle & ground anchor weight
    cv.rect(31, 15, 32, 16, st[4])
    cv.rect(29, 27, 34, 29, st[1])
    cv.hline(30, 33, 27, st[5])

    # --- Left & Right Forest-Green Steel Crank Posts (x=3..8 and x=55..60, y=3..29) ---
    def draw_post(px: int) -> None:
        # Floor anchor plate (3/4 oval/rect base y=26..29)
        cv.rect(px - 1, 26, px + 5, 29, gr[0])
        cv.rect(px, 27, px + 4, 28, gr[2])
        cv.set(px, 27, st[5])
        cv.set(px + 4, 27, st[4])
        # Cylindrical green steel post (width 5px: px..px+4, y=4..27)
        cv.vline(px, 4, 27, gr[0])
        cv.vline(px + 1, 4, 27, gr[4])
        cv.vline(px + 2, 4, 27, gr[3])
        cv.vline(px + 3, 4, 27, gr[2])
        cv.vline(px + 4, 4, 27, gr[0])
        # Brass/white dome cap with 3/4 top ellipse (y=2..5)
        cv.hline(px + 1, px + 3, 2, gr[0])
        cv.hline(px, px + 4, 3, yl[5])
        cv.hline(px, px + 4, 4, yl[3])
        cv.set(px + 1, 3, wh[6])
        # Cable pulley collar at headband level
        cv.hline(px, px + 4, 6, st[5])
        cv.hline(px, px + 4, 7, st[2])

    draw_post(3)
    draw_post(55)

    # Brass tension winch gearbox & crank handle on outer side of right post (x=59..62, y=13..18)
    cv.rect(59, 13, 61, 16, yl[1])
    cv.rect(60, 14, 61, 15, yl[4])
    cv.vline(62, 15, 18, yl[3])
    cv.set(62, 18, kr[1])

    # --- Foreground Sport Detail: Pro Red/White Tennis Racket & Neon Balls leaning right (x=42..53, y=14..30) ---
    # Angled oval racket head (cx=46.5, cy=19.5, rx=4.2, ry=5.2)
    rcx, rcy = 46.5, 19.5
    for y in range(13, 26):
        for x in range(41, 53):
            d = ((x - rcx) / 4.2) ** 2 + ((y - rcy) / 5.2) ** 2
            if 0.56 <= d <= 1.05:
                # Red & white pro frame
                is_white = (y in (18, 19, 20))
                if is_white:
                    cv.set(x, y, wh[6] if x < rcx else cw[3])
                else:
                    cv.set(x, y, rd[4] if (x + y < rcx + rcy) else rd[2])
            elif d < 0.56:
                # Crisp white string cross-grid
                if (x % 2 == 0) or (y % 2 == 0):
                    cv.set(x, y, cw[4])
    # Racket throat & black grip handle extending down-right (x=48..52, y=24..30)
    cv.line(47, 24, 49, 26, rd[3])
    cv.line(49, 23, 50, 26, rd[2])
    cv.line(49, 26, 52, 29, kr[1])
    cv.line(50, 26, 52, 28, kr[3])
    cv.set(52, 29, wh[5])

    # Two neon tennis balls next to racket at net base
    for bx, by in ((38, 27), (41, 28)):
        cv.rect(bx, by, bx + 1, by + 1, fo[6])
        cv.set(bx, by, yl[5])

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c15-baseball-dugout (3x2 = 48x32, Form-Class C)
# Sports dugout gear rack neatly holding wooden/aluminum baseball bats,
# batting helmets, leather catcher mitt, and ball bucket
# ---------------------------------------------------------------------------
def gen_baseball_dugout() -> Canvas:
    cv = Canvas(3, 2)
    st = R["steel"]
    kr = R["kuro"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    pv = R["pavement"]

    # Ground shadows
    cv.rect(3, 25, 35, 27, pv[0])   # Rear frame leg shadow
    cv.rect(3, 28, 36, 30, pv[0])   # Front frame leg shadow
    cv.rect(36, 27, 46, 30, pv[0])  # Ball bucket shadow

    # --- Dugout Heavy-Duty Open Steel Frame Rack (x=2..35, y=3..29) ---
    # Rear vertical posts (x=4, 19, 33 — end higher at y=26, darker steel)
    for rx in (4, 19, 33):
        cv.vline(rx, 4, 26, kr[0])
        cv.vline(rx + 1, 4, 26, st[2])
    # Rear horizontal shelf rail & bat backstop
    cv.hline(4, 34, 4, st[2])
    cv.hline(4, 34, 12, st[1])
    cv.hline(4, 34, 24, st[1])

    # Top Shelf 3/4 Platform (x=3..35, y=4..7 -> 3px top + 1px front lip)
    cv.rect(3, 4, 35, 7, nv[0])
    cv.rect(4, 5, 34, 6, nv[3])
    cv.hline(4, 34, 5, nv[4])

    # --- Items on Top Helmet Cubby Shelf (y=3..13) ---
    # Middle shelf floor at y=12..14 (3px 3/4 shelf plane + notched bat-hanger front rail at y=14)
    cv.rect(3, 12, 35, 14, kr[0])
    cv.hline(4, 34, 12, st[3])
    cv.hline(4, 34, 13, st[5])

    # 3 Glossy Batting Helmets (Royal Blue x2, Crimson Red x1) + Tan Leather Catcher's Mitt!
    def draw_helmet(hx: int, hy: int, ramp: list[tuple[int, int, int, int]]) -> None:
        # 6x6 glossy batting helmet with ear-flap & bill
        rows = [
            ".OOOO.",
            "OHHHMO",
            "OHMMDO",
            "OMMDDO",
            "OOBBBO",
            ".OO...",
        ]
        cv.draw_bitmap(
            hx,
            hy,
            rows,
            {
                "O": ramp[0],
                "H": wh[6],
                "M": ramp[4],
                "D": ramp[2],
                "B": ramp[1],
            },
        )
        # Bill sticking right-forward
        cv.hline(hx + 2, hx + 5, hy + 3, ramp[3])

    draw_helmet(5, 6, bl)
    draw_helmet(12, 6, bl)
    draw_helmet(20, 6, rd)

    # Rich Tan Leather Catcher's Mitt (x=27..33, y=6..12)
    mitt = [
        ".OOOOO.",
        "OLLLLMO",
        "OLWLMMO",
        "OLMMBDO",
        "OMMDDDO",
        ".OOOOO.",
    ]
    cv.draw_bitmap(
        27,
        6,
        mitt,
        {
            "O": wd[0],
            "L": fw[5],
            "M": fw[3],
            "D": wd[2],
            "B": wd[1],
            "W": wh[5],  # Rawhide pocket lacing!
        },
    )

    # --- 7 Vertical Baseball Bats Hanging in Slotted Bat Rail (y=13..28) ---
    # Bat configs: (bx, style) where style is 'maple', 'ash', 'alloy_silver', 'alloy_blue', 'alloy_red'
    bats = [
        (6, "maple"),
        (10, "alloy_silver"),
        (14, "ash"),
        (18, "alloy_blue"),
        (22, "maple"),
        (26, "alloy_red"),
        (30, "ash"),
    ]
    for bx, style in bats:
        # Knob resting on slotted hanger rail at y=13, thin handle y=14..18, thick barrel y=19..27
        cv.hline(bx, bx + 1, 13, wh[5] if "alloy" in style else cd[6])  # Knob
        # Tape grip (y=14..17)
        grip_c = kr[2] if style != "alloy_blue" else wh[5]
        cv.vline(bx, 14, 18, grip_c)
        cv.vline(bx + 1, 14, 18, kr[0])
        # Barrel (3px wide: bx-1..bx+1, y=19..27)
        if style == "maple":
            c_hi, c_mid, c_dk = cd[6], cd[4], wd[1]
        elif style == "ash":
            c_hi, c_mid, c_dk = R["cream"][5], cd[5], wd[2]
        elif style == "alloy_silver":
            c_hi, c_mid, c_dk = wh[6], st[5], st[1]
        elif style == "alloy_blue":
            c_hi, c_mid, c_dk = bl[5], bl[3], bl[0]
        else:
            c_hi, c_mid, c_dk = rd[5], rd[3], rd[0]

        cv.vline(bx - 1, 19, 26, c_dk)
        cv.vline(bx, 18, 27, c_hi)
        cv.vline(bx + 1, 19, 27, c_mid)
        # Brand ring band on barrel
        cv.hline(bx - 1, bx + 1, 21, kr[1] if "alloy" not in style else wh[6])
        cv.hline(bx, bx + 1, 27, c_dk)

    # Front vertical posts of rack (x=2..3 and x=34..35, anchored lower at y=29, brighter steel)
    for fx in (2, 34):
        cv.vline(fx, 5, 29, kr[0])
        cv.vline(fx + 1, 5, 29, st[5])
        cv.rect(fx, 28, fx + 2, 29, kr[0])
        cv.set(fx + 1, 28, st[4])

    # --- Right Foreground: 5-Gallon Bucket Overflowing with Red-Seamed Baseballs (x=37..45, y=15..29) ---
    # Cylindrical white/blue ball bucket (x=37..45, y=18..29)
    cv.rect(37, 18, 45, 28, cw[0])
    cv.rect(38, 19, 44, 28, wh[5])
    cv.vline(38, 19, 28, wh[6])
    cv.vline(43, 19, 28, cw[3])
    cv.vline(44, 19, 28, cw[2])
    cv.hline(38, 44, 29, cw[0])
    # Royal-blue team stripe & logo on bucket front
    cv.rect(38, 22, 44, 24, bl[3])
    cv.vline(38, 22, 24, bl[4])
    cv.set(41, 23, wh[6])

    # 5px tall 3/4 Elliptical Open Top Rim (y=15..19) packed with white red-stitched baseballs!
    cv.rect(37, 16, 45, 19, bl[1])
    cv.hline(38, 44, 15, bl[3])
    cv.hline(38, 44, 19, bl[4])
    # Baseballs piled in top opening
    for bpx, bpy in ((38, 16), (40, 15), (42, 16), (39, 17), (41, 17), (43, 17)):
        cv.rect(bpx, bpy, bpx + 1, bpy + 1, wh[6])
        cv.set(bpx + 1, bpy, rd[3])  # Crisp red seam pixel!

    # Wire bail handle hanging across front of bucket
    cv.line(37, 20, 40, 25, st[3])
    cv.line(45, 20, 42, 25, st[2])
    cv.hline(40, 42, 25, wh[6])

    # One loose baseball on the floor at x=35..36, y=28..29
    cv.rect(35, 28, 36, 29, wh[6])
    cv.set(36, 28, rd[3])
    cv.set(36, 29, cw[2])

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c15-batting-pitch-m (2x2 = 32x32, Form-Class C)
# Blue-and-yellow dual-wheel automatic baseball batting-cage pitching machine
# topped with a spiral feeder full of baseballs
# ---------------------------------------------------------------------------
def gen_batting_pitch_m() -> Canvas:
    cv = Canvas(2, 2)
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    gr = R["green"]
    pv = R["pavement"]
    as_ = R["asphalt"]

    # Ground shadows under 3 splayed tripod legs
    cv.rect(12, 24, 19, 26, pv[0])  # Rear tripod foot shadow
    cv.rect(3, 28, 11, 30, pv[0])   # Front-left foot shadow
    cv.rect(20, 28, 28, 30, pv[0])  # Front-right foot shadow
    cv.rect(9, 27, 22, 29, pv[0])   # Center shadow

    # --- Form-Class C Splayed Steel Tripod Stand (y=19..30) ---
    # Rear center leg (higher y=20..25, darker steel)
    cv.vline(15, 20, 25, st[0])
    cv.vline(16, 20, 25, st[2])
    cv.rect(14, 24, 17, 25, kr[0])

    # Front-left splayed tubular leg (x=4..13, y=20..30)
    for i in range(9):
        lx = 12 - i
        ly = 21 + i
        cv.set(lx, ly, st[0])
        cv.set(lx + 1, ly, st[5])
        cv.set(lx + 2, ly, st[2])
    cv.rect(3, 29, 6, 30, kr[0])
    cv.hline(4, 5, 29, yl[4])  # Yellow rubber foot boot

    # Front-right splayed tubular leg (x=18..27, y=20..30)
    for i in range(9):
        rx = 18 + i
        ry = 21 + i
        cv.set(rx - 1, ry, st[2])
        cv.set(rx, ry, st[5])
        cv.set(rx + 1, ry, st[0])
    cv.rect(25, 29, 28, 30, kr[0])
    cv.hline(26, 27, 29, yl[4])

    # Central tripod collar hub (x=12..19, y=19..22)
    cv.rect(12, 19, 19, 22, nv[0])
    cv.rect(13, 20, 18, 21, bl[3])
    cv.hline(13, 18, 19, st[5])

    # --- Dual-Wheel Pitching Head & Royal-Blue Motor Frame (x=3..28, y=10..20) ---
    # Heavy royal-blue central chassis with 3/4 top hood (x=10..21, y=10..19)
    cv.rect(10, 10, 21, 19, nv[0])
    cv.rect(11, 11, 20, 13, bl[4])  # 3px 3/4 top housing cap
    cv.hline(11, 20, 11, bl[5])
    cv.rect(11, 14, 20, 18, bl[2])  # Front motor body

    # Left & Right Angled Pneumatic Pitching Wheels inside Safety-Yellow Guards!
    # Left wheel assembly (x=2..11, y=10..20) & Right wheel assembly (x=20..29, y=10..20)
    def draw_pitch_wheel(cx: float, cy: float, is_left: bool) -> None:
        # Safety-yellow curved outer shroud guard on top/outer side
        gx0 = int(cx - 4)
        gx1 = int(cx + 4)
        for y in range(int(cy - 5), int(cy + 5)):
            for x in range(gx0, gx1 + 1):
                d = ((x - cx) / 4.3) ** 2 + ((y - cy) / 4.6) ** 2
                if 0.72 < d <= 1.08:
                    on_guard = (y <= cy + 1) and ((x <= cx + 1) if is_left else (x >= cx - 1))
                    if on_guard:
                        cv.set(x, y, yl[4] if y < cy - 1 else yl[2])
                    else:
                        cv.set(x, y, kr[0])
                elif d <= 0.72:
                    # Dark rubber pneumatic tire + steel hub center
                    if d <= 0.16:
                        cv.set(x, y, wh[6] if (x <= cx and y <= cy) else st[4])
                    else:
                        cv.set(x, y, as_[3] if (x + y < cx + cy) else as_[1])
        # Yellow top rim outline for crisp silhouette
        cv.hline(int(cx - 3), int(cx + 2), int(cy - 5), yl[1])
        cv.hline(int(cx - 2), int(cx + 2), int(cy - 4), yl[5])

    draw_pitch_wheel(7.0, 15.0, True)
    draw_pitch_wheel(24.0, 15.0, False)

    # Central Launch Chute between the twin wheels (x=13..18, y=13..18) with a bright baseball ready to launch!
    cv.rect(13, 13, 18, 18, kr[0])
    cv.rect(14, 14, 17, 17, st[2])
    # Baseball inside launch muzzle (x=15..16, y=15..16)
    cv.rect(15, 15, 16, 16, wh[6])
    cv.set(16, 15, rd[3])  # Red stitch!

    # Speed dial control box on right of chassis (x=18..21, y=17..20)
    cv.rect(18, 18, 21, 20, kr[0])
    cv.set(19, 19, gr[4])  # Power LED
    cv.set(20, 19, yl[4])  # Speed knob

    # --- Top Chrome Spiral Ball-Feeder Magazine Loaded with Baseballs (x=11..23, y=1..11) ---
    # Vertical steel feeder spine & helical coil loops holding 5 crisp baseballs
    cv.vline(15, 2, 11, st[3])
    cv.vline(16, 2, 11, st[5])

    # Winding balls spiraling down from top hopper ring (y=2..10)
    feeder_balls = [
        (16, 2),
        (18, 4),
        (15, 6),
        (17, 8),
        (15, 10),
    ]
    # Top chrome funnel ring (3/4 ellipse x=13..21, y=1..3)
    cv.hline(14, 20, 1, st[1])
    cv.hline(13, 21, 2, st[5])
    cv.hline(14, 20, 3, st[3])

    for bx, by in feeder_balls:
        cv.rect(bx, by, bx + 1, by + 1, wh[6])
        cv.set(bx + 1, by, rd[3])
        cv.set(bx + 1, by + 1, cw[3])

    # Helical front chrome wire rails wrapping across the balls
    cv.line(13, 3, 20, 5, st[5])
    cv.line(20, 5, 14, 7, st[4])
    cv.line(14, 7, 19, 9, st[5])
    cv.line(19, 9, 15, 11, st[4])

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c15-ice-rink-zamboni (3x3 = 48x48, Form-Class A)
# Winter skating-rink timber cubby rack lined with crisp white figure skates
# and black hockey skates beside lacing bench
# ---------------------------------------------------------------------------
def gen_ice_rink_zamboni() -> Canvas:
    cv = Canvas(3, 3)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    tl = R["teal"]
    pv = R["pavement"]

    # Ground shadows
    cv.rect(3, 35, 39, 38, pv[0])   # Timber cubby cabinet shadow
    cv.rect(13, 43, 46, 46, pv[0])  # Foreground lacing bench shadow

    # --- Rear/Main Class A Timber Skate-Rental Cubby Rack (x=2..38, y=2..36) ---
    cv.rect(2, 2, 38, 36, wd[0])

    # 7px deep 3/4 Flat Rectangular Wooden Top Plane (y=3..9) + 1px bright bevel (y=9) + 1px eave shadow (y=10)
    cv.rect(3, 3, 37, 8, cd[5])
    cv.hline(3, 37, 3, cd[6])
    cv.vline(3, 3, 8, cd[6])
    cv.vline(37, 3, 8, cd[3])
    # Subtle wood plank grain lines on top surface
    cv.hline(5, 35, 5, cd[4])
    cv.hline(7, 33, 7, cd[4])
    cv.hline(3, 37, 9, cd[6])       # Crisp 1px front top edge
    cv.hline(3, 37, 10, dw[1])      # 1px under-eave shadow

    # Small winter-blue "SKATE" sign & stacked rental helmets/guards on top left/right of cabinet top
    # Sign plaque (x=5..17, y=1..6)
    cv.rect(5, 1, 17, 6, nv[0])
    cv.rect(6, 2, 16, 5, bl[3])
    cv.hline(6, 16, 2, bl[4])
    # Crisp white pixel glyph bars reading like "SKATE" + ice snowflake dot
    for gx in (7, 9, 11, 13, 15):
        cv.vline(gx, 3, 4, wh[6])
    cv.set(8, 3, tl[5])

    # Pair of stacked rental helmets / blade guards on top right (x=25..34, y=2..6)
    cv.rect(25, 3, 29, 6, rd[0])
    cv.rect(26, 3, 28, 5, rd[4])
    cv.set(26, 3, wh[6])
    cv.rect(30, 3, 34, 6, bl[0])
    cv.rect(31, 3, 33, 5, bl[4])
    cv.set(31, 3, wh[6])

    # Cabinet front timber frame & 3 rows x 4 cols of deep cubby slots (y=11..35)
    cv.rect(3, 11, 37, 35, cd[3])
    cv.vline(3, 11, 35, cd[4])
    cv.vline(37, 11, 35, wd[2])

    # Cubby grid coordinates: 4 columns (x0 = 5, 13, 21, 29; width 7px), 3 rows (y0 = 12, 20, 28; height 6px)
    col_xs = [5, 13, 21, 29]
    row_ys = [12, 20, 28]

    def draw_skate_cubby(x0: int, y0: int, is_figure: bool, accent_c: tuple[int, int, int, int]) -> None:
        # Recessed dark wood cubby interior (7x6: x0..x0+6, y0..y0+5)
        cv.rect(x0, y0, x0 + 6, y0 + 5, dw[0])
        # Pair of clear L-shaped skate boots + gleaming silver ice blades at bottom!
        for sx in (x0 + 1, x0 + 4):
            if is_figure:
                # Crisp white figure skate: 2px ankle cuff + forward toe + bright steel blade
                cv.vline(sx, y0 + 1, y0 + 3, wh[6])
                cv.set(sx + 1, y0 + 3, wh[5])     # Boot toe pointing right
                cv.set(sx, y0 + 2, cw[3])         # Lace shadow
                cv.hline(sx, sx + 1, y0 + 4, cd[4])  # Classic tan heel/sole
                cv.hline(sx, sx + 1, y0 + 5, st[6])  # Gleaming silver skate blade!
            else:
                # Black/charcoal hockey skate: ankle boot + white tongue + red/blue stripe + silver runner
                cv.vline(sx, y0 + 1, y0 + 3, kr[2])
                cv.set(sx + 1, y0 + 3, kr[3])     # Molded toe cap
                cv.set(sx, y0 + 1, wh[5])         # White felt tongue
                cv.set(sx, y0 + 2, accent_c)      # Red/blue pro hockey trim
                cv.hline(sx, sx + 1, y0 + 4, wh[5])  # White Tuuk blade holder
                cv.hline(sx, sx + 1, y0 + 5, st[5])  # Steel runner blade!

    # Row 0 & Row 1 left: crisp white figure skates; Row 1 right & Row 2: black hockey skates!
    for r_idx, y0 in enumerate(row_ys):
        for c_idx, x0 in enumerate(col_xs):
            is_fig = (r_idx == 0) or (r_idx == 1 and c_idx < 2)
            acc = rd[4] if (c_idx % 2 == 0) else bl[4]
            draw_skate_cubby(x0, y0, is_fig, acc)

    # Horizontal shelf dividers with bright front edges
    for sy in (18, 26, 34):
        cv.hline(4, 36, sy, cd[5])
        cv.hline(4, 36, sy + 1, wd[2])

    # --- Foreground Right: Class A Padded Ice-Rink Skate-Lacing Bench (x=14..45, y=32..45) ---
    # 6px deep 3/4 Royal-Blue Cushioned Vinyl Seat Top (y=32..37) + 1px front seam (y=38) + timber frame/legs (y=39..45)
    cv.rect(14, 32, 45, 39, nv[0])
    cv.rect(15, 33, 44, 37, bl[3])
    cv.hline(15, 44, 33, bl[5])
    cv.vline(15, 33, 37, bl[4])
    # Cushion upholstery stitch tufting dots
    for tx in (21, 29, 37):
        cv.set(tx, 35, bl[1])
        cv.set(tx + 1, 35, bl[4])
    cv.hline(15, 44, 38, bl[4])     # Crisp 1px front cushion edge

    # Timber under-seat apron (y=39..40) & 3 pairs of sturdy timber legs
    cv.rect(15, 39, 44, 40, wd[0])
    cv.hline(16, 43, 39, cd[4])
    for lx in (16, 29, 41):
        # Rear leg peek (1px darker) + 2px front timber leg
        cv.rect(lx, 40, lx + 2, 45, wd[0])
        cv.vline(lx + 1, 40, 44, cd[5])
        cv.vline(lx + 2, 40, 44, cd[3])

    # Pair of crisp white figure skates with teal blade guards sitting ready beside bench (x=5..12, y=38..44)
    cv.rect(4, 42, 12, 45, pv[0])
    for sx, sy in ((5, 38), (9, 39)):
        cv.rect(sx, sy, sx + 2, sy + 4, cw[0])
        cv.vline(sx + 1, sy, sy + 3, wh[6])
        cv.set(sx + 2, sy + 3, wh[5])
        cv.hline(sx, sx + 3, sy + 4, tl[4])  # Teal rubber walk-guard on blade!

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c15-team-bench-sport (4x3 = 64x48, Form-Class C)
# Clear-polycarbonate covered outdoor sports team dugout bench with bright
# orange Gatorade cooler jug and water bottles
# ---------------------------------------------------------------------------
def gen_team_bench_sport() -> Canvas:
    cv = Canvas(4, 3)
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    or_ = R["orange"]
    rd = R["red"]
    gr = R["green"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Ground shadows
    cv.rect(3, 41, 51, 45, pv[0])
    cv.rect(51, 41, 62, 46, pv[0])

    # --- Left/Main: Clear-Polycarbonate Covered Sports Team Dugout Shelter (x=2..50, y=3..44) ---
    # 1) Curved/Sloped 3/4 Polycarbonate Roof Canopy (x=2..50, y=3..16 -> 13px deep 3/4 roof!)
    cv.rect(2, 4, 50, 16, st[0])
    cv.hline(4, 48, 3, st[1])

    # Fill 3 bay panels of translucent sky-glass polycarbonate roof (x=4..18, 20..32, 34..48)
    bays = [(4, 17), (19, 33), (34, 48)]
    for bx0, bx1 in bays:
        for y in range(4, 15):
            # Subtle vertical roof curvature gradient
            if y <= 5:
                base_c = gl[5]
            elif y <= 9:
                base_c = gl[4]
            elif y <= 12:
                base_c = gl[3]
            else:
                base_c = gl[5]
            cv.hline(bx0, bx1, y, base_c)
        # Crisp diagonal specular reflection streaks across clear polycarbonate roof!
        for d in range(8):
            cv.set(bx0 + 3 + d, 12 - (d * 2) // 3, gl[6])
            cv.set(bx0 + 4 + d, 12 - (d * 2) // 3, wh[6])
            if d < 5:
                cv.set(bx0 + 8 + d, 13 - (d * 2) // 3, gl[6])

    # Brushed-aluminum roof arch ribs & perimeter frame
    cv.hline(3, 49, 4, st[5])
    for rx in (3, 18, 33, 49):
        cv.vline(rx, 4, 15, st[5])
    # Royal-blue team header fascia trim across canopy front edge (y=15..16)
    cv.hline(2, 50, 15, bl[4])
    cv.hline(2, 50, 16, nv[1])
    # Tiny white team badge tabs on fascia
    cv.hline(6, 11, 15, wh[6])
    cv.hline(43, 46, 15, yl[4])

    # 2) Clear Polycarbonate Rear & Side Wind-Shield Walls (x=3..49, y=17..38)
    cv.rect(3, 17, 49, 38, gl[1])
    for bx0, bx1 in bays:
        cv.rect(bx0, 17, bx1, 36, gl[2])
        # Diagonal glass glint lines on rear clear panels
        for g in range(6):
            cv.set(bx0 + 4 + g, 24 - g, gl[5])
            cv.set(bx0 + 5 + g, 24 - g, gl[4])
    # Horizontal aluminum mid-mullion bar across back panel
    cv.hline(4, 48, 25, st[3])

    # Vertical brushed-aluminum shelter posts (rear corners + front side wind-wing posts)
    # Rear posts end at y=40; front side wing frames come down to y=43!
    for px in (2, 49):
        cv.vline(px, 5, 43, st[0])
        cv.vline(px + 1, 5, 43, st[5])
        cv.rect(px, 42, px + 2, 43, st[1])
    for mpx in (18, 33):
        cv.vline(mpx, 17, 39, st[2])

    # 3) Interior 6-Seat Molded Royal-Blue Athletic Team Bench (x=5..47, y=24..43)
    # Bench steel support legs (4 legs anchored at y=42..43)
    for lx in (8, 20, 32, 44):
        cv.vline(lx, 35, 42, kr[0])
        cv.vline(lx + 1, 35, 42, st[4])
        cv.hline(lx, lx + 2, 42, st[1])

    # Continuous steel seat support beam (y=35..36)
    cv.hline(5, 47, 35, st[4])
    cv.hline(5, 47, 36, kr[0])

    # 6 Individual Molded Royal-Blue Stadium Bucket Seats (each 6px wide, spaced 7px)
    for s_idx in range(6):
        sx = 6 + s_idx * 7
        # Backrest (y=25..30)
        cv.rect(sx, 25, sx + 5, 30, nv[0])
        cv.rect(sx + 1, 26, sx + 4, 30, bl[3])
        cv.hline(sx + 1, sx + 4, 26, bl[5])
        # 4px 3/4 Seat Pan (y=31..34) + 1px bright front lip
        cv.rect(sx, 31, sx + 5, 34, nv[0])
        cv.rect(sx + 1, 31, sx + 4, 33, bl[4])
        cv.hline(sx, sx + 5, 34, bl[5])

    # Tactics clipboard & rolled towel resting on leftmost seat (x=6..11, y=30..34)
    cv.rect(7, 30, 10, 33, R["cedar"][5])
    cv.rect(8, 31, 9, 32, wh[6])

    # --- Right Foreground: Sideline Hydration Stand + Bright Orange Gatorade Cooler Jug (x=51..62, y=19..45) ---
    # Folding dark-steel hydration stand table (x=51..62, y=32..44)
    # Rear legs (higher y=41) + Front legs (lower y=44)
    cv.vline(52, 35, 41, st[1])
    cv.vline(60, 35, 41, st[1])
    cv.vline(51, 34, 44, kr[0])
    cv.vline(52, 34, 44, st[4])
    cv.vline(61, 34, 44, st[4])
    cv.vline(62, 34, 44, kr[0])
    # Stand tabletop (3px 3/4 top y=32..34)
    cv.rect(51, 32, 62, 35, kr[0])
    cv.rect(52, 32, 61, 34, st[4])
    cv.hline(52, 61, 34, st[5])

    # Iconic Bright Orange Cylindrical Gatorade Cooler Jug (x=52..61, y=19..33)
    # Side carry handles
    cv.rect(51, 23, 52, 25, wh[5])
    cv.rect(61, 23, 62, 25, cw[3])
    # Cylinder body
    cv.rect(52, 21, 61, 32, or_[0])
    cv.rect(53, 22, 60, 31, or_[4])
    cv.vline(53, 22, 31, or_[5])
    cv.vline(54, 22, 31, or_[5])
    cv.vline(59, 22, 31, or_[3])
    cv.vline(60, 22, 31, or_[2])
    # Bold white stripe & lightning bolt emblem on orange jug
    cv.hline(53, 60, 26, wh[6])
    cv.set(56, 25, wh[6])
    cv.set(57, 27, yl[5])
    # Recessed white push-button spigot tap at front bottom (x=56..57, y=29..31)
    cv.rect(56, 29, 57, 31, wh[6])
    cv.set(56, 31, rd[4])

    # 4px Crisp White Elliptical Screw-On Lid on top of cooler (x=52..61, y=18..22)
    cv.hline(54, 59, 18, cw[1])
    cv.rect(52, 19, 61, 21, cw[1])
    cv.rect(53, 19, 60, 20, wh[6])
    cv.hline(53, 60, 21, cw[4])

    # 6-pack Sport Squeeze Water Bottle Carrier Caddy under/beside stand (x=53..60, y=38..44)
    cv.rect(53, 40, 60, 44, kr[0])
    cv.rect(54, 41, 59, 43, kr[2])
    # Tops of green & blue sport squeeze bottles peeking out
    for bx, bc in ((54, gr[4]), (56, bl[4]), (58, gr[5])):
        cv.rect(bx, 38, bx + 1, 40, bc)
        cv.set(bx, 37, wh[6])  # Pop-top nozzle

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c15-podium-medal-123 (3x2 = 48x32, Form-Class A)
# Clean royal-blue and white three-step Olympic-style winners' medal podium
# boldly numbered '2 · 1 · 3'
# ---------------------------------------------------------------------------
def gen_podium_medal_123() -> Canvas:
    cv = Canvas(3, 2)
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    st = R["steel"]
    or_ = R["orange"]
    pv = R["pavement"]

    # Ground shadow
    cv.rect(3, 28, 46, 30, pv[0])

    # Helper to build a strict Form-Class A 3/4 orthographic podium block
    # (zero trapezoid, zero side face, parallel 6-7px deep rectangular top plane + crisp front lip + front face)
    def draw_step(
        x0: int,
        x1: int,
        top_y: int,
        top_depth: int,
        bot_y: int,
        trim_ramp: list[tuple[int, int, int, int]],
        digit_rows: list[str],
        is_first: bool = False,
    ) -> None:
        lip_y = top_y + top_depth
        eave_y = lip_y + 1
        face_y0 = eave_y + 1

        # Outer dark navy structural outline
        cv.rect(x0, top_y, x1, bot_y, nv[0])

        # --- 3/4 Flat Rectangular Top Platform (top_y+1 .. lip_y-1) ---
        cv.rect(x0 + 1, top_y + 1, x1 - 1, lip_y - 1, wh[5])
        cv.hline(x0 + 1, x1 - 1, top_y + 1, wh[6])
        # Inset royal-blue championship non-slip carpet mat on top plane
        cv.rect(x0 + 2, top_y + 2, x1 - 2, lip_y - 2, bl[3])
        cv.hline(x0 + 2, x1 - 2, top_y + 2, bl[4])
        if is_first:
            # Gold inner border accent on 1st-place mat
            cv.hline(x0 + 2, x1 - 2, lip_y - 2, yl[4])

        # Crisp 1px bright white front overhanging lip + 1px royal-blue eave shadow
        cv.hline(x0 + 1, x1 - 1, lip_y, wh[6])
        cv.hline(x0 + 1, x1 - 1, eave_y, nv[2])

        # --- Front Vertical Architectural Panel (face_y0 .. bot_y-1) ---
        # Royal-blue side pilasters & bottom plinth band
        cv.rect(x0 + 1, face_y0, x1 - 1, bot_y - 1, bl[2])
        cv.vline(x0 + 1, face_y0, bot_y - 1, bl[3])
        cv.vline(x1 - 1, face_y0, bot_y - 1, bl[1])

        # Crisp white center number fascia board
        cv.rect(x0 + 2, face_y0 + 1, x1 - 2, bot_y - 2, wh[6])
        cv.vline(x1 - 2, face_y0 + 1, bot_y - 2, cw[4])
        # Medal-color accent header bar across top of white fascia (Gold / Silver / Bronze!)
        cv.hline(x0 + 2, x1 - 2, face_y0 + 1, trim_ramp[4])
        if is_first:
            cv.hline(x0 + 2, x1 - 2, face_y0 + 2, trim_ramp[3])

        # Centered bold number glyph inside white fascia with guaranteed clean bottom margin
        hdr_end = face_y0 + (2 if is_first else 1)
        avail_top = hdr_end + 1
        avail_bot = bot_y - 3
        gw = len(digit_rows[0])
        gh = len(digit_rows)
        gx = (x0 + x1 + 1 - gw) // 2
        gy = avail_top + max(0, (avail_bot - avail_top + 1 - gh) // 2)
        cv.draw_bitmap(
            gx,
            gy,
            digit_rows,
            {
                "N": nv[1],
                "B": bl[1],
                "G": yl[3],
            },
        )

    digit_2 = [
        "BBBB.",
        "...BB",
        ".BBB.",
        "BB...",
        "BBBBB",
    ]
    digit_1 = [
        ".BBB.",
        "BBBB.",
        "..BB.",
        "..BB.",
        "..BB.",
        "BBBBB",
    ]
    digit_3 = [
        "BBBB.",
        "...BB",
        ".BBB.",
        "...BB",
        "BBBB.",
    ]

    # Left: 2nd Place (Silver trim, top_y=7, depth=5px -> y=7..12, front face y=14..28)
    draw_step(2, 16, top_y=7, top_depth=5, bot_y=28, trim_ramp=st, digit_rows=digit_2, is_first=False)

    # Right: 3rd Place (Bronze/Orange trim, top_y=9, depth=5px -> y=9..14, front face y=16..28 -> 10px white fascia!)
    draw_step(31, 45, top_y=9, top_depth=5, bot_y=28, trim_ramp=or_, digit_rows=digit_3, is_first=False)

    # Center: 1st Place drawn last (Gold trim, top_y=2, depth=6px -> y=2..8, front face y=10..28)
    draw_step(16, 31, top_y=2, top_depth=6, bot_y=28, trim_ramp=yl, digit_rows=digit_1, is_first=True)

    # Small golden laurel/star accents flanking '1' on the center step + continuous navy base plinth
    cv.set(19, 17, yl[4])
    cv.set(28, 17, yl[4])
    cv.hline(2, 45, 28, nv[0])

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c15-stadium-floodlt (2x4 = 32x64, Form-Class C)
# Tall galvanized sports-field lighting mast crowned with a dazzling
# bright-white bank of 6 stadium LED floodlights
# ---------------------------------------------------------------------------
def gen_stadium_floodlt() -> Canvas:
    cv = Canvas(2, 4)
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    yl = R["yellow"]
    gr = R["green"]
    rd = R["red"]
    pv = R["pavement"]

    # Ground shadows under outrigger legs & heavy mast base
    cv.rect(4, 54, 28, 57, pv[0])   # Rear outrigger shadow
    cv.rect(3, 59, 29, 62, pv[0])   # Front outrigger & base shadow

    # --- Base: Form-Class C Heavy Galvanized Outrigger Stabilizers & Bolted Mast Plinth (y=50..62) ---
    # Rear diagonal outrigger legs (anchored higher at y=55, darker steel for 3/4 depth)
    cv.line(13, 52, 5, 55, st[1])
    cv.line(13, 53, 5, 56, kr[0])
    cv.rect(4, 54, 6, 56, kr[0])
    cv.set(5, 54, yl[3])

    cv.line(18, 52, 26, 55, st[1])
    cv.line(18, 53, 26, 56, kr[0])
    cv.rect(25, 54, 27, 56, kr[0])
    cv.set(26, 54, yl[3])

    # Front diagonal outrigger legs with yellow/dark hazard stripes & screw-jack pads (anchored lower at y=61!)
    for i in range(9):
        # Front-left arm (13,54) -> (5,60)
        lx = 13 - i
        ly = 53 + (i * 7) // 8
        stripe = yl[4] if (i % 3 == 1) else st[4]
        cv.set(lx, ly, stripe)
        cv.set(lx, ly + 1, kr[0])
        # Front-right arm (18,54) -> (26,60)
        rx = 18 + i
        ry = 53 + (i * 7) // 8
        cv.set(rx, ry, stripe)
        cv.set(rx, ry + 1, kr[0])

    # Front outrigger jack pads
    for jx in (4, 25):
        cv.rect(jx, 59, jx + 3, 61, kr[0])
        cv.hline(jx + 1, jx + 2, 59, st[5])
        cv.hline(jx + 1, jx + 2, 60, yl[4])

    # Central heavy bolted steel base pedestal (x=11..20, y=51..60)
    cv.rect(11, 51, 20, 60, kr[0])
    cv.rect(12, 52, 19, 54, st[4])  # 3px 3/4 top plinth plate
    cv.hline(12, 19, 52, st[6])
    cv.rect(12, 55, 19, 59, st[2])
    # Gusset ribs & anchor bolts
    cv.vline(13, 52, 59, st[5])
    cv.vline(18, 52, 59, st[3])
    cv.set(12, 58, wh[6])
    cv.set(19, 58, st[5])

    # --- Tall Cylindrical Galvanized Steel Mast Pole (x=13..18, y=20..52) ---
    for y in range(20, 52):
        cv.set(13, y, st[0])
        cv.set(14, y, st[4])
        cv.set(15, y, st[6])  # Specular cylindrical highlight
        cv.set(16, y, st[5])
        cv.set(17, y, st[3])
        cv.set(18, y, st[0])

    # Alternating climbing safety rungs protruding left & right along mast
    for ry in range(24, 48, 6):
        cv.hline(11, 12, ry, st[4])
        cv.set(11, ry + 1, st[1])
        cv.hline(19, 20, ry + 3, st[3])
        cv.set(20, ry + 4, st[0])

    # Flanged steel mast section joints
    for jy in (29, 39):
        cv.hline(12, 19, jy, st[5])
        cv.hline(12, 19, jy + 1, st[1])

    # Weatherproof Stadium Power & Breaker Control Box mounted mid-lower mast (x=16..23, y=41..49)
    cv.rect(16, 41, 23, 49, kr[0])
    cv.hline(17, 22, 41, st[5])     # 3/4 top rim of box
    cv.hline(17, 22, 42, st[6])
    cv.rect(17, 43, 22, 48, st[3])
    # High-voltage yellow triangle/badge + green/red status LEDs
    cv.rect(18, 44, 20, 46, yl[4])
    cv.set(19, 45, kr[1])
    cv.set(21, 44, gr[4])
    cv.set(21, 46, rd[4])

    # --- Crown: Wide 2-Row x 3-Column Stadium LED Floodlight Bank (x=2..29, y=2..21) ---
    # Rear galvanized steel truss crossbar frame & central neck yoke (y=2..21)
    cv.rect(12, 19, 19, 21, st[1])
    cv.hline(3, 28, 9, st[2])
    cv.hline(3, 28, 10, kr[0])
    cv.hline(3, 28, 18, st[2])
    cv.hline(3, 28, 19, kr[0])
    # Side vertical frame brackets connecting upper & lower tiers
    cv.vline(3, 4, 19, st[3])
    cv.vline(28, 4, 19, st[2])
    cv.vline(15, 4, 20, st[4])
    cv.vline(16, 4, 20, st[2])

    # 6 High-Output Stadium LED Floodlight Fixtures:
    # Columns: x0 in (3, 12, 21), width=8px (x0..x0+7)
    # Rows: Upper tier y0=2..9, Lower tier y0=11..18
    for tier_y in (2, 11):
        for fx in (3, 12, 21):
            # 2px 3/4 Galvanized Anti-Glare Top Visor Hood + dark die-cast heatsink housing
            cv.rect(fx, tier_y, fx + 7, tier_y + 7, kr[0])
            cv.hline(fx + 1, fx + 6, tier_y, st[5])       # Top of visor hood
            cv.hline(fx, fx + 7, tier_y + 1, st[6])       # Front edge of visor hood
            # Glowing dazzling 6-diode LED lens array (fx+1..fx+6, tier_y+2..tier_y+6)
            cv.rect(fx + 1, tier_y + 2, fx + 6, tier_y + 6, gl[6])
            cv.rect(fx + 2, tier_y + 3, fx + 5, tier_y + 5, wh[6])
            # Individual crisp LED diode hot-spots & reflector grid
            cv.set(fx + 2, tier_y + 3, yl[5])
            cv.set(fx + 5, tier_y + 3, yl[5])
            cv.set(fx + 3, tier_y + 4, cw[5])
            cv.set(fx + 6, tier_y + 6, gl[5])

    return cv


# ---------------------------------------------------------------------------
# Batch Registry & 4x Labeled QA Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c15-pool-start-block", "실내수영장 스타트대 & 레인부표", 2, 2, "A", gen_pool_start_block),
    ("mo2k-c15-pool-ladder-deck", "수영장 스텐 입수 사다리 & 구명튜브", 2, 2, "C", gen_pool_ladder_deck),
    ("mo2k-c15-tennis-umpire-ch", "테니스 코트 심판석 의자 & 볼바스켓", 2, 3, "C", gen_tennis_umpire_ch),
    ("mo2k-c15-tennis-net-post", "테니스·배드민턴 코트 중앙 네트 & 라켓", 4, 2, "C", gen_tennis_net_post),
    ("mo2k-c15-baseball-dugout", "야구장·배팅장 배트 거치대 & 헬멧 랙", 3, 2, "C", gen_baseball_dugout),
    ("mo2k-c15-batting-pitch-m", "실내 배팅연습장 자동 피칭머신", 2, 2, "C", gen_batting_pitch_m),
    ("mo2k-c15-ice-rink-zamboni", "아이스링크 스케이트 대여 랙 & 벤치", 3, 3, "A", gen_ice_rink_zamboni),
    ("mo2k-c15-team-bench-sport", "구장 선수 벤치 쉘터 & 아이스쿨러", 4, 3, "C", gen_team_bench_sport),
    ("mo2k-c15-podium-medal-123", "경기장 1·2·3위 시상대 포디움", 3, 2, "A", gen_podium_medal_123),
    ("mo2k-c15-stadium-floodlt", "야간 구장 이동식 LED 투광 조명탑", 2, 4, "C", gen_stadium_floodlt),
]


def build_preview_4x(saved: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 320
    header_h = 44
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (16, 13),
        "Modern Objects 2000 - c15_b08 (4x Nearest-Neighbor QA Sheet | Palette: fable-city.json)",
        fill=(235, 240, 250, 255),
    )

    for idx, (item_id, _name_ko, wt, ht, fcls, im) in enumerate(saved):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h

        # Card background
        draw.rectangle(
            [x0 + 8, y0 + 6, x0 + cell_w - 8, y0 + cell_h - 8],
            fill=(36, 42, 56, 255),
            outline=(68, 78, 100, 255),
        )
        title = f"{idx + 1}. {item_id}"
        meta = f"{wt}x{ht} ({im.width}x{im.height}px) | Class {fcls}"
        draw.text((x0 + 14, y0 + 12), title, fill=(240, 244, 252, 255))
        draw.text((x0 + 14, y0 + 28), meta, fill=(148, 190, 245, 255))

        # Checkerboard stage at exact 4x scale
        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 48 + (cell_h - 64 - im4.height) // 2

        for cy in range(0, im4.height, 16):
            for cx in range(0, im4.width, 16):
                chk = (52, 58, 74, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (44, 50, 64, 255)
                draw.rectangle(
                    [sx + cx, sy + cy, min(sx + cx + 15, sx + im4.width - 1), min(sy + cy + 15, sy + im4.height - 1)],
                    fill=chk,
                )
        # Subtle 64px (=16px*4) tile boundary lines
        for tx in range(0, im4.width + 1, 64):
            draw.line([(sx + tx, sy), (sx + tx, sy + im4.height)], fill=(78, 88, 112, 255))
        for ty in range(0, im4.height + 1, 64):
            draw.line([(sx, sy + ty), (sx + im4.width, sy + ty)], fill=(78, 88, 112, 255))

        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, str, int, int, str, Image.Image]] = []
    for item_id, name_ko, wt, ht, fcls, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (wt * 16, ht * 16), f"Size mismatch for {item_id}"
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        saved.append((item_id, name_ko, wt, ht, fcls, cv.im))
        print(f"Generated {out_path.name} ({cv.w}x{cv.h}, Class {fcls})")

    build_preview_4x(saved)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
