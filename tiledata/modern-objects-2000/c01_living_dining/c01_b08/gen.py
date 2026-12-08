#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Batch c01_b08 (거실 벽면 장식·시계·아트·커튼 10종).

All 10 items strictly follow Form-Class B/C slim wall-mounted & textile physical-depth rules,
top-left warm light, material-colored outlines, and 100% locked fable-city.json colors.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, rad: float, c: tuple[int, int, int, int]) -> None:
        r2 = rad * rad
        for y in range(int(cy - rad - 1), int(cy + rad + 2)):
            for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.set(x, y, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c01-art-frame-large (2x2 = 32x32, Form Class B)
#    Large slim-oak framed modern abstract canvas painting in terracotta, navy, and cream tones
# ---------------------------------------------------------------------------
def draw_art_frame_large() -> Path:
    cv = Canvas(2, 2)
    ced = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    kn = R["kinari"]
    br = R["brick"]
    ak = R["aka"]
    nv = R["navy"]
    yl = R["yellow"]
    pv = R["pavement"]
    ink = R["ink"]

    # Subtle bottom-right wall drop shadow (1-2px)
    cv.vline(29, 4, 29, pv[1])
    cv.hline(4, 29, 29, pv[1])
    cv.vline(28, 4, 28, pv[0])
    cv.hline(4, 28, 28, pv[0])

    # Slim 2px warm oak gallery frame (x=2..27, y=2..27), NO 5px blocky roof
    cv.rect(2, 2, 27, 27, wd[1])
    # Top 1px slim top lip catching top-left light + mitered oak bezel
    cv.hline(3, 26, 2, ced[6])
    cv.set(2, 2, ced[4])
    cv.set(27, 2, ced[3])
    cv.hline(3, 26, 3, ced[4])
    # Left frame rail (lit)
    cv.vline(2, 3, 26, ced[3])
    cv.vline(3, 3, 26, ced[5])
    # Right frame rail (shaded)
    cv.vline(26, 3, 26, ced[2])
    cv.vline(27, 3, 27, wd[1])
    # Bottom frame rail
    cv.hline(3, 26, 26, ced[2])
    cv.hline(2, 27, 27, wd[1])
    # Subtle wood grain ticks on frame
    for gx in (7, 13, 20):
        cv.set(gx, 3, ced[3])
        cv.set(gx + 1, 26, ced[1])
    for gy in (8, 15, 22):
        cv.set(3, gy, ced[4])
        cv.set(26, gy, ced[1])

    # 1px recessed inner shadow on top/left + crisp cream gallery mat board (x=4..25, y=4..25)
    cv.rect(4, 4, 25, 25, cr[6])
    cv.hline(4, 25, 4, cr[3])
    cv.vline(4, 4, 25, cr[4])
    cv.hline(5, 25, 25, cr[5])
    cv.vline(25, 5, 25, cr[5])

    # Canvas interior (x=6..23, y=6..23 -> 18x18)
    # Warm textured linen base
    for y in range(6, 24):
        for x in range(6, 24):
            tone = cr[5] if (x + y * 2) % 5 != 0 else cr[4]
            if x + y < 18:
                tone = cr[6] if (x + y) % 3 != 0 else cr[5]
            cv.set(x, y, tone)

    # Soft kinari/sand organic geometric block on upper-right
    for y in range(7, 16):
        for x in range(14, 23):
            cv.set(x, y, kn[4] if (x + y) % 4 != 0 else kn[3])

    # Bold mid-century terracotta arch on lower-left (x=7..16, y=10..23)
    for y in range(10, 24):
        for x in range(7, 17):
            cx, cy = 11.5, 14.5
            inside = (y >= 15) or ((x - cx) ** 2 + (y - cy) ** 2 <= 21.0)
            if inside:
                if (x - 10) ** 2 + (y - 13) ** 2 < 6:
                    c = ak[6]
                elif x + y < 27:
                    c = br[5]
                elif x + y < 33:
                    c = br[4]
                else:
                    c = br[3]
                cv.set(x, y, c)

    # Overlapping deep navy sweeping crescent / bold circle on lower-right (cx=18, cy=18.5, r=5.2)
    for y in range(12, 24):
        for x in range(12, 24):
            d2 = (x - 18.2) ** 2 + (y - 18.5) ** 2
            if d2 <= 27.5:
                if d2 <= 7.5 and x < 18 and y < 18:
                    c = nv[4]
                elif x + y < 35:
                    c = nv[3]
                elif x + y < 39:
                    c = nv[2]
                else:
                    c = nv[1]
                cv.set(x, y, c)

    # Warm ochre/gold sun disc upper-left-center (cx=11, cy=9, r=2.3)
    for y in range(7, 13):
        for x in range(8, 15):
            d2 = (x - 11.0) ** 2 + (y - 9.2) ** 2
            if d2 <= 5.2:
                cv.set(x, y, yl[5] if x + y < 20 else yl[4])

    # Crisp cream negative-space organic arc & clean mid-century accent bar
    for t in range(10, 21):
        ay = int(round(18.0 - 3.5 * math.sin((t - 10) / 10.0 * math.pi)))
        cv.set(t, ay, cr[6])
    # Minimalist vertical charcoal accent motif on upper right
    cv.vline(19, 8, 12, ink[1])
    cv.hline(17, 19, 10, ink[1])

    # 1px subtle inner mat edge definition
    cv.hline(6, 23, 6, cr[3])
    cv.vline(6, 6, 23, cr[3])
    return cv.save("mo2k-c01-art-frame-large")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-art-triptych (3x2 = 48x32, Form Class B)
#    Three aligned slim-framed botanical and landscape prints forming a curated gallery wall
# ---------------------------------------------------------------------------
def draw_art_triptych() -> Path:
    cv = Canvas(3, 2)
    wd = R["wood"]
    ced = R["cedar"]
    cr = R["cream"]
    kn = R["kinari"]
    fol = R["foliage"]
    mid = R["midori"]
    br = R["brick"]
    yl = R["yellow"]
    org = R["orange"]
    tl = R["tile"]
    nv = R["navy"]
    pv = R["pavement"]

    frames = [(2, 4, 14, 26), (17, 4, 29, 26), (32, 4, 44, 26)]

    for idx, (x0, y0, x1, y1) in enumerate(frames):
        # 1px right & bottom wall shadow
        cv.vline(x1 + 1, y0 + 2, y1 + 1, pv[1])
        cv.hline(x0 + 2, x1 + 1, y1 + 1, pv[1])
        cv.set(x1 + 1, y0 + 1, pv[2])

        # Slim 1px walnut-oak frame (NO bulky top roof!)
        cv.hline(x0 + 1, x1 - 1, y0, ced[5])
        cv.set(x0, y0, ced[4])
        cv.set(x1, y0, wd[2])
        cv.vline(x0, y0 + 1, y1 - 1, ced[3])
        cv.vline(x1, y0 + 1, y1 - 1, wd[1])
        cv.hline(x0, x1, y1, wd[1])

        # Crisp white/cream mat board (1px border + 1px inner top shadow)
        cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, cr[6])
        cv.hline(x0 + 1, x1 - 1, y0 + 1, cr[4])
        cv.vline(x0 + 1, y0 + 1, y1 - 1, cr[5])

        # Inner art print area: (x0+2 .. x1-2, y0+2 .. y1-2) -> 9 x 19 px
        ax0, ay0, ax1, ay1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2

        if idx == 0:
            # Left print: Botanical Monstera & terracotta minimal pot on warm paper
            cv.rect(ax0, ay0, ax1, ay1, kn[5])
            # Soft warm arch backdrop
            for y in range(ay0 + 2, ay1 + 1):
                for x in range(ax0 + 1, ax1):
                    if y >= ay0 + 6 or (x - (ax0 + 4)) ** 2 + (y - (ay0 + 6)) ** 2 <= 14:
                        cv.set(x, y, cr[4])
            # Terracotta pot base
            cv.rect(ax0 + 3, ay1 - 3, ax0 + 5, ay1 - 1, br[4])
            cv.hline(ax0 + 3, ax0 + 5, ay1 - 3, br[5])
            cv.vline(ax0 + 5, ay1 - 3, ay1 - 1, br[3])
            # Stems & broad monstera leaves
            cv.line(ax0 + 4, ay1 - 4, ax0 + 3, ay0 + 5, fol[2])
            cv.line(ax0 + 4, ay1 - 5, ax0 + 6, ay0 + 8, fol[2])
            # Upper-left leaf cluster
            for dx, dy, col in [
                (1, 4, fol[5]), (2, 3, fol[5]), (3, 3, fol[4]), (1, 5, fol[4]),
                (2, 5, fol[3]), (3, 4, fol[4]), (2, 6, fol[3]), (4, 5, fol[3]),
                # Upper-right leaf
                (5, 6, fol[5]), (6, 6, fol[4]), (7, 7, fol[4]), (5, 7, fol[3]),
                (6, 8, fol[3]), (7, 8, fol[2]),
                # Lower-left leaf
                (1, 9, mid[5]), (2, 9, fol[4]), (3, 10, fol[3]), (2, 10, fol[3]),
                # Lower-right leaf
                (5, 11, fol[4]), (6, 11, fol[3]), (7, 12, fol[2]), (5, 12, fol[2]),
            ]:
                cv.set(ax0 + dx, ay0 + dy, col)

        elif idx == 1:
            # Center print: Golden Sun & Layered Rolling Hills Landscape
            for y in range(ay0, ay1 + 1):
                c = cr[6] if y < ay0 + 7 else cr[5]
                cv.hline(ax0, ax1, y, c)
            # Warm golden sun
            cv.disc(ax0 + 4.0, ay0 + 5.0, 2.4, yl[5])
            cv.set(ax0 + 5, ay0 + 6, yl[4])
            cv.set(ax0 + 4, ay0 + 7, yl[4])
            # Distant sage mountain ridge
            for x in range(ax0, ax1 + 1):
                hy = ay0 + 9 + int(1.5 * math.sin(x * 0.6))
                cv.vline(x, hy, ay1, mid[4] if x < ax0 + 5 else mid[3])
            # Mid ochre dune hill
            for x in range(ax0, ax1 + 1):
                hy = ay0 + 12 + (x - ax0) // 3
                cv.vline(x, hy, ay1, org[4] if x < ax0 + 4 else org[3])
            # Foreground terracotta ridge rising from right
            for x in range(ax0, ax1 + 1):
                hy = ay0 + 15 - (x - ax0) // 3
                cv.vline(x, hy, ay1, br[4] if x < ax0 + 5 else br[3])

        else:
            # Right print: Misty Coastal Horizon & Graceful Olive Botanical Branch
            for y in range(ay0, ay0 + 11):
                cv.hline(ax0, ax1, y, cr[5] if y > ay0 + 4 else kn[5])
            # Calm slate-blue sea bands at bottom
            cv.rect(ax0, ay0 + 11, ax1, ay0 + 13, tl[5])
            cv.rect(ax0, ay0 + 14, ax1, ay0 + 16, tl[4])
            cv.rect(ax0, ay0 + 17, ax1, ay1, nv[3])
            cv.hline(ax0 + 2, ax1 - 2, ay0 + 12, cr[6])
            cv.hline(ax0 + 3, ax1 - 3, ay0 + 15, tl[6])
            # Arching olive/eucalyptus branch sweeping from top-right
            cv.line(ax1, ay0 + 2, ax0 + 2, ay0 + 13, wd[3])
            leaves = [
                (6, 3, mid[5]), (5, 3, mid[4]),
                (7, 5, mid[4]), (6, 6, mid[3]),
                (4, 5, mid[5]), (3, 6, mid[4]),
                (5, 8, mid[4]), (4, 9, mid[3]),
                (2, 8, mid[5]), (1, 9, mid[4]),
                (3, 11, fol[3]), (1, 12, mid[4]),
            ]
            for dx, dy, col in leaves:
                cv.set(ax0 + dx, ay0 + dy, col)

    return cv.save("mo2k-c01-art-triptych")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-mirror-arch-wall (2x2 = 32x32, Form Class B)
