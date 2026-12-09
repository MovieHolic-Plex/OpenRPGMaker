#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J15 Train Station Interior — Batch j15_b07
(지하철·에스컬레이터·환승통로·출구 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
"""

from __future__ import annotations

import json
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

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def draw_ring_badge(
        self, x0: int, y0: int, ring_c: RGBA, ring_dark: RGBA, fill_c: RGBA, dot_c: RGBA | None = None
    ) -> None:
        """Draw a crisp 7x7 Tokyo Metro round line-circle donut badge at (x0..x0+6, y0..y0+6)."""
        for dy in range(7):
            for dx in range(7):
                # Corner cut for crisp pixel circle
                if (dx in (0, 6) and dy in (0, 1, 5, 6)) or (dy in (0, 6) and dx in (0, 1, 5, 6)):
                    continue
                if dx in (2, 3, 4) and dy in (2, 3, 4):
                    self.set(x0 + dx, y0 + dy, fill_c)
                elif dy >= 5 or dx >= 5:
                    self.set(x0 + dx, y0 + dy, ring_dark)
                else:
                    self.set(x0 + dx, y0 + dy, ring_c)
        if dot_c is not None:
            self.set(x0 + 3, y0 + 3, dot_c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j15-subway-exit-arch (4x3 = 64x48, Class A)
#    Clean glass-and-steel Tokyo street-level subway entrance canopy arch marked
#    with a colorful round line badge and 'EXIT 3'. Open walkthrough, NO people.
# ==============================================================================
def gen_subway_exit_arch() -> None:
    c = Canvas(64, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, nv, bl, rd, og, yw, gr = (
        P["glass"], P["navy"], P["blue"], P["red"], P["orange"], P["yellow"], P["green"]
    )
    cn, asph = P["concrete"], P["asphalt"]

    # Ground contact shadows under left and right portal piers ONLY (center x=16..47 stays 100% open!)
    c.ground_shadow(4, 45, 16, 46, asph[1])
    c.ground_shadow(49, 45, 61, 46, asph[1])

    # --- Class A 7px 3/4 Tempered-Glass & Brushed-Steel Canopy Roof (x=2..61, y=2..10) ---
    c.stroke_rect(2, 2, 61, 10, st[0])
    c.fill_rect(3, 3, 60, 8, st[4])
    c.hline(3, 59, 3, cw[5])
    c.vline(3, 3, 8, cw[5])

    # Four framed laminated-glass skylight bays across the 3/4 canopy roof (y=4..7)
    bay_spans = [(5, 16), (19, 30), (33, 44), (47, 58)]
    for bx0, bx1 in bay_spans:
        c.stroke_rect(bx0, 4, bx1, 7, st[2])
        c.fill_rect(bx0 + 1, 5, bx1 - 1, 6, gl[4])
        c.hline(bx0 + 1, bx1 - 1, 5, gl[5])
        # Diagonal sky reflection sheen across each glass roof panel
        c.set(bx0 + 3, 5, gl[6])
        c.set(bx0 + 4, 5, wh[6])
        c.set(bx0 + 4, 6, gl[6])
        c.set(bx0 + 5, 6, wh[6])
        # Subtle inner steel purlin bar visible under glass
        c.set(bx0 + 8, 6, gl[3])

    # Structural stainless roof rafters between skylight bays
    for rx in (17, 31, 45):
        c.fill_rect(rx, 3, rx + 1, 8, st[5])
        c.vline(rx, 3, 8, cw[5])

    # Crisp 1px bright stainless front canopy fascia lip (y=9) + 1px under-eave shadow (y=10)
    c.hline(3, 60, 9, wh[6])
    c.hline(3, 60, 10, st[1])

    # --- Illuminated Tokyo Metro Street-Level Entrance Signboard Fascia (x=3..60, y=11..20) ---
    c.stroke_rect(3, 11, 60, 20, ku[0])
    c.fill_rect(4, 12, 59, 19, nv[1])
    # Top sky-blue Tokyo Metro accent rule (y=12)
    c.hline(4, 59, 12, bl[4])

    # 1) Left Colorful Round Line Badge (Marunouchi Red / Ginza Orange ring at x=6..12, y=13..19 -> 7x7)
    c.fill_rect(5, 13, 13, 18, wh[6])
    # Crisp 6x6 colorful round line donut ring at (x=6..11, y=13..18)
    for dy in range(6):
        for dx in range(6):
            if dx in (0, 5) and dy in (0, 5):
                continue
            if dx in (2, 3) and dy in (2, 3):
                c.set(6 + dx, 13 + dy, wh[6])
            else:
                c.set(6 + dx, 13 + dy, rd[4] if (dx + dy) < 6 else rd[3])
    # Secondary mini Tokyo Metro sky-blue 'M' square emblem (x=14..17, y=14..17)
    c.fill_rect(14, 14, 17, 17, bl[4])
    c.set(15, 15, wh[6])
    c.set(16, 16, wh[6])

    # 2) Center Crisp Backlit White Sign Panel with Pixel 'EXIT' + Yellow '3' Badge (x=19..46, y=13..18)
    c.fill_rect(19, 13, 46, 18, wh[6])
    # Pixel-crisp 'EXIT' in dark navy ink (y=14..18, 5px tall!)
    ink_c = nv[0]
    # 'E' (x=21..23, y=14..18)
    c.vline(21, 14, 18, ink_c)
    c.hline(21, 23, 14, ink_c)
    c.hline(21, 22, 16, ink_c)
    c.hline(21, 23, 18, ink_c)
    # 'X' (x=25..27, y=14..18)
    c.set(25, 14, ink_c); c.set(27, 14, ink_c)
    c.set(25, 15, ink_c); c.set(27, 15, ink_c)
    c.set(26, 16, ink_c)
    c.set(25, 17, ink_c); c.set(27, 17, ink_c)
    c.set(25, 18, ink_c); c.set(27, 18, ink_c)
    # 'I' (x=29, y=14..18)
    c.vline(29, 14, 18, ink_c)
    # 'T' (x=31..33, y=14..18)
    c.hline(31, 33, 14, ink_c)
    c.vline(32, 14, 18, ink_c)

    # High-Visibility Yellow Exit Number Plaque '3' (x=36..45, y=13..18)
    c.fill_rect(36, 13, 45, 18, yw[5])
    c.vline(36, 13, 18, og[3])
    # Bold 5px-tall numeral '3' at x=39..42, y=14..18
    c.hline(39, 42, 14, ku[0])
    c.set(42, 15, ku[0])
    c.hline(40, 42, 16, ku[0])
    c.set(42, 17, ku[0])
    c.hline(39, 42, 18, ku[0])

    # 3) Right Illuminated Green Stairway Pictogram & Secondary Orange Line Ring (x=48..58, y=13..18)
    c.fill_rect(48, 13, 52, 18, gr[3])
    # Tiny white descending stair steps icon (NO person, pure architectural stair symbol)
    c.hline(49, 50, 17, wh[6])
    c.hline(50, 51, 16, wh[6])
    c.set(51, 15, wh[6])
    # Secondary Ginza-orange mini line circle (x=54..58, y=13..17)
    c.fill_rect(54, 13, 58, 17, og[4])
    c.set(54, 13, nv[1]); c.set(58, 13, nv[1])
    c.set(54, 17, nv[1]); c.set(58, 17, nv[1])
    c.fill_rect(55, 14, 57, 16, wh[6])
    c.set(56, 15, og[4])

    # Under-fascia warm white LED downlight soffit bar above piers, leaving center walkthrough open!
    c.hline(4, 15, 21, wh[5])
    c.hline(48, 59, 21, wh[5])

    # --- Left & Right Brushed-Steel Portal Columns & Tempered-Glass Side Wings (y=21..45) ---
    # Left Wing (x=3..15) & Right Wing (x=48..60) — Center x=16..47 is 100% OPEN WALKTHROUGH!
    for side, (wx0, wx1) in (("L", (3, 15)), ("R", (48, 60))):
        # Outer main steel structural post & inner portal jamb post
        outer_x = wx0 if side == "L" else wx1 - 2
        inner_x = wx1 - 2 if side == "L" else wx0
        mid_x0 = wx0 + 3
        mid_x1 = wx1 - 3

        # Outer & inner vertical brushed stainless columns (y=21..40)
        for px in (outer_x, inner_x):
            c.stroke_rect(px, 21, px + 2, 40, st[0])
            c.vline(px + 1, 22, 39, cw[5] if side == "L" else st[5])

        # Tempered-glass side enclosure pane between posts (mid_x0..mid_x1, y=22..39)
        c.stroke_rect(mid_x0, 21, mid_x1, 39, st[2])
        c.fill_rect(mid_x0 + 1, 22, mid_x1 - 1, 38, gl[3])
        c.vline(mid_x0 + 1, 22, 38, gl[5])
        # Diagonal glass reflection streaks
        for d in range(5):
            gx = mid_x0 + 1 + (d % 4)
            gy = 24 + d * 2
            c.set(gx, gy, gl[6])
            if gx + 1 <= mid_x1 - 1:
                c.set(gx + 1, gy, wh[6] if d < 2 else gl[5])
        # Horizontal stainless safety mid-rail across glass panel (y=31..32)
        c.hline(mid_x0 + 1, mid_x1 - 1, 31, wh[6])
        c.hline(mid_x0 + 1, mid_x1 - 1, 32, st[3])

        # Granite Flood-Stop Street Curb Plinth at Base of Wing (wx0..wx1, y=40..45)
        c.stroke_rect(wx0, 40, wx1, 45, cn[0])
        c.hline(wx0 + 1, wx1 - 1, 41, cn[5])  # 3/4 curb top bevel
        c.fill_rect(wx0 + 1, 42, wx1 - 1, 44, cn[3])
        c.vline(wx0 + 6, 41, 44, cn[2])       # granite block mortar joint

        # Inner Jamb Chrome Stairway Handrail & Yellow Tactile Threshold Tab facing open portal
        rail_x = wx1 if side == "L" else wx0
        c.vline(rail_x, 28, 39, wh[6])
        c.set(rail_x, 27, st[4])
        # Bright yellow tactile warning block stud on inner curb corner (y=43..44)
        tac_x = (wx1 - 2, wx1 - 1) if side == "L" else (wx0 + 1, wx0 + 2)
        c.fill_rect(tac_x[0], 43, tac_x[1], 44, yw[5])

    c.save("jp-j15-subway-exit-arch")


# ==============================================================================
# 2. jp-j15-escalator-up (3x3 = 48x48, Class A)
#    Gleaming stainless-steel Japanese station escalator with yellow-edged
#    moving steps, black rubber handrails and tempered glass balustrades.
# ==============================================================================
def gen_escalator_up() -> None:
    c = Canvas(48, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, yw, og, gr, rd, asph = (
        P["glass"], P["yellow"], P["orange"], P["green"], P["red"], P["asphalt"]
    )

    # Ground contact shadow along bottom-right floor entry
    c.ground_shadow(5, 45, 45, 46, asph[1])

    # --- Class A 7px 3/4 Upper Concourse Landing Comb-Plate Deck (x=4..43, y=2..9) ---
    c.stroke_rect(4, 2, 43, 9, st[0])
    c.fill_rect(5, 3, 42, 7, st[5])
    c.hline(5, 41, 3, cw[5])
    # Grooved metallic anti-slip comb-plate striations across upper landing
    for gx in range(12, 36, 2):
        c.vline(gx, 4, 7, st[3])
        c.vline(gx + 1, 4, 7, cw[4])
    # Yellow upper comb-teeth safety edge at top step transition (y=8) + shadow (y=9)
    c.hline(11, 36, 8, yw[5])
    for tx in range(12, 36, 3):
        c.set(tx, 8, og[3])
    c.hline(11, 36, 9, ku[0])

    # --- Ascending Stainless-Steel Moving Steps with Yellow Safety Borders (x=11..36, y=10..39) ---
    # 6 crisp rhythmic ascending steps (each 5px tall: 3px 3/4 horizontal tread + 2px shadowed vertical riser)
    for step_idx in range(6):
        sy = 10 + step_idx * 5
        # Slight depth darkening toward lower/deeper steps or crisp top-left studio lighting
        tread_main = st[5] if step_idx % 2 == 0 else st[4]
        tread_hi = cw[5] if step_idx < 3 else st[5]

        # 3px Upward-Facing Horizontal Grooved Steel Tread (sy .. sy+2)
        c.fill_rect(11, sy, 36, sy + 2, tread_main)
        for cx_g in range(13, 35, 2):
            c.vline(cx_g, sy, sy + 1, st[3])
            c.set(cx_g + 1, sy, tread_hi)

        # Signature Japanese Escalator Yellow Safety Demarcation Lines (left, right, and front step lip!)
        c.vline(11, sy, sy + 2, yw[5])
        c.vline(36, sy, sy + 2, yw[4])
        c.hline(11, 36, sy + 2, yw[5])
        for tx in range(13, 35, 4):
            c.set(tx, sy + 2, og[4])

        # 2px Vertical Cleated Steel Riser in Shadow (sy+3 .. sy+4)
        c.hline(11, 36, sy + 3, st[1])
        c.hline(11, 36, sy + 4, ku[1])
        for rx in range(12, 36, 3):
            c.set(rx, sy + 3, st[2])

    # --- Lower Entry Comb-Plate & Floor Threshold Deck (x=4..43, y=40..45) ---
    c.stroke_rect(4, 40, 43, 45, st[0])
    # Yellow lower entry comb teeth (y=40)
    c.hline(11, 36, 40, yw[5])
    for tx in range(12, 36, 3):
        c.set(tx, 40, og[3])
    # Brushed stainless floor access plate (y=41..44)
    c.fill_rect(5, 41, 42, 44, st[4])
    c.hline(5, 42, 41, cw[5])
    for gx in range(12, 36, 2):
        c.vline(gx, 42, 43, st[3])
    # Green upward directional entry arrow painted/lit on center floor plate (x=22..25, y=42..44)
    c.hline(23, 24, 42, gr[5])
    c.hline(22, 25, 43, gr[4])
    c.hline(23, 24, 44, gr[5])

    # --- Left & Right Tempered-Glass Balustrades & Black Rubber Handrails (x=4..10 & x=37..43, y=2..44) ---
    for side, (bx0, bx1) in (("L", (4, 10)), ("R", (37, 43))):
        # Outer brushed-stainless truss decking skirt
        outer_edge = bx0 if side == "L" else bx1
        inner_edge = bx1 if side == "L" else bx0
        c.vline(outer_edge, 3, 44, st[0])
        c.vline(inner_edge, 9, 40, st[1])

        # Inner tempered-glass balustrade wall strip visible beside handrail (y=7..38)
        glass_x = (bx0 + 4, bx0 + 5) if side == "L" else (bx0 + 1, bx0 + 2)
        c.fill_rect(glass_x[0], 7, glass_x[1], 38, gl[5])
        for gy in range(9, 37, 6):
            c.set(glass_x[0], gy, wh[6])
            c.set(glass_x[1], gy + 1, gl[6])

        # Continuous Black Rubber Moving Handrail Belt (3px wide, y=3..41)
        hr_x0 = bx0 + 1 if side == "L" else bx0 + 3
        hr_x2 = hr_x0 + 2
        c.fill_rect(hr_x0, 3, hr_x2, 40, ku[1])
        c.vline(hr_x0, 4, 39, ku[3])       # rubber top-left highlight sheen
        c.vline(hr_x0 + 1, 3, 39, ku[2])
        c.vline(hr_x2, 4, 40, ku[0])       # deep dark rubber edge
        # Specular rubber highlights at top & bottom curved newel turns!
        c.hline(hr_x0, hr_x0 + 1, 4, ku[5])
        c.hline(hr_x0, hr_x0 + 1, 36, ku[5])
        c.hline(hr_x0, hr_x2, 3, ku[0])

        # Curved Stainless Lower Newel End-Post & Entry Direction Bollard Indicator (y=38..44)
        c.stroke_rect(bx0, 38, bx1, 44, st[0])
        c.fill_rect(bx0 + 1, 39, bx1 - 1, 43, st[4] if side == "R" else cw[4])
        c.hline(bx0 + 1, bx1 - 1, 39, wh[6] if side == "L" else cw[5])
        # Recessed dark vertical LED lens window with glowing green '↑' entry bar
        lx_mid = bx0 + 2 if side == "L" else bx0 + 4
        c.fill_rect(lx_mid - 1, 40, lx_mid + 1, 43, ku[0])
        c.vline(lx_mid, 40, 42, gr[5])
        c.hline(lx_mid - 1, lx_mid + 1, 41, gr[4])

        # Top Upper Newel Red 'Do Not Enter From Top' Exit Indicator Dot (y=4..6)
        c.set(glass_x[0], 5, rd[4])

    c.save("jp-j15-escalator-up")


# ==============================================================================
# 3. jp-j15-station-elev-dr (3x3 = 48x48, Class A)
#    Modern silver-and-glass Japanese station accessibility elevator doorway
#    with illuminated floor indicator and wheelchair call button.
# ==============================================================================
def gen_station_elev_dr() -> None:
    c = Canvas(48, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, bl, nv, tl, og, yw, gr, asph = (
        P["glass"], P["blue"], P["navy"], P["teal"], P["orange"], P["yellow"], P["green"], P["asphalt"]
    )

    # Ground contact shadow
    c.ground_shadow(4, 45, 45, 46, asph[1])

    # --- Class A 6px 3/4 Brushed-Steel & Glass-Shaft Elevator Roof Canopy (x=3..44, y=2..9) ---
    c.stroke_rect(3, 2, 44, 9, st[0])
    c.fill_rect(4, 3, 43, 7, st[5])
    c.hline(4, 42, 3, wh[6])
    c.vline(4, 3, 7, wh[6])
    # Glass hoistway skylight bay inlaid on top of elevator shaft (x=12..35, y=4..6)
    c.stroke_rect(12, 4, 35, 6, st[2])
    c.fill_rect(13, 5, 34, 5, gl[5])
    c.hline(15, 20, 5, wh[6])
    # Crisp 1px bright stainless front cornice lip (y=8) + 1px eave shadow (y=9)
    c.hline(4, 43, 8, wh[6])
    c.hline(4, 43, 9, st[1])

    # --- Accessibility Header Fascia & Illuminated LED Floor Indicator (x=3..44, y=10..17) ---
    c.stroke_rect(3, 10, 44, 17, st[0])
    c.fill_rect(4, 11, 43, 16, cw[4])
    c.hline(4, 43, 11, bl[4])  # JR/Metro barrier-free blue accent band

    # 1) Left Blue Wheelchair Accessibility Pictogram Plaque (x=6..12, y=12..16)
    c.fill_rect(6, 12, 12, 16, bl[3])
    # Crisp pixel wheelchair icon inside blue plaque
    c.set(9, 12, wh[6])
    c.vline(9, 13, 14, wh[6])
    c.set(10, 14, wh[6])
    c.set(8, 14, wh[6]); c.set(8, 15, wh[6]); c.set(9, 15, wh[6]); c.set(10, 15, wh[6])

    # 2) Center Illuminated LED Floor & Direction Matrix ('B1 ↑', x=15..32, y=12..16)
    c.stroke_rect(15, 12, 32, 16, ku[0])
    c.fill_rect(16, 13, 31, 15, ku[1])
    # Glowing amber 'B1' (x=18..23, y=13..15)
    c.vline(18, 13, 15, og[5]); c.set(19, 13, og[4]); c.set(19, 14, yw[5]); c.set(19, 15, og[4])
    c.vline(22, 13, 15, yw[5])
    # Glowing green/amber upward arrow '↑' (x=27..29, y=13..15)
    c.set(28, 13, gr[5])
    c.hline(27, 29, 14, gr[5])
    c.set(28, 15, gr[4])

    # 3) Right Stroller / Priority Family Pictogram Plaque (x=35..41, y=12..16)
    c.fill_rect(35, 12, 41, 16, tl[3])
    c.fill_rect(37, 13, 39, 14, wh[6])
    c.set(37, 15, cw[5]); c.set(39, 15, cw[5])

    # --- Main Elevator Portal Frame, Glass Side Mullions & Twin Vision Doors (x=3..44, y=18..44) ---
    c.stroke_rect(3, 18, 44, 44, st[0])

    # Left Stainless Jamb Column (x=4..10, y=18..43) with narrow glass shaft strip
    c.fill_rect(4, 18, 10, 43, cw[4])
    c.vline(4, 18, 43, cw[5])
    c.fill_rect(5, 20, 7, 39, gl[4])      # side glass shaft glimpse
    c.vline(6, 21, 35, gl[6])
    c.vline(10, 18, 43, st[1])            # recessed door pocket shadow

    # Right Stainless Jamb Column with Dual Call Buttons (x=37..43, y=18..43)
    c.fill_rect(37, 18, 43, 43, st[5])
    c.vline(37, 18, 43, st[1])            # recessed door pocket shadow
    # Standard-height stainless call button plate (x=39..41, y=25..29)
    c.fill_rect(39, 25, 41, 29, cw[5])
    c.set(40, 26, yw[5])                  # lit UP call button
    c.set(40, 28, st[2])
    # Lower Barrier-Free Wheelchair Call Button Console (ブルー低位置ボタン, x=38..42, y=32..38)
    c.stroke_rect(38, 32, 42, 38, bl[2])
    c.fill_rect(39, 33, 41, 37, bl[4])
    c.set(40, 34, wh[6])                  # wheelchair mini emblem
    c.set(40, 36, og[5])                  # glowing amber accessible call button!

    # --- Center-Opening Silver-and-Glass Elevator Doors (x=11..36, y=18..42) ---
    for leaf_idx, (lx0, lx1) in enumerate(((11, 23), (24, 36))):
        # Brushed-silver door frame leaf
        c.fill_rect(lx0, 18, lx1, 42, st[5] if leaf_idx == 1 else cw[4])
        c.hline(lx0, lx1, 18, st[2])      # lintel overhang shadow
        c.vline(lx0 + 1, 19, 41, wh[6] if leaf_idx == 0 else cw[5])

        # Tall Tempered-Glass See-Through Vision Window (wx0..wx1, y=21..38)
        wx0, wx1 = lx0 + 3, lx1 - 3
        c.stroke_rect(wx0, 21, wx1, 38, st[2])
        # Lit elevator cab interior visible through glass (warm interior wall + yellow safety handrail!)
        c.fill_rect(wx0 + 1, 22, wx1 - 1, 37, gl[4])
        c.fill_rect(wx0 + 1, 22, wx1 - 1, 28, gl[5])
        # Interior cab horizontal yellow-and-chrome assist handrail visible at y=31..32!
        c.hline(wx0 + 1, wx1 - 1, 31, yw[5])
        c.hline(wx0 + 1, wx1 - 1, 32, st[3])
        # Crisp diagonal glass sheen
        for d in range(5):
            if wx0 + 1 + d <= wx1 - 1:
                c.set(wx0 + 1 + d, 23 + d, wh[6] if d < 2 else gl[6])

    # Center rubber safety meeting edge between doors (x=23..24)
    c.vline(23, 18, 42, ku[1])
    c.vline(24, 18, 42, st[2])

    # --- Grooved Aluminum Sill & Yellow Tactile Approach Strip (x=4..43, y=43..45) ---
    c.hline(10, 37, 43, st[6])
    c.hline(11, 36, 44, yw[5])
    for tx in range(13, 35, 3):
        c.set(tx, 44, og[4])
    c.hline(3, 44, 45, st[0])

    c.save("jp-j15-station-elev-dr")


# ==============================================================================
# 4. jp-j15-transfer-sign-h (4x2 = 64x32, Class A)
#    Illuminated hanging Tokyo subway corridor wayfinding light-box displaying
#    multiple colorful line-circle badges, arrows and exit numbers.
# ==============================================================================
def gen_transfer_sign_h() -> None:
    c = Canvas(64, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    nv, bl, rd, og, gr, yw = P["navy"], P["blue"], P["red"], P["orange"], P["green"], P["yellow"]

    # --- Two Ceiling Suspension Drop Brackets (x=11..14 & x=49..52, y=1..4) ---
    for sx in (11, 49):
        c.fill_rect(sx, 1, sx + 3, 4, st[3])
        c.vline(sx + 1, 1, 4, cw[5])
        c.vline(sx, 1, 4, st[0])
        c.vline(sx + 3, 1, 4, st[0])

    # --- Class A 5px 3/4 Extruded-Aluminum Light-Box Top Casing (x=2..61, y=4..10) ---
    c.stroke_rect(2, 4, 61, 10, ku[0])
    c.fill_rect(3, 5, 60, 8, st[4])
    c.hline(3, 59, 5, cw[5])
    c.vline(3, 5, 8, cw[5])
    # Top aluminum housing seam ribs & power conduit access plates
    for rx in (12, 31, 50):
        c.vline(rx, 5, 8, st[2])
        c.vline(rx + 1, 5, 8, st[5])
    # Crisp 1px bright anodized front bezel edge (y=9) + 1px shadow lip (y=10)
    c.hline(3, 60, 9, wh[6])
    c.hline(3, 60, 10, ku[1])

    # --- Illuminated Front Wayfinding Display Face (x=2..61, y=11..28) ---
    c.stroke_rect(2, 11, 61, 28, ku[0])
    c.stroke_rect(3, 11, 60, 27, ku[1])

    # LEFT & CENTER ZONE: Backlit Pure-White Transfer Lines Directory (x=4..44, y=12..26)
    c.fill_rect(4, 12, 44, 26, wh[6])
    c.hline(4, 44, 12, cw[4])  # subtle upper inner bezel shadow

    # Bold Left/Straight Directional Arrow '↑' at x=5..9, y=15..22
    c.set(7, 15, ku[0])
    c.hline(6, 8, 16, ku[0])
    c.set(5, 17, ku[0]); c.set(7, 17, ku[0]); c.set(9, 17, ku[0])
    c.vline(7, 18, 22, ku[0])

    # Three Iconic Colorful Tokyo Subway Line-Circle Donut Badges (7x7 each!)
    # 1) Marunouchi Red ('M', x=11..17, y=13..19)
    c.draw_ring_badge(11, 13, rd[4], rd[2], wh[6], rd[3])
    # Crisp dark kanji/romaji station & line bars below badge 1 (y=21..24)
    c.hline(11, 17, 21, ku[0])
    c.hline(12, 16, 23, st[3])
    c.hline(11, 15, 25, rd[4])

    # Hairline divider
    c.vline(20, 13, 25, cw[3])

    # 2) Chiyoda / Yamanote Emerald Green ('C', x=22..28, y=13..19)
    c.draw_ring_badge(22, 13, gr[4], gr[2], wh[6], gr[3])
    c.hline(22, 28, 21, ku[0])
    c.hline(23, 27, 23, st[3])
    c.hline(22, 27, 25, gr[4])

    # Hairline divider
    c.vline(31, 13, 25, cw[3])

    # 3) Tozai / Hanzomon Sky-Blue ('T', x=33..39, y=13..19) + mini Ginza Orange dot pill (x=41..43)
    c.draw_ring_badge(33, 13, bl[4], bl[2], wh[6], bl[3])
    c.hline(33, 39, 21, ku[0])
    c.hline(34, 38, 23, st[3])
    c.hline(33, 38, 25, bl[4])
    # Compact secondary orange transfer indicator strip at x=41..43
    c.fill_rect(41, 14, 43, 18, og[4])
    c.set(42, 16, wh[6])
    c.vline(42, 20, 24, ku[1])

    # RIGHT ZONE: Iconic High-Visibility Yellow Tokyo Subway Exit Directory ('出口 EXIT 1-4 →', x=45..59, y=12..26)
    c.vline(45, 12, 26, ku[1])
    c.fill_rect(46, 12, 59, 26, yw[5])
    c.hline(46, 59, 12, yw[4])
    # Top dark header bar ('出口 EXIT')
    c.fill_rect(47, 13, 58, 15, ku[0])
    c.set(49, 14, yw[5]); c.set(52, 14, yw[5]); c.set(55, 14, yw[5])

    # Bold dark Exit Number 'A2' & Right Directional Arrow '→' (y=18..23)
    # 'A' (x=47..49, y=18..22)
    c.hline(47, 49, 18, ku[0])
    c.vline(47, 18, 22, ku[0])
    c.vline(49, 18, 22, ku[0])
    c.hline(47, 49, 20, ku[0])
    # '2' (x=51..53, y=18..22)
    c.hline(51, 53, 18, ku[0])
    c.set(53, 19, ku[0])
    c.hline(51, 53, 20, ku[0])
    c.set(51, 21, ku[0])
    c.hline(51, 53, 22, ku[0])
    # Bold right-pointing arrow '→' (x=55..58, y=18..22)
    c.hline(55, 58, 20, ku[0])
    c.set(56, 18, ku[0]); c.set(57, 19, ku[0])
    c.set(57, 21, ku[0]); c.set(56, 22, ku[0])

    # Bottom metallic frame & subtle underside shadow lip (y=28..29)
    c.hline(3, 60, 28, ku[0])
    c.hline(5, 58, 29, st[1])

    c.save("jp-j15-transfer-sign-h")


# ==============================================================================
# 5. jp-j15-pillar-exit-map (2x3 = 32x48, Class A)
#    Tiled Japanese subway concourse square pillar featuring a backlit
#    neighborhood exit street map and line-color accent band.
# ==============================================================================
def gen_pillar_exit_map() -> None:
    c = Canvas(32, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    cn, nv, bl, tl, gr, yw, og, rd, gl, cr, asph = (
        P["concrete"], P["navy"], P["blue"], P["teal"], P["green"],
        P["yellow"], P["orange"], P["red"], P["glass"], P["cream"], P["asphalt"]
    )

    # Ground contact shadow around base of square concourse pillar
    c.ground_shadow(5, 45, 29, 46, asph[1])

    # --- Class A 6px 3/4 Square Pillar Top Capital / Ceiling Collar (x=3..28, y=2..9) ---
    c.stroke_rect(3, 2, 28, 9, st[0])
    c.fill_rect(4, 3, 27, 7, cw[4])
    c.hline(4, 26, 3, wh[6])
    c.vline(4, 3, 7, wh[6])
    # Inner structural concrete core seam on 3/4 top face
    c.stroke_rect(7, 4, 24, 6, cw[3])
    c.fill_rect(8, 5, 23, 5, cn[5])
    # Crisp 1px bright front cornice edge (y=8) + 1px eave shadow (y=9)
    c.hline(4, 27, 8, wh[6])
    c.hline(4, 27, 9, st[2])

    # --- Ceramic-Tiled Concourse Square Pillar Shaft (x=4..27, y=10..44) ---
    c.stroke_rect(4, 10, 27, 45, st[0])
    c.fill_rect(5, 10, 26, 41, cw[5])
    # Subtle ceramic tile mortar grid (every 4px horizontally, 4px vertically) & 3/4 edge shading
    for ty in range(10, 42, 4):
        c.hline(5, 26, ty, cw[3])
    for tx in range(9, 26, 4):
        c.vline(tx, 10, 41, cw[4])
    c.vline(5, 10, 41, wh[6])     # left highlight chamfer
    c.vline(26, 10, 41, cw[2])    # right shaded chamfer

    # --- Line-Color Accent Band Wrapping Pillar (x=5..26, y=11..15) ---
    c.fill_rect(5, 11, 26, 15, og[4])      # vibrant Ginza/Tozai line color wrap
    c.hline(5, 26, 11, og[5])
    c.hline(5, 26, 15, nv[1])              # dark navy station underline
    # Mini white round line symbol & crisp white station-name pixels on band
    c.fill_rect(7, 12, 9, 14, wh[6])
    c.set(8, 13, og[4])
    for sx in (12, 13, 15, 17, 18, 20, 22, 23):
        c.set(sx, 13, wh[6])

    # --- Backlit Neighborhood Exit Street Map Board ('周辺案内図', x=6..25, y=17..37) ---
    c.stroke_rect(6, 17, 25, 37, ku[0])
    # Dark-navy map header bar (y=18..19) with yellow 'EXIT MAP' tag
    c.fill_rect(7, 18, 24, 19, nv[1])
    c.fill_rect(8, 18, 11, 19, yw[5])
    c.hline(13, 22, 18, wh[6])

    # Glowing backlit street map canvas (x=7..24, y=20..36)
    c.fill_rect(7, 20, 24, 36, cr[6])
    # 1) Green neighborhood park block (top-left x=8..12, y=21..25)
    c.fill_rect(8, 21, 12, 25, gr[5])
    c.set(10, 23, gr[3])
    # 2) Sky-blue canal / river running down right side (x=21..23, y=20..36)
    c.fill_rect(21, 20, 23, 36, gl[5])
    c.vline(22, 20, 36, gl[6])
    # 3) City blocks & crisp white arterial crossroads + subway line underground dashed route
    c.fill_rect(15, 21, 19, 25, cw[4])
    c.fill_rect(8, 29, 12, 35, cw[4])
    c.fill_rect(15, 29, 19, 35, cw[4])
    # Major white street avenues (vertical x=13..14, horizontal y=26..28) + bridge over river!
    c.fill_rect(13, 20, 14, 36, wh[6])
    c.fill_rect(7, 26, 24, 28, wh[6])
    # Orange underground subway line trace along horizontal avenue (y=27)
    for lx in range(8, 23, 2):
        c.set(lx, 27, og[4])
    # Red 'YOU ARE HERE' (現在地) bullseye at station crossroads (x=13..14, y=27)
    c.fill_rect(13, 26, 14, 27, rd[4])
    # Bright Yellow Numbered Exit Callout Squares ('1', '2', '3', '4') around intersection!
    for ex, ey in ((11, 25), (16, 25), (11, 29), (17, 30)):
        c.fill_rect(ex, ey, ex + 1, ey + 1, yw[5])
        c.set(ex, ey, og[3])

    # --- Brushed-Stainless Base Kick-Plate Skirting (x=5..26, y=42..44) ---
    c.hline(5, 26, 42, cw[5])
    c.fill_rect(5, 43, 26, 44, st[4])
    c.vline(5, 42, 44, wh[6])
    c.vline(26, 42, 44, st[2])

    c.save("jp-j15-pillar-exit-map")


# ==============================================================================
# 6. jp-j15-subway-vent-bl (3x2 = 48x32, Class B)
#    Brightly lit recessed Japanese subway corridor poster display light-box
#    showing crisp graphic travel posters.
# ==============================================================================
def gen_subway_vent_bl() -> None:
    c = Canvas(48, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, bl, nv, gr, fl, rd, og, yw, pk, cr, dw, asph = (
        P["glass"], P["blue"], P["navy"], P["green"], P["foliage"],
        P["red"], P["orange"], P["yellow"], P["pink"], P["cream"], P["darkwood"], P["asphalt"]
    )

    # Subtle floor contact shadow along corridor wall base
    c.ground_shadow(4, 29, 45, 30, asph[1])

    # --- Class B 4px 3/4 Concourse Wall Coping & Recessed Linear Air-Vent Header (x=2..45, y=2..7) ---
    c.stroke_rect(2, 2, 45, 7, st[1])
    c.fill_rect(3, 3, 44, 5, cw[4])
    c.hline(3, 43, 3, wh[6])
    # Architectural linear subway ventilation diffuser slots along upper header (x=6..41, y=4..5)
    for vx in (6, 19, 32):
        c.hline(vx, vx + 9, 4, st[2])
        c.hline(vx, vx + 9, 5, st[3])
    c.hline(3, 44, 6, wh[6])   # 1px crisp front coping lip
    c.hline(3, 44, 7, st[2])   # 1px eave shadow

    # --- Tiled Corridor Wall Backing & Recessed Brushed-Aluminum Light-Box Frame (x=2..45, y=8..29) ---
    c.stroke_rect(2, 8, 45, 29, st[0])
    c.fill_rect(3, 8, 44, 28, cw[4])
    c.vline(3, 8, 28, cw[5])
    c.vline(44, 8, 28, cw[2])

    # Recessed Aluminum Poster Light-Box Bezel (x=5..42, y=9..26)
    c.stroke_rect(5, 9, 42, 26, ku[1])
    c.stroke_rect(6, 10, 41, 25, st[5])
    # Center brushed-aluminum poster divider mullion (x=23..24)
    c.fill_rect(23, 10, 24, 25, st[4])
    c.vline(23, 10, 25, cw[5])

    # --- POSTER 1 (Left x=7..22, y=11..24): Iconic 'Mt. Fuji & Vermilion Torii' Rail Travel Poster ---
    # Bright LED-backlit sky gradient (y=11..18)
    c.fill_rect(7, 11, 22, 14, bl[4])
    c.fill_rect(7, 15, 22, 18, gl[6])
    # Warm golden morning sun disc (x=9..11, y=12..14)
    c.fill_rect(9, 12, 11, 14, yw[5])
    c.set(10, 13, wh[6])
    # Crisp Snow-Capped Mount Fuji Silhouette (x=9..21, y=14..20)
    c.hline(14, 16, 14, wh[6])            # snowy summit crown
    c.hline(13, 17, 15, wh[6])
    c.hline(12, 18, 16, cw[5]); c.set(14, 16, wh[6]); c.set(16, 16, wh[6])
    c.hline(11, 19, 17, bl[3]); c.set(13, 17, wh[6]); c.set(17, 17, cw[5])
    c.hline(9, 21, 18, bl[2])
    c.hline(8, 22, 19, nv[2])
    # Foreground green pine shoreline & iconic Vermilion Red Torii Gate (x=8..13, y=17..20)
    c.hline(7, 22, 20, gr[4])
    c.hline(8, 12, 17, rd[4])             # torii kasagi top lintel
    c.hline(9, 11, 18, rd[3])
    c.vline(9, 18, 20, rd[4])
    c.vline(11, 18, 20, rd[4])
    # Crisp White Backlit Bottom Campaign Footer Banner (y=21..24)
    c.fill_rect(7, 21, 22, 24, wh[6])
    c.fill_rect(8, 22, 10, 23, gr[4])     # green JR campaign mark
    c.hline(12, 20, 22, nv[1])            # crisp poster headline bar
    c.hline(12, 18, 23, rd[4])

    # --- POSTER 2 (Right x=25..40, y=11..24): 'Kyoto Sakura & Pagoda Express' Travel Poster ---
    # Warm glowing spring sunset & sakura backdrop (y=11..20)
    c.fill_rect(25, 11, 40, 14, cr[6])
    c.fill_rect(25, 15, 40, 20, pk[5])
    # Lush pink cherry-blossom canopy clusters (top-left & right of poster)
    c.fill_rect(25, 11, 30, 15, pk[4])
    c.set(26, 12, pk[5]); c.set(28, 13, wh[6]); c.set(29, 11, pk[3])
    c.fill_rect(37, 12, 40, 16, pk[4])
    c.set(38, 14, wh[6])
    # Five-Story Wooden Pagoda Silhouette on right-center hill (x=32..37, y=13..20)
    c.vline(34, 12, 13, dw[2])            # finial spire
    c.hline(33, 35, 14, dw[2])            # tier 1 roof
    c.hline(32, 36, 16, dw[2])            # tier 2 roof
    c.hline(32, 36, 18, dw[2])            # tier 3 roof
    c.fill_rect(33, 15, 35, 19, dw[3])
    c.set(34, 17, og[5])                  # warm lantern glow
    # Verdant Kyoto hillside & golden bamboo accent (y=19..20)
    c.hline(25, 40, 19, fl[5])
    c.hline(25, 40, 20, gr[3])
    # Crisp White Backlit Bottom Campaign Footer Banner (y=21..24)
    c.fill_rect(25, 21, 40, 24, wh[6])
    c.hline(26, 34, 22, ku[0])
    c.hline(26, 32, 23, pk[3])
    c.fill_rect(36, 22, 39, 23, og[4])    # orange express pass seal

    # Bottom stainless baseboard trim (y=28..29)
    c.hline(3, 44, 28, st[4])
    c.hline(2, 45, 29, st[0])

    c.save("jp-j15-subway-vent-bl")


# ==============================================================================
# 7. jp-j15-station-locker-s (3x3 = 48x48, Class A)
#    Retro beige-and-orange Japanese station mechanical key-and-coin locker
#    bank with numbered metal doors and hanging keys.
# ==============================================================================
def gen_station_locker_s() -> None:
    c = Canvas(48, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    cr, kn, ch, og, yw, rd, bl, asph = (
        P["cream"], P["kinari"], P["cha"], P["orange"], P["yellow"], P["red"], P["blue"], P["asphalt"]
    )

    # Ground contact shadow
    c.ground_shadow(4, 45, 45, 46, asph[1])

    # --- Class A 6px 3/4 Retro Enamel-Beige Sheet-Metal Cabinet Top (x=3..44, y=2..9) ---
    c.stroke_rect(3, 2, 44, 9, ch[1])
    c.fill_rect(4, 3, 43, 7, cr[4])
    c.hline(4, 42, 3, cr[6])
    c.vline(4, 3, 7, cr[6])
    c.hline(4, 43, 7, cr[3])
    # Spot-welded sheet-metal module seams across 3/4 cabinet top
    for sx in (16, 30):
        c.vline(sx, 3, 7, cr[2])
        c.vline(sx + 1, 3, 7, cr[5])
    # Crisp 1px bright cream-beige front lip (y=8) + 1px under-eave shadow (y=9)
    c.hline(4, 43, 8, cr[6])
    c.hline(4, 43, 9, ch[2])

    # --- Retro Showa Orange Header Fascia ('コインロッカー ¥300', x=3..44, y=10..13) ---
    c.stroke_rect(3, 10, 44, 13, ch[1])
    c.fill_rect(4, 11, 43, 12, og[4])
    c.hline(4, 42, 11, og[5])
    # Crisp cream-white Japanese 'コインロッカー' katakana pixel blocks & yellow coin badge
    for tx in (7, 8, 10, 12, 14, 15, 17, 19, 21, 22, 24, 26):
        c.set(tx, 11, wh[6])
        if tx % 3 == 0:
            c.set(tx, 12, cr[6])
    # Retro '300' yen badge on right of header (x=34..41, y=11..12)
    c.fill_rect(34, 11, 41, 12, wh[6])
    for px in (35, 37, 39):
        c.set(px, 11, og[3])
        c.set(px, 12, ch[1])

    # --- Main Locker Cabinet Body & 3x3 Mechanical Doors (x=3..44, y=14..45) ---
    c.stroke_rect(3, 14, 44, 45, ch[1])
    c.fill_rect(4, 14, 43, 42, og[3])  # retro orange painted structural mullions framing beige doors!

    # 3 Columns x 3 Rows = 9 Numbered Metal Locker Doors
    col_spans = [(5, 15), (18, 29), (32, 42)]
    row_spans = [(15, 22), (24, 31), (33, 41)]

    # Track which lockers have dangling keys vs occupied (no key + red flag)
    occupied = {(0, 1), (2, 0)}
    fob_colors = [rd[4], yw[5], bl[4], og[5], rd[4], yw[5], og[5], rd[4], yw[5]]

    door_num = 0
    for r_idx, (ry0, ry1) in enumerate(row_spans):
        for c_idx, (cx0, cx1) in enumerate(col_spans):
            door_num += 1
            # Bottom row has nostalgic two-tone warm orange-tan enamel doors; upper 2 rows warm retro beige!
            if r_idx < 2:
                d_main, d_hi, d_sh = cr[5], cr[6], cr[3]
            else:
                d_main, d_hi, d_sh = og[4], og[5], og[2]

            # Door panel fill & bevel
            c.fill_rect(cx0, ry0, cx1, ry1, d_main)
            c.hline(cx0, cx1 - 1, ry0, d_hi)
            c.vline(cx0, ry0, ry1 - 1, d_hi)
            c.hline(cx0, cx1, ry1, d_sh)

            # Numbered Aluminum/Orange Tag Plate at top-left of door (cx0+1..cx0+3, ry0+1..ry0+2)
            c.fill_rect(cx0 + 1, ry0 + 1, cx0 + 3, ry0 + 2, wh[6])
            c.set(cx0 + 1, ry0 + 1, ch[1])
            c.set(cx0 + 3, ry0 + 2, og[3] if r_idx < 2 else ch[1])

            # Stamped horizontal louver air slits on left half of metal door
            vent_c = cr[2] if r_idx < 2 else og[2]
            c.hline(cx0 + 1, cx0 + 5, ry0 + 4, vent_c)
            c.hline(cx0 + 1, cx0 + 5, ry0 + 6, vent_c)

            # Vertical Stainless Mechanical Coin-Slot & Cylinder-Lock Strip on right side of door (cx1-3..cx1-1)
            lx0 = cx1 - 3
            c.fill_rect(lx0, ry0 + 1, cx1 - 1, ry1 - 1, st[5])
            c.vline(lx0, ry0 + 1, ry1 - 1, cw[5])
            # Coin drop slot & recessed finger handle
            c.set(lx0 + 1, ry0 + 2, ku[1])  # 100-yen coin slot

            if (r_idx, c_idx) in occupied:
                # Occupied: red '使用中' indicator dot, empty keyhole (key taken by traveler!)
                c.set(lx0 + 1, ry0 + 3, rd[4])
                c.set(lx0 + 1, ry0 + 5, ku[0])
            else:
                # Vacant: gleaming hanging silver key + colorful plastic numbered key-fob tag!
                c.set(lx0 + 1, ry0 + 4, ku[0])       # lock cylinder
                c.set(lx0 + 1, ry0 + 5, wh[6])       # inserted silver key bow
                fob_c = fob_colors[(door_num - 1) % len(fob_colors)]
                c.fill_rect(lx0 + 1, ry0 + 6, lx0 + 2, ry0 + 7, fob_c)  # dangling key tag!
                c.set(lx0 + 1, ry0 + 6, wh[6] if fob_c != yw[5] else og[4])

    # Dark recessed steel plinth base (x=4..43, y=43..44)
    c.fill_rect(4, 43, 43, 44, st[1])
    c.hline(4, 43, 43, st[0])

    c.save("jp-j15-station-locker-s")


# ==============================================================================
# 8. jp-j15-station-water-f (2x3 = 32x48, Class A)
#    Classic Japanese station platform brushed-steel pedestal drinking fountain
#    with chrome push-button spout.
# ==============================================================================
def gen_station_water_f() -> None:
    c = Canvas(32, 48)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, bl, tl, asph = P["glass"], P["blue"], P["teal"], P["asphalt"]

    # Ground contact shadow around pedestal flange
    c.ground_shadow(7, 45, 26, 46, asph[1])

    # --- Rear Brushed-Steel Splash-Guard Collar & Blue '飲み水' Emblem (x=9..22, y=4..10) ---
    c.stroke_rect(9, 4, 22, 10, st[0])
    c.fill_rect(10, 5, 21, 9, st[5])
    c.hline(10, 20, 5, wh[6])
    # Classic Japanese station blue 'DRINKING WATER' water-droplet plaque (x=12..19, y=6..8)
    c.fill_rect(12, 6, 19, 8, bl[3])
    c.set(14, 7, wh[6])
    c.set(16, 7, gl[6])
    c.set(18, 7, wh[6])

    # --- Class A 8px 3/4 Elliptical Recessed Stainless-Steel Sink Basin (x=6..25, y=10..18) ---
    # Rounded elliptical outer rim silhouette (no flat 2px band — true 3/4 oval basin!)
    c.hline(9, 22, 10, st[0])
    c.hline(7, 24, 11, st[0])
    for by in range(12, 17):
        c.set(6, by, st[0])
        c.set(25, by, st[0])
    c.hline(7, 24, 17, st[0])
    c.hline(9, 22, 18, st[0])

    # Gleaming polished stainless outer rim ring
    c.hline(9, 22, 11, wh[6])
    c.hline(8, 23, 12, cw[5])
    for by in range(12, 17):
        c.set(7, by, wh[6] if by <= 14 else cw[5])
        c.set(24, by, st[4])
    c.hline(8, 23, 16, cw[5])
    c.hline(9, 22, 17, wh[6])  # bright front basin rim highlight!

    # Concave recessed inner stainless bowl & wet water sheen (x=9..22, y=12..16)
    c.fill_rect(9, 12, 22, 16, st[3])
    c.fill_rect(10, 13, 21, 15, st[4])
    c.hline(10, 21, 12, st[2])  # inner rear bowl wall shadow
    # Perforated central drain strainer & fresh water glint
    c.fill_rect(14, 14, 17, 15, st[2])
    c.set(15, 14, ku[1]); c.set(16, 15, ku[1])
    c.hline(11, 13, 14, gl[5])

    # --- Chrome Bubbler Spout Hood (right-rear x=19..22, y=9..13) & Glistening Water Arc ---
    c.fill_rect(20, 9, 22, 12, cw[5])
    c.set(20, 9, wh[6])
    c.vline(22, 9, 12, st[2])
    # Delicate sparkling arc of drinking water arching from spout into center drain!
    c.set(19, 10, wh[6])
    c.set(17, 10, gl[6])
    c.set(16, 11, wh[6])
    c.set(15, 12, gl[6])
    c.set(15, 13, gl[5])

    # --- Rounded Basin Apron & Chrome Front Push-Button Valve (x=7..24, y=18..22) ---
    c.fill_rect(8, 18, 23, 21, st[4])
    c.vline(7, 17, 20, st[0]); c.vline(24, 17, 20, st[0])
    c.vline(8, 18, 20, cw[5]); c.vline(23, 18, 20, st[2])
    c.hline(8, 23, 21, st[1])
    # Chrome Front Push-Button Housing (x=14..17, y=19..20)
    c.fill_rect(14, 19, 17, 20, st[2])
    c.fill_rect(15, 19, 16, 20, wh[6])

    # --- Brushed-Stainless Cylindrical Pedestal Column (x=9..22, y=22..41) ---
    c.vline(9, 22, 41, st[0])
    c.vline(22, 22, 41, st[0])
    # Cylindrical metallic shading ramp across x=10..21
    col_ramp = [st[4], cw[4], wh[6], cw[5], st[5], st[5], st[4], st[4], st[3], st[3], st[2], st[1]]
    for idx, px in enumerate(range(10, 22)):
        c.vline(px, 22, 41, col_ramp[idx])
    # Upper & middle horizontal stainless seam bands
    c.hline(10, 21, 22, st[2])
    c.hline(10, 21, 28, st[3])
    c.hline(10, 21, 29, cw[5])

    # Chilled-water compressor louver grille slots on lower pedestal front (x=12..19, y=32..38)
    for ly in (32, 34, 36, 38):
        c.hline(12, 19, ly, ku[1])
        c.hline(12, 19, ly + 1, st[4])

    # External stainless drain/supply pipe fitting hint on right side (x=22..23, y=35..41)
    c.vline(23, 35, 41, st[2])
    c.set(23, 35, st[4])

    # --- Flared Heavy Stainless Anchor Base Flange (x=7..24, y=42..45) ---
    c.stroke_rect(7, 42, 24, 45, st[0])
    c.hline(8, 23, 42, wh[6])
    c.fill_rect(8, 43, 23, 44, st[4])
    c.fill_rect(9, 43, 13, 44, cw[5])
    # Anchor bolts on base flange
    c.set(9, 44, st[1]); c.set(22, 44, st[1])

    c.save("jp-j15-station-water-f")


# ==============================================================================
# 9. jp-j15-station-trash-4 (4x2 = 64x32, Class B)
#    Modern Japanese train-station transparent clear-window security recycling
#    bins sorted for newspapers, cans, PET bottles and general trash.
# ==============================================================================
def gen_station_trash_4() -> None:
    c = Canvas(64, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    gl, bl, og, yw, gr, rd, cr, asph = (
        P["glass"], P["blue"], P["orange"], P["yellow"], P["green"], P["red"], P["cream"], P["asphalt"]
    )

    # Ground contact shadow beneath 4-bin bank
    c.ground_shadow(4, 29, 61, 30, asph[1])

    # 4 contiguous stainless security bins across x=3..59 (each 14px wide with shared 1px dividers:
    # Bin 1: 3..17, Bin 2: 17..31, Bin 3: 31..45, Bin 4: 45..59)
    bins = [
        (3, 17, "news", bl[4], bl[2]),     # 1. Newspapers / Magazines (Blue)
        (17, 31, "cans", og[4], og[2]),    # 2. Cans (Orange)
        (31, 45, "pet", gr[4], gr[2]),     # 3. PET Bottles (Green)
        (45, 59, "trash", rd[4], rd[2]),   # 4. General Trash (Red/Charcoal)
    ]

    # --- Class B 6px 3/4 Sloped/Flat Brushed-Steel Top Deck with Sorted Drop Apertures (x=3..59, y=3..9) ---
    c.stroke_rect(3, 3, 59, 10, st[0])
    c.fill_rect(4, 4, 58, 8, st[5])
    c.hline(4, 57, 4, cw[5])

    for bx0, bx1, kind, acc_hi, acc_dk in bins:
        if bx0 > 3:
            c.vline(bx0, 3, 9, st[2])
            c.vline(bx0 + 1, 4, 8, cw[5])

        # Color-coded drop-aperture rim & distinct authentic Japanese recycling hole shape on 3/4 top!
        if kind == "news":
            # Wide narrow newspaper mail slot (x=bx0+3..bx1-3, y=5..7)
            c.stroke_rect(bx0 + 3, 5, bx1 - 3, 7, acc_hi)
            c.hline(bx0 + 4, bx1 - 4, 6, ku[0])
        elif kind == "cans":
            # Twin circular can-drop holes
            for hx in (bx0 + 3, bx0 + 8):
                c.fill_rect(hx, 5, hx + 3, 7, acc_hi)
                c.fill_rect(hx + 1, 6, hx + 2, 6, ku[0])
        elif kind == "pet":
            # Single centered round PET-bottle hole
            c.fill_rect(bx0 + 5, 5, bx0 + 9, 7, acc_hi)
            c.fill_rect(bx0 + 6, 5, bx0 + 8, 7, ku[0])
            c.set(bx0 + 5, 5, st[5]); c.set(bx0 + 9, 5, st[5])
        else:
            # Wide rectangular general-trash drop opening
            c.stroke_rect(bx0 + 3, 5, bx1 - 3, 7, acc_hi)
            c.fill_rect(bx0 + 4, 6, bx1 - 4, 7, ku[0])

    # Crisp 1px bright stainless front lip (y=9) + 1px under-lid shadow seam (y=10)
    c.hline(4, 58, 9, wh[6])
    c.hline(4, 58, 10, st[1])

    # --- Main Stainless Security Bin Front Body & Transparent Clear Windows (x=3..59, y=11..28) ---
    c.stroke_rect(3, 11, 59, 28, st[0])
    c.fill_rect(4, 11, 58, 27, st[4])

    for bx0, bx1, kind, acc_hi, acc_dk in bins:
        if bx0 > 3:
            c.vline(bx0, 11, 28, st[0])
        # Brushed-steel vertical stiles left & right of each bin unit
        c.vline(bx0 + 1, 11, 26, cw[5])
        c.vline(bx1 - 1, 11, 26, st[3])

        # Color-coded Sorting Category Header Label Band (bx0+2..bx1-2, y=11..13)
        c.fill_rect(bx0 + 2, 11, bx1 - 2, 13, acc_hi)
        c.hline(bx0 + 2, bx1 - 2, 13, acc_dk)
        # Tiny white pictogram & text ticks on sorting label
        c.fill_rect(bx0 + 3, 11, bx0 + 4, 12, wh[6])
        c.hline(bx0 + 6, bx1 - 3, 12, wh[6])

        # Transparent Anti-Terror Polycarbonate Front Security Window (wx0..wx1, y=15..25)
        wx0, wx1 = bx0 + 2, bx1 - 2
        c.stroke_rect(wx0, 14, wx1, 25, st[2])
        # Visible translucent clear vinyl liner bag & bright interior back-plate inside window!
        c.fill_rect(wx0 + 1, 15, wx1 - 1, 24, cw[4])
        c.hline(wx0 + 1, wx1 - 1, 15, wh[5])   # folded clear vinyl bag rim at top!
        c.fill_rect(wx0 + 2, 16, wx1 - 2, 23, gl[6])

        # Neat sorted recyclable contents visible at bottom of transparent bag (y=21..23)
        if kind == "news":
            # Folded newspapers & magazine spine
            c.fill_rect(wx0 + 2, 21, wx0 + 5, 23, wh[6])
            c.hline(wx0 + 2, wx0 + 5, 22, cw[3])
            c.fill_rect(wx0 + 6, 22, wx1 - 2, 23, bl[4])
        elif kind == "cans":
            # Colorful aluminum drink cans
            c.fill_rect(wx0 + 2, 22, wx0 + 3, 23, og[4])
            c.fill_rect(wx0 + 5, 21, wx0 + 6, 23, st[6])
            c.fill_rect(wx0 + 7, 22, wx1 - 2, 23, yw[5])
        elif kind == "pet":
            # Clear sky-blue & green-capped PET bottles
            c.fill_rect(wx0 + 2, 21, wx0 + 4, 23, gl[5])
            c.set(wx0 + 3, 20, gr[4])
            c.fill_rect(wx0 + 6, 21, wx0 + 8, 23, wh[6])
            c.set(wx0 + 7, 21, bl[4])
        else:
            # Paper coffee cup & wrapper
            c.fill_rect(wx0 + 2, 21, wx0 + 4, 23, cr[5])
            c.hline(wx0 + 2, wx0 + 4, 21, wh[6])
            c.fill_rect(wx0 + 6, 22, wx1 - 2, 23, cw[3])

        # Crisp diagonal polycarbonate window reflection streak across front
        c.set(wx0 + 2, 17, wh[6])
        c.set(wx0 + 3, 18, wh[6])
        c.set(wx0 + 4, 19, wh[5])

    # Recessed dark-steel plinth kick-base & leveling feet (y=27..28)
    c.hline(4, 58, 27, st[2])
    c.hline(3, 59, 28, st[0])
    for fx in (5, 16, 30, 44, 57):
        c.set(fx, 29, ku[1])

    c.save("jp-j15-station-trash-4")


# ==============================================================================
# 10. jp-j15-guide-arrow-fl (4x1 = 64x16, Class C)
#     Walkable ground decal of vibrant color-coded Japanese station floor
#     directional transfer stripes and painted arrows.
# ==============================================================================
def gen_guide_arrow_fl() -> None:
    c = Canvas(64, 16)
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    ln, pv = P["lane"], P["pavement"]
    og, gr, bl = P["orange"], P["green"], P["blue"]

    # Walkable low-profile vinyl floor-decal mat beveled cleanly onto concourse tiles (x=1..62, y=1..14)
    c.fill_rect(2, 1, 61, 14, pv[3])
    c.fill_rect(1, 2, 62, 13, ln[3])
    # 1px top-left adhesive vinyl highlight edge & bottom-right thin floor contact edge
    c.hline(2, 61, 1, ln[5])
    c.hline(2, 61, 14, pv[1])
    c.vline(1, 2, 13, ln[4])
    c.vline(62, 2, 13, pv[1])

    # --- Three Vibrant Color-Coded Tokyo Station Concourse Floor Transfer Ribbons ---
    # 1) Top Ribbon (y=2..5, 4px tall): Ginza / Chuo Line Vibrant Orange
    c.fill_rect(2, 2, 61, 5, og[4])
    c.hline(2, 61, 2, og[5])
    c.hline(2, 61, 5, og[3])

    # 2) Middle Ribbon (y=6..9, 4px tall): Yamanote / Chiyoda Line Emerald Green
    c.fill_rect(2, 6, 61, 9, gr[4])
    c.hline(2, 61, 6, gr[5])
    c.hline(2, 61, 9, gr[3])

    # 3) Bottom Ribbon (y=10..13, 4px tall): Tozai / Keihin-Tohoku Sky Blue
    c.fill_rect(2, 10, 61, 13, bl[4])
    c.hline(2, 61, 10, bl[5])
    c.hline(2, 61, 13, bl[3])

    # Subtle 16px concourse floor tile seam hairlines under the bonded floor vinyl (x=16, 32, 48)
    for gx in (16, 32, 48):
        c.vline(gx, 2, 5, og[3])
        c.vline(gx, 6, 9, gr[3])
        c.vline(gx, 10, 13, bl[3])

    # Left Line-Code Pill Badges on each stripe (x=4..8)
    for ry, ring_c in ((2, og[4]), (6, gr[4]), (10, bl[4])):
        c.fill_rect(4, ry, 7, ry + 3, wh[6])
        c.fill_rect(5, ry + 1, 6, ry + 2, ring_c)

    # Crisp Painted White Directional Arrows ('→') staggered smoothly along all 3 transfer ribbons!
    def draw_floor_arrow_r(ax: int, ay: int) -> None:
        """Draw a crisp 7x4 rightward painted white arrow inside a 4px ribbon (ay..ay+3)."""
        c.hline(ax, ax + 5, ay + 1, wh[6])
        c.hline(ax, ax + 5, ay + 2, wh[6])
        c.set(ax + 4, ay, wh[6])
        c.set(ax + 6, ay + 1, wh[6])
        c.set(ax + 6, ay + 2, wh[6])
        c.set(ax + 4, ay + 3, wh[6])

    # Orange stripe arrows (y=2..5)
    draw_floor_arrow_r(18, 2)
    draw_floor_arrow_r(44, 2)
    # Distance "50m" tick marks between orange arrows
    for tx in (34, 36, 38):
        c.vline(tx, 3, 4, wh[5])

    # Green stripe arrows (y=6..9)
    draw_floor_arrow_r(11, 6)
    draw_floor_arrow_r(30, 6)
    draw_floor_arrow_r(52, 6)

    # Blue stripe arrows (y=10..13)
    draw_floor_arrow_r(21, 10)
    draw_floor_arrow_r(46, 10)
    for tx in (12, 14, 36, 38):
        c.vline(tx, 11, 12, cw[5])

    c.save("jp-j15-guide-arrow-fl")


# ==============================================================================
# QA 4x Sheet Builder (with 1x corner thumbnails & labels)
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j15-subway-exit-arch", 4, 3, "A"),
    ("jp-j15-escalator-up", 3, 3, "A"),
    ("jp-j15-station-elev-dr", 3, 3, "A"),
    ("jp-j15-transfer-sign-h", 4, 2, "A"),
    ("jp-j15-pillar-exit-map", 2, 3, "A"),
    ("jp-j15-subway-vent-bl", 3, 2, "B"),
    ("jp-j15-station-locker-s", 3, 3, "A"),
    ("jp-j15-station-water-f", 2, 3, "A"),
    ("jp-j15-station-trash-4", 4, 2, "B"),
    ("jp-j15-guide-arrow-fl", 4, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 312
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
        "J15 Train Station Interior - Batch j15_b07 Subway, Escalator, Transfer Corridor & Exits (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (216 - up.height) // 2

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
    gen_subway_exit_arch()
    gen_escalator_up()
    gen_station_elev_dr()
    gen_transfer_sign_h()
    gen_pillar_exit_map()
    gen_subway_vent_bl()
    gen_station_locker_s()
    gen_station_water_f()
    gen_station_trash_4()
    gen_guide_arrow_fl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
