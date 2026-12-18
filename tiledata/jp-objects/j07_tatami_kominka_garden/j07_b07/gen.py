#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b07
(정원 수목·대나무 담장·전통 대문 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
  - 3 boulevard-scale garden trees strictly 3x4 (48x64, urbanClass: tree-boulevard)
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
                    # Slight pixel-art serrated dither rim like mc-c-city-tree-keyaki
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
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


def _draw_mossy_rock(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    front_h: int = 2,
    moss_top: bool = True,
    seed: int = 0,
) -> None:
    """Small 3/4 garden boulder with chiseled front face, sunlit top plane, and optional moss cap."""
    st = P["stone"]
    ms = P["moss"]
    x_min = int(cx - rx - 2)
    x_max = int(cx + rx + 2)
    y_min = int(cy - ry - 2)
    y_max = int(cy + ry + front_h + 2)

    def in_top(px: int, py: int) -> bool:
        dx = (px - cx) / max(rx, 0.5)
        dy = (py - cy) / max(ry, 0.5)
        wob = 0.08 * math.sin((px * 1.9 + py * 2.7 + seed) * 0.85)
        return (dx * dx + dy * dy) <= (1.0 + wob)

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if not in_top(x, y):
                hit = 0
                for k in range(1, front_h + 1):
                    if in_top(x, y - k):
                        hit = k
                        break
                if hit:
                    bot = (not in_top(x, y + 1 - front_h)) and hit == front_h
                    side = (not in_top(x - 1, y - hit)) or (not in_top(x + 1, y - hit))
                    if bot or side:
                        c.set(x, y, st[0])
                    else:
                        c.set(x, y, st[2] if (x < cx and hit == 1) else st[1])

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if in_top(x, y):
                en = not in_top(x, y - 1)
                es = not in_top(x, y + 1)
                ew = not in_top(x - 1, y)
                ee = not in_top(x + 1, y)
                if en or ew or ee:
                    c.set(x, y, st[0])
                elif es:
                    c.set(x, y, st[4] if x <= cx else st[2])
                else:
                    light = -(x - cx) / max(rx, 1.0) * 0.6 - (y - cy) / max(ry, 1.0) * 0.7
                    col = st[5] if light > 0.22 else (st[4] if light > -0.2 else st[3])
                    if moss_top and (y <= cy) and ((x + y + seed) % 3 != 0):
                        col = ms[4] if light > 0.25 else ms[3]
                    c.set(x, y, col)


# ==============================================================================
# 1. jp-j07-garden-pine-niwaki (48x64, 3x4, Class A, urbanClass: tree-boulevard)
# Sculpted Japanese niwaki cloud-pruned black pine garden tree with sinuous
# gnarled bark trunk, wooden crutch prop (hozue), and layered dark-emerald needle pads.
# ==============================================================================
def gen_garden_pine_niwaki() -> None:
    c = Canvas(48, 64)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    cd = P["cedar"]
    gr = P["green"]
    fl = P["foliage"]
    md = P["midori"]
    ms = P["moss"]
    st = P["stone"]
    kr = P["kuro"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Stepped 2-tier opaque ground contact shadow (y=54..62)
    c.shadow_oval(24.0, 58.0, 17.5, 4.2, asph[0], pv[0])
    c.shadow_oval(35.0, 57.5, 6.0, 2.5, asph[0], pv[0])

    # 2. Mossy garden root mound & river rocks anchoring base (y=52..59)
    for y in range(53, 59):
        for x in range(11, 31):
            dx = (x - 20.5) / 9.5
            dy = (y - 56.0) / 2.8
            if dx * dx + dy * dy <= 1.0:
                if y == 58 or abs(dx) > 0.86:
                    col = fl[0]
                elif y <= 54 and x < 23:
                    col = ms[4] if (x + y) % 2 == 0 else fl[4]
                elif y <= 56:
                    col = ms[3] if (x * 3 + y) % 3 != 0 else fl[3]
                else:
                    col = ms[1] if (x + y) % 2 == 0 else fl[1]
                c.set(x, y, col)

    _draw_mossy_rock(c, 12.5, 55.5, 3.8, 2.1, front_h=2, moss_top=True, seed=3)
    _draw_mossy_rock(c, 27.5, 56.5, 3.2, 1.8, front_h=2, moss_top=True, seed=9)
    # Flat stone pad supporting the wooden crutch prop on the right (x=34..39, y=56..58)
    _draw_mossy_rock(c, 36.5, 56.5, 2.8, 1.5, front_h=2, moss_top=False, seed=5)

    # 3. Wooden crutch prop (頬杖 / hozue) supporting the sweeping lower-right pine bough!
    # Vertical cedar pole at x=35..36, y=38..56 + visible Y-fork saddle cradling the bough at y=35..38
    for y in range(38, 57):
        c.set(34, y, wd[1])  # crisp warm wood left outline
        c.set(35, y, cd[5] if y < 51 else cd[4])  # sunlit cedar pole face
        c.set(36, y, cd[2] if y < 51 else wd[2])  # shaded right side
        c.set(37, y, dw[0])

    # 4. Sinuous gnarled Japanese black pine trunk & sculptural boughs (黒松)
    def draw_bark_segment(
        pts: list[tuple[float, float, float]],
    ) -> None:
        """Draws a sinuous bark limb with fissured black-pine plate texture and top-left light."""
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
            for s in range(steps + 1):
                t = s / steps
                cx_p = x0 + (x1 - x0) * t
                cy_p = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                ir = int(rad + 1.5)
                for py in range(int(cy_p) - ir, int(cy_p) + ir + 1):
                    for px in range(int(cx_p) - ir, int(cx_p) + ir + 1):
                        dist = math.hypot(px - cx_p, py - cy_p)
                        if dist <= rad:
                            rel_x = (px - cx_p) / max(rad, 0.8)
                            # Fissured pine bark plates
                            plate = ((px * 5 + py * 3) % 7 == 0)
                            if dist >= rad - 0.85:
                                col = dw[0] if rel_x > -0.2 else dw[1]
                            elif rel_x < -0.32:
                                col = ch[5] if not plate else wd[3]
                            elif rel_x < 0.22:
                                col = wd[4] if not plate else dw[3]
                            else:
                                col = dw[2] if not plate else dw[1]
                            c.set(px, py, col)

    # Main S-curved trunk rising from mossy base (21,55) -> (16,44) -> (23,31) -> (21,16)
    main_trunk = [
        (22.0, 56.0, 4.4),
        (19.5, 53.0, 3.6),
        (17.0, 48.5, 3.2),
        (16.2, 43.5, 2.9),
        (18.5, 38.0, 2.7),
        (22.5, 32.5, 2.5),
        (24.0, 26.5, 2.2),
        (22.5, 20.0, 1.9),
        (21.0, 14.0, 1.5),
    ]
    draw_bark_segment(main_trunk)
    # Exposed surface roots gripping the mossy mound
    draw_bark_segment([(18.5, 54.5, 2.0), (15.0, 56.5, 1.4)])
    draw_bark_segment([(23.5, 54.5, 2.1), (26.5, 57.0, 1.4)])

    # Sculptural lateral pine boughs reaching out to support each cloud pad
    # Lower-left bough -> pad at (10, 38)
    draw_bark_segment([(16.5, 43.0, 2.2), (12.5, 40.5, 1.8), (9.5, 39.0, 1.4)])
    # Long sweeping lower-right bough resting visibly in the cedar Y-fork crutch (35, 37) -> pad at (37, 31)
    draw_bark_segment([(19.5, 39.5, 2.2), (27.5, 38.2, 1.9), (35.5, 36.8, 1.7), (38.0, 33.0, 1.4)])
    # Draw visible Y-fork cedar saddle cradling the sweeping pine bough & black shuro-nawa knot!
    c.set(33, 36, cd[5])
    c.set(34, 37, cd[5])
    c.set(37, 37, cd[3])
    c.set(38, 36, wd[2])
    c.set(32, 36, dw[0])
    c.set(39, 36, dw[0])
    c.hline(34, 37, 38, kr[0])
    c.set(35, 38, kr[2])
    c.hline(34, 36, 39, kr[1])
    # Mid-left bough -> pad at (11, 25)
    draw_bark_segment([(22.0, 32.0, 2.0), (16.5, 28.5, 1.7), (12.0, 26.5, 1.4)])
    # Mid-right bough -> pad at (35, 22)
    draw_bark_segment([(24.0, 27.5, 1.9), (30.0, 24.5, 1.6), (35.0, 23.0, 1.3)])
    # Upper-left bough -> pad at (14, 15)
    draw_bark_segment([(22.5, 20.5, 1.7), (17.0, 17.5, 1.4), (14.0, 16.0, 1.2)])
    # Upper-right bough -> pad at (31, 13)
    draw_bark_segment([(22.5, 18.5, 1.6), (27.5, 15.5, 1.4), (31.0, 14.0, 1.2)])

    # 5. Cloud-pruned dark-emerald pine needle pads (玉散らし, 7 layered horizontal pads!)
    # Drawn back-to-front so overlapping depth and crisp dark pruned undersides read clearly.
    def draw_pine_pad(cx: float, cy: float, rx: float, ry: float, seed: int) -> None:
        """
        Sculpts an authentic cloud-pruned niwaki needle cushion:
          - Flat-domed wide horizontal silhouette (ry < rx, flat-ish pruned bottom)
          - Bristling 2-3px upward pine-needle tufts along upper rim (never smooth lollipop!)
          - Rich dark-emerald 3/4 top-left needle clusters + crisp dark underside shelf
        """
        x_min = int(cx - rx - 3)
        x_max = int(cx + rx + 3)
        y_min = int(cy - ry - 3)
        y_max = int(cy + ry + 2)

        def in_pad(px: int, py: int) -> bool:
            dx = (px - cx) / max(rx, 1.0)
            # Flatter pruned underside (compress bottom half slightly) and domed upper crown
            if py > cy + 0.4 * ry:
                dy = (py - cy) / max(ry * 0.68, 0.8)
            else:
                dy = (py - cy) / max(ry * 1.06, 0.8)
            # Multi-lobe sub-cushion modulation + bristling needle-tuft crown
            lobe = 0.14 * math.cos((px - cx) * 0.65 + seed)
            tuft = 0.11 * (((px * 7 + seed * 3) % 5) - 2) * 0.5 if py < cy else 0.0
            return (dx * dx + dy * dy) <= (1.0 + lobe + tuft)

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if not in_pad(x, y):
                    continue
                en = not in_pad(x, y - 1)
                es = not in_pad(x, y + 1)
                ew = not in_pad(x - 1, y)
                ee = not in_pad(x + 1, y)

                rel_x = (x - cx) / max(rx, 1.0)
                rel_y = (y - cy) / max(ry, 1.0)

                if es or (ee and rel_y > 0.0):
                    # Crisp dark pruned underside & shaded right rim
                    c.set(x, y, fl[0] if rel_x > -0.3 else gr[0])
                elif en or ew:
                    # Bristling pine-needle outline (sunlit dark-green on top-left, deeper on right)
                    if rel_x < 0.15 and rel_y < -0.15 and ((x + seed) % 2 == 0):
                        c.set(x, y, gr[2])
                    else:
                        c.set(x, y, gr[1] if rel_x < 0.25 else fl[0])
                else:
                    # Interior multi-tuft pine needle clusters (2-4px needle radiating bundles)
                    cluster = ((x // 2) * 5 + (y // 2) * 9 + seed) % 7
                    needle_tip = ((x + y * 2 + seed) % 4 == 0)
                    light = -rel_x * 0.45 - rel_y * 0.80
                    if rel_y > 0.28:
                        # Shaded pruned lower shelf of cloud pad
                        col = gr[0] if cluster < 3 else gr[1]
                    elif light > 0.34:
                        col = fl[5] if (needle_tip and cluster < 4) else gr[4]
                    elif light > 0.04:
                        if cluster in (0, 1):
                            col = gr[4] if needle_tip else gr[3]
                        elif cluster in (2, 3, 4):
                            col = md[4] if needle_tip else gr[2]
                        else:
                            col = fl[2]  # deep needle pocket between sub-tufts!
                    elif light > -0.26:
                        col = gr[2] if cluster < 4 else md[2]
                    else:
                        col = gr[1] if cluster < 4 else fl[0]
                    c.set(x, y, col)

        # Add crisp upward 1-2px pine-needle spikes along sunlit upper-left crown tufts
        for tx in range(int(cx - rx * 0.72), int(cx + rx * 0.48), 3):
            for ty in range(y_min, int(cy) + 1):
                if in_pad(tx, ty) and not in_pad(tx, ty - 1):
                    c.set(tx, ty - 1, gr[3] if tx <= cx else gr[2])
                    if (tx + seed) % 2 == 0:
                        c.set(tx, ty, gr[4] if tx <= cx else gr[3])
                    break

    # Back/upper pads first, foreground sweeping pads after
    draw_pine_pad(31.5, 13.5, 8.2, 4.2, seed=2)   # Upper-right cloud pad
    draw_pine_pad(13.5, 15.5, 8.0, 4.2, seed=5)   # Upper-left cloud pad
    draw_pine_pad(21.5, 7.5, 9.2, 4.6, seed=1)    # Crown apex cloud pad (y=2..12)
    draw_pine_pad(35.5, 22.5, 9.0, 4.4, seed=7)   # Mid-right cloud pad
    draw_pine_pad(11.0, 25.5, 8.8, 4.5, seed=4)   # Mid-left cloud pad
    draw_pine_pad(23.0, 21.0, 7.5, 3.8, seed=11)  # Central forward bridge pad
    draw_pine_pad(10.0, 38.0, 8.2, 4.2, seed=8)   # Lower-left welcoming pad
    draw_pine_pad(37.2, 31.2, 8.6, 4.1, seed=13)  # Sweeping lower-right crutch-propped pad (Y-fork visible below!)

    c.save("jp-j07-garden-pine-niwaki")


# ==============================================================================
# 2. jp-j07-red-maple-garden (48x64, 3x4, Class A, urbanClass: tree-boulevard)
# Graceful Japanese momiji garden maple tree with slender grey-brown branching
# trunk and rich crimson-vermilion-amber autumn foliage canopy.
# ==============================================================================
def gen_red_maple_garden() -> None:
    c = Canvas(48, 64)
    st = P["stone"]
    wd = P["wood"]
    dw = P["darkwood"]
    kn = P["kinari"]
    mp = P["maple"]
    rd = P["red"]
    ak = P["aka"]
    og = P["orange"]
    yl = P["yellow"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Stepped 2-tier ground shadow + mossy root flare + fallen autumn momiji leaves!
    c.shadow_oval(24.5, 58.0, 17.0, 4.2, asph[0], pv[0])

    # Soft green moss bed at root base (contrasts beautifully with fallen scarlet leaves!)
    for y in range(54, 60):
        for x in range(13, 34):
            dx = (x - 23.0) / 10.0
            dy = (y - 57.0) / 2.6
            if dx * dx + dy * dy <= 1.0:
                col = fl[0] if y == 59 else (ms[3] if (x + y) % 2 == 0 and y < 57 else ms[2])
                if y <= 55 and x < 23:
                    col = ms[4]
                c.set(x, y, col)

    _draw_mossy_rock(c, 31.5, 56.5, 3.6, 2.0, front_h=2, moss_top=True, seed=7)

    # Scattered fallen crimson, vermilion & amber maple leaves on moss & shadow!
    fallen_leaves = [
        (10, 58, rd[4]), (11, 58, mp[3]),
        (15, 56, og[4]), (16, 57, rd[3]),
        (19, 59, yl[4]), (20, 59, og[3]),
        (26, 58, rd[4]), (27, 58, mp[4]),
        (29, 60, og[4]), (35, 59, rd[3]),
        (37, 57, yl[4]), (13, 60, mp[4]),
    ]
    for lx, ly, lcol in fallen_leaves:
        c.set(lx, ly, lcol)

    # 2. Slender smooth grey-brown multi-stem Japanese maple trunk (イロハモミジ)
    def draw_maple_limb(pts: list[tuple[float, float, float]]) -> None:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
            for s in range(steps + 1):
                t = s / steps
                cx_p = x0 + (x1 - x0) * t
                cy_p = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                ir = int(rad + 1.5)
                for py in range(int(cy_p) - ir, int(cy_p) + ir + 1):
                    for px in range(int(cx_p) - ir, int(cx_p) + ir + 1):
                        dist = math.hypot(px - cx_p, py - cy_p)
                        if dist <= rad:
                            rel_x = (px - cx_p) / max(rad, 0.7)
                            if dist >= rad - 0.82:
                                col = dw[1] if rel_x > 0 else st[0]
                            elif rel_x < -0.22:
                                col = kn[2] if (py % 5 != 0) else st[4]  # smooth pale grey-bark highlight
                            elif rel_x < 0.25:
                                col = st[3]
                            else:
                                col = st[1]
                            c.set(px, py, col)

    # Graceful twin-forking slender trunk rising from (22, 57) and branching delicately
    draw_maple_limb([
        (22.5, 57.0, 3.2),
        (22.0, 52.0, 2.5),
        (21.5, 46.5, 2.2),
        (20.0, 41.0, 1.9),
        (16.5, 34.0, 1.6),
        (12.5, 27.0, 1.3),
    ])
    # Exposed delicate root flare toes
    draw_maple_limb([(20.5, 55.5, 1.5), (17.5, 57.5, 1.0)])
    draw_maple_limb([(24.0, 55.5, 1.5), (26.5, 57.5, 1.0)])
    # Right & center ascending slender limbs (peeking through autumn canopy windows!)
    draw_maple_limb([
        (22.2, 48.0, 1.9),
        (25.5, 41.5, 1.7),
        (29.5, 34.5, 1.5),
        (34.5, 28.0, 1.2),
    ])
    draw_maple_limb([
        (20.5, 40.5, 1.6),
        (22.5, 31.0, 1.4),
        (23.5, 20.0, 1.2),
    ])
    draw_maple_limb([(15.5, 33.0, 1.3), (13.0, 20.0, 1.1)])
    draw_maple_limb([(29.0, 34.0, 1.3), (32.0, 19.5, 1.1)])

    # 3. Layered feathery autumn momiji canopy clusters (9 distinct star-leaved boughs, y=3..41)
    # No smooth round lollipop! Each bough has feathered serrated maple edges, deep burgundy
    # branch pockets, rich crimson/scarlet body, and sunlit vermilion/amber-gold upper tips.
    def draw_momiji_bough(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        warmth: int,
        seed: int,
    ) -> None:
        """
        warmth:
          2 = high sunlit crown (amber-gold tips + bright vermilion + scarlet)
          1 = mid sunlit bough (vermilion + rich crimson + deep wine pockets)
          0 = lower/rear shaded bough (deep burgundy + crimson + scarlet flecks)
        """
        x_min = int(cx - rx - 3)
        x_max = int(cx + rx + 3)
        y_min = int(cy - ry - 3)
        y_max = int(cy + ry + 3)

        def in_bough(px: int, py: int) -> bool:
            dx = (px - cx) / max(rx, 1.0)
            dy = (py - cy) / max(ry, 1.0)
            # Feathered palmate maple-leaf silhouette modulation (not smooth ellipse!)
            ang = math.atan2(dy, dx)
            serr = 0.14 * math.sin(ang * 7.0 + seed) + 0.08 * math.cos((px + py) * 1.3 + seed)
            return (dx * dx + dy * dy) <= (0.96 + serr)

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if not in_bough(x, y):
                    continue
                en = not in_bough(x, y - 1)
                es = not in_bough(x, y + 1)
                ew = not in_bough(x - 1, y)
                ee = not in_bough(x + 1, y)

                rel_x = (x - cx) / max(rx, 1.0)
                rel_y = (y - cy) / max(ry, 1.0)
                light = -rel_x * 0.50 - rel_y * 0.72
                clump = ((x // 2) * 7 + (y // 2) * 11 + seed) % 8
                spark = ((x * 3 + y * 5 + seed) % 5 == 0)

                if es or (ee and rel_y > -0.1):
                    c.set(x, y, mp[0] if rel_x > -0.2 else mp[1])
                elif en or ew:
                    if warmth >= 1 and light > 0.15 and ((x + y + seed) % 2 == 0):
                        c.set(x, y, rd[3] if warmth == 2 else mp[3])
                    else:
                        c.set(x, y, mp[1] if light > -0.1 else mp[0])
                else:
                    # Deep leaf-pocket valleys separating 2-4px star-leaf sub-clusters
                    if clump == 7 and light < 0.28:
                        col = mp[1] if warmth >= 1 else mp[0]
                    elif warmth == 2:
                        if light > 0.36:
                            col = yl[4] if (spark and clump < 3) else (og[4] if clump < 5 else rd[4])
                        elif light > 0.05:
                            col = og[3] if (spark and clump < 3) else (rd[4] if clump < 5 else rd[3])
                        elif light > -0.25:
                            col = rd[3] if clump < 5 else mp[3]
                        else:
                            col = mp[2] if clump < 5 else mp[1]
                    elif warmth == 1:
                        if light > 0.34:
                            col = og[4] if (spark and clump < 3) else rd[4]
                        elif light > 0.02:
                            col = rd[3] if clump < 4 else (ak[4] if spark else mp[4])
                        elif light > -0.26:
                            col = mp[3] if clump < 5 else mp[2]
                        else:
                            col = mp[1] if clump < 5 else mp[0]
                    else:
                        if light > 0.25:
                            col = rd[3] if spark else mp[4]
                        elif light > -0.15:
                            col = mp[3] if clump < 4 else mp[2]
                        else:
                            col = mp[1] if clump < 4 else mp[0]
                    c.set(x, y, col)

        # Delicate 1px feathered star-leaf tips extending off bough edges
        for deg in range(0, 360, 32):
            rad_a = math.radians(deg + seed * 11)
            tx = int(round(cx + (rx + 0.8) * math.cos(rad_a)))
            ty = int(round(cy + (ry + 0.6) * math.sin(rad_a)))
            if ty < cy and warmth >= 1:
                tcol = og[4] if (warmth == 2 and tx < cx) else rd[3]
            else:
                tcol = mp[2] if ty < cy + 2 else mp[1]
            c.set_if_empty(tx, ty, tcol)

    # Rear shaded boughs (creating dark depth windows where slender grey branches peek through!)
    draw_momiji_bough(16.0, 29.0, 7.5, 5.0, warmth=0, seed=3)
    draw_momiji_bough(32.5, 30.5, 8.0, 5.2, warmth=0, seed=6)
    draw_momiji_bough(24.0, 24.5, 8.0, 5.5, warmth=0, seed=9)

    # Re-accent peek-through slender maple branch forks in interior gaps (around y=29..36)
    for bx, by, bcol in (
        (19, 32, kn[2]), (20, 33, st[3]), (26, 33, st[3]), (27, 32, st[2]),
        (22, 28, kn[2]), (23, 29, st[2]),
    ):
        c.set(bx, by, bcol)

    # Mid-tier vibrant crimson & vermilion boughs (sweeping horizontal Japanese maple tiers!)
    draw_momiji_bough(10.5, 25.0, 7.8, 4.8, warmth=1, seed=2)   # Left sweeping tier
    draw_momiji_bough(37.0, 25.5, 8.0, 4.8, warmth=1, seed=8)   # Right sweeping tier
    draw_momiji_bough(11.5, 34.5, 6.8, 3.8, warmth=1, seed=12)  # Lower-left cascading spray
    draw_momiji_bough(35.5, 35.5, 7.0, 3.8, warmth=1, seed=15)  # Lower-right cascading spray
    draw_momiji_bough(25.0, 28.5, 7.5, 4.6, warmth=1, seed=5)   # Center-front crimson cluster

    # Upper sunlit crown boughs glowing with vermilion, scarlet & golden-amber tips!
    draw_momiji_bough(32.5, 16.0, 8.5, 5.2, warmth=1, seed=11)  # Upper-right crown lobe
    draw_momiji_bough(14.5, 15.5, 8.8, 5.4, warmth=2, seed=4)   # Sunlit upper-left crown lobe
    draw_momiji_bough(23.5, 9.5, 9.5, 5.5, warmth=2, seed=1)    # Apex sunlit momiji crown (y=3..15)
    draw_momiji_bough(21.5, 19.5, 7.8, 4.6, warmth=2, seed=14)  # Forward sunlit heart bough

    c.save("jp-j07-red-maple-garden")


# ==============================================================================
# 3. jp-j07-bamboo-grove-clump (48x64, 3x4, Class A, urbanClass: tree-boulevard)
# Dense clump of tall segmented green Japanese moso bamboo culms rising gracefully
# with feathery emerald leaf clusters at the upper canopy.
# ==============================================================================
def gen_bamboo_grove_clump() -> None:
    c = Canvas(48, 64)
    fl = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    md = P["midori"]
    ms = P["moss"]
    sw = P["straw"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["stone"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Stepped 2-tier ground shadow & mossy bamboo grove mound (y=53..62)
    c.shadow_oval(24.0, 58.0, 18.0, 4.2, asph[0], pv[0])

    for y in range(53, 60):
        for x in range(8, 40):
            dx = (x - 24.0) / 15.5
            dy = (y - 56.5) / 3.2
            if dx * dx + dy * dy <= 1.0:
                if y == 59 or abs(dx) > 0.90:
                    col = fl[0]
                elif y <= 55 and x < 26:
                    col = ms[4] if (x + y) % 2 == 0 else lw[3]
                elif y <= 57:
                    col = ms[3] if (x * 3 + y) % 3 != 0 else fl[3]
                else:
                    col = ms[1] if (x + y) % 2 == 0 else fl[1]
                c.set(x, y, col)

    # Garden border rock on left + fallen dry straw-gold bamboo leaves on moss
    _draw_mossy_rock(c, 10.5, 56.5, 3.4, 1.9, front_h=2, moss_top=True, seed=4)
    for lx, ly in ((16, 58), (17, 58), (24, 59), (30, 58), (31, 58), (35, 57)):
        c.set(lx, ly, sw[4])

    # 2. Background recessed darker bamboo culms first (depth layer! 5 back culms)
    def draw_bamboo_culm(
        base_x: float,
        base_y: int,
        top_y: int,
        sway_dx: float,
        width: int,
        tier: str,
        node_period: int,
        node_phase: int,
    ) -> None:
        """
        Draws a tall segmented Japanese moso bamboo culm (孟宗竹) with cylindrical shading
        and crisp pale powdery node rings + dark sheath scars every `node_period` px.
        """
        span = max(base_y - top_y, 1)
        for y in range(top_y, base_y + 1):
            t = (base_y - y) / span  # 0 at base, 1 at top
            cx_f = base_x + sway_dx * (t * t)
            x0 = int(round(cx_f))
            is_node_hi = ((y + node_phase) % node_period == 0)
            is_node_sh = ((y + node_phase) % node_period == 1)

            if tier == "back":
                if width == 2:
                    if is_node_hi:
                        c.set(x0, y, md[4])
                        c.set(x0 + 1, y, md[2])
                    elif is_node_sh:
                        c.set(x0, y, fl[0])
                        c.set(x0 + 1, y, fl[0])
                    else:
                        c.set(x0, y, md[2])
                        c.set(x0 + 1, y, gr[0])
                else:
                    for k, col in enumerate((gr[0], md[3], md[2], gr[0])):
                        if is_node_hi and k in (1, 2):
                            col = md[5] if k == 1 else md[3]
                        elif is_node_sh:
                            col = fl[0]
                        c.set(x0 + k, y, col)
            else:
                # Crisp foreground vibrant green moso bamboo culm (width 3 or 4)
                if width == 3:
                    if is_node_hi:
                        # Iconic pale powdery white-green bamboo node ring protruding slightly!
                        c.set(x0 - 1, y, fl[1])
                        c.set(x0, y, ms[5])
                        c.set(x0 + 1, y, fl[5])
                        c.set(x0 + 2, y, fl[2])
                    elif is_node_sh:
                        c.set(x0, y, fl[1])
                        c.set(x0 + 1, y, fl[2])
                        c.set(x0 + 2, y, fl[0])
                    else:
                        c.set(x0, y, fl[5] if t < 0.7 else fl[4])
                        c.set(x0 + 1, y, lw[3] if tier == "front_warm" else gr[3])
                        c.set(x0 + 2, y, fl[1])
                else:  # width == 4 (thick hero moso culm!)
                    if is_node_hi:
                        c.set(x0 - 1, y, fl[2])
                        c.set(x0, y, ms[5])
                        c.set(x0 + 1, y, gr[5])
                        c.set(x0 + 2, y, fl[4])
                        c.set(x0 + 3, y, fl[1])
                    elif is_node_sh:
                        c.set(x0, y, fl[1])
                        c.set(x0 + 1, y, fl[2])
                        c.set(x0 + 2, y, fl[1])
                        c.set(x0 + 3, y, fl[0])
                    else:
                        c.set(x0, y, fl[1])        # crisp left dark green edge
                        c.set(x0 + 1, y, fl[6])    # sunlit fresh bamboo highlight
                        c.set(x0 + 2, y, fl[4] if tier == "front_warm" else gr[3])
                        c.set(x0 + 3, y, fl[1])    # shaded right cylinder edge

    # Recessed background culms
    draw_bamboo_culm(13.0, 56, 15, -2.0, width=2, tier="back", node_period=7, node_phase=2)
    draw_bamboo_culm(19.0, 56, 11, -1.0, width=3, tier="back", node_period=7, node_phase=5)
    draw_bamboo_culm(26.0, 56, 10, 0.8, width=3, tier="back", node_period=7, node_phase=1)
    draw_bamboo_culm(32.0, 56, 14, 2.0, width=2, tier="back", node_period=7, node_phase=4)
    draw_bamboo_culm(36.0, 57, 18, 2.6, width=2, tier="back", node_period=6, node_phase=0)

    # Rear-layer upper bamboo leaf canopy plumes (so front culms can overlap mid-canopy cleanly!)
    def draw_bamboo_leaf_spray(cx: int, cy: int, rx: int, ry: int, bright: bool, seed: int) -> None:
        """
        Draws feathery lance-shaped drooping Japanese bamboo leaf sprays (笹葉)
        radiating in diagonal/arching 3-5px blades rather than round blobs!
        """
        # Base dark canopy core behind the blades
        for y in range(cy - ry + 1, cy + ry):
            for x in range(cx - rx + 1, cx + rx):
                dx = (x - cx) / max(rx, 1.0)
                dy = (y - cy) / max(ry, 1.0)
                if dx * dx + dy * dy <= 0.72:
                    c.set(x, y, fl[1] if (x + y + seed) % 2 == 0 else gr[0])

        # Radiating lance-shaped bamboo leaf blades (3-5px strokes!)
        blade_dirs = [
            (-3, -2), (-4, -1), (-4, 1), (-3, 3), (-2, 4),
            (0, -3), (1, 4), (3, -2), (4, -1), (4, 1), (3, 3), (2, 4),
            (-2, -3), (2, -3), (-1, 3),
        ]
        for idx, (vx, vy) in enumerate(blade_dirs):
            ox = cx + int((rx * 0.52) * (vx / 4.0)) + ((idx + seed) % 3 - 1)
            oy = cy + int((ry * 0.48) * (vy / 4.0))
            steps = 4 if (idx % 2 == 0) else 3
            for s in range(steps):
                px = ox + int(round(vx * (s / 3.0)))
                py = oy + int(round(vy * (s / 3.0))) + (1 if s == steps - 1 and vy >= 0 else 0)
                rel_light = -(px - cx) * 0.4 - (py - cy) * 0.7
                if s == steps - 1:
                    # Sharp pointed bamboo leaf tip
                    col = fl[5] if (bright and rel_light > 0) else (gr[3] if rel_light > -2 else fl[1])
                elif bright and rel_light > 1.2:
                    col = fl[6] if (s == 1 and idx % 3 == 0) else fl[5]
                elif rel_light > -1.0:
                    col = lw[4] if bright else gr[3]
                elif rel_light > -3.0:
                    col = gr[2] if (idx % 2 == 0) else fl[2]
                else:
                    col = fl[0] if py > cy + 2 else gr[1]
                c.set(px, py, col)

    # Rear shaded bamboo leaf sprays
    draw_bamboo_leaf_spray(13, 18, 8, 6, bright=False, seed=2)
    draw_bamboo_leaf_spray(35, 19, 8, 6, bright=False, seed=5)
    draw_bamboo_leaf_spray(24, 15, 9, 6, bright=False, seed=8)
    draw_bamboo_leaf_spray(9, 26, 6, 5, bright=False, seed=11)
    draw_bamboo_leaf_spray(39, 27, 6, 5, bright=False, seed=13)

    # 3. Crisp Foreground Segmented Green Moso Bamboo Culms (5 hero culms!)
    # Left-outer culm
    draw_bamboo_culm(10.0, 56, 20, -2.2, width=3, tier="front", node_period=7, node_phase=3)
    # Left-center hero thick culm!
    draw_bamboo_culm(15.0, 57, 13, -1.5, width=4, tier="front_warm", node_period=8, node_phase=1)
    # Center-tall hero thick culm!
    draw_bamboo_culm(22.0, 58, 9, -0.3, width=4, tier="front_warm", node_period=8, node_phase=5)
    # Right-center culm
    draw_bamboo_culm(28.5, 57, 13, 1.4, width=3, tier="front", node_period=7, node_phase=2)
    # Right-outer culm
    draw_bamboo_culm(33.5, 56, 21, 2.5, width=3, tier="front", node_period=7, node_phase=6)

    # Two cute conical bamboo shoots (筍 / takenoko) sprouting at the mossy base!
    for sx, sy in ((20, 54), (31, 55)):
        # Layered brown-and-tan bamboo shoot husks (3x4 px cone)
        c.set(sx + 1, sy, sw[5])
        c.hline(sx, sx + 2, sy + 1, sw[3])
        c.set(sx, sy + 1, sw[4])
        c.hline(sx, sx + 2, sy + 2, wd[3])
        c.set(sx + 1, sy + 2, sw[4])
        c.hline(sx, sx + 2, sy + 3, dw[2])
        c.set(sx, sy + 3, wd[3])

    # Delicate side bamboo twigs & small mid-stem leaf tufts sprouting from culm nodes (y=32..44)
    # Left node sprig around (8, 37)
    c.line(10, 39, 7, 36, fl[2])
    for lx, ly, lcol in ((6, 35, fl[5]), (7, 35, fl[4]), (5, 36, fl[5]), (6, 37, gr[3]), (8, 35, fl[6])):
        c.set(lx, ly, lcol)
    # Right node sprig around (39, 38)
    c.line(36, 40, 39, 37, fl[2])
    for lx, ly, lcol in ((40, 36, fl[4]), (41, 37, gr[3]), (39, 36, fl[5]), (40, 38, gr[2]), (42, 38, fl[1])):
        c.set(lx, ly, lcol)
    # Center-left delicate leaf tuft at (19, 34)
    for lx, ly, lcol in ((19, 33, fl[5]), (20, 34, gr[3]), (18, 34, fl[4])):
        c.set(lx, ly, lcol)

    # 4. Sunlit Upper Feathery Emerald Bamboo Leaf Plumes (y=2..28, rich multi-cluster crown!)
    draw_bamboo_leaf_spray(15, 11, 8, 5, bright=True, seed=1)    # Upper-left sunlit plume
    draw_bamboo_leaf_spray(24, 7, 9, 5, bright=True, seed=3)     # Crown apex feathery plume (y=2..12)
    draw_bamboo_leaf_spray(33, 12, 8, 5, bright=True, seed=6)    # Upper-right plume
    draw_bamboo_leaf_spray(9, 20, 7, 5, bright=True, seed=4)     # Mid-upper left cascading spray
    draw_bamboo_leaf_spray(20, 18, 7, 5, bright=True, seed=7)    # Center-left forward spray
    draw_bamboo_leaf_spray(30, 19, 7, 5, bright=False, seed=9)   # Center-right spray
    draw_bamboo_leaf_spray(39, 21, 7, 5, bright=False, seed=12)  # Mid-upper right cascading spray

    c.save("jp-j07-bamboo-grove-clump")


# ==============================================================================
# 4. jp-j07-azalea-bush-pink (48x32, 3x2, Class B)
# Cloud-sheared karikomi Japanese garden azalea bushes dotted with bright pink
# and magenta spring blossoms.
# ==============================================================================
def gen_azalea_bush_pink() -> None:
    c = Canvas(48, 32)
    fl = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    ms = P["moss"]
    pk = P["pink"]
    rd = P["red"]
    wh = P["white"]
    dw = P["darkwood"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Opaque stepped ground contact shadow underneath the 3 karikomi domes (y=23..30)
    c.shadow_oval(17.5, 25.5, 13.5, 3.4, asph[0], pv[0])
    c.shadow_oval(33.5, 25.0, 11.0, 3.2, asph[0], pv[0])
    c.shadow_oval(26.5, 27.0, 11.5, 3.0, asph[0], pv[0])

    # Small mossy garden border boulder tucked at front-left corner (x=4..10, y=22..26)
    _draw_mossy_rock(c, 7.0, 24.0, 3.3, 1.8, front_h=2, moss_top=True, seed=2)

    def draw_karikomi_azalea_dome(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        flower_pts: list[tuple[int, int, str]],
        seed: int,
    ) -> None:
        """
        Sculpts a cloud-sheared karikomi (刈り込み) satsuki azalea cushion:
          - Rounded 3/4 top foliage plane + flatter pruned bottom skirt with peeking woody stems
          - Textured 2-3px azalea leaf clusters (zero smooth gradient!)
          - Vibrant pink, magenta & blush 5-petal blossom clusters
        """
        # Short dark woody shrub stems peeking in shadow under bottom hem
        for sx in (int(cx - rx * 0.35), int(cx + rx * 0.25)):
            c.vline(sx, int(cy + ry - 1), int(cy + ry + 1), dw[1])

        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)

        def in_dome(px: int, py: int) -> bool:
            dx = (px - cx) / max(rx, 1.0)
            if py > cy + 0.25 * ry:
                dy = (py - cy) / max(ry * 0.78, 0.8)  # neatly sheared lower skirt
            else:
                dy = (py - cy) / max(ry * 1.04, 0.8)  # plump 3/4 sheared top dome
            wob = 0.06 * math.sin((px * 1.5 + py * 2.1 + seed) * 1.1)
            return (dx * dx + dy * dy) <= (1.0 + wob)

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if not in_dome(x, y):
                    continue
                en = not in_dome(x, y - 1)
                es = not in_dome(x, y + 1)
                ew = not in_dome(x - 1, y)
                ee = not in_dome(x + 1, y)

                rel_x = (x - cx) / max(rx, 1.0)
                rel_y = (y - cy) / max(ry, 1.0)
                light = -rel_x * 0.45 - rel_y * 0.78
                leaf = ((x // 2) * 5 + (y // 2) * 7 + seed) % 6

                if es or (ee and rel_y > 0.1):
                    c.set(x, y, fl[0])
                elif en or ew:
                    c.set(x, y, fl[2] if (light > 0.15 and (x + y) % 2 == 0) else fl[1])
                else:
                    if rel_y > 0.38:
                        col = fl[1] if leaf < 4 else fl[0]
                    elif light > 0.32:
                        col = fl[5] if (leaf in (0, 1) and (x + y) % 2 == 0) else lw[4]
                    elif light > 0.0:
                        col = fl[4] if leaf < 3 else (lw[2] if leaf < 5 else fl[2])
                    elif light > -0.28:
                        col = fl[3] if leaf < 3 else fl[2]
                    else:
                        col = fl[1] if leaf < 4 else gr[0]
                    c.set(x, y, col)

        # Dotted bright pink, magenta & pale-blush satsuki azalea blossoms!
        for fx, fy, variant in flower_pts:
            if variant == "bright":
                # 4-5px star-blossom cluster: deep magenta throat + vivid pink/blush petals
                c.set(fx, fy, pk[1])          # deep throat center
                c.set(fx - 1, fy, pk[4])      # left sunlit pink petal
                c.set(fx, fy - 1, pk[5])      # top pale blush-pink petal
                c.set(fx + 1, fy, pk[3])      # right rose petal
                c.set(fx, fy + 1, pk[2])      # lower magenta petal
            elif variant == "magenta":
                c.set(fx, fy, rd[1])
                c.set(fx - 1, fy, pk[3])
                c.set(fx, fy - 1, pk[4])
                c.set(fx + 1, fy, pk[2])
                c.set(fx + 1, fy - 1, rd[3])
            elif variant == "white_blush":
                # Classic variegated satsuki azalea bloom (pink & crisp white petals!)
                c.set(fx, fy, pk[2])
                c.set(fx - 1, fy, wh[6])
                c.set(fx, fy - 1, pk[5])
                c.set(fx + 1, fy, pk[4])
            else:  # "bud" (2px delicate spring bud)
                c.set(fx, fy, pk[4])
                c.set(fx + 1, fy, pk[2])

    # 2. Rear-right sheared karikomi azalea dome (cx=34.5, cy=14.5, rx=10.2, ry=7.2)
    draw_karikomi_azalea_dome(
        34.5,
        14.5,
        10.2,
        7.2,
        flower_pts=[
            (31, 10, "bright"), (36, 10, "magenta"), (40, 13, "bright"),
            (33, 12, "bright"), (37, 13, "white_blush"), (39, 16, "magenta"),
            (42, 15, "bright"), (29, 12, "magenta"), (35, 15, "bud"),
        ],
        seed=4,
    )

    # 3. Rear-left larger sheared karikomi azalea dome (cx=17.0, cy=13.5, rx=12.2, ry=8.2)
    draw_karikomi_azalea_dome(
        17.0,
        13.5,
        12.2,
        8.2,
        flower_pts=[
            (12, 8, "bright"), (17, 7, "white_blush"), (22, 9, "magenta"),
            (9, 11, "bright"), (14, 10, "bright"), (19, 11, "bright"),
            (7, 14, "magenta"), (12, 14, "white_blush"), (16, 14, "magenta"),
            (21, 13, "bright"), (24, 11, "bud"), (10, 17, "magenta"),
            (14, 17, "bright"),
        ],
        seed=1,
    )

    # 4. Foreground center-right lower cushion overlapping both (cx=26.5, cy=20.0, rx=11.0, ry=6.5)
    draw_karikomi_azalea_dome(
        26.5,
        20.0,
        11.0,
        6.5,
        flower_pts=[
            (21, 16, "bright"), (25, 15, "bright"), (29, 16, "white_blush"),
            (33, 17, "magenta"), (19, 19, "magenta"), (23, 19, "bright"),
            (27, 19, "magenta"), (31, 20, "bright"), (35, 20, "white_blush"),
            (21, 22, "bright"), (26, 22, "magenta"), (30, 22, "bud"),
        ],
        seed=9,
    )

    # Tiny fallen pink azalea petals resting on the mossy corner stone & shadow!
    c.set(8, 26, pk[4])
    c.set(14, 27, pk[5])
    c.set(36, 27, pk[3])

    c.save("jp-j07-azalea-bush-pink")


# ==============================================================================
# 5. jp-j07-hydrangea-corner (32x32, 2x2, Class B)
# Lush rainy-season ajisai hydrangea shrub bursting with rounded periwinkle-blue
# and lavender flower clusters among broad dark-green leaves.
# ==============================================================================
def gen_hydrangea_corner() -> None:
    c = Canvas(32, 32)
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    pk = P["pink"]
    ms = P["moss"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Stepped ground contact shadow (y=24..30) + wet garden slate corner stone
    c.shadow_oval(16.5, 26.5, 13.0, 3.6, asph[0], pv[0])
    _draw_mossy_rock(c, 25.5, 25.5, 3.5, 2.0, front_h=2, moss_top=True, seed=6)

    # 2. Broad veined dark-emerald hydrangea leaf mound & radiating pointed leaves (紫陽花の葉)
    # Interior shaded leaf core (cx=15.5, cy=17.0, rx=12.0, ry=9.5)
    for y in range(7, 27):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 17.0) / 9.5
            ang = math.atan2(dy, dx)
            lobe = 0.14 * math.cos(ang * 8.0 + 1.2)
            if dx * dx + dy * dy <= 0.92 + lobe:
                if y >= 24 or dx > 0.76:
                    col = gr[0]
                elif y < 13 and x < 18:
                    col = gr[3] if (x + y) % 2 == 0 else fl[3]
                elif (x * 3 + y * 5) % 4 == 0:
                    col = gr[1]
                else:
                    col = gr[2] if x < 20 else tl[1]
                c.set(x, y, col)

    # Sculpted individual broad pointed serrated leaves fanning around the perimeter!
    def draw_broad_leaf(x0: int, y0: int, vx: int, vy: int, bright: bool) -> None:
        """Draws a broad 5x4 pointed hydrangea leaf with crisp central bright vein."""
        steps = 4
        for s in range(steps + 1):
            px = x0 + int(round(vx * s / steps))
            py = y0 + int(round(vy * s / steps))
            rad = 2 if 1 <= s <= 2 else (1 if s == 3 else 0)
            for oy in range(-rad, rad + 1):
                for ox in range(-rad, rad + 1):
                    if abs(ox) + abs(oy) <= rad + (1 if rad == 2 else 0):
                        if ox == 0 and oy == 0 and s < steps:
                            col = fl[5] if bright else gr[3]  # central leaf midrib vein!
                        elif oy > 0 or ox > 0:
                            col = gr[1] if bright else gr[0]
                        else:
                            col = gr[3] if bright else gr[2]
                        c.set(px + ox, py + oy, col)

    broad_leaves = [
        (8, 12, -5, -3, True),
        (7, 17, -5, 1, True),
        (9, 21, -5, 4, True),
        (14, 22, -2, 5, True),
        (19, 22, 2, 5, False),
        (23, 18, 5, 2, False),
        (23, 12, 5, -2, False),
        (16, 9, 0, -5, True),
        (11, 9, -3, -4, True),
        (21, 9, 3, -4, False),
    ]
    for lx, ly, vx, vy, br in broad_leaves:
        draw_broad_leaf(lx, ly, vx, vy, br)

    # 3. Seven Plump Rounded Ajisai Flower Heads (periwinkle-blue, sky-hydrangea & lavender-violet!)
    def draw_ajisai_globe(cx: float, cy: float, rx: float, ry: float, hue: str, seed: int) -> None:
        """
        Sculpts a globose hydrangea corymb composed of tiny 4-petal cross florets
        with crisp 3/4 top-left illumination and cool shaded undersides.
        """
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)

        def in_head(px: int, py: int) -> bool:
            dx = (px - cx) / max(rx, 0.8)
            dy = (py - cy) / max(ry, 0.8)
            bump = 0.10 * (((px * 5 + py * 7 + seed) % 3) - 1)
            return (dx * dx + dy * dy) <= (1.0 + bump)

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if not in_head(x, y):
                    continue
                es = not in_head(x, y + 1)
                ee = not in_head(x + 1, y)
                rel_x = (x - cx) / max(rx, 1.0)
                rel_y = (y - cy) / max(ry, 1.0)
                light = -rel_x * 0.50 - rel_y * 0.72
                # Cross-floret micro-pattern
                floret_eye = ((x + seed) % 3 == 1) and ((y + seed) % 3 == 1)
                petal_hi = ((x + y + seed) % 2 == 0)

                if hue == "periwinkle":
                    if es or (ee and rel_y > 0.1):
                        col = bl[1]
                    elif floret_eye:
                        col = nv[2] if light < 0.2 else bl[3]
                    elif light > 0.30:
                        col = gl[6] if petal_hi else bl[5]
                    elif light > -0.15:
                        col = bl[5] if petal_hi else bl[4]
                    else:
                        col = bl[3] if petal_hi else bl[2]
                elif hue == "lavender":
                    # Soft rainy-season violet-lavender ajisai (navy + pink + coolwhite)
                    if es or (ee and rel_y > 0.1):
                        col = nv[1]
                    elif floret_eye:
                        col = pk[2] if light > 0.0 else nv[2]
                    elif light > 0.30:
                        col = wh[5] if petal_hi else pk[5]
                    elif light > -0.15:
                        col = nv[5] if petal_hi else pk[4]
                    else:
                        col = nv[4] if petal_hi else nv[3]
                else:  # "indigo_blue"
                    if es or (ee and rel_y > 0.1):
                        col = nv[1]
                    elif floret_eye:
                        col = bl[2]
                    elif light > 0.28:
                        col = cw[5] if petal_hi else bl[5]
                    elif light > -0.15:
                        col = bl[4] if petal_hi else nv[4]
                    else:
                        col = nv[3] if petal_hi else bl[2]
                c.set(x, y, col)

    # Arrange 7 lush flower globes across the 3/4 shrub dome (back to front)
    draw_ajisai_globe(22.5, 11.0, 3.6, 2.9, "indigo_blue", seed=2)
    draw_ajisai_globe(10.5, 10.5, 3.8, 3.0, "periwinkle", seed=1)
    draw_ajisai_globe(16.5, 8.0, 3.6, 2.8, "lavender", seed=4)
    draw_ajisai_globe(24.0, 17.5, 3.6, 2.9, "lavender", seed=7)
    draw_ajisai_globe(8.0, 17.0, 3.8, 3.1, "indigo_blue", seed=5)
    draw_ajisai_globe(15.0, 14.5, 4.2, 3.3, "periwinkle", seed=3)  # Hero central periwinkle globe
    draw_ajisai_globe(17.0, 21.5, 3.8, 2.8, "lavender", seed=9)    # Foreground lower lavender globe

    # Sparkling rainy-season dewdrop glints on two broad dark leaves!
    c.set(6, 17, gl[6])
    c.set(12, 24, gl[6])

    c.save("jp-j07-hydrangea-corner")


# ==============================================================================
# 6. jp-j07-bamboo-fence-kenn (48x32, 3x2, Class B)
# Classic tight vertical split-bamboo Kenninji-gaki privacy garden fence bound
# horizontally with thick bamboo rails and crisp black palm-twine knots.
# ==============================================================================
def gen_bamboo_fence_kenn() -> None:
    c = Canvas(48, 32)
    sw = P["straw"]
    cr = P["cream"]
    ms = P["moss"]
    fl = P["foliage"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    kr = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow (y=26..29) + low cut-stone foundation curb (延石, y=24..27)
    c.fill_rect(3, 27, 45, 29, pv[0])
    c.hline(4, 44, 28, asph[0])
    c.set(3, 29, TRANSPARENT)
    c.set(45, 29, TRANSPARENT)

    # Low garden foundation stone curb under the bamboo slats (x=5..42, y=25..27)
    for x in range(5, 43):
        joint = (x in (14, 24, 34))
        c.set(x, 25, st[2] if joint else st[5])  # 1px 3/4 stone curb top lip
        c.set(x, 26, st[1] if joint else st[3])  # front stone face
        c.set(x, 27, st[0])                      # bottom stone outline
    # Velvety green moss patches clinging to stone curb joints!
    for mx in (13, 14, 15, 24, 25, 33, 34):
        c.set(mx, 26, ms[3] if mx % 2 == 0 else ms[2])

    # 2. Tight vertical split-bamboo privacy slats (立子, x=6..41, y=8..24)
    # 18 two-pixel vertical split-bamboo strips with natural golden-straw / weathered-sage variation
    for idx, sx in enumerate(range(6, 42, 2)):
        sage_tint = (idx % 5 == 2)
        node_y = 10 + ((idx * 5) % 13)
        for y in range(8, 25):
            if y == 8:
                # Deep shadow cast immediately under overhanging top coping bamboo!
                c.set(sx, y, dw[1])
                c.set(sx + 1, y, dw[0])
                continue
            if y == node_y:
                # Subtle horizontal bamboo node joint on individual split slat
                c.set(sx, y, cr[5] if not sage_tint else ms[5])
                c.set(sx + 1, y, sw[2] if not sage_tint else ms[2])
            else:
                if sage_tint:
                    hi = ms[5] if y < 19 else ms[4]
                    sh = ms[3] if y < 19 else ms[2]
                else:
                    warm = (idx % 3 == 0)
                    hi = cr[5] if (warm and y < 18) else (sw[5] if y < 20 else sw[4])
                    sh = sw[3] if y < 20 else sw[2]
                c.set(sx, y, hi)      # sunlit left convex curve of split bamboo
                c.set(sx + 1, y, sh)  # shaded right groove between vertical slats

    # 3. Three Horizontal Split-Bamboo Binding Rails (押縁 / 胴縁, y=10..11, 16..17, 21..22)
    for ry in (10, 16, 21):
        # 1px cast shadow immediately beneath each horizontal rail (y = ry + 2)
        for x in range(6, 42):
            c.set(x, ry + 2, sw[1] if (x % 2 == 0) else dw[1])
        # 2px rounded horizontal half-bamboo rail with node dividers at x=18, 31
        for x in range(6, 42):
            if x in (18, 31):
                c.set(x, ry, cr[6])
                c.set(x, ry + 1, sw[2])
            else:
                c.set(x, ry, cr[5] if x < 34 else sw[5])      # sunlit upper curve
                c.set(x, ry + 1, sw[4] if x < 34 else sw[3])  # lower curve

        # Iconic crisp black palm-twine knots (シュロ縄の飾り結び, kuro[0..2]) every 6px!
        for kx in (9, 15, 21, 27, 33, 39):
            c.set(kx, ry, kr[2])        # sunlit top strand of black twine
            c.set(kx + 1, ry, kr[0])
            c.set(kx, ry + 1, kr[0])    # tight cross-knot core
            c.set(kx + 1, ry + 1, kr[1])
            if ry == 21:
                # Hanging short twin twine tails on lowest rail
                c.set(kx, ry + 2, kr[0])

    # 4. Thick Half-Cylinder Split-Bamboo Top Coping Rail (玉縁 / tamabuchi, x=5..42, y=3..7, 5px 3/4 top!)
    for x in range(5, 43):
        is_joint = (x in (17, 30))
        c.set(x, 3, dw[1])                                         # crisp dark back-top outline
        c.set(x, 4, cr[6] if is_joint else sw[5])                  # 3/4 upper rounded bamboo plane
        c.set(x, 5, cr[6] if not is_joint else sw[4])              # bright sunlit bamboo crown ridge!
        c.set(x, 6, sw[4] if not is_joint else sw[2])              # front-facing cylinder belly
        c.set(x, 7, sw[1])                                         # crisp bottom lip of tamabuchi cap
    # Black palm-twine bindings wrapping right over the top tamabuchi coping rail!
    for tx in (12, 24, 36):
        c.vline(tx, 3, 7, kr[1])
        c.vline(tx + 1, 4, 7, kr[0])
        c.set(tx, 4, kr[2])

    # 5. Seasoned Dark Cedar End Pillars (親柱, left x=2..5, right x=42..45, y=2..27)
    for px0 in (2, 42):
        # 3/4 Dark copper/burnt-cedar pyramid weather cap (y=2..5, 4px 3/4 top cap!)
        c.hline(px0, px0 + 3, 2, kr[1])
        c.hline(px0, px0 + 3, 3, kr[4])
        c.set(px0, 3, kr[5])
        c.hline(px0, px0 + 3, 4, kr[3])
        c.set(px0 + 3, 4, kr[1])
        c.hline(px0, px0 + 3, 5, dw[0])  # cap overhang shadow

        # Vertical seasoned chestnut/cedar timber post (y=6..27)
        for y in range(6, 28):
            if y == 27:
                c.hline(px0, px0 + 3, y, dw[0])
            else:
                grain = ((y * 3 + px0) % 7 == 0)
                c.set(px0, y, dw[1])
                c.set(px0 + 1, y, cd[4] if not grain else wd[4])
                c.set(px0 + 2, y, wd[3] if not grain else wd[2])
                c.set(px0 + 3, y, dw[0])

    # Small tuft of emerald garden fern/moss at front-left post foot (x=1..5, y=24..27)
    for fx, fy, fcol in ((1, 26, fl[2]), (2, 25, fl[4]), (3, 26, ms[4]), (4, 27, fl[1])):
        c.set(fx, fy, fcol)

    c.save("jp-j07-bamboo-fence-kenn")


# ==============================================================================
# 7. jp-j07-bamboo-fence-yots (48x32, 3x2, Class B)
# Openwork square-lattice Yotsume-gaki bamboo garden fence tied cleanly with
# black twine knots, letting garden foliage peek through (transparent gaps!).
# ==============================================================================
def gen_bamboo_fence_yots() -> None:
    c = Canvas(48, 32)
    fl = P["foliage"]
    gr = P["green"]
    lw = P["lawn"]
    ms = P["moss"]
    sw = P["straw"]
    kr = P["kuro"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Discontinuous ground shadow under posts & lattice shadow bar (preserving open air above!)
    for sx0, sx1 in ((2, 8), (21, 27), (40, 46)):
        c.fill_rect(sx0, 26, sx1, 28, pv[0])
        c.hline(sx0 + 1, sx1 - 1, 27, asph[0])
    # Cast lattice shadow strip on ground at y=27..28
    c.hline(8, 40, 27, pv[0])
    for gx in (10, 11, 16, 17, 29, 30, 35, 36):
        c.set(gx + 1, 28, asph[0])

    # Small garden moss & fern tufts peeking around post bases (leaving lattice windows 100% open!)
    _draw_mossy_rock(c, 7.5, 25.5, 2.6, 1.5, front_h=1, moss_top=True, seed=3)
    for fx, fy, fcol in (
        (5, 24, fl[4]), (6, 23, lw[4]), (9, 24, fl[3]), (10, 25, ms[3]),
        (21, 25, ms[4]), (26, 24, fl[4]), (27, 25, ms[2]),
        (39, 24, lw[4]), (40, 25, ms[3]), (45, 25, fl[3]),
    ):
        c.set(fx, fy, fcol)

    # 2. Five Slender Vertical Green-Bamboo Lattice Poles (立子, width 2px, y=6..26)
    # Positioned at x=10..11, 16..17, 29..30, 35..36 -> open 4px-wide transparent windows between!
    pole_xs = (10, 16, 29, 35)
    for idx, px in enumerate(pole_xs):
        # 2px rounded cut-bamboo top tip (y=6..7)
        c.set(px, 6, ms[5])
        c.set(px + 1, 6, fl[4])
        node_y = 13 if idx % 2 == 0 else 19
        for y in range(7, 27):
            if y == 26:
                c.set(px, y, fl[1])
                c.set(px + 1, y, fl[0])
            elif y == node_y:
                c.set(px, y, sw[5])
                c.set(px + 1, y, fl[3])
            else:
                c.set(px, y, fl[5] if y < 22 else fl[4])
                c.set(px + 1, y, gr[2] if y < 22 else fl[1])

    # 3. Three Horizontal Green-Bamboo Cross-Rails (胴縁, y=9..10, y=15..16, y=21..22)
    # Open 4px-tall transparent windows between y=11..14 and y=17..20!
    rail_ys = (9, 15, 21)
    for ry in rail_ys:
        for x in range(2, 46):
            is_node = (x in (13, 27, 38))
            if x in (2, 45):
                c.set(x, ry, fl[2])
                c.set(x, ry + 1, fl[0])
            elif is_node:
                c.set(x, ry, sw[5])
                c.set(x, ry + 1, fl[2])
            else:
                c.set(x, ry, fl[6] if x < 34 else fl[5])      # sunlit fresh green bamboo top
                c.set(x, ry + 1, gr[2] if x < 34 else fl[1])  # shaded lower half

    # 4. Three Thick Round Green-Gold Bamboo Main Posts (親柱: left x=3..6, center x=22..25, right x=41..44)
    # Each topped with a crisp 4px 3/4 elliptical cut-bamboo node cap (y=4..7)!
    for px0 in (3, 22, 41):
        # Vertical round bamboo post shaft (y=7..27)
        for y in range(7, 28):
            if y == 27:
                c.hline(px0, px0 + 3, y, fl[0])
            elif y in (13, 20):
                # Protruding bamboo culm node ring
                c.set(px0, y, ms[5])
                c.set(px0 + 1, y, sw[5])
                c.set(px0 + 2, y, fl[4])
                c.set(px0 + 3, y, fl[1])
            else:
                c.set(px0, y, fl[2])      # left contour
                c.set(px0 + 1, y, fl[5])  # sunlit green bamboo highlight
                c.set(px0 + 2, y, lw[3])  # mid cylinder green
                c.set(px0 + 3, y, fl[0])  # shaded right contour

        # True 3/4 elliptical cut-bamboo top cap (4px tall y=4..7)
        c.hline(px0 + 1, px0 + 2, 4, fl[2])
        c.set(px0, 5, fl[3])
        c.set(px0 + 1, 5, sw[5])  # pale cut bamboo pith inner ring!
        c.set(px0 + 2, 5, sw[4])
        c.set(px0 + 3, 5, fl[1])
        c.set(px0, 6, fl[5])
        c.set(px0 + 1, 6, sw[5])
        c.set(px0 + 2, 6, ms[4])
        c.set(px0 + 3, 6, fl[1])
        c.hline(px0 + 1, px0 + 2, 7, fl[4])

    # 5. Crisp Black Palm-Twine Lattice Knots (男結び, kuro[0..2]) at every rail-pole & rail-post joint!
    for ry in rail_ys:
        # Knots on slender lattice poles
        for px in pole_xs:
            c.set(px, ry, kr[2])
            c.set(px + 1, ry, kr[0])
            c.set(px, ry + 1, kr[0])
            c.set(px + 1, ry + 1, kr[1])
            # Delicate 1px black twine whisker tail hanging down-right!
            c.set(px + 2, ry + 2, kr[0])
        # Wrapping twine bands around main bamboo posts
        for px0 in (3, 22, 41):
            c.hline(px0, px0 + 3, ry, kr[1])
            c.set(px0 + 1, ry, kr[2])
            c.hline(px0, px0 + 3, ry + 1, kr[0])

    c.save("jp-j07-bamboo-fence-yots")


# ==============================================================================
# 8. jp-j07-wood-gate-kabuki (64x48, 4x3, Class A)
# Traditional Japanese residential kabukimon timber garden gate topped with
# dark grey kawara ceramic tile gable roof, twin open slatted wooden doors.
# Center walkable, ZERO people!
# ==============================================================================
def gen_wood_gate_kabuki() -> None:
    c = Canvas(64, 48)
    ib = P["ibushi"]
    kw = P["kawara"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["stone"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Discontinuous ground shadows under flanking wing walls, main pillars & swung-open doors
    # (Keeping the central walkable entryway x=24..39 clean & unblocked — ZERO people!)
    c.fill_rect(3, 43, 24, 46, pv[0])
    c.hline(4, 23, 45, asph[0])
    c.fill_rect(39, 43, 60, 46, pv[0])
    c.hline(40, 59, 45, asph[0])

    # Low flat walkable granite threshold sill stone spanning between main gate posts (x=17..46, y=42..44)
    for x in range(17, 47):
        joint = (x in (26, 37))
        c.set(x, 42, st[3] if joint else st[5])
        c.set(x, 43, st[2] if joint else st[4])
        c.set(x, 44, st[1])
    # Central iron door-stop bolt socket on granite sill (x=31..32, y=43)
    c.hline(31, 32, 43, kr[1])

    # 2. Flanking Short Estate Wing Walls (袖壁 / sodekabe: left x=3..11, right x=52..60, y=20..44)
    for wx0, wx1 in ((3, 11), (52, 60)):
        # Mini dark kawara tile coping on wing wall (y=18..22)
        c.hline(wx0, wx1, 18, ib[1])
        for y in range(19, 22):
            for x in range(wx0, wx1 + 1):
                rib = (x % 2 == 0)
                c.set(x, y, kw[4] if (rib and y == 19) else (ib[3] if rib else ib[1]))
        c.hline(wx0, wx1, 22, dw[0])  # under-coping shadow

        # Upper crisp white shikkui plaster panel (y=23..32)
        for y in range(23, 33):
            for x in range(wx0 + 1, wx1):
                col = cw[3] if y == 23 else (wh[6] if x < 32 else wh[5])
                c.set(x, y, col)
        c.vline(wx0, 22, 40, dw[1])
        c.vline(wx1, 22, 40, dw[0])

        # Lower vertical cedar waist boards (腰板, y=33..39)
        c.hline(wx0 + 1, wx1 - 1, 33, cd[4])
        for y in range(34, 40):
            for x in range(wx0 + 1, wx1):
                c.set(x, y, wd[3] if (x % 2 == 0) else wd[2])

        # Cut-granite plinth base (y=40..44) + moss fleck
        c.hline(wx0, wx1, 40, st[5])
        for y in range(41, 44):
            for x in range(wx0, wx1 + 1):
                c.set(x, y, st[3] if (x != wx0 + 4) else st[1])
        c.hline(wx0, wx1, 44, st[0])
        c.set(wx0 + 2, 43, ms[3])

    # 3. Heavy Keyaki/Cedar Main Gate Pillars (本柱: left x=12..16, right x=47..51, y=16..44)
    for px0 in (12, 47):
        # Carved granite foundation plinth stone (礎石, y=41..44)
        c.hline(px0 - 1, px0 + 5, 41, st[5])
        c.fill_rect(px0 - 1, 42, px0 + 5, 43, st[3])
        c.set(px0, 42, st[5])
        c.set(px0 + 4, 43, st[1])
        c.hline(px0 - 1, px0 + 5, 44, st[0])

        # Thick square timber gate pillar (y=16..41)
        for y in range(16, 42):
            if y <= 17:
                # Deep roof eave cast shadow across top of pillar
                c.hline(px0, px0 + 4, y, dw[0])
            else:
                grain = ((y * 3 + px0) % 8 == 0)
                c.set(px0, y, dw[1])
                c.set(px0 + 1, y, cd[5] if not grain else cd[4])
                c.set(px0 + 2, y, cd[4] if not grain else wd[4])
                c.set(px0 + 3, y, wd[3])
                c.set(px0 + 4, y, dw[0])

        # Traditional black-iron pillar base collar金具 (根巻金具, y=38..40)
        c.fill_rect(px0, 38, px0 + 4, 40, kr[1])
        c.hline(px0 + 1, px0 + 2, 38, kr[3])
        c.hline(px0, px0 + 4, 40, kr[0])

    # 4. Massive Overhead Kabuki Lintel Tie-Beam (冠木, x=10..53, y=17..22)
    # Spanning straight through both main pillars with protruding end tenons & iron鋲 plates!
    c.hline(10, 53, 17, dw[0])          # deep eave shadow above beam
    c.hline(10, 53, 18, cd[5])          # sunlit upper wood chamfer of kabuki beam
    c.hline(10, 53, 19, cd[4])
    c.hline(10, 53, 20, wd[4])
    c.hline(10, 53, 21, wd[2])
    c.hline(10, 53, 22, dw[0])          # crisp bottom beam edge over open walkthrough!
    # Protruding beam end-grain caps at x=9..11 and x=52..54
    c.fill_rect(9, 18, 11, 21, wd[3])
    c.vline(9, 18, 21, cd[5])
    c.fill_rect(52, 18, 54, 21, wd[2])
    c.vline(54, 18, 21, dw[0])
    # Black iron stud plates (乳金具) at pillar-beam joints
    for jx in (13, 48):
        c.fill_rect(jx, 18, jx + 2, 21, kr[1])
        c.set(jx + 1, 19, kr[4])        # iron rivet glint

    # Open decorative timber transom lattice (欄間, y=23..24) directly under kabuki lintel,
    # leaving y=25..41 x=24..39 (16x17 px) completely open transparent walkthrough!
    c.hline(17, 46, 23, wd[3])
    c.hline(17, 46, 24, dw[1])

    # 5. Twin Open Slatted Wooden Gate Doors (両開き格子戸) Swung Open in 3/4 Depth!
    # Left open door leaf foreshortened at x=17..23, y=24..43;
    # Right open door leaf foreshortened at x=40..46, y=24..43.
    # Central 16px wide entryway (x=24..39, y=25..41) is 100% transparent open air — ZERO people!
    for side, dx0, dx1 in (("left", 17, 23), ("right", 40, 46)):
        # Door outer timber stiles & rails
        c.fill_rect(dx0, 24, dx1, 42, wd[3] if side == "left" else wd[2])
        c.hline(dx0, dx1, 24, cd[5])     # 1px 3/4 top edge of swung-open door leaf!
        c.vline(dx0, 24, 42, cd[4] if side == "left" else dw[1])
        c.vline(dx1, 24, 42, dw[0] if side == "right" else cd[5])
        c.hline(dx0, dx1, 42, dw[0])

        # Upper vertical cedar lattice bars (格子, y=26..34) with dark air slits between slats
        for sx in range(dx0 + 1, dx1):
            is_bar = ((sx - dx0) % 2 == 1)
            for y in range(26, 35):
                if is_bar:
                    c.set(sx, y, cd[5] if side == "left" else cd[4])
                else:
                    c.set(sx, y, TRANSPARENT if sx in (dx0 + 2, dx0 + 4) else dw[0])

        # Middle rail & solid lower cedar kick-panel (腰板, y=35..41)
        c.hline(dx0 + 1, dx1 - 1, 35, cd[5])
        for y in range(36, 42):
            for x in range(dx0 + 1, dx1):
                c.set(x, y, cd[4] if (x + y) % 3 != 0 else wd[3])

        # Black iron hinge straps anchoring doors to main pillars
        hy_x = dx0 if side == "left" else dx1 - 1
        for hy in (27, 38):
            c.hline(hy_x, hy_x + 1, hy, kr[1])

    # 6. Deep Class A 3/4 Kawara Ceramic Tile Roof (切妻本瓦屋根, x=2..61, y=2..16)
    # Strictly rectangular parallel 3/4 outer edges (zero 1-point trapezoid!)
    # Sculpted elevated roof ridge beam (大棟 / mune, x=4..59, y=2..5)
    c.hline(5, 58, 2, ib[0])
    c.hline(5, 58, 3, ib[5])            # sunlit top course of stacked ridge tiles
    for x in range(6, 58, 3):
        c.set(x, 3, ib[6])
    c.hline(5, 58, 4, wh[5])            # crisp white shikkui lime-mortar ridge bedding line!
    c.hline(5, 58, 5, ib[2])

    # Twin sculpted Onigawara demon-end ridge finials (鬼瓦) at left (x=2..5) & right (x=58..61)!
    for ox0, hi_left in ((2, True), (58, False)):
        c.fill_rect(ox0, 1, ox0 + 3, 5, ib[2])
        c.set(ox0 + 1, 1, ib[6] if hi_left else ib[5])
        c.set(ox0 + 2, 1, ib[4])
        c.set(ox0 + (1 if hi_left else 2), 2, ib[6])
        c.set(ox0, 5, ib[0])
        c.set(ox0 + 3, 5, ib[0])

    # 9px deep 3/4 sloped ceramic tile roof face (y=6..14, x=2..61) with vertical丸瓦/平瓦 ribs!
    for y in range(6, 15):
        for x in range(2, 62):
            if x in (2, 61):
                # Crisp gable verge bargeboard tile trim (袖瓦)
                c.set(x, y, ib[4] if x == 2 else ib[0])
                continue
            if x in (3, 60):
                c.set(x, y, ib[5] if x == 3 else ib[2])
                continue

            rib_phase = (x - 4) % 3
            course_line = (y in (8, 11, 13))
            sun_left = (x < 36)
            if rib_phase == 0:
                # Raised round marugawara convex tile rib
                if y == 6:
                    col = ib[6] if sun_left else ib[5]
                elif course_line:
                    col = kw[3]
                else:
                    col = kw[5] if sun_left else kw[4]
            elif rib_phase == 1:
                # Concave pan tile sunlit slope
                col = kw[2] if course_line else (kw[3] if sun_left else ib[3])
            else:
                # Shaded rib trough
                col = ib[1] if course_line else ib[2]
            c.set(x, y, col)

    # Scalloped round eave drip-tile row (軒丸瓦, y=15..16, x=2..61)
    for x in range(2, 62):
        if x in (2, 61):
            c.set(x, 15, ib[0])
            c.set(x, 16, dw[0])
        elif (x - 4) % 3 == 0:
            # Round embossed eave medallion tile!
            c.set(x, 15, ib[6] if x < 40 else ib[5])
            c.set(x, 16, ib[3])
        else:
            c.set(x, 15, ib[2])
            c.set(x, 16, dw[0])  # crisp scalloped shadow teeth along eave!

    # Subtle green garden moss accent on oldest northern roof tiles & corner stone
    for mx, my in ((8, 13), (9, 14), (53, 13)):
        c.set(mx, my, ms[2])
    for fx, fy, fcol in ((2, 43, fl[3]), (3, 44, ms[3]), (60, 43, fl[2]), (61, 44, ms[2])):
        c.set(fx, fy, fcol)

    c.save("jp-j07-wood-gate-kabuki")


# ==============================================================================
# 9. jp-j07-plaster-wall-kawa (48x48, 3x3, Class A)
# Traditional white shikkui plaster estate perimeter wall (tsuijibei) with
# stone plinth base, vertical timber accent boards and dark ceramic tile coping roof.
# ==============================================================================
def gen_plaster_wall_kawa() -> None:
    c = Canvas(48, 48)
    ib = P["ibushi"]
    kw = P["kawara"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["stone"]
    ms = P["moss"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow along base of estate wall (y=44..46, x=1..46)
    c.fill_rect(1, 44, 46, 46, pv[0])
    c.hline(2, 45, 45, asph[0])

    # 2. Chiseled Coursed Granite Ashlar Plinth Base (石垣基壇, x=1..46, y=37..44)
    # 1px protruding 3/4 granite ledge top at y=37
    c.hline(1, 46, 37, st[5])
    c.hline(2, 26, 37, st[6])
    c.set(1, 37, st[3])
    c.set(46, 37, st[1])

    # Two staggered courses of dressed granite blocks (y=38..40 and y=41..43, bottom rim y=44)
    for y in range(38, 44):
        upper_course = (y <= 40)
        joints = (11, 23, 35) if upper_course else (6, 17, 29, 40)
        for x in range(1, 47):
            if x == 1:
                col = st[2]
            elif x == 46:
                col = st[0]
            elif y == 40 and x not in joints:
                col = st[1]  # horizontal mortar joint between stone courses
            elif x in joints:
                col = st[1]  # vertical ashlar joint
            elif x - 1 in joints or (y in (38, 41) and x < 34):
                col = st[5] if (x < 28 and y == 38) else st[4]  # sunlit block top-left bevel
            else:
                col = st[3] if ((x * 5 + y * 3) % 7 != 0) else st[2]
            c.set(x, y, col)
    c.hline(1, 46, 44, st[0])

    # Velvety green moss tufts nestled in lower granite joints!
    for mx, my, mcol in (
        (5, 43, ms[3]), (6, 42, ms[4]), (6, 43, ms[2]),
        (17, 43, ms[3]), (18, 43, ms[2]),
        (29, 42, ms[3]), (29, 43, ms[2]), (30, 43, ms[4]),
        (40, 43, ms[2]),
    ):
        c.set(mx, my, mcol)

    # 3. Vertical Stained/Charred Cedar Waist Boards (腰板 / 焼き杉板, x=2..45, y=28..36)
    # Crisp protruding cedar rain-drip rail (水切り, y=28..29)
    c.hline(2, 45, 28, cd[5])
    c.hline(2, 45, 29, wd[3])
    c.set(2, 28, dw[1])
    c.set(45, 29, dw[0])

    for y in range(30, 37):
        for x in range(2, 46):
            if x == 2:
                col = dw[1]
            elif x == 45:
                col = dw[0]
            elif y == 30:
                col = dw[1]  # 1px shadow under rain-drip molding
            else:
                # Vertical cedar planks every 3px with subtle wood grain & copper nail row at y=33
                plank_mod = (x - 3) % 3
                if plank_mod == 2:
                    col = dw[1]  # vertical board seam groove
                elif y == 33 and plank_mod == 1:
                    col = cd[5]  # tiny brass/copper nail head glint!
                elif plank_mod == 0:
                    col = wd[4] if x < 30 else wd[3]
                else:
                    col = wd[3] if (x + y) % 4 != 0 else wd[2]
            c.set(x, y, col)

    # 4. Luminous White Shikkui Lime-Plaster Upper Wall (白漆喰壁, x=2..45, y=16..27)
    # Framed into 2 classic estate bays by dark cedar posts at x=2..3, x=23..24, x=44..45
    for y in range(16, 28):
        for x in range(2, 46):
            if x in (2, 3, 23, 24, 44, 45):
                # Structural vertical timber wall posts (柱)
                is_left_half = x in (2, 23, 44)
                if y <= 17:
                    col = dw[0]
                elif x == 2:
                    col = dw[1]
                elif x == 45:
                    col = dw[0]
                else:
                    col = wd[4] if is_left_half else wd[2]
                c.set(x, y, col)
            else:
                # Crisp white shikkui plaster with deep 2px roof-eave shadow at y=16..17
                # and traditional Jogisuji (定規筋: subtle horizontal noble estate plaster rulings!)
                if y == 16:
                    col = cw[1]
                elif y == 17:
                    col = cw[3]
                elif y in (20, 23, 26):
                    # Subtle horizontal shikkui relief groove line (定規筋, imperial/samurai tsuijibei mark!)
                    col = cw[4] if x < 34 else cw[3]
                elif y in (21, 24, 27):
                    col = wh[6]  # crisp 1px sunlit ridge below groove
                else:
                    col = wh[6] if (x < 32 and (x * 7 + y * 3) % 13 != 0) else wh[5]
                c.set(x, y, col)

    # Small traditional diamond-slatted estate vent / peep-window (武者窓) in left bay?
    # No, catalog says: "white shikkui plaster estate perimeter wall (tsuijibei) with stone plinth
    # base, vertical timber accent boards and dark ceramic tile coping roof" — keep the white shikkui
    # bays pure, iconic, and unmistakable, accented with black iron nail-cover plates on the posts!
    for px in (2, 23, 44):
        c.hline(px, px + 1, 21, kr[1])
        c.set(px, 21, kr[3])

    # 5. Deep Class A 3/4 Dark Kawara Ceramic Tile Coping Roof (瓦屋根, x=0..47, y=4..15)
    # 12px tall roof assembly: elevated ridge (y=4..6) + 7px 3/4 front tile slope (y=7..13) + round drip eave (y=14..15)
    # Elevated stacked ridge crest (棟, x=0..47, y=4..6)
    c.hline(1, 46, 4, ib[0])
    for x in range(1, 47):
        c.set(x, 5, ib[6] if (x % 3 == 0 and x < 34) else ib[5])
    c.hline(1, 46, 6, wh[5])  # crisp white plaster ridge mortar line!
    c.set(0, 5, ib[2])
    c.set(47, 5, ib[0])
    c.set(0, 6, ib[1])
    c.set(47, 6, ib[0])

    # 3/4 Front ceramic tile slope (y=7..13, x=0..47) with vertical丸瓦/平瓦 ribs every 3px
    for y in range(7, 14):
        course = (y in (9, 12))
        for x in range(0, 48):
            if x == 0:
                c.set(x, y, ib[3])
                continue
            if x == 47:
                c.set(x, y, ib[0])
                continue
            rib = (x - 1) % 3
            sun = (x < 32)
            if rib == 0:
                # Convex marugawara round tile ridge
                if y == 7:
                    col = ib[6] if sun else ib[5]
                elif course:
                    col = kw[3]
                else:
                    col = kw[5] if sun else kw[4]
            elif rib == 1:
                col = kw[2] if course else (kw[3] if sun else ib[3])
            else:
                col = ib[1] if course else ib[2]
            c.set(x, y, col)

    # Round embossed eave drip-tiles (軒丸瓦, y=14..15, x=0..47)
    for x in range(0, 48):
        if x in (0, 47):
            c.set(x, 14, ib[1] if x == 0 else ib[0])
            c.set(x, 15, dw[0])
        elif (x - 1) % 3 == 0:
            c.set(x, 14, ib[6] if x < 34 else ib[5])
            c.set(x, 15, ib[3])
        else:
            c.set(x, 14, ib[2])
            c.set(x, 15, ib[0])

    # Subtle weathered green moss fleck on a few roof tiles
    c.set(10, 12, ms[2])
    c.set(11, 13, ms[3])
    c.set(37, 13, ms[2])

    c.save("jp-j07-plaster-wall-kawa")


# ==============================================================================
# 10. jp-j07-stone-post-namepl (32x48, 2x3, Class A)
# Weathered granite residence gate pillar mounted with a wooden vertical family
# nameplate, warm wall lantern cap and dark metal mailbox slot.
# ==============================================================================
def gen_stone_post_namepl() -> None:
    c = Canvas(32, 48)
    st = P["stone"]
    cn = P["concrete"]
    kr = P["kuro"]
    stl = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    ik = P["ink"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Stepped ground contact shadow (y=42..46, x=5..28)
    c.shadow_oval(17.0, 44.0, 10.5, 2.4, asph[0], pv[0])

    # 2. Stepped Granite Plinth Base of Gate Pillar (x=6..25, y=38..44)
    c.hline(6, 25, 38, st[6])   # 1px 3/4 sunlit granite base ledge
    c.set(6, 38, st[3])
    c.set(25, 38, st[1])
    for y in range(39, 44):
        for x in range(6, 26):
            if x == 6:
                col = st[2]
            elif x == 25:
                col = st[0]
            elif x <= 8:
                col = st[5]
            elif x >= 23:
                col = st[2]
            else:
                # Speckled mikage-ishi granite grain
                speck = ((x * 7 + y * 11) % 9)
                col = cn[5] if speck == 0 else (st[3] if speck == 4 else st[4])
            c.set(x, y, col)
    c.hline(6, 25, 44, st[0])

    # Weathered green moss & dwarf mondo-grass tuft nestled at front-left stone foot (x=4..10, y=40..44)
    for fx, fy, fcol in (
        (5, 42, fl[4]), (6, 41, fl[5]), (6, 42, fl[3]), (7, 42, ms[4]),
        (7, 43, ms[3]), (8, 43, ms[2]), (5, 43, fl[2]), (4, 43, fl[1]),
        (23, 43, ms[2]), (24, 43, ms[1]),
    ):
        c.set(fx, fy, fcol)

    # 3. Main Square-Cut Granite Gate Pillar Shaft (御影石門柱, x=7..24, y=16..37)
    # Strictly vertical sides (x=7..24), horizontal dressed granite block courses at y=23, 31
    for y in range(16, 38):
        for x in range(7, 25):
            if x == 7:
                col = st[1]
            elif x == 24:
                col = st[0]
            elif y == 16:
                col = st[1]  # deep overhang shadow under granite coping cap!
            elif y == 17:
                col = st[2] if x >= 15 else st[3]
            elif y in (23, 31):
                col = st[2] if x < 22 else st[1]  # subtle horizontal dressed-stone course seam
            elif x in (8, 9):
                col = st[6] if ((y + x) % 5 != 0) else cn[5]  # sunlit left granite bevel
            elif x in (22, 23):
                col = st[2] if x == 22 else st[1]             # shaded right column bevel
            else:
                speck = ((x * 5 + y * 13) % 11)
                if speck == 0:
                    col = st[6]
                elif speck == 3:
                    col = st[3]
                elif speck == 7:
                    col = cn[4]
                else:
                    col = st[5] if x < 16 else st[4]
            c.set(x, y, col)

    # 4. Class A Deep 3/4 Overhanging Granite Coping Cap Slab (笠石, x=5..26, y=11..15, 5px tall!)
    c.hline(6, 25, 11, st[2])           # back top granite outline
    for y in range(12, 15):
        for x in range(5, 27):
            if x == 5:
                col = st[3]
            elif x == 26:
                col = st[0]
            else:
                # Warm golden lantern bounce light in center of granite top slab (x=11..20)!
                if 11 <= x <= 20 and y in (12, 13):
                    col = cr[5] if (13 <= x <= 18) else st[6]
                else:
                    col = st[6] if x < 17 else st[5]
            c.set(x, y, col)
    c.hline(5, 26, 15, st[4])           # crisp 1px front lip of granite cap slab
    c.hline(6, 18, 15, st[6])           # sunlit left-front lip highlight
    c.set(26, 15, st[0])

    # 5. Warm Glowing Japanese Gatehouse Lantern Cap (門灯, x=9..22, y=1..12)
    # Bronze pedestal flange anchored centered on the 3/4 granite cap (x=11..20, y=11..12)
    c.hline(11, 20, 12, kr[0])
    c.hline(11, 20, 11, kr[2])
    c.hline(12, 17, 11, kr[4])

    # Warm glowing amber-cream shoji-glass firebox (x=11..20, y=6..10) with iron mullions!
    for y in range(6, 11):
        for x in range(11, 21):
            if x in (11, 20):
                col = kr[1] if x == 11 else kr[0]
            elif x in (15, 16) and y == 8:
                col = yl[5]  # bright warm bulb core!
            elif x == 15:
                col = kr[2]  # slender central vertical lattice bar
            elif y == 6:
                col = og[3]  # warm eave glow under lantern roof
            elif y in (7, 8):
                col = cr[6] if x in (13, 14, 17) else yl[5]
            else:
                col = yl[4] if x < 18 else og[4]
            c.set(x, y, col)

    # Miniature dark-bronze hipped pagoda lantern roof (x=9..22, y=1..5)
    c.hline(15, 16, 1, kr[4])           # tiny bronze finial knob (宝珠)
    c.hline(13, 18, 2, kr[3])
    c.set(14, 2, kr[5])
    c.hline(11, 20, 3, kr[3])
    c.hline(12, 16, 3, kr[5])           # sunlit bronze roof slope
    c.hline(9, 22, 4, kr[2])
    c.hline(10, 16, 4, kr[4])
    c.hline(9, 22, 5, kr[0])            # crisp overhanging lantern eave rim

    # 6. Vertical Hinoki Cypress Family Nameplate (表札 / hyosatsu, x=9..13, y=18..28)
    # Cast 1px right/bottom drop shadow on granite face
    c.vline(14, 19, 29, st[1])
    c.hline(10, 14, 29, st[1])
    # Warm pale hinoki wood vertical plaque (5x11 px)
    c.fill_rect(9, 18, 13, 28, cd[6])
    c.hline(9, 13, 18, cr[6])           # 1px sunlit top wood thickness
    c.vline(9, 18, 28, cr[5])           # sunlit left wood edge
    c.vline(13, 19, 28, cd[3])          # shaded right wood edge
    c.hline(9, 13, 28, wd[2])           # bottom wood edge
    # Crisp vertical Japanese ink calligraphy surname strokes (4 distinct kanji-like marks!)
    for ky in (20, 22, 24, 26):
        c.set(11, ky, ik[0])
    c.set(10, 20, ik[1])
    c.set(12, 22, ik[1])
    c.set(10, 25, ik[1])

    # 7. Built-in Dark Bronze/Steel Residence Mailbox (郵便受け, x=15..22, y=21..30)
    # Cast 1px shadow onto granite
    c.hline(16, 22, 31, st[1])
    # Protruding 2px 3/4 dark-metal rain hood top on mailbox (y=21..22)
    c.hline(15, 22, 21, kr[5])
    c.set(22, 21, kr[2])
    c.hline(15, 22, 22, kr[3])
    # Dark brushed-metal mailbox faceplate (x=15..22, y=23..30)
    for y in range(23, 31):
        for x in range(15, 23):
            if x == 15:
                col = kr[4]
            elif x == 22 or y == 30:
                col = kr[0]
            else:
                col = kr[2] if x < 20 else kr[1]
            c.set(x, y, col)
    # Gleaming brushed-steel horizontal mail drop flap & dark slot (x=16..21, y=23..24)
    c.hline(16, 21, 23, stl[5])
    c.set(17, 23, stl[6])
    c.hline(16, 21, 24, kr[0])          # recessed dark mail slot!
    # Iconic tiny red Japanese postal T-bar mark (〒) & brass lock dot on lower door (y=26..28)
    c.hline(17, 19, 26, rd[4])
    c.set(18, 27, rd[4])
    c.set(18, 28, rd[3])
    c.set(20, 27, yl[4])                # tiny brass keyhole dot!

    c.save("jp-j07-stone-post-namepl")


# ==============================================================================
# QA 4x Contact Sheet Builder (matching j07_b06 convention)
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-garden-pine-niwaki", 3, 4, "A"),
    ("jp-j07-red-maple-garden", 3, 4, "A"),
    ("jp-j07-bamboo-grove-clump", 3, 4, "A"),
    ("jp-j07-azalea-bush-pink", 3, 2, "B"),
    ("jp-j07-hydrangea-corner", 2, 2, "B"),
    ("jp-j07-bamboo-fence-kenn", 3, 2, "B"),
    ("jp-j07-bamboo-fence-yots", 3, 2, "B"),
    ("jp-j07-wood-gate-kabuki", 4, 3, "A"),
    ("jp-j07-plaster-wall-kawa", 3, 3, "A"),
    ("jp-j07-stone-post-namepl", 2, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 344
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
        "J07 Tatami, Kominka & Garden - Batch j07_b07 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (268 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j07-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_garden_pine_niwaki()
    gen_red_maple_garden()
    gen_bamboo_grove_clump()
    gen_azalea_bush_pink()
    gen_hydrangea_corner()
    gen_bamboo_fence_kenn()
    gen_bamboo_fence_yots()
    gen_wood_gate_kabuki()
    gen_plaster_wall_kawa()
    gen_stone_post_namepl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
