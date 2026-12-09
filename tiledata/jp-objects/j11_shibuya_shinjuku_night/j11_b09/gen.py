#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b09
(야간 고가도로·빌딩 옥상·뒷골목 소품 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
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
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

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

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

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
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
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

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j11-rooftop-neon-bill (64x48, 4x3, Class A)
# 빌딩 옥상 대형 철골 네온 광고판
# Steel-truss Tokyo building rooftop giant illuminated billboard glowing
# electric cyan, gold and crimson against the night skyline.
# ==============================================================================
def gen_rooftop_neon_bill() -> None:
    c = Canvas(64, 48)
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]

    # 1. Ground contact shadow under truss footings (offset down-right)
    c.shadow_rect(4, 41, 61, 46, pv[0], pv[1])

    # 2. Rear steel support A-frame truss & diagonal cross-bracing (y=32..43)
    # Horizontal lower steel tie beam
    c.hline(7, 56, 39, kr[1])
    c.hline(7, 56, 40, kr[0])
    # Three truss bays between the 4 main stanchions (x=8, 23, 40, 55)
    bays = [(9, 22), (25, 38), (42, 53)]
    for bx1, bx2 in bays:
        c.line(bx1, 33, bx2, 40, st[2])
        c.line(bx1, 34, bx2, 41, kr[0])
        c.line(bx2, 33, bx1, 40, st[3])
        c.line(bx2, 34, bx1, 41, kr[0])

    # 3. Four concrete rooftop anchor blocks + vertical steel I-beam legs
    leg_xs = [6, 21, 39, 54]
    for lx in leg_xs:
        # Steel vertical column (x=lx+1..lx+3, y=31..41)
        c.fill_rect(lx + 1, 31, lx + 3, 41, st[3])
        c.vline(lx + 1, 31, 41, st[5])
        c.vline(lx + 3, 31, 41, kr[0])
        c.vline(lx, 31, 41, kr[0])
        # Concrete anchor footing plinth (x=lx-1..lx+5, y=40..45)
        # 2px 3/4 top cap (y=40..41) + front bevel (y=42) + front face (y=43..45)
        c.fill_rect(lx - 1, 40, lx + 5, 41, cn[4])
        c.stroke_rect(lx - 1, 40, lx + 5, 45, kr[0])
        c.hline(lx, lx + 4, 41, cn[5])
        c.hline(lx, lx + 4, 42, cn[2])
        c.fill_rect(lx, 43, lx + 4, 44, cn[3])
        c.set(lx + 1, 41, st[2])  # anchor bolt left
        c.set(lx + 3, 41, st[2])  # anchor bolt right

    # 4. Billboard Top Structural Steel Cabinet Roof (3/4 top plane: x=3..60, y=5..11)
    _draw_top_plane(c, 3, 5, 60, 11, kr[0], kr[2], st[2], st[3], st[5], kr[0], grain=True)
    # Ribbed top roof seams & rear truss finials peeking at y=3..5
    for rx in (8, 22, 40, 55):
        c.vline(rx, 6, 9, kr[2])
        c.vline(rx + 1, 6, 9, st[4])
        c.fill_rect(rx - 1, 3, rx + 1, 5, st[2])
        c.set(rx - 1, 3, st[5])
        c.stroke_rect(rx - 1, 3, rx + 1, 5, kr[0])

    # 5. Main Heavy Steel Billboard Cabinet Frame (x=3..60, y=11..32)
    c.fill_rect(3, 11, 60, 32, kr[1])
    c.stroke_rect(3, 11, 60, 32, kr[0])
    c.vline(4, 11, 31, st[4])
    c.vline(59, 11, 31, kr[2])
    c.hline(4, 59, 31, st[3])
    # Rivets along outer steel bezel
    for ry in (14, 19, 24, 29):
        c.set(4, ry, st[5])
        c.set(59, ry, st[3])

    # 6. Illuminated Night Neon Billboard Face (x=6..57, y=12..30)
    c.fill_rect(6, 12, 57, 30, nv[0])
    c.stroke_rect(6, 12, 57, 30, nv[2])
    # Subtle deep midnight skyline gradient bands inside screen
    c.hline(7, 56, 13, nv[1])
    c.hline(7, 56, 28, gl[0])
    c.hline(7, 56, 29, nv[1])

    # Outer electric cyan/crimson dual neon tube border inside billboard
    c.hline(7, 34, 13, gl[5])
    c.hline(35, 56, 13, pk[4])
    c.vline(7, 13, 29, gl[5])
    c.vline(56, 13, 29, rd[4])
    c.hline(7, 28, 29, gl[4])
    c.hline(29, 56, 29, yl[4])

    # LEFT ZONE (x=9..23, y=15..27): Glowing Electric Cyan & Gold Starburst Drink/Sound Emblem
    c.fill_ellipse(16.0, 21.0, 6.2, 5.5, gl[1])
    # Cyan neon ring
    for ang_deg in range(0, 360, 10):
        rad = math.radians(ang_deg)
        ex = int(round(16.0 + 5.8 * math.cos(rad)))
        ey = int(round(21.0 + 5.0 * math.sin(rad)))
        c.set(ex, ey, gl[5] if ey <= 21 else tl[3])
    c.set(13, 16, gl[6])
    c.set(14, 16, wh[6])
    # Stylized golden lightning-crown icon inside cyan ring
    c.line(17, 17, 14, 21, yl[5])
    c.hline(14, 18, 21, cr[6])
    c.line(18, 21, 15, 25, yl[4])
    c.set(16, 18, wh[6])
    c.set(16, 22, og[4])

    # RIGHT-CENTER ZONE (x=25..54, y=14..28): Multi-tier Tokyo Neon Typography
    # Tier 1 (y=15..17): Crimson-Pink Neon Top Banner Bar
    c.fill_rect(25, 15, 54, 17, rd[1])
    c.hline(25, 54, 15, rd[4])
    c.hline(25, 54, 17, pk[3])
    for tx in (27, 28, 31, 33, 34, 37, 38, 41, 43, 44, 47, 49, 50, 52):
        c.set(tx, 16, pk[5] if tx % 2 == 0 else wh[6])

    # Tier 2 (y=19..24): Bold Glowing Gold-Yellow Hero Kanji/Katakana Blocks (4 characters)
    glyph_boxes = [(25, 30), (33, 38), (41, 46), (49, 54)]
    for idx, (gx1, gx2) in enumerate(glyph_boxes):
        # Warm crimson/orange neon halo behind each gold glyph
        c.fill_rect(gx1, 19, gx2, 24, rd[0])
        if idx == 0:
            #Katakana/Kanji-like stylized glyph 1
            c.hline(gx1 + 1, gx2 - 1, 19, yl[5])
            c.hline(gx1, gx2, 21, cr[6])
            c.vline(gx1 + 2, 19, 24, yl[5])
            c.set(gx1 + 1, 23, yl[4])
            c.set(gx2 - 1, 23, og[4])
        elif idx == 1:
            # Glyph 2
            c.stroke_rect(gx1 + 1, 19, gx2 - 1, 22, yl[5])
            c.set(gx1 + 2, 20, cr[6])
            c.hline(gx1, gx2, 24, yl[4])
            c.vline(gx1 + 3, 22, 24, cr[6])
        elif idx == 2:
            # Glyph 3
            c.hline(gx1, gx2 - 1, 19, cr[6])
            c.vline(gx2 - 1, 19, 23, yl[5])
            c.hline(gx1 + 1, gx2 - 1, 21, yl[4])
            c.line(gx1 + 1, 24, gx2 - 2, 22, yl[5])
        else:
            # Glyph 4 (Star/Exclamation accent)
            c.vline(gx1 + 1, 19, 24, yl[5])
            c.hline(gx1 + 1, gx2 - 1, 19, cr[6])
            c.hline(gx1 + 1, gx2 - 1, 22, yl[4])
            c.vline(gx2 - 1, 19, 24, og[4])
            c.set(gx1 + 2, 20, wh[6])

    # Tier 3 (y=26..27): Electric Cyan Ticker & Arrow Strip
    c.hline(25, 45, 26, tl[4])
    c.hline(25, 45, 27, gl[3])
    for tx in range(26, 45, 3):
        c.set(tx, 26, wh[6])
    # Glowing crimson-gold chevrons >>> at bottom right (x=47..54)
    for cx0 in (47, 50, 53):
        c.set(cx0, 26, yl[5])
        c.set(cx0 + 1, 27, rd[4])

    # 7. Four Overhead Gooseneck Billboard Floodlights (projecting forward at y=3..9)
    for fx in (12, 25, 38, 51):
        c.fill_rect(fx - 1, 6, fx + 2, 8, kr[2])
        c.hline(fx - 1, 6 if fx < 6 else fx + 2, 6, st[5])
        c.hline(fx - 1, fx + 2, 6, st[5])
        c.hline(fx, fx + 1, 8, cr[6])   # warm-white LED floodlight lens
        c.hline(fx - 1, fx + 2, 9, yl[4])  # light spill on top bezel

    # 8. Front Maintenance Catwalk Grate & Low Handrail (x=4..59, y=31..36)
    # Catwalk 3/4 grated deck (y=33..35)
    c.hline(4, 59, 33, st[4])
    for gx in range(5, 59):
        c.set(gx, 34, kr[0] if gx % 2 == 0 else st[3])
    c.hline(4, 59, 35, st[5])
    c.hline(4, 59, 36, kr[0])
    # Thin front safety handrail pipe at y=31 + vertical stanchions every 10px
    c.hline(4, 59, 31, st[5])
    for px in (5, 16, 27, 36, 47, 58):
        c.vline(px, 31, 35, st[4])

    c.save("jp-j11-rooftop-neon-bill")


