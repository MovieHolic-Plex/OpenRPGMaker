#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J15 Japanese Train Station Interior — Batch j15_b08
(역 앞 광장·로터리·자전거주차장·안내소 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned Japanese station-front plaza & rotary props)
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

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j15-station-arch-f", 4, 3, "A"),
    ("jp-j15-station-plaza-m", 3, 3, "A"),
    ("jp-j15-taxi-stand-pole", 3, 3, "A"),
    ("jp-j15-bus-rotary-stop", 4, 3, "A"),
    ("jp-j15-bike-parking-2t", 4, 3, "A"),
    ("jp-j15-tourist-info-bt", 4, 3, "A"),
    ("jp-j15-station-smoke-a", 4, 3, "A"),
    ("jp-j15-station-flower-b", 4, 2, "B"),
    ("jp-j15-station-map-ksk", 3, 3, "A"),
    ("jp-j15-crosswalk-st-d", 4, 2, "C"),
]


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
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Crisp 3x5 & 4x5 Pixel Font Helper for Plaza Signage
# ---------------------------------------------------------------------------
GLYPHS_5H: dict[str, list[str]] = {
    "A": [".##.", "#..#", "####", "#..#", "#..#"],
    "B": ["###.", "#..#", "###.", "#..#", "###."],
    "E": ["###", "#..", "###", "#..", "###"],
    "F": ["###", "#..", "###", "#..", "#.."],
    "G": [".###", "#...", "#.##", "#..#", ".###"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "K": ["#..#", "#.#.", "##..", "#.#.", "#..#"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
    "O": [".##.", "#..#", "#..#", "#..#", ".##."],
    "P": ["###.", "#..#", "###.", "#...", "#..."],
    "R": ["###.", "#..#", "###.", "#.#.", "#..#"],
    "S": [".###", "#...", ".##.", "...#", "###."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#..#", "#..#", "#..#", "#..#", ".##."],
    "X": ["#..#", ".##.", ".##.", "#..#", "#..#"],
    "?": [".##.", "...#", "..#.", "....", "..#."],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
}


def draw_text_5h(cv: Canvas, x: int, y: int, text: str, fg: RGBA, shadow: RGBA | None = None, spacing: int = 1) -> int:
    cx = x
    for ch in text:
        if ch == " ":
            cx += 2
            continue
        rows = GLYPHS_5H.get(ch)
        if not rows:
            cx += 3
            continue
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == "#":
                    if shadow is not None:
                        cv.set(cx + rx + 1, y + ry, shadow)
                    cv.set(cx + rx, y + ry, fg)
        cx += gw + spacing
    return cx


def draw_round_clock(
    cv: Canvas,
    cx: int,
    cy: int,
    bezel_dark: RGBA,
    bezel_lit: RGBA,
    face_lit: RGBA,
    face_shade: RGBA,
    hand_c: RGBA,
    pin_c: RGBA,
) -> None:
    """Draw a razor-sharp symmetrical 9x9 pixel railway analog clock centered at (cx, cy)."""
    # Exact 9x9 circular pixel spans per dy in -4..+4
    outer_spans = {4: 2, 3: 3, 2: 4, 1: 4, 0: 4, -1: 4, -2: 4, -3: 3, -4: 2}
    inner_spans = {3: 1, 2: 2, 1: 3, 0: 3, -1: 3, -2: 2, -3: 1}

    for dy, hw in outer_spans.items():
        for dx in range(-hw, hw + 1):
            is_lit = (dx + dy) <= -1
            cv.set(cx + dx, cy + dy, bezel_lit if is_lit else bezel_dark)

    for dy, hw in inner_spans.items():
        for dx in range(-hw, hw + 1):
            c = face_shade if dy == -3 else face_lit
            cv.set(cx + dx, cy + dy, c)

    # Crisp 10:10 railway clock hands
    cv.set(cx - 1, cy - 1, hand_c)
    cv.set(cx - 2, cy - 1, hand_c)  # hour hand (~10)
    cv.set(cx + 1, cy - 1, hand_c)
    cv.set(cx + 2, cy - 2, hand_c)  # minute hand (~2)
    cv.set(cx, cy, pin_c)


# ---------------------------------------------------------------------------
# 1. jp-j15-station-arch-f (4x3 = 64x48, Class A)
# Welcoming mid-size Japanese neighborhood train-station front facade arch
# with tiled columns, illuminated 'STATION' canopy and round clock.
# Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_station_arch_f() -> None:
    cv = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    ib = P["ibushi"]
    kw = P["kawara"]
    wh = P["white"]
    cwh = P["coolwhite"]
    crm = P["cream"]
    kn = P["kinari"]
    br = P["brick"]
    ak = P["aka"]
    st = P["stone"]
    gr = P["green"]
    nv = P["navy"]
    yl = P["yellow"]
    rd = P["red"]
    asph = P["asphalt"]

    # Ground cast shadows strictly under left & right columns (leaving x=17..46 completely open!)
    cv.fill_rect(14, 44, 17, 46, asph[1])
    cv.hline(4, 16, 46, asph[1])
    cv.fill_rect(60, 43, 62, 46, asph[1])
    cv.hline(49, 61, 46, asph[1])

    # Helper to draw each tiled architectural station portal column
    def draw_tiled_column(x0: int, x1: int, is_left: bool) -> None:
        # Column body (y=20..40): warm Japanese terracotta & cream ceramic wall tiles
        cv.stroke_rect(x0, 20, x1, 45, br[0])
        for y in range(21, 40):
            # Eave shadow directly below canopy soffit (y=21..22)
            if y <= 22:
                for x in range(x0 + 1, x1):
                    cv.set(x, y, br[1] if y == 21 else br[2])
                continue
            row_band = (y - 23) % 3 == 2
            cream_course = y in (26, 27)
            for x in range(x0 + 1, x1):
                mortar_v = ((x - x0 + ((y // 3) % 2) * 2) % 4) == 0
                if cream_course:
                    c = kn[2] if mortar_v else (crm[5] if x < x1 - 2 else crm[3])
                elif row_band or mortar_v:
                    c = br[2] if x < x1 - 2 else br[1]
                else:
                    if x == x0 + 1:
                        c = ak[6]
                    elif x >= x1 - 2:
                        c = br[3]
                    else:
                        c = ak[5] if ((x + y) % 5 != 0) else br[5]
                cv.set(x, y, c)

        # Dressed granite plinth base at bottom of column (x0-1..x1+1 cropped inside portal, y=40..45)
        px0 = x0 - 1 if is_left else x0
        px1 = x1 if is_left else x1 + 1
        cv.stroke_rect(px0, 39, px1, 45, st[0])
        cv.hline(px0 + 1, px1 - 1, 40, st[6])  # 3/4 granite ledge top lip
        cv.hline(px0 + 1, px1 - 1, 41, st[4])
        cv.fill_rect(px0 + 1, 42, px1 - 1, 44, st[3])
        cv.vline(px0 + 1, 40, 44, st[5])
        cv.vline(px1 - 1, 41, 44, st[2])
        cv.vline(px0 + (px1 - px0) // 2, 42, 44, st[2])  # ashlar joint

        # Column signage details: left column has framed train timetable, right has JR/IC line plaque
        if is_left:
            cv.stroke_rect(x0 + 3, 29, x1 - 3, 37, sl[1])
            cv.fill_rect(x0 + 4, 30, x1 - 4, 36, wh[6])
            cv.hline(x0 + 4, x1 - 4, 30, gr[3])
            cv.hline(x0 + 4, x1 - 4, 32, nv[3])
            cv.hline(x0 + 4, x1 - 5, 34, sl[4])
        else:
            cv.stroke_rect(x0 + 3, 29, x1 - 3, 36, sl[1])
            cv.fill_rect(x0 + 4, 30, x1 - 4, 35, gr[3])
            cv.fill_rect(x0 + 5, 31, x1 - 5, 33, wh[6])
            cv.set(x0 + 6, 32, gr[2])

    draw_tiled_column(3, 15, is_left=True)
    draw_tiled_column(48, 60, is_left=False)

    # Inner recessed archway cheek trim flanking the open walkthrough (x=16 & x=47, y=21..44)
    cv.vline(16, 21, 44, kr[1])
    cv.vline(47, 21, 44, kr[0])

    # Overhead Canopy Structure (x=1..62, y=3..22) — Class A 8px 3/4 horizontal roof deck!
    cv.stroke_rect(1, 3, 62, 22, kr[0])

    # 3/4 Flat Canopy Roof Deck (y=4..10) with perimeter steel coping & standing-seam roof bays
    cv.fill_rect(2, 4, 61, 10, ib[4])
    cv.hline(2, 61, 4, sl[5])   # far north parapet highlight
    cv.vline(2, 4, 10, sl[5])   # west parapet highlight
    cv.vline(61, 4, 10, ib[2])  # east parapet shade
    # Recessed roof slab (x=4..59, y=5..9) with standing-seam metal ribs & drainage channel
    cv.fill_rect(4, 5, 59, 9, kw[4])
    cv.hline(4, 59, 5, kw[3])
    cv.hline(4, 59, 9, kw[6])
    for rx in range(6, 59, 4):
        cv.vline(rx, 5, 8, kw[5])
        cv.vline(rx + 1, 5, 8, kw[3])
    # Two slim skylight strips on left & right wings of canopy roof
    for sx0, sx1 in ((7, 21), (42, 56)):
        cv.stroke_rect(sx0, 6, sx1, 8, ib[2])
        cv.hline(sx0 + 1, sx1 - 1, 7, cwh[4])
        cv.hline(sx0 + 2, sx0 + 6, 7, wh[6])

    # 1px crisp front roof coping lip (y=11)
    cv.hline(2, 61, 11, sl[6])

    # Illuminated Front Canopy Fascia (y=12..20)
    cv.fill_rect(2, 12, 61, 20, gr[2])
    cv.hline(2, 61, 12, gr[4])  # lit green upper trim
    cv.hline(2, 61, 20, gr[1])  # lower fascia trim

    # Left & right commuter line badge boxes on fascia
    for bx in (4, 54):
        cv.fill_rect(bx, 14, bx + 5, 18, wh[6])
        cv.fill_rect(bx + 1, 15, bx + 4, 17, gr[3])
        cv.hline(bx + 1, bx + 4, 15, gr[5])

    # Illuminated backlit white 'STATION' signboard (x=11..52, y=13..19 -> 7px tall with 1px top/bot margin!)
    cv.stroke_rect(11, 12, 52, 20, sl[2])
    cv.fill_rect(12, 13, 51, 19, wh[6])
    cv.hline(12, 51, 13, crm[6])
    # Center 'STATION' text (x=16..47, y=14..18 -> crisp 5px tall letters surrounded by pure white!)
    draw_text_5h(cv, 16, 14, "STATION", nv[1], spacing=1)

    # Under-canopy soffit shadow & warm welcoming entrance downlights (y=21..22)
    cv.hline(2, 61, 21, kr[1])
    cv.hline(16, 47, 22, kr[0])
    # Warm glowing recessed LED downlights over entrance walkthrough
    for lx in (20, 28, 35, 43):
        cv.hline(lx, lx + 2, 21, yl[5])
        cv.set(lx + 1, 21, wh[6])
        cv.hline(lx, lx + 2, 22, yl[3])

    # Central Raised Clock Pediment Turret crowning the canopy roof (x=24..39, y=0..12)
    cv.stroke_rect(24, 0, 39, 12, kr[0])
    # 3px 3/4 slate turret cap top (y=1..2) + bright cornice lip (y=3)
    cv.fill_rect(25, 1, 38, 2, kw[5])
    cv.hline(25, 38, 1, kw[6])
    cv.hline(25, 38, 3, sl[6])
    # Front face of clock housing (y=4..11)
    cv.fill_rect(25, 4, 38, 11, crm[4])
    cv.vline(25, 4, 11, crm[5])
    cv.vline(38, 4, 11, crm[2])
    # Crisp 9x9 round station clock centered at (32, 8) -> y=4..12
    draw_round_clock(
        cv,
        cx=32,
        cy=8,
        bezel_dark=nv[0],
        bezel_lit=nv[3],
        face_lit=wh[6],
        face_shade=cwh[3],
        hand_c=nv[0],
        pin_c=rd[3],
    )

    cv.save("jp-j15-station-arch-f")


# ---------------------------------------------------------------------------
# 2. jp-j15-station-plaza-m (3x3 = 48x48, Class A)
# Iconic Japanese station-front plaza meeting-spot bronze-and-stone clock
# monument perched on a stepped planter pedestal.
# ---------------------------------------------------------------------------
def gen_station_plaza_m() -> None:
    cv = Canvas(48, 48)
    st = P["stone"]
    cn = P["concrete"]
    sl_s = P["soil"]
    fl = P["foliage"]
    ch = P["cha"]
    dw = P["darkwood"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    pk = P["pink"]
    crm = P["cream"]
    wh = P["white"]
    kr = P["kuro"]
    asph = P["asphalt"]

    # Bottom-right opaque ground cast shadow
    cv.fill_rect(10, 45, 44, 46, asph[1])
    cv.fill_rect(41, 36, 45, 45, asph[1])
    cv.fill_rect(43, 38, 46, 44, asph[2])

    # Outer Stepped Granite Planter Pedestal (x=5..42, y=31..45) — Class A 7px 3/4 top!
    cv.stroke_rect(5, 31, 42, 45, st[0])
    # 7px 3/4 granite coping & planter bed top plane (y=32..37)
    cv.fill_rect(6, 32, 41, 37, st[4])
    cv.hline(6, 41, 32, st[5])
    cv.vline(6, 32, 37, st[5])
    cv.vline(41, 32, 37, st[3])

    # Inner dark soil bed inside granite rim (x=8..39, y=33..36)
    cv.fill_rect(8, 33, 39, 36, sl_s[1])

    # Lush trimmed boxwood hedge & plaza flowers framing left & right of inner stone plinth
    for side_x0, side_x1 in ((8, 14), (33, 39)):
        for y in range(31, 37):
            for x in range(side_x0, side_x1 + 1):
                if y == 31 and x in (side_x0, side_x1):
                    continue
                h = (x * 3 + y * 5) % 7
                c = fl[4] if y <= 33 else (fl[3] if h < 4 else fl[2])
                if y == 32 and h in (1, 5):
                    c = fl[5]
                cv.set(x, y, c)
    # Bright cheerful plaza flower dots (red, yellow, pink blooms) in planter bed
    for fx, fy, fc in (
        (9, 32, rd[4]),
        (12, 34, yl[4]),
        (10, 35, pk[4]),
        (13, 32, yl[5]),
        (35, 32, yl[4]),
        (38, 33, rd[4]),
        (34, 35, pk[4]),
        (37, 35, yl[5]),
    ):
        cv.set(fx, fy, fc)
        cv.set(fx + 1, fy, fc)

    # 1px bright front granite coping lip (y=38) + 1px overhang shadow (y=39)
    cv.hline(6, 41, 38, st[6])
    cv.hline(6, 41, 39, st[1])

    # Dressed ashlar granite front pedestal wall (y=40..44)
    cv.fill_rect(6, 40, 41, 44, st[3])
    cv.vline(6, 40, 44, st[4])
    cv.vline(41, 40, 44, st[2])
    cv.hline(6, 41, 42, st[2])  # horizontal stone course seam
    for jx in (13, 24, 34):
        cv.vline(jx, 40, 41, st[2])
    for jx in (10, 18, 30, 37):
        cv.vline(jx, 43, 44, st[2])

    # Commemorative bronze meeting-spot plaque on front granite face (x=19..28, y=41..43)
    cv.stroke_rect(19, 41, 28, 43, dw[1])
    cv.fill_rect(20, 42, 27, 42, ch[5])
    cv.set(21, 42, yl[4])
    cv.set(24, 42, yl[4])

    # Inner Second Stepped Stone Plinth (x=14..33, y=25..35) — 5px 3/4 top face!
    cv.stroke_rect(14, 25, 33, 35, st[0])
    cv.fill_rect(15, 26, 32, 29, cn[5])
    cv.hline(15, 32, 26, cn[6])
    cv.vline(15, 26, 29, cn[6])
    cv.hline(15, 32, 30, st[6])  # bright front lip
    cv.hline(15, 32, 31, st[1])  # shadow
    cv.fill_rect(15, 32, 32, 34, st[4])
    cv.vline(23, 32, 34, st[2])

    # Bronze base molding plate resting on upper stone plinth (x=16..31, y=25..28)
    cv.stroke_rect(16, 25, 31, 28, dw[0])
    cv.hline(17, 30, 26, ch[5])
    cv.hline(17, 30, 27, ch[3])

    # Twin Sculpted Bronze Monument Pillars with Central Carillon Bell Arch (x=17..30, y=15..25)
    # Left bronze pillar (x=17..20) & Right bronze pillar (x=27..30)
    for px in (17, 27):
        cv.vline(px, 15, 25, dw[0])
        cv.vline(px + 1, 15, 25, ch[5])
        cv.vline(px + 2, 15, 25, ch[3] if px == 17 else tl[2])  # subtle verdigris patina
        cv.vline(px + 3, 15, 25, dw[1])
    # Central open arch void with golden-bronze station chime bell (x=21..26, y=16..24)
    cv.hline(21, 26, 16, dw[0])
    cv.fill_rect(22, 18, 25, 21, yl[3])
    cv.hline(23, 24, 17, yl[4])
    cv.hline(21, 26, 21, yl[4])
    cv.set(23, 19, yl[5])
    cv.set(23, 22, ch[2])  # bell clapper

    # Ornate 4-Faced Bronze Clock Lantern Housing (x=14..33, y=4..16)
    cv.stroke_rect(14, 5, 33, 16, dw[0])
    # 4px 3/4 stepped patinated bronze & verdigris roof cap (y=4..7)
    cv.stroke_rect(15, 4, 32, 7, dw[0])
    cv.fill_rect(16, 5, 31, 6, tl[3])
    cv.hline(16, 31, 5, tl[4])   # lit verdigris copper top
    cv.hline(15, 32, 7, ch[5])   # bronze cornice lip
    cv.hline(15, 32, 8, dw[1])   # eave shadow

    # Sculpted Bronze Peace-Bird / Spire Finial perched atop clock monument (x=21..26, y=1..4)
    cv.vline(23, 1, 4, ch[4])
    cv.vline(24, 2, 4, ch[2])
    cv.hline(21, 22, 2, yl[4])   # raised left wing catching sunlight
    cv.hline(25, 26, 2, ch[5])   # right wing
    cv.set(23, 1, yl[5])         # gleaming finial crest

    # Bronze clock body (y=9..15)
    cv.fill_rect(15, 9, 32, 15, ch[3])
    cv.vline(15, 9, 15, ch[4])
    cv.vline(32, 9, 15, ch[1])
    # Decorative corner brass studs
    for sx, sy in ((16, 9), (31, 9), (16, 15), (31, 15)):
        cv.set(sx, sy, yl[4])

    # Crisp Iconic 9x9 Station Meeting-Spot Clock Face (cx=24, cy=12)
    draw_round_clock(
        cv,
        cx=24,
        cy=12,
        bezel_dark=ch[1],
        bezel_lit=yl[4],
        face_lit=crm[6],
        face_shade=crm[4],
        hand_c=kr[0],
        pin_c=rd[3],
    )
    # Extra crisp white highlight on dial
    cv.set(22, 10, wh[6])

    cv.save("jp-j15-station-plaza-m")


# ---------------------------------------------------------------------------
# 3. jp-j15-taxi-stand-pole (3x3 = 48x48, Class A)
# Blue-and-white Japanese station rotary taxi-stand overhead canopy sign
# beside stainless queue guide rails.
# ---------------------------------------------------------------------------
def gen_taxi_stand_pole() -> None:
    cv = Canvas(48, 48)
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cwh = P["coolwhite"]
    sl = P["steel"]
    cn = P["concrete"]
    kr = P["kuro"]
    yl = P["yellow"]
    orng = P["orange"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Ground rotary island curb & yellow tactile boarding strip (x=4..44, y=37..45)
    cv.fill_rect(4, 38, 44, 44, pv[3])
    cv.hline(4, 44, 38, pv[4])
    cv.hline(4, 44, 44, pv[5])   # front curb lip
    cv.hline(4, 44, 45, asph[1])  # curb drop shadow
    cv.fill_rect(42, 39, 45, 45, asph[1])
    # Yellow tactile guide strip along rotary boarding edge (x=15..42, y=42..43)
    for x in range(15, 43):
        cv.set(x, 42, yl[4] if x % 3 != 0 else yl[3])
        cv.set(x, 43, yl[3] if x % 3 != 0 else yl[2])

    # Twin Canopy Support Posts (left x=6..8, right x=23..25, y=18..41)
    for px in (6, 23):
        # Concrete/steel anchor collar with 3px 3/4 cap (y=38..42)
        cv.stroke_rect(px - 1, 38, px + 3, 42, sl[0])
        cv.hline(px, px + 2, 39, cn[5])
        cv.hline(px, px + 2, 40, cn[6])
        cv.hline(px, px + 2, 41, cn[2])
        # Brushed steel vertical post
        cv.vline(px, 18, 38, sl[1])
        cv.vline(px + 1, 18, 38, sl[5])
        cv.vline(px + 2, 18, 38, sl[3])

    # Mid-post Blue-and-White Taxi Fare & Rotary Rules Signboard on left post (x=5..15, y=22..32)
    cv.stroke_rect(5, 22, 15, 32, nv[0])
    cv.fill_rect(6, 23, 14, 25, bl[3])   # blue header
    cv.hline(7, 13, 24, wh[6])
    cv.fill_rect(6, 26, 14, 31, wh[6])   # white fare schedule table
    cv.hline(7, 13, 27, bl[4])
    cv.hline(7, 12, 29, sl[4])
    cv.set(13, 29, orng[4])

    # Back Row Stainless-Steel Queue Guide Rail (x=18..42, y=24..38) — 3/4 depth behind front rail!
    for rx in (19, 30, 41):
        # Base flange disc on pavement
        cv.hline(rx - 1, rx + 2, 37, sl[2])
        cv.hline(rx - 1, rx + 2, 38, asph[2])
        cv.vline(rx, 25, 37, sl[3])
        cv.vline(rx + 1, 25, 37, sl[1])
    # Top & mid horizontal stainless bars (back rail)
    cv.hline(19, 42, 24, sl[4])
    cv.hline(19, 42, 25, sl[2])
    cv.hline(19, 42, 30, sl[3])

    # Overhead Blue-and-White Taxi-Stand Canopy & Illuminated Sign (x=2..29, y=2..18) — Class A!
    cv.stroke_rect(2, 2, 29, 17, nv[0])
    # 6px deep 3/4 arched/ribbed blue-and-white roof canopy plane (y=3..8)
    for y in range(3, 9):
        for x in range(3, 29):
            rib = ((x - 3) % 5) == 0
            stripe_wh = ((x - 3) // 5) % 2 == 1
            if rib:
                c = sl[4] if y < 7 else sl[5]
            elif stripe_wh:
                c = cwh[5] if y <= 5 else wh[6]
            else:
                c = bl[4] if y <= 5 else bl[5]
            cv.set(x, y, c)
    cv.hline(3, 28, 3, wh[6])     # crisp top-north edge highlight
    cv.hline(3, 28, 9, cwh[5])    # 1px front aluminum canopy drip lip

    # Illuminated Blue-and-White 'TAXI' Fascia Lightbox (x=3..28, y=10..16)
    cv.fill_rect(3, 10, 28, 16, bl[2])
    cv.hline(3, 28, 10, bl[4])
    # Classic Japanese Taxi Yellow Roof-Lantern Emblem on left (x=4..8, y=11..15)
    cv.fill_rect(5, 12, 7, 14, yl[4])
    cv.set(6, 11, yl[5])
    cv.hline(4, 8, 14, orng[4])
    cv.set(6, 13, wh[6])
    # Crisp glowing white pixel lettering 'TAXI' (x=10..27, y=11..15)
    draw_text_5h(cv, 10, 11, "TAXI", wh[6], shadow=nv[0], spacing=1)
    # Eave shadow below sign box (y=18)
    cv.hline(4, 27, 18, kr[1])

    # Foreground Row Stainless-Steel Queue Guide Rail (x=14..44, y=29..43)
    # Cast shadow on island floor
    cv.hline(15, 44, 43, asph[2])
    for rx in (15, 29, 42):
        cv.hline(rx - 1, rx + 2, 42, sl[4])
        cv.vline(rx, 30, 42, sl[5])
        cv.vline(rx + 1, 30, 42, sl[2])
    # Gleaming 3px cylindrical stainless top rail (y=29..31) + mid rail (y=35..36)
    cv.hline(15, 43, 29, sl[6])
    cv.hline(15, 43, 30, sl[4])
    cv.hline(15, 43, 31, sl[1])
    cv.hline(15, 43, 35, sl[5])
    cv.hline(15, 43, 36, sl[2])

    # Blue-and-white '← TAXI QUEUE' directional plaque mounted on front rail (x=20..36, y=32..37)
    cv.stroke_rect(20, 32, 36, 37, nv[0])
    cv.fill_rect(21, 33, 35, 36, bl[3])
    # Crisp white left-pointing queue arrow '←' + mini person-free queue stripes
    cv.hline(23, 29, 34, wh[6])
    cv.hline(23, 29, 35, wh[6])
    cv.set(24, 33, wh[6])
    cv.set(24, 36, wh[6])
    cv.fill_rect(31, 34, 34, 35, yl[4])

    cv.save("jp-j15-taxi-stand-pole")


# ---------------------------------------------------------------------------
# 4. jp-j15-bus-rotary-stop (4x3 = 64x48, Class A)
# Modern glass-and-grey Japanese station plaza bus-terminal shelter with
# illuminated route timetable and seating bench. NO people.
# ---------------------------------------------------------------------------
def gen_bus_rotary_stop() -> None:
    cv = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    ib = P["ibushi"]
    gl = P["glass"]
    wh = P["white"]
    cwh = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    yl = P["yellow"]
    orng = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]
    cn = P["concrete"]
    asph = P["asphalt"]

    # Ground concrete platform pad under shelter (x=2..50, y=38..45) & shadows
    cv.fill_rect(4, 45, 52, 46, asph[1])
    cv.fill_rect(49, 39, 52, 45, asph[1])
    cv.stroke_rect(2, 38, 50, 45, pv[0])
    cv.fill_rect(3, 39, 49, 43, pv[3])
    cv.hline(3, 49, 39, pv[2])
    # Yellow tactile curb blocks along front boarding edge (y=44)
    for x in range(3, 50):
        cv.set(x, 44, yl[4] if (x % 3 != 0) else pv[4])

    # Main Shelter Frame & 10px Deep 3/4 Skylight Glass Roof (x=2..50, y=2..16) — Class A!
    cv.stroke_rect(2, 2, 50, 16, kr[0])
    # Outer metallic grey roof border (y=3..11)
    cv.fill_rect(3, 3, 49, 11, sl[4])
    cv.hline(3, 49, 3, sl[5])
    cv.vline(3, 3, 11, sl[5])
    cv.vline(49, 3, 11, sl[2])

    # 4 Smoked-Glass Skylight Roof Bays on the 3/4 horizontal roof plane (y=4..10)
    bay_ranges = [(5, 14), (16, 25), (27, 36), (38, 47)]
    for bx0, bx1 in bay_ranges:
        cv.stroke_rect(bx0, 4, bx1, 10, sl[2])
        for y in range(5, 10):
            for x in range(bx0 + 1, bx1):
                diag = (x - bx0) + (y - 5)
                if diag in (3, 4):
                    c = gl[6]
                elif diag in (2, 5):
                    c = gl[5]
                elif y == 5:
                    c = gl[3]
                else:
                    c = gl[4]
                cv.set(x, y, c)

    # 1px crisp front roof fascia lip (y=12)
    cv.hline(3, 49, 12, sl[6])

    # Front Bus-Bay Header Strip (y=13..15): blue/green transit band + bay '[1]' + 'BUS'
    cv.fill_rect(3, 13, 49, 15, bl[2])
    cv.hline(3, 49, 13, gr[4])
    # Yellow Bay Number '[1]' plaque on left (x=4..8, y=13..15)
    cv.fill_rect(4, 13, 8, 15, yl[4])
    cv.vline(6, 13, 15, kr[0])
    # White route ticks / mini BUS indicator across fascia
    for tx in (11, 12, 14, 15, 17, 19, 20, 22):
        cv.set(tx, 14, wh[6])
    cv.fill_rect(43, 13, 47, 15, orng[4])
    cv.set(45, 14, wh[6])

    # Shelter vertical steel posts & side glass windscreens (left x=3..5, right x=47..49, y=17..42)
    cv.fill_rect(3, 17, 5, 42, sl[2])
    cv.vline(4, 18, 41, gl[4])
    cv.vline(3, 17, 42, kr[0])
    cv.fill_rect(47, 17, 49, 42, sl[2])
    cv.vline(48, 18, 41, gl[3])
    cv.vline(49, 17, 42, kr[0])

    # Under-canopy eave shadow & warm LED ceiling strips (x=6..46, y=17..19)
    cv.fill_rect(6, 17, 46, 19, kr[0])
    cv.hline(9, 18, 18, cwh[5])
    cv.hline(24, 33, 18, cwh[5])
    cv.hline(37, 44, 18, cwh[5])

    # Rear Wall of Shelter (x=6..46, y=20..38)
    # Bay 1 (Left, x=6..19, y=20..37): Illuminated Backlit Route Map & Timetable Lightbox!
    cv.stroke_rect(6, 20, 19, 37, sl[3])
    cv.fill_rect(7, 21, 18, 36, wh[6])
    # Orange terminal header bar
    cv.fill_rect(7, 21, 18, 23, orng[4])
    cv.set(8, 22, wh[6])
    cv.set(10, 22, wh[6])
    cv.set(14, 22, wh[6])
    # Left sub-column (x=8..12): Colorful branching rotary bus route diagram
    cv.line(8, 26, 11, 29, orng[3])
    cv.line(8, 32, 12, 28, bl[3])
    cv.line(10, 29, 12, 34, gr[3])
    cv.set(10, 29, rd[3])  # central station hub node
    # Right sub-column (x=14..17): Crisp departure timetable grid
    cv.hline(14, 17, 25, bl[3])
    cv.hline(14, 15, 25, gr[3])
    for ty in (27, 29, 31, 33, 35):
        cv.hline(14, 17, ty, sl[4] if ty % 4 == 3 else nv[3])

    # Bays 2 & 3 (Center x=21..33, Right x=34..46, y=20..37): Tinted Tempered Glass Back Wall
    cv.vline(20, 20, 38, sl[2])
    cv.vline(33, 20, 38, sl[3])
    for gx0, gx1 in ((21, 32), (34, 46)):
        cv.fill_rect(gx0, 20, gx1, 37, gl[1])
        cv.hline(gx0, gx1, 20, gl[0])
        # Horizontal middle aluminum safety transom (y=29)
        cv.hline(gx0, gx1, 29, sl[3])
        # Crisp diagonal tempered-glass specular streaks
        for d in range(6):
            cv.set(gx0 + 4 + d, 26 - d, gl[5])
            cv.set(gx0 + 5 + d, 26 - d, gl[4])
            cv.set(gx0 + 7 + d // 2, 35 - d // 2, gl[3])

    # Empty Wooden-Slat Bus Waiting Bench inside Shelter (x=20..44, y=29..42 — ZERO people!)
    # Cast shadow under bench
    cv.fill_rect(21, 41, 44, 42, pv[0])
    # Steel bench frame uprights & 3 legs (x=22, 32, 42)
    for lx in (22, 32, 42):
        cv.vline(lx, 38, 42, sl[2])
        cv.vline(lx + 1, 38, 42, kr[0])
    # Steel armrests on left & right ends (x=20..21 and x=43..44, y=31..37)
    cv.fill_rect(20, 32, 21, 37, sl[2])
    cv.set(20, 32, sl[5])
    cv.fill_rect(43, 32, 44, 37, sl[1])
    cv.set(43, 32, sl[4])
    # Two horizontal warm-cedar backrest slats (y=29..30 and y=32..33)
    cv.hline(21, 43, 29, cd[5])
    cv.hline(21, 43, 30, cd[3])
    cv.hline(21, 43, 31, kr[0])
    cv.hline(21, 43, 32, cd[5])
    cv.hline(21, 43, 33, wd[3])
    # 4px deep 3/4 slatted cedar seat plane (y=34..37) + 1px front bevel
    cv.hline(21, 43, 34, cd[5])
    cv.hline(21, 43, 35, cd[4])
    cv.hline(21, 43, 36, cd[6])  # bright front seat lip
    cv.hline(21, 43, 37, wd[2])  # front edge thickness

    # Right Side Freestanding Japanese Circular Bus-Stop Pole ('バス停', x=54..61, y=13..45)
    cv.fill_rect(56, 44, 62, 46, asph[1])
    # Heavy concrete pedestal base (x=54..60, y=39..45) with 3px 3/4 top cap
    cv.stroke_rect(54, 39, 60, 45, cn[0])
    cv.fill_rect(55, 40, 59, 41, cn[5])
    cv.hline(55, 59, 42, cn[6])
    cv.fill_rect(55, 43, 59, 44, cn[2])
    # Vertical galvanized pole (x=56..58, y=21..39)
    cv.vline(56, 21, 39, sl[1])
    cv.vline(57, 21, 39, sl[5])
    cv.vline(58, 21, 39, sl[2])
    # Mid-pole timetable box (x=54..60, y=25..32)
    cv.stroke_rect(54, 25, 60, 32, sl[1])
    cv.hline(55, 59, 26, orng[4])
    cv.fill_rect(55, 27, 59, 31, wh[6])
    cv.hline(56, 58, 28, bl[3])
    cv.hline(56, 58, 30, sl[4])
    # Iconic Round Blue-and-White Japanese Bus-Stop Top Disc (cx=57, cy=17, r=4.0)
    cv.fill_ellipse(57, 17, 4.2, 4.2, nv[0])
    cv.fill_ellipse(57, 17, 3.3, 3.3, bl[3])
    cv.fill_rect(55, 17, 59, 19, wh[6])
    cv.hline(56, 58, 15, wh[6])  # top semi-circle label
    cv.hline(56, 58, 18, bl[3])  # tiny blue bus silhouette in center

    cv.save("jp-j15-bus-rotary-stop")


# ---------------------------------------------------------------------------
# 5. jp-j15-bike-parking-2t (4x3 = 64x48, Class A)
# Authentic Japanese commuter station two-tier metal mechanical bicycle
# parking rack packed with commuter bicycles.
# ---------------------------------------------------------------------------
def gen_bike_parking_2t() -> None:
    cv = Canvas(64, 48)
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    tl_p = P["tile"]
    gl = P["glass"]
    wh = P["white"]
    cwh = P["coolwhite"]
    pv = P["pavement"]
    gr = P["green"]
    yl = P["yellow"]
    orng = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    crm = P["cream"]
    pk = P["pink"]
    wd = P["wood"]
    asph = P["asphalt"]

    # Paved concrete rack foundation & ground cast shadow (x=2..61, y=38..46)
    cv.fill_rect(4, 45, 62, 46, asph[1])
    cv.fill_rect(60, 39, 62, 45, asph[1])
    cv.stroke_rect(2, 38, 60, 45, pv[0])
    cv.fill_rect(3, 39, 59, 44, pv[3])
    cv.hline(3, 59, 39, pv[2])
    cv.hline(3, 59, 44, pv[4])

    # Overhead 8px Deep 3/4 Translucent Polycarbonate & Steel Shelter Hood (x=2..60, y=2..11) — Class A!
    cv.stroke_rect(2, 2, 60, 11, kr[0])
    cv.fill_rect(3, 3, 59, 9, sl[4])
    cv.hline(3, 59, 3, sl[5])
    # 5 Blue-tinted polycarbonate skylight panels across the 3/4 top deck
    for bx in range(4, 56, 11):
        bx1 = min(bx + 9, 58)
        cv.stroke_rect(bx, 4, bx1, 8, sl[2])
        for y in range(5, 8):
            for x in range(bx + 1, bx1):
                c = gl[5] if ((x - bx + y) % 5 in (2, 3)) else tl_p[5]
                if y == 5:
                    c = tl_p[4]
                cv.set(x, y, c)
    # 1px crisp front roof lip (y=10) + steel header girder (y=11)
    cv.hline(3, 59, 10, sl[6])
    cv.hline(3, 59, 11, sl[2])

    # Green & White Japanese '駐輪場 P' Cycle-Parking Badge on top-left header (x=3..11, y=9..14)
    cv.stroke_rect(3, 9, 11, 14, kr[0])
    cv.fill_rect(4, 10, 10, 13, gr[3])
    cv.vline(5, 10, 13, wh[6])
    cv.hline(5, 7, 10, wh[6])
    cv.hline(5, 7, 11, wh[6])
    cv.set(7, 10, wh[6])
    cv.set(9, 11, wh[6])
    cv.set(9, 12, yl[4])

    # Heavy Galvanized A-Frame Structural Uprights & Back Bracing (x=3..59, y=12..43)
    cv.fill_rect(4, 12, 58, 38, kr[0])  # deep shaded rack interior backdrop
    # Subtle rear horizontal steel cross-beams inside rack
    for ry in (15, 21, 29, 35):
        cv.hline(5, 57, ry, ib[1])
    for ux in (3, 31, 58):
        cv.vline(ux, 12, 43, sl[1])
        cv.vline(ux + 1, 12, 43, sl[5])
        if ux < 58:
            cv.vline(ux + 2, 12, 43, sl[2])

    # Helper to draw a crisp 3/4 parked Japanese mamachari commuter bicycle in a mechanical wheel trough!
    def draw_parked_bike(cx: int, y_tire_bot: int, frame_hi: RGBA, frame_lo: RGBA, has_basket: bool = True) -> None:
        # Steel wheel-trough channel cradling the tire
        cv.vline(cx - 2, y_tire_bot - 4, y_tire_bot, sl[3])
        cv.vline(cx + 2, y_tire_bot - 4, y_tire_bot, sl[2])
        cv.hline(cx - 2, cx + 2, y_tire_bot, sl[5])

        # Rear/front rubber tire vertical profile & painted mudguard fender
        cv.vline(cx, y_tire_bot - 6, y_tire_bot, kr[0])
        cv.vline(cx - 1, y_tire_bot - 5, y_tire_bot - 1, kr[2])
        cv.vline(cx + 1, y_tire_bot - 5, y_tire_bot - 1, sl[4])  # rim glint
        # Painted fender arch + tiny red rear reflector dot!
        cv.hline(cx - 1, cx + 1, y_tire_bot - 6, frame_hi)
        cv.set(cx, y_tire_bot - 3, rd[4])

        # Painted step-through commuter frame rising up-back in 3/4 view
        cv.vline(cx, y_tire_bot - 9, y_tire_bot - 6, frame_hi)
        cv.set(cx - 1, y_tire_bot - 7, frame_lo)
        cv.set(cx + 1, y_tire_bot - 8, frame_lo)

        # Dark cushioned saddle seat (2x2px with leather highlight)
        cv.hline(cx - 1, cx + 1, y_tire_bot - 9, wd[2])
        cv.set(cx, y_tire_bot - 10, wd[4])

        # Chrome handlebars spreading out behind/above in 3/4 view
        wy = y_tire_bot - 11
        cv.hline(cx - 3, cx + 3, wy, sl[6])
        cv.set(cx - 3, wy + 1, kr[1])  # left grip
        cv.set(cx + 3, wy + 1, kr[1])  # right grip
        cv.set(cx, wy + 1, sl[4])      # stem

        # Front wire mesh basket glimpsed just behind/under handlebars
        if has_basket:
            cv.stroke_rect(cx - 2, wy - 2, cx + 2, wy - 1, sl[3])
            cv.set(cx - 1, wy - 2, cwh[4])

    # --- UPPER TIER MECHANICAL SLIDE-OUT RACK (y=13..27) ---
    # Continuous horizontal upper-tier steel beam (y=24..26)
    cv.hline(4, 58, 24, sl[5])
    cv.hline(4, 58, 25, sl[3])
    cv.hline(4, 58, 26, kr[0])

    upper_bikes = [
        (9, rd[4], rd[2], True),
        (17, bl[4], bl[2], True),
        (25, cwh[5], cwh[3], False),
        (37, gr[4], gr[2], True),
        (45, yl[4], yl[2], True),
        (53, nv[4], nv[2], False),
    ]
    for bx, f_hi, f_lo, bsk in upper_bikes:
        draw_parked_bike(bx, y_tire_bot=24, frame_hi=f_hi, frame_lo=f_lo, has_basket=bsk)
        # Signature yellow/orange pull-down slide handle protruding from upper-tier track!
        cv.hline(bx - 1, bx + 1, 26, yl[4] if bx % 2 == 1 else orng[4])
        cv.set(bx, 27, yl[2])

    # --- LOWER TIER STAGGERED GROUND WHEEL RACK (y=29..43) ---
    lower_bikes = [
        (8, tl[4], tl[2], True),
        (16, crm[5], crm[3], True),
        (24, pk[4], pk[2], True),
        (36, ib[6], ib[3], False),
        (44, rd[4], rd[2], True),
        (52, bl[5], bl[3], True),
    ]
    for idx, (bx, f_hi, f_lo, bsk) in enumerate(lower_bikes):
        # Stagger every second bike by 2px in Y just like real high-density Japanese cycle racks!
        yb = 42 if (idx % 2 == 0) else 40
        draw_parked_bike(bx, y_tire_bot=yb, frame_hi=f_hi, frame_lo=f_lo, has_basket=bsk)
        # Yellow wheel-lock lever at base of lower trough
        cv.set(bx + 2, yb, yl[4])

    cv.save("jp-j15-bike-parking-2t")


# ---------------------------------------------------------------------------
# 6. jp-j15-tourist-info-bt (4x3 = 64x48, Class A)
# Unmanned bright Japanese station-plaza Tourist Information kiosk marked
# with green '?' icon, map brochures and glowing counter. NO people.
# ---------------------------------------------------------------------------
def gen_tourist_info_bt() -> None:
    cv = Canvas(64, 48)
    ib = P["ibushi"]
    kr = P["kuro"]
    sl = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    wh = P["white"]
    cwh = P["coolwhite"]
    gr = P["green"]
    fl = P["foliage"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    orng = P["orange"]
    pk = P["pink"]
    tl = P["teal"]
    gl = P["glass"]
    st = P["stone"]
    asph = P["asphalt"]

    # Ground stone plinth & bottom-right cast shadow
    cv.fill_rect(6, 45, 62, 46, asph[1])
    cv.fill_rect(59, 36, 62, 45, asph[1])
    cv.stroke_rect(4, 42, 59, 45, st[0])
    cv.hline(5, 58, 43, st[5])
    cv.hline(5, 58, 44, st[3])

    # Overhanging 9px Deep 3/4 Standing-Seam Zinc & Cedar Roof (x=2..61, y=2..11) — Class A!
    cv.stroke_rect(2, 2, 61, 11, kr[0])
    cv.fill_rect(3, 3, 60, 9, ib[4])
    cv.hline(3, 60, 3, ib[6])  # top-north rim highlight
    cv.vline(3, 3, 9, ib[5])
    cv.vline(60, 3, 9, ib[2])
    # Standing-seam architectural roof ribs across 3/4 roof plane
    for rx in range(7, 58, 5):
        cv.vline(rx, 4, 9, ib[5])
        cv.vline(rx + 1, 4, 9, ib[2])
    # Warm natural cedar front roof fascia lip (y=10..11)
    cv.hline(3, 60, 10, cd[6])
    cv.hline(3, 60, 11, cd[4])

    # Main Kiosk Body Outline (x=4..59, y=12..43)
    cv.stroke_rect(4, 12, 59, 43, dw[0])

    # Illuminated Header Fascia (x=5..58, y=12..20 -> clean 1px cream margin above & below 'INFO'!)
    cv.fill_rect(5, 12, 58, 19, crm[6])
    cv.hline(5, 58, 12, crm[4])  # subtle roof overhang tint
    cv.hline(5, 58, 20, cd[3])

    # Prominent Green '?' Tourist Information Emblem Box on left (x=5..15, y=11..20)
    cv.stroke_rect(5, 11, 15, 20, gr[0])
    cv.fill_rect(6, 12, 14, 19, gr[3])
    cv.hline(6, 14, 12, gr[4])
    # Crisp bold white '?' glyph centered inside green badge (y=13..18)
    cv.hline(9, 11, 13, wh[6])
    cv.set(8, 14, wh[6])
    cv.set(12, 14, wh[6])
    cv.set(11, 15, wh[6])
    cv.set(10, 16, wh[6])
    cv.set(10, 18, wh[6])

    # Crisp 'INFO' Pixel Text & Green Sub-Stripe on Backlit Header (x=19..46, y=14..18)
    draw_text_5h(cv, 19, 14, "INFO", gr[1], spacing=2)
    cv.hline(38, 46, 15, gr[3])
    cv.hline(38, 44, 17, nv[3])
    # Traditional Japanese Vermilion '案内' Seal Badge on right header (x=49..57, y=13..18)
    cv.fill_rect(49, 13, 57, 18, rd[3])
    cv.stroke_rect(50, 14, 56, 17, wh[6])
    cv.set(52, 15, wh[6])
    cv.set(54, 16, wh[6])

    # Cedar Architectural Mullions Framing Kiosk Front (y=20..42)
    for mx in (5, 6, 43, 44, 57, 58):
        cv.vline(mx, 20, 42, cd[4] if mx in (5, 43, 57) else cd[3])

    # UNMANNED Brightly Lit Kiosk Service Window (x=7..42, y=20..30 — STRICTLY NO PEOPLE!)
    # Warm wood-paneled interior back wall
    cv.fill_rect(7, 20, 42, 30, crm[5])
    cv.hline(7, 42, 20, cd[2])  # interior ceiling shadow
    # Warm glowing pendant lanterns hanging from interior ceiling (x=13, 25, 36)
    for lx in (13, 25, 36):
        cv.vline(lx, 20, 21, dw[2])
        cv.fill_rect(lx - 1, 22, lx + 1, 23, yl[5])
        cv.set(lx, 22, wh[6])

    # Interior wall-mounted regional sightseeing mural map (x=10..27, y=23..29)
    cv.stroke_rect(10, 23, 27, 29, cd[3])
    cv.fill_rect(11, 24, 26, 28, wh[6])
    cv.fill_rect(12, 25, 16, 27, fl[4])  # green mountain
    cv.line(17, 28, 22, 24, bl[4])       # blue river
    # Tiny red Torii icon on interior map
    cv.hline(23, 25, 25, rd[3])
    cv.vline(23, 25, 27, rd[3])
    cv.vline(25, 25, 27, rd[3])

    # Self-service unmanned touchscreen kiosk monitor on interior counter right (x=31..39, y=24..29)
    cv.stroke_rect(31, 24, 39, 29, sl[1])
    cv.fill_rect(32, 25, 38, 28, gl[5])
    cv.hline(32, 38, 25, wh[6])
    cv.fill_rect(33, 26, 35, 27, gr[4])
    # Glass sliding-window frame & subtle diagonal window reflection (with open lower pass-through)
    cv.vline(24, 20, 29, sl[4])
    cv.line(8, 27, 11, 24, wh[6])
    cv.line(38, 28, 41, 25, wh[6])

    # Glowing 5px Deep 3/4 Service Counter Ledge (x=4..44, y=30..34)
    cv.stroke_rect(4, 30, 44, 35, dw[1])
    cv.fill_rect(5, 30, 43, 33, crm[6])   # bright warm-lit counter surface
    cv.hline(5, 43, 30, wh[6])
    cv.hline(5, 43, 34, cd[5])            # 1px warm cedar front counter lip
    # Neat tabletop stacks of colorful takeaway map brochures + mini green '?' standee on counter
    cv.fill_rect(8, 31, 11, 32, pk[4])
    cv.fill_rect(13, 31, 16, 32, tl[4])
    cv.fill_rect(18, 31, 21, 32, yl[4])
    cv.fill_rect(27, 30, 29, 32, gr[3])   # mini '?' standee
    cv.set(28, 31, wh[6])

    # Warm LED Under-Counter Glow Strip & 2-Tier Map Brochure Rack Front (x=7..42, y=35..42)
    cv.hline(7, 42, 35, yl[5])            # glowing warm LED strip under counter lip!
    cv.fill_rect(7, 36, 42, 42, cd[3])
    # Built-in 2-row acrylic & wood brochure display pockets (x=9..40, y=36..41)
    cv.stroke_rect(9, 36, 40, 42, dw[1])
    cv.fill_rect(10, 37, 39, 41, cd[2])
    brochure_cols = [rd[4], bl[4], gr[4], yl[4], pk[4], tl[4], orng[4]]
    for idx, bc in enumerate(brochure_cols):
        bx = 11 + idx * 4
        # Upper row pamphlet
        cv.fill_rect(bx, 37, bx + 2, 38, bc)
        cv.set(bx, 37, wh[6])
        # Lower row pamphlet (offset palette)
        bc2 = brochure_cols[(idx + 3) % len(brochure_cols)]
        cv.fill_rect(bx, 40, bx + 2, 41, bc2)
        cv.hline(bx, bx + 2, 39, gl[5])  # clear acrylic pocket lip

    # Right Wing Illuminated Regional Map & Poster Showcase (x=45..56, y=20..42)
    cv.fill_rect(45, 20, 56, 42, cd[3])
    cv.stroke_rect(46, 21, 55, 34, sl[1])
    cv.fill_rect(47, 22, 54, 33, crm[6])
    cv.hline(47, 54, 22, gr[3])          # green map header
    cv.fill_rect(48, 24, 50, 27, fl[4])  # park zone
    cv.line(47, 30, 54, 26, bl[4])       # river
    cv.fill_rect(51, 28, 53, 30, orng[4])
    cv.set(50, 29, rd[4])                # 'You Are Here' station pin
    # Lower travel poster slot (y=36..41)
    cv.stroke_rect(46, 36, 55, 41, sl[1])
    cv.fill_rect(47, 37, 50, 40, pk[4])
    cv.fill_rect(51, 37, 54, 40, bl[4])
    cv.hline(47, 54, 37, wh[6])

    cv.save("jp-j15-tourist-info-bt")


# ---------------------------------------------------------------------------
# 7. jp-j15-station-smoke-a (4x3 = 64x48, Class A)
# Modern frosted-glass walled Japanese station-front outdoor smoking zone
# booth with steel standing ashtrays and 'SMOKING AREA' sign. NO people.
# ---------------------------------------------------------------------------
def gen_station_smoke_a() -> None:
    cv = Canvas(64, 48)
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    gl = P["glass"]
    cwh = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    md = P["midori"]
    orng = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Ground dark-paved smoking zone deck & yellow perimeter demarcation line (x=3..60, y=34..45)
    cv.fill_rect(5, 45, 62, 46, asph[1])
    cv.fill_rect(59, 36, 62, 45, asph[1])
    cv.stroke_rect(3, 34, 59, 45, pv[0])
    cv.fill_rect(4, 35, 58, 44, pv[2])
    # Subtle 4x3 paving slab joints on booth floor
    for fy in (38, 41):
        cv.hline(4, 58, fy, pv[1])
    for fx in range(10, 56, 8):
        cv.vline(fx, 35, 44, pv[1])
    # Yellow municipal smoking-area boundary line along open front-right entrance & front edge
    cv.hline(29, 58, 44, yl[4])
    cv.vline(58, 35, 44, yl[3])

    # Overhead 8px Deep 3/4 Slatted Smoke-Capture Canopy Roof (x=4..58, y=4..12) — Class A!
    cv.stroke_rect(4, 4, 58, 12, kr[0])
    cv.fill_rect(5, 5, 57, 10, sl[4])
    cv.hline(5, 57, 5, sl[5])
    cv.vline(5, 5, 10, sl[5])
    # Louvered air-exhaust slats across 3/4 canopy roof plane
    for ly in (6, 8, 10):
        cv.hline(7, 55, ly, sl[2])
    for lx in (18, 44):
        cv.vline(lx, 5, 10, sl[5])
    # 1px crisp front aluminum roof lip (y=11)
    cv.hline(5, 57, 11, sl[6])

    # Raised Central Rooftop Air-Purifier Exhaust Unit (x=23..39, y=1..7) — 4px 3/4 top cap!
    cv.stroke_rect(23, 1, 39, 7, kr[0])
    cv.fill_rect(24, 2, 38, 4, ib[6])
    cv.hline(24, 38, 4, wh[5])   # top front lip
    cv.fill_rect(24, 5, 38, 6, ib[3])
    for gx in range(26, 37, 2):
        cv.set(gx, 5, kr[0])     # exhaust vent slots

    # 'SMOKING AREA' Header Fascia Band (x=4..58, y=11..19 -> 7px interior y=12..18 so 5px text sits cleanly at y=13..17!)
    cv.stroke_rect(4, 11, 58, 19, kr[0])
    cv.fill_rect(5, 12, 57, 18, tl[1])
    cv.hline(5, 57, 12, tl[3])

    # Crisp Cigarette Pictogram Badge on Left of Header (x=6..13, y=13..17)
    cv.fill_rect(6, 13, 13, 17, tl[3])
    cv.hline(7, 10, 16, wh[6])     # white cigarette body
    cv.set(11, 16, orng[4])        # glowing orange tip
    cv.set(11, 14, cwh[5])         # curling smoke wisp
    cv.set(12, 15, cwh[4])

    # Crisp White 'SMOKING AREA' Pixel Lettering across Header (x=15..56, y=13..17)
    cx_next = draw_text_5h(cv, 15, 13, "SMOKING", wh[6], spacing=1)
    # Compact 'AREA' sub-badge on right (x=47..56, y=13..17)
    cv.fill_rect(max(cx_next + 1, 47), 13, 56, 17, md[4])
    for ax in (48, 50, 52, 54):
        cv.vline(ax, 14, 16, wh[6])

    # Rear Frosted-Glass Partition Wall (x=6..56, y=18..36) & Side Glass Wings
    cv.vline(5, 18, 43, sl[2])
    cv.vline(57, 18, 37, sl[2])
    cv.fill_rect(6, 18, 56, 35, gl[2])
    cv.hline(6, 56, 18, kr[0])  # eave shadow under fascia
    # Frosted translucent middle band across rear wall (y=22..31)
    cv.fill_rect(6, 22, 56, 31, gl[4])
    cv.hline(6, 56, 22, cwh[4])
    cv.hline(6, 56, 26, tl[3])  # green-teal municipal modesty stripe
    cv.hline(6, 56, 31, gl[5])
    # Vertical aluminum mullions dividing rear glass panels
    for mx in (22, 39):
        cv.vline(mx, 18, 35, sl[3])
        cv.vline(mx + 1, 18, 35, sl[1])
    # Glimpsed rear-left standing ashtray silhouette behind frosted glass for depth (x=14..17, y=26..38)
    cv.fill_rect(14, 27, 17, 36, gl[3])
    cv.hline(14, 17, 26, cwh[4])

    # Helper to draw a gleaming brushed-stainless cylindrical Standing Ashtray ('灰皿')
    def draw_standing_ashtray(ax: int, ay_top: int, ay_bot: int) -> None:
        # Ground cast shadow & weighted circular steel base disc
        cv.hline(ax, ax + 6, ay_bot + 1, pv[0])
        cv.hline(ax - 1, ax + 5, ay_bot, sl[2])
        cv.hline(ax, ax + 4, ay_bot - 1, sl[5])
        # Cylindrical brushed-steel column (ax..ax+4)
        for y in range(ay_top + 3, ay_bot - 1):
            cv.set(ax, y, sl[1])
            cv.set(ax + 1, y, sl[5])
            cv.set(ax + 2, y, sl[6])
            cv.set(ax + 3, y, sl[3])
            cv.set(ax + 4, y, sl[1])
        # Tiny orange smoking/snuff sticker on upper front cylinder
        cv.hline(ax + 1, ax + 2, ay_top + 5, orng[4])
        cv.set(ax + 2, ay_top + 6, wh[6])
        # Ash disposal slot ring
        cv.hline(ax + 1, ax + 3, ay_top + 3, kr[1])
        # 4px 3/4 Circular Stainless Funnel Top Cap (ay_top..ay_top+3)
        cv.hline(ax, ax + 4, ay_top, sl[5])
        cv.hline(ax - 1, ax + 5, ay_top + 1, sl[6])
        cv.hline(ax - 1, ax + 5, ay_top + 2, sl[4])
        # Dark recessed center ash-receiver bowl & tiny glowing ember speck
        cv.hline(ax + 1, ax + 3, ay_top + 1, kr[0])
        cv.set(ax + 2, ay_top + 1, orng[4])

    # Two Visible Brushed-Steel Standing Ashtrays inside the Open Right Booth Area! (NO people!)
    draw_standing_ashtray(34, 26, 41)
    draw_standing_ashtray(47, 26, 41)

    # Front-Left Frosted-Glass Modesty Baffle Screen (x=4..28, y=22..44)
    # Creates classic Japanese L-baffle walk-in smoking booth silhouette!
    cv.stroke_rect(4, 22, 28, 43, sl[1])
    # 2px 3/4 aluminum top rail of front glass partition (y=22..23)
    cv.hline(5, 27, 22, sl[5])
    cv.hline(5, 27, 23, sl[6])
    # Upper clear tinted glass band (y=24..26)
    cv.fill_rect(5, 24, 27, 26, gl[3])
    # Milky Frosted-Glass Privacy Band (y=27..38) with diagonal sheen & teal safety stripe
    for y in range(27, 39):
        for x in range(5, 28):
            diag = (x - 5) + (y - 27)
            if y == 32:
                c = tl[4] if diag not in (8, 9) else tl[5]
            elif diag in (7, 8, 9, 18, 19):
                c = wh[6]
            elif diag in (6, 10, 17, 20):
                c = cwh[5]
            else:
                c = cwh[3] if y > 34 else cwh[4]
            cv.set(x, y, c)
    # Lower tinted glass & brushed stainless kick-rail (y=39..43)
    cv.fill_rect(5, 39, 27, 40, gl[2])
    cv.hline(5, 27, 41, sl[5])
    cv.hline(5, 27, 42, sl[3])
    # Short support foot posts at x=6 and x=26
    cv.fill_rect(5, 43, 7, 44, sl[2])
    cv.fill_rect(25, 43, 27, 44, sl[2])

    cv.save("jp-j15-station-smoke-a")


# ---------------------------------------------------------------------------
# 8. jp-j15-station-flower-b (4x2 = 64x32, Class B)
# Cheerful stone-rimmed Japanese station plaza planter blooming with red and
# yellow marigolds backed by a wooden public bench. NO people.
# ---------------------------------------------------------------------------
def gen_station_flower_b() -> None:
    cv = Canvas(64, 32)
    st = P["stone"]
    cn = P["concrete"]
    sl_s = P["soil"]
    fl = P["foliage"]
    ln = P["lawn"]
    rd = P["red"]
    orng = P["orange"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sl = P["steel"]
    kr = P["kuro"]
    asph = P["asphalt"]

    # Bottom-right opaque ground cast shadows under stone planter wings & wooden bench
    cv.fill_rect(5, 24, 61, 25, asph[1])
    cv.fill_rect(13, 29, 53, 30, asph[1])
    cv.fill_rect(59, 17, 62, 24, asph[1])

    # Wide Stone-Rimmed Station Plaza Planter Box (x=3..60, y=3..24)
    cv.stroke_rect(3, 3, 60, 24, st[0])
    # Top/back granite coping rim (y=4..5) & side stone coping rims (x=4..11, x=52..59, y=4..15)
    cv.fill_rect(4, 4, 59, 15, st[4])
    cv.hline(4, 59, 4, st[6])
    cv.vline(4, 4, 15, st[5])
    cv.vline(59, 4, 15, st[3])

    # Rich dark garden soil bed inside stone coping (x=6..57, y=6..14)
    cv.fill_rect(6, 6, 57, 14, sl_s[1])

    # Lush Clustered Marigold Foliage Cushion mounding slightly over the back/top rim (y=2..14)
    for y in range(2, 15):
        for x in range(6, 58):
            # Organic scalloped upper foliage silhouette at y=2..4
            wave = ((x * 5) % 7)
            if y == 2 and wave not in (2, 3):
                continue
            if y == 3 and wave == 0:
                continue
            if (x in (6, 57)) and y <= 4:
                continue
            cl = ((x // 2) * 3 + (y // 2) * 5) % 6
            if y <= 5:
                c = fl[5] if cl in (0, 1) else (ln[4] if cl in (2, 3) else fl[4])
            elif y <= 10:
                c = fl[4] if cl in (0, 1, 2) else (fl[3] if cl in (3, 4) else fl[5])
            else:
                c = fl[2] if cl < 3 else fl[3]
            cv.set(x, y, c)
    # Soft dark green foliage outline along very top leaf clusters (no harsh black box)
    for x in range(6, 58):
        for y in range(2, 6):
            if cv.get(x, y) != TRANSPARENT and cv.get(x, y - 1) == TRANSPARENT and y == 2:
                cv.set(x, y, fl[3])

    # Cheerful Blooming Red, Orange & Golden-Yellow Marigold Pom-Pom Clusters!
    def draw_marigold(mx: int, my: int, kind: str) -> None:
        if kind == "yellow":
            c_sh, c_mid, c_hi = yl[2], yl[4], yl[5]
        elif kind == "orange":
            c_sh, c_mid, c_hi = orng[2], orng[4], yl[4]
        else:
            c_sh, c_mid, c_hi = rd[2], rd[4], orng[4]
        # 3x3 / 4x3 ruffled marigold blossom cluster
        cv.fill_rect(mx, my, mx + 2, my + 1, c_mid)
        cv.set(mx, my, c_hi)
        cv.set(mx + 1, my, c_hi)
        cv.set(mx + 2, my + 1, c_sh)
        cv.set(mx + 1, my + 2, c_sh)

    marigolds = [
        (7, 5, "yellow"), (11, 3, "red"), (15, 6, "orange"), (19, 4, "yellow"),
        (23, 6, "red"), (27, 3, "yellow"), (31, 5, "orange"), (35, 3, "red"),
        (39, 6, "yellow"), (43, 4, "red"), (47, 6, "orange"), (51, 3, "yellow"),
        (54, 6, "red"),
        # Second lower-front row of blooms visible on left wing, center top & right wing
        (7, 10, "red"), (11, 9, "yellow"), (16, 10, "red"), (22, 10, "yellow"),
        (28, 9, "red"), (34, 10, "yellow"), (40, 9, "orange"), (45, 10, "red"),
        (50, 9, "yellow"), (54, 11, "yellow"),
    ]
    for mx, my, mk in marigolds:
        draw_marigold(mx, my, mk)

    # Front 3/4 Dressed Granite Planter Rim & Masonry Wings (visible full height on left x=4..12 & right x=51..59)
    cv.hline(4, 59, 15, st[6])   # 1px bright front granite coping lip
    cv.hline(4, 59, 16, st[1])   # 1px coping overhang shadow
    cv.fill_rect(4, 17, 59, 23, st[3])
    cv.vline(4, 17, 23, st[4])
    cv.vline(59, 17, 23, st[2])
    cv.hline(4, 59, 20, st[2])   # ashlar stone course seam
    for jx in (8, 12, 51, 55):
        cv.vline(jx, 17, 19, st[2])
    for jx in (6, 10, 53, 57):
        cv.vline(jx, 21, 23, st[2])
    # Subtle highlight bevels on individual stone blocks on left & right wings
    cv.hline(5, 7, 17, cn[5])
    cv.hline(52, 54, 17, cn[5])

    # Warm Cedar Wooden Public Bench Integrated at Center-Front (x=11..52, y=13..29 — Class B, ZERO people!)
    # Cast-iron backrest posts & curved armrests at left (x=11..13), center brace (x=31..32), right (x=50..52)
    for px in (12, 31, 50):
        cv.vline(px, 13, 29, kr[0])
        cv.vline(px + 1, 13, 29, sl[3] if px < 50 else sl[2])

    # Two warm-cedar horizontal backrest planks (y=13..15 and y=16..18)
    cv.stroke_rect(12, 13, 51, 15, dw[1])
    cv.hline(13, 50, 13, cd[6])
    cv.hline(13, 50, 14, cd[4])
    cv.stroke_rect(12, 16, 51, 18, dw[1])
    cv.hline(13, 50, 16, cd[5])
    cv.hline(13, 50, 17, wd[4])

    # 5px Deep 3/4 Slatted Wooden Bench Seat Top Plane (x=12..51, y=19..24) + 1px bright front bevel!
    cv.stroke_rect(12, 19, 51, 25, dw[0])
    cv.hline(13, 50, 19, cd[4])
    cv.hline(13, 50, 20, cd[5])
    cv.hline(13, 50, 21, wd[3])   # plank slat groove across 3/4 seat top
    cv.hline(13, 50, 22, cd[5])
    cv.hline(13, 50, 23, cd[6])   # 1px crisp sunlit front seat lip!
    cv.hline(13, 50, 24, wd[2])   # front seat thickness

    # Cast-iron side armrests curving over seat ends (x=11..13 & x=50..52, y=17..23)
    cv.fill_rect(11, 18, 12, 23, sl[2])
    cv.hline(11, 13, 18, sl[5])
    cv.fill_rect(51, 18, 52, 23, sl[1])
    cv.hline(50, 52, 18, sl[4])

    # Under-bench shadow & 3 sturdy cast-iron legs with bolted feet (y=25..29)
    cv.hline(14, 49, 25, dw[0])
    for lx in (13, 31, 49):
        cv.fill_rect(lx, 25, lx + 1, 29, kr[1])
        cv.vline(lx, 25, 28, sl[3])
        cv.hline(lx - 1, lx + 2, 29, kr[0])

    cv.save("jp-j15-station-flower-b")


# ---------------------------------------------------------------------------
# 9. jp-j15-station-map-ksk (3x3 = 48x48, Class A)
# Roofed dark-metal Japanese station-front regional tourist map board
# highlighting local shrines, shopping streets and parks.
# ---------------------------------------------------------------------------
def gen_station_map_ksk() -> None:
    cv = Canvas(48, 48)
    kr = P["kuro"]
    ib = P["ibushi"]
    sl = P["steel"]
    ch = P["cha"]
    dw = P["darkwood"]
    st = P["stone"]
    crm = P["cream"]
    wh = P["white"]
    fl = P["foliage"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    orng = P["orange"]
    asph = P["asphalt"]

    # Ground cast shadow & twin granite/metal anchor plinths (y=39..46)
    cv.fill_rect(8, 44, 44, 46, asph[1])
    cv.fill_rect(41, 40, 44, 45, asph[1])
    for px in (6, 36):
        cv.stroke_rect(px, 39, px + 5, 44, st[0])
        cv.fill_rect(px + 1, 40, px + 4, 41, st[5])  # 3/4 plinth top
        cv.hline(px + 1, px + 4, 42, st[6])          # front lip
        cv.fill_rect(px + 1, 43, px + 4, 43, st[3])

    # Twin Heavy Dark-Metal Support Columns (left x=7..10, right x=37..40, y=12..40)
    for px in (7, 37):
        cv.vline(px, 12, 40, kr[0])
        cv.vline(px + 1, 12, 40, kr[4])
        cv.vline(px + 2, 12, 40, kr[2])
        cv.vline(px + 3, 12, 40, kr[0])

    # Overhanging 8px Deep 3/4 Dark-Metal Standing-Seam Roof Canopy (x=3..44, y=2..12) — Class A!
    cv.stroke_rect(3, 3, 44, 12, kr[0])
    # Stepped ridge cap at very top (x=7..40, y=2..3)
    cv.hline(7, 40, 2, kr[0])
    cv.hline(8, 39, 3, kr[5])
    # 7px 3/4 dark-metal pitched/ribbed roof top plane (y=4..9)
    for y in range(4, 10):
        for x in range(4, 44):
            seam = ((x - 4) % 5) == 0
            if seam:
                c = kr[4] if y < 8 else kr[5]
            else:
                c = kr[2] if y == 4 else (kr[3] if x < 34 else kr[2])
            cv.set(x, y, c)
    cv.hline(4, 43, 4, kr[4])
    # 1px crisp front dark-metal roof lip (y=10) + warm bronze/gold fascia trim (y=11)
    cv.hline(4, 43, 10, ib[6])
    cv.fill_rect(4, 11, 43, 11, kr[1])
    # Center header title plate ('MAP / 案内図', x=14..33, y=9..12)
    cv.stroke_rect(14, 9, 33, 12, dw[0])
    cv.fill_rect(15, 10, 32, 11, ch[5])
    cv.hline(17, 21, 10, wh[6])
    cv.hline(24, 30, 10, yl[5])

    # Framed Dark-Metal Illuminated Map Cabinet (x=9..38, y=13..35)
    cv.stroke_rect(9, 13, 38, 35, kr[0])
    cv.hline(10, 37, 13, kr[0])  # roof eave shadow across top of cabinet
    cv.stroke_rect(10, 14, 37, 34, kr[2])

    # Backlit Cream-White Regional Sightseeing Map Canvas (x=11..36, y=15..30)
    cv.fill_rect(11, 15, 36, 30, crm[6])
    cv.hline(11, 36, 15, wh[6])

    # Map Feature 1: Winding Blue River across lower-left to upper-right
    for rx, ry in (
        (11, 26), (12, 26), (13, 25), (14, 25), (15, 24), (16, 24),
        (17, 23), (18, 22), (19, 21), (20, 20), (21, 19), (22, 18),
        (23, 17), (24, 16), (25, 15),
    ):
        cv.set(rx, ry, bl[4])
        if ry + 1 <= 30:
            cv.set(rx, ry + 1, bl[5])

    # Map Feature 2: Local Park & Green Woods Zone (top-left x=12..18, y=16..21)
    cv.fill_rect(12, 16, 18, 21, fl[5])
    cv.fill_rect(13, 17, 16, 20, fl[4])
    cv.set(14, 17, fl[6])
    cv.set(17, 19, fl[3])

    # Map Feature 3: Local Shinto Shrine Precinct with Crisp Crimson Torii Gate Icon (top-right x=28..35, y=16..21)
    cv.fill_rect(28, 16, 35, 21, crm[5])
    # Iconic 5x5 red Torii gate symbol!
    cv.hline(29, 34, 17, rd[3])  # kasagi top lintel
    cv.hline(30, 33, 19, rd[4])  # nuki crossbar
    cv.vline(30, 17, 21, rd[3])  # left pillar
    cv.vline(33, 17, 21, rd[3])  # right pillar

    # Map Feature 4: Bustling Shopping Street ('商店街' Shotengai) Blocks (bottom-right x=22..34, y=23..29)
    cv.fill_rect(22, 23, 27, 25, orng[4])
    cv.fill_rect(29, 23, 34, 25, yl[4])
    cv.fill_rect(22, 27, 27, 29, yl[4])
    cv.fill_rect(29, 27, 34, 29, orng[4])
    cv.hline(21, 35, 26, wh[6])  # shopping arcade pedestrian street
    cv.vline(28, 22, 29, wh[6])

    # Map Feature 5: Railway Line & Central 'YOU ARE HERE' Station Node (x=11..36, y=28 -> hub at 19,27)
    for tx in range(11, 22):
        cv.set(tx, 28, kr[1] if tx % 2 == 0 else wh[6])
    # Red-and-white Station '現在地 (You Are Here)' bullseye pin at (18..20, 26..28)
    cv.fill_rect(18, 26, 20, 28, wh[6])
    cv.fill_rect(18, 27, 20, 27, rd[3])
    cv.vline(19, 26, 28, rd[3])
    cv.set(19, 27, rd[4])

    # Dark-Navy Bottom Map Legend Strip with Color Key Squares (x=11..36, y=31..33)
    cv.fill_rect(11, 31, 36, 33, nv[1])
    for kx, kc in ((13, rd[4]), (19, fl[5]), (25, orng[4]), (31, bl[5])):
        cv.set(kx, 32, kc)
        cv.hline(kx + 2, kx + 4, 32, wh[5])

    # Angled 3/4 Lower Directory & Braille Orientation Ledge (x=8..39, y=35..38)
    cv.stroke_rect(8, 35, 39, 38, kr[0])
    cv.hline(9, 38, 36, sl[5])   # 3/4 sloped top plane of directory shelf
    cv.hline(9, 38, 37, sl[6])   # front bevel lip
    # Tiny QR code & index tiles on sloped ledge
    cv.set(12, 36, kr[1])
    cv.set(13, 36, wh[6])
    cv.hline(17, 24, 36, crm[5])
    cv.hline(27, 34, 36, yl[4])

    cv.save("jp-j15-station-map-ksk")


# ---------------------------------------------------------------------------
# 10. jp-j15-crosswalk-st-d (4x2 = 64x32, Class C)
# Walkable ground decal of neat interlocking cream-and-terracotta Japanese
# station-plaza paving tiles crossed by yellow tactile guide blocks.
# ---------------------------------------------------------------------------
def gen_crosswalk_st_d() -> None:
    cv = Canvas(64, 32)
    crm = P["cream"]
    kn = P["kinari"]
    ak = P["aka"]
    st = P["stone"]
    yl = P["yellow"]
    orng = P["orange"]

    # Walkable ground decal spanning x=0..63 (horizontally seamless!) and y=1..30
    # Top & bottom dressed plaza granite border curbs (y=1..2 and y=29..30) — low-contrast walkable tones!
    for x in range(64):
        joint = (x % 8) == 0
        cv.set(x, 1, st[3] if joint else st[5])
        cv.set(x, 2, st[3] if joint else st[4])
        cv.set(x, 29, st[3] if joint else st[5])
        cv.set(x, 30, st[2] if joint else st[3])

    # Neat Interlocking Cream-and-Terracotta Japanese Station-Plaza Paving Tiles (y=3..28, x=0..63)
    # Gently controlled low/mid contrast so characters pop cleanly above this ground decal!
    for y in range(3, 29):
        brick_row = (y - 3) // 4
        ry = (y - 3) % 4
        row_shift = (brick_row % 2) * 4
        for x in range(64):
            xs = (x + row_shift) % 64
            brick_col = xs // 8
            rx = xs % 8

            # Alternating interlocking cream & warm-terracotta station plaza brick pattern
            is_terracotta = ((brick_row + brick_col) % 2) == 1

            # Soft stone/sand mortar joint (rx == 0 or ry == 0)
            if rx == 0 or ry == 0:
                c = kn[1] if is_terracotta else st[3]
            else:
                if is_terracotta:
                    if ry == 1 or rx == 1:
                        c = ak[6]
                    elif ry == 3 or rx == 7:
                        c = ak[4]
                    else:
                        c = ak[5]
                else:
                    if ry == 1 or rx == 1:
                        c = crm[5]
                    elif ry == 3 or rx == 7:
                        c = kn[3]
                    else:
                        c = crm[4]
            cv.set(x, y, c)

    # Helper to draw a 6x6 Japanese Yellow Tactile Paving Tile ('点字ブロック')
    # mode='line_h' (horizontal directional bars), 'line_v' (vertical directional bars), 'dots' (warning blisters)
    def draw_tactile_tile(tx: int, ty: int, mode: str) -> None:
        # Subtle recessed mortar border around each 6x6 tactile block
        for dy in range(6):
            for dx in range(6):
                px = tx + dx
                py = ty + dy
                if not (0 <= px < 64 and 1 <= py <= 30):
                    continue
                if dx == 5 or dy == 5:
                    c = yl[2]  # bottom-right tile joint bevel
                elif dx == 0 or dy == 0:
                    c = yl[4]  # top-left sunlit tile bevel
                else:
                    c = yl[3]  # yellow rubber/ceramic tile base
                cv.set(px, py, c)

        if mode == "line_h":
            # Two crisp raised horizontal guide ribs across tile
            for ry in (ty + 1, ty + 3):
                for dx in range(1, 5):
                    if 0 <= tx + dx < 64:
                        cv.set(tx + dx, ry, yl[5])
                        cv.set(tx + dx, ry + 1, orng[4] if dx == 4 else yl[3])
        elif mode == "line_v":
            # Two crisp raised vertical guide ribs down tile
            for rx in (tx + 1, tx + 3):
                for dy in range(1, 5):
                    if 1 <= ty + dy <= 30 and 0 <= rx < 64:
                        cv.set(rx, ty + dy, yl[5])
                        if 0 <= rx + 1 < 64:
                            cv.set(rx + 1, ty + dy, yl[3])
        else:
            # 2x2 grid of raised circular warning blister dots ('警告ブロック')
            for by in (ty + 1, ty + 3):
                for bx in (tx + 1, tx + 3):
                    if 0 <= bx < 64 and 1 <= by <= 30:
                        cv.set(bx, by, yl[5])
                        if bx + 1 < 64 and by + 1 <= 30:
                            cv.set(bx + 1, by + 1, orng[3])

    # 1) Continuous Horizontal Yellow Tactile Guide Line across x=0..63 at y=13..18
    # (6px tiles stepping across x = 0, 6, 12, 18, 24, 30, 36, 42, 48, 54, 60)
    for tx in range(0, 64, 6):
        if tx in (24, 30):
            continue  # central junction gets warning blister tiles below
        draw_tactile_tile(tx, 13, "line_h")

    # 2) Crossing Vertical Yellow Tactile Guide Branch (x=26..37, y=1..30)
    # Twin-width crosswalk approach tactile path + central warning blister junction!
    for ty in (1, 7, 19, 25):
        mode = "dots" if ty in (1, 25) else "line_v"
        draw_tactile_tile(26, ty, mode)
        draw_tactile_tile(32, ty, mode)

    # Central 2x1 Warning Blister Junction Tiles where horizontal & vertical tactile paths cross!
    draw_tactile_tile(24, 13, "dots")
    draw_tactile_tile(30, 13, "dots")
    draw_tactile_tile(36, 13, "dots")

    cv.save("jp-j15-crosswalk-st-d")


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
        "J15 Train Station Interior - Batch j15_b08 Station Plaza, Rotary, Bike Rack & Info Kiosk (4x QA + 1x | fable-city.json)",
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
    gen_station_arch_f()
    gen_station_plaza_m()
    gen_taxi_stand_pole()
    gen_bus_rotary_stop()
    gen_bike_parking_2t()
    gen_tourist_info_bt()
    gen_station_smoke_a()
    gen_station_flower_b()
    gen_station_map_ksk()
    gen_crosswalk_st_d()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
