#!/usr/bin/env python3
"""Modern Objects 2000 - Batch c19_b07 (Auto Repair & Tuning Garage Equipment, 10 items).

Blank-slate 1-Pass Carbon Medium pixel-art generator locked 100% to fable-city.json:
  - Strict Form-Class A/B/C 3/4 orthographic physical depth (zero trapezoid, zero iso side wall)
  - Material-colored darkest-ramp contours (zero #000000 pixels)
  - Binary alpha (0 or 255) and palette_violations == 0
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def _hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW_PAL = json.load(_f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [_hex_to_rgba(c) for c in cols] for ramp, cols in _RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class Canvas:
    """Exact-pixel RGBA canvas with palette-locked primitive helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = col

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col if col is not None else PAL["asphalt"][0]
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if self.px[x, y][3] == 0:
                    self.px[x, y] = sc

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{item_id}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{item_id}: unlocked RGB {(r,g,b)} at ({x},{y})"
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c19-car-lift-2post (4x3 = 64x48, FormClass C)
#    Heavy commercial cobalt-blue 2-post hydraulic lift with overhead crossbar,
#    safety-yellow asymmetric swing arms (front/rear depth offset), & power unit
# ---------------------------------------------------------------------------
def gen_car_lift_2post() -> Path:
    c = Canvas(64, 48)
    bl = PAL["blue"]
    nv = PAL["navy"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    ku = PAL["kuro"]
    rd = PAL["red"]
    gr = PAL["green"]
    asph = PAL["asphalt"]

    # Ground contact shadows under columns, base plates, and swing arms
    c.ellipse_fill(10.5, 44.0, 8.5, 2.5, asph[0])
    c.ellipse_fill(52.5, 44.0, 9.0, 2.5, asph[0])
    c.rect(16, 30, 47, 32, asph[1])  # subtle center floor cable-plate shadow
    c.line(15, 30, 27, 26, asph[0])
    c.line(48, 30, 36, 26, asph[0])
    c.line(15, 38, 28, 35, asph[0])
    c.line(48, 38, 35, 35, asph[0])

    # Center low-profile diamond-plate floor hose/equalizer threshold strip
    c.rect(16, 40, 47, 42, st[1])
    c.hline(16, 47, 40, st[3])
    for x in range(17, 47, 3):
        c.set(x, 41, st[4])

    # Heavy bolted steel base anchor plates (3/4 top bevel + bolts + front edge)
    for bx in (3, 45):
        c.rect(bx, 39, bx + 14, 44, nv[0])
        c.rect(bx + 1, 40, bx + 13, 42, bl[2])
        c.hline(bx + 1, bx + 13, 40, bl[3])
        c.hline(bx + 1, bx + 13, 43, bl[1])
        # Anchor bolts
        for ox, oy in ((2, 40), (12, 40), (2, 42), (12, 42)):
            c.set(bx + ox, oy, st[5])

    # Rear safety-yellow swing arms (angled back-inward, darker for 3/4 depth)
    # Left-rear arm
    for i in range(13):
        ax = 15 + i
        ay = 28 - (i // 3)
        c.set(ax, ay - 1, yl[0])
        c.set(ax, ay, yl[3])
        c.set(ax, ay + 1, yl[2])
        c.set(ax, ay + 2, yl[0])
    # Right-rear arm
    for i in range(13):
        ax = 48 - i
        ay = 28 - (i // 3)
        c.set(ax, ay - 1, yl[0])
        c.set(ax, ay, yl[3])
        c.set(ax, ay + 1, yl[2])
        c.set(ax, ay + 2, yl[0])
    # Rear rubber frame-contact screw pads (3/4 elliptical pucks)
    for px_c in (27, 36):
        c.rect(px_c - 2, 23, px_c + 2, 25, ku[0])
        c.hline(px_c - 1, px_c + 1, 23, ku[3])
        c.hline(px_c - 1, px_c + 1, 24, ku[2])
        c.set(px_c, 25, st[4])

    # Overhead clear-floor crossbar beam (y=2..8, x=6..57) with 3px 3/4 top flange
    c.rect(6, 2, 57, 8, nv[0])
    c.hline(7, 56, 3, bl[4])
    c.hline(7, 56, 4, bl[3])
    c.hline(7, 56, 5, bl[5])  # crisp 1px front top edge
    c.hline(7, 56, 6, bl[1])  # under-flange shadow
    c.hline(7, 56, 7, bl[2])  # front beam face
    # Padded yellow/black overhead roof-stop limit bar hanging under crossbar
    c.hline(16, 47, 9, ku[1])
    for x in range(18, 46, 4):
        c.set(x, 9, yl[4])
        c.set(x + 1, 9, yl[3])
    c.set(17, 8, st[3])
    c.set(46, 8, st[3])

    # Left and Right heavy cobalt-blue H-columns (x=6..14 and x=49..57)
    for col_x, inner_side in ((6, 1), (49, -1)):
        c.rect(col_x, 3, col_x + 8, 42, nv[0])
        # 3px 3/4 column top cap
        c.rect(col_x + 1, 2, col_x + 7, 4, bl[4])
        c.hline(col_x + 1, col_x + 7, 4, bl[5])
        # Column vertical H-channel & shading
        c.vline(col_x + 1, 5, 41, bl[4])
        c.vline(col_x + 2, 5, 41, bl[3])
        c.vline(col_x + 3, 5, 41, ku[1])  # recessed hydraulic track
        c.vline(col_x + 4, 5, 41, st[4])  # gleaming hydraulic piston rod
        c.vline(col_x + 5, 5, 41, ku[2])
        c.vline(col_x + 6, 5, 41, bl[3])
        c.vline(col_x + 7, 5, 41, bl[2])
        # Safety lock ladder slots along column face
        for sy in range(10, 38, 4):
            c.set(col_x + 2, sy, nv[1])
        # Warning decal sticker at eye level
        c.rect(col_x + 1, 15, col_x + 2, 17, yl[4])
        c.set(col_x + 2, 16, rd[3])

    # Heavy blue sliding lift carriages on both columns (y=26..34)
    for cx0 in (5, 48):
        c.rect(cx0, 26, cx0 + 10, 34, nv[0])
        c.hline(cx0 + 1, cx0 + 9, 27, bl[4])
        c.hline(cx0 + 1, cx0 + 9, 28, bl[5])
        c.rect(cx0 + 1, 29, cx0 + 9, 33, bl[3])
        c.vline(cx0 + 8, 29, 33, bl[2])
        # Hinge pins
        c.set(cx0 + 2, 31, st[5])
        c.set(cx0 + 8, 31, st[5])

    # Front safety-yellow telescoping swing arms (lower & brighter for 3/4 foreground depth)
    # Left-front arm
    for i in range(14):
        ax = 15 + i
        ay = 32 + (i // 4)
        c.set(ax, ay - 1, yl[0])
        c.set(ax, ay, yl[5])
        c.set(ax, ay + 1, yl[3])
        c.set(ax, ay + 2, yl[1])
    # Telescoping inner steel tube + round rubber lift pad
    c.hline(26, 29, 35, st[4])
    c.rect(28, 33, 31, 36, ku[0])
    c.hline(29, 30, 33, ku[4])
    c.hline(29, 30, 34, yl[4])

    # Right-front arm
    for i in range(14):
        ax = 48 - i
        ay = 32 + (i // 4)
        c.set(ax, ay - 1, yl[0])
        c.set(ax, ay, yl[5])
        c.set(ax, ay + 1, yl[3])
        c.set(ax, ay + 2, yl[1])
    c.hline(34, 37, 35, st[4])
    c.rect(32, 33, 35, 36, ku[0])
    c.hline(33, 34, 33, ku[4])
    c.hline(33, 34, 34, yl[4])

    # Right-side hydraulic motor reservoir & push-button control box (x=57..62, y=13..32)
    # Upper black electric motor cylinder
    c.rect(58, 12, 61, 18, ku[0])
    c.hline(59, 60, 13, ku[3])
    c.vline(59, 14, 17, ku[2])
    c.vline(60, 14, 17, ku[1])
    # Control switch box (3px 3/4 top + green UP / red E-STOP buttons)
    c.rect(57, 18, 62, 25, st[0])
    c.hline(58, 61, 19, st[5])
    c.hline(58, 61, 20, st[4])
    c.rect(58, 21, 61, 24, st[3])
    c.set(59, 21, gr[4])  # UP button
    c.set(59, 23, rd[3])  # E-STOP button
    c.set(60, 22, yl[4])  # Lock release lever
    # Hydraulic fluid reservoir cylinder below
    c.rect(58, 25, 61, 33, st[0])
    c.vline(59, 26, 32, st[5])
    c.vline(60, 26, 32, st[3])
    # Black braided hydraulic hose looping into column
    c.line(58, 33, 56, 36, ku[1])

    return c.save("mo2k-c19-car-lift-2post")


# ---------------------------------------------------------------------------
# 2. mo2k-c19-tire-changer-mc (3x2 = 48x32, FormClass A)
#    Red-and-charcoal tire-changing machine clamping a gleaming alloy rim
#    beside a digital spin wheel-balancer with curved protective hood
# ---------------------------------------------------------------------------
def gen_tire_changer_mc() -> Path:
    c = Canvas(48, 32)
    rd = PAL["red"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    gr = PAL["green"]
    wh = PAL["white"]
    asph = PAL["asphalt"]

    # Ground contact shadow across both machines
    c.rect(3, 28, 24, 30, asph[0])
    c.rect(26, 28, 45, 30, asph[0])

    # === LEFT: Automatic Tire-Changer Machine (x=2..24) ===
    # Main heavy red steel cabinet (strictly vertical walls x=3..21, y=12..29)
    # 6px 3/4 top plane (y=12..17) + 1px front edge (y=18) + 1px eave shadow (y=19)
    c.rect(3, 12, 21, 29, rd[0])
    c.rect(4, 13, 20, 17, st[2])   # steel top turntable deck
    c.hline(4, 20, 13, rd[4])      # red rear top border
    c.vline(4, 13, 17, rd[4])
    c.vline(20, 13, 17, rd[3])
    c.hline(4, 20, 18, rd[5])      # 1px crisp front highlight edge
    c.hline(4, 20, 19, rd[1])      # 1px under-lip eave shadow
    # Front vertical steel body (y=20..28)
    c.rect(4, 20, 20, 28, rd[3])
    c.vline(19, 20, 28, rd[2])
    c.vline(20, 20, 28, rd[1])
    # Louvered motor vents on left front + pedal bay at bottom
    for vy in (21, 23):
        c.hline(5, 9, vy, rd[1])
    c.rect(6, 25, 17, 28, ku[0])
    c.rect(7, 26, 16, 28, ku[1])
    # 3 foot pedals (clamp, bead-breaker, spin)
    for px_p in (8, 11, 14):
        c.rect(px_p, 27, px_p + 1, 28, st[5])

    # Side pneumatic bead-breaker shovel blade on right of cabinet (x=22..24, y=18..26)
    c.rect(22, 18, 23, 26, ku[1])
    c.vline(23, 20, 25, ku[3])
    c.set(24, 22, ku[2])
    c.set(24, 23, ku[2])

    # Horizontal clamped car tire + gleaming alloy rim on top turntable (3/4 ellipse)
    c.ellipse_fill(13.0, 14.2, 7.0, 3.6, ku[0])
    c.ellipse_fill(13.0, 13.9, 6.4, 3.1, ku[2])
    c.ellipse_fill(12.8, 13.7, 5.4, 2.5, ku[3])  # tire sidewall highlight
    # Gleaming 5-spoke silver alloy rim clamped inside tire
    c.ellipse_fill(13.0, 13.9, 3.8, 1.9, st[2])
    c.ellipse_fill(13.0, 13.8, 3.2, 1.5, st[5])
    c.set(13, 14, ku[1])  # center lug bore
    c.set(11, 14, st[6])
    c.set(15, 14, st[6])
    c.set(13, 13, st[6])
    # 4 clamping jaws gripping rim
    for jx, jy in ((7, 14), (19, 14), (13, 11), (13, 17)):
        c.set(jx, jy, st[4])

    # Rear-left charcoal tower column & swing-arm duckhead mounting shaft (x=4..15, y=2..13)
    c.rect(4, 2, 7, 13, ku[0])
    c.rect(5, 2, 6, 4, ku[4])      # 3px 3/4 column top cap
    c.vline(5, 5, 12, ku[3])
    c.vline(6, 5, 12, ku[2])
    # Pressure gauge on column
    c.rect(2, 6, 3, 8, st[4])
    c.set(2, 7, wh[6])
    # Horizontal swing arm + vertical chrome hex duckhead bar touching rim
    c.rect(7, 4, 14, 6, ku[1])
    c.hline(7, 13, 4, ku[4])
    c.vline(13, 3, 11, st[5])
    c.vline(14, 3, 11, st[2])
    c.set(13, 2, rd[4])            # locking knob on hex shaft
    c.rect(12, 11, 14, 12, yl[4])  # yellow plastic rim-guard duckhead

    # === RIGHT: Digital Spin Wheel-Balancer (x=26..46) ===
    # Lower red & charcoal balancer cabinet (x=26..39, y=13..29)
    # 6px 3/4 molded weight-tray top deck (y=13..18)
    c.rect(26, 13, 39, 29, ku[0])
    c.rect(27, 14, 38, 18, ku[3])  # 3/4 molded tray deck
    # Moulded pockets with clip-on wheel weights
    c.rect(28, 15, 31, 17, ku[1])
    c.set(29, 16, st[5])
    c.set(30, 16, st[4])
    c.rect(33, 15, 37, 17, ku[1])
    c.set(34, 16, st[5])
    c.set(36, 16, yl[4])
    c.hline(27, 38, 19, rd[5])     # 1px crisp front edge
    c.hline(27, 38, 20, rd[1])     # 1px eave shadow
    # Front cabinet body (y=21..28)
    c.rect(27, 21, 38, 28, rd[3])
    c.vline(38, 21, 28, rd[2])
    # White/charcoal brand stripe & calibration keypad
    c.rect(28, 22, 36, 24, ku[1])
    c.set(29, 23, wh[5])
    c.set(31, 23, wh[5])
    c.set(34, 23, yl[4])

    # Raised digital LED telemetry display pod on stalk (x=28..37, y=3..13)
    c.vline(32, 11, 14, st[3])
    c.vline(33, 11, 14, st[1])
    c.rect(28, 3, 37, 11, ku[0])
    c.rect(29, 3, 36, 5, ku[4])    # 3px 3/4 top hood of display pod
    c.rect(29, 6, 36, 10, ku[1])   # dark LED screen face
    # Glowing green "00" balanced readout & red/amber phase arrows
    c.set(30, 7, gr[4])
    c.set(30, 8, gr[4])
    c.set(32, 7, rd[4])
    c.set(34, 7, gr[5])
    c.set(35, 8, gr[4])
    c.hline(30, 35, 9, yl[4])

    # Right spindle shaft + wheel being balanced under curved charcoal safety hood (x=39..46)
    # Wheel mounted vertically on right spindle (y=16..27)
    c.rect(40, 16, 44, 27, ku[0])
    c.rect(41, 16, 43, 27, ku[2])
    c.vline(41, 17, 26, ku[3])     # tire tread face
    c.rect(43, 19, 44, 24, st[5])  # outer alloy wheel hub + wingnut cone
    c.set(45, 21, rd[4])           # red quick-release clamping wingnut
    # Curved 3/4 protective safety hood arching over the top of the spinning wheel (x=39..46, y=10..18)
    c.rect(39, 10, 45, 16, ku[0])
    c.rect(40, 11, 44, 13, ku[4])  # sunlit 3/4 curved top of safety hood
    c.hline(40, 45, 14, ku[3])
    c.hline(40, 45, 15, ku[2])
    c.vline(45, 12, 17, ku[1])

    return c.save("mo2k-c19-tire-changer-mc")


# ---------------------------------------------------------------------------
# 3. mo2k-c19-tire-rack-stack (3x3 = 48x48, FormClass A)
#    Yellow-and-black 2-tier heavy steel garage tire rack with 6px 3/4 top shelf
#    deck (horizontal spare tire stack + promo boxes) and two tightly packed
#    rows of vertical treaded rubber tires with crisp white/blue size stickers
# ---------------------------------------------------------------------------
def gen_tire_rack_stack() -> Path:
    c = Canvas(48, 48)
    yl = PAL["yellow"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    wh = PAL["white"]
    bl = PAL["blue"]
    rd = PAL["red"]
    asph = PAL["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 45, 46, asph[0])
    c.set(46, 45, asph[0])

    # Strictly rectangular outer steel frame (x=3..44, y=4..45) - FormClass A
    c.rect(3, 4, 44, 45, ku[0])

    # === 6px 3/4 Top Shelf Deck (y=4..9) + 1px front beam (y=10) + 1px shadow (y=11) ===
    c.rect(4, 5, 43, 9, ku[3])     # charcoal steel top deck plate
    c.hline(4, 43, 4, yl[3])       # rear yellow frame rail
    c.vline(4, 4, 9, yl[4])        # left top rail
    c.vline(43, 4, 9, yl[3])       # right top rail
    for gx in range(8, 42, 6):
        c.vline(gx, 5, 9, ku[2])   # steel deck ribs
    c.hline(4, 43, 10, yl[5])      # 1px crisp front highlight beam
    c.hline(4, 43, 11, yl[1])      # front beam lower bevel
    c.hline(5, 42, 12, ku[0])      # 1px deep eave shadow under top deck

    # Props on 3/4 top deck: horizontal stacked performance tires (left) + brake/tube cartons (right)
    # Stacked flat tire pair on top-left (x=7..21, y=2..9) with elliptical 3/4 alloy/rubber cap
    c.ellipse_fill(14.0, 6.5, 6.8, 2.8, ku[0])
    c.ellipse_fill(14.0, 5.2, 6.8, 2.8, ku[1])
    c.ellipse_fill(14.0, 4.3, 6.5, 2.6, ku[3])
    c.ellipse_fill(14.0, 4.2, 3.6, 1.4, st[4])  # alloy rim inside horizontal tire
    c.set(13, 4, st[6])
    c.set(15, 4, st[5])
    # Tire valve/parts cartons on top-right (x=25..40, y=3..8)
    c.rect(25, 3, 33, 8, rd[0])
    c.rect(26, 3, 32, 5, rd[4])    # 3px 3/4 box top
    c.hline(26, 32, 5, rd[5])
    c.rect(26, 6, 32, 8, rd[2])
    c.hline(27, 31, 7, wh[5])
    c.rect(34, 4, 41, 8, bl[0])
    c.rect(35, 4, 40, 5, bl[4])
    c.rect(35, 6, 40, 8, bl[2])
    c.set(37, 7, yl[4])

    # Left and Right heavy safety-yellow vertical upright columns (x=3..5 and x=42..44)
    for lx, shade_hi, shade_lo in ((3, yl[4], yl[3]), (42, yl[3], yl[2])):
        c.vline(lx, 4, 45, yl[0])
        c.vline(lx + 1, 5, 44, shade_hi)
        c.vline(lx + 2, 5, 44, shade_lo)
        # Teardrop pallet-rack punch slots
        for py in range(13, 43, 4):
            c.set(lx + 1, py, yl[1])
        # Bolted steel footplates
        c.rect(lx - 1 if lx == 3 else lx, 44, lx + 3 if lx == 3 else lx + 3, 45, st[3])

    # Helper to draw a row of 6 chunky vertical treaded rubber tires inside a rack bay
    def draw_tire_row(y_top: int, y_bot: int, sticker_mask: tuple[int, ...]) -> None:
        c.rect(6, y_top, 41, y_bot, ku[0])  # deep dark bay interior
        # 6 tightly packed vertical car tires (each 6px wide: x = 6 + idx*6 .. 11 + idx*6)
        for idx in range(6):
            tx = 6 + idx * 6
            # Rounded tire crown & shoulders
            c.rect(tx, y_top + 1, tx + 5, y_bot, ku[0])
            c.rect(tx + 1, y_top, tx + 4, y_bot, ku[1])
            # Tire rubber tread surface (3/4 top crown brighter, lower front darker)
            for ty in range(y_top + 1, y_bot):
                base = ku[3] if ty < y_top + 4 else (ku[2] if ty < y_bot - 3 else ku[1])
                c.hline(tx + 1, tx + 4, ty, base)
                # Carved directional tread sipes & center groove
                if (ty + idx) % 2 == 0:
                    c.set(tx + 1, ty, ku[4] if ty < y_top + 5 else ku[3])
                    c.set(tx + 3, ty, ku[1])
                else:
                    c.set(tx + 2, ty, ku[0])
                    c.set(tx + 4, ty, ku[3] if ty < y_top + 5 else ku[2])
            # Crisp white factory size-label sticker wrapped around tire tread
            if idx in sticker_mask:
                sy = y_top + 5 + (idx % 2)
                c.rect(tx + 1, sy, tx + 4, sy + 4, wh[5])
                c.hline(tx + 1, tx + 4, sy, bl[3] if idx % 2 == 0 else rd[3])  # brand header stripe
                c.set(tx + 2, sy + 2, ku[2])  # printed size barcode text
                c.set(tx + 3, sy + 3, ku[2])

    # === Tier 1 (Upper Bay: y=13..26) ===
    draw_tire_row(13, 26, (0, 1, 3, 4, 5))
    # Middle horizontal yellow load beam (y=27..29)
    c.hline(6, 41, 27, yl[5])
    c.hline(6, 41, 28, yl[3])
    c.hline(6, 41, 29, ku[0])

    # === Tier 2 (Lower Bay: y=30..42) ===
    draw_tire_row(30, 42, (0, 2, 3, 5))
    # Bottom horizontal yellow safety load beam (y=42..44)
    c.hline(6, 41, 42, yl[4])
    c.hline(6, 41, 43, yl[2])
    c.hline(6, 41, 44, ku[0])

    return c.save("mo2k-c19-tire-rack-stack")


# ---------------------------------------------------------------------------
# 4. mo2k-c19-engine-hoist-cr (2x3 = 32x48, FormClass C)
#    Bright-red wheeled hydraulic folding shop crane ("cherry picker")
#    suspending a detailed metallic-silver V6 engine block on steel chains
# ---------------------------------------------------------------------------
def gen_engine_hoist_cr() -> Path:
    c = Canvas(32, 48)
    rd = PAL["red"]
    st = PAL["steel"]
    ku = PAL["kuro"]
    yl = PAL["yellow"]
    ch = PAL["cha"]
    asph = PAL["asphalt"]

    # Ground contact shadows: rear/front outrigger legs + distinct drop shadow under suspended V6 engine!
    c.line(6, 40, 28, 37, asph[0])
    c.line(6, 45, 29, 45, asph[0])
    c.ellipse_fill(21.0, 41.5, 5.5, 2.0, asph[0])  # V6 engine drop shadow on open garage floor

    # === Rear Outrigger Leg (higher & darker for FormClass C 3/4 depth: y=35..39) ===
    c.line(7, 38, 26, 35, rd[0])
    c.line(7, 39, 26, 36, rd[2])
    c.line(7, 40, 26, 37, rd[1])
    # Rear caster wheel at x=26..28, y=35..38
    c.rect(26, 35, 28, 38, ku[1])
    c.set(27, 36, st[4])

    # Rear-left caster under mast base
    c.rect(3, 39, 5, 42, ku[1])
    c.set(4, 40, st[3])

    # === Left Vertical Mast & Diagonal Gusset Strut (x=4..10, y=7..43) ===
    # Diagonal support brace
    c.line(8, 28, 13, 41, rd[0])
    c.line(7, 28, 12, 41, rd[3])
    # Main vertical tubular mast (5px cylindrical/box tube)
    c.rect(4, 7, 8, 43, rd[0])
    c.vline(5, 8, 42, rd[4])
    c.vline(6, 8, 42, rd[3])
    c.vline(7, 8, 42, rd[2])

    # Long-ram vertical hydraulic jack cylinder (x=9..12, y=15..29) + gleaming chrome piston rod
    c.vline(10, 9, 15, st[6])      # chrome piston rod pushing boom
    c.vline(11, 9, 15, st[3])
    c.rect(9, 15, 12, 29, rd[0])
    c.vline(10, 16, 28, rd[5])
    c.vline(11, 16, 28, rd[3])
    # Manual jack pump handle sticking out left (x=1..4, y=18..25)
    c.line(4, 23, 1, 17, st[4])
    c.rect(1, 16, 2, 18, ku[2])    # black rubber grip

    # === Overhead Cantilever Telescoping Boom Arm (x=3..27, y=3..9) ===
    for bx in range(4, 21):
        by = 7 - ((bx - 4) // 5)
        c.set(bx, by - 1, rd[0])
        c.set(bx, by, rd[5])       # 3/4 sunlit top face of boom
        c.set(bx, by + 1, rd[3])
        c.set(bx, by + 2, rd[2])
        c.set(bx, by + 3, rd[0])
    # Silver inner telescoping extension bar (2-TON position pins) + end shackle
    c.rect(20, 4, 26, 7, st[1])
    c.hline(20, 25, 4, st[6])
    c.hline(20, 25, 5, st[4])
    c.set(17, 5, st[5])            # tonnage pin
    c.set(19, 5, st[5])
    # Swivel safety hook (x=22..23, y=8..11)
    c.rect(22, 8, 23, 10, yl[4])
    c.set(22, 11, st[5])

    # === Twin Steel Load Chains + Leveler Bar (y=11..18) ===
    c.hline(17, 26, 12, rd[3])     # engine leveler crossbar
    c.set(21, 11, st[5])
    for i in range(6):
        col_l = st[5] if i % 2 == 0 else st[2]
        c.set(18 - (i // 3), 13 + i, col_l)
        c.set(25 + (i // 3), 13 + i, col_l)

    # === Suspended Metallic-Silver V6 Car Engine Block (x=13..29, y=18..36) ===
    # Engine outer silhouette
    c.rect(14, 19, 28, 34, ku[0])
    c.rect(16, 34, 26, 36, ku[0])  # lower oil sump pan

    # 3/4 Top: Angled V6 twin cylinder banks + ribbed silver intake plenum (y=18..24)
    # Left V-bank red/black coil cover
    c.rect(14, 19, 17, 23, rd[2])
    c.hline(14, 17, 19, rd[4])
    # Right V-bank coil cover
    c.rect(25, 19, 28, 23, rd[2])
    c.hline(25, 28, 19, rd[4])
    # Center cast-aluminium intake manifold plenum with 3/4 runner ribs
    c.rect(18, 18, 24, 24, st[4])
    c.hline(18, 24, 18, st[6])
    for rx in (19, 21, 23):
        c.vline(rx, 19, 23, st[2])
    c.set(16, 20, yl[4])           # yellow oil filler cap!

    # Engine front timing cover, pulleys, serpentine belt, & bronze exhaust headers (y=24..34)
    c.rect(15, 24, 27, 33, st[3])
    c.vline(15, 24, 32, st[5])     # sunlit left cast aluminum block edge
    c.vline(27, 24, 32, st[2])
    # Exhaust header pipes on side (warm heat-cycled bronze/cha)
    c.vline(14, 25, 31, ch[4])
    c.vline(28, 25, 31, ch[3])
    # Alternator on upper-left & A/C compressor on lower-right
    c.rect(16, 25, 18, 27, st[5])
    c.set(17, 26, ku[2])           # alternator pulley
    c.rect(24, 25, 26, 27, st[4])
    c.set(25, 26, ku[2])           # camshaft/idler pulley
    # Center main harmonic crankshaft pulley + black serpentine belt loop
    c.rect(20, 29, 22, 32, ku[1])
    c.set(21, 30, st[5])
    c.line(17, 27, 20, 30, ku[1])  # serpentine belt
    c.line(25, 27, 22, 30, ku[1])
    c.hline(18, 24, 26, ku[1])
    # Dark stamped-steel lower oil pan sump (y=34..36)
    c.rect(17, 34, 25, 35, ku[2])
    c.set(21, 35, yl[3])           # brass oil drain plug bolt

    # === Front Outrigger Leg (lower & brighter foreground 3/4 depth: y=41..45) ===
    c.rect(5, 42, 27, 45, rd[0])
    c.hline(6, 26, 42, rd[5])      # 3/4 sunlit top face of front leg tube
    c.hline(6, 26, 43, rd[3])
    c.hline(6, 26, 44, rd[2])
    # Front-left & front-right swivel steel caster wheels
    for wx in (6, 26):
        c.rect(wx, 44, wx + 2, 46, ku[0])
        c.set(wx + 1, 45, ku[3])
        c.set(wx + 1, 44, st[5])

    return c.save("mo2k-c19-engine-hoist-cr")


# ---------------------------------------------------------------------------
# 5. mo2k-c19-oil-drain-cart (2x2 = 32x32, FormClass C)
#    Rolling red waste-oil catch funnel tank (6px elliptical catch bowl +
#    cylindrical tank) beside golden synthetic motor-oil jugs & wrench tray
# ---------------------------------------------------------------------------
def gen_oil_drain_cart() -> Path:
    c = Canvas(32, 32)
    rd = PAL["red"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    bl = PAL["blue"]
    wh = PAL["white"]
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # Ground shadows under drain tank & wrench tray
    c.ellipse_fill(10.0, 29.0, 6.8, 2.0, asph[0])
    c.rect(17, 28, 30, 30, asph[0])

    # === LEFT: Rolling Red Waste-Oil Catch Funnel Tank (x=2..16) ===
    # Cylindrical red steel reservoir tank (x=4..15, y=13..28)
    c.rect(4, 15, 15, 28, rd[0])
    # Cylindrical vertical shading across tank body
    for tx, col in (
        (5, rd[3]),
        (6, rd[5]),
        (7, rd[4]),
        (8, rd[3]),
        (9, rd[3]),
        (10, rd[2]),
        (11, rd[2]),
        (12, rd[1]),
        (13, rd[1]),
        (14, rd[0]),
    ):
        c.vline(tx, 15, 27, col)
    # 4px curved 3/4 elliptical top dome of tank (y=12..16)
    c.ellipse_fill(9.5, 14.5, 5.6, 2.4, rd[0])
    c.ellipse_fill(9.5, 14.3, 4.8, 1.8, rd[4])
    c.hline(6, 11, 13, rd[5])
    # Tank horizontal weld rib & oil sight-glass level gauge on right
    c.hline(5, 14, 21, rd[1])
    c.vline(13, 17, 25, wh[4])
    c.vline(13, 20, 25, ink[0])    # dark used oil level inside sight tube!
    # Caster wheels under tank
    for wx in (5, 13):
        c.rect(wx, 28, wx + 1, 30, ku[1])
        c.set(wx, 28, st[4])

    # Telescoping steel drain pipe neck + brass ball valve + small mid tool tray (y=8..14)
    c.rect(8, 8, 11, 14, st[0])
    c.vline(9, 8, 14, st[5])
    c.vline(10, 8, 14, st[3])
    c.set(12, 11, yl[4])           # brass valve lever
    c.set(13, 11, rd[4])

    # Wide flared circular waste-oil catch funnel at top (x=2..16, y=1..8) - 7px 3/4 ellipse bowl!
    c.ellipse_fill(9.5, 5.2, 6.8, 3.0, ku[0])
    c.ellipse_fill(9.5, 4.5, 6.8, 2.8, rd[2])
    c.ellipse_fill(9.5, 4.3, 6.0, 2.3, ku[2])  # inner dark funnel wall
    c.ellipse_fill(9.5, 4.6, 4.5, 1.6, ku[1])  # perforated oil screen mesh
    c.ellipse_fill(9.5, 4.8, 2.2, 0.9, ink[0]) # glistening black waste oil drain hole
    c.set(8, 4, st[4])                         # glint on oil screen

    # === RIGHT: Oil-Filter Wrench Tray & Golden Synthetic Motor-Oil Jugs (x=17..30) ===
    # Low steel drip & tool tray on floor (x=17..30, y=22..29) with 4px 3/4 interior
    c.rect(17, 22, 30, 29, st[0])
    c.rect(18, 23, 29, 26, ku[2])  # dark oily tray bed
    c.hline(18, 29, 22, st[4])     # rear tray rim
    c.hline(18, 29, 27, st[5])     # front tray rim highlight
    c.hline(18, 29, 28, st[2])

    # Golden synthetic 5W-30 motor-oil jug #1 (rear-left of tray: x=18..23, y=12..24)
    c.rect(18, 14, 23, 24, og[0])
    c.rect(19, 14, 22, 16, yl[5])  # 3/4 jug shoulder
    c.rect(19, 17, 22, 23, yl[4])
    c.vline(22, 15, 23, og[3])     # molded handle side
    c.set(22, 17, ku[2])           # handle hole cutout
    c.set(22, 18, ku[2])
    c.rect(19, 12, 20, 13, rd[4])  # red screw cap!
    c.rect(19, 19, 21, 21, bl[3])  # blue synthetic brand label
    c.set(20, 20, wh[6])

    # Golden synthetic motor-oil jug #2 (front-right slightly offset: x=24..29, y=15..26)
    c.rect(24, 17, 29, 26, og[0])
    c.rect(25, 17, 28, 19, yl[5])
    c.rect(25, 20, 28, 25, yl[3])
    c.vline(25, 18, 25, yl[4])
    c.set(28, 20, ku[2])           # jug handle cutout
    c.set(28, 21, ku[2])
    c.rect(25, 15, 26, 16, rd[4])  # red cap
    c.rect(25, 22, 27, 24, rd[3])  # red racing oil label
    c.set(26, 23, wh[6])

    # Blue spin-on oil filter canister & chrome band wrench in foreground of tray
    c.rect(19, 24, 21, 26, bl[3])
    c.hline(19, 21, 24, st[5])     # silver filter gasket top
    c.line(22, 26, 26, 25, st[5])  # chrome filter wrench handle

    return c.save("mo2k-c19-oil-drain-cart")


# ---------------------------------------------------------------------------
# 6. mo2k-c19-obd-diag-cart (2x3 = 32x48, FormClass B)
#    Modern auto-shop rolling diagnostic computer cart:
#    - Upper flat-panel telemetry monitor: slim 1-2px bezel (FormClass B!)
#      displaying glowing cyan/green engine waveform & RPM bars
#    - Lower heavy steel diagnostic cart: deep 6px 3/4 keyboard/VCI deck,
#      red-and-charcoal drawers, & coiled OBD-II cable with red 16-pin plug
# ---------------------------------------------------------------------------
def gen_obd_diag_cart() -> Path:
    c = Canvas(32, 48)
    rd = PAL["red"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    tl = PAL["teal"]
    gr = PAL["green"]
    yl = PAL["yellow"]
    gl = PAL["glass"]
    wh = PAL["white"]
    asph = PAL["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 28, 46, asph[0])

    # === UPPER: Slim Widescreen Diagnostic LCD Monitor (x=6..24, y=3..15) ===
    # FormClass B: strictly 1-2px slim bezel (no chunky 5px CRT brick top!)
    c.rect(6, 3, 24, 15, ku[0])
    c.hline(7, 23, 3, ku[4])       # 1px slim top bezel highlight
    c.hline(7, 23, 4, ku[2])       # inner bezel frame
    c.vline(6, 4, 14, ku[3])
    c.vline(24, 4, 14, ku[2])
    c.hline(7, 23, 15, ku[2])
    # Dark backlit telemetry screen (x=8..22, y=5..13)
    c.rect(8, 5, 22, 13, gl[0])
    c.hline(8, 22, 6, gl[2])       # top UI status bar
    c.set(9, 5, tl[4])
    c.set(11, 5, wh[5])
    c.set(21, 5, gr[4])
    # Live glowing green/cyan engine O2/ignition oscilloscope waveform!
    wave = [(9, 10), (10, 10), (11, 8), (12, 11), (13, 7), (14, 10), (15, 10), (16, 8), (17, 11), (18, 7)]
    for wx, wy in wave:
        c.set(wx, wy, gr[5] if wy <= 8 else tl[4])
    # Right side RPM / Fuel-Trim telemetry bar gauges
    c.vline(20, 8, 12, yl[4])
    c.vline(21, 9, 12, gr[4])
    c.vline(22, 10, 12, rd[4])
    # Monitor neck post down to cart deck (x=14..16, y=16..19)
    c.rect(14, 16, 16, 19, st[1])
    c.vline(15, 16, 19, st[4])

    # === LOWER: Heavy Rolling Steel Diagnostic Cart (x=4..26, y=18..43) ===
    # Deep 6px 3/4 top keyboard/VCI tray deck (y=18..23) + 1px front rim (y=24) + 1px shadow (y=25)
    c.rect(4, 18, 26, 43, ku[0])
    # Brushed steel side push-handle rail on left (x=2..4, y=20..24)
    c.rect(2, 20, 4, 24, st[1])
    c.hline(2, 4, 20, st[5])
    c.vline(2, 21, 23, st[4])

    # 6px 3/4 top work deck
    c.rect(5, 19, 25, 23, ku[3])
    c.hline(5, 25, 18, rd[4])      # red rear lip
    c.vline(5, 18, 23, rd[4])
    c.vline(25, 18, 23, rd[3])
    # Compact rugged keyboard + red wireless OBD-II VCI module on top deck
    c.rect(7, 20, 17, 22, ku[1])
    for kx in range(8, 17, 2):
        c.set(kx, 21, st[4])
    c.rect(19, 20, 23, 22, rd[3])  # red VCI interface dongle
    c.set(20, 20, gr[5])           # link LED
    c.hline(5, 25, 24, rd[5])      # 1px crisp front highlight edge
    c.hline(5, 25, 25, ku[0])      # 1px under-deck shadow

    # Front vertical body: red corner pillars + 2 charcoal tool/lead drawers + lower printer bay
    c.vline(5, 26, 42, rd[4])
    c.vline(6, 26, 42, rd[3])
    c.vline(24, 26, 42, rd[3])
    c.vline(25, 26, 42, rd[2])

    # Drawer 1 (y=26..30) & Drawer 2 (y=31..35)
    for dy in (26, 31):
        c.rect(7, dy, 23, dy + 3, ku[2])
        c.hline(8, 22, dy + 1, st[5])  # chrome drawer pull bar
        c.hline(7, 23, dy + 4, ku[0])

    # Lower open shelf bay (y=36..41) housing silver battery tester / scope box
    c.rect(7, 36, 23, 41, ku[1])
    c.rect(9, 37, 19, 40, st[3])
    c.hline(9, 19, 37, st[5])
    c.set(11, 39, gr[4])
    c.set(13, 39, rd[4])
    # Bottom red base frame (y=42)
    c.hline(5, 25, 42, rd[3])

    # Coiled black OBD-II cable hanging on right side hook (x=27..30, y=22..36)
    c.set(27, 22, st[4])           # steel cable hook
    c.rect(27, 23, 29, 33, ku[1])
    c.vline(28, 24, 32, ku[3])     # cable loop highlight
    c.set(28, 28, asph[0])         # hollow inside loop
    # Signature red/orange 16-pin OBD-II trapezoid plug dangling at bottom
    c.rect(27, 34, 30, 36, rd[4])
    c.hline(28, 29, 36, yl[4])     # gold pins

    # 4 swivel caster wheels (y=43..46)
    for wx in (6, 23):
        c.rect(wx, 43, wx + 2, 46, ku[0])
        c.set(wx + 1, 44, st[4])
        c.set(wx + 1, 45, ku[2])

    return c.save("mo2k-c19-obd-diag-cart")


# ---------------------------------------------------------------------------
# 7. mo2k-c19-paint-booth-gun (2x3 = 32x48, FormClass C)
#    Auto body-shop wheeled telescoping triple-bank infrared paint-curing lamp
#    radiating warm crimson-orange-gold shortwave quartz heat glow
# ---------------------------------------------------------------------------
def gen_paint_booth_gun() -> Path:
    c = Canvas(32, 48)
    rd = PAL["red"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    ku = PAL["kuro"]
    gr = PAL["green"]
    asph = PAL["asphalt"]

    # Ground contact shadow + warm orange floor bounce glow in front of IR lamps
    c.line(5, 40, 25, 38, asph[0])
    c.rect(4, 44, 27, 46, asph[0])

    # === Low U-Shaped Open Wheeled Base Frame (FormClass C front/rear depth offset) ===
    # Rear leg (y=37..40, darker steel)
    c.rect(6, 38, 24, 39, st[0])
    c.hline(7, 23, 38, st[3])
    c.rect(23, 37, 25, 40, ku[1])  # rear caster wheel
    c.set(24, 38, st[4])
    # Crossbar connecting rear & front legs on left under mast
    c.line(6, 38, 6, 43, st[3])
    c.line(7, 38, 7, 43, st[2])

    # === Left Telescoping Chrome/Red Mast & Digital Timer Box (x=4..10, y=6..43) ===
    c.rect(5, 16, 8, 42, rd[0])
    c.vline(6, 17, 41, rd[4])
    c.vline(7, 17, 41, rd[2])
    # Upper chrome telescoping inner mast (y=5..16)
    c.rect(6, 5, 8, 16, st[1])
    c.vline(6, 5, 16, st[6])
    c.vline(7, 5, 16, st[3])
    # Digital timer & intensity control box mounted mid-mast (x=3..8, y=24..31)
    c.rect(3, 24, 8, 31, ku[0])
    c.hline(4, 7, 24, ku[4])       # 3/4 box top
    c.rect(4, 25, 7, 30, ku[2])
    c.hline(4, 6, 26, gr[4])       # glowing green digital timer "15"
    c.set(5, 28, rd[4])            # power switch
    c.set(6, 28, yl[4])            # dial

    # Articulated overhead cantilever support arm (x=7..19, y=3..7)
    c.rect(7, 3, 19, 5, st[0])
    c.hline(8, 18, 4, st[5])
    c.set(19, 5, rd[4])            # pivot locking knob

    # === Triple-Bank Shortwave Infrared Curing Cassettes (x=11..29, y=6..33) ===
    # Vertical side yoke frame holding the 3 pivoting lamp banks
    c.vline(11, 8, 31, ku[2])
    c.vline(12, 8, 31, st[4])

    # Three stacked horizontal red/aluminium IR lamp hoods (y0 = 7, 16, 25)
    for idx, y0 in enumerate((7, 16, 25)):
        c.rect(12, y0, 29, y0 + 7, rd[0])
        # 2-3px 3/4 top anodized-red & vented aluminium reflector hood
        c.hline(13, 28, y0, rd[4] if idx == 0 else rd[3])
        if idx == 0:
            # Topmost cassette gets full 3px 3/4 top plane with cooling louvers
            c.hline(13, 28, y0 - 1, rd[0])
            c.hline(13, 28, y0, rd[4])
            c.hline(13, 28, y0 + 1, rd[5])
            for vx in range(15, 27, 3):
                c.set(vx, y0, ku[1])
        else:
            c.hline(13, 28, y0 + 1, rd[5])
        # Recessed radiant quartz emitter cavity (y0+2 .. y0+6)
        c.rect(13, y0 + 2, 28, y0 + 6, rd[2])
        c.rect(14, y0 + 2, 27, y0 + 6, og[2])  # deep orange gold reflector dish
        c.hline(14, 27, y0 + 3, og[4])         # glowing infrared halo
        c.hline(15, 26, y0 + 4, yl[5])         # white-hot quartz halogen IR tube!
        c.hline(14, 27, y0 + 5, og[3])
        # Vertical protective chrome safety wire grille bars across lamp face
        for gx in (16, 19, 22, 25):
            c.vline(gx, y0 + 2, y0 + 6, rd[1])
            c.set(gx, y0 + 4, og[4])           # heat glow bleeding over thin wire

    # Coiled black power cord looping from cassette bank to control box
    c.line(11, 21, 8, 25, ku[1])

    # Front leg of U-base (foreground 3/4 depth: y=42..45)
    c.rect(5, 42, 25, 44, st[0])
    c.hline(6, 24, 42, st[5])
    c.hline(6, 24, 43, st[3])
    for wx in (5, 24):
        c.rect(wx, 44, wx + 2, 46, ku[0])
        c.set(wx + 1, 44, rd[3])   # red wheel brake lock pedal
        c.set(wx + 1, 45, ku[3])

    return c.save("mo2k-c19-paint-booth-gun")


# ---------------------------------------------------------------------------
# 8. mo2k-c19-garage-workbench (3x2 = 48x32, FormClass A)
#    Gritty mechanic's red steel garage workbench (deep 8px 3/4 worktop)
#    topped with a red solvent parts-washer tub, pneumatic impact gun,
#    spark plugs, bench vise, and coiled yellow air hose
# ---------------------------------------------------------------------------
def gen_garage_workbench() -> Path:
    c = Canvas(48, 32)
    rd = PAL["red"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    tl = PAL["teal"]
    bl = PAL["blue"]
    wh = PAL["white"]
    asph = PAL["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 46, 30, asph[0])

    # === Main Workbench Body (strictly vertical walls x=3..44, y=8..29) - FormClass A ===
    c.rect(3, 8, 44, 29, ku[0])

    # Deep 8px 3/4 heavy brushed-steel worktop slab (y=8..15) + 1px front bullnose (y=16) + 1px shadow (y=17)
    c.rect(4, 9, 43, 15, st[3])
    c.hline(4, 43, 8, st[2])       # rear backsplash curb
    c.hline(4, 43, 9, st[4])       # sunlit rear-top bevel
    # Gritty mechanic oil stain & brushed steel texture on worktop
    c.rect(22, 11, 26, 13, asph[2])
    c.set(24, 12, asph[1])
    c.hline(28, 35, 10, st[4])
    c.hline(4, 43, 16, st[5])      # 1px crisp front steel bullnose edge
    c.hline(4, 43, 17, ku[0])      # 1px deep under-top eave shadow

    # === Front Vertical Base (y=18..29): Red Tool-Chest Drawers (left) + Open Shelf Bay (right) ===
    c.rect(4, 18, 43, 28, rd[3])
    c.vline(4, 18, 29, rd[4])
    c.vline(23, 18, 28, rd[2])     # center divider post
    c.vline(43, 18, 29, rd[2])

    # Left bank: 3 stacked mechanic tool drawers (x=5..22, y=18..27)
    for dy in (18, 21, 24):
        c.rect(5, dy, 22, dy + 2, rd[2])
        c.hline(6, 21, dy + 1, st[5])  # full-width aluminum drawer pull trim
        c.hline(5, 22, dy + 2, rd[0])
    # Gritty grease smudge near middle drawer pull
    c.set(13, 22, rd[1])
    c.set(14, 22, rd[1])

    # Right bank: Recessed dark lower storage shelf (x=24..42, y=18..27)
    c.rect(24, 18, 42, 26, ku[1])
    c.hline(24, 42, 27, rd[3])     # lower red shelf lip
    # Grey socket case + blue aerosol brake-cleaner can + orange oil bottle inside shelf
    c.rect(26, 22, 33, 26, st[2])
    c.hline(26, 33, 22, st[4])
    c.set(29, 24, rd[4])
    c.rect(35, 20, 37, 26, bl[3])  # brake cleaner spray can
    c.set(36, 19, wh[6])
    c.rect(39, 21, 41, 26, yl[3])

    # 4 sturdy steel bench feet (y=28..29)
    for fx in (4, 22, 42):
        c.rect(fx, 28, fx + 1, 29, ku[2])
    c.rect(6, 28, 21, 29, asph[0]) # recessed toe-kick shadow
    c.rect(24, 28, 41, 29, asph[0])

    # === TOP PROPS ON 3/4 WORKTOP ===
    # 1. Left: Red Solvent Parts-Washer Tub with propped-open lid (x=5..19, y=1..14)
    # Angled open red lid at back (y=1..6)
    c.rect(5, 1, 19, 6, rd[0])
    c.rect(6, 2, 18, 5, rd[3])
    c.hline(6, 18, 2, rd[5])
    c.rect(8, 3, 16, 5, rd[2])     # stamped inner lid panel
    c.line(18, 3, 18, 8, st[4])    # fusible-link safety stay rod
    # 3/4 Open tub interior with blue-green degreaser solvent & metal gear soaking (y=6..11)
    c.rect(5, 6, 19, 14, rd[0])
    c.rect(6, 7, 18, 10, tl[2])    # degreaser solvent bath
    c.hline(7, 14, 8, tl[4])       # solvent liquid glint
    c.rect(13, 8, 16, 10, st[4])   # soaking transmission gear part
    # Flexible gooseneck solvent spigot arching over tub
    c.line(8, 6, 10, 5, st[5])
    c.set(11, 6, st[4])
    # Tub front face sitting on benchtop (y=11..14)
    c.hline(6, 18, 11, rd[5])
    c.rect(6, 12, 18, 13, rd[3])
    c.set(9, 12, yl[4])            # warning badge on tub front

    # 2. Center: Pneumatic Air Impact Wrench Gun + 3 Spark Plugs + Red Shop Rag (x=21..33, y=8..15)
    # Pneumatic impact gun lying in 3/4 view (x=22..28, y=9..14)
    c.rect(22, 10, 26, 12, ku[1])  # black composite motor body
    c.rect(26, 10, 28, 11, st[5])  # silver hammer case & 1/2" anvil nose
    c.set(29, 10, ku[2])           # black impact socket
    c.rect(23, 12, 24, 14, ku[2])  # pistol grip handle
    # Three ceramic & steel spark plugs laid neatly (x=29..33, y=12..14)
    for sx in (29, 31, 33):
        c.set(sx, 12, st[4])
        c.set(sx, 13, wh[6])
        c.set(sx, 14, st[2])
    # Red mechanic shop rag draped near front edge
    c.rect(20, 13, 22, 15, rd[4])
    c.set(21, 16, rd[3])

    # 3. Right: Cobalt-Blue Bench Vise + Coiled Bright-Yellow Pneumatic Air Hose (x=35..46)
    # Heavy blue cast-iron bench vise clamped at front-right corner (x=35..39, y=10..16)
    c.rect(35, 10, 39, 15, bl[1])
    c.hline(35, 39, 10, st[5])     # hardened steel vise jaws
    c.hline(35, 39, 12, bl[4])
    c.vline(37, 13, 17, st[4])     # vise lead screw T-handle overhanging front!
    c.hline(36, 38, 17, st[5])

    # Coiled bright-yellow air hose hanging over right edge of workbench (x=40..46, y=9..23)
    c.line(23, 14, 39, 14, yl[3])  # air hose running from impact gun to coil!
    c.ellipse_fill(43.2, 16.5, 2.8, 5.2, yl[0])
    c.ellipse_fill(43.2, 16.5, 2.1, 4.3, yl[4])
    c.ellipse_fill(43.2, 16.5, 1.0, 2.6, rd[2])  # bench side visible through hose coil center
    c.vline(42, 13, 20, yl[5])
    c.set(41, 10, st[5])           # brass air quick-coupler

    return c.save("mo2k-c19-garage-workbench")


# ---------------------------------------------------------------------------
# 9. mo2k-c19-car-battery-chg (2x2 = 32x32, FormClass A)
#    Wheeled heavy red automotive 12V/24V battery jump-starter & charger unit
#    with 6px 3/4 top deck, analog AMP gauge, rotary switches, & thick
#    red-and-black alligator jumper clamps
# ---------------------------------------------------------------------------
def gen_car_battery_chg() -> Path:
    c = Canvas(32, 32)
    rd = PAL["red"]
    ku = PAL["kuro"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    gr = PAL["green"]
    wh = PAL["white"]
    asph = PAL["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asph[0])

    # Rear arched black tubular steel push-handle (x=8..20, y=2..6)
    c.rect(8, 2, 20, 3, ku[0])
    c.hline(9, 19, 2, ku[3])
    c.vline(8, 3, 6, ku[1])
    c.vline(9, 3, 6, ku[3])
    c.vline(19, 3, 6, ku[2])
    c.vline(20, 3, 6, ku[0])

    # Rear heavy rubber axle wheels flanking cabinet base (x=3..5 and x=23..25, y=22..29)
    for wx in (3, 23):
        c.rect(wx, 22, wx + 2, 29, ku[0])
        c.vline(wx + 1, 23, 28, ku[2])
        c.set(wx + 1, 25, st[5])   # steel axle cap

    # === Heavy Red Steel Charger Box (strictly vertical walls x=5..23, y=6..28) - FormClass A ===
    c.rect(5, 6, 23, 28, rd[0])

    # Deep 6px 3/4 top sheet-metal deck (y=6..11) + 1px front highlight (y=12) + 1px shadow (y=13)
    c.rect(6, 7, 22, 11, rd[4])
    c.hline(6, 22, 6, rd[3])
    # Stamped top cooling louver slots
    for lx in (8, 12, 16):
        c.hline(lx, lx + 2, 8, rd[1])
        c.hline(lx, lx + 2, 10, rd[1])
    c.hline(6, 22, 12, rd[5])      # 1px crisp front highlight edge
    c.hline(6, 22, 13, ku[0])      # 1px recessed bezel shadow

    # Upper front instrument panel (x=6..22, y=14..20, dark charcoal panel)
    c.rect(6, 14, 22, 20, ku[1])
    # White illuminated analog AMP gauge meter on left (x=7..13, y=15..19)
    c.rect(7, 15, 13, 19, wh[6])
    c.hline(8, 12, 15, st[4])      # upper scale arc
    c.line(10, 19, 12, 16, rd[3])  # red needle deflected to charge!
    c.set(10, 19, ku[1])           # needle pivot
    # Rotary 12V/24V & 200A ENGINE START selector knobs + status LEDs on right
    c.rect(15, 15, 16, 16, gr[4])  # charging LED
    c.rect(18, 15, 19, 16, yl[4])  # boost LED
    c.rect(15, 18, 16, 19, st[5])  # rotary dial 1
    c.rect(19, 18, 20, 19, rd[4])  # rotary boost dial 2

    # Lower front transformer steel housing with horizontal cooling louvers (y=21..27)
    c.rect(6, 21, 22, 27, rd[3])
    c.vline(6, 21, 27, rd[4])
    c.vline(22, 21, 27, rd[2])
    for vy in (22, 24, 26):
        c.hline(8, 20, vy, rd[1])
    # Front rubber support foot
    c.rect(12, 28, 16, 29, ku[1])

    # === Thick Red (+) & Black (-) Booster Cables + Heavy Alligator Jumper Clamps (x=23..30) ===
    # Coiled cables draped from right cable cleat down to floor
    c.set(24, 14, st[4])           # side cable cleat
    c.line(23, 16, 27, 22, ku[1])  # thick black negative cable
    c.line(24, 15, 29, 24, rd[3])  # thick red positive cable

    # Black (-) alligator clamp resting at x=24..27, y=22..26
    c.rect(24, 23, 27, 25, ku[2])
    c.set(25, 22, ku[4])
    c.set(27, 24, yl[4])           # copper jaw teeth!

    # Bright Red (+) heavy alligator jumper clamp in foreground (x=25..30, y=25..29)
    c.rect(25, 25, 30, 29, ku[0])
    c.line(26, 26, 29, 26, rd[5])  # upper insulated clamp handle
    c.line(26, 28, 29, 28, rd[3])  # lower insulated clamp handle
    c.set(29, 27, yl[5])           # gleaming brass/copper serrated jaws!
    c.set(30, 27, st[5])

    return c.save("mo2k-c19-car-battery-chg")


# ---------------------------------------------------------------------------
# 10. mo2k-c19-exhaust-muffler-r (3x3 = 48x48, FormClass A)
#     Sleek custom car-tuning shop display wall showcasing gleaming sport
#     alloy wheels, slotted brake rotors with red/yellow calipers, and
#     chrome cat-back mufflers with heat-blued titanium exhaust tips
# ---------------------------------------------------------------------------
def gen_exhaust_muffler_r() -> Path:
    c = Canvas(48, 48)
    ku = PAL["kuro"]
    st = PAL["steel"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    bl = PAL["blue"]
    pk = PAL["pink"]
    tl = PAL["teal"]
    wh = PAL["white"]
    ink = PAL["ink"]
    asph = PAL["asphalt"]

    # Ground contact shadow
    c.rect(3, 45, 46, 46, asph[0])

    # === Outer Display Wall Cabinet (strictly vertical walls x=3..44, y=3..45) - FormClass A ===
    c.rect(3, 3, 44, 45, ku[0])

    # Deep 6px 3/4 Gunmetal Canopy Top (y=3..8) + 2px Racing-Red Fascia (y=9..10) + 1px LED Eave (y=11)
    c.rect(4, 4, 43, 8, ku[3])
    c.hline(4, 43, 3, ku[2])
    c.hline(4, 43, 4, ku[4])
    # Recessed rooftop LED transformer strip detail
    c.rect(10, 5, 37, 7, ku[2])
    c.hline(11, 36, 6, st[3])
    # Racing-red branded front fascia lip with crisp white/yellow motorsport flash
    c.hline(4, 43, 9, rd[5])       # 1px crisp front top highlight
    c.hline(4, 43, 10, rd[3])
    c.hline(7, 13, 9, wh[6])       # motorsport logo badge
    c.hline(14, 16, 9, yl[4])
    c.hline(5, 42, 11, ink[0])     # deep under-canopy shadow + warm spotlight bar
    for lx in (11, 23, 35):
        c.hline(lx, lx + 2, 11, wh[5])  # LED downlight spots

    # Side charcoal steel pillars (x=3..5 and x=42..44)
    c.vline(4, 4, 35, ku[4])
    c.vline(43, 4, 35, ku[2])

    # Dark perforated pegboard showcase backdrop (x=5..42, y=12..34)
    c.rect(5, 12, 42, 34, ku[1])
    for py in range(13, 34, 3):
        for px_g in range(6, 42, 3):
            c.set(px_g, py, ku[0])

    # === ROW 1 (y=13..23): Sport Alloy Wheels + Slotted Brake Rotor w/ Red Brembo Caliper ===
    # 1A. Gold forged BBS-mesh sport alloy wheel (center=(11, 18), r=4.5)
    c.ellipse_fill(11.0, 18.0, 4.6, 4.6, st[5])   # polished chrome outer lip
    c.ellipse_fill(11.0, 18.0, 3.6, 3.6, ku[0])   # dark barrel depth
    # Gold mesh spokes
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, -2), (-2, 2), (2, 2), (-1, 0), (1, 0), (0, -1), (0, 1)):
        c.set(11 + dx, 18 + dy, yl[4] if dy <= 0 else og[3])
    c.set(11, 18, rd[4])                          # red center cap!

    # 1B. Brushed 5-spoke silver concave alloy wheel (center=(23.5, 18), r=4.6)
    c.ellipse_fill(23.5, 18.0, 4.6, 4.6, st[6])
    c.ellipse_fill(23.5, 18.0, 3.6, 3.6, ku[0])
    for sx, sy in ((23, 15), (24, 15), (20, 17), (27, 17), (21, 21), (26, 21), (23, 17), (24, 17), (23, 19), (24, 19)):
        c.set(sx, sy, st[5])
    c.set(23, 18, bl[4])                          # blue tuning center cap
    c.set(24, 18, bl[3])

    # 1C. Cross-drilled & slotted steel brake rotor + vivid racing-red 6-piston caliper (center=(36, 18))
    c.ellipse_fill(36.0, 18.0, 4.5, 4.5, st[4])
    c.ellipse_fill(36.0, 17.8, 4.0, 4.0, st[5])
    # Dark cooling slots & center anodized bell hat
    for sx, sy in ((34, 15), (38, 15), (33, 19), (39, 19), (36, 21)):
        c.set(sx, sy, ku[2])
    c.ellipse_fill(36.0, 18.0, 1.8, 1.8, ku[2])
    c.set(36, 18, st[3])
    # Vivid red multi-piston Brembo caliper gripping upper-right quadrant (x=37..40, y=14..19)
    c.rect(38, 14, 40, 18, rd[3])
    c.vline(39, 14, 18, rd[5])
    c.set(39, 16, wh[6])                          # crisp white caliper script logo

    # Subtle steel shelf bar separating Row 1 and Row 2 (y=24)
    c.hline(6, 41, 24, ku[3])

    # === ROW 2 (y=25..34): 2nd Slotted Rotor (Yellow Caliper) + Chrome & Burnt-Ti Exhaust Mufflers ===
    # 2A. Slotted rotor with bright racing-yellow caliper (center=(11, 29.5))
    c.ellipse_fill(11.0, 29.5, 4.2, 4.2, st[4])
    c.ellipse_fill(11.0, 29.5, 3.5, 3.5, st[5])
    for sx, sy in ((9, 27), (13, 27), (9, 32), (13, 32)):
        c.set(sx, sy, ku[2])
    c.ellipse_fill(11.0, 29.5, 1.6, 1.6, ku[1])
    # Racing-yellow big brake caliper on left edge
    c.rect(7, 27, 8, 31, yl[4])
    c.vline(7, 27, 31, yl[5])

    # 2B. Polished stainless cat-back dual-tip sport muffler assembly (x=18..41, y=26..33)
    # Upper single-cannon titanium muffler canister (x=18..40, y=26..28)
    c.hline(18, 22, 27, st[3])     # curved mandrel-bent inlet pipe
    c.hline(18, 22, 26, st[5])
    c.rect(22, 26, 33, 28, st[3])  # polished oval muffler canister
    c.hline(22, 33, 26, st[6])     # bright chrome specular highlight
    c.hline(22, 33, 27, st[5])
    # Burnt-titanium blue/violet exhaust tip on right (x=34..40, y=26..28)
    c.rect(34, 26, 36, 28, st[5])
    c.vline(37, 26, 28, pk[3])     # heat-cycled violet transition
    c.vline(38, 26, 28, bl[4])     # burnt titanium blue tip!
    c.vline(39, 26, 28, bl[5])
    c.set(40, 27, ink[0])          # dark exhaust bore opening

    # Lower twin-tip chrome performance muffler (x=20..40, y=31..33)
    c.hline(19, 21, 32, st[4])     # inlet pipe
    c.rect(21, 31, 31, 33, st[3])
    c.hline(21, 31, 31, st[6])
    # Twin chrome + burnt-blue staggered tailpipes separated cleanly from upper canister
    for ty in (31, 33):
        c.hline(32, 36, ty, st[5])
        c.set(37, ty, bl[4])
        c.set(38, ty, bl[5])
        c.set(39, ty, ink[0])

    # === LOWER BASE PODIUM CABINET (x=2..45, y=35..45) ===
    # Protruding 3px 3/4 podium display counter shelf (y=35..37) + front base (y=38..45)
    c.rect(2, 35, 45, 45, ku[0])
    c.rect(3, 35, 44, 37, ku[3])   # 3px 3/4 counter ledge
    c.hline(3, 44, 35, ku[4])
    # Miniature coilover shock spring & turbocharger display props sitting on podium ledge!
    # Red coilover shock (x=7..13, y=34..36)
    c.hline(7, 13, 35, rd[4])
    for cx_s in (8, 10, 12):
        c.set(cx_s, 35, st[5])
    # Teal coilover shock (x=16..22, y=35)
    c.hline(16, 22, 35, tl[4])
    for cx_s in (17, 19, 21):
        c.set(cx_s, 35, ku[1])
    # Chrome snail turbocharger housing on right of ledge (x=34..39, y=33..36)
    c.rect(35, 33, 38, 36, st[5])
    c.set(36, 35, ink[0])          # turbo compressor intake bore
    c.set(39, 34, rd[4])           # wastegate actuator

    # Podium front edge & racing cabinet doors (y=38..44)
    c.hline(3, 44, 38, rd[5])      # 1px crisp red podium trim line
    c.rect(3, 39, 44, 44, ku[2])
    c.vline(16, 39, 44, ku[0])     # 3 cabinet door seams
    c.vline(31, 39, 44, ku[0])
    for hx in (13, 19, 29, 34):
        c.set(hx, 41, st[5])       # brushed chrome door pulls
    c.hline(3, 44, 44, st[2])      # brushed steel kickplate

    return c.save("mo2k-c19-exhaust-muffler-r")


ITEMS = [
    ("mo2k-c19-car-lift-2post", "4x3 [C] 2-Post Hydraulic Car Lift", gen_car_lift_2post),
    ("mo2k-c19-tire-changer-mc", "3x2 [A] Tire Changer & Spin Balancer", gen_tire_changer_mc),
    ("mo2k-c19-tire-rack-stack", "3x3 [A] 2-Tier Garage Tire Rack", gen_tire_rack_stack),
    ("mo2k-c19-engine-hoist-cr", "2x3 [C] Engine Hoist & Silver V6", gen_engine_hoist_cr),
    ("mo2k-c19-oil-drain-cart", "2x2 [C] Waste-Oil Funnel & Oil Jugs", gen_oil_drain_cart),
    ("mo2k-c19-obd-diag-cart", "2x3 [B] Rolling OBD Diagnostic Cart", gen_obd_diag_cart),
    ("mo2k-c19-paint-booth-gun", "2x3 [C] Triple-Bank IR Curing Lamp", gen_paint_booth_gun),
    ("mo2k-c19-garage-workbench", "3x2 [A] Mechanic Workbench & Washer", gen_garage_workbench),
    ("mo2k-c19-car-battery-chg", "2x2 [A] Wheeled Battery Jump-Charger", gen_car_battery_chg),
    ("mo2k-c19-exhaust-muffler-r", "3x3 [A] Tuning Wheels/Brakes/Exhaust Wall", gen_exhaust_muffler_r),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> Path:
    cols = 2
    rows = (len(saved) + cols - 1) // cols
    cell_w, cell_h = 330, 264
    pad = 16
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 15),
        "Modern Objects 2000 - c19_b07 (Auto Garage & Tuning Shop 10 items, 4x QA, fable-city locked)",
        fill=(252, 250, 244, 255),
        font=font,
    )

    for idx, (item_id, subtitle, path) in enumerate(saved):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 12
        cy1 = cy0 + cell_h - 12

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 40, 56, 255), outline=(87, 90, 108, 255), width=1)

        spr = Image.open(path).convert("RGBA")
        up = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)

        sx = cx0 + (cell_w - 12 - up.width) // 2
        sy = cy0 + 10 + (192 - up.height) // 2
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (58, 56, 72, 255) if ((bx // 8 + by // 8) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [sx + bx, sy + by, min(sx + up.width - 1, sx + bx + 7), min(sy + up.height - 1, sy + by + 7)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (sx, sy))
        bbox = spr.getbbox()
        bw = (bbox[2] - bbox[0]) if bbox else 0
        bh = (bbox[3] - bbox[1]) if bbox else 0
        draw.text((cx0 + 10, cy1 - 36), item_id, fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 10, cy1 - 19),
            f"{subtitle} | {spr.width}x{spr.height}px (bbox {bw}x{bh})",
            fill=(168, 174, 176, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    saved: list[tuple[str, str, Path]] = []
    for item_id, subtitle, fn in ITEMS:
        out = fn()
        saved.append((item_id, subtitle, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = build_preview_4x(saved)
    print(f"Generated {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