# ==============================================================================
# 2. jp-j11-rooftop-hvac-unit (64x32, 4x2, Class B)
# 빌딩 옥상 대형 공조기·덕트
# Industrial galvanized-steel Tokyo rooftop HVAC air-handling chiller box
# with dual dark exhaust fans and riveted metal ductwork.
# ==============================================================================
def gen_rooftop_hvac_unit() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    pv = P["pavement"]
    cn = P["concrete"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]

    # 1. Ground contact shadow (offset down-right)
    c.shadow_rect(4, 25, 62, 30, pv[0], pv[1])

    # 2. Steel Vibration-Isolator Skid Base Rails & Rubber Pads (x=3..43, y=25..28)
    c.fill_rect(3, 25, 43, 27, kr[2])
    c.hline(3, 43, 25, st[3])
    c.hline(3, 43, 27, kr[0])
    for fx in (5, 17, 29, 40):
        c.fill_rect(fx, 26, fx + 2, 28, kr[0])
        c.set(fx + 1, 26, yl[3])  # yellow spring isolator mount

    # 3. Main Galvanized Chiller Unit Top Deck (3/4 top plane: x=4..42, y=4..14, 11px deep!)
    _draw_top_plane(c, 4, 4, 42, 14, kr[0], st[3], st[4], st[5], st[6], kr[1], grain=True)
    # Center panel seam on top deck
    c.vline(23, 5, 12, st[3])
    c.vline(24, 5, 12, st[6])

    # Dual Dark Circular Exhaust Fan Wells in 3/4 Elliptical Perspective
    for fcx in (13.5, 32.5):
        # Raised galvanized fan shroud ring
        c.fill_ellipse(fcx, 8.8, 7.2, 3.6, st[2])
        c.fill_ellipse(fcx, 8.6, 6.7, 3.3, st[5])
        # Deep dark interior fan plenum
        c.fill_ellipse(fcx, 8.8, 5.8, 2.8, kr[0])
        c.fill_ellipse(fcx, 9.0, 4.8, 2.2, kr[1])
        # 4 angled metallic fan blades
        ix = int(round(fcx))
        c.hline(ix - 4, ix - 1, 8, st[3])
        c.hline(ix + 1, ix + 4, 9, st[4])
        c.hline(ix - 2, ix + 2, 7, st[2])
        c.hline(ix - 2, ix + 2, 10, st[3])
        # Central motor hub spinner
        c.fill_rect(ix - 1, 8, ix + 1, 9, st[5])
        c.set(ix, 8, wh[5])
        # Protective 1px wire guard crosshairs & rim dots
        c.hline(ix - 5, ix + 5, 9, ib[4])
        c.vline(ix, 6, 11, ib[4])

    # 4. Main Chiller Front Vertical Service Panels (x=4..42, y=15..25)
    c.fill_rect(4, 15, 42, 25, st[4])
    c.vline(4, 15, 25, kr[0])
    c.vline(42, 15, 25, kr[0])
    c.hline(4, 42, 25, kr[0])
    c.vline(5, 15, 24, st[5])

    # Three modular service bays:
    # Bay 1 (x=6..17): Louvered Condenser Coil Intake Grille
    c.fill_rect(6, 16, 17, 23, st[2])
    c.stroke_rect(6, 16, 17, 23, kr[1])
    for ly in range(17, 23):
        c.hline(7, 16, ly, kr[0] if ly % 2 == 1 else st[4])

    # Bay 2 (x=19..30): Double Access Door with Black T-Latches & High-Voltage Plaque
    c.fill_rect(19, 16, 30, 23, st[4])
    c.stroke_rect(19, 16, 30, 23, st[2])
    c.vline(24, 16, 23, kr[1])
    c.vline(25, 16, 23, st[5])
    # Black recessed door latches
    c.vline(23, 19, 21, kr[0])
    c.vline(26, 19, 21, kr[0])
    # Yellow high-voltage warning badge (x=20..22, y=17..19)
    c.fill_rect(20, 17, 22, 19, yl[4])
    c.set(21, 18, kr[0])

    # Bay 3 (x=32..40): Control Electrical Box, Pilot LEDs & Pressure Gauges
    c.fill_rect(32, 16, 40, 23, ib[4])
    c.stroke_rect(32, 16, 40, 23, kr[1])
    c.hline(33, 39, 17, ib[6])
    c.set(34, 18, gr[4])  # RUN green LED
    c.set(36, 18, rd[4])  # ALARM/STANDBY red LED
    c.fill_rect(34, 20, 38, 22, kr[1])  # digital display / nameplate
    c.hline(35, 37, 21, wh[5])

    # Copper/insulated refrigerant pipe running along lower front skirt
    c.hline(7, 39, 24, ib[2])

    # 5. Right Attached Riveted Galvanized Sheet-Metal Ductwork & Downward Elbow (x=42..60)
    # Horizontal trunk exiting right side of chiller (x=42..53, top y=8..13, front y=14..20)
    _draw_top_plane(c, 42, 8, 54, 13, kr[0], st[3], st[4], st[5], st[6], st[2])
    c.fill_rect(42, 14, 53, 20, st[3])
    c.hline(42, 51, 20, kr[0])
    # Sheet-metal X cross-break stiffening creases on front duct face
    c.line(44, 15, 49, 19, st[4])
    c.line(49, 15, 44, 19, st[2])

    # Bolted vertical duct flange collar at x=43 and x=50
    for fx in (43, 50):
        c.vline(fx, 8, 20, st[2])
        c.vline(fx + 1, 9, 19, st[5])
        c.set(fx, 9, kr[1])
        c.set(fx, 19, kr[1])

    # 90-degree Downward Elbow Turning Into Rooftop Penetration Curb (x=51..59, y=9..27)
    _draw_top_plane(c, 51, 9, 59, 14, kr[0], st[3], st[4], st[5], st[6], st[2])
    c.fill_rect(51, 15, 59, 25, st[3])
    c.vline(51, 15, 25, kr[0])
    c.vline(59, 15, 25, kr[0])
    c.vline(52, 15, 24, st[5])
    c.vline(58, 15, 24, st[2])
    # Horizontal riveted seam mid-elbow
    c.hline(52, 58, 19, st[2])
    c.hline(52, 58, 20, st[5])
    for rx in (53, 55, 57):
        c.set(rx, 19, kr[1])

    # Concrete & flashed rooftop duct penetration curb base (x=49..61, y=24..28)
    c.fill_rect(49, 24, 61, 25, cn[4])
    c.stroke_rect(49, 24, 61, 28, kr[0])
    c.hline(50, 60, 25, cn[5])
    c.fill_rect(50, 26, 60, 27, cn[2])
    c.hline(51, 59, 24, kr[1])  # collar shadow

    c.save("jp-j11-rooftop-hvac-unit")


