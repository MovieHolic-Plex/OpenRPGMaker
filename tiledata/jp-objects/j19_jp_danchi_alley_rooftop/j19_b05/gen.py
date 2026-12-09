#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for batch j19_b05.

Theme: 일본 원룸·자취방(One-room) 가구·생활 소품 (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic top-down RPG view (top-left light, zero isometric tilt, unmanned).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class Palette:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[tuple[int, int, int, int]]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, colors in raw["ramps"].items():
            ramp_rgba = [hex_to_rgba(c) for c in colors]
            self.ramps[name] = ramp_rgba
            for r, g, b, _ in ramp_rgba:
                if (r, g, b) != (0, 0, 0):
                    self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        idx_clamped = max(0, min(len(arr) - 1, idx))
        rgba = arr[idx_clamped]
        assert rgba[:3] != (0, 0, 0), f"Pure black forbidden: {ramp}[{idx}]"
        return rgba


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int, pal: Palette) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.pal = pal
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
        rounded: bool = False,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        if rounded:
            self.hline(x0 + 1, x1 - 1, y0, outline)
            self.hline(x0 + 1, x1 - 1, y1, outline)
            self.vline(x0, y0 + 1, y1 - 1, outline)
            self.vline(x1, y0 + 1, y1 - 1, outline)
        else:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, rounded: bool = True) -> None:
        """Opaque grounded floor drop shadow (only draws on transparent pixels)."""
        sh_outer = self.pal.c("concrete", 1)
        sh_core = self.pal.c("pavement", 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if rounded and (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if self.get(x, y)[3] == 0:
                    is_edge = x == x0 or x == x1 or y == y0 or y == y1
                    self.px(x, y, sh_outer if is_edge else sh_core)

    def save(self, out_path: Path) -> None:
        # Strict pre-save verification: locked palette, binary alpha, no pure black
        alphas = set(np.unique(self.buf[:, :, 3]).tolist())
        assert alphas.issubset({0, 255}), f"Binary alpha violation in {out_path.name}: {alphas}"
        opaque_ys, opaque_xs = np.where(self.buf[:, :, 3] == 255)
        assert len(opaque_ys) > 0, f"Empty sprite {out_path.name}"
        for y, x in zip(opaque_ys.tolist(), opaque_xs.tolist()):
            rgb = (int(self.buf[y, x, 0]), int(self.buf[y, x, 1]), int(self.buf[y, x, 2]))
            assert rgb != (0, 0, 0), f"Pure black pixel at ({x},{y}) in {out_path.name}"
            assert rgb in self.pal.allowed_rgb, f"Palette violation {rgb} at ({x},{y}) in {out_path.name}"
        Image.fromarray(self.buf, mode="RGBA").save(out_path)


# ---------------------------------------------------------------------------
# 1. jp-j19-room-low-table (3x2 = 48x32, Class A)
#    자취방 접이식 좌식 테이블·노트북
# ---------------------------------------------------------------------------
def draw_room_low_table(pal: Palette) -> Canvas:
    cv = Canvas(3, 2, pal)
    c = pal.c

    # Ground contact shadow linking all 4 legs
    cv.shadow_rect(6, 25, 43, 29, rounded=True)
    cv.shadow_rect(41, 22, 44, 28, rounded=True)

    # Rear folding legs (tucked higher & shaded)
    for lx in (9, 36):
        cv.rect(lx, 21, lx + 2, 25, c("wood", 2))
        cv.vline(lx, 21, 25, c("wood", 1))
        cv.vline(lx + 2, 21, 25, c("wood", 1))
        cv.hline(lx, lx + 2, 25, c("wood", 1))
        cv.px(lx + 1, 22, c("steel", 3))  # folding hinge pin

    # Front folding legs (brighter oak, descending lower)
    for lx in (5, 39):
        cv.rect(lx, 21, lx + 3, 28, c("cedar", 4))
        cv.vline(lx, 21, 28, c("wood", 1))
        cv.vline(lx + 3, 21, 28, c("wood", 1))
        cv.hline(lx, lx + 3, 28, c("wood", 1))
        cv.vline(lx + 1, 22, 27, c("cedar", 5))  # left-lit bevel
        cv.vline(lx + 2, 22, 27, c("cedar", 3))
        cv.px(lx + 2, 22, c("steel", 5))  # metal folding brace

    # Low table 3/4 oak top plane (x=3..44, y=8..20, 12px deep) + 2px front apron (y=20..21)
    cv.box(3, 8, 44, 21, outline=c("wood", 1), fill=c("cedar", 5), rounded=True)
    # Warm top-left sunlit oak sheen & horizontal plank grain
    for y in range(9, 19):
        for x in range(4, 44):
            tone = 6 if (x + y * 2 < 46) else 5
            if (y in (12, 16)) and (x % 9 != 0):
                tone = 4  # subtle oak plank seam
            elif (x * 5 + y * 11) % 19 == 0:
                tone = max(4, tone - 1)
            cv.px(x, y, c("cedar", tone))

    # Crisp 1px front bevel highlight + 2px front apron + underside shadow
    cv.hline(4, 43, 19, c("cream", 5))
    cv.hline(4, 43, 20, c("cedar", 3))
    cv.hline(4, 43, 21, c("wood", 2))
    cv.hline(5, 42, 22, c("wood", 1))

    # --- Prop 1: Open silver laptop (x=10..26, y=3..17) ---
    # Contact shadow on oak tabletop
    cv.rect(11, 16, 27, 17, c("cedar", 3))
    # Slim upright screen (Class B sub-part: 1px slim top bezel!)
    cv.box(10, 3, 25, 11, outline=c("kuro", 1), fill=c("glass", 5))
    cv.hline(11, 24, 3, c("steel", 5))  # slim silver lid top rim
    cv.hline(11, 24, 4, c("blue", 3))  # OS top bar
    # Open code/document window on laptop display
    cv.rect(12, 5, 21, 9, c("white", 6))
    cv.hline(13, 18, 6, c("blue", 4))
    cv.hline(13, 20, 7, c("coolwhite", 2))
    cv.hline(13, 17, 8, c("coolwhite", 2))
    # Screen right widgets & diagonal gloss
    cv.rect(22, 6, 23, 8, c("teal", 4))
    cv.px(12, 5, c("white", 6))
    cv.px(24, 10, c("glass", 6))
    # Hinge bar
    cv.hline(12, 23, 11, c("steel", 2))
    # Keyboard base deck in 3/4 view (y=12..16)
    cv.rect(10, 12, 26, 15, c("coolwhite", 4))
    cv.vline(10, 12, 15, c("steel", 2))
    cv.vline(26, 12, 15, c("steel", 2))
    cv.hline(11, 25, 12, c("coolwhite", 5))
    cv.hline(10, 26, 16, c("steel", 2))
    # Chiclet dark keyboard grid
    for ky in (13, 14):
        for kx in range(12, 25):
            cv.px(kx, ky, c("kuro", 2) if (kx + ky) % 2 == 0 else c("steel", 3))
    # Trackpad
    cv.rect(16, 15, 20, 15, c("coolwhite", 3))

    # --- Prop 2: Ceramic coffee mug (x=29..34, y=9..15) ---
    cv.hline(29, 34, 15, c("cedar", 3))  # mug contact shadow
    cv.rect(29, 10, 33, 14, c("teal", 4))
    cv.vline(29, 10, 14, c("teal", 1))
    cv.vline(33, 10, 14, c("teal", 1))
    cv.hline(29, 33, 14, c("teal", 1))
    cv.vline(30, 11, 13, c("teal", 5))  # specular highlight
    cv.vline(32, 11, 13, c("teal", 3))
    # Handle on right
    cv.px(34, 11, c("teal", 2))
    cv.px(34, 12, c("teal", 4))
    cv.px(34, 13, c("teal", 2))
    # Elliptical top rim + dark coffee inside
    cv.hline(29, 33, 9, c("white", 5))
    cv.hline(30, 32, 10, c("wood", 1))
    cv.px(29, 10, c("white", 4))
    cv.px(33, 10, c("white", 3))

    # --- Prop 3: Campus notebook & pen (x=35..42, y=13..18) ---
    cv.box(35, 13, 40, 17, outline=c("navy", 1), fill=c("blue", 4))
    cv.vline(35, 13, 17, c("kuro", 1))  # dark binding spine
    cv.hline(37, 39, 14, c("white", 6))  # cover label
    cv.hline(36, 40, 17, c("white", 5))  # bottom paper block thickness
    cv.hline(36, 40, 18, c("cedar", 3))
    # Slim pen beside notebook
    cv.vline(42, 13, 17, c("kuro", 2))
    cv.px(42, 13, c("steel", 5))
    cv.px(42, 17, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j19-room-futon-bed (3x3 = 48x48, Class A)
#    원룸 바닥에 편 단정한 1인용 이불
# ---------------------------------------------------------------------------
def draw_room_futon_bed(pal: Palette) -> Canvas:
    cv = Canvas(3, 3, pal)
    c = pal.c

    # Ground shadow beneath & to bottom-right of futon
    cv.shadow_rect(7, 42, 42, 46, rounded=True)
    cv.shadow_rect(39, 8, 42, 45, rounded=True)

    # Under-mattress (shikibuton, x=7..40, y=6..44) — strict parallel vertical edges
    cv.box(7, 6, 40, 44, outline=c("kinari", 1), fill=c("kinari", 5), rounded=True)
    # Exposed white fitted head sheet (y=7..16)
    for y in range(7, 16):
        for x in range(8, 40):
            tone = 6 if (x + y < 34) else 5
            cv.px(x, y, c("white", tone))
    # Visible thick front mattress roll peeking below duvet (y=42..44)
    cv.hline(8, 39, 42, c("kinari", 4))
    cv.hline(8, 39, 43, c("kinari", 3))
    cv.hline(8, 39, 44, c("kinari", 1))

    # Plump pillow (makura, x=14..33, y=4..13)
    cv.hline(14, 33, 13, c("coolwhite", 2))  # pillow shadow on head sheet
    cv.box(14, 4, 33, 12, outline=c("coolwhite", 1), fill=c("white", 5), rounded=True)
    cv.hline(15, 32, 5, c("white", 6))
    cv.vline(15, 5, 10, c("white", 6))
    # Soft center head indentation
    cv.rect(18, 7, 29, 9, c("white", 4))
    cv.hline(19, 28, 8, c("coolwhite", 4))
    cv.hline(19, 28, 9, c("white", 6))
    # Front 2px thickness of pillow
    cv.hline(15, 32, 11, c("coolwhite", 3))

    # Crisp white folded-back top-sheet collar (eri-kabaa, x=6..41, y=15..20)
    cv.box(6, 15, 41, 20, outline=c("coolwhite", 1), fill=c("white", 5), rounded=True)
    cv.hline(7, 40, 16, c("white", 6))
    cv.hline(7, 40, 17, c("white", 6))
    cv.hline(7, 40, 19, c("coolwhite", 4))
    # Subtle fold creases on white collar
    for cx in (13, 23, 33):
        cv.px(cx, 18, c("coolwhite", 3))
        cv.px(cx + 1, 19, c("coolwhite", 3))

    # Navy quilt duvet (kakebuton, x=6..41, y=20..42) with plush 4px front loft
    cv.box(6, 20, 41, 42, outline=c("navy", 0), fill=c("navy", 3), rounded=True)
    cv.hline(7, 40, 20, c("navy", 1))  # shadow tuck under white collar

    # Sunlit top-left quilted loft & stitched grid squares on duvet top plane (y=21..38)
    for y in range(21, 39):
        for x in range(7, 41):
            # Soft diagonal fabric loft waves from top-left light
            d = (x - 7) + (y - 21) * 1.2
            if d < 18:
                tone = 4
            elif d < 36:
                tone = 3
            else:
                tone = 2
            # Gentle diagonal fold highlight ridge
            if 15 <= (x + y - 21) <= 18 or 29 <= (x + y - 21) <= 31:
                tone = min(5, tone + 1)
            # Quilted square seam channels every 7px
            if (x - 9) % 7 == 0 or (y - 23) % 6 == 0:
                tone = max(1, tone - 1)
            cv.px(x, y, c("navy", tone))

    # Sashiko stitch tuft knots at quilt intersections
    for qy in (23, 29, 35):
        for qx in (16, 23, 30, 37):
            if qx < 39:
                cv.px(qx, qy, c("blue", 5))
                cv.px(qx, qy + 1, c("navy", 1))

    # Plump 4px 3/4 front duvet roll thickness (y=39..42)
    cv.hline(7, 40, 38, c("navy", 4))  # top-front rounded roll crest
    cv.hline(8, 26, 38, c("navy", 5))  # sunlit left crest
    cv.hline(7, 40, 39, c("navy", 3))
    cv.hline(7, 40, 40, c("navy", 2))
    cv.hline(7, 40, 41, c("navy", 1))
    cv.hline(8, 39, 42, c("navy", 0))

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j19-room-mini-fridg (2x3 = 32x48, Class A)
#    자취방 2단 소형 냉장고+전자레인지 (+전기포트)
# ---------------------------------------------------------------------------
def draw_room_mini_fridg(pal: Palette) -> Canvas:
    cv = Canvas(2, 3, pal)
    c = pal.c

    # Ground shadow
    cv.shadow_rect(4, 43, 29, 46, rounded=True)
    cv.shadow_rect(26, 20, 29, 45, rounded=True)

    # --- Lower unit: 2-door compact white refrigerator (x=4..27, y=16..45) ---
    # Leveling feet
    cv.rect(5, 44, 7, 45, c("kuro", 2))
    cv.rect(24, 44, 26, 45, c("kuro", 2))

    # 3/4 Refrigerator top plane (y=16..21, 6px deep, visible around microwave)
    cv.box(4, 16, 27, 21, outline=c("coolwhite", 0), fill=c("coolwhite", 3))
    cv.hline(5, 26, 17, c("coolwhite", 4))
    cv.hline(5, 26, 20, c("coolwhite", 4))
    cv.hline(5, 26, 21, c("white", 6))  # crisp front rim

    # Upper freezer door (y=22..31)
    cv.box(4, 22, 27, 31, outline=c("coolwhite", 0), fill=c("white", 5))
    cv.hline(5, 26, 22, c("coolwhite", 2))  # top bevel separation under rim
    cv.vline(5, 23, 30, c("white", 6))
    cv.vline(6, 23, 30, c("white", 6))
    cv.vline(25, 23, 30, c("coolwhite", 4))
    cv.vline(26, 23, 30, c("coolwhite", 3))
    # Recessed horizontal pocket handle at bottom of freezer door
    cv.hline(8, 23, 29, c("coolwhite", 1))
    cv.hline(8, 23, 30, c("coolwhite", 3))
    # Cute magnets & yellow sticky note on freezer door
    cv.rect(8, 24, 9, 25, c("red", 4))
    cv.px(8, 24, c("red", 5))
    cv.rect(11, 24, 14, 27, c("yellow", 5))
    cv.hline(12, 13, 25, c("orange", 3))
    cv.px(16, 24, c("blue", 4))
    # Rubber door gasket seam
    cv.hline(4, 27, 31, c("steel", 2))

    # Lower refrigerator main door (y=32..44)
    cv.box(4, 32, 27, 44, outline=c("coolwhite", 0), fill=c("white", 5))
    cv.vline(5, 33, 43, c("white", 6))
    cv.vline(6, 33, 43, c("white", 6))
    cv.vline(25, 33, 43, c("coolwhite", 4))
    cv.vline(26, 33, 43, c("coolwhite", 3))
    # Top pocket grip
    cv.hline(8, 23, 33, c("coolwhite", 2))
    # Brand emblem badge
    cv.hline(14, 17, 36, c("steel", 4))
    cv.hline(5, 26, 43, c("coolwhite", 3))

    # --- Middle unit: Compact white microwave on fridge top (x=6..25, y=8..19) ---
    cv.hline(6, 25, 20, c("coolwhite", 2))  # contact shadow on fridge top
    # 3/4 Top plane of microwave (y=8..12, 5px deep!)
    cv.box(6, 8, 25, 12, outline=c("coolwhite", 0), fill=c("coolwhite", 4))
    cv.hline(7, 24, 9, c("coolwhite", 5))
    # Top vent louvres
    for vx in (9, 11, 13):
        cv.px(vx, 10, c("coolwhite", 2))
    cv.hline(7, 24, 12, c("white", 6))  # microwave front top bevel

    # Microwave front face (y=13..19)
    cv.box(6, 13, 25, 19, outline=c("coolwhite", 0), fill=c("white", 5))
    cv.hline(7, 24, 13, c("coolwhite", 2))
    # Dark glass viewing window (x=8..19, y=14..18)
    cv.box(8, 14, 19, 18, outline=c("kuro", 1), fill=c("glass", 1))
    cv.line(10, 17, 13, 15, c("glass", 4))  # diagonal glass sheen
    cv.hline(13, 17, 17, c("orange", 4))   # warm inner tray glow
    cv.px(15, 16, c("yellow", 5))
    # Right control panel (x=20..24)
    cv.vline(20, 14, 18, c("coolwhite", 2))
    cv.rect(21, 14, 23, 14, c("kuro", 1))
    cv.hline(21, 22, 14, c("green", 4))    # LED timer
    cv.rect(21, 16, 22, 17, c("coolwhite", 3))  # rotary dial
    cv.px(21, 16, c("white", 6))
    cv.hline(21, 23, 18, c("orange", 4))   # open/start button

    # --- Top props on microwave: Electric kettle (x=16..24, y=2..10) + Tea tin ---
    # Silicone heat mat
    cv.hline(15, 24, 10, c("steel", 4))
    # Green tea canister (x=8..11, y=5..10)
    cv.box(8, 6, 11, 10, outline=c("midori", 1), fill=c("midori", 4))
    cv.vline(9, 7, 9, c("midori", 5))
    cv.hline(8, 11, 5, c("yellow", 4))  # brass lid cap
    cv.hline(9, 10, 4, c("yellow", 5))

    # Compact white electric kettle (x=16..24, y=2..10)
    # Spout on left
    cv.px(15, 4, c("coolwhite", 1))
    cv.px(16, 4, c("white", 6))
    cv.px(16, 5, c("coolwhite", 3))
    # Handle on right
    cv.vline(24, 4, 8, c("kuro", 2))
    cv.px(23, 4, c("kuro", 3))
    cv.px(23, 8, c("kuro", 2))
    # Pitcher body
    cv.box(17, 3, 22, 10, outline=c("coolwhite", 0), fill=c("cream", 5))
    cv.vline(18, 4, 9, c("white", 6))
    cv.vline(20, 5, 8, c("glass", 4))  # water gauge strip
    cv.px(20, 7, c("blue", 4))
    # Elliptical hinged top lid
    cv.hline(18, 21, 2, c("kuro", 3))
    cv.hline(17, 22, 3, c("coolwhite", 4))
    cv.hline(17, 22, 9, c("kuro", 2))  # power base

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j19-room-kitchenet (4x3 = 64x48, Class A)
#    원룸 1구 인덕션 미니 스테인리스 주방
# ---------------------------------------------------------------------------
def draw_room_kitchenet(pal: Palette) -> Canvas:
    cv = Canvas(4, 3, pal)
    c = pal.c

    # Ground shadow
    cv.shadow_rect(5, 44, 61, 46, rounded=True)
    cv.shadow_rect(58, 21, 61, 45, rounded=True)

    # --- Tile backsplash strip linking upper shelf & lower kitchenette (x=5..58, y=11..19) ---
    cv.box(5, 11, 58, 19, outline=c("coolwhite", 1), fill=c("cream", 6))
    for ty in range(12, 19):
        for tx in range(6, 58):
            if ty % 3 == 0 or (tx + (ty // 3) * 3) % 6 == 0:
                cv.px(tx, ty, c("coolwhite", 4))

    # --- Upper stainless pipe shelf (x=5..58, y=2..12) ---
    # 3/4 Shelf board (y=7..11, 5px deep!)
    cv.box(5, 7, 58, 11, outline=c("steel", 1), fill=c("coolwhite", 5))
    cv.hline(6, 57, 8, c("white", 6))
    cv.hline(6, 57, 10, c("steel", 5))  # front stainless pipe lip
    cv.hline(6, 57, 11, c("steel", 2))
    # Side wall brackets
    for bx in (6, 56):
        cv.rect(bx, 11, bx + 1, 14, c("steel", 3))

    # Items on upper shelf (y=2..9)
    # 1) Stacked white plates & blue rice bowl (x=8..16)
    cv.box(8, 6, 15, 9, outline=c("coolwhite", 1), fill=c("white", 5))
    cv.hline(9, 14, 7, c("white", 6))
    cv.box(10, 3, 14, 6, outline=c("blue", 1), fill=c("blue", 4), rounded=True)
    cv.hline(11, 13, 4, c("blue", 5))
    # 2) Three spice & coffee jars (x=19..30)
    for jx, lid_col, fill_col in (
        (19, c("red", 4), c("cream", 5)),
        (23, c("orange", 4), c("wood", 4)),
        (27, c("green", 4), c("moss", 4)),
    ):
        cv.box(jx, 5, jx + 3, 9, outline=c("steel", 2), fill=fill_col)
        cv.px(jx + 1, 6, c("glass", 6))
        cv.hline(jx, jx + 3, 4, lid_col)
    # 3) Mini white rice cooker (x=33..42, y=3..9)
    cv.box(33, 4, 42, 9, outline=c("coolwhite", 1), fill=c("white", 5), rounded=True)
    cv.hline(34, 41, 4, c("white", 6))
    cv.hline(35, 40, 3, c("coolwhite", 4))
    cv.rect(36, 6, 39, 8, c("steel", 4))
    cv.px(37, 7, c("orange", 4))
    # 4) Two colorful mugs & canister on right (x=45..55)
    cv.box(45, 5, 49, 9, outline=c("yellow", 1), fill=c("yellow", 4))
    cv.vline(46, 6, 8, c("yellow", 5))
    cv.box(51, 4, 55, 9, outline=c("teal", 1), fill=c("teal", 4))
    cv.vline(52, 5, 8, c("teal", 5))

    # Hanging utensil rail on backsplash (y=12..17)
    cv.hline(10, 53, 12, c("steel", 4))
    # Ladle
    cv.vline(13, 12, 16, c("steel", 4))
    cv.rect(12, 16, 14, 17, c("steel", 5))
    # Black spatula
    cv.vline(19, 12, 15, c("steel", 3))
    cv.rect(18, 15, 20, 17, c("kuro", 2))
    # Small orange pot-holder mitt
    cv.box(48, 13, 52, 17, outline=c("orange", 1), fill=c("orange", 4), rounded=True)
    cv.px(49, 14, c("orange", 5))

    # --- Lower kitchenette counter & cabinet (x=4..59, y=19..45) ---
    # Deep 10px 3/4 brushed stainless-steel countertop (y=19..28)
    cv.box(4, 19, 59, 29, outline=c("steel", 0), fill=c("steel", 5))
    for y in range(20, 28):
        for x in range(5, 59):
            # Subtle diagonal metallic sheen
            d = (x + y * 2) % 17
            tone = 6 if d < 6 else 5
            cv.px(x, y, c("steel", tone))
    cv.hline(5, 58, 19, c("steel", 6))  # rear splash lip
    cv.hline(5, 58, 28, c("white", 6))  # front rolled stainless bullnose
    cv.hline(5, 58, 29, c("steel", 3))  # counter apron
    cv.hline(5, 58, 30, c("steel", 1))  # eave shadow

    # Left: Single black-glass IH induction burner (x=7..20, y=21..26)
    cv.box(7, 21, 20, 26, outline=c("kuro", 0), fill=c("kuro", 1))
    # Circular heating ring mark
    for rx, ry in ((12, 22), (13, 22), (14, 22), (11, 23), (15, 23), (11, 24), (15, 24), (12, 25), (13, 25), (14, 25)):
        cv.px(rx, ry, c("steel", 4))
    cv.px(13, 23, c("red", 3))
    cv.px(18, 25, c("red", 4))  # glowing IH indicator LED

    # Center: Recessed mini stainless sink (x=23..39, y=21..27)
    cv.box(23, 21, 39, 27, outline=c("steel", 1), fill=c("steel", 4))
    # 3px visible rear inner vertical wall of sink proving 3/4 recessed depth!
    cv.rect(24, 22, 38, 23, c("steel", 2))
    cv.hline(24, 38, 24, c("steel", 3))
    cv.rect(24, 25, 38, 26, c("steel", 5))
    # Drain strainer
    cv.rect(30, 25, 32, 26, c("steel", 1))
    cv.px(31, 25, c("kuro", 0))
    # Chrome swivel gooseneck faucet (x=29..34, y=15..21)
    cv.rect(30, 19, 32, 21, c("steel", 4))
    cv.vline(31, 15, 19, c("steel", 5))
    cv.vline(30, 16, 19, c("white", 6))
    cv.hline(31, 33, 15, c("white", 6))
    cv.px(33, 16, c("steel", 5))
    cv.px(29, 20, c("red", 4))   # hot tap marker
    cv.px(33, 20, c("blue", 4))  # cold tap marker
    # Sponge & dish soap beside sink
    cv.rect(36, 20, 38, 21, c("yellow", 5))
    cv.hline(36, 38, 20, c("green", 4))

    # Right: Wire dish drainer rack with upright plates (x=42..56, y=16..27)
    cv.rect(42, 24, 56, 26, c("coolwhite", 3))  # plastic drip tray
    cv.box(42, 20, 56, 26, outline=c("steel", 3), fill=None)
    # 4 upright white drying plates
    for px_plate in (44, 46, 48, 50):
        cv.vline(px_plate, 17, 24, c("white", 6))
        cv.vline(px_plate + 1, 18, 24, c("coolwhite", 3))
    # Inverted pink cup in drainer
    cv.box(52, 20, 55, 24, outline=c("pink", 2), fill=c("pink", 4))
    cv.px(53, 21, c("pink", 5))
    cv.hline(42, 56, 23, c("steel", 5))  # front wire rail over plates

    # Lower cabinet front doors (x=4..59, y=31..45)
    cv.rect(4, 31, 59, 43, c("coolwhite", 0))
    # 3 crisp white doors: x=5..21, x=23..39, x=41..58
    for dx0, dx1, hx in ((5, 21, 19), (23, 39, 25), (41, 58, 43)):
        cv.rect(dx0, 31, dx1, 42, c("white", 5))
        cv.vline(dx0, 31, 42, c("white", 6))
        cv.vline(dx1, 31, 42, c("coolwhite", 3))
        cv.hline(dx0, dx1, 42, c("coolwhite", 3))
        # Slim silver vertical door pull
        cv.vline(hx, 34, 38, c("steel", 5))
        cv.px(hx, 34, c("white", 6))
    # Upper cutlery/vent trim on left cabinet under IH cooktop
    cv.hline(5, 21, 33, c("coolwhite", 2))
    cv.hline(10, 16, 32, c("steel", 4))

    # Recessed dark toe-kick plinth (y=44..45)
    cv.rect(5, 44, 58, 45, c("kuro", 1))
    cv.hline(5, 58, 44, c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j19-room-zaisu-set (2x2 = 32x32, Class A)
#    등받이 좌식의자(자이스)와 방석 세트
# ---------------------------------------------------------------------------
def draw_room_zaisu_set(pal: Palette) -> Canvas:
    cv = Canvas(2, 2, pal)
    c = pal.c

    # Ground shadows
    cv.shadow_rect(2, 24, 19, 27, rounded=True)
    cv.shadow_rect(16, 25, 30, 29, rounded=True)

    # --- Left: Quilted beige legless floor chair (zaisu, x=2..18, y=3..25) ---
    # Backrest (x=3..17, y=3..16): 4px upward-facing 3/4 top cap (y=3..6) + forward-facing quilted face (y=7..15)
    cv.box(3, 3, 17, 16, outline=c("wood", 1), fill=c("cream", 3), rounded=True)
    # Upward-facing 3/4 backrest top plane (brighter than vertical backrest front!)
    cv.rect(4, 4, 16, 5, c("cream", 5))
    cv.hline(5, 14, 4, c("cream", 6))
    cv.hline(4, 16, 6, c("white", 5))   # crisp front crest of backrest top
    cv.hline(4, 16, 7, c("cream", 4))
    # Forward-facing quilted backrest cushion (y=8..14, mid-tone warm beige for crisp L-chair contrast)
    for y in range(8, 15):
        for x in range(4, 17):
            tone = 4 if (x < 12 and y < 12) else 3
            if x == 4:
                tone = 5  # left side bolster highlight
            elif x >= 15:
                tone = 2  # right side bolster shade
            cv.px(x, y, c("cream", tone))
    # 4 tufted button dimples on backrest
    for bx, by in ((7, 9), (13, 9), (7, 12), (13, 12)):
        cv.px(bx, by, c("cream", 1))
        cv.px(bx, by + 1, c("cream", 5))

    # Horizontal padded seat protruding forward (x=2..17, y=15..25) + dark wood frame trim
    cv.box(2, 15, 17, 25, outline=c("wood", 1), fill=c("cream", 5), rounded=True)
    cv.hline(3, 16, 15, c("wood", 2))   # deep L-hinge crease where backrest meets seat
    cv.rect(2, 15, 3, 17, c("wood", 2))  # left side reclining hinge cover
    cv.rect(16, 15, 17, 17, c("wood", 1))
    # Upward-facing 3/4 seat top plane (y=16..20, 5px deep, brightly overhead-lit!)
    cv.rect(3, 16, 16, 20, c("cream", 5))
    cv.rect(4, 17, 13, 19, c("cream", 6))
    for sx in (6, 12):
        cv.px(sx, 18, c("cream", 2))
        cv.px(sx, 19, c("white", 6))
    # Plump 3px front seat roll (y=21..23) + dark wood zaisu base rail (y=24)
    cv.hline(3, 16, 21, c("white", 5))
    cv.hline(3, 16, 22, c("cream", 3))
    cv.hline(3, 16, 23, c("cream", 2))
    cv.hline(3, 16, 24, c("wood", 2))

    # --- Right (staggered forward): Square indigo cotton zabuton cushion (x=15..29, y=15..27) ---
    cv.box(15, 15, 29, 27, outline=c("navy", 0), fill=c("navy", 3), rounded=True)
    # 3/4 Top surface of zabuton (y=16..23, 8px deep!)
    for y in range(16, 24):
        for x in range(16, 29):
            d = (x - 16) + (y - 16)
            tone = 5 if d < 7 else (4 if d < 14 else 3)
            cv.px(x, y, c("navy", tone))
    # Center white sashiko tuft stitch & corner tassels
    cv.px(22, 19, c("white", 6))
    cv.px(21, 19, c("blue", 5))
    cv.px(23, 19, c("blue", 5))
    cv.px(22, 20, c("navy", 1))
    for tx, ty in ((16, 16), (28, 16), (16, 23), (28, 23)):
        cv.px(tx, ty, c("coolwhite", 5))
    # Plump 3px front thickness (y=24..26)
    cv.hline(16, 28, 24, c("navy", 4))
    cv.hline(16, 28, 25, c("navy", 2))
    cv.hline(16, 28, 26, c("navy", 1))

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j19-room-manga-shf (3x4 = 48x64, Class A)
#    만화책·피규어 가득한 흰 책장
# ---------------------------------------------------------------------------
def draw_room_manga_shf(pal: Palette) -> Canvas:
    cv = Canvas(3, 4, pal)
    c = pal.c

    # Ground shadow
    cv.shadow_rect(7, 59, 44, 62, rounded=True)
    cv.shadow_rect(40, 10, 44, 61, rounded=True)

    # Outer white MDF bookcase body (x=6..41, y=5..61)
    cv.box(6, 5, 41, 61, outline=c("coolwhite", 0), fill=c("white", 5))

    # --- Deep 7px 3/4 top surface (y=5..11) with distinct value separation from front fascia ---
    for y in range(6, 11):
        for x in range(7, 41):
            tone = 5 if (x + y < 32) else 4
            cv.px(x, y, c("coolwhite", tone))
    cv.hline(7, 40, 11, c("white", 6))      # razor-crisp front top edge highlight
    cv.hline(7, 40, 12, c("coolwhite", 3))  # front top fascia upper row
    cv.hline(7, 40, 13, c("coolwhite", 2))  # front top fascia lower bevel

    # Small collectibles displayed on top board (y=2..10, unmanned!)
    # Left: Mecha/star display window box (x=10..18, y=2..9)
    cv.hline(10, 19, 10, c("coolwhite", 2))
    cv.box(10, 2, 18, 9, outline=c("navy", 1), fill=c("navy", 4))
    cv.hline(11, 17, 3, c("blue", 5))       # 3/4 box top
    cv.hline(11, 17, 4, c("white", 6))
    cv.rect(12, 5, 16, 8, c("glass", 5))    # clear display window
    cv.px(14, 6, c("yellow", 5))            # abstract golden star crest inside
    cv.hline(13, 15, 7, c("yellow", 4))
    # Right: Small terracotta succulent pot & stacked artbooks (x=24..37, y=4..10)
    cv.box(24, 7, 31, 9, outline=c("red", 1), fill=c("red", 4))
    cv.hline(25, 30, 8, c("white", 5))
    cv.box(32, 6, 37, 10, outline=c("brick", 1), fill=c("brick", 5))
    cv.px(33, 5, c("foliage", 5))
    cv.px(34, 4, c("foliage", 6))
    cv.px(35, 5, c("foliage", 4))
    cv.hline(33, 36, 6, c("foliage", 5))

    # Left & right vertical MDF side panels (3px thick: x=6..8, x=39..41)
    cv.rect(7, 13, 8, 59, c("white", 6))
    cv.vline(8, 13, 59, c("coolwhite", 3))
    cv.rect(39, 13, 40, 59, c("white", 5))
    cv.vline(39, 13, 59, c("coolwhite", 2))
    cv.vline(40, 13, 59, c("coolwhite", 4))

    # Dark recessed interior backboard (x=9..38, y=14..58)
    cv.rect(9, 14, 38, 58, c("kuro", 2))

    # Horizontal MDF shelf dividers (each 2px thick: bright top ledge + shaded front)
    for sy in (24, 36, 48):
        cv.hline(8, 39, sy, c("white", 6))
        cv.hline(8, 39, sy + 1, c("coolwhite", 3))
    # Bottom base plinth (y=59..61)
    cv.hline(7, 40, 59, c("white", 6))
    cv.hline(7, 40, 60, c("coolwhite", 3))
    cv.hline(6, 41, 61, c("coolwhite", 0))

    # Deep eave shadows under each shelf ceiling
    for cy in (14, 26, 38, 50):
        cv.hline(9, 38, cy, c("kuro", 0))
        cv.hline(9, 38, cy + 1, c("kuro", 1))

    # --- Bay 1 (y=14..23): Boxed collectibles & display cubes (100% unmanned!) ---
    # Box A: Pink/white crystal figure window box (x=10..17, y=16..23)
    cv.box(10, 16, 17, 23, outline=c("pink", 1), fill=c("pink", 4))
    cv.hline(11, 16, 17, c("pink", 5))
    cv.rect(12, 18, 15, 22, c("glass", 5))
    cv.vline(13, 19, 21, c("teal", 5))
    cv.px(14, 20, c("white", 6))
    # Box B: Teal/gold robot kit box (x=19..27, y=16..23)
    cv.box(19, 16, 27, 23, outline=c("teal", 1), fill=c("teal", 3))
    cv.hline(20, 26, 17, c("teal", 5))
    cv.rect(21, 18, 25, 22, c("kuro", 1))
    cv.hline(22, 24, 19, c("yellow", 5))
    cv.rect(22, 20, 24, 21, c("coolwhite", 5))
    # Box C: Red/white arcade collectible box (x=29..37, y=16..23)
    cv.box(29, 16, 37, 23, outline=c("red", 1), fill=c("red", 4))
    cv.hline(30, 36, 17, c("white", 6))
    cv.rect(31, 19, 35, 22, c("glass", 6))
    cv.rect(32, 20, 34, 21, c("orange", 4))

    # --- Bay 2 (y=26..35): Tightly packed colorful tankobon manga volumes ---
    bay2_series = [
        ("red", 4), ("red", 3), ("red", 4),
        ("white", 5), ("white", 6), ("white", 5),
        ("blue", 4), ("blue", 3), ("blue", 4), ("blue", 3),
        ("orange", 4), ("orange", 5),
        ("green", 4), ("green", 3), ("yellow", 4),
    ]
    mx = 9
    for idx, (ramp, tone) in enumerate(bay2_series):
        if mx + 1 > 38:
            break
        top_y = 28 if (idx // 3) % 2 == 0 else 27
        # 3/4 top paper page edge
        cv.hline(mx, mx + 1, top_y, c("cream", 5))
        # Spine body
        cv.rect(mx, top_y + 1, mx + 1, 35, c(ramp, tone))
        cv.vline(mx + 1, top_y + 1, 35, c(ramp, max(1, tone - 1)))
        # Title header dot & volume number dot
        lbl = c("red", 4) if ramp == "white" else c("white", 6)
        cv.px(mx, top_y + 2, lbl)
        cv.px(mx, 34, lbl)
        mx += 2

    # --- Bay 3 (y=38..47): Serialized manga sets + leaning end volume ---
    bay3_series = [
        ("navy", 4), ("navy", 3), ("navy", 4), ("navy", 3),
        ("teal", 4), ("teal", 3), ("teal", 4),
        ("orange", 5), ("orange", 4), ("orange", 5), ("orange", 4),
        ("pink", 4), ("pink", 3),
    ]
    mx = 9
    for idx, (ramp, tone) in enumerate(bay3_series):
        top_y = 39 if idx < 7 else 40
        cv.hline(mx, mx + 1, top_y, c("white", 5))
        cv.rect(mx, top_y + 1, mx + 1, 47, c(ramp, tone))
        cv.vline(mx + 1, top_y + 1, 47, c(ramp, max(1, tone - 1)))
        cv.px(mx, top_y + 2, c("yellow", 5) if ramp == "navy" else c("white", 6))
        cv.px(mx, 46, c("white", 6))
        mx += 2
    # Leaning manga volume + silver L-bookend at x=35..38
    cv.line(35, 40, 37, 47, c("green", 4))
    cv.line(36, 40, 38, 47, c("green", 3))
    cv.px(35, 40, c("cream", 5))
    cv.vline(38, 43, 47, c("steel", 5))

    # --- Bay 4 (y=50..58): Large omnibus artbooks & storage bin ---
    omnibus = [
        (9, 11, "brick", 4),
        (12, 14, "cedar", 5),
        (15, 16, "navy", 4),
        (17, 19, "cream", 5),
        (20, 22, "teal", 3),
        (23, 25, "wood", 4),
    ]
    for ox0, ox1, ramp, tone in omnibus:
        cv.hline(ox0, ox1, 51, c("white", 5))
        cv.rect(ox0, 52, ox1, 58, c(ramp, tone))
        cv.vline(ox1, 52, 58, c(ramp, max(1, tone - 1)))
        cv.hline(ox0, max(ox0, ox1 - 1), 53, c("white", 6) if ramp != "cream" else c("red", 4))

    # Neat plastic storage bin on bottom right (x=27..38, y=52..58)
    cv.box(27, 52, 38, 58, outline=c("coolwhite", 2), fill=c("coolwhite", 5))
    cv.hline(28, 37, 52, c("white", 6))
    cv.hline(31, 34, 54, c("blue", 3))  # cut-out handle slot

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j19-room-indoor-rk (3x3 = 48x48, Class A)
#    자취방 실내 접이식 빨래 건조대
# ---------------------------------------------------------------------------
def draw_room_indoor_rk(pal: Palette) -> Canvas:
    cv = Canvas(3, 3, pal)
    c = pal.c

    # Ground contact shadows under rear & front stabilizer bars + under laundry
    cv.shadow_rect(6, 36, 42, 38, rounded=True)
    cv.shadow_rect(6, 42, 42, 45, rounded=True)
    cv.shadow_rect(12, 38, 36, 42, rounded=True)

    # --- Rear X-frame & lower mesh shelf (strict parallel width x=6..41, ZERO trapezoid flare!) ---
    # Rear stabilizer bar (y=36) — same exact span as front bar!
    cv.hline(6, 41, 36, c("steel", 3))
    cv.hline(6, 41, 37, c("steel", 1))
    cv.rect(6, 36, 7, 37, c("coolwhite", 4))
    cv.rect(40, 36, 41, 37, c("coolwhite", 4))

    # Rear diagonal X-legs (within vertical columns x=7..13 and x=34..40)
    cv.line(7, 11, 13, 36, c("steel", 3))
    cv.line(13, 11, 7, 36, c("steel", 2))
    cv.line(34, 11, 40, 36, c("steel", 3))
    cv.line(40, 11, 34, 36, c("steel", 2))

    # Lower horizontal shoe/towel drying mesh bars (y=32..35)
    for my in (32, 34):
        cv.hline(9, 38, my, c("steel", 3))

    # Upper telescopic shirt-hanger rod on rear-center (x=18..33, y=5..11)
    cv.vline(19, 5, 11, c("steel", 4))
    cv.vline(32, 5, 11, c("steel", 4))
    cv.hline(18, 33, 5, c("steel", 5))
    cv.px(18, 5, c("blue", 4))
    cv.px(33, 5, c("blue", 4))

    # Main 3/4 top horizontal drying rails (y=10, 13, 16, 18) spanning x=7..40
    for ry, rcol in ((10, c("steel", 4)), (13, c("steel", 5)), (16, c("steel", 5)), (18, c("steel", 6))):
        cv.hline(7, 40, ry, rcol)

    # --- Laundry Item 1 (Center): Crisp Oxford dress shirt on hanger (x=20..31, y=5..31) ---
    # Unmanned flat fabric shirt hanging cleanly straight down
    cv.px(25, 5, c("kuro", 2))  # hanger hook
    cv.line(25, 6, 22, 8, c("kuro", 2))
    cv.line(25, 6, 28, 8, c("kuro", 2))
    # Shirt body & sleeves
    cv.box(22, 8, 29, 31, outline=c("blue", 2), fill=c("coolwhite", 5))
    cv.box(20, 9, 22, 23, outline=c("blue", 2), fill=c("coolwhite", 5))
    cv.box(29, 9, 31, 23, outline=c("blue", 2), fill=c("coolwhite", 4))
    # Crisp white collar & front button placket
    cv.px(24, 8, c("white", 6))
    cv.px(26, 8, c("white", 6))
    cv.px(25, 9, c("blue", 4))
    cv.vline(25, 10, 30, c("white", 6))
    for by in (12, 16, 20, 24, 28):
        cv.px(25, by, c("blue", 3))
    cv.vline(23, 10, 29, c("white", 6))
    cv.vline(28, 10, 29, c("blue", 5))

    # --- Laundry Item 2 (Left): Plush bath towel folded over bars (x=10..19, y=12..35) ---
    # 6px 3/4 top wrap plane across the drying rails (y=12..17) + vertical front drape (y=18..35)
    cv.box(10, 12, 19, 35, outline=c("cream", 1), fill=c("cream", 5))
    cv.rect(11, 13, 18, 17, c("cream", 6))
    cv.hline(11, 18, 15, c("cream", 4))  # bar ridge indent
    cv.hline(11, 18, 18, c("white", 6))  # front rail crest
    for vx in (12, 15, 17):
        cv.vline(vx, 19, 33, c("cream", 4) if vx != 12 else c("cream", 6))
    cv.hline(11, 18, 31, c("teal", 4))
    cv.hline(11, 18, 32, c("teal", 5))
    for fx in range(11, 19, 2):
        cv.px(fx, 35, c("cream", 4))

    # --- Laundry Item 3 (Right front rail): Yellow hand towel & socks (x=32..38, y=15..29) ---
    cv.box(32, 15, 35, 28, outline=c("yellow", 1), fill=c("yellow", 4))
    cv.rect(33, 16, 34, 18, c("yellow", 5))  # 3/4 top fold
    cv.hline(33, 34, 26, c("white", 6))
    # Two crew socks clipped with blue clothespins (x=36..38, y=17..26)
    cv.px(36, 17, c("blue", 4))  # clothespin 1
    cv.rect(36, 18, 37, 24, c("white", 5))
    cv.hline(36, 37, 19, c("red", 4))
    cv.px(35, 24, c("white", 5))

    cv.px(38, 18, c("blue", 4))  # clothespin 2
    cv.vline(38, 19, 26, c("navy", 3))
    cv.px(38, 20, c("coolwhite", 5))
    cv.px(37, 26, c("navy", 3))

    # --- Strict vertical orthographic side rails & blue ABS corner joints ---
    cv.vline(6, 10, 18, c("steel", 6))
    cv.vline(7, 10, 18, c("steel", 4))
    cv.vline(40, 10, 18, c("steel", 4))
    cv.vline(41, 10, 18, c("steel", 6))

    # Vertically aligned blue ABS plastic corner joints (zero trapezoid narrowing!)
    for jx, jy in ((6, 9), (39, 9), (6, 17), (39, 17)):
        cv.rect(jx, jy, jx + 2, jy + 2, c("blue", 3))
        cv.px(jx, jy, c("blue", 5))

    # Front X-struts descending to front floor stabilizer bar (y=42..43)
    cv.line(6, 19, 13, 42, c("steel", 5))
    cv.line(7, 19, 14, 42, c("steel", 3))
    cv.line(13, 19, 6, 42, c("steel", 6))
    cv.px(10, 30, c("white", 6))  # X-pivot rivet

    cv.line(34, 19, 41, 42, c("steel", 5))
    cv.line(40, 19, 33, 42, c("steel", 6))
    cv.line(41, 19, 34, 42, c("steel", 3))
    cv.px(37, 30, c("white", 6))  # X-pivot rivet

    # Front bottom stabilizer bar (x=6..41, y=42..43)
    cv.hline(6, 41, 42, c("steel", 6))
    cv.hline(6, 41, 43, c("steel", 2))
    cv.rect(6, 42, 7, 43, c("white", 5))
    cv.rect(40, 42, 41, 43, c("white", 5))

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j19-room-study-dsk (3x3 = 48x48, Class A)
#    원룸 컴팩트 책상·스탠드·벽달력
# ---------------------------------------------------------------------------
def draw_room_study_dsk(pal: Palette) -> Canvas:
    cv = Canvas(3, 3, pal)
    c = pal.c

    # Ground shadow
    cv.shadow_rect(5, 39, 44, 46, rounded=True)
    cv.shadow_rect(41, 29, 44, 45, rounded=True)

    # --- Hanging Japanese wall calendar above desk (x=24..37, y=2..14) ---
    cv.px(30, 2, c("steel", 3))
    cv.px(31, 2, c("steel", 3))
    cv.box(24, 3, 37, 14, outline=c("coolwhite", 1), fill=c("white", 6))
    cv.hline(24, 37, 3, c("kuro", 2))  # top spiral binding bar
    cv.rect(25, 4, 36, 5, c("teal", 3))  # month banner
    cv.hline(26, 29, 4, c("white", 6))
    # Date grid: red Sundays (left), grey weekdays, blue Saturdays (right)
    for gy in (7, 9, 11, 12):
        cv.px(26, gy, c("red", 4))
        for gx in (28, 30, 32, 34):
            cv.px(gx, gy, c("coolwhite", 2))
        cv.px(35, gy, c("blue", 4))
    # Red circled deadline date
    cv.rect(31, 9, 32, 10, c("red", 4))
    cv.px(36, 13, c("coolwhite", 3))  # slight corner curl

    # --- Compact birch student desk under-structure (y=28..44) ---
    # Rear left leg & modesty stretcher bar
    cv.rect(9, 28, 11, 39, c("wood", 2))
    cv.vline(9, 28, 39, c("wood", 1))
    cv.rect(11, 32, 26, 34, c("cedar", 3))
    cv.hline(11, 26, 32, c("wood", 2))

    # Front left birch leg (x=5..8, y=28..44)
    cv.box(5, 28, 8, 44, outline=c("wood", 1), fill=c("cedar", 5))
    cv.vline(6, 29, 43, c("cream", 5))

    # Right integrated 2-drawer birch pedestal (x=26..42, y=28..44)
    cv.box(26, 28, 42, 44, outline=c("wood", 1), fill=c("cedar", 4))
    # Upper drawer (y=29..35)
    cv.box(27, 29, 41, 35, outline=c("cedar", 2), fill=c("cream", 4))
    cv.hline(28, 40, 30, c("cream", 5))
    cv.hline(32, 36, 32, c("steel", 5))  # silver handle
    cv.hline(32, 36, 33, c("cedar", 3))
    # Lower deep file drawer (y=36..42)
    cv.box(27, 36, 41, 42, outline=c("cedar", 2), fill=c("cream", 4))
    cv.hline(28, 40, 37, c("cream", 5))
    cv.hline(32, 36, 39, c("steel", 5))  # silver handle
    cv.hline(27, 41, 43, c("wood", 2))   # base plinth

    # --- Deep 10px 3/4 birch desktop (x=4..43, y=17..28) ---
    cv.box(4, 17, 43, 28, outline=c("wood", 1), fill=c("cream", 5))
    for y in range(18, 26):
        for x in range(5, 43):
            tone = 6 if (x + y < 40) else 5
            if (x * 3 + y * 7) % 17 == 0:
                tone = 4  # light birch woodgrain fleck
            cv.px(x, y, c("cream", tone) if tone >= 5 else c("cedar", 6))
    cv.hline(5, 42, 26, c("cream", 6))  # bright front desktop bevel
    cv.hline(5, 42, 27, c("cedar", 4))  # front apron
    cv.hline(5, 42, 28, c("wood", 2))   # apron underside shadow

    # --- Desktop Props ---
    # 1) Articulated white/silver clip desk lamp (x=6..16, y=6..20)
    cv.box(7, 16, 10, 20, outline=c("steel", 2), fill=c("coolwhite", 5))  # rear-left desk clamp
    cv.line(8, 16, 6, 11, c("steel", 5))
    cv.line(9, 16, 7, 11, c("steel", 3))
    cv.rect(6, 10, 7, 11, c("kuro", 2))   # spring elbow joint
    cv.line(7, 10, 12, 6, c("steel", 5))
    cv.line(7, 11, 12, 7, c("steel", 3))
    # Conical white lamp head + warm bulb glow
    cv.box(11, 6, 16, 10, outline=c("coolwhite", 1), fill=c("white", 5), rounded=True)
    cv.hline(12, 15, 7, c("white", 6))
    cv.hline(12, 15, 10, c("yellow", 5))  # warm bulb underside

    # 2) Open textbook & pen on center desktop (x=13..26, y=19..25)
    cv.box(13, 19, 26, 25, outline=c("navy", 2), fill=c("white", 6))
    cv.vline(19, 19, 25, c("coolwhite", 3))  # center binding gutter
    for ly in (21, 23):
        cv.hline(15, 18, ly, c("coolwhite", 2))
        cv.hline(21, 24, ly, c("coolwhite", 2))
    cv.px(26, 21, c("pink", 4))    # sticky index tab
    cv.px(26, 23, c("yellow", 4))  # sticky index tab
    cv.vline(27, 20, 24, c("blue", 3))  # ballpoint pen

    # 3) Stacked 3/4 textbooks & ceramic pen cup on right (x=29..41, y=12..24)
    # Bottom red book (y=22..24)
    cv.rect(29, 22, 37, 24, c("red", 3))
    cv.hline(30, 36, 23, c("white", 5))
    # Middle green book (y=20..22)
    cv.rect(29, 20, 37, 22, c("green", 3))
    cv.hline(30, 36, 21, c("white", 5))
    # Top blue dictionary/textbook with 4px 3/4 top cover (y=15..20)
    cv.box(29, 15, 37, 20, outline=c("blue", 1), fill=c("blue", 4))
    cv.rect(30, 16, 36, 18, c("blue", 5))
    cv.hline(31, 34, 17, c("white", 6))
    cv.hline(30, 36, 19, c("white", 6))  # front page block

    # Ceramic pen cup with colored pencils/markers (x=38..41, y=12..23)
    cv.px(38, 13, c("red", 4))
    cv.vline(38, 14, 15, c("cedar", 5))
    cv.vline(39, 12, 15, c("yellow", 4))
    cv.vline(40, 13, 15, c("blue", 4))
    cv.box(38, 16, 41, 23, outline=c("teal", 1), fill=c("teal", 4))
    cv.vline(39, 17, 22, c("teal", 5))
    cv.hline(38, 41, 16, c("white", 5))

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j19-room-tv-consol (4x3 = 64x48, Class A body + Class B slim flat TV)
#    원룸 낮은 TV 선반·게임기·스피커
# ---------------------------------------------------------------------------
def draw_room_tv_consol(pal: Palette) -> Canvas:
    cv = Canvas(4, 3, pal)
    c = pal.c

    # Ground shadow
    cv.shadow_rect(5, 42, 61, 46, rounded=True)
    cv.shadow_rect(58, 23, 61, 45, rounded=True)

    # --- Low walnut TV console body (x=4..59, y=21..45) ---
    # Short tapered walnut legs
    for lx in (6, 22, 40, 55):
        cv.rect(lx, 42, lx + 2, 45, c("wood", 3))
        cv.vline(lx, 42, 45, c("darkwood", 1))
        cv.vline(lx + 1, 43, 44, c("wood", 5))
        cv.hline(lx, lx + 2, 45, c("darkwood", 1))

    # Deep 8px 3/4 walnut top plane (x=4..59, y=21..28)
    cv.box(4, 21, 59, 42, outline=c("darkwood", 0), fill=c("wood", 3))
    for y in range(22, 28):
        for x in range(5, 59):
            tone = 5 if (x + y * 2 < 82) else 4
            if (y == 25 and x % 11 != 0) or ((x * 7 + y * 3) % 16 == 0):
                tone = 3  # rich walnut grain
            cv.px(x, y, c("wood", tone))
    cv.hline(5, 58, 28, c("wood", 6))      # crisp front top bevel
    cv.hline(5, 58, 29, c("darkwood", 2))  # front apron eave

    # Cabinet front frame & 3 compartments (y=30..41)
    cv.hline(5, 58, 41, c("wood", 4))
    cv.hline(4, 59, 42, c("darkwood", 1))

    # Left compartment: slatted walnut sliding door (x=6..21, y=31..40)
    cv.box(6, 31, 21, 40, outline=c("darkwood", 1), fill=c("wood", 4))
    for sx in range(8, 21, 2):
        cv.vline(sx, 32, 39, c("darkwood", 3))
        cv.vline(sx - 1, 32, 39, c("wood", 5))
    cv.vline(19, 34, 37, c("cedar", 6))  # brass door pull

    # Center open AV cubby: retro Japanese game console (x=23..40, y=31..40)
    cv.rect(23, 31, 40, 40, c("darkwood", 2))
    cv.hline(23, 40, 31, c("darkwood", 0))
    cv.hline(23, 40, 32, c("darkwood", 1))
    cv.hline(23, 40, 40, c("wood", 4))
    # Retro cream-and-crimson game console (Famicom/SFC tribute, x=25..38, y=34..39)
    cv.box(25, 34, 38, 39, outline=c("kuro", 1), fill=c("white", 5))
    cv.hline(26, 37, 35, c("white", 6))  # 3/4 console top deck
    cv.rect(29, 33, 34, 35, c("yellow", 4))  # inserted game cartridge!
    cv.hline(30, 33, 33, c("orange", 5))
    cv.rect(26, 37, 37, 38, c("red", 3))     # classic maroon front trim
    cv.px(27, 38, c("red", 5))               # power switch / LED
    cv.hline(31, 34, 38, c("white", 6))

    # Right open cubby: vertical game cases & mini black AV box (x=42..57, y=31..40)
    cv.rect(42, 31, 57, 40, c("darkwood", 2))
    cv.hline(42, 57, 31, c("darkwood", 0))
    cv.hline(42, 57, 32, c("darkwood", 1))
    for gx, col in ((43, c("blue", 4)), (45, c("red", 4)), (47, c("green", 4)), (49, c("yellow", 4))):
        cv.vline(gx, 33, 39, col)
        cv.px(gx, 33, c("white", 6))
        cv.vline(gx + 1, 33, 39, c("kuro", 2))
    # Mini black router / subwoofer unit
    cv.box(52, 34, 56, 39, outline=c("kuro", 0), fill=c("kuro", 2))
    cv.px(53, 35, c("green", 4))

    # --- Pair of bookshelf stereo speakers on left & right of walnut top ---
    for spx in (6, 51):
        cv.hline(spx, spx + 6, 25, c("darkwood", 2))  # contact shadow on top
        # 4px 3/4 speaker top plane (y=13..16) + front baffle (y=17..24)
        cv.box(spx, 13, spx + 6, 24, outline=c("kuro", 0), fill=c("kuro", 2))
        cv.rect(spx + 1, 14, spx + 5, 15, c("kuro", 4))
        cv.hline(spx + 1, spx + 5, 16, c("kuro", 5))  # top-front bevel
        # Tweeter & woofer cones
        cv.px(spx + 3, 18, c("steel", 5))
        cv.rect(spx + 2, 20, spx + 4, 22, c("steel", 4))
        cv.px(spx + 3, 21, c("kuro", 0))

    # --- Flat-screen LCD/OLED TV (x=16..47, y=4..25) ---
    # Rectangular 3/4 swivel base & neck on walnut top
    cv.box(26, 23, 37, 26, outline=c("kuro", 0), fill=c("kuro", 3))
    cv.hline(27, 36, 24, c("kuro", 4))
    cv.rect(30, 21, 33, 23, c("kuro", 2))

    # Slim flat-screen panel (Class B sub-part: crisp 2px slim top bezel, NO 5px CRT forehead!)
    cv.box(16, 4, 47, 21, outline=c("kuro", 0), fill=c("kuro", 1))
    cv.hline(17, 46, 4, c("kuro", 4))  # 1px metallic slim top rim
    # Vibrant unmanned 16-bit RPG sky/island title screen (x=18..45, y=6..19)
    cv.rect(18, 6, 45, 12, c("blue", 4))
    cv.rect(18, 6, 45, 8, c("blue", 3))
    # Fluffy pixel clouds
    cv.rect(20, 8, 24, 9, c("white", 6))
    cv.rect(38, 7, 43, 8, c("white", 5))
    # Floating pixel title logo emblem in sky
    cv.rect(27, 8, 36, 10, c("yellow", 5))
    cv.hline(28, 35, 9, c("orange", 4))
    # Ocean horizon & lush pixel island mountain (zero humans/faces!)
    cv.rect(18, 13, 45, 19, c("teal", 3))
    cv.hline(18, 45, 13, c("glass", 6))
    cv.rect(25, 13, 38, 17, c("foliage", 4))
    cv.rect(28, 11, 35, 15, c("foliage", 5))
    cv.rect(30, 10, 33, 12, c("foliage", 6))
    cv.hline(24, 39, 17, c("cream", 5))  # sandy beach shoreline
    # Diagonal screen glass reflection
    cv.line(19, 17, 25, 11, c("glass", 6))
    # Tiny green power LED on bottom-right TV bezel
    cv.px(45, 20, c("green", 4))

    # --- Two retro gamepads resting on front of walnut top (flanking TV base) ---
    for cx0 in (17, 40):
        cv.hline(cx0, cx0 + 6, 27, c("darkwood", 2))
        cv.box(cx0, 24, cx0 + 6, 26, outline=c("kuro", 1), fill=c("coolwhite", 5), rounded=True)
        cv.px(cx0 + 1, 25, c("kuro", 1))  # D-pad
        cv.px(cx0 + 4, 25, c("red", 4))   # B button
        cv.px(cx0 + 5, 25, c("blue", 4))  # A button
    # Controller cords leading toward center AV bay
    cv.line(23, 24, 26, 28, c("kuro", 1))
    cv.line(40, 24, 37, 28, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j19-room-rug-dc (4x2 = 64x32, Class C walkable ground decal)
#     원룸 베이지 사각 러그 매트(바닥)
# ---------------------------------------------------------------------------
def draw_room_rug_dc(pal: Palette) -> Canvas:
    cv = Canvas(4, 2, pal)
    c = pal.c

    # Calm low-contrast woven palette (walkable ground decal: dL <= 19.0, adj <= 3.0!)
    c_hem_dk = c("kinari", 2)    # soft warm taupe-beige hem
    c_hem_lt = c("cream", 4)     # sunlit top/left woven edge
    c_base_a = c("cream", 4)     # main warm cream bouclé yarn A
    c_base_b = c("midori", 7)    # pale warm sage-cream yarn B
    c_base_c = c("kinari", 3)    # subtle oatmeal weft accent
    c_sage_dk = c("midori", 5)   # calm muted sage pattern
    c_sage_md = c("midori", 6)   # soft sage midtone
    c_sage_lt = c("midori", 7)   # pale sage-cream transition

    # Woven cotton fringe tassels on left (x=1..3) and right (x=60..62) short ends
    for fy in range(5, 27, 3):
        tcol = c_base_a if (fy % 2 == 1) else c_base_c
        cv.hline(1, 3, fy, tcol)
        cv.hline(2, 3, fy + 1, c_base_c)
        cv.hline(60, 62, fy, tcol)
        cv.hline(60, 61, fy + 1, c_base_c)

    # Flat walkable rug body (x=4..59, y=3..28) with 1px rounded corners
    for y in range(3, 29):
        for x in range(4, 60):
            if (x in (4, 59)) and (y in (3, 28)):
                continue
            # 6x3 clustered horizontal bouclé weave so texture is calm & non-noisy
            weave = ((x // 6) + (y // 3)) % 3
            col = c_base_a if weave != 2 else c_base_b
            cv.px(x, y, col)

    # 1px flat stitched fabric hem border (light top/left, gentle warm shade bottom/right)
    cv.hline(5, 58, 3, c_hem_lt)
    cv.vline(4, 4, 27, c_hem_lt)
    cv.hline(5, 58, 28, c_hem_dk)
    cv.vline(59, 4, 27, c_hem_dk)
    cv.hline(5, 58, 4, c_base_c)
    cv.hline(5, 58, 27, c_base_c)

    # Inner woven sage-green geometric border frame (x=7..56, y=6..25)
    cv.box(7, 6, 56, 25, outline=c_sage_md, fill=None)
    cv.box(8, 7, 55, 24, outline=c_sage_lt, fill=None)
    # Corner geometric woven knots
    for kx, ky in ((7, 6), (54, 6), (7, 23), (54, 23)):
        cv.rect(kx, ky, kx + 2, ky + 2, c_sage_md)
        cv.px(kx + 1, ky + 1, c_sage_dk)

    # Repeating calm geometric sage diamond-and-chevron motifs across center field (y=9..22)
    for cx in (17, 31, 46):
        cy = 15
        # Outer sage diamond buffered smoothly through sage_md -> sage_dk -> sage_md
        for dy in range(-4, 5):
            span = 4 - abs(dy)
            x_l = cx - span
            x_r = cx + span + 1
            cv.px(x_l - 1, cy + dy, c_sage_lt)
            cv.px(x_r + 1, cy + dy, c_sage_lt)
            cv.px(x_l, cy + dy, c_sage_md)
            cv.px(x_r, cy + dy, c_sage_md)
            if span >= 1:
                cv.px(x_l + 1, cy + dy, c_sage_dk)
                cv.px(x_r - 1, cy + dy, c_sage_dk)
            if span >= 2:
                cv.px(x_l + 2, cy + dy, c_sage_md)
                cv.px(x_r - 2, cy + dy, c_sage_md)
        # Warm cream center jewel inside diamond
        cv.rect(cx, cy, cx + 1, cy, c_base_a)

    # Delicate horizontal geometric dash dividers between diamonds
    for mx in (11, 24, 39, 52):
        cv.hline(mx, mx + 1, 15, c_sage_md)
        cv.hline(mx, mx + 1, 16, c_sage_lt)
        cv.px(mx, 11, c_sage_md)
        cv.px(mx, 20, c_sage_md)

    return cv


GENERATORS: dict[str, Callable[[Palette], Canvas]] = {
    "jp-j19-room-low-table": draw_room_low_table,
    "jp-j19-room-futon-bed": draw_room_futon_bed,
    "jp-j19-room-mini-fridg": draw_room_mini_fridg,
    "jp-j19-room-kitchenet": draw_room_kitchenet,
    "jp-j19-room-zaisu-set": draw_room_zaisu_set,
    "jp-j19-room-manga-shf": draw_room_manga_shf,
    "jp-j19-room-indoor-rk": draw_room_indoor_rk,
    "jp-j19-room-study-dsk": draw_room_study_dsk,
    "jp-j19-room-tv-consol": draw_room_tv_consol,
    "jp-j19-room-rug-dc": draw_room_rug_dc,
}


def main() -> None:
    pal = Palette(PALETTE_PATH)
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = catalog["batches"]["j19_b05"]["items"]
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    assert len(items) == 10, f"Expected 10 items in j19_b05, got {len(items)}"
    for item in items:
        item_id = item["id"]
        w_tiles, h_tiles = int(item["w"]), int(item["h"])
        fn = GENERATORS[item_id]
        cv = fn(pal)
        assert (cv.w, cv.h) == (w_tiles * 16, h_tiles * 16), (
            f"Size mismatch for {item_id}: got {cv.w}x{cv.h}, expected {w_tiles * 16}x{h_tiles * 16}"
        )
        out_png = PIECES_DIR / f"{item_id}.png"
        cv.save(out_png)
        print(f"Generated {out_png.name} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
