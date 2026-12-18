#!/usr/bin/env python3
"""1-pass pixel-art generator for cyberpunk_city / cp03_slum_transit_vehicles / cp03_b03.

Generates 10 high-craft 3/4 top-down cyberpunk garage & tuning-shop RPG objects
strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0),
plus preview_4x.png (5x2 grid with 4x NEAREST + 1x inset).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            r = int(s[1:3], 16)
            g = int(s[3:5], 16)
            b = int(s[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class PixelCanvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def box_34(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_h: int,
        ramp: str,
        *,
        out_col: tuple[int, int, int, int] | None = None,
        hi: int = 5,
        top_mid: int = 4,
        front_hi: int = 3,
        front_mid: int = 2,
        front_lo: int = 1,
    ) -> None:
        """Draw a crisp 3/4 top-down solid box with distinct top plane + front face + top-left light."""
        oc = out_col or self.c("kuro", 0)
        self.rect(x0, y0, x1, y1, oc)
        ty1 = min(y1 - 1, y0 + top_h)
        # Top plane
        if ty1 >= y0 + 1 and x1 - 1 >= x0 + 1:
            self.rect(x0 + 1, y0 + 1, x1 - 1, ty1, self.c(ramp, top_mid))
            self.hline(x0 + 1, x1 - 1, y0 + 1, self.c(ramp, hi))
            self.vline(x0 + 1, y0 + 1, ty1, self.c(ramp, hi))
            self.hline(x0 + 1, x1 - 1, ty1, self.c(ramp, front_hi))
        # Front face
        fy0 = ty1 + 1
        if fy0 <= y1 - 1 and x1 - 1 >= x0 + 1:
            self.rect(x0 + 1, fy0, x1 - 1, y1 - 1, self.c(ramp, front_mid))
            self.vline(x0 + 1, fy0, y1 - 1, self.c(ramp, front_hi))
            self.vline(x1 - 1, fy0, y1 - 1, self.c(ramp, front_lo))
            self.hline(x0 + 1, x1 - 1, y1 - 1, self.c(ramp, front_lo))

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def outline_nonempty(self, out_col: tuple[int, int, int, int]) -> None:
        """Add 4-neighbor outer outline only on transparent pixels bordering opaque pixels."""
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x][3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx][3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.px[y][x] = out_col

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat: list[tuple[int, int, int, int]] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w03-gar-lift.png — 64x48 (4x3, Class A)
# Heavy red-and-steel automotive hydraulic lift posts with adjustable swing arms
# ---------------------------------------------------------------------------
def gen_lift(ramps: dict) -> Image.Image:
    cv = PixelCanvas(64, 48, ramps)
    O = cv.c("kuro", 0)
    O2 = cv.c("kuro", 1)

    # Central floor cable bridge / ramp plate connecting the two columns (3/4 floor plane)
    cv.rect(14, 38, 49, 43, O)
    cv.rect(15, 39, 48, 41, cv.c("steel", 2))
    cv.hline(15, 48, 39, cv.c("steel", 4))
    cv.hline(15, 48, 42, cv.c("kuro", 2))
    # Hazard yellow-and-dark chevrons on bridge
    for x in range(17, 47, 4):
        cv.set(x, 40, cv.c("yellow", 3))
        cv.set(x + 1, 40, cv.c("yellow", 4))
        cv.set(x - 1, 41, cv.c("yellow", 2))
        cv.set(x, 41, cv.c("yellow", 3))

    # Baseplates under left & right columns (3/4 bolted steel plates)
    for bx in (3, 45):
        cv.rect(bx, 36, bx + 15, 45, O)
        cv.rect(bx + 1, 37, bx + 14, 42, cv.c("steel", 3))
        cv.hline(bx + 1, bx + 14, 37, cv.c("steel", 5))
        cv.rect(bx + 1, 43, bx + 14, 44, cv.c("steel", 1))
        # Anchor bolts
        for ax, ay in ((bx + 2, 38), (bx + 13, 38), (bx + 2, 42), (bx + 13, 42)):
            cv.set(ax, ay, cv.c("steel", 6))
            cv.set(ax, ay + 1, O2)

    # Rear swing arms (angled inward & slightly up into bay, y=26..33)
    # Left rear arm
    for i in range(13):
        ax = 15 + i
        ay = 32 - (i // 3)
        cv.rect(ax, ay - 1, ax + 1, ay + 2, O)
        cv.set(ax, ay, cv.c("steel", 4))
        cv.set(ax, ay + 1, cv.c("steel", 2))
    # Left rear rubber jack pad (3/4 disc)
    cv.rect(26, 26, 30, 30, O)
    cv.rect(27, 27, 29, 28, cv.c("yellow", 4))
    cv.hline(27, 29, 29, cv.c("kuro", 2))

    # Right rear arm
    for i in range(13):
        ax = 48 - i
        ay = 32 - (i // 3)
        cv.rect(ax - 1, ay - 1, ax, ay + 2, O)
        cv.set(ax, ay, cv.c("steel", 4))
        cv.set(ax, ay + 1, cv.c("steel", 2))
    cv.rect(33, 26, 37, 30, O)
    cv.rect(34, 27, 36, 28, cv.c("yellow", 4))
    cv.hline(34, 36, 29, cv.c("kuro", 2))

    # Front swing arms (angled forward & inward, y=33..44)
    for i in range(12):
        ax = 15 + i
        ay = 35 + (i // 2)
        cv.rect(ax, ay - 1, ax + 1, ay + 2, O)
        cv.set(ax, ay, cv.c("red", 4))
        cv.set(ax, ay + 1, cv.c("red", 2))
    # Telescoping yellow inner slide + pad
    cv.rect(24, 41, 29, 45, O)
    cv.rect(25, 42, 28, 43, cv.c("yellow", 4))
    cv.hline(25, 28, 44, cv.c("yellow", 2))
    cv.set(26, 42, cv.c("kuro", 2))
    cv.set(27, 42, cv.c("kuro", 2))

    for i in range(12):
        ax = 48 - i
        ay = 35 + (i // 2)
        cv.rect(ax - 1, ay - 1, ax, ay + 2, O)
        cv.set(ax, ay, cv.c("red", 4))
        cv.set(ax, ay + 1, cv.c("red", 2))
    cv.rect(34, 41, 39, 45, O)
    cv.rect(35, 42, 38, 43, cv.c("yellow", 4))
    cv.hline(35, 38, 44, cv.c("yellow", 2))
    cv.set(36, 42, cv.c("kuro", 2))
    cv.set(37, 42, cv.c("kuro", 2))

    # Overhead hydraulic sync line / gantry bar option? Keep open top bay like classic 2-post lift,
    # with tall muscular twin columns (y=3..41) + top hydraulic motor pods!
    for idx, px in enumerate((6, 48)):
        # Main red steel I-beam column (width 10: px..px+9, y=5..41)
        cv.box_34(px, 5, px + 9, 41, 4, "red", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
        # Top cap plate & hydraulic cylinder cap (3/4 top detail)
        cv.rect(px + 2, 2, px + 7, 6, O)
        cv.rect(px + 3, 3, px + 6, 4, cv.c("steel", 5))
        cv.hline(px + 3, px + 6, 5, cv.c("steel", 3))

        # Inner channel track with gleaming chrome hydraulic piston rod
        track_x = px + 5 if idx == 0 else px + 2
        cv.rect(track_x, 10, track_x + 2, 38, O2)
        cv.vline(track_x + 1, 11, 37, cv.c("steel", 5))
        cv.vline(track_x + 2, 11, 24, cv.c("coolwhite", 5))
        # Safety lock teeth along column
        tooth_x = px + 2 if idx == 0 else px + 7
        for ty in range(12, 36, 3):
            cv.set(tooth_x, ty, cv.c("red", 0))

        # Carriage slider block at arm mount height (y=29..36)
        cx0 = px + 1 if idx == 0 else px
        cx1 = px + 10 if idx == 0 else px + 9
        cv.box_34(cx0, 28, cx1, 36, 2, "steel", out_col=O, hi=5, top_mid=4, front_hi=4, front_mid=3, front_lo=1)
        # Neon cyan hydraulic pressure stripe on carriage
        cv.hline(cx0 + 2, cx1 - 2, 32, cv.c("glass", 5))
        cv.set(cx0 + 2, 32, cv.c("glass", 6))

        # Gusset support struts at base of column
        gx = px - 2 if idx == 0 else px + 9
        cv.rect(gx, 34, gx + 2, 41, O)
        cv.vline(gx + 1, 35, 40, cv.c("red", 2))

    # Cyber Hydraulic Control Box + Motor Pod mounted on outer side of Right Post (x=56..62, y=14..28)
    cv.box_34(56, 15, 62, 27, 3, "kawara", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    # Glowing cyan telemetry mini-screen + E-stop red button + amber LED
    cv.rect(58, 19, 60, 21, cv.c("glass", 5))
    cv.set(58, 19, cv.c("glass", 6))
    cv.set(58, 23, cv.c("red", 4))   # E-stop
    cv.set(60, 23, cv.c("yellow", 5))  # Power LED
    cv.set(59, 25, cv.c("green", 4))
    # Hydraulic black motor cylinder above control box
    cv.rect(57, 9, 61, 15, O)
    cv.rect(58, 10, 60, 14, cv.c("kuro", 3))
    cv.vline(58, 10, 14, cv.c("kuro", 5))

    # Left post pressure gauge + coiled blue air hose snippet
    cv.rect(2, 17, 6, 22, O)
    cv.rect(3, 18, 5, 20, cv.c("coolwhite", 5))
    cv.set(4, 19, cv.c("red", 3))
    for hy in range(22, 31, 2):
        cv.set(3, hy, cv.c("glass", 4))
        cv.set(4, hy + 1, cv.c("glass", 2))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. cp-w03-gar-tool.png — 32x32 (2x2, Class A)
# Multi-drawer red steel mechanic tool chest topped with wrenches and diagnostics pad
# ---------------------------------------------------------------------------
def gen_tool(ramps: dict) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)
    O = cv.c("kuro", 0)

    # Caster wheels at bottom (y=27..30)
    for wx in (5, 23):
        cv.rect(wx, 27, wx + 3, 30, O)
        cv.rect(wx + 1, 27, wx + 2, 29, cv.c("steel", 3))
        cv.set(wx + 1, 29, cv.c("kuro", 2))
    # Ground contact shadow bar between wheels
    cv.hline(8, 23, 29, cv.c("kuro", 1))

    # Main red tool cabinet body (x=3..27, y=4..27) with deep 3/4 top tray (top_h=7 -> y=4..11)
    cv.box_34(3, 4, 27, 27, 7, "red", out_col=O, hi=5, top_mid=3, front_hi=3, front_mid=2, front_lo=1)

    # Recessed dark rubber top work-mat inside red rim (x=5..25, y=6..10)
    cv.rect(5, 5, 25, 10, cv.c("red", 1))
    cv.rect(5, 6, 25, 10, cv.c("kuro", 1))
    cv.hline(5, 25, 6, cv.c("kuro", 0))

    # Chrome wrenches on left of top mat
    cv.line(7, 7, 13, 7, cv.c("steel", 6))
    cv.set(6, 7, cv.c("coolwhite", 5))
    cv.set(14, 7, cv.c("steel", 5))
    cv.line(7, 9, 12, 9, cv.c("steel", 5))
    cv.set(9, 9, cv.c("orange", 4))  # screwdriver grip

    # Glowing Cyber Diagnostics Pad lying angled on right of top mat (x=15..24, y=6..10)
    cv.rect(15, 6, 24, 10, O)
    cv.rect(16, 7, 23, 9, cv.c("glass", 2))
    cv.hline(16, 21, 7, cv.c("glass", 6))
    cv.set(17, 8, cv.c("glass", 5))
    cv.set(19, 8, cv.c("green", 5))
    cv.set(21, 8, cv.c("pink", 4))
    cv.set(22, 8, cv.c("yellow", 5))

    # Chrome corner trim pillars on front face
    cv.vline(4, 12, 26, cv.c("red", 4))
    cv.vline(26, 12, 26, cv.c("red", 0))

    # 4 Stacked Drawers on Front Face (y=13..25)
    drawer_rows = [(13, 15), (16, 18), (19, 21), (22, 25)]
    for idx, (dy0, dy1) in enumerate(drawer_rows):
        # Drawer recessed border
        cv.hline(5, 25, dy0, cv.c("kuro", 1))
        cv.rect(6, dy0 + 1, 24, dy1, cv.c("red", 2 if idx < 3 else 1))
        cv.vline(6, dy0 + 1, dy1, cv.c("red", 3))
        # Brushed aluminum drawer pull bar across width
        cv.hline(7, 23, dy0 + 1, cv.c("steel", 5))
        cv.set(7, dy0 + 1, cv.c("coolwhite", 5))
        if idx == 0:
            # Keyhole + neon cyan status badge
            cv.set(23, dy0 + 1, cv.c("glass", 6))
            cv.set(15, dy0 + 1, cv.c("kuro", 1))
        if idx == 3:
            # Tall bottom drawer badge decal
            cv.hline(8, 11, dy1 - 1, cv.c("yellow", 4))

    # Chrome tubular push-handle on right side (x=27..30, y=9..17)
    cv.rect(27, 9, 30, 11, O)
    cv.hline(28, 29, 10, cv.c("steel", 6))
    cv.rect(28, 11, 30, 17, O)
    cv.vline(29, 11, 16, cv.c("steel", 5))
    cv.hline(27, 29, 16, cv.c("steel", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. cp-w03-gar-eng.png — 32x48 (2x3, Class A)
# Engine crane hoisting a detailed chrome-and-copper cyber hover-turbine block
# ---------------------------------------------------------------------------
def gen_eng(ramps: dict) -> Image.Image:
    cv = PixelCanvas(32, 48, ramps)
    O = cv.c("kuro", 0)

    # Floor V-legs of engine hoist extending forward (3/4 perspective on floor, y=35..46)
    # Left leg (x=3..8) & Right leg (x=23..28) + rear crossbar (y=34..37)
    cv.box_34(4, 33, 27, 37, 2, "red", out_col=O, hi=4, top_mid=3, front_hi=2, front_mid=1, front_lo=0)
    # Left forward leg
    cv.box_34(3, 35, 8, 44, 3, "red", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    cv.rect(3, 44, 7, 46, O)
    cv.rect(4, 44, 6, 45, cv.c("steel", 4))
    # Right forward leg
    cv.box_34(23, 35, 28, 44, 3, "red", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    cv.rect(24, 44, 28, 46, O)
    cv.rect(25, 44, 27, 45, cv.c("steel", 4))

    # Rear vertical mast of engine crane (behind turbine, x=5..10, y=5..35)
    cv.box_34(5, 5, 10, 34, 2, "red", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    # Diagonal hydraulic ram cylinder pushing boom (from x=9,y=18 to x=15,y=7)
    for i in range(10):
        rx = 9 + (i * 6) // 9
        ry = 18 - i
        cv.rect(rx - 1, ry - 1, rx + 2, ry + 1, O)
        cv.set(rx, ry, cv.c("orange", 4) if i < 6 else cv.c("coolwhite", 5))
        cv.set(rx + 1, ry, cv.c("orange", 2) if i < 6 else cv.c("steel", 4))

    # Overhead angled crane boom arm extending top-left to center-front (x=4..22, y=2..9)
    for i in range(18):
        bx = 4 + i
        by = 5 - (i // 6)
        cv.rect(bx, by - 1, bx + 1, by + 4, O)
        cv.set(bx, by, cv.c("red", 5))      # 3/4 top face of boom
        cv.set(bx, by + 1, cv.c("red", 4))
        cv.set(bx, by + 2, cv.c("red", 2))  # front face of boom
        cv.set(bx, by + 3, cv.c("red", 1))
    # Yellow tonnage stencil on boom + hook tip at x=17..21
    cv.set(13, 4, cv.c("yellow", 4))
    cv.set(14, 4, cv.c("yellow", 5))
    cv.rect(18, 2, 22, 7, O)
    cv.rect(19, 3, 21, 5, cv.c("yellow", 4))

    # Steel hoist chain & spreader bar (x=16..18, y=7..17)
    for cy in range(7, 16):
        cv.rect(16, cy, 18, cy, O)
        cv.set(17, cy, cv.c("steel", 6 if cy % 2 == 0 else 3))
    # Spreader chains to turbine lifting lugs
    cv.line(17, 14, 11, 18, O)
    cv.line(17, 14, 22, 18, O)
    cv.line(17, 15, 12, 18, cv.c("steel", 5))
    cv.line(17, 15, 21, 18, cv.c("steel", 5))

    # Suspended Cyber Hover-Turbine Engine Block (x=8..25, y=17..37)
    # 3/4 Top Valve Cover & Copper Induction Coils (y=17..23)
    cv.box_34(8, 17, 25, 36, 6, "steel", out_col=O, hi=6, top_mid=4, front_hi=4, front_mid=2, front_lo=1)

    # Ribbed chrome manifold & copper stator coils on top plane (y=18..22)
    for cx in (10, 12, 14):
        cv.vline(cx, 18, 22, cv.c("orange", 4))
        cv.set(cx, 18, cv.c("orange", 5))
    for cx in (19, 21, 23):
        cv.vline(cx, 18, 22, cv.c("orange", 4))
        cv.set(cx, 18, cv.c("orange", 5))
    # Central glowing cyan plasma rail on top of engine
    cv.rect(15, 18, 18, 22, cv.c("glass", 1))
    cv.hline(16, 17, 19, cv.c("glass", 6))
    cv.hline(16, 17, 20, cv.c("glass", 5))

    # Front circular Hover-Turbine Intake Fan Housing (center x=16..17, y=29)
    cv.ellipse_fill(16.5, 29.0, 5.5, 5.5, O)
    cv.ellipse_fill(16.5, 29.0, 4.4, 4.4, cv.c("steel", 4))
    cv.ellipse_fill(16.5, 29.0, 3.3, 3.3, cv.c("glass", 1))
    # Glowing cyan turbine blades + bright spinner hub
    cv.hline(14, 19, 29, cv.c("glass", 5))
    cv.vline(16, 26, 32, cv.c("glass", 5))
    cv.vline(17, 26, 32, cv.c("glass", 4))
    cv.set(16, 29, cv.c("coolwhite", 5))
    cv.set(17, 29, cv.c("glass", 6))

    # Copper side exhaust headers & lower oil sump pan (y=34..38)
    for sx in (7, 25):
        cv.rect(sx, 24, sx + 1, 32, O)
        cv.vline(sx if sx == 25 else sx + 1, 25, 31, cv.c("orange", 3))
    cv.rect(11, 35, 22, 38, O)
    cv.rect(12, 36, 21, 37, cv.c("kuro", 3))
    cv.set(14, 36, cv.c("pink", 4))  # sensor plug
    cv.set(19, 36, cv.c("yellow", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. cp-w03-gar-tire.png — 48x32 (3x2, Class A)
# Steel garage rack holding sleek wide cyber tires with glowing wheel hubs
# ---------------------------------------------------------------------------
def gen_tire(ramps: dict) -> Image.Image:
    cv = PixelCanvas(48, 32, ramps)
    O = cv.c("kuro", 0)

    def draw_upright_tire(tx: int, ty: int, hub_ramp: str) -> None:
        """Draw a wide 3/4 angled upright cyber tire (7px wide x 11px tall) showing tread + glowing rim sliver."""
        cv.rect(tx, ty, tx + 6, ty + 10, O)
        # Wide dark rubber tread with top-left highlight & tread grooves
        cv.rect(tx + 1, ty + 1, tx + 4, ty + 9, cv.c("asphalt", 2))
        cv.hline(tx + 1, tx + 4, ty + 1, cv.c("asphalt", 4))
        for gy in range(ty + 2, ty + 9, 2):
            cv.set(tx + 2, gy, cv.c("kuro", 1))
            cv.set(tx + 3, gy + 1, cv.c("asphalt", 3))
        # Right 3/4 visible sidewall & glowing neon alloy hub
        cv.vline(tx + 5, ty + 2, ty + 8, cv.c(hub_ramp, 4))
        cv.set(tx + 5, ty + 4, cv.c(hub_ramp, 5))
        cv.set(tx + 5, ty + 5, cv.c("coolwhite", 5))

    # Rear steel rack uprights (x=3..5 and x=34..36)
    cv.rect(3, 2, 6, 29, O)
    cv.vline(4, 3, 28, cv.c("kawara", 4))
    cv.vline(5, 3, 28, cv.c("kawara", 2))

    cv.rect(33, 2, 36, 29, O)
    cv.vline(34, 3, 28, cv.c("kawara", 4))
    cv.vline(35, 3, 28, cv.c("kawara", 2))

    # Top steel shelf crossbar (3/4 top face at y=3..5)
    cv.rect(3, 3, 36, 6, O)
    cv.hline(4, 35, 4, cv.c("kawara", 5))
    cv.hline(4, 35, 5, cv.c("kawara", 3))

    # Upper tier of 4 wide cyber tires (y=5..15)
    for idx, tx in enumerate((6, 13, 20, 27)):
        draw_upright_tire(tx, 5, "glass" if idx % 2 == 0 else "pink")

    # Mid shelf crossbar holding upper tires (y=14..17, drawn in front of tire bottoms)
    cv.rect(2, 14, 37, 17, O)
    cv.hline(3, 36, 15, cv.c("steel", 5))
    cv.hline(3, 36, 16, cv.c("steel", 2))
    # Hazard amber inventory barcode tags on mid beam
    cv.hline(6, 9, 15, cv.c("yellow", 4))
    cv.hline(28, 31, 15, cv.c("glass", 5))

    # Lower tier of 4 wide cyber tires (y=17..27)
    for idx, tx in enumerate((6, 13, 20, 27)):
        draw_upright_tire(tx, 17, "glass" if idx != 2 else "yellow")

    # Lower front retaining bar & front upright legs (y=26..30)
    cv.rect(2, 26, 37, 29, O)
    cv.hline(3, 36, 27, cv.c("steel", 4))
    cv.hline(3, 36, 28, cv.c("steel", 2))
    # Front post feet
    cv.rect(2, 13, 4, 30, O)
    cv.vline(3, 14, 29, cv.c("kawara", 4))
    cv.rect(35, 13, 37, 30, O)
    cv.vline(36, 14, 29, cv.c("kawara", 3))

    # Showcase Leaning Wide Cyber Racing Wheel on right (x=34..46, y=15..30)
    # Shows full circular tire tread + deep dish glowing neon cyan 5-spoke rim!
    cv.ellipse_fill(40.0, 22.5, 6.2, 7.2, O)
    cv.ellipse_fill(40.0, 22.5, 5.2, 6.2, cv.c("asphalt", 2))
    # Top-left tire shoulder highlight
    cv.set(37, 17, cv.c("asphalt", 4))
    cv.set(38, 17, cv.c("asphalt", 4))
    cv.set(36, 18, cv.c("asphalt", 4))
    # Glowing Neon Cyan Alloy Rim Hub inside tire
    cv.ellipse_fill(40.5, 22.5, 3.4, 4.2, cv.c("kuro", 1))
    cv.ellipse_fill(40.5, 22.5, 2.7, 3.4, cv.c("glass", 5))
    cv.ellipse_fill(40.5, 22.5, 1.5, 1.8, cv.c("kuro", 2))
    cv.set(40, 22, cv.c("coolwhite", 5))
    cv.set(41, 22, cv.c("glass", 6))
    cv.set(40, 19, cv.c("glass", 6))
    cv.set(40, 26, cv.c("glass", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. cp-w03-gar-diag.png — 32x48 (2x3, Class A)
# Rolling diagnostic terminal displaying a glowing 3D wireframe car engine telemetry
# ---------------------------------------------------------------------------
def gen_diag(ramps: dict) -> Image.Image:
    cv = PixelCanvas(32, 48, ramps)
    O = cv.c("kuro", 0)

    # Caster wheels at bottom (y=43..46)
    for wx in (5, 22):
        cv.rect(wx, 43, wx + 3, 46, O)
        cv.rect(wx + 1, 43, wx + 2, 45, cv.c("steel", 4))
    cv.hline(8, 22, 45, cv.c("kuro", 1))

    # Lower rolling server & oscilloscope cart cabinet (x=4..26, y=24..43)
    cv.box_34(4, 24, 26, 43, 5, "kawara", out_col=O, hi=5, top_mid=3, front_hi=3, front_mid=2, front_lo=1)

    # Slanted 3/4 backlit cyber keyboard & ECU breakout deck on shelf (x=6..24, y=25..28)
    cv.rect(6, 25, 24, 28, O)
    cv.rect(7, 26, 18, 27, cv.c("kuro", 2))
    for kx in range(8, 18, 2):
        cv.set(kx, 26, cv.c("glass", 5))
        cv.set(kx + 1, 27, cv.c("steel", 5))
    # Trackball / ECU dial pad on right of keyboard
    cv.rect(20, 26, 23, 27, cv.c("pink", 4))
    cv.set(21, 26, cv.c("pink", 5))

    # Front cabinet details (y=30..42): Oscilloscope bay + cooling vent slats
    cv.rect(6, 31, 16, 35, O)
    cv.rect(7, 32, 15, 34, cv.c("green", 0))
    # Green sine wave trace
    for wx, wy in ((7, 33), (8, 32), (9, 33), (10, 34), (11, 33), (12, 32), (13, 33), (14, 34)):
        cv.set(wx, wy, cv.c("green", 4))
    # Status LEDs & drive bays on right
    cv.rect(18, 31, 24, 35, O)
    cv.rect(19, 32, 23, 34, cv.c("kuro", 2))
    cv.set(20, 33, cv.c("yellow", 5))
    cv.set(22, 33, cv.c("glass", 6))
    # Cooling vent slots at bottom of cabinet
    for vy in (37, 39, 41):
        cv.hline(7, 23, vy, cv.c("kuro", 1))

    # Upper Heavy Display Hood (x=3..27, y=4..24) with 3/4 top bezel (y=4..8)
    cv.box_34(3, 4, 27, 24, 4, "steel", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    # Wireless telemetry antenna + glowing amber beacon on top plane
    cv.vline(7, 1, 4, O)
    cv.vline(8, 1, 4, cv.c("steel", 5))
    cv.set(8, 1, cv.c("glass", 6))
    cv.rect(21, 2, 24, 5, O)
    cv.rect(22, 3, 23, 4, cv.c("yellow", 5))

    # Recessed High-Contrast Cyber Screen (x=5..25, y=9..22)
    cv.rect(5, 9, 25, 22, O)
    cv.rect(6, 10, 24, 21, cv.c("glass", 0))
    # Subtle grid corner ticks
    cv.set(7, 11, cv.c("glass", 2))
    cv.set(23, 11, cv.c("glass", 2))

    # Glowing 3D Wireframe Car / Engine Telemetry Silhouette inside screen (x=7..18, y=12..19)
    # Car/engine wireframe outline in luminous cyan
    cv.hline(10, 15, 13, cv.c("glass", 5))   # roof/intake top
    cv.line(8, 16, 10, 13, cv.c("glass", 5))
    cv.line(15, 13, 18, 16, cv.c("glass", 5))
    cv.hline(7, 18, 16, cv.c("glass", 6))    # beltline
    cv.hline(8, 18, 18, cv.c("glass", 4))    # chassis bottom
    # Glowing magenta/amber engine core node inside wireframe
    cv.rect(12, 15, 14, 17, cv.c("pink", 4))
    cv.set(13, 16, cv.c("yellow", 5))
    # Wireframe wheels
    cv.set(9, 19, cv.c("glass", 6))
    cv.set(16, 19, cv.c("glass", 6))

    # Right telemetry HUD bar graphs (x=20..23, y=11..20)
    cv.vline(20, 14, 20, cv.c("green", 4))
    cv.set(20, 13, cv.c("green", 5))
    cv.vline(22, 12, 20, cv.c("pink", 4))
    cv.set(22, 11, cv.c("pink", 5))
    cv.vline(23, 16, 20, cv.c("yellow", 4))

    # Coiled OBD-cyber diagnostic cables hanging on right hook (x=26..30, y=25..38)
    cv.rect(26, 25, 29, 27, O)
    cv.set(27, 26, cv.c("steel", 5))
    for cy in range(27, 38):
        cx = 28 if cy % 3 != 0 else 29
        cv.rect(cx - 1, cy, cx + 1, cy, O)
        cv.set(cx, cy, cv.c("glass", 5) if cy % 2 == 0 else cv.c("pink", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. cp-w03-gar-weld.png — 32x32 (2x2, Class A)
# Wheeled welding rig carrying twin pressurized gas tanks and blue arc torch
# ---------------------------------------------------------------------------
def gen_weld(ramps: dict) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)
    O = cv.c("kuro", 0)

    # Cart steel baseplate & wheels (y=25..30)
    cv.rect(3, 25, 27, 28, O)
    cv.hline(4, 26, 26, cv.c("steel", 4))
    cv.hline(4, 26, 27, cv.c("steel", 2))
    # Rear heavy rubber wheel (left, x=3..8, y=23..30)
    cv.ellipse_fill(5.5, 26.5, 3.0, 3.2, O)
    cv.ellipse_fill(5.5, 26.5, 2.0, 2.2, cv.c("asphalt", 2))
    cv.set(5, 26, cv.c("steel", 5))
    cv.set(6, 27, cv.c("steel", 4))
    # Front swivel caster (right, x=22..25, y=27..30)
    cv.rect(22, 27, 25, 30, O)
    cv.rect(23, 28, 24, 29, cv.c("steel", 4))

    # Twin Pressurized Gas Cylinders at rear-left (x=4..16)
    # Cylinder 1 (Back-left: Tall Amber/Orange Plasma Gas Tank, x=4..10, y=3..25)
    cv.rect(4, 5, 10, 25, O)
    cv.rect(5, 4, 9, 5, O)
    cv.rect(5, 6, 9, 24, cv.c("orange", 3))
    cv.vline(6, 5, 24, cv.c("orange", 4))
    cv.set(6, 5, cv.c("orange", 5))
    cv.vline(9, 6, 24, cv.c("orange", 1))
    # Brass regulator valve & dial on Cylinder 1
    cv.rect(6, 1, 9, 4, O)
    cv.set(7, 2, cv.c("yellow", 5))
    cv.set(8, 3, cv.c("yellow", 3))

    # Cylinder 2 (Front-mid: Teal/Cyan Argon Shield Tank, x=9..15, y=5..26)
    cv.rect(9, 7, 15, 26, O)
    cv.rect(10, 6, 14, 7, O)
    cv.rect(10, 8, 14, 25, cv.c("teal", 2))
    cv.vline(11, 7, 25, cv.c("teal", 4))
    cv.set(11, 7, cv.c("teal", 5))
    cv.vline(14, 8, 25, cv.c("teal", 0))
    # Brass gauge on Cylinder 2
    cv.rect(11, 3, 14, 6, O)
    cv.set(12, 4, cv.c("coolwhite", 5))
    cv.set(13, 5, cv.c("yellow", 4))

    # Steel retention chain strapping both cylinders (y=16)
    cv.hline(5, 14, 16, cv.c("steel", 5))
    cv.hline(5, 14, 17, O)

    # Plasma Welder Inverter Unit on right of cart (x=14..27, y=10..27)
    cv.box_34(14, 10, 27, 27, 4, "blue", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    # Top carry handle on welder box
    cv.rect(18, 8, 23, 11, O)
    cv.hline(19, 22, 9, cv.c("steel", 5))

    # Welder Front Control Face (y=15..25)
    # Hazard yellow stripe
    cv.hline(15, 26, 15, cv.c("yellow", 4))
    # Digital glowing cyan amperage readout + voltage knobs
    cv.rect(16, 17, 21, 19, O)
    cv.rect(17, 18, 20, 18, cv.c("glass", 6))
    cv.set(23, 18, cv.c("red", 4))     # power toggle
    cv.set(25, 18, cv.c("yellow", 5))  # arc active LED
    # Lower louver vents & cable terminals
    for vy in (21, 23):
        cv.hline(16, 22, vy, cv.c("navy", 0))
    cv.set(24, 22, cv.c("orange", 4))  # + terminal
    cv.set(24, 24, cv.c("steel", 5))   # - ground

    # Flexible Torch Hose & Glowing Blue Plasma Arc Torch docked at right (x=25..30, y=12..25)
    for hy in range(18, 25):
        cv.rect(27, hy, 29, hy, O)
        cv.set(28, hy, cv.c("kuro", 3))
    # Angled torch wand + glowing electric cyan-white plasma tip at y=11..17
    cv.rect(27, 13, 30, 18, O)
    cv.vline(28, 14, 17, cv.c("red", 3))
    cv.vline(29, 14, 17, cv.c("kuro", 2))
    # Luminous blue plasma nozzle & arc spark
    cv.rect(27, 10, 30, 13, cv.c("glass", 3))
    cv.set(28, 11, cv.c("glass", 6))
    cv.set(29, 11, cv.c("white", 6))
    cv.set(28, 12, cv.c("glass", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. cp-w03-gar-work.png — 48x32 (3x2, Class A)
# Oil-stained steel mechanic bench with heavy vise, circuit parts, and work lamp
# ---------------------------------------------------------------------------
def gen_work(ramps: dict) -> Image.Image:
    cv = PixelCanvas(48, 32, ramps)
    O = cv.c("kuro", 0)

    # Bench Legs & Lower Structure first (x=3..44, y=17..30)
    # Left 3-drawer cabinet under bench (x=3..18, y=17..29)
    cv.box_34(3, 17, 18, 29, 1, "kawara", out_col=O, hi=4, top_mid=3, front_hi=3, front_mid=2, front_lo=1)
    for dy in (19, 22, 25):
        cv.rect(5, dy, 16, dy + 2, cv.c("red", 2))
        cv.hline(6, 15, dy, cv.c("steel", 5))
        cv.hline(5, 16, dy + 2, O)

    # Right steel legs & open lower storage shelf (x=18..44, y=17..29)
    # Rear dark shadow under bench
    cv.rect(19, 18, 42, 24, cv.c("kuro", 1))
    # Lower steel shelf (3/4 plane visible at y=24..27)
    cv.rect(18, 24, 43, 28, O)
    cv.rect(19, 25, 42, 26, cv.c("steel", 2))
    cv.hline(19, 42, 25, cv.c("steel", 3))
    # Spare parts box & amber oil can sitting on lower shelf
    cv.box_34(22, 20, 29, 26, 2, "blue", out_col=O, hi=4, top_mid=3, front_hi=2, front_mid=1, front_lo=0)
    cv.rect(33, 21, 37, 26, O)
    cv.rect(34, 22, 36, 25, cv.c("yellow", 3))
    cv.set(35, 20, cv.c("steel", 5))  # oil spout

    # Front-right tubular steel leg (x=41..44, y=17..30) & left foot
    cv.rect(41, 17, 44, 30, O)
    cv.vline(42, 18, 29, cv.c("kawara", 4))
    cv.vline(43, 18, 29, cv.c("kawara", 2))
    cv.rect(3, 28, 6, 30, O)
    cv.set(4, 29, cv.c("kawara", 3))

    # Broad 3/4 Workbench Steel Tabletop (x=2..45, y=8..18)
    cv.box_34(2, 8, 45, 18, 7, "steel", out_col=O, hi=5, top_mid=3, front_hi=4, front_mid=2, front_lo=1)
    # Oil stain smudges on brushed steel top (y=10..14)
    for ox, oy in ((13, 12), (14, 12), (14, 13), (15, 13), (31, 11), (32, 12)):
        cv.set(ox, oy, cv.c("asphalt", 1))
    for ox, oy in ((12, 12), (15, 12), (13, 13), (31, 12)):
        cv.set(ox, oy, cv.c("steel", 2))
    # Front steel apron edge rivets
    for rx in range(5, 44, 6):
        cv.set(rx, 16, cv.c("steel", 5))

    # Raised Rear Tool Rail / Mini Pegboard Lip along back of bench (x=3..35, y=4..9)
    cv.box_34(3, 4, 35, 9, 2, "kawara", out_col=O, hi=4, top_mid=3, front_hi=2, front_mid=1, front_lo=0)
    # Small colorful parts bins hooked to back rail
    for bx, bramp in ((6, "red"), (11, "yellow"), (28, "glass"), (32, "pink")):
        cv.rect(bx, 6, bx + 3, 9, O)
        cv.rect(bx + 1, 7, bx + 2, 8, cv.c(bramp, 4))

    # Heavy Bench Vise mounted on front-left corner (x=4..12, y=11..20)
    cv.box_34(5, 11, 11, 17, 3, "blue", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    # Chrome jaws of vise
    cv.hline(6, 10, 12, cv.c("coolwhite", 5))
    cv.hline(6, 10, 14, cv.c("coolwhite", 5))
    cv.hline(6, 10, 13, O)
    # Vise lead screw & T-handle sticking out front (y=17..21)
    cv.rect(7, 17, 9, 20, O)
    cv.set(8, 18, cv.c("steel", 6))
    cv.hline(5, 11, 20, O)
    cv.hline(6, 10, 19, cv.c("steel", 5))

    # Cyber-Circuit PCB & Soldering Mat in center of tabletop (x=17..29, y=10..15)
    cv.rect(17, 10, 28, 15, cv.c("teal", 1))
    cv.rect(18, 11, 25, 14, cv.c("green", 1))
    # Glowing gold/cyan PCB traces & microchips
    cv.rect(20, 12, 22, 13, cv.c("kuro", 1))
    cv.set(19, 12, cv.c("glass", 6))
    cv.set(23, 12, cv.c("yellow", 5))
    cv.set(24, 13, cv.c("pink", 4))
    cv.set(27, 11, cv.c("steel", 6))  # soldering iron

    # Articulated Cyber Work Lamp on right side (x=36..44, y=1..13)
    # Clamp base at x=41..43, y=9..12
    cv.rect(40, 9, 43, 12, O)
    cv.rect(41, 10, 42, 11, cv.c("kawara", 4))
    # Angled arm up-right then up-left to lamp hood
    cv.line(42, 9, 43, 4, O)
    cv.line(41, 9, 42, 4, cv.c("steel", 5))
    cv.line(42, 4, 37, 2, O)
    cv.line(42, 3, 37, 2, cv.c("steel", 5))
    # Glowing lamp shade pointing down-left onto tabletop (x=34..39, y=2..6)
    cv.rect(34, 2, 39, 6, O)
    cv.rect(35, 3, 38, 4, cv.c("kawara", 4))
    cv.hline(35, 38, 5, cv.c("glass", 6))
    cv.set(36, 5, cv.c("white", 6))
    # Subtle warm/cyan light spot on right tabletop beneath lamp
    cv.rect(34, 11, 38, 13, cv.c("steel", 5))
    cv.set(36, 12, cv.c("glass", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. cp-w03-gar-comp.png — 32x32 (2x2, Class A)
# Pressurized industrial air compressor tank with coiled yellow pneumatic hose
# ---------------------------------------------------------------------------
def gen_comp(ramps: dict) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)
    O = cv.c("kuro", 0)

    # Rear rubber wheels (left x=4..8, y=24..30) & front rubber vibration feet (right x=21..24, y=26..30)
    cv.ellipse_fill(6.0, 27.0, 2.8, 2.8, O)
    cv.ellipse_fill(6.0, 27.0, 1.8, 1.8, cv.c("asphalt", 2))
    cv.set(6, 27, cv.c("steel", 5))
    cv.rect(21, 26, 24, 30, O)
    cv.rect(22, 27, 23, 29, cv.c("kuro", 2))
    cv.hline(9, 21, 29, cv.c("kuro", 1))

    # Upper Compressor Pump & Electric Motor Assembly sitting on tank saddle (y=3..14)
    # Left Finned Cast-Iron Twin-Piston Pump Head (x=5..13, y=3..13)
    cv.rect(5, 3, 13, 14, O)
    for py in range(4, 13):
        col = cv.c("steel", 5 if py % 2 == 0 else 2)
        cv.hline(6, 12, py, col)
    cv.hline(6, 12, 4, cv.c("coolwhite", 5))
    # Copper air discharge pipe from pump down into tank (x=3..5, y=7..15)
    cv.rect(3, 7, 5, 15, O)
    cv.vline(4, 8, 14, cv.c("orange", 4))

    # Right Electric Motor & Belt Guard (x=14..24, y=5..14)
    cv.box_34(14, 5, 24, 14, 3, "kawara", out_col=O, hi=5, top_mid=4, front_hi=3, front_mid=2, front_lo=1)
    # Cyan power status LED on motor starter box
    cv.set(22, 9, cv.c("glass", 6))
    cv.set(22, 10, cv.c("green", 5))

    # Twin Circular Pressure Gauges & Red Regulator Knob at center-front (x=11..18, y=7..13)
    for gx in (11, 15):
        cv.rect(gx, 7, gx + 3, 11, O)
        cv.rect(gx + 1, 8, gx + 2, 10, cv.c("white", 6))
        cv.set(gx + 2, 9, cv.c("red", 3))
    cv.set(14, 12, cv.c("red", 5))

    # Horizontal Cylindrical Red Pressure Tank (x=2..27, y=13..26)
    # Rounded end caps + rich 3/4 cylindrical shading (top highlight -> mid red -> dark underside)
    cv.rect(4, 13, 25, 26, O)
    cv.rect(2, 15, 27, 24, O)
    cv.rect(3, 14, 26, 25, O)

    tank_bands = [
        (14, "red", 4),
        (15, "red", 5),  # 3/4 top specular highlight ridge
        (16, "red", 4),
        (17, "red", 3),
        (18, "red", 3),
        (19, "red", 2),
        (20, "red", 2),
        (21, "red", 2),
        (22, "red", 1),
        (23, "red", 1),
        (24, "red", 0),
    ]
    for ty, rname, ridx in tank_bands:
        x_start = 4 if ty in (14, 24) else 3
        x_end = 25 if ty in (14, 24) else 26
        cv.hline(x_start, x_end, ty, cv.c(rname, ridx))
    # Welded vertical seam bands on tank
    for sx in (8, 20):
        cv.vline(sx, 14, 24, cv.c("red", 1))
        cv.set(sx, 15, cv.c("red", 4))
    # Safety warning decal sticker on front of tank
    cv.rect(10, 17, 16, 20, cv.c("kuro", 1))
    cv.hline(11, 15, 18, cv.c("yellow", 4))
    cv.hline(11, 13, 19, cv.c("white", 5))

    # Pull handle on left end of tank (x=1..4, y=11..15)
    cv.rect(1, 11, 4, 14, O)
    cv.set(2, 12, cv.c("steel", 5))
    cv.set(3, 13, cv.c("steel", 4))

    # Coiled Bright Yellow Pneumatic Hose Reel mounted on right side (x=20..30, y=15..27)
    cv.ellipse_fill(25.0, 21.0, 4.8, 5.4, O)
    cv.ellipse_fill(25.0, 21.0, 3.8, 4.4, cv.c("yellow", 3))
    # Coiled hose concentric rings & shading
    cv.ellipse_fill(25.0, 21.0, 2.8, 3.2, cv.c("yellow", 5))
    cv.ellipse_fill(25.0, 21.0, 1.8, 2.0, cv.c("kuro", 2))
    cv.set(25, 21, cv.c("steel", 5))  # reel hub
    # Hose coil grooves
    for gy in (18, 20, 22, 24):
        cv.set(22, gy, cv.c("yellow", 2))
        cv.set(28, gy, cv.c("yellow", 1))
    # Brass quick-coupler air gun hanging at bottom-right (x=28..30, y=24..28)
    cv.rect(28, 24, 30, 28, O)
    cv.set(29, 25, cv.c("yellow", 5))
    cv.set(29, 26, cv.c("steel", 6))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. cp-w03-gar-oil.png — 32x32 (2x2, Class A)
# Metal parts-washer basin next to a funnel-topped mobile waste oil drum
# ---------------------------------------------------------------------------
def gen_oil(ramps: dict) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)
    O = cv.c("kuro", 0)

    # --- LEFT: Industrial Solvent Parts-Washer Basin on 4 Legs (x=1..18, y=4..29) ---
    # 4 angle-iron legs (y=19..29) + lower solvent shelf (y=24..27)
    cv.rect(2, 19, 4, 29, O)
    cv.vline(3, 20, 28, cv.c("teal", 2))
    cv.rect(15, 19, 17, 29, O)
    cv.vline(16, 20, 28, cv.c("teal", 1))
    # Lower shelf between legs
    cv.rect(3, 24, 16, 27, O)
    cv.hline(4, 15, 25, cv.c("steel", 3))
    cv.hline(4, 15, 26, cv.c("steel", 1))
    # Small red solvent pump drum under tub
    cv.rect(7, 20, 12, 26, O)
    cv.rect(8, 21, 11, 25, cv.c("red", 2))
    cv.vline(8, 21, 25, cv.c("red", 4))

    # Open hinged fire-safety lid angled behind tub (x=2..17, y=3..10)
    cv.box_34(2, 3, 17, 11, 2, "teal", out_col=O, hi=4, top_mid=3, front_hi=3, front_mid=1, front_lo=0)
    # Fusible link prop rod on left
    cv.line(4, 6, 4, 11, cv.c("steel", 5))

    # 3/4 Rectangular Wash Tub Basin (x=1..18, y=10..20)
    cv.box_34(1, 10, 18, 20, 5, "teal", out_col=O, hi=5, top_mid=3, front_hi=3, front_mid=2, front_lo=0)
    # Recessed solvent bath inside top plane (x=3..16, y=11..14)
    cv.rect(3, 11, 16, 14, O)
    cv.rect(4, 12, 15, 14, cv.c("teal", 1))
    # Shimmering cyan solvent surface + chrome gear soaking inside
    cv.hline(5, 8, 12, cv.c("glass", 5))
    cv.rect(10, 12, 13, 14, cv.c("steel", 5))
    cv.set(11, 13, cv.c("coolwhite", 5))
    # Flexible chrome gooseneck sprayer arcing over tub
    cv.set(7, 9, cv.c("steel", 6))
    cv.set(8, 9, cv.c("steel", 6))
    cv.set(9, 10, cv.c("steel", 5))
    cv.set(9, 11, cv.c("glass", 6))  # solvent stream
    # Hazard badge on front skirt of tub
    cv.rect(7, 17, 12, 18, cv.c("yellow", 4))

    # --- RIGHT: Funnel-Topped Mobile Waste-Oil Drain Drum (x=19..30, y=2..30) ---
    # Small caster dolly base (x=19..30, y=27..30)
    cv.rect(19, 27, 30, 30, O)
    cv.hline(20, 29, 28, cv.c("steel", 3))
    cv.set(21, 29, cv.c("steel", 5))
    cv.set(28, 29, cv.c("steel", 5))

    # Cylindrical Ribbed Waste-Oil Steel Drum (x=19..30, y=13..28)
    cv.rect(19, 13, 30, 28, O)
    # 3/4 drum top ellipse rim (y=13..15)
    cv.rect(20, 14, 29, 15, cv.c("asphalt", 4))
    cv.hline(21, 27, 14, cv.c("steel", 4))
    # Vertical cylindrical shading across x=20..29, y=16..27
    drum_cols = [
        cv.c("asphalt", 3),
        cv.c("asphalt", 4),  # left specular ridge
        cv.c("asphalt", 3),
        cv.c("asphalt", 2),
        cv.c("asphalt", 2),
        cv.c("asphalt", 1),
        cv.c("asphalt", 1),
        cv.c("kuro", 1),
        cv.c("kuro", 1),
        cv.c("kuro", 0),
    ]
    for dx, dcol in enumerate(drum_cols):
        cv.vline(20 + dx, 16, 27, dcol)
    # Horizontal drum ribs + hazard yellow band (y=19..22)
    cv.hline(20, 29, 18, O)
    for dx in range(20, 29):
        yidx = 4 if dx in (21, 22) else (3 if dx < 26 else 1)
        cv.vline(dx, 19, 21, cv.c("yellow", yidx))
    # Bio/Oil hazard diamond in middle of yellow band
    cv.set(24, 20, cv.c("kuro", 1))
    cv.set(25, 20, cv.c("red", 3))
    cv.hline(20, 29, 22, O)
    # Sight-glass oil level tube on side of drum
    cv.vline(22, 23, 26, cv.c("glass", 4))
    cv.set(22, 25, cv.c("darkwood", 2))
    cv.set(22, 26, cv.c("darkwood", 1))

    # Telescoping Chrome Drain Pipe (x=23..26, y=8..14)
    cv.rect(23, 8, 26, 14, O)
    cv.vline(24, 8, 14, cv.c("coolwhite", 5))
    cv.vline(25, 8, 14, cv.c("steel", 3))
    cv.set(26, 11, cv.c("red", 4))  # height lock thumbscrew

    # Wide 3/4 Funnel Drain Pan at Top (x=19..30, y=2..8)
    cv.ellipse_fill(24.5, 4.5, 5.5, 2.6, O)
    # Outer red/amber funnel rim + dark waste oil pool inside
    cv.ellipse_fill(24.5, 4.5, 4.5, 1.8, cv.c("red", 3))
    cv.ellipse_fill(24.5, 4.5, 3.5, 1.1, cv.c("darkwood", 1))
    cv.set(23, 4, cv.c("steel", 4))  # mesh screen glint
    # Tapered funnel cone underside (y=6..8)
    cv.rect(21, 6, 28, 7, O)
    cv.hline(22, 27, 6, cv.c("red", 2))
    cv.rect(22, 7, 27, 8, O)
    cv.hline(23, 26, 7, cv.c("red", 1))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. cp-w03-gar-pit.png — 48x32 (3x2, Class C, decal=true)
# Walkable stained garage concrete patch framed with faded yellow bay stripes
# ---------------------------------------------------------------------------
def gen_pit(ramps: dict) -> Image.Image:
    cv = PixelCanvas(48, 32, ramps)

    # Walkable Class C concrete service-bay slab (calm contrast, flat flush decal, x=1..46, y=1..30)
    # Outer expansion-joint bevel border
    cv.rect(2, 1, 45, 30, cv.c("tarmac", 0))
    cv.rect(1, 2, 46, 29, cv.c("tarmac", 0))
    cv.rect(2, 2, 45, 29, cv.c("tarmac", 3))

    # Subtle concrete slab texture & expansion seam grid
    for y in range(2, 30):
        for x in range(2, 46):
            h = (x * 13 + y * 29 + (x ^ y) * 7) % 19
            if h in (0, 1):
                cv.set(x, y, cv.c("tarmac", 2))
            elif h == 2:
                cv.set(x, y, cv.c("tarmac", 4))
    # Expansion joint lines
    cv.hline(2, 45, 15, cv.c("tarmac", 1))
    cv.vline(24, 2, 29, cv.c("tarmac", 1))

    # Faded yellow-and-tarmac diagonal hazard bay stripes around outer border frame (2px wide inset at x=3..44, y=3..28)
    def paint_faded_hazard(x: int, y: int) -> None:
        band = ((x + y) // 3) % 2
        wear = (x * 17 + y * 31) % 7
        if band == 0:
            if wear == 0:
                cv.set(x, y, cv.c("tarmac", 3))  # worn paint chip
            elif wear in (1, 2):
                cv.set(x, y, cv.c("straw", 2))   # muted faded yellow
            else:
                cv.set(x, y, cv.c("yellow", 2))  # weathered safety yellow
        else:
            cv.set(x, y, cv.c("tarmac", 1))

    for x in range(3, 45):
        for y in (3, 4, 27, 28):
            paint_faded_hazard(x, y)
    for y in range(5, 27):
        for x in (3, 4, 43, 44):
            paint_faded_hazard(x, y)

    # Flush central floor drainage grate strip (x=14..33, y=13..18)
    cv.rect(14, 13, 33, 18, cv.c("tarmac", 0))
    cv.rect(15, 14, 32, 17, cv.c("steel", 2))
    for gx in range(16, 32, 2):
        cv.vline(gx, 14, 17, cv.c("kuro", 1))
        cv.set(gx + 1, 14, cv.c("steel", 3))

    # Organic garage oil & coolant stain puddle overlapping concrete & edge of grate
    # Outer damp oil halo
    cv.ellipse_fill(22.0, 17.5, 11.5, 6.2, cv.c("tarmac", 1))
    cv.ellipse_fill(28.0, 12.5, 6.5, 3.8, cv.c("tarmac", 1))
    cv.ellipse_fill(14.5, 20.5, 5.0, 3.0, cv.c("tarmac", 1))
    # Re-etch grate slots where oil halo overlaps so grate stays readable
    cv.rect(15, 14, 32, 17, cv.c("steel", 1))
    for gx in range(16, 32, 2):
        cv.vline(gx, 14, 17, cv.c("kuro", 0))

    # Darker thicker waste-oil core puddle (lower-center & upper-right spill)
    cv.ellipse_fill(21.5, 19.5, 7.5, 3.8, cv.c("asphalt", 0))
    cv.ellipse_fill(28.5, 12.0, 4.2, 2.2, cv.c("asphalt", 0))
    cv.ellipse_fill(20.5, 19.5, 4.5, 2.1, cv.c("kuro", 0))

    # Subtle cyberpunk iridescent oil-slick sheen (muted cyan/teal/plum shimmer)
    for sx, sy, sr, si in (
        (19, 19, "glass", 2),
        (20, 19, "glass", 3),
        (21, 20, "teal", 2),
        (23, 20, "pink", 1),
        (24, 19, "ink", 2),
        (28, 12, "glass", 2),
        (29, 12, "pink", 1),
    ):
        cv.set(sx, sy, cv.c(sr, si))

    # Small scattered oil droplets
    for dx, dy in ((10, 11), (11, 12), (35, 21), (36, 22), (12, 24)):
        cv.set(dx, dy, cv.c("asphalt", 0))

    return cv.to_image()


# ---------------------------------------------------------------------------
# Preview Contact Sheet Builder: preview_4x.png (5x2 grid, 4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
def build_preview_4x(items: list[tuple[str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 288, 252
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (filename, im) in enumerate(items):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Card background
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(32, 35, 48, 255),
            outline=(66, 74, 98, 255),
        )
        # Checkerboard stage inside card
        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 28, x0 + cell_w - 13, y0 + cell_h - 13
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(26, 28, 40, 255), outline=(50, 56, 74, 255))
        for cy in range(sy0 + 1, sy1, 16):
            for cx in range(sx0 + 1, sx1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 1), min(cy + 15, sy1 - 1)],
                        fill=(34, 37, 52, 255),
                    )

        w, h = im.size
        stem = filename.replace(".png", "")
        draw.text((x0 + 12, y0 + 10), f"{idx + 1}. {stem} ({w}x{h})", fill=(224, 232, 246, 255))

        # 4x NEAREST main render centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x native inset box in top-right corner of stage
        ix1, iy0 = sx1 - 4, sy0 + 4
        ix0, iy1 = ix1 - (w + 8), iy0 + (h + 8)
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(18, 20, 30, 255), outline=(92, 136, 176, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    sheet.save(out_path)


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    specs: list[tuple[str, tuple[int, int], callable]] = [
        ("cp-w03-gar-lift.png", (64, 48), gen_lift),
        ("cp-w03-gar-tool.png", (32, 32), gen_tool),
        ("cp-w03-gar-eng.png", (32, 48), gen_eng),
        ("cp-w03-gar-tire.png", (48, 32), gen_tire),
        ("cp-w03-gar-diag.png", (32, 48), gen_diag),
        ("cp-w03-gar-weld.png", (32, 32), gen_weld),
        ("cp-w03-gar-work.png", (48, 32), gen_work),
        ("cp-w03-gar-comp.png", (32, 32), gen_comp),
        ("cp-w03-gar-oil.png", (32, 32), gen_oil),
        ("cp-w03-gar-pit.png", (48, 32), gen_pit),
    ]

    rendered: list[tuple[str, Image.Image]] = []
    for fname, expected_size, fn in specs:
        im = fn(ramps)
        assert im.size == expected_size, f"{fname}: expected {expected_size}, got {im.size}"
        out_file = PIECES_DIR / fname
        im.save(out_file)
        rendered.append((fname, im))
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({im.width}x{im.height})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
