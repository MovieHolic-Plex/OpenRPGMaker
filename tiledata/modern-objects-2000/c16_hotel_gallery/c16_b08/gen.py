#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c16_b08 (공연장·오페라극장·클래식 콘서트홀 10종)
Blank-slate 1-Pass Carbon Medium pixel-art generator locked 100% to fable-city.json.

Enforces:
- 100% locked palette (`fable-city.json`, pv=0)
- Binary alpha (`0` or `255`, av=0)
- Zero `#000000` pixels (`0px`)
- Form-Class A/B/C 3/4 top-down orthographic physical depth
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

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PALETTE_DATA = json.load(f)["ramps"]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 forbidden"
    return (r, g, b, 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in cols] for k, cols in PALETTE_DATA.items()
}
ALLOWED_RGB = {c[:3] for cols in RAMPS.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def P(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    idx = max(0, min(len(arr) - 1, idx))
    return arr[idx]


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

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
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        thickness: float = 0.24,
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        inner = max(0.0, 1.0 - thickness)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d = math.sqrt(nx * nx + ny * ny)
                if inner <= d <= 1.05:
                    self.set(x, y, col)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Opaque dark floor cast shadow shifted down-right (top-left light source)."""
        c_outer = P("asphalt", 1)
        c_core = P("asphalt", 0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_edge = x == x0 or x == x1 or y == y0 or y == y1
                self.set(x, y, c_outer if is_edge else c_core)

    def verify_strict(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Off-palette RGB {(r,g,b)} at ({x},{y})"


# ---------------------------------------------------------------------------
# 1. mo2k-c16-opera-box-seats (4x2 -> 64x32, Form-Class A)
# Row of four plush burgundy velvet fold-down theater auditorium seats
# with polished walnut armrests and brass seat numbers.
# ---------------------------------------------------------------------------
def build_opera_box_seats() -> Image.Image:
    c = Canvas(4, 2)  # 64 x 32

    # Ground shadow under entire 4-seat row + right offset
    c.ground_shadow(3, 27, 62, 30)

    # Seat centers: 4 seats between 5 walnut/cast-iron armrest stanchions
    # Armrests at x = [2..4], [16..18], [30..32], [44..46], [58..60]
    seat_spans = [(5, 15), (19, 29), (33, 43), (47, 57)]
    arm_xs = [2, 16, 30, 44, 58]

    # Backrests (Class A plush cushion + walnut arch frame: 5px 3/4 top crown y=2..6, front y=7..16)
    for idx, (sx0, sx1) in enumerate(seat_spans):
        # Walnut arched crest rail behind/around cushion
        c.hline(sx0 + 1, sx1 - 1, 2, P("darkwood", 1))
        c.hline(sx0, sx1, 3, P("floorwood", 3))
        c.set(sx0, 3, P("darkwood", 1))
        c.set(sx1, 3, P("darkwood", 1))
        # Tiny brass crest medallion at center of walnut arch
        mid = (sx0 + sx1) // 2
        c.set(mid, 3, P("yellow", 4))

        # 3/4 Top plane of plush burgundy backrest cushion (y=4..7 -> 4px velvet + 2px wood = 6px top!)
        c.hline(sx0, sx1, 4, P("maple", 5))
        c.hline(sx0, sx1, 5, P("red", 3))
        c.hline(sx0, sx1, 6, P("maple", 4))
        c.hline(sx0, sx1, 7, P("red", 4))  # 1px front shoulder highlight
        # Vertical side wood trim
        for y in range(4, 17):
            c.set(sx0, y, P("darkwood", 2))
            c.set(sx1, y, P("darkwood", 1))

        # Upright padded velvet backrest front (y=8..16)
        for y in range(8, 17):
            base_col = P("maple", 3) if y < 12 else (P("maple", 2) if y < 15 else P("maple", 1))
            for x in range(sx0 + 1, sx1):
                c.set(x, y, base_col)
            # Quilted vertical channel tufting seams & highlights
            c.set(sx0 + 2, y, P("red", 3) if y < 13 else P("maple", 3))
            c.set(mid - 2, y, P("maple", 1))
            c.set(mid - 1, y, P("red", 2) if y < 13 else P("maple", 3))
            c.set(mid + 2, y, P("maple", 1))
            c.set(mid + 3, y, P("maple", 3) if y < 12 else P("maple", 2))

        # Plush fold-down auditorium seat cushion (Class A 6px 3/4 top plane y=16..21 + front bullnose y=22..25)
        # Eave shadow from backrest at y=16
        c.hline(sx0 + 1, sx1 - 1, 16, P("maple", 0))
        for y in range(17, 22):
            tone = P("red", 3) if y in (18, 19) else P("maple", 4)
            if y == 21:
                tone = P("red", 4)  # 1px crisp front cushion edge highlight
            for x in range(sx0, sx1 + 1):
                c.set(x, y, tone)
            # Subtle velvet sheen toward top-left & seam depression
            c.set(mid, y, P("maple", 2) if y < 21 else P("maple", 3))
            c.set(sx0, y, P("maple", 2))
            c.set(sx1, y, P("maple", 1))

        # Front vertical cushion apron (y=22..25) + dark walnut under-seat pan (y=26)
        c.hline(sx0, sx1, 22, P("maple", 2))
        c.hline(sx0, sx1, 23, P("maple", 1))
        c.hline(sx0 + 1, sx1 - 1, 24, P("maple", 0))
        c.hline(sx0 + 1, sx1 - 1, 25, P("darkwood", 2))
        # Brass under-seat pivot hinge dots
        c.set(sx0 + 1, 25, P("yellow", 3))
        c.set(sx1 - 1, 25, P("yellow", 2))

    # 5 Polished walnut armrests + cast-iron stanchions + brass seat number plates
    for a_i, ax in enumerate(arm_xs):
        # Back stanchion post between seats
        c.rect(ax, 6, ax + 2, 12, P("darkwood", 1))
        c.vline(ax + 1, 6, 12, P("darkwood", 3))

        # 3/4 Walnut armrest pad top (6px deep: y=12..17)
        c.rect(ax, 12, ax + 2, 17, P("floorwood", 3))
        c.vline(ax, 12, 17, P("darkwood", 1))
        c.vline(ax + 1, 12, 16, P("floorwood", 4))
        c.set(ax + 1, 17, P("cedar", 5))  # bright front bullnose tip
        c.vline(ax + 2, 12, 17, P("darkwood", 2))

        # Front armrest nose & gleaming brass seat-number plate (y=18..21)
        c.rect(ax, 18, ax + 2, 21, P("darkwood", 2))
        if a_i < 4:
            # Brass oval number plaque on front face of left armrest for seats 1..4
            c.set(ax + 1, 19, P("yellow", 5))
            c.set(ax + 1, 20, P("yellow", 3))
        else:
            c.set(ax + 1, 19, P("floorwood", 2))

        # Ornate cast-iron aisle/center leg stanchion & brass floor flange (y=22..29)
        c.rect(ax, 22, ax + 2, 28, P("kuro", 1))
        c.vline(ax + 1, 22, 27, P("kuro", 3))
        # Decorative gold filigree dot on outer aisle standard
        if a_i in (0, 4):
            c.set(ax + 1, 24, P("yellow", 3))
            c.set(ax + 1, 25, P("yellow", 2))
        # Flared floor foot bolted to floor
        c.hline(ax, ax + 2, 28, P("kuro", 2))
        c.hline(ax, ax + 2, 29, P("kuro", 0))
        c.set(ax + 1, 28, P("yellow", 3))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c16-ticket-box-off (3x3 -> 48x48, Form-Class A)
# Ornate dark-wood and brass theater box-office ticket booth
# with arched speaking grille, LED showtime marquee, and ticket roll.
# ---------------------------------------------------------------------------
def build_ticket_box_off() -> Image.Image:
    c = Canvas(3, 3)  # 48 x 48

    c.ground_shadow(5, 43, 45, 46)

    # --- Class A Ornate Roof Slab & Gilded Cornice (y=2..10 -> 8px deep 3/4 top!) ---
    # Outer dark mahogany outline
    c.rect(4, 2, 43, 10, P("darkwood", 0))
    # Stepped mahogany roof slab top surface (y=3..8)
    c.rect(5, 3, 42, 8, P("darkwood", 3))
    c.rect(7, 4, 40, 7, P("wood", 4))
    # Subtle brass roof inset border & wood sheen
    c.hline(6, 41, 3, P("wood", 5))
    c.hline(8, 39, 5, P("wood", 5))
    c.rect(10, 5, 37, 6, P("darkwood", 4))
    # Gleaming front brass cornice molding at y=9 + dark eave overhang shadow at y=10..11
    c.hline(4, 43, 9, P("yellow", 4))
    c.hline(5, 30, 9, P("yellow", 5))
    c.set(4, 9, P("yellow", 2))
    c.set(43, 9, P("yellow", 2))
    c.hline(5, 42, 10, P("darkwood", 1))
    c.hline(5, 42, 11, P("darkwood", 0))

    # --- Main Upper Booth Frame & LED Showtime Marquee (y=11..16) ---
    c.rect(5, 11, 42, 30, P("darkwood", 1))
    # Corner fluted brass pilasters (x=6..7 and x=40..41)
    for px in (6, 40):
        c.vline(px, 11, 30, P("yellow", 3))
        c.vline(px + 1, 11, 30, P("yellow", 1))

    # Recessed LED showtime marquee box (x=9..38, y=12..16)
    c.rect(9, 12, 38, 16, P("kuro", 0))
    c.hline(9, 38, 16, P("yellow", 2))
    # Glowing amber/red LED dot-matrix "OPERA  19:30" + green OPEN dot
    c.set(11, 14, P("green", 4))
    c.set(12, 14, P("green", 5))
    led_amber = P("yellow", 5)
    led_warm = P("orange", 4)
    for lx in (15, 16, 18, 19, 21, 22, 24, 26, 27):
        c.set(lx, 13, led_amber)
        c.set(lx, 14, led_warm)
    # Time digits "19:30" on right of LED marquee
    for lx in (30, 32, 33, 35, 36):
        c.set(lx, 13, P("red", 4))
        c.set(lx, 14, P("red", 5))
    c.set(34, 13, P("yellow", 5))
    c.set(34, 15, P("yellow", 5))

    # --- Ticket Booth Glass Window, Arched Brass Speaking Grille & Ticket Roll (y=17..29) ---
    # Warm backlit interior behind glass (x=9..38, y=18..29)
    c.rect(9, 18, 38, 29, P("glass", 1))
    # Warm interior booth back wall glow
    c.rect(10, 19, 37, 26, P("glass", 2))
    c.rect(12, 19, 35, 22, P("wood", 2))
    # Diagonal glass specular sheen lines on left & right panes
    c.line(10, 23, 14, 19, P("glass", 5))
    c.line(11, 24, 15, 20, P("glass", 4))
    c.line(33, 25, 37, 21, P("glass", 5))

    # Brass window mullions dividing into 3 bays (left pane, center arched teller window, right pane)
    c.vline(17, 18, 29, P("yellow", 3))
    c.vline(30, 18, 29, P("yellow", 3))
    c.hline(9, 38, 17, P("yellow", 3))

    # Visible Golden/Red Ticket Roll Dispenser inside left bay (x=11..15, y=23..28)
    c.rect(11, 24, 15, 28, P("darkwood", 2))
    c.ellipse_fill(13, 25, 2.0, 2.0, P("orange", 4))
    c.set(13, 25, P("darkwood", 0))  # spindle core
    c.set(12, 24, P("yellow", 5))
    c.hline(13, 16, 27, P("red", 4))  # ticket strip feeding out

    # Small POS screen inside right bay (x=32..36, y=24..28)
    c.rect(32, 24, 36, 28, P("kuro", 1))
    c.rect(33, 25, 35, 26, P("glass", 5))

    # Central Arched Brass Speaking Grille (cx=23.5, cy=22, rx=4, ry=3.5)
    c.ellipse_fill(23.5, 22.5, 4.2, 3.6, P("yellow", 2))
    c.ellipse_ring(23.5, 22.5, 4.2, 3.6, P("yellow", 4), thickness=0.32)
    # Fine horizontal/vertical acoustic slots inside brass speaking grille
    for gx in (21, 23, 24, 26):
        c.vline(gx, 20, 24, P("darkwood", 0) if gx in (21, 26) else P("yellow", 5))
    c.hline(21, 26, 22, P("darkwood", 0))
    c.set(23, 22, P("yellow", 5))
    c.set(24, 22, P("yellow", 4))

    # Arched pass-through ticket slot directly under grille (x=20..27, y=27..29)
    c.rect(20, 27, 27, 29, P("darkwood", 0))
    c.hline(20, 27, 26, P("yellow", 4))

    # --- Protruding Veined Marble & Brass Counter Ledge (y=30..33: 3px 3/4 top + 1px brass edge) ---
    c.rect(3, 30, 44, 32, P("cream", 5))
    c.hline(4, 43, 30, P("white", 6))
    # Subtle marble veining
    for vx in (8, 16, 29, 38):
        c.set(vx, 31, P("cream", 3))
        c.set(vx + 1, 32, P("cream", 4))
    # Two printed crimson-and-gold opera tickets lying on the counter ledge!
    c.rect(21, 30, 23, 31, P("red", 3))
    c.set(22, 30, P("yellow", 5))
    c.rect(25, 31, 27, 32, P("yellow", 4))
    c.set(26, 31, P("red", 3))
    # Brass front bullnose molding + under-counter eave shadow
    c.hline(3, 44, 33, P("yellow", 4))
    c.hline(4, 35, 33, P("yellow", 5))
    c.hline(5, 42, 34, P("darkwood", 0))

    # --- Lower Ornate Coffered Mahogany Wainscoting & Plinth Base (y=35..44) ---
    c.rect(5, 35, 42, 43, P("darkwood", 2))
    c.vline(5, 35, 43, P("darkwood", 0))
    c.vline(42, 35, 43, P("darkwood", 0))
    # Three coffered walnut & brass panels across front apron
    panel_spans = [(8, 16), (19, 28), (31, 39)]
    for px0, px1 in panel_spans:
        c.rect(px0, 36, px1, 41, P("darkwood", 0))
        c.rect(px0 + 1, 37, px1 - 1, 40, P("wood", 3))
        c.hline(px0 + 1, px1 - 1, 37, P("wood", 4))
        # Brass corner studs
        c.set(px0 + 1, 37, P("yellow", 4))
        c.set(px1 - 1, 37, P("yellow", 3))

    # Stepped brass & darkwood plinth base (y=43..44)
    c.hline(4, 43, 43, P("yellow", 3))
    c.hline(4, 43, 44, P("darkwood", 0))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c16-conductor-stand (2x2 -> 32x32, Form-Class C)
# Carpeted wooden orchestra conductor's podium with safety rail,
# black music stand holding open symphony score, and baton.
# ---------------------------------------------------------------------------
def build_conductor_stand() -> Image.Image:
    c = Canvas(2, 2)  # 32 x 32

    c.ground_shadow(4, 27, 29, 30)

    # --- Conductor's Podium Platform (x=3..28, y=16..28) ---
    # 3/4 Top crimson velvet carpet deck (8px deep: y=16..23)
    c.rect(3, 16, 28, 23, P("darkwood", 1))
    c.rect(4, 17, 27, 22, P("maple", 3))
    c.hline(4, 27, 17, P("red", 3))
    c.hline(4, 27, 18, P("maple", 4))
    # Subtle woven velvet carpet texture & shadow cast by music stand base
    for x in range(5, 27, 3):
        c.set(x, 20, P("maple", 2))
        c.set(x + 1, 21, P("red", 2))
    # Brass corner protectors & front edge trim on podium top (y=23)
    c.hline(3, 28, 23, P("floorwood", 4))
    c.set(3, 16, P("yellow", 3))
    c.set(28, 16, P("yellow", 3))
    c.set(3, 23, P("yellow", 4))
    c.set(28, 23, P("yellow", 4))

    # Podium front vertical walnut riser skirt (y=24..28 -> 5px riser)
    c.rect(3, 24, 28, 28, P("darkwood", 2))
    c.hline(4, 27, 24, P("darkwood", 0))  # under-lip shadow
    c.rect(5, 25, 26, 27, P("wood", 3))
    c.hline(5, 26, 25, P("wood", 4))
    # Recessed brass toe-kick trim & outer outline
    c.vline(3, 17, 28, P("darkwood", 0))
    c.vline(28, 17, 28, P("darkwood", 0))
    c.hline(3, 28, 28, P("darkwood", 0))
    c.hline(8, 23, 27, P("yellow", 2))

    # --- Rear/Side Tubular Safety Guardrail (Form-Class C slender metal tubing) ---
    # Back-left and back-right posts anchored at y=18, rising to y=8, plus side return posts at y=20
    # Cast shadow of posts on carpet
    c.line(5, 18, 7, 19, P("maple", 1))
    c.line(26, 18, 28, 19, P("maple", 1))
    # Side forward guard posts (x=4, y=10..20 and x=27, y=10..20)
    c.vline(4, 10, 20, P("kuro", 2))
    c.vline(27, 10, 20, P("kuro", 1))
    # Rear posts (x=6, y=8..18 and x=25, y=8..18)
    c.vline(6, 8, 17, P("kuro", 3))
    c.vline(25, 8, 17, P("kuro", 2))
    # Top safety crossbar & side elbows with brass collars
    c.hline(6, 25, 8, P("kuro", 4))
    c.hline(6, 25, 9, P("kuro", 1))
    c.line(4, 10, 6, 8, P("kuro", 4))
    c.line(25, 8, 27, 10, P("kuro", 3))
    c.hline(6, 25, 13, P("kuro", 2))
    for bx, by in ((6, 8), (25, 8), (4, 20), (27, 20)):
        c.set(bx, by, P("yellow", 4))

    # --- Black Orchestral Music Stand + Open Symphony Score + Conductor's Baton ---
    # Tripod base sitting on podium carpet (cx=16, y=19..22)
    c.line(16, 19, 12, 21, P("kuro", 1))
    c.line(16, 19, 20, 21, P("kuro", 0))
    c.set(16, 22, P("kuro", 0))
    # Central telescoping stand shaft (x=15..16, y=12..20)
    c.vline(15, 12, 20, P("kuro", 3))
    c.vline(16, 12, 20, P("kuro", 1))
    c.set(15, 16, P("yellow", 4))  # brass height-lock clutch

    # Wide angled symphony score desk (x=8..23, y=2..12)
    c.rect(8, 2, 23, 12, P("kuro", 1))
    c.hline(8, 23, 2, P("kuro", 3))
    c.hline(8, 23, 12, P("kuro", 0))
    c.hline(8, 23, 11, P("kuro", 3))  # lower music lip ledge

    # Open double-page cream/white symphony score (x=9..22, y=3..10)
    c.rect(9, 3, 15, 10, P("white", 6))
    c.rect(16, 3, 22, 10, P("cream", 6))
    c.vline(15, 3, 10, P("cream", 3))  # center spine fold shadow
    # Musical staff lines & red conductor markings
    for sy in (4, 6, 8):
        c.hline(10, 14, sy, P("stone", 3))
        c.hline(17, 21, sy, P("stone", 3))
    c.set(11, 5, P("red", 3))
    c.set(19, 7, P("blue", 3))
    # Page corner curl highlight
    c.set(22, 3, P("white", 6))

    # Conductor's white baton with cork handle resting on the stand lip (x=17..24, y=11)
    c.set(17, 11, P("cedar", 4))
    c.set(18, 11, P("cedar", 5))
    c.hline(19, 24, 11, P("white", 6))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c16-timpani-pair (3x2 -> 48x32, Form-Class C)
# Pair of gleaming hammered-copper orchestral kettledrum timpani
# with white drumheads, tuning pedals, and felt mallets.
# ---------------------------------------------------------------------------
def build_timpani_pair() -> Image.Image:
    c = Canvas(3, 2)  # 48 x 32

    def draw_timpano(cx: int, top_y: int, rx: int, ry_head: int, bowl_h: int, with_mallets: bool) -> None:
        # Ground shadow beneath spider base & pedal
        c.ellipse_fill(cx + 1, top_y + ry_head + bowl_h + 4, rx - 1, 2.6, P("asphalt", 0))

        # Lower cast-iron spider base struts & wheels (Form-Class C open frame)
        base_y = top_y + ry_head + bowl_h + 3
        left_foot = cx - rx + 2
        right_foot = cx + rx - 2
        # Rear strut (darker, higher for 3/4 depth)
        c.line(cx, base_y - 3, left_foot + 2, base_y - 2, P("kuro", 1))
        c.line(cx, base_y - 3, right_foot - 2, base_y - 2, P("kuro", 1))
        # Side vertical support struts hugging outside of copper kettle
        c.vline(cx - rx + 1, top_y + ry_head + 2, base_y, P("kuro", 2))
        c.vline(cx + rx - 1, top_y + ry_head + 2, base_y, P("kuro", 1))
        # Diagonal spider legs converging to center pedal housing
        c.line(left_foot, base_y + 1, cx - 2, base_y - 1, P("kuro", 3))
        c.line(right_foot, base_y + 1, cx + 2, base_y - 1, P("kuro", 2))
        # Caster wheels at left & right feet
        for fx in (left_foot, right_foot):
            c.set(fx, base_y + 1, P("steel", 4))
            c.set(fx, base_y + 2, P("kuro", 0))

        # Hammered-copper parabolic kettle bowl (y from head center down to head_cy + bowl_h)
        head_cy = top_y + ry_head
        for dy in range(1, bowl_h + 1):
            t = dy / float(bowl_h)
            half_w = int(round((rx - 1.2) * math.sqrt(max(0.08, 1.0 - (t ** 1.75) * 0.86))))
            y = head_cy + dy
            for dx in range(-half_w, half_w + 1):
                x = cx + dx
                if abs(dx) == half_w:
                    col = P("darkwood", 1)
                else:
                    norm_x = dx / max(1.0, float(half_w))
                    # Rich specular cylindrical/spherical copper lighting + hammered dimples
                    dimple = ((x * 7 + y * 13) % 5 == 0)
                    if norm_x < -0.55:
                        col = P("brick", 2)
                    elif norm_x < -0.15:
                        col = P("orange", 5) if not dimple else P("yellow", 4)
                    elif norm_x < 0.22:
                        col = P("orange", 4) if not dimple else P("orange", 3)
                    elif norm_x < 0.62:
                        col = P("orange", 2) if not dimple else P("rooftile", 4)
                    else:
                        col = P("orange", 1)
                    if t > 0.78 and col in (P("orange", 5), P("yellow", 4)):
                        col = P("orange", 3)
                c.set(x, y, col)

        # Central balanced-action tuning pedal at front center bottom + brass pitch gauge on rim
        c.rect(cx - 1, base_y - 1, cx + 1, base_y + 2, P("kuro", 2))
        c.vline(cx, base_y - 1, base_y + 1, P("steel", 4))
        c.set(cx, base_y + 2, P("kuro", 0))
        # Tuning pitch indicator gauge on side
        c.set(cx + rx - 2, head_cy + 4, P("yellow", 4))
        c.set(cx + rx - 2, head_cy + 5, P("white", 5))

        # Elliptical Top Drumhead & Counterhoop Rim (true 3/4 elliptical cap >= 8px tall!)
        c.ellipse_fill(cx, head_cy, rx, ry_head + 0.4, P("kuro", 1))
        c.ellipse_fill(cx, head_cy - 0.3, rx - 1.0, ry_head - 0.5, P("steel", 3))
        # Taut calfskin/synthetic white-cream membrane
        c.ellipse_fill(cx, head_cy - 0.3, rx - 2.0, ry_head - 1.3, P("cream", 5))
        c.ellipse_fill(cx - 0.6, head_cy - 0.5, rx - 3.2, ry_head - 2.1, P("white", 6))
        # Subtle inner timpani reinforcement ring
        c.ellipse_ring(cx, head_cy - 0.3, rx - 3.5, ry_head - 2.2, P("cream", 4), thickness=0.22)

        # 6 Chrome/Brass T-handle tension tuning lugs around the counterhoop
        lug_angles = [-2.5, -0.6, 0.35, 1.15, 2.0, 2.8]
        for ang in lug_angles:
            lx = int(round(cx + (rx - 0.4) * math.cos(ang)))
            ly = int(round(head_cy + (ry_head + 0.1) * math.sin(ang)))
            c.set(lx, ly, P("steel", 6))
            if math.sin(ang) > 0:
                c.set(lx, ly + 1, P("steel", 3))
                c.set(lx, ly + 2, P("yellow", 3))

        # Pair of wooden timpani mallets with fluffy white felt heads resting cleanly on lower rim
        if with_mallets:
            c.line(cx - 2, head_cy + 1, cx + 6, head_cy + 4, P("darkwood", 2))
            c.line(cx, head_cy - 1, cx + 7, head_cy + 2, P("wood", 4))
            for mx, my in ((cx - 3, head_cy + 1), (cx - 1, head_cy - 1)):
                c.rect(mx, my, mx + 1, my + 1, P("white", 6))
                c.set(mx + 1, my + 1, P("coolwhite", 4))

    # Left larger 29" low timpano (cx=13, rx=10, ry_head=4 -> 9px ellipse cap)
    draw_timpano(cx=13, top_y=3, rx=10, ry_head=4, bowl_h=12, with_mallets=False)
    # Right 26" high timpano with pair of felt mallets (cx=35, rx=9, ry_head=4)
    draw_timpano(cx=35, top_y=4, rx=9, ry_head=4, bowl_h=11, with_mallets=True)

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c16-concert-harp (2x3 -> 32x48, Form-Class C)
# Majestic carved gilt-gold concert pedal harp with taut vertical strings
# and curved wooden soundboard.
# ---------------------------------------------------------------------------
def build_concert_harp() -> Image.Image:
    c = Canvas(2, 3)  # 32 x 48

    # Ground shadow under sculpted pedal base
    c.ground_shadow(7, 42, 26, 45)

    # --- Open Taut Concert Strings first (so frame & soundboard overlap cleanly) ---
    # Neck curve runs from pillar top (x=9, y=5) sweeping down-up-right to knee (x=25, y=12)
    # Soundboard top edge runs from knee (x=24, y=13) down-left to base (x=11, y=40)
    def neck_y(x: int) -> int:
        # Classical S-arch harmonic curve
        t = (x - 9) / 15.0
        return int(round(5 + 5.5 * math.sin(t * math.pi * 0.85) + 2.0 * t))

    def board_y(x: int) -> int:
        # Soundboard string line from x=10,y=39 up to x=23,y=14
        t = (x - 10) / 13.0
        return int(round(39 - 25 * t))

    for sx in range(10, 23):
        y_top = neck_y(sx) + 1
        y_bot = board_y(sx) - 1
        if y_bot <= y_top:
            continue
        # Authentic concert harp color-coded strings: Red = C, Blue = F, Silver/Gut = others
        mod = (sx - 10) % 7
        if mod == 0:
            s_col = P("red", 3)
            s_hi = P("red", 4)
        elif mod == 3:
            s_col = P("blue", 4)
            s_hi = P("blue", 5)
        else:
            s_col = P("cream", 4) if (sx % 2 == 0) else P("white", 5)
            s_hi = P("white", 6)
        for sy in range(y_top, y_bot + 1):
            c.set(sx, sy, s_hi if (sy - y_top) < 4 else s_col)

    # --- Angled 3/4 Warm Maple/Spruce Soundboard & Mahogany Resonator Box ---
    # Soundboard face (pale spruce/cedar 3/4 top-facing plane) + deep warm mahogany back shell
    for sy in range(12, 42):
        t = (sy - 12) / 29.0  # 0 at top knee, 1 at bottom base
        # Top edge of soundboard slopes from x=24 (at y=12) down to x=11 (at y=41)
        x_front = int(round(23.5 - 12.5 * t))
        # Back shell widens downward as concert harp resonator expands toward bottom
        box_thick = int(round(3.2 + 3.8 * t))
        x_back = x_front + box_thick
        for sx in range(x_front, x_back + 1):
            d = sx - x_front
            if d == 0:
                col = P("darkwood", 2)  # string rib strip
            elif d == 1:
                col = P("cedar", 6)  # bright 3/4 spruce soundboard plane
            elif d == 2:
                col = P("cedar", 4)
            elif sx == x_back:
                col = P("darkwood", 0)  # outer back outline
            elif sx == x_back - 1:
                col = P("wood", 2)
            else:
                col = P("floorwood", 3) if d == 3 else P("wood", 3)
            c.set(sx, sy, col)
        # Gilded gold trim strip along soundboard edge
        if sy % 2 == 0 and x_front + 2 < x_back:
            c.set(x_front + 2, sy, P("yellow", 4))

    # --- Tall Fluted Gilt-Gold Forepillar (Column, x=6..9, y=4..41) ---
    for sy in range(5, 42):
        c.set(6, sy, P("orange", 1))
        c.set(7, sy, P("yellow", 5) if (sy % 3 != 0) else P("white", 6))  # bright gilded fluting
        c.set(8, sy, P("yellow", 3))
        c.set(9, sy, P("yellow", 1))

    # Carved Acanthus Gilt Crown Scroll at top of pillar (x=5..11, y=2..7)
    c.rect(5, 3, 10, 6, P("yellow", 3))
    c.hline(6, 9, 2, P("yellow", 5))
    c.set(5, 2, P("yellow", 4))
    c.set(7, 3, P("white", 6))
    c.set(8, 4, P("yellow", 5))
    c.set(5, 5, P("orange", 2))
    c.set(10, 4, P("yellow", 4))

    # --- Sweeping Carved Gilt-Gold S-Curved Harmonic Neck (x=9..26) ---
    for sx in range(9, 26):
        ny = neck_y(sx)
        c.set(sx, ny - 1, P("yellow", 5) if sx < 20 else P("yellow", 4))
        c.set(sx, ny, P("yellow", 3))
        c.set(sx, ny + 1, P("orange", 2))
        # Brass tuning pins row along harmonic neck
        if sx % 2 == 1 and sx < 24:
            c.set(sx, ny, P("white", 6))
    # Upper right knee scroll joint
    c.rect(24, 11, 26, 13, P("yellow", 4))
    c.set(25, 11, P("white", 6))
    c.set(26, 13, P("orange", 1))

    # --- Sculpted Gilt-Gold 3/4 Pedestal Soundbase & 7 Brass Tuning Pedals (y=39..45) ---
    c.hline(10, 18, 39, P("yellow", 4))  # gilded collar joining soundbox to pedestal
    c.rect(6, 40, 21, 43, P("yellow", 3))
    c.hline(6, 20, 40, P("yellow", 5))  # 3/4 top shelf of pedestal
    c.hline(7, 19, 41, P("yellow", 4))
    c.hline(5, 22, 43, P("orange", 2))
    c.hline(5, 22, 44, P("darkwood", 1))
    # Carved claw/scroll feet at corners
    c.rect(5, 42, 7, 44, P("yellow", 4))
    c.set(6, 42, P("white", 6))
    c.rect(19, 42, 22, 44, P("yellow", 3))
    # Gleaming brass tuning pedals protruding from pedal box slots
    for px in (9, 11, 13, 15, 17):
        c.set(px, 43, P("darkwood", 0))
        c.set(px, 44, P("yellow", 5))
        c.set(px, 45, P("yellow", 3))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c16-cello-music-std (2x2 -> 32x32, Form-Class C)
# Glossy amber-varnished wooden cello resting upright on a floor stand
# next to a black metal orchestral sheet-music stand.
# ---------------------------------------------------------------------------
def build_cello_music_std() -> Image.Image:
    c = Canvas(2, 2)  # 32 x 32

    # Ground shadows for cello stand (left) & sheet-music stand (right)
    c.ground_shadow(2, 27, 15, 30)
    c.ground_shadow(19, 27, 30, 30)

    # === LEFT: Glossy Amber-Varnished Cello on A-Frame Floor Stand (x=2..16, y=1..29) ===
    # Rear A-frame stand legs & cradle arms
    c.line(4, 25, 2, 29, P("kuro", 1))
    c.line(12, 25, 14, 29, P("kuro", 1))
    c.hline(3, 13, 26, P("kuro", 2))

    # Carved scroll & pegbox (x=7..9, y=1..6)
    c.set(8, 1, P("floorwood", 4))
    c.rect(7, 2, 9, 5, P("darkwood", 2))
    c.set(8, 2, P("orange", 4))
    # 4 Ebony tuning pegs sticking out left & right
    for py in (3, 5):
        c.set(6, py, P("kuro", 1))
        c.set(10, py, P("kuro", 1))

    # Cello body silhouette: upper bout (y=10..15), C-waist (y=16..17), lower bout (y=18..25)
    bout_widths = {
        10: 3,
        11: 4,
        12: 4,
        13: 4,
        14: 4,
        15: 3,
        16: 2,  # crisp hourglass C-bout waist!
        17: 2,
        18: 4,
        19: 5,
        20: 5,
        21: 5,
        22: 5,
        23: 4,
        24: 4,
        25: 3,
    }
    cx_cello = 8
    for sy, hw in bout_widths.items():
        # 1px 3/4 side rib thickness on right side of cello body
        c.set(cx_cello + hw + 1, sy, P("darkwood", 1))
        for dx in range(-hw, hw + 1):
            x = cx_cello + dx
            if abs(dx) == hw or sy in (10, 25):
                col = P("darkwood", 1)  # dark purfling border
            elif dx < -1:
                col = P("orange", 5) if (sy in (12, 13, 19, 20) and dx == -hw + 1) else P("orange", 4)
            elif dx <= 1:
                col = P("orange", 3)
            else:
                col = P("rooftile", 3) if dx < hw - 1 else P("floorwood", 1)
            c.set(x, sy, col)

    # Glossy varnish specular glint on upper-left & lower-left bout
    c.set(5, 12, P("yellow", 5))
    c.set(4, 19, P("yellow", 5))
    c.set(4, 20, P("orange", 5))

    # Classic F-holes flanking the bridge (y=16..19)
    c.vline(5, 17, 19, P("darkwood", 0))
    c.vline(11, 17, 19, P("darkwood", 0))

    # Ebony fingerboard & taut silver strings (x=7..9, y=6..16)
    c.rect(7, 6, 9, 15, P("kuro", 0))
    c.vline(8, 6, 20, P("white", 5))
    c.vline(7, 15, 20, P("cream", 4))

    # Pale maple bridge at y=18
    c.hline(6, 10, 18, P("cream", 6))

    # Ebony tailpiece (y=21..24) + Chrome endpin resting on floor pad (y=26..29)
    c.rect(7, 21, 9, 24, P("kuro", 0))
    c.set(8, 21, P("yellow", 4))
    c.vline(8, 26, 29, P("steel", 5))
    c.set(8, 29, P("kuro", 1))

    # Padded A-frame front cradle hooks at y=23 + Cello Bow cleanly separated on bow holder (x=16)
    c.set(3, 23, P("kuro", 2))
    c.set(13, 23, P("kuro", 2))
    c.vline(16, 7, 24, P("cedar", 4))  # Pernambuco wood bow stick
    c.vline(15, 8, 17, P("white", 5))  # White horsehair clear of lower bout
    c.set(15, 23, P("kuro", 2))        # ebony frog

    # === RIGHT: Black Metal Orchestral Sheet-Music Stand (x=19..30, y=7..29) ===
    # Tripod legs with clear 3/4 depth offset
    c.line(24, 24, 20, 28, P("kuro", 2))
    c.line(24, 24, 29, 28, P("kuro", 1))
    c.line(24, 24, 24, 29, P("kuro", 3))
    c.line(24, 23, 27, 25, P("kuro", 0))

    # Vertical stand pole & brass collar (x=24, y=15..24)
    c.vline(24, 15, 24, P("kuro", 3))
    c.vline(25, 16, 24, P("kuro", 1))
    c.set(24, 19, P("yellow", 4))

    # Tilted perforated orchestral desk plate (x=19..30, y=8..15)
    c.rect(19, 8, 30, 15, P("kuro", 1))
    c.hline(19, 30, 8, P("kuro", 3))
    c.hline(19, 30, 15, P("kuro", 3))
    c.hline(19, 30, 16, P("kuro", 0))

    # Crisp double-page sheet music on stand (x=20..29, y=9..14)
    c.rect(20, 9, 24, 14, P("white", 6))
    c.rect(25, 9, 29, 14, P("cream", 5))
    c.vline(24, 9, 14, P("cream", 3))
    for sy in (10, 12):
        c.hline(21, 23, sy, P("stone", 3))
        c.hline(26, 28, sy, P("stone", 3))
    c.set(21, 13, P("stone", 2))
    c.set(27, 13, P("red", 3))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c16-backstage-mirror (3x3 -> 48x48, Form-Class A)
# Backstage theater dressing-room vanity lined with glowing warm-white
# Hollywood mirror bulbs, makeup palette, wig head, and floral bouquet.
# ---------------------------------------------------------------------------
def build_backstage_mirror() -> Image.Image:
    c = Canvas(3, 3)  # 48 x 48

    c.ground_shadow(4, 43, 45, 46)

    # --- Upper Hollywood Lighted Dressing Mirror (x=6..41, y=2..24) ---
    # 3/4 Top walnut header of mirror casing (4px top plane: y=2..5)
    c.rect(6, 2, 41, 5, P("darkwood", 1))
    c.rect(7, 3, 40, 4, P("wood", 4))
    c.hline(7, 40, 5, P("floorwood", 5))  # crisp front upper edge

    # Mirror outer walnut & brass bulb-strip frame (x=6..41, y=6..24)
    c.rect(6, 6, 41, 24, P("darkwood", 2))
    c.vline(6, 6, 24, P("darkwood", 0))
    c.vline(41, 6, 24, P("darkwood", 0))

    # Reflective silvered mirror glass interior (x=10..37, y=9..23)
    c.rect(10, 9, 37, 23, P("glass", 3))
    c.rect(11, 10, 36, 22, P("glass", 4))
    # Bright diagonal mirror reflection streaks + warm stage light reflection
    for d in range(0, 11):
        c.set(13 + d, 21 - d, P("coolwhite", 5))
        c.set(14 + d, 21 - d, P("glass", 6))
    for d in range(0, 7):
        c.set(25 + d, 20 - d, P("glass", 5))
    # Subtle brass inner mirror bezel
    c.hline(10, 37, 9, P("yellow", 3))
    c.vline(10, 9, 23, P("yellow", 3))
    c.vline(37, 9, 23, P("yellow", 2))

    # 15 Glowing Warm-White Hollywood Globe Bulbs around top, left, and right!
    def draw_bulb(bx: int, by: int) -> None:
        # Warm golden halo
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.set(bx + dx, by + dy, P("yellow", 4))
        # Bright incandescent core
        c.set(bx, by, P("white", 6))

    # Top row of 7 bulbs (y=7)
    for bx in (8, 13, 18, 23, 28, 33, 39):
        draw_bulb(bx, 7)
    # Left & right vertical columns of 4 bulbs each (x=8, x=39)
    for by in (11, 15, 19, 22):
        draw_bulb(8, by)
        draw_bulb(39, by)

    # --- Lower Form-Class A Dressing Vanity Desk (x=3..44, y=24..44) ---
    # Deep 7px 3/4 horizontal tabletop (y=24..30) + 1px front bullnose (y=31) + 1px eave shadow (y=32)
    c.rect(3, 24, 44, 30, P("cream", 4))
    c.rect(4, 25, 43, 29, P("cream", 5))
    c.hline(4, 43, 24, P("darkwood", 1))
    c.hline(3, 44, 31, P("white", 6))  # bright vanity counter front edge
    c.set(3, 31, P("cream", 3))
    c.set(44, 31, P("cream", 3))
    c.hline(4, 43, 32, P("darkwood", 0))  # crisp under-table eave shadow

    # Vanity Front Pedestals & Central Kneehole (y=33..44)
    # Dark recessed kneehole shadow (x=15..32, y=33..42)
    c.rect(15, 33, 32, 40, P("darkwood", 0))
    # Left drawer pedestal (x=4..14, y=33..44) & Right drawer pedestal (x=33..43, y=33..44)
    for px0, px1 in ((4, 14), (33, 43)):
        c.rect(px0, 33, px1, 44, P("darkwood", 2))
        c.vline(px0, 33, 44, P("darkwood", 0))
        c.vline(px1, 33, 44, P("darkwood", 0))
        c.hline(px0, px1, 44, P("darkwood", 0))
        # Two drawer faces with brass knobs
        for dy0, dy1 in ((34, 37), (39, 42)):
            c.rect(px0 + 1, dy0, px1 - 1, dy1, P("wood", 3))
            c.hline(px0 + 1, px1 - 1, dy0, P("wood", 4))
            c.set((px0 + px1) // 2, (dy0 + dy1) // 2, P("yellow", 4))

    # Tucked Plush Burgundy Velvet Dressing Stool in central kneehole (x=18..29, y=35..44)
    # 4px 3/4 tufted velvet seat cushion top (y=35..38) + front lip (y=39) + walnut legs
    c.rect(18, 35, 29, 38, P("maple", 4))
    c.hline(19, 28, 35, P("red", 3))
    c.hline(18, 29, 38, P("red", 4))
    c.hline(18, 29, 39, P("maple", 2))
    c.hline(18, 29, 40, P("darkwood", 2))
    for lx in (19, 21, 26, 28):
        leg_col = P("wood", 4) if lx in (19, 28) else P("darkwood", 2)
        y_end = 44 if lx in (19, 28) else 42  # 3/4 front/rear leg depth offset!
        c.vline(lx, 41, y_end, leg_col)

    # --- Theatrical Backstage Props atop the 3/4 Vanity Tabletop ---
    # 1) Left: Porcelain Wig Mannequin Head wearing Golden Theatrical Curl Wig (x=5..12, y=17..28)
    c.ellipse_fill(8.5, 27.5, 2.8, 1.2, P("asphalt", 2))  # small tabletop shadow
    c.rect(7, 25, 10, 27, P("kinari", 3))  # neck stand
    c.rect(6, 20, 11, 25, P("kinari", 5))  # mannequin face
    c.set(8, 22, P("kinari", 2))  # subtle eye/nose shadow
    c.set(10, 22, P("kinari", 2))
    c.set(9, 24, P("red", 3))  # stage lipstick mark
    # Voluminous golden-blonde curl wig
    c.rect(6, 17, 11, 20, P("yellow", 4))
    c.hline(7, 10, 16, P("yellow", 5))
    c.vline(5, 19, 24, P("yellow", 3))
    c.vline(12, 19, 24, P("yellow", 2))
    c.set(7, 18, P("white", 6))

    # 2) Center: Open Stage Makeup Eyeshadow/Blush Palette + Brush Cup + Lipstick (x=15..29, y=24..29)
    c.rect(16, 26, 24, 29, P("kuro", 1))
    # Open lid leaning back slightly
    c.rect(16, 23, 24, 25, P("kuro", 2))
    c.rect(17, 24, 23, 24, P("glass", 5))
    # Colorful stage pigment pans inside palette
    c.set(17, 27, P("pink", 4))
    c.set(19, 27, P("red", 4))
    c.set(21, 27, P("blue", 4))
    c.set(23, 27, P("yellow", 4))
    c.set(17, 28, P("kinari", 4))
    c.set(19, 28, P("pink", 3))
    c.set(21, 28, P("teal", 4))
    c.set(23, 28, P("orange", 4))
    # Gold lipstick tube & brush holder cup
    c.set(26, 28, P("yellow", 4))
    c.set(26, 27, P("red", 4))
    c.rect(28, 26, 30, 29, P("glass", 4))
    c.set(28, 24, P("cedar", 4))
    c.set(29, 23, P("kuro", 2))
    c.set(30, 24, P("pink", 4))

    # 3) Right: Lush Opening-Night Rose & Lily Floral Bouquet (x=33..43, y=15..29)
    # Wrapping paper cone + gold ribbon bow resting on right end of vanity
    c.rect(35, 24, 40, 28, P("cream", 5))
    c.line(34, 22, 37, 29, P("cream", 6))
    c.line(41, 22, 38, 29, P("cream", 3))
    c.hline(36, 39, 26, P("yellow", 4))  # gold ribbon
    # Clustered foliage crown (2~4px leaf clusters, no flat circle)
    c.ellipse_fill(37.5, 19.5, 4.8, 3.8, P("foliage", 2))
    for lx, ly, lcol in (
        (33, 19, P("foliage", 4)),
        (34, 17, P("foliage", 5)),
        (41, 18, P("foliage", 3)),
        (42, 20, P("foliage", 2)),
        (37, 15, P("foliage", 4)),
    ):
        c.rect(lx, ly, lx + 1, ly + 1, lcol)
    # Crimson roses, blush peonies, and white lilies
    for rx, ry, r_hi, r_sh in (
        (35, 18, P("red", 4), P("maple", 2)),
        (38, 17, P("pink", 5), P("pink", 3)),
        (37, 20, P("red", 3), P("maple", 1)),
        (40, 19, P("white", 6), P("cream", 4)),
        (35, 21, P("yellow", 5), P("orange", 3)),
    ):
        c.rect(rx, ry, rx + 1, ry + 1, r_sh)
        c.set(rx, ry, r_hi)

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c16-costume-rack-th (3x3 -> 48x48, Form-Class C)
# Heavy rolling steel backstage wardrobe rack packed with colorful theatrical
# velvet cloaks, sequined gowns, and numbered garment tags.
# ---------------------------------------------------------------------------
def build_costume_rack_th() -> Image.Image:
    c = Canvas(3, 3)  # 48 x 48

    # Ground shadow under rolling rack frame & garments
    c.ground_shadow(5, 42, 44, 45)

    # --- Lower Rolling Steel Base Frame & Casters (Form-Class C 3/4 depth offset) ---
    # Rear steel base rail at y=39, Front steel base rail at y=42, connected by side bars
    c.hline(6, 41, 39, P("steel", 2))
    c.hline(5, 42, 42, P("steel", 4))
    c.hline(5, 42, 43, P("steel", 1))
    c.line(5, 42, 7, 39, P("steel", 3))
    c.line(42, 42, 40, 39, P("steel", 2))
    # Wire bottom shoe grid + backstage prop boots & gold hatbox sitting on bottom rack!
    for gx in range(9, 40, 3):
        c.line(gx, 42, gx + 1, 39, P("steel", 2))
    # Pair of tall leather cavalier stage boots on bottom left (x=10..15, y=37..41)
    c.rect(10, 38, 12, 41, P("darkwood", 2))
    c.set(10, 38, P("floorwood", 4))
    c.rect(13, 38, 15, 41, P("darkwood", 1))
    # Striped prop hatbox on bottom right (x=31..37, y=37..41)
    c.rect(31, 38, 37, 41, P("cream", 5))
    c.hline(31, 37, 37, P("red", 3))
    c.vline(33, 38, 41, P("red", 3))
    c.vline(35, 38, 41, P("red", 3))

    # 4 Heavy-duty swivel caster wheels (rear wheels at y=40..41, front wheels at y=43..45)
    for wx in (7, 40):
        c.rect(wx, 40, wx + 1, 41, P("kuro", 1))
    for wx in (5, 41):
        c.rect(wx, 44, wx + 1, 45, P("kuro", 0))
        c.set(wx, 44, P("steel", 4))

    # --- Vertical Chrome Uprights & Top 3/4 Wire Hat Shelf (y=4..42) ---
    # Rear top shelf bar (y=4), Front top hanging bar (y=7) -> 4px 3/4 top rack shelf!
    c.hline(7, 40, 4, P("steel", 3))
    c.hline(6, 41, 5, P("steel", 2))
    c.hline(5, 42, 7, P("steel", 6))  # gleaming chrome clothes rail
    c.hline(5, 42, 8, P("steel", 2))
    c.line(5, 7, 7, 4, P("steel", 4))
    c.line(42, 7, 40, 4, P("steel", 3))

    # Theatrical feathered opera tricorne hat & gilded prop crown on top shelf!
    # Plumed cavalier hat (x=11..19, y=1..5)
    c.rect(12, 3, 18, 5, P("navy", 1))
    c.hline(11, 19, 5, P("navy", 0))
    c.hline(13, 17, 4, P("yellow", 4))  # gold hatband
    c.line(16, 3, 20, 1, P("white", 6))  # sweeping white ostrich plume!
    c.line(17, 3, 21, 2, P("pink", 4))
    # Gilded stage royal crown on top right (x=28..34, y=2..5)
    c.rect(28, 3, 34, 5, P("yellow", 4))
    for cx_pt in (28, 31, 34):
        c.set(cx_pt, 2, P("yellow", 5))
    c.set(31, 4, P("red", 4))  # ruby jewel

    # Left & Right heavy steel upright poles (x=5..6 and x=41..42)
    c.vline(5, 7, 42, P("steel", 5))
    c.vline(6, 7, 42, P("steel", 2))
    c.vline(41, 7, 42, P("steel", 4))
    c.vline(42, 7, 42, P("steel", 1))

    # --- Packed Theatrical Costumes Hanging in Overlapping 3/4 Depth (x=8..39, y=9..38) ---
    # Metal hanger hooks + numbered white circular/rectangular backstage garment divider tags on rail!
    tag_xs = [10, 17, 24, 31, 37]
    for tx in tag_xs:
        c.set(tx, 6, P("steel", 5))
        c.rect(tx + 1, 6, tx + 2, 8, P("white", 6))
        c.set(tx + 2, 7, P("red", 3))  # tiny tag number mark

    # Costume 1 (x=8..15, y=10..37): Regal Crimson Opera Velvet Cloak with Ermine Collar & Gold Brocade
    c.rect(9, 10, 14, 12, P("white", 6))  # ermine fur shoulder capelet
    c.set(10, 11, P("kuro", 1))
    c.set(13, 11, P("kuro", 1))
    for y in range(13, 38):
        w_flare = 1 if y > 26 else 0
        for x in range(8 - w_flare + 1, 15 + w_flare):
            if x == 8 - w_flare + 1:
                col = P("red", 4) if y < 24 else P("red", 3)  # rounded 3/4 shoulder highlight
            elif x == 14 + w_flare:
                col = P("yellow", 4) if (y % 2 == 0) else P("yellow", 3)  # gold brocade trim!
            elif x in (10, 11):
                col = P("maple", 3)
            elif x == 12:
                col = P("maple", 1)  # deep velvet drape fold
            else:
                col = P("maple", 2)
            c.set(x, y, col)

    # Costume 2 (x=15..22, y=10..38): Prima-Donna Midnight Sapphire Sequined Gown
    for y in range(10, 39):
        flare = 1 if y > 25 else 0
        for x in range(15, 22 + flare):
            if x == 15:
                col = P("navy", 0)  # overlap cast shadow from crimson cloak
            elif x in (16, 17):
                col = P("blue", 4) if y < 22 else P("blue", 3)
            elif x == 19:
                col = P("navy", 1)  # gown pleat
            elif x == 21 + flare:
                col = P("navy", 0)
            else:
                col = P("blue", 2)
            # Glittering silver/ice sequin highlights!
            if ((x * 5 + y * 3) % 11 == 0) and 16 <= x <= 20:
                col = P("coolwhite", 5) if y < 26 else P("blue", 5)
            c.set(x, y, col)

    # Costume 3 (x=22..29, y=10..34): Emerald-Velvet Nobleman Tunic Coat with Brass Buttons
    c.rect(23, 10, 28, 12, P("green", 4))  # 3/4 padded shoulder crown
    for y in range(12, 35):
        for x in range(22, 29):
            if x == 22:
                col = P("green", 0)
            elif x in (23, 24):
                col = P("green", 3)
            elif x == 26:
                col = P("yellow", 4) if (y in (14, 17, 20, 23)) else P("green", 1)
            elif x == 28:
                col = P("green", 0)
            else:
                col = P("teal", 2)
            c.set(x, y, col)
    # Gold lace cuff & hem
    c.hline(23, 27, 34, P("yellow", 4))

    # Costume 4 (x=29..34, y=10..36): Royal Purple/Plum & Gold Silk Brocade Robe
    c.hline(30, 33, 10, P("pink", 3))
    for y in range(11, 36):
        for x in range(29, 35):
            if x == 29:
                col = P("ink", 0)
            elif x in (30, 31):
                col = P("pink", 2) if (y % 4 != 0) else P("yellow", 4)
            elif x == 33:
                col = P("ink", 2)
            elif x == 34:
                col = P("ink", 0)
            else:
                col = P("pink", 1)
            c.set(x, y, col)
    c.hline(30, 33, 36, P("yellow", 3))

    # Costume 5 (x=34..39, y=10..35): Rose-Blush & Ivory Sequined Ballgown (frontmost right)
    c.hline(35, 38, 10, P("pink", 5))  # rounded 3/4 shoulder crown
    c.rect(35, 11, 38, 14, P("pink", 4))  # velvet bodice
    c.set(36, 12, P("white", 6))
    c.hline(35, 38, 15, P("yellow", 4))  # gold waist sash
    for y in range(16, 35):
        w_r = 1 if y >= 20 else 0  # flared ballgown skirt silhouette
        for x in range(34, 39 + w_r):
            if x == 34:
                col = P("pink", 1)
            elif x in (35, 36):
                col = P("pink", 5) if ((x + y) % 5 == 0) else P("pink", 4)
            elif x == 37:
                col = P("pink", 2)  # skirt pleat fold
            elif x == 38:
                col = P("white", 6) if (y % 4 == 0) else P("pink", 3)
            else:
                col = P("pink", 2)
            c.set(x, y, col)
    # Scalloped lace gown hem
    for hx in (35, 37, 39):
        c.set(hx, 35, P("white", 6))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c16-playbill-frame (2x3 -> 32x48, Form-Class B)
# Slim gold-framed backlit theater lobby showcase box displaying a dramatic
# crimson-and-gold musical stage poster.
# ---------------------------------------------------------------------------
def build_playbill_frame() -> Image.Image:
    c = Canvas(2, 3)  # 32 x 48

    # Subtle floor/wall base shadow
    c.ground_shadow(5, 43, 28, 45)

    # --- Form-Class B Slim Showcase Top Bezel (3px slim depth y=3..5, NOT a 7px thick block!) ---
    c.rect(4, 3, 27, 5, P("darkwood", 1))
    c.hline(5, 26, 3, P("yellow", 3))
    c.hline(5, 26, 4, P("yellow", 4))
    c.hline(4, 27, 5, P("yellow", 5))  # crisp gleaming top brass bezel edge!

    # --- Ornate Gilt-Gold Showcase Frame & Bronze Side Casing (x=4..27, y=6..43) ---
    c.rect(4, 6, 27, 43, P("darkwood", 1))
    # Outer sculpted brass frame molding (x=5..26, y=6..42)
    c.rect(5, 6, 26, 42, P("yellow", 3))
    c.vline(5, 6, 42, P("yellow", 5))
    c.vline(6, 6, 42, P("yellow", 4))
    c.vline(25, 6, 42, P("yellow", 2))
    c.vline(26, 6, 42, P("orange", 2))
    c.hline(5, 26, 42, P("yellow", 2))
    # Corner rosette studs
    for rx, ry in ((5, 6), (26, 6), (5, 42), (26, 42)):
        c.set(rx, ry, P("white", 6))
    # Tiny brass keyhole lock on right stile
    c.set(25, 24, P("darkwood", 0))
    c.set(25, 25, P("yellow", 5))

    # --- Top Illuminated "PREMIERE" Marquee Header Bar inside frame (x=7..24, y=7..10) ---
    c.rect(7, 7, 24, 10, P("kuro", 0))
    for lx in (9, 11, 13, 15, 17, 19, 21, 22):
        c.set(lx, 8, P("yellow", 5))
        c.set(lx, 9, P("orange", 4))
    c.hline(7, 24, 10, P("yellow", 3))

    # --- Backlit LED Poster Lightbox Interior (x=7..24, y=11..40) ---
    # Bright warm LED inner halo rim (1px glowing lightbox edge)
    c.rect(7, 11, 24, 40, P("yellow", 5))
    # Deep midnight stage poster canvas (x=8..23, y=12..39)
    c.rect(8, 12, 23, 39, P("navy", 0))
    c.rect(9, 13, 22, 32, P("navy", 1))

    # Golden spotlight beam cone radiating from top center onto center stage!
    for sy in range(13, 31):
        half = max(1, (sy - 11) // 4)
        for sx in range(16 - half, 16 + half + 1):
            c.set(sx, sy, P("navy", 2) if abs(sx - 16) == half else P("yellow", 2))

    # Dramatic Parted Crimson Velvet Stage Curtains on Left & Right of Poster (y=12..33)
    for sy in range(12, 34):
        w_curt = 4 if sy < 21 else (3 if sy < 27 else 2)
        # Left draped curtain
        for dx in range(w_curt):
            col = P("red", 4) if dx == w_curt - 1 else (P("maple", 3) if dx == 1 else P("maple", 1))
            c.set(8 + dx, sy, col)
        # Right draped curtain
        for dx in range(w_curt):
            col = P("red", 3) if dx == w_curt - 1 else (P("maple", 2) if dx == 1 else P("maple", 1))
            c.set(23 - dx, sy, col)
        # Gold curtain tie-back tassels at y=22
        if sy == 22:
            c.hline(8, 10, 22, P("yellow", 5))
            c.hline(21, 23, 22, P("yellow", 4))

    # Top crimson pelmet valance swags (y=12..14)
    c.hline(8, 23, 12, P("red", 3))
    c.hline(9, 22, 13, P("maple", 4))
    for sx in (11, 15, 16, 20):
        c.set(sx, 14, P("yellow", 4))

    # Center Hero Graphic: Sculpted White/Gold Opera Mask & Crimson Rose! (x=13..19, y=17..29)
    # Sculpted curved theatrical mask with arched brow, dark almond eye slits, and tapered chin
    c.hline(14, 17, 17, P("white", 6))
    c.hline(13, 18, 18, P("white", 6))
    c.set(17, 18, P("yellow", 5))
    c.set(18, 18, P("yellow", 4))
    c.hline(13, 18, 19, P("white", 6))
    c.set(14, 19, P("navy", 0))  # left arched eye slit
    c.set(17, 19, P("navy", 0))  # right arched eye slit
    c.set(18, 19, P("yellow", 4))
    c.hline(13, 18, 20, P("cream", 5))
    c.set(13, 20, P("white", 6))
    c.set(17, 20, P("yellow", 5))
    c.set(18, 20, P("yellow", 3))
    # Asymmetric phantom half-mask diagonal cutout on lower right cheek!
    c.hline(13, 16, 21, P("white", 6))
    c.set(16, 21, P("cream", 4))
    c.hline(14, 16, 22, P("cream", 5))
    c.set(15, 23, P("cream", 4))
    # Diagonal crimson rose with emerald stem beneath the mask (y=25..29)
    c.line(13, 29, 18, 25, P("foliage", 4))
    c.rect(17, 24, 19, 26, P("red", 4))
    c.set(18, 24, P("red", 5))
    c.set(19, 25, P("maple", 2))

    # Glowing Golden Musical Title Typography Block at bottom of poster (y=33..38)
    c.rect(8, 33, 23, 39, P("maple", 0))
    c.hline(10, 21, 34, P("yellow", 5))
    c.hline(10, 21, 35, P("yellow", 4))
    c.set(13, 34, P("maple", 0))
    c.set(18, 35, P("maple", 0))
    # Subtitle credits line
    for tx in (11, 12, 14, 15, 17, 19, 20):
        c.set(tx, 37, P("cream", 5))

    # Subtle diagonal glass cover sheen across poster
    for d in range(6):
        c.set(9 + d, 19 - d, P("white", 6))

    # Decorative brass bottom bracket feet (y=43..44)
    c.rect(6, 43, 9, 44, P("yellow", 3))
    c.rect(22, 43, 25, 44, P("yellow", 3))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c16-coat-check-cntr (3x2 -> 48x32, Form-Class A)
# Polished-wood theater cloakroom counter with numbered claim tags,
# opera-glasses rental tray, and visible hanging coat rail behind.
# ---------------------------------------------------------------------------
def build_coat_check_cntr() -> Image.Image:
    c = Canvas(3, 2)  # 48 x 32

    c.ground_shadow(3, 28, 46, 30)

    # --- REAR LAYER: Cloakroom Back Rack with Brass Rail & Hanging Winter Coats (y=1..14) ---
    # Dark wood back frame posts (x=5..6 and x=41..42, y=1..14) + gleaming brass coat rail (y=2..3)
    c.rect(5, 1, 6, 14, P("darkwood", 2))
    c.rect(41, 1, 42, 14, P("darkwood", 1))
    c.hline(5, 42, 2, P("yellow", 5))
    c.hline(5, 42, 3, P("yellow", 3))

    # 5 Overcoats/trench coats hanging neatly on the rear cloakroom rail (y=4..14)
    coats = [
        (8, 13, "navy", 2, "navy", 3, True),      # Navy wool overcoat + fur collar
        (15, 20, "kinari", 2, "kinari", 4, False), # Camel cashmere trench coat
        (22, 27, "maple", 1, "maple", 3, True),    # Burgundy velvet evening cape
        (29, 34, "kuro", 2, "kuro", 4, False),     # Charcoal tuxedo overcoat
        (35, 40, "cha", 3, "cha", 5, False),       # Warm chestnut tweed coat
    ]
    for cx0, cx1, r_sh, i_sh, r_hi, i_hi, has_fur in coats:
        mid = (cx0 + cx1) // 2
        # Brass hanger hook + tiny white numbered coat slot tag above
        c.set(mid, 3, P("yellow", 5))
        c.set(mid, 1, P("white", 6))
        # Coat shoulders & vertical drape
        for y in range(4, 14):
            for x in range(cx0, cx1 + 1):
                if y == 4 and (x == cx0 or x == cx1):
                    continue  # sloped shoulders
                if has_fur and y in (4, 5) and (cx0 + 1 <= x <= cx1 - 1):
                    col = P("cream", 5) if x <= mid else P("cream", 3)
                elif x in (cx0, cx0 + 1):
                    col = P(r_hi, i_hi)
                elif x == mid:
                    col = P(r_sh, max(0, i_sh - 1))  # lapel/fold line
                else:
                    col = P(r_sh, i_sh)
                c.set(x, y, col)

    # --- FOREGROUND LAYER: Form-Class A Polished Walnut Cloakroom Counter (x=2..45, y=13..29) ---
    # Deep 6px 3/4 horizontal walnut countertop (y=13..18) + 1px brass bullnose (y=19) + 1px eave shadow (y=20)
    c.rect(2, 13, 45, 18, P("darkwood", 1))
    c.rect(3, 14, 44, 18, P("floorwood", 3))
    c.hline(3, 44, 14, P("floorwood", 4))
    c.hline(4, 40, 15, P("cedar", 4))  # polished wood grain sheen
    c.hline(3, 44, 18, P("cedar", 5))
    c.hline(2, 45, 19, P("yellow", 4))  # gleaming brass counter front trim
    c.hline(3, 34, 19, P("yellow", 5))
    c.hline(3, 44, 20, P("darkwood", 0))  # 1px crisp under-counter eave shadow

    # Props arranged on top of the 6px 3/4 Cloakroom Counter:
    # 1) Left (x=5..17, y=14..17): Emerald-green baize mat with neat rows of brass & white numbered claim tags!
    c.rect(5, 14, 17, 17, P("green", 1))
    c.rect(6, 15, 16, 16, P("green", 2))
    for tx in (7, 10, 13, 15):
        c.set(tx, 15, P("yellow", 5))
        c.set(tx, 16, P("white", 6))

    # 2) Center (x=21..33, y=13..17): Burgundy velvet rental tray holding 2 pairs of brass & pearl Opera Glasses!
    c.rect(21, 14, 33, 17, P("darkwood", 2))
    c.rect(22, 15, 32, 16, P("maple", 2))
    # Pair 1 & Pair 2 of miniature mother-of-pearl + brass opera binoculars
    for bx in (23, 28):
        # Twin barrels + brass bridge + cyan glass lens glint
        c.rect(bx, 14, bx + 2, 16, P("white", 5))
        c.set(bx + 1, 15, P("yellow", 5))  # brass focusing wheel
        c.set(bx, 16, P("glass", 5))
        c.set(bx + 2, 16, P("glass", 5))

    # 3) Right (x=37..42, y=13..17): Polished brass call bell & claim-check spindle
    # Brass service bell
    c.rect(37, 15, 39, 16, P("yellow", 4))
    c.set(38, 14, P("white", 6))
    c.hline(37, 39, 17, P("darkwood", 1))
    # Receipt/ticket spindle with white claim stub
    c.set(42, 16, P("yellow", 3))
    c.rect(41, 14, 42, 15, P("white", 6))
    c.set(42, 13, P("steel", 5))

    # --- Front Vertical Coffered Mahogany Counter Facade (y=21..29) ---
    c.rect(3, 21, 44, 29, P("darkwood", 2))
    c.vline(3, 21, 29, P("darkwood", 0))
    c.vline(44, 21, 29, P("darkwood", 0))
    # 3 Classic recessed walnut panels with brass corner accents
    for px0, px1 in ((6, 15), (19, 28), (32, 41)):
        c.rect(px0, 22, px1, 27, P("darkwood", 0))
        c.rect(px0 + 1, 23, px1 - 1, 26, P("wood", 3))
        c.hline(px0 + 1, px1 - 1, 23, P("wood", 4))
        c.set(px0 + 1, 23, P("yellow", 3))
        c.set(px1 - 1, 23, P("yellow", 3))

    # Brass kickplate & dark base molding (y=28..29)
    c.hline(4, 43, 28, P("yellow", 3))
    c.hline(3, 44, 29, P("darkwood", 0))

    c.verify_strict()
    return c.img


# ---------------------------------------------------------------------------
# Batch Manifest & 4x QA Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c16-opera-box-seats", "공연장 버건디 벨벳 객석 4연석", 4, 2, "A", build_opera_box_seats),
    ("mo2k-c16-ticket-box-off", "클래식 박스오피스 매표 부스", 3, 3, "A", build_ticket_box_off),
    ("mo2k-c16-conductor-stand", "오케스트라 지휘자 포디엄 & 악보대", 2, 2, "C", build_conductor_stand),
    ("mo2k-c16-timpani-pair", "콘서트홀 구리 팀파니 드럼 2구", 3, 2, "C", build_timpani_pair),
    ("mo2k-c16-concert-harp", "클래식 콘서트 그랜드 골드 하프", 2, 3, "C", build_concert_harp),
    ("mo2k-c16-cello-music-std", "오케스트라 첼로 스탠드 & 악보대", 2, 2, "C", build_cello_music_std),
    ("mo2k-c16-backstage-mirror", "분장실 전구 할리우드 메이크업 경대", 3, 3, "A", build_backstage_mirror),
    ("mo2k-c16-costume-rack-th", "백스테이지 무대의상 행거 랙", 3, 3, "C", build_costume_rack_th),
    ("mo2k-c16-playbill-frame", "극장 로비 뮤지컬 포스터 액자", 2, 3, "B", build_playbill_frame),
    ("mo2k-c16-coat-check-cntr", "공연장 로비 물품·외투 보관소", 3, 2, "A", build_coat_check_cntr),
]


def render_preview_4x(built: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w = 300
    card_h = 270
    pad = 16
    header_h = 48
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad * 2 + rows * card_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c16_b08 (Opera House & Classical Concert Hall, 10 items, 4x QA)",
        fill=(242, 232, 196, 255),
        font=font,
    )

    for idx, (item_id, _ko, tw, th, fclass, img) in enumerate(built):
        r = idx // cols
        col = idx % cols
        cx0 = pad + col * (card_w + 12)
        cy0 = header_h + pad + r * (card_h + 12)

        # Card background
        draw.rectangle([cx0, cy0, cx0 + card_w, cy0 + card_h], fill=(38, 36, 50, 255), outline=(84, 76, 104, 255))

        # Checkerboard stage area for 4x sprite
        up = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
        sx = cx0 + (card_w - up.width) // 2
        sy = cy0 + 36 + (196 - up.height) // 2

        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (52, 50, 66, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (44, 42, 58, 255)
                draw.rectangle([sx + tx, sy + ty, sx + min(up.width, tx + 16) - 1, sy + min(up.height, ty + 16) - 1], fill=chk)

        # Subtle 16px*4 (=64px) tile grid lines
        for gx in range(0, up.width + 1, 64):
            draw.line([(sx + gx, sy), (sx + gx, sy + up.height)], fill=(72, 68, 92, 255))
        for gy in range(0, up.height + 1, 64):
            draw.line([(sx, sy + gy), (sx + up.width, sy + gy)], fill=(72, 68, 92, 255))

        sheet.alpha_composite(up, (sx, sy))

        # 1x native thumbnail in top-right of card
        sheet.alpha_composite(img, (cx0 + card_w - img.width - 10, cy0 + 8))

        short_id = item_id.replace("mo2k-c16-", "")
        draw.text((cx0 + 10, cy0 + 8), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 10, cy0 + 22),
            f"{tw}x{th} ({img.width}x{img.height}px)  Class {fclass}",
            fill=(236, 208, 96, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    built = []
    for item_id, name_ko, tw, th, fclass, builder in ITEMS:
        img = builder()
        assert img.size == (tw * 16, th * 16), f"{item_id}: size {img.size} != {(tw * 16, th * 16)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        built.append((item_id, name_ko, tw, th, fclass, img))
        print(f"[OK] {item_id}.png ({img.width}x{img.height}, Class {fclass})")

    render_preview_4x(built)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
