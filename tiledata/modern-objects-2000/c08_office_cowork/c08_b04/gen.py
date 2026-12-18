#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c08_office_cowork — Batch c08_b04 (로비 리셉션·출입게이트·안내데스크 10종)

Strictly adheres to:
- 100% locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha only: {0, 255} (av=0)
- Zero pure black #000000 (0px); colored material outlines only
- Form-Class A/B/C physical-depth 3/4 top-down orthographic perspective
  (zero isometric side walls, zero 1-point perspective trapezoids)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, colors in data["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed.add((r, g, b))
    return ramps, allowed


P, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def outline_rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)


def validate_image(name: str, img: Image.Image) -> None:
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            assert a in (0, 255), f"{name}: binary alpha violation at ({x},{y}) a={a}"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black violation at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: palette violation at ({x},{y}) {(r,g,b)}"


# ---------------------------------------------------------------------------
# 1. mo2k-c08-reception-desk (4x2 = 64x32, Class B)
# Sleek white-marble and warm-wood corporate lobby reception counter with
# slim dual monitors, orchid pot, and badge tray
# ---------------------------------------------------------------------------
def build_reception_desk() -> Image.Image:
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["steel"]
    ku = P["kuro"]
    yl = P["yellow"]
    cr = P["cream"]
    fo = P["foliage"]
    pk = P["pink"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    asph = P["asphalt"]

    # Bottom-right opaque ground shadow
    c.rect(5, 30, 61, 30, asph[0])
    c.rect(8, 31, 60, 31, asph[0])
    c.vline(61, 27, 30, asph[0])

    # Recessed stainless steel plinth toe-kick (x=4..59, y=28..29)
    c.rect(4, 28, 59, 29, st[1])
    c.hline(5, 35, 28, st[3])
    c.hline(36, 58, 28, st[2])
    c.hline(4, 59, 29, st[0])

    # Main counter architectural envelope: x=3..60 (strictly vertical outer walls)
    # Left elevated white-marble guest counter & pier (x=3..24) + full-width marble front wrap + right marble pier (x=52..60)
    # Center recessed receptionist walnut work deck (x=25..51, y=9..13)
    c.hline(3, 24, 8, wh[1])
    c.hline(25, 51, 8, wd[1])
    c.hline(52, 60, 8, wh[1])

    # 6px 3/4 top planes (y=9..14)
    # Left white-marble transaction deck (x=4..24, y=9..14)
    c.rect(4, 9, 24, 14, wh[5])
    c.hline(4, 22, 9, wh[6])
    c.hline(4, 18, 10, wh[6])
    # Subtle natural marble veins on left top
    for vx, vy in [(7, 11), (8, 11), (9, 12), (10, 12), (15, 10), (16, 11), (17, 11), (21, 13), (22, 13)]:
        c.px(vx, vy, cw[3])
    c.px(11, 13, wh[3])

    # Center recessed warm-walnut desk surface (x=25..51, y=9..12) + front marble transaction ledge (y=13..14)
    c.vline(24, 9, 12, wh[3])  # 3D inner marble step-down edge
    c.rect(25, 9, 51, 12, wd[4])
    c.vline(25, 9, 12, wd[1])  # inner drop shadow from elevated left marble counter
    c.hline(26, 48, 9, cd[4])
    c.hline(26, 42, 10, cd[4])
    # Subtle keyboard/mat & desk pad under dual monitors
    c.rect(30, 11, 46, 12, ku[2])
    # Front raised marble wrap ledge across center (x=25..51, y=13..14)
    c.hline(25, 51, 12, wh[2])  # inner step shadow
    c.rect(25, 13, 51, 14, wh[5])
    c.hline(25, 45, 13, wh[6])
    for vx in (29, 30, 38, 39, 46):
        c.px(vx, 14, cw[3])

    # Right white-marble pier top (x=52..59, y=9..14)
    c.rect(52, 9, 59, 14, wh[4])
    c.hline(52, 57, 9, wh[5])
    for vx, vy in [(54, 11), (55, 12), (56, 12), (58, 13)]:
        c.px(vx, vy, cw[2])

    # Crisp 1px front marble overhang highlight at y=15
    c.hline(4, 50, 15, wh[6])
    c.hline(51, 59, 15, wh[5])

    # Left white-marble vertical pier (x=3..12, y=16..27)
    c.rect(4, 16, 11, 27, wh[5])
    c.vline(4, 16, 27, wh[6])
    c.vline(11, 16, 27, wh[3])
    c.vline(12, 16, 27, wh[1])
    # Marble diagonal veining on left pier
    for vx, vy in [(5, 18), (6, 19), (7, 19), (8, 20), (9, 21), (6, 24), (7, 25), (8, 25), (10, 26)]:
        c.px(vx, vy, cw[3])
    for vx, vy in [(7, 20), (9, 22), (8, 26)]:
        c.px(vx, vy, wh[2])

    # Right white-marble vertical pier (x=52..60, y=16..27)
    c.vline(52, 16, 27, wh[2])
    c.rect(53, 16, 59, 27, wh[4])
    c.vline(53, 16, 27, wh[5])
    c.vline(58, 16, 27, wh[3])
    c.vline(59, 16, 27, wh[2])
    for vx, vy in [(54, 18), (55, 19), (56, 20), (55, 23), (56, 24), (57, 25)]:
        c.px(vx, vy, cw[2])

    # Strictly vertical outer left & right outlines
    c.vline(3, 9, 28, wh[0])
    c.vline(60, 9, 28, wh[0])

    # Center recessed architectural warm-wood slatted front panel (x=13..51, y=16..27)
    # Warm LED under-counter cove glow at y=16..17
    c.hline(13, 51, 16, yl[5])
    c.hline(15, 48, 16, cr[6])
    for x in range(13, 52):
        is_groove = (x - 13) % 3 == 2
        if is_groove:
            c.px(x, 17, wd[2])
            c.vline(x, 18, 27, wd[1])
            c.px(x, 27, wd[0])
        else:
            # Warm top-to-bottom LED wash on walnut slats
            c.px(x, 17, cd[6])
            c.px(x, 18, cd[5])
            c.vline(x, 19, 22, cd[4] if (x - 13) % 3 == 0 else wd[5])
            c.vline(x, 23, 25, wd[4] if (x - 13) % 3 == 0 else wd[3])
            c.vline(x, 26, 27, wd[3] if (x - 13) % 3 == 0 else wd[2])
    c.hline(3, 60, 27, ku[1])

    # --- Class B Upper Props ---
    # 1) Graceful Orchid Pot on left marble counter (x=5..12, y=1..12)
    # Ceramic charcoal pot (x=7..11, y=9..12)
    c.rect(7, 9, 11, 12, ku[2])
    c.hline(7, 10, 9, ku[4])
    c.vline(7, 9, 12, ku[3])
    c.vline(11, 9, 12, ku[0])
    c.hline(7, 11, 12, ku[0])
    c.hline(8, 12, 13, cw[3])  # small contact shadow on marble
    # Deep green base orchid leaves
    for lx, ly, col in [(6, 8, fo[2]), (7, 8, fo[4]), (8, 8, fo[3]), (10, 8, fo[3]), (11, 8, fo[2]), (12, 9, fo[1])]:
        c.px(lx, ly, col)
    # Arching slender stem + white/pink orchid blooms (y=1..7)
    for sx, sy in [(9, 7), (9, 6), (8, 5), (8, 4), (9, 3), (10, 2)]:
        c.px(sx, sy, fo[2])
    # Blossoms
    blooms = [(7, 4), (9, 2), (11, 3), (11, 5)]
    for bx, by in blooms:
        c.px(bx, by, pk[4])
        c.px(bx - 1, by, wh[6])
        c.px(bx + 1, by, wh[5])
        c.px(bx, by - 1, wh[6])
    c.px(7, 5, pk[3])
    c.px(12, 4, pk[2])

    # 2) Visitor Badge Tray on guest marble ledge (x=15..23, y=10..13)
    c.rect(15, 10, 23, 13, ku[1])
    c.outline_rect(15, 10, 23, 13, ku[0])
    c.hline(15, 22, 10, ku[3])
    # 3 crisp visitor passes with colored lanyards
    for bx, lcol in [(16, bl[4]), (19, tl[4]), (21, bl[3])]:
        c.px(bx, 11, wh[6])
        c.px(bx + 1, 11, wh[5])
        c.px(bx, 12, lcol)

    # 3) Slim Dual LCD Monitors on recessed receptionist desk (x=28..48, y=3..11)
    # Class B physical depth: 1px slim bezel top edge, NO thick box top!
    for mx in (28, 39):
        # Monitor panel (width 9px: mx..mx+8, height y=3..9)
        c.outline_rect(mx, 3, mx + 8, 9, ku[0])
        c.hline(mx + 1, mx + 7, 3, ku[4])  # 1px slim top bezel highlight
        # Sleek brushed space-grey back housing with crisp metallic logo & stand
        c.rect(mx + 1, 4, mx + 7, 8, ku[2])
        c.hline(mx + 1, mx + 5, 4, ku[3])
        c.px(mx + 4, 5, cw[5])  # crisp silver corporate monitor emblem dot
        c.px(mx + 7, 8, tl[4])  # tiny cyan power LED
        # Slim aluminum monitor stand neck & foot (mx+3..mx+5, y=7..11)
        c.vline(mx + 4, 7, 10, st[5])
        c.vline(mx + 5, 8, 10, st[2])
        c.hline(mx + 3, mx + 5, 11, st[4])

    # Small guest sign-in tablet / RFID pad on right marble pier (x=53..57, y=10..13)
    c.rect(53, 10, 57, 13, ku[1])
    c.rect(54, 11, 56, 12, gl[5])
    c.px(54, 11, cw[5])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c08-speedgate-turn (3x2 = 48x32, Class C)
# Brushed stainless corporate lobby security flap turnstile with glowing
# green RFID badge reader and clear glass wings
# ---------------------------------------------------------------------------
def build_speedgate_turn() -> Image.Image:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    gr = P["green"]
    gl = P["glass"]
    asph = P["asphalt"]

    # Ground shadow under both pedestals + soft shadow line beneath clear glass wings
    pv = P["pavement"]
    c.rect(4, 28, 16, 29, asph[0])
    c.rect(33, 28, 45, 29, asph[0])
    c.hline(17, 22, 27, pv[1])
    c.hline(25, 30, 27, pv[1])

    # Build left (x=3..14) and right (x=33..44) brushed-stainless security pedestals
    for px0 in (3, 33):
        px1 = px0 + 11  # width 12px, strictly vertical outer edges
        # Top outline y=5
        c.hline(px0 + 1, px1 - 1, 5, st[1])
        c.px(px0, 6, st[1])
        c.px(px1, 6, st[0])

        # 6px 3/4 top reader deck (y=6..11)
        c.rect(px0 + 1, 6, px1 - 1, 11, st[5])
        c.hline(px0 + 1, px1 - 2, 6, st[6])
        c.vline(px1 - 1, 6, 11, st[4])

        # Flush black tempered-glass RFID reader pad (px0+2..px1-2, y=7..10)
        c.rect(px0 + 2, 7, px1 - 2, 10, ku[0])
        c.hline(px0 + 3, px1 - 3, 7, ku[2])
        # Glowing emerald green RFID contactless target ring on top reader
        c.rect(px0 + 4, 8, px0 + 7, 9, gr[4])
        c.px(px0 + 5, 8, gr[5])
        c.px(px0 + 6, 9, gr[3])

        # Crisp 1px bright stainless front nose edge at y=12
        c.hline(px0 + 1, px1 - 2, 12, cw[5])
        c.px(px1 - 1, 12, st[5])

        # Vertical brushed-stainless front pedestal body (y=13..26)
        for y in range(13, 27):
            c.px(px0 + 1, y, st[5])
            c.px(px0 + 2, y, cw[4] if y < 22 else st[5])
            c.px(px0 + 3, y, st[5])
            c.px(px0 + 4, y, st[4])
            c.px(px0 + 5, y, st[4])
            c.px(px0 + 6, y, st[4])
            c.px(px0 + 7, y, st[3])
            c.px(px0 + 8, y, st[3])
            c.px(px0 + 9, y, st[2])
            c.px(px0 + 10, y, st[2])

        # Front dark LED indicator window with glowing green entry arrow (y=15..20)
        c.rect(px0 + 3, 15, px0 + 8, 20, ku[0])
        c.hline(px0 + 3, px0 + 8, 21, st[5])
        # Upward green entry arrow
        c.hline(px0 + 5, px0 + 6, 16, gr[5])
        c.hline(px0 + 4, px0 + 7, 17, gr[4])
        c.hline(px0 + 5, px0 + 6, 18, gr[4])
        c.hline(px0 + 5, px0 + 6, 19, gr[3])

        # Recessed dark steel plinth base (y=27..28)
        c.rect(px0 + 1, 27, px1 - 1, 28, st[1])
        c.hline(px0 + 1, px0 + 6, 27, st[2])
        c.hline(px0, px1, 28, st[0])

        # Strictly vertical outer left/right edges
        c.vline(px0, 6, 28, st[1])
        c.vline(px1, 6, 28, st[0])

    # --- Retractable Clear Tempered-Glass Flap Wings (Class C slim panels) ---
    # Left wing: x=15..22, Right wing: x=25..32 (2px center safety gap x=23..24)
    # Left wing
    c.vline(15, 13, 24, ku[1])  # dark retraction slot seam
    c.rect(16, 12, 22, 24, gl[4])
    c.hline(16, 22, 11, cw[5])  # crisp 1px top polished glass edge
    c.vline(22, 12, 24, gl[6])  # inner vertical polished bevel
    c.hline(16, 22, 24, gl[2])  # bottom glass edge
    # Diagonal specular glass reflection streaks
    for dx, dy in [(17, 14), (18, 15), (19, 16), (20, 17), (17, 19), (18, 20), (19, 21)]:
        c.px(dx, dy, gl[6])
    for dx, dy in [(16, 22), (17, 23), (18, 23), (19, 23)]:
        c.px(dx, dy, gl[3])
    # Brushed steel hinge clamps
    c.rect(15, 14, 16, 15, st[4])
    c.rect(15, 21, 16, 22, st[3])

    # Right wing
    c.vline(32, 13, 24, ku[1])  # dark retraction slot seam
    c.rect(25, 12, 31, 24, gl[4])
    c.hline(25, 31, 11, cw[5])  # crisp 1px top polished glass edge
    c.vline(25, 12, 24, gl[6])  # inner vertical polished bevel
    c.hline(25, 31, 24, gl[2])  # bottom glass edge
    for dx, dy in [(27, 14), (28, 15), (29, 16), (30, 17), (27, 19), (28, 20), (29, 21)]:
        c.px(dx, dy, gl[6])
    for dx, dy in [(28, 23), (29, 23), (30, 23), (31, 22)]:
        c.px(dx, dy, gl[3])
    # Brushed steel hinge clamps
    c.rect(31, 14, 32, 15, st[3])
    c.rect(31, 21, 32, 22, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c08-visitor-kiosk (2x3 = 32x48, Class B)
# Modern standing white-and-black lobby visitor registration kiosk with
# slim tablet screen and badge printer slot
# ---------------------------------------------------------------------------
def build_visitor_kiosk() -> Image.Image:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    gr = P["green"]
    gl = P["glass"]
    tl = P["teal"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(6, 45, 27, 46, asph[0])
    c.vline(27, 43, 45, asph[0])

    # Heavy brushed-steel floor base plate (x=5..26, y=42..45)
    c.hline(5, 26, 41, st[1])
    c.rect(6, 42, 25, 43, st[4])
    c.hline(6, 20, 42, st[5])
    c.hline(6, 24, 44, st[6])  # front base bevel highlight
    c.px(25, 44, st[3])
    c.vline(5, 42, 45, st[1])
    c.vline(26, 42, 45, st[0])
    c.hline(5, 26, 45, st[0])

    # Lower monolith standing column (x=7..24, y=31..41, strictly vertical sides)
    c.vline(7, 31, 41, wh[0])
    c.vline(24, 31, 41, wh[0])
    for y in range(31, 42):
        c.px(8, y, wh[6])
        c.px(9, y, wh[5])
        c.px(10, y, wh[5])
        c.px(11, y, wh[4])
        # Center black anodized accent spine (x=12..19)
        c.px(12, y, ku[0])
        c.px(13, y, ku[2])
        c.px(14, y, ku[1])
        c.px(15, y, ku[1])
        c.px(16, y, ku[1])
        c.px(17, y, ku[1])
        c.px(18, y, ku[0])
        c.px(19, y, ku[0])
        # Right white column cheek
        c.px(20, y, wh[4])
        c.px(21, y, wh[3])
        c.px(22, y, wh[3])
        c.px(23, y, wh[2])
    # Subtle green vertical status indicator LED strip on black spine
    c.vline(15, 35, 38, gr[4])
    c.vline(16, 35, 38, gr[3])

    # Mid Projecting Scanner & Badge Printer Console Ledge (x=5..26, y=24..31)
    # 4px 3/4 shelf top (y=24..27)
    c.hline(6, 25, 23, wh[1])
    c.rect(6, 24, 25, 27, wh[5])
    c.hline(6, 21, 24, wh[6])
    c.vline(25, 24, 27, wh[3])
    # Illuminated cyan QR / ID scanner window set into right side of shelf top (x=18..23, y=25..26)
    c.rect(18, 25, 23, 26, ku[0])
    c.rect(19, 25, 22, 26, gl[5])
    c.px(19, 25, gl[6])
    c.px(22, 26, tl[4])
    # Crisp 1px front console edge at y=28
    c.hline(6, 24, 28, wh[6])
    c.px(25, 28, wh[4])
    # Printer fascia (y=29..31)
    c.rect(6, 29, 25, 31, ku[1])
    c.hline(6, 25, 31, ku[0])
    c.vline(5, 24, 31, wh[0])
    c.vline(26, 24, 31, ku[0])
    # Badge printer dispensing slot on left (x=8..15, y=29..30)
    c.rect(8, 29, 15, 30, ku[0])
    c.hline(8, 15, 29, st[3])
    # Crisp 3D drop shadow cast by hanging printed visitor badge onto pedestal
    c.vline(15, 31, 35, ku[0])
    c.hline(10, 11, 35, wh[2])
    c.hline(12, 15, 35, ku[0])
    # Freshly printed visitor ID badge sticking out of printer slot (x=9..14, y=30..34)
    c.outline_rect(9, 30, 14, 34, st[2])
    c.rect(10, 30, 13, 33, wh[6])
    c.hline(10, 13, 30, bl[3])  # blue VISITOR header band on printed card
    c.px(10, 32, bl[4])          # mini photo square
    c.px(12, 32, ku[3])          # mini text line

    # Upper Slim Touchscreen Tablet Head (x=6..25, y=3..23) — Class B slim profile!
    c.hline(7, 24, 2, wh[1])
    # 2px slim top edge (y=3..4) — no bulky CRT box!
    c.hline(7, 23, 3, wh[6])
    c.px(24, 3, wh[4])
    c.hline(7, 24, 4, cw[4])
    # Strictly vertical white side casing + sleek black glass bezel (y=5..23)
    c.vline(6, 3, 23, wh[0])
    c.vline(7, 5, 23, wh[5])
    c.vline(24, 5, 23, wh[3])
    c.vline(25, 3, 23, wh[0])
    c.rect(8, 5, 23, 23, ku[0])
    c.outline_rect(8, 5, 23, 22, ku[1])
    # Built-in top camera lens & green ring dot
    c.px(15, 6, gl[5])
    c.px(16, 6, ku[3])

    # Crisp Bright Interactive Registration Screen UI (x=9..22, y=7..21)
    c.rect(9, 7, 22, 21, wh[6])
    # Top royal-blue app header bar (y=7..9)
    c.rect(9, 7, 22, 9, bl[2])
    c.hline(9, 22, 7, bl[3])
    # Mini white pixel UI title bars ("WELCOME")
    for tx in (11, 13, 14, 16, 17, 19, 20):
        c.px(tx, 8, wh[6])
    # Left visitor portrait card (x=10..14, y=11..16)
    c.rect(10, 11, 14, 16, cw[4])
    c.hline(11, 13, 12, bl[3])  # head icon
    c.px(12, 13, bl[3])
    c.hline(11, 13, 15, bl[4])  # shoulders icon
    # Right registration form lines (x=16..21, y=11..16)
    c.hline(16, 21, 11, cw[2])
    c.hline(16, 20, 13, cw[3])
    c.hline(16, 21, 15, cw[2])
    # Prominent glowing green "CHECK IN" CTA button (x=10..21, y=18..20)
    c.rect(10, 18, 21, 20, gr[3])
    c.hline(10, 21, 18, gr[4])
    for tx in (12, 13, 15, 16, 18, 19):
        c.px(tx, 19, wh[6])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c08-lobby-logo-wall (4x3 = 64x48, Class B)
# Architectural wood-slat corporate lobby feature wall with backlit glowing
# geometric emblem and clean typography bar
# ---------------------------------------------------------------------------
def build_lobby_logo_wall() -> Image.Image:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ku = P["kuro"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["straw"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 62, 46, asph[0])
    c.vline(62, 42, 45, asph[0])

    # Architectural shallow wall envelope: x=2..61 (strictly vertical outer walls)
    # Top dark-bronze/walnut architectural cornice cap (y=2..6, Class B 3px top plane + 1px front rim)
    c.hline(2, 61, 2, dw[0])
    c.rect(3, 3, 60, 5, dw[3])
    c.hline(3, 52, 3, dw[4])
    c.hline(3, 60, 6, cd[4])  # crisp 1px front trim

    # Dark architectural steel/bronze vertical end channels (x=2..3 and x=60..61, y=3..39)
    c.vline(2, 3, 39, ku[0])
    c.vline(3, 6, 39, ku[2])
    c.vline(60, 6, 39, ku[1])
    c.vline(61, 3, 39, ku[0])

    # Vertical architectural warm walnut/cedar wood slats (x=4..59, y=7..39)
    # With warm linear LED grazing light washing down from y=7..10
    for x in range(4, 60):
        mod = (x - 4) % 3
        if mod == 2:
            # Deep acoustic shadow channel between wood slats
            c.px(x, 7, wd[2])
            c.px(x, 8, dw[2])
            c.vline(x, 9, 39, dw[0])
        else:
            # 2px sculpted wood slat (left pixel brighter than right pixel)
            is_left = mod == 0
            c.px(x, 7, yl[5] if is_left else cr[5])   # warm LED cove wash
            c.px(x, 8, cd[6] if is_left else cd[5])
            c.px(x, 9, cd[5] if is_left else cd[4])
            c.vline(x, 10, 16, cd[4] if is_left else wd[5])
            c.vline(x, 17, 29, wd[5] if is_left else wd[4])
            c.vline(x, 30, 39, wd[4] if is_left else wd[3])

    # Warm amber halo backlight cast onto the wood slats behind the emblem & wordmark
    # Keep halo warm amber/cedar (NOT near-white yellow) so the white-gold emblem pops razor-sharp!
    for y in range(12, 33):
        for x in range(7, 26):
            dist = abs(x - 16) + abs(y - 22)
            if dist <= 12:
                mod = (x - 4) % 3
                if mod == 2:
                    c.px(x, y, og[1] if dist > 9 else og[2])
                else:
                    if dist <= 8:
                        c.px(x, y, og[4])
                    elif dist <= 10:
                        c.px(x, y, cd[6])
                    else:
                        c.px(x, y, cd[5])

    for y in range(15, 26):
        for x in range(27, 56):
            mod = (x - 4) % 3
            if mod == 2:
                c.px(x, y, wd[2])
            else:
                c.px(x, y, cd[5] if mod == 0 else cd[4])

    # --- Backlit 3D Geometric Corporate Hex-Prism Emblem (x=10..22, y=15..29) ---
    # Dark-slate architectural mounting backing + razor-sharp white-gold faceted hex mark
    cx, cy = 16, 22
    # Sculpted hexagonal dark-bronze/charcoal floating backing shield so emblem has 100% contrast
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if abs(dx) <= 6 and abs(dy) <= 6 and (abs(dx) + abs(dy)) <= 9:
                c.px(cx + dx + 1, cy + dy + 1, dw[0])  # crisp 3D wall shadow
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if abs(dx) <= 6 and abs(dy) <= 6 and (abs(dx) + abs(dy)) <= 9:
                c.px(cx + dx, cy + dy, ku[1] if (dx + dy) < 0 else ku[0])

    # Bright backlit white-gold 3D geometric prism ring & inner chevron star
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            md = abs(dx) + abs(dy)
            ax, ay = abs(dx), abs(dy)
            is_outer_hex = (ax == 5 and ay <= 2) or (ay == 5 and ax <= 2) or (md in (7, 8) and ax <= 5 and ay <= 5)
            if is_outer_hex:
                col = wh[6] if (dx + dy <= 0) else yl[4]
                c.px(cx + dx, cy + dy, col)
    # Inner 3D isometric-free geometric prism facets (bright crystal diamond + horizontal bar)
    for dx, dy, col in [
        (0, -3, wh[6]), (-1, -2, wh[6]), (0, -2, cr[6]), (1, -2, yl[5]),
        (-2, -1, wh[6]), (-1, -1, wh[6]), (1, -1, yl[5]), (2, -1, yl[4]),
        (-3, 0, wh[6]), (-2, 0, cr[6]), (0, 0, P["glass"][5]), (2, 0, yl[4]), (3, 0, st[3]),
        (-2, 1, cr[5]), (-1, 1, cr[5]), (1, 1, yl[4]), (2, 1, st[3]),
        (-1, 2, cr[5]), (0, 2, yl[4]), (1, 2, st[3]), (0, 3, yl[4]),
    ]:
        c.px(cx + dx, cy + dy, col)

    # --- Clean Architectural Corporate Typography Bar (x=28..55) ---
    # Crisp 7px-tall bold pixel wordmark "NEXUS" at y=17..23
    glyphs = {
        "N": [
            "10001",
            "11001",
            "11001",
            "10101",
            "10011",
            "10011",
            "10001",
        ],
        "E": [
            "1111",
            "1000",
            "1000",
            "1110",
            "1000",
            "1000",
            "1111",
        ],
        "X": [
            "10001",
            "11011",
            "01110",
            "00100",
            "01110",
            "11011",
            "10001",
        ],
        "U": [
            "10001",
            "10001",
            "10001",
            "10001",
            "10001",
            "11011",
            "01110",
        ],
        "S": [
            "01111",
            "10000",
            "11110",
            "00011",
            "00001",
            "10001",
            "01110",
        ],
    }
    cursor_x = 28
    for ch in ["N", "E", "X", "U", "S"]:
        rows = glyphs[ch]
        gw = len(rows[0])
        # Subtle dark mount shadow first
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c.px(cursor_x + rx + 1, 17 + ry + 1, dw[1])
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c.px(cursor_x + rx, 17 + ry, wh[6] if ry < 4 else cw[5])
        cursor_x += gw + 1

    # Brushed-gold horizontal divider bar & secondary corporate subtitle blocks (y=26..29)
    c.hline(28, 54, 26, yl[4])
    c.hline(28, 42, 26, cr[5])
    for sx1, sx2 in [(28, 33), (35, 41), (43, 49)]:
        c.hline(sx1, sx2, 28, cw[4])
        c.hline(sx1, sx2, 29, dw[1])

    # Projecting Low Dark-Stone Architectural Plinth Base (x=2..61, y=40..45)
    c.hline(2, 61, 39, pv[0])
    # 3px 3/4 stone ledge top (y=40..42)
    c.rect(3, 40, 60, 42, pv[3])
    c.hline(3, 52, 40, pv[4])
    # 4 recessed architectural warm uplight spots set into plinth top
    for ux in (12, 25, 38, 51):
        c.px(ux, 41, yl[5])
        c.px(ux + 1, 41, cr[5])
    # Crisp 1px stone front edge at y=43
    c.hline(3, 58, 43, pv[5])
    c.hline(59, 60, 43, pv[4])
    # Front stone plinth fascia (y=44..45)
    c.rect(3, 44, 60, 45, pv[1])
    c.hline(2, 61, 45, pv[0])
    c.vline(2, 40, 45, pv[0])
    c.vline(61, 40, 45, pv[0])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c08-lobby-bench-mod (3x2 = 48x32, Class A)
# Contemporary tufted stone-grey modular lobby waiting bench with built-in
# walnut side shelf and magazines
# ---------------------------------------------------------------------------
def build_lobby_bench_mod() -> Image.Image:
    c = Canvas(48, 32)
    co = P["concrete"]
    pv = P["pavement"]
    wh = P["white"]
    wd = P["wood"]
    cd = P["cedar"]
    ku = P["kuro"]
    st = P["steel"]
    tl = P["teal"]
    og = P["orange"]
    bl = P["blue"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asph[0])
    c.vline(46, 26, 29, asph[0])

    # Recessed modern steel under-frame + 3 short cylindrical brushed-steel legs (y=25..29)
    c.rect(5, 25, 42, 26, ku[1])
    for lx in (5, 23, 40):
        c.vline(lx, 25, 29, st[2])
        c.vline(lx + 1, 25, 29, st[5])
        c.vline(lx + 2, 25, 29, st[3])
        c.vline(lx + 3, 25, 29, st[0])
        c.hline(lx, lx + 3, 29, st[0])

    # --- Class A Strict Rectangular Bench Volume: x=2..45, y=8..24 ---
    # Left 2/3: Tufted Stone-Grey Upholstered Modular Bench (x=2..32)
    # Right 1/3: Built-in Warm Walnut Side-Shelf Module (x=33..45)

    # Top back edge y=8
    c.hline(3, 32, 8, pv[1])
    c.hline(33, 44, 8, wd[1])

    # 8px-deep 3/4 Top Seating Deck (y=9..16)
    c.rect(3, 9, 32, 16, pv[5])
    c.hline(3, 30, 9, co[5])
    c.hline(3, 26, 10, co[5])
    # Divide into 3 plush modular square cushions (x=3..12, 13..22, 23..32)
    for sx in (12, 22):
        c.vline(sx, 9, 16, pv[3])
        c.vline(sx + 1, 9, 16, co[5])
    # Button-tufted dimples in the center of each cushion square (clean tailored 4-way pleat)
    for tx in (7, 17, 27):
        c.px(tx, 12, pv[2])      # deep button tuft center
        c.px(tx, 13, co[6])      # bottom pillow crown highlight
        c.px(tx + 1, 12, co[5])  # right pillow crown
        c.px(tx - 1, 12, pv[4])  # left pleat shade
        c.px(tx, 11, pv[4])      # top pleat shade

    # Crisp 1px front piping highlight seam at y=17
    c.hline(3, 31, 17, co[6])
    c.px(32, 17, pv[5])

    # 7px Upholstered Front Cushion Apron (y=18..24)
    c.rect(3, 18, 32, 20, pv[4])
    c.rect(3, 21, 32, 23, pv[3])
    c.hline(3, 32, 18, pv[2])  # subtle piping under-shadow
    c.hline(3, 32, 23, pv[2])
    c.hline(2, 32, 24, pv[0])
    # Vertical cushion seams continuing down front face
    for sx in (12, 22):
        c.vline(sx, 18, 23, pv[1])
        c.vline(sx + 1, 19, 22, pv[5])
    # Strictly vertical left outer outline
    c.vline(2, 9, 24, pv[0])

    # --- Right Built-in Walnut Wood Side-Shelf Module (x=33..45, y=8..24) ---
    c.vline(33, 9, 24, wd[1])  # clean join seam between upholstery & walnut
    # 8px-deep 3/4 Walnut Top Shelf (y=9..16)
    c.rect(34, 9, 44, 16, wd[5])
    c.hline(34, 43, 9, cd[5])
    c.hline(34, 41, 10, cd[4])
    c.vline(44, 9, 16, wd[4])
    # Wood grain accents
    for gx, gy in [(35, 12), (36, 12), (41, 14), (42, 14)]:
        c.px(gx, gy, wd[4])

    # Two overlapping colorful design magazines lying flat on the walnut shelf (x=35..43, y=10..15)
    # Bottom magazine (teal cover)
    c.rect(35, 11, 40, 15, tl[3])
    c.hline(35, 39, 11, tl[5])
    c.hline(35, 40, 15, wh[6])  # crisp white paper edge
    # Top overlapping magazine (warm terracotta-orange cover with white title stripe)
    c.rect(38, 10, 43, 14, og[3])
    c.hline(38, 42, 10, og[5])
    c.hline(39, 42, 11, wh[6])
    c.hline(38, 43, 14, wh[5])

    # Crisp 1px walnut front bevel edge at y=17
    c.hline(34, 43, 17, cd[6])
    c.px(44, 17, cd[4])

    # 7px Walnut Front Fascia with open lower magazine cubby slot (y=18..24)
    c.rect(34, 18, 44, 23, wd[4])
    c.hline(34, 44, 18, wd[2])
    c.vline(44, 18, 23, wd[3])
    # Open recessed cubby slot (x=35..43, y=19..22) holding rolled/stacked catalogs
    c.rect(35, 19, 43, 22, ku[0])
    c.hline(36, 40, 21, wh[5])
    c.hline(37, 42, 22, bl[4])
    c.hline(33, 45, 24, wd[0])
    # Strictly vertical right outer outline
    c.vline(45, 9, 24, wd[0])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c08-tenant-dir-board (2x3 = 32x48, Class B)
# Freestanding dark-bronze and glass office building directory board listing
# floor numbers and tenant bars
# ---------------------------------------------------------------------------
def build_tenant_dir_board() -> Image.Image:
    c = Canvas(32, 48)
    dw = P["darkwood"]
    ch = P["cha"]
    st = P["straw"]
    ku = P["kuro"]
    nv = P["navy"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    cr = P["cream"]
    gr = P["green"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(5, 45, 29, 46, asph[0])
    c.vline(29, 43, 45, asph[0])

    # Stepped wider dark-bronze floor plinth base (x=3..28, y=42..45)
    c.hline(4, 27, 41, dw[0])
    c.rect(4, 42, 27, 43, ch[2])
    c.hline(4, 22, 42, ch[3])
    c.hline(4, 26, 44, st[3])  # metallic bronze front rim
    c.px(27, 44, ch[2])
    c.hline(3, 28, 45, dw[0])
    c.vline(3, 42, 45, dw[0])
    c.vline(28, 42, 45, dw[0])

    # Main Freestanding Monolith Directory Frame: x=4..27, y=2..41 (strictly vertical sides!)
    # Class B shallow 3px 3/4 top bronze cap (y=2..4) + 1px metallic bronze front edge (y=5)
    c.hline(4, 27, 2, dw[0])
    c.rect(5, 3, 26, 4, ch[3])
    c.hline(5, 21, 3, ch[4])
    c.hline(5, 25, 5, st[4])  # crisp 1px metallic bronze front bevel
    c.px(26, 5, ch[3])

    # Strictly vertical dark-bronze frame pillars (x=4..5 and x=26..27, y=3..41)
    c.vline(4, 3, 41, dw[0])
    c.vline(5, 6, 41, ch[3])
    c.vline(26, 6, 41, ch[1])
    c.vline(27, 3, 41, dw[0])

    # Upper illuminated directory header (x=6..25, y=6..10)
    c.rect(6, 6, 25, 10, nv[0])
    c.hline(6, 25, 6, ku[0])
    # Gold building emblem dot + "DIRECTORY" micro-letter blocks at y=8
    c.rect(7, 7, 8, 9, yl[4])
    c.px(7, 7, yl[5])
    for tx in (10, 11, 13, 15, 16, 18, 20, 21, 23, 24):
        c.px(tx, 8, cr[5])
    # Metallic bronze horizontal divider rule at y=11
    c.hline(6, 25, 11, st[2])

    # Main Smoked-Glass Tenant Listing Panel (x=6..25, y=12..36)
    c.rect(6, 12, 25, 36, gl[0])
    # Subtle diagonal specular glass sheen across dark glass
    for y in range(12, 37):
        for x in range(6, 26):
            if 18 <= (x + y) <= 21 or 31 <= (x + y) <= 33:
                c.px(x, y, gl[1])

    # Vertical hairline column divider inside glass
    c.vline(10, 13, 33, gl[2])

    # 7 crisp floor rows (8F down to 1F) at y = 13, 16, 19, 22, 25, 28, 31
    floor_rows = [
        (13, yl[5], [(12, 17), (19, 24)]),
        (16, yl[4], [(12, 16), (19, 23)]),
        (19, yl[5], [(12, 18), (20, 24)]),
        (22, yl[4], [(12, 15), (17, 23)]),
        (25, yl[5], [(12, 17), (19, 22)]),
        (28, yl[4], [(12, 16), (18, 24)]),
        (31, cr[5], [(12, 18), (20, 23)]),
    ]
    for fy, fcol, bars in floor_rows:
        # Left gold floor-number badge (x=7..8, 2px tall)
        c.px(7, fy, fcol)
        c.px(8, fy, yl[3])
        c.px(7, fy + 1, yl[3])
        # Backlit crisp white/cyan tenant bars
        for idx, (bx1, bx2) in enumerate(bars):
            bcol = wh[6] if idx == 0 else cw[4]
            c.hline(bx1, bx2, fy, bcol)
            c.hline(bx1, bx2 - 1, fy + 1, gl[3])

    # Bottom "YOU ARE HERE / LOBBY" footer bar inside glass (y=34..35)
    c.hline(7, 24, 34, gl[2])
    c.px(8, 35, gr[5])  # glowing emerald locator dot
    c.px(9, 35, gr[3])
    c.hline(11, 18, 35, gl[5])

    # Lower brushed dark-bronze architectural apron (x=6..25, y=37..41)
    c.hline(6, 25, 37, st[2])
    c.rect(6, 38, 25, 41, ch[1])
    c.outline_rect(7, 38, 24, 40, dw[2])
    c.hline(8, 22, 39, ch[2])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c08-umbrella-dryer (1x2 = 16x32, Class A)
# Brushed-steel office entrance automatic wet-umbrella wrapper/dryer
# dispenser with clear sleeves
# ---------------------------------------------------------------------------
def build_umbrella_dryer() -> Image.Image:
    c = Canvas(16, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    bl = P["blue"]
    gl = P["glass"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 14, 30, asph[0])
    c.vline(14, 27, 29, asph[0])

    # Class A Rectangular Dispenser Body: x=2..13 (width 12px, strictly vertical sides!)
    # 6px-deep 3/4 Top Deck (y=3..8)
    c.hline(3, 12, 3, st[1])
    c.rect(3, 4, 12, 8, st[5])
    c.hline(3, 10, 4, st[6])
    c.vline(12, 4, 8, st[4])

    # Twin recessed dark umbrella insertion U-chutes on the top deck (long & folding umbrellas)
    c.rect(4, 5, 6, 8, ku[0])
    c.hline(4, 6, 5, bl[4])  # blue guide lip
    c.rect(9, 5, 11, 8, ku[0])
    c.hline(9, 11, 5, bl[3])

    # Crisp 1px bright stainless front rim at y=9 + 1px under-rim bevel shadow at y=10
    c.hline(3, 11, 9, cw[5])
    c.px(12, 9, st[5])
    c.px(5, 9, ku[1])   # front notch of left chute
    c.px(10, 9, ku[1])  # front notch of right chute
    c.hline(3, 12, 10, st[2])

    # Brushed-stainless front body (y=11..26)
    for y in range(11, 27):
        c.px(3, y, st[4])
        c.px(4, y, st[5])
        c.px(5, y, cw[4])  # vertical brushed metallic sheen
        c.px(6, y, st[5])
        c.px(7, y, st[4])
        c.px(8, y, st[4])
        c.px(9, y, st[4])
        c.px(10, y, st[3])
        c.px(11, y, st[3])
        c.px(12, y, st[2])

    # Corporate blue instructional plaque with crisp mini white umbrella icon (x=4..11, y=11..15)
    c.rect(4, 11, 11, 15, bl[2])
    c.hline(4, 11, 11, bl[3])
    # Crisp 5px umbrella canopy dome + J-handle icon
    c.hline(7, 8, 12, wh[6])
    c.hline(5, 10, 13, wh[6])
    c.px(7, 14, wh[6])
    c.px(8, 14, bl[5])

    # Vertical clear viewing window revealing stacked translucent plastic umbrella sleeves (x=5..10, y=17..25)
    c.outline_rect(5, 17, 10, 25, st[1])
    for sy in range(18, 25):
        if sy % 2 == 0:
            c.hline(6, 8, sy, cw[5])
            c.px(9, sy, gl[5])
        else:
            c.hline(6, 8, sy, gl[4])
            c.px(9, sy, gl[3])

    # Heavy dark rubber/steel bumper base (y=27..29)
    c.rect(3, 27, 12, 28, ku[1])
    c.hline(3, 8, 27, ku[2])
    c.hline(2, 13, 29, ku[0])

    # Strictly vertical outer left & right outlines
    c.vline(2, 4, 29, st[1])
    c.vline(13, 4, 29, st[0])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c08-mailroom-cubbies (3x3 = 48x48, Class A)
# Corporate office mailroom sorting cabinet with numbered cubbies stuffed
# with envelopes, parcels, and courier clipboards
# ---------------------------------------------------------------------------
def build_mailroom_cubbies() -> Image.Image:
    c = Canvas(48, 48)
    co = P["concrete"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    st_rw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    ch = P["cha"]
    pk = P["pink"]
    stl = P["steel"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 46, 46, 46, asph[0])
    c.vline(46, 42, 46, asph[0])

    # Strict Class A Cabinet: x=2..45 (width 44px, strictly vertical outer walls from y=2..45!)
    # 7px-deep 3/4 Top Cabinet Deck (y=2..8) — clean architectural warm-putty steel cabinet top
    c.hline(2, 45, 2, co[0])
    c.rect(3, 3, 44, 8, co[5])
    c.hline(3, 40, 3, co[6])
    c.hline(3, 35, 4, co[6])
    c.vline(44, 3, 8, co[4])
    # Subtle structural panel seam on top deck
    c.vline(23, 3, 8, co[4])

    # Crisp 1px bright front top edge at y=9 + 1px eave shadow at y=10
    c.hline(3, 42, 9, wh[6])
    c.hline(43, 44, 9, co[6])
    c.hline(3, 44, 10, co[1])

    # Cabinet side stiles (x=3 and x=44, y=10..43)
    c.vline(2, 2, 45, co[0])
    c.vline(3, 10, 43, co[5])
    c.vline(44, 10, 43, co[3])
    c.vline(45, 2, 45, co[0])

    # --- Upper 4x3 Numbered Mail Pigeonhole Grid (y=11..30) ---
    # 4 cubby columns: (4..12), (14..22), (24..32), (34..43)
    # 3 cubby rows: (11..16), (18..23), (25..30)
    c.rect(4, 11, 43, 30, ku[0])
    # Vertical cubby dividers at x=13, 23, 33
    for vx in (13, 23, 33):
        c.vline(vx, 11, 30, co[4])
    # Horizontal cubby shelves at y=17, 24
    for hy in (17, 24):
        c.hline(4, 43, hy, co[5])

    # Populate each of the 12 cubbies with envelopes, folders, tubes & room number tags
    col_ranges = [(4, 12), (14, 22), (24, 32), (34, 43)]
    row_ranges = [(11, 16), (18, 23), (25, 30)]

    for r_idx, (ry1, ry2) in enumerate(row_ranges):
        shelf_y = ry2 + 1
        for c_idx, (cx1, cx2) in enumerate(col_ranges):
            # Subtle inner back wall shading
            c.hline(cx1, cx2, ry1, ku[0])
            c.rect(cx1, ry1 + 1, cx2, ry2, ku[1])
            c.vline(cx1, ry1, ry2, ku[0])

            # Crisp blue room-number tag on the shelf lip directly below each cubby
            if shelf_y in (17, 24):
                c.px(cx1 + 1, shelf_y, bl[3])
                c.px(cx1 + 2, shelf_y, wh[6])

            idx = r_idx * 4 + c_idx
            if idx == 0:
                # Stack of white business letters + blue airmail top
                c.rect(cx1 + 1, ry2 - 2, cx2 - 1, ry2, wh[5])
                c.hline(cx1 + 1, cx2 - 1, ry2 - 2, wh[6])
                c.px(cx2 - 2, ry2 - 2, bl[4])
            elif idx == 1:
                # Golden manila folder + white slip
                c.rect(cx1 + 1, ry2 - 3, cx2 - 2, ry2, yl[4])
                c.hline(cx1 + 1, cx2 - 2, ry2 - 3, yl[5])
                c.hline(cx1 + 2, cx2 - 1, ry2, wh[6])
            elif idx == 2:
                # Rolled white/cyan tube + envelopes
                c.rect(cx1 + 1, ry2 - 1, cx1 + 5, ry2, wh[6])
                c.rect(cx2 - 3, ry2 - 3, cx2 - 1, ry2 - 1, tl[4])
                c.px(cx2 - 2, ry2 - 2, wh[6])
            elif idx == 3:
                # Kraft padded mailer
                c.rect(cx1 + 1, ry2 - 2, cx2 - 1, ry2, cd[4])
                c.hline(cx1 + 1, cx2 - 2, ry2 - 2, cd[5])
                c.hline(cx1 + 3, cx1 + 6, ry2 - 1, wh[6])
            elif idx == 4:
                # Upright leaning folders (blue, yellow, white)
                c.rect(cx1 + 1, ry1 + 1, cx1 + 2, ry2, bl[4])
                c.rect(cx1 + 3, ry1 + 2, cx1 + 4, ry2, yl[4])
                c.rect(cx1 + 5, ry1 + 1, cx1 + 6, ry2, wh[6])
            elif idx == 5:
                # Stacked white envelopes + pink urgent memo
                c.rect(cx1 + 1, ry2 - 2, cx2 - 1, ry2, wh[6])
                c.hline(cx1 + 2, cx2 - 2, ry2 - 1, cw[3])
                c.rect(cx1 + 2, ry2 - 3, cx1 + 5, ry2 - 3, pk[4])
            elif idx == 6:
                # Small brown parcel box inside cubby
                c.rect(cx1 + 2, ry1 + 2, cx2 - 2, ry2, cd[4])
                c.hline(cx1 + 2, cx2 - 2, ry1 + 2, cd[5])
                c.vline(cx1 + 4, ry1 + 2, ry2, st_rw[5])
            elif idx == 7:
                # Neat double letter stacks
                c.rect(cx1 + 1, ry2 - 2, cx1 + 4, ry2, wh[6])
                c.rect(cx1 + 6, ry2 - 1, cx2 - 1, ry2, st_rw[5])
            elif idx == 8:
                # Manila folders + teal binder
                c.rect(cx1 + 1, ry2 - 2, cx2 - 3, ry2, st_rw[4])
                c.hline(cx1 + 1, cx2 - 3, ry2 - 2, yl[5])
                c.rect(cx2 - 2, ry1 + 1, cx2 - 1, ry2, tl[3])
            elif idx == 9:
                # Thick stack of white mail + red/pink stamp accent
                c.rect(cx1 + 1, ry2 - 3, cx2 - 1, ry2, wh[5])
                c.hline(cx1 + 1, cx2 - 1, ry2 - 3, wh[6])
                c.hline(cx1 + 1, cx2 - 1, ry2 - 1, cw[3])
                c.px(cx2 - 2, ry2 - 3, pk[3])
            elif idx == 10:
                # Blue courier pouch
                c.rect(cx1 + 1, ry2 - 2, cx2 - 1, ry2, bl[3])
                c.hline(cx1 + 1, cx2 - 1, ry2 - 2, bl[5])
                c.hline(cx1 + 3, cx1 + 5, ry2 - 1, wh[6])
            elif idx == 11:
                # Envelopes + yellow slip
                c.rect(cx1 + 1, ry2 - 2, cx2 - 2, ry2, wh[6])
                c.hline(cx1 + 2, cx2 - 1, ry2, yl[4])

    # --- Mid Warm-Oak Sorting Counter Ledge (y=31..33) ---
    c.hline(3, 44, 31, cd[6])  # bright oak sorting ledge top lip
    c.hline(3, 44, 32, cd[4])  # oak front edge
    for cx1, _ in col_ranges:
        c.px(cx1 + 1, 32, bl[3])
        c.px(cx1 + 2, 32, wh[6])
    c.hline(4, 43, 33, ku[0])  # under-ledge shadow

    # --- Lower 3 Parcel & Courier Storage Bays (y=34..43) ---
    # Bays: (4..15), (17..29), (31..43) divided by x=16 and x=30
    c.rect(4, 34, 43, 43, ku[1])
    c.vline(16, 34, 43, co[4])
    c.vline(30, 34, 43, co[4])

    # Left bay (x=4..15): Two stacked kraft cardboard courier parcels
    # Bottom parcel (x=5..14, y=39..43)
    c.rect(5, 39, 14, 43, wd[4])
    c.hline(5, 14, 39, cd[5])
    c.vline(9, 39, 43, st_rw[5])  # packing tape
    c.rect(11, 40, 13, 42, wh[6])  # shipping label
    # Top smaller parcel (x=6..12, y=35..38)
    c.rect(6, 35, 12, 38, cd[4])
    c.hline(6, 12, 35, cd[6])
    c.vline(9, 35, 38, st_rw[5])

    # Center bay (x=17..29): Corporate blue plastic mail tote overflowing with envelopes
    c.hline(19, 27, 35, wh[6])
    c.hline(20, 26, 36, yl[5])
    c.rect(18, 37, 28, 43, bl[3])
    c.hline(18, 28, 37, bl[5])  # plastic tote rim
    c.vline(18, 37, 43, bl[4])
    c.vline(28, 37, 43, bl[2])
    c.rect(21, 39, 25, 40, wh[6])  # tote label

    # Right bay (x=31..43): Tall parcel + hanging courier clipboard!
    c.rect(32, 36, 37, 43, cd[3])
    c.hline(32, 37, 36, cd[5])
    c.rect(33, 38, 35, 40, wh[5])

    # Hanging Courier Clipboard on right side (x=37..42, y=32..39)
    c.outline_rect(37, 32, 42, 39, wd[1])
    c.rect(38, 33, 41, 38, ch[4])
    c.hline(39, 40, 32, stl[5])  # silver metal clip at top
    c.rect(38, 34, 41, 38, wh[6])  # white manifest sheet
    c.hline(39, 40, 35, stl[3])
    c.hline(39, 40, 37, bl[3])

    # Base cabinet steel kickplate (y=44..45)
    c.hline(3, 44, 44, co[2])
    c.hline(2, 45, 45, co[0])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c08-security-desk-lb (3x2 = 48x32, Class B)
# Building lobby security station with twin slim CCTV surveillance monitors,
# desk intercom, and logbook
# ---------------------------------------------------------------------------
def build_security_desk_lb() -> Image.Image:
    c = Canvas(48, 32)
    ku = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 30, 46, 31, asph[0])
    c.vline(46, 27, 30, asph[0])

    # Security Desk Base Body: x=2..45 (width 44px, strictly vertical outer walls)
    # 7px-deep 3/4 Security Console Top Deck (y=10..16)
    c.hline(2, 45, 9, ku[0])
    # Matte slate-charcoal worktop (y=10..14) + raised brushed-steel front security ledge (y=15..16)
    c.rect(3, 10, 44, 14, ku[3])
    c.hline(3, 38, 10, ku[4])
    c.hline(3, 44, 14, ku[2])
    c.rect(3, 15, 44, 16, st[4])
    c.hline(3, 38, 15, st[5])

    # Crisp 1px bright stainless front rim at y=17 + 1px eave shadow at y=18
    c.hline(3, 41, 17, cw[5])
    c.hline(42, 44, 17, st[5])
    c.hline(3, 44, 18, ku[0])

    # Front vertical armored navy-slate & brushed-steel facade (y=19..28)
    # Left & right brushed-steel corner pilasters (x=3..6 and x=41..44)
    for y in range(19, 29):
        c.px(3, y, st[4])
        c.px(4, y, st[5])
        c.px(5, y, st[3])
        c.px(6, y, ku[1])
        c.px(41, y, ku[1])
        c.px(42, y, st[3])
        c.px(43, y, st[2])
        c.px(44, y, st[1])

    # Center deep navy-slate armored panel (x=7..40, y=19..28)
    c.rect(7, 19, 40, 28, nv[1])
    c.hline(7, 40, 19, nv[2])
    c.hline(7, 40, 23, nv[0])  # architectural horizontal reveal seam
    c.hline(7, 40, 24, nv[2])

    # Gold-and-blue SECURITY Shield Emblem centered on facade (x=21..26, y=20..26)
    shield = [
        (21, 20, yl[5]), (22, 20, yl[5]), (23, 20, yl[5]), (24, 20, yl[4]), (25, 20, yl[4]), (26, 20, yl[4]),
        (21, 21, yl[5]), (22, 21, bl[4]), (23, 21, bl[4]), (24, 21, bl[3]), (25, 21, bl[3]), (26, 21, yl[4]),
        (21, 22, yl[5]), (22, 22, bl[4]), (23, 22, wh[6]), (24, 22, wh[5]), (25, 22, bl[3]), (26, 22, yl[3]),
        (21, 23, yl[4]), (22, 23, bl[3]), (23, 23, bl[4]), (24, 23, bl[3]), (25, 23, bl[2]), (26, 23, yl[3]),
        (22, 24, yl[4]), (23, 24, bl[3]), (24, 24, bl[2]), (25, 24, yl[3]),
        (23, 25, yl[4]), (24, 25, yl[3]),
    ]
    for sx, sy, scol in shield:
        c.px(sx, sy, scol)

    # Dark steel plinth base (y=29..30) & strictly vertical outer outlines
    c.hline(3, 44, 29, ku[1])
    c.hline(2, 45, 30, ku[0])
    c.vline(2, 10, 30, ku[0])
    c.vline(45, 10, 30, ku[0])

    # --- Class B Slim Security Equipment on Desk ---
    # 1) Twin Slim CCTV Surveillance Monitors (x=5..15 and x=17..27, y=3..12)
    # Class B physical depth: 1px slim top bezel (NO thick CRT block!)
    for idx, mx in enumerate((5, 17)):
        c.outline_rect(mx, 3, mx + 10, 10, ku[0])
        c.hline(mx + 1, mx + 9, 3, ku[4])  # 1px slim flat-panel top highlight
        # Quad 2x2 live CCTV camera feeds inside screen (mx+1..mx+9, y=4..9)
        c.rect(mx + 1, 4, mx + 9, 9, gl[1])
        # Top-left feed
        c.rect(mx + 1, 4, mx + 4, 6, gl[3])
        c.px(mx + 2, 5, cw[4])
        c.px(mx + 3, 5, gl[5])
        # Top-right feed
        c.rect(mx + 6, 4, mx + 9, 6, tl[2])
        c.hline(mx + 7, mx + 8, 5, tl[4])
        # Bottom-left feed
        c.rect(mx + 1, 8, mx + 4, 9, gl[2])
        c.px(mx + 2, 8, gr[4])
        # Bottom-right feed
        c.rect(mx + 6, 8, mx + 9, 9, gl[4] if idx == 0 else tl[3])
        c.px(mx + 8, 8, yl[4] if idx == 0 else cw[5])
        # 1px dark quad grid crosshair lines
        c.vline(mx + 5, 4, 9, ku[0])
        c.hline(mx + 1, mx + 9, 7, ku[0])
        # Tiny REC / status LED on bottom bezel
        c.px(mx + 9, 10, rd[4] if idx == 0 else gr[4])
        # Slim steel stand foot (y=11..12)
        c.rect(mx + 4, 11, mx + 6, 12, st[3])
        c.px(mx + 4, 11, st[5])

    # 2) Desk Gooseneck Intercom Console (x=29..34, y=5..14)
    c.rect(29, 11, 34, 14, ku[1])
    c.outline_rect(29, 11, 34, 14, ku[0])
    c.hline(30, 33, 11, ku[3])
    c.px(30, 13, gr[4])  # talk LED
    c.px(32, 13, rd[4])  # alert LED
    # Slender gooseneck microphone stem curving up
    for gx, gy in [(32, 10), (32, 9), (32, 8), (31, 7), (31, 6)]:
        c.px(gx, gy, st[5])
    c.px(30, 6, ku[2])  # foam mic tip

    # 3) Open Visitor Sign-In Logbook & Pen (x=35..43, y=10..14)
    c.rect(35, 10, 42, 14, nv[0])  # crisp dark binder cover frame
    c.rect(36, 10, 38, 13, wh[6])  # left page
    c.vline(39, 10, 13, cw[2])     # center spine crease
    c.rect(40, 10, 41, 13, wh[5])  # right page
    # Tiny ruled signature lines
    c.px(37, 11, st[3])
    c.px(37, 12, st[3])
    c.px(40, 11, st[3])
    c.px(40, 12, st[3])
    # Blue security pen beside logbook
    c.vline(43, 11, 13, bl[4])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c08-lobby-planter-lg (2x3 = 32x48, Class C)
# Architectural tall matte-white corporate planter box bursting with lush
# clustered fiddle-leaf fig foliage
# ---------------------------------------------------------------------------
def build_lobby_planter_lg() -> Image.Image:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    so = P["soil"]
    sn = P["stone"]
    wd = P["wood"]
    fo = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.rect(8, 45, 27, 46, asph[0])
    c.vline(27, 42, 45, asph[0])

    # --- Tall Architectural Matte-White Planter Box (x=7..24, y=26..45) ---
    # Strictly vertical outer sides x=7 and x=24!
    # Recessed dark brushed-steel plinth base (x=8..23, y=44..45)
    c.rect(8, 44, 23, 45, st[1])
    c.hline(8, 16, 44, st[2])
    c.hline(7, 24, 45, st[0])

    # 5px-deep 3/4 Top Planter Rim & Soil/Pebble Bed (y=26..30)
    c.hline(8, 23, 26, wh[1])
    c.rect(8, 27, 23, 30, wh[5])
    c.hline(8, 20, 27, wh[6])
    # Inner dark potting soil + decorative white/grey river pebbles (x=9..22, y=28..29)
    c.rect(9, 28, 22, 29, so[0])
    for px_x, px_y, pcol in [
        (10, 28, so[2]), (11, 29, sn[4]), (13, 29, sn[5]),
        (18, 28, sn[4]), (20, 29, sn[5]), (21, 28, so[1]),
    ]:
        c.px(px_x, px_y, pcol)

    # Crisp 1px bright white front rim edge at y=31 + 1px shadow reveal at y=32
    c.hline(8, 21, 31, wh[6])
    c.hline(22, 23, 31, wh[4])
    c.hline(8, 23, 32, wh[2])

    # Tall matte-white column body (y=33..43)
    for y in range(33, 44):
        c.px(8, y, wh[6])
        c.px(9, y, wh[6])
        c.px(10, y, wh[5])
        for x in range(11, 19):
            c.px(x, y, wh[5] if x < 16 else wh[4])
        c.px(19, y, wh[4])
        c.px(20, y, wh[3])
        c.px(21, y, wh[3])
        c.px(22, y, wh[2])
        c.px(23, y, cw[2])
    # Subtle architectural horizontal reveal seam at y=38
    c.hline(8, 23, 38, cw[3])
    c.hline(8, 19, 39, wh[6])

    # Strictly vertical planter outlines
    c.vline(7, 27, 44, wh[0])
    c.vline(24, 27, 44, wh[0])

    # --- Lush Clustered Fiddle-Leaf Fig Foliage (x=3..28, y=2..29) ---
    # Deep interior canopy core & woody stems rising from soil bed
    # Woody stems (y=19..28)
    for sy in range(21, 29):
        c.px(15, sy, wd[3])
        c.px(16, sy, wd[1])
    for sx, sy in [(13, 27), (13, 26), (12, 25), (12, 24), (18, 27), (19, 26), (19, 25)]:
        c.px(sx, sy, wd[2])

    # Deep leaf shadow pocket mass (organic non-circular silhouette!)
    shadow_blobs = [
        (11, 8, 20, 23),
        (7, 12, 24, 22),
        (9, 19, 22, 26),
    ]
    for x1, y1, x2, y2 in shadow_blobs:
        c.rect(x1, y1, x2, y2, fo[0])

    # Helper to draw a sculpted broad violin-shaped fiddle-leaf fig blade
    # Each leaf cluster has colored dark outline (fo[0]/fo[1]), rich green body,
    # sunlit crown, and central midrib vein — zero lollipop circles!
    def draw_fig_leaf(cx: int, cy: int, rx: int, ry: int, tier: str, tilt: int = 0) -> None:
        # tier: 'top' (brightest), 'mid', 'low' (shaded)
        if tier == "top":
            c_out, c_dark, c_mid, c_lit, c_vein = fo[1], fo[3], fo[4], fo[5], fo[6]
        elif tier == "mid":
            c_out, c_dark, c_mid, c_lit, c_vein = fo[0], fo[2], fo[3], fo[5], fo[6]
        else:
            c_out, c_dark, c_mid, c_lit, c_vein = fo[0], fo[1], fo[2], gr[3], fo[4]

        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                # Broad fiddle-leaf contour (slightly wider near tip)
                sx = dx - (dy * tilt) // max(1, ry)
                norm = (sx * sx) / max(1.0, (rx + 0.45) ** 2) + (dy * dy) / max(1.0, (ry + 0.45) ** 2)
                if norm <= 1.08:
                    px_x, px_y = cx + dx, cy + dy
                    if norm > 0.72:
                        c.px(px_x, px_y, c_out if (dx + dy > 0) else c_dark)
                    else:
                        if sx == 0 and abs(dy) <= ry - 1:
                            c.px(px_x, px_y, c_vein)
                        elif dx + dy <= -1:
                            c.px(px_x, px_y, c_lit)
                        elif dx + dy <= 1:
                            c.px(px_x, px_y, c_mid)
                        else:
                            c.px(px_x, px_y, c_dark)

    # Back / lower shaded fig leaves (draping slightly over rim at y=25..28)
    draw_fig_leaf(8, 24, 3, 2, "low", tilt=-1)
    draw_fig_leaf(23, 24, 3, 2, "low", tilt=1)
    draw_fig_leaf(5, 17, 3, 3, "low", tilt=-1)
    draw_fig_leaf(26, 16, 3, 3, "low", tilt=1)
    draw_fig_leaf(19, 25, 2, 2, "low", tilt=1)

    # Mid-tier lush overlapping broad fig leaves (asymmetric natural branching!)
    draw_fig_leaf(10, 21, 3, 2, "mid", tilt=-1)
    draw_fig_leaf(21, 20, 3, 3, "mid", tilt=1)
    draw_fig_leaf(7, 11, 3, 3, "mid", tilt=-1)
    draw_fig_leaf(24, 11, 3, 3, "mid", tilt=1)
    draw_fig_leaf(15, 19, 3, 3, "mid", tilt=0)
    draw_fig_leaf(19, 9, 3, 3, "mid", tilt=1)

    # Upper sunlit crown leaves (top-left warm illumination, asymmetrical twin stalks)
    draw_fig_leaf(11, 6, 3, 3, "top", tilt=-1)
    draw_fig_leaf(17, 5, 3, 3, "top", tilt=1)
    draw_fig_leaf(13, 13, 3, 3, "top", tilt=-1)
    draw_fig_leaf(19, 15, 3, 2, "mid", tilt=1)
    draw_fig_leaf(22, 6, 2, 2, "mid", tilt=1)

    # Crisp leaf tip pixels & deep crevice separation dots so every cluster reads cleanly at 1x
    for dx, dy, col in [
        (15, 2, fo[1]), (16, 2, fo[4]), (14, 3, fo[6]),
        (7, 27, fo[1]), (8, 27, fo[3]), (9, 27, fo[2]),   # left leaf overhanging white rim
        (22, 27, fo[2]), (23, 27, fo[1]),                 # right leaf overhanging white rim
        (14, 11, fo[0]), (15, 11, fo[1]), (17, 12, fo[0]),
        (11, 17, fo[0]), (18, 18, fo[0]), (16, 22, fo[0]),
    ]:
        c.px(dx, dy, col)

    return c.img


# ---------------------------------------------------------------------------
# Batch Manifest & 4x Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c08-reception-desk", 4, 2, "B", build_reception_desk),
    ("mo2k-c08-speedgate-turn", 3, 2, "C", build_speedgate_turn),
    ("mo2k-c08-visitor-kiosk", 2, 3, "B", build_visitor_kiosk),
    ("mo2k-c08-lobby-logo-wall", 4, 3, "B", build_lobby_logo_wall),
    ("mo2k-c08-lobby-bench-mod", 3, 2, "A", build_lobby_bench_mod),
    ("mo2k-c08-tenant-dir-board", 2, 3, "B", build_tenant_dir_board),
    ("mo2k-c08-umbrella-dryer", 1, 2, "A", build_umbrella_dryer),
    ("mo2k-c08-mailroom-cubbies", 3, 3, "A", build_mailroom_cubbies),
    ("mo2k-c08-security-desk-lb", 3, 2, "B", build_security_desk_lb),
    ("mo2k-c08-lobby-planter-lg", 2, 3, "C", build_lobby_planter_lg),
]


def render_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 260
    pad = 20
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 — c08_b04 (Lobby Reception, Turnstile & Directory 10pc) | 4x QA Sheet | fable-city 100% locked",
        fill=(236, 232, 224, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background (checker-neutral mid-tone so both white & dark edges read clearly)
        draw.rectangle([cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(56, 56, 72, 255), outline=(92, 92, 114, 255))

        sw, sh = img.width * scale, img.height * scale
        ox = cx0 + (cell_w - sw) // 2
        oy = cy0 + 36 + (cell_h - 60 - sh) // 2

        # Draw 16px tile grid backdrop under sprite
        for ty in range(th):
            for tx in range(tw):
                gx0 = ox + tx * 16 * scale
                gy0 = oy + ty * 16 * scale
                bg = (70, 72, 88, 255) if (tx + ty) % 2 == 0 else (62, 64, 80, 255)
                draw.rectangle([gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1], fill=bg)

        up = img.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (ox, oy))

        short_id = item_id.replace("mo2k-c08-", "")
        draw.text((cx0 + 14, cy0 + 14), f"{idx+1}. {short_id}", fill=(250, 246, 236, 255), font=font)
        draw.text(
            (cx0 + 14, cy0 + cell_h - 24),
            f"{tw}x{th} ({img.width}x{img.height}px)  Class {fclass}",
            fill=(180, 212, 224, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []

    for item_id, tw, th, fclass, builder in ITEMS:
        img = builder()
        assert img.size == (tw * 16, th * 16), f"{item_id}: size {img.size} != {(tw*16, th*16)}"
        validate_image(item_id, img)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, tw, th, fclass, img))
        print(f"OK  {item_id:26s}  {img.width:2d}x{img.height:2d}  Class {fclass}")

    render_preview_4x(rendered)
    print(f"Saved 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
