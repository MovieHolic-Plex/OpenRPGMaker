#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b08
(폐허 진입로·바리케이드·지하배수로·폐단지 10종:
 1. jp-j18-ruin-gate-arch  (4x3 = 64x48, A) - Rusted ajar iron entrance gate arch with faded KEEP OUT plaque & ivy (NO people)
 2. jp-j18-ruin-barricade  (4x2 = 64x32, B) - Weathered wooden planks nailed across rusted sawhorse barricades
 3. jp-j18-ruin-drain-pipe (4x3 = 64x48, A) - Mossy concrete stormwater drainage culvert mouth with rusted grate & dark water
 4. jp-j18-ruin-scaffold   (3x4 = 48x64, A) - Weathered rusted tubular steel scaffolding tower with torn grey mesh sheet
 5. jp-j18-ruin-danchi-mb  (3x3 = 48x48, A) - Rusted battered abandoned apartment-block mailbox wall with open doors & flyers
 6. jp-j18-ruin-trash-pile (3x2 = 48x32, B) - Corner heap of broken CRT monitor, rusted folding chair, boxes & black trash bags
 7. jp-j18-ruin-water-tnk  (3x3 = 48x48, A) - Mossy peeling grey FRP rooftop water storage tank on rusted steel stilts
 8. jp-j18-ruin-stair-brk  (3x3 = 48x48, A) - Crumbling concrete exterior stairwell with rusted handrail & fallen plaster
 9. jp-j18-ruin-puddle-oil (3x2 = 48x32, C) - Walkable ground decal of iridescent dark rainwater & oil puddle on cracked concrete
10. jp-j18-ruin-vine-wall  (4x2 = 64x32, A) - Thick creeping dark-green ivy vine drapery climbing cracked grey concrete ruin wall)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: int, cy: int, rx: int, ry: int, c: RGBA) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nx = (x - cx) / max(0.5, rx + 0.35)
                ny = (y - cy) / max(0.5, ry + 0.35)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_ivy_cluster(c: PixelCanvas, cx: int, cy: int, size: int = 2) -> None:
    """Paint a crisp multi-layered dark-green ivy leaf cluster (non-blob Beodeul leaf pockets)."""
    fl = P["foliage"]
    ms = P["moss"]
    gr = P["green"]
    if size <= 1:
        c.px(cx, cy + 1, fl[0])
        c.px(cx + 1, cy + 1, fl[1])
        c.px(cx, cy, fl[3])
        c.px(cx - 1, cy, fl[2])
        c.px(cx, cy - 1, fl[4])
        return
    # Deep shadow pocket underneath
    for dx, dy in [(-1, 2), (0, 2), (1, 2), (2, 1), (-2, 1)]:
        c.px(cx + dx, cy + dy, fl[0])
    # Dark green mid-shadow body
    for dx, dy in [(-1, 1), (0, 1), (1, 1), (-2, 0), (1, 0), (2, 0), (0, -1), (1, -1)]:
        c.px(cx + dx, cy + dy, fl[2])
    # Rich ivy leaf midtone
    for dx, dy in [(-1, 0), (0, 0), (-1, -1), (1, -2)]:
        c.px(cx + dx, cy + dy, gr[2])
    # Upper-left sunlit leaf tips
    c.px(cx - 1, cy - 1, fl[4])
    c.px(cx, cy - 2, ms[3])


# ---------------------------------------------------------------------------
# 1. jp-j18-ruin-gate-arch (4x3 = 64x48, Class A)
# Rusted ajar iron entrance gate arch of an abandoned facility with faded
# KEEP OUT plaque and creeping ivy. Open walkthrough, NO people.
# ---------------------------------------------------------------------------
def gen_ruin_gate_arch() -> None:
    c = PixelCanvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    ap = P["asphalt"]
    yl = P["yellow"]
    rd = P["red"]
    cr = P["cream"]
    fl = P["foliage"]
    ms = P["moss"]
    wd = P["wood"]

    # Ground contact shadows under left/right pillars & ajar iron gate wings (center x=25..38 open walkthrough!)
    c.rect(2, 43, 15, 46, ap[0])
    c.rect(14, 43, 25, 45, ap[0])
    c.rect(48, 43, 61, 46, ap[0])
    # Angled ground shadow for right gate leaf swung forward-ajar
    for dx in range(11):
        sy = 45 - dx // 4
        c.hline(38 + dx, 40 + dx, sy + 1, ap[0])

    # Helper for flanking weathered 3/4 concrete gate piers
    def draw_gate_pier(x0: int, x1: int) -> None:
        # 6px deep 3/4 Pier Cap Slab (y=12..17)
        c.box(x0 - 1, 12, x1 + 1, 19, cn[0])
        c.rect(x0, 13, x1, 17, cn[4])
        c.hline(x0, x1, 13, cn[5])
        c.hline(x0, x1, 18, cn[5])  # 1px front bevel
        c.hline(x0, x1, 19, pv[0])  # 1px eave shadow

        # Vertical concrete shaft (y=20..44)
        c.box(x0, 20, x1, 44, cn[0])
        c.rect(x0 + 1, 20, x1 - 1, 43, cn[3])
        c.vline(x0 + 1, 20, 43, cn[4])
        c.vline(x1 - 1, 20, 43, cn[2])
        # Ashlar block horizontal joints
        for jy in (25, 31, 37):
            c.hline(x0 + 1, x1 - 1, jy, cn[1])
            c.hline(x0 + 1, x1 - 2, jy + 1, cn[4])
        # Base plinth (y=41..44)
        c.box(x0 - 1, 41, x1 + 1, 44, cn[0])
        c.hline(x0, x1, 42, cn[4])
        c.hline(x0, x1, 43, cn[2])

    draw_gate_pier(3, 13)
    draw_gate_pier(50, 60)

    # Cracks, spalled concrete & rust hinge stains on piers
    c.line(7, 22, 10, 29, cn[0])
    c.px(8, 25, cn[5])
    c.rect(10, 32, 12, 36, pv[2])
    c.rect(52, 26, 55, 30, pv[1])
    c.line(55, 29, 58, 36, cn[0])
    c.rect(51, 38, 55, 40, ms[2])

    # Overhead Rusted Iron Facility Arch Lintel / Box-Truss Header (x=6..57, y=2..14)
    # Ornamental iron spear finials along top ridge (y=0..2)
    for fx in range(16, 49, 4):
        if 23 <= fx <= 40:
            continue
        c.px(fx, 1, st[0])
        c.px(fx, 2, ch[3])

    # 5px deep 3/4 Top Iron Box Beam (y=2..6) bridging across the two piers
    c.box(6, 2, 57, 12, kr[0])
    c.rect(7, 3, 56, 6, ib[3])
    c.hline(7, 56, 3, ib[4])
    # Rust patches across top beam plane
    c.rect(11, 4, 18, 6, ch[3])
    c.rect(39, 3, 47, 6, ch[2])
    c.px(42, 4, ch[4])
    c.hline(7, 56, 7, ib[5])  # crisp 1px front top lip
    c.hline(12, 19, 7, ch[4])
    c.hline(7, 56, 8, kr[0])  # 1px under-lip shadow

    # Vertical Truss Webbing & Arched Iron Spandrels (y=9..15)
    c.rect(7, 9, 56, 11, ib[1])
    for tx in range(10, 55, 4):
        c.vline(tx, 9, 11, ch[3] if (tx % 8 == 2) else ib[3])
    # Curved iron corner brackets meeting piers (y=12..17)
    for dx in range(5):
        c.hline(14, 18 - dx, 12 + dx, kr[0])
        c.hline(14, 17 - dx, 12 + dx, ch[2] if dx % 2 else ib[2])
        c.hline(45 + dx, 49, 12 + dx, kr[0])
        c.hline(46 + dx, 49, 12 + dx, ib[2])

    # Faded KEEP OUT / 立入禁止 Warning Plaque centered on overhead arch (x=21..42, y=5..14)
    # 3px 3/4 top rim of thick metal sign box (y=5..7)
    c.box(21, 5, 42, 14, kr[0])
    c.hline(22, 41, 6, st[4])
    c.hline(22, 41, 7, yl[4])
    # Weathered yellow-cream plaque face with red danger header & faded dark lettering
    c.rect(22, 8, 41, 13, cr[4])
    c.hline(22, 41, 8, rd[3])
    c.hline(22, 41, 9, rd[2])
    # Crisp pixel "KEEP OUT" / kanji block glyphs on y=10..12
    for gx in (24, 26, 28, 30, 33, 35, 37, 39):
        c.vline(gx, 10, 12, kr[1])
    c.px(25, 11, kr[1])
    c.px(29, 10, kr[1])
    c.px(34, 12, kr[1])
    c.px(38, 10, kr[1])
    # Rust streak bleeding down right half of plaque
    c.rect(36, 8, 40, 10, ch[3])
    c.vline(37, 10, 13, ch[4])

    # Left Wrought-Iron Gate Leaf (closed/latched slightly back: x=14..24, y=18..43)
    # Top rail (y=19..20), middle lock rail (y=30..31), bottom kick plate (y=39..42)
    c.hline(14, 24, 19, kr[0])
    c.hline(14, 24, 20, ch[3])
    c.hline(14, 24, 30, kr[0])
    c.hline(14, 24, 31, ib[3])
    c.rect(14, 39, 24, 42, kr[0])
    c.rect(15, 40, 23, 41, ch[2])
    # Vertical iron picket bars with spear tips
    for px_x in (15, 18, 21, 24):
        c.px(px_x, 17, st[0])
        c.px(px_x, 18, ch[4])
        c.vline(px_x, 19, 43, ib[2] if px_x != 18 else ch[3])
        if px_x < 24:
            c.vline(px_x - 1, 21, 38, kr[0])
    # Dangling broken steel chain hanging from left gate latch (x=24..25, y=31..37)
    c.vline(24, 31, 36, st[4])
    c.px(25, 35, ch[3])
    c.px(25, 37, st[3])

    # Right Wrought-Iron Gate Leaf — SWUNG AJAR FORWARD in 3/4 perspective (x=39..49, y=18..46)
    # Hinge side at x=49 (y=19..43) steps forward-left 3px down to latch post at x=39 (y=22..46)!
    for dx in range(11):
        gx = 49 - dx
        y_off = dx // 3  # 0 at hinge x=49 -> +3 at free end x=39
        # Top rail & mid rail & bottom kick plate sloped in 3/4 ajar plane
        c.px(gx, 19 + y_off, kr[0])
        c.px(gx, 20 + y_off, ib[4] if dx % 2 == 0 else ch[3])
        c.px(gx, 31 + y_off, kr[0])
        c.px(gx, 32 + y_off, ch[3])
        c.vline(gx, 40 + y_off, 43 + y_off, kr[0])
        c.vline(gx, 41 + y_off, 42 + y_off, ch[2] if dx > 4 else ib[2])
    # Vertical pickets on ajar right gate leaf
    for dx in (0, 3, 6, 10):
        gx = 49 - dx
        y_off = dx // 3
        c.px(gx, 17 + y_off, kr[0])
        c.px(gx, 18 + y_off, st[4])
        c.vline(gx, 19 + y_off, 44 + y_off, ib[3] if dx != 6 else ch[4])
        if dx == 10:
            # Thick front latch stile & broken padlock at x=39
            c.vline(38, 21, 45, kr[0])
            c.rect(37, 33, 39, 35, yl[3])  # rusted brass padlock hanging open
            c.px(38, 32, st[4])

    # Creeping Dark-Green Ivy climbing left pillar, wrapping over top-left arch & right pier base
    # Woody vine stem climbing left pier
    c.line(4, 43, 6, 28, wd[2])
    c.line(6, 28, 10, 15, wd[2])
    c.line(10, 15, 17, 5, wd[2])
    for ix, iy, sz in [
        (5, 41, 2), (4, 36, 2), (7, 32, 2), (6, 26, 2), (9, 21, 2),
        (7, 15, 2), (11, 13, 2), (12, 8, 2), (16, 5, 2), (20, 4, 1),
        (15, 11, 1), (57, 42, 2), (59, 37, 2), (56, 33, 1), (54, 15, 1),
    ]:
        draw_ivy_cluster(c, ix, iy, sz)
    # Hanging ivy tendrils dripping from under left arch spandrel
    c.vline(13, 13, 18, fl[1])
    c.px(13, 19, fl[3])
    c.vline(17, 10, 15, fl[2])
    c.px(17, 16, ms[3])

    c.save("jp-j18-ruin-gate-arch")


