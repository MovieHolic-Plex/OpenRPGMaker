#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000
Category: c10_hospital_clinic - Batch c10_b02 (진료실·내과·소아과·의사 책상 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
Perspective: Strict 3/4 top-down orthographic with Form-Class A/B physical depth rules.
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


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_band(self, x0: int, y0: int, x1: int, y1: int) -> None:
        c_deep = R["asphalt"][0]
        c_soft = R["pavement"][0]
        self.rect(x0, y0, x1, y1, c_soft)
        if x1 - x0 >= 2 and y1 - y0 >= 1:
            self.rect(x0 + 1, y0, x1 - 1, y1 - 1 if y1 > y0 else y0, c_deep)
        self.clear(x0, y1)
        self.clear(x1, y0)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return R[ramp][idx]


# ---------------------------------------------------------------------------
# 1. mo2k-c10-doctor-desk-exam (3x2 = 48x32, Class B)
# Clean white clinic doctor's desk with slim X-ray/EMR dual monitors,
# stethoscope, chart folder, and swivel chair
# ---------------------------------------------------------------------------
def gen_doctor_desk_exam() -> Image.Image:
    cv = Canvas(48, 32)
    # Ground shadow under desk + swivel chair
    cv.shadow_band(4, 27, 45, 30)
    cv.ellipse_fill(18.5, 29.0, 7.5, 2.0, c("asphalt", 0))

    # --- Main Clinic Desk Body (strictly vertical walls x=3..44) ---
    # Left leg panel
    cv.rect(3, 15, 7, 28, c("coolwhite", 3))
    cv.vline(3, 9, 28, c("coolwhite", 0))
    cv.vline(4, 16, 27, c("white", 5))
    cv.vline(7, 16, 28, c("coolwhite", 1))
    cv.hline(3, 7, 28, c("coolwhite", 0))

    # Recessed kneehole modesty back panel (x=8..29, y=16..26)
    cv.rect(8, 16, 29, 26, c("coolwhite", 1))
    cv.rect(8, 16, 29, 18, c("coolwhite", 0))
    cv.hline(8, 29, 26, c("steel", 1))

    # Right 3-drawer pedestal cabinet (x=30..44, y=15..28)
    cv.rect(30, 16, 44, 28, c("white", 4))
    cv.vline(30, 16, 28, c("coolwhite", 1))
    cv.vline(44, 9, 28, c("coolwhite", 0))
    cv.hline(30, 44, 28, c("coolwhite", 0))
    # Teal clinic accent strip under desk lip
    cv.hline(4, 43, 17, c("teal", 3))
    cv.hline(4, 29, 17, c("teal", 2))
    # 3 drawers on right pedestal
    for dy in (18, 21, 24):
        cv.rect(32, dy, 42, dy + 2, c("white", 5))
        cv.hline(32, 42, dy + 2, c("coolwhite", 2))
        cv.hline(36, 39, dy + 1, c("steel", 4))
        cv.set(36, dy + 1, c("steel", 6))
    cv.set(41, 19, c("steel", 2))  # lock cylinder

    # --- Desk 3/4 Top Deck (y=8..14, 7px deep horizontal top + y=15 front lip) ---
    cv.rect(3, 8, 44, 14, c("white", 5))
    cv.rect(4, 9, 25, 13, c("white", 6))
    cv.hline(3, 44, 8, c("coolwhite", 0))
    cv.vline(3, 8, 15, c("coolwhite", 0))
    cv.vline(44, 8, 15, c("coolwhite", 0))
    # Front 1px bright lip + 1px bevel + 1px overhang shadow
    cv.hline(4, 43, 14, c("white", 6))
    cv.hline(4, 43, 15, c("coolwhite", 3))
    cv.hline(4, 43, 16, c("coolwhite", 0))

    # --- Desk Surface Props ---
    # 1) Stethoscope on left desk pad (x=5..13, y=9..13)
    cv.hline(7, 10, 10, c("navy", 2))
    cv.set(6, 11, c("navy", 2))
    cv.set(11, 11, c("navy", 2))
    cv.hline(6, 9, 12, c("navy", 1))
    cv.set(5, 10, c("steel", 5))
    cv.set(6, 9, c("steel", 6))
    cv.set(8, 9, c("steel", 5))
    # Chestpiece diaphragm disc
    cv.rect(11, 12, 12, 13, c("steel", 4))
    cv.set(11, 12, c("steel", 6))
    cv.set(10, 12, c("navy", 2))
    # Small prescription pad beside stethoscope
    cv.rect(15, 11, 18, 13, c("cream", 5))
    cv.hline(15, 18, 11, c("teal", 3))

    # 2) Keyboard & Mouse in center-right (x=21..34, y=11..13)
    cv.rect(21, 11, 30, 13, c("coolwhite", 2))
    cv.rect(22, 11, 29, 12, c("white", 5))
    for kx in range(22, 30, 2):
        cv.set(kx, 12, c("kuro", 3))
    cv.rect(31, 11, 34, 13, c("teal", 3))
    cv.rect(32, 11, 33, 12, c("white", 6))

    # 3) Patient Chart Folder & Pen Cup on right (x=36..42, y=4..13)
    cv.rect(36, 10, 41, 13, c("blue", 4))
    cv.vline(36, 10, 13, c("blue", 2))
    cv.rect(37, 10, 40, 12, c("cream", 6))
    cv.hline(37, 39, 11, c("blue", 3))
    # Pen cup at back right
    cv.rect(40, 6, 42, 9, c("coolwhite", 2))
    cv.rect(40, 7, 41, 9, c("white", 5))
    cv.vline(40, 4, 6, c("red", 3))
    cv.vline(42, 4, 6, c("blue", 3))
    cv.set(41, 5, c("teal", 3))

    # --- Dual Slim Monitors (Class B: physically slim 1px top bezel, NO thick CRT forehead) ---
    cv.rect(12, 9, 14, 10, c("steel", 3))
    cv.hline(10, 16, 10, c("steel", 4))
    cv.rect(27, 9, 29, 10, c("steel", 3))
    cv.hline(25, 31, 10, c("steel", 4))

    # Left Monitor: Digital X-ray PACS screen (x=6..19, y=1..9)
    cv.rect(6, 1, 19, 9, c("kuro", 1))
    cv.hline(6, 19, 1, c("kuro", 3))  # slim 1px top bezel
    cv.rect(7, 2, 18, 8, c("glass", 0))
    cv.vline(12, 2, 7, c("glass", 5))
    cv.vline(13, 2, 7, c("coolwhite", 5))
    for ry, span in ((3, 3), (5, 4), (7, 3)):
        cv.hline(12 - span, 11, ry, c("glass", 5))
        cv.hline(14, 13 + span, ry, c("glass", 4))
        cv.set(12 - span, min(ry + 1, 7), c("glass", 3))
        cv.set(13 + span, min(ry + 1, 7), c("glass", 3))
    cv.set(17, 2, c("teal", 4))

    # Right Monitor: Clinical EMR chart screen (x=21..34, y=1..9)
    cv.rect(21, 1, 34, 9, c("kuro", 1))
    cv.hline(21, 34, 1, c("kuro", 3))  # slim 1px top bezel
    cv.rect(22, 2, 33, 8, c("white", 6))
    cv.hline(22, 33, 2, c("blue", 3))
    cv.rect(22, 3, 25, 8, c("coolwhite", 4))
    cv.hline(27, 32, 4, c("teal", 3))
    cv.hline(27, 31, 6, c("coolwhite", 2))
    cv.hline(27, 32, 7, c("blue", 4))
    cv.set(33, 9, c("green", 4))

    # --- Doctor's Ergonomic Swivel Chair in foreground (x=12..24, y=13..30) ---
    cv.rect(13, 20, 23, 24, c("blue", 2))
    cv.hline(14, 22, 20, c("blue", 4))
    # Armrests
    cv.rect(12, 18, 13, 22, c("kuro", 2))
    cv.set(12, 18, c("kuro", 4))
    cv.rect(23, 18, 24, 22, c("kuro", 1))
    cv.set(23, 18, c("kuro", 3))
    # Contoured backrest (2px top rim)
    cv.rect(14, 14, 22, 23, c("blue", 3))
    cv.hline(15, 21, 13, c("blue", 0))
    cv.hline(14, 22, 14, c("blue", 5))
    cv.hline(14, 22, 15, c("blue", 4))
    cv.vline(13, 15, 22, c("blue", 0))
    cv.vline(23, 15, 22, c("blue", 0))
    cv.hline(14, 22, 23, c("blue", 0))
    # Ergonomic spine lumbar bar
    cv.rect(16, 17, 20, 21, c("kuro", 2))
    cv.vline(18, 16, 22, c("kuro", 3))
    # Chrome gas lift + seamless 5-star caster legs
    cv.rect(17, 24, 19, 27, c("steel", 4))
    cv.vline(18, 24, 28, c("steel", 6))
    cv.hline(14, 22, 27, c("steel", 5))
    cv.hline(13, 23, 28, c("steel", 3))
    for wx in (13, 16, 20, 23):
        cv.rect(wx, 29, wx, 30, c("kuro", 1))
        cv.set(wx, 28, c("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c10-exam-table-clin (3x2 = 48x32, Class A)
# Padded sky-blue vinyl clinic examination couch with paper roll head strip,
# storage drawers, and steel step stool
# ---------------------------------------------------------------------------
def gen_exam_table_clin() -> Image.Image:
    cv = Canvas(48, 32)
    # Ground shadow under couch + step stool
    cv.shadow_band(5, 25, 45, 28)
    cv.shadow_band(26, 28, 40, 30)

    # --- Main White Storage Base Cabinet (strictly vertical x=5..43, y=15..26) ---
    cv.rect(5, 15, 43, 26, c("white", 4))
    cv.vline(5, 15, 26, c("coolwhite", 0))
    cv.vline(43, 15, 26, c("coolwhite", 0))
    cv.hline(5, 43, 26, c("coolwhite", 0))
    cv.hline(6, 42, 15, c("coolwhite", 1))
    cv.hline(6, 42, 16, c("coolwhite", 2))

    # 3 Upper Clinical Drawers
    for dx0, dx1 in ((7, 17), (19, 29), (31, 41)):
        cv.rect(dx0, 17, dx1, 20, c("white", 5))
        cv.hline(dx0, dx1, 17, c("white", 6))
        cv.hline(dx0, dx1, 20, c("coolwhite", 2))
        cv.vline(dx0, 17, 20, c("coolwhite", 3))
        cv.vline(dx1, 17, 20, c("coolwhite", 2))
        mid = (dx0 + dx1) // 2
        cv.hline(mid - 1, mid + 1, 18, c("steel", 4))
        cv.set(mid - 1, 18, c("steel", 6))

    # Lower sliding cabinet doors (y=21..25)
    cv.rect(7, 21, 24, 25, c("white", 4))
    cv.box_outline(7, 21, 24, 25, c("coolwhite", 2))
    cv.vline(10, 22, 24, c("steel", 4))
    cv.rect(25, 21, 41, 25, c("coolwhite", 4))
    cv.box_outline(25, 21, 41, 25, c("coolwhite", 2))
    for fx in (6, 41):
        cv.rect(fx, 26, fx + 1, 27, c("steel", 2))
        cv.set(fx, 26, c("steel", 4))

    # --- Padded Sky-Blue Vinyl Mattress (Class A: 8px deep top deck y=5..12 + front face y=13..14) ---
    cv.rect(4, 5, 44, 12, c("blue", 4))
    cv.hline(4, 44, 5, c("blue", 0))
    cv.vline(4, 5, 14, c("blue", 0))
    cv.vline(44, 5, 14, c("blue", 0))
    cv.hline(5, 43, 6, c("blue", 5))
    cv.hline(17, 36, 7, c("blue", 5))
    cv.hline(17, 43, 11, c("blue", 3))  # soft cushion depth contour

    # Raised inclined pillow/headrest bolster on left (x=4..15, y=4..12)
    cv.rect(5, 4, 15, 11, c("blue", 5))
    cv.hline(5, 15, 3, c("blue", 0))
    cv.vline(4, 4, 14, c("blue", 0))
    cv.vline(15, 4, 12, c("blue", 2))
    cv.vline(16, 6, 12, c("blue", 3))
    cv.rect(6, 4, 13, 6, c("glass", 6))
    cv.hline(5, 14, 11, c("blue", 4))

    # Hygienic white exam paper roll mounted on left bracket + paper runner across couch
    cv.rect(2, 5, 3, 11, c("white", 5))
    cv.vline(1, 6, 10, c("coolwhite", 1))
    cv.vline(2, 5, 11, c("white", 6))
    cv.set(2, 5, c("coolwhite", 1))
    cv.set(2, 11, c("coolwhite", 1))
    cv.set(3, 8, c("steel", 3))

    # Paper strip draping slightly higher over bolster (x=5..14, y=6..9) then flat on couch (x=16..40, y=7..10)
    cv.rect(5, 6, 14, 9, c("white", 6))
    cv.hline(5, 14, 9, c("coolwhite", 4))
    cv.rect(15, 7, 15, 10, c("coolwhite", 4))  # 1px step crease down bolster slope
    cv.rect(16, 7, 40, 10, c("white", 6))
    cv.hline(16, 40, 7, c("coolwhite", 4))
    cv.hline(16, 40, 10, c("coolwhite", 3))
    for py in (8, 9):
        cv.set(28, py, c("coolwhite", 3))
    cv.set(41, 8, c("white", 5))
    cv.set(41, 10, c("white", 5))

    # Mattress 1px front highlight + 2px vertical cushion front band (y=12..14)
    cv.hline(5, 43, 12, c("blue", 5))
    cv.hline(5, 43, 13, c("blue", 3))
    cv.hline(5, 43, 14, c("blue", 1))

    # --- Foreground Stainless-Steel Step Stool (Class A mini-platform x=26..38, y=21..29) ---
    for lx in (27, 37):
        cv.vline(lx, 25, 29, c("steel", 2))
        cv.vline(lx + 1 if lx == 27 else lx - 1, 25, 29, c("steel", 5))
        cv.set(lx, 29, c("kuro", 1))
    cv.rect(26, 21, 38, 24, c("kuro", 2))
    cv.box_outline(26, 21, 38, 25, c("steel", 1))
    cv.hline(27, 37, 21, c("steel", 6))
    cv.hline(27, 37, 25, c("steel", 5))
    for ty in (22, 24):
        cv.hline(28, 36, ty, c("kuro", 3))
    cv.hline(28, 36, 23, c("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c10-xray-lightbox (2x2 = 32x32, Class B)
# Backlit white medical X-ray illuminator wall panel displaying glowing
# monochrome chest ribcage & skull radiographs
# ---------------------------------------------------------------------------
def gen_xray_lightbox() -> Image.Image:
    cv = Canvas(32, 32)
    cv.rect(3, 28, 30, 29, c("coolwhite", 1))
    cv.hline(4, 29, 28, c("coolwhite", 0))

    # --- Outer White Medical Viewbox Frame (x=2..29, y=3..27) ---
    cv.rect(2, 3, 29, 27, c("white", 5))
    cv.box_outline(2, 3, 29, 27, c("coolwhite", 0))
    cv.hline(3, 28, 4, c("white", 6))
    # Brushed steel spring film-clip bar at top (y=5)
    cv.hline(3, 28, 5, c("steel", 4))
    for cx in (7, 13, 19, 24):
        cv.set(cx, 5, c("steel", 6))
        cv.set(cx + 1, 5, c("steel", 2))

    # Bottom control ledge (y=25..26) with glowing ON rocker switch
    cv.rect(3, 25, 28, 26, c("coolwhite", 4))
    cv.hline(3, 28, 25, c("white", 6))
    cv.rect(24, 25, 25, 26, c("green", 4))
    cv.set(22, 25, c("steel", 3))
    cv.hline(5, 11, 26, c("coolwhite", 2))

    # --- Glowing Backlit Illuminator Glass Surface (x=4..27, y=6..24) ---
    cv.rect(4, 6, 27, 24, c("glass", 6))
    cv.hline(4, 27, 6, c("coolwhite", 5))
    cv.vline(4, 6, 24, c("white", 6))
    cv.vline(16, 6, 24, c("coolwhite", 5))

    # --- Film 1 (Left x=5..15, y=7..23): Chest / Ribcage Radiograph ---
    cv.rect(5, 7, 15, 23, c("kuro", 1))
    cv.box_outline(5, 7, 15, 23, c("glass", 1))
    cv.rect(6, 9, 9, 19, c("kuro", 0))
    cv.rect(11, 9, 14, 19, c("kuro", 0))
    for sy in range(8, 22):
        cv.set(10, sy, c("coolwhite", 5) if sy % 2 == 0 else c("glass", 5))
    # Clavicles & shoulder acromion
    cv.hline(6, 9, 9, c("coolwhite", 5))
    cv.hline(11, 14, 9, c("coolwhite", 5))
    cv.set(6, 10, c("glass", 4))
    cv.set(14, 10, c("glass", 4))
    # 4 pairs of curved thoracic ribs
    for ry in (11, 13, 15, 17):
        cv.hline(7, 9, ry, c("glass", 6))
        cv.set(6, ry + 1, c("glass", 5))
        cv.hline(11, 13, ry, c("glass", 6))
        cv.set(14, ry + 1, c("glass", 5))
    # Cardiac shadow & diaphragm dome
    cv.rect(9, 16, 12, 19, c("glass", 4))
    cv.set(11, 17, c("coolwhite", 5))
    cv.hline(7, 13, 20, c("glass", 4))
    cv.hline(6, 14, 21, c("glass", 3))
    cv.hline(6, 14, 22, c("glass", 2))
    cv.set(6, 8, c("coolwhite", 5))

    # --- Film 2 (Right x=17..26, y=7..23): Cranium / Skull & Cervical Spine Radiograph ---
    cv.rect(17, 7, 26, 23, c("kuro", 1))
    cv.box_outline(17, 7, 26, 23, c("glass", 1))
    cv.rect(18, 8, 25, 22, c("kuro", 0))
    # Skull cranium vault
    cv.rect(19, 9, 24, 14, c("glass", 5))
    cv.rect(20, 9, 23, 11, c("coolwhite", 5))
    cv.set(19, 9, c("glass", 2))
    cv.set(24, 9, c("glass", 2))
    # Dark orbital eye sockets
    cv.rect(19, 12, 20, 13, c("kuro", 0))
    cv.rect(23, 12, 24, 13, c("kuro", 0))
    # Nasal bridge & dark nasal cavity
    cv.set(21, 12, c("coolwhite", 5))
    cv.set(22, 12, c("coolwhite", 5))
    cv.set(21, 14, c("kuro", 0))
    cv.set(22, 14, c("kuro", 0))
    # Maxilla / mandible jaw & bright tooth row
    cv.rect(20, 15, 23, 17, c("glass", 4))
    cv.hline(20, 23, 15, c("coolwhite", 5))
    cv.hline(20, 23, 16, c("kuro", 1))
    cv.hline(20, 23, 17, c("glass", 5))
    # Cervical vertebrae column
    for cy in range(18, 23):
        cv.set(21, cy, c("glass", 5) if cy % 2 == 0 else c("glass", 3))
        cv.set(22, cy, c("coolwhite", 5) if cy % 2 == 0 else c("glass", 4))
    cv.set(25, 8, c("teal", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c10-bp-monitor-auto (2x2 = 32x32, Class A)
# Clinical corridor sit-down automatic arm-cuff blood-pressure kiosk on a
# white desk with stool and receipt printer
# ---------------------------------------------------------------------------
def gen_bp_monitor_auto() -> Image.Image:
    cv = Canvas(32, 32)
    cv.shadow_band(3, 26, 29, 28)
    cv.ellipse_fill(14.5, 29.5, 5.5, 1.8, c("asphalt", 0))

    # --- White Sit-Down Desk (Class A: vertical outer walls x=2..29, 6px top deck y=11..16) ---
    cv.rect(2, 17, 6, 27, c("white", 4))
    cv.box_outline(2, 17, 6, 27, c("coolwhite", 0))
    cv.rect(25, 17, 29, 27, c("white", 4))
    cv.box_outline(25, 17, 29, 27, c("coolwhite", 0))
    cv.rect(7, 17, 24, 25, c("coolwhite", 1))
    cv.rect(7, 17, 24, 19, c("coolwhite", 0))
    cv.hline(3, 5, 19, c("blue", 4))
    cv.hline(26, 28, 19, c("blue", 4))

    # 6px horizontal 3/4 desk top deck (y=11..16) + 1px front lip (y=17)
    cv.rect(2, 11, 29, 16, c("white", 5))
    cv.rect(3, 12, 18, 15, c("white", 6))
    cv.hline(2, 29, 11, c("coolwhite", 0))
    cv.vline(2, 11, 17, c("coolwhite", 0))
    cv.vline(29, 11, 17, c("coolwhite", 0))
    cv.hline(3, 28, 16, c("white", 6))
    cv.hline(3, 28, 17, c("coolwhite", 3))

    # --- Left: Compact Thermal Receipt Printer with Printed BP Slip (x=4..10, y=5..14) ---
    cv.rect(4, 9, 10, 14, c("coolwhite", 4))
    cv.box_outline(4, 9, 10, 14, c("coolwhite", 0))
    cv.rect(5, 9, 9, 11, c("white", 5))
    cv.hline(5, 9, 12, c("kuro", 2))
    cv.set(9, 13, c("green", 4))
    # Printed BP result slip rising from slot
    cv.rect(6, 6, 8, 11, c("white", 6))
    cv.vline(5, 6, 10, c("coolwhite", 2))
    cv.vline(9, 7, 10, c("coolwhite", 2))
    cv.hline(6, 8, 5, c("coolwhite", 3))
    cv.hline(6, 7, 7, c("blue", 4))
    cv.hline(6, 8, 9, c("coolwhite", 3))

    # --- Right/Center: Automatic Arm-Tunnel Blood Pressure Unit (x=12..27, y=3..15) ---
    cv.rect(12, 3, 27, 14, c("white", 5))
    cv.box_outline(12, 3, 27, 14, c("coolwhite", 0))
    cv.rect(13, 4, 26, 6, c("white", 6))
    cv.hline(13, 26, 7, c("coolwhite", 3))

    # Sculpted Circular Silver/White Ring Bezel framing Dark Navy Arm-Cuff Tunnel!
    cv.ellipse_fill(16.5, 10.8, 3.8, 3.4, c("coolwhite", 3))
    cv.ellipse_fill(16.3, 10.6, 3.5, 3.1, c("white", 6))
    cv.ellipse_fill(16.5, 10.9, 2.8, 2.5, c("blue", 2))
    cv.ellipse_fill(16.5, 11.1, 2.0, 1.8, c("ink", 0))
    # Padded sky-blue forearm rest cushion extending onto desk
    cv.rect(14, 14, 19, 15, c("blue", 4))
    cv.hline(15, 18, 14, c("blue", 5))

    # Digital LCD Readout & Big Start Button on right half (x=21..26, y=5..13)
    cv.rect(21, 5, 26, 11, c("kuro", 1))
    cv.rect(22, 6, 25, 10, c("glass", 1))
    cv.hline(22, 25, 6, c("green", 5))   # SYS 120
    cv.hline(22, 24, 8, c("yellow", 4))  # DIA 80
    cv.hline(23, 25, 10, c("pink", 4))   # PULSE
    cv.rect(22, 12, 25, 13, c("orange", 4))
    cv.set(22, 12, c("orange", 5))

    # --- Foreground Round Patient Stool (5px ellipse cap y=18..22) ---
    cv.rect(14, 23, 15, 28, c("steel", 4))
    cv.vline(14, 23, 28, c("steel", 6))
    cv.hline(11, 18, 27, c("steel", 4))
    for sx in (10, 13, 16, 19):
        cv.vline(sx, 28, 29, c("steel", 3))
        cv.set(sx, 29, c("kuro", 1))
    cv.ellipse_fill(14.5, 20.5, 4.8, 2.6, c("blue", 0))
    cv.ellipse_fill(14.5, 20.8, 4.0, 1.9, c("blue", 2))
    cv.ellipse_fill(14.5, 20.0, 4.0, 2.0, c("blue", 4))
    cv.ellipse_fill(13.8, 19.5, 2.4, 1.1, c("blue", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c10-ultrasound-mach (2x3 = 32x48, Class B)
# Wheeled sleek white diagnostic ultrasound console with slim monitor
# displaying dark scan image, keyboard, and probe holders
# ---------------------------------------------------------------------------
def gen_ultrasound_mach() -> Image.Image:
    cv = Canvas(32, 48)
    cv.shadow_band(5, 43, 27, 46)

    # --- Wheeled Base & Lockable Hospital Casters (y=41..46) ---
    cv.rect(6, 41, 25, 43, c("coolwhite", 3))
    cv.box_outline(6, 41, 25, 43, c("coolwhite", 0))
    cv.hline(7, 24, 41, c("white", 5))
    for wx in (7, 12, 19, 24):
        cv.rect(wx, 44, wx + 1, 45, c("kuro", 2))
        cv.set(wx, 44, c("steel", 5))
        cv.set(wx + 1, 45, c("kuro", 0))

    # --- Lower Main Processing Tower (strictly vertical walls x=7..24, y=25..41) ---
    cv.rect(7, 25, 24, 41, c("white", 4))
    cv.vline(7, 25, 41, c("coolwhite", 0))
    cv.vline(24, 25, 41, c("coolwhite", 0))
    cv.vline(8, 26, 40, c("white", 5))
    cv.hline(8, 23, 25, c("coolwhite", 1))
    cv.hline(8, 23, 26, c("coolwhite", 2))
    cv.hline(8, 23, 28, c("teal", 3))
    # Thermal video printer bay (x=9..16, y=30..34)
    cv.rect(9, 30, 16, 34, c("coolwhite", 2))
    cv.rect(10, 31, 15, 33, c("kuro", 2))
    cv.hline(11, 14, 32, c("white", 6))
    # 3 active transducer plug sockets on right (x=18..22, y=30..38)
    for py in (30, 34, 38):
        cv.rect(18, py, 22, py + 2, c("coolwhite", 2))
        cv.rect(19, py + 1, 21, py + 1, c("steel", 3))
    for vy in (36, 38):
        cv.hline(9, 16, vy, c("coolwhite", 1))

    # --- Side Gel Bottle & Dual Transducer Probe Holders ---
    # Left cup with blue ultrasound coupling gel bottle
    cv.rect(3, 19, 5, 22, c("coolwhite", 2))
    cv.rect(3, 16, 5, 19, c("blue", 4))
    cv.set(4, 15, c("white", 6))
    cv.vline(3, 16, 22, c("blue", 1))
    # Right side dual probe cups + 2 curved transducers & smoothly draped cord
    cv.rect(25, 19, 29, 22, c("coolwhite", 3))
    cv.box_outline(25, 19, 29, 22, c("coolwhite", 0))
    cv.rect(26, 15, 27, 19, c("white", 6))
    cv.hline(26, 27, 15, c("kuro", 3))
    cv.rect(28, 16, 29, 19, c("coolwhite", 4))
    cv.set(28, 16, c("teal", 3))
    # Continuous draped probe cable looping into transducer socket #2 (y=35)
    cv.vline(28, 23, 33, c("kuro", 2))
    cv.vline(26, 23, 35, c("kuro", 1))
    cv.hline(26, 28, 34, c("kuro", 2))
    cv.hline(22, 26, 35, c("kuro", 2))

    # --- Control Console Keyboard Deck (Class B 7px deep 3/4 horizontal deck: x=4..26, y=17..23 + y=24 lip) ---
    cv.rect(4, 17, 26, 23, c("white", 5))
    cv.hline(4, 26, 17, c("coolwhite", 0))
    cv.vline(4, 17, 24, c("coolwhite", 0))
    cv.vline(26, 17, 24, c("coolwhite", 0))
    cv.rect(5, 18, 25, 22, c("white", 6))
    cv.hline(5, 25, 23, c("coolwhite", 4))
    cv.hline(4, 26, 24, c("coolwhite", 1))
    # Mini touch screen & TGC sliders
    cv.rect(8, 18, 17, 19, c("blue", 2))
    cv.hline(9, 15, 18, c("glass", 5))
    for sx in range(19, 25):
        cv.vline(sx, 18, 20, c("coolwhite", 3))
        cv.set(sx, 18 + (sx % 2), c("kuro", 2))
    # Backlit keyboard & glowing cyan trackball
    cv.rect(6, 20, 15, 22, c("kuro", 2))
    for kx in range(7, 15, 2):
        cv.set(kx, 21, c("coolwhite", 4))
    cv.rect(18, 21, 19, 22, c("glass", 5))
    cv.set(22, 21, c("teal", 4))
    cv.set(24, 21, c("yellow", 4))

    # --- Articulated Monitor Arm Neck (x=14..17, y=15..17) ---
    cv.rect(14, 15, 17, 17, c("steel", 3))
    cv.vline(15, 15, 17, c("steel", 5))

    # --- Upper Slim Diagnostic LCD Monitor (Class B: slim 1-2px bezel x=6..25, y=3..15) ---
    cv.rect(6, 3, 25, 15, c("white", 5))
    cv.box_outline(6, 3, 25, 15, c("coolwhite", 0))
    cv.rect(7, 4, 24, 14, c("kuro", 2))
    cv.hline(7, 24, 4, c("white", 6))  # slim 1px white top rim
    cv.rect(8, 5, 23, 13, c("kuro", 0))
    # Fan-shaped sector ultrasound acoustic cone
    for dy in range(0, 7):
        y = 6 + dy
        half = 1 + dy
        for x in range(15 - half, 17 + half):
            if 9 <= x <= 21:
                tone = 2 if (x + y) % 3 == 0 else 1
                cv.set(x, y, c("glass", tone))
    cv.hline(14, 18, 9, c("glass", 5))
    cv.hline(13, 19, 10, c("coolwhite", 5))
    cv.hline(12, 18, 11, c("glass", 4))
    cv.set(15, 8, c("glass", 4))
    cv.set(12, 9, c("yellow", 4))
    cv.set(19, 10, c("yellow", 4))
    cv.vline(22, 6, 11, c("glass", 4))
    cv.set(22, 6, c("white", 6))
    cv.set(23, 14, c("green", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c10-ent-unit-clinic (3x2 = 48x32, Class A)
# Clean stainless-and-white ENT doctor workstation stocked with spray bottles,
# suction tubes, cotton jars, and examination stool
# ---------------------------------------------------------------------------
def gen_ent_unit_clinic() -> Image.Image:
    cv = Canvas(48, 32)
    cv.shadow_band(3, 26, 36, 29)
    cv.ellipse_fill(41.0, 29.0, 5.2, 2.0, c("asphalt", 0))

    # --- Main ENT Workstation Body (Class A: strictly vertical walls x=2..34, y=7..27) ---
    cv.rect(2, 14, 34, 27, c("white", 4))
    cv.vline(2, 7, 27, c("coolwhite", 0))
    cv.vline(34, 7, 27, c("coolwhite", 0))
    cv.hline(2, 34, 27, c("coolwhite", 0))
    cv.rect(3, 26, 33, 26, c("steel", 2))
    cv.hline(3, 33, 15, c("coolwhite", 1))
    cv.hline(3, 33, 16, c("teal", 3))

    # Left bay: Recessed glass suction vacuum collection jar (x=4..10, y=17..25)
    cv.rect(4, 17, 10, 25, c("coolwhite", 2))
    cv.rect(5, 18, 9, 24, c("glass", 5))
    cv.rect(5, 21, 9, 24, c("teal", 3))
    cv.hline(5, 9, 18, c("steel", 3))
    cv.vline(6, 19, 23, c("glass", 6))

    # Center bay: 3 Brushed Stainless Instrument Drawers (x=12..24, y=17..25)
    for dy in (17, 20, 23):
        cv.rect(12, dy, 24, dy + 2, c("white", 5))
        cv.hline(12, 24, dy + 2, c("coolwhite", 2))
        cv.hline(16, 20, dy + 1, c("steel", 4))
        cv.set(16, dy + 1, c("steel", 6))

    # Right bay: Pressure dial gauges & coiled suction tubing (x=26..32, y=17..25)
    cv.rect(26, 17, 32, 25, c("coolwhite", 3))
    cv.rect(27, 18, 28, 19, c("white", 6))
    cv.set(28, 18, c("red", 3))
    cv.rect(30, 18, 31, 19, c("white", 6))
    cv.set(30, 18, c("blue", 3))
    cv.vline(32, 14, 23, c("blue", 3))
    cv.vline(30, 15, 23, c("glass", 4))
    cv.hline(30, 32, 23, c("blue", 2))
    cv.set(27, 22, c("green", 4))
    cv.set(29, 22, c("orange", 4))

    # --- Brushed Stainless-Steel 3/4 Top Deck (Class A: 7px deep y=7..13 + 1px front lip y=14) ---
    cv.rect(2, 7, 34, 13, c("steel", 5))
    cv.rect(3, 8, 22, 12, c("steel", 6))
    cv.hline(2, 34, 7, c("steel", 1))
    cv.hline(3, 33, 13, c("white", 6))
    cv.hline(3, 33, 14, c("steel", 3))
    # Raised stainless back guard rail (x=3..33, y=5..7)
    cv.rect(3, 5, 33, 7, c("steel", 4))
    cv.hline(3, 33, 5, c("steel", 1))
    cv.hline(4, 32, 6, c("steel", 6))

    # --- Iconic ENT Top Deck Instruments ---
    # 1) Three ENT Atomizer Spray Bottles (amber, cobalt blue, clear)
    bottles = [
        (5, "orange", 2, "orange", 4),
        (9, "blue", 2, "blue", 4),
        (13, "glass", 3, "glass", 6),
    ]
    for bx, r_dark, i_dark, r_lit, i_lit in bottles:
        cv.rect(bx, 6, bx + 2, 11, c(r_dark, i_dark))
        cv.vline(bx, 6, 11, c(r_lit, i_lit))
        cv.hline(bx, bx + 2, 8, c("white", 6))
        cv.set(bx + 1, 4, c("steel", 5))
        cv.hline(bx + 1, bx + 2, 3, c("steel", 6))

    # 2) Two Cylindrical Stainless Cotton/Gauze Canister Drums
    for jx in (17, 21):
        cv.rect(jx, 6, jx + 3, 12, c("steel", 4))
        cv.vline(jx, 6, 12, c("steel", 6))
        cv.vline(jx + 3, 6, 12, c("steel", 2))
        cv.hline(jx, jx + 3, 5, c("steel", 6))
        cv.set(jx + 1, 4, c("steel", 3))
        cv.hline(jx, jx + 3, 12, c("steel", 2))

    # 3) Heated Mirror / Endoscope Tray & Articulated ENT Gooseneck Exam Lamp on back-right
    cv.rect(26, 8, 32, 12, c("steel", 3))
    cv.rect(27, 9, 31, 11, c("glass", 5))
    cv.vline(28, 3, 9, c("steel", 5))
    cv.set(28, 2, c("kuro", 2))
    # Gooseneck exam lamp pole curving forward at right
    cv.vline(32, 2, 8, c("steel", 5))
    cv.hline(30, 32, 2, c("steel", 6))
    cv.rect(29, 2, 30, 3, c("yellow", 5))

    # --- Right: Doctor's Round Pneumatic Exam Stool (x=36..45, y=16..29) ---
    cv.rect(40, 22, 41, 28, c("steel", 4))
    cv.vline(40, 22, 28, c("steel", 6))
    cv.hline(38, 43, 25, c("steel", 5))  # chrome footring
    cv.hline(36, 45, 27, c("steel", 4))
    for wx in (36, 39, 42, 45):
        cv.vline(wx, 28, 29, c("kuro", 2))
        cv.set(wx, 27, c("steel", 5))
    cv.ellipse_fill(40.5, 19.0, 4.8, 2.7, c("teal", 0))
    cv.ellipse_fill(40.5, 19.3, 4.0, 2.0, c("teal", 2))
    cv.ellipse_fill(40.5, 18.5, 4.0, 2.0, c("teal", 4))
    cv.ellipse_fill(39.7, 17.9, 2.3, 1.0, c("teal", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c10-eye-exam-slit (2x2 = 32x32, Class B)
# Ophthalmology motorized table holding an optical slit-lamp chin-rest
# microscope and glowing lens analyzer
# ---------------------------------------------------------------------------
def gen_eye_exam_slit() -> Image.Image:
    cv = Canvas(32, 32)
    cv.shadow_band(5, 28, 27, 30)

    # --- Motorized Elevation Pedestal & H-Base (y=20..30) ---
    cv.rect(6, 27, 25, 29, c("steel", 3))
    cv.hline(6, 25, 27, c("steel", 5))
    cv.rect(5, 26, 8, 29, c("white", 4))
    cv.box_outline(5, 26, 8, 29, c("coolwhite", 0))
    cv.rect(23, 26, 26, 29, c("white", 4))
    cv.box_outline(23, 26, 26, 29, c("coolwhite", 0))
    for wx in (6, 25):
        cv.set(wx, 30, c("kuro", 1))
    cv.rect(14, 28, 17, 29, c("kuro", 2))
    cv.set(15, 28, c("blue", 4))
    # Telescoping central motorized column
    cv.rect(12, 20, 19, 27, c("coolwhite", 3))
    cv.vline(12, 20, 27, c("coolwhite", 0))
    cv.vline(19, 20, 27, c("coolwhite", 0))
    cv.rect(13, 21, 16, 26, c("white", 5))
    cv.hline(13, 18, 20, c("coolwhite", 1))

    # --- Motorized Instrument Table 3/4 Top Deck (Class B: 6px deep y=13..18 + y=19 bumper lip) ---
    cv.rect(2, 13, 29, 18, c("white", 5))
    cv.rect(3, 14, 20, 17, c("white", 6))
    cv.hline(2, 29, 13, c("coolwhite", 0))
    cv.vline(2, 13, 19, c("coolwhite", 0))
    cv.vline(29, 13, 19, c("coolwhite", 0))
    cv.hline(3, 28, 18, c("white", 6))
    cv.hline(2, 29, 19, c("kuro", 2))

    # --- Left Instrument: Optical Slit-Lamp Biomicroscope & Chin-Rest (x=4..16, y=2..17) ---
    # Dark precision optical rail track & sliding joystick stage on tabletop (high contrast!)
    cv.hline(5, 15, 17, c("kuro", 2))
    cv.rect(8, 15, 15, 16, c("steel", 3))
    cv.hline(9, 14, 15, c("steel", 5))
    # Patient Chin-Rest Frame (twin chrome vertical posts at x=5 and x=9, y=4..16)
    cv.vline(5, 4, 16, c("steel", 4))
    cv.vline(9, 4, 15, c("steel", 3))
    cv.hline(5, 9, 4, c("steel", 5))
    cv.hline(6, 8, 6, c("blue", 4))    # blue forehead rest band
    cv.hline(6, 8, 11, c("kuro", 2))   # dark chin cup cradle
    cv.hline(6, 8, 10, c("white", 6))  # white hygienic chin paper
    # Aiming joystick
    cv.vline(15, 13, 16, c("kuro", 1))
    cv.set(15, 12, c("kuro", 4))
    # Tall Slit-Illumination Tower & Mirror (x=11..13, y=2..14)
    cv.rect(11, 3, 13, 14, c("coolwhite", 4))
    cv.vline(11, 3, 14, c("white", 6))
    cv.vline(13, 3, 14, c("coolwhite", 1))
    cv.hline(11, 13, 2, c("kuro", 2))
    cv.set(10, 8, c("glass", 6))       # glowing cyan slit-beam lens
    cv.set(9, 8, c("glass", 5))
    # Binocular microscope head & eyepieces (x=12..16, y=8..11)
    cv.rect(12, 9, 14, 11, c("white", 6))
    cv.hline(12, 14, 11, c("coolwhite", 2))
    cv.hline(15, 16, 9, c("kuro", 1))
    cv.hline(15, 16, 10, c("kuro", 3))

    # --- Right Instrument: Auto-Refractor / Glowing Lens Analyzer (x=18..27, y=5..17) ---
    cv.rect(18, 5, 27, 16, c("white", 5))
    cv.box_outline(18, 5, 27, 16, c("coolwhite", 0))
    cv.hline(19, 26, 6, c("white", 6))
    cv.vline(19, 6, 15, c("white", 6))
    cv.rect(20, 7, 25, 12, c("kuro", 1))
    cv.rect(21, 8, 24, 11, c("blue", 2))
    cv.set(22, 9, c("glass", 6))
    cv.set(23, 9, c("glass", 5))
    cv.set(22, 10, c("glass", 5))
    cv.set(23, 10, c("teal", 4))
    cv.hline(20, 22, 14, c("steel", 4))
    cv.set(24, 14, c("green", 4))
    cv.set(25, 14, c("blue", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c10-pediatric-scale (2x3 = 32x48, Class A)
# Cheerful pastel pediatric clinic counter with curved digital baby scale
# beside a playful yellow giraffe height chart
# ---------------------------------------------------------------------------
def gen_pediatric_scale() -> Image.Image:
    cv = Canvas(32, 48)
    cv.shadow_band(3, 44, 30, 46)

    # --- Left: Cheerful Pastel Pediatric Counter (Class A: vertical walls x=2..19, y=22..45) ---
    cv.rect(2, 28, 19, 45, c("white", 5))
    cv.vline(2, 22, 45, c("coolwhite", 0))
    cv.vline(19, 22, 45, c("coolwhite", 0))
    cv.hline(2, 19, 45, c("coolwhite", 0))
    cv.hline(3, 18, 29, c("coolwhite", 2))

    # 6px 3/4 warm cream counter top deck (y=22..27) + 1px front lip (y=28)
    cv.rect(2, 22, 19, 27, c("cream", 5))
    cv.rect(3, 23, 16, 26, c("cream", 6))
    cv.hline(2, 19, 22, c("cream", 1))
    cv.hline(3, 18, 27, c("white", 6))
    cv.hline(3, 18, 28, c("cream", 3))

    # Pastel Mint & Pink/Sky Drawer & Cubby Fronts (y=31..43)
    cv.rect(4, 31, 17, 35, c("teal", 5))
    cv.hline(4, 17, 31, c("white", 6))
    cv.hline(4, 17, 35, c("teal", 3))
    cv.rect(10, 32, 11, 33, c("yellow", 4))
    cv.rect(4, 37, 10, 43, c("pink", 5))
    cv.hline(4, 10, 43, c("pink", 3))
    cv.set(9, 40, c("white", 6))
    cv.rect(11, 37, 17, 43, c("blue", 5))
    cv.hline(11, 17, 43, c("blue", 3))
    cv.set(12, 40, c("white", 6))

    # --- Atop Counter: Sculpted Curved Digital Infant / Baby Scale (x=3..18, y=14..24) ---
    # Scale digital readout base
    cv.rect(6, 21, 15, 24, c("white", 5))
    cv.box_outline(6, 21, 15, 24, c("coolwhite", 1))
    cv.rect(8, 22, 13, 23, c("kuro", 1))
    cv.hline(9, 11, 22, c("teal", 5))
    cv.set(12, 23, c("yellow", 4))

    # Rounded concave infant cradle tray (x=3..18, y=14..20)
    cv.rect(4, 15, 17, 19, c("white", 6))
    cv.hline(5, 16, 14, c("coolwhite", 1))
    cv.hline(4, 5, 14, c("coolwhite", 1))
    cv.hline(16, 17, 14, c("coolwhite", 1))
    cv.vline(3, 15, 19, c("coolwhite", 1))
    cv.vline(18, 15, 19, c("coolwhite", 1))
    cv.hline(4, 17, 20, c("coolwhite", 2))
    # Raised curved cradle wings & soft sky-blue concave padded mat
    cv.vline(4, 15, 18, c("white", 6))
    cv.vline(17, 15, 18, c("coolwhite", 4))
    cv.rect(5, 15, 16, 18, c("blue", 5))
    cv.hline(6, 15, 15, c("blue", 4))
    cv.hline(6, 15, 17, c("glass", 6))
    cv.hline(5, 16, 19, c("white", 6))

    # --- Right: Playful Yellow Giraffe Height Chart / Stadiometer (x=20..30, y=2..45) ---
    cv.rect(20, 41, 30, 44, c("teal", 4))
    cv.box_outline(20, 41, 30, 45, c("teal", 1))
    cv.hline(21, 29, 41, c("teal", 5))
    cv.hline(21, 29, 45, c("teal", 2))
    cv.rect(23, 42, 24, 43, c("yellow", 5))
    cv.rect(26, 42, 27, 43, c("yellow", 5))

    # Tall Giraffe Neck & Spotted Body Column
    cv.rect(22, 10, 28, 41, c("yellow", 4))
    cv.vline(21, 11, 41, c("yellow", 1))
    cv.vline(29, 11, 41, c("yellow", 1))
    cv.vline(22, 11, 40, c("yellow", 5))
    for sy in (12, 17, 22, 27, 32, 37):
        cv.rect(26, sy, 27, sy + 1, c("orange", 2))
        cv.set(28, sy + 2 if sy < 39 else sy, c("orange", 3))

    # Centimeter Ruler Strip
    cv.rect(23, 12, 25, 40, c("white", 6))
    for ry in range(13, 40, 2):
        tick_c = c("red", 3) if (ry - 13) % 6 == 0 else c("coolwhite", 1)
        cv.set(23, ry, tick_c)
        if (ry - 13) % 6 == 0:
            cv.set(24, ry, tick_c)

    # Sliding horizontal head-stopper paddle
    cv.rect(20, 14, 26, 15, c("orange", 4))
    cv.hline(20, 26, 14, c("orange", 5))
    cv.set(20, 15, c("orange", 2))

    # Cute Smiling Giraffe Head at Top
    cv.vline(23, 2, 3, c("cedar", 2))
    cv.set(23, 2, c("orange", 2))
    cv.vline(27, 2, 3, c("cedar", 2))
    cv.set(27, 2, c("orange", 2))
    cv.set(21, 5, c("yellow", 4))
    cv.set(20, 5, c("yellow", 2))
    cv.set(29, 5, c("yellow", 4))
    cv.set(30, 5, c("yellow", 2))
    cv.rect(22, 4, 28, 10, c("yellow", 4))
    cv.hline(23, 27, 3, c("yellow", 1))
    cv.vline(21, 6, 9, c("yellow", 1))
    cv.vline(29, 6, 9, c("yellow", 1))
    cv.rect(23, 4, 26, 6, c("yellow", 5))
    cv.set(23, 6, c("ink", 0))
    cv.set(27, 6, c("ink", 0))
    cv.set(22, 7, c("pink", 4))
    cv.set(28, 7, c("pink", 4))
    cv.rect(23, 7, 27, 9, c("cream", 6))
    cv.set(24, 8, c("cedar", 3))
    cv.set(26, 8, c("cedar", 3))
    cv.hline(24, 26, 9, c("orange", 2))

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c10-med-supply-cab (2x3 = 32x48, Class A)
# Tall white clinical glass-front cabinet neatly lined with gauze rolls,
# syringes, disinfectant bottles, and kidney trays
# ---------------------------------------------------------------------------
def gen_med_supply_cab() -> Image.Image:
    cv = Canvas(32, 48)
    cv.shadow_band(4, 44, 29, 47)

    # --- Tall Cabinet Body (Class A: strictly vertical outer walls x=3..28, y=2..45) ---
    # 6px 3/4 horizontal roof deck (y=2..7) with subtle recessed steel-white sheet seam
    cv.rect(3, 2, 28, 7, c("coolwhite", 4))
    cv.rect(4, 3, 27, 6, c("white", 5))
    cv.rect(5, 3, 21, 5, c("white", 6))
    cv.hline(3, 28, 2, c("coolwhite", 0))
    cv.vline(3, 2, 45, c("coolwhite", 0))
    cv.vline(28, 2, 45, c("coolwhite", 0))
    # 1px bright cornice (y=8) + 1px eave shadow (y=9) with tiny teal clinic label plate
    cv.hline(4, 27, 8, c("white", 6))
    cv.hline(14, 17, 8, c("teal", 3))
    cv.hline(4, 27, 9, c("coolwhite", 1))

    # Main white frame & lower drawer/door cabinet (y=10..45)
    cv.rect(4, 10, 27, 44, c("white", 5))
    cv.hline(3, 28, 44, c("coolwhite", 0))
    cv.rect(4, 45, 6, 46, c("steel", 3))
    cv.set(4, 45, c("steel", 5))
    cv.rect(25, 45, 27, 46, c("steel", 3))
    cv.set(25, 45, c("steel", 5))

    # --- Upper Twin Glass-Door Display Compartment (x=5..26, y=10..32) ---
    cv.rect(5, 10, 14, 32, c("glass", 1))
    cv.rect(17, 10, 26, 32, c("glass", 1))
    cv.rect(6, 11, 14, 31, c("glass", 2))
    cv.rect(17, 11, 25, 31, c("glass", 2))

    for sy in (17, 24, 32):
        cv.hline(5, 14, sy, c("coolwhite", 4))
        cv.hline(17, 26, sy, c("coolwhite", 4))

    # Shelf 1 (y=11..16): Sterile Gauze Rolls & Syringe Boxes
    for gx in (6, 9, 12):
        cv.rect(gx, 12, gx + 1, 16, c("white", 6))
        cv.set(gx + 1, 13, c("coolwhite", 4))
        cv.hline(gx, gx + 1, 14, c("blue", 4))
    cv.rect(18, 12, 21, 16, c("teal", 4))
    cv.hline(18, 21, 12, c("teal", 5))
    cv.hline(19, 20, 14, c("white", 6))
    cv.rect(22, 11, 25, 16, c("blue", 4))
    cv.hline(22, 25, 11, c("blue", 5))
    cv.hline(23, 24, 13, c("white", 6))

    # Shelf 2 (y=18..23): Amber Betadine & Pink/Clear Alcohol Disinfectant Bottles
    for bx in (6, 10):
        cv.rect(bx, 19, bx + 2, 23, c("orange", 2))
        cv.vline(bx, 19, 23, c("orange", 3))
        cv.hline(bx, bx + 2, 21, c("white", 6))
        cv.set(bx + 1, 21, c("red", 3))
        cv.set(bx + 1, 18, c("white", 5))
    cv.rect(18, 19, 20, 23, c("pink", 4))
    cv.hline(18, 20, 21, c("white", 6))
    cv.hline(19, 20, 18, c("white", 6))
    cv.rect(22, 19, 24, 23, c("glass", 5))
    cv.hline(22, 24, 21, c("blue", 4))
    cv.set(23, 18, c("blue", 3))

    # Shelf 3 (y=25..31): Stainless Kidney Trays, Cotton Drum & Red Cross Box
    cv.rect(6, 29, 10, 31, c("steel", 5))
    cv.hline(6, 10, 29, c("steel", 6))
    cv.hline(6, 10, 31, c("steel", 3))
    cv.rect(11, 26, 13, 31, c("steel", 4))
    cv.vline(11, 26, 31, c("steel", 6))
    cv.hline(11, 13, 26, c("white", 6))
    cv.rect(18, 26, 24, 31, c("white", 6))
    cv.box_outline(18, 26, 24, 31, c("coolwhite", 3))
    cv.hline(20, 22, 28, c("red", 3))
    cv.vline(21, 27, 29, c("red", 3))

    # Diagonal glass specular reflection streaks
    for d in range(4):
        cv.set(6 + d, 14 - d, c("glass", 6))
        cv.set(7 + d, 23 - d, c("glass", 5))
        cv.set(18 + d, 15 - d, c("glass", 6))
        cv.set(19 + d, 28 - d, c("glass", 5))

    # Center Vertical Door Mullion & Chrome Handles
    cv.vline(15, 10, 32, c("white", 6))
    cv.vline(16, 10, 32, c("coolwhite", 2))
    cv.vline(14, 20, 22, c("steel", 5))
    cv.vline(17, 20, 22, c("steel", 5))

    # --- Lower Solid Drawers & Double Doors (y=33..43) ---
    cv.hline(4, 27, 33, c("teal", 3))
    cv.rect(5, 34, 14, 37, c("white", 6))
    cv.hline(5, 14, 37, c("coolwhite", 2))
    cv.hline(9, 11, 35, c("steel", 4))
    cv.rect(17, 34, 26, 37, c("white", 6))
    cv.hline(17, 26, 37, c("coolwhite", 2))
    cv.hline(20, 22, 35, c("steel", 4))
    cv.rect(5, 38, 14, 43, c("white", 5))
    cv.box_outline(5, 38, 14, 43, c("coolwhite", 2))
    cv.vline(13, 39, 41, c("steel", 4))
    cv.rect(17, 38, 26, 43, c("white", 5))
    cv.box_outline(17, 38, 26, 43, c("coolwhite", 2))
    cv.vline(18, 39, 41, c("steel", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c10-anatomy-poster-c (2x2 = 32x32, Class B)
# Framed clinical educational wall chart illustrating human anatomy &
# circulatory diagrams in crisp red/blue detail
# ---------------------------------------------------------------------------
def gen_anatomy_poster_c() -> Image.Image:
    cv = Canvas(32, 32)
    cv.rect(3, 29, 30, 30, c("coolwhite", 1))
    cv.hline(4, 29, 29, c("coolwhite", 0))

    # --- Outer Clinical Birch Poster Frame (Class B slim 2px top molding: x=2..29, y=2..28) ---
    cv.rect(2, 2, 29, 28, c("cedar", 5))
    cv.box_outline(2, 2, 29, 28, c("wood", 1))
    cv.hline(3, 28, 3, c("cedar", 6))
    cv.vline(3, 3, 27, c("cedar", 6))
    cv.hline(3, 28, 27, c("cedar", 3))
    cv.vline(28, 3, 27, c("cedar", 3))

    # --- Crisp Warm-White Educational Chart Paper (x=4..27, y=4..26) ---
    cv.rect(4, 4, 27, 26, c("cream", 6))
    cv.hline(4, 27, 4, c("cream", 3))

    # Top Medical Header Title Banner (x=6..25, y=5..6)
    cv.hline(6, 25, 5, c("navy", 2))
    cv.hline(8, 23, 6, c("coolwhite", 3))

    # --- Left Diagram (x=6..15, y=8..25): Full-Body Human Muscle & Circulatory Figure ---
    # Proportional rounded head (x=9..11, y=8..10) & neck (x=10, y=11)
    cv.rect(9, 8, 11, 10, c("red", 3))
    cv.set(9, 8, c("aka", 5))
    cv.set(11, 9, c("blue", 3))
    cv.set(10, 11, c("red", 2))

    # Shoulders & Torso Musculature + Red Arteries / Blue Veins
    cv.rect(8, 12, 12, 17, c("red", 3))
    cv.hline(7, 13, 12, c("red", 3))
    cv.vline(10, 12, 16, c("cream", 5))  # white sternum / rib linea
    cv.set(8, 13, c("aka", 4))
    cv.set(9, 13, c("aka", 4))
    cv.set(9, 15, c("aka", 4))
    cv.set(11, 13, c("red", 2))          # heart core
    cv.vline(12, 13, 17, c("blue", 3))   # vena cava & venous trunk
    cv.set(11, 15, c("blue", 4))
    # Arms slightly angled beside torso
    cv.vline(6, 13, 18, c("red", 3))
    cv.set(7, 13, c("aka", 4))
    cv.set(6, 18, c("aka", 5))
    cv.vline(14, 13, 18, c("blue", 3))
    cv.set(13, 13, c("red", 3))
    cv.set(14, 18, c("aka", 5))
    # Pelvis & Cleanly Separated Left/Right Legs (x=8..9 and x=11..12, y=18..25)
    cv.hline(8, 12, 17, c("red", 2))
    cv.vline(8, 18, 25, c("red", 3))
    cv.vline(9, 18, 21, c("aka", 4))
    cv.set(8, 25, c("aka", 5))
    cv.vline(11, 18, 21, c("red", 3))
    cv.vline(12, 18, 25, c("blue", 3))
    cv.set(12, 25, c("aka", 5))

    for ly in (9, 13, 16, 20):
        cv.hline(15, 16, ly, c("coolwhite", 3))

    # --- Right Top Callout Box (x=17..26, y=8..16): Enlarged Red/Blue Heart & Aorta Diagram ---
    cv.rect(17, 8, 26, 16, c("white", 6))
    cv.box_outline(17, 8, 26, 16, c("coolwhite", 4))
    cv.vline(20, 9, 12, c("blue", 3))
    cv.hline(21, 23, 9, c("red", 3))
    cv.set(23, 10, c("red", 4))
    cv.rect(20, 11, 21, 14, c("blue", 4))
    cv.rect(22, 11, 24, 14, c("red", 3))
    cv.set(23, 12, c("red", 4))
    cv.hline(21, 23, 15, c("red", 2))

    # --- Right Bottom Callout Box (x=17..26, y=18..25): Bronchial Lungs & Caption Lines ---
    cv.rect(17, 18, 26, 25, c("white", 6))
    cv.box_outline(17, 18, 26, 25, c("coolwhite", 4))
    cv.vline(21, 19, 21, c("blue", 3))
    cv.rect(19, 20, 20, 23, c("pink", 4))
    cv.rect(22, 20, 23, 23, c("pink", 3))
    cv.set(19, 20, c("pink", 5))
    cv.hline(19, 24, 24, c("coolwhite", 2))

    return cv.im


SPRITES: list[tuple[str, str, int, int, str, callable]] = [
    ("mo2k-c10-doctor-desk-exam", "외래 진료실 의사 책상 & 듀얼모니터", 3, 2, "B", gen_doctor_desk_exam),
    ("mo2k-c10-exam-table-clin", "진료실 진찰대 & 발판 스텝", 3, 2, "A", gen_exam_table_clin),
    ("mo2k-c10-xray-lightbox", "벽걸이 X-ray 필름 판독 뷰박스", 2, 2, "B", gen_xray_lightbox),
    ("mo2k-c10-bp-monitor-auto", "병원 복도 자동 혈압 측정기 대", 2, 2, "A", gen_bp_monitor_auto),
    ("mo2k-c10-ultrasound-mach", "초음파 진단기(소노) 이동 장비", 2, 3, "B", gen_ultrasound_mach),
    ("mo2k-c10-ent-unit-clinic", "이비인후과 진료유닛 & 흡인기", 3, 2, "A", gen_ent_unit_clinic),
    ("mo2k-c10-eye-exam-slit", "안과 세극등·시력굴절 검사대", 2, 2, "B", gen_eye_exam_slit),
    ("mo2k-c10-pediatric-scale", "소아과 영유아 체중계 & 기린 키재기", 2, 3, "A", gen_pediatric_scale),
    ("mo2k-c10-med-supply-cab", "진료실 유리문 의료기구·붕대장", 2, 3, "A", gen_med_supply_cab),
    ("mo2k-c10-anatomy-poster-c", "진료실 인체 근육·신경 해부도 액자", 2, 2, "B", gen_anatomy_poster_c),
]


def build_preview_sheet(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w = 248
    card_h = 268
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 30, 42, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b02 (Clinic / Internal Med / Pediatrics / Doctor Desk) | 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, tw, th, fcls, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (card_w + 12)
        y0 = header_h + row * (card_h + 12)

        dr.rounded_rectangle(
            [x0, y0, x0 + card_w - 1, y0 + card_h - 1],
            radius=8,
            fill=(40, 43, 58, 255),
            outline=(82, 88, 112, 255),
            width=1,
        )

        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        stage_x = x0 + (card_w - up.width) // 2
        stage_y = y0 + 26 + (196 - up.height) // 2

        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                chk = (54, 58, 76, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (46, 50, 66, 255)
                dr.rectangle(
                    [stage_x + cx, stage_y + cy, min(stage_x + cx + 7, stage_x + up.width - 1), min(stage_y + cy + 7, stage_y + up.height - 1)],
                    fill=chk,
                )
        dr.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + up.width, stage_y + up.height],
            outline=(98, 106, 134, 255),
            width=1,
        )
        sheet.alpha_composite(up, (stage_x, stage_y))

        # 1x inset top-right of card
        ix = x0 + card_w - im.width - 10
        iy = y0 + 8
        dr.rectangle([ix - 2, iy - 2, ix + im.width + 1, iy + im.height + 1], fill=(52, 56, 74, 255), outline=(92, 98, 124, 255))
        sheet.alpha_composite(im, (ix, iy))

        badge = f"#{idx + 1}  {tw}x{th} ({im.width}x{im.height})  Class {fcls}"
        dr.text((x0 + 10, y0 + 8), badge, fill=(164, 220, 192, 255), font=font)
        dr.text((x0 + 10, y0 + card_h - 24), sid, fill=(236, 240, 246, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, _ko, tw, th, fcls, fn in SPRITES:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{sid}: expected {tw*16}x{th*16}, got {im.size}"
        out_p = PIECES_DIR / f"{sid}.png"
        im.save(out_p)
        rendered.append((sid, tw, th, fcls, im))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({im.width}x{im.height}, Class {fcls})")

    build_preview_sheet(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
