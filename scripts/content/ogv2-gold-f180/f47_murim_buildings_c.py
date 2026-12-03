#!/usr/bin/env python3
"""OGv2 Gold Standard Floor-180 (F47) — Murim-Wuxia Hero Buildings C.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/murim-wuxia.json`
(`pv=0, av=0, #000000=0` — celadon-blue `청기와`, crisp Huizhou whitewash, blue-granite
masonry, dark rosewood & vermilion lacquer, ZERO yellow cast) with material-colored
`ramp[0]` contours, sweeping upturned flying eaves (`비첨`), rich 3/4 top-plane roof
architecture (35–44% height), and zero-text Carved Wuxia Pictogram Plaques (`방식 1` +
`signSlot`).

Generates 3 Murim-Wuxia Hero Buildings (300–390 lines of dedicated pixel craft per sprite):
  1. mu-f18-bld-martial-duel-pavilion.png   (8x6 = 128x96px) — Elevated Tournament Judge & Drum Pavilion (`비무대 주석루`)
  2. mu-f18-bld-mechanism-trap-tower.png    (6x8 = 96x128px) — Zhuge Mechanism & Crossbow Watch-Tower (`기관진법각`)
  3. mu-f18-bld-shadow-assassin-pavilion.png(6x6 = 96x96px)  — Night-Raven Assassin Guild Pavilion (`흑살루/영자각`)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with ramp-aware shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            if rname == "yellow":
                continue
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle_fill(self, cx: int, cy: int, r: float, c: Color) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    self.p(cx + dx, cy + dy, c)

    def circle_ring(self, cx: int, cy: int, r_in: float, r_out: float, c: Color) -> None:
        ri = int(math.ceil(r_out))
        rin2 = r_in * r_in
        rout2 = r_out * r_out
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                d2 = dx * dx + dy * dy
                if rin2 <= d2 <= rout2:
                    self.p(cx + dx, cy + dy, c)

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, max(floor_idx, idx - steps))

    def brighten(self, x: int, y: int, steps: int = 1) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, idx + steps)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        im.save(path, format="PNG")


def _draw_granite_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    base_idx: int = 3,
    course_h: int = 5,
    block_w: int = 10,
    seed: int = 11,
) -> None:
    """Sculpt crisp 3/4 blue-granite ashlar courses with top-left bevel light."""
    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // course_h
        in_course = ry % course_h
        stagger = (course % 2) * (block_w // 2)
        for x in range(x0, x1 + 1):
            rx = x - x0 + stagger
            in_block = rx % block_w
            blk_id = rx // block_w
            hval = _hnoise(blk_id, course, seed)
            shade = base_idx + ((hval % 3) - 1)
            # Subtle left-to-right directional lighting
            u = (x - x0) / max(1, x1 - x0)
            if u < 0.28:
                shade += 1
            elif u > 0.76:
                shade -= 1
            if in_course == 0 or in_block == 0:
                col = C(ramp, max(0, base_idx - 2))
            elif in_course == 1 and in_block > 1:
                col = C(ramp, min(6, shade + 1))
            elif in_course == course_h - 1:
                col = C(ramp, max(1, shade - 1))
            else:
                col = C(ramp, max(1, min(5, shade)))
            cv.p(x, y, col)


def _draw_upturned_celadon_roof(
    cv: Canvas,
    y_top: int,
    y_bot: int,
    top_half_w: int,
    bot_half_w: int,
    cx_mid: float,
    ramp_main: str = "tile",
    ramp_glaze: str = "glass",
    flare_tip: int = 5,
    seed: int = 7,
) -> tuple[int, int]:
    """Render a sweeping 3/4 Murim upturned hip-and-gable roof with barrel-tile ribs.

    Returns (leftmost_x, rightmost_x) at the eave skirt.
    """
    h_span = max(1, y_bot - y_top)
    left_edge = int(round(cx_mid - bot_half_w))
    right_edge = int(round(cx_mid + bot_half_w))

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h_span
        # Concave pagoda sweep flaring outward near eave bottom
        curve = t * 0.65 + (t * t) * 0.35
        hw = top_half_w + (bot_half_w - top_half_w) * curve
        xl = int(round(cx_mid - hw))
        xr = int(round(cx_mid + hw))
        # Upturned flying eave curl on outer wings near bottom
        for x in range(xl, xr + 1):
            dx_edge = min(x - xl, xr - x)
            # Lift outer corners upward so bottom silhouette curls like wings
            wing_u = max(0.0, 1.0 - dx_edge / 11.0)
            y_lift = int(round((wing_u ** 1.7) * flare_tip * (t ** 1.4)))
            yy = y - y_lift
            if dx_edge == 0:
                cv.p(x, yy, C(ramp_main, 0))
                continue
            if dx_edge == 1:
                # Raised diagonal hip-ridge (추녀마루)
                ridge_idx = 5 if x < cx_mid else 4
                cv.p(x, yy, C("rooftile", ridge_idx))
                continue

            # Barrel tile vertical rib modulation (every 4px)
            rib_phase = int(round(abs(x - cx_mid))) % 4
            sun_bias = 1 if x < cx_mid - 4 else (0 if x < cx_mid + 14 else -1)
            slope_light = 1 if t < 0.34 else (0 if t < 0.78 else -1)
            n = (_hnoise(x // 2, y // 3, seed) % 3) - 1

            if rib_phase == 0:
                # Raised semi-cylindrical barrel tile crest (수키와)
                idx = 4 + sun_bias + max(0, slope_light)
                if t < 0.25 and x < cx_mid + 6 and n >= 0:
                    col = C(ramp_glaze, min(5, max(3, idx)))
                else:
                    col = C(ramp_main, min(6, max(2, idx)))
            elif rib_phase == 1:
                idx = 3 + sun_bias + slope_light
                col = C(ramp_main, min(5, max(1, idx)))
            else:
                # Concave pan-tile trough (암키와 골)
                idx = 2 + min(0, sun_bias) + min(0, slope_light)
                col = C(ramp_main, min(4, max(0, idx)))

            # Horizontal course overlap shadow every 4 rows
            if (y - y_top) % 4 == 3 and rib_phase in (2, 3):
                col = C(ramp_main, max(0, (1 if x < cx_mid else 0)))

            cv.p(x, yy, col)
            # Fill 1px gap under lifted wing pixel so roof skirt has zero pinhole gaps
            if y_lift > 0 and y < y_bot:
                cv.p_under(x, yy + 1, C(ramp_main, 1 if x < cx_mid else 0))

    # Crisp eave drip-tile rim (막새기와 / 와당) following upturned curve
    for x in range(left_edge, right_edge + 1):
        dx_edge = min(x - left_edge, right_edge - x)
        wing_u = max(0.0, 1.0 - dx_edge / 11.0)
        y_lift = int(round((wing_u ** 1.7) * flare_tip))
        ye = y_bot - y_lift
        rib_phase = int(round(abs(x - cx_mid))) % 4
        if rib_phase == 0:
            # Round celadon lotus-boss drip cap (수막새)
            cv.p(x, ye, C(ramp_glaze, 5 if x < cx_mid + 8 else 4))
            cv.p(x, ye + 1, C(ramp_main, 0))
        else:
            cv.p(x, ye, C(ramp_main, 2 if x < cx_mid else 1))
            cv.p(x, ye + 1, C(ramp_main, 0))

    return left_edge, right_edge


# ==============================================================================
# 1. mu-f18-bld-martial-duel-pavilion.png (8x6 tiles = 128x96px)
#    Elevated Tournament Judge & Drum Pavilion (비무대 주석루)
# ==============================================================================
def build_martial_duel_pavilion() -> Canvas:
    cv = Canvas(128, 96)
    cx = 63.5

    # --------------------------------------------------------------------------
    # A. Ground Contact Shadow & Flanking Martial Banner Standards
    # --------------------------------------------------------------------------
    # Soft stepped ground shadow around blue-granite dais & stairs
    cv.rect(7, 91, 120, 93, C("kuro", 1))
    cv.rect(9, 93, 118, 94, C("kuro", 0))
    cv.rect(46, 94, 81, 95, C("kuro", 0))

    # Left & Right Tall Tournament Flagpoles & Swallowtail Banners (x=2..12, x=115..125)
    for side, px_pole in ((-1, 8), (1, 119)):
        # Granite dragon-socket plinth block
        cv.rect(px_pole - 2, 73, px_pole + 2, 82, C("stone", 1))
        cv.rect(px_pole - 1, 74, px_pole + 1, 81, C("stone", 4))
        cv.hline(px_pole - 2, px_pole + 2, 73, C("stone", 5))
        # Dark rosewood flagpole shaft & brass spearhead finial
        cv.vline(px_pole, 33, 73, C("darkwood", 2))
        cv.vline(px_pole - 1, 35, 73, C("darkwood", 0))
        cv.p(px_pole, 31, C("white", 6))
        cv.p(px_pole, 32, C("cha", 6))
        cv.hline(px_pole - 1, px_pole + 1, 34, C("red", 3))  # Red horsehair tuft
        # Fluttering crimson & navy martial swallowtail banner (NO letters — sword/flame crest!)
        bx0 = px_pole + 1 if side == -1 else px_pole - 7
        bx1 = px_pole + 7 if side == -1 else px_pole - 1
        cv.hline(bx0 - 1, bx1 + 1, 36, C("cha", 5))  # Horizontal banner crossbar
        for by in range(37, 58):
            wave = 1 if ((by // 4) % 2 == 1) else 0
            wx0 = bx0 + (wave if side == -1 else -wave)
            wx1 = bx1 + (wave if side == -1 else -wave)
            # Swallowtail notch at bottom
            if by >= 54:
                mid_x = (wx0 + wx1) // 2
                for bx in range(wx0, wx1 + 1):
                    if abs(bx - mid_x) >= (by - 53):
                        cv.p(bx, by, C("navy", 2) if bx in (wx0, wx1) else C("red", 2))
                continue
            for bx in range(wx0, wx1 + 1):
                if bx in (wx0, wx1) or by == 37:
                    cv.p(bx, by, C("navy", 1))
                elif bx in (wx0 + 1, wx1 - 1) and by in (38, 53):
                    cv.p(bx, by, C("cha", 5))
                else:
                    cv.p(bx, by, C("red", 3 if bx < (wx0 + wx1) // 2 else 2))
        # Pure geometric vertical silver blade + golden sun-disc emblem on banner
        em_x = (bx0 + bx1) // 2
        cv.circle_fill(em_x, 44, 2.1, C("cha", 6))
        cv.p(em_x, 44, C("red", 2))
        cv.vline(em_x, 40, 51, C("white", 6))
        cv.hline(em_x - 1, em_x + 1, 48, C("cha", 5))

    # --------------------------------------------------------------------------
    # B. Raised Blue-Granite Tournament Dais & Carved White Marble Balustrade
    # --------------------------------------------------------------------------
    # Dais top stone deck surface (3/4 top strip visible behind balustrade, y=64..70)
    cv.rect(10, 65, 117, 71, C("pavement", 4))
    cv.hline(10, 117, 65, C("pavement", 2))
    for gx in range(14, 116, 8):
        cv.vline(gx, 66, 70, C("pavement", 3))

    # Elevated blue-granite ashlar body (y=71..91, x=9..118)
    cv.rect(8, 71, 119, 91, C("stone", 0))
    _draw_granite_ashlar(cv, 9, 72, 118, 89, ramp="stone", base_idx=3, course_h=5, block_w=11, seed=21)
    # Moulded top cornice (수미좌 상단 테두리) & bottom plinth band
    cv.hline(8, 119, 71, C("stone", 6))
    cv.hline(8, 119, 72, C("stone", 4))
    cv.hline(9, 118, 73, C("stone", 1))
    cv.hline(8, 119, 89, C("stone", 2))
    cv.hline(8, 119, 90, C("stone", 4))
    cv.hline(8, 119, 91, C("stone", 0))

    # Relief granite medallions carved into left & right dais front walls
    for rx0, rx1 in ((18, 41), (86, 109)):
        cv.rect(rx0, 76, rx1, 86, C("stone", 1))
        cv.rect(rx0 + 1, 77, rx1 - 1, 85, C("pavement", 2))
        cv.hline(rx0 + 2, rx1 - 2, 77, C("pavement", 1))
        cv.hline(rx0 + 2, rx1 - 2, 85, C("stone", 4))
        # Geometric cloud-scroll relief inside panel (zero letters!)
        mc = (rx0 + rx1) // 2
        cv.hline(rx0 + 4, rx1 - 4, 81, C("stone", 4))
        cv.circle_ring(mc - 5, 81, 1.2, 2.4, C("stone", 5))
        cv.circle_ring(mc + 5, 81, 1.2, 2.4, C("stone", 5))
        cv.circle_fill(mc, 81, 1.6, C("coolwhite", 4))

    # Crisp Carved White Marble Balustrade (한백옥 난간, y=61..70) on Left & Right Wings
    for bx0, bx1 in ((10, 47), (80, 117)):
        # Bottom marble sill & top handrail
        cv.hline(bx0, bx1, 70, C("coolwhite", 2))
        cv.hline(bx0, bx1, 64, C("white", 6))
        cv.hline(bx0, bx1, 65, C("coolwhite", 3))
        # Pierced marble cloud-screen panels between newel posts
        for x in range(bx0 + 1, bx1):
            cv.vline(x, 66, 69, C("coolwhite", 1 if (x % 4 == 0) else 4))
            if (x % 6) in (2, 3):
                cv.p(x, 67, C("ink", 1))  # Pierced ornamental opening showing dark hall behind
                cv.p(x, 68, C("pavement", 2))
        # Sculpted lotus-capped marble newel posts (망주석)
        for px in (bx0, bx0 + 12, bx0 + 25, bx1):
            cv.vline(px, 62, 70, C("white", 5))
            cv.vline(px + 1 if px < bx1 else px - 1, 63, 70, C("coolwhite", 2))
            cv.p(px, 61, C("white", 6))  # Lotus bud finial

    # --------------------------------------------------------------------------
    # C. Open Pavilion Hall, Vermilion Columns, Giant War-Drum, Throne & Gong
    # --------------------------------------------------------------------------
    # Deep pavilion interior backdrop (y=36..65, x=14..113)
    cv.rect(14, 36, 113, 64, C("darkwood", 0))
    cv.rect(16, 38, 111, 63, C("ink", 0))

    # Rear Huizhou whitewash wall panels & darkwood geometric lattice windows (y=40..62)
    for wx0, wx1 in ((18, 42), (85, 109)):
        cv.rect(wx0, 41, wx1, 62, C("coolwhite", 4))
        cv.hline(wx0, wx1, 41, C("darkwood", 2))
        cv.hline(wx0, wx1, 42, C("coolwhite", 1))
        cv.hline(wx0, wx1, 43, C("coolwhite", 2))
        cv.rect(wx0 + 3, 44, wx1 - 3, 55, C("darkwood", 1))
        # Diamond/grid lattice screen inside window
        for lx in range(wx0 + 4, wx1 - 3, 3):
            cv.vline(lx, 45, 54, C("wood", 4))
        for ly in range(46, 55, 3):
            cv.hline(wx0 + 4, wx1 - 4, ly, C("wood", 4))
        # Lower whitewash dado
        cv.rect(wx0 + 1, 56, wx1 - 1, 62, C("white", 5))
        cv.hline(wx0 + 1, wx1 - 1, 56, C("darkwood", 2))

    # CENTER BAY (x=45..82): Grand Painted Misty-Mountain Screen + Chief Judge Throne & Desk
    # 3-panel folding screen behind throne (병풍, x=48..79, y=45..61)
    cv.rect(48, 46, 79, 61, C("darkwood", 1))
    for sx0, sx1 in ((49, 58), (59, 68), (69, 78)):
        cv.rect(sx0, 47, sx1, 59, C("white", 5))
        # Celadon ink-wash mountain peaks painted on screen!
        for mx in range(sx0, sx1 + 1):
            mh = 3 + ((_hnoise(mx, 3, 99)) % 5)
            for my in range(59 - mh, 60):
                cv.p(mx, my, C("tile", 4 if my == 59 - mh else 3))
        cv.p((sx0 + sx1) // 2, 49, C("red", 3))  # Tiny painted crimson sun dot
    # Rosewood Grand Master Chair (태사의) & Chief Judge Vermilion Brocade Table (x=50..77, y=54..65)
    cv.rect(58, 50, 69, 57, C("darkwood", 2))
    cv.hline(57, 70, 50, C("cha", 5))  # Winged chair crest rail
    cv.rect(60, 52, 67, 56, C("red", 2))  # Crimson cushion back
    # Judge table top (3/4 plane) + draped vermilion & gold silk front cloth
    cv.rect(49, 56, 78, 58, C("wood", 4))
    cv.hline(49, 78, 56, C("cedar", 5))
    cv.rect(50, 59, 77, 65, C("red", 2))
    cv.rect(52, 59, 75, 64, C("red", 3))
    cv.hline(50, 77, 64, C("cha", 5))  # Gold brocade hem
    # Circular golden martial-alliance sun-crest on table cloth (zero text!)
    cv.circle_ring(64, 61, 1.0, 2.2, C("cha", 6))
    cv.p(64, 61, C("white", 6))
    # Props on judge desk: jade seal box (left), bronze incense burner (center), command tallies (right)
    cv.rect(53, 54, 56, 56, C("foliage", 5))
    cv.p(54, 54, C("foliage", 6))
    cv.rect(63, 54, 65, 56, C("cha", 5))
    cv.p(64, 52, C("coolwhite", 5))  # Wisp of incense smoke
    cv.p(65, 51, C("coolwhite", 4))
    cv.rect(71, 53, 74, 56, C("red", 4))  # Cup of vermilion command tallies (영패)
    cv.p(72, 52, C("cha", 6))
    cv.p(74, 52, C("cha", 6))

    # LEFT BAY (x=18..42): GIANT TOURNAMENT CRIMSON WAR-DRUM (대형 비무 뇌고)
    # Carved rosewood X-frame stand
    cv.rect(20, 60, 38, 64, C("darkwood", 1))
    cv.vline(22, 48, 64, C("darkwood", 2))
    cv.vline(36, 48, 64, C("darkwood", 2))
    cv.p(22, 47, C("cha", 5))
    cv.p(36, 47, C("cha", 5))
    # 3/4 Cylindrical crimson barrel (left curve) + angled taut drumhead (front-right face)
    cv.circle_fill(26, 54, 7.2, C("red", 1))
    cv.circle_fill(27, 54, 6.8, C("red", 2))
    cv.circle_fill(28, 53, 6.2, C("red", 3))
    # Taut pale rawhide drumhead angled 3/4 toward viewer (center at 30, 54)
    cv.circle_fill(30, 54, 6.2, C("darkwood", 0))
    cv.circle_fill(30, 54, 5.4, C("cream", 5))
    cv.circle_fill(29, 53, 4.4, C("white", 6))
    # Brass tack ring around drum rim
    for ang_deg in range(0, 360, 36):
        rad = math.radians(ang_deg)
        tx = int(round(30 + 5.2 * math.cos(rad)))
        ty = int(round(54 + 5.2 * math.sin(rad)))
        cv.p(tx, ty, C("cha", 6))
    # Bold crimson & navy triple-comma swirl emblem on drumhead (NO text!)
    cv.circle_ring(30, 54, 1.5, 2.7, C("red", 3))
    cv.p(30, 53, C("navy", 3))
    cv.p(31, 54, C("navy", 3))
    cv.p(29, 55, C("red", 4))
    # Heavy drum mallet resting on stand right post
    cv.line(36, 57, 40, 52, C("cedar", 4))
    cv.circle_fill(40, 51, 1.6, C("white", 5))

    # RIGHT BAY (x=85..109): CEREMONIAL BRONZE JUDGE GONG & WEAPON RACK
    # Suspended Bronze Judge Gong (황동 징, x=86..98, y=46..64)
    cv.vline(87, 46, 64, C("darkwood", 2))
    cv.vline(97, 46, 64, C("darkwood", 1))
    cv.hline(86, 98, 46, C("red", 3))
    cv.hline(86, 98, 47, C("darkwood", 2))
    cv.vline(90, 48, 50, C("red", 4))  # Red suspension cords
    cv.vline(94, 48, 50, C("red", 4))
    cv.circle_fill(92, 55, 4.8, C("cha", 2))
    cv.circle_fill(92, 55, 4.1, C("cha", 5))
    cv.circle_fill(91, 54, 3.0, C("orange", 4))
    cv.circle_fill(92, 55, 1.6, C("cha", 6))
    cv.p(91, 54, C("orange", 5))  # Specular hammer-boss glint
    # Upright Martial Weapon Standard Rack (십팔반병기 거치대, x=100..109, y=44..64)
    cv.rect(100, 59, 109, 64, C("darkwood", 1))
    cv.hline(100, 109, 55, C("wood", 3))
    for wx, tip_h in ((102, 44), (105, 43), (108, 45)):
        cv.vline(wx, tip_h + 4, 63, C("wood", 4))
        cv.vline(wx, tip_h, tip_h + 3, C("steel", 5))
        cv.p(wx, tip_h, C("white", 6))
        cv.p(wx + 1, tip_h + 3, C("red", 3))  # Red tassel under spearhead

    # Six Stout Vermilion-Lacquered Columns (주칠 원기둥) Framing the 3 Grand Bays
    for px in (14, 43, 84, 112):
        cv.rect(px, 37, px + 2, 65, C("brick", 1))
        cv.vline(px, 37, 64, C("red", 4))
        cv.vline(px + 1, 37, 64, C("red", 2))
        cv.vline(px + 2, 37, 64, C("red", 0))
        # Carved bronze-and-marble drum-shaped column base (주초석)
        cv.hline(px - 1, px + 3, 64, C("cha", 5))
        cv.hline(px - 1, px + 3, 65, C("white", 5))
    # Inner pair of central framing pillars flanking the Judge Throne & Sign Plaque
    for px in (46, 79):
        cv.vline(px, 37, 66, C("red", 4))
        cv.vline(px + 1, 37, 66, C("red", 2))
        cv.vline(px + 2, 37, 66, C("red", 0))
        cv.hline(px - 1, px + 3, 66, C("white", 5))

    # Hanging Hexagonal Vermilion Silk Lanterns under Lower Eave
    for lx in (29, 98):
        cv.vline(lx, 36, 38, C("cha", 5))
        cv.rect(lx - 2, 39, lx + 2, 43, C("red", 1))
        cv.rect(lx - 1, 39, lx + 1, 43, C("red", 4))
        cv.p(lx, 41, C("orange", 5))
        cv.hline(lx - 2, lx + 2, 38, C("darkwood", 1))
        cv.hline(lx - 2, lx + 2, 44, C("cha", 5))
        cv.p(lx, 45, C("red", 3))

    # --------------------------------------------------------------------------
    # D. Central Grand Tournament Stairway & Twin Flame Braziers (x=48..79, y=66..95)
    #    Aligned to entrance slot dx=3..4 (x=48..79), dy=5 (y=80..95)
    # --------------------------------------------------------------------------
    # Stepped marble cheek-walls (소매돌) on left (x=48..51) & right (x=76..79)
    for step_i, sy in enumerate(range(67, 94, 3)):
        inset = 0 if sy < 79 else 0
        # Horizontal granite step tread & riser
        cv.hline(51 + inset, 76 - inset, sy, C("stone", 5))
        cv.hline(51 + inset, 76 - inset, sy + 1, C("stone", 3))
        cv.hline(51 + inset, 76 - inset, sy + 2, C("stone", 1))
    # Central Carved White Marble Spirit Ramp (답도 — cloud & wave stone relief, x=59..68, y=68..92)
    cv.rect(59, 68, 68, 92, C("coolwhite", 1))
    cv.rect(60, 68, 67, 91, C("white", 4))
    for wy in range(70, 90, 5):
        cv.hline(61, 66, wy, C("white", 6))
        cv.p(62, wy + 1, C("coolwhite", 2))
        cv.p(65, wy + 1, C("coolwhite", 2))
        cv.circle_fill(63 if (wy // 5) % 2 == 0 else 64, wy + 2, 1.4, C("white", 6))
    # Marble stepped cheek balustrades flanking stairs
    for cx0, cx1 in ((48, 51), (76, 79)):
        cv.rect(cx0, 66, cx1, 93, C("coolwhite", 1))
        cv.rect(cx0 + 1, 67, cx1 - 1, 92, C("white", 5))
        for ry_post in (66, 76, 87):
            cv.rect(cx0, ry_post - 2, cx1, ry_post, C("white", 6))
            cv.hline(cx0, cx1, ry_post + 1, C("coolwhite", 2))

    # Twin Bronze Tripod Flame Braziers (청동 화로) Guarding Foot of Stairs (x=41..47 & x=80..86)
    for bx in (44, 83):
        # Tripod legs
        cv.p(bx - 2, 93, C("darkwood", 0))
        cv.p(bx + 2, 93, C("darkwood", 0))
        cv.vline(bx - 2, 90, 92, C("cha", 2))
        cv.vline(bx + 2, 90, 92, C("cha", 2))
        cv.vline(bx, 91, 93, C("cha", 1))
        # Bronze cauldron bowl
        cv.rect(bx - 3, 86, bx + 3, 90, C("cha", 1))
        cv.rect(bx - 2, 87, bx + 2, 89, C("cha", 4))
        cv.hline(bx - 3, bx + 3, 86, C("cha", 6))
        # Blazing martial tournament fire!
        cv.hline(bx - 2, bx + 2, 85, C("red", 3))
        cv.hline(bx - 1, bx + 1, 84, C("orange", 4))
        cv.p(bx, 83, C("orange", 5))
        cv.p(bx - 1, 82, C("orange", 4))
        cv.p(bx, 81, C("white", 6))

    # --------------------------------------------------------------------------
    # E. Double-Tier Upturned Celadon Roof (`청기와 중층 팔작지붕`, y=1..37)
    # --------------------------------------------------------------------------
    # Under-eave dougong bracket beam (두공 처마 밑 그림자, y=35..37, x=11..116)
    cv.rect(11, 35, 116, 37, C("darkwood", 0))
    for dx_b in range(15, 114, 6):
        cv.rect(dx_b, 35, dx_b + 2, 36, C("teal", 3))
        cv.p(dx_b + 1, 36, C("red", 3))
        cv.p(dx_b + 3, 36, C("cha", 5))

    # Lower Broad Tier Celadon Roof (y=23..35, flaring out to x=5..122)
    l_xl, l_xr = _draw_upturned_celadon_roof(
        cv,
        y_top=23,
        y_bot=35,
        top_half_w=43,
        bot_half_w=58,
        cx_mid=cx,
        ramp_main="tile",
        ramp_glaze="glass",
        flare_tip=5,
        seed=31,
    )
    # Hanging bronze wind-bells & crimson tassels under upturned lower eave tips
    for ex in (l_xl + 1, l_xr - 1):
        cv.p(ex, 32, C("cha", 6))
        cv.p(ex, 33, C("red", 3))
        cv.p(ex, 34, C("red", 4))

    # Upper Clerestory Gallery & Dougong Frieze Between Roof Tiers (y=18..23, x=25..102)
    cv.rect(25, 19, 102, 23, C("darkwood", 0))
    cv.hline(26, 101, 23, C("red", 3))
    for ux in range(28, 99, 5):
        cv.rect(ux, 20, ux + 2, 22, C("red", 2))
        cv.p(ux + 1, 21, C("white", 5))
        if ux + 3 <= 99:
            cv.p(ux + 3, 20, C("teal", 4))

    # Upper Main Tier Celadon Roof (y=5..19, x=21..106)
    u_xl, u_xr = _draw_upturned_celadon_roof(
        cv,
        y_top=6,
        y_bot=19,
        top_half_w=26,
        bot_half_w=42,
        cx_mid=cx,
        ramp_main="tile",
        ramp_glaze="glass",
        flare_tip=5,
        seed=17,
    )
    # Hanging wind-bells under upper flying eaves
    for ex in (u_xl + 1, u_xr - 1):
        cv.p(ex, 16, C("cha", 6))
        cv.p(ex, 17, C("red", 3))

    # Grand Celadon Main Ridge Beam (용마루, x=36..91, y=4..6) + Dragon-Tail Finials (치미) + Gilt Flame Jewel
    cv.rect(36, 4, 91, 6, C("kawara", 1))
    cv.hline(37, 90, 4, C("glass", 5))
    cv.hline(37, 90, 5, C("tile", 4))
    for rx in range(40, 89, 4):
        cv.p(rx, 5, C("kawara", 6))
    # Upturned celadon dragon-tail finials (치미) at ridge ends (x=34..38 & x=89..93)
    for side, fx in ((-1, 36), (1, 91)):
        cv.vline(fx, 2, 5, C("tile", 5))
        cv.vline(fx + side, 1, 4, C("glass", 5))
        cv.p(fx + 2 * side, 2, C("white", 6))
        cv.p(fx, 6, C("cha", 5))
    # Central Imperial Martial Alliance Gilt Lotus-Flame Finial (x=61..66, y=1..5)
    cv.rect(61, 4, 66, 5, C("cha", 4))
    cv.hline(62, 65, 3, C("cha", 6))
    cv.hline(63, 64, 2, C("orange", 5))
    cv.p(63, 1, C("white", 6))
    cv.p(64, 1, C("orange", 5))

    # --------------------------------------------------------------------------
    # F. Carved Wuxia Pictogram Plaque (`방식 1`, ZERO text!)
    #    signSlot: dx=2, dy=2, w=4, h=1 -> tile box x=32..95, y=32..47
    #    Plaque centered at x=42..85 (44px wide), y=33..46 (14px tall)
    # --------------------------------------------------------------------------
    px0, py0, px1, py1 = 42, 33, 85, 46
    # Outer darkwood shadow & gilt-bronze bevel frame
    cv.rect(px0 - 1, py0, px1 + 1, py1 + 1, C("darkwood", 0))
    cv.rect(px0, py0, px1, py1, C("cha", 4))
    cv.hline(px0 + 1, px1 - 1, py0, C("cha", 6))
    cv.vline(px0, py0 + 1, py1 - 1, C("cha", 5))
    cv.hline(px0 + 1, px1 - 1, py1, C("cha", 2))
    # Corner bronze rivets
    for rvx, rvy in ((px0 + 1, py0 + 1), (px1 - 1, py0 + 1), (px0 + 1, py1 - 1), (px1 - 1, py1 - 1)):
        cv.p(rvx, rvy, C("orange", 5))
    # Deep ebony lacquer plaque interior (x=44..83, y=35..44)
    cv.rect(px0 + 2, py0 + 2, px1 - 2, py1 - 2, C("ink", 0))
    cv.hline(px0 + 2, px1 - 2, py0 + 2, C("kuro", 1))

    # LEFT PICTOGRAM (x=47..62, y=35..44): CROSSED CRESCENT HALBERDS (교차 방천화극)
    # Diagonal polearm shafts crossing at (54, 40)
    cv.line(48, 44, 60, 36, C("cha", 5))
    cv.line(48, 36, 60, 44, C("cha", 5))
    # Gleaming silver spear tips at top-left (48,36) and top-right (60,36)
    cv.p(47, 35, C("white", 6))
    cv.p(48, 35, C("steel", 6))
    cv.p(47, 36, C("steel", 5))
    cv.p(61, 35, C("white", 6))
    cv.p(60, 35, C("steel", 6))
    cv.p(61, 36, C("steel", 5))
    # Crescent moon side-blades (월아) flanking each halberd head + red tassels
    cv.vline(46, 37, 39, C("white", 6))
    cv.p(47, 38, C("steel", 4))
    cv.p(49, 38, C("red", 4))
    cv.vline(62, 37, 39, C("white", 6))
    cv.p(61, 38, C("steel", 4))
    cv.p(59, 38, C("red", 4))
    # Central bronze binding boss where halberds cross
    cv.p(54, 40, C("orange", 5))

    # Subtle bronze vertical divider stud
    cv.vline(64, 37, 42, C("cha", 3))

    # RIGHT PICTOGRAM (x=66..81, y=35..44): CRIMSON & GOLD WAR-DRUM + DRUMSTICKS (전고)
    # Crimson barrel shoulders left/right of drumhead
    cv.circle_fill(73, 40, 4.3, C("red", 3))
    cv.circle_fill(74, 40, 4.3, C("red", 2))
    # Crisp circular rawhide drumhead + brass stud ring
    cv.circle_fill(73, 40, 3.3, C("white", 6))
    cv.circle_ring(73, 40, 2.5, 3.4, C("cha", 6))
    # Crimson center bullseye swirl (zero text!)
    cv.p(73, 40, C("red", 3))
    cv.p(72, 39, C("red", 4))
    cv.p(74, 41, C("navy", 3))
    # Two angled drumsticks poised above/beside drum
    cv.line(67, 36, 70, 38, C("cedar", 6))
    cv.line(80, 36, 77, 38, C("cedar", 6))
    cv.p(70, 38, C("white", 6))
    cv.p(77, 38, C("white", 6))

    return cv


# ==============================================================================
# 2. mu-f18-bld-mechanism-trap-tower.png (6x8 tiles = 96x128px)
#    機關陣法閣 / Zhuge Mechanism & Crossbow Watch-Tower (기관진법각)
# ==============================================================================
def _draw_octagonal_roof(
    cv: Canvas,
    y_top: int,
    y_bot: int,
    top_r: float,
    bot_r: float,
    cx_mid: float = 47.5,
    flare: int = 4,
    seed: int = 51,
) -> None:
    """Sculpt a 3/4 octagonal faceted pagoda roof with 3 visible front/side facets & hip ribs."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        curve = t * 0.62 + (t * t) * 0.38
        r_now = top_r + (bot_r - top_r) * curve
        xl = int(round(cx_mid - r_now))
        xr = int(round(cx_mid + r_now))
        # Inner octagonal hip-rib X positions (dividing left facet / center facet / right facet)
        rib_l = int(round(cx_mid - r_now * 0.42))
        rib_r = int(round(cx_mid + r_now * 0.42))

        for x in range(xl, xr + 1):
            dx_outer = min(x - xl, xr - x)
            wing_u = max(0.0, 1.0 - dx_outer / 9.0)
            y_lift = int(round((wing_u ** 1.6) * flare * (t ** 1.3)))
            yy = y - y_lift

            if dx_outer == 0:
                cv.p(x, yy, C("kawara", 0))
                continue
            if abs(x - rib_l) == 0 or abs(x - rib_r) == 0 or dx_outer == 1:
                # Raised octagonal hip ridge (팔각 추녀마루)
                cv.p(x, yy, C("kawara", 6 if x <= rib_r else 4))
                if y_lift > 0:
                    cv.p_under(x, yy + 1, C("kawara", 1))
                continue

            # Determine facet shading: left facet = sunlit, center = mid celadon, right = deep cool shadow
            if x < rib_l:
                facet_base = 4
            elif x <= rib_r:
                facet_base = 3
            else:
                facet_base = 1

            rib_mod = int(round(abs(x - cx_mid))) % 3
            slope_mod = 1 if t < 0.35 else (0 if t < 0.78 else -1)
            idx = facet_base + (1 if rib_mod == 0 else (-1 if rib_mod == 2 else 0)) + slope_mod
            if facet_base == 4 and rib_mod == 0 and t < 0.45:
                col = C("tile", min(6, max(3, idx)))
            else:
                col = C("kawara", min(6, max(0, idx)))

            if (y - y_top) % 4 == 3 and rib_mod != 0:
                col = C("kawara", max(0, facet_base - 2))

            cv.p(x, yy, col)
            if y_lift > 0 and y < y_bot:
                cv.p_under(x, yy + 1, C("kawara", 1))

    # Crisp octagonal eave lip + 4 upturned bronze-iron talon tips
    rib_l_end = int(round(cx_mid - bot_r * 0.42))
    rib_r_end = int(round(cx_mid + bot_r * 0.42))
    xl_end = int(round(cx_mid - bot_r))
    xr_end = int(round(cx_mid + bot_r))
    for x in range(xl_end, xr_end + 1):
        dx_outer = min(x - xl_end, xr_end - x)
        wing_u = max(0.0, 1.0 - dx_outer / 9.0)
        ye = y_bot - int(round((wing_u ** 1.6) * flare))
        cv.p(x, ye, C("tile", 5 if x < cx_mid else 3))
        cv.p(x, ye + 1, C("kawara", 0))
    for tx in (xl_end, rib_l_end, rib_r_end, xr_end):
        ty = y_bot - (flare if tx in (xl_end, xr_end) else 0)
        cv.p(tx, ty - 1, C("cha", 6))
        cv.p(tx, ty + 2, C("steel", 3))


