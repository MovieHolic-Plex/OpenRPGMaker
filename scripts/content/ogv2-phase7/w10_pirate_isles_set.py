#!/usr/bin/env python3
"""OGv2 Phase 7 W10: Pirate Isles Buildings & Props Set (6 sprites).

Pure 1-Pass Carbon Medium procedural pixel architect targeting fable-city.json
with zero pure black (#000000), strict binary alpha (0 or 255), zero Latin text/numerals,
and unmistakable 3/4 top-down planes.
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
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
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], thick: int = 1
    ) -> None:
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

    def poly(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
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

    def chamfer_box(self, x0: int, y0: int, x1: int, y1: int, ch: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ==============================================================================
# Shared Pirate Isles Material Helpers
# ==============================================================================
def fill_coral_masonry(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    shade_bias: int = 0,
    moss_y: int = 999,
) -> None:
    """Sun-bleached Caribbean coral-limestone ashlar masonry with sea-salt & moss weathering."""
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    ms = R["moss"]
    tl = R["teal"]
    course_h = 5
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        ry = (y - y0) % course_h
        stagger = (cy % 2) * 5
        for x in range(x0, x1 + 1):
            bx = (x - x0 + stagger) // 10
            rx = (x - x0 + stagger) % 10
            hval = ((bx * 37 + cy * 53 + x * 7) % 11)
            # Mortar lines
            if ry == 0:
                idx = max(1, min(6, 2 + shade_bias))
                c = st[idx]
            elif rx == 0:
                idx = max(1, min(6, 2 + shade_bias))
                c = cr[idx] if (bx + cy) % 2 == 0 else st[idx]
            else:
                # Warm coral-cream & kinari stone faces with top-left highlight per block
                if ry == 1 and rx >= 1:
                    idx = max(2, min(6, 5 + shade_bias))
                    c = cr[idx] if hval < 8 else kn[min(5, idx)]
                elif hval in (0, 1):
                    idx = max(1, min(5, 3 + shade_bias))
                    c = kn[idx]
                elif hval in (2, 3):
                    idx = max(1, min(6, 4 + shade_bias))
                    c = st[idx]
                else:
                    idx = max(1, min(6, 4 + shade_bias))
                    c = cr[idx]
                # Coral pit speckles
                if rx == 6 and ry == 3 and (bx + cy) % 3 == 0:
                    c = cr[max(1, min(6, 2 + shade_bias))]
            # Coastal moss / salt-tide dampness near plinth
            if y >= moss_y:
                dy_m = y - moss_y
                if ((x * 13 + y * 29) % 7) <= dy_m:
                    c = ms[2 if dy_m >= 3 else 3] if (x + y) % 3 != 0 else tl[1]
            cv.p(x, y, c)


def draw_standing_oak_barrel(
    cv: Canvas, x0: int, y0: int, w: int, h: int, top_visible: bool = True
) -> None:
    """3/4 top-down oak rum/powder barrel with curved staves and forged iron hoops."""
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    cx = x0 + (w - 1) / 2.0
    rx = w / 2.0
    # Body with slight bulge
    for y in range(y0 + (3 if top_visible else 0), y0 + h):
        ty = (y - y0) / max(1.0, float(h - 1))
        bulge = 1.0 if 0.25 <= ty <= 0.78 else 0.90
        half = max(2.0, rx * bulge)
        xa = int(round(cx - half))
        xb = int(round(cx + half))
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == y0 + h - 1:
                cv.p(x, y, dw[0])
                continue
            rel = (x - cx) / max(1.0, half)
            # Iron hoops
            is_hoop = y in (y0 + 4, y0 + 5, y0 + h - 4, y0 + h - 3)
            if is_hoop:
                if rel < -0.35:
                    cv.p(x, y, st[4])
                elif rel < 0.25:
                    cv.p(x, y, st[3])
                else:
                    cv.p(x, y, st[1])
            else:
                # Vertical stave seams every 3px
                if int(round(x - xa)) % 3 == 0:
                    cv.p(x, y, wd[1] if rel > 0 else wd[2])
                elif rel < -0.4:
                    cv.p(x, y, cd[5])
                elif rel < 0.05:
                    cv.p(x, y, wd[5])
                elif rel < 0.45:
                    cv.p(x, y, wd[3])
                else:
                    cv.p(x, y, wd[1])
    if top_visible:
        cv.ellipse(cx, y0 + 2.5, rx - 0.5, 2.6, dw[0])
        cv.ellipse(cx, y0 + 2.5, rx - 1.4, 1.8, st[3])
        cv.ellipse(cx, y0 + 2.5, rx - 2.2, 1.3, cd[4])
        cv.hline(int(cx - rx + 3), int(cx), y0 + 2, cd[5])


def draw_rope_coil(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Coiled hemp hawser rope on ground/deck."""
    sw = R["straw"]
    wd = R["wood"]
    dw = R["darkwood"]
    cv.ellipse(cx + 1, cy + 1, rx, ry, R["ink"][0])
    cv.ellipse(cx, cy, rx, ry, dw[1])
    for ring, col in ((0.90, sw[2]), (0.74, sw[4]), (0.56, sw[2]), (0.40, sw[5])):
        cv.ellipse(cx, cy - 0.3, rx * ring, ry * ring, col)
    # Dark hollow center + rope texture ticks
    cv.ellipse(cx, cy - 0.3, max(1.2, rx * 0.22), max(1.0, ry * 0.22), wd[1])
    for dx in range(-rx + 2, rx - 1, 2):
        cv.p(cx + dx, cy - 1, sw[5] if dx < 0 else sw[3])
        cv.p(cx + dx, cy + 1, sw[1])


