#!/usr/bin/env python3
"""1-Pass blank-slate pixel-art generator for Modern Objects 2000 — Batch c17_b06.

Recording Studio, Mixing Console & Band Rehearsal Room (10 items).
Locked 100% to fable-city.json (pv=0), binary alpha (av=0), zero #000000 pixels.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Exact-palette integer pixel canvas with clipping and helper primitives."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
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

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
        inner_ratio: float = 0.72,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d2 = nx * nx + ny * ny
                if inner_ratio * inner_ratio <= d2 <= 1.05:
                    self.set(x, y, c)


# ---------------------------------------------------------------------------
# 1. mo2k-c17-mixing-console (4x2 = 64x32, Class A)
# Flagship SSL-style 32-channel analog mixing console with faders, VU meters, monitors
# ---------------------------------------------------------------------------
def gen_mixing_console() -> Image.Image:
    cv = Canvas(64, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    white = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    teal = R["teal"]
    pave = R["pavement"]

    # Ground contact shadow (bottom-right offset)
    cv.rect(4, 29, 61, 30, pave[0])
    cv.rect(6, 28, 60, 29, asph[0])

    # Heavy console desk pedestal legs & recessed dark kneehole bay (y=23..29)
    cv.box(3, 23, 16, 29, kuro[0], kuro[1])
    cv.rect(4, 24, 14, 28, kuro[2])
    cv.vline(4, 24, 28, kuro[3])
    cv.rect(7, 25, 12, 27, kuro[1])
    cv.set(12, 26, steel[4])

    cv.box(47, 23, 60, 29, kuro[0], kuro[1])
    cv.rect(48, 24, 58, 28, kuro[2])
    cv.vline(48, 24, 28, kuro[3])
    cv.rect(51, 25, 56, 27, kuro[1])
    cv.set(51, 26, steel[4])

    # Recessed center studio PSU & snake cable bay (x=17..46, y=23..27)
    cv.rect(17, 23, 46, 27, kuro[0])
    cv.rect(19, 24, 44, 26, asph[0])
    cv.rect(25, 24, 38, 26, kuro[2])
    cv.set(27, 25, grn[4])
    cv.set(29, 25, yel[4])
    cv.line(18, 24, 22, 27, kuro[2])
    cv.line(45, 24, 41, 27, kuro[2])

    # Main Console Outer Mahogany/Walnut Side Cheeks (x=2..4 & x=59..61, y=7..22)
    cv.rect(2, 7, 4, 22, wood[1])
    cv.vline(3, 7, 21, wood[4])
    cv.vline(4, 7, 20, cedar[4])
    cv.set(3, 7, cedar[5])

    cv.rect(59, 7, 61, 22, wood[0])
    cv.vline(59, 7, 21, wood[3])
    cv.vline(60, 7, 21, wood[2])
    cv.set(59, 7, cedar[4])

    # SSL Meter Bridge (x=12..51, y=3..10) — Class A 4px top hood + walnut trim + VU face
    cv.box(12, 3, 51, 10, kuro[0], kuro[2])
    cv.hline(13, 50, 3, wood[3])         # warm walnut rear trim strip
    cv.rect(13, 4, 50, 6, kuro[3])       # 3/4 top hood surface
    cv.hline(13, 50, 4, kuro[4])         # top hood rear sheen
    cv.hline(13, 50, 6, steel[3])        # crisp front hood bevel
    # Meter bridge glowing VU windows (y=7..9)
    cv.rect(13, 7, 50, 9, kuro[0])
    for mx in range(14, 28, 2):
        cv.set(mx, 9, grn[3])
        cv.set(mx, 8, grn[4] if (mx % 4 == 0) else yel[4])
        if mx in (18, 24):
            cv.set(mx, 7, red[4])
    # Center twin warm-amber analog stereo VU meters (x=29..34, y=7..9)
    cv.rect(29, 7, 31, 9, yel[4])
    cv.set(30, 7, yel[5])
    cv.set(30, 8, org[3])
    cv.rect(32, 7, 34, 9, yel[4])
    cv.set(33, 7, yel[5])
    cv.set(33, 8, org[3])
    for mx in range(36, 50, 2):
        cv.set(mx, 9, grn[3])
        cv.set(mx, 8, yel[4] if (mx % 6 == 0) else grn[4])
        if mx in (40, 46):
            cv.set(mx, 7, org[4])

    # Twin Nearfield Studio Reference Monitors (Yamaha NS-10 style, left x=4..11 & right x=52..59, y=1..11)
    for sx in (4, 52):
        cv.box(sx, 1, sx + 7, 11, kuro[0], kuro[1])
        cv.rect(sx + 1, 2, sx + 6, 3, kuro[3])
        cv.hline(sx + 1, sx + 6, 4, kuro[4])
        cv.set(sx + 3, 5, steel[3])
        cv.set(sx + 4, 5, steel[4])
        cv.rect(sx + 2, 7, sx + 5, 10, white[5])
        cv.set(sx + 2, 7, white[6])
        cv.set(sx + 3, 8, kuro[0])
        cv.set(sx + 4, 9, kuro[1])
        cv.set(sx + 6, 10, grn[4])

    # Main 32-Channel Console Top Surface (x=5..58, y=11..20 — 10px deep 3/4 desk plane!)
    cv.rect(5, 11, 58, 20, asph[2])
    cv.hline(5, 58, 11, kuro[1])  # crisp recessed shadow under meter bridge
    cv.hline(5, 58, 15, kuro[1])  # horizontal steel bezel separating EQ bay from Fader bay!

    fader_curve_l = [18, 19, 17, 18, 20, 19, 18, 17, 18, 19, 17, 19]
    fader_curve_r = [19, 17, 18, 20, 18, 17, 19, 19, 18, 17, 19, 18]

    for idx, cx in enumerate(range(6, 29, 2)):
        # Upper EQ / Dynamics rotary knob strip (y=12..14)
        cv.set(cx, 12, red[4] if idx % 2 == 0 else org[4])
        cv.set(cx, 13, blu[4] if idx % 3 != 0 else teal[4])
        cv.set(cx, 14, grn[4] if idx % 2 == 0 else steel[4])
        cv.vline(cx + 1, 12, 14, asph[1])
        # Scribble strip tape row (y=16)
        tape_col = [white[4], yel[4], teal[4], white[4], org[4], white[4]][idx % 6]
        cv.set(cx, 16, tape_col)
        cv.set(cx + 1, 16, asph[1])
        # Motorized fader slot (y=17..20) with crisp staggered fader cap
        cv.vline(cx, 17, 20, kuro[0])
        cv.vline(cx + 1, 17, 20, asph[2])
        fy = fader_curve_l[idx % len(fader_curve_l)]
        cv.set(cx, fy, white[6] if idx % 4 != 3 else yel[5])

    for idx, cx in enumerate(range(35, 58, 2)):
        cv.set(cx, 12, red[4] if idx % 2 == 1 else org[4])
        cv.set(cx, 13, teal[4] if idx % 2 == 0 else blu[4])
        cv.set(cx, 14, grn[4] if idx % 2 == 1 else steel[4])
        if cx + 1 <= 57:
            cv.vline(cx + 1, 12, 14, asph[1])
        tape_col = [white[4], blu[4], white[4], yel[4], white[4], red[4]][idx % 6]
        cv.set(cx, 16, tape_col)
        if cx + 1 <= 57:
            cv.set(cx + 1, 16, asph[1])
        cv.vline(cx, 17, 20, kuro[0])
        if cx + 1 <= 57:
            cv.vline(cx + 1, 17, 20, asph[2])
        fy = fader_curve_r[idx % len(fader_curve_r)]
        cv.set(cx, fy, white[6] if idx % 5 != 4 else org[4])

    # Central SSL Master Bus & CRM Monitoring Section (x=29..34, y=12..20)
    cv.rect(29, 12, 34, 20, kuro[2])
    cv.set(30, 12, teal[5])
    cv.set(33, 12, red[4])
    cv.rect(31, 13, 32, 14, steel[5])
    cv.set(31, 13, white[6])
    cv.set(30, 15, yel[4])
    cv.set(31, 15, grn[4])
    cv.set(32, 15, red[4])
    cv.set(33, 15, blu[4])
    cv.hline(30, 33, 16, white[4])
    cv.vline(30, 17, 20, kuro[0])
    cv.vline(33, 17, 20, kuro[0])
    cv.set(30, 18, red[4])
    cv.set(33, 18, red[4])

    # Plush Padded Black Leather Armrest Bolster along front edge (x=4..59, y=21..23)
    cv.hline(4, 59, 21, kuro[3])
    cv.hline(4, 59, 22, kuro[1])
    cv.hline(3, 60, 23, kuro[0])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c17-vocal-booth-gl (3x3 = 48x48, Class A)
# Soundproof wood-and-glass 1-person vocal booth with suspended condenser mic
# ---------------------------------------------------------------------------
def gen_vocal_booth() -> Image.Image:
    cv = Canvas(48, 48)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    glass = R["glass"]
    cwhite = R["coolwhite"]
    white = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cream = R["cream"]
    pave = R["pavement"]
    maple = R["maple"]

    # Ground shadow (bottom-right)
    cv.rect(6, 45, 45, 46, pave[0])
    cv.rect(43, 14, 45, 46, pave[0])

    # Outer Soundproof Booth Frame (x=4..43, y=2..45 — straight vertical outer edges!)
    cv.box(4, 2, 43, 45, dwood[0], cedar[3])

    # Class A 3/4 Roof (y=2..9 — 8px deep parallel rectangular roof!)
    cv.rect(5, 3, 42, 8, cedar[4])
    cv.hline(5, 42, 3, cedar[5])
    cv.hline(5, 42, 5, cedar[3])
    cv.hline(5, 42, 7, cedar[3])
    cv.vline(16, 3, 8, cedar[3])
    cv.vline(31, 3, 8, cedar[3])
    # Silent HVAC Acoustic Ventilation Muffler Box on roof (x=17..30, y=3..6)
    cv.box(17, 3, 30, 6, kuro[0], kuro[2])
    cv.hline(18, 29, 4, kuro[3])
    cv.hline(18, 29, 5, kuro[1])
    cv.set(20, 5, steel[3])
    cv.set(23, 5, steel[3])
    cv.set(27, 5, steel[3])

    # Crisp 1px bright roof front cornice + dark seam + 2px eave shadow (y=9..12)
    cv.hline(5, 42, 9, cedar[6])
    cv.hline(4, 43, 10, wood[0])
    cv.hline(5, 42, 11, wood[2])
    cv.hline(5, 42, 12, cedar[2])

    # Front Soundproof Oak Wall Pillars & Header (y=12..42)
    cv.rect(5, 12, 9, 42, cedar[3])
    cv.vline(5, 12, 42, cedar[4])
    cv.vline(7, 13, 41, cedar[2])
    cv.rect(38, 12, 42, 42, cedar[2])
    cv.vline(39, 12, 42, cedar[3])
    cv.vline(42, 12, 42, wood[2])
    cv.rect(10, 12, 37, 15, cedar[3])
    cv.hline(10, 37, 15, wood[1])

    # Glowing Crimson "REC" Studio Tally Light Box on Header (x=19..28, y=11..14)
    cv.box(19, 11, 28, 14, kuro[0], red[3])
    cv.hline(20, 27, 12, red[4])
    cv.hline(21, 26, 13, red[3])
    cv.set(21, 12, org[5])
    cv.set(23, 12, yel[5])
    cv.set(25, 12, org[5])

    # Heavy Acoustic Double-Glazed Door Frame (x=10..37, y=16..42)
    cv.box(10, 16, 37, 42, kuro[0], kuro[1])
    cv.box(11, 17, 36, 41, kuro[2], asph[1])
    cv.rect(10, 20, 11, 22, yel[3])
    cv.rect(10, 35, 11, 37, yel[3])

    # --- INTERIOR VISIBLE THROUGH SOUNDPROOF GLASS (x=12..35, y=18..40) ---
    # Back wall dark charcoal 3D wedge acoustic foam tiles (x=15..32, y=18..34)
    for ty in range(18, 35):
        for tx in range(15, 33):
            bx = (tx - 15) // 3
            by = (ty - 18) // 3
            if (bx + by) % 2 == 0:
                c = asph[2] if (tx % 2 == 0) else asph[1]
            else:
                c = asph[2] if (ty % 2 == 0) else asph[0]
            cv.set(tx, ty, c)

    # Side interior warm slatted oak acoustic diffusers (x=12..14 & x=33..35, y=18..35)
    for sy in range(18, 36):
        cv.set(12, sy, wood[3])
        cv.set(13, sy, dwood[1])
        cv.set(14, sy, wood[4])
        cv.set(33, sy, wood[3])
        cv.set(34, sy, dwood[1])
        cv.set(35, sy, wood[2])

    # Twin recessed warm LED ceiling downlight pucks (cleanly separated from mic!)
    cv.hline(17, 19, 18, yel[5])
    cv.hline(17, 19, 19, cream[3])
    cv.hline(28, 30, 18, yel[5])
    cv.hline(28, 30, 19, cream[3])

    # Booth burgundy-plum acoustic carpet floor (x=12..35, y=35..40)
    cv.rect(12, 35, 35, 40, maple[0])
    cv.hline(12, 35, 36, maple[1])
    cv.hline(14, 33, 38, maple[1])

    # Angled Black Lyric / Music Sheet Stand inside left (x=14..19, y=30..40)
    cv.vline(16, 33, 39, kuro[0])
    cv.hline(15, 18, 39, kuro[2])
    cv.rect(14, 30, 19, 32, kuro[0])
    cv.rect(15, 30, 18, 31, white[5])
    cv.set(16, 31, steel[3])

    # Studio Headphones hanging on right wall hook (x=30..32, y=27..31)
    cv.set(31, 27, steel[4])
    cv.hline(30, 32, 28, kuro[0])
    cv.vline(30, 29, 31, kuro[1])
    cv.vline(32, 29, 31, kuro[1])
    cv.set(30, 30, yel[3])
    cv.set(32, 30, yel[3])

    # Suspended Large-Diaphragm Studio Condenser Microphone (Neumann U87 style, x=23..27, y=18..29)
    cv.vline(25, 18, 21, kuro[0])        # ceiling suspension boom tube
    cv.set(24, 19, kuro[2])              # coiled mic cable
    # Chrome spider shockmount cradle rings (x=23..27, y=22..25)
    cv.set(23, 23, steel[4])
    cv.set(27, 23, steel[4])
    cv.set(23, 25, steel[3])
    cv.set(27, 25, steel[3])
    # Inverted silver condenser body (y=21..25) + gleaming golden-brass capsule basket (y=26..29)
    cv.rect(24, 21, 26, 25, steel[5])
    cv.vline(25, 21, 25, white[6])
    cv.hline(24, 26, 25, kuro[1])        # capsule collar ring
    cv.rect(24, 26, 26, 28, yel[3])
    cv.vline(25, 26, 28, yel[5])         # bright golden mesh highlight
    cv.set(25, 29, yel[2])
    # Offset Round Black Pop Filter on Gooseneck (x=20..22, y=25..28)
    cv.line(23, 22, 21, 25, kuro[1])     # gooseneck arm
    cv.rect(20, 25, 22, 28, kuro[0])
    cv.rect(20, 26, 21, 27, asph[2])

    # Delicate Double-Pane Soundproof Glass Corner Reflections (never obscuring interior!)
    cv.line(13, 22, 16, 19, glass[5])
    cv.line(13, 24, 17, 20, glass[4])
    cv.line(30, 39, 34, 35, glass[5])
    cv.line(32, 39, 34, 37, cwhite[4])
    cv.vline(12, 18, 40, glass[2])

    # Brushed Stainless Vertical Pull Handle on Door Right (x=34, y=26..32)
    cv.set(33, 27, steel[3])
    cv.set(33, 31, steel[3])
    cv.vline(34, 26, 32, steel[5])
    cv.set(34, 26, white[6])

    # Floated Acoustic Isolation Plinth Base (y=43..45)
    cv.rect(5, 43, 42, 43, cedar[4])
    cv.rect(4, 44, 43, 45, kuro[0])
    cv.hline(5, 42, 44, kuro[2])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c17-drum-kit-rock (4x3 = 64x48, Class C)
# Full band-rehearsal 5-piece deep-crimson acoustic drum kit with brass cymbals & stool
# ---------------------------------------------------------------------------
def gen_drum_kit() -> Image.Image:
    cv = Canvas(64, 48)
    maple = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    cream = R["cream"]
    white = R["white"]
    steel = R["steel"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    pave = R["pavement"]
    cedar = R["cedar"]

    # Ground projected shadows beneath stands & shells (open-frame Class C)
    cv.ellipse_fill(31.5, 43.5, 11.5, 2.5, pave[0])
    cv.ellipse_fill(16.0, 42.5, 6.5, 2.0, pave[0])
    cv.ellipse_fill(46.5, 42.5, 7.0, 2.2, pave[0])
    cv.ellipse_fill(8.0, 43.0, 5.0, 1.6, pave[0])
    cv.ellipse_fill(54.5, 43.0, 5.5, 1.8, pave[0])

    # --- 1. Drummer's Round Padded Black Throne behind the kit (x=28..35, y=5..15) ---
    cv.line(31, 11, 28, 16, steel[3])
    cv.line(32, 11, 35, 16, steel[3])
    cv.vline(31, 10, 15, steel[4])
    cv.ellipse_fill(31.5, 8.0, 4.5, 2.6, kuro[0])
    cv.ellipse_fill(31.5, 7.2, 4.0, 2.0, kuro[2])
    cv.hline(30, 33, 6, kuro[3])

    # --- 2. Hardware Tripod Bases ---
    # Left Crash Cymbal Boom Stand (mast at x=14, y=12..40)
    cv.vline(14, 12, 39, steel[4])
    cv.vline(13, 14, 38, kuro[1])
    cv.line(14, 36, 10, 41, steel[3])
    cv.line(14, 36, 18, 41, steel[3])
    cv.set(10, 41, kuro[0])
    cv.set(18, 41, kuro[0])

    # Right Ride Cymbal Boom Stand (mast at x=54, y=15..42)
    cv.vline(54, 15, 41, steel[4])
    cv.vline(55, 16, 40, steel[2])
    cv.line(54, 37, 49, 43, steel[4])
    cv.line(54, 37, 59, 43, steel[4])
    cv.line(54, 37, 55, 40, steel[2])
    cv.hline(51, 57, 40, steel[2])
    cv.rect(48, 43, 49, 44, kuro[0])
    cv.rect(59, 43, 60, 44, kuro[0])

    # Far-Left Hi-Hat Stand & Foot Pedal (mast at x=8, y=14..43)
    cv.vline(8, 14, 42, steel[4])
    cv.line(8, 37, 3, 43, steel[4])
    cv.line(8, 37, 12, 43, steel[3])
    cv.set(3, 43, kuro[0])
    cv.set(12, 43, kuro[0])
    cv.line(8, 42, 10, 44, steel[5])
    cv.set(10, 44, kuro[1])

    # --- 3. Snare Drum on Chrome Basket Stand (viewer's left: x=11..21, y=22..43) ---
    cv.vline(16, 31, 41, steel[4])
    cv.vline(17, 31, 40, steel[2])
    cv.line(16, 37, 12, 43, steel[4])
    cv.line(16, 37, 21, 43, steel[4])
    cv.set(12, 43, kuro[0])
    cv.set(21, 43, kuro[0])
    cv.hline(13, 20, 31, kuro[1])
    # 14" Crimson/Chrome Snare Drum cylinder (x=11..21, y=22..30)
    cv.rect(11, 25, 21, 30, maple[0])
    cv.rect(12, 26, 20, 29, red[2])
    cv.rect(13, 26, 16, 29, red[3])
    for lx in (12, 15, 18, 20):
        cv.vline(lx, 26, 29, steel[5])
    cv.hline(12, 20, 30, steel[4])
    # 5px Elliptical Coated White Snare Batter Head (y=22..26)
    cv.ellipse_fill(16.0, 24.2, 5.3, 2.5, steel[4])
    cv.ellipse_fill(16.0, 24.2, 4.3, 1.8, white[5])
    cv.hline(14, 18, 24, white[6])
    # Crisp pair of hickory drumsticks resting neatly across snare top
    cv.line(13, 24, 19, 25, cedar[5])
    cv.line(14, 25, 19, 23, cedar[6])

    # --- 4. 16" Deep-Crimson Floor Tom (viewer's right: x=41..52, y=23..43) ---
    cv.vline(41, 33, 43, steel[4])
    cv.set(41, 43, kuro[0])
    cv.vline(47, 35, 44, steel[5])
    cv.set(47, 44, kuro[0])
    cv.vline(52, 33, 42, steel[3])
    cv.set(52, 42, kuro[0])
    cv.rect(41, 26, 52, 38, maple[0])
    cv.rect(42, 27, 51, 38, maple[2])
    cv.rect(43, 27, 46, 38, red[3])
    cv.vline(44, 28, 37, red[4])
    cv.rect(49, 27, 51, 38, maple[1])
    for lx in (42, 46, 50):
        cv.vline(lx, 28, 37, steel[5])
    cv.hline(42, 51, 38, steel[4])
    cv.hline(43, 50, 39, steel[3])
    # 6px Elliptical White Coated Batter Head on Floor Tom (y=23..28)
    cv.ellipse_fill(46.5, 25.5, 5.8, 2.8, steel[5])
    cv.ellipse_fill(46.5, 25.5, 4.7, 2.0, white[5])
    cv.hline(44, 49, 25, white[6])
    cv.set(46, 26, white[3])

    # --- 5. Center 22" Deep-Crimson Bass Drum (x=24..39, y=21..43) ---
    cv.line(24, 37, 21, 43, steel[4])
    cv.set(21, 43, kuro[0])
    cv.line(39, 37, 42, 43, steel[4])
    cv.set(42, 43, kuro[0])
    # Curved horizontal bass drum shell top visible in 3/4 view (y=21..29)
    cv.ellipse_fill(31.5, 26.0, 7.8, 4.8, maple[0])
    cv.ellipse_fill(31.5, 25.8, 7.0, 4.0, maple[2])
    cv.rect(26, 22, 37, 27, red[2])
    cv.hline(27, 35, 23, red[4])
    cv.hline(26, 36, 24, red[3])
    cv.rect(30, 20, 33, 24, steel[4])
    cv.vline(31, 18, 23, steel[6])
    for lx in (26, 29, 34, 37):
        cv.vline(lx, 23, 26, steel[5])

    # Circular Front Resonant Bass Drumhead (cx=31.5, cy=34.5, r=7.5 -> y=27..42)
    cv.ellipse_fill(31.5, 34.5, 7.6, 7.6, maple[0])
    cv.ellipse_fill(31.5, 34.5, 6.7, 6.7, maple[3])
    cv.ellipse_fill(31.5, 34.5, 5.8, 5.8, cream[5])
    cv.ellipse_fill(31.0, 34.0, 4.6, 4.6, cream[6])
    for cx_claw, cy_claw in ((25, 31), (38, 31), (25, 38), (38, 38), (31, 27), (32, 41)):
        cv.set(cx_claw, cy_claw, steel[5])
    # Acoustic mic port-hole + rock crest bar
    cv.rect(33, 36, 35, 38, kuro[0])
    cv.set(34, 37, asph[0])
    cv.hline(28, 35, 32, kuro[1])
    cv.hline(29, 34, 33, red[3])

    # --- 6. Twin Mounted Rack Toms (10" High Tom x=21..29, 12" Mid Tom x=33..41, y=14..23) ---
    for tx0, tx1 in ((21, 29), (33, 41)):
        tcx = (tx0 + tx1) / 2.0
        cv.rect(tx0, 17, tx1, 22, maple[0])
        cv.rect(tx0 + 1, 18, tx1 - 1, 22, maple[2])
        cv.rect(tx0 + 1, 18, tx0 + 3, 22, red[3])
        cv.vline(tx0 + 2, 18, 21, red[4])
        cv.vline(tx0 + 1, 18, 22, steel[5])
        cv.vline(tx0 + 4, 19, 22, steel[5])
        cv.vline(tx1 - 1, 18, 22, steel[4])
        cv.hline(tx0 + 1, tx1 - 1, 23, steel[4])
        cv.ellipse_fill(tcx, 16.0, (tx1 - tx0) / 2.0 + 0.4, 2.4, steel[5])
        cv.ellipse_fill(tcx, 16.0, (tx1 - tx0) / 2.0 - 0.6, 1.6, white[5])
        cv.hline(tx0 + 2, tx1 - 2, 16, white[6])

    # --- 7. Gleaming Golden-Brass Cymbals (Hi-Hat, 18" Crash, 20" Ride) ---
    cv.ellipse_fill(8.0, 20.0, 5.2, 2.0, org[2])
    cv.hline(3, 13, 19, kuro[0])
    cv.ellipse_fill(8.0, 18.2, 5.2, 2.0, yel[2])
    cv.ellipse_fill(8.0, 18.0, 4.3, 1.4, yel[4])
    cv.line(5, 18, 11, 18, yel[5])
    cv.rect(7, 17, 9, 18, cream[6])
    cv.set(8, 16, steel[5])

    cv.ellipse_fill(14.5, 9.5, 6.8, 3.1, yel[1])
    cv.ellipse_fill(14.5, 9.3, 6.0, 2.5, yel[3])
    cv.ellipse_fill(14.0, 9.0, 4.8, 1.9, yel[4])
    cv.line(9, 9, 19, 9, yel[5])
    cv.line(10, 8, 17, 10, yel[5])
    cv.line(11, 11, 18, 11, org[3])
    cv.rect(13, 8, 15, 9, cream[6])
    cv.set(14, 7, steel[5])

    cv.ellipse_fill(51.5, 12.5, 7.6, 3.5, yel[1])
    cv.ellipse_fill(51.5, 12.3, 6.8, 2.9, yel[3])
    cv.ellipse_fill(51.0, 12.0, 5.5, 2.2, yel[4])
    cv.ellipse_ring(51.5, 12.3, 5.6, 2.3, org[3], 0.78)
    cv.line(45, 12, 57, 12, yel[5])
    cv.line(47, 11, 55, 13, yel[5])
    cv.rect(50, 11, 53, 12, cream[6])
    cv.set(51, 10, steel[6])
    cv.line(51, 10, 55, 15, steel[5])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c17-guitar-amp-stack (2x3 = 32x48, Class A)
# Black-tolex and gold-trim tube guitar amplifier head atop twin 4x12 cabinets
# ---------------------------------------------------------------------------
def gen_guitar_amp_stack() -> Image.Image:
    cv = Canvas(32, 48)
    kuro = R["kuro"]
    asph = R["asphalt"]
    ibus = R["ibushi"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    cream = R["cream"]
    white = R["white"]
    pave = R["pavement"]
    navy = R["navy"]

    # Ground shadow
    cv.rect(4, 45, 29, 46, pave[0])
    cv.rect(26, 18, 28, 45, pave[0])

    # --- 1. Top Tube Amplifier Head (x=4..25, y=3..15) ---
    cv.box(4, 3, 25, 15, kuro[0], kuro[1])
    # Class A Top Face (y=3..8 — 6px deep flat black-tolex top!)
    cv.rect(5, 4, 24, 7, kuro[2])
    for tx in range(6, 24, 2):
        cv.set(tx, 4, kuro[3])
        cv.set(tx + 1 if tx + 1 < 24 else tx, 6, kuro[1])
    # Heavy rubber carry strap handle with chrome end-caps (x=10..19, y=5)
    cv.set(10, 5, steel[5])
    cv.hline(11, 18, 5, kuro[0])
    cv.hline(11, 18, 4, kuro[3])
    cv.set(19, 5, steel[5])
    # Crisp 1px front top lip (y=8)
    cv.hline(5, 24, 8, kuro[4])
    cv.set(4, 3, kuro[2])
    cv.set(25, 3, kuro[2])
    cv.set(4, 8, kuro[0])
    cv.set(25, 8, kuro[0])

    # Amp head front grille strip (y=9..11) + white cursive script badge
    cv.rect(5, 9, 24, 11, kuro[0])
    cv.hline(11, 18, 10, white[5])
    cv.set(12, 10, white[6])
    cv.set(15, 10, white[6])
    cv.set(17, 10, white[6])
    cv.hline(5, 24, 11, yel[2])

    # Signature Brushed-Gold Plexi Control Faceplate (x=5..24, y=12..14)
    cv.rect(5, 12, 24, 14, yel[3])
    cv.hline(5, 24, 12, yel[4])
    cv.set(6, 13, red[4])
    cv.set(6, 12, org[5])
    cv.set(8, 13, org[3])
    for kx in (10, 12, 14, 16, 18, 20):
        cv.set(kx, 13, kuro[0])
        cv.set(kx, 12, yel[5])
    cv.set(23, 13, steel[5])

    # --- 2. Twin Stacked 4x12 Speaker Cabinets (Upper: y=16..30, Lower: y=31..44) ---
    for cy0, cy1 in ((16, 30), (31, 44)):
        cv.box(3, cy0, 26, cy1, kuro[0], kuro[1])
        # Exposed 1px 3/4 cabinet top shelf rim at left/right edges + recessed shadow under head
        cv.hline(3, 26, cy0, kuro[3])
        if cy0 == 16:
            cv.hline(5, 24, cy0, kuro[2])
        cv.vline(4, cy0 + 1, cy1 - 1, kuro[2])
        cv.vline(25, cy0 + 1, cy1 - 1, kuro[1])
        for cx_c, cy_c in ((3, cy0), (26, cy0), (3, cy1), (26, cy1)):
            cv.set(cx_c, cy_c, kuro[0])

        # Crisp vintage cream piping border around speaker grille
        cv.box(5, cy0 + 1, 24, cy1 - 1, cream[4], asph[1])

        # Textured woven grille cloth + 4 subtle 12" speaker cones behind mesh
        cone_centers = [
            (10.0, cy0 + 4.5),
            (19.0, cy0 + 4.5),
            (10.0, cy0 + 9.5),
            (19.0, cy0 + 9.5),
        ]
        for gy in range(cy0 + 2, cy1 - 1):
            for gx in range(6, 24):
                base = ibus[1] if ((gx + gy) % 2 == 0) else asph[1]
                for ccx, ccy in cone_centers:
                    d = math.hypot(gx - ccx, gy - ccy)
                    if 1.4 <= d <= 3.1:
                        base = asph[2] if ((gx + gy) % 2 == 0) else kuro[2]
                        break
                    elif d < 1.2:
                        base = kuro[0]
                        break
                cv.set(gx, gy, base)

        ly = cy0 + 4
        cv.hline(12, 17, ly, white[5])
        cv.set(13, ly, white[6])
        cv.set(16, ly, white[6])

    # Heavy rubber cabinet feet (y=45)
    cv.rect(5, 45, 7, 45, kuro[0])
    cv.rect(22, 45, 24, 45, kuro[0])

    # --- 3. Coiled Instrument Guitar Cable plugged into Head & looping on Floor ---
    cv.set(24, 13, steel[5])
    cv.vline(25, 13, 16, kuro[1])
    cv.vline(26, 16, 28, navy[0])
    cv.vline(27, 28, 42, kuro[1])
    cv.ellipse_ring(25.0, 44.0, 4.8, 1.8, kuro[0], 0.55)
    cv.ellipse_ring(25.0, 43.7, 4.0, 1.3, navy[2], 0.50)
    cv.hline(23, 27, 43, steel[3])
    cv.set(20, 44, steel[5])
    cv.set(19, 44, yel[4])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c17-synth-stand-2t (3x2 = 48x32, Class C)
# 2-tier black A-frame keyboard stand holding 88-key digital piano + modular synth
# ---------------------------------------------------------------------------
def gen_synth_stand() -> Image.Image:
    cv = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    white = R["white"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    teal = R["teal"]
    blu = R["blue"]
    pink = R["pink"]
    grn = R["green"]
    pave = R["pavement"]

    # Open-frame Class C projected floor shadows
    cv.rect(4, 29, 11, 30, pave[0])
    cv.rect(37, 29, 44, 30, pave[0])
    cv.hline(11, 37, 29, pave[0])

    # --- 1. Black Anodized Aluminum 2-Tier A-Frame / Z-Frame Stand ---
    cv.rect(7, 25, 10, 26, kuro[0])
    cv.rect(37, 25, 40, 26, kuro[0])
    cv.hline(8, 39, 26, kuro[1])
    cv.hline(8, 39, 25, kuro[2])

    cv.line(8, 6, 5, 29, kuro[1])
    cv.line(9, 6, 6, 29, kuro[3])
    cv.line(8, 15, 9, 25, kuro[0])
    cv.rect(4, 29, 7, 30, kuro[0])
    cv.set(5, 29, org[4])

    cv.line(39, 6, 42, 29, kuro[1])
    cv.line(38, 6, 41, 29, kuro[2])
    cv.line(39, 15, 38, 25, kuro[0])
    cv.rect(40, 29, 43, 30, kuro[0])
    cv.set(42, 29, org[4])

    # Piano Sustain Damper Pedal on studio floor (x=21..25, y=27..30)
    cv.line(23, 24, 23, 27, kuro[1])
    cv.rect(21, 27, 25, 29, kuro[0])
    cv.rect(22, 28, 24, 29, kuro[2])
    cv.rect(22, 29, 23, 30, steel[5])

    # --- 2. Upper Tier: Glowing Modular Analog Synthesizer (x=8..39, y=1..12) ---
    cv.box(8, 1, 39, 12, kuro[0], kuro[1])
    # Walnut wood end-cheeks (x=8..9 & x=38..39) + 2px 3/4 rear top trim
    cv.rect(8, 1, 9, 12, wood[2])
    cv.vline(9, 2, 11, cedar[4])
    cv.rect(38, 1, 39, 12, wood[1])
    cv.vline(38, 2, 11, wood[3])
    cv.hline(10, 37, 2, kuro[3])      # 3/4 top chassis lip

    # Angled Analog Synth Control Panel (x=10..37, y=3..7)
    cv.rect(10, 3, 37, 7, kuro[2])
    # Glowing cyan OLED waveform oscilloscope display (x=11..15, y=3..5)
    cv.rect(11, 3, 15, 5, teal[1])
    cv.set(11, 4, teal[4])
    cv.set(12, 3, teal[5])
    cv.set(13, 4, grn[5])
    cv.set(14, 5, teal[4])
    cv.set(15, 4, teal[5])

    for kx in (17, 19, 21, 23, 25, 27):
        cv.set(kx, 3, steel[5])
        cv.set(kx, 5, steel[4])

    # Modular patchbay matrix on right (x=29..36, y=3..6) with colorful arching patch cords
    cv.rect(29, 3, 36, 6, kuro[0])
    for px_i in range(30, 36, 2):
        cv.set(px_i, 3, steel[4])
        cv.set(px_i, 5, steel[3])
    cv.line(30, 3, 33, 5, red[4])
    cv.line(32, 3, 35, 6, yel[4])
    cv.line(27, 4, 31, 6, pink[4])
    cv.set(20, 4, blu[4])

    # Glowing 16-step warm amber/red analog sequencer LED bar (x=11..27, y=6)
    for sx in range(11, 28, 2):
        cv.set(sx, 6, yel[5] if sx == 17 else (org[4] if sx % 4 == 3 else red[3]))

    # 37-Key Compact Synth Keybed (x=10..37, y=8..11)
    cv.rect(10, 8, 37, 11, white[5])
    cv.hline(10, 37, 10, white[6])
    for kx in range(10, 38):
        if (kx - 10) % 2 == 1:
            cv.vline(kx, 9, 11, white[2])
        note = (kx - 10) % 7
        if note in (1, 2, 4, 5, 6) and kx < 37:
            cv.vline(kx, 8, 9, kuro[0])
    cv.rect(12, 12, 13, 13, kuro[3])
    cv.rect(34, 12, 35, 13, kuro[3])

    # --- 3. Lower Tier: 88-Key Digital Stage Piano (x=2..45, y=14..24) ---
    cv.box(2, 14, 45, 24, kuro[0], kuro[1])
    cv.rect(2, 14, 3, 24, wood[2])
    cv.vline(3, 15, 23, cedar[4])
    cv.rect(44, 14, 45, 24, wood[1])
    cv.vline(44, 15, 23, wood[3])

    # Stage Piano 4px 3/4 Top Control Deck (x=4..43, y=14..17)
    cv.hline(4, 43, 14, kuro[3])
    cv.rect(4, 15, 43, 17, kuro[2])
    # Left pitch-bend & modulation wheels (x=4..6, y=18..21)
    cv.rect(4, 18, 6, 22, kuro[1])
    cv.vline(4, 19, 21, steel[4])
    cv.vline(6, 19, 21, red[4])
    # Stage-piano red program panel, glowing amber OLED patch display & encoders
    cv.rect(9, 16, 16, 17, red[2])
    cv.set(10, 16, white[5])
    cv.set(13, 16, yel[4])
    cv.set(15, 16, steel[5])
    cv.rect(21, 15, 26, 17, kuro[0])
    cv.hline(22, 25, 16, org[4])
    cv.set(23, 16, yel[5])
    for kx in (29, 32, 35, 38, 41):
        cv.set(kx, 16, steel[4])
    cv.set(30, 17, grn[4])
    cv.set(36, 17, teal[4])

    # Crimson felt keybed rail + Full-Width 88-Key Ivory & Ebony Keybed (x=7..43, y=18..22)
    cv.hline(7, 43, 18, red[2])
    cv.rect(7, 19, 43, 22, white[5])
    cv.hline(7, 43, 21, white[6])
    cv.hline(7, 43, 22, white[3])
    for kx in range(7, 44):
        note = (kx - 7) % 7
        if note in (1, 2, 4, 5, 6) and kx < 43:
            cv.vline(kx, 19, 20, kuro[0])
        elif kx > 7:
            cv.set(kx, 22, white[2])

    cv.hline(3, 44, 23, kuro[2])
    cv.hline(2, 45, 24, kuro[0])
    cv.rect(8, 24, 10, 25, steel[3])
    cv.rect(37, 24, 39, 25, steel[3])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c17-guitar-rack-5 (3x2 = 48x32, Class C)
# Padded studio 5-guitar floor rack holding electric, sunburst acoustic & bass guitars
# ---------------------------------------------------------------------------
def gen_guitar_rack() -> Image.Image:
    cv = Canvas(48, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    fwood = R["floorwood"]
    cream = R["cream"]
    white = R["white"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    org = R["orange"]
    teal = R["teal"]
    pave = R["pavement"]

    # Ground projected shadow under open-frame rack
    cv.rect(5, 29, 44, 30, pave[0])
    cv.hline(6, 43, 28, asph[0])

    # --- 1. Rear Rack Structure (Neck Yoke Crossbar & Rear Base Bar) ---
    cv.hline(4, 43, 11, kuro[2])
    cv.hline(4, 43, 12, kuro[0])
    cv.hline(5, 42, 25, asph[2])
    cv.hline(5, 42, 26, kuro[0])

    # Left A-frame tubular steel side upright (x=3..6, y=11..29)
    cv.line(5, 11, 6, 25, kuro[0])
    cv.line(5, 11, 3, 29, kuro[2])
    cv.line(6, 12, 4, 29, asph[3])
    cv.line(3, 29, 6, 25, kuro[1])
    cv.rect(3, 29, 4, 30, kuro[0])

    # --- 2. Five Iconic Guitars Standing at 3/4 Rack Angle ---
    # Slot 1 (x=6..12): Fiesta-Red Stratocaster Electric
    # Slender sculpted Fender headstock & maple neck (y=3..14)
    cv.vline(9, 3, 6, cedar[5])
    cv.set(8, 3, cedar[6])
    cv.set(8, 4, cedar[5])
    cv.set(7, 4, steel[5])
    cv.set(7, 5, steel[5])
    cv.vline(9, 7, 15, cedar[4])
    # Double-cutaway Strat body (x=6..12, y=15..27)
    cv.ellipse_fill(9.0, 22.0, 3.2, 4.8, red[0])
    cv.ellipse_fill(8.6, 21.8, 2.7, 4.4, red[3])
    cv.vline(7, 15, 19, red[4])       # longer upper Strat horn!
    cv.set(7, 15, red[5])
    cv.vline(10, 17, 19, red[2])      # lower cutaway horn
    cv.rect(8, 19, 10, 24, white[5])  # crisp white pickguard
    cv.set(9, 20, steel[4])
    cv.set(9, 22, steel[4])
    cv.set(9, 24, steel[5])
    cv.vline(12, 19, 25, dwood[0])

    # Slot 2 (x=13..19): Lake-Placid Blue 4-String Jazz Bass (tall bass headstock y=1..5!)
    cv.vline(16, 1, 5, cedar[5])
    cv.set(15, 1, cedar[6])
    cv.set(15, 2, cedar[5])
    cv.set(14, 2, steel[5])
    cv.set(14, 4, steel[5])
    cv.vline(16, 6, 15, dwood[2])     # slim rosewood fretboard
    # Offset Jazz Bass body (x=13..19, y=15..27)
    cv.ellipse_fill(16.2, 22.0, 3.3, 4.9, blu[0])
    cv.ellipse_fill(15.8, 21.8, 2.8, 4.5, blu[3])
    cv.vline(14, 15, 22, blu[4])      # tall upper bass horn
    cv.set(14, 15, blu[5])
    cv.rect(15, 19, 17, 23, white[5])
    cv.vline(17, 22, 25, steel[5])
    cv.hline(15, 16, 25, steel[5])
    cv.vline(19, 19, 25, blu[0])

    # Slot 3 (x=20..28): Warm Honey-Sunburst Dreadnought Acoustic (clear figure-8 waist!)
    cv.rect(23, 2, 24, 5, wood[2])    # 3+3 acoustic mahogany headstock
    cv.set(22, 3, yel[4])
    cv.set(25, 3, yel[4])
    cv.vline(24, 6, 14, dwood[1])
    # Sculpted figure-8 acoustic body: upper bout (y=14..18), pinched waist (y=19), wide lower bout (y=20..27)
    cv.ellipse_fill(24.0, 16.5, 3.0, 2.6, dwood[0])
    cv.ellipse_fill(24.0, 22.8, 4.1, 4.2, dwood[0])
    cv.ellipse_fill(23.7, 16.5, 2.4, 2.1, fwood[2])
    cv.ellipse_fill(23.7, 22.7, 3.5, 3.6, fwood[3])
    cv.ellipse_fill(23.6, 22.6, 2.3, 2.4, yel[4])
    cv.set(23, 22, yel[5])
    # Round dark soundhole + cream rosette + dark rosewood bridge
    cv.rect(23, 17, 24, 19, dwood[0])
    cv.set(22, 18, cream[4])
    cv.set(25, 18, cream[4])
    cv.hline(22, 25, 23, dwood[1])
    cv.hline(23, 24, 23, cream[5])
    cv.vline(28, 20, 26, dwood[0])
    cv.vline(27, 21, 25, wood[2])

    # Slot 4 (x=29..35): Vintage Amber-Burst Les Paul Electric
    cv.rect(31, 3, 32, 6, kuro[1])    # black Gibson open-book headstock
    cv.set(30, 4, yel[3])
    cv.set(33, 4, yel[3])
    cv.vline(32, 7, 15, dwood[2])
    cv.set(32, 9, cream[5])
    cv.set(32, 12, cream[5])
    # Single-cutaway Les Paul body with cream binding (x=29..35, y=15..27)
    cv.ellipse_fill(32.2, 22.4, 3.3, 4.5, wood[1])
    cv.ellipse_fill(31.8, 17.5, 2.1, 2.1, cream[5])
    cv.ellipse_fill(31.8, 22.2, 2.8, 4.0, cream[5])
    cv.ellipse_fill(31.8, 22.2, 2.2, 3.4, org[3])
    cv.rect(31, 18, 32, 24, yel[4])
    cv.hline(31, 33, 19, steel[5])    # neck humbucker
    cv.hline(31, 33, 22, steel[5])    # bridge humbucker
    cv.hline(31, 33, 24, steel[6])
    cv.vline(35, 20, 25, dwood[0])

    # Slot 5 (x=36..42): Seafoam-Teal Telecaster Electric
    cv.vline(39, 3, 6, cream[4])      # slender Tele headstock
    cv.set(38, 3, cream[5])
    cv.set(37, 4, steel[5])
    cv.vline(39, 7, 15, cream[4])
    # Seafoam-mint Tele body (x=36..42, y=15..27)
    cv.ellipse_fill(39.0, 22.0, 3.1, 4.8, teal[0])
    cv.ellipse_fill(38.7, 21.8, 2.6, 4.4, teal[3])
    cv.vline(37, 16, 24, teal[4])
    cv.set(37, 16, teal[5])
    cv.rect(38, 19, 40, 22, kuro[1])  # black Tele pickguard
    cv.rect(38, 23, 39, 25, steel[5])
    cv.vline(40, 21, 25, steel[4])

    # --- 3. Front Lower Padded Cradle Rail & Right Rack Upright ---
    cv.hline(4, 43, 27, asph[3])
    cv.hline(4, 43, 28, kuro[1])
    for sep_x in (12, 20, 28, 35):
        cv.vline(sep_x, 26, 28, asph[4])
        cv.set(sep_x, 11, asph[4])

    cv.line(42, 11, 41, 25, kuro[0])
    cv.line(42, 11, 44, 29, kuro[1])
    cv.line(41, 12, 43, 28, asph[2])
    cv.line(41, 25, 44, 29, kuro[0])
    cv.rect(43, 29, 44, 30, kuro[0])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c17-outboard-rack-eq (2x3 = 32x48, Class A)
# 19-inch studio oak equipment rack with glowing warm amber VU tube compressors & patchbays
# ---------------------------------------------------------------------------
def gen_outboard_rack() -> Image.Image:
    cv = Canvas(32, 48)
    wood = R["wood"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    navy = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    teal = R["teal"]
    white = R["white"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(5, 45, 29, 46, pave[0])
    cv.rect(28, 12, 29, 46, pave[0])

    # Straight-sided 19-inch Golden Oak Studio Rack Cabinet (x=3..28, y=3..44)
    cv.box(3, 3, 28, 44, dwood[0], cedar[3])

    # Class A 3/4 Oak Top Surface (y=3..9 — 7px deep parallel rectangular top!)
    cv.rect(4, 4, 27, 8, cedar[4])
    cv.hline(4, 27, 4, cedar[5])
    cv.hline(6, 14, 6, fwood[4])
    cv.hline(16, 25, 7, cedar[3])
    # Studio black DI box + brass-plug patch cord resting on top right (x=18..25, y=4..7)
    cv.box(18, 4, 24, 7, kuro[0], kuro[2])
    cv.hline(19, 23, 5, kuro[3])
    cv.set(19, 6, grn[4])
    cv.set(25, 6, yel[4])
    # Crisp 1px bright oak front lip + 1px dark eave seam (y=9..10)
    cv.hline(4, 27, 9, cedar[6])
    cv.hline(3, 28, 10, wood[0])

    # Left & Right Oak Side Cheeks with grain ticks (x=4..5 & x=26..27, y=11..43)
    cv.rect(4, 11, 5, 43, cedar[4])
    cv.vline(5, 11, 43, wood[3])
    for gy in (16, 24, 33, 40):
        cv.set(4, gy, fwood[4])
    cv.rect(26, 11, 27, 43, cedar[2])
    cv.vline(27, 11, 43, wood[2])

    # Interior 19-inch Rack Bay Frame (x=6..25, y=11..43)
    cv.rect(6, 11, 25, 43, kuro[0])

    # Unit 1 (y=11..14): Furman Studio Power Conditioner
    cv.rect(6, 11, 25, 14, kuro[1])
    cv.set(7, 12, red[4])
    cv.rect(9, 12, 11, 13, steel[4])
    cv.rect(20, 12, 22, 13, steel[4])
    cv.set(14, 12, grn[4])
    cv.set(15, 12, grn[5])
    cv.set(16, 12, grn[4])
    cv.set(17, 12, yel[4])
    cv.hline(6, 25, 14, kuro[0])

    # Unit 2 (y=15..20): Classic Silver Tube Leveling Amplifier (LA-2A style)
    cv.rect(6, 15, 25, 20, steel[5])
    cv.hline(6, 25, 15, steel[6])
    cv.hline(6, 25, 20, kuro[0])
    cv.set(6, 16, steel[2])
    cv.set(25, 16, steel[2])
    cv.rect(9, 17, 10, 18, kuro[0])
    cv.set(9, 16, steel[3])
    cv.rect(13, 17, 14, 18, kuro[0])
    cv.set(13, 16, steel[3])
    cv.box(17, 16, 23, 19, kuro[1], yel[4])
    cv.hline(18, 22, 17, yel[5])
    cv.set(20, 18, org[4])
    cv.set(21, 17, org[3])

    # Unit 3 (y=21..26): Dual-Channel Stereo Tube Bus Compressor
    cv.rect(6, 21, 25, 26, kuro[2])
    cv.hline(6, 25, 26, kuro[0])
    cv.set(6, 22, steel[4])
    cv.set(25, 22, steel[4])
    for vx in (8, 19):
        cv.rect(vx, 22, vx + 4, 24, yel[4])
        cv.hline(vx + 1, vx + 3, 22, yel[5])
        cv.set(vx + 2, 23, org[4])
        cv.set(vx + 2, 24, org[2])
    cv.set(14, 22, steel[5])
    cv.set(17, 22, steel[5])
    cv.set(14, 24, white[5])
    cv.set(15, 24, white[5])
    cv.set(17, 24, org[4])

    # Unit 4 (y=27..32): Vintage Navy Pultec Tube Mastering Program EQ
    cv.rect(6, 27, 25, 32, navy[2])
    cv.hline(6, 25, 27, navy[3])
    cv.hline(6, 25, 32, kuro[0])
    cv.set(6, 28, steel[5])
    cv.set(25, 28, steel[5])
    for kx in (9, 12, 16, 19):
        cv.set(kx, 29, steel[5])
        cv.set(kx, 30, kuro[0])
    cv.set(23, 29, org[5])
    cv.set(23, 30, red[4])

    # Unit 5 (y=33..38): 96-Point Bantam Patchbay with Silver-Tipped Looping Patch Cords
    cv.rect(6, 33, 25, 38, asph[2])
    cv.hline(7, 24, 33, white[5])
    cv.hline(6, 25, 38, kuro[0])
    for jx in range(8, 24, 2):
        cv.set(jx, 34, kuro[0])
        cv.set(jx, 36, kuro[0])
    cv.line(9, 35, 12, 37, red[4])
    cv.line(12, 37, 14, 36, red[3])
    cv.set(9, 34, steel[5])
    cv.set(14, 36, steel[5])

    cv.line(16, 35, 18, 37, yel[4])
    cv.set(16, 34, steel[5])
    cv.set(18, 36, steel[5])

    cv.line(20, 35, 23, 36, teal[4])
    cv.set(20, 34, steel[5])
    cv.set(23, 36, steel[5])

    # Unit 6 (y=39..43): Mastering Clock / AD-DA Converter
    cv.rect(6, 39, 25, 43, kuro[1])
    cv.hline(8, 13, 41, teal[4])
    cv.set(16, 41, grn[4])
    cv.set(18, 41, grn[4])
    cv.set(22, 41, yel[4])

    # Oak Bottom Apron & Studio Caster Wheels (y=44..46)
    cv.hline(4, 27, 44, wood[2])
    cv.rect(5, 45, 7, 46, kuro[0])
    cv.set(6, 45, steel[3])
    cv.rect(24, 45, 26, 46, kuro[0])
    cv.set(25, 45, steel[3])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c17-dj-turntable-bth (4x2 = 64x32, Class A)
# Modern DJ rehearsal console table with twin glowing jog-wheel CDJ decks, 4-ch mixer, headphones
# ---------------------------------------------------------------------------
def gen_dj_booth() -> Image.Image:
    cv = Canvas(64, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    glass = R["glass"]
    white = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    teal = R["teal"]
    pink = R["pink"]
    pave = R["pavement"]

    # Ground contact shadow
    cv.rect(4, 29, 62, 30, pave[0])
    cv.rect(60, 18, 62, 30, pave[0])

    # Straight-sided Modern DJ Console Table (x=2..61, y=3..29)
    cv.box(2, 3, 61, 29, kuro[0], kuro[1])

    # --- 1. Class A Deep 3/4 Console Top Surface (x=3..60, y=4..17) ---
    cv.rect(3, 4, 60, 17, asph[2])
    cv.hline(3, 60, 4, cedar[4])      # visible walnut rear raised rim
    cv.hline(3, 60, 5, wood[2])
    cv.vline(3, 4, 17, cedar[4])
    cv.vline(4, 5, 17, asph[3])
    cv.vline(60, 4, 17, wood[2])
    # Crisp 2px beveled walnut front counter lip (y=18..19) + under-lip club cyan LED glow
    cv.hline(2, 61, 18, cedar[5])
    cv.hline(2, 61, 19, wood[1])
    cv.hline(5, 58, 20, teal[2])
    cv.hline(14, 49, 20, teal[4])

    # --- 2. Front Vertical Slatted Walnut & Matte-Steel Booth Facade (y=21..29) ---
    cv.rect(2, 20, 5, 29, kuro[1])
    cv.vline(3, 20, 28, kuro[3])
    cv.rect(58, 20, 61, 29, kuro[0])
    cv.vline(59, 20, 28, kuro[2])
    for sx in range(6, 58):
        if sx % 3 == 0:
            cv.vline(sx, 21, 28, dwood[0])
        elif sx % 3 == 1:
            cv.vline(sx, 21, 28, cedar[4])
        else:
            cv.vline(sx, 21, 28, wood[3])
    cv.hline(5, 58, 28, kuro[0])

    # --- 3. Twin Pioneer-Style CDJ-3000 Decks (Left x=7..22, Right x=39..54, y=5..16) ---
    for dx, wave_cols in ((7, (teal[5], blu[4], pink[4])), (39, (org[4], yel[5], teal[5]))):
        cv.box(dx, 5, dx + 15, 16, kuro[0], kuro[1])
        # High-res OLED beat-waveform display at top (dx+2..dx+13, y=6..7)
        cv.rect(dx + 2, 6, dx + 13, 7, kuro[0])
        for wx in range(dx + 2, dx + 14):
            cv.set(wx, 6 if (wx % 2 == 0) else 7, wave_cols[(wx - dx) % 3])
        # Glowing Amber CUE & Green PLAY buttons on bottom-left (y=13..15)
        cv.set(dx + 1, 9, red[4])
        cv.set(dx + 1, 13, org[4])
        cv.set(dx + 1, 15, grn[4])

        # Iconic Illuminated Circular Jog Wheel (cx=dx+7.5, cy=11.6)
        cv.ellipse_fill(dx + 7.5, 11.6, 4.2, 3.3, steel[3])
        cv.ellipse_ring(dx + 7.5, 11.6, 3.9, 3.0, glass[6], 0.66)
        cv.ellipse_fill(dx + 7.5, 11.6, 2.5, 1.9, kuro[0])
        cv.set(dx + 7, 11, red[4])
        cv.set(dx + 8, 12, yel[5])

        # Vertical tempo pitch slider on right edge of CDJ
        cv.vline(dx + 14, 9, 15, kuro[0])
        cv.set(dx + 14, 12 if dx == 7 else 11, white[6])

    # --- 4. Center 4-Channel Club DJ Mixer (x=24..37, y=5..16) ---
    cv.box(24, 5, 37, 16, kuro[0], kuro[2])
    for mx in (25, 27, 34, 36):
        cv.set(mx, 6, red[3])
        cv.set(mx, 8, steel[4])
        cv.set(mx, 9, blu[4])
        cv.vline(mx, 11, 14, kuro[0])
        cv.set(mx, 12 if mx in (25, 34) else 13, white[5])
    # Center twin stereo master LED bargraph ladder (x=30..31, y=6..11)
    for ly, lc in ((6, red[4]), (7, yel[4]), (8, yel[4]), (9, grn[4]), (10, grn[4]), (11, grn[3])):
        cv.set(30, ly, lc)
        cv.set(31, ly, lc)
    cv.set(32, 12, blu[5])
    cv.hline(27, 34, 15, kuro[0])
    cv.set(30, 15, white[6])

    # --- 5. Coiled Pro DJ Headphones on Right Tabletop Space (x=55..59, y=10..23) ---
    # Curved DJ headband + twin swivel silver-ring earcups resting cleanly on right desk margin!
    cv.hline(56, 58, 10, kuro[3])
    cv.set(55, 11, kuro[3])
    cv.set(59, 11, kuro[2])
    cv.rect(55, 12, 56, 14, kuro[0])  # left earcup
    cv.set(55, 13, steel[5])
    cv.rect(58, 13, 59, 15, kuro[0])  # right earcup angled in 3/4
    cv.set(58, 14, steel[5])
    # Coiled headphone cord draping over front-right walnut lip into front jack
    cv.set(57, 16, kuro[0])
    cv.set(57, 18, kuro[1])
    cv.set(56, 20, kuro[0])
    cv.set(57, 21, kuro[3])
    cv.set(56, 22, kuro[0])
    cv.set(57, 23, yel[4])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c17-vinyl-crate-rack (3x2 = 48x32, Class A)
# Mid-century walnut vinyl-collector credenza packed with record sleeves & hi-fi turntable
# ---------------------------------------------------------------------------
def gen_vinyl_credenza() -> Image.Image:
    cv = Canvas(48, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    cwhite = R["coolwhite"]
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    teal = R["teal"]
    blu = R["blue"]
    navy = R["navy"]
    pave = R["pavement"]

    # Ground shadow under tapered mid-century legs
    cv.rect(5, 29, 45, 30, pave[0])

    # Mid-Century Tapered Walnut Legs with Brass Ferrules (y=27..30)
    cv.rect(8, 27, 9, 28, dwood[1])
    cv.rect(38, 27, 39, 28, dwood[1])
    cv.rect(5, 27, 6, 29, wood[3])
    cv.rect(5, 30, 6, 30, yel[4])
    cv.rect(41, 27, 42, 29, wood[2])
    cv.rect(41, 30, 42, 30, yel[3])

    # Straight-Sided Mid-Century Walnut Credenza Body (x=3..44, y=8..27)
    cv.box(3, 8, 44, 27, dwood[0], wood[3])

    # --- 1. Class A Rich Walnut Top Surface (y=8..14 — 7px deep rectangular 3/4 top!) ---
    cv.rect(4, 9, 43, 13, fwood[3])
    cv.hline(4, 43, 9, cedar[5])
    cv.hline(6, 24, 11, fwood[4])
    cv.hline(4, 43, 14, cedar[6])
    cv.hline(3, 44, 15, dwood[0])

    # --- 2. Audiophile Direct-Drive Turntable with Clear Acrylic Dust Cover (x=6..25, y=2..13) ---
    # Brushed silver turntable plinth base (x=6..25, y=8..13)
    cv.box(6, 8, 25, 13, kuro[0], steel[4])
    cv.hline(7, 24, 12, steel[5])
    cv.set(8, 12, org[4])             # glowing orange quartz strobe lamp
    cv.set(23, 12, kuro[1])
    # 12" Black Vinyl LP Record on Platter (cx=14.0, cy=9.6)
    cv.ellipse_fill(14.0, 9.6, 5.4, 1.9, steel[5])
    cv.ellipse_fill(14.0, 9.5, 4.8, 1.6, kuro[0])
    cv.hline(10, 12, 9, kuro[3])
    cv.hline(16, 18, 10, kuro[3])
    cv.rect(13, 9, 15, 10, red[4])
    cv.set(14, 9, white[6])
    # Silver S-shaped tonearm on right
    cv.set(22, 8, steel[6])
    cv.vline(22, 9, 10, steel[5])
    cv.set(20, 10, white[6])

    # Translucent Tinted Acrylic Dust Cover angled open/closed cleanly above plinth (x=6..25, y=2..7)
    cv.rect(7, 3, 24, 6, glass[2])    # cool translucent acrylic tint (no wood bars!)
    cv.hline(7, 24, 3, glass[3])
    cv.hline(7, 24, 2, cwhite[4])     # top rear acrylic rim
    cv.hline(6, 25, 6, glass[6])      # crisp bright front acrylic bevel
    cv.vline(6, 3, 7, glass[5])
    cv.vline(25, 3, 7, glass[4])
    cv.set(9, 7, steel[3])            # left chrome hinge
    cv.set(22, 7, steel[3])           # right chrome hinge
    # Crisp diagonal acrylic glare highlights
    cv.line(9, 5, 12, 3, white[6])
    cv.line(11, 5, 13, 3, glass[6])
    cv.line(19, 5, 21, 3, cwhite[5])

    # Brass record weight stabilizer puck beside turntable (x=26..27, y=11..12)
    cv.rect(26, 11, 27, 12, yel[4])
    cv.set(26, 11, yel[5])

    # --- 3. Tabletop Wooden LP Flip-Crate ("Now Playing" Record Jacket, x=29..41, y=3..13) ---
    cv.box(29, 6, 41, 13, wood[0], cedar[4])
    cv.hline(30, 40, 10, cedar[5])
    cv.hline(31, 39, 3, yel[4])
    cv.hline(30, 39, 4, blu[4])
    cv.rect(30, 5, 39, 9, cream[5])
    cv.rect(31, 6, 35, 9, teal[3])
    cv.ellipse_fill(36.5, 7.5, 1.6, 1.6, org[4])
    cv.hline(31, 38, 5, navy[2])

    # --- 4. Front 4-Bay LP Vinyl Record Storage Cubbies (y=16..26) ---
    cv.rect(4, 26, 43, 26, cedar[4])
    cubbies = [(5, 13), (15, 23), (25, 33), (35, 42)]
    for div_x in (14, 24, 34):
        cv.vline(div_x, 16, 26, cedar[4])

    spine_palette = [
        cream[5], red[3], navy[2], yel[4], teal[3], kinari[4],
        org[4], white[5], blu[3], wood[4], red[4], cream[3],
        teal[4], navy[3], yel[3], org[3], white[4],
    ]
    p_idx = 0
    for cx0, cx1 in cubbies:
        cv.rect(cx0, 16, cx1, 25, dwood[0])
        for sx in range(cx0, cx1 + 1):
            col = spine_palette[p_idx % len(spine_palette)]
            p_idx += 1
            top_y = 17 if (p_idx % 4 != 0) else 18
            cv.vline(sx, top_y, 25, col)
            if p_idx % 3 == 0:
                cv.set(sx, top_y + 1, white[6] if col != white[5] else red[3])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c17-pa-speaker-pair (2x3 = 32x48, Class C)
# Tripod-mounted matte-black concert PA loudspeaker beside angled floor wedge monitor
# ---------------------------------------------------------------------------
def gen_pa_speaker_pair() -> Image.Image:
    cv = Canvas(32, 48)
    kuro = R["kuro"]
    asph = R["asphalt"]
    ibus = R["ibushi"]
    steel = R["steel"]
    teal = R["teal"]
    org = R["orange"]
    white = R["white"]
    cream = R["cream"]
    pave = R["pavement"]

    # Ground projected shadows for tripod legs & wedge monitor
    cv.line(2, 45, 17, 45, pave[0])
    cv.line(4, 44, 15, 42, pave[0])
    cv.rect(14, 45, 30, 46, pave[0])

    # --- 1. Folding Black Aluminum PA Tripod Stand (x=2..17, y=24..45) ---
    # Central vertical telescoping pole with crisp metallic cylindrical highlight!
    cv.vline(9, 24, 40, steel[3])
    cv.vline(10, 24, 41, kuro[2])
    cv.vline(11, 24, 40, kuro[0])
    # Clamp collar & bright orange safety locking pin (y=30..31)
    cv.rect(8, 30, 12, 31, kuro[0])
    cv.set(9, 30, kuro[3])
    cv.set(12, 30, org[4])
    cv.set(13, 30, org[5])
    # Lower tripod hub collar (y=35..36)
    cv.rect(8, 35, 12, 36, kuro[3])
    cv.hline(8, 12, 36, kuro[1])

    # Rear depth-offset tripod leg (ending higher at y=41)
    cv.line(11, 36, 13, 41, kuro[1])
    cv.set(13, 41, kuro[0])
    # Left front tripod leg spreading to x=2..3, y=45 with cylindrical sheen
    cv.line(9, 36, 2, 44, steel[3])
    cv.line(9, 37, 3, 45, kuro[1])
    cv.hline(5, 9, 40, kuro[2])
    cv.rect(2, 44, 3, 45, kuro[0])
    # Right front tripod leg spreading beside wedge to x=15, y=43
    cv.line(11, 36, 15, 43, steel[2])
    cv.line(10, 37, 14, 43, kuro[0])
    cv.hline(11, 13, 40, kuro[2])

    # Black XLR speaker cable snaking down mast to floor wedge
    cv.set(8, 26, kuro[0])
    cv.set(8, 29, kuro[0])
    cv.line(11, 41, 14, 43, kuro[1])

    # --- 2. 15" Active Concert PA Loudspeaker Cabinet on Top (x=3..17, y=2..24) ---
    cv.box(3, 2, 17, 24, kuro[0], kuro[1])
    # Molded 3/4 Top Face (y=2..6 — 5px top face!)
    cv.rect(4, 3, 16, 5, kuro[3])
    cv.hline(5, 15, 3, kuro[4])
    cv.hline(8, 12, 4, kuro[0])       # top recessed grip handle
    cv.hline(4, 16, 6, kuro[4])       # crisp front bevel
    cv.vline(4, 7, 23, kuro[3])
    cv.vline(16, 7, 23, kuro[0])

    # Perforated Dark Steel Front Mesh Grille (x=5..15, y=7..23)
    for gy in range(7, 24):
        for gx in range(5, 16):
            c = ibus[1] if ((gx + gy) % 2 == 0) else kuro[1]
            if 8 <= gy <= 10 and 7 <= gx <= 13:
                c = asph[2] if ((gx + gy) % 2 == 0) else kuro[0]
            d = math.hypot(gx - 10.0, gy - 17.5)
            if 1.5 <= d <= 4.1:
                c = asph[2] if ((gx + gy) % 2 == 0) else kuro[2]
            elif d < 1.3:
                c = kuro[0]
            cv.set(gx, gy, c)

    cv.hline(9, 11, 12, white[5])
    cv.set(14, 22, teal[5])

    # --- 3. Sculpted 45°-Sloped Stage Floor Wedge Vocal Monitor (x=14..30, y=32..44) ---
    # Rear elevated top ridge (y=32..33, narrower/recessed at back y=32, widening forward!)
    cv.hline(16, 28, 32, kuro[0])
    cv.hline(16, 28, 33, kuro[4])     # bright top rear ridge catching overhead studio light!
    # Sloped side cheek end-walls stepping forward-downward (x=14..16 left, x=28..30 right)
    cv.rect(15, 34, 16, 36, kuro[3])
    cv.rect(14, 37, 15, 44, kuro[3])
    cv.vline(14, 37, 44, kuro[1])

    cv.rect(28, 34, 29, 36, kuro[2])
    cv.rect(28, 37, 30, 44, kuro[1])
    cv.vline(30, 37, 44, kuro[0])
    cv.vline(29, 39, 41, kuro[0])     # side carry handle pocket

    # Upward-Tilted 45° Perforated Steel Monitor Grille (x=16..27, y=34..41)
    for wy in range(34, 42):
        for wx in range(16, 28):
            # Lighter at upper-back, slightly deeper toward front lip to sell 45-degree tilt!
            c = ibus[2] if (wy <= 36 and (wx + wy) % 2 == 0) else (asph[2] if ((wx + wy) % 2 == 0) else kuro[1])
            nx = (wx - 21.5) / 4.2
            ny = (wy - 37.8) / 2.6
            d2 = nx * nx + ny * ny
            if 0.22 <= d2 <= 1.0:
                c = asph[3] if ((wx + wy) % 2 == 0) else kuro[2]
            elif d2 < 0.22:
                c = kuro[0]
            cv.set(wx, wy, c)

    # Monitor logo badge + active LED + low front floor baffle lip (y=42..44)
    cv.hline(21, 22, 41, cream[5])
    cv.set(26, 41, teal[4])
    cv.hline(15, 28, 42, kuro[4])     # crisp lower front lip bevel
    cv.hline(15, 29, 43, kuro[2])
    cv.hline(14, 30, 44, kuro[0])
    cv.set(14, 43, steel[5])          # silver XLR link plug

    return cv.im


GENERATORS = {
    "mo2k-c17-mixing-console": (4, 2, "A", gen_mixing_console),
    "mo2k-c17-vocal-booth-gl": (3, 3, "A", gen_vocal_booth),
    "mo2k-c17-drum-kit-rock": (4, 3, "C", gen_drum_kit),
    "mo2k-c17-guitar-amp-stack": (2, 3, "A", gen_guitar_amp_stack),
    "mo2k-c17-synth-stand-2t": (3, 2, "C", gen_synth_stand),
    "mo2k-c17-guitar-rack-5": (3, 2, "C", gen_guitar_rack),
    "mo2k-c17-outboard-rack-eq": (2, 3, "A", gen_outboard_rack),
    "mo2k-c17-dj-turntable-bth": (4, 2, "A", gen_dj_booth),
    "mo2k-c17-vinyl-crate-rack": (3, 2, "A", gen_vinyl_credenza),
    "mo2k-c17-pa-speaker-pair": (2, 3, "C", gen_pa_speaker_pair),
}


def assert_strict_qa(name: str, im: Image.Image, expected_w: int, expected_h: int) -> None:
    assert im.size == (expected_w, expected_h), f"{name}: expected {(expected_w, expected_h)}, got {im.size}"
    px = im.load()
    opaque = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
    assert opaque > 0, f"{name}: empty sprite"


def build_preview_4x(items: list[dict], written: list[Path]) -> None:
    """Render crisp 4x nearest-neighbor labeled QA sheet to preview_4x.png."""
    cols = 5
    rows = (len(written) + cols - 1) // cols
    cell_w, cell_h = 280, 236
    header_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "Modern Objects 2000 - c17_b06 (Recording Studio, Mixing Console & Band Rehearsal 10) [4x QA]",
        fill=(235, 240, 250, 255),
    )

    meta_by_id = {it["id"]: it for it in items}
    for idx, p in enumerate(written):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(72, 82, 104, 255),
        )
        sx0, sy0 = x0 + 12, y0 + 36
        sx1, sy1 = x0 + cell_w - 12, y0 + cell_h - 12
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(50, 56, 70, 255), outline=(64, 72, 90, 255))

        im = Image.open(p).convert("RGBA")
        it = meta_by_id.get(p.stem, {})
        fc = it.get("formClass", "?")
        label1 = f"{idx + 1}. {p.stem}"
        label2 = f"{im.width}x{im.height} ({im.width // 16}x{im.height // 16}t) | Class {fc}"
        draw.text((x0 + 12, y0 + 10), label1, fill=(238, 242, 252, 255))
        draw.text((x0 + 12, y0 + 22), label2, fill=(168, 182, 208, 255))

        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2
        draw.rectangle(
            [px - 1, py - 1, px + up.width, py + up.height],
            outline=(92, 104, 130, 255),
        )
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)
    print(f"Wrote 4x preview sheet -> {PREVIEW_PATH}")


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = catalog["batches"]["c17_b06"]["items"]
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for item in batch_items:
        item_id = item["id"]
        assert item_id in GENERATORS, f"Missing generator for {item_id}"
        tw, th, fc, fn = GENERATORS[item_id]
        assert (tw, th, fc) == (item["w"], item["h"], item["formClass"]), (
            f"Catalog mismatch for {item_id}: {(tw, th, fc)} vs {(item['w'], item['h'], item['formClass'])}"
        )
        im = fn()
        assert_strict_qa(item_id, im, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        written.append(out_path)
        print(f"Generated {out_path.name:34s} ({im.width}x{im.height}, Class {fc})")

    build_preview_4x(batch_items, written)


if __name__ == "__main__":
    main()
