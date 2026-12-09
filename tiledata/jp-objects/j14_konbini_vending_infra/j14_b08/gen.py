#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J14 Japanese Konbini, Vending & Daily Infra — Batch j14_b08
(주차장·가스·전신주·도로 생활 인프라 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned street/parking/utility props)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B/C rules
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

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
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

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def drop_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA | None = None) -> None:
        sh = c if c is not None else P["pavement"][0]
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, sh)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j14-coin-parking-sg", 2, 4, "A"),
    ("jp-j14-coin-parking-py", 2, 3, "A"),
    ("jp-j14-parking-flap-dc", 3, 1, "C"),
    ("jp-j14-util-pole-xfmr", 2, 4, "A"),
    ("jp-j14-curb-mirror-jp", 2, 4, "A"),
    ("jp-j14-guardrail-wh-jp", 4, 2, "B"),
    ("jp-j14-garbage-net-st", 3, 2, "B"),
    ("jp-j14-meter-box-wall", 3, 2, "A"),
    ("jp-j14-ac-outdoor-stk", 2, 3, "A"),
    ("jp-j14-road-manhole-jp", 2, 2, "C"),
]


# ---------------------------------------------------------------------------
# 1. jp-j14-coin-parking-sg (2x4 = 32x64, Class A)
# Tall bright yellow-and-black Japanese coin-parking pylon sign displaying
# illuminated blue vacant lamp and hourly fee table.
# ---------------------------------------------------------------------------
def gen_coin_parking_sg() -> None:
    cv = Canvas(32, 64)
    ku = P["kuro"]
    yl = P["yellow"]
    bl = P["blue"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    or_ = P["orange"]
    cn = P["concrete"]
    st = P["steel"]

    # Bottom-right ground shadow
    cv.drop_shadow(8, 57, 29, 62, P["pavement"][0])
    cv.drop_shadow(10, 56, 28, 63, P["pavement"][0])

    # Concrete & steel anchor pedestal base (3/4 top + vertical front)
    cv.fill_rect(6, 52, 25, 61, cn[1])
    # 5px 3/4 top surface of concrete plinth (y=52..56)
    cv.fill_rect(7, 52, 24, 56, cn[4])
    cv.hline(7, 24, 52, cn[2])
    cv.hline(7, 23, 53, cn[5])
    cv.hline(7, 24, 56, cn[6])  # front edge highlight
    # Front face of plinth (y=57..60)
    cv.fill_rect(7, 57, 24, 60, cn[3])
    cv.vline(24, 57, 60, cn[2])
    cv.hline(6, 25, 61, cn[0])
    # Steel base plates & anchor bolts
    for bx in (9, 20):
        cv.fill_rect(bx, 53, bx + 3, 55, st[3])
        cv.set(bx, 53, st[5])
        cv.set(bx + 3, 55, st[1])

    # Twin dark-charcoal steel support legs (y=45..54)
    for lx in (9, 20):
        cv.fill_rect(lx, 45, lx + 3, 54, ku[1])
        cv.vline(lx + 1, 45, 53, ku[3])
        cv.vline(lx + 2, 45, 53, ku[2])

    # Main pylon signboard cabinet (x=4..27, y=3..46)
    cv.fill_rect(4, 3, 27, 46, ku[0])

    # Class A 6px 3/4 top cap of cabinet (y=3..8)
    cv.fill_rect(5, 4, 26, 8, ku[3])
    cv.hline(5, 25, 4, ku[4])
    cv.hline(6, 20, 5, ku[5])
    # Yellow side trims wrapping onto top cap
    cv.fill_rect(5, 4, 6, 8, yl[3])
    cv.fill_rect(25, 4, 26, 8, yl[2])
    # Front upper bevel lip (y=8) + 1px eave shadow (y=9)
    cv.hline(5, 26, 8, yl[5])
    cv.hline(5, 26, 9, yl[1])

    # Outer bright yellow cabinet body (y=10..45)
    cv.fill_rect(5, 10, 26, 45, yl[4])
    cv.vline(5, 10, 44, yl[5])   # warm top-left catchlight
    cv.vline(26, 10, 44, yl[2])  # right core shade

    # Upper header zone (y=11..21): Iconic bold 'P' on left + glowing blue '空' vacant LED lamp on right
    # Left 'P' badge (x=6..13, y=11..20)
    cv.fill_rect(6, 11, 13, 20, ku[1])
    cv.hline(6, 13, 11, ku[2])
    # Crisp white/yellow 'P' glyph inside dark badge
    cv.vline(8, 13, 18, yl[5])
    cv.vline(9, 13, 18, yl[4])
    cv.hline(9, 11, 13, yl[5])
    cv.hline(9, 11, 16, yl[4])
    cv.vline(11, 14, 15, yl[5])

    # Right illuminated blue VACANT ('空') LED module (x=15..25, y=11..20)
    cv.fill_rect(14, 11, 25, 20, ku[0])
    cv.fill_rect(15, 12, 24, 19, bl[2])
    cv.fill_rect(16, 13, 23, 18, bl[3])
    cv.hline(15, 24, 12, bl[4])
    # Glowing cyan-white '空' pixel character + bright LED halo
    cv.hline(18, 21, 13, gl[6])
    cv.set(19, 12, wh[6])
    cv.set(17, 14, gl[5])
    cv.set(22, 14, gl[5])
    cv.set(18, 15, wh[6])
    cv.set(21, 15, wh[6])
    cv.hline(17, 22, 16, wh[6])
    cv.vline(19, 16, 18, wh[6])
    cv.hline(17, 22, 18, gl[6])

    # Divider bar (y=21)
    cv.hline(5, 26, 21, ku[1])

    # Middle hourly fee table lightbox (x=6..25, y=22..38)
    cv.fill_rect(6, 22, 25, 38, wh[5])
    cv.hline(6, 25, 22, wh[3])
    cv.vline(6, 22, 38, wh[6])
    cv.vline(25, 22, 38, wh[3])

    # Row 1: Daytime fee (8:00-22:00 30m/200円) with tiny orange sun icon
    cv.fill_rect(7, 24, 9, 26, or_[4])
    cv.set(8, 25, yl[5])
    cv.hline(11, 16, 24, ku[2])
    cv.hline(11, 15, 26, bl[3])
    # Big '200' price digits on right
    cv.fill_rect(18, 24, 24, 27, yl[4])
    cv.set(19, 25, ku[1])
    cv.set(21, 25, ku[1])
    cv.set(23, 25, ku[1])
    cv.hline(18, 24, 27, ku[2])

    cv.hline(7, 24, 28, wh[2])

    # Row 2: Nighttime fee (22:00-8:00 60m/100円) with navy moon icon
    cv.fill_rect(7, 29, 9, 31, P["navy"][2])
    cv.set(8, 30, yl[5])
    cv.hline(11, 16, 30, ku[2])
    cv.fill_rect(18, 29, 24, 31, bl[4])
    cv.set(19, 30, wh[6])
    cv.set(21, 30, wh[6])
    cv.set(23, 30, wh[6])

    # Row 3: Red '最大 800円' Max-charge promotional ribbon (y=33..37)
    cv.fill_rect(7, 33, 24, 37, rd[3])
    cv.hline(7, 24, 33, rd[4])
    # White pixel text blocks inside red banner ('MAX 800')
    cv.fill_rect(8, 34, 11, 36, wh[6])
    cv.set(9, 35, rd[3])
    cv.fill_rect(14, 34, 16, 36, yl[5])
    cv.set(15, 35, rd[2])
    cv.fill_rect(18, 34, 20, 36, yl[5])
    cv.set(19, 35, rd[2])
    cv.fill_rect(21, 34, 23, 36, yl[5])
    cv.set(22, 35, rd[2])

    # Lower hazard chevron band + IN directional arrow (y=39..45)
    cv.hline(5, 26, 39, ku[1])
    for y in range(40, 46):
        for x in range(5, 27):
            stripe = ((x + y) // 3) % 2
            cv.set(x, y, yl[4] if stripe == 0 else ku[1])
    # Crisp red/white 'IN ->' arrow badge centered in lower strip
    cv.fill_rect(10, 41, 21, 44, ku[0])
    cv.hline(12, 18, 42, wh[6])
    cv.hline(12, 19, 43, wh[5])
    cv.set(17, 41, rd[4])
    cv.set(18, 42, rd[4])
    cv.set(19, 42, rd[5])
    cv.set(17, 44, rd[4])

    cv.save("jp-j14-coin-parking-sg")


# ---------------------------------------------------------------------------
# 2. jp-j14-coin-parking-py (2x3 = 32x48, Class A)
# Compact yellow-and-grey Japanese coin-parking automated payment machine
# with glowing bill slot and striped entry barrier gate.
# ---------------------------------------------------------------------------
def gen_coin_parking_py() -> None:
    cv = Canvas(32, 48)
    ku = P["kuro"]
    yl = P["yellow"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    gl = P["glass"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]
    cn = P["concrete"]

    # Ground drop shadows
    cv.drop_shadow(4, 42, 30, 46, P["pavement"][0])

    # Shared/twin concrete island curb pads
    cv.fill_rect(2, 40, 20, 45, cn[1])
    cv.fill_rect(3, 40, 19, 42, cn[4])
    cv.hline(3, 19, 42, cn[6])
    cv.fill_rect(3, 43, 19, 44, cn[3])

    cv.fill_rect(21, 40, 29, 45, cn[1])
    cv.fill_rect(22, 40, 28, 42, cn[4])
    cv.hline(22, 28, 42, cn[6])
    cv.fill_rect(22, 43, 28, 44, cn[3])

    # --- LEFT/MAIN: Automated Payment Kiosk (精算機) x=2..20, y=5..41 ---
    # Top amber beacon lamp on canopy roof (x=9..13, y=2..5)
    cv.fill_rect(9, 2, 13, 5, or_[1])
    cv.fill_rect(10, 2, 12, 4, or_[4])
    cv.set(10, 2, yl[5])
    cv.hline(9, 13, 5, st[2])

    # Kiosk outer shell
    cv.fill_rect(2, 5, 20, 41, ku[0])

    # Class A 6px 3/4 bright yellow weather canopy roof (y=6..11)
    cv.fill_rect(3, 6, 19, 11, yl[4])
    cv.hline(3, 19, 6, yl[3])
    cv.fill_rect(4, 7, 17, 9, yl[5])
    cv.vline(19, 6, 11, yl[2])
    # Canopy front lip (y=11) + recessed hood shadow (y=12..13)
    cv.hline(3, 19, 11, wh[5])
    cv.hline(3, 19, 12, yl[1])
    cv.hline(3, 19, 13, ku[1])

    # Yellow side hood cheek walls & grey machine chassis (y=14..40)
    cv.fill_rect(3, 14, 19, 40, st[4])
    cv.vline(3, 14, 33, yl[4])
    cv.vline(4, 14, 29, yl[3])
    cv.vline(19, 14, 33, yl[2])

    # Upper header nameplate ('精算' blue/white header, y=14..16)
    cv.fill_rect(5, 14, 18, 16, bl[2])
    cv.hline(6, 11, 15, wh[6])
    cv.hline(14, 17, 15, yl[5])

    # Recessed front console face (x=5..18, y=17..31)
    cv.fill_rect(5, 17, 18, 31, cw[4])
    cv.hline(5, 18, 17, st[2])
    cv.vline(5, 17, 31, cw[5])
    cv.vline(18, 17, 31, cw[2])

    # Backlit blue LCD display (x=6..12, y=18..23)
    cv.fill_rect(6, 18, 12, 23, ku[1])
    cv.fill_rect(7, 19, 11, 22, gl[4])
    cv.hline(7, 10, 19, gl[6])
    cv.hline(8, 10, 21, wh[6])

    # Car-space number keypad (3x3 crisp buttons, x=6..11, y=25..29)
    cv.fill_rect(6, 24, 11, 29, st[2])
    for ky in (25, 27, 29):
        for kx in (7, 9, 11):
            cv.set(kx, ky, wh[6])

    # Right payment slots column (x=13..17, y=18..30):
    # 1) Glowing green LED bill acceptor slot (y=19..21)
    cv.fill_rect(13, 18, 17, 22, ku[1])
    cv.hline(14, 16, 19, gr[5])
    cv.hline(14, 16, 20, gr[3])
    # 2) Coin slot + red cancel dot (y=23..25)
    cv.fill_rect(14, 23, 17, 25, st[3])
    cv.vline(15, 23, 24, ku[0])
    cv.set(17, 24, rd[4])
    # 3) Receipt slot & dark coin-return cup (y=27..30)
    cv.hline(13, 17, 27, ku[1])
    cv.fill_rect(13, 29, 17, 30, ku[1])
    cv.hline(14, 16, 30, st[2])

    # Lower cabinet service door (y=32..40) with yellow hazard band & dispense flap
    cv.hline(4, 18, 32, st[1])
    cv.fill_rect(4, 33, 18, 40, yl[4])
    cv.vline(4, 33, 40, yl[5])
    cv.vline(18, 33, 40, yl[2])
    cv.fill_rect(6, 35, 16, 38, st[3])
    cv.stroke_rect(6, 35, 16, 38, st[1])
    cv.set(15, 36, ku[0])  # cylinder lock

    # --- RIGHT: Compact Striped Entry Barrier Gate Unit (x=21..30, y=8..41) ---
    # Barrier drive pillar housing (x=22..28, y=24..40)
    cv.fill_rect(22, 24, 28, 40, ku[0])
    # 4px 3/4 top cap of gate pillar (y=24..27)
    cv.fill_rect(23, 25, 27, 27, yl[4])
    cv.hline(23, 27, 25, yl[5])
    cv.hline(23, 27, 28, yl[2])
    # Pillar front body
    cv.fill_rect(23, 29, 27, 39, st[3])
    cv.vline(23, 29, 39, st[5])
    cv.vline(27, 29, 39, st[2])
    # Pivot hub wheel
    cv.fill_rect(24, 30, 26, 32, ku[1])
    cv.set(25, 31, rd[4])

    # Raised/angled yellow-and-black striped barrier gate arm rising upward-right (y=7..29, x=25..30)
    for step in range(22):
        ay = 28 - step
        ax = 25 + (step // 5)
        stripe_c = yl[4] if (step // 3) % 2 == 0 else ku[1]
        hi_c = yl[5] if (step // 3) % 2 == 0 else ku[3]
        cv.set(ax - 1, ay, ku[0])
        cv.set(ax, ay, hi_c)
        cv.set(ax + 1, ay, stripe_c)
        cv.set(ax + 2, ay, ku[0])
    # Red reflective tip cap on barrier arm
    cv.fill_rect(28, 6, 30, 8, rd[4])
    cv.set(29, 6, rd[5])

    cv.save("jp-j14-coin-parking-py")


# ---------------------------------------------------------------------------
# 3. jp-j14-parking-flap-dc (3x1 = 48x16, Class C walkable ground decal)
# Walkable ground decal of a classic Japanese coin-parking yellow steel
# under-car wheel lock flap plate recessed in asphalt.
# ---------------------------------------------------------------------------
def gen_parking_flap_dc() -> None:
    cv = Canvas(48, 16)
    tm = P["tarmac"]
    as_ = P["asphalt"]
    st = P["steel"]
    yl = P["yellow"]
    ku = P["kuro"]
    or_ = P["orange"]

    # Recessed asphalt apron with chamfered corners (no floating rectangle box)
    for y in range(2, 14):
        for x in range(2, 46):
            if (x in (2, 45) and y in (2, 13)) or (x in (2, 3, 44, 45) and y in (2, 13)):
                continue
            tone = tm[2] if ((x // 3 + y // 2) % 2 == 0) else tm[3]
            cv.set(x, y, tone)

    # Outer asphalt bevel transition
    cv.hline(4, 43, 2, tm[4])
    cv.hline(4, 43, 13, tm[1])
    cv.vline(2, 4, 11, tm[4])
    cv.vline(45, 4, 11, tm[1])

    # Recessed steel floor pit frame (x=4..43, y=3..12)
    cv.fill_rect(4, 3, 43, 12, as_[1])
    cv.hline(4, 43, 3, st[2])
    cv.hline(4, 43, 12, st[4])
    cv.vline(4, 3, 12, st[2])
    cv.vline(43, 3, 12, st[4])

    # White painted parking bay guide ticks at left/right edges
    cv.hline(5, 7, 14, P["lane"][5])
    cv.hline(40, 42, 14, P["lane"][5])

    # Left hydraulic actuator drive box (x=5..13, y=4..11)
    cv.fill_rect(5, 4, 13, 11, st[2])
    cv.fill_rect(6, 4, 12, 8, st[4])
    cv.hline(6, 12, 4, st[5])
    cv.hline(6, 12, 9, st[3])
    # Caution stripe & amber sensor LED on actuator housing
    cv.set(7, 6, yl[4])
    cv.set(8, 6, ku[1])
    cv.set(9, 6, yl[4])
    cv.set(10, 6, ku[1])
    cv.set(11, 6, or_[4])
    # Bolt heads
    cv.set(6, 5, st[1])
    cv.set(12, 5, st[1])
    cv.set(6, 10, st[1])
    cv.set(12, 10, st[1])

    # Heavy hinge shaft linking drive box to flap plate (x=14..15, y=4..11)
    cv.fill_rect(14, 4, 15, 11, st[3])
    cv.set(14, 5, st[5])
    cv.set(14, 10, st[5])

    # Main yellow steel wheel-lock flap plate (x=16..41, y=4..11)
    cv.fill_rect(16, 4, 41, 11, yl[3])
    cv.hline(16, 41, 4, yl[5])   # top catchlight edge
    cv.hline(16, 41, 11, yl[1])  # bottom bevel shade

    # Cutout twin-arm recessed center window (classic Japanese Times/Park24 skeleton flap)
    cv.fill_rect(19, 6, 26, 9, as_[1])
    cv.hline(19, 26, 6, yl[1])
    cv.hline(19, 26, 9, yl[4])

    # Central raised steel wheel-roller bar & anti-slip ribs (x=28..36, y=5..10)
    cv.fill_rect(28, 5, 35, 10, yl[4])
    for rx in (29, 31, 33):
        cv.vline(rx, 5, 10, yl[2])
        cv.vline(rx + 1, 5, 10, yl[5])

    # Right leading lock lip with black-and-yellow diagonal hazard chevrons (x=36..41, y=4..11)
    for y in range(4, 12):
        for x in range(36, 42):
            c = yl[4] if ((x + y) // 2) % 2 == 0 else ku[1]
            cv.set(x, y, c)
    # Rubberized dark wheel-contact bumper bar along right tip
    cv.vline(41, 5, 10, ku[2])

    cv.save("jp-j14-parking-flap-dc")


# ---------------------------------------------------------------------------
# 4. jp-j14-util-pole-xfmr (2x4 = 32x64, Class A)
# Authentic Japanese grey concrete street utility pole fitted with cylindrical
# grey pole transformer, white insulators and neighborhood streetlamp.
# ---------------------------------------------------------------------------
def gen_util_pole_xfmr() -> None:
    cv = Canvas(32, 64)
    cn = P["concrete"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    yl = P["yellow"]
    bl = P["blue"]
    cr = P["cream"]

    # Ground drop shadow
    cv.drop_shadow(11, 58, 25, 62, P["pavement"][0])

    # Concrete footing collar at ground (x=10..19, y=57..61)
    cv.fill_ellipse(14.5, 59.5, 5.2, 2.5, cn[1])
    cv.fill_ellipse(14.5, 58.8, 4.6, 2.0, cn[3])
    cv.hline(12, 16, 58, cn[5])

    # Main spun-concrete Japanese utility pole shaft (x=11..18, y=3..59)
    # Top 4px 3/4 elliptical cap (y=2..5) per view34-guide column rule
    cv.fill_rect(11, 4, 18, 59, cn[1])
    for y in range(5, 59):
        cv.set(11, y, cn[1])
        cv.set(12, y, cn[5])
        cv.set(13, y, cn[6] if y < 35 else cn[5])
        cv.set(14, y, cn[4])
        cv.set(15, y, cn[4])
        cv.set(16, y, cn[3])
        cv.set(17, y, cn[2])
        cv.set(18, y, cn[0])

    # Elliptical 3/4 pole top cap (y=2..5)
    cv.fill_ellipse(14.5, 3.5, 4.0, 2.0, cn[1])
    cv.fill_ellipse(14.5, 3.5, 3.2, 1.4, cn[5])
    cv.hline(13, 16, 3, cn[6])
    cv.hline(12, 17, 5, cn[3])

    # Alternating steel climbing step-bolts (足場ボルト) along pole shaft
    for sy in (14, 22, 30, 38, 42):
        cv.hline(9, 10, sy, st[3])
        cv.set(9, sy - 1, st[5])
    for sy in (18, 34, 40):
        cv.hline(19, 20, sy, st[2])

    # Upper galvanized steel crossarm (腕金, x=3..28, y=8..10)
    cv.fill_rect(3, 8, 28, 10, st[1])
    cv.hline(4, 27, 8, st[5])
    cv.hline(4, 27, 9, st[3])
    # Diagonal steel brace under crossarm
    cv.line(7, 10, 11, 14, st[3])
    cv.line(23, 10, 18, 14, st[2])

    # Three crisp white porcelain pin insulators (碍子) atop crossarm
    for ix in (5, 14, 25):
        cv.fill_rect(ix, 5, ix + 2, 7, wh[4])
        cv.hline(ix, ix + 2, 5, wh[6])
        cv.set(ix + 1, 4, wh[6])
        cv.set(ix + 2, 7, cw[2])
        # Coiled dark jumper wire loops
        cv.set(ix - 1, 7, ku[2])
        cv.set(ix + 3, 7, ku[2])
    # Curved jumper wire connecting crossarm to transformer bushings
    cv.line(26, 9, 25, 14, ku[1])
    cv.line(15, 10, 21, 14, ku[2])

    # Pole-mounted steel band straps holding transformer (y=19, y=27)
    cv.hline(11, 19, 19, st[2])
    cv.hline(11, 19, 20, st[4])
    cv.hline(11, 19, 27, st[2])
    cv.hline(11, 19, 28, st[4])

    # Cylindrical grey Japanese pole transformer (柱上変圧器, x=19..29, y=15..30)
    cv.fill_rect(19, 16, 29, 29, st[1])
    for y in range(17, 29):
        cv.set(19, y, st[1])
        cv.set(20, y, cw[4])
        cv.set(21, y, cw[5])
        cv.set(22, y, cw[4])
        cv.set(23, y, cw[3])
        cv.set(24, y, st[4])
        cv.set(25, y, st[4])
        cv.set(26, y, st[3])
        cv.set(27, y, st[2])
        cv.set(28, y, st[2])
        cv.set(29, y, st[0])
    # Elliptical 3/4 transformer bucket lid (y=15..18, 4px deep!)
    cv.fill_ellipse(24.0, 16.5, 5.2, 2.2, st[1])
    cv.fill_ellipse(24.0, 16.4, 4.4, 1.5, cw[4])
    cv.hline(21, 27, 15, st[1])
    cv.hline(22, 26, 16, cw[5])
    cv.hline(20, 28, 18, st[2])
    # Bottom rounded rim of transformer bucket
    cv.hline(20, 28, 29, st[2])
    cv.hline(21, 27, 30, st[1])
    # Twin white porcelain high-voltage bushings mounted cleanly into lid
    for bx in (21, 26):
        cv.fill_rect(bx, 12, bx + 1, 15, wh[5])
        cv.set(bx, 12, wh[6])
        cv.hline(bx, bx + 1, 15, cw[3])
    # Transformer kVA stencil mark ('30') in blue-grey on front
    cv.fill_rect(22, 22, 26, 24, bl[3])
    cv.set(23, 23, wh[6])
    cv.set(25, 23, wh[6])
    # Black insulated secondary drop cable curving back into pole conduit
    cv.line(23, 30, 18, 33, ku[1])

    # Neighborhood angled LED streetlamp (防犯灯) extending left (x=2..11, y=30..36)
    cv.line(11, 35, 6, 32, st[4])
    cv.line(11, 36, 8, 34, st[2])
    # Lamp hood (3/4 top housing + warm glowing diffuser lens underneath)
    cv.fill_rect(2, 30, 8, 33, st[2])
    cv.hline(3, 7, 30, cw[5])
    cv.hline(2, 8, 31, cw[4])
    cv.hline(2, 7, 32, cr[6])
    cv.hline(3, 6, 33, yl[5])

    # Iconic vertical blue Japanese chome-banchi address plate (住居表示板, x=13..16, y=35..43)
    cv.fill_rect(13, 35, 16, 43, bl[2])
    cv.vline(13, 35, 43, bl[3])
    for py in (36, 38, 40, 42):
        cv.hline(14, 15, py, wh[6])

    # Classic yellow-and-black striped pole reflector wrap (電柱幕, y=45..55)
    for y in range(45, 56):
        for x in range(11, 19):
            if x in (11, 18):
                cv.set(x, y, ku[0])
            else:
                is_yl = ((x + y) // 2) % 2 == 0
                if is_yl:
                    c = yl[5] if x <= 13 else (yl[4] if x <= 15 else yl[2])
                else:
                    c = ku[2] if x <= 14 else ku[1]
                cv.set(x, y, c)

    cv.save("jp-j14-util-pole-xfmr")


# ---------------------------------------------------------------------------
# 5. jp-j14-curb-mirror-jp (2x4 = 32x64, Class A)
# Iconic Japanese street-corner bright orange-hooded convex traffic safety
# mirror mounted on a yellow-and-black striped steel pole.
# ---------------------------------------------------------------------------
def gen_curb_mirror_jp() -> None:
    cv = Canvas(32, 64)
    or_ = P["orange"]
    yl = P["yellow"]
    ku = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    cn = P["concrete"]

    # Ground drop shadow
    cv.drop_shadow(12, 58, 27, 62, P["pavement"][0])

    # Concrete curb socket footing (x=10..21, y=56..61)
    cv.fill_rect(10, 56, 21, 61, cn[1])
    cv.fill_rect(11, 56, 20, 58, cn[4])
    cv.hline(11, 20, 56, cn[5])
    cv.hline(11, 20, 58, cn[6])
    cv.fill_rect(11, 59, 20, 60, cn[3])

    # Steel pole shaft (x=13..18, y=23..57)
    # Upper pole (y=23..40) in bright safety orange steel
    for y in range(23, 41):
        cv.set(13, y, or_[0])
        cv.set(14, y, or_[4])
        cv.set(15, y, or_[5])
        cv.set(16, y, or_[3])
        cv.set(17, y, or_[2])
        cv.set(18, y, or_[0])

    # Lower pole (y=41..57) in yellow-and-black diagonal caution sleeve
    for y in range(41, 58):
        for x in range(13, 19):
            if x in (13, 18):
                cv.set(x, y, ku[0])
            else:
                stripe = ((x + y) // 2) % 2 == 0
                if stripe:
                    c = yl[5] if x == 14 else (yl[4] if x == 15 else yl[3])
                else:
                    c = ku[2] if x <= 15 else ku[1]
                cv.set(x, y, c)

    # Vertical Japanese '注意' (Caution) safety plaque clamped on pole (x=12..19, y=29..38)
    cv.fill_rect(12, 29, 19, 38, ku[1])
    cv.fill_rect(13, 30, 18, 37, wh[6])
    cv.stroke_rect(13, 30, 18, 37, rd[3])
    # Red pixel kanji strokes ('注意')
    cv.hline(14, 17, 32, rd[4])
    cv.vline(15, 31, 33, rd[3])
    cv.hline(14, 17, 35, rd[4])
    cv.set(16, 36, rd[3])

    # Heavy steel neck mounting collar & bracket behind mirror (x=12..19, y=22..25)
    cv.fill_rect(12, 22, 19, 25, st[2])
    cv.hline(13, 18, 23, st[5])
    cv.set(13, 24, st[1])
    cv.set(18, 24, st[1])

    # Iconic bright orange hooded circular convex mirror head (cx=15.5, cy=13.0)
    # 3/4 thick orange fiberglass backing & top weather visor hood (y=2..23)
    cv.fill_ellipse(15.5, 12.2, 11.2, 10.5, or_[0])
    cv.fill_ellipse(15.5, 11.8, 10.3, 9.6, or_[4])
    # Top 3/4 hood depth highlight (4-5px visible orange crown above glass!)
    cv.fill_ellipse(15.0, 9.5, 8.8, 6.8, or_[5])
    cv.hline(11, 19, 3, or_[5])
    cv.hline(12, 18, 4, yl[5])  # warm sun specular on orange hood top

    # Lower shadow of orange rim
    cv.fill_ellipse(15.5, 14.0, 9.6, 8.6, or_[2])
    # Dark rubber weather gasket around convex mirror lens
    cv.fill_ellipse(15.5, 14.2, 8.6, 7.8, ku[1])

    # Convex mirror glass face (cx=15.5, cy=14.3, rx=7.6, ry=6.8)
    cx, cy, rx, ry = 15.5, 14.3, 7.6, 6.8
    for y in range(7, 22):
        for x in range(7, 25):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Curved miniature street reflection inside convex mirror:
                # upper sky blue/cyan, middle horizon buildings/foliage hint, lower curved asphalt road
                if ny < -0.15:
                    c = bl[4] if nx < 0.2 else bl[3]
                elif ny < 0.22:
                    c = P["foliage"][3] if nx < -0.25 else cw[4]
                else:
                    c = st[3] if abs(nx) < 0.45 else cn[4]
                # Center road lane line reflection
                if ny >= 0.28 and abs(nx - 0.05) < 0.12:
                    c = wh[6]
                # Convex edge fresnel darkening
                if d2 > 0.78:
                    c = gl[2] if ny >= 0 else gl[4]
                cv.set(x, y, c)

    # Crisp curved top-left convex specular reflection arc
    for sx, sy in ((11, 10), (12, 9), (13, 9), (14, 9), (10, 11), (10, 12), (11, 11)):
        cv.set(sx, sy, wh[6])
    cv.set(19, 18, gl[5])  # subtle secondary lower-right rim glint

    cv.save("jp-j14-curb-mirror-jp")


# ---------------------------------------------------------------------------
# 6. jp-j14-guardrail-wh-jp (4x2 = 64x32, Class B)
# Classic crisp white Japanese roadside tubular pedestrian guardrail with
# amber reflective studs along a concrete curb.
# ---------------------------------------------------------------------------
def gen_guardrail_wh_jp() -> None:
    cv = Canvas(64, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    or_ = P["orange"]
    yl = P["yellow"]
    ku = P["kuro"]

    # Ground gutter drop shadow under concrete curb (y=28..30)
    cv.drop_shadow(3, 27, 62, 30, pv[0])

    # --- Concrete Roadside Curb Block (x=2..61, y=19..28) ---
    # Class B base: 5px deep 3/4 concrete curb top plane (y=19..23) + 1px front bevel (y=24) + front riser (y=25..28)
    cv.fill_rect(2, 19, 61, 28, cn[1])
    cv.fill_rect(3, 19, 60, 23, cn[4])
    cv.hline(3, 60, 19, cn[2])
    cv.hline(3, 60, 20, cn[5])
    cv.hline(3, 60, 24, cn[6])  # crisp front chamfer catchlight
    cv.fill_rect(3, 25, 60, 27, cn[3])
    cv.hline(3, 60, 27, cn[2])
    cv.hline(2, 61, 28, cn[0])

    # Curb block stone joints every 15px
    for jx in (17, 32, 47):
        cv.vline(jx, 20, 23, cn[3])
        cv.vline(jx + 1, 20, 23, cn[5])
        cv.vline(jx, 25, 27, cn[1])

    # Cast shadows of guardrail posts & bollard across concrete curb top
    for sx in (6, 27, 48, 55):
        cv.fill_rect(sx + 1, 21, sx + 5, 23, cn[2])

    # --- Crisp White Japanese Tubular Pedestrian Guardrail (横断防止柵, x=4..51, y=4..22) ---
    # 3 main arched/capped vertical support posts at x=5..8, x=26..29, x=47..50
    post_xs = (5, 26, 47)
    for px in post_xs:
        # Steel anchor base flange on curb top (y=20..22)
        cv.fill_rect(px - 1, 20, px + 4, 22, st[2])
        cv.hline(px, px + 3, 20, st[4])
        # Vertical tubular white post (y=5..20)
        for y in range(5, 21):
            cv.set(px, y, cw[1])
            cv.set(px + 1, y, wh[6])
            cv.set(px + 2, y, wh[4])
            cv.set(px + 3, y, cw[1])

    # Continuous rounded top horizontal white tubular rail (x=5..50, y=4..8)
    cv.fill_rect(5, 4, 50, 8, cw[1])
    cv.hline(6, 49, 5, wh[6])  # bright top highlight
    cv.hline(6, 49, 6, wh[5])  # upper cylinder body
    cv.hline(6, 49, 7, cw[3])  # lower cylinder shade
    # Rounded corner elbows at left & right ends
    cv.set(5, 4, TRANSPARENT)
    cv.set(50, 4, TRANSPARENT)
    cv.set(6, 4, cw[1])
    cv.set(49, 4, cw[1])

    # Mid-upper & lower horizontal sub-rails inside the two bays (x=9..25 and x=30..46)
    for bx1, bx2 in ((9, 25), (30, 46)):
        # Upper inner bar (y=10..12)
        cv.hline(bx1, bx2, 10, cw[1])
        cv.hline(bx1, bx2, 11, wh[6])
        cv.hline(bx1, bx2, 12, cw[2])
        # Lower inner bar (y=16..18)
        cv.hline(bx1, bx2, 16, cw[1])
        cv.hline(bx1, bx2, 17, wh[5])
        cv.hline(bx1, bx2, 18, cw[2])

        # Vertical inner balusters + iconic Tokyo-style central circular ring emblem
        cx = (bx1 + bx2) // 2
        for vx in (bx1 + 3, cx - 4, cx + 4, bx2 - 3):
            cv.vline(vx, 12, 16, cw[2])
            cv.vline(vx + 1, 12, 16, wh[5])

        # Central decorative municipal ring (y=11..17, x=cx-2..cx+2)
        cv.stroke_rect(cx - 2, 12, cx + 2, 16, wh[6])
        cv.set(cx - 2, 12, cw[2])
        cv.set(cx + 2, 12, cw[2])
        cv.set(cx - 2, 16, cw[2])
        cv.set(cx + 2, 16, cw[2])
        cv.fill_rect(cx - 1, 13, cx + 1, 15, TRANSPARENT)
        cv.set(cx, 14, wh[5])

    # Bright amber/orange reflective safety studs (デリネーター) on top of the 3 posts
    for px in post_xs:
        cv.fill_rect(px, 3, px + 3, 5, ku[1])
        cv.fill_rect(px + 1, 3, px + 2, 4, or_[4])
        cv.set(px + 1, 3, yl[5])

    # --- Companion Japanese White-and-Amber Reflective Curb Bollard (x=54..59, y=7..22) ---
    # Base flange
    cv.fill_rect(53, 20, 59, 22, st[2])
    cv.hline(54, 58, 20, st[4])
    # Cylindrical white steel bollard body (x=54..58, y=8..20)
    for y in range(8, 21):
        cv.set(54, y, cw[1])
        cv.set(55, y, wh[6])
        cv.set(56, y, wh[5])
        cv.set(57, y, cw[3])
        cv.set(58, y, cw[1])
    # 3/4 domed bollard top cap (y=6..8)
    cv.hline(55, 57, 6, cw[1])
    cv.hline(55, 57, 7, wh[6])
    cv.set(54, 7, cw[1])
    cv.set(58, 7, cw[1])
    # Twin bright amber reflective collar bands around bollard
    for ry in (10, 14):
        cv.set(54, ry, or_[1])
        cv.set(55, ry, yl[5])
        cv.set(56, ry, or_[4])
        cv.set(57, ry, or_[3])
        cv.set(58, ry, or_[1])
        cv.hline(55, 57, ry + 1, or_[2])

    cv.save("jp-j14-guardrail-wh-jp")


# ---------------------------------------------------------------------------
# 7. jp-j14-garbage-net-st (3x2 = 48x32, Class B)
# Authentic Japanese neighborhood morning trash collection station draped
# with a blue crow-proof mesh net over translucent white garbage bags.
# ---------------------------------------------------------------------------
def gen_garbage_net_st() -> None:
    cv = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    gl = P["glass"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]
    pk = P["pink"]
    st = P["steel"]
    ku = P["kuro"]

    # Ground drop shadow
    cv.drop_shadow(4, 26, 45, 30, P["pavement"][0])

    # --- Left-back Municipal Collection Station Signpost ('ごみ集積所', x=3..15, y=2..27) ---
    # Twin galvanized pipe legs with weighted base
    cv.fill_rect(3, 25, 7, 28, st[2])
    cv.hline(4, 6, 25, st[4])
    cv.vline(4, 3, 26, st[2])
    cv.vline(5, 3, 26, st[5])
    cv.vline(13, 3, 18, st[2])
    cv.vline(14, 3, 18, st[4])

    # Signboard plaque (x=4..15, y=3..13)
    cv.fill_rect(4, 3, 15, 13, ku[1])
    cv.fill_rect(5, 4, 14, 12, wh[6])
    # Green municipal header bar ('燃えるごみ')
    cv.fill_rect(5, 4, 14, 6, gr[3])
    cv.hline(6, 13, 5, wh[6])
    # Schedule blocks & anti-crow warning red icon
    cv.fill_rect(6, 8, 9, 10, bl[3])
    cv.fill_rect(11, 8, 13, 11, rd[4])
    cv.set(12, 9, ku[0])  # tiny crow silhouette dot inside red warning square
    cv.hline(6, 10, 11, ku[2])

    # --- Plump Mound of Translucent White Japanese Garbage Bags (x=7..42, y=11..28) ---
    # Helper to draw an organic tied garbage bag with subtle translucent contents
    bags = [
        (13, 21, 6.2, 5.5, pk[4]),   # left peeking bag
        (21, 18, 6.8, 6.0, or_[4]),  # back-center tall bag
        (31, 19, 7.0, 5.8, gr[4]),   # back-right bag
        (20, 23, 6.8, 5.2, yl[4]),   # front-left bag
        (30, 23, 7.5, 5.4, pk[4]),   # front-right bag
    ]
    for cx, cy, rx, ry, tint in bags:
        cv.fill_ellipse(cx, cy, rx + 0.8, ry + 0.8, cw[1])
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    if nx + ny < -0.35:
                        c = wh[6]
                    elif nx + ny < 0.25:
                        c = wh[5]
                    elif nx + ny < 0.7:
                        c = cw[4]
                    else:
                        c = cw[3]
                    cv.set(x, y, c)
        # Subtle muted colorful packaging hint visible through translucent white plastic
        cv.fill_rect(int(cx - 2), int(cy), int(cx), int(cy + 1), tint)
        cv.set(int(cx - 1), int(cy), wh[4])
        # Tied bunny-ear plastic knot at top of each bag
        kx, ky = int(cx), int(cy - ry)
        cv.set(kx - 1, ky - 1, wh[6])
        cv.set(kx + 1, ky - 1, wh[5])
        cv.hline(kx - 1, kx + 1, ky, cw[3])

    # --- Iconic Draped Blue Crow-Proof Mesh Net (カラスよけネット, x=13..44, y=12..29) ---
    # Leaves the far-left bag partially peeking out so the white bag + blue net contrast is unmistakable!
    for y in range(12, 29):
        # Curved organic dome silhouette over the mound
        top_curve = 12 + int(0.022 * ((28 - (y - 12)) ** 2) * 0)  # dome computed per x below
        for x in range(13, 45):
            # Dome height envelope across x=13..44
            dx = (x - 28.5) / 16.0
            arch_top = 12.0 + 4.8 * (dx * dx)
            arch_bot = 28.5 - 1.2 * (dx * dx) if x < 43 else 27.5
            if arch_top <= y <= arch_bot:
                existing = cv.get(x, y)
                on_edge = (y <= arch_top + 1.1) or (x in (13, 14)) or (x >= 43)
                # Woven diamond mesh pattern over translucent bags
                mesh_line = ((x + y) % 3 == 0) or ((x - y) % 4 == 0)
                in_light = (x < 31 and y < 22)
                if on_edge:
                    cv.set(x, y, bl[3] if in_light else bl[1])
                elif mesh_line:
                    cv.set(x, y, bl[4] if in_light else bl[2])
                else:
                    # Through the net holes: slightly blue-tinted white bag surface or deep fold
                    if existing[3] == 255 and existing in (wh[6], wh[5]):
                        cv.set(x, y, cw[5] if in_light else bl[5])
                    elif existing[3] == 255:
                        cv.set(x, y, bl[5] if in_light else bl[3])
                    else:
                        cv.set(x, y, bl[2])

    # Net fold highlights along upper-left crest
    for fx in range(17, 33, 2):
        cv.set(fx, 13 + abs(fx - 25) // 4, tl[4])

    # Weighted yellow lead-rope hem skirt (おもり入りロープ) hugging the ground around the net
    hem_pts = [
        (13, 26), (14, 27), (15, 27), (16, 28), (17, 28), (18, 28),
        (19, 29), (20, 29), (21, 29), (22, 29), (23, 28), (24, 28),
        (25, 29), (26, 29), (27, 29), (28, 29), (29, 29), (30, 29),
        (31, 28), (32, 28), (33, 29), (34, 29), (35, 29), (36, 29),
        (37, 28), (38, 28), (39, 28), (40, 28), (41, 27), (42, 27),
        (43, 26), (44, 25),
    ]
    for hx, hy in hem_pts:
        cv.set(hx, hy, yl[4] if (hx % 2 == 0) else yl[3])
        cv.set(hx, hy + 1, ku[1])
    # Yellow/grey weight brick pinning the left corner of the net
    cv.fill_rect(10, 26, 13, 28, yl[3])
    cv.hline(10, 13, 26, yl[5])
    cv.hline(10, 13, 28, yl[1])

    cv.save("jp-j14-garbage-net-st")


# ---------------------------------------------------------------------------
# 8. jp-j14-meter-box-wall (3x2 = 48x32, Class A)
# Detailed Japanese residential exterior wall cluster featuring glass
# electric meter, grey gas regulator pipe and coiled garden hose.
# ---------------------------------------------------------------------------
def gen_meter_box_wall() -> None:
    cv = Canvas(48, 32)
    kn = P["kinari"]
    cr = P["cream"]
    cn = P["concrete"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    or_ = P["orange"]
    rd = P["red"]
    ku = P["kuro"]

    # Ground drop shadow
    cv.drop_shadow(3, 28, 46, 31, P["pavement"][0])

    # --- Residential Exterior Wall Segment (x=2..45, y=2..29, Class A) ---
    cv.fill_rect(2, 2, 45, 29, cn[1])

    # Class A 5px 3/4 aluminum/concrete wall top coping ledge (y=2..6)
    cv.fill_rect(3, 3, 44, 6, cw[4])
    cv.hline(3, 44, 3, cw[3])
    cv.hline(3, 43, 4, wh[5])
    cv.hline(3, 44, 6, wh[6])  # front drip lip
    cv.hline(3, 44, 7, kn[1])  # 1px eave shadow under coping

    # Japanese ceramic exterior siding planks (y=8..24)
    for y in range(8, 25):
        base = kn[4] if (y % 4 != 0) else kn[2]
        cv.hline(3, 44, y, base)
        if y % 4 == 1:
            cv.hline(3, 43, y, kn[5])
        cv.set(44, y, kn[2])
    # Concrete foundation skirting (基礎, y=25..28)
    cv.fill_rect(3, 25, 44, 28, cn[3])
    cv.hline(3, 44, 25, cn[5])
    cv.hline(3, 44, 28, cn[1])

    # --- CLUSTER 1 (Left): Glass Electric Watt-Hour Meter (電力量計, x=5..15, y=7..28) ---
    # Vertical PVC conduit pipes above and below meter
    cv.vline(8, 7, 10, st[4])
    cv.vline(9, 7, 10, st[2])
    cv.vline(11, 22, 28, st[4])
    cv.vline(12, 22, 28, st[2])
    cv.vline(7, 22, 26, ku[2])

    # Cream/grey meter hood & terminal base box (x=5..14, y=10..22)
    cv.fill_rect(5, 10, 14, 22, ku[1])
    # 3px 3/4 hood top
    cv.fill_rect(6, 10, 13, 12, cr[4])
    cv.hline(6, 13, 10, cr[5])
    # Protruding round clear glass meter dome (x=6..13, y=12..19)
    cv.fill_rect(6, 13, 13, 21, st[3])
    cv.fill_ellipse(9.5, 16.0, 3.8, 3.8, gl[1])
    cv.fill_ellipse(9.5, 16.0, 3.0, 3.0, gl[4])
    # Odometer register & spinning silver rotor disc inside glass
    cv.hline(8, 11, 15, wh[6])
    cv.hline(7, 12, 17, st[6])
    cv.set(9, 17, rd[4])  # red calibration mark on rotor disc
    cv.set(8, 14, wh[6])  # glass specular dot
    # Lower grey terminal cover block
    cv.fill_rect(6, 19, 13, 21, st[2])
    cv.hline(7, 12, 20, st[4])

    # --- CLUSTER 2 (Center): Japanese City-Gas Regulator & Microcomputer Meter (x=18..30, y=8..29) ---
    # Twin galvanized gas pipes + shutoff valve & regulator going into ground
    cv.vline(20, 9, 14, st[5])
    cv.vline(21, 9, 14, st[3])
    # Round pressure regulator disc on left pipe
    cv.fill_rect(18, 10, 21, 12, st[4])
    cv.set(19, 11, st[6])
    # Right pipe going up into wall outlet
    cv.vline(26, 11, 14, st[5])
    cv.vline(27, 11, 14, st[3])
    cv.fill_rect(25, 9, 28, 10, st[2])
    # Supply riser from ground
    cv.vline(20, 23, 29, st[4])
    cv.vline(21, 23, 29, st[2])
    cv.set(20, 25, or_[4])  # orange gas cock lever

    # Boxy die-cast light-grey Japanese gas meter (マイコンメーター, x=18..29, y=14..23)
    cv.fill_rect(18, 14, 29, 23, st[1])
    # 3px 3/4 top face of meter body
    cv.fill_rect(19, 14, 28, 16, cw[4])
    cv.hline(19, 28, 16, cw[5])
    # Front meter face
    cv.fill_rect(19, 17, 28, 22, cw[3])
    cv.vline(28, 17, 22, st[3])
    # Digital cubic-meter counter window + red emergency reset button
    cv.fill_rect(20, 18, 25, 19, ku[1])
    cv.set(21, 18, wh[6])
    cv.set(23, 18, wh[6])
    cv.set(27, 18, rd[4])  # red reset button/LED
    cv.hline(20, 26, 21, bl[3])  # blue gas company sticker

    # --- CLUSTER 3 (Right): Outdoor Faucet & Coiled Blue-Teal Garden Hose (x=32..44, y=13..30) ---
    # Concrete splash drain pan on ground (x=32..43, y=26..30)
    cv.fill_rect(32, 26, 43, 30, cn[1])
    cv.fill_rect(33, 27, 42, 29, as_ := P["asphalt"][2])
    cv.hline(33, 42, 26, cn[5])
    cv.set(35, 28, gl[5])  # tiny water glint in drain pan

    # Chrome wall tap / faucet above hose (x=34..37, y=13..16)
    cv.hline(34, 36, 14, st[5])
    cv.set(35, 13, bl[4])  # blue tap handle wheel
    cv.set(36, 15, st[4])

    # Wall bracket + neatly coiled blue-teal Japanese garden hose (x=33..43, y=15..27)
    cv.fill_rect(37, 15, 39, 17, st[3])
    cx, cy = 38.0, 21.5
    for y in range(16, 28):
        for x in range(33, 44):
            dist = math.hypot(x - cx, y - cy)
            if 2.2 <= dist <= 5.3:
                ring = int(round(dist * 2)) % 2
                in_lt = (x - cx + y - cy) < 0
                if dist > 4.8 or dist < 2.6:
                    c = tl[1]
                elif ring == 0:
                    c = tl[4] if in_lt else tl[2]
                else:
                    c = bl[4] if in_lt else tl[3]
                cv.set(x, y, c)
    # White-and-orange pistol spray nozzle tucked on right of hose coil
    cv.fill_rect(42, 18, 44, 21, wh[6])
    cv.set(43, 18, or_[4])
    cv.set(44, 19, or_[3])
    cv.set(42, 21, st[2])

    cv.save("jp-j14-meter-box-wall")


# ---------------------------------------------------------------------------
# 9. jp-j14-ac-outdoor-stk (2x3 = 32x48, Class A)
# Stacked pair of beige-white Japanese residential air-conditioner outdoor
# condenser units linked by taped insulated copper piping.
# ---------------------------------------------------------------------------
def gen_ac_outdoor_stk() -> None:
    cv = Canvas(32, 48)
    kn = P["kinari"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    cn = P["concrete"]
    ku = P["kuro"]
    tl = P["teal"]
    yl = P["yellow"]
    gl = P["glass"]

    # Ground drop shadow
    cv.drop_shadow(4, 43, 30, 47, P["pavement"][0])

    # Twin precast concrete mounting blocks at base (プラロック/コンクリート基礎, y=43..46)
    for bx in (4, 19):
        cv.fill_rect(bx, 43, bx + 5, 46, cn[1])
        cv.hline(bx + 1, bx + 4, 43, cn[5])
        cv.hline(bx + 1, bx + 4, 44, cn[4])
        cv.hline(bx + 1, bx + 4, 45, cn[2])

    # Painted grey steel 2-tier mounting rack posts (二段置台, x=3..25, y=5..44)
    for rx in (3, 24):
        cv.vline(rx, 8, 44, st[2])
        cv.vline(rx + 1, 8, 44, st[4] if rx == 3 else st[1])
    # Middle steel rack shelf beam (y=23..25) & bottom rail (y=42..43)
    cv.fill_rect(3, 23, 25, 25, st[2])
    cv.hline(3, 25, 24, st[5])
    cv.hline(3, 25, 42, st[3])

    def draw_ac_unit(y_top: int, is_upper: bool) -> None:
        """Draw one authentic Japanese beige-white residential AC condenser unit."""
        if is_upper:
            # Full Class A 6px 3/4 stamped sheet-metal top lid (y=4..9)
            cv.fill_rect(4, y_top, 24, y_top + 6, kn[1])
            cv.fill_rect(5, y_top + 1, 23, y_top + 5, kn[4])
            cv.hline(5, 23, y_top + 1, kn[3])
            # Stamped stiffening ribs on top lid
            for gx in (7, 11, 15, 19):
                cv.hline(gx, gx + 2, y_top + 3, kn[5])
                cv.hline(gx, gx + 2, y_top + 4, kn[3])
            # Crisp 1px front top bevel (y_top+5) + 1px shadow lip (y_top+6)
            cv.hline(5, 23, y_top + 5, wh[6])
            cv.hline(5, 23, y_top + 6, kn[2])
            y_face = y_top + 7
        else:
            # Lower unit tucked beneath rack beam: 3px shaded recessed 3/4 top plane
            cv.fill_rect(4, y_top, 24, y_top + 2, kn[1])
            cv.hline(5, 23, y_top + 1, kn[2])
            cv.hline(5, 23, y_top + 2, kn[4])
            y_face = y_top + 3

        y_bot = y_face + 12
        # Main front sheet-metal chassis (x=4..24, y=y_face..y_bot)
        cv.fill_rect(4, y_face, 24, y_bot, kn[1])
        cv.fill_rect(5, y_face, 23, y_bot - 1, kn[4])
        cv.vline(5, y_face, y_bot - 1, kn[5])   # left warm light
        cv.vline(23, y_face, y_bot - 1, kn[2])  # right shade
        cv.hline(5, 23, y_bot - 1, kn[3])

        # Vertical seam separating fan compartment (left) and compressor panel (right)
        cv.vline(18, y_face, y_bot - 1, kn[2])

        # Circular dark fan shroud & visible 3-blade propeller fan + louver grille (x=6..16)
        fcx, fcy = 11.0, y_face + 5.5
        cv.fill_ellipse(fcx, fcy, 5.2, 5.0, ku[1])
        # Subtle curved grey propeller blades inside dark cavity
        for bx, by in (
            (11, int(fcy)), (10, int(fcy - 1)), (9, int(fcy - 2)), (10, int(fcy - 2)),
            (13, int(fcy - 1)), (14, int(fcy - 2)),
            (11, int(fcy + 2)), (12, int(fcy + 3)), (9, int(fcy + 2)),
        ):
            cv.set(bx, by, st[3])
        cv.set(11, int(fcy), st[5])  # central fan hub nut

        # Crisp protective horizontal louver bars across fan opening
        for ly in range(int(fcy - 4), int(fcy + 5), 2):
            for lx in range(6, 17):
                if math.hypot(lx - fcx, ly - fcy) <= 5.2:
                    cv.set(lx, ly, kn[3] if lx > 12 else kn[4])
        # Circular outer bezel highlight
        cv.set(8, int(fcy - 4), kn[5])
        cv.set(9, int(fcy - 5), kn[5])

        # Right compressor service compartment: blue-teal brand badge + recessed handle
        cv.fill_rect(19, y_face + 1, 22, y_face + 2, tl[3])
        cv.set(20, y_face + 1, wh[6])
        cv.fill_rect(20, y_face + 5, 22, y_face + 8, kn[3])
        cv.vline(20, y_face + 5, y_face + 8, kn[2])

        # Right-side brass/grey refrigerant valve cover bulge (x=24..26)
        cv.fill_rect(24, y_face + 6, 26, y_face + 10, kn[3])
        cv.stroke_rect(24, y_face + 6, 26, y_face + 10, kn[1])
        cv.set(25, y_face + 7, yl[3])  # brass flare nut hint

    # Draw upper unit (y=4..23) and lower unit (y=26..42)
    draw_ac_unit(4, is_upper=True)
    draw_ac_unit(26, is_upper=False)

    # --- Ivory-Taped Insulated Copper Piping Trunk & Drain Hose on Right (x=25..30, y=14..46) ---
    # Upper unit insulated pipe loop curving into vertical trunk (x=26..29, y=16..43)
    cv.fill_rect(26, 17, 29, 43, cr[1])
    for y in range(17, 43):
        # Taped spiral wrapping ridges every 3px
        wrap_hi = (y % 3 != 0)
        cv.set(27, y, cr[5] if wrap_hi else cr[3])
        cv.set(28, y, cr[4] if wrap_hi else cr[2])
    # Upper elbow connection
    cv.fill_rect(25, 16, 28, 18, cr[4])
    cv.set(26, 16, cr[6])
    # Lower unit branch joining the vertical trunk (y=35..38)
    cv.fill_rect(25, 35, 28, 37, cr[4])
    cv.hline(25, 27, 35, cr[5])
    # Grey wall/rack pipe clamp straps
    for cy_clamp in (21, 31, 40):
        cv.hline(26, 29, cy_clamp, st[3])
    # Flexible ribbed condensate drain hose trailing onto ground at bottom-right (x=27..30, y=43..46)
    cv.set(28, 43, cw[4])
    cv.set(29, 44, cw[3])
    cv.set(29, 45, cw[4])
    cv.set(30, 45, gl[5])  # tiny drip highlight

    cv.save("jp-j14-ac-outdoor-stk")


# ---------------------------------------------------------------------------
# 10. jp-j14-road-manhole-jp (2x2 = 32x32, Class C walkable ground decal)
# Walkable ground decal of an ornate circular cast-iron Japanese municipal
# manhole cover engraved with cherry blossoms and wave crests.
# ---------------------------------------------------------------------------
def gen_road_manhole_jp() -> None:
    cv = Canvas(32, 32)
    tm = P["tarmac"]
    ib = P["ibushi"]
    st = P["steel"]
    pk = P["pink"]
    yl = P["yellow"]
    bl = P["blue"]
    tl = P["teal"]

    cx, cy = 15.5, 15.5

    # Circular road-flush collar + cast-iron outer frame + engraved inner disc
    for y in range(32):
        for x in range(32):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 14.3:
                continue  # transparent outside circle so decal stamps cleanly on any road

            in_topleft = (dx + dy) < 0

            if r > 13.1:
                # Subtle 1px asphalt seating bevel flush with street
                cv.set(x, y, tm[1] if in_topleft else tm[4])
            elif r > 11.4:
                # Heavy cast-iron outer frame ring (受枠)
                if 11.4 < r <= 12.1:
                    cv.set(x, y, ib[0])  # dark gap seam between cover & collar
                else:
                    cv.set(x, y, ib[5] if in_topleft else ib[2])
            else:
                # Inner cast-iron manhole disc background with fine radial/waffle grip texture
                grip = ((x + y) % 2 == 0)
                if r > 10.2:
                    # Inner raised rim of the lid
                    cv.set(x, y, ib[6] if in_topleft else ib[3])
                else:
                    base = ib[3] if grip else ib[2]
                    cv.set(x, y, base)

    # Authentic Japanese pry-bar keyhole slots (left & right) and top hinge lug on lid rim
    cv.fill_rect(4, 15, 5, 16, ib[0])
    cv.fill_rect(26, 15, 27, 16, ib[0])
    cv.fill_rect(15, 4, 16, 5, st[4])

    # --- Ornate Lower Half: Japanese Wave Crests (青海波 / Rolling Waves, y=17..25) ---
    wave_arcs = [
        (10.5, 20.5, 4.4),
        (17.0, 20.0, 4.6),
        (22.5, 21.0, 3.8),
        (14.0, 23.8, 4.8),
        (20.0, 24.0, 4.2),
    ]
    for wx, wy, wr in wave_arcs:
        for y in range(16, 26):
            for x in range(6, 26):
                if math.hypot(x - cx, y - cy) <= 9.8:
                    d = math.hypot(x - wx, y - wy)
                    if wr - 1.1 <= d <= wr and y <= wy + 1:
                        cv.set(x, y, P["white"][5] if y < wy - 1 else bl[4])
                    elif wr - 2.2 <= d < wr - 1.1 and y <= wy + 1:
                        cv.set(x, y, bl[3])
                    elif d < wr - 2.2 and y <= wy + 1:
                        cv.set(x, y, tl[3] if (x + y) % 2 == 0 else bl[2])

    # --- Ornate Upper Half: Asymmetric Arching Sakura Cherry Blossoms (桜, 2 blossoms + drifting petals) ---
    def draw_sakura(sx: int, sy: int, big: bool = True) -> None:
        if big:
            petals = [
                (0, -2), (-1, -2), (1, -2), (0, -3),          # top petal
                (-2, -1), (-3, -1), (-2, 0),                  # upper-left petal
                (2, -1), (3, -1), (2, 0),                     # upper-right petal
                (-1, 1), (-2, 2), (-1, 2),                    # lower-left petal
                (1, 1), (2, 2), (1, 2),                       # lower-right petal
            ]
            for dx, dy in petals:
                px_x, px_y = sx + dx, sy + dy
                if math.hypot(px_x - cx, px_y - cy) <= 9.8:
                    tone = pk[5] if (dx + dy <= -1) else pk[4]
                    cv.set(px_x, px_y, tone)
            for oy in range(sy - 4, sy + 4):
                for ox in range(sx - 4, sx + 5):
                    if math.hypot(ox - cx, oy - cy) <= 9.8:
                        cur = cv.get(ox, oy)
                        if cur in (ib[2], ib[3]):
                            for nx, ny in ((ox + 1, oy), (ox - 1, oy), (ox, oy + 1), (ox, oy - 1)):
                                if cv.get(nx, ny) in (pk[4], pk[5]):
                                    cv.set(ox, oy, ib[1])
                                    break
            cv.set(sx, sy, yl[5])
            cv.set(sx, sy - 1, pk[3])
        else:
            petals_sm = [(0, -2), (-2, 0), (-1, -1), (2, 0), (1, -1), (-1, 1), (1, 1), (0, 1)]
            for dx, dy in petals_sm:
                px_x, px_y = sx + dx, sy + dy
                if math.hypot(px_x - cx, px_y - cy) <= 9.8:
                    cv.set(px_x, px_y, pk[5] if (dx + dy < 0) else pk[4])
            cv.set(sx, sy, yl[5])

    # Subtle engraved branch twig from upper-left + asymmetric large & medium sakura blossoms + drifting petal
    cv.line(8, 11, 12, 10, ib[1])
    draw_sakura(13, 11, big=True)
    draw_sakura(20, 13, big=False)
    # Two single drifting sakura petals on left & top-right
    cv.set(8, 14, pk[5])
    cv.set(9, 14, pk[4])
    cv.set(18, 8, pk[5])

    # Small golden municipal emblem badge at bottom center of rim (y=23..24, x=15..16)
    cv.fill_rect(15, 23, 16, 24, yl[4])
    cv.set(15, 23, yl[5])

    cv.save("jp-j14-road-manhole-jp")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x scale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 340
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Daily Infra - Batch j14_b08 Parking, Utility Pole & Street Infra (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_coin_parking_sg()
    gen_coin_parking_py()
    gen_parking_flap_dc()
    gen_util_pole_xfmr()
    gen_curb_mirror_jp()
    gen_guardrail_wh_jp()
    gen_garbage_net_st()
    gen_meter_box_wall()
    gen_ac_outdoor_stk()
    gen_road_manhole_jp()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
