#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J15 Japanese Train Station Interior — Batch j15_b01
(도심역 자동 개찰구·매표기·정산기·역무실 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned station concourse props)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B rules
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
    ("jp-j15-ticket-gate-3l", 4, 2, "B"),
    ("jp-j15-ticket-gate-1w", 3, 2, "B"),
    ("jp-j15-ticket-vending-2", 4, 3, "A"),
    ("jp-j15-fare-adjust-mch", 3, 3, "A"),
    ("jp-j15-station-office-w", 4, 3, "A"),
    ("jp-j15-route-map-board", 4, 2, "A"),
    ("jp-j15-depart-led-board", 4, 2, "A"),
    ("jp-j15-coin-locker-bk", 4, 3, "A"),
    ("jp-j15-stamp-rally-st", 2, 3, "A"),
    ("jp-j15-station-clock-w", 2, 2, "A"),
]


# ---------------------------------------------------------------------------
# 1. jp-j15-ticket-gate-3l (4x2 = 64x32, Class B)
# Modern silver-and-green Japanese commuter train station 3-lane automated
# IC-card ticket gate bank with glowing blue tap pads and red/green
# directional arrows. NO people.
# ---------------------------------------------------------------------------
def gen_ticket_gate_3l() -> None:
    cv = Canvas(64, 32)
    st = P["steel"]
    ku = P["kuro"]
    gr = P["green"]
    bl = P["blue"]
    rd = P["red"]
    pk = P["pink"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    yl = P["yellow"]

    # 4 gate islands separating 3 passenger lanes:
    # Consoles: (1..8), (19..26), (37..44), (55..62) -> 8px each
    # Lanes: (9..18), (27..36), (45..54) -> 10px each
    consoles = [
        (1, "side_entry"),
        (19, "entry"),
        (37, "entry"),
        (55, "exit_opp"),
    ]

    # Subtle dark rubber threshold sensor mats & console ground shadows
    for x0, _ in consoles:
        cv.drop_shadow(x0 + 1, 6, x0 + 8, 30, P["pavement"][0])
        cv.drop_shadow(x0 + 2, 29, x0 + 8, 31, P["pavement"][0])

    # Draw retractable safety flaps inside the 3 lanes BEFORE consoles so seams tuck cleanly
    # Lane 1 (9..18) & Lane 2 (27..36): open mode (tucked coral-red acrylic wings)
    for lx in (9, 27):
        # Left flap wing tucked
        cv.fill_rect(lx, 12, lx + 1, 20, rd[3])
        cv.hline(lx, lx + 1, 12, pk[4])
        cv.vline(lx + 1, 13, 19, rd[4])
        cv.set(lx, 21, ku[1])
        # Right flap wing tucked
        rx = lx + 8
        cv.fill_rect(rx, 12, rx + 1, 20, rd[3])
        cv.hline(rx, rx + 1, 12, pk[4])
        cv.vline(rx, 13, 19, rd[4])
        cv.set(rx + 1, 21, ku[1])

    # Lane 3 (45..54): opposing lane with closed barrier flaps (leaving 2px center seam)
    # Left closed wing (45..48)
    cv.fill_rect(45, 12, 48, 21, rd[3])
    cv.hline(45, 48, 12, pk[4])
    cv.hline(45, 48, 13, rd[4])
    cv.hline(46, 48, 16, wh[5])  # white no-entry stripe on flap
    cv.hline(45, 48, 21, rd[1])
    # Right closed wing (51..54)
    cv.fill_rect(51, 12, 54, 21, rd[3])
    cv.hline(51, 54, 12, pk[4])
    cv.hline(51, 54, 13, rd[4])
    cv.hline(51, 53, 16, wh[5])
    cv.hline(51, 54, 21, rd[1])

    # Draw the 4 stainless-and-JR-green consoles
    for idx, (x0, mode) in enumerate(consoles):
        x1 = x0 + 7
        # Outer dark steel silhouette with rounded nose corners
        cv.fill_rect(x0, 3, x1, 29, st[0])
        cv.set(x0, 3, TRANSPARENT)
        cv.set(x1, 3, TRANSPARENT)
        cv.hline(x0 + 1, x1 - 1, 2, st[0])

        # 3/4 Top brushed stainless deck (y=3..15, 13px deep top plane)
        cv.fill_rect(x0 + 1, 3, x1 - 1, 15, st[5])
        cv.vline(x0 + 1, 3, 15, st[6])  # top-left light edge
        cv.hline(x0 + 1, x1 - 1, 3, st[6])
        cv.vline(x1 - 1, 4, 15, st[4])  # right subtle bevel

        # JR Green accent trim band along top deck side
        cv.vline(x0 + 1, 5, 13, gr[3])
        cv.set(x0 + 1, 5, gr[4])

        # Rear small fare display monitor hood on top deck (y=4..6)
        cv.fill_rect(x0 + 2, 4, x1 - 2, 6, ku[1])
        cv.set(x0 + 3, 5, tl[4])
        cv.set(x0 + 4, 5, tl[5])
        cv.set(x0 + 5, 5, yl[4])

        # Paper magnetic ticket exit & entry slots on top deck
        cv.hline(x0 + 3, x0 + 5, 8, ku[0])
        cv.hline(x0 + 3, x0 + 5, 9, st[3])

        if mode in ("entry", "side_entry"):
            # Ticket front insert mouth + green guide tip
            cv.hline(x0 + 2, x0 + 4, 11, ku[0])
            cv.set(x0 + 5, 11, gr[4])
            # Slanted glowing blue Suica/IC touch reader pad (y=12..16)
            cv.fill_rect(x0 + 2, 12, x1 - 1, 16, bl[2])
            cv.fill_rect(x0 + 2, 13, x1 - 2, 15, bl[4])
            cv.hline(x0 + 3, x1 - 2, 13, bl[5])
            cv.set(x0 + 3, 14, cw[5])  # glowing IC core
            cv.set(x0 + 4, 14, bl[5])
        else:
            # Opposing exit lane console: glowing blue IC pad at rear (y=7..10) for exiting riders
            cv.fill_rect(x0 + 2, 7, x1 - 2, 10, bl[3])
            cv.fill_rect(x0 + 3, 8, x1 - 2, 9, bl[5])
            cv.set(x0 + 3, 8, cw[5])
            # Front dark slanted sensor hood (y=12..16)
            cv.fill_rect(x0 + 2, 12, x1 - 2, 16, ku[2])
            cv.hline(x0 + 3, x1 - 3, 14, rd[3])

        # Front ridge highlight & eave step (y=16..17)
        cv.hline(x0 + 1, x1 - 1, 16, cw[4] if mode != "exit_opp" else st[4])
        cv.hline(x0 + 1, x1 - 1, 17, st[2])

        # Front vertical stainless body (y=18..29)
        cv.fill_rect(x0 + 1, 18, x1 - 1, 27, st[4])
        cv.vline(x0 + 1, 18, 27, st[5])

        # JR Green front chest band (y=18..19)
        cv.fill_rect(x0 + 1, 18, x1 - 1, 19, gr[3])
        cv.set(x0 + 1, 18, gr[4])

        # Front dark LED directional arrow panel (y=20..26)
        cv.fill_rect(x0 + 2, 20, x1 - 2, 26, ku[0])
        if idx in (0, 1, 2):
            # Crisp glowing GREEN entry arrow pointing UP
            cx = x0 + 3
            cv.set(cx, 21, gr[5])
            cv.hline(cx - 1, cx + 1, 22, gr[4])
            cv.set(cx, 22, gr[5])
            cv.vline(cx, 23, 25, gr[4])
        else:
            # Crisp glowing RED no-entry indicator (circle/minus/cross)
            cv.fill_rect(x0 + 3, 22, x0 + 4, 24, rd[3])
            cv.hline(x0 + 2, x0 + 5, 23, rd[5])
            cv.set(x0 + 3, 21, rd[4])
            cv.set(x0 + 4, 25, rd[4])

        # Dark recessed stainless kickplate (y=27..28)
        cv.fill_rect(x0 + 1, 27, x1 - 1, 28, ku[1])

    cv.save("jp-j15-ticket-gate-3l")


# ---------------------------------------------------------------------------
# 2. jp-j15-ticket-gate-1w (3x2 = 48x32, Class B)
# Wide barrier-free silver Japanese station IC ticket gate aisle with glowing
# blue touch reader and wheelchair accessibility symbol.
# ---------------------------------------------------------------------------
def gen_ticket_gate_1w() -> None:
    cv = Canvas(48, 32)
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    gr = P["green"]
    rd = P["red"]
    pk = P["pink"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    yl = P["yellow"]

    # Wide 22px barrier-free wheelchair/luggage aisle (x=13..34)
    # Left Console: x=2..12 (11px wide)
    # Right Console: x=35..45 (11px wide)
    for x0 in (2, 35):
        cv.drop_shadow(x0 + 1, 6, x0 + 11, 30, P["pavement"][0])
        cv.drop_shadow(x0 + 2, 29, x0 + 11, 31, P["pavement"][0])

    # Subtle floor sensor pads & wide retracted blue-and-coral acrylic flap wings in aisle
    # Left inner tucked twin flap (x=13..14, y=11..21)
    cv.fill_rect(13, 11, 14, 21, bl[3])
    cv.hline(13, 14, 11, cw[5])
    cv.vline(14, 12, 20, bl[4])
    cv.set(14, 15, pk[4])
    cv.set(14, 16, rd[4])
    # Right inner tucked twin flap (x=33..34, y=11..21)
    cv.fill_rect(33, 11, 34, 21, bl[3])
    cv.hline(33, 34, 11, cw[5])
    cv.vline(33, 12, 20, bl[4])
    cv.set(33, 15, pk[4])
    cv.set(33, 16, rd[4])

    for side, x0 in (("left", 2), ("right", 35)):
        x1 = x0 + 10
        # Silhouette
        cv.fill_rect(x0, 3, x1, 29, st[0])
        cv.set(x0, 3, TRANSPARENT)
        cv.set(x1, 3, TRANSPARENT)
        cv.hline(x0 + 1, x1 - 1, 2, st[0])

        # 3/4 Top brushed stainless deck (y=3..15, 13px deep)
        cv.fill_rect(x0 + 1, 3, x1 - 1, 15, st[5])
        cv.vline(x0 + 1, 3, 15, st[6])
        cv.hline(x0 + 1, x1 - 1, 3, st[6])
        cv.vline(x1 - 1, 4, 15, st[4])

        # Barrier-free railway blue trim rail along inner aisle edge
        inner_x = x1 - 1 if side == "left" else x0 + 1
        cv.vline(inner_x, 4, 15, bl[3])
        cv.set(inner_x, 4, bl[4])

        # Rear angled fare & guidance LCD hood (y=4..7)
        cv.fill_rect(x0 + 2, 4, x1 - 2, 7, ku[1])
        cv.hline(x0 + 3, x1 - 3, 5, tl[5])
        cv.set(x0 + 3, 6, yl[4])
        cv.set(x0 + 5, 6, cw[5])

        if side == "right":
            # Ticket slot + large ergonomic barrier-free glowing blue IC touch pad (y=11..16)
            cv.hline(x0 + 3, x0 + 6, 9, ku[0])
            cv.set(x0 + 7, 9, gr[4])
            cv.fill_rect(x0 + 2, 11, x1 - 2, 16, bl[2])
            cv.fill_rect(x0 + 3, 12, x1 - 3, 15, bl[4])
            cv.hline(x0 + 3, x1 - 3, 12, bl[5])
            cv.fill_rect(x0 + 4, 13, x0 + 6, 14, cw[5])  # bright IC glow
        else:
            # Left console top deck: clean brushed steel + secondary IC/QR scanner window
            cv.stroke_rect(x0 + 3, 9, x1 - 3, 13, st[3])
            cv.fill_rect(x0 + 4, 10, x1 - 4, 12, ku[2])
            cv.set(x0 + 5, 11, bl[4])
            cv.set(x0 + 6, 11, bl[5])

        # Front bevel highlight & eave shadow
        cv.hline(x0 + 1, x1 - 1, 16, cw[5] if side == "right" else st[6])
        cv.hline(x0 + 1, x1 - 1, 17, st[2])

        # Front vertical face (y=18..28)
        cv.fill_rect(x0 + 1, 18, x1 - 1, 27, st[4])
        cv.vline(x0 + 1, 18, 27, st[5])
        cv.hline(x0 + 1, x1 - 1, 18, bl[3])

        if side == "left":
            # Iconic Blue Wheelchair Accessibility Plaque (x=4..10, y=19..26 -> 7x8px)
            cv.fill_rect(x0 + 2, 19, x1 - 2, 26, bl[2])
            cv.stroke_rect(x0 + 2, 19, x1 - 2, 26, bl[4])
            # Crisp white pixel wheelchair symbol ( pictogram, NOT a person )
            # Top dot + vertical backrest + horizontal seat + lower wheel arc
            wx = x0 + 4
            cv.set(wx + 1, 20, wh[6])          # symbol top dot
            cv.vline(wx + 1, 21, 23, wh[6])    # backrest stem
            cv.hline(wx + 1, wx + 3, 23, wh[6])  # seat bar & footrest
            cv.set(wx + 3, 24, wh[6])          # leg drop
            # Wheel arc on bottom-left
            cv.set(wx, 23, cw[5])
            cv.set(wx, 24, wh[6])
            cv.hline(wx + 1, wx + 2, 25, wh[6])
        else:
            # Right console front: Green upward entry LED arrow + blue accessibility stripe
            cv.fill_rect(x0 + 2, 20, x1 - 2, 26, ku[0])
            cx = x0 + 5
            cv.set(cx, 21, gr[5])
            cv.hline(cx - 1, cx + 1, 22, gr[5])
            cv.hline(cx - 2, cx + 2, 23, gr[4])
            cv.set(cx, 23, gr[5])
            cv.vline(cx, 24, 25, gr[4])

        # Dark recessed kickplate
        cv.fill_rect(x0 + 1, 27, x1 - 1, 28, ku[1])

    cv.save("jp-j15-ticket-gate-1w")


# ---------------------------------------------------------------------------
# 3. jp-j15-ticket-vending-2 (4x3 = 64x48, Class A)
# Pair of crisp green-and-silver Japanese JR-style commuter rail touchscreen
# ticket vending machines beneath an overhead route fare map.
# ---------------------------------------------------------------------------
def gen_ticket_vending_2() -> None:
    cv = Canvas(64, 48)
    st = P["steel"]
    ku = P["kuro"]
    gr = P["green"]
    bl = P["blue"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    pk = P["pink"]

    # Ground drop shadow
    cv.drop_shadow(4, 45, 63, 47, P["pavement"][0])
    cv.drop_shadow(61, 8, 63, 46, P["pavement"][0])

    # Outer Class A kiosk housing (x=2..61, y=1..45)
    cv.fill_rect(2, 1, 61, 45, st[0])

    # 3/4 Top plane (y=2..7, 6px deep parallel flat rectangular roof)
    cv.fill_rect(3, 2, 60, 7, st[5])
    cv.hline(3, 60, 2, st[6])
    cv.vline(3, 2, 7, st[6])
    cv.vline(60, 2, 7, st[4])
    # Top ventilation & panel seams
    cv.vline(31, 2, 7, st[3])
    cv.hline(8, 26, 4, st[4])
    cv.hline(36, 55, 4, st[4])
    # Front roof ridge & eave shadow
    cv.hline(3, 60, 7, cw[5])
    cv.hline(3, 60, 8, st[1])

    # Overhead JR Green Header + Backlit Route Fare Map Lightbox (y=9..20)
    cv.fill_rect(3, 9, 60, 11, gr[3])
    cv.hline(3, 60, 9, gr[4])
    # White header text blocks ("きっぷうりば / TICKETS")
    for tx in (6, 9, 13, 16, 20):
        cv.hline(tx, tx + 1, 10, wh[6])
    cv.hline(42, 57, 10, gr[5])

    # Backlit Route Fare Map frame (y=12..19, x=4..59)
    cv.fill_rect(4, 12, 59, 19, wh[6])
    cv.stroke_rect(4, 12, 59, 19, st[2])
    # Subtle grid tint
    for gx in range(10, 56, 8):
        cv.vline(gx, 13, 18, cw[4])
    # Color-coded Tokyo railway lines inside overhead map
    cv.hline(7, 52, 16, or_[4])          # Chuo rapid orange line
    cv.hline(14, 56, 15, yl[4])          # Sobu yellow line
    cv.stroke_rect(22, 13, 38, 18, gr[4])  # Yamanote green loop
    cv.vline(34, 13, 18, bl[4])          # Keihin-Tohoku sky blue
    cv.line(9, 18, 21, 14, rd[4])        # Metro red branch
    # Station nodes
    for nx, ny in ((15, 16), (22, 16), (30, 13), (34, 16), (38, 15), (46, 16)):
        cv.set(nx, ny, wh[6])
    cv.fill_rect(29, 15, 30, 16, rd[3])  # "You Are Here" hub dot

    # Recessed canopy soffit overhang above vending consoles (y=20..21)
    cv.hline(3, 60, 20, st[2])
    cv.hline(3, 60, 21, ku[1])

    # Twin JR Touchscreen Ticket Vending Machines (Left: x=4..30, Right: x=33..59)
    # Center stainless divider mullion (x=31..32)
    cv.fill_rect(31, 21, 32, 44, st[4])
    cv.vline(31, 21, 44, st[5])

    for m_idx, mx0 in enumerate((4, 33)):
        mx1 = mx0 + 26
        # Vibrant JR Green outer face bezel (y=22..33)
        cv.fill_rect(mx0, 22, mx1, 33, gr[3])
        cv.vline(mx0, 22, 33, gr[4])
        cv.vline(mx1, 22, 33, gr[1])
        cv.hline(mx0, mx1, 22, gr[4])

        # Unit number badge & top status lamp
        cv.fill_rect(mx0 + 1, 23, mx0 + 3, 24, ku[1])
        cv.set(mx0 + 2, 23, wh[6])
        # Second machine has reserved-seat purple/blue sub-badge
        if m_idx == 1:
            cv.fill_rect(mx0 + 5, 23, mx0 + 11, 24, nv[3])
            cv.hline(mx0 + 6, mx0 + 10, 23, cw[5])
        else:
            cv.fill_rect(mx0 + 5, 23, mx0 + 11, 24, gr[1])
            cv.hline(mx0 + 6, mx0 + 10, 23, gr[5])

        # Inner silver instrument panel (x=mx0+2..mx1-2, y=25..33)
        cv.fill_rect(mx0 + 2, 25, mx1 - 2, 33, st[4])

        # Recessed angled Touchscreen LCD (12x7px: mx0+3..mx0+14, y=26..32)
        cv.fill_rect(mx0 + 3, 26, mx0 + 14, 32, ku[1])
        cv.fill_rect(mx0 + 4, 27, mx0 + 13, 31, gl[6])
        cv.hline(mx0 + 4, mx0 + 13, 27, bl[3])  # UI top bar
        # Touch UI fare tiles
        cv.fill_rect(mx0 + 5, 29, mx0 + 7, 30, gr[4])
        cv.fill_rect(mx0 + 9, 29, mx0 + 11, 30, or_[4])
        cv.set(mx0 + 12, 30, bl[4])

        # Right payment cluster (mx0+16..mx1-3): IC pad, bill slot, coin funnel, pinpad
        # Glowing blue IC card cradle
        cv.fill_rect(mx0 + 16, 26, mx0 + 19, 28, bl[4])
        cv.set(mx0 + 17, 27, cw[5])
        # Bill slot with green LED
        cv.hline(mx0 + 21, mx0 + 23, 26, gr[5])
        cv.hline(mx0 + 21, mx0 + 23, 27, ku[0])
        # Paper ticket / magnetic card slot & coin cup
        cv.hline(mx0 + 16, mx0 + 19, 30, ku[0])
        cv.set(mx0 + 16, 29, yl[4])
        cv.fill_rect(mx0 + 21, 29, mx0 + 23, 31, st[5])
        cv.set(mx0 + 22, 30, ku[1])

    # Protruding 3/4 waist-level stainless customer shelf across both machines (y=34..36)
    cv.fill_rect(3, 34, 60, 35, st[6])
    cv.hline(3, 60, 35, st[4])
    cv.hline(3, 60, 36, st[1])

    # Lower brushed-steel cabinet base with ticket/change scoop (y=37..44)
    for mx0 in (4, 33):
        mx1 = mx0 + 26
        cv.fill_rect(mx0, 37, mx1, 43, st[4])
        cv.vline(mx0, 37, 43, gr[2])
        cv.vline(mx1, 37, 43, gr[2])
        # Recessed dark ticket & coin return tray
        cv.fill_rect(mx0 + 5, 38, mx0 + 15, 41, ku[1])
        cv.hline(mx0 + 6, mx0 + 14, 41, st[5])
        cv.set(mx0 + 8, 39, pk[4])  # tiny pink ticket stub gleam
        # Receipt / speaker grille
        cv.fill_rect(mx0 + 18, 38, mx0 + 22, 41, st[2])
        cv.set(mx0 + 19, 39, ku[0])
        cv.set(mx0 + 21, 39, ku[0])

    # Bottom recessed kickplate
    cv.fill_rect(3, 43, 60, 44, ku[1])

    cv.save("jp-j15-ticket-vending-2")


# ---------------------------------------------------------------------------
# 4. jp-j15-fare-adjust-mch (3x3 = 48x48, Class A)
# Bright yellow-header Japanese train-station fare adjustment and IC-card
# top-up kiosk beside exit gates.
# ---------------------------------------------------------------------------
def gen_fare_adjust_mch() -> None:
    cv = Canvas(48, 48)
    yl = P["yellow"]
    or_ = P["orange"]
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    gr = P["green"]
    rd = P["red"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Ground drop shadow
    cv.drop_shadow(8, 44, 45, 47, P["pavement"][0])
    cv.drop_shadow(42, 8, 44, 45, P["pavement"][0])

    # Main kiosk silhouette (x=6..41, y=2..45 -> 36x44px)
    cv.fill_rect(6, 2, 41, 45, ku[0])

    # Class A 3/4 Top Plane (y=3..8, 6px deep rectangular top surface)
    cv.fill_rect(7, 3, 40, 6, st[5])
    cv.hline(7, 40, 3, st[6])
    cv.vline(7, 3, 8, yl[5])
    # Front yellow canopy cap strip on top plane (y=6..8)
    cv.fill_rect(7, 6, 40, 8, yl[4])
    cv.hline(7, 40, 8, yl[5])  # 1px bright front top edge
    cv.hline(7, 40, 9, yl[1])  # 1px eave shadow

    # Bright Yellow Illuminated Header Signboard ("のりこし精算 / FARE ADJUST", y=10..16)
    cv.fill_rect(7, 10, 40, 16, yl[4])
    cv.fill_rect(8, 11, 39, 15, yl[5])
    # Red arrow / icon square on left of yellow header
    cv.fill_rect(9, 11, 13, 15, rd[3])
    cv.hline(10, 12, 13, wh[6])
    cv.set(11, 12, wh[6])
    cv.set(11, 14, wh[6])
    # Crisp dark pixel kanji/label blocks ("精 算") on bright yellow header
    for kx in (16, 18, 21, 23, 27, 29, 32, 35):
        cv.vline(kx, 12, 14, ku[0])
    cv.hline(16, 19, 12, ku[0])
    cv.hline(21, 24, 13, ku[0])
    cv.hline(27, 30, 12, ku[0])
    cv.hline(32, 36, 14, ku[1])

    # Recessed Kiosk Console Bay (y=17..32) flanked by yellow side cheeks
    cv.hline(7, 40, 17, ku[1])
    # Left & right yellow structural side cheeks
    cv.fill_rect(7, 18, 9, 32, yl[4])
    cv.vline(7, 18, 32, yl[5])
    cv.fill_rect(38, 18, 40, 32, yl[3])
    cv.vline(40, 18, 32, or_[2])

    # Inner brushed silver instrument recess (x=10..37, y=18..32)
    cv.fill_rect(10, 18, 37, 32, st[4])
    cv.hline(10, 37, 18, st[2])

    # Angled Touchscreen Monitor (x=12..24, y=20..29)
    cv.fill_rect(12, 20, 24, 29, ku[1])
    cv.fill_rect(13, 21, 23, 28, gl[6])
    cv.hline(13, 23, 21, yl[3])  # yellow header bar on UI
    # Charge / Fare Adjust buttons on screen
    cv.fill_rect(14, 23, 17, 25, yl[4])
    cv.fill_rect(19, 23, 22, 25, bl[4])
    cv.hline(14, 22, 27, st[4])

    # Right payment & IC reader cluster (x=26..36, y=20..30)
    # Glowing blue IC card tray
    cv.fill_rect(26, 20, 31, 23, bl[3])
    cv.fill_rect(27, 21, 30, 22, bl[5])
    cv.set(28, 21, cw[5])
    # Bill acceptor with green LED
    cv.hline(33, 35, 20, gr[5])
    cv.hline(33, 35, 21, ku[0])
    # Orange magnetic ticket slot
    cv.fill_rect(26, 25, 30, 27, or_[4])
    cv.hline(27, 29, 26, ku[0])
    # Coin funnel bowl
    cv.fill_rect(32, 25, 35, 28, st[5])
    cv.fill_rect(33, 26, 34, 27, ku[1])
    # Assistance call button
    cv.set(27, 29, rd[4])
    cv.hline(29, 34, 29, st[2])

    # Protruding 3/4 waist shelf ledge (x=6..41, y=32..34)
    cv.fill_rect(7, 32, 40, 33, st[6])
    cv.hline(7, 40, 33, yl[4])
    cv.hline(7, 40, 34, yl[1])

    # Lower Cabinet Base (y=35..44)
    cv.fill_rect(7, 35, 9, 43, yl[3])
    cv.fill_rect(38, 35, 40, 43, yl[2])
    cv.fill_rect(10, 35, 37, 43, st[4])
    cv.vline(10, 35, 43, st[5])

    # Recessed dark change/ticket return pocket (x=14..26, y=37..41)
    cv.fill_rect(14, 37, 26, 41, ku[1])
    cv.hline(15, 25, 41, st[5])
    cv.set(17, 39, yl[4])  # adjusted exit ticket stub

    # Speaker louver grille (x=29..34, y=37..40)
    for sy in (37, 39):
        cv.hline(29, 34, sy, st[2])

    # Dark kickplate (y=43..44)
    cv.fill_rect(7, 43, 40, 44, ku[1])

    cv.save("jp-j15-fare-adjust-mch")


# ---------------------------------------------------------------------------
# 5. jp-j15-station-office-w (4x3 = 64x48, Class A)
# Unmanned bright Japanese station attendant glass booth and green ticket
# reservation window with microphone grille and timetable binders. NO people.
# ---------------------------------------------------------------------------
def gen_station_office_w() -> None:
    cv = Canvas(64, 48)
    st = P["steel"]
    ku = P["kuro"]
    gr = P["green"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    cr = P["cream"]
    cn = P["concrete"]
    tl_r = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    wd = P["wood"]

    # Ground drop shadow
    cv.drop_shadow(4, 45, 63, 47, P["pavement"][0])
    cv.drop_shadow(61, 8, 63, 46, P["pavement"][0])

    # Booth architectural silhouette (x=2..61, y=2..45)
    cv.fill_rect(2, 2, 61, 45, st[0])

    # Class A 3/4 Top Roof Slab (y=3..8, 6px deep flat rectangular booth roof)
    cv.fill_rect(3, 3, 60, 8, cn[5])
    cv.hline(3, 60, 3, cn[6])
    cv.vline(3, 3, 8, cn[6])
    cv.vline(60, 3, 8, cn[4])
    cv.stroke_rect(10, 4, 28, 6, cn[4])
    cv.stroke_rect(35, 4, 53, 6, cn[4])
    cv.hline(3, 60, 8, cw[5])  # 1px crisp front roof edge
    cv.hline(3, 60, 9, st[1])  # 1px eave shadow

    # Header Sign Fascia (y=10..15): Left = Navy Station Office, Right = JR Green Midori-no-Madoguchi
    # Left fascia (x=3..24)
    cv.fill_rect(3, 10, 24, 15, nv[2])
    cv.hline(3, 24, 10, nv[3])
    cv.fill_rect(5, 11, 8, 14, bl[4])
    cv.set(6, 12, wh[6])
    cv.set(7, 13, wh[6])
    for tx in (11, 14, 17, 20):
        cv.hline(tx, tx + 1, 12, cw[5])

    # Right fascia (x=25..60): Iconic JR Midori-no-Madoguchi emerald green backlit sign
    cv.fill_rect(25, 10, 60, 15, gr[3])
    cv.hline(25, 60, 10, gr[4])
    # White/light-green reclining passenger-seat emblem badge on green sign (graphic logo, not person)
    cv.fill_rect(27, 11, 32, 14, wh[6])
    cv.line(28, 12, 30, 13, gr[3])
    cv.set(31, 13, gr[4])
    # Crisp white pixel lettering ("みどりの窓口")
    for tx in (35, 38, 41, 44, 48, 51, 55):
        cv.hline(tx, tx + 1, 12, wh[6])
        cv.set(tx, 13, gr[5])

    # Window Frame & Bright Unmanned Interior (y=16..31, x=4..59)
    cv.fill_rect(3, 16, 60, 31, st[3])
    # Two large glass window bays: Left (x=5..25, y=17..30), Right (x=28..58, y=17..30)
    # Warm-lit unmanned station office back wall inside both bays
    for wx0, wx1 in ((5, 25), (28, 58)):
        cv.fill_rect(wx0, 17, wx1, 30, cr[5])
        cv.hline(wx0, wx1, 17, cr[3])  # interior ceiling shadow
        cv.fill_rect(wx0, 27, wx1, 30, cr[3])  # interior rear desk plane

    # Left bay interior details: Shelf of colorful thick JR Jikokuhyo timetable binders!
    cv.hline(6, 22, 24, wd[3])  # wooden binder shelf
    binder_colors = [or_[4], or_[3], gr[3], bl[3], yl[4], rd[3], cr[6], bl[4]]
    for bi, bc in enumerate(binder_colors):
        bx = 7 + bi * 2
        cv.fill_rect(bx, 19, bx + 1, 23, bc)
        cv.set(bx, 20, wh[6])  # spine label tag
    # Interior wall system map plaque on right bay back wall (x=30..39, y=18..23)
    cv.fill_rect(30, 18, 39, 23, wh[6])
    cv.stroke_rect(30, 18, 39, 23, st[4])
    cv.hline(32, 37, 20, gr[4])
    cv.vline(35, 19, 22, or_[4])

    # Unmanned MARS ticket terminal angled sideways on interior desk (x=49..56, y=22..27)
    cv.fill_rect(50, 22, 56, 26, st[4])
    cv.fill_rect(51, 23, 54, 25, gl[5])
    cv.hline(49, 56, 27, st[2])

    # Brochure rack inside window (x=30..35, y=25..29)
    cv.fill_rect(30, 25, 32, 29, yl[4])
    cv.fill_rect(33, 25, 35, 29, P["pink"][4])

    # Iconic circular aluminum speaking microphone grille on main glass (cx=43, cy=23)
    cv.fill_ellipse(43, 23, 3.2, 3.2, st[5])
    cv.fill_ellipse(43, 23, 2.1, 2.1, st[3])
    cv.set(43, 23, ku[1])
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        cv.set(43 + dx, 23 + dy, st[6])
    # Semi-circular pass-through ticket scoop opening at bottom of right window (x=40..46, y=28..30)
    cv.fill_rect(40, 28, 46, 30, ku[2])
    cv.hline(41, 45, 30, st[5])

    # Crisp subtle diagonal glass specular reflections (keeping interior clear)
    cv.line(7, 28, 12, 23, cw[5])
    cv.line(30, 20, 33, 17, cw[5])
    cv.line(54, 29, 57, 26, gl[6])

    # Center aluminum window mullion (x=26..27, y=16..31)
    cv.fill_rect(26, 16, 27, 31, st[5])
    cv.vline(27, 16, 31, st[3])

    # Protruding 3/4 Customer Counter Ledge (x=2..61, y=31..34)
    cv.fill_rect(2, 31, 61, 33, cw[5])
    cv.hline(2, 61, 31, wh[6])
    cv.hline(2, 61, 33, cn[4])
    cv.hline(2, 61, 34, st[0])
    # Open orange-cover paper timetable & green reservation slip tray resting on counter ledge
    cv.fill_rect(9, 31, 15, 33, or_[4])
    cv.fill_rect(10, 31, 14, 32, wh[6])
    cv.fill_rect(48, 31, 52, 32, gr[4])

    # Lower Tiled & Brushed-Steel Architectural Skirt Wall (y=35..44)
    cv.fill_rect(3, 35, 60, 43, tl_r[6])
    cv.hline(3, 60, 35, tl_r[3])  # counter underside shadow
    # JR Green decorative horizontal band across lower wall
    cv.fill_rect(3, 38, 60, 39, gr[3])
    # Vertical tile panel joints
    for jx in (14, 26, 38, 50):
        cv.vline(jx, 36, 37, tl_r[4])
        cv.vline(jx, 40, 42, tl_r[4])

    # Dark recessed kickplate (y=43..44)
    cv.fill_rect(3, 43, 60, 44, ku[1])

    cv.save("jp-j15-station-office-w")


# ---------------------------------------------------------------------------
# 6. jp-j15-route-map-board (4x2 = 64x32, Class A)
# Backlit wide Tokyo urban Japanese railway network route-and-fare map board
# displaying color-coded train lines and station nodes.
# ---------------------------------------------------------------------------
def gen_route_map_board() -> None:
    cv = Canvas(64, 32)
    st = P["steel"]
    ku = P["kuro"]
    nv = P["navy"]
    gr = P["green"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    rd = P["red"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground/wall projection shadow
    cv.drop_shadow(4, 29, 63, 31, P["pavement"][0])
    cv.drop_shadow(61, 6, 63, 30, P["pavement"][0])

    # Lightbox Cabinet Silhouette (x=2..61, y=2..29)
    cv.fill_rect(2, 2, 61, 29, st[0])

    # Class A 3/4 Top Metallic Lightbox Housing (y=3..7 -> 5px flat top + edge y=7 + eave y=8)
    cv.fill_rect(3, 3, 60, 7, st[5])
    cv.hline(3, 60, 3, st[6])
    cv.vline(3, 3, 7, st[6])
    cv.vline(60, 3, 7, st[4])
    cv.vline(21, 3, 6, st[4])
    cv.vline(42, 3, 6, st[4])
    cv.hline(3, 60, 7, cw[5])  # 1px crisp front edge
    cv.hline(3, 60, 8, st[2])  # 1px eave shadow

    # Front Dark-Silver Bezel & Navy Header Bar (y=9..28)
    cv.fill_rect(3, 9, 60, 28, st[2])
    cv.fill_rect(4, 9, 59, 11, nv[2])
    # JR Green line square icon + crisp white header bars ("近郊路線図 / FARE & ROUTE MAP")
    cv.fill_rect(5, 9, 8, 11, gr[4])
    cv.set(6, 10, wh[6])
    for tx in (11, 14, 17, 20, 24, 28):
        cv.hline(tx, tx + 1, 10, wh[6])
    cv.hline(46, 57, 10, cw[4])

    # Bright Backlit Map Display Area (x=4..59, y=12..27)
    cv.fill_rect(4, 12, 59, 27, wh[6])
    cv.stroke_rect(4, 12, 59, 27, cw[3])

    # Subtle Tokyo Bay water tint in bottom-right corner of map (x=37..46, y=23..26)
    cv.fill_rect(37, 24, 46, 26, cw[4])
    cv.fill_rect(39, 25, 46, 26, bl[5])

    # Color-Coded Tokyo Commuter Rail Network Lines:
    # 1) Yamanote Green Loop (x=19..35, y=14..24)
    cv.stroke_rect(19, 14, 35, 24, gr[4])
    cv.set(19, 14, wh[6])
    cv.set(35, 14, wh[6])
    cv.set(19, 24, wh[6])
    cv.set(35, 24, wh[6])

    # 2) Sobu Yellow Line across center-north (x=7..45, y=17)
    cv.hline(7, 45, 17, yl[4])

    # 3) Chuo Rapid Orange Line cutting straight across loop (x=6..35, y=19)
    cv.hline(6, 35, 19, or_[4])

    # 4) Keihin-Tohoku Sky-Blue Line running north-south on east side (x=32, y=13..26)
    cv.vline(32, 13, 26, bl[4])
    cv.hline(14, 32, 26, bl[4])

    # 5) Saikyo / Shonan-Shinjuku Teal Line on west side (x=19, y=13..26)
    cv.vline(16, 13, 25, tl[3])
    cv.line(16, 16, 19, 19, tl[3])

    # 6) Metro Marunouchi Red Line arc
    cv.hline(10, 27, 22, rd[4])
    cv.vline(27, 16, 22, rd[4])

    # Crisp White Interchange Station Nodes & Red "You Are Here" Hub
    nodes = [
        (10, 19), (16, 17), (19, 17), (19, 19), (19, 22),
        (27, 14), (27, 19), (32, 17), (32, 22), (35, 17),
        (41, 17), (32, 25),
    ]
    for nx, ny in nodes:
        cv.set(nx, ny, wh[6])
        cv.set(nx, ny - 1, ku[3])

    # Prominent Red "現在地 / YOU ARE HERE" Interchange Marker
    cv.fill_rect(34, 18, 36, 20, rd[3])
    cv.set(35, 19, wh[6])

    # Right-side Fare Table & Line Legend Column (x=48..58, y=13..26)
    cv.vline(47, 13, 26, cw[2])
    cv.fill_rect(48, 13, 58, 26, cw[5])
    legend_colors = [gr[4], or_[4], bl[4], yl[4], rd[4], tl[3]]
    for li, lc in enumerate(legend_colors):
        ly = 14 + li * 2
        cv.fill_rect(49, ly, 50, ly, lc)
        cv.hline(52, 57, ly, cw[2] if li % 2 == 0 else st[4])

    # Bottom brushed metallic frame rail
    cv.hline(3, 60, 28, st[4])

    cv.save("jp-j15-route-map-board")


# ---------------------------------------------------------------------------
# 7. jp-j15-depart-led-board (4x2 = 64x32, Class A)
# Hanging dark-metal Japanese station concourse LED departure display showing
# glowing orange, green and red train times, types and track numbers.
# ---------------------------------------------------------------------------
def gen_depart_led_board() -> None:
    cv = Canvas(64, 32)
    ku = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    gr = P["green"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Subtle bottom projection shadow
    cv.drop_shadow(5, 29, 62, 30, P["pavement"][0])

    # Twin ceiling suspension steel struts (x=12..15 & x=48..51, y=0..3)
    for sx in (12, 48):
        cv.fill_rect(sx, 0, sx + 3, 3, ku[0])
        cv.fill_rect(sx + 1, 0, sx + 2, 3, st[4])
        cv.vline(sx + 1, 0, 3, st[5])

    # Main Dark-Metal Sign Cabinet Silhouette (x=2..61, y=3..28)
    cv.fill_rect(2, 3, 61, 28, ku[0])

    # Class A 3/4 Top Dark-Metal Cabinet Plane (y=4..8 -> 5px deep top + edge y=8 + visor shadow y=9)
    cv.fill_rect(3, 4, 60, 8, ku[3])
    cv.hline(3, 60, 4, ku[4])
    cv.vline(3, 4, 8, ku[4])
    cv.vline(60, 4, 8, ku[2])
    # Top mounting flange plates where ceiling struts bolt in
    for sx in (11, 47):
        cv.fill_rect(sx, 4, sx + 5, 6, st[3])
        cv.hline(sx, sx + 5, 4, st[5])
    # Crisp front top lip & visor overhang shadow
    cv.hline(3, 60, 8, ku[5])
    cv.hline(3, 60, 9, ku[1])

    # Column Header Strip across top of display face (y=10..12, x=4..59)
    cv.fill_rect(4, 10, 59, 12, nv[1])
    # JR Green line badge on far left ("JR 山手·中央")
    cv.fill_rect(4, 10, 8, 12, gr[3])
    cv.hline(5, 7, 11, wh[6])
    # White column labels: Track | Type | Time | Destination | Cars
    for lx1, lx2 in ((10, 12), (15, 20), (24, 31), (36, 46), (52, 57)):
        cv.hline(lx1, lx2, 11, cw[5])

    # Deep Charcoal Recessed 3-Color LED Matrix Window (x=4..59, y=13..26)
    cv.fill_rect(4, 13, 59, 26, ku[0])
    cv.stroke_rect(3, 9, 60, 27, ku[2])

    # Helper for crisp 3px-tall LED pixel digits / glyphs
    def led_digit_block(x: int, y: int, pattern: list[str], color: RGBA) -> None:
        for dy, row in enumerate(pattern):
            for dx, ch in enumerate(row):
                if ch == "#":
                    cv.set(x + dx, y + dy, color)

    # --- ROW 1 (y=14..16): Track [1] | RED Special Rapid | ORANGE 10:15 | GREEN Tokyo | 10 Cars ---
    cv.fill_rect(5, 14, 7, 16, yl[4])
    cv.vline(6, 14, 16, ku[0])  # Track "1"
    # Red Express/Rapid badge (x=10..18)
    cv.fill_rect(10, 14, 18, 16, rd[2])
    cv.hline(11, 13, 15, rd[5])
    cv.hline(15, 17, 15, yl[5])
    # Time "10:15" in glowing orange-amber LEDs (x=21..33)
    led_digit_block(21, 14, ["#.###.#.###", "#.#.#...#..", "#.###.#.###"], or_[5])
    cv.set(26, 14, yl[5])
    cv.set(26, 16, yl[5])
    # Destination kanji in glowing green LEDs (x=35..49)
    led_digit_block(35, 14, ["###.#.###.###", ".#..#.###.#.#", "###.#.#.#.###"], gr[5])
    # Car count / track status in amber (x=52..58)
    led_digit_block(52, 14, ["#.###", "#.#.#", "#.###"], or_[4])

    # Subtle scanline divider
    cv.hline(4, 59, 17, ku[1])

    # --- ROW 2 (y=18..20): Track [2] | GREEN Local | ORANGE 10:22 | ORANGE Shinjuku | On-time ---
    cv.fill_rect(5, 18, 7, 20, gr[4])
    cv.set(6, 18, wh[6])
    cv.set(6, 20, wh[6])
    # Green Local badge (x=10..18)
    cv.fill_rect(10, 18, 18, 20, gr[2])
    cv.hline(11, 13, 19, gr[5])
    cv.hline(15, 17, 19, gr[5])
    # Time "10:24" in glowing amber (x=21..33)
    led_digit_block(21, 18, ["#.###...###", "#.#.#.#..##", "#.###...#.#"], or_[5])
    cv.set(26, 18, yl[5])
    cv.set(26, 20, yl[5])
    # Destination in glowing orange/yellow LEDs (x=35..49)
    led_digit_block(35, 18, ["###.###.###.#", ".##.#.#..#..#", "###.###.###.#"], yl[4])
    # Green departure arrow / triangle on right (x=53..57)
    cv.hline(53, 57, 19, gr[5])
    cv.set(56, 18, gr[4])
    cv.set(56, 20, gr[4])

    cv.hline(4, 59, 21, ku[1])

    # --- ROW 3 (y=22..24): Scrolling 3-color Notice / Next Limited Express ---
    cv.fill_rect(5, 22, 7, 24, rd[4])
    cv.set(6, 23, wh[6])
    # Red Limited Express badge
    cv.fill_rect(10, 22, 18, 24, or_[2])
    cv.hline(11, 17, 23, rd[5])
    # Scrolling green & yellow information ticker dots across x=21..58
    ticker = "##.#.###..##.###..#.##.###..##.###.#"
    for ti, ch in enumerate(ticker):
        if ch == "#":
            c = yl[5] if (ti % 7 < 3) else (gr[5] if ti % 2 == 0 else or_[4])
            cv.set(21 + ti, 23, c)
            if ti % 4 == 0:
                cv.set(21 + ti, 22, gr[4])

    # Bottom dark metallic frame edge
    cv.hline(4, 59, 26, ku[1])
    cv.hline(3, 60, 27, ku[3])

    cv.save("jp-j15-depart-led-board")


# ---------------------------------------------------------------------------
# 8. jp-j15-coin-locker-bk (4x3 = 64x48, Class A)
# Tall metallic grey-and-blue Japanese train-station coin-locker bank with
# small, medium and large doors and central digital touch terminal.
# ---------------------------------------------------------------------------
def gen_coin_locker_bk() -> None:
    cv = Canvas(64, 48)
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    rd = P["red"]
    yl = P["yellow"]

    # Ground drop shadow
    cv.drop_shadow(4, 45, 63, 47, P["pavement"][0])
    cv.drop_shadow(61, 8, 63, 46, P["pavement"][0])

    # Outer Steel Cabinet Bank Silhouette (x=2..61, y=2..45)
    cv.fill_rect(2, 2, 61, 45, st[0])

    # Class A 3/4 Top Metallic Roof Plane (y=3..8 -> 6px flat rectangular top)
    cv.fill_rect(3, 3, 60, 8, st[5])
    cv.hline(3, 60, 3, st[6])
    cv.vline(3, 3, 8, st[6])
    cv.vline(60, 3, 8, st[4])
    # Modular bank roof seams matching locker columns
    for sx in (14, 25, 38, 49):
        cv.vline(sx, 3, 7, st[3])
    cv.hline(3, 60, 8, cw[5])  # 1px crisp front roof edge
    cv.hline(3, 60, 9, st[2])  # 1px eave shadow

    # Railway Blue Header Fascia with Suitcase Icon & IC Badge (y=10..12)
    cv.fill_rect(3, 10, 60, 12, bl[2])
    cv.hline(3, 60, 10, bl[3])
    # Tiny white suitcase pictogram at x=5..8
    cv.fill_rect(5, 11, 8, 12, wh[6])
    cv.hline(6, 7, 10, wh[6])
    # Header text blocks + green IC badge
    for tx in (11, 15, 19, 23, 41, 45, 49):
        cv.hline(tx, tx + 2, 11, cw[5])
    cv.fill_rect(54, 10, 58, 12, gr[3])
    cv.hline(55, 57, 11, wh[6])

    # Inner locker chassis background (x=3..60, y=13..42)
    cv.fill_rect(3, 13, 60, 42, st[2])

    def draw_locker_door(x0: int, y0: int, x1: int, y1: int, occupied: bool, blue_tint: bool = False) -> None:
        base = cw[3] if blue_tint else st[5]
        hi = cw[5] if blue_tint else st[6]
        sh = cw[1] if blue_tint else st[3]
        cv.fill_rect(x0, y0, x1, y1, base)
        cv.hline(x0, x1, y0, hi)
        cv.vline(x0, y0, y1, hi)
        cv.hline(x0, x1, y1, sh)
        cv.vline(x1, y0, y1, sh)
        # Number tag plate at top-left
        cv.fill_rect(x0 + 1, y0 + 1, x0 + 3, y0 + 1, bl[3])
        # Recessed handle & LED occupancy indicator on right
        ym = (y0 + y1) // 2
        cv.vline(x1 - 2, ym - 1, ym + 1, ku[2])
        cv.set(x1 - 1, ym, rd[4] if occupied else gr[4])
        # Louver air vents on taller doors
        if (y1 - y0) >= 8:
            cv.hline(x0 + 2, x0 + 5, y0 + 3, sh)
            cv.hline(x0 + 2, x0 + 5, y0 + 5, sh)

    # Col 1 (x=4..13): 4 Small Locker Doors
    small_ys = [(13, 19), (21, 27), (29, 35), (37, 42)]
    for i, (y0, y1) in enumerate(small_ys):
        draw_locker_door(4, y0, 13, y1, occupied=(i in (0, 2)), blue_tint=False)

    # Col 2 (x=15..24): 3 Medium Locker Doors
    med_ys = [(13, 21), (23, 32), (34, 42)]
    for i, (y0, y1) in enumerate(med_ys):
        draw_locker_door(15, y0, 24, y1, occupied=(i == 1), blue_tint=True)

    # Col 3 (x=26..37): Central Blue IC-Card Digital Touch Terminal
    cv.fill_rect(26, 13, 37, 42, bl[2])
    cv.vline(26, 13, 42, bl[3])
    cv.vline(37, 13, 42, bl[1])
    # Top terminal status header
    cv.fill_rect(28, 14, 35, 15, yl[4])
    # Glowing Touchscreen LCD (x=28..35, y=17..23)
    cv.fill_rect(27, 16, 36, 24, ku[1])
    cv.fill_rect(28, 17, 35, 23, gl[6])
    cv.hline(28, 35, 17, bl[4])
    cv.fill_rect(29, 19, 31, 21, bl[4])
    cv.fill_rect(33, 19, 34, 21, gr[4])
    # Glowing Blue IC Tap Reader + Coin/Bill Slot (y=26..29)
    cv.fill_rect(28, 26, 31, 28, bl[4])
    cv.set(29, 27, cw[5])
    cv.set(30, 27, bl[5])
    cv.hline(33, 35, 26, gr[5])
    cv.hline(33, 35, 27, ku[0])
    cv.set(34, 29, st[5])
    # Receipt & change return pocket (y=31..35)
    cv.fill_rect(28, 31, 35, 35, ku[1])
    cv.hline(29, 34, 35, st[4])
    # Lower blue service door
    cv.stroke_rect(28, 37, 35, 41, bl[1])

    # Col 4 (x=39..48): 3 Medium Locker Doors
    for i, (y0, y1) in enumerate(med_ys):
        draw_locker_door(39, y0, 48, y1, occupied=(i in (0, 2)), blue_tint=True)

    # Col 5 (x=50..59): 2 Tall Large Carry-On Suitcase Locker Doors
    large_ys = [(13, 27), (29, 42)]
    for i, (y0, y1) in enumerate(large_ys):
        draw_locker_door(50, y0, 59, y1, occupied=(i == 0), blue_tint=False)
        # Tiny blue suitcase decal in center of large locker doors
        sy = y0 + 8
        cv.fill_rect(53, sy, 55, sy + 2, bl[3])
        cv.set(54, sy - 1, bl[3])

    # Recessed dark steel plinth base (y=43..44)
    cv.fill_rect(3, 43, 60, 44, ku[1])

    cv.save("jp-j15-coin-locker-bk")


# ---------------------------------------------------------------------------
# 9. jp-j15-stamp-rally-st (2x3 = 32x48, Class A)
# Warm wooden Japanese train-station souvenir eki-stamp podium holding a red
# ink pad, chained rubber stamp and stamp book.
# ---------------------------------------------------------------------------
def gen_stamp_rally_st() -> None:
    cv = Canvas(32, 48)
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    rd = P["red"]
    gr = P["green"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    yl = P["yellow"]

    # Ground drop shadow
    cv.drop_shadow(6, 44, 29, 47, P["pavement"][0])
    cv.drop_shadow(27, 18, 29, 45, P["pavement"][0])

    # Upright Rear Wooden Header Signboard (x=6..25, y=2..14)
    cv.fill_rect(6, 2, 25, 14, wd[0])
    # 3px 3/4 wooden top rail on signboard (y=3..5)
    cv.fill_rect(7, 3, 24, 5, cd[4])
    cv.hline(7, 24, 3, cd[5])
    cv.hline(7, 24, 5, wd[4])
    # Signboard plaque face (y=6..13, x=7..24)
    cv.fill_rect(7, 6, 24, 13, wd[3])
    cv.fill_rect(8, 7, 23, 12, cr[5])
    # Green railway stamp header band & miniature red circular eki-stamp emblem
    cv.hline(8, 23, 7, gr[3])
    cv.fill_rect(9, 9, 12, 11, rd[3])
    cv.set(10, 10, cr[6])
    for tx in (14, 17, 20):
        cv.hline(tx, tx + 1, 9, wd[2])
        cv.hline(tx, tx + 1, 11, gr[2])

    # Class A 3/4 Warm Wooden Podium Desktop (x=4..27, y=14..23 -> 10px deep tabletop!)
    cv.fill_rect(4, 14, 27, 24, wd[0])
    cv.fill_rect(5, 15, 26, 22, cd[4])
    cv.hline(5, 26, 15, cd[5])
    cv.vline(5, 15, 22, cd[5])
    cv.vline(26, 15, 22, cd[3])
    # Subtle wood grain lines on desktop
    cv.hline(7, 16, 17, cd[3])
    cv.hline(14, 24, 20, cd[3])
    # Front bevel edge & eave shadow
    cv.hline(5, 26, 23, cd[6])
    cv.hline(5, 26, 24, wd[1])

    # --- Props on the Wooden Podium Desktop ---
    # 1) Open cream Eki-Stamp Notebook on left (x=6..14, y=16..21)
    cv.fill_rect(6, 16, 14, 21, wd[2])     # book cover rim
    cv.fill_rect(7, 17, 13, 20, cr[6])     # open cream pages
    cv.vline(10, 17, 20, cr[3])            # center spine crease
    cv.hline(8, 9, 18, cr[3])              # notes on left page
    cv.fill_rect(11, 18, 12, 19, rd[4])    # fresh red circular stamp impression!

    # 2) Open Red Ink Pad (朱肉) in center-right (x=16..20, y=18..21)
    cv.fill_rect(16, 18, 20, 21, cw_case := P["coolwhite"][4])
    cv.hline(16, 20, 21, st[3])
    cv.fill_rect(17, 19, 19, 20, rd[3])    # vivid red ink cushion
    cv.set(17, 19, rd[4])

    # 3) Upright Wooden/Rubber Eki-Stamp Handle + Silver Beaded Chain (x=22..25, y=13..19)
    cv.fill_rect(22, 17, 25, 19, ku[2])    # rubber stamp base block
    cv.hline(22, 25, 17, cd[5])            # wooden stamp mount
    cv.fill_rect(23, 14, 24, 16, wd[3])    # vertical handle stem
    cv.fill_rect(22, 13, 25, 14, wd[4])    # round wooden knob top
    cv.hline(23, 24, 13, cd[5])
    # Fine glinting silver chain draping from stamp to front-right corner anchor
    for cx, cy in ((25, 16), (26, 18), (25, 20), (24, 21), (22, 21)):
        cv.set(cx, cy, st[5])

    # Wooden Podium Pedestal Body (x=5..26, y=25..41)
    cv.fill_rect(5, 25, 26, 41, wd[0])
    cv.fill_rect(6, 25, 25, 41, wd[4])
    cv.vline(6, 25, 41, cd[4])
    cv.vline(25, 25, 41, wd[2])
    # Recessed framed wooden panel (x=8..23, y=26..39)
    cv.stroke_rect(8, 26, 23, 39, wd[2])
    cv.fill_rect(9, 27, 22, 38, wd[3])

    # Crisp "駅スタンプラリー" Heritage Poster mounted on front panel (x=10..21, y=28..37)
    cv.fill_rect(10, 28, 21, 37, cr[5])
    cv.hline(10, 21, 28, gr[3])
    cv.hline(10, 21, 29, gr[4])
    # Red circular commemorative stamp emblem on poster
    cv.stroke_rect(13, 31, 18, 35, rd[3])
    cv.fill_rect(14, 32, 17, 34, rd[4])
    cv.hline(15, 16, 33, cr[6])
    cv.set(11, 36, yl[4])
    cv.hline(13, 19, 36, wd[2])

    # Stepped Wooden Plinth Base (x=4..27, y=41..45)
    cv.fill_rect(4, 41, 27, 45, wd[0])
    cv.fill_rect(5, 41, 26, 42, cd[4])
    cv.hline(5, 26, 41, cd[5])
    cv.fill_rect(5, 43, 26, 44, wd[2])

    cv.save("jp-j15-stamp-rally-st")


# ---------------------------------------------------------------------------
# 10. jp-j15-station-clock-w (2x2 = 32x32, Class A)
# Classic crisp white-faced Japanese railway station wall clock paired with a
# blue-and-yellow directional track arrow plaque.
# ---------------------------------------------------------------------------
def gen_station_clock_w() -> None:
    cv = Canvas(32, 32)
    st = P["steel"]
    ku = P["kuro"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Bottom-right projection shadow
    cv.drop_shadow(4, 29, 30, 31, P["pavement"][0])
    cv.drop_shadow(29, 6, 30, 29, P["pavement"][0])

    # Top mounting brackets (x=7..9 and x=22..24, y=0..2)
    for bx in (7, 22):
        cv.fill_rect(bx, 0, bx + 2, 2, st[0])
        cv.vline(bx + 1, 0, 2, st[5])

    # Main Station Clock & Track Plaque Cabinet Silhouette (x=2..29, y=2..29)
    cv.fill_rect(2, 2, 29, 29, st[0])

    # Class A 3/4 Top Brushed-Steel Housing Plane (y=3..6 -> 4px interior + top outline = 5px cap)
    cv.fill_rect(3, 3, 28, 6, st[5])
    cv.hline(3, 28, 3, st[6])
    cv.vline(3, 3, 6, st[6])
    cv.vline(28, 3, 6, st[4])
    cv.hline(9, 22, 4, st[4])
    cv.hline(3, 28, 6, cw[5])  # 1px crisp front top edge
    cv.hline(3, 28, 7, st[2])  # 1px eave shadow

    # Upper Clock Module Bay (x=3..28, y=8..20)
    cv.fill_rect(3, 8, 28, 20, st[4])
    cv.vline(3, 8, 20, st[5])
    # JR Green station pinstripe & chime speaker grille flanking the clock
    cv.hline(3, 8, 14, gr[3])
    cv.hline(23, 28, 14, gr[3])
    for sx in (5, 7, 24, 26):
        cv.set(sx, 11, st[2])
        cv.set(sx, 17, st[2])

    # Classic Crisp White-Faced Circular Railway Clock (exact integer center=(15, 14), 13x13px)
    cx_c, cy_c = 15, 14
    bezel_hw = {6: 2, 5: 4, 4: 5, 3: 5, 2: 6, 1: 6, 0: 6}
    dial_hw = {5: 2, 4: 4, 3: 4, 2: 5, 1: 5, 0: 5}
    for dy in range(-6, 7):
        hw = bezel_hw[abs(dy)]
        c_rim = st[2] if dy < 0 else st[1]
        cv.hline(cx_c - hw, cx_c + hw, cy_c + dy, c_rim)
    # Top-left metallic bezel specular highlight
    cv.hline(cx_c - 2, cx_c + 1, cy_c - 6, st[6])
    cv.hline(cx_c - 4, cx_c - 3, cy_c - 5, st[5])
    cv.set(cx_c - 5, cy_c - 4, st[5])

    # Crisp bright white clock dial with subtle top inner rim shadow
    for dy in range(-5, 6):
        hw = dial_hw[abs(dy)]
        cv.hline(cx_c - hw, cx_c + hw, cy_c + dy, cw[5] if dy == -5 else wh[6])

    # 12, 3, 6, 9 o'clock railway hour ticks
    cv.set(cx_c, cy_c - 4, ku[2])      # 12
    cv.set(cx_c + 4, cy_c, ku[2])      # 3
    cv.set(cx_c, cy_c + 4, ku[2])      # 6
    cv.set(cx_c - 4, cy_c, ku[2])      # 9
    # Tiny green JR emblem pixel below 12 tick
    cv.set(cx_c, cy_c - 2, gr[3])

    # Crisp dark clock hands pointing to ~10:10 + red center pivot
    cv.set(cx_c - 1, cy_c - 1, ku[0])
    cv.set(cx_c - 2, cy_c - 2, ku[0])
    cv.set(cx_c + 1, cy_c - 1, ku[0])
    cv.set(cx_c + 2, cy_c - 2, ku[0])
    cv.set(cx_c + 3, cy_c - 3, ku[0])
    cv.set(cx_c, cy_c, rd[3])

    # Divider bar above directional plaque (y=21)
    cv.hline(3, 28, 21, st[1])

    # Lower Blue-and-Yellow Directional Track Arrow Plaque (x=3..28, y=22..28)
    # Left Bright Yellow Track Number Square ("[1·2]", x=3..10, y=22..28)
    cv.fill_rect(3, 22, 10, 28, yl[4])
    cv.hline(3, 10, 22, yl[5])
    # Bold dark digit "1" inside yellow badge
    cv.vline(7, 23, 27, ku[0])
    cv.set(6, 24, ku[0])
    cv.hline(6, 8, 27, ku[0])

    # Right Deep Railway-Blue Directional Arrow Sign (x=11..28, y=22..28)
    cv.fill_rect(11, 22, 28, 28, bl[2])
    cv.hline(11, 28, 22, bl[3])
    # White pixel text bars ("のりば / TRACK")
    cv.hline(12, 17, 24, wh[6])
    cv.hline(12, 16, 26, cw[4])
    # Bold glowing yellow-and-white right directional arrow (x=20..26, y=23..27)
    cv.hline(20, 25, 25, yl[5])
    cv.hline(20, 24, 24, wh[6])
    cv.set(24, 23, yl[5])
    cv.set(25, 24, yl[5])
    cv.set(26, 25, wh[6])
    cv.set(25, 26, yl[5])
    cv.set(24, 27, yl[4])

    cv.save("jp-j15-station-clock-w")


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
        "J15 Train Station Interior - Batch j15_b01 Gates, Vending, Fare Adjust & Concourse (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j15-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ticket_gate_3l()
    gen_ticket_gate_1w()
    gen_ticket_vending_2()
    gen_fare_adjust_mch()
    gen_station_office_w()
    gen_route_map_board()
    gen_depart_led_board()
    gen_coin_locker_bk()
    gen_stamp_rally_st()
    gen_station_clock_w()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
