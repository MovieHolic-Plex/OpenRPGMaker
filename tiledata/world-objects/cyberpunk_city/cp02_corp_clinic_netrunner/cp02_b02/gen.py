#!/usr/bin/env python3
"""1-Pass pixel-art generator for CP02 batch cp02_b02.

World: cyberpunk_city
Wave: cp02_corp_clinic_netrunner / Batch: cp02_b02
Title: 리퍼닥 사이버웨어 클리닉·수술실 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front elevation,
             top-left directional key light + luminous neon cyan/magenta/amber accents;
             Class C floor decal lies flat and walkable).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def chamfer_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill_col: RGBA,
        out_col: RGBA,
    ) -> None:
        self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill_col)
        self.hline(x0 + 1, x1 - 1, y0, out_col)
        self.hline(x0 + 1, x1 - 1, y1, out_col)
        self.vline(x0, y0 + 1, y1 - 1, out_col)
        self.vline(x1, y0 + 1, y1 - 1, out_col)

    def shadow_base(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            inset = 1 if (y == y0 or y == y1) else 0
            for x in range(x0 + inset, x1 - inset + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def shade_panel_h(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[RGBA],
    lo: int,
    hi: int,
) -> None:
    """Top-left lit horizontal/front metallic panel shading (no pillow shading)."""
    w = max(1, x1 - x0)
    h = max(1, y1 - y0)
    span = hi - lo
    for y in range(y0, y1 + 1):
        fy = (y - y0) / h
        for x in range(x0, x1 + 1):
            fx = (x - x0) / w
            t = 1.0 - (0.62 * fx + 0.38 * fy)
            idx = lo + int(round(t * span))
            idx = max(0, min(len(ramp) - 1, idx))
            c.px(x, y, ramp[idx])


def shade_cylinder_x(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[RGBA],
    indices: list[int],
) -> None:
    """Directional left-key cylinder shading across X."""
    n = len(indices)
    span = max(1, x1 - x0 + 1)
    for x in range(x0, x1 + 1):
        i = min(n - 1, int(((x - x0) / span) * n))
        col = ramp[indices[i]]
        c.vline(x, y0, y1, col)


# ---------------------------------------------------------------------------
# 1. cp-w02-rip-chair.png — 48x48 (3x3, Class A)
# 다관절 로봇팔 리퍼닥 수술 의자
# ---------------------------------------------------------------------------
def make_rip_chair() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    cw = R["coolwhite"]
    wht = R["white"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(5, 43, 44, 46, kur[0])

    # --- Octagonal Hydraulic Anchored Platform Base (x=6..41, y=34..45) ---
    # 3/4 Top deck of platform (y=34..41)
    c.chamfer_box(6, 34, 41, 43, kur[2], out)
    shade_panel_h(c, 7, 35, 40, 40, kur, 2, 4)
    c.hline(8, 39, 35, stl[4])  # top-left light catch on floor plate
    # Radial anchor bolts & recessed floor cable channels
    for bx in (9, 38):
        c.px(bx, 36, stl[5])
        c.px(bx, 40, kur[1])
    # Cyan power conduit & magenta bio-line feeding chair pedestal
    c.hline(8, 16, 38, tel[3])
    c.hline(8, 15, 39, tel[1])
    c.hline(31, 39, 38, pnk[3])
    c.hline(32, 39, 39, red[1])

    # Front elevation skirt of platform (y=41..44) with cyber hazard stripes
    c.outline_rect(7, 41, 40, 44, out)
    for x in range(8, 40):
        stripe = ((x + 1) // 2) % 2 == 0
        c.px(x, 42, yel[4] if stripe else kur[1])
        c.px(x, 43, yel[2] if stripe else kur[0])
    # Foot control pedal at front-left (x=10..14, y=43..46)
    c.outline_rect(10, 43, 14, 46, out)
    c.hline(11, 13, 44, stl[5])
    c.hline(11, 13, 45, tel[4])

    # Central heavy hydraulic column under chair (x=19..28, y=31..38)
    c.outline_rect(19, 31, 28, 38, out)
    shade_cylinder_x(c, 20, 32, 27, 37, stl, [3, 5, 6, 4, 3, 2, 1, 2])
    c.hline(20, 27, 34, out)
    c.hline(20, 27, 35, tel[4])

    # --- Left & Right Robotic Arm Turret Pedestals (mounted to platform) ---
    # Left turret base (x=4..10, y=28..37)
    c.chamfer_box(4, 28, 10, 37, kur[2], out)
    shade_cylinder_x(c, 5, 29, 9, 35, kaw, [3, 5, 4, 2, 1])
    c.hline(5, 9, 29, cw[4])
    c.hline(5, 9, 33, org[4])  # servo ring

    # Right turret base (x=37..43, y=28..37)
    c.chamfer_box(37, 28, 43, 37, kur[2], out)
    shade_cylinder_x(c, 38, 29, 42, 35, kaw, [3, 5, 4, 2, 1])
    c.hline(38, 42, 29, cw[4])
    c.hline(38, 42, 33, tel[4])

    # --- Reclining Cyberware Operating Chair (Center x=14..33, y=4..42) ---
    # Backrest outer titanium shell & halo frame (x=15..32, y=4..25)
    c.chamfer_box(16, 4, 31, 12, cw[3], out)  # Upper neural-halo headrest housing
    shade_panel_h(c, 17, 5, 30, 8, cw, 3, 5)  # 3/4 top bevel of headrest
    c.hline(18, 29, 5, wht[6])

    # Neural temple clamps with glowing cyan optics (x=17..19 and x=28..30, y=7..11)
    c.rect(17, 7, 19, 11, kur[1])
    c.px(18, 8, gls[6])
    c.px(18, 9, tel[4])
    c.rect(28, 7, 30, 11, kur[1])
    c.px(29, 8, gls[6])
    c.px(29, 9, tel[4])
    # Center cushion pad of headrest
    c.outline_rect(20, 6, 27, 11, out)
    shade_panel_h(c, 21, 7, 26, 10, kaw, 2, 4)
    c.hline(21, 26, 7, kaw[5])

    # Reclined Thoracic Backrest (x=15..32, y=12..25)
    c.chamfer_box(15, 12, 32, 25, cw[2], out)
    # Left & right white-steel shoulder bolsters
    c.vline(16, 13, 24, cw[5])
    c.vline(17, 13, 24, cw[3])
    c.vline(30, 13, 24, cw[2])
    c.vline(31, 13, 24, cw[0])
    # Dark padded synthetic upholstery bolsters (x=18..29, y=13..24)
    c.outline_rect(18, 13, 29, 24, out)
    shade_panel_h(c, 19, 14, 28, 23, kaw, 1, 3)
    # Ribbed horizontal ergonomic segments
    for sy in (16, 19, 22):
        c.hline(19, 28, sy, kur[0])
        c.hline(19, 27, sy + 1, kaw[4])
    # Central cyber-spine surgical access slot glowing neon cyan & magenta!
    c.outline_rect(22, 14, 25, 23, out)
    c.vline(23, 15, 22, tel[4])
    c.vline(24, 15, 22, gls[6])
    c.px(23, 17, pnk[4])
    c.px(24, 20, pnk[5])

    # --- Distinct 3/4 Horizontal Seat Cushion Plane (x=15..32, y=25..33) ---
    c.outline_rect(15, 25, 32, 33, out)
    shade_panel_h(c, 16, 26, 31, 31, kaw, 2, 5)
    c.hline(16, 30, 26, kaw[6])  # bright top-edge highlight of flat seat plane
    c.hline(16, 31, 32, kur[1])  # front cushion thickness
    # Seat center contour seam
    c.vline(23, 27, 31, kur[1])
    c.vline(24, 27, 31, kaw[4])

    # Padded Armrests with Chrome Wrist Restraints & Holo-Pads (left x=12..15, right x=32..35)
    # Left armrest (3/4 top face y=22..29, front y=30..32)
    c.outline_rect(12, 22, 15, 32, out)
    c.rect(13, 23, 14, 29, cw[4])
    c.px(13, 23, wht[6])
    c.hline(13, 14, 26, stl[6])  # wrist clamp band
    c.px(13, 28, tel[5])  # holo-status dot
    c.hline(13, 14, 30, cw[1])
    c.hline(13, 14, 31, kur[2])

    # Right armrest (x=32..35, y=22..32)
    c.outline_rect(32, 22, 35, 32, out)
    c.rect(33, 23, 34, 29, cw[3])
    c.px(33, 23, cw[5])
    c.hline(33, 34, 26, stl[5])  # wrist clamp
    c.px(34, 28, pnk[4])  # vitals key
    c.hline(33, 34, 30, cw[0])
    c.hline(33, 34, 31, kur[1])

    # --- Angled Leg-Rest & Boot Stirrups (Front face x=16..31, y=33..41) ---
    c.outline_rect(16, 33, 31, 41, out)
    # Left & right leg cushions split down middle
    shade_panel_h(c, 17, 34, 22, 39, kaw, 1, 3)
    shade_panel_h(c, 25, 34, 30, 39, kaw, 1, 2)
    c.vline(23, 34, 40, out)
    c.vline(24, 34, 40, cw[2])
    c.hline(17, 22, 34, kaw[4])
    c.hline(25, 30, 34, kaw[3])
    # Chrome heel stirrups at bottom of legrest (y=40..42)
    c.outline_rect(17, 40, 22, 42, out)
    c.hline(18, 21, 41, stl[5])
    c.outline_rect(25, 40, 30, 42, out)
    c.hline(26, 29, 41, stl[4])

    # --- Left Articulated Laser Surgical Arm (x=2..14, y=8..29) ---
    # Lower boom angling up-left from turret (x=6..8, y=28 -> x=3..5, y=17)
    for step in range(12):
        bx = 6 - (step // 4)
        by = 28 - step
        c.px(bx - 1, by, out)
        c.px(bx, by, cw[5])
        c.px(bx + 1, by, cw[3])
        c.px(bx + 2, by, out)
    # Elbow rotary servo joint (x=2..7, y=13..17) with amber ring
    c.chamfer_box(2, 13, 7, 17, kur[2], out)
    c.rect(3, 14, 6, 16, org[4])
    c.px(4, 14, yel[5])
    c.px(5, 15, kur[1])
    # Upper forearm angling up-right toward patient shoulder (x=5..13, y=8..13)
    for step in range(8):
        fx = 5 + step
        fy = 13 - (step // 2)
        c.px(fx, fy - 2, out)
        c.px(fx, fy - 1, wht[6] if step < 5 else stl[5])
        c.px(fx, fy, cw[2])
        c.px(fx, fy + 1, out)
    # Wrist gimbal & Precision Red/Magenta Laser Cauterizer Head (x=11..15, y=9..15)
    c.outline_rect(11, 9, 15, 13, out)
    c.rect(12, 10, 14, 12, stl[5])
    c.px(12, 10, wht[6])
    # Triple laser prongs & glowing magenta surgical diode
    c.vline(13, 13, 15, stl[6])
    c.px(12, 14, stl[4])
    c.px(14, 14, stl[4])
    c.px(13, 15, pnk[5])
    c.px(13, 16, red[4])

    # --- Right Articulated Optical Splicer & Surgical Lamp Arm (x=33..45, y=7..29) ---
    # Lower boom angling up-right from turret (x=39..41, y=28 -> x=42..44, y=16)
    for step in range(13):
        bx = 40 + (step // 4)
        by = 28 - step
        c.px(bx - 2, by, out)
        c.px(bx - 1, by, cw[4])
        c.px(bx, by, cw[1])
        c.px(bx + 1, by, out)
    # Right elbow servo joint (x=40..45, y=12..16) with cyan ring
    c.chamfer_box(40, 12, 45, 16, kur[2], out)
    c.rect(41, 13, 44, 15, tel[4])
    c.px(42, 13, gls[6])
    c.px(43, 14, kur[1])
    # Upper forearm reaching inward over chair (x=33..42, y=7..12)
    for step in range(9):
        fx = 41 - step
        fy = 12 - (step // 2)
        c.px(fx, fy - 2, out)
        c.px(fx, fy - 1, cw[5])
        c.px(fx, fy, cw[2])
        c.px(fx, fy + 1, out)
    # Surgical Halo Light Pod + Cyan Neural Micro-Blade Head (x=31..37, y=6..14)
    c.chamfer_box(31, 6, 37, 10, cw[4], out)
    c.hline(32, 36, 7, wht[6])  # top of lamp dish
    c.hline(32, 36, 9, gls[6])  # bright LED surgical ring underside
    # Articulated micro-scalpel descending below lamp
    c.vline(34, 10, 13, stl[5])
    c.px(33, 12, out)
    c.px(35, 12, out)
    c.px(34, 14, gls[6])
    c.px(33, 15, tel[5])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w02-rip-tank.png — 32x48 (2x3, Class A)
# 인공 장기·사이버 눈 배양 유리 탱크
# ---------------------------------------------------------------------------
def make_rip_tank() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(4, 27, 45, 46, kur[0])

    # --- Heavy Containment Base Pedestal (x=3..28, y=33..45) ---
    # 3/4 Upper collar ring receiving glass cylinder (x=4..27, y=33..36)
    c.chamfer_box(4, 33, 27, 37, stl[3], out)
    shade_cylinder_x(c, 5, 34, 26, 35, cw, [3, 5, 5, 4, 3, 2, 1, 0])
    c.hline(6, 25, 34, gls[5])  # upward teal glow from tank onto base rim

    # Armored Front Skirt & Telemetry Console (x=3..28, y=36..45)
    c.chamfer_box(3, 36, 28, 45, kur[2], out)
    shade_cylinder_x(c, 4, 37, 27, 44, kur, [3, 4, 5, 4, 3, 2, 1, 1])
    # Vertical rib bumpers on left & right corners
    c.rect(5, 37, 7, 44, stl[3])
    c.vline(5, 37, 44, stl[5])
    c.rect(24, 37, 26, 44, stl[1])
    c.vline(24, 37, 44, stl[3])
    # Recessed front bio-monitor console (x=9..22, y=38..43)
    c.outline_rect(9, 38, 22, 43, out)
    c.rect(10, 39, 17, 42, gls[0])
    # Mini cyan heartbeat/nutrient graph
    c.px(11, 41, tel[4])
    c.px(12, 40, gls[6])
    c.px(13, 41, tel[4])
    c.px(14, 39, grn[5])
    c.px(15, 41, tel[5])
    c.px(16, 41, tel[3])
    # Status LEDs & valve dial on right of console
    c.px(19, 39, grn[5])
    c.px(21, 39, pnk[4])
    c.rect(19, 41, 21, 42, yel[4])

    # --- Glowing Teal Bio-Fluid Glass Cylinder (x=5..26, y=11..34) ---
    c.vline(5, 11, 34, gls[1])
    c.vline(26, 11, 34, out)
    # Directional fluid volume shading (left bright cyan-teal -> center rich teal -> right deep)
    fluid_cols = [
        tel[2],  # x=6
        gls[6],  # x=7 specular glass highlight
        tel[5],  # x=8 secondary glass sheen
        tel[4],  # x=9
        tel[4],  # x=10
        tel[3],  # x=11
        tel[3],  # x=12
        tel[3],  # x=13
        tel[3],  # x=14
        tel[2],  # x=15
        tel[2],  # x=16
        tel[2],  # x=17
        tel[2],  # x=18
        tel[1],  # x=19
        tel[1],  # x=20
        tel[1],  # x=21
        tel[1],  # x=22
        gls[3],  # x=23 rim bounce
        tel[0],  # x=24
        gls[0],  # x=25
    ]
    for idx, x in enumerate(range(6, 26)):
        c.vline(x, 11, 33, fluid_cols[idx])

    # Elliptical bottom glowing nutrient diffuser plate visible through glass (y=31..33)
    c.hline(8, 23, 32, tel[5])
    c.hline(9, 22, 33, gls[6])
    c.hline(7, 24, 34, out)

    # Subtle internal measurement tick marks on right glass wall (x=23)
    for ty in range(14, 31, 3):
        c.hline(22, 23, ty, gls[5])

    # --- Suspended Bio-Cybernetic Ocular / Neural Organ Implant (x=10..21, y=15..29) ---
    # Upper nutrient/neural tether tubes descending from top cap (y=11..17)
    c.vline(14, 11, 17, kur[1])
    c.vline(15, 11, 16, stl[4])
    c.vline(18, 11, 17, red[2])
    # Lower optic nerve tendrils & synthetic capillaries trailing down (y=24..31)
    c.line(14, 24, 12, 30, pnk[3])
    c.line(16, 25, 16, 31, red[3])
    c.line(18, 24, 20, 29, stl[4])
    c.px(15, 27, pnk[4])

    # Main Chrome & Bio-Tissue Cyber-Eye / Cortex Organ Core (x=11..20, y=16..24)
    c.chamfer_box(11, 16, 20, 24, stl[4], gls[0])
    # Left organic crimson-pink synthetic muscle lobe (x=12..14, y=17..23)
    c.rect(12, 17, 14, 23, pnk[3])
    c.vline(12, 17, 21, pnk[5])
    c.px(13, 22, red[2])
    # Right armored titanium ocular sphere (x=15..19, y=17..23)
    c.rect(15, 17, 19, 23, stl[5])
    c.hline(15, 18, 17, wht[6])
    c.vline(19, 18, 23, stl[2])
    # Glowing Magenta-Red Cyber Optic Lens Aperture (x=15..18, y=19..22)
    c.outline_rect(15, 19, 18, 22, kur[0])
    c.px(16, 20, wht[6])  # lens glint
    c.px(17, 20, pnk[5])
    c.px(16, 21, red[4])
    c.px(17, 21, red[3])

    # Crisp glass front reflection streak & rising oxygen micro-bubbles
    c.vline(7, 13, 30, wht[6])
    c.vline(8, 14, 22, gls[6])
    for bx, by in ((10, 29), (11, 25), (9, 19), (21, 27), (20, 15), (13, 13)):
        c.px(bx, by, gls[6] if by % 2 == 0 else wht[6])

    # External vertical structural tie-rods flanking glass (x=4 and x=27, y=11..33)
    c.vline(4, 11, 33, out)
    c.vline(5, 11, 33, stl[5])
    c.vline(26, 11, 33, stl[2])
    c.vline(27, 11, 33, out)

    # --- Distinct 3/4 Top Dome Cap Assembly (x=4..27, y=2..11) ---
    # Front collar band (y=8..11)
    c.chamfer_box(4, 7, 27, 11, kur[2], out)
    shade_cylinder_x(c, 5, 8, 26, 10, stl, [3, 5, 6, 5, 4, 3, 2, 1])
    c.hline(6, 25, 11, out)
    # 3/4 Visible Top Lid Plane (x=5..26, y=2..8)
    c.chamfer_box(5, 2, 26, 8, cw[4], out)
    shade_panel_h(c, 6, 3, 25, 7, cw, 2, 5)
    c.hline(7, 24, 3, wht[6])
    # Top bio-injection hatch & glowing cyan pressure ring on top plane
    c.outline_rect(10, 4, 21, 7, kur[1])
    c.rect(11, 5, 16, 6, tel[4])
    c.px(12, 5, gls[6])
    # Top amber/magenta pressure valve cap on right
    c.rect(18, 4, 20, 6, yel[4])
    c.px(18, 4, yel[5])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w02-rip-mon.png — 32x32 (2x2, Class A)
# 생체신호·신경 동기화 이동식 모니터 카트
# ---------------------------------------------------------------------------
def make_rip_mon() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    tel = R["teal"]
    gls = R["glass"]
    grn = R["green"]
    fol = R["foliage"]
    pnk = R["pink"]
    yel = R["yellow"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(4, 27, 29, 30, kur[0])

    # --- Wheeled 4-Point Rolling Base & Battery Unit (x=4..27, y=22..30) ---
    # 4 swivel caster wheels
    for wx, wy in ((5, 27), (24, 27), (8, 24), (21, 24)):
        c.outline_rect(wx, wy, wx + 2, wy + 3, out)
        c.px(wx + 1, wy + 1, stl[5])
        c.px(wx + 1, wy + 2, kur[2])

    # Lower 3/4 UPS Battery & Telemetry Processor Box (x=7..24, y=21..27)
    c.chamfer_box(7, 21, 24, 27, cw[3], out)
    shade_panel_h(c, 8, 22, 23, 24, cw, 3, 5)  # 3/4 top deck of base
    c.hline(8, 23, 25, kur[2])  # front face
    c.hline(8, 23, 26, kur[1])
    c.px(10, 25, grn[5])
    c.px(12, 25, tel[4])
    c.hline(16, 21, 25, yel[4])  # battery charge bar

    # Twin Telescopic Chrome Support Columns (x=11..13 and x=18..20, y=15..22)
    for px0 in (11, 18):
        c.vline(px0, 15, 22, out)
        c.vline(px0 + 1, 15, 22, stl[6])
        c.vline(px0 + 2, 15, 22, stl[2])
        c.vline(px0 + 3, 15, 22, out)

    # --- Mid-Height 3/4 Operator Keyboard & Neural Sync Tray (x=4..27, y=15..20) ---
    c.chamfer_box(4, 15, 27, 20, cw[4], out)
    shade_panel_h(c, 5, 16, 26, 18, cw, 3, 5)  # visible flat tray surface
    c.hline(6, 25, 16, wht[6])
    # Illuminated mini keyboard keys & cyan touch-pad on top plane
    for kx in range(7, 18, 2):
        c.px(kx, 17, kur[1])
        c.px(kx, 18, tel[4] if kx % 4 == 3 else stl[4])
    c.rect(20, 17, 24, 18, tel[4])
    c.px(21, 17, gls[6])
    c.hline(5, 26, 19, cw[1])  # front tray lip

    # Coiled Neural Lead Cable hanging on right side hook (x=26..29, y=13..23)
    c.px(27, 16, stl[5])
    c.vline(28, 17, 21, pnk[3])
    c.vline(29, 18, 21, out)
    c.px(27, 22, pnk[4])
    c.px(26, 21, pnk[2])

    # --- Dual-Trace Widescreen Medical Monitor Head (x=3..28, y=2..15) ---
    # 3/4 Top Housing Plane of Monitor (x=4..27, y=2..5)
    c.chamfer_box(3, 2, 28, 15, cw[3], out)
    shade_panel_h(c, 4, 3, 27, 4, cw, 4, 5)
    c.hline(5, 26, 3, wht[6])
    # Top alarm beacon strobe (x=22..25, y=1..3)
    c.outline_rect(22, 1, 25, 3, out)
    c.hline(23, 24, 2, grn[5])

    # Recessed High-Contrast OLED Screen Face (x=5..26, y=5..13)
    c.outline_rect(4, 5, 27, 14, kur[1])
    c.rect(5, 5, 26, 13, gls[0])
    # Subtle dark scanline grid
    for gx in range(8, 25, 4):
        c.vline(gx, 6, 12, grn[0])

    # Upper Trace: Luminous Green ECG Heartbeat Spike (x=6..19, y=6..9)
    ecg_y = [8, 8, 8, 7, 9, 6, 9, 8, 8, 8, 7, 6, 9, 8]
    for i, ey in enumerate(ecg_y):
        xx = 6 + i
        c.px(xx, ey, fol[6] if ey == 6 else grn[5])
        if ey == 6:
            c.px(xx, 7, grn[3])

    # Lower Trace: Neon Cyan & Magenta Neural Sync Waveform (x=6..19, y=10..12)
    for i in range(14):
        xx = 6 + i
        ny = 11 if (i % 4 in (0, 2)) else (10 if i % 4 == 1 else 12)
        c.px(xx, ny, gls[6] if i < 9 else pnk[4])

    # Right Sidebar Telemetry Readout Bars (x=21..25, y=6..12)
    c.vline(20, 5, 13, kur[2])
    c.hline(21, 25, 6, fol[6])   # BPM numeric readout
    c.hline(21, 24, 7, grn[4])
    c.hline(21, 25, 9, gls[6])   # Neural sync %
    c.hline(21, 23, 10, tel[4])
    c.hline(21, 24, 12, yel[4])  # Temp/anesthesia

    # Monitor front bottom bezel controls
    c.px(7, 14, grn[5])
    c.px(9, 14, yel[4])
    c.px(25, 14, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w02-rip-cab.png — 48x48 (3x3, Class A)
# 무균 임플란트·마취제 유리 약품장
# ---------------------------------------------------------------------------
def make_rip_cab() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(3, 45, 45, 47, kur[0])

    # --- Prominent 3/4 Top Roof Plane of Clinical Cabinet (x=3..44, y=4..11, 8px deep!) ---
    c.chamfer_box(3, 4, 44, 11, cw[4], out)
    shade_panel_h(c, 4, 5, 43, 9, cw, 3, 5)
    c.hline(5, 42, 5, wht[6])
    c.hline(4, 43, 10, stl[4])  # brushed steel cornice bevel
    c.hline(3, 44, 11, out)

    # Equipment resting ON TOP of the 3/4 cabinet roof:
    # 1) Left UV Sterilizer Autoclave Box (x=6..17, y=1..8)
    c.outline_rect(6, 1, 17, 8, out)
    c.rect(7, 2, 16, 4, cw[5])  # top face of sterilizer
    c.hline(7, 16, 2, wht[6])
    c.rect(7, 5, 16, 7, kur[2])
    c.rect(8, 5, 13, 7, tel[4])  # glowing UV window
    c.hline(9, 12, 6, gls[6])
    c.px(15, 6, grn[5])

    # 2) Right Cryo-Anesthetic Canisters (x=30..35 and x=36..41, y=2..8)
    for cx0, cap_col, band_col in ((30, pnk[4], pnk[5]), (36, yel[4], org[4])):
        c.outline_rect(cx0, 2, cx0 + 5, 8, out)
        c.hline(cx0 + 1, cx0 + 4, 3, cap_col)
        c.vline(cx0 + 1, 4, 7, wht[6])
        c.vline(cx0 + 2, 4, 7, stl[5])
        c.vline(cx0 + 3, 4, 7, stl[3])
        c.vline(cx0 + 4, 4, 7, stl[2])
        c.hline(cx0 + 1, cx0 + 4, 6, band_col)

    # --- Main Stainless Cabinet Body (x=3..44, y=12..45) ---
    c.outline_rect(3, 12, 44, 45, out)
    # Outer stainless stiles (left lit, right shaded)
    c.vline(4, 12, 44, wht[6])
    c.vline(5, 12, 44, cw[4])
    c.vline(42, 12, 44, cw[2])
    c.vline(43, 12, 44, cw[0])

    # --- Upper Double Glass-Door Sterile Display Bay (x=6..41, y=12..33) ---
    # Deep UV-lit interior back wall
    c.rect(6, 12, 41, 32, gls[0])
    for gx in range(8, 41, 4):
        c.vline(gx, 13, 31, til[0])
    # Overhead UV-Cyan LED light bar across top of interior (y=12..13)
    c.hline(6, 41, 12, gls[6])
    c.hline(6, 41, 13, tel[3])

    # Horizontal glass shelves inside (Shelf 1 at y=20, Shelf 2 at y=27, Deck at y=32)
    for sy in (20, 27):
        c.hline(6, 41, sy, gls[5])
        c.hline(6, 41, sy + 1, gls[2])
    c.hline(6, 41, 32, stl[4])

    # Shelf 1 Contents (y=14..19): Glowing Stim Vials, Anesthetic Ampoules & Bio-Bottles
    # Left bay vials (teal & green neuro-anesthetics)
    for vx, vcol, hcol in ((8, tel[4], gls[6]), (11, tel[3], tel[5]), (14, grn[4], grn[5]), (17, yel[4], yel[5]), (20, tel[4], gls[6])):
        c.rect(vx, 16, vx + 1, 19, vcol)
        c.px(vx, 16, hcol)
        c.hline(vx, vx + 1, 15, stl[5])
    # Right bay vials (magenta/red combat stims & trauma injectors)
    for vx, vcol, hcol in ((26, pnk[4], pnk[5]), (29, red[4], pnk[5]), (32, pnk[3], pnk[5]), (35, org[4], yel[5]), (38, tel[4], gls[6])):
        c.rect(vx, 15, vx + 1, 19, vcol)
        c.px(vx, 16, hcol)
        c.hline(vx, vx + 1, 14, cw[5])

    # Shelf 2 Contents (y=22..26): Chrome Cyber-Hand Prosthetic, Neural Chips & Optic Domes
    # Left bay: Chrome cyber-hand upright on display stand (x=8..13, y=22..26)
    c.rect(9, 24, 12, 26, stl[5])
    c.px(9, 22, wht[6])
    c.px(10, 22, stl[6])
    c.px(11, 22, wht[6])
    c.px(12, 23, stl[4])
    c.hline(8, 13, 26, kur[2])
    # Neural cortex wafer case (x=15..20, y=23..26)
    c.outline_rect(15, 23, 20, 26, kur[1])
    c.rect(16, 24, 19, 25, yel[4])
    c.px(17, 24, gls[6])

    # Right bay: Twin chrome optical/cardiac cyberware modules (x=26..31 and x=33..39)
    c.outline_rect(26, 23, 31, 26, kur[1])
    c.rect(27, 24, 30, 25, stl[6])
    c.px(28, 24, pnk[5])
    c.outline_rect(33, 22, 39, 26, kur[1])
    c.rect(34, 23, 38, 25, cw[4])
    c.hline(35, 37, 24, tel[5])

    # Shelf 3 / Bottom Display Deck (y=28..31): Sterile Surgical Kits & Med-Packs
    c.rect(8, 29, 14, 31, wht[5])
    c.px(11, 30, red[4])  # med cross
    c.rect(16, 29, 21, 31, tel[3])
    c.hline(16, 21, 29, gls[6])
    c.rect(26, 29, 32, 31, cw[4])
    c.hline(27, 31, 30, pnk[4])
    c.rect(34, 29, 39, 31, yel[3])
    c.hline(34, 39, 29, yel[5])

    # Center Double-Door Chrome Mullion & Glass Door Reflection Streaks
    c.vline(23, 12, 33, out)
    c.vline(24, 12, 33, stl[5])
    # Door handles
    c.vline(21, 20, 24, wht[6])
    c.vline(26, 20, 24, wht[6])
    # Crisp diagonal glass highlights on both panes
    c.line(8, 18, 13, 13, gls[6])
    c.line(9, 19, 14, 14, gls[5])
    c.line(28, 20, 34, 14, gls[6])
    c.line(29, 21, 35, 15, gls[5])

    # --- Lower Locked Stainless Drawer Base (x=6..41, y=33..44) ---
    c.hline(4, 43, 33, out)
    c.hline(5, 42, 34, wht[6])
    # 2x2 Drawer Grid + Center Biometric Lock Pillar (x=22..25)
    for dx0, dx1 in ((6, 21), (26, 41)):
        for dy0, dy1 in ((35, 39), (40, 44)):
            c.outline_rect(dx0, dy0, dx1, dy1, kur[1])
            shade_panel_h(c, dx0 + 1, dy0 + 1, dx1 - 1, dy1 - 1, cw, 2, 4)
            c.hline(dx0 + 1, dx1 - 1, dy0 + 1, cw[5])
            # Recessed dark pull handle
            c.hline(dx0 + 5, dx1 - 5, dy0 + 2, kur[0])
            c.hline(dx0 + 5, dx1 - 5, dy0 + 3, stl[5])

    # Center Biometric Lock Panel (x=22..25, y=35..44)
    c.outline_rect(22, 35, 25, 44, out)
    c.rect(23, 36, 24, 43, kur[2])
    c.rect(23, 37, 24, 38, gls[6])  # cyan biometric scanner
    c.px(23, 40, grn[5])
    c.px(24, 40, pnk[4])

    # Small red-pink medical cross badge on bottom-left drawer
    c.px(8, 37, red[4])
    c.px(7, 37, red[4])
    c.px(9, 37, red[4])
    c.px(8, 36, red[4])
    c.px(8, 38, red[4])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w02-rip-tray.png — 32x32 (2x2, Class A)
# 수술용 레이저 메스·공구 스테인리스 트롤리
# ---------------------------------------------------------------------------
def make_rip_tray() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(4, 27, 29, 30, kur[0])

    # --- 4 Swivel Caster Wheels (y=27..30) ---
    for wx in (5, 24):
        c.outline_rect(wx, 27, wx + 2, 30, out)
        c.px(wx + 1, 28, stl[5])
        c.px(wx + 1, 29, kur[2])
    # Rear inset casters (3/4 depth)
    for wx in (8, 21):
        c.outline_rect(wx, 25, wx + 2, 27, out)
        c.px(wx + 1, 26, stl[3])

    # --- Vertical Tubular Chrome Legs (front legs x=5, x=26; back legs x=7, x=24) ---
    c.vline(7, 14, 24, stl[3])
    c.vline(24, 14, 24, stl[2])

    # --- Lower 3/4 Stainless Supply Shelf (x=5..26, y=18..26) ---
    c.outline_rect(5, 18, 26, 26, out)
    shade_panel_h(c, 6, 19, 25, 23, stl, 3, 5)  # visible 3/4 shelf plane
    c.hline(6, 25, 24, cw[4])  # front stainless apron
    c.hline(6, 25, 25, stl[2])

    # Supplies sitting on Lower Shelf:
    # 1) Sterile surgical gauze & suture packs (x=7..13, y=19..23)
    c.outline_rect(7, 19, 13, 23, kur[1])
    c.rect(8, 20, 12, 22, wht[6])
    c.hline(9, 11, 21, tel[4])
    # 2) Teal bio-antiseptic spray bottle (x=15..18, y=17..23)
    c.outline_rect(15, 18, 18, 23, out)
    c.rect(16, 19, 17, 22, tel[4])
    c.px(16, 19, gls[6])
    c.hline(16, 17, 17, wht[6])
    # 3) Amber laser battery cell pack (x=20..24, y=19..23)
    c.outline_rect(20, 19, 24, 23, out)
    c.rect(21, 20, 23, 22, yel[4])
    c.px(21, 20, yel[5])

    # Front Chrome Vertical Corner Posts overlapping shelf corners (x=5..6 and x=25..26)
    c.vline(5, 6, 27, out)
    c.vline(6, 6, 27, stl[6])
    c.vline(25, 6, 27, stl[4])
    c.vline(26, 6, 27, out)

    # Raised Tubular Push-Handles on Left & Right ends (x=2..5 and x=26..29, y=3..11)
    c.outline_rect(2, 4, 5, 11, out)
    c.vline(3, 5, 10, wht[6])
    c.px(4, 5, stl[5])
    c.outline_rect(26, 4, 29, 11, out)
    c.vline(28, 5, 10, stl[3])
    c.px(27, 5, stl[5])

    # --- Upper 3/4 Stainless Surgical Instrument Tray (x=4..27, y=4..15) ---
    c.outline_rect(4, 4, 27, 15, out)
    # Raised polished stainless rim around top tray
    c.hline(5, 26, 5, wht[6])
    c.vline(5, 5, 13, wht[6])
    c.vline(26, 5, 13, stl[4])
    # Front elevation lip of upper tray (y=13..14)
    c.hline(5, 26, 13, cw[5])
    c.hline(5, 26, 14, stl[3])
    c.px(23, 14, tel[5])  # sterile UV tray indicator LED

    # Sterile Blue-Slate Surgical Drape Mat inside tray (x=6..25, y=6..12)
    shade_panel_h(c, 6, 6, 25, 12, til, 1, 3)

    # Crisp Surgical Instruments on Top Tray:
    # 1) Glowing Cyan Laser Scalpel (x=7..14, y=7..8)
    c.hline(7, 11, 7, wht[6])
    c.hline(7, 11, 8, stl[4])
    c.hline(12, 14, 7, gls[6])  # glowing cyan laser blade
    c.px(13, 8, tel[4])

    # 2) Magenta Pneumatic Neuro-Injector Pistol (x=7..13, y=10..11)
    c.hline(7, 11, 10, pnk[5])
    c.hline(7, 10, 11, red[3])
    c.px(12, 10, stl[6])  # needle tip
    c.px(13, 10, wht[6])

    # 3) Cyber-Calipers & Chrome Hemostat Forceps (x=16..20, y=7..11)
    c.vline(16, 7, 11, wht[6])
    c.vline(17, 7, 9, stl[3])
    c.px(17, 11, stl[5])
    c.vline(19, 7, 11, stl[6])
    c.px(20, 7, stl[4])
    c.px(20, 11, stl[4])

    # 4) Stainless Kidney Dish with Bio-Suture & Blood Swab (x=21..25, y=7..11)
    c.outline_rect(21, 7, 25, 11, kur[1])
    c.rect(22, 8, 24, 10, stl[5])
    c.px(22, 8, wht[6])
    c.px(23, 9, red[4])
    c.px(24, 9, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w02-rip-scan.png — 64x32 (4x2, Class A)
# 전신 MRI·사이버웨어 진단 링 스캐너
# ---------------------------------------------------------------------------
def make_rip_scan() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    kaw = R["kawara"]
    cw = R["coolwhite"]
    wht = R["white"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    yel = R["yellow"]
    grn = R["green"]

    out = kur[0]

    # Ground contact shadow across full scanner footprint
    c.shadow_base(4, 60, 28, 30, kur[0])

    # --- Rear/Right Gantry Ring Back Arch & Bore Interior (x=33..59, y=2..29) ---
    # Heavy sculpted 3/4 Sensor Ring Housing (x=33..60, y=2..29)
    c.chamfer_box(34, 2, 60, 29, cw[3], out)
    # Broad visible 3/4 TOP ARCH PLANE of the MRI Ring (x=35..59, y=3..8)
    shade_panel_h(c, 35, 3, 59, 8, cw, 3, 5)
    c.hline(36, 58, 3, wht[6])
    # Recessed teal cooling vents & amber calibration beacon on top arch
    c.rect(40, 4, 52, 6, tel[3])
    c.hline(41, 51, 4, gls[6])
    c.rect(54, 4, 56, 6, yel[4])
    c.px(54, 4, yel[5])

    # Front & Side Sculpted Ring Face (x=35..59, y=9..28)
    shade_panel_h(c, 35, 9, 59, 27, cw, 1, 4)
    c.hline(35, 59, 9, wht[6])  # crisp ridge separating top arch from front elevation
    # Teal clinical racing stripe wrapping ring housing
    c.hline(49, 59, 11, tel[4])
    c.hline(49, 59, 12, tel[2])

    # Side Diagnostic Telemetry Panel on right pillar of ring (x=51..58, y=14..23)
    c.outline_rect(51, 14, 58, 23, out)
    c.rect(52, 15, 57, 22, gls[0])
    c.hline(53, 56, 16, gls[6])
    c.hline(53, 55, 18, pnk[4])
    c.hline(53, 56, 20, grn[5])
    c.px(56, 21, yel[5])

    # Glowing Circular/Octagonal Sensor Bore Tunnel Opening (x=35..49, y=9..26)
    c.chamfer_box(35, 9, 49, 26, gls[0], out)
    # Concentric glowing cyan magnetic-resonance sensor ring inside bore
    c.chamfer_box(36, 10, 48, 25, kur[1], tel[4])
    c.hline(38, 46, 10, gls[6])
    c.vline(36, 12, 23, gls[6])
    c.vline(48, 12, 23, tel[3])
    # Deep dark bore interior with glowing scan emitter nodes
    c.rect(38, 12, 46, 24, kur[0])
    for ny in (13, 16, 19):
        c.px(39, ny, gls[6])
        c.px(45, ny, tel[4])
    c.px(42, 12, pnk[5])  # top-center laser reticle diode

    # --- Left Cantilevered Pedestal Support & Linear Drive Track (x=5..36, y=19..29) ---
    # Left heavy white-and-steel support pedestal (x=6..19, y=20..29)
    c.chamfer_box(6, 20, 19, 29, cw[2], out)
    shade_panel_h(c, 7, 21, 18, 26, cw, 2, 4)
    c.hline(8, 17, 27, kur[2])
    c.hline(8, 17, 28, stl[3])
    c.hline(9, 15, 23, tel[4])  # pedestal status strip
    c.px(16, 23, grn[5])

    # Linear Rail Beam connecting pedestal into gantry bore (x=19..43, y=20..25)
    c.outline_rect(19, 20, 43, 25, out)
    c.hline(20, 42, 21, stl[5])
    c.hline(20, 42, 22, kur[2])
    for lx in range(21, 41, 3):
        c.px(lx, 22, tel[5])  # magnetic linear-drive LEDs
    c.hline(20, 42, 23, cw[2])
    c.hline(20, 42, 24, kur[1])

    # --- Sliding 3/4 Horizontal Patient Scanner Bed (x=2..45, y=12..20) ---
    # White polymer bed cradle frame
    c.chamfer_box(2, 12, 45, 20, cw[4], out)
    c.hline(3, 44, 18, cw[5])  # front white bed trim
    c.hline(3, 44, 19, cw[2])

    # Padded Dark-Teal/Slate Ergonomic Mattress Top Plane (x=4..43, y=13..17)
    shade_panel_h(c, 4, 13, 43, 17, kaw, 2, 4)
    c.hline(4, 42, 13, kaw[5])

    # Molded Head Cradle Cushion on Left End (x=4..10, y=13..17)
    c.outline_rect(4, 13, 10, 17, kur[1])
    c.rect(5, 14, 9, 16, cw[5])
    c.px(5, 14, wht[6])
    c.rect(6, 14, 8, 16, tel[4])  # neural head-coil pad

    # Torso Immobilizer Calibration Strap across mid-bed (x=18..21, y=12..18)
    c.rect(18, 13, 21, 17, kur[2])
    c.vline(19, 13, 17, stl[5])
    c.px(20, 15, yel[5])  # quick-release buckle

    # Active Glowing Cyan Laser Scan Plane slicing across the bed at bore mouth (x=33..35)!
    c.vline(34, 11, 19, gls[6])
    c.vline(33, 13, 17, tel[4])
    c.vline(35, 13, 17, tel[5])

    # Overlap front-right lip of Gantry Ring (x=47..60) so the bed clearly slides *into* the bore!
    shade_panel_h(c, 49, 12, 50, 25, cw, 2, 4)
    c.vline(48, 11, 25, tel[3])
    c.vline(47, 12, 24, out)
    # Heavy rubberized floor feet under gantry ring (x=36..42 and x=51..58, y=28..29)
    c.outline_rect(36, 27, 43, 29, out)
    c.hline(37, 42, 28, stl[4])
    c.outline_rect(50, 27, 58, 29, out)
    c.hline(51, 57, 28, stl[3])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w02-rip-desk.png — 48x32 (3x2, Class A)
# 클리닉 의사 전자차트 진단 데스크
# ---------------------------------------------------------------------------
def make_rip_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    yel = R["yellow"]
    grn = R["green"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(3, 45, 29, 30, kur[0])

    # --- Front Elevation: Pedestal Drawers & Clinic Emblem Modesty Wall (x=3..44, y=19..29) ---
    c.chamfer_box(3, 18, 44, 29, cw[2], out)

    # Left Drawer Pedestal (x=4..14, y=20..28)
    c.outline_rect(4, 20, 14, 28, kur[1])
    shade_panel_h(c, 5, 21, 13, 27, cw, 2, 4)
    c.hline(5, 13, 24, kur[1])
    c.hline(7, 11, 22, kur[0])
    c.hline(7, 11, 26, kur[0])

    # Right Cyber-Server / Bio-Sample Cooler Pedestal (x=33..43, y=20..28)
    c.outline_rect(33, 20, 43, 28, kur[1])
    shade_panel_h(c, 34, 21, 42, 27, kur, 1, 3)
    for vy in (22, 24, 26):
        c.hline(35, 39, vy, kur[0])
    c.px(41, 22, tel[5])
    c.px(41, 24, pnk[4])
    c.px(41, 26, grn[5])

    # Center Modesty Panel with Glowing Cyan Medical Cross Insignia (x=15..32, y=20..28)
    shade_panel_h(c, 15, 20, 32, 27, til, 1, 3)
    c.hline(15, 32, 28, out)
    # Glowing clinical cross emblem in center (x=21..26, y=21..26)
    c.rect(23, 21, 24, 26, gls[6])
    c.rect(21, 23, 26, 24, gls[6])
    c.px(22, 22, tel[4])
    c.px(25, 22, tel[4])
    c.px(22, 25, tel[4])
    c.px(25, 25, tel[4])

    # --- Broad 3/4 Clinical Desktop Plane (x=2..45, y=10..19) ---
    c.chamfer_box(2, 10, 45, 19, cw[4], out)
    shade_panel_h(c, 3, 11, 44, 17, cw, 3, 5)
    c.hline(4, 43, 11, wht[6])  # crisp top-back bevel highlight
    # Front edge bevel with continuous glowing neon-cyan LED accent strip (y=18..19)
    c.hline(3, 44, 18, gls[6])
    c.hline(4, 43, 19, tel[3])

    # --- Desktop Prop 1 (Left): Doctor's Cyberdeck Keyboard & Stylus Pad (x=5..13, y=12..16) ---
    c.outline_rect(5, 12, 13, 16, kur[1])
    c.rect(6, 13, 12, 15, kur[2])
    for kx in range(6, 12, 2):
        c.px(kx, 13, tel[5])
        c.px(kx + 1, 14, stl[5])
    c.px(12, 15, pnk[4])

    # --- Desktop Prop 2 (Center): Translucent Holographic Anatomy Chart (x=15..29, y=1..16) ---
    # Holo-projector puck resting on desk (x=16..28, y=13..16)
    c.chamfer_box(16, 13, 28, 16, stl[4], out)
    c.hline(18, 26, 14, gls[6])
    c.hline(17, 27, 15, tel[4])

    # Floating Translucent Holo-Frame & Anatomy Wireframe above projector (x=15..29, y=1..13)
    # Crisp hologram frame corners & scan beams (100% binary alpha, glowing cyan/glass tones!)
    c.outline_rect(15, 2, 29, 12, tel[2])
    c.rect(16, 3, 28, 11, gls[1])
    # Corner holo-brackets in bright white-cyan
    for bx, by in ((15, 2), (29, 2), (15, 12), (29, 12)):
        c.px(bx, by, gls[6])
    c.hline(16, 18, 2, gls[6])
    c.hline(26, 28, 2, gls[6])

    # Glowing Wireframe Human Skull/Torso/Spine Silhouette inside hologram (x=18..25, y=3..11)
    # Head/skull (x=20..22, y=3..5)
    c.rect(20, 3, 22, 5, gls[6])
    c.px(21, 4, pnk[5])  # cyber-brain implant target node!
    # Shoulders & ribcage + central spine (x=18..24, y=6..10)
    c.hline(18, 24, 6, tel[5])
    c.vline(21, 6, 11, wht[6])  # glowing cyber-spine
    c.hline(19, 23, 8, gls[5])
    c.hline(19, 23, 10, tel[4])
    c.vline(18, 7, 9, tel[3])
    c.vline(24, 7, 9, tel[3])
    c.px(22, 7, pnk[5])  # cardiac cyberware node
    # Side holo diagnostic text bars (x=25..27)
    c.hline(25, 27, 4, yel[5])
    c.hline(25, 27, 6, gls[6])
    c.hline(25, 26, 8, pnk[4])
    c.hline(25, 27, 10, grn[5])

    # --- Desktop Prop 3 (Right): Color-Coded Pill/Stim Organizer & Scope (x=31..43, y=6..16) ---
    # Slanted Acrylic Pill & Ampoule Dispenser Rack (x=31..38, y=9..16)
    c.outline_rect(31, 9, 38, 16, out)
    c.rect(32, 10, 37, 15, cw[5])
    # Rows of bright pill compartments (pink, yellow, teal, green)
    c.hline(32, 33, 11, pnk[4])
    c.hline(34, 35, 11, yel[4])
    c.hline(36, 37, 11, tel[4])
    c.hline(32, 33, 13, grn[4])
    c.hline(34, 35, 13, pnk[5])
    c.hline(36, 37, 13, gls[6])
    c.hline(32, 37, 15, cw[2])

    # Articulated Desk Optical Scanner / Lamp on far right (x=39..43, y=6..16)
    c.outline_rect(39, 13, 43, 16, out)
    c.rect(40, 14, 42, 15, stl[5])
    c.vline(42, 7, 13, stl[5])
    c.vline(43, 7, 13, out)
    c.outline_rect(38, 6, 42, 9, out)
    c.hline(39, 41, 7, wht[6])
    c.hline(39, 41, 8, gls[6])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w02-rip-bed.png — 32x48 (2x3, Class A)
# 회복실 커튼 칸막이 환자 침대
# ---------------------------------------------------------------------------
def make_rip_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    til = R["tile"]
    tel = R["teal"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    yel = R["yellow"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(3, 29, 44, 46, kur[0])

    # --- Overhead Chrome Curtain Rail & Partially Drawn Privacy Curtain (x=2..23, y=2..26) ---
    # Overhead L-shaped chrome ceiling track (x=2..22, y=2..4)
    c.hline(3, 22, 2, out)
    c.hline(3, 22, 3, wht[6])
    c.hline(3, 22, 4, stl[3])
    c.vline(2, 3, 12, out)
    c.vline(3, 3, 12, stl[5])
    # Curtain rings along top rail
    for rx in range(4, 14, 2):
        c.px(rx, 3, kur[2])

    # Pleated Sterile Pale-Blue/Teal Privacy Curtain gathered on back-left (x=2..11, y=5..26)
    c.outline_rect(2, 5, 11, 26, kur[1])
    pleat_cols = [til[5], til[6], til[4], til[3], til[5], til[6], til[4], til[2]]
    for idx, px in enumerate(range(3, 11)):
        c.vline(px, 6, 25, pleat_cols[idx])
    # White sanitary gather tie-band cinching curtain at y=16..17
    c.hline(2, 11, 16, out)
    c.hline(3, 10, 17, wht[6])
    c.hline(2, 11, 18, til[2])

    # --- Overhead Wall/Frame Vitals Display above Headboard (x=13..24, y=4..11) ---
    c.outline_rect(13, 4, 24, 11, out)
    c.hline(14, 23, 5, cw[5])  # 3/4 top edge of display
    c.rect(14, 6, 23, 10, gls[0])
    # Green ECG & cyan SpO2 readout
    c.px(15, 8, grn[4])
    c.px(16, 7, grn[5])
    c.px(17, 9, grn[4])
    c.px(18, 6, wht[6])
    c.px(19, 8, grn[5])
    c.hline(20, 22, 7, gls[6])
    c.hline(20, 22, 9, pnk[4])

    # --- Right IV Drip Stand with Bio-Fluid & Blood/Stim Bags (x=24..30, y=5..43) ---
    # 4-prong wheeled IV base (x=24..30, y=40..44)
    c.hline(24, 29, 42, out)
    c.hline(25, 28, 41, stl[5])
    c.px(24, 43, kur[2])
    c.px(29, 43, kur[2])
    # Tall thin chrome IV mast pole (x=26..27, y=6..41)
    c.vline(26, 6, 41, wht[6])
    c.vline(27, 6, 41, out)
    c.hline(24, 29, 6, stl[6])  # top crossbar hooks
    # Left hanging IV bag: Glowing Cyan Bio-Saline (x=23..25, y=7..13)
    c.outline_rect(23, 7, 25, 13, kur[1])
    c.rect(24, 8, 24, 12, tel[4])
    c.px(24, 8, gls[6])
    # Right hanging IV bag: Pink/Crimson Stim-Plasma (x=28..30, y=7..13)
    c.outline_rect(28, 7, 30, 13, kur[1])
    c.rect(29, 8, 29, 12, pnk[4])
    c.px(29, 11, red[4])
    # Thin translucent IV line looping toward cot
    c.line(24, 14, 22, 22, gls[5])

    # --- White Cyber-Clinic Recovery Cot (x=5..24, y=12..45) ---
    # Sculpted White Polymer Headboard (x=6..23, y=12..17)
    c.chamfer_box(6, 12, 23, 17, cw[4], out)
    c.hline(7, 22, 13, wht[6])
    c.hline(8, 21, 15, tel[4])  # neural sync headboard strip

    # Distinct 3/4 Horizontal Mattress Surface (x=6..23, y=17..38)
    c.outline_rect(6, 17, 23, 39, out)
    # Crisp white upper sheet (y=18..25)
    shade_panel_h(c, 7, 18, 22, 25, cw, 4, 5)
    # Plump white ergonomic pillow with pale-cyan neural sensor strip (x=9..20, y=18..22)
    c.outline_rect(9, 18, 20, 22, cw[2])
    c.rect(10, 19, 19, 21, wht[6])
    c.hline(11, 18, 21, cw[4])
    c.px(10, 20, tel[4])
    c.px(19, 20, tel[4])

    # Folded Sterile Teal-Cyan Recovery Blanket across lower mattress (x=7..22, y=25..38)
    c.hline(7, 22, 25, wht[6])  # folded top sheet turnover cuff
    c.hline(7, 22, 26, cw[3])
    shade_panel_h(c, 7, 27, 22, 37, tel, 2, 4)
    c.hline(7, 21, 27, tel[5])  # top light on blanket
    # Subtle quilted thermal seams on blanket
    for qy in (30, 34):
        c.hline(8, 21, qy, tel[1])
        c.hline(8, 20, qy + 1, tel[4])

    # Chrome Side Safety Rails flanking mattress (x=5 and x=24, y=20..35)
    c.vline(5, 20, 35, out)
    c.vline(6, 21, 34, stl[6])
    c.vline(23, 21, 34, stl[4])
    c.vline(24, 20, 35, out)

    # Sculpted White Polymer Footboard & Front Elevation (x=6..23, y=38..44)
    c.chamfer_box(6, 38, 23, 44, cw[3], out)
    c.hline(7, 22, 39, wht[6])  # top rail of footboard
    shade_panel_h(c, 7, 40, 22, 42, cw, 2, 4)
    # Embedded patient chart tablet & glowing under-bed nightlight strip on footboard front
    c.rect(11, 40, 18, 42, kur[2])
    c.hline(12, 16, 41, gls[6])
    c.px(17, 41, yel[5])
    # Front caster feet under cot (y=44..45)
    c.rect(7, 44, 9, 45, kur[1])
    c.px(8, 44, stl[5])
    c.rect(20, 44, 22, 45, kur[1])
    c.px(21, 44, stl[4])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w02-rip-bio.png — 32x32 (2x2, Class A)
# 생물학적 폐기물 밀봉 소각 컨테이너
# ---------------------------------------------------------------------------
def make_rip_bio() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    tel = R["teal"]
    gls = R["glass"]

    out = kur[0]

    # Ground contact shadow
    c.shadow_base(4, 27, 28, 30, kur[0])

    # --- Armored Dark-Steel Incinerator Base Skirt (x=5..26, y=24..29) ---
    c.chamfer_box(5, 24, 26, 29, kur[2], out)
    shade_cylinder_x(c, 6, 25, 25, 28, kur, [3, 4, 3, 2, 2, 1, 1])
    # Thermal plasma-incinerator ember vents on left/right base
    for vx in (7, 9, 22, 24):
        c.px(vx, 26, org[4])
        c.px(vx, 27, red[3])

    # --- Main Sealed Biohazard Yellow-and-Red Cylindrical/Octagonal Body (x=5..26, y=11..25) ---
    c.outline_rect(5, 11, 26, 25, out)
    # Directional 3D shading in hazard yellow-amber across width (no pillow shading!)
    body_cols = [
        yel[3], yel[5], yel[5], yel[4], yel[4], yel[4], yel[4],
        yel[3], yel[3], yel[3], yel[3], yel[2], yel[2], yel[2],
        org[2], yel[1], yel[1], yel[2], yel[1], yel[0],
    ]
    for idx, x in enumerate(range(6, 26)):
        c.vline(x, 12, 24, body_cols[idx])

    # Bold Red Biohazard Warning Band across upper-mid body (y=12..13 and y=23..24)
    for x in range(6, 26):
        r_idx = 4 if x < 12 else (3 if x < 20 else 1)
        c.px(x, 12, red[r_idx])
        c.px(x, 24, red[r_idx])
    c.hline(6, 25, 13, kur[1])

    # Crisp Biohazard Trefoil Emblem on Front Panel (x=11..19, y=15..22)
    c.chamfer_box(11, 15, 19, 22, yel[5], kur[1])
    # Iconic 3-ring pixel biohazard symbol in dark ink + red core
    c.px(15, 16, out)
    c.px(14, 17, out)
    c.px(16, 17, out)
    c.px(15, 18, red[4])  # glowing red center
    c.px(13, 19, out)
    c.px(17, 19, out)
    c.px(12, 20, out)
    c.px(14, 20, out)
    c.px(16, 20, out)
    c.px(18, 20, out)
    c.px(13, 21, out)
    c.px(17, 21, out)

    # Vertical Plasma Temperature & Pressure Gauge on Right Front (x=21..24, y=15..22)
    c.outline_rect(21, 15, 24, 22, out)
    c.vline(22, 16, 17, tel[5])
    c.vline(23, 16, 17, gls[6])
    c.vline(22, 18, 19, yel[5])
    c.vline(23, 18, 19, org[4])
    c.vline(22, 20, 21, red[4])
    c.vline(23, 20, 21, pnk[5])

    # Side Heavy Clamp Latches (x=4..5 and x=26..27, y=11..16)
    c.outline_rect(4, 11, 6, 16, out)
    c.vline(5, 12, 15, stl[5])
    c.outline_rect(25, 11, 27, 16, out)
    c.vline(26, 12, 15, stl[3])

    # --- Distinct 3/4 Hermetic Clamshell Lid (x=5..26, y=3..11) ---
    c.chamfer_box(5, 3, 26, 11, kur[3], out)
    # Visible 3/4 Top Surface of Lid (x=6..25, y=4..9)
    shade_panel_h(c, 6, 4, 25, 8, kur, 2, 5)
    c.hline(7, 24, 4, stl[5])  # top-back highlight
    # Yellow hazard chevrons on left & right of top lid
    c.rect(7, 5, 10, 8, yel[4])
    c.hline(7, 10, 5, yel[5])
    c.rect(21, 5, 24, 8, yel[3])
    c.hline(21, 24, 5, yel[4])

    # Central Hermetic Magnetic Lock Housing with Glowing Cyan/Magenta Armed Seal (x=12..19, y=3..11)
    c.outline_rect(12, 3, 19, 11, out)
    c.rect(13, 4, 18, 8, stl[4])
    c.hline(13, 18, 4, wht[6])
    # Glowing lock bar protruding over front seam (y=8..10)
    c.rect(13, 9, 18, 10, gls[6])
    c.px(14, 9, wht[6])
    c.px(17, 9, pnk[5])  # armed lock indicator

    # --- Protruding Front Foot Pedal (x=12..19, y=26..30) ---
    c.outline_rect(12, 26, 19, 30, out)
    c.hline(13, 18, 27, wht[6])
    c.hline(13, 18, 28, yel[4])
    c.hline(13, 18, 29, stl[3])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w02-rip-mark.png — 48x32 (3x2, Class C, decal=true)
# 수술실 바닥 무균 구역 표시선(바닥)
# ---------------------------------------------------------------------------
def make_rip_mark() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — Flat walkable Class C floor decal (no drop shadow / no extrusion)
    til = R["tile"]
    pav = R["pavement"]
    tel = R["teal"]
    gls = R["glass"]
    yel = R["yellow"]
    cw = R["coolwhite"]

    key = til[0]  # low-contrast slate floor seam keyline (never pure black)

    # --- Chamfered Corner Caution & Sterile-Zone Brackets (4 corners of 48x32 footprint) ---
    # Top-Left bracket (x=2..11, y=2..9)
    c.outline_rect(2, 2, 11, 5, key)
    c.outline_rect(2, 2, 5, 9, key)
    for x in range(3, 11):
        c.px(x, 3, yel[4] if (x // 2) % 2 == 0 else pav[1])
        c.px(x, 4, yel[3] if (x // 2) % 2 == 0 else pav[0])
    for y in range(5, 9):
        c.px(3, y, yel[4] if (y // 2) % 2 == 0 else pav[1])
        c.px(4, y, yel[3] if (y // 2) % 2 == 0 else pav[0])

    # Top-Right bracket (x=36..45, y=2..9)
    c.outline_rect(36, 2, 45, 5, key)
    c.outline_rect(42, 2, 45, 9, key)
    for x in range(37, 45):
        c.px(x, 3, yel[4] if (x // 2) % 2 == 0 else pav[1])
        c.px(x, 4, yel[3] if (x // 2) % 2 == 0 else pav[0])
    for y in range(5, 9):
        c.px(43, y, yel[4] if (y // 2) % 2 == 0 else pav[1])
        c.px(44, y, yel[3] if (y // 2) % 2 == 0 else pav[0])

    # Bottom-Left bracket (x=2..11, y=22..29)
    c.outline_rect(2, 26, 11, 29, key)
    c.outline_rect(2, 22, 5, 29, key)
    for x in range(3, 11):
        c.px(x, 27, yel[4] if (x // 2) % 2 == 0 else pav[1])
        c.px(x, 28, yel[3] if (x // 2) % 2 == 0 else pav[0])
    for y in range(23, 27):
        c.px(3, y, yel[4] if (y // 2) % 2 == 0 else pav[1])
        c.px(4, y, yel[3] if (y // 2) % 2 == 0 else pav[0])

    # Bottom-Right bracket (x=36..45, y=22..29)
    c.outline_rect(36, 26, 45, 29, key)
    c.outline_rect(42, 22, 45, 29, key)
    for x in range(37, 45):
        c.px(x, 27, yel[4] if (x // 2) % 2 == 0 else pav[1])
        c.px(x, 28, yel[3] if (x // 2) % 2 == 0 else pav[0])
    for y in range(23, 27):
        c.px(43, y, yel[4] if (y // 2) % 2 == 0 else pav[1])
        c.px(44, y, yel[3] if (y // 2) % 2 == 0 else pav[0])

    # --- Luminous Cyan Dashed Sterile-Zone Perimeter Lines ---
    # Top & Bottom horizontal dashed cyan strips (x=13..34, y=2..4 and y=27..29)
    for seg_x in (13, 19, 25, 31):
        for y_top in (2, 27):
            c.outline_rect(seg_x, y_top, seg_x + 4, y_top + 2, key)
            c.hline(seg_x + 1, seg_x + 3, y_top + 1, gls[5] if seg_x in (19, 25) else tel[4])
    # Left & Right vertical dashed cyan strips (y=11..20, x=2..4 and x=43..45)
    for seg_y in (11, 17):
        for x_left in (2, 43):
            c.outline_rect(x_left, seg_y, x_left + 2, seg_y + 3, key)
            c.vline(x_left + 1, seg_y + 1, seg_y + 2, tel[4])

    # Subtle inner calibration alignment ticks pointing toward surgical center
    for tx in (16, 23, 24, 31):
        c.px(tx, 6, tel[3])
        c.px(tx, 25, tel[3])
    for ty in (15, 16):
        c.px(7, ty, tel[3])
        c.px(40, ty, tel[3])

    # --- Central Flat Glowing Cyan Clinical Cross & Sterile Reticle Emblem (x=15..32, y=8..23) ---
    # Octagonal flat floor medallion ring (x=15..32, y=8..23)
    c.hline(18, 29, 8, key)
    c.hline(18, 29, 9, tel[3])
    c.hline(18, 29, 22, tel[3])
    c.hline(18, 29, 23, key)
    c.vline(15, 11, 20, key)
    c.vline(16, 11, 20, tel[3])
    c.vline(31, 11, 20, tel[3])
    c.vline(32, 11, 20, key)
    # Diagonal chamfer links of medallion ring
    for dx, dy in ((16, 10), (17, 9), (30, 9), (31, 10), (16, 21), (17, 22), (30, 22), (31, 21)):
        c.px(dx, dy, tel[2])
    for dx, dy in ((16, 9), (17, 8), (30, 8), (31, 9), (16, 22), (17, 23), (30, 23), (31, 22)):
        c.px(dx, dy, key)

    # Recessed sterile dark-blue floor inlay inside medallion so the cyan cross reads crisply
    c.rect(18, 10, 29, 21, til[1])
    c.rect(17, 11, 30, 20, til[1])
    # Subtle inner floor grid lines
    c.hline(17, 30, 15, til[2])
    c.hline(17, 30, 16, til[2])

    # Glowing Cyan Clinical Cross Emblem (center x=19..28, y=11..20)
    # Outer teal halo of cross
    c.rect(22, 11, 25, 20, tel[3])
    c.rect(19, 14, 28, 17, tel[3])
    # Bright glowing cyan core of cross
    c.rect(23, 12, 24, 19, gls[6])
    c.rect(20, 15, 27, 16, gls[6])
    # Crisp coolwhite center intersection & alignment dots
    c.rect(23, 15, 24, 16, cw[5])
    for cx, cy in ((19, 11), (28, 11), (19, 20), (28, 20)):
        c.px(cx, cy, tel[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w02-rip-chair", 3, 3, "Class A", make_rip_chair),
    ("cp-w02-rip-tank", 2, 3, "Class A", make_rip_tank),
    ("cp-w02-rip-mon", 2, 2, "Class A", make_rip_mon),
    ("cp-w02-rip-cab", 3, 3, "Class A", make_rip_cab),
    ("cp-w02-rip-tray", 2, 2, "Class A", make_rip_tray),
    ("cp-w02-rip-scan", 4, 2, "Class A", make_rip_scan),
    ("cp-w02-rip-desk", 3, 2, "Class A", make_rip_desk),
    ("cp-w02-rip-bed", 2, 3, "Class A", make_rip_bed),
    ("cp-w02-rip-bio", 2, 2, "Class A", make_rip_bio),
    ("cp-w02-rip-mark", 3, 2, "Class C (decal)", make_rip_mark),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "CP02 Cyberpunk City Corp/Clinic/Netrunner - Batch cp02_b02 Ripperdoc Cyberware Clinic (4x QA + 1x | fable-city.json)",
        fill=(228, 236, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 32, 48, 255),
            outline=(62, 80, 112, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 46, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 58, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 144, 168, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 66, 255),
            outline=(84, 144, 168, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(238, 242, 242, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(146, 168, 184, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