#    Arched brass-framed living room wall mirror with clean diagonal glass reflection sheen
# ---------------------------------------------------------------------------
def draw_mirror_arch_wall() -> Path:
    cv = Canvas(2, 2)
    yl = R["yellow"]
    org = R["orange"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["tile"]
    pv = R["pavement"]
    wd = R["wood"]

    # Mirror geometry: x=5..25 (width 21, cx=15), y=2..29 (height 28)
    # Arch center at (15.0, 12.0), outer radius = 10.3, inner glass radius = 8.4
    cx, cy = 15.0, 12.0

    def in_shape(x: int, y: int, rx: float, y_bot: int) -> bool:
        if y > y_bot or y < int(cy - rx - 1):
            return False
        if y >= int(cy):
            return abs(x - cx) <= rx
        return (x - cx) ** 2 + (y - cy) ** 2 <= rx * rx

    # 1. Subtle 1-2px wall drop shadow shifted (+1, +1) & (+2, +1)
    for y in range(3, 31):
        for x in range(6, 28):
            if in_shape(x - 1, y - 1, 10.2, 28):
                cv.set(x, y, pv[0])
            elif in_shape(x - 2, y - 1, 10.2, 28):
                if cv.get(x, y) == CLEAR:
                    cv.set(x, y, pv[1])

    # 2. Slim 2px brushed brass frame (NO thick 5px cap!)
    for y in range(2, 30):
        for x in range(5, 26):
            if in_shape(x, y, 10.2, 28):
                # Check if outer outline pixel
                is_edge = not (
                    in_shape(x - 1, y, 10.2, 28)
                    and in_shape(x + 1, y, 10.2, 28)
                    and in_shape(x, y - 1, 10.2, 28)
                    and in_shape(x, y + 1, 10.2, 28)
                )
                if is_edge:
                    # Top-left rim catches bright gold light; bottom-right uses warm dark bronze outline
                    if x + y < 22:
                        cv.set(x, y, yl[2])
                    elif x + y < 34:
                        cv.set(x, y, yl[1])
                    else:
                        cv.set(x, y, wd[1])
                else:
                    # Inner 1px brass bezel ring
                    if x + y < 23:
                        cv.set(x, y, yl[5])
                    elif x + y < 33:
                        cv.set(x, y, yl[4])
                    elif x + y < 41:
                        cv.set(x, y, yl[3])
                    else:
                        cv.set(x, y, org[2])

    # Crisp flat brass bottom sill ledge (slim 2px)
    cv.hline(5, 25, 28, yl[3])
    cv.hline(6, 20, 28, yl[4])
    cv.hline(5, 25, 29, wd[1])

    # 3. Mirror glass interior (in_shape(..., 8.3, 27))
    for y in range(4, 28):
        for x in range(7, 24):
            if in_shape(x, y, 8.3, 27):
                # Base silvered mirror gradient (sky-blue to cool silver room reflection)
                v = (x - 7) * 0.45 + (y - 4) * 0.75
                if v < 6.5:
                    c = gl[5]
                elif v < 12.0:
                    c = cw[4]
                elif v < 18.0:
                    c = tl[6]
                elif v < 22.0:
                    c = tl[5]
                else:
                    c = tl[4]

                # Diagonal crisp glass reflection sheen bands (x + y)
                diag = x + y
                if diag in (21, 22, 23):
                    c = wh[6] if diag == 22 else cw[5]
                elif diag in (26, 27):
                    c = wh[5] if diag == 26 else gl[6]
                elif diag in (33, 34):
                    c = cw[5]

                # 1px inner frame recess shadow along top-left glass edge
                if not in_shape(x, y - 1, 8.3, 27) or not in_shape(x - 1, y, 8.3, 27):
                    c = gl[3] if x + y < 26 else tl[3]

                cv.set(x, y, c)

    # Sparkle gleam on upper-left brass arch
    cv.set(9, 5, wh[6])
    cv.set(10, 4, yl[5])
    return cv.save("mo2k-c01-mirror-arch-wall")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-clock-pendulum (1x2 = 16x32, Form Class B)
#    Minimalist walnut-and-brass wall clock with crisp white dial and small brass pendulum
# ---------------------------------------------------------------------------
def draw_clock_pendulum() -> Path:
    cv = Canvas(1, 2)
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    wh = R["white"]
    yl = R["yellow"]
    org = R["orange"]
    pv = R["pavement"]
    ink = R["ink"]

    # Slim modern pill/arch silhouette x=3..12 (width 10), y=2..28
    # 1px wall drop shadow on right & bottom (no corner pinhole)
    cv.vline(13, 5, 28, pv[1])
    cv.set(12, 28, pv[0])
    cv.hline(5, 12, 29, pv[1])
    cv.set(13, 4, pv[2])

    # Walnut outer housing: arched top (y=2..5) + slim vertical body (y=5..28)
    for y in range(2, 29):
        x0, x1 = 3, 12
        if y == 2:
            x0, x1 = 5, 10
        elif y == 3:
            x0, x1 = 4, 11
        elif y == 28:
            x0, x1 = 4, 11
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0 or x == x1 or y == 2 or y == 28
                or (y == 3 and x in (4, 11))
            )
            if is_border:
                if y == 2 or (y == 3 and x == 4) or (x == 3 and y < 14):
                    cv.set(x, y, ced[4])  # 1px slim top-left walnut catchlight
                else:
                    cv.set(x, y, dw[1])
            else:
                # Warm vertical walnut woodgrain
                grain = wd[4] if x in (4, 5, 9) else wd[3]
                if (x + y) % 5 == 0:
                    grain = wd[2]
                if x <= 5 and y < 15:
                    grain = ced[3]
                cv.set(x, y, grain)

    # Recessed pendulum window channel (x=5..10, y=14..26)
    cv.rect(5, 14, 10, 26, dw[1])
    cv.rect(6, 15, 9, 26, dw[2])
    cv.vline(5, 14, 26, dw[0])
    cv.hline(5, 10, 14, dw[0])
    cv.vline(10, 15, 26, wd[3])  # inner right catchlight of recess

    # Brass pendulum rod & gleaming circular bob
    cv.vline(7, 14, 22, yl[4])
    cv.vline(8, 14, 22, yl[2])
    # Round 4x4 brass bob (x=6..9, y=21..24)
    for by in range(21, 25):
        for bx in range(6, 10):
            if (bx in (6, 9)) and (by in (21, 24)):
                continue
            c = yl[5] if (bx + by <= 28) else (yl[4] if bx + by <= 30 else org[2])
            cv.set(bx, by, c)
    # Full 4x4 center rows + 2px top/bottom for smooth circle
    cv.set(6, 21, yl[4])
    cv.set(9, 24, dw[0])

    # Crisp circular white dial (cx=7.5, cy=8.5, r=3.8 -> x=4..11, y=5..12)
    # Slim brass bezel ring around dial
    for y in range(4, 14):
        for x in range(4, 12):
            d2 = (x - 7.5) ** 2 + (y - 8.5) ** 2
            if d2 <= 16.5:
                if d2 > 11.2:
                    cv.set(x, y, yl[4] if x + y < 16 else yl[2])
                else:
                    # Crisp white clock face with subtle top-left inner bevel
                    face = wh[6]
                    if x == 5 and y <= 8:
                        face = wh[4]
                    elif y == 6 and x <= 8:
                        face = wh[4]
                    cv.set(x, y, face)

    # Tiny brass 12 / 3 / 6 / 9 markers + dark clock hands (10:10)
    cv.set(7, 6, yl[2])
    cv.set(8, 11, yl[2])
    # Hands + center brass pin
    cv.set(6, 7, ink[0])
    cv.set(9, 7, ink[0])
    cv.set(8, 8, ink[0])
    cv.set(7, 8, yl[4])

    return cv.save("mo2k-c01-clock-pendulum")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-clock-round-big (1x1 = 16x16, Form Class B)