def _draw_bronze_cog(
    cv: Canvas, cx: int, cy: int, r_body: float, r_tooth: float, teeth: int, bright: bool = True
) -> None:
    """Draw an unmistakable toothed bronze/iron interlocking mechanism gear wheel."""
    ramp = "cha" if bright else "steel"
    for t_i in range(teeth):
        ang = (2.0 * math.pi * t_i) / teeth
        tx = int(round(cx + r_tooth * math.cos(ang)))
        ty = int(round(cy + r_tooth * math.sin(ang)))
        cv.p(tx, ty, C("orange", 5) if (bright and ty <= cy) else C(ramp, 5 if ty <= cy else 3))
    cv.circle_fill(cx, cy, r_body, C(ramp, 2))
    cv.circle_ring(cx, cy, max(1.0, r_body - 1.5), r_body, C(ramp, 5 if bright else 4))
    if bright:
        cv.p(cx - 1, cy - int(r_body) + 1, C("orange", 5))
    cv.circle_fill(cx, cy, 1.1, C("ink", 0))


def build_mechanism_trap_tower() -> Canvas:
    cv = Canvas(96, 128)
    cx = 47.5

    # --------------------------------------------------------------------------
    # A. Ground Contact Shadow & Battered Blue-Granite Bastion Base (y=102..127)
    # --------------------------------------------------------------------------
    cv.rect(8, 122, 87, 125, C("kuro", 1))
    cv.rect(10, 124, 85, 126, C("kuro", 0))
    cv.rect(31, 125, 64, 127, C("kuro", 0))

    # Sloped 3/4 battered octagonal blue-granite bastion base (y=102..124)
    for y in range(102, 125):
        t = (y - 102) / 22.0
        hw = 33 + int(round(t * 5.0))
        xl, xr = int(round(cx - hw)), int(round(cx + hw))
        ql = int(round(cx - hw * 0.46))
        qr = int(round(cx + hw * 0.46))
        course = (y - 102) // 5
        in_c = (y - 102) % 5
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 124:
                cv.p(x, y, C("stone", 0))
                continue
            if x in (ql, qr):
                cv.p(x, y, C("stone", 5 if x == ql else 2))
                continue
            blk = ((x + (course % 2) * 5) % 10 == 0) or (in_c == 0)
            if blk:
                cv.p(x, y, C("stone", 1))
            else:
                base_s = 4 if x < ql else (3 if x < qr else 2)
                if in_c == 1:
                    base_s = min(6, base_s + 1)
                cv.p(x, y, C("stone", base_s))
    # Top granite coping ledge at y=101..102
    cv.hline(14, 81, 101, C("stone", 6))
    cv.hline(14, 81, 102, C("stone", 4))

    # Iron defensive ground spikes / mechanism anchor bollards on outer bastion corners
    for bx in (12, 83):
        cv.rect(bx - 1, 117, bx + 1, 123, C("steel", 1))
        cv.vline(bx, 115, 122, C("steel", 4))
        cv.p(bx, 114, C("white", 6))
        cv.p(bx, 118, C("cha", 5))

    # --------------------------------------------------------------------------
    # B. Lower Octagonal Huizhou Whitewash & Iron-Quoin Fortress Story (y=66..101)
    # --------------------------------------------------------------------------
    # Three visible octagonal wall facets: Left (x=16..32), Center (x=33..62), Right (x=63..79)
    cv.rect(15, 66, 80, 100, C("stone", 0))
    # Left sunlit Huizhou whitewash facet (continuous from gear frieze y=66 down to y=100)
    cv.rect(16, 66, 31, 100, C("white", 5))
    cv.hline(16, 31, 66, C("coolwhite", 2))
    cv.hline(16, 31, 67, C("coolwhite", 3))
    for y in range(72, 101):
        if y % 6 == 0:
            cv.hline(16, 31, y, C("coolwhite", 3))
    # Center front Huizhou whitewash facet
    cv.rect(34, 66, 61, 100, C("coolwhite", 4))
    cv.hline(34, 61, 79, C("coolwhite", 2))
    # Right shaded Huizhou whitewash facet
    cv.rect(64, 66, 79, 100, C("coolwhite", 2))
    cv.hline(64, 79, 66, C("coolwhite", 0))
    cv.hline(64, 79, 67, C("coolwhite", 1))
    for y in range(72, 101):
        if y % 6 == 0:
            cv.hline(64, 79, y, C("coolwhite", 1))

    # Heavy riveted dark-steel & granite octagonal corner pilasters (x=15..17, 32..34, 61..63, 78..80)
    for px, hi in ((15, 4), (32, 5), (61, 3), (78, 2)):
        cv.rect(px, 66, px + 2, 100, C("steel", 1))
        cv.vline(px + 1, 66, 100, C("steel", hi))
        for ry in range(68, 100, 5):
            cv.p(px + 1, ry, C("cha", 5))  # Brass rivets

    # Upper side-facet bronze gear-drive transfer boxes & conduits flanking plaque (y=68..77)
    for gx_box in (22, 73):
        cv.vline(gx_box, 66, 77, C("cha", 4))
        cv.vline(gx_box + 1, 66, 77, C("steel", 2))
        cv.rect(gx_box - 2, 70, gx_box + 2, 75, C("steel", 1))
        cv.rect(gx_box - 1, 71, gx_box + 1, 74, C("cha", 5))
        cv.p(gx_box, 72, C("orange", 5))

    # Side Facet Counterweight Chains & Glowing Jade-Spring Trap Slits (x=21..27 & x=68..74)
    for side_x, slit_x in ((19, 24), (76, 71)):
        # Vertical iron counterweight chain & heavy plumb-bob weight
        for cy_ch in range(67, 95, 2):
            cv.p(side_x, cy_ch, C("steel", 4))
            cv.p(side_x, cy_ch + 1, C("steel", 1))
        cv.rect(side_x - 1, 95, side_x + 1, 99, C("cha", 4))
        cv.p(side_x, 96, C("orange", 5))
        # Narrow iron-framed mechanism arrow/gauge slit glowing celadon-jade inside
        cv.rect(slit_x - 2, 83, slit_x + 2, 95, C("steel", 1))
        cv.rect(slit_x - 1, 84, slit_x + 1, 94, C("ink", 0))
        cv.vline(slit_x, 85, 93, C("glass", 5))
        cv.p(slit_x, 88, C("white", 6))
        cv.hline(slit_x - 2, slit_x + 2, 89, C("cha", 5))

    # --------------------------------------------------------------------------
    # C. Central Mechanical Iron Vault Portal & Stepped Granite Stairs (x=32..63, y=91..126)
    #    Aligned to entrance slot dx=2..3 (x=32..63), dy=7 (y=112..127)
    # --------------------------------------------------------------------------
    # Heavy carved granite arch & iron frame (x=35..60, y=88..116)
    cv.rect(35, 90, 60, 116, C("stone", 1))
    cv.rect(36, 91, 59, 115, C("stone", 4))
    cv.hline(37, 58, 89, C("stone", 5))
    cv.hline(39, 56, 88, C("stone", 6))
    # Recessed double iron-bound rosewood mechanism vault doors (x=39..56, y=92..114)
    cv.rect(38, 92, 57, 115, C("ink", 0))
    cv.rect(39, 93, 47, 114, C("darkwood", 2))
    cv.rect(48, 93, 56, 114, C("darkwood", 1))
    cv.vline(47, 93, 114, C("ink", 0))  # Center door seam
    # Horizontal steel reinforcement bands & rivets across vault doors
    for by in (95, 109):
        cv.hline(39, 56, by, C("steel", 3))
        for rx in (40, 44, 51, 55):
            cv.p(rx, by, C("steel", 5))
    # Central Rotating Bronze Bagua Combination Lock Dial Spanning Door Seam!
    cv.circle_fill(47, 102, 4.3, C("cha", 2))
    cv.circle_ring(47, 102, 2.6, 4.2, C("cha", 5))
    cv.p(46, 99, C("orange", 5))
    cv.p(49, 104, C("cha", 6))
    cv.circle_fill(47, 102, 1.8, C("glass", 4))  # Glowing jade mechanism core
    cv.p(47, 102, C("white", 6))

    # Flanking bronze cog-sconce lanterns on portal jambs (x=33 & x=62, y=97..103)
    for lx in (33, 62):
        cv.rect(lx - 1, 97, lx + 1, 102, C("darkwood", 0))
        cv.hline(lx - 2, lx + 2, 97, C("cha", 5))
        cv.rect(lx - 1, 98, lx + 1, 101, C("orange", 4))
        cv.p(lx, 99, C("white", 6))

    # Broad Blue-Granite Threshold Steps (x=33..62, y=115..126)
    for step_i, sy in enumerate((115, 118, 121, 124)):
        cv.hline(35, 60, sy, C("stone", 5))
        cv.hline(35, 60, sy + 1, C("stone", 3))
        if sy < 124:
            cv.hline(35, 60, sy + 2, C("stone", 1))
    # Cheek blocks flanking stairs
    cv.rect(32, 113, 35, 125, C("stone", 4))
    cv.vline(32, 113, 125, C("stone", 1))
    cv.rect(60, 113, 63, 125, C("stone", 2))
    cv.vline(63, 113, 125, C("stone", 0))
    cv.p(33, 112, C("cha", 5))
    cv.p(61, 112, C("cha", 4))

    # --------------------------------------------------------------------------
    # D. Signature Bronze Interlocking Gear-Wheel Frieze & Mid Octagonal Eave (y=50..65)
    # --------------------------------------------------------------------------
    # Recessed dark iron gear-gallery band (y=58..65, x=15..80)
    cv.rect(15, 58, 80, 65, C("kuro", 0))
    cv.hline(15, 80, 58, C("steel", 3))
    cv.hline(15, 80, 65, C("cha", 4))
    # Horizontal bronze drive rack & meshing cogwheels across tower waist!
    cv.hline(17, 78, 61, C("steel", 2))
    cv.hline(17, 78, 62, C("cha", 3))
    _draw_bronze_cog(cv, 22, 61, 2.6, 3.8, 8, bright=True)
    _draw_bronze_cog(cv, 31, 62, 2.2, 3.2, 6, bright=False)
    _draw_bronze_cog(cv, 40, 61, 2.8, 4.0, 8, bright=True)
    _draw_bronze_cog(cv, 48, 62, 2.4, 3.4, 8, bright=False)
    _draw_bronze_cog(cv, 56, 61, 2.8, 4.0, 8, bright=True)
    _draw_bronze_cog(cv, 65, 62, 2.2, 3.2, 6, bright=False)
    _draw_bronze_cog(cv, 73, 61, 2.6, 3.8, 8, bright=True)

    # Middle Octagonal Skirt Roof (중층 팔각 처마, y=49..57)
    _draw_octagonal_roof(cv, y_top=49, y_bot=57, top_r=29.0, bot_r=38.0, cx_mid=cx, flare=4, seed=63)

    # --------------------------------------------------------------------------
    # E. 3F Repeating Ballista Turret Story (`제갈연노 감시층`, y=32..49)
    # --------------------------------------------------------------------------
    cv.rect(19, 32, 76, 49, C("darkwood", 0))
    # Left, Center, Right octagonal darkwood & riveted iron turret facets
    cv.rect(20, 33, 33, 48, C("darkwood", 3))
    cv.rect(35, 33, 60, 48, C("darkwood", 2))
    cv.rect(62, 33, 75, 48, C("darkwood", 1))
    for px in (19, 34, 61, 76):
        cv.vline(px, 32, 49, C("steel", 3 if px <= 61 else 2))

    # CENTRAL BALLISTA EMBRASURE (x=39..56, y=35..47) with Protruding Zhuge Repeating Crossbow!
    cv.rect(39, 35, 56, 47, C("steel", 2))
    cv.rect(40, 36, 55, 46, C("ink", 0))
    cv.hline(39, 56, 47, C("stone", 5))  # Heavy stone firing sill
    # Repeating magazine box (연노 화살통) + bronze prod arms + gleaming steel bolt tip!
    cv.rect(45, 37, 50, 42, C("cedar", 4))
    cv.hline(45, 50, 37, C("cha", 6))
    # Swept bronze crossbow bow-prod spanning x=40..55
    cv.hline(41, 54, 43, C("cha", 6))
    cv.p(40, 42, C("orange", 5))
    cv.p(55, 42, C("orange", 5))
    cv.line(41, 43, 47, 46, C("white", 5))  # Taut bowstring left
    cv.line(54, 43, 48, 46, C("white", 5))  # Taut bowstring right
    # Central steel quarrel shaft & bright razor arrowhead aimed south!
    cv.vline(47, 40, 48, C("steel", 5))
    cv.vline(48, 40, 48, C("steel", 4))
    cv.p(47, 49, C("white", 6))
    cv.p(48, 49, C("white", 6))
    cv.hline(46, 49, 48, C("steel", 6))

    # SIDE BALLISTA EMBRASURES on Left (x=22..31) & Right (x=64..73) Angled Facets
    for ex0, ex1, aim_dir in ((22, 31, -1), (64, 73, 1)):
        cv.rect(ex0, 37, ex1, 46, C("steel", 1))
        cv.rect(ex0 + 1, 38, ex1 - 1, 45, C("ink", 0))
        ecx = (ex0 + ex1) // 2
        cv.hline(ex0 + 1, ex1 - 1, 42, C("cha", 5))  # Crossbow prod
        cv.vline(ecx, 39, 46, C("steel", 5))
        cv.p(ecx + aim_dir, 46, C("white", 6))  # Angled bolt tip

    # --------------------------------------------------------------------------
    # F. Upper Octagonal Pagoda Crown & Bronze Armillary-Gear Finial (y=2..32)
    # --------------------------------------------------------------------------
    # Under-eave mechanical bracket frieze
    cv.rect(18, 31, 77, 33, C("darkwood", 0))
    for bx in range(21, 76, 5):
        cv.p(bx, 32, C("cha", 5))
        cv.p(bx + 2, 32, C("teal", 4))

    _draw_octagonal_roof(cv, y_top=12, y_bot=31, top_r=6.0, bot_r=34.0, cx_mid=cx, flare=5, seed=77)

    # Apex Bronze Armillary & Gear-Astrolabe Finial (청동 혼천 기륜 상륜, y=2..12, x=41..54)
    cv.rect(44, 11, 51, 13, C("cha", 3))
    cv.hline(45, 50, 10, C("cha", 6))
    cv.circle_ring(47, 6, 2.4, 3.8, C("cha", 5))
    cv.p(45, 4, C("orange", 5))
    cv.p(50, 8, C("teal", 4))  # Oxidized bronze patina accent
    cv.hline(42, 53, 6, C("steel", 3))  # Crossbow-vane weather pointer
    cv.p(41, 6, C("cha", 5))
    cv.p(54, 6, C("steel", 2))
    cv.vline(47, 2, 10, C("cha", 6))
    cv.p(47, 1, C("cha", 4))
    cv.p(47, 2, C("orange", 5))

    # --------------------------------------------------------------------------
    # G. Carved Wuxia Pictogram Plaque (`방식 1`, ZERO text!)
    #    signSlot: dx=1, dy=4, w=4, h=1 -> tile box x=16..79, y=64..79
    #    Plaque centered at x=28..67 (40px wide), y=65..78 (14px tall)
    # --------------------------------------------------------------------------
    px0, py0, px1, py1 = 28, 65, 67, 78
    cv.rect(px0 - 1, py0, px1 + 1, py1 + 1, C("kuro", 0))
    cv.rect(px0, py0, px1, py1, C("steel", 3))
    cv.hline(px0 + 1, px1 - 1, py0, C("cha", 6))
    cv.hline(px0 + 1, px1 - 1, py1, C("cha", 3))
    cv.vline(px0, py0 + 1, py1 - 1, C("cha", 5))
    cv.vline(px1, py0 + 1, py1 - 1, C("cha", 3))
    for rvx, rvy in ((px0 + 1, py0 + 1), (px1 - 1, py0 + 1), (px0 + 1, py1 - 1), (px1 - 1, py1 - 1)):
        cv.p(rvx, rvy, C("orange", 5))
    cv.rect(px0 + 2, py0 + 2, px1 - 2, py1 - 2, C("ink", 0))

    # LEFT PICTOGRAM (x=32..46, y=67..76): 8-TOOTH BRONZE COGWHEEL (청동 톱니바퀴)
    _draw_bronze_cog(cv, 39, 72, 3.2, 4.6, 8, bright=True)
    cv.p(39, 72, C("orange", 5))  # Glowing bronze axle pin

    # Meshing teeth link at x=45..48!
    cv.p(46, 71, C("cha", 6))
    cv.p(47, 72, C("teal", 5))

    # RIGHT PICTOGRAM (x=48..63, y=67..76): OCTAGONAL BAGUA MECHANISM DISC (팔괘 진법반)
    # Crisp silver-jade octagon ring surrounding 2-tone Taiji core (ZERO letters!)
    cv.circle_ring(56, 72, 3.3, 4.6, C("teal", 4))
    for ox, oy in ((56, 67), (56, 77), (51, 72), (61, 72)):
        cv.p(ox, oy, C("coolwhite", 5))
    # Two-tone swirling Yin-Yang / Taiji core inside octagon
    cv.circle_fill(56, 72, 2.6, C("navy", 2))
    for dy_t in range(-2, 3):
        for dx_t in range(-2, 3):
            if dx_t * dx_t + dy_t * dy_t <= 6 and (dx_t + dy_t <= 0):
                cv.p(56 + dx_t, 72 + dy_t, C("white", 6))
    cv.p(55, 71, C("navy", 2))
    cv.p(57, 73, C("white", 6))

    return cv


