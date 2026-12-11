#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b06.

24시 사이버 편의점·캡슐 마트·로봇 카페 (10 items)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, no #000000).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in raw.items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


class PixCanvas:
    """Bounds-safe 1x pixel canvas enforcing locked palette and binary alpha."""

    def __init__(self, w: int, h: int, allowed: set[RGBA]) -> None:
        self.w = w
        self.h = h
        self.allowed = allowed
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] != 0:
                assert c in self.allowed, f"Color {c} not in locked palette"
            self.px[x, y] = c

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def box_bevel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: RGBA,
        tl: RGBA,
        br: RGBA,
        outline: RGBA | None = None,
    ) -> None:
        if outline is not None:
            self.frame(x0, y0, x1, y1, outline)
            ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        else:
            ix0, iy0, ix1, iy1 = x0, y0, x1, y1
        if ix0 > ix1 or iy0 > iy1:
            return
        self.rect(ix0, iy0, ix1, iy1, fill)
        self.hline(ix0, ix1, iy0, tl)
        self.vline(ix0, iy0, iy1, tl)
        self.hline(ix0, ix1, iy1, br)
        self.vline(ix1, iy0, iy1, br)

    def ellipse_fill(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)


def draw_shelf(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """1. cp-w01-cv-shelf.png — 48x32 (3x2, Class A) double-sided synth-snack gondola."""
    c = PixCanvas(48, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    te, pk, og, yl, bl, fo, gl = (
        R["teal"],
        R["pink"],
        R["orange"],
        R["yellow"],
        R["blue"],
        R["foliage"],
        R["glass"],
    )

    # Bottom-right opaque ground shadow
    c.rect(3, 30, 46, 31, ku[0])
    c.rect(45, 9, 46, 30, ku[0])

    # Outer gondola body (x=1..44, y=1..30)
    c.rect(1, 1, 44, 30, ku[1])

    # 3/4 Top Face (y=1..8, 8px deep double-sided gondola canopy)
    c.frame(1, 1, 44, 8, ku[1])
    # Rear aisle half of top deck (y=2..4)
    c.rect(2, 2, 43, 4, cw[3])
    c.hline(2, 43, 2, cw[5])
    # Central raised double-sided aisle sign spine (y=4..5)
    c.hline(3, 42, 4, ku[2])
    c.hline(4, 15, 4, te[4])
    c.hline(17, 28, 4, pk[4])
    c.hline(30, 41, 4, og[4])
    c.hline(3, 42, 5, ku[1])
    # Front half of top deck (y=6..7) + top-mounted promo bins peeking
    c.rect(2, 6, 43, 7, cw[4])
    for bx, col_a, col_b in ((5, pk[4], pk[5]), (12, te[4], te[5]), (20, yl[4], yl[5]), (28, bl[4], bl[5]), (36, og[4], og[5])):
        c.rect(bx, 5, bx + 4, 7, col_a)
        c.hline(bx, bx + 3, 5, col_b)
    # 1px crisp front edge lip (y=8) + 1px eave shadow (y=9)
    c.hline(2, 43, 8, wh[6])
    c.hline(2, 43, 9, ku[0])

    # Front vertical gondola bays (3 bays: x=3..14, 17..28, 31..42; y=10..28)
    # Side & divider uprights
    for ux in (1, 2, 15, 16, 29, 30, 43, 44):
        c.vline(ux, 10, 29, st[2] if ux % 2 else ku[1])
    c.vline(2, 10, 28, cw[3])
    c.vline(16, 10, 28, st[4])
    c.vline(30, 10, 28, st[4])
    c.vline(43, 10, 28, st[3])

    # 3 shelf tiers: (y=10..14, rail y=15), (y=16..20, rail y=21), (y=22..26, rail y=27)
    bays = [(3, 14), (17, 28), (31, 42)]
    pack_palettes = [
        [(pk[3], pk[5], wh[5]), (te[3], te[5], yl[5]), (og[3], og[5], wh[6])],
        [(bl[3], bl[5], gl[6]), (fo[4], fo[6], yl[5]), (pk[2], pk[4], te[5])],
        [(yl[3], yl[5], og[3]), (te[2], te[4], wh[6]), (R["red"][3], R["red"][5], yl[5])],
    ]

    for tier_idx, (sy0, sy1, ry) in enumerate(((10, 14, 15), (16, 20, 21), (22, 26, 27))):
        for bay_idx, (bx0, bx1) in enumerate(bays):
            # Dark recessed shelf back
            c.rect(bx0, sy0, bx1, sy1, ku[0])
            c.hline(bx0, bx1, sy0, ku[2])
            # Stocked synth-snacks / drink cans / cup-noodles (3 groups of 3-4px per bay)
            p_set = pack_palettes[(tier_idx + bay_idx) % 3]
            px_cur = bx0
            for g_idx in range(3):
                dark_c, bright_c, label_c = p_set[g_idx]
                pw = 3 if g_idx < 2 else 4
                top_y = sy0 + 1 if (g_idx + tier_idx) % 2 == 0 else sy0
                c.rect(px_cur, top_y, px_cur + pw - 1, sy1, dark_c)
                c.vline(px_cur, top_y, sy1, bright_c)
                c.hline(px_cur, px_cur + pw - 2, top_y, bright_c)
                # Label stripe / specular dot
                c.set(px_cur + 1, top_y + 2, label_c)
                if pw == 4:
                    c.set(px_cur + 2, top_y + 2, label_c)
                px_cur += pw + (1 if g_idx < 2 else 0)
                if px_cur > bx1:
                    break

            # Illuminated shelf lip & electronic price tag rail
            c.hline(bx0, bx1, ry, cw[4])
            c.hline(bx0 + 1, bx0 + 3, ry, te[5])
            c.hline(bx0 + 6, bx0 + 8, ry, yl[4])
            c.set(bx1 - 1, ry, pk[4])

    # Lower kickplate plinth (y=28..30)
    c.hline(2, 43, 28, ku[2])
    c.hline(2, 43, 29, te[3])
    c.hline(1, 44, 30, ku[0])
    return c.im


def draw_fridge(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """2. cp-w01-cv-fridge.png — 48x48 (3x3, Class A) neon glass-door beverage showcase."""
    c = PixCanvas(48, 48, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    gl, te, pk, og, yl, fo, bl = (
        R["glass"],
        R["teal"],
        R["pink"],
        R["orange"],
        R["yellow"],
        R["foliage"],
        R["blue"],
    )

    # Ground shadow
    c.rect(3, 46, 46, 47, ku[0])
    c.rect(45, 9, 46, 46, ku[0])

    # Main cabinet silhouette (x=1..44, y=1..46)
    c.rect(1, 1, 44, 46, ku[1])

    # 3/4 Top Face (y=1..8, 8px deep insulated steel roof + condenser unit)
    c.frame(1, 1, 44, 8, ku[1])
    c.rect(2, 2, 43, 7, st[3])
    c.hline(2, 43, 2, st[5])
    c.vline(2, 2, 7, st[5])
    c.vline(43, 2, 7, st[2])
    # Rooftop condenser louver grille (x=5..24, y=3..6)
    c.rect(5, 3, 24, 6, ku[2])
    for gx in range(6, 24, 3):
        c.vline(gx, 3, 6, st[4])
        c.vline(gx + 1, 4, 6, ku[0])
    # Power junction module (x=29..40, y=3..6)
    c.box_bevel(29, 3, 40, 6, st[2], st[4], ku[1])
    c.set(31, 4, te[5])
    c.set(33, 4, og[4])
    # 1px crisp front roof edge (y=8) + 1px eave shadow (y=9)
    c.hline(2, 43, 8, st[6])
    c.hline(2, 43, 9, ku[0])

    # Backlit Neon Header Fascia (y=10..14)
    c.rect(2, 10, 43, 13, gl[1])
    c.frame(2, 10, 43, 13, st[3])
    # Glowing cyan & magenta signboard strip inside header
    c.rect(4, 11, 41, 12, te[3])
    c.hline(5, 25, 11, te[5])
    c.hline(7, 11, 11, wh[6])
    c.hline(14, 19, 11, wh[6])
    c.rect(30, 11, 40, 12, pk[3])
    c.hline(31, 39, 11, pk[5])
    c.hline(2, 43, 14, ku[0])

    # 3 Illuminated Glass Doors (y=15..40)
    doors = [(3, 14), (17, 28), (31, 42)]
    c.rect(2, 15, 43, 40, st[4])  # brushed aluminum door mullion frame
    c.vline(2, 15, 40, st[5])
    c.vline(43, 15, 40, st[2])

    drink_rows = [
        [(te[3], te[5]), (te[4], wh[6]), (bl[3], bl[5]), (bl[4], gl[6])],
        [(pk[3], pk[5]), (og[3], og[5]), (yl[3], yl[5]), (pk[4], wh[6])],
        [(fo[3], fo[6]), (fo[4], yl[5]), (te[3], te[5]), (R["green"][3], R["green"][5])],
        [(bl[2], bl[4]), (pk[3], pk[5]), (te[3], te[5]), (og[3], yl[5])],
    ]

    for d_idx, (dx0, dx1) in enumerate(doors):
        # Door gasket & inner backlit cold cavity
        c.frame(dx0, 15, dx1, 40, ku[2])
        c.rect(dx0 + 1, 16, dx1 - 1, 39, gl[2])
        # Top inner LED tube glow
        c.hline(dx0 + 1, dx1 - 1, 16, gl[6])
        c.hline(dx0 + 1, dx1 - 1, 17, gl[4])

        # 4 internal wire shelves stocked with glowing cans/bottles
        for s_idx, sy in enumerate((21, 27, 33, 39)):
            row_cols = drink_rows[(s_idx + d_idx) % 4]
            for c_i, cx in enumerate(range(dx0 + 1, dx1 - 1, 2)):
                if cx + 1 > dx1 - 1:
                    break
                dc, bc = row_cols[c_i % len(row_cols)]
                top_can = sy - 3 if (c_i + s_idx) % 3 != 0 else sy - 4
                c.rect(cx, top_can, cx + 1, sy - 1, dc)
                c.vline(cx, top_can, sy - 1, bc)
                c.set(cx, top_can, wh[5])
            # Wire shelf front edge
            c.hline(dx0 + 1, dx1 - 1, sy, cw[4])

        # Diagonal glass reflection streak
        for k in range(5):
            rx = dx0 + 2 + k
            ry = 18 + k * 2
            c.set(rx, ry, gl[6])
            c.set(rx, ry + 1, gl[5])

        # Vertical chrome door handle on right side of door1, left of door2/3
        hx = dx1 - 1 if d_idx == 0 else dx0 + 1
        c.vline(hx, 24, 31, wh[6])
        c.set(hx, 23, ku[1])
        c.set(hx, 32, ku[1])

    # Lower compressor vent grille (y=41..45)
    c.hline(2, 43, 41, ku[0])
    c.rect(2, 42, 43, 45, ku[2])
    for vy in (43, 44):
        c.hline(4, 32, vy, ku[0] if vy == 43 else st[2])
    # Digital temperature badge (x=35..41, y=42..44)
    c.rect(35, 42, 41, 44, ku[0])
    c.hline(36, 38, 43, te[5])
    c.set(40, 43, pk[4])
    c.hline(1, 44, 46, ku[0])
    return c.im


def draw_cash(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """3. cp-w01-cv-cash.png — 48x32 (3x2, Class A) self-checkout counter with dual touchscreens & bag dock."""
    c = PixCanvas(48, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    gl, te, pk, bl, gn, og = R["glass"], R["teal"], R["pink"], R["blue"], R["green"], R["orange"]

    # Ground shadow
    c.rect(3, 30, 46, 31, ku[0])
    c.rect(45, 11, 46, 30, ku[0])

    # Main counter block (x=1..33, y=7..30) + recessed right bag dock (x=33..44, y=9..30)
    c.rect(1, 7, 33, 30, ku[1])
    c.rect(33, 9, 44, 30, ku[1])

    # 3/4 Counter Top Face (x=2..32, y=8..14 -> 7px deep sleek white top!)
    c.rect(2, 8, 32, 14, cw[4])
    c.hline(2, 32, 8, cw[5])
    c.vline(2, 8, 14, cw[5])

    # Recessed laser barcode scanner bed on counter top (x=7..16, y=10..13)
    c.frame(7, 10, 16, 13, st[3])
    c.rect(8, 11, 15, 12, gl[2])
    c.hline(9, 14, 11, pk[4])
    c.set(11, 11, pk[5])
    c.set(12, 12, pk[5])

    # Contactless NFC / credit pad on counter top (x=20..28, y=10..13)
    c.frame(20, 10, 28, 13, ku[2])
    c.rect(21, 11, 27, 12, ku[1])
    c.hline(22, 26, 11, te[5])
    c.set(24, 12, wh[6])

    # Dual Slim POS Touchscreens mounted along rear edge of counter (Class B thin upper monitors, 2px top bezel!)
    for mx0 in (4, 19):
        mx1 = mx0 + 10
        # Slim 2px top bezel (y=1..2) + screen face (y=3..7) + chrome neck (y=8)
        c.frame(mx0, 1, mx1, 7, ku[1])
        c.hline(mx0 + 1, mx1 - 1, 1, st[5])
        c.hline(mx0 + 1, mx1 - 1, 2, ku[2])
        c.rect(mx0 + 1, 3, mx1 - 1, 6, bl[2])
        c.hline(mx0 + 2, mx1 - 2, 3, te[5])
        c.hline(mx0 + 2, mx0 + 5, 4, wh[6])
        c.hline(mx0 + 2, mx0 + 7, 5, gl[5])
        c.set(mx1 - 2, 5, pk[4])
        # Monitor stand neck resting on rear of counter top
        c.rect(mx0 + 4, 7, mx0 + 6, 9, st[3])
        c.hline(mx0 + 3, mx0 + 7, 9, ku[2])

    # Right-side Recessed Bagging Dock (x=33..43, y=9..15, 7px 3/4 well)
    c.rect(34, 10, 43, 15, st[2])
    c.hline(34, 43, 10, st[4])
    # Hanging white/cyan synth-plastic carry bags inside dock
    c.rect(35, 11, 38, 15, cw[5])
    c.hline(35, 38, 12, te[4])
    c.rect(40, 11, 42, 15, cw[4])
    c.hline(40, 42, 12, te[3])
    c.hline(34, 43, 16, st[5])

    # 1px crisp front counter edge (y=15) + neon cyan LED under-strip (y=16) + eave shadow (y=17)
    c.hline(2, 33, 15, wh[6])
    c.hline(2, 33, 16, te[5])
    c.hline(34, 43, 17, te[4])
    c.hline(2, 33, 17, cw[0])

    # Front Vertical Cabinet Face (y=18..29)
    c.rect(2, 18, 32, 28, cw[3])
    c.vline(2, 18, 28, cw[4])
    c.vline(17, 18, 28, cw[1])
    c.vline(32, 18, 28, cw[1])
    # Receipt printer slot & glowing payment badge on front panel
    c.rect(6, 20, 13, 22, ku[1])
    c.hline(7, 12, 21, wh[6])  # paper receipt tip
    c.rect(21, 20, 29, 24, gl[1])
    c.frame(21, 20, 29, 24, cw[1])
    c.hline(23, 27, 22, gn[5])  # OPEN LED

    # Bagging dock front face (x=33..43, y=18..28)
    c.rect(33, 18, 43, 28, st[3])
    c.vline(33, 18, 28, ku[2])
    c.vline(43, 18, 28, st[1])
    c.rect(35, 20, 41, 25, st[2])
    c.hline(36, 40, 22, og[4])

    # Dark steel kickplate (y=29..30)
    c.hline(2, 43, 29, ku[2])
    c.hline(1, 44, 30, ku[0])
    return c.im


def draw_coffee(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """4. cp-w01-cv-coffee.png — 48x32 (3x2, Class A) robotic arm automated espresso bar."""
    c = PixCanvas(48, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    te, og, yl, wd, gl, pk = R["teal"], R["orange"], R["yellow"], R["wood"], R["glass"], R["pink"]

    # Ground shadow
    c.rect(3, 30, 46, 31, ku[0])
    c.rect(45, 10, 46, 30, ku[0])

    # Counter base silhouette (x=1..44, y=8..30) + left espresso tower (x=2..19, y=2..15)
    c.rect(1, 8, 44, 30, ku[1])
    c.rect(2, 2, 19, 16, ku[1])

    # Right & center 3/4 Counter Top Face (x=19..43, y=8..14 -> 7px deep dark slate/chrome top!)
    c.rect(19, 8, 43, 14, ku[3])
    c.hline(19, 43, 8, ku[5])
    # Stainless drip grate on counter deck (x=20..33, y=10..13)
    c.rect(20, 10, 33, 13, st[2])
    for gx in range(21, 33, 2):
        c.vline(gx, 10, 13, ku[1])

    # Left Espresso Brewing Tower (Class A: 6px top face y=2..7 + front brew bay y=9..15)
    c.rect(3, 3, 18, 7, st[4])
    c.hline(3, 18, 3, st[6])
    c.vline(3, 3, 7, st[5])
    # Transparent coffee bean hopper cylinder on top (x=7..14, y=0..5)
    c.frame(7, 1, 14, 5, ku[1])
    c.rect(8, 2, 13, 4, wd[3])
    c.hline(8, 12, 2, wd[5])
    c.hline(8, 13, 1, st[5])  # hopper lid highlight
    # Tower 1px front lip (y=8) + brew alcove (y=9..15)
    c.hline(3, 18, 8, wh[5])
    c.rect(3, 9, 18, 15, ku[0])
    c.vline(3, 9, 15, st[3])
    c.vline(18, 9, 15, st[2])
    # Pressure gauges & dual espresso grouphead + glowing cup
    c.set(5, 10, og[5])
    c.set(7, 10, te[5])
    c.rect(9, 10, 13, 11, st[5])
    c.set(10, 12, og[4])
    c.set(12, 12, og[4])
    c.rect(10, 13, 12, 15, wh[6])  # espresso cup under spout

    # Articulated Chrome Robotic Brewing Arm (mounted at turret x=23..27, y=9..12, reaching up & right)
    # Circular turret base on deck
    c.rect(22, 10, 26, 12, st[3])
    c.hline(23, 25, 9, st[5])
    c.set(24, 10, te[5])  # servo ring LED
    # Upper arm rising up-left to shoulder/elbow joint (x=24..25 -> y=3..9)
    c.rect(23, 4, 25, 8, st[4])
    c.vline(23, 4, 8, st[6])
    # Elbow servo joint (x=23..26, y=2..4)
    c.rect(23, 2, 26, 4, ku[2])
    c.set(24, 3, te[5])
    # Forearm extending right to gripper (x=27..33, y=3..5)
    c.rect(27, 3, 32, 4, st[5])
    c.hline(27, 32, 3, wh[6])
    # Servo wrist & claw holding a fresh hot cup over drip zone (x=31..34, y=5..12)
    c.set(32, 5, pk[4])
    c.vline(32, 6, 8, st[4])
    c.rect(30, 9, 33, 12, cw[5])
    c.hline(30, 33, 10, og[4])  # cup sleeve
    c.set(31, 7, wh[5])  # steam wisp

    # Twin Takeaway Cup Stacks on right side of deck (x=36..42, y=3..13)
    for sx, sleeve_c in ((36, og[4]), (40, te[4])):
        # Ellipse-like cup top rim (3px wide) + stacked rims
        c.rect(sx, 4, sx + 2, 13, cw[4])
        c.vline(sx, 4, 13, cw[5])
        c.hline(sx, sx + 2, 4, wh[6])
        c.set(sx + 1, 5, ku[2])  # hollow top cup opening
        for ry in (7, 9, 11):
            c.hline(sx, sx + 2, ry, sleeve_c)

    # Front counter lip (y=15) + warm amber neon strip (y=16) + eave shadow (y=17)
    c.hline(2, 43, 15, st[6])
    c.hline(2, 43, 16, og[4])
    c.hline(8, 22, 16, yl[5])
    c.hline(2, 43, 17, ku[0])

    # Front Vertical Bar Cabinet Face (y=18..29)
    c.rect(2, 18, 43, 28, ku[2])
    c.vline(2, 18, 28, ku[4])
    c.vline(19, 18, 28, ku[1])
    c.vline(33, 18, 28, ku[1])
    c.vline(43, 18, 28, ku[1])
    # Illuminated touch order screen on front panel (x=5..15, y=20..25)
    c.frame(5, 20, 15, 25, st[3])
    c.rect(6, 21, 14, 24, gl[2])
    c.hline(7, 11, 22, te[5])
    c.hline(7, 13, 23, og[4])
    # Brushed steel service access & cup-drop chute (x=22..30, y=20..26)
    c.box_bevel(22, 20, 30, 26, st[2], st[4], ku[1])
    c.hline(24, 28, 22, ku[0])
    # Cyber cafe neon emblem on right panel (x=36..41, y=21..24)
    c.rect(36, 21, 41, 24, ku[1])
    c.hline(37, 40, 22, og[5])
    c.hline(37, 39, 23, te[4])

    # Kickplate (y=29..30)
    c.hline(2, 43, 29, st[2])
    c.hline(1, 44, 30, ku[0])
    return c.im


def draw_micro(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """5. cp-w01-cv-micro.png — 32x32 (2x2, Class A) stacked cyber microwave warmers & hot-water station."""
    c = PixCanvas(32, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    og, yl, te, gl, rd, pk = R["orange"], R["yellow"], R["teal"], R["glass"], R["red"], R["pink"]

    # Ground shadow
    c.rect(3, 30, 30, 31, ku[0])
    c.rect(29, 8, 30, 30, ku[0])

    # Main station housing: left stacked microwaves (x=1..19, y=1..30), right hot-water tower + counter (x=19..28, y=3..30)
    c.rect(1, 1, 19, 30, ku[1])
    c.rect(19, 3, 28, 30, ku[1])

    # Upper Microwave 3/4 Top Face (x=2..18, y=2..6 -> 5px deep brushed steel top!)
    c.rect(2, 2, 18, 6, st[4])
    c.hline(2, 18, 2, st[6])
    c.vline(2, 2, 6, st[5])
    # Top exhaust vents
    for vx in (5, 8, 11, 14):
        c.hline(vx, vx + 1, 4, st[2])
    # 1px crisp front edge (y=7)
    c.hline(2, 18, 7, wh[5])

    # Two Stacked Cyber Microwaves: Tier 1 (y=8..14), Tier 2 (y=15..21)
    for idx, my0 in enumerate((8, 15)):
        my1 = my0 + 6
        c.rect(2, my0, 18, my1, cw[3] if idx == 0 else st[3])
        c.hline(2, 18, my1, ku[1])
        # Viewing window (x=3..13, y=my0+1..my1-1)
        c.frame(3, my0 + 1, 13, my1 - 1, ku[1])
        if idx == 0:
            # Active heating: warm glowing amber chamber with bento box inside
            c.rect(4, my0 + 2, 12, my1 - 2, og[3])
            c.hline(5, 11, my0 + 2, yl[5])
            c.rect(6, my0 + 3, 10, my1 - 2, og[5])
            c.set(7, my0 + 3, wh[6])
        else:
            # Standby cyan-lit chamber
            c.rect(4, my0 + 2, 12, my1 - 2, gl[2])
            c.hline(5, 10, my0 + 2, gl[5])
            c.rect(6, my0 + 3, 10, my1 - 2, te[3])
        # Door handle bar
        c.vline(13, my0 + 1, my1 - 1, wh[6])
        # Digital timer & touch keypad (x=15..17)
        c.rect(15, my0 + 1, 17, my1 - 1, ku[1])
        c.hline(15, 17, my0 + 1, te[5] if idx == 0 else pk[4])
        c.set(15, my0 + 3, cw[4])
        c.set(17, my0 + 3, og[4])

    # Right Hot-Water / Broth Dispenser (x=20..27, y=3..21)
    # 5px 3/4 Top Lid (y=3..7) + steam cap + 1px front lip (y=8)
    c.rect(20, 4, 27, 7, cw[4])
    c.hline(20, 27, 4, cw[5])
    c.rect(22, 4, 25, 5, st[3])  # circular lid latch
    c.hline(20, 27, 8, wh[6])
    # Dispenser front body (y=9..17)
    c.rect(20, 9, 27, 17, cw[3])
    c.vline(27, 9, 17, cw[1])
    # Vertical glowing water-level gauge + dual hot/warm taps
    c.vline(21, 10, 15, ku[1])
    c.vline(21, 11, 15, te[5])
    c.set(23, 10, rd[4])  # 98C red indicator
    c.set(25, 10, te[4])
    # Spout alcove & drip tray (y=14..21)
    c.rect(22, 14, 26, 19, ku[1])
    c.set(23, 14, rd[4])
    c.set(25, 14, gl[5])
    c.rect(23, 16, 25, 18, wh[5])  # cup noodle being filled
    c.hline(23, 25, 17, rd[4])
    c.hline(20, 27, 20, st[5])  # drip shelf top
    c.hline(20, 27, 21, ku[2])

    # Shared Steel Counter Cabinet Base (x=2..27, y=22..29)
    c.hline(2, 27, 22, st[6])  # counter lip
    c.hline(2, 27, 23, te[4])  # neon cyan trim strip
    c.rect(2, 24, 27, 28, st[2])
    c.box_bevel(3, 24, 14, 28, st[3], st[4], ku[2])
    c.box_bevel(16, 24, 26, 28, st[3], st[4], ku[2])
    c.hline(7, 10, 26, ku[1])
    c.hline(20, 23, 26, ku[1])
    c.hline(2, 27, 29, ku[2])
    c.hline(1, 28, 30, ku[0])
    return c.im


def draw_mag(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """6. cp-w01-cv-mag.png — 48x32 (3x2, Class A) slanted e-magazine & holo-manga display rack."""
    c = PixCanvas(48, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    te, pk, og, yl, bl, gn, gl = (
        R["teal"],
        R["pink"],
        R["orange"],
        R["yellow"],
        R["blue"],
        R["green"],
        R["glass"],
    )

    # Ground shadow
    c.rect(3, 30, 46, 31, ku[0])
    c.rect(45, 9, 46, 30, ku[0])

    # Outer rack frame (x=1..44, y=2..30)
    c.rect(1, 2, 44, 30, ku[1])

    # 3/4 Top Canopy Hood (y=2..7 -> 6px deep flat top plane + glowing marquee lip at y=8)
    c.rect(2, 3, 43, 7, ku[3])
    c.hline(2, 43, 3, st[5])
    c.vline(2, 3, 7, st[4])
    # Top light diffuser panel inset on roof
    c.rect(6, 4, 39, 6, ku[2])
    c.hline(8, 20, 5, te[4])
    c.hline(24, 37, 5, pk[4])
    # 1px crisp front marquee edge (y=8) + under-hood glow shadow (y=9)
    c.hline(2, 43, 8, te[5])
    c.hline(16, 29, 8, pk[5])
    c.hline(2, 43, 9, ku[0])

    # Side metallic cheek frames stepping slightly forward with slanted tiers
    c.vline(2, 10, 28, st[4])
    c.vline(43, 10, 28, st[3])

    # 3 Stepped Slanted Magazine & Holo-Manga Tiers:
    # Tier 1: y=10..14 (rail y=14), Tier 2: y=15..19 (rail y=19), Tier 3: y=20..24 (rail y=24)
    covers = [
        (pk[3], pk[5], wh[6]),
        (te[3], te[5], yl[5]),
        (bl[3], bl[5], wh[6]),
        (og[3], og[5], yl[5]),
        (gn[3], gn[5], wh[6]),
        (yl[3], yl[5], pk[4]),
        (gl[3], gl[6], pk[5]),
    ]
    for t_idx, ty0 in enumerate((10, 15, 20)):
        ty1 = ty0 + 3
        ry = ty0 + 4
        c.rect(3, ty0, 42, ty1, ku[0])
        # 8 distinct glossy covers across 40px (each 4px wide + 1px gap)
        for m_idx, mx in enumerate(range(4, 42, 5)):
            if mx + 3 > 42:
                break
            dc, bc, acc = covers[(m_idx + t_idx * 2) % len(covers)]
            c.rect(mx, ty0, mx + 3, ty1, dc)
            # Top-left cover highlight & header masthead pixels
            c.hline(mx, mx + 3, ty0, bc)
            c.vline(mx, ty0, ty1, bc)
            c.set(mx + 1, ty0 + 1, acc)
            c.set(mx + 2, ty0 + 2, acc)
        # Clear acrylic + neon LED lip rail holding magazines
        c.hline(3, 42, ry, gl[5] if t_idx != 1 else cw[5])
        c.set(22, ry, ku[2])  # center divider clip
        c.set(23, ry, ku[2])

    # Forward-jutting lower flat stock ledge & base cabinet (y=25..29)
    c.hline(2, 43, 25, st[6])  # 1px bright ledge lip
    c.rect(2, 26, 43, 28, ku[2])
    # Stacked reserve magazine bundles in open lower cubbies
    for bx in (5, 16, 27, 36):
        c.rect(bx, 26, bx + 6, 28, ku[0])
        c.hline(bx + 1, bx + 5, 27, cw[4])
        c.hline(bx + 1, bx + 5, 28, te[4] if bx % 2 else pk[4])
    c.hline(2, 43, 29, ku[3])
    c.hline(1, 44, 30, ku[0])
    return c.im


def draw_ice(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """7. cp-w01-cv-ice.png — 48x32 (3x2, Class A) sliding-glass chest freezer with neon frozen treats."""
    c = PixCanvas(48, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    gl, te, pk, og, yl, gn, bl = (
        R["glass"],
        R["teal"],
        R["pink"],
        R["orange"],
        R["yellow"],
        R["green"],
        R["blue"],
    )

    # Ground shadow
    c.rect(3, 30, 46, 31, ku[0])
    c.rect(45, 10, 46, 30, ku[0])

    # Chest freezer body (x=1..44, y=4..30)
    c.rect(1, 4, 44, 30, ku[1])

    # Prominent 3/4 Top Face (y=4..16 -> 13px deep chest freezer rim + twin sliding glass lids!)
    c.rect(2, 5, 43, 15, cw[4])
    c.hline(2, 43, 5, cw[5])
    c.vline(2, 5, 15, cw[5])
    c.vline(43, 5, 15, cw[2])
    # Dark rubber corner bumpers on the 4 corners of the top rim
    for cx0, cy0 in ((2, 5), (42, 5), (2, 14), (42, 14)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, ku[3])

    # Recessed sliding-glass cavity (x=5..40, y=6..14)
    c.frame(4, 6, 41, 14, st[3])
    # Left sliding glass pane (x=5..22) & Right sliding glass pane (x=23..40)
    c.rect(5, 7, 40, 13, gl[2])

    # Wire basket dividers & colorful neon gelato tubs / popsicle packs inside!
    tubs = [
        (6, pk[3], pk[5]),
        (10, te[3], te[5]),
        (14, yl[3], yl[5]),
        (18, gn[3], gn[5]),
        (24, og[3], og[5]),
        (28, bl[3], bl[5]),
        (32, pk[4], wh[6]),
        (36, te[4], yl[5]),
    ]
    for tx, dc, bc in tubs:
        # Upper row tub (y=7..9) & lower row tub (y=11..13)
        c.rect(tx, 7, tx + 2, 9, dc)
        c.hline(tx, tx + 1, 7, bc)
        c.rect(tx, 11, tx + 2, 13, bc)
        c.hline(tx, tx + 2, 13, dc)
    # Horizontal wire basket divider inside freezer
    c.hline(5, 40, 10, gl[5])

    # Center sliding glass overlap mullion & grip handles
    c.vline(22, 6, 14, st[5])
    c.vline(23, 6, 14, ku[2])
    c.vline(7, 9, 11, wh[6])   # left glass grip
    c.vline(38, 9, 11, wh[6])  # right glass grip

    # Crisp diagonal frost/specular reflections on both glass lids
    for gx, gy in ((9, 8), (10, 9), (11, 10), (29, 8), (30, 9), (31, 10)):
        c.set(gx, gy, wh[6])
        c.set(gx + 1, gy, gl[6])

    # 1px bright front rim lip (y=16) + 1px under-rim shadow (y=17)
    c.hline(2, 43, 16, wh[6])
    c.hline(2, 43, 17, cw[0])

    # Front Vertical Insulated Body (y=18..28)
    c.rect(2, 18, 43, 28, cw[3])
    c.vline(2, 18, 28, cw[4])
    c.vline(43, 18, 28, cw[1])

    # Neon cyan & magenta gelato wave graphic band across front (y=20..22)
    c.hline(3, 42, 20, te[4])
    c.hline(3, 31, 21, bl[4])
    c.hline(6, 14, 21, pk[4])
    c.hline(18, 26, 21, te[5])
    c.hline(3, 31, 22, gl[5])

    # Right-side compressor louver & digital -18C readout (x=33..41, y=21..27)
    c.box_bevel(33, 21, 41, 27, ku[1], st[2], ku[2])
    c.hline(34, 37, 22, te[5])  # -18C cyan readout
    c.set(39, 22, gn[5])
    for vy in (24, 26):
        c.hline(34, 40, vy, st[3])

    # Base plinth (y=29..30)
    c.hline(2, 43, 29, ku[2])
    c.hline(1, 44, 30, ku[0])
    return c.im


def draw_atm(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """8. cp-w01-cv-atm.png — 32x48 (2x3, Class A) illuminated chrome cyber-ATM & crypto terminal."""
    c = PixCanvas(32, 48, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    gl, te, pk, yl, bl, nv, gn, rd = (
        R["glass"],
        R["teal"],
        R["pink"],
        R["yellow"],
        R["blue"],
        R["navy"],
        R["green"],
        R["red"],
    )

    # Ground shadow
    c.rect(4, 46, 29, 47, ku[0])
    c.rect(28, 9, 29, 46, ku[0])

    # Main armored kiosk silhouette (x=3..27, y=1..46)
    c.rect(3, 1, 27, 46, ku[1])

    # 3/4 Top Face (y=1..8 -> 8px deep armored chrome top hood!)
    c.rect(4, 2, 26, 7, st[4])
    c.hline(4, 26, 2, st[6])
    c.vline(4, 2, 7, st[5])
    c.vline(26, 2, 7, st[2])
    # Top security holo-beacon & cooling panel (x=8..22, y=3..6)
    c.box_bevel(8, 3, 22, 6, ku[2], st[3], ku[1])
    c.hline(10, 16, 4, te[5])
    c.hline(18, 20, 4, pk[4])
    # 1px bright front hood lip (y=8) + 1px deep eave shadow (y=9)
    c.hline(4, 26, 8, wh[6])
    c.hline(4, 26, 9, ku[0])

    # Illuminated Cyber-ATM / Crypto Header Sign (y=10..14)
    c.rect(4, 10, 26, 13, nv[1])
    c.vline(4, 10, 13, st[4])
    c.vline(26, 10, 13, st[2])
    # Glowing cyan "ATM" + gold crypto emblem
    c.rect(6, 11, 17, 12, te[4])
    c.hline(7, 15, 11, te[5])
    c.set(8, 11, wh[6])
    c.set(12, 11, wh[6])
    c.rect(20, 11, 24, 12, yl[4])
    c.hline(21, 23, 11, yl[5])
    c.hline(4, 26, 14, ku[0])

    # Recessed Screen & Card-Reader Alcove (y=15..29)
    # Armored chrome side cheeks (x=4..6 and x=24..26)
    c.rect(4, 15, 6, 29, st[4])
    c.vline(4, 15, 29, st[5])
    c.rect(24, 15, 26, 29, st[3])
    c.vline(26, 15, 29, st[2])
    # Recessed dark bay (x=7..23, y=15..25)
    c.rect(7, 15, 23, 25, ku[0])
    # Overhead alcove downlight
    c.hline(8, 22, 15, gl[5])

    # Glowing Blue Touchscreen (x=8..18, y=17..24)
    c.frame(8, 17, 18, 24, ku[2])
    c.rect(9, 18, 17, 23, bl[3])
    c.hline(9, 17, 18, te[5])
    c.rect(10, 20, 13, 22, bl[5])
    c.set(11, 20, wh[6])
    c.hline(14, 16, 20, yl[5])  # crypto rate graph
    c.hline(14, 16, 22, te[4])

    # Right-side Card Reader + Biometric NFC Pad (x=19..23, y=17..24)
    c.rect(19, 17, 23, 24, ku[2])
    # Glowing green card slot
    c.hline(20, 22, 18, gn[5])
    c.hline(20, 22, 19, ku[0])
    # Pink/cyan NFC palm/chip reader
    c.rect(20, 21, 22, 23, pk[4])
    c.set(21, 22, wh[6])

    # Protruding 3/4 PIN-Pad Shelf (x=6..24, y=26..29 -> 4px deep top + 1px front lip!)
    c.rect(6, 26, 24, 28, st[4])
    c.hline(6, 24, 26, st[5])
    # Metallic PIN pad keys (x=9..16, y=27..28) + Enter/Cancel keys
    c.rect(9, 27, 15, 28, ku[2])
    for kx in (10, 12, 14):
        c.set(kx, 27, cw[5])
        c.set(kx, 28, cw[4])
    c.set(17, 27, rd[4])
    c.set(17, 28, gn[5])
    c.rect(20, 27, 22, 28, ku[1])  # receipt exit slot
    c.hline(6, 24, 29, wh[6])  # shelf front edge
    c.hline(4, 26, 30, ku[0])  # under-shelf shadow

    # Lower Armored Vault Body (y=31..45)
    c.rect(4, 31, 26, 44, ku[2])
    c.vline(4, 31, 44, st[3])
    c.vline(26, 31, 44, ku[1])
    # Neon cyan vertical side accent strips
    c.vline(6, 32, 43, te[4])
    c.vline(24, 32, 43, te[3])

    # Cash / Credit Cassette Dispenser Shutter (x=9..21, y=33..36)
    c.box_bevel(9, 33, 21, 36, st[2], st[4], ku[1])
    c.hline(11, 19, 34, ku[0])
    c.hline(11, 19, 35, te[5])

    # Lower vault service door panel (x=9..21, y=38..43)
    c.frame(9, 38, 21, 43, ku[1])
    c.rect(10, 39, 20, 42, ku[3])
    c.set(19, 40, st[5])  # vault keylock

    # Heavy bolted plinth (y=45..46)
    c.hline(3, 27, 45, st[2])
    c.hline(3, 27, 46, ku[0])
    return c.im


def draw_bask(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """9. cp-w01-cv-bask.png — 16x32 (1x2, Class A) stacked cyan shopping baskets + umbrella wrapper."""
    c = PixCanvas(16, 32, allowed)
    ku, st, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    te, gl, yl, pk = R["teal"], R["glass"], R["yellow"], R["pink"]

    # Ground shadow
    c.rect(2, 30, 15, 31, ku[0])
    c.vline(14, 27, 30, ku[0])

    # Shared low-profile steel drip caddy base (x=1..14, y=27..30)
    c.rect(1, 27, 14, 30, ku[1])
    c.hline(2, 13, 27, st[4])
    c.hline(2, 13, 28, ku[2])
    c.hline(2, 13, 29, te[3])

    # LEFT: Neat Stack of Cyan Plastic Shopping Baskets (x=1..8, y=8..27)
    # 3/4 Top Basket Rim & Hollow Interior (y=8..12 -> 5px deep rectangular opening!)
    c.frame(1, 8, 8, 12, ku[1])
    c.frame(1, 8, 8, 12, te[4])
    c.hline(1, 8, 8, te[5])
    c.vline(1, 8, 12, te[5])
    # Hollow dark interior of top basket (x=2..7, y=9..11)
    c.rect(2, 9, 7, 11, te[0])
    c.hline(2, 7, 9, te[1])
    # Folded chrome wire carrying handles resting across left/right inner edges
    c.vline(2, 9, 11, st[5])
    c.vline(7, 9, 11, st[5])
    c.hline(1, 8, 12, wh[6])  # bright front lip of top basket

    # Nested Stacked Baskets Front Face (y=13..26) in chrome wire stand
    for by in range(13, 25, 2):
        # Nested cyan basket lip + recessed shadow groove
        c.hline(1, 8, by, te[1])
        c.hline(1, 8, by + 1, te[4])
        c.set(1, by + 1, te[5])
        c.set(8, by + 1, te[2])
    # Lower basket body taper & chrome wire cradle uprights (y=25..26)
    c.rect(2, 25, 7, 26, te[2])
    c.vline(2, 14, 27, st[5])  # front-left chrome stand rod
    c.vline(7, 14, 27, st[3])  # front-right chrome stand rod

    # RIGHT: Automatic Umbrella Wrapper / Stand (x=9..14, y=3..27)
    # Bright umbrella handle sticking out of top slot (y=2..5)
    c.vline(11, 2, 5, yl[5])
    c.hline(11, 12, 2, yl[5])
    c.set(12, 3, yl[4])
    c.vline(13, 4, 5, pk[4])

    # 3/4 Top Funnel Cap of Umbrella Wrapper (x=9..14, y=5..8 -> 4px deep top!)
    c.rect(9, 5, 14, 8, cw[4])
    c.hline(9, 14, 5, cw[5])
    # Dark umbrella insertion slot inside top cap
    c.rect(10, 6, 13, 7, ku[0])
    c.hline(9, 14, 8, wh[6])  # 1px crisp front lip

    # Front housing of umbrella wrapper (x=9..14, y=9..26)
    c.rect(9, 9, 14, 26, cw[3])
    c.vline(9, 9, 26, ku[2])   # separation seam against baskets
    c.vline(10, 9, 26, cw[4])  # left highlight
    c.vline(14, 9, 26, cw[1])  # right shade
    # Vertical wrapper film slot & glowing cyan water-drop badge
    c.vline(12, 10, 24, gl[2])
    c.vline(11, 14, 17, te[5])
    c.set(12, 15, wh[6])
    c.hline(10, 13, 25, st[3])
    return c.im


def draw_mat(R: dict[str, list[RGBA]], allowed: set[RGBA]) -> Image.Image:
    """10. cp-w01-cv-mat.png — 32x16 (2x1, Class C, decal=true) walkable dark entry mat with cyan LED border."""
    c = PixCanvas(32, 16, allowed)
    ku, asp, tm = R["kuro"], R["asphalt"], R["tarmac"]
    te, gl, og = R["teal"], R["glass"], R["orange"]

    # Low-profile floor mat footprint (x=1..30, y=1..14) + 1px front/right threshold edge (y=14..15)
    # Subtle 1px ground threshold shadow along bottom & right (chamfered corners)
    c.hline(3, 30, 15, ku[0])
    c.vline(31, 3, 14, ku[0])

    # Chamfered dark anodized aluminum threshold frame (x=1..30, y=1..14)
    c.rect(2, 1, 29, 14, ku[2])
    c.rect(1, 2, 30, 13, ku[2])
    # Top/left subtle metal bevel (ku[3]) & bottom 1px front thickness edge (ku[1])
    c.hline(2, 29, 1, ku[3])
    c.vline(1, 2, 12, ku[3])
    c.hline(2, 29, 14, ku[1])
    c.vline(30, 2, 13, ku[1])

    # Glowing Cyan Welcome LED Border Strip (x=3..28, y=3..12)
    c.frame(3, 3, 28, 12, te[4])
    # Bright cyan inner highlight on top/bottom LED strips + cool glass corner diffusers
    c.hline(5, 26, 3, te[5])
    c.hline(5, 26, 12, te[4])
    for cx, cy in ((3, 3), (28, 3), (3, 12), (28, 12)):
        c.set(cx, cy, gl[3])
    # Automatic door alignment amber sensor ticks at center top/bottom
    c.hline(15, 16, 2, og[4])
    c.hline(15, 16, 13, og[3])

    # Walkable calm low-contrast ribbed dark rubber interior (x=4..27, y=4..11)
    c.rect(4, 4, 27, 11, asp[1])
    for ry in (5, 7, 9):
        c.hline(5, 26, ry, tm[1])
    for ry in (6, 8, 10):
        c.hline(5, 26, ry, asp[2])

    # Subtle recessed cyber chevron / welcome bar motif in center (calm teal/glass so characters pop)
    # Left chevron '<' (x=9..10), center "24" bars (x=13..18), right chevron '>' (x=21..22)
    c.set(10, 6, gl[3])
    c.set(9, 7, te[3])
    c.set(9, 8, te[3])
    c.set(10, 9, gl[3])

    c.hline(13, 15, 6, te[3])
    c.hline(13, 15, 8, gl[3])
    c.hline(13, 15, 9, te[3])

    c.vline(17, 6, 8, te[3])
    c.hline(17, 19, 8, gl[3])
    c.vline(18, 6, 9, te[3])

    c.set(21, 6, gl[3])
    c.set(22, 7, te[3])
    c.set(22, 8, te[3])
    c.set(21, 9, gl[3])
    return c.im


ITEMS: list[tuple[str, int, int, str, Callable[[dict[str, list[RGBA]], set[RGBA]], Image.Image]]] = [
    ("cp-w01-cv-shelf.png", 48, 32, "1. cv-shelf (48x32)", draw_shelf),
    ("cp-w01-cv-fridge.png", 48, 48, "2. cv-fridge (48x48)", draw_fridge),
    ("cp-w01-cv-cash.png", 48, 32, "3. cv-cash (48x32)", draw_cash),
    ("cp-w01-cv-coffee.png", 48, 32, "4. cv-coffee (48x32)", draw_coffee),
    ("cp-w01-cv-micro.png", 32, 32, "5. cv-micro (32x32)", draw_micro),
    ("cp-w01-cv-mag.png", 48, 32, "6. cv-mag (48x32)", draw_mag),
    ("cp-w01-cv-ice.png", 48, 32, "7. cv-ice (48x32)", draw_ice),
    ("cp-w01-cv-atm.png", 32, 48, "8. cv-atm (32x48)", draw_atm),
    ("cp-w01-cv-bask.png", 16, 32, "9. cv-bask (16x32)", draw_bask),
    ("cp-w01-cv-mat.png", 32, 16, "10. cv-mat (32x16)", draw_mat),
]


def build_preview_4x(generated: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    """Build 5x2 contact sheet with 4x NEAREST main view + 1x inset box."""
    cols, rows = 5, 2
    cell_w, cell_h = 248, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (22, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (_fname, label, im) in enumerate(generated):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        # Cell card
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(34, 38, 52, 255),
            outline=(68, 78, 104, 255),
        )
        # Checkerboard stage area
        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 26, x0 + cell_w - 13, y0 + cell_h - 13
        tile = 12
        for cy in range(sy0, sy1, tile):
            for cx in range(sx0, sx1, tile):
                even = ((cx - sx0) // tile + (cy - sy0) // tile) % 2 == 0
                bg = (42, 46, 62, 255) if even else (36, 40, 54, 255)
                draw.rectangle([cx, cy, min(cx + tile - 1, sx1), min(cy + tile - 1, sy1)], fill=bg)

        draw.text((x0 + 12, y0 + 10), label, fill=(228, 236, 248, 255))

        # 4x NEAREST sprite centered in stage
        w, h = im.size
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0 + 1) - im4.width) // 2
        py = sy0 + ((sy1 - sy0 + 1) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right of stage
        iw = max(w + 8, 28)
        ih = max(h + 8, 24)
        ix0 = sx1 - iw - 3
        iy0 = sy0 + 3
        draw.rectangle([ix0, iy0, ix0 + iw, iy0 + ih], fill=(24, 26, 38, 255), outline=(92, 184, 200, 255))
        sheet.alpha_composite(im, (ix0 + (iw - w) // 2, iy0 + (ih - h) // 2))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    allowed: set[RGBA] = {c for ramp in ramps.values() for c in ramp}
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    generated: list[tuple[str, str, Image.Image]] = []
    for fname, exp_w, exp_h, label, fn in ITEMS:
        im = fn(ramps, allowed)
        assert im.size == (exp_w, exp_h), f"{fname}: expected {exp_w}x{exp_h}, got {im.size}"
        out_file = PIECES_DIR / fname
        im.save(out_file)
        generated.append((fname, label, im))
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({exp_w}x{exp_h})")

    build_preview_4x(generated, PREVIEW_PATH)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
