#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Modern Objects 2000
Category: c10_hospital_clinic / Batch: c10_b04 (치과·피부과·한의원·물리치료실 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)

RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in PAL_DATA["ramps"].items()
}
ALLOWED_RGB = {c[:3] for ramp in RAMPS.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not exist in locked palette"

TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color[3] == 255 and color[:3] not in ALLOWED_RGB:
                raise ValueError(f"Palette violation RGB: {color}")
            self.px[x, y] = color

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
        round_corners: bool = False,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        if round_corners:
            self.hline(x0 + 1, x1 - 1, y0, outline)
            self.hline(x0 + 1, x1 - 1, y1, outline)
            self.vline(x0, y0 + 1, y1 - 1, outline)
            self.vline(x1, y0 + 1, y1 - 1, outline)
        else:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


def R(name: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[name][idx]


# ---------------------------------------------------------------------------
# 1. mo2k-c10-dental-chair-un (3x3 = 48x48, Class A)
# Reclined mint-teal modern dental treatment chair with overhead articulating
# lamp, cuspidor basin, and drill instrument arm
# ---------------------------------------------------------------------------
def draw_dental_chair_un() -> Canvas:
    c = Canvas(48, 48)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    w_out = R("kawara", 2)
    w_dk = R("coolwhite", 1)
    w_md = R("coolwhite", 3)
    w_lt = R("white", 5)
    w_hi = R("white", 6)
    t_out = R("teal", 0)
    t_dk = R("teal", 1)
    t_md = R("teal", 2)
    t_br = R("teal", 3)
    t_lt = R("teal", 4)
    t_hi = R("teal", 5)
    st_out = R("steel", 1)
    st_dk = R("steel", 2)
    st_md = R("steel", 4)
    st_lt = R("steel", 6)

    # Ground contact shadows (bottom-right offset)
    c.rect(5, 43, 17, 45, sh2)
    c.rect(6, 44, 16, 44, sh1)
    c.rect(19, 44, 36, 46, sh2)
    c.rect(20, 45, 35, 45, sh1)

    # --- Left Side Cuspidor & Assistant Unit Column (Class A: x=4..16, y=19..43) ---
    c.box_outline(4, 19, 16, 43, w_out, w_md, round_corners=True)
    # 6px 3/4 top deck (y=20..25)
    c.rect(5, 20, 15, 25, w_lt)
    c.hline(5, 14, 20, w_hi)
    c.hline(5, 15, 25, w_hi)  # front lip highlight
    c.hline(5, 15, 26, w_dk)  # under-lip eave shadow
    # Front body shading (left lit, right shaded)
    c.rect(5, 27, 9, 42, w_lt)
    c.rect(10, 27, 13, 42, w_md)
    c.rect(14, 27, 15, 42, w_dk)
    c.hline(5, 15, 42, R("coolwhite", 0))
    # Front access panel seam & teal clinic badge
    c.rect(6, 30, 13, 39, w_md)
    c.vline(6, 30, 39, w_hi)
    c.hline(6, 13, 30, w_dk)
    c.hline(7, 12, 32, t_br)
    # Recessed ceramic cuspidor bowl (ellipse 7x5 on top deck)
    c.ellipse_fill(9.5, 22.5, 3.6, 2.1, w_dk)
    c.ellipse_fill(9.5, 22.5, 2.7, 1.4, R("glass", 5))
    c.set(9, 22, R("glass", 3))  # drain swirl
    c.set(8, 22, w_hi)
    # Chrome cup-filler spout & small rinsing paper cup on right of bowl
    c.vline(13, 18, 21, st_dk)
    c.set(12, 18, st_lt)
    c.rect(13, 22, 14, 24, R("blue", 5))
    c.set(13, 22, w_hi)
    # Suction hose hanging on left side of unit
    c.vline(3, 25, 36, st_dk)
    c.vline(4, 36, 38, st_dk)
    c.rect(3, 23, 4, 25, t_br)

    # --- Overhead Articulating Lamp Post & Boom Arm ---
    # Vertical post rising from rear of side unit (x=8..10, y=5..19)
    c.vline(8, 5, 19, st_dk)
    c.vline(9, 5, 19, st_lt)
    c.vline(10, 5, 19, st_md)
    # Knuckle joint at top-left
    c.rect(7, 4, 11, 6, w_out)
    c.rect(8, 4, 10, 5, w_lt)
    # Horizontal articulating boom arm (x=11..28, y=3..5)
    c.hline(11, 27, 3, w_hi)
    c.hline(11, 27, 4, w_md)
    c.hline(11, 26, 5, w_out)
    # Mid joint & drop yoke to LED dental light head
    c.rect(19, 3, 21, 5, st_md)
    c.vline(27, 4, 7, st_dk)
    c.vline(28, 4, 7, st_lt)
    # Overhead Dental Exam Light Head (x=23..33, y=6..11)
    c.box_outline(24, 6, 32, 11, w_out, w_lt, round_corners=True)
    c.hline(25, 31, 7, w_hi)
    # Dual grab handles on lamp sides
    c.vline(23, 7, 10, st_md)
    c.vline(33, 7, 10, st_dk)
    # Glowing reflector lens face
    c.rect(25, 8, 31, 10, R("glass", 6))
    c.rect(26, 9, 30, 10, R("yellow", 5))
    c.set(27, 8, w_hi)
    c.set(29, 8, w_hi)

    # --- Main Reclined Mint-Teal Dental Chair (Class A: x=17..36) ---
    # Heavy white hydraulic floor base (x=20..33, y=40..44)
    c.box_outline(20, 40, 33, 44, w_out, w_md, round_corners=True)
    c.hline(21, 32, 41, w_lt)
    c.hline(21, 32, 42, w_md)
    c.hline(21, 32, 43, w_dk)
    # Hydraulic lift column under seat
    c.rect(24, 37, 29, 40, st_dk)
    c.rect(25, 37, 27, 40, st_md)

    # Headrest (x=23..30, y=12..17) - 4px 3/4 top cushion + front edge
    c.box_outline(23, 12, 30, 17, t_out, t_br, round_corners=True)
    c.rect(24, 13, 29, 15, t_lt)
    c.hline(24, 28, 13, t_hi)
    c.hline(24, 29, 16, t_md)
    # Neck steel bracket
    c.rect(25, 17, 28, 18, st_md)

    # Wide Ergonomic Backrest (x=19..34, y=18..28)
    c.box_outline(19, 18, 34, 28, t_out, t_br, round_corners=True)
    # Top thickness of backrest (y=19..21)
    c.hline(20, 33, 19, t_hi)
    c.hline(20, 33, 20, t_lt)
    # Contoured lumbar upholstery & side bolsters
    c.rect(20, 21, 22, 27, t_lt)
    c.rect(23, 21, 30, 27, t_br)
    c.rect(31, 21, 33, 27, t_md)
    c.hline(23, 30, 24, t_md)  # cushion stitch crease
    c.hline(23, 30, 25, t_lt)

    # Left & Right Padded Armrests (x=17..20 & x=33..36, y=24..33, 5px top + front)
    for ax in (17, 33):
        c.box_outline(ax, 24, ax + 3, 32, w_out, w_md)
        c.rect(ax + 1, 25, ax + 2, 28, t_lt)
        c.set(ax + 1, 25, t_hi)
        c.rect(ax + 1, 29, ax + 2, 31, w_lt if ax == 17 else w_md)

    # Deep Reclined Seat & Legrest Deck (Class A: x=19..34, y=27..40)
    # 8px flat/reclined 3/4 top cushion (y=27..34) + 1px front knee highlight (y=35) + 4px front calf cushion face (y=36..39)
    c.box_outline(19, 27, 34, 40, t_out, t_br, round_corners=True)
    c.rect(20, 28, 33, 34, t_lt)
    c.rect(20, 28, 25, 31, t_hi)  # top-left warm light on seat
    c.hline(20, 33, 31, t_br)     # hip-to-thigh seam
    c.hline(20, 33, 35, t_hi)     # front knee edge highlight
    c.hline(20, 33, 36, t_br)
    c.rect(20, 37, 33, 39, t_md)
    c.rect(29, 37, 33, 39, t_dk)
    # Clear vinyl toe-guard wrap at very bottom of legrest
    c.rect(21, 38, 32, 39, R("glass", 4))
    c.hline(21, 31, 38, R("glass", 5))

    # --- Swing-Over Dentist Drill Instrument Delivery Arm & Tray (Right: x=34..45, y=17..36) ---
    # Rear articulated boom routing behind chair backrest (drawn before/around backrest, never cutting across cushion!)
    c.hline(16, 19, 21, w_lt)
    c.hline(16, 19, 22, w_out)
    c.hline(34, 37, 21, w_lt)
    c.hline(34, 37, 22, w_out)
    # Delivery Tray Head (Class A mini-box: x=35..45, y=19..28 -> 5px top deck y=20..24 + front holder bar y=25..27)
    c.box_outline(35, 19, 45, 28, w_out, w_md, round_corners=True)
    c.rect(36, 20, 44, 24, w_lt)
    c.hline(36, 43, 20, w_hi)
    # Stainless steel instrument mat & touchpad on tray top
    c.rect(37, 21, 41, 23, st_lt)
    c.rect(42, 21, 43, 23, R("blue", 4))
    c.hline(36, 44, 25, w_hi)
    c.rect(36, 26, 44, 27, w_dk)
    # 4 Dental handpieces (high-speed drill, scaler, air syringe) + hanging coiled hoses
    for hx in (37, 39, 41, 43):
        c.vline(hx, 26, 29, st_lt)
        c.set(hx, 27, t_br)
        c.vline(hx, 30, 34, R("coolwhite", 2))
        c.set(hx, 35, R("coolwhite", 1))
    c.hline(38, 38, 35, R("coolwhite", 1))
    c.hline(40, 42, 36, R("coolwhite", 1))

    # Small round chrome dentist rheostat foot-pedal beside chair base (x=36..40, y=41..44)
    c.rect(37, 43, 41, 45, sh2)
    c.box_outline(36, 41, 40, 44, st_out, st_md, round_corners=True)
    c.hline(37, 39, 42, st_lt)
    c.hline(34, 36, 43, R("kuro", 2))  # pedal cord to chair base

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c10-dental-xray-pan (2x3 = 32x48, Class C)
# Upright sleek white dental panoramic X-ray column with rotating C-head
# sensor arm and bite-block chin support
# ---------------------------------------------------------------------------
def draw_dental_xray_pan() -> Canvas:
    c = Canvas(32, 48)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    w_out = R("kawara", 2)
    w_dk = R("coolwhite", 1)
    w_md = R("coolwhite", 3)
    w_lt = R("white", 5)
    w_hi = R("white", 6)
    st_out = R("steel", 1)
    st_dk = R("steel", 2)
    st_md = R("steel", 4)
    st_lt = R("steel", 6)
    k_dk = R("kuro", 1)
    k_md = R("kuro", 3)

    # Contact shadow under baseplate
    c.rect(5, 43, 28, 46, sh2)
    c.rect(6, 45, 27, 45, sh1)

    # Floor Baseplate (Class C slim steel/white U-platform: x=4..27, y=40..45)
    c.box_outline(4, 40, 27, 45, st_out, st_md, round_corners=True)
    c.rect(5, 41, 26, 43, R("coolwhite", 4))
    c.hline(5, 25, 41, w_hi)
    # Dark non-slip standing pad with foot markers for patient
    c.rect(14, 41, 24, 43, k_md)
    c.rect(16, 42, 17, 43, R("teal", 4))
    c.rect(21, 42, 22, 43, R("teal", 4))
    c.hline(5, 26, 44, st_dk)

    # Upright Telescopic Main Column on Left (x=5..11, y=4..43)
    c.box_outline(5, 4, 11, 43, w_out, w_md)
    # 4px rounded/elliptical 3/4 top cap (y=4..7)
    c.rect(6, 5, 10, 7, w_hi)
    c.hline(6, 10, 7, w_lt)
    c.hline(6, 10, 8, w_dk)
    # Vertical column shading + telescopic inner aluminum rail
    c.rect(6, 9, 7, 42, w_hi)
    c.rect(8, 9, 9, 42, w_lt)
    c.vline(10, 9, 42, w_md)
    c.vline(9, 12, 38, st_dk)  # vertical motorized glide slot
    # Side operator touch control pad on column (x=6..9, y=24..30)
    c.rect(6, 24, 9, 30, k_dk)
    c.rect(7, 25, 8, 27, R("blue", 5))
    c.set(7, 29, R("green", 4))
    c.set(8, 29, R("yellow", 4))

    # Upper Horizontal Cantilever Overhead Boom (x=9..26, y=6..12)
    # 4px 3/4 top surface (y=6..9) + 3px front fascia (y=10..12)
    c.box_outline(9, 6, 26, 12, w_out, w_md, round_corners=True)
    c.rect(10, 7, 25, 9, w_hi)
    c.hline(10, 25, 9, w_lt)
    c.rect(10, 10, 25, 11, w_md)
    c.hline(12, 20, 10, R("teal", 3))  # clean cyan-teal accent line
    c.set(23, 10, R("green", 4))       # ready LED

    # Rotating Turntable Hub under Boom (x=15..23, y=12..15)
    c.box_outline(15, 12, 23, 15, st_out, st_md)
    c.hline(16, 22, 13, st_lt)
    c.hline(16, 22, 14, st_dk)

    # Rotating C-Head Sensor Gantry Arm (x=11..28, y=15..30)
    # Upper yoke bar (x=12..27, y=15..18)
    c.box_outline(12, 15, 27, 18, w_out, w_lt, round_corners=True)
    c.hline(13, 26, 16, w_hi)
    # Left C-arm wing: X-ray generator tube head (x=11..15, y=17..29)
    c.box_outline(11, 17, 15, 29, w_out, w_md, round_corners=True)
    c.rect(12, 18, 13, 28, w_lt)
    c.rect(14, 20, 14, 26, k_dk)  # collimator slit window
    c.set(14, 23, R("red", 4))    # laser alignment beam emitter
    # Right C-arm wing: Flat panoramic digital sensor cassette (x=24..28, y=17..30)
    c.box_outline(24, 17, 28, 30, w_out, w_lt, round_corners=True)
    c.vline(25, 18, 29, k_dk)     # inner active sensor detector face
    c.vline(26, 18, 29, w_hi)
    c.vline(27, 18, 29, w_md)
    c.rect(26, 21, 27, 23, R("yellow", 4))  # radiation caution sticker

    # Patient Chin Support, Bite-Block & Dual Handgrips (x=11..22, y=27..36)
    # Horizontal support arm extending from column at y=33..35
    c.hline(11, 20, 33, w_lt)
    c.hline(11, 20, 34, w_md)
    c.hline(11, 20, 35, w_out)
    # Dual curved patient grab handles (rear handle darker/higher, front brighter)
    c.vline(16, 29, 33, st_dk)
    c.vline(21, 30, 34, st_lt)
    c.hline(16, 21, 33, st_md)
    # Chin rest pedestal & hygienic bite-block + clear head temple guides
    c.rect(18, 29, 20, 32, w_lt)
    c.hline(17, 21, 29, R("teal", 3))  # chin rest cup
    c.vline(19, 26, 28, R("yellow", 5))  # disposable bite-block peg
    c.vline(17, 25, 28, R("glass", 5))   # left temple stabilizer
    c.vline(21, 25, 28, R("glass", 6))   # right temple stabilizer

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c10-dental-cabinet (2x2 = 32x32, Class A)
# Clean white dental clinic supply cabinet topped with an oversized tooth
# model, glove dispenser, and curing light
# ---------------------------------------------------------------------------
def draw_dental_cabinet() -> Canvas:
    c = Canvas(32, 32)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    w_out = R("kawara", 2)
    w_dk = R("coolwhite", 1)
    w_md = R("coolwhite", 3)
    w_lt = R("white", 5)
    w_hi = R("white", 6)
    st_dk = R("steel", 2)
    st_md = R("steel", 4)
    st_lt = R("steel", 6)

    # Contact shadow
    c.rect(3, 29, 30, 31, sh2)
    c.hline(4, 29, 30, sh1)

    # --- Main Dental Supply Cabinet (Class A: x=2..29, y=10..30) ---
    # Strictly vertical outer left/right edges
    c.box_outline(2, 10, 29, 29, w_out, w_lt)
    # 6px 3/4 Countertop Deck (y=10..15)
    c.rect(3, 11, 28, 15, R("coolwhite", 4))
    c.rect(3, 11, 18, 13, R("coolwhite", 5))
    c.hline(3, 28, 10, w_out)
    c.hline(3, 28, 15, w_hi)  # crisp 1px front countertop edge
    c.hline(3, 28, 16, w_dk)  # 1px eave shadow under overhang

    # Front Cabinet Elevation (y=17..28)
    c.rect(3, 17, 28, 28, w_lt)
    c.vline(28, 17, 28, w_md)  # subtle right-edge shading
    # Mint-teal dental clinic trim strip across top of drawers
    c.hline(3, 28, 17, R("teal", 3))
    # Two top instrument drawers (x=4..15 & x=16..27, y=18..21)
    c.hline(3, 28, 21, w_md)
    c.vline(15, 18, 28, w_md)
    c.vline(16, 18, 28, w_hi)
    c.hline(8, 11, 19, st_dk)
    c.hline(8, 11, 20, st_lt)
    c.hline(20, 23, 19, st_dk)
    c.hline(20, 23, 20, st_lt)
    # Two lower cabinet doors (y=22..28)
    c.rect(4, 22, 14, 27, w_lt)
    c.rect(17, 22, 27, 27, R("white", 4))
    c.vline(13, 23, 25, st_dk)
    c.vline(18, 23, 25, st_lt)
    # Recessed dark kickplate plinth (y=29)
    c.rect(3, 29, 28, 29, R("kawara", 1))

    # --- Top Prop 1: Oversized Anatomical Molar Tooth Model (Left: x=4..12, y=2..13) ---
    # Pink acrylic gum base stand (y=11..13)
    c.rect(5, 11, 11, 13, R("pink", 2))
    c.hline(5, 10, 11, R("pink", 4))
    c.hline(5, 11, 13, R("pink", 1))
    # Twin tooth roots tucked into gum base (y=9..11)
    c.rect(6, 9, 7, 11, R("cream", 5))
    c.rect(9, 9, 10, 11, R("cream", 4))
    # Oversized sculpted white molar crown (x=4..12, y=2..9)
    c.rect(5, 3, 11, 8, w_lt)
    c.hline(5, 7, 2, w_out)
    c.hline(9, 11, 2, w_out)
    c.set(8, 3, w_out)  # molar central cusp dip!
    c.vline(4, 3, 8, w_out)
    c.vline(12, 3, 8, w_out)
    c.set(5, 9, w_out)
    c.set(11, 9, w_out)
    # Molar 3D gleam & cusp shading
    c.rect(5, 3, 7, 7, w_hi)
    c.set(8, 4, w_dk)   # occlusal fissure shadow
    c.rect(9, 3, 10, 5, w_hi)
    c.vline(11, 4, 8, R("white", 3))

    # --- Top Prop 2: Mint-Blue Nitrile Glove Dispenser Box (Center: x=14..21, y=7..13) ---
    c.box_outline(14, 7, 21, 13, R("blue", 1), R("blue", 3))
    # 3px 3/4 box top (y=8..9) + front face (y=10..12)
    c.rect(15, 8, 20, 9, R("blue", 5))
    c.hline(15, 20, 10, R("blue", 4))
    # Oval dispensing slot + light-teal nitrile glove cuff poking out
    c.rect(16, 11, 19, 12, R("blue", 1))
    c.rect(17, 6, 19, 8, R("teal", 5))
    c.set(17, 6, w_hi)
    c.set(18, 9, R("teal", 4))

    # --- Top Prop 3: Blue LED Dental Curing Light Wand in Dock (Right: x=23..28, y=3..13) ---
    # Charging base cradle (x=23..27, y=11..13)
    c.rect(23, 11, 27, 13, st_dk)
    c.hline(23, 27, 11, st_lt)
    c.set(24, 12, R("green", 4))
    # Ergonomic angled wand body (x=24..26, y=5..11)
    c.rect(24, 6, 26, 10, st_md)
    c.vline(24, 6, 10, w_hi)
    c.set(25, 8, R("blue", 4))
    # Orange UV eye-protection shield ring + glowing blue fiber-optic tip
    c.rect(23, 5, 25, 6, R("orange", 4))
    c.set(23, 4, R("blue", 5))
    c.set(22, 4, R("glass", 6))
    c.set(22, 3, R("blue", 4))

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c10-derma-laser-dev (2x3 = 32x48, Class B)
# Sleek white-and-gold dermatology aesthetic laser tower with articulated
# beam arm, touch screen, and protective goggles
# ---------------------------------------------------------------------------
def draw_derma_laser_dev() -> Canvas:
    c = Canvas(32, 48)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    w_out = R("kawara", 2)
    w_dk = R("coolwhite", 1)
    w_md = R("coolwhite", 3)
    w_lt = R("white", 5)
    w_hi = R("white", 6)
    g_dk = R("yellow", 1)
    g_md = R("yellow", 3)
    g_lt = R("yellow", 4)
    g_hi = R("yellow", 5)
    st_dk = R("steel", 2)
    st_lt = R("steel", 5)

    # Contact shadow & 4 medical twin casters
    c.rect(7, 44, 26, 46, sh2)
    for cx in (8, 13, 19, 23):
        c.rect(cx, 43, cx + 1, 45, R("kuro", 2))
        c.set(cx, 43, st_lt)

    # --- Lower Aesthetic Laser Tower Body (Class B thick base: x=7..24, y=22..43) ---
    c.box_outline(7, 22, 24, 43, w_out, w_lt, round_corners=True)
    # 5px 3/4 top console deck (y=22..26)
    c.rect(8, 23, 23, 26, R("white", 4))
    c.rect(8, 23, 18, 24, w_hi)
    c.hline(8, 23, 26, w_hi)  # crisp front shoulder edge
    c.hline(8, 23, 27, g_md)  # luxury champagne-gold accent trim band!
    c.hline(8, 16, 27, g_lt)

    # Front tower body (y=28..42)
    c.rect(8, 28, 11, 42, w_hi)
    c.rect(12, 28, 20, 42, w_lt)
    c.rect(21, 28, 23, 42, w_md)
    # Champagne-gold vertical decorative bezel & cooling louver grille
    c.vline(10, 28, 41, g_lt)
    c.vline(21, 28, 41, g_md)
    # Emergency red stop button & key interlock on upper front fascia
    c.rect(12, 29, 13, 30, R("red", 3))
    c.set(12, 29, R("red", 5))
    c.set(16, 29, g_hi)  # gold brand emblem
    c.set(19, 29, st_dk)
    # Clean horizontal cooling louvers on lower front
    for ly in (34, 36, 38, 40):
        c.hline(12, 19, ly, w_dk)
        c.hline(12, 19, ly + 1, w_hi)

    # --- Upper Slim Tilted Touch Screen (Class B: 1-2px slim bezel! x=9..21, y=13..22) ---
    # Neck pedestal
    c.rect(13, 21, 17, 23, st_dk)
    c.vline(14, 21, 23, st_lt)
    # Slim gold-and-white tablet bezel (1px top bezel — NO bulky 5px CRT roof!)
    c.box_outline(9, 13, 21, 21, w_out, R("navy", 0), round_corners=True)
    c.hline(10, 20, 13, g_lt)  # 1px sleek gold-white top rim
    # Touch UI: aesthetic laser energy readout, pulse wave & gold/pink skin icon
    c.rect(10, 14, 20, 20, R("navy", 1))
    c.rect(11, 15, 14, 17, R("pink", 4))   # skin pulse zone graphic
    c.set(12, 15, R("pink", 5))
    c.hline(16, 19, 15, g_lt)              # golden joule bar
    c.hline(16, 18, 17, R("glass", 6))     # cooling status bar
    c.hline(11, 19, 19, R("teal", 4))      # ready pulse bar

    # --- Articulated 7-Joint Optical Laser Beam Arm (x=17..29, y=2..28) ---
    # Vertical mast rising from rear-right of top deck (x=21..22, y=4..23)
    c.vline(21, 4, 23, w_hi)
    c.vline(22, 4, 23, w_md)
    c.vline(23, 5, 22, w_out)
    # Gold rotary knuckle joints
    c.rect(20, 12, 23, 13, g_md)
    c.set(21, 12, g_hi)
    # Top counterweight & pivot joint (x=17..23, y=2..4)
    c.rect(17, 3, 20, 4, g_md)
    c.set(17, 3, g_hi)
    c.rect(21, 2, 23, 4, g_lt)
    # Articulated forward-right beam tube extending to handpiece (x=23..28, y=3..17)
    c.hline(23, 27, 3, w_hi)
    c.hline(23, 27, 4, w_md)
    c.rect(27, 3, 28, 5, g_lt)  # upper-right elbow joint
    c.vline(27, 6, 15, w_lt)
    c.vline(28, 6, 15, w_out)
    # Precision Fractional/Pico Laser Handpiece docked in side cradle (x=25..28, y=16..27)
    c.hline(24, 26, 21, st_lt)  # side cradle hook
    c.rect(26, 16, 28, 24, w_hi)
    c.vline(28, 16, 24, w_md)
    c.hline(26, 28, 18, g_lt)   # gold collar on handpiece
    c.vline(27, 25, 26, st_lt)  # optical spacer tip
    c.set(27, 27, R("pink", 4)) # ruby aiming diode tip

    # --- Side Hook & Protective Orange/Red Laser Safety Goggles (Left: x=3..7, y=26..30) ---
    c.hline(5, 7, 29, g_md)  # sleek gold side hook
    # Wraparound orange-ruby laser safety goggles hanging cleanly
    c.rect(3, 26, 7, 28, R("kuro", 1))
    c.rect(3, 27, 4, 28, R("orange", 4))
    c.rect(6, 27, 7, 28, R("red", 4))
    c.set(3, 27, R("yellow", 5))
    c.set(6, 27, R("orange", 5))
    c.hline(4, 6, 29, R("kuro", 2))

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c10-physio-bed-ir (3x2 = 48x32, Class A)
# Physical-therapy treatment table paired with a glowing warm-red infrared
# heat lamp stand and hot-pack towel
# ---------------------------------------------------------------------------
def draw_physio_bed_ir() -> Canvas:
    c = Canvas(48, 32)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    t_out = R("teal", 0)
    t_dk = R("teal", 1)
    t_md = R("teal", 2)
    t_br = R("teal", 3)
    t_lt = R("teal", 4)
    t_hi = R("teal", 5)
    wd_out = R("wood", 1)
    wd_dk = R("cedar", 2)
    wd_md = R("cedar", 4)
    wd_lt = R("cedar", 5)
    wd_hi = R("cedar", 6)

    # Ground contact shadows
    c.rect(4, 28, 35, 30, sh2)
    c.rect(36, 28, 46, 30, sh2)
    c.hline(5, 34, 29, sh1)
    c.hline(38, 45, 29, sh1)

    # --- Physical-Therapy Treatment Bed (Class A: x=2..35, y=10..29) ---
    # Rear legs & lower wooden towel rack shelf (depth offset behind front legs)
    c.vline(6, 20, 27, wd_dk)
    c.vline(31, 20, 27, wd_dk)
    c.rect(6, 24, 32, 26, wd_md)
    c.hline(6, 32, 24, wd_lt)
    c.hline(6, 32, 26, wd_out)
    # Rolled clean white & mint therapy towels neatly stacked on lower shelf
    for tx in (9, 13, 17):
        c.rect(tx, 22, tx + 2, 24, R("white", 5))
        c.set(tx, 22, R("white", 6))
        c.set(tx + 1, 23, R("coolwhite", 2))
    c.rect(22, 22, 27, 24, R("teal", 4))
    c.hline(22, 27, 22, R("teal", 5))

    # Front sturdy wooden frame apron & 2 front legs (x=4..6 & x=32..34, y=20..29)
    c.rect(4, 20, 33, 21, wd_md)
    c.hline(4, 33, 21, wd_out)
    for lx in (4, 32):
        c.rect(lx, 20, lx + 1, 29, wd_lt)
        c.vline(lx + 2, 20, 29, wd_out)
        c.hline(lx, lx + 2, 29, wd_out)

    # Padded Vinyl Mattress (Class A: x=2..35, y=10..20)
    # Strictly vertical left/right sides, 7px 3/4 flat top deck (y=11..17) + 1px front seam (y=17) + 3px front skirt (y=18..20)
    c.box_outline(2, 10, 35, 20, t_out, t_br)
    c.rect(3, 11, 34, 16, t_lt)
    c.rect(3, 11, 16, 13, t_hi)  # top-left ambient light
    c.vline(11, 11, 19, t_md)    # head-section articulation seam
    c.hline(3, 34, 17, t_hi)     # crisp 1px front top edge
    c.rect(3, 18, 34, 19, t_md)
    c.rect(26, 18, 34, 19, t_dk)

    # White breathing face-hole pillow on left head section (x=4..10, y=11..16)
    c.box_outline(4, 11, 10, 16, R("coolwhite", 1), R("white", 5), round_corners=True)
    c.hline(5, 9, 12, R("white", 6))
    c.rect(6, 13, 8, 14, t_dk)  # oval face breathing cutout

    # Folded Hot-Pack Towel on Lumbar Zone, Bathed in Warm-Red Infrared Light! (x=17..27, y=9..16)
    c.box_outline(17, 9, 27, 16, R("brick", 2), R("cream", 5), round_corners=True)
    # Inner orange canvas hydrocollator pack peeking out + warm red/orange IR glow on top!
    c.rect(18, 10, 26, 13, R("orange", 5))
    c.rect(20, 10, 26, 12, R("red", 5))     # direct warm rosy IR beam spot!
    c.rect(22, 10, 25, 11, R("yellow", 5))  # peak warm center highlight
    c.hline(18, 26, 14, R("cream", 6))      # folded towel front ridge
    c.hline(18, 26, 15, R("orange", 3))     # warm-lit towel front thickness

    # Warm IR light cast subtly onto surrounding teal mattress (x=26..31, y=11..16)
    c.rect(28, 11, 30, 14, R("pink", 4))
    c.set(28, 15, R("pink", 3))

    # --- Standing Glowing Warm-Red Infrared (IR) Heat Lamp (Right: x=29..46, y=2..29) ---
    # 5-caster clinical stand base (x=36..46, y=26..29)
    c.hline(36, 46, 27, R("white", 5))
    c.hline(36, 46, 28, R("coolwhite", 1))
    for wx in (36, 41, 45):
        c.set(wx, 29, R("kuro", 1))
    # Upright chrome & white pole (x=41..42, y=7..27)
    c.vline(41, 7, 27, R("steel", 6))
    c.vline(42, 7, 27, R("steel", 2))
    # Timer & intensity control box on pole (x=39..44, y=16..21)
    c.box_outline(39, 16, 44, 21, R("kawara", 2), R("white", 5))
    c.set(40, 18, R("red", 4))    # active red heat LED
    c.set(42, 18, R("steel", 3))  # timer dial
    c.hline(40, 43, 20, R("coolwhite", 2))

    # Curved gooseneck arm arching over bed (x=34..42, y=2..7)
    c.hline(35, 40, 2, R("steel", 6))
    c.hline(35, 41, 3, R("steel", 3))
    c.set(41, 4, R("steel", 6))
    c.set(41, 5, R("steel", 3))
    c.set(41, 6, R("steel", 6))
    c.set(34, 3, R("steel", 6))
    c.set(34, 4, R("steel", 2))

    # Sculpted Angled Parabolic Reflector Hood + Vivid Glowing Red Infrared Bulb (x=28..36, y=3..10)
    # White outer ceramic reflector dome (top-right)
    c.rect(30, 4, 35, 8, R("white", 5))
    c.hline(31, 34, 3, R("kawara", 2))
    c.vline(36, 5, 8, R("kawara", 2))
    c.hline(31, 34, 4, R("white", 6))
    c.set(30, 4, R("kawara", 2))
    c.set(35, 4, R("kawara", 2))
    # Glowing crimson-orange-gold IR heat lamp aperture angled toward hot-pack!
    c.box_outline(28, 5, 34, 10, R("red", 1), R("red", 3), round_corners=True)
    c.rect(29, 6, 33, 9, R("red", 4))
    c.rect(29, 7, 32, 9, R("orange", 4))
    c.rect(30, 7, 31, 8, R("yellow", 5))
    c.set(29, 6, R("red", 5))

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c10-rehab-parallel-b (4x2 = 64x32, Class C)
# Hospital rehabilitation wooden-deck gait training parallel bars with
# polished stainless adjustable handrails
# ---------------------------------------------------------------------------
def draw_rehab_parallel_b() -> Canvas:
    c = Canvas(64, 32)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    wd_out = R("wood", 1)
    wd_dk = R("cedar", 2)
    wd_md = R("cedar", 4)
    wd_lt = R("cedar", 5)
    wd_hi = R("cedar", 6)
    st_out = R("steel", 1)
    st_dk = R("steel", 2)
    st_md = R("steel", 4)
    st_lt = R("steel", 5)
    st_hi = R("white", 6)

    # Ground contact shadow beneath full platform
    c.rect(3, 28, 61, 30, sh2)
    c.hline(4, 60, 29, sh1)

    # --- Low Wooden Gait-Training Platform Deck (x=2..61, y=18..28) ---
    # Strictly horizontal/vertical rectangle: 8px 3/4 top deck (y=19..26) + 2px front edge (y=27..28)
    c.box_outline(2, 18, 61, 28, wd_out, wd_lt)
    # Left & right dark non-slip rubber threshold ramps (x=3..6 and x=57..60)
    c.rect(3, 19, 6, 26, R("kuro", 3))
    c.vline(6, 19, 26, R("kuro", 4))
    c.vline(4, 19, 26, R("kuro", 2))
    c.rect(57, 19, 60, 26, R("kuro", 2))
    c.vline(57, 19, 26, R("kuro", 4))
    c.vline(59, 19, 26, R("kuro", 1))

    # Warm oak/maple walking planks (x=7..56, y=19..26)
    c.rect(7, 19, 56, 26, wd_lt)
    c.hline(7, 56, 19, wd_hi)
    c.hline(7, 56, 21, wd_md)  # subtle plank seam 1
    c.hline(7, 56, 24, wd_md)  # subtle plank seam 2
    # Clinical gait-training center alignment stripe & left/right stride markers!
    c.hline(9, 54, 22, R("teal", 2))
    for sx in range(14, 50, 8):
        c.rect(sx, 20, sx + 2, 20, R("teal", 4))      # left foot target
        c.rect(sx + 4, 24, sx + 6, 24, R("teal", 4))  # right foot target
    # Front bevel & front wood thickness
    c.hline(3, 60, 26, wd_hi)
    c.hline(7, 56, 27, wd_dk)
    c.rect(3, 27, 6, 27, R("kuro", 1))
    c.rect(57, 27, 60, 27, R("kuro", 1))

    # --- Rear Stainless Steel Upright Posts & Handrail (Class C depth offset: UP & slightly shaded) ---
    # Rear flange bases on back edge of deck (y=18..19)
    for px in (11, 51):
        c.rect(px - 1, 17, px + 2, 19, st_dk)
        c.hline(px - 1, px + 2, 17, st_md)
        # Outer upright tube (y=10..17)
        c.vline(px, 10, 17, st_md)
        c.vline(px + 1, 10, 17, st_dk)
        # Height-adjustment locking collar & red knob (y=10..11)
        c.rect(px - 1, 10, px + 2, 11, R("kuro", 1))
        c.set(px - 1, 10, R("red", 3))
        # Inner telescopic chrome tube (y=5..9)
        c.vline(px, 5, 9, st_lt)
        c.vline(px + 1, 5, 9, st_md)
        # Cast shadow on wooden deck from rear post
        c.hline(px + 1, px + 3, 19, wd_md)

    # Rear Horizontal Polished Stainless Handrail Bar (x=6..57, y=3..5)
    c.hline(7, 56, 3, st_lt)
    c.hline(6, 57, 4, st_md)
    c.hline(7, 56, 5, st_out)
    # Curved safety bumper end-caps on rear bar
    c.rect(6, 4, 7, 5, R("kuro", 2))
    c.rect(56, 4, 57, 5, R("kuro", 2))

    # --- Front Stainless Steel Upright Posts & Handrail (Class C depth offset: DOWN 6px & bright specular!) ---
    for px in (14, 48):
        # Front mounting base flange bolted near front of deck (y=24..26)
        c.box_outline(px - 1, 24, px + 3, 26, st_out, st_lt)
        # Outer upright post (y=16..24)
        c.vline(px, 16, 24, st_out)
        c.vline(px + 1, 16, 24, st_hi)
        c.vline(px + 2, 16, 24, st_md)
        # Pin-lock height adjustment collar + red pull-pin knob (y=16..17)
        c.rect(px - 1, 16, px + 3, 17, R("kuro", 1))
        c.set(px + 3, 16, R("red", 4))
        # Inner gleaming chrome telescopic tube (y=11..15)
        c.vline(px, 11, 15, st_dk)
        c.vline(px + 1, 11, 15, st_hi)
        c.vline(px + 2, 11, 15, st_lt)

    # Front Horizontal Polished Stainless Handrail Bar (x=8..55, y=9..11)
    c.hline(9, 54, 9, st_hi)
    c.hline(8, 55, 10, st_lt)
    c.hline(9, 54, 11, st_out)
    # Specular gleam dashes along top of front chrome bar
    c.hline(16, 26, 9, R("white", 6))
    c.hline(35, 44, 9, R("white", 6))
    # Black ergonomic end-caps on front bar
    c.rect(8, 10, 9, 11, R("kuro", 1))
    c.rect(54, 10, 55, 11, R("kuro", 1))

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c10-hanui-herb-cab (3x3 = 48x48, Class A)
# Traditional-meets-modern dark-wood Korean medicine clinic apothecary chest
# with dozens of labeled brass-pull herb drawers
# ---------------------------------------------------------------------------
def draw_hanui_herb_cab() -> Canvas:
    c = Canvas(48, 48)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    dw0 = R("darkwood", 0)
    dw1 = R("darkwood", 1)
    dw2 = R("darkwood", 2)
    dw3 = R("darkwood", 3)
    dw4 = R("darkwood", 4)
    dw5 = R("darkwood", 5)
    w3 = R("wood", 3)
    w4 = R("wood", 4)
    w5 = R("wood", 5)
    w6 = R("wood", 6)
    br_dk = R("yellow", 1)
    br_md = R("yellow", 3)
    br_lt = R("yellow", 4)
    br_hi = R("yellow", 5)

    # Contact shadow
    c.rect(3, 45, 46, 47, sh2)
    c.hline(4, 45, 46, sh1)

    # --- Main Walnut/Rosewood Korean Apothecary Chest (약장) (Class A: x=2..45, y=5..45) ---
    # Strictly vertical left/right silhouette
    c.box_outline(2, 5, 45, 44, dw0, dw2)

    # 6px 3/4 Top Crown Deck (y=5..10) + 1px front lip (y=10) + 1px cornice shadow (y=11)
    c.rect(3, 6, 44, 9, w5)
    c.rect(3, 6, 26, 7, w6)   # warm top-left wood sheen
    c.hline(6, 18, 8, w4)     # subtle wood grain streak
    c.hline(28, 41, 7, w4)
    c.hline(3, 44, 10, w6)    # crisp 1px front crown edge
    c.hline(3, 44, 11, dw1)   # under-crown overhang shadow

    # Traditional brass corner brackets on upper crown corners
    c.rect(3, 10, 4, 12, br_md)
    c.set(3, 10, br_hi)
    c.rect(43, 10, 44, 12, br_dk)
    c.set(43, 10, br_lt)

    # Side vertical frame stiles
    c.vline(3, 12, 43, w4)
    c.vline(44, 12, 43, dw3)

    # --- 7 Columns x 5 Rows = 35 Labeled Herb Drawers (x=4..43, y=12..36) ---
    # Column widths: 5px drawer + 1px divider -> 7*5 + 6*1 = 41px? Let's fit x=4..43 (40px):
    # 6 columns of 5px + 1 center/7th or 8 columns of 4px!
    # Wait: 8 columns of 4px wide + 7 dividers of 1px = 39px (x=4..42), plus extra 1px stile at x=43 -> PERFECT symmetry!
    # Let's check: 8 columns x 5 rows = 40 crisp herb drawers!
    # Each drawer is 4px wide x 4px tall, separated by 1px darkwood muntins!
    c.vline(43, 12, 36, dw2)
    for row in range(5):
        dy = 12 + row * 5  # y = 12, 17, 22, 27, 32 (4px tall: dy..dy+3, divider at dy+4)
        c.hline(4, 43, dy + 4, dw1)
        for col in range(8):
            dx = 4 + col * 5  # x = 4, 9, 14, 19, 24, 29, 34, 39 (4px wide: dx..dx+3, divider at dx+4)
            if col < 7:
                c.vline(dx + 4, dy, dy + 4, dw1)

            # Slight natural wood tone variation across drawers for authentic handcrafted feel
            tone = w3 if (row + col) % 3 == 0 else (dw4 if (row + col) % 2 == 0 else dw5)
            c.rect(dx, dy, dx + 3, dy + 3, tone)
            c.hline(dx, dx + 3, dy, w4 if col < 5 else dw5)  # top bevel highlight on drawer face

            # Special storytelling detail: drawer (row=2, col=3) pulled slightly open showing golden herbs!
            if row == 2 and col == 3:
                c.rect(dx, dy, dx + 3, dy, R("straw", 4))
                c.set(dx + 1, dy, R("orange", 4))  # dried wolfberry / jujube speck
                c.rect(dx, dy + 1, dx + 3, dy + 4, w4)
                c.rect(dx + 1, dy + 1, dx + 2, dy + 1, R("cream", 6))  # hanji label
                c.set(dx + 2, dy + 3, br_hi)                           # brass pull
            else:
                # Crisp white/cream Hanji herb name tag at top-center/left (2x1 px)
                c.set(dx + 1, dy + 1, R("cream", 6))
                c.set(dx + 2, dy + 1, R("cream", 4))
                # Gleaming brass ring/knob pull below label
                c.set(dx + 1, dy + 2, br_lt if col < 6 else br_md)
                c.set(dx + 2, dy + 3, dw1)  # tiny drop-pull shadow

    # Mid horizontal waist molding bar (y=37)
    c.hline(3, 44, 37, w4)

    # --- Lower 3 Double-Door Bulk Herb Storage Cabinets (y=38..43) ---
    for idx, cx0 in enumerate((4, 18, 31)):
        cx1 = cx0 + (12 if idx < 2 else 12)
        c.box_outline(cx0, 38, cx1, 43, dw1, dw3)
        mid = (cx0 + cx1) // 2
        c.vline(mid, 39, 42, dw1)
        # Traditional round Korean brass lock-plate (경첩/앞바탕) in center
        c.rect(mid - 1, 40, mid + 1, 41, br_md)
        c.set(mid, 40, br_hi)

    # Carved wooden corner feet & open apron gap at y=44..45
    c.rect(3, 44, 7, 45, dw0)
    c.rect(4, 44, 6, 44, dw3)
    c.rect(40, 44, 44, 45, dw0)
    c.rect(41, 44, 43, 44, dw2)
    c.hline(8, 39, 44, dw0)

    # --- Subtle Clinic Props on Top Deck (preserving clean 3/4 crown visibility!) ---
    # Left (x=7..12, y=2..7): Brass Korean herbal mortar & pestle (약연/유발)
    c.rect(7, 4, 11, 7, br_md)
    c.hline(7, 11, 4, br_hi)
    c.hline(8, 10, 7, br_dk)
    c.set(11, 2, br_hi)  # angled brass pestle handle
    c.set(10, 3, br_lt)
    # Right-center (x=33..39, y=1..7): White porcelain balm/ginseng jar with red cloth lid
    c.box_outline(34, 3, 39, 7, R("coolwhite", 1), R("white", 5), round_corners=True)
    c.set(35, 4, R("white", 6))
    c.rect(35, 2, 38, 3, R("red", 3))
    c.hline(35, 37, 2, R("red", 4))

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c10-hanui-decoction (2x2 = 32x32, Class A)
# Modern stainless-and-glass Korean herbal medicine boiling extractor pair
# simmering amber herbal decoction
# ---------------------------------------------------------------------------
def draw_hanui_decoction() -> Canvas:
    c = Canvas(32, 32)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    st_out = R("steel", 1)
    st_dk = R("steel", 2)
    st_md = R("steel", 4)
    st_lt = R("steel", 5)
    st_hi = R("steel", 6)
    w_hi = R("white", 6)

    # Contact shadow
    c.rect(3, 29, 30, 31, sh2)
    c.hline(4, 29, 30, sh1)

    # --- Shared Brushed-Stainless Dual Heater Console Base (Class A: x=2..29, y=17..29) ---
    # Strictly vertical left/right walls, 5px 3/4 top deck (y=17..21) + front control face (y=22..29)
    c.box_outline(2, 17, 29, 29, st_out, st_md)
    c.rect(3, 18, 28, 21, st_lt)
    c.hline(3, 20, 18, st_hi)
    c.hline(3, 28, 21, w_hi)    # crisp 1px front bevel edge
    c.hline(3, 28, 22, st_dk)   # eave shadow

    # Front brushed stainless control body (y=23..28)
    c.rect(3, 23, 15, 28, st_lt)
    c.rect(16, 23, 28, 28, st_md)
    c.vline(15, 23, 28, st_dk)
    c.vline(16, 23, 28, st_hi)

    # Left & Right Digital Control Panels + Dispensing Spigots
    for idx, bx in enumerate((4, 17)):
        # Dark digital LED temperature readout window
        c.rect(bx, 24, bx + 5, 27, R("kuro", 1))
        # Glowing red/green LED temp numbers
        c.set(bx + 1, 25, R("red", 5))
        c.set(bx + 2, 25, R("orange", 4))
        c.set(bx + 4, 25, R("green", 4))
        c.hline(bx + 1, bx + 4, 26, R("red", 3))
        # Control buttons & chrome extraction tap spigot on right of each unit
        c.set(bx + 7, 24, R("orange", 4))
        c.set(bx + 7, 26, R("teal", 4))
        c.rect(bx + 9, 25, bx + 10, 27, st_hi)
        c.set(bx + 9, 28, R("orange", 3))  # amber drop tip
    # Rubber feet
    c.rect(4, 29, 6, 30, R("kuro", 1))
    c.rect(25, 29, 27, 30, R("kuro", 1))

    # --- Twin Cylindrical Borosilicate Glass Herbal Chambers (x=4..14 & x=17..27, y=2..19) ---
    for cx0 in (4, 17):
        cx1 = cx0 + 10  # width = 11px (4..14 and 17..27)
        mid = cx0 + 5

        # Heating ring collar seating cylinder onto stainless deck (curved cylinder base y=18..19)
        c.hline(cx0 + 1, cx1 - 1, 19, st_out)
        c.hline(cx0 + 2, cx1 - 2, 19, R("wood", 2))
        c.set(cx0 + 1, 18, st_out)
        c.set(cx1 - 1, 18, st_out)

        # Glass cylinder walls (y=7..17)
        c.vline(cx0, 7, 17, R("glass", 2))
        c.vline(cx1, 7, 17, R("glass", 1))
        # Upper steam head-space inside glass (y=8..10)
        c.rect(cx0 + 1, 8, cx1 - 1, 10, R("glass", 5))
        c.vline(cx0 + 2, 8, 10, w_hi)  # bright vertical glass reflection

        # Simmering Rich Amber-Brown Herbal Decoction (y=11..18) with elliptical meniscus!
        c.hline(cx0 + 2, cx1 - 2, 10, R("orange", 3))
        c.hline(cx0 + 1, cx1 - 1, 11, R("orange", 4))
        c.set(cx0 + 2, 11, R("cream", 6))  # simmering bubble
        c.set(cx0 + 5, 10, R("cream", 5))  # rising steam/foam bubble
        c.set(cx0 + 7, 11, R("yellow", 5))
        # Deep glowing amber herbal brew body (y=12..18)
        c.rect(cx0 + 1, 12, cx1 - 1, 17, R("orange", 2))
        c.hline(cx0 + 2, cx1 - 2, 18, R("orange", 2))
        c.rect(cx0 + 2, 12, cx0 + 5, 17, R("orange", 3))  # warm internal glow on lit left side
        c.vline(cx0 + 1, 11, 17, R("yellow", 5))          # glass refraction highlight over amber
        c.vline(cx1 - 1, 12, 17, R("wood", 2))            # deep medicinal dark-brown right shadow
        # Submerged non-woven herb pouch visible inside brew
        c.rect(cx0 + 4, 13, cx0 + 7, 16, R("orange", 1))
        c.set(cx0 + 5, 14, R("straw", 3))

        # Heavy Stainless & Dark Phenolic Pressure Clamping Lid (Class A >=4px ellipse cap: y=4..8)
        c.rect(cx0, 5, cx1, 7, st_dk)
        c.hline(cx0 + 1, cx1 - 1, 4, st_hi)
        c.rect(cx0 + 1, 5, cx1 - 1, 6, st_lt)
        c.hline(cx0 + 2, cx1 - 2, 5, w_hi)
        c.hline(cx0 + 1, cx1 - 1, 8, st_out)
        # Side locking clamp ears on pressure lid
        c.vline(cx0 - 1, 5, 7, R("kuro", 2))
        c.vline(cx1 + 1, 5, 7, R("kuro", 1))
        # Central red/brass steam pressure relief valve knob on top (y=2..4)
        c.rect(mid - 1, 3, mid + 1, 4, R("kuro", 1))
        c.set(mid, 2, R("red", 4))
        c.set(mid - 1, 2, R("yellow", 4))

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c10-acupuncture-cart (2x2 = 32x32, Class C)
# Rolling clinical trolley neatly arranged with clear cupping therapy jars,
# sterile acupuncture packs, and moxa box
# ---------------------------------------------------------------------------
def draw_acupuncture_cart() -> Canvas:
    c = Canvas(32, 32)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    st_out = R("steel", 1)
    st_dk = R("steel", 2)
    st_md = R("steel", 4)
    st_lt = R("steel", 5)
    st_hi = R("white", 6)

    # Ground contact shadows under casters (Class C airy frame + ground shadow)
    c.rect(4, 29, 9, 31, sh2)
    c.rect(23, 29, 29, 31, sh2)
    c.hline(6, 26, 30, sh2)
    c.set(5, 30, sh1)
    c.set(26, 30, sh1)

    # Rear legs & casters (offset UP by 2px and darker steel for 3/4 depth)
    for rx in (6, 25):
        c.vline(rx, 8, 27, st_dk)
        c.rect(rx, 27, rx + 1, 28, R("kuro", 2))

    # --- Lower Stainless Tray Shelf (x=5..26, y=20..25) ---
    # 4px visible 3/4 interior tray deck + 1px front rim
    c.box_outline(5, 20, 26, 25, st_out, st_md)
    c.rect(6, 21, 25, 23, R("coolwhite", 3))
    c.hline(6, 25, 24, st_lt)  # front stainless lip

    # Props on Lower Shelf:
    # 1) Warm Cedar Wooden Moxibustion Box (쑥뜸기) with brass mesh & moxa cones (x=7..14, y=17..23)
    c.box_outline(7, 17, 14, 23, R("wood", 1), R("cedar", 3))
    c.rect(8, 18, 13, 19, R("cedar", 5))   # 3/4 top lid of moxa box
    c.rect(9, 18, 12, 18, R("yellow", 3))  # brass vent grille
    c.set(10, 16, R("straw", 4))           # dried mugwort moxa cone tip
    c.set(11, 17, R("orange", 4))          # warm glowing ember dot!
    c.hline(8, 13, 20, R("cedar", 6))
    c.rect(8, 21, 13, 22, R("cedar", 2))
    # 2) Amber Povidone Antiseptic Bottle & Cotton Gauze Jar (x=17..24, y=17..23)
    c.rect(17, 18, 19, 23, R("orange", 1))
    c.vline(17, 18, 22, R("orange", 3))
    c.set(18, 17, R("white", 6))           # white cap
    c.set(18, 20, R("cream", 5))           # bottle label
    c.box_outline(21, 18, 24, 23, st_dk, st_lt)
    c.hline(22, 23, 18, st_hi)             # stainless alcohol cotton canister

    # --- Upper Stainless Tray Shelf (x=4..27, y=8..15) ---
    c.box_outline(4, 8, 27, 15, st_out, st_md)
    c.rect(5, 9, 26, 13, R("coolwhite", 4))
    c.hline(5, 20, 9, R("coolwhite", 5))
    c.hline(5, 26, 14, st_hi)  # bright front stainless rim
    c.hline(5, 26, 15, st_out)

    # Props on Upper Shelf:
    # 1) Cluster of 6 Clear Cupping Therapy Jars (부항컵) (x=6..15, y=5..13)
    # Back row of 3 cupping domes (y=5..9)
    for jx in (6, 9, 12):
        c.rect(jx, 6, jx + 2, 9, R("glass", 4))
        c.set(jx, 6, R("glass", 6))
        c.vline(jx + 2, 6, 9, R("glass", 2))
        c.set(jx + 1, 5, R("red", 4))  # red vacuum valve nipple!
    # Front row of 3 cupping domes (y=8..12)
    for jx in (7, 10, 13):
        c.rect(jx, 9, jx + 2, 12, R("glass", 5))
        c.set(jx, 9, st_hi)
        c.vline(jx + 2, 9, 12, R("glass", 3))
        c.set(jx + 1, 8, R("blue", 4) if jx == 10 else R("red", 4))

    # Handheld green/white cupping suction pump pistol (x=16..18, y=9..13)
    c.hline(16, 18, 10, R("teal", 3))
    c.set(16, 9, st_hi)
    c.vline(18, 10, 12, R("teal", 2))

    # 2) Sterile Acupuncture Needle Packs & Kidney Tray (x=19..25, y=6..13)
    # Two upright/angled white-and-cyan sterile needle pouch boxes
    c.box_outline(19, 6, 25, 11, R("coolwhite", 1), R("white", 6))
    c.hline(20, 24, 7, R("teal", 3))
    c.vline(21, 8, 10, st_md)  # silver needle blister lines
    c.vline(23, 8, 10, st_md)
    # Small stainless needle tray in front-right (x=20..25, y=11..13)
    c.rect(20, 11, 25, 13, st_lt)
    c.hline(21, 24, 12, st_dk)
    c.hline(21, 23, 12, st_hi)  # gleaming acupuncture needles

    # --- Front Tubular Chrome Frame Posts, Push Handles & Swivel Casters ---
    # Curved tubular side push handles rising above upper shelf (y=5..8)
    for sx, is_left in ((3, True), (27, False)):
        c.vline(sx, 6, 28, st_hi if is_left else st_lt)
        c.vline(sx + 1, 6, 28, st_dk if is_left else st_out)
        c.hline(sx, sx + 2 if is_left else sx + 1, 5, st_hi)
        # Front swivel caster wheel (y=28..30)
        c.rect(sx, 29, sx + 1, 30, R("kuro", 1))
        c.set(sx, 28, st_lt)

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c10-cryo-hotpack-un (2x2 = 32x32, Class A)
# Stainless hospital hydrocollator hot-pack heating tank beside a rolling
# TENS electrotherapy stimulation console
# ---------------------------------------------------------------------------
def draw_cryo_hotpack_un() -> Canvas:
    c = Canvas(32, 32)
    sh1, sh2 = R("pavement", 1), R("pavement", 2)
    st_out = R("steel", 1)
    st_dk = R("steel", 2)
    st_md = R("steel", 3)
    st_lt = R("steel", 5)
    st_hi = R("steel", 6)
    w_out = R("kawara", 2)
    w_dk = R("coolwhite", 1)
    w_md = R("coolwhite", 3)
    w_lt = R("white", 5)
    w_hi = R("white", 6)

    # Contact shadows for both side-by-side clinical units
    c.rect(3, 29, 16, 31, sh2)
    c.rect(18, 29, 30, 31, sh2)
    c.hline(4, 15, 30, sh1)
    c.hline(19, 29, 30, sh1)

    # --- Left Unit: Brushed-Stainless Hydrocollator Hot-Pack Tank (Class A: x=2..15, y=6..30) ---
    # Strictly vertical stainless tank walls, 6px 3/4 top lid/well deck (y=6..11) + front face (y=12..28)
    c.box_outline(2, 6, 15, 28, st_out, st_md)
    # 6px 3/4 Top Deck: rear hinged stainless lid + slightly open front slot showing steaming hot-pack tabs!
    c.rect(3, 7, 14, 9, st_lt)
    c.hline(3, 11, 7, st_hi)
    # Recessed hot-water bath glimpse (y=10) with orange/cream canvas hot-pack tabs!
    c.hline(3, 14, 10, R("glass", 3))
    c.set(5, 10, R("orange", 4))
    c.set(7, 10, R("cream", 5))
    c.set(10, 10, R("orange", 4))
    c.set(12, 10, R("cream", 5))
    # Black insulated front lid handle & 1px bright stainless rim (y=11)
    c.hline(3, 14, 11, w_hi)
    c.hline(6, 11, 9, R("kuro", 1))
    c.hline(3, 14, 12, st_dk)  # eave shadow

    # Brushed steel vertical tank front (y=13..27)
    c.rect(3, 13, 6, 27, st_hi)
    c.rect(7, 13, 11, 27, st_lt)
    c.rect(12, 13, 14, 27, st_md)
    c.hline(4, 13, 15, st_md)  # upper tank seam
    # Bottom control bezel: glowing red heating lamp, temp dial, and brass drain valve
    c.rect(4, 22, 8, 25, R("kuro", 1))
    c.set(5, 23, R("red", 4))     # red pilot heat switch
    c.set(7, 23, R("orange", 4))  # temp indicator
    c.rect(11, 24, 12, 26, R("yellow", 3))  # brass water drain spigot
    c.set(11, 24, R("yellow", 5))
    # Heavy tank casters
    c.rect(3, 29, 4, 30, R("kuro", 1))
    c.rect(13, 29, 14, 30, R("kuro", 1))

    # --- Right Unit: Rolling TENS / ICT Electrotherapy Console (Class A: x=18..29, y=8..30) ---
    c.box_outline(18, 8, 29, 28, w_out, w_lt)
    # 5px 3/4 Top Control Console Deck (y=8..12)
    c.rect(19, 9, 28, 12, R("coolwhite", 4))
    c.hline(19, 28, 12, w_hi)   # crisp 1px front lip
    c.hline(19, 28, 13, w_dk)   # eave shadow
    # Backlit cyan-blue TENS waveform LCD on top/upper deck + 4 rotary channel knobs
    c.rect(20, 9, 27, 10, R("blue", 2))
    c.hline(21, 25, 9, R("glass", 6))
    c.set(26, 10, R("green", 4))
    for kx in (20, 22, 25, 27):
        c.set(kx, 11, R("blue", 4))

    # Front upper module face (y=14..19) with 4 output channel jacks & dials
    c.rect(19, 14, 28, 18, w_lt)
    c.hline(19, 28, 14, R("teal", 3))  # clinical teal accent band
    for jx, col in ((20, R("red", 4)), (22, R("blue", 4)), (25, R("red", 4)), (27, R("blue", 4))):
        c.set(jx, 16, st_dk)
        c.set(jx, 17, col)

    # Lower cart cubby shelf (y=19..27) holding blue ultrasound gel bottle & sponge electrode pads
    c.hline(19, 28, 19, w_dk)
    c.rect(19, 20, 28, 26, R("coolwhite", 2))
    # Blue conductive gel squeeze bottle + yellow/white suction sponge cups inside cubby
    c.rect(20, 22, 22, 26, R("blue", 4))
    c.set(21, 21, w_hi)
    c.rect(24, 24, 27, 26, R("yellow", 4))
    c.hline(24, 27, 24, w_hi)
    c.hline(19, 28, 27, w_lt)

    # Hanging electrode wires & round white vacuum suction cups on left side hook (x=16..18, y=15..24)
    c.set(17, 15, st_lt)  # cable hook
    c.vline(17, 16, 23, R("blue", 3))
    c.vline(16, 17, 22, R("red", 3))
    c.rect(16, 23, 17, 24, w_hi)  # suction electrode cup

    # Casters on TENS cart
    c.rect(19, 29, 20, 30, R("kuro", 1))
    c.rect(27, 29, 28, 30, R("kuro", 1))

    return c


SPRITES = [
    ("mo2k-c10-dental-chair-un", "3x3 Class A", draw_dental_chair_un),
    ("mo2k-c10-dental-xray-pan", "2x3 Class C", draw_dental_xray_pan),
    ("mo2k-c10-dental-cabinet", "2x2 Class A", draw_dental_cabinet),
    ("mo2k-c10-derma-laser-dev", "2x3 Class B", draw_derma_laser_dev),
    ("mo2k-c10-physio-bed-ir", "3x2 Class A", draw_physio_bed_ir),
    ("mo2k-c10-rehab-parallel-b", "4x2 Class C", draw_rehab_parallel_b),
    ("mo2k-c10-hanui-herb-cab", "3x3 Class A", draw_hanui_herb_cab),
    ("mo2k-c10-hanui-decoction", "2x2 Class A", draw_hanui_decoction),
    ("mo2k-c10-acupuncture-cart", "2x2 Class C", draw_acupuncture_cart),
    ("mo2k-c10-cryo-hotpack-un", "2x2 Class A", draw_cryo_hotpack_un),
]


def render_preview_4x(rendered: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 280
    cell_h = 250
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b04 (Dental / Derma / Hanui / Physio 10) - 4x QA Preview (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        # Card background with subtle checker grid
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(46, 49, 62, 255), outline=(76, 80, 98, 255))
        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)

        # Checkerboard behind sprite bounds
        cx = x0 + (cell_w - up.width) // 2
        cy = y0 + 18 + (180 - up.height) // 2
        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (58, 62, 76, 255) if ((tx // 16) + (ty // 16)) % 2 == 0 else (50, 54, 68, 255)
                draw.rectangle(
                    [cx + tx, cy + ty, min(cx + tx + 15, cx + up.width - 1), min(cy + ty + 15, cy + up.height - 1)],
                    fill=chk,
                )
        sheet.alpha_composite(up, (cx, cy))
        # Subtle tile-grid overlay border
        draw.rectangle([cx - 1, cy - 1, cx + up.width, cy + up.height], outline=(108, 188, 160, 140))

        short_id = sid.replace("mo2k-c10-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text((x0 + 12, y0 + cell_h - 26), f"{meta} ({img.width}x{img.height}px)", fill=(164, 220, 192, 255), font=font)

    sheet.save(out_path, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        canvas = fn()
        out_file = PIECES_DIR / f"{sid}.png"
        canvas.save(out_file)
        rendered.append((sid, meta, canvas.img))
        print(f"Wrote {out_file.name} ({canvas.w}x{canvas.h})")

    preview_path = HERE / "preview_4x.png"
    render_preview_4x(rendered, preview_path)
    print(f"Wrote {preview_path}")


if __name__ == "__main__":
    main()