# ==============================================================================
# 3. mu-f18-bld-shadow-assassin-pavilion.png (6x6 tiles = 96x96px)
#    Night-Raven Assassin Guild Pavilion (흑살루 / 영자각)
# ==============================================================================
def _draw_midnight_blade_roof(
    cv: Canvas,
    y_top: int,
    y_bot: int,
    top_half_w: int,
    bot_half_w: int,
    cx_mid: float = 47.5,
    flare_tip: int = 7,
    seed: int = 89,
) -> tuple[int, int]:
    """Render a steep midnight-slate & moonlight-silver upturned assassin pavilion roof."""
    h_span = max(1, y_bot - y_top)
    left_edge = int(round(cx_mid - bot_half_w))
    right_edge = int(round(cx_mid + bot_half_w))

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h_span
        curve = t * 0.55 + (t * t) * 0.45
        hw = top_half_w + (bot_half_w - top_half_w) * curve
        xl = int(round(cx_mid - hw))
        xr = int(round(cx_mid + hw))
        for x in range(xl, xr + 1):
            dx_edge = min(x - xl, xr - x)
            wing_u = max(0.0, 1.0 - dx_edge / 12.0)
            y_lift = int(round((wing_u ** 1.8) * flare_tip * (t ** 1.35)))
            yy = y - y_lift

            if dx_edge == 0:
                cv.p(x, yy, C("kuro", 0))
                continue
            if dx_edge == 1:
                # Razor silver-slate hip spine
                cv.p(x, yy, C("ibushi", 6 if x < cx_mid else 4))
                if y_lift > 0:
                    cv.p_under(x, yy + 1, C("kuro", 0))
                continue

            rib = int(round(abs(x - cx_mid))) % 4
            moon_bias = 1 if x < cx_mid - 3 else (0 if x < cx_mid + 12 else -1)
            slope_bias = 1 if t < 0.30 else (0 if t < 0.75 else -1)

            if rib == 0:
                idx = 3 + moon_bias + max(0, slope_bias)
                if x < cx_mid and t < 0.32:
                    col = C("ibushi", min(6, max(3, idx + 1)))
                else:
                    col = C("kawara", min(5, max(1, idx)))
            elif rib == 1:
                idx = 2 + moon_bias + slope_bias
                col = C("kuro", min(4, max(1, idx)))
            else:
                # Deep midnight-indigo slate pan trough
                if (x + y) % 5 == 0 and x >= cx_mid:
                    col = C("navy", 0)
                else:
                    col = C("kuro", 1 if (x < cx_mid and t < 0.5) else 0)

            if (y - y_top) % 4 == 3 and rib in (2, 3):
                col = C("kuro", 0)

            cv.p(x, yy, col)
            if y_lift > 0 and y < y_bot:
                for dy_fill in range(1, y_lift + 1):
                    cv.p_under(x, yy + dy_fill, C("kuro", 0))

    # Razor silver-rimmed drip tiles + crimson underside glint along upturned blade eaves
    for x in range(left_edge, right_edge + 1):
        dx_edge = min(x - left_edge, right_edge - x)
        wing_u = max(0.0, 1.0 - dx_edge / 12.0)
        ye = y_bot - int(round((wing_u ** 1.8) * flare_tip))
        rib = int(round(abs(x - cx_mid))) % 4
        cv.p(x, ye, C("ibushi", 5 if (rib == 0 and x < cx_mid + 8) else 3))
        cv.p(x, ye + 1, C("maple", 2) if dx_edge < 6 else C("kuro", 0))

    # Scimitar-sharp silver eave horn tips framed with dark steel tip!
    cv.p(left_edge - 1, y_bot - flare_tip - 1, C("ibushi", 5))
    cv.p(right_edge + 1, y_bot - flare_tip - 1, C("ibushi", 4))
    return left_edge, right_edge


