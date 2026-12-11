#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b04.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b04
Title: 조선소·범선 수리장 돛·목재·역청가마·톱질대 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. pi-w01-shy-hul (4x2 = 64x32, formClass B)
# Half-planked wooden boat hull rib frame resting on heavy timber keel blocks in shipyard.
# ---------------------------------------------------------------------------
def make_shy_hul() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    st = R["steel"]

    # Heavy squared oak shipyard keel blocks & diagonal timber shores along base (y=23..28)
    for kx in (12, 24, 36, 48):
        c.rect(kx, 24, kx + 5, 28, dw[2])
        c.hline(kx, kx + 5, 24, wd[4])
    # Diagonal shoring props holding hull upright
    c.line(16, 20, 11, 28, wd[3])
    c.line(46, 20, 51, 28, wd[3])

    # Rear gunwale stringer & rear curved frame rib tips (3/4 background plane, y=5..17)
    rib_xs = [12, 17, 22, 27, 32, 37, 42, 47, 52]
    c.line(5, 11, 13, 6, wd[3])
    c.hline(13, 51, 6, wd[3])
    c.line(51, 6, 58, 9, wd[3])
    for rx in rib_xs:
        c.line(rx + 1, 6, rx, 17, wd[2])
        c.px(rx + 1, 5, cd[4])  # rear rib horn top

    # Main heavy oak keel beam, curved bow stempost (left x=4..11) & angled sternpost (right x=52..59)
    c.rect(10, 22, 53, 24, ch[3])
    c.hline(10, 53, 22, ch[5])
    # Sweeping curved bow stempost
    c.poly([(4, 9), (6, 9), (11, 22), (9, 24)], ch[5])
    # Slanted sternpost & transom knee
    c.poly([(58, 8), (60, 9), (55, 24), (53, 22)], ch[4])

    # Interior keelson spine visible inside open rib cage (y=17..19)
    c.hline(10, 54, 17, dw[2])
    c.hline(10, 54, 18, wd[3])

    # Nine exposed foreground 3/4 curved oak hull ribs (rising above half-planking!)
    for rx in rib_xs:
        c.vline(rx - 1, 11, 21, cd[5])
        c.vline(rx, 11, 21, fw[3])
        c.px(rx - 1, 10, cd[6])  # sunlit foreground rib horn

    # Foreground sheer clamp rail connecting upper rib tips (y=11..12)
    c.line(5, 10, 12, 12, cd[5])
    c.hline(12, 52, 12, cd[4])
    c.line(52, 12, 58, 9, cd[4])

    # Half-planked lower exterior oak hull strakes fastened across bottom half (x=8..55, y=17..22)
    for py, col_p in ((17, cd[5]), (18, fw[4]), (19, ch[5]), (20, fw[3]), (21, wd[3])):
        x_start = 8 + (21 - py) // 2
        x_end = 55 - (21 - py) // 2
        c.hline(x_start, x_end, py, col_p)
    # Treenail pegs & two forged-iron shipwright C-clamps holding fresh strake!
    for rx in rib_xs:
        c.px(rx, 18, dw[2])
        c.px(rx, 20, dw[2])
    for cx_cl in (22, 42):
        c.rect(cx_cl - 1, 16, cx_cl + 1, 18, st[4])
        c.px(cx_cl, 15, st[5])

    c.shadow_under(10, 54, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-shy-saw (3x2 = 48x32, formClass B)
# Timber carpenter sawhorses supporting fresh oak ship planking, two-man crosscut saw, and wood shavings.
# ---------------------------------------------------------------------------
def make_shy_saw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    st = R["steel"]
    yl = R["yellow"]
    sw = R["straw"]

    # Twin A-frame timber carpenter sawhorses (left x=8..15, right x=32..39, y=15..28)
    for sx in (8, 32):
        c.line(sx + 2, 16, sx, 28, wd[4])
        c.line(sx + 3, 16, sx + 1, 28, cd[4])
        c.line(sx + 5, 16, sx + 7, 28, wd[3])
        c.line(sx + 4, 16, sx + 6, 28, dw[2])
        c.hline(sx + 1, sx + 6, 23, wd[3])  # sawhorse cross-tie
        c.rect(sx + 1, 15, sx + 6, 16, wd[4])

    # Scatter of curled golden sawdust shavings beneath saw kerf on ground (x=21..30, y=25..28)
    for gx, gy, gc in (
        (22, 27, yl[4]), (23, 26, sw[4]), (25, 27, yl[5]),
        (26, 28, cd[4]), (28, 27, yl[4]), (29, 26, sw[5]),
    ):
        c.px(gx, gy, gc)

    # Three long freshly planed 3/4 oak ship hull planks resting across sawhorses (x=3..44, y=8..16)
    c.poly([(6, 8), (43, 8), (44, 14), (3, 14)], cd[5])
    c.hline(6, 43, 8, cd[6])
    # Plank separation seams & wood grain
    c.hline(5, 43, 10, fw[3])
    c.hline(4, 44, 12, fw[3])
    c.hline(3, 44, 15, fw[4])
    c.hline(3, 44, 16, wd[3])
    # Half-sawn dark kerf notch at x=26
    c.vline(26, 11, 16, dw[0])

    # Long steel two-man crosscut saw cutting diagonally across plank kerf (x=22..30, y=3..20)
    # Rear upper wooden vertical handle
    c.vline(23, 3, 6, ch[5])
    c.hline(22, 24, 3, ch[6])
    # Gleaming toothed steel saw blade angled forward-right through plank kerf
    c.line(23, 6, 28, 17, st[5])
    c.line(24, 6, 29, 17, st[4])
    for sy_tooth in range(8, 17, 2):
        tx = 23 + (sy_tooth - 6) // 2
        c.px(tx - 1, sy_tooth, st[6])
    # Foreground lower wooden vertical grip handle
    c.vline(29, 16, 20, ch[5])
    c.hline(28, 30, 20, ch[4])

    c.shadow_under(7, 16, 29, 29, R["stone"][1])
    c.shadow_under(31, 40, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(26, 12, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-shy-tar (2x2 = 32x32, formClass B)
# Squat iron shipwright pitch cauldron simmering hot glossy tar over glowing brick firebox with daubing mop.
# ---------------------------------------------------------------------------
def make_shy_tar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    br = R["brick"]
    st = R["steel"]
    kr = R["kuro"]
    ap = R["asphalt"]
    og = R["orange"]
    yl = R["yellow"]
    cd = R["cedar"]
    sw = R["straw"]

    # Circular smoky brick firebox base (x=6..25, y=19..28)
    c.ellipse(15.5, 26.0, 9.5, 2.8, br[2])
    c.rect(6, 19, 25, 26, br[3])
    for by in (21, 24):
        c.hline(6, 25, by, br[1])
    c.vline(7, 19, 26, br[4])
    c.vline(24, 19, 26, br[1])

    # Arched firebox stoke-hole glowing with red-orange coals (x=12..19, y=22..27)
    c.rect(12, 23, 19, 27, kr[0])
    c.hline(13, 18, 22, kr[1])
    c.rect(13, 25, 18, 27, og[3])
    c.hline(14, 17, 26, og[4])
    c.px(15, 25, yl[4])

    # Squat wide-bellied cast-iron pitch cauldron sitting atop firebox (x=5..26, y=8..21)
    c.ellipse(15.5, 15.5, 10.0, 6.0, kr[2])
    c.ellipse(14.5, 15.0, 8.2, 4.8, kr[3])
    c.ellipse(13.0, 14.0, 5.0, 3.0, st[2])
    # Twin forged-iron side ring handles
    c.rect(4, 13, 5, 16, st[3])
    c.rect(26, 13, 27, 16, kr[2])

    # Thick flanged cast-iron cauldron rim & simmering glossy black tar surface (y=8..13)
    c.ellipse(15.5, 10.5, 9.5, 3.4, st[3])
    c.ellipse(15.5, 10.5, 8.2, 2.5, kr[0])
    # Simmering glossy pitch bubbles & tar sheen inside cauldron
    c.ellipse(13, 10, 2.0, 1.0, ap[2])
    c.px(12, 10, st[5])
    c.px(18, 11, ap[3])
    c.px(17, 11, st[4])
    # Thick black tar drip down front lip of cauldron
    c.vline(11, 13, 17, kr[0])
    c.px(11, 15, st[4])

    # Long-handled wooden pitch-daubing mop resting diagonally out of cauldron (x=17..28, y=2..11)
    c.ellipse(18, 10.5, 2.0, 1.2, sw[2])  # tar-soaked wool mop head
    c.line(18, 10, 27, 3, cd[5])
    c.line(19, 10, 28, 3, cd[3])

    c.shadow_under(6, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline firebox ember core & glossy hot-tar specular glints
    c.px_if_opaque(15, 26, R["white"][6])
    c.px_if_opaque(16, 26, yl[5])
    c.px_if_opaque(14, 26, og[5])
    c.px_if_opaque(12, 10, st[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-shy-sal (3x2 = 48x32, formClass B)
# Wide sailmaker workbench draped with cream stitched canvas sailcloth, brass grommets, and twine.
# ---------------------------------------------------------------------------
def make_shy_sal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    kn = R["kinari"]
    sw = R["straw"]
    yl = R["yellow"]
    rt = R["rooftile"]
    rd = R["red"]
    st = R["steel"]

    # Sturdy timber sailmaker's loft table legs & lower shelf holding spare canvas roll (y=17..28)
    for lx in (6, 40):
        c.rect(lx, 17, lx + 2, 28, wd[3])
        c.vline(lx, 17, 28, cd[4])
    c.hline(8, 40, 24, wd[3])
    c.hline(8, 40, 25, dw[2])
    # Rolled spare cream canvas bolt on lower shelf (x=18..36, y=21..24)
    c.rect(18, 21, 36, 23, cr[4])
    c.hline(18, 36, 21, cr[6])
    c.ellipse(36, 22, 1.2, 1.5, sw[3])

    # 3/4 Wide timber workbench top (x=4..43, y=7..17)
    c.poly([(6, 7), (41, 7), (43, 15), (4, 15)], fw[4])
    c.hline(6, 41, 7, cd[5])
    c.rect(4, 16, 43, 17, wd[3])

    # Heavy stitched cream ship-sailcloth spread over left/center table & draping down front (x=6..33, y=7..25)
    c.poly([(8, 7), (32, 7), (33, 15), (6, 15)], cr[5])
    c.hline(9, 31, 7, cr[6])
    # Front draping pleated folds of sail canvas hanging past table edge (x=7..26, y=15..24)
    c.poly([(7, 15), (27, 15), (25, 24), (8, 22)], cr[4])
    for fx in (11, 16, 21):
        c.vline(fx, 16, 22, kn[2])
        c.vline(fx + 1, 16, 23, cr[6])
    # Stitched panel seams across sailcloth + crimson bolt-rope hem + gleaming brass grommets!
    c.line(14, 7, 13, 22, sw[3])
    c.line(22, 7, 21, 23, sw[3])
    c.line(31, 7, 32, 15, rd[3])  # crimson-stitched leech rope
    for gy_g, gx_g in ((9, 30), (12, 31), (15, 31), (21, 10), (22, 18), (23, 24)):
        c.px(gx_g, gy_g, rt[5])

    # Right end of workbench: golden hemp sail-twine spool, steel sail-shears & palm (x=35..41, y=6..14)
    c.rect(35, 7, 37, 10, yl[4])
    c.hline(35, 37, 7, cd[5])
    c.line(36, 10, 32, 12, sw[4])  # trailing sewing twine
    # Steel sailmaker's shears
    c.line(37, 13, 41, 11, st[5])
    c.line(37, 12, 41, 13, st[4])
    c.px(36, 13, st[3])

    c.shadow_under(5, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(31, 12, yl[5])
    c.px_if_opaque(18, 22, yl[5])
    c.px_if_opaque(39, 12, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-shy-lum (4x2 = 64x32, formClass B)
# Stacked rack of long seasoned oak ship timbers and tapered pine spar masts bound with rope.
# ---------------------------------------------------------------------------
def make_shy_lum() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]

    # Three transverse dark-timber dunnage skids resting on shipyard ground (y=25..28)
    for sx in (11, 30, 49):
        c.rect(sx, 25, sx + 3, 28, dw[2])
        c.vline(sx, 25, 28, wd[4])

    def draw_oak_baulk(x0: int, x1: int, y_top: int, h_face: int, top_c: RGBA, face_c: RGBA, end_c: RGBA) -> None:
        # 3/4 long squared ship timber beam with visible top plane, front elevation & squared right end-grain
        c.poly([(x0 + 2, y_top), (x1, y_top), (x1 - 2, y_top + 2), (x0, y_top + 2)], top_c)
        c.rect(x0, y_top + 3, x1 - 2, y_top + 2 + h_face, face_c)
        c.hline(x0, x1 - 2, y_top + 2 + h_face, dw[2])
        # Right squared end-grain face
        c.poly(
            [(x1 - 2, y_top + 2), (x1, y_top), (x1, y_top + h_face), (x1 - 2, y_top + 2 + h_face)],
            end_c,
        )
        c.px(x1 - 1, y_top + 2, wd[3])  # end-grain heartwood ring

    # Bottom tier of 2 heavy seasoned oak keel baulks (y=18..25)
    draw_oak_baulk(5, 58, 17, 3, cd[4], wd[3], cd[5])
    draw_oak_baulk(4, 57, 20, 4, fw[4], ch[4], fw[5])

    # Middle tier of 2 seasoned oak ship timbers (y=12..19)
    draw_oak_baulk(7, 56, 12, 3, cd[5], wd[4], cd[6])
    draw_oak_baulk(6, 55, 15, 4, fw[5], wd[3], cd[5])

    # Top tier: Two long cylindrical tapered pale-pine spar masts (x=4..60, y=5..14)
    # Rear pine spar
    for x in range(8, 60):
        taper = 1 if x > 48 else 0
        c.vline(x, 6 + taper, 9, sw[4])
        c.px(x, 6 + taper, cr_hi := R["cream"][5])
    # Foreground pine spar mast
    for x in range(5, 59):
        taper = 1 if x > 46 else 0
        c.vline(x, 9 + taper, 13, cd[5])
        c.px(x, 9 + taper, cd[6])
        c.px(x, 13, wd[3])
    c.ellipse(58, 11, 1.2, 1.8, sw[5])  # circular pine mast end-grain

    # Twin heavy braided hemp rope lashings binding the entire timber & spar stack (x=18..20 and x=43..45)
    for rx in (18, 43):
        c.rect(rx, 6, rx + 2, 25, sw[3])
        c.vline(rx, 6, 25, yl[4])
        c.vline(rx + 2, 6, 25, wd[2])

    c.shadow_under(5, 57, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)
    _ = cr_hi
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-shy-bch (3x2 = 48x32, formClass B)
# Heavy timber shipwright workbench lined with wood planes, caulking mallets, chisels, and oak pegs.
# ---------------------------------------------------------------------------
def make_shy_bch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    mp = R["maple"]
    st = R["steel"]
    yl = R["yellow"]
    sw = R["straw"]

    # Heavy oak workbench legs & lower tool storage shelf (x=5..42, y=16..28)
    for lx in (6, 39):
        c.rect(lx, 16, lx + 3, 28, wd[3])
        c.vline(lx, 16, 28, cd[4])
    c.rect(10, 23, 38, 25, wd[3])
    c.hline(10, 38, 23, fw[4])
    # Coiled oakum caulking hemp & iron pitch pot on lower shelf
    c.ellipse(17, 22, 3.2, 1.6, sw[4])
    c.rect(28, 20, 32, 23, R["kuro"][2])
    c.hline(28, 32, 20, st[4])

    # Thick 3/4 butcher-block shipwright bench top (x=4..43, y=7..16)
    c.poly([(6, 7), (41, 7), (43, 14), (4, 14)], fw[4])
    c.hline(6, 41, 7, cd[5])
    # Recessed rear tool trough along back of bench
    c.hline(8, 39, 9, wd[2])
    # Thick front bench slab apron + square bench-dog holes
    c.rect(4, 15, 43, 17, ch[4])
    c.hline(4, 43, 15, fw[5])
    for dh_x in (16, 24, 32):
        c.px(dh_x, 13, dw[1])

    # Front-left wooden carpenter's leg-vise & T-screw handle (x=8..13, y=15..23)
    c.rect(9, 15, 12, 22, ch[5])
    c.hline(7, 13, 19, cd[5])  # wooden screw T-bar
    c.px(10, 19, st[4])

    # Tools arrayed on 3/4 workbench surface:
    # 1) Wooden jack-plane with angled steel iron & curling golden wood shaving (x=10..17, y=9..13)
    c.rect(10, 10, 16, 12, ch[5])
    c.hline(10, 16, 10, ch[6])
    c.line(13, 11, 14, 8, st[5])  # plane blade iron
    c.px(12, 9, yl[5])            # fresh curled wood shaving!

    # 2) Long-headed shipwright's T-caulking mallet (x=20..25, y=9..14)
    c.rect(20, 9, 25, 11, wd[4])
    c.vline(20, 9, 11, st[4])     # iron mallet rings
    c.vline(25, 9, 11, st[4])
    c.vline(22, 11, 14, cd[5])    # mallet handle

    # 3) Three graduated steel-bladed wood chisels (x=28..34, y=8..13)
    for cx_ch in (28, 31, 34):
        c.vline(cx_ch, 8, 10, mp[3])  # turned handle
        c.vline(cx_ch, 11, 13, st[5])

    # 4) Pile of carved oak treenail hull pegs on right (x=37..40, y=10..13)
    c.line(37, 11, 40, 11, cd[6])
    c.line(37, 12, 40, 13, fw[5])

    c.shadow_under(5, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(31, 12, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-shy-fig (2x3 = 32x48, formClass B)
# Partially gilded carved wooden mermaid galleon figurehead propped upright on a shipyard cradle.
# ---------------------------------------------------------------------------
def make_shy_fig() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    rt = R["rooftile"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]

    # Heavy bolted A-frame shipyard carving cradle base (x=4..26, y=32..44)
    c.poly([(6, 39), (24, 39), (26, 42), (4, 42)], wd[4])
    c.rect(4, 43, 26, 44, dw[2])
    # Diagonal timber support struts bracing figurehead upright
    c.line(6, 41, 13, 30, wd[4])
    c.line(7, 41, 14, 30, cd[4])
    c.line(24, 41, 17, 29, wd[3])
    c.line(23, 41, 16, 29, dw[2])

    # Small gilder's gold-paint pot & brush sitting on right corner of cradle (x=22..25, y=38..42)
    c.rect(22, 39, 25, 42, R["kuro"][2])
    c.hline(22, 25, 39, rt[5])  # gold leaf paint inside pot
    c.line(24, 39, 26, 36, cd[5])

    # Carved wooden galleon prow scroll & partially gilded Mermaid Figurehead (x=7..23, y=4..38)
    # Lower carved mahogany stem-scroll pedestal & coiled mermaid tail fin (y=24..38)
    c.poly([(12, 27), (19, 26), (20, 38), (11, 38)], ch[3])
    c.ellipse_ring(14, 35, 3.0, 2.5, ch[5], 24)  # carved volute scroll

    # Coiled scaled turquoise-and-gold mermaid tail curving up from scroll (x=12..22, y=19..32)
    c.poly([(13, 19), (18, 19), (20, 26), (16, 31), (13, 27)], tl[3])
    for sy in range(20, 29, 2):
        c.px(14, sy, tl[4])
        c.px(16, sy + 1, rt[5])  # partial gold-leaf scale flecks!
    # Bifurcated mermaid tail flukes flaring right (x=18..23, y=27..32)
    c.poly([(17, 29), (22, 27), (21, 30)], tl[4])
    c.poly([(17, 30), (23, 32), (19, 32)], tl[2])

    # Carved cedar & freshly gilded upper mermaid torso, flowing golden hair & outstretched arms (y=4..19)
    # Flowing golden-gilded hair streaming back to the right (x=13..21, y=5..15)
    c.poly([(12, 5), (19, 7), (21, 13), (15, 14), (12, 10)], rt[5])
    c.line(13, 6, 19, 9, yl[4])
    c.line(14, 9, 20, 12, rt[4])
    # Golden sea-star tiara crown
    c.px(12, 4, yl[5])
    c.px(13, 4, rt[6])

    # Carved warm cedar face & torso leaning heroically forward-left (x=9..16, y=6..19)
    c.rect(11, 6, 14, 9, cd[5])
    c.px(11, 6, cd[6])
    # Outstretched carved arms holding a gilded sea-shell / lantern forward at (7..10, 11..14)
    c.line(12, 11, 8, 13, cd[5])
    c.line(13, 12, 9, 14, fw[4])
    c.rect(7, 11, 8, 13, rt[6])  # gilded conch/star held at prow tip!
    # Torso with freshly gilded gold-leaf bodice above raw carved cedar waist
    c.rect(12, 10, 16, 14, rt[5])
    c.vline(12, 10, 14, yl[4])
    c.rect(12, 15, 16, 18, cd[4])  # unpainted carved wood waist transition!
    c.px(14, 11, rd[4])            # crimson ruby brooch on chest

    c.shadow_under(4, 26, 45, 45, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(7, 12, R["white"][6])
    c.px_if_opaque(12, 4, R["white"][6])
    c.px_if_opaque(13, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-shy-rop (2x2 = 32x32, formClass B)
# Oversized wooden cable reel drum wound thick with golden manila ship rigging hawser.
# ---------------------------------------------------------------------------
def make_shy_rop() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    sw = R["straw"]
    yl = R["yellow"]
    rt = R["rooftile"]

    # Timber wheel-chock cradle blocks at bottom (x=5..26, y=25..28)
    c.rect(5, 25, 26, 28, dw[2])
    c.hline(5, 26, 25, wd[4])

    # Right rear circular wooden reel flange (cx=23, cy=15, rx=3.2, ry=10.2)
    c.ellipse(23.0, 15.0, 3.2, 10.2, wd[3])
    c.ellipse(23.0, 15.0, 2.3, 8.8, wd[4])
    c.px(25, 15, st[4])  # right iron axle tip

    # Thick cylindrical core wound dense with 6 coils of golden manila hawser (x=9..22, y=6..24)
    for x in range(9, 23):
        coil_idx = (x - 9) // 2
        is_groove = (x - 9) % 2 == 1
        for y in range(6, 25):
            if y <= 8:
                col = yl[5] if not is_groove else rt[5]
            elif y <= 16:
                col = yl[4] if not is_groove else sw[4]
            elif y <= 21:
                col = sw[3] if not is_groove else yl[2]
            else:
                col = yl[2] if not is_groove else yl[1]
            # Diagonal rope strand twist
            if (x + y + coil_idx) % 4 == 0 and 8 < y < 22:
                col = sw[5] if y < 15 else sw[2]
            c.px(x, y, col)

    # Left foreground circular cross-planked wooden reel flange (cx=8, cy=15, rx=3.5, ry=10.2)
    c.ellipse(8.0, 15.0, 3.5, 10.2, wd[3])
    c.ellipse(7.8, 15.0, 2.7, 9.0, cd[4])
    # Planked cross-seams & forged iron axle hub plate on left flange
    c.hline(6, 10, 11, wd[2])
    c.hline(6, 10, 19, wd[2])
    c.vline(8, 7, 23, cd[5])
    c.rect(7, 14, 9, 16, kr[2])
    c.px(6, 15, st[5])  # protruding iron spindle

    # Loose golden hawser tail paying out across lower-right dock (x=15..28, y=25..28)
    c.line(15, 24, 27, 27, yl[4])
    c.line(15, 25, 27, 28, sw[3])
    c.px(28, 27, sw[5])

    c.shadow_under(5, 27, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-shy-lad (2x3 = 32x48, formClass B)
# Tall paint-flecked wooden shipyard scaling ladder with a tin of crimson hull paint hooked to a rung.
# ---------------------------------------------------------------------------
def make_shy_lad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    cr = R["cream"]

    # Rear hinged A-frame support legs (darker wood for 3/4 depth, x=15..25, y=6..43)
    c.line(13, 5, 20, 42, wd[2])
    c.line(18, 5, 25, 42, dw[2])
    c.hline(16, 21, 24, st[3])  # iron folding spreader bar

    # Front inclined twin wooden ladder stiles (left stile x=6..12, right stile x=13..19, y=3..44)
    for step in range(42):
        y = 3 + step
        xl = 11 - int(step * 0.13)
        xr = 18 - int(step * 0.13)
        c.px(xl, y, cd[5])
        c.px(xl + 1, y, wd[4])
        c.px(xr, y, cd[4])
        c.px(xr + 1, y, wd[3])

    # Seven horizontal wooden rungs + realistic white & crimson hull-paint splatters!
    for idx_r, ry in enumerate((8, 13, 18, 23, 28, 33, 38)):
        step = ry - 3
        xl = 11 - int(step * 0.13) + 1
        xr = 18 - int(step * 0.13)
        c.hline(xl, xr, ry, cd[5])
        c.hline(xl, xr, ry + 1, wd[3])
        if idx_r in (1, 3):
            c.px(xl + 2, ry, rd[4])  # crimson paint splatter
        elif idx_r in (2, 5):
            c.px(xr - 2, ry, cr[6])  # white lead hull-paint fleck

    # Paint splatters on left stile
    c.px(9, 20, rd[4])
    c.px(8, 26, cr[5])

    # Cylindrical tin bucket of vivid crimson hull paint hooked to middle-right rung (x=18..24, y=16..26)
    c.vline(21, 16, 18, st[4])  # iron S-hook & wire bail
    c.rect(19, 19, 24, 25, st[3])
    c.vline(19, 19, 25, st[5])
    c.vline(24, 19, 25, kr[2])
    # Brimming crimson paint surface & red paint drip down front of tin!
    c.hline(19, 24, 19, rd[4])
    c.hline(20, 23, 18, rd[3])
    c.vline(21, 20, 23, rd[3])
    c.px(21, 20, rd[5])
    # Wooden paintbrush handle sticking out of paint tin
    c.line(22, 18, 25, 15, cd[5])

    c.shadow_under(5, 15, 44, 45, R["stone"][1])
    c.shadow_under(19, 26, 43, 43, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(20, 21, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-shy-shv (3x2 = 48x32, formClass B, decal=True)
# Flat golden-tan scatter of curled wood shavings and sawdust across shipyard ground.
# ---------------------------------------------------------------------------
def make_shy_shv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fw = R["floorwood"]
    cd = R["cedar"]
    wd = R["wood"]
    sw = R["straw"]
    yl = R["yellow"]
    ch = R["cha"]

    # Organic scattered golden sawdust & chip bed (FLAT FLOOR DECAL — zero box outline/shadow)
    patches = [
        (23.0, 16.0, 14.5, 8.2),
        (14.0, 14.0, 8.0, 5.5),
        (33.0, 18.0, 8.5, 5.2),
    ]
    for y in range(5, 27):
        for x in range(5, 43):
            d_min = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in patches)
            jitter = 0.15 * ((x * 7 + y * 11) % 5 - 2) / 2.0
            if d_min + jitter <= 0.92:
                h_pick = (x * 13 + y * 5) % 6
                if d_min > 0.68:
                    if h_pick in (0, 1, 2):
                        c.px(x, y, cd[4])
                else:
                    col = sw[4] if h_pick in (0, 1) else (fw[4] if h_pick in (2, 3) else cd[5])
                    c.px(x, y, col)

    # Outer stray sawdust flecks
    for fx, fy in ((6, 11), (8, 22), (19, 6), (38, 10), (41, 22), (28, 25)):
        c.px(fx, fy, sw[4])

    # Crisp C-curled golden wood planing ribbons scattered on top
    curls = [
        (11, 13), (16, 10), (20, 15), (25, 12), (29, 17),
        (35, 15), (15, 20), (23, 21), (32, 21), (26, 9),
    ]
    for cx_r, cy_r in curls:
        c.px(cx_r - 1, cy_r, yl[5])
        c.px(cx_r, cy_r - 1, yl[4])
        c.px(cx_r + 1, cy_r, sw[5])
        c.px(cx_r, cy_r, ch[5])  # inner curl shadow

    # Two small diagonal triangular oak offcut scrap blocks
    c.poly([(13, 17), (17, 16), (16, 19)], wd[4])
    c.px(14, 17, cd[5])
    c.poly([(31, 12), (35, 11), (34, 14)], ch[5])
    c.px(32, 12, yl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-shy-hul", 4, 2, "Class B", make_shy_hul),
    ("pi-w01-shy-saw", 3, 2, "Class B", make_shy_saw),
    ("pi-w01-shy-tar", 2, 2, "Class B", make_shy_tar),
    ("pi-w01-shy-sal", 3, 2, "Class B", make_shy_sal),
    ("pi-w01-shy-lum", 4, 2, "Class B", make_shy_lum),
    ("pi-w01-shy-bch", 3, 2, "Class B", make_shy_bch),
    ("pi-w01-shy-fig", 2, 3, "Class B", make_shy_fig),
    ("pi-w01-shy-rop", 2, 2, "Class B", make_shy_rop),
    ("pi-w01-shy-lad", 2, 3, "Class B", make_shy_lad),
    ("pi-w01-shy-shv", 3, 2, "Class B (decal)", make_shy_shv),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (13, 23, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b04 Shipyard Hull, Tar Cauldron & Sails (4x QA | pirate-isles.json)",
        fill=(235, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 244
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 62, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 86, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 86, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 60, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