# ---------------------------------------------------------------------------
# 2. jp-j18-ruin-barricade (4x2 = 64x32, Class B)
# Weathered wooden planks nailed across rusted sawhorse barricades blocking
# a crumbling dark corridor.
# ---------------------------------------------------------------------------
def gen_ruin_barricade() -> None:
    c = PixelCanvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]
    ch = P["cha"]
    yl = P["yellow"]
    rd = P["red"]
    cn = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow & crumbling corridor rubble chunks
    c.rect(4, 27, 60, 29, ap[0])
    c.hline(7, 57, 30, ap[0])

    # Crumbling corridor floor concrete chunks behind & around legs
    for rx, ry, rw in [(3, 24, 4), (27, 26, 5), (34, 25, 4), (57, 25, 5)]:
        c.rect(rx, ry, rx + rw - 1, ry + 2, cn[1])
        c.hline(rx, rx + rw - 1, ry, cn[4])
        c.px(rx + 1, ry, cn[5])

    # Helper to draw a 3/4 rusted steel A-frame sawhorse barricade (rear legs higher/darker, front legs lower)
    def draw_sawhorse(x0: int, x1: int) -> None:
        # Rear support legs (stepped 3px higher & darker: y=14..25)
        for lx in (x0 + 3, x1 - 2):
            c.line(lx, 13, lx + 2, 25, st[0])
            c.line(lx + 1, 13, lx + 3, 25, st[2])
            c.hline(lx + 1, lx + 3, 25, ch[2])

        # Front A-frame legs (brighter & lower: y=14..28)
        c.line(x0 + 2, 14, x0, 28, st[0])
        c.line(x0 + 3, 14, x0 + 1, 28, ch[3])
        c.hline(x0 - 1, x0 + 2, 28, ch[2])

        c.line(x1 - 3, 14, x1 - 1, 28, st[0])
        c.line(x1 - 2, 14, x1, 28, st[3])
        c.hline(x1 - 2, x1 + 1, 28, ch[3])

        # Horizontal tie-bar between front & rear legs (3/4 side depth strut)
        c.line(x0 + 1, 22, x0 + 4, 20, st[2])
        c.line(x1 - 1, 22, x1 - 3, 20, ch[3])

        # 5px deep 3/4 Sawhorse Top Hazard Beam (y=8..12) + 1px front face (y=13..14)
        c.box(x0, 8, x1, 14, kr[0])
        for bx in range(x0 + 1, x1):
            stripe = ((bx - x0) // 3) % 2 == 0
            top_c = yl[4] if stripe else kr[2]
            frt_c = yl[3] if stripe else kr[1]
            # Heavy rust patches breaking up old yellow/black paint
            if bx in (x0 + 5, x0 + 6, x1 - 5, x1 - 4):
                top_c = ch[3]
                frt_c = ch[2]
            c.vline(bx, 9, 12, top_c)
            if stripe and top_c == yl[4]:
                c.px(bx, 9, yl[5])
            c.px(bx, 13, frt_c)

    # Left & Right Rusted Sawhorses
    draw_sawhorse(6, 27)
    draw_sawhorse(36, 57)

    # Helper to draw a weathered rough wooden plank with 2px 3/4 top thickness, wood grain, splinters & nails
    def draw_plank(x0: int, y0: int, x1: int, h: int, slope_num: int, dark_variant: bool = False) -> None:
        r_main = wd if dark_variant else cd
        for x in range(x0, x1 + 1):
            dy = ((x - x0) * slope_num) // max(1, (x1 - x0))
            yt = y0 + dy
            yb = yt + h - 1
            # Jagged splintered plank ends
            if x in (x0, x1) and (h >= 5):
                c.px(x, yt + 1, dw[0])
                c.px(x, yb - 1, dw[0])
                c.px(x, yt + 2, r_main[3])
                continue
            if x in (x0 + 1, x1 - 1):
                c.vline(x, yt, yb, dw[0])
                c.vline(x, yt + 1, yb - 1, r_main[3])
                continue
            c.px(x, yt, dw[0])
            c.px(x, yt + 1, r_main[5])  # 3/4 top edge thickness highlight
            for py in range(yt + 2, yb):
                grain = r_main[3] if ((x + py * 3) % 7 != 0) else r_main[2]
                if py == yt + 3 and (x % 11 in (3, 4, 5)):
                    grain = r_main[4]
                c.px(x, py, grain)
            c.px(x, yb, dw[1])

    # Plank 1: Long upper weathered cedar plank nailed across both sawhorses (x=2..61, y=4..9, slight +1px tilt)
    draw_plank(2, 4, 61, 6, slope_num=1, dark_variant=False)
    # Dark split crack & nail heads on Plank 1
    c.hline(25, 31, 7, dw[1])
    for nx, ny in [(9, 6), (10, 8), (23, 6), (40, 7), (53, 7), (54, 8)]:
        c.px(nx, ny, st[5])
        c.px(nx, ny + 1, ch[2])

    # Plank 2: Lower dark weathered timber board nailed across lower legs (x=3..60, y=16..21, -1px reverse tilt)
    draw_plank(3, 17, 60, 6, slope_num=-1, dark_variant=True)
    for nx, ny in [(8, 19), (24, 18), (39, 18), (54, 17)]:
        c.px(nx, ny, st[5])
        c.px(nx + 1, ny, ch[3])

    # Plank 3: Diagonal cross-brace board nailed across center corridor gap (x=20..44, y=8..22)
    for step in range(25):
        bx = 20 + step
        by = 9 + (step * 10) // 24
        c.px(bx, by, dw[0])
        c.px(bx, by + 1, cd[5])
        c.px(bx, by + 2, cd[4])
        c.px(bx, by + 3, cd[3])
        c.px(bx, by + 4, dw[1])
    # Faded red spray-painted hazard 'X' mark on center cross-board & rusted nail heads
    c.line(29, 13, 34, 17, rd[3])
    c.line(34, 13, 29, 17, rd[3])
    c.px(22, 11, st[5])
    c.px(41, 19, st[5])

    # Torn yellow caution tape tail dangling from right sawhorse end (x=57..60, y=14..23)
    c.vline(58, 14, 21, yl[4])
    c.px(59, 17, kr[1])
    c.px(58, 19, kr[1])
    c.px(59, 22, yl[3])

    c.save("jp-j18-ruin-barricade")


# ---------------------------------------------------------------------------
# 3. jp-j18-ruin-drain-pipe (4x3 = 64x48, Class A)
# Mossy concrete stormwater drainage culvert mouth with rusted iron grate bars
# and trickling dark water.
# ---------------------------------------------------------------------------
def gen_ruin_drain_pipe() -> None:
    c = PixelCanvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ch = P["cha"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]
    gl = P["glass"]
    tl = P["teal"]
    kr = P["kuro"]
    ink = P["ink"]
    ap = P["asphalt"]

    # Ground contact shadow & wet concrete outflow channel apron (x=4..59, y=39..46)
    c.rect(4, 40, 59, 45, ap[0])
    c.hline(12, 51, 46, ap[0])

    # 1. Brutalist Concrete Culvert Headwall Structure (x=4..59, y=3..41)
    # Deep 9px 3/4 Top Concrete Embankment Coping Deck (y=3..11)
    c.box(4, 3, 59, 13, cn[0])
    c.rect(5, 4, 58, 11, cn[4])
    c.hline(5, 58, 4, cn[5])
    c.hline(6, 52, 5, cn[5])
    # Expansion joints & cracks across top deck
    c.vline(20, 4, 11, cn[2])
    c.vline(43, 4, 11, cn[2])
    c.line(29, 5, 33, 10, cn[1])
    c.px(31, 7, cn[5])
    # Crisp 1px front coping bevel (y=12) + 1px dark eave shadow (y=13)
    c.hline(5, 58, 12, cn[5])
    c.hline(5, 58, 13, pv[0])

    # Vertical Concrete Headwall & Wingwalls (x=5..58, y=14..40)
    c.box(5, 14, 58, 40, cn[0])
    c.rect(6, 14, 57, 39, cn[3])
    # Formwork horizontal concrete lift seams & tie-rod holes
    for hy in (21, 29, 36):
        c.hline(6, 57, hy, cn[2])
        c.hline(6, 57, hy + 1, cn[4])
    for hx in (9, 13, 50, 54):
        for hy in (17, 25, 33):
            c.px(hx, hy, pv[1])
    # Stepped concrete wingwall buttresses on left (x=5..14) and right (x=49..58)
    c.vline(14, 14, 39, cn[1])
    c.vline(49, 14, 39, cn[1])
    c.vline(6, 14, 39, cn[4])
    c.vline(57, 14, 39, cn[1])

    # Damp algae & vertical water-seepage stains down concrete face
    for sx, sy1, sy2 in [(10, 14, 35), (12, 14, 28), (51, 14, 37), (53, 18, 39)]:
        c.vline(sx, sy1, sy2, pv[2])
    for sx, sy1, sy2 in [(8, 14, 24), (52, 14, 27), (16, 14, 19), (47, 14, 20)]:
        c.vline(sx, sy1, sy2, ms[2])

    # 2. Semicircular Arched Stormwater Culvert Mouth (cx=31.5, x=16..47, y=16..40)
    # Outer moulded concrete arch ring (rx=16, ry=13 centered at (31, 29), extending down to y=40)
    for y in range(15, 41):
        for x in range(15, 48):
            dx = (x - 31.5) / 16.2
            dy = (y - 29.0) / 13.5 if y < 29 else 0.0
            dist2 = dx * dx + dy * dy
            if dist2 <= 1.0:
                if dist2 > 0.77 or x in (15, 16, 46, 47):
                    # Moulded concrete arch voussoir ring
                    c.px(x, y, cn[4] if y < 24 else cn[2])
                else:
                    # Pitch-dark recessed culvert interior void
                    c.px(x, y, kr[0])

    # Inner 3/4 concrete tunnel barrel thickness visible along upper-right inside rim!
    for y in range(18, 39):
        for x in range(18, 45):
            if c.get(x, y) == kr[0]:
                dx = (x - 31.5) / 14.0
                dy = (y - 29.0) / 11.2 if y < 29 else 0.0
                d2 = dx * dx + dy * dy
                # Show 3px curved inner concrete ceiling/right-wall depth inside tunnel
                if d2 > 0.72 and (y < 24 or x > 39):
                    c.px(x, y, pv[0] if y < 21 else pv[1])
                elif y >= 37:
                    # Wet dark submerged tunnel floor inside mouth
                    c.px(x, y, gl[0])

    # Crisp dark outline inside culvert arch opening
    for x in range(17, 46):
        for y in range(17, 40):
            if c.get(x, y) in (kr[0], pv[0], pv[1], gl[0]):
                if c.get(x, y - 1) in (cn[2], cn[3], cn[4]):
                    c.px(x, y - 1, cn[0])

    # 3. Rusted Iron Security Grate Bars across Culvert Mouth
    # Horizontal rusted iron anchor cross-bar at y=25..26
    c.hline(17, 45, 25, ch[0])
    c.hline(17, 45, 26, ch[3])
    # Vertical iron bars (bar at x=33 is rusted/snapped off halfway leaving an eerie gap!)
    for bx in (20, 24, 28, 33, 37, 41):
        # Find top of arch at this x
        y_top = 18
        while y_top < 30 and c.get(bx, y_top) not in (kr[0], pv[0], pv[1]):
            y_top += 1
        y_end = 30 if bx == 33 else 39  # x=33 corroded & bent short!
        for by in range(y_top, y_end + 1):
            c.px(bx, by, ch[3] if (by % 4 != 0) else ch[4])
            c.px(bx + 1, by, ch[1] if by < 34 else ms[1])
        if bx == 33:
            # Bent corroded bar tip
            c.px(34, 31, ch[3])
            c.px(34, 32, ch[2])

    # 4. Concrete Outflow Sill & Trickling Dark Stormwater Stream (x=13..50, y=39..46)
    # Flanking concrete apron curbs (x=11..16 & x=46..52, y=40..45)
    c.box(10, 40, 16, 45, cn[0])
    c.rect(11, 41, 15, 43, cn[3])
    c.box(47, 40, 53, 45, cn[0])
    c.rect(48, 41, 52, 43, cn[3])

    # Dark murky green-blue stormwater trickling out over mossy sill into outflow pool
    c.rect(17, 39, 46, 45, gl[0])
    c.rect(18, 40, 45, 44, tl[0])
    # Trickling water ribbons & ripples flowing forward-down from between grate bars
    for wx, wlen in [(22, 5), (26, 6), (30, 6), (32, 6), (35, 5), (39, 5), (43, 4)]:
        c.vline(wx, 39, 39 + wlen, gl[1])
        if wx in (26, 31, 35, 39):
            c.px(wx, 40, gl[3])
    # Horizontal water surface glints & wet sill foam
    c.hline(23, 27, 41, tl[2])
    c.hline(31, 36, 43, gl[3])
    c.px(33, 43, gl[5])
    c.px(25, 41, gl[4])
    c.hline(38, 42, 42, md[2])
    c.hline(17, 46, 46, ink[0])

    # 5. Thick Moss & Creeping Weeds across Concrete Coping, Wingwalls & Wet Apron
    moss_patches = [
        (5, 4, 15, 8),
        (45, 4, 57, 9),
        (24, 9, 31, 11),
    ]
    for x1, y1, x2, y2 in moss_patches:
        for my in range(y1, y2 + 1):
            for mx in range(x1, x2 + 1):
                if (mx * 3 + my * 5) % 4 != 0:
                    c.px(mx, my, ms[2] if my > y1 + 1 else ms[3])
    # Draping moss & ivy clusters over coping edge & wet culvert base
    for ix, iy, sz in [
        (8, 11, 2), (13, 13, 1), (50, 11, 2), (55, 13, 2),
        (13, 39, 2), (16, 42, 1), (48, 39, 2), (51, 43, 1),
    ]:
        draw_ivy_cluster(c, ix, iy, sz)

    c.save("jp-j18-ruin-drain-pipe")


# ---------------------------------------------------------------------------
# 4. jp-j18-ruin-scaffold (3x4 = 48x64, Class A)
# Weathered rusted tubular steel construction scaffolding tower draped with a
# torn grey mesh safety sheet.
# ---------------------------------------------------------------------------
def gen_ruin_scaffold() -> None:
    c = PixelCanvas(48, 64)
    st = P["steel"]
    ib = P["ibushi"]
    ch = P["cha"]
    br = P["brick"]
    cd = P["cedar"]
    wd = P["wood"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    fl = P["foliage"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact projection shadow connecting rear standards (y=56) to front standards (y=62)
    c.rect(5, 59, 39, 61, ap[0])
    c.rect(9, 55, 43, 57, ap[0])
    c.line(6, 60, 10, 55, ap[0])
    c.line(37, 60, 41, 55, ap[0])

    # 3/4 Tower Coordinates:
    # Rear standards: RL x=10..11, RR x=40..41, y=2..55 (6px higher & shaded darker for true 3/4 depth!)
    # Front standards: FL x=5..6,  FR x=35..36, y=8..61

    # 1. Rear Standards & Rear X-Braces (drawn first behind platforms & mesh)
    for rx in (10, 40):
        c.vline(rx, 2, 55, st[0])
        c.vline(rx + 1, 2, 55, st[2])
        # Rust segments on rear pipes
        c.vline(rx + 1, 18, 25, ch[2])
        c.vline(rx + 1, 39, 46, ch[2])
        c.rect(rx - 1, 54, rx + 2, 55, ch[1])  # rear base jack plate

    # Rear horizontal ledgers at y=5, y=25, y=45
    for ry in (5, 25, 45):
        c.hline(11, 40, ry, st[0])
        c.hline(11, 40, ry + 1, st[2])

    # Rear bay diagonal X-braces (upper: y=6..24, lower: y=26..44)
    c.line(12, 6, 39, 24, st[1])
    c.line(39, 6, 12, 24, ch[2])
    c.line(12, 26, 39, 44, st[1])
    c.line(39, 26, 12, 44, st[1])

    # Side 3/4 depth ledgers connecting Front (x=6 / 36) up-right to Rear (x=10 / 40)
    for fy in (11, 31, 50):
        for side_x in (6, 36):
            c.line(side_x, fy, side_x + 4, fy - 6, st[0])
            c.line(side_x, fy + 1, side_x + 4, fy - 5, ch[3] if fy == 31 else st[3])

    # 2. Two Deep 7px 3/4 Planked Catwalk Decks (Upper deck y=6..12, Mid deck y=26..32)
    # Each deck bridges from rear ledger (x=10..40, y_rear) forward-left to front ledger (x=6..36, y_front)!
    def draw_catwalk_deck(y_rear: int) -> None:
        # 7px deep parallelogram/orthographic horizontal plank deck (y_rear .. y_rear+6)
        for dy in range(7):
            # Shift x 4px from rear (10..40) to front (6..36)
            sx = 10 - (dy * 4) // 6
            ex = 40 - (dy * 4) // 6
            c.px(sx - 1, y_rear + dy, wd[0])
            c.px(ex + 1, y_rear + dy, wd[0])
            for px_x in range(sx, ex + 1):
                if dy in (0, 6):
                    col = st[3] if dy == 0 else cd[5]
                elif dy == 3:
                    # Plank split gap between two parallel catwalk boards
                    col = wd[1]
                else:
                    # Weathered cedar / perforated steel scaffold planks
                    rusted_spot = (px_x + dy * 5) % 11 in (0, 1)
                    col = ch[3] if rusted_spot else (cd[4] if dy < 3 else cd[3])
                c.px(px_x, y_rear + dy, col)
        # Front 2px plank thickness & steel support ledger (y_rear+7 .. y_rear+8)
        c.hline(6, 36, y_rear + 7, wd[2])
        c.hline(6, 36, y_rear + 8, st[0])

    draw_catwalk_deck(26)
    draw_catwalk_deck(6)

    # Internal steel access ladder leaning from ground to mid deck on left bay (x=9..14, y=33..59)
    c.line(9, 59, 11, 34, st[0])
    c.line(13, 59, 15, 34, st[3])
    for rung_y in range(37, 58, 4):
        rx_off = (59 - rung_y) // 12
        c.hline(9 + rx_off, 13 + rx_off, rung_y, ch[4])

    # Front bay lower X-brace (visible on left & through tears in mesh sheet: x=7..34, y=34..53)
    c.line(7, 34, 34, 53, ch[3])
    c.line(7, 35, 34, 54, st[0])
    c.line(34, 34, 7, 53, st[3])

    # 3. Front Vertical Tubular Steel Standards & Guardrails (FL x=5..6, FR x=35..36, y=7..61)
    # Upper front safety guardrail above top catwalk (y=8..9, standards extend to y=4!)
    for fx in (5, 35):
        c.vline(fx, 4, 61, st[0])
        c.vline(fx + 1, 4, 61, st[4])
        # Heavy orange-brown rust corrosion bands on front tubular poles
        for ry1, ry2 in [(15, 22), (35, 43), (52, 58)]:
            c.vline(fx + 1, ry1, ry2, ch[3])
            c.px(fx + 1, ry1 + 2, ch[4])
        # Yellow/rusted clamp couplers at joints
        for cy in (8, 13, 28, 33, 51):
            c.rect(fx - 1, cy, fx + 2, cy + 1, yl[3] if cy in (8, 33) else ch[4])
        # Steel base plate at y=60..61
        c.rect(fx - 1, 60, fx + 3, 61, st[0])
        c.hline(fx, fx + 2, 60, ch[3])

    # Top front safety handrail bar at y=8 & toe-board ledger at y=13
    c.hline(6, 35, 8, st[0])
    c.hline(6, 35, 9, st[4])
    c.hline(14, 22, 9, ch[3])

    # 4. Torn Grey Construction Mesh Safety Sheet (養生シート) draped across x=16..42, y=9..53
    # Wraps across right two-thirds of front face (x=16..36) and folds back along right 3/4 side (x=37..41)!
    for y in range(10, 52):
        # Natural wind-billow wave in left torn edge
        x_left = 16 + (1 if (18 <= y <= 29) else 0) + (2 if y >= 42 else 0)
        x_right = 41 - ((y - 10) // 16)
        for x in range(x_left, x_right + 1):
            # Jagged torn holes & tattered bottom hem cut-outs!
            if (24 <= x <= 29 and 27 <= y <= 33 and (x + y) % 2 == 0) or (25 <= x <= 28 and 28 <= y <= 32):
                continue  # Big ragged hole revealing mid catwalk & X-brace behind!
            if (19 <= x <= 21 and 18 <= y <= 21):
                continue  # Upper small rip
            if y >= 46:
                # Shredded hanging strips at bottom hem
                strip_id = (x - 16) // 4
                max_y = [51, 47, 53, 48, 50, 46][strip_id % 6]
                if y > max_y or (x % 4 == 3 and y >= 45):
                    continue

            # Vertical fold shading + woven mesh dither texture + right 3/4 side shadow
            if x >= 37:
                col = ib[1] if (x + y) % 2 == 0 else ib[2]
            else:
                fold = (x - 16) % 7
                if fold in (0, 1):
                    col = ib[4] if (x + y) % 2 == 0 else cw[2]
                elif fold in (2, 3, 4):
                    col = ib[3] if (x + y) % 3 != 0 else ib[2]
                else:
                    col = ib[2] if (x + y) % 2 == 0 else ib[1]
            # Water-stain & rust transfer spots on grey mesh
            if (32 <= x <= 35 and 33 <= y <= 38) or (18 <= x <= 21 and 34 <= y <= 37):
                col = ch[2] if (x + y) % 2 else ib[2]
            c.px(x, y, col)

    # Dark outline & grommet tie-cords along top edge of grey mesh sheet (y=9..10)
    c.hline(16, 36, 10, ib[0])
    c.line(36, 10, 41, 6, ib[0])
    for gx in range(18, 36, 4):
        c.px(gx, 11, cw[4])  # metal eyelet grommet
        c.vline(gx, 8, 10, cr_rope := P["cream"][3])  # rope lashing around top handrail

    # Creeping weeds & ivy wrapping lower-left scaffold leg base
    for ix, iy, sz in [(6, 58, 2), (8, 53, 1), (5, 48, 1), (36, 59, 1)]:
        draw_ivy_cluster(c, ix, iy, sz)

    c.save("jp-j18-ruin-scaffold")


# ---------------------------------------------------------------------------
# 5. jp-j18-ruin-danchi-mb (3x3 = 48x48, Class A)
# Rusted battered abandoned apartment-block entrance metal mailbox wall with
# hanging open doors and damp flyers.
# ---------------------------------------------------------------------------
def gen_ruin_danchi_mb() -> None:
    c = PixelCanvas(48, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ib = P["ibushi"]
    md = P["midori"]
    ch = P["cha"]
    br = P["brick"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    bl = P["blue"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow & concrete danchi vestibule plinth
    c.rect(3, 43, 45, 46, ap[0])

    # 1. Backing Concrete Danchi Entrance Wall + 7px Deep 3/4 Top Cabinet Hood (x=3..44, y=3..43)
    # 7px deep 3/4 Top Concrete & Steel Mailbox Bank Roof Plane (y=3..9)
    c.box(3, 3, 44, 11, cn[0])
    c.rect(4, 4, 43, 6, cn[4])
    c.hline(4, 43, 4, cn[5])
    # Projecting brushed/rusted steel mailbox cabinet top hood (x=4..43, y=7..9)
    c.rect(4, 7, 43, 9, st[3])
    c.hline(4, 43, 7, st[4])
    # Rust blotches & moss on top of mailbox bank
    c.rect(28, 7, 36, 9, ch[3])
    c.px(31, 8, ch[4])
    c.rect(6, 5, 11, 6, ms[2])
    # Crisp 1px front hood lip (y=10) + 1px dark eave shadow (y=11)
    c.hline(4, 43, 10, st[5])
    c.hline(29, 36, 10, ch[4])
    c.hline(4, 43, 11, kr[0])

    # Outer Concrete Side Jambs & Plinth Base (y=12..43)
    c.box(3, 12, 44, 43, cn[0])
    c.rect(4, 12, 5, 39, cn[3])
    c.rect(42, 12, 43, 39, cn[2])
    # Lower concrete plinth step (y=39..43)
    c.box(3, 39, 44, 43, cn[0])
    c.hline(4, 43, 40, cn[4])
    c.rect(4, 41, 43, 42, cn[2])
    c.rect(5, 41, 10, 42, ms[2])
    c.rect(38, 41, 42, 42, ch[2])

    # 2. Collective Steel Mailbox Bank Frame (4 cols x 3 rows = 12 Showa apartment compartments)
    # Frame area: x=5..42 (width 38px -> 4 cols of 9px + dividers), y=12..39 (height 28px -> 3 rows of 9px)
    c.rect(5, 12, 42, 39, st[0])

    col_xs = [6, 15, 24, 33]   # each box interior 8px wide (x..x+7)
    row_ys = [13, 22, 31]      # each box interior 8px tall (y..y+7)

    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            # Special states for rich haikyo storytelling:
            is_open_hanging = (r_idx == 0 and c_idx == 1) or (r_idx == 1 and c_idx == 2)
            is_missing_door = (r_idx == 2 and c_idx == 3)
            is_stuffed_flyers = (r_idx == 1 and c_idx == 0) or (r_idx == 2 and c_idx == 1)
            is_heavily_rusted = (r_idx == 0 and c_idx == 3) or (r_idx == 2 and c_idx == 0)

            if is_open_hanging or is_missing_door:
                # Pitch-dark hollow mailbox interior
                c.rect(cx, ry, cx + 7, ry + 7, kr[0])
                c.hline(cx, cx + 7, ry + 6, ib[1])  # dim dusty bottom shelf inside
                # Damp yellowed flyer sheet lying inside open box
                c.hline(cx + 1, cx + 5, ry + 6, cr[4])
                if r_idx == 1 and c_idx == 2:
                    c.hline(cx + 2, cx + 6, ry + 5, kn[4])
                    c.px(cx + 3, ry + 5, rd[3])
            else:
                # Closed Showa seafoam/grey steel mailbox door
                base_c = ch[2] if is_heavily_rusted else (md[2] if (c_idx + r_idx) % 2 == 0 else st[3])
                hi_c = ch[3] if is_heavily_rusted else (md[3] if (c_idx + r_idx) % 2 == 0 else st[4])
                c.rect(cx, ry, cx + 7, ry + 7, base_c)
                c.hline(cx, cx + 7, ry, hi_c)
                c.vline(cx, ry, ry + 7, hi_c)
                # Horizontal mail drop slot at ry+2
                c.hline(cx + 1, cx + 6, ry + 2, kr[0])
                c.hline(cx + 1, cx + 6, ry + 1, st[4] if not is_heavily_rusted else ch[4])
                # Tiny white apartment number nameplate (ry+4) & round dial lock (cx+6, ry+5)
                c.hline(cx + 1, cx + 3, ry + 4, cr[4])
                c.px(cx + 6, ry + 5, st[5])
                c.px(cx + 6, ry + 6, kr[1])
                # Rust drips under slot
                if (c_idx + r_idx) % 3 == 1:
                    c.vline(cx + 5, ry + 3, ry + 6, ch[3])

            if is_stuffed_flyers:
                # Damp paper flyers & red-header junk mail jammed overflowing out of the mail slot!
                c.rect(cx + 1, ry + 2, cx + 5, ry + 5, cr[5])
                c.hline(cx + 2, cx + 5, ry + 3, rd[3] if r_idx == 1 else bl[4])
                c.px(cx + 2, ry + 6, cr[4])
                c.px(cx + 3, ry + 6, kn[4])

    # Draw Battered Hanging Open Doors (drawn AFTER grid so they overlap lower boxes in 3D!)
    # 1) Box (row 0, col 1 -> cx=15, ry=13): steel door broken off top hinge, hanging askew down-right!
    c.box(15, 19, 22, 25, st[0])
    c.rect(16, 20, 21, 24, md[3])
    c.hline(17, 20, 22, kr[0])  # mail slot on hanging door
    c.px(20, 20, ch[3])

    # 2) Box (row 1, col 2 -> cx=24, ry=22): swung outward in 3/4 angle on left hinge (x=23..26, y=22..31)
    for dy in range(8):
        c.vline(23, 22 + dy, 23 + dy, st[0])
        c.px(24, 23 + dy, st[4])
        c.px(25, 24 + dy, md[2])
        c.px(26, 24 + dy, st[0])

    # 3. Scattered Soggy Flyers, Postcards & Envelopes spilled across concrete floor base (y=41..46)
    flyers = [
        (11, 43, 5, 3, cr[5], rd[3]),
        (18, 44, 6, 3, kn[4], bl[3]),
        (27, 42, 5, 3, cr[4], rd[2]),
        (33, 44, 5, 2, cr[5], ch[3]),
    ]
    for fx, fy, fw, fh, paper_c, ink_c in flyers:
        c.rect(fx, fy, fx + fw - 1, fy + fh - 1, paper_c)
        c.px(fx + 1, fy + 1, ink_c)
        c.px(fx + 2, fy + 1, ink_c)
        c.hline(fx, fx + fw - 1, fy + fh - 1, cr[2])  # damp paper edge shadow

    c.save("jp-j18-ruin-danchi-mb")


# ---------------------------------------------------------------------------
# 6. jp-j18-ruin-trash-pile (3x2 = 48x32, Class B)
# Abandoned corner heap of broken CRT monitor, rusted folding chair, soggy
# cardboard boxes and black trash bags.
# ---------------------------------------------------------------------------
def gen_ruin_trash_pile() -> None:
    c = PixelCanvas(48, 32)
    kr = P["kuro"]
    ap = P["asphalt"]
    st = P["steel"]
    ch = P["cha"]
    cd = P["cedar"]
    wd = P["wood"]
    sl = P["soil"]
    cr = P["cream"]
    cw = P["coolwhite"]
    gl = P["glass"]
    rd = P["red"]
    bl = P["blue"]
    ms = P["moss"]

    # Ground contact shadow under entire corner heap
    c.ellipse_fill(24, 27, 21, 3, ap[0])
    c.rect(5, 27, 43, 29, ap[0])

    # 1. Back-Left Soggy Collapsed Cardboard Boxes (x=3..19, y=9..26)
    # 5px deep 3/4 sagging cardboard top flaps (y=9..13)
    c.box(3, 9, 18, 25, wd[0])
    c.rect(4, 10, 17, 13, cd[4])
    c.hline(4, 17, 10, cd[5])
    # Caved-in damp center seam between top flaps
    c.hline(6, 15, 12, wd[2])
    c.px(10, 11, wd[1])
    c.px(11, 11, wd[1])
    # Front soggy cardboard face (y=14..24) with peeling packing tape & dark water-soaked base
    c.hline(4, 17, 14, cd[5])
    c.rect(4, 15, 17, 21, cd[3])
    c.rect(4, 21, 17, 24, sl[2])   # soggy dark wet bottom edge
    c.rect(9, 13, 11, 18, cr[4])   # peeling packing tape strip
    c.hline(6, 8, 17, rd[3])       # faded red fragile stamp

    # 2. Tilted Rusted Metal Folding Chair on Right (x=32..45, y=6..28) — NO people!
    # Curved tubular steel backrest arch (x=34..44, y=6..18)
    c.line(35, 7, 33, 25, st[0])
    c.line(36, 7, 34, 25, ch[3])
    c.line(44, 8, 41, 27, st[0])
    c.line(43, 8, 40, 27, st[3])
    c.hline(36, 43, 6, st[0])
    c.hline(36, 43, 7, ch[4])
    # Metal backrest panel (y=9..13)
    c.box(35, 9, 43, 13, st[0])
    c.rect(36, 10, 42, 12, bl[2])
    c.rect(39, 10, 41, 12, ch[3])  # rust patch on backrest
    # Folding X-leg scissor strut & 3/4 vinyl seat pad (x=31..42, y=17..22)
    c.line(34, 16, 44, 27, st[0])
    c.line(35, 16, 44, 26, ch[2])
    c.box(31, 17, 41, 21, kr[0])
    c.rect(32, 18, 40, 20, bl[2])
    c.hline(32, 40, 18, bl[3])
    c.px(36, 19, cr[4])  # ripped foam tear in seat cushion!
    c.px(37, 19, cr[3])

    # 3. Broken 90s Beige CRT Computer Monitor perched atop heap center (x=16..31, y=2..18)
    # Rear CRT electron-gun neck housing (3/4 top depth: x=19..28, y=2..5)
    c.box(18, 2, 29, 7, kr[0])
    c.rect(19, 3, 28, 5, cr[3])
    # 5px deep 3/4 yellowed-beige monitor top casing (x=16..31, y=4..8)
    c.box(16, 4, 31, 18, kr[0])
    c.rect(17, 5, 30, 8, cr[4])
    c.hline(17, 30, 5, cr[5])
    # Cooling vent slots on 3/4 top plane
    for vx in range(19, 29, 2):
        c.px(vx, 6, cr[1])
    # Front CRT plastic bezel (y=9..17)
    c.hline(17, 30, 9, cr[5])
    c.rect(17, 10, 30, 17, cr[3])
    c.px(29, 16, rd[2])  # dead power button
    # Shattered curved dark glass CRT screen (x=18..29, y=10..15)
    c.rect(18, 10, 29, 15, kr[0])
    c.rect(19, 11, 27, 14, gl[0])
    # Jagged glass crack spiderweb across smashed CRT tube
    c.line(20, 11, 25, 14, gl[5])
    c.line(25, 13, 28, 11, cw[4])
    c.px(23, 14, gl[4])
    c.px(22, 12, kr[0])  # dark puncture hole in center of glass

    # 4. Bulging Glossy Black Vinyl Trash Bags in foreground (x=6..35, y=15..29)
    def draw_trash_bag(cx: int, cy: int, rx: int, ry: int, knot_x: int) -> None:
        # Tied bunny-ear plastic knot on top
        c.px(knot_x - 1, cy - ry - 2, kr[2])
        c.px(knot_x + 1, cy - ry - 2, kr[3])
        c.hline(knot_x - 1, knot_x + 1, cy - ry - 1, kr[1])
        # Rounded bulging vinyl bag body
        c.ellipse_fill(cx, cy, rx, ry, kr[0])
        c.ellipse_fill(cx, cy, rx - 1, ry - 1, kr[1])
        c.ellipse_fill(cx - 1, cy - 1, rx - 2, max(1, ry - 2), kr[2])
        # Crisp glossy plastic crease highlights (upper-left specular glints!)
        c.line(cx - rx + 3, cy - ry + 2, cx - 1, cy - ry + 2, kr[4])
        c.px(cx - rx + 4, cy - ry + 2, cw[3])
        c.px(cx - 2, cy - 1, kr[4])
        c.px(cx + 2, cy + 1, ap[2])

    # Bag 1 (front-left: cx=13, cy=23, rx=6, ry=5)
    draw_trash_bag(13, 23, 6, 5, knot_x=13)
    # Bag 2 (front-center larger bag overlapping CRT base: cx=26, cy=22, rx=7, ry=6)
    draw_trash_bag(26, 22, 7, 6, knot_x=25)
    # Small rip at lower-right of Bag 2 spilling crumpled white paper & crushed red can
    c.rect(30, 25, 32, 27, cr[5])
    c.px(31, 26, cr[3])
    c.rect(34, 26, 36, 28, rd[3])
    c.px(35, 26, cw[4])

    # Snaking grey VGA monitor cable draped over front between bags (x=17..22, y=18..28)
    c.line(19, 18, 18, 24, st[3])
    c.line(18, 24, 20, 28, st[4])
    c.rect(20, 27, 21, 28, bl[3])  # blue VGA D-sub plug lying on ground!

    # Damp corner moss tuft at far left base
    c.px(4, 25, ms[2])
    c.px(5, 26, ms[3])

    c.save("jp-j18-ruin-trash-pile")


# ---------------------------------------------------------------------------
# 7. jp-j18-ruin-water-tnk (3x3 = 48x48, Class A)
# Mossy peeling grey FRP rooftop water storage tank perched on rusted steel
# stilts.
# ---------------------------------------------------------------------------
def gen_ruin_water_tnk() -> None:
    c = PixelCanvas(48, 48)
    cw = P["coolwhite"]
    ib = P["ibushi"]
    cr = P["cream"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    cn = P["concrete"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow under rooftop concrete curb pads & stilts
    c.rect(6, 43, 42, 46, ap[0])

    # 1. Rusted Steel Stilt Frame & Concrete Rooftop Foundation Pads (y=31..45)
    # Rear stilts (stepped 4px higher & darker for 3/4 depth: y=32..41)
    for rx in (11, 24, 36):
        c.vline(rx, 32, 41, st[0])
        c.vline(rx + 1, 32, 41, ch[1])
        c.rect(rx - 1, 40, rx + 2, 42, cn[2])

    # Rear-to-front diagonal steel X-bracing under tank
    c.line(9, 34, 21, 43, st[1])
    c.line(21, 34, 9, 43, ch[2])
    c.line(23, 34, 35, 43, ch[2])
    c.line(35, 34, 23, 43, st[1])

    # Front stilts resting on concrete rooftop blocks (x=8, 21, 34; y=33..45)
    for fx in (8, 21, 34):
        c.vline(fx, 33, 43, st[0])
        c.vline(fx + 1, 33, 43, ch[3])
        c.px(fx + 1, 37, ch[4])
        # Concrete mounting block at foot (y=43..45)
        c.box(fx - 2, 42, fx + 3, 45, cn[0])
        c.hline(fx - 1, fx + 2, 43, cn[4])
        c.hline(fx - 1, fx + 2, 44, cn[2])

    # Heavy Rusted Red-Oxide I-Beam Skid Base Frame supporting FRP tank (x=6..39, y=31..34)
    c.box(6, 31, 39, 34, kr[0])
    c.hline(7, 38, 32, ch[4])
    c.hline(7, 38, 33, br[2])
    for bx in range(9, 38, 4):
        c.px(bx, 32, st[4])

    # 2. Modular Bolted Grey FRP Water Storage Tank Cube (x=7..38, y=5..31)
    # Deep 8px 3/4 Horizontal FRP Roof Deck (y=5..12)
    c.box(7, 5, 38, 31, ib[0])
    c.rect(8, 6, 37, 12, cw[3])
    c.hline(8, 37, 6, cw[4])
    # Sun-yellowed & peeling fiberglass patches on roof
    c.rect(25, 7, 35, 11, cr[3])
    c.rect(9, 9, 15, 12, ib[4])
    # Bolted FRP panel flange grid across 3/4 roof (3 cols: x=17, 28; mid seam y=9)
    c.vline(17, 6, 12, ib[3])
    c.vline(28, 6, 12, ib[3])
    c.hline(8, 37, 9, cw[2])

    # Raised Circular Rooftop Manhole Inspection Hatch (cx=22, cy=8, rx=4, ry=2)
    c.ellipse_fill(22, 8, 4, 2, ib[1])
    c.ellipse_fill(22, 7, 4, 2, cw[4])
    c.hline(20, 24, 7, cw[5])
    c.px(26, 8, ch[3])  # rusted hinge/padlock tab

    # Curved Gooseneck Air-Vent Breather Pipe on top-right roof (x=31..35, y=1..7)
    c.vline(32, 2, 7, st[0])
    c.vline(33, 2, 7, st[4])
    c.hline(32, 35, 1, st[0])
    c.hline(32, 35, 2, st[4])
    c.px(35, 3, kr[0])  # downward vent mouth

    # Crisp 1px bolted top flange rim (y=13) + 1px dark under-flange shadow (y=14)
    c.hline(7, 38, 13, cw[4])
    c.hline(26, 36, 13, cr[4])
    c.hline(7, 38, 14, ib[1])

    # 3. Vertical Bolted 3x2 Modular FRP Tank Front Wall (x=8..37, y=15..30)
    # 3 panel columns: [8..16], [18..27], [29..37]; 2 panel rows: [15..22], [24..30]
    c.rect(8, 15, 37, 30, ib[5])
    # Bolted vertical & horizontal flange ribs with rust stains
    for vx in (17, 28):
        c.vline(vx, 15, 30, ib[2])
        for by in range(16, 30, 3):
            c.px(vx, by, ch[3])
    c.hline(8, 37, 23, ib[2])
    c.hline(8, 37, 22, cw[4])

    # Moulded recessed square/X stiffener pillow on each FRP panel + peeling grey paint & green moss!
    panel_boxes = [
        (9, 16, 15, 21), (19, 16, 26, 21), (30, 16, 36, 21),
        (9, 25, 15, 29), (19, 25, 26, 29), (30, 25, 36, 29),
    ]
    for px1, py1, px2, py2 in panel_boxes:
        c.box(px1, py1, px2, py2, ib[3])
        c.hline(px1 + 1, px2 - 1, py2, cw[4])
        c.rect(px1 + 1, py1 + 1, px2 - 1, py2 - 1, ib[4])

    # Peeling gelcoat flakes & lush damp green algae/moss growing along wet panel seams
    c.rect(20, 17, 24, 19, cr[3])  # yellowed exposed fiberglass core
    c.px(22, 18, ch[3])
    moss_pts = [
        (8, 15), (9, 15), (17, 21), (17, 22), (18, 22), (16, 23), (17, 23), (18, 23), (19, 23),
        (17, 24), (17, 28), (17, 29), (16, 30), (17, 30),
        (28, 22), (29, 23), (28, 23), (27, 23), (28, 24), (28, 25),
        (33, 28), (34, 29), (35, 29), (36, 30), (35, 30), (34, 30),
        (9, 29), (10, 30), (11, 30),
    ]
    for mx, my in moss_pts:
        c.px(mx, my, ms[2] if (mx + my) % 2 == 0 else ms[3])
    c.px(18, 22, fl[3])
    c.px(35, 29, md[2])

    # 4. Rusted Vertical Steel Maintenance Ladder on Left Front (x=10..14, y=4..43)
    c.vline(10, 5, 43, st[0])
    c.vline(14, 5, 43, ch[3])
    # Curved ladder grab-rails arching onto roof at top (y=3..6)
    c.hline(10, 12, 3, st[0])
    c.hline(14, 16, 3, ch[3])
    c.px(12, 4, st[2])
    c.px(16, 4, ch[2])
    for ry in range(8, 42, 4):
        c.hline(11, 13, ry, ch[4] if ry % 8 == 0 else st[3])

    # 5. External Insulated Water Supply & Overflow Pipes on Right Side (x=38..43, y=17..44)
    c.box(38, 18, 42, 20, st[0])
    c.hline(38, 41, 19, cr[4])
    c.box(40, 18, 43, 44, st[0])
    c.vline(41, 19, 43, cr[4])  # weathered cream insulation
    c.vline(42, 19, 43, cr[2])
    # Peeled insulation section exposing rusted iron pipe at y=28..34
    c.rect(41, 28, 42, 34, ch[3])
    c.px(39, 27, cr[4])  # flapping torn wrap edge
    c.px(41, 43, ms[2])

    c.save("jp-j18-ruin-water-tnk")


# ---------------------------------------------------------------------------
# 8. jp-j18-ruin-stair-brk (3x3 = 48x48, Class A)
# Crumbling concrete exterior stairwell with rusted iron handrail and fallen
# chunks of grey plaster.
# ---------------------------------------------------------------------------
def gen_ruin_stair_brk() -> None:
    c = PixelCanvas(48, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    cw = P["coolwhite"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 42, 44, 45, ap[0])
    c.hline(8, 41, 46, ap[0])

    # 1. Upper 3/4 Concrete Landing Platform Slab (x=6..41, y=4..12 — 8px deep top plane!)
    c.box(6, 4, 41, 14, cn[0])
    c.rect(7, 5, 40, 11, cn[4])
    c.hline(7, 40, 5, cn[5])
    # Spalled grey plaster & crack on upper landing
    c.rect(26, 6, 33, 9, pv[2])
    c.line(23, 6, 27, 10, cn[1])
    c.rect(8, 5, 13, 7, ms[2])
    # Crisp 1px landing front nosing (y=12) + 2px riser shadow (y=13..14)
    c.hline(7, 40, 12, cw[3])
    c.hline(7, 40, 13, cn[1])
    c.hline(7, 40, 14, pv[0])

    # 2. Five Descending 3/4 Concrete Steps (x=9..38, y=15..39; 5px per step: 3px tread + 2px riser)
    for s_idx in range(5):
        sy = 15 + s_idx * 5
        # Tread (3px horizontal plane)
        c.rect(9, sy, 38, sy + 1, cn[4])
        c.hline(9, 38, sy + 2, cw[3])  # crisp front nosing highlight
        # Riser (2px shadowed vertical step face)
        c.hline(9, 38, sy + 3, cn[2])
        c.hline(9, 38, sy + 4, cn[0])
        # Subtle weathering cracks & damp plaster stains on intact left half
        if s_idx in (1, 3):
            c.rect(11 + s_idx * 2, sy, 15 + s_idx * 2, sy + 1, cn[3])

    # 3. Severely Crumbled / Collapsed Right-Center Stair Cavity (Steps 3..4: x=22..37, y=24..37)
    # Dark jagged void beneath collapsed concrete treads
    void_rows = [
        (24, 25, 34),
        (25, 23, 36),
        (26, 22, 37),
        (27, 22, 37),
        (28, 21, 37),
        (29, 22, 36),
        (30, 23, 36),
        (31, 23, 35),
        (32, 24, 35),
        (33, 25, 34),
        (34, 26, 33),
    ]
    for vy, vx1, vx2 in void_rows:
        c.hline(vx1, vx2, vy, kr[0])
        # Jagged broken concrete thickness lip around upper/left cavity rim
        c.px(vx1 - 1, vy, cn[2])
        c.px(vx2 + 1, vy, pv[1])
        if vy in (24, 25):
            c.hline(vx1, vx2, vy, pv[0])

    # Exposed bent rusted steel rebar grid poking across the crumbled stair hole!
    for rx in (25, 29, 33):
        c.vline(rx, 25, 33, ch[3])
    c.hline(23, 35, 28, ch[4])
    c.line(24, 31, 32, 33, br[3])  # bent snapped rebar rod

    # 4. Flanking Stepped Concrete Stair Stringers / Cheek Walls (Left x=5..9, Right x=38..42)
    for step_i in range(6):
        wy_top = 4 + step_i * 5
        wy_bot = min(42, wy_top + 13)
        # Left cheek wall block
        c.box(5, wy_top, 9, wy_bot, cn[0])
        c.rect(6, wy_top + 1, 8, wy_bot - 1, cn[3])
        c.hline(6, 8, wy_top + 1, cw[3])  # grey plaster top bevel
        # Right cheek wall block (severely chipped around step 3..4!)
        if step_i in (3, 4):
            c.box(38, wy_top + 2, 42, wy_bot, cn[0])
            c.rect(39, wy_top + 3, 41, wy_bot - 1, pv[2])  # raw dark concrete where plaster fell off
        else:
            c.box(38, wy_top, 42, wy_bot, cn[0])
            c.rect(39, wy_top + 1, 41, wy_bot - 1, cn[3])
            c.hline(39, 41, wy_top + 1, cw[3])

    # Spalled grey plaster patch on left outer stringer exposing dark brick/mortar underneath
    c.rect(6, 27, 8, 33, pv[1])
    c.px(7, 29, br[2])
    c.px(7, 31, br[3])

    # 5. Rusted Tubular Iron Handrails
    # Left handrail: intact rusted iron rail descending smoothly from (7, 1) down to (7, 38)
    for bx, by_base in [(7, 6), (7, 16), (7, 26), (7, 37)]:
        c.vline(bx, by_base - 5, by_base, st[0])
        c.vline(bx + 1, by_base - 5, by_base, ch[3])
    c.line(7, 1, 7, 32, ch[4])
    c.vline(6, 1, 33, st[0])
    # Top horizontal landing return rail (x=7..14, y=1..2)
    c.hline(7, 14, 1, st[0])
    c.hline(7, 14, 2, ch[4])
    c.vline(14, 2, 5, ch[3])

    # Right handrail: upper post intact, mid-rail SNAPPED & bent dangling down over broken steps!
    c.hline(33, 40, 1, st[0])
    c.hline(33, 40, 2, ch[3])
    c.vline(33, 2, 5, st[2])
    c.vline(40, 1, 16, st[0])
    c.vline(41, 1, 16, ch[3])
    # Bent broken iron pipe jutting inward-down from (40, 14) to (36, 27)
    c.line(40, 14, 36, 26, st[0])
    c.line(41, 14, 37, 26, ch[4])
    # Lower snapped stump post at bottom-right (x=40, y=34..39)
    c.vline(40, 34, 39, st[0])
    c.vline(41, 35, 39, ch[3])

    # 6. Fallen Chunks of Grey Plaster, Broken Concrete Slabs & Weeds at Bottom Landing (y=39..46)
    plaster_chunks = [
        (11, 41, 5, 3, cw[3]),
        (22, 39, 6, 4, cn[4]),
        (29, 42, 7, 3, cw[3]),
        (37, 41, 5, 3, cn[3]),
        (17, 43, 4, 2, cw[4]),
    ]
    for cx1, cy1, cw_w, ch_h, top_col in plaster_chunks:
        c.rect(cx1, cy1, cx1 + cw_w - 1, cy1 + ch_h - 1, cn[0])
        c.rect(cx1, cy1, cx1 + cw_w - 1, cy1 + ch_h - 2, top_col)
        c.hline(cx1 + 1, cx1 + cw_w - 2, cy1, cw[4])

    # Small ruin weeds sprouting at base & crack
    for wx, wy in [(9, 41), (20, 38), (36, 44)]:
        c.px(wx, wy, ms[2])
        c.px(wx + 1, wy - 1, fl[3])
        c.px(wx, wy - 1, ms[4])

    c.save("jp-j18-ruin-stair-brk")


# ---------------------------------------------------------------------------
# 9. jp-j18-ruin-puddle-oil (3x2 = 48x32, Class C)
# Walkable ground decal of an iridescent dark rainwater and oil puddle pooled
# across cracked abandoned concrete.
# ---------------------------------------------------------------------------
def gen_ruin_puddle_oil() -> None:
    c = PixelCanvas(48, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    kr = P["kuro"]
    ink = P["ink"]
    gl = P["glass"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    bl = P["blue"]
    md = P["midori"]
    ms = P["moss"]

    # 1. Damp Cracked Abandoned Concrete Apron Margin (organic silhouette, zero rectangular frame!)
    damp_lobes = [
        (17, 16, 12, 8),
        (30, 16, 13, 9),
        (23, 13, 10, 7),
    ]
    for cx, cy, rx, ry in damp_lobes:
        c.ellipse_fill(cx, cy, rx, ry, pv[3])
        c.ellipse_fill(cx, cy, rx - 2, max(1, ry - 1), pv[2])

    # Radiating concrete cracks extending organically outward onto transparent tile floor
    cracks = [
        (3, 11, 13, 14),
        (13, 14, 9, 6),
        (22, 8, 25, 3),
        (34, 10, 43, 6),
        (38, 17, 45, 20),
        (32, 22, 37, 28),
        (16, 22, 10, 27),
    ]
    for x1, y1, x2, y2 in cracks:
        c.line(x1, y1, x2, y2, pv[1])
        c.px((x1 + x2) // 2, (y1 + y2) // 2 + 1, cn[4])

    # 2. Pooled Dark Rainwater & Oil Puddle Basin (irregular 2-lobe depression: x=7..41, y=8..24)
    def in_puddle(x: int, y: int) -> bool:
        d1 = ((x - 17.5) / 10.2) ** 2 + ((y - 16.5) / 6.2) ** 2
        d2 = ((x - 29.5) / 11.2) ** 2 + ((y - 16.0) / 6.8) ** 2
        d3 = ((x - 23.0) / 7.5) ** 2 + ((y - 13.0) / 5.2) ** 2
        # Add small organic notch indentations so it reads as broken spalled concrete, not smooth ovals
        if (21 <= x <= 23 and y >= 21) or (11 <= x <= 13 and y <= 11):
            return False
        return min(d1, d2, d3) <= 1.0

    # Fill mirror-dark oily rainwater pool
    for y in range(6, 26):
        for x in range(6, 43):
            if in_puddle(x, y):
                c.px(x, y, kr[0])

    # 1px 3/4 North Concrete Spalled Rim along top edge of depression + wet dark meniscus shore
    for y in range(6, 26):
        for x in range(6, 43):
            if in_puddle(x, y):
                if not in_puddle(x, y - 1):
                    # North 1~2px submerged concrete spall thickness!
                    c.px(x, y, pv[0])
                    if in_puddle(x, y + 1):
                        c.px(x, y + 1, ink[0])
                elif not in_puddle(x, y + 1) or not in_puddle(x - 1, y) or not in_puddle(x + 1, y):
                    c.px(x, y, gl[0])

    # 3. Swirling Iridescent Thin-Film Oil Slick Interference Bands (sheared organic oil-sheen drift)
    for y in range(9, 23):
        for x in range(9, 40):
            if not (in_puddle(x, y) and in_puddle(x, y - 1) and in_puddle(x, y + 1)):
                continue
            # Sheared flowing oil-ribbon coordinates across right-center pool
            u = (x - 27.5) + (y - 16.0) * 0.85
            v = (y - 15.8) * 1.35 - (x - 27.5) * 0.25
            r = ((u / 1.65) ** 2 + v * v) ** 0.5
            if 1.1 <= r <= 2.1 and x >= 24:
                c.px(x, y, pk[2] if (x + y) % 2 == 0 else pk[3])
            elif 2.1 < r <= 3.1 and (x + y) % 5 != 0:
                c.px(x, y, yl[2] if x % 2 == 0 else tl[3])
            elif 3.1 < r <= 4.4 and (x * 2 + y) % 4 != 0:
                c.px(x, y, tl[2] if (x + y) % 2 == 0 else md[3])
            elif 4.4 < r <= 5.7 and (x + y * 2) % 3 != 0:
                c.px(x, y, bl[2] if x % 2 == 0 else nv[2])

    # Secondary smaller oil-film eddy in left lobe ~(16, 17)
    for ox, oy, oc in [
        (14, 16, tl[2]), (15, 15, tl[3]), (16, 15, yl[2]), (17, 16, pk[2]),
        (16, 17, pk[3]), (15, 17, bl[2]), (14, 17, nv[2]), (18, 17, tl[2]),
        (19, 18, nv[2]), (20, 17, gl[1]),
    ]:
        if in_puddle(ox, oy):
            c.px(ox, oy, oc)

    # Crisp diagonal sky reflection specular glints across flat water surface
    c.hline(12, 14, 14, gl[4])
    c.px(13, 14, gl[6])
    c.hline(31, 34, 13, gl[4])
    c.px(32, 13, gl[6])
    c.hline(25, 27, 19, gl[3])

    # Small concrete grit pebbles & tiny damp moss specks along puddle edge
    for gx, gy, gc in [
        (8, 17, cn[4]), (22, 22, cn[3]), (39, 13, cn[4]),
        (14, 9, ms[2]), (15, 9, ms[3]), (35, 22, ms[2]),
    ]:
        c.px(gx, gy, gc)

    c.save("jp-j18-ruin-puddle-oil")


# ---------------------------------------------------------------------------
# 10. jp-j18-ruin-vine-wall (4x2 = 64x32, Class A)
# Thick creeping dark-green ivy vine drapery climbing across a weathered
# cracked grey concrete ruin wall.
# ---------------------------------------------------------------------------
def gen_ruin_vine_wall() -> None:
    c = PixelCanvas(64, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ch = P["cha"]
    wd = P["wood"]
    cd = P["cedar"]
    fl = P["foliage"]
    gr = P["green"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(2, 28, 61, 30, ap[0])

    # 1. Weathered Cracked Grey Concrete Ruin Wall (x=2..61, y=2..28)
    # 6px deep 3/4 Top Concrete Coping Slab (y=2..7) + 1px front bevel (y=8) + 1px eave shadow (y=9)
    c.box(2, 2, 61, 9, cn[0])
    c.rect(3, 3, 60, 7, cn[4])
    c.hline(3, 60, 3, cn[5])
    # Expansion joints on coping top
    c.vline(21, 3, 7, cn[2])
    c.vline(42, 3, 7, cn[2])
    c.hline(3, 60, 8, cn[5])
    c.hline(3, 60, 9, pv[0])

    # Crumbling chipped notch missing from right-center coping (x=45..50, y=2..8)
    c.rect(45, 2, 50, 3, TRANSPARENT)
    c.hline(45, 50, 4, cn[0])
    c.rect(45, 5, 50, 8, pv[2])
    c.px(47, 6, ch[3])  # exposed rusted rebar tip in broken notch!
    c.px(48, 6, ch[4])

    # Vertical Concrete Ruin Wall Face (x=3..60, y=10..28)
    c.box(3, 10, 60, 28, cn[0])
    c.rect(4, 10, 59, 27, cn[3])
    # Subtle horizontal formwork joints & tie holes
    c.hline(4, 59, 18, cn[2])
    c.hline(4, 59, 19, cn[4])
    for tx in (8, 17, 26, 35, 44, 55):
        c.px(tx, 14, pv[1])
        c.px(tx, 23, pv[1])
        # Rust/damp drip below tie holes
        if tx in (26, 55):
            c.vline(tx, 15, 18, pv[2])

    # Deep Structural Cracks & Spalled Concrete Patch on Exposed Right-Center Face (x=24..58)
    c.line(47, 9, 43, 16, cn[0])
    c.line(43, 16, 46, 24, cn[0])
    c.px(44, 16, cn[5])
    c.px(45, 20, cn[5])
    # Spalled plaster crater at x=49..56, y=19..25 exposing dark aggregate & rusted rebar
    c.rect(49, 20, 55, 24, pv[1])
    c.hline(50, 54, 22, ch[3])
    c.hline(50, 54, 25, cn[4])
    # Lower concrete plinth sill (y=26..28)
    c.hline(4, 59, 26, cn[4])
    c.hline(4, 59, 27, cn[2])

    # 2. Woody Climbing Ivy Vine Stems & Root Tendrils (drawn before dense leaf canopy)
    vine_stems = [
        (11, 28, 14, 16),
        (14, 16, 19, 7),
        (14, 18, 26, 13),
        (26, 13, 33, 16),
        (34, 28, 37, 17),
        (37, 17, 39, 7),
        (39, 19, 45, 22),
    ]
    for x1, y1, x2, y2 in vine_stems:
        c.line(x1, y1, x2, y2, wd[2])
        c.px((x1 + x2) // 2, (y1 + y2) // 2, cd[3])

    # 3. Thick Creeping Dark-Green Ivy Vine Drapery wrapping 3/4 Top Coping & Front Wall!
    # Left dense cascading drapery (x=5..25, y=3..28) + Center-right climbing plume (x=31..43, y=4..28)
    # Leaves ~40% of cracked grey concrete wall & chipped coping clearly visible!
    ivy_clusters = [
        # Spilling across the 6px 3/4 horizontal top coping slab (proving 3D wrap-over!)
        (8, 4, 2), (13, 5, 2), (18, 4, 2), (22, 6, 1),
        (35, 5, 2), (39, 4, 2), (42, 6, 1),
        # Cascading over coping front edge (y=7..12)
        (6, 8, 2), (11, 9, 2), (16, 8, 2), (20, 10, 2), (24, 9, 1),
        (34, 9, 2), (38, 8, 2), (41, 10, 1),
        # Dense layered mid-wall ivy curtain (y=12..21)
        (7, 13, 2), (12, 13, 2), (17, 13, 2), (22, 14, 2), (27, 12, 1),
        (9, 17, 2), (14, 18, 2), (19, 17, 2), (24, 18, 1),
        (35, 14, 2), (39, 13, 2), (33, 18, 1), (37, 18, 2), (41, 17, 1),
        # Thick root-base foliage & lower wall clusters (y=21..27)
        (6, 22, 2), (11, 23, 2), (16, 22, 2), (8, 26, 2), (13, 26, 2), (18, 26, 1),
        (33, 24, 2), (37, 23, 2), (35, 27, 2), (40, 26, 1), (57, 26, 1),
    ]
    for ix, iy, sz in ivy_clusters:
        draw_ivy_cluster(c, ix, iy, sz)

    # Fine trailing ivy tendrils reaching across bare cracked concrete patches
    tendrils = [
        [(25, 14), (27, 15), (29, 14), (30, 15)],
        [(20, 19), (22, 21), (23, 23), (22, 25)],
        [(41, 18), (43, 19), (44, 21)],
        [(25, 9), (26, 11), (28, 11)],
    ]
    for pts in tendrils:
        for idx_p, (tx, ty) in enumerate(pts):
            c.px(tx, ty, fl[1] if idx_p % 2 == 0 else gr[2])
            if idx_p == len(pts) - 1:
                c.px(tx, ty - 1, ms[3])

    c.save("jp-j18-ruin-vine-wall")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-ruin-gate-arch", 4, 3, "A"),
    ("jp-j18-ruin-barricade", 4, 2, "B"),
    ("jp-j18-ruin-drain-pipe", 4, 3, "A"),
    ("jp-j18-ruin-scaffold", 3, 4, "A"),
    ("jp-j18-ruin-danchi-mb", 3, 3, "A"),
    ("jp-j18-ruin-trash-pile", 3, 2, "B"),
    ("jp-j18-ruin-water-tnk", 3, 3, "A"),
    ("jp-j18-ruin-stair-brk", 3, 3, "A"),
    ("jp-j18-ruin-puddle-oil", 3, 2, "C"),
    ("jp-j18-ruin-vine-wall", 4, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 356
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b08 Facility Gate, Culvert, Danchi & Ruin Props (4x QA + 1x | fable-city.json)",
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
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ruin_gate_arch()
    gen_ruin_barricade()
    gen_ruin_drain_pipe()
    gen_ruin_scaffold()
    gen_ruin_danchi_mb()
    gen_ruin_trash_pile()
    gen_ruin_water_tnk()
    gen_ruin_stair_brk()
    gen_ruin_puddle_oil()
    gen_ruin_vine_wall()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
