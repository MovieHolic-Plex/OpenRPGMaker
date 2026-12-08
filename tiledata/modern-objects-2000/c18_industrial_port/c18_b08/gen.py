#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b08 (식품공장·양조장·정미소·재활용센터 10종)
Blank-slate 1-Pass pixel-art generator for object-gen-v2 (Carbon Medium).

All opaque pixels are 100% locked to harness/object-gen-v2/palettes/fable-city.json
(pv=0, binary alpha av=0, zero #000000 pixels), enforcing strict Form-Class A
3/4 orthographic physical depth (clear top planes / elliptical cylinder caps +
parallel vertical walls + bottom-right opaque contact shadows).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


P = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or P["asphalt"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


def stainless_col(t: float) -> tuple[int, int, int, int]:
    """Mirror-polished sanitary stainless steel vertical cylinder ramp (t in 0..1)."""
    if t < 0.07:
        return P["steel"][1]
    if t < 0.16:
        return P["steel"][4]
    if t < 0.25:
        return P["coolwhite"][4]
    if t < 0.36:
        return P["white"][6]
    if t < 0.46:
        return P["coolwhite"][4]
    if t < 0.60:
        return P["steel"][5]
    if t < 0.74:
        return P["steel"][3]
    if t < 0.86:
        return P["steel"][2]
    if t < 0.94:
        return P["steel"][3]
    return P["steel"][1]


# ---------------------------------------------------------------------------
# 1. mo2k-c18-brewery-tank-ss (2x3 = 32x48, Class A)
# Gleaming mirror-polished conical stainless-steel craft-brewery fermentation tank
# ---------------------------------------------------------------------------
def gen_brewery_tank_ss() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]

    # Bottom-right ground contact shadow
    cv.ellipse_fill(17.0, 45.0, 12.0, 2.2, P["asphalt"][0])
    cv.hline(7, 28, 46, P["asphalt"][0])

    # Rear legs (depth-offset higher & darker)
    for lx in (9, 21):
        cv.vline(lx, 34, 42, st[1])
        cv.vline(lx + 1, 34, 42, st[2])
        cv.hline(lx - 1, lx + 2, 43, st[0])
    # Horizontal stainless leg brace ring
    cv.hline(7, 24, 39, st[2])
    cv.hline(7, 24, 40, st[1])

    # Conical bottom hopper (y=30..39, tapering from x=5..26 down to x=14..17)
    for y in range(30, 40):
        prog = (y - 30) / 9.0
        half = int(round(10.5 * (1.0 - prog) + 1.8 * prog))
        x0 = 15 - half
        x1 = 16 + half
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            cv.set(x, y, stainless_col(t))
        cv.set(x0, y, st[0])
        cv.set(x1, y, st[0])

    # Bottom dump elbow pipe + CIP racking valve
    cv.rect(14, 40, 17, 42, st[3])
    cv.vline(15, 40, 42, wh[5])
    cv.hline(16, 21, 42, st[4])
    cv.hline(16, 21, 43, st[1])
    # Blue sanitary butterfly valve handle on cone
    cv.rect(18, 36, 20, 37, P["blue"][4])
    cv.set(18, 35, P["blue"][5])

    # Front stainless tubular legs (x=5..7 and x=24..26, reaching y=45)
    for lx in (5, 24):
        cv.vline(lx, 29, 44, st[1])
        cv.vline(lx + 1, 29, 44, wh[5])
        cv.vline(lx + 2, 29, 44, st[3])
        # Leveling foot pad
        cv.hline(lx - 1, lx + 3, 45, st[4])
        cv.hline(lx - 1, lx + 3, 46, st[0])

    # Cylindrical jacketed tank body (x=5..26, y=8..30)
    for y in range(8, 31):
        for x in range(5, 27):
            t = (x - 5) / 21.0
            c = stainless_col(t)
            # Subtle dimple cooling-jacket texture in mid-zone
            if 12 <= y <= 27 and (y not in (16, 28)) and ((x + y) % 4 == 0) and 0.42 <= t <= 0.82:
                c = st[4] if c == st[3] else st[2]
            cv.set(x, y, c)
        cv.set(5, y, st[0])
        cv.set(26, y, st[0])

    # Welded cooling-jacket horizontal seams
    for sy in (15, 27):
        for x in range(6, 26):
            cv.set(x, sy, st[2] if x > 13 else cw[3])
            cv.set(x, sy + 1, wh[5] if x < 14 else st[4])
    # Cone transition rim at y=30
    cv.hline(6, 25, 30, st[1])

    # Top Class A 3/4 elliptical domed stainless head (y=3..9, 7px deep smooth cap!)
    cv.ellipse_fill(15.5, 6.2, 10.7, 3.4, st[0])
    cv.ellipse_fill(15.5, 6.2, 9.8, 2.7, st[4])
    cv.ellipse_fill(14.5, 5.9, 8.0, 2.1, cw[4])
    cv.ellipse_fill(12.8, 5.4, 4.8, 1.3, wh[5])
    cv.hline(10, 15, 5, wh[6])
    # Smooth front collar rim separating dome cap from vertical cylinder
    cv.hline(8, 23, 9, wh[5])
    cv.hline(6, 7, 8, cw[4])
    cv.hline(24, 25, 8, st[3])
    cv.hline(8, 23, 10, st[2])

    # Top dome bolted sanitary hatch & PRV/CIP tree (y=1..5)
    cv.rect(10, 3, 13, 5, st[3])
    cv.hline(10, 13, 3, wh[6])
    cv.set(9, 4, st[1])
    # Center CIP spray pipe & brass PRV valve at apex
    cv.rect(15, 1, 16, 4, st[5])
    cv.set(14, 1, st[1])
    cv.set(17, 2, P["yellow"][4])
    cv.set(18, 2, P["yellow"][2])
    # Side CIP downcomer sanitary pipe along right edge (x=27..28) tied cleanly into lower dump pipe!
    cv.vline(27, 6, 42, cw[4])
    cv.vline(28, 6, 42, st[1])
    cv.hline(25, 27, 6, cw[4])
    cv.hline(20, 27, 42, st[4])
    cv.hline(20, 28, 43, st[1])

    # Left vertical beer level sight-glass tube (x=7..8, y=11..25)
    cv.rect(6, 11, 9, 12, st[2])
    cv.rect(6, 25, 9, 26, st[2])
    for y in range(13, 25):
        if y <= 15:
            # Creamy white krausen foam head
            cv.set(7, y, wh[6])
            cv.set(8, y, cw[4])
        else:
            # Glowing amber craft beer inside glass
            cv.set(7, y, P["yellow"][4] if y < 19 else P["orange"][4])
            cv.set(8, y, P["orange"][2])

    # Right round analog pressure gauge (x=19..23, y=11..15)
    cv.rect(19, 11, 23, 15, P["yellow"][2])
    cv.rect(20, 12, 22, 14, wh[6])
    cv.set(21, 13, P["red"][3])
    cv.set(22, 12, P["red"][2])
    # Digital temp readout below gauge (4°C)
    cv.rect(19, 17, 24, 19, kr[1])
    cv.set(20, 18, P["teal"][5])
    cv.set(22, 18, P["teal"][4])
    cv.set(23, 18, P["green"][4])

    # Front oval sanitary manway access hatch (x=11..18, y=19..25)
    cv.box_outline(11, 19, 18, 25, st[1])
    cv.rect(12, 20, 17, 24, cw[4])
    cv.hline(12, 17, 20, wh[6])
    cv.hline(12, 17, 24, st[2])
    # Dog-clamp handwheel & hinge crossbar
    cv.hline(11, 18, 22, st[2])
    cv.rect(14, 21, 15, 23, kr[1])
    cv.set(14, 21, st[5])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c18-bottling-line-f (4x2 = 64x32, Class A)
# Clean stainless-steel beverage bottling conveyor line with emerald bottles
# ---------------------------------------------------------------------------
def gen_bottling_line_f() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gr = P["green"]

    # Ground contact shadow
    cv.rect(3, 29, 62, 30, P["asphalt"][0])
    cv.hline(5, 61, 31, P["asphalt"][0])

    # Stainless H-legs & leveling pads
    for lx in (5, 21, 40, 55):
        cv.rect(lx, 25, lx + 2, 29, st[3])
        cv.vline(lx, 25, 29, st[0])
        cv.vline(lx + 1, 25, 29, wh[5])
        cv.hline(lx - 1, lx + 3, 30, st[1])

    # Left blue electric conveyor drive motor & gearbox (x=1..8, y=18..27)
    cv.rect(1, 18, 8, 21, P["blue"][4])  # 3/4 motor top
    cv.hline(1, 8, 18, P["blue"][1])
    cv.hline(2, 7, 21, P["blue"][5])
    cv.rect(1, 22, 8, 27, P["blue"][2])
    cv.box_outline(1, 18, 8, 27, P["blue"][0])
    for fy in (23, 25):
        cv.hline(2, 7, fy, P["blue"][3])

    # Conveyor bed — Class A 3/4 horizontal top plane (x=7..61, y=14..21 = 8px deep!)
    # Rear stainless guide rail
    cv.hline(7, 61, 14, st[0])
    cv.hline(7, 61, 15, cw[4])
    # Dark slate acetal slat chain belt (y=16..19)
    cv.rect(7, 16, 61, 19, kr[2])
    for sx in range(8, 61, 3):
        cv.vline(sx, 16, 19, kr[3])
        cv.set(sx + 1, 16, kr[1])
    # Front stainless guide rail + bright 1px front edge (y=20..21)
    cv.hline(7, 61, 20, cw[5])
    cv.hline(7, 61, 21, wh[6])
    # Eave shadow + brushed stainless front skirt apron (y=22..26)
    cv.hline(7, 61, 22, st[1])
    cv.rect(7, 23, 61, 25, st[4])
    cv.hline(8, 60, 23, cw[4])
    cv.hline(7, 61, 26, st[0])
    cv.vline(61, 14, 26, st[0])
    # Rivets & E-stop button on conveyor skirt
    for rx in (14, 28, 36, 49):
        cv.set(rx, 24, st[2])
    cv.set(11, 24, P["red"][3])
    cv.set(12, 24, P["green"][4])

    # Rotary labeler station on right-center rear (x=44..49, y=8..15)
    cv.rect(44, 8, 49, 10, cw[4])
    cv.box_outline(44, 8, 49, 14, st[1])
    cv.rect(45, 11, 48, 14, P["cream"][5])  # White/gold label roll spool
    cv.set(46, 12, st[2])

    # Helper to draw an emerald glass beverage bottle at (bx, base_y=19)
    def draw_bottle(bx: int, capped: bool, labeled: bool, filling: bool = False) -> None:
        # Bottle body: 4px wide (bx..bx+3), y=12..19; neck: 2px wide (bx+1..bx+2), y=9..11
        cv.rect(bx, 13, bx + 3, 19, gr[2])
        cv.vline(bx, 13, 19, gr[0])
        cv.vline(bx + 3, 13, 19, gr[1])
        # Specular emerald glass highlight on left-center
        cv.vline(bx + 1, 13, 18, gr[4])
        cv.set(bx + 1, 14, wh[6])
        cv.set(bx + 1, 15, gr[5])
        # Shoulder & neck
        cv.hline(bx, bx + 3, 12, gr[3])
        cv.rect(bx + 1, 9, bx + 2, 11, gr[3])
        cv.set(bx + 1, 10, gr[5])
        if filling:
            # Foaming beverage stream inside neck
            cv.set(bx + 1, 12, wh[6])
            cv.set(bx + 2, 12, cw[5])
        if capped:
            # Bright gold crown cap
            cv.hline(bx + 1, bx + 2, 8, P["yellow"][5])
            cv.hline(bx + 1, bx + 2, 9, P["yellow"][3])
        else:
            # Open glass lip rim
            cv.hline(bx + 1, bx + 2, 9, gr[5])
        if labeled:
            # Crisp cream & crimson brewery belly label
            cv.rect(bx + 1, 15, bx + 2, 17, P["cream"][6])
            cv.set(bx + 1, 16, P["red"][3])
            cv.set(bx + 2, 16, P["yellow"][4])

    # Left incoming uncapped emerald bottles
    for bx in (9, 14, 19):
        draw_bottle(bx, capped=False, labeled=False)

    # Center 3 bottles directly under automatic filler/capper heads
    draw_bottle(25, capped=False, labeled=False, filling=True)
    draw_bottle(31, capped=False, labeled=False, filling=True)
    draw_bottle(37, capped=True, labeled=False, filling=False)

    # Right outgoing capped & labeled bottles
    for bx in (45, 51, 57):
        draw_bottle(bx, capped=True, labeled=True)

    # Center Automatic Filler & Crown-Capper Gantry Bridge (x=23..42, y=1..21)
    # Gantry vertical stainless side columns bolted to conveyor frame
    cv.rect(23, 6, 24, 21, st[3])
    cv.vline(23, 6, 21, st[0])
    cv.rect(41, 6, 42, 21, st[3])
    cv.vline(42, 6, 21, st[0])

    # Overhead Class A Stainless Filler Head Box (x=23..42):
    # 5px deep 3/4 top plane (y=1..5) + 1px bright edge (y=6) + eave (y=7) + front face (y=8..12)
    cv.rect(23, 1, 42, 5, cw[4])
    cv.box_outline(23, 1, 42, 5, st[0])
    cv.hline(24, 41, 2, cw[5])
    cv.hline(24, 41, 5, wh[6])  # 1px bright 3/4 front edge
    # Stainless beverage supply pipe + brass gauge on top plane
    cv.rect(28, 0, 31, 3, st[4])
    cv.set(29, 1, wh[6])
    cv.rect(36, 1, 38, 3, P["yellow"][4])
    cv.set(37, 2, wh[6])

    # Front panel of filler head (y=6..12)
    cv.hline(24, 41, 6, st[1])  # eave shadow
    cv.rect(24, 7, 41, 11, st[4])
    cv.hline(24, 41, 7, cw[4])
    cv.hline(23, 42, 12, st[0])
    # PLC bottle counter screen + status LEDs
    cv.rect(25, 8, 31, 10, kr[1])
    cv.hline(26, 29, 9, P["teal"][5])
    cv.set(34, 8, gr[4])
    cv.set(36, 8, P["yellow"][4])
    cv.rect(38, 8, 39, 10, P["red"][3])

    # Three stainless filling/capping nozzles descending at x=26..27, 32..33, 38..39
    for nx in (26, 32, 38):
        cv.rect(nx, 13, nx + 1, 14, cw[5])
        cv.set(nx, 13, wh[6])
    # Acrylic splash-guard window glint highlights over filler zone
    cv.vline(24, 13, 19, P["glass"][5])
    cv.vline(41, 13, 19, P["glass"][5])
    cv.set(25, 13, wh[6])
    cv.set(29, 14, P["glass"][6])

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c18-keg-stack-metal (2x2 = 32x32, Class A)
# Four brushed-stainless beer kegs strapped onto a blue brewery pallet
# ---------------------------------------------------------------------------
def gen_keg_stack_metal() -> Image.Image:
    cv = Canvas(2, 2)  # 32x32
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]

    # Ground contact shadow
    cv.rect(3, 29, 30, 30, P["asphalt"][0])
    cv.hline(4, 29, 31, P["asphalt"][0])

    # Royal-blue heavy-duty HDPE plastic brewery pallet (x=2..29, y=22..29)
    # 3/4 top rim of pallet visible around kegs (y=22..24)
    cv.rect(2, 22, 29, 24, bl[3])
    cv.hline(2, 29, 22, bl[0])
    cv.hline(3, 28, 24, bl[5])  # bright 1px pallet front edge
    # Front vertical beam of pallet (y=25..29) with twin forklift tunnels
    cv.rect(2, 25, 29, 29, bl[2])
    cv.box_outline(2, 25, 29, 29, bl[0])
    cv.hline(3, 28, 25, bl[3])
    # Forklift entry slots
    cv.rect(5, 26, 12, 28, P["navy"][0])
    cv.rect(19, 26, 26, 28, P["navy"][0])
    cv.hline(5, 12, 28, bl[1])
    cv.hline(19, 26, 28, bl[1])

    def draw_keg(x0: int, x1: int, y_top: int, y_bot: int, is_front: bool) -> None:
        w = x1 - x0
        cx = (x0 + x1) / 2.0
        # Cylindrical stainless body (y_top+3 .. y_bot)
        for y in range(y_top + 3, y_bot + 1):
            for x in range(x0, x1 + 1):
                t = (x - x0) / max(1, w)
                cv.set(x, y, stainless_col(t))
            cv.set(x0, y, st[0])
            cv.set(x1, y, st[0])

        if is_front:
            # Rolled middle stainless chime ribs on front kegs
            for ry in (y_top + 7, y_top + 11):
                for x in range(x0 + 1, x1):
                    cv.set(x, ry, wh[5] if x < cx else st[4])
                    cv.set(x, ry + 1, st[2])
            # Neat blue brewery ID badge on lower front cylinder
            icx_b = int(round(cx))
            cv.rect(icx_b - 2, y_bot - 3, icx_b + 1, y_bot - 2, bl[3])
            cv.set(icx_b - 1, y_bot - 3, wh[6])

        # Bottom rounded chime base
        cv.hline(x0 + 1, x1 - 1, y_bot, st[0])
        cv.hline(x0 + 2, x1 - 2, y_bot - 1, st[1])

        # Class A 6px deep 3/4 elliptical top stainless chime rim (y_top .. y_top+5)
        rx = (w + 1) / 2.0
        cv.ellipse_fill(cx, y_top + 2.6, rx, 2.8, st[0])
        cv.ellipse_fill(cx, y_top + 2.6, rx - 1.0, 2.1, cw[4])
        # Sunken dark stainless inner circular head
        cv.ellipse_fill(cx, y_top + 2.7, rx - 2.2, 1.3, st[2])
        # Smooth front chime highlight
        cv.hline(x0 + 3, x1 - 3, y_top + 4, wh[6])
        cv.hline(x0 + 3, x1 - 3, y_top + 1, cw[5])
        # Central Sankey spear valve neck
        icx = int(round(cx))
        cv.set(icx - 1, y_top + 2, wh[6])
        cv.set(icx, y_top + 2, st[4])

    # Rear 2 kegs (drawn first for proper painter's 3/4 occlusion)
    draw_keg(4, 15, 2, 18, is_front=False)
    draw_keg(16, 27, 2, 18, is_front=False)

    # Front 2 kegs overlapping lower on the pallet
    draw_keg(3, 15, 8, 24, is_front=True)
    draw_keg(16, 28, 8, 24, is_front=True)

    # High-visibility orange woven ratchet strap cinching tightly around all 4 kegs
    cv.hline(3, 28, 17, P["orange"][4])
    cv.hline(3, 28, 18, P["orange"][2])
    # Steel ratchet tensioner buckle in center bridge (x=14..17, y=16..18)
    cv.rect(14, 16, 17, 18, P["yellow"][4])
    cv.box_outline(14, 16, 17, 18, P["orange"][0])
    cv.set(15, 17, wh[6])

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c18-cold-storage-dr (3x3 = 48x48, Class A)
# Thick insulated stainless walk-in cold-storage freezer sliding door (-18°C)
# ---------------------------------------------------------------------------
def gen_cold_storage_dr() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    kr = P["kuro"]

    # Ground contact shadow
    cv.rect(3, 45, 46, 46, P["asphalt"][0])
    cv.hline(5, 45, 47, P["asphalt"][0])

    # Class A 7px deep 3/4 insulated freezer roof slab (x=2..45, y=2..8)
    cv.rect(2, 2, 45, 8, cw[4])
    cv.box_outline(2, 2, 45, 8, cw[0])
    cv.hline(3, 44, 3, cw[5])
    # Insulated roof sandwich-panel seam lines
    for sx in (13, 24, 35):
        cv.vline(sx, 3, 7, cw[2])
        cv.vline(sx + 1, 3, 7, wh[5])
    # Rooftop evaporator valve & insulated copper refrigerant pipe unit (x=5..16, y=1..6)
    cv.rect(5, 1, 16, 4, st[4])
    cv.box_outline(5, 1, 16, 5, st[0])
    cv.hline(6, 15, 2, wh[5])
    cv.rect(6, 4, 15, 5, st[2])
    cv.hline(17, 25, 4, P["orange"][3])  # copper refrigeration line
    cv.hline(17, 25, 5, st[1])

    # 1px bright front cornice edge (y=9) + 1px eave shadow (y=10)
    cv.hline(2, 45, 9, wh[6])
    cv.set(2, 9, cw[0])
    cv.set(45, 9, cw[0])
    cv.hline(2, 45, 10, cw[1])

    # Front insulated clean-white freezer bulkhead wall (x=2..45, y=11..44)
    cv.rect(2, 11, 45, 44, cw[4])
    cv.vline(2, 10, 44, cw[0])
    cv.vline(45, 10, 44, cw[0])
    cv.hline(2, 45, 44, st[0])
    # Subtle insulated wall panel vertical joints + stainless base cove
    for wx in (6, 34):
        cv.vline(wx, 11, 42, cw[2])
    cv.rect(3, 42, 44, 43, st[3])

    # Overhead heavy stainless sliding-door track beam (x=4..43, y=12..14)
    cv.rect(4, 12, 43, 14, st[4])
    cv.hline(4, 43, 12, wh[6])
    cv.hline(4, 43, 14, st[1])
    cv.set(4, 13, st[0])
    cv.set(43, 13, st[0])

    # Walk-in doorway aperture (x=7..30, y=16..44) with thermal rubber frame
    cv.rect(7, 16, 30, 44, kr[1])
    # Open left doorway passage (x=8..15, y=17..43) hung with translucent icy PVC strip curtains!
    cv.rect(8, 17, 15, 43, P["navy"][0])
    for sx in range(8, 16):
        band = (sx - 8) % 2
        for y in range(17, 43):
            if band == 0:
                c = gl[5] if (y + sx) % 5 != 0 else wh[6]
            else:
                c = gl[3] if y % 4 != 0 else gl[4]
            # Cold frost mist wisps drifting out at floor (y=40..43)
            if y >= 41 and (sx + y) % 2 == 0:
                c = cw[5]
            cv.set(sx, y, c)
    # Stainless floor threshold ramp under doorway
    cv.rect(7, 43, 32, 44, st[4])
    cv.hline(7, 32, 43, wh[5])

    # Heavy 4-inch-thick Brushed-Stainless Insulated Sliding Door (x=15..32, y=14..44)
    # Roller hanger brackets riding on overhead rail
    for hx in (18, 29):
        cv.rect(hx, 12, hx + 1, 15, st[2])
        cv.set(hx, 13, wh[5])

    # Visible 2px left thickness edge of the thick insulated door (x=15..16)
    cv.vline(15, 15, 43, kr[0])  # black thermal rubber seal gasket
    cv.vline(16, 15, 43, st[2])  # thick brushed stainless bevel

    # Main brushed-stainless sliding door slab (x=17..32, y=15..44)
    for y in range(15, 44):
        for x in range(17, 33):
            diag = (x - 17) + (y - 15) * 0.45
            if 7 <= diag <= 11:
                c = wh[5]
            elif 4 <= diag <= 15:
                c = cw[4]
            else:
                c = st[5] if x < 27 else st[4]
            cv.set(x, y, c)
    cv.box_outline(17, 15, 32, 44, st[0])
    cv.hline(18, 31, 16, wh[6])  # top bevel highlight of door

    # Heated frost-free viewing porthole window in door (x=22..27, y=20..26)
    cv.box_outline(22, 20, 27, 26, st[1])
    cv.rect(23, 21, 26, 25, gl[2])
    cv.set(23, 21, wh[6])
    cv.set(24, 22, gl[5])
    cv.set(23, 22, gl[5])

    # Heavy chrome cam-lift freezer lever latch handle (x=18..20, y=28..33)
    cv.rect(18, 28, 20, 30, st[2])
    cv.vline(19, 28, 33, wh[6])
    cv.vline(20, 29, 33, st[1])

    # Diamond-plate stainless kickplate on lower door (x=18..31, y=38..43)
    cv.rect(18, 38, 31, 43, st[3])
    cv.hline(18, 31, 38, cw[4])
    for y in range(39, 43):
        for x in range(18, 32):
            if (x + y) % 2 == 0:
                cv.set(x, y, st[5])

    # Right wall Digital '-18°C' Freezer Controller Box (x=33..44, y=16..24)
    cv.rect(33, 16, 44, 24, kr[1])
    cv.box_outline(33, 16, 44, 24, st[1])
    # Crisp 5px-tall '-18°' glowing icy-cyan LED digits
    cv.hline(34, 35, 20, P["teal"][5])      # '-'
    cv.vline(37, 18, 22, gl[6])             # '1'
    cv.box_outline(39, 18, 41, 22, P["teal"][5])  # '8' outer
    cv.set(40, 20, gl[6])                   # '8' crossbar
    cv.set(43, 18, gl[6])                   # '°' degree dot
    cv.set(43, 22, P["green"][4])           # compressor run LED

    # Frost/Low-Temp hazard warning placard (x=36..42, y=26..31)
    cv.rect(36, 26, 42, 31, P["yellow"][4])
    cv.box_outline(36, 26, 42, 31, kr[1])
    cv.vline(39, 27, 29, kr[1])
    cv.set(39, 30, P["red"][3])

    # Safety-yellow steel crash bollard protecting door track (x=35..37, y=35..44)
    cv.rect(35, 35, 37, 44, P["yellow"][4])
    cv.vline(35, 35, 44, P["yellow"][5])
    cv.vline(37, 35, 44, P["yellow"][2])
    cv.hline(35, 37, 35, wh[5])
    cv.hline(35, 37, 38, kr[1])
    cv.hline(35, 37, 41, kr[1])
    cv.hline(34, 38, 44, st[1])

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c18-scrap-baler-pr (3x3 = 48x48, Class A)
# Forest-green hydraulic cardboard/can recycling baler + wired cardboard bale
# ---------------------------------------------------------------------------
def gen_scrap_baler_pr() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    md = P["midori"]
    fl = P["foliage"]
    st = P["steel"]
    cd = P["cedar"]
    kr = P["kuro"]

    # Ground contact shadow for both machine & ejected bale
    cv.rect(3, 44, 46, 46, P["asphalt"][0])
    cv.hline(5, 45, 47, P["asphalt"][0])

    # --- LEFT: Forest-Green Hydraulic Baler Press (x=2..28, y=1..45) ---
    # Top twin hydraulic ram cylinders & black pressure hoses (x=9..21, y=1..5)
    for rx in (10, 18):
        cv.rect(rx, 1, rx + 3, 4, md[2])
        cv.vline(rx + 1, 1, 5, st[6])  # gleaming chrome piston rod
        cv.vline(rx + 2, 1, 5, st[4])
        cv.hline(rx, rx + 3, 1, md[4])
    # Black curved hydraulic hose loop
    cv.hline(14, 17, 2, kr[1])
    cv.set(14, 3, kr[1])
    cv.set(17, 3, kr[1])

    # Class A 6px deep 3/4 rectangular top crown of baler (x=2..28, y=4..9)
    cv.rect(2, 4, 28, 9, md[4])
    cv.box_outline(2, 4, 28, 9, md[0])
    cv.hline(3, 27, 5, md[5])
    # Re-stamp chrome rods piercing top plate
    for rx in (10, 18):
        cv.rect(rx, 5, rx + 3, 7, st[2])
        cv.rect(rx + 1, 4, rx + 2, 6, st[5])
    # 1px bright front rim (y=10) + 1px eave shadow (y=11)
    cv.hline(2, 28, 10, md[6])
    cv.set(2, 10, md[0])
    cv.set(28, 10, md[0])
    cv.hline(2, 28, 11, md[0])

    # Main forest-green vertical press frame (x=2..28, y=12..44)
    cv.rect(2, 12, 28, 44, md[2])
    cv.box_outline(2, 12, 28, 44, md[0])
    # Left & right vertical structural I-beam columns
    cv.vline(3, 12, 43, md[4])
    cv.vline(4, 12, 43, md[3])
    cv.vline(26, 12, 43, md[3])
    cv.vline(27, 12, 43, md[1])

    # Yellow/black diagonal hazard warning bar above feed chute (y=12..13)
    for x in range(5, 26):
        cv.set(x, 12, P["yellow"][4] if (x % 4 < 2) else kr[1])
        cv.set(x, 13, P["yellow"][4] if ((x + 1) % 4 < 2) else kr[1])

    # Open feed hopper chamber (x=5..25, y=14..24) with descending hydraulic platen & scrap!
    cv.rect(5, 14, 25, 24, kr[0])
    # Descending heavy steel hydraulic platen press plate (y=15..17)
    cv.rect(6, 15, 24, 16, st[4])
    cv.hline(6, 24, 15, st[5])
    cv.hline(6, 24, 17, st[1])
    cv.rect(14, 14, 16, 15, st[5])  # central ram shaft
    # Crushed corrugated cardboard flaps & glinting soda cans inside chamber (y=18..24)
    for y in range(18, 25):
        for x in range(6, 25):
            v = (x * 7 + y * 13) % 11
            if v in (0, 1):
                c = cd[5]
            elif v in (2, 3, 4):
                c = cd[3]
            elif v == 5:
                c = P["straw"][3]
            elif v == 6:
                c = P["red"][4]     # crushed cola can
            elif v == 7:
                c = P["blue"][4]    # crushed soda can
            elif v == 8:
                c = st[5]           # crushed aluminum glint
            else:
                c = P["wood"][3]
            cv.set(x, y, c)
    # Protective wire safety grille across upper half of hopper
    for gx in range(7, 25, 3):
        cv.vline(gx, 18, 21, st[2])
    cv.hline(5, 25, 21, md[3])

    # Lower heavy steel Bale Ejection Door (x=5..25, y=25..43)
    cv.rect(5, 25, 25, 43, md[2])
    cv.box_outline(5, 25, 25, 43, md[0])
    # Left heavy door hinges
    for hy in (28, 39):
        cv.rect(4, hy, 5, hy + 2, st[3])
    # Three thick horizontal U-channel steel reinforcement ribs across door
    for ry in (27, 33, 39):
        cv.hline(6, 24, ry, md[5])
        cv.hline(6, 24, ry + 1, md[3])
        cv.hline(6, 24, ry + 2, md[0])
    # Heavy yellow wheel-lock turnbuckle clamping door on right (x=23..27, y=31..35)
    cv.rect(23, 31, 27, 35, P["yellow"][4])
    cv.box_outline(23, 31, 27, 35, kr[1])
    cv.set(25, 33, st[5])
    # White recycling stencil badge in center of green door
    cv.rect(12, 30, 17, 32, md[1])
    cv.hline(13, 16, 30, P["white"][5])
    cv.set(13, 31, P["green"][5])
    cv.set(16, 31, P["green"][5])
    cv.hline(14, 15, 32, P["green"][4])
    # Steel base feet
    cv.rect(2, 44, 6, 45, md[1])
    cv.rect(24, 44, 28, 45, md[1])

    # Side electrical pushbutton control box mounted on right column (x=28..31, y=14..23)
    cv.rect(28, 14, 31, 15, st[5])  # top bevel
    cv.rect(28, 16, 31, 23, st[3])
    cv.box_outline(28, 14, 31, 23, st[0])
    cv.set(29, 17, P["green"][4])   # START
    cv.set(29, 19, P["yellow"][4])  # UP/DOWN
    cv.set(29, 21, P["red"][3])     # E-STOP

    # --- RIGHT: Ejected Tightly Wired Cardboard Bale Cube on Skid (x=30..45, y=25..45) ---
    # Timber skid under bale (y=43..45)
    cv.rect(30, 43, 45, 45, P["wood"][3])
    cv.hline(30, 45, 43, cd[5])
    cv.rect(33, 44, 35, 45, P["darkwood"][0])
    cv.rect(40, 44, 42, 45, P["darkwood"][0])

    # Class A 6px deep 3/4 rectangular top plane of compressed cardboard cube (x=30..45, y=25..30)
    for y in range(25, 31):
        for x in range(30, 46):
            v = (x * 3 + y * 5) % 7
            c = cd[5] if v < 4 else (cd[6] if v == 4 else P["straw"][4])
            cv.set(x, y, c)
    cv.box_outline(30, 25, 45, 30, P["wood"][1])
    # Flattened shipping box flap crease & kraft tape strip on top face
    cv.hline(32, 43, 27, P["wood"][3])
    cv.hline(35, 40, 28, P["straw"][5])
    cv.hline(31, 44, 30, cd[6])  # bright 1px 3/4 front edge of bale

    # Dense stratified front face of crushed cardboard layers (x=30..45, y=31..42)
    layer_cols = [
        P["wood"][2], cd[3], P["wood"][4], cd[4], P["straw"][2], cd[2],
        cd[4], P["wood"][3], cd[3], P["straw"][3], cd[2], P["wood"][2],
    ]
    for idx, y in enumerate(range(31, 43)):
        base_c = layer_cols[idx]
        for x in range(30, 46):
            c = base_c
            if (x + y * 3) % 7 == 0:
                c = cd[5]
            elif (x * 5 + y) % 15 == 0:
                c = P["red"][3]   # crushed printed carton ink speck
            elif (x * 3 + y * 2) % 19 == 0:
                c = P["blue"][3]
            cv.set(x, y, c)
        cv.set(30, y, P["wood"][1])
        cv.set(45, y, P["wood"][0])
    cv.hline(30, 45, 42, P["wood"][0])

    # Three taut galvanized steel baling wires indenting the crushed cardboard cube (x=33, 38, 42)
    for wx in (33, 38, 42):
        for wy in range(26, 30):
            cv.set(wx, wy, st[3])
        cv.set(wx, 25, P["wood"][0])  # wire cinches notch into top back edge
        cv.set(wx, 30, st[5])         # glint right at 3/4 front crease
        for wy in range(31, 42):
            cv.set(wx, wy, st[4] if wy % 3 != 0 else st[3])
        cv.set(wx, 42, P["wood"][0])  # wire cinches notch into bottom edge

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c18-scrap-metal-bin (4x2 = 64x32, Class A)
# Weathered blue-grey open-top roll-off scrap-metal skip bin overflowing
# ---------------------------------------------------------------------------
def gen_scrap_metal_bin() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32
    tl = P["tile"]
    kw = P["kawara"]
    st = P["steel"]
    br = P["brick"]
    rt = P["rooftile"]
    kr = P["kuro"]

    # Ground contact shadow
    cv.rect(3, 29, 62, 30, P["asphalt"][0])
    cv.hline(5, 61, 31, P["asphalt"][0])

    # Heavy steel roll-off under-frame skids & rear rollers (y=28..30)
    cv.rect(4, 28, 59, 29, kr[1])
    for wx in (6, 55):
        cv.rect(wx, 28, wx + 3, 30, st[2])
        cv.hline(wx, wx + 3, 29, st[4])

    # Class A 10px deep 3/4 Open Top Aperture of Container (x=2..61, y=4..13)
    # Parallel vertical side rims (strictly orthographic — zero trapezoid, zero side walls!)
    cv.rect(2, 4, 61, 13, kr[1])  # deep dark interior cavity
    # Inner rear blue-grey steel wall visible above scrap line (y=5..8)
    cv.rect(3, 5, 60, 8, tl[1])
    cv.hline(2, 61, 4, tl[0])
    cv.hline(3, 60, 5, tl[4])     # rear top tubular rim highlight
    cv.vline(2, 4, 13, tl[0])
    cv.vline(3, 5, 13, tl[3])     # left top rim thickness
    cv.vline(60, 5, 13, tl[2])    # right top rim thickness
    cv.vline(61, 4, 13, tl[0])

    # Overflowing Gritty Scrap-Metal Pile inside & rising above the top rim (x=5..58, y=1..13)
    # Base jumble of dark rusted steel plates & shavings
    for y in range(7, 13):
        for x in range(5, 59):
            v = (x * 11 + y * 7) % 9
            if v in (0, 1):
                cv.set(x, y, st[2])
            elif v in (2, 3):
                cv.set(x, y, br[2])
            elif v == 4:
                cv.set(x, y, kw[3])
            elif v == 5:
                cv.set(x, y, P["soil"][2])
            else:
                cv.set(x, y, kr[2])

    # Piece A: Primer-red & rusted structural I-beam chunk angling out left (x=6..17, y=3..11)
    for i in range(11):
        bx = 6 + i
        by = 9 - (i // 2)
        cv.rect(bx, by, bx + 1, by + 2, br[3] if i % 3 else rt[3])
        cv.set(bx, by, br[5])
        cv.set(bx, by + 2, br[1])

    # Piece B: Large notched machined-steel cogwheel gear #1 (cx=22, cy=6, r=4.5)
    cv.ellipse_fill(22.0, 6.5, 4.4, 3.8, st[1])
    cv.ellipse_fill(22.0, 6.5, 3.5, 3.0, st[4])
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        tx = int(round(22.0 + 4.4 * math.cos(rad)))
        ty = int(round(6.5 + 3.6 * math.sin(rad)))
        cv.set(tx, ty, st[5] if ty <= 6 else st[3])
    cv.ellipse_fill(22.0, 6.5, 1.4, 1.2, kr[1])  # hollow gear hub
    cv.set(20, 4, P["white"][5])

    # Piece C: Corrugated galvanized sheet-metal panel sticking up center (x=27..38, y=2..11)
    for x in range(27, 39):
        top_y = 2 + (x - 27) // 4
        stripe = st[5] if (x % 2 == 0) else cw_or_st(x) if False else (P["coolwhite"][4] if x % 4 == 0 else st[3])
        cv.vline(x, top_y, 11, stripe)
        cv.set(x, top_y, st[1])

    # Piece D: Tangled bright copper & brass pipe coils (x=36..44, y=6..12)
    for cx_p in (37, 40, 43):
        cv.vline(cx_p, 6, 12, P["orange"][4])
        cv.vline(cx_p + 1, 7, 12, P["orange"][2])
        cv.set(cx_p, 6, P["yellow"][4])

    # Piece E: Second toothed steel gear + flanged rusted iron pipe on right (x=45..57, y=2..11)
    cv.ellipse_fill(47.0, 7.0, 3.6, 3.0, st[3])
    cv.ellipse_fill(47.0, 7.0, 2.6, 2.1, st[5])
    cv.set(47, 7, kr[1])
    # Bent rusted exhaust pipe with flange (x=50..57, y=2..11)
    cv.rect(51, 3, 56, 5, rt[3])
    cv.hline(51, 56, 3, rt[5])
    cv.vline(56, 2, 6, br[2])  # pipe flange
    cv.rect(51, 5, 53, 11, br[3])
    cv.vline(51, 5, 11, rt[4])

    # Heavy tubular steel front top rail of skip bin (x=2..61, y=13..14) overlapping scrap bottom!
    cv.hline(2, 61, 13, tl[5])
    cv.hline(3, 60, 13, tl[6])
    cv.hline(2, 61, 14, tl[1])

    # Weathered blue-grey ribbed steel front wall (x=2..61, y=15..28)
    for y in range(15, 29):
        base = tl[3] if y < 22 else tl[2]
        for x in range(2, 62):
            c = base
            # Gritty weathered paint mottling & rust patches
            h = (x * 17 + y * 31) % 29
            if h == 0:
                c = kw[3]
            elif h == 1 and y > 18:
                c = br[2]
            cv.set(x, y, c)
    cv.box_outline(2, 15, 61, 28, tl[0])

    # 7 Heavy vertical structural steel box-ribs + cast 1px shadows
    for rx in (4, 13, 22, 31, 40, 49, 58):
        cv.vline(rx, 15, 27, tl[5])
        cv.vline(rx + 1, 15, 27, tl[3])
        if rx + 2 < 61:
            cv.vline(rx + 2, 15, 27, tl[1])

    # Rust streaks dripping from top rail welds
    for ux in (9, 18, 36, 46, 54):
        cv.vline(ux, 15, 18 + (ux % 3), br[2])
        cv.set(ux, 15, rt[3])

    # Side forged steel chain-lifting trunnion lugs (x=0..1 and x=62..63, y=17..20)
    cv.rect(1, 17, 2, 20, st[3])
    cv.set(1, 17, st[5])
    cv.rect(61, 17, 62, 20, st[2])
    cv.set(62, 17, st[4])

    # Corner yellow/black hazard reflective tape strips
    for hy in range(16, 25):
        c_haz = P["yellow"][4] if (hy % 2 == 0) else kr[1]
        cv.set(3, hy, c_haz)
        cv.set(60, hy, c_haz)

    # White stenciled industrial code "08" / recycling block on center panels (x=25..30, 34..38)
    # Panel 1: 'S' + '-'
    cv.hline(25, 27, 19, P["white"][5])
    cv.set(25, 20, P["white"][5])
    cv.hline(25, 27, 21, P["white"][5])
    cv.set(27, 22, P["white"][5])
    cv.hline(25, 27, 23, P["white"][4])
    # Panel 2: '08'
    cv.box_outline(34, 19, 36, 23, P["white"][5])
    cv.box_outline(37, 19, 39, 23, P["white"][5])
    cv.set(38, 21, P["white"][5])

    # Heavy bottom steel sill channel (y=27..28)
    cv.hline(3, 60, 27, tl[4])
    cv.hline(2, 61, 28, tl[0])

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c18-grain-sacks-pal (3x2 = 48x32, Class A)
# Timber pallet piled high with plump beige burlap & kraft 20kg flour/rice sacks
# ---------------------------------------------------------------------------
def gen_grain_sacks_pal() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    cr = P["cream"]
    kn = P["kinari"]
    sw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]

    # Ground contact shadow
    cv.rect(3, 29, 46, 30, P["asphalt"][0])
    cv.hline(5, 45, 31, P["asphalt"][0])

    # Pine Euro-pallet base (x=2..45, y=24..29)
    cv.rect(2, 24, 45, 25, cd[5])  # top deckboard front lip
    cv.hline(2, 45, 24, cd[6])
    cv.rect(2, 26, 45, 29, wd[4])
    cv.box_outline(2, 24, 45, 29, wd[1])
    # 3 pine stringer blocks + nail dots
    for bx in (3, 21, 39):
        cv.rect(bx, 26, bx + 5, 28, cd[3])
        cv.set(bx + 1, 27, wd[1])
        cv.set(bx + 4, 27, wd[1])
    # 2 dark recessed forklift fork pockets
    cv.rect(9, 26, 20, 28, P["darkwood"][0])
    cv.rect(27, 26, 38, 28, P["darkwood"][0])
    cv.hline(3, 44, 29, cd[3])

    # Helper to draw a plump front-edge sack pillow in a 3-column × 3-tier stack
    def draw_front_sack(x0: int, x1: int, y0: int, y1: int, ramp: list[tuple[int, int, int, int]], stripe_col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            ry = (y - y0) / max(1, y1 - y0)
            for x in range(x0, x1 + 1):
                rx = (x - x0) / max(1, x1 - x0)
                # Rounded pillow shading
                edge = rx < 0.09 or rx > 0.91
                if edge:
                    c = ramp[1]
                elif ry < 0.28:
                    c = ramp[5]
                elif ry < 0.65:
                    c = ramp[4] if ((x + y) % 3 != 0) else ramp[3]
                elif ry < 0.85:
                    c = ramp[2]
                else:
                    c = ramp[1]
                cv.set(x, y, c)
        # Pinched sack corner ears & dark pillow crease outline
        cv.hline(x0 + 1, x1 - 1, y0, ramp[5])
        cv.hline(x0 + 1, x1 - 1, y1, ramp[0])
        cv.vline(x0, y0 + 1, y1 - 1, ramp[1])
        cv.vline(x1, y0 + 1, y1 - 1, ramp[0])
        # Printed mill band ("20kg" stripe) across sack belly
        my = (y0 + y1) // 2
        cv.hline(x0 + 3, x1 - 3, my, stripe_col)
        cv.set(x0 + 5, my, ramp[5])
        cv.set(x1 - 5, my, ramp[5])

    # Tier 1 (bottom layer, y=19..23): 3 plump sacks
    draw_front_sack(3, 16, 19, 23, cr, P["red"][3])
    draw_front_sack(17, 30, 19, 23, sw, P["foliage"][3])
    draw_front_sack(31, 44, 19, 23, cr, P["red"][3])

    # Tier 2 (middle layer, y=14..18, slightly brick-staggered seam details)
    draw_front_sack(3, 17, 14, 18, kn, P["blue"][3])
    draw_front_sack(18, 31, 14, 18, cr, P["red"][3])
    draw_front_sack(32, 44, 14, 18, sw, P["foliage"][3])

    # Tier 3 (upper front belly + Class A 8px deep 3/4 top faces! y=2..13)
    top_specs = [
        (4, 16, cr, P["red"][3], P["rooftile"][3]),
        (17, 30, kn, P["blue"][3], P["foliage"][3]),
        (31, 43, cr, P["red"][3], P["rooftile"][3]),
    ]
    for (x0, x1, ramp, stitch_c, crest_c) in top_specs:
        # Front rounded belly of top sack (y=9..13)
        draw_front_sack(x0, x1, 9, 13, ramp, stitch_c)
        # Class A 7px deep 3/4 plump top face of sack (y=2..8)
        for y in range(2, 9):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (2, 8)):
                    continue
                # Woven burlap cross-grain
                c = ramp[5] if ((x + y) % 2 == 0) else ramp[4]
                if y == 3 and x0 + 2 <= x <= x1 - 2:
                    c = ramp[6] if len(ramp) > 6 else ramp[5]
                cv.set(x, y, c)
        # Top sack border + pinched burlap corner ears
        cv.hline(x0 + 1, x1 - 1, 2, ramp[1])
        cv.hline(x0 + 1, x1 - 1, 9, ramp[6] if len(ramp) > 6 else ramp[5])  # bright 3/4 pillow ridge
        cv.vline(x0, 3, 8, ramp[2])
        cv.vline(x1, 3, 8, ramp[1])
        cv.set(x0, 2, ramp[3])  # pinched ear top-left
        cv.set(x1, 2, ramp[2])  # pinched ear top-right
        # Machine-sewn red/blue stitched mouth seam on left/right end
        for sy in range(4, 8):
            if sy % 2 == 0:
                cv.set(x0 + 1, sy, stitch_c)
                cv.set(x1 - 1, sy, stitch_c)
        # Printed grain sheaf / rice mill crest emblem in center of top face
        cx = (x0 + x1) // 2
        cv.hline(cx - 1, cx + 1, 5, crest_c)
        cv.hline(cx - 2, cx + 2, 6, crest_c)
        cv.set(cx, 4, P["yellow"][3])
        cv.set(cx, 7, ramp[2])

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c18-cleanroom-airsh (3x3 = 48x48, Class A)
# Sterile white-and-glass cleanroom air-shower entry booth glowing soft cyan
# ---------------------------------------------------------------------------
def gen_cleanroom_airsh() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]

    # Cleanroom contact shadow
    cv.rect(4, 45, 45, 46, P["asphalt"][0])
    cv.hline(6, 44, 47, P["asphalt"][0])

    # Class A 8px deep 3/4 Cleanroom Roof & HEPA Blower Plenum (x=3..44, y=2..9)
    cv.rect(3, 2, 44, 9, cw[4])
    cv.box_outline(3, 2, 44, 9, cw[0])
    cv.hline(4, 43, 3, wh[5])
    # Raised brushed-stainless HEPA filter blower housing on roof (x=11..36, y=1..7)
    cv.rect(11, 1, 36, 4, cw[5])  # top of blower
    cv.box_outline(11, 1, 36, 7, st[1])
    cv.hline(12, 35, 4, wh[6])
    cv.rect(12, 5, 35, 6, st[4])  # front face of blower box
    # Intake grill slots + blue HEPA certification badge on blower
    for gx in range(14, 28, 2):
        cv.set(gx, 5, st[1])
    cv.rect(30, 5, 33, 6, P["blue"][4])

    # 1px bright sterile white front roof edge (y=10) + 1px shadow (y=11)
    cv.hline(3, 44, 10, wh[6])
    cv.set(3, 10, cw[0])
    cv.set(44, 10, cw[0])
    cv.hline(3, 44, 11, cw[1])

    # Front sterile white powder-coated booth body (x=3..44, y=12..44)
    cv.rect(3, 12, 44, 44, wh[5])
    cv.box_outline(3, 12, 44, 44, cw[0])
    # Subtle side pilaster shading
    cv.vline(4, 12, 43, wh[6])
    cv.vline(43, 12, 43, cw[3])

    # Upper cleanroom status fascia (y=12..15)
    cv.rect(13, 13, 34, 14, gl[0])
    # Glowing cyan status bar + green READY / red INTERLOCK lights
    cv.hline(18, 29, 13, tl[5])
    cv.hline(19, 28, 14, gl[6])
    cv.rect(14, 13, 15, 14, P["green"][4])
    cv.rect(32, 13, 33, 14, P["red"][3])

    # Center full-height Stainless-Framed Glass Airlock Door (x=13..34, y=16..44)
    cv.rect(13, 16, 34, 44, st[4])
    cv.box_outline(13, 16, 34, 44, st[1])
    cv.vline(14, 17, 43, wh[5])
    cv.vline(33, 17, 43, st[3])

    # Glowing soft-cyan Cleanroom Air-Shower Interior seen through glass (x=15..32, y=18..42)
    for y in range(18, 43):
        for x in range(15, 33):
            if y <= 19:
                # Bright cyan-white ceiling LED HEPA diffuser glow
                c = wh[6] if (18 <= x <= 29) else gl[6]
            elif y >= 40:
                # Perforated stainless return-air grating floor
                c = st[4] if (x + y) % 2 == 0 else st[2]
            else:
                # Soft sterile cyan cleanroom glow gradient
                dist = abs(x - 23.5)
                if dist < 4.0:
                    c = gl[6] if y < 30 else gl[5]
                elif dist < 7.0:
                    c = tl[5] if y < 26 else gl[4]
                else:
                    c = cw[4]  # inner side nozzle wall panels
            cv.set(x, y, c)

    # Interior left & right vertical columns of round Stainless Air-Jet Nozzles!
    # 5 nozzles on left wall (x=16..17) and 5 nozzles on right wall (x=30..31)
    for ny in (21, 25, 29, 33, 37):
        # Left nozzle sphere/ring + subtle cyan air-jet stream pixel
        cv.rect(15, ny, 17, ny + 1, st[5])
        cv.set(16, ny, wh[6])
        cv.set(17, ny + 1, st[1])
        cv.set(18, ny, wh[6])
        # Right nozzle sphere/ring
        cv.rect(30, ny, 32, ny + 1, st[5])
        cv.set(31, ny, wh[6])
        cv.set(30, ny + 1, st[1])
        cv.set(29, ny, wh[6])

    # Diagonal tempered-glass specular reflection streak + vertical stainless pull handle
    for i in range(9):
        cv.set(20 + i // 2, 22 + i, wh[6])
    cv.vline(31, 27, 34, wh[6])
    cv.vline(32, 27, 34, st[2])

    # Left pilaster details (x=4..12): cleanroom warning badge + lower stainless return-air louvers
    cv.rect(6, 20, 10, 23, P["blue"][4])
    cv.set(8, 21, wh[6])
    cv.set(8, 22, wh[6])
    cv.rect(5, 34, 11, 42, st[3])
    cv.box_outline(5, 34, 11, 42, st[1])
    for ly in range(36, 42, 2):
        cv.hline(6, 10, ly, st[1])
        cv.hline(6, 10, ly - 1, cw[5])

    # Right pilaster details (x=35..43): cyan LCD timer touchscreen + contactless sensor + E-stop + louvers
    cv.rect(36, 19, 42, 24, gl[0])
    cv.box_outline(36, 19, 42, 24, st[2])
    cv.rect(37, 20, 41, 22, tl[4])
    cv.set(38, 21, wh[6])
    cv.set(40, 21, wh[6])
    # Contactless wave sensor (green) & emergency release button (red)
    cv.rect(37, 26, 38, 27, P["green"][4])
    cv.rect(40, 26, 41, 27, P["yellow"][4])
    cv.set(40, 26, P["red"][3])
    cv.set(41, 27, P["red"][4])
    # Lower return-air louver grille
    cv.rect(36, 34, 42, 42, st[3])
    cv.box_outline(36, 34, 42, 42, st[1])
    for ly in range(36, 42, 2):
        cv.hline(37, 41, ly, st[1])
        cv.hline(37, 41, ly - 1, cw[5])

    # Brushed-stainless sanitary floor threshold base (y=44..45)
    cv.hline(3, 44, 44, st[5])
    cv.hline(3, 44, 45, st[1])

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c18-coffee-roast-xl (3x3 = 48x48, Class A)
# Heavy matte-black & brass 30kg industrial coffee-roaster + cooling tray + cyclone
# ---------------------------------------------------------------------------
def gen_coffee_roast_xl() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    kr = P["kuro"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["steel"]
    dw = P["darkwood"]
    wd = P["wood"]

    # Ground contact shadow under podium, cooling drum, and cyclone tower
    cv.rect(4, 44, 45, 46, P["asphalt"][0])
    cv.hline(8, 44, 47, P["asphalt"][0])

    # --- RIGHT: Tall Matte-Black Chaff Cyclone Separator Tower (x=35..45, y=1..44) ---
    # Top exhaust chimney pipe (x=39..41, y=1..5)
    cv.rect(39, 1, 41, 5, st[3])
    cv.vline(39, 1, 5, st[5])
    cv.hline(38, 42, 1, st[4])

    # Overhead curved exhaust duct connecting roaster drum to cyclone (x=28..37, y=9..12)
    cv.rect(28, 9, 37, 12, kr[3])
    cv.hline(28, 37, 9, kr[4])
    cv.hline(28, 37, 12, kr[0])
    cv.vline(32, 9, 12, yl[3])  # brass duct clamp band

    # Cyclone vertical cylinder (x=36..44, y=6..30) + 4px 3/4 elliptical cap (y=4..7)
    for y in range(6, 31):
        for x in range(36, 45):
            t = (x - 36) / 8.0
            c = kr[3] if 0.15 <= t <= 0.45 else (kr[2] if t < 0.78 else kr[1])
            if 0.22 <= t <= 0.34:
                c = kr[4]
            cv.set(x, y, c)
        cv.set(36, y, kr[0])
        cv.set(44, y, kr[0])
    # Cyclone 3/4 elliptical top cap
    cv.ellipse_fill(40.0, 5.5, 4.2, 1.8, kr[0])
    cv.ellipse_fill(40.0, 5.5, 3.3, 1.2, kr[4])
    cv.hline(38, 42, 6, kr[5])
    # Brass collar bands on cyclone
    cv.hline(37, 43, 15, yl[3])
    cv.hline(37, 43, 29, yl[3])

    # Cyclone conical dust hopper (y=31..36, tapering to x=39..41)
    for y in range(31, 37):
        half = max(1, 4 - (y - 31) // 2)
        for x in range(40 - half, 40 + half + 1):
            cv.set(x, y, kr[3] if x <= 40 else kr[1])
        cv.set(40 - half, y, kr[0])
        cv.set(40 + half, y, kr[0])

    # Galvanized steel chaff collection barrel at bottom (x=37..43, y=37..44)
    cv.rect(37, 37, 43, 44, st[3])
    cv.box_outline(37, 37, 43, 44, st[0])
    cv.vline(38, 38, 43, st[5])
    cv.hline(37, 43, 37, st[5])
    cv.hline(38, 42, 40, st[1])

    # --- CENTER-BACK: Main Matte-Black 30kg Roasting Drum + Green-Bean Hopper ---
    # Top conical brass green-bean charging hopper (x=18..28, y=1..9)
    for y in range(3, 10):
        half = max(2, 5 - (y - 3) // 2)
        for x in range(23 - half, 23 + half + 1):
            c = yl[4] if x < 23 else (yl[3] if x == 23 else og[2])
            if x == 23 - half + 1:
                c = yl[5]
            cv.set(x, y, c)
        cv.set(23 - half, y, yl[0])
        cv.set(23 + half, y, yl[0])
    # Class A 4px deep 3/4 elliptical hopper open mouth (x=18..28, y=1..4) filled with green beans!
    cv.ellipse_fill(23.0, 2.5, 5.2, 1.8, yl[1])
    cv.ellipse_fill(23.0, 2.5, 4.1, 1.2, P["moss"][3])
    cv.set(21, 2, P["moss"][4])
    cv.set(23, 2, P["moss"][5])
    cv.set(25, 3, P["moss"][4])
    cv.hline(19, 27, 4, yl[5])  # bright front brass lip of hopper
    # Hopper brass gate lever
    cv.hline(25, 28, 8, yl[4])

    # Main horizontal matte-black cast-iron roasting drum body (x=13..33, y=9..26)
    # 6px deep 3/4 curved upper drum shell (y=9..14)
    cv.rect(13, 9, 33, 14, kr[3])
    cv.hline(14, 32, 9, kr[0])
    cv.hline(14, 32, 10, kr[4])
    cv.hline(14, 32, 11, kr[5])  # cylindrical top highlight band
    cv.hline(13, 33, 14, yl[3])  # gleaming brass drum trim band

    # Brass & matte-black front roaster faceplate (x=13..33, y=15..26)
    cv.rect(13, 15, 33, 26, kr[1])
    cv.box_outline(13, 15, 33, 26, kr[0])
    # Ornate brushed-brass inner circular/arched faceplate (x=15..31, y=16..25)
    cv.rect(15, 16, 31, 25, yl[3])
    cv.box_outline(15, 16, 31, 25, og[1])
    cv.hline(16, 30, 16, yl[5])
    # Round white/brass drum temperature dial gauge on left (x=16..19, y=17..20)
    cv.rect(16, 17, 19, 20, kr[1])
    cv.rect(17, 18, 18, 19, P["white"][6])
    cv.set(18, 18, P["red"][3])
    # Glowing orange gas-burner sight window (x=17..19, y=22..23)
    cv.rect(17, 22, 19, 23, og[4])
    cv.set(18, 22, yl[5])
    # Hinged central bean-discharge chute hatch (x=21..25, y=20..25)
    cv.rect(21, 20, 25, 25, kr[2])
    cv.box_outline(21, 20, 25, 25, kr[0])
    cv.hline(22, 24, 21, st[5])  # counterweight lever
    # Wooden-handled trier bean-sampling spoon on right (x=27..31, y=18..19)
    cv.set(27, 18, st[5])
    cv.hline(28, 31, 18, wd[5])
    cv.hline(28, 31, 19, wd[2])

    # --- LEFT: Angled Roast-Profile PLC Control Podium (x=2..11, y=17..44) ---
    # Matte-black pedestal column (x=4..9, y=24..44)
    cv.rect(4, 24, 9, 44, kr[2])
    cv.box_outline(4, 24, 9, 44, kr[0])
    cv.vline(5, 25, 43, kr[3])
    cv.hline(3, 10, 44, kr[1])
    # Class A 5px deep 3/4 sloped control console box (x=2..11, y=17..24)
    cv.rect(2, 17, 11, 21, kr[3])
    cv.box_outline(2, 17, 11, 24, kr[0])
    # Glowing roast-curve touchscreen + red gas knob + brass switches on console top
    cv.rect(3, 18, 8, 20, P["glass"][0])
    cv.set(4, 19, P["teal"][4])
    cv.set(5, 19, P["teal"][5])
    cv.set(6, 18, og[4])  # rising roast temperature curve!
    cv.set(7, 18, P["red"][4])
    cv.set(9, 18, P["red"][3])
    cv.set(9, 20, yl[4])
    cv.hline(3, 10, 21, yl[4])  # brass console front lip
    cv.rect(3, 22, 10, 23, kr[1])

    # --- FRONT-CENTER: Circular Brass & Matte-Black Bean Cooling Tray (x=10..35, y=25..45) ---
    # Cylindrical matte-black cooling drum base (x=11..34, y=32..45)
    for y in range(32, 46):
        for x in range(11, 35):
            t = (x - 11) / 23.0
            c = kr[3] if 0.14 <= t <= 0.42 else (kr[2] if t < 0.76 else kr[1])
            if 0.20 <= t <= 0.30:
                c = kr[4]
            cv.set(x, y, c)
        cv.set(11, y, kr[0])
        cv.set(34, y, kr[0])
    cv.hline(12, 33, 45, kr[0])
    # Brass rivet band & exhaust louver slots on cooling drum front
    for rx in range(13, 33, 3):
        cv.set(rx, 35, yl[4])
    for lx in range(15, 25, 2):
        cv.vline(lx, 38, 41, kr[0])
    # Brass bean-dump chute gate on front-right of cooling drum
    cv.rect(27, 38, 31, 42, yl[3])
    cv.box_outline(27, 38, 31, 42, og[1])

    # Class A 9px deep 3/4 Elliptical Cooling Tray Basin (x=11..34, y=25..33)
    # Brimming with rich dark-roasted coffee beans & brass 4-arm stirrer!
    cv.ellipse_fill(22.5, 29.0, 12.1, 4.2, kr[0])
    cv.ellipse_fill(22.5, 29.0, 11.2, 3.5, yl[4])  # gleaming brass tray rim
    cv.ellipse_fill(22.5, 29.2, 9.9, 2.7, dw[1])   # deep espresso roasted bean bed
    # Textured clusters of roasted brown coffee beans inside basin
    for y in range(27, 32):
        for x in range(13, 33):
            dx = (x - 22.5) / 9.5
            dy = (y - 29.2) / 2.4
            if dx * dx + dy * dy <= 0.90:
                v = (x * 5 + y * 9) % 7
                if v in (0, 1):
                    cv.set(x, y, wd[2])
                elif v == 2:
                    cv.set(x, y, wd[3])
                elif v in (3, 4):
                    cv.set(x, y, dw[3])
                else:
                    cv.set(x, y, dw[1])

    # Gleaming brass rotating agitator sweep arms & central spindle cap inside bean bed
    cv.hline(14, 31, 29, yl[4])
    cv.vline(22, 27, 31, yl[4])
    cv.rect(22, 28, 23, 29, yl[5])
    # Crisp bright front 3/4 brass rim highlight of cooling tray
    cv.hline(15, 30, 32, yl[5])
    cv.hline(18, 27, 32, P["white"][5])

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c18-milk-pasteurize (3x2 = 48x32, Class A)
# Sanitary stainless dairy-plant pasteurizer tank cluster + curved tubes + temp LCD
# ---------------------------------------------------------------------------
def gen_milk_pasteurize() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    kr = P["kuro"]

    # Ground contact shadow
    cv.rect(3, 29, 46, 30, P["asphalt"][0])
    cv.hline(5, 45, 31, P["asphalt"][0])

    # Sanitary Brushed-Stainless Skid Platform (x=2..45, y=23..30)
    # 4px deep 3/4 stainless top deck (y=23..26) + 1px bright front rim (y=27)
    cv.rect(2, 23, 45, 26, cw[3])
    cv.box_outline(2, 23, 45, 27, st[0])
    cv.hline(3, 44, 24, cw[4])
    cv.hline(3, 44, 27, wh[6])  # bright 1px front rim
    cv.hline(2, 45, 28, st[3])
    cv.hline(2, 45, 29, st[0])
    # 4 sanitary stainless ball-feet
    for fx in (4, 17, 30, 42):
        cv.rect(fx, 29, fx + 2, 30, st[4])
        cv.set(fx, 30, st[1])

    # --- LEFT: Sanitary Jacketed Stainless Milk Pasteurizer Tank (x=4..19, y=1..25) ---
    # Cylindrical mirror-polished stainless body (x=4..19, y=7..25)
    for y in range(7, 26):
        for x in range(4, 20):
            t = (x - 4) / 15.0
            cv.set(x, y, stainless_col(t))
        cv.set(4, y, st[0])
        cv.set(19, y, st[0])
    cv.hline(5, 18, 25, st[1])
    cv.hline(5, 18, 16, st[2])  # horizontal weld ring

    # Class A 6px deep 3/4 elliptical domed stainless lid (x=4..19, y=3..8)
    cv.ellipse_fill(11.5, 5.5, 7.6, 2.7, st[0])
    cv.ellipse_fill(11.5, 5.5, 6.7, 2.0, cw[4])
    cv.ellipse_fill(9.8, 5.0, 3.8, 1.2, wh[6])
    cv.hline(6, 17, 7, wh[5])  # bright front dome lip
    # Blue sanitary washdown agitator motor mounted on dome center (x=10..13, y=1..4)
    cv.rect(10, 1, 13, 4, bl[3])
    cv.box_outline(10, 1, 13, 4, bl[0])
    cv.vline(11, 1, 3, bl[5])

    # Creamy-white milk sight-glass window on tank front (x=11..13, y=11..21)
    cv.box_outline(10, 10, 14, 22, st[1])
    cv.rect(11, 11, 13, 13, gl_col := P["glass"][2])
    cv.rect(11, 13, 13, 21, wh[6])  # pure white pasteurized milk level!
    cv.vline(13, 13, 21, P["cream"][5])

    # --- CENTER: Curved Sanitary Milk Transfer Tubes & Plate Heat Exchanger (x=20..32) ---
    # Overhead U-bend sanitary stainless holding loop pipes (y=3..12)
    # Pipe loop 1: from tank dome (x=17..24, y=4..12)
    cv.hline(17, 23, 4, wh[6])
    cv.hline(17, 23, 5, st[3])
    cv.vline(23, 4, 12, wh[5])
    cv.vline(24, 5, 12, st[2])
    # Pipe loop 2: HTST holding U-arch bridging to control panel (x=26..34, y=3..12)
    cv.hline(27, 33, 3, wh[6])
    cv.hline(27, 33, 4, st[3])
    cv.vline(26, 4, 12, wh[5])
    cv.vline(27, 4, 12, st[2])
    # Tri-clover sanitary clamp rings & blue butterfly valve handles on pipes
    cv.rect(20, 3, 21, 5, st[1])
    cv.rect(22, 8, 25, 9, bl[4])  # blue sanitary valve lever
    cv.set(22, 8, bl[5])
    cv.rect(29, 2, 30, 5, bl[4])

    # Class A Compact Stainless Plate Heat Exchanger (PHE) unit (x=21..30, y=12..25)
    # 5px deep 3/4 top compression bar & guide rod (y=12..16)
    cv.rect(21, 12, 30, 16, cw[4])
    cv.box_outline(21, 12, 30, 16, st[0])
    cv.hline(22, 29, 13, wh[5])
    cv.hline(22, 29, 16, wh[6])  # bright 1px front edge
    # Tightly finned vertical stainless heat-transfer plate pack (y=17..25)
    for x in range(21, 31):
        c = st[5] if (x % 2 == 0) else st[2]
        if x in (21, 30):
            c = st[0]
        cv.vline(x, 17, 25, c)
    # Horizontal clamping tie-bolts across plate pack
    cv.hline(21, 30, 18, cw[5])
    cv.hline(21, 30, 23, st[4])
    cv.hline(21, 30, 25, st[0])

    # Small sanitary centrifugal milk pump at front-left of PHE (x=18..22, y=21..25)
    cv.rect(18, 21, 22, 25, bl[3])
    cv.box_outline(18, 21, 22, 25, bl[0])
    cv.rect(20, 22, 22, 24, cw[5])  # stainless pump volute head

    # --- RIGHT: Sanitary Stainless Pasteurizer Control Panel Cabinet (x=32..44, y=4..25) ---
    # Top green/amber sanitary status beacon (x=37..39, y=1..3)
    cv.rect(37, 1, 39, 2, P["green"][4])
    cv.set(38, 1, P["green"][5])
    cv.hline(37, 39, 3, P["yellow"][4])

    # Class A 5px deep 3/4 stainless cabinet top (x=32..44, y=4..8) + 1px front edge (y=9)
    cv.rect(32, 4, 44, 8, cw[4])
    cv.box_outline(32, 4, 44, 8, st[0])
    cv.hline(33, 43, 5, cw[5])
    cv.hline(32, 44, 9, wh[6])
    cv.set(32, 9, st[0])
    cv.set(44, 9, st[0])

    # Front brushed-stainless cabinet door (x=32..44, y=10..25)
    cv.rect(32, 10, 44, 25, cw[3])
    cv.box_outline(32, 10, 44, 25, st[0])
    cv.hline(33, 43, 10, st[2])  # eave shadow

    # Glowing Digital HTST Temperature Monitor ("72°C", x=34..42, y=11..15)
    cv.rect(34, 11, 42, 15, kr[1])
    # Crisp cyan digits + green pasteurized OK indicator
    cv.hline(35, 36, 12, P["teal"][5])
    cv.vline(36, 12, 14, P["teal"][5])  # '7'
    cv.hline(38, 39, 12, gl_col2 := P["glass"][6])
    cv.set(39, 13, gl_col2)
    cv.hline(38, 39, 14, P["teal"][5])  # '2'
    cv.set(41, 12, P["green"][4])

    # Round paper chart temperature recorder on lower left of door (x=34..38, y=17..21)
    cv.rect(34, 17, 38, 21, st[2])
    cv.rect(35, 18, 37, 20, wh[6])
    cv.set(36, 19, P["red"][3])
    cv.set(37, 18, P["red"][4])

    # Sanitary selector switches & red E-stop on lower right (x=40..42, y=17..22)
    cv.set(40, 17, P["green"][4])
    cv.set(42, 17, P["yellow"][4])
    cv.rect(40, 20, 41, 21, P["red"][3])
    cv.set(40, 20, P["red"][4])

    return cv.img


GENERATORS = [
    ("mo2k-c18-brewery-tank-ss", gen_brewery_tank_ss),
    ("mo2k-c18-bottling-line-f", gen_bottling_line_f),
    ("mo2k-c18-keg-stack-metal", gen_keg_stack_metal),
    ("mo2k-c18-cold-storage-dr", gen_cold_storage_dr),
    ("mo2k-c18-scrap-baler-pr", gen_scrap_baler_pr),
    ("mo2k-c18-scrap-metal-bin", gen_scrap_metal_bin),
    ("mo2k-c18-grain-sacks-pal", gen_grain_sacks_pal),
    ("mo2k-c18-cleanroom-airsh", gen_cleanroom_airsh),
    ("mo2k-c18-coffee-roast-xl", gen_coffee_roast_xl),
    ("mo2k-c18-milk-pasteurize", gen_milk_pasteurize),
]


def build_preview_4x(generated: list[tuple[str, Image.Image]], meta_by_id: dict[str, dict]) -> None:
    cols = 5
    rows = math.ceil(len(generated) / cols)
    cell_w = 300
    cell_h = 264
    header_h = 54
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c18_b08 (Food Factory / Brewery / Rice Mill / Recycling - 10 items, 4x Nearest QA)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, img) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 10
        cy1 = cy0 + cell_h - 10

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 40, 56, 255), outline=(92, 100, 128, 255), width=1)

        # Checkerboard stage area for 4x sprite
        z = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - 10 - z.width) // 2
        sy = cy0 + 18 + (196 - z.height) // 2

        for ty in range(0, z.height, 16):
            for tx in range(0, z.width, 16):
                chk = (56, 54, 72, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 46, 64, 255)
                draw.rectangle(
                    [sx + tx, sy + ty, min(sx + z.width - 1, sx + tx + 15), min(sy + z.height - 1, sy + ty + 15)],
                    fill=chk,
                )
        # Subtle 16px-tile (64px at 4x) grid outline
        draw.rectangle([sx - 1, sy - 1, sx + z.width, sy + z.height], outline=(112, 106, 128, 255), width=1)
        sheet.alpha_composite(z, (sx, sy))

        meta = meta_by_id.get(item_id, {})
        dim_label = f"[{idx + 1:02d}] {item_id}"
        sub_label = f"{meta.get('w', '?')}x{meta.get('h', '?')} tiles ({img.width}x{img.height}px) | Class {meta.get('formClass', 'A')}"
        draw.text((cx0 + 8, cy1 - 34), dim_label, fill=(242, 238, 234, 255), font=font)
        draw.text((cx0 + 8, cy1 - 18), sub_label, fill=(164, 220, 192, 255), font=font)

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = catalog["batches"]["c18_b08"]["items"]
    meta_by_id = {it["id"]: it for it in batch_items}

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, Image.Image]] = []
    for item_id, fn in GENERATORS:
        spec = meta_by_id[item_id]
        img = fn()
        exp_w, exp_h = spec["w"] * 16, spec["h"] * 16
        assert (img.width, img.height) == (exp_w, exp_h), (
            f"{item_id}: size {(img.width, img.height)} != expected {(exp_w, exp_h)}"
        )
        out_p = PIECES_DIR / f"{item_id}.png"
        img.save(out_p, "PNG")
        generated.append((item_id, img))
        print(f"Generated {out_p.name} ({img.width}x{img.height})")

    build_preview_4x(generated, meta_by_id)
    print(f"Wrote 4x QA sheet: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