def build_shadow_assassin_pavilion() -> Canvas:
    cv = Canvas(96, 96)
    cx = 47.5

    # --------------------------------------------------------------------------
    # A. Ground Contact Shadow & Stepped Obsidian-Slate Foundation (y=73..95)
    # --------------------------------------------------------------------------
    cv.rect(8, 90, 87, 93, C("kuro", 1))
    cv.rect(10, 92, 85, 94, C("kuro", 0))
    cv.rect(31, 93, 64, 95, C("kuro", 0))

    # Obsidian-slate 3/4 platform deck & coursed dark basalt plinth (x=10..85, y=73..91)
    cv.rect(10, 73, 85, 91, C("kuro", 0))
    cv.hline(11, 84, 73, C("ibushi", 4))  # Moonlight silver-slate coping lip
    cv.hline(11, 84, 74, C("pavement", 2))
    _draw_granite_ashlar(cv, 11, 75, 84, 89, ramp="pavement", base_idx=1, course_h=5, block_w=10, seed=93)
    # Dark crimson lacquer inlay strip along plinth waist!
    cv.hline(12, 32, 82, C("maple", 2))
    cv.hline(63, 83, 82, C("maple", 2))
    cv.hline(11, 84, 90, C("kuro", 2))

    # Ebony & Silver Blade-Tipped Guard Balustrades on Left (x=12..32) & Right (x=63..83)
    for bx0, bx1 in ((12, 32), (63, 83)):
        cv.hline(bx0, bx1, 68, C("ibushi", 4))
        cv.hline(bx0, bx1, 69, C("darkwood", 1))
        for x in range(bx0 + 1, bx1):
            if x % 3 == 0:
                cv.vline(x, 70, 72, C("maple", 3))
            else:
                cv.vline(x, 70, 72, C("kuro", 1))
        for px in (bx0, (bx0 + bx1) // 2, bx1):
            cv.vline(px, 66, 73, C("kuro", 2))
            cv.p(px, 65, C("white", 5))  # Silver blade-tip post cap

    # --------------------------------------------------------------------------
    # B. Dark Crimson-and-Ebony Lattice Screens & Shadow Guild Facade (y=42..72)
    # --------------------------------------------------------------------------
    cv.rect(13, 42, 82, 72, C("kuro", 0))
    cv.rect(15, 44, 80, 71, C("ink", 0))

    # LEFT & RIGHT BAYS (x=16..33 & x=62..79): Intricate Crimson-Ebony Diamond Lattice + Silk Drapes
    for wx0, wx1, is_left in ((16, 33, True), (62, 79, False)):
        # Outer crimson-lacquered ebony screen frame
        cv.rect(wx0, 46, wx1, 71, C("darkwood", 1))
        cv.rect(wx0 + 1, 47, wx1 - 1, 64, C("ink", 0))
        # Subtle eerie cold-moonlight / crimson interior lantern glow behind lattice
        cv.rect(wx0 + 4, 51, wx1 - 4, 61, C("navy", 1))
        cv.circle_fill((wx0 + wx1) // 2, 56, 3.2, C("red", 2))
        cv.circle_fill((wx0 + wx1) // 2, 56, 1.6, C("red", 4))
        # Fine diagonal crimson & ebony lattice bars (흑단·주칠 살창)
        for y in range(47, 65):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    cv.p(x, y, C("maple", 3 if (x + y) % 8 == 0 else 1))
        # Sweeping asymmetric midnight-crimson silk curtain gathered to outer pillar
        drape_cols = range(wx0 + 1, wx0 + 6) if is_left else range(wx1 - 5, wx1)
        for dx_c in drape_cols:
            dist = abs(dx_c - (wx0 + 1 if is_left else wx1 - 1))
            d_h = 63 - dist * 2
            for dy_c in range(47, d_h):
                cv.p(dx_c, dy_c, C("red", 3 if dist in (1, 3) else 1))
        # Lower ebony dado panel with silver diamond stud
        cv.rect(wx0 + 1, 65, wx1 - 1, 71, C("darkwood", 0))
        cv.hline(wx0 + 1, wx1 - 1, 65, C("maple", 3))
        mc = (wx0 + wx1) // 2
        cv.p(mc, 68, C("white", 5))
        cv.p(mc - 1, 68, C("ibushi", 3))
        cv.p(mc + 1, 68, C("ibushi", 3))

    # Ebony Columns Inlaid with Vertical Crimson Lacquer Grooves
    for px in (13, 34, 59, 80):
        cv.rect(px, 43, px + 2, 72, C("kuro", 0))
        cv.vline(px, 43, 71, C("kuro", 2))
        cv.vline(px + 1, 44, 70, C("maple", 3))  # Signature crimson assassin inlay groove!
        cv.hline(px - 1, px + 3, 72, C("ibushi", 4))

    # Exterior Assassin Guild Props Grounded on Side Obsidian Plinth Spurs (y=75..91):
    cv.rect(4, 76, 10, 91, C("kuro", 0))
    cv.rect(5, 77, 9, 89, C("pavement", 2))
    cv.hline(4, 10, 76, C("ibushi", 4))
    cv.rect(85, 76, 91, 91, C("kuro", 0))
    cv.rect(86, 77, 90, 89, C("pavement", 1))
    cv.hline(85, 91, 76, C("ibushi", 4))
    cv.hline(4, 91, 91, C("kuro", 0))

    # Left porch (x=4..11, y=54..76): Ebony Bounty Contract Post with Pinned Silver Daggers!
    cv.vline(8, 55, 76, C("darkwood", 1))
    cv.vline(7, 55, 76, C("kuro", 0))
    cv.rect(4, 56, 11, 66, C("darkwood", 2))
    cv.rect(5, 57, 10, 65, C("kuro", 1))
    # Two rolled parchment contract scrolls sealed with crimson wax & pinned by silver kunai (ZERO text!)
    cv.rect(6, 58, 9, 60, C("cream", 5))
    cv.p(7, 59, C("red", 4))  # Crimson wax seal
    cv.p(5, 58, C("white", 6))  # Pinned silver dagger hilt/blade!
    cv.rect(6, 62, 9, 64, C("coolwhite", 4))
    cv.p(8, 63, C("red", 4))
    cv.p(10, 61, C("white", 6))

    # Right porch (x=85..92, y=60..76): Black-Iron Talon Brazier Burning Cold-Cyan Shadow Mist
    cv.vline(87, 70, 76, C("kuro", 1))
    cv.vline(90, 70, 76, C("kuro", 0))
    cv.rect(86, 66, 91, 70, C("kuro", 2))
    cv.hline(85, 92, 66, C("ibushi", 5))
    cv.hline(87, 90, 65, C("glass", 4))  # Eerie cyan-jade shadow incense glow!
    cv.p(88, 64, C("glass", 5))
    cv.p(89, 62, C("ibushi", 5))
    cv.p(88, 60, C("ibushi", 4))

    # --------------------------------------------------------------------------
    # C. Central Shadow Sanctum Portal, Split Silk Curtain & Obsidian Stairs
    #    Aligned to entrance slot dx=2..3 (x=32..63), dy=5 (y=80..95)
    # --------------------------------------------------------------------------
    # Deep pitch-shadowed doorway between central pillars (x=37..58, y=47..73)
    cv.rect(37, 47, 58, 73, C("ink", 0))
    # Parted crimson & midnight-navy silk assassin curtains (혈홍 비단 주렴)
    for y in range(47, 68):
        t = (y - 47) / 20.0
        w_curt = max(2, int(round(9 * (1.0 - t * 0.68))))
        # Left drape
        for dx_c in range(w_curt):
            col = C("red", 3 if dx_c == w_curt - 1 else (2 if dx_c % 2 == 0 else 1))
            cv.p(37 + dx_c, y, col)
        # Right drape
        for dx_c in range(w_curt):
            col = C("red", 3 if dx_c == w_curt - 1 else (1 if dx_c % 2 == 0 else 0))
            cv.p(58 - dx_c, y, col)
    # Silver crescent charm hanging in doorway center top
    cv.vline(47, 47, 50, C("cha", 5))
    cv.p(47, 51, C("white", 6))
    cv.p(48, 52, C("white", 6))
    cv.p(47, 53, C("coolwhite", 4))

    # Hanging Wrought-Iron Crimson Shadow Lanterns Flanking Portal (x=31 & x=64, y=45..54)
    for lx in (31, 64):
        cv.vline(lx, 44, 46, C("steel", 3))
        cv.hline(lx - 2, lx + 2, 47, C("kuro", 2))
        cv.rect(lx - 1, 48, lx + 1, 51, C("red", 3))
        cv.p(lx, 49, C("orange", 5))
        cv.hline(lx - 2, lx + 2, 52, C("kuro", 1))
        cv.p(lx, 53, C("red", 4))

    # Stepped Obsidian-Slate Entrance Stairs (x=33..62, y=73..94)
    for sy in (74, 78, 82, 86, 90):
        cv.hline(36, 59, sy, C("ibushi", 4))
        cv.hline(36, 59, sy + 1, C("pavement", 2))
        cv.hline(36, 59, sy + 2, C("kuro", 1))
        cv.hline(36, 59, sy + 3, C("kuro", 0))
    # Stepped dark-slate cheek walls with silver talon finials
    for cx0, cx1 in ((33, 36), (59, 62)):
        cv.rect(cx0, 72, cx1, 93, C("kuro", 1))
        cv.vline(cx0 + 1, 72, 92, C("pavement", 3))
        for fy in (71, 81, 90):
            cv.p(cx0 + 1, fy, C("white", 6))
            cv.p(cx0 + 2, fy + 1, C("ibushi", 4))

    # --------------------------------------------------------------------------
    # D. Steep Midnight-Slate Double-Swept Roof & Silver Crescent-Moon Finial (y=1..41)
    # --------------------------------------------------------------------------
    # Under-eave shadow & crimson bracket teeth
    cv.rect(11, 39, 84, 42, C("kuro", 0))
    for bx in range(15, 82, 5):
        cv.p(bx, 40, C("maple", 3))
        cv.p(bx + 1, 40, C("ibushi", 4))

    # Lower Broad Sweeping Blade Roof (y=24..39, flaring to x=4..91)
    l_xl, l_xr = _draw_midnight_blade_roof(
        cv, y_top=24, y_bot=39, top_half_w=31, bot_half_w=43, cx_mid=cx, flare_tip=7, seed=101
    )
    # Hanging chain-daggers & blood-silk bells under upturned scimitar eaves!
    for ex in (l_xl + 1, l_xr - 1):
        cv.p(ex, 34, C("steel", 4))
        cv.p(ex, 35, C("red", 4))
        cv.p(ex, 36, C("white", 6))  # Tiny dangling silver dagger point!

    # Upper Narrow Assassin Attic Clerestory (y=19..24, x=23..72)
    cv.rect(23, 20, 72, 24, C("kuro", 0))
    for ux in range(27, 70, 6):
        cv.rect(ux, 21, ux + 2, 23, C("maple", 2))
        cv.p(ux + 1, 22, C("red", 4))

    # Upper Steep Midnight-Slate Roof (y=8..20, x=18..77)
    u_xl, u_xr = _draw_midnight_blade_roof(
        cv, y_top=9, y_bot=20, top_half_w=16, bot_half_w=29, cx_mid=cx, flare_tip=6, seed=109
    )

    # Midnight Ridge Spine (용마루, x=30..65, y=7..9) + Blade-Wing Ridge Horns
    cv.rect(31, 7, 64, 9, C("kuro", 1))
    cv.hline(32, 63, 7, C("ibushi", 5))
    for side, fx in ((-1, 31), (1, 64)):
        cv.line(fx, 8, fx + 2 * side, 4, C("ibushi", 6))
        cv.p(fx + 2 * side, 3, C("white", 6))

    # Perched Night-Raven Silhouette on Left Upper Eave Horn (야오/까마귀, x=20..25, y=10..14)
    cv.rect(21, 12, 23, 14, C("kuro", 0))
    cv.rect(22, 10, 24, 12, C("kuro", 1))
    cv.p(25, 11, C("ibushi", 4))  # Sharp raven beak
    cv.p(23, 10, C("red", 4))     # Glowing crimson raven eye!
    cv.p(19, 14, C("kuro", 0))    # Tail feathers
    cv.p(20, 13, C("kuro", 1))

    # Gleaming Silver Crescent-Moon & Shadow-Spire Finial at Peak (x=43..52, y=1..8)
    # Framed by midnight-steel contour so silver crescent pops on BOTH light and dark backgrounds!
    cv.rect(45, 7, 50, 8, C("kuro", 2))
    cv.circle_fill(47, 4, 3.8, C("kuro", 1))
    cv.circle_fill(50, 3, 2.7, TRANSPARENT)
    cv.circle_fill(47, 4, 2.9, C("white", 6))
    cv.circle_fill(49, 3, 2.3, C("kuro", 1))
    cv.circle_fill(50, 3, 1.9, TRANSPARENT)
    cv.p(45, 4, C("coolwhite", 5))
    cv.p(46, 6, C("coolwhite", 5))
    cv.p(48, 6, C("white", 6))
    cv.p(49, 4, C("red", 4))  # Crimson blood-star cradled inside silver crescent!

    # --------------------------------------------------------------------------
    # E. Carved Wuxia Pictogram Plaque (`방식 1`, ZERO text!)
    #    signSlot: dx=1, dy=2, w=4, h=1 -> tile box x=16..79, y=32..47
    #    Plaque centered at x=28..67 (40px wide), y=33..46 (14px tall)
    # --------------------------------------------------------------------------
    px0, py0, px1, py1 = 28, 33, 67, 46
    cv.rect(px0 - 1, py0, px1 + 1, py1 + 1, C("kuro", 0))
    cv.rect(px0, py0, px1, py1, C("maple", 2))
    cv.hline(px0 + 1, px1 - 1, py0, C("ibushi", 6))  # Silver-inlaid top edge
    cv.hline(px0 + 1, px1 - 1, py1, C("maple", 1))
    cv.vline(px0, py0 + 1, py1 - 1, C("ibushi", 4))
    cv.vline(px1, py0 + 1, py1 - 1, C("maple", 3))
    # Sharp silver corner blade studs
    for rvx, rvy in ((px0 + 1, py0 + 1), (px1 - 1, py0 + 1), (px0 + 1, py1 - 1), (px1 - 1, py1 - 1)):
        cv.p(rvx, rvy, C("white", 6))
    cv.rect(px0 + 2, py0 + 2, px1 - 2, py1 - 2, C("ink", 0))

    # LEFT PICTOGRAM (x=33..45, y=35..44): SILVER CRESCENT MOON (은빛 초승달)
    cv.circle_fill(39, 40, 4.1, C("white", 6))
    cv.circle_fill(41, 39, 3.4, C("ink", 0))  # Carve sharp crescent moon inside plaque!
    cv.p(36, 38, C("coolwhite", 4))
    cv.p(36, 42, C("coolwhite", 4))
    cv.p(41, 40, C("red", 4))  # Crimson blood-star glint cradled in crescent

    # Subtle crimson diamond stud between motifs
    cv.p(46, 40, C("maple", 3))

    # RIGHT PICTOGRAM (x=48..63, y=35..44): SILVER THROWING-DAGGER / KUNAI + CRIMSON CORD (비수 암기)
    # Diagonal diamond-leaf silver dagger aimed up-left from (59,42) toward (49,36)
    cv.line(49, 36, 56, 40, C("white", 6))
    cv.line(50, 37, 55, 41, C("coolwhite", 4))
    cv.line(51, 36, 56, 39, C("steel", 5))
    cv.p(48, 36, C("white", 6))  # Needle-sharp kunai tip!
    # Crossguard & wrapped grip + pommel ring at (58,41..60,43)
    cv.line(55, 42, 58, 39, C("cha", 5))
    cv.line(57, 41, 59, 42, C("darkwood", 4))
    cv.circle_ring(60, 43, 0.8, 1.6, C("ibushi", 5))
    # Trailing crimson silk tassel cord!
    cv.p(62, 42, C("red", 4))
    cv.p(63, 41, C("red", 3))
    cv.p(63, 43, C("red", 4))

    return cv


# ==============================================================================
# CLI Entrypoint — Tempfile Staging + Strict Palette/Alpha/Zero-Black Verification
# ==============================================================================
BUILDERS = [
    ("mu-f18-bld-martial-duel-pavilion.png", build_martial_duel_pavilion, (128, 96)),
    ("mu-f18-bld-mechanism-trap-tower.png", build_mechanism_trap_tower, (96, 128)),
    ("mu-f18-bld-shadow-assassin-pavilion.png", build_shadow_assassin_pavilion, (96, 96)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Destination directory for verified 1x PNGs",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to emit 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    with tempfile.TemporaryDirectory(prefix="ogv2_f47_murim_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_ok: list[tuple[Path, str]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: {(cv.w, cv.h)} != {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations > 0
                or rep.alpha_violations > 0
                or rep.pure_black_pixels > 0
            ):
                return 1
            staged_ok.append((stage_path, filename))

        for stage_path, filename in staged_ok:
            dst = out_dir / filename
            shutil.copy2(stage_path, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                im = Image.open(dst).convert("RGBA")
                im4 = im.resize(
                    (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                )
                im4.save(pdir / filename, format="PNG")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
