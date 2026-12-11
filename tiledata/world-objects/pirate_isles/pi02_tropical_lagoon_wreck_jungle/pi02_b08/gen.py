#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b08.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b08
Title: 열대 화산섬·용암 분화구·온천·흑요석 바위 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left lighting, hang/decal respected)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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
# 1. pi-w02-vol-vnt (3x3 = 48x48, Class B)
# Craggy dark-basalt island volcanic vent cone glowing molten orange-red lava in its crater rim.
# ---------------------------------------------------------------------------
def make_vol_vnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kr = R["kuro"]
    ap = R["asphalt"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    # Broad craggy volcanic spatter-cone silhouette (y=12..43)
    c.poly(
        [(13, 13), (24, 10), (35, 13), (43, 37), (41, 43), (7, 43), (4, 37)],
        kr[2],
    )
    # Sunlit left-top basalt ridges & deep right-side volcanic shadow facets
    c.poly([(13, 13), (22, 12), (17, 41), (7, 43), (4, 37)], ap[3])
    c.poly([(13, 13), (18, 13), (12, 36), (5, 36)], kr[4])
    c.poly([(28, 13), (35, 13), (43, 37), (41, 43), (30, 43)], kr[1])
    # Craggy radial basalt ribs
    c.line(15, 18, 9, 41, kr[3])
    c.line(31, 18, 37, 41, kr[0])

    # 3/4 Open volcanic summit caldera rim & recessed molten magma throat (cx=24, cy=14)
    c.ellipse(24, 14, 11.2, 5.0, kr[3])
    c.ellipse(24, 14.5, 9.2, 3.8, mp[2])
    c.ellipse(24, 15, 7.6, 2.8, og[4])
    c.ellipse(23.5, 15, 4.8, 1.8, rt[6])

    # Breached front-left crater notch spilling a glowing lava tongue down cone slope (x=16..24, y=17..41)
    c.poly([(19, 17), (23, 17), (21, 30), (18, 41), (15, 40), (17, 29)], mp[3])
    c.line(20, 17, 19, 30, og[4])
    c.line(19, 30, 17, 39, og[4])
    # Secondary glowing cooling-crust fissure on right slope
    c.line(29, 22, 34, 34, mp[3])
    c.line(30, 23, 33, 31, og[3])

    # Floating volcanic sparks above crater (inside silhouette)
    c.rect(21, 6, 22, 7, og[4])
    c.rect(27, 8, 28, 9, rd[4])

    c.shadow_under(6, 42, 43, 44, kr[0])
    c.outline_silhouette(ink)

    # Post-outline incandescent white-gold magma heart, lava river & sparks!
    c.hline(21, 26, 15, wh[6])
    c.hline(19, 28, 14, rt[6])
    c.line(21, 17, 19, 28, rt[6])
    c.line(19, 28, 17, 37, og[5])
    c.px(16, 15, rd[4])
    c.px(30, 15, og[5])
    c.px_if_opaque(21, 6, rt[6])
    c.px_if_opaque(27, 8, og[5])
    c.px_if_opaque(31, 26, og[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-vol-obs (2x3 = 32x48, Class B)
# Jagged glossy obsidian volcanic rock spire catching sharp cyan-and-slate mineral specular highlights.
# ---------------------------------------------------------------------------
def make_vol_obs() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kr = R["kuro"]
    nv = R["navy"]
    gl = R["glass"]
    st = R["steel"]
    wh = R["white"]

    # Rough dark pumice/basalt rubble footing (x=4..27, y=35..44)
    c.poly([(4, 41), (8, 36), (24, 36), (27, 41), (24, 44), (7, 44)], kr[2])
    c.poly([(8, 36), (16, 35), (14, 41), (5, 41)], kr[3])

    # Left angled obsidian blade (x=5..12, y=15..40)
    c.poly([(6, 15), (9, 22), (12, 39), (6, 40), (5, 27)], kr[1])
    c.poly([(6, 15), (8, 23), (7, 39), (5, 27)], gl[2])

    # Right sharp obsidian shard (x=19..26, y=12..40)
    c.poly([(25, 12), (26, 26), (24, 40), (19, 39), (21, 21)], kr[0])
    c.poly([(25, 12), (23, 24), (20, 38), (21, 21)], nv[1])

    # Central towering glossy obsidian monolith with stepped conchoidal glass facets (x=10..21, y=3..41)
    c.poly([(15, 3), (20, 14), (21, 39), (16, 42), (10, 39), (11, 14)], kr[0])
    # Left sunlit glass plane catching cyan-slate sky sheen
    c.poly([(15, 3), (16, 15), (15, 41), (10, 39), (11, 14)], gl[2])
    c.poly([(15, 3), (15, 15), (12, 26), (11, 14)], gl[4])
    # Conchoidal stepped fracture bands across obsidian glass
    for fy in (12, 19, 26, 33):
        c.line(11, fy, 15, fy + 2, st[4])
        c.line(16, fy + 2, 20, fy, kr[2])

    c.shadow_under(6, 25, 44, 45, kr[0])
    c.outline_silhouette(ink)

    # Post-outline razor-sharp glossy obsidian ridge gleams!
    c.vline(15, 4, 24, gl[6])
    c.vline(15, 25, 37, gl[4])
    c.px_if_opaque(15, 4, wh[6])
    c.px_if_opaque(15, 5, wh[6])
    c.px_if_opaque(12, 14, wh[6])
    c.px_if_opaque(6, 16, gl[6])
    c.px_if_opaque(24, 14, gl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-vol-gey (3x2 = 48x32, Class B)
# Sulfur-rimmed volcanic island hot spring pool bubbling cyan-white mineral water and rising steam.
# ---------------------------------------------------------------------------
def make_vol_gey() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kr = R["kuro"]
    ap = R["asphalt"]
    yl = R["yellow"]
    rt = R["rooftile"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Craggy volcanic basalt outer ledge (x=3..44, y=12..28)
    c.ellipse(24, 20, 19.5, 8.2, kr[2])
    c.ellipse(23, 19.5, 18.5, 7.5, ap[3])
    c.ellipse(25, 21.5, 17.5, 6.8, kr[1])

    # Golden-yellow sulfur & mineral sinter crust rim around hot spring pool
    c.ellipse(24, 19.5, 16.0, 6.2, yl[3])
    c.ellipse(23.5, 19.0, 15.2, 5.6, yl[4])
    for sx, sy in ((9, 18), (13, 15), (34, 15), (38, 19), (16, 24), (31, 24)):
        c.rect(sx, sy, sx + 1, sy + 1, rt[6])

    # Boiling milky-turquoise geothermal mineral pool (cx=24, cy=19.5)
    c.ellipse(24, 19.5, 13.5, 4.6, tl[3])
    c.ellipse(24, 19.5, 11.2, 3.6, tl[4])
    c.ellipse(23, 19.5, 7.8, 2.5, gl[5])

    # Spouting hot-spring geyser column & billowing steam clouds rising above pool (x=17..31, y=3..19)
    c.poly([(21, 19), (26, 19), (25, 11), (22, 11)], gl[5])
    # Rising multi-lobed mineral steam puffs
    steam_puffs = [
        (23.5, 12, 4.2, 2.8, cw[4]),
        (21, 8.5, 4.0, 2.6, cw[5]),
        (26, 7.0, 3.8, 2.5, cw[4]),
        (23, 4.8, 3.2, 2.0, wh[5]),
    ]
    for cx, cy, rx, ry, scol in steam_puffs:
        c.ellipse(cx, cy, rx, ry, scol)

    c.shadow_under(6, 41, 28, 29, kr[0])
    c.outline_silhouette(ink)

    # Post-outline boiling geyser froth, turquoise glow & bright steam highlights!
    c.vline(23, 12, 19, wh[6])
    c.vline(24, 13, 19, gl[6])
    c.hline(19, 27, 20, wh[6])
    for bx, by, bcol in (
        (16, 19, fl[6]),
        (30, 19, fl[6]),
        (20, 18, gl[6]),
        (28, 20, gl[6]),
        (21, 8, wh[6]),
        (23, 4, wh[6]),
    ):
        c.px_if_opaque(bx, by, bcol)
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-vol-brg (4x2 = 64x32, Class B)
# Scorched wooden plank suspension footbridge hung on heavy iron chains over volcanic fissure.
# ---------------------------------------------------------------------------
def make_vol_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    og = R["orange"]
    rt = R["rooftile"]

    # Rear basalt-and-iron chain anchor bollards (x=7..10 and x=53..56, y=5..16)
    for rx_p in (7, 53):
        c.rect(rx_p, 5, rx_p + 3, 16, kr[2])
        c.vline(rx_p, 5, 16, kr[4])
        c.hline(rx_p, rx_p + 3, 5, st[4])

    # Rear sagging iron suspension chain + vertical dropper links (x=10..53, y=7..14)
    for x in range(10, 54):
        t = (x - 31.5) / 21.5
        cy = int(round(10.5 - 3.2 * (t * t)))
        c.px(x, cy, st[3] if x % 2 == 0 else kr[3])
        if x % 6 == 0:
            c.vline(x, cy + 1, 14, kr[2])

    # 3/4 Scorched wooden plank walkway deck (x=8..55, y=13..23)
    # Iron longitudinal stringer rails under planks
    c.hline(8, 55, 14, kr[2])
    c.hline(6, 57, 22, kr[1])
    for px0 in range(9, 54, 4):
        # Leave 1px gap at px0+3, and make plank at px0=29 cracked/scorched!
        if px0 == 29:
            c.poly([(29, 13), (31, 13), (30, 17), (28, 17)], dw[2])
            c.poly([(29, 20), (31, 20), (30, 23), (27, 23)], dw[1])
            c.px(29, 18, og[4])  # glowing ember edge on scorched split plank
        else:
            shade = wd[3] if (px0 // 4) % 2 == 0 else dw[3]
            c.poly([(px0 + 1, 13), (px0 + 3, 13), (px0 + 2, 23), (px0, 23)], shade)
            c.line(px0 + 1, 13, px0, 22, wd[4] if shade == wd[3] else dw[4])
            # Warm magma under-glow kissing bottom plank edge
            c.hline(px0, px0 + 2, 23, og[2] if (px0 // 4) % 2 == 0 else dw[1])

    # Foreground basalt-and-iron anchor bollards (x=4..8 and x=55..59, y=10..27)
    for fx_p in (4, 55):
        c.rect(fx_p, 10, fx_p + 4, 27, kr[2])
        c.vline(fx_p, 10, 27, kr[4])
        c.hline(fx_p, fx_p + 4, 10, st[5])
        c.rect(fx_p + 1, 13, fx_p + 3, 15, st[3])  # chain shackle ring

    # Foreground heavy catenary iron suspension chain + vertical hanger links (x=8..55, y=13..22)
    for x in range(8, 56):
        t = (x - 31.5) / 23.5
        cy = int(round(17.5 - 4.2 * (t * t)))
        c.px(x, cy, st[5] if x % 2 == 0 else st[2])
        c.px(x, cy + 1, kr[1])
        if x % 6 == 2:
            c.vline(x, cy + 2, 22, st[3])

    c.shadow_under(4, 9, 27, 28, kr[0])
    c.shadow_under(54, 59, 27, 28, kr[0])
    c.outline_silhouette(ink)

    # Post-outline chain glints & warm volcanic ember under-glow
    c.px_if_opaque(29, 18, rt[6])
    c.px_if_opaque(25, 23, og[4])
    c.px_if_opaque(35, 23, og[4])
    c.px_if_opaque(5, 10, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-vol-crn (2x3 = 32x48, Class B)
# Carved basalt island volcano temple pillar crowned with a roaring molten fire basin.
# ---------------------------------------------------------------------------
def make_vol_crn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kr = R["kuro"]
    sn = R["stone"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    # Stepped carved dark-basalt temple plinth (x=5..26, y=37..44)
    c.poly([(7, 37), (24, 37), (26, 40), (26, 44), (5, 44), (5, 40)], kr[2])
    c.hline(7, 24, 37, kr[4])
    c.hline(6, 25, 41, mp[3])  # glowing lava groove around plinth

    # Chiseled basalt column with volcanic tiki-skull relief (x=8..23, y=18..37)
    c.rect(8, 18, 23, 37, kr[2])
    c.vline(8, 18, 37, kr[4])
    c.vline(9, 18, 37, kr[3])
    c.vline(23, 18, 37, kr[1])
    # Sculpted tiki-skull face on front (x=10..21, y=21..34)
    c.rect(10, 21, 21, 33, sn[1])
    c.hline(10, 21, 21, sn[3])
    c.rect(11, 24, 14, 26, mp[3])  # left eye socket
    c.rect(17, 24, 20, 26, mp[3])  # right eye socket
    c.rect(12, 29, 19, 32, kr[0])  # grimacing mouth
    for tx in (13, 15, 17):
        c.vline(tx, 29, 32, sn[3])

    # Flared stone fire-bowl capital atop pillar (x=5..26, y=13..18)
    c.poly([(5, 14), (26, 14), (23, 18), (8, 18)], kr[3])
    c.hline(5, 26, 14, sn[3])
    c.hline(7, 24, 13, mp[4])  # glowing magma bed in bowl

    # Roaring multi-tongued molten flame plume rising from fire basin (x=8..23, y=3..13)
    c.poly([(8, 13), (10, 7), (13, 10), (16, 3), (19, 9), (22, 6), (23, 13)], rd[3])
    c.poly([(10, 13), (12, 9), (16, 5), (20, 9), (21, 13)], og[4])
    c.poly([(13, 13), (16, 7), (18, 13)], rt[6])

    c.shadow_under(5, 26, 44, 45, kr[0])
    c.outline_silhouette(ink)

    # Post-outline blazing white-gold fire heart, sparks & glowing tiki eyes/runes!
    c.vline(16, 8, 12, wh[6])
    c.vline(15, 9, 12, rt[6])
    c.px(16, 5, rt[6])
    c.px(12, 25, rt[6])
    c.px(13, 25, og[5])
    c.px(18, 25, rt[6])
    c.px(19, 25, og[5])
    c.hline(10, 21, 41, og[4])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-vol-chr (2x3 = 32x48, Class B)
# Charred twisted black volcanic deadwood tree stump with glowing ember cracks at its roots.
# ---------------------------------------------------------------------------
def make_vol_chr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kr = R["kuro"]
    dw = R["darkwood"]
    mp = R["maple"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    # Splayed claw-like charred roots gripping volcanic ground (x=4..27, y=33..43)
    c.poly([(9, 33), (22, 33), (27, 41), (24, 43), (18, 40), (15, 44), (11, 40), (5, 43), (4, 40)], kr[1])
    c.line(9, 34, 5, 41, kr[3])
    c.line(15, 35, 15, 43, dw[2])
    c.line(21, 34, 26, 41, kr[2])

    # Twisted charred black deadwood trunk & jagged snapped branches (x=6..25, y=7..35)
    c.poly([(10, 13), (21, 14), (22, 34), (9, 34)], kr[1])
    c.poly([(10, 13), (14, 13), (13, 34), (9, 34)], kr[2])
    # Snapped charred left & right deadwood stubs
    c.poly([(10, 18), (5, 10), (7, 7), (12, 14)], kr[2])
    c.poly([(21, 20), (26, 13), (24, 10), (19, 16)], kr[1])

    # Jagged burnt top hollow glowing with internal smoldering coals (cx=15.5, cy=13)
    c.ellipse(15.5, 13.5, 5.0, 2.4, dw[2])
    c.ellipse(15.5, 13.5, 3.5, 1.5, mp[3])

    # Smoldering ember fissures splitting bark down into roots
    c.line(15, 15, 14, 25, mp[3])
    c.line(14, 25, 16, 36, mp[4])
    c.line(14, 26, 9, 38, mp[3])
    c.line(16, 31, 22, 39, mp[3])

    c.shadow_under(5, 26, 43, 44, kr[0])
    c.outline_silhouette(ink)

    # Post-outline glowing orange-gold ember cracks & smoldering hollow core!
    c.hline(14, 17, 13, og[5])
    c.px(15, 13, rt[6])
    for ex, ey, ecol in (
        (15, 18, og[5]),
        (14, 23, rt[6]),
        (15, 29, og[5]),
        (16, 34, rt[6]),
        (11, 35, og[5]),
        (9, 38, og[4]),
        (20, 37, og[5]),
        (15, 24, wh[6]),
    ):
        c.px_if_opaque(ex, ey, ecol)
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-vol-fms (2x2 = 32x32, Class B)
# Basalt volcanic fumarole mound crusted with bright golden sulfur crystals venting pale gas.
# ---------------------------------------------------------------------------
def make_vol_fms() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kr = R["kuro"]
    ap = R["asphalt"]
    yl = R["yellow"]
    rt = R["rooftile"]
    og = R["orange"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Craggy basalt fumarole mound (x=4..27, y=13..28)
    c.poly([(5, 26), (8, 16), (15, 13), (23, 16), (27, 25), (24, 28), (7, 28)], kr[2])
    c.poly([(8, 16), (15, 13), (14, 25), (5, 26)], ap[3])

    # Jagged golden sulfur crystal clusters encrusting twin vent rims
    sulfur_clusters = [
        (10, 15, 3), (12, 13, 4), (16, 14, 3), (19, 16, 3), (22, 18, 3), (14, 20, 2),
    ]
    for sx, sy, sh in sulfur_clusters:
        c.poly([(sx, sy + sh), (sx + 1, sy), (sx + 3, sy + sh)], yl[4])
        c.vline(sx + 1, sy, sy + sh, rt[6])
        c.px(sx + 2, sy + sh, og[3])

    # Dark fumarole vent throats (x=12..15, y=16..17 and x=19..21, y=19..20)
    c.rect(12, 16, 15, 17, kr[0])
    c.rect(19, 19, 21, 20, kr[0])

    # Pale sulfurous gas & steam puffs rising diagonally up-right (x=12..23, y=3..15)
    c.ellipse(14, 12, 3.0, 2.2, cw[3])
    c.ellipse(16, 8.5, 3.5, 2.4, cw[4])
    c.ellipse(18.5, 5.2, 3.0, 2.0, yl[5])
    c.ellipse(21, 14, 2.2, 1.6, cw[3])

    c.shadow_under(6, 26, 28, 29, kr[0])
    c.outline_silhouette(ink)

    # Post-outline sulfur crystal gleams & sunlit gas wisps!
    c.px_if_opaque(13, 13, wh[6])
    c.px_if_opaque(17, 14, rt[6])
    c.px_if_opaque(20, 16, rt[6])
    c.px_if_opaque(18, 5, wh[6])
    c.px_if_opaque(15, 8, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-vol-cag (2x2 = 32x32, Class B)
# Scorched wooden ore crate holding iron pickaxes, glowing ruby geodes, and brass miner lamp.
# ---------------------------------------------------------------------------
def make_vol_cag() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    pk = R["pink"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    # Iron pickaxe sticking diagonally up-left out of crate (x=4..15, y=4..15)
    c.line(8, 7, 15, 14, wd[4])
    c.line(8, 8, 14, 14, dw[3])
    # Curved forged-steel pick head (x=4..12, y=4..10)
    c.line(4, 10, 8, 6, st[4])
    c.line(8, 6, 12, 5, st[5])
    c.line(5, 10, 11, 6, st[2])

    # 3/4 Scorched timber ore crate interior & dark basalt rubble bed (x=5..24, y=11..16)
    c.poly([(5, 14), (20, 14), (24, 11), (9, 11)], kr[1])

    # Cracked volcanic geodes revealing glowing ruby-crimson crystal hearts inside crate
    for gx, gy in ((9, 12), (15, 11), (19, 12)):
        c.ellipse(gx, gy, 2.5, 2.0, kr[2])
        c.rect(gx - 1, gy - 1, gx + 1, gy, rd[3])
        c.px(gx, gy - 1, pk[4])

    # 3/4 Scorched wooden crate front (x=5..20, y=15..26) & right face (x=20..24, y=11..23)
    c.rect(5, 15, 20, 26, dw[3])
    c.hline(5, 20, 15, wd[4])
    c.hline(5, 20, 19, dw[1])
    c.hline(5, 20, 23, dw[1])
    c.poly([(20, 15), (24, 12), (24, 23), (20, 26)], dw[2])
    # Heavy scorched-iron corner brackets
    c.vline(5, 15, 26, kr[2])
    c.vline(20, 15, 26, kr[2])
    c.line(6, 25, 19, 16, wd[3])  # diagonal crate brace

    # Brass pirate miner's lantern sitting at front-right corner (x=20..26, y=18..28)
    c.rect(21, 18, 25, 20, og[3])  # brass dome
    c.rect(21, 21, 25, 25, og[4])  # glowing glass cylinder
    c.vline(21, 21, 25, og[2])
    c.vline(25, 21, 25, og[2])
    c.rect(21, 26, 25, 28, og[3])  # brass oil base

    c.shadow_under(5, 26, 28, 29, kr[0])
    c.outline_silhouette(ink)

    # Post-outline glowing ruby geode crystals, steel pick point & miner lamp flame!
    c.px_if_opaque(12, 5, wh[6])
    c.px_if_opaque(9, 11, pk[5])
    c.px_if_opaque(15, 10, wh[6])
    c.px_if_opaque(19, 11, rd[5])
    c.rect(22, 22, 24, 24, rt[6])
    c.px(23, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-vol-crk (3x2 = 48x32, Class B, decal=true)
# Flat jagged basalt ground fissure glowing fiery molten orange-yellow deep inside cracks.
# ---------------------------------------------------------------------------
def make_vol_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat volcanic ground fissure decal=true)
    kr = R["kuro"]
    ap = R["asphalt"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    # Main jagged fissure spine + two forked branches
    main_spine = [(5, 22), (12, 18), (19, 19), (26, 14), (34, 15), (42, 10)]
    fork_up = [(19, 19), (16, 12), (13, 7)]
    fork_dn = [(26, 14), (30, 21), (36, 25)]

    def stroke_chain(pts: list[tuple[int, int]], radius: int, col: RGBA) -> None:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                x = int(round(x0 + (x1 - x0) * s / steps))
                y = int(round(y0 + (y1 - y0) * s / steps))
                if radius == 0:
                    c.px(x, y, col)
                else:
                    c.ellipse(x, y, radius, max(1.0, radius * 0.8), col)

    # 1) Scorched craggy basalt outer lip (no rectangle, purely hugs the fissure branches)
    for chain, r_out in ((main_spine, 4), (fork_up, 3), (fork_dn, 3)):
        stroke_chain(chain, r_out, kr[1])
    for chain, r_mid in ((main_spine, 3), (fork_up, 2), (fork_dn, 2)):
        stroke_chain(chain, r_mid, ap[2])

    # 2) Red-hot basalt inner gorge walls
    for chain, r_red in ((main_spine, 2), (fork_up, 1), (fork_dn, 1)):
        stroke_chain(chain, r_red, mp[3])
    stroke_chain(main_spine, 1, rd[3])

    # 3) Incandescent molten orange-gold lava stream deep inside crack
    stroke_chain(main_spine, 1, og[4])
    stroke_chain(fork_up, 0, og[4])
    stroke_chain(fork_dn, 0, og[4])
    stroke_chain(main_spine, 0, rt[6])

    # White-hot magma nexus points at fissure forks
    for wx, wy in ((19, 19), (20, 18), (26, 14), (25, 15), (13, 18), (33, 15)):
        c.px(wx, wy, wh[6] if wx in (19, 26) else rt[6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-vol-ash (3x2 = 48x32, Class B, decal=true)
# Flat patch of dark volcanic ash, pumice pebbles, and tiny glowing orange cinder flecks.
# ---------------------------------------------------------------------------
def make_vol_ash() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat volcanic ash & cinder ground decal=true)
    kr = R["kuro"]
    ap = R["asphalt"]
    pv = R["pavement"]
    sn = R["stone"]
    mp = R["maple"]
    og = R["orange"]
    rt = R["rooftile"]

    # Wind-swept irregular volcanic ash & soot drifts (overlapping organic ellipses)
    drifts = [
        (18, 16, 12.5, 7.2),
        (29, 15, 10.0, 6.5),
        (23, 20, 9.5, 5.2),
        (39, 22, 4.2, 2.6),
    ]
    for cx, cy, rx, ry in drifts:
        c.ellipse(cx, cy, rx, ry, kr[1])
    for cx, cy, rx, ry in drifts[:3]:
        c.ellipse(cx, cy, rx - 1.5, ry - 1.0, ap[1])
    c.ellipse(21, 16, 9.0, 4.5, ap[2])
    c.ellipse(27, 15, 6.5, 3.5, pv[1])

    # Fine pumice grit clusters (2-3px runs, low-contrast natural ash texture)
    for gx, gy, gcol in (
        (11, 14, ap[3]), (12, 14, ap[3]), (16, 19, pv[2]), (17, 19, pv[2]),
        (23, 13, ap[3]), (24, 13, pv[2]), (31, 17, ap[3]), (32, 17, ap[2]),
        (21, 22, ap[2]), (38, 22, ap[2]),
    ):
        c.px(gx, gy, gcol)

    # Porous grey volcanic pumice pebbles resting in ash
    pebbles = [(10, 17), (15, 12), (26, 19), (33, 13), (20, 16)]
    for px0, py0 in pebbles:
        c.rect(px0, py0, px0 + 2, py0 + 1, sn[1])
        c.px(px0, py0, sn[3])
        c.px(px0 + 1, py0, sn[2])

    # Tiny smoldering orange-red volcanic cinder flecks glowing in the soot
    cinders = [
        (13, 16, rt[6]),
        (18, 14, og[5]),
        (23, 18, rt[6]),
        (28, 14, og[4]),
        (31, 19, og[5]),
        (16, 21, og[4]),
        (39, 22, og[5]),
    ]
    for cx0, cy0, ccol in cinders:
        c.px(cx0, cy0, ccol)
        if c.get_alpha(cx0 + 1, cy0) == 255:
            c.px(cx0 + 1, cy0, mp[3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-vol-vnt", 3, 3, "Class B", make_vol_vnt),
    ("pi-w02-vol-obs", 2, 3, "Class B", make_vol_obs),
    ("pi-w02-vol-gey", 3, 2, "Class B", make_vol_gey),
    ("pi-w02-vol-brg", 4, 2, "Class B", make_vol_brg),
    ("pi-w02-vol-crn", 2, 3, "Class B", make_vol_crn),
    ("pi-w02-vol-chr", 2, 3, "Class B", make_vol_chr),
    ("pi-w02-vol-fms", 2, 2, "Class B", make_vol_fms),
    ("pi-w02-vol-cag", 2, 2, "Class B", make_vol_cag),
    ("pi-w02-vol-crk", 3, 2, "Class B (decal)", make_vol_crk),
    ("pi-w02-vol-ash", 3, 2, "Class B (decal)", make_vol_ash),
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
    cell_w, cell_h = 336, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Pirate Isles Lagoon/Wreck/Jungle - Batch pi02_b08 Volcanic Island & Magma (4x QA | pirate-isles.json)",
        fill=(235, 242, 250, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(65, 84, 106, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 88, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 88, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 120, 146, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(104, 130, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 204, 255))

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
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi02_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