#    Crisp oversized matte-white round wall clock with bold hands and warm oak rim
# ---------------------------------------------------------------------------
def draw_clock_round_big() -> Path:
    cv = Canvas(1, 1)
    ced = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    br = R["brick"]
    pv = R["pavement"]

    cx, cy = 7.5, 7.5

    # 1px bottom-right wall drop shadow shifted (+0.7, +0.8)
    for y in range(1, 16):
        for x in range(1, 16):
            if (x - 8.2) ** 2 + (y - 8.3) ** 2 <= 44.0:
                cv.set(x, y, pv[1])

    # Round clock body (outer radius ~6.6 -> spans x=1..14, y=1..14)
    for y in range(1, 15):
        for x in range(1, 15):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 43.5:
                if d2 > 31.0:
                    # Slim 1-1.5px warm oak rim + material outline
                    if d2 > 38.0:
                        if x + y < 14:
                            c = ced[4]
                        elif x + y < 20:
                            c = wd[3]
                        else:
                            c = wd[1]
                    else:
                        if x + y < 14:
                            c = ced[6]
                        elif x + y < 19:
                            c = ced[5]
                        else:
                            c = ced[3]
                    cv.set(x, y, c)
                else:
                    # Matte-white dial interior with 1px top-left inner rim shadow
                    d_tl = (x - 8.1) ** 2 + (y - 8.1) ** 2
                    if d_tl > 31.0 and (x + y < 16):
                        c = cw[3]
                    else:
                        c = wh[6] if (x + y < 18) else wh[5]
                    cv.set(x, y, c)

    # Minimal 12, 3, 6, 9 tick marks
    cv.set(7, 3, cw[1])
    cv.set(8, 3, cw[1])
    cv.set(12, 7, cw[1])
    cv.set(7, 12, cw[1])
    cv.set(3, 8, cw[1])

    # Bold dark charcoal hands (hour pointing ~10, minute pointing ~2) + warm center pin
    cv.line(7, 7, 5, 5, kr[1])
    cv.line(8, 7, 11, 5, kr[1])
    cv.set(7, 8, kr[2])
    cv.set(7, 7, br[4])
    cv.set(8, 7, br[5])

    return cv.save("mo2k-c01-clock-round-big")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-curtain-sheer (3x3 = 48x48, Form Class C)
