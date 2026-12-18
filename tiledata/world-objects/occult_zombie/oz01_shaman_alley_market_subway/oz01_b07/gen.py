#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b07.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b07
Title: 공동묘지·납골당·장례식장·폐성당 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban supernatural horror RPG top-down
             (distinct top plane + front vertical face, moody moonlight & eerie candle/lamp glow)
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

    def polygon(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k])))
                xb = min(self.w - 1, int(math.floor(xs[k + 1])))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def add_dark_outline(self, outline_col: RGBA) -> None:
        """Ensure every interior sprite pixel bordering transparent space has a dark outline."""
        snap = self.buf.copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x, 3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx, 3] == 255:
                            self.buf[y, x] = outline_col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w01-cem-mound — 64x48px (4x3, Class B)
# 한국 전통 잔디 봉분 무덤·상석·비석 — Traditional rounded Korean grass burial
# mound fronted by a granite altar slab and stele.
# ---------------------------------------------------------------------------
def make_cem_mound() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    lwn = R["lawn"]
    mid = R["midori"]
    fol = R["foliage"]
    mos = R["moss"]
    soi = R["soil"]
    ear = R["earth"]
    stw = R["straw"]
    yel = R["yellow"]
    stn = R["stone"]
    con = R["concrete"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]

    # Grounded contact shadow beneath mound, sangseok, and stele
    c.ellipse(29.0, 28.5, 25.5, 8.5, ink[0])
    c.ellipse(27.5, 39.5, 16.0, 4.0, ink[0])
    c.ellipse(51.5, 40.5, 7.5, 2.8, ink[0])

    # --- Low curved stone retaining curb (사성석 / 둘레석) & soil skirt around mound base ---
    c.ellipse(28.5, 27.0, 24.5, 8.2, soi[0])
    c.ellipse(28.5, 26.5, 23.8, 7.6, soi[1])
    for x in range(6, 52):
        ang = (x - 28.5) / 23.8
        if abs(ang) <= 1.0:
            yb = int(round(26.8 + 7.2 * math.sqrt(max(0.0, 1.0 - ang * ang))))
            c.px(x, yb, ink[0])
            c.px(x, yb - 1, soi[1] if (x % 3 != 0) else mos[1])
            if x % 5 in (0, 1):
                c.px(x, yb - 2, stn[2] if x < 30 else stn[1])  # curb stones peeking at skirt

    # --- Rounded Korean Grass Burial Dome (봉분, cx=28.5, top y=4..base y=32) ---
    cx, cy_base = 28.5, 26.0
    rx, ry_top, ry_bot = 23.0, 21.5, 7.2
    for y in range(4, 34):
        for x in range(5, 53):
            dx = (x - cx) / rx
            if y <= cy_base:
                dy = (y - cy_base) / ry_top
            else:
                dy = (y - cy_base) / ry_bot
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # 3D sphere-dome normal lighting from top-left cool moonlight
                nz = math.sqrt(max(0.0, 1.0 - r2))
                lx, ly, lz = -0.48, -0.58, 0.66
                ny_norm = (y - cy_base) / (ry_top if y <= cy_base else ry_bot * 2.2)
                illum = dx * lx + ny_norm * ly + nz * lz

                # Grass tuft & dry autumn thatch micro-texture
                h = ((x * 37 + y * 17) ^ (x * 13)) % 19
                dry_patch = ((x - 19) ** 2 + (y - 13) ** 2 < 24 and h % 3 == 0) or (
                    (x - 35) ** 2 + (y - 19) ** 2 < 18 and h % 3 == 1
                )

                if r2 > 0.90:
                    col = ink[0] if y >= cy_base + 2 or x >= 44 else fol[0]
                elif dry_patch:
                    col = yel[2] if illum > 0.35 else (stw[2] if illum > 0.08 else soi[2])
                elif illum > 0.56:
                    col = mid[5] if h % 4 == 0 else lwn[3]
                elif illum > 0.36:
                    col = mid[4] if h % 3 == 0 else lwn[2]
                elif illum > 0.16:
                    col = mid[3] if h % 2 == 0 else lwn[1]
                elif illum > -0.05:
                    col = mid[2] if h % 3 != 0 else mos[1]
                else:
                    col = lwn[0] if h % 2 == 0 else fol[1]
                c.px(x, y, col)

    # Crisp grass blade tufts breaking smooth dome silhouette & surface contours
    tufts = [
        (17, 10, mid[5]), (18, 9, lwn[3]), (22, 7, mid[5]), (25, 6, mid[5]),
        (29, 6, lwn[3]), (33, 8, mid[4]), (14, 15, mid[5]), (20, 14, lwn[3]),
        (26, 13, mid[4]), (31, 15, mid[3]), (38, 14, mid[3]), (12, 20, lwn[2]),
        (19, 21, stw[3]), (24, 19, mid[4]), (30, 21, lwn[2]), (36, 22, mid[2]),
        (42, 20, lwn[1]), (15, 25, mos[2]), (39, 26, mos[1]), (27, 25, stw[2]),
    ]
    for tx, ty, tcol in tufts:
        c.px(tx, ty, tcol)
        if ty > 6:
            c.px(tx, ty - 1, tcol)

    # Crown outline touchup on dome top
    for x in range(15, 42):
        for y in range(3, 14):
            if c.get_alpha(x, y) == 0 and c.get_alpha(x, y + 1) == 255:
                c.px(x, y, fol[0])

    # --- Left Small Stone Boundary Post (망주석 단주, x=5..10, y=26..39) ---
    c.rect(5, 27, 10, 39, ink[0])
    c.rect(6, 26, 9, 28, stn[4])      # lotus bud top cap
    c.px(7, 26, stn[5])
    c.rect(6, 29, 9, 37, stn[2])      # octagonal granite shaft
    c.vline(6, 29, 37, stn[4])        # moonlit left edge
    c.vline(9, 29, 37, stn[1])        # shaded right edge
    c.hline(6, 9, 30, stn[1])         # carved neck groove
    c.rect(6, 37, 9, 38, mos[2])      # mossy foot

    # --- Right Traditional Granite Stele (비석 & 비좌, x=45..58, y=14..42) ---
    # Granite tortoise/lotus pedestal (비좌, x=45..58, y=35..42)
    c.rect(45, 35, 58, 41, ink[0])
    c.rect(46, 35, 57, 37, stn[4])    # 3/4 top plane of pedestal
    c.hline(46, 55, 35, stn[5])
    c.rect(46, 38, 57, 40, stn[2])    # front vertical face of pedestal
    for lx in (47, 50, 53, 56):
        c.px(lx, 38, stn[3])          # carved lotus petal reliefs
        c.px(lx, 40, mos[1])
    c.px(46, 40, mos[2])
    c.px(56, 39, mos[2])

    # Upright Stele Shaft & Rounded Lotus Head (비신 & 가첨석, x=47..56, y=14..36)
    # Eaved dark granite capstone (가첨석, x=46..57, y=14..18)
    c.rect(46, 15, 57, 18, ink[0])
    c.rect(48, 14, 55, 15, ink[0])
    c.hline(48, 54, 15, stn[5])       # top ridge highlight
    c.hline(47, 56, 16, stn[4])       # sloped roof cap top plane
    c.hline(47, 56, 17, stn[2])       # cap eaves lip
    c.px(47, 16, stn[5])

    # Polished Stele Body (비신, x=48..55, y=18..36)
    c.rect(48, 18, 55, 36, ink[0])
    for y in range(19, 36):
        c.px(49, y, stn[4])           # moonlit left bevel
        c.px(50, y, con[4])           # polished granite front face
        c.px(51, y, con[3])
        c.px(52, y, con[3])
        c.px(53, y, stn[2])
        c.px(54, y, stn[1])           # 3/4 right side thickness
    # Engraved vertical Hanja epitaph strokes down center of stele
    for hy in (20, 22, 23, 25, 27, 28, 30, 32, 33):
        c.px(51, hy, ink[1])
        if hy in (22, 27, 32):
            c.px(52, hy, stn[1])
    # Moss creeping up stele base
    c.px(49, 35, mos[3])
    c.px(50, 35, mos[2])
    c.px(53, 34, mos[1])

    # --- Front Granite Offering Altar Table (상석, x=15..41, y=29..42) ---
    # Two stout drum support stones (고석) & dark recess beneath slab (y=37..42)
    c.rect(16, 37, 40, 41, ink[0])
    c.rect(17, 38, 21, 41, stn[2])    # left stone leg
    c.vline(17, 38, 40, stn[3])
    c.rect(35, 38, 39, 41, stn[2])    # right stone leg
    c.vline(35, 38, 40, stn[3])
    c.rect(22, 38, 34, 41, kur[0])    # deep shadow cavity under altar

    # Thick Granite Slab (상석 상판 3/4 top plane y=29..34 + front vertical face y=35..38)
    c.rect(15, 29, 41, 38, ink[0])
    # 3/4 Top horizontal granite surface (y=30..34)
    c.rect(16, 30, 40, 34, stn[4])
    c.hline(16, 39, 30, stn[6])       # crisp moonlit rear/left bevel
    c.vline(16, 30, 34, stn[5])
    c.hline(16, 40, 34, stn[5])       # front top arris highlight
    # Subtle weathered pitting & moss on granite top
    c.px(19, 32, stn[3])
    c.px(36, 31, mos[3])
    c.px(37, 32, mos[2])
    c.px(38, 33, stn[3])
    # Front vertical dressed granite face (y=35..37)
    c.rect(16, 35, 40, 37, stn[2])
    c.hline(17, 35, 35, stn[3])
    c.vline(40, 35, 37, stn[1])
    c.px(23, 36, stn[1])              # hairline stone crack
    c.px(24, 37, stn[1])
    c.px(17, 37, mos[2])

    # --- Ritual Offerings Left on Sangseok Top ---
    # Small white porcelain soju offering cup & brass plate with withered fruit (x=21..33, y=30..33)
    c.rect(21, 31, 23, 33, ink[0])
    c.rect(21, 31, 22, 32, wht[5])    # white ceramic cup
    c.px(22, 32, wht[3])
    # Small ritual offering plate with dried jujube/persimmon & white chrysanthemum sprig
    c.ellipse(29.0, 32.0, 3.2, 1.5, stn[1])
    c.ellipse(29.0, 31.8, 2.5, 1.1, crm[4])
    c.px(28, 31, red[2])              # dried red offering fruit
    c.px(30, 31, yel[3])
    c.px(33, 32, wht[5])              # lone withered white chrysanthemum head
    c.px(34, 32, crm[4])
    c.px(35, 32, fol[2])              # stem

    # --- Front Small Stone Incense Block (향로석, x=24..32, y=39..45) ---
    c.rect(24, 39, 32, 45, ink[0])
    c.rect(25, 40, 31, 41, stn[4])    # 3/4 top plane
    c.hline(25, 30, 40, stn[5])
    c.rect(25, 42, 31, 44, stn[2])    # front vertical face
    c.rect(27, 43, 29, 44, stn[1])    # carved recessed leg arch
    # Burnt incense ash bowl & glowing ember dot on hyangnoseok
    c.rect(27, 39, 29, 40, kur[2])
    c.px(28, 39, crm[4])
    c.px(28, 38, R["orange"][4])      # faint smoldering incense tip

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-cem-col — 48x48px (3x3, Class A)
# 납골당 유리 안치단 벽면 유골함 — Grid of dimly lit glass columbarium niches
# holding white ceramic urns and dried flowers.
# ---------------------------------------------------------------------------
def make_cem_col() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    mid = R["midori"]
    fol = R["foliage"]

    # Grounded indoor marble floor contact shadow
    c.ellipse(23.5, 44.5, 22.0, 2.6, ink[0])
    c.rect(3, 43, 44, 45, kur[0])

    # --- Outer 3/4 Columbarium Cabinet Body (x=3..44, y=2..44) ---
    c.rect(3, 2, 44, 44, ink[0])

    # Visible 3/4 Top Crown Plane (y=3..7, x=4..43): dark polished stone & mahogany/bronze trim
    c.rect(4, 3, 43, 6, kur[2])
    c.hline(4, 42, 3, stn[3])         # rear top edge highlight
    c.vline(4, 3, 6, stn[3])
    c.rect(5, 4, 42, 5, kur[1])       # dusty top plane
    c.hline(10, 24, 4, kur[2])        # dust streak
    c.hline(4, 43, 7, cha[4])         # front bronze cornice molding
    c.hline(4, 28, 7, cha[5])         # top-left highlight on bronze trim
    c.hline(4, 43, 8, dwd[1])         # cornice shadow line

    # Side dark-wood & bronze vertical pilasters (x=4..5 and x=42..43, y=8..39)
    for y in range(8, 40):
        c.px(4, y, wod[3])
        c.px(5, y, dwd[2])
        c.px(42, y, dwd[2])
        c.px(43, y, dwd[0])

    # Lower polished granite plinth base (y=40..43, x=4..43)
    c.rect(4, 40, 43, 43, kur[1])
    c.hline(4, 43, 40, cha[3])        # brass base rail
    c.hline(5, 42, 41, stn[2])        # upper plinth bevel
    c.rect(5, 42, 42, 43, kur[0])
    # Small brass row/section nameplate & vent slots on base
    c.rect(21, 41, 26, 42, cha[5])
    c.px(22, 42, cha[3])

    # --- 3x3 Grid of Recessed Glass Columbarium Niches ---
    # Columns: (6..16), (18..29), (31..41) | Rows: (9..18), (20..29), (31..39)
    col_ranges = [(6, 16), (18, 29), (31, 41)]
    row_ranges = [(9, 18), (20, 29), (31, 39)]

    # Bronze / dark-wood grid muntin dividers between niches
    c.rect(6, 9, 41, 39, dwd[1])
    for xm in (17, 30):
        c.vline(xm, 9, 39, cha[3])
        c.vline(xm, 9, 18, cha[4])
    for ym in (19, 30):
        c.hline(6, 41, ym, cha[3])

    # Per-niche custom storytelling (urn style, lighting state, tribute item)
    # (urn_kind: 'white', 'jade', 'gold', 'dark'; lit: 'warm', 'dim', 'dead_occult')
    specs = [
        [("white", "warm", "mum"), ("jade", "warm", "pink"), ("white", "dim", "photo")],
        [("gold", "warm", "photo"), ("white", "warm", "mum"), ("white", "dead_occult", "talisman")],
        [("jade", "dim", "mum"), ("white", "warm", "pink"), ("gold", "dim", "photo")],
    ]

    for r_idx, (y0, y1) in enumerate(row_ranges):
        for c_idx, (x0, x1) in enumerate(col_ranges):
            urn_kind, lit_mode, prop_kind = specs[r_idx][c_idx]
            nw = x1 - x0 + 1
            cx_u = x0 + nw // 2 - 1

            # Interior back wall & ceiling LED glow inside recessed niche
            if lit_mode == "warm":
                c.rect(x0, y0, x1, y1, wod[1])
                c.hline(x0 + 1, x1 - 1, y0, yel[3])      # warm recessed top strip
                c.hline(x0 + 2, x1 - 2, y0 + 1, yel[2])
                c.px(cx_u, y0, yel[5])                   # LED spot center
                c.hline(x0, x1, y1, wod[3])              # lit niche floor shelf
            elif lit_mode == "dim":
                c.rect(x0, y0, x1, y1, gls[1])
                c.hline(x0 + 1, x1 - 1, y0, gls[2])
                c.px(cx_u, y0, yel[3])
                c.hline(x0, x1, y1, stn[2])
            else:
                # Eerie flickered-out occult niche (cold dark blue-black + red talisman seal)
                c.rect(x0, y0, x1, y1, gls[0])
                c.hline(x0, x1, y1, kur[1])

            # Recessed left/top inner shadow frame
            c.vline(x0, y0, y1, ink[0])
            c.vline(x1, y0, y1, dwd[0])

            # --- Ceramic Cremation Urn (유골함, 5px wide x 6px tall sitting on y1-1) ---
            uy_bot = y1 - 1
            uy_top = uy_bot - 4
            if urn_kind == "white":
                u_hi, u_mid, u_sh, u_band = wht[6], wht[4], cwh[2], cha[5]
            elif urn_kind == "jade":
                u_hi, u_mid, u_sh, u_band = mid[6], mid[5], mid[3], wht[5]
            else:  # gold-rimmed porcelain
                u_hi, u_mid, u_sh, u_band = crm[6], yel[4], cha[4], cha[6]

            if lit_mode == "dead_occult":
                u_hi, u_mid, u_sh, u_band = cwh[3], cwh[1], gls[2], red[2]

            # Urn rounded body (x = cx_u-2 .. cx_u+2)
            c.hline(cx_u - 1, cx_u + 1, uy_top, u_mid)       # lid shoulder
            c.px(cx_u, uy_top - 1, u_hi)                     # lid finial knob
            for uy in range(uy_top + 1, uy_bot + 1):
                w_off = 2 if uy < uy_bot else 1
                for ux in range(cx_u - w_off, cx_u + w_off + 1):
                    if ux < cx_u:
                        c.px(ux, uy, u_hi)
                    elif ux == cx_u:
                        c.px(ux, uy, u_mid)
                    else:
                        c.px(ux, uy, u_sh)
            c.hline(cx_u - 1, cx_u + 1, uy_top + 2, u_band)  # decorative band / seal on urn

            # --- Miniature Tribute Beside Urn inside Niche ---
            tx = x1 - 2
            if prop_kind == "mum":
                c.px(tx, uy_bot, fol[3])
                c.px(tx, uy_bot - 1, wht[6])
                c.px(tx - 1, uy_bot, crm[4])
            elif prop_kind == "pink":
                c.px(tx, uy_bot, fol[2])
                c.px(tx, uy_bot - 1, pnk[4])
                c.px(tx - 1, uy_bot - 1, pnk[3])
            elif prop_kind == "photo":
                # Tiny 2x3 silver memorial portrait frame on left
                px0 = x0 + 1
                c.rect(px0, uy_bot - 2, px0 + 1, uy_bot, stl[4])
                c.px(px0 + 1, uy_bot - 1, kur[2])
            elif prop_kind == "talisman":
                # Cracked glass & yellow-red shaman paper talisman pasted over eerie niche!
                c.vline(x1 - 2, y0 + 2, y0 + 6, yel[4])
                c.px(x1 - 2, y0 + 3, red[3])
                c.px(x1 - 2, y0 + 5, red[2])

            # --- Front Glass Door Glint & Tiny Silver Keyhole ---
            c.px(x0 + 1, y0 + 2, gls[5] if lit_mode != "warm" else cwh[5])
            c.px(x0 + 2, y0 + 1, gls[4] if lit_mode != "warm" else wht[5])
            c.px(x0 + 1, y0 + 3, gls[3])
            # Keyhole dot on right edge of glass pane
            c.px(x1 - 1, (y0 + y1) // 2, stl[5])

            # Diagonal spider-crack on the dead occult niche glass (row 1, col 2)
            if lit_mode == "dead_occult":
                c.line(x0 + 2, y0 + 2, x0 + 6, y0 + 6, gls[5])
                c.px(x0 + 4, y0 + 3, cwh[4])
                c.px(x0 + 3, y0 + 5, gls[4])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-cem-alt — 64x48px (4x3, Class A)
# 장례식장 국화 영정 제단·향로 — Solemn white chrysanthemum funeral altar
# with black-ribboned frame and incense bowl.
# ---------------------------------------------------------------------------
def make_cem_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    kin = R["kinari"]
    fol = R["foliage"]
    grn = R["green"]
    dwd = R["darkwood"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    con = R["concrete"]

    # Grounded funeral hall floor contact shadow
    c.ellipse(31.5, 44.5, 29.0, 2.8, ink[0])
    c.rect(5, 43, 58, 45, ink[0])

    # --- Base Tiered Altar Table Draped in White & Black Pleated Mourning Skirt (y=28..44) ---
    c.rect(4, 28, 59, 44, ink[0])
    # Pleated white mourning cloth skirt along main wide altar (x=5..58, y=29..42)
    for x in range(5, 59):
        pleat = (x - 5) % 4
        for y in range(29, 43):
            if y in (29, 30):
                # Black mourning ribbon border band running along top of skirt
                col = kur[2] if pleat == 1 else (kur[1] if pleat in (0, 2) else kur[0])
            else:
                if pleat == 0:
                    col = cwh[2]
                elif pleat == 1:
                    col = wht[5]
                elif pleat == 2:
                    col = wht[4]
                else:
                    col = cwh[1]
                if y >= 41:
                    col = cwh[1] if pleat in (1, 2) else cwh[0]
            c.px(x, y, col)

    # --- Lush Two-Tiered White Chrysanthemum Floral Banks (흰 국화 꽃단, y=13..29) ---
    # Deep dark-green fern & floral foam bed backing both tiers
    c.rect(9, 13, 54, 21, ink[0])
    c.rect(10, 14, 53, 20, fol[1])
    c.rect(5, 20, 58, 29, ink[0])
    c.rect(6, 21, 57, 28, fol[1])

    def draw_mum_bank(x0: int, x1: int, y0: int, y1: int, seed_off: int) -> None:
        # Leafy green sprigs peeking at edges
        for x in range(x0, x1 + 1, 2):
            c.px(x, y0, fol[2] if (x % 4 == 0) else grn[2])
            c.px(x, y1, fol[1] if (x % 4 == 0) else fol[2])
        # Dense clusters of 3x3 / 2x2 white chrysanthemum blossoms
        for my in range(y0 + 1, y1, 3):
            row_shift = ((my + seed_off) % 2) * 2
            for mx in range(x0 + 1 + row_shift, x1 - 1, 3):
                # Skip central slot where portrait stands on upper tier
                c.px(mx, my, wht[6])              # bright white petal crown
                c.px(mx - 1, my, wht[5])
                c.px(mx + 1, my, crm[5])
                c.px(mx, my - 1, wht[5])
                if my + 1 <= y1:
                    c.px(mx, my + 1, cwh[3])      # lower shaded petals
                    c.px(mx - 1, my + 1, fol[2])  # green calyx tuck
                    c.px(mx + 1, my + 1, cwh[2])
                if ((mx + my) % 5) == 0:
                    c.px(mx, my, yel[4])          # subtle pale-yellow stamen core

    draw_mum_bank(10, 53, 14, 20, 0)
    draw_mum_bank(6, 57, 21, 28, 1)

    # --- Flanking Tall Altar Candlesticks & Pale Glowing Flames (x=11..14 & x=49..52) ---
    for cx_c in (12, 51):
        # Brass candlestick base & stem (y=11..19)
        c.rect(cx_c - 1, 17, cx_c + 1, 19, ink[0])
        c.hline(cx_c - 1, cx_c + 1, 18, cha[5])
        c.px(cx_c, 17, cha[6])
        # White taper candle body (y=8..16)
        c.rect(cx_c - 1, 8, cx_c + 1, 16, ink[0])
        c.vline(cx_c, 8, 16, wht[5])
        c.px(cx_c, 8, crm[6])
        # Glowing candle flame (y=4..7)
        c.rect(cx_c - 1, 4, cx_c + 1, 7, ink[0])
        c.px(cx_c, 7, org[4])
        c.px(cx_c, 6, yel[5])
        c.px(cx_c, 5, wht[6])

    # --- Centerpiece Deceased Portrait Frame with Black Mourning Ribbons (영정 사진, x=24..39, y=2..20) ---
    c.rect(24, 2, 39, 20, ink[0])
    # Outer carved dark-wood frame & inner silver fillet
    c.frame(25, 3, 38, 19, dwd[2])
    c.hline(25, 38, 3, dwd[4])        # 3/4 top edge of frame
    c.frame(26, 4, 37, 18, stl[4])    # silver inner trim
    # Portrait backdrop (somber cool grey studio gradient)
    c.rect(27, 5, 36, 17, con[2])
    c.rect(28, 5, 35, 11, con[3])
    # Eerie blurred/shadowed memorial figure silhouette (suit shoulders + ghostly pale face)
    c.rect(28, 13, 35, 17, kur[1])    # dark suit shoulders
    c.px(31, 14, wht[5])              # white shirt collar V
    c.px(32, 14, wht[4])
    c.px(31, 15, kur[0])              # black tie
    c.ellipse(31.5, 9.5, 2.3, 2.8, kin[3])  # pale eerie face
    c.hline(30, 33, 7, kur[1])        # dark hair
    c.px(30, 8, kur[1])
    c.px(33, 8, kur[1])
    c.px(30, 10, con[1])              # hollow shadowed eyes (K-occult uncanny vibe)
    c.px(33, 10, con[1])

    # Classic Korean Black Mourning Ribbon (검은 근조 리본) draped across top corners of frame
    # Left & right diagonal black bands meeting near top-center / draping down sides
    c.line(25, 8, 29, 3, kur[0])
    c.line(25, 9, 30, 3, kur[1])
    c.line(38, 8, 34, 3, kur[0])
    c.line(38, 9, 33, 3, kur[1])
    # Center top black rosette / bow knot (x=30..33, y=2..4)
    c.rect(30, 2, 33, 4, kur[0])
    c.px(31, 3, kur[2])
    c.px(32, 3, kur[1])
    # Hanging black ribbon tails on left & right frame edges
    c.vline(24, 8, 14, kur[0])
    c.vline(25, 9, 13, kur[1])
    c.vline(39, 8, 14, kur[0])
    c.vline(38, 9, 13, kur[1])

    # --- Projecting Front Offering Sub-Table (분향 상단, x=15..48, y=30..45) ---
    c.rect(15, 30, 48, 45, ink[0])
    # Crisp 3/4 white linen tabletop (y=31..36, x=16..47)
    c.rect(16, 31, 47, 36, wht[5])
    c.hline(16, 47, 31, cwh[3])       # rear crease against floral tier
    c.hline(16, 47, 36, wht[6])       # bright front linen arris
    # Front pleated cloth overhang & dark lower skirt (y=37..44)
    for x in range(16, 48):
        p = (x - 16) % 3
        c.px(x, 37, kur[1] if p != 1 else kur[2])  # black trim stripe
        for y in range(38, 45):
            c.px(x, y, wht[4] if p == 1 else (cwh[2] if p == 0 else cwh[1]))

    # --- Brass Incense Burner (향로), Incense Box (향합) & Laid White Mum Stems ---
    # Brass incense bowl (향로, x=28..35, y=28..34)
    c.rect(28, 29, 35, 34, ink[0])
    c.hline(29, 34, 30, crm[4])       # white incense ash bed visible in 3/4 top rim
    c.hline(28, 35, 31, cha[6])       # gleaming brass lip & handles
    c.rect(29, 32, 34, 33, cha[5])    # rounded brass belly
    c.px(30, 32, yel[5])              # specular highlight
    c.hline(29, 34, 34, cha[3])       # brass tripod feet
    # Lit incense sticks & curling pale smoke wisps rising before the portrait
    c.px(31, 28, org[4])
    c.px(32, 29, cha[4])
    c.px(31, 26, gls[5])              # curling blue-white incense smoke pixel wisps
    c.px(32, 24, cwh[4])
    c.px(31, 22, cwh[5])
    c.px(33, 20, gls[4])

    # Small lidded brass incense stick box (향합, x=21..24, y=32..34)
    c.rect(21, 32, 24, 34, ink[0])
    c.rect(21, 32, 23, 33, cha[5])
    c.px(22, 32, cha[7])

    # Single mourning white chrysanthemum stems laid on right of tabletop (헌화용 국화, x=38..45, y=32..35)
    c.hline(38, 43, 34, fol[2])       # green flower stem
    c.hline(39, 44, 33, grn[2])
    c.rect(43, 32, 45, 34, wht[6])    # white blossom head
    c.px(44, 34, crm[4])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-cem-wrea — 32x48px (2x3, Class A)
# 장례식장 근조 화환 스탠드 한 쌍 — Tall tripod mourning flower wreaths
# draped with black-lettered white ribbons.
# ---------------------------------------------------------------------------
def make_cem_wrea() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    yel = R["yellow"]
    pnk = R["pink"]
    stl = R["steel"]

    # Grounded contact shadows for the pair of tripod stands
    c.ellipse(8.5, 44.5, 7.0, 2.2, ink[0])
    c.ellipse(23.0, 45.0, 7.2, 2.2, ink[0])

    def draw_korean_wreath(cx: int, y_off: int, accent_col: RGBA) -> None:
        # --- Exposed Green-Painted Wire/Wood Tripod Legs at Bottom (y=34+y_off .. 44+y_off) ---
        y_leg_bot = 44 + y_off
        c.line(cx - 3, 33 + y_off, cx - 6, y_leg_bot, ink[0])
        c.line(cx - 2, 33 + y_off, cx - 5, y_leg_bot, fol[2])
        c.line(cx + 3, 33 + y_off, cx + 6, y_leg_bot, ink[0])
        c.line(cx + 2, 33 + y_off, cx + 5, y_leg_bot, fol[1])
        c.vline(cx, 33 + y_off, y_leg_bot - 1, ink[0])       # rear center tripod leg
        c.vline(cx + 1, 34 + y_off, y_leg_bot - 2, stl[1])
        c.hline(cx - 4, cx + 4, 38 + y_off, fol[1])          # horizontal wire crossbar

        # --- Lower Tier Floral Cushion (3단 하단 꽃장식, y=28..34) ---
        cy3 = 31 + y_off
        c.ellipse(cx, cy3, 5.6, 3.2, ink[0])
        c.ellipse(cx, cy3, 4.7, 2.4, fol[2])
        for fx, fy, fc in (
            (cx - 3, cy3, wht[5]), (cx - 1, cy3 - 1, wht[6]), (cx + 1, cy3, crm[5]),
            (cx + 3, cy3, cwh[4]), (cx, cy3 + 1, yel[4]), (cx - 2, cy3 + 1, cwh[3]),
        ):
            c.px(fx, fy, fc)

        # --- Middle Tier Floral Cushion (2단 중단 꽃장식, y=20..27) ---
        cy2 = 23 + y_off
        c.ellipse(cx, cy2, 6.4, 3.6, ink[0])
        c.ellipse(cx, cy2, 5.5, 2.8, fol[2])
        for fx in range(cx - 4, cx + 5, 2):
            c.px(fx, cy2 - 1, wht[6] if fx <= cx else crm[5])
            c.px(fx, cy2 + 1, cwh[4])
        c.px(cx, cy2, yel[5])

        # --- Top Large Circular Chrysanthemum Wreath Wheel (1단 메인 화환 링, y=2..19) ---
        cy1 = 10 + y_off
        #Radiating dark-green cycad/palm frond starburst tips around outer halo
        c.ellipse(cx, cy1, 7.3, 7.8, ink[0])
        c.ellipse(cx, cy1, 6.5, 7.0, fol[1])
        for dx, dy in (
            (-6, -4), (-7, 0), (-6, 4), (6, -4), (7, 0), (6, 4),
            (-4, -7), (0, -8), (4, -7), (-3, 7), (3, 7),
        ):
            c.px(cx + dx, cy1 + dy, ink[0])
        for dx, dy in (
            (-5, -4), (-6, 0), (-5, 3), (5, -4), (6, 0), (5, 3),
            (-3, -6), (0, -7), (3, -6),
        ):
            c.px(cx + dx, cy1 + dy, grn[2] if dx <= 0 else fol[2])

        # Dense ring of white & yellow chrysanthemum heads
        c.ellipse_ring(cx, cy1, 5.6, 6.0, 1.8, 2.0, cwh[3])
        for ang_i in range(12):
            rad = ang_i * (2.0 * math.pi / 12.0)
            bx = int(round(cx + 3.8 * math.cos(rad)))
            by = int(round(cy1 + 4.1 * math.sin(rad)))
            if ang_i in (0, 4, 8):
                bcol = yel[5]
            elif ang_i in (2, 6, 10):
                bcol = accent_col
            else:
                bcol = wht[6] if bx <= cx else crm[5]
            c.px(bx, by, bcol)
            if bx - 1 >= cx - 5 and bcol == wht[6]:
                c.px(bx - 1, by, wht[5])

        # Recessed dark hollow center of the top wreath wheel
        c.ellipse(cx, cy1, 1.8, 2.0, ink[0])
        c.px(cx, cy1, fol[0])

        # --- Twin Long White Silk Mourning Ribbons (근조 리본, y=15..41) ---
        # Left ribbon ("삼가 故人의 冥福을 빕니다" / sender) & Right ribbon ("謹 弔")
        lx0 = cx - 4
        rx0 = cx + 1
        rib_top = 15 + y_off
        rib_bot = 40 + y_off

        # Dark outlines around hanging ribbons
        c.rect(lx0 - 1, rib_top, lx0 + 3, rib_bot + 1, ink[0])
        c.rect(rx0 - 1, rib_top, rx0 + 3, rib_bot + 1, ink[0])

        for ry in range(rib_top, rib_bot + 1):
            # Subtle flutter wave & shadow gradient down white silk strips
            sh = wht[6] if ry < rib_top + 12 else (wht[5] if ry < rib_top + 20 else cwh[4])
            ed = cwh[3] if ry < rib_top + 18 else cwh[2]
            c.px(lx0, ry, sh)
            c.px(lx0 + 1, ry, sh)
            c.px(lx0 + 2, ry, ed)

            c.px(rx0, ry, sh)
            c.px(rx0 + 1, ry, sh)
            c.px(rx0 + 2, ry, ed)

        # Crisp V-notch swallowtail cut at bottom of each ribbon
        c.px(lx0 + 1, rib_bot, ink[0])
        c.px(rx0 + 1, rib_bot, ink[0])

        # Black brush-calligraphy strokes ("謹弔" on right ribbon, vertical Hangul/Hanja on left)
        # Right ribbon bold "謹 弔" characters
        for ky in (rib_top + 4, rib_top + 5, rib_top + 7, rib_top + 11, rib_top + 12, rib_top + 14):
            c.px(rx0 + 1, ky, kur[0])
        c.px(rx0, rib_top + 5, kur[1])
        c.px(rx0 + 2, rib_top + 11, kur[1])
        # Left ribbon dense vertical condolence phrase strokes
        for ky in range(rib_top + 3, rib_bot - 3, 2):
            c.px(lx0 + 1, ky, kur[0] if (ky % 4 == 1) else kur[2])

    # Left wreath (slightly back, pale-yellow & white mums)
    draw_korean_wreath(8, 0, yel[4])
    # Right wreath (1px forward in 3/4 space, muted pale-pink/purple & white mums)
    draw_korean_wreath(23, 1, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-cem-cof — 48x32px (3x2, Class A)
# 반쯤 열린 낡은 목재 관·못자국 — Weathered dark-wood coffin resting on
# trestles with its lid pushed eerily askew.
# ---------------------------------------------------------------------------
def make_cem_cof() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stw = R["straw"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    brk = R["brick"]
    stl = R["steel"]
    cha = R["cha"]
    crm = R["cream"]

    # Grounded floor shadow beneath coffin trestles
    c.ellipse(23.5, 26.5, 20.5, 3.6, ink[0])
    c.ellipse(23.5, 26.5, 16.0, 2.2, kur[0])

    # --- Twin Wooden Burial Trestles (관 받침목, left x=8..14, right x=32..38, y=20..28) ---
    for tx in (8, 32):
        # Crossed A-frame timber trestle legs
        c.rect(tx, 21, tx + 6, 28, ink[0])
        c.vline(tx + 1, 22, 27, wod[3])
        c.vline(tx + 2, 22, 27, dwd[3])
        c.vline(tx + 4, 22, 27, wod[2])
        c.vline(tx + 5, 22, 27, dwd[1])
        c.hline(tx + 1, tx + 5, 24, dwd[4])   # horizontal brace bar
        c.px(tx + 3, 24, stl[3])              # iron bolt

    # --- Lower Coffin Box Body (3/4 Rectangular Korean Timber Coffin, x=3..41, y=8..23) ---
    c.rect(3, 8, 41, 23, ink[0])

    # Left/Head End Face of Coffin (x=4..6, y=9..22, slight 3/4 angle)
    c.rect(4, 9, 6, 22, dwd[2])
    c.vline(4, 9, 21, wod[3])

    # Exposed Dark Interior Cavity at Left/Front-Left (where lid is pushed askew: x=6..26, y=9..14)
    c.rect(6, 9, 26, 14, dwd[0])
    c.hline(6, 25, 9, wod[4])         # back wall top timber rim thickness
    c.hline(6, 25, 10, dwd[2])        # inner back plank wall
    # Rumpled soiled hemp burial shroud (삼베 수의) & eerie dark blood/ichor stain inside cavity
    c.rect(8, 11, 19, 14, stw[2])
    c.hline(9, 15, 12, stw[4])        # pale shroud fold
    c.hline(10, 17, 13, yel[2])
    c.px(12, 12, brk[1])              # dark dried occult blood stain on shroud
    c.px(13, 13, red[0])
    c.px(14, 12, red[1])
    # Eerie pale bony fingers / claw scratch marks on front rim of open cavity (x=9..12, y=14..15)
    c.px(10, 14, crm[4])
    c.px(12, 14, crm[3])
    c.vline(10, 15, 17, ced[4])       # splintered scratch gouges down front wood!
    c.vline(12, 15, 16, ced[3])

    # Front Vertical Plank Wall of Coffin Box (x=6..40, y=15..22)
    for y in range(15, 23):
        base_col = wod[3] if y in (15, 19) else (wod[2] if y in (16, 20) else dwd[3])
        if y == 18:
            base_col = dwd[1]         # horizontal plank joint seam
        if y == 22:
            base_col = dwd[1]
        for x in range(6, 41):
            col = base_col
            if x > 32:
                col = dwd[2] if base_col in (wod[3], wod[2]) else dwd[0]
            elif ((x * 7 + y * 3) % 13) == 0 and y != 18:
                col = dwd[2]          # weathered wood grain streak
            c.px(x, y, col)

    # Front top rim of lower coffin box visible before askew lid (x=6..23, y=14..15)
    c.hline(6, 23, 14, wod[5])
    # Bent rusty iron nails sticking UP from the pried-open coffin rim!
    for nx in (8, 15, 20):
        c.px(nx, 13, stl[4])
        c.px(nx, 14, cha[4])

    # Rusted nail heads & rope lashing marks along front coffin planks
    for nx in (7, 18, 28, 39):
        c.px(nx, 16, cha[3])
        c.px(nx, 21, stl[2])
    # Traditional hemp carrying-rope loop (결관 바) frayed & snapped at x=17..19
    c.vline(18, 15, 22, stw[2])
    c.vline(19, 16, 23, yel[2])
    c.px(18, 23, stw[3])              # snapped rope tail

    # --- Heavy Timber Coffin Lid Pushed Eerily Askew (관 뚜껑, shifted right & tilted, x=15..45, y=4..18) ---
    # Polygon outline & 3/4 angled plank lid overhanging the right-back/front-right
    lid_outline = [(18, 4), (44, 6), (45, 15), (19, 17), (15, 12)]
    c.polygon(lid_outline, ink[0])

    lid_top = [(19, 5), (43, 7), (44, 13), (20, 14), (16, 11)]
    c.polygon(lid_top, wod[4])

    # Plank seams, top-left moonlight highlight, and wood grain across angled lid
    c.line(19, 5, 43, 7, ced[4])      # moonlit rear-left bevel
    c.line(16, 11, 20, 14, ced[5])    # pried left edge highlight
    c.line(18, 8, 43, 10, dwd[2])     # longitudinal lid plank seam
    c.line(17, 10, 43, 12, wod[3])

    # Lid front/right 2px vertical edge thickness (y=14..16 along bottom of lid)
    c.line(16, 12, 20, 15, dwd[2])
    c.line(20, 15, 44, 14, dwd[2])
    c.line(20, 16, 44, 15, ink[0])

    # Torn Crimson Memorial Cloth Banner (명정 — red silk strip with white Hanja characters) draped over lid
    for dx in range(0, 5):
        bx = 27 + dx
        c.vline(bx, 6, 15, red[2] if dx in (1, 2, 3) else red[0])
    # Hanging torn flap of myeongjeong down front of coffin (x=28..31, y=15..20)
    c.rect(27, 15, 32, 20, ink[0])
    c.rect(28, 15, 31, 19, red[1])
    c.vline(29, 15, 18, red[2])
    # White brush calligraphy strokes on the crimson myeongjeong
    for my in (7, 9, 11, 13, 16, 18):
        c.px(29, my, crm[5])
        if my in (9, 13):
            c.px(30, my, crm[4])

    # Protruding bent nails & pry-bar splinter marks along askew lid edge
    c.px(17, 9, stl[5])
    c.px(22, 15, stl[4])
    c.px(36, 14, stl[4])
    c.px(42, 13, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-cem-cros — 48x64px (3x4, Class A)
# 폐성당 금 간 대형 목재 십자가 제단 — Weathered stone chapel altar backed
# by a tall dark wooden cross and melted candles.
# ---------------------------------------------------------------------------
def make_cem_cros() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    red = R["red"]
    brk = R["brick"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]

    # Grounded chapel stone floor shadow
    c.ellipse(23.5, 59.0, 22.0, 3.4, ink[0])
    c.rect(3, 57, 44, 60, ink[0])

    # --- Tall Cracked Dark-Timber Chapel Cross Behind Altar (y=2..40) ---
    # Vertical upright beam (x=19..28, y=2..40) & Horizontal crossbar (x=8..39, y=12..19)
    c.rect(19, 2, 28, 40, ink[0])
    c.rect(8, 12, 39, 19, ink[0])

    # 3/4 Top planes on top of vertical beam & top of left/right crossbar arms
    c.rect(20, 3, 27, 4, ced[3])
    c.hline(20, 26, 3, ced[4])
    c.rect(9, 13, 19, 14, wod[4])
    c.hline(9, 19, 13, ced[4])
    c.rect(28, 13, 38, 14, wod[4])
    c.hline(28, 37, 13, ced[3])

    # Vertical shaft front oak face (x=20..26) + right 3/4 thickness side (x=27)
    for y in range(5, 40):
        c.px(20, y, wod[4])           # moonlit left arris
        c.px(21, y, wod[3])
        c.px(22, y, dwd[3] if (y % 5 != 0) else dwd[2])
        c.px(23, y, dwd[3])
        c.px(24, y, wod[2] if (y % 4 != 0) else dwd[2])
        c.px(25, y, dwd[2])
        c.px(26, y, dwd[1])
        c.px(27, y, dwd[0])           # 3/4 right depth side

    # Crossbar front oak face (y=15..18, x=9..38)
    for x in range(9, 39):
        c.px(x, 15, wod[3] if x < 28 else wod[2])
        c.px(x, 16, dwd[3])
        c.px(x, 17, dwd[2])
        c.px(x, 18, dwd[1])
    c.vline(9, 14, 18, wod[4])        # left end-grain highlight
    c.vline(38, 14, 18, dwd[0])       # right end-grain shadow

    # Tarnished tilted "INRI" brass/parchment scroll nailed near top (x=21..26, y=6..8)
    c.rect(21, 6, 25, 8, cha[5])
    c.px(21, 6, cha[6])
    c.px(23, 7, dwd[1])
    c.px(25, 8, cha[3])

    # Dramatic jagged structural crack & missing splinter notch across cross center & right arm!
    c.line(21, 14, 26, 21, ink[0])
    c.px(22, 16, ced[4])              # raw pale splinter highlight beside crack
    c.px(25, 19, ced[3])
    # Cracked & chipped right crossbar end (x=32..35)
    c.line(33, 13, 35, 18, ink[0])
    c.px(34, 12, None)                # jagged missing chunk in top outline!
    c.px(34, 13, ink[0])
    c.px(32, 14, ced[4])
    # Damp creeping chapel ivy/moss climbing lower cross shaft (y=29..37)
    for mx, my, mc in (
        (20, 35, mos[2]), (21, 34, fol[2]), (21, 33, mos[3]), (22, 32, fol[1]),
        (25, 36, mos[1]), (26, 34, mos[2]), (24, 30, mos[2]),
    ):
        c.px(mx, my, mc)

    # --- Weathered Gothic Stone Chapel Altar in Foreground (x=3..44, y=36..59) ---
    # Stepped lower stone plinth (x=3..44, y=54..59)
    c.rect(3, 54, 44, 59, ink[0])
    c.hline(4, 43, 55, stn[3])        # plinth step top lip
    c.rect(4, 56, 43, 58, stn[1])
    c.rect(5, 56, 14, 58, stn[2])
    # Cracked stone corner & moss patches on plinth
    c.px(7, 57, mos[2])
    c.px(8, 58, mos[3])
    c.px(38, 57, mos[1])
    c.px(39, 58, mos[2])
    c.px(42, 55, ink[0])              # chipped corner

    # Altar Carved Stone Block Body (x=5..42, y=43..54)
    c.rect(5, 43, 42, 54, ink[0])
    c.rect(6, 44, 41, 53, stn[2])
    c.vline(6, 44, 53, stn[3])        # moonlit left stone pilaster
    c.vline(41, 44, 53, flg[1])       # shaded right stone pilaster
    # Three recessed Gothic pointed arches across altar front (left x=8..15, center x=19..28, right x=32..39)
    for ax0, ax1 in ((8, 15), (32, 39)):
        c.rect(ax0, 46, ax1, 52, flg[1])
        c.hline(ax0 + 1, ax1 - 1, 45, flg[1])
        c.vline(ax0, 46, 52, stn[1])
        c.vline(ax1, 46, 52, stn[3])  # inner right bevel catches light
        # Carved tiny stone trefoil / crack inside recess
        c.px((ax0 + ax1) // 2, 47, ink[0])
        c.px((ax0 + ax1) // 2, 48, stn[0])
    # Diagonal fracture crack on left stone panel
    c.line(12, 44, 15, 51, stn[0])
    c.px(13, 52, mos[2])

    # Projecting Mensa Stone Altar Slab (3/4 top plane y=36..41 + front overhang lip y=42..43, x=4..43)
    c.rect(4, 36, 43, 43, ink[0])
    c.rect(5, 37, 42, 41, stn[4])     # 3/4 horizontal top surface
    c.hline(5, 41, 37, stn[5])        # rear moonlit edge
    c.vline(5, 37, 41, stn[5])
    c.hline(5, 42, 41, con[5])        # crisp front arris
    c.rect(5, 42, 42, 43, stn[2])     # slab front cornice face
    c.hline(5, 30, 42, stn[3])
    # Dusty soot & ash patches on stone mensa top
    c.rect(14, 38, 33, 40, stn[3])
    c.px(36, 39, mos[2])

    # --- Tattered Wax-Stained Crimson Altar Frontal Runner Cloth (x=18..29, y=37..54) ---
    # Top cloth strip across mensa slab (y=37..41)
    c.rect(18, 37, 29, 41, red[1])
    c.hline(19, 28, 38, brk[2])
    c.hline(18, 29, 41, red[2])
    # Hanging front cloth banner with frayed ragged hem (y=42..54)
    c.rect(17, 42, 30, 53, ink[0])
    for y in range(42, 53):
        for x in range(18, 30):
            col = red[2] if x in (19, 20, 24) else (red[1] if x < 27 else red[0])
            c.px(x, y, col)
    # Ragged torn bottom fringe (y=52..54)
    for rx in (19, 22, 25, 28):
        c.px(rx, 53, ink[0])
        c.px(rx, 52, brk[1])
    for rx in (20, 23, 27):
        c.px(rx, 53, red[0])
        c.px(rx, 54, ink[0])
    # Tarnished gold embroidered cross emblem on altar cloth (x=22..25, y=45..50)
    c.vline(23, 45, 50, cha[5])
    c.vline(24, 45, 50, cha[4])
    c.hline(21, 26, 47, cha[5])
    c.px(23, 47, yel[4])
    # Dark stain / scorch mark on torn cloth corner
    c.px(26, 50, dwd[0])
    c.px(27, 51, dwd[1])

    # --- Clusters of Melted Tallow Candles & Cascading Wax Stalactites ---
    # Left candle cluster (x=7..14, y=29..45 — 2 lit stubs + thick melted wax waterfall)
    c.rect(7, 38, 14, 40, crm[4])     # pooled wax puddle on stone top
    c.hline(8, 13, 39, crm[5])
    # Wax drips hanging over stone slab front edge (y=41..46)
    for wx, wlen in ((8, 3), (10, 5), (12, 4), (13, 2)):
        c.vline(wx, 41, 41 + wlen, crm[4] if wx % 2 == 0 else yel[3])
        c.px(wx, 42 + wlen, ink[0])
    # Tall left candle (x=8..10, y=31..39) + lit flame
    c.rect(8, 31, 10, 38, ink[0])
    c.vline(9, 31, 38, crm[5])
    c.px(9, 30, org[4])
    c.px(9, 29, yel[5])
    c.px(9, 28, wht := R["white"][6])
    # Short melted left stub (x=11..13, y=34..39) + small flame
    c.rect(11, 34, 13, 38, ink[0])
    c.vline(12, 35, 38, yel[4])
    c.px(12, 33, org[4])
    c.px(12, 32, yel[5])

    # Right candle cluster (x=34..41, y=32..45 — 1 lit stub, 1 snuffed smoking stub + overturned brass chalice)
    # Overturned tarnished brass chalice on altar top (x=31..34, y=38..40)
    c.rect(31, 38, 34, 40, ink[0])
    c.hline(31, 33, 39, cha[5])
    c.px(34, 39, cha[3])
    # Pooled wax & drips on right (x=35..41)
    c.rect(35, 38, 40, 40, crm[3])
    for wx, wlen in ((36, 4), (38, 3), (39, 5)):
        c.vline(wx, 41, 41 + wlen, crm[3] if wx != 38 else yel[3])
        c.px(wx, 42 + wlen, ink[0])
    # Lit right candle (x=38..40, y=33..39)
    c.rect(38, 33, 40, 38, ink[0])
    c.vline(39, 34, 38, crm[5])
    c.px(39, 32, org[4])
    c.px(39, 31, yel[5])
    c.px(39, 30, wht)
    # Snuffed smoking stub (x=35..37, y=35..38)
    c.rect(35, 35, 37, 38, ink[0])
    c.vline(36, 36, 38, crm[4])
    c.px(36, 35, kur[1])              # charred wick
    c.px(36, 33, cwh := R["coolwhite"][4])  # thin smoke wisp
    c.px(37, 31, R["glass"][4])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-cem-pew — 48x32px (3x2, Class A)
# 부서지고 엎어진 폐성당 나무 장의자 — Dusty dark-oak church pew knocked
# slightly askew with scattered hymnals.
# ---------------------------------------------------------------------------
def make_cem_pew() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stn = R["stone"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    nav = R["navy"]
    yel = R["yellow"]
    cha = R["cha"]

    # Skewed grounded contact shadow (left side slightly forward y=25, right side broken/tilted back y=22)
    c.polygon([(3, 25), (43, 21), (45, 25), (5, 28)], ink[0])
    c.polygon([(6, 25), (41, 22), (42, 24), (7, 27)], kur[0])

    # Helper y-offset for slight askew diagonal tilt across x=4..43 (tilts up by 3px toward right)
    def y_tilt(x: int) -> int:
        return -int(round((x - 6) * 3.0 / 36.0))

    # --- Left Intact Gothic Oak End-Stanchion (x=4..9, y=6..26) ---
    c.rect(4, 8, 9, 26, ink[0])
    c.rect(5, 6, 8, 8, ink[0])        # carved gothic finial top
    c.px(6, 7, ced[4])                # 3/4 moonlit finial cap
    c.px(7, 7, wod[4])
    c.rect(5, 9, 8, 25, wod[3])       # outer side cheek of pew end
    c.vline(5, 9, 25, wod[4])         # front-left moonlit bevel
    c.rect(6, 11, 7, 17, dwd[2])      # recessed gothic panel
    c.rect(5, 15, 9, 17, wod[4])      # projecting armrest cap
    c.hline(5, 8, 15, ced[4])
    c.rect(4, 24, 9, 26, ink[0])      # trestle foot shoe
    c.hline(5, 8, 25, dwd[3])

    # --- Long Skewed Oak Pew Backrest & Seat (x=9..39) ---
    for x in range(9, 40):
        yt = y_tilt(x)
        # Jagged shattered gap in upper backrest at x=26..31!
        in_gap = 26 <= x <= 31

        # Backrest (top rail y=6+yt..8+yt, vertical slats y=9+yt..15+yt)
        y_top = 6 + yt
        y_seat_top = 15 + yt
        y_seat_front = 19 + yt
        y_apron = 21 + yt

        if not in_gap:
            c.px(x, y_top - 1, ink[0])
            # 3/4 Top rail plane (dusty oak highlight)
            dusty = (x in (12, 13, 14, 20, 21, 35, 36))
            c.px(x, y_top, kin[2] if dusty else ced[4])
            c.px(x, y_top + 1, wod[4] if not dusty else stn[3])
            # Vertical tongue-and-groove oak backrest panel
            for by in range(y_top + 2, y_seat_top):
                slat_seam = (x % 4 == 0)
                c.px(x, by, dwd[1] if slat_seam else (wod[2] if by < y_top + 5 else dwd[3]))
        else:
            # Shattered splintered backrest notch (x=26..31)
            jagged_y = y_top + (3 if x in (26, 31) else (5 if x in (27, 30) else 6))
            c.px(x, jagged_y - 1, ink[0])
            c.px(x, jagged_y, ced[5] if x % 2 == 0 else ced[4])  # raw splintered oak spikes!
            for by in range(jagged_y + 1, y_seat_top):
                c.px(x, by, dwd[2] if (x % 3 != 0) else dwd[1])

        # 3/4 Flat Seat Plank Top Plane (y = y_seat_top .. y_seat_front-1)
        c.px(x, y_seat_top, dwd[1])   # crease where backrest meets seat
        for sy in range(y_seat_top + 1, y_seat_front):
            dust_spot = ((x + sy * 3) % 11 == 0)
            c.px(x, sy, stn[3] if dust_spot else (wod[4] if sy == y_seat_front - 1 else wod[3]))
        # Seat front overhanging bullnose & dark apron underneath
        c.px(x, y_seat_front, ced[3] if x < 28 else wod[3])
        c.px(x, y_seat_front + 1, dwd[2])
        c.px(x, y_apron, dwd[0])
        c.px(x, y_apron + 1, ink[0])

    # Broken/collapsed center kneeling rail / stretcher underneath pew (x=11..35, y=22..25)
    c.line(10, 23, 24, 23, dwd[2])
    c.line(10, 24, 24, 24, ink[0])
    c.px(25, 23, ced[4])              # snapped stretcher splinter tip!

    # --- Right Damaged/Cracked Gothic End-Stanchion (x=38..43, y=4..22, bottom leg snapped!) ---
    c.rect(38, 5, 43, 22, ink[0])
    c.rect(39, 4, 42, 6, ink[0])
    c.px(40, 5, wod[4])
    c.rect(39, 6, 42, 20, dwd[3])
    c.vline(39, 6, 20, wod[3])
    c.rect(39, 12, 43, 14, wod[4])    # right armrest
    # Snapped right foot + fallen wooden leg chunk lying beside it (x=41..45, y=22..25)
    c.px(40, 21, ced[4])              # raw broken leg stub
    c.rect(41, 23, 45, 25, ink[0])
    c.hline(42, 44, 24, wod[3])
    c.px(42, 24, ced[4])

    # Broken backrest plank shard lying across the right side of the pew seat (x=27..34, y=13..16)
    c.line(27, 15, 34, 13, ink[0])
    c.line(27, 14, 33, 12, ced[4])

    # --- Scattered Fallen Hymnals & Torn Prayer Pages ---
    # 1. Open crimson hymnal face-up on floor in front-left (x=12..19, y=25..29)
    c.rect(12, 25, 19, 29, ink[0])
    c.rect(13, 26, 18, 28, red[1])    # red cloth cover border
    c.rect(13, 26, 15, 27, crm[5])    # left open page
    c.rect(16, 26, 18, 27, crm[4])    # right open page
    c.px(14, 27, stn[2])              # tiny printed hymn lines
    c.px(17, 27, stn[2])

    # 2. Closed dark-navy hymnal with gold cross on floor in front-right (x=30..36, y=24..28)
    c.rect(30, 24, 36, 28, ink[0])
    c.rect(31, 25, 35, 26, nav[2])    # 3/4 book cover top
    c.hline(31, 35, 27, crm[4])       # gilded page block thickness!
    c.px(33, 25, yel[4])              # tiny gold cross on cover
    c.px(33, 26, cha[5])

    # 3. Loose torn white hymnal sheet resting on the dusty pew seat (x=15..18, y=15..17)
    c.rect(15, 15, 18, 17, crm[5])
    c.px(16, 16, stn[2])
    c.px(18, 17, crm[3])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-cem-lamp — 16x48px (1x3, Class A)
# 공동묘지 안개 속 녹슨 철제 가로등 — Corroded cemetery lamp post casting
# a sickly pale-yellow cone of light.
# ---------------------------------------------------------------------------
def make_cem_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    mos = R["moss"]
    mid = R["midori"]

    # --- Grounded Sickly Pale-Yellow Mist Light Pool & Base Shadow (y=40..46, x=1..14) ---
    # Outer dark shadow ring + sickly lit foggy graveyard ground collar around the iron pedestal
    c.ellipse(7.5, 43.5, 6.8, 2.8, ink[0])
    c.ellipse(7.5, 43.3, 5.8, 2.1, yel[0])
    c.ellipse(7.5, 43.2, 4.6, 1.6, yel[1])
    c.px(3, 43, mid[2])               # sickly greenish-yellow fog tint on ground
    c.px(12, 43, mid[2])
    c.px(5, 44, yel[2])
    c.px(10, 44, yel[2])

    # --- Weathered Stone & Corroded Cast-Iron Octagonal Pedestal (y=34..44, x=4..11) ---
    c.rect(4, 39, 11, 43, ink[0])     # wide lower stone/iron base block
    c.hline(5, 10, 39, yel[2])        # overhead lantern light catching pedestal shoulder!
    for y in range(40, 43):
        c.px(5, y, stn[3] if y == 40 else mos[2])
        c.px(6, y, kur[2])
        c.px(7, y, cha[3])            # flaking rust patch
        c.px(8, y, kur[1])
        c.px(9, y, kur[1])
        c.px(10, y, mos[1] if y == 42 else kur[0])

    # Fluted tapered cast-iron lower column (y=33..38, x=5..10)
    c.rect(5, 33, 10, 38, ink[0])
    c.hline(6, 9, 33, yel[2])         # warm sickly top lip highlight from lamp above
    for y in range(34, 39):
        c.px(6, y, stl[3] if y % 2 == 0 else cha[3])
        c.px(7, y, kur[2])
        c.px(8, y, cha[2] if y in (35, 36) else kur[1])
        c.px(9, y, kur[0])

    # --- Slender Corroded Iron Post Shaft (y=16..32, x=6..9) ---
    for y in range(16, 33):
        c.px(6, y, ink[0])
        # Upper shaft washed by sickly yellow glow, lower shaft in cold corroded iron & rust
        if y <= 21:
            c.px(7, y, yel[2] if y <= 18 else cha[4])
            c.px(8, y, cha[2])
        else:
            c.px(7, y, stl[3] if (y % 4 != 0) else cha[3])
            c.px(8, y, kur[1] if (y % 5 != 0) else aka[2])
        c.px(9, y, ink[0])

    # Decorative cast-iron collar rings along shaft (y=23 and y=29)
    for ry in (23, 29):
        c.hline(5, 10, ry, ink[0])
        c.px(6, ry, stl[4] if ry == 29 else yel[2])
        c.px(7, ry, cha[4])
        c.px(8, ry, kur[2])
        c.px(9, ry, ink[0])

    # --- Sickly Pale-Yellow Foggy Cone of Light Beneath Lantern (y=14..22, binary-alpha pixel dither rays) ---
    # Crisp tapering rays & mist motes flanking upper post without blocky solid background fill
    cone_pixels = [
        # y=14..16 right under lantern frog bracket
        (3, 14, yel[2]), (4, 14, yel[3]), (11, 14, yel[3]), (12, 14, yel[2]),
        (2, 15, yel[1]), (4, 15, yel[4]), (5, 15, yel[3]), (10, 15, yel[3]), (11, 15, yel[4]), (13, 15, yel[1]),
        (3, 16, yel[2]), (5, 16, yel[3]), (10, 16, yel[3]), (12, 16, yel[2]),
        # Tapering diagonal misty light rays & moths down y=17..22
        (2, 17, yel[1]), (4, 17, yel[2]), (11, 17, yel[2]), (13, 17, yel[1]),
        (3, 18, mid[3]), (5, 18, yel[2]), (10, 18, yel[2]), (12, 18, mid[3]),
        (1, 19, yel[1]), (4, 19, yel[1]), (11, 19, yel[1]), (14, 19, yel[1]),
        (3, 20, yel[1]), (12, 20, yel[1]),
        (2, 21, mid[2]), (13, 21, mid[2]),
    ]
    for lx, ly, lcol in cone_pixels:
        c.px(lx, ly, lcol)

    # --- Crooked Wrought-Iron Hexagonal Cemetery Lantern Head (y=1..15, x=2..13) ---
    # Pointed iron finial spire (y=1..3, slightly tilted right at x=8 for haunted crookedness)
    c.px(8, 1, ink[0])
    c.hline(7, 8, 2, ink[0])
    c.px(7, 2, stl[3])
    c.rect(6, 3, 9, 4, ink[0])
    c.px(7, 3, cha[4])
    c.px(8, 3, kur[2])

    # Stepped pyramidal corroded iron hood (y=4..6, x=2..13)
    c.rect(4, 4, 11, 5, ink[0])
    c.rect(2, 5, 13, 6, ink[0])
    c.hline(5, 8, 4, stl[4])          # moonlit top-left roof facet
    c.hline(9, 10, 4, cha[3])         # rusted right facet
    c.hline(3, 7, 5, stl[3])
    c.hline(8, 11, 5, aka[3])         # rust corrosion streak on hood
    c.px(12, 5, kur[1])
    c.hline(3, 12, 6, kur[0])         # hood eaves shadow

    # Glowing Sickly Pale-Yellow Glass Lantern Cage (y=7..13, x=3..12)
    c.rect(3, 7, 12, 13, ink[0])
    for y in range(7, 13):
        c.px(4, y, yel[3])            # left glass pane
        c.px(5, y, yel[4])
        c.px(6, y, kur[1])            # front-left iron mullion bar
        c.px(7, y, yel[5])            # bright sickly core mantle
        c.px(8, y, crm[6] if y in (9, 10) else yel[5])
        c.px(9, y, yel[4])
        c.px(10, y, kur[0])           # front-right iron mullion bar
        c.px(11, y, yel[2])           # dimmer fogged right glass pane
    # Cracked pane line & grime at bottom of glass
    c.px(5, 12, mid[4])
    c.px(7, 12, yel[3])
    c.px(8, 12, yel[4])
    c.px(9, 8, cha[3])                # rust drip on glass

    # Lower lantern basin & scrolled wrought-iron frog brackets (y=13..16, x=4..11)
    c.hline(4, 11, 13, ink[0])
    c.hline(5, 10, 13, cha[3])
    c.rect(5, 14, 10, 15, ink[0])
    c.hline(6, 9, 14, yel[3])         # under-lit iron collar
    c.px(5, 15, cha[3])               # left scroll bracket curl
    c.px(10, 15, cha[2])              # right scroll bracket curl

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-cem-gate — 48x48px (3x3, Class A)
# 녹슨 철창 공동묘지 대문 기둥 — Weathered stone cemetery pillar with bent
# rusted wrought-iron gate leaf.
# ---------------------------------------------------------------------------
def make_cem_gate() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    mos = R["moss"]
    fol = R["foliage"]

    # Grounded contact shadow under left granite pillar & swung wrought-iron gate leaf
    c.ellipse(11.0, 43.5, 9.5, 3.0, ink[0])
    c.polygon([(18, 42), (45, 44), (45, 46), (18, 44)], ink[0])

    # --- Left Massive Weathered Granite Cemetery Gate Pillar (x=2..19, y=3..44) ---
    # Stepped granite plinth base (x=2..19, y=38..44)
    c.rect(2, 38, 19, 44, ink[0])
    c.hline(3, 18, 39, stn[4])        # plinth 3/4 top bevel
    c.rect(3, 40, 18, 43, stn[2])
    c.vline(3, 40, 43, stn[3])
    c.rect(16, 39, 18, 43, flg[1])    # right 3/4 depth side of plinth
    # Moss & damp lichen creeping over lower pillar stones
    for mx, my, mc in (
        (4, 42, mos[2]), (5, 43, mos[3]), (6, 43, mos[2]), (7, 42, fol[2]),
        (13, 43, mos[1]), (14, 42, mos[2]), (15, 43, mos[1]),
    ):
        c.px(mx, my, mc)

    # Ashlar Granite Block Pillar Shaft (x=3..18, y=11..38)
    c.rect(3, 11, 18, 38, ink[0])
    for y in range(12, 38):
        for x in range(4, 18):
            if x >= 15:
                # 3/4 right vertical depth face of square pillar
                col = flg[1] if (y % 6 != 0) else stn[0]
            else:
                # Front ashlar granite blocks with horizontal & staggered vertical mortar courses
                course = (y - 12) // 5
                is_h_mortar = ((y - 12) % 5 == 0)
                v_joint_x = 9 if (course % 2 == 0) else 12
                is_v_mortar = (x == v_joint_x)
                if is_h_mortar or is_v_mortar:
                    col = stn[1]
                elif x == 4:
                    col = stn[4]      # moonlit left arris
                else:
                    col = stn[3] if ((x + course) % 4 != 0) else flg[3]
            c.px(x, y, col)

    # Carved Vertical Cemetery Name Tablet Inset on Pillar Front ("공동묘지", x=7..12, y=15..31)
    c.rect(7, 15, 12, 31, stn[0])
    c.rect(8, 16, 11, 30, con[4])     # pale dressed granite plaque
    c.vline(11, 16, 30, con[3])
    # Engraved weathered dark characters down tablet (4 blocks for 공·동·묘·지)
    for cy_ch in (17, 21, 24, 28):
        c.px(9, cy_ch, ink[1])
        c.px(10, cy_ch + 1, stn[1])
        if cy_ch in (17, 24):
            c.px(10, cy_ch, stn[1])
            c.px(9, cy_ch + 1, ink[1])

    # Weather cracks & rust streaks bleeding down stone from iron gate hinges (y=17 & y=34)
    c.vline(16, 18, 22, cha[2])
    c.px(16, 19, aka[3])
    c.vline(16, 35, 38, cha[2])
    c.px(5, 36, mos[2])
    c.px(6, 37, mos[3])

    # Stepped Pyramidal Granite Pillar Cap (x=1..20, y=3..11)
    c.rect(5, 3, 16, 5, ink[0])       # upper finial block
    c.rect(6, 4, 14, 5, stn[5])
    c.px(15, 4, stn[2])
    c.rect(1, 5, 20, 11, ink[0])      # overhanging 3/4 cornice cap
    c.rect(2, 6, 17, 8, stn[4])       # 3/4 top plane of cap
    c.hline(2, 16, 6, stn[6])         # bright moonlit top-left edge
    c.vline(2, 6, 8, stn[5])
    c.rect(17, 6, 19, 9, stn[2])      # right sloped side of cap
    c.hline(2, 17, 9, stn[3])         # front cornice band
    c.hline(2, 19, 10, stn[1])        # under-eave drip lip
    # Chipped missing corner & moss tuft on pillar cap
    c.px(19, 5, None)
    c.px(18, 6, ink[0])
    c.px(4, 8, mos[3])
    c.px(5, 8, mos[2])

    # --- Heavy Rusted Iron Hinge Brackets Anchored into Pillar Right Side (y=16..18 & y=33..35) ---
    for hy in (16, 33):
        c.rect(16, hy, 20, hy + 2, ink[0])
        c.hline(17, 19, hy + 1, cha[4])
        c.px(19, hy, stl[4])          # hinge pin

    # --- Bent & Corroded Wrought-Iron Gate Leaf Swung Slightly Forward-Right (x=19..45, y=8..44) ---
    # Slight 3/4 diagonal drop (+2px from left hinge x=19 to right latch stile x=43)
    def gy(x: int, base_y: int) -> int:
        return base_y + int(round((x - 19) * 2.0 / 24.0))

    # Horizontal wrought-iron gate rails: bottom rail (base 39), mid lock rail (base 25), arched top rail (base 15->12)
    for x in range(19, 44):
        # Bottom double rail
        yb = gy(x, 39)
        c.px(x, yb - 1, ink[0])
        c.px(x, yb, cha[4] if (x % 3 == 0) else stl[3])
        c.px(x, yb + 1, kur[1])
        c.px(x, yb + 2, ink[0])

        # Middle rail (with rusted decorative scrollwork rings between pickets)
        ym = gy(x, 25)
        c.px(x, ym - 1, ink[0])
        c.px(x, ym, stl[4] if (x % 4 == 1) else cha[3])
        c.px(x, ym + 1, ink[0])

        # Sweeping arched upper iron rail (rises gently toward right Latch end like half of a double gate!)
        arch_lift = int(round(3.5 * ((x - 19) / 24.0) ** 0.8))
        yt = gy(x, 16 - arch_lift)
        c.px(x, yt - 1, ink[0])
        c.px(x, yt, stl[4] if (x % 3 != 0) else aka[4])
        c.px(x, yt + 1, kur[1])
        c.px(x, yt + 2, ink[0])

    # Vertical Wrought-Iron Picket Bars & Bent Spear Finials (x = 20, 24, 28, 33, 38, 42)
    # Note: picket at x=33 is violently bent/bowed to the right creating a forced breach gap between 28 and 34!
    pickets = [
        (20, 11, "straight"),
        (24, 10, "straight"),
        (28, 9, "snapped_tip"),
        (33, 9, "bent_breach"),
        (38, 8, "crooked_tip"),
        (42, 8, "latch_stile"),
    ]

    for px0, y_spear, mode in pickets:
        y_bot = gy(px0, 41)
        for y in range(y_spear + 2, y_bot + 1):
            bx = px0
            if mode == "bent_breach" and 18 <= y <= 36:
                # Bowed iron bar pried sideways by 2px!
                bx = px0 + (2 if 22 <= y <= 32 else 1)
            c.px(bx - 1, y, ink[0])
            c.px(bx + 1, y, ink[0])
            rust = ((y + px0) % 4 == 0)
            if mode == "latch_stile":
                c.px(bx, y, stl[3] if not rust else cha[4])
                c.px(bx + 1, y, kur[1])
                c.px(bx + 2, y, ink[0])
            else:
                c.px(bx, y, cha[4] if rust else (stl[4] if y < 18 else kur[2]))

        # Wrought-iron fleur-de-lis spear finials at top of pickets
        if mode == "snapped_tip":
            # Broken jagged iron stub
            c.px(px0, y_spear + 2, stl[5])
            c.px(px0, y_spear + 1, ink[0])
        elif mode == "crooked_tip":
            # Bent-over spear tip leaning right
            c.rect(px0 - 1, y_spear, px0 + 2, y_spear + 2, ink[0])
            c.px(px0 + 1, y_spear, stl[5])
            c.px(px0, y_spear + 1, cha[4])
        else:
            # Classic pointed Gothic spearhead finial
            c.px(px0, y_spear - 1, ink[0])
            c.rect(px0 - 1, y_spear, px0 + 1, y_spear + 2, ink[0])
            c.px(px0, y_spear, stl[5])
            c.px(px0, y_spear + 1, cha[4])
            c.px(px0 - 1, y_spear + 1, stl[3])

    # Lower decorative dog-bars (short iron spikes between main pickets, y=32..40)
    for dx in (22, 26, 36, 40):
        yd0 = gy(dx, 32)
        yd1 = gy(dx, 39)
        for y in range(yd0, yd1):
            if c.get_alpha(dx, y) == 0:
                c.px(dx, y, ink[0])
        c.vline(dx, yd0 + 1, yd1 - 1, kur[1])
        c.px(dx, yd0 + 1, cha[3])

    # --- Broken Dangling Iron Chain & Rusted Padlock Hanging off Right Gate Stile (x=41..46, y=25..35) ---
    chain_pts = [(43, 26), (44, 27), (45, 29), (45, 31), (44, 33)]
    for cx_p, cy_p in chain_pts:
        c.rect(cx_p - 1, cy_p - 1, cx_p + 1, cy_p + 1, ink[0])
    for idx_p, (cx_p, cy_p) in enumerate(chain_pts):
        c.px(cx_p, cy_p, stl[4] if idx_p % 2 == 0 else cha[4])
    # Heavy rusted padlock hanging at bottom of chain (x=43..45, y=33..36)
    c.rect(42, 33, 46, 36, ink[0])
    c.rect(43, 34, 45, 35, cha[5])
    c.px(44, 35, aka[3])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-cem-dirt — 48x32px (3x2, Class C, decal)
# 파헤쳐진 무덤 흙더미·녹슨 삽(바닥) — Walkable freshly disturbed dark
# graveyard soil mound with scattered withered petals.
# ---------------------------------------------------------------------------
def make_cem_dirt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    soi = R["soil"]
    ear = R["earth"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    stw = R["straw"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    mos = R["moss"]
    stn = R["stone"]

    # Class C flat walkable ground decal — irregular organic clod silhouette, NO protruding drop-shadow box!
    blobs = [
        (16.0, 16.5, 11.5, 8.2),
        (29.0, 15.5, 12.5, 9.0),
        (23.0, 21.0, 13.0, 6.8),
        (37.5, 18.5, 6.5, 5.2),
        (9.0, 19.5, 5.5, 4.2),
    ]

    for y in range(3, 29):
        for x in range(2, 46):
            val = 0.0
            for bx, by, brx, bry in blobs:
                dx = (x - bx) / brx
                dy = (y - by) / bry
                d2 = dx * dx + dy * dy
                if d2 < 1.35:
                    val = max(val, 1.0 - d2)
            # Deterministic pixel-clod edge jitter for natural crumbled dirt contour
            jit = (((x * 29 + y * 43) ^ (x * 11)) % 17) / 68.0
            if val + jit >= 0.22:
                # Left-center shallow dug-out scrape hollow (x=10..22, y=13..21) vs right mounded loose clods (x=24..39)
                in_hollow = ((x - 16.0) / 6.2) ** 2 + ((y - 17.0) / 4.2) ** 2 <= 1.0
                in_crest = ((x - 30.0) / 7.5) ** 2 + ((y - 13.5) / 4.8) ** 2 <= 1.0
                grain = (x * 19 + y * 31) % 11

                if val + jit < 0.33:
                    # Dark damp earth outer edge ring (grounded flat decal outline)
                    col = soi[0] if (x + y) % 2 == 0 else dwd[1]
                elif in_hollow:
                    col = dwd[0] if grain < 4 else (soi[0] if grain < 9 else soi[1])
                elif in_crest:
                    col = soi[3] if grain < 3 else (soi[2] if grain < 8 else ear[2])
                else:
                    col = soi[1] if grain < 5 else (soi[2] if grain < 9 else soi[0])
                c.px(x, y, col)

    # Scattered individual dirt clods & pebbles just outside main soil apron for organic breakup
    clods = [
        (4, 15, soi[0]), (5, 15, soi[1]), (6, 25, soi[0]), (12, 27, soi[1]),
        (35, 6, soi[0]), (36, 6, soi[2]), (43, 14, soi[0]), (42, 24, soi[1]),
        (44, 20, soi[0]), (19, 6, soi[1]), (20, 6, soi[0]),
    ]
    for cx_d, cy_d, ccol in clods:
        c.px(cx_d, cy_d, ccol)

    # Exposed tangled pale tree roots & small white grave pebbles inside dug hollow
    c.line(13, 15, 17, 17, stw[2])
    c.px(15, 16, stw[3])
    c.px(18, 19, stn[4])              # unearthed pale pebble
    c.px(26, 21, stn[3])
    c.px(33, 19, mos[2])              # overturned moss clump
    c.px(34, 19, mos[1])

    # --- Discarded Rusted Graveyard Shovel Lying Flat Across Soil (녹슨 삽, x=8..39, y=9..23) ---
    # Wooden D-grip handle at lower-left (x=8..14, y=18..23)
    c.line(8, 19, 10, 23, dwd[0])
    c.line(9, 18, 11, 22, wod[4])     # D-grip end crossbar
    c.line(9, 19, 13, 18, wod[3])     # upper D-fork
    c.line(11, 22, 14, 20, dwd[2])    # lower D-fork
    c.px(10, 20, soi[0])              # hollow inside D-handle

    # Diagonal weathered wooden shovel shaft (x=13..28, y=13..19)
    c.line(13, 19, 28, 14, dwd[0])    # lower edge shadow on dirt
    c.line(13, 18, 28, 13, ced[3])    # moonlit top of wooden shaft
    c.line(14, 18, 27, 14, wod[3])    # mid shaft wood tone
    c.px(20, 16, soi[1])              # smudge of dirt across handle

    # Rusted Iron Socket Collar & Pointed Spade Blade Half-Buried in Clods (x=27..39, y=9..16)
    c.rect(27, 12, 29, 14, stl[2])    # iron socket collar
    c.px(28, 12, cha[4])
    # Pointed steel/rusted spade blade lying flat at slight angle
    blade_pts = [(29, 10), (36, 9), (39, 11), (37, 15), (30, 16)]
    c.polygon(blade_pts, dwd[0])
    blade_inner = [(30, 11), (36, 10), (38, 11), (36, 14), (30, 15)]
    c.polygon(blade_inner, stl[2])
    # Concave blade sheen & heavy orange-red rust flaking
    c.line(30, 11, 36, 10, stl[4])    # moonlit top steel edge
    c.px(32, 12, cha[4])
    c.px(33, 12, aka[3])
    c.px(34, 13, cha[3])
    c.px(31, 14, cha[2])
    # Clump of dark damp graveyard dirt partially burying the spade tip (x=35..39, y=11..15)
    c.rect(36, 12, 38, 14, soi[1])
    c.px(37, 11, soi[2])
    c.px(38, 13, soi[0])
    c.px(35, 14, soi[1])

    # --- Scattered Withered White/Yellow Chrysanthemum Petals & Faded Ritual Paper Specks ---
    petals = [
        (11, 13, crm[5]), (12, 13, crm[3]),
        (21, 11, wht := R["white"][5]), (22, 12, crm[4]),
        (24, 23, yel[4]), (25, 23, yel[3]),
        (31, 22, crm[5]), (32, 21, stw[4]),
        (39, 18, crm[4]), (16, 23, yel[3]),
        (26, 9, crm[4]), (23, 19, red[2]),   # torn crimson ritual talisman scrap in dirt
        (24, 19, yel[4]),
    ]
    for px_p, py_p, pcol in petals:
        c.px(px_p, py_p, pcol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-cem-mound", 4, 3, "Class B", make_cem_mound),
    ("oz-w01-cem-col", 3, 3, "Class A", make_cem_col),
    ("oz-w01-cem-alt", 4, 3, "Class A", make_cem_alt),
    ("oz-w01-cem-wrea", 2, 3, "Class A", make_cem_wrea),
    ("oz-w01-cem-cof", 3, 2, "Class A", make_cem_cof),
    ("oz-w01-cem-cros", 3, 4, "Class A", make_cem_cros),
    ("oz-w01-cem-pew", 3, 2, "Class A", make_cem_pew),
    ("oz-w01-cem-lamp", 1, 3, "Class A", make_cem_lamp),
    ("oz-w01-cem-gate", 3, 3, "Class A", make_cem_gate),
    ("oz-w01-cem-dirt", 3, 2, "Class C (decal)", make_cem_dirt),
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
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b07 Cemetery/Funeral/Chapel (4x QA + 1x | occult-zombie.json)",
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

        short_id = item_id.replace("oz-w01-", "")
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
