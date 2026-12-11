#!/usr/bin/env python3
"""Bespoke 1-Pass Pixel Art Generator for micro-batch steampunk_city-b03 (10 items).

Rules enforced:
- ZERO generic box templates: every sprite is individually hand-crafted for its unique form.
- Strict 100% locked palette from harness/object-gen-v2/palettes/fable-city.json (pv=0).
- Strict binary alpha (0 or 255, av=0) and zero pure black #000000 (pure_black=0).
- Clear 3/4 top-down orthographic projection with upper-left lighting and grounded contact shadows.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "steampunk_city-b03_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    """Minimal pixel buffer helper with strictly palette-locked RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill_area(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            self.hspan(x0, x1, y, c)

    def line(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, path: Path) -> None:
        self.img.save(path)


# ---------------------------------------------------------------------------
# 1. sp-gear-monument (32x48): 돌 단 위 큰 놋쇠 톱니바퀴 둘
# ---------------------------------------------------------------------------
def draw_sp_gear_monument() -> Canvas:
    cv = Canvas(32, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    conc = P["concrete"]
    stone = P["stone"]
    yel = P["yellow"]
    org = P["orange"]
    wood = P["wood"]

    # Ground contact shadow (down-right)
    cv.hspan(4, 30, 46, kuro[0])
    cv.hspan(6, 29, 47, kuro[0])
    cv.vspan(30, 44, 46, kuro[0])

    # Bottom stepped stone plinth (y=43..45, x=2..29)
    cv.hspan(2, 29, 45, stone[0])
    cv.set(2, 43, stone[0])
    cv.set(2, 44, stone[0])
    cv.set(29, 43, stone[0])
    cv.set(29, 44, stone[0])
    cv.hspan(3, 18, 43, conc[5])
    cv.hspan(19, 28, 43, conc[3])
    cv.hspan(3, 17, 44, conc[2])
    cv.hspan(18, 28, 44, conc[1])

    # Middle carved stone pedestal front (y=35..42, x=4..27)
    for y in range(35, 43):
        cv.set(4, y, stone[0])
        cv.set(27, y, stone[0])
    cv.hspan(5, 26, 35, conc[0])  # eave shadow under top slab
    for y in range(36, 43):
        # Left pilaster (lit)
        cv.set(5, y, conc[4])
        cv.set(6, y, conc[3])
        cv.set(7, y, conc[1])
        # Center recessed stone dado
        for x in range(8, 24):
            cv.set(x, y, conc[2] if x < 17 else conc[1])
        # Right pilaster (shaded)
        cv.set(24, y, conc[3])
        cv.set(25, y, conc[2])
        cv.set(26, y, conc[1])
    cv.hspan(5, 26, 42, conc[1])

    # Riveted brass commemorative plaque on front dado (x=10..21, y=37..40)
    cv.fill_area(10, 37, 21, 40, yel[1])
    cv.fill_area(11, 38, 20, 39, yel[3])
    cv.hspan(11, 18, 38, yel[4])
    cv.set(10, 37, yel[5])
    cv.set(21, 37, yel[4])
    cv.set(10, 40, yel[4])
    cv.set(21, 40, yel[2])
    # Engraved plaque text pixels
    for tx in (12, 14, 15, 17, 19):
        cv.set(tx, 39, yel[1])

    # 3/4 Top stone slab of plinth (y=28..34, x=3..28 -> 6px flat top + 1px front bevel)
    cv.hspan(4, 27, 28, stone[0])
    for y in range(29, 34):
        cv.set(3, y, stone[0])
        cv.set(28, y, stone[0])
        for x in range(4, 28):
            base_c = conc[4] if (x + y < 38) else conc[3]
            if x > 22:
                base_c = conc[2]
            cv.set(x, y, base_c)
    # Stone masonry slab joints on top plane
    cv.vspan(11, 29, 33, conc[2])
    cv.vspan(20, 29, 33, conc[2])
    cv.hspan(4, 27, 31, conc[3])
    # Cast shadow of gears onto the stone top slab
    cv.hspan(7, 17, 31, conc[1])
    cv.hspan(8, 25, 32, conc[1])
    cv.hspan(16, 25, 30, conc[2])
    # Crisp 1px front bevel of top slab (y=34)
    cv.set(3, 34, stone[0])
    cv.hspan(4, 17, 34, conc[6])
    cv.hspan(18, 25, 34, conc[5])
    cv.hspan(26, 27, 34, conc[4])
    cv.set(28, 34, stone[0])

    # Rear cast-iron mounting pedestals behind the gears (y=16..30)
    cv.fill_area(9, 16, 12, 30, kuro[1])
    cv.vspan(9, 17, 30, kuro[0])
    cv.vspan(12, 17, 30, kuro[0])
    cv.fill_area(20, 22, 22, 30, kuro[1])

    def draw_spoked_gear(
        cx: float,
        cy: float,
        r_outer: float,
        r_root: float,
        r_inner: float,
        r_hub: float,
        n_teeth: int,
        phase: float,
        ramp: list[tuple[int, int, int, int]],
        dark_edge: tuple[int, int, int, int],
        spoke_angles: list[float],
    ) -> None:
        def in_gear(px: float, py: float) -> tuple[bool, str]:
            dx = px - cx
            dy = py - cy
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            if dist <= r_hub:
                return True, "hub"
            if r_inner <= dist <= r_root:
                return True, "rim"
            if r_root < dist <= r_outer:
                # Square-wave gear tooth profile
                tooth_pos = ((ang + phase) / (2.0 * math.pi)) * n_teeth
                frac = tooth_pos - math.floor(tooth_pos)
                if 0.16 <= frac <= 0.64:
                    return True, "tooth"
                return False, ""
            if r_hub < dist < r_inner:
                for sa in spoke_angles:
                    # Distance from spoke centerline
                    ux, uy = math.cos(sa), math.sin(sa)
                    proj = dx * ux + dy * uy
                    perp = abs(-dx * uy + dy * ux)
                    if proj >= -0.5 and perp <= 1.05:
                        return True, "spoke"
            return False, ""

        # 1) 3/4 Extruded 3D thickness (shifted +1,+1 and +2,+1 in dark metal)
        ih = int(r_outer) + 4
        for iy in range(int(cy) - ih, int(cy) + ih + 1):
            for ix in range(int(cx) - ih, int(cx) + ih + 1):
                hit1, _ = in_gear(ix - 1.0, iy - 1.0)
                hit2, _ = in_gear(ix - 2.0, iy - 1.0)
                if hit1 or hit2:
                    cv.set(ix, iy, dark_edge if hit2 and not hit1 else ramp[0])

        # 2) Dark silhouette outline around front face
        front_mask: dict[tuple[int, int], str] = {}
        for iy in range(int(cy) - ih, int(cy) + ih + 1):
            for ix in range(int(cx) - ih, int(cx) + ih + 1):
                ok, part = in_gear(float(ix), float(iy))
                if ok:
                    front_mask[(ix, iy)] = part

        for (ix, iy) in front_mask:
            for nx, ny in ((ix - 1, iy), (ix + 1, iy), (ix, iy - 1), (ix, iy + 1)):
                if (nx, ny) not in front_mask:
                    # Preserve 3D right-bottom thickness in ramp[0]/dark_edge
                    if nx > ix or ny > iy:
                        cv.set(nx, ny, dark_edge)
                    else:
                        cv.set(nx, ny, dark_edge)

        # 3) Shaded front brass/copper face with upper-left directional light
        for (ix, iy), part in front_mask.items():
            dx = ix - cx
            dy = iy - cy
            # Light dot along (-0.7, -0.7)
            lit = (-dx * 0.72 - dy * 0.69) / max(r_outer, 1.0)
            if part == "tooth":
                c = ramp[5] if lit > 0.35 else (ramp[4] if lit > -0.1 else ramp[2])
            elif part == "rim":
                dist = math.hypot(dx, dy)
                if abs(dist - (r_inner + 0.8)) < 0.65 and (ix + iy) % 2 == 0:
                    c = ramp[5] if lit > 0 else ramp[1]  # rivet ring
                else:
                    c = (
                        ramp[5]
                        if lit > 0.48
                        else (ramp[4] if lit > 0.08 else (ramp[3] if lit > -0.3 else ramp[2]))
                    )
            elif part == "spoke":
                c = ramp[3] if lit > 0.0 else ramp[2]
            else:  # hub
                c = steel[5] if lit > 0.25 else (steel[3] if lit > -0.2 else kuro[2])
            cv.set(ix, iy, c)

        # Central brass axle bolt gleam
        icx, icy = int(round(cx)), int(round(cy))
        cv.set(icx, icy, ramp[5])
        cv.set(icx - 1, icy, steel[5])
        cv.set(icx, icy + 1, kuro[1])

    # Draw primary tall brass gear (left-back, cx=11, cy=14.5)
    draw_spoked_gear(
        cx=11.0,
        cy=14.5,
        r_outer=10.4,
        r_root=8.2,
        r_inner=5.4,
        r_hub=2.4,
        n_teeth=12,
        phase=0.15,
        ramp=yel,
        dark_edge=wood[0],
        spoke_angles=[0.0, math.pi * 0.5, math.pi, math.pi * 1.5],
    )

    # Sleek cast-iron left axle pedestal bolted to plinth behind/below big gear
    cv.vspan(10, 25, 31, kuro[0])
    cv.vspan(11, 25, 31, steel[3])
    cv.vspan(12, 25, 31, kuro[2])
    cv.fill_area(8, 30, 14, 32, kuro[2])
    cv.hspan(8, 13, 30, steel[3])
    cv.set(9, 31, yel[4])
    cv.set(13, 31, yel[3])

    # Draw secondary interlocking copper-bronze gear (right-front, cx=21, cy=21.5)
    draw_spoked_gear(
        cx=21.0,
        cy=21.5,
        r_outer=7.4,
        r_root=5.6,
        r_inner=3.5,
        r_hub=1.9,
        n_teeth=10,
        phase=0.42,
        ramp=org,
        dark_edge=wood[0],
        spoke_angles=[
            math.pi * 0.25,
            math.pi * 0.75,
            math.pi * 1.25,
            math.pi * 1.75,
        ],
    )

    # Compact cast-iron base shoe & sleek front bearing strap for secondary gear
    # (keeps lower copper gear teeth clearly readable!)
    cv.vspan(21, 29, 32, steel[3])
    cv.vspan(22, 29, 32, kuro[1])
    cv.fill_area(18, 31, 25, 32, kuro[2])
    cv.hspan(19, 23, 31, steel[3])
    cv.set(19, 32, yel[4])
    cv.set(24, 32, yel[3])

    return cv


# ---------------------------------------------------------------------------
# 2. sp-handcart (32x16): 손수레(위에서 본 넓은 나무 짐칸 — 바닥 판자가 보인다, 손잡이 동쪽)
# ---------------------------------------------------------------------------
def draw_sp_handcart() -> Canvas:
    cv = Canvas(32, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    yel = P["yellow"]
    org = P["orange"]

    # Ground contact shadow beneath cart and wheel
    cv.hspan(4, 24, 14, kuro[0])
    cv.hspan(6, 22, 15, kuro[0])

    # Far north wheel top rim peeking behind north tray wall (x=9..14, y=0..1)
    cv.hspan(10, 13, 0, kuro[0])
    cv.set(9, 1, kuro[0])
    cv.hspan(10, 12, 1, steel[3])
    cv.set(13, 1, kuro[2])
    cv.set(14, 1, kuro[0])

    # Tray outer dark wood silhouette (x=1..23, y=1..12)
    cv.hspan(2, 22, 1, dwood[0])
    cv.hspan(2, 22, 12, dwood[0])
    cv.vspan(1, 2, 11, dwood[0])
    cv.vspan(23, 2, 11, dwood[0])

    # North wall top rim (y=2, x=2..22) + inner vertical wall shadow (y=3)
    cv.hspan(2, 22, 2, cedar[4])
    cv.hspan(4, 16, 2, cedar[5])
    cv.hspan(3, 21, 3, dwood[2])  # 1px inner north wall thickness showing tray depth!

    # Visible interior wooden floorboard planks (y=4..7, x=3..21 -> open bed!)
    # Plank 1 (y=4)
    cv.hspan(3, 21, 4, wood[4])
    cv.hspan(4, 13, 4, cedar[3])
    cv.set(14, 4, dwood[2])  # vertical butt joint
    # Plank seam / grain
    cv.hspan(3, 21, 5, wood[2])
    # Plank 2 (y=6)
    cv.hspan(3, 21, 6, cedar[4])
    cv.hspan(15, 21, 6, cedar[3])
    cv.set(9, 6, dwood[2])  # vertical butt joint
    # Plank 3 (y=7)
    cv.hspan(3, 21, 7, wood[4])
    cv.hspan(5, 16, 7, cedar[3])
    # Floorboard iron nail heads inside bed
    for ny in (4, 6, 7):
        cv.set(4, ny, dwood[1])
        cv.set(20, ny, dwood[1])
    # Small coiled copper steam fitting in NW corner of bed (x=4..6, y=4..5) leaving planks open
    cv.set(4, 4, org[3])
    cv.set(5, 4, org[5])
    cv.set(6, 4, org[4])
    cv.set(5, 5, org[2])
    cv.set(6, 5, yel[4])

    # West & East tray side walls (3/4 thickness rims)
    cv.vspan(2, 2, 8, cedar[4])
    cv.vspan(22, 2, 8, cedar[3])
    # Brass corner brackets on all 4 corners of tray top
    for bx, by in ((2, 2), (3, 2), (21, 2), (22, 2), (2, 8), (3, 8), (21, 8), (22, 8)):
        cv.set(bx, by, yel[4] if bx < 15 else yel[3])
    cv.set(2, 2, yel[5])
    cv.set(2, 8, yel[5])

    # South wall top rim (y=8, x=4..20) - bright 1px front lip
    cv.hspan(4, 18, 8, cedar[5])
    cv.hspan(19, 20, 8, cedar[4])
    cv.set(12, 8, yel[4])  # middle brass strap cap

    # South exterior vertical side plank panel of cart (y=9..11, x=2..22)
    for y in range(9, 12):
        for x in range(2, 23):
            cv.set(x, y, wood[3] if x < 15 else wood[2])
    cv.hspan(2, 22, 9, dwood[2])  # slight under-rim bevel shadow
    # Wrought-iron vertical strap bands & rivets on south side
    for sx in (3, 12, 21):
        cv.vspan(sx, 9, 11, kuro[2])
        cv.set(sx, 10, yel[4])

    # East handles extending right (손잡이 동쪽, x=23..30)
    # Rear handle bar (y=3..4)
    cv.hspan(23, 28, 2, kuro[0])
    cv.hspan(23, 26, 3, kuro[3])
    cv.hspan(27, 29, 3, yel[4])  # brass/turned grip
    cv.set(29, 2, kuro[0])
    cv.set(30, 3, kuro[0])
    cv.hspan(24, 29, 4, kuro[0])
    # Front handle bar (y=8..10) - slightly further south & east in 3/4 depth
    cv.hspan(23, 29, 7, kuro[0])
    cv.hspan(23, 26, 8, steel[3])
    cv.hspan(27, 29, 8, cedar[5])
    cv.set(30, 8, yel[5])  # brass pommel cap
    cv.set(31, 8, kuro[0])
    cv.hspan(23, 26, 9, kuro[2])
    cv.hspan(27, 30, 9, wood[2])
    cv.hspan(24, 30, 10, kuro[0])

    # Eastern forged-iron support stand leg under front-east corner (x=19..22, y=12..14)
    cv.set(19, 12, kuro[2])
    cv.set(20, 13, steel[3])
    cv.set(21, 13, kuro[2])
    cv.set(22, 12, kuro[2])
    cv.set(20, 14, kuro[1])
    cv.set(21, 14, kuro[0])

    # Large spoked steampunk wheel mounted on south axle (cx=11, cy=11.5, y=8..15)
    # Keeps y=8 wooden cart rim continuous above wheel fender!
    tire_outline = [
        (9, 8), (10, 8), (11, 8), (12, 8), (13, 8),
        (8, 9), (14, 9),
        (7, 10), (15, 10),
        (7, 11), (15, 11),
        (7, 12), (15, 12),
        (7, 13), (15, 13),
        (8, 14), (14, 14),
        (9, 15), (10, 15), (11, 15), (12, 15), (13, 15),
    ]
    for wx, wy in tire_outline:
        cv.set(wx, wy, kuro[0])
    # Brass fender bracket on south rim at y=8
    cv.hspan(9, 13, 8, steel[4])
    cv.set(9, 8, yel[4])
    cv.set(13, 8, yel[3])

    # Steel tire ring
    steel_ring = [
        (9, 9), (10, 9), (11, 9), (12, 9), (13, 9),
        (8, 10), (8, 11), (8, 12), (8, 13),
        (14, 10), (14, 11), (14, 12), (14, 13),
        (9, 14), (10, 14), (11, 14), (12, 14), (13, 14),
    ]
    for wx, wy in steel_ring:
        cv.set(wx, wy, steel[4] if (wx + wy <= 21) else kuro[3])

    # Spokes + dark wheel gaps
    for wy in range(10, 14):
        for wx in range(9, 14):
            cv.set(wx, wy, kuro[1])
    for sxy in ((11, 10), (11, 13), (9, 11), (13, 11), (9, 12), (13, 12), (9, 10), (13, 13)):
        cv.set(sxy[0], sxy[1], yel[3])
    # Protruding central brass hub (x=10..12, y=11..12)
    cv.fill_area(10, 11, 12, 12, yel[4])
    cv.set(10, 11, yel[5])
    cv.set(11, 11, yel[5])
    cv.set(12, 12, yel[2])

    return cv


# ---------------------------------------------------------------------------
# 3. sp-jib-crane (48x64): 부두 증기 기중기(돌 받침 + 운전실 + 비스듬한 격자 팔·갈고리)
# ---------------------------------------------------------------------------
def draw_sp_jib_crane() -> Canvas:
    cv = Canvas(48, 64)
    kuro = P["kuro"]
    steel = P["steel"]
    conc = P["concrete"]
    stone = P["stone"]
    yel = P["yellow"]
    org = P["orange"]
    teal = P["teal"]
    kaw = P["kawara"]
    white = P["white"]
    crm = P["cream"]

    # Ground contact shadow under granite dock pedestal + small vertical drop shadow under hook!
    cv.hspan(5, 29, 61, kuro[0])
    cv.hspan(7, 28, 62, kuro[0])
    cv.vspan(28, 59, 61, kuro[0])
    # Drop shadow dot directly below suspended cargo hook (x=39..43, y=60..61)
    cv.hspan(39, 43, 60, kuro[0])
    cv.hspan(40, 42, 61, kuro[0])

    # --- 1) Ashlar Granite Dock Pedestal (x=2..28, y=43..60) ---
    # Bottom wide stone step (y=59..60, x=2..28)
    cv.hspan(2, 28, 60, stone[0])
    cv.set(2, 59, stone[0])
    cv.set(28, 59, stone[0])
    cv.hspan(3, 17, 59, conc[5])
    cv.hspan(18, 27, 59, conc[3])

    # Dressed granite block front wall (y=50..58, x=3..27)
    for y in range(50, 59):
        cv.set(3, y, stone[0])
        cv.set(27, y, stone[0])
        for x in range(4, 27):
            cv.set(x, y, conc[3] if x < 16 else conc[2])
    cv.hspan(4, 26, 50, conc[0])  # under-lip shadow
    # Ashlar block mortar courses
    cv.hspan(4, 26, 54, conc[1])
    for bx in (11, 19):
        cv.vspan(bx, 51, 53, conc[1])
    for bx in (8, 15, 22):
        cv.vspan(bx, 55, 58, conc[1])
    # Top-left block highlights
    cv.hspan(4, 10, 51, conc[4])
    cv.hspan(12, 18, 51, conc[4])
    cv.hspan(4, 7, 55, conc[4])
    cv.hspan(9, 14, 55, conc[4])
    # Bolted brass & iron tie-plate plaque on granite pedestal face (x=10..14, y=52..54)
    cv.fill_area(10, 52, 14, 54, kuro[2])
    cv.set(11, 53, yel[4])
    cv.set(13, 53, yel[3])

    # 3/4 Top stone deck of pedestal (y=43..48, x=3..27 -> 6px flat plane + y=49 bright lip)
    cv.hspan(4, 26, 43, stone[0])
    for y in range(44, 49):
        cv.set(3, y, stone[0])
        cv.set(27, y, stone[0])
        for x in range(4, 27):
            cv.set(x, y, conc[4] if x < 17 else conc[3])
    cv.vspan(12, 44, 48, conc[2])
    cv.vspan(20, 44, 48, conc[2])
    # Bright 1px front granite lip (y=49)
    cv.set(3, 49, stone[0])
    cv.hspan(4, 17, 49, conc[6])
    cv.hspan(18, 26, 49, conc[4])
    cv.set(27, 49, stone[0])

    # --- 2) Circular Toothed Slewing Turntable Ring (cx=15, cy=45.5, rx=9, ry=2.6) ---
    for y in range(43, 49):
        for x in range(6, 25):
            nx = (x - 15.0) / 9.2
            ny = (y - 45.5) / 2.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                if y >= 47:
                    cv.set(x, y, yel[3] if x % 2 == 0 else kuro[1])  # brass ring gear teeth
                elif d > 0.65:
                    cv.set(x, y, steel[3] if x < 16 else kuro[2])
                else:
                    cv.set(x, y, kuro[1])

    # --- 3) Diagonal Riveted Steel Lattice Jib Boom (drawn before cab overlap where needed) ---
    # Boom runs from lower pivot (23, 40) to upper sheave head (41, 7)
    # Upper chord: (20, 34) -> (39, 5)
    # Lower chord: (25, 41) -> (43, 9)
    # Draw open zig-zag steel lattice web struts first
    nodes_upper = [
        (20, 34),
        (24, 28),
        (28, 22),
        (32, 16),
        (36, 10),
        (39, 5),
    ]
    nodes_lower = [
        (25, 41),
        (29, 34),
        (32, 28),
        (36, 22),
        (40, 15),
        (43, 9),
    ]
    for i in range(len(nodes_upper) - 1):
        ux0, uy0 = nodes_upper[i]
        ux1, uy1 = nodes_upper[i + 1]
        lx0, ly0 = nodes_lower[i]
        lx1, ly1 = nodes_lower[i + 1]
        cv.line(ux0, uy0, lx0, ly0, kuro[2])
        cv.line(lx0, ly0, ux1, uy1, steel[2])
        cv.line(ux0, uy0, lx1, ly1, kuro[1])

    # Thickened upper & lower steel chords (dark outline + lit steel rib)
    cv.line(20, 33, 39, 4, kuro[0])
    cv.line(20, 34, 39, 5, steel[4])
    cv.line(21, 35, 40, 6, kuro[2])

    cv.line(24, 40, 42, 8, steel[3])
    cv.line(25, 41, 43, 9, kuro[2])
    cv.line(25, 42, 43, 10, kuro[0])

    # Brass gusset rivets along boom nodes
    for ux, uy in nodes_upper:
        cv.set(ux, uy, yel[4])
    for lx, ly in nodes_lower:
        cv.set(lx, ly - 1, yel[3])

    # --- 4) Rear-Left Vertical Steam Boiler & Smokestack (x=4..11, y=7..44) ---
    # Tiny crisp white steam puffs above chimney
    for sx, sy, sc in ((4, 5, white[6]), (5, 5, white[5]), (3, 6, white[5]), (4, 6, white[4]), (6, 7, white[5])):
        cv.set(sx, sy, sc)
    # Smokestack pipe (x=6..9, y=9..20) with flared brass crown
    cv.hspan(5, 10, 9, kuro[0])
    cv.set(5, 10, kuro[0])
    cv.set(6, 10, yel[5])
    cv.set(7, 10, yel[4])
    cv.set(8, 10, yel[3])
    cv.set(9, 10, yel[2])
    cv.set(10, 10, kuro[0])
    for y in range(11, 21):
        cv.set(6, y, kuro[0])
        cv.set(7, y, steel[3])
        cv.set(8, y, kuro[2])
        cv.set(9, y, kuro[0])

    # Cylindrical Boiler Drum (x=4..11, y=20..44) with 4px 3/4 dome cap
    cv.hspan(6, 9, 20, kuro[0])
    cv.set(5, 21, kuro[0])
    cv.hspan(6, 8, 21, steel[4])
    cv.set(9, 21, steel[2])
    cv.set(10, 21, kuro[0])
    for y in (22, 23):
        cv.set(4, y, kuro[0])
        cv.set(5, y, steel[4])
        cv.set(6, y, steel[5] if y == 22 else steel[4])
        cv.set(7, y, steel[3])
        cv.set(8, y, steel[2])
        cv.set(9, y, kuro[2])
        cv.set(10, y, kuro[1])
        cv.set(11, y, kuro[0])
    for y in range(24, 45):
        cv.set(4, y, kuro[0])
        cv.set(5, y, kuro[3])
        cv.set(6, y, steel[3])
        cv.set(7, y, kuro[3])
        cv.set(8, y, kuro[2])
        cv.set(9, y, kuro[1])
        cv.set(10, y, kuro[1])
        cv.set(11, y, kuro[0])
    # Brass boiler straps & firebox glow
    for by in (27, 35, 42):
        cv.set(5, by, yel[4])
        cv.set(6, by, yel[5])
        cv.set(7, by, yel[4])
        cv.set(8, by, yel[3])
        cv.set(9, by, yel[2])
        cv.set(10, by, yel[1])
    # Glowing coal firebox grate at bottom of boiler (x=6..9, y=38..40)
    cv.fill_area(6, 38, 9, 40, org[1])
    cv.set(6, 39, yel[5])
    cv.set(7, 38, org[4])
    cv.set(7, 39, org[5])
    cv.set(8, 39, yel[4])
    # Copper steam pipe curving from boiler top into operator cab
    cv.hspan(9, 13, 25, org[4])
    cv.hspan(9, 13, 26, org[2])

    # --- 5) Riveted Operator Cab & Winch Drum (x=10..25, y=22..45) ---
    # Top A-frame derrick mast post on cab roof (x=17..19, y=14..22)
    cv.vspan(17, 14, 22, kuro[0])
    cv.vspan(18, 14, 22, steel[4])
    cv.vspan(19, 14, 22, kuro[1])
    cv.set(18, 14, yel[5])  # top sheave pin

    # Tension tie-rod cable from mast head (19, 15) to jib head (39, 5)
    cv.line(19, 15, 39, 5, steel[4])
    # Hoist haul cable from winch/roof (22, 27) to jib head (40, 6)
    cv.line(22, 27, 40, 6, steel[3])

    # 3/4 Cab Roof (y=22..27 -> 6px deep top plane + y=28 front eave)
    cv.hspan(11, 24, 22, kuro[0])
    for y in range(23, 28):
        cv.set(10, y, kuro[0])
        cv.set(25, y, kuro[0])
        for x in range(11, 25):
            cv.set(x, y, kaw[4] if (x + y < 40) else kaw[3])
    # Brass roof hatch on cab roof
    cv.fill_area(13, 24, 17, 26, yel[2])
    cv.hspan(13, 16, 24, yel[4])
    # Front roof eave (y=28) + eave shadow (y=29)
    cv.set(10, 28, kuro[0])
    cv.hspan(11, 19, 28, kaw[6])
    cv.hspan(20, 24, 28, kaw[5])
    cv.set(25, 28, kuro[0])
    cv.hspan(10, 25, 29, kuro[0])

    # Cab front wall (y=30..45, x=11..24) - dark painted teal-iron & riveted steel
    for y in range(30, 46):
        cv.set(11, y, kuro[0])
        cv.set(24, y, kuro[0])
        for x in range(12, 24):
            cv.set(x, y, teal[2] if x < 19 else teal[1])
    cv.hspan(11, 24, 45, kuro[0])

    # Brass-framed warm glowing operator window (x=13..22, y=31..36)
    cv.fill_area(13, 31, 22, 36, yel[2])
    cv.hspan(13, 21, 31, yel[4])
    cv.fill_area(14, 32, 21, 35, yel[4])
    cv.fill_area(14, 32, 18, 34, yel[5])
    cv.set(15, 32, crm[6])
    cv.hspan(14, 21, 35, org[4])
    # Operator control levers silhouette inside glowing cab
    cv.vspan(16, 33, 35, kuro[1])
    cv.set(16, 33, org[2])
    cv.vspan(19, 32, 35, kuro[1])
    cv.vspan(18, 32, 35, yel[2])  # window mullion

    # Lower cab riveted steel wainscoting & external brass winch gear (y=37..44)
    cv.hspan(12, 23, 37, yel[3])
    for rx in (13, 16, 19, 22):
        cv.set(rx, 39, teal[4])
        cv.set(rx, 43, teal[3])
    # External brass cable winch drum & gear on right side of cab (x=21..27, y=36..43)
    cv.fill_area(22, 36, 26, 43, kuro[0])
    cv.fill_area(23, 37, 25, 42, yel[3])
    cv.vspan(23, 37, 42, yel[5])
    cv.hspan(23, 25, 39, org[3])
    cv.hspan(23, 25, 41, org[2])

    # --- 6) Jib Head Brass Pulley Sheave & Suspended Steel Hook (x=38..44, y=4..56) ---
    # Brass pulley wheel at jib apex (cx=41, cy=7, r=3)
    for py in range(4, 11):
        for px in range(38, 45):
            d = math.hypot(px - 41.0, py - 7.0)
            if d <= 3.2:
                if d > 2.2:
                    cv.set(px, py, kuro[0])
                elif d < 1.1:
                    cv.set(px, py, steel[5])
                else:
                    cv.set(px, py, yel[5] if (px + py < 48) else yel[3])

    # Twin vertical steel hoist cables dropping from sheave (x=40 and x=42, y=10..44)
    for cy in range(10, 45):
        cv.set(40, cy, steel[4] if cy % 2 == 0 else steel[3])
        cv.set(42, cy, kuro[3] if cy % 2 == 0 else steel[2])

    # Weighted iron & brass pulley hook block (x=38..44, y=44..49)
    cv.fill_area(38, 44, 44, 49, kuro[0])
    cv.fill_area(39, 45, 43, 48, kuro[3])
    cv.hspan(39, 42, 45, steel[4])
    # Brass sheave & warning stripe in block
    cv.hspan(39, 43, 47, yel[4])
    cv.set(41, 46, yel[5])
    cv.set(43, 47, yel[2])

    # Heavy curved forged-steel cargo hook (x=37..44, y=50..56)
    hook_pts = [
        (41, 50, steel[4]), (42, 50, kuro[0]), (40, 50, kuro[0]),
        (41, 51, steel[4]), (42, 51, kuro[2]), (40, 51, kuro[0]), (43, 51, kuro[0]),
        (42, 52, steel[4]), (43, 52, kuro[2]), (41, 52, kuro[0]), (44, 52, kuro[0]),
        (42, 53, steel[3]), (43, 53, kuro[2]), (41, 53, kuro[0]), (44, 53, kuro[0]),
        (41, 54, steel[4]), (42, 54, steel[3]), (43, 54, kuro[0]),
        (38, 52, kuro[0]), (39, 53, kuro[0]), (38, 53, steel[5]),
        (39, 55, steel[5]), (40, 55, steel[4]), (41, 55, kuro[2]), (42, 55, kuro[0]),
        (38, 54, steel[4]), (39, 54, kuro[0]), (40, 54, kuro[0]),
        (37, 53, kuro[0]), (37, 54, kuro[0]), (38, 55, kuro[0]),
        (39, 56, kuro[0]), (40, 56, kuro[0]), (41, 56, kuro[0]),
    ]
    for hx, hy, hc in hook_pts:
        cv.set(hx, hy, hc)

    return cv


# ---------------------------------------------------------------------------
# 4. sp-kiosk (32x32): 거리 가판대(초록 칠 나무, 녹청 모임지붕, 불 켜진 창구)
# ---------------------------------------------------------------------------
def draw_sp_kiosk() -> Canvas:
    cv = Canvas(32, 32)
    kuro = P["kuro"]
    conc = P["concrete"]
    stone = P["stone"]
    teal = P["teal"]
    mid = P["midori"]
    yel = P["yellow"]
    org = P["orange"]
    crm = P["cream"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]

    # Ground contact shadow
    cv.hspan(5, 29, 30, kuro[0])
    cv.hspan(6, 28, 31, kuro[0])
    cv.set(29, 29, kuro[0])

    # Stone foundation curb (y=29..30, x=3..28)
    cv.hspan(3, 28, 30, stone[0])
    cv.set(3, 29, stone[0])
    cv.set(28, 29, stone[0])
    cv.hspan(4, 18, 29, conc[5])
    cv.hspan(19, 27, 29, conc[3])

    # Ornate brass apex finial (x=15..16, y=0..3)
    cv.set(15, 0, kuro[0])
    cv.set(16, 0, kuro[0])
    cv.set(15, 1, yel[5])
    cv.set(16, 1, yel[3])
    cv.set(14, 2, kuro[0])
    cv.set(15, 2, yel[5])
    cv.set(16, 2, yel[4])
    cv.set(17, 2, kuro[0])
    cv.hspan(14, 17, 3, yel[2])

    # 3/4 Verdigris Copper Hipped Pavilion Roof (y=4..11 -> 8px deep sloped roof facets!)
    roof_spans = [
        (4, 11, 20),
        (5, 9, 22),
        (6, 7, 24),
        (7, 5, 26),
        (8, 4, 27),
        (9, 3, 28),
        (10, 2, 29),
        (11, 2, 29),
    ]
    for y, x0, x1 in roof_spans:
        cv.set(x0, y, teal[0])
        cv.set(x1, y, teal[0])
        w = max(x1 - x0, 1)
        left_hip = x0 + int(w * 0.28)
        right_hip = x0 + int(w * 0.72)
        for x in range(x0 + 1, x1):
            if x < left_hip:
                # Sunlit upper-left verdigris facet
                c = teal[5] if (y < 8 and x < left_hip - 1) else teal[4]
            elif x == left_hip:
                c = teal[5]  # bright standing-seam hip rib
            elif x < right_hip:
                # Front-facing central verdigris slope with standing seams
                if x == 15:
                    c = teal[2]
                elif x == 16:
                    c = teal[4]
                else:
                    c = teal[3] if y < 9 else mid[4]
            elif x == right_hip:
                c = teal[1]  # shaded right hip rib
            else:
                # Shaded right verdigris facet
                c = teal[2] if y < 8 else teal[1]
            cv.set(x, y, c)
    cv.hspan(11, 20, 3, teal[0])

    # Brass gutter cornice (y=12) + scalloped copper/brass valance (y=13)
    cv.set(2, 12, kuro[0])
    cv.hspan(3, 19, 12, yel[4])
    cv.hspan(5, 13, 12, yel[5])
    cv.hspan(20, 28, 12, yel[3])
    cv.set(29, 12, kuro[0])

    cv.set(2, 13, teal[0])
    cv.set(29, 13, teal[0])
    for x in range(3, 29):
        cv.set(x, 13, yel[2] if x % 2 == 0 else teal[2])

    # Chamfered Painted-Green Wood Kiosk Body (y=14..28, x=4..27)
    for y in range(14, 29):
        cv.set(4, y, mid[0])
        cv.set(27, y, mid[0])
        # Chamfered left corner column (lit dark Victorian green)
        cv.set(5, y, mid[4])
        cv.set(6, y, mid[3])
        # Chamfered right corner column (shaded)
        cv.set(25, y, mid[2])
        cv.set(26, y, mid[1])
        # Center body fill
        for x in range(7, 25):
            cv.set(x, y, mid[2] if x < 18 else mid[1])
    cv.hspan(5, 26, 14, mid[0])  # deep eave shadow under roof

    # Tiny brass side gas-sconce lanterns on chamfered corners (x=3..4 and x=27..28, y=17..19)
    for sx, glow in ((3, yel[5]), (28, org[4])):
        cv.set(sx, 16, kuro[0])
        cv.set(sx, 17, yel[3])
        cv.set(sx, 18, glow)
        cv.set(sx, 19, kuro[1])

    # Brass fascia header signboard above window (x=8..23, y=15..16)
    cv.fill_area(8, 15, 23, 16, yel[2])
    cv.hspan(9, 20, 15, yel[4])
    for tx in (10, 12, 14, 16, 18, 20):
        cv.set(tx, 16, dwood[1])

    # Warm glowing service window opening (x=7..24, y=17..21)
    cv.fill_area(7, 17, 24, 21, dwood[1])
    cv.fill_area(8, 17, 23, 21, yel[4])
    cv.fill_area(9, 17, 20, 20, yel[5])
    cv.fill_area(10, 18, 17, 19, crm[6])  # bright interior gaslamp core
    cv.hspan(8, 23, 21, org[4])
    # Brass arched mullions & stacked merchandise silhouettes inside window
    cv.vspan(11, 17, 21, yel[2])
    cv.vspan(20, 17, 21, yel[2])
    cv.set(8, 17, dwood[2])
    cv.set(23, 17, dwood[2])
    # Small silhouette of vendor / ticket dispenser inside center pane
    cv.fill_area(15, 19, 17, 21, org[2])
    cv.set(16, 18, org[1])

    # Protruding walnut & brass customer counter shelf (x=4..27, y=22..23)
    cv.set(3, 22, dwood[0])
    cv.hspan(4, 20, 22, cedar[5])
    cv.hspan(21, 27, 22, cedar[4])
    cv.set(28, 22, dwood[0])
    cv.set(3, 23, dwood[0])
    cv.hspan(4, 20, 23, yel[3])  # brass edge trim on counter
    cv.hspan(21, 27, 23, wood[2])
    cv.set(28, 23, dwood[0])

    # Neatly stacked newspapers resting on left side of counter (x=6..9, y=20..22)
    cv.fill_area(6, 20, 9, 22, crm[5])
    cv.hspan(6, 9, 20, crm[6])
    cv.set(7, 20, stone[2])
    cv.set(8, 20, stone[2])
    cv.hspan(6, 9, 22, crm[3])

    # Lower green painted wood wainscot panels (y=24..28, x=5..26)
    cv.hspan(5, 26, 24, mid[0])  # under-counter shadow
    # Three recessed panels
    for px0, px1, lit_c, fill_c in (
        (7, 11, mid[3], mid[2]),
        (13, 18, mid[3], mid[2]),
        (20, 24, mid[2], mid[1]),
    ):
        cv.fill_area(px0, 25, px1, 28, mid[0])
        cv.fill_area(px0 + 1, 25, px1 - 1, 27, fill_c)
        cv.hspan(px0 + 1, px1 - 1, 25, lit_c)
    # Subtle brass medallion / muted parchment notice on center wainscot panel
    cv.fill_area(14, 26, 17, 27, yel[2])
    cv.hspan(14, 16, 26, yel[4])

    return cv


# ---------------------------------------------------------------------------
# 5. sp-lab-bench (48x32): 실험대(플라스크·증류기·놋쇠 버너)
# ---------------------------------------------------------------------------
def draw_sp_lab_bench() -> Canvas:
    cv = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    pav = P["pavement"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    yel = P["yellow"]
    org = P["orange"]
    glass = P["glass"]
    grn = P["green"]
    red = P["red"]
    blu = P["blue"]
    pnk = P["pink"]
    crm = P["cream"]
    white = P["white"]
    teal = P["teal"]

    # Ground contact shadow
    cv.hspan(4, 46, 30, kuro[0])
    cv.hspan(5, 45, 31, kuro[0])

    # --- 1) Victorian Walnut & Slate Laboratory Bench (x=2..45, y=11..29) ---
    # 3/4 Tabletop (y=11..17 -> 7px deep horizontal slab + y=18 front edge + y=19 shadow)
    cv.hspan(3, 44, 11, dwood[0])
    for y in range(12, 18):
        cv.set(2, y, dwood[0])
        cv.set(45, y, dwood[0])
        # Walnut perimeter frame
        cv.set(3, y, cedar[4])
        cv.set(44, y, wood[3])
        # Dark chemical-resistant slate insert (x=4..43)
        for x in range(4, 44):
            c = pav[3] if (x + y < 38) else (pav[2] if x < 34 else pav[1])
            cv.set(x, y, c)
    cv.hspan(3, 44, 12, cedar[4])  # back wood frame rim
    # Subtle slate slab joint & surface shadow spots under apparatus
    cv.vspan(24, 13, 17, pav[1])
    cv.hspan(7, 14, 15, pav[1])
    cv.hspan(17, 33, 15, pav[1])
    cv.hspan(36, 42, 14, pav[1])

    # Brass corner reinforcement plates on tabletop corners
    for cx0, cy0 in ((2, 11), (43, 11), (2, 17), (43, 17)):
        cv.fill_area(cx0, cy0, cx0 + 2, cy0 + 1, yel[4] if cx0 < 20 else yel[3])
    cv.set(2, 11, dwood[0])
    cv.set(45, 11, dwood[0])

    # Front walnut lip (y=18) + 1px under-table shadow (y=19)
    cv.set(2, 18, dwood[0])
    cv.hspan(3, 30, 18, cedar[5])
    cv.hspan(31, 44, 18, cedar[4])
    cv.set(45, 18, dwood[0])
    for rx in (4, 15, 32, 43):
        cv.set(rx, 18, yel[5] if rx < 25 else yel[4])
    cv.hspan(2, 45, 19, dwood[0])

    # Lower Cabinetry & Center Open Pipe/Shelf Bay (y=20..29)
    # Left cabinet bay (x=3..15, y=20..29)
    cv.fill_area(3, 20, 15, 29, dwood[0])
    cv.fill_area(4, 20, 14, 28, wood[3])
    # Top drawer (y=20..22)
    cv.fill_area(5, 20, 13, 21, wood[4])
    cv.hspan(5, 13, 22, dwood[1])
    cv.hspan(8, 10, 21, yel[4])  # brass drawer pull
    # Lower cabinet door (y=23..28)
    cv.fill_area(5, 23, 13, 28, wood[2])
    cv.fill_area(6, 24, 12, 27, wood[3])
    cv.set(12, 25, yel[4])  # brass knob

    # Center recessed knee-space / reagent shelf & copper gas manifold (x=16..31, y=20..28)
    cv.fill_area(16, 20, 31, 27, dwood[1])
    # Horizontal copper gas pipe under bench top (y=21) + red shutoff valve wheel
    cv.hspan(16, 31, 21, org[4])
    cv.hspan(16, 31, 22, org[1])
    cv.fill_area(22, 20, 24, 22, red[3])
    cv.set(22, 20, red[4])
    cv.set(23, 21, yel[4])
    # Lower wooden stretcher shelf (y=27..28, x=16..31)
    cv.hspan(16, 31, 27, cedar[3])
    cv.hspan(16, 31, 28, dwood[0])
    # Two stoneware & glass reagent bottles on lower shelf
    cv.fill_area(18, 23, 20, 26, crm[4])
    cv.vspan(18, 24, 26, crm[5])
    cv.set(19, 22, wood[3])  # cork
    cv.fill_area(26, 23, 29, 26, teal[2])
    cv.vspan(27, 24, 26, teal[4])
    cv.hspan(27, 28, 22, crm[4])

    # Right apothecary drawer bank (x=32..44, y=20..29)
    cv.fill_area(32, 20, 44, 29, dwood[0])
    cv.fill_area(33, 20, 43, 28, wood[2])
    for dy in (20, 23, 26):
        cv.fill_area(34, dy, 42, dy + 1, wood[3])
        cv.hspan(34, 40, dy, wood[4])
        cv.hspan(34, 42, dy + 2, dwood[1])
        cv.hspan(37, 39, dy + 1, yel[4])  # brass label pull

    # Cast-iron bench feet touching floor (y=29..30)
    for fx in (3, 4, 14, 15, 32, 33, 43, 44):
        cv.set(fx, 29, kuro[2] if fx % 2 == 1 else kuro[0])
        cv.set(fx, 30, kuro[0])

    # --- 2) Tabletop Apparatus (Left: Brass Burner + Iron Tripod + Emerald Boiling Flask) ---
    # Brass spirit/gas burner (x=9..12, y=13..15) + flame (y=11..12)
    cv.hspan(9, 12, 15, yel[2])
    cv.hspan(9, 11, 14, yel[4])
    cv.set(12, 14, yel[2])
    cv.set(10, 13, yel[5])
    cv.set(11, 13, yel[3])
    # Blue-gold burner flame
    cv.set(10, 12, glass[5])
    cv.set(11, 12, yel[5])
    cv.set(10, 11, yel[5])
    cv.set(11, 11, org[4])
    # Wrought-iron tripod stand around burner (x=7..14, y=10..15)
    cv.hspan(7, 14, 10, kuro[1])
    cv.vspan(7, 11, 15, kuro[1])
    cv.vspan(14, 11, 15, kuro[0])

    # Round-bottom glass flask on tripod (cx=10.5, cy=7, r=3.4 + neck y=2..4)
    cv.fill_area(10, 2, 11, 4, glass[4])
    cv.set(9, 1, dwood[0])
    cv.set(10, 1, cedar[4])  # cork stopper
    cv.set(11, 1, wood[2])
    cv.set(12, 1, dwood[0])
    cv.vspan(9, 2, 3, glass[1])
    cv.vspan(12, 2, 3, glass[1])
    cv.set(10, 2, glass[6])
    for fy in range(4, 11):
        for fx in range(7, 15):
            d = math.hypot(fx - 10.5, fy - 7.0)
            if d <= 3.6:
                if d > 2.6:
                    cv.set(fx, fy, glass[1])
                elif fy >= 7:
                    # Bubbling glowing emerald elixir in lower hemisphere
                    cv.set(fx, fy, grn[5] if (fx + fy) % 3 == 0 else grn[4])
                else:
                    cv.set(fx, fy, glass[5] if fx <= 10 else glass[3])
    cv.set(9, 6, white[6])  # crisp glass specular gleam

    # --- 3) Tabletop Apparatus (Center: Copper Alembic Retort + Spiral Condenser + Beaker) ---
    # Copper distillation vessel on left-center (x=17..22, y=6..15)
    cv.hspan(17, 22, 15, kuro[1])  # stand ring
    for ay in range(7, 15):
        cv.set(17, ay, wood[0])
        cv.set(18, ay, org[4] if ay < 12 else org[3])
        cv.set(19, ay, org[5] if ay < 10 else org[4])
        cv.set(20, ay, org[3])
        cv.set(21, ay, org[2])
        cv.set(22, ay, wood[0])
    # Copper dome cap (y=5..6)
    cv.hspan(18, 21, 5, wood[0])
    cv.set(18, 6, org[4])
    cv.set(19, 6, org[5])
    cv.set(20, 6, org[4])
    cv.set(21, 6, org[2])
    # Tiny pressure gauge dial on copper alembic front (x=19..20, y=9..10)
    cv.set(19, 9, yel[4])
    cv.set(20, 9, white[6])
    cv.set(19, 10, white[5])
    cv.set(20, 10, red[3])  # gauge needle

    # Curved copper swan-neck vapor tube arcing from (20, 4) across y=2..3 to condenser (27, 4)
    for gx, gy, gc in (
        (19, 4, org[4]), (20, 4, org[5]),
        (20, 3, org[5]), (21, 2, org[5]), (22, 2, org[5]), (23, 2, org[4]),
        (24, 2, org[4]), (25, 2, org[4]), (26, 3, org[4]), (27, 4, org[3]),
        (21, 3, org[2]), (22, 3, org[2]), (23, 3, org[2]), (24, 3, org[2]), (25, 3, org[2]),
    ):
        cv.set(gx, gy, gc)
    # Outline top of gooseneck
    cv.hspan(21, 25, 1, wood[0])

    # Tall brass ring-stand supporting condenser (x=24, y=3..15)
    cv.hspan(23, 25, 15, yel[2])
    cv.vspan(24, 4, 14, yel[3])
    cv.hspan(24, 27, 7, kuro[2])  # clamp arm

    # Glass & copper spiral Liebig condenser column (x=26..29, y=4..12)
    cv.fill_area(26, 4, 29, 12, glass[1])
    for cy in range(4, 13):
        if cy % 2 == 1:
            # Copper cooling coil turn inside glass jacket
            cv.set(27, cy, org[5])
            cv.set(28, cy, org[3])
        else:
            cv.set(27, cy, glass[6])
            cv.set(28, cy, glass[4])
    # Drip spout into receiving Erlenmeyer flask (x=30..34, y=10..15)
    cv.set(29, 12, glass[5])
    cv.set(30, 12, yel[5])
    # Receiving glass flask with warm amber distillate
    cv.set(31, 10, glass[1])
    cv.set(32, 10, glass[5])
    cv.set(33, 10, glass[1])
    cv.set(31, 11, glass[1])
    cv.set(32, 11, glass[6])
    cv.set(33, 11, glass[1])
    for rx in range(30, 35):
        cv.set(rx, 12, glass[1] if rx in (30, 34) else glass[4])
        cv.set(rx, 13, glass[1] if rx in (30, 34) else yel[5])
        cv.set(rx, 14, glass[1] if rx in (30, 34) else org[4])
    cv.hspan(30, 34, 15, glass[1])

    # --- 4) Tabletop Apparatus (Right: Wooden Test-Tube Rack & Open Lab Notebook) ---
    # Wooden rack (x=36..43, y=9..14)
    cv.hspan(36, 43, 9, cedar[4])
    cv.hspan(36, 43, 13, wood[3])
    cv.vspan(36, 9, 14, wood[2])
    cv.vspan(43, 9, 14, dwood[1])
    # 3 colorful glass reagent vials (x=37, 39, 41, y=5..12) with cork stoppers & glass outline
    for vx, liq_hi, liq_lo in (
        (37, red[4], red[2]),
        (39, blu[5], blu[3]),
        (41, pnk[4], pnk[2]),
    ):
        cv.set(vx, 5, cedar[3])
        cv.set(vx, 6, glass[6])
        cv.set(vx, 7, glass[4])
        cv.set(vx, 8, glass[5])
        cv.set(vx, 10, liq_hi)
        cv.set(vx, 11, liq_hi)
        cv.set(vx, 12, liq_lo)

    # Open lab journal lying flat in 3/4 on front-right corner of bench (x=34..40, y=14..16)
    cv.fill_area(34, 14, 40, 16, wood[1])
    cv.fill_area(35, 14, 36, 15, crm[6])
    cv.fill_area(38, 14, 39, 15, crm[5])
    cv.vspan(37, 14, 15, crm[2])  # book spine crease

    return cv


# ---------------------------------------------------------------------------
# 6. sp-mooring-mast (32x96): 비행선 계류탑(무쇠 격자탑 + 꼭대기 원판 발판 + 놋쇠 계류 원뿔)
# ---------------------------------------------------------------------------
def draw_sp_mooring_mast() -> Canvas:
    cv = Canvas(32, 96)
    kuro = P["kuro"]
    steel = P["steel"]
    conc = P["concrete"]
    stone = P["stone"]
    yel = P["yellow"]
    org = P["orange"]
    red = P["red"]
    wood = P["wood"]
    cedar = P["cedar"]

    # Ground contact shadow
    cv.hspan(4, 30, 94, kuro[0])
    cv.hspan(6, 29, 95, kuro[0])
    cv.set(30, 93, kuro[0])

    # --- 1) Anchored Stone & Iron Base Pedestal (y=79..93, x=2..29) ---
    # Bottom wide stone step (y=92..93, x=2..29)
    cv.hspan(2, 29, 93, stone[0])
    cv.set(2, 92, stone[0])
    cv.set(29, 92, stone[0])
    cv.hspan(3, 18, 92, conc[5])
    cv.hspan(19, 28, 92, conc[3])

    # Dressed stone pedestal front wall (y=85..91, x=3..28)
    for y in range(85, 92):
        cv.set(3, y, stone[0])
        cv.set(28, y, stone[0])
        for x in range(4, 28):
            cv.set(x, y, conc[3] if x < 17 else conc[2])
    cv.hspan(4, 27, 85, conc[0])  # under-lip shadow
    cv.hspan(4, 27, 88, conc[1])  # masonry joint
    cv.vspan(8, 86, 91, conc[1])
    cv.vspan(23, 86, 91, conc[1])

    # Arched riveted-iron passenger/machinery boarding door at base center (x=12..19, y=86..92)
    cv.fill_area(12, 87, 19, 92, kuro[0])
    cv.hspan(13, 18, 86, kuro[0])
    cv.fill_area(13, 87, 18, 91, kuro[2])
    cv.vspan(14, 87, 91, steel[2])
    # Brass porthole & latch wheel on iron door
    cv.fill_area(15, 88, 16, 89, yel[4])
    cv.set(15, 88, yel[5])
    cv.set(17, 90, yel[4])
    # Flanking small warm amber bulls-eye lamps on stone piers
    for lx in (9, 22):
        cv.set(lx, 88, yel[5])
        cv.set(lx, 89, org[3])

    # 3/4 Top stone foundation slab (y=79..83 -> 5px top plane + y=84 bright lip)
    cv.hspan(4, 27, 79, stone[0])
    for y in range(80, 84):
        cv.set(3, y, stone[0])
        cv.set(28, y, stone[0])
        for x in range(4, 28):
            cv.set(x, y, conc[4] if x < 18 else conc[3])
    cv.set(3, 84, stone[0])
    cv.hspan(4, 18, 84, conc[6])
    cv.hspan(19, 27, 84, conc[4])
    cv.set(28, 84, stone[0])

    # --- 2) Tapering Riveted Cast-Iron Lattice Tower Shaft (y=26..81) ---
    def leg_x(y: int) -> tuple[int, int]:
        t = (y - 26.0) / (81.0 - 26.0)
        lx = int(round(9.0 - 4.0 * t))
        rx = int(round(22.0 + 4.0 * t))
        return lx, rx

    # Back lattice braces & back legs (drawn darker first for true 3D open lattice depth)
    girder_ys = [28, 39, 51, 63, 75, 80]
    for i in range(len(girder_ys) - 1):
        y0, y1 = girder_ys[i], girder_ys[i + 1]
        lx0, rx0 = leg_x(y0)
        lx1, rx1 = leg_x(y1)
        # Back-plane X-bracing slightly inset
        cv.line(lx0 + 2, y0 + 1, rx1 - 3, y1 - 1, kuro[1])
        cv.line(rx0 - 3, y0 + 1, lx1 + 2, y1 - 1, kuro[1])

    # Central vertical copper/brass hydrogen & steam riser pipe + iron rung ladder (y=26..80)
    for y in range(26, 81):
        # Maintenance ladder (x=13..14)
        if y % 3 == 0:
            cv.set(13, y, steel[2])
            cv.set(14, y, steel[2])
        cv.set(12, y, kuro[2])
        # Gleaming copper/brass fuel & steam mast pipe (x=15..17)
        cv.set(15, y, org[5] if y % 8 != 0 else yel[5])
        cv.set(16, y, org[3] if y % 8 != 0 else yel[3])
        cv.set(17, y, kuro[0])

    # Front open X-bracing diagonals in each truss bay (leaving transparent sky holes!)
    for i in range(len(girder_ys) - 1):
        y0, y1 = girder_ys[i], girder_ys[i + 1]
        lx0, rx0 = leg_x(y0)
        lx1, rx1 = leg_x(y1)
        cv.line(lx0 + 1, y0 + 1, rx1 - 1, y1 - 1, kuro[2])
        cv.line(lx0 + 1, y0 + 2, rx1 - 2, y1 - 1, steel[3])
        cv.line(rx0 - 1, y0 + 1, lx1 + 1, y1 - 1, kuro[2])
        cv.line(rx0 - 2, y0 + 1, lx1 + 1, y1 - 2, steel[2])

    # Left & Right main angled cast-iron corner legs (y=26..81)
    for y in range(26, 82):
        lx, rx = leg_x(y)
        # Left leg (lit)
        cv.set(lx - 1, y, kuro[0])
        cv.set(lx, y, steel[4])
        cv.set(lx + 1, y, kuro[2])
        # Right leg (shaded)
        cv.set(rx - 1, y, steel[2])
        cv.set(rx, y, kuro[1])
        cv.set(rx + 1, y, kuro[0])

    # Horizontal riveted steel ring-girders + brass gusset rivets
    for gy in (39, 51, 63, 75):
        lx, rx = leg_x(gy)
        cv.hspan(lx - 1, rx + 1, gy - 1, kuro[0])
        cv.hspan(lx, rx, gy, steel[3])
        cv.hspan(lx, (lx + rx) // 2, gy, steel[4])
        cv.hspan(lx - 1, rx + 1, gy + 1, kuro[1])
        cv.set(lx + 1, gy, yel[4])
        cv.set(rx - 1, gy, yel[3])

    # Mid-tower brass valve box & pressure gauge at y=50..53
    cv.fill_area(14, 49, 18, 52, yel[2])
    cv.set(15, 50, P["white"][6])
    cv.set(16, 50, red[4])
    cv.set(19, 50, red[3])  # red handwheel

    # Four flanged cast-iron anchor boots bolted onto the stone top slab (y=80..82)
    cv.fill_area(4, 80, 7, 82, kuro[2])
    cv.set(5, 81, yel[4])
    cv.set(6, 81, yel[3])
    cv.fill_area(24, 80, 27, 82, kuro[1])
    cv.set(25, 81, yel[3])
    cv.set(26, 81, yel[2])

    # Curved cast-iron corbel brackets supporting overhanging circular platform (y=24..29)
    cv.line(5, 24, 9, 29, kuro[0])
    cv.line(6, 24, 10, 29, steel[3])
    cv.line(26, 24, 22, 29, kuro[0])
    cv.line(25, 24, 21, 29, kuro[2])
    cv.hspan(8, 23, 26, kuro[1])

    # --- 3) Circular Observation & Boarding Platform (cx=15.5, cy=19.5, rx=12.5, ry=4.5) ---
    # Back perimeter safety railing arc (y=12..16, x=4..27)
    for x in range(4, 28):
        nx = (x - 15.5) / 12.2
        if abs(nx) <= 1.0:
            ry_back = int(round(19.0 - 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            top_y = ry_back - 3
            cv.set(x, top_y, yel[4] if x < 18 else yel[3])
            if x % 3 == 0:
                cv.vspan(x, top_y + 1, ry_back, kuro[2])

    # Platform vertical steel drum rim (shifted +2px down from top ellipse)
    for y in range(15, 26):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.5
            ny = (y - 21.2) / 4.3
            if nx * nx + ny * ny <= 1.0:
                cv.set(x, y, kuro[0] if ny > 0.82 else (steel[2] if x < 16 else kuro[2]))

    # Wide 3/4 Elliptical Boarding Platform Deck Surface (9px tall visible top plane y=15..23!)
    for y in range(15, 24):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.5
            ny = (y - 19.2) / 4.3
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.84:
                    c = kuro[0] if ny < -0.5 else (steel[4] if x < 17 else steel[2])
                elif d > 0.36:
                    # Wooden boarding walkway planks inlaid on steel deck
                    c = cedar[4] if (x < 17 and y % 2 == 0) else (wood[4] if y % 2 == 0 else wood[3])
                else:
                    c = steel[3] if x < 17 else kuro[3]
                cv.set(x, y, c)

    # Rivets & warning beacons around platform drum front edge (y=24..25)
    for rx in (7, 11, 15, 20, 24):
        cv.set(rx, 24, yel[4] if rx != 15 else red[4])

    # Front curved brass handrail & iron balusters (wrapping front ellipse arc!)
    for x in range(3, 29):
        nx = (x - 15.5) / 12.4
        if abs(nx) <= 1.0:
            deck_y = int(round(19.2 + 4.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            rail_y = deck_y - 3
            if deck_y >= 19:
                cv.set(x, rail_y, yel[5] if x < 16 else yel[3])
                if x in (4, 7, 11, 15, 20, 24, 27):
                    cv.vspan(x, rail_y + 1, deck_y, kuro[1])

    # --- 4) Apex Brass Mooring Cone & Gimbaled Docking Turret (y=1..19, cx=15.5) ---
    # Steel shock-absorber turret cylinder on deck center (x=11..20, y=13..19, curved base)
    for y in range(13, 19):
        cv.set(11, y, kuro[0])
        cv.set(12, y, steel[3])
        cv.set(13, y, steel[4])
        cv.set(14, y, steel[3])
        cv.set(15, y, kuro[3])
        cv.set(16, y, kuro[2])
        cv.set(17, y, kuro[2])
        cv.set(18, y, kuro[1])
        cv.set(19, y, kuro[1])
        cv.set(20, y, kuro[0])
    cv.set(12, 18, kuro[0])
    cv.set(19, 18, kuro[0])
    cv.hspan(13, 18, 19, kuro[0])

    # 3/4 Elliptical Brass Docking Collar Flange (y=10..13, x=10..21)
    cv.hspan(12, 19, 10, kuro[0])
    cv.set(10, 11, kuro[0])
    cv.hspan(11, 16, 11, yel[5])
    cv.hspan(17, 20, 11, yel[3])
    cv.set(21, 11, kuro[0])
    cv.set(10, 12, kuro[0])
    cv.hspan(11, 16, 12, yel[4])
    cv.hspan(17, 20, 12, yel[2])
    cv.set(21, 12, kuro[0])
    cv.hspan(11, 20, 13, org[1])

    # Side copper hydraulic buffer pistons (x=9..10 and x=21..22, y=13..17)
    cv.vspan(10, 13, 17, org[4])
    cv.vspan(21, 13, 17, org[2])

    # Gleaming Tapered Brass Mooring Cone (y=4..10) + Glowing Aviation Beacon Tip (y=1..3)
    cone_rows = [
        (4, 14, 17),
        (5, 14, 17),
        (6, 13, 18),
        (7, 13, 18),
        (8, 12, 19),
        (9, 12, 19),
        (10, 12, 19),
    ]
    for y, x0, x1 in cone_rows:
        cv.set(x0, y, wood[0])
        cv.set(x1, y, wood[0])
        for x in range(x0 + 1, x1):
            if x <= 14:
                c = yel[5]
            elif x <= 16:
                c = yel[4]
            else:
                c = yel[2]
            cv.set(x, y, c)
    # Glowing ruby/amber beacon tip at very top (x=15..16, y=1..3)
    cv.set(15, 1, kuro[0])
    cv.set(16, 1, kuro[0])
    cv.set(14, 2, kuro[0])
    cv.set(15, 2, yel[5])
    cv.set(16, 2, red[4])
    cv.set(17, 2, kuro[0])
    cv.set(14, 3, kuro[0])
    cv.set(15, 3, red[4])
    cv.set(16, 3, red[3])
    cv.set(17, 3, kuro[0])

    return cv


# ---------------------------------------------------------------------------
# 7. sp-pillar-box (16x32): 빨강 무쇠 우체통(둥근 기둥, 넓은 둥근 뚜껑이 위에서 보인다)
# ---------------------------------------------------------------------------
def draw_sp_pillar_box() -> Canvas:
    cv = Canvas(16, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    red = P["red"]
    mapl = P["maple"]
    yel = P["yellow"]
    crm = P["cream"]
    stone = P["stone"]

    # Ground contact shadow
    cv.hspan(4, 14, 30, kuro[0])
    cv.hspan(5, 13, 31, kuro[0])
    cv.set(14, 29, kuro[0])

    # --- 1) Curved Dark Cast-Iron Base Skirt (x=2..13, y=26..30) ---
    for y in range(26, 30):
        cv.set(2, y, kuro[0])
        cv.set(3, y, kuro[2])
        cv.set(4, y, steel[3] if y == 27 else kuro[3])
        cv.set(5, y, steel[3])
        cv.set(6, y, kuro[3])
        cv.set(7, y, kuro[2])
        cv.set(8, y, kuro[2])
        cv.set(9, y, kuro[1])
        cv.set(10, y, kuro[1])
        cv.set(11, y, kuro[1])
        cv.set(12, y, kuro[0])
        cv.set(13, y, kuro[0])
    # Curved elliptical base bottom (not a flat line!)
    cv.set(2, 29, (0, 0, 0, 0))
    cv.set(13, 29, kuro[0])
    cv.set(3, 29, kuro[0])
    cv.set(12, 29, kuro[0])
    cv.hspan(4, 11, 30, kuro[0])

    # --- 2) Cylindrical Red Cast-Iron Column (x=3..12, y=11..26) ---
    col_ramp = [
        mapl[0],  # x=3 left outline
        red[2],   # x=4 reflected edge
        red[4],   # x=5 lit highlight
        red[4],   # x=6 lit highlight
        red[3],   # x=7 mid vermilion
        red[2],   # x=8 mid crimson
        mapl[3],  # x=9 shaded red
        mapl[2],  # x=10 core shadow
        mapl[1],  # x=11 deep shadow
        mapl[0],  # x=12 right outline
    ]
    for y in range(11, 27):
        for idx, c in enumerate(col_ramp):
            cv.set(3 + idx, y, c)
    # Curved transition into dark iron base at y=26
    cv.hspan(4, 11, 26, mapl[1])
    cv.hspan(5, 8, 26, red[2])

    # Under-cap cast shadow (y=11) + decorative brass neck ring (y=12)
    cv.hspan(3, 12, 11, mapl[0])
    cv.set(3, 12, mapl[0])
    cv.set(4, 12, yel[3])
    cv.set(5, 12, yel[5])
    cv.set(6, 12, yel[5])
    cv.set(7, 12, yel[4])
    cv.set(8, 12, yel[3])
    cv.set(9, 12, yel[2])
    cv.set(10, 12, yel[2])
    cv.set(11, 12, yel[1])
    cv.set(12, 12, mapl[0])

    # Brass-hooded mail aperture slot (x=5..10, y=14..15)
    cv.hspan(5, 8, 14, yel[5])
    cv.hspan(9, 10, 14, yel[3])
    cv.hspan(5, 10, 15, kuro[0])

    # Cream collection times notice card (x=6..9, y=17..19)
    cv.fill_area(6, 17, 9, 19, crm[5])
    cv.set(6, 17, crm[6])
    cv.set(7, 18, stone[2])
    cv.set(8, 18, stone[2])

    # Embossed brass steampunk gear/crown cipher (x=6..9, y=21..23) + brass lock keyhole
    cv.set(7, 21, yel[5])
    cv.set(8, 21, yel[4])
    cv.set(6, 22, yel[4])
    cv.set(7, 22, yel[3])
    cv.set(8, 22, yel[4])
    cv.set(9, 22, yel[2])
    cv.set(7, 23, yel[3])
    cv.set(8, 23, yel[2])
    cv.set(10, 19, yel[4])  # small brass lock escutcheon

    # --- 3) Wide Circular Domed Red Cap Seen from 3/4 Above (x=2..13, y=5..10 -> 6px ellipse!) ---
    cv.hspan(5, 10, 4, mapl[0])
    # y=5..9 wide overhanging elliptical red lid top
    cap_rows = [
        (5, 3, 12, [red[4], red[5], red[5], red[4], red[4], red[3], red[2], mapl[2]]),
        (6, 2, 13, [red[4], red[5], red[5], red[5], red[4], red[4], red[3], red[3], red[2], mapl[2]]),
        (7, 2, 13, [red[3], red[4], red[5], red[4], red[4], red[3], red[3], red[2], mapl[3], mapl[2]]),
        (8, 2, 13, [red[3], red[4], red[4], red[4], red[3], red[3], red[2], mapl[3], mapl[2], mapl[1]]),
        (9, 2, 13, [red[2], red[4], red[4], red[4], red[4], red[3], red[2], mapl[2], mapl[1], mapl[1]]),
    ]
    for y, x0, x1, cols in cap_rows:
        cv.set(x0, y, mapl[0])
        cv.set(x1, y, mapl[0])
        for idx, c in enumerate(cols):
            cv.set(x0 + 1 + idx, y, c)
    # y=10 curved underside front rim of overhanging circular lid
    cv.set(2, 10, (0, 0, 0, 0))
    cv.set(13, 10, (0, 0, 0, 0))
    cv.set(3, 10, mapl[0])
    cv.hspan(4, 11, 10, mapl[1])
    cv.hspan(5, 8, 10, red[2])
    cv.set(12, 10, mapl[0])

    # Top brass acorn finial knob centered on the circular cap (x=7..8, y=2..5)
    cv.set(7, 2, kuro[0])
    cv.set(8, 2, kuro[0])
    cv.set(6, 3, kuro[0])
    cv.set(7, 3, yel[5])
    cv.set(8, 3, yel[4])
    cv.set(9, 3, kuro[0])
    cv.set(7, 4, yel[4])
    cv.set(8, 4, yel[2])
    cv.hspan(6, 9, 5, mapl[1])  # tiny shadow of finial on dome top

    return cv


# ---------------------------------------------------------------------------
# 8. sp-plane-tree (32x48): 그을린 플라타너스(무쇠 나무 울 + 흙 둘레)
# ---------------------------------------------------------------------------
def draw_sp_plane_tree() -> Canvas:
    cv = Canvas(32, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    conc = P["concrete"]
    stone = P["stone"]
    soil = P["soil"]
    earth = P["earth"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    fol = P["foliage"]
    moss = P["moss"]
    mid = P["midori"]
    straw = P["straw"]
    yel = P["yellow"]

    # --- 1) Ground Canopy Shadow + Curb Ring + Visible Dark Soil Bed (y=36..47) ---
    # Opaque 2-step ground shadow (shifted down-right)
    for y in range(40, 48):
        for x in range(4, 30):
            nx = (x - 17.0) / 12.2
            ny = (y - 43.3) / 3.8
            if nx * nx + ny * ny <= 1.0:
                cv.set(x, y, kuro[0])

    # Stone & iron curb ring on ground (cx=15.5, cy=42.0, rx=10.5, ry=3.6)
    for y in range(38, 47):
        for x in range(4, 27):
            nx = (x - 15.5) / 10.5
            ny = (y - 42.0) / 3.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.78:
                    cv.set(x, y, stone[0] if y >= 44 else (conc[4] if x < 16 else conc[2]))
                else:
                    # Exposed dark earth ring around tree roots ("흙 둘레")
                    if (x * 3 + y * 5) % 4 == 0:
                        sc = earth[1]
                    elif x < 16 and y < 42:
                        sc = soil[3]
                    else:
                        sc = soil[1] if x > 17 else soil[2]
                    cv.set(x, y, sc)

    # Rear half of wrought-iron tree guard cage (behind trunk, y=34..39)
    for x in range(7, 25):
        nx = (x - 15.5) / 8.8
        if abs(nx) <= 1.0:
            ry = int(round(38.5 - 2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            cv.set(x, ry, kuro[2])
            if x in (8, 11, 20, 23):
                cv.vspan(x, ry, ry + 3, kuro[1])

    # --- 2) Mottled London Plane Trunk & Soot-Stained Bark (x=12..19, y=25..42) ---
    # Forking upper branches peeking under boughs (y=24..28)
    cv.line(14, 28, 9, 23, dwood[1])
    cv.line(14, 27, 10, 23, wood[3])
    cv.line(17, 28, 22, 23, dwood[0])
    cv.line(17, 27, 21, 23, wood[2])

    # Organic vertical/irregular exfoliating bark islands on London plane trunk
    light_bark_patches = {
        (14, 30), (14, 31), (15, 31), (14, 32),
        (15, 34), (16, 34), (15, 35),
        (14, 36), (14, 37), (14, 38),
        (16, 30), (16, 31),
    }
    for y in range(26, 42):
        flare = 1 if y >= 39 else 0
        x0 = 13 - flare
        x1 = 18 + flare
        cv.set(x0, y, dwood[0])
        cv.set(x1, y, kuro[0])
        for x in range(x0 + 1, x1):
            if y >= 38 and x >= 16:
                c = kuro[1]  # soot-darkened lower trunk
            elif y <= 28:
                c = dwood[1]  # canopy shadow under leaves
            elif (x, y) in light_bark_patches:
                c = stone[4] if x == 14 else cedar[4]
            elif x <= 15:
                c = wood[3] if (x + y // 2) % 3 != 0 else conc[3]
            else:
                c = wood[2] if y < 36 else kuro[2]
            cv.set(x, y, c)

    # Front half of ornate wrought-iron tree guard fence ("무쇠 나무 울", y=38..45)
    for x in range(6, 26):
        nx = (x - 15.5) / 9.2
        if abs(nx) <= 1.0:
            base_y = int(round(41.8 + 3.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            top_y = base_y - 4
            # Curved wrought-iron hoop rail
            cv.set(x, top_y, steel[4] if x < 16 else kuro[3])
            # Vertical iron pickets with open gaps showing the dark soil behind!
            if x in (7, 10, 13, 16, 19, 22, 24):
                cv.vspan(x, top_y + 1, base_y, kuro[1] if x > 16 else kuro[2])
                cv.set(x, top_y - 1, yel[4] if x < 17 else yel[2])  # tiny brass spear finial

    # --- 3) Multi-Clustered Soot-Singed Plane-Tree Canopy (NO lollipop spheres!) ---
    # 8 distinct irregular leaf boughs with jagged leaf-cluster edges & deep crevices
    boughs = [
        # (cx, cy, rx, ry, tier) - back/lower boughs first, sunlit upper-left front boughs last
        (8.0, 21.5, 6.2, 5.2, "low_left"),
        (23.5, 21.0, 6.5, 5.5, "low_right"),
        (15.5, 23.0, 6.8, 4.8, "low_front"),
        (23.0, 12.5, 6.8, 6.0, "mid_right"),
        (16.0, 6.5, 6.8, 5.2, "top_crown"),
        (8.0, 12.5, 6.8, 5.8, "upper_left"),
        (18.5, 16.5, 6.4, 5.2, "mid_right_front"),
        (12.5, 15.0, 6.6, 5.5, "sun_heart"),
    ]

    def leaf_scallop(x: int, y: int, cx: float, cy: float, rx: float, ry: float) -> float:
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        ang = math.atan2(dy, dx)
        # Deterministic organic 2-4px leaf-cluster bumps (NOT smooth ellipse!)
        bump = (
            0.14 * math.sin(ang * 5.0 + cx)
            + 0.10 * math.cos(ang * 9.0 - cy)
            + (0.05 if ((x // 2 + y // 2) % 2 == 0) else -0.04)
        )
        return math.hypot(dx, dy) - bump

    for cx, cy, rx, ry, tier in boughs:
        x_min = max(1, int(cx - rx - 3))
        x_max = min(30, int(cx + rx + 3))
        y_min = max(1, int(cy - ry - 3))
        y_max = min(30, int(cy + ry + 3))

        mask: set[tuple[int, int]] = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if leaf_scallop(x, y, cx, cy, rx, ry) <= 1.0:
                    mask.add((x, y))

        # Deep crevice shadow around lower/right bough separation + outer dark foliage outline
        for (x, y) in mask:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in mask:
                    if cv.get(nx, ny)[3] == 0:
                        cv.set(nx, ny, fol[0])
                    elif ny >= y or nx >= x:
                        # Deep interior bough-pocket crevice shadow
                        cv.set(nx, ny, mid[0] if tier != "low_right" else fol[0])

        # Clustered 2~3px leaf pockets inside each bough (olive/moss + soot-singed bronze tips)
        for (x, y) in mask:
            lx = (x - cx) / rx
            ly = (y - cy) / ry
            # Local upper-left illumination within this bough + global crown light
            local_lit = -0.65 * lx - 0.75 * ly
            global_lit = -0.55 * ((x - 15.5) / 14.0) - 0.65 * ((y - 15.0) / 14.0)
            score = 0.58 * local_lit + 0.42 * global_lit
            # 2x2 leaf clump texture (never 1px random noise)
            clump = ((x // 2) * 5 + (y // 2) * 3) % 5
            if clump == 0:
                score += 0.16
            elif clump == 3:
                score -= 0.16

            if tier in ("low_right", "low_front") and score > 0.28:
                score -= 0.25

            if score > 0.52:
                # Sunlit olive-sage or slightly singed autumn-bronze leaf cluster tip
                c = straw[3] if (x + y) % 7 == 0 else moss[4]
            elif score > 0.22:
                c = straw[2] if (clump == 1 and x < 12 and y < 10) else moss[3]
            elif score > -0.08:
                c = moss[2] if clump != 2 else mid[3]
            elif score > -0.36:
                c = moss[1] if clump % 2 == 0 else mid[2]
            else:
                # Soot-darkened underside foliage
                c = mid[1] if score > -0.55 else mid[0]
            cv.set(x, y, c)

    return cv


# ---------------------------------------------------------------------------
# 9. sp-planter (16x16): 무쇠 화분(둥근 통 — 흙이 위에서 넓게 보인다, 뒤쪽에 작은 관목)
# ---------------------------------------------------------------------------
def draw_sp_planter() -> Canvas:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    soil = P["soil"]
    earth = P["earth"]
    fol = P["foliage"]
    moss = P["moss"]
    yel = P["yellow"]
    org = P["orange"]

    # Ground contact shadow (down-right)
    cv.hspan(5, 14, 14, kuro[0])
    cv.hspan(6, 13, 15, kuro[0])
    cv.set(14, 13, kuro[0])

    # --- 1) Cylindrical Fluted Cast-Iron Tub Body (x=2..13, y=8..14) ---
    tub_cols = [
        kuro[0],   # x=2 outline
        steel[3],  # x=3 left highlight
        steel[4],  # x=4 bright rib
        kuro[3],   # x=5 flute shadow
        steel[3],  # x=6 rib
        kuro[3],   # x=7 mid
        kuro[2],   # x=8 flute
        kuro[3],   # x=9 rib
        kuro[1],   # x=10 shadow
        kuro[1],   # x=11 deep shadow
        kuro[0],   # x=12 core/outline
        kuro[0],   # x=13 right outline
    ]
    for y in range(8, 14):
        for idx, c in enumerate(tub_cols):
            cv.set(2 + idx, y, c)
    # Curved elliptical tub bottom (y=13..14)
    cv.set(2, 13, (0, 0, 0, 0))
    cv.set(13, 13, kuro[0])
    cv.set(3, 13, kuro[0])
    cv.set(12, 13, kuro[0])
    cv.hspan(4, 11, 14, kuro[0])

    # Riveted brass hoop strap around tub waist (y=11..12 curving slightly!)
    cv.set(3, 11, yel[4])
    cv.set(12, 11, yel[1])
    cv.hspan(4, 7, 12, yel[4])
    cv.set(5, 12, yel[5])
    cv.hspan(8, 11, 12, yel[2])

    # --- 2) Wide Open 3/4 Elliptical Rim & Broadly Visible Dark Soil Surface (y=3..9) ---
    # Back cast-iron rim arc (y=3..5, x=2..13)
    cv.hspan(4, 11, 3, kuro[0])
    cv.set(2, 4, kuro[0])
    cv.set(3, 4, steel[3])
    cv.set(12, 4, kuro[2])
    cv.set(13, 4, kuro[0])
    cv.set(1, 5, kuro[0])
    cv.set(2, 5, steel[4])
    cv.set(13, 5, kuro[2])
    cv.set(14, 5, kuro[0])
    cv.set(1, 6, kuro[0])
    cv.set(2, 6, steel[4])
    cv.set(13, 6, steel[2])
    cv.set(14, 6, kuro[0])
    cv.set(1, 7, kuro[0])
    cv.set(2, 7, steel[3])
    cv.set(13, 7, kuro[2])
    cv.set(14, 7, kuro[0])

    # Broadly visible 3/4 dark soil ellipse inside tub (x=3..12, y=4..8 -> 5px deep!)
    soil_grid = {
        4: [soil[1], soil[1], soil[2], soil[2], soil[2], soil[1], soil[1], soil[1], soil[0], soil[0]],
        5: [soil[1], soil[2], soil[3], earth[2], soil[3], soil[2], soil[2], soil[1], soil[1], soil[0]],
        6: [soil[2], soil[3], earth[2], soil[4], earth[1], soil[3], earth[1], soil[2], soil[1], soil[1]],
        7: [soil[2], earth[1], soil[3], soil[4], soil[3], earth[2], soil[3], soil[2], soil[2], soil[1]],
        8: [soil[1], soil[2], soil[3], earth[1], soil[3], soil[2], soil[2], soil[2], soil[1], soil[1]],
    }
    for sy, row_cols in soil_grid.items():
        for idx, sc in enumerate(row_cols):
            cv.set(3 + idx, sy, sc)

    # Rolled front elliptical cast-iron rim curving across y=8..9 + brass studs
    cv.set(2, 8, steel[4])
    cv.set(3, 8, steel[5])
    cv.set(12, 8, steel[2])
    cv.set(13, 8, kuro[2])
    cv.hspan(4, 7, 9, steel[5])
    cv.hspan(8, 10, 9, steel[3])
    cv.set(11, 9, kuro[3])
    # Brass rim rivets
    cv.set(3, 8, yel[4])
    cv.set(7, 9, yel[5])
    cv.set(11, 9, yel[3])

    # --- 3) Asymmetric Clustered Small Shrub Tucked at Rear ("뒤쪽에 작은 관목", x=4..11, y=0..5) ---
    # Stops at y=5 so y=6..8 of the wide dark soil bed stays completely exposed!
    shrub_pixels = [
        (5, 0, fol[0]), (6, 0, fol[0]), (7, 0, fol[0]), (9, 0, fol[0]), (10, 0, fol[0]),
        (4, 1, fol[0]), (5, 1, moss[4]), (6, 1, fol[5]), (7, 1, moss[3]), (8, 1, fol[0]), (9, 1, moss[3]), (10, 1, fol[3]), (11, 1, fol[0]),
        (4, 2, fol[0]), (5, 2, fol[4]), (6, 2, org[4]), (7, 2, fol[3]), (8, 2, fol[2]), (9, 2, fol[4]), (10, 2, fol[2]), (11, 2, fol[0]),
        (4, 3, fol[0]), (5, 3, moss[3]), (6, 3, fol[3]), (7, 3, fol[2]), (8, 3, fol[1]), (9, 3, org[3]), (10, 3, fol[1]), (11, 3, fol[0]),
        (5, 4, fol[1]), (6, 4, fol[2]), (7, 4, fol[1]), (8, 4, fol[2]), (9, 4, fol[1]), (10, 4, fol[0]),
        (6, 5, soil[0]), (7, 5, soil[0]), (9, 5, soil[0]),
    ]
    for sx, sy, sc in shrub_pixels:
        cv.set(sx, sy, sc)

    return cv


# ---------------------------------------------------------------------------
# 10. sp-plaza-lamp (16x48): 광장 가스등(돌 받침대 위 큰 등)
# ---------------------------------------------------------------------------
def draw_sp_plaza_lamp() -> Canvas:
    cv = Canvas(16, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    conc = P["concrete"]
    stone = P["stone"]
    teal = P["teal"]
    yel = P["yellow"]
    org = P["orange"]
    red = P["red"]
    white = P["white"]

    # Ground contact shadow
    cv.hspan(3, 14, 46, kuro[0])
    cv.hspan(4, 13, 47, kuro[0])
    cv.set(14, 45, kuro[0])

    # --- 1) Carved 3/4 Stone Pedestal Base ("돌 받침대", y=34..45, x=2..13) ---
    # Bottom wide stone step (y=44..45, x=2..13)
    cv.hspan(2, 13, 45, stone[0])
    cv.set(2, 44, stone[0])
    cv.set(13, 44, stone[0])
    cv.hspan(3, 8, 44, conc[5])
    cv.hspan(9, 12, 44, conc[3])

    # Carved stone dado front (y=38..43, x=3..12)
    for y in range(38, 44):
        cv.set(3, y, stone[0])
        cv.set(12, y, stone[0])
        cv.set(4, y, conc[4])
        cv.set(5, y, conc[3])
        cv.set(6, y, conc[2])
        cv.set(7, y, conc[2])
        cv.set(8, y, conc[2])
        cv.set(9, y, conc[1])
        cv.set(10, y, conc[2])
        cv.set(11, y, conc[1])
    cv.hspan(4, 11, 38, conc[0])  # under-cap eave shadow
    cv.hspan(5, 10, 43, conc[1])
    # Brass municipal medallion on stone pedestal front (x=7..8, y=40..41)
    cv.set(7, 40, yel[5])
    cv.set(8, 40, yel[4])
    cv.set(7, 41, yel[3])
    cv.set(8, 41, yel[2])

    # 3/4 Flat Stone Pedestal Top Plane (y=34..36 -> 3px top + y=37 bright front lip = 4px cap!)
    cv.hspan(4, 11, 33, stone[0])
    for y in range(34, 37):
        cv.set(3, y, stone[0])
        cv.set(12, y, stone[0])
        for x in range(4, 12):
            cv.set(x, y, conc[4] if x < 9 else conc[3])
    cv.set(3, 37, stone[0])
    cv.hspan(4, 8, 37, conc[6])
    cv.hspan(9, 11, 37, conc[4])
    cv.set(12, 37, stone[0])

    # Cast-iron column base flange bolted onto center of stone top (x=5..10, y=33..35)
    cv.fill_area(5, 34, 10, 35, kuro[2])
    cv.set(6, 34, steel[3])
    cv.set(7, 34, steel[4])
    cv.set(5, 35, yel[4])
    cv.set(10, 35, yel[3])

    # --- 2) Fluted Cast-Iron Post & External Copper Gas Line (y=19..33) ---
    for y in range(19, 34):
        cv.set(6, y, kuro[0])
        cv.set(7, y, steel[4])
        cv.set(8, y, kuro[2])
        cv.set(9, y, kuro[0])
        # Thin external copper gas pipe running up right side of post
        cv.set(10, y, org[4] if y % 2 == 0 else org[3])
    # Decorative mid-shaft brass collar ring (y=25..26, x=5..10)
    cv.set(5, 25, kuro[0])
    cv.set(6, 25, yel[4])
    cv.set(7, 25, yel[5])
    cv.set(8, 25, yel[4])
    cv.set(9, 25, yel[2])
    cv.set(10, 25, kuro[0])
    cv.hspan(6, 9, 26, yel[2])
    # Tiny red gas shutoff valve wheel on copper line (x=10..11, y=28..29)
    cv.set(11, 28, red[4])
    cv.set(11, 29, red[2])
    cv.set(10, 28, yel[4])

    # Victorian lamplighter horizontal ladder-rest crossbar (y=18, x=2..13)
    cv.set(1, 18, kuro[0])
    cv.set(2, 18, yel[5])
    cv.hspan(3, 6, 18, steel[4])
    cv.hspan(7, 8, 18, yel[4])
    cv.hspan(9, 12, 18, kuro[3])
    cv.set(13, 18, yel[3])
    cv.set(14, 18, kuro[0])

    # --- 3) Grand Plaza Hexagonal Gas Lantern Head ("큰 등", y=1..17, x=2..13) ---
    # Ornate brass base cup & scroll brackets (y=16..17, x=4..11)
    cv.set(4, 16, yel[4])
    cv.hspan(5, 8, 16, yel[4])
    cv.hspan(9, 10, 16, yel[2])
    cv.set(11, 16, yel[2])
    cv.set(4, 17, kuro[1])
    cv.hspan(6, 9, 17, yel[3])
    cv.set(11, 17, kuro[0])

    # Large multi-faceted glowing glass lantern cage (y=8..15, x=3..12 tapering to x=4..11)
    for y in range(8, 16):
        taper = 1 if y >= 14 else 0
        lx = 3 + taper
        rx = 12 - taper
        cv.set(lx, y, kuro[0])
        cv.set(rx, y, kuro[0])
        for x in range(lx + 1, rx):
            # Central vertical hexagonal muntin bar at x=8
            if x == 8:
                c = org[2] if 10 <= y <= 13 else kuro[2]
            else:
                # Brilliant incandescent gas-mantle core radiating warm amber glow
                dist = math.hypot(x - 6.8, y - 11.2)
                if dist <= 1.3:
                    c = white[6]
                elif dist <= 2.3:
                    c = yel[5]
                elif dist <= 3.4:
                    c = yel[4]
                else:
                    c = org[4] if y < 14 else org[3]
            cv.set(x, y, c)

    # 3/4 Verdigris-Copper & Brass Pagoda Ventilator Dome Hood (y=3..7, x=2..13 -> 5px cap!)
    # Brass eave trim (y=7, x=2..13)
    cv.set(1, 7, kuro[0])
    cv.hspan(2, 8, 7, yel[5])
    cv.hspan(9, 12, 7, yel[3])
    cv.set(13, 7, yel[2])
    cv.set(14, 7, kuro[0])

    hood_rows = [
        (3, 5, 10, [teal[4], teal[5], teal[3], teal[2]]),
        (4, 4, 11, [teal[4], teal[5], teal[4], teal[3], teal[2], teal[1]]),
        (5, 3, 12, [teal[4], teal[5], teal[5], teal[4], teal[3], teal[2], teal[2], teal[1]]),
        (6, 2, 13, [teal[3], teal[4], teal[4], teal[3], teal[3], teal[2], teal[2], teal[1], teal[1], teal[0]]),
    ]
    for y, x0, x1, cols in hood_rows:
        cv.set(x0, y, teal[0])
        cv.set(x1, y, teal[0])
        for idx, c in enumerate(cols):
            cv.set(x0 + 1 + idx, y, c)

    # Brass apex spike finial (x=7..8, y=1..3)
    cv.set(7, 0, kuro[0])
    cv.set(8, 0, kuro[0])
    cv.set(7, 1, yel[5])
    cv.set(8, 1, yel[3])
    cv.set(6, 2, kuro[0])
    cv.set(7, 2, yel[5])
    cv.set(8, 2, yel[4])
    cv.set(9, 2, kuro[0])

    return cv


GENERATORS = {
    "sp-gear-monument": (2, 3, draw_sp_gear_monument),
    "sp-handcart": (2, 1, draw_sp_handcart),
    "sp-jib-crane": (3, 4, draw_sp_jib_crane),
    "sp-kiosk": (2, 2, draw_sp_kiosk),
    "sp-lab-bench": (3, 2, draw_sp_lab_bench),
    "sp-mooring-mast": (2, 6, draw_sp_mooring_mast),
    "sp-pillar-box": (1, 2, draw_sp_pillar_box),
    "sp-plane-tree": (2, 3, draw_sp_plane_tree),
    "sp-planter": (1, 1, draw_sp_planter),
    "sp-plaza-lamp": (1, 3, draw_sp_plaza_lamp),
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    spec_items = {item["id"]: item for item in spec["items"]}
    assert set(spec_items.keys()) == set(GENERATORS.keys()), "Spec/generator ID mismatch"

    for item_id, (tw, th, fn) in GENERATORS.items():
        item = spec_items[item_id]
        assert (item["w"], item["h"]) == (tw, th), f"Size mismatch for {item_id}"
        cv = fn()
        assert (cv.w, cv.h) == (tw * 16, th * 16), f"Pixel size mismatch for {item_id}"
        out_path = OUT_DIR / f"{item_id}.png"
        cv.save(out_path)
        print(f"Wrote {out_path.name} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
