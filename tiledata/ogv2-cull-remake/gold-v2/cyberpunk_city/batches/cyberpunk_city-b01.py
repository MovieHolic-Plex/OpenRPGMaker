#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch cyberpunk_city-b01 (8 items).

Every sprite is individually hand-authored with custom 3/4 top-down orthographic geometry,
distinct non-boxy silhouettes, upper-left directional lighting, rich cyberpunk material
detail (brushed dark titanium, glowing cyan/magenta/amber/emerald LEDs, holo-displays,
incense smoke, anatomical X-rays, braided high-voltage cables, backlit bottles), and
strict hunter-gate.json palette & binary alpha compliance (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "cyberpunk_city-b01_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    """Minimal pixel buffer (strictly binary alpha, zero shared box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.buf[y][x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def span(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(path)


# ==============================================================================
# 1. cp-v1-in-neon-window-shrine (32x32, 2x2 floor)
#    네온 향로 사이버 벽감 신단 — Stepped cyber-pagoda alcove shrine with
#    holographic ancestor tablet + golden halo, twin magenta neon pillars,
#    projecting altar ledge, glowing amber censer + drifting smoke wisps.
# ==============================================================================
def build_neon_window_shrine() -> Canvas:
    c = Canvas(32, 32)
    ku = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    og = P["orange"]
    ch = P["cha"]
    wh = P["white"]

    # Ground contact shadow (shifted bottom-right, stepped around feet & cable)
    c.hline(6, 28, 30, ku[0])
    c.hline(8, 29, 31, ku[0])

    # Top cyber-shrine crown / talisman crest fin (non-boxy pagoda-tech silhouette)
    c.hline(12, 19, 1, ku[0])
    c.hline(11, 20, 2, ku[1])
    c.hline(12, 19, 2, st[3])
    c.px(15, 2, og[4])
    c.px(16, 2, og[5])

    # Upper shrine hood 3/4 top plane (5px deep: y=3..7) with brushed metal & cooling slots
    c.hline(6, 25, 3, ku[0])
    c.hline(5, 26, 4, ku[0])
    c.hline(6, 25, 4, st[4])
    c.hline(5, 26, 5, st[3])
    c.hline(5, 26, 6, st[2])
    c.hline(5, 26, 7, st[4])  # crisp front top edge highlight
    c.hline(6, 13, 4, st[5])
    for vx in (8, 10, 21, 23):
        c.vline(vx, 5, 6, ku[1])
    # Side pagoda cyber-eave wings jutting out at y=6..8
    c.span(3, 6, 4, 8, ku[0])
    c.px(4, 7, rd[3])
    c.px(3, 7, pk[4])
    c.span(27, 6, 28, 8, ku[0])
    c.px(27, 7, rd[3])
    c.px(28, 7, pk[3])

    # Hood front eave fascia + talisman circuit header (y=8..9)
    c.hline(5, 26, 8, ku[1])
    c.hline(6, 25, 8, rd[1])
    c.hline(13, 18, 8, og[3])
    c.px(15, 8, og[5])
    c.px(16, 8, wh[5])
    c.hline(5, 26, 9, ku[0])  # deep eave shadow

    # Main alcove housing (y=10..19, x=5..26)
    c.span(5, 10, 26, 19, ku[0])
    c.span(6, 10, 7, 19, st[2])
    c.vline(6, 10, 19, st[3])
    c.span(24, 10, 25, 19, st[1])
    c.vline(25, 10, 19, ku[1])

    # Recessed dark cyber-niche interior (x=8..23, y=10..19)
    c.span(8, 10, 23, 19, nv[0])
    c.span(9, 10, 22, 18, gl[0])
    c.hline(10, 21, 12, nv[1])
    c.hline(10, 21, 16, nv[1])

    # Twin vertical neon magenta tube pillars inside alcove (x=9, x=22)
    c.vline(9, 11, 18, pk[3])
    c.vline(9, 12, 16, pk[5])
    c.vline(10, 11, 18, rd[1])
    c.vline(22, 11, 18, pk[3])
    c.vline(22, 12, 16, pk[4])
    c.vline(21, 11, 18, rd[1])

    # Central holographic ancestor tablet + golden cyber-halo ring (x=13..18, y=10..17)
    c.hline(14, 17, 10, og[4])   # subtle golden halo arc above tablet
    c.px(13, 11, og[3])
    c.px(18, 11, og[3])
    c.span(14, 11, 17, 16, gl[2])
    c.hline(14, 17, 11, tl[5])
    c.vline(14, 11, 16, tl[5])
    c.vline(17, 12, 16, gl[4])
    c.px(15, 12, wh[6])
    c.px(16, 13, tl[5])
    c.px(15, 14, wh[5])
    c.hline(13, 18, 17, ch[5])   # lotus base of tablet

    # Projecting Altar Offering Ledge — 5px deep 3/4 top surface (y=19..23, x=3..28)
    c.hline(4, 27, 19, ku[1])
    c.hline(3, 28, 20, st[3])
    c.hline(4, 27, 20, st[4])
    c.hline(3, 28, 21, st[2])
    c.hline(3, 28, 22, st[2])
    c.hline(3, 28, 23, st[4])    # front lip highlight of altar table
    c.px(3, 20, ku[0])
    c.px(28, 20, ku[0])
    c.vline(3, 21, 24, ku[0])
    c.vline(28, 21, 24, ku[0])
    # Red/gold brocade cyber-runner mat in center of altar top
    c.span(11, 20, 20, 22, rd[2])
    c.hline(11, 20, 22, og[3])

    # Brass cyber-incense censer bowl sitting forward on altar ledge (x=13..18, y=19..22)
    c.hline(13, 18, 20, ku[0])
    c.hline(14, 17, 19, ch[6])   # brass rim
    c.hline(14, 17, 20, og[5])   # glowing incense embers
    c.px(15, 19, rd[4])          # upright glowing incense stick tip 1
    c.px(16, 19, og[5])          # upright glowing incense stick tip 2
    c.hline(14, 17, 21, ch[4])   # rounded brass belly
    c.px(14, 21, ch[6])
    # Delicate drifting incense smoke curving left-of-center so tablet stays legible
    c.px(13, 17, gl[6])
    c.px(12, 15, gl[5])
    c.px(13, 13, gl[4])

    # Left LED lotus candle (x=6..8, y=18..21) & Right offering cup (x=23..25, y=19..21)
    c.span(6, 20, 8, 21, st[4])
    c.px(7, 19, pk[5])
    c.px(7, 18, wh[6])
    c.span(23, 20, 25, 21, tl[3])
    c.hline(23, 25, 19, tl[5])
    c.px(24, 19, wh[5])

    # Altar front apron & under-ledge shadow (y=24..25)
    c.hline(4, 27, 24, rd[1])
    c.hline(12, 19, 24, og[4])
    c.hline(5, 26, 25, ku[0])

    # Lower cabinet & chamfered leg pedestals (y=26..29)
    c.span(5, 26, 11, 29, ku[0])
    c.span(6, 26, 10, 28, st[2])
    c.vline(6, 26, 28, st[3])
    c.px(8, 27, tl[4])
    c.px(9, 27, tl[5])
    c.span(20, 26, 26, 29, ku[0])
    c.span(21, 26, 25, 28, st[1])
    c.px(23, 27, og[4])
    c.span(12, 26, 19, 27, ku[1])
    # Snaking floor power cable emerging from left leg
    c.px(4, 28, ku[1])
    c.px(3, 29, tl[2])
    c.px(4, 29, tl[4])
    c.px(5, 29, ku[0])

    return c


# ==============================================================================
# 2. cp-v1-in-tangled-cable-junction (32x32, 2x2 flat, place=ground)
#    바닥 고압 케이블 분기 정션박스 — Heavy octagonal floor power manifold box
#    with 3/4 bolted hazard lid, heavy strain-relief gland collars, secondary
#    splitter puck, and thick smooth bundled conduits snaking out 4 ways.
# ==============================================================================
def build_tangled_cable_junction() -> Canvas:
    c = Canvas(32, 32)
    ku = P["kuro"]
    st = P["steel"]
    asp = P["asphalt"]
    tl = P["teal"]
    gl = P["glass"]
    og = P["orange"]
    pk = P["pink"]
    gr = P["green"]
    bl = P["blue"]

    # 1) North-West thick armored conduit bundle (x=8..15, y=1..9)
    for dy in range(0, 9):
        bx = 9 + (dy // 3)
        yy = 1 + dy
        c.px(bx - 1, yy, ku[0])
        c.px(bx, yy, st[3])
        c.px(bx + 1, yy, asp[2])
        c.px(bx + 2, yy, ku[0])
        c.px(bx + 3, yy, tl[3] if dy % 2 == 0 else tl[4])
        c.px(bx + 4, yy, ku[0])
    # Heavy bolted floor clamp across NW bundle (y=4..5)
    c.hline(8, 15, 4, st[4])
    c.hline(8, 15, 5, ku[0])
    c.px(8, 4, st[5])
    c.px(15, 4, st[2])

    # 2) East-Northeast dual high-voltage lines (x=22..30, y=6..18)
    # Upper dark ribbed armored hose curving NE
    for dx in range(0, 8):
        xx = 22 + dx
        yy = 11 - (dx // 2)
        c.px(xx, yy - 1, st[3] if dx % 2 == 0 else asp[2])
        c.px(xx, yy, asp[1])
        c.px(xx, yy + 1, ku[0])
    # Mid orange high-voltage power feeder running East
    c.hline(22, 30, 12, ku[0])
    c.hline(22, 30, 13, og[4])
    c.hline(22, 30, 14, og[2])
    c.hline(22, 30, 15, ku[0])
    # Lower magenta data wire curving ESE
    for dx in range(0, 7):
        xx = 22 + dx
        yy = 16 + (dx // 3)
        c.px(xx, yy, pk[4] if dx % 2 == 0 else pk[3])
        c.px(xx, yy + 1, ku[0])
    # Steel floor clamp on East cables (x=26..27)
    c.vline(26, 11, 18, st[4])
    c.vline(27, 11, 18, ku[1])

    # 3) West service loop + South-West heavy braided trunk (x=2..13, y=13..30)
    # Coiled dark loop on left side (x=2..7, y=13..20)
    c.hline(3, 7, 13, ku[0])
    c.hline(3, 7, 14, st[3])
    c.hline(4, 7, 15, ku[0])
    c.vline(2, 14, 19, ku[0])
    c.vline(3, 14, 19, asp[3])
    c.vline(4, 15, 18, ku[0])
    c.hline(3, 7, 19, asp[2])
    c.hline(3, 7, 20, ku[0])
    # Thick contiguous SW trunk + blue coolant hose exiting bottom-left (y=21..29)
    for step in range(0, 9):
        yy = 21 + step
        bx = 9 - (step * 2 // 3)
        c.px(bx - 1, yy, ku[0])
        c.px(bx, yy, st[4])
        c.px(bx + 1, yy, asp[2])
        c.px(bx + 2, yy, ku[0])
        c.px(bx + 3, yy, bl[4] if step % 2 == 0 else bl[3])
        c.px(bx + 4, yy, ku[0])

    # 4) South-East branch + Secondary Round Splitter Puck (x=17..30, y=21..30)
    for step in range(0, 4):
        yy = 21 + step
        bx = 18 + step
        c.px(bx - 1, yy, ku[0])
        c.px(bx, yy, asp[3])
        c.px(bx + 1, yy, tl[4])
        c.px(bx + 2, yy, ku[0])
    # Secondary mini floor splitter puck (x=21..27, y=23..28)
    c.span(22, 23, 26, 28, ku[0])
    c.hline(21, 27, 24, ku[0])
    c.hline(21, 27, 27, ku[0])
    c.span(22, 23, 26, 25, st[3])
    c.hline(22, 26, 23, st[4])
    c.px(23, 24, gr[5])
    c.px(25, 24, og[4])
    c.hline(22, 26, 26, asp[2])
    # Tail leads exiting SE & S from mini puck
    c.hline(27, 30, 26, og[4])
    c.hline(27, 30, 27, ku[0])
    c.vline(23, 28, 30, asp[3])
    c.vline(24, 28, 30, ku[0])

    # --- Central Heavy Octagonal High-Voltage Junction Box (x=7..22, y=8..22) ---
    c.hline(9, 22, 22, ku[0])
    c.vline(23, 11, 21, ku[0])

    # Heavy ribbed strain-relief gland collars around box perimeter
    c.span(10, 7, 14, 8, st[2])   # top NW gland collar
    c.span(22, 11, 23, 15, st[2]) # right E gland collar
    c.span(6, 13, 7, 15, st[3])   # left loop gland collar

    # Octagonal 3/4 Top Lid + Body silhouette
    c.hline(10, 19, 8, ku[0])
    c.hline(8, 21, 9, ku[0])
    for yy in range(10, 19):
        c.hline(7, 22, yy, ku[0])
    c.hline(8, 21, 19, ku[0])
    c.hline(9, 20, 20, ku[0])
    c.hline(10, 19, 21, ku[0])

    # Fill octagonal 3/4 top plate (y=9..16)
    c.hline(10, 19, 9, st[4])
    c.hline(9, 20, 10, st[3])
    for yy in range(11, 16):
        c.hline(8, 21, yy, st[2])
    c.hline(9, 20, 16, st[4])    # crisp front chamfered edge highlight
    c.vline(8, 11, 15, st[4])
    c.px(9, 10, st[5])

    # Recessed dark inner access hatch on top lid (x=10..19, y=10..15)
    c.span(10, 11, 19, 14, asp[1])
    c.hline(10, 19, 10, ku[1])
    c.hline(10, 19, 15, st[3])
    # Clean diagonal hazard warning stripes on left half of hatch
    c.px(11, 11, og[4])
    c.px(10, 12, og[4])
    c.px(13, 11, og[4])
    c.px(12, 12, og[4])
    c.px(11, 13, og[4])
    c.px(10, 14, og[3])
    c.px(14, 12, og[4])
    c.px(13, 13, og[4])
    c.px(12, 14, og[3])
    # Glowing status LEDs & digital load meter bar on right half of hatch
    c.px(16, 11, tl[5])
    c.px(17, 11, gr[5])
    c.px(18, 11, og[5])
    c.hline(15, 18, 13, gl[5])
    c.hline(15, 17, 14, tl[4])
    c.px(18, 14, pk[4])
    # 4 corner hex bolts
    c.px(9, 11, st[5])
    c.px(20, 11, st[4])
    c.px(9, 15, st[5])
    c.px(20, 15, st[3])

    # 3/4 Front Vertical Face of Junction Manifold (y=17..20)
    c.hline(8, 21, 17, ku[1])
    c.hline(8, 21, 18, asp[2])
    c.hline(9, 20, 19, asp[1])
    c.hline(10, 19, 20, ku[1])
    # Front conduit glands & cyan load indicator
    c.px(10, 19, st[4])
    c.px(11, 19, bl[4])
    c.hline(14, 16, 18, tl[5])
    c.px(18, 19, st[4])

    return c


# ==============================================================================
# 3. cp-v1-in-arcade-cabinet-pair (32x48, 2x3 floor)
#    네온 레트로 아케이드 캐비닛 페어 — Twin distinct upright cyber-arcade
#    machines with sculpted side-profile indents (overhanging marquee hoods +
#    recessed screen bays + jutting 3/4 joystick decks + 1px separation seam).
# ==============================================================================
def build_arcade_cabinet_pair() -> Canvas:
    c = Canvas(32, 48)
    ku = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    og = P["orange"]
    gr = P["green"]
    wh = P["white"]

    # Ground contact shadow under both cabinets (with slight notch between cabs)
    c.hline(2, 15, 45, ku[0])
    c.hline(17, 30, 45, ku[0])
    c.hline(3, 15, 46, ku[0])
    c.hline(18, 31, 46, ku[0])

    # ==========================================================================
    # LEFT CABINET (x=1..15) — Electric Cyan / Cobalt "STAR STRIKER"
    # Overhanging hood (x=1..15, y=4..13), recessed screen waist (x=2..14, y=14..23),
    # jutting 3/4 control deck (x=1..15, y=24..29), recessed lower base (x=2..14, y=30..44)
    # ==========================================================================
    # 3/4 Top Hood Plane (6px deep: y=4..9)
    c.hline(2, 14, 4, ku[0])
    c.span(1, 5, 15, 13, ku[0])
    c.span(2, 5, 14, 9, nv[3])
    c.hline(2, 14, 5, bl[4])
    c.hline(2, 14, 6, bl[3])
    c.hline(2, 14, 7, nv[3])
    c.hline(2, 14, 8, nv[2])
    c.hline(2, 14, 9, bl[5])     # crisp front edge of top hood
    c.hline(4, 7, 6, ku[1])
    c.hline(4, 7, 7, nv[1])
    c.px(11, 6, tl[4])
    c.px(12, 6, tl[5])

    # Illuminated Marquee Header Box (y=10..13, overhanging at x=1..15)
    c.span(2, 10, 14, 12, gl[4])
    c.hline(2, 14, 10, wh[5])
    c.px(4, 11, og[4])
    c.px(5, 11, og[5])
    c.px(7, 11, nv[1])
    c.px(8, 11, wh[6])
    c.px(10, 11, pk[4])
    c.px(11, 11, wh[6])
    c.px(12, 11, tl[5])

    # Recessed Angled CRT Screen Waist (x=2..14, y=14..23 — indented 1px from hood & deck!)
    c.span(2, 14, 14, 23, ku[0])
    c.vline(3, 14, 23, bl[4])
    c.vline(13, 14, 23, nv[2])
    c.span(4, 14, 12, 23, ku[1])
    c.span(4, 15, 12, 22, nv[0])
    # CRT game graphics: cyber starfighter shooting lasers + top score HUD
    c.hline(5, 11, 15, bl[2])
    c.px(5, 15, og[4])
    c.px(11, 15, tl[5])
    c.hline(7, 9, 17, pk[4])
    c.px(8, 16, pk[5])
    c.px(8, 18, wh[6])
    c.px(8, 19, tl[5])
    c.hline(7, 9, 21, tl[5])
    c.px(8, 20, wh[6])
    c.px(4, 15, gl[5])

    # Projecting 3/4 Control Deck Ledge (5px deep: y=24..28, jutting out x=1..15!)
    c.span(1, 24, 15, 29, ku[0])
    c.hline(2, 14, 24, st[4])
    c.hline(2, 14, 25, nv[3])
    c.hline(2, 14, 26, nv[3])
    c.hline(2, 14, 27, nv[2])
    c.hline(2, 14, 28, bl[5])    # bright front lip of control panel!
    # P1 Joystick & glowing arcade buttons
    c.px(4, 26, ku[0])
    c.px(4, 25, st[5])
    c.px(4, 23, pk[5])           # glowing pink ball-top poking 1px above deck!
    c.px(4, 24, pk[4])
    c.px(7, 26, tl[5])
    c.px(8, 25, og[5])
    c.px(9, 26, gr[5])
    c.px(12, 25, tl[5])
    c.px(13, 26, og[4])

    # Lower Front Coin-Door Base (x=2..14, y=30..44 — indented 1px from control deck!)
    c.span(2, 30, 14, 44, ku[0])
    c.span(3, 30, 13, 43, nv[2])
    c.vline(3, 30, 43, bl[3])
    c.vline(13, 30, 43, nv[1])
    # Recessed black steel coin-door box (x=4..12, y=32..41)
    c.span(4, 32, 12, 41, ku[0])
    c.span(5, 33, 11, 40, ku[2])
    c.px(6, 35, og[5])
    c.px(6, 36, og[4])
    c.px(10, 35, og[5])
    c.px(10, 36, og[4])
    c.px(8, 38, st[4])
    c.hline(3, 13, 43, st[3])

    # ==========================================================================
    # RIGHT CABINET (x=16..30) — Neon Magenta / Acid Green "BEAT MECHA"
    # Taller top speaker/beacon module (y=1..4) + sculpted arcade profile!
    # ==========================================================================
    # Top Speaker / Neon Beacon Crest Module (y=1..4, x=18..28)
    c.hline(19, 27, 1, ku[0])
    c.span(18, 2, 28, 4, ku[0])
    c.hline(19, 27, 2, st[4])
    c.hline(19, 27, 3, ku[2])
    c.px(19, 3, st[4])
    c.hline(22, 24, 3, pk[5])
    c.px(23, 3, wh[6])
    c.px(27, 3, st[3])

    # 3/4 Top Hood Plane of Right Cab (6px deep: y=4..9, x=16..30)
    c.span(16, 5, 30, 13, ku[0])
    c.span(17, 5, 29, 9, rd[1])
    c.hline(17, 29, 5, pk[3])
    c.hline(17, 29, 6, rd[2])
    c.hline(17, 29, 7, rd[1])
    c.hline(17, 29, 8, pk[1])
    c.hline(17, 29, 9, pk[4])
    c.vline(19, 5, 8, gr[4])
    c.vline(27, 5, 8, gr[3])

    # Illuminated Magenta/Green Marquee Header (y=10..13, x=16..30)
    c.span(17, 10, 29, 12, pk[3])
    c.hline(17, 29, 10, pk[5])
    c.px(19, 11, wh[6])
    c.px(20, 11, gr[5])
    c.px(22, 11, wh[6])
    c.px(23, 11, og[5])
    c.px(25, 11, gr[5])
    c.px(26, 11, wh[6])

    # Recessed Rhythm-Mecha Screen Waist (x=17..29, y=14..23 — leaves 2px gap x=15..16 between cabs!)
    c.span(17, 14, 29, 23, ku[0])
    c.vline(18, 14, 23, pk[3])
    c.vline(28, 14, 23, rd[1])
    c.span(19, 14, 27, 23, ku[1])
    c.span(19, 15, 27, 22, ku[0])
    # Equalizer bars / rhythm note lanes
    c.vline(20, 18, 21, gr[4])
    c.px(20, 17, gr[5])
    c.vline(22, 16, 21, pk[4])
    c.px(22, 15, wh[6])
    c.vline(24, 19, 21, tl[4])
    c.px(24, 18, tl[5])
    c.vline(26, 17, 21, og[4])
    c.px(26, 16, og[5])
    c.hline(19, 27, 21, wh[5])

    # Projecting 3/4 Control Deck Ledge (5px deep: y=24..28, jutting x=16..30!)
    c.span(16, 24, 30, 29, ku[0])
    c.hline(17, 29, 24, st[4])
    c.hline(17, 29, 25, pk[1])
    c.hline(17, 29, 26, pk[1])
    c.hline(17, 29, 27, rd[1])
    c.hline(17, 29, 28, pk[4])
    # DJ Scratch turntable disc + glowing beat buttons
    c.span(18, 25, 20, 27, ku[1])
    c.px(19, 26, tl[5])
    c.px(22, 26, gr[5])
    c.px(24, 25, pk[5])
    c.px(25, 26, wh[6])
    c.px(27, 26, og[5])

    # Lower Cabinet Base (x=17..29, y=30..44 — indented 1px from deck!)
    c.span(17, 30, 29, 44, ku[0])
    c.span(18, 30, 28, 43, pk[0])
    c.vline(18, 30, 43, pk[3])
    c.vline(28, 30, 43, rd[0])
    c.px(19, 31, gr[4])
    c.px(20, 32, gr[4])
    c.span(19, 33, 27, 41, ku[0])
    c.span(20, 34, 26, 37, ku[2])
    c.px(21, 35, og[5])
    c.px(25, 35, tl[5])
    c.hline(20, 26, 39, st[2])
    c.hline(20, 26, 41, st[1])
    c.hline(18, 28, 43, st[3])

    # Floor link cable bridging the 2px gap between the pair at y=42..43
    c.hline(15, 16, 42, tl[4])
    c.hline(15, 16, 43, ku[0])

    return c


# ==============================================================================
# 4. cp-v1-in-x-ray-lightboard-desk (48x32, 3x2 floor)
#    사이버골격 엑스레이 판독 데스크 — Class B composite ripperdoc workstation:
#    Slim dual-panel illuminated X-ray lightboard (ribcage/cyber-spine scan +
#    detailed cyber-skull & bionic forearm scan + mini ECG scope) above a deep
#    7px 3/4 stainless surgical desk with tray, vials, drawers & tucked stool.
# ==============================================================================
def build_xray_lightboard_desk() -> Canvas:
    c = Canvas(48, 32)
    ku = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    gl = P["glass"]
    tl = P["teal"]
    nv = P["navy"]
    og = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    wh = P["white"]

    # Ground contact shadow
    c.hline(3, 45, 30, ku[0])
    c.hline(4, 17, 31, ku[0])
    c.hline(23, 33, 31, ku[0])
    c.hline(38, 45, 31, ku[0])

    # Main X-Ray Lightboard Frame (x=5..34, y=1..14, slim 2px Class B top bezel)
    c.hline(6, 33, 1, ku[0])
    c.span(5, 2, 34, 14, ku[0])
    c.hline(6, 33, 2, st[5])
    c.hline(6, 33, 3, st[3])
    for cx in (10, 17, 24, 30):
        c.px(cx, 1, st[4])
    c.px(32, 2, gr[5])

    # Left X-Ray Film Panel: Human Ribcage + Cybernetic Spine Implant (x=7..20, y=4..13)
    c.span(7, 4, 20, 13, gl[1])
    c.span(8, 4, 19, 12, gl[2])
    c.span(9, 5, 18, 11, gl[3])
    c.px(8, 4, st[5])
    c.px(19, 4, st[5])
    # Clavicles & Ribcage
    c.hline(10, 12, 5, gl[6])
    c.hline(15, 17, 5, gl[6])
    c.hline(10, 12, 6, wh[5])
    c.hline(15, 17, 6, wh[5])
    c.px(9, 7, gl[6])
    c.px(18, 7, gl[6])
    c.hline(10, 12, 8, wh[5])
    c.hline(15, 17, 8, wh[5])
    c.px(10, 9, gl[5])
    c.px(17, 9, gl[5])
    c.hline(11, 12, 10, gl[6])
    c.hline(15, 16, 10, gl[6])
    c.px(11, 12, gl[5])
    c.px(16, 12, gl[5])
    # Glowing Amber/Red Sandevistan Spinal Implant down center column
    c.vline(13, 5, 12, og[4])
    c.vline(14, 5, 12, rd[3])
    for sy in (5, 7, 9, 11):
        c.px(13, sy, og[5])
        c.px(14, sy, og[4])
        c.px(12, sy, tl[5])
        c.px(15, sy, tl[5])

    # Center mullion divider
    c.vline(21, 4, 13, st[2])

    # Right X-Ray Film Panel: Crisp Cyber-Skull & Bionic Arm Skeleton (x=22..32, y=4..13)
    c.span(22, 4, 32, 13, gl[1])
    c.span(23, 5, 31, 12, gl[2])
    c.px(23, 4, st[5])
    c.px(31, 4, st[5])
    # Crisp Skull (x=23..27, y=5..10)
    c.hline(24, 26, 5, wh[5])     # rounded cranium top
    c.hline(23, 27, 6, wh[5])     # brow
    c.hline(23, 27, 7, gl[6])     # cheekbones
    c.px(24, 7, nv[0])            # dark left eye orbit
    c.px(26, 7, rd[4])            # glowing red cyber-optic right eye!
    c.px(27, 6, og[5])            # temple neural port
    c.hline(24, 26, 8, wh[5])     # maxilla
    c.px(25, 8, gl[2])            # nasal cavity
    c.hline(24, 26, 9, gl[5])     # teeth / mandible
    # Bionic Arm + Hand Bones on right of film (x=29..31, y=5..12)
    c.px(29, 5, wh[5])            # finger 1
    c.px(30, 5, tl[5])            # finger 2
    c.px(31, 6, wh[5])            # thumb
    c.hline(29, 30, 7, tl[5])     # cyber-wrist joint
    c.px(30, 8, og[5])            # glowing actuator node
    c.vline(29, 9, 12, gl[6])     # radius bone
    c.vline(30, 9, 12, tl[4])     # titanium ulna rod

    # Dual steel mounting stanchions (y=15..16)
    c.span(9, 15, 10, 16, st[2])
    c.vline(9, 15, 16, st[4])
    c.span(29, 15, 30, 16, st[2])
    c.vline(29, 15, 16, st[4])

    # Articulated Secondary Mini ECG Monitor on Right Arm (x=36..44, y=6..15)
    c.hline(37, 43, 6, ku[0])
    c.span(36, 7, 44, 13, ku[0])
    c.hline(37, 43, 7, st[4])
    c.span(37, 8, 43, 12, nv[0])
    c.px(37, 10, gr[4])
    c.px(38, 10, gr[4])
    c.px(39, 8, gr[5])
    c.px(40, 11, gr[4])
    c.px(41, 9, tl[5])
    c.px(42, 10, gr[4])
    c.px(43, 10, gr[5])
    c.vline(39, 14, 16, st[4])
    c.vline(40, 14, 16, ku[1])

    # Lower Deep 3/4 Brushed Stainless Ripperdoc Desk (7px tabletop: y=16..22)
    c.hline(3, 44, 16, ku[0])
    c.span(2, 17, 45, 23, ku[0])
    c.hline(3, 44, 17, ib[6])
    c.hline(3, 44, 18, ib[5])
    c.hline(3, 44, 19, ib[4])
    c.hline(3, 44, 20, ib[4])
    c.hline(3, 44, 21, ib[5])
    c.hline(3, 44, 22, wh[4])
    c.vline(3, 17, 22, ib[6])

    # Desk props: cyan tablet, surgical tray with scalpels, 3 glowing bio-vials, scanner puck
    c.span(5, 18, 12, 20, ku[1])
    c.span(6, 18, 11, 19, tl[4])
    c.px(7, 18, wh[6])
    c.px(9, 19, tl[5])
    c.span(16, 18, 25, 20, st[2])
    c.hline(17, 24, 19, st[5])
    c.px(18, 19, wh[6])
    c.px(20, 19, rd[4])
    c.px(22, 19, wh[6])
    c.hline(28, 33, 20, ku[1])
    c.vline(29, 17, 19, tl[5])
    c.px(29, 16, st[5])
    c.vline(31, 17, 19, pk[4])
    c.px(31, 16, st[5])
    c.vline(33, 17, 19, gr[4])
    c.px(33, 16, st[5])
    c.span(37, 18, 41, 20, ku[2])
    c.px(38, 19, og[5])
    c.px(40, 19, tl[5])

    # Under-desk eave shadow + Left Drawer Pedestal + Tucked Stool + Right Server Leg
    c.hline(3, 44, 23, ku[0])
    c.span(3, 24, 17, 29, ku[0])
    c.span(4, 24, 16, 28, st[2])
    c.vline(4, 24, 28, st[4])
    c.hline(4, 16, 26, ku[1])
    c.hline(9, 11, 25, st[5])
    c.hline(9, 11, 27, st[5])
    c.px(6, 25, rd[4])

    c.span(18, 24, 36, 26, ku[1])
    c.px(20, 25, tl[3])
    c.px(21, 26, tl[3])
    c.hline(24, 31, 25, ku[0])
    c.hline(24, 31, 26, pk[3])
    c.hline(25, 30, 25, pk[4])
    c.hline(24, 31, 27, rd[1])
    c.vline(27, 28, 30, st[4])
    c.vline(28, 28, 30, ku[1])
    c.hline(24, 31, 30, st[3])
    c.px(24, 30, ku[0])
    c.px(31, 30, ku[0])

    c.span(37, 24, 44, 29, ku[0])
    c.span(38, 24, 43, 28, st[1])
    c.vline(38, 24, 28, st[3])
    c.hline(39, 42, 25, ku[0])
    c.hline(39, 42, 27, ku[0])
    c.px(39, 25, tl[5])
    c.px(41, 25, og[4])

    return c


# ==============================================================================
# 5. cp-v1-in-capsule-sleep-pod-stack (48x48, 3x3 floor)
#    구룡 2층 캡슐 수면 포드 스택 — Kowloon double-decker sleep capsule stack
#    with rooftop HVAC unit & 90-degree elbow duct plunging into the stepped
#    right life-support locker column, warm upper pod & cyan HUD lower pod.
# ==============================================================================
def build_capsule_sleep_pod_stack() -> Canvas:
    c = Canvas(48, 48)
    ku = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    asp = P["asphalt"]
    gl = P["glass"]
    tl = P["teal"]
    nv = P["navy"]
    og = P["orange"]
    ch = P["cha"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    wh = P["white"]

    # Ground contact shadow
    c.hline(3, 45, 45, ku[0])
    c.hline(4, 46, 46, ku[0])

    # Rooftop HVAC Unit (y=1..5, x=6..23)
    c.hline(7, 22, 1, ku[0])
    c.span(6, 2, 23, 5, ku[0])
    c.hline(7, 22, 2, st[5])
    c.hline(7, 22, 3, st[3])
    c.hline(7, 22, 4, st[2])
    c.span(9, 2, 13, 3, ku[1])
    c.px(10, 3, st[4])
    c.px(12, 3, st[4])
    c.span(19, 2, 21, 3, og[4])
    c.px(20, 2, og[5])

    # Main Pod Stack Chassis (x=2..35, y=4..44, 7px deep 3/4 top plane y=4..10)
    c.hline(3, 34, 4, ku[0])
    c.span(2, 5, 35, 44, ku[0])
    c.hline(3, 34, 5, ib[5])
    c.hline(3, 34, 6, ib[4])
    c.hline(3, 34, 7, ib[3])
    c.hline(3, 34, 8, ib[3])
    c.hline(3, 34, 9, ib[4])
    c.hline(3, 34, 10, ib[6])
    c.vline(3, 5, 10, ib[5])
    c.hline(6, 23, 5, ku[0])
    c.hline(7, 23, 6, ib[2])
    c.vline(18, 6, 9, ib[2])
    c.px(5, 8, st[5])
    c.px(32, 8, st[5])

    # Right Stepped Life-Support & Locker Column (x=35..45, y=7..44)
    c.hline(36, 44, 7, ku[0])
    c.span(35, 8, 45, 44, ku[0])
    c.hline(36, 44, 8, st[4])
    c.hline(36, 44, 9, st[3])
    c.hline(36, 44, 10, st[2])
    c.hline(36, 44, 11, st[3])
    c.hline(36, 44, 12, st[5])
    c.hline(36, 44, 13, ku[0])

    # Ribbed HVAC Duct Pipe + 90-degree Elbow plunging cleanly into Right Locker Roof!
    c.hline(23, 40, 2, ku[0])
    c.hline(23, 40, 3, st[4])
    c.hline(23, 39, 4, st[2])
    c.hline(23, 37, 5, ku[0])
    for rx in range(25, 37, 3):
        c.vline(rx, 3, 4, ku[1])
    # Vertical elbow bend dropping into locker roof at x=38..41, y=3..9
    c.span(38, 3, 41, 9, ku[0])
    c.vline(39, 3, 8, st[4])
    c.vline(40, 4, 8, st[2])
    c.hline(38, 41, 9, st[5])    # bolted intake flange collar on locker roof!

    # Utility column front face (x=36..44, y=14..43)
    c.span(36, 14, 44, 43, asp[2])
    c.vline(44, 14, 43, asp[1])
    c.span(37, 15, 43, 20, ku[0])
    c.span(38, 16, 42, 19, nv[0])
    c.hline(38, 41, 17, tl[5])
    c.hline(38, 40, 18, gr[4])
    c.px(42, 16, og[5])
    c.span(37, 22, 43, 27, ku[1])
    c.px(38, 23, og[5])
    c.px(40, 23, gr[5])
    c.px(38, 25, tl[5])
    c.px(40, 25, pk[4])
    c.hline(38, 42, 26, st[3])
    c.span(37, 29, 43, 41, st[1])
    c.hline(38, 42, 31, ku[0])
    c.hline(38, 42, 33, ku[0])
    c.px(38, 36, st[4])
    # Braided teal hose hanging on right side
    c.vline(45, 27, 33, ku[0])
    c.vline(45, 28, 32, tl[3])
    c.px(44, 34, tl[2])

    # Main Pod Front Facade (x=3..34, y=11..43)
    c.hline(3, 34, 11, ku[0])
    c.span(3, 12, 34, 43, st[2])
    c.vline(3, 12, 43, st[4])
    c.vline(34, 12, 43, st[1])

    # Upper Pod 01 (y=13..25, x=5..30) — Warm Amber Occupied Glow
    c.hline(7, 28, 13, ku[0])
    c.span(5, 14, 30, 24, ku[0])
    c.hline(7, 28, 25, ku[0])
    c.px(5, 14, st[2])
    c.px(30, 14, st[2])
    c.px(5, 24, st[2])
    c.px(30, 24, st[2])
    c.hline(7, 28, 14, st[3])
    c.hline(7, 28, 24, st[4])
    c.vline(6, 15, 23, st[3])
    c.vline(29, 15, 23, ku[2])
    c.span(7, 15, 28, 23, ch[1])
    c.span(8, 16, 25, 22, ch[2])
    c.span(9, 16, 14, 18, og[3])
    c.hline(10, 13, 16, og[5])
    c.px(11, 16, wh[5])
    c.vline(18, 16, 21, ch[1])
    c.vline(23, 16, 21, ch[1])
    c.span(8, 21, 14, 23, ch[5])
    c.hline(9, 13, 21, ch[6])
    c.span(15, 22, 27, 23, rd[2])
    c.line(21, 16, 25, 20, ch[4])
    c.line(23, 16, 26, 19, og[4])
    c.px(4, 13, og[5])
    c.px(5, 13, og[4])

    # Mid Girder + Hazard Trim (y=26..27)
    c.hline(3, 34, 26, ku[1])
    c.hline(3, 34, 27, st[3])
    for hx in range(6, 28, 4):
        c.px(hx, 26, og[4])
        c.px(hx + 1, 26, ku[0])

    # Lower Pod 02 (y=28..40, x=5..30) — Cool Cyan Holo-TV Standby Glow
    c.hline(7, 28, 28, ku[0])
    c.span(5, 29, 30, 39, ku[0])
    c.hline(7, 28, 40, ku[0])
    c.px(5, 29, st[2])
    c.px(30, 29, st[2])
    c.px(5, 39, st[2])
    c.px(30, 39, st[2])
    c.hline(7, 28, 29, st[3])
    c.hline(7, 28, 39, st[4])
    c.vline(6, 30, 38, st[3])
    c.vline(29, 30, 38, ku[2])
    c.span(7, 30, 28, 38, gl[0])
    c.span(8, 31, 26, 37, gl[1])
    c.span(19, 31, 25, 34, tl[3])
    c.hline(20, 24, 32, tl[5])
    c.px(21, 32, wh[6])
    c.px(23, 33, pk[4])
    c.span(8, 36, 14, 38, gl[5])
    c.hline(9, 13, 36, wh[5])
    c.span(15, 37, 27, 38, gl[3])
    c.hline(15, 26, 37, gl[4])
    c.line(11, 31, 15, 35, gl[4])
    c.span(27, 33, 28, 35, st[4])
    c.px(4, 28, tl[5])

    # Vertical Metal Access Ladder (x=30..35, y=15..44)
    c.vline(30, 15, 44, ku[0])
    c.vline(31, 15, 44, st[5])
    c.vline(34, 15, 44, st[4])
    c.vline(35, 15, 44, ku[0])
    for ry in range(18, 43, 5):
        c.hline(31, 34, ry, st[5])
        c.hline(31, 34, ry + 1, ku[0])

    # Floor skid feet
    c.hline(4, 29, 42, ku[1])
    c.span(4, 42, 8, 44, ku[2])
    c.span(24, 42, 28, 44, ku[2])
    c.hline(6, 9, 41, og[3])

    return c


# ==============================================================================
# 6. cp-v1-in-holo-city-projection-table (48x48, 3x3 floor)
#    홀로그램 도심 스카이라인 작전 테이블 — Octagonal megacorp command table
#    with deep foreshortened 3/4 emitter deck, 4 operator touchpads, sculpted
#    pedestal struts, and crisp 3/4 holographic skyscrapers + tactical HUD markers.
# ==============================================================================
def build_holo_city_projection_table() -> Canvas:
    c = Canvas(48, 48)
    ku = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    og = P["orange"]
    wh = P["white"]

    # Grounded octagonal contact shadow
    c.hline(9, 39, 44, ku[0])
    c.hline(7, 41, 45, ku[0])
    c.hline(11, 37, 46, ku[0])

    def table_x_bounds(y: int) -> tuple[int, int]:
        if y == 18:
            return 12, 35
        if y == 19:
            return 9, 38
        if y == 20:
            return 7, 40
        if y == 21:
            return 5, 42
        if y == 22:
            return 4, 43
        if 23 <= y <= 30:
            return 3, 44
        if y == 31:
            return 4, 43
        if y == 32:
            return 5, 42
        if y == 33:
            return 7, 40
        if y == 34:
            return 10, 37
        return 12, 35

    # Paint 3/4 octagonal tabletop metallic rim & surface (y=18..34)
    for yy in range(18, 35):
        x0, x1 = table_x_bounds(yy)
        c.hline(x0 - 1, x1 + 1, yy, ku[0])
        if yy <= 20:
            tone = ib[5]
        elif yy <= 29:
            tone = ib[3]
        elif yy <= 32:
            tone = ib[4]
        else:
            tone = ib[6]
        c.hline(x0, x1, yy, tone)
        c.px(x0, yy, ib[6] if yy < 30 else ib[5])
        c.px(x1, yy, ib[2])

    # Recessed Dark Holo-Emitter Well (y=21..31)
    for yy in range(21, 32):
        wx0 = 9 + max(0, 23 - yy) * 2 + max(0, yy - 29) * 2
        wx1 = 38 - max(0, 23 - yy) * 2 - max(0, yy - 29) * 2
        c.hline(wx0, wx1, yy, nv[0])
        c.px(wx0, yy, ku[1])
        c.px(wx1, yy, gl[3])
    c.hline(12, 35, 24, gl[2])
    c.hline(10, 37, 26, tl[2])
    c.hline(12, 35, 28, gl[2])
    c.hline(15, 32, 30, tl[3])
    for gx in (15, 20, 24, 28, 32):
        c.vline(gx, 22, 30, gl[2])
    c.hline(15, 32, 31, tl[4])
    c.hline(13, 34, 21, gl[3])

    # 4 Operator Touch-Console Pads inlaid around octagonal bevel
    c.span(5, 25, 7, 28, ku[1])
    c.vline(6, 26, 27, tl[5])
    c.span(40, 25, 42, 28, ku[1])
    c.vline(41, 26, 27, og[4])
    c.span(13, 32, 18, 33, ku[1])
    c.hline(14, 17, 32, tl[5])
    c.px(18, 32, pk[4])
    c.span(29, 32, 34, 33, ku[1])
    c.hline(30, 33, 32, tl[5])
    c.px(29, 32, og[5])

    # Front Apron & Sculpted Pedestal Struts (y=35..44)
    c.hline(5, 42, 35, ku[0])
    c.hline(6, 41, 36, st[2])
    c.hline(11, 36, 36, st[3])
    c.hline(7, 40, 37, st[1])
    c.hline(11, 36, 37, st[2])
    c.hline(16, 31, 36, tl[4])
    c.hline(20, 27, 36, tl[5])
    c.px(23, 36, wh[6])
    c.px(24, 36, wh[6])
    c.hline(8, 39, 38, ku[0])

    c.span(8, 38, 13, 44, ku[0])
    c.span(9, 38, 12, 43, st[3])
    c.vline(9, 38, 43, st[5])
    c.span(34, 38, 39, 44, ku[0])
    c.span(35, 38, 38, 43, st[1])
    c.vline(35, 38, 43, st[2])
    c.span(18, 38, 29, 44, ku[0])
    c.span(19, 39, 28, 43, ku[2])
    for fx in (21, 23, 25, 27):
        c.vline(fx, 39, 42, tl[4])
        c.px(fx, 40, tl[5])
    c.hline(13, 18, 43, st[2])
    c.hline(29, 34, 43, st[1])

    # ==========================================================================
    # LUMINOUS 3/4 HOLOGRAPHIC MEGACITY SKYLINE (crisp 3/4 roof planes + facades)
    # ==========================================================================
    # 1) Rear-Left Stepped Arcology Tower (x=14..19, y=10..25)
    c.span(14, 10, 19, 12, gl[5])  # 3px 3/4 top roof
    c.hline(14, 19, 12, wh[5])     # front roof edge
    c.span(14, 13, 19, 25, gl[2])
    c.vline(14, 10, 24, tl[5])
    for hy in range(15, 24, 2):
        c.hline(15, 18, hy, tl[4])

    # 2) Rear-Right Corporate Slab Building (x=29..35, y=11..26)
    c.span(29, 11, 35, 13, tl[4])  # 3px 3/4 top roof
    c.hline(29, 35, 13, gl[6])     # front roof edge
    c.px(32, 12, og[5])            # helipad beacon on roof!
    c.span(29, 14, 35, 26, gl[2])
    c.vline(29, 11, 25, tl[5])
    for hy in range(16, 25, 3):
        c.hline(30, 34, hy, gl[5])

    # 3) Mid-Left Data-Vault Block (x=10..15, y=17..28)
    c.span(10, 17, 15, 19, gl[5])  # 3px 3/4 roof
    c.hline(10, 15, 19, wh[5])
    c.span(10, 20, 15, 28, bl[3])
    c.vline(10, 17, 28, gl[6])
    c.hline(11, 14, 22, tl[5])
    c.hline(11, 14, 25, tl[4])

    # 4) CENTERPIECE: Towering Megacorp Spire HQ (x=20..27, y=2..28)
    c.vline(23, 2, 5, wh[6])       # spire needle
    c.px(23, 2, pk[5])             # apex magenta beacon
    c.span(21, 6, 26, 8, tl[5])    # 3px 3/4 upper crown roof
    c.hline(21, 26, 8, wh[6])
    c.span(21, 9, 26, 11, tl[4])
    c.span(20, 12, 27, 13, wh[5])  # stepped main tower 3/4 shoulder ledge
    c.span(20, 14, 27, 28, gl[3])
    c.vline(20, 12, 28, wh[6])
    c.vline(27, 12, 28, tl[4])
    c.vline(24, 14, 28, tl[5])
    for hy in range(16, 28, 3):
        c.hline(21, 26, hy, gl[5])
    # Glowing magenta tactical target lock reticle on floor 17
    c.px(22, 17, pk[5])
    c.px(23, 17, wh[6])
    c.px(22, 18, pk[4])

    # 5) Foreground-Right Low Plaza Tower (x=28..33, y=20..29)
    c.span(28, 20, 33, 22, tl[5])  # 3px 3/4 roof
    c.hline(28, 33, 22, wh[5])
    c.span(28, 23, 33, 29, tl[3])
    c.vline(28, 20, 29, gl[6])
    c.hline(29, 32, 25, gl[6])
    c.hline(29, 32, 27, tl[5])

    # 6) Foreground-Left Mini Tower (x=16..19, y=21..29)
    c.span(16, 21, 19, 23, gl[6])
    c.span(16, 24, 19, 29, gl[3])
    c.vline(16, 21, 29, wh[5])

    # Detached floating holo air-traffic nodes around spire (clean 1px separation)
    c.px(16, 6, og[5])
    c.px(17, 6, pk[4])
    c.px(31, 7, pk[5])
    c.px(11, 13, tl[5])
    c.px(37, 16, og[5])

    return c


# ==============================================================================
# 7. cp-v1-in-dancefloor-neon-rug (64x48, 4x3 flat, place=ground)
#    네온 매트릭스 댄스플로어 패드 — Chamfered-corner low-profile dark-steel club
#    stage pad with sloped safety ramp bevels, neon edge strips, and an 8x5
#    tempered dark-glass LED matrix pulsing with varied equalizer & diamond
#    wave patterns (smooth glass tiles, balanced contrast for character clarity).
# ==============================================================================
def build_dancefloor_neon_rug() -> Canvas:
    c = Canvas(64, 48)
    ku = P["kuro"]
    st = P["steel"]
    asp = P["asphalt"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    og = P["orange"]

    def pad_x_bounds(y: int) -> tuple[int, int]:
        if y == 1 or y == 46:
            return 4, 59
        if y == 2 or y == 45:
            return 3, 60
        if y == 3 or y == 44:
            return 2, 61
        return 1, 62

    # 1px bottom-right floor drop shadow
    c.hline(5, 60, 47, ku[0])
    c.vline(63, 5, 44, ku[0])
    c.px(62, 45, ku[0])
    c.px(61, 46, ku[0])

    # Dark steel outer ramp frame
    for yy in range(1, 47):
        x0, x1 = pad_x_bounds(yy)
        c.hline(x0, x1, yy, ku[1])
        if yy == 1 or yy == 46:
            c.hline(x0, x1, yy, ku[0])
        elif yy == 2:
            c.hline(x0 + 1, x1 - 1, yy, st[3])
        elif yy == 45:
            c.hline(x0 + 1, x1 - 1, yy, asp[1])
        else:
            c.px(x0, yy, ku[0])
            c.px(x0 + 1, yy, st[3])
            c.px(x1 - 1, yy, asp[1])
            c.px(x1, yy, ku[0])

    # Inner recessed bezel + subtle cyan/magenta edge light accents & corner bolts
    c.hline(4, 59, 3, asp[2])
    c.hline(4, 59, 44, ku[2])
    c.vline(3, 4, 43, asp[2])
    c.vline(60, 4, 43, ku[2])
    c.hline(24, 39, 2, tl[3])
    c.hline(24, 39, 45, pk[2])
    for cx, cy in ((5, 2), (58, 2), (5, 45), (58, 45)):
        c.px(cx, cy, st[4])
    for hx in (8, 10, 53, 55):
        c.px(hx, 2, og[3])
        c.px(hx, 45, og[2])
    # Left power feed coupler lug
    c.span(0, 22, 1, 25, ku[0])
    c.vline(1, 23, 24, tl[4])

    # 8 x 5 Tempered-Glass LED Matrix Grid (x=4..59, y=4..43)
    c.span(4, 4, 59, 43, ku[0])

    # Varied intensity + motif per tile so each zone reads organically (no 40 identical '8' glyphs!):
    # 0 = deep standby navy glass (diagonal sheen only)
    # 1 = electric blue pulse (bottom equalizer bar glow)
    # 2 = neon cyan wave (full soft glowing glass panel + bright upper-left bevel)
    # 3 = neon magenta beat (glowing magenta inner pad)
    # 4 = hot amber/magenta center diamond core (concentric warm synth core)
    pattern = [
        [0, 0, 1, 2, 2, 1, 0, 0],
        [0, 1, 2, 3, 3, 2, 1, 0],
        [1, 2, 3, 4, 4, 3, 2, 1],
        [0, 1, 2, 3, 3, 2, 1, 0],
        [0, 0, 1, 2, 2, 1, 0, 0],
    ]

    for row in range(5):
        ty0 = 4 + row * 8
        ty1 = ty0 + 6  # 7px tall glass tile
        for col in range(8):
            tx0 = 4 + col * 7
            tx1 = tx0 + 5  # 6px wide glass tile
            mode = pattern[row][col]

            if mode == 0:
                # Deep smoked navy glass tile with subtle corner sheen
                c.span(tx0, ty0, tx1, ty1, nv[0])
                c.span(tx0 + 1, ty0 + 1, tx1 - 1, ty1 - 1, nv[1])
                c.px(tx0 + 1, ty0 + 1, bl[2])
                c.px(tx0 + 2, ty0 + 1, bl[1])
            elif mode == 1:
                # Electric blue equalizer-lit glass tile
                c.span(tx0, ty0, tx1, ty1, bl[0])
                c.span(tx0 + 1, ty0 + 1, tx1 - 1, ty1 - 1, nv[2])
                c.span(tx0 + 1, ty1 - 2, tx1 - 1, ty1 - 1, bl[2])
                c.hline(tx0 + 1, tx1 - 1, ty1 - 1, bl[3])
                c.px(tx0 + 1, ty0 + 1, bl[3])
            elif mode == 2:
                # Neon cyan/teal illuminated glass tile
                c.span(tx0, ty0, tx1, ty1, tl[0])
                c.span(tx0 + 1, ty0 + 1, tx1 - 1, ty1 - 1, gl[2])
                c.span(tx0 + 2, ty0 + 2, tx1 - 2, ty1 - 2, tl[2])
                c.hline(tx0 + 1, tx1 - 1, ty0 + 1, tl[3])
                c.px(tx0 + 1, ty0 + 1, gl[5])
            elif mode == 3:
                # Neon magenta club beat tile
                c.span(tx0, ty0, tx1, ty1, rd[0])
                c.span(tx0 + 1, ty0 + 1, tx1 - 1, ty1 - 1, pk[1])
                c.span(tx0 + 2, ty0 + 2, tx1 - 2, ty1 - 2, pk[2])
                c.hline(tx0 + 1, tx1 - 1, ty0 + 1, pk[3])
                c.px(tx0 + 1, ty0 + 1, pk[4])
            else:
                # Center twin amber/gold bass drop core tiles
                c.span(tx0, ty0, tx1, ty1, og[0])
                c.span(tx0 + 1, ty0 + 1, tx1 - 1, ty1 - 1, rd[2])
                c.span(tx0 + 1, ty0 + 2, tx1 - 1, ty1 - 2, og[2])
                c.span(tx0 + 2, ty0 + 3, tx1 - 2, ty0 + 4, og[4])
                c.hline(tx0 + 1, tx1 - 1, ty0 + 1, og[3])
                c.px(tx0 + 1, ty0 + 1, og[5])

    return c


# ==============================================================================
# 8. cp-v1-in-holo-liquor-backbar (64x48, 4x3 floor)
#    홀로그램 보틀 백바 진열장 — Grand 4-tile neon-club backbar display cabinet:
#    Stepped central holo-crest sign, 6px deep 3/4 chamfered dark-titanium hood,
#    left & right 2-tier backlit bottle alcoves, central arched hologram bottle
#    showcase, and a 5px deep 3/4 lower bar counter ledge with shaker, ice bucket,
#    glowing tap tower & ribbed dark-steel chiller cabinets.
# ==============================================================================
def build_holo_liquor_backbar() -> Canvas:
    c = Canvas(64, 48)
    ku = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    og = P["orange"]
    ch = P["cha"]
    gr = P["green"]
    wh = P["white"]

    # Ground contact shadow
    c.hline(3, 61, 45, ku[0])
    c.hline(4, 62, 46, ku[0])

    # Stepped Central Holo-Sign Crown (x=21..42, y=1..5)
    c.hline(23, 40, 1, ku[0])
    c.span(21, 2, 42, 5, ku[0])
    c.hline(23, 40, 2, st[5])
    c.hline(22, 41, 3, st[3])
    c.hline(22, 41, 4, nv[1])
    for gx, col in (
        (24, pk[5]), (25, pk[4]), (27, wh[6]), (28, tl[5]),
        (30, pk[5]), (31, og[5]), (33, tl[5]), (34, wh[6]),
        (36, pk[4]), (37, pk[5]), (39, tl[5]),
    ):
        c.px(gx, 4, col)

    # Main Cabinet 3/4 Upper Hood (6px deep: y=4..9, x=3..60)
    c.hline(5, 20, 4, ku[0])
    c.hline(43, 58, 4, ku[0])
    c.span(3, 5, 60, 30, ku[0])
    c.hline(5, 58, 5, ib[5])
    c.hline(4, 59, 6, ib[4])
    c.hline(4, 59, 7, ib[3])
    c.hline(4, 59, 8, ib[4])
    c.hline(4, 59, 9, ib[6])
    c.hline(21, 42, 5, ku[0])
    c.hline(22, 41, 6, st[2])
    for vx in (8, 10, 12, 51, 53, 55):
        c.vline(vx, 6, 7, ku[1])
    c.hline(4, 59, 10, pk[4])
    c.hline(23, 40, 10, tl[5])
    c.hline(4, 59, 11, ku[0])

    # Structural pilasters
    for px0 in (4, 22, 40, 58):
        c.span(px0, 12, px0 + 1, 29, st[2])
        c.vline(px0, 12, 29, st[4])
        c.px(px0, 16, pk[4])
        c.px(px0, 24, tl[4])

    def draw_bottle(bx: int, base_y: int, h: int, w: int, body_c, hi_c, cap_c, lbl_c=None) -> None:
        neck_x = bx + (w // 2)
        c.px(neck_x, base_y - h, cap_c)
        c.px(neck_x, base_y - h + 1, hi_c)
        top_body = base_y - h + 2
        c.span(bx, top_body, bx + w - 1, base_y, body_c)
        c.vline(bx, top_body, base_y, hi_c)
        if lbl_c is not None and base_y - top_body >= 2:
            c.hline(bx, bx + w - 1, base_y - 1, lbl_c)

    # Left Alcove (x=6..21, y=12..29)
    c.span(6, 12, 21, 29, nv[0])
    c.span(7, 13, 20, 19, nv[1])
    c.span(7, 22, 20, 29, rd[0])
    c.hline(6, 21, 20, tl[5])
    c.hline(6, 21, 21, ku[0])
    draw_bottle(7, 19, 6, 2, gl[3], gl[6], wh[6], wh[5])
    draw_bottle(10, 19, 5, 3, og[3], og[5], ch[6], wh[4])
    draw_bottle(14, 19, 6, 2, pk[3], pk[5], wh[6], og[5])
    draw_bottle(17, 19, 5, 3, gr[2], gr[5], og[5], wh[5])
    draw_bottle(7, 29, 6, 3, bl[3], bl[5], st[5], wh[5])
    draw_bottle(11, 29, 5, 2, og[4], og[5], rd[4], None)
    draw_bottle(14, 29, 6, 2, tl[3], tl[5], wh[6], pk[5])
    draw_bottle(17, 29, 5, 3, rd[2], rd[4], og[5], wh[5])

    # Right Alcove (x=42..57, y=12..29)
    c.span(42, 12, 57, 29, nv[0])
    c.span(43, 13, 56, 19, nv[1])
    c.span(43, 22, 56, 29, rd[0])
    c.hline(42, 57, 20, tl[5])
    c.hline(42, 57, 21, ku[0])
    draw_bottle(43, 19, 5, 3, pk[2], pk[5], wh[6], wh[5])
    draw_bottle(47, 19, 6, 2, tl[3], tl[5], og[5], wh[5])
    draw_bottle(50, 19, 5, 3, ch[4], og[5], wh[5], rd[3])
    draw_bottle(54, 19, 6, 2, bl[3], gl[6], wh[6], og[4])
    draw_bottle(43, 29, 6, 2, gr[3], gr[5], wh[6], og[5])
    draw_bottle(46, 29, 5, 3, og[3], og[5], ku[2], wh[5])
    draw_bottle(50, 29, 6, 2, pk[3], pk[5], tl[5], None)
    c.span(53, 28, 54, 29, gl[5])
    c.span(55, 28, 56, 29, gl[4])
    c.span(54, 26, 55, 27, wh[5])

    # Center Feature Alcove: Arched Holo-Bottle Showcase (x=24..39, y=12..29)
    c.span(24, 12, 39, 29, gl[0])
    c.hline(24, 26, 12, ku[1])
    c.hline(37, 39, 12, ku[1])
    c.px(24, 13, ku[1])
    c.px(39, 13, ku[1])
    c.hline(26, 37, 12, tl[4])
    c.hline(28, 35, 27, wh[5])
    c.hline(27, 36, 28, tl[5])
    c.hline(28, 35, 29, st[3])
    c.span(29, 14, 34, 26, gl[1])
    # Levitating Signature Crystal Holo-Decanter
    c.hline(31, 32, 15, wh[6])
    c.hline(31, 32, 16, tl[5])
    c.span(29, 18, 34, 22, tl[4])
    c.span(30, 17, 33, 24, gl[5])
    c.vline(30, 17, 23, wh[6])
    c.span(31, 19, 32, 22, pk[4])
    c.px(31, 20, pk[5])
    c.hline(25, 27, 17, tl[5])
    c.hline(25, 26, 19, pk[4])
    c.hline(36, 38, 18, tl[5])
    c.hline(37, 38, 20, og[5])

    # Lower Bar Prep Ledge (5px deep 3/4 counter: y=30..34, jutting x=2..61!)
    c.span(2, 30, 61, 34, ku[0])
    c.hline(3, 60, 30, ib[5])
    c.hline(3, 60, 31, ib[4])
    c.hline(3, 60, 32, ib[3])
    c.hline(3, 60, 33, ib[4])
    c.hline(3, 60, 34, wh[4])

    # Distinct bar prep props sitting cleanly on the 5px 3/4 counter ledge:
    # 1) Ice bucket with cyan ice cubes + chrome cocktail shaker (x=18..24, y=28..32)
    c.span(18, 30, 21, 32, ku[1])
    c.span(19, 30, 20, 32, st[4])
    c.px(19, 29, gl[6])          # ice cube glint 1
    c.px(20, 29, tl[5])          # ice cube glint 2
    c.span(22, 29, 23, 32, st[5])  # chrome cocktail shaker
    c.px(22, 28, wh[6])
    # 2) Twin-nozzle neon synth-draft dispenser tower on right-center (x=40..44, y=28..32)
    c.span(41, 29, 42, 32, ku[1])
    c.vline(41, 29, 32, st[5])
    c.px(40, 29, pk[5])          # pink draft tap handle
    c.px(43, 29, tl[5])          # cyan draft tap handle

    # Under-counter shadow + neon LED trim + 4 ribbed base cabinet doors (y=35..44)
    c.hline(3, 60, 35, ku[0])
    c.hline(4, 59, 36, tl[3])
    c.hline(24, 39, 36, pk[4])

    c.span(3, 37, 60, 44, ku[0])
    for dx0, dx1 in ((4, 16), (18, 30), (33, 45), (47, 59)):
        c.span(dx0, 37, dx1, 42, st[1])
        c.vline(dx0, 37, 42, st[3])
        for rx in range(dx0 + 2, dx1 - 1, 3):
            c.vline(rx, 38, 41, ku[1])
        c.px(dx1 - 2, 39, st[5])
    c.hline(5, 58, 43, ku[1])
    for lx in (10, 24, 39, 53):
        c.hline(lx, lx + 2, 44, tl[2] if lx < 35 else pk[2])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, Canvas] = {
        "cp-v1-in-neon-window-shrine": build_neon_window_shrine(),
        "cp-v1-in-tangled-cable-junction": build_tangled_cable_junction(),
        "cp-v1-in-arcade-cabinet-pair": build_arcade_cabinet_pair(),
        "cp-v1-in-x-ray-lightboard-desk": build_xray_lightboard_desk(),
        "cp-v1-in-capsule-sleep-pod-stack": build_capsule_sleep_pod_stack(),
        "cp-v1-in-holo-city-projection-table": build_holo_city_projection_table(),
        "cp-v1-in-dancefloor-neon-rug": build_dancefloor_neon_rug(),
        "cp-v1-in-holo-liquor-backbar": build_holo_liquor_backbar(),
    }
    for item_id, canvas in sprites.items():
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