#    Floor-to-ceiling pleated warm-linen drape framing airy sunlit sheer curtains on a slim rod
# ---------------------------------------------------------------------------
def draw_curtain_sheer() -> Path:
    cv = Canvas(3, 3)
    dw = R["darkwood"]
    wd = R["wood"]
    yl = R["yellow"]
    kn = R["kinari"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    pv = R["pavement"]

    # 1. Floor-level soft grounded shadow under drape folds (y=46)
    for x in range(4, 45):
        if x <= 14 or x >= 33:
            cv.set(x, 46, pv[1])
        elif (x % 3) != 1:
            cv.set(x, 45, pv[3])

    # 2. Airy sunlit sheer inner curtains (x=12..35, y=4..44)
    # Soft vertical wave pleats catching warm window daylight
    sheer_pattern = [
        wh[5], wh[6], cr[6], wh[5], cw[4],  # pleat 1
        wh[5], wh[6], wh[6], wh[5], cw[3],  # pleat 2
        wh[4], wh[6],                       # center left hem (x=22,23)
        cw[4], wh[6],                       # center right hem (x=24,25)
        wh[6], wh[5], cw[4], wh[5], wh[6],  # pleat 3
        cr[6], wh[5], cw[3], wh[5], wh[4],  # pleat 4
    ]
    for y in range(4, 45):
        for idx, x in enumerate(range(12, 36)):
            c = sheer_pattern[idx]
            # Subtle sunlit window pane glow filtering through upper-middle sheer fabric
            if 9 <= y <= 34 and x not in (18, 19, 28, 29):
                # Mullion crossbar shadow hint behind sheer at y=21
                if y == 21 and c in (wh[6], cr[6]):
                    c = wh[4]
                elif c == wh[6] and (11 <= y <= 19 or 23 <= y <= 31):
                    c = cr[6] if (x + y) % 3 == 0 else wh[6]
            # Center parting slit (x=23..24) reveals narrow sliver of sunlit sky glass
            if x == 23 and 8 <= y <= 41:
                c = gl[6] if y < 28 else cr[6]
            if x == 24 and 8 <= y <= 41:
                c = wh[4]
            # Top gather pinch pleats under rod (y=4..6)
            if y == 4:
                c = cw[3] if idx % 2 == 0 else wh[5]
            elif y == 5 and idx % 4 == 3:
                c = cw[2]
            # Delicate wavy bottom sheer hem (y=43..44)
            wave_bot = 44 if (idx % 5 in (1, 2, 3)) else 43
            if y > wave_bot:
                continue
            if y == wave_bot:
                c = cw[3] if c != cw[2] else cw[2]
            cv.set(x, y, c)

    # 3. Left & Right heavy pleated warm-linen outer drapes
    # Left panel: x=4..13, Right panel: x=34..43 (each 10px wide, 3 lush vertical folds)
    def draw_linen_drape(x_start: int, is_left: bool) -> None:
        # 10px wide pleat ramp across 3 lush linen folds
        if is_left:
            cols = [kn[1], kn[4], cr[5], kn[3], kn[1], kn[4], cr[5], kn[3], kn[2], kn[0]]
        else:
            cols = [kn[0], kn[3], cr[5], kn[4], kn[1], kn[3], cr[4], kn[3], kn[2], kn[0]]

        for y in range(3, 46):
            # Subtle graceful inward cinch / natural drape sway near mid-lower height
            for dx in range(10):
                x = x_start + dx
                c = cols[dx]
                # Top pinch-pleat header (y=3..6)
                if y == 3:
                    c = kn[0] if dx in (0, 4, 9) else cr[5]
                elif y in (4, 5):
                    if dx in (3, 7):
                        c = kn[1]
                # Gentle warm sunlight gradient brightening upper-inner edge near window
                if 10 <= y <= 32:
                    if is_left and dx in (6, 7) and c == cr[5]:
                        c = cr[6]
                    elif not is_left and dx in (2, 3) and c == cr[5]:
                        c = cr[6]
                # Subtle linen weave texture
                if (x * 3 + y) % 11 == 0 and c in (kn[3], kn[4]):
                    c = kn[2] if c == kn[3] else kn[3]

                # Stylish linen tieback band at y=26..27 with gentle waist cinch
                if y in (25, 28) and dx in (0, 9):
                    if (is_left and dx == 0) or (not is_left and dx == 9):
                        continue
                if y in (26, 27):
                    if (is_left and dx == 0) or (not is_left and dx == 9):
                        continue
                    if dx in (1, 8):
                        c = kn[0]
                    else:
                        c = cr[5] if y == 26 else kn[2]
                        if dx in (3, 6):
                            c = cr[6] if y == 26 else kn[3]

                # Undulating heavy pleated bottom hem (y=44..45)
                fold_low = dx in (1, 2, 5, 6, 7)
                max_y = 45 if fold_low else 44
                if y > max_y:
                    continue
                if y == max_y:
                    c = kn[0] if dx in (0, 4, 9) else kn[1]
                cv.set(x, y, c)

    draw_linen_drape(4, True)
    draw_linen_drape(34, False)

    # 4. Slim walnut & brass curtain rod at top (y=2..3, x=1..46)
    cv.hline(3, 44, 2, wd[5])
    cv.hline(3, 44, 3, dw[1])
    # Wall mounting brackets
    for bx in (8, 23, 39):
        cv.set(bx, 1, dw[2])
        cv.set(bx, 4, dw[1])
    # Brass finials on both ends (x=1..2 and x=45..46)
    for fx in (1, 2, 45, 46):
        cv.set(fx, 2, yl[5] if fx in (1, 45) else yl[4])
        cv.set(fx, 3, yl[2])
    cv.set(1, 1, yl[3])
    cv.set(46, 1, yl[3])
    # Curtain rings along rod
    for rx in (5, 8, 11, 14, 18, 22, 26, 30, 34, 37, 40, 43):
        cv.set(rx, 2, yl[4])
        cv.set(rx, 3, yl[2])

    return cv.save("mo2k-c01-curtain-sheer")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-blinds-wood (2x2 = 32x32, Form Class B)
#    Warm walnut slatted window blinds partially tilted with sunlit horizontal highlight lines
# ---------------------------------------------------------------------------
def draw_blinds_wood() -> Path:
    cv = Canvas(2, 2)
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    kn = R["kinari"]
    gl = R["glass"]
    yl = R["yellow"]
    pv = R["pavement"]

    # 1px bottom-right wall drop shadow
    cv.vline(30, 4, 29, pv[1])
    cv.hline(4, 30, 29, pv[1])

    # Slim 3px top wooden valance headrail (x=2..29, y=2..4) — slim Class B!
    cv.hline(2, 29, 2, ced[5])
    cv.set(2, 2, ced[4])
    cv.set(29, 2, wd[2])
    cv.hline(2, 29, 3, wd[4])
    cv.hline(2, 29, 4, dw[1])
    cv.vline(2, 2, 4, wd[2])
    cv.vline(29, 2, 4, dw[1])

    # 7 crisp horizontal tilted walnut slats (y=5..25, 3px pitch each)
    for s in range(7):
        sy = 5 + s * 3
        # Top 1px of slat catches bright warm window sunlight
        for x in range(3, 29):
            # Sunlit glow peaking across center-left window zone
            in_sun = (5 <= x <= 25) and (1 <= s <= 5)
            top_c = yl[5] if (in_sun and 7 <= x <= 21 and s in (2, 3, 4)) else (ced[6] if in_sun else ced[4])
            mid_c = ced[3] if in_sun else wd[4]
            if (x + s * 3) % 7 == 0:
                mid_c = wd[3]
            # Partially tilted gap on row sy+2: shows sliver of bright daylight sky in middle slats!
            if 1 <= s <= 5 and 5 <= x <= 26:
                gap_c = gl[6] if (8 <= x <= 23) else gl[5]
            else:
                gap_c = dw[2]

            cv.set(x, sy, top_c)
            cv.set(x, sy + 1, mid_c)
            cv.set(x, sy + 2, gap_c)

        # Left & right slat ends
        cv.vline(3, sy, sy + 1, wd[2])
        cv.vline(28, sy, sy + 1, dw[1])
        cv.set(3, sy + 2, CLEAR)
        cv.set(28, sy + 2, pv[2])

    # Two vertical woven cream fabric ladder tapes (x=7..8 and x=23..24)
    for lx in (7, 23):
        for y in range(5, 27):
            is_rung = (y - 5) % 3 == 2
            cv.set(lx, y, cr[6] if not is_rung else kn[3])
            cv.set(lx + 1, y, cr[4] if not is_rung else kn[2])

    # Weighted walnut bottom rail (x=3..28, y=26..28)
    cv.hline(3, 28, 26, ced[5])
    cv.hline(3, 28, 27, wd[3])
    cv.hline(3, 28, 28, dw[1])
    cv.set(3, 27, wd[2])
    cv.set(28, 27, dw[1])

    # Right-side tilt wand & pull cord with wooden acorn tassel (x=26..27)
    for y in range(5, 21):
        cv.set(26, y, cr[5] if y % 2 == 0 else kn[3])
    # Wooden acorn pull knob at (26..27, 20..22)
    cv.rect(26, 20, 27, 22, ced[4])
    cv.set(26, 20, ced[6])
    cv.set(27, 22, dw[1])

    return cv.save("mo2k-c01-blinds-wood")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-wall-shelves-deco (2x1 = 32x16, Form Class B)
#    Floating oak wall shelf holding tiny trailing ivy, framed postcard, and ceramic candle
#    Rule: crisp 3-4px top plank surface holding tiny trailing ivy, framed postcard,
#          and ceramic candle + bottom shadow.
# ---------------------------------------------------------------------------
def draw_wall_shelves_deco() -> Path:
    cv = Canvas(2, 1)
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fol = R["foliage"]
    mid = R["midori"]
    cr = R["cream"]
    br = R["brick"]
    gl = R["glass"]
    yl = R["yellow"]
    org = R["orange"]
    pv = R["pavement"]

    # 1. Soft wall cast shadow beneath floating shelf (y=13..14, x=3..30)
    cv.hline(3, 29, 13, pv[0])
    cv.hline(4, 30, 14, pv[1])
    cv.set(30, 11, pv[1])
    cv.set(30, 12, pv[1])

    # 2. Floating oak plank:
    #    3px top surface (y=8..10, x=2..29) + 2px front thickness (y=11..12) -> total crisp 3-4px top plank!
    cv.rect(2, 8, 29, 10, ced[5])
    cv.hline(2, 29, 8, ced[3])   # back wall contact line
    cv.hline(3, 28, 9, ced[5])   # top plank body
    cv.hline(2, 29, 10, ced[6])  # bright front top bevel edge
    for gx in (8, 15, 22, 26):
        cv.set(gx, 9, ced[4])
    # Front vertical plank face (y=11..12)
    cv.hline(2, 29, 11, ced[3])
    cv.hline(2, 29, 12, wd[1])
    cv.vline(2, 8, 12, wd[2])
    cv.vline(29, 8, 12, dw[1])

    # 3. Center: Framed mini postcard leaning on shelf (x=12..20, y=1..9)
    cv.vline(21, 2, 9, pv[2])  # tiny postcard shadow on wall
    cv.rect(12, 1, 20, 9, dw[1])
    cv.hline(12, 19, 1, wd[4])
    cv.vline(12, 1, 8, wd[3])
    # White mat + colorful coastal/sunset mini print (x=13..19, y=2..8)
    cv.rect(13, 2, 19, 8, cr[6])
    cv.rect(14, 3, 18, 5, gl[5])
    cv.hline(14, 18, 3, gl[6])
    cv.set(17, 4, yl[5])  # tiny sun
    cv.hline(14, 18, 6, org[4])
    cv.hline(14, 18, 7, br[4])

    # 4. Right: Ceramic scented candle jar (x=23..27, y=5..9) + glowing flame (y=2..4)
    cv.rect(23, 5, 27, 9, cr[5])
    cv.hline(23, 27, 5, cr[6])  # elliptical top rim highlight
    cv.set(25, 5, cr[3])        # wax pool / wick center
    cv.vline(23, 6, 9, cr[6])   # lit left ceramic cylinder
    cv.vline(26, 6, 9, cr[4])
    cv.vline(27, 5, 9, cr[2])   # shaded right ceramic edge
    cv.hline(23, 27, 9, cr[1])  # grounded base on plank
    # Tiny terracotta label on jar
    cv.rect(24, 7, 25, 8, br[5])
    # Warm candle flame
    cv.set(25, 4, org[4])
    cv.set(25, 3, yl[5])
    cv.set(24, 3, yl[4])

    # 5. Left: Small terracotta pot (x=4..9, y=4..9) + lush trailing ivy cascading down to y=15!
    cv.rect(5, 5, 9, 9, br[4])
    cv.hline(4, 9, 5, br[5])
    cv.vline(5, 6, 9, br[5])
    cv.vline(9, 5, 9, br[2])
    cv.hline(5, 9, 9, br[1])

    # Bushy crown + trailing ivy vines draping over front of oak shelf
    ivy_pixels = [
        # Top crown
        (5, 3, fol[5]), (6, 2, fol[6]), (7, 3, fol[5]), (8, 3, fol[4]),
        (4, 4, fol[5]), (5, 4, fol[4]), (6, 4, fol[5]), (7, 4, fol[3]), (8, 4, fol[4]), (9, 4, fol[2]),
        (3, 5, fol[5]), (4, 6, fol[4]), (5, 6, fol[3]),
        # Left trailing vine 1 (x=3..5, y=7..15)
        (4, 7, fol[5]), (5, 7, fol[3]),
        (3, 8, fol[5]), (4, 8, fol[4]),
        (4, 9, fol[5]), (5, 9, fol[3]),
        (3, 10, fol[6]), (4, 10, fol[4]),
        (3, 11, fol[4]), (4, 11, fol[3]),
        (4, 12, fol[5]), (3, 13, fol[4]), (4, 13, fol[2]),
        (3, 14, fol[5]), (4, 15, fol[3]),
        # Second shorter trailing sprig (x=6..8, y=8..13)
        (7, 8, fol[4]), (6, 9, fol[5]), (7, 9, fol[3]),
        (6, 10, fol[4]), (7, 11, fol[5]), (8, 11, fol[2]),
        (7, 12, fol[4]), (6, 13, mid[4]),
    ]
    for ix, iy, col in ivy_pixels:
        cv.set(ix, iy, col)

    return cv.save("mo2k-c01-wall-shelves-deco")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-tapestry-woven (2x2 = 32x32, Form Class C)
#    Handwoven cream-and-ochre macrame fiber wall hanging suspended from a wooden dowel
# ---------------------------------------------------------------------------
def draw_tapestry_woven() -> Path:
    cv = Canvas(2, 2)
    ced = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    kn = R["kinari"]
    yl = R["yellow"]
    org = R["orange"]
    br = R["brick"]
    pv = R["pavement"]

    # 1. Brass wall peg at (15..16, 1) + diagonal cotton hanging cord triangle
    cv.set(15, 1, yl[5])
    cv.set(16, 1, yl[3])
    cv.line(15, 2, 6, 5, cr[4])
    cv.line(16, 2, 25, 5, cr[3])

    # 2. Horizontal wooden dowel rod (x=3..28, y=5..6) + finial knobs + 1px shadow
    cv.hline(4, 28, 7, pv[1])
    cv.hline(3, 28, 5, ced[5])
    cv.hline(3, 28, 6, wd[3])
    # Rounded end finials (x=2..3 and x=28..29)
    cv.set(2, 5, ced[6])
    cv.set(2, 6, ced[3])
    cv.set(29, 5, ced[4])
    cv.set(29, 6, wd[1])

    # 3. Handwoven macrame body (x=5..26, width 22, cx=15.5)
    # Row 7: lark's head mounting knots looped over dowel
    for x in range(5, 27):
        cv.set(x, 6, cr[5] if x % 2 == 1 else ced[4])
        cv.set(x, 7, cr[6] if x % 2 == 1 else cr[3])

    # Main woven chevron & closed-diamond boho textile (y=8..19)
    for y in range(8, 20):
        x_lo, x_hi = 5, 26
        cv.set(x_hi + 1, y + 1, pv[1])

        for x in range(x_lo, x_hi + 1):
            dist_c = abs(x - 15.5)
            mdist = dist_c + abs(y - 12.0) * 1.25
            # Outer twisted rope border cords
            if x in (x_lo, x_hi):
                c = cr[5] if (y % 2 == 0 and x == x_lo) else cr[2]
            # Closed raised ochre-gold braided diamond medallion (y=8..16)
            elif 3.4 <= mdist <= 5.2:
                c = yl[5] if (x < 16 and y <= 12) else (yl[4] if x < 17 else yl[3])
            elif mdist < 3.4:
                # Warm terracotta & cream woven center diamond core
                c = br[5] if mdist >= 1.6 else cr[6]
            elif y in (17, 18):
                # Warm ochre horizontal bobble-knot stripe
                c = yl[5] if (x % 2 == 0) else org[3]
            elif y == 19:
                # Cream braided V-hem transition bar
                c = cr[5] if (x % 2 == 0) else kn[3]
            else:
                # Tactile cream & kinari macrame square-knot texture
                knot = (x + y) % 3
                if knot == 0:
                    c = cr[6] if x < 18 else cr[5]
                elif knot == 1:
                    c = cr[4]
                else:
                    c = kn[3]
            cv.set(x, y, c)

    # 4. Delicate V-pointed vertical macrame fringe tassels (x=5..26, y=20..30)
    for x in range(5, 27):
        dist = int(abs(x - 15.5))
        y_start = 20
        y_end = 30 - (dist * 6) // 11
        for y in range(y_start, y_end + 1):
            # Subtle airy fiber separation on the very last tip pixel of every 3rd cord
            if y == y_end and (x % 3 == 1):
                cv.set(x, y, pv[2])
                continue
            if x % 2 == 0:
                c = cr[6] if y < y_start + 3 else (cr[5] if y < y_end else cr[4])
            else:
                c = kn[4] if y < y_end - 1 else kn[2]
            # Subtle V-chevron knot ridge midway down the fringe
            if y == 23 - dist // 3 and y < y_end:
                c = yl[4] if x % 2 == 0 else cr[3]
            cv.set(x, y, c)
        if x == 26:
            cv.vline(27, 20, y_end, pv[1])

    return cv.save("mo2k-c01-tapestry-woven")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-wall-tv-mount (3x2 = 48x32, Form Class B)
#     Ultra-thin wall-mounted 75-inch flatscreen OLED TV displaying atmospheric city nightscape
#     Rule: physically slim (1-2px frame depth + subtle drop shadow along bottom-right edge)
#           — NEVER put giant 5px blocky roofs on wall-mounted OLED TVs!
# ---------------------------------------------------------------------------
def draw_wall_tv_mount() -> Path:
    cv = Canvas(3, 2)
    kr = R["kuro"]
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    pk = R["pink"]
    org = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    pv = R["pavement"]
    red = R["red"]

    # TV bounds: x=2..44 (43px wide), y=3..27 (25px tall) -> crisp 16:9 cinema proportions
    # 1. Subtle 1-2px bottom-right wall drop shadow
    cv.vline(45, 5, 28, pv[0])
    cv.vline(46, 6, 28, pv[1])
    cv.hline(4, 45, 28, pv[0])
    cv.hline(5, 46, 29, pv[1])

    # 2. Ultra-slim 1px metallic top edge + 1px razor-thin OLED charcoal bezel (NO 5px blocky roof!)
    cv.rect(2, 3, 44, 27, kr[0])
    cv.hline(3, 43, 3, st[3])     # 1px brushed titanium top lip
    cv.hline(4, 24, 3, st[4])     # top-left catchlight on slim lip
    cv.vline(2, 4, 26, kr[2])     # 1px slim left bezel catchlight
    cv.hline(3, 43, 27, kr[1])    # 1px bottom chin bezel
    cv.set(42, 27, red[3])        # tiny standby/cinema indicator LED
    cv.set(23, 27, st[3])         # tiny center brand badge pixel

    # 3. Expansive OLED display (x=3..43, y=4..26 -> 41 x 23 px)
    # A. Twilight night sky gradient (y=4..16)
    for y in range(4, 17):
        for x in range(3, 44):
            if y <= 6:
                c = nv[0] if x > 18 else nv[1]
            elif y <= 9:
                c = nv[1] if (x + y) % 5 != 0 else nv[2]
            elif y <= 12:
                c = nv[2] if x > 28 else bl[1]
            elif y <= 14:
                c = pk[1] if 10 <= x <= 34 else nv[2]
            else:
                c = org[1] if 12 <= x <= 32 else pk[1]
            cv.set(x, y, c)

    # Crescent moon & crisp stars in upper sky
    cv.set(37, 6, yl[5])
    cv.set(38, 6, wh[6])
    cv.set(38, 7, yl[5])
    cv.set(37, 8, yl[4])
    for sx, sy, sc in [(8, 6, wh[5]), (15, 5, gl[6]), (26, 6, yl[4]), (32, 5, wh[4]), (41, 8, gl[5])]:
        cv.set(sx, sy, sc)

    # B. Distant silhouette skyline layer (bl[0] / nv[1])
    distant_bldgs = [
        (4, 11, 7), (9, 10, 12), (15, 9, 18), (21, 11, 24), (27, 8, 30), (33, 11, 36), (39, 10, 42)
    ]
    for bx0, by0, bx1 in distant_bldgs:
        cv.rect(bx0, by0, bx1, 19, nv[1])

    # C. Foreground skyscraper skyline (y=7..19) with lit windows & rooftop beacons
    towers = [
        (3, 12, 6, kr[1]),
        (7, 9, 11, kr[0]),
        (12, 13, 15, kr[1]),
        (16, 7, 20, kr[0]),   # Hero central spire tower
        (21, 11, 25, kr[1]),
        (26, 9, 30, kr[0]),
        (31, 13, 34, kr[1]),
        (35, 10, 39, kr[0]),
        (40, 12, 43, kr[1]),
    ]
    # Hero spire antenna
    cv.vline(18, 5, 6, st[4])
    cv.set(18, 5, red[4])
    cv.set(28, 8, red[3])

    for bx0, by0, bx1, body_c in towers:
        cv.rect(bx0, by0, bx1, 19, body_c)
        # Subtle moonlight edge highlight on left side of towers
        cv.vline(bx0, by0, 18, kr[2] if body_c == kr[1] else kr[1])
        # Glowing office/apartment windows
        for wy in range(by0 + 1, 19, 2):
            for wx in range(bx0 + 1, bx1):
                hval = (wx * 7 + wy * 13) % 11
                if hval in (0, 1, 2):
                    cv.set(wx, wy, yl[5] if hval == 0 else yl[3])
                elif hval in (3, 4):
                    cv.set(wx, wy, org[4])
                elif hval in (5, 6):
                    cv.set(wx, wy, gl[5] if hval == 5 else tl[4])

    # D. Illuminated waterfront highway / bridge & harbor horizon (y=19..20)
    cv.hline(3, 43, 19, kr[1])
    for x in range(4, 43, 3):
        cv.set(x, 19, yl[5] if x % 2 == 0 else org[4])
        if x + 1 <= 42:
            cv.set(x + 1, 19, gl[5] if x % 6 == 1 else red[4])

    # E. Night harbor water & shimmering neon city reflections (y=20..26)
    for y in range(20, 27):
        for x in range(3, 44):
            base = nv[0] if y >= 24 else nv[1]
            if (x + y) % 4 == 0:
                base = bl[1]
            cv.set(x, y, base)

    # Shimmering vertical water reflection streaks under bright towers
    reflections = [
        (5, yl[3]), (9, org[4]), (10, yl[4]), (14, gl[4]),
        (17, yl[5]), (18, org[4]), (19, yl[3]),
        (23, pk[3]), (27, gl[5]), (28, yl[4]),
        (33, org[3]), (37, yl[4]), (38, gl[4]), (41, yl[3]),
    ]
    for rx, rcol in reflections:
        for ry in range(20, 26):
            if (ry + rx) % 2 == 0:
                cv.set(rx, ry, rcol if ry <= 22 else (org[2] if rcol in (yl[5], yl[4], org[4]) else bl[2]))

    # Subtle diagonal top-left OLED glass specular sheen
    for d in range(6):
        if cv.get(4 + d, 5) == nv[1]:
            cv.set(4 + d, 5, nv[2])
        if d < 4 and cv.get(4 + d, 6) in (nv[0], nv[1]):
            cv.set(4 + d, 6, nv[2])

    return cv.save("mo2k-c01-wall-tv-mount")


def render_preview_4x(paths: list[Path], out_path: Path) -> None:
    """Render a clean 4x pixel-art inspection sheet on a neutral mid-tone backdrop."""
    scale = 4
    pad = 16
    cols = 5
    cell_w = 48 * scale + pad
    cell_h = 48 * scale + pad + 12
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad, rows * cell_h + pad), (46, 44, 58, 255))

    # Draw subtle 16px-equivalent checkerboard inside each sprite's exact tile footprint
    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w + (48 * scale - up.width) // 2
        oy = pad + row * cell_h + (48 * scale - up.height) // 2

        # Tile grid backdrop so exact dimensions & wall drop shadows are clearly visible
        bg = Image.new("RGBA", up.size, (196, 190, 180, 255))
        bg_px = bg.load()
        for yy in range(up.height):
            for xx in range(up.width):
                if ((xx // (8 * scale)) + (yy // (8 * scale))) % 2 == 1:
                    bg_px[xx, yy] = (182, 176, 166, 255)
        sheet.paste(bg, (ox, oy))
        sheet.alpha_composite(up, (ox, oy))

    sheet.save(out_path)


def main() -> None:
    paths = [
        draw_art_frame_large(),
        draw_art_triptych(),
        draw_mirror_arch_wall(),
        draw_clock_pendulum(),
        draw_clock_round_big(),
        draw_curtain_sheer(),
        draw_blinds_wood(),
        draw_wall_shelves_deco(),
        draw_tapestry_woven(),
        draw_wall_tv_mount(),
    ]
    preview = HERE / "preview_4x.png"
    render_preview_4x(paths, preview)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR} and {preview}")


if __name__ == "__main__":
    main()