# ==============================================================================
# 1. pi-ogv2-bld-governor-fort.png (112x112, 7x7 tiles)
#    Caribbean coral-limestone colonial sea fortress bastion with crenellated
#    rooftop cannon parapet, bell cupola, blue-and-gold banners & iron-studded
#    gate at dx=3 (x=48..63).
# ==============================================================================
def build_governor_fort() -> Path:
    cv = Canvas(112, 112)
    ink = R["ink"]
    kuro = R["kuro"]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    fs = R["flagstone"]
    wh = R["white"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    steel = R["steel"]
    rt = R["rooftile"]
    aka = R["aka"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]

    # Ground contact shadow (star-fort projecting bastions + central gate steps)
    cv.chamfer_box(5, 99, 34, 108, 3, ink[0])
    cv.chamfer_box(80, 99, 109, 108, 3, ink[0])
    cv.rect(28, 97, 85, 106, ink[0])
    cv.chamfer_box(45, 104, 67, 111, 2, ink[0])

    # ==========================================================================
    # Lower Battered Coral-Limestone Fortress Walls (Curtain + Twin Bastions)
    # ==========================================================================
    # Recessed central curtain wall (x=30..81, y=55..104)
    cv.rect(29, 55, 82, 104, st[0])
    fill_coral_masonry(cv, 30, 56, 81, 103, shade_bias=0, moss_y=97)
    # Curtain plinth step (y=100..104)
    cv.hline(30, 81, 99, st[5])
    cv.hline(30, 81, 103, st[0])

    # Left Projecting Star-Fort Bastion (NW-lit: x=3..31, y=58..106)
    # Battered sloped side silhouette: slightly wider at base (x=3..32) than top (x=5..31)
    left_wall_pts = [(5, 58), (31, 58), (32, 105), (3, 105)]
    cv.poly(left_wall_pts, st[0])
    fill_coral_masonry(cv, 5, 59, 30, 104, shade_bias=1, moss_y=98)
    # Left battered west & east outer masonry bevels + rusticated quoins
    for y in range(59, 105):
        t = (y - 59) // 12
        lx = 5 - min(2, t)
        cv.p(lx - 1, y, st[0])
        cv.p(lx, y, cr[6] if ((y - 59) // 4) % 2 == 0 else kn[4])
        cv.p(lx + 1, y, cr[5])
        # Inner bastion corner quoins at x=29..31
        q_col = cr[5] if ((y - 59) // 4) % 2 == 0 else st[3]
        cv.p(29, y, q_col)
        cv.p(30, y, st[2])
        cv.p(31, y, st[0])
    cv.hline(3, 31, 105, st[0])
    cv.hline(4, 30, 100, cr[5])

    # Right Projecting Star-Fort Bastion (SE-shaded: x=80..108, y=58..106)
    right_wall_pts = [(80, 58), (106, 58), (108, 105), (79, 105)]
    cv.poly(right_wall_pts, st[0])
    fill_coral_masonry(cv, 81, 59, 106, 104, shade_bias=-1, moss_y=98)
    for y in range(59, 105):
        t = (y - 59) // 12
        rx = 106 + min(2, t)
        cv.p(rx + 1, y, st[0])
        cv.p(rx, y, st[2] if ((y - 59) // 4) % 2 == 0 else cr[2])
        cv.p(rx - 1, y, st[3])
        # Inner bastion corner quoins at x=80..82
        q_col = cr[5] if ((y - 59) // 4) % 2 == 0 else st[4]
        cv.p(80, y, st[0])
        cv.p(81, y, q_col)
        cv.p(82, y, cr[4])
    cv.hline(80, 108, 105, st[0])
    cv.hline(81, 107, 100, st[4])

    # Molded Colonial Stone Cordon / Cornice Roll separating wall from parapet
    # Curtain cordon (x=31..80, y=54..57)
    cv.rect(31, 54, 80, 57, st[0])
    cv.hline(31, 80, 54, wh[5])
    cv.hline(31, 80, 55, cr[5])
    cv.hline(31, 80, 56, st[2])
    # Left & Right Bastion cordons (y=57..60)
    for bx0, bx1, hi, mid in ((4, 31, wh[6], cr[5]), (80, 107, cr[5], cr[3])):
        cv.rect(bx0, 57, bx1, 60, st[0])
        cv.hline(bx0 + 1, bx1 - 1, 57, hi)
        cv.hline(bx0 + 1, bx1 - 1, 58, mid)
        cv.hline(bx0 + 1, bx1 - 1, 59, st[1])

    # Narrow Vertical Fortress Musket Loopholes on Bastion Faces
    for lx in (11, 21, 90, 100):
        cv.rect(lx - 1, 68, lx + 2, 79, st[2])
        cv.vline(lx - 1, 68, 79, cr[5] if lx < 50 else cr[4])
        cv.rect(lx, 69, lx + 1, 78, ink[0])
        cv.hline(lx - 1, lx + 2, 73, ink[0])  # Crosslet slit
        cv.hline(lx - 2, lx + 3, 79, cr[5])   # Sill

    # ==========================================================================
    # Curtain Facade Windows, Royal Blue-and-Gold Banners & Gate at dx=3 (48..63)
    # ==========================================================================
    # Two Arched Colonial Governor Windows (x=34..41 and x=70..77, y=61..73)
    for wx0 in (34, 70):
        wx1 = wx0 + 7
        cv.rect(wx0 - 1, 62, wx1 + 1, 73, st[1])
        cv.rect(wx0, 61, wx1, 72, ink[0])
        cv.rect(wx0 + 1, 62, wx1 - 1, 71, gl[2])
        # Mullions & sunlit glass panes
        cv.p(wx0 + 1, 63, gl[5])
        cv.p(wx0 + 2, 62, gl[6])
        cv.p(wx0 + 5, 63, gl[4])
        cv.vline(wx0 + 3, 61, 71, cr[5])
        cv.vline(wx0 + 4, 61, 71, st[2])
        cv.hline(wx0 + 1, wx1 - 1, 66, cr[5])
        # Coral keystone & window sill
        cv.rect(wx0 + 3, 59, wx0 + 4, 61, wh[5])
        cv.rect(wx0 - 2, 72, wx1 + 2, 74, cr[5])
        cv.hline(wx0 - 2, wx1 + 2, 74, st[1])

    # Two Royal Colonial Blue-and-Gold Swallowtail Banners (x=34..41 & x=70..77, y=77..97)
    for bx0 in (34, 70):
        bx1 = bx0 + 7
        # Iron banner rod & brass finials
        cv.hline(bx0 - 2, bx1 + 2, 77, steel[2])
        cv.p(bx0 - 2, 77, yl[4])
        cv.p(bx1 + 2, 77, yl[4])
        # Banner cloth with swallowtail V-cut at bottom
        for y in range(78, 97):
            for x in range(bx0, bx1 + 1):
                # Swallowtail notch at bottom 3 rows
                dist_mid = min(abs(x - (bx0 + 3)), abs(x - (bx0 + 4)))
                if y >= 94 and dist_mid <= (y - 94):
                    continue
                if x == bx0 or x == bx1:
                    cv.p(x, y, yl[4] if x == bx0 else yl[2])
                elif y == 78 or y == 93:
                    cv.p(x, y, yl[4])
                else:
                    # Vertical cloth fold shading in rich royal blue & navy
                    fold = x - bx0
                    if fold in (1, 2):
                        cv.p(x, y, bl[4])
                    elif fold in (3, 4):
                        cv.p(x, y, bl[3])
                    elif fold == 5:
                        cv.p(x, y, bl[2])
                    else:
                        cv.p(x, y, nv[1])
        # Geometric Golden Sun-Star / Anchor-Cross Crest in center (no letters!)
        cx_b = bx0 + 3
        cv.rect(cx_b, 83, cx_b + 1, 88, yl[5])
        cv.hline(cx_b - 1, cx_b + 2, 85, yl[5])
        cv.p(cx_b - 1, 88, yl[4])
        cv.p(cx_b + 2, 88, yl[4])
        cv.p(cx_b, 82, wh[6])

    # Grand Rusticated Coral-Stone Archway & Iron-Studded Gate at dx=3 (x=48..63)
    # Stone arch surround (x=44..67, y=69..105)
    for y in range(70, 106):
        for x in range(44, 68):
            if 48 <= x <= 63 and y >= 76:
                continue
            dx_a = x - 55.5
            dy_a = y - 78.0
            if y < 78 and (dx_a * dx_a) / 144.0 + (dy_a * dy_a) / 81.0 > 1.05:
                continue
            # Rusticated voussoir blocks
            vous = (int(abs(dx_a)) + y // 3) % 2
            cv.p(x, y, cr[6] if (vous == 0 and x < 56) else (cr[4] if vous == 0 else st[4]))
    # Arch outer dark outline & carved golden sun keystone (x=54..57, y=68..74)
    cv.rect(53, 68, 58, 74, st[1])
    cv.rect(54, 69, 57, 73, wh[5])
    cv.rect(55, 70, 56, 72, yl[4])

    # Recessed Iron-Studded Double Oak Fortress Doors at exact dx=3 (x=48..63, y=75..105)
    for y in range(75, 106):
        for x in range(48, 64):
            dx_d = abs(x - 55.5)
            # Round arch top inside stone reveal
            if y < 80 and (dx_d * dx_d) / 64.0 + ((y - 80) ** 2) / 28.0 > 1.0:
                cv.p(x, y, st[1])
                continue
            # Deep stone arch shadow at top 2px
            if y in (75, 76) or (y == 77 and dx_d > 5):
                cv.p(x, y, ink[0])
                continue
            # Center seam between double leaves (x=55..56) & outer jambs
            if x in (48, 63):
                cv.p(x, y, dw[0])
            elif x == 55:
                cv.p(x, y, dw[0])
            elif x == 56:
                cv.p(x, y, wd[4])
            else:
                # Vertical oak planks
                plank = (x - 48) % 3
                if plank == 0:
                    cv.p(x, y, dw[2])
                elif x < 56:
                    cv.p(x, y, wd[3] if plank == 1 else dw[4])
                else:
                    cv.p(x, y, dw[4] if plank == 1 else dw[2])

    # Heavy Wrought-Iron Straps, Iron Studs & Brass Knockers on Gate (x=49..62)
    for sy in (82, 89, 96, 102):
        cv.hline(49, 54, sy, steel[2])
        cv.hline(57, 62, sy, steel[2])
        cv.hline(49, 54, sy + 1, dw[0])
        cv.hline(57, 62, sy + 1, dw[0])
        for sx in (50, 53, 58, 61):
            cv.p(sx, sy, steel[5])
    # Extra iron nail studs between straps
    for sy in (85, 93, 99):
        for sx in (50, 53, 58, 61):
            cv.p(sx, sy, steel[4])
    # Twin brass ring knockers
    cv.rect(52, 91, 53, 92, yl[4])
    cv.rect(58, 91, 59, 92, yl[4])

    # Twin Glowing Colonial Brass Wall Lanterns flanking Gate (x=43..45 & x=66..68)
    for lx in (43, 66):
        cv.rect(lx, 79, lx + 2, 80, kuro[1])
        cv.rect(lx, 81, lx + 2, 84, og[4])
        cv.p(lx + 1, 82, yl[5])
        cv.p(lx + 1, 81, wh[6])
        cv.hline(lx, lx + 2, 85, kuro[1])

    # Stepped Flagstone Entrance Threshold at dx=3 (x=46..65, y=105..110)
    cv.rect(46, 105, 65, 110, st[0])
    cv.rect(47, 105, 64, 107, fs[4])
    cv.hline(48, 63, 105, cr[5])
    cv.rect(48, 108, 63, 109, fs[3])
    cv.vline(55, 105, 109, fs[2])

    # ==========================================================================
    # Broad 3/4 Rooftop Cannon Parapet Deck (y=17..58, ~38px deep 3/4 Top Plane!)
    # ==========================================================================
    # Outer parapet silhouette: rear wall x=8..103, y=17..22; left/right bastions x=4..107, y=20..58
    roof_poly = [
        (9, 17), (102, 17), (107, 22), (107, 57), (80, 57),
        (80, 54), (31, 54), (31, 57), (4, 57), (4, 22),
    ]
    cv.poly(roof_poly, st[0])

    # Paved 3/4 Flagstone & Coral Terrace Floor (x=7..104, y=21..53)
    for y in range(21, 55):
        for x in range(7, 105):
            if 31 < x < 80 and y > 51:
                continue
            gy = (y - 21) // 4
            gx = (x + (gy % 2) * 4) // 8
            if (y - 21) % 4 == 0 or (x + (gy % 2) * 4) % 8 == 0:
                cv.p(x, y, fs[2])
            else:
                v = (gx * 19 + gy * 31) % 5
                cv.p(x, y, fs[4] if v in (0, 1) else (st[4] if v == 2 else fs[3]))
    # Sunlit inner parapet shadow cast onto terrace floor from north & west walls
    cv.hline(8, 103, 22, fs[1])
    cv.vline(8, 22, 53, fs[1])

    # Recessed Central Munitions Grate & Drain on Terrace (x=48..63, y=38..45)
    cv.rect(48, 38, 63, 45, fs[1])
    cv.rect(49, 39, 62, 44, kuro[2])
    for gx in range(51, 62, 2):
        cv.vline(gx, 39, 44, steel[1])
    cv.hline(49, 62, 38, cr[4])

    # North Crenellated Parapet Wall (x=8..103, y=16..21)
    cv.rect(8, 18, 103, 21, st[2])
    cv.hline(8, 103, 18, cr[5])
    for mx in range(9, 101, 9):
        if 42 <= mx <= 66:
            continue  # Bell cupola sits here
        cv.rect(mx, 15, mx + 5, 20, st[0])
        cv.rect(mx + 1, 16, mx + 4, 19, cr[5])
        cv.hline(mx + 1, mx + 4, 16, wh[5])

    # West & East Crenellated Parapet Walls (x=4..8 and x=103..107, y=21..56)
    for wy in range(22, 54, 8):
        # West merlon
        cv.rect(4, wy, 8, wy + 5, st[0])
        cv.rect(5, wy + 1, 7, wy + 4, cr[5])
        cv.vline(5, wy + 1, wy + 4, wh[6])
        # East merlon
        cv.rect(103, wy, 107, wy + 5, st[0])
        cv.rect(104, wy + 1, 106, wy + 4, cr[4])
        cv.vline(104, wy + 1, wy + 4, cr[5])

    # Rooftop Naval Powder Kegs & Cannonball Pyramids on Bastions
    draw_standing_oak_barrel(cv, 23, 26, 8, 10, top_visible=True)
    draw_standing_oak_barrel(cv, 80, 26, 8, 10, top_visible=True)
    # Shot pyramids on roof
    for sx, sy in ((24, 39), (81, 39)):
        cv.rect(sx, sy + 2, sx + 6, sy + 5, wd[1])
        for bx, by in ((sx + 1, sy + 3), (sx + 3, sy + 3), (sx + 5, sy + 3), (sx + 2, sy + 1), (sx + 4, sy + 1), (sx + 3, sy)):
            cv.rect(bx, by, bx + 1, by + 1, kuro[1])
            cv.p(bx, by, steel[5])

    # South Crenellated Parapet Merlons with Open Cannon Embrasures!
    # Curtain wall merlons (x=32..79, y=49..55)
    cv.rect(31, 51, 80, 54, st[2])
    for mx in (33, 43, 53, 63, 73):
        cv.rect(mx, 48, mx + 6, 54, st[0])
        cv.rect(mx + 1, 49, mx + 5, 51, wh[5])
        cv.rect(mx + 1, 52, mx + 5, 53, cr[4])

    # Left & Right Bastion South Parapets (with open embrasure gaps at x=14..20 & x=91..97!)
    for bx0, bx1, gap0, gap1 in ((4, 31, 14, 21), (80, 107, 90, 97)):
        for x in range(bx0, bx1 + 1):
            if gap0 <= x <= gap1:
                # Low embrasure sill
                cv.vline(x, 54, 57, st[2])
                cv.p(x, 54, cr[4])
            else:
                # Raised solid merlon
                cv.vline(x, 50, 57, st[0] if x in (bx0, bx1, gap0 - 1, gap1 + 1) else cr[4])
                if x not in (bx0, bx1, gap0 - 1, gap1 + 1):
                    cv.p(x, 50, wh[5])
                    cv.p(x, 51, cr[5])
                    cv.p(x, 56, st[2])

    # Two Heavy Rooftop Naval Cannons Mounted in Bastion Embrasures (x=13..22 & x=89..98, y=38..59)
    for cx_c in (17, 93):
        # Red-painted stepped oak naval carriage (y=39..52)
        cv.rect(cx_c - 5, 40, cx_c + 5, 51, dw[0])
        cv.rect(cx_c - 4, 41, cx_c - 3, 50, rd[3])
        cv.rect(cx_c + 3, 41, cx_c + 4, 50, rd[2])
        cv.p(cx_c - 4, 41, rd[4])
        # Carriage truck wheels
        for wy in (42, 48):
            cv.rect(cx_c - 6, wy, cx_c - 5, wy + 2, wd[3])
            cv.rect(cx_c + 5, wy, cx_c + 6, wy + 2, wd[2])
        # Heavy bronze-and-iron cannon barrel thrusting south through embrasure (y=38..59)
        cv.p(cx_c, 38, yl[4])  # Cascabel knob
        for by in range(39, 59):
            hw = 2 if by < 55 else 3
            cv.hline(cx_c - hw, cx_c + hw, by, kuro[0])
            if by in (41, 47, 55):
                # Iron/brass reinforce bands
                cv.hline(cx_c - hw + 1, cx_c + hw - 1, by, yl[4] if by != 55 else steel[4])
            else:
                cv.p(cx_c - 1, by, yl[4] if by < 48 else steel[5])
                cv.p(cx_c, by, yl[3] if by < 48 else steel[3])
                cv.p(cx_c + 1, by, og[2] if by < 48 else steel[1])
        # Dark 3/4 muzzle bore protruding over south parapet
        cv.rect(cx_c - 1, 57, cx_c + 1, 58, ink[0])

    # ==========================================================================
    # Colonial Terracotta & Coral Bell Cupola Rising from Rear Roof (x=42..69, y=2..35)
    # ==========================================================================
    # Cupola shadow on roof deck
    cv.rect(44, 31, 70, 36, fs[1])
    # Stepped Coral-Stone Belfry Plinth (x=42..69, y=29..34)
    cv.rect(42, 29, 69, 34, st[0])
    cv.rect(43, 29, 68, 31, wh[5])
    cv.rect(43, 32, 68, 33, cr[4])
    cv.hline(43, 68, 33, st[2])

    # Arched Coral-Stone Belfry Columns & Gleaming Cast-Bronze Bell (x=45..66, y=18..29)
    cv.rect(45, 18, 66, 29, st[0])
    # Dark open belfry arch interior
    cv.rect(49, 19, 62, 28, ink[0])
    cv.rect(51, 20, 60, 28, ink[1])
    # Coral-stone corner piers & arch spandrels
    cv.rect(46, 18, 49, 28, cr[5])
    cv.vline(46, 18, 28, wh[6])
    cv.rect(62, 18, 65, 28, cr[3])
    cv.hline(46, 65, 18, cr[5])
    cv.p(50, 19, cr[4])
    cv.p(61, 19, cr[3])
    # Cast-Bronze Fortress Bell inside arch (x=52..59, y=20..28)
    cv.rect(54, 19, 57, 20, wd[3])  # Timber bell yoke
    cv.poly([(54, 21), (57, 21), (59, 27), (52, 27)], yl[3])
    cv.vline(54, 21, 26, yl[5])
    cv.p(54, 22, wh[6])
    cv.vline(57, 21, 26, og[3])
    cv.hline(51, 60, 27, yl[4])
    cv.p(55, 28, og[4])  # Bell clapper

    # Spanish Terracotta Domed Cupola Roof & Gilded Weathervane Spire (x=43..68, y=2..18)
    cv.rect(43, 16, 68, 18, st[0])
    cv.hline(44, 67, 17, wh[5])
    for y in range(7, 17):
        t = (y - 7) / 9.0
        hw = int(round(4 + 8.5 * math.sin(t * math.pi / 2.0)))
        xa, xb = 55 - hw, 56 + hw
        cv.p(xa - 1, y, rt[0])
        cv.p(xb + 1, y, rt[0])
        for x in range(xa, xb + 1):
            rel = (x - 55.5) / max(1.0, float(hw))
            rib = (x - xa) % 3 == 0
            if rel < -0.35:
                cv.p(x, y, rt[5] if not rib else rt[4])
            elif rel < 0.2:
                cv.p(x, y, rt[4] if not rib else rt[3])
            else:
                cv.p(x, y, aka[3] if not rib else rt[1])
    # Gilded finial & directional weathervane (x=52..59, y=2..7)
    cv.vline(55, 2, 7, yl[5])
    cv.vline(56, 3, 7, og[3])
    cv.hline(52, 59, 4, yl[4])
    cv.p(52, 4, wh[6])
    cv.rect(54, 6, 57, 7, yl[4])

    out = OUT_DIR / "pi-ogv2-bld-governor-fort.png"
    cv.save(out)
    return out


# ==============================================================================
# 2. pi-ogv2-bld-shipwright-slipway.png (112x96, 7x6 tiles)
#    Tropical timber boatyard workshop with red-tile & plank roof, wooden
#    ship-hull ribs on slipway, rope coils, anchor & entrance bay at dx=3 (48..63).
# ==============================================================================
def build_shipwright_slipway() -> Path:
    cv = Canvas(112, 96)
    ink = R["ink"]
    kuro = R["kuro"]
    cr = R["cream"]
    st = R["stone"]
    fs = R["flagstone"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rt = R["rooftile"]
    br = R["brick"]
    aka = R["aka"]
    steel = R["steel"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    ms = R["moss"]

    # Ground & waterfront slipway shadows
    cv.chamfer_box(4, 82, 73, 92, 4, ink[0])
    cv.poly([(67, 46), (108, 46), (110, 94), (66, 94)], ink[0])

    # ==========================================================================
    # Right Side (x=68..109, y=28..93): Timber Slipway & Wooden Ship-Hull Ribs!
    # ==========================================================================
    # Coral-stone quay curb separating workshop yard from sloped launch slipway
    cv.rect(67, 44, 72, 91, st[0])
    for y in range(45, 91):
        cv.hline(68, 71, y, st[5] if (y // 5) % 2 == 0 else cr[4])
        if y % 5 == 0:
            cv.hline(68, 71, y, st[2])
        if y >= 84 and (y % 2 == 0):
            cv.p(71, y, ms[2])

    # Sloped Greased Timber Slipway Deck & Transverse Sleepers (x=72..109, y=45..93)
    cv.rect(72, 45, 108, 93, dw[1])
    # Longitudinal launchway skid rails (two thick greased oak rails at x=80..83 & x=94..97)
    for y in range(46, 93):
        # Damp sand/stone gravel bed between sleepers
        for x in range(73, 108):
            cv.p(x, y, fs[2] if (x + y) % 3 == 0 else fs[1])
            if y >= 86 and (x * 7 + y) % 5 == 0:
                cv.p(x, y, ms[2])
    # 8 Heavy Transverse Timber Sleeper Ties across the slipway
    for sy in range(48, 92, 6):
        cv.rect(73, sy, 107, sy + 2, dw[0])
        cv.hline(74, 106, sy, wd[4])
        cv.hline(74, 106, sy + 1, wd[2])
        # Iron rail spikes
        cv.p(81, sy, steel[4])
        cv.p(95, sy, steel[4])
    # Greased longitudinal launch skids on top of sleepers
    for rx0 in (80, 94):
        cv.rect(rx0, 45, rx0 + 3, 93, dw[0])
        cv.vline(rx0 + 1, 45, 93, cd[4])
        cv.vline(rx0 + 2, 45, 93, wd[3])

    # 3/4 Wooden Ship-Hull Skeleton Under Construction on Slipway (x=74..105, y=26..83)
    # Central Keel Spine & Keel Blocks (x=87..91, y=30..82)
    cv.rect(87, 30, 91, 82, dw[0])
    cv.vline(88, 31, 81, fw[4])
    cv.vline(89, 31, 81, cd[5])
    cv.vline(90, 31, 81, wd[3])

    # Rear Transom Stern Frame (x=80..98, y=27..36)
    cv.poly([(81, 27), (97, 27), (99, 34), (92, 37), (86, 37), (79, 34)], dw[0])
    cv.poly([(82, 28), (96, 28), (98, 33), (92, 36), (86, 36), (80, 33)], fw[3])
    cv.hline(82, 96, 28, cd[6])
    cv.rect(85, 30, 93, 34, wd[2])

    # 6 Pairs of Curved 3/4 Oak Hull Ribs + Half-Planked Lower Strakes (y=35..73)
    rib_specs = [
        (37, 13, 8),
        (43, 15, 9),
        (49, 16, 10),
        (55, 15, 10),
        (61, 13, 9),
        (67, 10, 8),
    ]
    # Lower hull exterior strake planking wrapping the outer bilge before ribs
    for y in range(38, 72):
        t = (y - 38) / 34.0
        half_w = int(round(9 + 6.5 * math.sin(t * math.pi)))
        for x in range(89 - half_w, 89 + half_w + 1):
            if abs(x - 89) >= half_w - 3:
                cv.p(x, y, fw[3] if x < 89 else wd[2])
            elif y % 4 == 0:
                cv.p(x, y, wd[1])

    # Draw each curved U-rib in crisp 3/4 top-down perspective (hollow hull interior visible!)
    for ry, hw, depth in rib_specs:
        for dx in range(-hw, hw + 1):
            norm = abs(dx) / max(1.0, float(hw))
            # U-curve rises at port/starboard tips (ry - depth*(1 -> 0)) and dips to keel atry+3
            curve_y = int(round(ry + 3 - depth * (norm ** 1.6)))
            x = 89 + dx
            # Rib thickness 3px vertically
            cv.p(x, curve_y - 1, dw[0])
            cv.p(x, curve_y, cd[6] if dx <= 0 else cd[4])
            cv.p(x, curve_y + 1, fw[3] if dx <= 0 else wd[3])
            cv.p(x, curve_y + 2, dw[1])
        # Top rib timber end-caps (port & starboard sheer line) + gunwale stringer
        cv.rect(89 - hw - 1, ry + 3 - depth - 1, 89 - hw + 1, ry + 3 - depth + 2, cd[5])
        cv.rect(89 + hw - 1, ry + 3 - depth - 1, 89 + hw + 1, ry + 3 - depth + 2, cd[4])
        # Transverse deck beam on middle ribs
        if ry in (43, 55):
            top_y = ry + 3 - depth + 2
            cv.hline(89 - hw + 1, 89 + hw - 1, top_y, cd[5])
            cv.hline(89 - hw + 1, 89 + hw - 1, top_y + 1, wd[2])

    # Rising Curved Oak Stempost / Prow at South End of Hull (x=87..91, y=62..83)
    for y in range(62, 84):
        shift = (y - 62) // 7
        cv.rect(88, y - shift, 90, y - shift + 1, dw[0])
        cv.p(88, y - shift, cd[6])
        cv.p(89, y - shift, fw[4])
    # Shipwright Wooden Scaffolding Plank & Sawhorse beside Hull (x=72..77, y=52..72)
    cv.rect(72, 52, 76, 72, dw[0])
    cv.rect(73, 53, 75, 71, cd[5])
    cv.vline(73, 53, 71, cd[6])

    # ==========================================================================
    # Left & Center Tropical Timber Boatyard Workshop (x=3..71, y=6..90)
    # ==========================================================================
    # Coral-stone foundation & timber-framed workshop walls (x=5..70, y=44..88)
    cv.rect(5, 44, 70, 88, dw[0])
    # Coral-stone plinth at bottom (y=81..88)
    fill_coral_masonry(cv, 6, 81, 69, 87, shade_bias=0, moss_y=84)
    # Upper cream coral-plaster & lower tropical cedar clapboard wall (y=45..80)
    for y in range(45, 81):
        for x in range(6, 70):
            if y < 67:
                cv.p(x, y, cr[5] if (x + y * 3) % 7 != 0 else cr[4])
            else:
                # Horizontal ship-lap cedar planks
                plank_row = (y - 67) % 4
                cv.p(x, y, dw[1] if plank_row == 0 else (cd[4] if plank_row == 1 else wd[3]))
    # Heavy vertical timber framing posts
    for px_post in (6, 29, 45, 65, 68):
        cv.rect(px_post, 44, px_post + 2, 87, dw[0])
        cv.vline(px_post + 1, 45, 86, wd[4])
    # Horizontal timber belt beam
    cv.rect(6, 65, 69, 67, dw[0])
    cv.hline(7, 68, 66, wd[4])

    # Tropical Slatted Louver Window on Left Wall (x=12..25, y=51..63)
    cv.rect(11, 50, 26, 64, dw[0])
    cv.rect(12, 51, 25, 63, ink[0])
    for ly in range(52, 63, 2):
        cv.hline(13, 18, ly, cd[5])
        cv.hline(20, 24, ly, cd[4])
    cv.vline(19, 51, 63, wd[4])
    cv.rect(10, 63, 27, 65, cd[5])  # Window sill

    # Hung Boatwright Crosscut Saw & Wooden Rudder on Middle Pillar (x=33..42, y=50..68)
    # Saw blade
    cv.rect(33, 51, 35, 63, steel[4])
    cv.vline(33, 51, 63, wh[5])
    for ty in range(52, 63, 2):
        cv.p(36, ty, steel[5])
    cv.rect(32, 49, 36, 51, fw[4])  # Saw handle
    # Hung spare wooden ship rudder
    cv.poly([(39, 51), (41, 51), (43, 64), (38, 64)], dw[0])
    cv.poly([(39, 52), (40, 52), (42, 63), (39, 63)], fw[4])
    cv.hline(39, 42, 56, steel[3])
    cv.hline(39, 42, 61, steel[3])

    # ==========================================================================
    # Open Boatyard Entrance Bay at exact dx=3 (x=48..63, y=50..91)
    # ==========================================================================
    # Heavy tarred portal posts & arched timber lintel framing x=48..63
    cv.rect(45, 47, 66, 89, dw[0])
    cv.rect(46, 48, 47, 88, wd[3])
    cv.rect(64, 48, 65, 88, wd[2])
    cv.rect(46, 47, 65, 51, wd[4])
    cv.hline(46, 65, 47, cd[5])
    # Carved wooden ship's wheel emblem centered on lintel (x=53..58, y=45..51, zero text!)
    cv.ellipse(55.5, 48, 3.5, 3.2, dw[0])
    cv.ellipse(55.5, 48, 2.5, 2.2, cd[5])
    cv.p(55, 48, yl[4])
    for wx, wy in ((55, 44), (55, 52), (51, 48), (60, 48)):
        cv.p(wx, wy, cd[6])

    # Deep Workshop Interior Cavity at dx=3 (x=48..63, y=52..86)
    cv.rect(48, 52, 63, 86, ink[0])
    cv.rect(49, 58, 62, 85, dw[1])
    # Warm pitch-forge / lantern glow & interior workbench inside bay
    cv.rect(50, 62, 55, 70, og[2])
    cv.rect(51, 64, 54, 69, og[4])
    cv.rect(52, 65, 53, 68, yl[5])
    cv.p(52, 66, wh[6])
    # Interior lumber rack & sawhorse silhouette on right side of bay
    cv.rect(57, 60, 62, 76, wd[2])
    cv.vline(58, 60, 75, cd[4])
    cv.vline(60, 61, 75, fw[3])
    # Interior wooden plank floor & entry ramp at dx=3 (x=48..63, y=79..91)
    cv.rect(48, 79, 63, 91, dw[0])
    for y in range(80, 91):
        cv.hline(48, 63, y, cd[4] if y % 3 != 0 else wd[2])
    for px_plank in (51, 55, 59):
        cv.vline(px_plank, 80, 90, wd[2])
    cv.hline(48, 63, 80, fw[4])

    # ==========================================================================
    # Broad 3/4 Red-Tile & Sun-Bleached Plank Roof + Hoist Crane (y=6..47)
    # ==========================================================================
    # Main pitched 3/4 roof silhouette (x=2..73, y=8..45, 38px deep 3/4 roof plane!)
    cv.poly([(7, 8), (68, 8), (73, 18), (73, 45), (2, 45), (2, 18)], rt[0])

    # Terracotta Spanish barrel tiles across x=4..71, y=10..43
    for y in range(10, 44):
        is_north_slope = y < 15
        for x in range(4, 72):
            col_mod = (x - 4) % 5
            row_mod = (y - 10) % 5
            if is_north_slope:
                cv.p(x, y, rt[4] if col_mod < 3 else rt[2])
                continue
            # Curved pan-and-cover terracotta roof tiles
            if row_mod == 0:
                cv.p(x, y, rt[1] if col_mod in (0, 4) else rt[2])
            elif col_mod == 0:
                cv.p(x, y, br[2])
            elif col_mod in (1, 2):
                cv.p(x, y, rt[5] if y < 26 else rt[4])
            elif col_mod == 3:
                cv.p(x, y, br[4])
            else:
                cv.p(x, y, aka[2])

    # Weathered Storm-Repaired Cedar Plank Patches on the Terracotta Roof!
    for px0, py0, pw, ph in ((11, 18, 16, 11), (32, 27, 13, 12)):
        cv.rect(px0 - 1, py0 - 1, px0 + pw, py0 + ph, dw[0])
        for y in range(py0, py0 + ph):
            prow = (y - py0) % 3
            for x in range(px0, px0 + pw):
                cv.p(x, y, wd[2] if prow == 0 else (cd[5] if prow == 1 else cd[4]))
        for nx in (px0 + 1, px0 + pw - 2):
            for ny in range(py0 + 1, py0 + ph, 3):
                cv.p(nx, ny, steel[4])

    # Terracotta Ridge Beam (x=6..69, y=8..11) & Scalloped South Eaves (y=43..45)
    cv.rect(6, 8, 69, 11, rt[0])
    cv.hline(7, 68, 9, rt[6])
    cv.hline(7, 68, 10, rt[4])
    for rx in range(8, 68, 4):
        cv.p(rx, 8, cr[5])
    for ex in range(3, 72, 5):
        cv.rect(ex, 43, ex + 2, 45, rt[4])
        cv.p(ex + 1, 44, rt[5])

    # Raised Hoist Gable Dormer over dx=3 + Projecting Timber Crane Arm to Slipway!
    # Dormer roof over entrance bay (x=46..65, y=6..24)
    cv.poly([(55, 6), (66, 15), (66, 24), (45, 24), (45, 15)], dw[0])
    cv.poly([(55, 7), (65, 15), (46, 15)], cd[5])
    cv.line(46, 15, 55, 7, cd[6])
    cv.rect(47, 16, 64, 23, wd[2])
    cv.rect(51, 17, 60, 23, ink[0])  # Open loft hatch

    # Jutting East Timber Hoist Beam & Pulley Block Reaching Toward Slipway (x=55..84, y=17..35)
    cv.rect(55, 18, 83, 21, dw[0])
    cv.hline(56, 82, 19, cd[6])
    cv.hline(56, 82, 20, wd[4])
    # Diagonal timber brace under crane arm
    cv.line(69, 28, 79, 20, dw[0], 3)
    cv.line(69, 28, 79, 20, wd[4], 1)
    # Pulley wheel, hemp hoist rope & forged iron hook over slipway (x=80..84, y=20..36)
    cv.ellipse(81, 22, 2.2, 2.2, steel[3])
    cv.vline(81, 24, 33, sw[4])
    cv.vline(82, 24, 32, sw[2])
    cv.rect(80, 33, 83, 35, steel[4])
    cv.p(80, 35, steel[5])

    # ==========================================================================
    # Foreground Boatyard Props: Heavy Iron Anchor, Rope Coils & Pitch Barrel
    # ==========================================================================
    # Forged Iron Admiralty Ship Anchor leaning on left yard (x=7..21, y=71..91)
    # Wooden anchor stock crossbar (x=8..20, y=74..76)
    cv.rect(8, 74, 20, 76, dw[0])
    cv.hline(9, 19, 75, fw[4])
    cv.p(11, 75, steel[3])
    cv.p(17, 75, steel[3])
    # Anchor ring, vertical iron shank & wide curved flukes (y=71..91)
    cv.ellipse(14, 72, 2.2, 2.0, kuro[0])
    cv.p(14, 71, steel[5])
    cv.rect(13, 74, 15, 89, kuro[0])
    cv.vline(14, 74, 88, steel[4])
    # Curved anchor arms & pointed flukes at bottom (x=7..21, y=84..91)
    cv.line(8, 85, 14, 90, kuro[0], 3)
    cv.line(20, 85, 14, 90, kuro[0], 3)
    cv.line(8, 85, 14, 89, steel[4], 1)
    cv.line(20, 85, 14, 89, steel[3], 1)
    cv.rect(7, 84, 9, 86, steel[5])   # Left fluke bill
    cv.rect(19, 84, 21, 86, steel[4]) # Right fluke bill

    # Coiled Hemp Hawser Rope #1 beside anchor (x=23..33, y=82..91)
    draw_rope_coil(cv, 28, 87, 5, 4)
    # Coiled Hemp Hawser Rope #2 beside slipway & entrance bay (x=67..77, y=83..92)
    draw_rope_coil(cv, 72, 88, 5, 4)

    # Tar/Pitch Barrel beside workshop post (x=35..43, y=76..89)
    draw_standing_oak_barrel(cv, 35, 76, 9, 13, top_visible=True)
    # Dark shiny pitch top inside open barrel
    cv.ellipse(39, 78.5, 2.6, 1.1, kuro[1])
    cv.p(38, 78, steel[4])

    out = OUT_DIR / "pi-ogv2-bld-shipwright-slipway.png"
    cv.save(out)
    return out


# ==============================================================================
# 3. pi-ogv2-cannon-broadside-battery.png (64x32, 4x2 tiles)
#    Pair of heavy bronze-and-iron naval cannons on red-painted oak wheeled
#    carriages with cannonball pyramid, ramrod & powder keg.
# ==============================================================================
def build_cannon_broadside_battery() -> Path:
    cv = Canvas(64, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    aka = R["aka"]
    yl = R["yellow"]
    og = R["orange"]
    cha = R["cha"]
    sw = R["straw"]
    wh = R["white"]

    # Ground contact shadows under battery elements
    cv.chamfer_box(3, 18, 25, 30, 3, ink[0])
    cv.chamfer_box(24, 10, 36, 30, 2, ink[0])
    cv.chamfer_box(35, 18, 62, 30, 3, ink[0])

    # Heavy Oak Gun-Deck Recoil Sleepers under both carriages (3/4 plank pads)
    for px0, px1 in ((3, 24), (35, 56)):
        cv.rect(px0, 21, px1, 29, dw[0])
        for y in range(22, 29):
            cv.hline(px0 + 1, px1 - 1, y, wd[3] if y % 3 != 0 else dw[2])
        cv.hline(px0 + 1, px1 - 1, 22, cd[4])
        # Iron deck ringbolts for breeching ropes
        cv.p(px0 + 2, 26, steel[4])
        cv.p(px1 - 2, 26, steel[4])

    def draw_naval_cannon(cx: int) -> None:
        """Heavy 3/4 bronze-and-iron naval cannon on stepped red oak wheeled carriage."""
        # 4 Oak & Iron-Rimmed Carriage Truck Wheels (rear y=8..13, front y=17..23)
        for wy in (8, 17):
            # Left wheel (NW-lit)
            cv.rect(cx - 9, wy, cx - 6, wy + 5, dw[0])
            cv.rect(cx - 8, wy + 1, cx - 7, wy + 4, fw[4])
            cv.p(cx - 8, wy + 2, yl[4])  # Brass linchpin
            # Right wheel (SE-shaded)
            cv.rect(cx + 6, wy, cx + 9, wy + 5, dw[0])
            cv.rect(cx + 7, wy + 1, cx + 8, wy + 4, wd[3])
            cv.p(cx + 7, wy + 2, yl[3])

        # Stepped Crimson-Red Painted Oak Naval Carriage Cheeks (x=cx-7..cx+7, y=5..24)
        cv.rect(cx - 7, 5, cx + 7, 24, dw[0])
        # Stepped left & right side cheek brackets (3/4 top edge visible!)
        # Left cheek
        cv.rect(cx - 6, 6, cx - 4, 23, rd[3])
        cv.vline(cx - 6, 6, 22, rd[4])
        cv.hline(cx - 6, cx - 4, 6, rd[5])
        # Right cheek
        cv.rect(cx + 4, 6, cx + 6, 23, aka[3])
        cv.vline(cx + 4, 6, 22, rd[3])
        cv.hline(cx + 4, cx + 6, 6, rd[4])
        # Carriage wooden bed & rear quoin elevation wedge
        cv.rect(cx - 3, 6, cx + 3, 22, wd[2])
        cv.hline(cx - 5, cx + 5, 22, rd[2])
        # Brass carriage bolts & iron trunnion cap-squares
        for by in (9, 15, 20):
            cv.p(cx - 5, by, yl[4] if by != 15 else steel[5])
            cv.p(cx + 5, by, yl[3] if by != 15 else steel[4])
        #Thick hemp breeching rope looping from rear cascabel to deck ringbolts
        cv.line(cx - 8, 25, cx - 4, 9, sw[4], 1)
        cv.line(cx + 8, 25, cx + 4, 9, sw[3], 1)

        # Heavy 3/4 Cast-Bronze & Forged-Iron Cannon Barrel (y=1..26)
        # Cascabel breech knob at rear (y=1..3)
        cv.rect(cx - 1, 1, cx + 1, 3, kuro[0])
        cv.rect(cx - 1, 2, cx, 3, yl[4])
        cv.p(cx - 1, 2, wh[6])
        # Horizontal iron trunnions locking into carriage cheeks at y=11..13
        cv.rect(cx - 6, 11, cx + 6, 13, kuro[0])
        cv.hline(cx - 5, cx + 5, 12, steel[4])

        # Cylindrical 3/4 Barrel Top Plane & Tapered Chase down to Flared Iron Muzzle (y=3..25)
        for y in range(3, 26):
            if y < 9:
                hw = 4  # Thick bronze breech
            elif y < 16:
                hw = 3  # Middle reinforce
            elif y < 21:
                hw = 3  # Chase
            elif y < 24:
                hw = 4  # Flared muzzle tulip swell
            else:
                hw = 3  # Muzzle face

            cv.hline(cx - hw - 1, cx + hw + 1, y, kuro[0])
            # Forged dark-iron & brass astragal reinforce rings
            if y in (4, 9, 15, 21):
                for dx in range(-hw, hw + 1):
                    if dx < -1:
                        cv.p(cx + dx, y, steel[5] if y in (9, 21) else yl[5])
                    elif dx <= 1:
                        cv.p(cx + dx, y, steel[3] if y in (9, 21) else yl[4])
                    else:
                        cv.p(cx + dx, y, steel[1] if y in (9, 21) else og[2])
            elif y < 16:
                # Gleaming cast-bronze breech & first reinforce
                for dx in range(-hw, hw + 1):
                    if dx <= -2:
                        cv.p(cx + dx, y, yl[5] if dx == -hw + 1 else yl[4])
                    elif dx in (-1, 0):
                        cv.p(cx + dx, y, yl[3] if dx == -1 else cha[6])
                    elif dx == 1:
                        cv.p(cx + dx, y, og[3])
                    else:
                        cv.p(cx + dx, y, cha[3])
            else:
                # Heavy gunmetal-iron chase & muzzle swell
                for dx in range(-hw, hw + 1):
                    if dx <= -2:
                        cv.p(cx + dx, y, steel[5])
                    elif dx in (-1, 0):
                        cv.p(cx + dx, y, steel[4] if dx == -1 else steel[3])
                    elif dx == 1:
                        cv.p(cx + dx, y, steel[2])
                    else:
                        cv.p(cx + dx, y, kuro[2])

        # Specular highlight ridge along NW top-left of barrel + touchhole vent
        cv.vline(cx - 2, 5, 8, wh[6])
        cv.vline(cx - 1, 10, 14, yl[5])
        cv.vline(cx - 1, 16, 20, wh[5])
        cv.p(cx, 6, ink[0])  # Touchhole vent

        # Unmistakable 3/4 Foreshortened Round Muzzle Face & Deep Bore (y=22..26)
        cv.ellipse(cx, 24, 3.6, 2.3, kuro[0])
        cv.ellipse(cx, 24, 2.8, 1.7, steel[3])
        cv.hline(cx - 2, cx + 1, 22, steel[5])
        cv.ellipse(cx, 24.2, 1.8, 1.1, ink[0])

    # Draw Twin Naval Cannons at cx=13 and cx=45
    draw_naval_cannon(13)
    draw_naval_cannon(45)

    # ==========================================================================
    # Center: Stave-Bound Gunpowder Keg (y=2..14) + Cannonball Pyramid (y=15..29)
    # ==========================================================================
    draw_standing_oak_barrel(cv, 25, 2, 9, 12, top_visible=True)
    # Crimson ordnance band across powder keg
    cv.hline(26, 32, 8, rd[3])
    cv.hline(26, 32, 9, rd[2])
    cv.p(27, 8, rd[4])

    # Wooden Shot-Garland Frame & 3/4 Pyramid of Dark Cast-Iron Cannonballs (x=24..35, y=15..29)
    cv.rect(24, 23, 35, 29, dw[0])
    cv.rect(25, 24, 34, 28, wd[4])
    cv.hline(25, 34, 28, wd[2])

    def draw_shot(sx: int, sy: int) -> None:
        cv.rect(sx, sy, sx + 2, sy + 2, kuro[0])
        cv.rect(sx, sy, sx + 1, sy + 1, steel[2])
        cv.p(sx, sy, steel[5])

    # Base 3x2 layer
    for bx in (25, 28, 31):
        draw_shot(bx, 24)
        draw_shot(bx, 21)
    # Middle 2x2 layer
    for bx in (26, 30):
        draw_shot(bx, 19)
        draw_shot(bx, 17)
    # Apex cannonball at top of pyramid
    draw_shot(28, 15)
    cv.p(28, 15, wh[6])

    # ==========================================================================
    # Right Flank (x=56..62, y=2..29): Long Ash-Wood Ramrod/Sponge & Linstock!
    # ==========================================================================
    # Timber tool-rest cleats
    cv.rect(56, 11, 61, 13, wd[3])
    cv.rect(56, 22, 61, 24, wd[3])
    # Wool-fleece Sponge & Iron Rammer Staff (x=57..60, y=2..29)
    cv.rect(57, 2, 60, 7, dw[0])
    cv.rect(58, 3, 59, 6, sw[5])
    cv.p(58, 3, wh[6])
    cv.p(59, 5, sw[3])
    # Long ash shaft
    cv.vline(58, 8, 25, cd[5])
    cv.vline(59, 8, 25, wd[2])
    # Heavy cylindrical iron rammer head at bottom
    cv.rect(57, 25, 60, 29, kuro[0])
    cv.rect(58, 26, 59, 28, steel[4])
    cv.p(58, 26, steel[6])

    # Lit Linstock Slow-Match Staff leaning beside ramrod (x=61..62, y=6..27)
    cv.vline(61, 8, 27, wd[4])
    cv.p(61, 7, steel[4])
    cv.p(61, 6, og[4])
    cv.p(62, 5, yl[5])  # Glowing match ember

    out = OUT_DIR / "pi-ogv2-cannon-broadside-battery.png"
    cv.save(out)
    return out


# ==============================================================================
# 4. pi-ogv2-rum-barrel-bar.png (64x32, 4x2 tiles)
#    Pirate cove outdoor plank bar resting on oak rum barrels with pewter
#    tankards, green rum bottles, brass lantern & tropical palm thatch trim.
# ==============================================================================
def build_rum_barrel_bar() -> Path:
    cv = Canvas(64, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    steel = R["steel"]
    sw = R["straw"]
    ms = R["moss"]
    fl = R["foliage"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cr = R["cream"]

    # Ground contact shadow under rum barrels & bar front
    cv.chamfer_box(3, 24, 61, 30, 3, ink[0])

    # ==========================================================================
    # Under-Counter Structure: Twin Standing Oak Rum Barrels + Center Cask Bay
    # ==========================================================================
    # Center recessed dark-wood bar front & horizontal tapped rum keg (x=17..46, y=16..28)
    cv.rect(17, 16, 46, 28, dw[0])
    for y in range(17, 28):
        for x in range(18, 46):
            cv.p(x, y, dw[2] if (x - 18) % 4 != 0 else dw[1])

    # Horizontal Tapped Oak Rum Keg cradled under center of bar (x=23..39, y=19..27)
    cv.chamfer_box(23, 19, 39, 27, 2, dw[0])
    for y in range(20, 27):
        col = cd[4] if y < 22 else (wd[4] if y < 25 else wd[2])
        cv.hline(24, 38, y, col)
    for hx in (26, 36):
        cv.vline(hx, 20, 26, steel[3])
    # Circular front barrel head & gleaming brass spigot tap (x=29..34, y=21..26)
    cv.ellipse(31, 23.5, 2.5, 2.5, wd[3])
    cv.rect(30, 23, 32, 25, yl[4])
    cv.p(31, 23, wh[6])
    cv.p(31, 26, yl[5])  # Spigot nozzle

    # Left & Right Stout Standing Oak Rum Barrels Supporting the Plank Bar!
    draw_standing_oak_barrel(cv, 4, 15, 14, 14, top_visible=False)
    draw_standing_oak_barrel(cv, 45, 15, 14, 14, top_visible=False)

    # ==========================================================================
    # Broad 3/4 Weathered Ship-Plank Bar Countertop (x=2..61, y=7..16)
    # ==========================================================================
    # 10px deep unmistakable 3/4 top plane!
    cv.poly([(4, 7), (59, 7), (61, 10), (61, 16), (2, 16), (2, 10)], dw[0])
    for y in range(8, 16):
        inset = max(0, 10 - y)
        xa, xb = 3 + inset, 60 - inset
        for x in range(xa, xb + 1):
            # 3 lengthwise weathered ship planks with caulked dark seams at y=10 & y=13
            if y in (10, 13):
                cv.p(x, y, wd[1])
            elif y == 8:
                cv.p(x, y, cd[6])
            elif y in (9, 11):
                cv.p(x, y, fw[4] if (x * 5 + y) % 9 != 0 else cd[5])
            elif y in (12, 14):
                cv.p(x, y, fw[3] if (x * 7 + y) % 11 != 0 else wd[4])
            else:
                # Front bullnose bevel at y=15
                cv.p(x, y, wd[3])
    # Iron ship-plank treenail rivets at plank ends
    for rx in (6, 57):
        for ry in (9, 12, 14):
            cv.p(rx, ry, steel[3])

    # ==========================================================================
    # Tropical Woven Palm-Frond & Straw Thatch Trim Skirt (x=2..61, y=16..21)
    # ==========================================================================
    for x in range(2, 62):
        # Jagged natural palm-thatch fringe length (2..5px below counter edge)
        fringe_len = 2 + ((x * 17 + 5) % 4)
        if 29 <= x <= 33:
            fringe_len = 2  # Keep brass spigot below clearly visible
        for dy in range(fringe_len + 1):
            y = 16 + dy
            if dy == 0:
                cv.p(x, y, sw[1] if x % 2 == 0 else ms[1])
            elif dy == fringe_len:
                cv.p(x, y, sw[1] if x % 3 != 0 else fl[1])
            else:
                # Interwoven golden thatch & tropical palm green fronds
                if (x + dy) % 5 == 0:
                    cv.p(x, y, fl[3] if dy == 1 else ms[3])
                elif (x * 3 + dy) % 4 == 0:
                    cv.p(x, y, sw[5])
                else:
                    cv.p(x, y, sw[3] if dy > 1 else sw[4])

    # ==========================================================================
    # Countertop Props: Brass Lantern, Green Rum Bottles, Pewter Tankards, Cask
    # ==========================================================================
    # 1) Glowing Brass Ship Lantern on Left End (x=6..13, y=1..12)
    # Warm golden light pool on wood plank around lantern base
    cv.ellipse(9.5, 11.5, 5.0, 2.0, cd[6])
    cv.p(9, 1, yl[4])  # Brass carry ring
    cv.rect(7, 2, 12, 4, dw[0])
    cv.hline(8, 11, 3, yl[4])
    cv.p(8, 2, yl[5])
    # Lantern glass cage & bright warm flame
    cv.rect(7, 4, 12, 9, dw[0])
    cv.rect(8, 5, 11, 8, og[4])
    cv.rect(9, 5, 10, 7, yl[5])
    cv.p(9, 6, wh[6])
    # Brass base foot
    cv.rect(6, 9, 13, 11, dw[0])
    cv.hline(7, 12, 10, yl[4])
    cv.p(7, 10, yl[5])

    # 2) Three Distinct Green Glass Rum Bottles (x=16..30, y=1..13)
    # Bottle A: Fat round-bellied demijohn rum bottle (x=16..22, y=3..12)
    cv.rect(18, 2, 20, 4, cd[4])  # Cork stopper
    cv.rect(18, 4, 20, 5, rd[3])  # Red wax seal
    cv.ellipse(19, 9, 3.2, 3.5, gr[0])
    cv.ellipse(19, 9, 2.3, 2.6, gr[3])
    cv.p(17, 8, gr[5])
    cv.p(18, 7, wh[6])
    # Blank diamond parchment label (zero letters!)
    cv.rect(18, 9, 20, 10, cr[5])

    # Bottle B: Tall square-shouldered dark emerald rum bottle (x=23..27, y=1..11)
    cv.p(25, 1, cd[5])  # Cork
    cv.rect(24, 2, 26, 4, gr[0])
    cv.p(25, 3, gr[4])
    cv.rect(23, 4, 27, 11, gr[0])
    cv.rect(24, 5, 26, 10, fl[3])
    cv.vline(24, 5, 9, gr[4])
    cv.p(24, 5, wh[6])

    # Bottle C: Squat spiced-rum bottle slightly forward (x=27..31, y=5..13)
    cv.p(29, 5, rd[4])  # Wax top
    cv.rect(27, 6, 31, 13, gr[0])
    cv.rect(28, 7, 30, 12, gr[2])
    cv.vline(28, 7, 11, gr[5])
    cv.p(28, 7, wh[6])

    # 3) Pair of Frothy Pewter Tankards + Sliced Lime (x=33..47, y=4..14)
    for tx, ty in ((34, 4), (41, 6)):
        # Curved pewter mug handle on right
        cv.rect(tx + 5, ty + 2, tx + 6, ty + 6, kuro[1])
        cv.p(tx + 5, ty + 3, steel[4])
        # Faceted cylindrical pewter body
        cv.rect(tx, ty + 1, tx + 5, ty + 7, kuro[0])
        cv.rect(tx + 1, ty + 2, tx + 4, ty + 6, steel[3])
        cv.vline(tx + 1, ty + 2, ty + 6, steel[5])
        cv.vline(tx + 2, ty + 2, ty + 6, steel[6])
        cv.vline(tx + 4, ty + 2, ty + 6, steel[2])
        # Overflowing creamy spiced-rum foam head!
        cv.rect(tx, ty, tx + 4, ty + 2, cr[5])
        cv.hline(tx + 1, tx + 3, ty, wh[6])
        cv.p(tx + 1, ty + 3, wh[5])  # Foam drip down side
    # Sliced green lime garnish on plank at x=32..34, y=12..13
    cv.rect(31, 12, 33, 13, fl[5])
    cv.p(32, 12, wh[5])

    # 4) Mini Countertop Grog Dispenser Keg on Wooden Cradle (x=48..58, y=3..12)
    cv.rect(49, 9, 57, 12, dw[0])  # Cradle legs
    cv.p(50, 11, wd[4])
    cv.p(56, 11, wd[4])
    cv.chamfer_box(48, 3, 58, 10, 2, dw[0])
    cv.rect(49, 4, 57, 6, cd[5])
    cv.rect(49, 7, 57, 9, wd[3])
    cv.vline(51, 4, 9, steel[4])
    cv.vline(55, 4, 9, steel[3])
    cv.p(48, 7, yl[5])  # Brass spigot facing left toward tankards!

    out = OUT_DIR / "pi-ogv2-rum-barrel-bar.png"
    cv.save(out)
    return out


# ==============================================================================
# 5. pi-ogv2-kraken-figurehead-altar.png (48x48, 3x3 tiles)
#    Sea-rover shrine built from a gilded siren/prow figurehead wrapped by
#    verdigris-bronze kraken tentacles, giant clam pearl & lit candles.
# ==============================================================================
def build_kraken_figurehead_altar() -> Path:
    cv = Canvas(48, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    st = R["stone"]
    fs = R["flagstone"]
    kw = R["kawara"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    tl = R["teal"]
    md = R["midori"]
    cha = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    pk = R["pink"]
    gl = R["glass"]
    wh = R["white"]

    # Ground contact shadow
    cv.chamfer_box(4, 38, 44, 46, 5, ink[0])

    # ==========================================================================
    # Stepped Sea-Stone & Coral Altar Pedestal (x=4..43, y=27..45)
    # ==========================================================================
    # Lower sea-weathered basalt plinth (x=4..43, y=38..45)
    plinth_pts = [(8, 36), (39, 36), (43, 39), (43, 43), (39, 45), (8, 45), (4, 43), (4, 39)]
    cv.poly(plinth_pts, st[0])
    cv.poly([(9, 37), (38, 37), (42, 39), (42, 42), (38, 44), (9, 44), (5, 42), (5, 39)], kw[2])
    cv.hline(9, 38, 43, md[1])  # Sea-moss tide line

    # Main Octagonal 3/4 Altar Block (x=6..41, y=27..41)
    altar_sil = [(11, 27), (36, 27), (41, 31), (41, 39), (36, 42), (11, 42), (6, 39), (6, 31)]
    cv.poly(altar_sil, st[0])
    # Clear 3/4 Horizontal Altar Top Slab (y=28..35)
    altar_top = [(12, 28), (35, 28), (40, 31), (40, 34), (35, 36), (12, 36), (7, 34), (7, 31)]
    cv.poly(altar_top, st[4])
    cv.line(12, 28, 35, 28, st[6])
    cv.line(7, 31, 12, 28, st[5])
    # Carved geometric wave border on altar top
    cv.rect(14, 30, 33, 34, fs[3])

    # Vertical Front & Beveled Side Stone Faces of Altar (y=35..41)
    cv.poly([(7, 35), (12, 37), (12, 41), (7, 38)], st[4])
    cv.poly([(35, 37), (40, 35), (40, 38), (35, 41)], kw[2])
    cv.rect(12, 37, 35, 41, st[2])
    cv.hline(12, 35, 36, st[5])
    # Damp sea-moss crevices on stone front
    for mx in (14, 15, 23, 32, 33):
        cv.p(mx, 40, md[2])
        cv.p(mx, 41, tl[1])

    # ==========================================================================
    # Rear Verdigris-Bronze Kraken Tentacles + Shipwreck Prow Stem (y=6..33)
    # ==========================================================================
    def draw_tentacle_curve(pts: list[tuple[int, int, int]], suckers_dx: int) -> None:
        """Draw thick verdigris-patinated bronze tentacle along (x, y, radius) waypoints."""
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
            for s in range(steps + 1):
                t = s / float(steps)
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                cv.ellipse(cx, cy, rad + 0.9, rad + 0.9, tl[0])
                cv.ellipse(cx, cy, rad, rad, tl[2])
                cv.ellipse(cx - 0.5, cy - 0.5, max(0.6, rad * 0.65), max(0.6, rad * 0.65), tl[4])
                if rad >= 1.8:
                    cv.p(int(round(cx + rad * 0.5)), int(round(cy + rad * 0.5)), cha[2])
        # Pale oxidized bronze suction cups along underside
        for x0, y0, r0 in pts[1:-1]:
            cv.p(x0 + suckers_dx, y0 + 1, cr[4])
            cv.p(x0 + suckers_dx, y0, yl[3])

    # Upper-Left & Upper-Right Tall Coiling Kraken Tentacles framing the Figurehead!
    draw_tentacle_curve(
        [(16, 30, 3), (10, 25, 3), (7, 18, 2), (10, 11, 2), (14, 7, 1), (12, 5, 1)],
        suckers_dx=1,
    )
    draw_tentacle_curve(
        [(31, 30, 3), (37, 25, 3), (40, 18, 2), (37, 11, 2), (33, 7, 1), (35, 5, 1)],
        suckers_dx=-1,
    )

    # Dark Curved Shipwreck Prow Timber Stem behind Figurehead (x=18..29, y=8..31)
    cv.poly([(21, 8), (26, 8), (30, 29), (17, 29)], dw[0])
    cv.poly([(22, 9), (25, 9), (28, 28), (19, 28)], wd[2])
    cv.vline(20, 12, 28, cd[3])

    # ==========================================================================
    # Gilded Siren / Prow Figurehead (x=12..35, y=2..28)
    # ==========================================================================
    # Swept-back Golden Sea-Fin / Wing Mantle behind Siren shoulders (x=12..35, y=7..17)
    left_wing = [(13, 8), (20, 11), (19, 17), (14, 14)]
    right_wing = [(34, 8), (27, 11), (28, 17), (33, 14)]
    cv.poly([(x - 1 if x < 20 else x + 1, y) for x, y in left_wing], cha[1])
    cv.poly([(x - 1 if x < 27 else x + 1, y) for x, y in right_wing], cha[1])
    cv.poly(left_wing, yl[4])
    cv.poly(right_wing, yl[3])
    cv.line(13, 8, 19, 10, wh[6])
    cv.line(28, 10, 34, 8, yl[5])
    # Wing feather ridges
    cv.line(14, 11, 19, 13, og[3])
    cv.line(28, 13, 33, 11, og[2])

    # Siren Crowned Head, Flowing Golden Hair & Sculpted 3/4 Torso (x=18..29, y=2..27)
    cv.rect(19, 2, 28, 26, cha[1])  # Warm dark bronze/umber silhouette backing
    # Golden Sea-Crown (x=20..27, y=2..5)
    cv.hline(20, 27, 4, yl[5])
    for cx_p in (20, 23, 24, 27):
        cv.p(cx_p, 2 if cx_p in (23, 24) else 3, wh[6] if cx_p <= 23 else yl[5])
    cv.p(23, 4, gl[5])  # Sea-sapphire crown gem

    # Siren Face & Flowing Golden Hair (x=19..28, y=5..12)
    cv.rect(19, 5, 28, 11, yl[3])
    cv.vline(19, 5, 11, yl[5])
    cv.rect(21, 5, 26, 9, yl[4])
    cv.rect(22, 6, 25, 8, cr[5])  # Gilded ivory-gold face
    cv.p(22, 7, og[3])
    cv.p(25, 7, og[3])

    # Sculpted Gilded Siren Bust, Clasped Hands & Tapered Fishtail Scroll (y=10..27)
    cv.poly([(19, 11), (28, 11), (29, 16), (26, 25), (21, 25), (18, 16)], og[3])
    cv.poly([(20, 11), (26, 11), (27, 16), (25, 24), (22, 24), (19, 16)], yl[4])
    # Bright NW gold highlights on shoulders, bust & coiled tail
    cv.rect(20, 11, 23, 14, yl[5])
    cv.p(21, 12, wh[6])
    cv.p(25, 12, yl[5])
    cv.vline(22, 16, 24, yl[5])
    # Bifurcated gilded siren tail fluke above clam shell (x=19..28, y=24..27)
    cv.line(22, 24, 19, 26, yl[5])
    cv.line(25, 24, 28, 26, yl[3])

    # Foreground Verdigris Tentacles Wrapping Across Prow Waist & Altar Deck!
    draw_tentacle_curve([(11, 33, 2), (16, 24, 2), (23, 20, 2), (29, 22, 1)], suckers_dx=0)
    draw_tentacle_curve([(36, 34, 2), (32, 31, 2), (29, 34, 1)], suckers_dx=-1)
    draw_tentacle_curve([(11, 34, 2), (15, 31, 2), (18, 34, 1)], suckers_dx=1)

    # ==========================================================================
    # Giant Fluted Clam Shell & Radiant Pearl at Altar Front-Center (x=17..30, y=26..37)
    # ==========================================================================
    # Upper open scalloped clam valve (x=18..29, y=26..32)
    cv.ellipse(23.5, 29.5, 6.2, 3.5, st[1])
    cv.ellipse(23.5, 29.5, 5.2, 2.7, pk[4])
    for rx in range(19, 29, 2):
        cv.p(rx, 27, kn[5])
    # Lower fluted clam bowl resting on 3/4 altar top (x=17..30, y=31..37)
    cv.ellipse(23.5, 33.8, 6.8, 3.2, st[0])
    cv.ellipse(23.5, 33.5, 5.8, 2.4, kn[4])
    for rx in (19, 21, 23, 25, 27):
        cv.p(rx, 35, wh[5])
    # Giant Luminous Iridescent Sea-Pearl (x=21..26, y=29..34)
    cv.ellipse(23.5, 31.5, 2.8, 2.6, pk[2])
    cv.ellipse(23.5, 31.5, 2.2, 2.0, wh[5])
    cv.p(22, 30, wh[6])
    cv.p(23, 30, wh[6])
    cv.p(24, 32, gl[6])
    cv.p(25, 32, pk[5])

    # ==========================================================================
    # Clusters of Lit Ritual Wax Candles on Left & Right Altar Corners
    # ==========================================================================
    candle_specs = [
        (8, 27, 6), (11, 29, 5), (6, 30, 4),
        (37, 27, 6), (34, 29, 5), (39, 30, 4),
    ]
    for cx_c, cy_top, ch_h in candle_specs:
        # Wax body
        cv.rect(cx_c, cy_top, cx_c + 2, cy_top + ch_h, st[1])
        cv.vline(cx_c, cy_top, cy_top + ch_h - 1, cr[6])
        cv.vline(cx_c + 1, cy_top, cy_top + ch_h - 1, cr[4])
        # Dripping tallow wax down front of stone altar
        if cy_top + ch_h >= 34:
            cv.vline(cx_c, 35, 38, cr[5])
        # Bright warm flame above wick
        cv.p(cx_c + 1, cy_top - 3, og[4])
        cv.rect(cx_c, cy_top - 2, cx_c + 1, cy_top - 1, yl[5])
        cv.p(cx_c + 1, cy_top - 1, wh[6])

    out = OUT_DIR / "pi-ogv2-kraken-figurehead-altar.png"
    cv.save(out)
    return out


# ==============================================================================
# 6. pi-ogv2-jolly-treasure-hoard.png (48x32, 3x2 tiles)
#    Open iron-bound oak pirate treasure chest overflowing onto gold doubloon
#    piles with ruby goblets, emerald necklace, crown & brass spyglass.
# ==============================================================================
def build_jolly_treasure_hoard() -> Path:
    cv = Canvas(48, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    steel = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    gr = R["green"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    wh = R["white"]

    # Ground contact shadow beneath sprawling treasure hoard
    cv.chamfer_box(2, 20, 46, 30, 4, ink[0])

    # ==========================================================================
    # Sprawling 3/4 Gold Doubloon Mound Base (x=2..45, y=15..29)
    # ==========================================================================
    # Overlapping mound ellipses forming natural 3/4 booty topography
    for mcx, mcy, mrx, mry in ((12, 23, 10, 6), (24, 24, 13, 6), (36, 23, 9, 6)):
        cv.ellipse(mcx, mcy, mrx + 0.8, mry + 0.8, yl[0])
        cv.ellipse(mcx, mcy, mrx, mry, og[2])
        cv.ellipse(mcx - 0.6, mcy - 0.8, mrx * 0.85, mry * 0.80, yl[3])

    # Crisp Individual Gold Doubloon Discs & Gleaming Coin Stacks across the Mound!
    for y in range(16, 29):
        for x in range(3, 45):
            if cv.px[y][x][3] == 0 or cv.px[y][x] == ink[0] or cv.px[y][x] == yl[0]:
                continue
            coin_hash = (x * 19 + y * 37) % 9
            if (x + (y % 2) * 2) % 4 == 0 and y % 2 == 0:
                # 2px coin highlight disc
                cv.p(x, y, yl[5] if coin_hash < 5 else wh[6])
                if x + 1 < 45 and cv.px[y][x + 1][3] == 255:
                    cv.p(x + 1, y, yl[4])
            elif coin_hash == 0:
                cv.p(x, y, og[1])
            elif coin_hash in (1, 2):
                cv.p(x, y, yl[4])
            elif coin_hash == 3:
                cv.p(x, y, og[3])

    # Neat Stacked Gold Coin Columns in foreground (x=19..21 & x=33..35)
    for sx, sy0, sh in ((20, 23, 6), (33, 21, 6)):
        cv.rect(sx - 1, sy0, sx + 2, sy0 + sh, yl[0])
        for cy in range(sy0 + 1, sy0 + sh):
            cv.p(sx, cy, yl[5] if cy % 2 == 1 else og[3])
            cv.p(sx + 1, cy, yl[3] if cy % 2 == 1 else og[2])
        cv.hline(sx, sx + 1, sy0, wh[6])

    # ==========================================================================
    # Open Iron-Bound Curved-Lid Oak Pirate Treasure Chest (x=11..35, y=1..23)
    # ==========================================================================
    # 1) Raised Tilted-Back Curved Barrel Lid (x=11..34, y=1..11)
    lid_pts = [(14, 1), (32, 1), (35, 5), (35, 11), (11, 11), (11, 5)]
    cv.poly(lid_pts, dw[0])
    # Curved oak exterior slats & iron bands visible along top arch (y=2..6)
    cv.poly([(15, 2), (31, 2), (34, 5), (12, 5)], wd[4])
    cv.hline(15, 31, 2, cd[5])
    for ix in (14, 23, 32):
        cv.rect(ix, 2, ix + 1, 10, steel[3])
        cv.p(ix, 2, steel[5])
    # Deep crimson velvet inner lid cavity (x=13..33, y=5..10)
    cv.rect(13, 5, 33, 10, mp[1])
    cv.rect(14, 6, 32, 9, rd[2])
    cv.hline(14, 32, 5, steel[2])  # Inner lid iron rim

    # 2) Overflowing Chest Interior Gold, Rubies, Sapphires & Pearls (x=13..33, y=8..14)
    cv.ellipse(23, 11.5, 10.5, 3.5, og[2])
    cv.ellipse(23, 11.2, 9.5, 2.8, yl[4])
    for gx, gy, gcol in (
        (15, 11, yl[5]), (17, 10, wh[6]), (19, 11, rd[4]), (20, 10, pk[5]),
        (22, 9, yl[5]), (23, 10, wh[6]), (25, 11, bl[4]), (26, 10, gl[6]),
        (28, 10, yl[5]), (30, 11, gr[4]), (31, 10, wh[6]),
    ):
        cv.p(gx, gy, gcol)

    # 3) Oak Chest Lower Box with Iron Corner Straps & Golden Keyhole Plate (x=11..35, y=12..23)
    cv.rect(11, 12, 35, 23, dw[0])
    # Slight 3/4 left side panel (x=12..15) + wide front face (x=16..34)
    for y in range(13, 23):
        plank_seam = y in (16, 19)
        for x in range(12, 16):
            cv.p(x, y, dw[1] if plank_seam else wd[4])
        for x in range(16, 35):
            cv.p(x, y, dw[1] if plank_seam else (wd[3] if x < 26 else wd[2]))
    # Heavy forged iron rim, corner brackets & vertical iron straps
    cv.hline(12, 34, 12, steel[4])
    for ix in (12, 16, 33, 34):
        cv.vline(ix, 12, 22, steel[3] if ix < 30 else steel[2])
    for rx, ry in ((13, 14), (13, 21), (17, 14), (17, 21), (32, 14), (32, 21)):
        cv.p(rx, ry, steel[5])
    # Left side iron carry handle ring
    cv.rect(10, 16, 11, 19, kuro[1])
    cv.p(10, 17, steel[4])

    # Ornate Gold Keyhole Escutcheon Lockplate on Chest Front (x=22..26, y=14..20)
    cv.rect(22, 14, 26, 20, dw[0])
    cv.rect(23, 15, 25, 19, yl[4])
    cv.p(23, 15, wh[6])
    cv.vline(24, 16, 18, ink[0])  # Keyhole

    # ==========================================================================
    # Signature Hero Relics: Crown, Draped Emerald Necklace, Ruby Goblets, Spyglass
    # ==========================================================================
    # 1) Jeweled Gold Royal Crown on Left Coin Mound (x=3..12, y=13..22)
    cv.rect(3, 15, 12, 22, dw[0])
    # Crimson velvet inner cap
    cv.rect(4, 15, 11, 19, rd[2])
    cv.p(6, 16, rd[3])
    # 3-pointed golden crown circlet & peaks
    cv.rect(4, 18, 11, 21, yl[4])
    cv.hline(4, 11, 21, og[3])
    for px_peak, py_tip in ((4, 13), (7, 12), (8, 12), (11, 13)):
        cv.vline(px_peak, py_tip, 18, yl[5] if px_peak <= 8 else yl[3])
        cv.p(px_peak, py_tip, wh[6] if px_peak in (4, 7) else yl[5])
    # Jewels set into crown band
    cv.p(5, 19, bl[4])
    cv.p(7, 19, rd[4])
    cv.p(8, 19, pk[5])
    cv.p(10, 19, gr[4])

    # 2) Draped Emerald Necklace Spilling Over Right-Front Chest Lip! (x=26..33, y=11..25)
    chain_pts = [(26, 11), (27, 13), (28, 15), (27, 18), (28, 21), (30, 22), (32, 20), (31, 16), (30, 12)]
    for cx_n, cy_n in chain_pts:
        cv.p(cx_n, cy_n, yl[5])
        cv.p(cx_n + 1, cy_n, og[2])
    # Large faceted Emerald Pendant + side emerald cabochons
    cv.rect(28, 21, 31, 25, gr[0])
    cv.rect(29, 22, 30, 24, gr[4])
    cv.p(29, 22, wh[6])
    cv.p(30, 23, tl[5])
    cv.rect(26, 18, 27, 19, gr[4])
    cv.rect(31, 18, 32, 19, gr[3])

    # 3) Two Ruby-Studded Gold Goblets / Chalices
    # Upright Chalice on Right Mound (x=36..43, y=10..20)
    cv.poly([(36, 11), (43, 11), (42, 16), (37, 16)], dw[0])
    cv.poly([(37, 11), (42, 11), (41, 15), (38, 15)], yl[4])
    cv.vline(37, 11, 14, yl[5])
    cv.hline(38, 41, 11, mp[1])  # 3/4 dark wine interior rim
    cv.hline(37, 42, 10, yl[5])
    cv.p(37, 10, wh[6])
    # Ruby cabochon on chalice bowl + stem & base
    cv.rect(39, 13, 40, 14, rd[4])
    cv.p(39, 13, pk[5])
    cv.rect(39, 16, 40, 18, yl[4])
    cv.rect(37, 18, 42, 20, dw[0])
    cv.hline(38, 41, 19, yl[4])

    # Second Tilted Gold Goblet at Front-Left (x=11..18, y=22..28)
    cv.poly([(11, 23), (16, 22), (17, 26), (12, 27)], dw[0])
    cv.poly([(12, 23), (15, 23), (16, 25), (13, 26)], yl[4])
    cv.p(12, 23, wh[6])
    cv.p(14, 24, rd[4])  # Ruby
    cv.line(16, 25, 18, 27, yl[4])
    cv.vline(18, 26, 28, yl[5])

    # 4) Extended 3-Draw Brass & Mahogany Pirate Spyglass (x=25..45, y=23..29)
    # Angled sleekly across front-right coins from eyepiece (25, 28) to cyan glass lens (44, 24)
    cv.line(25, 28, 44, 24, dw[0], 4)
    # Mahogany leather-wrapped main barrel (x=35..43, y=24..26)
    cv.line(35, 26, 42, 24, wd[3], 2)
    cv.line(35, 25, 42, 24, cd[5], 1)
    # Stepped telescoping brass draw-tubes & eyepiece (x=25..35, y=26..28)
    cv.line(29, 27, 35, 26, yl[4], 2)
    cv.line(25, 28, 29, 27, yl[5], 1)
    cv.p(25, 28, wh[6])
    # Brass objective bezel & gleaming cyan glass lens at x=42..45, y=23..26!
    cv.rect(42, 23, 45, 26, dw[0])
    cv.vline(42, 23, 26, yl[5])
    cv.rect(43, 24, 44, 25, gl[5])
    cv.p(43, 24, wh[6])

    out = OUT_DIR / "pi-ogv2-jolly-treasure-hoard.png"
    cv.save(out)
    return out


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_governor_fort,
        build_shipwright_slipway,
        build_cannon_broadside_battery,
        build_rum_barrel_bar,
        build_kraken_figurehead_altar,
        build_jolly_treasure_hoard,
    ]
    all_ok = True
    for fn in builders:
        path = fn()
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {path.name} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
