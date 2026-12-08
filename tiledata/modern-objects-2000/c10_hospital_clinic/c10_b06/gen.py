#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c10_b06 — 병원 로비·간호스테이션·접수수납 10종 (Hospital Lobby, Nurse Station & Reception)

Locked Palette: harness/object-gen-v2/palettes/fable-city.json (100% exact hex lock, binary alpha, 0 pure black)
Perspective: Strict Form-Class A/B/C 3/4 top-down orthographic projection.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black found in palette ramp {name}")
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        col: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def cross_plus(self, cx: int, cy: int, col: tuple[int, int, int, int], arm: int = 1) -> None:
        self.hline(cx - arm, cx + arm, cy, col)
        self.vline(cx, cy - arm, cy + arm, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c10-nurse-station-lg (4x2 = 64x32, Class B)
# Curved white-and-oak hospital ward nurse station with dual slim patient-
# monitoring screens, binder rack, and call board
# ---------------------------------------------------------------------------
def build_nurse_station_lg() -> Image.Image:
    c = Canvas(64, 32)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    CD, TL, BL, GR, RD, YL, GL, AS = (
        P["cedar"],
        P["teal"],
        P["blue"],
        P["green"],
        P["red"],
        P["yellow"],
        P["glass"],
        P["asphalt"],
    )

    # Bottom-right opaque ground contact shadow
    c.rect(4, 29, 61, 30, AS[1])
    c.rect(60, 13, 61, 29, AS[1])
    c.set(3, 29, AS[2])
    c.set(61, 12, AS[2])

    # Main station outer body (strictly vertical left/right boundaries x=2..59)
    # Recessed dark steel kickplate plinth (y=28..29)
    c.rect(3, 28, 58, 29, ST[1])
    c.hline(4, 57, 28, ST[2])

    # Counter top 3/4 plane (y=9..15: 7px deep composite top deck + y=16 oak lip + y=17 eave shadow)
    # Curved U-wrap transaction riser on front/wings + inner recessed nurse worktop well
    c.hline(3, 58, 9, CW[1])  # back top contour
    c.rect(3, 10, 58, 11, W[6])  # sunlit transaction cap
    c.rect(3, 12, 8, 15, W[6])   # left curved wrap-around counter wing top
    c.rect(53, 12, 58, 15, W[5]) # right curved wrap-around counter wing top
    c.hline(9, 52, 12, CW[3])    # inner recessed nurse desk step drop
    c.rect(9, 13, 52, 15, CW[5]) # inner nurse worktop plane
    c.rect(44, 13, 52, 15, CW[4])
    c.vline(8, 12, 15, CW[3])    # inner left curve step
    c.vline(53, 12, 15, CW[2])   # inner right curve step

    # Warm oak bullnose front counter rim (y=16) with wrap-around cylindrical shading + eave shadow (y=17)
    c.hline(3, 18, 16, CD[6])
    c.hline(19, 44, 16, CD[5])
    c.hline(45, 58, 16, CD[4])
    c.hline(3, 58, 17, CD[1])

    # Strictly vertical left & right side walls (x=2 and x=59, y=10..28)
    c.vline(2, 10, 28, CW[0])
    c.vline(3, 18, 27, W[5])
    c.vline(59, 10, 28, CD[0])
    c.vline(58, 18, 27, CD[2])

    # Front architectural face (y=18..27):
    # Upper white solid-surface fascia band (y=18..20) + lower curved-rhythm vertical oak slat cladding (y=21..27)
    c.rect(4, 18, 44, 20, W[5])
    c.rect(45, 18, 57, 20, W[4])
    c.hline(4, 57, 20, TL[3])  # clean clinical teal trim line across station

    # Vertical oak slats (y=21..27) shaded left-bright -> center-mid -> right-shaded to convey curved wrap front
    for x in range(4, 58):
        if x < 18:
            base, groove = CD[5], CD[3]
        elif x < 44:
            base, groove = CD[4], CD[2]
        else:
            base, groove = CD[3], CD[1]
        col = groove if (x % 3 == 0) else base
        c.vline(x, 21, 26, col)
    c.hline(4, 57, 27, CD[1])  # bottom oak trim rail

    # Center hospital ward badge panel on front (x=27..35, y=18..25)
    c.box_outline(27, 18, 35, 25, CW[1], W[6])
    c.rect(28, 19, 34, 24, TL[3])
    c.cross_plus(31, 21, W[6], arm=2)
    c.hline(30, 32, 21, W[6])
    c.vline(31, 20, 22, W[6])

    # --- Upper Class B fixtures on counter top ---
    # 1) Left: Ward Medical Chart Binder Rack (x=5..16, y=3..12)
    c.rect(5, 4, 16, 12, ST[2])  # rack shell contour
    c.rect(6, 5, 15, 11, CW[4])  # rack interior
    binders = [
        (6, 7, RD[3], RD[4]),
        (8, 9, BL[3], BL[4]),
        (10, 11, TL[3], TL[4]),
        (12, 13, YL[3], YL[4]),
        (14, 15, BL[2], BL[3]),
    ]
    for bx0, bx1, bdark, blight in binders:
        c.hline(bx0, bx1, 3, CW[1])
        c.hline(bx0, bx1, 4, blight)  # 3/4 binder top edge
        c.rect(bx0, 5, bx1, 11, bdark)
        c.set(bx0, 7, W[6])  # spine patient ID label
        c.set(bx0, 8, W[5])
    c.hline(5, 16, 12, ST[4])  # rack base tray
    # Small pen cup next to rack (x=17..18, y=8..12)
    c.rect(17, 9, 18, 12, CW[2])
    c.set(17, 7, RD[3])
    c.set(18, 8, BL[3])

    # 2) Center: Dual Slim LCD Patient-Monitoring Screens (Class B: 1-2px slim bezel!)
    for mx in (20, 32):
        # Monitor stand neck & flat base on inner desk (y=10..13)
        c.rect(mx + 4, 10, mx + 6, 12, ST[3])
        c.hline(mx + 2, mx + 8, 13, ST[4])
        # Slim top edge (1px steel highlight at y=2) + dark bezel (y=3..10)
        c.hline(mx + 1, mx + 9, 2, ST[5])
        c.box_outline(mx, 3, mx + 10, 10, KU[1], GL[0])
        # Vital waveforms & patient bed metrics inside screen (mx+1..mx+9, y=4..9)
        c.hline(mx + 1, mx + 9, 4, BL[2])  # monitor header bar
        c.set(mx + 2, 4, W[6])
        # Green ECG trace row
        ecg_y = [6, 6, 5, 7, 6, 6, 5, 6, 6]
        for idx, ey in enumerate(ecg_y):
            c.set(mx + 1 + idx, ey, GR[4] if idx != 2 else GR[5])
        # Cyan SpO2 / yellow BP bottom readout
        c.hline(mx + 1, mx + 4, 8, GL[5])
        c.hline(mx + 6, mx + 8, 8, YL[4])
        c.set(mx + 9, 9, GR[4])  # power LED
        # Compact white keyboard on desk in front of monitor (y=14)
        c.hline(mx + 2, mx + 8, 14, W[6])

    # 3) Right: Nurse Call Status Board & Ward Intercom Phone (x=45..57, y=3..14)
    c.hline(46, 56, 3, ST[5])  # slim 1px top bezel
    c.box_outline(45, 4, 57, 11, KU[2], KU[0])
    # Room call LED grid (2 rows x 4 ward rooms)
    room_leds = [
        (47, 5, GR[4]),
        (49, 5, RD[4]),  # active red bed call!
        (52, 5, GR[4]),
        (54, 5, YL[4]),  # amber assist light
        (47, 8, GR[4]),
        (49, 8, GR[4]),
        (52, 8, TL[4]),
        (54, 8, GR[4]),
    ]
    for lx, ly, lcol in room_leds:
        c.rect(lx, ly, lx + 1, ly + 1, lcol)
    # White ward intercom phone handset on right counter (x=49..55, y=12..14)
    c.rect(49, 12, 55, 14, CW[2])
    c.rect(50, 12, 54, 13, W[6])
    c.set(50, 14, RD[3])  # emergency call key

    return c.im


# ---------------------------------------------------------------------------
# 2. mo2k-c10-hosp-reception (4x2 = 64x32, Class B)
# Bright hospital main lobby registration counter with glass partition,
# slim POS screens, queue display, and brochure tray
# ---------------------------------------------------------------------------
def build_hosp_reception() -> Image.Image:
    c = Canvas(64, 32)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    TL, BL, GL, GR, YL, PK, AS = (
        P["teal"],
        P["blue"],
        P["glass"],
        P["green"],
        P["yellow"],
        P["pink"],
        P["asphalt"],
    )

    # Bottom-right opaque contact shadow
    c.rect(4, 29, 61, 30, AS[1])
    c.rect(60, 14, 61, 29, AS[1])

    # Strictly vertical counter bounds (x=2..59, y=11..29)
    # Plinth kickplate (y=28..29)
    c.rect(3, 28, 58, 29, ST[1])
    c.hline(4, 57, 28, ST[2])

    # 6px deep 3/4 marble-white registration counter top deck (y=11..16) + 1px front lip + 1px eave shadow
    c.hline(2, 59, 11, CW[1])
    c.rect(3, 12, 58, 15, W[5])
    c.hline(4, 48, 13, W[6])  # top-left sunlit stone gleam
    # Subtle marble vein touches
    for vx, vy in [(11, 14), (12, 14), (23, 13), (39, 14), (40, 15), (50, 13)]:
        c.set(vx, vy, CW[3])
    c.hline(3, 58, 16, W[6])  # crisp front counter edge
    c.hline(3, 58, 17, CW[0])  # under-counter eave shadow

    # Vertical side walls
    c.vline(2, 11, 28, CW[0])
    c.vline(59, 11, 28, CW[0])

    # Bright hospital lobby counter front (y=18..27)
    # Teal hospital signage ribbon (y=18..20)
    c.rect(3, 18, 58, 20, TL[2])
    c.hline(3, 50, 18, TL[3])
    # Hospital cross emblem on far left + window badges '1' and '2'
    c.cross_plus(6, 19, W[6], arm=1)
    c.rect(14, 18, 16, 20, TL[4])
    c.set(15, 19, W[6])
    c.rect(43, 18, 45, 20, TL[4])
    c.set(44, 19, W[6])

    # Clean white architectural stone front panels (y=21..27) in 3 bays
    c.rect(3, 21, 58, 27, W[5])
    c.rect(46, 21, 58, 27, W[4])  # right-side gentle falloff
    c.hline(3, 58, 27, CW[3])
    for seam_x in (21, 40):
        c.vline(seam_x, 21, 27, CW[2])
        c.vline(seam_x + 1, 21, 27, W[6])
    # Subtle recessed LED cove line under teal band
    c.hline(4, 20, 21, TL[5])
    c.hline(22, 39, 21, TL[5])
    c.hline(41, 57, 21, TL[4])

    # --- Upper Class B slim lobby fixtures (glass partitions, POS screens, queue display, brochures) ---
    # Two registration window bays: Bay 1 (x=5..24) and Bay 2 (x=36..51)
    for gx0, gx1 in [(5, 24), (36, 51)]:
        mid = (gx0 + gx1) // 2
        # Slim POS computer monitor behind/at glass (1px slim top bezel)
        c.hline(gx0 + 3, gx0 + 10, 5, ST[4])
        c.box_outline(gx0 + 3, 6, gx0 + 10, 11, KU[1], BL[2])
        c.rect(gx0 + 4, 7, gx0 + 9, 9, CW[5])
        c.hline(gx0 + 4, gx0 + 7, 8, TL[3])

        # Clear tempered glass sneeze-guard partition (y=3..12)
        c.hline(gx0 + 1, gx1 - 1, 3, W[6])  # 1px crisp glass top edge
        # Translucent-feel tinted glass tint over upper portion (y=4..11)
        for gy in range(4, 12):
            for gx in range(gx0 + 1, gx1):
                # Keep POS silhouette readable behind glass while adding glass tint & diagonal sheen
                if gx0 + 3 <= gx <= gx0 + 10 and 5 <= gy <= 11:
                    continue
                c.set(gx, gy, GL[6] if (gx + gy) % 7 in (0, 1) else GL[5])
        # Diagonal reflection glint across glass
        c.set(gx1 - 4, 5, W[6])
        c.set(gx1 - 5, 6, W[6])
        c.set(gx1 - 6, 7, W[6])

        # Pass-through speaking/document slot cutout at bottom center of glass (y=9..12)
        c.box_outline(mid - 2, 9, mid + 3, 12, W[6], W[5])
        c.hline(mid - 1, mid + 2, 12, CW[4])
        # Small dark IC card terminal pad in front of pass-through slot (y=13..14)
        c.rect(mid + 4, 13, mid + 6, 14, KU[2])
        c.set(mid + 5, 13, TL[4])

        # Slim 1px aluminum support posts at left & right of glass panel
        c.vline(gx0, 3, 13, ST[3])
        c.set(gx0, 3, ST[6])
        c.vline(gx1, 3, 13, ST[3])
        c.set(gx1, 3, ST[6])

    # Center Digital Queue Ticket Display Pillar (x=26..34, y=1..13)
    c.hline(27, 33, 1, ST[5])  # 1px slim top bezel
    c.box_outline(26, 2, 34, 10, KU[1], KU[0])
    c.hline(27, 33, 3, TL[3])  # header strip
    # Crisp glowing ticket digits '108' in yellow/green on dark display (y=5..8)
    c.vline(27, 5, 8, YL[5])  # '1'
    c.box_outline(29, 5, 30, 8, YL[5])  # '0'
    c.rect(32, 5, 33, 8, GR[4])  # '8' / active call indicator
    c.set(32, 6, GR[5])
    # Brushed steel dual support post on counter (y=11..13)
    c.rect(29, 11, 31, 13, ST[3])
    c.vline(29, 11, 13, ST[5])

    # Right Counter End: Stepped Acrylic Health Brochure Tray (x=53..58, y=7..14)
    c.box_outline(53, 8, 58, 14, CW[2], CW[5])
    # Colorful tri-fold hospital leaflets sticking out in 2 tiers
    c.rect(54, 7, 55, 10, TL[4])
    c.rect(56, 7, 57, 10, BL[4])
    c.rect(54, 10, 55, 13, PK[4])
    c.rect(56, 10, 57, 13, YL[4])

    return c.im


# ---------------------------------------------------------------------------
# 3. mo2k-c10-hosp-wait-bench4 (4x2 = 64x32, Class A)
# Classic hospital outpatient corridor 4-seat beam waiting bench in calm
# blue-grey vinyl with silver armrests
# ---------------------------------------------------------------------------
def build_hosp_wait_bench4() -> Image.Image:
    c = Canvas(64, 32)
    TI, ST, KU, AS = P["tile"], P["steel"], P["kuro"], P["asphalt"]

    # Ground contact shadow under full beam span & T-legs
    c.rect(5, 29, 59, 30, AS[1])
    c.rect(7, 28, 16, 30, AS[0])
    c.rect(47, 28, 56, 30, AS[0])

    # Twin heavy brushed-steel T-legs (left x=9..12, right x=49..52) + wide floor feet
    for lx in (9, 49):
        # Vertical leg post (y=23..28)
        c.vline(lx, 23, 28, ST[1])
        c.vline(lx + 1, 23, 28, ST[5])
        c.vline(lx + 2, 23, 28, ST[4])
        c.vline(lx + 3, 23, 28, ST[2])
        # Horizontal floor stabilizer foot (lx-3 .. lx+6, y=28..29)
        c.hline(lx - 2, lx + 5, 28, ST[5])
        c.hline(lx - 3, lx + 6, 29, ST[2])
        c.set(lx - 3, 29, KU[0])  # rubber floor glide
        c.set(lx + 6, 29, KU[0])

    # Continuous horizontal steel under-seat support crossbar beam (x=3..58, y=22..23)
    # plus rear steel mounting spine bridging the 1px gaps between individual vinyl seats
    c.hline(5, 56, 13, ST[2])
    c.hline(5, 56, 14, ST[1])
    c.hline(3, 58, 22, ST[4])
    c.hline(3, 58, 23, ST[1])

    # 4 calm blue-grey vinyl seats (strictly rectilinear outer alignment, 6px deep horizontal seat top!)
    seat_spans = [(5, 16), (18, 29), (32, 43), (45, 56)]
    for sx0, sx1 in seat_spans:
        # Backrest (y=4..13): 3px visible top cushion plane (y=4..6) + 1px upper ridge (y=7) + front lumbar pad (y=8..13)
        c.hline(sx0 + 1, sx1 - 1, 4, TI[1])  # back top contour
        c.set(sx0, 5, TI[1])
        c.set(sx1, 5, TI[1])
        c.hline(sx0 + 1, sx1 - 1, 5, TI[5])  # backrest top plane
        c.hline(sx0 + 1, sx1 - 1, 6, TI[6])  # backrest top front highlight
        c.vline(sx0, 6, 21, TI[1])  # vertical seat side seam
        c.vline(sx1, 6, 21, TI[0])

        # Backrest front face (y=7..13)
        c.rect(sx0 + 1, 7, sx1 - 1, 12, TI[4])
        c.hline(sx0 + 1, sx1 - 2, 7, TI[5])  # top-left sunlit cushion roll
        c.hline(sx0 + 2, sx1 - 2, 10, TI[3])  # ergonomic lumbar stitch seam
        c.hline(sx0 + 1, sx1 - 1, 13, TI[1])  # deep crease between backrest and seat deck

        # Class A Seat Deck: 6px deep horizontal seat cushion top plane (y=14..19) + 1px front bullnose + 2px front thickness
        c.rect(sx0 + 1, 14, sx1 - 1, 18, TI[5])
        c.rect(sx0 + 2, 15, sx1 - 2, 17, TI[4])  # subtle contoured seat pan center
        c.hline(sx0 + 1, sx1 - 2, 18, TI[5])
        c.hline(sx0 + 1, sx1 - 1, 19, TI[6])  # crisp 1px bright front seat edge!
        c.hline(sx0 + 1, sx1 - 1, 20, TI[3])  # front seat apron upper
        c.hline(sx0 + 1, sx1 - 1, 21, TI[1])  # front seat apron lower eave shadow

        # Black steel seat-pan bracket under center of each seat on the beam
        mid = (sx0 + sx1) // 2
        c.rect(mid - 1, 22, mid + 1, 23, KU[1])

    # Silver brushed-aluminum armrests: left end (x=3..4), center divider (x=30..31), right end (x=57..58)
    # Strictly vertical outer profiles at x=3 and x=58!
    for ax in (3, 30, 57):
        # 4px 3/4 horizontal top armrest bar (y=11..14)
        c.hline(ax, ax + 1, 11, ST[2])
        c.set(ax, 12, ST[6])
        c.set(ax + 1, 12, ST[5])
        c.set(ax, 13, ST[6])
        c.set(ax + 1, 13, ST[4])
        c.hline(ax, ax + 1, 14, ST[6])  # front knuckle highlight
        # Vertical chrome front support post down to the beam (y=15..22)
        c.vline(ax, 15, 22, ST[4] if ax != 57 else ST[5])
        c.vline(ax + 1, 15, 22, ST[1])

    return c.im


# ---------------------------------------------------------------------------
# 4. mo2k-c10-hosp-kiosk-pay (2x3 = 32x48, Class B)
# Modern white-and-teal hospital self-payment & prescription-print kiosk
# with slim touch display and card slot
# ---------------------------------------------------------------------------
def build_hosp_kiosk_pay() -> Image.Image:
    c = Canvas(32, 48)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    TL, BL, GL, GR, RD, YL, AS = (
        P["teal"],
        P["blue"],
        P["glass"],
        P["green"],
        P["red"],
        P["yellow"],
        P["asphalt"],
    )

    # Bottom-right opaque contact shadow
    c.rect(6, 45, 28, 46, AS[1])
    c.rect(27, 8, 28, 45, AS[1])

    # Heavy steel floor plinth base (x=4..27, y=43..45)
    c.hline(4, 27, 43, ST[4])
    c.rect(4, 44, 27, 45, ST[1])
    c.hline(5, 26, 44, ST[2])

    # Kiosk main vertical enclosure (strictly vertical outer edges x=5..26, y=3..42)
    # 5px 3/4 top cap plane (y=3..7) + 1px front lip (y=8)
    c.hline(5, 26, 3, TL[1])
    c.rect(6, 4, 25, 5, TL[4])  # teal rear accent top strip
    c.rect(6, 6, 25, 7, W[5])   # clean white forward top plane
    c.hline(6, 25, 8, W[6])     # crisp front top edge

    # Strictly vertical left & right outer side contours
    c.vline(5, 4, 42, CW[0])
    c.vline(26, 4, 42, CW[0])
    c.vline(6, 9, 42, W[5])
    c.vline(25, 9, 42, CW[3])

    # Upper teal hospital header fascia (x=6..25, y=9..12)
    c.rect(6, 9, 25, 12, TL[2])
    c.hline(6, 24, 9, TL[3])
    c.cross_plus(9, 10, W[6], arm=1)  # medical '+' icon
    c.hline(13, 22, 10, W[6])         # 'SELF PAY' title bar
    c.hline(13, 19, 11, TL[5])
    c.hline(6, 25, 13, KU[1])

    # Class B Slim Flush Touch Display (x=7..24, y=14..26)
    c.box_outline(7, 14, 24, 26, KU[1], CW[5])
    # Clean hospital kiosk touch UI inside x=8..23, y=15..25
    c.rect(8, 15, 23, 16, BL[2])  # UI top step bar
    c.set(9, 15, W[6])
    c.hline(11, 18, 15, GL[6])
    # Left button: Teal 'Payment' tile (x=9..15, y=18..22)
    c.rect(9, 18, 15, 22, TL[3])
    c.hline(9, 15, 18, TL[4])
    c.rect(11, 19, 13, 20, W[6])
    c.hline(10, 14, 21, W[5])
    # Right button: Blue 'Prescription Print' tile (x=16..22, y=18..22)
    c.rect(17, 18, 22, 22, BL[3])
    c.hline(17, 22, 18, BL[4])
    c.rect(19, 19, 20, 21, W[6])
    # Bottom total/confirm prompt bar (y=24)
    c.hline(9, 17, 24, CW[3])
    c.hline(19, 22, 24, YL[4])

    # Protruding 3/4 middle peripheral ledge (x=5..26, y=27..30)
    c.rect(6, 27, 25, 28, CW[4])
    c.hline(6, 25, 29, W[6])   # bright shelf front edge
    c.hline(6, 25, 30, CW[1])  # under-shelf eave shadow

    # Lower cabinet body (x=6..25, y=31..42)
    c.rect(7, 31, 24, 42, W[5])
    c.vline(7, 31, 42, TL[3])  # sleek vertical teal brand stripe on left

    # Left module: Wide A5 Prescription & Receipt Printer Slot (x=9..15, y=32..38)
    c.rect(9, 32, 15, 33, KU[0])
    c.hline(9, 15, 31, ST[3])
    # Crisp printed white prescription paper emerging from slot!
    c.rect(10, 33, 14, 38, W[6])
    c.hline(11, 13, 34, TL[3])
    c.hline(11, 13, 36, CW[2])
    c.set(14, 38, CW[3])  # curled paper corner

    # Right-top module: Illuminated IC Card Reader Slot (x=17..22, y=28..34)
    c.rect(17, 31, 22, 34, ST[2])
    c.hline(18, 21, 32, KU[0])   # card mouth
    c.hline(18, 21, 31, GR[4])   # glowing green ready LED strip

    # Right-lower module: QR / Health-Card Barcode Scanner Window (x=18..22, y=36..39)
    c.box_outline(18, 36, 22, 39, ST[2], GL[1])
    c.hline(19, 21, 37, RD[4])   # red optical scan beam

    # Service panel seam & keyhole at bottom
    c.hline(9, 23, 41, CW[3])
    c.set(23, 40, ST[2])

    return c.im


# ---------------------------------------------------------------------------
# 5. mo2k-c10-queue-tv-clinic (3x2 = 48x32, Class B)
# Wall-mounted slim hospital waiting-room display showing green/blue room
# numbers and patient queue ticket list
# ---------------------------------------------------------------------------
def build_queue_tv_clinic() -> Image.Image:
    c = Canvas(48, 32)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    TL, BL, NV, GR, YL, RD, PV = (
        P["teal"],
        P["blue"],
        P["navy"],
        P["green"],
        P["yellow"],
        P["red"],
        P["pavement"],
    )

    # Subtle steel wall-mount top brackets peeking 2px above panel
    for bx in (12, 33):
        c.rect(bx, 2, bx + 2, 3, ST[2])
        c.set(bx + 1, 2, ST[4])

    # Slim wall drop shadow (bottom-right, 1px crisp)
    c.hline(5, 45, 28, PV[1])
    c.vline(45, 6, 28, PV[1])

    # Class B Slim LCD/OLED Wall Display Frame (x=3..44, y=4..27)
    # 1-2px physically slim top metallic bezel (NO thick CRT roof!)
    c.hline(3, 44, 4, ST[5])
    c.hline(3, 44, 5, KU[2])
    c.rect(3, 6, 44, 27, KU[1])
    c.box_outline(4, 5, 43, 26, KU[0], CW[5])
    c.set(42, 26, GR[4])  # tiny green power status LED on lower-right bezel

    # Active LCD screen area: x=5..42, y=6..25 (38 x 20 px)
    # Top clinical title bar (y=6..8)
    c.rect(5, 6, 42, 8, NV[2])
    c.hline(5, 42, 6, BL[2])
    c.cross_plus(7, 7, GR[5], arm=1)  # hospital cross
    c.hline(10, 22, 7, W[6])          # header title text bar
    c.hline(36, 41, 7, YL[4])         # digital clock readout

    # Vertical divider between Left Clinic Rooms (x=5..24) & Right Queue List (x=26..42)
    c.vline(25, 9, 25, CW[3])

    # Left half: 3 Clinic Consultation Room Call Rows (5px tall each: y=9..13, 15..19, 21..25)
    # Row 1 (y=9..13): Room 1 (Green badge + active yellow highlight '104')
    # Row 2 (y=15..19): Room 2 (Blue badge + white '218')
    # Row 3 (y=21..25): Room 3 (Teal badge + white '305')
    rows = [
        (9, GR[3], GR[4], YL[5], "104"),
        (15, BL[3], BL[4], W[6], "218"),
        (21, TL[3], TL[4], W[6], "305"),
    ]
    for ry, bdark, blight, num_col, digits in rows:
        # Colored room badge (x=6..11, ry..ry+4)
        c.rect(6, ry, 11, ry + 4, bdark)
        c.hline(6, 11, ry, blight)
        c.hline(7, 10, ry + 1, W[6])
        c.hline(7, 9, ry + 3, CW[4])
        # Dark high-contrast number display box (x=12..24, ry..ry+4) with crisp 3px-tall pixel digits!
        c.rect(12, ry, 24, ry + 4, NV[0])
        dy = ry + 1
        if digits == "104":
            # '1' at x=14
            c.vline(14, dy, dy + 2, num_col)
            # '0' at x=16..18
            c.box_outline(16, dy, 18, dy + 2, num_col)
            # '4' at x=20..22
            c.vline(20, dy, dy + 1, num_col)
            c.hline(20, 22, dy + 1, num_col)
            c.vline(22, dy, dy + 2, num_col)
        elif digits == "218":
            # '2' at x=13..15
            c.hline(13, 15, dy, num_col)
            c.set(15, dy + 1, num_col)
            c.hline(13, 15, dy + 1, num_col)
            c.hline(13, 15, dy + 2, num_col)
            c.set(15, dy + 2, num_col)
            c.set(13, dy + 2, num_col)
            c.set(13, dy + 1, NV[0])
            # '1' at x=17
            c.vline(17, dy, dy + 2, num_col)
            # '8' at x=19..21
            c.rect(19, dy, 21, dy + 2, num_col)
            c.set(20, dy, num_col)
            c.set(20, dy + 1, CW[3])
        else:  # '305'
            # '3' at x=13..15
            c.hline(13, 15, dy, num_col)
            c.hline(14, 15, dy + 1, num_col)
            c.hline(13, 15, dy + 2, num_col)
            # '0' at x=17..19
            c.box_outline(17, dy, 19, dy + 2, num_col)
            # '5' at x=21..23
            c.hline(21, 23, dy, num_col)
            c.set(21, dy + 1, num_col)
            c.set(22, dy + 1, num_col)
            c.hline(21, 23, dy + 2, num_col)

    # Right half (x=26..41):
    # Top 'NOW CALLING' highlighted card (y=10..16)
    c.box_outline(26, 10, 41, 16, TL[3], W[6])
    c.hline(27, 40, 11, TL[4])
    # Bell / alert red dot + bold dark call digits inside white card
    c.rect(28, 13, 29, 14, RD[3])
    c.vline(32, 12, 15, NV[1])
    c.box_outline(34, 12, 36, 15, NV[1])
    c.vline(39, 12, 15, NV[1])
    c.hline(38, 39, 13, NV[1])

    # Bottom Waiting Patient Queue List (y=18..24: 3 ticket strips)
    wait_cols = [GR[3], BL[3], TL[3]]
    for idx, wy in enumerate((18, 20, 22)):
        c.rect(26, wy, 41, wy + 1, CW[4] if idx % 2 == 0 else W[6])
        c.rect(27, wy, 29, wy + 1, wait_cols[idx])
        c.hline(31, 36, wy, CW[1])
        c.hline(38, 40, wy, BL[3])

    return c.im


# ---------------------------------------------------------------------------
# 6. mo2k-c10-med-chart-rack (2x2 = 32x32, Class C)
# Rolling aluminum hospital ward chart trolley filled with color-tabbed
# patient medical clipboards and laptop
# ---------------------------------------------------------------------------
def build_med_chart_rack() -> Image.Image:
    c = Canvas(32, 32)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    TL, BL, GR, RD, YL, PK, AS = (
        P["teal"],
        P["blue"],
        P["green"],
        P["red"],
        P["yellow"],
        P["pink"],
        P["asphalt"],
    )

    # Ground contact shadow (offset bottom-right for Class C open frame)
    c.rect(5, 29, 28, 30, AS[1])
    c.hline(7, 27, 28, AS[2])

    # Class C depth-offset 4 caster wheels:
    # Rear casters (higher & darker: y=25..27 at x=7..8 and x=23..24)
    for rx in (7, 23):
        c.rect(rx, 25, rx + 1, 26, ST[2])
        c.rect(rx, 26, rx + 1, 27, KU[2])
    # Front casters (lower & brighter: y=27..29 at x=5..6 and x=25..26)
    for fx in (5, 25):
        c.rect(fx, 26, fx + 1, 27, ST[5])
        c.rect(fx, 28, fx + 1, 29, KU[0])
        c.set(fx, 28, KU[2])

    # Lower wire shelf (x=5..26, y=24..25) with white stack of medical forms
    c.hline(6, 25, 23, ST[2])  # rear wire rail
    c.rect(9, 22, 18, 24, W[5])  # spare chart paper stack
    c.hline(9, 18, 22, W[6])
    c.hline(5, 26, 25, ST[4])  # front lower tubular rail
    c.hline(5, 26, 26, ST[1])

    # Slender tubular aluminum vertical side frames (back posts x=6,24; front posts x=5,26)
    c.vline(6, 9, 25, ST[2])
    c.vline(24, 9, 25, ST[2])
    c.vline(5, 10, 26, ST[5])
    c.vline(26, 10, 26, ST[3])

    # Curved tubular push handles on left (x=3..4) and right (x=27..28)
    c.hline(3, 5, 9, ST[5])
    c.vline(3, 10, 12, ST[4])
    c.hline(3, 5, 13, ST[2])
    c.hline(26, 28, 9, ST[4])
    c.vline(28, 10, 12, ST[2])
    c.hline(26, 28, 13, ST[1])

    # Upper worktop tray (x=5..26, y=8..12: 4px 3/4 tray deck + 1px front bar)
    c.hline(5, 26, 8, ST[2])
    c.rect(6, 9, 25, 11, CW[4])
    c.hline(5, 26, 12, ST[5])
    c.hline(5, 26, 13, ST[1])

    # Open clinical ward laptop on left-center of top tray (x=7..17, y=2..11)
    # Slim 1px top bezel open LCD screen (y=2..8)
    c.hline(7, 17, 2, ST[5])
    c.box_outline(7, 3, 17, 8, KU[1], CW[5])
    c.hline(8, 16, 4, BL[3])   # EMR header bar
    c.rect(8, 5, 11, 7, TL[4])  # vitals chart block
    c.hline(13, 16, 6, BL[4])
    # Foreshortened 3/4 laptop keyboard deck (y=9..11)
    c.rect(7, 9, 17, 11, ST[4])
    c.hline(8, 16, 10, KU[2])  # keyboard keys

    # Mouse & small handheld barcode scanner on right of top tray (x=19..24, y=7..11)
    c.rect(19, 9, 24, 11, TL[2])  # teal mouse pad
    c.rect(20, 9, 21, 10, W[6])   # wireless mouse
    c.rect(23, 6, 24, 9, KU[1])   # scanner in holder
    c.set(23, 6, TL[4])

    # Middle Hanging Chart Rack (x=6..25, y=14..21): 6 upright color-tabbed patient clipboards!
    charts = [
        (7, 8, RD[3], RD[4]),
        (10, 11, BL[3], BL[4]),
        (13, 14, TL[3], TL[4]),
        (16, 17, YL[3], YL[4]),
        (19, 20, GR[3], GR[4]),
        (22, 23, PK[3], PK[4]),
    ]
    c.hline(6, 25, 14, ST[2])  # rear hanging bar
    for cx0, cx1, cdark, clight in charts:
        c.hline(cx0, cx1, 14, ST[6])  # silver clipboard clip top
        c.hline(cx0, cx1, 15, W[6])   # white medical chart paper top edge
        c.hline(cx0, cx1, 16, clight) # color index tab
        c.rect(cx0, 17, cx1, 21, cdark)
        c.set(cx0, 19, W[5])          # bed number sticker
    # Front aluminum chart retainer bar across y=17
    c.hline(6, 25, 17, ST[5])

    return c.im


# ---------------------------------------------------------------------------
# 7. mo2k-c10-med-dispense-crt (2x2 = 32x32, Class A)
# Wheeled blue-and-white multi-drawer nurse medication-dispensing cart with
# top pill cups and scanner
# ---------------------------------------------------------------------------
def build_med_dispense_crt() -> Image.Image:
    c = Canvas(32, 32)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    BL, TL, RD, YL, GR, GL, AS = (
        P["blue"],
        P["teal"],
        P["red"],
        P["yellow"],
        P["green"],
        P["glass"],
        P["asphalt"],
    )

    # Bottom-right opaque contact shadow
    c.rect(5, 29, 28, 30, AS[1])

    # 4 medical caster wheels below bumper base (y=28..30)
    for wx in (6, 22):
        c.rect(wx, 28, wx + 2, 28, ST[4])
        c.rect(wx, 29, wx + 1, 30, KU[0])
        c.set(wx + 1, 29, KU[2])

    # Dark grey wrap-around corner bumper base (x=4..26, y=26..27)
    c.hline(4, 26, 26, ST[3])
    c.hline(4, 26, 27, ST[1])

    # Blue ergonomic push handle on left (x=3..4, y=8..14)
    c.hline(3, 4, 8, BL[4])
    c.vline(3, 9, 13, BL[3])
    c.hline(3, 4, 14, BL[1])

    # Clip-on yellow/white sharps & med-waste bin on right side (x=26..28, y=13..22)
    c.rect(26, 13, 28, 14, YL[4])  # yellow biohazard lid (3/4 top)
    c.hline(26, 28, 15, YL[2])
    c.rect(26, 16, 28, 22, CW[3])
    c.vline(28, 14, 22, CW[0])
    c.set(27, 18, RD[3])           # tiny biohazard dot

    # Main Cabinet Body (strictly vertical left/right boundaries x=5..25, y=5..25)
    # Class A 6px deep 3/4 recessed top tray deck (y=5..10) + 1px front lip (y=11) + 1px eave shadow (y=12)
    c.hline(5, 25, 5, CW[1])       # back raised gallery rim
    c.rect(6, 6, 24, 10, W[5])     # flat molded clinical worktop plane
    c.hline(6, 20, 6, W[6])
    c.vline(5, 5, 25, CW[0])       # strictly vertical left cabinet contour
    c.vline(25, 5, 25, CW[0])      # strictly vertical right cabinet contour
    c.hline(6, 24, 11, W[6])       # crisp 1px front deck lip
    c.hline(6, 24, 12, CW[1])      # 1px under-lip eave shadow

    # Props on Class A top deck:
    # Left-center (x=7..16, y=4..9): cluster of white/clear pill cups & colorful medication doses
    pill_cups = [(7, 6, RD[4]), (10, 5, BL[4]), (13, 6, YL[4]), (9, 8, TL[4]), (13, 8, PK_COL := P["pink"][4])]
    for px0, py0, pcol in pill_cups:
        c.rect(px0, py0, px0 + 1, py0 + 1, GL[6])
        c.set(px0, py0, pcol)
    # Right (x=19..23, y=3..9): upright cordless barcode med scanner in dock
    c.rect(19, 8, 23, 9, ST[2])    # dock base
    c.rect(20, 3, 22, 4, KU[2])    # scanner head 3/4 top
    c.set(19, 4, RD[4])            # optical window
    c.rect(20, 5, 21, 8, BL[2])    # blue handle grip
    c.set(22, 8, GR[4])            # green docked LED

    # Front Multi-Drawer Bank (y=13..25, x=6..24)
    c.rect(6, 13, 24, 25, W[5])    # white steel cabinet stiles
    c.set(24, 13, RD[3])           # red central keylock indicator

    # Row 1 (y=13..15): 2 small light-blue stat drawers (x=7..14, x=16..23)
    for dx0, dx1 in [(7, 14), (16, 23)]:
        c.rect(dx0, 13, dx1, 14, BL[4])
        c.hline(dx0, dx1, 15, BL[2])
        c.hline(dx0 + 2, dx0 + 4, 14, ST[6])  # pull
        c.set(dx0 + 1, 13, W[6])              # label

    # Row 2 (y=16..18): 3 unit-dose patient pill cassette bins (x=7..11, 13..17, 19..23)
    for dx0, dx1 in [(7, 11), (13, 17), (19, 23)]:
        c.rect(dx0, 16, dx1, 17, BL[3])
        c.hline(dx0, dx1, 18, BL[1])
        c.hline(dx0 + 1, dx1 - 1, 16, BL[4])
        c.set(dx0 + 1, 17, W[6])

    # Row 3 (y=19..21): 2 medium blue medication drawers
    for dx0, dx1 in [(7, 14), (16, 23)]:
        c.rect(dx0, 19, dx1, 20, BL[3])
        c.hline(dx0, dx1, 21, BL[1])
        c.hline(dx0 + 2, dx0 + 5, 20, ST[5])

    # Row 4 (y=22..25): 1 full-width deep IV/supply drawer (x=7..23)
    c.rect(7, 22, 23, 24, BL[2])
    c.hline(7, 23, 22, BL[3])
    c.hline(7, 23, 25, BL[0])
    c.hline(13, 17, 23, ST[6])     # wide center pull handle

    return c.im


# ---------------------------------------------------------------------------
# 8. mo2k-c10-sanitizer-stand (1x3 = 16x48, Class C)
# Sleek white hospital entrance contactless hand-sanitizer stand with facial
# thermal scanner screen on top
# ---------------------------------------------------------------------------
def build_sanitizer_stand() -> Image.Image:
    c = Canvas(16, 48)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    TL, GL, GR, KN, AS = P["teal"], P["glass"], P["green"], P["kinari"], P["asphalt"]

    # Ground contact shadow (bottom-right)
    c.rect(4, 45, 13, 46, AS[1])
    c.hline(5, 12, 44, AS[2])

    # Weighted circular/rounded 3/4 floor base disc (x=3..12, y=40..45)
    c.hline(5, 10, 40, CW[1])
    c.rect(4, 41, 11, 43, W[5])
    c.hline(5, 9, 41, W[6])        # sunlit top-left disc highlight
    c.vline(3, 42, 44, CW[1])
    c.vline(12, 42, 44, CW[0])
    c.hline(4, 11, 44, CW[3])      # front base thickness upper
    c.hline(4, 11, 45, ST[2])      # steel weighted bottom rim
    c.rect(6, 40, 9, 42, ST[4])    # chrome pole flange collar

    # Slender Class C vertical tubular pole (x=6..9, y=13..40)
    c.vline(6, 13, 40, CW[1])
    c.vline(7, 13, 40, W[6])
    c.vline(8, 13, 40, CW[4])
    c.vline(9, 13, 40, CW[0])

    # Top: Facial Thermal Scanner Tablet (x=4..11, y=1..12)
    # Tiny IR thermal camera module on top edge (x=7..8, y=1..2)
    c.rect(6, 1, 9, 2, KU[2])
    c.set(7, 1, GL[5])             # IR lens glint
    # Slim 1px silver upper rim + dark tablet frame (x=4..11, y=3..12)
    c.hline(4, 11, 2, ST[5])
    c.box_outline(4, 3, 11, 12, KU[1], GL[2])
    # Face thermal scan graphic on screen (x=5..10, y=4..9)
    c.set(5, 4, GR[5])             # green scan reticle corners
    c.set(10, 4, GR[5])
    c.rect(7, 5, 8, 6, KN[4])      # scanned face silhouette
    c.rect(6, 7, 9, 8, W[6])       # shoulders silhouette
    # Glowing emerald '36.5 OK' pass bar at bottom of tablet (y=10..11)
    c.rect(5, 10, 10, 11, GR[3])
    c.hline(6, 9, 10, GR[5])

    # Middle: Sleek White Contactless Hand-Sanitizer Dispenser Housing (x=3..12, y=17..30)
    # 3px curved 3/4 top cap (y=17..19)
    c.hline(5, 10, 17, CW[1])
    c.rect(4, 18, 11, 19, W[6])
    c.set(11, 19, CW[4])
    # Dispenser side contours (x=3 and x=12, y=19..29)
    c.vline(3, 19, 29, CW[1])
    c.vline(12, 19, 29, CW[0])
    # Upper reservoir body (x=4..11, y=20..24)
    c.rect(4, 20, 11, 24, W[5])
    c.vline(11, 20, 24, CW[3])
    c.hline(4, 11, 20, TL[3])      # clean hospital teal accent band
    # Clear sanitizer gel level sight-window in center (x=7..8, y=21..23)
    c.rect(7, 21, 8, 23, GL[5])
    c.set(7, 21, GL[6])
    c.set(7, 24, GR[4])            # ready indicator LED

    # Dark recessed contactless hand-sensor alcove (x=5..10, y=25..28)
    c.vline(4, 25, 29, W[5])
    c.vline(11, 25, 29, CW[3])
    c.rect(5, 25, 10, 28, CW[0])
    c.hline(6, 9, 25, KU[1])
    c.set(7, 25, GL[6])            # glowing nozzle sensor dot

    # Protruding 3/4 drip-catcher tray lip at bottom of dispenser (x=4..11, y=29..30)
    c.hline(4, 11, 29, W[6])
    c.hline(4, 11, 30, CW[2])

    return c.im


# ---------------------------------------------------------------------------
# 9. mo2k-c10-hosp-dir-sign (2x3 = 32x48, Class B)
# Clean color-coded hospital directory pillar marking ER (red), Internal Med
# (blue), Pediatrics (yellow), and Pharmacy (green)
# ---------------------------------------------------------------------------
def build_hosp_dir_sign() -> Image.Image:
    c = Canvas(32, 48)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    NV, TL, RD, BL, YL, GR, AS = (
        P["navy"],
        P["teal"],
        P["red"],
        P["blue"],
        P["yellow"],
        P["green"],
        P["asphalt"],
    )

    # Bottom-right opaque contact shadow
    c.rect(6, 45, 29, 46, AS[1])
    c.rect(27, 9, 28, 45, AS[1])

    # Stepped brushed-steel architectural plinth base (x=4..27, y=41..45)
    c.hline(4, 27, 41, ST[2])
    c.hline(5, 26, 42, ST[5])      # 3/4 stepped plinth top ledge
    c.rect(4, 43, 27, 45, ST[1])
    c.hline(5, 26, 43, ST[3])

    # Strictly vertical directory monolith frame (x=5..26, y=3..41)
    # 4px 3/4 top aluminum cap plane (y=3..6) + 1px bright front bevel (y=7)
    c.hline(5, 26, 3, ST[1])
    c.rect(6, 4, 25, 6, ST[5])
    c.hline(6, 22, 4, ST[6])
    c.hline(6, 25, 7, W[6])

    # Brushed aluminum vertical side mullions (x=5..6 and x=25..26)
    c.vline(5, 4, 41, ST[1])
    c.vline(6, 8, 40, ST[5])
    c.vline(25, 8, 40, ST[3])
    c.vline(26, 4, 41, ST[0])

    # Illuminated Deep-Navy Hospital Header (x=7..24, y=8..13)
    c.rect(7, 8, 24, 12, NV[1])
    c.rect(8, 8, 12, 12, TL[3])    # teal cross square badge
    c.cross_plus(10, 10, W[6], arm=1)
    c.hline(14, 22, 9, W[6])       # hospital name bar
    c.hline(14, 20, 11, CW[4])     # subtitle bar
    c.hline(7, 24, 13, TL[4])      # glowing cyan/teal divider rule

    # Clean White Illuminated Wayfinding Face (x=7..24, y=14..40)
    c.rect(7, 14, 24, 40, W[5])

    # 4 Color-Coded Department Directory Bands:
    # 1) ER — Red (y=15..19, arrow right ->)
    # 2) Internal Med — Blue (y=21..25, arrow left <-)
    # 3) Pediatrics — Yellow (y=27..31, arrow up ^)
    # 4) Pharmacy — Green (y=33..37, arrow right ->)
    bands = [
        (15, RD[2], RD[3], RD[4], W[6], "right"),
        (21, BL[2], BL[3], BL[4], W[6], "left"),
        (27, YL[2], YL[3], YL[4], KU[1], "up"),
        (33, GR[2], GR[3], GR[4], W[6], "right"),
    ]
    for by, fcol, mcol, hcol, tcol, arrow in bands:
        # Left floor number box (x=8..10)
        c.rect(8, by, 10, by + 4, fcol)
        c.vline(9, by + 1, by + 3, W[6])
        # Main department color bar (x=11..23)
        c.rect(11, by, 23, by + 4, mcol)
        c.hline(11, 23, by, hcol)
        # Readable pixel label blocks (x=12..17)
        c.hline(12, 17, by + 1, tcol)
        c.hline(12, 15, by + 3, tcol)
        # Crisp directional arrow on right (x=19..22)
        if arrow == "right":
            c.hline(19, 22, by + 2, tcol)
            c.set(21, by + 1, tcol)
            c.set(21, by + 3, tcol)
        elif arrow == "left":
            c.hline(19, 22, by + 2, tcol)
            c.set(20, by + 1, tcol)
            c.set(20, by + 3, tcol)
        else:  # up
            c.vline(21, by + 1, by + 3, tcol)
            c.set(20, by + 2, tcol)
            c.set(22, by + 2, tcol)

    # Bottom 'YOU ARE HERE' floor map strip (y=39..40)
    c.rect(8, 39, 23, 40, CW[3])
    c.hline(10, 21, 39, W[6])
    c.set(15, 39, RD[3])           # red 'You Are Here' locator dot

    return c.im


# ---------------------------------------------------------------------------
# 10. mo2k-c10-linen-hamper-h (2x2 = 32x32, Class C)
# Wheeled tubular hospital housekeeping cart with heavy blue canvas linen
# hamper bag and folded clean white sheets
# ---------------------------------------------------------------------------
def build_linen_hamper_h() -> Image.Image:
    c = Canvas(32, 32)
    W, CW, ST, KU = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    BL, NV, TL, GL, AS = P["blue"], P["navy"], P["teal"], P["glass"], P["asphalt"]

    # Ground contact shadow
    c.rect(5, 29, 29, 30, AS[1])
    c.hline(7, 27, 28, AS[2])

    # Class C depth-offset 4 caster wheels:
    # Rear casters (y=26..27 at x=7..8 and x=24..25)
    for rx in (7, 24):
        c.rect(rx, 26, rx + 1, 27, KU[2])
    # Front casters (y=27..29 at x=5..6 and x=26..27)
    for fx in (5, 26):
        c.rect(fx, 26, fx + 1, 27, ST[5])
        c.rect(fx, 28, fx + 1, 29, KU[0])
        c.set(fx, 28, KU[2])

    # Lower tubular chrome chassis rail (x=4..27, y=25..26)
    c.hline(4, 27, 25, ST[5])
    c.hline(4, 27, 26, ST[2])

    # Far-left tubular push handle loop (x=2..3, y=7..12)
    c.hline(2, 4, 7, ST[5])
    c.vline(2, 8, 11, ST[4])
    c.hline(2, 4, 12, ST[2])

    # --- Left Section (x=4..16): Heavy Blue Canvas Linen Hamper Bag ---
    # 3/4 Chrome Top Hoop Rim (x=4..16, y=5..9)
    c.hline(4, 16, 5, ST[3])       # rear rim bar
    c.vline(4, 5, 25, ST[5])       # left front chrome upright
    c.vline(16, 5, 25, ST[4])      # center divider chrome upright
    # Puffed soiled pale-blue/white hospital sheets peeking inside hamper mouth (x=5..15, y=6..8)
    c.rect(5, 6, 15, 8, CW[4])
    c.rect(6, 6, 10, 7, W[6])      # white pillowcase corner mound
    c.rect(11, 6, 14, 8, GL[6])    # pale-blue patient gown corner
    c.set(9, 8, CW[2])             # rumpled crease
    # Front chrome hoop bar (y=9) with blue canvas snap loops wrapped over it!
    c.hline(4, 16, 9, ST[6])
    for sx in (6, 9, 12, 14):
        c.rect(sx, 9, sx, 10, BL[2])

    # Hanging heavy blue canvas bag body (x=5..15, y=10..24)
    for bx in range(5, 16):
        # Vertical canvas pleat shading (top-left sunlit, vertical folds, right shadow)
        if bx in (5, 6):
            col = BL[4]
        elif bx in (8, 11):
            col = BL[2]  # vertical fold trough
        elif bx >= 14:
            col = NV[2]
        else:
            col = BL[3]
        bot_y = 24 if 6 <= bx <= 14 else 23  # heavy rounded bottom sag!
        c.vline(bx, 10, bot_y, col)
    c.hline(6, 14, 24, NV[1])      # weighted bottom seam of canvas bag
    # Crisp white 'LINEN' patch sewn onto front of blue bag (x=8..12, y=14..16)
    c.rect(8, 14, 12, 16, W[5])
    c.hline(9, 11, 15, BL[3])

    # --- Right Section (x=16..27): 2-Tier Clean Folded White Sheets Rack ---
    # Rear-right chrome post cue + front-right chrome upright (x=27)
    c.vline(25, 5, 8, ST[2])
    c.hline(16, 27, 5, ST[3])      # top guard rail back

    # Upper Shelf (y=6..14): Stacked crisp folded clean white hospital bedsheets!
    # 4px 3/4 sunlit top surface of folded sheet stack (x=17..26, y=6..9)
    c.rect(17, 6, 26, 9, W[6])
    c.hline(17, 26, 6, CW[3])
    c.vline(26, 6, 13, CW[4])
    # Layered folded front edges (y=10..13: 2 distinct folded white sheets!)
    c.hline(17, 25, 10, CW[3])     # fold crease 1
    c.hline(17, 25, 11, W[6])      # sheet layer 2 ridge
    c.hline(17, 25, 12, CW[3])     # fold crease 2
    c.hline(17, 25, 13, W[5])      # sheet layer 3 ridge
    c.hline(16, 27, 14, ST[5])     # middle chrome wire shelf bar
    c.hline(16, 27, 15, ST[2])

    # Lower Shelf (y=16..24): Clean folded white pillowcases (left) & mint-teal ward towels (right)
    # Left stack (x=17..21, y=16..24): crisp white stack
    c.rect(17, 16, 21, 18, W[6])   # 3px 3/4 top
    c.hline(17, 21, 19, CW[3])
    c.hline(17, 21, 20, W[6])
    c.hline(17, 21, 21, CW[3])
    c.rect(17, 22, 21, 24, W[5])

    # Right stack (x=22..26, y=16..24): calm clinical mint-teal towel stack
    c.rect(22, 16, 26, 18, TL[5])  # 3px 3/4 top
    c.hline(22, 26, 19, TL[3])
    c.hline(22, 26, 20, TL[4])
    c.hline(22, 26, 21, TL[2])
    c.rect(22, 22, 26, 24, TL[4])

    # Front-right chrome upright post drawn over right edge (x=27, y=5..26)
    c.vline(27, 5, 26, ST[4])
    c.set(27, 5, ST[6])

    return c.im


# ---------------------------------------------------------------------------
# Strict Verification + 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
SPRITES = [
    ("mo2k-c10-nurse-station-lg", "4x2 (64x32) | Class B", build_nurse_station_lg),
    ("mo2k-c10-hosp-reception", "4x2 (64x32) | Class B", build_hosp_reception),
    ("mo2k-c10-hosp-wait-bench4", "4x2 (64x32) | Class A", build_hosp_wait_bench4),
    ("mo2k-c10-hosp-kiosk-pay", "2x3 (32x48) | Class B", build_hosp_kiosk_pay),
    ("mo2k-c10-queue-tv-clinic", "3x2 (48x32) | Class B", build_queue_tv_clinic),
    ("mo2k-c10-med-chart-rack", "2x2 (32x32) | Class C", build_med_chart_rack),
    ("mo2k-c10-med-dispense-crt", "2x2 (32x32) | Class A", build_med_dispense_crt),
    ("mo2k-c10-sanitizer-stand", "1x3 (16x48) | Class C", build_sanitizer_stand),
    ("mo2k-c10-hosp-dir-sign", "2x3 (32x48) | Class B", build_hosp_dir_sign),
    ("mo2k-c10-linen-hamper-h", "2x2 (32x32) | Class C", build_linen_hamper_h),
]


def verify_image(name: str, im: Image.Image) -> None:
    pv = 0
    av = 0
    black = 0
    raw = im.tobytes()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a == 0:
            continue
        if a != 255:
            av += 1
        if (r, g, b) == (0, 0, 0):
            black += 1
        if (r, g, b) not in ALLOWED_RGB:
            pv += 1
    if pv or av or black:
        raise AssertionError(f"{name}: pv={pv}, av={av}, black={black}")


def build_preview_sheet(rendered: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    cols = 3
    rows = 4
    cell_w = 300
    cell_h = 250
    pad = 16
    header_h = 52
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    bg = (32, 30, 48, 255)       # kuro[1]
    card_bg = (47, 46, 66, 255)  # kuro[2]
    grid_bg = (65, 66, 87, 255)  # kuro[3]
    border = (114, 118, 133, 255)
    txt_main = (252, 250, 244, 255)
    txt_sub = (164, 220, 192, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c10_b06 (Hospital Lobby, Nurse Station & Reception) | 4x QA Sheet [fable-city locked]",
        fill=txt_main,
        font=font,
    )

    for idx, (sid, meta, im) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx = pad + col_i * cell_w
        cy = header_h + pad + row_i * cell_h

        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6], fill=card_bg, outline=border)

        # Checkerboard behind 4x sprite to make binary silhouette & contact shadow unmistakable
        im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        sx = cx + (cell_w - im4.width) // 2
        sy = cy + 36 + (185 - im4.height) // 2

        for ty in range(0, im4.height, 16):
            for tx in range(0, im4.width, 16):
                chk = grid_bg if ((tx // 16 + ty // 16) % 2 == 0) else card_bg
                draw.rectangle(
                    [sx + tx, sy + ty, sx + min(tx + 16, im4.width) - 1, sy + min(ty + 16, im4.height) - 1],
                    fill=chk,
                )
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=border)
        sheet.alpha_composite(im4, (sx, sy))

        # 1x inset top-right
        sheet.alpha_composite(im, (cx + cell_w - im.width - 14, cy + 10))

        draw.text((cx + 12, cy + 10), f"{idx + 1}. {sid}", fill=txt_main, font=font)
        draw.text((cx + 12, cy + 24), meta, fill=txt_sub, font=font)

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        im = fn()
        verify_image(sid, im)
        out_file = PIECES_DIR / f"{sid}.png"
        im.save(out_file)
        rendered.append((sid, meta, im))
        print(f"SAVED {out_file.name}: {im.width}x{im.height} (pv=0, av=0, black=0)")

    preview_path = HERE / "preview_4x.png"
    build_preview_sheet(rendered, preview_path)
    print(f"SAVED {preview_path}")


if __name__ == "__main__":
    main()
