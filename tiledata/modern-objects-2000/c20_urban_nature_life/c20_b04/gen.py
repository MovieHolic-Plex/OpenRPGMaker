#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b04
할로윈·추석·설날·야시장·거리축제 10종 (1-Pass Carbon Medium Blank-Slate Pixel Art)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in ramp {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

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
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.1)
                ny = (y - cy) / max(ry, 0.1)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shaded_sphere(
        self,
        cx: float,
        cy: float,
        r: float,
        ramp: list[tuple[int, int, int, int]],
        idxs: tuple[int, int, int, int, int],
        spec: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Hand-tuned crisp pixel sphere: outline, shadow, mid, lit, highlight."""
        i_out, i_shd, i_mid, i_lit, i_hi = idxs
        x0 = int(math.floor(cx - r - 1))
        x1 = int(math.ceil(cx + r + 1))
        y0 = int(math.floor(cy - r - 1))
        y1 = int(math.ceil(cy + r + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(r, 0.5)
                dy = (y - cy) / max(r, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.74 and (dx > 0.15 or dy > 0.15 or d2 >= 0.86):
                        self.set(x, y, ramp[i_out])
                    else:
                        light = -(dx * 0.65 + dy * 0.65)
                        if light > 0.45:
                            self.set(x, y, ramp[i_hi])
                        elif light > 0.08:
                            self.set(x, y, ramp[i_lit])
                        elif light > -0.32:
                            self.set(x, y, ramp[i_mid])
                        else:
                            self.set(x, y, ramp[i_shd])
        if spec is not None and r >= 2.3:
            self.set(int(round(cx - r * 0.35)), int(round(cy - r * 0.35)), spec)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ==============================================================================
# 1. mo2k-c20-halloween-pumpk (2x2 = 32x32, Form-Class C)
# Festive autumn Halloween cafe-front display of glowing carved orange
# jack-o'-lantern pumpkins stacked atop a golden hay bale.
# ==============================================================================
def gen_halloween_pumpk() -> tuple[str, Path]:
    c = Canvas(32, 32)
    straw = P["straw"]
    wood = P["wood"]
    cedar = P["cedar"]
    org = P["orange"]
    red = P["red"]
    yel = P["yellow"]
    crm = P["cream"]
    fol = P["foliage"]
    mpl = P["maple"]
    asp = P["asphalt"]

    # Ground shadow (bottom-right biased)
    c.ellipse(17, 29, 13.5, 2.3, asp[1])
    c.hline(5, 29, 30, asp[0])
    c.hline(7, 27, 31, asp[1])

    # Golden hay bale (Form-Class A/C sub-block: x=5..27, y=16..29)
    # Outline box
    c.rect(5, 16, 27, 29, straw[0])
    # 3/4 Top plane of hay bale (y=17..21, 5px deep parallel rectangle)
    c.rect(6, 17, 26, 21, straw[3])
    c.hline(6, 26, 17, straw[4])
    # Straw wisps on top plane
    for x in (7, 10, 14, 18, 22, 25):
        c.set(x, 18, straw[5])
        c.set(x + 1 if x < 26 else x, 20, straw[2])
    for x in (8, 13, 19, 23):
        c.set(x, 19, straw[4])
    # Bright 1px front lip of hay bale
    c.hline(6, 26, 21, straw[5])
    # Front vertical face of hay bale (y=22..28)
    c.rect(6, 22, 26, 28, straw[2])
    c.hline(6, 26, 22, straw[1])  # under-lip tuck shadow
    for y in range(23, 29):
        for x in range(6, 27):
            if (x * 3 + y * 5) % 7 == 0:
                c.set(x, y, straw[4])
            elif (x * 5 + y * 2) % 6 == 0:
                c.set(x, y, straw[1])
            elif x > 22:
                c.set(x, y, straw[1])
    # Twine binding straps wrapping over top & front of hay bale (x=10, x=22)
    for tx in (10, 22):
        c.vline(tx, 17, 28, wood[2])
        c.set(tx, 21, cedar[4])
        c.set(tx, 18, wood[3])
        c.set(tx + 1, 24, straw[0])
    # Protruding loose straw wisps on sides
    for wx, wy in ((4, 19), (3, 21), (4, 25), (28, 20), (29, 23), (28, 27)):
        c.set(wx, wy, straw[4] if wy < 23 else straw[2])

    # Scattered autumn maple leaves at base & bale corner
    for lx, ly, col in (
        (3, 28, mpl[3]), (4, 28, mpl[4]), (4, 29, mpl[2]),
        (27, 29, org[3]), (28, 29, mpl[4]), (29, 30, mpl[2]),
        (14, 29, mpl[3]), (15, 30, org[3]),
    ):
        c.set(lx, ly, col)

    # Helper to draw a ribbed pumpkin
    def draw_pumpkin(cx: int, cy: int, rx: int, ry: int, carved: str = "hero") -> None:
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                nx = (x - cx) / rx
                # Pumpkin lobes make slight vertical wave at top/bottom
                lobe = 0.08 * math.cos(nx * math.pi * 3.0)
                ny = (y - cy) / (ry * (1.0 + lobe))
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 >= 0.78:
                        c.set(x, y, org[0] if (nx > 0 or ny > 0.2) else red[1])
                    else:
                        # Ribbed shading
                        rib = abs(math.sin(nx * math.pi * 2.6))
                        lit = -nx * 0.55 - ny * 0.55
                        if rib < 0.18 and abs(nx) < 0.82:
                            c.set(x, y, org[1] if lit < 0.1 else org[2])
                        elif lit > 0.42:
                            c.set(x, y, org[5])
                        elif lit > 0.05:
                            c.set(x, y, org[4])
                        elif lit > -0.35:
                            c.set(x, y, org[3])
                        else:
                            c.set(x, y, org[1])
        # Cast shadow under pumpkin onto bale
        c.hline(cx - rx + 2, cx + rx - 1, cy + ry, straw[0] if cy + ry <= 28 else asp[0])

        # Curly green vine stem at top crown
        c.set(cx, cy - ry, fol[1])
        c.set(cx - 1, cy - ry, fol[2])
        c.set(cx, cy - ry - 1, fol[3])
        c.set(cx + 1, cy - ry - 1, fol[1])
        c.set(cx + 1, cy - ry - 2, fol[4])
        c.set(cx + 2, cy - ry - 2, fol[2])

        if carved == "hero":
            # Glowing triangular eyes with crisp dark carved socket rims
            for ex in (cx - 3, cx + 3):
                c.set(ex, cy - 3, org[0])
                c.set(ex, cy - 2, yel[5])
                c.set(ex - 1, cy - 1, yel[4])
                c.set(ex, cy - 1, crm[6])
                c.set(ex + 1, cy - 1, yel[4])
            # Carved nose triangle
            c.set(cx, cy, yel[5])
            # Jagged glowing jack-o'-lantern grin
            grin_pts = [
                (cx - 4, cy + 1), (cx - 3, cy + 2), (cx - 2, cy + 3),
                (cx - 1, cy + 2), (cx, cy + 3), (cx + 1, cy + 2),
                (cx + 2, cy + 3), (cx + 3, cy + 2), (cx + 4, cy + 1),
            ]
            for gx, gy in grin_pts:
                c.set(gx, gy, crm[6] if abs(gx - cx) <= 2 else yel[5])
                if c.get(gx, gy + 1) not in (crm[6], yel[5]):
                    c.set(gx, gy + 1, org[0])
            c.set(cx - 2, cy + 2, yel[5])
            c.set(cx + 2, cy + 2, yel[5])
        elif carved == "mini":
            # Cute mini glowing face with crisp dark bottom lip
            c.set(cx - 2, cy - 1, crm[6])
            c.set(cx + 2, cy - 1, crm[6])
            c.set(cx - 2, cy - 2, org[1])
            c.set(cx + 2, cy - 2, org[1])
            for gx in range(cx - 2, cx + 3):
                gy = cy + 2 if abs(gx - cx) <= 1 else cy + 1
                c.set(gx, gy, crm[6] if abs(gx - cx) <= 1 else yel[5])
                c.set(gx, gy + 1, org[0])

    # Hero large Jack-o'-lantern sitting atop the hay bale (left-center)
    draw_pumpkin(13, 12, 7, 6, carved="hero")
    # Secondary cheerful carved pumpkin on right end of hay bale
    draw_pumpkin(23, 15, 5, 4, carved="mini")
    # Small cream/white harvest gourd nestled at front-left base of bale
    draw_pumpkin(6, 25, 4, 3, carved="none")
    # Recolor front-left mini gourd to cream/pale harvest pumpkin for visual contrast!
    for y in range(21, 30):
        for x in range(1, 11):
            nx = (x - 6) / 4.0
            ny = (y - 25) / 3.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.75:
                    c.set(x, y, crm[0])
                elif -nx - ny > 0.35:
                    c.set(x, y, crm[6])
                elif -nx - ny > -0.15:
                    c.set(x, y, crm[4])
                else:
                    c.set(x, y, crm[2])
    c.set(6, 22, fol[3])
    c.set(7, 21, fol[4])

    return "mo2k-c20-halloween-pumpk", c.save("mo2k-c20-halloween-pumpk")


# ==============================================================================
# 2. mo2k-c20-halloween-arch (4x3 = 64x48, Form-Class C)
# Playful downtown Halloween festival entrance arch twisted with purple,
# orange, and black-slate balloons, bat cutouts, and glowing string lights.
# ==============================================================================
def gen_halloween_arch() -> tuple[str, Path]:
    c = Canvas(64, 48)
    org = P["orange"]
    yel = P["yellow"]
    crm = P["cream"]
    kuro = P["kuro"]
    stl = P["steel"]
    ink = P["ink"]
    pnk = P["pink"]
    stn = P["stone"]
    con = P["concrete"]
    asp = P["asphalt"]
    wht = P["white"]
    red = P["red"]

    # Custom violet-purple ramp assembled strictly from fable-city colors
    # ink[0](#1a1226), ink[1](#2b203f), ink[2](#3d2f52), concrete[1](#544c68), pink[2](#984c6a), pink[4](#e09aa8)
    purp_ramp = [ink[0], ink[1], pnk[1], pnk[2], pnk[3], pnk[4]]

    # Ground shadows under left & right arch pedestals + subtle arch drop shadow
    c.ellipse(11, 45, 7.5, 2.2, asp[0])
    c.ellipse(52, 45, 7.5, 2.2, asp[0])
    for x in range(18, 46, 2):
        c.set(x, 46, asp[2])

    # Weighted 3/4 festival base plates (left cx=11, right cx=52)
    for bx in (11, 52):
        # Front thick rim
        c.ellipse(bx, 43, 6.2, 2.5, kuro[0])
        c.ellipse(bx, 42.5, 5.5, 2.0, stl[2])
        # 3/4 elliptical top face (4px vertical height!)
        c.ellipse(bx, 41, 5.8, 2.2, stl[1])
        c.ellipse(bx, 40.8, 5.0, 1.8, stl[3])
        c.hline(bx - 3, bx + 1, 40, stl[5])
        # Vertical inner support pole stub
        c.rect(bx - 1, 35, bx + 1, 41, kuro[1])
        c.vline(bx - 1, 35, 41, stl[4])

    #Glowing warm fairy light catenary swag hanging inside the arch opening!
    for x in range(16, 48):
        t = (x - 31.5) / 16.0
        sy = int(round(13 + 5.2 * (1.0 - t * t)))
        c.set(x, sy, kuro[2])
        if x % 4 == 0:
            c.set(x, sy + 1, crm[6])
            c.set(x - 1, sy + 1, yel[4])
            c.set(x + 1, sy + 1, yel[3])
            c.set(x, sy + 2, yel[5])

    # Hanging bat cutouts dangling from silk threads inside arch corners
    def draw_bat(cx: int, cy: int, scale: int = 1, rim_hi: bool = False) -> None:
        # Crisp recognizable spread-wing Halloween bat silhouette
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, kuro[0])
        c.set(cx - 1, cy - 2, kuro[2] if rim_hi else kuro[0])  # left ear
        c.set(cx + 1, cy - 2, kuro[2] if rim_hi else kuro[0])  # right ear
        # Left & right scalloped bat wings
        for dx in range(2, 5 + scale):
            wy = cy - 1 if dx <= 3 else cy
            c.vline(cx - dx, wy - 1, wy + 1, kuro[1] if dx == 3 else kuro[0])
            c.vline(cx + dx, wy - 1, wy + 1, kuro[1] if dx == 3 else kuro[0])
            if rim_hi:
                c.set(cx - dx, wy - 1, kuro[3])
                c.set(cx + dx, wy - 1, kuro[3])
        c.set(cx - 3, cy + 2, kuro[0])
        c.set(cx + 3, cy + 2, kuro[0])
        c.set(cx, cy + 2, kuro[0])
        # Glowing tiny yellow eyes
        c.set(cx - 1, cy, yel[5])
        c.set(cx + 1, cy, yel[5])

    # Dangling thread + bat on left-inner & right-inner
    c.vline(20, 14, 20, kuro[3])
    draw_bat(20, 21, scale=0)
    c.vline(43, 14, 19, kuro[3])
    draw_bat(43, 20, scale=0)

    # Spiral balloon garland trajectory along left column -> top arch -> right column
    arch_centers: list[tuple[float, float, float]] = []
    # Left column going up (y=38 -> 17)
    for i in range(8):
        t = i / 7.0
        y = 38.0 - t * 20.0
        x = 11.0 + math.sin(i * 1.3) * 1.2
        arch_centers.append((x, y, i))
    # Arch curve across top (theta from pi to 0)
    steps_curve = 15
    for i in range(steps_curve + 1):
        th = math.pi * (1.0 - i / steps_curve)
        cx_a = 31.5 + math.cos(th) * 20.5
        cy_a = 18.0 - math.sin(th) * 11.5
        arch_centers.append((cx_a, cy_a, 8 + i))
    # Right column going down (y=18 -> 38)
    for i in range(1, 9):
        t = i / 8.0
        y = 18.0 + t * 20.0
        x = 52.0 + math.sin(i * 1.3) * 1.2
        arch_centers.append((x, y, 24 + i))

    # Build helical dual-ring clusters of balloons along the arch spine
    balloons: list[tuple[float, float, float, int, float]] = []
    for idx, (ax, ay, s_idx) in enumerate(arch_centers):
        for ring in (-1, 1):
            phase = idx * 0.95 + (0 if ring == -1 else 1.6)
            ox = math.cos(phase) * 2.6
            oy = math.sin(phase) * 2.1
            depth = math.sin(phase)  # back first, front second
            color_kind = (idx + (0 if ring == -1 else 1)) % 3
            rad = 3.3 if (idx % 2 == 0) else 2.9
            balloons.append((depth, ax + ox, ay + oy, color_kind, rad))

    # Sort back-to-front so overlapping balloons have crisp 3D cluster layering
    balloons.sort(key=lambda b: b[0])
    for _, bx, by, kind, rad in balloons:
        if kind == 0:
            # Pumpkin orange balloon
            c.shaded_sphere(bx, by, rad, org, (0, 1, 3, 4, 5), spec=crm[6])
        elif kind == 1:
            # Witch purple balloon
            c.shaded_sphere(bx, by, rad, purp_ramp, (0, 1, 2, 3, 4), spec=pnk[5])
        else:
            # Midnight black-slate balloon
            c.shaded_sphere(bx, by, rad, kuro, (0, 1, 2, 4, 5), spec=wht[5])

    # Spiraling fairy light dots twinkling over the front of the balloon arch
    for idx, (ax, ay, _) in enumerate(arch_centers):
        if idx % 2 == 0:
            lx = int(round(ax + math.sin(idx * 1.1) * 1.5))
            ly = int(round(ay + math.cos(idx * 1.1) * 1.5))
            c.set(lx, ly, crm[6])
            c.set(lx + 1, ly, yel[4])

    # Keystone Halloween Pumpkin & Gothic Crest Emblem at top center of arch (x=25..38, y=2..12)
    # Trailing purple & gold ribbons
    for dx in (-6, -5, 5, 6):
        c.line(31 + dx // 2, 9, 31 + dx, 14, pnk[2] if abs(dx) == 6 else yel[4])
    # Dark gothic shield backing with violet-purple inner frame so pumpkin pops!
    c.ellipse(31.5, 7.2, 6.2, 5.0, kuro[0])
    c.ellipse(31.5, 7.2, 5.2, 4.1, pnk[2])
    c.ellipse(31.5, 7.2, 4.4, 3.3, ink[0])
    # Mini glowing jack-o'-lantern crest in keystone center
    c.ellipse(31.5, 7.5, 3.3, 2.5, org[4])
    c.hline(30, 33, 6, org[5])
    c.set(31, 4, P["foliage"][4])
    c.set(32, 4, P["foliage"][3])
    c.set(30, 7, crm[6])
    c.set(33, 7, crm[6])
    c.hline(30, 33, 9, crm[6])
    c.set(31, 8, org[1])
    c.set(32, 8, org[1])

    # Perched bat cutouts on upper left & upper right shoulders of arch (with crisp top wing rim)
    draw_bat(14, 5, scale=1, rim_hi=True)
    draw_bat(49, 5, scale=1, rim_hi=True)

    return "mo2k-c20-halloween-arch", c.save("mo2k-c20-halloween-arch")


# ==============================================================================
# 3. mo2k-c20-nightmarket-stl (4x3 = 64x48, Form-Class A)
# Lively East-Asian night-market street-food stall glowing with red-and-gold
# paper lanterns, sizzling skewer grill, and colorful vertical banners.
# ==============================================================================
def gen_nightmarket_stl() -> tuple[str, Path]:
    c = Canvas(64, 48)
    red = P["red"]
    aka = P["aka"]
    org = P["orange"]
    yel = P["yellow"]
    crm = P["cream"]
    wood = P["wood"]
    cedar = P["cedar"]
    dw = P["darkwood"]
    stl = P["steel"]
    kuro = P["kuro"]
    blu = P["blue"]
    nav = P["navy"]
    wht = P["white"]
    asp = P["asphalt"]
    cha = P["cha"]

    # Ground shadow (rectilinear + right-bottom projection)
    c.rect(5, 45, 60, 46, asp[0])
    c.hline(7, 59, 47, asp[1])
    c.rect(58, 38, 61, 45, asp[1])

    # Vertical colorful street-food flags/nobori flanking left (x=2..7) and right (x=56..61)
    # Left golden-crimson banner ("야시장 꼬치")
    c.vline(2, 13, 44, wood[1])  # bamboo pole
    c.set(2, 12, yel[4])
    c.rect(3, 14, 7, 36, red[0])
    c.rect(4, 15, 6, 35, red[3])
    c.vline(4, 15, 35, red[4])
    c.hline(4, 6, 15, yel[4])
    c.hline(4, 6, 35, yel[3])
    # Pixel calligraphy characters on left banner
    for cy_b in (18, 23, 28, 32):
        c.hline(4, 6, cy_b, crm[6])
        c.set(5, cy_b + 1, yel[5])
        c.set(4, cy_b + 2, yel[4])

    # Right indigo-blue & cream banner
    c.vline(61, 13, 44, wood[1])
    c.set(61, 12, yel[4])
    c.rect(56, 14, 60, 36, nav[0])
    c.rect(57, 15, 59, 35, blu[2])
    c.vline(57, 15, 35, blu[3])
    c.hline(57, 59, 15, crm[5])
    c.hline(57, 59, 35, crm[4])
    for cy_b in (18, 23, 28, 32):
        c.hline(57, 59, cy_b, crm[6])
        c.set(58, cy_b + 1, crm[5])
        c.set(59, cy_b + 2, yel[4])

    # Back stall interior shadow & timber corner posts (strict vertical outer walls!)
    # Keep dark interior behind y=14..22 so all 4 glowing red-and-gold lanterns pop cleanly!
    c.rect(9, 13, 54, 26, dw[1])
    c.hline(11, 52, 22, wood[1])  # low back prep shelf rail
    for sx_j in (19, 21, 31, 33, 42, 44):
        c.rect(sx_j, 20, sx_j + 1, 21, wood[3] if sx_j % 2 == 1 else crm[4])

    # Four sturdy timber support posts (left x=8..10, right x=53..55)
    for px in (8, 53):
        c.rect(px, 12, px + 2, 44, wood[0])
        c.vline(px + 1, 12, 44, wood[4])
        c.vline(px + 2, 12, 44, wood[2])

    # Form-Class A Canopy Roof (x=6..57, y=2..14) — 9px parallel rectangular 3/4 sloped top!
    c.rect(6, 2, 57, 11, red[0])
    # Timber ridge beam at top (y=2..3)
    c.hline(7, 56, 2, wood[4])
    c.hline(7, 56, 3, wood[2])
    # Alternating crimson & warm-terracotta/gold tarp ribs (strictly vertical parallel ribs!)
    for x in range(7, 57):
        band = ((x - 7) // 5) % 2
        for y in range(4, 11):
            if band == 0:
                col = red[4] if y <= 6 else (red[3] if y <= 8 else red[2])
            else:
                col = aka[6] if y <= 6 else (aka[5] if y <= 8 else aka[4])
            if (x - 7) % 5 == 0:
                col = red[1]  # rib seam
            c.set(x, y, col)
    # Crisp 1px bright front awning edge (y=10)
    c.hline(7, 56, 10, yel[4])
    # Traditional noren scalloped valance skirt (y=11..14) with gold border
    for x in range(7, 57):
        notch = ((x - 7) % 8 == 7)
        c.set(x, 11, red[1])
        c.set(x, 12, red[3])
        if not notch:
            c.set(x, 13, red[2])
            c.set(x, 14, yel[3])
        else:
            c.set(x, 13, dw[0])
    # 1~2px eave cast shadow below valance
    c.hline(10, 53, 15, dw[0])

    # Glowing Red-and-Gold Paper Lanterns hanging under the front eave!
    for lx in (15, 26, 37, 48):
        c.set(lx, 14, yel[3])  # hook
        # Top/bottom gold caps
        c.hline(lx - 1, lx + 1, 15, kuro[1])
        c.ellipse(lx, 18, 2.8, 2.6, red[1])
        c.ellipse(lx, 18, 2.2, 2.0, red[4])
        c.rect(lx - 1, 17, lx + 1, 19, org[4])
        c.set(lx, 18, crm[6])  # bright glowing core
        c.set(lx - 1, 17, yel[5])
        c.hline(lx - 1, lx + 1, 21, yel[3])  # bottom gold rim
        c.set(lx, 22, yel[4])  # gold tassel
        c.set(lx, 23, red[3])

    # Form-Class A Main Street-Food Counter (x=8..55, y=25..45)
    c.rect(8, 25, 55, 45, wood[0])
    # 7px deep parallel rectangular 3/4 counter tabletop (y=25..31)
    c.rect(9, 25, 54, 31, cedar[4])
    c.hline(9, 54, 25, cedar[2])
    c.rect(9, 26, 54, 30, cedar[5])
    # Stainless steel prep zone on left-center for skewer grill
    c.rect(11, 26, 36, 30, stl[4])
    c.hline(11, 36, 26, stl[5])

    # Sizzling Charcoal Skewer Grill Box sitting on 3/4 counter (x=12..34, y=23..29)
    c.rect(12, 23, 34, 29, kuro[0])
    # Glowing bed of charcoal & red-hot embers (3/4 top trough y=24..27)
    c.rect(13, 24, 33, 27, red[1])
    for gx in range(14, 33):
        for gy in range(24, 28):
            if (gx + gy) % 3 == 0:
                c.set(gx, gy, org[4])
            elif (gx * 2 + gy) % 5 == 0:
                c.set(gx, gy, yel[5])
            else:
                c.set(gx, gy, red[3])
    # Front steel grill wall (y=28..29) with air vents
    c.hline(13, 33, 28, stl[3])
    for vx in range(15, 32, 3):
        c.set(vx, 28, org[4])
    # Row of sizzling skewers across the grill + bamboo stick tips protruding front!
    for sx in range(15, 32, 3):
        c.vline(sx, 24, 27, cha[5] if sx % 2 == 0 else red[4])
        c.set(sx, 25, org[5])
        c.set(sx, 26, cha[3])
        c.set(sx, 29, crm[5])  # bamboo skewer handle sticking out front!
    # Rising savory white grill smoke wisps
    for wx, wy in ((17, 21), (18, 20), (24, 22), (23, 20), (29, 21)):
        c.set(wx, wy, wht[5] if wy == 21 else wht[3])

    # Right side of counter: Golden fried tempura/odeng tray, sauce bottles & paper bowls
    # Metal steam tray / fried snack mound (x=38..46, y=25..29)
    c.rect(38, 25, 46, 29, stl[2])
    c.rect(39, 25, 45, 28, org[3])
    c.hline(40, 44, 25, yel[4])
    c.set(41, 24, yel[5])
    c.set(43, 24, org[4])
    # Red chili & dark soy squeeze bottles + stack of white bowls (x=48..53)
    c.vline(48, 23, 28, red[3])
    c.set(48, 22, wht[6])
    c.vline(50, 24, 28, dw[2])
    c.set(50, 23, yel[4])
    c.rect(52, 25, 53, 29, crm[6])
    c.hline(52, 53, 27, red[3])

    # Crisp 1px bright front counter lip (y=31) & 1px under-counter shadow (y=32)
    c.hline(9, 54, 31, cedar[6])
    c.hline(9, 54, 32, wood[1])

    # Front vertical timber counter apron (y=33..44) with vertical slats & glowing menu board
    for x in range(9, 55):
        col = wood[3] if x < 48 else wood[2]
        if (x - 9) % 4 == 0:
            col = wood[1]
        elif (x - 9) % 4 == 1:
            col = cedar[3]
        c.vline(x, 33, 43, col)
    c.hline(9, 54, 44, wood[0])

    # Front illuminated paper menu plaque (x=21..42, y=34..42)
    c.rect(21, 34, 42, 42, dw[1])
    c.rect(22, 35, 41, 41, crm[5])
    c.hline(22, 41, 35, crm[6])
    # Red accent header & menu price columns
    c.rect(23, 36, 28, 40, red[3])
    c.set(25, 37, yel[5])
    c.set(26, 38, crm[6])
    for mx in (31, 34, 37, 39):
        c.vline(mx, 36, 39, dw[2])
        c.set(mx, 40, red[3])

    return "mo2k-c20-nightmarket-stl", c.save("mo2k-c20-nightmarket-stl")


# ==============================================================================
# 4. mo2k-c20-flea-market-tbl (3x3 = 48x48, Form-Class A)
# Breezy cream-canopy weekend park flea-market pop-up booth displaying
# handmade ceramics, linen tote bags, candles, and dried flowers.
# ==============================================================================
def gen_flea_market_tbl() -> tuple[str, Path]:
    c = Canvas(48, 48)
    crm = P["cream"]
    kin = P["kinari"]
    wht = P["white"]
    cw = P["coolwhite"]
    cedar = P["cedar"]
    wood = P["wood"]
    stl = P["steel"]
    mid = P["midori"]
    fol = P["foliage"]
    tel = P["teal"]
    brk = P["brick"]
    org = P["orange"]
    pnk = P["pink"]
    yel = P["yellow"]
    straw = P["straw"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(5, 45, 43, 46, asp[1])
    c.hline(7, 42, 47, asp[2])

    # Back folding legs & breezy open air under gazebo
    for px in (6, 41):
        c.vline(px, 12, 45, stl[2])
        c.vline(px + 1 if px == 6 else px - 1, 12, 45, stl[4])

    # Delicate sage & pastel fabric bunting strung under back eave
    for bx in range(9, 39):
        by = 14 + (1 if 16 <= bx <= 31 else 0)
        c.set(bx, by, crm[2])
        if bx % 5 == 1:
            col = tel[4] if (bx // 5) % 2 == 0 else pnk[4]
            c.hline(bx, bx + 2, by + 1, col)
            c.set(bx + 1, by + 2, col)

    # Form-Class A Breezy Cream Pop-up Canopy Roof (x=3..44, y=2..13)
    # 8px deep parallel rectangular 3/4 canvas top (y=2..9)
    c.rect(3, 2, 44, 10, crm[0])
    c.hline(4, 43, 2, wht[6])  # sunlit peak ridge
    for y in range(3, 10):
        base = crm[6] if y <= 4 else (crm[5] if y <= 6 else (crm[4] if y == 7 else kin[3]))
        for x in range(4, 44):
            col = base
            if x in (16, 31):
                col = crm[3]  # subtle stitched canvas seam
            elif x > 38:
                col = crm[3] if y > 5 else crm[4]
            c.set(x, y, col)
    # Crisp 1px bright front eave edge (y=9)
    c.hline(4, 43, 9, wht[6])
    # Gentle scalloped cream valance with sage-green binding trim (y=10..13)
    for x in range(4, 44):
        dip = ((x - 4) % 6 in (2, 3))
        c.set(x, 10, crm[3])
        c.set(x, 11, crm[5])
        c.set(x, 12, crm[4] if dip else mid[4])
        if dip:
            c.set(x, 13, mid[3])

    # Hanging handmade Linen Tote Bag on left gazebo pole (x=3..9, y=16..27)
    c.vline(5, 16, 19, kin[1])
    c.vline(7, 16, 19, kin[1])
    c.rect(3, 19, 9, 27, kin[0])
    c.rect(4, 20, 8, 26, crm[5])
    c.vline(4, 20, 26, crm[6])
    # Botanical green leaf motif printed on tote bag
    c.set(6, 22, fol[4])
    c.set(5, 23, fol[3])
    c.set(7, 23, mid[4])
    c.set(6, 24, fol[2])

    # Second pastel rose linen tote hanging on right pole (x=39..44, y=17..26)
    c.vline(41, 17, 19, kin[1])
    c.vline(42, 17, 19, kin[1])
    c.rect(39, 20, 44, 26, pnk[1])
    c.rect(40, 20, 43, 25, pnk[4])
    c.vline(40, 20, 25, pnk[5])

    # Form-Class A Flea-Market Display Table (x=7..40, y=25..45)
    # Wooden folding legs & woven willow storage crate under table (y=40..45)
    c.rect(9, 41, 10, 45, cedar[2])
    c.rect(37, 41, 38, 45, cedar[2])
    # Rustic wooden crate with spare ceramics underneath (x=17..30, y=40..45)
    c.rect(17, 40, 30, 45, wood[1])
    c.rect(18, 41, 29, 44, cedar[3])
    c.hline(18, 29, 42, wood[2])

    # 7px deep parallel rectangular 3/4 linen-covered tabletop (x=7..40, y=25..31)
    c.rect(7, 25, 40, 40, kin[0])
    c.rect(8, 25, 39, 31, crm[5])
    c.hline(8, 39, 25, crm[3])
    c.rect(9, 26, 38, 30, crm[6])
    # Sage runner cloth across center of tabletop
    c.rect(18, 26, 30, 31, mid[5])
    c.hline(18, 30, 31, mid[6])

    # Merchandise on tabletop:
    # 1) Back-left 2-tier wooden craft riser with handmade ceramics (x=9..19, y=21..28)
    c.rect(9, 23, 19, 27, cedar[1])
    c.rect(10, 23, 18, 25, cedar[5])
    c.hline(10, 18, 26, cedar[3])
    # Speckled celadon vase, terracotta mug & cream stoneware bowl
    c.rect(11, 20, 13, 24, tel[2])
    c.rect(11, 20, 12, 23, tel[4])
    c.set(12, 19, tel[5])
    c.rect(15, 21, 17, 24, brk[4])
    c.set(15, 21, brk[5])
    c.rect(11, 27, 14, 29, cw[4])
    c.hline(11, 14, 27, wht[6])

    # 2) Center scented soy jar candles with glowing tiny flames (x=20..29, y=23..29)
    # Amber glass candle
    c.rect(20, 25, 22, 28, org[2])
    c.rect(20, 26, 21, 28, org[4])
    c.set(21, 24, yel[5])
    # Blush pink pillar candle
    c.rect(24, 24, 26, 28, pnk[3])
    c.vline(24, 24, 28, pnk[5])
    c.set(25, 23, crm[6])
    # Cream ceramic jar candle in front
    c.rect(27, 26, 29, 29, crm[4])
    c.set(28, 25, yel[5])

    # 3) Right ceramic pitcher overflowing with dried flowers (wheat, lavender & eucalyptus)
    c.rect(33, 24, 37, 29, kin[1])
    c.rect(34, 24, 36, 28, wht[5])
    c.vline(34, 24, 28, wht[6])
    # Dried lavender & golden wheat stalks fanning upward (y=19..24)
    for fx, fy, fcol in (
        (32, 21, pnk[2]), (33, 20, pnk[3]), (33, 22, mid[3]),
        (35, 19, straw[5]), (35, 21, straw[4]), (34, 22, fol[3]),
        (37, 20, straw[4]), (38, 21, pnk[3]), (36, 22, mid[4]),
    ):
        c.set(fx, fy, fcol)

    # Crisp 1px bright front tabletop edge (y=31)
    c.hline(8, 39, 31, wht[6])
    c.hline(18, 30, 31, mid[6])

    # Draped linen front tablecloth skirt (y=32..40) with soft vertical fabric pleats
    for x in range(8, 40):
        in_runner = (18 <= x <= 30)
        pleat = (x % 4)
        for y in range(32, 41):
            if in_runner and y <= 37:
                col = mid[4] if pleat in (1, 2) else mid[3]
                if y == 32:
                    col = mid[2]
                elif y == 37:
                    col = crm[5]  # lace trim hem
            else:
                if y == 32:
                    col = crm[3]
                elif pleat == 0:
                    col = kin[2]
                elif pleat == 1:
                    col = crm[6]
                else:
                    col = crm[5] if x < 34 else crm[4]
            c.set(x, y, col)
    # Scalloped bottom hem of tablecloth at y=40
    for x in range(8, 40, 3):
        c.set(x, 40, wood[1])

    return "mo2k-c20-flea-market-tbl", c.save("mo2k-c20-flea-market-tbl")


# ==============================================================================
# 5. mo2k-c20-festival-lanterns (3x3 = 48x48, Form-Class C)
# Festive Korean cultural-street illuminated stand stringing vibrant crimson,
# blue, yellow, and lotus-pink traditional silk lanterns (연등·청사초롱).
# ==============================================================================
def gen_festival_lanterns() -> tuple[str, Path]:
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    stn = P["stone"]
    red = P["red"]
    blu = P["blue"]
    yel = P["yellow"]
    pnk = P["pink"]
    tel = P["teal"]
    org = P["orange"]
    crm = P["cream"]
    wht = P["white"]
    asp = P["asphalt"]

    # Ground shadows under twin stone bases + subtle central lantern rack shadow
    c.ellipse(7, 45, 4.8, 1.8, asp[0])
    c.ellipse(40, 45, 4.8, 1.8, asp[0])
    for x in range(12, 36, 2):
        c.set(x, 45, asp[2])

    # Carved granite pillar plinth bases (Form-Class C grounded bases: x=4..10 & x=37..43, y=39..45)
    for bx in (4, 37):
        c.rect(bx, 39, bx + 6, 45, stn[0])
        # 3px 3/4 top bevel of granite block
        c.rect(bx + 1, 40, bx + 5, 41, stn[5])
        c.hline(bx + 1, bx + 5, 41, stn[6])
        # Front stone face
        c.rect(bx + 1, 42, bx + 5, 44, stn[3])
        c.set(bx + 5, 43, stn[2])

    # Twin upright lacquered Korean timber posts (x=6..8 & x=39..41, y=5..40)
    for px in (6, 39):
        c.rect(px, 5, px + 2, 40, dw[0])
        c.vline(px + 1, 5, 40, wood[4])
        c.vline(px + 2, 5, 40, dw[3])

    # Traditional Korean wooden top crossbeam & bracket eaves (x=2..45, y=3..8)
    c.rect(2, 4, 45, 7, dw[0])
    c.hline(3, 44, 4, cedar[5])  # sunlit 3/4 top edge of beam
    c.hline(3, 44, 5, wood[4])
    c.hline(3, 44, 6, dw[2])
    # Upturned eave tips at ends (x=1..3, x=44..46)
    c.set(1, 3, dw[1])
    c.set(2, 3, cedar[5])
    c.set(45, 3, cedar[4])
    c.set(46, 3, dw[1])
    # Dancheong jade & gold bracket ornaments at post junctions
    for jx in (7, 40):
        c.rect(jx - 2, 7, jx + 2, 9, dw[1])
        c.hline(jx - 1, jx + 1, 8, tel[4])
        c.set(jx, 8, yel[4])

    # Helper for Cheongsachorong (청사초롱: red top silk + blue bottom silk + warm inner candle glow)
    def draw_cheongsachorong(cx: int, cy: int) -> None:
        c.set(cx, cy - 4, kuro_wire)
        c.hline(cx - 1, cx + 1, cy - 3, dw[1])
        # Red top silk half (cy-2 .. cy)
        c.rect(cx - 2, cy - 2, cx + 2, cy, red[1])
        c.rect(cx - 1, cy - 2, cx + 1, cy, red[4])
        c.set(cx, cy - 1, org[5])
        # Blue bottom silk half (cy+1 .. cy+2)
        c.rect(cx - 2, cy + 1, cx + 2, cy + 2, blu[1])
        c.rect(cx - 1, cy + 1, cx + 1, cy + 2, blu[4])
        c.set(cx, cy + 1, blu[5])
        # Glowing seam & bottom rim + red silk tail
        c.set(cx, cy, yel[5])
        c.hline(cx - 1, cx + 1, cy + 3, dw[1])
        c.set(cx, cy + 4, red[3])
        c.set(cx, cy + 5, red[4])

    # Helper for Yeondeung (연등: plump ribbed lotus silk lantern + fluttering paper wish slip)
    def draw_yeondeung(cx: int, cy: int, ramp: list[tuple[int, int, int, int]], wish_col: tuple[int, int, int, int]) -> None:
        c.set(cx, cy - 4, kuro_wire)
        c.hline(cx - 1, cx + 1, cy - 3, dw[2])
        c.ellipse(cx, cy, 3.1, 2.7, ramp[1])
        c.ellipse(cx, cy, 2.4, 2.1, ramp[3])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, ramp[4])
        c.set(cx, cy, wht[6] if ramp is pnk else crm[6])
        c.set(cx - 1, cy - 1, ramp[5])
        c.hline(cx - 1, cx + 1, cy + 3, yel[3])
        # Fluttering paper wish tag (소원지)
        c.set(cx, cy + 4, wish_col)
        c.set(cx, cy + 5, wish_col)
        c.set(cx + 1 if cx % 2 == 0 else cx, cy + 6, wish_col)

    kuro_wire = P["kuro"][2]

    # Three graceful catenary cords across the stand (y=9, y=19, y=29)
    tiers = [
        (9, [
            (13, "lotus", pnk, crm[6]),
            (20, "cheong", red, crm[5]),
            (27, "lotus", yel, pnk[5]),
            (34, "lotus", tel, crm[6]),
        ]),
        (19, [
            (12, "cheong", red, crm[6]),
            (19, "lotus", yel, crm[6]),
            (26, "lotus", pnk, crm[5]),
            (34, "cheong", red, yel[5]),
        ]),
        (29, [
            (13, "lotus", red, yel[5]),
            (20, "lotus", tel, crm[6]),
            (27, "cheong", red, crm[6]),
            (34, "lotus", pnk, crm[6]),
        ]),
    ]

    for base_y, items in tiers:
        for x in range(9, 39):
            sag = 1 if 16 <= x <= 31 else 0
            c.set(x, base_y + sag, kuro_wire)
        for lx, kind, rmp, wcol in items:
            sag = 1 if 16 <= lx <= 31 else 0
            ly = base_y + sag + 4
            if kind == "cheong":
                draw_cheongsachorong(lx, ly)
            else:
                draw_yeondeung(lx, ly, rmp, wcol)

    # Extra side-bracket Cheongsachorong hanging outside the left & right eaves!
    c.vline(3, 7, 10, kuro_wire)
    draw_cheongsachorong(3, 14)
    c.vline(44, 7, 10, kuro_wire)
    draw_cheongsachorong(44, 14)

    return "mo2k-c20-festival-lanterns", c.save("mo2k-c20-festival-lanterns")


# ==============================================================================
# 6. mo2k-c20-lunar-newyear-gn (3x3 = 48x48, Form-Class B)
# Celebratory Korean Lunar New Year & Chuseok plaza display featuring a
# glowing full-moon backdrop, red lucky pouches (복주머니), and traditional drum.
# ==============================================================================
def gen_lunar_newyear_gn() -> tuple[str, Path]:
    c = Canvas(48, 48)
    yel = P["yellow"]
    org = P["orange"]
    crm = P["cream"]
    red = P["red"]
    blu = P["blue"]
    nav = P["navy"]
    tel = P["teal"]
    pnk = P["pink"]
    fol = P["foliage"]
    dw = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    asp = P["asphalt"]
    wht = P["white"]

    # Ground shadow
    c.rect(5, 45, 44, 46, asp[0])
    c.hline(7, 43, 47, asp[1])

    # Form-Class B Base Plinth (thick 3/4 festival display platform: x=4..43, y=31..45)
    c.rect(4, 31, 43, 45, dw[0])
    # 7px deep parallel rectangular 3/4 stage deck top (y=31..37)
    c.rect(5, 31, 42, 37, cedar[4])
    c.hline(5, 42, 31, cedar[5])
    # Crimson ceremonial silk carpet inlaid on top deck
    c.rect(7, 32, 40, 36, red[2])
    c.rect(8, 32, 39, 35, red[3])
    # Gold corner brocade trim on carpet
    for cx_k in (7, 40):
        c.set(cx_k, 32, yel[4])
        c.set(cx_k, 36, yel[4])
    # Crisp 1px bright cedar front deck edge (y=37) & 1px overhang shadow (y=38)
    c.hline(5, 42, 37, cedar[6])
    c.hline(5, 42, 38, dw[1])

    # Front vertical plinth skirt (y=39..44) with traditional Korean dancheong lattice panels
    c.rect(5, 39, 42, 44, wood[2])
    for px0 in (7, 20, 33):
        c.rect(px0, 40, px0 + 7, 43, dw[1])
        c.rect(px0 + 1, 41, px0 + 6, 42, tel[3])
        c.hline(px0 + 2, px0 + 5, 41, red[3])
        c.set(px0 + 3, 41, yel[4])
        c.set(px0 + 4, 42, yel[4])

    # Form-Class B Slim Upright Glowing Full-Moon Backdrop Panel (cx=24, cy=16, r=13.5)
    # Darkwood carved crescent stand arms holding the moon disc
    c.rect(11, 26, 13, 33, dw[1])
    c.rect(34, 26, 36, 33, dw[1])
    # Slim 1~2px dark navy/wood circular rim (NO thick 5px box forehead on flat disc!)
    c.ellipse(23.5, 16.5, 13.8, 13.5, nav[0])
    c.ellipse(23.5, 16.5, 12.8, 12.5, nav[2])
    # Radiant harvest full moon disc inside (r=11.5)
    for y in range(4, 30):
        for x in range(11, 37):
            dx = (x - 23.5) / 11.4
            dy = (y - 16.5) / 11.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.84:
                    c.set(x, y, org[4] if dy > 0 else yel[3])
                elif dx + dy < -0.35:
                    c.set(x, y, crm[6])
                elif dx + dy < 0.25:
                    c.set(x, y, yel[5])
                else:
                    c.set(x, y, yel[4])
    # Subtle Chuseok Moon-Rabbit & Mortar silhouette (달토끼) in warm honey-amber so it reads clearly!
    straw_col = P["straw"][3]
    for rx, ry in (
        (22, 12), (23, 13), (21, 13),  # rabbit ears
        (22, 14), (23, 14), (22, 15), (23, 15),
        (21, 16), (22, 16), (23, 16), (21, 17), (22, 17), (23, 17),
        (20, 17),  # fluffy tail
    ):
        c.set(rx, ry, straw_col)
    # Rice-cake mortar (절구) & pestle next to moon rabbit
    c.rect(25, 16, 27, 17, yel[3])
    c.hline(25, 27, 15, crm[6])
    c.line(23, 14, 26, 15, yel[3])
    # Golden cloud wisps drifting across upper-right & lower-left of moon backdrop
    for clx, cly in ((29, 10), (35, 11)):
        c.hline(clx - 3, clx + 3, cly, org[4])
        c.hline(clx - 4, clx + 2, cly + 1, yel[4])
        c.hline(clx - 2, clx + 3, cly - 1, crm[6])
    # Plum blossom & pine branch motif arching from top-left rim across moon edge
    c.line(12, 12, 18, 9, dw[2])
    c.line(15, 10, 19, 12, dw[2])
    for bx, by in ((14, 9), (18, 8), (20, 12)):
        c.set(bx, by, pnk[4])
        c.set(bx + 1, by, pnk[5])
    for gx, gy in ((12, 13), (13, 12), (16, 11)):
        c.set(gx, gy, fol[3])

    # Foreground Left: Traditional Korean Drum (북 / Buk) on carved wooden stand (x=6..20, y=21..36)
    # Wooden stand legs
    c.vline(8, 30, 35, dw[1])
    c.vline(18, 30, 35, dw[1])
    c.hline(8, 18, 33, wood[3])
    # Barrel body of drum (3/4 angled so circular front cream drumhead & red curved side both read!)
    c.ellipse(12, 27, 5.2, 5.2, dw[0])
    c.ellipse(11.5, 27, 4.5, 4.5, red[2])
    c.ellipse(11.2, 26.5, 4.0, 4.0, red[4])
    # Front circular leather drumhead shifted right-forward (cx=14, cy=27.5)
    c.ellipse(14.2, 27.5, 4.5, 4.6, dw[1])
    c.ellipse(14.2, 27.5, 3.7, 3.8, crm[5])
    # Brass tack studs around drum rim
    for sx, sy in ((10, 25), (10, 29), (12, 23), (12, 31)):
        c.set(sx, sy, yel[4])
    # Colorful Samtaegeuk swirl painted on drumhead center!
    c.rect(13, 26, 15, 27, red[3])
    c.rect(13, 28, 14, 29, blu[3])
    c.rect(15, 27, 16, 28, yel[4])
    c.set(14, 27, yel[5])

    # Foreground Right: Plump Red & Royal-Blue Silk Lucky Pouches (복주머니) (x=26..41, y=21..36)
    # Hero Crimson Silk Bokjumeoni (cx=31, cy=30)
    # Ruffled pleated silk top flare with dark crimson silk contour (y=21..25)
    c.rect(28, 22, 34, 24, red[0])
    c.hline(29, 33, 22, red[4])
    c.hline(28, 34, 23, red[3])
    c.set(30, 23, red[5])
    c.set(32, 23, red[5])
    # Golden cinch cord & hanging butterfly knot loops (전통 매듭) at neck (y=25..27)
    c.hline(28, 34, 25, yel[5])
    c.set(27, 25, yel[4])
    c.set(35, 25, yel[4])
    c.set(26, 26, yel[5])
    c.set(36, 26, yel[5])
    c.set(27, 27, red[4])
    c.set(35, 27, red[4])
    # Plump round silk pouch body (y=26..35)
    c.ellipse(31, 30.5, 5.2, 4.8, red[0])
    c.ellipse(31, 30.5, 4.3, 4.0, red[3])
    c.ellipse(30.3, 29.8, 2.8, 2.5, red[4])
    c.set(29, 28, red[5])
    # Gold embroidered '복' / longevity emblem in center of pouch
    c.rect(30, 29, 32, 31, yel[4])
    c.set(31, 30, crm[6])

    # Secondary Royal-Blue & Gold Silk Lucky Pouch nestled in front-right (cx=38, cy=32)
    c.hline(37, 39, 27, blu[4])
    c.hline(37, 39, 28, yel[4])
    c.ellipse(38, 32, 3.4, 3.1, nav[0])
    c.ellipse(38, 32, 2.6, 2.4, blu[3])
    c.set(37, 31, blu[5])
    c.set(38, 32, yel[5])

    # Small lacquer plate of pastel songpyeon / tteok rice cakes at center-front (x=21..26, y=32..35)
    c.ellipse(23.5, 34.2, 3.2, 1.6, dw[1])
    c.set(22, 33, wht[6])
    c.set(23, 33, pnk[4])
    c.set(24, 33, fol[5])
    c.set(25, 34, crm[5])

    return "mo2k-c20-lunar-newyear-gn", c.save("mo2k-c20-lunar-newyear-gn")


# ==============================================================================
# 7. mo2k-c20-sakura-picnic-st (3x3 = 48x48, Form-Class A)
# Adorable pastel-pink spring cherry-blossom festival kiosk serving
# strawberry lattes and sakura cotton candy under a floral striped awning.
# ==============================================================================
def gen_sakura_picnic_st() -> tuple[str, Path]:
    c = Canvas(48, 48)
    pnk = P["pink"]
    crm = P["cream"]
    kin = P["kinari"]
    wht = P["white"]
    gls = P["glass"]
    red = P["red"]
    yel = P["yellow"]
    fol = P["foliage"]
    mid = P["midori"]
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(5, 45, 43, 46, asp[1])
    c.hline(7, 42, 47, asp[2])

    # Soft interior kiosk shadow & white-painted side posts (strict vertical outer walls!)
    c.rect(8, 13, 39, 26, kin[0])
    # Back pastel shelf inside kiosk with syrup jars & cups
    c.hline(10, 37, 19, kin[3])
    for sx, scol in ((13, pnk[4]), (16, crm[6]), (31, red[4]), (34, pnk[5])):
        c.rect(sx, 16, sx + 1, 18, scol)

    for px in (6, 40):
        c.rect(px, 12, px + 1, 44, kin[1])
        c.vline(px, 12, 44, wht[6])

    # Form-Class A Floral Striped Awning Roof (x=4..43, y=3..14)
    # 8px deep parallel rectangular 3/4 sloped awning top (y=3..10), straight vertical stripes!
    c.rect(4, 3, 43, 11, pnk[1])
    c.hline(5, 42, 3, kin[5])  # top white trim rail
    for x in range(5, 43):
        stripe = ((x - 5) // 4) % 2
        for y in range(4, 11):
            if stripe == 0:
                col = pnk[5] if y <= 6 else (pnk[4] if y <= 8 else pnk[3])
            else:
                col = wht[6] if y <= 6 else (crm[6] if y <= 8 else crm[5])
            c.set(x, y, col)
    # Crisp 1px bright front awning edge (y=10)
    c.hline(5, 42, 10, wht[6])
    # Scalloped rounded awning valance (y=11..13) + 1px eave shadow (y=14)
    for x in range(5, 43):
        stripe = ((x - 5) // 4) % 2
        in_center = ((x - 5) % 4 in (1, 2))
        col_v = pnk[3] if stripe == 0 else crm[5]
        c.set(x, 11, pnk[2] if stripe == 0 else kin[2])
        c.set(x, 12, col_v)
        if in_center:
            c.set(x, 13, pnk[4] if stripe == 0 else crm[6])
    c.hline(8, 39, 14, pnk[0])

    # Cute Sakura Blossom Emblem Crest at top center of awning (cx=23, cy=7)
    for dx, dy in ((0, -2), (-2, -1), (2, -1), (-1, 1), (1, 1)):
        c.rect(23 + dx, 7 + dy, 24 + dx, 8 + dy, pnk[2])
        c.set(23 + dx, 7 + dy, pnk[5])
    c.rect(23, 7, 24, 8, yel[5])

    # Lush cherry-blossom floral clusters wrapping top-left & top-right awning corners!
    for gx, gy in ((5, 13), (42, 13)):
        c.ellipse(gx, gy, 3.2, 2.8, pnk[2])
        c.ellipse(gx, gy, 2.4, 2.0, pnk[4])
        c.set(gx - 1, gy - 1, pnk[5])
        c.set(gx + 1, gy, wht[6])
        c.set(gx - 2, gy + 1, fol[4])
        c.set(gx + 2, gy - 1, fol[5])

    # Form-Class A Kiosk Counter (x=6..41, y=25..45)
    c.rect(6, 25, 41, 45, kin[0])
    # 7px deep parallel rectangular 3/4 pastel cream tabletop (y=25..31)
    c.rect(7, 25, 40, 31, crm[5])
    c.hline(7, 40, 25, kin[3])
    c.rect(8, 26, 39, 30, crm[6])

    # Scattered fallen sakura petals across awning roof
    for px_s, py_s in ((10, 5), (16, 8), (32, 5), (37, 8)):
        c.set(px_s, py_s, pnk[4])
        c.set(px_s + 1, py_s, pnk[5])

    # Left Display: Fluffy Pink Sakura Cotton Candy Bouquet Stand (x=9..19, y=17..29)
    c.rect(11, 26, 17, 29, kin[1])  # dark outline around white ceramic holder base
    c.rect(12, 27, 16, 28, wht[5])
    c.hline(12, 16, 26, wht[6])
    # Three puffy sakura cotton-candy clouds on paper sticks
    for ccx, ccy, r in ((11, 21, 2.8), (17, 21, 2.8), (14, 19, 3.2)):
        c.vline(ccx, ccy + 2, 26, crm[4])  # stick
        c.ellipse(ccx, ccy, r, r * 0.9, pnk[3])
        c.ellipse(ccx - 0.4, ccy - 0.4, r * 0.72, r * 0.65, pnk[5])
        c.set(int(ccx - 1), int(ccy - 1), wht[6])

    # Center & Right Display: Layered Strawberry Lattes & Sakura Roll-Cake Dome (x=22..38)
    for lx in (23, 28):
        # Clear iced cup with pink strawberry layer, white milk, whipped cream & red berry!
        c.rect(lx, 24, lx + 2, 29, gls[4])
        c.hline(lx, lx + 2, 28, red[3])   # strawberry puree bottom
        c.hline(lx, lx + 2, 27, pnk[4])   # pink strawberry milk
        c.hline(lx, lx + 2, 26, wht[5])   # milk foam
        c.hline(lx, lx + 2, 24, wht[6])   # whipped cream dome
        c.set(lx + 1, 23, red[4])         # strawberry topping
        c.set(lx + 2, 22, pnk[4])         # pink straw
    # Glass pastry dome with sakura chiffon cake on right (x=33..38, y=23..29)
    c.hline(33, 38, 29, kin[3])
    c.rect(34, 24, 37, 28, gls[5])
    c.set(35, 23, gls[6])
    c.rect(34, 26, 37, 28, pnk[4])
    c.hline(34, 37, 26, wht[6])
    c.set(35, 25, red[3])

    # Crisp 1px bright front counter lip (y=31) & 1px under-lip shadow (y=32)
    c.hline(7, 40, 31, wht[6])
    c.hline(7, 40, 32, pnk[2])

    # Front vertical pastel pink & cream beadboard wainscot (y=33..44)
    for x in range(7, 41):
        col = pnk[4] if (x % 3 != 0) else pnk[3]
        if x > 36:
            col = pnk[3] if (x % 3 != 0) else pnk[2]
        c.vline(x, 33, 43, col)
    c.hline(7, 40, 33, pnk[5])
    c.hline(7, 40, 44, kin[1])

    # Cute center cafe chalkboard/menu plaque with blossom & latte icon (x=18..29, y=35..42)
    c.rect(18, 35, 29, 42, cedar[2])
    c.rect(19, 36, 28, 41, crm[6])
    # Little pink sakura flower & strawberry drink icon on sign
    c.set(21, 38, pnk[4])
    c.set(22, 37, pnk[4])
    c.set(22, 39, pnk[4])
    c.set(23, 38, pnk[4])
    c.set(22, 38, yel[5])
    c.hline(25, 27, 37, pnk[2])
    c.hline(25, 27, 39, pnk[2])

    return "mo2k-c20-sakura-picnic-st", c.save("mo2k-c20-sakura-picnic-st")


# ==============================================================================
# 8. mo2k-c20-beer-fest-barrel (2x2 = 32x32, Form-Class C)
# Outdoor craft-beer festival weathered oak barrel standing table topped with
# foaming golden beer pitchers, pretzels, and bunting flag.
# ==============================================================================
def gen_beer_fest_barrel() -> tuple[str, Path]:
    c = Canvas(32, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    fw = P["floorwood"]
    stl = P["steel"]
    yel = P["yellow"]
    org = P["orange"]
    crm = P["cream"]
    wht = P["white"]
    gls = P["glass"]
    blu = P["blue"]
    red = P["red"]
    asp = P["asphalt"]

    # Ground shadow (bottom-right biased ellipse)
    c.ellipse(17, 29, 10.5, 2.3, asp[0])
    c.hline(8, 26, 30, asp[1])

    # Standing Weathered Oak Barrel Body (x=7..24, y=13..29)
    for y in range(13, 30):
        # Slight barrel belly bulge in the middle
        t = (y - 21.0) / 8.5
        bulge = 1.15 * (1.0 - t * t)
        rx = 7.4 + bulge
        x_min = int(round(15.5 - rx))
        x_max = int(round(15.5 + rx))
        for x in range(x_min, x_max + 1):
            nx = (x - 15.5) / rx
            if x == x_min or x == x_max or y == 29:
                c.set(x, y, wood[0])
            else:
                # Cylindrical stave shading + vertical stave seams every 4px
                is_seam = ((x - 8) % 4 == 0)
                if is_seam:
                    col = wood[1] if nx > -0.2 else wood[2]
                elif nx < -0.45:
                    col = wood[3]
                elif nx < 0.08:
                    col = cedar[4] if y < 24 else wood[4]
                elif nx < 0.52:
                    col = wood[3]
                else:
                    col = wood[1]
                c.set(x, y, col)

    # Curved dark iron barrel hoops with metallic rivets (y=18..19 and y=25..26)
    for hy in (18, 25):
        for x in range(7, 25):
            curve = 1 if 11 <= x <= 20 else 0
            yy = hy + curve
            if c.get(x, yy)[3] > 0:
                nx = (x - 15.5) / 8.5
                col = stl[0] if abs(nx) > 0.82 else (stl[4] if nx < -0.1 else (stl[2] if nx < 0.45 else stl[1]))
                c.set(x, yy, col)
                if x in (11, 16, 20):
                    c.set(x, yy, stl[5] if x < 18 else stl[3])

    # Prominent 3/4 Elliptical Oak Standing-Table Top (x=4..27, y=8..15, 8px tall ellipse!)
    # Thick lower rim of round oak tabletop
    c.ellipse(15.5, 12.6, 11.2, 4.0, wood[0])
    c.ellipse(15.5, 12.2, 10.6, 3.5, wood[2])
    # Top sunlit oak surface ellipse
    c.ellipse(15.5, 11.2, 10.8, 3.6, wood[0])
    c.ellipse(15.5, 11.2, 10.0, 3.0, cedar[4])
    c.ellipse(15.0, 10.9, 8.2, 2.2, cedar[5])
    # Plank seams & front bright bevel on elliptical tabletop
    c.hline(7, 24, 10, cedar[3])
    c.hline(6, 25, 12, cedar[3])
    c.hline(9, 21, 13, cedar[6])

    # Festive Bavarian / Oktoberfest Bunting Flags draped around upper barrel front (y=14..18)
    flags = [(8, 14, blu[4]), (11, 15, wht[6]), (14, 15, yel[4]), (17, 15, blu[4]), (20, 15, red[4]), (23, 14, yel[4])]
    for fx, fy, fcol in flags:
        c.hline(fx, fx + 1, fy, fcol)
        c.set(fx, fy + 1, fcol)
        c.set(fx + 1, fy + 2 if 11 <= fx <= 18 else fy + 1, fcol)

    # Topped Props on Barrel Table:
    # 1) Large Foaming Golden Craft-Beer Pitcher (x=8..14, y=2..11)
    # Glass handle on left
    c.vline(7, 5, 8, gls[5])
    c.set(8, 5, gls[5])
    c.set(8, 8, gls[4])
    # Pitcher body
    c.rect(8, 3, 13, 11, wood[1])
    c.rect(9, 4, 12, 10, yel[4])
    c.vline(9, 5, 10, yel[5])      # lit golden beer
    c.vline(12, 5, 10, org[3])     # rich amber shade
    c.vline(10, 5, 9, wht[6])      # crisp glass highlight streak
    # Frothy overflowing white beer foam head with soft contour!
    c.rect(8, 2, 13, 4, crm[3])
    c.hline(9, 12, 1, crm[4])
    c.hline(9, 12, 2, wht[6])
    c.hline(9, 12, 3, wht[6])
    c.set(8, 3, crm[6])
    c.set(13, 3, wht[6])
    c.set(13, 4, wht[6])           # foam drip down side!
    c.set(13, 5, crm[6])

    # 2) Frothy Beer Mug / Stein next to pitcher (x=15..18, y=5..11)
    c.rect(15, 6, 18, 11, org[1])
    c.rect(15, 7, 17, 10, yel[4])
    c.set(15, 8, yel[5])
    c.set(18, 8, gls[5])           # mug handle
    c.set(18, 9, gls[4])
    c.hline(15, 17, 5, wht[6])     # foam cap
    c.hline(15, 18, 6, crm[6])

    # 3) Salted Bavarian Pretzel on a small ceramic coaster/plate (x=19..24, y=9..12)
    c.ellipse(21.5, 11.2, 3.0, 1.3, wht[4])
    # Pretzel knot pixels in warm baked crust brown + white salt crystals
    for px_p, py_p in ((20, 10), (21, 9), (22, 9), (23, 10), (20, 11), (21, 11), (22, 11), (23, 11)):
        c.set(px_p, py_p, fw[3] if py_p == 11 else fw[4])
    c.set(21, 10, wht[6])  # salt crystal
    c.set(23, 10, wht[6])  # salt crystal

    return "mo2k-c20-beer-fest-barrel", c.save("mo2k-c20-beer-fest-barrel")


# ==============================================================================
# 9. mo2k-c20-festival-stage-s (4x2 = 64x32, Form-Class A)
# Compact timber-and-steel neighborhood street-festival acoustic performance
# platform bordered by warm footlights, mic stand, amp, and colorful bunting.
# ==============================================================================
def gen_festival_stage_s() -> tuple[str, Path]:
    c = Canvas(64, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    stl = P["steel"]
    kuro = P["kuro"]
    yel = P["yellow"]
    org = P["orange"]
    crm = P["cream"]
    red = P["red"]
    blu = P["blue"]
    tel = P["teal"]
    wht = P["white"]
    asp = P["asphalt"]

    # Ground drop shadow along bottom & right edge
    c.rect(4, 29, 61, 30, asp[0])
    c.hline(6, 59, 31, asp[1])
    c.rect(60, 21, 62, 29, asp[1])

    # Form-Class A Compact Stage Platform (x=3..60, y=10..29)
    # Outer brushed dark-steel truss frame (strict vertical left/right walls!)
    c.rect(3, 10, 60, 29, kuro[0])
    c.hline(4, 59, 10, stl[4])  # back steel coping rail

    # 10px deep parallel rectangular 3/4 timber stage deck top (x=5..58, y=11..20)
    for y in range(11, 21):
        plank_tone = cedar[5] if (y % 3 != 0) else cedar[4]
        for x in range(5, 59):
            col = plank_tone
            if y % 3 == 0:
                col = wood[3]  # horizontal plank groove
            elif (x + y * 7) % 13 == 0:
                col = wood[3]  # plank butt-joint
            elif x > 53:
                col = cedar[4]
            c.set(x, y, col)
    # Left & right steel deck trim bars (x=4, x=59)
    c.vline(4, 11, 20, stl[3])
    c.vline(59, 11, 20, stl[2])

    # Warm amber footlight glow pools cast onto the timber deck planks!
    footlight_xs = (10, 22, 41, 53)
    for fx in footlight_xs:
        c.hline(fx - 1, fx + 1, 18, yel[4])
        c.hline(fx - 2, fx + 2, 17, cedar[6])
        # Compact black footlight housing along front edge (y=19..20)
        c.rect(fx - 1, 19, fx + 1, 20, kuro[1])
        c.set(fx, 19, crm[6])

    # Crisp 1px steel-and-timber front stage lip (y=21) & 1px shadow (y=22)
    c.hline(4, 59, 21, stl[5])
    c.hline(4, 59, 22, kuro[1])

    # Front vertical stage skirt (y=23..28) in dark steel mesh/truss panels + festive bunting!
    for y in range(23, 29):
        for x in range(4, 60):
            col = kuro[2] if (x + y) % 2 == 0 else kuro[1]
            if x in (4, 17, 46, 59):
                col = stl[2]  # vertical steel stanchions
            c.set(x, y, col)

    # Colorful triangular festival bunting swags draped on left & right front apron!
    bunting_cols = [red[4], yel[4], tel[4], org[4], blu[4]]
    for seg_x0, seg_x1 in ((5, 25), (38, 58)):
        for i, bx in enumerate(range(seg_x0, seg_x1, 4)):
            sag = 1 if (seg_x0 + 4 <= bx <= seg_x1 - 6) else 0
            by = 23 + sag
            bcol = bunting_cols[i % len(bunting_cols)]
            c.hline(bx, bx + 2, by, bcol)
            c.hline(bx, bx + 1, by + 1, bcol)
            c.set(bx + 1, by + 2, bcol)

    # Center 2-step 3/4 stage access stairs protruding slightly at front (x=27..36, y=22..30)
    c.rect(27, 22, 36, 30, kuro[0])
    # Upper step tread (y=22..24)
    c.rect(28, 22, 35, 23, cedar[5])
    c.hline(28, 35, 24, wood[2])
    # Lower step tread (y=26..27) + front riser (y=28..29)
    c.rect(28, 26, 35, 27, cedar[6])
    c.hline(28, 35, 28, stl[3])
    c.hline(28, 35, 29, kuro[1])

    # Stage Performance Gear on the 3/4 Deck:
    # 1) Left: Compact PA Monitor / Cajon Stool & Coiled Cable (x=7..13, y=6..15)
    c.rect(7, 7, 13, 15, wood[0])
    c.rect(8, 7, 12, 9, cedar[5])     # 3px 3/4 wooden cajon drum seat top
    c.hline(8, 12, 10, cedar[6])
    c.rect(8, 11, 12, 14, wood[3])    # front resonant face with soundhole
    c.set(10, 12, dw[0])

    # 2) Left-Center: Acoustic Guitar resting on mini A-frame stand (x=16..23, y=2..16)
    c.set(17, 16, kuro[1])
    c.set(21, 16, kuro[1])
    # Guitar neck & headstock rising to y=2
    c.vline(19, 2, 8, dw[2])
    c.rect(18, 2, 20, 3, wood[4])
    c.set(18, 2, stl[5])  # tuning pegs
    c.set(20, 2, stl[5])
    # Curved figure-8 spruce acoustic guitar body (y=7..15)
    c.ellipse(19, 9.2, 2.5, 2.0, wood[0])
    c.ellipse(19, 12.8, 3.4, 2.6, wood[0])
    c.ellipse(19, 9.2, 1.8, 1.4, fw[4])
    c.ellipse(19, 12.8, 2.6, 1.9, fw[4])
    c.set(18, 12, fw[5])
    c.set(19, 10, dw[0])  # soundhole
    c.hline(18, 20, 13, dw[2])  # bridge

    # 3) Center: Chrome Vocal Microphone on Weighted Round Stand (x=29..34, y=2..17)
    c.ellipse(31, 16, 2.4, 1.2, kuro[1])
    c.set(30, 16, stl[4])
    c.vline(31, 4, 15, stl[4])
    c.vline(30, 5, 15, kuro[0])
    # Boom arm & chrome dynamic mic capsule at top
    c.line(29, 5, 33, 2, stl[5])
    c.rect(32, 2, 34, 3, stl[6])
    c.set(34, 2, stl[3])
    # Coiled XLR mic cable on deck planks linking mic to amp
    for cx_c, cy_c in ((32, 16), (34, 17), (36, 16), (38, 16), (40, 15), (43, 15)):
        c.set(cx_c, cy_c, kuro[1])

    # 4) Right: 3/4 Acoustic Combo Amplifier Cabinet (x=44..55, y=5..16)
    c.rect(44, 5, 55, 16, kuro[0])
    # 4px deep 3/4 top cabinet plane (y=6..9) with strap handle & brass control panel
    c.rect(45, 6, 54, 8, kuro[3])
    c.hline(48, 51, 6, kuro[1])       # carry handle
    c.hline(45, 54, 9, yel[4])        # brass control strip + knobs
    c.set(46, 9, red[4])              # power LED
    # Front woven speaker grille (y=10..15) with corner metal protectors
    c.rect(45, 10, 54, 15, stl[2])
    for gy in range(11, 15):
        for gx in range(46, 54):
            c.set(gx, gy, kuro[2] if (gx + gy) % 2 == 0 else stl[3])
    c.set(48, 12, stl[5])             # silver amp badge logo
    c.set(49, 12, stl[5])

    return "mo2k-c20-festival-stage-s", c.save("mo2k-c20-festival-stage-s")


# ==============================================================================
# 10. mo2k-c20-fireworks-crate (2x2 = 32x32, Form-Class A)
# Festive evening festival vendor stand overflowing with colorful sparkler
# packs, glowing neon glowsticks, and star wands.
# ==============================================================================
def gen_fireworks_crate() -> tuple[str, Path]:
    c = Canvas(32, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    dw = P["darkwood"]
    stl = P["steel"]
    nav = P["navy"]
    blu = P["blue"]
    red = P["red"]
    yel = P["yellow"]
    org = P["orange"]
    pnk = P["pink"]
    tel = P["teal"]
    fol = P["foliage"]
    crm = P["cream"]
    wht = P["white"]
    asp = P["asphalt"]

    # Ground shadow
    c.rect(4, 29, 29, 30, asp[0])
    c.hline(6, 28, 31, asp[1])

    # Form-Class A Wooden Festival Vendor Stand / Display Crate (x=3..28, y=11..29)
    c.rect(3, 11, 28, 29, wood[0])
    # 7px deep parallel rectangular 3/4 compartmentalized open crate top (y=11..17)
    c.rect(4, 11, 27, 17, cedar[4])
    c.hline(4, 27, 11, cedar[5])
    # Three dark interior display cubbies inside the 3/4 top (left x=5..10, mid x=12..19, right x=21..26)
    c.rect(5, 12, 10, 16, dw[1])
    c.rect(12, 12, 19, 16, dw[1])
    c.rect(21, 12, 26, 16, dw[1])
    # Wooden cubby divider walls (x=11, x=20)
    c.vline(11, 12, 17, cedar[4])
    c.vline(20, 12, 17, cedar[4])

    # Cubby 1 (Left, x=5..10): Overflowing Colorful Handheld Sparkler Packs!
    # Crimson foil sparkler packet
    c.rect(5, 5, 8, 15, red[1])
    c.rect(5, 6, 7, 14, red[4])
    c.set(6, 8, yel[5])   # starburst print
    c.set(7, 7, crm[6])
    c.set(6, 10, org[4])
    # Royal-blue foil sparkler packet overlapping right
    c.rect(7, 7, 10, 16, nav[1])
    c.rect(8, 8, 10, 15, blu[3])
    c.set(9, 10, yel[5])
    c.set(8, 11, wht[6])
    c.hline(8, 10, 8, yel[4])  # gold top header strip

    # Cubby 2 (Middle, x=12..19): Cup/Bucket of Radiant Neon Glowsticks fanning upward!
    c.rect(13, 11, 18, 16, nav[2])
    c.hline(13, 18, 11, blu[4])
    # Vivid neon glowsticks fanning out (cyan-teal, lime-green, hot-pink, electric-yellow)
    c.line(13, 11, 12, 4, tel[5])
    c.line(14, 11, 13, 4, tel[4])
    c.line(15, 11, 15, 3, fol[6])
    c.line(16, 11, 16, 4, yel[5])
    c.line(17, 11, 18, 4, pnk[5])
    c.line(18, 11, 19, 6, pnk[4])
    # Bright neon tips
    for gx, gy in ((12, 4), (15, 3), (16, 4), (18, 4)):
        c.set(gx, gy, wht[6])

    # Cubby 3 (Right, x=21..26): Sparkling Star Wands!
    # Back pastel-pink star wand (cx=22, cy=7)
    c.vline(22, 8, 15, crm[5])
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        c.set(22 + dx, 6 + dy, pnk[4])
    c.set(22, 6, wht[6])

    # Hero glowing Golden 5-Point Star Wand rising higher (cx=25, cy=5)
    c.vline(25, 7, 16, yel[4])
    star_pts = [
        (25, 2),
        (24, 3), (25, 3), (26, 3),
        (22, 4), (23, 4), (24, 4), (25, 4), (26, 4), (27, 4), (28, 4),
        (23, 5), (24, 5), (25, 5), (26, 5), (27, 5),
        (23, 6), (24, 6), (26, 6), (27, 6),
        (22, 7), (28, 7),
    ]
    for sx, sy in star_pts:
        dist = abs(sx - 25) + abs(sy - 4)
        col = crm[6] if dist <= 1 else (yel[5] if dist <= 2 else yel[3])
        c.set(sx, sy, col)
    # Little sparkle twinkle pixels around star wand
    c.set(21, 2, crm[6])
    c.set(29, 2, yel[5])

    # Crisp 1px bright cedar front crate rim (y=17) & 1px overhang shadow (y=18)
    c.hline(4, 27, 17, cedar[6])
    c.hline(4, 27, 18, wood[1])

    # Front vertical crate body (y=19..28) with warm horizontal timber slats & steel corner brackets
    for y in range(19, 29):
        for x in range(4, 28):
            if y in (22, 25):
                col = wood[2]  # slat seam
            else:
                col = cedar[4] if x < 23 else cedar[3]
            c.set(x, y, col)
    # Iron corner L-brackets
    for bx in (4, 26):
        c.rect(bx, 19, bx + 1, 20, stl[2])
        c.rect(bx, 27, bx + 1, 28, stl[2])
    c.set(4, 19, stl[4])
    c.set(4, 27, stl[4])

    # Festive Evening Fireworks Promo Sign nailed on front of crate (x=8..23, y=20..27)
    c.rect(8, 20, 23, 27, nav[0])
    c.rect(9, 21, 22, 26, nav[2])
    c.hline(9, 22, 21, blu[3])
    # Mini firework burst icon + bright price tags on navy sign
    c.set(12, 23, crm[6])
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1), (0, 1), (-2, 0), (2, 0)):
        c.set(12 + dx, 23 + dy, yel[5] if abs(dx) + abs(dy) == 1 else pnk[4])
    c.hline(16, 20, 22, yel[5])
    c.hline(16, 21, 24, crm[6])
    c.set(17, 25, org[4])
    c.set(19, 25, tel[4])

    return "mo2k-c20-fireworks-crate", c.save("mo2k-c20-fireworks-crate")


# ==============================================================================
# Labeled 4x Nearest-Neighbor QA Contact Sheet (preview_4x.png)
# ==============================================================================
def build_preview_4x(items: list[tuple[str, Path, str]]) -> Path:
    scale = 4
    cols = 3
    rows = math.ceil(len(items) / cols)
    cell_w = 300
    cell_h = 250
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 54 + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 27, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c20_b04 (Halloween / Chuseok / Lunar New Year / Night Market / Street Festival) 4x QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (name, path, meta) in enumerate(items):
        r = idx // cols
        col = idx % cols
        x0 = pad + col * cell_w
        y0 = 50 + r * cell_h

        # Card background with subtle checkerboard inside sprite viewport
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(42, 40, 56, 255), outline=(84, 76, 104, 255))

        sp = Image.open(path).convert("RGBA")
        sw, sh = sp.size
        up = sp.resize((sw * scale, sh * scale), Image.Resampling.NEAREST)

        # Draw 16px*4 (=64px) tile grid behind sprite
        vx = x0 + (cell_w - up.width) // 2
        vy = y0 + 18 + (192 - up.height) // 2
        for gy in range(0, up.height, 8 * scale):
            for gx in range(0, up.width, 8 * scale):
                chk = (54, 52, 68, 255) if ((gx // (8 * scale) + gy // (8 * scale)) % 2 == 0) else (47, 45, 61, 255)
                draw.rectangle([vx + gx, vy + gy, vx + min(gx + 8 * scale, up.width) - 1, vy + min(gy + 8 * scale, up.height) - 1], fill=chk)
        # 16px tile boundary lines
        for tx in range(0, sw + 1, 16):
            draw.line([(vx + tx * scale, vy), (vx + tx * scale, vy + up.height)], fill=(72, 70, 90, 255))
        for ty in range(0, sh + 1, 16):
            draw.line([(vx, vy + ty * scale), (vx + up.width, vy + ty * scale)], fill=(72, 70, 90, 255))

        sheet.alpha_composite(up, (vx, vy))

        # Also paste 1x actual size preview in top-right of card
        sheet.alpha_composite(sp, (x0 + cell_w - sw - 14, y0 + 12))

        draw.text((x0 + 12, y0 + cell_h - 36), f"{idx + 1}. {name}", fill=(250, 243, 220, 255), font=font)
        draw.text((x0 + 12, y0 + cell_h - 22), f"{sw}x{sh}px ({sw // 16}x{sh // 16}) | {meta}", fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    specs = [
        (*gen_halloween_pumpk(), "Class C"),
        (*gen_halloween_arch(), "Class C"),
        (*gen_nightmarket_stl(), "Class A"),
        (*gen_flea_market_tbl(), "Class A"),
        (*gen_festival_lanterns(), "Class C"),
        (*gen_lunar_newyear_gn(), "Class B"),
        (*gen_sakura_picnic_st(), "Class A"),
        (*gen_beer_fest_barrel(), "Class C"),
        (*gen_festival_stage_s(), "Class A"),
        (*gen_fireworks_crate(), "Class A"),
    ]
    preview = build_preview_4x(specs)
    print(f"Generated {len(specs)} pieces in {PIECES_DIR}")
    print(f"Generated 4x QA sheet: {preview}")


if __name__ == "__main__":
    main()
