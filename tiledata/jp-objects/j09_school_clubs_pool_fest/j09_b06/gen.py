#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b06
(운동장·야구·축구·육상·테니스 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
"""

from __future__ import annotations

import json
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
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j09-baseball-backstop (64x48, 4x3, Class A)
# 야구부 철망 백네트 (어두운 초록색 상단 사선 오버행 후드와 초록 강철 프레임 다이아몬드 철망 백네트)
# ==============================================================================
def gen_baseball_backstop() -> None:
    c = Canvas(64, 48)
    gr = P["green"]
    md = P["midori"]
    fl = P["foliage"]
    sl = P["steel"]
    cc = P["concrete"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow along full backstop curb & post footings
    c.shadow_rect(4, 41, 60, 46, pv[0], pv[1])

    # --- 1. Lower Concrete Curb & Padded Dark-Green Safety Cushion Wall (x=4..59, y=35..44) ---
    # 3/4 Top ledge of the padded lower backstop wall (y=35..38)
    c.fill_rect(4, 35, 59, 38, gr[0])
    c.hline(5, 58, 36, gr[3])
    c.hline(5, 38, 36, gr[4])  # sunlit top-left cushion lip
    c.hline(5, 58, 37, gr[2])
    # Front padded vinyl safety cushion panels (3 bays: x=8..21, 25..38, 42..55, y=38..42)
    c.fill_rect(4, 38, 59, 43, gr[0])
    for bx1, bx2 in ((8, 21), (25, 38), (42, 55)):
        c.fill_rect(bx1, 38, bx2, 42, gr[1])
        c.hline(bx1, bx2, 38, gr[3])
        c.vline(bx1, 38, 42, gr[2])
        # Vertical vinyl pad quilting seams
        for qx in range(bx1 + 4, bx2, 4):
            c.vline(qx, 39, 42, gr[0])
            c.vline(qx + 1, 39, 41, gr[2])
    # Yellow/white safety caution target stripe on center home-plate pad (x=29..34, y=39..41)
    c.stroke_rect(29, 39, 34, 41, yl[4])
    c.fill_rect(30, 40, 33, 40, gr[1])

    # Concrete footing curb below vinyl pad (y=43..44)
    c.hline(5, 58, 43, cc[4])
    c.hline(5, 58, 44, cc[1])
    c.set(4, 44, cc[0])
    c.set(59, 44, cc[0])

    # --- 2. Main Vertical Chain-Link Screen (x=5..58, y=12..35) ---
    # Crisp 1px open-diamond green-coated galvanized wire mesh across 3 bays
    for bx1, bx2 in ((8, 21), (25, 38), (42, 55)):
        for y in range(13, 35):
            for x in range(bx1, bx2 + 1):
                if y == 13:
                    # Cast shadow right under the angled overhang hood
                    if (x + y) % 2 == 0:
                        c.set(x, y, md[1])
                else:
                    # Authentic diamond chain-link weave with transparent apertures!
                    if (x + y) % 2 == 0:
                        wire = md[5] if ((x - y) % 4 == 0 and x + y < 68) else md[3]
                        if y >= 31:
                            wire = md[2]
                        c.set(x, y, wire)

    # Horizontal mid tension steel rail across all 3 bays (y=24..25)
    c.hline(7, 56, 24, gr[3])
    c.hline(7, 56, 25, gr[0])
    # Top main eave crossbar pipe where vertical wall meets overhang (y=11..12)
    c.hline(5, 58, 11, gr[3])
    c.hline(5, 58, 12, gr[0])

    # 4 Main Upright Green Tubular Steel Columns (x=5..7, 22..24, 39..41, 56..58, y=11..44)
    post_xs = (5, 22, 39, 56)
    for px in post_xs:
        c.vline(px, 11, 43, gr[0])
        c.vline(px + 1, 11, 43, gr[4] if px <= 39 else gr[3])
        c.vline(px + 2, 11, 43, gr[1])
        # Steel clamp collars at mid-rail & curb
        for cy in (12, 24, 35):
            c.hline(px, px + 2, cy, sl[4])
            c.set(px + 2, cy, sl[2])
        # Heavy concrete pier anchor block at base (y=42..45)
        c.fill_rect(px - 1, 42, px + 3, 45, cc[1])
        c.hline(px, px + 2, 42, cc[5])
        c.fill_rect(px, 43, px + 2, 44, cc[3])

    # --- 3. Angled Dark-Green Top Overhang Hood (3/4 Forward-Sloping Canopy, y=2..11) ---
    # Back top bar is at y=2..3 (x=6..57), sloping forward & slightly out to front lip y=10..11 (x=3..60)
    # Rear upper header bar (x=5..58, y=2..3)
    c.hline(5, 58, 2, gr[0])
    c.hline(6, 57, 3, gr[2])

    # Fill the 3 sloped hood mesh bays between angled cantilever arms
    for y in range(4, 10):
        # Slight orthographic 3/4 canopy depth: dense dark-green hood mesh + sun glints
        for bx1, bx2 in ((7, 21), (25, 38), (42, 56)):
            for x in range(bx1, bx2 + 1):
                if (x + y) % 2 == 0:
                    c.set(x, y, gr[3] if (x + y < 44) else md[3])
                elif (x * 3 + y) % 4 == 0:
                    c.set(x, y, fl[1])  # foreshortened denser overhead mesh wires

    # Front overhang lip bar (projecting forward toward viewer at y=9..10, x=3..60)
    c.hline(3, 60, 9, gr[0])
    c.hline(4, 59, 10, gr[4])
    c.hline(40, 59, 10, gr[3])
    c.hline(3, 60, 11, gr[0])

    # 4 Angled Cantilever Hood Truss Struts connecting rear bar (y=3) forward to front lip (y=10)
    for idx, px in enumerate(post_xs):
        # Slight outward flare at extreme left/right overhang arms for crisp 3/4 hood silhouette
        top_x = px + (1 if idx == 0 else (-1 if idx == 3 else 0))
        bot_x = px - (1 if idx == 0 else (-1 if idx == 3 else 0))
        for step in range(8):
            sy = 3 + step
            sx = int(round(top_x + (bot_x - top_x) * (step / 7.0)))
            c.set(sx, sy, gr[0])
            c.set(sx + 1, sy, gr[4] if idx < 3 else gr[3])
            c.set(sx + 2, sy, gr[1])
        # Under-hood diagonal knee brace triangle visible below overhang (y=12..15)
        c.set(px + 1, 13, sl[3])
        c.set(px + 1, 14, sl[2])

    # Crisp white foul-pole / center guideline marker plaque on upper center truss (x=30..33, y=10..11)
    c.hline(30, 33, 10, wh[6])
    c.hline(30, 33, 11, cw[2])

    c.save("jp-j09-baseball-backstop")


# ==============================================================================
# 2. jp-j09-baseball-dugout (64x48, 4x3, Class A)
# 야구부 벤치 덕아웃 (골강판 지붕 덕아웃 벤치, 나무 배트 거치대, 검은 타자 헬멧, 빨간 워터저그. 사람 없음!)
# ==============================================================================
def gen_baseball_dugout() -> None:
    c = Canvas(64, 48)
    kw = P["kawara"]
    sl = P["steel"]
    cc = P["concrete"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    gr = P["green"]
    pv = P["pavement"]

    # Ground contact shadow beneath concrete dugout slab
    c.shadow_rect(3, 41, 61, 46, pv[0], pv[1])

    # --- 1. Concrete Dugout Floor Slab & Shaded Back Cinderblock Wall (x=4..59, y=15..44) ---
    # Concrete base platform (y=37..44)
    c.fill_rect(4, 37, 59, 44, cc[0])
    c.fill_rect(5, 37, 58, 41, cc[3])  # shaded dugout concrete floor
    c.hline(5, 58, 41, cc[4])          # sunlit front slab lip
    c.fill_rect(5, 42, 58, 43, cc[2])  # front step riser
    c.hline(4, 59, 44, cc[0])

    # Shaded interior rear concrete block wall (x=6..57, y=15..37)
    for y in range(15, 37):
        for x in range(6, 58):
            mortar = (y % 4 == 1) or ((x + (4 if (y // 4) % 2 else 0)) % 8 == 0)
            if y <= 17:
                c.set(x, y, cc[0])  # deep eave shadow under corrugated roof
            elif mortar:
                c.set(x, y, cc[1])
            else:
                c.set(x, y, cc[2] if y < 30 else cc[1])

    # Green painted school baseball club schedule/lineup chalkboard on back wall (x=22..38, y=18..24)
    c.fill_rect(22, 18, 38, 24, wd[2])
    c.fill_rect(23, 19, 37, 23, gr[1])
    # Tiny chalk innings grid lines & batting order marks
    c.hline(24, 36, 20, wh[5])
    for gx in range(26, 36, 3):
        c.vline(gx, 20, 22, gr[3])
    c.set(25, 22, yl[4])
    c.set(31, 21, wh[6])

    # Side shelter partition walls (left x=4..6, right x=57..59, y=15..42)
    for sx in (4, 57):
        c.fill_rect(sx, 15, sx + 2, 42, sl[1])
        c.vline(sx + 1, 15, 41, gr[2] if sx == 4 else gr[1])

    # --- 2. Left Interior: Wooden Bat Rack with 5 Upright Baseball Bats (x=8..18, y=19..40) ---
    # Bat barrels sticking up (alloy silver, gold alloy, natural ash, dark maple, silver)
    bat_specs = [
        (9, 20, sl[5], sl[3], kr[1]),
        (11, 19, cd[6], cd[4], kr[2]),
        (13, 20, yl[4], yl[2], rd[2]),
        (15, 19, wd[5], wd[3], wh[5]),
        (17, 21, cw[4], sl[3], kr[1]),
    ]
    for bx, by_top, b_hi, b_sh, grip_c in bat_specs:
        # Thick upper barrel (y=by_top..by_top+7)
        c.vline(bx, by_top, by_top + 7, b_hi)
        c.set(bx, by_top, wh[6] if b_hi in (sl[5], cw[4]) else b_hi)
        # Tapered handle & grip tape down to bottom tray (y=by_top+8..38)
        c.vline(bx, by_top + 8, 34, grip_c)
        c.vline(bx, 35, 38, b_sh)

    # Wooden bat rack frame (upper notched rail y=27..28, lower base box y=36..40)
    c.fill_rect(7, 36, 19, 40, dw[1])
    c.hline(8, 18, 36, cd[4])
    c.fill_rect(8, 37, 18, 39, wd[3])
    c.vline(7, 26, 40, dw[1])
    c.vline(8, 26, 39, cd[4])
    c.vline(18, 26, 39, wd[4])
    c.vline(19, 26, 40, dw[1])
    c.hline(7, 19, 27, cd[5])
    c.hline(7, 19, 28, dw[2])

    # --- 3. Center Interior: Long Wooden Players' Bench + 3 Glossy Black Batting Helmets (x=20..46, y=25..40) ---
    # Bench steel legs (x=22, 33, 44, y=35..40)
    for lx in (22, 33, 44):
        c.vline(lx, 35, 40, sl[1])
        c.vline(lx + 1, 35, 40, sl[3])
        c.hline(lx, lx + 1, 40, kr[0])

    # Wooden backrest plank (x=21..45, y=25..28)
    c.fill_rect(21, 25, 45, 28, dw[1])
    c.hline(22, 44, 26, cd[4])
    c.hline(22, 44, 27, wd[4])

    # 3/4 Bench seat plank (x=20..46, y=31..35 — 3px visible top plane + 1px front bevel + shadow)
    c.fill_rect(20, 31, 46, 35, dw[1])
    c.hline(21, 45, 32, cd[5])
    c.hline(21, 45, 33, cd[4])
    c.hline(21, 45, 34, cd[6])  # crisp front plank edge highlight

    # Three glossy black batting helmets resting neatly on the dugout bench! (NO people)
    for hx in (23, 30, 37):
        # Contact shadow on bench plank
        c.hline(hx, hx + 4, 33, dw[1])
        # Glossy dome + visor + earflap (x=hx..hx+4, y=28..32)
        c.fill_rect(hx, 29, hx + 4, 32, kr[1])
        c.hline(hx + 1, hx + 3, 28, kr[2])
        c.set(hx + 1, 29, kr[6])  # glossy specular reflection dot!
        c.set(hx + 2, 28, kr[4])
        c.set(hx + 2, 30, wh[6])  # tiny white high-school baseball cap emblem letter!
        c.hline(hx, hx + 4, 32, kr[0])
        c.set(hx + 4, 31, kr[0])  # bill/visor tip facing right

    # Small white scorebook binder on right end of bench (x=42..45, y=31..33)
    c.fill_rect(42, 31, 44, 33, wh[5])
    c.set(43, 32, rd[3])

    # --- 4. Right Interior: Red Insulated Water Cooler Jug on Stand (x=48..56, y=24..40) ---
    # Compact steel stool stand (x=48..55, y=34..40)
    c.fill_rect(48, 34, 55, 36, sl[1])
    c.hline(49, 54, 35, sl[4])
    c.vline(49, 36, 40, sl[2])
    c.vline(54, 36, 40, sl[2])

    # Iconic bright red cylindrical sports water cooler jug (x=48..55, y=24..34)
    # Screw-on white insulated top lid in 3/4 view (y=24..26)
    c.fill_rect(49, 24, 54, 26, cw[1])
    c.hline(49, 54, 24, wh[6])
    c.hline(49, 54, 25, wh[5])
    # Red cooler drum body (y=27..34) with white grip handles & bottom spigot tap
    for y in range(27, 35):
        c.set(48, y, rd[0])
        c.set(49, y, rd[3])
        c.set(50, y, rd[4])  # cylindrical highlight
        c.set(51, y, rd[3])
        c.set(52, y, rd[2])
        c.set(53, y, rd[2])
        c.set(54, y, rd[1])
        c.set(55, y, rd[0])
    # White horizontal brand stripe & white push-button spigot tap at bottom front
    c.hline(49, 54, 29, wh[5])
    c.set(47, 28, wh[5])  # left side carry handle ear
    c.set(56, 28, cw[3])  # right side carry handle ear
    c.set(51, 33, wh[6])  # front spigot tap
    c.set(51, 34, cw[3])

    # --- 5. Corrugated Sloped Dugout Shelter Roof (3/4 Top Plane, x=2..61, y=3..15) ---
    # Deep 10px 3/4 corrugated green-blue steel roof plane (y=3..12) + front fascia gutter (y=13..14)
    c.hline(3, 60, 3, kw[0])
    for y in range(4, 13):
        c.set(2, y, kw[0])
        c.set(61, y, kw[0])
        for x in range(3, 61):
            # Crisp 3px-period corrugated wave ribs running front-to-back!
            phase = (x - 3) % 3
            if phase == 0:
                col = kw[6] if (x + y * 2 < 68) else kw[5]
                if y == 4:
                    col = kw[7]
            elif phase == 1:
                col = kw[4] if y < 10 else kw[3]
            else:
                col = kw[2]
            c.set(x, y, col)

    # Front metal roof fascia trim & rain gutter lip (y=13..15)
    c.hline(2, 61, 13, gr[4])
    c.hline(2, 61, 14, gr[2])
    c.hline(2, 61, 15, kw[0])

    # Front steel corner support pillars (x=4..5 & x=58..59, y=15..42)
    for px in (4, 58):
        c.vline(px, 15, 42, sl[4] if px == 4 else sl[3])
        c.vline(px + 1, 15, 42, sl[1])

    c.save("jp-j09-baseball-dugout")


# ==============================================================================
# 3. jp-j09-soccer-goal-net (64x48, 4x3, Class A)
# 운동장 축구 골대와 그물망 (하얀 강철 프레임과 흙 운동장에 고정된 선명한 대각선 하얀 그물망)
# ==============================================================================
def gen_soccer_goal_net() -> None:
    c = Canvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    st = P["straw"]
    wd = P["wood"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadows under rear base frame (y=34..36) and front goalposts (y=41..45)
    c.shadow_rect(8, 33, 55, 36, pv[1], pv[2])
    c.shadow_oval(7, 43, 4.5, 2.0, pv[0], pv[1])
    c.shadow_oval(56, 43, 4.5, 2.0, pv[0], pv[1])

    # --- 1. Rear Ground Frame & Heavy Canvas Anchor Sandbags (x=8..55, y=31..35) ---
    # Rear white/galvanized bottom stabilization pipe resting on the field (y=33..34)
    c.hline(8, 55, 32, cw[1])
    c.hline(8, 55, 33, cw[4])
    c.hline(8, 55, 34, cw[0])

    # Side ground return bars connecting front post feet (y=42) back-inward slightly?
    # STRICT RULE: NO 1-point trapezoid! Keep orthographic vertical alignment (x=6..8 left, x=55..57 right)!
    # Instead, in pure orthographic 3/4 top-down, rear frame aligns vertically (x=7..56) shifted UP in Y!
    c.hline(7, 56, 32, cw[1])
    c.hline(7, 56, 33, cw[4])
    c.hline(7, 56, 34, cw[0])

    # Three khaki/canvas field weight sandbags clamping the rear base bar (x=13..19, 29..34, 44..50)
    for sx1, sx2 in ((13, 19), (29, 34), (44, 50)):
        c.fill_rect(sx1, 31, sx2, 34, st[1])
        c.hline(sx1 + 1, sx2 - 1, 31, st[4])
        c.hline(sx1 + 1, sx2 - 1, 32, st[3])
        c.hline(sx1, sx2, 34, wd[1])

    # --- 2. Rear Net Wall (x=8..55, y=6..32) ---
    # Rear upper net support pipe / tension cable (x=7..56, y=5..6)
    c.hline(7, 56, 5, cw[1])
    c.hline(8, 55, 6, cw[4])

    # Rear curved steel D-stanchion pipes at left (x=7..8) & right (x=55..56) running y=6..33
    for rx in (7, 55):
        c.vline(rx, 6, 33, cw[1])
        c.vline(rx + 1, 6, 33, cw[3])

    # Crisp diagonal white cord netting on the vertical back plane (y=15..32)
    for y in range(15, 33):
        for x in range(9, 55):
            # Crisp 3px diamond cord mesh so field tiles show through the holes cleanly!
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                # Net knot intersection
                c.set(x, y, wh[5] if y < 26 else cw[4])
            elif d1 or d2:
                c.set(x, y, cw[3] if y < 27 else cw[2])

    # --- 3. 3/4 Top Net Roof Plane (Orthographic 8px Deep Top Mesh, x=7..56, y=5..12) ---
    # Connects rear upper support bar (y=5..6) forward to main front crossbar (y=12..14)
    for y in range(6, 12):
        for x in range(8, 56):
            d1 = (x + y * 2) % 4 == 0
            d2 = (x - y * 2) % 4 == 0
            if d1 and d2:
                c.set(x, y, wh[6])
            elif d1 or d2:
                c.set(x, y, wh[4] if x < 42 else cw[4])
    # Left & right top steel elbow brackets connecting front crossbar back to rear stanchions (y=5..12)
    for ex in (6, 56):
        c.vline(ex, 5, 12, cw[0])
        c.vline(ex + 1, 5, 12, wh[5])
        c.set(ex + 1, 5, wh[6])

    # --- 4. Main Gleaming White Cylindrical Steel Front Goalposts & Crossbar (x=5..58, y=11..43) ---
    # Horizontal front crossbar (x=5..58, y=11..14 — 4px thick cylindrical white steel pipe)
    c.hline(5, 58, 11, cw[0])
    c.hline(6, 57, 12, wh[6])  # bright top sun highlight
    c.hline(6, 57, 13, wh[5])  # front face
    c.hline(6, 57, 14, cw[1])  # underside shadow + black net clips
    for hx in range(9, 55, 4):
        c.set(hx, 14, sl[1])   # net fastening hooks along crossbar underside

    # Left & Right front vertical goalposts (x=5..8 and x=55..58, y=11..43)
    for px in (5, 55):
        c.vline(px, 12, 42, cw[0])
        c.vline(px + 1, 12, 42, wh[6])  # gleaming cylindrical highlight
        c.vline(px + 2, 12, 42, wh[4])
        c.vline(px + 3, 12, 42, cw[1])
        # Corner weld gusset plates at top inside corners (y=15..16)
        gx = px + 4 if px == 5 else px - 1
        c.set(gx, 15, cw[3])
        c.set(gx, 16, cw[1])
        # Ground socket collar & yellow safety anchor peg at foot (y=41..43)
        c.fill_rect(px, 41, px + 3, 43, sl[1])
        c.hline(px + 1, px + 2, 41, sl[4])
        c.hline(px + 1, px + 2, 42, sl[3])
        # Yellow steel ground peg beside base
        peg_x = px - 1 if px == 5 else px + 4
        c.set(peg_x, 41, yl[4])
        c.set(peg_x, 42, yl[2])

    c.save("jp-j09-soccer-goal-net")


# ==============================================================================
# 4. jp-j09-tennis-court-net (64x32, 4x2, Class B)
# 테니스부 코트 네트 (초록 강철 크랭크 기둥 2개 사이 팽팽한 검은 메쉬 네트, 하얀 상단 테이프와 센터 스트랩)
# ==============================================================================
def gen_tennis_court_net() -> None:
    c = Canvas(64, 32)
    gr = P["green"]
    md = P["midori"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow under net span & heavy post sockets
    c.shadow_oval(6, 27, 4.0, 2.0, pv[0], pv[1])
    c.shadow_oval(57, 27, 4.0, 2.0, pv[0], pv[1])
    c.hline(9, 54, 27, pv[1])
    for sx in range(10, 54, 2):
        c.set(sx, 28, pv[2])

    # --- 1. Taut Stretched Dark Braided Tennis Net Mesh (x=8..55, y=8..24) ---
    # Side black canvas vertical sleeve bindings (x=8..9 and x=54..55, y=10..24)
    for bx in (8, 54):
        c.fill_rect(bx, 10, bx + 1, 24, kr[1])
        c.vline(bx, 10, 24, kr[2])

    # Bottom black nylon border tape (x=8..55, y=23..24)
    c.hline(8, 55, 23, kr[2])
    c.hline(8, 55, 24, kr[0])

    # Fine dark braided square/diamond cord mesh (x=10..53, y=11..22)
    # Double top mesh rows (y=11..13) are reinforced double-twine in regulation tennis nets!
    for y in range(11, 23):
        for x in range(10, 54):
            if y <= 12:
                # Double-braided upper impact zone right below white headband
                if (x + y) % 2 == 0:
                    c.set(x, y, kr[2])
                elif x % 3 == 0:
                    c.set(x, y, kr[1])
            else:
                # Crisp open-aperture dark cord grid
                if (x + y) % 2 == 0:
                    c.set(x, y, kr[3] if (x + y < 46) else kr[2])

    # --- 2. Crisp White Canvas Top Headband Tape & Steel Tension Cable (x=7..56, y=8..10) ---
    # Exposed steel tension cable wire bridging from top of green posts (x=7 & x=56 at y=8)
    c.set(7, 8, sl[5])
    c.set(7, 9, sl[2])
    c.set(56, 8, sl[5])
    c.set(56, 9, sl[2])

    # Slight 1px catenary tension dip at center? No, stretched super tight with crisp 3px white canvas headband!
    c.hline(8, 55, 7, cw[1])   # crisp top edge outline
    c.hline(8, 55, 8, wh[6])   # bright sunlit canvas top fold
    c.hline(8, 55, 9, wh[5])   # front white headband tape face
    c.hline(8, 55, 10, cw[2])  # lower stitch seam shadow

    # --- 3. Crisp White Vertical Center Strap & Ground Anchor Hook (x=31..32, y=8..27) ---
    c.fill_rect(31, 8, 32, 26, wh[6])
    c.vline(32, 9, 26, cw[4])
    # Metal buckle clasp in middle (y=17) & steel ground anchor eye-bolt at bottom (y=26..27)
    c.hline(31, 32, 17, sl[3])
    c.hline(30, 33, 27, sl[2])
    c.set(31, 26, sl[4])

    # --- 4. Left & Right Forest-Green Steel Crank Posts (x=4..7 and x=56..59, y=5..27) ---
    for px in (4, 56):
        # Ground court socket collar (y=25..27)
        c.fill_rect(px - 1, 25, px + 4, 27, sl[1])
        c.hline(px, px + 3, 25, sl[4])
        c.hline(px, px + 3, 26, sl[2])

        # Cylindrical green enameled steel post shaft (y=6..25)
        c.vline(px, 6, 25, gr[0])
        c.vline(px + 1, 6, 25, gr[4])  # sunlit cylinder highlight
        c.vline(px + 2, 6, 25, gr[2])
        c.vline(px + 3, 6, 25, gr[0])

        # 3/4 Domed cap & brass cable pulley wheel at top (y=5..6)
        c.hline(px, px + 3, 5, gr[0])
        c.hline(px + 1, px + 2, 5, yl[4])  # brass top pulley wheel!
        c.hline(px + 1, px + 2, 6, gr[5])

    # Classic external brass/steel tension worm-gear winch & crank handle on right post (x=59..62, y=14..19)
    c.fill_rect(59, 14, 60, 17, yl[3])  # brass gear housing
    c.set(59, 14, yl[4])
    c.set(61, 15, sl[5])                # crank arm extending right & down
    c.set(61, 16, sl[4])
    c.set(61, 17, sl[3])
    c.set(62, 17, kr[1])                # black rotating knob grip
    c.set(62, 18, kr[0])

    c.save("jp-j09-tennis-court-net")


# ==============================================================================
# 5. jp-j09-track-hurdles-set (48x32, 3x2, Class B)
# 육상부 허들과 스타팅 블록 (엇갈려 놓인 빨강·하양 줄무늬 나무 육상 허들 2개와 강철 스타팅 블록)
# ==============================================================================
def gen_track_hurdles_set() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    sl = P["steel"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    def draw_hurdle(x1: int, y_bar: int, y_foot: int) -> None:
        """
        Draws one classic Japanese school L-base track hurdle spanning width 21px (x1..x1+20):
        - Weighted blue steel L-skids extending back (y_foot-4..y_foot) in 3/4 perspective
        - Telescoping silver steel upright tubes with pin-adjustment dots
        - Crisp red-and-white striped wooden top crossbar (5px tall with 1px 3/4 top edge)
        """
        lx = x1 + 2
        rx = x1 + 18

        # Contact shadows under left & right L-skids + faint crossbar ground shadow
        c.shadow_rect(lx - 1, y_foot - 3, lx + 2, y_foot + 1, pv[0], pv[1])
        c.shadow_rect(rx - 1, y_foot - 3, rx + 2, y_foot + 1, pv[0], pv[1])
        c.hline(lx + 2, rx - 1, y_foot, pv[1])

        # 3/4 L-base horizontal steel skids extending backward (y_foot-4..y_foot)
        for sx in (lx, rx):
            # Back counterweight tip at y_foot-4
            c.fill_rect(sx - 1, y_foot - 4, sx + 1, y_foot - 3, kr[1])
            # Blue-enameled steel L-foot tube coming forward to y_foot
            c.fill_rect(sx - 1, y_foot - 2, sx + 1, y_foot, bl[2])
            c.vline(sx, y_foot - 3, y_foot - 1, bl[4])
            c.hline(sx - 1, sx + 1, y_foot, bl[0])

        # Lower horizontal stabilizer crossbar connecting left & right legs at y_foot-1
        c.hline(lx + 1, rx - 1, y_foot - 2, bl[3])
        c.hline(lx + 1, rx - 1, y_foot - 1, bl[1])

        # Vertical telescoping steel uprights (y_bar+5 .. y_foot-1)
        for ux in (lx, rx):
            c.vline(ux - 1, y_bar + 5, y_foot - 2, sl[1])
            c.vline(ux, y_bar + 5, y_foot - 2, sl[5])
            c.vline(ux + 1, y_bar + 5, y_foot - 2, sl[2])
            # Height adjustment holes
            for hy in range(y_bar + 7, y_foot - 3, 2):
                c.set(ux, hy, sl[1])

        # Red-and-white striped wooden hurdle top board (x1..x1+20, y_bar..y_bar+5)
        c.stroke_rect(x1, y_bar, x1 + 20, y_bar + 5, cw[0])
        for x in range(x1 + 1, x1 + 20):
            # Classic 4px alternating white & red safety stripes
            stripe_idx = (x - (x1 + 1)) // 4
            is_red = (stripe_idx % 2 == 1)
            if is_red:
                c.set(x, y_bar, rd[0])
                c.set(x, y_bar + 1, rd[4])  # 3/4 top plank bevel
                c.set(x, y_bar + 2, rd[3])
                c.set(x, y_bar + 3, rd[3])
                c.set(x, y_bar + 4, rd[2])
                c.set(x, y_bar + 5, rd[0])
            else:
                c.set(x, y_bar, cw[1])
                c.set(x, y_bar + 1, wh[6])  # 3/4 top plank bevel
                c.set(x, y_bar + 2, wh[5])
                c.set(x, y_bar + 3, wh[5])
                c.set(x, y_bar + 4, cw[4])
                c.set(x, y_bar + 5, cw[1])

    # 1. Rear-left staggered hurdle (x=2..22, bar y=3..8, foot y=19)
    draw_hurdle(2, 3, 19)

    # 2. Front-center staggered hurdle (x=12..32, bar y=10..15, foot y=27)
    draw_hurdle(12, 10, 27)

    # --- 3. Steel Sprinter Starting Block on Right (x=35..45, y=15..29) ---
    c.shadow_rect(35, 16, 45, 29, pv[0], pv[1])

    # Central slotted aluminum spine rail running front-to-back (x=39..41, y=15..28)
    # Rear anchor plate with ground spikes pins (x=38..42, y=15..17)
    c.fill_rect(38, 15, 42, 17, sl[2])
    c.hline(38, 42, 15, sl[5])
    # Slotted center track bar (y=17..28)
    for y in range(17, 29):
        c.set(39, y, sl[1])
        c.set(40, y, sl[5] if y % 2 == 1 else sl[2])  # notched adjustment teeth!
        c.set(41, y, sl[3])
    c.hline(39, 41, 28, sl[0])

    # Left angled foot pedal block (forward position: x=35..39, y=22..26)
    c.fill_rect(35, 22, 39, 26, sl[1])
    c.fill_rect(36, 22, 38, 23, sl[4])  # metallic wedge back
    c.fill_rect(36, 24, 38, 25, rd[3])  # red textured rubber sprinter footpad!
    c.hline(36, 38, 24, rd[4])

    # Right angled foot pedal block (staggered rear position: x=41..45, y=18..22)
    c.fill_rect(41, 18, 45, 22, sl[1])
    c.fill_rect(42, 18, 44, 19, sl[4])  # metallic wedge back
    c.fill_rect(42, 20, 44, 21, rd[3])  # red textured rubber sprinter footpad!
    c.hline(42, 44, 20, rd[4])

    c.save("jp-j09-track-hurdles-set")


# ==============================================================================
# 6. jp-j09-line-chalk-roller (32x32, 2x2, Class B)
# 운동장 석회가루 라인카 (하얀 석회가루가 담긴 파란 바퀴 달린 라인마커 호퍼 카트와 열린 석회가루 포대)
# ==============================================================================
def gen_line_chalk_roller() -> None:
    c = Canvas(32, 32)
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    cr = P["cream"]
    gr = P["green"]
    pv = P["pavement"]

    # Contact shadows under line-car wheels & chalk powder sack
    c.shadow_oval(13, 27, 8.0, 2.5, pv[0], pv[1])
    c.shadow_oval(25, 27, 4.8, 2.2, pv[0], pv[1])

    # Faint white chalk line streak dispensed under the hopper roller! (x=3..14, y=27..28)
    c.hline(3, 13, 27, wh[5])
    c.hline(4, 12, 28, cw[3])

    # --- 1. Angled Tubular Steel Push Handle (x=3..11, y=3..14) ---
    # Twin diagonal handle tubes rising from hopper back-left up to y=4
    c.line(4, 5, 9, 13, sl[4])
    c.line(5, 5, 10, 13, sl[1])
    c.line(7, 4, 12, 11, sl[3])
    # Top crossbar & red rubber handlebar grips (x=3..8, y=3..5)
    c.hline(4, 7, 3, rd[3])
    c.set(3, 4, rd[4])
    c.set(4, 4, rd[2])
    c.set(7, 3, rd[4])
    c.set(8, 4, rd[2])
    # Chalk flow lever wire along handle
    c.set(6, 7, yl_col := P["yellow"][4])

    # Rear folding kickstand leg (x=7..8, y=21..26)
    c.vline(7, 21, 26, sl[2])
    c.set(7, 26, kr[1])

    # --- 2. Blue Enameled V-Hopper Body & Heaped White Chalk Powder Top (x=8..19, y=9..23) ---
    # Rear rubber wheel peeking on far side (x=7..9, y=20..24)
    c.fill_rect(7, 20, 9, 24, kr[1])
    c.set(8, 22, sl[4])

    # 3/4 Open rectangular hopper rim (x=8..19, y=9..14) filled with mounded white lime/chalk powder!
    c.stroke_rect(8, 9, 19, 14, bl[0])
    c.hline(9, 18, 9, bl[4])
    # Bright fluffy heaped white calcium-carbonate powder mound inside hopper (x=9..18, y=10..13)
    c.fill_rect(9, 10, 18, 13, wh[5])
    c.fill_rect(10, 10, 16, 12, wh[6])  # bright sunlit chalk crest
    c.set(12, 9, wh[6])
    c.set(13, 9, wh[6])
    c.set(14, 9, wh[5])
    c.hline(9, 18, 13, cw[4])
    # Front blue hopper rim bar (y=14)
    c.hline(8, 19, 14, bl[4])

    # Hopper tapered sheet-steel front & right-shaded body (x=8..19, y=15..22)
    for y in range(15, 23):
        inset = 1 if y >= 20 else 0
        lx = 8 + inset
        rx = 19 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                c.set(x, y, bl[0])
            elif x <= lx + 2:
                c.set(x, y, bl[4])  # sunlit left bevel
            elif x >= rx - 2:
                c.set(x, y, bl[1])  # shaded right bevel
            else:
                c.set(x, y, bl[3] if y < 19 else bl[2])
    # Tiny white school equipment label plate on front of blue hopper (x=12..15, y=17..18)
    c.fill_rect(12, 17, 15, 18, wh[5])
    c.set(13, 17, rd[3])

    # Bottom white chalk dispensing drum housing (x=11..16, y=23..25)
    c.fill_rect(11, 23, 16, 25, sl[2])
    c.hline(12, 15, 25, wh[6])  # chalk powder dusting lower chute!

    # Foreground left & right solid black rubber wheels with silver axle caps (y=21..27)
    for wx in (8, 16):
        c.fill_rect(wx, 21, wx + 3, 27, kr[0])
        c.fill_rect(wx + 1, 21, wx + 2, 26, kr[2])
        c.set(wx, 21, TRANSPARENT)
        c.set(wx + 3, 21, TRANSPARENT)
        c.set(wx, 27, TRANSPARENT)
        c.set(wx + 3, 27, TRANSPARENT)
        # Silver wheel hubcap
        c.fill_rect(wx + 1, 23, wx + 2, 24, sl[5])
        c.set(wx + 1, 23, wh[6])

    # --- 3. Open 20kg Kraft Sack of White Chalk Powder Parked Beside Cart (x=21..29, y=16..28) ---
    # Plump heavy paper/poly sack body (x=21..29, y=18..27)
    for y in range(18, 28):
        for x in range(21, 30):
            if (x in (21, 29)) and y in (18, 27):
                continue
            if x in (21, 29) or y == 27:
                c.set(x, y, cr[0])
            elif y in (22, 23):
                # Classic green industrial lime-bag print band across middle!
                c.set(x, y, gr[3] if x < 26 else gr[2])
            else:
                c.set(x, y, cr[5] if x < 25 else (cr[4] if x < 28 else cr[2]))

    # Rolled-down open sack collar (x=21..29, y=16..19) revealing bright white powder & metal scoop!
    c.stroke_rect(21, 16, 29, 19, cr[1])
    c.hline(22, 28, 16, cr[5])
    c.fill_rect(22, 17, 28, 18, wh[6])  # bright white chalk powder inside open mouth!
    c.set(27, 18, cw[4])
    c.hline(22, 28, 19, cr[3])          # rolled cuff fold
    # Small silver metal scoop handle sticking out of the chalk powder (x=27..28, y=14..17)
    c.set(28, 15, sl[5])
    c.set(27, 16, sl[4])

    # Tiny spilled white chalk dust specks on ground between bag and cart (x=19..21, y=27..28)
    c.set(20, 27, wh[6])
    c.set(21, 28, cw[4])

    c.save("jp-j09-line-chalk-roller")


# ==============================================================================
# 7. jp-j09-field-roller-tonbo (48x32, 3x2, Class B)
# 운동장 철제 롤러와 나무 톤보 (녹슨 청회색 원통형 수동 강철 정지 롤러와 T자형 나무 그라운드 톤보 2자루)
# ==============================================================================
def gen_field_roller_tonbo() -> None:
    c = Canvas(48, 32)
    tl = P["tile"]
    sl = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows under massive steel cylinder & two wooden tonbo heads
    c.shadow_rect(4, 24, 27, 29, pv[0], pv[1])
    c.shadow_rect(28, 24, 41, 29, pv[0], pv[1])
    c.shadow_rect(34, 20, 46, 25, pv[1], pv[2])

    # --- 1. Heavy Rusty-Blue Cylindrical Steel Ground Roller (x=3..27, y=4..28) ---
    # Angled T-shaped tubular steel pull-handle leaning back/up (y=4..14)
    # Wide horizontal two-hand pull crossbar at top (x=9..21, y=4..5)
    c.hline(9, 21, 4, sl[5])
    c.hline(9, 21, 5, sl[1])
    # Dark rubber end grips on T-handle (x=8..10 & x=20..22)
    c.fill_rect(8, 4, 10, 5, kr[1])
    c.fill_rect(20, 4, 22, 5, kr[1])
    c.set(8, 4, kr[3])
    c.set(20, 4, kr[3])
    # Central steel drawbar shaft descending from T-bar (x=14..16, y=6..13) to roller yoke
    c.vline(14, 6, 13, sl[1])
    c.vline(15, 6, 13, tl[5])
    c.vline(16, 6, 13, tl[2])

    # Heavy steel drum cylinder oriented horizontally (x=6..24, y=13..27 — 15px diameter!)
    for y in range(13, 28):
        for x in range(6, 25):
            # Cut extreme corners for rounded cylindrical profile at left/right end rims
            if x in (6, 24) and y in (13, 14, 26, 27):
                continue
            if y == 13 or y == 27 or x in (6, 24):
                c.set(x, y, tl[0])
            else:
                # Smooth 3/4 top-lit cylindrical shading across y=14..26
                if y <= 15:
                    col = tl[5]
                elif y <= 17:
                    col = tl[6] if x < 19 else tl[5]  # broad top-front metallic sheen
                elif y <= 20:
                    col = tl[4]
                elif y <= 23:
                    col = tl[3]
                elif y <= 25:
                    col = tl[2]
                else:
                    col = tl[1]

                # Center welded drum seam at x=15 + authentic weathered orange-brown rust patches!
                if x == 15 and y not in (16, 17):
                    col = tl[2] if y < 21 else tl[1]
                elif (x, y) in ((9, 21), (10, 22), (19, 19), (20, 20), (21, 20), (13, 24), (14, 24)):
                    col = ch[4] if y < 21 else ch[3]
                elif (x, y) in ((8, 22), (20, 21)):
                    col = br[3]
                c.set(x, y, col)

    # Left & Right 3/4 elliptical recessed end-caps + water-ballast hex plug on left face
    c.vline(7, 15, 25, tl[3])
    c.vline(8, 16, 24, tl[2])
    c.set(7, 20, sl[5])  # center axle bolt left
    c.vline(23, 15, 25, tl[1])

    # U-shaped steel yoke frame & mud-scraper bar wrapping the drum ends (x=4..26, y=13..21)
    # Rear scraper/yoke crossbar behind upper drum (x=4..26, y=12..13)
    c.hline(4, 26, 12, sl[4])
    c.hline(4, 26, 13, sl[1])
    # Left & right side yoke arms dropping down to the drum axle centers (y=12..21)
    for yx in (4, 25):
        c.vline(yx, 12, 21, sl[1])
        c.vline(yx + 1, 12, 21, sl[4] if yx == 4 else sl[3])
        # Axle bearing cap at y=20..21
        c.fill_rect(yx, 20, yx + 1, 21, kr[2])

    # --- 2. Two Wooden T-Shaped Japanese Dirt-Leveling Tonbo Rakes (x=28..46, y=3..28) ---
    def draw_tonbo(blade_x1: int, blade_x2: int, blade_y: int, shaft_top_y: int, front_one: bool) -> None:
        cx = (blade_x1 + blade_x2) // 2
        # Long natural bamboo/cedar pole handle rising slightly angled or straight up
        for sy in range(shaft_top_y, blade_y + 1):
            c.set(cx - 1, sy, dw[1])
            c.set(cx, sy, cd[6] if front_one else cd[5])
            c.set(cx + 1, sy, wd[3])
        # Top rounded pole tip & hanging cord loop
        c.set(cx, shaft_top_y - 1, cd[4])

        # Classic diagonal wooden A-brace struts reinforcing the T-joint!
        c.line(cx - 1, blade_y - 5, blade_x1 + 2, blade_y, cd[4])
        c.line(cx + 1, blade_y - 5, blade_x2 - 2, blade_y, wd[4])

        # Wide horizontal cedar leveling board blade (4px tall in 3/4 view: top edge + flat scraping face)
        c.fill_rect(blade_x1, blade_y, blade_x2, blade_y + 3, dw[1])
        c.hline(blade_x1 + 1, blade_x2 - 1, blade_y, cd[6] if front_one else cd[5])      # 3/4 top edge
        c.hline(blade_x1 + 1, blade_x2 - 1, blade_y + 1, cd[4] if front_one else cd[3])  # front plank face
        c.hline(blade_x1 + 1, blade_x2 - 1, blade_y + 2, wd[4] if front_one else wd[3])  # dusty lower scraping edge

    # Rear staggered tonbo rake (right-back: blade x=34..46, y=20..23, shaft top y=4)
    draw_tonbo(34, 46, 20, 4, front_one=False)

    # Foreground tonbo rake (center-right: blade x=28..40, y=24..27, shaft top y=7)
    draw_tonbo(28, 40, 24, 7, front_one=True)

    c.save("jp-j09-field-roller-tonbo")


# ==============================================================================
# 8. jp-j09-morning-assembly-p (48x32, 3x2, Class B)
# 운동장 조회대와 마이크 (양쪽 2단 계단과 마이크 연단이 갖춰진 야외 강철·목재 학교 조회대 조례대. 사람 없음!)
# ==============================================================================
def gen_morning_assembly_p() -> None:
    c = Canvas(48, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow beneath entire platform + left/right stair wings
    c.shadow_rect(3, 24, 44, 29, pv[0], pv[1])

    # --- 1. Under-Platform Shaded Steel Truss Substructure (x=10..37, y=19..27) ---
    # Rear steel legs peeking under deck (x=12, 35, y=20..25)
    c.vline(12, 20, 25, sl[1])
    c.vline(35, 20, 25, sl[1])
    c.hline(12, 35, 23, sl[1])

    # Diagonal galvanized steel X-bracing across the front bays (x=11..23 and x=24..36, y=20..26)
    c.line(11, 20, 23, 26, sl[3])
    c.line(23, 20, 11, 26, sl[2])
    c.line(24, 20, 36, 26, sl[3])
    c.line(36, 20, 24, 26, sl[2])

    # Front vertical galvanized angle-iron legs (x=10..11, 23..24, 36..37, y=19..27)
    for lx in (10, 23, 36):
        c.vline(lx, 19, 27, sl[5] if lx < 36 else sl[4])
        c.vline(lx + 1, 19, 27, sl[1])
        # Base footpad
        c.hline(lx, lx + 1, 27, kr[1])

    # --- 2. Left & Right Two-Tier Side Stair Treads (x=3..9 and x=38..44, y=15..27) ---
    # Left stairs: Upper tread (x=6..9, y=15..18) & Lower tread (x=3..6, y=19..22)
    # Left stair support legs
    c.vline(3, 22, 27, sl[4])
    c.vline(4, 22, 27, sl[1])
    c.vline(6, 18, 27, sl[3])
    c.vline(7, 18, 26, sl[1])
    # Left upper step top (x=6..9, y=15..18)
    c.fill_rect(6, 15, 9, 18, sl[1])
    c.fill_rect(7, 16, 9, 17, cd[4])
    c.hline(6, 9, 15, sl[5])
    # Left lower step top (x=3..6, y=19..22)
    c.fill_rect(3, 19, 6, 22, sl[1])
    c.fill_rect(4, 20, 6, 21, cd[5])
    c.hline(3, 6, 19, sl[5])

    # Right stairs: Upper tread (x=38..41, y=15..18) & Lower tread (x=41..44, y=19..22)
    c.vline(40, 18, 26, sl[2])
    c.vline(41, 18, 27, sl[1])
    c.vline(43, 22, 27, sl[3])
    c.vline(44, 22, 27, sl[1])
    # Right upper step top (x=38..41, y=15..18)
    c.fill_rect(38, 15, 41, 18, sl[1])
    c.fill_rect(38, 16, 40, 17, cd[3])
    c.hline(38, 41, 15, sl[4])
    # Right lower step top (x=41..44, y=19..22)
    c.fill_rect(41, 19, 44, 22, sl[1])
    c.fill_rect(41, 20, 43, 21, cd[4])
    c.hline(41, 44, 19, sl[4])

    # --- 3. Elevated Main Platform Deck (3/4 Orthographic Top Plane, x=10..37, y=11..19) ---
    # Galvanized steel angle-iron border frame (x=10..37, y=11..19)
    c.stroke_rect(10, 11, 37, 19, sl[1])
    c.hline(11, 36, 11, sl[5])
    # Weatherproof slatted cedar/composite deck boards inside steel rim (x=11..36, y=12..17)
    for y in range(12, 18):
        for x in range(11, 37):
            col = cd[5] if (x + y * 2 < 46) else cd[4]
            if y in (13, 15):
                col = wd[3]  # horizontal plank gap groove
            elif x in (19, 28):
                col = cd[3]  # deck panel joint
            c.set(x, y, col)
    # Bright steel front lip fascia of main deck (y=18..19)
    c.hline(10, 37, 18, sl[6])
    c.hline(28, 37, 18, sl[5])
    c.hline(10, 37, 19, sl[1])

    # --- 4. Front/Rear Safety Handrails & Principal's Microphone Lectern on Deck (NO people!) ---
    # Rear/side low tubular steel safety guardrail bars at left & right back corners of deck (y=7..12)
    for rx1, rx2 in ((11, 17), (30, 36)):
        c.hline(rx1, rx2, 7, sl[5])
        c.hline(rx1, rx2, 8, sl[2])
        c.vline(rx1, 7, 12, sl[4])
        c.vline(rx2, 7, 12, sl[3])

    # Sloped stair handrails descending along back edge of left & right steps
    c.line(10, 8, 4, 16, sl[5])
    c.vline(4, 16, 19, sl[4])
    c.line(37, 8, 43, 16, sl[4])
    c.vline(43, 16, 19, sl[3])

    # Compact Principal's Wooden Speech Lectern + Chrome Microphone Stand at Front-Center of Deck (x=20..27, y=2..16)
    # Cast shadow of lectern on wooden platform deck
    c.hline(21, 27, 16, wd[2])
    # Lectern pedestal column & weighted base (x=21..26, y=9..15)
    c.fill_rect(21, 14, 26, 15, dw[1])
    c.hline(22, 25, 14, wd[4])
    c.fill_rect(22, 9, 25, 14, wd[3])
    c.vline(22, 9, 13, cd[4])
    c.vline(25, 9, 13, dw[1])

    # Angled 3/4 wooden reading desk top holding white morning-assembly speech sheet (x=20..27, y=5..9)
    c.fill_rect(20, 5, 27, 9, dw[1])
    c.fill_rect(21, 6, 26, 8, cd[4])
    # Crisp white speech notes paper resting on lectern top!
    c.fill_rect(22, 6, 25, 7, wh[6])
    c.set(23, 7, cw[3])
    c.hline(21, 26, 8, cd[5])  # front book-stop lip

    # Gooseneck chrome microphone rising above lectern (x=23..25, y=2..5)
    c.vline(24, 3, 5, sl[5])
    c.set(23, 2, kr[2])        # dark foam windscreen mic capsule angled toward platform!
    c.set(24, 2, sl[6])

    c.save("jp-j09-morning-assembly-p")


# ==============================================================================
# 9. jp-j09-horizontal-bar-pe (64x48, 4x3, Class A)
# 운동장 3단 철봉 테쓰보 (파랑·빨강·노랑 기둥에 높이가 3단으로 낮아지는 일본 학교 운동장 철봉)
# ==============================================================================
def gen_horizontal_bar_pe() -> None:
    c = Canvas(64, 48)
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    sl = P["steel"]
    wh = P["white"]
    cc = P["concrete"]
    pv = P["pavement"]

    # Post coordinates & heights for 3 stepped gymnastics bays:
    # Bay 1 (High bar): x=7..24, bar_y=9
    # Bay 2 (Mid bar):  x=24..41, bar_y=15
    # Bay 3 (Low bar):  x=41..56, bar_y=21
    posts = [
        # (cx, top_y, ramp, name)
        (7, 6, bl, "blue"),
        (24, 6, rd, "red"),
        (41, 12, yl, "yellow"),
        (56, 18, bl, "blue"),
    ]

    # --- 1. Ground Contact Shadows & Cast Bar Shadow Line (y=36..44) ---
    for cx, _, _, _ in posts:
        # Shadow covers rear brace footing (y=36) down to front main concrete pier (y=43)
        c.shadow_oval(cx, 41, 4.5, 2.5, pv[0], pv[1])
        c.shadow_oval(cx + 2, 37, 2.8, 1.6, pv[1], pv[2])
    # Subtle horizontal ground shadow linking the 3 suspended steel bars
    c.hline(10, 21, 42, pv[1])
    c.hline(27, 38, 42, pv[1])
    c.hline(44, 53, 42, pv[1])

    # --- 2. Rear 3/4 Diagonal Stabilization Support Struts (Gives True 3/4 Depth!) ---
    # Each post has an angled steel back-brace pipe anchoring into a smaller rear concrete pad at (cx+2, y=36..37)
    for cx, top_y, ramp, _ in posts:
        # Rear concrete pad (shifted up 4px & right 2px in 3/4 space)
        c.fill_rect(cx + 1, 35, cx + 4, 37, cc[2])
        c.hline(cx + 1, cx + 3, 35, cc[4])
        # Diagonal rear brace strut descending from post mid-height to rear pad
        brace_y0 = max(top_y + 10, 24)
        c.line(cx + 1, brace_y0, cx + 3, 35, ramp[1])
        c.line(cx, brace_y0 + 1, cx + 2, 35, ramp[3])

    # --- 3. Three Gleaming Stainless-Steel Horizontal Gymnastics Bars ---
    bars = [
        (9, 22, 9),    # High bar (Bay 1)
        (26, 39, 15),  # Medium bar (Bay 2)
        (43, 54, 21),  # Low bar (Bay 3)
    ]
    for bx1, bx2, by in bars:
        c.hline(bx1, bx2, by - 1, sl[2])   # crisp top silhouette edge
        c.hline(bx1, bx2, by, wh[6])       # polished stainless chrome glint!
        c.hline(bx1, bx2, by + 1, sl[3])   # lower bar cylinder shade
        # Specular mid-span highlight & collar shadows at ends
        c.set(bx1, by, sl[4])
        c.set(bx2, by, sl[4])

    # --- 4. Four Primary-Colored Cylindrical Steel Upright Posts & Concrete Footings ---
    for idx, (cx, top_y, ramp, pkind) in enumerate(posts):
        # Round 3/4 concrete foundation pier flush in ground (cx-2..cx+2, y=39..42)
        c.fill_rect(cx - 2, 39, cx + 2, 42, cc[1])
        c.hline(cx - 1, cx + 1, 39, cc[5])  # sunlit 3/4 oval concrete cap
        c.hline(cx - 2, cx + 2, 40, cc[4])
        c.hline(cx - 1, cx + 1, 42, cc[0])

        # Front short diagonal gusset brace into front of concrete pier (y=33..39)
        c.set(cx - 1, 36, ramp[2])
        c.set(cx - 2, 38, ramp[1])

        # Vertical 3px cylindrical painted steel post (cx-1..cx+1, y=top_y..40)
        hi_col = ramp[4] if pkind != "yellow" else ramp[5]
        md_col = ramp[3] if pkind != "yellow" else ramp[4]
        dk_col = ramp[0]
        c.vline(cx - 1, top_y + 1, 39, dk_col)
        c.vline(cx, top_y + 1, 40, hi_col)      # bright cylindrical center-left ridge
        c.vline(cx + 1, top_y + 1, 39, md_col)

        # 3/4 Rounded steel cap dome at post top (y=top_y..top_y+1)
        c.hline(cx - 1, cx + 1, top_y, dk_col)
        c.set(cx, top_y, hi_col)
        c.set(cx, top_y + 1, wh[6] if pkind == "yellow" else hi_col)

        # Steel bar-clamp collars where horizontal bars bolt into this post
        collar_ys = []
        if idx in (0, 1):
            collar_ys.append(9)
        if idx in (1, 2):
            collar_ys.append(15)
        if idx in (2, 3):
            collar_ys.append(21)
        for cy in collar_ys:
            c.hline(cx - 1, cx + 1, cy - 1, sl[2])
            c.hline(cx - 1, cx + 1, cy, sl[5])
            c.hline(cx - 1, cx + 1, cy + 1, sl[1])

    c.save("jp-j09-horizontal-bar-pe")


# ==============================================================================
# 10. jp-j09-sandpit-longjump (64x32, 4x2, Class C)
# 멀리뛰기 모래구덩이와 구름판 (고무 테두리로 마감된 부드러운 베이지색 멀리뛰기 모래장과 하얀 구름판 바닥 데칼)
# ==============================================================================
def gen_sandpit_longjump() -> None:
    c = Canvas(64, 32)
    cr = P["cream"]
    kn = P["kinari"]
    st = P["straw"]
    ea = P["earth"]
    ap = P["asphalt"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]

    # --- 1. Left Runway Approach Pad & Crisp White Takeoff Board (x=2..15, y=8..23) ---
    # Flush compacted runway apron framing the takeoff board (x=2..15, y=8..23, rounded left corners)
    for y in range(8, 24):
        for x in range(2, 16):
            if x == 2 and y in (8, 23):
                continue
            if x == 2 or y in (8, 23):
                c.set(x, y, ea[0])
            else:
                c.set(x, y, ea[3] if (x + y) % 5 != 0 else ea[4])
    # Dashed white runway lane lines on top & bottom edges of approach strip (x=3..13, y=9 & y=22)
    for lx in (4, 5, 8, 9, 12, 13):
        c.set(lx, 9, wh[5])
        c.set(lx, 22, wh[5])

    # Crisp White Wooden/Synthetic Takeoff Board (구름판, x=8..11, y=10..21) + Red Foul Plasticine Strip (x=12)
    c.fill_rect(8, 10, 11, 21, wh[6])
    c.vline(8, 10, 21, cw[3])
    c.vline(11, 10, 21, wh[5])
    # Narrow red foul-indicator strip flush on pit side of takeoff board
    c.vline(12, 10, 21, rd[3])
    c.set(12, 10, rd[2])
    c.set(12, 21, rd[2])

    # --- 2. Rectangular Rubber Safety Edging Curb Around Sandpit (x=16..61, y=2..29) ---
    # Classic dark green-charcoal cushioned rubber safety coping border (rounded outer corners)
    for y in range(2, 30):
        for x in range(16, 62):
            if (x in (16, 61)) and (y in (2, 29)):
                continue
            if x in (16, 61) or y in (2, 29):
                c.set(x, y, ap[1])
            elif y <= 4 or x <= 18:
                # Sunlit top-left rubber coping bevel with expansion joint seams every 9px
                seam = (x % 9 == 0) if y <= 4 else (y % 7 == 0)
                c.set(x, y, ap[2] if seam else ap[4])
            else:
                seam = (x % 9 == 0) if y >= 27 else (y % 7 == 0)
                c.set(x, y, ap[2] if seam else ap[3])

    # Distance measurement tick plaques along top rubber curb (3m, 4m, 5m markers at x=27, 39, 51)
    for idx, mx in enumerate((27, 39, 51)):
        c.fill_rect(mx - 1, 3, mx + 1, 4, yl[4] if idx == 1 else wh[6])

    # --- 3. Sunken 3/4 Inner Pit Wall & Soft Raked Beige Long-Jump Sand (x=19..58, y=5..26) ---
    c.stroke_rect(19, 5, 58, 26, ap[0])

    # Visible 2px 3/4 north & west inner dark-green rubber pit liner wall (y=6..7, x=20)
    c.hline(20, 57, 6, gr[1])
    c.hline(20, 57, 7, gr[2])
    c.vline(20, 6, 25, gr[1])

    # Soft fine beige/cream sand filling the sunken pit (x=21..57, y=8..25)
    for y in range(8, 26):
        for x in range(21, 58):
            if y == 8 or x == 21:
                # Soft sunken curb shadow falling onto the sand along north & west edges
                c.set(x, y, cr[2] if (x + y) % 3 != 0 else st[3])
            else:
                # Gentle raked horizontal leveling furrows across the fresh sand!
                furrow = (y % 3 == 1)
                if furrow:
                    col = cr[4] if (x + y) % 7 != 0 else kn[3]
                else:
                    col = cr[5] if (x + y * 2 < 86) else cr[4]
                    if (x * 3 + y * 5) % 13 == 0:
                        col = cr[6]  # sunlit fine quartz sand highlight
                c.set(x, y, col)

    # Realistic Fresh Long-Jump Landing Impression in Center of Sandpit (x=34..43, y=13..19)
    # Dual heel-strike scoop depression + forward-thrown bright sand crest on the right!
    c.fill_rect(35, 14, 39, 15, cr[3])
    c.fill_rect(35, 17, 39, 18, cr[3])
    c.set(36, 14, cr[2])
    c.set(36, 17, cr[2])
    # Displaced soft sand ridge mounded immediately to the right of landing scoop (x=40..42, y=13..19)
    c.vline(40, 14, 18, cr[6])
    c.vline(41, 13, 19, cr[6])
    c.set(42, 15, cr[5])
    c.set(42, 17, cr[5])

    c.save("jp-j09-sandpit-longjump")


ITEMS = [
    ("jp-j09-baseball-backstop", 4, 3, "A"),
    ("jp-j09-baseball-dugout", 4, 3, "A"),
    ("jp-j09-soccer-goal-net", 4, 3, "A"),
    ("jp-j09-tennis-court-net", 4, 2, "B"),
    ("jp-j09-track-hurdles-set", 3, 2, "B"),
    ("jp-j09-line-chalk-roller", 2, 2, "B"),
    ("jp-j09-field-roller-tonbo", 3, 2, "B"),
    ("jp-j09-morning-assembly-p", 3, 2, "B"),
    ("jp-j09-horizontal-bar-pe", 4, 3, "A"),
    ("jp-j09-sandpit-longjump", 4, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J09 Japanese School Sports Field, Baseball, Soccer, Track & Tennis - Batch j09_b06 (4x QA + 1x | fable-city.json)",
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
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (266 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j09-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_baseball_backstop()
    gen_baseball_dugout()
    gen_soccer_goal_net()
    gen_tennis_court_net()
    gen_track_hurdles_set()
    gen_line_chalk_roller()
    gen_field_roller_tonbo()
    gen_morning_assembly_p()
    gen_horizontal_bar_pe()
    gen_sandpit_longjump()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
