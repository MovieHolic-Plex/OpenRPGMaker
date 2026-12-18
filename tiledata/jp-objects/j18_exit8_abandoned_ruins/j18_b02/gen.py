#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b02
(지하보도 이상현상(Anomaly)·비상구·셔터 10종:
 지하보도 벽면 빨간 소화전·비상벨함, 녹색 피난 유도등, 이상현상(눈동자·왜곡) 지하보도 포스터벽,
 이상현상(어둠·붉은빛) 반쯤 열린 점검문, 지하보도 내려온 회색 방화 셔터,
 햇살 비치는 지상 'EXIT 8' 출구 계단, 무기질 지하보도 스테인리스 벤치,
 지하 점검통로 노출 배관과 녹색 화살표, 하얀 타일 위 번지는 불길한 검붉은 웅덩이,
 깨지고 떨어진 지하보도 흰 세라믹 타일)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def poly_fill(self, pts: list[tuple[float, float]], c: RGBA) -> None:
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.floor(xs[i] + 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


def fill_white_subway_tiles(
    c: PixelCanvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    tw: int = 6,
    th: int = 4,
    bright: bool = True,
) -> None:
    """Fill a clean fluorescent Japanese underground white ceramic subway tile wall."""
    wh = P["white"]
    cw = P["coolwhite"]
    base = wh[5] if bright else cw[4]
    hi = wh[6] if bright else wh[5]
    grout = cw[2] if bright else cw[1]
    alt = cw[4] if bright else cw[3]

    for y in range(y1, y2 + 1):
        ry = (y - y1) % th
        row_idx = (y - y1) // th
        x_shift = (tw // 2) if (row_idx % 2 == 1) else 0
        for x in range(x1, x2 + 1):
            rx = (x - x1 + x_shift) % tw
            if ry == 0 or rx == 0:
                c.px(x, y, grout)
            elif ry == 1 and rx == 1:
                c.px(x, y, hi)
            elif ((x // tw + row_idx) % 5 == 0) and ry >= 2:
                c.px(x, y, alt)
            else:
                c.px(x, y, base)


# ---------------------------------------------------------------------------
# 1. jp-j18-exit8-fire-alm (2x3 = 32x48, Class A)
# Bright crimson recessed Japanese subway corridor fire-hose cabinet
# with round red push-button alarm lamp.
# ---------------------------------------------------------------------------
def gen_exit8_fire_alm() -> None:
    c = PixelCanvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Bottom-right ground contact shadow
    c.rect(4, 45, 29, 46, pv[1])
    c.hline(3, 28, 45, kr[1])

    # --- CLASS A 6PX DEEP 3/4 WHITE-TILED CORRIDOR WALL TOP PLANE (x=2..29, y=2..7) ---
    c.rect(2, 2, 29, 7, cw[3])
    c.box(2, 2, 29, 7, cw[0])
    c.rect(3, 3, 28, 6, cw[4])
    c.hline(3, 28, 3, wh[5])
    for gx in (9, 16, 23):
        c.vline(gx, 3, 6, cw[2])
    # Recessed crimson cabinet top flange hint on top plane
    c.hline(7, 24, 6, st[4])
    c.hline(7, 24, 7, wh[6])
    # Crisp 1px front ceramic lintel edge (y=8) + 1px overhang shadow (y=9)
    c.hline(3, 28, 8, wh[6])
    c.hline(2, 29, 9, cw[0])

    # --- STERILE WHITE SUBWAY TILE WALL & SIDE JAMBS (x=2..29, y=10..44) ---
    fill_white_subway_tiles(c, 3, 10, 28, 41, tw=6, th=4, bright=True)
    c.vline(2, 8, 44, cw[0])
    c.vline(29, 8, 44, cw[0])
    # Clean grey terrazzo baseboard skirting at bottom (y=42..44)
    c.hline(3, 28, 42, st[4])
    c.hline(3, 28, 43, st[3])
    c.hline(2, 29, 44, st[1])

    # --- RECESSED BRIGHT CRIMSON SHOKASEN FIRE CABINET (x=6..25, y=10..42) ---
    # Outer recessed tile reveal & brushed stainless trim
    c.box(6, 10, 25, 42, st[1])
    c.vline(26, 11, 42, cw[2])  # subtle drop shadow on right tile reveal
    # Deep crimson steel cabinet body
    c.rect(7, 11, 24, 41, rd[3])
    c.hline(7, 24, 11, mp[1])   # 3/4 upper cabinet recess overhang shadow
    c.vline(7, 12, 41, rd[4])   # lit left crimson bezel
    c.vline(24, 12, 41, mp[2])  # shaded right crimson bezel
    c.hline(7, 24, 41, mp[1])

    # --- UPPER ALARM PANEL (y=12..25): GLOWING RED DOME LAMP & PUSH-BUTTON ---
    c.rect(8, 12, 23, 25, rd[2])
    c.box(8, 12, 23, 25, mp[1])
    c.hline(9, 22, 25, rd[4])   # divider bar top highlight

    # Subtle crimson lamp halo on upper steel panel
    c.rect(12, 12, 19, 17, rd[3])
    c.hline(13, 18, 12, rd[4])

    # Round protruding ruby-red alarm indicator lamp (Akairo hyojito, x=13..18, y=13..17)
    c.rect(13, 13, 18, 17, mp[1])
    c.rect(13, 13, 17, 16, rd[4])
    c.rect(14, 13, 17, 16, rd[5])
    c.rect(14, 14, 16, 15, og[5])
    c.px(15, 14, cr[6])         # intense glowing lamp core!
    c.px(18, 17, mp[0])         # dome shadow

    # Alarm bell speaker perforations on left (x=9..11, y=18..21)
    for sy in (18, 20):
        for sx in (9, 11):
            c.px(sx, sy, mp[0])
            c.px(sx, sy + 1, rd[3])

    # Round white-ringed emergency push-button transmitter (Hasshinki, x=13..18, y=18..22)
    c.rect(13, 18, 18, 22, wh[5])
    c.px(13, 18, rd[2])
    c.px(18, 18, rd[2])
    c.px(13, 22, mp[1])
    c.px(18, 22, mp[1])
    c.rect(14, 19, 17, 21, cw[3])
    c.rect(15, 19, 16, 20, rd[4])  # red central push button
    c.px(15, 19, og[5])

    # Small brass phone jack / keyhole on right (x=20..21, y=19..20)
    c.rect(20, 19, 21, 20, st[5])
    c.px(21, 20, st[2])

    # Crisp white pixel lettering "消火栓" across mid header (x=10..21, y=23..24)
    for lx in (10, 11, 13, 15, 16, 18, 20, 21):
        c.px(lx, 23, wh[6])
    for lx in (10, 13, 14, 16, 18, 19, 21):
        c.px(lx, 24, cw[4])

    # --- LOWER FIRE-HOSE COMPARTMENT DOOR (x=8..23, y=26..40) ---
    c.rect(8, 26, 23, 40, rd[3])
    c.hline(8, 22, 26, rd[4])
    c.vline(8, 26, 39, rd[4])
    c.vline(23, 26, 40, mp[1])
    c.hline(8, 23, 40, mp[1])

    # Frosted inspection glass window showing coiled white fire hose & brass nozzle (x=10..19, y=28..37)
    c.box(10, 28, 19, 37, mp[1])
    c.rect(11, 29, 18, 36, cw[2])
    # Coiled white canvas fire hose rings inside frosted glass
    c.box(12, 30, 17, 35, wh[5])
    c.box(13, 31, 16, 34, cw[4])
    c.rect(14, 32, 15, 33, cw[1])
    # Diagonal glass specular glint + brass hose nozzle tip
    c.line(11, 31, 14, 29, wh[6])
    c.vline(17, 33, 35, yl[4])
    c.px(17, 32, yl[5])

    # Brushed chrome vertical pull handle on right (x=21, y=31..35)
    c.vline(21, 31, 35, st[6])
    c.vline(22, 31, 35, mp[1])
    c.px(21, 31, wh[6])
    # Left steel door hinges
    for hy in (28, 38):
        c.vline(8, hy, hy + 1, st[4])

    c.save("jp-j18-exit8-fire-alm")


# ---------------------------------------------------------------------------
# 2. jp-j18-exit8-exit-grn (3x2 = 48x32, Class A)
# Glowing emerald-green Japanese running-man emergency exit lightbox sign
# mounted over a clean white corridor lintel.
# ---------------------------------------------------------------------------
def gen_exit8_exit_grn() -> None:
    c = PixelCanvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gr = P["green"]
    lw = P["lawn"]
    md = P["midori"]
    rd = P["red"]
    kr = P["kuro"]
    pv = P["pavement"]

    # --- CLASS A 6PX DEEP 3/4 CORRIDOR LINTEL BEAM TOP PLANE (x=2..45, y=2..7) ---
    c.rect(2, 2, 45, 7, cw[3])
    c.box(2, 2, 45, 7, cw[0])
    c.rect(3, 3, 44, 6, cw[4])
    c.hline(3, 44, 3, wh[5])
    for gx in range(9, 44, 7):
        c.vline(gx, 3, 6, cw[2])
    # Crisp 1px front ceramic lintel edge (y=8) + 1px ceiling shadow (y=9)
    c.hline(3, 44, 8, wh[6])
    c.hline(2, 45, 9, cw[1])

    # --- STERILE WHITE CORRIDOR LINTEL WALL & UNDER-LINTEL PASSAGEWAY SOFFIT (y=10..30) ---
    fill_white_subway_tiles(c, 3, 10, 44, 26, tw=7, th=4, bright=True)
    c.vline(2, 8, 29, cw[0])
    c.vline(45, 8, 29, cw[0])
    # Clean aluminum doorway lintel trim & recessed corridor opening soffit below (y=27..30)
    c.hline(3, 44, 27, st[5])
    c.hline(2, 45, 28, st[2])
    c.rect(4, 29, 43, 30, pv[1])
    c.hline(4, 43, 29, kr[1])

    # Soft emerald green ambient glow cast onto surrounding white corridor tiles
    for gx in range(8, 40):
        c.px(gx, 26, md[6])
    for gy in range(13, 25):
        c.px(7, gy, md[6])
        c.px(40, gy, md[5])

    # Drop shadow of projecting lightbox onto white tile wall (bottom-right)
    c.rect(10, 25, 40, 26, cw[1])
    c.vline(39, 12, 25, cw[1])
    c.vline(40, 13, 25, cw[2])

    # --- PROJECTING 3/4 ALUMINUM & WHITE EMERGENCY EXIT LIGHTBOX (x=8..38, y=7..24) ---
    # 5px deep 3/4 top housing plane of lightbox (x=8..38, y=7..11)
    c.rect(8, 7, 38, 11, st[4])
    c.box(8, 7, 38, 11, st[1])
    c.rect(9, 8, 37, 10, st[5])
    c.hline(9, 37, 8, st[6])
    # Mounting bracket bolts on top housing
    c.rect(13, 7, 15, 8, st[3])
    c.rect(31, 7, 33, 8, st[3])
    # Crisp 1px front lightbox bezel edge (y=12)
    c.hline(8, 38, 12, wh[6])
    c.px(8, 12, st[2])
    c.px(38, 12, st[2])

    # Front lightbox steel frame (x=8..38, y=13..24)
    c.rect(8, 13, 38, 24, st[5])
    c.box(8, 13, 38, 24, st[1])
    c.hline(9, 37, 24, st[2])
    # Tiny inspection switch & red charge LED on bottom frame
    c.px(34, 24, wh[6])
    c.px(36, 24, rd[4])

    # --- GLOWING EMERALD-GREEN JIS RUNNING-MAN PICTORIAL SIGN FACE (x=10..36, y=14..23) ---
    c.rect(10, 14, 36, 23, gr[3])
    c.box(10, 14, 36, 23, gr[2])
    # Luminous inner backlit emerald gradient
    c.rect(11, 15, 35, 22, gr[4])
    c.hline(12, 34, 15, gr[5])

    # 1. Left Bold White Directional Arrow '←' (x=12..16, y=17..20)
    c.hline(12, 16, 18, wh[6])
    c.hline(12, 16, 19, wh[6])
    c.px(13, 17, wh[6])
    c.px(14, 16, wh[6])
    c.px(13, 20, wh[6])
    c.px(14, 21, wh[6])

    # 2. Center White Open Emergency Doorway Pictogram + Running-Man Silhouette (x=18..28, y=15..22)
    # Bright white open doorway rectangle (x=18..22, y=15..22)
    c.rect(18, 15, 22, 22, wh[6])
    # Running-man head & forward-leaning torso striding left into white doorway!
    c.rect(23, 15, 24, 16, wh[6])   # head
    c.px(21, 17, gr[3])             # leading arm reaching into white doorway
    c.px(22, 17, gr[3])
    c.rect(23, 17, 25, 19, wh[6])   # torso
    c.hline(25, 27, 17, wh[6])      # trailing bent arm
    c.px(27, 18, wh[6])
    # Striding legs: front leg entering white doorway, rear leg kicking back
    c.px(21, 20, gr[3])
    c.px(22, 19, gr[3])
    c.px(23, 20, wh[6])
    c.px(22, 21, gr[3])
    c.hline(25, 27, 20, wh[6])      # back leg knee
    c.px(28, 21, wh[6])             # back foot

    # 3. Right Crisp Vertical White Label "非常口 / EXIT" (x=31..34, y=15..22)
    c.vline(31, 16, 21, gr[2])      # subtle pictogram divider line
    for ry in (15, 17, 19, 21):
        c.hline(33, 34, ry, wh[6])
    c.px(33, 16, gr[5])
    c.px(34, 18, wh[6])
    c.px(33, 20, wh[6])

    c.save("jp-j18-exit8-exit-grn")


# ---------------------------------------------------------------------------
# 3. jp-j18-exit8-anom-pst (3x3 = 48x48, Class A)
# Uncanny liminal Japanese subway corridor poster wall where bold graphic
# patterns and stark eyes subtly distort in eerie contrast.
# ---------------------------------------------------------------------------
def gen_exit8_anom_pst() -> None:
    c = PixelCanvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    nv = P["navy"]
    gl = P["glass"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(4, 45, 45, 46, pv[1])
    c.hline(3, 44, 45, kr[1])

    # --- CLASS A 6PX DEEP 3/4 WHITE-TILED CORRIDOR WALL TOP PLANE (x=2..45, y=2..7) ---
    c.rect(2, 2, 45, 7, cw[3])
    c.box(2, 2, 45, 7, cw[0])
    c.rect(3, 3, 44, 6, cw[4])
    c.hline(3, 44, 3, wh[5])
    for gx in range(9, 44, 7):
        c.vline(gx, 3, 6, cw[2])
    # Crisp 1px front ceramic lintel edge (y=8) + 1px overhang shadow (y=9)
    c.hline(3, 44, 8, wh[6])
    c.hline(2, 45, 9, cw[0])

    # --- STERILE WHITE SUBWAY CERAMIC TILE WALL (x=2..45, y=10..44) ---
    fill_white_subway_tiles(c, 3, 10, 44, 41, tw=7, th=4, bright=True)
    c.vline(2, 8, 44, cw[0])
    c.vline(45, 8, 44, cw[0])
    # Clean grey corridor skirting baseboard (y=42..44)
    c.hline(3, 44, 42, st[4])
    c.hline(3, 44, 43, st[3])
    c.hline(2, 45, 44, st[1])

    # --- POSTER 1 (LEFT, x=6..22, y=12..37): UNCANNY STARING EYES & WARPED OP-ART ---
    # Drop shadow on white tile wall
    c.vline(23, 13, 38, cw[1])
    c.hline(7, 23, 38, cw[1])
    # 2px projecting aluminum snap-frame with 3/4 top edge
    c.hline(6, 22, 12, st[6])
    c.box(6, 13, 22, 37, st[2])
    c.vline(6, 13, 37, st[4])

    # Poster 1 background: high-contrast yellow & dark ink graphic layout
    c.rect(7, 14, 21, 36, yl[4])
    c.rect(7, 14, 21, 17, kr[0])
    # Bold red/white anomaly header bars
    c.hline(8, 14, 15, yl[5])
    c.hline(16, 20, 15, rd[4])
    c.hline(8, 12, 16, wh[6])

    # Dark uncanny horizontal visor band holding TWO STARK WIDE-OPEN EYES (y=19..26)
    c.rect(7, 19, 21, 26, kr[0])
    # Left stark eye (x=8..13, y=21..24)
    c.hline(9, 12, 21, wh[6])
    c.hline(8, 13, 22, wh[6])
    c.hline(8, 13, 23, cw[4])
    c.hline(9, 12, 24, cw[3])
    c.rect(10, 22, 11, 23, kr[0])   # dilated dark pupil staring straight ahead
    c.px(10, 22, rd[4])             # uncanny red pinpoint glint
    # Right stark eye (x=15..20, y=20..24 — asymmetrically 1px wider/warped!)
    c.hline(16, 19, 20, wh[6])
    c.hline(15, 20, 21, wh[6])
    c.hline(15, 20, 22, wh[6])
    c.hline(15, 20, 23, cw[4])
    c.hline(16, 19, 24, cw[3])
    c.rect(17, 21, 18, 23, kr[0])   # warped vertical pupil!
    c.px(17, 21, rd[4])

    # Lower poster: op-art black/red/yellow stripes melting & distorting downward (y=27..36)
    for px_col in range(7, 22):
        wave = int(round(math.sin((px_col - 7) * 0.9) * 1.6))
        for py in range(27, 37):
            if (py + wave) % 3 == 0:
                c.px(px_col, py, kr[0])
            elif (px_col in (10, 11, 17, 18)) and py >= 28:
                c.px(px_col, py, rd[3])
            else:
                c.px(px_col, py, yl[4] if py < 33 else yl[3])

    # Uncanny dark crimson-ink anomaly drip bleeding past the bottom aluminum frame onto white tile!
    c.vline(11, 37, 39, mp[1])
    c.px(11, 40, rd[2])
    c.vline(18, 37, 38, kr[0])

    # --- POSTER 2 (RIGHT, x=26..42, y=12..37): LIMINAL DISTORTED MONOCHROME/CYAN EYE AD ---
    c.vline(43, 13, 38, cw[1])
    c.hline(27, 43, 38, cw[1])
    c.hline(26, 42, 12, st[6])
    c.box(26, 13, 42, 37, st[2])
    c.vline(26, 13, 37, st[4])

    # Clean museum/clinic cyan-white subway poster warped into repeating liminal eye motif
    c.rect(27, 14, 41, 36, cw[5])
    c.rect(27, 14, 41, 24, nv[1])
    # Giant stark cyclopean graphic eye floating inside the dark navy square (x=29..39, y=16..22)
    c.ellipse_fill(34.0, 19.0, 4.6, 2.6, wh[6])
    c.ellipse_fill(34.0, 19.0, 2.2, 2.1, gl[2])
    c.rect(33, 18, 35, 20, kr[0])
    c.px(33, 18, wh[6])             # stark cold catchlight
    c.px(34, 19, rd[4])             # tiny crimson anomaly core

    # Glitch-shifted staggered graphic bars & distorted repeating mini-eyes below (y=25..36)
    c.hline(28, 37, 26, nv[2])
    c.hline(30, 40, 28, kr[1])      # anomalously shifted right!
    c.hline(27, 35, 30, gl[3])      # shifted left!
    # Three uncanny tiny watching eyes embedded in the lower typography block (y=32..35)
    for ex in (29, 34, 39):
        c.rect(ex - 1, 32, ex + 1, 34, kr[0])
        c.hline(ex - 1, ex + 1, 33, wh[6])
        c.px(ex, 33, kr[0])
    c.hline(28, 40, 35, cw[3])

    c.save("jp-j18-exit8-anom-pst")


# ---------------------------------------------------------------------------
# 4. jp-j18-exit8-anom-dr (3x3 = 48x48, Class A)
# Eerie cracked-open grey subway corridor maintenance steel door revealing
# pitch-black void and faint red glow inside.
# ---------------------------------------------------------------------------
def gen_exit8_anom_dr() -> None:
    c = PixelCanvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]
    mp = P["maple"]
    rd = P["red"]
    ak = P["aka"]
    pv = P["pavement"]

    # Ground contact shadow + angled shadow under swung-ajar steel door
    c.rect(4, 44, 45, 46, pv[1])
    c.hline(4, 44, 44, kr[1])
    c.poly_fill([(12, 43), (29, 45), (29, 46), (12, 45)], kr[0])

    # --- CLASS A 6PX DEEP 3/4 WHITE-TILED CORRIDOR WALL TOP PLANE (x=3..44, y=2..7) ---
    c.rect(3, 2, 44, 7, cw[3])
    c.box(3, 2, 44, 7, cw[0])
    c.rect(4, 3, 43, 6, cw[4])
    c.hline(4, 43, 3, wh[5])
    for gx in (10, 17, 24, 31, 38):
        c.vline(gx, 3, 6, cw[2])
    # Crisp 1px front ceramic lintel edge (y=8) + 1px overhang shadow (y=9)
    c.hline(4, 43, 8, wh[6])
    c.hline(3, 44, 9, cw[0])

    # --- FLANKING STERILE WHITE SUBWAY TILE CORRIDOR WALLS (x=3..10 and x=37..44, y=10..43) ---
    fill_white_subway_tiles(c, 4, 10, 10, 41, tw=6, th=4, bright=True)
    fill_white_subway_tiles(c, 37, 10, 43, 41, tw=6, th=4, bright=True)
    c.vline(3, 8, 43, cw[0])
    c.vline(44, 8, 43, cw[0])
    # Grey corridor skirting baseboard on left & right walls
    for bx1, bx2 in ((4, 10), (37, 43)):
        c.hline(bx1, bx2, 42, st[4])
        c.hline(bx1, bx2, 43, st[2])

    # --- FLUSH BRUSHED-STEEL MAINTENANCE DOOR FRAME (x=11..36, y=10..43) ---
    c.box(11, 10, 36, 43, st[1])
    c.hline(12, 35, 10, st[4])
    c.vline(11, 10, 43, st[3])
    c.vline(36, 10, 43, st[2])
    # Threshold sill (y=42..43)
    c.hline(12, 35, 42, st[3])
    c.hline(12, 35, 43, st[1])

    # --- PITCH-BLACK VOID & EERIE FAINT RED GLOW INSIDE CRACKED GAP (x=28..35, y=11..41) ---
    c.rect(13, 11, 35, 41, kr[0])
    # Deep abyssal interior void (x=29..35, y=11..41)
    c.rect(29, 11, 35, 41, kr[0])
    c.vline(35, 12, 41, ik[0])
    # Faint uncanny crimson-red glow emanating from deep inside the cracked void (y=21..39)
    c.rect(31, 22, 34, 38, mp[0])
    c.rect(31, 25, 34, 35, mp[1])
    c.rect(32, 27, 33, 33, mp[2])
    c.vline(32, 28, 31, rd[2])
    c.px(32, 29, rd[3])             # eerie glowing crimson core deep in the darkness!
    c.px(32, 30, rd[4])
    # Faint red light bleeding onto inner right steel door jamb & threshold!
    c.vline(35, 25, 36, mp[2])
    c.vline(36, 27, 34, ak[2])
    c.hline(30, 35, 42, mp[2])
    c.hline(31, 34, 43, mp[1])

    # --- CRACKED-OPEN GREY STEEL MAINTENANCE DOOR LEAF (x=12..29, y=11..44) ---
    # Swung slightly forward on left hinges (x=12) so right open edge (x=28..29) projects 1px lower!
    # Visible 1px 3/4 top edge thickness of swung steel door leaf
    c.hline(12, 28, 11, st[5])
    c.px(29, 12, st[6])
    # Main matte grey steel door panel
    for dx in range(13, 29):
        y_off = 1 if dx >= 21 else 0
        c.vline(dx, 12 + y_off, 42 + y_off, st[3] if dx < 26 else st[4])
    # Crisp door perimeter & lit thickness edge at x=29 facing the corridor light
    c.vline(12, 11, 42, st[1])
    c.vline(28, 12, 43, st[4])
    c.vline(29, 12, 43, st[2])      # 2px steel door thickness edge!
    c.vline(29, 26, 34, mp[3])      # eerie red reflection catching inner rim of door edge!
    c.hline(13, 20, 42, st[1])
    c.hline(21, 29, 43, st[1])

    # Three heavy steel hinges along left jamb (x=12..13)
    for hy in (15, 26, 37):
        c.rect(12, hy, 13, hy + 2, st[2])
        c.px(13, hy, st[5])

    # Small technical maintenance plate ("関係者以外立入禁止", x=17..24, y=16..18)
    c.rect(17, 16, 24, 18, wh[5])
    c.hline(18, 23, 17, rd[3])

    # Tiny round security peephole at eye level (x=21, y=21) glowing faintly crimson from behind!
    c.rect(20, 20, 22, 22, st[1])
    c.px(21, 21, rd[3])

    # Brushed-silver cylindrical doorknob & keyhole near open right edge (x=25..27, y=27..29)
    c.rect(25, 27, 27, 29, st[2])
    c.rect(25, 27, 26, 28, st[6])
    c.px(25, 27, wh[6])
    c.px(26, 31, kr[0])             # cylinder keyhole

    # Lower recessed steel ventilation louvers (x=16..25, y=35..39) leaking faint red light
    for ly in (35, 37, 39):
        c.hline(16, 25, ly, kr[0])
        c.hline(16, 25, ly + 1, st[4])
    c.px(23, 35, mp[2])
    c.px(24, 37, mp[2])

    c.save("jp-j18-exit8-anom-dr")


# ---------------------------------------------------------------------------
# 5. jp-j18-exit8-shutter (4x3 = 64x48, Class A)
# Heavy lowered grey corrugated-steel Japanese subway passageway fire shutter
# gate with yellow hazard bottom bar.
# ---------------------------------------------------------------------------
def gen_exit8_shutter() -> None:
    c = PixelCanvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ib = P["ibushi"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow across passageway threshold
    c.rect(3, 45, 61, 46, pv[1])
    c.hline(3, 60, 45, kr[0])

    # --- CLASS A 6PX DEEP 3/4 CORRIDOR LINTEL & SHUTTER PELMET BOX TOP (x=2..61, y=2..7) ---
    c.rect(2, 2, 61, 7, cw[3])
    c.box(2, 2, 61, 7, cw[0])
    c.rect(3, 3, 60, 6, cw[4])
    c.hline(3, 60, 3, wh[5])
    # Projecting overhead brushed-steel roller-shutter housing box top plane (x=6..57, y=3..7)
    c.rect(6, 3, 57, 7, st[4])
    c.box(6, 3, 57, 7, st[1])
    c.rect(7, 4, 56, 6, st[5])
    c.hline(7, 56, 4, st[6])
    for sx in (19, 32, 45):
        c.vline(sx, 4, 6, st[3])
    # Crisp 1px front pelmet lip (y=8)
    c.hline(2, 5, 8, wh[6])
    c.hline(58, 61, 8, wh[6])
    c.hline(6, 57, 8, wh[6])

    # Front vertical fascia of overhead fire-shutter roller housing (x=6..57, y=9..12)
    c.rect(6, 9, 57, 12, st[3])
    c.vline(6, 8, 12, st[1])
    c.vline(57, 8, 12, st[1])
    c.hline(7, 56, 9, st[4])
    c.hline(6, 57, 12, st[1])
    # Green fire-shutter safety badge & glowing red closed-indicator LED on pelmet box
    c.rect(45, 10, 51, 11, gr[3])
    c.hline(46, 50, 10, wh[6])
    c.rect(53, 10, 54, 11, rd[4])
    c.px(53, 10, yl[5])
    # Deep 1px overhang shadow beneath shutter pelmet hood (y=13)
    c.hline(8, 55, 13, kr[0])

    # --- FLANKING WHITE-TILED SUBWAY WALL PILLARS & HEAVY STEEL GUIDE RAILS (y=9..44) ---
    fill_white_subway_tiles(c, 3, 9, 5, 43, tw=4, th=4, bright=True)
    fill_white_subway_tiles(c, 58, 9, 60, 43, tw=4, th=4, bright=True)
    c.vline(2, 8, 44, cw[0])
    c.vline(61, 8, 44, cw[0])
    c.hline(2, 5, 44, st[1])
    c.hline(58, 61, 44, st[1])

    # Heavy vertical steel U-channel shutter guide tracks (x=6..7 and x=56..57, y=13..44)
    c.vline(6, 13, 44, st[4])
    c.vline(7, 13, 44, st[1])
    c.vline(56, 13, 44, st[1])
    c.vline(57, 13, 44, st[3])

    # --- LOWERED CORRUGATED-STEEL FIRE SHUTTER SLAT CURTAIN (x=8..55, y=14..40) ---
    for y in range(14, 41):
        slat_phase = (y - 14) % 3
        for x in range(8, 56):
            # Subtle fluorescent corridor specular sheen centered around x=16..28
            in_sheen = 14 <= x <= 30
            if slat_phase == 0:
                col = st[5] if in_sheen else st[4]
            elif slat_phase == 1:
                col = st[4] if in_sheen else st[3]
            else:
                col = st[1] if not in_sheen else st[2]
            c.px(x, y, col)

    # Vertical recessed shadow along left/right guide channels & center structural seam
    c.vline(8, 14, 40, st[1])
    c.vline(55, 14, 40, st[1])
    for sy in range(14, 41, 3):
        c.px(31, sy + 2, ib[1])
        c.px(32, sy, st[5])

    # Official red-bordered Japanese fire-shutter warning plaque ("防火シャッター・閉鎖中", x=25..38, y=21..25)
    c.rect(25, 21, 38, 25, wh[5])
    c.box(25, 21, 38, 25, rd[3])
    c.hline(27, 36, 22, rd[4])
    for wx in (27, 29, 31, 32, 34, 36):
        c.px(wx, 23, kr[1])

    # Twin recessed steel manual lift handles near lower third (x=17..21 and x=42..46, y=33..35)
    for hx in (17, 42):
        c.rect(hx, 33, hx + 4, 35, st[1])
        c.hline(hx, hx + 4, 33, st[2])
        c.hline(hx + 1, hx + 3, 34, kr[0])
        c.hline(hx, hx + 4, 35, st[5])

    # --- BOLD YELLOW-AND-DARK DIAGONAL HAZARD BOTTOM BUMPER BAR (x=8..55, y=41..44) ---
    c.hline(8, 55, 41, st[1])
    for y in range(42, 44):
        for x in range(8, 56):
            stripe = ((x - 8) + (y - 42)) % 6
            if stripe < 3:
                c.px(x, y, yl[5] if y == 42 else yl[4])
            else:
                c.px(x, y, kr[1] if y == 42 else kr[0])
    # Rubber bottom floor seal gasket (y=44)
    c.hline(8, 55, 44, kr[0])

    c.save("jp-j18-exit8-shutter")


# ---------------------------------------------------------------------------
# 6. jp-j18-exit8-stair-up (4x3 = 64x48, Class A)
# Bright sunlit white-tiled Japanese underground exit staircase ascending
# toward warm daylight beneath a yellow '8' exit header.
# ---------------------------------------------------------------------------
def gen_exit8_stair_up() -> None:
    c = PixelCanvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["steel"]
    cn = P["concrete"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow along bottom portal base
    c.rect(3, 46, 61, 47, pv[2])
    c.hline(3, 11, 45, cw[0])
    c.hline(52, 60, 45, cw[0])

    # --- CLASS A 6PX DEEP 3/4 WHITE-TILED PORTAL TOP PLANE (x=2..61, y=2..7) ---
    c.rect(2, 2, 61, 7, cw[3])
    c.box(2, 2, 61, 7, cw[0])
    c.rect(3, 3, 60, 6, cw[4])
    c.hline(3, 60, 3, wh[5])
    for gx in range(9, 59, 8):
        c.vline(gx, 3, 6, cw[2])
    c.hline(3, 60, 8, wh[6])

    # --- FLANKING STERILE WHITE-TILED CORRIDOR PORTAL PILLARS (x=2..11 and x=52..61, y=9..45) ---
    fill_white_subway_tiles(c, 3, 9, 10, 42, tw=5, th=4, bright=True)
    fill_white_subway_tiles(c, 53, 9, 60, 42, tw=5, th=4, bright=True)
    c.vline(2, 8, 45, cw[0])
    c.vline(11, 16, 45, cw[1])
    c.vline(52, 16, 45, cw[1])
    c.vline(61, 8, 45, cw[0])
    # Baseboard trim on portal pillars
    for bx1, bx2 in ((3, 10), (53, 60)):
        c.hline(bx1, bx2, 43, st[4])
        c.hline(bx1, bx2, 44, st[2])

    # --- ICONIC BRIGHT-YELLOW '↑ 8 出口' EXIT HEADER SIGN (x=11..52, y=7..16) ---
    # Projecting 3px 3/4 lightbox top bevel (y=7..9)
    c.rect(11, 7, 52, 9, st[4])
    c.box(11, 7, 52, 9, st[1])
    c.hline(12, 51, 8, st[6])
    # Glowing bright-yellow Exit-8 sign board (x=11..52, y=10..16)
    c.rect(11, 10, 52, 16, yl[4])
    c.box(11, 10, 52, 16, kr[0])
    c.hline(12, 51, 11, yl[5])
    # Crisp upward-right stair arrow '↗' on left of yellow sign (x=16..20, y=11..15)
    c.hline(17, 20, 11, kr[0])
    c.vline(20, 11, 14, kr[0])
    c.line(16, 15, 20, 11, kr[0])
    c.line(16, 14, 19, 11, kr[0])
    # Bold iconic black numeral '8' in center-left (x=24..28, y=11..15)
    c.hline(25, 27, 11, kr[0])
    c.px(24, 12, kr[0])
    c.px(28, 12, kr[0])
    c.hline(25, 27, 13, kr[0])
    c.px(24, 14, kr[0])
    c.px(28, 14, kr[0])
    c.hline(25, 27, 15, kr[0])
    # Crisp dark pixel characters "出口 / EXIT" on right (x=32..46, y=11..15)
    # '出'
    c.vline(34, 11, 15, kr[0])
    c.hline(32, 36, 13, kr[0])
    c.hline(32, 36, 15, kr[0])
    c.px(32, 12, kr[0])
    c.px(36, 12, kr[0])
    c.px(32, 14, kr[0])
    c.px(36, 14, kr[0])
    # '口'
    c.box(39, 11, 43, 15, kr[0])
    c.rect(40, 12, 42, 14, yl[5])
    # Small 'EXIT' sub-bars
    c.hline(45, 48, 12, kr[1])
    c.hline(45, 48, 14, kr[1])

    # --- RADIANT WARM DAYLIGHT PORTAL AT TOP OF STAIRWELL (x=12..51, y=17..24) ---
    # Inner stairwell tiled side walls receding in perspective & washed in golden sunlight!
    c.rect(12, 17, 51, 24, cr[6])
    c.rect(16, 17, 47, 22, wh[6])
    # Warm golden sunbeams pouring diagonally from upper-left daylight opening
    for sy in range(17, 25):
        for sx in range(12, 52):
            if sx < 15 or sx > 48:
                # Inner stairwell white tile walls bathed in warm sun
                c.px(sx, sy, cr[5] if (sy % 3 != 0) else cr[4])
            elif (sx - sy) in (4, 5, 14, 15, 24):
                c.px(sx, sy, yl[5])
            elif sy <= 19:
                c.px(sx, sy, wh[6])
            else:
                c.px(sx, sy, cr[6])
    # Subtle 1px soffit shadow right under the yellow '8' sign
    c.hline(12, 51, 17, cr[3])

    # --- ASCENDING SUNLIT WHITE/CREAM SUBWAY EXIT STAIRCASE (x=12..51, y=23..45) ---
    # 8 ascending steps (each 3px tall: 1px bright tread + 1px yellow anti-slip nosing + 1px shaded riser)
    steps = [
        (23, wh[6], yl[5], cr[4]),
        (26, wh[6], yl[5], cr[4]),
        (29, cr[6], yl[5], cr[3]),
        (32, cr[6], yl[4], kn[3]),
        (35, wh[5], yl[4], cw[3]),
        (38, wh[5], yl[4], cw[2]),
        (41, cw[5], yl[4], cw[2]),
        (44, cw[4], yl[3], cw[1]),
    ]
    for idx, (sy, tread_col, nose_col, riser_col) in enumerate(steps):
        # Slight perspective narrowing of inner side curbs at higher steps
        inset = max(0, (7 - idx) // 3)
        lx = 12 + inset
        rx = 51 - inset
        # Inner tiled stairwell wall strips outside higher steps
        if inset > 0:
            c.rect(12, sy, lx - 1, min(45, sy + 2), cr[5] if idx < 4 else wh[5])
            c.rect(rx + 1, sy, 51, min(45, sy + 2), cr[4] if idx < 4 else cw[4])
        # Horizontal step tread
        c.hline(lx, rx, sy, tread_col)
        # Warm diagonal sunbeam patch washing across left-center treads!
        if idx <= 5:
            sun_x1 = lx + 2 + idx
            sun_x2 = min(rx - 4, sun_x1 + 16 - idx)
            c.hline(sun_x1, sun_x2, sy, wh[6] if idx < 3 else cr[6])
        # Crisp 1px yellow tactile anti-slip step nosing
        if sy + 1 <= 45:
            c.hline(lx, rx, sy + 1, nose_col)
        # Vertical shaded step riser
        if sy + 2 <= 45:
            c.hline(lx, rx, sy + 2, riser_col)

    # --- BRUSHED STAINLESS-STEEL CENTER DIVIDER HANDRAIL & SIDE WALL HANDRAILS ---
    # Center twin-post stainless handrail ascending straight up the middle (x=31..32, y=19..45)
    for py in (22, 30, 38, 44):
        c.vline(31, py, min(45, py + 2), st[2])
        c.vline(32, py, min(45, py + 2), st[1])
    c.vline(31, 19, 43, wh[6])      # sunlit top rail catchlight!
    c.vline(32, 19, 43, st[4])
    c.hline(31, 32, 19, yl[5])      # warm sun glint at upper rail end
    # Left & right inclined stainless wall handrails
    c.line(12, 38, 15, 21, st[6])
    c.line(12, 39, 15, 22, st[2])
    c.line(51, 38, 48, 21, st[5])
    c.line(51, 39, 48, 22, st[2])

    c.save("jp-j18-exit8-stair-up")


# ---------------------------------------------------------------------------
# 7. jp-j18-exit8-bench-mt (4x2 = 64x32, Class B)
# Sterile curved brushed stainless-steel Japanese underground passage bench
# bolted over white ceramic tiles. NO people.
# ---------------------------------------------------------------------------
def gen_exit8_bench_mt() -> None:
    c = PixelCanvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]

    # --- LOW-CONTRAST STERILE WHITE CERAMIC FLOOR TILE PLINTH UNDER BENCH (x=3..60, y=18..29) ---
    # Kept strictly low-contrast (coolwhite[3..5] & white[5]) so the metallic bench silhouette pops!
    for y in range(19, 29):
        for x in range(4, 60):
            if (y - 19) % 5 == 0 or (x - 4) % 8 == 0:
                c.px(x, y, cw[3])
            else:
                c.px(x, y, wh[5] if ((x // 8 + y // 5) % 2 == 0) else cw[5])
    # Clean beveled floor tile border
    c.hline(4, 59, 18, cw[3])
    c.hline(4, 59, 29, cw[2])
    c.vline(3, 19, 28, cw[2])
    c.vline(60, 19, 28, cw[2])

    # Crisp opaque cast shadow of bench across white floor tiles (bottom-right offset)
    c.rect(10, 23, 56, 26, cw[1])
    c.hline(11, 55, 24, cw[0])

    # --- HEAVY TUBULAR STAINLESS-STEEL PEDESTAL LEGS & FLOOR FLANGES (y=20..27) ---
    for lx in (14, 31, 48):
        # Bolted elliptical steel floor flange
        c.rect(lx - 2, 26, lx + 3, 27, st[3])
        c.hline(lx - 1, lx + 2, 26, st[5])
        c.px(lx - 2, 27, st[1])
        c.px(lx + 3, 27, st[1])
        # Vertical brushed steel pedestal post
        c.rect(lx, 20, lx + 2, 26, st[3])
        c.vline(lx, 20, 26, st[5])
        c.vline(lx + 2, 20, 26, st[1])

    # Horizontal under-seat steel support crossbar beam (x=8..55, y=19..20)
    c.hline(8, 55, 19, st[2])
    c.hline(8, 55, 20, st[1])

    # --- CLASS B SLIM CURVED BRUSHED-STEEL BACKREST (x=7..56, y=4..11) ---
    # Slim 2px curved top steel tube rail (Class B thin backrest proportion — no thick 5px block!)
    c.hline(8, 55, 4, st[1])
    c.hline(8, 55, 5, wh[6])        # bright fluorescent overhead catchlight on chrome top rail!
    # Perforated brushed stainless backrest face (x=7..56, y=6..11)
    c.rect(7, 6, 56, 11, st[4])
    c.vline(7, 5, 11, st[1])
    c.vline(56, 5, 11, st[1])
    c.hline(8, 55, 11, st[2])       # lumbar curve shadow crease

    # 4 individual contoured passenger seat bays with perforated stainless dot pattern
    seat_bays = [(9, 18), (21, 30), (33, 42), (45, 54)]
    for bx1, bx2 in seat_bays:
        # Subtle brushed diagonal sheen + micro-perforation holes on backrest
        for by in range(7, 11):
            for bx in range(bx1, bx2 + 1):
                if (bx + by) % 2 == 0 and by in (7, 9) and (bx1 + 1 <= bx <= bx2 - 1):
                    c.px(bx, by, st[2])
                elif (bx - bx1) in (2, 3):
                    c.px(bx, by, st[5])

    # --- DEEP 6PX 3/4 HORIZONTAL BRUSHED STAINLESS-STEEL SEAT DECK (x=7..56, y=12..17) ---
    c.rect(7, 12, 56, 17, st[5])
    c.vline(7, 12, 18, st[1])
    c.vline(56, 12, 18, st[1])
    c.hline(8, 55, 12, st[3])       # rear seat crease under backrest
    c.hline(8, 55, 13, st[5])
    c.hline(8, 55, 15, st[6])       # broad brushed-metal specular band across 3/4 seat plane!
    # Perforated drainage/ventilation micro-dots on each of the 4 contoured seat pans
    for bx1, bx2 in seat_bays:
        c.box(bx1, 13, bx2, 16, st[4])
        for sy in (14, 16):
            for sx in range(bx1 + 2, bx2 - 1, 2):
                c.px(sx, sy, st[2])
        # Specular highlight on left of each dished seat pan
        c.hline(bx1 + 1, bx1 + 4, 15, wh[6])

    # Crisp 1px rolled front stainless seat bullnose lip (y=18)
    c.hline(8, 55, 18, wh[6])
    for gx in range(12, 54, 11):
        c.px(gx, 18, st[5])

    # --- FIVE CURVED CHROME ANTI-LOITERING ARMREST / SEAT-DIVIDER LOOPS ---
    # Authentic Japanese station bench curved tubular dividers arching from backrest to front lip!
    for ax in (7, 19, 31, 43, 55):
        w_arm = 2 if ax == 31 else 2
        c.vline(ax, 5, 18, st[6])
        c.vline(ax + 1, 5, 18, st[2])
        c.px(ax, 5, wh[6])
        c.px(ax, 12, wh[6])         # bright bend catchlight on armrest arch
        c.px(ax, 18, st[4])
        if w_arm:
            c.px(ax + 1, 19, st[1])

    c.save("jp-j18-exit8-bench-mt")


# ---------------------------------------------------------------------------
# 8. jp-j18-exit8-pipe-cl (4x2 = 64x32, Class A)
# Exposed industrial overhead conduit pipes, pressure gauges and glowing
# green exit arrow along a concrete service tunnel.
# ---------------------------------------------------------------------------
def gen_exit8_pipe_cl() -> None:
    c = PixelCanvas(64, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    gr = P["green"]
    md = P["midori"]
    kr = P["kuro"]

    # Ground/base contact shadow
    c.hline(3, 61, 30, kr[0])

    # --- CLASS A 6PX DEEP 3/4 CONCRETE SERVICE TUNNEL CEILING SLAB (x=2..61, y=2..7) ---
    c.rect(2, 2, 61, 7, cn[2])
    c.box(2, 2, 61, 7, pv[0])
    c.rect(3, 3, 60, 6, cn[3])
    c.hline(3, 60, 3, cn[4])
    # Concrete formwork joints & tie-hole dots on 3/4 top slab
    for jx in (17, 32, 47):
        c.vline(jx, 3, 6, pv[1])
        c.px(jx + 1, 4, cn[4])
    # Crisp 1px front concrete soffit edge (y=8) + 1px overhang shadow (y=9)
    c.hline(3, 60, 8, cn[5])
    c.hline(2, 61, 9, pv[0])

    # --- RAW FORMED CONCRETE SERVICE TUNNEL WALL (x=2..61, y=10..29) ---
    c.rect(2, 10, 61, 27, pv[2])
    c.vline(2, 8, 29, pv[0])
    c.vline(61, 8, 29, pv[0])
    for wx in range(3, 61):
        for wy in range(10, 28):
            if (wx - 3) % 15 == 0:
                c.px(wx, wy, pv[1])
            elif wy == 19:
                c.px(wx, wy, pv[1])
            elif (wx + wy * 3) % 11 == 0:
                c.px(wx, wy, cn[2])
    # Formwork tie-cone dimples on concrete wall
    for tx in (8, 14, 21, 29, 36, 44, 51, 58):
        c.px(tx, 23, pv[0])
    # Concrete base curb (y=28..29)
    c.hline(3, 60, 28, cn[3])
    c.hline(2, 61, 29, pv[0])

    # --- OVERHEAD HORIZONTAL INDUSTRIAL CONDUIT PIPES (y=10..18) ---
    # Pipe 1 (upper thick galvanized steel pipe: x=3..60, y=10..13)
    c.hline(3, 60, 10, st[5])
    c.hline(3, 60, 11, st[6])
    c.hline(3, 60, 12, st[3])
    c.hline(3, 60, 13, st[1])
    # Pipe 2 (mid insulated cream-grey steam/water conduit: x=3..60, y=15..17)
    c.hline(3, 60, 15, cr[5])
    c.hline(3, 60, 16, cr[3])
    c.hline(3, 60, 17, st[1])
    c.hline(4, 60, 18, pv[0])       # cast shadow on concrete wall

    # Heavy steel pipe hanger brackets clamping pipes to tunnel ceiling/wall
    for bx in (9, 33, 57):
        c.rect(bx, 9, bx + 1, 18, st[2])
        c.vline(bx, 9, 17, st[4])
        c.px(bx, 11, wh[6])
        c.px(bx, 15, wh[6])

    # Vertical branch conduit riser & grey steel electrical junction box on left (x=5..12, y=18..27)
    c.vline(15, 13, 28, st[4])
    c.vline(16, 13, 28, st[1])
    c.rect(5, 19, 12, 26, st[3])
    c.box(5, 19, 12, 26, st[0])
    c.hline(6, 11, 20, st[5])
    # Tiny yellow high-voltage warning triangle on junction box
    c.rect(8, 22, 9, 23, yl[5])
    c.px(8, 24, yl[4])

    # --- CRIMSON VALVE HANDWHEEL & TWIN ANALOG PRESSURE GAUGES (x=18..31, y=11..25) ---
    # Crimson round cast-iron shutoff valve wheel (x=18..22, y=19..23)
    c.vline(20, 17, 20, st[4])
    c.box(18, 19, 22, 23, rd[3])
    c.px(18, 19, pv[2])
    c.px(22, 19, pv[2])
    c.px(18, 23, pv[0])
    c.px(22, 23, pv[0])
    c.hline(19, 21, 19, rd[4])
    c.px(20, 21, st[5])             # silver valve hub

    # Large analog pressure gauge #1 (x=21..25, y=11..15) + smaller gauge #2 (x=27..30, y=12..15)
    c.box(21, 11, 25, 15, st[1])
    c.rect(22, 12, 24, 14, wh[6])
    c.px(23, 13, rd[3])             # red gauge needle!
    c.px(24, 12, rd[4])
    c.vline(23, 15, 16, yl[3])      # brass stem

    c.box(27, 12, 30, 15, st[1])
    c.rect(28, 13, 29, 14, wh[6])
    c.px(28, 13, rd[3])

    # --- GLOWING EMERALD-GREEN TUNNEL EXIT ARROW SIGNBOX (x=37..55, y=17..26) ---
    # Subtle emerald glow spilling onto concrete wall & pipe above
    c.hline(37, 55, 16, md[4])
    c.hline(37, 55, 27, md[3])
    c.vline(36, 18, 26, md[3])
    c.vline(56, 18, 26, md[2])

    # Rugged industrial steel lightbox frame with 2px 3/4 top hood (x=37..55, y=17..26)
    c.hline(37, 55, 17, st[5])
    c.box(37, 18, 55, 26, st[0])
    # Glowing emerald-green sign face (x=38..54, y=19..25)
    c.rect(38, 19, 54, 25, gr[3])
    c.rect(39, 20, 53, 24, gr[4])
    c.hline(39, 53, 20, gr[5])

    # Mini white running-man icon on left (x=40..43, y=20..24) + bold white '→' exit arrow (x=46..52, y=20..24)
    c.px(42, 20, wh[6])
    c.hline(41, 42, 21, wh[6])
    c.px(41, 22, wh[6])
    c.px(40, 23, wh[6])
    c.px(42, 23, wh[6])
    # Bold right arrow '→'
    c.hline(46, 52, 22, wh[6])
    c.px(50, 20, wh[6])
    c.px(51, 21, wh[6])
    c.px(50, 24, wh[6])
    c.px(51, 23, wh[6])

    c.save("jp-j18-exit8-pipe-cl")


# ---------------------------------------------------------------------------
# 9. jp-j18-exit8-puddle-r (3x2 = 48x32, Class C)
# Walkable ground decal of an uncanny dark crimson-black anomaly puddle
# spreading across sterile white underground tiles.
# ---------------------------------------------------------------------------
def gen_exit8_puddle_r() -> None:
    c = PixelCanvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    mp = P["maple"]
    rd = P["red"]
    ak = P["aka"]
    pk = P["pink"]
    kr = P["kuro"]

    # --- WALKABLE LOW-CONTRAST WHITE CERAMIC SUBWAY FLOOR TILE PATCH (IRREGULAR DECAL SILHOUETTE) ---
    # Drawn as an organic multi-tile patch (transparent outer corners) so it composites naturally on floors
    for ty_idx in range(3):
        for tx_idx in range(5):
            # Skip extreme corners for organic ground-decal edge
            if (tx_idx == 0 and ty_idx == 0) or (tx_idx == 4 and ty_idx == 0) or (tx_idx == 4 and ty_idx == 2):
                continue
            x0 = 4 + tx_idx * 8
            y0 = 4 + ty_idx * 8
            c.rect(x0, y0, x0 + 7, y0 + 7, wh[5] if (tx_idx + ty_idx) % 2 == 0 else cw[5])
            c.hline(x0, x0 + 7, y0, cw[3])      # subtle low-contrast tile grout
            c.vline(x0, y0, y0 + 7, cw[3])
            c.px(x0 + 1, y0 + 1, wh[6])
            # Soft outer bevel on decal perimeter tiles
            c.hline(x0, x0 + 7, y0 + 7, cw[4])

    # --- UNCANNY DARK CRIMSON-BLACK ANOMALY PUDDLE SPREADING ACROSS THE WHITE TILES ---
    # 1. Outer coagulated crimson meniscus rim (maple[2..3] / red[2])
    c.ellipse_fill(23.5, 16.5, 13.5, 7.2, mp[2])
    c.ellipse_fill(15.0, 18.5, 7.5, 4.5, rd[2])
    c.ellipse_fill(31.5, 14.5, 7.2, 4.4, mp[3])
    c.ellipse_fill(26.5, 20.5, 6.8, 3.8, rd[1])

    # Capillary seepage bleeding straight along the ceramic tile grout lines!
    c.hline(8, 38, 12, mp[2])
    c.hline(6, 35, 20, mp[2])
    c.vline(12, 8, 24, mp[2])
    c.vline(20, 6, 26, mp[1])
    c.vline(28, 7, 25, mp[1])
    c.vline(36, 9, 21, mp[2])

    # 2. Mid viscous dark-blood layer (maple[1] & aka[1])
    c.ellipse_fill(23.5, 16.5, 11.6, 5.8, mp[1])
    c.ellipse_fill(15.5, 18.5, 5.8, 3.3, mp[1])
    c.ellipse_fill(31.0, 14.5, 5.6, 3.1, ak[1])

    # 3. Abyssal crimson-black anomaly core (maple[0] & kuro[0] — ZERO #000000!)
    c.ellipse_fill(23.5, 16.5, 8.8, 4.2, mp[0])
    c.ellipse_fill(22.5, 16.5, 5.8, 2.7, kr[0])
    c.ellipse_fill(28.5, 15.2, 3.5, 1.8, kr[0])

    # 4. Eerie glossy overhead fluorescent-tube reflection shimmering inside the dark puddle!
    c.hline(17, 25, 15, pk[4])
    c.hline(19, 23, 15, cw[5])
    c.hline(27, 31, 14, rd[4])
    c.px(14, 18, rd[4])
    c.px(25, 19, mp[3])

    # 5. Uncanny satellite crimson droplets splattered across nearby white tiles
    for dx, dy, dcol in (
        (6, 15, rd[2]),
        (7, 15, mp[1]),
        (10, 25, mp[2]),
        (11, 25, rd[2]),
        (39, 10, rd[2]),
        (40, 10, mp[1]),
        (38, 23, mp[2]),
        (34, 25, rd[3]),
    ):
        c.px(dx, dy, dcol)

    c.save("jp-j18-exit8-puddle-r")


# ---------------------------------------------------------------------------
# 10. jp-j18-exit8-tile-crk (3x2 = 48x32, Class C)
# Walkable ground decal of cracked and missing white ceramic subway floor
# tiles exposing raw dark concrete beneath.
# ---------------------------------------------------------------------------
def gen_exit8_tile_crk() -> None:
    c = PixelCanvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    cn = P["concrete"]
    pv = P["pavement"]
    ap = P["asphalt"]
    tm = P["tarmac"]

    # --- WALKABLE WHITE CERAMIC SUBWAY FLOOR TILE PATCH (ORGANIC MULTI-TILE DECAL) ---
    tile_coords = [
        (1, 0), (2, 0), (3, 0),
        (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
        (0, 2), (1, 2), (2, 2), (3, 2),
    ]
    for tx_idx, ty_idx in tile_coords:
        x0 = 4 + tx_idx * 8
        y0 = 4 + ty_idx * 8
        c.rect(x0, y0, x0 + 7, y0 + 7, wh[5] if (tx_idx + ty_idx) % 2 == 0 else cw[5])
        c.hline(x0, x0 + 7, y0, cw[3])
        c.vline(x0, y0, y0 + 7, cw[3])
        c.px(x0 + 1, y0 + 1, wh[6])

    # --- MISSING & SHATTERED CERAMIC TILE CAVITY EXPOSING RAW DARK CONCRETE SUBFLOOR ---
    # Polygonal broken cavity spanning center tiles (x=13..35, y=9..23)
    cavity_pts = [
        (14, 10), (20, 9), (28, 9), (35, 12),
        (36, 18), (31, 23), (20, 23), (13, 19),
    ]
    c.poly_fill(cavity_pts, tm[2])

    # Raw dark concrete mortar bed texture & combed trowel ridges inside exposed subfloor
    for y in range(9, 24):
        for x in range(13, 37):
            cur = c.get(x, y)
            if cur == tm[2]:
                if (x + y) % 3 == 0:
                    c.px(x, y, pv[2])
                elif (x * 3 + y) % 7 == 0:
                    c.px(x, y, tm[1])
                else:
                    c.px(x, y, tm[3])

    # Structural dark fissure crack running across the exposed raw concrete bed
    c.line(17, 14, 25, 17, ap[1])
    c.line(25, 17, 32, 15, ap[1])
    c.line(24, 17, 27, 21, ap[1])
    c.px(25, 16, pv[3])

    # --- TRUE 3/4 TILE THICKNESS STEP ALONG UPPER & LEFT BROKEN CAVITY RIM ---
    # Shows 1px ceramic biscuit thickness (cw[2]) + 1px cast shadow (ap[1]) onto subfloor!
    for x in range(14, 35):
        for y in range(8, 22):
            if c.get(x, y) in (wh[5], cw[5], cw[3], wh[6]) and c.get(x, y + 1) in (tm[1], tm[2], tm[3], pv[2], ap[1]):
                c.px(x, y, wh[6])       # sharp chipped white glaze lip
                c.px(x, y + 1, cw[1])   # 1px ceramic tile cross-section thickness!
                if y + 2 < 24 and c.get(x, y + 2) in (tm[1], tm[2], tm[3], pv[2]):
                    c.px(x, y + 2, ap[1])  # 1px drop shadow onto concrete bed
    for y in range(10, 22):
        for x in range(12, 34):
            if c.get(x, y) in (wh[5], cw[5], cw[3], wh[6]) and c.get(x + 1, y) in (tm[1], tm[2], tm[3], pv[2]):
                c.px(x + 1, y, cw[1])

    # Loose broken white ceramic tile shards resting inside and beside the concrete cavity!
    # Shard 1 inside cavity (x=19..22, y=13..15)
    c.rect(19, 13, 22, 14, wh[5])
    c.hline(19, 21, 13, wh[6])
    c.hline(19, 22, 15, ap[1])
    # Shard 2 tilted on right side of cavity (x=29..32, y=17..19)
    c.rect(29, 17, 31, 18, cw[5])
    c.px(29, 17, wh[6])
    c.hline(29, 32, 19, ap[1])
    # Tiny ceramic chips scattered out onto intact white tiles
    for sx, sy in ((10, 16), (23, 25), (38, 15)):
        c.px(sx, sy, wh[6])
        c.px(sx + 1, sy, cw[1])

    # Radiating hairline fractures across surrounding intact white ceramic subway tiles
    c.line(14, 11, 8, 8, cw[1])
    c.line(28, 9, 31, 5, cw[1])
    c.line(35, 16, 41, 18, cw[1])
    c.line(15, 20, 9, 24, cw[1])
    c.line(29, 22, 33, 26, cw[1])

    c.save("jp-j18-exit8-tile-crk")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-exit8-fire-alm", 2, 3, "A"),
    ("jp-j18-exit8-exit-grn", 3, 2, "A"),
    ("jp-j18-exit8-anom-pst", 3, 3, "A"),
    ("jp-j18-exit8-anom-dr", 3, 3, "A"),
    ("jp-j18-exit8-shutter", 4, 3, "A"),
    ("jp-j18-exit8-stair-up", 4, 3, "A"),
    ("jp-j18-exit8-bench-mt", 4, 2, "B"),
    ("jp-j18-exit8-pipe-cl", 4, 2, "A"),
    ("jp-j18-exit8-puddle-r", 3, 2, "C"),
    ("jp-j18-exit8-tile-crk", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b02 Underground Anomalies, Emergency Exits & Shutters (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_exit8_fire_alm()
    gen_exit8_exit_grn()
    gen_exit8_anom_pst()
    gen_exit8_anom_dr()
    gen_exit8_shutter()
    gen_exit8_stair_up()
    gen_exit8_bench_mt()
    gen_exit8_pipe_cl()
    gen_exit8_puddle_r()
    gen_exit8_tile_crk()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
