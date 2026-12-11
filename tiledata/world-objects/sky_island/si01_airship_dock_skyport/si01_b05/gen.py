#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b05.

Slug: si01_airship_dock_skyport / Batch: si01_b05
Title: 천공 글라이더·열기구·구름 보트·비행 장비 거치대 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. si-w01-fly-gld (4x3 = 64x48, Class B)
# Lightweight cream-and-gold winged personal sky-glider resting on a wooden launch stand.
# ---------------------------------------------------------------------------
def make_fly_gld() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    wh = R["white"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    bl = R["blue"]
    kr = R["kuro"]

    # Sturdy 3/4 cedar launch cradle stand beneath center (x=18..45, y=33..43)
    # 5px 3/4 slatted top deck (y=33..37) + 5px front timber beam (y=38..42)
    c.chamfer_rect(18, 33, 45, 37, 1, cd[4])
    c.hline(19, 44, 37, cd[6])
    c.rect(18, 38, 45, 42, wd[2])
    c.hline(18, 45, 38, wd[1])
    # Twin angled cedar cradle posts gripping the glider keel & control bar
    for sx in (22, 40):
        c.rect(sx, 24, sx + 2, 36, fw[3])
        c.vline(sx, 24, 36, cd[5])
    # Triangular brass pilot control A-bar hanging below glider keel (x=27..36, y=24..34)
    c.line(31, 22, 27, 32, og[4])
    c.line(32, 22, 36, 32, og[3])
    c.hline(27, 36, 32, ch[4])

    # Sweeping gull-wing feathered wingspan in 3/4 top-down view (x=3..60, y=9..28)
    # Left wing polygon
    c.poly([(31, 10), (16, 11), (3, 18), (6, 24), (19, 22), (31, 21)], cr[4])
    c.poly([(31, 11), (16, 12), (5, 18), (8, 22), (19, 20), (31, 19)], wh[5])
    # Right wing polygon
    c.poly([(32, 10), (47, 11), (60, 18), (57, 24), (44, 22), (32, 21)], cr[4])
    c.poly([(32, 11), (47, 12), (58, 18), (55, 22), (44, 20), (32, 19)], wh[5])

    # Layered feather rib seams & azure wingtip chevrons on both wings
    for fx in range(8, 29, 4):
        c.line(fx, 13, fx - 2, 22, cr[3])
        c.line(fx + 1, 13, fx - 1, 21, wh[6])
    for fx in range(35, 56, 4):
        c.line(fx, 13, fx + 2, 22, cr[3])
        c.line(fx - 1, 13, fx + 1, 21, wh[6])
    # Sky-blue squadron chevrons near wingtips
    c.poly([(9, 15), (13, 13), (11, 22), (7, 22)], bl[4])
    c.poly([(54, 15), (50, 13), (52, 22), (56, 22)], bl[4])

    # Gilded brass leading-edge wing spars sweeping from nose outward
    c.thick_line(31, 10, 16, 11, 1, og[4])
    c.thick_line(16, 11, 4, 18, 1, og[4])
    c.thick_line(32, 10, 47, 11, 1, og[3])
    c.thick_line(47, 11, 59, 18, 1, og[3])

    # Central cedar keel & fanned feathered V-tail stabilizer at aft (x=23..40, y=7..35)
    c.poly([(31.5, 25), (23, 33), (28, 35), (31.5, 31), (35, 35), (40, 33)], wh[5])
    c.line(31, 26, 24, 33, og[4])
    c.line(32, 26, 39, 33, og[3])
    # Cedar fuselage spine & gleaming brass nose cone (y=7..28)
    c.rect(30, 9, 33, 28, fw[3])
    c.vline(31, 9, 28, cd[5])
    c.poly([(31.5, 6), (34, 10), (29, 10)], og[4])

    c.outline_silhouette(kr[0], 1, 4, 62, 44)
    # Cast wing shadows on ground flanking the wooden stand
    c.shadow_ellipse(13.0, 41.0, 8.0, 2.0, R["asphalt"][1])
    c.shadow_ellipse(50.0, 41.0, 8.0, 2.0, R["asphalt"][1])
    c.shadow_under(19, 46, 43, 44, R["asphalt"][1])

    # Post-outline sunlit gold leading-edge & nose highlights
    c.px(31, 7, yl[5])
    c.hline(17, 29, 10, yl[5])
    c.hline(34, 45, 10, yl[4])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-fly-bal (3x4 = 48x64, Class A)
# Woven wicker gondola tethered below the lower pastel-blue-and-gold striped balloon skirt.
# ---------------------------------------------------------------------------
def make_fly_bal() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sw = R["straw"]
    ea = R["earth"]
    wd = R["wood"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]
    kr = R["kuro"]

    # Upper half (x=4..43, y=2..28): Swelling lower skirt of striped sky-blue, cream & gold balloon!
    for y in range(2, 27):
        t = (y - 2) / 24.0
        half_w = int(round(19.5 - 7.5 * (t ** 1.4)))
        xl = int(round(23.5 - half_w))
        xr = int(round(23.5 + half_w))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            u = (x - xl) / span  # 0.0 left -> 1.0 right
            gore = int(u * 7.0)  # 7 vertical balloon gores
            lit = u < 0.62
            if gore in (0, 3, 6):
                col = bl[5] if (u < 0.25) else (bl[4] if lit else bl[2])
            elif gore in (1, 5):
                col = wh[6] if (u < 0.35) else (wh[5] if lit else cw[3])
            else:
                col = yl[5] if (u < 0.32) else (og[4] if lit else og[2])
            c.px(x, y, col)
    # Horizontal gold neck band & scalloped balloon throat skirt (x=11..36, y=25..28)
    c.hline(12, 35, 25, og[4])
    c.hline(12, 35, 26, ch[3])
    for sx in range(12, 35, 4):
        c.rect(sx, 27, sx + 2, 28, bl[4] if ((sx // 4) % 2 == 0) else wh[5])

    # Four taut rigging cables & central glowing cyan-gold aether burner (y=28..41)
    c.line(13, 28, 14, 41, sl[4])
    c.line(17, 28, 17, 41, sl[3])
    c.line(30, 28, 30, 41, sl[3])
    c.line(34, 28, 33, 41, sl[2])
    # Suspended brass burner coil & radiant cyan-amber flame (cx=23.5, y=31..37)
    c.rect(21, 34, 26, 36, og[3])
    c.rect(22, 31, 25, 34, tl[4])
    c.px(23, 30, og[5])

    # Lower half: Woven honey-wicker passenger gondola basket (x=13..34, y=40..58)
    # 6px deep 3/4 padded suede-rimmed basket opening (y=40..45)
    c.chamfer_rect(13, 40, 34, 45, 2, ch[4])
    c.rect(15, 41, 32, 44, wd[1])  # dark open gondola interior
    c.hline(14, 33, 40, ch[6])
    c.hline(14, 33, 45, ch[7])     # padded front rim highlight

    # Woven crisscross wicker gondola front & side walls (x=14..33, y=46..58)
    c.rect(14, 46, 33, 58, ea[2])
    for wy in range(47, 58):
        for wx in range(15, 33):
            if (wx + wy) % 2 == 0:
                c.px(wx, wy, sw[4] if wx < 26 else ea[3])
            else:
                c.px(wx, wy, ea[1] if wx >= 26 else ch[4])
    c.hline(14, 33, 52, ch[3])  # mid-basket reinforcement belt

    # Hanging canvas ballast sandbags on left & right gondola rim (y=45..52)
    for bx in (11, 34):
        c.rect(bx, 47, bx + 2, 51, sw[4])
        c.px(bx + 1, 46, og[4])

    # Taut cream mooring tether lines anchoring gondola to iron dock rings (y=56..60)
    c.line(14, 56, 9, 60, sw[4])
    c.line(33, 56, 38, 60, sw[3])
    c.px(8, 60, sl[4])
    c.px(39, 60, sl[4])

    c.outline_silhouette(kr[0], 2, 0, 45, 61)
    c.shadow_under(13, 36, 59, 61, R["asphalt"][1])

    # Post-outline glowing cyan-gold burner flame
    c.px(23, 32, wh[6])
    c.px(24, 32, tl[5])
    c.px(23, 30, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-fly-skf (4x2 = 64x32, Class B)
# Sleek curved white-and-blue wooden cloud-runner skiff with twin brass side thrusters.
# ---------------------------------------------------------------------------
def make_fly_skf() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    kr = R["kuro"]

    # Rear port-side brass thruster pod peeking above upper-right gunwale (x=38..48, y=6..9)
    c.rect(38, 6, 47, 8, ch[3])
    c.hline(38, 47, 6, og[4])
    c.vline(48, 6, 8, tl[4])

    # Sleek 10px deep 3/4 skiff deck & open mahogany cockpit (x=4..58, y=8..17)
    deck_pts = [(4, 13), (14, 8), (53, 8), (58, 12), (55, 17), (13, 17)]
    c.poly(deck_pts, wh[5])
    # Sky-blue foredeck racing stripe & brass bowsprit tip (x=4..22)
    c.poly([(7, 13), (15, 10), (22, 10), (22, 15), (14, 15)], bl[4])
    c.poly([(3, 13), (8, 11), (8, 15)], og[4])  # gleaming brass bow ram

    # Recessed 3/4 open mahogany single-seat cockpit (x=23..43, y=10..16)
    c.rect(23, 10, 43, 15, wd[1])
    c.frame(23, 10, 43, 15, br[4])
    # Tan leather pilot bucket seat & brass steering column inside cockpit
    c.rect(36, 11, 40, 14, ch[5])
    c.vline(27, 11, 14, og[4])
    # Swept cyan-glass windscreen at front of cockpit (x=20..24, y=6..14)
    c.poly([(20, 11), (23, 6), (25, 7), (23, 15)], gl[5])
    c.line(21, 10, 23, 6, wh[6])

    # Swept azure-and-gold tailfin rudder at right stern (x=51..59, y=4..11)
    c.poly([(51, 9), (57, 4), (59, 5), (56, 11)], bl[4])
    c.line(52, 8, 57, 4, og[4])

    # Curved white-and-azure hull front elevation (x=5..57, y=17..23)
    hull_pts = [(4, 14), (13, 17), (55, 17), (58, 13), (55, 21), (48, 23), (15, 23), (8, 20)]
    c.poly(hull_pts, cw[4])
    c.hline(13, 55, 17, wh[6])  # crisp hull sheer highlight
    c.hline(12, 54, 20, bl[4])  # azure hull stripe
    c.hline(15, 49, 22, nv[2])  # deep navy keel shadow

    # Foreground starboard gleaming brass side-thruster pod (x=35..48, y=17..23)
    c.ellipse(35.5, 20.0, 2.0, 2.5, og[4])  # brass intake cone
    c.rect(36, 18, 46, 22, ch[3])
    c.hline(36, 46, 18, og[4])
    c.hline(37, 45, 19, yl[4])
    # Glowing cyan aether jet exhaust nozzle at right end of thruster (x=47..49, y=18..22)
    c.rect(47, 18, 48, 22, tl[4])

    c.outline_silhouette(kr[0], 1, 2, 61, 25)
    # Hover drop-shadow floating beneath the cloud-runner skiff!
    c.shadow_ellipse(32.0, 28.0, 23.0, 2.0, R["asphalt"][1])

    # Post-outline glowing cyan jet exhaust & gold bow/thruster highlights
    c.px(48, 19, wh[6])
    c.px(48, 20, tl[5])
    c.px(49, 20, gl[6])
    c.px(5, 13, yl[5])
    c.hline(37, 43, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-fly-jet (2x3 = 32x48, Class A)
# Brass hangar rack holding winged personal aether thruster packs and aviator helmets.
# ---------------------------------------------------------------------------
def make_fly_jet() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    kr = R["kuro"]

    # 3/4 cedar-and-brass hangar base platform (x=4..27, y=36..44)
    # 5px 3/4 top deck (y=36..40) + 4px front plinth (y=41..44)
    c.chamfer_rect(4, 36, 27, 40, 1, cd[4])
    c.hline(5, 26, 40, cd[6])
    c.rect(4, 41, 27, 44, wd[2])
    c.hline(4, 27, 41, wd[1])

    # Twin upright brass stanchion poles & horizontal mounting bar (x=6..25, y=10..38)
    for px_x in (6, 24):
        c.rect(px_x, 10, px_x + 1, 38, ch[3])
        c.vline(px_x, 10, 38, og[4])
    c.hline(7, 24, 21, og[3])

    # Upper 5px 3/4 shelf (x=5..26, y=8..13) holding twin aviator helmets
    c.chamfer_rect(5, 8, 26, 12, 1, fw[4])
    c.hline(6, 25, 12, cd[6])
    c.hline(5, 26, 13, wd[2])

    # Twin russet-leather aviator helmets with cyan brass goggles perched on top shelf (cx=11, 20)
    for hx in (11, 20):
        c.ellipse(hx, 7.5, 3.2, 3.2, ak[4])
        c.ellipse(hx - 0.5, 6.8, 2.2, 2.0, ak[5])
        # Goggle strap & twin cyan goggle lenses on helmet brow
        c.hline(hx - 3, hx + 3, 8, ch[2])
        c.px(hx - 1, 8, tl[5])
        c.px(hx + 1, 8, tl[5])

    # Twin personal winged brass aether jetpacks hung side-by-side (cx=11, 20, y=17..34)
    for jx in (11, 20):
        # Folded cream-and-gold stabilizer winglets flanking pack
        c.poly([(jx - 4, 20), (jx - 2, 19), (jx - 2, 27), (jx - 4, 29)], wh[5])
        c.poly([(jx + 4, 20), (jx + 2, 19), (jx + 2, 27), (jx + 4, 29)], wh[4])
        # Twin vertical brass thruster cylinders
        c.rect(jx - 2, 18, jx - 1, 30, og[4])
        c.rect(jx + 1, 18, jx + 2, 30, og[3])
        # Central glowing cyan aether core cell & bottom thruster nozzles
        c.rect(jx - 1, 21, jx + 1, 26, tl[4])
        c.px(jx - 2, 31, kr[2])
        c.px(jx + 2, 31, kr[2])
        # Leather harness loops dangling below pack
        c.vline(jx - 1, 30, 34, ch[3])
        c.vline(jx + 1, 30, 34, ch[3])

    c.outline_silhouette(kr[0], 2, 3, 29, 45)
    c.shadow_under(5, 28, 45, 46, R["asphalt"][1])

    # Post-outline cyan fuel-core & goggle glints + gold thruster highlights
    for jx in (11, 20):
        c.px(jx, 22, wh[6])
        c.px(jx, 24, tl[5])
        c.px(jx - 2, 18, yl[5])
        c.px(jx - 1, 8, gl[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-fly-par (2x3 = 32x48, Class A)
# Timber wall-frame rack hung with packed silk sky-chutes, goggles, and leather harnesses.
# ---------------------------------------------------------------------------
def make_fly_par() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    sw = R["straw"]
    tl = R["teal"]
    kr = R["kuro"]

    # Free-standing 3/4 cedar gear locker rack (x=4..27, y=5..44)
    # 5px 3/4 bottom boot/rope platform (y=36..40) + 4px front plinth (y=41..44)
    c.chamfer_rect(4, 36, 27, 40, 1, cd[4])
    c.hline(5, 26, 40, cd[6])
    c.rect(4, 41, 27, 44, wd[2])
    # Slatted timber backboard & upright side posts (x=5..26, y=10..37)
    c.rect(5, 10, 26, 37, wd[2])
    c.rect(7, 11, 24, 36, fw[2])
    for vx in (11, 16, 20):
        c.vline(vx, 11, 36, wd[1])

    # 6px 3/4 overhanging cedar top hood (x=4..27, y=5..10)
    c.chamfer_rect(4, 5, 27, 9, 1, fw[4])
    c.hline(5, 26, 5, cd[5])
    c.hline(4, 27, 9, cd[6])
    c.hline(4, 27, 10, wd[1])

    # Left bay: Packed sky-blue & cream silk sky-chute backpack + dangling leather harness (x=8..15, y=13..35)
    c.px(11, 12, og[4])  # brass peg
    c.chamfer_rect(8, 14, 15, 26, 1, bl[4])
    c.rect(9, 15, 14, 18, cr[5])  # cream top flap
    # Crisscrossing cream parachute pack straps & gold ripcord D-ring
    c.line(9, 16, 14, 25, sw[5])
    c.line(14, 16, 9, 25, sw[5])
    c.px(11, 20, yl[5])
    # Buckled leather leg/thigh harness loops below pack (y=27..34)
    c.vline(9, 27, 33, ch[4])
    c.vline(14, 27, 33, ch[4])
    c.hline(9, 14, 30, ch[5])
    c.px(11, 30, og[4])

    # Right bay: Cream reserve chute pack (y=14..23), hanging brass goggles (y=26..29) & coiled safety line
    c.px(20, 12, og[4])
    c.chamfer_rect(17, 14, 23, 22, 1, cr[5])
    c.hline(17, 23, 18, og[4])  # gold reserve band
    # Hanging aviator goggles on peg at y=25..29
    c.line(20, 24, 18, 27, ch[3])
    c.line(20, 24, 22, 27, ch[3])
    c.rect(18, 27, 23, 29, og[4])
    c.px(19, 28, tl[5])
    c.px(22, 28, tl[5])
    # Coiled safety rope resting on lower right 3/4 deck (x=17..24, y=35..39)
    c.ellipse(20.5, 37.5, 3.2, 1.6, sw[4])
    c.ellipse_ring(20.5, 37.2, 2.2, 1.0, cr[5], 16)

    c.outline_silhouette(kr[0], 2, 3, 29, 45)
    c.shadow_under(5, 28, 45, 46, R["asphalt"][1])

    # Post-outline highlights
    c.px(19, 28, wh[6])
    c.px(11, 20, yl[5])
    c.px(20, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-fly-lnc (4x2 = 64x32, Class B)
# Angled cedar-and-brass catapult launch track positioned at an island cliff edge.
# ---------------------------------------------------------------------------
def make_fly_lnc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    wh = R["white"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    tl = R["teal"]
    gl = R["glass"]
    sw = R["straw"]
    kr = R["kuro"]

    # Three stone-and-timber trestle support piers rising gently toward left cliff edge
    piers = [(8, 15), (27, 17), (47, 19)]
    for px_x, py_top in piers:
        # 3/4 stone pier footing (y=23..27)
        c.rect(px_x - 1, 23, px_x + 6, 25, st[4])
        c.rect(px_x - 1, 25, px_x + 6, 27, st[2])
        # Timber trestle leg
        c.rect(px_x + 1, py_top, px_x + 4, 24, wd[2])
        c.vline(px_x + 2, py_top, 23, fw[3])

    # Diagonal timber under-braces between trestle piers
    c.line(13, 17, 27, 23, wd[3])
    c.line(32, 19, 47, 24, wd[3])

    # Angled 9px deep 3/4 dual-rail cedar-and-brass launch track sloping up-left (x=3..59)
    # At x=59 (right): y_top=12..20; at x=3 (left launch nose): y_top=5..13!
    track_top = [(3, 5), (59, 12), (59, 20), (3, 13)]
    c.poly(track_top, fw[3])
    # Wooden cross-ties & central dark catapult cable slot along sloping 3/4 track
    for tx in range(6, 57, 4):
        yt = int(round(5 + 7 * (tx - 3) / 56.0))
        c.vline(tx, yt + 1, yt + 7, cd[4])
    c.thick_line(4, 9, 58, 16, 1, wd[0])  # central recessed chain channel
    c.line(5, 9, 57, 16, sl[4])           # taut steel catapult launch cable

    # Twin gleaming parallel brass guide rails bounding back & front edges of track
    c.line(3, 5, 59, 12, og[4])
    c.line(3, 6, 59, 13, ch[3])
    c.line(3, 13, 59, 20, yl[4])
    c.line(3, 14, 59, 21, og[3])

    # Front timber girder face of launch ramp (3px thick under front brass rail)
    c.poly([(3, 15), (59, 22), (59, 24), (3, 17)], wd[2])

    # Cocked brass launch shuttle sled & tension winch drum at right base (x=42..59)
    c.poly([(41, 11), (49, 12), (49, 18), (41, 17)], og[3])
    c.poly([(42, 12), (48, 13), (48, 16), (42, 15)], og[4])
    # Winch gear housing at right tail (x=53..60, y=13..23)
    c.ellipse(57.0, 18.0, 3.2, 3.8, ch[3])
    c.ellipse(57.0, 18.0, 2.2, 2.6, sw[4])

    # Glowing cyan cliff-edge launch clearance beacons at left nose (x=3..6, y=4..15)
    c.rect(3, 4, 5, 6, tl[4])
    c.rect(3, 12, 5, 14, tl[4])

    c.outline_silhouette(kr[0], 1, 2, 62, 28)
    for px_x, _ in piers:
        c.shadow_under(px_x, px_x + 7, 28, 29, R["asphalt"][1])

    # Post-outline glowing cyan launch lights & brass shuttle gleams
    c.px(4, 4, wh[6])
    c.px(4, 12, wh[6])
    c.px(44, 13, yl[5])
    c.px(57, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-fly-ktt (3x3 = 48x48, Class A)
# Wooden reel and folded azure diamond scout-kite framed with light bamboo spars.
# ---------------------------------------------------------------------------
def make_fly_ktt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cr = R["cream"]
    sw = R["straw"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Right rear cedar support prop-stand holding kite upright (x=25..39, y=35..43)
    c.chamfer_rect(25, 38, 39, 41, 1, cd[4])
    c.rect(25, 42, 39, 43, wd[2])

    # Large ornate winged azure-and-cream diamond sky-scout kite (x=17..43, y=4..38)
    kite_pts = [(30, 4), (43, 18), (30, 38), (17, 18)]
    c.poly(kite_pts, bl[3])
    # Sunlit upper-left & upper-right azure silk facets
    c.poly([(30, 5), (30, 18), (18, 18)], bl[5])
    c.poly([(30, 5), (42, 18), (30, 18)], bl[4])
    c.poly([(30, 18), (30, 36), (18, 18)], bl[4])
    # Cream inner diamond border & golden sun-compass emblem at center (30, 18)
    c.poly([(30, 12), (36, 18), (30, 25), (24, 18)], wh[5])
    c.poly([(30, 14), (34, 18), (30, 23), (26, 18)], og[4])

    # Crossed light bamboo spars & lashed corner caps
    c.vline(30, 4, 38, sw[5])
    c.hline(17, 43, 18, sw[5])
    c.line(23, 11, 37, 26, sw[4])
    c.line(37, 11, 23, 26, sw[4])

    # Festive knotted blue-and-white kite ribbon tail looping onto right deck (x=30..42, y=37..43)
    c.line(30, 38, 36, 42, sw[4])
    c.line(36, 42, 42, 40, sw[4])
    for bx, by, bcol in ((33, 40, bl[4]), (37, 42, wh[6]), (41, 40, og[4])):
        c.rect(bx, by, bx + 1, by + 1, bcol)

    # Foreground-left 3/4 timber A-frame cable reel winch (x=5..22, y=28..44)
    # 4px 3/4 skid base (y=38..41) + 3px front sill (y=42..44)
    c.chamfer_rect(6, 38, 22, 41, 1, fw[4])
    c.hline(7, 21, 41, cd[6])
    c.rect(6, 42, 22, 44, wd[2])
    # Wound horizontal cream kite-line drum (x=9..19, y=30..38)
    c.rect(10, 31, 18, 37, sw[4])
    for wy in (32, 34, 36):
        c.hline(10, 18, wy, cr[5])
    # Left & right wooden reel flanges + brass hand-crank on left
    c.ellipse(9.5, 34.0, 2.0, 4.2, fw[3])
    c.ellipse(18.5, 34.0, 2.0, 4.2, wd[2])
    c.hline(5, 9, 34, og[4])
    c.vline(5, 31, 34, og[4])
    # Taut kite tether line running from reel drum to kite bridle center
    c.line(15, 31, 30, 18, cr[6])

    c.outline_silhouette(kr[0], 3, 2, 45, 45)
    c.shadow_under(7, 42, 44, 46, R["asphalt"][1])

    # Post-outline golden kite sun-center & crank highlight
    c.rect(29, 17, 31, 19, yl[5])
    c.px(5, 31, yl[5])
    c.px(30, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-fly-win (2x2 = 32x32, Class B)
# Heavy brass-geared timber capstan winch holding taut cream balloon tether rope.
# ---------------------------------------------------------------------------
def make_fly_win() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    wh = R["white"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sw = R["straw"]
    cr = R["cream"]
    sl = R["steel"]
    kr = R["kuro"]

    # Heavy bolted 3/4 stone-and-timber capstan anchor plinth (x=4..27, y=19..27)
    # 5px 3/4 top deck (y=19..23) + 4px front masonry/beam (y=24..27)
    c.chamfer_rect(4, 19, 27, 23, 2, st[4])
    c.hline(6, 25, 23, wh[5])
    c.rect(4, 24, 27, 27, st[2])
    c.hline(4, 27, 24, st[1])
    c.px(6, 21, sl[5])
    c.px(25, 21, sl[5])

    # Toothed brass ratchet base gear & pawl on plinth top (cx=15.5, cy=20.5)
    c.ellipse(15.5, 20.5, 6.8, 2.4, ch[2])
    c.ellipse(15.5, 20.0, 6.2, 2.0, og[4])

    # Cylindrical capstan barrel tightly wound with cream balloon tether hawser (x=11..20, y=10..20)
    c.rect(11, 10, 20, 20, sw[3])
    for ry in range(11, 20, 2):
        c.hline(11, 19, ry, cr[5])
        c.hline(12, 17, ry, wh[5])
    # Taut tether line ascending up-right toward moored balloon ((20, 13) -> (28, 3))
    c.line(20, 13, 28, 3, cr[5])
    c.line(20, 14, 28, 4, sw[3])

    # Four projecting wooden capstan handspike bars & 5px 3/4 brass-and-oak capstan crown (y=6..11)
    c.hline(4, 27, 9, fw[4])
    c.hline(4, 27, 10, wd[2])
    c.line(8, 6, 23, 12, fw[3])  # diagonal cross-bars in 3/4 perspective!
    c.ellipse(15.5, 8.8, 5.8, 2.5, og[3])
    c.ellipse(15.5, 8.2, 4.6, 1.8, fw[4])
    c.ellipse(15.5, 8.0, 2.2, 1.0, og[4])

    c.outline_silhouette(kr[0], 2, 1, 30, 28)
    c.shadow_under(5, 28, 28, 29, R["asphalt"][1])

    # Post-outline brass crown & handspike tip highlights
    c.px(15, 8, yl[5])
    c.px(16, 8, yl[5])
    c.px(4, 9, yl[4])
    c.px(27, 9, og[4])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-fly-gog (2x3 = 32x48, Class A)
# Wooden valet stand dressed with aviator scarf, leather flight coat, and brass goggles.
# ---------------------------------------------------------------------------
def make_fly_gog() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    br = R["brick"]
    ak = R["aka"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    kr = R["kuro"]

    # Turned 3/4 mahogany valet stand base (x=7..24, y=37..43) + pair of aviator boots
    # 5px 3/4 base platform (y=37..41) + 2px front edge (y=42..43)
    c.chamfer_rect(7, 37, 24, 41, 2, br[3])
    c.hline(9, 22, 41, fw[5])
    c.rect(7, 42, 24, 43, wd[2])
    # Pair of polished brown leather flight boots resting on base (x=9..13, 18..22, y=34..40)
    for bx in (10, 18):
        c.rect(bx, 34, bx + 2, 39, wd[2])
        c.rect(bx, 38, bx + 3, 40, ch[3])
        c.px(bx + 1, 35, ch[5])

    # Central mahogany valet pole (x=15..16, y=10..39)
    c.rect(15, 10, 16, 39, br[3])
    c.vline(15, 10, 39, br[5])

    # Warm russet-leather aviator flight coat draped on valet shoulder hanger (x=8..23, y=14..32)
    # 5px 3/4 rounded coat shoulders & plush cream shearling collar (y=13..18)
    c.chamfer_rect(8, 14, 23, 31, 2, ak[3])
    c.rect(9, 15, 19, 30, ak[4])
    # Coat sleeves hanging at left & right flanks
    c.rect(7, 16, 9, 29, ak[5])
    c.rect(22, 16, 24, 29, ak[2])
    # Leather waist belt with gleaming brass buckle at y=25
    c.hline(9, 22, 25, wd[2])
    c.rect(15, 24, 16, 26, og[4])

    # Plush cream shearling collar & jaunty sky-blue silk aviator scarf (y=13..24)
    c.ellipse(15.5, 15.0, 4.8, 2.2, cr[5])
    c.hline(12, 19, 14, wh[6])
    # Sky-blue scarf knot & fluttering tail over chest
    c.rect(13, 16, 18, 18, bl[4])
    c.poly([(16, 17), (20, 18), (21, 24), (18, 23)], bl[5])
    c.hline(18, 20, 23, wh[6])  # white scarf fringe

    # Top helmet knob dressed with leather aviator cap & twin cyan-lensed brass goggles (y=4..12)
    c.ellipse(15.5, 8.0, 3.8, 3.6, ch[4])
    c.ellipse(15.0, 7.0, 2.6, 2.2, ch[5])
    # Brass goggle frames & cyan glass lenses
    c.rect(12, 8, 19, 10, og[4])
    c.px(13, 9, tl[5])
    c.px(14, 9, gl[6])
    c.px(17, 9, tl[5])
    c.px(18, 9, gl[6])

    c.outline_silhouette(kr[0], 5, 2, 26, 44)
    c.shadow_under(8, 25, 44, 45, R["asphalt"][1])

    # Post-outline highlights on goggles, buckle & scarf
    c.px(13, 8, wh[6])
    c.px(17, 8, wh[6])
    c.px(15, 25, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-fly-buo (2x3 = 32x48, Class A)
# Tethered spherical white-and-cyan hovering sky-buoy glowing softly above its stone anchor.
# ---------------------------------------------------------------------------
def make_fly_buo() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]

    # Bottom celestite-stone mooring anchor block (x=8..23, y=35..44)
    # 5px 3/4 octagonal stone top (y=35..39) + 5px front masonry block (y=40..44)
    c.chamfer_rect(8, 35, 23, 39, 2, st[4])
    c.hline(10, 21, 35, wh[4])
    c.hline(9, 22, 39, wh[5])
    c.rect(8, 40, 23, 44, st[2])
    c.hline(8, 23, 40, st[1])
    c.rect(9, 41, 15, 43, st[3])
    # Brass mooring eye ring bolted to center of anchor top
    c.rect(14, 36, 17, 37, og[4])

    # Taut vertical steel tether chain connecting stone anchor to hovering buoy (x=15..16, y=24..36)
    for cy in range(24, 36):
        c.px(15, cy, sl[5] if cy % 2 == 0 else sl[2])
        c.px(16, cy, sl[2] if cy % 2 == 0 else sl[4])

    # Hovering spherical white-and-azure sky-lane buoy (cx=15.5, cy=15.0, r=7.8)
    c.ellipse(15.5, 15.0, 7.8, 7.8, cw[3])
    c.ellipse(14.8, 14.2, 6.6, 6.6, wh[5])
    c.ellipse(13.8, 12.8, 4.2, 4.2, wh[6])
    # Azure skyport navigation stripes on upper & lower caps of sphere
    c.ellipse(15.5, 9.2, 5.0, 1.8, bl[4])
    c.ellipse(15.5, 20.8, 5.0, 1.8, bl[3])
    # Bottom brass counterweight cone under sphere (y=22..24)
    c.rect(14, 22, 17, 24, og[3])

    # Glowing 3/4 equatorial cyan beacon belt & brass stabilizer winglets (y=13..18)
    c.rect(6, 14, 8, 16, og[4])    # left stabilizer fin
    c.rect(23, 14, 25, 16, og[3])  # right stabilizer fin
    c.ellipse_ring(15.5, 16.0, 8.2, 2.6, og[3], 48)
    c.ellipse_ring(15.5, 15.2, 8.0, 2.4, tl[4], 48)
    c.hline(9, 22, 15, tl[5])

    # Top brass antenna mast & pulsing cyan tip crystal (y=2..7)
    c.vline(15, 4, 7, og[4])
    c.vline(16, 5, 7, ch[3])
    c.rect(14, 2, 17, 4, tl[4])

    c.outline_silhouette(kr[0], 4, 0, 27, 45)
    c.shadow_under(9, 25, 45, 46, R["asphalt"][1])

    # Post-outline dazzling cyan beacon belt & tip crystal glints
    c.px(15, 2, wh[6])
    c.px(15, 3, gl[6])
    c.hline(12, 18, 15, gl[6])
    c.px(14, 15, wh[6])
    c.px(15, 15, wh[6])
    c.px(7, 14, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-fly-gld", 4, 3, "Class B", make_fly_gld),
    ("si-w01-fly-bal", 3, 4, "Class A", make_fly_bal),
    ("si-w01-fly-skf", 4, 2, "Class B", make_fly_skf),
    ("si-w01-fly-jet", 2, 3, "Class A", make_fly_jet),
    ("si-w01-fly-par", 2, 3, "Class A", make_fly_par),
    ("si-w01-fly-lnc", 4, 2, "Class B", make_fly_lnc),
    ("si-w01-fly-ktt", 3, 3, "Class A", make_fly_ktt),
    ("si-w01-fly-win", 2, 2, "Class B", make_fly_win),
    ("si-w01-fly-gog", 2, 3, "Class A", make_fly_gog),
    ("si-w01-fly-buo", 2, 3, "Class A", make_fly_buo),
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
    cell_w, cell_h = 340, 400
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Sky Island Airship Dock - Batch si01_b05 Gliders, Balloons, Skiffs & Flight Gear (4x QA | sky-island.json)",
        fill=(235, 244, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 36, 54, 255),
            outline=(66, 88, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 290
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 74, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 94, 122, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 94, 122, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 68, 255), outline=(112, 140, 176, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(238, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 216, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("si01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
