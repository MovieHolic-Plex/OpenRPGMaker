#!/usr/bin/env python3
"""
J04 (j04_matsuri_yatai) — Batch j04_b09
오봉(お盆)·괴담·밤축제 신비 바리에이션 10종 (Pure 1-Pass object-gen-v2, fable-city.json locked)

Exact 10 Sprites:
 1. jp-j04-obon-mukae-fire     (32x32, 2x2, Class C)
 2. jp-j04-fox-wedding-lantern (32x48, 2x3, Class C)
 3. jp-j04-yokai-yatai-eerie   (64x48, 4x3, Class A)
 4. jp-j04-abandoned-yatai     (64x48, 4x3, Class A)
 5. jp-j04-lantern-burnt-out   (48x32, 3x2, Class C)
 6. jp-j04-kimo-dameshi-sign   (32x32, 2x2, Class C)
 7. jp-j04-ghost-booth-tent    (64x48, 4x3, Class A)
 8. jp-j04-tanabata-arch-lg    (48x64, 3x4, Class C)
 9. jp-j04-bonfire-beach-fest  (48x32, 3x2, Class C)
10. jp-j04-wish-lantern-sky    (48x32, 3x2, Class A)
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW_PAL = json.load(_f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never exist in allowed palette"


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None or col[3] == 0:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                rgb = (col[0], col[1], col[2])
                if rgb not in ALLOWED_RGB:
                    raise ValueError(f"Palette violation RGB {rgb} at ({x},{y})")
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Paint ground shadow only on currently transparent pixels."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.set(x, y, col)

    def verify(self) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation {(r,g,b)} at ({x},{y})"


# ---------------------------------------------------------------------------
# 1. jp-j04-obon-mukae-fire (32x32, 2x2, Class C)
#    Earthen horoku dish burning welcoming hemp sticks beside cucumber horse
#    & eggplant cow (shoryoma) on a woven makomo rush mat.
# ---------------------------------------------------------------------------
def build_obon_mukae_fire() -> Image.Image:
    c = Canvas(32, 32)
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    flag = PAL["flagstone"]
    brick = PAL["brick"]
    soil = PAL["soil"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    ink = PAL["ink"]
    navy = PAL["navy"]
    pink = PAL["pink"]
    cool = PAL["coolwhite"]

    # Ground contact shadows (bottom-right)
    c.ellipse(10.5, 27.0, 8.2, 3.3, kuro[0])
    c.rect(18, 15, 30, 29, kuro[0])

    # Woven makomo rush mat on right (x:17..29, y:13..27) with 3/4 thickness
    c.rect(17, 13, 29, 26, straw[2])
    c.hline(17, 29, 13, straw[4])  # top sun-lit edge
    c.vline(17, 13, 26, straw[3])
    c.vline(29, 13, 26, straw[1])
    c.hline(17, 29, 27, straw[0])  # 1px front thickness edge
    for y in range(14, 26):
        for x in range(18, 29):
            if (x + y) % 2 == 0:
                c.set(x, y, straw[3] if y < 20 else straw[2])
            elif (x * 3 + y) % 5 == 0:
                c.set(x, y, straw[1])
    # Red/indigo decorative border thread along mat sides
    for y in range(14, 26, 2):
        c.set(18, y, red[2])
        c.set(28, y, red[1])

    # --- Cucumber Horse (精霊馬 kyuri-uma) at upper-right (x:19..28, y:9..18) ---
    # Mat shadow under horse
    c.hline(20, 27, 18, straw[0])
    c.hline(21, 28, 17, straw[1])
    # Back legs (higher, darker hemp sticks)
    c.vline(21, 14, 16, straw[2])
    c.vline(26, 14, 16, straw[2])
    # Front legs (lower, brighter hemp sticks)
    c.vline(20, 15, 18, straw[4])
    c.vline(27, 15, 18, straw[4])
    # Curved vivid green cucumber body (head left-up, tail right-up)
    c.hline(20, 27, 12, green[3])
    c.hline(19, 27, 13, green[2])
    c.hline(20, 27, 14, foliage[2])
    # 3/4 top highlight & bumpy cucumber ridges
    c.hline(21, 26, 11, green[4])
    c.set(19, 11, green[4])  # upturned horse snout
    c.set(18, 11, foliage[3])
    c.set(19, 12, green[3])
    c.set(28, 11, green[3])  # upturned tail tip
    c.set(28, 10, straw[4])  # cornsilk tail tuft
    c.set(22, 11, green[5])
    c.set(25, 11, green[5])
    c.set(19, 10, straw[5])  # tiny bamboo ear pin

    # --- Eggplant Cow (精霊牛 nasu-ushi) at lower-right (x:19..28, y:19..27) ---
    c.hline(20, 27, 26, straw[0])
    # Back legs
    c.vline(21, 23, 25, straw[2])
    c.vline(26, 23, 25, straw[2])
    # Front legs
    c.vline(20, 24, 27, straw[4])
    c.vline(27, 24, 27, straw[4])
    # Plump glossy deep-aubergine body
    c.ellipse(23.5, 21.8, 4.2, 2.3, ink[1])
    c.hline(20, 26, 20, navy[1])
    c.hline(20, 27, 21, ink[2])
    c.hline(20, 27, 22, ink[1])
    c.hline(21, 26, 23, ink[0])
    # Glossy purple sheen & specular highlight
    c.hline(22, 25, 20, pink[1])
    c.set(23, 20, cool[4])
    c.set(24, 21, pink[2])
    # Green eggplant calyx cap & tiny stem horns on left head
    c.vline(19, 20, 22, foliage[3])
    c.set(20, 20, foliage[4])
    c.set(20, 22, foliage[2])
    c.set(18, 20, straw[4])  # horn stick
    c.set(18, 21, foliage[2])

    # --- Flat stone base slab under horoku fire dish (left, x:2..17, y:18..29) ---
    c.ellipse(9.5, 24.5, 7.6, 4.0, flag[1])
    c.ellipse(9.5, 23.5, 7.4, 3.6, flag[3])
    c.hline(4, 14, 21, flag[4])
    c.hline(5, 14, 27, flag[0])

    # --- Earthen Horoku Dish (焙烙, x:3..16, y:15..26) with >=5px 3/4 elliptical basin ---
    # Dish outer lower wall / front vertical curve
    c.ellipse(9.5, 22.2, 6.6, 3.6, brick[1])
    c.ellipse(9.5, 21.6, 6.6, 3.4, soil[2])
    c.hline(4, 15, 24, brick[0])
    # Dish 3/4 elliptical top rim
    c.ellipse(9.5, 19.8, 6.6, 3.2, soil[4])
    c.ellipse(9.5, 19.8, 5.6, 2.4, kuro[1])  # dark ash hollow inside (>=5px tall!)
    # Rim sun/fire highlight
    c.hline(6, 13, 17, cream[3])
    c.hline(5, 14, 22, soil[5])
    c.hline(6, 13, 23, brick[3])

    # Glowing char & ember bed inside basin
    c.ellipse(9.5, 20.0, 4.2, 1.6, kuro[0])
    for ex, ey, ecol in [
        (7, 20, red[3]), (8, 20, orange[3]), (9, 21, orange[4]),
        (10, 20, yellow[4]), (11, 20, red[4]), (12, 19, orange[3]),
        (8, 19, red[2]), (11, 21, red[3]),
    ]:
        c.set(ex, ey, ecol)

    # Crisscrossed welcoming hemp sticks (おがら ogara) in the dish
    c.line(5, 21, 13, 18, straw[4])
    c.line(6, 18, 14, 21, straw[3])
    c.line(7, 21, 12, 17, cream[4])
    c.set(9, 19, orange[4])
    c.set(10, 19, yellow[5])

    # Warm rising welcoming flame (迎え火 mukae-bi, y:9..19)
    flame_pixels = [
        # outer red/deep-orange tongues
        (8, 18, red[3]), (11, 18, red[3]), (7, 17, red[4]), (12, 17, red[3]),
        (7, 16, orange[3]), (12, 16, red[4]), (8, 15, orange[3]), (11, 15, orange[3]),
        (8, 14, orange[3]), (11, 13, red[4]), (9, 12, orange[3]), (10, 11, orange[3]),
        (9, 10, red[4]),
        # mid bright orange
        (8, 17, orange[4]), (11, 17, orange[4]), (8, 16, orange[4]), (11, 16, orange[4]),
        (9, 15, orange[5]), (10, 15, orange[4]), (9, 14, orange[5]), (10, 14, orange[4]),
        (9, 13, orange[4]), (10, 12, orange[4]),
        # inner golden-yellow & cream core
        (9, 18, yellow[5]), (10, 18, yellow[4]),
        (9, 17, cream[6]), (10, 17, yellow[5]),
        (9, 16, cream[6]), (10, 16, yellow[5]),
        (9, 15, yellow[5]), (10, 14, yellow[4]),
    ]
    for fx, fy, fcol in flame_pixels:
        c.set(fx, fy, fcol)

    # Gentle spirit-smoke wisps & tiny ember spark drifting upward (y:2..9)
    c.set(12, 11, yellow[4])  # tiny spark
    c.set(7, 10, orange[4])
    for sx, sy, scol in [
        (10, 8, cool[2]), (10, 7, cool[3]), (11, 6, cool[2]),
        (11, 5, cool[3]), (10, 4, cool[1]), (9, 3, cool[2]), (10, 2, cool[1]),
    ]:
        c.set(sx, sy, scol)

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 2. jp-j04-fox-wedding-lantern (32x48, 2x3, Class C)
#    Mystical kitsune-no-yomeiri tall bamboo stand bearing eerie pale-cyan
#    glowing paper lanterns and a vermilion-and-white fox mask crest.
# ---------------------------------------------------------------------------
def build_fox_wedding_lantern() -> Image.Image:
    c = Canvas(32, 48)
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    midori = PAL["midori"]
    moss = PAL["moss"]
    red = PAL["red"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    yellow = PAL["yellow"]

    # Bottom-right ground contact shadow
    c.ellipse(17.0, 44.0, 9.5, 2.8, kuro[0])

    # Crossed wooden base + heavy carved stone weight block (3/4 top >=4px + front)
    # Back foot (higher, darker)
    c.rect(9, 39, 22, 40, darkwood[1])
    c.hline(9, 22, 39, darkwood[3])
    # Stone collar block (x:11..20, y:37..44): 4px 3/4 top (37..40) + 1px bevel (41) + front (42..44)
    c.rect(11, 37, 20, 40, stone[3])
    c.hline(11, 20, 37, stone[4])
    c.vline(11, 37, 44, stone[2])
    c.vline(20, 37, 44, stone[1])
    c.hline(12, 19, 41, stone[5])
    c.rect(12, 42, 19, 44, stone[2])
    c.hline(11, 20, 44, stone[0])
    # Moss patches on stone base
    c.set(12, 38, moss[2])
    c.set(13, 38, moss[3])
    c.set(18, 43, moss[1])
    # Front wooden stabilizer foot (lower, brighter)
    c.rect(8, 43, 23, 45, darkwood[2])
    c.hline(8, 23, 43, wood[4])
    c.hline(8, 23, 45, darkwood[0])

    # Tall weathered bamboo center pole (x:14..17, y:6..39)
    for y in range(6, 40):
        c.set(14, y, midori[2])
        c.set(15, y, midori[5])  # cylindrical highlight
        c.set(16, y, midori[3])
        c.set(17, y, midori[1])
        if y in (12, 19, 26, 33):  # bamboo node rings
            c.hline(14, 17, y, midori[6])
            c.hline(14, 17, y + 1, midori[1])

    # Sacred shimenawa red rope & white zigzag shide talismans around mid-pole (y:31..36)
    c.hline(13, 18, 31, red[3])
    c.hline(14, 17, 32, red[2])
    # Left & right white shide lightning strips
    for dx, sx in [(-1, 12), (1, 19)]:
        c.set(sx, 32, white[6])
        c.set(sx + dx, 33, white[5])
        c.set(sx, 34, white[6])
        c.set(sx + dx, 35, white[4])

    # Curved bamboo top crossbar (x:3..28, y:8..11)
    for x in range(3, 29):
        arch_y = 8 if 8 <= x <= 23 else (9 if 5 <= x <= 26 else 10)
        c.set(x, arch_y, midori[5])
        c.set(x, arch_y + 1, midori[3])
        c.set(x, arch_y + 2, midori[1])
    # Red braided cord lashing at joints
    for lx in (6, 7, 14, 15, 16, 17, 24, 25):
        c.vline(lx, 8, 10, red[3])
        c.set(lx, 8, red[4])

    # --- Red & White Kitsune Mask Crest Plaque at apex (x:11..20, y:1..9) ---
    # Dark wood backing diamond/shield
    c.rect(12, 2, 19, 8, darkwood[1])
    c.hline(13, 18, 1, red[3])
    # Pointed fox ears (left x:11..13, right x:18..20)
    c.set(11, 1, red[3])
    c.set(11, 2, white[6])
    c.set(12, 2, red[4])
    c.set(12, 3, white[6])
    c.set(20, 1, red[3])
    c.set(20, 2, white[5])
    c.set(19, 2, red[3])
    c.set(19, 3, white[5])
    # White fox face tapering down to snout at (15..16, 8)
    c.rect(13, 3, 18, 6, white[6])
    c.rect(14, 7, 17, 7, white[5])
    c.hline(15, 16, 8, white[6])
    c.set(15, 8, kuro[1])  # tiny black fox nose tip
    # Slanted red kitsune eyes & forehead flame mark
    c.hline(15, 16, 3, red[3])
    c.set(13, 5, red[3])
    c.set(14, 5, kuro[0])
    c.set(18, 5, red[3])
    c.set(17, 5, kuro[0])
    c.set(13, 6, red[4])  # cheek whisker mark
    c.set(18, 6, red[4])

    # Helper to draw a mystical pale-cyan glowing spirit lantern (chochin)
    def draw_spirit_lantern(cx: int, top_y: int, h_body: int) -> None:
        # Hanging cord
        c.vline(cx, top_y - 3, top_y, kuro[2])
        # 3/4 elliptical black-lacquer top cap (3px tall)
        c.hline(cx - 2, cx + 2, top_y, kuro[3])
        c.hline(cx - 3, cx + 3, top_y + 1, kuro[1])
        c.hline(cx - 2, cx + 2, top_y + 2, kuro[0])
        # Glowing pale-cyan paper belly
        by0 = top_y + 3
        by1 = by0 + h_body - 1
        mid_y = (by0 + by1) / 2.0
        for y in range(by0, by1 + 1):
            t = abs(y - mid_y) / max(h_body / 2.0, 1.0)
            rx = 4 if t < 0.65 else 3
            for x in range(cx - rx, cx + rx + 1):
                dist = math.hypot((x - (cx - 0.5)) / 4.2, (y - mid_y) / (h_body / 2.0))
                if dist < 0.38:
                    col = cool[5]
                elif dist < 0.65:
                    col = glass[6]
                elif dist < 0.85:
                    col = teal[5]
                else:
                    col = teal[3] if x < cx else teal[2]
                # Subtle horizontal bamboo rib line every 3px
                if (y - by0) % 3 == 1 and abs(x - cx) >= 2:
                    col = teal[2] if x > cx else teal[3]
                c.set(x, y, col)
        # Tiny vermilion fox-fire swirl painted on lantern center
        c.set(cx, int(mid_y), red[4])
        c.set(cx - 1, int(mid_y) + 1, red[3])
        c.set(cx + 1, int(mid_y) - 1, red[3])
        # Bottom lacquer ring + red silk tassel
        c.hline(cx - 2, cx + 2, by1 + 1, kuro[1])
        c.hline(cx - 1, cx + 1, by1 + 2, kuro[0])
        c.vline(cx, by1 + 3, by1 + 5, red[3])
        c.set(cx, by1 + 4, red[4])

    # Left higher lantern (cx=7, top_y=13) & Right lower lantern (cx=24, top_y=17)
    draw_spirit_lantern(7, 13, 10)
    draw_spirit_lantern(24, 17, 10)

    # Floating eerie cyan kitsunebi spirit-fire wisps around the stand
    for wx, wy in [(3, 29), (28, 13), (23, 36)]:
        c.set(wx, wy, cool[5])
        c.set(wx, wy - 1, teal[5])
        c.set(wx + 1, wy, teal[4])
        c.set(wx, wy - 2, teal[3])

    # Cyan bounce light on bamboo pole & stone base
    for y in range(16, 26):
        c.set(14, y, teal[3])
    for y in range(20, 30):
        c.set(17, y, teal[2])
    c.set(12, 37, teal[3])
    c.set(19, 37, teal[2])

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 3. jp-j04-yokai-yatai-eerie (64x48, 4x3, Class A)
#    Spirited-Away style supernatural night-market wooden stall draped in
#    deep indigo curtains glowing eerie teal-and-amber spirit lanterns with
#    mysterious folklore masks and glowing spirit orbs.
# ---------------------------------------------------------------------------
def build_yokai_yatai_eerie() -> Image.Image:
    c = Canvas(64, 48)
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    cool = PAL["coolwhite"]
    white = PAL["white"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    midori = PAL["midori"]
    maple = PAL["maple"]
    pink = PAL["pink"]

    # Ground contact shadow (strictly orthogonal bottom-right)
    c.rect(5, 44, 61, 46, kuro[0])
    c.rect(59, 31, 61, 45, kuro[0])

    # --- Class A Shingled Wooden Yatai Roof (x:3..59, y:2..14) ---
    # 9px parallel rectangular 3/4 roof top face (y:2..10), NO trapezoid!
    c.rect(3, 2, 59, 10, darkwood[2])
    c.hline(3, 59, 2, wood[4])  # top ridge beam highlight
    c.hline(3, 59, 3, wood[3])
    # Shingle vertical courses & mossy night patina
    for y in range(4, 11):
        base = darkwood[3] if y < 7 else darkwood[2]
        for x in range(4, 59):
            col = base
            if (x + (y // 3) * 3) % 6 == 0:
                col = darkwood[1]
            elif (x + y) % 11 == 0 and y < 8:
                col = midori[1]  # night moss patina
            elif y in (6, 9) and x % 6 != 0:
                col = wood[2]
            c.set(x, y, col)
    # Left & right vertical roof bargeboards
    c.vline(3, 2, 12, darkwood[1])
    c.vline(4, 3, 11, wood[3])
    c.vline(59, 2, 12, darkwood[0])
    c.vline(58, 3, 11, darkwood[2])
    # 2px front roof fascia edge (y:11..12) + gold spirit studs + 2px eave shadow (y:13..14)
    c.hline(3, 59, 11, cedar[4])
    c.hline(3, 59, 12, wood[3])
    for sx in range(7, 57, 8):
        c.set(sx, 11, yellow[4])
    c.hline(4, 58, 13, darkwood[0])
    c.hline(5, 57, 14, ink[0])

    # --- Stall Posts & Deep Mysterious Shadowed Interior (x:5..57, y:14..28) ---
    c.rect(6, 14, 56, 28, ink[0])
    # Back inner shelf wall (NO people!)
    c.hline(9, 53, 20, darkwood[2])
    c.hline(9, 53, 21, darkwood[0])
    c.hline(9, 53, 26, darkwood[2])

    # Wooden front corner posts (strictly vertical)
    for px0, hi, mid, sh in [(5, wood[3], wood[2], darkwood[1]), (55, wood[2], darkwood[2], darkwood[0])]:
        c.vline(px0, 13, 44, hi)
        c.vline(px0 + 1, 13, 44, mid)
        c.vline(px0 + 2, 13, 44, sh)

    # --- Mysterious Masks & Spirit Wares inside back shelf (y:16..27) ---
    # 1) White Kitsune mask (x:13..17, y:21..25)
    c.rect(14, 22, 16, 24, white[5])
    c.set(13, 21, red[3])
    c.set(17, 21, red[3])
    c.set(14, 23, kuro[0])
    c.set(16, 23, kuro[0])
    c.set(15, 25, white[4])
    # 2) Red Horned Oni / Tengu mask (x:22..26, y:21..25)
    c.rect(23, 22, 25, 25, red[3])
    c.set(22, 21, cream[4])  # left horn
    c.set(26, 21, cream[4])  # right horn
    c.set(23, 23, yellow[4])  # glowing eyes
    c.set(25, 23, yellow[4])
    c.set(24, 24, red[4])
    # 3) Pale No-Face / Spirit mask (x:37..41, y:21..25)
    c.rect(38, 21, 40, 25, cool[4])
    c.set(38, 22, ink[1])
    c.set(40, 22, ink[1])
    c.set(38, 24, pink[2])
    c.set(40, 24, pink[2])
    c.set(39, 24, ink[0])
    # 4) Glowing spirit-orb apothecary jars on right shelf (x:45..51, y:21..25)
    for jx, core, rim in [(46, glass[6], teal[3]), (50, yellow[5], orange[3])]:
        c.rect(jx, 22, jx + 2, 25, rim)
        c.set(jx + 1, 23, core)
        c.set(jx + 1, 24, core)
        c.hline(jx, jx + 2, 21, darkwood[4])

    # --- Deep Indigo Noren Curtains draped under eaves (x:8..54, y:14..21) ---
    # 4 split panels with gold mystic spirit-eye / cloud crests
    panels = [(9, 18), (20, 29), (33, 42), (44, 53)]
    for p0, p1 in panels:
        for y in range(14, 21):
            for x in range(p0, p1 + 1):
                col = navy[2] if y < 18 else navy[3]
                if x in (p0, p1):
                    col = navy[1]
                elif y == 20:
                    col = blue[3]
                c.set(x, y, col)
        # Golden mystic eye / crescent emblem on each noren panel
        mc = (p0 + p1) // 2
        c.hline(mc - 2, mc + 2, 17, yellow[3])
        c.set(mc, 16, yellow[4])
        c.set(mc, 18, yellow[4])
        c.set(mc, 17, teal[5] if p0 < 30 else orange[4])

    # --- Hanging Eerie Teal & Amber Spirit Lanterns flanking the stall ---
    def hang_orb_lantern(cx: int, ty: int, is_teal: bool) -> None:
        c.vline(cx, ty - 2, ty, darkwood[2])
        c.hline(cx - 2, cx + 2, ty, kuro[1])
        for dy in range(1, 7):
            rx = 3 if 2 <= dy <= 5 else 2
            for dx in range(-rx, rx + 1):
                d = abs(dx) + abs(dy - 3.5) * 0.7
                if is_teal:
                    col = cool[5] if d < 1.3 else (glass[6] if d < 2.2 else (teal[4] if dx <= 0 else teal[2]))
                else:
                    col = cream[6] if d < 1.3 else (yellow[5] if d < 2.2 else (orange[4] if dx <= 0 else orange[2]))
                c.set(cx + dx, ty + dy, col)
        c.hline(cx - 1, cx + 1, ty + 7, kuro[1])
        c.vline(cx, ty + 8, ty + 9, red[3] if not is_teal else teal[4])

    # Outer eaves lanterns: Left = eerie teal, Center-left = amber mini, Center-right = teal mini, Right = warm amber
    hang_orb_lantern(3, 15, True)
    hang_orb_lantern(60, 15, False)
    # Center spirit orb suspended in gap
    c.vline(31, 14, 16, darkwood[2])
    c.rect(30, 17, 32, 19, teal[4])
    c.set(31, 18, cool[5])

    # --- Class A Counter (x:4..58, y:28..44) ---
    # 6px parallel rectangular 3/4 counter top (y:28..33)
    c.rect(5, 28, 57, 33, wood[3])
    c.hline(5, 57, 28, wood[2])
    for y in range(29, 34):
        for x in range(6, 57):
            if (x + y * 5) % 13 == 0:
                c.set(x, y, wood[2])
            elif y == 33:
                c.set(x, y, cedar[4])
    # Teal & amber lantern light pools on counter top
    c.rect(7, 29, 13, 32, teal[2])
    c.rect(49, 29, 55, 32, wood[4])

    # Mystical Wares on Counter Top (y:25..32):
    # Left: Glowing cyan spirit-orb glass vessel (x:10..14, y:26..31)
    c.rect(10, 27, 14, 31, teal[3])
    c.rect(11, 28, 13, 30, glass[6])
    c.set(12, 29, cool[5])
    c.hline(11, 13, 26, darkwood[3])
    # Center-left: Bronze incense burner with teal smoke wisp (x:21..25, y:27..31)
    c.rect(21, 29, 25, 31, yellow[2])
    c.hline(21, 25, 28, yellow[4])
    c.set(23, 27, teal[4])
    c.set(22, 26, teal[5])
    c.set(23, 25, cool[4])
    # Center-right: Lacquer tray of glowing golden spirit-dumplings (x:34..42, y:29..32)
    c.rect(34, 30, 42, 32, maple[2])
    c.hline(34, 42, 29, red[3])
    for dx in (36, 38, 40):
        c.set(dx, 29, yellow[5])
        c.set(dx, 30, orange[4])
    # Right: Stacked mystic scrolls & red talisman box (x:46..52, y:28..31)
    c.rect(46, 28, 51, 31, maple[3])
    c.hline(46, 51, 28, red[4])
    c.hline(47, 50, 29, cream[5])

    # 1px bright front counter lip (y:34) + 1px under-lip shadow (y:35)
    c.hline(4, 58, 34, cedar[5])
    c.hline(4, 58, 35, darkwood[0])

    # Vertical Front Counter Apron (y:36..44): indigo drapery + wooden frame + golden talisman ofuda
    c.rect(5, 36, 57, 44, darkwood[2])
    c.rect(8, 36, 54, 43, navy[1])
    for x in range(8, 55):
        if x % 6 == 0:
            c.vline(x, 36, 43, navy[0])
        elif x % 6 == 3:
            c.vline(x, 36, 42, navy[2])
    # Decorative crimson wave trim & hanging white/gold ofuda paper talismans
    c.hline(8, 54, 37, maple[3])
    for ox in (14, 24, 38, 48):
        c.rect(ox, 37, ox + 1, 41, cream[5])
        c.set(ox, 38, red[3])
        c.set(ox + 1, 40, red[3])
    c.hline(5, 57, 44, darkwood[0])

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 4. jp-j04-abandoned-yatai (64x48, 4x3, Class A)
#    Melancholic forgotten rusted wooden festival stall with tattered faded
#    red awning, cracked counter planks, tipped can, and overgrown weeds.
# ---------------------------------------------------------------------------
def build_abandoned_yatai() -> Image.Image:
    c = Canvas(64, 48)
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    flag = PAL["flagstone"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    soil = PAL["soil"]
    brick = PAL["brick"]
    aka = PAL["aka"]
    kinari = PAL["kinari"]
    steel = PAL["steel"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]

    # Ground shadow
    c.rect(6, 44, 60, 46, kuro[0])
    c.rect(58, 32, 60, 45, kuro[0])

    # --- Class A Tattered Faded Striped Awning Roof (x:4..58, y:3..16) ---
    # 9px parallel rectangular 3/4 top face (y:3..11) — sun-bleached & patched
    for y in range(3, 12):
        for x in range(4, 59):
            stripe = ((x - 4) // 5) % 2
            if stripe == 0:
                # Faded dusty red stripe
                col = aka[3] if y < 7 else aka[2]
                if (x * 7 + y * 3) % 11 == 0:
                    col = brick[2]
            else:
                # Stained greyed-cream stripe
                col = kinari[2] if y < 7 else stone[3]
                if (x * 5 + y) % 9 == 0:
                    col = stone[2]
            c.set(x, y, col)
    # Top ridge weathered timber bar
    c.hline(4, 58, 3, stone[2])
    c.hline(4, 58, 4, wood[2])

    # Torn hole in upper-right awning (x:38..46, y:5..10) exposing dark rafters!
    c.rect(39, 5, 45, 9, darkwood[0])
    c.vline(41, 5, 9, wood[2])  # exposed wooden rafter
    c.vline(44, 5, 9, wood[1])
    c.hline(38, 46, 5, stone[1])
    c.set(38, 7, kinari[1])
    c.set(46, 8, aka[1])

    # Dirty patch & moss clump on left awning slope
    c.rect(13, 6, 18, 9, flag[2])
    c.hline(13, 18, 6, flag[3])
    for mx, my in [(8, 9), (9, 9), (9, 10), (10, 10), (50, 9), (51, 10), (52, 10)]:
        c.set(mx, my, moss[2])
        c.set(mx, my - 1, moss[3])

    # 1px front awning fold edge (y:12) + ragged torn valance flaps (y:13..16)
    c.hline(4, 58, 12, stone[4])
    for x in range(4, 59):
        stripe = ((x - 4) // 5) % 2
        flap_col = aka[1] if stripe == 0 else stone[2]
        # Ragged missing teeth & sagging torn strip around x:36..43
        if 37 <= x <= 40:
            max_y = 13
        elif 21 <= x <= 24:
            max_y = 17  # sagging loose strip
        else:
            max_y = 15 if (x % 5 in (1, 2, 3)) else 14
        for y in range(13, max_y + 1):
            c.set(x, y, flap_col if y < max_y else darkwood[1])

    # --- Shadowed Empty Interior & Rusted Frame Poles (x:5..57, y:15..29) ---
    c.rect(7, 15, 55, 29, kuro[0])
    # Dusty empty back plank wall & broken shelf
    for y in range(17, 29, 3):
        c.hline(8, 54, y, darkwood[1])
    # Crooked half-fallen wooden menu signboard inside (tilted down on right!)
    for dx in range(22):
        sy = 18 + (dx // 5)
        c.rect(18 + dx, sy, 18 + dx, sy + 4, wood[2] if dx % 4 != 0 else darkwood[2])
        c.set(18 + dx, sy, stone[3])
        if dx in (3, 7, 11, 15, 18):
            c.vline(18 + dx, sy + 1, sy + 3, stone[4])  # faded chalk/paint strokes
    # Cobweb in top-right corner under eaves (x:49..54, y:15..20)
    c.line(50, 15, 54, 19, stone[2])
    c.line(52, 15, 54, 17, stone[3])
    c.set(53, 16, stone[3])

    # Rusted iron & weathered wood corner support posts (x:5..6, x:55..56)
    for px0 in (5, 55):
        for y in range(13, 44):
            rust = (y * 3 + px0) % 5 == 0
            c.set(px0, y, brick[2] if rust else steel[2])
            c.set(px0 + 1, y, soil[1] if rust else steel[1])

    # Unlit torn paper lantern dangling crookedly from left post (x:8..12, y:18..25)
    c.vline(10, 16, 18, kuro[2])
    c.hline(9, 11, 18, kuro[1])
    c.rect(8, 19, 12, 23, stone[2])
    c.vline(8, 19, 22, stone[3])
    c.set(10, 21, kuro[0])  # rip hole in lantern
    c.set(11, 22, kuro[0])
    c.hline(9, 11, 24, kuro[1])

    # --- Class A Cracked Bleached Wooden Counter (x:4..58, y:29..44) ---
    # 6px parallel rectangular 3/4 counter top (y:29..34)
    for y in range(29, 35):
        for x in range(5, 58):
            col = stone[3] if (y in (29, 31, 33)) else wood[2]
            if (x * 3 + y) % 8 == 0:
                col = flag[2]
            c.set(x, y, col)
    # Dark missing-plank gap & jagged cracks across counter top
    c.rect(26, 29, 28, 34, darkwood[0])
    c.vline(25, 29, 34, wood[1])
    c.line(41, 29, 43, 34, darkwood[0])
    # Tipped-over rusted tin can on right counter + dead leaves
    c.rect(46, 30, 50, 32, steel[3])
    c.hline(46, 50, 32, brick[2])  # rust stain
    c.vline(45, 30, 32, kuro[1])  # dark open mouth of tipped can
    c.set(15, 31, moss[2])
    c.set(16, 32, soil[3])

    # 1px front lip (y:35, broken at gap x:26..28) + 1px shadow (y:36)
    for x in range(4, 59):
        if not (26 <= x <= 28):
            c.set(x, 35, stone[4] if x % 7 != 0 else brick[2])
        c.set(x, 36, darkwood[0])

    # Vertical Front Wall (y:37..44): peeling boards + rusted corrugated metal sheet
    for x in range(5, 58):
        plank_edge = (x % 5 == 0)
        for y in range(37, 45):
            if 32 <= x <= 47 and y >= 38:
                # Rusted corrugated iron patch
                col = steel[2] if x % 2 == 0 else steel[1]
                if (x + y) % 4 == 0:
                    col = brick[2] if y < 42 else soil[2]
            else:
                col = darkwood[1] if plank_edge else (wood[2] if (x // 5) % 2 == 0 else stone[2])
                if y == 44:
                    col = darkwood[0]
            c.set(x, y, col)

    # --- Overgrown Summer Weeds & Creeping Vine Tufts along base (y:37..46) ---
    weed_clusters = [
        (5, 45, 5), (8, 45, 4), (11, 46, 3), (15, 45, 5), (19, 46, 3),
        (25, 45, 6), (28, 46, 4), (35, 46, 3), (44, 45, 5), (49, 46, 4),
        (53, 45, 6), (56, 45, 4),
    ]
    for wx, wy, wh in weed_clusters:
        for dy in range(wh):
            col = foliage[1] if dy == 0 else (foliage[3] if dy < wh - 1 else moss[4])
            c.set(wx, wy - dy, col)
            if dy < wh - 2:
                c.set(wx + (1 if dy % 2 == 0 else -1), wy - dy, moss[2])
    # Creeping ivy up left rusted post
    for vy in (36, 34, 33, 31, 29):
        c.set(5 + (vy % 2), vy, foliage[3])
        c.set(6, vy + 1, foliage[2])

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 5. jp-j04-lantern-burnt-out (48x32, 3x2, Class C)
#    Quiet 3AM post-matsuri atmosphere: sagging cord of dark unlit paper
#    lanterns between two poles, with one torn crooked lantern swaying gently.
# ---------------------------------------------------------------------------
def build_lantern_burnt_out() -> Image.Image:
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    tile = PAL["tile"]
    cool = PAL["coolwhite"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    stone = PAL["stone"]
    aka = PAL["aka"]
    navy = PAL["navy"]

    # Ground shadows under left & right pole bases + faint cord shadow
    c.ellipse(6.5, 29.0, 4.2, 1.8, kuro[0])
    c.ellipse(42.0, 28.0, 4.2, 1.8, kuro[0])
    c.ellipse(27.5, 29.5, 3.2, 1.3, kuro[0])

    # Weighted stone/sandbag pole bases (Class C front/back offset: right pole 1px higher)
    for bx, by in [(3, 25), (39, 24)]:
        # 3px 3/4 top face + front vertical face
        c.rect(bx, by, bx + 5, by + 2, stone[3])
        c.hline(bx, bx + 5, by, cool[2])  # cool 3AM moonlight top rim
        c.rect(bx, by + 3, bx + 5, by + 4, stone[1])
        c.hline(bx, bx + 5, by + 4, kuro[1])

    # Left wooden pole (x:5..6, y:3..26) & Right wooden pole (x:41..42, y:2..25)
    for px, y0, y1 in [(5, 3, 26), (41, 2, 25)]:
        for y in range(y0, y1 + 1):
            c.set(px, y, wood[3] if y % 6 != 0 else stone[3])  # moonlight edge
            c.set(px + 1, y, darkwood[1])
        c.hline(px, px + 1, y0, cool[3])

    # Fallen deflated festival uchiwa fan / lantern scrap on ground at (x:25..29, y:28..30)
    c.rect(25, 28, 28, 29, cool[1])
    c.set(26, 28, aka[2])
    c.set(29, 29, wood[3])

    # Sagging dark electrical cord dipping across x:6..41
    cord_y: dict[int, int] = {}
    for x in range(6, 42):
        t = (x - 23.5) / 17.5
        cy = int(round(10.2 - 5.2 * (t * t)))
        cord_y[x] = cy
        c.set(x, cy, kuro[1])
        if x % 5 == 0:
            c.set(x, cy - 1, kuro[2])

    # Helper for unlit cool-moonlit paper chochin
    def draw_unlit_chochin(cx: int, ty: int, crooked: bool = False) -> None:
        c.vline(cx, ty - 1, ty, kuro[2])
        # Top dark rim
        c.hline(cx - 2, cx + 1, ty + 1, kuro[2])
        for dy in range(2, 9):
            ox = 1 if (crooked and dy >= 5) else 0
            rx = 3 if 3 <= dy <= 7 else 2
            for dx in range(-rx, rx + 1):
                px = cx + dx + ox
                py = ty + dy
                # Faded red festival band at top & bottom of paper body, greyed white middle
                is_red_band = dy in (2, 8)
                if is_red_band:
                    col = aka[2] if dx < 0 else aka[0]
                else:
                    if dx <= -2 and dy <= 5:
                        col = cool[3]  # 3AM cool moonlight shoulder highlight
                    elif dx <= 0:
                        col = cool[1]
                    elif dx == 1:
                        col = tile[2]
                    else:
                        col = navy[0]
                    # Subtle dark rib line
                    if dy == 5 and dx >= 0:
                        col = tile[1]
                c.set(px, py, col)

        if crooked:
            # Jagged dark tear across belly exposing burnt-out socket inside + dangling strip!
            c.set(cx, ty + 5, kuro[0])
            c.set(cx + 1, ty + 5, kuro[0])
            c.set(cx + 1, ty + 6, kuro[0])
            c.set(cx + 2, ty + 6, kuro[0])
            c.set(cx, ty + 4, kuro[1])  # dead bulb/wick tip visible inside tear
            # Fluttering torn paper strip hanging down below
            c.set(cx + 3, ty + 8, cool[2])
            c.set(cx + 3, ty + 9, cool[1])
            c.set(cx + 4, ty + 10, tile[3])
            c.set(cx + 4, ty + 11, cool[1])
            c.hline(cx - 1, cx + 2, ty + 9, kuro[1])
        else:
            c.hline(cx - 2, cx + 1, ty + 9, kuro[1])

    # 4 lanterns along the sagging cord; #3 (x=29) is torn and crooked
    for lx, is_torn in [(12, False), (20, False), (29, True), (36, False)]:
        draw_unlit_chochin(lx, cord_y[lx], crooked=is_torn)

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 6. jp-j04-kimo-dameshi-sign (32x32, 2x2, Class C)
#    Classic Japanese summer test-of-courage crooked wooden arrow sign lit
#    by a single flickering white candle in an open-top tin can.
# ---------------------------------------------------------------------------
def build_kimo_dameshi_sign() -> Image.Image:
    c = Canvas(32, 32)
    kuro = PAL["kuro"]
    soil = PAL["soil"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    stone = PAL["stone"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    white = PAL["white"]
    cream = PAL["cream"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # Ground contact shadows
    c.ellipse(12.5, 28.0, 6.5, 2.5, kuro[0])
    c.ellipse(23.5, 28.5, 4.8, 2.0, kuro[0])

    # Mossy earth & river-stone mound anchoring stake (x:6..18, y:24..29)
    c.ellipse(12.0, 26.8, 5.5, 2.2, soil[1])
    c.ellipse(12.0, 26.0, 4.8, 1.8, soil[2])
    c.rect(7, 25, 10, 27, stone[2])
    c.hline(7, 10, 25, stone[3])
    # Grass/weed tufts at base
    for gx, gy in [(6, 26), (7, 24), (16, 26), (17, 25)]:
        c.set(gx, gy, foliage[2])
        c.set(gx, gy - 1, moss[3])

    # Vertical wooden stake post (x:11..14, y:3..27)
    for y in range(3, 28):
        c.set(11, y, darkwood[2])
        c.set(12, y, wood[3])
        c.set(13, y, wood[2])
        # Warm amber candle bounce light on lower-right side of post!
        c.set(14, y, orange[3] if 17 <= y <= 25 else darkwood[1])
    # 3/4 flat top cut of stake post (y:3..4)
    c.rect(11, 3, 14, 4, cedar[4])
    c.hline(11, 14, 3, cedar[5])

    # --- Crooked Weathered Wooden Arrow Signboard pointing right -> (x:3..28, y:7..17) ---
    # Tilted 1px downward from left to right for authentic hand-nailed spooky look
    for x in range(3, 28):
        tilt = (x - 3) // 10  # 0..2px tilt
        # Arrowhead taper at x:22..27
        if x < 22:
            y0, y1 = 8 + tilt, 14 + tilt
        else:
            d = x - 22  # 0..5
            y0 = (7 + tilt) + d
            y1 = (15 + tilt) - d
        if y0 <= y1:
            # 3/4 top thickness edge of plank
            c.set(x, y0, cedar[5] if x < 22 else red[4])
            for y in range(y0 + 1, y1 + 1):
                if x >= 21:
                    # Blood-red painted arrow tip
                    col = red[3] if y < y1 else red[1]
                else:
                    col = cedar[3] if (y - y0) % 2 == 1 else wood[3]
                    if (x * 5 + y) % 9 == 0:
                        col = wood[2]
                # Warm candle glow catching bottom edge of sign near x:17..24
                if y == y1 and 17 <= x <= 24:
                    col = orange[3] if x < 21 else red[4]
                c.set(x, y, col)
            c.set(x, y1 + 1, darkwood[0])

    # Spooky sumi-ink brushed kanji strokes ("肝試" motif) + central nail head
    c.set(12, 12, steel[5])  # iron nail
    for kx, ky in [
        (6, 10), (6, 11), (6, 12), (7, 10), (7, 12),
        (9, 10), (10, 10), (9, 11), (9, 12),
        (15, 11), (16, 11), (15, 13), (16, 12), (16, 13),
        (18, 11), (18, 12), (18, 13), (19, 12),
    ]:
        c.set(kx, ky, darkwood[0])

    # Tattered white triangular ghost / talisman paper dangling from left corner (x:4..6, y:15..20)
    c.vline(5, 15, 19, white[5])
    c.vline(4, 16, 18, white[3])
    c.set(6, 16, white[4])
    c.set(5, 17, red[2])

    # --- Tin Can with Single Flickering White Candle at right base (x:19..27, y:16..29) ---
    # Flat stone coaster under tin can
    c.ellipse(23.0, 27.8, 4.5, 1.6, stone[2])
    c.hline(20, 26, 27, orange[2])  # warm firelight spill on stone

    # Cylindrical tin can body (x:20..26, y:21..27) with >=3px 3/4 elliptical open top
    for y in range(22, 28):
        c.set(20, y, orange[3] if y < 25 else steel[3])  # warm bounce toward post
        c.set(21, y, steel[5])
        c.set(22, y, steel[4])
        c.set(23, y, steel[3])
        c.set(24, y, steel[2])
        c.set(25, y, steel[1])
        c.set(26, y, steel[0])
        if y in (24, 26):  # tin can ribs
            c.hline(21, 25, y, steel[2])
    # 3/4 elliptical open rim of tin can (y:20..22) showing dark interior + candle glow
    c.hline(21, 25, 20, steel[4])
    c.set(20, 21, steel[5])
    c.set(26, 21, steel[2])
    c.hline(21, 25, 21, orange[2])  # glowing inner can wall
    c.hline(21, 25, 22, steel[5])   # bright front rim of can

    # White wax candle sticking up out of tin can (x:22..24, y:18..21)
    c.rect(22, 19, 24, 21, white[5])
    c.vline(22, 19, 21, cream[6])
    c.vline(24, 19, 21, white[3])
    c.hline(22, 24, 18, cream[5])  # candle top wax cup

    # Flickering candle flame (y:14..17)
    c.set(23, 17, cream[6])
    c.set(23, 16, yellow[5])
    c.set(22, 16, orange[4])
    c.set(24, 16, orange[4])
    c.set(23, 15, orange[5])
    c.set(24, 15, yellow[4])
    c.set(24, 14, orange[3])  # wind-flickered flame tip

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 7. jp-j04-ghost-booth-tent (64x48, 4x3, Class A)
#    Spooky retro Japanese festival haunted-house (obake-yashiki) tent entrance
#    hung with tattered indigo curtains, eerie green lantern, bone skull &
#    drooping willow signboard, and dark entry.
# ---------------------------------------------------------------------------
def build_ghost_booth_tent() -> Image.Image:
    c = Canvas(64, 48)
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    navy = PAL["navy"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    green = PAL["green"]
    teal = PAL["teal"]
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    red = PAL["red"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]

    # Ground contact shadow (orthogonal)
    c.rect(5, 44, 61, 46, kuro[0])
    c.rect(59, 30, 61, 45, kuro[0])

    # --- Class A Haunted Tent Roof (x:3..59, y:2..11) ---
    # 9px deep parallel rectangular 3/4 canvas tent roof (y:2..10), strictly vertical sides!
    for y in range(2, 11):
        for x in range(3, 60):
            col = navy[1] if y < 6 else navy[0]
            if (x - 3) % 9 == 0:
                col = kuro[2]  # tent canvas seam rib
            elif (x * 3 + y * 5) % 17 == 0:
                col = ink[1]
            c.set(x, y, col)
    c.hline(3, 59, 2, kuro[3])  # ridge pole highlight
    c.hline(3, 59, 3, navy[2])
    # Patched canvas square on roof
    c.rect(43, 4, 50, 8, ink[2])
    c.hline(43, 50, 4, kuro[3])
    # Front roof valance trim
    c.hline(3, 59, 11, navy[2])
    c.hline(3, 59, 12, ink[0])

    # --- Retro Showa Horror Signboard Fascia (x:7..55, y:8..18) ---
    # 2px 3/4 wooden signboard top rim (y:8..9) + framed dark crimson/indigo board (y:10..17)
    c.rect(7, 8, 55, 9, wood[3])
    c.hline(7, 55, 8, cedar[4])
    c.rect(7, 10, 55, 17, darkwood[1])
    c.rect(9, 11, 53, 16, ink[1])

    # Center Bone Skull Emblem on signboard (x:28..34, y:10..16)
    c.rect(29, 10, 33, 14, cream[6])
    c.vline(28, 11, 13, cream[5])
    c.vline(34, 11, 13, cream[4])
    c.rect(30, 15, 32, 16, cream[4])  # jaw/teeth
    c.set(31, 16, ink[0])
    # Hollow spooky eye sockets & glowing green pupil spark
    c.set(29, 12, kuro[0])
    c.set(30, 12, green[4])
    c.set(32, 12, green[4])
    c.set(33, 12, kuro[0])
    c.set(31, 14, kuro[0])  # nasal cavity

    # Crimson retro horror brush characters left & right of skull + green willow motifs
    for lx in (13, 15, 16, 19, 21, 22, 40, 42, 43, 46, 48, 49):
        c.vline(lx, 12, 15, red[4] if lx % 2 == 0 else red[3])
        if lx % 3 == 0:
            c.set(lx + 1, 12, red[4])
    # Drooping green willow fronds painted/draped on signboard corners
    for wx in (10, 11, 25, 37, 51, 52):
        c.vline(wx, 11, 15, green[3] if wx % 2 == 0 else teal[3])

    # --- Tent Side Walls, Tattered Indigo Curtains & Pitch-Dark Entry (x:4..58, y:18..44) ---
    # Wooden corner pillars
    c.rect(4, 12, 6, 44, darkwood[2])
    c.vline(4, 12, 44, wood[3])
    c.rect(56, 12, 58, 44, darkwood[1])
    c.vline(56, 12, 44, wood[2])

    # Pitch-dark haunted entry doorway at center (x:21..41, y:18..44) — ink[0]/kuro[0], zero #000000!
    c.rect(21, 18, 41, 44, kuro[0])
    # Wooden entry threshold plank at floor (y:43..44)
    c.rect(21, 43, 41, 44, darkwood[2])
    c.hline(21, 41, 43, wood[2])

    # Tattered Indigo Side Curtains (Left x:7..20, Right x:42..55)
    for x in range(7, 21):
        fold = (x % 4 == 0)
        rag_bottom = 43 if x % 3 != 0 else 41
        for y in range(18, rag_bottom + 1):
            c.set(x, y, navy[0] if fold else (navy[2] if x < 15 else navy[1]))
    for x in range(42, 56):
        fold = (x % 4 == 0)
        for y in range(18, 31):
            c.set(x, y, navy[0] if fold else navy[1])

    # Split tattered curtain valance & drooping eerie willow branches across doorway top (y:18..29)
    for x in range(21, 42):
        if x < 28 or x > 34:
            len_y = 25 - abs(x - (24 if x < 28 else 38))
            for y in range(18, max(20, len_y) + 1):
                c.set(x, y, ink[2] if y < len_y else navy[2])
    # Weeping willow fronds hanging down over top-right of dark entry
    for wx, wy1 in [(35, 28), (37, 31), (39, 29), (40, 26)]:
        for y in range(18, wy1 + 1):
            if y % 2 == 0:
                c.set(wx, y, midori[3] if y < 24 else green[3])
            else:
                c.set(wx, y, foliage[2])

    # Painted pale hitodama ghost-flame motif on left indigo curtain (x:10..13, y:32..38)
    c.rect(11, 35, 12, 37, cool[4])
    c.set(11, 34, teal[4])
    c.set(12, 33, teal[3])
    c.set(13, 32, teal[2])

    # --- Hanging Eerie Green Lantern at Left of Doorway (x:12..18, y:19..29) ---
    c.vline(15, 18, 19, kuro[2])
    c.hline(13, 17, 20, kuro[1])
    for y in range(21, 28):
        rx = 3 if 22 <= y <= 26 else 2
        for x in range(15 - rx, 15 + rx + 1):
            d = abs(x - 15) + abs(y - 24) * 0.6
            col = yellow[5] if d < 1.2 else (green[5] if d < 2.1 else (green[3] if x <= 15 else green[2]))
            c.set(x, y, col)
    c.hline(13, 17, 28, kuro[1])
    c.vline(15, 29, 30, green[3])
    # Sickly green rim-light cast onto left doorway post (x:20..21)
    c.vline(20, 21, 29, green[2])

    # --- Class A Small Retro Wooden Ticket Box on Right (x:43..55, y:29..44) ---
    # 5px parallel 3/4 wooden top (y:29..33) + 1px front lip (y:34) + vertical red/wood apron (y:35..44)
    c.rect(43, 29, 55, 33, wood[3])
    c.hline(43, 55, 29, wood[2])
    # Small coin tray & ticket stack on counter top
    c.rect(45, 30, 48, 32, navy[2])
    c.set(46, 31, yellow[4])
    c.rect(50, 30, 53, 31, cream[5])
    c.set(51, 30, red[3])
    c.hline(43, 55, 34, cedar[4])
    c.hline(43, 55, 35, darkwood[0])
    c.rect(43, 36, 55, 44, maple[2])
    c.rect(45, 37, 53, 42, cream[4])  # retro ticket price placard
    c.hline(46, 52, 38, red[3])
    c.hline(47, 51, 40, darkwood[1])
    c.hline(43, 55, 44, darkwood[0])

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 8. jp-j04-tanabata-arch-lg (48x64, 3x4, Class C)
#    Spectacular Sendai-Tanabata style giant colorful paper-sphere streamers
#    (kusudama + fukinagashi) cascading in rainbow ribbons from a tall bamboo frame.
# ---------------------------------------------------------------------------
def build_tanabata_arch_lg() -> Image.Image:
    c = Canvas(48, 64)
    kuro = PAL["kuro"]
    midori = PAL["midori"]
    foliage = PAL["foliage"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    pink = PAL["pink"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    white = PAL["white"]
    teal = PAL["teal"]
    blue = PAL["blue"]
    green = PAL["green"]

    # Ground contact shadows under left & right pillar bases
    c.ellipse(7.0, 60.5, 5.2, 2.2, kuro[0])
    c.ellipse(41.5, 60.5, 5.2, 2.2, kuro[0])
    # Subtle soft ground shadow dots beneath the 3 hanging streamers
    for sx in (14, 24, 34):
        c.ellipse(sx, 60.5, 3.0, 1.2, kuro[0])

    # --- Heavy Festival Pillar Box Bases wrapped in Red/White Kohaku Cloth (y:51..60) ---
    for bx in (3, 37):
        # 4px 3/4 wooden box top (y:51..54) + 1px front edge (55) + striped front (56..60)
        c.rect(bx, 51, bx + 7, 54, cedar[3])
        c.hline(bx, bx + 7, 51, cedar[5])
        c.hline(bx, bx + 7, 55, wood[4])
        for x in range(bx, bx + 8):
            is_red = ((x - bx) // 2) % 2 == 0
            for y in range(56, 61):
                col = (red[3] if y < 60 else red[1]) if is_red else (white[5] if y < 60 else white[3])
                c.set(x, y, col)

    # --- Tall Green Bamboo Arch Pillars (Left x:5..7, Right x:39..41, y:5..52) ---
    for px in (5, 39):
        for y in range(5, 53):
            c.set(px, y, midori[5])
            c.set(px + 1, y, midori[3])
            c.set(px + 2, y, midori[1])
            if y % 8 == 3:
                c.hline(px, px + 2, y, midori[6])

    # Double Horizontal Bamboo Arch Crossbars (x:2..45, y:5..10)
    for by in (5, 9):
        c.hline(2, 45, by, midori[5])
        c.hline(2, 45, by + 1, midori[2])
    # Diagonal bamboo corner braces & red cord bindings
    c.line(7, 15, 12, 10, midori[4])
    c.line(39, 15, 34, 10, midori[4])
    for lx in (5, 6, 7, 14, 24, 34, 39, 40, 41):
        c.rect(lx, 5, lx, 10, red[3])
        c.set(lx, 5, red[4])

    # Fresh bamboo leaf clusters & tiny colorful tanzaku wish cards at top corners
    leaf_spots = [(2, 4), (3, 3), (4, 2), (8, 3), (9, 4), (43, 3), (44, 2), (45, 4), (38, 3)]
    for lx, ly in leaf_spots:
        c.set(lx, ly, foliage[4])
        c.set(lx, ly + 1, foliage[2])
    for tx, tcol in [(3, pink[4]), (9, yellow[4]), (38, teal[4]), (44, cream[5])]:
        c.vline(tx, 11, 13, tcol)

    # --- Three Giant Sendai-Tanabata Kusudama Spheres + Cascading Fukinagashi Ribbons ---
    def draw_fukinagashi(
        cx: int,
        ball_cy: int,
        ball_cols: list[tuple[int, int, int, int]],
        ribbon_ramps: list[list[tuple[int, int, int, int]]],
        bottom_y: int,
    ) -> None:
        # Hanging red silk cord + golden ring
        c.vline(cx, 10, ball_cy - 5, red[3])
        c.hline(cx - 1, cx + 1, ball_cy - 5, yellow[4])

        # Ornate floral Kusudama paper pom-pom ball (radius ~4.3px, layered petal clusters)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dist = math.hypot(dx, dy)
                if dist <= 4.35:
                    # Petal flower texture rather than smooth gradient
                    petal = ((dx + 5) * 3 + (dy + 5) * 5) % 4
                    if dist < 1.6:
                        col = ball_cols[3] if petal != 0 else white[6]
                    elif dx + dy <= -2:
                        col = ball_cols[3] if petal % 2 == 0 else ball_cols[2]
                    elif dx + dy <= 2:
                        col = ball_cols[2] if petal != 1 else ball_cols[1]
                    else:
                        col = ball_cols[1] if petal != 0 else ball_cols[0]
                    c.set(cx + dx, ball_cy + dy, col)
        # Decorative gold/white waist sash under kusudama sphere
        wy = ball_cy + 5
        c.hline(cx - 3, cx + 3, wy, yellow[4])
        c.hline(cx - 3, cx + 3, wy + 1, red[3])

        # Cascading multi-ribbon cylindrical fukinagashi streamers (7px wide: cx-3..cx+3)
        ry0 = wy + 2
        for y in range(ry0, bottom_y + 1):
            sway = 1 if ((y - ry0) // 9) % 2 == 1 and y > ry0 + 6 else 0
            for i, dx in enumerate(range(-3, 4)):
                ramp = ribbon_ramps[i % len(ribbon_ramps)]
                # Cylindrical 3/4 shading across the ribbon bundle + vertical fold separations
                if dx in (-3, 3):
                    tone = ramp[2] if dx < 0 else ramp[1]
                elif dx in (-2, -1):
                    tone = ramp[4] if (y + i) % 6 != 0 else ramp[5]
                elif dx == 0:
                    tone = ramp[3]
                else:
                    tone = ramp[2]
                # Delicate white/gold paper origami crane/flower accents along streamers
                if (y - ry0) in (5, 13, 21) and dx in (-2, 1):
                    tone = white[6]
                # Cut-paper fringe & hollow dark inner-tube glimpse at bottom 3px
                if y >= bottom_y - 2:
                    if (i + y) % 2 == 0 and y == bottom_y:
                        continue  # fringed streamer tips
                    if y == bottom_y - 1 and dx in (-1, 0, 1):
                        tone = ramp[0]  # 3/4 hollow bottom ring shadow
                c.set(cx + dx + sway, y, tone)

    # 1) Left Fukinagashi (cx=14): Sakura Pink & Coral Kusudama + Pink/Cream/Teal/Yellow ribbons
    draw_fukinagashi(
        cx=14,
        ball_cy=18,
        ball_cols=[pink[1], pink[2], pink[4], pink[5]],
        ribbon_ramps=[pink, cream, teal, yellow, pink, white, red],
        bottom_y=51,
    )
    # 2) Center Fukinagashi (cx=24, grandest): Gold & Vermilion Kusudama + Rainbow ribbons
    draw_fukinagashi(
        cx=24,
        ball_cy=16,
        ball_cols=[red[2], orange[3], yellow[4], yellow[5]],
        ribbon_ramps=[red, yellow, white, teal, blue, orange, pink],
        bottom_y=54,
    )
    # 3) Right Fukinagashi (cx=34): Jade & Sky Kusudama + Blue/Teal/Green/Gold ribbons
    draw_fukinagashi(
        cx=34,
        ball_cy=18,
        ball_cols=[blue[2], teal[3], teal[4], teal[5]],
        ribbon_ramps=[blue, teal, white, green, yellow, blue, cream],
        bottom_y=51,
    )

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 9. jp-j04-bonfire-beach-fest (48x32, 3x2, Class C)
#    Warm glowing riverside/beach summer-night stacked log bonfire ringed by
#    river stones and two rustic split-log seats with end-grain rings.
# ---------------------------------------------------------------------------
def build_bonfire_beach_fest() -> Image.Image:
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    flag = PAL["flagstone"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    rooftile = PAL["rooftile"]

    # Ground contact shadows under bonfire stone ring & flanking log benches
    c.ellipse(24.0, 23.5, 11.2, 5.6, kuro[0])
    c.rect(3, 16, 12, 28, kuro[0])
    c.rect(36, 16, 45, 28, kuro[0])

    # --- Two Rustic Split-Log Seats flanking the bonfire (Left x:3..11, Right x:36..44) ---
    # Left log bench (x:3..10, y:12..26): 3/4 cylindrical bark/split top + elliptical end-grain at front
    for y in range(12, 24):
        c.set(3, y, darkwood[1])
        c.set(4, y, wood[2])
        c.set(5, y, wood[3])
        c.set(6, y, cedar[3])
        c.set(7, y, cedar[4])
        # Fire-facing inner side catches warm orange bonfire glow!
        c.set(8, y, orange[3] if 15 <= y <= 22 else wood[4])
        c.set(9, y, orange[4] if 16 <= y <= 21 else wood[3])
        if y % 4 == 1:
            c.set(5, y, darkwood[2])  # bark knot
    # Top round cap of left log (y:11..13)
    c.hline(4, 8, 11, wood[4])
    c.hline(4, 9, 12, cedar[4])
    # Front elliptical cut-wood end-grain face of left log (x:3..9, y:23..26, >=4px tall!)
    c.ellipse(6.0, 24.5, 3.2, 2.0, cedar[4])
    c.hline(4, 8, 23, cedar[5])
    c.set(6, 24, wood[3])  # concentric heartwood ring
    c.set(6, 25, cedar[5])
    c.hline(4, 8, 26, wood[2])

    # Right log bench (x:37..44, y:13..27)
    for y in range(13, 25):
        # Fire-facing left edge catches warm amber light!
        c.set(38, y, orange[4] if 16 <= y <= 22 else wood[4])
        c.set(39, y, orange[3] if 15 <= y <= 23 else cedar[4])
        c.set(40, y, cedar[3])
        c.set(41, y, wood[3])
        c.set(42, y, wood[2])
        c.set(43, y, darkwood[2])
        c.set(44, y, darkwood[0])
        if y % 4 == 2:
            c.set(42, y, darkwood[1])
    c.hline(39, 43, 12, wood[4])
    c.hline(38, 43, 13, cedar[4])
    # Front elliptical cut-wood end-grain face of right log (x:38..44, y:24..27)
    c.ellipse(41.0, 25.5, 3.2, 2.0, cedar[4])
    c.hline(39, 43, 24, cedar[5])
    c.set(41, 25, wood[3])
    c.set(41, 26, cedar[5])
    c.hline(39, 43, 27, darkwood[2])

    # --- Bonfire Pit: Charred Ember Bed + Back River Stones (y:16..27) ---
    c.ellipse(23.5, 22.0, 8.8, 4.2, kuro[1])
    c.ellipse(23.5, 22.0, 7.0, 3.1, red[1])
    c.ellipse(23.5, 22.0, 5.4, 2.2, red[3])

    def draw_cobble(cx: int, cy: int, rx: int, ry: int, fire_dx: int, fire_dy: int) -> None:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx * dx) / max(rx * rx, 1) + (dy * dy) / max(ry * ry, 1) <= 1.05:
                    # Side facing fire gets warm amber glow; outer back gets cool night stone
                    toward_fire = (dx * fire_dx + dy * fire_dy) > 0
                    if toward_fire:
                        col = orange[4] if dy <= 0 else rooftile[4]
                    elif dy < 0:
                        col = stone[3] if dx <= 0 else flag[3]
                    else:
                        col = flag[1] if dy == ry else stone[2]
                    c.set(cx + dx, cy + dy, col)

    # Back semicircle of river stones (drawn behind logs & flames)
    back_stones = [
        (15, 20, 2, 1, 1, 1), (18, 18, 2, 1, 1, 1), (22, 17, 2, 1, 0, 1),
        (26, 17, 2, 1, 0, 1), (30, 18, 2, 1, -1, 1), (32, 20, 2, 1, -1, 1),
    ]
    for args in back_stones:
        draw_cobble(*args)

    # --- Stacked Crisscrossed Split Timber Logs in Fire Pit (x:17..30, y:16..24) ---
    c.line(17, 23, 28, 18, darkwood[2])
    c.line(17, 22, 28, 17, wood[3])
    c.line(19, 17, 30, 23, darkwood[1])
    c.line(19, 18, 30, 22, wood[2])
    c.line(21, 23, 25, 15, darkwood[2])
    c.line(26, 23, 22, 15, wood[2])
    # Glowing ember cracks along charred logs
    for ex, ey, ecol in [
        (20, 21, orange[4]), (22, 22, yellow[4]), (24, 21, cream[6]),
        (26, 22, orange[5]), (27, 20, red[4]), (21, 19, red[4]), (25, 20, yellow[5]),
    ]:
        c.set(ex, ey, ecol)

    # --- Multi-Tongued Summer Night Bonfire Flames (x:18..29, y:5..21) ---
    # Outer red-orange tongues
    for y in range(9, 22):
        half_w = max(1, int((y - 7) * 0.45))
        sway = 1 if y in (11, 12, 15) else 0
        for x in range(23 - half_w + sway, 24 + half_w + sway + 1):
            c.set(x, y, red[3] if abs(x - 23.5) >= half_w - 0.5 else red[4])
    # Side flame licks
    for fx, fy, fcol in [
        (19, 18, red[3]), (19, 17, orange[3]), (20, 16, orange[4]), (19, 15, red[4]),
        (28, 18, red[3]), (28, 17, orange[3]), (27, 16, orange[4]), (28, 14, red[4]),
        (23, 8, orange[3]), (24, 7, red[4]), (24, 6, orange[4]),
    ]:
        c.set(fx, fy, fcol)
    # Mid orange body
    for y in range(10, 21):
        half_w = max(1, int((y - 9) * 0.38))
        for x in range(23 - half_w, 24 + half_w + 1):
            c.set(x, y, orange[4] if y < 14 else orange[5])
    # Golden yellow & cream-white blazing core
    for y in range(13, 21):
        half_w = max(0, int((y - 12) * 0.32))
        for x in range(23 - half_w, 24 + half_w + 1):
            c.set(x, y, cream[6] if (y >= 17 and abs(x - 23.5) <= 1.0) else yellow[5])
    c.set(23, 11, yellow[4])
    c.set(24, 12, yellow[5])

    # Rising golden sparks in the summer night air (y:2..8)
    for sx, sy, scol in [(20, 8, orange[4]), (26, 6, yellow[5]), (22, 4, yellow[4]), (25, 2, orange[4]), (18, 11, red[4])]:
        c.set(sx, sy, scol)

    # Front semicircle of river stones (overlapping lower flame base in 3/4 view!)
    front_stones = [
        (14, 22, 2, 1, 1, -1), (16, 24, 2, 1, 1, -1), (20, 25, 2, 1, 0, -1),
        (24, 26, 2, 1, 0, -1), (28, 25, 2, 1, 0, -1), (31, 24, 2, 1, -1, -1),
        (33, 22, 2, 1, -1, -1),
    ]
    for args in front_stones:
        draw_cobble(*args)

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# 10. jp-j04-wish-lantern-sky (48x32, 3x2, Class A)
#     Romantic Japanese night-festival wooden table lined with glowing
#     warm-orange translucent paper sky-lanterns ready for release.
# ---------------------------------------------------------------------------
def build_wish_lantern_sky() -> Image.Image:
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    maple = PAL["maple"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    white = PAL["white"]
    navy = PAL["navy"]

    # Ground contact shadow under table legs (orthogonal bottom-right)
    c.rect(5, 27, 44, 30, kuro[0])

    # --- Class A Wooden Festival Table (x:4..43, y:14..29) ---
    # Inset back legs (higher, darker: y:23..27) for crisp 3/4 leg depth!
    c.rect(9, 23, 10, 27, darkwood[1])
    c.rect(37, 23, 38, 27, darkwood[1])
    # Horizontal wooden stretcher rail under table
    c.hline(7, 40, 25, darkwood[2])

    # 7px parallel rectangular 3/4 tabletop (y:14..20), NO trapezoid!
    c.rect(4, 14, 43, 20, wood[3])
    c.hline(4, 43, 14, wood[2])
    for y in range(15, 21):
        for x in range(5, 43):
            if y == 17:
                c.set(x, y, wood[2])  # plank seam
            elif (x + y * 3) % 11 == 0:
                c.set(x, y, cedar[3])

    # Festive deep-crimson & gold runner cloth draped across center of table (x:13..34, y:14..25)
    c.rect(13, 14, 34, 20, maple[2])
    c.vline(13, 14, 24, yellow[3])
    c.vline(34, 14, 24, yellow[3])
    # Warm golden bounce light pools on tabletop around each glowing sky-lantern!
    for lx in (8, 17, 30, 39):
        for dx in range(-3, 4):
            if 5 <= lx + dx <= 42:
                c.set(lx + dx, 18, orange[3] if 13 <= lx + dx <= 34 else cedar[4])
                c.set(lx + dx, 19, orange[4] if 13 <= lx + dx <= 34 else cedar[5])

    # 1px bright front table edge (y:21) + 2px front apron (y:22..23)
    c.hline(4, 43, 21, cedar[5])
    c.hline(14, 33, 21, red[4])  # runner cloth fold over front edge
    c.rect(5, 22, 42, 23, darkwood[2])
    c.hline(5, 42, 22, darkwood[0])
    # Runner cloth front overhang flap (x:14..33, y:22..25) with gold crest trim
    c.rect(14, 22, 33, 24, maple[3])
    c.hline(14, 33, 25, yellow[4])
    for gx in (18, 23, 24, 29):
        c.set(gx, 23, yellow[4])

    # Front wooden table legs (lower, brighter: y:23..29)
    for fx in (5, 40):
        c.vline(fx, 22, 29, cedar[4])
        c.vline(fx + 1, 22, 29, wood[3])
        c.vline(fx + 2, 22, 29, darkwood[2])

    # Small calligraphy brush & inkstone + white wish paper strips at center-left (x:22..26, y:16..20)
    c.rect(22, 17, 24, 19, navy[0])  # inkstone (suzuri)
    c.set(23, 18, kuro[2])
    c.line(24, 19, 26, 16, cedar[5])  # bamboo calligraphy brush
    c.rect(25, 18, 26, 20, white[6])  # blank wish strip

    # --- 4 Glowing Warm-Orange Translucent Paper Sky-Lanterns (天灯) ---
    def draw_sky_lantern(cx: int, base_y: int, h_body: int, puffed: bool = False) -> None:
        ty = base_y - h_body
        # Ballooned cylindrical washi paper body with 3px 3/4 elliptical top dome
        for dy in range(h_body + 1):
            y = ty + dy
            if dy == 0:
                rx = 2
            elif dy == 1:
                rx = 3
            elif dy == h_body:
                rx = 2
            else:
                rx = 4 if (puffed and 2 <= dy <= h_body - 2) else 3
            for dx in range(-rx, rx + 1):
                x = cx + dx
                # Translucent paper glow: brightest golden-white near bottom wax burner, rich orange toward dome
                glow_d = math.hypot(dx / max(rx, 1) * 1.1, (dy - (h_body - 2.0)) / max(h_body * 0.75, 1))
                if dy <= 2:
                    # 3/4 top dome plane (clearly distinct elliptical top surface!)
                    col = orange[4] if abs(dx) <= 1 else orange[3]
                    if dy == 2 and abs(dx) <= 2:
                        col = orange[5]  # upper shoulder rim
                elif glow_d < 0.35:
                    col = cream[6]  # inner candle heart
                elif glow_d < 0.62:
                    col = yellow[5]
                elif glow_d < 0.88:
                    col = orange[5] if dx <= 0 else orange[4]
                else:
                    col = orange[3] if dx <= 0 else red[3]
                # Delicate vertical paper fold seam
                if dx == 1 and 3 <= dy <= h_body - 2 and col == orange[4]:
                    col = orange[3]
                c.set(x, y, col)

        # Tiny brushed red wish character visible on lantern paper
        c.set(cx - 1, ty + 4, red[3])
        c.set(cx - 1, ty + 5, red[4])

        # Delicate bamboo wire bottom hoop + glowing wick pinpoint
        c.hline(cx - 2, cx + 2, base_y, darkwood[2])
        c.set(cx, base_y, cream[6])

    # 4 sky lanterns across the table: varied heights & one puffed up with warm rising air!
    draw_sky_lantern(cx=9, base_y=18, h_body=10, puffed=False)
    draw_sky_lantern(cx=17, base_y=17, h_body=12, puffed=True)   # tall puffed lantern ready to lift!
    draw_sky_lantern(cx=31, base_y=17, h_body=11, puffed=True)
    draw_sky_lantern(cx=39, base_y=18, h_body=9, puffed=False)

    c.verify()
    return c.img


# ---------------------------------------------------------------------------
# Registry & 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
SPRITES = [
    ("jp-j04-obon-mukae-fire", (32, 32), "2x2", "Class C", build_obon_mukae_fire),
    ("jp-j04-fox-wedding-lantern", (32, 48), "2x3", "Class C", build_fox_wedding_lantern),
    ("jp-j04-yokai-yatai-eerie", (64, 48), "4x3", "Class A", build_yokai_yatai_eerie),
    ("jp-j04-abandoned-yatai", (64, 48), "4x3", "Class A", build_abandoned_yatai),
    ("jp-j04-lantern-burnt-out", (48, 32), "3x2", "Class C", build_lantern_burnt_out),
    ("jp-j04-kimo-dameshi-sign", (32, 32), "2x2", "Class C", build_kimo_dameshi_sign),
    ("jp-j04-ghost-booth-tent", (64, 48), "4x3", "Class A", build_ghost_booth_tent),
    ("jp-j04-tanabata-arch-lg", (48, 64), "3x4", "Class C", build_tanabata_arch_lg),
    ("jp-j04-bonfire-beach-fest", (48, 32), "3x2", "Class C", build_bonfire_beach_fest),
    ("jp-j04-wish-lantern-sky", (48, 32), "3x2", "Class A", build_wish_lantern_sky),
]


def build_preview_sheet(generated: list[tuple[str, tuple[int, int], str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 316
    cell_h = 356
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b09 - Obon, Folklore, Haunted & Late-Night Matsuri 10x 4x QA Sheet (fable-city locked)",
        fill=(226, 232, 240, 255),
        font=font,
    )

    for idx, (sid, (w, h), grid_str, fclass, img) in enumerate(generated):
        col_i = idx % cols
        row_i = idx // cols
        x0 = pad + col_i * (cell_w + 12)
        y0 = header_h + row_i * (cell_h + 12)

        # Card background & border
        draw.rectangle([x0, y0, x0 + cell_w - 1, y0 + cell_h - 1], fill=(35, 41, 52, 255), outline=(66, 76, 94, 255))

        # 4x zoomed sprite centered in upper viewport area (height 276px)
        zw, zh = w * 4, h * 4
        vx = x0 + (cell_w - zw) // 2
        vy = y0 + (276 - zh) // 2

        # Checkerboard + 16px*4 (=64px) tile grid behind sprite
        for cy in range(0, zh, 16):
            for cx in range(0, zw, 16):
                chk = (48, 55, 68, 255) if ((cx // 16) + (cy // 16)) % 2 == 0 else (41, 47, 59, 255)
                draw.rectangle([vx + cx, vy + cy, vx + min(cx + 16, zw) - 1, vy + min(cy + 16, zh) - 1], fill=chk)
        for gx in range(0, zw + 1, 64):
            draw.line([(vx + gx, vy), (vx + gx, vy + zh)], fill=(78, 88, 108, 255))
        for gy in range(0, zh + 1, 64):
            draw.line([(vx, vy + gy), (vx + zw, vy + gy)], fill=(78, 88, 108, 255))
        draw.rectangle([vx - 1, vy - 1, vx + zw, vy + zh], outline=(110, 122, 145, 255))

        zoomed = img.resize((zw, zh), Image.Resampling.NEAREST)
        sheet.alpha_composite(zoomed, (vx, vy))

        # Footer label & 1x corner thumbnail
        short_name = sid.replace("jp-j04-", "")
        draw.text((x0 + 10, y0 + cell_h - 50), f"{idx + 1}. {short_name}", fill=(241, 245, 249, 255), font=font)
        draw.text(
            (x0 + 10, y0 + cell_h - 30),
            f"{grid_str} ({w}x{h}px) | {fclass}",
            fill=(148, 163, 184, 255),
            font=font,
        )

        tx = x0 + cell_w - w - 14
        ty = y0 + cell_h - h - 10
        draw.rectangle([tx - 3, ty - 3, tx + w + 2, ty + h + 2], fill=(28, 33, 43, 255), outline=(92, 104, 126, 255))
        sheet.alpha_composite(img, (tx, ty))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, tuple[int, int], str, str, Image.Image]] = []

    for sid, dims, grid_str, fclass, builder in SPRITES:
        img = builder()
        assert img.size == dims, f"{sid}: expected {dims}, got {img.size}"
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        generated.append((sid, dims, grid_str, fclass, img))
        print(f"Generated {out_path.name} ({dims[0]}x{dims[1]}, {fclass})")

    build_preview_sheet(generated)
    print(f"Generated 4x QA sheet: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
