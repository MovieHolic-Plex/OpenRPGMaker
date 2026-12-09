#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J15 Japanese Train Station Interior — Batch j15_b03
(시골 무인역·목조 대합실·시골 승강장 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned rural station & platform props)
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
    ("jp-j15-inaka-wood-bench", 4, 2, "B"),
    ("jp-j15-inaka-ic-pole", 2, 3, "A"),
    ("jp-j15-inaka-ticket-bx", 2, 3, "A"),
    ("jp-j15-inaka-plat-sign", 3, 3, "A"),
    ("jp-j15-inaka-timetable", 3, 2, "A"),
    ("jp-j15-inaka-station-nt", 2, 2, "B"),
    ("jp-j15-inaka-stove-wait", 2, 3, "A"),
    ("jp-j15-inaka-wood-arch", 4, 3, "A"),
    ("jp-j15-inaka-shelter-p", 4, 3, "A"),
    ("jp-j15-inaka-cracked-pl", 3, 2, "C"),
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

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA, thickness: float = 0.24) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d = math.sqrt(dx * dx + dy * dy)
                if abs(d - 1.0) <= thickness:
                    self.set(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ---------------------------------------------------------------------------
# 1. jp-j15-inaka-wood-bench (4x2 = 64x32, Class B)
#    Weathered warm-cedar rural Japanese unmanned station waiting bench topped
#    with handmade patchwork cloth zabuton cushions. NO people.
# ---------------------------------------------------------------------------
def gen_inaka_wood_bench() -> None:
    cv = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    ap = P["asphalt"]
    nv = P["navy"]
    ak = P["aka"]
    cr = P["cream"]
    md = P["midori"]
    sw = P["straw"]
    pk = P["pink"]
    tl = P["teal"]
    wh = P["white"]
    og = P["orange"]

    # Ground contact shadow (offset down-right for top-left sun)
    cv.fill_rect(6, 27, 60, 29, ap[1])
    cv.hline(8, 59, 30, ap[1])

    # Back legs (slightly higher & darker for 3/4 depth)
    for lx in (7, 30, 54):
        cv.fill_rect(lx, 21, lx + 2, 26, dw[2])
        cv.vline(lx, 21, 26, dw[3])
        cv.vline(lx + 2, 21, 26, dw[0])

    # Lower horizontal stretcher rail connecting front/back legs
    cv.hline(8, 56, 25, wd[2])
    cv.hline(8, 56, 26, dw[1])

    # Front legs (reaching y=29, warmer lit cedar)
    for lx in (5, 29, 55):
        cv.fill_rect(lx - 1, 21, lx + 2, 29, dw[0])
        cv.fill_rect(lx, 21, lx + 1, 28, cd[2])
        cv.vline(lx, 22, 28, cd[4])
        cv.set(lx, 28, st[3])  # weathered foot scuff

    # Backrest vertical posts (3 sturdy stiles at x=5..8, 30..33, 55..58)
    for px in (5, 30, 55):
        cv.fill_rect(px, 2, px + 3, 14, dw[1])
        cv.fill_rect(px + 1, 3, px + 2, 13, wd[4])
        cv.hline(px + 1, px + 2, 3, cd[5])

    # Backrest horizontal cedar slats (2 weathered slats with open gap between)
    for sy in (4, 9):
        cv.fill_rect(4, sy, 59, sy + 3, dw[1])
        cv.hline(5, 58, sy, cd[5])        # thin 1px top plane of slat (Class B)
        cv.hline(5, 58, sy + 1, cd[4])    # warm sunlit upper slat face
        cv.hline(5, 58, sy + 2, wd[3])    # lower slat grain
        # Weathered wood knots & sun-bleached cedar grain streaks
        for gx in (11, 19, 25, 38, 46, 51):
            cv.set(gx, sy + 1, cd[3])
            cv.set(gx + 1, sy + 1, cd[6])
        cv.set(16, sy + 2, st[4])
        cv.set(43, sy + 1, st[4])

    # Deep 3/4 Seat Plank Plane (y=13..20, 8px deep! + 2px front apron y=21..22)
    cv.fill_rect(2, 13, 61, 22, dw[0])
    # 3 distinct parallel cedar seat planks across y=14..20
    # Plank 1 (back): y=14..15
    cv.hline(3, 60, 14, cd[3])
    cv.hline(3, 60, 15, cd[4])
    cv.hline(3, 60, 16, wd[2])  # plank seam
    # Plank 2 (mid): y=17..18
    cv.hline(3, 60, 17, cd[4])
    cv.hline(3, 60, 18, cd[5])
    cv.hline(3, 60, 19, wd[3])  # plank seam
    # Plank 3 (front lip): y=20 bright 1px front bevel highlight
    cv.hline(3, 60, 20, cd[6])
    # Front vertical seat apron (y=21..22)
    cv.hline(3, 60, 21, wd[3])
    cv.hline(3, 60, 22, wd[1])

    # Subtle weathered grey-cedar grain & bolt heads on exposed seat planks
    for wx in (4, 22, 23, 40, 41, 58):
        cv.set(wx, 15, st[4])
        cv.set(wx + 1, 18, cd[3])
    for bx in (6, 31, 56):
        cv.set(bx, 15, dw[2])
        cv.set(bx, 18, dw[2])

    # --- 3 Handmade Patchwork Cloth Zabuton Cushions (sitting plumply on 3/4 seat) ---
    # Cushion 1 (Left, x=8..20, y=13..19): Indigo Kasuri + Vermilion + Cream patchwork
    cv.fill_rect(8, 13, 21, 20, nv[0])  # cushion outline & cast shadow on plank
    cv.fill_rect(9, 13, 14, 15, nv[3])
    cv.fill_rect(15, 13, 19, 15, ak[4])
    cv.fill_rect(9, 16, 14, 18, cr[4])
    cv.fill_rect(15, 16, 19, 18, nv[4])
    # Kasuri tiny stitch pattern & center cotton tuft
    cv.set(11, 14, wh[5])
    cv.set(17, 14, ak[6])
    cv.set(11, 17, ak[3])
    cv.set(14, 15, wh[6])  # center tuft knot
    cv.set(14, 16, cr[5])
    # Plump 3/4 front thickness of cushion 1
    cv.hline(9, 19, 19, nv[2])
    cv.hline(10, 14, 19, cr[2])

    # Cushion 2 (Center, x=25..37, y=13..19): Matcha Green + Mustard Straw + Persimmon patchwork
    cv.fill_rect(25, 13, 38, 20, md[0])
    cv.fill_rect(26, 13, 31, 15, md[4])
    cv.fill_rect(32, 13, 36, 15, sw[4])
    cv.fill_rect(26, 16, 31, 18, og[4])
    cv.fill_rect(32, 16, 36, 18, md[3])
    cv.set(28, 14, md[6])
    cv.set(34, 14, wh[5])
    cv.set(28, 17, og[5])
    cv.set(31, 15, wh[6])  # center tuft knot
    cv.hline(26, 36, 19, md[2])
    cv.hline(26, 31, 19, og[2])

    # Cushion 3 (Right, x=43..55, y=13..19): Rose Enji + Teal Asagi + Kinari patchwork
    cv.fill_rect(43, 13, 56, 20, pk[0])
    cv.fill_rect(44, 13, 49, 15, pk[3])
    cv.fill_rect(50, 13, 54, 15, cr[5])
    cv.fill_rect(44, 16, 49, 18, tl[3])
    cv.fill_rect(50, 16, 54, 18, pk[4])
    cv.set(46, 14, pk[5])
    cv.set(52, 14, pk[2])
    cv.set(46, 17, tl[5])
    cv.set(49, 15, wh[6])  # center tuft knot
    cv.hline(44, 54, 19, pk[1])
    cv.hline(44, 49, 19, tl[1])

    cv.save("jp-j15-inaka-wood-bench")


# ---------------------------------------------------------------------------
# 2. jp-j15-inaka-ic-pole (2x3 = 32x48, Class A)
#    Standalone slim silver-and-blue Japanese rural unmanned station IC card
#    tap-in and tap-out reader pedestal.
# ---------------------------------------------------------------------------
def gen_inaka_ic_pole() -> None:
    cv = Canvas(32, 48)
    sl = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    gn = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    ap = P["asphalt"]
    cn = P["concrete"]

    # Ground shadow on platform concrete
    cv.fill_rect(8, 42, 27, 45, ap[1])
    cv.hline(10, 26, 46, ap[1])

    # Heavy bolted concrete/steel anchor plinth (x=6..25, y=39..45)
    cv.fill_rect(6, 39, 25, 45, sl[0])
    cv.fill_rect(7, 40, 24, 42, cn[4])   # 3px 3/4 concrete pad top
    cv.hline(7, 24, 42, cn[5])           # front edge highlight
    cv.fill_rect(7, 43, 24, 44, cn[2])   # front vertical curb
    # Steel flange plate & 4 corner anchor bolts
    cv.fill_rect(8, 39, 23, 41, sl[4])
    cv.hline(8, 23, 41, sl[5])
    for bx, by in ((9, 40), (22, 40)):
        cv.set(bx, by, sl[1])
        cv.set(bx, by - 1, wh[5])

    # Main slim vertical stainless & JR-blue column (x=9..22, y=24..40)
    cv.fill_rect(9, 24, 22, 40, sl[0])
    # Left lit brushed-steel trim (x=10..11) & right shaded steel trim (x=20..21)
    cv.fill_rect(10, 25, 11, 39, sl[5])
    cv.vline(10, 25, 39, sl[6])
    cv.fill_rect(20, 25, 21, 39, sl[3])
    # Center railway-blue front face (x=12..19, y=25..39)
    cv.fill_rect(12, 25, 19, 39, bl[2])
    cv.vline(12, 25, 39, bl[3])
    cv.vline(19, 25, 39, nv[1])
    # Crisp white "IC" emblem & directional band on front column
    cv.fill_rect(13, 28, 18, 32, wh[6])
    cv.vline(14, 29, 31, bl[2])          # 'I'
    cv.hline(16, 17, 29, bl[2])          # 'C'
    cv.vline(16, 29, 31, bl[2])
    cv.hline(16, 17, 31, bl[2])
    # Yellow/cyan tap-in / tap-out dual stripe & maintenance keyhole below
    cv.hline(13, 15, 34, tl[4])
    cv.hline(16, 18, 34, yl[4])
    cv.set(16, 37, sl[5])
    cv.set(16, 38, sl[1])

    # --- Upper Reader Head + Projecting 3/4 Touch Shelf (Class A) ---
    # Top stainless rain-hood horizontal top plane (x=8..23, y=4..9 -> 6px deep 3/4 top!)
    cv.fill_rect(8, 4, 23, 16, sl[0])
    cv.fill_rect(9, 5, 22, 8, sl[5])
    cv.hline(9, 21, 5, cw[4])            # top-left sheen
    cv.hline(9, 22, 9, wh[6])            # crisp 1px front lip of top plane
    cv.hline(9, 22, 10, sl[1])           # 1px eave shadow under hood

    # Recessed fare/status LCD & LED arch under rain hood (x=10..21, y=11..15)
    cv.fill_rect(10, 11, 21, 15, gl[0])
    # Green "READY / 入出場" status LED bar
    cv.hline(11, 15, 11, gn[4])
    cv.hline(16, 20, 11, bl[4])
    # Backlit cyan-blue LCD mini-screen showing digits
    cv.fill_rect(11, 13, 20, 14, gl[3])
    cv.hline(12, 14, 13, gl[6])
    cv.hline(16, 19, 13, wh[6])

    # Projecting 3/4 Angled Glowing Blue IC Tap Pad Deck (x=7..24, y=16..24 -> 7px deep deck!)
    cv.fill_rect(7, 16, 24, 25, nv[0])
    cv.fill_rect(8, 17, 23, 22, bl[3])   # blue deck top surface
    cv.hline(8, 23, 17, bl[4])
    # Glowing circular/oval translucent IC card sensor target in 3/4 ellipse
    cv.fill_ellipse(15.5, 19.5, 5.2, 2.3, bl[5])
    cv.fill_ellipse(15.5, 19.5, 3.6, 1.5, gl[6])
    # Contactless wave pixel arcs on sensor pad
    cv.hline(14, 17, 19, wh[6])
    cv.set(15, 20, bl[3])
    cv.set(16, 20, bl[3])
    # Front edge highlight & 2px front bezel of touch shelf
    cv.hline(8, 23, 23, cw[5])           # bright 1px front edge
    cv.hline(8, 23, 24, bl[2])           # front bezel lip
    cv.hline(9, 22, 25, nv[0])           # overhang cast shadow onto column

    cv.save("jp-j15-inaka-ic-pole")


# ---------------------------------------------------------------------------
# 3. jp-j15-inaka-ticket-bx (2x3 = 32x48, Class A)
#    Weathered green-grey metal rural train-station ticket collection drop box
#    mounted beside a small timetable frame.
# ---------------------------------------------------------------------------
def gen_inaka_ticket_bx() -> None:
    cv = Canvas(32, 48)
    md = P["midori"]
    ib = P["ibushi"]
    sl = P["steel"]
    ch = P["cha"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    pk = P["pink"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    ku = P["kuro"]
    cn = P["concrete"]
    ap = P["asphalt"]

    # Ground shadow for both coupled posts
    cv.fill_rect(6, 42, 29, 45, ap[1])
    cv.hline(8, 28, 46, ap[1])

    # Shared / paired weathered concrete base pad (x=5..27, y=40..44)
    cv.fill_rect(5, 40, 27, 44, ib[0])
    cv.fill_rect(6, 41, 26, 42, cn[4])
    cv.hline(6, 26, 42, cn[5])
    cv.hline(6, 26, 43, cn[2])

    # --- Right Side: Small Post-Mounted Fare & Timetable Frame (x=19..29, y=6..41) ---
    # Slim rusty iron post (x=23..25, y=24..41)
    cv.fill_rect(23, 24, 25, 41, ib[1])
    cv.vline(24, 24, 41, ib[4])
    cv.set(24, 33, ch[3])  # rust spot
    # Horizontal iron mounting brackets linking box post & timetable post
    cv.hline(16, 23, 18, ib[2])
    cv.hline(16, 23, 26, ib[2])

    # Small wooden/metal-hooded timetable frame (x=19..29, y=6..24)
    cv.fill_rect(19, 6, 29, 24, wd[0])
    # 4px 3/4 galvanized tin mini-hood over the small frame (y=6..9)
    cv.fill_rect(19, 6, 29, 9, ib[1])
    cv.fill_rect(20, 7, 28, 8, sl[4])
    cv.hline(20, 28, 9, sl[6])           # bright front hood lip
    cv.set(26, 8, ch[4])                 # weathered rust fleck on tin hood
    # Warm wooden frame & cream fare/schedule sheet inside (y=10..23)
    cv.fill_rect(20, 10, 28, 23, wd[3])
    cv.fill_rect(21, 11, 27, 22, cr[6])
    cv.hline(21, 27, 11, bl[3])          # blue header bar
    cv.hline(21, 27, 15, rd[3])          # red fare section bar
    for ty in (13, 17, 19, 21):
        cv.hline(22, 26, ty, cr[3])
    cv.set(22, 13, ku[2])
    cv.set(25, 17, ku[2])
    cv.set(23, 19, rd[3])

    # --- Left/Main: Weathered Celadon Green-Grey Ticket Drop Box (x=3..18, y=10..42) ---
    # Sturdy painted iron support leg (x=9..13, y=31..41)
    cv.fill_rect(9, 31, 13, 41, ib[0])
    cv.fill_rect(10, 31, 12, 41, md[2])
    cv.vline(10, 31, 41, md[4])
    cv.set(12, 37, ch[3])                # rust chip near base

    # Main Metal Drop Box (x=3..18, y=10..31) — Class A 6px 3/4 top lid!
    cv.fill_rect(3, 10, 18, 31, md[0])
    # 3/4 Top Lid Plane (x=4..17, y=11..15 -> 5px interior + 1px front bevel = 6px top!)
    cv.fill_rect(4, 11, 17, 15, md[4])
    cv.hline(4, 16, 11, md[5])
    # Chrome-rimmed dark ticket drop slot centered in 3/4 top plane
    cv.fill_rect(7, 12, 14, 14, sl[5])
    cv.hline(8, 13, 13, ku[0])           # dark ticket insertion slot
    # Weathered rust speck on corner of top lid
    cv.set(16, 12, ch[4])
    # Crisp 1px front lip highlight of top lid + 1px overhang shadow
    cv.hline(4, 17, 16, md[6])
    cv.hline(4, 17, 17, md[1])

    # Vertical Front Body of Ticket Collection Box (x=4..17, y=18..30)
    cv.fill_rect(4, 18, 15, 30, md[3])
    cv.fill_rect(15, 18, 17, 30, md[2])  # right side shade
    cv.vline(4, 18, 30, md[4])           # left sunlit edge
    # White painted vertical/horizontal plaque ("きっぷ入")
    cv.fill_rect(6, 19, 13, 24, wh[6])
    cv.hline(7, 12, 20, ku[1])           # pixel text row 1
    cv.hline(8, 11, 22, rd[3])           # red accent row 2
    # Lower glass inspection window showing collected pink & cream tickets inside!
    cv.fill_rect(6, 26, 13, 29, ku[1])
    cv.hline(7, 9, 28, pk[4])            # tiny pink magnetic/paper ticket
    cv.hline(10, 12, 28, cr[5])          # tiny cream local ticket
    cv.set(7, 27, wh[5])                 # glass glint
    # Brass padlock hanging on right side hasp (x=16..18, y=22..25)
    cv.set(16, 22, sl[5])
    cv.fill_rect(16, 23, 17, 24, yl[4])
    cv.set(16, 23, yl[5])
    # Nostalgic rust flecks along bottom seam
    cv.set(5, 30, ch[3])
    cv.set(14, 30, ch[4])

    cv.save("jp-j15-inaka-ticket-bx")


# ---------------------------------------------------------------------------
# 4. jp-j15-inaka-plat-sign (3x3 = 48x48, Class A)
#    Nostalgic slightly weathered white enamel rural Japanese railway platform
#    standing station-name sign framed by two rust-flecked iron posts.
# ---------------------------------------------------------------------------
def gen_inaka_plat_sign() -> None:
    cv = Canvas(48, 48)
    sl = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    wh = P["white"]
    cr = P["cream"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    ku = P["kuro"]
    cn = P["concrete"]
    ap = P["asphalt"]
    cd = P["cedar"]
    wd = P["wood"]

    # Cast ground shadows from both concrete footings & frame
    cv.fill_rect(5, 42, 14, 45, ap[1])
    cv.fill_rect(36, 42, 45, 45, ap[1])
    cv.hline(13, 37, 44, ap[1])

    # Twin weathered concrete foundation blocks (x=4..11 and x=36..43, y=38..44)
    for fx in (4, 36):
        cv.fill_rect(fx, 38, fx + 7, 44, cn[0])
        cv.fill_rect(fx + 1, 39, fx + 6, 41, cn[5])  # 3px 3/4 concrete top
        cv.hline(fx + 1, fx + 6, 41, cn[6])
        cv.fill_rect(fx + 1, fx + 6 if False else 42, fx + 6, 43, cn[2])
    # Fix explicit rect for front vertical face of concrete bases
    for fx in (4, 36):
        cv.fill_rect(fx + 1, 42, fx + 6, 43, cn[2])

    # Twin rust-flecked painted iron vertical posts (x=6..9 and x=38..41, y=5..39)
    for px in (6, 38):
        cv.fill_rect(px, 5, px + 3, 39, ib[0])
        cv.vline(px + 1, 6, 38, sl[5])
        cv.vline(px + 2, 6, 38, sl[3])
        # Authentic rust patches on weathered iron posts
        for ry in (12, 21, 29, 36):
            cv.set(px + 2, ry, ch[3])
            cv.set(px + 1, ry + 1, ch[4])

    # Class A Top Horizontal Protective Iron Hood / Cap Bar (x=4..43, y=4..9 -> 6px 3/4 top!)
    cv.fill_rect(4, 4, 43, 10, ib[0])
    cv.fill_rect(5, 5, 42, 8, sl[4])
    cv.hline(5, 41, 5, sl[5])
    # Rust spots & rivets across top hood plane
    for rx in (10, 18, 27, 35, 40):
        cv.set(rx, 6, ch[4])
        cv.set(rx + 1, 7, ch[3])
    cv.hline(5, 42, 9, sl[6])            # crisp 1px front lip highlight
    cv.hline(9, 38, 10, ib[1])           # 1px eave shadow cast onto enamel sign

    # --- Nostalgic White Porcelain-Enamel Station Name Signboard (x=9..38, y=10..30) ---
    cv.fill_rect(9, 10, 38, 30, ib[1])
    cv.fill_rect(10, 11, 37, 29, wh[6])
    # Subtle cream weathering & tiny rust drip streaks under upper corner bolts
    cv.hline(10, 37, 11, cr[5])
    for bx in (11, 24, 36):
        cv.set(bx, 11, ib[3])            # mounting bolt
        cv.set(bx, 12, ch[5])            # tiny rust tear streak
    cv.set(11, 13, cr[4])
    cv.set(36, 28, ch[4])

    # Crisp Kanji/Hiragana Station Name Calligraphy in Center (y=14..20, kuro[0..1])
    # Character 1 (left, x=14..18): e.g. 「山」/「木」 rural motif glyph
    cv.vline(16, 14, 20, ku[0])
    cv.hline(14, 18, 16, ku[0])
    cv.set(15, 18, ku[0])
    cv.set(17, 18, ku[0])
    cv.set(14, 19, ku[1])
    cv.set(18, 19, ku[1])
    # Character 2 (center, x=22..26): e.g. 「里」/「川」 glyph
    cv.stroke_rect(22, 14, 26, 17, ku[0])
    cv.vline(24, 14, 20, ku[0])
    cv.hline(22, 26, 20, ku[0])
    # Character 3 (right, x=30..34): hiragana/kanji glyph
    cv.hline(30, 34, 15, ku[0])
    cv.vline(31, 14, 20, ku[0])
    cv.hline(31, 34, 18, ku[0])
    cv.vline(34, 16, 20, ku[0])

    # Small hiragana/romaji reading subtitle above blue band (y=21)
    for sx in (18, 20, 23, 25, 28, 30):
        cv.set(sx, 21, ku[3])

    # Iconic JNR Kokutetsu Deep Railway-Blue Direction Bar (x=10..37, y=23..26)
    cv.fill_rect(10, 23, 37, 26, nv[2])
    cv.hline(10, 37, 23, bl[3])
    # Left white arrow ("◀ となり")
    cv.set(11, 25, wh[6])
    cv.vline(12, 24, 26, wh[6])
    cv.hline(13, 17, 25, wh[5])
    # Center red/vermilion station dot badge
    cv.fill_rect(23, 24, 25, 25, rd[4])
    # Right neighbor station name in white
    cv.hline(30, 35, 25, wh[5])

    # Lower white margin with romaji text ticks (y=27..29)
    cv.hline(19, 28, 28, ku[2])

    # Hanging Vintage Wooden Local Sightseeing Sub-Plaque below sign (x=13..34, y=32..37)
    # Suspended by two short iron rings at x=16, x=31
    cv.vline(16, 30, 32, ib[3])
    cv.vline(31, 30, 32, ib[3])
    cv.fill_rect(13, 32, 34, 37, wd[1])
    cv.fill_rect(14, 33, 33, 36, cr[5])
    cv.hline(14, 33, 33, cd[6])
    # Red hot-spring / scenic emblem + dark text bar on sub-plaque
    cv.fill_rect(15, 34, 17, 35, rd[3])
    cv.hline(19, 31, 34, ku[1])
    cv.hline(20, 29, 35, wd[3])

    cv.save("jp-j15-inaka-plat-sign")


# ---------------------------------------------------------------------------
# 5. jp-j15-inaka-timetable (3x2 = 48x32, Class A)
#    Vintage wooden-framed rural Japanese train-station departure timetable
#    showing sparse morning and evening local-line trains.
# ---------------------------------------------------------------------------
def gen_inaka_timetable() -> None:
    cv = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    md = P["midori"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Wall/mounting drop shadow below & right of cabinet frame
    cv.fill_rect(5, 28, 45, 30, ap[1])

    # Class A Thick Vintage Cedar Frame with 5px 3/4 Top Ledge/Hood (x=3..44, y=2..28)
    cv.fill_rect(3, 2, 44, 28, dw[0])
    # 5px 3/4 Horizontal Top Wooden Ledge (y=3..6 + y=7 bright front lip!)
    cv.fill_rect(4, 3, 43, 6, cd[4])
    cv.hline(4, 42, 3, cd[5])
    for gx in (9, 17, 26, 35, 40):
        cv.set(gx, 4, cd[3])
        cv.set(gx + 1, 5, cd[5])
    cv.hline(4, 43, 7, cd[6])            # 1px crisp front highlight lip
    cv.hline(6, 41, 8, dw[1])            # 1px overhang shadow onto recessed board

    # Left & right thick wooden stiles (x=4..5 and x=42..43) + bottom sill (y=26..27)
    cv.fill_rect(4, 8, 5, 27, wd[3])
    cv.vline(4, 8, 27, cd[4])
    cv.fill_rect(42, 8, 43, 27, wd[2])
    cv.hline(4, 43, 26, cd[5])           # bottom inner sill top bevel
    cv.hline(4, 43, 27, wd[2])           # bottom frame front face

    # Brass hanging brackets at top corners
    for hx in (7, 40):
        cv.set(hx, 2, yl[4])

    # --- Interior Cream Timetable Sheet (x=6..41, y=9..25) ---
    cv.fill_rect(6, 9, 41, 25, wh[6])
    cv.hline(6, 41, 9, cr[4])            # slight shadow under wood overhang

    # Top Title & Direction Header Banners (y=10..12)
    # Left half (x=7..22): Upbound Green Banner ("上り 方面")
    cv.fill_rect(7, 10, 22, 12, md[3])
    cv.hline(9, 13, 11, wh[6])
    cv.hline(16, 20, 11, cr[5])
    # Center vertical divider line (x=23..24)
    cv.fill_rect(23, 10, 24, 25, cr[3])
    # Right half (x=25..40): Downbound Vermilion/Blue Banner ("下り 方面")
    cv.fill_rect(25, 10, 40, 12, bl[2])
    cv.hline(27, 31, 11, wh[6])
    cv.hline(34, 38, 11, cr[5])

    # Hour column strip on left of each half (x=7..9 and x=25..27)
    cv.fill_rect(7, 13, 9, 25, cr[5])
    cv.fill_rect(25, 13, 27, 25, cr[5])

    # Subtle horizontal hour grid lines across sheet
    for gy in (15, 18, 21, 24):
        cv.hline(7, 22, gy, cr[4])
        cv.hline(25, 40, gy, cr[4])

    # Hour index ticks along hour columns
    for hy in (14, 17, 20, 23):
        cv.set(8, hy, ku[3])
        cv.set(26, hy, ku[3])

    # SPARSE Rural Local-Line Train Departures! (Only ~6 trains all day!)
    # Morning cluster (y=13..14: 06:15, 07:42, 08:10)
    cv.hline(11, 12, 13, ku[1])
    cv.hline(11, 12, 14, ku[1])
    cv.hline(15, 16, 14, rd[3])          # 1 morning rapid train in red
    cv.hline(29, 30, 13, ku[1])
    cv.hline(29, 30, 14, ku[1])

    # Midday rows (y=16..20): Deliberately almost completely EMPTY white space!
    # (Just a single lonely 13:20 train on one side — classic inaka local line!)
    cv.hline(29, 30, 17, ku[2])

    # Evening cluster (y=22..23: 17:35, 18:50, 20:05)
    cv.hline(11, 12, 22, ku[1])
    cv.hline(15, 16, 22, ku[1])
    cv.hline(11, 12, 23, ku[1])
    cv.hline(29, 30, 22, ku[1])
    cv.hline(29, 30, 23, rd[3])

    # Tiny yellow handwritten fare/revision memo pinned in bottom-right corner
    cv.fill_rect(35, 20, 40, 24, yl[5])
    cv.set(37, 20, rd[4])                # red thumbtack
    cv.hline(36, 39, 22, ku[3])
    cv.hline(36, 38, 23, ku[3])

    cv.save("jp-j15-inaka-timetable")


# ---------------------------------------------------------------------------
# 6. jp-j15-inaka-station-nt (2x2 = 32x32, Class B)
#    Heartwarming tiny shelf inside an unmanned rural station holding an open
#    handwritten traveler's station notebook, pen and dry-flower jar.
# ---------------------------------------------------------------------------
def gen_inaka_station_nt() -> None:
    cv = Canvas(32, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    tl = P["teal"]
    gl = P["glass"]
    yl = P["yellow"]
    pk = P["pink"]
    ms = P["moss"]
    sw = P["straw"]
    sl = P["steel"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Soft wall/floor shadow beneath corbel brackets
    cv.fill_rect(4, 27, 28, 29, ap[1])

    # Two carved wooden triangular corbel support brackets under shelf (x=5..8, x=23..26, y=21..28)
    for bx in (5, 23):
        cv.fill_rect(bx, 21, bx + 3, 27, dw[0])
        cv.fill_rect(bx + 1, 21, bx + 2, 26, wd[3])
        cv.vline(bx + 1, 22, 26, cd[4])
        # Stepped diagonal corbel carve
        cv.set(bx + 3, 26, TRANSPARENT)
        cv.set(bx + 3, 27, TRANSPARENT)
    # Back wooden wall mounting apron between brackets (x=8..23, y=21..24)
    cv.fill_rect(8, 21, 23, 24, dw[2])
    cv.hline(8, 23, 24, dw[0])

    # Slim wooden back guard rail / lip (x=2..29, y=8..10 -> Class B thin 2px back rail)
    cv.fill_rect(2, 8, 29, 10, dw[1])
    cv.hline(3, 28, 8, cd[5])
    cv.hline(3, 28, 9, wd[3])
    # Tiny wooden "駅ノート" mini-plaque pinned on left back lip (x=5..13, y=5..8)
    cv.fill_rect(5, 5, 13, 8, dw[1])
    cv.fill_rect(6, 6, 12, 7, cr[5])
    cv.hline(7, 11, 6, ku[1])

    # Generous 9px Deep 3/4 Horizontal Wooden Shelf Surface (x=2..29, y=10..20)
    cv.fill_rect(2, 10, 29, 21, dw[0])
    cv.fill_rect(3, 10, 28, 18, cd[4])
    cv.hline(3, 28, 10, wd[3])           # crease under back rail
    cv.hline(3, 28, 14, cd[3])           # wood plank seam
    cv.hline(3, 28, 15, cd[5])
    cv.hline(3, 28, 19, cd[6])           # crisp 1px front bevel highlight!
    cv.hline(3, 28, 20, wd[3])           # front vertical shelf apron

    # --- 1) Open Handwritten Traveler's Station Notebook (x=4..18, y=11..18) ---
    # Navy cloth cover border peeking around open pages
    cv.fill_rect(4, 11, 18, 18, nv[2])
    # Left open page (x=5..10, y=11..17) & Right open page (x=12..17, y=11..17)
    cv.fill_rect(5, 11, 10, 17, wh[6])
    cv.fill_rect(12, 11, 17, 17, cr[6])
    # Center spine gutter (x=11) & page thickness front edge (y=17)
    cv.vline(11, 11, 17, cr[3])
    cv.hline(5, 10, 17, cr[4])
    cv.hline(12, 17, 17, cr[4])
    # Handwritten traveler notes & tiny sketched stamp/heart on pages
    cv.hline(6, 9, 12, ku[3])
    cv.hline(6, 10, 14, ku[3])
    cv.hline(6, 8, 16, bl[3])
    cv.fill_rect(13, 12, 14, 13, rd[4])  # tiny red eki-stamp impression in notebook!
    cv.hline(13, 16, 15, ku[3])
    cv.hline(14, 16, 16, ku[3])
    # Red bookmark ribbon draping over the front edge of the shelf!
    cv.vline(11, 17, 21, rd[4])
    cv.set(12, 21, rd[3])

    # --- 2) Tethered Pen resting beside Notebook (x=19..21, y=12..17) ---
    # Fine silver bead chain from back rail
    cv.set(19, 10, sl[4])
    cv.set(20, 11, sl[5])
    # Angled teal ballpoint pen
    cv.set(20, 13, tl[4])
    cv.set(20, 14, tl[3])
    cv.set(19, 15, tl[4])
    cv.set(19, 16, wh[6])                # pen tip

    # --- 3) Small Glass Jar with Dried Wildflowers (x=22..27, y=4..16) ---
    # Dried flower bouquet rising cheerfully above jar rim (y=4..10)
    cv.vline(24, 6, 10, ms[2])           # stems
    cv.vline(25, 5, 10, sw[2])
    cv.vline(23, 7, 10, ms[3])
    # Yellow craspedia / goldenrod puffs
    cv.fill_rect(22, 5, 23, 6, yl[5])
    cv.set(22, 6, yl[3])
    cv.fill_rect(25, 4, 26, 5, yl[4])
    cv.set(25, 4, yl[5])
    # Dried pink-rose & baby's breath buds
    cv.fill_rect(26, 6, 27, 7, pk[4])
    cv.set(24, 5, wh[6])
    cv.set(27, 8, ms[4])

    # Clear glass jar sitting on right side of shelf (x=22..27, y=10..16)
    cv.fill_rect(22, 10, 27, 16, gl[2])
    cv.fill_rect(23, 11, 26, 15, gl[5])
    cv.hline(23, 26, 10, wh[6])          # 3/4 glass jar rim highlight
    cv.vline(23, 11, 15, wh[6])          # bright glass specular streak
    cv.vline(24, 12, 15, ms[3])          # stems visible through glass!
    cv.hline(23, 26, 16, gl[3])          # jar base

    cv.save("jp-j15-inaka-station-nt")


# ---------------------------------------------------------------------------
# 7. jp-j15-inaka-stove-wait (2x3 = 32x48, Class A)
#    Cozy rural northern Japanese station waiting-room round kerosene heater
#    stove topped with a steaming aluminum kettle and safety guard.
# ---------------------------------------------------------------------------
def gen_inaka_stove_wait() -> None:
    cv = Canvas(32, 48)
    sl = P["steel"]
    ib = P["ibushi"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Ground contact ellipse shadow
    cv.fill_ellipse(16.5, 42.5, 12.0, 4.2, ap[1])

    # Round steel floor drip pan / base plate (3/4 wide ellipse, x=4..27, y=36..45)
    cv.fill_ellipse(15.5, 40.5, 11.5, 4.3, ib[0])
    cv.fill_ellipse(15.5, 40.2, 10.5, 3.5, sl[3])
    cv.fill_ellipse(15.5, 39.8, 9.5, 2.9, ib[4])
    cv.stroke_ellipse(15.5, 40.2, 10.5, 3.5, sl[5], thickness=0.14)

    # Lower Cream-Enamel Kerosene Fuel Tank Ring & Cylindrical Body (x=8..23, y=21..41)
    cv.fill_ellipse(15.5, 38.8, 8.2, 2.8, kn[0])
    cv.fill_ellipse(15.5, 38.5, 7.5, 2.3, cr[4])
    # Cylindrical lower body (x=8..23, y=30..39) shaded left-to-right
    cv.fill_rect(8, 30, 23, 38, kn[0])
    cv.fill_rect(9, 30, 13, 38, cr[5])
    cv.fill_rect(14, 30, 18, 38, cr[4])
    cv.fill_rect(19, 30, 22, 38, kn[2])
    cv.vline(10, 30, 38, cr[6])          # warm enamel highlight
    # Control dial & fuel gauge indicator on lower front skirt
    cv.fill_rect(14, 34, 17, 36, ku[1])
    cv.set(15, 35, rd[4])                # ignition knob
    cv.set(19, 35, yl[4])                # fuel gauge dot

    # Middle Glowing Kerosene Combustion Chimney Window (x=9..22, y=22..30)
    cv.fill_rect(9, 22, 22, 30, ku[0])
    cv.fill_rect(10, 23, 21, 29, rd[2])
    # Cozy layered incandescent orange-gold flame core inside glass chimney!
    cv.fill_rect(11, 24, 20, 28, og[3])
    cv.fill_rect(12, 24, 19, 28, og[4])
    cv.fill_rect(13, 25, 18, 27, yl[5])
    cv.hline(14, 17, 26, wh[6])          # white-hot mantle glow center
    # Warm reflection cast down onto cream tank collar at y=30..31
    cv.hline(12, 19, 30, og[5])
    cv.hline(13, 18, 31, cr[6])

    # Stove Top Cast-Iron / Dark Enamel Plate — Proper 6px-tall 3/4 Ellipse Cap! (y=17..22)
    cv.fill_ellipse(15.5, 20.0, 7.6, 2.8, ku[0])
    cv.fill_ellipse(15.5, 19.8, 6.8, 2.2, ku[3])
    cv.stroke_ellipse(15.5, 19.8, 6.8, 2.2, ib[5], thickness=0.18)

    # --- Surrounding Chrome Wire Safety Guard Cage (x=5..26, y=18..41) ---
    # Back upper guard arc (drawn dark behind kettle base)
    for gx in range(8, 24):
        cv.set_if_empty(gx, 17, sl[3])
    # Vertical safety cage bars around front & sides
    for vx, shade in ((6, sl[4]), (10, sl[5]), (15, sl[6]), (21, sl[4]), (25, sl[3])):
        y_top = 20 if vx in (6, 25) else 22
        y_bot = 39 if vx in (6, 25) else 41
        for vy in range(y_top, y_bot + 1):
            # Keep flame glow peeking intermittently so cage feels airy 1px wire
            if vy in (25, 27) and vx == 15:
                cv.set(vx, vy, og[5])
            else:
                cv.set(vx, vy, shade)
    # Front elliptical horizontal chrome guard rings (upper ring y=21..23, mid ring y=30..32)
    for gx in range(6, 26):
        dy = 2 if 10 <= gx <= 21 else (1 if 8 <= gx <= 23 else 0)
        cv.set(gx, 20 + dy, sl[5] if gx < 19 else sl[4])
        cv.set(gx, 29 + dy, sl[5] if gx < 19 else sl[3])

    # --- Plump Steaming Aluminum Kettle Resting on Stove Top (x=10..23, y=7..19) ---
    # Kettle shadow on stove top plate
    cv.fill_ellipse(15.5, 19.2, 5.2, 1.7, ku[1])
    # Plump rounded brushed-aluminum kettle body (x=10..20, y=11..18)
    cv.fill_ellipse(15.2, 15.2, 5.3, 3.6, sl[1])
    cv.fill_ellipse(15.2, 15.0, 4.5, 3.0, sl[5])
    cv.fill_ellipse(14.2, 14.6, 2.8, 2.1, sl[6])  # bright top-left aluminum sheen
    cv.hline(13, 17, 17, yl[4])          # warm golden stove-heat reflection on kettle belly
    # Kettle 3/4 ellipse lid (y=11..13) + black bakelite knob (y=10)
    cv.fill_ellipse(15.2, 12.2, 3.2, 1.3, sl[4])
    cv.hline(13, 17, 13, wh[6])
    cv.fill_rect(15, 10, 16, 11, ku[0])
    # Arched kettle handle over top (x=11..19, y=7..11)
    cv.vline(11, 9, 12, sl[4])
    cv.vline(19, 9, 12, sl[3])
    cv.hline(12, 18, 7, ku[1])           # insulated black grip
    cv.hline(13, 17, 8, ku[2])
    # Kettle spout curving up on right (x=20..23, y=11..15)
    cv.set(20, 14, sl[4])
    cv.set(21, 13, sl[5])
    cv.set(22, 12, sl[6])
    cv.set(22, 13, sl[3])
    cv.set(23, 11, wh[6])                # spout tip

    # Cozy white pixel steam puffs rising gently from kettle spout (binary alpha 255!)
    for sx, sy, sc in (
        (24, 9, wh[6]),
        (25, 8, cw[5]),
        (24, 7, wh[5]),
        (26, 5, wh[6]),
        (25, 4, cw[4]),
        (23, 3, cw[4]),
    ):
        cv.set(sx, sy, sc)

    cv.save("jp-j15-inaka-stove-wait")


# ---------------------------------------------------------------------------
# 8. jp-j15-inaka-wood-arch (4x3 = 64x48, Class A)
#    Charming aged-timber rural Japanese station entrance doorway arch with
#    hanging wooden station plaque and warm bare bulb. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_inaka_wood_arch() -> None:
    cv = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ib = P["ibushi"]
    kw = P["kawara"]
    st = P["stone"]
    cr = P["cream"]
    wh = P["white"]
    bl = P["blue"]
    yl = P["yellow"]
    og = P["orange"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Ground shadows ONLY under left & right pillar/wicket bases (keep center x=19..44 100% open walkthrough!)
    cv.fill_rect(4, 43, 19, 46, ap[1])
    cv.fill_rect(45, 43, 60, 46, ap[1])

    # --- Overhead Class A Aged-Timber Eave Roof & Central Gable Pediment (x=2..61, y=2..18) ---
    # Strict orthographic vertical left/right outer roof edges at x=2 and x=61 (NO trapezoid!)
    # Main horizontal 3/4 roof eave plane (x=2..61, y=7..14 -> 8px deep 3/4 shingle/plank top!)
    cv.fill_rect(2, 7, 61, 16, dw[0])
    cv.fill_rect(3, 8, 60, 13, kw[2])
    # Horizontal roof course bands + vertical kawara/tin-seam ribs across 3/4 top plane
    cv.hline(3, 60, 8, kw[4])
    cv.hline(3, 60, 10, kw[3])
    cv.hline(3, 60, 12, kw[4])
    for rx in range(5, 59, 4):
        cv.vline(rx, 8, 13, kw[1])
        cv.vline(rx + 1, 8, 13, kw[5])
    # Crisp 1px front eave lip at y=14 + aged-timber lintel beam at y=15..18
    cv.hline(3, 60, 14, kw[6])
    cv.fill_rect(4, 15, 59, 18, dw[1])
    cv.hline(5, 58, 16, wd[3])
    cv.hline(5, 58, 17, wd[2])
    # Traditional wooden beam tenon pegs
    for tx in (8, 15, 48, 55):
        cv.set(tx, 16, cd[5])

    # Charming Central Low-Pitched Triangular Station Pediment Hood (x=19..44, y=2..13)
    for dy in range(0, 7):
        lx = 31 - dy * 2
        rx = 32 + dy * 2
        # Dark roof outline + 3/4 top slope visibility
        cv.hline(lx - 1, rx + 1, 2 + dy, dw[0])
        cv.hline(lx, rx, 2 + dy, kw[4] if dy < 3 else kw[3])
    # Gable wooden bargeboard trim & warm triangular cedar tympanum face (y=6..13)
    for dy in range(0, 6):
        lx = 31 - dy * 2
        rx = 32 + dy * 2
        cv.set(lx, 5 + dy, cd[5])
        cv.set(rx, 5 + dy, cd[4])
        if rx - lx >= 2:
            cv.hline(lx + 1, rx - 1, 6 + dy, wd[3])
    cv.hline(20, 43, 12, cd[6])          # crisp pediment base molding
    # Circular vintage railway emblem medallion inside triangular pediment
    cv.fill_rect(30, 7, 33, 10, yl[3])
    cv.fill_rect(31, 8, 32, 9, yl[5])

    # --- Hanging Carved Keyaki-Wood Station Name Plaque (x=24..39, y=13..21) ---
    cv.vline(26, 12, 13, ib[4])          # iron hanging hooks
    cv.vline(37, 12, 13, ib[4])
    cv.fill_rect(24, 13, 39, 21, dw[0])
    cv.fill_rect(25, 14, 38, 20, fw[4])
    cv.hline(25, 38, 14, cd[6])          # warm wood plaque top rim
    cv.fill_rect(26, 15, 37, 19, cr[5])  # light brushed signboard field
    # Crisp 3-character pixel station calligraphy ("〇〇駅")
    cv.stroke_rect(27, 16, 29, 18, ku[0])
    cv.vline(31, 15, 19, ku[0])
    cv.hline(30, 32, 17, ku[0])
    cv.fill_rect(34, 15, 36, 18, ku[0])
    cv.set(35, 16, cr[5])
    cv.set(34, 19, ku[0])
    cv.set(36, 19, ku[0])

    # --- Warm Bare Incandescent Station Bulb Hanging Under Beam (x=31..32, y=22..26) ---
    cv.vline(31, 21, 22, ku[1])          # cord
    cv.hline(31, 32, 23, yl[3])          # brass socket
    cv.fill_rect(30, 24, 33, 26, og[4])  # warm amber glow rim (opaque binary alpha!)
    cv.fill_rect(31, 24, 32, 26, yl[5])
    cv.set(31, 25, wh[6])                # bright filament core

    # --- Left & Right Aged-Timber Pillars on Carved Stone Plinths (x=4..12 & x=51..59, y=18..45) ---
    for px in (5, 52):
        # Diagonal knee-brace brackets up to lintel beam
        if px == 5:
            cv.fill_rect(12, 18, 15, 20, wd[2])
            cv.fill_rect(12, 21, 13, 22, wd[1])
        else:
            cv.fill_rect(48, 18, 51, 20, wd[2])
            cv.fill_rect(50, 21, 51, 22, wd[1])

        # Vertical aged cedar pillar shaft (y=18..40)
        cv.fill_rect(px, 18, px + 6, 40, dw[0])
        cv.fill_rect(px + 1, 18, px + 3, 39, wd[4])
        cv.fill_rect(px + 4, 18, px + 5, 39, wd[2])
        cv.vline(px + 1, 19, 39, cd[4])
        # Small blue enamel vertical notice plate on left pillar ("のりば") / cream wooden notice on right
        if px == 5:
            cv.fill_rect(px + 2, 22, px + 4, 30, bl[2])
            for ny in (23, 25, 27, 29):
                cv.set(px + 3, ny, wh[6])
        else:
            cv.fill_rect(px + 2, 23, px + 4, 29, cr[5])
            cv.vline(px + 3, 24, 28, ku[1])

        # Carved granite stone foundation block (y=39..45, 3px 3/4 stone top)
        cv.fill_rect(px - 1, 39, px + 7, 45, st[0])
        cv.fill_rect(px, 40, px + 6, 42, st[5])
        cv.hline(px, px + 6, 42, st[6])
        cv.fill_rect(px, 43, px + 6, 44, st[2])

    # --- Flanking Unmanned Wooden Ticket-Wicket Half-Gates (木製改札ラッチ, x=12..18 & x=45..51, y=29..45) ---
    # Center x=19..44 remains completely TRANSPARENT open walkthrough!
    for wx in (12, 45):
        cv.fill_rect(wx, 29, wx + 6, 45, dw[0])
        # 4px flat worn-cedar 3/4 wicket counter cap (y=30..33)
        cv.fill_rect(wx + 1, 30, wx + 5, 32, cd[5])
        cv.hline(wx + 1, wx + 5, 33, cd[6])  # smooth hand-polished front edge
        # Vertical wooden wicket slats (y=34..44)
        cv.fill_rect(wx + 1, 34, wx + 5, 44, wd[3])
        cv.vline(wx + 2, 34, 44, cd[3])
        cv.vline(wx + 3, 34, 44, dw[1])
        cv.vline(wx + 5, 34, 44, wd[2])
        cv.hline(wx + 1, wx + 5, 44, st[3])  # stone/iron floor shoe

    cv.save("jp-j15-inaka-wood-arch")


# ---------------------------------------------------------------------------
# 9. jp-j15-inaka-shelter-p (4x3 = 64x48, Class A)
#    Open-front weathered wooden rural Japanese platform rain shelter with
#    corrugated tin roof, small bench and timetable. NO people.
# ---------------------------------------------------------------------------
def gen_inaka_shelter_p() -> None:
    cv = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    tl = P["tile"]
    sl = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    gl = P["glass"]
    pv = P["pavement"]
    cn = P["concrete"]
    cr = P["cream"]
    wh = P["white"]
    md = P["midori"]
    rd = P["red"]
    bl = P["blue"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Ground shadow under platform shelter deck
    cv.fill_rect(5, 44, 61, 46, ap[1])

    # Raised Concrete/Stone Shelter Floor Slab (x=4..59, y=38..44)
    cv.fill_rect(4, 38, 59, 44, pv[0])
    cv.fill_rect(5, 39, 58, 42, pv[4])
    cv.hline(5, 58, 42, cn[5])           # slab front edge highlight
    cv.hline(5, 58, 43, pv[2])           # slab vertical curb
    # Subtle expansion joints on shelter floor
    for jx in (18, 32, 46):
        cv.vline(jx, 39, 42, pv[3])

    # --- Back Weathered Wooden Clapboard Wall inside Open-Front Shelter (x=6..57, y=17..39) ---
    cv.fill_rect(6, 17, 57, 39, dw[0])
    # Shiplap horizontal dark-cedar planks on interior back wall
    for py in range(18, 39, 3):
        cv.hline(7, 56, py, dw[2])
        cv.hline(7, 56, py + 1, wd[2])
        cv.hline(7, 56, py + 2, dw[1])

    # Two Frosted/Wired Glass Clerestory Windows in Back Wall (x=10..23 & x=40..53, y=20..26)
    for wx in (10, 40):
        cv.fill_rect(wx, 20, wx + 13, 26, dw[0])
        cv.fill_rect(wx + 1, 21, wx + 12, 25, gl[4])
        # Window mullion bar & sky daylight reflection streaks
        cv.vline(wx + 6, 21, 25, wd[2])
        cv.hline(wx + 2, wx + 4, 22, gl[6])
        cv.hline(wx + 8, wx + 10, 22, gl[6])
        cv.hline(wx + 1, wx + 12, 25, gl[3])
        cv.hline(wx + 1, wx + 12, 26, cd[4])  # interior window sill

    # Framed Local-Line Timetable & Station Notice in Center of Back Wall (x=26..37, y=19..28)
    cv.fill_rect(26, 19, 37, 28, dw[0])
    cv.fill_rect(27, 20, 36, 27, cd[4])
    cv.fill_rect(28, 21, 35, 26, wh[6])
    cv.hline(28, 31, 21, md[3])          # green header left
    cv.hline(32, 35, 21, bl[3])          # blue header right
    cv.set(29, 23, ku[1])
    cv.set(33, 23, rd[3])
    cv.set(29, 25, ku[1])
    cv.set(34, 25, ku[1])

    # --- Built-in Weathered Cedar Waiting Bench inside Shelter (x=10..47, y=31..40) ---
    # Bench legs & shadow on shelter deck
    cv.hline(11, 47, 40, pv[2])
    for lx in (12, 28, 44):
        cv.fill_rect(lx, 36, lx + 2, 40, dw[1])
        cv.vline(lx + 1, 36, 39, wd[3])
    # 5px 3/4 wooden seat plank plane (y=31..35)
    cv.fill_rect(10, 31, 47, 36, dw[0])
    cv.fill_rect(11, 32, 46, 34, cd[4])
    cv.hline(11, 46, 33, wd[3])          # two-plank seam
    cv.hline(11, 46, 35, cd[6])          # bright front seat lip
    # One cozy forgotten/community patchwork cushion on left end of bench (NO people!)
    cv.fill_rect(14, 31, 20, 34, rd[3])
    cv.fill_rect(15, 32, 19, 33, rd[4])
    cv.set(17, 32, wh[6])

    # Small Vintage Celadon-Green Metal Trash Bin / Umbrella Stand in Right Corner (x=49..54, y=32..41)
    cv.fill_rect(49, 32, 54, 41, md[0])
    cv.fill_rect(50, 33, 53, 34, md[5])  # 3/4 rim top
    cv.hline(51, 52, 33, ku[1])          # bin opening
    cv.fill_rect(50, 35, 53, 40, md[3])
    cv.vline(50, 35, 40, md[4])

    # --- Open-Front Timber Corner Pillars & Roof Rafter Beams (x=4..7 & x=56..59, y=16..43) ---
    # Deep eave shadow across top of open front
    cv.fill_rect(8, 16, 55, 18, dw[0])
    for px in (4, 56):
        cv.fill_rect(px, 16, px + 3, 43, dw[0])
        cv.vline(px + 1, 16, 42, cd[4])
        cv.vline(px + 2, 16, 42, wd[3])
        # Diagonal timber wind-braces at top of front opening
        if px == 4:
            cv.set(8, 19, wd[3])
            cv.set(9, 18, wd[3])
        else:
            cv.set(55, 19, wd[3])
            cv.set(54, 18, wd[3])
        # Concrete post shoe at bottom
        cv.fill_rect(px + 1, 41, px + 2, 43, cn[4])

    # --- Class A Corrugated Rusted Blue-Grey Tin Roof (x=2..61, y=3..16 -> 11px deep 3/4 roof!) ---
    # Strict orthographic vertical left/right edges at x=2 and x=61 (NO trapezoid!)
    cv.fill_rect(2, 3, 61, 16, ib[0])
    # Top ridge flashing bar (y=4)
    cv.hline(3, 60, 4, sl[5])
    # Corrugated galvanized blue-grey tin sheets across y=5..13 (vertical ribs every 2px!)
    for x in range(3, 61):
        is_ridge = (x % 2 == 1)
        c_upper = tl[5] if is_ridge else tl[3]
        c_lower = tl[4] if is_ridge else tl[2]
        for y in range(5, 9):
            cv.set(x, y, c_upper)
        for y in range(9, 14):
            cv.set(x, y, c_lower)
        # Wavy corrugated front eave edge at y=14!
        cv.set(x, 14, sl[6] if is_ridge else tl[3])

    # Horizontal overlapping tin sheet seam across middle of roof (y=9)
    for x in range(3, 61):
        cv.set(x, 9, tl[1] if (x % 2 == 0) else sl[4])

    # Authentic sun-baked orange-brown rust patches on corrugated tin roof
    rust_patches = [
        (9, 6, 13, 8),
        (23, 10, 28, 12),
        (44, 5, 49, 8),
        (51, 11, 55, 13),
    ]
    for x1, y1, x2, y2 in rust_patches:
        for ry in range(y1, y2 + 1):
            for rx in range(x1, x2 + 1):
                cv.set(rx, ry, ch[4] if (rx % 2 == 1) else ch[2])
    # Wood fascia beam directly beneath corrugated tin lip (y=15)
    cv.hline(3, 60, 15, wd[3])

    cv.save("jp-j15-inaka-shelter-p")


# ---------------------------------------------------------------------------
# 10. jp-j15-inaka-cracked-pl (3x2 = 48x32, Class C)
#     Walkable ground decal of cracked weathered grey rural train-platform
#     concrete with tiny green grass tufts sprouting along the edge.
# ---------------------------------------------------------------------------
def gen_inaka_cracked_pl() -> None:
    cv = Canvas(48, 32)
    ln = P["lane"]
    pv = P["pavement"]
    cn = P["concrete"]
    sw = P["straw"]
    cr = P["cream"]
    lw = P["lawn"]
    ms = P["moss"]
    yl = P["yellow"]

    # Walkable low-contrast weathered concrete/asphalt decal patch (organic scalloped outer contour)
    for y in range(2, 30):
        # Subtle organic 1..2px edge indent so it blends naturally onto platform tiles without a hard black box
        inset_l = 1 if (y in (4, 5, 14, 15, 24, 25)) else (2 if y in (2, 29) else 0)
        inset_r = 1 if (y in (6, 7, 17, 18, 26, 27)) else (2 if y in (2, 29) else 0)
        for x in range(inset_l, 48 - inset_r):
            # Soft low-contrast mottled concrete tone (strictly within lane[1..4] / pavement[3..4])
            h = (x * 7 + y * 13 + (x // 4) * 5) % 11
            if y <= 7:
                # Upper precast concrete platform coping stone blocks
                base = ln[4] if h < 4 else (ln[3] if h < 9 else cn[3])
            else:
                # Lower weathered platform asphalt-concrete slab
                base = ln[2] if h < 5 else (ln[1] if h < 8 else ln[3])
            cv.set(x, y, base)

    # Top platform edge coping stone bevel & vertical mortar joints (y=2..8)
    cv.hline(2, 45, 2, ln[5])            # sunlit platform curb edge
    cv.hline(1, 46, 8, pv[2])            # coping stone horizontal mortar seam
    for jx in (12, 24, 36):
        cv.vline(jx, 2, 8, pv[2])
        cv.vline(jx + 1, 3, 7, ln[5])

    # Faded, flaking vintage yellow-cream platform safety line (y=10..11, broken/peeling!)
    for x in range(2, 46):
        if x in (9, 10, 21, 22, 23, 34, 35):
            continue  # peeled-off paint gaps!
        c_line = sw[4] if (x % 3 != 0) else cr[3]
        cv.set(x, 10, c_line)
        if x % 4 != 1:
            cv.set(x, 11, sw[3])

    # --- Branching Weathered Concrete Hairline Cracks (low-contrast pavement[1..2] + chipped lip lane[4]) ---
    crack_1 = [
        (12, 8), (12, 9), (13, 10), (14, 11), (14, 12), (15, 13), (16, 14),
        (17, 15), (17, 16), (16, 17), (15, 18), (14, 19), (14, 20), (13, 21),
        (12, 22), (11, 23), (11, 24),
    ]
    crack_1_branch = [(17, 16), (18, 17), (19, 17), (20, 18), (21, 19), (22, 19)]
    crack_2 = [
        (36, 9), (35, 10), (35, 11), (34, 12), (33, 13), (33, 14), (34, 15),
        (35, 16), (36, 17), (37, 18), (38, 19), (38, 20), (39, 21), (40, 22),
        (41, 23), (41, 24), (42, 25), (42, 26),
    ]
    crack_2_branch = [(33, 14), (32, 15), (31, 15), (30, 16), (29, 17)]

    for path in (crack_1, crack_1_branch, crack_2, crack_2_branch):
        for idx, (cx, cy) in enumerate(path):
            cv.set(cx, cy, pv[1] if idx % 2 == 0 else pv[2])
            if cv.get(cx + 1, cy)[3] == 255:
                cv.set(cx + 1, cy, ln[4])  # subtle sunlit concrete chip beside crack

    # Lower weathered slab edge & expansion seam (y=27..29)
    cv.hline(3, 44, 28, pv[2])

    # --- Tiny Green Grass & Dandelion Weed Tufts Sprouting Along Edges & Cracks! ---
    def draw_grass_tuft(gx: int, gy: int, with_flower: bool = False) -> None:
        cv.set(gx, gy, lw[1])
        cv.set(gx - 1, gy, ms[2])
        cv.set(gx + 1, gy, lw[2])
        cv.set(gx - 1, gy - 1, lw[3])
        cv.set(gx, gy - 1, lw[4])
        cv.set(gx + 1, gy - 1, ms[3])
        cv.set(gx, gy - 2, lw[4])
        if with_flower:
            cv.set(gx + 1, gy - 2, yl[4])  # tiny wild dandelion speck!

    # Sprouting along coping seam, crack junctions, and bottom platform edge
    draw_grass_tuft(12, 8, with_flower=True)
    draw_grass_tuft(24, 8, with_flower=False)
    draw_grass_tuft(17, 16, with_flower=False)
    draw_grass_tuft(34, 15, with_flower=True)
    draw_grass_tuft(7, 28, with_flower=False)
    draw_grass_tuft(28, 28, with_flower=False)
    draw_grass_tuft(41, 26, with_flower=False)

    # Extra tiny moss/weed specks nestled in mortar seam
    for mx, my in ((11, 8), (13, 8), (25, 8), (36, 8), (37, 8), (8, 28), (27, 28)):
        cv.set(mx, my, ms[3])

    cv.save("jp-j15-inaka-cracked-pl")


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
        "J15 Train Station Interior - Batch j15_b03 Rural Unmanned Station, Waiting Room & Platform (4x QA + 1x | fable-city.json)",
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
    gen_inaka_wood_bench()
    gen_inaka_ic_pole()
    gen_inaka_ticket_bx()
    gen_inaka_plat_sign()
    gen_inaka_timetable()
    gen_inaka_station_nt()
    gen_inaka_stove_wait()
    gen_inaka_wood_arch()
    gen_inaka_shelter_p()
    gen_inaka_cracked_pl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
