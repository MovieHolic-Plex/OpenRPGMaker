#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c11_b01 — 경찰서 민원실·형사과·수사본부 10종 (fable-city.json 100% locked).

Strict Form-Class Physical-Depth 3/4 Orthographic Rules:
- Class A (evidence-locker, weapon-armory-cab, radio-charger-rk, police-locker-rm, breathalyzer-st):
  Strictly vertical left/right outer silhouettes, 6-7px parallel rectangular top deck,
  unbroken 1px bright front lip, 1-2px eave shadow, zero protruding side faces or trapezoids.
- Class B (police-front-desk, detective-desk, cork-case-board, wanted-poster-brd, radio-dispatch-ds):
  7-8px deep 3/4 desk/counter slabs paired with physically slim 1-2px LCD monitors, glass barriers,
  and wall-mounted bulletin/corkboard frames (zero 5px brick foreheads on slim panels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    """Exact palette-locked pixel canvas (binary alpha only: 0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def save(self, name: str) -> Path:
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c11-police-front-desk (4x2 = 64x32, Class B)
# Authoritative navy-and-oak police station reception counter with gold badge
# emblem, slim dual monitors, and glass barrier
# ---------------------------------------------------------------------------
def make_police_front_desk() -> Path:
    c = Canvas(64, 32)
    nv, bl, cd, wd, st, gl, yl, wh, cw, kr = (
        P["navy"], P["blue"], P["cedar"], P["wood"], P["steel"],
        P["glass"], P["yellow"], P["white"], P["coolwhite"], P["kuro"],
    )

    # Opaque ground contact shadow
    c.rect(3, 30, 62, 31, P["asphalt"][0])
    c.set(2, 30, P["pavement"][0])

    # Main counter block x=2..61 (strictly vertical left/right walls)
    # 7px deep 3/4 oak counter deck (y=9..15)
    c.rect(2, 9, 61, 15, cd[4])
    c.hline(2, 61, 9, wd[2])         # back oak edge
    c.hline(3, 59, 10, cd[5])        # warm top-left lit band
    c.hline(3, 38, 11, cd[5])
    for gx, gy in [(8, 13), (18, 14), (36, 13), (49, 14)]:
        c.hline(gx, gx + 4, gy, cd[3])
    # Bullnose oak front lip (y=15) + dark oak under-bevel (y=16)
    c.hline(2, 61, 15, cd[6])
    c.set(61, 15, cd[4])
    c.hline(2, 61, 16, wd[2])
    c.vline(2, 9, 16, wd[1])
    c.vline(61, 9, 16, wd[1])

    # Slim Dual Monitors behind glass barrier (Class B: 1-2px slim bezels!)
    for mx in (10, 43):
        c.rect(mx + 4, 10, mx + 6, 11, st[3])
        c.hline(mx + 3, mx + 7, 11, kr[2])
        c.rect(mx, 4, mx + 10, 9, kr[2])
        c.hline(mx, mx + 10, 4, kr[4])      # 1px slim top bezel
        c.box_outline(mx, 4, mx + 10, 9, kr[1])
        c.rect(mx + 2, 6, mx + 8, 8, kr[3])
        c.set(mx + 5, 7, bl[4])

    # Sleek Architectural Security Glass Barrier (x=5..58, y=2..12 — smooth, non-noisy!)
    c.hline(5, 58, 2, st[5])         # 1px slim top aluminum rail
    c.hline(5, 32, 2, st[6])
    c.set(5, 2, st[3])
    c.set(58, 2, st[3])

    for x0, x1, y1 in [(6, 23, 11), (25, 38, 7), (40, 57, 11)]:
        for yy in range(3, y1 + 1):
            for xx in range(x0, x1 + 1):
                # Clean smooth glass tint (no 1px checker noise!)
                if (10 <= xx <= 20 or 43 <= xx <= 53) and 4 <= yy <= 9:
                    base = gl[2] if yy > 4 else gl[4]
                elif yy < 9:
                    base = gl[5] if yy <= 5 else gl[4]
                else:
                    base = cw[3]     # warm oak seen smoothly through lower glass
                c.set(xx, yy, base)
        # Crisp diagonal glass specular reflection lines
        c.line(x0 + 2, 4, x0 + 6, min(8, y1), gl[6])
        c.line(x0 + 3, 4, x0 + 7, min(8, y1), cw[5])
        if y1 >= 11:
            c.line(x1 - 5, 7, x1 - 2, 10, gl[6])
            c.hline(x0, x1, 12, st[4])       # slim bottom aluminum glass channel

    # Vertical steel glass mullions (1px slim)
    for vx in (5, 24, 39, 58):
        c.vline(vx, 2, 12, st[4])
        c.set(vx, 12, st[2])
    # Center speak-through voice holes (y=5..6) & pass-through arch rail (y=8)
    c.hline(25, 38, 8, st[5])
    for sx in (29, 31, 33, 35):
        c.set(sx, 5, gl[2])
    # Citizen pass-through counter items: sign-in ledger + pen + service bell
    c.rect(27, 11, 33, 14, wh[6])
    c.hline(27, 33, 11, nv[2])
    c.hline(28, 32, 12, cw[2])
    c.hline(28, 31, 13, cw[2])
    c.line(35, 12, 36, 13, nv[1])
    c.rect(21, 13, 22, 14, yl[4])
    c.set(21, 13, yl[5])

    # Front Authoritative Police Facade (y=17..29)
    c.rect(2, 17, 61, 28, nv[2])
    c.hline(2, 61, 17, nv[0])        # 1px eave shadow under counter lip
    c.vline(2, 17, 29, nv[0])
    c.vline(61, 17, 29, nv[0])

    # Police livery horizontal gold + sky-blue trim bands (y=18..19)
    c.hline(5, 58, 18, yl[4])
    c.hline(40, 58, 18, yl[3])
    c.hline(5, 58, 19, bl[4])
    c.hline(40, 58, 19, bl[3])

    # Recessed side navy wainscoting panels
    for px0, px1 in [(6, 20), (43, 57)]:
        c.rect(px0, 21, px1, 27, nv[1])
        c.rect(px0 + 1, 22, px1 - 1, 26, nv[2])
        c.hline(px0 + 1, px1 - 1, 22, nv[3])
        c.vline(px0 + 1, 22, 26, nv[3])

    # Warm oak vertical pilasters framing the 3 bays
    for wx in (3, 22, 40, 59):
        c.vline(wx, 17, 28, cd[4])
        c.vline(wx + 1, 17, 28, cd[2])
        c.set(wx, 17, wd[1])
        c.set(wx + 1, 17, wd[1])

    # Center bay navy field (x=24..39, y=18..28) + Heraldic Gold Police Shield Emblem
    c.rect(24, 18, 39, 28, nv[1])
    c.rect(25, 19, 38, 27, nv[2])
    c.hline(25, 38, 19, nv[3])
    # Symmetrical 8px-wide Gold Police Eagle-Shield Crest (x=28..35, y=19..27)
    c.hline(30, 33, 19, yl[5])       # eagle crown
    c.hline(28, 35, 20, yl[4])       # spread wings
    c.set(28, 20, yl[5]); c.set(35, 20, yl[5])
    c.rect(29, 21, 34, 25, yl[3])    # gold shield body
    c.rect(30, 21, 33, 24, yl[4])
    c.hline(30, 33, 26, yl[3])
    c.hline(31, 32, 27, yl[2])       # shield point
    # Blue enamel center + bright gold star
    c.rect(30, 22, 33, 24, bl[2])
    c.hline(31, 32, 23, yl[5])
    c.set(31, 22, yl[4]); c.set(32, 24, yl[4])
    # Flanking gold bar accents
    c.hline(26, 27, 23, yl[4])
    c.hline(36, 37, 23, yl[3])

    # Dark steel recessed toe-kick (y=29)
    c.hline(2, 61, 29, kr[1])
    c.hline(4, 25, 29, kr[2])

    return c.save("mo2k-c11-police-front-desk")


# ---------------------------------------------------------------------------
# 2. mo2k-c11-detective-desk (3x2 = 48x32, Class B)
# Busy detective desk piled with manila case files, slim monitor, coffee mug,
# evidence bags, and metal desk lamp
# ---------------------------------------------------------------------------
def make_detective_desk() -> Path:
    c = Canvas(48, 32)
    cd, wd, st, kw, kr, cr, sw, rd, yl, bl, gl, gr, wh, cw = (
        P["cedar"], P["wood"], P["steel"], P["kawara"], P["kuro"],
        P["cream"], P["straw"], P["red"], P["yellow"], P["blue"],
        P["glass"], P["green"], P["white"], P["coolwhite"],
    )

    # Ground contact shadow
    c.rect(3, 30, 45, 31, P["asphalt"][0])

    # Lower structure (x=2..45, y=17..29 — strictly vertical outer edges!)
    c.rect(2, 17, 5, 29, kw[2])
    c.vline(2, 17, 29, kw[0])
    c.vline(3, 18, 28, kw[4])
    c.hline(2, 5, 29, st[5])

    # Knee-well dark recess (x=6..27, y=17..28) + wastebasket
    c.rect(6, 17, 27, 25, kr[0])
    c.rect(6, 18, 27, 24, kr[1])
    c.hline(6, 27, 25, kw[0])
    c.rect(8, 22, 14, 29, st[2])
    c.vline(8, 22, 29, st[0])
    c.vline(9, 22, 28, st[3])
    c.vline(14, 22, 29, st[0])
    c.hline(8, 14, 21, st[4])
    c.rect(9, 20, 11, 21, wh[5])
    c.set(12, 20, cr[4])

    # Right 3-drawer steel pedestal cabinet (x=28..45, y=17..29)
    c.rect(28, 17, 45, 29, kw[2])
    c.vline(28, 17, 29, kw[0])
    c.vline(45, 17, 29, kw[0])
    c.hline(28, 45, 29, kw[1])
    for dy0, dy1 in [(18, 20), (22, 24), (26, 28)]:
        c.rect(29, dy0, 44, dy1, kw[3])
        c.hline(29, 44, dy0, kw[4])
        c.hline(29, 44, dy1 + 1 if dy1 < 28 else 28, kw[1])
        c.hline(35, 38, dy0 + 1, st[6])
    c.set(43, 18, st[1])
    c.rect(30, 18, 32, 20, yl[4])
    c.set(30, 18, yl[5])

    # 8px Deep 3/4 Oak Desktop Slab (x=2..45, y=8..15) + lip y=16
    c.rect(2, 8, 45, 15, cd[3])
    c.hline(2, 45, 8, wd[1])
    c.rect(3, 9, 44, 14, cd[4])
    c.hline(3, 35, 9, cd[5])
    # Warm lamp light pool on left-center desk surface
    c.rect(7, 10, 16, 14, cd[5])
    c.rect(8, 11, 13, 13, cd[6])
    # Front oak bullnose lip (y=15) + dark apron (y=16) + eave shadow (y=17)
    c.hline(2, 45, 15, cd[5])
    c.hline(3, 28, 15, cd[6])
    c.hline(2, 45, 16, wd[2])
    c.hline(2, 45, 17, kr[0])
    c.vline(2, 8, 16, wd[0])
    c.vline(45, 8, 16, wd[0])

    # Props on Desk:
    # A) Metal/Emerald Articulated Detective Desk Lamp (x=4..10, y=3..12)
    c.rect(4, 11, 7, 12, st[4])      # brushed metal weighted base
    c.set(5, 11, st[6])
    c.line(5, 10, 4, 6, st[4])       # lower metal arm
    c.line(4, 6, 6, 4, st[5])        # upper angled arm
    c.rect(6, 3, 10, 5, gr[2])       # classic green metal banker/detective hood
    c.hline(6, 9, 3, gr[4])
    c.hline(6, 10, 5, gr[3])
    c.hline(7, 9, 6, cr[6])          # warm bulb glow

    # B) Crisp Stepped Pile of Manila Case Files & Open Dossier (x=11..22, y=6..14)
    # Lower thick case file stack (3 stepped folder spines, no heavy box outline!)
    c.hline(11, 19, 13, cr[2])
    c.hline(11, 19, 12, wh[5])       # paper sheets sandwiched inside folder
    c.rect(11, 9, 19, 11, cr[4])
    c.hline(11, 18, 9, cr[5])
    c.rect(12, 6, 20, 8, sw[4])      # upper manila dossier
    c.hline(12, 17, 6, cr[5])
    c.rect(18, 5, 20, 6, rd[3])      # red "URGENT" file tab
    c.hline(13, 16, 7, rd[2])        # red confidential stamp line
    c.hline(12, 20, 8, cr[2])        # folder crease shadow
    # Open crime-scene polaroid & typed report resting in front (x=17..22, y=10..14)
    c.rect(17, 10, 21, 14, wh[6])
    c.hline(17, 21, 14, cw[3])
    c.rect(18, 11, 20, 12, kw[2])    # mini photo on dossier
    c.set(19, 11, rd[3])

    # C) Slim 1-2px Bezel Police Monitor + Keyboard (x=23..35, y=2..14)
    c.rect(28, 10, 30, 11, st[3])
    c.rect(23, 12, 34, 14, kr[2])
    c.hline(24, 33, 13, kr[4])
    c.rect(23, 2, 35, 9, kr[1])
    c.hline(23, 35, 2, kr[3])        # 1px slim top bezel
    c.rect(24, 3, 34, 8, bl[1])
    c.hline(24, 34, 3, bl[3])
    c.rect(25, 5, 27, 7, cw[5])      # database mugshot box
    c.set(26, 6, kr[2])
    c.hline(29, 33, 5, gl[5])
    c.hline(29, 32, 6, cw[4])
    c.hline(29, 33, 7, yl[4])

    # D) Coffee Mug & Forensic Zip-Top Evidence Bag (x=36..43, y=7..14)
    c.rect(39, 7, 43, 11, gl[5])
    c.hline(39, 43, 7, rd[3])
    c.hline(39, 43, 8, yl[4])
    c.rect(40, 9, 42, 10, gl[6])
    c.rect(40, 10, 41, 10, kr[2])
    c.rect(36, 10, 38, 14, wh[5])
    c.vline(36, 10, 14, wh[6])
    c.vline(38, 11, 14, cw[2])
    c.set(39, 11, wh[4])
    c.set(39, 12, wh[4])
    c.set(37, 10, wd[1])

    return c.save("mo2k-c11-detective-desk")


# ---------------------------------------------------------------------------
# 3. mo2k-c11-cork-case-board (3x2 = 48x32, Class B)
# Classic detective investigation corkboard pinned with suspect photos,
# city street map, sticky notes, and red yarn threads
# ---------------------------------------------------------------------------
def make_cork_case_board() -> Path:
    c = Canvas(48, 32)
    cd, fw, wd, st, wh, cw, cr, rd, yl, bl, gl, pk, kw, kr, gr, nv = (
        P["cedar"], P["floorwood"], P["wood"], P["steel"], P["white"],
        P["coolwhite"], P["cream"], P["red"], P["yellow"], P["blue"],
        P["glass"], P["pink"], P["kawara"], P["kuro"], P["green"], P["navy"],
    )

    # Wall drop-shadow below frame
    c.hline(3, 45, 29, P["pavement"][0])
    c.hline(4, 45, 30, P["asphalt"][0])
    c.vline(46, 4, 29, P["pavement"][0])

    # Class B Slim Wall-Mounted Oak Frame (x=2..45, y=2..28 — 2px slim top rail!)
    c.rect(2, 2, 45, 28, wd[1])
    c.hline(3, 44, 2, cd[5])
    c.hline(3, 44, 3, cd[3])
    c.vline(2, 2, 28, wd[1])
    c.vline(3, 3, 27, cd[4])
    c.vline(44, 3, 27, cd[2])
    c.vline(45, 2, 28, wd[0])

    # Corkboard interior (x=4..43, y=4..26)
    c.rect(4, 4, 43, 26, fw[3])
    c.hline(4, 43, 4, fw[1])
    c.vline(4, 4, 26, fw[2])
    for fx, fy, col in [
        (7, 6, fw[2]), (14, 5, cd[4]), (25, 8, fw[2]), (40, 5, cd[4]),
        (17, 17, fw[2]), (33, 24, cd[4]), (41, 24, fw[2]), (14, 24, cd[4]),
    ]:
        c.hline(fx, fx + 1, fy, col)

    # Bottom marker/pin tray ledge (y=27..28)
    c.hline(2, 45, 27, st[5])
    c.hline(2, 45, 28, st[2])
    c.hline(8, 12, 26, rd[3])
    c.hline(15, 19, 26, bl[3])
    c.rect(35, 25, 38, 26, yl[4])

    # 1) Top Case Header Strip ("CASE #112", x=17..30, y=5..7)
    c.rect(17, 5, 30, 7, wh[6])
    c.hline(17, 30, 7, cw[3])
    for tx in (19, 20, 22, 24, 27, 28):
        c.set(tx, 6, kr[1])

    # 2) Folded City Street Map on Left (x=5..15, y=8..19)
    c.rect(5, 8, 15, 19, cr[5])
    c.vline(10, 8, 19, cr[4])
    c.rect(6, 9, 8, 12, gr[5])
    c.line(6, 17, 14, 9, gl[4])
    c.hline(6, 14, 13, P["stone"][3])
    c.vline(9, 9, 18, P["stone"][3])
    c.vline(13, 9, 18, P["stone"][3])
    c.box_outline(11, 12, 13, 14, rd[3])

    # 3) Prime Suspect Polaroid in Center (x=20..27, y=9..17)
    c.rect(20, 9, 27, 17, wh[6])
    c.hline(20, 27, 17, cw[2])
    c.rect(21, 10, 26, 15, kw[2])
    c.rect(23, 11, 24, 12, kr[1])    # crisp unobstructed suspect head!
    c.rect(22, 13, 25, 15, nv[1])    # shoulders
    c.hline(22, 25, 16, rd[3])       # red suspect ID underline

    # 4) Two Accomplice Mugshots on Right
    c.rect(33, 6, 39, 13, wh[6])
    c.rect(34, 7, 38, 11, kw[3])
    c.rect(35, 8, 37, 9, kr[1])
    c.rect(34, 10, 38, 11, kr[1])
    c.line(34, 7, 38, 11, rd[3])     # eliminated red X
    c.line(38, 7, 34, 11, rd[3])

    c.rect(35, 15, 41, 22, wh[6])
    c.rect(36, 16, 40, 20, bl[2])
    c.rect(37, 17, 39, 18, kr[1])
    c.rect(36, 19, 40, 20, nv[1])

    # 5) Sticky Notes (positioned cleanly below/around yarn network)
    c.rect(17, 20, 21, 24, yl[4])
    c.hline(17, 21, 20, yl[5])
    c.hline(18, 20, 22, yl[1])

    c.rect(27, 20, 32, 24, yl[4])
    c.hline(27, 32, 20, yl[5])
    c.hline(28, 31, 22, rd[3])

    c.rect(7, 21, 11, 25, pk[4])
    c.hline(7, 11, 21, pk[5])
    c.hline(8, 10, 23, pk[1])

    # 6) Red Yarn Web routed cleanly from card corners/pins so prime suspect face stays 100% sharp!
    yarn_links = [
        ((12, 13), (20, 12)),   # map crime scene -> left pin of prime suspect
        ((23, 7), (23, 9)),     # header banner -> top pin of prime suspect
        ((27, 10), (33, 9)),    # right pin of prime suspect -> upper-right mugshot
        ((27, 15), (35, 17)),   # lower-right pin of prime suspect -> lower-right mugshot
        ((21, 17), (19, 20)),   # bottom of prime suspect -> left yellow note
        ((26, 17), (29, 20)),   # bottom of prime suspect -> right yellow note
        ((12, 13), (9, 21)),    # map -> pink witness note
        ((29, 20), (35, 17)),   # right yellow note -> lower-right suspect
    ]
    for (x0, y0), (x1, y1) in yarn_links:
        c.line(x0, y0, x1, y1, rd[3])

    for px, py, col in [
        (12, 13, rd[4]), (23, 9, yl[5]), (20, 12, rd[4]), (27, 10, rd[4]),
        (27, 15, rd[4]), (33, 9, rd[4]), (35, 17, yl[5]),
        (19, 20, bl[4]), (29, 20, rd[4]), (9, 21, rd[4]),
    ]:
        c.set(px, py, col)

    return c.save("mo2k-c11-cork-case-board")


# ---------------------------------------------------------------------------
# 4. mo2k-c11-wanted-poster-brd (2x2 = 32x32, Class B)
# Glass-fronted police lobby bulletin board displaying numbered wanted-suspect
# posters and safety flyers
# ---------------------------------------------------------------------------
def make_wanted_poster_brd() -> Path:
    c = Canvas(32, 32)
    nv, bl, st, wh, cw, rd, yl, gr, gl, kw, kr = (
        P["navy"], P["blue"], P["steel"], P["white"], P["coolwhite"],
        P["red"], P["yellow"], P["green"], P["glass"], P["kawara"], P["kuro"],
    )

    # Wall drop shadow
    c.hline(3, 29, 29, P["pavement"][0])
    c.hline(4, 29, 30, P["asphalt"][0])
    c.vline(30, 4, 29, P["pavement"][0])

    # Class B Slim Wall Display Case (x=2..29, y=2..28 — 2px slim top steel hood)
    c.rect(2, 2, 29, 28, nv[0])
    c.hline(2, 29, 2, st[5])
    c.hline(2, 29, 3, nv[3])
    c.vline(3, 4, 27, nv[3])
    c.vline(28, 4, 27, nv[2])
    c.hline(3, 28, 27, st[4])
    c.hline(2, 29, 28, nv[1])
    c.set(28, 16, st[6])

    # Official Police Navy Header Band (x=3..28, y=4..7)
    c.rect(3, 4, 28, 7, nv[2])
    c.hline(3, 28, 7, yl[3])
    # Gold police star badge on left (x=5..6, y=5..6)
    c.rect(5, 5, 6, 6, yl[4])
    c.set(5, 5, yl[5])
    # Clean grouped pixel typography: "WANTED" block + "112" yellow tag
    c.rect(9, 5, 11, 6, wh[6]); c.set(10, 5, nv[2])   # 'W'
    c.hline(13, 14, 5, wh[6]); c.hline(13, 14, 6, cw[4])
    c.hline(16, 18, 5, wh[6]); c.set(17, 6, wh[6])    # 'T'
    c.hline(20, 21, 5, wh[6]); c.hline(20, 21, 6, cw[4])
    c.rect(24, 5, 26, 6, yl[4]); c.set(25, 5, yl[5])  # '112' badge

    # Dark felt backing inside glass case (x=4..27, y=8..26)
    c.rect(4, 8, 27, 26, kr[1])
    c.hline(4, 27, 8, nv[0])

    # 4 Numbered Wanted-Suspect Posters (2x2 grid on left/center)
    posters = [
        (5, 9, rd[3], kw[2]),
        (13, 9, rd[3], bl[2]),
        (5, 18, P["orange"][3], kw[3]),
        (13, 18, rd[3], kw[2]),
    ]
    for px, py, hdr_col, bg_col in posters:
        c.rect(px, py, px + 6, py + 7, wh[5])
        c.hline(px, px + 6, py, hdr_col)
        c.set(px + 1, py, wh[6])                 # poster number dot
        c.rect(px + 1, py + 2, px + 5, py + 5, bg_col)
        c.rect(px + 2, py + 2, px + 4, py + 3, kr[1])   # suspect head
        c.hline(px + 1, px + 5, py + 5, kr[0])          # shoulders
        c.hline(px + 1, px + 5, py + 6, yl[4])          # reward strip

    # Right Column: Police Safety & Traffic Campaign Flyer (x=21..26, y=9..25)
    c.rect(21, 9, 26, 25, wh[6])
    c.rect(21, 9, 26, 12, bl[3])
    c.hline(22, 25, 10, yl[5])
    c.rect(22, 14, 25, 17, gr[4])
    c.set(23, 15, wh[6])
    c.hline(22, 25, 19, cw[2])
    c.hline(22, 24, 21, cw[2])
    c.rect(22, 23, 25, 24, bl[4])

    # Glass Door Center Mullion & Subtle Corner Glass Glints (placed off faces!)
    c.vline(20, 8, 26, st[3])
    c.line(4, 9, 6, 11, gl[6])
    c.line(11, 15, 13, 17, gl[5])
    c.line(24, 21, 26, 23, gl[6])

    return c.save("mo2k-c11-wanted-poster-brd")


# ---------------------------------------------------------------------------
# 5. mo2k-c11-evidence-locker (3x3 = 48x48, Class A)
# Heavy steel police evidence-room shelving stacked with numbered white
# evidence boxes and yellow bio-seal bags
# ---------------------------------------------------------------------------
def draw_evidence_box(
    c: Canvas, x: int, y: int, w: int, h: int, tag_col: tuple[int, int, int, int]
) -> None:
    wh, cw, kr = P["white"], P["coolwhite"], P["kuro"]
    c.rect(x, y, x + w - 1, y + 1, wh[6])
    c.hline(x, x + w - 1, y + 2, cw[3])
    c.rect(x, y + 3, x + w - 1, y + h - 1, wh[5])
    c.vline(x + w - 1, y + 1, y + h - 1, cw[2])
    c.hline(x + 1, x + w - 2, y + 4, tag_col)
    if h >= 7:
        c.hline(x + 2, x + min(w - 2, 4), y + 6, kr[2])
        if w >= 8:
            c.set(x + w - 3, y + 6, kr[3])


def draw_bio_bag(c: Canvas, x: int, y: int, w: int, h: int) -> None:
    yl, rd, kr, wh = P["yellow"], P["red"], P["kuro"], P["white"]
    c.hline(x + 1, x + w - 2, y, rd[3])
    c.rect(x, y + 1, x + w - 1, y + h - 1, yl[4])
    c.vline(x, y + 1, y + h - 1, yl[5])
    c.vline(x + w - 1, y + 1, y + h - 1, yl[2])
    c.hline(x + 1, x + w - 2, y + h - 1, yl[3])
    if w >= 6 and h >= 6:
        c.rect(x + 2, y + 3, x + w - 3, y + 4, wh[6])
        c.set(x + 2, y + 3, rd[3])
        c.set(x + w - 3, y + 4, kr[2])


def make_evidence_locker() -> Path:
    c = Canvas(48, 48)
    st, kw, kr, nv, bl, rd, yl, wh = (
        P["steel"], P["kawara"], P["kuro"], P["navy"],
        P["blue"], P["red"], P["yellow"], P["white"],
    )

    # Ground contact shadow
    c.rect(3, 46, 46, 47, P["asphalt"][0])

    # Strictly vertical outer silhouette x=2..45, y=2..45 (width 44px)
    # Class A Top Steel Deck: y=2..8 (7px parallel rectangular top + unbroken y=8 front lip!)
    c.rect(2, 2, 45, 8, st[4])
    c.hline(2, 45, 2, st[1])
    c.rect(3, 3, 44, 7, st[5])
    c.hline(3, 34, 3, st[6])
    c.vline(23, 3, 7, st[3])
    for rx, ry in [(4, 4), (4, 6), (22, 5), (25, 5), (43, 4), (43, 6)]:
        c.set(rx, ry, st[2])
    # Unbroken 1px bright steel front lip at y=8
    c.hline(2, 45, 8, st[6])
    c.set(2, 8, st[3]); c.set(45, 8, st[3])
    c.vline(2, 2, 8, st[1])
    c.vline(45, 2, 8, st[1])

    # Dark recessed interior cavity across 3 shelf tiers (x=3..44, y=9..44)
    c.rect(3, 9, 44, 44, kr[0])
    # 2px deep eave shadow at y=9..10
    c.hline(5, 42, 9, kr[0])
    c.hline(5, 42, 10, kr[1])

    # Tier 1 Contents (y=11..20)
    draw_evidence_box(c, 6, 12, 8, 9, rd[3])
    draw_evidence_box(c, 15, 13, 7, 8, bl[3])
    draw_bio_bag(c, 26, 13, 7, 8)
    draw_evidence_box(c, 34, 11, 8, 10, rd[3])

    # Tier 2 Contents (y=23..32)
    draw_bio_bag(c, 6, 25, 6, 8)
    draw_evidence_box(c, 13, 24, 9, 9, rd[3])
    draw_evidence_box(c, 26, 28, 9, 5, bl[3])
    draw_evidence_box(c, 26, 23, 9, 5, rd[3])
    # Metal forensic canister with elliptical top
    c.rect(36, 26, 41, 32, st[3])
    c.vline(37, 26, 32, st[5])
    c.vline(41, 26, 32, st[1])
    c.hline(37, 40, 25, st[6])
    c.hline(36, 41, 26, st[5])
    c.hline(37, 40, 29, yl[4])

    # Tier 3 Contents (y=35..43)
    draw_evidence_box(c, 6, 35, 8, 9, P["orange"][3])
    draw_evidence_box(c, 15, 36, 7, 8, rd[3])
    c.rect(26, 36, 35, 37, yl[4])
    c.hline(26, 35, 36, yl[5])
    c.rect(26, 38, 35, 43, nv[2])
    c.vline(27, 38, 43, nv[3])
    c.rect(29, 39, 32, 41, wh[6])
    draw_bio_bag(c, 36, 36, 6, 8)

    # Horizontal steel shelf beams (y=21..22, y=33..34, y=44..45)
    for sy in (21, 33, 44):
        c.hline(4, 43, sy, st[5])
        c.hline(4, 43, sy + 1, st[2])
        if sy < 44:
            c.hline(5, 42, sy + 2, kr[0])

    # Vertical heavy-gauge steel uprights (left x=2..4, center x=23..24, right x=43..45)
    for ux0, ux1 in [(2, 4), (23, 24), (43, 45)]:
        c.rect(ux0, 9, ux1, 45, st[3])
        c.vline(ux0, 9, 45, st[1] if ux0 in (2, 23) else st[4])
        if ux1 - ux0 == 2:
            c.vline(ux0 + 1, 9, 45, st[5])
            c.vline(ux1, 9, 45, st[1])
            for hy in range(11, 44, 3):
                c.set(ux0 + 1, hy, st[1])
        else:
            c.vline(ux1, 9, 45, st[4])

    # Small blue-and-white "EVIDENCE" bay label mounted on first middle shelf beam (x=19..28, y=21..22)
    c.rect(19, 21, 28, 22, nv[2])
    c.hline(20, 27, 21, wh[6])
    c.set(20, 21, yl[4])

    # Steel floor footpads
    c.rect(2, 45, 5, 46, kw[1])
    c.rect(23, 45, 24, 46, kw[1])
    c.rect(42, 45, 45, 46, kw[1])

    return c.save("mo2k-c11-evidence-locker")


# ---------------------------------------------------------------------------
# 6. mo2k-c11-weapon-armory-cab (2x3 = 32x48, Class A)
# Reinforced dark-slate police equipment cabinet behind mesh door displaying
# riot shields, batons, vests, and radios
# ---------------------------------------------------------------------------
def make_weapon_armory_cab() -> Path:
    c = Canvas(32, 48)
    kr, st, nv, gl, yl, rd, gr, wh, cw = (
        P["kuro"], P["steel"], P["navy"], P["glass"],
        P["yellow"], P["red"], P["green"], P["white"], P["coolwhite"],
    )

    # Ground contact shadow
    c.rect(3, 46, 30, 47, P["asphalt"][0])

    # Strictly vertical outer silhouette x=2..29, y=2..45 (width 28px)
    # Class A Top Deck: y=2..8 (7px parallel rectangular reinforced steel top!)
    c.rect(2, 2, 29, 8, kr[3])
    c.hline(2, 29, 2, kr[0])
    c.rect(3, 3, 28, 7, kr[4])
    c.hline(3, 22, 3, kr[5])
    c.rect(4, 4, 27, 6, kr[3])
    c.hline(4, 20, 4, kr[4])
    for rx, ry in [(4, 4), (27, 4), (4, 6), (27, 6)]:
        c.set(rx, ry, kr[6])
    c.hline(2, 29, 8, kr[6])         # unbroken 1px bright front lip
    c.vline(2, 2, 45, kr[0])
    c.vline(29, 2, 45, kr[0])

    # Front Reinforced Cabinet Body (x=3..28, y=9..45)
    c.rect(3, 9, 28, 45, kr[2])
    c.hline(3, 28, 9, kr[0])         # 1px eave shadow
    for hx in range(4, 11):
        c.set(hx, 10, yl[4] if hx % 2 == 0 else kr[1])
    c.rect(12, 10, 20, 11, nv[2])
    c.hline(13, 19, 10, wh[5])
    for hx in range(22, 28):
        c.set(hx, 10, yl[4] if hx % 2 == 0 else kr[1])

    # Twin Mesh-Window Door Cavities (left x=5..14, right x=17..26, y=13..42)
    c.rect(5, 13, 14, 42, kr[0])
    c.rect(17, 13, 26, 42, kr[0])

    # Upper Shelf (y=13..25): Two Police Tactical Vests
    for vx in (6, 18):
        c.rect(vx + 1, 15, vx + 5, 24, nv[2])
        c.vline(vx, 17, 23, nv[1])
        c.vline(vx + 6, 17, 23, nv[1])
        c.set(vx + 1, 15, nv[4]); c.set(vx + 5, 15, nv[4])
        c.set(vx + 3, 15, kr[0])
        c.hline(vx + 2, vx + 4, 18, yl[4])
        c.rect(vx + 1, 21, vx + 2, 23, nv[3])
        c.rect(vx + 4, 21, vx + 5, 23, nv[3])
    c.hline(5, 14, 26, st[3])
    c.hline(17, 26, 26, st[3])

    # Lower Left Bay: Twin Stacked Clear Polycarbonate Riot Shields!
    c.vline(6, 29, 40, gl[3])        # second shield edge stacked behind
    c.rect(7, 28, 13, 41, gl[4])
    c.box_outline(7, 28, 13, 41, gl[5])
    c.vline(7, 29, 40, gl[6])
    c.rect(8, 31, 12, 33, nv[1])     # "POLICE" banner across shield
    c.hline(8, 12, 32, wh[6])
    c.line(8, 35, 11, 38, cw[5])
    c.hline(9, 11, 36, kr[2])

    # Lower Right Bay: Racked Tonfa Batons & Two Tactical Radios
    c.hline(18, 25, 30, st[2])
    for bx in (18, 20, 22):
        c.vline(bx, 29, 40, kr[4])
        c.vline(bx, 29, 32, kr[5])
        c.set(bx + 1, 33, kr[3])
        c.set(bx, 40, yl[4])
    for rx, ry in [(23, 36), (25, 36)]:
        c.vline(rx, ry - 2, ry - 1, st[4])
        c.rect(rx, ry, rx, 41, kr[3])
    c.rect(23, 36, 25, 41, kr[3])
    c.set(24, 37, gr[5])
    c.set(25, 37, gl[5])

    # Wire-Mesh Door Overlay
    for wx0, wx1 in [(5, 14), (17, 26)]:
        c.box_outline(wx0, 13, wx1, 42, kr[3])
        for yy in range(14, 42, 3):
            for xx in range(wx0 + 1 + (yy % 2), wx1, 3):
                c.set(xx, yy, kr[3])

    # Center Vertical Double-Door Locking Bar & Electronic Padlock
    c.rect(15, 12, 16, 43, kr[4])
    c.vline(15, 12, 43, kr[5])
    c.rect(14, 24, 17, 27, st[4])
    c.set(15, 25, rd[4])
    c.set(16, 25, gr[5])
    c.rect(15, 28, 16, 29, yl[4])

    for hy in (15, 27, 39):
        c.set(3, hy, st[4])
        c.set(28, hy, st[4])

    c.rect(3, 43, 28, 45, kr[2])
    c.hline(3, 28, 43, kr[4])
    c.rect(3, 44, 5, 45, st[3])
    c.rect(26, 44, 28, 45, st[3])

    return c.save("mo2k-c11-weapon-armory-cab")


# ---------------------------------------------------------------------------
# 7. mo2k-c11-radio-dispatch-ds (4x2 = 64x32, Class B)
# Police 112 emergency dispatch console with 3 glowing city-tracking screens,
# desk microphone, and radio charging dock
# ---------------------------------------------------------------------------
def make_radio_dispatch_ds() -> Path:
    c = Canvas(64, 32)
    nv, bl, gl, tl, st, kw, kr, rd, yl, gr, og, wh, cw = (
        P["navy"], P["blue"], P["glass"], P["teal"], P["steel"],
        P["kawara"], P["kuro"], P["red"], P["yellow"], P["green"],
        P["orange"], P["white"], P["coolwhite"],
    )

    c.rect(3, 30, 62, 31, P["asphalt"][0])

    # Class B Lower Console Worktop: y=10..16 (7px deep 3/4 technical slate deck!)
    c.rect(2, 10, 61, 16, st[4])
    c.hline(2, 61, 10, st[2])
    c.rect(3, 11, 60, 15, cw[2])
    c.hline(3, 45, 11, cw[3])
    c.hline(2, 61, 16, cw[4])
    c.hline(2, 61, 17, kw[2])
    c.hline(2, 61, 18, nv[0])
    c.vline(2, 10, 29, kr[0])
    c.vline(61, 10, 29, kr[0])

    # Lower Console Cabinet & Equipment Rack Bays (y=18..29)
    c.rect(3, 19, 60, 28, nv[1])
    for bx0, bx1 in [(4, 18), (45, 59)]:
        c.rect(bx0, 19, bx1, 28, kr[2])
        c.box_outline(bx0, 19, bx1, 28, kr[1])
        c.hline(bx0 + 1, bx1 - 1, 20, kr[3])
        for ly in (22, 24, 26):
            c.hline(bx0 + 2, bx1 - 5, ly, kr[0])
        c.set(bx1 - 3, 22, gr[5])
        c.set(bx1 - 2, 22, gr[4])
        c.set(bx1 - 3, 24, bl[4])
        c.set(bx1 - 3, 26, yl[4] if bx0 < 20 else rd[4])

    # Center "112" Emergency Command Front Apron (x=19..44, y=19..28)
    c.rect(19, 19, 44, 28, nv[2])
    c.hline(19, 44, 19, bl[4])
    c.hline(19, 44, 20, yl[4])
    c.rect(25, 22, 38, 27, nv[1])
    c.box_outline(25, 22, 38, 27, nv[3])
    c.vline(28, 23, 26, yl[5]); c.set(27, 24, yl[4])
    c.vline(31, 23, 26, yl[5]); c.set(30, 24, yl[4])
    c.hline(33, 35, 23, wh[6]); c.set(35, 24, wh[6])
    c.hline(33, 35, 25, wh[6]); c.set(33, 26, wh[6])
    c.hline(33, 35, 26, wh[6])
    c.hline(2, 61, 29, kr[1])

    # 3 Slim Wide-Aspect 112 City-Tracking Screens (1-2px slim bezels)
    for sx in (12, 31, 50):
        c.rect(sx, 10, sx + 1, 11, kr[2])

    # Screen 1 (Left)
    c.rect(5, 2, 21, 10, kr[1])
    c.hline(5, 21, 2, kr[3])
    c.rect(6, 3, 20, 9, nv[0])
    c.hline(6, 20, 3, bl[3])
    c.hline(7, 9, 5, gr[4]);  c.hline(11, 19, 5, cw[4])
    c.hline(7, 9, 6, rd[4]);  c.hline(11, 18, 6, yl[5])
    c.hline(7, 9, 7, gr[4]);  c.hline(11, 19, 7, cw[3])
    for wx, col in [(7, tl[4]), (9, tl[5]), (11, gr[5]), (13, tl[4]), (15, yl[4]), (17, tl[5]), (19, tl[3])]:
        c.set(wx, 8, col)

    # Screen 2 (Center Flagship GIS Map)
    c.rect(23, 1, 40, 10, kr[1])
    c.hline(23, 40, 1, kr[4])
    c.rect(24, 2, 39, 9, gl[0])
    c.line(24, 8, 32, 4, tl[3])
    c.line(32, 4, 39, 3, tl[4])
    c.set(28, 6, tl[5])
    c.hline(24, 39, 5, bl[2])
    c.hline(24, 39, 7, bl[1])
    c.vline(27, 2, 9, bl[2])
    c.vline(35, 2, 9, bl[2])
    c.box_outline(30, 4, 32, 6, rd[3])
    c.set(31, 5, yl[5]); c.set(31, 4, rd[5])
    c.set(26, 4, gr[5]); c.set(36, 7, gr[5]); c.set(28, 8, gl[6])

    # Screen 3 (Right)
    c.rect(42, 2, 58, 10, kr[1])
    c.hline(42, 58, 2, kr[3])
    c.rect(43, 3, 57, 9, gl[1])
    c.vline(50, 3, 9, kr[1])
    c.hline(43, 57, 6, kr[1])
    c.line(44, 5, 48, 4, cw[4]); c.set(46, 4, rd[4])
    c.rect(52, 4, 55, 5, bl[3]); c.set(56, 4, gr[5])
    c.rect(44, 7, 48, 8, tl[3]); c.set(46, 8, yl[5])
    c.hline(52, 56, 7, og[4]); c.hline(52, 55, 8, gr[4])

    # Desktop Dispatch Gear
    c.rect(6, 12, 10, 14, wh[5])
    c.hline(7, 9, 13, bl[3])
    c.hline(11, 13, 12, kr[2])
    c.set(11, 13, kr[1]); c.set(13, 13, kr[1])

    c.rect(15, 13, 18, 15, kr[2])
    c.set(16, 14, rd[4])
    c.vline(17, 10, 12, st[4])
    c.set(18, 9, kr[1]); c.set(17, 9, rd[4])

    c.rect(23, 12, 39, 15, kr[1])
    c.hline(24, 38, 13, cw[3])
    c.hline(24, 35, 14, kw[5])
    c.rect(24, 12, 26, 12, rd[4])
    c.rect(28, 12, 30, 12, yl[4])
    c.rect(32, 12, 34, 12, gr[4])
    c.rect(36, 12, 38, 12, bl[4])
    c.rect(41, 13, 42, 14, kr[2])
    c.set(41, 13, bl[4])

    c.rect(47, 13, 58, 15, kr[2])
    c.hline(47, 58, 13, kr[3])
    for rx, led in [(48, gr[5]), (52, gr[5]), (56, og[4])]:
        c.rect(rx, 10, rx + 1, 13, kr[1])
        c.set(rx + 1, 9, kr[3])
        c.set(rx, 11, gl[5])
        c.set(rx, 14, led)

    return c.save("mo2k-c11-radio-dispatch-ds")


# ---------------------------------------------------------------------------
# 8. mo2k-c11-radio-charger-rk (2x2 = 32x32, Class A)
# Compact police squad-room wall shelf holding 6 charging walkie-talkies
# with green LEDs and clipped bodycams
# ---------------------------------------------------------------------------
def make_radio_charger_rk() -> Path:
    c = Canvas(32, 32)
    st, kr, nv, gl, gr, og, yl = (
        P["steel"], P["kuro"], P["navy"], P["glass"],
        P["green"], P["orange"], P["yellow"],
    )

    c.rect(3, 30, 30, 31, P["asphalt"][0])

    # Strictly vertical outer steel cabinet x=2..29, y=3..29 (width 28px)
    # Class A Top Deck: y=3..8 (6px parallel rectangular top surface!)
    c.rect(2, 3, 29, 8, st[4])
    c.hline(2, 29, 3, st[1])
    c.rect(3, 4, 28, 7, st[5])
    c.hline(3, 22, 4, st[6])
    c.rect(5, 5, 10, 6, kr[2])       # power supply block
    c.hline(5, 10, 5, kr[4])
    c.hline(11, 14, 6, kr[1])
    c.rect(23, 5, 25, 6, yl[4])      # high-voltage caution label
    c.hline(2, 29, 8, st[6])         # unbroken 1px bright front lip
    c.vline(2, 3, 29, st[1])
    c.vline(29, 3, 29, st[1])

    c.vline(3, 9, 28, st[4])
    c.vline(28, 9, 28, st[3])
    c.rect(4, 9, 27, 28, kr[0])
    c.hline(4, 27, 9, kr[0])

    # Tier 1 (y=10..19): 6 Charging Walkie-Talkies with Green LEDs
    c.rect(4, 17, 27, 19, kr[2])
    c.hline(4, 27, 17, kr[4])
    radio_xs = [4, 8, 12, 16, 20, 24]
    for idx, rx in enumerate(radio_xs):
        c.vline(rx + 2, 10, 11, kr[4])       # stubby antenna
        c.rect(rx, 12, rx + 2, 16, kr[2])    # handset body
        c.vline(rx, 12, 16, kr[3])
        c.hline(rx + 1, rx + 2, 13, gl[5])   # backlit LCD
        c.set(rx + 1, 15, kr[4])
        if rx < 24:
            c.vline(rx + 3, 17, 18, kr[1])   # cradle pod divider fin
        led = gr[5] if idx != 4 else og[4]
        c.set(rx + 1, 18, led)

    # Middle steel shelf divider (y=20)
    c.hline(3, 28, 20, st[5])
    c.hline(4, 27, 21, kr[0])

    # Tier 2 (y=22..28): 4 Clipped Police Bodycams in Dock
    c.rect(4, 27, 27, 28, nv[2])
    for cx in (5, 11, 17, 23):
        c.rect(cx, 22, cx + 3, 26, kr[2])
        c.hline(cx + 1, cx + 2, 22, st[5])   # metal uniform clip
        c.rect(cx + 1, 23, cx + 2, 24, kr[0])
        c.set(cx + 1, 23, gl[6])
        c.set(cx + 2, 24, gl[4])
        c.set(cx, 25, yl[4])
        c.set(cx + 3, 25, gr[5])

    c.hline(2, 29, 29, st[4])
    c.hline(3, 18, 29, st[5])

    return c.save("mo2k-c11-radio-charger-rk")


# ---------------------------------------------------------------------------
# 9. mo2k-c11-police-locker-rm (3x3 = 48x48, Class A)
# Navy steel police station locker bank with one ajar door revealing a blue
# uniform shirt, peaked cap, and utility belt
# ---------------------------------------------------------------------------
def draw_closed_navy_locker(c: Canvas, x0: int, x1: int, num_col: tuple[int, int, int, int]) -> None:
    nv, st, wh, yl = P["navy"], P["steel"], P["white"], P["yellow"]
    c.rect(x0, 10, x1, 43, nv[2])
    c.vline(x0, 10, 43, nv[3])
    c.vline(x1, 10, 43, nv[0])
    c.hline(x0, x1 - 1, 10, nv[1])
    c.hline(x0, x1 - 1, 11, nv[3])
    c.hline(x0, x1, 43, nv[1])

    mid = (x0 + x1) // 2
    c.hline(mid - 1, mid + 1, 13, st[6])
    c.rect(mid - 3, 15, mid + 3, 16, yl[3])
    c.hline(mid - 2, mid + 2, 15, wh[6])
    c.set(mid - 2, 15, num_col)

    for vy in (19, 21, 23, 37, 39, 41):
        c.hline(x0 + 3, x1 - 3, vy, nv[0])
        c.hline(x0 + 3, x1 - 3, vy + 1, nv[3])

    c.rect(x1 - 3, 26, x1 - 2, 29, nv[0])
    c.vline(x1 - 2, 26, 29, st[6])
    c.set(x1 - 3, 27, st[4])


def make_police_locker_rm() -> Path:
    c = Canvas(48, 48)
    nv, bl, st, kr, yl, wh, rd, cd = (
        P["navy"], P["blue"], P["steel"], P["kuro"],
        P["yellow"], P["white"], P["red"], P["cedar"],
    )

    c.rect(3, 46, 46, 47, P["asphalt"][0])

    # Strictly vertical outer locker bank x=2..45, y=2..45 (width 44px)
    # Class A Top Deck: y=2..8 (7px parallel rectangular navy-steel top!)
    c.rect(2, 2, 45, 8, nv[3])
    c.hline(2, 45, 2, nv[0])
    c.rect(3, 3, 44, 7, nv[4])
    c.hline(3, 32, 3, nv[5])
    c.vline(16, 3, 7, nv[2])
    c.vline(30, 3, 7, nv[2])
    c.hline(2, 45, 8, nv[5])
    c.hline(3, 28, 8, bl[5])
    c.vline(2, 2, 45, nv[0])
    c.vline(45, 2, 45, nv[0])

    c.hline(3, 44, 9, nv[0])         # 1px top overhang shadow

    # Bay 1 (Left) & Bay 3 (Right): Closed Navy Steel Lockers
    draw_closed_navy_locker(c, 3, 16, bl[3])
    draw_closed_navy_locker(c, 31, 44, rd[3])
    c.rect(34, 27, 37, 30, wh[5])
    c.hline(34, 37, 27, yl[4])

    # Bay 2 (Center, x=17..30): Ajar Locker Revealing Tailored Police Uniform & Gear
    c.rect(17, 10, 28, 43, kr[0])
    c.vline(17, 10, 43, nv[0])
    c.rect(18, 11, 27, 42, kr[1])

    # 1) Top Shelf (y=17) + Police Peaked Cap (x=19..26, y=12..16)
    c.hline(17, 28, 17, st[4])
    c.hline(19, 26, 12, nv[4])
    c.rect(19, 13, 26, 14, nv[3])
    c.hline(20, 25, 14, bl[5])
    c.set(22, 13, yl[5]); c.set(23, 13, yl[4])
    c.hline(19, 25, 15, kr[0])
    c.hline(20, 24, 16, kr[2])

    # 2) Tailored Sky-Blue Police Uniform Shirt on Hanger (x=18..26, y=18..31)
    c.set(22, 18, st[5])
    c.hline(20, 24, 19, cd[4])
    # Sleeves (y=21..25) separated from tapered shirt torso (x=19..25, y=20..30)
    c.rect(19, 20, 25, 30, bl[4])    # shirt torso
    c.vline(20, 21, 29, bl[5])       # left lit fold
    c.vline(18, 21, 25, bl[4])       # left short sleeve
    c.vline(26, 21, 25, bl[3])       # right shaded short sleeve
    c.hline(18, 18, 26, nv[1])       # sleeve cuff shadow
    c.hline(26, 26, 26, nv[1])
    # Dark navy shoulder epaulets, collar & necktie
    c.hline(18, 20, 20, nv[1])
    c.hline(24, 26, 20, nv[1])
    c.set(21, 20, wh[6]); c.set(23, 20, wh[6])
    c.vline(22, 21, 29, nv[1])
    c.set(22, 25, yl[4])             # gold tie bar
    c.set(24, 23, yl[5])             # gleaming gold police chest badge!
    c.set(20, 24, nv[2]); c.set(24, 24, nv[2])

    # 3) Heavy Duty Utility Belt & Patrol Boots (y=32..42)
    c.hline(18, 27, 32, kr[2])
    c.hline(18, 27, 33, kr[0])
    c.rect(22, 32, 23, 33, yl[4])    # brass buckle
    c.rect(19, 34, 20, 37, kr[2])    # holster
    c.rect(25, 34, 26, 36, st[5])    # chrome handcuffs
    c.rect(19, 39, 21, 42, kr[0]); c.set(19, 41, kr[3])
    c.rect(23, 39, 25, 42, kr[0]); c.set(23, 41, kr[3])

    # Foreshortened Vertical Ajar Locker Door Leaf (x=28..30, y=10..43)
    c.rect(28, 10, 30, 43, nv[3])
    c.vline(28, 10, 43, st[5])
    c.vline(29, 10, 43, nv[4])
    c.vline(30, 10, 43, nv[0])
    c.rect(28, 26, 29, 29, st[6])

    # Recessed dark steel plinth base (y=44..45)
    c.rect(2, 44, 45, 45, kr[1])
    c.hline(3, 30, 44, kr[2])

    return c.save("mo2k-c11-police-locker-rm")


# ---------------------------------------------------------------------------
# 10. mo2k-c11-breathalyzer-st (2x2 = 32x32, Class A)
# Police traffic-unit rolling gear case displaying glowing red traffic batons,
# neon safety vests, and breathalyzer kit
# ---------------------------------------------------------------------------
def make_breathalyzer_st() -> Path:
    c = Canvas(32, 32)
    nv, bl, st, kr, yl, rd, og, fl, gr, gl, wh, cw = (
        P["navy"], P["blue"], P["steel"], P["kuro"], P["yellow"],
        P["red"], P["orange"], P["foliage"], P["green"], P["glass"],
        P["white"], P["coolwhite"],
    )

    # Ground contact shadow
    c.rect(3, 30, 30, 31, P["asphalt"][0])

    # Strictly vertical outer rolling trunk walls x=2..29, y=3..27 (width 28px)
    # Class A Top Deck: y=3..8 (6px parallel rectangular brushed-steel & navy top deck!)
    c.rect(2, 3, 29, 8, nv[3])
    c.hline(2, 29, 3, nv[0])         # rear edge
    c.rect(3, 4, 28, 7, nv[4])       # clean flat 3/4 top deck surface!
    c.hline(3, 20, 4, st[5])         # top-left metallic sheen

    # Compact Breathalyzer Kit & Glowing Red Baton resting cleanly on the flat top deck
    c.rect(5, 5, 10, 7, yl[4])       # yellow digital breathalyzer
    c.hline(5, 9, 5, yl[5])
    c.rect(6, 5, 8, 6, gl[5])        # cyan BAC LCD
    c.set(9, 6, gr[5])               # ready LED
    c.set(4, 6, wh[6])               # white mouthpiece straw tip
    c.rect(12, 5, 14, 7, wh[6])      # mouthpiece cartridge pack
    # Single crisp glowing red traffic baton resting on right side of top deck
    c.hline(17, 19, 6, kr[1])        # rubber handle
    c.hline(20, 26, 6, rd[4])        # glowing red LED tube
    c.hline(21, 25, 6, og[5])        # bright core

    # Unbroken 1px bright aluminum front lip at y=8 + 2px eave shadow at y=9..10
    c.hline(2, 29, 8, st[6])
    c.vline(2, 3, 27, nv[0])
    c.vline(29, 3, 27, nv[0])

    # Front Traffic-Unit Rolling Case Body (x=3..28, y=9..27)
    c.rect(3, 9, 28, 27, nv[2])
    c.hline(3, 28, 9, nv[0])         # crisp 1px eave shadow directly under lip!
    c.hline(3, 28, 10, nv[1])
    c.vline(3, 10, 26, st[4])
    c.vline(28, 10, 26, st[3])

    # Recessed Open Equipment Cubby (x=5..26, y=11..23)
    c.rect(5, 11, 26, 23, kr[0])
    c.vline(16, 11, 23, st[3])       # center cubby divider

    # Left Cubby (x=6..15, y=12..22): Folded Neon Lime Traffic Police Safety Vests
    for vx0, vx1 in [(6, 10), (11, 15)]:
        c.rect(vx0, 12, vx1, 22, fl[5])
        c.vline(vx0, 12, 22, fl[6])
        c.set((vx0 + vx1) // 2, 12, kr[0])
        c.hline(vx0, vx1, 16, cw[5])         # silver reflective tape 1
        c.hline(vx0, vx1, 19, cw[5])         # silver reflective tape 2
        c.hline(vx0 + 1, vx1 - 1, 14, nv[1])
        c.set(vx0 + 1, 14, yl[4])

    # Right Cubby (x=17..25, y=12..22): 3 Upright Glowing Red Traffic Wands & Gas Canister
    for wx in (18, 20, 22):
        c.vline(wx, 12, 18, rd[4])
        c.vline(wx, 13, 16, og[5])
        c.vline(wx, 19, 22, kr[2])
    c.hline(17, 22, 19, st[4])       # wand rack bar
    c.rect(23, 15, 25, 22, bl[3])    # blue calibration canister
    c.vline(23, 15, 22, bl[4])
    c.set(24, 14, st[5])
    c.hline(23, 25, 18, wh[6])

    # High-visibility Yellow/White Police Reflective Chevron Band along Lower Bumper (y=24..25)
    for xx in range(4, 28):
        col = yl[4] if ((xx // 2) % 2 == 0) else (wh[6] if (xx % 4 == 2) else nv[1])
        c.set(xx, 24, col)
        c.set(xx, 25, yl[3] if col == yl[4] else nv[1])

    # Bottom steel bumper rail (y=26..27) + Heavy-duty rolling caster wheels (y=28..30)
    c.hline(3, 28, 26, st[5])
    c.hline(2, 29, 27, nv[1])
    for wx in (4, 25):
        c.rect(wx, 28, wx + 2, 28, st[4])
        c.rect(wx, 29, wx + 2, 30, kr[1])
        c.set(wx + 1, 29, kr[3])

    return c.save("mo2k-c11-breathalyzer-st")


# ---------------------------------------------------------------------------
# 4x Labeled QA Contact Sheet Builder (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c11-police-front-desk", "4x2 Class B", make_police_front_desk),
    ("mo2k-c11-detective-desk", "3x2 Class B", make_detective_desk),
    ("mo2k-c11-cork-case-board", "3x2 Class B", make_cork_case_board),
    ("mo2k-c11-wanted-poster-brd", "2x2 Class B", make_wanted_poster_brd),
    ("mo2k-c11-evidence-locker", "3x3 Class A", make_evidence_locker),
    ("mo2k-c11-weapon-armory-cab", "2x3 Class A", make_weapon_armory_cab),
    ("mo2k-c11-radio-dispatch-ds", "4x2 Class B", make_radio_dispatch_ds),
    ("mo2k-c11-radio-charger-rk", "2x2 Class A", make_radio_charger_rk),
    ("mo2k-c11-police-locker-rm", "3x3 Class A", make_police_locker_rm),
    ("mo2k-c11-breathalyzer-st", "2x2 Class A", make_breathalyzer_st),
]


def build_preview_4x(saved_paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 288
    cell_h = 248
    pad = 16
    hdr_h = 44
    W = pad * 2 + cols * cell_w
    H = hdr_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (W, H), (30, 32, 46, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c11_b01 (Police Reception, Detective & Dispatch 10) | 4x Nearest QA | fable-city locked",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, meta, png_path) in enumerate(saved_paths):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = hdr_h + pad + row * cell_h

        dr.rectangle([cx + 4, cy + 4, cx + cell_w - 5, cy + cell_h - 5], fill=(42, 44, 62, 255), outline=(81, 89, 124, 255))

        sp = Image.open(png_path).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        bx = cx + (cell_w - up.width) // 2
        by = cy + 16 + (192 - up.height) // 2
        for yy in range(0, up.height, 8):
            for xx in range(0, up.width, 8):
                chk = (58, 60, 78, 255) if ((xx // 8 + yy // 8) % 2 == 0) else (48, 50, 66, 255)
                dr.rectangle([bx + xx, by + yy, bx + min(up.width, xx + 8) - 1, by + min(up.height, yy + 8) - 1], fill=chk)

        sheet.alpha_composite(up, (bx, by))

        short_id = item_id.replace("mo2k-c11-", "")
        dr.text((cx + 12, cy + cell_h - 36), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        dr.text((cx + 12, cy + cell_h - 20), f"{sp.width}x{sp.height}px ({meta})", fill=(160, 192, 224, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        p = fn()
        saved.append((item_id, meta, p))
        print(f"Generated {p.name} ({meta})")
    prev = build_preview_4x(saved)
    print(f"Wrote 4x preview -> {prev}")


if __name__ == "__main__":
    main()
