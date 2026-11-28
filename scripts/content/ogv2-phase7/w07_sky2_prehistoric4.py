#!/usr/bin/env python3
"""OGv2 Phase 7 Worker P7-07 — Sky Island (2) & Prehistoric (4) Pure 1-Pass Sprites.

Generates 6 authentic 16px-grid 3/4 top-down RPG pixel-art sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255, pv=0, av=0, pure_black=0,
zero Latin letters/numerals, prominent 3/4 top planes):
  1. si-ogv2-harpy-feather-totem.png     (32x48, 2x3) — Sky-island marble wind column w/ gold-azure wing feathers & chimes
  2. si-ogv2-aether-bridge-arch.png      (64x32, 4x2) — Sky-island marble & gold balustrade bridge w/ cyan aether runes
  3. ph-ogv2-bld-mammoth-rib-chieftain.png (96x96, 6x6) — Prehistoric mammoth-rib & tusk chieftain hide lodge (dx=2..3)
  4. ph-ogv2-bld-shaman-cave-shrine.png  (96x80, 6x5) — Mossy prehistoric crag cave shrine w/ beast/sun ochre art (dx=2..3)
  5. ph-ogv2-dino-egg-nest.png           (48x32, 3x2) — Woven fern-and-branch nest cradling 4 speckled turquoise/cream eggs
  6. ph-ogv2-obsidian-knapping-pit.png   (48x32, 3x2) — Stone-age obsidian knapping pit w/ antler hammers, spearheads & pelt mat
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.buf[y][x] = c

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        im.save(path, "PNG")


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def _quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 48,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


# ===========================================================================
# 1. si-ogv2-harpy-feather-totem.png (32x48, 2x3 tiles)
#    Sky-island carved white-marble wind column adorned with giant
#    golden-and-azure wing feathers, ribbons & brass wind chimes.
# ===========================================================================


def build_harpy_feather_totem() -> Canvas:
    cv = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    gl = R["glass"]
    tl = R["teal"]
    pv = R["pavement"]
    cr = R["cream"]

    # 1. Grounded bottom-right contact shadow (opaque dark slate/pavement)
    cv.disc(17.5, 44.5, 11.5, 2.6, pv[0])
    cv.hline(9, 27, 46, pv[0])
    cv.hline(12, 25, 47, pv[1])

    # 2. Flowing sky-silk ribbons in background layer (behind chimes, drifting right)
    left_ribbon = [
        (7, 23), (6, 25), (5, 27), (5, 29), (6, 31),
        (7, 33), (8, 35), (7, 37), (6, 39), (7, 40),
    ]
    for i, (rx, ry) in enumerate(left_ribbon):
        shade = gl[5] if i < 4 else (bl[4] if i < 7 else bl[3])
        edge = bl[1] if i >= 5 else gl[2]
        cv.px(rx - 1, ry, edge)
        cv.px(rx, ry, shade)
        cv.px(rx + 1, ry, gl[6] if i % 3 == 0 else bl[3])
    cv.px(6, 41, yl[4])  # ribbon gold bead tassel

    right_ribbon = [
        (24, 23), (25, 25), (26, 27), (27, 29), (28, 31),
        (28, 33), (27, 35), (28, 37), (29, 39), (30, 40),
    ]
    for i, (rx, ry) in enumerate(right_ribbon):
        shade = gl[5] if i < 4 else (bl[4] if i < 7 else bl[3])
        edge = bl[1]
        cv.px(rx - 1, ry, bl[3])
        cv.px(rx, ry, shade)
        cv.px(rx + 1, ry, edge)
    cv.px(30, 41, yl[4])

    # 3. Giant Harpy Wing Feathers flaring out from behind the marble column
    #    3 tiered feathers per side: outer gold-tipped azure primary, mid teal-azure, lower cream-gold down
    def draw_wing_side(sign: int) -> None:
        cx = 15.5 + sign * 4.5
        # Primary upper feather (sweeps high to y=3..18)
        p_pts = _quad_bezier(
            (cx, 20.0),
            (15.5 + sign * 9.5, 11.0),
            (15.5 + sign * 14.0, 3.0),
            steps=32,
        )
        for idx, (fx, fy) in enumerate(p_pts):
            ix, iy = int(round(fx)), int(round(fy))
            t = idx / 32.0
            # Outer dark feather edge + inner barbs hanging 2..4px below rachis
            barb_len = 4 if 0.18 < t < 0.78 else (3 if t <= 0.9 else 2)
            for dy in range(-1, barb_len + 1):
                py = iy + dy
                if dy == -1:
                    col = yl[2] if t > 0.65 else bl[1]
                elif dy == 0:
                    # Golden quill / rachis & gilded feather tip
                    col = yl[5] if t > 0.72 else yl[4]
                elif dy == 1:
                    col = yl[4] if t > 0.78 else (gl[6] if t < 0.45 else gl[5])
                elif dy == 2:
                    col = yl[3] if t > 0.82 else (bl[4] if (ix + py) % 2 == 0 else gl[4])
                else:
                    col = bl[2] if dy == barb_len else bl[3]
                cv.px(ix, py, col)
                if sign < 0 and dy >= 0 and t < 0.7:
                    cv.px(ix + 1, py, gl[5] if dy == 1 else bl[3])
                elif sign > 0 and dy >= 0 and t < 0.7:
                    cv.px(ix - 1, py, gl[4] if dy == 1 else bl[2])

        # Secondary middle feather (sweeps outward to y=11..24)
        s_pts = _quad_bezier(
            (cx, 22.0),
            (15.5 + sign * 10.0, 17.5),
            (15.5 + sign * 14.5, 12.0),
            steps=26,
        )
        for idx, (fx, fy) in enumerate(s_pts):
            ix, iy = int(round(fx)), int(round(fy))
            t = idx / 26.0
            barb_len = 3 if 0.15 < t < 0.8 else 2
            for dy in range(0, barb_len + 1):
                py = iy + dy
                if dy == 0:
                    col = yl[4] if t > 0.70 else tl[5]
                elif dy == 1:
                    col = yl[3] if t > 0.78 else tl[4]
                elif dy == 2:
                    col = bl[3] if t < 0.65 else tl[2]
                else:
                    col = bl[1]
                cv.px(ix, py, col)

        # Lower golden-cream covert feather (y=19..28)
        c_pts = _quad_bezier(
            (cx, 24.0),
            (15.5 + sign * 8.0, 22.5),
            (15.5 + sign * 11.5, 19.0),
            steps=18,
        )
        for idx, (fx, fy) in enumerate(c_pts):
            ix, iy = int(round(fx)), int(round(fy))
            t = idx / 18.0
            cv.px(ix, iy, yl[5] if t < 0.5 else yl[4])
            cv.px(ix, iy + 1, cr[6] if t < 0.55 else yl[3])
            cv.px(ix, iy + 2, cr[3] if t < 0.65 else yl[1])

    draw_wing_side(-1)
    draw_wing_side(+1)

    # 4. Stepped Octagonal White-Marble Plinth Base (y=36..45, x=5..26)
    # Lower plinth top plane (3/4 octagonal bevel, y=39..41)
    cv.hline(7, 24, 39, cw[0])
    cv.hline(6, 25, 40, wh[6])
    cv.hline(5, 26, 41, wh[5])
    cv.px(5, 40, cw[1])
    cv.px(26, 40, cw[1])
    cv.px(5, 41, cw[0])
    cv.px(26, 41, cw[0])
    # Lower plinth front riser (y=42..45)
    for y in range(42, 46):
        cv.px(5, y, cw[0])
        cv.px(26, y, cw[0])
        for x in range(6, 26):
            if y == 45:
                c = cw[1] if x < 18 else cw[0]
            elif x < 9:
                c = wh[5]
            elif x < 16:
                c = wh[4]
            elif x < 22:
                c = wh[3]
            else:
                c = cw[2]
            cv.px(x, y, c)
    # Gold meander trim & azure inlay on plinth front
    for x in range(8, 24, 3):
        cv.px(x, 43, yl[3] if x < 18 else yl[2])
        cv.px(x + 1, 43, yl[4] if x < 18 else yl[3])
    cv.px(15, 43, gl[5])
    cv.px(16, 43, gl[4])

    # Upper plinth collar & gold torus molding (y=35..39)
    cv.hline(9, 22, 35, yl[1])
    cv.hline(8, 23, 36, yl[5])
    cv.hline(8, 23, 37, yl[3])
    cv.px(8, 36, yl[2])
    cv.px(23, 36, yl[1])
    cv.px(8, 37, yl[1])
    cv.px(23, 37, yl[0])
    # Marble collar step top (y=38..39)
    cv.hline(8, 23, 38, wh[6])
    cv.hline(8, 23, 39, wh[4])
    cv.px(7, 38, cw[1])
    cv.px(24, 38, cw[0])

    # 5. Carved Fluted White-Marble Column Shaft (y=13..35, x=10..21)
    shaft_shade = [
        cw[0],  # x=10 left outline
        wh[4],  # x=11 left bevel
        wh[6],  # x=12 sunlit ridge
        wh[5],  # x=13 flute hollow
        wh[6],  # x=14 sunlit ridge
        wh[4],  # x=15 flute hollow
        wh[5],  # x=16 mid ridge
        cw[3],  # x=17 flute hollow
        cw[4],  # x=18 shaded ridge
        cw[2],  # x=19 flute shadow
        cw[1],  # x=20 deep right cylinder
        cw[0],  # x=21 right outline
    ]
    for y in range(13, 35):
        for dx, col in enumerate(shaft_shade):
            x = 10 + dx
            c = col
            # Top capital under-shadow
            if y in (13, 14) and 1 <= dx <= 10:
                c = cw[2] if dx < 6 else cw[1]
            cv.px(x, y, c)

    # Golden Wing-Binding Collar & Horizontal Chime Crossbar (y=20..24)
    # Crossbar arms extending to x=4..10 and x=21..27
    cv.hline(4, 27, 21, yl[5])
    cv.hline(4, 27, 22, yl[3])
    cv.px(3, 21, yl[4])
    cv.px(3, 22, yl[1])
    cv.px(28, 21, yl[3])
    cv.px(28, 22, yl[1])
    # Central ornate golden collar band around shaft (x=9..22, y=19..24)
    cv.hline(10, 21, 19, yl[1])
    cv.hline(9, 22, 20, yl[5])
    cv.hline(9, 22, 21, yl[4])
    cv.hline(9, 22, 22, yl[3])
    cv.hline(9, 22, 23, yl[2])
    cv.hline(10, 21, 24, yl[1])
    cv.px(9, 20, yl[2])
    cv.px(22, 20, yl[1])
    # Central glowing sky-sapphire crest gem on collar (x=14..17, y=20..23)
    cv.rect(14, 20, 17, 23, bl[1])
    cv.px(14, 20, gl[6])
    cv.px(15, 20, gl[5])
    cv.px(14, 21, gl[5])
    cv.px(15, 21, gl[6])
    cv.px(16, 21, bl[4])
    cv.px(15, 22, bl[3])
    cv.px(16, 22, bl[2])

    # Carved golden spiral wind-relief band on lower column (y=28..30)
    cv.hline(11, 20, 29, cw[3])
    for x in (12, 15, 18):
        cv.px(x, 28, yl[4] if x < 17 else yl[3])
        cv.px(x + 1, 29, gl[5] if x == 15 else yl[3])
        cv.px(x, 30, yl[2])

    # 6. Hanging Brass Wind Chimes under both crossbar arms
    chime_specs = [
        (5, 23, 31),
        (7, 23, 34),
        (9, 23, 29),
        (22, 23, 29),
        (24, 23, 34),
        (26, 23, 31),
    ]
    for cx, y0, y1 in chime_specs:
        cv.px(cx, y0, cw[2])  # fine silver suspension thread
        for y in range(y0 + 1, y1 + 1):
            if y == y0 + 1:
                c = wh[6]  # specular brass rim
            elif (y - y0) % 3 == 0:
                c = yl[5]
            elif cx < 16:
                c = yl[4]
            else:
                c = og[4] if y % 2 == 0 else yl[3]
            cv.px(cx, y, c)
        # Hanging wind-catcher diamond clapper below longest tube
        if y1 == 34:
            cv.px(cx, y1 + 1, cw[3])
            cv.px(cx, y1 + 2, gl[5])
            cv.px(cx - 1, y1 + 3, yl[4])
            cv.px(cx, y1 + 3, gl[6])
            cv.px(cx + 1, y1 + 3, yl[3])
            cv.px(cx, y1 + 4, yl[2])

    # 7. Prominent 3/4 Carved Marble Ionic Capital & Sunlit Top Plane (y=4..13, x=7..24)
    # Broad 3/4 oval/octagonal abacus top plane (y=4..9 — clearly visible flat top!)
    for y in range(4, 10):
        half_w = {4: 5, 5: 7, 6: 8, 7: 8, 8: 7, 9: 6}[y]
        xa, xb = 15 - half_w, 16 + half_w
        for x in range(xa, xb + 1):
            if y == 4 or x == xa or x == xb:
                c = cw[0] if (y >= 8 or x == xb) else cw[1]
            elif y == 9:
                c = wh[3]
            elif y == 5:
                c = wh[6]
            else:
                c = wh[6] if x < 17 else wh[5]
            cv.px(x, y, c)

    # Inlaid glowing cyan wind-vortex sigil on the flat marble top plane (y=5..8, x=12..19)
    cv.hline(13, 18, 6, gl[4])
    cv.hline(13, 18, 7, tl[4])
    cv.px(14, 5, yl[4])
    cv.px(17, 5, yl[4])
    cv.px(15, 6, gl[6])
    cv.px(16, 6, wh[6])
    cv.px(15, 7, wh[6])
    cv.px(16, 7, gl[6])
    cv.px(12, 6, yl[4])
    cv.px(19, 7, yl[3])
    cv.px(14, 8, yl[3])
    cv.px(17, 8, yl[3])

    # Carved Ionic volute scrolls & golden finial trim on front of capital (y=9..13, x=7..24)
    for side_x, is_left in ((8, True), (22, False)):
        # Volute scroll disc
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                vx, vy = side_x + dx - (0 if is_left else 1), 10 + dy
                if dx in (-1, 2) and dy in (-1, 2):
                    continue
                if dx in (0, 1) and dy in (0, 1):
                    cv.px(vx, vy, yl[5] if (dx == 0 and dy == 0) else yl[3])
                else:
                    cv.px(vx, vy, wh[5] if is_left else wh[3])
        # Outer outline on volute
        ox = side_x - 2 if is_left else side_x + 2
        cv.vline(ox, 9, 12, cw[0])
        cv.px(side_x, 13, cw[0])

    # Front echinus egg-and-dart molding between volutes (x=10..21, y=10..12)
    cv.hline(10, 21, 10, yl[4])
    for x in range(10, 22):
        cv.px(x, 11, wh[6] if x % 2 == 0 else cw[2])
        cv.px(x, 12, yl[3] if x < 17 else yl[2])

    return cv


# ===========================================================================
# 2. si-ogv2-aether-bridge-arch.png (64x32, 4x2 tiles)
#    Sky-island white-marble & gold low balustrade walkway bridge inlaid with
#    glowing cyan aether runes across its 3/4 stone deck.
# ===========================================================================


def build_aether_bridge_arch() -> Canvas:
    cv = Canvas(64, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    ti = R["tile"]
    pv = R["pavement"]
    cr = R["cream"]

    # Gentle bridge arch lift function across x=0..63 (0 at ends, -3 at crown)
    def arch_dy(x: int) -> int:
        nx = (x - 31.5) / 31.5
        return -int(round(3.0 * max(0.0, 1.0 - nx * nx)))

    # 1. Left & Right Marble Bridge Abutment Foundations & Ground Shadows
    cv.hline(1, 15, 30, pv[0])
    cv.hline(2, 16, 31, pv[1])
    cv.hline(49, 63, 30, pv[0])
    cv.hline(50, 63, 31, pv[1])

    # 2. Recessed Dark Sky-Vault Soffit & Arch Ring underneath deck (y=21..30)
    #    Open sky cutout under center of arch (x=15..48, y=27..31 stays TRANSPARENT!)
    for x in range(0, 64):
        dy = arch_dy(x)
        deck_bot = 22 + dy
        # Arch intrados (inner curve of open vault under bridge)
        if 12 <= x <= 51:
            nx = (x - 31.5) / 20.0
            vault_top = int(round(25.0 + 5.2 * (nx * nx)))
        else:
            vault_top = 31

        for y in range(deck_bot, min(31, vault_top + 2)):
            if 12 <= x <= 51 and y >= vault_top + 2:
                continue
            if 12 <= x <= 51 and y == vault_top + 1:
                # Recessed inner vault soffit & glowing cyan under-arch aether conduit
                if x in (20, 26, 31, 32, 37, 43):
                    cv.px(x, y, gl[5])
                else:
                    cv.px(x, y, ti[1])
            elif 12 <= x <= 51 and y == vault_top:
                # Golden-rimmed arch extrados/intrados voussoir ring
                cv.px(x, y, yl[3] if (x // 3) % 2 == 0 else yl[4])
            elif 11 <= x <= 52 and y == vault_top - 1:
                cv.px(x, y, wh[5] if x < 34 else wh[3])
            else:
                # Ashlar marble spandrel & abutment masonry
                is_joint = ((y - dy) % 3 == 0) or ((x + (y // 3) * 4) % 7 == 0)
                if x == 0 or x == 63 or y == 30:
                    c = cw[0]
                elif is_joint:
                    c = cw[2] if x < 42 else cw[1]
                else:
                    c = wh[4] if x < 20 else (wh[3] if x < 46 else cw[3])
                cv.px(x, y, c)

    # Ornate Golden Keystone w/ Cyan Aether Prism at center arch crown (x=29..34, y=21..25)
    cv.rect(29, 21, 34, 25, yl[2])
    cv.rect(30, 21, 33, 24, yl[4])
    cv.px(30, 21, yl[5])
    cv.px(31, 22, gl[6])
    cv.px(32, 22, gl[5])
    cv.px(31, 23, gl[5])
    cv.px(32, 23, tl[4])
    cv.hline(29, 34, 25, yl[1])

    # 3. Wide 3/4 White-Marble Walkway Deck Top Plane (12px deep top plane -> ~38% of height!)
    #    Deck spans y = (9 + dy) .. (20 + dy) across all x=0..63
    for x in range(0, 64):
        dy = arch_dy(x)
        y_top = 9 + dy
        y_bot = 20 + dy
        for y in range(y_top, y_bot + 1):
            ry = y - y_top  # 0..11 across deck depth
            # Center glowing Aether Rune Channel at ry = 4..7
            if ry in (3, 8):
                # Gold filigree channel border
                c = yl[4] if ry == 3 else yl[3]
            elif 4 <= ry <= 7:
                # Deep sapphire channel bed
                c = gl[1] if (ry in (4, 7)) else ti[0]
            else:
                # Sunlit white-marble paving slabs w/ subtle perspective slab seams
                slab_seam = (x % 8 == 0) or (ry in (0, 11))
                vein = _hash2(x, ry, 17)
                if slab_seam:
                    c = cw[3] if x < 44 else cw[2]
                elif vein < 28:
                    c = cr[6]
                elif vein < 75:
                    c = wh[6]
                else:
                    c = wh[5] if ry < 3 else wh[6]
            cv.px(x, y, c)

    # Inlaid Geometric Cyan Aether Runes along the deck channel (strictly non-letter geometric sigils:
    # linked diamonds, chevrons, star-nodes & wave conduits)
    rune_centers = [6, 15, 24, 32, 40, 49, 57]
    for idx, rx in enumerate(rune_centers):
        dy = arch_dy(rx)
        cy = 14 + dy  # middle of ry=4..7 (y_top+5)
        # Connecting luminous conduit line between rune nodes
        for lx in range(max(0, rx - 5), min(63, rx + 6)):
            ldy = arch_dy(lx)
            cv.px(lx, 14 + ldy, gl[4])
            cv.px(lx, 15 + ldy, tl[3])
        if idx % 2 == 0:
            # Diamond star-sigil
            cv.px(rx, cy - 1, gl[6])
            cv.px(rx - 2, cy, tl[4])
            cv.px(rx - 1, cy, gl[5])
            cv.px(rx, cy, wh[6])
            cv.px(rx + 1, cy, gl[6])
            cv.px(rx + 2, cy, tl[4])
            cv.px(rx - 1, cy + 1, gl[4])
            cv.px(rx, cy + 1, gl[6])
            cv.px(rx + 1, cy + 1, gl[5])
            cv.px(rx, cy + 2, tl[4])
        else:
            # Concentric ring / double-chevron vortex sigil
            cv.px(rx - 2, cy, gl[5])
            cv.px(rx - 1, cy - 1, gl[6])
            cv.px(rx + 1, cy - 1, gl[5])
            cv.px(rx + 2, cy, gl[5])
            cv.px(rx, cy, wh[6])
            cv.px(rx, cy + 1, gl[6])
            cv.px(rx - 1, cy + 2, tl[4])
            cv.px(rx + 1, cy + 2, tl[4])

    # 4. North (Back) Low Marble & Gold Balustrade (y = 4+dy .. 9+dy)
    for x in range(0, 64):
        dy = arch_dy(x)
        yt = 4 + dy
        # Top flat marble rail (2px top plane + 1px gold trim)
        cv.px(x, yt, cw[0])
        cv.px(x, yt + 1, wh[6])
        cv.px(x, yt + 2, yl[4] if x % 2 == 0 else yl[5])
        # Carved balusters every 3px with open sky slots between them
        if x % 3 in (0, 1):
            col = wh[5] if (x % 3 == 0) else cw[3]
            cv.px(x, yt + 3, col)
            cv.px(x, yt + 4, wh[4] if (x % 3 == 0) else cw[2])
        else:
            # Open air slot between north balusters (transparent at yt+3, deck curb shadow at yt+4)
            cv.px(x, yt + 3, TRANSPARENT)
            cv.px(x, yt + 4, cw[2])
        # Base plinth molding along north edge of deck
        cv.px(x, yt + 5, cw[3])

    # 5. South (Front) Low Marble & Gold Balustrade (y = 18+dy .. 23+dy)
    for x in range(0, 64):
        dy = arch_dy(x)
        ys = 18 + dy
        cv.px(x, ys, cw[1])          # inner shadow edge against deck
        cv.px(x, ys + 1, wh[6])      # sunlit 3/4 handrail top surface!
        cv.px(x, ys + 2, yl[4])      # golden handrail fillet
        if x % 3 in (0, 1):
            cv.px(x, ys + 3, wh[5] if x % 3 == 0 else cw[3])
            cv.px(x, ys + 4, wh[3] if x % 3 == 0 else cw[2])
        else:
            cv.px(x, ys + 3, ti[1])  # dark open baluster gap
            cv.px(x, ys + 4, ti[0])
        cv.px(x, ys + 5, yl[3] if x < 44 else yl[2])  # golden cornice molding above arch

    # 6. Four Sculpted Marble & Gold Bridge Bollard Piers (North & South pairs)
    pier_xs = [2, 20, 39, 57]
    for px0 in pier_xs:
        dy = arch_dy(px0 + 2)
        # North pier (px0..px0+4, y = 2+dy .. 9+dy)
        ny = 2 + dy
        cv.rect(px0, ny + 1, px0 + 4, ny + 7, wh[4])
        cv.frame_color = cw[0]
        cv.hline(px0, px0 + 4, ny + 1, cw[0])
        cv.vline(px0, ny + 1, ny + 7, cw[0])
        cv.vline(px0 + 4, ny + 1, ny + 7, cw[0])
        # 3/4 square top cap of north pier
        cv.rect(px0 + 1, ny + 2, px0 + 3, ny + 3, wh[6])
        # Golden finial & glowing cyan beacon orb on north pier
        cv.px(px0 + 2, ny, gl[6])
        cv.px(px0 + 1, ny + 1, yl[4])
        cv.px(px0 + 2, ny + 1, wh[6])
        cv.px(px0 + 3, ny + 1, yl[3])
        cv.hline(px0 + 1, px0 + 3, ny + 4, yl[4])

        # South pier (px0..px0+4, y = 16+dy .. 24+dy)
        sy = 16 + dy
        cv.rect(px0, sy + 1, px0 + 4, sy + 8, wh[4])
        cv.hline(px0, px0 + 4, sy + 1, cw[0])
        cv.vline(px0, sy + 1, sy + 8, cw[0])
        cv.vline(px0 + 4, sy + 1, sy + 8, cw[0])
        cv.hline(px0, px0 + 4, sy + 8, yl[2])
        # 3/4 square top cap of south pier
        cv.rect(px0 + 1, sy + 2, px0 + 3, sy + 3, wh[6])
        # Golden finial & cyan beacon orb on south pier
        cv.px(px0 + 2, sy, gl[6])
        cv.px(px0 + 1, sy + 1, yl[5])
        cv.px(px0 + 2, sy + 1, gl[5])
        cv.px(px0 + 3, sy + 1, yl[3])
        # Front golden relief shield on south pier
        cv.hline(px0 + 1, px0 + 3, sy + 4, yl[4])
        cv.px(px0 + 2, sy + 5, bl[4])
        cv.px(px0 + 2, sy + 6, yl[3])

    return cv


# ===========================================================================
# 3. ph-ogv2-bld-mammoth-rib-chieftain.png (96x96, 6x6 tiles)
#    Prehistoric chieftain lodge framed by giant curved ivory mammoth tusks &
#    ribs over warm stitched mammoth-hide roof, skull crest & hide entrance
#    at dx=2..3 (x=32..63).
# ===========================================================================


def build_mammoth_rib_chieftain() -> Canvas:
    cv = Canvas(96, 96)
    cr = R["cream"]
    wh = R["white"]
    cd = R["cedar"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    so = R["soil"]
    st = R["stone"]
    fg = R["flagstone"]
    br = R["brick"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]
    ik = R["ink"]
    sw = R["straw"]
    ms = R["moss"]

    # 1. Grounded bottom-right prehistoric earth & megalith shadow (y=84..93)
    cv.disc(49.5, 86.0, 42.5, 7.5, ik[0])
    cv.disc(50.5, 87.5, 42.0, 6.8, so[0])

    # 2. Circular Megalithic Fieldstone & Timber Ring Wall Base (y=58..88, x=9..86)
    for y in range(58, 89):
        t_row = (y - 58) / 30.0
        half_w = int(round(37.5 - 3.5 * (1.0 - t_row) * (1.0 - t_row)))
        xa, xb = 47 - half_w, 48 + half_w
        for x in range(xa, xb + 1):
            nx = (x - 47.5) / max(1.0, half_w)
            h = _hash2(x // 3, y // 3, 31)
            if x == xa or x == xb or y == 88:
                c = dw[0]
            elif y >= 76:
                # Heavy megalithic river-boulder foundation blocks
                mortar = ((y - 76) % 4 == 0) or ((x + (y // 4) * 5) % 8 == 0)
                if mortar:
                    c = st[1] if nx > 0.2 else st[2]
                elif nx < -0.35:
                    c = st[5] if h > 110 else fg[4]
                elif nx < 0.25:
                    c = st[4] if h > 95 else fg[3]
                else:
                    c = st[2] if h > 100 else st[1]
                # Patches of moss between lower boulders
                if y >= 83 and h < 34 and abs(x - 48) > 17:
                    c = ms[2] if nx < 0 else ms[1]
            else:
                # Daubed timber & stretched rawhide lower wall (y=58..75)
                log_groove = (y % 4 == 0)
                if log_groove:
                    c = dw[1] if nx > 0.2 else wd[1]
                elif nx < -0.35:
                    c = cd[4] if h > 90 else wd[5]
                elif nx < 0.25:
                    c = cd[3] if h > 90 else wd[4]
                else:
                    c = wd[2] if h > 90 else dw[2]
            cv.px(x, y, c)

    # Red-ochre & cream tribal wall spirals/zigzags on flanking hide wall panels
    for panel_cx in (23, 72):
        # Stretched pale tan hide banner on wall (y=64..76)
        cv.rect(panel_cx - 5, 64, panel_cx + 5, 76, dw[1])
        cv.rect(panel_cx - 4, 65, panel_cx + 4, 75, cd[5] if panel_cx < 48 else cd[4])
        # Geometric ochre chevron & diamond motif (zero letters!)
        for dx in range(-3, 4):
            wy = 68 + abs(dx) % 2
            cv.px(panel_cx + dx, wy, br[4])
            cv.px(panel_cx + dx, wy + 4, rd[3])
        cv.px(panel_cx, 70, cr[5])
        cv.px(panel_cx - 1, 70, og[4])
        cv.px(panel_cx + 1, 70, og[4])

    # 3. Massive 3/4 Domed Stitched Mammoth-Hide Roof (y=15..63, x=9..86 — 48px tall top dome!)
    cx_dome, cy_dome = 47.5, 55.0
    rx_dome, ry_dome = 39.5, 40.0
    for y in range(15, 64):
        for x in range(8, 88):
            dx = (x - cx_dome) / rx_dome
            # Flattened slightly at bottom eaves to form a full 3/4 lodge dome
            dy = (y - cy_dome) / (ry_dome if y <= cy_dome else 10.5)
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            # Lighting vector from top-left (-0.42, -0.52)
            ldx = dx + 0.36
            ldy = (y - 30.0) / 34.0
            illum = 1.0 - 0.62 * math.sqrt(ldx * ldx + ldy * ldy)
            # Irregular patchwork hide seams (radial + concentric leather pelts)
            angle = math.atan2(y - 36.0, x - 47.5)
            ring_d = math.hypot((x - 47.5) * 0.85, (y - 34.0) * 1.15)
            seam_r = abs((ring_d % 11.0) - 5.5) < 0.52
            seam_a = abs(((angle + math.pi) % 0.78) - 0.39) < 0.042 and ring_d > 7.0
            n = _hash2(x, y, 73)

            if r2 > 0.94:
                c = dw[0] if dx > 0 else dw[1]
            elif seam_r or seam_a:
                # Coarse rawhide sinew cross-stitching along pelt seams!
                if (x + y) % 3 == 0:
                    c = cr[4] if illum > 0.52 else cr[2]
                else:
                    c = dw[2] if illum > 0.45 else dw[1]
            else:
                # Distinct warm mammoth-hide & ochre-tanned pelt patches
                patch_id = (int(ring_d // 11.0) + int((angle + math.pi) // 0.78)) % 3
                tone = illum + (n - 128) / 900.0
                if patch_id == 0:
                    c = ch[7] if tone > 0.78 else (ch[6] if tone > 0.63 else (ch[5] if tone > 0.48 else (ch[4] if tone > 0.33 else ch[2])))
                elif patch_id == 1:
                    c = cd[6] if tone > 0.80 else (cd[5] if tone > 0.64 else (cd[4] if tone > 0.48 else (cd[3] if tone > 0.33 else cd[1])))
                else:
                    c = fw[5] if tone > 0.78 else (fw[4] if tone > 0.62 else (fw[3] if tone > 0.46 else (wd[3] if tone > 0.32 else wd[2])))
            cv.px(x, y, c)

    # Shaggy woolly mammoth-fur eaves fringe hanging along y=58..65
    for x in range(10, 86):
        eave_y = 59 + int(round(3.5 * (1.0 - ((x - 47.5) / 38.0) ** 2)))
        jag = (_hash2(x, 0, 99) % 4)
        for fy in range(eave_y, eave_y + 2 + jag):
            if fy == eave_y + 1 + jag:
                cv.px(x, fy, dw[0])
            else:
                cv.px(x, fy, wd[2] if x < 52 else dw[2])

    # Central Smoke-Hole Oculi w/ Charred Lodgepole Tips & Warm Hearth Glow (x=41..54, y=18..26)
    cv.disc(47.5, 22.5, 6.8, 3.8, dw[0])
    cv.disc(47.5, 22.8, 5.2, 2.6, br[1])
    cv.disc(47.5, 23.2, 3.5, 1.6, og[3])
    cv.px(47, 23, yl[4])
    cv.px(48, 23, og[4])
    # Crossed lodgepole tips jutting out of the smoke hole
    pole_tips = [
        (44, 21, 41, 14),
        (46, 21, 45, 13),
        (49, 21, 50, 13),
        (51, 21, 54, 14),
    ]
    for x0, y0, x1, y1 in pole_tips:
        cv.line(x0, y0, x1, y1, cd[4])
        cv.line(x0 + 1, y0, x1 + 1, y1, wd[2])
        cv.px(x1, y1, cr[4])

    # 4. Colossal Curved Ivory Mammoth Ribs Arching Externally Over the Lodge!
    #    4 pairs of sweeping ribs anchored in stone sockets and arching up toward the ridge
    rib_arcs = [
        # Left outer, left mid, right mid, right outer
        ((10.0, 76.0), (8.0, 34.0), (36.0, 14.0), -1),
        ((20.0, 81.0), (19.0, 38.0), (41.0, 16.0), -1),
        ((85.0, 76.0), (87.0, 34.0), (59.0, 14.0), +1),
        ((75.0, 81.0), (76.0, 38.0), (54.0, 16.0), +1),
    ]
    for p0, p1, p2, side in rib_arcs:
        pts = _quad_bezier(p0, p1, p2, steps=64)
        # Pass A: dark bone outline
        for fx, fy in pts:
            ix, iy = int(round(fx)), int(round(fy))
            for oy in range(-2, 3):
                for ox in range(-2, 3):
                    if abs(ox) + abs(oy) <= 3:
                        cv.px(ix + ox, iy + oy, dw[1] if side < 0 else dw[0])
        # Pass B: sculpted ivory bone core & sunlit ridge highlight
        for idx, (fx, fy) in enumerate(pts):
            ix, iy = int(round(fx)), int(round(fy))
            t = idx / 64.0
            cv.px(ix, iy, cr[5] if side < 0 else cr[4])
            cv.px(ix - 1, iy, cr[6] if side < 0 else cr[5])
            cv.px(ix, iy - 1, wh[6] if (side < 0 and t > 0.25) else cr[6])
            cv.px(ix + 1, iy, cr[3] if side < 0 else cr[2])
            cv.px(ix, iy + 1, cr[3] if side < 0 else cr[2])
            # Rawhide lashing bands every ~16 steps
            if idx in (14, 32, 48):
                for oy in range(-1, 2):
                    cv.px(ix, iy + oy, ak[3])
                    cv.px(ix - 1, iy + oy, ak[4])

    # Dorsal Ivory Spine Ridge Beam across roof crown (x=35..60, y=13..16)
    for x in range(35, 61):
        cv.px(x, 13, dw[1])
        cv.px(x, 14, cr[6] if x % 3 != 0 else cr[3])
        cv.px(x, 15, cr[4] if x % 3 != 0 else dw[2])
        if x % 3 == 1:
            # Vertebra spinous process nubs!
            cv.px(x, 12, cr[5])
            cv.px(x, 11, dw[1])

    # 5. Grand Chieftain Entrance at dx=2..3 (x=32..63, y=38..91)
    # Wide flat flagstone threshold apron (x=31..64, y=85..91)
    for y in range(85, 92):
        for x in range(31, 65):
            if y == 91 or x in (31, 64):
                c = dw[0]
            elif y == 85:
                c = fg[5] if x % 6 != 0 else fg[2]
            else:
                c = fg[4] if ((x // 6 + y // 3) % 2 == 0) else st[4]
            cv.px(x, y, c)
    # Woven golden-reed welcome mat in center of threshold (x=39..56, y=87..90)
    for y in range(87, 91):
        for x in range(39, 57):
            cv.px(x, y, sw[4] if (x + y) % 2 == 0 else sw[3])
    cv.hline(39, 56, 87, ak[4])
    cv.hline(39, 56, 90, dw[1])

    # Timber & hide doorway frame (x=34..61, y=56..86)
    cv.rect(34, 57, 61, 86, dw[0])
    # Warm firelit interior visible between parted hide curtains (x=42..53, y=60..85)
    for y in range(60, 86):
        for x in range(37, 59):
            dist_c = abs(x - 47.5)
            if y < 67:
                c = dw[0]
            elif y < 74:
                c = dw[1] if dist_c > 4 else br[1]
            elif y < 80:
                c = br[2] if dist_c > 3.5 else og[2]
            else:
                c = og[4] if (dist_c < 2.5 and y >= 82) else (og[3] if dist_c < 4.5 else br[3])
            cv.px(x, y, c)
    # Glowing hearth embers inside lodge entrance
    cv.hline(45, 50, 83, yl[4])
    cv.px(47, 82, yl[5])
    cv.px(48, 82, og[5])

    # Parted Heavy Mammoth-Hide Doorway Curtains (left flap x=36..44, right flap x=51..59)
    for y in range(59, 86):
        t = (y - 59) / 26.0
        lw = int(round(8.0 - 4.5 * math.sin(t * math.pi * 0.75)))
        for x in range(36, 36 + max(2, lw)):
            c = ch[5] if x == 36 + max(2, lw) - 1 else (cd[4] if (x + y) % 3 else ak[4])
            cv.px(x, y, c)
        for x in range(59 - max(2, lw) + 1, 60):
            c = ch[4] if x == 59 - max(2, lw) + 1 else (cd[3] if (x + y) % 3 else ak[3])
            cv.px(x, y, c)

    # Pair of Colossal Curved Ivory Mammoth Tusks Framing dx=2..3 Portal!
    tusk_specs = [
        # Left tusk: anchored at (33, 86), sweeps out to (27, 62), curves inward to (42, 46)
        ((33.0, 86.0), (25.0, 62.0), (42.0, 45.0), -1),
        # Right tusk: anchored at (62, 86), sweeps out to (70, 62), curves inward to (53, 45)
        ((62.0, 86.0), (70.0, 62.0), (53.0, 45.0), +1),
    ]
    for p0, p1, p2, side in tusk_specs:
        pts = _quad_bezier(p0, p1, p2, steps=56)
        for idx, (fx, fy) in enumerate(pts):
            ix, iy = int(round(fx)), int(round(fy))
            rad = 2.4 - 1.3 * (idx / 56.0)
            cv.disc(fx, fy, rad + 0.9, rad + 0.9, dw[0])
        for idx, (fx, fy) in enumerate(pts):
            t = idx / 56.0
            rad = max(0.8, 2.2 - 1.2 * t)
            cv.disc(fx, fy, rad, rad, cr[4] if side > 0 else cr[5])
            cv.disc(fx - 0.5, fy - 0.5, max(0.6, rad * 0.65), max(0.6, rad * 0.65), cr[6])
            if t > 0.85:
                cv.px(int(round(fx)), int(round(fy)), wh[6])
            # Red-ochre & gold chieftain tusk bands
            if idx in (12, 28):
                ix, iy = int(round(fx)), int(round(fy))
                cv.rect(ix - 2, iy - 1, ix + 2, iy + 1, rd[3])
                cv.hline(ix - 2, ix + 2, iy, yl[4])

        # Heavy timber & hide base socket around tusk foot
        bx, by = int(p0[0]), int(p0[1])
        cv.rect(bx - 3, by - 3, bx + 3, by + 1, dw[0])
        cv.rect(bx - 2, by - 2, bx + 2, by, wd[4] if side < 0 else wd[3])
        cv.hline(bx - 2, bx + 2, by - 2, ak[5])

    # Mammoth Skull Crest Mounted Proudly Above Portal (x=39..56, y=38..56)
    # Broad domed ivory cranium
    cv.disc(47.5, 45.5, 8.5, 6.8, dw[0])
    cv.disc(47.5, 45.5, 7.3, 5.6, cr[5])
    cv.disc(46.5, 43.5, 5.2, 3.5, cr[6])
    cv.hline(44, 50, 41, wh[6])
    # Tapered nasal trunk bone extending down to y=56
    cv.rect(44, 49, 51, 56, dw[0])
    cv.rect(45, 49, 50, 55, cr[4])
    cv.vline(46, 50, 54, cr[6])
    # Deep dark eye orbits & central nasal opening
    cv.rect(41, 46, 43, 48, dw[0])
    cv.rect(52, 46, 54, 48, dw[0])
    cv.rect(46, 47, 49, 49, dw[1])
    # Sacred red-ochre chieftain war-stripes across forehead
    cv.hline(43, 52, 43, rd[4])
    cv.px(47, 42, rd[3])
    cv.px(48, 42, rd[3])
    cv.px(45, 52, rd[3])
    cv.px(50, 52, rd[3])

    # Flanking Bone & Ember Brazier Stakes beside doorway (x=28, x=67, y=73..88)
    for sx in (27, 68):
        cv.vline(sx, 75, 88, dw[0])
        cv.vline(sx + 1, 75, 88, wd[4])
        # Stone bowl w/ glowing prehistoric torch flame
        cv.rect(sx - 2, 72, sx + 3, 75, st[1])
        cv.hline(sx - 1, sx + 2, 73, st[4])
        cv.px(sx, 71, og[4])
        cv.px(sx + 1, 71, rd[4])
        cv.px(sx, 70, yl[5])
        cv.px(sx + 1, 70, og[5])
        cv.px(sx, 69, yl[4])

    return cv


# ===========================================================================
# 4. ph-ogv2-bld-shaman-cave-shrine.png (96x80, 6x5 tiles)
#    Mossy prehistoric crag boulder cavern shelter with ochre beast/sun cave
#    paintings, hanging bone charms & firelit cave mouth at dx=2..3 (x=32..63).
# ===========================================================================


def build_shaman_cave_shrine() -> Canvas:
    cv = Canvas(96, 80)
    st = R["stone"]
    fg = R["flagstone"]
    co = R["concrete"]
    pv = R["pavement"]
    ms = R["moss"]
    fl = R["foliage"]
    lw = R["lawn"]
    so = R["soil"]
    cr = R["cream"]
    wh = R["white"]
    br = R["brick"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    wd = R["wood"]
    dw = R["darkwood"]
    ik = R["ink"]

    # 1. Grounded bottom-right crag shadow & ritual stone apron (y=70..78)
    cv.disc(49.5, 72.5, 43.0, 5.5, ik[0])
    cv.disc(51.0, 73.5, 42.0, 5.0, so[0])

    # 2. Organic Prehistoric Crag Boulder Massif Silhouette & 3/4 Terraced Top Plateau
    #    Define per-column crag top edge y_top(x) & brow overhang y_brow(x)
    y_top_arr: list[int] = []
    y_brow_arr: list[int] = []
    for x in range(96):
        if x < 5 or x > 90:
            y_top_arr.append(80)
            y_brow_arr.append(80)
            continue
        nx = (x - 47.5) / 43.5
        # Organic multi-lobe crag top profile (central plateau + left/right shoulder boulders)
        base_top = 7.0 + 18.0 * (nx * nx) - 3.5 * math.cos(nx * 5.2) + 2.0 * math.sin(nx * 9.0)
        yt = max(4, int(round(base_top)))
        # Overhanging cliff brow separating 3/4 top plateau (y=yt..ybrow) from vertical cliff face!
        # Gives ~32..36px of top rock/moss plane (~42% of 80px height!)
        brow = 37.0 + 5.0 * (nx * nx) + 2.2 * math.cos((x - 47.5) * 0.22)
        yb = min(62, max(yt + 12, int(round(brow))))
        y_top_arr.append(yt)
        y_brow_arr.append(yb)

    # Paint 3/4 Top Crag Plateau (sunlit limestone slabs, rock fissures & lush moss/fern carpets)
    for x in range(5, 91):
        yt = y_top_arr[x]
        yb = y_brow_arr[x]
        y_bot = 73 - int(round(4.0 * max(0.0, abs(x - 47.5) - 34) / 10.0))
        for y in range(yt, y_bot + 1):
            nx = (x - 47.5) / 43.0
            h = _hash2(x, y, 53)
            if y == yt or x in (5, 90) or y == y_bot:
                cv.px(x, y, st[0])
                continue

            if y <= yb:
                # 3/4 TOP PLATEAU PLANE (sunlit flat rock terraces + lush ancient moss patches)
                terrace_step = (y == yt + 10) or (y == yt + 21)
                moss_val = math.sin(x * 0.14 + y * 0.19) + 0.55 * math.cos(x * 0.31 - y * 0.23)
                is_moss = (moss_val > 0.22 and y < yb - 1) or (y < yt + 6 and abs(nx) < 0.65)
                if y == yb:
                    #Sharp overhanging rock brow rimhighlight + underside lip
                    c = st[6] if nx < 0.25 else st[4]
                elif terrace_step:
                    c = st[2] if nx > 0.1 else st[5]
                elif is_moss:
                    if h > 205:
                        c = fl[6] if nx < 0.2 else ms[5]
                    elif h > 130:
                        c = ms[4] if nx < 0.25 else ms[3]
                    elif h > 60:
                        c = lw[3] if nx < 0.2 else ms[2]
                    else:
                        c = fl[2]
                else:
                    # Sunlit flat limestone/granite plateau top
                    fissure = ((x + y * 2) % 17 == 0 and h < 90)
                    if fissure:
                        c = st[2]
                    elif nx < -0.25:
                        c = st[6] if h > 95 else co[5]
                    elif nx < 0.30:
                        c = st[5] if h > 90 else fg[4]
                    else:
                        c = st[4] if h > 100 else fg[3]
                cv.px(x, y, c)
            else:
                # VERTICAL CLIFF & ROCK SHELTER FACE (y = yb+1 .. y_bot)
                under_brow = y - yb
                strata = ((y + int(2 * math.sin(x * 0.18))) % 6 == 0)
                crevice = ((x + (y // 5) * 3) % 13 == 0 and h < 110)
                if under_brow <= 2:
                    c = st[0] if under_brow == 1 else st[1]
                elif strata or crevice:
                    c = st[1] if nx > 0.15 else pv[1]
                elif nx < -0.3:
                    c = st[4] if h > 110 else fg[3]
                elif nx < 0.25:
                    c = st[3] if h > 110 else pv[2]
                else:
                    c = st[2] if h > 115 else st[1]
                cv.px(x, y, c)

    # Trailing prehistoric fern fronds & hanging moss curtains spilling over the cliff brow
    fern_clusters = [14, 24, 37, 58, 71, 82]
    for fx in fern_clusters:
        by = y_brow_arr[fx]
        for dx in range(-4, 5):
            length = max(1, 5 - abs(dx))
            for dy in range(-2, length):
                px_x, px_y = fx + dx, by + dy
                if (dx + dy) % 2 == 0:
                    cv.px(px_x, px_y, fl[5] if dy < 1 else fl[3])
                else:
                    cv.px(px_x, px_y, ms[4] if dy < 0 else fl[1])

    # Small Stacked Shamanic Cairn Stones on the upper-left plateau ledge (x=18..25, y=13..22)
    cv.disc(21.5, 20.5, 4.0, 2.0, st[1])
    cv.disc(21.5, 19.5, 3.5, 1.8, st[5])
    cv.disc(21.5, 17.0, 2.6, 1.5, st[6])
    cv.disc(21.5, 15.0, 1.6, 1.2, cr[5])
    cv.px(21, 14, tl[4])  # turquoise offering pebble on cairn apex

    # 3. Recessed Warm Sandstone Rock-Art Alcoves & Ochre Paintings (Left & Right of Cave Mouth)
    # Left Alcove (x=11..29, y=45..67): Ochre Horned Bison/Aurochs & Spear-Hunter Painting!
    for y in range(45, 68):
        for x in range(11, 30):
            if (x - 20.0) ** 2 / 95.0 + (y - 56.5) ** 2 / 135.0 <= 1.0:
                h = _hash2(x, y, 19)
                cv.px(x, y, so[4] if h > 120 else (so[3] if y < 62 else so[2]))
    # Lascaux-style Red-Ochre Charging Horned Bison Silhouette (x=14..26, y=51..62)
    bison_pixels = [
        # Horns curving forward
        (14, 52, cr[5]), (15, 53, cr[4]), (16, 52, cr[5]),
        # Head & massive shoulder hump
        (15, 54, dw[1]), (16, 54, br[3]), (17, 53, br[4]), (18, 52, br[4]), (19, 52, rd[4]),
        (20, 52, br[4]), (21, 53, br[3]), (22, 54, og[3]), (23, 54, br[3]), (24, 55, br[2]),
        # Body & ochre belly
        (15, 55, br[2]), (16, 55, rd[3]), (17, 55, og[4]), (18, 55, og[4]), (19, 55, rd[4]),
        (20, 55, rd[3]), (21, 55, og[3]), (22, 55, br[3]), (23, 55, br[3]),
        (16, 56, br[2]), (17, 56, rd[3]), (18, 56, og[3]), (19, 56, rd[3]), (20, 56, br[3]),
        (21, 56, br[3]), (22, 56, br[2]), (23, 56, br[2]), (25, 54, dw[1]),  # tail
        # 4 running legs
        (16, 57, dw[1]), (15, 58, dw[1]), (18, 57, br[2]), (18, 58, dw[1]),
        (21, 57, br[2]), (21, 58, dw[1]), (23, 57, dw[1]), (24, 58, dw[1]),
    ]
    for bx, by, bc in bison_pixels:
        cv.px(bx, by, bc)
    # Ochre pigment dots above bison
    for dx in (15, 18, 21, 24):
        cv.px(dx, 49, og[4])
        cv.px(dx + 1, 61, rd[3])

    # Right Alcove (x=66..84, y=45..67): Sacred Ochre Sun-Wheel & Spiral Petroglyph!
    for y in range(45, 68):
        for x in range(66, 85):
            if (x - 75.0) ** 2 / 95.0 + (y - 56.5) ** 2 / 135.0 <= 1.0:
                h = _hash2(x, y, 29)
                cv.px(x, y, so[3] if h > 110 else so[2])
    # Radiant Ochre & Gold Sun-Wheel at (75, 55)
    scx, scy = 75, 55
    cv.disc(scx, scy, 3.2, 3.2, rd[3])
    cv.disc(scx, scy, 2.0, 2.0, og[4])
    cv.px(scx, scy, yl[5])
    # 8 sun rays (cardinal + diagonal)
    ray_dirs = [(0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)]
    for rdx, rdy in ray_dirs:
        for step in (4, 5, 6):
            rx = scx + int(round(rdx * step * (0.8 if rdx and rdy else 1.0)))
            ry = scy + int(round(rdy * step * (0.8 if rdx and rdy else 1.0)))
            cv.px(rx, ry, yl[4] if step == 4 else og[4])
    # Small ochre spiral & hand-dots below sun
    for sx_dot in (70, 73, 77, 80):
        cv.px(sx_dot, 63, rd[4])
        cv.px(sx_dot, 64, cr[4])

    # 4. Megalithic Cavern Mouth Arch & Firelit Shrine Interior at dx=2..3 (x=32..63, y=38..76)
    # Massive wedged stone lintel & jamb boulders framing x=30..65
    for y in range(39, 75):
        for x in range(29, 67):
            dx = (x - 47.5) / 17.5
            dy = (y - 73.0) / 31.0
            r_in = dx * dx + dy * dy
            r_out = ((x - 47.5) / 20.5) ** 2 + ((y - 73.0) / 35.0) ** 2
            if r_in <= 0.78 and y >= 45:
                # Deep Cavern Shrine Interior lit from below by sacred shamanic fire!
                dist_fire = math.hypot((x - 47.5) * 0.9, (y - 67.0) * 1.15)
                if dist_fire < 5.5:
                    c = og[3] if dist_fire < 3.5 else br[3]
                elif dist_fire < 10.5:
                    c = br[2] if (x + y) % 3 else so[2]
                elif dist_fire < 16.0:
                    c = br[0] if y < 56 else dw[2]
                else:
                    c = ik[0] if y < 53 else dw[0]
                cv.px(x, y, c)
            elif r_out <= 1.02 and y >= 40:
                # Heavy megalithic stone arch voussoirs & jamb boulders
                ang = math.atan2(y - 73.0, x - 47.5)
                joint = abs(((ang + math.pi) % 0.36) - 0.18) < 0.035
                if joint or r_out > 0.94:
                    c = st[0] if x > 50 else st[1]
                elif y < 48:
                    c = st[5] if x < 49 else st[4]
                else:
                    # Warm firelight grazing inner edge of stone jambs!
                    c = so[4] if r_in < 0.88 else (st[4] if x < 48 else st[3])
                cv.px(x, y, c)

    # Sacred Shamanic Fire-Ring & Dancing Flames inside Cave Mouth (x=42..53, y=63..72)
    for sx in range(41, 55, 2):
        cv.rect(sx, 69, sx + 1, 71, st[2] if sx > 48 else st[4])
        cv.px(sx, 71, st[0])
    # Charred firewood logs
    cv.line(43, 70, 52, 68, dw[1])
    cv.line(44, 68, 51, 70, wd[2])
    # Multi-layered firelight & sparks
    cv.disc(47.5, 67.5, 3.8, 2.4, rd[4])
    cv.disc(47.5, 67.0, 2.7, 2.0, og[4])
    cv.disc(47.5, 66.5, 1.6, 1.6, yl[5])
    cv.px(47, 64, og[5])
    cv.px(48, 63, yl[4])
    cv.px(46, 62, og[4])
    cv.px(49, 61, yl[5])  # rising ember spark
    cv.px(47, 66, wh[6])  # white-hot flame core

    # Hanging Bone, Fang & Turquoise Shaman Charms strung across upper cave arch (x=35..60, y=45..55)
    for x in range(35, 61):
        sag_y = 46 + int(round(2.5 * (1.0 - ((x - 47.5) / 13.0) ** 2)))
        cv.px(x, sag_y, wd[3])
        if x in (38, 43, 48, 52, 57):
            length = 5 if x == 48 else (4 if x in (43, 52) else 3)
            for dy in range(1, length + 1):
                if dy == length and x in (43, 52):
                    cv.px(x, sag_y + dy, tl[4])  # turquoise bead charm!
                elif dy == length and x == 48:
                    # Bird skull central charm
                    cv.px(x - 1, sag_y + dy - 1, cr[5])
                    cv.px(x + 1, sag_y + dy - 1, cr[5])
                    cv.px(x, sag_y + dy, wh[6])
                    cv.px(x, sag_y + dy + 1, cr[4])
                else:
                    cv.px(x, sag_y + dy, cr[6] if dy % 2 == 1 else cr[3])

    # Paved Flagstone Ritual Threshold at dx=2..3 (x=32..63, y=72..77)
    for y in range(72, 78):
        for x in range(32, 64):
            if y == 77 or x in (32, 63):
                c = st[0]
            else:
                dist = abs(x - 47.5)
                seam = (x % 7 == 0) or (y == 74)
                if seam:
                    c = st[1]
                elif dist < 8 and y <= 74:
                    c = so[4]  # warm firelight spill onto threshold flagstones!
                else:
                    c = fg[4] if (x // 7 + y) % 2 == 0 else st[4]
            cv.px(x, y, c)

    # Flanking Driftwood Horned-Skull Totem Stakes at Cave Entrance (x=30, x=65, y=58..76)
    for tx in (30, 65):
        cv.vline(tx, 61, 76, dw[0])
        cv.vline(tx + 1, 61, 76, wd[4])
        # Horned animal skull atop stake
        cv.rect(tx - 1, 58, tx + 2, 61, cr[5])
        cv.px(tx, 58, wh[6])
        cv.px(tx - 2, 57, cr[6])
        cv.px(tx - 3, 56, cr[4])
        cv.px(tx + 3, 57, cr[5])
        cv.px(tx + 4, 56, cr[3])
        cv.px(tx, 60, dw[0])
        # Red feather/ochre wrap below skull
        cv.hline(tx - 1, tx + 2, 62, rd[4])
        cv.px(tx - 1, 63, tl[4])

    return cv


# ===========================================================================
# 5. ph-ogv2-dino-egg-nest.png (48x32, 3x2 tiles)
#    Prehistoric woven fern-and-branch ground nest cradling 4 large speckled
#    turquoise-and-cream dinosaur eggs on warm stones.
# ===========================================================================


def build_dino_egg_nest() -> Canvas:
    cv = Canvas(48, 32)
    st = R["stone"]
    fg = R["flagstone"]
    so = R["soil"]
    br = R["brick"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sw = R["straw"]
    fl = R["foliage"]
    ms = R["moss"]
    gr = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    ik = R["ink"]

    # 1. Grounded bottom-right contact shadow (opaque dark soil/ink)
    cv.disc(25.0, 23.0, 20.5, 7.2, ik[0])
    cv.disc(26.0, 24.0, 19.5, 6.6, so[0])

    # 2. Ring of Warm Geothermal / Sun-Baked Stones under the Nest (x=4..43, y=14..29)
    stones = [
        (9.0, 22.5, 4.2, 2.6, 0),
        (15.5, 25.5, 4.8, 2.7, 1),
        (24.0, 26.8, 5.2, 2.6, 0),
        (32.5, 25.5, 4.8, 2.7, 1),
        (39.0, 22.5, 4.2, 2.6, 0),
        (7.5, 17.5, 3.6, 2.2, 1),
        (40.5, 17.5, 3.6, 2.2, 0),
    ]
    for sx, sy, srx, sry, warm in stones:
        cv.disc(sx, sy, srx + 0.8, sry + 0.8, dw[0])
        for y in range(int(sy - sry - 1), int(sy + sry + 2)):
            for x in range(int(sx - srx - 1), int(sx + srx + 2)):
                dx = (x - sx) / srx
                dy = (y - sy) / sry
                if dx * dx + dy * dy <= 1.0:
                    lit = -dx * 0.55 - dy * 0.65
                    if warm:
                        c = so[5] if lit > 0.35 else (br[5] if lit > 0.0 else (so[3] if lit > -0.35 else so[1]))
                    else:
                        c = st[6] if lit > 0.38 else (st[5] if lit > 0.0 else (st[3] if lit > -0.35 else st[1]))
                    cv.px(x, y, c)

    # 3. Splayed Prehistoric Cycad & Fern Fronds Radiating Around Nest Rim
    fronds = [
        ((13, 13), (3, 7)),
        ((11, 17), (2, 15)),
        ((13, 21), (4, 26)),
        ((35, 13), (44, 7)),
        ((37, 17), (45, 15)),
        ((35, 21), (43, 26)),
        ((20, 10), (14, 3)),
        ((28, 10), (34, 3)),
    ]
    for (x0, y0), (x1, y1) in fronds:
        pts = _quad_bezier((x0, y0), ((x0 + x1) * 0.5, min(y0, y1) - 1.5), (x1, y1), steps=16)
        for idx, (fx, fy) in enumerate(pts):
            ix, iy = int(round(fx)), int(round(fy))
            t = idx / 16.0
            cv.px(ix, iy, fl[5] if t < 0.7 else fl[6])
            # Serrated prehistoric fern leaflets perpendicular to stem
            if idx % 2 == 1 and idx < 15:
                cv.px(ix, iy - 1, fl[4] if iy < 16 else fl[3])
                cv.px(ix, iy + 1, fl[2] if iy > 14 else fl[3])
                cv.px(ix + (1 if x1 > x0 else -1), iy, ms[4] if t > 0.5 else fl[2])
                cv.px(ix, iy + 2, fl[0])

    # 4. Woven Gnarled-Branch, Twig & Dry-Straw 3/4 Torus Nest Bowl (x=7..40, y=6..25)
    ncx, ncy = 23.5, 16.0
    nrx, nry = 16.5, 9.2
    for y in range(6, 27):
        for x in range(6, 42):
            dx = (x - ncx) / nrx
            dy = (y - ncy) / nry
            r2 = dx * dx + dy * dy
            if r2 > 1.05:
                continue
            r_in = ((x - ncx) / 11.2) ** 2 + ((y - ncy + 0.8) / 5.5) ** 2
            ang = math.atan2(dy, dx)
            weave = math.sin(ang * 14.0 + math.sqrt(max(0.01, r2)) * 9.0)
            h = _hash2(x, y, 41)
            if r2 > 0.92:
                cv.px(x, y, dw[0] if y > 16 else wd[1])
            elif r_in < 1.0:
                # Warm mossy-straw inner nest hollow cradling the eggs
                if h > 180:
                    c = sw[3]
                elif h > 100:
                    c = ms[2] if (x + y) % 2 == 0 else sw[2]
                else:
                    c = wd[1] if y < 14 else so[1]
                cv.px(x, y, c)
            else:
                # Interwoven branches, twigs & golden straw strands!
                lit = (y < 16 and x < 31)
                if weave > 0.42:
                    c = sw[5] if lit else sw[3]
                elif weave > -0.15:
                    c = cd[5] if lit else cd[3]
                elif h > 120:
                    c = wd[4] if lit else wd[2]
                else:
                    c = dw[2] if lit else dw[1]
                cv.px(x, y, c)

    # Jutting woven twig ends around rim for crisp pixel-art texture
    twig_tips = [
        (8, 12, cd[4]), (7, 13, wd[2]), (40, 13, cd[3]), (41, 14, wd[1]),
        (13, 24, sw[4]), (14, 24, cd[3]), (33, 24, sw[3]), (34, 24, wd[2]),
        (22, 25, cd[4]), (23, 25, sw[4]), (24, 25, wd[2]),
    ]
    for tx, ty, tc in twig_tips:
        cv.px(tx, ty, tc)

    # 5. Four Large Speckled Turquoise-and-Cream Dinosaur Eggs (2 back, 2 front)
    def draw_dino_egg(ecx: float, ecy: float, erx: float, ery: float, is_turquoise: bool, seed: int) -> None:
        x0, x1 = int(ecx - erx - 2), int(ecx + erx + 2)
        y0, y1 = int(ecy - ery - 2), int(ecy + ery + 2)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # True ovoid shape: narrower toward top apex, fuller at base!
                ny = (y - ecy) / ery
                taper = 1.0 - 0.22 * ny  # ny=-1 top -> taper=1.22 (narrower dx), ny=+1 bottom -> fuller
                nx = (x - ecx) / (erx / taper)
                d2 = nx * nx + ny * ny
                if d2 > 1.0:
                    continue
                if d2 > 0.78:
                    # Material-colored outline (dark teal or dark warm brown, never #000000)
                    if is_turquoise:
                        cv.px(x, y, tl[0] if (nx > 0 or ny > 0.2) else tl[1])
                    else:
                        cv.px(x, y, wd[0] if (nx > 0 or ny > 0.2) else cr[0])
                    continue

                # 3D ovoid lighting from top-left (-0.38, -0.45)
                illum = 1.0 - 0.58 * math.hypot(nx + 0.38, ny + 0.45)
                # Bold prehistoric egg speckles!
                sp_hash = _hash2((x + seed) // 2, (y + seed * 3) // 2, seed)
                is_speckle = sp_hash < 58 and d2 < 0.68

                if illum > 0.86:
                    c = wh[6]
                elif is_turquoise:
                    if is_speckle:
                        c = cr[6] if illum > 0.55 else (cr[4] if illum > 0.35 else ms[4])
                    else:
                        c = gl[6] if illum > 0.74 else (tl[5] if illum > 0.58 else (tl[4] if illum > 0.42 else (tl[3] if illum > 0.26 else tl[1])))
                else:
                    if is_speckle:
                        c = tl[4] if illum > 0.55 else (tl[3] if illum > 0.35 else og[4])
                    else:
                        c = cr[6] if illum > 0.68 else (cr[5] if illum > 0.52 else (cr[4] if illum > 0.36 else (cr[3] if illum > 0.22 else cr[1])))
                cv.px(x, y, c)

    # Back-left cream egg w/ turquoise speckles & Back-right turquoise egg w/ cream speckles
    draw_dino_egg(18.0, 10.5, 4.4, 5.6, is_turquoise=False, seed=11)
    draw_dino_egg(28.5, 10.0, 4.5, 5.8, is_turquoise=True, seed=23)
    # Front-left turquoise egg & Front-right cream egg nestled into warm straw
    draw_dino_egg(20.5, 15.0, 4.6, 5.6, is_turquoise=True, seed=37)
    draw_dino_egg(29.8, 15.2, 4.4, 5.5, is_turquoise=False, seed=53)

    # Overlapping front nest rim straw & fern wisps tucking in the bottom of the front eggs!
    front_tuck = [
        (16, 19, sw[4]), (17, 20, cd[4]), (18, 20, sw[5]), (19, 21, wd[3]),
        (20, 21, sw[4]), (21, 20, fl[4]), (22, 21, fl[3]), (23, 21, sw[5]),
        (24, 20, cd[4]), (25, 21, sw[3]), (26, 20, sw[5]), (27, 21, cd[3]),
        (28, 21, fl[4]), (29, 20, fl[5]), (30, 21, sw[4]), (31, 20, cd[3]),
        (32, 19, sw[3]),
    ]
    for fx, fy, fc in front_tuck:
        cv.px(fx, fy, fc)

    return cv


# ===========================================================================
# 6. ph-ogv2-obsidian-knapping-pit.png (48x32, 3x2 tiles)
#    Stone-age flint & glossy dark-slate obsidian knapping pit with antler
#    hammers, chipped spearheads & animal-pelt work mat.
# ===========================================================================


def build_obsidian_knapping_pit() -> Canvas:
    cv = Canvas(48, 32)
    ku = R["kuro"]
    sl = R["steel"]
    gl = R["glass"]
    nv = R["navy"]
    st = R["stone"]
    fg = R["flagstone"]
    co = R["concrete"]
    so = R["soil"]
    cd = R["cedar"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    ak = R["aka"]
    sw = R["straw"]
    ik = R["ink"]

    # 1. Grounded contact shadows under pelt mat (left) & stone knapping pit (right)
    cv.disc(13.5, 21.5, 11.2, 7.8, so[0])
    cv.disc(33.5, 17.5, 12.8, 10.8, ik[0])
    cv.disc(34.5, 18.5, 12.2, 10.2, so[0])

    # 2. Wooden Spear-Shaft & Sinew Cord Bundle at top-left (x=5..20, y=3..9)
    for sy_off, col in ((4, dw[0]), (5, cd[5]), (6, wd[4]), (7, cd[4]), (8, dw[1])):
        cv.hline(6, 19, sy_off, col)
    cv.vline(5, 5, 7, dw[0])
    cv.vline(20, 5, 7, cr[4])
    # Sinew & red-rawhide bindings around spear-shaft bundle
    for bx in (9, 15):
        cv.vline(bx, 4, 8, ak[4])
        cv.vline(bx + 1, 4, 8, sw[4])

    # 3. Stretched Spotted Animal-Pelt Work Mat on Left Ground (x=2..23, y=10..29)
    for y in range(10, 30):
        for x in range(2, 24):
            nx = (x - 12.5) / 10.2
            ny = (y - 19.5) / 9.0
            # Scalloped organic hide shape w/ four leg tabs sticking out at corners!
            corner_leg = (abs(nx) > 0.55 and abs(ny) > 0.55 and abs(abs(nx) - abs(ny)) < 0.32)
            body = (nx * nx * 0.92 + ny * ny * 0.95) <= 0.82
            if not (body or corner_leg):
                continue
            edge = ((nx * nx * 0.92 + ny * ny * 0.95) > 0.66 and not corner_leg) or (
                corner_leg and (abs(nx) > 0.92 or abs(ny) > 0.92)
            )
            spot = _hash2(x // 2, y // 2, 67) < 46
            if x == 2 or y == 29 or (x == 23 and y > 18):
                c = dw[0]
            elif edge:
                c = cr[4] if (x + y) % 2 == 0 else cd[2]  # pale fur fringe along hide border
            elif spot:
                c = dw[2] if x < 15 else dw[1]  # dark leopard/bison hide spots
            else:
                c = ch[6] if (x < 13 and y < 19) else (cd[5] if x < 17 else cd[4])
            cv.px(x, y, c)

    # 4. Sunken Stone-Rimmed Obsidian Knapping Pit (x=21..45, y=4..28)
    pcx, pcy = 33.2, 16.2
    prx, pry = 12.0, 11.0
    for y in range(4, 29):
        for x in range(20, 46):
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            r2 = dx * dx + dy * dy
            if r2 > 1.06:
                continue
            h = _hash2(x, y, 83)
            ang = math.atan2(dy, dx)
            stone_joint = abs(((ang + math.pi) % 0.52) - 0.26) < 0.055
            if r2 > 0.92:
                c = st[0]
            elif r2 > 0.55:
                # Ring of rough limestone & flint curb boulders around pit
                if stone_joint:
                    c = st[1]
                elif dy < -0.15 and dx < 0.35:
                    c = st[6] if h > 105 else fg[5]
                elif dx < 0.25:
                    c = st[4] if h > 105 else fg[3]
                else:
                    c = st[3] if h > 110 else st[2]
            else:
                # Sunken dark earth & charcoal-ash flaking floor inside pit
                c = ik[0] if h < 85 else (ku[1] if h < 175 else so[1])
            cv.px(x, y, c)

    # 5. Glossy Faceted Dark-Slate Obsidian Core Boulder inside Pit (x=26..38, y=5..17)
    #    Angular conchoidal volcanic glass facets w/ crisp sky-cyan & white specular glints!
    for y in range(5, 18):
        for x in range(26, 39):
            dx = (x - 32.0) / 6.2
            dy = (y - 11.2) / 6.0
            # Polygonal faceted core silhouette
            poly = max(abs(dx) * 0.85 + abs(dy) * 0.55, abs(dx) * 0.45 + abs(dy) * 0.92)
            if poly > 0.95:
                continue
            if poly > 0.80:
                cv.px(x, y, ku[0])
                continue
            # Conchoidal fracture planes: upper-left facet bright glass sheen, mid-left slate, right deep obsidian
            if x + y < 38:
                c = gl[5] if (x + y == 36) else sl[4]
            elif dx < -0.08 and dy < 0.15:
                c = ku[3] if (x - y) % 3 else gl[3]
            elif dx < 0.22 and dy < -0.15:
                c = sl[3] if (x + y) % 2 == 0 else ku[2]
            elif dx > 0.22:
                c = ku[0] if dy > 0 else nv[0]
            else:
                c = ku[1]
            cv.px(x, y, c)

    # Razor-sharp specular volcanic-glass ridge highlights on the obsidian core!
    core_glints = [
        (30, 7, wh[6]), (31, 7, gl[6]), (32, 8, gl[5]),
        (29, 9, gl[6]), (29, 10, sl[6]), (30, 11, gl[4]),
        (33, 9, sl[5]), (34, 10, gl[4]), (31, 13, sl[4]),
    ]
    for gx, gy, gc in core_glints:
        cv.px(gx, gy, gc)

    # Pale Granite Hammerstone Anvil & Scattered Glossy Obsidian Spalls/Flakes in lower pit (y=17..23)
    # Rounded granite hammerstone at (29, 20)
    cv.disc(29.0, 20.0, 2.8, 2.0, st[0])
    cv.disc(29.0, 19.8, 2.0, 1.4, co[5])
    cv.px(28, 19, wh[6])
    # Sharp chipped obsidian flakes glittering in pit floor
    flakes = [
        (34, 18), (37, 17), (36, 20), (33, 22), (38, 21), (26, 17),
    ]
    for fx, fy in flakes:
        cv.px(fx, fy, ku[0])
        cv.px(fx + 1, fy, ku[2])
        cv.px(fx, fy - 1, gl[5] if (fx + fy) % 2 == 0 else sl[6])

    # 6. Two Branched Ivory Antler Billet Hammers & Three Chipped Spearheads on the Pelt Mat!
    # Antler Hammer 1 (upper-left on pelt: x=4..13, y=13..18)
    antler1 = [
        (5, 14, cr[6]), (6, 14, wh[6]), (7, 15, cr[5]), (8, 15, cr[5]),
        (9, 16, ak[4]), (10, 16, ak[3]), (11, 17, cr[4]), (12, 17, cr[3]),
        # Brow tine branch
        (7, 14, cr[5]), (8, 13, cr[6]), (9, 12, wh[6]),
    ]
    for ax, ay, _ in antler1:
        cv.px(ax, ay + 1, dw[0])
        cv.px(ax - 1, ay, dw[1])
    for ax, ay, ac in antler1:
        cv.px(ax, ay, ac)

    # Antler Hammer 2 + Heavy Flint Striker (lower-left on pelt: x=5..14, y=21..26)
    antler2 = [
        (6, 24, cr[5]), (7, 24, ak[4]), (8, 23, ak[5]), (9, 23, cr[5]),
        (10, 22, cr[6]), (11, 22, wh[6]), (12, 21, sl[4]), (13, 21, sl[5]),
        (10, 24, cr[4]), (11, 25, cr[5]),
    ]
    for ax, ay, _ in antler2:
        cv.px(ax, ay + 1, dw[0])
    for ax, ay, ac in antler2:
        cv.px(ax, ay, ac)

    # Three Finished Leaf-Shaped Knapped Spearheads Laid in Inspection Row on Right of Pelt Mat (x=15..22, y=11..26)
    # Spearhead A (glossy black-cyan obsidian biface, y=11..15)
    for dx, c_top, c_bot in ((0, wh[6], ku[2]), (1, gl[6], ku[1]), (2, sl[5], ku[2]), (3, ku[3], ku[0]), (4, gl[5], ku[0])):
        cv.px(15 + dx, 12, c_top)
        cv.px(15 + dx, 13, c_bot)
    cv.px(14, 12, gl[6])  # sharp point!
    cv.px(20, 12, ak[4])  # notched tang

    # Spearhead B (glossy obsidian spearhead, y=16..20)
    for dx, c_top, c_bot in ((0, gl[6], ku[2]), (1, sl[6], ku[1]), (2, ku[3], ku[0]), (3, gl[5], ku[1]), (4, sl[4], ku[0])):
        cv.px(15 + dx, 17, c_top)
        cv.px(15 + dx, 18, c_bot)
    cv.px(14, 17, wh[6])
    cv.px(20, 17, ku[2])

    # Spearhead C (tan-ochre knapped flint/chert spearhead, y=21..25)
    for dx, c_top, c_bot in ((0, cr[6], st[3]), (1, st[6], fg[3]), (2, cr[5], st[2]), (3, st[5], dw[1])):
        cv.px(15 + dx, 22, c_top)
        cv.px(15 + dx, 23, c_bot)
    cv.px(14, 22, wh[6])
    cv.px(19, 22, ak[4])

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Palette/Alpha Verification
# ---------------------------------------------------------------------------


BUILDERS = [
    ("si-ogv2-harpy-feather-totem.png", (32, 48), build_harpy_feather_totem),
    ("si-ogv2-aether-bridge-arch.png", (64, 32), build_aether_bridge_arch),
    ("ph-ogv2-bld-mammoth-rib-chieftain.png", (96, 96), build_mammoth_rib_chieftain),
    ("ph-ogv2-bld-shaman-cave-shrine.png", (96, 80), build_shaman_cave_shrine),
    ("ph-ogv2-dino-egg-nest.png", (48, 32), build_dino_egg_nest),
    ("ph-ogv2-obsidian-knapping-pit.png", (48, 32), build_obsidian_knapping_pit),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, expected_size, fn in BUILDERS:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{status} {filename:40s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