# ==============================================================================
# 3. jp-j11-rooftop-antenna-t (48x64, 3x4, Class A)
# 도심 빌딩 옥상 통신 안테나 철탑
# Tall red-and-white lattice steel Tokyo rooftop microwave & cellular
# communications antenna mast with blinking red aviation beacon.
# ==============================================================================
def gen_rooftop_antenna_t() -> None:
    c = Canvas(48, 64)
    rd = P["red"]
    ak = P["aka"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    cn = P["concrete"]
    pv = P["pavement"]
    yl = P["yellow"]
    og = P["orange"]
    gr = P["green"]

    # 1. Ground contact shadow around rooftop concrete equipment pad
    c.shadow_rect(7, 56, 42, 62, pv[0], pv[1])

    # 2. Rooftop Concrete Foundation Pad (x=7..40, y=51..60)
    _draw_top_plane(c, 7, 51, 40, 56, kr[0], cn[2], cn[3], cn[4], cn[5], cn[1], grain=True)
    c.fill_rect(7, 57, 40, 60, cn[2])
    c.stroke_rect(7, 56, 40, 60, kr[0])
    c.hline(8, 39, 57, cn[3])
    # Yellow/black safety toe stripe along front concrete pad edge
    for sx in range(9, 39):
        c.set(sx, 59, yl[3] if (sx // 2) % 2 == 0 else kr[1])

    # 3. Outdoor Telecom BTS Radio Cabinet on Right of Pad (x=28..38, y=42..54)
    _draw_top_plane(c, 28, 42, 38, 46, kr[0], cw[2], cw[3], cw[4], cw[5], st[2])
    c.fill_rect(28, 47, 38, 54, cw[3])
    c.stroke_rect(28, 46, 38, 54, kr[0])
    c.vline(29, 47, 53, cw[5])
    # Louvered vent + status LED + black coax feeder bundle snaking into tower
    c.hline(31, 36, 48, st[2])
    c.hline(31, 36, 50, st[2])
    c.set(31, 52, gr[4])
    c.vline(34, 47, 53, st[2])
    c.hline(25, 28, 50, kr[0])
    c.hline(25, 28, 51, kr[2])

    # 4. Tapered Red-and-White Lattice Steel Tower Mast (y=9..54, centered at x=21.5)
    # 6 alternating aviation bands from top (y=9) to base (y=54):
    # Band height ~7-8px: Red, White, Red, White, Red, White
    def band_is_red(y: int) -> bool:
        idx = (y - 9) // 8
        return idx % 2 == 0

    def chord_x(y: int) -> tuple[int, int]:
        # Smooth linear taper from width 6 at y=9 to width 18 at y=54
        t = (y - 9) / 45.0
        half = 2.5 + t * 6.5
        xl = int(round(21.0 - half))
        xr = int(round(21.0 + half))
        return xl, xr

    # Rear darker lattice chords & cross-braces first (for genuine 3/4 depth)
    for y in range(11, 53, 6):
        xl1, xr1 = chord_x(y)
        xl2, xr2 = chord_x(min(53, y + 6))
        is_r = band_is_red(y + 2)
        rear_col = rd[1] if is_r else cw[1]
        c.line(xl1 + 2, y, xr2 - 2, min(53, y + 6), rear_col)
        c.line(xr1 - 2, y, xl2 + 2, min(53, y + 6), rear_col)
        c.hline(xl1 + 2, xr1 - 2, y, rear_col)

    # Front X-braces and horizontal ring girts
    for y in range(9, 54, 7):
        y_next = min(54, y + 7)
        xl1, xr1 = chord_x(y)
        xl2, xr2 = chord_x(y_next)
        is_r = band_is_red((y + y_next) // 2)
        brace_lt = rd[4] if is_r else wh[5]
        brace_dk = rd[2] if is_r else cw[2]
        c.line(xl1 + 1, y, xr2 - 1, y_next, brace_dk)
        c.line(xr1 - 1, y, xl2 + 1, y_next, brace_lt)
        c.hline(xl1, xr1, y, brace_lt)
        c.hline(xl1, xr1, y + 1, kr[0])

    # Main 2px left & right outer steel chords + central black coax ladder conduit
    for y in range(9, 55):
        xl, xr = chord_x(y)
        is_r = band_is_red(y)
        c_hi = ak[5] if is_r else wh[6]
        c_md = rd[3] if is_r else cw[3]
        c_dk = rd[1] if is_r else cw[0]
        # Central vertical feeder cable spine
        if y % 2 == 0:
            c.set(21, y, kr[1])
        # Left chord (lit from top-left)
        c.set(xl - 1, y, kr[0])
        c.set(xl, y, c_hi)
        c.set(xl + 1, y, c_md)
        # Right chord
        c.set(xr - 1, y, c_md)
        c.set(xr, y, c_dk)
        c.set(xr + 1, y, kr[0])

    # Heavy bolted steel base shoes anchoring tower legs to concrete pad (y=52..55)
    xl_b, xr_b = chord_x(54)
    for sx in (xl_b - 1, xr_b - 1):
        c.fill_rect(sx, 53, sx + 3, 55, st[3])
        c.stroke_rect(sx, 53, sx + 3, 55, kr[0])
        c.set(sx + 1, 54, st[5])

    # 5. Upper-Mid Maintenance Platform, 5G Sector Panels & Parabolic Microwave Dishes
    # 3/4 Steel Grated Service Platform at y=22..27 (x=10..33)
    c.fill_rect(11, 24, 31, 26, st[3])
    c.stroke_rect(10, 24, 32, 27, kr[0])
    c.hline(11, 31, 24, st[5])
    # Safety handrail around platform (y=21..24)
    c.hline(10, 32, 21, rd[4])
    for px in (10, 15, 21, 27, 32):
        c.vline(px, 21, 24, st[4])

    # Three white vertical 5G/LTE cellular sector panel antennas mounted on platform
    for ax in (8, 20, 32):
        c.fill_rect(ax, 18, ax + 3, 27, wh[5])
        c.stroke_rect(ax, 18, ax + 3, 27, cw[0])
        c.vline(ax + 1, 19, 26, wh[6])
        c.vline(ax + 2, 19, 26, cw[3])

    # Parabolic Microwave Drum Dish 1 (Lower-left at cx=12, cy=35, facing front-left)
    c.fill_ellipse(12.0, 35.0, 4.8, 5.2, kr[0])
    c.fill_ellipse(12.0, 35.0, 3.8, 4.2, cw[3])
    c.fill_ellipse(11.6, 34.6, 2.8, 3.2, wh[5])
    c.fill_rect(11, 34, 12, 35, rd[3])  # red radome center cap
    c.set(11, 34, wh[6])

    # Parabolic Microwave Drum Dish 2 (Mid-right at cx=31, cy=32, facing front-right)
    c.fill_ellipse(31.0, 32.0, 4.2, 4.6, kr[0])
    c.fill_ellipse(31.0, 32.0, 3.2, 3.6, cw[2])
    c.fill_ellipse(31.3, 31.7, 2.2, 2.6, wh[5])
    c.set(31, 32, rd[4])

    # 6. Lightning Spire & Blinking Red Aviation Obstruction Beacon (y=1..9)
    c.vline(21, 1, 5, st[5])
    c.set(21, 1, wh[6])
    # Glowing crimson aviation beacon housing at y=5..8 (x=19..23)
    # Crisp opaque concentric pixel glow (zero semi-transparency)
    c.fill_rect(18, 5, 24, 8, rd[2])
    c.fill_rect(19, 5, 23, 8, rd[4])
    c.fill_rect(20, 6, 22, 7, og[5])
    c.set(21, 6, yl[5])  # brilliant incandescent beacon core
    c.hline(19, 23, 9, st[4])
    c.hline(18, 24, 9, kr[0])

    c.save("jp-j11-rooftop-antenna-t")


# ==============================================================================
# 4. jp-j11-rooftop-helipad-h (64x48, 4x3, Class C)
# 빌딩 옥상 노란 H 헬리패드 마킹
# Walkable ground decal of a bold yellow-and-white circled 'H' emergency
# rooftop helipad marking painted on weathered concrete.
# ==============================================================================
def gen_rooftop_helipad_h() -> None:
    c = Canvas(64, 48)
    pv = P["pavement"]
    ln = P["lane"]
    tm = P["tarmac"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    og = P["orange"]

    # 1. Flush Walkable Weathered Rooftop Concrete Slab Decal (x=2..61, y=2..45)
    # Uses low-contrast concrete/lane/pavement tones so characters stand cleanly on top!
    for y in range(2, 46):
        for x in range(2, 62):
            # Rounded chamfered corners (2px) so decal blends organically onto rooftop floors
            if (x in (2, 61) and y in (2, 3, 44, 45)) or (x in (3, 60) and y in (2, 45)):
                continue
            # Subtle weathered concrete cluster variation (2-4px patches, no 1px noisy static)
            patch = ((x // 3) * 7 + (y // 3) * 13) % 11
            if patch in (0, 1):
                col = ln[0]
            elif patch in (2, 3, 4):
                col = pv[3]
            else:
                col = ln[1]
            c.set(x, y, col)

    # Flush bevel border & expansion joint grid lines (every 16px)
    c.hline(4, 59, 2, ln[2])
    c.hline(4, 59, 45, pv[1])
    c.vline(2, 4, 43, ln[2])
    c.vline(61, 4, 43, pv[1])
    # Tarred expansion joints across slab
    for gx in (16, 32, 48):
        for y in range(3, 45):
            if y % 5 != 0:
                c.set(gx, y, pv[2])
    for gy in (16, 32):
        for x in range(3, 61):
            if x % 6 != 0:
                c.set(x, gy, pv[2])

    # Subtle dark tire/skid scuff streaks near touchdown center
    for sx, sy in ((26, 20), (27, 20), (35, 27), (36, 27), (29, 29), (30, 29)):
        c.set(sx, sy, tm[3])

    # 2. Foreshortened 3/4 Perspective Helipad Circle Rings (cx=31.5, cy=23.5, rx=25.0, ry=18.0)
    # Orthographic 3/4 ratio ry/rx = 0.72 makes the circle lie strictly flat on the ground!
    cx, cy = 31.5, 23.5
    for y in range(4, 44):
        for x in range(5, 59):
            dx = (x - cx) / 25.0
            dy = (y - cy) / 18.0
            r = math.sqrt(dx * dx + dy * dy)
            ang = math.degrees(math.atan2(dy, dx)) % 360.0

            # Outer dashed aviation-yellow safety perimeter ring (r in 0.88..1.00, 12 dashes)
            if 0.87 <= r <= 1.00:
                sector = int(ang // 30)
                in_dash = (ang % 30) < 22.0
                if in_dash:
                    # Subtle concrete wear chips
                    weathered = ((x * 5 + y * 9 + sector) % 17 == 0)
                    if not weathered:
                        c.set(x, y, yl[4] if r < 0.95 else yl[3])
            # Crisp inner white continuous border ring (r in 0.75..0.82)
            elif 0.75 <= r <= 0.82:
                weathered = ((x * 11 + y * 3) % 19 == 0)
                if not weathered:
                    c.set(x, y, wh[4] if (x + y < 56) else cw[3])

    # 3. Bold Flat-Painted Helipad 'H' Emblem in Center (x=21..42, y=13..34)
    # White outer keyline + bold aviation-yellow fill so it reads unmistakably at 1x & 4x
    def paint_h_pixel(px: int, py: int, is_edge: bool) -> None:
        if (px * 7 + py * 13) % 23 == 0:
            return  # tiny realistic paint scuff exposing concrete
        if is_edge:
            c.set(px, py, wh[5])
        else:
            c.set(px, py, yl[4] if (px + py < 56) else yl[3])

    # Left leg (x=21..26, y=14..33), Right leg (x=37..42, y=14..33), Crossbar (x=26..37, y=21..26)
    for y in range(14, 34):
        for x in range(21, 43):
            in_left = (21 <= x <= 26) and (14 <= y <= 33)
            in_right = (37 <= x <= 42) and (14 <= y <= 33)
            in_bar = (25 <= x <= 38) and (21 <= y <= 26)
            if in_left or in_right or in_bar:
                # Check 4-neighborhood to draw crisp 1px white outline around yellow 'H'
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    nl = (21 <= nx <= 26) and (14 <= ny <= 33)
                    nr = (37 <= nx <= 42) and (14 <= ny <= 33)
                    nb = (25 <= nx <= 38) and (21 <= ny <= 26)
                    if not (nl or nr or nb):
                        edge = True
                        break
                paint_h_pixel(x, y, edge)

    # 4. North Approach Triangle Chevron & Max-Weight Stencil ("12t") + 4 Flush Deck Lights
    # Small yellow approach triangle at y=9..11, x=29..34
    c.hline(31, 32, 9, yl[4])
    c.hline(30, 33, 10, yl[4])
    c.hline(29, 34, 11, yl[3])

    # Tiny white painted weight stencil blocks below H (y=35..36, x=29..34)
    c.hline(29, 30, 35, cw[4])
    c.hline(32, 34, 35, cw[4])
    c.set(33, 36, cw[3])

    # Four flush inset perimeter LED touchdown lights at slab corners
    for lx, ly in ((6, 6), (57, 6), (6, 41), (57, 41)):
        c.fill_rect(lx - 1, ly - 1, lx + 1, ly + 1, pv[0])
        c.set(lx, ly, gr[4])
        c.set(lx - 1, ly, og[4])

    c.save("jp-j11-rooftop-helipad-h")


# ==============================================================================
# 5. jp-j11-fire-escape-stair (48x48, 3x3, Class A)
# 잡거빌딩 뒷골목 철제 비상계단
# Weathered dark-teal industrial steel exterior Tokyo back-alley
# fire-escape landing and grated staircase.
# ==============================================================================
def gen_fire_escape_stair() -> None:
    c = Canvas(48, 48)
    tl = P["teal"]
    ti = P["tile"]
    st = P["steel"]
    kr = P["kuro"]
    cn = P["concrete"]
    pv = P["pavement"]
    br = P["brick"]
    yl = P["yellow"]
    gr = P["green"]
    wh = P["white"]

    # 1. Ground contact shadow under support columns & bottom concrete step
    c.shadow_rect(4, 41, 45, 46, pv[0], pv[1])

    # 2. Rear Structural Support Columns & Under-Landing Cross-Bracing (x=5..23, y=15..43)
    # Rear cross-bracing X angle bars under the high landing
    c.line(6, 17, 21, 39, ti[1])
    c.line(21, 17, 6, 39, ti[1])
    c.hline(6, 21, 28, ti[1])
    c.hline(6, 21, 29, kr[0])

    # Tucked vertical galvanized alley utility pipe & meter box under stair flight (x=11..16, y=22..41)
    c.vline(10, 18, 42, st[2])
    c.vline(11, 18, 42, st[4])
    c.fill_rect(13, 24, 17, 30, st[3])
    c.stroke_rect(13, 24, 17, 30, kr[0])
    c.fill_rect(14, 25, 16, 27, kr[1])
    c.set(15, 26, wh[5])

    # Four vertical dark-teal steel support columns for the upper landing
    # Rear legs (darker, ending at y=41): x=7, x=22
    for rx in (7, 22):
        c.vline(rx, 15, 41, ti[1])
        c.vline(rx + 1, 15, 41, kr[0])
    # Front legs (lit, descending to y=44 with bolted concrete footings): x=4..5, x=19..20
    for fx in (4, 19):
        c.vline(fx, 15, 43, tl[2])
        c.vline(fx + 1, 15, 43, tl[1])
        c.vline(fx + 2, 15, 43, kr[0])
        # Subtle rust streak near joint
        c.set(fx + 1, 28, br[3])
        c.set(fx + 1, 41, br[2])
        # Concrete anchor pad at base
        c.fill_rect(fx - 1, 42, fx + 3, 44, cn[3])
        c.hline(fx - 1, fx + 3, 42, cn[5])
        c.stroke_rect(fx - 1, 42, fx + 3, 44, kr[0])

    # 3. Upper Left Steel Grated Landing Platform (x=3..24, y=11..17 — 6px 3/4 top deck!)
    c.fill_rect(3, 11, 24, 15, tl[1])
    c.stroke_rect(3, 11, 24, 17, kr[0])
    # Perforated steel grating mesh texture on top of landing
    for gy in range(12, 15):
        for gx in range(4, 24):
            c.set(gx, gy, st[4] if (gx + gy) % 2 == 0 else kr[1])
    # Front I-beam fascia of upper landing (y=15..17) with rust bolt accents
    c.hline(4, 23, 15, tl[3])
    c.hline(4, 23, 16, tl[1])
    for bx in (6, 11, 16, 21):
        c.set(bx, 16, br[3])

    # Rear handrail of upper landing (y=5..11) + Japanese Green Emergency Exit Sign (非常口)
    c.hline(4, 24, 5, tl[3])
    c.hline(4, 24, 8, tl[2])
    for px in (4, 9, 14, 19, 24):
        c.vline(px, 5, 11, tl[2])
        c.vline(px + 1, 5, 11, kr[0])
    # Glowing green emergency exit pictogram plaque mounted on rear railing (x=10..16, y=6..9)
    c.fill_rect(10, 6, 16, 9, wh[5])
    c.fill_rect(11, 7, 15, 8, gr[3])
    c.set(13, 7, wh[6])
    c.set(12, 8, wh[6])

    # 4. Descending 3/4 Grated Steel Staircase Flight (from x=21,y=14 down-right to x=43,y=42)
    # Rear handrail & rear stringer first (offset 5px up-right in depth)
    c.line(23, 7, 43, 31, tl[2])
    c.line(23, 8, 43, 32, kr[0])
    for i in range(7):
        px = 24 + i * 3
        py = 8 + int(i * 3.8)
        c.vline(px, py, py + 6, ti[2])

    # 8 Stepped 3/4 Horizontal Grated Treads descending down-right
    # Each tread is 9px wide in depth/width view, 3px deep top plane + 1px yellow/steel nosing + dark riser
    for step in range(8):
        sx1 = 21 + step * 2
        sx2 = sx1 + 8
        sy = 15 + step * 3
        # Dark steel stringer shadow beneath tread
        c.fill_rect(sx1, sy + 2, sx2, sy + 4, kr[0])
        # Grated 3/4 tread top surface (2px deep)
        for gx in range(sx1 + 1, sx2):
            c.set(gx, sy, st[5] if gx % 2 == 0 else tl[2])
            c.set(gx, sy + 1, kr[1] if gx % 2 == 0 else st[3])
        # Crisp front nosing edge (with yellow anti-slip safety strip on first & last steps)
        nosing_col = yl[4] if step in (0, 7) else tl[4]
        c.hline(sx1 + 1, sx2 - 1, sy + 2, nosing_col)
        c.set(sx1, sy, kr[0])
        c.set(sx2, sy, kr[0])
        c.set(sx1, sy + 1, tl[3])
        c.set(sx2, sy + 1, tl[1])

    # Front Sloped Steel Stringer Cheek Plate & Front Tubular Handrail
    # Front landing guardrail (x=3..20, y=8..14) connecting into sloped stair rail
    c.hline(3, 20, 8, tl[4])
    c.hline(3, 20, 9, kr[0])
    c.hline(3, 20, 11, tl[2])
    for px in (3, 8, 14, 20):
        c.vline(px, 8, 15, tl[3])
        c.vline(px + 1, 9, 15, kr[0])

    # Front sloped stringer beam (from x=20,y=16 to x=37,y=41)
    c.line(20, 16, 37, 40, tl[3])
    c.line(20, 17, 37, 41, tl[2])
    c.line(20, 18, 37, 42, kr[0])
    # Rust accent on stringer bolts
    c.set(25, 24, br[3])
    c.set(32, 34, br[3])

    # Front sloped handrail & vertical balusters
    for i in range(6):
        bx = 20 + i * 3
        by = 9 + int(i * 4.2)
        c.vline(bx, by, by + 7, tl[3])
        c.vline(bx + 1, by + 1, by + 7, kr[0])
    c.line(20, 8, 37, 32, tl[4])
    c.line(20, 9, 37, 33, tl[2])
    c.line(20, 10, 37, 34, kr[0])
    # Bottom newel post at x=37..38, y=32..43
    c.vline(37, 32, 43, tl[4])
    c.vline(38, 32, 43, kr[0])

    # Bottom Concrete Landing Pad at Alley Floor (x=34..45, y=40..44)
    c.fill_rect(35, 40, 44, 42, cn[4])
    c.stroke_rect(34, 40, 45, 44, kr[0])
    c.hline(35, 44, 41, cn[5])
    c.hline(35, 44, 43, cn[2])

    c.save("jp-j11-fire-escape-stair")


# ==============================================================================
# 6. jp-j11-alley-dumpster-lg (48x32, 3x2, Class B)
# 빌딩 뒷골목 대형 금속 컨테이너
# Heavy scratched dark-green metal commercial alley waste dumpster
# with hinged black lid and warning stripe.
# ==============================================================================
def gen_alley_dumpster_lg() -> None:
    c = Canvas(48, 32)
    fl = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    kr = P["kuro"]
    ap = P["asphalt"]
    st = P["steel"]
    pv = P["pavement"]
    yl = P["yellow"]
    wh = P["white"]
    bl = P["blue"]
    ch = P["cha"]

    # 1. Ground contact shadow + 4 Heavy Swivel Caster Wheels
    c.shadow_rect(4, 25, 44, 30, pv[0], pv[1])
    for wx in (7, 15, 31, 38):
        # Mounting bracket + dark rubber wheel
        c.fill_rect(wx, 26, wx + 2, 27, st[3])
        c.fill_rect(wx, 27, wx + 2, 29, kr[0])
        c.set(wx + 1, 28, kr[3])

    # 2. Side Orthographic Forklift Sleeve Pockets (sticking out 2px left/right, NO isometric wall!)
    for sx1, sx2 in ((2, 4), (43, 45)):
        c.fill_rect(sx1, 16, sx2, 20, fl[1])
        c.stroke_rect(sx1, 16, sx2, 20, kr[0])
        c.hline(sx1, sx2, 16, md[3])
        c.set((sx1 + sx2) // 2, 18, kr[0])  # dark pocket opening

    # 3. Hinged Ribbed Matte-Black Plastic Twin Lids (3/4 top surface: x=5..42, y=3..12, 10px deep!)
    # Rear steel hinge bar & hinge knuckles at y=3..4
    c.hline(6, 41, 3, kr[0])
    for hx in (9, 19, 28, 38):
        c.fill_rect(hx, 3, hx + 2, 4, st[3])
        c.set(hx + 1, 3, st[5])

    # Twin molded black lids: Left Lid (x=5..23, y=4..12) & Right Lid (x=24..42, y=4..12)
    for lx1, lx2 in ((5, 23), (24, 42)):
        c.fill_rect(lx1, 4, lx2, 11, kr[2])
        c.stroke_rect(lx1, 4, lx2, 12, kr[0])
        c.hline(lx1 + 1, lx2 - 1, 5, kr[4])
        # Three raised front-to-back structural plastic ribs on each lid
        rib_offsets = (lx1 + 4, lx1 + 9, lx1 + 14)
        for rx in rib_offsets:
            c.vline(rx - 1, 5, 10, kr[1])
            c.vline(rx, 5, 10, kr[4])
            c.vline(rx + 1, 5, 10, ap[3])
            c.set(rx, 5, kr[5])
        # Front lip handle flange at y=11
        c.hline(lx1 + 1, lx2 - 1, 11, kr[4])
        c.fill_rect(lx1 + 7, 11, lx1 + 11, 12, kr[3])
        c.hline(lx1 + 8, lx1 + 10, 11, st[4])

    # 4. Heavy Rolled Dark-Green Steel Top Rim Collar (x=4..43, y=12..13)
    c.hline(4, 43, 12, md[4])
    c.hline(4, 43, 13, kr[0])
    c.set(4, 12, kr[0])
    c.set(43, 12, kr[0])

    # 5. Front Vertical Scratched Dark-Green Steel Container Body (x=5..42, y=14..26)
    c.fill_rect(5, 14, 42, 25, fl[1])
    c.stroke_rect(5, 13, 42, 26, kr[0])
    # Top-left lit bevel & right shadow column
    c.vline(6, 14, 25, md[3])
    c.vline(41, 14, 25, fl[0])

    # Vertical pressed-steel stiffening channels across front wall
    for cx0 in (11, 17, 24, 30, 36):
        c.vline(cx0, 18, 24, fl[0])
        c.vline(cx0 + 1, 18, 24, gr[2])

    # Crisp Yellow-and-Black Diagonal Hazard Warning Stripe Band (x=7..40, y=15..17)
    c.stroke_rect(7, 14, 40, 18, kr[0])
    for y in range(15, 18):
        for x in range(8, 40):
            is_yellow = ((x + y) // 2) % 2 == 0
            c.set(x, y, yl[4] if is_yellow else kr[0])

    # Japanese Commercial Waste Stencil Plaque ("産廃 / RECYCLE", x=19..28, y=19..23)
    c.fill_rect(19, 19, 28, 23, wh[5])
    c.stroke_rect(19, 19, 28, 23, bl[2])
    c.hline(20, 27, 20, bl[3])
    for tx in (21, 23, 24, 26):
        c.set(tx, 21, kr[1])
        c.set(tx, 22, bl[2] if tx % 2 == 0 else kr[1])

    # Authentic metallic alley scratches, scuffs & bottom weld rust accents
    c.line(8, 21, 10, 23, st[4])
    c.line(33, 20, 35, 21, st[5])
    c.set(14, 24, ch[3])
    c.set(15, 25, ch[2])
    c.set(37, 24, ch[3])
    c.hline(6, 41, 25, fl[0])

    c.save("jp-j11-alley-dumpster-lg")


# ==============================================================================
# 7. jp-j11-alley-milk-crates (32x32, 2x2, Class B)
# 선술집 뒷문 맥주·우유 궤짝 더미
# Stacked yellow and red plastic Japanese beer bottle crates packed with
# amber glass bottles outside a tavern service door.
# ==============================================================================
def gen_alley_milk_crates() -> None:
    c = Canvas(32, 32)
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    br = P["brick"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    wh = P["white"]
    gl = P["glass"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under stacked crates
    c.shadow_rect(3, 25, 30, 30, pv[0], pv[1])

    # 2. LEFT STACK — Bottom Yellow Beer Crate (x=2..16, y=17..27)
    c.fill_rect(2, 17, 16, 27, yl[3])
    c.stroke_rect(2, 17, 16, 27, yl[0])
    c.vline(3, 18, 26, yl[4])
    # Molded vertical plastic ribs & dark hand-grip slot on front
    for rx in (5, 8, 11, 14):
        c.vline(rx, 21, 26, yl[2])
    c.fill_rect(7, 19, 11, 20, dw[1])  # dark cutout handle revealing bottle darks inside
    # White/red brewery print band
    c.hline(5, 13, 23, wh[5])
    c.hline(6, 12, 24, rd[3])

    # 3. LEFT STACK — Top Yellow Beer Crate Packed with Amber Bottles (x=2..16, y=5..17)
    # 3/4 Open-Top Compartment Grid (x=2..16, y=5..11 — 7px deep!)
    c.fill_rect(2, 5, 16, 11, yl[4])
    c.stroke_rect(2, 5, 16, 11, yl[0])
    c.hline(3, 15, 5, yl[5])
    # Dark interior bottle bays (2 rows x 3 columns of amber glass bottles)
    c.fill_rect(4, 6, 14, 10, dw[1])
    c.vline(7, 6, 10, yl[3])
    c.vline(11, 6, 10, yl[3])
    c.hline(4, 14, 8, yl[3])

    # Six Amber Glass Beer Bottles (`大瓶`) protruding slightly from top grid!
    bottle_coords = [(5, 5), (9, 5), (13, 5), (5, 8), (9, 8), (13, 8)]
    for bx, by in bottle_coords:
        # Amber glass shoulder
        c.fill_rect(bx, by, bx + 1, by + 1, fw[2])
        c.set(bx, by, og[3])      # amber glass highlight
        # Gold/white crown bottle cap at top (by - 1)
        c.set(bx, by - 1, cr[6])
        c.set(bx + 1, by - 1, yl[4])

    # Front vertical face of top yellow crate (x=2..16, y=11..17)
    c.fill_rect(2, 11, 16, 17, yl[3])
    c.stroke_rect(2, 11, 16, 17, yl[0])
    c.hline(3, 15, 11, yl[5])  # 1px crisp top-front bevel
    c.vline(3, 12, 16, yl[4])
    c.fill_rect(7, 13, 11, 14, dw[0])  # cutout carry handle
    for rx in (5, 9, 13):
        c.vline(rx, 15, 16, yl[2])
    c.hline(6, 12, 15, rd[3])  # red kirin/asahi stripe

    # 4. RIGHT-FRONT CRATE — Red Izakaya Beer/Milk Crate Offset Forward (x=15..29, y=13..28)
    # 3/4 Open-Top Compartment Grid (x=15..29, y=13..19 — 7px deep!)
    c.fill_rect(15, 13, 29, 19, rd[3])
    c.stroke_rect(15, 13, 29, 19, rd[0])
    c.hline(16, 28, 13, rd[5])
    c.fill_rect(17, 14, 27, 18, dw[0])
    c.vline(20, 14, 18, rd[2])
    c.vline(24, 14, 18, rd[2])
    c.hline(17, 27, 16, rd[2])

    # Mixed bottles inside red crate: 3 amber beer bottles + 2 white glass milk bottles + 1 empty slot!
    # Back row: 2 amber beer bottles (x=18, 22), 1 empty dark slot (x=26)
    for bx in (18, 22):
        c.fill_rect(bx, 13, bx + 1, 14, fw[2])
        c.set(bx, 13, og[3])
        c.set(bx, 12, yl[5])
        c.set(bx + 1, 12, og[4])
    # Front row: 1 amber beer bottle (x=18) + 2 white glass milk bottles with blue foil caps (x=22, 26)
    c.fill_rect(18, 16, 19, 17, fw[3])
    c.set(18, 15, cr[6])
    for mx in (22, 26):
        c.fill_rect(mx, 16, mx + 1, 17, wh[5])
        c.set(mx, 16, wh[6])
        c.set(mx, 15, gl[5])      # classic Japanese blue foil milk bottle cap
        c.set(mx + 1, 15, gl[4])

    # Front vertical face of red crate (x=15..29, y=19..28)
    c.fill_rect(15, 19, 29, 28, rd[2])
    c.stroke_rect(15, 19, 29, 28, kr[0])
    c.hline(16, 28, 19, rd[4])  # crisp front rim highlight
    c.vline(16, 20, 27, rd[3])
    c.vline(28, 20, 27, br[1])
    # Dark oval hand-grip cutout
    c.fill_rect(20, 21, 24, 22, dw[0])
    # White printed Japanese dairy/brewery logo plaque + molded ribs
    for rx in (18, 22, 26):
        c.vline(rx, 23, 27, br[2])
    c.fill_rect(19, 24, 25, 25, wh[5])
    c.set(20, 24, rd[3])
    c.set(22, 24, rd[3])
    c.set(24, 24, rd[3])

    c.save("jp-j11-alley-milk-crates")


# ==============================================================================
# 8. jp-j11-night-streetlamp (32x64, 2x4, Class A)
# 도심 2구 아치형 LED 야간 가로등
# Tall sleek dark-steel modern Tokyo avenue twin-arm curved streetlight
# casting a crisp warm-white LED glow.
# ==============================================================================
def gen_night_streetlamp() -> None:
    c = Canvas(32, 64)
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["teal"]

    # 1. Ground contact shadow at base (offset down-right)
    c.shadow_oval(16.5, 58.5, 7.5, 3.2, pv[0], pv[1])

    # 2. Stepped Concrete & Bolted Steel Anchor Plinth (x=10..21, y=54..60)
    # Concrete footing curb (x=10..21, y=56..60)
    c.fill_rect(10, 56, 21, 57, cn[4])
    c.stroke_rect(10, 56, 21, 60, kr[0])
    c.hline(11, 20, 57, cn[5])
    c.fill_rect(11, 58, 20, 59, cn[2])
    # Warm streetlight reflection glint on top of concrete plinth
    c.hline(12, 16, 56, cr[4])

    # Bolted octagonal dark-steel flange collar (x=11..20, y=53..56)
    c.fill_rect(11, 54, 20, 56, kr[2])
    c.stroke_rect(11, 54, 20, 56, kr[0])
    c.hline(12, 19, 54, kr[4])
    c.set(12, 55, st[5])  # anchor bolt left
    c.set(19, 55, st[4])  # anchor bolt right

    # 3. Tapered Fluted Lower Steel Pedestal Housing (x=12..19, y=43..53)
    c.fill_rect(12, 44, 19, 53, kr[2])
    c.vline(12, 44, 53, kr[0])
    c.vline(19, 44, 53, kr[0])
    c.vline(13, 44, 53, kr[4])  # left cylindrical highlight
    c.vline(14, 44, 53, kr[3])
    c.vline(18, 44, 53, kr[1])
    # Top 3/4 elliptical transition collar on pedestal (y=43..44)
    c.hline(13, 18, 43, kr[5])
    c.set(12, 43, kr[0])
    c.set(19, 43, kr[0])
    # Service inspection hatch & Tokyo Metropolitan district badge (y=47..51)
    c.stroke_rect(14, 47, 17, 51, kr[1])
    c.hline(15, 16, 48, tl[4])
    c.set(15, 49, wh[5])

    # 4. Tall Sleek Cylindrical Dark-Steel Mast Column (x=14..17, y=10..42)
    for y in range(10, 43):
        c.set(14, y, kr[0])
        c.set(15, y, kr[5] if y < 18 else kr[4])  # upper shaft catches warm LED bounce
        c.set(16, y, kr[2])
        c.set(17, y, kr[0])

    # Mid-mast decorative Tokyo avenue sensor/banner collar ring (y=26..28)
    c.fill_rect(13, 26, 18, 28, kr[2])
    c.hline(13, 18, 26, st[5])
    c.hline(13, 18, 28, kr[0])
    c.set(15, 27, gl[5])  # tiny cyan smart-city photocell sensor dot

    # Central Crown Finial Cap at Top of Mast (x=13..18, y=7..11)
    c.fill_rect(14, 7, 17, 8, st[4])
    c.set(15, 7, wh[5])
    c.fill_rect(13, 9, 18, 11, kr[3])
    c.stroke_rect(13, 9, 18, 11, kr[0])
    c.hline(14, 17, 9, kr[5])

    # 5. Twin-Arm Sweeping Curved Arch Brackets (Left x=2..13, Right x=18..29, y=4..14)
    # Left graceful arch curving up from (13, 10) through apex (8, 5) to luminaire at (3..9, 9)
    left_arch = [(13, 10), (12, 8), (11, 7), (10, 6), (9, 5), (8, 5), (7, 6), (6, 7), (5, 8)]
    for ax, ay in left_arch:
        c.set(ax, ay - 1, kr[5])
        c.set(ax, ay, kr[2])
        c.set(ax, ay + 1, kr[0])
    # Decorative lower tension strut on left arm
    c.line(13, 13, 9, 9, kr[3])
    c.line(13, 14, 9, 10, kr[0])

    # Right graceful arch curving up from (18, 10) through apex (23, 5) to luminaire at (22..28, 9)
    right_arch = [(18, 10), (19, 8), (20, 7), (21, 6), (22, 5), (23, 5), (24, 6), (25, 7), (26, 8)]
    for ax, ay in right_arch:
        c.set(ax, ay - 1, kr[4])
        c.set(ax, ay, kr[2])
        c.set(ax, ay + 1, kr[0])
    # Decorative lower tension strut on right arm
    c.line(18, 13, 22, 9, kr[2])
    c.line(18, 14, 22, 10, kr[0])

    # 6. Twin Aerodynamic LED Luminaire Heads & Crisp Warm-White Glow (Left x=1..9, Right x=22..30)
    for hx1, hx2 in ((1, 9), (22, 30)):
        # 3/4 sleek curved dark-steel top hood (y=8..10)
        c.hline(hx1 + 1, hx2 - 1, 8, kr[0])
        c.hline(hx1 + 1, hx2 - 1, 9, st[5])
        c.fill_rect(hx1, 10, hx2, 11, kr[2])
        c.set(hx1, 10, kr[0])
        c.set(hx2, 10, kr[0])
        # Brilliant warm-white LED diffuser matrix underneath (y=11..13)
        c.hline(hx1 + 1, hx2 - 1, 11, yl[4])
        c.hline(hx1 + 1, hx2 - 1, 12, cr[6])
        c.hline(hx1 + 2, hx2 - 2, 12, wh[6])  # pure white hot LED core
        # Crisp opaque warm glow halo rim at y=13..14 (binary alpha = 255!)
        c.hline(hx1 + 1, hx2 - 1, 13, yl[5])
        c.hline(hx1 + 3, hx2 - 3, 14, yl[3])

    c.save("jp-j11-night-streetlamp")


# ==============================================================================
# 9. jp-j11-overpass-pillar-g (48x48, 3x3, Class A)
# 고가도로 그래피티 콘크리트 교각
# Massive weathered grey concrete urban railway overpass support pillar
# decorated with vibrant cyan-and-orange street art graffiti tags.
# ==============================================================================
def gen_overpass_pillar_g() -> None:
    c = Canvas(48, 48)
    cn = P["concrete"]
    ib = P["ibushi"]
    pv = P["pavement"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    og = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    nv = P["navy"]
    ms = P["moss"]
    wh = P["white"]

    # 1. Ground contact shadow under massive concrete footing
    c.shadow_rect(5, 41, 44, 46, pv[0], pv[1])

    # 2. Top Flared Pier Cap / Overpass Girder Bearing Head (x=3..44, y=3..17)
    # 7px deep 3/4 concrete top slab (y=3..9)
    _draw_top_plane(c, 3, 3, 44, 9, kr[0], cn[2], cn[3], cn[4], cn[5], cn[1], grain=True)
    # Two dark elastomeric steel bridge girder bearing pads resting on top of pier cap
    for bx1, bx2 in ((8, 18), (29, 39)):
        c.fill_rect(bx1, 5, bx2, 7, kr[2])
        c.hline(bx1, bx2, 5, st[4])
        c.hline(bx1, bx2, 7, kr[0])
        c.set(bx1 + 1, 6, st[5])
        c.set(bx2 - 1, 6, st[4])

    # Vertical fascia of top pier cap (x=3..44, y=10..13)
    c.fill_rect(3, 10, 44, 13, cn[3])
    c.vline(3, 10, 13, kr[0])
    c.vline(44, 10, 13, kr[0])
    c.vline(4, 10, 13, cn[4])
    c.vline(43, 10, 13, cn[1])
    c.hline(4, 43, 13, cn[1])

    # Stepped Corbel Haunch Tapering into Central Column (y=14..17: x tapers from 4..43 to 9..38)
    haunch_spans = [(5, 42, 14, cn[2]), (7, 40, 15, cn[2]), (8, 39, 16, cn[1]), (9, 38, 17, cn[0])]
    for hx1, hx2, hy, hcol in haunch_spans:
        c.hline(hx1, hx2, hy, hcol)
        c.set(hx1, hy, kr[0])
        c.set(hx2, hy, kr[0])
        c.set(hx1 + 1, hy, cn[3])

    # 3. Massive Central Reinforced-Concrete Column Shaft (x=9..38, y=18..39)
    c.fill_rect(9, 18, 38, 39, cn[3])
    c.vline(9, 18, 39, kr[0])
    c.vline(38, 18, 39, kr[0])
    # Top-left directional concrete lighting & right side shade band
    c.fill_rect(10, 18, 13, 39, cn[4])
    c.fill_rect(34, 18, 37, 39, cn[2])
    c.vline(37, 18, 39, cn[1])
    # Deep overhang shadow cast by pier haunch onto top of shaft
    c.hline(10, 37, 18, cn[0])
    c.hline(10, 37, 19, cn[1])

    # Horizontal concrete formwork seam lines, tie-rod cone dimples & weathering streaks
    c.hline(10, 37, 25, cn[2])
    c.hline(10, 37, 33, cn[2])
    for tx, ty in ((14, 21), (24, 21), (33, 21), (14, 37), (33, 37)):
        c.set(tx, ty, cn[1])
        c.set(tx + 1, ty, cn[4])
    # Subtle vertical rain stain streak from top right haunch
    c.vline(32, 19, 24, ib[3])

    # Japanese Railway Overpass Yellow-and-Black Hazard Clearance Bumper Strips on Both Edges (y=23..37)
    for ex1, ex2 in ((10, 11), (36, 37)):
        for y in range(23, 38):
            for x in range(ex1, ex2 + 1):
                is_yl = ((x + y) // 2) % 2 == 0
                c.set(x, y, yl[4] if is_yl else kr[0])

    # 4. Vibrant Cyan-and-Orange Shibuya Street-Art Graffiti Mural (x=13..34, y=22..36)
    # Dark navy/ink drop-shadow throw-up backing so neon spray colors pop off grey concrete
    c.fill_rect(14, 25, 33, 33, nv[0])
    c.fill_rect(16, 23, 30, 34, nv[0])
    c.set(13, 28, nv[0])
    c.set(34, 27, nv[0])

    # Small golden 3-point street-art crown tag at top-left of mural (x=15..19, y=21..23)
    c.set(15, 21, yl[5])
    c.set(17, 21, yl[5])
    c.set(19, 21, yl[5])
    c.hline(15, 19, 22, og[4])
    c.hline(15, 19, 23, kr[0])

    # Bold Electric-Cyan Wildstyle Bubble Letters (Left-to-Center: x=14..25, y=25..33)
    # Bubble glyph 1 ("S"-curve throw-up)
    c.fill_rect(15, 25, 19, 27, gl[5])
    c.hline(15, 18, 25, gl[6])
    c.set(16, 26, wh[6])  # specular spray highlight
    c.fill_rect(16, 28, 19, 29, tl[4])
    c.fill_rect(14, 30, 19, 32, gl[4])
    c.hline(15, 18, 31, tl[5])
    # Cyan paint drip
    c.vline(16, 33, 35, tl[3])

    # Bubble glyph 2 (Center interlocked "K/X" wildstyle with pink core highlight)
    c.fill_rect(21, 24, 25, 32, gl[5])
    c.vline(21, 24, 31, gl[6])
    c.set(22, 25, wh[6])
    c.vline(23, 26, 31, nv[0])  # inner cut
    c.fill_rect(24, 25, 25, 28, tl[4])
    c.fill_rect(24, 30, 26, 32, gl[4])
    c.set(22, 28, pk[4])

    # Vibrant Electric-Orange & Gold Graffiti Tag + Arrow Slash (Right: x=26..34, y=24..33)
    c.fill_rect(27, 25, 32, 31, og[3])
    c.fill_rect(28, 24, 31, 29, og[4])
    c.hline(28, 31, 25, yl[4])
    c.set(29, 25, yl[5])
    c.set(29, 28, nv[0])  # hollow counter inside bubble O/A
    # Dynamic orange-yellow wildstyle arrow shooting right (x=31..34, y=27..29)
    c.hline(31, 34, 28, yl[5])
    c.set(33, 27, og[4])
    c.set(33, 29, og[4])
    # Orange spray drip at y=32..35
    c.vline(30, 32, 35, og[3])
    c.set(30, 35, og[2])

    # Tiny wheat-pasted white/pink livehouse gig sticker on lower left shaft (x=13..15, y=35..37)
    c.fill_rect(13, 35, 15, 37, wh[5])
    c.set(14, 36, pk[3])

    # 5. Stepped Heavy Concrete Footing Plinth & Alley Grime Base (x=6..41, y=39..44)
    c.fill_rect(6, 39, 41, 40, cn[4])
    c.stroke_rect(6, 39, 41, 44, kr[0])
    c.hline(7, 40, 40, cn[5])
    c.fill_rect(7, 41, 40, 43, cn[2])
    c.vline(7, 41, 43, cn[3])
    # Damp urban moss/grime patches along alley curb seam
    for mx in (9, 10, 11, 27, 28, 37, 38):
        c.set(mx, 43, ms[1] if mx % 2 == 0 else pv[1])

    c.save("jp-j11-overpass-pillar-g")


# ==============================================================================
# 10. jp-j11-rooftop-fence-wire (64x32, 4x2, Class A)
# 빌딩 옥상 철망 난간과 경고 표지
# Galvanized steel chain-link Tokyo building rooftop perimeter safety fence
# with yellow danger plaque and steel posts.
# ==============================================================================
def gen_rooftop_fence_wire() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    ib = P["ibushi"]
    cn = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]

    # 1. Ground contact shadow behind/below rooftop perimeter parapet curb
    c.shadow_rect(2, 26, 62, 30, pv[0], pv[1])

    # 2. Lower Rooftop Concrete Parapet Base Curb (Class A 3/4 base: x=2..61, y=20..28)
    # 5px 3/4 concrete coping top ledge (y=20..24) + 4px front vertical curb wall (y=25..28)
    _draw_top_plane(c, 2, 20, 61, 24, kr[0], cn[2], cn[3], cn[4], cn[5], cn[1], grain=True)
    c.fill_rect(2, 25, 61, 28, cn[2])
    c.stroke_rect(2, 24, 61, 28, kr[0])
    c.hline(3, 60, 25, cn[3])
    # Vertical concrete expansion joints & drainage weep holes along parapet curb
    for jx in (16, 32, 48):
        c.vline(jx, 21, 23, cn[2])
        c.vline(jx, 25, 27, cn[1])
    c.set(11, 27, kr[0])
    c.set(52, 27, kr[0])

    # 3. Perforated Diamond Chain-Link Wire Mesh Panels (3 bays between 4 steel posts, y=7..19)
    # Uses crisp binary-alpha diamond lattice ((x+y)%2 == 0) so sky/rooftop shows through!
    mesh_bays = [(7, 21), (25, 38), (42, 56)]
    for bx1, bx2 in mesh_bays:
        for y in range(7, 19):
            for x in range(bx1, bx2 + 1):
                if (x + y) % 2 == 0:
                    # Subtle diagonal specular sheen across galvanized wire mesh
                    diag = (x + y) % 10
                    if diag == 0:
                        wcol = st[6]
                    elif diag in (2, 4):
                        wcol = st[5]
                    else:
                        wcol = st[3] if y > 14 else st[4]
                    c.set(x, y, wcol)
        # Middle horizontal tension wire across mesh at y=13
        for x in range(bx1, bx2 + 1):
            if x % 2 == 0:
                c.set(x, 13, ib[5])

    # 4. Top & Bottom Horizontal Galvanized Steel Pipe Rails (x=4..59)
    # Top pipe rail (y=5..6)
    c.hline(4, 59, 5, st[6])
    c.hline(4, 59, 6, st[2])
    # Bottom pipe rail just above parapet coping (y=19..20)
    c.hline(4, 59, 19, st[5])
    c.hline(4, 59, 20, kr[1])

    # 5. Four Sturdy Galvanized Tubular Steel Fence Posts + Angled Security Outrigger Tips
    post_xs = [4, 22, 39, 57]
    for px in post_xs:
        # Angled 3/4 top anti-climb outrigger tip & cap (y=2..4)
        c.set(px, 2, kr[0])
        c.set(px + 1, 2, st[6])
        c.set(px + 2, 2, kr[0])
        c.fill_rect(px, 3, px + 2, 4, st[4])
        c.set(px + 1, 3, wh[5])
        c.set(px, 3, kr[0])
        c.set(px + 2, 3, kr[0])

        # Cylindrical vertical steel post (x=px..px+2, y=5..21)
        for y in range(5, 22):
            c.set(px, y, kr[0])
            c.set(px + 1, y, st[6] if y < 14 else st[5])
            c.set(px + 2, y, st[2])
        c.vline(px + 3, 5, 21, kr[0])

        # Bolted steel base flange anchored onto the 3/4 concrete coping top (y=21..22)
        c.fill_rect(px - 1, 21, px + 3, 22, st[3])
        c.hline(px - 1, px + 3, 21, st[5])
        c.set(px - 1, 22, kr[0])
        c.set(px + 3, 22, kr[0])

    # 6. Bold Yellow Rooftop Danger Warning Plaque ("立入禁止 / DANGER", x=26..37, y=9..16)
    c.fill_rect(26, 9, 37, 16, yl[4])
    c.stroke_rect(26, 9, 37, 16, kr[0])
    # Wire-tie clips fastening sign corners to chain-link mesh
    c.set(26, 10, st[5])
    c.set(37, 10, st[5])
    c.set(26, 15, st[5])
    c.set(37, 15, st[5])
    # Red top danger header bar inside yellow plaque (x=27..36, y=10..11)
    c.fill_rect(27, 10, 36, 11, rd[3])
    c.set(28, 10, wh[6])
    c.set(30, 10, wh[6])
    c.set(32, 10, wh[6])
    c.set(35, 10, wh[6])
    # Crisp dark pixel kanji/warning characters + red exclamation triangle on yellow body (y=12..15)
    c.hline(28, 35, 12, yl[5])
    c.fill_rect(28, 13, 29, 14, rd[3])  # red warning icon on left
    c.set(28, 13, yl[5])
    for tx in (31, 33, 35):
        c.vline(tx, 13, 14, kr[0])
    c.set(32, 14, kr[1])

    c.save("jp-j11-rooftop-fence-wire")


ITEMS = [
    ("jp-j11-rooftop-neon-bill", 4, 3, "A"),
    ("jp-j11-rooftop-hvac-unit", 4, 2, "B"),
    ("jp-j11-rooftop-antenna-t", 3, 4, "A"),
    ("jp-j11-rooftop-helipad-h", 4, 3, "C"),
    ("jp-j11-fire-escape-stair", 3, 3, "A"),
    ("jp-j11-alley-dumpster-lg", 3, 2, "B"),
    ("jp-j11-alley-milk-crates", 2, 2, "B"),
    ("jp-j11-night-streetlamp", 2, 4, "A"),
    ("jp-j11-overpass-pillar-g", 3, 3, "A"),
    ("jp-j11-rooftop-fence-wire", 4, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J11 Night Overpass, Rooftop & Back-Alley Props - Batch j11_b09 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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

        short_label = name.replace("jp-j11-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_rooftop_neon_bill()
    gen_rooftop_hvac_unit()
    gen_rooftop_antenna_t()
    gen_rooftop_helipad_h()
    gen_fire_escape_stair()
    gen_alley_dumpster_lg()
    gen_alley_milk_crates()
    gen_night_streetlamp()
    gen_overpass_pillar_g()
    gen_rooftop_fence_wire()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
