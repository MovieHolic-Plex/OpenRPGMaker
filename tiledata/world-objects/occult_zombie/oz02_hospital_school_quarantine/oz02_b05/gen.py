#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b05.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b05
Title: 비밀 바이오 연구소·감염체 배양실 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult BSL-4 secret biolab RPG top-down (distinct top plane + front face, eerie bio-green & crimson alert lighting)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w02-bio-tank — 48x64px (3x4, Class A)
# 깨진 강화유리 감염체 배양 대형 수조 — Cracked heavy-steel containment
# cylinder leaking glowing pale-green bio-fluid.
# ---------------------------------------------------------------------------
def make_bio_tank() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    wht = R["white"]
    grn = R["green"]
    tel = R["teal"]
    fol = R["foliage"]
    mid = R["midori"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    cha = R["cha"]

    # Grounded shadow under cylinder pedestal
    c.ellipse(23.0, 56.5, 17.5, 4.8, ink[0])
    c.ellipse(23.0, 56.5, 14.5, 3.6, kur[0])

    # Leaking glowing pale-green bio-fluid pool spreading forward-right (x=15..45, y=54..62)
    c.ellipse(31.5, 58.5, 13.0, 3.8, fol[0])
    c.ellipse(31.5, 58.5, 11.8, 3.0, grn[1])
    c.ellipse(30.5, 58.3, 9.5, 2.3, grn[3])
    c.ellipse(29.0, 58.0, 6.2, 1.5, grn[4])
    c.hline(26, 32, 58, grn[5])
    c.hline(28, 30, 58, mid[7])
    # Secondary fluid puddle splash on front-left (x=7..17, y=58..61)
    c.ellipse(12.0, 59.5, 4.5, 1.8, fol[0])
    c.ellipse(12.0, 59.5, 3.4, 1.1, grn[3])
    c.px(12, 59, grn[5])

    # --- Rear/Side Steel Umbilical Pipes & Floor Flanges (x=5..11, x=36..41) ---
    # Left dark feed pipe running from top manifold down to base
    c.rect(6, 13, 9, 52, ink[0])
    for y in range(14, 52):
        c.px(7, y, stl[4] if y % 8 != 0 else cha[6])
        c.px(8, y, stl[2] if y % 8 != 0 else cha[4])
    c.rect(5, 51, 10, 54, ink[0])
    c.hline(6, 9, 52, stl[4])
    c.hline(6, 9, 53, stl[2])

    # Right feed pipe with transparent green fluid sight-section
    c.rect(38, 13, 41, 51, ink[0])
    for y in range(14, 51):
        if 24 <= y <= 38:
            c.px(39, y, grn[4])
            c.px(40, y, tel[3])
        else:
            c.px(39, y, stl[3])
            c.px(40, y, stl[1])
    c.rect(37, 50, 42, 53, ink[0])
    c.hline(38, 41, 51, stl[3])

    # --- Heavy Cylindrical Steel Pedestal Base (x=9..37, y=45..58) ---
    # Lower bolted base skirt
    c.ellipse(23.0, 55.0, 14.2, 3.8, ink[0])
    c.rect(9, 47, 37, 55, ink[0])
    for y in range(48, 56):
        for x in range(10, 37):
            dx = x - 23.0
            if dx < -9:
                col = stl[2]
            elif dx < -4:
                col = stl[4]
            elif dx < 1:
                col = stl[5]
            elif dx < 6:
                col = stl[3]
            elif dx < 10:
                col = stl[2]
            else:
                col = stl[1]
            # Diagonal yellow/black hazard trim band at y=53..54
            if y in (53, 54) and 11 <= x <= 35:
                stripe = ((x + y) // 2) % 2 == 0
                col = (cha[7] if dx < 2 else cha[5]) if stripe else kur[1]
            c.px(x, y, col)
    # 3/4 Upper Steel Collar Rim of Pedestal (y=44..48)
    c.ellipse(23.0, 46.5, 14.0, 3.4, ink[0])
    c.ellipse(23.0, 46.5, 13.0, 2.6, stl[4])
    c.hline(14, 27, 45, stl[6])

    # Front Pedestal Digital Biomonitor & Emergency Readout Box (x=16..29, y=49..54)
    c.rect(16, 49, 29, 54, ink[0])
    c.rect(17, 50, 28, 53, kur[1])
    c.px(18, 51, red[5])  # blinking breach alarm LED
    c.px(19, 51, red[3])
    c.hline(21, 26, 51, grn[4])  # flatlined bio trace
    c.hline(21, 24, 52, red[4])

    # --- Reinforced Glass Containment Cylinder Body (x=11..35, y=13..46) ---
    # Outer vertical steel structural struts flanking the glass
    c.rect(11, 13, 35, 46, ink[0])

    # Upper drained chamber interior (y=14..26): dark misty glass & condensation
    for y in range(14, 27):
        for x in range(13, 34):
            dx = x - 23.0
            if dx < -7:
                col = tel[1]
            elif dx < -2:
                col = gls[2]
            elif dx < 4:
                col = tel[0]
            else:
                col = gls[0]
            c.px(x, y, col)

    # Lower half remaining glowing pale-green bio-fluid (y=27..45)
    # 3/4 elliptical meniscus surface of drained bio-fluid at y=27
    for y in range(27, 46):
        for x in range(13, 34):
            dx = x - 23.0
            if dx < -7:
                col = grn[2]
            elif dx < -2:
                col = grn[4]
            elif dx < 3:
                col = grn[3]
            elif dx < 7:
                col = tel[2]
            else:
                col = grn[1]
            if y >= 43:
                col = grn[2] if abs(dx) < 6 else grn[1]
            c.px(x, y, col)
    # Glowing elliptical fluid meniscus ring at y=27
    c.ellipse(23.0, 27.0, 10.2, 2.0, grn[4])
    c.ellipse(23.0, 27.0, 8.2, 1.3, grn[5])
    c.hline(17, 25, 26, mid[7])

    # --- Submerged Mutated Specimen Silhouette & Umbilical Tubes Inside Tank ---
    # Hanging dark umbilical cords from ceiling cap
    c.line(20, 14, 21, 24, fol[1])
    c.line(25, 14, 23, 25, red[1])
    c.line(22, 14, 22, 22, tel[2])
    # Curled infected bio-specimen torso/head slumped inside fluid (x=18..26, y=22..38)
    c.ellipse(21.5, 24.5, 3.2, 3.5, brk[1])  # bowed head emerging slightly at meniscus
    c.ellipse(21.2, 24.2, 2.2, 2.4, brk[3])
    c.px(20, 25, red[5])  # glowing infected eye!
    c.px(22, 25, red[4])
    # Submerged ribcage/torso tinted eerie green-crimson under fluid
    c.ellipse(21.5, 31.0, 4.2, 5.0, fol[1])
    c.ellipse(21.0, 30.5, 3.0, 3.8, tel[2])
    for ry in (29, 31, 33):
        c.hline(19, 23, ry, mid[5])  # pale submerged ribs
    c.line(19, 34, 17, 40, fol[1])
    c.line(23, 35, 24, 41, fol[1])

    # Rising bioluminescent oxygen/gas bubbles in fluid
    for bx, by, bcol in ((16, 40, grn[5]), (17, 35, mid[7]), (15, 30, wht[6]), (29, 41, grn[5]), (30, 37, tel[5])):
        c.px(bx, by, bcol)

    # Vertical left & right steel reinforcement ribs on glass cylinder (x=12, x=34)
    for y in range(14, 46):
        c.px(12, y, stl[4] if y % 6 != 0 else stl[6])
        c.px(34, y, stl[2] if y % 6 != 0 else stl[4])
    # Crisp vertical specular glass reflection bar on front-left (x=15, y=15..44)
    c.vline(15, 15, 44, gls[6])
    c.vline(16, 16, 25, gls[4])

    # --- Violent Jagged Breach Hole, Spiderweb Cracks & Pouring Bio-Fluid (cx=26, cy=33) ---
    # Dark jagged void where tempered glass burst outward
    c.ellipse(26.5, 32.5, 4.5, 4.8, ink[0])
    c.ellipse(26.5, 32.5, 3.3, 3.6, fol[0])
    # Jagged white/cyan shattered glass rim teeth around hole
    breach_rim = [
        (23, 29), (25, 28), (28, 28), (30, 30), (31, 33),
        (30, 36), (27, 37), (24, 36), (22, 33), (22, 31),
    ]
    for rx, ry in breach_rim:
        c.px(rx, ry, wht[6])
        c.px(rx + (1 if rx < 26 else -1), ry, gls[5])
    # Spiderweb fracture lines radiating across glass cylinder
    c.line(23, 29, 18, 21, gls[6])
    c.line(18, 21, 16, 17, gls[5])
    c.line(28, 28, 32, 20, wht[6])
    c.line(31, 33, 33, 36, gls[6])
    c.line(23, 35, 17, 41, gls[6])

    # Glowing pale-green bio-fluid waterfall pouring out of breach down pedestal onto floor!
    for y in range(34, 58):
        drift = (y - 34) // 5
        fx = 26 + drift
        c.px(fx - 1, y, grn[3])
        c.px(fx, y, grn[5])
        c.px(fx + 1, y, mid[7] if y % 3 == 0 else grn[4])
        if y >= 46:
            c.px(fx + 2, y, grn[2])

    # Shattered tempered glass shards lying in the glowing puddle on floor
    for gx, gy in ((21, 58), (22, 59), (34, 57), (35, 58), (39, 59), (14, 60)):
        c.px(gx, gy, wht[6])
        c.px(gx + 1, gy, gls[5])

    # --- Heavy 3/4 Top Steel Containment Dome & Red Strobe Alert Beacon (y=3..15) ---
    # Lower clamping collar of top cap (y=11..15)
    c.ellipse(23.0, 13.0, 13.5, 3.2, ink[0])
    c.ellipse(23.0, 13.0, 12.5, 2.4, stl[3])
    c.hline(14, 28, 14, stl[2])
    # Upper 3/4 steel dome plane (y=6..13)
    c.ellipse(23.0, 9.8, 12.8, 3.8, ink[0])
    c.ellipse(23.0, 9.8, 11.8, 3.0, ibu[5])
    c.ellipse(21.5, 9.0, 8.0, 1.9, stl[6])
    # Overhead pipe manifold arches connecting dome to left/right side pipes
    c.hline(7, 13, 12, ink[0])
    c.hline(8, 13, 11, stl[5])
    c.hline(33, 40, 12, ink[0])
    c.hline(33, 39, 11, stl[4])
    # Bolted inspection rivets around dome rim
    for rx in (14, 18, 23, 28, 32):
        c.px(rx, 11, kur[2])

    # Flashing Red Emergency Beacon on top of tank dome (x=21..25, y=3..8)
    c.rect(21, 6, 25, 8, ink[0])
    c.hline(22, 24, 7, stl[3])
    c.rect(21, 3, 25, 6, red[0])
    c.rect(22, 4, 24, 6, red[4])
    c.px(22, 4, wht[6])
    c.px(23, 4, pnk[5])
    # Crimson alert bounce light on top steel dome
    c.hline(19, 27, 8, red[3])
    c.px(20, 9, brk[4])
    c.px(26, 9, brk[4])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-bio-bench — 48x48px (3x3, Class A)
# 백신·혈청 배양 생물안전 작업대 — Illuminated glass-hooded BSL-4 laboratory
# workbench filled with red blood vials.
# ---------------------------------------------------------------------------
def make_bio_bench() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    til = R["tile"]
    gls = R["glass"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    grn = R["green"]
    tel = R["teal"]
    mid = R["midori"]
    cha = R["cha"]
    blu = R["blue"]

    # Grounded contact shadow beneath bench frame & cabinet
    c.ellipse(23.5, 43.5, 21.5, 3.2, ink[0])
    c.rect(4, 42, 43, 44, kur[0])

    # --- Under-Bench Steel Support Legs, Knee Well & Biohazard Waste Bin (y=28..44) ---
    # Dark knee-well recess shadow (x=6..28, y=29..41)
    c.rect(6, 29, 28, 34, ink[0])
    # Left Heavy Steel Frame Leg (x=4..7, y=28..44)
    c.rect(4, 28, 7, 44, ink[0])
    c.vline(5, 29, 43, stl[5])
    c.vline(6, 29, 43, stl[3])
    c.hline(4, 7, 44, kur[1])  # rubber leveling foot
    # Rear steel stretcher bar (x=8..28, y=36..38)
    c.rect(8, 36, 28, 38, ink[0])
    c.hline(8, 28, 37, stl[2])

    # Under-desk Red Biohazard Waste Pedal Bin tucked in knee well (x=11..20, y=33..43)
    c.rect(11, 33, 20, 43, ink[0])
    c.rect(12, 34, 19, 35, red[4])  # 3/4 lid
    c.hline(12, 18, 34, red[5])
    c.rect(12, 36, 19, 42, red[2])  # red bin front
    c.vline(13, 36, 42, red[3])
    # Yellow biohazard sticker on bin front
    c.rect(15, 38, 17, 40, cha[7])
    c.px(16, 39, red[1])
    c.hline(14, 17, 42, stl[4])     # foot pedal

    # Right Under-Counter Stainless Reagent Storage Locker (x=28..43, y=28..44)
    c.rect(28, 28, 43, 44, ink[0])
    c.rect(29, 29, 42, 43, cwh[2])
    c.vline(29, 29, 43, cwh[4])
    c.vline(35, 30, 42, stl[1])     # double door seam
    c.vline(34, 33, 36, stl[5])     # left door handle
    c.vline(37, 33, 36, stl[5])     # right door handle
    # Red/yellow biohazard diamond decal on right cabinet door
    c.rect(38, 38, 40, 40, cha[7])
    c.px(39, 39, red[3])

    # --- Main BSL-4 Biosafety Cabinet Hood Enclosure (x=3..44, y=4..29) ---
    c.rect(3, 4, 44, 29, ink[0])

    # 1) 3/4 Top HEPA Filter Plenum & Exhaust Blower Unit (x=4..43, y=5..11)
    c.rect(4, 5, 43, 11, cwh[4])
    c.hline(4, 43, 5, wht[6])
    c.vline(4, 5, 11, wht[6])
    c.hline(4, 43, 11, cwh[3])
    # Raised central HEPA exhaust blower housing on roof (x=16..31, y=3..9)
    c.rect(16, 3, 31, 9, ink[0])
    c.rect(17, 4, 30, 6, stl[5])
    c.hline(17, 30, 4, stl[6])
    c.rect(17, 7, 30, 8, stl[3])
    # Circular duct flange on HEPA unit
    c.ellipse(23.5, 5.0, 4.2, 1.5, ink[0])
    c.ellipse(23.5, 5.0, 3.2, 0.9, stl[2])
    # Left top power conduit box
    c.rect(7, 6, 11, 9, ink[0])
    c.rect(8, 7, 10, 8, stl[4])

    # 2) Upper Front Control Brow & Airflow Status Bar (x=4..43, y=12..15)
    c.rect(4, 12, 43, 15, cwh[3])
    c.hline(4, 43, 12, wht[5])
    # Dark digital airflow display bezel
    c.rect(13, 13, 34, 14, kur[0])
    c.hline(15, 22, 13, tel[4])     # cyan laminar flow gauge
    c.px(25, 13, grn[5])            # HEPA OK LED
    c.px(27, 13, red[4])            # BSL-4 BIO ALERT LED
    c.px(28, 13, red[5])
    # Biohazard badge on left brow
    c.rect(6, 13, 8, 14, cha[7])
    c.px(7, 13, red[2])

    # 3) Illuminated Sterile Interior Chamber & Worktop (x=6..41, y=16..26)
    # Side stainless frame pillars of hood (x=4..5, x=42..43)
    c.rect(4, 16, 5, 28, cwh[3])
    c.rect(42, 16, 43, 28, cwh[1])

    # Overhead UV/cool-white fluorescent lamp bar inside hood ceiling (y=16)
    c.hline(6, 41, 16, wht[6])
    c.hline(6, 41, 17, gls[6])

    # Back stainless interior baffle wall with airflow slots (y=18..21)
    c.rect(6, 18, 41, 21, til[5])
    for sx in range(8, 40, 5):
        c.hline(sx, sx + 2, 19, til[3])

    # 3/4 Interior Stainless Work Deck bathed in cool sterile & green/red vial light (y=22..26)
    c.rect(6, 22, 41, 26, gls[5])
    c.hline(6, 41, 22, gls[6])

    # --- Lab Equipment Inside BSL-4 Hood: Red Blood Vial Racks, Centrifuge & Vaccine Flask ---
    # Rack 1 & 2 (x=8..20, y=19..25): Two rows of glowing crimson blood/serum test vials!
    c.rect(8, 22, 20, 25, ink[0])
    c.rect(9, 23, 19, 24, blu[3])  # blue polypropylene test-tube rack
    for vx in (9, 11, 13, 15, 17, 19):
        c.px(vx, 19, wht[6])       # stopper cap
        c.px(vx, 20, pnk[4])       # glass neck glint
        c.px(vx, 21, red[4])       # bright arterial blood serum
        c.px(vx, 22, red[3])
        c.px(vx, 23, mapl[2])

    # Micro-centrifuge unit in center (x=22..28, y=19..25)
    c.rect(22, 19, 28, 25, ink[0])
    c.rect(23, 20, 27, 21, gls[4])  # translucent blue-tinted rotor lid
    c.px(24, 20, wht[6])
    c.rect(23, 22, 27, 24, cwh[4])  # white centrifuge body
    c.px(24, 23, grn[4])            # active spin LED
    c.px(26, 23, red[4])

    # Erlenmeyer flask bubbling with glowing pale-green vaccine/pathogen culture (x=30..35, y=18..25)
    c.rect(32, 18, 33, 20, gls[6])  # narrow flask neck
    c.line(31, 21, 30, 24, ink[0])
    c.line(34, 21, 35, 24, ink[0])
    c.hline(30, 35, 25, ink[0])
    c.rect(31, 22, 34, 24, grn[4])  # glowing green culture fluid
    c.hline(31, 33, 23, grn[5])
    c.px(32, 22, mid[7])            # bright culture glint
    c.px(32, 21, gls[6])

    # Micropipette stand & stainless tray on right (x=37..40, y=18..25)
    c.vline(38, 18, 25, stl[2])
    c.hline(37, 40, 19, blu[4])     # hanging micropipettes
    c.vline(37, 20, 22, wht[5])
    c.vline(40, 20, 22, wht[5])

    # --- Transparent Front Safety Glass Sash, Glove Ports & Front Intake Grille ---
    # Crisp diagonal specular glass reflection lines across lower sash (y=17..24)
    c.line(10, 17, 7, 20, wht[6])
    c.line(29, 17, 25, 21, wht[6])
    c.line(39, 18, 36, 21, gls[6])
    # Sash bottom steel handle bar at y=24
    c.hline(6, 41, 24, stl[5])
    # Two circular BSL-4 glove-port / arm-entry rings on glass sash (cx=14, cx=33, cy=22)
    for gx in (14, 33):
        c.frame(gx - 2, 20, gx + 1, 23, stl[3])
        c.px(gx - 2, 20, wht[6])

    # Front stainless perforated laminar intake grille along worktop lip (x=4..43, y=27..28)
    c.hline(4, 43, 27, stl[5])
    for x in range(5, 43):
        c.px(x, 28, ink[0] if x % 2 == 0 else stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-bio-srv — 32x48px (2x3, Class A)
# 연구 데이터 백업 비상전원 서버 캐비닛 — Armored dark server rack blinking
# crimson warning lights in an emergency blackout.
# ---------------------------------------------------------------------------
def make_bio_srv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    cha = R["cha"]
    grn = R["green"]
    tel = R["teal"]
    wht = R["white"]

    # Grounded contact shadow + subtle red LED floor reflection
    c.ellipse(15.5, 44.0, 12.8, 3.0, ink[0])
    c.hline(9, 20, 45, red[0])

    # Heavy armored power & fiber conduit cables snaking out right base (x=25..30, y=38..44)
    c.line(25, 39, 29, 42, ink[0])
    c.line(25, 40, 28, 43, kur[2])
    c.line(25, 42, 30, 44, ink[0])
    c.px(28, 42, red[3])  # red high-voltage emergency power cable

    # --- Main Armored Dark Server Rack Cabinet (x=4..26, y=5..44) ---
    c.rect(4, 5, 26, 44, ink[0])

    # Heavy leveling feet at bottom corners (y=43..44)
    c.rect(5, 43, 8, 45, ink[0])
    c.hline(6, 7, 44, stl[3])
    c.rect(22, 43, 25, 45, ink[0])
    c.hline(23, 24, 44, stl[2])

    # 1) 3/4 Top Armored Roof Plane (x=5..25, y=6..11)
    c.rect(5, 6, 25, 11, kur[3])
    c.hline(5, 25, 6, kur[5])
    c.vline(5, 6, 11, kur[5])
    c.hline(5, 25, 11, kur[4])
    # Top corner reinforced steel bumper plates
    for bx, by in ((5, 6), (24, 6), (5, 10), (24, 10)):
        c.rect(bx, by, bx + 1, by + 1, stl[5])
    # Circular top exhaust fan grille (cx=16.0, cy=8.5)
    c.ellipse(16.0, 8.5, 5.0, 1.8, kur[1])
    c.ellipse(16.0, 8.5, 3.8, 1.2, ink[0])
    for fx in (14, 16, 18):
        c.px(fx, 8, kur[4])
        c.px(fx, 9, kur[2])

    # Flashing Crimson Alert Strobe mounted on top-left corner (x=7..10, y=2..6)
    c.rect(7, 2, 10, 6, red[0])
    c.rect(8, 3, 9, 5, red[4])
    c.px(8, 3, wht[6])
    c.px(9, 4, pnk[5])
    # Red glow spilling onto top roof plane
    c.hline(6, 12, 6, red[3])
    c.hline(7, 11, 7, brk[3])

    # 2) Front Armored Rack Frame & Bolted Side Rails (x=5..25, y=12..43)
    c.rect(5, 12, 25, 43, kur[1])
    # Left & Right bolted armored side rails
    for y in range(12, 43):
        c.px(5, y, kur[3])
        c.px(6, y, kur[2] if y % 4 != 0 else stl[5])  # rack mounting bolts
        c.px(24, y, kur[2] if y % 4 != 0 else stl[4])
        c.px(25, y, kur[0])

    # Dark recessed interior rack bay (x=7..23, y=13..33)
    c.rect(7, 13, 23, 33, ink[0])

    # --- Blade Server Modules, RAID Storage & Crimson Error LEDs in Blackout ---
    # Unit 1 (y=13..16): Patch panel & network switch
    c.rect(8, 13, 22, 15, kur[2])
    for lx in (9, 11, 13, 15, 18, 20):
        c.px(lx, 14, red[5] if lx % 4 == 1 else red[3])
    c.px(16, 14, grn[4])  # single surviving backup link LED

    # Unit 2 (y=17..21): Primary Research Database LCD Console Module (CRITICAL ERROR)
    c.rect(8, 17, 22, 21, kur[1])
    c.hline(8, 22, 17, kur[3])
    # Glowing crimson diagnostic LCD screen (x=9..17, y=18..20)
    c.rect(9, 18, 17, 20, red[1])
    c.hline(10, 15, 19, red[5])
    c.px(16, 19, cha[7])
    c.px(19, 19, red[5])
    c.px(21, 19, pnk[5])

    # Unit 3 & 4 (y=22..29): 8-Bay Hot-Swap RAID Drive Arrays blinking crimson alerts
    for ry in (22, 26):
        c.rect(8, ry, 20, ry + 3, kur[2])
        for dx in range(9, 20, 3):
            c.vline(dx, ry + 1, ry + 2, ink[0])       # drive caddy slot
            c.px(dx + 1, ry + 1, red[5] if (dx + ry) % 2 == 1 else red[3])
            c.px(dx + 1, ry + 2, kur[3])
    # Hanging red & cyan fiber-optic patch cables down right cable channel (x=21..22, y=14..33)
    c.vline(21, 15, 32, red[3])
    c.vline(22, 18, 33, tel[2])

    # Unit 5 (y=30..33): Tape backup drive
    c.rect(8, 30, 20, 32, kur[1])
    c.hline(9, 14, 31, ink[0])
    c.px(16, 31, cha[7])
    c.px(18, 31, red[4])

    # Subtle diagonal smoked-glass front door reflection glint over server bay
    c.line(10, 15, 8, 19, ibu[5])
    c.line(18, 23, 14, 29, ibu[4])

    # 3) Bottom Emergency UPS Battery Backup Unit (x=7..23, y=34..42)
    # Yellow/black diagonal hazard divider strip at y=34
    for x in range(7, 24):
        c.px(x, 34, cha[7] if (x // 2) % 2 == 0 else kur[0])
    c.rect(7, 35, 23, 42, ibu[2])
    c.hline(7, 23, 35, ibu[4])
    # Emergency battery charge bar (low battery: 2 glowing red/amber cells left!)
    c.rect(8, 37, 15, 38, ink[0])
    c.px(9, 37, red[5])
    c.px(10, 37, cha[7])
    # Ventilation louvers on UPS front
    for ly in (40, 41):
        c.hline(8, 16, ly, ink[0])
    # Red emergency EPO breaker switch on right of UPS
    c.rect(18, 37, 21, 40, ink[0])
    c.rect(19, 38, 20, 39, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-bio-air — 48x48px (3x3, Class A)
# 밀폐 격리 구역 압력 밸브·경광등 문 — Thick steel bio-containment bulkhead
# door with red rotating alert beacon.
# ---------------------------------------------------------------------------
def make_bio_air() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    cha = R["cha"]
    grn = R["green"]
    tel = R["teal"]
    fol = R["foliage"]
    mid = R["midori"]
    wht = R["white"]

    # Grounded threshold contact shadow + red strobe floor bounce
    c.ellipse(23.5, 44.5, 21.5, 2.8, ink[0])
    c.rect(4, 43, 43, 45, kur[0])

    # --- Left Side Pneumatic Pressure Pipes & Gauge Manifold (x=1..5, y=13..42) ---
    c.rect(2, 13, 5, 42, ink[0])
    for y in range(14, 42):
        c.px(3, y, stl[5] if y % 7 != 0 else stl[2])
        c.px(4, y, stl[3] if y % 7 != 0 else stl[1])
    # Small round pressure dial & yellow shutoff valve on pipe (y=23..28)
    c.rect(1, 23, 4, 26, ink[0])
    c.rect(2, 24, 3, 25, wht[5])
    c.px(2, 24, red[4])
    c.hline(1, 4, 29, cha[7])

    # --- Main Armored BSL-4 Airlock Bulkhead Frame (x=5..43, y=6..44) ---
    c.rect(5, 6, 43, 44, ink[0])

    # 1) 3/4 Top Bulkhead Lintel Plane (x=6..42, y=7..11)
    c.rect(6, 7, 42, 11, con[3])
    c.hline(6, 42, 7, con[5])
    c.vline(6, 7, 11, con[5])
    c.hline(6, 42, 11, stl[5])
    # Heavy bolted steel expansion joints on top lintel
    for rx in (11, 18, 30, 37):
        c.vline(rx, 7, 10, stl[2])
        c.px(rx + 1, 8, stl[5])

    # Rotating Red Alert Beacon mounted center-top of bulkhead (x=21..27, y=2..8)
    c.rect(21, 6, 27, 8, ink[0])
    c.hline(22, 26, 7, stl[3])
    c.rect(21, 2, 27, 6, red[0])
    c.rect(22, 3, 26, 6, red[3])
    c.rect(23, 3, 25, 5, red[5])
    c.px(23, 4, wht[6])
    c.px(24, 4, pnk[5])
    # Crimson alert light spilled across top lintel & upper door brow!
    c.hline(16, 32, 8, brk[4])
    c.hline(19, 29, 9, red[3])
    c.hline(18, 30, 12, red[2])

    # 2) Heavy Steel Bulkhead Jambs & Hazard Threshold Sill (x=6..42, y=12..43)
    c.rect(6, 12, 42, 43, stl[2])
    # Left & Right chamfered armor pillars (x=6..10, x=38..42)
    c.rect(6, 12, 10, 40, stl[3])
    c.vline(6, 12, 40, stl[5])
    c.rect(38, 12, 42, 40, stl[2])
    c.vline(42, 12, 40, stl[1])

    # Yellow-and-black diagonal hazard chevrons along bottom airlock threshold sill (y=41..43)
    for y in range(41, 44):
        for x in range(6, 43):
            stripe = ((x + y) // 2) % 2 == 0
            c.px(x, y, cha[7] if stripe else kur[1])
    c.hline(6, 42, 40, ink[0])

    # Right Pillar Biometric Keycard Access Terminal (x=38..42, y=23..30)
    c.rect(38, 23, 42, 30, ink[0])
    c.rect(39, 24, 41, 29, kur[1])
    c.px(40, 25, red[5])  # LOCKDOWN RED LED
    c.hline(39, 41, 27, tel[3])  # keypad glow

    # 3) Recessed Thick Blast Containment Door Leaf (x=11..37, y=13..40)
    c.frame(11, 13, 37, 40, ink[0])
    c.rect(12, 14, 36, 39, ibu[3])
    c.hline(12, 36, 14, ibu[5])
    c.vline(12, 14, 39, ibu[4])
    c.vline(36, 14, 39, ibu[1])

    # 3 Heavy Hydraulic Compression Hinges / Locking Dogs on Left Seam (x=10..13)
    for hy in (16, 25, 34):
        c.rect(10, hy, 14, hy + 3, ink[0])
        c.rect(11, hy + 1, 13, hy + 2, stl[5])

    # Upper Reinforced Round Porthole Window glowing with eerie green Quarantine Gas! (cx=24.0, cy=20.5)
    c.ellipse(24.0, 20.5, 6.2, 4.8, ink[0])
    c.ellipse(24.0, 20.5, 5.2, 3.8, stl[4])   # bolted steel bezel
    c.ellipse(24.0, 20.5, 4.0, 2.8, fol[1])   # eerie green lab interior
    c.ellipse(23.5, 20.2, 2.8, 1.9, grn[3])
    c.hline(22, 24, 19, grn[5])
    # Smudged dark crimson bloody handprint pressed from INSIDE the porthole!
    c.rect(24, 20, 25, 21, red[1])
    c.px(24, 19, red[2])
    c.px(26, 20, red[2])
    c.px(25, 22, red[0])
    # Glass specular glint on porthole
    c.px(21, 19, wht[6])
    c.px(22, 19, mid[7])

    # Central 4-Spoke Steel Pressure Seal Handwheel Valve (cx=24.0, cy=31.5, r=4.6)
    # Cast shadow of wheel on door slab
    c.ellipse(24.5, 32.5, 4.5, 4.2, ibu[1])
    # Outer wheel ring
    c.ellipse_ring(24.0, 31.5, 4.6, 4.3, 2.6, 2.4, ink[0])
    c.ellipse_ring(24.0, 31.5, 4.0, 3.7, 2.8, 2.6, stl[5])
    c.px(22, 28, wht[6])
    c.px(23, 28, stl[6])
    # Cross spokes
    c.hline(20, 28, 31, stl[4])
    c.vline(24, 28, 35, stl[4])
    # Red center valve hub cap
    c.rect(23, 30, 25, 32, ink[0])
    c.px(24, 31, red[4])

    # Yellow Biohazard Warning Placard on lower-right of door leaf (x=30..34, y=33..37)
    c.rect(30, 33, 34, 37, ink[0])
    c.rect(31, 34, 33, 36, cha[7])
    c.px(32, 35, kur[0])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-bio-cage — 48x32px (3x2, Class A)
# 실험용 감염 동물 철제 사육 케이지 — Stacked stainless laboratory animal
# containment cages with one bent door open.
# ---------------------------------------------------------------------------
def make_bio_cage() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    strw = R["straw"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    cha = R["cha"]

    # Grounded contact shadow beneath wheeled cage rack
    c.ellipse(22.5, 28.0, 19.5, 2.8, ink[0])

    # Spilled bedding & dark crimson blood trail leading out of lower-right breached cage! (x=27..43, y=27..30)
    c.ellipse(34.5, 28.5, 6.5, 1.8, red[0])
    c.hline(31, 37, 28, red[2])
    c.px(33, 29, red[3])
    c.px(39, 29, red[2])
    c.px(42, 30, red[1])
    for sx, sy in ((29, 29), (36, 30), (38, 28)):
        c.px(sx, sy, strw[4])

    # Caster wheels at bottom corners of rack (x=5..7, x=38..40, y=27..29)
    for wx in (5, 22, 38):
        c.rect(wx, 27, wx + 2, 29, ink[0])
        c.px(wx + 1, 28, kur[3])

    # --- Main 2x2 Stacked Stainless Animal Containment Rack (x=4..41, y=3..27) ---
    c.rect(4, 3, 41, 27, ink[0])

    # 1) 3/4 Top Stainless Sheet Plane (x=5..40, y=4..7)
    c.rect(5, 4, 40, 7, stl[5])
    c.hline(5, 40, 4, wht[6])
    c.vline(5, 4, 7, wht[6])
    c.hline(5, 40, 7, stl[6])

    # Lab specimen clipboard & red bio-log folder resting on top-left of rack (x=8..16, y=3..6)
    c.rect(8, 3, 16, 6, ink[0])
    c.rect(9, 4, 15, 5, wht[5])
    c.px(10, 4, red[3])
    c.hline(12, 14, 5, stl[2])
    # Small feed jar on top-right (x=32..35, y=2..5)
    c.rect(32, 2, 35, 5, ink[0])
    c.hline(33, 34, 2, red[3])
    c.rect(33, 3, 34, 4, strw[4])

    # Structural stainless outer frame & mid dividers (y=8..26)
    c.rect(5, 8, 40, 26, stl[4])
    c.vline(22, 8, 26, stl[5])   # center vertical post
    c.vline(23, 8, 26, stl[2])
    c.hline(5, 40, 17, stl[5])   # mid horizontal shelf divider

    # Helper for the 3 intact locked cages: Upper-Left, Upper-Right, Lower-Left
    intact_cages = [
        (6, 9, 21, 16, True, 12),    # Upper-Left: infected albino rat with glowing red eyes
        (24, 9, 39, 16, False, 30),  # Upper-Right: shadowed huddled specimen
        (6, 18, 21, 25, True, 15),   # Lower-Left: agitated specimen gripping bars
    ]
    for x0, y0, x1, y1, has_rat, rat_x in intact_cages:
        # Dark cage interior cavity
        c.rect(x0, y0, x1, y1 - 1, ink[0])
        # Wood-shaving bedding floor layer
        c.hline(x0 + 1, x1 - 1, y1 - 2, strw[2])
        for bx in range(x0 + 1, x1, 3):
            c.px(bx, y1 - 2, strw[4])
        # Pull-out stainless waste pan tray at bottom row y1
        c.hline(x0, x1, y1, stl[3])
        c.px(x0 + 7, y1, stl[5])

        # Infected lab specimen silhouette & glowing crimson eyes inside dark cage
        if has_rat:
            c.ellipse(rat_x, y1 - 3.2, 2.8, 1.8, cwh[3])
            c.px(rat_x - 1, y1 - 3, pnk[4])
            c.px(rat_x + 1, y1 - 3, red[5])  # glowing infected eye
            c.px(rat_x + 2, y1 - 3, red[4])
        else:
            c.ellipse(rat_x, y1 - 3.0, 2.5, 1.6, kur[2])
            c.px(rat_x - 1, y1 - 3, red[5])
            c.px(rat_x + 1, y1 - 3, red[5])

        # Fine vertical stainless wire mesh bars across front
        for wx in range(x0 + 1, x1, 2):
            for wy in range(y0, y1):
                c.px(wx, wy, stl[5] if wy == y0 + 1 else stl[3])
        # Horizontal crossbar wire
        c.hline(x0, x1, y0 + 3, stl[4])

        # Inverted blue-tinted water dripper bottle clipped to front-left of each cage
        c.rect(x0 + 1, y0 + 1, x0 + 2, y0 + 4, gls[5])
        c.px(x0 + 1, y0 + 1, wht[6])
        c.px(x0 + 1, y0 + 5, blu[3])
        # Red hazard specimen ID card clipped to right side
        c.rect(x1 - 3, y0 + 1, x1 - 2, y0 + 3, red[4])
        c.px(x1 - 3, y0 + 1, wht[5])

    # --- 4th Compartment: Lower-Right VIOLENTLY BREACHED CAGE (x=24..39, y=18..25) ---
    c.rect(24, 18, 39, 24, ink[0])
    # Torn bloody bedding & dark crimson splatter inside empty breached cage!
    c.hline(25, 38, 24, strw[1])
    c.rect(28, 21, 34, 24, red[0])
    c.hline(29, 33, 23, red[2])
    c.px(31, 22, red[3])
    c.px(35, 24, strw[3])
    # Pull-out waste tray skewed slightly with blood drip
    c.hline(24, 39, 25, stl[2])
    c.hline(31, 35, 25, red[2])
    c.px(33, 26, red[3])

    # Left stub of broken/bent bars still attached (x=25..27)
    c.vline(25, 18, 24, stl[3])
    c.line(27, 18, 28, 23, stl[4])  # bent bar

    # Violently Bent Stainless Wire Cage Door Swinging Outward-Right in 3/4! (x=38..46, y=17..27)
    # Outer bent wire door frame angling forward-right
    c.line(39, 18, 45, 20, ink[0])
    c.line(46, 20, 46, 27, ink[0])
    c.line(39, 25, 45, 27, ink[0])
    c.line(39, 19, 45, 21, stl[6])  # top bent door rail
    c.line(39, 24, 45, 26, stl[4])  # bottom bent door rail
    c.vline(45, 21, 26, stl[5])     # outer swung latch edge
    # Mangled vertical mesh bars on swung-open door + blood smear on broken latch
    for dx, dy0, dy1 in ((41, 20, 25), (43, 20, 26)):
        c.vline(dx, dy0, dy1, stl[3])
    c.px(44, 23, red[4])
    c.px(45, 24, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-bio-freez — 32x48px (2x3, Class A)
# 영하 80도 바이러스 샘플 초저온 냉동고 — Frost-rimmed white upright
# bio-freezer labeled with red hazard stickers.
# ---------------------------------------------------------------------------
def make_bio_freez() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    cha = R["cha"]
    blu = R["blue"]

    # Grounded contact shadow + cold mist/frost condensation pooling at floor
    c.ellipse(15.5, 44.0, 12.5, 3.0, ink[0])
    c.ellipse(15.5, 45.0, 9.0, 1.5, gls[4])
    c.hline(12, 19, 45, gls[6])

    # --- Main Upright -80C Ultra-Low Temperature Bio-Freezer (x=5..26, y=4..44) ---
    c.rect(5, 4, 26, 44, ink[0])

    # Bottom heavy caster wheels (y=43..44)
    c.rect(6, 43, 8, 45, ink[0])
    c.px(7, 44, stl[3])
    c.rect(23, 43, 25, 45, ink[0])
    c.px(24, 44, stl[2])

    # 1) 3/4 Top Enamel Plane & Rear Condenser Grille (x=6..25, y=5..10)
    c.rect(6, 5, 25, 10, cwh[4])
    c.hline(6, 25, 5, wht[6])
    c.vline(6, 5, 10, wht[6])
    c.hline(6, 25, 10, wht[5])
    # Top rear heat-exchange louver strip
    for gx in range(8, 24, 2):
        c.px(gx, 6, stl[2])
        c.px(gx, 7, cwh[2])
    # Rime frost creeping over top-front edge
    c.hline(19, 25, 9, gls[5])
    c.hline(21, 24, 10, gls[6])

    # 2) Upper Digital Cryo-Controller Brow (x=6..25, y=11..15)
    c.rect(6, 11, 25, 15, til[1])
    c.hline(6, 25, 11, til[3])
    # Recessed black LED readout window showing crisp cyan `-80` + red alarm LED
    c.rect(8, 12, 19, 14, ink[0])
    c.px(9, 13, tel[4])             # minus sign
    c.rect(11, 12, 12, 14, gls[6])  # '8'
    c.rect(14, 12, 15, 14, gls[6])  # '0'
    c.px(17, 12, tel[5])            # °C dot
    # Flashing crimson cryo-breach alarm indicator on right of brow
    c.rect(21, 12, 23, 14, red[0])
    c.px(22, 13, red[5])
    c.px(23, 13, red[3])

    # 3) Thick Insulated Freezer Door Encrusted with Frost Rim (x=6..25, y=16..38)
    c.rect(6, 16, 25, 38, wht[4])
    c.vline(7, 17, 37, wht[6])      # clean glossy white left highlight
    c.vline(24, 17, 37, cwh[2])     # right door edge shade
    c.hline(7, 24, 27, cwh[3])      # subtle dual-compartment inner gasket ridge

    # Thick crusty pale-cyan frost & icicle buildup around outer gasket seams!
    # Top door seam frost & hanging tiny icicles (y=16..19)
    for fx in range(6, 26):
        if fx % 2 == 0 or fx >= 18:
            c.px(fx, 16, gls[6] if fx % 3 == 0 else gls[5])
        if fx in (8, 14, 20, 23, 24):
            c.px(fx, 17, gls[5])
        if fx in (20, 24):
            c.px(fx, 18, wht[6])
    # Right gasket latch-side heavy frost crust (x=23..25, y=18..37)
    for fy in range(18, 38):
        if fy % 2 == 0:
            c.px(25, fy, gls[5])
            c.px(24, fy, gls[6])
        elif fy % 3 == 0:
            c.px(23, fy, gls[5])
    # Left & bottom frost patches
    for fy in (19, 22, 31, 34, 36):
        c.px(6, fy, gls[5])
        c.px(7, fy, gls[6])
    for fx in range(7, 25):
        if fx % 2 == 1 or fx <= 11:
            c.px(fx, 38, gls[5])
            if fx % 3 == 1:
                c.px(fx, 37, gls[6])

    # Heavy Cam-Action Cryo-Door Latch Handle protruding on right (x=22..28, y=23..29)
    c.rect(22, 23, 28, 29, ink[0])
    c.rect(23, 24, 25, 28, stl[5])
    c.vline(23, 24, 28, wht[6])
    c.rect(26, 25, 27, 27, blu[3])  # insulated blue lever grip
    c.px(26, 25, blu[5])

    # Prominent Red & Yellow Biohazard Warning Stickers on White Freezer Door
    # Upper Biohazard Diamond Placard (x=10..17, y=19..25)
    c.rect(10, 19, 17, 25, ink[0])
    c.rect(11, 20, 16, 22, red[3])  # red BIOHAZARD header
    c.hline(12, 15, 20, red[4])
    c.rect(11, 23, 16, 24, cha[7])  # yellow biohazard symbol band
    c.px(13, 23, ink[0])
    c.px(14, 24, ink[0])

    # Lower Red `LEVEL-4 VIRUS` Sticker & Cryo Barcode Label (x=10..18, y=29..34)
    c.rect(10, 29, 18, 31, red[3])
    c.hline(11, 16, 30, wht[6])
    c.rect(10, 33, 16, 35, cwh[5])
    for bx in (11, 13, 15):
        c.vline(bx, 33, 34, ink[1])

    # 4) Bottom Compressor Kickplate & Ventilation Louvers (x=6..25, y=39..43)
    c.rect(6, 39, 25, 43, cwh[2])
    c.hline(6, 25, 39, stl[3])
    for ly in (40, 42):
        c.hline(8, 20, ly, stl[1])
    c.px(22, 41, grn[4])  # compressor power LED

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-bio-mon — 48x32px (3x2, Class A)
# 바이러스 변이 구조 분석 대형 모니터 — Lab console displaying glowing
# red-and-green helix mutation graphs.
# ---------------------------------------------------------------------------
def make_bio_mon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    wht = R["white"]
    grn = R["green"]
    tel = R["teal"]
    mid = R["midori"]
    red = R["red"]
    pnk = R["pink"]
    cha = R["cha"]

    # Grounded contact shadow under console desk legs
    c.ellipse(23.5, 28.0, 21.5, 2.8, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # --- Console Desk Support Legs & Hanging Under-Desk Data Cables (y=23..29) ---
    # Left & Right heavy steel console legs
    for lx in (4, 40):
        c.rect(lx, 23, lx + 3, 29, ink[0])
        c.vline(lx + 1, 24, 28, stl[4])
        c.vline(lx + 2, 24, 28, stl[2])
    # Under-desk recessed dark cable tray & CPU tower box (x=8..39, y=24..28)
    c.rect(8, 24, 39, 27, kur[1])
    c.rect(31, 24, 38, 28, ink[0])
    c.rect(32, 25, 37, 27, kur[2])
    c.px(33, 26, red[5])  # workstation activity LED
    c.px(35, 26, grn[4])
    # Drooping power cable loop under left side
    c.line(12, 25, 15, 28, kur[2])
    c.line(15, 28, 19, 26, kur[3])

    # --- 3/4 Angled Laboratory Control Console Desk Surface (x=2..45, y=18..24) ---
    c.rect(2, 18, 45, 24, ink[0])
    # Top slanted control surface (x=3..44, y=19..22)
    c.rect(3, 19, 44, 22, cwh[3])
    c.hline(3, 44, 19, cwh[5])
    # Eerie green & crimson monitor glow cast onto desk surface!
    c.hline(8, 22, 19, tel[4])
    c.hline(25, 39, 19, pnk[4])
    # Front steel desk bevel edge (y=23) with yellow/black hazard trim on left
    c.hline(3, 44, 23, stl[3])
    for hx in range(4, 12):
        c.px(hx, 23, cha[7] if hx % 2 == 0 else kur[1])

    # Console Peripherals on 3/4 Desk:
    # 1) Left Red Emergency Bio-Lockdown Push-Button in yellow collar (x=6..9, y=20..21)
    c.rect(6, 20, 9, 21, cha[7])
    c.rect(7, 20, 8, 21, red[4])
    # 2) Center Backlit Mechanical Lab Keyboard (x=14..29, y=20..22)
    c.rect(14, 20, 29, 22, ink[0])
    for kx in range(15, 29):
        c.px(kx, 21, tel[4] if kx % 2 == 0 else kur[3])
    # 3) Right Laser Blood-Sample Scanner Pad & Mouse (x=33..41, y=20..22)
    c.rect(33, 20, 35, 21, kur[2])
    c.px(34, 20, red[4])
    c.rect(37, 20, 41, 22, ink[0])
    c.rect(38, 20, 40, 21, red[4])  # glowing red vial scan pad

    # Monitor Dual Steel Support Pedestal Arms (y=16..19)
    c.rect(14, 16, 17, 19, ink[0])
    c.rect(15, 17, 16, 18, stl[4])
    c.rect(30, 16, 33, 19, ink[0])
    c.rect(31, 17, 32, 18, stl[4])

    # --- Wide Ultrawide Curved BSL-4 Virus Mutation Analysis Display (x=4..43, y=2..17) ---
    c.rect(4, 2, 43, 17, ink[0])
    # 3/4 Top Bezel Edge of Monitor Housing (x=5..42, y=3..4)
    c.hline(5, 42, 3, ibu[5])
    c.hline(5, 42, 4, kur[2])
    # Outer metallic side/bottom monitor bezel
    c.vline(5, 4, 16, kur[3])
    c.vline(42, 4, 16, kur[2])
    c.hline(5, 42, 16, kur[2])
    c.px(40, 16, grn[5])  # monitor power LED

    # Dark OLED Bio-Analysis Screen Canvas (x=6..41, y=5..15)
    c.rect(6, 5, 41, 15, tel[0])
    # Subtle dark analysis grid lines
    for gx in range(10, 40, 6):
        c.vline(gx, 5, 15, ink[0])
    c.hline(6, 41, 10, ink[0])

    # --- Left Pane (x=7..25, y=5..15): Glowing Double-Helix DNA/RNA Virus Mutating Green -> Red! ---
    # Strand A & Strand B sinusoidal double-helix across x=8..24
    helix_a = [
        (8, 8), (9, 7), (10, 7), (11, 8), (12, 10), (13, 12), (14, 13), (15, 13),
        (16, 12), (17, 10), (18, 8), (19, 7), (20, 7), (21, 8), (22, 10), (23, 12), (24, 13),
    ]
    helix_b = [
        (8, 12), (9, 13), (10, 13), (11, 12), (12, 10), (13, 8), (14, 7), (15, 7),
        (16, 8), (17, 10), (18, 12), (19, 13), (20, 13), (21, 12), (22, 10), (23, 8), (24, 7),
    ]
    # Vertical base-pair rungs connecting the two strands
    for rx in (9, 10, 14, 15, 19, 20, 23):
        ya = next(y for x, y in helix_a if x == rx)
        yb = next(y for x, y in helix_b if x == rx)
        rung_col = grn[3] if rx < 16 else red[3]
        c.vline(rx, ya, yb, rung_col)

    # Render Helix B (back strand) then Helix A (front bright strand)
    for x, y in helix_b:
        c.px(x, y, grn[4] if x < 16 else red[4])
    for x, y in helix_a:
        if x < 15:
            c.px(x, y, mid[7] if y in (7, 13) else grn[5])
        elif x <= 17:
            c.px(x, y, cha[7])  # active mutation crossover hotspot!
        else:
            c.px(x, y, pnk[5] if y in (7, 13) else red[5])

    # Vertical pane divider at x=26
    c.vline(26, 5, 15, tel[2])

    # --- Right Pane (x=27..40, y=5..15): Red Alert Banner & Exponential Mutation Spike Graph ---
    # Flashing crimson `MUTATION ALERT` header box (x=28..39, y=6..8)
    c.rect(28, 6, 39, 8, red[3])
    c.hline(29, 38, 7, wht[6])
    c.px(31, 7, red[3])
    c.px(35, 7, red[3])

    # Exponential viral load waveform rising from green baseline into violent crimson peak (y=9..14)
    wave_pts = [
        (28, 14, grn[4]), (29, 14, grn[4]), (30, 13, grn[5]), (31, 14, grn[4]),
        (32, 12, cha[7]), (33, 13, cha[7]), (34, 10, red[4]), (35, 12, red[4]),
        (36, 9, red[5]), (37, 11, red[4]), (38, 9, pnk[5]), (39, 10, red[5]),
    ]
    for wx, wy, wcol in wave_pts:
        c.vline(wx, wy, 14, red[1] if wx >= 34 else grn[1])
        c.px(wx, wy, wcol)

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-bio-show — 32x48px (2x3, Class A)
# 긴급 오염 세척 비상 샤워 부스 — Yellow-pipe industrial emergency eye-wash
# and decontamination shower stand.
# ---------------------------------------------------------------------------
def make_bio_show() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    grn = R["green"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]

    # Grounded contact shadow + wet decon drain puddle at base (y=40..46)
    c.ellipse(16.5, 43.5, 11.5, 3.2, ink[0])
    # Wet circular decon drain puddle on right-front floor
    c.ellipse(19.5, 44.0, 7.5, 2.2, tel[1])
    c.ellipse(19.5, 44.0, 5.5, 1.5, tel[3])
    c.hline(18, 21, 44, gls[6])

    # Circular bolted yellow floor mounting flange (cx=14.5, cy=42.5)
    c.ellipse(14.5, 42.5, 5.2, 2.2, ink[0])
    c.ellipse(14.5, 42.5, 4.2, 1.5, cha[6])
    c.px(12, 42, stl[5])
    c.px(17, 42, stl[5])

    # --- Main Vertical Safety-Yellow Galvanized Standpipe (x=13..16, y=5..42) ---
    c.rect(13, 5, 16, 42, ink[0])
    for y in range(6, 42):
        if y in (16, 30, 37):  # heavy pipe coupling collars
            c.hline(12, 17, y, ink[0])
            c.px(13, y, cha[7])
            c.px(14, y, cha[6])
            c.px(15, y, cha[4])
            c.px(16, y, ink[0])
        else:
            c.px(14, y, cha[7])  # bright yellow highlight
            c.px(15, y, cha[5])  # yellow cylinder shade

    # --- Green & White `EMERGENCY DECON SHOWER` Safety Sign on Upper Pipe (x=4..12, y=13..19) ---
    c.rect(4, 13, 12, 19, ink[0])
    c.rect(5, 14, 11, 18, grn[3])
    c.hline(5, 11, 14, grn[4])
    # Crisp white first-aid cross / shower icon on sign
    c.hline(7, 9, 16, wht[6])
    c.vline(8, 15, 17, wht[6])

    # --- Overhead Gooseneck Pipe Arch & Yellow Conical Deluge Shower Bell (x=14..26, y=3..13) ---
    # Top horizontal/arched yellow pipe arm extending right (x=14..22, y=3..6)
    c.rect(14, 3, 22, 6, ink[0])
    c.hline(15, 21, 4, cha[7])
    c.hline(15, 21, 5, cha[5])
    c.rect(20, 5, 23, 8, ink[0])
    c.px(21, 6, cha[7])
    c.px(22, 6, cha[5])

    # Wide 3/4 Conical Safety-Yellow Deluge Shower Hood (cx=21.5, cy=10.0, rx=5.5, ry=2.8)
    # Flared cone top
    c.line(20, 7, 16, 10, ink[0])
    c.line(23, 7, 27, 10, ink[0])
    c.line(20, 8, 17, 10, cha[7])
    c.line(21, 8, 21, 10, cha[6])
    c.line(22, 8, 25, 10, cha[5])
    c.rect(18, 8, 24, 10, cha[6])
    c.hline(18, 21, 8, cha[7])
    # 3/4 Elliptical underside rim & perforated spray diffuser plate
    c.ellipse(21.5, 11.0, 5.8, 2.4, ink[0])
    c.ellipse(21.5, 10.8, 4.8, 1.7, cha[6])
    c.ellipse(21.5, 11.2, 3.8, 1.2, stl[2])
    for sx in (19, 21, 23):
        c.px(sx, 11, stl[5])
    # Dripping water droplets beneath deluge head!
    c.px(21, 14, gls[6])
    c.px(23, 17, gls[5])

    # --- Hanging Stainless Pull-Rod & Triangular Emergency Pull Handle (x=9..12, y=6..21) ---
    # Top valve lever arm linking pipe to pull rod (x=10..17, y=6..8)
    c.hline(10, 17, 7, ink[0])
    c.hline(10, 16, 6, stl[5])
    # Vertical stainless rod & triangle pull grip (x=9..12, y=7..22)
    c.vline(10, 7, 18, stl[5])
    c.vline(11, 7, 18, ink[0])
    # Triangle handle
    c.line(10, 18, 8, 21, ink[0])
    c.line(11, 18, 13, 21, ink[0])
    c.hline(8, 13, 22, ink[0])
    c.hline(9, 12, 21, stl[6])
    c.px(9, 20, stl[5])
    c.px(12, 20, stl[4])

    # --- Mid-Height 3/4 Round Yellow Eye-Wash Basin, Spray Nozzles & Push Paddle (y=23..35) ---
    # Drain P-trap pipe beneath basin connecting back to standpipe (x=16..22, y=30..35)
    c.rect(20, 30, 23, 35, ink[0])
    c.vline(21, 30, 34, stl[4])
    c.vline(22, 30, 34, stl[2])
    c.rect(16, 33, 22, 35, ink[0])
    c.hline(16, 21, 34, stl[4])

    # Round 3/4 Safety-Yellow Eye-Wash Bowl (cx=21.5, cy=27.0, rx=6.5, ry=3.6)
    c.ellipse(21.5, 28.0, 6.5, 3.6, ink[0])
    c.ellipse(21.5, 28.2, 5.5, 2.7, cha[5])  # lower bowl exterior curve
    c.hline(17, 22, 29, cha[6])
    # Upper 3/4 basin rim & recessed dark bowl interior
    c.ellipse(21.5, 26.2, 6.5, 3.0, ink[0])
    c.ellipse(21.5, 26.2, 5.5, 2.2, cha[7])
    c.ellipse(21.5, 26.4, 4.3, 1.5, cha[3])
    c.hline(19, 24, 27, ink[0])

    # Twin aerated eye-wash spray heads with high-vis orange flip caps inside bowl
    for nx in (19, 24):
        c.px(nx, 26, stl[6])
        c.px(nx, 25, aka[6])  # bright orange dust cap
    # Residual cyan water glint in basin drain
    c.px(21, 26, gls[6])
    c.px(22, 26, tel[4])

    # Right-side yellow/red `PUSH` activation paddle flag (x=27..30, y=25..29)
    c.rect(27, 25, 30, 29, ink[0])
    c.rect(28, 26, 29, 28, cha[7])
    c.px(28, 27, red[4])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-bio-case — 32x32px (2x2, Class A)
# 잠금장치 백신 시약 이송 냉장 하드케이스 — Silver insulated bio-transport
# case displaying a crisp green cold-chain readout.
# ---------------------------------------------------------------------------
def make_bio_case() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    grn = R["green"]
    mid = R["midori"]
    tel = R["teal"]
    red = R["red"]
    cha = R["cha"]

    # Grounded contact shadow beneath hardcase
    c.ellipse(15.5, 26.8, 13.5, 3.2, ink[0])
    c.rect(4, 25, 27, 27, kur[0])

    # --- Main Ruggedized Aluminum Cryo-Vaccine Hardcase (x=3..28, y=6..26) ---
    c.rect(3, 6, 28, 26, ink[0])

    # 1) 3/4 Top Brushed-Aluminum Lid Plane (x=4..27, y=7..15)
    c.rect(4, 7, 27, 15, stl[5])
    c.hline(5, 26, 7, wht[6])     # crisp specular top-left bevel
    c.vline(4, 8, 14, wht[6])
    c.hline(5, 26, 15, stl[6])    # front lid bevel highlight

    # Stamped structural aluminum ribs across top lid
    for ry in (9, 13):
        c.hline(7, 24, ry, stl[4])
        c.hline(7, 24, ry + 1, stl[6])

    # Heavy Molded Dark-Rubber Impact Bumpers at all 4 Lid Corners
    for bx, by in ((4, 7), (25, 7), (4, 14), (25, 14)):
        c.rect(bx, by, bx + 2, by + 1, kur[1])
        c.px(bx, by, kur[3])

    # Top-Left Red & Yellow Biohazard Vaccine Seal Sticker (x=7..12, y=10..13)
    c.rect(7, 10, 12, 13, ink[0])
    c.rect(8, 11, 9, 12, cha[7])
    c.rect(10, 11, 11, 12, red[4])

    # Top-Right Embedded Crisp Green Digital Cold-Chain Readout (`02°C` OK) (x=17..24, y=10..14)
    c.rect(17, 10, 24, 14, ink[0])
    c.rect(18, 11, 23, 13, tel[0])
    c.px(18, 12, grn[5])          # cold-chain active dot
    c.px(20, 11, mid[7])          # crisp glowing green digits
    c.px(20, 12, grn[5])
    c.px(22, 11, mid[7])
    c.px(22, 12, grn[4])
    c.px(23, 11, grn[5])

    # 2) Black Airtight Neoprene O-Ring Gasket Seam (y=16)
    c.hline(4, 27, 16, ink[0])
    c.hline(7, 24, 16, kur[1])

    # 3) Front Vertical Insulated Aluminum Case Wall (x=4..27, y=17..25)
    c.rect(4, 17, 27, 25, stl[3])
    c.hline(5, 26, 17, stl[4])
    c.hline(5, 26, 25, stl[2])
    # Vertical structural ribs on front face
    for rx in (11, 20):
        c.vline(rx, 18, 24, stl[2])
        c.vline(rx + 1, 18, 24, stl[4])

    # Molded dark-rubber corner guards extending down front left & right edges (x=4..6, x=25..27)
    for lx in (4, 25):
        c.rect(lx, 17, lx + 2, 25, kur[1])
        c.vline(lx + (1 if lx == 4 else 0), 18, 24, kur[2])

    # Two Heavy Stainless Butterfly Latches Locking Lid to Body (x=7..10, x=21..24, y=15..21)
    for lx in (7, 21):
        c.rect(lx, 15, lx + 3, 21, ink[0])
        c.rect(lx + 1, 16, lx + 2, 20, stl[5])
        c.hline(lx + 1, lx + 2, 16, wht[6])
        c.hline(lx + 1, lx + 2, 19, stl[2])
    # Red tamper-evident security bio-seal tag hanging off left latch!
    c.px(7, 21, red[4])
    c.px(7, 22, red[3])

    # Front Folded Rubberized Carry Handle & Blue Purge Valve Screw in Center (x=13..18, y=19..23)
    c.rect(13, 19, 18, 23, ink[0])
    c.hline(14, 17, 20, kur[3])
    c.hline(14, 17, 22, kur[2])
    c.px(15, 18, ibu[5])  # purge valve button above handle

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-bio-leak — 48x32px (3x2, Class C, decal)
# 연구소 바닥 누출된 형광 녹색 시약(바닥) — Walkable tiled lab floor streaked
# with spilled glowing toxic green serum and glass.
# ---------------------------------------------------------------------------
def make_bio_leak() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (Flat walkable Class C decal: zero vertical box shadow!)
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    con = R["concrete"]
    gls = R["glass"]
    wht = R["white"]
    grn = R["green"]
    tel = R["teal"]
    fol = R["foliage"]
    mid = R["midori"]
    lwn = R["lawn"]
    mos = R["moss"]
    red = R["red"]
    cha = R["cha"]

    # --- 1) Irregular Cleanroom Lab Tile Patch (Flat Class C silhouette, no rectangle box) ---
    tile_blobs = [
        (14.0, 15.5, 12.0, 9.5),
        (27.0, 16.5, 14.5, 11.2),
        (37.5, 19.0, 8.5, 7.2),
    ]
    for cx_b, cy_b, rx_b, ry_b in tile_blobs:
        c.ellipse(cx_b, cy_b, rx_b, ry_b, til[2])

    # Crisp 8x8 cleanroom floor tile grid & subtle tile shading inside the opaque patch
    for y in range(c.h):
        for x in range(c.w):
            if c.get_alpha(x, y) == 255:
                if x % 8 == 0 or y % 8 == 0:
                    c.px(x, y, til[1])  # cleanroom tile grout seam
                elif (x % 8 == 1 or y % 8 == 1) and ((x // 8 + y // 8) % 2 == 0):
                    c.px(x, y, til[3])  # subtle flat tile sheen
                elif ((x // 8 + y // 8) % 2 == 1):
                    c.px(x, y, con[2])  # alternating slate-grey lab tile

    # Subtle hairline floor crack & chemical corrosion stain near center-right
    c.line(28, 8, 31, 12, til[0])
    c.ellipse(37.0, 21.0, 5.5, 3.2, mos[1])

    # --- 2) Spilled Glowing Toxic Fluorescent-Green Bio-Serum Puddle & Streaked Tendrils ---
    # Outer dark wet chemical reaction border
    spill_shapes = [
        (24.0, 16.5, 11.2, 6.8),
        (16.0, 15.0, 6.2, 4.2),
        (33.5, 19.5, 7.2, 4.0),
        (28.0, 11.0, 4.5, 2.4),
        (19.5, 22.5, 4.8, 2.2),
    ]
    for sx, sy, rx, ry in spill_shapes:
        c.ellipse(sx, sy, rx, ry, fol[1])
    for sx, sy, rx, ry in spill_shapes:
        c.ellipse(sx, sy, max(1.0, rx - 1.0), max(0.8, ry - 0.8), grn[2])
    for sx, sy, rx, ry in spill_shapes:
        c.ellipse(sx, sy, max(0.8, rx - 2.3), max(0.6, ry - 1.6), grn[3])

    # Bright luminescent toxic green serum inner pools & creeping tendrils
    c.ellipse(23.5, 16.2, 6.8, 3.6, grn[4])
    c.ellipse(33.0, 19.5, 4.0, 1.9, lwn[5])
    c.ellipse(22.5, 15.8, 4.0, 2.0, grn[5])
    # Streaked serum drip fingers following tile grout channels
    c.hline(35, 42, 16, grn[3])
    c.hline(36, 40, 16, grn[5])
    c.vline(24, 21, 25, grn[3])
    c.px(24, 24, grn[5])

    # Hot bioluminescent core highlights & fizzing toxic gas bubbles on serum surface
    c.hline(20, 25, 15, mid[7])
    c.hline(21, 24, 16, tel[5])
    for bx, by, bcol in (
        (17, 15, mid[7]),
        (22, 14, wht[6]),
        (26, 17, mid[7]),
        (32, 19, mid[7]),
        (35, 20, grn[5]),
        (19, 22, grn[5]),
        (28, 11, tel[5]),
    ):
        c.px(bx, by, bcol)

    # Boot-sole smear tracks stepping out of toxic green puddle toward lower-right (x=37..44, y=21..25)
    c.rect(38, 22, 40, 23, grn[2])
    c.px(39, 22, grn[4])
    c.rect(42, 23, 43, 24, fol[2])
    c.px(42, 23, grn[3])

    # --- 3) Shattered Cylindrical Glass Reagent Bottle & Scattered Shards on Left (x=4..16, y=11..20) ---
    # Rolled stainless screw cap lying to left of broken bottle (x=4..6, y=17..19)
    c.rect(4, 17, 6, 19, ink[0])
    c.px(5, 17, stl[6])
    c.px(5, 18, stl[4])

    # Broken glass reagent bottle lying sideways, spilling green serum rightward (x=7..15, y=11..17)
    c.rect(7, 12, 14, 17, gls[1])
    c.hline(8, 13, 12, gls[6])      # top curved glass cylinder highlight
    c.hline(8, 14, 13, gls[4])
    c.hline(8, 13, 16, gls[3])
    c.vline(7, 13, 16, gls[5])      # intact bottle bottom left
    # Jagged shattered right mouth of bottle opening into the glowing green spill!
    c.px(14, 12, wht[6])
    c.px(15, 13, gls[6])
    c.px(13, 14, wht[6])
    c.px(15, 15, mid[7])
    c.px(14, 16, wht[6])
    # Red & yellow biohazard reagent label stuck to side of broken bottle (x=9..12, y=13..15)
    c.rect(9, 13, 12, 15, red[3])
    c.px(10, 14, cha[7])
    c.px(11, 14, wht[6])

    # Crisp scattered tempered glass shards glinting across tile & serum pool
    shards = [
        (12, 19), (15, 10), (18, 18), (27, 13), (30, 21), (35, 14), (21, 9),
    ]
    for gx, gy in shards:
        c.px(gx, gy, wht[6])
        c.px(gx + 1, gy, gls[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-bio-tank", 3, 4, "Class A", make_bio_tank),
    ("oz-w02-bio-bench", 3, 3, "Class A", make_bio_bench),
    ("oz-w02-bio-srv", 2, 3, "Class A", make_bio_srv),
    ("oz-w02-bio-air", 3, 3, "Class A", make_bio_air),
    ("oz-w02-bio-cage", 3, 2, "Class A", make_bio_cage),
    ("oz-w02-bio-freez", 2, 3, "Class A", make_bio_freez),
    ("oz-w02-bio-mon", 3, 2, "Class A", make_bio_mon),
    ("oz-w02-bio-show", 2, 3, "Class A", make_bio_show),
    ("oz-w02-bio-case", 2, 2, "Class A", make_bio_case),
    ("oz-w02-bio-leak", 3, 2, "Class C (decal)", make_bio_leak),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b05 Secret Biolab & Containment (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
