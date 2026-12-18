#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b02.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b02
Title: 한국 고등학교 교실·복도·보건실·과학실 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult survival RPG top-down (distinct top plane + front face, moody overcast/fluorescent top-left light)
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        """Scanline fill for integer convex/concave polygons."""
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y + 0.5 - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w02-sch-blk — 64x32px (4x2, Class A)
# 급히 적은 구조 메시지 적힌 초록 칠판 — Classic dark-green Korean classroom
# chalkboard scrawled with urgent chalk warnings.
# ---------------------------------------------------------------------------
def make_sch_blk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    mid = R["midori"]
    mos = R["moss"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    kur = R["kuro"]

    # Grounded wall-mount / chalk-tray underside cast shadow (y=29..30)
    c.rect(3, 29, 60, 30, kur[0])
    c.hline(5, 58, 30, ink[0])

    # --- 3/4 Wooden Chalkboard Top Ledge & Outer Frame (x=1..62, y=4..27) ---
    c.rect(1, 4, 62, 27, dwd[0])
    # Visible 3/4 horizontal top plane of wood molding (y=5..6)
    c.hline(2, 61, 5, ced[5])
    c.hline(2, 40, 5, ced[6])  # top-left fluorescent sheen
    c.hline(2, 61, 6, wod[4])
    # Front upper wood molding strip (y=7)
    c.hline(2, 61, 7, wod[2])
    # Left & right vertical wood side frames
    for y in range(6, 26):
        c.px(2, y, wod[4])
        c.px(3, y, dwd[2])
        c.px(60, y, dwd[2])
        c.px(61, y, wod[2])

    # Small framed Korean National Flag (태극기) plaque mounted above center (x=27..36, y=1..6)
    c.rect(27, 1, 36, 6, dwd[0])
    c.hline(28, 35, 1, ced[5])  # top 3/4 rim of frame
    c.rect(28, 2, 35, 5, wht[5])
    c.frame(27, 1, 36, 6, wod[3])
    c.hline(28, 35, 1, ced[5])
    # Tiny Taegeuk circle & trigrams
    c.px(31, 3, red[3])
    c.px(32, 3, red[3])
    c.px(31, 4, blu[3])
    c.px(32, 4, blu[3])
    c.px(29, 2, kur[2])
    c.px(34, 2, kur[2])
    c.px(29, 5, kur[2])
    c.px(34, 5, kur[2])

    # --- Dark-Green Korean Classroom Chalkboard Slate (x=4..59, y=8..24) ---
    for y in range(8, 25):
        for x in range(4, 60):
            # Subtle moody top-left to bottom-right slate gradient
            if x + y < 32:
                base = mid[2]
            elif x + y < 58:
                base = fol[1]
            else:
                base = mid[1]
            c.px(x, y, base)

    # Inner recessed frame shadow along top & left of green slate
    c.hline(4, 59, 8, fol[0])
    c.vline(4, 8, 24, fol[0])

    # Dusty chalk-eraser wipe cloud streaks across center-left & center
    for y in range(10, 21):
        for x in range(7, 44):
            if ((x * 5 + y * 11) % 13 == 0) and (11 <= x <= 41):
                c.px(x, y, mid[3])
            elif ((x * 3 + y * 7) % 19 == 0) and (8 <= x <= 26):
                c.px(x, y, mos[2])

    # --- Right-side Classic Korean Classroom Duty Roster Column ('주번 / 날짜', x=47..59) ---
    c.vline(47, 9, 23, mid[4])  # vertical ruled white/faded chalk divider
    c.hline(48, 58, 11, mid[4])
    # Tiny '11/18' date & duty names in chalk
    c.hline(49, 51, 9, cwh[4])
    c.px(53, 9, cwh[4])
    c.hline(55, 57, 9, cwh[4])
    c.hline(49, 52, 13, cwh[3])
    c.hline(54, 57, 13, yel[4])

    # Hastily taped paper Quarantine Notice on right side (x=50..57, y=15..22)
    c.rect(50, 15, 57, 22, ink[0])
    c.rect(50, 15, 56, 21, crm[5])
    c.px(53, 14, yel[4])  # yellow masking tape bit at top
    c.hline(51, 55, 16, red[3])  # red emergency header
    c.hline(51, 55, 18, kur[3])
    c.hline(51, 54, 20, kur[3])
    c.px(55, 20, red[2])  # red official stamp

    # --- Urgent Scrawled Survival & Rescue Chalk Messages ---
    # 1) Bold urgent WHITE chalk "SOS" + Korean block glyphs ("옥상 대피!" style) on left (x=6..25, y=10..18)
    # 'S' (x=7..9, y=10..14)
    c.hline(7, 9, 10, wht[6])
    c.px(7, 11, wht[6])
    c.hline(7, 9, 12, wht[6])
    c.px(9, 13, wht[5])
    c.hline(7, 9, 14, wht[6])
    # 'O' (x=11..13, y=10..14)
    c.frame(11, 10, 13, 14, wht[6])
    # 'S' (x=15..17, y=10..14)
    c.hline(15, 17, 10, wht[6])
    c.px(15, 11, wht[6])
    c.hline(15, 17, 12, wht[6])
    c.px(17, 13, wht[5])
    c.hline(15, 17, 14, wht[6])
    # Exclamation '!' (x=19, y=10..14)
    c.vline(19, 10, 12, yel[5])
    c.px(19, 14, yel[5])

    # Double urgent chalk underline & arrow pointing up-right toward roof stairs
    c.hline(6, 20, 16, yel[4])
    c.hline(8, 19, 17, yel[3])
    # Hangul-like survival message "옥상으로 4명" below (x=7..24, y=19..22)
    c.frame(7, 19, 9, 20, wht[5])
    c.hline(7, 10, 21, wht[4])
    c.px(8, 22, wht[4])
    c.vline(12, 19, 22, wht[5])
    c.px(13, 20, wht[5])
    c.hline(15, 17, 19, wht[5])
    c.hline(15, 17, 21, wht[4])
    # Upward evac arrow (x=21..25, y=18..22)
    c.line(20, 22, 24, 18, yel[5])
    c.hline(22, 24, 18, yel[5])
    c.vline(24, 18, 20, yel[5])

    # 2) Center PINK/RED Chalk Warning Box & "열지마! / 감염" (x=27..44, y=10..22)
    c.frame(27, 10, 44, 17, pnk[4])
    c.px(27, 10, Fol := mid[2])  # slight hand-drawn corner break
    # Warning triangle / X inside left of box (x=29..32, y=12..15)
    c.line(29, 12, 32, 15, red[4])
    c.line(32, 12, 29, 15, red[4])
    # Urgent pink/red Hangul strokes "열지마!" (x=34..42, y=12..15)
    c.rect(34, 12, 35, 13, pnk[5])
    c.vline(36, 12, 15, pnk[4])
    c.hline(38, 39, 12, pnk[5])
    c.px(38, 14, pnk[4])
    c.px(39, 15, pnk[4])
    c.vline(42, 11, 13, wht[6])
    c.px(42, 15, wht[6])

    # Survivor day tally marks '||||/ ||' below box (x=28..37, y=19..22)
    for tx in (28, 30, 32, 34):
        c.vline(tx, 19, 22, cwh[4])
    c.line(27, 22, 35, 19, yel[4])  # 5th slash
    c.vline(37, 19, 22, cwh[4])
    c.vline(39, 19, 22, cwh[4])

    # Ominous dark dried blood hand-smear trailing down lower-right slate (x=42..46, y=18..24)
    c.rect(43, 19, 45, 21, red[1])
    c.px(42, 20, red[2])
    c.vline(43, 21, 24, red[0])
    c.vline(45, 20, 23, red[1])

    # --- Protruding 3/4 Aluminum & Wood Chalk Tray (분필받이, x=1..62, y=24..28) ---
    # Visible top shelf plane of chalk tray (y=24..26)
    c.hline(2, 61, 24, stl[2])  # inner back shadow against slate
    c.hline(2, 61, 25, stl[5])  # bright top metallic shelf plane
    c.hline(2, 61, 26, stl[4])
    # Front vertical lip of chalk tray (y=27..28)
    c.hline(2, 61, 27, stl[2])
    c.hline(2, 61, 28, ink[0])
    c.px(1, 25, ink[0])
    c.px(1, 26, stl[3])
    c.px(1, 27, ink[0])
    c.px(62, 25, ink[0])
    c.px(62, 26, stl[2])
    c.px(62, 27, ink[0])

    # Classic Blue Korean Blackboard Eraser (칠판지우개) sitting on tray (x=14..20, y=23..26)
    c.rect(14, 23, 20, 26, ink[0])
    c.hline(15, 19, 23, blu[4])  # molded blue plastic grip top
    c.hline(15, 19, 24, blu[3])
    c.hline(15, 19, 25, crm[4])  # chalk-dusted felt pad bottom

    # Mechanical green/grey chalk-eraser vacuum box mounted at left end below tray (분필털이기, x=4..10, y=25..29)
    c.rect(4, 25, 10, 29, ink[0])
    c.hline(5, 9, 25, mid[5])
    c.rect(5, 26, 9, 28, mid[3])
    c.px(6, 27, red[3])  # power switch LED

    # Loose colorful chalk sticks scattered in tray groove (y=25)
    c.hline(24, 26, 25, wht[6])
    c.hline(31, 33, 25, yel[5])
    c.hline(36, 37, 25, pnk[4])
    c.hline(48, 50, 25, wht[6])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-sch-desk — 48x32px (3x2, Class A)
# 쓰러진 학생 책상·의자 바리케이드 2조 — Stacked wooden-and-steel school desks
# and chairs piled hastily as a door block.
# ---------------------------------------------------------------------------
def make_sch_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    wht = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]

    # Grounded contact shadow beneath the 2-desk barricade pile (y=26..30)
    c.ellipse(23.5, 28.0, 21.5, 3.0, kur[0])
    c.ellipse(23.5, 28.2, 18.0, 2.0, ink[0])

    # Fallen open student textbook & spilled pencil case on floor in front (x=18..25, y=26..30)
    c.rect(18, 26, 25, 29, ink[0])
    c.rect(19, 27, 21, 28, wht[5])
    c.rect(22, 27, 24, 28, crm[4])
    c.px(21, 27, blu[3])

    # =======================================================================
    # BASE LEFT: Upright / slightly skewed Korean High School Desk #1 (x=2..24, y=12..28)
    # =======================================================================
    # Grey tubular steel legs & under-desk steel book-box (책상 서랍통, y=18..28)
    for lx in (4, 21):
        c.vline(lx, 19, 28, ink[0])
        c.vline(lx + 1, 19, 27, stl[3] if lx == 4 else stl[2])
        c.px(lx, 28, kur[1])  # black rubber foot cap
        c.px(lx + 1, 28, ink[0])
    # Rear inner legs (shorter in 3/4 depth)
    c.vline(7, 20, 25, stl[1])
    c.vline(19, 20, 25, stl[1])
    # Side bag hook on left leg with dangling navy school bag strap
    c.px(3, 19, stl[4])
    c.vline(3, 20, 25, nav[2])
    c.px(2, 25, nav[3])

    # Steel under-desk open cubby box (x=5..21, y=19..22)
    c.rect(5, 19, 21, 22, ink[0])
    c.rect(6, 19, 20, 21, ibu[2])
    c.hline(7, 15, 20, ink[0])  # dark cubby opening
    c.hline(8, 12, 20, wht[4])  # white workbook peeking inside cubby

    # Laminated Wood-Grain Desktop #1 (3/4 top plane: x=2..24, y=12..18)
    c.rect(2, 12, 24, 19, dwd[0])
    for y in range(13, 18):
        for x in range(3, 24):
            col = ced[5] if (x + y < 22) else (ced[4] if y < 16 else ced[3])
            if (x + y * 3) % 7 == 0:
                col = fwd[3]  # subtle wood laminate grain
            c.px(x, y, col)
    # Top-left bevel highlight & pencil groove near top edge
    c.hline(3, 22, 13, ced[6])
    c.hline(5, 18, 14, wod[3])  # recessed pencil groove
    # Thick front laminated edge band (y=18)
    c.hline(3, 23, 18, wod[3])
    # Dark dried blood splatter across right corner of desktop #1
    c.rect(17, 15, 20, 16, red[1])
    c.px(16, 16, red[2])
    c.px(19, 17, red[0])
    c.px(19, 18, red[1])  # drip over edge

    # =======================================================================
    # BASE RIGHT: Overturned Tilted School Desk #2 forming vertical shield (x=23..45, y=10..28)
    # =======================================================================
    # Tilted wooden tabletop standing on its edge at 3/4 angle (x=23..38, y=10..27)
    pts_top2 = [(24, 11), (36, 9), (38, 25), (25, 27)]
    c.poly([(23, 10), (37, 8), (39, 26), (24, 28)], dwd[0])
    c.poly(pts_top2, fwd[3])
    # Shaded wood grain & top edge thickness on tilted tabletop #2
    c.line(24, 11, 36, 9, ced[6])   # bright top thickness edge
    c.line(24, 12, 36, 10, ced[5])
    c.line(25, 16, 36, 14, fwd[4])
    c.line(25, 21, 37, 19, wod[3])
    c.line(25, 26, 38, 24, wod[2])
    # Scratched zombie claw gouges on upright desk shield face!
    c.line(28, 13, 31, 21, dwd[1])
    c.line(30, 13, 33, 21, dwd[1])
    c.line(32, 14, 34, 20, red[1])

    # Desk #2 steel frame & tubular legs jutting out to the right (x=35..45, y=11..27)
    # Steel book-box underside attached to tilted top
    c.rect(35, 13, 39, 23, ibu[2])
    c.vline(35, 13, 23, ink[0])
    # Four horizontal/angled tubular steel legs bracing toward right doorjamb
    for ly0, ly1 in ((12, 14), (16, 17), (21, 23), (24, 26)):
        c.line(37, ly0, 44, ly1, ink[0])
        c.line(37, ly0 + 1, 44, ly1 + 1, stl[4])
        c.px(45, ly1, kur[1])  # rubber foot cap
        c.px(45, ly1 + 1, ink[0])
    # Crossbar connecting legs
    c.vline(42, 13, 25, stl[3])
    c.vline(41, 13, 25, ink[0])

    # =======================================================================
    # UPPER LEFT: Upside-down Stacked Student Chair #1 atop Desk #1 (x=7..22, y=2..15)
    # =======================================================================
    # Curved plywood seat resting on Desk #1 (x=8..19, y=10..14)
    c.rect(8, 10, 19, 14, dwd[0])
    c.rect(9, 11, 18, 13, cha[6])
    c.hline(9, 17, 11, cha[7])
    # Plywood backrest angled behind/left (x=7..12, y=5..11)
    c.rect(6, 5, 11, 11, dwd[0])
    c.rect(7, 6, 10, 10, fwd[4])
    c.vline(7, 6, 9, ced[5])

    # Upward-jutting steel chair legs forming barricade spikes (y=2..11)
    for cx0, cx1, cy_top in ((10, 9, 2), (14, 13, 3), (17, 18, 2), (20, 21, 4)):
        c.line(cx0, 10, cx1, cy_top, ink[0])
        c.line(cx0 + 1, 10, cx1 + 1, cy_top, stl[5])
        c.px(cx1, cy_top, kur[1])

    # =======================================================================
    # UPPER RIGHT: Wedged Angled Student Chair #2 bridging Desk #1 & #2 (x=21..36, y=3..14)
    # =======================================================================
    # Plywood seat & backrest wedged sideways
    c.rect(22, 7, 31, 12, dwd[0])
    c.rect(23, 8, 30, 11, ced[4])
    c.hline(23, 29, 8, ced[5])
    # Chair #2 backrest panel (x=29..35, y=4..9)
    c.rect(29, 4, 35, 9, dwd[0])
    c.rect(30, 5, 34, 8, cha[5])
    c.hline(30, 33, 5, cha[6])
    # Chair #2 tubular steel legs sticking up-left & right
    c.line(23, 7, 20, 3, stl[4])
    c.line(22, 7, 19, 3, ink[0])
    c.line(27, 7, 26, 2, stl[5])
    c.line(26, 7, 25, 2, ink[0])
    c.line(34, 9, 40, 7, stl[4])
    c.line(34, 10, 40, 8, ink[0])

    # Hasty Yellow/Red Quarantine Caution Tape lashed across the two desks (x=13..39, y=14..21)
    for i, (tx, ty) in enumerate(
        [(13, 19), (14, 19), (15, 18), (16, 18), (17, 18), (18, 17), (19, 17), (20, 17),
         (21, 16), (22, 16), (23, 16), (24, 15), (25, 15), (26, 15), (27, 15), (28, 14),
         (29, 14), (30, 14), (31, 15), (32, 15), (33, 16), (34, 16), (35, 17)]
    ):
        col = yel[5] if (i // 2) % 2 == 0 else red[3]
        c.px(tx, ty, col)
        c.px(tx, ty + 1, ink[0])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-sch-lock — 48x48px (3x3, Class A)
# 교실 뒤 철제 학생 사물함 뭉치 — Grid of dented beige-and-blue classroom
# lockers with doors dangling open.
# ---------------------------------------------------------------------------
def make_sch_lock() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    kin = R["kinari"]
    crm = R["cream"]
    til = R["tile"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    wht = R["white"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]

    # Grounded contact shadow beneath locker bank (y=42..46)
    c.rect(3, 43, 44, 45, kur[0])
    c.rect(4, 43, 43, 44, ink[0])
    c.ellipse(8.5, 45.0, 6.5, 1.8, kur[0])  # extra shadow under spilled gear left

    # --- Main 3/4 Beige Steel Locker Bank Carcass (x=3..44, y=5..43) ---
    c.rect(3, 5, 44, 43, ink[0])

    # Visible 3/4 Top Horizontal Plane (x=4..43, y=6..11)
    for y in range(6, 12):
        col = kin[5] if y <= 7 else (kin[4] if y <= 9 else kin[3])
        c.hline(4, 43, y, col)
    # Top seam dividers indicating 4 locker columns across the top sheet metal
    for sx in (14, 24, 34):
        c.vline(sx, 6, 11, kin[2])
    c.hline(4, 43, 11, kin[2])
    c.hline(4, 43, 12, ink[0])  # crisp front-top cornice line

    # Clutter stored on top of classroom rear lockers:
    # 1) Left cardboard supply box ('분필/비품', x=6..16, y=2..9)
    c.rect(6, 2, 16, 9, ink[0])
    c.rect(7, 3, 15, 5, cha[7])  # box top plane
    c.hline(7, 15, 4, cha[5])    # center flap seam
    c.rect(7, 6, 15, 8, cha[5])  # box front face
    c.rect(9, 7, 12, 8, wht[5])  # white shipping label

    # 2) Right forgotten navy/blue school gym duffel bag on top (x=29..39, y=3..9)
    c.ellipse(34.0, 6.2, 5.2, 3.0, ink[0])
    c.ellipse(34.0, 6.0, 4.2, 2.1, blu[3])
    c.hline(31, 36, 5, blu[4])
    c.hline(31, 37, 6, wht[5])   # sporty white side stripe
    c.px(33, 4, stl[5])          # zipper pull

    # --- Front Beige Steel Carcass & Plinth Base (y=13..42) ---
    c.rect(4, 13, 43, 42, kin[2])
    # Recessed dark kick-plinth at base (y=41..42)
    c.rect(4, 41, 43, 42, stl[2])
    c.hline(4, 43, 41, ink[0])

    # --- 4 Columns x 3 Tiers Classroom Student Locker Grid ---
    # Columns: (5..13), (15..23), (25..33), (35..42)  [widths 9, 9, 9, 8]
    # Tiers:   Row0=(13..21), Row1=(23..31), Row2=(33..40)
    col_ranges = [(5, 13), (15, 23), (25, 33), (35, 42)]
    row_ranges = [(13, 21), (23, 31), (33, 40)]

    for r_idx, (y0, y1) in enumerate(row_ranges):
        for c_idx, (x0, x1) in enumerate(col_ranges):
            # Frame outline of individual cubby
            c.frame(x0 - 1, y0, x1 + 1 if x1 < 42 else 43, y1, kin[1])

            # Special Outbreak States:
            # (A) Row 0, Col 1 (x=15..23, y=13..21): WIDE OPEN locker cavity!
            if r_idx == 0 and c_idx == 1:
                c.rect(x0, y0, x1, y1, ink[0])
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, kur[1])
                # Standing colorful textbooks & binder inside dark cubby
                c.vline(x0 + 2, y0 + 3, y1 - 1, red[3])
                c.vline(x0 + 3, y0 + 3, y1 - 1, wht[5])
                c.vline(x0 + 4, y0 + 4, y1 - 1, grn[3])
                c.vline(x0 + 5, y0 + 2, y1 - 1, blu[4])
                c.hline(x0 + 1, x1 - 1, y1 - 1, kin[2])
                continue

            # (B) Row 2, Col 0 (x=5..13, y=33..40): BROKEN DOOR dangling ajar on bottom hinge!
            if r_idx == 2 and c_idx == 0:
                c.rect(x0, y0, x1, y1, ink[0])
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, kur[1])
                # Crumpled gym shirt & shoe spilling out onto floor
                c.rect(x0 + 2, y0 + 4, x0 + 6, y1, blu[4])
                continue

            # Normal / Dented Closed Doors: Checkerboard / alternating pastel slate-blue & beige-cream
            is_blue = (r_idx + c_idx) % 2 == 0
            if is_blue:
                d_hi, d_mid, d_lo = til[5], til[4], til[3]
            else:
                d_hi, d_mid, d_lo = crm[5], crm[4], crm[2]

            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    col = d_hi if (xx == x0 or yy == y0) else (d_lo if (xx == x1 or yy == y1) else d_mid)
                    c.px(xx, yy, col)

            # White student nameplate slot near top-center
            mid_x = (x0 + x1) // 2
            c.hline(mid_x - 1, mid_x + 1, y0 + 2, wht[5])
            # Two louver vent slits below nameplate
            c.hline(mid_x - 2, mid_x + 2, y0 + 4, d_lo)
            # Recessed handle & silver padlock on right edge of door
            hx = x1 - 1
            hy = y0 + 5
            c.px(hx, hy, ink[0])
            c.px(hx, hy + 1, stl[5])

            # Dent & dark crease on Row 1, Col 2 (x=25..33, y=23..31)
            if r_idx == 1 and c_idx == 2:
                c.line(x0 + 1, y0 + 2, x1 - 2, y1 - 2, til[2] if is_blue else crm[1])
                c.line(x0 + 2, y0 + 2, x1 - 1, y1 - 2, d_hi)

    # --- Protruding 3/4 Open Doors & Outbreak Details (drawn over grid) ---
    # 1) Swung-open blue door of Row 0, Col 1 projecting forward-right (x=22..27, y=12..23)
    c.poly([(23, 13), (27, 15), (27, 23), (23, 21)], ink[0])
    c.poly([(24, 14), (26, 15), (26, 22), (24, 21)], til[4])
    c.vline(24, 14, 21, til[5])

    # 2) Broken off-hinge blue/beige door of Row 2, Col 0 dangling askew at bottom-left (x=1..11, y=34..45)
    c.poly([(2, 36), (10, 34), (11, 43), (3, 45)], ink[0])
    c.poly([(3, 37), (9, 35), (10, 42), (4, 44)], til[4])
    c.line(3, 37, 9, 35, til[5])
    c.hline(5, 7, 38, wht[5])  # crooked nameplate on dangling door

    # Spilled white indoor sneaker & crumpled blue PE jersey at foot of open bottom locker (x=11..17, y=41..45)
    c.rect(11, 42, 16, 45, ink[0])
    c.hline(12, 15, 43, wht[6])
    c.px(15, 43, blu[3])  # Korean indoor shoe blue toe cap!
    c.hline(12, 15, 44, crm[3])

    # 3) Dried bloody handprint & vertical drip down Row 1-2 Col 2-3 (x=28..35, y=25..38)
    c.rect(29, 26, 31, 28, red[1])
    c.px(28, 25, red[2])
    c.px(30, 25, red[2])
    c.px(32, 26, red[2])
    c.vline(30, 29, 36, red[1])
    c.vline(31, 28, 33, red[0])
    c.px(30, 37, red[0])

    # Yellow quarantine warning sticker slapped across Col 3 Row 0
    c.rect(37, 16, 40, 19, yel[5])
    c.px(38, 17, red[3])
    c.px(39, 18, ink[0])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-sch-lab — 48x32px (3x2, Class A)
