#!/usr/bin/env python3
"""OGv2 Pirate Isles Ship Deck Batch 1: 5 Hero Galleon Superstructure & Deck Pieces.

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/pirate-isles.json with:
- Strict 3/4 top-down perspective (25-45% top face, NW light source, SE deck AO)
- Material-tinted outlines with ZERO #000000 pure black (pb=0)
- 100% locked palette (pv=0) and strict binary alpha 0 or 255 (av=0)
- 16px tile grid alignment and ZERO ASCII/Latin text or numerals.

Outputs:
  tiledata/pirate-isles/ship-deck-ogv2/pieces/
    1. pi-ship-stern-cabin.png       (112x96 px = 7x6 tiles)
    2. pi-ship-mainmast-sail.png     ( 64x96 px = 4x6 tiles)
    3. pi-ship-bow-prow.png          ( 80x64 px = 5x4 tiles)
    4. pi-ship-cargo-hatch.png       ( 32x32 px = 2x2 tiles)
    5. pi-ship-quarterdeck-steps.png ( 32x32 px = 2x2 tiles)
  tiledata/pirate-isles/ship-deck-ogv2/sheet_b1_4x.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2" / "src"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
OUT_DIR = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "pirate-isles" / "ship-deck-ogv2" / "sheet_b1_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: list[tuple[float, float]], c: RGBA) -> None:
        if len(pts) < 3:
            return
        ymin = max(0, int(math.floor(min(y for _, y in pts))))
        ymax = min(self.h - 1, int(math.ceil(max(y for _, y in pts))))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.px[y][x] = c

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[y][x] = c

    def chamfer_box(self, x0: int, y0: int, x1: int, y1: int, ch: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ==============================================================================
# Shared Nautical Material Helpers (pirate-isles.json locked)
# ==============================================================================
def draw_rope_coil(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """3/4 coiled hemp anchor hawser on wooden ship deck."""
    sw = R["straw"]
    wd = R["wood"]
    dw = R["darkwood"]
    ink = R["ink"]
    cv.ellipse(cx + 1, cy + 1, rx, ry, ink[0])
    cv.ellipse(cx, cy, rx, ry, dw[1])
    for ring, col in ((0.90, sw[2]), (0.74, sw[4]), (0.56, sw[2]), (0.40, sw[5])):
        cv.ellipse(cx, cy - 0.3, rx * ring, ry * ring, col)
    cv.ellipse(cx, cy - 0.3, max(1.1, rx * 0.22), max(1.0, ry * 0.22), wd[1])
    for dx in range(-rx + 2, rx - 1, 2):
        cv.p(cx + dx, cy - 1, sw[5] if dx < 0 else sw[3])
        cv.p(cx + dx, cy + 1, sw[1])


def draw_storm_lantern(cv: Canvas, cx: int, y_top: int, side: int) -> None:
    """Hanging wrought-iron naval storm lantern with warm glowing amber glass."""
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    dw = R["darkwood"]

    # Curved forged-iron bracket arm attaching to inner oak rib
    bx = cx + (-2 if side < 0 else 2)
    cv.hline(min(cx, bx), max(cx, bx), y_top, kr[0])
    cv.hline(min(cx, bx), max(cx, bx), y_top + 1, st[3])
    cv.p(bx, y_top + 2, kr[0])
    cv.p(cx, y_top + 2, st[4])  # Hanging iron ring

    # Conical iron storm hood (y_top+3 .. y_top+5)
    cv.hline(cx - 1, cx + 1, y_top + 3, kr[0])
    cv.hline(cx - 2, cx + 2, y_top + 4, st[2])
    cv.p(cx - 1, y_top + 4, st[4])
    cv.hline(cx - 3, cx + 3, y_top + 5, kr[0])

    # Glowing warm-amber glass cage (y_top+6 .. y_top+10)
    cv.rect(cx - 2, y_top + 6, cx + 2, y_top + 10, dw[0])
    cv.rect(cx - 1, y_top + 6, cx + 1, y_top + 10, og[4])
    cv.vline(cx - 2, y_top + 6, y_top + 10, kr[1])  # Left cage wire
    cv.vline(cx + 2, y_top + 6, y_top + 10, kr[0])  # Right cage wire
    cv.p(cx, y_top + 7, yl[5])
    cv.p(cx, y_top + 8, cr[6])  # Bright candle flame core
    cv.p(cx - 1, y_top + 8, yl[5])
    cv.p(cx + 1, y_top + 9, og[3])

    # Iron base pan & bottom finial drop (y_top+11 .. y_top+13)
    cv.hline(cx - 2, cx + 2, y_top + 11, st[2])
    cv.p(cx - 1, y_top + 11, st[4])
    cv.hline(cx - 1, cx + 1, y_top + 12, kr[0])
    cv.p(cx, y_top + 13, kr[1])


# ==============================================================================
# 1. pi-ship-stern-cabin.png (112x96 px = 7x6 tiles)
#    Grand dark-teak pirate galleon quarterdeck stern cabin exterior (3/4).
#    - y=0..31: raised wooden poop-deck planked roof platform with oak
#      perimeter railing posts, subtle skylight grate & brass rail trim.
#    - y=32..95: dark-teak horizontal ship planking with curved oak ribs,
#      two glowing warm-amber leaded-glass stern cabin windows with brass
#      mullions, twin hanging iron storm lanterns flanking a centered arched
#      carved oak Captain's Cabin door at dx=3 (x=48..63, y=68..94).
# ==============================================================================
def build_stern_cabin() -> Path:
    cv = Canvas(112, 96)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    gl = R["glass"]
    cr = R["cream"]
    mp = R["maple"]

    # --------------------------------------------------------------------------
    # Deck AO Contact Shadow (y=92..95) flush along bottom hull edge
    # --------------------------------------------------------------------------
    cv.chamfer_box(3, 91, 108, 95, 2, ink[0])
    cv.hline(5, 106, 94, dw[0])

    # --------------------------------------------------------------------------
    # Front Bulkhead Wall (y=32..93): Galleon tumblehome silhouette
    # Slight organic galleon curvature at outer hull cheeks (x=3..108)
    # --------------------------------------------------------------------------
    for y in range(32, 94):
        # Slight galleon hull swell around mid-height (y=55..82 widest, tapering 2px up)
        if y < 44:
            inset = 5
        elif y < 58:
            inset = 4
        else:
            inset = 3
        xL = inset
        xR = 111 - inset
        cv.hline(xL, xR, y, dw[0])

        # Dark-teak horizontal ship strake planking (4px strake courses)
        strake = (y - 32) // 4
        ry = (y - 32) % 4
        stagger = (strake * 23) % 28
        for x in range(xL + 1, xR):
            # Subtle NW-to-SE horizontal shading across the 100px cabin bulkhead
            east_shade = 1 if x > 76 else 0
            under_eave = y < 37
            if under_eave:
                c = dw[1] if y < 35 else dw[2]
            elif ry == 0:
                # Deep caulked strake seam
                c = dw[1] if east_shade == 0 else dw[0]
            elif ry == 1:
                # Top edge bevel of dark-teak plank catching overhead sun
                c = wd[3 - east_shade] if (strake % 2 == 0) else cha[3 - east_shade]
            elif ry == 2:
                hval = (x * 7 + strake * 13) % 11
                if hval == 0:
                    c = cha[2]
                elif hval in (1, 2) and east_shade == 0:
                    c = wd[3]
                else:
                    c = wd[2 - min(1, east_shade)]
            else:
                c = dw[3 - east_shade]

            # Plank butt joints + dual treenail pegs every 28px
            bx = (x + stagger) % 28
            if not under_eave and ry > 0:
                if bx == 0:
                    c = dw[1]
                elif bx in (2, 26) and ry in (1, 3):
                    c = dw[2]
            cv.p(x, y, c)

    # Heavy deck-level waterway base timber / coaming sill (y=89..93)
    cv.rect(3, 89, 108, 93, dw[0])
    cv.hline(4, 107, 90, cha[3])
    cv.hline(4, 107, 91, wd[2])
    cv.hline(4, 107, 92, dw[2])
    for bx in range(10, 104, 12):
        if not (46 <= bx <= 65):
            cv.p(bx, 91, st[3])

    # Carved Mahogany & Brass Dado / Waist Molding Band across cabin facade (y=72..74)
    for seg_x0, seg_x1 in ((6, 44), (67, 105)):
        cv.hline(seg_x0, seg_x1, 72, dw[0])
        cv.hline(seg_x0, seg_x1, 73, cha[4] if seg_x0 < 50 else cha[3])
        cv.hline(seg_x0, seg_x1, 74, mp[2])

    # --------------------------------------------------------------------------
    # Top Plane (y=0..31): Unmistakable 3/4 Raised Poop-Deck Roof Platform
    # Trapezoidal 3/4 perspective: slightly narrower at rear north edge (y=6)
    # widening forward to front quarterdeck cornice overhang (y=29..33)
    # --------------------------------------------------------------------------
    for y in range(6, 30):
        t = (y - 6) / 23.0
        inset = int(round(7 - 4 * t))  # x=7..104 at y=6 -> x=3..108 at y=29
        xL = inset
        xR = 111 - inset
        cv.hline(xL, xR, y, dw[0])

        # Fore-and-aft caulked weathered oak poop-deck planks in 3/4 perspective
        plank_row = (y - 6) // 3
        ry = (y - 6) % 3
        for x in range(xL + 1, xR):
            # Cast shadow from north & west railings
            in_rail_shadow = (y < 10) or (x < xL + 4)
            seam_x = (x + (plank_row % 2) * 7) % 14 == 0
            if ry == 0:
                c = dw[2] if in_rail_shadow else fw[1]
            elif seam_x:
                c = fw[1]
            else:
                # Warm sunlit oak deck planks (NW brightest, SE warm midtone)
                nw_bonus = 1 if (x < 56 and y < 20) else 0
                if in_rail_shadow:
                    c = fw[2]
                elif ((x // 14 + plank_row) % 3) == 0:
                    c = cd[min(5, 4 + nw_bonus)]
                elif ((x // 14 + plank_row) % 3) == 1:
                    c = fw[min(5, 3 + nw_bonus)]
                else:
                    c = sl[min(5, 3 + nw_bonus)]
                # Deck plank wood-grain fleck
                if ry == 1 and (x * 5 + y * 3) % 13 == 0 and not in_rail_shadow:
                    c = cd[5]
            cv.p(x, y, c)

    # --------------------------------------------------------------------------
    # Subtle 3/4 Skylight Grate on Center of Poop-Deck Roof (x=38..73, y=9..21)
    # --------------------------------------------------------------------------
    # Deck AO shadow around skylight coaming
    cv.rect(38, 11, 74, 22, dw[1])
    # Raised beveled teak & brass skylight frame (top plane y=9..18 + 3/4 front lip y=19..21)
    cv.rect(38, 9, 73, 21, dw[0])
    cv.rect(39, 10, 72, 18, cha[4])
    cv.hline(39, 72, 10, cha[6])
    cv.vline(39, 10, 18, cha[5])
    # 3/4 front vertical oak coaming face of skylight (y=19..20)
    cv.hline(39, 72, 18, cha[5])
    cv.hline(39, 72, 19, wd[3])
    cv.hline(39, 72, 20, dw[2])
    # Brass corner plates on skylight
    for sx, sy in ((39, 10), (71, 10), (39, 18), (71, 18)):
        cv.rect(sx, sy, sx + 1, sy + 1, yl[4])
    # Dual glazed skylight casements with sky reflection + warm cabin glow + brass grate bars
    for pane_x0, pane_x1 in ((41, 54), (57, 70)):
        cv.rect(pane_x0, 11, pane_x1, 17, gl[1])
        for py in range(12, 17):
            for px in range(pane_x0 + 1, pane_x1):
                if (px - pane_x0) + (py - 11) in (3, 4):
                    cv.p(px, py, gl[5])
                elif (px - pane_x0) + (py - 11) == 5:
                    cv.p(px, py, gl[4])
                elif py >= 15 and (pane_x0 + 3 <= px <= pane_x1 - 3):
                    cv.p(px, py, og[2] if py == 15 else og[3])
                else:
                    cv.p(px, py, gl[2])
        # Protective brass skylight grate bars running fore-aft
        for gx in range(pane_x0 + 3, pane_x1 - 1, 3):
            cv.vline(gx, 11, 17, yl[3])
            cv.p(gx, 12, yl[4])
    # Center skylight ridge spine in gleaming brass
    cv.rect(55, 10, 56, 18, yl[4])
    cv.vline(55, 10, 17, yl[5])

    # --------------------------------------------------------------------------
    # Poop-Deck Oak Perimeter Railing Posts & Gleaming Brass Rail Trim (y=0..30)
    # --------------------------------------------------------------------------
    # 1) Rear (North) Taffrail Balustrade (x=7..104, y=1..8)
    # Bottom rail shoe
    cv.hline(8, 103, 7, dw[1])
    cv.hline(8, 103, 6, cha[3])
    # Turned oak railing posts along north edge
    for px in range(8, 104, 7):
        cv.rect(px, 2, px + 2, 7, dw[0])
        cv.vline(px + 1, 2, 6, cha[5] if px < 64 else cha[4])
        cv.p(px + 1, 1, yl[4])  # Brass post cap
    # Continuous oak + gleaming brass top rail (y=2..3)
    cv.hline(7, 104, 1, dw[0])
    cv.hline(8, 103, 2, yl[4])  # Brass rail trim!
    cv.hline(8, 56, 2, yl[5])   # NW sun glint on brass rail
    cv.hline(8, 103, 3, cha[4])
    cv.hline(7, 104, 4, dw[0])
    # Corner taffrail newel posts with turned brass ball finials (x=6..9, x=102..105)
    for nx in (6, 102):
        cv.rect(nx, 0, nx + 3, 8, dw[0])
        cv.rect(nx + 1, 3, nx + 2, 7, cha[5] if nx < 50 else cha[3])
        cv.rect(nx + 1, 1, nx + 2, 2, yl[5] if nx < 50 else yl[4])
        cv.p(nx + 1, 1, cr[6])

    # 2) Left & Right Perspective Side Balustrades (y=6..27)
    for side in (-1, 1):
        for step_i, py in enumerate((9, 15, 21)):
            t = (py - 6) / 23.0
            inset = int(round(7 - 4 * t))
            px = (inset + 1) if side < 0 else (110 - inset - 2)
            cv.rect(px, py - 3, px + 2, py + 2, dw[0])
            cv.vline(px + 1, py - 2, py + 1, cha[5] if side < 0 else cha[3])
            cv.p(px + 1, py - 3, yl[4])
        # Angled brass-trimmed side top rail connecting rear corner to front corner post
        x_top = 8 if side < 0 else 103
        x_bot = 4 if side < 0 else 107
        cv.line(x_top, 3, x_bot, 24, dw[0], 3)
        cv.line(x_top, 3, x_bot, 24, yl[5] if side < 0 else yl[3], 1)
        cv.line(x_top + (1 if side < 0 else -1), 4, x_bot + (1 if side < 0 else -1), 25, cha[4], 1)

    # 3) Front Quarterdeck Overhang Balustrade (y=22..29) + Carved Cornice (y=29..33)
    # Front turned oak balusters across x=4..107 (with decorative central ship-crest medallion)
    for px in range(5, 107, 7):
        if 49 <= px <= 62:
            continue
        cv.rect(px, 23, px + 2, 29, dw[0])
        cv.vline(px + 1, 24, 28, cha[5] if px < 56 else cha[4])
    # Front top oak & gleaming brass rail (y=22..25)
    cv.hline(3, 108, 22, dw[0])
    cv.hline(4, 107, 23, yl[5])  # Gleaming brass front rail trim
    cv.hline(58, 107, 23, yl[4])
    cv.hline(4, 107, 24, cha[5])
    cv.hline(3, 108, 25, dw[0])
    # Corner front brass finials
    for nx in (2, 106):
        cv.rect(nx, 20, nx + 3, 29, dw[0])
        cv.rect(nx + 1, 23, nx + 2, 28, cha[5] if nx < 50 else cha[3])
        cv.rect(nx + 1, 21, nx + 2, 22, yl[5])
        cv.p(nx + 1, 21, cr[6])

    # Central gilded brass shield/scroll escutcheon on front poop-deck rail (x=50..61, y=21..29)
    cv.chamfer_box(50, 21, 61, 29, 2, dw[0])
    cv.chamfer_box(51, 22, 60, 28, 2, yl[3])
    cv.chamfer_box(52, 23, 59, 27, 1, cha[3])
    # Crossed gold anchor/compass star motif (pure pixel geometry, zero letters)
    cv.hline(53, 58, 25, yl[5])
    cv.vline(55, 23, 27, yl[5])
    cv.vline(56, 23, 27, og[4])
    cv.p(55, 25, cr[6])

    # Heavy Molded Quarterdeck Overhang Cornice Beam & Brass Dentil Trim (y=29..33)
    cv.rect(1, 29, 110, 33, dw[0])
    cv.hline(2, 109, 30, cha[5])
    cv.hline(2, 109, 31, cha[3])
    # Brass dentil studs along cornice
    for dx in range(4, 108, 4):
        cv.rect(dx, 31, dx + 1, 32, yl[4] if dx < 60 else yl[3])
    cv.hline(2, 109, 32, wd[1])

    # --------------------------------------------------------------------------
    # 4 Structural Curved Oak Ribs / Knees & Carved Scroll Brackets (y=33..93)
    # Outer hull ribs curve with the galleon's tumblehome; inner ribs frame the door bay
    # --------------------------------------------------------------------------
    rib_specs = [
        # (x_top, x_bot, width, lit_bias)
        (4, 3, 5, 1),     # Far-left hull rib
        (38, 38, 5, 1),   # Inner-left portal rib
        (69, 69, 5, 0),   # Inner-right portal rib
        (103, 104, 5, 0), # Far-right hull rib
    ]
    for rx_top, rx_bot, rw, bias in rib_specs:
        for y in range(33, 93):
            t = (y - 33) / 59.0
            # Gentle S/curve swell at middle
            swell = int(round(math.sin(t * math.pi) * (-1 if rx_top < 50 else 1))) if rx_top in (4, 103) else 0
            rx = int(round(rx_top + (rx_bot - rx_top) * t)) + swell
            cv.p(rx, y, dw[0])
            cv.p(rx + rw - 1, y, dw[0])
            for dx in range(1, rw - 1):
                if y < 36:
                    col = dw[2]
                elif dx == 1:
                    col = cha[5 + bias] if bias else cha[4]
                elif dx == 2:
                    col = cha[4] if bias else cha[3]
                else:
                    col = cha[2]
                cv.p(rx + dx, y, col)
            # Brass drift-bolts every 10px along oak ribs
            if (y - 38) % 11 == 0 and 37 <= y <= 86:
                cv.p(rx + 2, y, yl[4 + bias])
                cv.p(rx + 2, y + 1, dw[1])

        # Carved gilded oak corbel scroll bracket at top of each rib (y=34..40)
        bx = rx_top + 1
        cv.rect(bx, 34, bx + 2, 38, cha[5])
        cv.rect(bx, 35, bx + 1, 37, yl[4 + bias])
        cv.p(bx + 1, 39, yl[3])

        # Flared oak deck knee foot at bottom of each rib (y=86..92)
        fx = rx_bot
        cv.rect(fx - 1, 88, fx + rw, 92, dw[0])
        cv.rect(fx, 89, fx + rw - 1, 91, cha[3 + bias])
        cv.hline(fx, fx + rw - 1, 89, cha[4 + bias])

    # --------------------------------------------------------------------------
    # Two Glowing Warm-Amber Leaded-Glass Stern Cabin Windows with Brass Mullions
    # Cambered galleon stern casements: Left x=13..34 | Right x=77..98 (y=41..68)
    # --------------------------------------------------------------------------
    for wx0, wx1 in ((13, 34), (77, 98)):
        w_mid = (wx0 + wx1) / 2.0
        # Cast drop shadow beneath projecting window sill
        cv.rect(wx0 - 1, 69, wx1 + 1, 71, dw[0])

        # Cambered (arched) galleon oak window frame
        for x in range(wx0, wx1 + 1):
            arch_drop = int(round(2.4 * (((x - w_mid) / 10.5) ** 2)))
            yt_f = 41 + arch_drop
            cv.vline(x, yt_f, 68, dw[0])
            if wx0 + 1 <= x <= wx1 - 1:
                cv.vline(x, yt_f + 1, 67, cha[4] if x < w_mid + 5 else cha[3])
                cv.p(x, yt_f + 1, cha[5])
        cv.vline(wx0 + 1, 44, 67, cha[5])

        # Inner dark sash recess & glowing warm-amber leaded glass interior
        gx0, gx1 = wx0 + 3, wx1 - 3  # 16px wide glass area
        gy1 = 65
        w_cx = (gx0 + gx1) / 2.0
        w_cy = 57.5
        for gx in range(gx0 - 1, gx1 + 2):
            arch_g = int(round(1.8 * (((gx - w_mid) / 8.5) ** 2)))
            gy0 = 44 + arch_g
            cv.vline(gx, gy0, gy1 + 1, dw[0])
            if gx0 <= gx <= gx1:
                for gy in range(gy0 + 1, gy1 + 1):
                    dist = math.hypot((gx - w_cx) * 0.85, (gy - w_cy) * 0.78)
                    if dist < 3.2:
                        col = yl[5]
                    elif dist < 5.8:
                        col = og[5]
                    elif dist < 8.4:
                        col = og[4]
                    elif dist < 10.8:
                        col = og[3]
                    else:
                        col = rt[3]

                    # Subtle diamond leaded cames in warm dark bronze
                    if ((gx - gx0) + (gy - 45)) % 5 == 0 or ((gx - gx0) - (gy - 45)) % 5 == 0:
                        col = og[2] if dist < 7.5 else rt[2]
                    if gx in (gx0 + 1, gx0 + 2) and gy in (gy0 + 2, gy0 + 3):
                        col = cr[6]
                    cv.p(gx, gy, col)

        # Gleaming vertical & horizontal Brass Mullions dividing into 3x2 casements
        m1 = gx0 + 5
        m2 = gx1 - 5
        mh = 55
        for mx in (m1, m2):
            arch_m = int(round(1.8 * (((mx - w_mid) / 8.5) ** 2)))
            m_top = 45 + arch_m
            cv.vline(mx, m_top, gy1, yl[4])
            cv.vline(mx + 1, m_top, gy1, cha[3])
            cv.p(mx, m_top + 1, yl[5])
            cv.p(mx, mh, yl[5])
        cv.hline(gx0, gx1, mh, yl[4])
        cv.hline(gx0, gx1, mh + 1, cha[2])

        # Projecting carved oak window sill + warm amber bounce light + twin brackets
        cv.rect(wx0 - 1, 66, wx1 + 1, 69, dw[0])
        cv.hline(wx0, wx1, 67, yl[4])
        cv.hline(wx0, wx1, 68, cha[4])
        for kbx in (wx0 + 2, wx1 - 3):
            cv.rect(kbx, 69, kbx + 1, 71, cha[3])

    # --------------------------------------------------------------------------
    # Upper Center Bulkhead Ornament (x=49..62, y=42..58):
    # Carved Oak & Gilded Brass Ship's Helm / Compass Rose Relief above Cabin Door
    # --------------------------------------------------------------------------
    cv.ellipse(55.5, 50.0, 6.2, 6.2, dw[0])
    cv.ellipse(55.5, 50.0, 5.2, 5.2, cha[4])
    cv.ellipse(55.5, 50.0, 4.0, 4.0, dw[1])
    # Brass rim & 8 helm spokes
    for deg_dx, deg_dy in ((0, -6), (0, 6), (-6, 0), (6, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)):
        cv.line(55, 50, 55 + deg_dx, 50 + deg_dy, yl[4], 1)
        cv.p(55 + deg_dx, 50 + deg_dy, yl[5] if deg_dy <= 0 else yl[3])
    cv.rect(54, 49, 57, 51, yl[5])
    cv.p(55, 49, cr[6])

    # --------------------------------------------------------------------------
    # Centered Arched Carved Oak Captain's Cabin Door
    # Exact doorway column dx=3: x=48..63, y=68..94 (framed by carved arch x=45..66)
    # --------------------------------------------------------------------------
    # Outer carved oak architrave surround (x=45..66, y=63..94)
    for y in range(63, 95):
        for x in range(45, 67):
            # Rounded arch top from y=63..72
            if y < 72:
                dx_a = (x - 55.5) / 10.8
                dy_a = (y - 72.0) / 9.2
                if dx_a * dx_a + dy_a * dy_a > 1.0:
                    continue
            cv.p(x, y, dw[0])

    for y in range(64, 94):
        for x in range(46, 66):
            if y < 72:
                dx_a = (x - 55.5) / 9.7
                dy_a = (y - 72.0) / 8.2
                if dx_a * dx_a + dy_a * dy_a > 1.0:
                    continue
            cv.p(x, y, cha[5] if x < 56 else cha[3])

    # Gilded brass keystone crest at apex of arch (x=54..57, y=62..66)
    cv.rect(54, 62, 57, 66, dw[0])
    cv.rect(55, 63, 56, 65, yl[5])
    cv.p(55, 63, cr[6])

    # Recessed Captain's Cabin Door Leaf (exact x=48..63, y=68..94)
    for y in range(68, 95):
        for x in range(48, 64):
            if y < 74:
                dx_d = (x - 55.5) / 8.0
                dy_d = (y - 74.0) / 6.2
                if dx_d * dx_d + dy_d * dy_d > 1.0:
                    continue
            # Door jamb outline
            if x in (48, 63) or y == 68 or (
                y < 74 and ((x - 55.5) / 7.0) ** 2 + ((y - 74.0) / 5.2) ** 2 > 1.0
            ):
                cv.p(x, y, dw[0])
            else:
                # Vertical carved warm oak planks (3px pitch)
                plank_i = (x - 49) // 3
                rx_p = (x - 49) % 3
                if rx_p == 0:
                    col = dw[2]
                elif rx_p == 1:
                    col = cha[5] if plank_i < 3 else cha[4]
                else:
                    col = sl[3] if plank_i < 3 else cha[3]
                cv.p(x, y, col)

    # Carved recessed oak door panels (upper arched panel y=73..80, lower panel y=83..90)
    for py0, py1 in ((74, 79), (84, 90)):
        cv.rect(51, py0, 60, py1, dw[1])
        cv.rect(52, py0 + 1, 59, py1 - 1, cha[3])
        cv.hline(52, 59, py0 + 1, cha[2])
        cv.hline(52, 59, py1 - 1, cha[5])

    # Two Forged Iron Strap Hinges extending from left jamb (y=75..76, y=87..88)
    for hy in (75, 87):
        cv.rect(48, hy, 56, hy + 2, kr[0])
        cv.hline(49, 55, hy + 1, st[3])
        cv.p(50, hy + 1, st[5])  # Rivets
        cv.p(53, hy + 1, st[5])
        cv.p(56, hy + 1, st[4])  # Fleur finial tip

    # Gleaming Brass Lockplate & Ring Handle on right side of door (x=59..62, y=80..84)
    cv.rect(59, 80, 62, 84, dw[0])
    cv.rect(60, 81, 61, 83, yl[4])
    cv.p(60, 81, yl[5])
    cv.p(60, 82, cr[6])
    cv.p(61, 83, og[3])

    # Brass-shod Oak Cabin Threshold Sill at y=93..94 (x=47..64)
    cv.rect(47, 92, 64, 94, dw[0])
    cv.hline(48, 63, 93, yl[4])
    cv.hline(48, 56, 93, yl[5])
    cv.hline(48, 63, 94, cha[3])

    # --------------------------------------------------------------------------
    # Twin Hanging Iron Storm Lanterns Flanking the Captain's Cabin Door!
    # Mounted on the inner oak portal ribs at cx=41 and cx=70, y=63..76
    # --------------------------------------------------------------------------
    draw_storm_lantern(cv, 42, 63, side=-1)
    draw_storm_lantern(cv, 69, 63, side=1)

    out = OUT_DIR / "pi-ship-stern-cabin.png"
    cv.save(out)
    return out


# ==============================================================================
# 2. pi-ship-mainmast-sail.png (64x96 px = 4x6 tiles)
#    Towering pirate galleon mainmast with billowing black pirate sail & rigging.
#    - Heavy weathered-oak vertical mast rising from iron-banded wooden mast
#      collar base at bottom center (x=22..41, y=78..95).
#    - Wooden crow's nest lookout basket near top, wide horizontal wooden
#      yardarm at y=16..24.
#    - Billowing dark charcoal-black weathered canvas sail (kuro/asphalt/ibushi,
#      NEVER #000000) with crisp pale-cream stitched skull-and-cutlass emblem.
#    - Taut hemp rope shrouds/ratlines angling down both sides.
# ==============================================================================
def build_mainmast_sail() -> Path:
    cv = Canvas(64, 96)
    ink = R["ink"]
    kr = R["kuro"]
    ap = R["asphalt"]
    ib = R["ibushi"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    sw = R["straw"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]

    # --------------------------------------------------------------------------
    # 1) Background Taut Hemp Shrouds & Ratlines (behind lower sail & mast base)
    #    Angling from crow's nest trestletrees (x=26..37, y=15) out to hull sides
    # --------------------------------------------------------------------------
    def draw_shroud_ladder(
        top_x0: int, top_x1: int, top_y: int, bot_x0: int, bot_x1: int, bot_y: int
    ) -> None:
        # 3 converging hemp shroud stays
        for frac, col in ((0.0, sw[3]), (0.5, sw[2]), (1.0, sw[4])):
            tx = int(round(top_x0 + (top_x1 - top_x0) * frac))
            bx = int(round(bot_x0 + (bot_x1 - bot_x0) * frac))
            cv.line(tx, top_y, bx, bot_y, col, 1)
        # Horizontal hemp ratline rungs every 4px
        steps = max(1, (bot_y - top_y) // 4)
        for s in range(1, steps + 1):
            ry = top_y + s * 4
            if ry > bot_y:
                break
            t = (ry - top_y) / max(1.0, float(bot_y - top_y))
            lx0 = int(round(top_x0 + (bot_x0 - top_x0) * t))
            lx1 = int(round(top_x1 + (bot_x1 - top_x1) * t))
            cv.hline(min(lx0, lx1), max(lx0, lx1), ry, sw[4] if s % 2 == 0 else sw[3])

    draw_shroud_ladder(24, 27, 16, 4, 13, 88)
    draw_shroud_ladder(36, 39, 16, 50, 59, 88)

    # Deadeye blocks / timber channel pins at bottom of shrouds (y=86..89)
    for dx_list in ((4, 8, 12), (51, 55, 59)):
        for dx in dx_list:
            cv.rect(dx - 1, 87, dx + 1, 89, dw[0])
            cv.p(dx, 88, st[3])

    # --------------------------------------------------------------------------
    # 2) Iron-Banded Wooden Mast Collar Base at Bottom Center (x=22..41, y=78..95)
    #    + Heavy Weathered-Oak Vertical Mast Column (x=27..36, y=1..86)
    # --------------------------------------------------------------------------
    # Deck AO contact shadow under mast step & fife-rail collar
    cv.chamfer_box(20, 89, 44, 95, 3, ink[0])
    cv.chamfer_box(21, 90, 43, 94, 2, dw[0])

    # Octagonal 3/4 Wooden Mast Partners / Fife-Rail Collar Base (x=22..41, y=78..94)
    # 3/4 Top beveled oak collar ring (y=78..84)
    cv.chamfer_box(22, 79, 41, 93, 3, dw[0])
    cv.chamfer_box(23, 80, 40, 85, 2, cd[4])
    cv.hline(25, 36, 80, cd[5])  # NW top bevel sun highlight
    # Front vertical staved oak collar facets (y=85..92)
    for y in range(85, 93):
        for x in range(23, 41):
            if (x == 23 and y in (85, 92)) or (x == 40 and y in (85, 92)):
                continue
            if x < 28:
                col = fw[4]
            elif x < 34:
                col = fw[3]
            elif x < 38:
                col = wd[3]
            else:
                col = wd[2]
            if x in (27, 36):
                col = dw[2]  # Octagonal stave seam
            cv.p(x, y, col)

    # Heavy Forged-Iron Mast Collar Bands with Rivets (y=83..84 and y=89..91)
    for by0, by1 in ((83, 84), (89, 91)):
        cv.rect(22, by0, 41, by1, kr[0])
        for y in range(by0, by1 + 1):
            if y == by0 and by1 > by0:
                continue
            for x in range(23, 41):
                if x < 29:
                    cv.p(x, y, st[4])
                elif x < 35:
                    cv.p(x, y, st[3])
                else:
                    cv.p(x, y, st[1])
        for rx in (25, 31, 37):
            cv.p(rx, by0 + (1 if by1 > by0 else 0), st[5])

    # Vertical Weathered-Oak Mainmast Column rising from collar up to topmast (x=27..36, y=2..83)
    for y in range(2, 84):
        # Taper slightly above crow's nest (y < 14)
        x0 = 29 if y < 8 else (28 if y < 16 else 27)
        x1 = 34 if y < 8 else (35 if y < 16 else 36)
        w = max(1, x1 - x0)
        cv.p(x0, y, dw[0])
        cv.p(x1, y, dw[0])
        is_iron_band = y in (16, 17, 72, 73, 78, 79)
        for x in range(x0 + 1, x1):
            rel = (x - x0) / float(w)
            if is_iron_band:
                c = st[4] if rel < 0.38 else (st[3] if rel < 0.72 else st[1])
            else:
                if rel < 0.28:
                    c = cd[5]
                elif rel < 0.55:
                    c = fw[4]
                elif rel < 0.78:
                    c = sl[3]
                else:
                    c = wd[2]
                # Subtle vertical weathered wood grain
                if not is_iron_band and (y + x * 3) % 9 == 0 and 0.25 <= rel <= 0.75:
                    c = fw[3]
            cv.p(x, y, c)

    # Belaying-pin halyard coil wrapped on front-left of mast collar (x=24..29, y=85..88)
    cv.rect(24, 85, 28, 88, sw[2])
    cv.hline(25, 27, 86, sw[5])
    cv.hline(25, 27, 87, sw[3])

    # Brass topmast truck cap & fluttering crimson-and-black pirate pennant (y=0..4)
    cv.rect(30, 0, 33, 2, dw[0])
    cv.rect(31, 1, 32, 1, yl[5])
    # Pennant streaming right in the trade wind (x=34..47, y=1..4)
    cv.poly([(34, 1), (46, 2), (43, 4), (34, 4)], dw[0])
    cv.hline(34, 44, 2, rd[3])
    cv.hline(34, 39, 2, rd[4])
    cv.hline(34, 41, 3, kr[2])
    cv.p(46, 2, rd[2])

    # --------------------------------------------------------------------------
    # 3) Wooden Crow's Nest Lookout Basket near Top (x=21..42, y=5..16)
    # --------------------------------------------------------------------------
    # Crosstree support brackets underneath basket (x=20..43, y=15..17)
    cv.rect(20, 15, 43, 16, dw[0])
    cv.hline(21, 42, 15, fw[4])
    cv.line(23, 15, 27, 18, cha[3], 1)
    cv.line(40, 15, 36, 18, cha[2], 1)

    # Tapered 3/4 oak barrel-stave lookout basket (x=22..41, y=6..15)
    for y in range(7, 15):
        inset = 0 if y < 11 else 1
        xa, xb = 22 + inset, 41 - inset
        cv.p(xa, y, dw[0])
        cv.p(xb, y, dw[0])
        is_hoop = y in (9, 13)
        for x in range(xa + 1, xb):
            rel = (x - xa) / float(xb - xa)
            if is_hoop:
                cv.p(x, y, st[4] if rel < 0.35 else (st[3] if rel < 0.7 else st[1]))
            elif (x - xa) % 3 == 0:
                cv.p(x, y, dw[2])
            elif rel < 0.35:
                cv.p(x, y, cd[5])
            elif rel < 0.68:
                cv.p(x, y, fw[3])
            else:
                cv.p(x, y, wd[2])

    # 3/4 Open Top Rim of Crow's Nest showing hollow dark interior around mast! (y=5..8)
    cv.ellipse(31.5, 6.5, 9.8, 2.2, dw[0])
    cv.ellipse(31.5, 6.5, 8.8, 1.5, cd[4])
    cv.ellipse(31.5, 6.7, 7.4, 1.0, dw[1])  # Hollow interior shadow
    # Mast passing up through the center of the open crow's nest
    cv.rect(29, 4, 34, 7, dw[0])
    cv.vline(30, 4, 7, cd[5])
    cv.vline(31, 4, 7, fw[4])
    cv.vline(32, 4, 7, sl[3])
    cv.vline(33, 4, 7, wd[2])

    # --------------------------------------------------------------------------
    # 4) Wide Horizontal Wooden Yardarm at y=16..24 (x=1..62) + Hemp Yardarm Lifts
    # --------------------------------------------------------------------------
    # Diagonal taut hemp yardarm lifts from masthead under crow's nest to yardarm tips
    cv.line(27, 14, 7, 19, sw[3], 1)
    cv.line(36, 14, 56, 19, sw[2], 1)

    for x in range(1, 63):
        dist_c = abs(x - 31.5) / 30.5
        # Slight upward arch + tapered ends (thickest 5px in center, 3px at tips)
        yc = 19.0 + 1.2 * (dist_c ** 2)
        half_h = 2.2 - 1.0 * dist_c
        ya = int(round(yc - half_h))
        yb = int(round(yc + half_h))
        cv.p(x, ya - 1, dw[0])
        cv.p(x, yb + 1, dw[0])
        is_band = x in (5, 6, 18, 45, 57, 58)
        for y in range(ya, yb + 1):
            if is_band:
                col = st[4] if y == ya else st[2]
            elif y == ya:
                col = cd[5] if x < 42 else cd[4]
            elif y == yb:
                col = wd[2]
            else:
                col = fw[4] if x < 42 else fw[3]
            cv.p(x, y, col)
    cv.vline(1, 19, 21, dw[0])
    cv.vline(62, 19, 21, dw[0])
    # Center hemp parrel / truss lashing binding yardarm to mainmast (x=28..35, y=17..22)
    for lx in range(28, 36):
        for ly in range(17, 22):
            if (lx + ly) % 2 == 0:
                cv.p(lx, ly, sw[4] if lx < 32 else sw[3])
            else:
                cv.p(lx, ly, sw[2])
    # Yardarm end pulley blocks (x=3..5, x=58..60 at y=21..24)
    for px in (4, 59):
        cv.rect(px - 1, 21, px + 1, 24, dw[0])
        cv.p(px, 22, cha[4])
        cv.p(px, 23, sw[4])

    # --------------------------------------------------------------------------
    # 5) Billowing Dark Charcoal-Black Weathered Canvas Sail (y=21..75, x=3..60)
    #    Smooth curved canvas gores (NO circular bullseye, NO 1px stripe noise,
    #    strictly kuro / asphalt / ibushi ramps — ZERO #000000!)
    # --------------------------------------------------------------------------
    for y in range(21, 76):
        ty = (y - 21) / 54.0
        # Wind-filled belly swells outward in middle (x=3..60) from head (x=6..57) & clews (x=7..56)
        belly = math.sin(ty * math.pi) * 3.5
        xL = int(round(6.5 - belly))
        xR = int(round(56.5 + belly * 0.9))

        for x in range(xL, xR + 1):
            tx = (x - xL) / max(1.0, float(xR - xL))
            # Arched roach foot at bottom of square sail (center arches up to y=68, clews drop to y=75)
            foot_arch = 75.0 - 7.0 * math.sin(tx * math.pi)
            if y > int(round(foot_arch)):
                continue

            is_bottom_hem = y >= int(round(foot_arch)) - 1
            is_side_leech = (x == xL) or (x == xR)
            is_top_head = y == 21

            if is_top_head or is_side_leech or is_bottom_hem:
                if is_bottom_hem and y == int(round(foot_arch)) - 1 and not is_side_leech:
                    cv.p(x, y, kr[3] if tx < 0.58 else kr[2])
                else:
                    cv.p(x, y, kr[0])
                continue

            # Smooth wind-bellied cloth illumination across curved vertical canvas gores:
            # Vertical belly swell peaks around ty=0.40; horizontal NW sheen sweeps smoothly across left-center
            swell_v = math.sin(ty * math.pi)
            sheen = swell_v * (1.0 - 0.85 * abs(tx - 0.30)) - 0.35 * max(0.0, tx - 0.55)

            # Curved vertical stitched canvas seams (7 gores across the sail, curving with the wind belly!)
            gore_x = (x - 31.5) / (1.0 + 0.08 * swell_v) + 31.5
            gore_mod = int(round(gore_x)) % 8

            if y in (22, 23):
                # Cast shadow directly under wooden yardarm
                base = kr[1]
            elif gore_mod == 0 and x > xL + 2 and x < xR - 2:
                # Stitched vertical canvas seam groove
                base = kr[1] if sheen < 0.55 else ap[1]
            elif sheen > 0.74:
                base = kr[3] if gore_mod < 5 else ib[2]  # Smooth weathered charcoal wind-crest
            elif sheen > 0.50:
                base = ap[2] if gore_mod >= 5 else kr[2]
            elif sheen > 0.24:
                base = kr[2] if gore_mod < 4 else ap[1]
            else:
                base = kr[1]  # Deep leeward charcoal fold

            # Subtle wind-crest specular highlight ribbon along 2 left-center gores
            if gore_mod in (2, 3) and sheen > 0.82 and 28 <= y <= 46:
                base = ib[2]

            # Horizontal reef-band reinforcement seam across upper sail (y=29..30)
            if y == 29:
                base = kr[1]
            elif y == 30:
                base = ap[2] if sheen > 0.45 else ap[1]
            elif y in (31, 32) and (x - xL) % 7 == 3 and x < xR - 2:
                base = sw[4] if y == 31 else sw[2]  # Hanging hemp reef-point ties!

            cv.p(x, y, base)

    # Hemp robands tying top head of black sail along the wooden yardarm (y=20..22)
    for rx in range(8, 57, 5):
        cv.vline(rx, 20, 22, sw[4] if rx < 36 else sw[3])

    # Weathered stitched canvas battle-patch on lower-right of black sail (x=45..51, y=57..63)
    cv.rect(45, 57, 51, 63, kr[0])
    cv.rect(46, 58, 50, 62, ap[2])
    cv.hline(46, 50, 58, kr[3])
    for sx in (45, 47, 49, 51):
        cv.p(sx, 57, sw[3])
        cv.p(sx, 63, sw[2])

    # Clew blocks & taut sheet ropes tying lower sail corners (7, 75) & (56, 75) down to rigging
    for cx_clew, tx_sheet in ((7, 13), (56, 50)):
        cv.rect(cx_clew - 1, 74, cx_clew + 1, 76, dw[0])
        cv.p(cx_clew, 75, sw[4])
        cv.line(cx_clew, 76, tx_sheet, 87, sw[4], 1)
        cv.line(cx_clew, 75, 24 if cx_clew < 32 else 39, 83, sw[2], 1)

    # --------------------------------------------------------------------------
    # 6) Crisp Pale-Cream Stitched Skull-and-Cutlass Pirate Emblem (x=17..46, y=34..62)
    #    Pure pixel geometry — ZERO ASCII/Latin letters or numerals!
    # --------------------------------------------------------------------------
    # A) Crossed Flared Pirate Cutlasses behind/below Skull
    for t_step in range(29):
        f = t_step / 28.0
        curve = -2.0 * math.sin(f * math.pi)
        bx1 = int(round(19 + 25 * f))
        by1 = int(round(59 - 23 * f + curve))
        cv.rect(bx1 - 1, by1 - 1, bx1 + 1, by1 + 2, kr[0])

        bx2 = int(round(44 - 25 * f))
        by2 = int(round(59 - 23 * f + curve))
        cv.rect(bx2 - 1, by2 - 1, bx2 + 1, by2 + 2, kr[0])

    for t_step in range(5, 29):
        f = t_step / 28.0
        curve = -2.0 * math.sin(f * math.pi)
        # Broad flared curved cutlass sabre tip near f > 0.6
        wide = 1 if 0.55 <= f <= 0.92 else 0
        bx1 = int(round(19 + 25 * f))
        by1 = int(round(59 - 23 * f + curve))
        cv.p(bx1, by1, cr[6] if f > 0.45 else cr[5])
        cv.p(bx1, by1 + 1, cr[4] if wide else cr[3])
        if wide:
            cv.p(bx1 - 1, by1 + 1, cr[5])

        bx2 = int(round(44 - 25 * f))
        by2 = int(round(59 - 23 * f + curve))
        cv.p(bx2, by2, cr[6] if f > 0.6 else cr[5])
        cv.p(bx2, by2 + 1, cr[4] if wide else cr[3])
        if wide:
            cv.p(bx2 + 1, by2 + 1, cr[4])

    # Distinct Brass D-Guard Cutlass Basket Hilts at bottom-left (18..23, 55..61) & bottom-right (40..45, 55..61)
    for hx, dir_x in ((20, -1), (43, 1)):
        cv.rect(hx - 2, 55, hx + 2, 61, kr[0])
        # Grip
        cv.line(hx, 59, hx - dir_x, 57, cha[4], 1)
        # Crossguard + sweeping brass D-knuckle bow
        cv.line(hx - 1, 56, hx + 1, 58, yl[5], 1)
        cv.p(hx + dir_x, 58, yl[5])
        cv.p(hx + dir_x, 59, yl[4])
        cv.p(hx, 60, yl[4])

    # B) Bold Stitched Pale-Cream Pirate Skull in Center (cx=31.5, y=35..53)
    # Dark charcoal contour halo so emblem pops crisply off crossed blades
    cv.ellipse(31.5, 41.5, 7.6, 6.2, kr[0])
    cv.rect(27, 46, 36, 53, kr[0])
    # Rounded cranium in crisp pale-cream stitched canvas (cream[3..6])
    for sy in range(36, 48):
        for sx in range(25, 39):
            dx_s = (sx - 31.5) / 6.6
            dy_s = (sy - 41.5) / 5.3
            if dx_s * dx_s + dy_s * dy_s <= 1.0:
                # Cheekbone indent at y=46..47
                if sy >= 46 and (sx <= 26 or sx >= 37):
                    continue
                if sx < 31 and sy < 42:
                    col = cr[6]
                elif sx < 35 and sy < 45:
                    col = cr[5]
                else:
                    col = cr[3]
                cv.p(sx, sy, col)

    # Skull jaw & grinning stitched teeth (x=28..35, y=47..51)
    cv.rect(28, 47, 35, 51, cr[4])
    cv.hline(28, 32, 47, cr[5])
    # Vertical tooth separations
    for tx_tooth in (29, 31, 33):
        cv.vline(tx_tooth + 1 if tx_tooth == 33 else tx_tooth, 49, 51, kr[0])
    cv.vline(30, 49, 51, kr[0])
    cv.vline(32, 49, 51, kr[0])
    cv.vline(34, 49, 51, kr[0])
    for tx_white in (28, 29, 31, 33, 35):
        cv.vline(tx_white, 48, 50, cr[5] if tx_white < 33 else cr[4])

    # Fierce angled dark eye sockets & triangular nose cavity (kuro[0] / asphalt[0])
    # Left eye socket (x=27..29, y=41..43)
    cv.rect(27, 41, 29, 43, kr[0])
    cv.p(27, 40, kr[0])  # Angry angled brow!
    cv.p(29, 41, ap[1])
    # Right eye socket (x=34..36, y=41..43)
    cv.rect(34, 41, 36, 43, kr[0])
    cv.p(36, 40, kr[0])  # Angry angled brow!
    cv.p(34, 41, ap[1])
    # Nose cavity (x=31..32, y=44..45)
    cv.rect(31, 44, 32, 45, kr[0])

    out = OUT_DIR / "pi-ship-mainmast-sail.png"
    cv.save(out)
    return out


# ==============================================================================
# 3. pi-ship-bow-prow.png (80x64 px = 5x4 tiles, pointing EAST/RIGHT)
#    Dramatic galleon bow prow & protruding angled bowsprit spar.
#    - Left half (x=0..44): converging V-tapered dark-teak bow gunwale rails
#      enclosing sunlit weathered foredeck planks, coiled anchor rope & bollards.
#      Also shows 3/4 curved starboard exterior dark-teak bow hull & cutwater!
#    - Right half (x=44..79): stout angled oak bowsprit spar jutting right-upward
#      with rope lashings, furled white-cream jib sail bundle tucked beneath, and
#      ornate carved gilded brass/gold sea-skull figurehead underneath beakhead.
#    - Background outside hull is 100% transparent (alpha=0) over ocean tiles!
# ==============================================================================
def build_bow_prow() -> Path:
    cv = Canvas(80, 64)
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    sw = R["straw"]
    cr = R["cream"]
    kn = R["kinari"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    # Helper curves for 3/4 V-tapered bow pointing EAST/RIGHT (x=0..48):
    # Port (north) outer rail y_port(x): curves smoothly from y=6 at x=0 -> y=23 at x=46
    # Starboard (south) rail top y_stbd(x): curves smoothly from y=41 at x=0 -> y=27 at x=46
    # Starboard exterior lower hull cutwater y_hull(x): sweeps from y=57 at x=0 -> y=47 at x=42 -> y=30 at x=49
    def y_port_outer(x: int) -> int:
        t = min(1.0, max(0.0, x / 46.0))
        return int(round(6.0 + 17.0 * (t ** 1.45)))

    def y_stbd_rail(x: int) -> int:
        t = min(1.0, max(0.0, x / 46.0))
        return int(round(41.0 - 14.0 * (t ** 1.35)))

    def y_hull_bottom(x: int) -> int:
        if x <= 38:
            t = x / 38.0
            return int(round(57.0 - 7.5 * (t ** 1.35)))
        t2 = min(1.0, (x - 38) / 11.0)
        return int(round(49.5 - 20.5 * (t2 ** 1.2)))

    # --------------------------------------------------------------------------
    # 1) Curved 3/4 Starboard Exterior Dark-Teak Bow Hull & Cutwater (x=0..48)
    # --------------------------------------------------------------------------
    for x in range(0, 49):
        yt = y_stbd_rail(x) if x <= 46 else 27
        yb = y_hull_bottom(x)
        if yb < yt:
            continue
        for y in range(yt, yb + 1):
            if y == yb or (x == 48 and y >= yt):
                cv.p(x, y, dw[0])
                continue
            # Curved ship hull strakes following the sheer of the bow!
            sheer_y = y - yt
            strake = sheer_y // 4
            ry = sheer_y % 4
            # Gold/brass sheer molding stripe just below the starboard gunwale (sheer_y == 3..4)
            if sheer_y == 3:
                col = yl[4] if x < 34 else yl[3]
            elif sheer_y == 4:
                col = og[2]
            elif ry == 0:
                col = dw[0] if y > yb - 4 else dw[1]
            elif ry == 1:
                col = cha[3] if x < 28 else wd[3]
            elif ry == 2:
                col = wd[2] if y < yb - 5 else dw[2]
            else:
                col = dw[2] if y < yb - 5 else dw[1]

            # Plank butt seams & treenails along exterior hull
            if sheer_y > 4 and ry > 0 and (x + strake * 9) % 16 == 0:
                col = dw[1]
            cv.p(x, y, col)

    # Heavy curved dark-oak & iron-shod Cutwater Stempost (x=39..50, y=27..51)
    for x in range(40, 50):
        yb = y_hull_bottom(x)
        yt_stem = max(27, yb - 7)
        for y in range(yt_stem, yb + 1):
            if x >= 48 or y == yb:
                cv.p(x, y, dw[0])
            elif x >= 45:
                cv.p(x, y, cha[4] if y < yb - 2 else cha[2])
            else:
                cv.p(x, y, wd[2])

    # Starboard hawsehole (iron-rimmed anchor chain pipe on bow cheek at x=24..27, y=42..45)
    cv.ellipse(25.5, 43.5, 2.3, 1.8, kr[0])
    cv.ellipse(25.5, 43.5, 1.6, 1.2, st[3])
    cv.p(25, 43, dw[0])
    cv.p(26, 43, dw[0])
    # Short iron anchor chain links hanging to stem eye
    for cx_ch, cy_ch in ((27, 45), (30, 46), (33, 46), (36, 45), (39, 44)):
        cv.p(cx_ch, cy_ch, st[3])
        cv.p(cx_ch, cy_ch + 1, kr[0])

    # --------------------------------------------------------------------------
    # 2) Sunlit Weathered Foredeck Planks & Converging V-Tapered Dark-Teak Gunwales
    # --------------------------------------------------------------------------
    for x in range(0, 47):
        yp = y_port_outer(x)
        ys = y_stbd_rail(x)

        # Port (north) gunwale top cap rail (yp .. yp+2) + visible 3/4 inner bulwark wall (yp+3 .. yp+6)
        cv.p(x, yp, dw[0])
        if yp + 1 <= ys:
            cv.p(x, yp + 1, cha[5] if x < 34 else cha[4])  # Beveled dark-teak rail top
        if yp + 2 <= ys:
            cv.p(x, yp + 2, cha[3])
        # Inner south-facing port bulwark wall (in 3/4 view!)
        bulwark_end = min(ys - 1, yp + 6)
        for y in range(yp + 3, bulwark_end + 1):
            if y == yp + 3:
                cv.p(x, y, dw[0])
            elif x % 8 in (1, 2):
                cv.p(x, y, cha[3])  # Vertical timberhead stanchion rib inside bulwark!
            else:
                cv.p(x, y, wd[2] if y < bulwark_end else dw[1])

        # Sunlit Weathered Foredeck Planks (east-west horizontal planks between bulwark & starboard rail)
        deck_y0 = yp + 7
        deck_y1 = ys - 3
        for y in range(deck_y0, deck_y1 + 1):
            plank_i = (y - 10) // 4
            ry = (y - 10) % 4
            in_north_ao = y == deck_y0
            if in_north_ao:
                col = fw[1]
            elif ry == 0:
                col = dw[2]  # Caulked fore-and-aft deck seam
            elif (x + plank_i * 11) % 18 == 0:
                col = fw[2]  # Plank butt joint
            else:
                # Warm sun-bleached weathered oak/teak foredeck planks
                variant = (plank_i + (x // 18)) % 3
                if variant == 0:
                    col = cd[5] if ry == 1 else cd[4]
                elif variant == 1:
                    col = fw[5] if ry == 1 else fw[4]
                else:
                    col = sl[4] if ry == 1 else fw[3]
                if ry == 2 and (x * 7 + y * 5) % 13 == 0:
                    col = cd[5]
            cv.p(x, y, col)

        # Starboard (south) gunwale top cap rail (ys-2 .. ys+1)
        if ys - 2 >= yp + 2:
            cv.p(x, ys - 2, dw[1])  # Inner deck-to-rail shadow seam
        if ys - 1 >= yp + 1:
            cv.p(x, ys - 1, cha[5])  # Sunlit beveled teak top rail
        cv.p(x, ys, cha[3])
        cv.p(x, ys + 1, dw[0])

    # Heavy Oak Timberheads & Brass Rail Studs spaced along both converging bow gunwales
    for tx in (4, 13, 22, 31, 39):
        for y_rail in (y_port_outer(tx) + 1, y_stbd_rail(tx) - 1):
            cv.rect(tx, y_rail - 1, tx + 2, y_rail + 1, dw[0])
            cv.p(tx + 1, y_rail, yl[4])

    # Carved Beakhead Grating & Brass-Trimmed Prow Apex Knee (x=40..51, y=22..30)
    cv.poly([(39, 22), (51, 24), (51, 29), (39, 30)], dw[0])
    cv.poly([(40, 23), (50, 25), (50, 28), (40, 29)], cha[4])
    for gx in range(41, 49, 2):
        cv.p(gx, 26, dw[1])
        cv.p(gx, 27, yl[4])

    # --------------------------------------------------------------------------
    # 3) Foredeck Nautical Props (Left Half x=4..35):
    #    Timber Bollards (Mooring Bitts), Bowsprit Heel Step & Coiled Anchor Rope
    # --------------------------------------------------------------------------
    # Twin Heavy Oak Mooring Bollards / Riding Bitts (x=7..12, y=15..22 and y=28..35)
    for by in (15, 29):
        cv.rect(7, by + 4, 13, by + 7, dw[1])  # Deck AO
        for bx in (7, 10):
            cv.rect(bx, by, bx + 2, by + 6, dw[0])
            cv.vline(bx + 1, by + 2, by + 5, cha[4])
            cv.p(bx + 1, by + 1, yl[5])  # Gleaming brass bollard cap!
        # Figure-eight hemp mooring turn wrapped across twin bollard posts
        cv.hline(7, 12, by + 3, sw[4])
        cv.hline(8, 11, by + 4, sw[2])

    # Coiled Hemp Anchor Hawser Rope on sunlit foredeck (cx=20, cy=31, rx=5, ry=4)
    draw_rope_coil(cv, 20, 31, 5, 4)
    # Trailing hemp hawser line leading from coil toward starboard hawsehole/bitt
    cv.line(13, 32, 16, 32, sw[4], 1)
    cv.line(24, 33, 27, 36, sw[3], 1)

    # Heavy Oak Bowsprit Step / Knighthead Collar on foredeck (x=24..33, y=21..28)
    cv.rect(24, 21, 31, 28, dw[0])
    cv.rect(25, 22, 30, 27, cha[4])
    cv.hline(25, 30, 22, cd[5])
    cv.vline(27, 22, 27, st[3])

    # --------------------------------------------------------------------------
    # 4) Right Half (x=42..79):
    #    A. Furled White-Cream Jib Sail Bundle & Taut Rigging Stays (drawn before/under spar)
    #    B. Ornate Carved Gilded Brass/Gold Sea-Skull Figurehead under Beakhead
    #    C. Stout Angled Oak Bowsprit Spar jutting Right-Upward (x=27..78, y=26->12)
    # --------------------------------------------------------------------------
    def spar_cy(x: int) -> float:
        return 26.0 - (x - 27) * (13.5 / 50.0)

    # Taut Hemp Bobstay & Bowsprit Shroud Stays connecting bowsprit down to cutwater & rails
    cv.line(74, 15, 46, 44, sw[3], 1)  # Outer bobstay to lower cutwater stem
    cv.line(63, 18, 45, 39, sw[2], 1)  # Inner bobstay
    cv.line(74, 13, 35, 17, sw[3], 1)  # Port bowsprit guy stay

    # A) Furled White-Cream Jib Sail Bundle tucked neatly beneath bowsprit (x=48..74)
    for x in range(48, 75):
        tf = (x - 48) / 26.0
        y_top_b = int(round(spar_cy(x) + 1.8))
        # Fuller scalloped white-cream canvas belly sagging between hemp gasket lashings (every 6px)
        gasket_phase = (x - 49) % 6
        sag = 2.0 if gasket_phase == 0 else (4.2 + 2.0 * math.sin((gasket_phase / 6.0) * math.pi))
        sag *= (1.0 - 0.36 * tf)
        y_bot_b = int(round(y_top_b + max(2.2, sag)))

        for y in range(y_top_b, y_bot_b + 1):
            if y == y_bot_b or x in (48, 74):
                cv.p(x, y, cr[0])  # Material-tinted warm canvas shadow outline (#59525a)
            elif gasket_phase == 0:
                cv.p(x, y, sw[4] if y < y_bot_b - 1 else sw[2])  # Hemp gasket rope tie
            elif y == y_top_b:
                cv.p(x, y, cr[4])
            elif y in (y_top_b + 1, y_top_b + 2) and y < y_bot_b - 1:
                cv.p(x, y, cr[6] if x < 67 else cr[5])  # Lush sunlit white-cream canvas folds!
            elif y == y_bot_b - 1:
                cv.p(x, y, cr[3] if (x + y) % 2 == 0 else kn[2])
            else:
                cv.p(x, y, cr[5])

    # B) Ornate Carved Gilded Brass/Gold Sea-Skull Figurehead underneath Prow Beakhead!
    #    Swept sleekly forward-east along the cutwater stem (x=37..57, y=28..47)
    #    1. Sweeping gilded acanthus/sea-wing scroll relief trailing onto hull & cutwater
    cv.poly([(36, 36), (47, 29), (49, 39), (42, 47), (39, 46)], dw[0])
    cv.poly([(37, 36), (46, 30), (48, 38), (42, 45), (40, 44)], og[3])
    cv.line(38, 36, 45, 31, yl[5], 1)
    cv.line(39, 39, 46, 34, yl[4], 1)
    cv.line(40, 42, 46, 38, cha[5], 1)
    # Curved golden volute curl at lower cutwater throat (x=41..46, y=42..46)
    cv.p(42, 44, yl[5])
    cv.p(43, 43, yl[4])
    cv.p(44, 44, og[4])

    #    2. Fierce Forward-Lunging Crowned Gilded Sea-Skull Head facing EAST (x=45..57, y=28..42)
    cv.ellipse(50.8, 34.5, 5.5, 4.9, dw[0])
    cv.poly([(48, 36), (56, 36), (55, 41), (48, 41)], dw[0])
    # Swept-back Gilded Sea-Crown / Fin Spines atop figurehead brow (x=46..53, y=27..31)
    for cx_pt, cy_pt in ((47, 29), (50, 27), (53, 28)):
        cv.line(cx_pt - 1, 31, cx_pt, cy_pt, dw[0], 2)
        cv.line(cx_pt - 1, 31, cx_pt, cy_pt + 1, yl[5], 1)
    cv.p(50, 28, cr[6])

    # Burnished 3D gold skull cranium & brow ridge facing EAST
    for fy in range(30, 39):
        for fx in range(46, 56):
            dx_f = (fx - 50.8) / 4.7
            dy_f = (fy - 34.5) / 4.0
            if dx_f * dx_f + dy_f * dy_f <= 1.0:
                if fy <= 32 and fx <= 53:
                    col = yl[5]
                elif fy <= 35 and fx <= 54:
                    col = og[5] if (fx + fy) % 2 == 0 else yl[4]
                elif fy <= 37:
                    col = og[4]
                else:
                    col = og[3]
                cv.p(fx, fy, col)
    cv.p(49, 31, cr[6])
    cv.p(50, 31, cr[6])

    # Projecting gilded upper maxilla & carved gold fangs facing EAST (x=49..55, y=37..40)
    cv.rect(49, 37, 54, 39, og[4])
    cv.hline(50, 54, 37, yl[5])
    for tx_fang in (50, 52, 54):
        cv.vline(tx_fang, 38, 40, yl[5] if tx_fang < 54 else yl[4])
    cv.p(51, 39, dw[0])
    cv.p(53, 39, dw[0])

    # Deep east-facing eye socket + fierce glowing amber-ruby gem eye & nasal hollow
    cv.rect(51, 33, 53, 35, dw[0])
    cv.p(50, 32, yl[5])
    cv.p(52, 34, rt[5])
    cv.p(55, 35, dw[0])

    # C) Stout Angled Oak Bowsprit Spar jutting Right-Upward (x=27..78, y=26 -> 12)
    for x in range(27, 79):
        tf = (x - 27) / 51.0
        yc = spar_cy(x)
        half_t = 2.5 - 1.2 * tf
        ya = int(round(yc - half_t))
        yb = int(round(yc + half_t))
        cv.p(x, ya - 1, dw[0])
        cv.p(x, yb + 1, dw[0])

        is_gammoning = 41 <= x <= 45
        is_iron_collar = x in (34, 35, 58, 59, 73, 74)
        is_brass_tip = x >= 76

        for y in range(ya, yb + 1):
            if is_brass_tip:
                col = yl[5] if y == ya else yl[3]
            elif is_gammoning:
                col = sw[5] if y == ya else (sw[4] if (x + y) % 2 == 0 else sw[2])
            elif is_iron_collar:
                col = st[5] if y == ya else (st[3] if y < yb else st[1])
            elif y == ya:
                col = cd[5]
            elif y == yb:
                col = wd[2]
            else:
                col = fw[4] if y <= yc else cha[3]
            cv.p(x, y, col)

    # Diagonal hemp gammoning turns binding bowsprit tightly down into beakhead knee
    for g_off in range(4):
        cv.line(41 + g_off, int(round(spar_cy(41 + g_off) - 1)), 43 + g_off, 28, sw[4] if g_off % 2 == 0 else sw[2], 1)
    cv.p(77, int(round(spar_cy(77))), cr[6])
    cv.vline(78, int(round(spar_cy(78) - 1)), int(round(spar_cy(78) + 1)), dw[0])

    out = OUT_DIR / "pi-ship-bow-prow.png"
    cv.save(out)
    return out


# ==============================================================================
# 4. pi-ship-cargo-hatch.png (32x32 px = 2x2 tiles)
#    Authentic 3/4 raised teak ship cargo/companionway hatch:
#    - Thick beveled oak coaming frame
#    - Recessed dark wooden lattice grating revealing shadowy hold beneath
#    - Iron corner brackets, brass pull ring, subtle deck AO shadow around base
# ==============================================================================
def build_cargo_hatch() -> Path:
    cv = Canvas(32, 32)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # 1) Subtle Deck AO Shadow around base (SE biased, binary alpha=255)
    cv.chamfer_box(3, 27, 30, 30, 2, ink[0])
    cv.rect(28, 6, 30, 29, ink[0])
    cv.hline(4, 29, 29, dw[0])

    # 2) Outer Silhouette of Raised 3/4 Oak Hatch Coaming (x=2..28, y=2..28)
    #    Top plane: y=2..20 (19px) | Front vertical coaming wall: y=21..28 (8px)
    cv.rect(2, 2, 28, 28, dw[0])

    # 3) Thick Beveled Oak Coaming Top Frame (x=3..27, y=3..19, 3px rim around grating)
    for y in range(3, 20):
        for x in range(3, 28):
            # Top & left NW sunlit outer bevel
            if y == 3 or x == 3:
                col = cd[5] if (x + y < 26) else fw[4]
            elif y == 19:
                col = cha[5]  # Front top lip catching light before vertical drop
            elif x == 27:
                col = cha[2]
            else:
                col = fw[4] if (x + y) < 25 else cha[4]
            # Mitered corner diagonal seams on oak coaming
            if (x == y and x <= 6) or (28 - x == y - 2 and x >= 24) or (
                x - 2 == 20 - y and x <= 6
            ) or (28 - x == 20 - y and x >= 24):
                col = cha[2]
            cv.p(x, y, col)

    # 4) Recessed Dark Wooden Lattice Grating & Shadowy Cargo Hold Beneath (x=6..24, y=6..17)
    #    Inner coaming recess frame + deep hold shadow cavity
    cv.rect(6, 5, 24, 17, dw[0])
    cv.rect(7, 6, 23, 16, ink[0])  # Shadowy cargo hold beneath grating!

    # North & West 1px inner coaming overhang shadow wall
    cv.hline(7, 23, 6, dw[1])
    cv.vline(7, 6, 16, dw[1])

    # Recessed criss-cross teak lattice battens (3px grid pitch -> 2x2 dark hold openings!)
    # Horizontal slats at y = 8, 11, 14 | Vertical slats at x = 9, 12, 15(strongback), 18, 21
    for gy in (8, 11, 14):
        for gx in range(7, 24):
            cv.p(gx, gy, fw[3] if gx > 7 else dw[2])
    for gx in (9, 12, 18, 21):
        for gy in range(7, 17):
            cv.p(gx, gy, cha[4] if gy not in (8, 11, 14) else cd[4])

    # Central fore-and-aft Teak Strongback Beam dividing twin hatch gratings (x=14..16, y=6..17)
    cv.rect(14, 6, 16, 16, dw[2])
    cv.vline(15, 6, 16, cha[4])
    cv.p(15, 7, cd[5])
    cv.p(15, 11, cd[5])

    # Add subtle depth variation inside hold holes so hold looks deep & atmospheric
    for hy in (7, 9, 10, 12, 13, 15, 16):
        for hx in (8, 10, 11, 13, 17, 19, 20, 22, 23):
            if cv.get(hx, hy) == ink[0] and (hx + hy) % 3 == 0:
                cv.p(hx, hy, kr[0])

    # 5) Front Vertical Teak Coaming Wall (x=3..27, y=20..27)
    cv.hline(3, 27, 20, dw[0])  # Crisp overhang seam separating 3/4 top plane & front wall
    for y in range(21, 28):
        for x in range(3, 28):
            if y == 21:
                col = cha[3] if x < 20 else cha[2]
            elif y == 24:
                col = dw[1]  # Horizontal plank seam on heavy coaming beam
            elif y == 25:
                col = wd[4] if x < 20 else wd[3]
            elif y == 27:
                col = dw[2]  # Deck waterway caulking base molding
            else:
                col = wd[3] if x < 20 else wd[2]
            cv.p(x, y, col)

    # 6) Heavy Forged-Iron Corner Brackets (all 4 top corners + front vertical corner straps!)
    # Top-left L-bracket
    cv.rect(2, 2, 7, 4, kr[0])
    cv.rect(2, 2, 4, 7, kr[0])
    cv.hline(3, 6, 3, st[4])
    cv.vline(3, 3, 6, st[4])
    cv.p(3, 3, st[6])
    cv.p(6, 3, st[5])
    cv.p(3, 6, st[5])

    # Top-right L-bracket
    cv.rect(23, 2, 28, 4, kr[0])
    cv.rect(26, 2, 28, 7, kr[0])
    cv.hline(24, 27, 3, st[3])
    cv.vline(27, 3, 6, st[2])
    cv.p(24, 3, st[5])
    cv.p(27, 6, st[4])

    # Front-left L-bracket + vertical corner strap down front wall (y=17..28)
    cv.rect(2, 18, 7, 20, kr[0])
    cv.rect(2, 16, 4, 28, kr[0])
    cv.hline(3, 6, 19, st[4])
    cv.vline(3, 17, 27, st[4])
    cv.p(6, 19, st[5])
    cv.p(3, 22, st[5])
    cv.p(3, 26, st[5])

    # Front-right L-bracket + vertical corner strap down front wall (y=17..28)
    cv.rect(23, 18, 28, 20, kr[0])
    cv.rect(26, 16, 28, 28, kr[0])
    cv.hline(24, 27, 19, st[3])
    cv.vline(27, 17, 27, st[2])
    cv.p(24, 19, st[4])
    cv.p(27, 22, st[4])
    cv.p(27, 26, st[3])

    # 7) Gleaming Brass Pull Ring on Grating + Forged Iron Hasp on Front Coaming
    # Brass ring plate recessed onto strongback at y=13..17, x=13..17
    cv.rect(14, 13, 16, 15, dw[0])
    cv.p(15, 14, yl[4])
    # Circular brass pull ring resting on front grating (x=13..17, y=15..18)
    cv.rect(13, 15, 17, 18, dw[0])
    cv.hline(14, 16, 15, yl[5])
    cv.p(14, 15, cr[6])  # Specular brass glint
    cv.p(13, 16, yl[5])
    cv.p(17, 16, og[3])
    cv.hline(14, 16, 17, yl[4])
    cv.p(15, 16, dw[1])  # Hollow center of brass pull ring!

    # Forged iron locking hasp & staple on front vertical wall (x=14..16, y=20..25)
    cv.rect(14, 20, 16, 25, kr[0])
    cv.vline(15, 20, 24, st[4])
    cv.p(15, 23, yl[5])  # Tiny brass padlock on hasp!
    cv.p(15, 24, og[3])

    out = OUT_DIR / "pi-ship-cargo-hatch.png"
    cv.save(out)
    return out


# ==============================================================================
# 5. pi-ship-quarterdeck-steps.png (32x32 px = 2x2 tiles)
#    Authentic 3/4 wooden ship companionway steps ascending northward:
#    - 4 wide weathered teak treads with gleaming brass stair-nosing strips
#    - Dark risers
#    - Mahogany side handrails with turned wooden posts
# ==============================================================================
def build_quarterdeck_steps() -> Path:
    cv = Canvas(32, 32)
    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    sl = R["soil"]
    cha = R["cha"]
    mp = R["maple"]
    br = R["brick"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # 1) Deck AO Contact Shadow around Stair Footprint (y=28..31, SE biased)
    cv.chamfer_box(2, 27, 30, 31, 2, ink[0])
    cv.rect(27, 8, 30, 29, ink[0])
    cv.hline(3, 29, 29, dw[0])

    # 2) Subtle 3/4 Perspective Stair Body Frame (ascending northward y=28 -> y=2)
    #    4 wide weathered teak treads spanning center bay:
    #      Step 4 (Top/North): tread y=3..5,  brass nosing y=6,  dark riser y=7..8
    #      Step 3:             tread y=9..11, brass nosing y=12, dark riser y=13..14
    #      Step 2:             tread y=15..17,brass nosing y=18, dark riser y=19..20
    #      Step 1 (Bot/South): tread y=21..23,brass nosing y=24, dark riser y=25..28
    cv.rect(5, 2, 26, 28, dw[0])
    # Top north landing threshold lip (y=2)
    cv.hline(7, 24, 2, cha[4])

    steps_spec = [
        (3, 5, 6, 7, 8),
        (9, 11, 12, 13, 14),
        (15, 17, 18, 19, 20),
        (21, 23, 24, 25, 27),
    ]
    for step_idx, (ty0, ty1, ny, ry0, ry1) in enumerate(steps_spec):
        # Weathered teak tread top (x=7..24, 18px wide clear tread)
        for y in range(ty0, ty1 + 1):
            for x in range(7, 25):
                # Left handrail casts a 2px NW shadow onto the left edge of each tread
                if x <= 8:
                    col = fw[2] if y > ty0 else dw[2]
                elif y == ty0 and step_idx > 0:
                    # Subtle AO crease at back of tread under upper riser
                    col = fw[2]
                else:
                    # Weathered oak/teak horizontal plank grain + treenail pegs
                    if (x + step_idx * 5) % 7 == 0 and y == ty0 + 1:
                        col = sl[3]
                    elif x < 17:
                        col = cd[5] if y == ty1 else fw[4]
                    else:
                        col = fw[4] if y == ty1 else sl[3]
                if x in (8, 23) and y == ty0 + 1:
                    col = dw[2]  # Countersunk tread peg
                cv.p(x, y, col)

        # Gleaming Fluted Brass Stair-Nosing Strip across front edge of tread (y=ny, x=7..24)
        for x in range(7, 25):
            if x == 7:
                col = yl[2]
            elif x in (10, 11):
                col = cr[6]  # Specular gleaming brass highlight!
            elif x < 18:
                col = yl[5] if x % 2 == 0 else yl[4]
            elif x < 23:
                col = yl[4] if x % 2 == 0 else yl[3]
            else:
                col = og[3]
            cv.p(x, ny, col)

        # Dark Recessed Wooden Riser beneath the projecting brass stair-nosing (y=ry0..ry1)
        for y in range(ry0, ry1 + 1):
            for x in range(7, 25):
                if y == ry0:
                    col = dw[0]  # Crisp under-nosing overhang shadow!
                elif y == ry1 and step_idx == 3:
                    col = dw[2]  # Bottom deck threshold caulk trim
                else:
                    col = dw[2] if (9 <= x <= 19) else dw[1]
                    # Subtle recessed carved panel groove on risers
                    if 10 <= x <= 21 and y == ry1 and step_idx < 3:
                        col = wd[2]
                cv.p(x, y, col)

    # Brass deck mounting brackets at bottom riser corners (y=26..28)
    for bx in (7, 23):
        cv.rect(bx, 26, bx + 1, 28, dw[0])
        cv.p(bx, 27, yl[4])

    # --------------------------------------------------------------------------
    # 3) Rich Mahogany Side Stringers, Turned Wooden Posts & Perspective Handrails
    #    3/4 flare: top newel posts at x=4..6 & 25..27 -> lower newel posts at x=1..5 & 26..30,
    #    revealing turned wooden baluster posts & dark stair gaps underneath!
    # --------------------------------------------------------------------------
    # Low diagonal mahogany stringer baseboards flanking the 4 treads
    for y in range(6, 28):
        xL_s = 5 if y < 16 else 4
        xR_s = 26 if y < 16 else 27
        cv.p(xL_s, y, dw[0])
        cv.p(xL_s + 1, y, mp[3])
        cv.p(6, y, dw[0])

        cv.p(25, y, dw[0])
        cv.p(xR_s - 1, y, mp[2])
        cv.p(xR_s, y, dw[0])

    # Intermediate Turned Wooden Baluster Posts standing on Step 3 (y=5..12) & Step 2 (y=11..18)
    for px_l, px_r, py0, py1 in ((3, 27, 6, 13), (2, 28, 12, 19)):
        # Left turned wooden post with dark lathe waist
        cv.rect(px_l - 1, py0, px_l + 1, py1, dw[0])
        for py in range(py0 + 1, py1):
            cv.p(px_l, py, cha[3] if py == (py0 + py1) // 2 else cha[5])
        # Right turned wooden post
        cv.rect(px_r - 1, py0, px_r + 1, py1, dw[0])
        for py in range(py0 + 1, py1):
            cv.p(px_r, py, cha[2] if py == (py0 + py1) // 2 else cha[4])

    # Upper Turned Mahogany Newel Posts at Top/North Landing (x=4..6 and x=25..27, y=0..8)
    for px0, lit in ((4, True), (25, False)):
        cv.rect(px0, 1, px0 + 2, 8, dw[0])
        for py in range(3, 8):
            cv.p(px0 + 1, py, br[5] if lit else br[4])
        cv.p(px0 + 1, 5, mp[2])  # Turned groove
        # Gleaming Turned Brass Finial Cap atop upper newel post (y=0..2)
        cv.rect(px0, 0, px0 + 2, 2, dw[0])
        cv.p(px0 + 1, 1, cr[6] if lit else yl[5])
        cv.p(px0 + 1, 2, yl[4])

    # Sloped Polished Mahogany Handrails angling outward in 3/4 perspective
    # Left rail: (5, 3) -> (3, 18) | Right rail: (26, 3) -> (28, 18)
    for ry_step in range(3, 19):
        t = (ry_step - 3) / 15.0
        lx = int(round(4.6 - 2.0 * t))
        rx = int(round(26.4 + 2.0 * t))
        # Left 3D polished mahogany top rail
        cv.p(lx - 1, ry_step, dw[0])
        cv.p(lx, ry_step, br[6] if ry_step % 4 != 0 else br[5])
        cv.p(lx + 1, ry_step, mp[3])
        cv.p(lx + 2, ry_step, dw[0])
        # Right 3D polished mahogany top rail
        cv.p(rx - 2, ry_step, dw[0])
        cv.p(rx - 1, ry_step, br[5])
        cv.p(rx, ry_step, mp[2])
        cv.p(rx + 1, ry_step, dw[0])

    # Chunky Foreground Lower Turned Mahogany Newel Posts at Bottom/South (y=17..29)
    # Left foreground newel: x=1..5 | Right foreground newel: x=26..30
    for px0, lit in ((1, True), (26, False)):
        cv.rect(px0, 18, px0 + 4, 29, dw[0])
        for py in range(21, 28):
            if py in (22, 26):
                cv.hline(px0 + 1, px0 + 3, py, mp[2] if lit else mp[1])
            else:
                cv.p(px0 + 1, py, br[5] if lit else br[4])
                cv.p(px0 + 2, py, br[4] if lit else mp[3])
                cv.p(px0 + 3, py, mp[2] if lit else mp[1])
        # Gleaming Turned Brass Ball Finial crowning lower newel post (y=17..20)
        cv.rect(px0, 17, px0 + 4, 20, dw[0])
        cv.rect(px0 + 1, 18, px0 + 3, 19, yl[5] if lit else yl[4])
        cv.p(px0 + 1, 18, cr[6] if lit else yl[5])
        cv.p(px0 + 3, 19, og[3])
        # Brass base shoe bolted to ship deck (y=28)
        cv.hline(px0 + 1, px0 + 3, 28, yl[4] if lit else yl[3])

    out = OUT_DIR / "pi-ship-quarterdeck-steps.png"
    cv.save(out)
    return out


# ==============================================================================
# 4x Visual QA Preview Sheet Generator (sheet_b1_4x.png)
# ==============================================================================
def build_preview_sheet_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor visual QA sheet showing all 5 pieces.

    Shows each piece over a subtle two-tone backdrop (weathered wood deck checker
    for deck pieces; deep Caribbean sea checker under the east-pointing bow prow)
    plus a 16px*4=64px tile-grid hairline overlay outside the sprite bounds so
    dimensions, transparency, 3/4 planes, and pixel craftsmanship read clearly.
    """
    scale = 4
    pad = 24
    # Layout:
    # Top row:    [1. stern-cabin 112x96 -> 448x384]  [2. mainmast-sail 64x96 -> 256x384]
    # Bottom row: [3. bow-prow 80x64 -> 320x256]  [4. hatch 32x32 -> 128x128]  [5. steps 32x32 -> 128x128]
    imgs = {p.name: Image.open(p).convert("RGBA") for p in paths}

    sheet_w = pad * 4 + (112 + 64) * scale + 60
    sheet_h = pad * 3 + (96 + 64) * scale + 36
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 29, 41, 255))

    placements = [
        ("pi-ship-stern-cabin.png", pad, pad, "deck"),
        ("pi-ship-mainmast-sail.png", pad * 2 + 112 * scale + 20, pad, "deck"),
        ("pi-ship-bow-prow.png", pad, pad * 2 + 96 * scale + 20, "sea"),
        ("pi-ship-cargo-hatch.png", pad * 2 + 80 * scale + 20, pad * 2 + 96 * scale + 84, "deck"),
        (
            "pi-ship-quarterdeck-steps.png",
            pad * 3 + (80 + 32) * scale + 40,
            pad * 2 + 96 * scale + 84,
            "deck",
        ),
    ]

    px_access = sheet.load()
    for name, ox, oy, bg_kind in placements:
        im = imgs[name]
        sw_px, sh_px = im.width * scale, im.height * scale

        # Card border frame
        for fy in range(oy - 4, oy + sh_px + 4):
            for fx in range(ox - 4, ox + sw_px + 4):
                if 0 <= fx < sheet_w and 0 <= fy < sheet_h:
                    px_access[fx, fy] = (59, 69, 82, 255)

        # Checkerboard background inside exact tile bounds (16px tile = 64px at 4x)
        for fy in range(sh_px):
            for fx in range(sw_px):
                tx = (fx // (8 * scale)) % 2
                ty = (fy // (8 * scale)) % 2
                if bg_kind == "sea":
                    c_a = (22, 74, 80, 255)
                    c_b = (32, 112, 108, 255)
                else:
                    c_a = (110, 80, 72, 255)
                    c_b = (126, 92, 68, 255)
                c = c_a if (tx + ty) % 2 == 0 else c_b
                # Subtle 16px tile boundary mark
                if fx % (16 * scale) == 0 or fy % (16 * scale) == 0:
                    c = (max(0, c[0] - 10), max(0, c[1] - 10), max(0, c[2] - 10), 255)
                px_access[ox + fx, oy + fy] = c

        up = im.resize((sw_px, sh_px), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (ox, oy))

    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_PATH)
    return SHEET_PATH


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_stern_cabin,
        build_mainmast_sail,
        build_bow_prow,
        build_cargo_hatch,
        build_quarterdeck_steps,
    ]
    paths: list[Path] = []
    all_ok = True
    for fn in builders:
        path = fn()
        paths.append(path)
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {path.name} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:16]}"
        )
        if not rep.ok:
            all_ok = False

    sheet_out = build_preview_sheet_4x(paths)
    print(f"SHEET | {sheet_out} | 4x nearest-neighbor visual QA sheet generated")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
