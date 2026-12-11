#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp02_corp_clinic_netrunner / cp02_b01.

Batch: 메가코프 로비·보안게이트·임원실 (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, no #000000)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw


BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def _find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "harness/object-gen-v2/palettes/fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate harness/object-gen-v2/palettes/fable-city.json")


REPO_ROOT = _find_repo_root(BATCH_DIR)
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def _hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class Palette:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[tuple[int, int, int, int]]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, cols in raw["ramps"].items():
            rgba_list = [_hex_to_rgba(c) for c in cols]
            self.ramps[name] = rgba_list
            for r, g, b, _ in rgba_list:
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]


class PixelCanvas:
    """Binary-alpha, palette-locked 1x pixel-art canvas."""

    def __init__(self, w: int, h: int, pal: Palette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                self.px[x, y] = (color[0], color[1], color[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int] | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.set(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        for y in range(y0, y1 + 1):
            dy = min(y - y0, y1 - y)
            inset = max(0, cut - dy)
            lx, rx = x0 + inset, x1 - inset
            for x in range(lx, rx + 1):
                is_edge = (y == y0 or y == y1 or x == lx or x == rx)
                self.set(x, y, outline if (outline is not None and is_edge) else fill)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        inside: set[tuple[int, int]] = set()
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
        for x, y in inside:
            if outline is not None and any(
                (x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ):
                self.set(x, y, outline)
            else:
                self.set(x, y, fill)

    def save(self, path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in self.pal.allowed_rgb, f"Palette violation at ({x},{y}): {(r, g, b)}"
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. cp-w02-crp-desk.png (64x32, 4x2, Class A)
#    메가코프 대리석·홀로 안내 리셉션 데스크
# ---------------------------------------------------------------------------
def draw_crp_desk(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 32, pal)
    out = pal.c("kuro", 0)
    m_dark = pal.c("kuro", 1)
    m_mid = pal.c("kuro", 2)
    m_top = pal.c("kuro", 3)
    m_lit = pal.c("kuro", 4)
    m_vein = pal.c("kuro", 5)

    st_dk = pal.c("steel", 1)
    st_md = pal.c("steel", 3)
    st_lt = pal.c("steel", 5)

    gd_dk = pal.c("yellow", 1)
    gd_md = pal.c("yellow", 2)
    gd_br = pal.c("yellow", 3)
    gd_hi = pal.c("yellow", 4)
    gd_sp = pal.c("yellow", 5)

    cy_dk = pal.c("teal", 1)
    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)
    cy_hi = pal.c("glass", 6)
    gl_dk = pal.c("glass", 1)
    gl_md = pal.c("glass", 3)
    gl_lt = pal.c("glass", 5)

    # Recessed receptionist inner workspace bay (back center, y=2..10, x=15..48)
    cv.rect(14, 3, 49, 11, fill=m_dark, outline=out)
    cv.rect(16, 4, 47, 10, fill=pal.c("asphalt", 1))
    # Dual curved holo-monitors facing receptionist (seen from back-top 3/4)
    for mx in (19, 35):
        cv.rect(mx, 2, mx + 9, 6, fill=gl_dk, outline=out)
        cv.hline(mx + 1, mx + 8, 2, cy_br)
        cv.hline(mx + 1, mx + 8, 3, gl_lt)
        cv.rect(mx + 1, 4, mx + 8, 5, fill=gl_md)
        cv.set(mx + 2, 3, cy_hi)
        cv.set(mx + 6, 4, gd_hi)
        # Monitor stand
        cv.rect(mx + 4, 6, mx + 5, 8, fill=st_md)
    # Center desk pad & keyboard glow
    cv.rect(28, 6, 35, 9, fill=pal.c("kuro", 2))
    cv.hline(29, 34, 7, cy_md)

    # Wrap-around U-shaped black-marble top counter (y=4..15, x=2..61)
    # Left & right side wings (y=4..15)
    cv.chamfer_rect(2, 4, 15, 15, cut=3, fill=m_top, outline=out)
    cv.chamfer_rect(48, 4, 61, 15, cut=3, fill=m_top, outline=out)
    # Main front transaction counter top (y=9..15, x=6..57)
    cv.chamfer_rect(5, 9, 58, 15, cut=2, fill=m_top, outline=out)
    # Clean interior joins of U-counter
    cv.rect(6, 10, 57, 14, fill=m_top)
    cv.rect(3, 7, 14, 13, fill=m_top)
    cv.rect(49, 7, 60, 13, fill=m_top)
    cv.vline(15, 5, 9, out)
    cv.vline(48, 5, 9, out)
    cv.hline(15, 48, 9, out)

    # Top-left directional lighting on marble counter top
    cv.hline(5, 14, 5, m_lit)
    cv.hline(50, 58, 5, m_mid)
    cv.hline(6, 42, 10, m_lit)
    cv.hline(43, 57, 10, m_top)
    cv.vline(3, 7, 12, m_lit)

    # Subtle diagonal marble veining across top plane
    for vx, vy in ((7, 7), (8, 8), (9, 8), (11, 11), (12, 12), (20, 11), (21, 12), (22, 12),
                   (37, 11), (38, 12), (39, 13), (52, 7), (53, 8), (54, 11)):
        cv.set(vx, vy, m_vein)
    for vx, vy in ((10, 9), (23, 13), (40, 13), (55, 12)):
        cv.set(vx, vy, m_lit)

    # Raised brushed-gold & cyan holo guest transaction bar along front counter lip (y=13..15)
    cv.hline(6, 57, 14, gd_br)
    cv.hline(7, 36, 14, gd_hi)
    cv.set(8, 14, gd_sp)
    # Small visitor holo-sign-in pad on right counter top
    cv.rect(44, 11, 51, 13, fill=gl_dk, outline=st_md)
    cv.hline(45, 50, 12, cy_br)
    cv.set(46, 12, cy_hi)

    # Front architectural facade (y=15..29, x=3..60)
    cv.rect(3, 15, 60, 29, fill=m_dark, outline=out)
    # Under-counter recessed neon cyan light strip (y=15..16)
    cv.hline(5, 58, 15, out)
    cv.hline(12, 51, 16, cy_br)
    for x in range(15, 49, 4):
        cv.set(x, 16, cy_hi)

    # Left & Right chamfered chrome-and-brass architectural pilasters
    # Left pilaster (lit from top-left)
    cv.rect(4, 16, 11, 28, fill=st_md, outline=out)
    cv.vline(5, 17, 27, st_lt)
    cv.vline(6, 17, 27, pal.c("steel", 4))
    cv.vline(10, 17, 27, st_dk)
    cv.vline(8, 17, 27, gd_br)
    cv.set(8, 18, gd_hi)
    # Right pilaster (slightly shaded)
    cv.rect(52, 16, 59, 28, fill=pal.c("steel", 2), outline=out)
    cv.vline(53, 17, 27, st_md)
    cv.vline(58, 17, 27, st_dk)
    cv.vline(55, 17, 27, gd_md)
    cv.set(55, 18, gd_br)

    # Recessed black-marble center facade (x=12..51, y=17..27)
    cv.rect(12, 17, 51, 27, fill=m_dark)
    cv.rect(14, 18, 49, 26, fill=m_mid, outline=out)
    cv.rect(15, 19, 48, 25, fill=m_dark)
    # Subtle dark marble veins on front slab
    for vx, vy in ((16, 20), (17, 21), (18, 22), (44, 21), (45, 22), (46, 23)):
        cv.set(vx, vy, m_mid)

    # Glowing Gold-Cyan Megacorp Winged Emblem centered at (x=21..42, y=19..25)
    # Gold wings extending left & right
    cv.hline(19, 25, 21, gd_hi)
    cv.hline(21, 25, 23, gd_br)
    cv.hline(38, 44, 21, gd_br)
    cv.hline(38, 42, 23, gd_md)
    cv.set(18, 20, gd_sp)
    cv.set(45, 20, gd_hi)
    # Central hexagonal gold emblem ring (x=27..36, y=19..25)
    cv.hline(29, 34, 19, gd_hi)
    cv.hline(29, 34, 25, gd_md)
    cv.vline(27, 21, 23, gd_hi)
    cv.vline(36, 21, 23, gd_br)
    cv.set(28, 20, gd_sp)
    cv.set(35, 20, gd_hi)
    cv.set(28, 24, gd_br)
    cv.set(35, 24, gd_md)
    # Luminous cyan holographic diamond core inside emblem
    cv.rect(29, 21, 34, 23, fill=cy_md)
    cv.hline(30, 33, 22, cy_br)
    cv.set(31, 21, cy_hi)
    cv.set(31, 22, cy_hi)
    cv.set(32, 22, gl_lt)

    # Recessed plinth kickplate with subtle floor bounce glow (y=28..30)
    cv.rect(4, 28, 59, 29, fill=out)
    cv.hline(14, 49, 28, cy_dk)
    cv.hline(22, 41, 28, cy_md)
    cv.hline(5, 58, 30, out)
    return cv


# ---------------------------------------------------------------------------
# 2. cp-w02-crp-gate.png (48x32, 3x2, Class A)
#    홍채·신분증 스캔 자동 보안 개찰구
# ---------------------------------------------------------------------------
def draw_crp_gate(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    out = pal.c("kuro", 0)
    dk = pal.c("kuro", 1)
    sl = pal.c("kuro", 2)

    cr_dk = pal.c("steel", 1)
    cr_sh = pal.c("steel", 2)
    cr_md = pal.c("steel", 3)
    cr_lt = pal.c("steel", 4)
    cr_hi = pal.c("steel", 5)
    cr_sp = pal.c("steel", 6)

    gl_dk = pal.c("glass", 0)
    gl_md = pal.c("glass", 2)
    cy_dk = pal.c("teal", 2)
    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)
    cy_hi = pal.c("glass", 6)
    am_br = pal.c("yellow", 3)
    am_hi = pal.c("yellow", 4)

    # Low threshold floor sensor tracks across the two walkthrough lanes
    for lx0, lx1 in ((11, 19), (28, 36)):
        cv.rect(lx0, 25, lx1, 28, fill=dk, outline=out)
        cv.hline(lx0 + 1, lx1 - 1, 26, sl)
        # Yellow safety chevron ticks
        cv.set(lx0 + 2, 26, am_br)
        cv.set(lx1 - 2, 26, am_br)

    # Glowing cyan laser barrier beams across both lanes (two horizontal bars)
    for lx0, lx1 in ((12, 18), (29, 35)):
        for by in (16, 21):
            cv.hline(lx0, lx1, by - 1, cy_dk)
            cv.hline(lx0, lx1, by, cy_hi)
            cv.hline(lx0, lx1, by + 1, cy_br)
            # Core hot pixels near emitters
            cv.set(lx0, by, cy_hi)
            cv.set(lx1, by, cy_hi)

    # 3 sculpted chrome turnstile pedestals: x=(2..11), (19..28), (36..45)
    pillars = [(2, 11, True), (19, 28, True), (36, 45, False)]
    for idx, (x0, x1, granted) in enumerate(pillars):
        # Outer silhouette (y=3..29)
        cv.chamfer_rect(x0, 3, x1, 29, cut=1, fill=cr_md, outline=out)

        # 3/4 Top elongated deck (y=4..13)
        cv.rect(x0 + 1, 4, x1 - 1, 13, fill=cr_hi)
        cv.hline(x0 + 1, x1 - 2, 4, cr_sp)
        cv.vline(x0 + 1, 4, 13, cr_sp)
        cv.vline(x1 - 1, 5, 13, cr_lt)

        # Embedded dark-glass RFID / Iris optical reader channel on top deck (y=5..12)
        cv.rect(x0 + 3, 5, x1 - 3, 12, fill=gl_dk)
        cv.hline(x0 + 3, x1 - 3, 5, cr_dk)
        # Upper iris camera lens dot
        cv.set(x0 + 4, 6, gl_md)
        cv.set(x0 + 5, 6, cy_hi)
        # Lower glowing ID badge target reticle
        if granted:
            cv.rect(x0 + 3, 9, x1 - 3, 11, fill=cy_md)
            cv.hline(x0 + 4, x1 - 4, 10, cy_hi)
        else:
            cv.rect(x0 + 3, 9, x1 - 3, 11, fill=pal.c("orange", 3))
            cv.hline(x0 + 4, x1 - 4, 10, am_hi)

        # Bevel transition strip between top deck and front face (y=14)
        cv.hline(x0 + 1, x1 - 1, 14, out)
        cv.hline(x0 + 2, x1 - 2, 13, cr_lt)

        # Front vertical armored chrome housing (y=15..27)
        cv.rect(x0 + 1, 15, x1 - 1, 27, fill=cr_md)
        cv.vline(x0 + 1, 15, 27, cr_lt)
        cv.vline(x0 + 2, 15, 27, cr_md)
        cv.vline(x1 - 1, 15, 27, cr_sh)
        # Dark recessed center fascia on front face
        cv.rect(x0 + 3, 16, x1 - 3, 25, fill=dk)
        # Glowing directional status arrow / chevron on front face
        led_hi = cy_hi if granted else am_hi
        led_md = cy_br if granted else am_br
        cv.hline(x0 + 4, x1 - 4, 18, led_hi)
        cv.hline(x0 + 4, x1 - 4, 19, led_md)
        cv.set(x0 + 4, 20, led_md)
        cv.set(x0 + 5, 21, led_hi)

        # Side laser emitter ports protruding slightly into lanes
        if idx in (0, 1):
            for ey in (16, 21):
                cv.set(x1, ey - 1, cr_dk)
                cv.set(x1, ey, cy_hi)
                cv.set(x1, ey + 1, cr_dk)
        if idx in (1, 2):
            for ey in (16, 21):
                cv.set(x0, ey - 1, cr_dk)
                cv.set(x0, ey, cy_hi)
                cv.set(x0, ey + 1, cr_dk)

        # Heavy dark steel plinth base (y=28..29)
        cv.hline(x0 + 1, x1 - 1, 28, dk)
        cv.hline(x0 + 1, x1 - 1, 29, out)

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w02-crp-logo.png (48x48, 3x3, Class A)
#    로비 대형 회전 홀로그램 기업 조형물
# ---------------------------------------------------------------------------
def draw_crp_logo(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    out = pal.c("kuro", 0)
    m_dk = pal.c("kuro", 1)
    m_md = pal.c("kuro", 2)
    m_lt = pal.c("kuro", 3)
    m_hi = pal.c("kuro", 4)

    gd_dk = pal.c("yellow", 1)
    gd_md = pal.c("yellow", 2)
    gd_br = pal.c("yellow", 3)
    gd_hi = pal.c("yellow", 4)
    gd_sp = pal.c("yellow", 5)

    nv_dk = pal.c("navy", 0)
    nv_md = pal.c("navy", 1)
    bl_md = pal.c("blue", 2)
    bl_lt = pal.c("blue", 4)
    gl_dk = pal.c("glass", 1)
    gl_md = pal.c("glass", 3)
    gl_lt = pal.c("glass", 5)
    gl_sp = pal.c("glass", 6)
    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)
    cy_lt = pal.c("teal", 5)
    mg_br = pal.c("pink", 3)
    mg_hi = pal.c("pink", 4)

    # --- LOWER 3/4 STEPPED MARBLE & BRASS PLINTH (y=28..45, x=5..42) ---
    # Bottom widest plinth step (y=41..45)
    cv.chamfer_rect(5, 38, 42, 45, cut=4, fill=m_dk, outline=out)
    cv.hline(9, 38, 43, cy_md)
    cv.hline(15, 32, 43, cy_br)

    # Upper octagonal plinth body: 3/4 top face (y=28..36) + front vertical facets (y=36..42)
    cv.chamfer_rect(7, 28, 40, 42, cut=5, fill=m_md, outline=out)
    # 3/4 top octagonal marble deck (y=29..36)
    cv.chamfer_rect(8, 29, 39, 36, cut=4, fill=m_lt, outline=None)
    # Top-left marble highlight
    cv.hline(12, 34, 29, m_hi)
    cv.line(8, 33, 12, 29, m_hi)
    # Front bevel edge line separating top deck from front facets (y=36)
    cv.hline(11, 36, 36, gd_br)
    cv.hline(12, 26, 36, gd_hi)
    cv.line(7, 34, 11, 36, gd_br)
    cv.line(36, 36, 40, 34, gd_md)

    # Shaded front 3 facets of octagonal plinth (y=37..41)
    cv.rect(8, 37, 12, 40, fill=m_md)   # Left angled facet (lit)
    cv.rect(13, 37, 34, 41, fill=m_dk)  # Center front facet
    cv.rect(35, 37, 39, 40, fill=out)   # Right angled facet (deep shadow)
    cv.vline(12, 37, 41, out)
    cv.vline(35, 37, 41, out)

    # Brushed gold corporate plaque on front center facet (x=17..30, y=38..41)
    cv.rect(17, 38, 30, 41, fill=gd_dk, outline=out)
    cv.hline(18, 29, 39, gd_hi)
    cv.hline(18, 29, 40, gd_md)
    cv.set(19, 39, gd_sp)
    cv.set(23, 39, gl_sp)
    cv.set(24, 39, cy_br)

    # Recessed holographic emitter ring on top of plinth (cx=23.5, cy=32.5)
    cv.ellipse_fill(23.5, 32.5, 9.5, 3.0, fill=gl_dk, outline=gd_br)
    cv.ellipse_fill(23.5, 32.5, 7.0, 2.0, fill=cy_md, outline=None)
    cv.hline(19, 28, 32, cy_lt)
    cv.hline(21, 26, 33, gl_sp)

    # --- PROJECTION CONE RAYS (y=24..31) ---
    for px_top, px_bot, col in (
        (16, 18, gl_md),
        (19, 20, cy_md),
        (22, 22, cy_br),
        (25, 25, cy_br),
        (28, 27, cy_md),
        (31, 29, gl_md),
    ):
        cv.line(px_top, 24, px_bot, 31, col)
    cv.vline(23, 25, 31, gl_sp)
    cv.vline(24, 25, 31, cy_lt)

    # --- BACK HALF OF TILTED ORBITAL DATA RING (behind globe) ---
    cx, cy, r_globe = 23.5, 15.0, 10.5
    for deg in range(185, 356, 3):
        rad = math.radians(deg)
        rx = int(round(cx + 16.0 * math.cos(rad)))
        ry = int(round(cy + 4.5 * math.sin(rad) - 1.5 * math.cos(rad)))
        cv.set(rx, ry, gd_br)
        cv.set(rx, ry + 1, nv_md)

    # --- LUMINOUS FLOATING HOLOGRAPHIC GLOBE (cx=23.5, cy=15.0, r=10.5) ---
    for y in range(3, 27):
        for x in range(11, 37):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d <= r_globe:
                # Crisp dark-blue hologram edge ring for high contrast on any floor
                if d >= r_globe - 1.05:
                    cv.set(x, y, bl_md if (dx + dy) < 0 else nv_md)
                elif d >= r_globe - 2.0:
                    cv.set(x, y, gl_md if (dx + dy) < 2 else gl_dk)
                else:
                    # Interior translucent-look dark cyber blue core with top-left light falloff
                    shade = dx * 0.35 + dy * 0.45
                    if shade < -3.8:
                        cv.set(x, y, gl_md)
                    elif shade < 1.8:
                        cv.set(x, y, gl_dk)
                    else:
                        cv.set(x, y, nv_dk)

    # Latitude wireframe arcs across globe
    for lat_off, lat_rx, col in ((-5, 8.2, cy_br), (0, 9.6, cy_lt), (5, 8.2, cy_md)):
        for x in range(int(cx - lat_rx), int(cx + lat_rx) + 1):
            nx = (x - cx) / lat_rx
            wy = int(round(cy + lat_off + 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if math.hypot(x - cx, wy - cy) < r_globe - 0.8:
                cv.set(x, wy, col)

    # Longitude meridian arcs
    for lon_rx, col in ((3.2, cy_lt), (6.8, cy_br)):
        for y in range(int(cy - 9), int(cy + 9) + 1):
            ny = (y - cy) / 9.5
            span = lon_rx * math.sqrt(max(0.0, 1.0 - ny * ny))
            lx = int(round(cx - span))
            rx = int(round(cx + span))
            if math.hypot(lx - cx, y - cy) < r_globe - 0.8:
                cv.set(lx, y, col)
            if math.hypot(rx - cx, y - cy) < r_globe - 0.8:
                cv.set(rx, y, bl_lt)

    # Glowing stylized continental / corporate network nodes on globe face
    continents = [
        (18, 11), (19, 11), (20, 11), (19, 12), (20, 12), (21, 12), (20, 13),
        (25, 13), (26, 13), (27, 13), (26, 14), (27, 14), (28, 14), (27, 15), (26, 16),
        (21, 17), (22, 17), (22, 18), (23, 18),
    ]
    for gx, gy in continents:
        cv.set(gx, gy, gl_lt)
    # Specular top-left hologram hot-spots & magenta data beacons
    for hx, hy in ((18, 9), (19, 9), (18, 10), (22, 15), (26, 13)):
        cv.set(hx, hy, gl_sp)
    cv.set(27, 14, mg_hi)
    cv.set(20, 12, gd_sp)

    # North pole hologram beacon apex
    cv.set(23, 3, cy_br)
    cv.set(24, 3, gl_sp)
    cv.set(23, 2, gl_lt)

    # --- FRONT HALF OF TILTED GOLD-CYAN-MAGENTA ORBITAL RING ---
    for deg in range(-5, 186, 2):
        rad = math.radians(deg)
        rx = int(round(cx + 16.5 * math.cos(rad)))
        ry = int(round(cy + 4.8 * math.sin(rad) - 1.8 * math.cos(rad)))
        cv.set(rx, ry - 1, nv_md)
        cv.set(rx, ry, gd_sp if 35 <= deg <= 125 else gd_hi)
        cv.set(rx, ry + 1, mg_br if 70 <= deg <= 140 else gd_md)
    # Orbiting satellite data nodes on outer ring tips
    cv.rect(6, 16, 8, 17, fill=cy_lt, outline=nv_md)
    cv.set(7, 16, gl_sp)
    cv.rect(39, 12, 41, 13, fill=mg_hi, outline=nv_md)
    cv.set(40, 12, gl_sp)

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w02-crp-exec.png (64x32, 4x2, Class A)
#    임원실 블랙 글래스 대형 집무 책상
# ---------------------------------------------------------------------------
def draw_crp_exec(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 32, pal)
    out = pal.c("kuro", 0)
    sl_dk = pal.c("kuro", 1)
    sl_md = pal.c("kuro", 2)
    sl_lt = pal.c("kuro", 3)

    gl_0 = pal.c("glass", 0)
    gl_1 = pal.c("glass", 1)
    gl_2 = pal.c("glass", 2)
    gl_3 = pal.c("glass", 3)
    gl_5 = pal.c("glass", 5)
    gl_6 = pal.c("glass", 6)

    br_dk = pal.c("yellow", 1)
    br_md = pal.c("yellow", 2)
    br_lt = pal.c("yellow", 3)
    br_hi = pal.c("yellow", 4)
    br_sp = pal.c("yellow", 5)

    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)
    cy_hi = pal.c("teal", 5)
    mg_br = pal.c("pink", 3)
    mg_hi = pal.c("pink", 4)
    am_hi = pal.c("orange", 4)
    st_md = pal.c("steel", 3)
    st_lt = pal.c("steel", 5)

    # High-back CEO leather & brass chair crest visible tucked behind desk (x=25..38, y=1..6)
    cv.chamfer_rect(25, 1, 38, 7, cut=2, fill=sl_md, outline=out)
    cv.hline(27, 36, 2, sl_lt)
    cv.hline(27, 36, 3, br_lt)
    cv.rect(27, 4, 36, 6, fill=sl_dk)

    # --- 3/4 SMOKED-GLASS DESKTOP (x=3..60, y=6..17) ---
    cv.chamfer_rect(3, 6, 60, 17, cut=2, fill=gl_0, outline=out)
    # Brushed brass perimeter trim rail around smoked-glass top
    cv.hline(5, 58, 7, br_lt)
    cv.hline(5, 38, 7, br_hi)
    cv.hline(4, 59, 16, br_hi)
    cv.hline(6, 34, 16, br_sp)
    cv.vline(4, 8, 15, br_hi)
    cv.vline(59, 8, 15, br_md)

    # Smoked-glass interior surface (x=5..58, y=8..15)
    cv.rect(5, 8, 58, 15, fill=gl_0)
    # Crisp diagonal glass reflection bands (no pillow shading!)
    for rx in range(7, 23):
        ry = 8 + (rx - 7) // 2
        if 8 <= ry <= 15:
            cv.set(rx, ry, gl_2)
            if rx + 1 <= 57:
                cv.set(rx + 1, ry, gl_3)
    for rx in range(44, 54):
        ry = 8 + (rx - 44) // 2
        if 8 <= ry <= 15:
            cv.set(rx, ry, gl_1)
            cv.set(rx + 1, ry, gl_2)

    # Executive dark leather desk blotter at center-back (x=24..39, y=8..12)
    cv.rect(24, 8, 39, 12, fill=sl_dk, outline=br_dk)
    # Brass executive fountain pen & sleek data slate on blotter
    cv.rect(26, 9, 32, 11, fill=gl_2)
    cv.hline(27, 31, 10, gl_5)
    cv.line(35, 9, 37, 11, br_sp)

    # Left desk console: brushed steel intercom & biometric lock
    cv.rect(8, 10, 14, 14, fill=sl_md, outline=out)
    cv.hline(9, 13, 11, st_lt)
    cv.set(10, 12, am_hi)
    cv.set(12, 12, cy_hi)

    # Right desk ornament: miniature brass award / crystal prism
    cv.rect(50, 10, 54, 13, fill=br_md, outline=out)
    cv.set(51, 10, br_sp)
    cv.set(52, 9, gl_6)
    cv.set(52, 10, cy_br)

    # --- HOLOGRAPHIC STOCK TICKER RIBBON (standing along front-center desktop x=16..47, y=10..15) ---
    # Projector emitter bar embedded in smoked glass at y=15
    cv.rect(16, 14, 47, 15, fill=sl_md)
    cv.hline(17, 46, 14, cy_md)
    # Translucent dark-cyan floating holo screen (x=17..46, y=9..14)
    cv.rect(17, 9, 46, 13, fill=gl_1, outline=gl_3)
    cv.hline(18, 45, 9, gl_5)
    # Live stock ticker candlesticks & trend line (cyan/green upticks, magenta/amber downticks)
    ticker_cols = [
        (19, 12, 13, cy_br), (21, 11, 13, cy_hi), (23, 12, 13, mg_hi),
        (25, 10, 12, cy_hi), (27, 10, 11, gl_6), (29, 11, 13, mg_br),
        (31, 12, 13, am_hi), (33, 10, 12, cy_br), (35, 10, 11, cy_hi),
        (37, 10, 11, gl_6), (39, 11, 12, br_hi), (41, 10, 12, cy_hi),
        (43, 10, 11, gl_6), (45, 10, 11, br_sp),
    ]
    for tx, ty0, ty1, tcol in ticker_cols:
        cv.vline(tx, ty0, ty1, tcol)

    # --- FRONT ARCHITECTURAL FACADE & CANTILEVER PEDESTALS (y=17..29) ---
    # Brushed brass cornice below glass top (y=17)
    cv.hline(4, 59, 17, br_md)
    cv.hline(5, 35, 17, br_lt)

    # Left heavy dark-steel & brass pedestal (x=4..15, y=18..29)
    cv.rect(4, 18, 15, 29, fill=sl_md, outline=out)
    cv.vline(5, 18, 28, sl_lt)
    cv.vline(6, 18, 28, st_md)
    cv.rect(8, 20, 13, 26, fill=sl_dk)
    cv.hline(8, 13, 20, br_lt)
    cv.hline(9, 12, 23, cy_br)

    # Right heavy dark-steel & brass pedestal (x=48..59, y=18..29)
    cv.rect(48, 18, 59, 29, fill=sl_dk, outline=out)
    cv.vline(49, 18, 28, sl_md)
    cv.rect(50, 20, 55, 26, fill=out)
    cv.hline(50, 55, 20, br_md)
    cv.hline(51, 54, 23, cy_md)

    # Center recessed architectural slatted modesty wall (x=15..48, y=18..27)
    cv.rect(15, 18, 48, 27, fill=sl_dk, outline=out)
    for sx in range(17, 47, 3):
        cv.vline(sx, 19, 25, sl_md)
        cv.vline(sx + 1, 19, 25, out)
    # Recessed brass & cyan executive Horizon Bar across center front
    cv.hline(18, 45, 22, br_lt)
    cv.hline(26, 37, 22, br_hi)
    cv.hline(28, 35, 23, cy_br)
    cv.set(31, 23, gl_6)
    cv.set(32, 23, gl_6)

    # Plinth shadow base
    cv.hline(4, 15, 29, out)
    cv.hline(48, 59, 29, out)
    cv.hline(16, 47, 27, out)
    return cv


# ---------------------------------------------------------------------------
# 5. cp-w02-crp-conf.png (64x48, 4x3, Class A)
#    홀로 회의 테이블·스마트 좌석
# ---------------------------------------------------------------------------
def _draw_boardroom_chair_north(cv: PixelCanvas, pal: Palette, x0: int, y0: int) -> None:
    out = pal.c("kuro", 0)
    sh_dk = pal.c("kuro", 2)
    sh_lt = pal.c("coolwhite", 3)
    sh_hi = pal.c("coolwhite", 4)
    cr = pal.c("steel", 5)
    cy = pal.c("teal", 4)
    # Curved top backrest visible behind north table edge (8x8, tucked under table)
    cv.chamfer_rect(x0, y0, x0 + 7, y0 + 7, cut=1, fill=sh_dk, outline=out)
    cv.hline(x0 + 1, x0 + 6, y0 + 1, sh_hi)
    cv.hline(x0 + 1, x0 + 6, y0 + 2, sh_lt)
    cv.rect(x0 + 2, y0 + 3, x0 + 5, y0 + 6, fill=pal.c("kuro", 1))
    cv.vline(x0 + 1, y0 + 3, y0 + 6, cr)
    cv.vline(x0 + 6, y0 + 3, y0 + 6, pal.c("steel", 3))
    cv.set(x0 + 3, y0 + 2, cy)
    cv.set(x0 + 4, y0 + 2, cy)


def _draw_boardroom_chair_south(cv: PixelCanvas, pal: Palette, x0: int, y0: int) -> None:
    out = pal.c("kuro", 0)
    dk = pal.c("kuro", 1)
    md = pal.c("kuro", 2)
    cw_md = pal.c("coolwhite", 2)
    cw_lt = pal.c("coolwhite", 4)
    cr_lt = pal.c("steel", 5)
    cr_dk = pal.c("steel", 2)
    cy = pal.c("teal", 4)
    # Seen from 3/4 back: seat front tucked under table, molded white/charcoal shell back facing viewer
    cv.chamfer_rect(x0, y0, x0 + 7, y0 + 9, cut=1, fill=cw_md, outline=out)
    # Top rim of chair back
    cv.hline(x0 + 1, x0 + 6, y0 + 1, cw_lt)
    # Sculpted rear shell panel + chrome spine
    cv.rect(x0 + 1, y0 + 2, x0 + 6, y0 + 7, fill=cw_md)
    cv.vline(x0 + 1, y0 + 2, y0 + 7, cw_lt)
    cv.rect(x0 + 3, y0 + 2, x0 + 4, y0 + 7, fill=md)
    cv.vline(x0 + 3, y0 + 3, y0 + 6, cr_lt)
    # Smart occupancy cyan LED pip on upper spine
    cv.set(x0 + 3, y0 + 2, cy)
    cv.set(x0 + 4, y0 + 2, pal.c("glass", 6))
    # Pedestal star-base legs at y0+8..y0+10
    cv.hline(x0 + 1, x0 + 6, y0 + 8, dk)
    cv.vline(x0 + 3, y0 + 8, y0 + 10, cr_lt)
    cv.vline(x0 + 4, y0 + 8, y0 + 10, cr_dk)
    cv.hline(x0 + 1, x0 + 6, y0 + 10, out)
    cv.set(x0 + 2, y0 + 10, cr_lt)
    cv.set(x0 + 5, y0 + 10, cr_dk)


def _draw_boardroom_chair_side(cv: PixelCanvas, pal: Palette, x0: int, y0: int, facing_east: bool) -> None:
    out = pal.c("kuro", 0)
    dk = pal.c("kuro", 1)
    md = pal.c("kuro", 2)
    cw_md = pal.c("coolwhite", 2)
    cw_lt = pal.c("coolwhite", 4)
    cr = pal.c("steel", 5)
    cy = pal.c("teal", 4)
    # 7x12 side head-of-table executive chair
    cv.chamfer_rect(x0, y0, x0 + 6, y0 + 9, cut=1, fill=md, outline=out)
    if facing_east:
        # Backrest on left (x0..x0+2), seat extending right (x0+3..x0+6)
        cv.rect(x0 + 1, y0 + 1, x0 + 2, y0 + 8, fill=cw_lt)
        cv.set(x0 + 1, y0 + 3, cy)
        cv.rect(x0 + 3, y0 + 3, x0 + 5, y0 + 7, fill=dk)
        cv.hline(x0 + 2, x0 + 5, y0 + 5, cr)
    else:
        # Backrest on right (x0+4..x0+5), seat extending left (x0+1..x0+3)
        cv.rect(x0 + 4, y0 + 1, x0 + 5, y0 + 8, fill=cw_md)
        cv.set(x0 + 5, y0 + 3, cy)
        cv.rect(x0 + 1, y0 + 3, x0 + 3, y0 + 7, fill=dk)
        cv.hline(x0 + 1, x0 + 4, y0 + 5, cr)
    # Pedestal base
    cv.vline(x0 + 3, y0 + 9, y0 + 11, cr)
    cv.hline(x0 + 1, x0 + 5, y0 + 11, out)


def draw_crp_conf(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 48, pal)
    out = pal.c("kuro", 0)
    tb_dk = pal.c("kuro", 1)
    tb_md = pal.c("kuro", 2)
    tb_top = pal.c("kuro", 3)
    tb_lit = pal.c("kuro", 4)

    st_dk = pal.c("steel", 2)
    st_md = pal.c("steel", 3)
    st_lt = pal.c("steel", 5)

    br_md = pal.c("yellow", 2)
    br_lt = pal.c("yellow", 3)
    br_hi = pal.c("yellow", 4)

    gl_0 = pal.c("glass", 0)
    gl_1 = pal.c("glass", 1)
    gl_3 = pal.c("glass", 3)
    gl_5 = pal.c("glass", 5)
    gl_6 = pal.c("glass", 6)
    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)
    cy_hi = pal.c("teal", 5)
    mg_hi = pal.c("pink", 4)

    # 1. North row of 3 smart chairs (drawn first so table overlaps them naturally)
    for cx0 in (14, 28, 42):
        _draw_boardroom_chair_north(cv, pal, cx0, 4)

    # 2. West & East head-of-table executive chairs
    _draw_boardroom_chair_side(cv, pal, 1, 18, facing_east=True)
    _draw_boardroom_chair_side(cv, pal, 56, 18, facing_east=False)

    # 3. Twin heavy conference table support columns underneath (y=30..38)
    for px0 in (16, 40):
        cv.rect(px0, 30, px0 + 7, 38, fill=tb_dk, outline=out)
        cv.vline(px0 + 1, 31, 37, st_md)
        cv.hline(px0 + 1, px0 + 6, 36, cy_md)

    # 4. Conference Table Front Apron (y=27..32, x=8..55)
    cv.chamfer_rect(8, 26, 55, 32, cut=3, fill=tb_dk, outline=out)
    cv.hline(11, 52, 29, st_dk)
    cv.hline(12, 51, 30, cy_md)
    cv.hline(22, 41, 30, cy_br)

    # 5. Conference Table 3/4 Top Plane (y=11..28, x=7..56, chamfered boat shape)
    cv.chamfer_rect(7, 11, 56, 28, cut=4, fill=tb_top, outline=out)
    # Top-left directional rim sheen & brushed brass inlay ring
    cv.hline(11, 48, 12, tb_lit)
    cv.line(8, 15, 11, 12, tb_lit)
    cv.chamfer_rect(10, 13, 53, 26, cut=3, fill=tb_md, outline=br_md)
    cv.hline(13, 44, 13, br_lt)

    # Individual recessed smart glass touchpads at all 8 seats
    for tx in (15, 29, 43):
        # North seat pads
        cv.rect(tx, 14, tx + 5, 15, fill=gl_1)
        cv.hline(tx + 1, tx + 4, 14, gl_3)
        # South seat pads
        cv.rect(tx, 24, tx + 5, 25, fill=gl_1)
        cv.hline(tx + 1, tx + 4, 25, gl_5)
    # Head seat pads (west & east)
    cv.rect(11, 18, 13, 21, fill=gl_1)
    cv.vline(12, 19, 20, gl_5)
    cv.rect(50, 18, 52, 21, fill=gl_1)
    cv.vline(51, 19, 20, gl_5)

    # --- GLOWING HOLOGRAPHIC CITY / SECTOR MAP CENTERPIECE (x=18..45, y=15..23) ---
    cv.rect(18, 16, 45, 23, fill=gl_0, outline=st_lt)
    # Holo perspective grid lines
    for gx in range(21, 44, 4):
        cv.vline(gx, 17, 22, gl_1)
    cv.hline(19, 44, 19, gl_1)
    cv.hline(19, 44, 21, cy_md)

    # Rising 3D holographic megacorp skyscraper wireframes projecting above table plane (y=13..22)
    towers = [
        (22, 16, 24, 21, cy_br, gl_5),
        (26, 14, 29, 21, cy_hi, gl_6),
        (31, 12, 34, 21, gl_5, gl_6),  # Tallest HQ spire!
        (36, 15, 38, 21, cy_br, cy_hi),
        (40, 17, 42, 21, cy_md, cy_br),
    ]
    for x0, y0, x1, y1, body_c, top_c in towers:
        cv.rect(x0, y0, x1, y1, fill=gl_3)
        cv.vline(x0, y0, y1, body_c)
        cv.hline(x0, x1, y0, top_c)
    # HQ spire antenna & tactical target beacons
    cv.set(32, 11, gl_6)
    cv.set(27, 14, br_hi)
    cv.set(39, 16, mg_hi)
    cv.hline(20, 43, 22, cy_br)

    # 6. South row of 3 smart chairs in foreground (overlapping lower table apron for 3/4 depth)
    for cx0 in (14, 28, 42):
        _draw_boardroom_chair_south(cv, pal, cx0, 33)

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w02-crp-sofa.png (48x32, 3x2, Class A)
#    로비 대기실 화이트 가죽 모듈 소파
# ---------------------------------------------------------------------------
def draw_crp_sofa(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    out_dk = pal.c("kuro", 1)
    out_lt = pal.c("coolwhite", 0)

    w_sp = pal.c("white", 6)       # Bright top highlight #fcfaf4
    w_top = pal.c("white", 5)      # Clean white leather top #f2eeea
    w_lt = pal.c("coolwhite", 4)   # Lit vertical cushion face #dde2e8
    w_md = pal.c("coolwhite", 3)   # Mid leather shade #c4cad6
    w_sh = pal.c("coolwhite", 2)   # Front apron shaded leather #a4acbe
    w_cr = pal.c("coolwhite", 1)   # Deep cushion crease #8088a0

    cr_dk = pal.c("steel", 2)
    cr_md = pal.c("steel", 4)
    cr_hi = pal.c("steel", 5)
    cr_sp = pal.c("steel", 6)
    cy_br = pal.c("teal", 4)

    # --- POLISHED CHROME SLED BASE & LEGS (y=24..29, x=3..44) ---
    # Continuous chrome rail under sofa
    cv.rect(3, 25, 44, 26, fill=cr_hi, outline=out_dk)
    cv.hline(4, 34, 25, cr_sp)
    # Left, center-support, and right chrome sled feet
    for fx0, fx1 in ((4, 7), (22, 25), (40, 43)):
        cv.rect(fx0, 26, fx1, 29, fill=cr_md, outline=out_dk)
        cv.vline(fx0 + 1, 26, 28, cr_sp)
    # Subtle cyber status accent pip centered on chrome rail
    cv.set(23, 25, cy_br)
    cv.set(24, 25, pal.c("glass", 6))

    # --- MAIN SOFA BODY SILHOUETTE (x=2..45, y=4..25) ---
    cv.chamfer_rect(2, 4, 45, 25, cut=1, fill=w_md, outline=out_lt)
    # Crisp dark anchor along bottom & lower sides so it grounds cleanly on floor
    cv.hline(3, 44, 25, out_dk)
    cv.vline(2, 16, 24, out_dk)
    cv.vline(45, 16, 24, out_dk)

    # 1. Backrest 3/4 Top Plane (x=3..44, y=5..8)
    cv.rect(3, 5, 44, 8, fill=w_top)
    cv.hline(4, 40, 5, w_sp)
    cv.hline(3, 44, 8, w_md)

    # 2. Backrest Inner Vertical Cushions (3 modular segments: x=8..18, 19..28, 29..39, y=9..14)
    cv.rect(8, 9, 39, 14, fill=w_lt)
    cv.hline(8, 39, 9, w_top)
    cv.hline(8, 39, 14, w_cr)
    # Vertical modular seams between the 3 cushions
    for sx in (18, 29):
        cv.vline(sx, 5, 24, w_cr)
        cv.vline(sx + 1, 9, 20, w_sp)

    # 3. Seat Cushions 3/4 Top Plane (x=8..39, y=15..20)
    cv.rect(8, 15, 39, 20, fill=w_top)
    for seg_x0, seg_x1 in ((8, 17), (19, 28), (30, 39)):
        cv.hline(seg_x0 + 1, seg_x1 - 1, 16, w_sp)
        cv.hline(seg_x0 + 1, seg_x1 - 1, 17, w_sp)
        # Subtle tailored leather tufting dimple in center of each seat module
        mid_x = (seg_x0 + seg_x1) // 2
        cv.set(mid_x, 18, w_md)
        cv.set(mid_x + 1, 18, w_lt)
    # Bullnose highlight lip at y=20 before front drop
    cv.hline(8, 39, 20, w_sp)

    # 4. Seat Cushions Shaded Front Vertical Apron (x=8..39, y=21..24)
    cv.rect(8, 21, 39, 24, fill=w_sh)
    cv.hline(8, 39, 21, w_md)
    cv.hline(8, 39, 24, w_cr)
    for sx in (18, 29):
        cv.vline(sx, 21, 24, w_cr)

    # 5. Left & Right Boxy Tuxedo Armrests (x=3..7 and x=40..44)
    # Left armrest (lit from top-left)
    cv.rect(3, 7, 7, 17, fill=w_sp)        # Armrest top face
    cv.vline(3, 7, 17, w_top)
    cv.vline(7, 8, 24, out_lt)             # Inner armrest seam
    cv.hline(3, 6, 18, w_lt)               # Armrest front bevel
    cv.rect(3, 19, 6, 24, fill=w_md)       # Armrest front vertical face
    cv.hline(3, 6, 24, w_cr)

    # Right armrest (slightly shaded)
    cv.rect(40, 7, 44, 17, fill=w_top)     # Armrest top face
    cv.hline(41, 43, 8, w_sp)
    cv.vline(40, 8, 24, w_cr)              # Inner armrest shadow seam
    cv.hline(41, 44, 18, w_md)             # Armrest front bevel
    cv.rect(41, 19, 44, 24, fill=w_sh)     # Armrest front vertical face
    cv.hline(41, 44, 24, w_cr)

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w02-crp-tree.png (32x48, 2x3, Class A)
#    실내 대형 화분 대나무·장식 수목 (layered leaf clusters, NEVER smooth oval)
# ---------------------------------------------------------------------------
def _stamp_leaf_cluster(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    seed: int,
    c_out: tuple[int, int, int, int],
    c_dk: tuple[int, int, int, int],
    c_md: tuple[int, int, int, int],
    c_lt: tuple[int, int, int, int],
    c_hi: tuple[int, int, int, int],
) -> None:
    """Stamp an irregular notched leaf bough with top-left directional shading."""
    pts: set[tuple[int, int]] = set()
    for y in range(cy - ry - 2, cy + ry + 3):
        for x in range(cx - rx - 2, cx + rx + 3):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            ang = math.atan2(dy, dx)
            # Deterministic jagged leaf-tuft lobe modulation (notched edges, never smooth oval!)
            lobe = 0.18 * math.sin(5.0 * ang + seed) + 0.14 * math.cos(7.0 * ang - seed * 1.7)
            if dx * dx + dy * dy <= (0.94 + lobe) ** 2:
                pts.add((x, y))

    # Add 2px pointed ficus leaf tips jutting outward
    tips = [
        (cx - rx - 1, cy - 1), (cx - rx, cy - 2),
        (cx + rx + 1, cy), (cx + rx, cy + 1),
        (cx - 2, cy - ry - 1), (cx + 2, cy - ry),
        (cx - 3, cy + ry + 1), (cx + 2, cy + ry + 1),
    ]
    for tx, ty in tips:
        pts.add((tx, ty))

    for x, y in pts:
        is_border = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # Directional light vector from top-left (-0.7, -0.8)
        lx = (x - cx) / max(1.0, float(rx))
        ly = (y - cy) / max(1.0, float(ry))
        lit = -0.65 * lx - 0.80 * ly
        if is_border:
            # Sun-kissed top-left rim uses deep green instead of heavy dark outline for crisp volume
            cv.set(x, y, c_dk if lit > 0.35 else c_out)
        else:
            if lit > 0.52:
                cv.set(x, y, c_hi)
            elif lit > 0.12:
                cv.set(x, y, c_lt)
            elif lit > -0.32:
                cv.set(x, y, c_md)
            else:
                cv.set(x, y, c_dk)

    # Extra crisp individual leaf-pair highlights on sun-facing upper-left quadrant
    for ox, oy in ((-rx // 2, -ry // 2), (-rx // 2 + 1, -ry // 2), (-1, -ry // 2 - 1), (0, -ry // 2)):
        if (cx + ox, cy + oy) in pts:
            cv.set(cx + ox, cy + oy, c_hi)


def draw_crp_tree(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, pal)
    out = pal.c("kuro", 0)
    p_dk = pal.c("kuro", 1)
    p_md = pal.c("kuro", 2)
    p_lt = pal.c("kuro", 3)
    p_hi = pal.c("kuro", 4)

    gd_md = pal.c("yellow", 2)
    gd_lt = pal.c("yellow", 3)
    gd_hi = pal.c("yellow", 4)
    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)

    soil_dk = pal.c("soil", 0)
    soil_md = pal.c("soil", 1)
    soil_lt = pal.c("soil", 2)

    wd_out = pal.c("wood", 0)
    wd_dk = pal.c("wood", 2)
    wd_md = pal.c("wood", 3)
    wd_lt = pal.c("wood", 4)
    wd_hi = pal.c("wood", 5)

    fl_out = pal.c("foliage", 0)
    fl_dk = pal.c("foliage", 2)
    fl_md = pal.c("foliage", 3)
    fl_lt = pal.c("foliage", 4)
    fl_br = pal.c("foliage", 5)
    fl_hi = pal.c("foliage", 6)

    # --- 1. SCULPTED BLACK CERAMIC ARCHITECTURAL PLANTER (x=5..26, y=31..46) ---
    # Tapered faceted planter silhouette (wider at rim y=31..35, tapering slightly to brass plinth y=45..46)
    for y in range(35, 45):
        t = (y - 35) // 5  # 0 for y=35..39, 1 for y=40..44
        lx, rx = 6 + t, 25 - t
        cv.set(lx, y, out)
        cv.set(rx, y, out)
        # 3 front architectural facets: left lit, center mid, right deep dark
        for x in range(lx + 1, rx):
            if x <= 10:
                cv.set(x, y, p_lt)
            elif x == 11:
                cv.set(x, y, p_hi)  # Crisp facet ridge highlight
            elif x <= 20:
                cv.set(x, y, p_md)
            elif x == 21:
                cv.set(x, y, out)   # Right facet crease
            else:
                cv.set(x, y, p_dk)

    # Recessed brass & cyan corporate badge strip on planter front (y=38..39)
    cv.hline(12, 19, 38, gd_lt)
    cv.set(13, 38, gd_hi)
    cv.hline(14, 17, 39, cy_br)

    # Brushed brass recessed base plinth (y=44..46, x=7..24)
    cv.rect(7, 44, 24, 46, fill=gd_md, outline=out)
    cv.hline(8, 17, 45, gd_lt)
    cv.set(9, 45, gd_hi)

    # 3/4 Top Rim & Mulch Bed of Planter (x=5..26, y=31..35)
    cv.chamfer_rect(5, 31, 26, 35, cut=2, fill=p_lt, outline=out)
    cv.hline(7, 23, 31, p_hi)
    # Dark pebble mulch bed + warm architectural uplight LED inside rim
    cv.rect(8, 32, 23, 34, fill=soil_dk)
    for sx, sy in ((9, 33), (11, 32), (14, 34), (18, 33), (21, 33), (22, 32)):
        cv.set(sx, sy, soil_md)
    cv.set(10, 33, gd_hi)   # Left warm uplight spot
    cv.set(20, 33, cy_md)   # Right cool accent spot
    cv.hline(7, 24, 35, out)

    # --- 2. BRAIDED ORNAMENTAL FICUS WOOD TRUNK & BRANCHES (y=19..34) ---
    # Main braided trunk emerging from soil (x=14..18, y=24..34)
    cv.rect(14, 24, 17, 33, fill=wd_md)
    cv.vline(13, 25, 33, wd_out)
    cv.vline(18, 25, 33, wd_out)
    cv.vline(14, 25, 33, wd_lt)
    cv.set(15, 27, wd_hi)
    cv.set(15, 30, wd_hi)
    cv.set(16, 29, wd_dk)
    # Left spreading branch -> lower-left bough
    cv.line(14, 26, 9, 21, wd_lt)
    cv.line(14, 27, 9, 22, wd_out)
    # Right spreading branch -> mid-right bough
    cv.line(17, 25, 22, 20, wd_md)
    cv.line(17, 26, 22, 21, wd_out)
    # Center upper trunk -> crown
    cv.vline(15, 16, 24, wd_lt)
    cv.vline(16, 16, 24, wd_dk)

    # --- 3. MULTI-TIERED CLUSTERED LEAF CANOPY (6 distinct boughs, sky gaps & ragged tips) ---
    # Back/deep shadow boughs drawn first
    _stamp_leaf_cluster(cv, 22, 19, 6, 4, 2, fl_out, pal.c("foliage", 1), fl_dk, fl_lt, fl_br)
    _stamp_leaf_cluster(cv, 10, 12, 6, 4, 5, fl_out, fl_dk, fl_md, fl_br, fl_hi)
    # Lower-left cascading bough (leaves visible trunk gap on lower right!)
    _stamp_leaf_cluster(cv, 8, 21, 5, 4, 1, fl_out, fl_dk, fl_lt, fl_br, fl_hi)
    # Upper-right mid bough
    _stamp_leaf_cluster(cv, 22, 12, 6, 4, 4, fl_out, fl_dk, fl_md, fl_lt, fl_br)
    # Top apex crown cluster
    _stamp_leaf_cluster(cv, 15, 7, 6, 4, 3, fl_out, fl_dk, fl_lt, fl_br, fl_hi)
    # Foreground center-left bright sun-lit bough
    _stamp_leaf_cluster(cv, 14, 15, 6, 4, 6, fl_out, fl_dk, fl_lt, fl_br, fl_hi)

    # Carve 2 crisp natural branch/sky notches so canopy silhouette reads unmistakably clustered
    cv.set(21, 15, wd_md)
    cv.set(20, 16, wd_dk)
    cv.set(11, 24, wd_lt)

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w02-crp-scan.png (32x48, 2x3, Class A)
#    전신 X선·무기 탐지 보안 아치 게이트
# ---------------------------------------------------------------------------
def draw_crp_scan(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, pal)
    out = pal.c("kuro", 0)
    bk_1 = pal.c("kuro", 1)
    bk_2 = pal.c("kuro", 2)
    bk_3 = pal.c("kuro", 3)

    wh_sh = pal.c("coolwhite", 2)
    wh_md = pal.c("coolwhite", 3)
    wh_lt = pal.c("coolwhite", 4)
    wh_hi = pal.c("coolwhite", 5)

    st_md = pal.c("steel", 3)
    st_lt = pal.c("steel", 5)

    cy_dk = pal.c("teal", 2)
    cy_md = pal.c("teal", 3)
    cy_br = pal.c("teal", 4)
    cy_hi = pal.c("glass", 6)
    gr_hi = pal.c("green", 4)
    am_br = pal.c("yellow", 3)
    am_hi = pal.c("yellow", 4)

    # --- 1. WALKTHROUGH THRESHOLD SENSOR MAT (drawn first at y=38..45, x=7..24) ---
    cv.chamfer_rect(7, 38, 24, 45, cut=1, fill=bk_2, outline=out)
    cv.rect(9, 39, 22, 43, fill=bk_1)
    # Glowing cyan shoe-placement brackets on floor pad
    for fx in (12, 17):
        cv.vline(fx, 40, 42, cy_br)
        cv.vline(fx + 2, 40, 42, cy_md)
        cv.set(fx + 1, 40, cy_hi)
    # Beveled front safety ramp (y=44) with yellow hazard ticks
    cv.hline(8, 23, 44, bk_3)
    for hx in range(9, 23, 3):
        cv.set(hx, 44, am_br)

    # --- 2. LEFT & RIGHT ARMORED VERTICAL SCANNER PILLARS (y=14..46) ---
    # Left pillar (x=2..9, sun-lit from top-left)
    cv.rect(2, 14, 9, 46, fill=wh_lt, outline=out)
    cv.vline(3, 15, 44, wh_hi)
    cv.vline(4, 15, 44, wh_lt)
    # Black carbon-steel inner X-ray emitter liner on x=7..8
    cv.rect(7, 15, 8, 43, fill=bk_1)
    # Horizontal armor panel seam lines
    for sy in (22, 30, 38):
        cv.hline(3, 6, sy, wh_sh)
    # Vertical array of X-ray / millimeter-wave cyan emitter nodes along inner portal edge
    for ey in range(18, 39, 4):
        cv.set(8, ey, cy_hi)
        cv.set(7, ey, cy_br)
        cv.set(9, ey, cy_md)
    # Armored black rubberized base bumper (y=42..46)
    cv.rect(2, 42, 9, 46, fill=bk_2, outline=out)
    cv.hline(3, 8, 43, bk_3)
    cv.set(4, 44, am_hi)
    cv.set(6, 44, am_br)

    # Right pillar (x=22..29, slightly shaded)
    cv.rect(22, 14, 29, 46, fill=wh_md, outline=out)
    cv.vline(25, 15, 44, wh_lt)
    cv.vline(28, 15, 44, wh_sh)
    # Black carbon-steel inner X-ray receiver liner on x=23..24
    cv.rect(23, 15, 24, 43, fill=bk_1)
    for sy in (22, 30, 38):
        cv.hline(25, 28, sy, wh_sh)
    for ey in range(18, 39, 4):
        cv.set(23, ey, cy_hi)
        cv.set(24, ey, cy_br)
        cv.set(22, ey, cy_md)
    # Armored black rubberized base bumper (y=42..46)
    cv.rect(22, 42, 29, 46, fill=bk_1, outline=out)
    cv.hline(23, 28, 43, bk_2)
    cv.set(25, 44, am_br)
    cv.set(27, 44, am_br)

    # --- 3. ARMORED OVERHEAD CROSS-ARCH HEADER (x=2..29, y=2..15) ---
    # Note: Portal interior (x=10..21, y=16..37) remains strictly transparent (alpha=0)!
    cv.chamfer_rect(2, 2, 29, 15, cut=2, fill=wh_lt, outline=out)
    # 3/4 Top Roof Deck (y=3..7)
    cv.rect(4, 3, 27, 7, fill=wh_hi)
    cv.hline(4, 27, 7, wh_md)
    # Top recessed cooling vents / sensor module on roof
    cv.rect(9, 4, 22, 6, fill=bk_2)
    for vx in range(11, 21, 2):
        cv.vline(vx, 4, 6, st_md)
    cv.set(10, 5, st_lt)

    # Front Armored Fascia & Status Light Bar (y=8..15)
    cv.hline(3, 28, 8, out)
    cv.rect(3, 9, 28, 14, fill=wh_md)
    cv.vline(3, 9, 14, wh_hi)
    # Dark recessed status visor across arch front (x=5..26, y=9..13)
    cv.rect(5, 9, 26, 13, fill=bk_1, outline=out)
    # Glowing Status Light Bar: Green/Cyan CLEAR bar + Amber active scan pulse
    cv.hline(7, 13, 11, gr_hi)
    cv.hline(14, 20, 11, cy_hi)
    cv.hline(7, 20, 10, cy_br)
    cv.rect(22, 10, 24, 11, fill=am_hi)
    # Underside beveled ceiling of walkthrough portal (x=9..22, y=14..15)
    cv.rect(9, 14, 22, 15, fill=bk_2, outline=out)
    cv.hline(11, 20, 14, cy_dk)
    cv.set(15, 14, cy_br)
    cv.set(16, 14, cy_br)

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w02-crp-elev.png (32x48, 2x3, Class A)
#    금속 프레임 홀로 층표시 엘리베이터 콘솔
# ---------------------------------------------------------------------------
def draw_crp_elev(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, pal)
    out = pal.c("kuro", 0)
    dk_1 = pal.c("kuro", 1)
    dk_2 = pal.c("kuro", 2)
    dk_3 = pal.c("kuro", 3)

    st_1 = pal.c("steel", 1)
    st_2 = pal.c("steel", 2)
    st_3 = pal.c("steel", 3)
    st_4 = pal.c("steel", 4)
    st_5 = pal.c("steel", 5)
    st_6 = pal.c("steel", 6)

    br_2 = pal.c("yellow", 2)
    br_3 = pal.c("yellow", 3)
    br_4 = pal.c("yellow", 4)
    br_5 = pal.c("yellow", 5)

    gl_0 = pal.c("glass", 0)
    gl_1 = pal.c("glass", 1)
    gl_4 = pal.c("glass", 4)
    gl_6 = pal.c("glass", 6)
    cy_3 = pal.c("teal", 3)
    cy_4 = pal.c("teal", 4)
    cy_5 = pal.c("teal", 5)
    am_4 = pal.c("orange", 4)

    # --- 1. BEVELED FLOOR BASEPLATE (x=5..26, y=41..46) ---
    cv.chamfer_rect(5, 41, 26, 46, cut=2, fill=dk_2, outline=out)
    cv.hline(7, 24, 42, st_4)
    cv.hline(8, 19, 42, st_5)
    cv.hline(7, 24, 45, dk_1)
    cv.hline(11, 20, 44, cy_3)

    # --- 2. LOWER ARMORED PEDESTAL SHAFT (x=7..24, y=31..42) ---
    cv.rect(7, 31, 24, 42, fill=st_2, outline=out)
    cv.vline(8, 32, 41, st_4)
    cv.vline(9, 32, 41, st_3)
    cv.vline(23, 32, 41, st_1)
    # Recessed dark service panel & vertical cyan fiber-optic seam
    cv.rect(11, 33, 20, 40, fill=dk_1, outline=out)
    cv.vline(15, 34, 39, cy_3)
    cv.vline(16, 34, 39, cy_4)
    cv.hline(12, 19, 34, br_2)

    # --- 3. PROJECTING 3/4 SLOPED BIOMETRIC PALM CONTROL DECK (x=5..26, y=23..31) ---
    cv.chamfer_rect(5, 23, 26, 31, cut=1, fill=st_4, outline=out)
    # Sloped top plane (y=24..29) lit from top-left
    cv.rect(6, 24, 25, 29, fill=st_5)
    cv.hline(6, 24, 24, st_6)
    cv.vline(6, 24, 29, st_6)
    # Front bevel lip of control shelf (y=30)
    cv.hline(6, 25, 30, br_3)
    cv.hline(7, 18, 30, br_4)

    # Biometric Palm Scanner Pad on left-center of control deck (x=8..17, y=25..29)
    cv.rect(8, 25, 17, 29, fill=gl_0, outline=dk_1)
    # Glowing cyan palm/hand scan silhouette & laser scan line
    cv.rect(11, 26, 14, 28, fill=cy_3)
    cv.hline(10, 15, 27, gl_6)  # Active horizontal laser sweep across palm pad
    cv.set(11, 26, cy_5)
    cv.set(13, 26, cy_5)
    cv.set(14, 28, cy_4)

    # UP / VIP Call Buttons on right of control deck (x=19..23, y=25..29)
    cv.rect(19, 25, 23, 29, fill=dk_1)
    cv.rect(20, 26, 22, 26, fill=cy_5)  # Glowing UP button
    cv.set(21, 25, gl_6)
    cv.rect(20, 28, 22, 28, fill=am_4)  # Amber VIP/DOWN button

    # --- 4. UPPER METALLIC FRAME & HOLO FLOOR DISPLAY (x=6..25, y=3..23) ---
    # 3/4 Top Cap of Kiosk Pillar (x=6..25, y=3..8)
    cv.chamfer_rect(6, 3, 25, 8, cut=2, fill=st_5, outline=out)
    cv.hline(8, 22, 4, st_6)
    cv.hline(8, 23, 5, st_5)
    # Top beacon bar
    cv.hline(11, 20, 6, dk_1)
    cv.hline(12, 19, 6, cy_4)
    cv.set(14, 6, gl_6)
    cv.set(15, 6, gl_6)

    # Metallic Display Housing Frame (x=6..25, y=8..23)
    cv.rect(6, 8, 25, 23, fill=st_3, outline=out)
    cv.vline(7, 9, 22, st_5)
    cv.vline(24, 9, 22, st_1)
    # Brushed brass inner bezel around holo screen
    cv.rect(8, 9, 23, 22, fill=dk_1, outline=br_3)
    cv.hline(8, 19, 9, br_4)

    # Deep dark-glass holographic floor display screen (x=9..22, y=10..21)
    cv.rect(9, 10, 22, 21, fill=gl_0)
    cv.hline(10, 21, 10, gl_1)

    # Glowing upward chevron arrow on left of display (x=10..14, y=13..17)
    cv.set(12, 12, gl_6)
    cv.hline(11, 13, 13, cy_5)
    cv.set(10, 14, cy_4)
    cv.set(12, 14, gl_6)
    cv.set(14, 14, cy_4)
    cv.vline(12, 15, 18, cy_5)

    # Crisp glowing gold floor digits "98" on right of display (executive penthouse!)
    # Digit '9' at x=16..18, y=12..16
    cv.rect(16, 12, 18, 14, fill=None, outline=br_5)
    cv.vline(18, 12, 16, br_4)
    cv.hline(16, 18, 16, br_4)
    # Digit '8' at x=20..21 -> let's use 3px wide at x=19..21? Wait: leave 1px gap: '9' at 15..17, '8' at 19..21!
    # Re-draw screen right half cleanly so digits have crisp 1px spacing:
    cv.rect(15, 11, 22, 18, fill=gl_0)
    # '9' at x=15..17, y=12..16
    cv.hline(15, 17, 12, br_5)
    cv.hline(15, 17, 14, br_4)
    cv.hline(15, 17, 16, br_3)
    cv.set(15, 13, br_5)
    cv.set(17, 13, br_4)
    cv.set(17, 15, br_4)
    # '8' at x=19..21, y=12..16
    cv.hline(19, 21, 12, br_5)
    cv.hline(19, 21, 14, br_4)
    cv.hline(19, 21, 16, br_3)
    cv.set(19, 13, br_5)
    cv.set(21, 13, br_4)
    cv.set(19, 15, br_4)
    cv.set(21, 15, br_3)

    # Bottom holo floor-progress bar inside screen (y=19..20)
    cv.hline(10, 21, 19, gl_4)
    cv.hline(10, 18, 20, cy_4)
    cv.set(18, 20, gl_6)

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w02-crp-inlay.png (48x32, 3x2, Class C, decal=true)
#     대리석 금빛 기하학 로비 문양(바닥) — Walkable flush dark marble + gold/cyan inlay
# ---------------------------------------------------------------------------
def draw_crp_inlay(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    m_edge = pal.c("kuro", 0)
    m_dk = pal.c("kuro", 1)
    m_md = pal.c("kuro", 2)
    m_vein = pal.c("kuro", 3)
    m_glint = pal.c("tile", 1)

    gd_dk = pal.c("yellow", 1)
    gd_md = pal.c("yellow", 2)
    gd_lt = pal.c("yellow", 3)
    gd_hi = pal.c("yellow", 4)

    cy_dk = pal.c("teal", 1)
    cy_md = pal.c("teal", 2)
    cy_lt = pal.c("teal", 3)
    cy_hi = pal.c("glass", 4)

    # Walkable flush octagonal/chamfered marble medallion (x=1..46, y=1..30, cut=5)
    cv.chamfer_rect(1, 1, 46, 30, cut=5, fill=m_dk, outline=m_edge)
    # Outer flush brushed-brass frame (inset by 1px)
    cv.chamfer_rect(2, 2, 45, 29, cut=4, fill=m_dk, outline=gd_md)
    # Top-left brass sheen along flush frame
    cv.hline(6, 36, 2, gd_lt)
    cv.line(2, 6, 6, 2, gd_lt)
    cv.vline(2, 6, 22, gd_lt)

    # Inner dark marble field with subtle polished diagonal marble veining
    cv.chamfer_rect(4, 4, 43, 27, cut=3, fill=m_dk, outline=m_md)
    veins = [
        (7, 6, 13, 10), (10, 21, 16, 25), (31, 6, 38, 11), (33, 20, 40, 25),
        (18, 5, 22, 8), (25, 23, 30, 26),
    ]
    for x0, y0, x1, y1 in veins:
        cv.line(x0, y0, x1, y1, m_md)
        cv.set((x0 + x1) // 2, (y0 + y1) // 2, m_vein)
    for gx, gy in ((8, 7), (35, 8), (13, 23), (37, 23)):
        cv.set(gx, gy, m_glint)

    # Corner Art-Deco geometric gold brackets inside the 4 corners
    for cx0, dx in ((5, 1), (42, -1)):
        for cy0, dy in ((5, 1), (26, -1)):
            cv.hline(cx0, cx0 + 4 * dx, cy0, gd_md)
            cv.vline(cx0, cy0, cy0 + 3 * dy, gd_md)
            cv.set(cx0 + 2 * dx, cy0 + 2 * dy, cy_md)

    # Foreshortened 3/4 corporate diamond/hex emblem in center (2:1 aspect ratio: rx=14, ry=8)
    # Outer gold geometric lozenge (cx=23.5, cy=15.5)
    pts_top_l = (19, 7)
    pts_top_r = (28, 7)
    pts_mid_l = (9, 15)
    pts_mid_l2 = (9, 16)
    pts_mid_r = (38, 15)
    pts_mid_r2 = (38, 16)
    pts_bot_l = (19, 24)
    pts_bot_r = (28, 24)

    cv.hline(19, 28, 7, gd_hi)
    cv.hline(19, 28, 24, gd_md)
    cv.line(*pts_top_l, *pts_mid_l, gd_hi)
    cv.line(*pts_top_r, *pts_mid_r, gd_lt)
    cv.line(*pts_mid_l2, *pts_bot_l, gd_lt)
    cv.line(*pts_mid_r2, *pts_bot_r, gd_md)
    cv.set(9, 15, gd_hi)
    cv.set(9, 16, gd_lt)
    cv.set(38, 15, gd_lt)
    cv.set(38, 16, gd_md)

    # Horizontal corporate wing inlays extending left & right from central lozenge
    cv.hline(5, 12, 14, gd_lt)
    cv.hline(6, 11, 16, gd_md)
    cv.hline(7, 12, 18, gd_dk)
    cv.hline(35, 42, 14, gd_lt)
    cv.hline(36, 41, 16, gd_md)
    cv.hline(35, 40, 18, gd_dk)

    # Flush inlaid cyan fiber-optic circuit ring & inner golden diamond core
    cv.chamfer_rect(16, 10, 31, 21, cut=4, fill=cy_dk, outline=cy_lt)
    cv.hline(20, 27, 10, cy_hi)
    cv.chamfer_rect(19, 12, 28, 19, cut=3, fill=m_dk, outline=gd_lt)
    cv.hline(22, 25, 12, gd_hi)
    # Central corporate star / core jewel
    cv.rect(22, 14, 25, 17, fill=cy_md)
    cv.hline(22, 25, 15, cy_lt)
    cv.set(23, 15, cy_hi)
    cv.set(24, 15, gd_hi)
    cv.set(23, 16, gd_lt)
    cv.set(24, 16, cy_lt)

    return cv


# ---------------------------------------------------------------------------
# Batch manifest & 5x2 preview_4x.png builder (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[Palette], PixelCanvas]]] = [
    ("cp-w02-crp-desk.png", 64, 32, "Class A", draw_crp_desk),
    ("cp-w02-crp-gate.png", 48, 32, "Class A", draw_crp_gate),
    ("cp-w02-crp-logo.png", 48, 48, "Class A", draw_crp_logo),
    ("cp-w02-crp-exec.png", 64, 32, "Class A", draw_crp_exec),
    ("cp-w02-crp-conf.png", 64, 48, "Class A", draw_crp_conf),
    ("cp-w02-crp-sofa.png", 48, 32, "Class A", draw_crp_sofa),
    ("cp-w02-crp-tree.png", 32, 48, "Class A", draw_crp_tree),
    ("cp-w02-crp-scan.png", 32, 48, "Class A", draw_crp_scan),
    ("cp-w02-crp-elev.png", 32, 48, "Class A", draw_crp_elev),
    ("cp-w02-crp-inlay.png", 48, 32, "Class C decal", draw_crp_inlay),
]


def build_preview_4x(saved_paths: list[tuple[Path, str]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (sp, cls_label) in enumerate(saved_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Stage card
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(36, 36, 54, 255),
            outline=(72, 78, 104, 255),
        )
        # Checkerboard stage area for 4x sprite
        st_x0, st_y0, st_x1, st_y1 = x0 + 12, y0 + 28, x0 + cell_w - 13, y0 + cell_h - 13
        tile = 12
        for ty in range(st_y0, st_y1, tile):
            for tx in range(st_x0, st_x1, tile):
                even = ((tx - st_x0) // tile + (ty - st_y0) // tile) % 2 == 0
                fill_c = (44, 46, 66, 255) if even else (38, 40, 58, 255)
                draw.rectangle([tx, ty, min(tx + tile - 1, st_x1), min(ty + tile - 1, st_y1)], fill=fill_c)
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], outline=(62, 68, 92, 255))

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        header = f"{idx + 1}. {sp.stem} ({w}x{h}, {cls_label})"
        draw.text((x0 + 12, y0 + 11), header[:40], fill=(228, 234, 246, 255))

        # 4x NEAREST centered in main stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px4 = st_x0 + ((st_x1 - st_x0) - im4.width) // 2
        py4 = st_y0 + ((st_y1 - st_y0) - im4.height) // 2
        sheet.alpha_composite(im4, (px4, py4))

        # 1x inset box in top-right corner of stage
        in_w, in_h = w + 10, h + 16
        ix0 = st_x1 - in_w - 4
        iy0 = st_y0 + 4
        draw.rectangle(
            [ix0, iy0, ix0 + in_w, iy0 + in_h],
            fill=(26, 28, 42, 255),
            outline=(92, 138, 168, 255),
        )
        draw.text((ix0 + 3, iy0 + 1), "1x", fill=(164, 220, 192, 255))
        sheet.alpha_composite(im, (ix0 + 5, iy0 + 12))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    pal = Palette(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[Path, str]] = []
    for fname, exp_w, exp_h, cls_label, builder in ITEMS:
        cv = builder(pal)
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / fname
        cv.save(out_p)
        saved.append((out_p, cls_label))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(saved, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
