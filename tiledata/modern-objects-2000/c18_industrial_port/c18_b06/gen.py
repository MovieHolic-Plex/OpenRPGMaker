#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b06 (에너지·발전소·변전소·신재생·수처리 10종)
Blank-slate 1-Pass pixel-art generator locked to fable-city.json (pv=0, av=0, #000000=0px).
Enforces Form-Class A/B/C 3/4 orthographic physical-depth rules.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tiles_w: int, tiles_h: int) -> None:
        self.w = tiles_w * 16
        self.h = tiles_h * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def border_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(0.01, rx)
                ny = (y - cy) / max(0.01, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.ellipse_fill(cx, cy, rx, ry, outline)
        if rx > 1.0 and ry > 1.0:
            self.ellipse_fill(cx, cy, rx - 1.0, ry - 1.0, fill)


# ---------------------------------------------------------------------------
# 1. mo2k-c18-substation-tr (4x3 = 64x48, Form-Class A)
# Industrial grey HV electrical substation transformer with cooling fin banks
# and tall ceramic porcelain insulator bushings
# ---------------------------------------------------------------------------
def gen_substation_tr() -> Image.Image:
    cv = Canvas(4, 3)  # 64x48
    st = R["steel"]
    cw = R["coolwhite"]
    co = R["concrete"]
    asph = R["asphalt"]
    ch = R["cha"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    ku = R["kuro"]

    # Ground contact shadow (bottom-right offset)
    cv.rect(6, 44, 61, 46, asph[0])
    cv.rect(58, 24, 61, 45, asph[0])
    cv.set(5, 45, asph[0])
    cv.set(61, 43, asph[0])

    # Concrete substation foundation plinth (Class A slab: 3px top + 1px edge + front)
    cv.border_rect(4, 39, 58, 44, co[3], co[0])
    cv.rect(5, 40, 57, 41, co[5])
    cv.hline(5, 57, 42, co[6])
    cv.rect(5, 43, 57, 43, co[2])
    for bx in (10, 22, 40, 52):
        cv.set(bx, 43, co[1])

    # Left & Right radiator cooling fin banks (x=4..14, x=48..58, y=17..41)
    for rx0, rx1, side in ((4, 14, -1), (48, 58, 1)):
        # Top radiator manifold header (6px 3/4 top face: y=17..22)
        cv.border_rect(rx0, 17, rx1, 41, st[2], st[0])
        cv.rect(rx0 + 1, 18, rx1 - 1, 21, st[5])
        cv.hline(rx0 + 1, rx1 - 1, 18, st[4])
        cv.hline(rx0 + 1, rx1 - 1, 22, st[6])  # crisp front edge
        cv.hline(rx0 + 1, rx1 - 1, 23, st[1])  # eave shadow
        # Vertical radiator cooling plates (alternating lit fins & deep slots)
        for fx in range(rx0 + 1, rx1):
            offset = (fx - (rx0 + 1)) % 2
            if offset == 0:
                cv.vline(fx, 24, 39, st[5] if side == -1 else st[4])
                cv.set(fx, 24, st[6])
                cv.set(fx, 20, st[4])  # top fin seam on 3/4 top deck
            else:
                cv.vline(fx, 24, 39, st[1])
                cv.set(fx, 39, st[0])
        # Horizontal tie-bar across radiator fins & bottom manifold
        cv.hline(rx0 + 1, rx1 - 1, 31, st[3])
        cv.hline(rx0 + 1, rx1 - 1, 40, st[3])
        # Connecting upper/lower oil pipes to main tank
        px_conn = 14 if side == -1 else 47
        cv.rect(px_conn, 20, px_conn + 1, 23, st[4])
        cv.hline(px_conn, px_conn + 1, 20, st[6])
        cv.rect(px_conn, 36, px_conn + 1, 39, st[2])

    # Main central HV transformer oil tank (x=15..47, y=14..42)
    # 8px deep 3/4 flat top deck (y=14..21) + 1px front edge (y=22) + eave (y=23) + front (y=24..41)
    cv.border_rect(15, 14, 47, 42, st[3], st[0])
    cv.rect(16, 15, 46, 21, st[5])
    # Top deck inner bolted inspection plate & shading gradient
    cv.rect(18, 16, 44, 20, cw[3])
    cv.hline(16, 46, 15, st[4])
    for bx in range(18, 45, 4):
        cv.set(bx, 16, st[2])
        cv.set(bx, 20, st[2])
    # 1px crisp front lip & 2px under-eave shadow
    cv.hline(16, 46, 22, cw[5])
    cv.hline(16, 46, 23, st[1])
    cv.hline(16, 46, 24, st[2])

    # Front vertical tank face details (y=25..41)
    cv.rect(16, 25, 46, 41, st[3])
    # Left-side light sheen on main tank front
    cv.rect(16, 25, 20, 40, st[4])
    # Vertical structural tank stiffener ribs
    for rib_x in (21, 31, 41):
        cv.vline(rib_x, 24, 41, st[2])
        cv.vline(rib_x + 1, 25, 40, st[5])
        cv.set(rib_x, 41, st[1])

    # Marshalling local control cabinet mounted on front-center (x=24..33, y=27..39)
    cv.border_rect(24, 27, 33, 39, cw[3], st[0])
    cv.hline(25, 32, 28, cw[5])
    cv.vline(25, 28, 38, cw[4])
    # High-voltage yellow warning triangle badge inside cabinet door
    cv.rect(27, 30, 30, 33, yl[4])
    cv.set(28, 29, yl[4])
    cv.set(29, 29, yl[4])
    cv.set(28, 31, ku[0])
    cv.set(29, 32, ku[0])
    # Cabinet latch & small status indicator
    cv.set(31, 35, st[1])
    cv.set(26, 36, rd[4])

    # Oil temperature & pressure round analog dials on right panel (x=35..40)
    cv.rect(35, 27, 38, 30, st[1])
    cv.rect(36, 28, 37, 29, cw[5])
    cv.set(37, 28, rd[3])
    # Nameplate & grounding copper busbar strip at lower right
    cv.rect(35, 33, 40, 35, ku[2])
    cv.hline(36, 39, 34, cw[4])
    cv.vline(44, 34, 42, ch[5])
    cv.set(44, 42, yl[4])

    # Cylindrical oil conservator expansion drum elevated on upper-left brackets (x=6..19, y=7..13)
    # Positioned left of the x=21 HV bushing so the drum & sight glass are 100% unobstructed!
    cv.vline(9, 13, 17, st[1])
    cv.vline(17, 13, 15, st[1])
    cv.border_rect(6, 7, 19, 13, st[4], st[0])
    cv.hline(7, 18, 8, cw[5])
    cv.hline(7, 18, 9, cw[4])
    cv.hline(7, 18, 10, st[5])
    cv.hline(7, 18, 11, st[3])
    cv.hline(7, 18, 12, st[2])
    # Oil-level sight glass on left end-cap of conservator
    cv.vline(7, 8, 12, gl[4])
    cv.set(7, 9, gl[6])
    # Buchholz relay pipe connecting conservator down to main tank deck
    cv.hline(16, 18, 14, st[3])
    cv.set(17, 13, rd[3])

    # Three tall HV brown-glazed porcelain ribbed insulator bushings (x=21, 32, 42)
    for bx in (21, 32, 42):
        # Mounting flange turret on top deck (elliptical base)
        cv.rect(bx - 2, 15, bx + 2, 18, st[2])
        cv.rect(bx - 1, 16, bx + 1, 17, st[5])
        cv.set(bx - 2, 17, st[0])
        cv.set(bx + 2, 17, st[0])
        # Tall ribbed ceramic porcelain column (y=4..15)
        for py in range(4, 16):
            is_shed = (py % 2 == 0)
            if is_shed:
                # Wide porcelain weather-shed disc
                cv.set(bx - 3, py, ch[1])
                cv.set(bx - 2, py, ch[5])
                cv.set(bx - 1, py, ch[6])
                cv.set(bx, py, ch[4])
                cv.set(bx + 1, py, ch[3])
                cv.set(bx + 2, py, ch[1])
            else:
                # Narrower ceramic core waist
                cv.set(bx - 2, py, ch[0])
                cv.set(bx - 1, py, ch[4])
                cv.set(bx, py, ch[3])
                cv.set(bx + 1, py, ch[1])
        # Top silver corona shield ring & copper HV terminal stud (y=1..3)
        cv.hline(bx - 2, bx + 1, 3, cw[4])
        cv.set(bx - 1, 3, cw[5])
        cv.vline(bx, 1, 2, yl[4])
        cv.set(bx - 1, 1, yl[5])

    # Two compact LV white-porcelain secondary bushings on front-top deck (x=26, 37)
    for sx in (26, 37):
        cv.rect(sx - 1, 17, sx + 1, 20, cw[2])
        cv.vline(sx, 15, 19, cw[5])
        cv.hline(sx - 1, sx + 1, 16, cw[4])
        cv.hline(sx - 1, sx + 1, 18, cw[4])
        cv.set(sx, 14, ch[5])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c18-battery-ess-cab (4x3 = 64x48, Form-Class A)
# Sleek white-and-emerald grid-scale ESS battery bank cabinet with glowing
# cyan charge bar and cooling louvers
# ---------------------------------------------------------------------------
def gen_battery_ess_cab() -> Image.Image:
    cv = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    gr = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    yl = R["yellow"]
    rd = R["red"]

    # Ground contact shadow
    cv.rect(6, 44, 61, 46, asph[0])
    cv.rect(59, 14, 61, 45, asph[0])

    # Heavy dark-steel container skid base & forklift pockets (y=41..44)
    cv.border_rect(4, 41, 59, 44, ku[2], ku[0])
    cv.hline(5, 58, 41, ku[4])
    for pk in (12, 24, 38, 50):
        cv.rect(pk, 42, pk + 3, 43, ku[0])

    # Main Class A container body (x=4..59, y=6..41)
    # 9px deep 3/4 roof deck (y=6..14) + 1px bright lip (y=15) + 1px eave shadow (y=16)
    cv.border_rect(4, 6, 59, 41, cw[4], cw[0])

    # Emerald green roof perimeter collar on 3/4 top deck
    cv.rect(5, 7, 58, 14, gr[3])
    cv.hline(5, 58, 7, gr[2])
    # Inner sleek white modular roof slab (x=7..56, y=8..13)
    cv.rect(7, 8, 56, 13, wh[5])
    cv.hline(7, 56, 13, wh[6])
    # Modular roof seam lines
    for sx in (19, 31, 44):
        cv.vline(sx, 8, 13, cw[2])

    # Twin recessed circular rooftop HVAC exhaust fan grilles (elliptical 3/4)
    for fcx in (25, 50):
        cv.ellipse_ring(fcx, 10.5, 4.5, 2.2, ku[2], st[1])
        cv.hline(fcx - 3, fcx + 3, 10, st[4])
        cv.vline(fcx, 9, 12, st[4])
        cv.set(fcx, 10, cw[5])
    # Solar telemetry antenna puck on left roof
    cv.rect(11, 9, 14, 11, ku[3])
    cv.hline(11, 14, 9, st[5])

    # Crisp 1px front roof edge + under-eave shadow + emerald clean-tech fascia band
    cv.hline(5, 58, 15, wh[6])
    cv.hline(5, 58, 16, cw[1])
    cv.rect(5, 17, 58, 19, gr[3])
    cv.hline(5, 58, 17, gr[4])
    cv.hline(5, 58, 19, gr[1])
    # Corner ISO container castings in emerald/dark steel
    for cx0 in (4, 57):
        cv.rect(cx0, 6, cx0 + 2, 8, gr[2])
        cv.rect(cx0, 15, cx0 + 2, 17, gr[4])

    # Front vertical elevation (y=20..40): 4 sleek bays
    cv.rect(5, 20, 58, 40, cw[4])

    # Bay 1 (x=6..18): BMS Monitoring, Glowing Cyan Charge Bar & Emergency Controls
    cv.border_rect(6, 21, 18, 39, cw[3], cw[1])
    cv.vline(7, 22, 38, wh[5])
    # Dark glass OLED status bezel (x=8..16, y=22..32)
    cv.border_rect(8, 22, 16, 32, gl[0], ku[0])
    # Glowing cyan/teal vertical & horizontal charge battery bar inside glass
    cv.rect(9, 24, 15, 25, gl[6])   # top 100% cyan bar
    cv.rect(9, 27, 14, 28, tl[5])   # 85% bar
    cv.rect(9, 30, 15, 30, gr[4])   # active grid link line
    cv.set(15, 27, gl[2])
    # Status LEDs & red emergency mushroom stop
    cv.set(9, 34, gr[5])
    cv.set(11, 34, gl[5])
    cv.rect(14, 33, 16, 35, yl[4])
    cv.set(15, 34, rd[4])
    # Lower intake vents on BMS door
    for vy in (36, 38):
        cv.hline(8, 16, vy, st[2])

    # Bays 2, 3, 4: High-density LiFePO4 battery rack enclosure doors
    bay_ranges = [(20, 31), (33, 44), (46, 57)]
    for idx, (bx0, bx1) in enumerate(bay_ranges):
        cv.border_rect(bx0, 21, bx1, 39, wh[5], cw[1])
        # Left highlight bevel & subtle right shading
        cv.vline(bx0 + 1, 22, 38, wh[6])
        cv.vline(bx1 - 1, 22, 38, cw[3])
        # Emerald clean-tech vertical accent bar + glowing cyan SOC pill
        cv.vline(bx0 + 2, 22, 38, gr[3])
        cv.vline(bx0 + 2, 24, 29, gl[5])
        cv.set(bx0 + 2, 24, gl[6])
        # Upper & lower precision cooling louver banks
        for ly in (23, 25, 27):
            cv.hline(bx0 + 4, bx1 - 2, ly, cw[1])
            cv.hline(bx0 + 4, bx1 - 2, ly + 1, wh[6])
        for ly in (34, 36):
            cv.hline(bx0 + 4, bx1 - 2, ly, cw[1])
            cv.hline(bx0 + 4, bx1 - 2, ly + 1, cw[3])
        # Recessed paddle latch handle
        cv.rect(bx1 - 3, 29, bx1 - 2, 32, st[1])
        cv.set(bx1 - 3, 30, st[5])
        # Yellow HV lightning hazard diamond on middle panel
        if idx == 1:
            cv.rect(bx0 + 5, 30, bx0 + 7, 32, yl[4])
            cv.set(bx0 + 6, 31, ku[1])

    # Vertical bay separator gaskets
    for gx in (19, 32, 45):
        cv.vline(gx, 20, 40, cw[1])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c18-solar-tracker-g (3x3 = 48x48, Form-Class C)
# Industrial ground-mounted dual-axis pedestal solar power array angled
# crisply with deep-blue crystalline photovoltaic cells
# ---------------------------------------------------------------------------
def gen_solar_tracker_g() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    co = R["concrete"]
    asph = R["asphalt"]
    ku = R["kuro"]
    or_ = R["orange"]
    gr = R["green"]

    # Projected ground shadow of elevated solar panel & mast (proves open clearance!)
    cv.rect(10, 41, 43, 45, asph[0])
    cv.rect(12, 39, 41, 41, asph[1])
    cv.hline(14, 39, 46, asph[0])

    # Concrete cylindrical/octagonal ground pier footing (x=17..30, y=38..44)
    cv.ellipse_ring(23.5, 42.0, 7.0, 2.5, co[2], co[0])
    cv.ellipse_ring(23.5, 39.5, 6.5, 2.2, co[5], co[1])
    cv.hline(19, 28, 41, co[3])
    for bx in (19, 22, 25, 28):
        cv.set(bx, 40, st[1])

    # Central heavy galvanized cylindrical pedestal post (x=21..26, y=26..39)
    cv.rect(21, 26, 26, 39, st[3])
    cv.vline(21, 26, 39, st[0])
    cv.vline(22, 26, 39, st[5])
    cv.vline(23, 26, 39, cw[5])
    cv.vline(25, 26, 39, st[2])
    cv.vline(26, 26, 39, st[0])

    # Dual-axis azimuth slewing gear ring & hydraulic tilt actuator + string inverter box
    cv.border_rect(19, 27, 28, 30, st[4], st[0])
    cv.hline(20, 27, 28, cw[4])
    # Diagonal hydraulic actuator arm on left-rear
    cv.line(18, 24, 21, 32, st[1])
    cv.line(19, 24, 22, 32, or_[4])
    # String inverter box bolted cleanly to right side of pedestal (x=26..31, y=31..36)
    cv.hline(25, 27, 33, st[2])
    cv.hline(25, 27, 35, st[1])
    cv.border_rect(27, 31, 31, 36, cw[3], st[0])
    cv.set(28, 32, cw[5])
    cv.set(29, 33, gr[4])
    # DC conduit cable looping neatly from array into inverter
    cv.line(29, 29, 29, 31, ku[1])

    # Tilted rectangular solar PV array (x=3..44, y=5..29)
    # Class C thin rigid frame: crisp silver-aluminum bezel + 2px lower front thickness lip (y=28..29)
    # Outer dark outline
    cv.border_rect(3, 5, 44, 27, cw[4], st[0])
    # Top & inner anodized silver frame highlight
    cv.hline(4, 43, 6, wh[6])
    cv.vline(4, 6, 26, wh[5])
    cv.vline(43, 6, 26, st[4])
    cv.hline(4, 43, 26, wh[6])  # bright front edge of aluminum frame
    # 2px physical underside edge thickness of tilted aluminum module frame (y=27..28)
    cv.hline(3, 44, 27, st[3])
    cv.hline(3, 44, 28, st[1])
    cv.hline(4, 43, 29, ku[0])
    # Mounting torque-tube crossbeam peeking right beneath center edge
    cv.rect(14, 29, 33, 30, st[2])
    cv.hline(15, 32, 29, st[4])

    # Deep-blue monocrystalline photovoltaic cell field (x=5..42, y=7..25 -> 38x19 px)
    cv.rect(5, 7, 42, 25, nv[1])

    # 4 columns x 3 rows of solar PV sub-modules separated by crisp silver busbars
    col_splits = [14, 23, 33]
    row_splits = [13, 19]

    # Rich crystalline silicon cell shading + diagonal sky reflection sheen
    for py in range(7, 26):
        for px in range(5, 43):
            diag = (px - 5) + (py - 7) * 1.4
            if 7 <= diag <= 13:
                cv.set(px, py, gl[4])
            elif 13 < diag <= 18:
                cv.set(px, py, bl[3])
            elif 26 <= diag <= 29:
                cv.set(px, py, bl[3])
            else:
                # Subtle crystalline wafer micro-checker tone
                cv.set(px, py, bl[2] if ((px // 3 + py // 2) % 2 == 0) else nv[2])

    # Fine vertical micro-busbar fingers inside cells
    for fx in range(8, 42, 3):
        if fx not in col_splits:
            for fy in range(7, 26):
                if fy not in row_splits:
                    cur = cv.get(fx, fy)
                    cv.set(fx, fy, gl[5] if cur in (gl[4], bl[3]) else bl[3])

    # Main silver module frame dividers (busbars)
    for cx in col_splits:
        cv.vline(cx, 7, 25, cw[3])
    for ry in row_splits:
        cv.hline(5, 42, ry, cw[3])

    # Crisp white diamond wafer backsheet corner nodes at intersections
    for cx in col_splits:
        for ry in row_splits:
            cv.set(cx, ry, wh[6])
            cv.set(cx - 1, ry, gl[5])
            cv.set(cx + 1, ry, gl[5])

    # Top-left bright specular highlight glint on glass laminate
    cv.hline(6, 11, 8, gl[6])
    cv.hline(6, 9, 9, gl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c18-hydrogen-tank-h (4x2 = 64x32, Form-Class A)
# Clean futuristic white-and-cyan horizontally stacked high-pressure hydrogen
# storage cylinders labeled 'H2' inside a steel frame
# ---------------------------------------------------------------------------
def gen_hydrogen_tank_h() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]

    # Ground contact shadow
    cv.rect(5, 29, 61, 30, asph[0])
    cv.rect(59, 9, 61, 29, asph[0])

    # Heavy industrial ISO steel skid frame base (y=26..29)
    cv.border_rect(3, 26, 59, 29, ku[2], ku[0])
    cv.hline(4, 58, 26, st[4])
    for fx in (11, 25, 39, 51):
        cv.rect(fx, 27, fx + 2, 28, ku[0])

    # Class A 3/4 Top Steel Skid Roof Frame & Rear Cylinder Stack (y=2..8)
    # 5px 3/4 top frame perimeter (y=2..6) showing open frame + rear cylinder top!
    cv.border_rect(3, 2, 59, 7, st[3], st[0])
    cv.rect(4, 3, 58, 5, st[5])
    cv.hline(4, 58, 6, cw[5])  # crisp front top rail highlight
    cv.hline(4, 58, 7, st[1])  # under-rail shadow

    # Rear-row top hydrogen cylinder peeking inside upper 3/4 frame window (x=8..47, y=3..6)
    cv.rect(8, 3, 47, 5, cw[4])
    cv.hline(9, 46, 4, wh[6])
    # Cyan shoulder stripes on rear cylinder
    cv.rect(9, 3, 12, 5, tl[4])
    cv.rect(43, 3, 46, 5, tl[4])

    # Interior dark frame cavity behind stacked front cylinders
    cv.rect(5, 8, 57, 25, ku[1])

    # Helper to draw one glossy horizontal Type-IV composite H2 cylinder
    def draw_h2_cylinder(y0: int, h: int, with_label: bool) -> None:
        # Hemispherical cyan composite end-caps (x=7..11 and x=44..48)
        body_x0, body_x1 = 10, 45
        # Shading rows across cylinder height (h=8 or 9)
        shades_wh = [cw[2], cw[4], wh[6], wh[6], wh[5], cw[4], cw[2], cw[1], st[1]]
        shades_tl = [tl[1], tl[3], gl[6], tl[5], tl[4], tl[3], tl[2], tl[1], tl[0]]
        for dy in range(h):
            py = y0 + dy
            sw = shades_wh[min(dy, len(shades_wh) - 1)]
            stl = shades_tl[min(dy, len(shades_tl) - 1)]
            inset = 1 if (dy == 0 or dy == h - 1) else 0
            # Left cyan dome
            cv.hline(7 + inset, 12, py, stl)
            # Main white composite body
            cv.hline(12, 43, py, sw)
            # Right cyan dome + stainless neck boss
            cv.hline(43, 48 - inset, py, stl)
        # Top & bottom subtle cylinder contour lines
        cv.hline(8, 47, y0, cw[1])
        cv.hline(8, 47, y0 + h - 1, ku[0])
        # Vertical cyan hazard ring bands & black composite saddle straps
        for sx in (13, 42):
            cv.vline(sx, y0 + 1, y0 + h - 2, tl[3])
            cv.set(sx, y0 + 2, gl[5])
        for clamp_x in (17, 37):
            cv.rect(clamp_x, y0, clamp_x + 1, y0 + h - 1, ku[2])
            cv.set(clamp_x, y0 + 2, st[4])
        # Stainless neck valve plug at right end (x=48..50)
        mid_y = y0 + h // 2
        cv.rect(48, mid_y - 1, 50, mid_y + 1, st[4])
        cv.set(49, mid_y - 1, cw[5])

        if with_label:
            # Crisp 'H2' clean-tech cyan/navy stencil centered at x=23..31
            ly = y0 + 2
            # 'H' (4px wide: x=23..26, y=ly..ly+4)
            cv.vline(23, ly, ly + 4, tl[1])
            cv.vline(26, ly, ly + 4, tl[1])
            cv.hline(24, 25, ly + 2, tl[1])
            # '2' (4px wide: x=28..31, y=ly..ly+4)
            cv.hline(28, 31, ly, tl[2])
            cv.set(31, ly + 1, tl[2])
            cv.hline(28, 31, ly + 2, tl[2])
            cv.set(28, ly + 3, tl[2])
            cv.hline(28, 31, ly + 4, tl[2])
            # Tiny cyan clean-energy diamond next to H2
            cv.rect(19, ly + 1, 20, ly + 2, gl[5])

    # Upper front cylinder (y=8..16, h=9) with H2 badge, lower front cylinder (y=17..25, h=9)
    draw_h2_cylinder(8, 9, True)
    draw_h2_cylinder(17, 9, True)

    # Right-side High-Pressure Stainless Manifold & Telemetry Bay (x=50..57, y=8..25)
    cv.border_rect(50, 8, 57, 25, cw[3], st[1])
    cv.rect(51, 9, 56, 24, ku[2])
    # Braided stainless high-pressure vertical header pipe & cross-tees
    cv.vline(52, 10, 24, cw[5])
    cv.hline(50, 52, 12, st[4])
    cv.hline(50, 52, 21, st[4])
    # Twin round white pressure gauges
    cv.rect(54, 10, 55, 11, wh[6])
    cv.set(55, 10, rd[3])
    cv.rect(54, 14, 55, 15, wh[6])
    cv.set(54, 14, tl[3])
    # Cyan/red shutoff valve wheels & green status LED
    cv.rect(54, 18, 55, 19, gl[5])
    cv.rect(54, 21, 55, 22, rd[4])
    cv.set(52, 9, gr[5])

    # Vertical steel skid frame uprights (front left, center divider strut, right)
    for px0 in (3, 58):
        cv.rect(px0, 6, px0 + 1, 26, st[4])
        cv.vline(px0, 2, 29, st[0])
    # Yellow/black safety bumper corners at base
    for bx in (4, 57):
        cv.set(bx, 25, yl[4])
        cv.set(bx, 24, ku[0])
        cv.set(bx, 23, yl[4])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c18-boiler-furnace (3x3 = 48x48, Form-Class A)
# Heavy matte-blue horizontal industrial steam boiler furnace with bright red
# burner head, pressure dial, and insulated flue pipe
# ---------------------------------------------------------------------------
def gen_boiler_furnace() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    tl_b = R["tile"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    ku = R["kuro"]
    asph = R["asphalt"]

    # Ground contact shadow
    cv.rect(6, 43, 45, 46, asph[0])
    cv.rect(42, 28, 45, 44, asph[0])

    # Heavy steel I-beam skid base & Twin Saddle Cradles (y=37..44)
    cv.border_rect(5, 41, 42, 44, ku[2], ku[0])
    cv.hline(6, 41, 41, st[3])
    for sx in (9, 27):
        cv.border_rect(sx, 36, sx + 5, 42, ku[3], ku[0])
        cv.hline(sx + 1, sx + 4, 40, st[3])

    # Insulated stainless vertical flue exhaust chimney at rear-left top (x=9..16, y=2..16)
    cv.rect(9, 4, 16, 16, st[3])
    cv.vline(9, 4, 16, st[0])
    cv.vline(10, 4, 16, st[5])
    cv.vline(11, 4, 16, cw[5])
    cv.vline(14, 4, 16, st[2])
    cv.vline(16, 4, 16, st[0])
    cv.hline(10, 15, 10, st[1])  # clamping ring
    # 4px tall 3/4 elliptical open flue top cap (y=2..5)
    cv.ellipse_ring(12.5, 3.5, 4.0, 1.8, ku[0], st[1])
    cv.hline(10, 15, 5, cw[5])  # bright front rim of flue

    # Top steam header manifold & brass safety relief valve + round steam pressure gauge
    # Steam dome (x=19..26, y=9..14) with elliptical 3/4 top
    cv.border_rect(19, 10, 26, 15, tl_b[3], nv[0])
    cv.ellipse_ring(22.5, 10.0, 3.8, 1.6, tl_b[5], nv[0])
    # Brass safety pop-off valve & steam pipe (x=21..22, y=5..9)
    cv.vline(21, 5, 9, yl[3])
    cv.vline(22, 6, 9, yl[5])
    cv.hline(22, 24, 6, st[4])
    # Large white round analog pressure gauge (x=28..32, y=7..11)
    cv.vline(30, 11, 14, yl[3])
    cv.border_rect(28, 6, 32, 10, wh[6], st[0])
    cv.set(30, 8, rd[3])
    cv.set(31, 7, rd[3])

    # Main Horizontal Cylindrical Matte-Blue Boiler Shell (x=4..38, y=13..38)
    # 26px tall cylinder with unmistakable broad lit 3/4 upper crown (y=14..21)
    drum_ramp = [
        nv[0],      # 13 top outline
        tl_b[4],    # 14 far top curve
        tl_b[5],    # 15 upper lit crown
        tl_b[6],    # 16 bright 3/4 top highlight
        tl_b[6],    # 17 bright 3/4 top highlight
        tl_b[5],    # 18 upper lit
        bl[4],      # 19 upper-front transition
        bl[3],      # 20
        tl_b[4],    # 21
        tl_b[3],    # 22 mid cylinder
        tl_b[3],    # 23
        bl[2],      # 24
        tl_b[2],    # 25
        tl_b[2],    # 26
        tl_b[1],    # 27 lower belly
        tl_b[1],    # 28
        nv[1],      # 29 core shadow
        nv[1],      # 30 core shadow
        tl_b[0],    # 31
        tl_b[1],    # 32 subtle floor bounce
        tl_b[1],    # 33
        nv[1],      # 34
        nv[0],      # 35
        ku[0],      # 36 bottom outline
    ]
    for dy, col in enumerate(drum_ramp):
        py = 13 + dy
        inset = 2 if dy in (0, len(drum_ramp) - 1) else (1 if dy in (1, len(drum_ramp) - 2) else 0)
        cv.hline(4 + inset, 35 - inset, py, col)

    # Left curved end-bell of horizontal drum
    for py in range(15, 35):
        cv.set(4, py, nv[0])
        cv.set(5, py, tl_b[2] if py < 25 else nv[1])

    # Three brushed stainless-steel expansion jacketing straps wrapping the drum
    for bx in (11, 20, 28):
        cv.vline(bx, 14, 35, st[2])
        cv.vline(bx + 1, 14, 35, st[5])
        cv.set(bx + 1, 16, cw[5])
        cv.set(bx + 1, 17, cw[5])
        cv.set(bx + 1, 30, st[1])

    # Bolted Front Circular Boiler Head Door (clean dark-rimmed slate/navy 3/4 ellipse at x=31..40, y=14..35)
    cv.ellipse_ring(35.5, 24.5, 5.2, 10.5, nv[1], nv[0])
    cv.ellipse_ring(35.5, 24.5, 4.0, 9.0, tl_b[2], tl_b[4])
    # Neat discrete flange bolts on front boiler head
    for bx, by in ((35, 15), (38, 17), (33, 17), (32, 24), (33, 32), (35, 34)):
        cv.set(bx, by, st[5])

    # Water-level sight-glass column mounted on front-left of head (x=25..27, y=21..30)
    cv.border_rect(24, 21, 27, 30, st[1], ku[0])
    cv.vline(25, 22, 25, cw[5])
    cv.vline(25, 26, 29, gl_c := R["glass"][5])
    cv.set(26, 22, rd[3])
    cv.set(26, 29, rd[3])

    # Vivid Crimson Forced-Draft Gas Burner Head & Blower Snail protruding from front head (x=33..45, y=21..36)
    # Burner blast tube & housing (3/4 top + front)
    cv.border_rect(33, 22, 43, 33, rd[3], rd[0])
    cv.rect(34, 23, 42, 25, rd[4])
    cv.hline(34, 42, 23, rd[5])  # 3/4 lit top of burner housing
    # Blower snail volute on right side (x=40..45, y=24..34)
    cv.ellipse_ring(42.5, 29.0, 3.0, 4.5, rd[3], rd[0])
    cv.ellipse_fill(42.5, 28.0, 1.8, 2.5, rd[4])
    cv.set(42, 29, st[5])  # motor hub
    # Glowing amber flame observation peephole window!
    cv.border_rect(35, 26, 38, 29, or_[4], ku[0])
    cv.set(36, 27, yl[5])
    cv.set(37, 28, or_[5])
    # Yellow gas supply train pipe & red shutoff valve descending at right-front
    cv.vline(37, 33, 41, yl[4])
    cv.vline(38, 33, 41, yl[2])
    cv.rect(36, 36, 39, 37, rd[4])

    # Local grey electrical burner control box on boiler side (x=14..19, y=22..29)
    cv.border_rect(14, 22, 19, 29, cw[3], ku[0])
    cv.hline(15, 18, 23, cw[5])
    cv.set(16, 25, R["green"][4])
    cv.set(17, 25, rd[4])
    cv.hline(15, 18, 27, st[2])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c18-water-pump-skid (3x2 = 48x32, Form-Class A)
# Industrial steel-skid mounted twin blue electric centrifugal water pumps
# connected to flanged pipes and red check valves
# ---------------------------------------------------------------------------
def gen_water_pump_skid() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    ku = R["kuro"]
    asph = R["asphalt"]
    gr = R["green"]

    # Ground contact shadow
    cv.rect(4, 29, 46, 30, asph[0])
    cv.rect(44, 21, 46, 29, asph[0])

    # Class A Heavy Steel Skid Platform Base (x=2..44, y=18..29)
    # 7px deep 3/4 diamond-plate top deck (y=18..24) + 1px front lip (y=25) + front I-beam (y=26..29)
    cv.border_rect(2, 18, 44, 29, st[3], ku[0])
    cv.rect(3, 19, 43, 24, st[4])
    # Diamond-plate pixel texture on 3/4 top skid deck
    for py in range(19, 25):
        for px in range(4, 43, 3):
            ox = px + (py % 2)
            if ox < 43:
                cv.set(ox, py, st[5])
    cv.hline(3, 43, 25, cw[5])  # 1px crisp front edge of skid
    cv.hline(3, 43, 26, ku[1])  # eave shadow
    cv.rect(3, 27, 43, 28, ku[3])
    # Yellow lifting lug pads at skid corners
    for lx in (4, 41):
        cv.rect(lx, 27, lx + 1, 28, yl[4])

    # Overhead horizontal stainless discharge header manifold pipe (x=4..43, y=5..9)
    cv.hline(4, 43, 5, st[0])
    cv.hline(4, 43, 6, cw[5])
    cv.hline(4, 43, 7, st[5])
    cv.hline(4, 43, 8, st[3])
    cv.hline(4, 43, 9, st[0])
    # End flanges on horizontal header pipe (x=4..5 and x=42..43)
    for fx in (4, 42):
        cv.border_rect(fx, 4, fx + 1, 10, st[4], st[0])
        cv.set(fx, 5, cw[5])

    # Draw twin parallel royal-blue centrifugal water pump assemblies (left x=6, right x=25)
    for idx, px0 in enumerate((6, 25)):
        # Dark cast mounting pedestal feet on skid deck
        cv.rect(px0 + 1, 21, px0 + 14, 23, ku[1])

        # 1) Finned TEFC Royal-Blue Electric Motor (x=px0..px0+8, y=13..22)
        cv.border_rect(px0, 13, px0 + 8, 22, bl[3], nv[0])
        cv.hline(px0 + 1, px0 + 7, 14, bl[5])  # lit top crown
        cv.hline(px0 + 1, px0 + 7, 15, bl[4])
        # Horizontal cooling fins along motor body
        for fy in (17, 19, 21):
            cv.hline(px0 + 1, px0 + 7, fy, nv[2])
            cv.hline(px0 + 1, px0 + 7, fy - 1, bl[4])
        # Motor top terminal junction box (3/4 top cap)
        cv.border_rect(px0 + 2, 11, px0 + 6, 14, bl[4], nv[0])
        cv.hline(px0 + 3, px0 + 5, 12, bl[5])

        # 2) Yellow OSHA shaft-coupling safety guard (x=px0+8..px0+10, y=15..21)
        cv.border_rect(px0 + 8, 15, px0 + 10, 21, yl[4], ku[0])
        cv.set(px0 + 9, 16, yl[5])

        # 3) Centrifugal Volute Pump Snail Casing (x=px0+10..px0+15, y=13..22)
        cv.border_rect(px0 + 10, 13, px0 + 15, 22, bl[2], nv[0])
        cv.rect(px0 + 11, 14, px0 + 14, 15, bl[5])
        cv.rect(px0 + 11, 16, px0 + 14, 20, bl[3])
        # Front suction pipe flange nozzle with bolts (protruding forward)
        cv.border_rect(px0 + 11, 16, px0 + 15, 21, st[4], st[0])
        cv.rect(px0 + 12, 17, px0 + 14, 19, ku[1])
        cv.set(px0 + 12, 17, cw[5])

        # 4) Vertical riser pipe + Crimson Red Check Valve & Handwheel Gate Valve (y=9..13)
        rx = px0 + 12
        cv.rect(rx - 1, 9, rx + 1, 13, st[4])
        cv.vline(rx - 1, 9, 13, cw[5])
        cv.vline(rx + 1, 9, 13, st[1])
        # Crimson red check valve body & side handwheel
        cv.border_rect(rx - 2, 10, rx + 2, 12, rd[3], rd[0])
        cv.set(rx - 1, 11, rd[5])
        cv.vline(rx + 3, 9, 13, rd[4])
        cv.set(rx + 2, 11, rd[3])

        # 5) Crisp round white pressure dial gauge mounted above overhead header (y=1..5)
        gx = px0 + 6
        cv.vline(gx, 4, 5, yl[3])
        cv.rect(gx - 1, 1, gx + 2, 4, st[0])
        cv.rect(gx, 1, gx + 1, 4, st[1])
        cv.rect(gx, 2, gx + 1, 3, wh[6])
        cv.set(gx + 1, 2, rd[3])

    # Compact stainless local pump controller pillar at center-back (x=21..24, y=10..19)
    cv.border_rect(21, 10, 24, 19, cw[3], st[0])
    cv.hline(22, 23, 11, wh[6])
    cv.set(22, 13, gr[4])
    cv.set(23, 13, gr[4])
    cv.set(22, 15, rd[4])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c18-silo-grain-mini (2x4 = 32x64, Form-Class A)
# Tall gleaming silver cylindrical factory raw-material storage silo tank
# tapering to a bottom discharge hopper on steel legs
# ---------------------------------------------------------------------------
def gen_silo_grain_mini() -> Image.Image:
    cv = Canvas(2, 4)  # 32x64
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    co = R["concrete"]
    ku = R["kuro"]
    asph = R["asphalt"]
    or_ = R["orange"]
    yl = R["yellow"]
    rd = R["red"]

    # Ground contact shadow
    cv.rect(5, 59, 29, 62, asph[0])
    cv.rect(27, 54, 30, 61, asph[0])

    # Concrete foundation pad (Class A slab: x=3..28, y=54..60)
    cv.border_rect(3, 54, 28, 60, co[3], co[0])
    cv.rect(4, 55, 27, 57, co[5])
    cv.hline(4, 27, 58, co[6])
    cv.hline(4, 27, 59, co[2])

    # Rear recessed structural steel legs & X-bracing (dark for 3/4 depth)
    cv.rect(8, 39, 9, 55, st[1])
    cv.rect(21, 39, 22, 55, st[1])
    cv.line(9, 43, 21, 53, st[1])
    cv.line(21, 43, 9, 53, st[1])

    # Tapering Conical Stainless Discharge Hopper (y=38..52, tapering from x=5..26 down to x=13..18)
    for py in range(38, 53):
        t = (py - 38) / 14.0
        half_w = int(round(10.5 * (1.0 - t) + 2.5 * t))
        cx = 15.5
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for px in range(x0, x1 + 1):
            if px == x0 or px == x1:
                cv.set(px, py, st[0])
            else:
                rel = (px - x0) / max(1, (x1 - x0))
                if rel < 0.22:
                    cv.set(px, py, st[3])
                elif rel < 0.45:
                    cv.set(px, py, cw[5])
                elif rel < 0.70:
                    cv.set(px, py, st[4])
                else:
                    cv.set(px, py, st[2])

    # Bottom rotary airlock discharge valve & orange butterfly actuator (x=13..18, y=51..55)
    cv.border_rect(13, 51, 18, 55, st[3], st[0])
    cv.hline(12, 19, 51, cw[4])  # flange
    cv.rect(17, 52, 20, 54, or_[4])
    cv.set(18, 52, yl[5])

    # Front Structural H-Beam Support Legs (bright & anchored lower on pad: x=5..7, x=24..26)
    for lx in (5, 24):
        cv.rect(lx, 38, lx + 2, 57, st[3])
        cv.vline(lx, 38, 57, st[0])
        cv.vline(lx + 1, 38, 57, cw[4] if lx == 5 else st[4])
        cv.vline(lx + 2, 38, 57, st[1])
        # Base plate bolted to concrete pad
        cv.rect(lx - 1, 56, lx + 3, 57, st[2])
        cv.hline(lx - 1, lx + 3, 56, st[5])

    # Main Gleaming Brushed Stainless-Steel Cylindrical Barrel (x=5..26, y=10..38)
    # 22px wide cylinder with specular reflection band
    cyl_cols = [
        st[0],   # 5 outline
        st[3],   # 6 left edge
        st[4],   # 7
        cw[4],   # 8
        cw[5],   # 9 specular shoulder
        wh[6],   # 10 mirror highlight
        wh[6],   # 11 mirror highlight
        cw[5],   # 12
        cw[4],   # 13
        st[5],   # 14
        st[4],   # 15 mid silver
        st[4],   # 16
        st[3],   # 17
        st[3],   # 18
        st[2],   # 19 core shadow
        st[2],   # 20 core shadow
        st[1],   # 21 deep shadow
        st[2],   # 22 rim bounce
        st[3],   # 23 rim bounce
        st[2],   # 24
        st[1],   # 25
        st[0],   # 26 outline
    ]
    for py in range(10, 39):
        for dx, c in enumerate(cyl_cols):
            cv.set(5 + dx, py, c)

    # Curved horizontal welded panel seam rings (slight 3/4 downward arc!)
    for sy in (17, 24, 31, 38):
        for px in range(6, 26):
            arc = 1 if (9 <= px <= 22) else 0
            cv.set(px, sy + arc, st[2])
            if 9 <= px <= 14:
                cv.set(px, sy + arc + 1, wh[6])

    # Nameplate & level sensor Sight Window on front of silo barrel
    cv.border_rect(12, 26, 17, 29, R["blue"][3], st[0])
    cv.hline(13, 16, 27, wh[6])
    # Level indicator pods
    cv.rect(9, 20, 10, 21, yl[4])
    cv.rect(9, 34, 10, 35, yl[4])

    # 3/4 Conical-Domed Elliptical Silo Roof Cap (y=4..12 -> 9px tall! Never a flat band!)
    # Base ellipse ring of roof at y=9..12
    cv.ellipse_ring(15.5, 10.0, 11.0, 3.2, cw[4], st[0])
    # Conical dome rising smoothly to apex turret at y=4
    for ry in range(4, 11):
        t = (ry - 4) / 6.0  # 0 at apex, 1 at rim
        rx = 3.5 + 7.2 * t
        for px in range(int(15.5 - rx), int(15.5 + rx) + 1):
            rel = (px - (15.5 - rx)) / max(1.0, 2 * rx)
            if px == int(15.5 - rx) or px == int(15.5 + rx):
                cv.set(px, ry, st[0])
            elif rel < 0.42:
                cv.set(px, ry, wh[6] if rel > 0.18 else cw[5])
            elif rel < 0.72:
                cv.set(px, ry, cw[4])
            else:
                cv.set(px, ry, st[3])
    # Crisp front elliptical roof eave highlight & under-rim shadow (y=11..13)
    for px in range(6, 26):
        arc = 1 if (8 <= px <= 23) else 0
        cv.set(px, 11 + arc, wh[6])
        cv.set(px, 12 + arc, st[1])

    # Top central dust-collector breather filter turret & red warning beacon (x=13..18, y=1..5)
    cv.border_rect(13, 2, 18, 5, cw[4], st[0])
    cv.hline(14, 17, 2, wh[6])
    cv.set(15, 1, rd[4])
    cv.set(16, 1, rd[3])
    # Rooftop perimeter safety handrail following the eave shoulder curve cleanly
    for hx in (6, 10, 21, 25):
        cv.vline(hx, 8, 10, st[2])
    for rx_h in range(6, 26):
        arc = 1 if (9 <= rx_h <= 22) else 0
        if not (13 <= rx_h <= 18):
            cv.set(rx_h, 7 + arc, st[4])

    # Right-side External Galvanized Safety-Cage Access Ladder & Fill Pipe (x=23..28, y=11..44)
    cv.vline(24, 11, 44, st[1])
    cv.vline(27, 11, 44, st[4])
    for rung_y in range(13, 44, 3):
        cv.hline(25, 26, rung_y, cw[4])
    # Safety cage hoops around ladder
    for hoop_y in range(14, 39, 5):
        cv.hline(24, 28, hoop_y, st[5])
        cv.set(28, hoop_y + 1, st[2])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c18-cooling-tower-i (3x3 = 48x48, Form-Class A)
# Industrial fiberglass light-blue circular water cooling tower with top fan
# shroud, side maintenance ladder, and misty vapor top
# ---------------------------------------------------------------------------
def gen_cooling_tower_i() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    co = R["concrete"]
    ku = R["kuro"]
    asph = R["asphalt"]
    rd = R["red"]
    nv = R["navy"]

    # Ground contact shadow
    cv.ellipse_fill(25.5, 43.0, 19.5, 3.8, asph[0])

    # Concrete circular foundation pad (y=39..45)
    cv.ellipse_ring(23.5, 41.5, 18.5, 3.8, co[3], co[0])
    cv.ellipse_fill(23.5, 41.0, 17.0, 2.8, co[4])

    # Circular FRP Bottle-Profile Cooling Tower Body (cx=23.5)
    # Profile radius by y:
    #   y=8..14  top fan cylinder shroud (rx=11.5)
    #   y=15..28 conical/waisted upper FRP shell widening from rx=11.5 to rx=17.0
    #   y=29..34 recessed air-intake louver grille band (rx=15.8)
    #   y=35..41 wide circular cold-water collection basin (rx=17.2)
    def tower_rx(py: int) -> float:
        if py <= 14:
            return 11.5
        if py <= 28:
            t = (py - 14) / 14.0
            return 11.5 + 5.5 * (t ** 0.85)
        if py <= 34:
            return 15.8
        return 17.2

    for py in range(10, 42):
        rx = tower_rx(py)
        x0 = int(round(23.5 - rx))
        x1 = int(round(23.5 + rx))
        for px in range(x0, x1 + 1):
            if px == x0 or px == x1:
                cv.set(px, py, gl[0])
                continue
            rel = (px - x0) / max(1, (x1 - x0))
            if 29 <= py <= 34:
                # Dark louvered air-intake mesh band with turquoise water shimmer inside!
                if (px + py) % 3 == 0:
                    cv.set(px, py, gl[3] if rel < 0.6 else gl[2])
                elif py == 33 and (px % 4 == 0):
                    cv.set(px, py, tl[5])  # falling water droplet glint
                else:
                    cv.set(px, py, gl[0] if rel > 0.5 else gl[1])
            else:
                # Smooth light-blue FRP fiberglass cylindrical shading + vertical panel ribs
                is_rib = (px in (13, 18, 24, 30, 34)) and (15 <= py <= 28)
                if is_rib:
                    cv.set(px, py, gl[3] if rel < 0.55 else gl[1])
                elif rel < 0.16:
                    cv.set(px, py, gl[4])
                elif rel < 0.42:
                    cv.set(px, py, gl[6] if (15 <= py <= 26 and 0.22 <= rel <= 0.34) else gl[5])
                elif rel < 0.68:
                    cv.set(px, py, gl[4])
                elif rel < 0.86:
                    cv.set(px, py, gl[3])
                else:
                    cv.set(px, py, gl[2])

    # Horizontal FRP flange rings at waist, louver top/bottom, and basin rim (curved 3/4 arcs)
    for ring_y, col_hi, col_lo in ((15, gl[6], gl[2]), (28, gl[6], gl[1]), (35, gl[6], gl[2]), (41, gl[1], gl[0])):
        rx = tower_rx(ring_y)
        x0 = int(round(23.5 - rx))
        x1 = int(round(23.5 + rx))
        for px in range(x0 + 1, x1):
            arc = 1 if (x0 + 4 <= px <= x1 - 4) else 0
            cv.set(px, ring_y + arc, col_hi if px < 28 else col_lo)

    # Deep 3/4 Elliptical Top Fan Shroud Opening (cx=23.5, cy=10.0, rx=11.5, ry=3.8 -> 8px tall!)
    cv.ellipse_ring(23.5, 10.0, 11.5, 3.8, gl[5], gl[0])
    cv.ellipse_ring(23.5, 10.0, 9.8, 2.8, nv[0], gl[2])
    # Multi-blade axial exhaust fan hub & blades inside dark shroud
    cv.line(16, 10, 31, 10, st[4])
    cv.line(18, 9, 29, 11, st[3])
    cv.line(18, 11, 29, 9, cw[4])
    cv.ellipse_fill(23.5, 10.0, 2.2, 1.1, cw[5])
    # Protective galvanized wire safety mesh lines across fan throat
    for gx in range(16, 32, 3):
        cv.vline(gx, 8, 12, gl[2])
    # Crisp bright front rim of top fan shroud
    for px in range(14, 34):
        arc = 1 if (17 <= px <= 30) else 0
        cv.set(px, 12 + arc, wh[6] if px < 26 else gl[5])

    # Crisp opaque pixel-art misty water vapor puffs rising above top fan (100% opaque alpha=255!)
    vapor_blobs = [
        (17.5, 4.5, 2.8, 1.5),
        (23.5, 2.8, 3.6, 1.7),
        (29.5, 4.8, 2.6, 1.4),
    ]
    for vcx, vcy, vrx, vry in vapor_blobs:
        cv.ellipse_fill(vcx, vcy + 0.4, vrx, vry, gl[5])
        cv.ellipse_fill(vcx, vcy, vrx - 0.3, vry - 0.2, cw[5])
        cv.ellipse_fill(vcx - 0.5, vcy - 0.4, max(1.0, vrx - 1.0), max(0.7, vry - 0.6), wh[6])
    # Discrete floating mist droplets leaving 1px breathing air above the fan rim
    for dx, dy in ((14, 3), (20, 6), (26, 6), (33, 3), (20, 1), (28, 1)):
        cv.set(dx, dy, wh[5])

    # Left-side Flanged Make-up & Condenser Water Piping + Red Gate Valve (x=2..9, y=26..42)
    # Riser pipe entering upper feed header
    cv.rect(3, 26, 5, 42, st[4])
    cv.vline(3, 26, 42, st[0])
    cv.vline(4, 26, 42, cw[5])
    cv.hline(4, 10, 26, cw[5])
    cv.hline(4, 10, 27, st[3])
    cv.hline(4, 10, 28, st[0])
    # Lower large basin return pipe & red handwheel valve
    cv.border_rect(2, 36, 8, 39, st[3], st[0])
    cv.hline(3, 7, 37, cw[5])
    cv.rect(3, 32, 6, 34, rd[3])
    cv.hline(2, 7, 32, rd[4])

    # Front-Right Galvanized Steel Maintenance Ladder & Safety Hoop Cage (x=31..36, y=11..42)
    cv.vline(31, 12, 42, st[1])
    cv.vline(35, 12, 42, st[4])
    for ry in range(14, 42, 3):
        cv.hline(32, 34, ry, cw[5])
    # Curved safety cage hoops wrapping the ladder
    for cy_h in range(14, 34, 5):
        cv.hline(31, 36, cy_h, cw[4])
        cv.set(36, cy_h + 1, st[2])
        cv.set(30, cy_h + 1, st[1])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c18-telecom-tower-b (2x4 = 32x64, Form-Class C)
# Galvanized lattice steel industrial communications mast fitted with white
# 5G sector antennas, drum relay dish, and red beacon
# ---------------------------------------------------------------------------
def gen_telecom_tower_b() -> Image.Image:
    cv = Canvas(2, 4)  # 32x64
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    co = R["concrete"]
    ku = R["kuro"]
    asph = R["asphalt"]
    rd = R["red"]
    or_ = R["orange"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]

    # Ground contact shadow
    cv.rect(5, 59, 29, 62, asph[0])
    cv.line(23, 56, 30, 59, asph[0])

    # Concrete compound pad (x=3..28, y=55..60)
    cv.border_rect(3, 55, 28, 60, co[3], co[0])
    cv.rect(4, 56, 27, 57, co[5])
    cv.hline(4, 27, 58, co[6])
    cv.hline(4, 27, 59, co[2])

    # Outdoor Telecom BTS Radio Base Cabinet on left of pad (x=4..12, y=47..57)
    # Small Class A/B cabinet: 3px 3/4 top lid (y=47..49) + front door (y=50..57)
    cv.border_rect(4, 47, 12, 57, cw[3], st[0])
    cv.rect(5, 48, 11, 49, wh[5])
    cv.hline(5, 11, 50, wh[6])
    cv.hline(5, 11, 51, st[2])
    cv.set(6, 52, gr[4])
    cv.set(8, 52, tl[4])
    cv.hline(6, 10, 54, st[2])
    cv.hline(6, 10, 56, st[2])

    # Tapering 4-Legged Galvanized Lattice Steel Tower Mast (y=10..57)
    # Center cx=17.5, tapering from half_w=6.5 at base (y=57) to half_w=2.5 at top (y=10)
    def leg_bounds(py: int) -> tuple[int, int]:
        t = (py - 10) / 47.0
        hw = 2.5 + 4.2 * t
        return int(round(17.5 - hw)), int(round(17.5 + hw))

    # Pass 1: Rear lattice legs & rear diagonal X-braces (darker steel[1..2] for 3/4 open truss depth!)
    seg_ys = [10, 17, 24, 31, 39, 48, 57]
    for i in range(len(seg_ys) - 1):
        ya, yb = seg_ys[i], seg_ys[i + 1]
        xa0, xa1 = leg_bounds(ya)
        xb0, xb1 = leg_bounds(yb)
        # Rear inset legs (shifted 2px inward & 1px up)
        cv.line(xa0 + 2, ya - 1, xb0 + 2, yb - 1, st[1])
        cv.line(xa1 - 2, ya - 1, xb1 - 2, yb - 1, st[1])
        # Rear horizontal girt & diagonal brace
        cv.hline(xa0 + 1, xa1 - 1, ya, st[2])
        cv.line(xa0 + 1, ya, xb1 - 1, yb, st[2])
        cv.line(xa1 - 1, ya, xb0 + 1, yb, st[2])

    # Coaxial RF feeder cable bundle running neatly up center-left spine
    cv.vline(16, 14, 56, ku[1])
    cv.hline(12, 16, 54, ku[1])  # cable bridge into BTS cabinet

    # Pass 2: Front galvanized steel X-braces, horizontal girts & bright front corner legs
    for i in range(len(seg_ys) - 1):
        ya, yb = seg_ys[i], seg_ys[i + 1]
        xa0, xa1 = leg_bounds(ya)
        xb0, xb1 = leg_bounds(yb)
        cv.line(xa0, ya, xb1, yb, st[4])
        cv.line(xa1, ya, xb0, yb, cw[4])
        cv.hline(xa0, xa1, ya, st[5])

    for py in range(10, 58):
        lx0, lx1 = leg_bounds(py)
        cv.set(lx0 - 1, py, st[0])
        cv.set(lx0, py, cw[5])
        cv.set(lx1, py, st[4])
        cv.set(lx1 + 1, py, st[0])

    # Concrete pier anchor shoes under front tower legs
    lx_b0, lx_b1 = leg_bounds(57)
    for ax in (lx_b0, lx_b1):
        cv.rect(ax - 1, 56, ax + 1, 58, st[2])
        cv.set(ax, 56, yl[4])

    # Upper Maintenance Grating Platform Ring & Guardrail (x=8..27, y=13..17)
    cv.border_rect(8, 14, 27, 17, st[3], st[0])
    cv.hline(9, 26, 15, cw[4])
    cv.hline(8, 27, 11, st[4])  # top handrail bar
    for px in (9, 14, 21, 26):
        cv.vline(px, 11, 14, st[2])

    # Three Crisp White 5G MIMO Sector Panel Antennas mounted around top platform (y=8..21)
    # Left sector antenna (x=5..8), Center-front sector (x=15..19), Right sector (x=25..28)
    for ax0, ax1, ay0, ay1 in ((5, 8, 9, 20), (15, 19, 8, 20), (25, 28, 9, 20)):
        # Mounting bracket arm
        cv.hline(ax0, ax1, (ay0 + ay1) // 2, st[2])
        cv.border_rect(ax0, ay0, ax1, ay1, wh[5], cw[0])
        cv.hline(ax0 + 1, ax1 - 1, ay0 + 1, wh[6])  # 2px top cap bevel
        cv.vline(ax0 + 1, ay0 + 1, ay1 - 1, wh[6])
        if ax1 - ax0 >= 4:
            cv.vline(ax1 - 1, ay0 + 2, ay1 - 1, cw[3])
            # Subtle teal 5G carrier badge stripe at top of front antenna
            cv.hline(ax0 + 1, ax1 - 1, ay0 + 2, tl[4])

    # Circular White Microwave Backhaul Drum Relay Dish at mid-upper right (x=18..27, y=26..35)
    cv.ellipse_ring(22.5, 30.5, 4.8, 4.8, cw[4], st[0])
    cv.ellipse_ring(22.5, 30.5, 3.6, 3.6, wh[6], tl[3])
    # Center feed-horn cone bump
    cv.rect(22, 30, 23, 31, cw[3])
    cv.set(22, 30, wh[6])

    # Top Lightning Arrestor Mast & Glowing Red Aviation Obstruction Beacon (x=16..19, y=1..10)
    cv.vline(17, 1, 10, st[4])
    cv.vline(18, 4, 10, st[1])
    cv.set(17, 1, wh[6])
    # Red glowing aviation beacon lantern at y=4..7
    cv.border_rect(16, 4, 19, 7, rd[3], rd[0])
    cv.set(17, 5, or_[5])
    cv.set(18, 5, rd[5])
    cv.set(17, 6, rd[4])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c18-scada-control-r (4x2 = 64x32, Form-Class B)
# High-tech power-plant SCADA operations console desk with triple glowing
# schematic grid displays, mimic dials, and red emergency stop
# ---------------------------------------------------------------------------
def gen_scada_control_r() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    nv = R["navy"]
    gl = R["glass"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    or_ = R["orange"]
    asph = R["asphalt"]

    # Floor contact shadow
    cv.rect(5, 29, 61, 30, asph[0])
    cv.rect(59, 18, 61, 29, asph[0])

    # Class B Lower Console Desk Base (x=3..59, y=14..29)
    # 7px deep 3/4 horizontal operator control worktop (y=14..20)
    # + 1px crisp front edge bullnose (y=21) + 1px eave shadow (y=22) + front pedestal bays (y=23..29)
    cv.border_rect(3, 14, 59, 29, ku[3], ku[0])

    # Front vertical console cabinetry (y=22..28): Left & Right equipment rack pedestals + center knee/rack bay
    cv.hline(4, 58, 22, ku[1])  # under-desk eave shadow
    # Left & right technical steel rack pedestals
    for px0, px1 in ((4, 18), (44, 58)):
        cv.rect(px0, 23, px1, 28, ku[3])
        cv.vline(px0, 23, 28, st[3])
        cv.border_rect(px0 + 2, 24, px1 - 2, 27, ku[2], ku[0])
        cv.hline(px0 + 3, px1 - 3, 25, st[2])
        cv.set(px0 + 3, 26, gr[4])
        cv.set(px0 + 5, 26, gl[5])
    # Center recessed rack / footwell panel with cyan clean-tech accent strip
    cv.rect(19, 23, 43, 28, ku[1])
    cv.hline(20, 42, 23, tl[4])
    cv.border_rect(22, 25, 40, 28, ku[2], ku[0])
    for vx in range(25, 39, 3):
        cv.vline(vx, 26, 27, ku[0])

    # 7px Deep 3/4 Operator Console Worktop (y=14..20) + 1px bright bullnose edge (y=21)
    cv.rect(4, 15, 58, 20, cw[4])
    cv.hline(4, 58, 15, cw[3])
    cv.hline(4, 58, 20, wh[5])
    cv.hline(4, 58, 21, wh[6])  # 1px crisp front worktop bullnose
    # Dark cyan/charcoal wrist-rest trim along front edge
    cv.hline(6, 56, 20, st[3])

    # Desk-top SCADA operator controls on the 7px 3/4 surface:
    # Left zone (x=6..20): Mimic breaker toggle switches & illuminated green/amber pushbuttons
    cv.rect(6, 16, 19, 19, ku[2])
    for bx, col in ((8, gr[5]), (10, gr[4]), (12, yl[4]), (14, gl[5]), (17, wh[6])):
        cv.set(bx, 17, col)
        cv.set(bx, 18, st[4])
    # Center zone (x=23..40): Operator dark tactile keyboard & optical trackball
    cv.rect(23, 17, 36, 19, ku[1])
    for kx in range(24, 36, 2):
        cv.set(kx, 18, st[4])
    cv.rect(38, 17, 40, 19, ku[2])
    cv.set(39, 18, gl[5])  # glowing cyan trackball
    # Right zone (x=43..56): Telephone handset / intercom + prominent Yellow-Collared Red E-Stop Mushroom!
    cv.rect(43, 16, 48, 19, ku[2])
    cv.hline(44, 47, 17, tl[4])
    # Emergency Stop button (yellow collar + crimson mushroom head)
    cv.rect(51, 16, 55, 19, yl[4])
    cv.rect(52, 16, 54, 18, rd[3])
    cv.set(53, 16, rd[5])

    # Class B Upper Triple Widescreen SCADA Schematic Monitors (y=2..14)
    # Physical slim 1px dark OLED/LCD bezels (NO thick 5px CRT roof!), mounted on monitor stand posts
    for sx in (13, 31, 49):
        cv.rect(sx, 13, sx + 1, 15, ku[1])
        cv.hline(sx - 2, sx + 3, 15, st[2])

    # Monitor 1 (Left, x=5..21, y=2..13): High-Voltage Substation Single-Line Busbar Schematic
    cv.border_rect(5, 2, 21, 13, nv[0], ku[1])
    cv.hline(5, 21, 2, st[4])  # 1px slim top bezel highlight
    # Glowing cyan/emerald single-line grid busbar diagram
    cv.hline(7, 19, 5, tl[5])  # main 345kV busbar
    for tx in (9, 13, 17):
        cv.vline(tx, 5, 10, gr[4])
        cv.set(tx, 7, yl[4] if tx == 13 else gr[5])  # breaker node
    cv.hline(8, 18, 10, gl[5])
    cv.set(7, 4, wh[6])
    cv.set(19, 11, rd[4])

    # Monitor 2 (Center, x=23..40, y=2..13): Real-Time Power Generation Waveform & Load Telemetry
    cv.border_rect(23, 2, 40, 13, gl[0], ku[1])
    cv.hline(23, 40, 2, st[4])  # 1px slim top bezel highlight
    # Top header status bar
    cv.hline(25, 38, 4, tl[3])
    cv.set(25, 4, gr[5])
    cv.set(27, 4, gr[5])
    # Live sine/load curve & vertical generation bar meters
    wave_y = [9, 8, 7, 7, 8, 9, 9, 7, 6, 7, 8]
    for i, wy in enumerate(wave_y):
        cv.set(25 + i, wy, gl[6])
        cv.set(25 + i, wy + 1, tl[3])
    # Right mini bar chart inside center display
    cv.vline(37, 6, 11, gr[4])
    cv.vline(38, 8, 11, yl[4])
    cv.hline(25, 38, 11, nv[3])

    # Monitor 3 (Right, x=42..58, y=2..13): Tank Levels, Cooling Matrix & Alarm Tiles
    cv.border_rect(42, 2, 58, 13, nv[0], ku[1])
    cv.hline(42, 58, 2, st[4])  # 1px slim top bezel highlight
    # Three vertical tank level bar gauges (cyan/green/amber)
    for gx, top_y, col in ((44, 6, gl[5]), (47, 5, tl[5]), (50, 7, gr[4])):
        cv.rect(gx, 4, gx + 1, 11, nv[2])
        cv.rect(gx, top_y, gx + 1, 11, col)
    # Alarm status matrix tiles on right half
    for ay, c1, c2 in ((5, gr[4], gr[4]), (7, gr[4], yl[4]), (9, tl[4], or_[4]), (11, gr[4], gr[4])):
        cv.set(53, ay, c1)
        cv.set(54, ay, c1)
        cv.set(56, ay, c2)

    return cv.im


ITEMS = [
    ("mo2k-c18-substation-tr", "A", (4, 3), gen_substation_tr),
    ("mo2k-c18-battery-ess-cab", "A", (4, 3), gen_battery_ess_cab),
    ("mo2k-c18-solar-tracker-g", "C", (3, 3), gen_solar_tracker_g),
    ("mo2k-c18-hydrogen-tank-h", "A", (4, 2), gen_hydrogen_tank_h),
    ("mo2k-c18-boiler-furnace", "A", (3, 3), gen_boiler_furnace),
    ("mo2k-c18-water-pump-skid", "A", (3, 2), gen_water_pump_skid),
    ("mo2k-c18-silo-grain-mini", "A", (2, 4), gen_silo_grain_mini),
    ("mo2k-c18-cooling-tower-i", "A", (3, 3), gen_cooling_tower_i),
    ("mo2k-c18-telecom-tower-b", "C", (2, 4), gen_telecom_tower_b),
    ("mo2k-c18-scada-control-r", "B", (4, 2), gen_scada_control_r),
]


def build_preview_4x(generated: list[tuple[str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w, cell_h = 300, 310
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, fclass, im) in enumerate(generated):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        # Stage box with checkerboard 16px*4=64px tile grid so scale & alignment are clear
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 28, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(40, 45, 58, 255), outline=(74, 82, 102, 255))

        w, h = im.size
        up = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2

        # Draw subtle 64px (=16px*4) tile checkerboard behind the sprite footprint
        for ty in range(h // 16):
            for tx in range(w // 16):
                gx0 = px + tx * 64
                gy0 = py + ty * 64
                bg = (50, 56, 72, 255) if (tx + ty) % 2 == 0 else (44, 50, 64, 255)
                draw.rectangle([gx0, gy0, gx0 + 63, gy0 + 63], fill=bg)

        sheet.alpha_composite(up, (px, py))
        short = item_id.replace("mo2k-c18-", "")
        label = f"{idx + 1}. {short} [{w}x{h} Cls-{fclass}]"
        draw.text((x0 + 10, y0 + 8), label, fill=(232, 238, 248, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = {col[:3] for ramp in R.values() for col in ramp}
    generated: list[tuple[str, str, Image.Image]] = []

    for item_id, fclass, (tw, th), fn in ITEMS:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{item_id}: expected {(tw*16, th*16)}, got {im.size}"
        # Self-check palette, alpha, and zero pure-black before writing
        raw = im.tobytes()
        for off in range(0, len(raw), 4):
            r, g, b, a = raw[off], raw[off + 1], raw[off + 2], raw[off + 3]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a}"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black pixel"
                assert (r, g, b) in allowed_rgb, f"{item_id}: off-palette {(r, g, b)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        generated.append((item_id, fclass, im))
        print(f"Generated {out_path.name} ({im.width}x{im.height}, Class {fclass})")

    build_preview_4x(generated)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