# 과학실 인체 해부 모형·현미경 실험대 — Dark slate school science bench
# holding a human torso model, flasks, and microscope.
# ---------------------------------------------------------------------------
def make_sch_lab() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    org = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    brk = R["brick"]
    gls = R["glass"]
    fol = R["foliage"]
    yel = R["yellow"]

    # Grounded contact shadow beneath science bench (y=27..30)
    c.rect(3, 28, 44, 30, kur[0])
    c.rect(5, 28, 42, 29, ink[0])

    # --- Wooden & Steel Science Lab Base Cabinet & Legs (x=4..43, y=18..28) ---
    c.rect(4, 18, 43, 28, dwd[0])
    # Sturdy outer steel leg posts (x=5..6 and x=41..42)
    c.rect(5, 19, 6, 28, stl[2])
    c.vline(5, 19, 27, stl[4])
    c.rect(41, 19, 42, 28, stl[1])
    c.vline(41, 19, 27, stl[3])

    # Under-bench wooden reagent cabinet (x=7..40, y=19..27)
    c.rect(7, 19, 40, 27, wod[3])
    c.hline(7, 40, 19, dwd[1])  # shadow directly under overhanging slate lip
    # Three cabinet doors: (8..17), (19..28), (30..39)
    for dx0, dx1 in ((8, 17), (19, 28), (30, 39)):
        c.frame(dx0, 20, dx1, 26, dwd[2])
        c.rect(dx0 + 1, 21, dx1 - 1, 25, wod[4] if dx0 < 25 else wod[3])
        c.hline(dx0 + 1, dx1 - 1, 21, ced[4])
    # Silver door handles
    c.vline(16, 22, 24, stl[5])
    c.vline(20, 22, 24, stl[5])
    c.vline(31, 22, 24, stl[5])
    # Biohazard / Chemical diamond warning decal on right cabinet door (x=34..37, y=22..25)
    c.px(35, 22, yel[5])
    c.px(36, 22, yel[5])
    c.hline(34, 37, 23, yel[5])
    c.hline(34, 37, 24, red[3])
    c.px(35, 25, ink[0])
    c.px(36, 25, ink[0])

    # --- Chemical-Resistant Black/Dark-Slate Tabletop (3/4 Top Plane: x=2..45, y=11..18) ---
    c.rect(2, 11, 45, 18, ink[0])
    for y in range(12, 17):
        for x in range(3, 45):
            col = kur[3] if (x + y < 28) else (kur[2] if y < 16 else kur[1])
            c.px(x, y, col)
    # Top-left overcast/fluorescent specular edge on dark slate
    c.hline(3, 38, 12, kur[4])
    # Thick dark phenolic front slab edge (y=17)
    c.hline(3, 44, 17, asp[1])

    # Recessed central Stainless Lab Sink & Swan-Neck Faucet (x=20..26, y=8..16)
    c.rect(20, 13, 26, 16, ink[0])
    c.rect(21, 14, 25, 15, stl[1])
    c.px(23, 15, red[1])  # ominous bloody rinse residue in sink drain
    # Tall curved silver lab gooseneck tap (x=22..25, y=8..13)
    c.vline(23, 9, 13, ink[0])
    c.vline(24, 9, 13, stl[5])
    c.hline(21, 24, 8, ink[0])
    c.hline(21, 24, 9, stl[6])
    c.px(21, 10, stl[4])

    # Eerie spilled green chemical & blood stain on right tabletop
    c.hline(33, 36, 15, fol[4])
    c.px(35, 16, fol[5])

    # =======================================================================
    # PROP 1 (LEFT): School Human Anatomy Torso Model (인체 해부 모형, x=6..17, y=1..15)
    # =======================================================================
    # White display pedestal base resting on slate (x=7..16, y=13..15)
    c.rect(7, 13, 16, 15, ink[0])
    c.hline(8, 15, 13, cwh[5])
    c.hline(8, 15, 14, cwh[3])
    c.vline(11, 12, 13, stl[4])  # mounting rod

    # Torso silhouette (shoulders, chest, waist, head/neck cross-section, y=1..12)
    c.rect(9, 1, 14, 3, ink[0])     # head/neck stump
    c.rect(6, 4, 17, 7, ink[0])     # broad shoulders/chest
    c.rect(7, 8, 16, 12, ink[0])    # abdomen/pelvis

    # Molded plastic skin shell (shoulders, neck, Half-head anatomical cutaway)
    c.rect(10, 2, 13, 3, org[4])
    c.px(10, 2, org[5])
    c.px(12, 2, red[3])             # exposed musculature side of neck/jaw
    c.rect(7, 4, 16, 6, org[4])
    c.vline(7, 4, 11, org[5])       # left shoulder & flank highlight
    c.vline(16, 4, 7, org[3])       # right shoulder shadow
    c.vline(8, 8, 11, org[4])
    c.vline(15, 8, 11, org[2])

    # Open Visceral Chest & Abdominal Cavity (x=9..14, y=5..11)
    c.rect(9, 5, 14, 11, brk[1])    # deep cavity interior
    # Two red/pink painted lungs (y=5..7)
    c.rect(9, 5, 10, 7, red[3])
    c.px(9, 5, red[4])
    c.rect(13, 5, 14, 7, red[2])
    c.px(13, 5, red[3])
    # Center heart & white sternum/rib flecks
    c.px(11, 6, red[4])
    c.px(12, 6, red[3])
    c.px(11, 5, wht[6])
    c.px(9, 7, wht[5])
    c.px(14, 7, wht[5])
    # Dark reddish-brown liver (left-anatomical, y=8) & stomach (right, y=8)
    c.hline(9, 11, 8, brk[3])
    c.hline(12, 14, 8, org[3])
    # Coiled pink intestines in lower abdomen (y=9..11)
    for yy in range(9, 12):
        for xx in range(9, 15):
            c.px(xx, yy, pnk[4] if (xx + yy) % 2 == 0 else pnk[2])

    # =======================================================================
    # PROP 2 (CENTER-RIGHT): Optical Microscope (현미경, x=27..33, y=5..15)
    # =======================================================================
    # Dark horseshoe base (x=27..32, y=13..15)
    c.rect(27, 13, 32, 15, ink[0])
    c.hline(28, 31, 14, kur[3])
    # Curved white metal C-arm on right side (x=31..33, y=7..13)
    c.vline(32, 7, 13, cwh[5])
    c.vline(33, 8, 13, ink[0])
    c.vline(31, 8, 12, ink[0])
    # Black mechanical stage & blood-drop glass slide (x=27..31, y=10..11)
    c.hline(27, 31, 11, ink[0])
    c.hline(28, 30, 10, gls[5])
    c.px(29, 10, red[3])  # infected blood sample on slide!
    # Objective turret & angled binocular eyepiece tube (x=28..31, y=5..9)
    c.px(29, 9, stl[5])
    c.rect(29, 6, 31, 8, cwh[4])
    c.px(28, 5, ink[0])
    c.px(29, 5, kur[2])
    c.px(28, 6, stl[5])

    # =======================================================================
    # PROP 3 (FAR RIGHT): Glowing Reagent Flask & Blood Test-Tube Rack (x=35..43, y=7..15)
    # =======================================================================
    # Conical Erlenmeyer flask with eerie green specimen reagent (x=35..38, y=8..14)
    c.vline(36, 8, 10, gls[5])
    c.vline(37, 8, 10, ink[0])
    c.rect(35, 11, 38, 14, ink[0])
    c.rect(35, 11, 37, 13, gls[4])
    c.hline(35, 37, 12, fol[5])
    c.hline(35, 37, 13, fol[4])
    c.px(35, 11, wht[6])  # glass specular glint

    # Wooden/metal test-tube rack holding 3 red blood sample tubes (x=39..44, y=9..15)
    c.rect(39, 11, 44, 15, dwd[0])
    c.hline(40, 43, 12, ced[4])
    c.hline(40, 43, 14, wod[3])
    for tx, tcol in ((40, red[3]), (41, red[4]), (43, yel[4])):
        c.px(tx, 9, gls[6])
        c.px(tx, 10, gls[4])
        c.vline(tx, 11, 13, tcol)

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-sch-inf — 48x48px (3x3, Class A)
# 보건실 커튼 침대·구급 약품장 — School infirmary cot beside a white red-cross
# medicine cabinet and height chart.
# ---------------------------------------------------------------------------
def make_sch_inf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    fol = R["foliage"]
    yel = R["yellow"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    wod = R["wood"]

    # Grounded shadows for cabinet, height scale, cot, and floor first-aid box
    c.rect(2, 30, 25, 32, kur[0])
    c.rect(13, 42, 45, 45, kur[0])
    c.rect(15, 42, 43, 44, ink[0])
    c.rect(3, 42, 12, 44, kur[0])

    # =======================================================================
    # BACK-LEFT: White Steel School Medicine Cabinet (구급 약품장, x=2..18, y=2..31)
    # =======================================================================
    c.rect(2, 2, 18, 31, ink[0])
    # 3/4 Top Horizontal Plane (y=3..6)
    c.rect(3, 3, 17, 6, cwh[5])
    c.hline(3, 17, 6, cwh[3])
    c.hline(3, 17, 7, ink[0])

    # Upper Header Strip with Red Cross (+) Emblem (y=8..11)
    c.rect(3, 8, 17, 11, wht[5])
    c.hline(9, 11, 9, red[3])
    c.vline(10, 8, 10, red[3])

    # Double Glass Doors revealing Medicine Bottles & First-Aid Supplies (y=12..22)
    c.rect(3, 12, 17, 22, cwh[3])
    # Left glass pane (x=4..9) & Right glass pane (x=11..16)
    for gx0, gx1 in ((4, 9), (11, 16)):
        c.rect(gx0, 13, gx1, 21, gls[1])
        # Two interior white glass shelves at y=16 and y=19
        c.hline(gx0, gx1, 16, cwh[3])
        c.hline(gx0, gx1, 19, cwh[3])
    # Tiny medicine bottles, amber iodine, green antiseptic, white bandage boxes inside
    c.vline(5, 14, 15, red[3])
    c.px(5, 14, wht[6])
    c.rect(7, 14, 8, 15, fol[4])
    c.rect(12, 14, 13, 15, wht[5])
    c.px(15, 15, yel[4])
    c.rect(5, 17, 7, 18, wht[6])
    c.px(6, 18, red[3])
    c.vline(12, 17, 18, tel[4])
    c.vline(14, 17, 18, red[2])
    c.rect(5, 20, 8, 21, crm[4])
    c.rect(12, 20, 15, 21, cwh[5])
    # Diagonal glass specular reflections across panes
    c.line(4, 15, 6, 13, gls[5])
    c.line(11, 16, 14, 13, gls[5])

    # Lower Solid White Steel Drawer & Cupboard Section (y=23..30)
    c.hline(3, 17, 23, ink[0])
    c.rect(3, 24, 17, 30, cwh[4])
    c.vline(10, 24, 30, cwh[2])  # center door split
    c.px(9, 26, stl[3])
    c.px(11, 26, stl[3])
    c.hline(3, 17, 30, cwh[2])

    # =======================================================================
    # BACK-CENTER: Korean School Infirmary Height Chart / Stadiometer (신장계, x=19..24, y=2..31)
    # =======================================================================
    # Wooden/metal foot platform (x=19..24, y=27..31)
    c.rect(19, 27, 24, 31, ink[0])
    c.rect(20, 28, 23, 30, ced[4])
    c.hline(20, 23, 28, ced[5])
    # Tall graduated measuring column (x=21..22, y=2..28)
    c.rect(20, 2, 23, 27, ink[0])
    for y in range(3, 28):
        c.px(21, y, crm[5])
        c.px(22, y, ink[0] if y % 2 == 0 else crm[4])  # crisp cm tick marks!
    # Sliding horizontal metal head-stopper bar at y=7
    c.rect(19, 6, 24, 8, ink[0])
    c.hline(20, 23, 7, stl[5])

    # =======================================================================
    # BACK-RIGHT: Overhead Track & Mint-Blue Privacy Curtain (보건실 커튼, x=25..45, y=3..27)
    # =======================================================================
    # Curved silver ceiling/wall curtain track rail (y=3..4)
    c.hline(25, 44, 3, ink[0])
    c.hline(25, 44, 4, stl[5])
    c.vline(44, 4, 10, stl[4])
    c.vline(45, 4, 10, ink[0])

    # Pleated Mint-Teal Privacy Curtain gathered & tied on right half (x=26..44, y=5..26)
    # Left half (x=26..33) open/mesh drop; Right half (x=34..43) bunched pleated curtain drape
    for x in range(33, 44):
        pleat = (x - 33) % 3
        col = tel[5] if pleat == 0 else (tel[4] if pleat == 1 else tel[2])
        y_bot = 25 if x >= 36 else 22
        c.px(x, 5, stl[4])  # curtain ring hook
        c.vline(x, 6, y_bot, col)
        # Upper white hospital mesh band (y=6..8)
        if pleat != 2:
            c.vline(x, 6, 8, gls[6] if pleat == 0 else gls[4])
        c.px(x, y_bot + 1, ink[0])
    c.vline(32, 6, 22, ink[0])
    c.vline(44, 6, 25, ink[0])
    # White tie-back sash cinching curtain at y=16
    c.rect(34, 15, 43, 17, wht[5])
    c.hline(34, 43, 17, cwh[2])

    # =======================================================================
    # FOREGROUND-RIGHT: School Infirmary Cot with Bloodstained Sheet (x=13..45, y=20..44)
    # =======================================================================
    # Left tubular steel headboard (x=13..16, y=20..43)
    c.rect(13, 20, 15, 43, ink[0])
    c.vline(14, 21, 42, stl[5])
    c.hline(14, 17, 20, ink[0])
    c.hline(14, 17, 21, stl[6])

    # Mattress & Frame Box (x=15..44, y=23..38)
    c.rect(15, 23, 44, 38, ink[0])
    # Crisp white mattress 3/4 top surface (x=16..42, y=24..33)
    for y in range(24, 34):
        col = wht[6] if y <= 26 else (wht[5] if y <= 31 else cwh[4])
        c.hline(16, 42, y, col)
    # Mattress front skirt / side edge (y=34..36) & steel bed rail (y=37)
    c.hline(16, 42, 34, cwh[3])
    c.hline(16, 42, 35, cwh[2])
    c.hline(16, 42, 36, stl[4])
    c.hline(16, 42, 37, stl[2])

    # Plump white pillow at head of cot (x=16..22, y=25..31)
    c.frame(16, 25, 22, 31, cwh[3])
    c.rect(17, 26, 21, 30, wht[6])
    c.hline(17, 21, 30, cwh[4])

    # Folded Mint-Green Infirmary Blanket thrown back on right half (x=29..42, y=24..35)
    c.rect(29, 24, 42, 35, tel[1])
    for y in range(25, 34):
        c.hline(30, 41, y, tel[4] if y <= 28 else tel[3])
    c.vline(30, 25, 34, wht[6])  # folded white sheet turnover edge!
    c.hline(30, 41, 34, tel[2])

    # Ominous Quarantine Bloodstain & Unraveled Gauze Roll on Center Sheet (x=23..29, y=27..35)
    c.ellipse(25.5, 29.5, 2.8, 1.8, red[2])
    c.ellipse(25.5, 29.5, 1.6, 1.1, red[1])
    c.px(23, 31, red[3])
    c.vline(25, 33, 35, red[2])  # blood drip over front edge of sheet!
    c.px(27, 27, wht[6])         # tossed gauze roll

    # Right tubular steel footboard & 4 hospital caster legs (x=42..45, y=22..43)
    c.rect(42, 22, 44, 43, ink[0])
    c.vline(43, 23, 42, stl[4])
    # Front/rear legs & rubber caster wheels
    c.px(14, 43, kur[2])
    c.px(43, 43, kur[2])
    c.rect(18, 38, 19, 41, stl[2])
    c.rect(39, 38, 40, 41, stl[2])

    # =======================================================================
    # FOREGROUND-LEFT: Dropped White Portable First-Aid Box on Floor (구급상자, x=3..11, y=35..43)
    # =======================================================================
    c.rect(3, 35, 11, 43, ink[0])
    c.rect(4, 36, 10, 38, wht[6])   # 3/4 box lid top
    c.rect(4, 39, 10, 42, cwh[4])   # box front face
    c.hline(6, 8, 35, stl[4])       # carry handle
    # Red cross on lid/front
    c.hline(6, 8, 37, red[3])
    c.px(7, 36, red[3])
    c.px(7, 40, red[3])
    c.hline(6, 8, 40, red[3])
    c.px(7, 41, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-sch-shoe — 48x48px (3x3, Class A)
# 현관 실내화·운동화 꽂힌 신발장 — Wide wooden Korean school entryway cubby
# rack scattered with white indoor shoes.
# ---------------------------------------------------------------------------
def make_sch_shoe() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    pnk = R["pink"]
    fol = R["foliage"]
    mid = R["midori"]
    yel = R["yellow"]
    stl = R["steel"]

    # Grounded shadow beneath wide wooden shoe rack (y=36..40)
    c.rect(2, 37, 45, 39, kur[0])
    c.rect(4, 37, 43, 38, ink[0])

    # --- Wide Korean Wooden Entryway Shoe Cubby Cabinet (x=3..44, y=4..38) ---
    c.rect(3, 4, 44, 38, dwd[0])

    # 3/4 Wooden Cabinet Top Surface (x=4..43, y=5..9)
    for y in range(5, 10):
        col = ced[5] if y <= 6 else (ced[4] if y <= 8 else wod[4])
        c.hline(4, 43, y, col)
    # Wood plank grain along top
    c.hline(6, 26, 5, ced[6])
    c.hline(4, 43, 10, dwd[1])  # front overhang shadow line

    # Class Shoe-Rack Sign Plaque on top ('2학년 3반', x=17..29, y=1..6)
    c.rect(17, 1, 29, 6, dwd[0])
    c.rect(18, 2, 28, 5, wht[5])
    c.hline(18, 28, 2, blu[3])  # blue school header bar
    c.hline(20, 22, 4, kur[2])
    c.hline(24, 26, 4, kur[2])

    # Forgotten folded yellow/navy student umbrella lying on right top (x=31..42, y=6..8)
    c.hline(32, 40, 7, nav[2])
    c.hline(32, 40, 6, nav[4])
    c.px(31, 7, wht[5])  # metal tip
    c.px(41, 7, yel[4])  # curved J-handle
    c.px(42, 8, yel[4])

    # --- Front Open Pigeonhole Cubby Grid: 5 Columns x 4 Tiers (x=4..43, y=11..37) ---
    c.rect(4, 11, 43, 37, wod[3])
    # Solid bottom wooden kick-plinth (y=35..37)
    c.rect(4, 35, 43, 37, wod[2])
    c.hline(4, 43, 35, dwd[2])

    # 5 columns: (5..11), (13..19), (21..27), (29..35), (37..42)
    # 4 tiers:   (11..15), (17..21), (23..27), (29..33)
    cols_x = [(5, 11), (13, 19), (21, 27), (29, 35), (37, 42)]
    rows_y = [(11, 15), (17, 21), (23, 27), (29, 33)]

    # Deterministic shoe occupancy map:
    # 'w_blu' = classic Korean white indoor slippers (실내화) with blue toe band
    # 'w_red' = white indoor slippers with red/pink grade toe band
    # 'snk_n' = dark navy/black outdoor sneakers
    # 'snk_r' = red/white sporty sneakers
    # 'single'= one panicked single slipper left behind
    # 'empty' = empty dark cubby
    cubby_map = [
        ["w_blu", "snk_n", "empty", "w_blu", "w_red"],
        ["snk_r", "w_blu", "single", "empty", "snk_n"],
        ["w_red", "empty", "w_blu", "snk_r", "w_blu"],
        ["single", "w_blu", "snk_n", "empty", "single"],
    ]

    for r_i, (y0, y1) in enumerate(rows_y):
        # Shelf plank front edge & tiny white student number sticker tags below each cubby
        shelf_y = y1 + 1
        c.hline(4, 43, shelf_y, ced[4])
        for x0, x1 in cols_x:
            # Tiny white student number tag on shelf lip
            c.hline(x0 + 2, x0 + 3, shelf_y, crm[5])

            # Recessed dark wooden cubby interior
            c.rect(x0, y0, x1, y1, dwd[0])
            c.hline(x0, x1, y1, dwd[2])  # lit inner cubby floor

            kind = cubby_map[r_i][cols_x.index((x0, x1))]
            if kind == "empty":
                continue
            elif kind == "w_blu":
                # Pair of white Korean indoor slippers (실내화) side-by-side
                c.rect(x0 + 1, y0 + 2, x0 + 2, y1, wht[5])
                c.px(x0 + 1, y1, blu[3])
                c.rect(x0 + 4, y0 + 2, x0 + 5, y1, wht[6])
                c.px(x0 + 4, y1, blu[3])
            elif kind == "w_red":
                c.rect(x0 + 1, y0 + 2, x0 + 2, y1, wht[5])
                c.px(x0 + 1, y1, pnk[3])
                c.rect(x0 + 4, y0 + 2, x0 + 5, y1, wht[6])
                c.px(x0 + 4, y1, pnk[3])
            elif kind == "snk_n":
                c.rect(x0 + 1, y0 + 2, x0 + 2, y1, nav[2])
                c.px(x0 + 1, y1, wht[5])  # white rubber toe cap
                c.rect(x0 + 4, y0 + 2, x0 + 5, y1, nav[3])
                c.px(x0 + 4, y1, wht[5])
            elif kind == "snk_r":
                c.rect(x0 + 1, y0 + 2, x0 + 2, y1, red[3])
                c.px(x0 + 2, y1, wht[5])
                c.rect(x0 + 4, y0 + 2, x0 + 5, y1, red[2])
                c.px(x0 + 5, y1, wht[5])
            elif kind == "single":
                # One lone crooked white indoor shoe left behind in panic
                c.rect(x0 + 2, y0 + 3, x0 + 4, y1, wht[5])
                c.px(x0 + 4, y1, blu[3])

    # Vertical wooden dividers highlighted on front edge
    for vx in (12, 20, 28, 36):
        c.vline(vx, 11, 34, wod[4])

    # --- Foreground Entryway Mat & Scattered White Indoor Shoes (y=39..46) ---
    # Green waffle rubber entryway dirt-mat (현관 매트, x=14..33, y=39..45)
    c.rect(14, 39, 33, 45, ink[0])
    for y in range(40, 45):
        for x in range(15, 33):
            c.px(x, y, fol[2] if (x + y) % 2 == 0 else mid[1])
    c.hline(15, 32, 40, mid[3])

    # Scattered kicked-off Korean white indoor shoes (실내화) across threshold!
    # 1) Left overturned white slipper (x=5..10, y=40..43)
    c.rect(5, 40, 10, 43, ink[0])
    c.hline(6, 9, 41, wht[6])
    c.hline(6, 9, 42, crm[4])
    c.px(6, 41, blu[3])  # blue toe band
    # 2) Center shoe on green mat (x=21..26, y=41..44)
    c.rect(21, 41, 26, 44, ink[0])
    c.hline(22, 25, 42, wht[6])
    c.px(25, 42, blu[4])
    c.hline(22, 25, 43, cwh[3])
    # 3) Right pair of hastily abandoned white & pink shoes (x=35..42, y=39..45)
    c.rect(35, 39, 40, 42, ink[0])
    c.hline(36, 39, 40, wht[6])
    c.px(39, 40, pnk[3])
    c.hline(36, 39, 41, crm[3])
    c.rect(37, 42, 42, 45, ink[0])
    c.hline(38, 41, 43, wht[5])
    c.px(38, 43, pnk[3])
    c.hline(38, 41, 44, crm[3])

    # Ominous bloody shoe-print & drag smudge across mat toward right (x=17..31)
    c.rect(17, 41, 18, 42, red[1])
    c.px(19, 42, red[2])
    c.rect(28, 42, 29, 43, red[1])
    c.px(30, 43, red[0])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-sch-podi — 32x32px (2x2, Class A)
# 교탁·출석부·마이크 놓인 선생님 책상 — Wooden teacher podium with open
# attendance book, chalk box, and red emergency megaphone.
# ---------------------------------------------------------------------------
def make_sch_podi() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    yel = R["yellow"]

    # Grounded contact shadow beneath wooden podium (y=27..30)
    c.rect(3, 28, 28, 30, kur[0])
    c.rect(5, 28, 26, 29, ink[0])

    # --- Main Enclosed Wooden Teacher Podium (교탁, x=4..27, y=5..28) ---
    c.rect(4, 5, 27, 28, dwd[0])

    # Raised 3/4 Wooden Privacy Guard Rim around back & left/right sides (y=6..8)
    c.hline(5, 26, 6, ced[6])  # bright top rim bevel
    c.hline(5, 26, 7, wod[4])
    c.vline(5, 6, 13, ced[5])
    c.vline(26, 6, 13, wod[3])

    # Desktop Work Plane (x=6..25, y=8..13)
    for y in range(8, 14):
        col = fwd[4] if y <= 10 else fwd[3]
        c.hline(6, 25, y, col)
    c.hline(5, 26, 14, ced[4])  # front desktop overhang lip
    c.hline(5, 26, 15, dwd[1])  # lip underside shadow

    # =======================================================================
    # PROPS ON TEACHER PODIUM TOP:
    # 1) Open Hardcover Attendance Book (출석부, x=6..15, y=8..13)
    # =======================================================================
    c.rect(6, 8, 15, 13, nav[1])     # dark navy vinyl binder cover edge
    c.rect(7, 8, 10, 12, wht[6])     # left open page
    c.rect(11, 8, 14, 12, crm[5])    # right open page
    c.vline(10, 8, 12, crm[3])       # center spine gutter
    # Tiny ruled attendance grid lines & red absence marks
    c.hline(8, 9, 9, cwh[3])
    c.hline(8, 9, 11, cwh[3])
    c.hline(12, 13, 9, cwh[3])
    c.px(12, 10, red[3])
    c.px(13, 11, red[3])

    # Gooseneck Podium Microphone rising behind center-right (x=15..17, y=3..8)
    c.rect(15, 7, 16, 8, kur[1])     # heavy mic base stand
    c.vline(16, 4, 6, kur[3])        # flexible gooseneck stem
    c.px(15, 3, kur[2])              # angled foam mic head
    c.px(14, 3, kur[4])

    # 2) Small Yellow/Blue Chalk Box at back-right (분필통, x=18..21, y=6..9)
    c.rect(18, 6, 21, 9, ink[0])
    c.hline(19, 20, 6, wht[6])       # white chalk tips sticking out!
    c.hline(19, 20, 7, yel[5])
    c.hline(19, 20, 8, blu[3])

    # 3) Red Emergency Megaphone lying on right side of podium (비상 메가폰, x=17..25, y=9..13)
    c.rect(17, 9, 24, 13, ink[0])
    # Flared red megaphone bell facing right-front & white mouthpiece left
    c.vline(18, 10, 11, wht[5])      # rear battery cap / mouthpiece
    c.vline(19, 10, 11, red[3])
    c.vline(20, 10, 12, red[4])
    c.vline(21, 9, 12, red[4])
    c.vline(22, 9, 12, red[3])
    c.vline(23, 9, 12, wht[6])       # white front horn bumper rim
    c.px(20, 13, red[2])             # pistol grip handle

    # =======================================================================
    # FRONT WOODEN PODIUM BODY & SCHOOL CREST PANEL (x=5..26, y=16..27)
    # =======================================================================
    for y in range(16, 26):
        for x in range(5, 27):
            col = wod[4] if x <= 11 else (wod[3] if x <= 21 else wod[2])
            c.px(x, y, col)

    # Recessed center decorative molding panel & brass school crest (x=8..23, y=17..24)
    c.frame(8, 17, 23, 24, dwd[2])
    c.hline(9, 22, 24, wod[4])
    c.rect(9, 18, 22, 23, dwd[4])
    # Brass high-school emblem medallion in center (x=14..17, y=19..22)
    c.rect(14, 19, 17, 22, cha[5])
    c.px(15, 20, yel[5])
    c.px(16, 20, yel[4])
    c.px(15, 21, yel[4])

    # Recessed dark wooden toe-kick plinth at bottom (y=26..27)
    c.hline(5, 26, 26, dwd[2])
    c.hline(5, 26, 27, dwd[1])

    # Taped emergency evacuation memo & dark blood splatter on lower-left front
    c.rect(6, 19, 9, 22, crm[5])
    c.px(7, 18, yel[4])
    c.hline(7, 8, 20, red[3])
    c.px(21, 23, red[1])
    c.vline(22, 24, 26, red[0])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-sch-clean — 32x48px (2x3, Class A)
# 교실 뒤 청소도구함·빗자루·대걸레 — Tall wooden broom closet open to reveal
# mops, push-brooms, and metal dustpan.
# ---------------------------------------------------------------------------
def make_sch_clean() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]
    tel = R["teal"]
    yel = R["yellow"]
    red = R["red"]
    fol = R["foliage"]

    # Grounded shadow beneath broom closet, open door, and leaning dustpan (y=41..46)
    c.rect(2, 42, 29, 45, kur[0])
    c.rect(5, 42, 26, 44, ink[0])

    # --- Tall Wooden Classroom Broom Closet Carcass (청소도구함, x=6..24, y=5..42) ---
    c.rect(6, 5, 24, 42, dwd[0])

    # 3/4 Top Horizontal Plane (x=7..23, y=6..10)
    for y in range(6, 11):
        c.hline(7, 23, y, ced[5] if y <= 7 else (ced[4] if y <= 9 else wod[4]))
    c.hline(7, 23, 11, dwd[1])

    # Upside-down Blue/Teal Plastic Wash Bucket stored on top of closet (양동이, x=10..18, y=1..8)
    c.rect(10, 2, 18, 8, ink[0])
    c.hline(11, 17, 2, tel[5])  # bucket bottom-up top rim
    c.rect(11, 3, 17, 6, tel[4])
    c.vline(11, 3, 6, tel[5])   # top-left highlight
    c.vline(17, 3, 6, tel[2])   # right shadow
    c.hline(10, 18, 7, tel[3])  # flared lip resting on wood top
    c.hline(12, 19, 6, stl[5])  # wire bail handle resting to right

    # --- Left Door (Closed, x=7..14, y=12..40) ---
    for y in range(12, 41):
        for x in range(7, 15):
            col = wod[4] if x <= 9 else wod[3]
            c.px(x, y, col)
    c.frame(8, 13, 13, 39, dwd[2])
    # Upper & lower vent louver slots on closed door
    for vy in (15, 17, 35, 37):
        c.hline(9, 12, vy, dwd[1])
    # Silver knob latch at middle-right of left door
    c.px(13, 25, stl[5])
    c.px(13, 26, dwd[1])
    # Pasted white '청소당번표' (Cleaning Duty Roster) sheet on left door (x=9..12, y=20..24)
    c.rect(9, 20, 12, 24, wht[5])
    c.hline(9, 12, 20, blu[3])
    c.hline(10, 11, 22, kur[3])

    # Plinth base under closet (x=7..23, y=41)
    c.hline(7, 23, 41, dwd[2])

    # --- Right Compartment (WIDE OPEN Dark Interior, x=15..23, y=12..40) ---
    c.rect(15, 12, 23, 40, dwd[0])
    c.rect(16, 13, 22, 39, dwd[1])
    # Top interior shelf holding green detergent bottle & yellow sponge (y=13..17)
    c.hline(15, 22, 17, wod[3])
    c.rect(17, 14, 18, 16, fol[4])
    c.px(17, 13, wht[6])
    c.rect(20, 15, 21, 16, yel[5])

    # --- Cleaning Tools Inside & Spilling Out of Open Right Side ---
    # 1) Tall Straw / Bristle Push-Broom standing inside left-rear of open bay (빗자루, x=16..19, y=19..40)
    c.vline(17, 19, 34, cha[6])      # wooden broomstick
    c.rect(16, 34, 19, 35, red[3])   # red plastic bristle cap
    for by in range(36, 41):         # flared golden straw bristles
        c.hline(15, 19, by, yel[4] if by < 39 else cha[6])
    c.vline(17, 37, 40, cha[4])

    # 2) Long Korean School Wet String Mop leaning forward out of closet (대걸레, x=18..24, y=18..44)
    c.line(21, 18, 19, 36, blu[4])   # blue coated metal mop handle
    c.line(22, 18, 20, 36, ink[0])
    c.rect(18, 36, 21, 37, stl[4])   # metal mop clamp jaw
    # Heavy splayed grey-white cotton string mop head spilling onto floor (x=16..23, y=38..44)
    c.poly([(16, 43), (18, 38), (21, 38), (23, 43)], ink[0])
    for my in range(38, 44):
        for mx in range(17, 23):
            if c.get_alpha(mx, my) == 255:
                col = wht[5] if (mx + my) % 2 == 0 else cwh[3]
                c.px(mx, my, col)
    # Dark bloody water stain soaked into bottom of mop strings (creepy outbreak detail!)
    c.px(20, 42, red[2])
    c.hline(19, 21, 43, red[1])

    # --- Swung-Open Right Wooden Door in 3/4 Perspective (x=24..29, y=11..44) ---
    c.poly([(24, 11), (29, 14), (29, 44), (24, 41)], dwd[0])
    c.poly([(25, 12), (28, 14), (28, 43), (25, 41)], wod[3])
    c.vline(25, 12, 41, wod[4])
    # Green rag / duster towel hanging from hook on inside of open door (걸레, x=25..27, y=21..27)
    c.px(26, 20, stl[5])
    c.rect(25, 21, 27, 26, fol[4])
    c.vline(25, 21, 25, fol[5])

    # --- Propped Galvanized Steel Korean School Dustpan at Left Foot (철제 쓰레받기, x=2..7, y=29..43) ---
    c.vline(4, 29, 36, ink[0])       # upright wooden/metal dustpan stick
    c.vline(5, 29, 36, cha[5])
    c.px(4, 28, red[3])              # red hanging cap
    # Open metal scoop pan resting at foot of closet (x=2..7, y=36..43)
    c.rect(2, 36, 7, 43, ink[0])
    c.rect(3, 37, 6, 42, stl[3])
    c.vline(3, 37, 42, stl[5])       # bright left rim
    c.hline(3, 6, 42, stl[5])        # front rubber/metal scraping lip
    c.rect(4, 38, 6, 41, stl[1])     # recessed scoop interior

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-sch-tv — 32x48px (2x3, Class A)
# 교실 천장·벽면 방송용 스피커·TV 거치대 — Rolling school AV cart carrying
# an emergency-broadcast television and PA box.
# ---------------------------------------------------------------------------
def make_sch_tv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kin = R["kinari"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    grn = R["green"]
    blu = R["blue"]

    # Grounded shadow under rolling 4-caster AV cart base (y=42..46)
    c.ellipse(15.5, 44.0, 12.5, 2.5, kur[0])
    c.rect(5, 43, 26, 44, ink[0])

    # =======================================================================
    # TOP MAST: Mounted Classroom PA Broadcast Speaker Box (방송용 스피커, x=8..23, y=1..9)
    # =======================================================================
    # Twin rear steel mast bars connecting top speaker down to TV shelf
    c.vline(11, 8, 11, stl[3])
    c.vline(20, 8, 11, stl[3])

    c.rect(8, 1, 23, 8, ink[0])
    # 3/4 Cream/Kinari Top Surface of PA Speaker (y=2..3)
    c.hline(9, 22, 2, kin[5])
    c.hline(9, 22, 3, kin[3])
    # Front woven dark speaker grille & school badge (y=4..7)
    c.rect(9, 4, 22, 7, kin[4])
    for sy in range(4, 8):
        for sx in range(10, 22):
            c.px(sx, sy, kur[2] if (sx + sy) % 2 == 0 else kur[1])
    c.px(15, 5, stl[5])  # tiny silver PA brand emblem
    c.px(16, 5, stl[4])
    c.px(21, 4, red[4])  # glowing red ON-AIR / emergency override LED

    # =======================================================================
    # UPPER TIER: Classroom TV Displaying Emergency Quarantine Broadcast (x=4..27, y=10..24)
    # =======================================================================
    c.rect(4, 10, 27, 24, ink[0])
    # 3/4 Dark Charcoal TV Housing Top Plane (y=11..12)
    c.hline(5, 26, 11, kur[4])
    c.hline(5, 26, 12, kur[2])
    # Front CRT/LCD Bezel (y=13..23)
    c.rect(5, 13, 26, 23, kur[1])
    c.vline(5, 13, 23, kur[3])

    # Glowing Emergency Broadcast Screen ('긴급재난방송', x=6..25, y=14..21)
    for y in range(14, 22):
        for x in range(6, 26):
            # Cold CRT blue-teal phosphor glow with subtle scanlines
            c.px(x, y, gls[4] if y % 2 == 0 else gls[3])

    # Urgent RED Emergency Alert Banner across top & center of TV screen!
    c.rect(6, 14, 25, 16, red[3])
    c.hline(7, 24, 15, red[4])
    # White alert headline pixels ('긴급 대피') inside red banner
    for wx in (8, 9, 11, 12, 15, 16, 18, 20, 22, 23):
        c.px(wx, 15, wht[6])

    # Yellow Hazard Warning Triangle on left of screen (x=8..12, y=17..20)
    c.px(10, 17, yel[5])
    c.hline(9, 11, 18, yel[5])
    c.hline(8, 12, 19, yel[5])
    c.hline(8, 12, 20, yel[4])
    c.px(10, 18, ink[0])
    c.px(10, 19, red[3])

    # Emergency sub-caption ticker & static interference glitch bar on right (x=14..24, y=18..20)
    c.hline(14, 23, 18, wht[6])
    c.hline(14, 21, 20, gls[6])
    # TV power LED & channel buttons on bottom bezel (y=22)
    c.px(24, 22, grn[4])
    c.px(21, 22, kur[4])
    c.px(22, 22, kur[4])

    # =======================================================================
    # LOWER ROLLING STEEL AV CART FRAME & PA AMPLIFIER DECK (x=3..28, y=24..45)
    # =======================================================================
    # Upper Steel Shelf Platform supporting TV (x=3..28, y=24..26)
    c.rect(3, 24, 28, 26, ink[0])
    c.hline(4, 27, 25, stl[5])
    c.hline(4, 27, 26, kur[3])

    # Rear inner legs (x=7, x=24, y=27..39) drawn first for true 3/4 depth
    c.vline(7, 27, 39, kur[2])
    c.vline(24, 27, 39, kur[2])

    # Middle Steel Shelf (x=4..27, y=33..35) with School PA Amplifier / Receiver Box (y=28..33)
    c.rect(5, 33, 26, 35, ink[0])
    c.hline(6, 25, 34, kur[3])

    # PA Broadcast Amplifier & Mic Receiver Unit on Middle Shelf (x=7..24, y=28..33)
    c.rect(7, 28, 24, 33, ink[0])
    c.hline(8, 23, 29, ibu[5])   # 3/4 top surface of amp box
    c.rect(8, 30, 23, 32, ibu[3])
    # Illuminated VU meter, red fault light, and rotary volume knobs
    c.rect(9, 30, 13, 31, kur[1])
    c.px(10, 31, grn[4])
    c.px(11, 31, yel[5])
    c.px(12, 31, red[4])
    c.px(18, 31, stl[6])  # rotary dial 1
    c.px(21, 31, stl[6])  # rotary dial 2

    # Bottom Steel Cart Tray (x=3..28, y=39..41) carrying Emergency Binder & Extension Reel
    c.rect(3, 39, 28, 41, ink[0])
    c.hline(4, 27, 39, kur[4])   # 3/4 shelf top
    c.hline(4, 27, 40, kur[2])

    # Blue/white AV broadcast manual & red cable reel on bottom shelf (y=36..39)
    c.rect(8, 37, 15, 39, ink[0])
    c.hline(9, 14, 37, blu[4])
    c.hline(9, 14, 38, wht[5])
    c.rect(18, 36, 22, 39, ink[0])
    c.rect(19, 37, 21, 38, red[3])

    # Front Left & Front Right Vertical Steel Support Posts (x=4..5 and x=26..27, y=26..41)
    for px0 in (4, 26):
        c.vline(px0, 26, 41, ink[0])
        c.vline(px0 + 1, 26, 41, stl[4] if px0 == 4 else kur[3])

    # Dangling Coiled Black Power / PA Cord along right post (x=27..29, y=22..38)
    for cy in range(23, 38):
        cx = 28 if cy % 3 != 0 else 29
        c.px(cx, cy, ink[0])

    # 4 Swivel Rubber Caster Wheels (y=41..45)
    for wx in (5, 25):  # front casters
        c.rect(wx - 1, 42, wx + 1, 45, ink[0])
        c.px(wx, 42, stl[5])     # metal fork bracket
        c.vline(wx, 43, 44, kur[2])
    for wx in (8, 22):  # slightly higher rear casters
        c.rect(wx, 41, wx + 1, 43, ink[0])
        c.px(wx, 42, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-sch-pap — 48x32px (3x2, Class C, decal)
# 교실 바닥 흩어진 시험지·교과서(바닥) — Walkable scuffed wooden classroom
# floorboards strewn with scattered exam sheets.
# ---------------------------------------------------------------------------
def make_sch_pap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    cha = R["cha"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kur = R["kuro"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    tel = R["teal"]
    yel = R["yellow"]

    # --- Irregular Organic Scuffed Wooden Classroom Floorboard Patch (Class C Decal, flat) ---
    for y in range(2, 30):
        for x in range(2, 46):
            dx = (x - 23.5) / 21.0
            dy = (y - 15.5) / 13.0
            wobble = 0.08 * math.sin(x * 0.65 + y * 0.4) + 0.06 * math.cos(y * 0.85 - x * 0.3)
            dist = dx * dx + dy * dy + wobble
            if dist <= 1.0:
                plank_row = y // 4
                is_seam_h = (y % 4 == 0)
                seam_x = ((plank_row * 13) + 7) % 16
                is_seam_v = ((x % 16) == seam_x)

                if dist >= 0.86:
                    col = fwd[1]  # soft dark wood edge transition, no vertical wall shadow
                elif is_seam_h or is_seam_v:
                    col = fwd[0]  # recessed tongue-and-groove floorboard joint
                else:
                    # Alternating warm worn Korean school floorboards
                    tone = (plank_row + (x // 16)) % 3
                    base = fwd[3] if tone == 0 else (fwd[2] if tone == 1 else ced[3])
                    if (x * 7 + y * 3) % 11 == 0:
                        base = fwd[4]  # wood grain highlight streak
                    elif (x * 13 + y * 5) % 17 == 0:
                        base = dwd[2]  # black rubber sneaker scuff mark
                    col = base
                c.px(x, y, col)

    # Extra diagonal rubber shoe skid marks & dust on classroom floor
    c.line(8, 22, 13, 24, dwd[1])
    c.line(33, 7, 37, 9, dwd[1])

    # Helper to stamp crisp flat exam paper sheets on the floor
    def draw_exam_sheet(x0: int, y0: int, w: int, h: int, paper: RGBA, shade: RGBA, graded: bool = False) -> None:
        # Thin subtle contact outline against wooden floorboards
        c.rect(x0, y0, x0 + w - 1, y0 + h - 1, shade)
        c.rect(x0, y0, x0 + w - 2, y0 + h - 2, paper)
        # Two-column Korean mock-exam ('전국연합학력평가' B4/A4 style) header & text lines
        c.hline(x0 + 1, x0 + w - 3, y0 + 1, kur[3])
        for ty in range(y0 + 3, y0 + h - 2, 2):
            mid = x0 + (w - 2) // 2
            c.hline(x0 + 1, max(x0 + 1, mid - 1), ty, cwh[2])
            if mid + 1 <= x0 + w - 3:
                c.hline(mid + 1, x0 + w - 3, ty, cwh[2])
        if graded:
            # Red teacher score circle / slash mark
            c.px(x0 + w - 3, y0 + 1, red[3])
            c.px(x0 + w - 4, y0 + 2, red[3])

    # --- 1) Top-Left B4 Mock-Exam Test Sheet (모의고사 시험지, x=6..16, y=5..12) ---
    draw_exam_sheet(6, 5, 11, 8, wht[6], fwd[0], graded=True)
    c.px(15, 5, crm[4])  # dog-eared folded top-right corner

    # --- 2) Bottom-Left Angled / Overlapping Exam Sheet (x=10..19, y=15..23) ---
    c.poly([(10, 17), (17, 15), (19, 22), (12, 24)], fwd[0])
    c.poly([(10, 17), (16, 15), (18, 21), (12, 23)], crm[5])
    c.line(11, 18, 15, 17, kur[3])
    c.line(12, 20, 16, 19, cwh[2])
    c.px(15, 17, red[3])  # red X mark

    # --- 3) Center Splayed Open High-School Textbook (교과서, x=17..29, y=9..18) ---
    # Teal/blue textbook cover edges visible underneath open white pages
    c.rect(17, 9, 29, 18, fwd[0])
    c.rect(17, 9, 28, 17, blu[2])
    c.rect(18, 10, 22, 16, wht[5])   # left textbook page
    c.rect(23, 10, 27, 16, crm[6])   # right textbook page
    c.vline(23, 10, 16, crm[3])      # center binding crease
    # Tiny teal diagram box & printed paragraphs
    c.rect(19, 11, 21, 12, tel[4])
    c.hline(19, 21, 14, cwh[2])
    c.hline(24, 26, 11, kur[3])
    c.hline(24, 26, 13, cwh[2])
    c.hline(24, 26, 15, cwh[2])

    # --- 4) Iconic Korean Pink-Grid OMR Answer Card (OMR 답안지, x=28..35, y=19..25) ---
    c.rect(28, 19, 35, 25, fwd[0])
    c.rect(28, 19, 34, 24, wht[6])
    c.hline(29, 33, 20, pnk[4])      # pink OMR optical header strip
    for ox in (29, 31, 33):
        c.vline(ox, 21, 23, pnk[3])  # pink bubble columns
    # Filled black computer-pen bubbles!
    c.px(29, 21, ink[0])
    c.px(31, 22, ink[0])
    c.px(33, 21, ink[0])
    c.px(31, 23, ink[0])

    # --- 5) Top-Right Exam Sheet with Trampled Bloody Sneaker Print (x=31..40, y=9..16) ---
    draw_exam_sheet(31, 9, 10, 8, wht[5], fwd[0], graded=False)
    # Dark bloody sneaker tread stamp stepping across paper onto wood floor!
    c.rect(34, 12, 37, 14, red[2])
    c.px(35, 13, red[1])
    c.px(38, 14, red[1])
    c.px(39, 15, red[0])

    # --- 6) Dropped Computer Sign-Pen & Snapped Yellow Pencil on Floor ---
    # Black/red Korean OMR computer sign-pen (컴퓨터용 사인펜) near OMR card (x=21..25, y=22)
    c.hline(21, 24, 22, ink[0])
    c.px(25, 22, red[3])
    # Yellow wooden pencil near top-center (x=20..24, y=6)
    c.hline(20, 23, 6, yel[5])
    c.px(24, 6, pnk[4])  # pink eraser tip

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-sch-blk", 4, 2, "Class A", make_sch_blk),
    ("oz-w02-sch-desk", 3, 2, "Class A", make_sch_desk),
    ("oz-w02-sch-lock", 3, 3, "Class A", make_sch_lock),
    ("oz-w02-sch-lab", 3, 2, "Class A", make_sch_lab),
    ("oz-w02-sch-inf", 3, 3, "Class A", make_sch_inf),
    ("oz-w02-sch-shoe", 3, 3, "Class A", make_sch_shoe),
    ("oz-w02-sch-podi", 2, 2, "Class A", make_sch_podi),
    ("oz-w02-sch-clean", 2, 3, "Class A", make_sch_clean),
    ("oz-w02-sch-tv", 2, 3, "Class A", make_sch_tv),
    ("oz-w02-sch-pap", 3, 2, "Class C (decal)", make_sch_pap),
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
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b02 Korean High School Props (4x QA + 1x | occult-zombie.json)",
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
