#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b01
(경음부·취주악부·음악실 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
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
# 1. jp-j09-band-drum-kit (48x32, 3x2, Class B)
# 경음부 5기통 드럼 세트 (광택 빨간 드럼 쉘·베이스 드럼·스네어·빛나는 황동 심벌즈·드럼 의자, NO people)
# ==============================================================================
def gen_band_drum_kit() -> None:
    c = Canvas(48, 32)
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    ora = P["orange"]
    sl = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cd = P["cedar"]
    pv = P["pavement"]
    asp = P["asphalt"]

    # Ground contact shadows + dark acoustic drum mat under the kit
    c.shadow_oval(24.0, 25.5, 19.5, 4.8, pv[0], pv[1])
    for y in range(21, 30):
        for x in range(7, 41):
            if (x in (7, 40)) and (y in (21, 29)):
                continue
            if x in (7, 40) or y in (21, 29):
                c.set(x, y, asp[0])
            else:
                c.set(x, y, asp[2] if (x + y) % 5 != 0 else asp[1])
    c.hline(8, 39, 22, asp[3])

    # --- 1. Back Drum Throne (x=21..26, y=3..11) ---
    c.vline(23, 8, 12, sl[3])
    c.vline(24, 8, 12, sl[2])
    c.line(23, 10, 20, 12, sl[2])
    c.line(24, 10, 27, 12, sl[2])
    # 3/4 round padded black seat cushion
    c.fill_ellipse(23.5, 6.2, 3.3, 2.3, kr[0])
    c.fill_ellipse(23.5, 5.7, 2.7, 1.7, kr[2])
    c.hline(22, 24, 5, kr[4])

    # --- 2. Cymbal Chrome Boom Stands (left ride/crash, right crash, far-right hi-hat) ---
    # Left stand tripod & vertical tube (x=8)
    c.line(8, 23, 5, 27, sl[3])
    c.line(8, 23, 11, 27, sl[2])
    c.vline(8, 9, 26, sl[4])
    c.vline(9, 10, 25, sl[1])
    c.set(5, 27, kr[0])
    c.set(11, 27, kr[0])
    c.set(8, 27, kr[0])

    # Right crash stand tripod & vertical tube (x=37)
    c.line(37, 23, 34, 27, sl[3])
    c.line(37, 23, 40, 27, sl[2])
    c.vline(37, 8, 26, sl[4])
    c.vline(38, 9, 25, sl[1])
    c.set(34, 27, kr[0])
    c.set(40, 27, kr[0])

    # Far-right Hi-Hat stand tripod + foot pedal (x=41)
    c.line(41, 23, 38, 28, sl[3])
    c.line(41, 23, 44, 28, sl[2])
    c.vline(41, 8, 28, sl[5])
    c.set(38, 28, kr[0])
    c.set(44, 28, kr[0])
    # Hi-hat foot pedal
    c.line(41, 28, 38, 29, sl[4])
    c.set(39, 29, kr[1])

    # --- 3. Floor Tom (stage left, x=10..17, y=13..25) ---
    # Chrome floor tom legs
    c.vline(10, 23, 26, sl[4])
    c.vline(17, 23, 26, sl[3])
    c.set(10, 26, kr[0])
    c.set(17, 26, kr[0])
    # Glossy red cylinder shell
    for y in range(16, 25):
        for x in range(10, 18):
            if x in (10, 17):
                c.set(x, y, mp[0])
            elif x == 11:
                c.set(x, y, rd[3])
            elif x in (12, 13):
                c.set(x, y, rd[4] if y < 22 else rd[3])
            elif x in (14, 15):
                c.set(x, y, rd[2])
            else:
                c.set(x, y, mp[2])
    c.hline(11, 16, 24, sl[4])  # bottom chrome hoop
    c.set(12, 19, sl[5])        # chrome lug
    c.set(15, 19, sl[4])        # chrome lug
    # 3/4 elliptical white coated drumhead on top (5px tall!)
    c.fill_ellipse(13.5, 15.0, 4.0, 2.3, sl[2])
    c.fill_ellipse(13.5, 14.8, 3.2, 1.6, wh[5])
    c.hline(12, 14, 14, wh[6])
    c.hline(11, 16, 17, sl[5])

    # --- 4. Mounted Rack Toms (High Tom x=16..22, Mid Tom x=25..31, y=8..15) ---
    for tx in (16, 25):
        for y in range(10, 16):
            for x in range(tx, tx + 7):
                if x in (tx, tx + 6):
                    c.set(x, y, mp[0])
                elif x in (tx + 1, tx + 2):
                    c.set(x, y, rd[4])
                elif x in (tx + 3, tx + 4):
                    c.set(x, y, rd[3])
                else:
                    c.set(x, y, mp[2])
        c.hline(tx + 1, tx + 5, 15, sl[4])
        c.set(tx + 2, 13, sl[5])
        c.set(tx + 4, 13, sl[4])
        # Elliptical white top drumhead
        c.fill_ellipse(tx + 3.0, 9.8, 3.3, 2.0, sl[2])
        c.fill_ellipse(tx + 3.0, 9.7, 2.5, 1.3, wh[5])
        c.hline(tx + 2, tx + 4, 9, wh[6])
        c.hline(tx + 1, tx + 5, 11, sl[5])
    # Chrome double-tom mount hardware into bass drum
    c.vline(23, 10, 14, sl[5])
    c.hline(22, 24, 11, sl[4])

    # --- 5. Snare Drum on Stand (x=29..36, y=13..26) ---
    # Snare tripod stand underneath
    c.vline(32, 19, 26, sl[4])
    c.vline(33, 19, 25, sl[1])
    c.line(32, 23, 29, 27, sl[3])
    c.line(33, 23, 36, 27, sl[2])
    c.set(29, 27, kr[0])
    c.set(36, 27, kr[0])
    # Shallow glossy red + chrome snare shell (y=16..19)
    for y in range(16, 20):
        for x in range(29, 37):
            if x in (29, 36):
                c.set(x, y, mp[0])
            elif x in (30, 31, 32):
                c.set(x, y, rd[4])
            elif x in (33, 34):
                c.set(x, y, rd[3])
            else:
                c.set(x, y, mp[2])
    c.hline(30, 35, 19, sl[4])
    c.set(31, 18, sl[5])
    c.set(34, 18, sl[4])
    # 5px 3/4 elliptical white snare head (y=13..17)
    c.fill_ellipse(32.5, 15.0, 4.0, 2.3, sl[2])
    c.fill_ellipse(32.5, 14.8, 3.2, 1.6, wh[5])
    c.hline(31, 34, 14, wh[6])
    c.hline(30, 35, 17, sl[5])
    # Crossed hickory drumsticks resting on snare head!
    c.line(30, 14, 35, 16, cd[5])
    c.line(30, 16, 35, 14, cd[6])

    # --- 6. Central 22" Bass Drum (x=18..29, y=13..28) ---
    # Bass drum spurs (angled side legs)
    c.line(18, 24, 16, 28, sl[4])
    c.line(29, 24, 31, 28, sl[3])
    c.set(16, 28, kr[0])
    c.set(31, 28, kr[0])
    # 3/4 Top curved red shell of horizontal bass drum (y=13..18)
    for y in range(13, 19):
        for x in range(19, 29):
            if x in (19, 28):
                c.set(x, y, mp[0])
            elif y == 13:
                c.set(x, y, mp[1])
            elif y == 14:
                c.set(x, y, rd[4] if x < 25 else rd[3])
            elif y == 15:
                c.set(x, y, rd[5] if 20 <= x <= 24 else rd[4])
            else:
                c.set(x, y, rd[3] if x < 25 else rd[2])
    # Chrome tension rods on top shell
    c.vline(21, 14, 17, sl[5])
    c.vline(26, 14, 17, sl[4])
    # Circular front resonant drumhead with crimson hoop (cx=23.5, cy=22.5, r=5.3)
    c.fill_ellipse(23.5, 22.5, 5.5, 5.5, mp[0])
    c.fill_ellipse(23.5, 22.5, 4.7, 4.7, rd[2])
    c.fill_ellipse(23.5, 22.5, 4.0, 4.0, wh[5])
    c.fill_ellipse(23.0, 22.0, 3.0, 3.0, wh[6])
    # Club band star/crest motif & black port hole on front bass head
    c.hline(22, 25, 21, kr[1])
    c.set(23, 20, rd[3])
    c.fill_rect(25, 23, 26, 24, kr[0])  # acoustic mic port hole
    # Chrome claw hooks around bass hoop
    for hx, hy in ((19, 20), (28, 20), (19, 25), (28, 25), (23, 17), (24, 28)):
        c.set(hx, hy, sl[5])

    # --- 7. Gleaming Golden Brass Cymbals (drawn last so they overlap stands cleanly) ---
    # Left Ride/Crash Cymbal (cx=8.5, cy=8.0, rx=5.2, ry=2.4)
    c.fill_ellipse(8.5, 8.0, 5.2, 2.5, yl[1])
    c.fill_ellipse(8.5, 7.8, 4.5, 1.9, yl[4])
    c.line(5, 7, 11, 8, yl[5])
    c.line(6, 9, 10, 6, ora[3])
    c.fill_rect(8, 7, 9, 8, yl[5])
    c.set(8, 6, sl[5])  # wingnut

    # Right Crash Cymbal (cx=36.5, cy=7.0, rx=4.8, ry=2.3)
    c.fill_ellipse(36.5, 7.0, 4.8, 2.4, yl[1])
    c.fill_ellipse(36.5, 6.8, 4.1, 1.8, yl[4])
    c.line(33, 6, 39, 7, yl[5])
    c.line(34, 8, 38, 5, ora[3])
    c.fill_rect(36, 6, 37, 7, yl[5])
    c.set(37, 5, sl[5])

    # Far-Right Hi-Hat Pair (cx=41.0, cy=11.5, rx=3.8, ry=1.8)
    c.fill_ellipse(41.0, 12.2, 3.8, 1.6, ora[2])  # bottom hat rim
    c.fill_ellipse(41.0, 11.3, 3.8, 1.7, yl[1])
    c.fill_ellipse(41.0, 11.1, 3.1, 1.2, yl[4])
    c.hline(39, 42, 11, yl[5])
    c.set(41, 9, sl[5])  # clutch

    c.save("jp-j09-band-drum-kit")


# ==============================================================================
# 2. jp-j09-electric-guitar-amp (32x32, 2x2, Class B)
# 일렉기타 스탠드와 앰프 (체리선버스트 레스폴·하늘색 스트랫 기타 2대 스탠드 + 검은·금장 튜브 콤보 앰프)
# ==============================================================================
def gen_electric_guitar_amp() -> None:
    c = Canvas(32, 32)
    rd = P["red"]
    ora = P["orange"]
    yl = P["yellow"]
    gl = P["glass"]
    bl = P["blue"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    sl = P["steel"]
    ib = P["ibushi"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.5, 28.5, 4.8, 2.0, pv[0], pv[1])
    c.shadow_oval(14.0, 28.8, 4.5, 2.0, pv[0], pv[1])
    c.shadow_rect(18, 27, 30, 30, pv[0], pv[1])

    # --- 1. Classic Dark-Gold-Trim Tube Combo Amplifier (x=18..29, y=11..28) ---
    # 5px 3/4 Top Surface (y=11..16)
    for y in range(11, 17):
        for x in range(18, 30):
            if x in (18, 29) or y == 11:
                c.set(x, y, kr[0])
            else:
                c.set(x, y, kr[2] if (x + y < 38) else kr[1])
    c.hline(19, 27, 12, kr[3])
    # Top leather carry strap handle with chrome end caps
    c.set(21, 13, sl[5])
    c.hline(22, 25, 13, kr[0])
    c.hline(22, 25, 12, kr[4])
    c.set(26, 13, sl[5])
    # Top recessed gold control strip (y=15)
    c.hline(20, 27, 15, yl[3])
    c.set(20, 15, rd[4])  # glowing red pilot jewel lamp
    c.set(22, 15, yl[5])
    c.set(24, 15, yl[5])
    c.set(26, 15, yl[5])
    # 1px gold piping front bevel (y=17)
    c.set(18, 17, kr[0])
    c.hline(19, 28, 17, yl[4])
    c.set(29, 17, kr[0])

    # Front Face of Combo Amp (y=18..28)
    c.fill_rect(18, 18, 29, 28, kr[0])
    c.fill_rect(19, 18, 28, 27, kr[1])
    # Brushed gold front control panel (y=18..19)
    c.hline(19, 28, 18, yl[4])
    c.hline(19, 28, 19, yl[2])
    for kx in (20, 22, 24, 26):
        c.set(kx, 19, kr[0])
    c.set(28, 19, rd[4])
    # Woven dark speaker grille cloth (x=19..28, y=20..27)
    for y in range(20, 28):
        for x in range(19, 29):
            c.set(x, y, ib[2] if (x + y) % 2 == 0 else ib[1])
    # Gold piping border around speaker cloth
    c.hline(19, 28, 20, yl[2])
    # Iconic white script logo badge in center of grille
    c.hline(22, 25, 23, wh[6])
    c.set(21, 24, wh[4])
    c.set(26, 23, wh[4])
    # Rubber amp feet
    c.set(19, 29, kr[1])
    c.set(28, 29, kr[1])

    # Coiled instrument cable connecting guitar to amp input
    c.set(17, 26, kr[1])
    c.set(18, 25, kr[2])
    c.set(19, 19, sl[5])

    # --- 2. Guitar 1: Cherry-Sunburst Les Paul on Stand (x=2..10, y=3..29) ---
    # Black tubular A-frame stand legs at base
    c.line(4, 25, 3, 29, kr[1])
    c.line(8, 25, 9, 29, kr[1])
    c.hline(3, 9, 27, kr[2])
    c.set(4, 27, kr[3])
    c.set(8, 27, kr[3])
    # Neck yoke at y=10
    c.hline(5, 7, 10, kr[2])

    # Mahogany headstock (x=5..7, y=3..6)
    c.fill_rect(5, 3, 7, 6, dw[1])
    c.set(6, 3, yl[4])  # gold logo crown
    for py in (4, 6):
        c.set(4, py, sl[5])  # left tuning pegs
        c.set(8, py, sl[4])  # right tuning pegs
    # Rosewood fretboard with pearl trapezoid inlays (x=6, y=7..15)
    for ny in range(7, 16):
        c.set(5, ny, dw[0])
        c.set(6, ny, wh[4] if ny % 2 == 0 else dw[3])
        c.set(7, ny, cr[3])  # cream fretboard binding!

    # Curvy single-cutaway Cherry-Sunburst Les Paul body (x=2..10, y=15..26)
    lp_rows = {
        15: (4, 8),
        16: (3, 8),
        17: (3, 9),
        18: (4, 8),  # waist
        19: (3, 9),
        20: (2, 10),
        21: (2, 10),
        22: (2, 10),
        23: (2, 10),
        24: (2, 10),
        25: (3, 9),
        26: (4, 8),
    }
    for y, (x1, x2) in lp_rows.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (15, 26):
                col = rd[1] if x > 4 else cr[4]  # cream top binding on left edge!
                if x == x1 and 16 <= y <= 25:
                    col = cr[4]
                elif x == x2 or y == 26:
                    col = rd[0]
            else:
                # Warm golden-amber center blending to orange & cherry red burst
                dx = abs(x - 6.0)
                dy = abs(y - 21.2)
                dist = dx * 0.85 + dy * 0.55
                if dist < 1.6:
                    col = yl[5]
                elif dist < 2.5:
                    col = ora[4]
                elif dist < 3.4:
                    col = rd[3]
                else:
                    col = rd[2]
            c.set(x, y, col)
    # Cream pickguard + dual chrome humbuckers + Tune-o-matic bridge
    c.vline(8, 17, 20, cr[5])
    c.hline(5, 7, 17, sl[5])  # neck humbucker
    c.hline(5, 7, 20, sl[5])  # bridge humbucker
    c.hline(5, 7, 22, sl[6])  # chrome bridge
    c.set(8, 23, yl[4])       # gold speed knobs
    c.set(8, 24, yl[3])

    # --- 3. Guitar 2: Sky-Blue Stratocaster on Stand (x=10..18, y=4..29) ---
    # Black A-frame stand legs
    c.line(12, 25, 11, 29, kr[1])
    c.line(16, 25, 17, 29, kr[1])
    c.hline(11, 17, 27, kr[2])

    # Maple headstock (x=13..15, y=4..7)
    c.fill_rect(13, 4, 15, 7, cd[5])
    c.vline(13, 4, 7, wd[2])
    c.set(14, 4, cd[6])
    for py in (4, 5, 6):
        c.set(12, py, sl[5])  # 6-in-line Strat tuners!
    # Maple/rosewood neck (x=13..14, y=8..16)
    for ny in range(8, 17):
        c.set(13, ny, dw[1])
        c.set(14, ny, cd[5] if ny % 2 == 1 else dw[3])

    # Iconic double-cutaway Sky-Blue Strat body (x=10..17, y=15..26)
    st_rows = {
        15: (11, 12),  # longer upper horn!
        16: (11, 16),  # both horns
        17: (11, 16),
        18: (12, 15),  # waist
        19: (11, 16),
        20: (10, 17),
        21: (10, 17),
        22: (10, 17),
        23: (10, 17),
        24: (10, 17),
        25: (11, 16),
        26: (12, 15),
    }
    for y, (x1, x2) in st_rows.items():
        for x in range(x1, x2 + 1):
            if x == x2 or y == 26:
                c.set(x, y, bl[1])
            elif x == x1:
                c.set(x, y, gl[5] if y < 23 else bl[3])
            else:
                c.set(x, y, gl[5] if (x + y < 34) else gl[4])
    c.set(11, 15, gl[6])
    c.set(11, 20, gl[6])
    # Crisp white Strat pickguard + 3 single-coil pickups + chrome tremolo bridge
    for y in range(18, 24):
        for x in range(12, 16):
            if not (x == 15 and y == 18):
                c.set(x, y, wh[6] if x < 15 else wh[4])
    c.hline(13, 14, 19, kr[2])  # pickup 1
    c.hline(13, 14, 21, kr[2])  # pickup 2
    c.hline(13, 14, 23, sl[5])  # chrome tremolo bridge

    c.save("jp-j09-electric-guitar-amp")


# ==============================================================================
# 3. jp-j09-synth-keyboard-st (48x32, 3x2, Class B)
# 경음부 신디사이저 키보드 (X스탠드 위 검은·은색 61건반 신디사이저·빛나는 LED 버튼·악보 받침·페달, NO people)
# ==============================================================================
def gen_synth_keyboard_st() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadows for X-stand base bars & sustain pedal
    c.shadow_rect(9, 27, 17, 30, pv[0], pv[1])
    c.shadow_rect(30, 27, 38, 30, pv[0], pv[1])
    c.shadow_oval(24.0, 28.8, 3.8, 1.8, pv[0], pv[1])

    # --- 1. Steel Double-Braced X-Frame Stand (y=20..29) ---
    # Rear X bars (darker steel for 3/4 depth offset)
    c.line(14, 20, 33, 27, sl[1])
    c.line(15, 20, 34, 27, sl[2])
    c.line(33, 20, 14, 27, sl[1])
    c.line(32, 20, 13, 27, sl[2])

    # Front X bars (brighter steel)
    c.line(12, 21, 34, 28, sl[4])
    c.line(13, 21, 35, 28, kr[1])
    c.line(35, 21, 13, 28, sl[4])
    c.line(34, 21, 12, 28, kr[1])

    # Central circular locking clutch hub (x=23..24, y=24..25)
    c.fill_rect(23, 24, 24, 25, kr[0])
    c.set(23, 24, sl[5])

    # Horizontal floor stabilizer feet with ribbed rubber end caps
    c.hline(10, 16, 28, sl[3])
    c.hline(10, 16, 29, kr[0])
    c.fill_rect(10, 28, 11, 29, kr[1])
    c.fill_rect(15, 28, 16, 29, kr[1])

    c.hline(31, 37, 28, sl[3])
    c.hline(31, 37, 29, kr[0])
    c.fill_rect(31, 28, 32, 29, kr[1])
    c.fill_rect(36, 28, 37, 29, kr[1])

    # --- 2. Sustain Damper Pedal on Floor (x=22..25, y=27..30) ---
    c.line(24, 21, 25, 27, kr[1])  # pedal cord up to synth jack
    c.fill_rect(22, 27, 25, 29, kr[1])
    c.stroke_rect(22, 27, 25, 29, kr[0])
    c.fill_rect(23, 28, 24, 30, sl[5])
    c.set(23, 29, sl[6])

    # --- 3. Sheet Music Stand & Open Band Score (x=17..30, y=3..11) ---
    c.fill_rect(17, 4, 30, 11, kr[1])
    c.stroke_rect(17, 4, 30, 11, kr[0])
    # Open 2-page white sheet music (x=18..29, y=3..10)
    c.fill_rect(18, 3, 23, 10, wh[6])
    c.fill_rect(24, 3, 29, 10, wh[5])
    c.vline(23, 3, 10, wh[3])  # center page fold
    for sy in (5, 7, 9):
        c.hline(19, 22, sy, sl[3])
        c.hline(25, 28, sy, sl[3])
    c.set(19, 4, kr[2])
    c.set(25, 4, rd[3])  # red rehearsal mark on score!

    # --- 4. Sleek Black & Silver 61-Key Synthesizer Body (x=4..43, y=11..21) ---
    # Outer chassis outline
    c.fill_rect(4, 11, 43, 21, kr[0])
    # Brushed silver side end-cheeks & top rear trim (3/4 top deck y=11..19, front lip y=20..21)
    c.fill_rect(5, 12, 7, 19, kr[2])
    c.vline(5, 12, 19, sl[4])
    c.fill_rect(41, 12, 42, 19, kr[2])
    c.vline(42, 12, 19, sl[3])

    # Left pitch-bend & modulation wheels (x=6..7, y=16..18)
    c.vline(6, 16, 18, kr[0])
    c.set(6, 17, sl[5])
    c.vline(7, 16, 18, kr[0])
    c.set(7, 16, rd[4])

    # Upper Synth Control Panel (x=8..40, y=12..15)
    c.fill_rect(8, 12, 40, 15, kr[2])
    c.hline(8, 40, 12, sl[4])  # brushed aluminum top bezel strip
    # Left section: rotary filter/envelope knobs & red LEDs
    for kx in (10, 12, 14, 16):
        c.set(kx, 13, sl[5])
        c.set(kx, 14, kr[0])
    c.set(10, 15, rd[4])
    c.set(13, 15, yl[4])
    c.set(16, 15, gr[4])

    # Center glowing cyan backlit LCD screen (x=20..27, y=13..14)
    c.fill_rect(19, 13, 28, 15, kr[0])
    c.fill_rect(20, 13, 27, 14, gl[5])
    c.hline(21, 25, 13, gl[6])
    c.set(22, 14, bl[2])
    c.set(24, 14, bl[2])
    c.set(26, 14, gl[4])

    # Right section: glowing patch bank LED pads & sliders
    c.set(30, 13, rd[4])
    c.set(32, 13, ora_col := P["orange"][4])
    c.set(34, 13, gr[4])
    c.set(36, 13, gl[5])
    for sx in (30, 32, 34, 36, 38):
        c.set(sx, 14, kr[0])
        c.set(sx, 15, sl[5])

    # --- 5. 61-Key Piano Keybed (x=8..40, y=16..19) ---
    for x in range(8, 41):
        # Ivory white keys with subtle vertical key gaps
        is_gap = (x - 8) % 2 == 1
        c.set(x, 16, wh[5] if not is_gap else wh[3])
        c.set(x, 17, wh[6] if not is_gap else wh[4])
        c.set(x, 18, wh[6] if not is_gap else wh[3])
        c.set(x, 19, wh[5] if not is_gap else wh[2])

    # Ebony black keys in authentic 2-3 octave groupings across keybed (y=16..17)
    black_key_offsets = [1, 3, 6, 8, 10, 13, 15, 18, 20, 22, 25, 27, 30]
    for off in black_key_offsets:
        bx = 8 + off
        if bx <= 39:
            c.set(bx, 16, kr[1])
            c.set(bx, 17, kr[0])

    # Front silver/dark chassis bevel (y=20..21)
    c.hline(5, 42, 20, sl[4])
    c.hline(8, 40, 20, kr[3])
    c.hline(5, 42, 21, kr[0])

    c.save("jp-j09-synth-keyboard-st")


# ==============================================================================
# 4. jp-j09-club-tea-table-k (48x32, 3x2, Class B)
# 경음부 부실 찻상과 케이크 (방과후 티타임 긴 탁자·꽃무늬 티포트·찻잔 4개·딸기 쇼트케이크 조각·악보 바인더, NO people)
# ==============================================================================
def gen_club_tea_table_k() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    pk = P["pink"]
    rd = P["red"]
    ora = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow underneath table & legs
    c.shadow_rect(4, 24, 43, 30, pv[0], pv[1])

    # --- 1. Wooden Table Legs (rear legs inset & darker, front legs lower & brighter) ---
    # Rear legs (y=21..26)
    c.fill_rect(8, 22, 9, 26, wd[1])
    c.vline(7, 22, 26, dw[0])
    c.fill_rect(38, 22, 39, 26, wd[1])
    c.vline(40, 22, 26, dw[0])

    # Front legs (y=22..29)
    for lx in (5, 40):
        c.fill_rect(lx, 22, lx + 2, 29, dw[0])
        c.vline(lx + 1, 22, 28, wd[4])
        c.vline(lx + 2, 22, 28, wd[2])
        c.hline(lx + 1, lx + 2, 29, dw[1])

    # --- 2. Cozy Long Honey-Oak Clubroom Table Top (x=3..44, y=7..22) ---
    # 13px deep 3/4 wood plank top (y=7..19), front bevel y=20, apron y=21..22
    for y in range(7, 20):
        for x in range(3, 45):
            if x in (3, 44) or y == 7:
                c.set(x, y, dw[0])
            else:
                col = cd[5] if (x + (y - 7) * 2 < 38) else cd[4]
                if (y - 7) in (4, 8):
                    col = fw[4] if col == cd[4] else cd[4]
                if (x + y * 7) % 17 == 0:
                    col = cd[3]
                c.set(x, y, col)
    c.hline(4, 42, 8, cd[6])
    c.vline(4, 8, 19, cd[6])
    # Front nosing bevel (y=20) & warm oak apron (y=21..22)
    c.set(3, 20, dw[0])
    c.set(44, 20, dw[0])
    c.hline(4, 43, 20, cd[6])
    c.stroke_rect(3, 21, 44, 22, dw[0])
    c.hline(4, 43, 21, wd[4])
    c.hline(4, 43, 22, wd[2])

    # --- 3. Sage-Teal Cloth Centerpiece Mat under Teapot (x=19..28, y=9..14) ---
    # Exposes warm honey-oak wood under the white teacups & cake plates for crisp contrast!
    md_pal = P["midori"]
    for y in range(9, 15):
        for x in range(19, 29):
            if x in (19, 28) or y in (9, 14):
                c.set(x, y, cr[5] if (x + y) % 2 == 0 else md_pal[4])
            else:
                c.set(x, y, md_pal[3] if (x + y < 35) else md_pal[2])

    # --- 4. Open Blue Band Score Binder on Left End (x=5..11, y=11..17) ---
    c.fill_rect(5, 11, 11, 17, bl[2])
    c.hline(5, 11, 17, bl[1])
    # Open white score pages
    c.fill_rect(6, 11, 8, 16, wh[6])
    c.fill_rect(9, 11, 10, 16, wh[5])
    c.vline(8, 11, 16, sl[3])  # ring binder spine
    c.hline(6, 7, 13, sl[2])
    c.hline(6, 7, 15, sl[2])
    c.hline(9, 10, 13, sl[2])
    c.hline(9, 10, 15, sl[2])

    # --- 5. Floral Porcelain Teapot (center-back x=19..28, y=6..13) ---
    # Dark outline silhouette behind white porcelain so it pops cleanly
    c.fill_ellipse(23.5, 10.2, 3.6, 3.0, wd[2])
    # Teapot spout (left) & handle (right)
    c.set(19, 9, wh[6])
    c.set(20, 10, wh[5])
    c.set(19, 10, wd[2])
    c.set(27, 9, wh[5])
    c.set(27, 11, wh[4])
    c.set(28, 10, wh[5])
    # Plump round porcelain body
    c.fill_ellipse(23.5, 10.1, 3.1, 2.6, wh[4])
    c.fill_ellipse(23.3, 9.7, 2.5, 2.1, wh[6])
    # Domed lid + pink rose knob
    c.hline(22, 25, 7, wh[6])
    c.set(23, 6, pk[3])
    c.set(24, 6, pk[4])
    # Hand-painted pink rosebud & green leaf motif on teapot belly
    c.set(23, 10, pk[3])
    c.set(24, 10, pk[4])
    c.set(22, 11, gr[4])
    c.set(25, 11, gr[3])

    # --- 6. Four Porcelain Teacups with Amber Darjeeling Tea ---
    cup_positions = [(14, 10), (13, 15), (33, 10), (34, 15)]
    for cx, cy in cup_positions:
        # Subtle warm contact shadow on oak tabletop
        c.hline(cx - 1, cx + 2, cy + 2, wd[3])
        # Crisp white saucer + teacup
        c.fill_rect(cx - 1, cy, cx + 2, cy + 1, wh[4])
        c.fill_rect(cx, cy - 1, cx + 1, cy + 1, wh[6])
        # Warm amber tea surface inside cup rim
        c.set(cx, cy - 1, wh[6])
        c.set(cx + 1, cy - 1, wh[5])
        c.set(cx, cy, ora[3])
        c.set(cx + 1, cy, ora[4])
        c.hline(cx, cx + 1, cy + 1, wh[6])
        c.set(cx + 2, cy, wh[5])  # tiny teacup handle

    # --- 7. Two Plates of Strawberry Shortcake Slices (x=17..22, y=14..18 & x=26..31, y=14..18) ---
    for px in (17, 26):
        # Plate contact rim on oak table
        c.hline(px, px + 5, 18, wd[3])
        # Crisp white round dessert plate
        c.fill_rect(px, 15, px + 5, 17, wh[4])
        c.fill_rect(px + 1, 15, px + 4, 17, wh[5])
        # Triangular sponge + whipped cream shortcake slice
        c.hline(px + 1, px + 4, 14, wh[6])   # fluffy white whipped cream top
        c.hline(px + 1, px + 4, 15, cr[4])   # golden sponge middle layer
        c.hline(px + 1, px + 4, 16, rd[4])   # strawberry jam & cream layer
        c.hline(px + 1, px + 4, 17, wh[6])   # lower plate rim
        # Bright red whole strawberry & green calyx perched on top!
        c.set(px + 2, 13, rd[3])
        c.set(px + 3, 13, rd[4])
        c.set(px + 2, 14, rd[4])
        c.set(px + 4, 13, gr[4])

    # Cute tin tea canister on far right of table (x=38..41, y=11..16)
    c.fill_rect(38, 12, 41, 16, pk[2])
    c.fill_rect(38, 12, 40, 15, pk[3])
    c.hline(38, 41, 11, yl[4])  # gold lid
    c.set(39, 13, wh[6])

    c.save("jp-j09-club-tea-table-k")


# ==============================================================================
# 5. jp-j09-pa-speaker-mixer (48x32, 3x2, Class B)
# 부실 PA 스피커와 마이크 스탠드 (검은 대형 PA 스피커 2통·보컬 붐 마이크 스탠드·소형 믹서)
# ==============================================================================
def gen_pa_speaker_mixer() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ib = P["ibushi"]
    wh = P["white"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    bl = P["blue"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 26, 15, 30, pv[0], pv[1])
    c.shadow_oval(19.0, 28.5, 4.0, 1.8, pv[0], pv[1])
    c.shadow_rect(22, 26, 32, 30, pv[0], pv[1])
    c.shadow_rect(33, 26, 45, 30, pv[0], pv[1])

    # --- Helper: Boxy 3/4 Black Clubroom PA Loudspeaker Cabinet (12x21px) ---
    def draw_pa_cabinet(x0: int, y0: int) -> None:
        x1 = x0 + 11
        # 5px 3/4 Top Plane (y0..y0+4), 1px bevel (y0+5)
        for y in range(y0, y0 + 5):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y == y0:
                    c.set(x, y, kr[0])
                else:
                    c.set(x, y, kr[3] if (x - x0 + (y - y0) * 2 < 9) else kr[2])
        c.hline(x0 + 1, x1 - 2, y0 + 1, kr[4])
        # Recessed top handle / pole socket detail
        c.fill_rect(x0 + 4, y0 + 2, x0 + 7, y0 + 3, kr[1])
        c.set(x0 + 5, y0 + 2, kr[0])
        # 1px front bevel highlight
        c.set(x0, y0 + 5, kr[0])
        c.hline(x0 + 1, x1 - 1, y0 + 5, kr[4])
        c.set(x1, y0 + 5, kr[0])

        # Front Baffle & Mesh Grille (y0+6..y0+20)
        c.fill_rect(x0, y0 + 6, x1, y0 + 20, kr[0])
        c.stroke_rect(x0 + 1, y0 + 6, x1 - 1, y0 + 19, kr[2])
        # Steel corner protectors
        for cx, cy in ((x0, y0 + 6), (x1, y0 + 6), (x0, y0 + 20), (x1, y0 + 20)):
            c.set(cx, cy, kr[3])

        # Interior acoustic grille mesh (x0+2..x1-2, y0+7..y0+18)
        for y in range(y0 + 7, y0 + 19):
            for x in range(x0 + 2, x1 - 1):
                c.set(x, y, ib[1] if (x + y) % 2 == 0 else kr[1])

        # Upper High-Frequency Compression Horn Flare (y0+7..y0+9)
        c.fill_rect(x0 + 3, y0 + 7, x0 + 8, y0 + 9, kr[0])
        c.hline(x0 + 4, x0 + 7, y0 + 8, kr[2])
        c.fill_rect(x0 + 5, y0 + 8, x0 + 6, y0 + 8, sl[4])

        # Lower 12" Round Woofer Cone Silhouette (cx=x0+5.5, cy=y0+14.5)
        c.fill_ellipse(x0 + 5.5, y0 + 14.5, 3.4, 3.4, kr[0])
        c.fill_ellipse(x0 + 5.5, y0 + 14.5, 2.5, 2.5, kr[2])
        c.fill_rect(x0 + 5, y0 + 14, x0 + 6, y0 + 15, sl[3])  # center dust cap
        c.set(x0 + 5, y0 + 14, sl[5])

        # Tiny silver PA logo badge at bottom-right of grille
        c.set(x1 - 2, y0 + 18, wh[5])
        c.set(x1 - 3, y0 + 18, sl[4])

    draw_pa_cabinet(3, 8)
    draw_pa_cabinet(33, 8)

    # --- 2. Vocal Boom Microphone Stand (x=16..24, y=3..29) ---
    # Splayed tripod base (x=16..22, y=26..29)
    c.line(19, 25, 16, 29, kr[2])
    c.line(19, 25, 22, 29, kr[1])
    c.vline(19, 25, 29, kr[3])
    c.set(16, 29, kr[0])
    c.set(22, 29, kr[0])
    # Vertical chrome/black stand pole (x=19, y=7..25)
    for y in range(7, 26):
        c.set(19, y, sl[4] if y < 16 else kr[2])
        if y % 4 == 0:
            c.set(18, y, kr[0])  # wrapped XLR mic cable spiral!
    c.fill_rect(18, 15, 19, 16, kr[0])  # height clutch knob
    # Angled diagonal boom arm (x=17..23, y=4..9)
    c.line(17, 9, 23, 4, sl[5])
    c.set(16, 10, kr[1])  # boom counterweight knob
    c.fill_rect(18, 7, 19, 8, kr[0])  # boom swivel pivot
    # Dynamic Vocal Microphone at boom tip (x=22..24, y=3..5)
    c.set(22, 5, kr[1])
    c.set(23, 4, kr[2])
    c.fill_rect(23, 3, 24, 4, sl[5])
    c.set(24, 3, wh[6])  # gleaming silver mesh mic grille!

    # --- 3. Compact 8-Channel Table Mixer on Utility Stand (x=23..31, y=14..29) ---
    # Black steel utility table legs & lower cable shelf
    c.vline(23, 21, 29, kr[1])
    c.vline(24, 21, 29, kr[2])
    c.vline(30, 21, 29, kr[2])
    c.vline(31, 21, 29, kr[0])
    c.hline(24, 30, 25, kr[1])  # lower shelf bar
    # Coiled XLR snake cable on lower shelf
    c.hline(25, 28, 24, kr[2])
    c.set(26, 24, sl[4])

    # 3/4 Angled Compact Audio Mixer Console (x=22..31, y=14..21)
    c.fill_rect(22, 14, 31, 21, kr[0])
    c.fill_rect(23, 15, 30, 19, kr[2])
    c.vline(23, 15, 19, sl[3])  # side cheek trim
    c.vline(30, 15, 19, kr[1])
    # Top row: XLR input jacks
    for mx in (24, 26, 28):
        c.set(mx, 15, sl[5])
    # EQ / Aux knobs (blue & red)
    c.set(24, 16, bl[4])
    c.set(25, 16, bl[4])
    c.set(26, 16, rd[4])
    c.set(27, 16, bl[4])
    # Channel faders (white caps at y=18..19)
    c.set(24, 18, wh[6])
    c.set(25, 19, wh[5])
    c.set(26, 18, wh[6])
    c.set(27, 18, rd[4])  # red master fader!
    # Stereo LED VU meter bar on right (x=29, y=16..19)
    c.set(29, 16, rd[4])
    c.set(29, 17, yl[4])
    c.set(29, 18, gr[4])
    c.set(29, 19, gr[5])
    # Front bevel & chassis lip (y=20..21)
    c.hline(23, 30, 20, sl[4])
    c.hline(23, 30, 21, kr[0])

    c.save("jp-j09-pa-speaker-mixer")


# ==============================================================================
# 6. jp-j09-brass-band-tuba-s (48x32, 3x2, Class B)
# 취주악부 금관악기 거치대 (반짝이는 금빛 튜바·알토 색소폰·트럼펫과 검은 보면대)
# ==============================================================================
def gen_brass_band_tuba_s() -> None:
    c = Canvas(48, 32)
    yl = P["yellow"]
    ora = P["orange"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(10.0, 28.5, 7.0, 2.2, pv[0], pv[1])
    c.shadow_rect(18, 25, 33, 30, pv[0], pv[1])
    c.shadow_oval(40.0, 28.5, 5.0, 2.0, pv[0], pv[1])

    # --- 1. Left: Gleaming Golden Concert Tuba on Cradle Stand (x=3..16, y=4..29) ---
    # Black padded steel tuba display cradle stand (x=5..15, y=24..29)
    c.line(7, 25, 5, 29, kr[2])
    c.line(13, 25, 15, 29, kr[1])
    c.hline(5, 15, 28, kr[1])
    c.hline(6, 14, 25, kr[0])
    c.set(5, 29, kr[0])
    c.set(15, 29, kr[0])

    # Outer thick golden brass tuba loop (x=5..15, y=11..26)
    c.fill_ellipse(10.0, 19.0, 5.5, 7.2, ora[1])
    c.fill_ellipse(10.0, 19.0, 4.6, 6.3, yl[3])
    c.fill_ellipse(9.5, 18.5, 3.8, 5.4, yl[4])
    # Hollow center / inner brass tubing coils & valve cluster
    c.fill_rect(8, 15, 12, 22, ora[1])
    # Inner secondary brass loop
    c.stroke_rect(8, 15, 12, 22, yl[3])
    c.vline(8, 16, 21, yl[5])  # bright specular brass tube highlight
    c.vline(6, 15, 22, yl[5])  # outer left bow specular highlight
    c.hline(8, 12, 24, yl[4])  # bottom bow shine
    # 4 Silver rotary/piston valves & pearl buttons in center (x=9..12, y=17..20)
    for vx in (9, 10, 11):
        c.set(vx, 18, sl[5])
        c.set(vx, 19, wh[6])
    # Silver mouthpiece leadpipe sticking out to right
    c.hline(13, 15, 16, sl[5])

    # Wide flaring 3/4 Tuba Bell at Top (x=4..15, y=4..11)
    # Tapered bell throat connecting down into left loop (x=5..12, y=9..14)
    for ty in range(9, 15):
        c.hline(5, 11, ty, yl[3])
        c.set(5, ty, ora[1])
        c.set(6, ty, yl[5])
        c.set(11, ty, ora[2])
    # Flared 3/4 oval bell mouth (cx=9.5, cy=7.0, rx=5.5, ry=2.8)
    c.fill_ellipse(9.5, 7.0, 5.6, 2.9, ora[1])
    c.fill_ellipse(9.5, 6.9, 4.9, 2.2, yl[4])
    # Deep warm bronze interior throat inside bell
    c.fill_ellipse(9.5, 7.1, 3.6, 1.4, ora[2])
    c.fill_ellipse(9.8, 7.3, 2.2, 0.9, ora[0])
    # Bright gold specular rim & gleam along upper-left bell flare
    c.hline(6, 12, 5, yl[5])
    c.set(7, 5, wh[6])
    c.hline(6, 11, 9, yl[5])

    # --- 2. Center: Wooden Brass-Club Rack with Alto Saxophone & Trumpet (x=18..33, y=10..29) ---
    # 3/4 Oak Instrument Stand Platform Base (x=18..33, y=23..29)
    _draw_top_plane(c, 18, 23, 33, 27, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1], grain=True)
    c.fill_rect(18, 28, 33, 29, dw[0])
    c.hline(19, 32, 28, wd[3])
    # Red velvet instrument cushion strip on platform top
    c.hline(20, 31, 25, rd[2])
    c.hline(20, 30, 24, rd[3])

    # Vertical rack upright post for trumpet cradle (x=27..32, y=14..24)
    c.vline(29, 15, 24, kr[1])
    c.vline(30, 15, 24, kr[0])

    # A) Curved Golden Alto Saxophone on Left Peg (x=19..25, y=10..25)
    c.vline(22, 20, 25, kr[1])  # sax stand cradle yoke
    # Gooseneck & black ebonite mouthpiece at top (x=19..22, y=10..12)
    c.set(19, 11, kr[0])  # black mouthpiece
    c.set(20, 10, yl[4])
    c.set(21, 10, yl[5])
    c.set(21, 11, yl[3])
    # Descending golden sax body tube (x=20..22, y=12..23)
    for sy in range(12, 24):
        c.set(20, sy, ora[1])
        c.set(21, sy, yl[5] if sy % 2 == 0 else yl[4])
        c.set(22, sy, wh[5] if sy in (14, 16, 18) else ora[2])  # mother-of-pearl key touches!
    # Bottom bow & upturned sax bell on right (x=21..25, y=18..24)
    c.fill_rect(21, 23, 24, 24, yl[3])
    c.set(22, 24, yl[5])
    c.fill_rect(23, 19, 25, 23, yl[4])
    c.vline(25, 19, 23, ora[2])
    # Flared sax bell opening at y=18..19
    c.hline(23, 25, 18, yl[5])
    c.set(24, 19, ora[1])
    c.set(23, 18, wh[6])

    # B) Gleaming Brass Concert Trumpet Mounted Horizontally on Upper Cradle (x=25..34, y=11..17)
    # Silver mouthpiece (x=25, y=14), sleek horizontal leadpipe (y=14), hollow tuning loop (y=16), flared bell (x=32..34)
    c.set(25, 14, sl[6])  # silver mouthpiece
    c.hline(26, 32, 14, yl[5])  # gleaming top brass leadpipe
    c.set(27, 15, ora[2])       # front loop bend
    c.set(31, 15, ora[2])       # rear loop bend
    c.hline(27, 31, 16, yl[3])  # lower tuning slide tube (leaving hollow gap at x=28..30, y=15!)
    # 3 silver piston valves sticking up cleanly at x=28..30, y=12..13
    for vx in (28, 29, 30):
        c.set(vx, 12, wh[6])
        c.set(vx, 13, sl[4])
    # Flared golden trumpet bell on right (x=32..34, y=12..16)
    c.vline(32, 13, 15, yl[4])
    c.vline(33, 12, 16, yl[5])
    c.set(33, 13, wh[6])
    c.vline(34, 12, 16, ora[2])
    c.set(34, 14, ora[0])

    # --- 3. Right: Black Concert Music Stand with Brass Band Score (x=35..45, y=7..29) ---
    # Tripod base (y=25..29)
    c.line(40, 25, 36, 29, kr[2])
    c.line(40, 25, 44, 29, kr[1])
    c.vline(40, 16, 29, kr[2])
    c.vline(41, 16, 25, kr[0])
    c.set(40, 19, sl[5])  # chrome height collar
    c.set(36, 29, kr[0])
    c.set(44, 29, kr[0])
    # Tilted black desk + 2-page white concert score (x=35..45, y=7..15)
    c.fill_rect(35, 8, 45, 15, kr[0])
    c.fill_rect(36, 7, 39, 13, wh[6])
    c.fill_rect(41, 7, 44, 13, wh[5])
    c.vline(40, 7, 13, wh[3])
    for sy in (9, 11):
        c.hline(37, 39, sy, sl[3])
        c.hline(41, 43, sy, sl[3])
    # Protruding 3/4 lower lip ledge of music stand (y=14..15)
    c.hline(35, 45, 14, kr[3])
    c.hline(35, 45, 15, kr[1])

    c.save("jp-j09-brass-band-tuba-s")


# ==============================================================================
# 7. jp-j09-music-stand-row (48x32, 3x2, Class B)
# 악보 펼쳐진 보면대 3열 (나란히 놓인 검은 접이식 철제 보면대 3개와 흰 오케스트라 악보)
# ==============================================================================
def gen_music_stand_row() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    pv = P["pavement"]

    centers = [9, 24, 39]

    for idx, cx in enumerate(centers):
        # Ground contact shadow for each folding tripod base
        c.shadow_oval(float(cx), 28.6, 5.2, 1.9, pv[0], pv[1])

        # --- 1. Splayed Steel Tripod Legs (y=24..29) ---
        # Back leg (short, recessed darker steel)
        c.line(cx, 24, cx - 2, 26, kr[1])
        c.line(cx, 24, cx + 2, 26, kr[1])
        # Front-left & front-right folding legs
        c.line(cx, 24, cx - 4, 29, kr[3])
        c.line(cx, 25, cx - 3, 29, kr[1])
        c.line(cx, 24, cx + 4, 29, kr[2])
        c.line(cx, 25, cx + 3, 29, kr[0])
        # Rubber feet tips
        c.set(cx - 4, 29, kr[0])
        c.set(cx + 4, 29, kr[0])
        c.set(cx, 28, kr[0])

        # --- 2. Telescoping Vertical Tube & Chrome Collar (y=15..25) ---
        c.vline(cx, 15, 25, kr[2])
        c.vline(cx + 1, 15, 24, kr[0])
        # Chrome inner upper shaft & tightening clutch
        c.set(cx, 16, sl[5])
        c.set(cx, 17, sl[4])
        c.fill_rect(cx - 1, 18, cx + 1, 19, kr[0])
        c.set(cx - 1, 18, kr[3])

        # --- 3. Tilted Black Folding Desk & Open 2-Page Orchestral Score (y=6..15) ---
        x1, x2 = cx - 6, cx + 6
        c.fill_rect(x1, 7, x2, 15, kr[0])
        c.hline(x1 + 1, x2 - 1, 7, kr[3])  # upper desk frame rim

        # Open white orchestral sheet music pages (x=cx-5..cx+5, y=6..13)
        c.fill_rect(cx - 5, 6, cx - 1, 13, wh[6])
        c.fill_rect(cx + 1, 6, cx + 5, 13, wh[5])
        c.vline(cx, 6, 13, wh[3])  # center binding crease

        # Crisp dark musical staves & measure notation
        for sy in (8, 10, 12):
            c.hline(cx - 4, cx - 2, sy, sl[3])
            c.hline(cx + 2, cx + 4, sy, sl[3])
        c.set(cx - 4, 7, kr[2])  # title/clef header

        # Subtle natural per-stand variation so the trio feels alive, not stamped!
        if idx == 0:
            # Blue sticky index tab on right page + yellow pencil on lip
            c.set(cx + 5, 8, bl[4])
        elif idx == 1:
            # Red rehearsal mark + white conductor baton/pencil on lip
            c.set(cx + 2, 7, rd[4])
            c.set(cx + 5, 6, wh[4])  # slight page corner curl
        else:
            # Pink/red bookmark tab at top
            c.set(cx - 3, 6, rd[3])
            c.set(cx + 5, 10, yl[4])

        # 3/4 Protruding Lower Lip Shelf of Music Stand (y=14..15)
        c.hline(x1, x2, 14, kr[3])
        c.hline(x1 + 1, x2 - 2, 14, kr[4])
        if idx == 0:
            c.hline(cx - 2, cx + 1, 14, yl[4])  # yellow pencil resting on shelf!
        elif idx == 1:
            c.hline(cx - 1, cx + 3, 14, wh[6])  # conductor baton / pencil
        c.hline(x1, x2, 15, kr[0])
        c.hline(x1 + 1, x2 - 1, 15, kr[1])

    c.save("jp-j09-music-stand-row")


# ==============================================================================
# 8. jp-j09-guitar-cases-pile (32x32, 2x2, Class B)
# 기타 하드·소프트 케이스 더미 (부실 벽에 기댄 검정/트위드 기타 하드케이스와 소프트백 3개)
# ==============================================================================
def gen_guitar_cases_pile() -> None:
    c = Canvas(32, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cr = P["cream"]
    st = P["straw"]
    wd = P["wood"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow across the 3 leaning cases
    c.shadow_rect(2, 26, 30, 30, pv[0], pv[1])

    # --- 1. Left: Vintage Rectangular Tweed Hardshell Case (x=3..12, y=5..28) ---
    # 3/4 Top thickness cap (y=5..8) + left side gusset (x=3..4) + tweed front face (x=5..12)
    # Brown stitched leather top end-cap (y=5..8)
    for y in range(5, 8):
        for x in range(3, 13):
            if x in (3, 12) or y == 5:
                c.set(x, y, dw[0])
            else:
                c.set(x, y, wd[4] if x < 10 else wd[3])
    c.hline(4, 11, 8, wd[5])  # front bevel of top leather cap

    # Left side 3/4 thickness gusset (x=3..4, y=9..28) & tweed front face (x=5..12, y=9..28)
    for y in range(9, 29):
        c.set(3, y, dw[0])
        c.set(12, y, dw[0])
        if y >= 26:
            # Bottom brown leather end-cap
            c.set(4, y, wd[2])
            for x in range(5, 12):
                c.set(x, y, wd[3] if y < 28 else dw[0])
        else:
            # Side tweed thickness
            c.set(4, y, st[2] if y % 2 == 0 else st[1])
            # Diagonal woven golden-tan tweed fabric front!
            for x in range(5, 12):
                c.set(x, y, cr[4] if (x + y) % 2 == 0 else st[3])
    # Brass latches & side brown leather carry handle
    c.set(4, 12, yl[4])
    c.set(4, 22, yl[4])
    c.vline(2, 15, 19, wd[2])  # side leather handle loop
    c.set(3, 15, yl[4])
    c.set(3, 19, yl[4])
    # Brass corner studs
    c.set(5, 8, yl[5])
    c.set(11, 8, yl[4])
    c.set(5, 27, yl[4])

    # --- 2. Center: Molded Black Hardshell Guitar Case with Band Stickers (x=10..21, y=3..29) ---
    case_rows = {
        3: (14, 17),
        4: (13, 18),
        5: (13, 18),
        6: (13, 18),
        7: (13, 18),
        8: (14, 17),
        9: (14, 17),
        10: (14, 17),
        11: (14, 17),
        12: (14, 17),
        13: (13, 18),
        14: (12, 19),
        15: (11, 20),
        16: (11, 20),
        17: (12, 19),  # waist
        18: (11, 20),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (10, 21),
        24: (10, 21),
        25: (10, 21),
        26: (10, 21),
        27: (11, 20),
        28: (11, 20),
        29: (13, 18),
    }
    for y, (x1, x2) in case_rows.items():
        for x in range(x1, x2 + 1):
            if x == x2 or y == 29 or (y == 3):
                c.set(x, y, kr[0])
            elif x == x1:
                # 3/4 left side thickness rim + aluminum valance strip!
                c.set(x, y, kr[1])
            elif x == x1 + 1:
                c.set(x, y, sl[4] if y % 4 != 0 else sl[5])  # chrome valance edge & latches!
            else:
                c.set(x, y, kr[2] if (x + y < 35) else kr[1])
    # Top 3/4 dome highlight on headstock cap
    c.hline(14, 16, 4, kr[4])
    # Molded carry handle on waist right
    c.vline(20, 15, 18, kr[3])
    # Chrome latches along left valance
    c.set(12, 15, wh[6])
    c.set(11, 23, wh[6])
    # Colorful high-school rock band stickers on the black hardshell bout!
    c.fill_rect(14, 19, 16, 20, rd[4])  # red rock logo sticker
    c.set(15, 19, wh[6])
    c.fill_rect(16, 22, 18, 23, yl[4])  # yellow lightning sticker
    c.set(17, 22, yl[5])
    c.fill_rect(13, 24, 15, 25, bl[4])  # blue band pass sticker
    c.set(14, 24, wh[5])

    # --- 3. Right: Padded Navy Cordura Soft Gig-Bag Leaning Right (x=20..29, y=6..29) ---
    bag_rows = {
        6: (23, 25),
        7: (22, 26),
        8: (22, 26),
        9: (22, 26),
        10: (23, 26),
        11: (23, 26),
        12: (23, 26),
        13: (23, 26),
        14: (22, 27),
        15: (21, 28),
        16: (21, 28),
        17: (22, 28),
        18: (21, 29),
        19: (20, 29),
        20: (20, 29),
        21: (20, 29),
        22: (20, 29),
        23: (20, 29),
        24: (20, 29),
        25: (20, 29),
        26: (20, 29),
        27: (21, 28),
        28: (22, 28),
        29: (23, 26),
    }
    for y, (x1, x2) in bag_rows.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (6, 29):
                c.set(x, y, nv[0])
            elif x == x1 + 1:
                # 3/4 side gusset + silver zipper track!
                c.set(x, y, sl[4] if y % 2 == 0 else nv[2])
            else:
                c.set(x, y, nv[3] if (x + y < 44) else nv[2])
    # Top highlight & hanging loop
    c.hline(23, 25, 7, nv[4])
    # Front padded sheet-music zipper pocket (x=22..27, y=19..26)
    c.fill_rect(22, 19, 27, 26, nv[1])
    c.fill_rect(23, 20, 27, 25, nv[3])
    c.hline(23, 27, 20, sl[5])  # pocket horizontal zipper!
    c.set(26, 20, wh[6])        # zipper pull tab
    # Tan/orange reflective trim stripe & brand patch on gig-bag pocket
    c.hline(23, 27, 23, P["orange"][4])
    c.fill_rect(24, 15, 25, 16, wh[5])

    c.save("jp-j09-guitar-cases-pile")


# ==============================================================================
# 9. jp-j09-metronome-tuner-tb (32x32, 2x2, Class B)
# 악기 정비 책상과 메트로놈 (피라미드 나무 메트로놈·말린 앰프 케이블·튜너 페달·여분 기타줄)
# ==============================================================================
def gen_metronome_tuner_tb() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    mp = P["maple"]
    cr = P["cream"]
    yl = P["yellow"]
    ora = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow underneath desk
    c.shadow_rect(3, 25, 28, 30, pv[0], pv[1])

    # --- 1. Wooden Side Desk Legs & Stretcher Bar (y=21..29) ---
    # Rear legs (inset & darker, ending y=26)
    c.fill_rect(6, 22, 7, 26, wd[1])
    c.vline(5, 22, 26, dw[0])
    c.fill_rect(24, 22, 25, 26, wd[1])
    c.vline(26, 22, 26, dw[0])
    # Side stretcher bars connecting front & back legs
    c.hline(5, 7, 25, wd[2])
    c.hline(24, 26, 25, wd[2])
    # Front legs (y=22..29)
    for lx in (4, 25):
        c.fill_rect(lx, 22, lx + 2, 29, dw[0])
        c.vline(lx + 1, 22, 28, wd[4])
        c.vline(lx + 2, 22, 28, wd[2])

    # --- 2. 3/4 Music-Room Wooden Side Desk Top & Drawer Apron (x=3..28, y=10..23) ---
    _draw_top_plane(c, 3, 10, 28, 20, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1], grain=True)
    # Front drawer apron (y=21..23)
    c.fill_rect(3, 21, 28, 23, dw[0])
    c.fill_rect(4, 21, 27, 22, wd[3])
    # Recessed center maintenance drawer face & brass pull knob
    c.stroke_rect(9, 21, 22, 23, dw[1])
    c.hline(10, 21, 22, wd[4])
    c.fill_rect(15, 22, 16, 22, yl[4])

    # --- 3. Classic Wooden Pyramid Metronome (left-rear x=6..13, y=3..15) ---
    # Tapered mahogany pyramid body with 3/4 left lit bevel & front tempo face
    pyr_rows = {
        3: (9, 10),
        4: (9, 10),
        5: (8, 11),
        6: (8, 11),
        7: (8, 11),
        8: (7, 12),
        9: (7, 12),
        10: (7, 12),
        11: (6, 13),
        12: (6, 13),
        13: (6, 13),
        14: (6, 13),
        15: (6, 13),
    }
    for y, (x1, x2) in pyr_rows.items():
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (3, 15):
                c.set(x, y, dw[0])
            elif x == x1 + 1:
                c.set(x, y, mp[4])  # warm mahogany highlight bevel
            else:
                c.set(x, y, mp[3] if y < 13 else mp[2])
    # Top brass cap tip
    c.hline(9, 10, 4, yl[4])
    # Recessed brass/cream tempo scale plate (x=8..11, y=6..12)
    c.fill_rect(9, 6, 10, 12, cr[5])
    for ty in (7, 9, 11):
        c.set(9, ty, wd[2])
    # Wooden lower wind-up base & brass key on right side (y=13..14)
    c.hline(7, 12, 13, mp[4])
    c.hline(7, 12, 14, mp[2])
    c.set(14, 13, yl[4])  # brass winding key!
    # Angled swinging silver pendulum rod + sliding golden trapezoid weight!
    c.line(9, 12, 12, 5, sl[6])
    c.fill_rect(10, 7, 11, 8, yl[4])
    c.set(10, 7, yl[5])

    # --- 4. Chromatic Tuner Pedal Stompbox (center x=14..18, y=11..16) ---
    c.fill_rect(14, 11, 18, 16, kr[0])
    c.fill_rect(15, 11, 17, 15, cw[4])
    c.set(15, 11, cw[5])
    # Dark tuner LED meter window with bright green "in-tune" center LED!
    c.fill_rect(15, 12, 17, 13, kr[0])
    c.set(16, 12, gr[5])
    c.set(15, 13, gr[3])
    c.set(17, 13, gr[3])
    # Chrome footswitch button at front of pedal
    c.set(16, 15, sl[5])

    # --- 5. Coiled Black Amp Patch Cable (right x=19..26, y=12..18) ---
    c.fill_ellipse(22.5, 15.0, 3.3, 2.3, kr[0])
    c.fill_ellipse(22.5, 15.0, 2.5, 1.5, kr[2])
    # Hollow desk wood showing through center of cable coil!
    c.fill_rect(22, 15, 23, 15, cd[4])
    c.hline(21, 24, 13, kr[3])  # upper cable sheen
    # Two gleaming 1/4" chrome & gold jack plugs resting at coil ends
    c.set(19, 16, sl[5])
    c.set(18, 16, yl[4])
    c.set(25, 17, sl[5])
    c.set(26, 17, yl[4])

    # --- 6. Extra Guitar String Packet & String Winder (front-left x=7..12, y=16..18) ---
    c.fill_rect(7, 16, 11, 18, ora[4])
    c.hline(7, 11, 16, ora[5])
    c.fill_rect(8, 17, 10, 17, wh[6])  # label band
    c.set(12, 17, bl[4])               # blue guitar pick / peg winder beside strings!

    c.save("jp-j09-metronome-tuner-tb")


# ==============================================================================
# 10. jp-j09-soundproof-wall-p (48x48, 3x3, Class A)
# 음악실 방음 타공판 벽과 포스터 (크림색 타공 방음벽·라이브 공연 밴드 포스터·작곡가 초상 액자·원형 시계)
# ==============================================================================
def gen_soundproof_wall_p() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]
    ora = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow underneath thick acoustic wall unit
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A 3/4 Top Wooden Acoustic Wall Crown Cap (x=3..44, y=3..10, 6px top plane!) ---
    _draw_top_plane(c, 3, 3, 44, 10, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)

    # --- 2. Outer Vertical Oak Frame Pillars (x=3..5 and x=42..44, y=10..41) ---
    for y in range(10, 42):
        # Left wood frame post
        c.set(3, y, dw[0])
        c.set(4, y, cd[4] if y > 11 else wd[2])
        c.set(5, y, wd[3])
        # Right wood frame post
        c.set(42, y, wd[3])
        c.set(43, y, wd[2])
        c.set(44, y, dw[0])

    # --- 3. Cream Perforated Acoustic Board Face (x=6..41, y=11..39) ---
    for y in range(11, 40):
        for x in range(6, 42):
            # Panel vertical join grooves at x=18 and x=30
            if x in (18, 30):
                c.set(x, y, kn[1])
                continue
            if x in (19, 31):
                c.set(x, y, cr[6] if y > 12 else cr[4])
                continue
            # Top under-crown shadow strip
            if y == 11:
                c.set(x, y, cr[2])
                continue
            # Regular perforated acoustic hole pattern (every 2px)
            is_hole = (x % 2 == 1) and (y % 2 == 1)
            if is_hole:
                c.set(x, y, cr[2] if (x + y < 58) else kn[2])
            else:
                c.set(x, y, cr[5] if (x + y < 56) else cr[4])

    # --- 4. 3/4 Protruding Wooden Baseboard Skirting Plinth (x=3..44, y=40..44) ---
    c.set(3, 40, dw[0])
    c.set(44, 40, dw[0])
    c.hline(4, 43, 40, cd[5])  # top ledge of baseboard
    c.set(3, 41, dw[0])
    c.set(44, 41, dw[0])
    c.hline(4, 43, 41, cd[6])  # front bevel of baseboard
    for y in range(42, 45):
        for x in range(3, 45):
            if x in (3, 44) or y == 44:
                c.set(x, y, dw[0])
            else:
                c.set(x, y, wd[3] if y == 42 else wd[2])

    # --- 5. Framed Classical Composer Portrait on Left Panel (x=7..16, y=14..26) ---
    # 1px drop shadow on pegboard
    c.vline(17, 15, 27, cr[2])
    c.hline(8, 17, 27, cr[2])
    # Ornate dark-wood + gold inner molding frame
    c.fill_rect(7, 14, 16, 26, dw[0])
    c.stroke_rect(8, 15, 15, 25, yl[3])
    c.set(8, 15, yl[5])
    # Moody classical oil portrait backdrop
    c.fill_rect(9, 16, 14, 24, nv[1])
    # Classical composer bust (Beethoven/Bach wavy silver wig, face, white cravat, dark coat)
    c.fill_rect(10, 17, 13, 20, sl[5])  # voluminous wavy grey-silver hair
    c.set(10, 17, wh[5])
    c.set(13, 18, sl[3])
    c.fill_rect(11, 18, 12, 20, kn[3])  # composer face
    c.set(11, 18, kn[4])
    c.fill_rect(10, 21, 13, 24, kr[1])  # dark period frock coat
    c.fill_rect(11, 21, 12, 22, wh[6])  # crisp white cravat!
    c.set(11, 23, rd[3])                # crimson scarf accent
    # Tiny brass nameplate centered under portrait
    c.hline(10, 13, 25, yl[5])

    # Small yellow club rehearsal schedule memo below portrait (x=8..15, y=29..36)
    c.fill_rect(8, 29, 15, 36, yl[4])
    c.hline(8, 15, 29, yl[5])
    c.vline(16, 30, 36, cr[2])
    c.set(11, 29, rd[4])  # red thumbtack
    for my in (31, 33, 35):
        c.hline(9, 14, my, wd[3])

    # --- 6. Round Music-Room Wall Clock on Center Panel Top (cx=24.0, cy=16.5, r=4.2) ---
    c.fill_ellipse(24.3, 17.0, 4.3, 4.3, cr[2])  # drop shadow
    c.fill_ellipse(24.0, 16.5, 4.2, 4.2, kr[1])  # outer dark-silver bezel
    c.fill_ellipse(23.8, 16.3, 3.8, 3.8, sl[4])
    c.fill_ellipse(24.0, 16.5, 3.1, 3.1, wh[6])  # white dial face
    # Cardinal hour ticks & crisp 4:00 PM after-school club hands
    c.set(24, 14, sl[3])
    c.set(24, 19, sl[3])
    c.set(21, 16, sl[3])
    c.set(27, 16, sl[3])
    c.vline(24, 14, 16, kr[0])  # minute hand at 12
    c.set(25, 17, kr[0])        # hour hand pointing toward 4
    c.set(26, 17, kr[1])
    c.set(23, 18, rd[3])        # delicate red second hand

    # --- 7. Pastel School Festival Band Flyer on Center Panel Bottom (x=20..28, y=24..36) ---
    c.vline(29, 25, 37, cr[2])
    c.hline(21, 29, 37, cr[2])
    c.fill_rect(20, 24, 28, 36, wh[6])
    c.fill_rect(20, 24, 28, 26, pk[3])  # pink header banner
    c.hline(21, 27, 25, wh[6])
    # Sky-blue graphic circle & mini musical note illustration
    c.fill_rect(21, 28, 27, 32, gl[5])
    c.fill_rect(22, 29, 26, 31, gl[6])
    c.set(24, 29, pk[2])
    c.set(24, 30, pk[2])
    c.set(23, 31, pk[2])
    c.hline(21, 27, 34, bl[3])
    c.hline(21, 25, 35, sl[3])
    # Corner magnets
    c.set(20, 24, bl[4])
    c.set(28, 24, bl[4])

    # --- 8. Bold Live-Concert Rock Band Poster on Right Panel (x=31..40, y=14..30) ---
    c.vline(41, 15, 31, cr[2])
    c.hline(32, 41, 31, cr[2])
    c.fill_rect(31, 14, 40, 30, nv[0])
    # Fiery crimson-orange LIVE header block
    c.fill_rect(32, 15, 39, 17, rd[3])
    c.hline(33, 38, 16, yl[5])
    # Diagonal electric guitar & golden lightning bolt artwork
    c.line(33, 25, 38, 19, yl[5])
    c.line(33, 26, 35, 24, rd[4])  # red guitar body silhouette on poster
    c.fill_rect(33, 24, 35, 26, rd[4])
    c.set(34, 25, wh[6])
    c.set(37, 22, gl[5])
    c.set(38, 23, gl[6])
    # White concert tour dates / venue text bars at bottom
    c.hline(32, 39, 28, wh[6])
    c.hline(33, 37, 29, ora[4])
    # Red pushpins at top corners
    c.set(31, 14, rd[4])
    c.set(40, 14, rd[4])

    c.save("jp-j09-soundproof-wall-p")


ITEMS = [
    ("jp-j09-band-drum-kit", 3, 2, "B"),
    ("jp-j09-electric-guitar-amp", 2, 2, "B"),
    ("jp-j09-synth-keyboard-st", 3, 2, "B"),
    ("jp-j09-club-tea-table-k", 3, 2, "B"),
    ("jp-j09-pa-speaker-mixer", 3, 2, "B"),
    ("jp-j09-brass-band-tuba-s", 3, 2, "B"),
    ("jp-j09-music-stand-row", 3, 2, "B"),
    ("jp-j09-guitar-cases-pile", 2, 2, "B"),
    ("jp-j09-metronome-tuner-tb", 2, 2, "B"),
    ("jp-j09-soundproof-wall-p", 3, 3, "A"),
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
        "J09 Japanese School Light Music Club, Brass Band & Music Room - Batch j09_b01 (4x QA + 1x | fable-city.json)",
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
    gen_band_drum_kit()
    gen_electric_guitar_amp()
    gen_synth_keyboard_st()
    gen_club_tea_table_k()
    gen_pa_speaker_mixer()
    gen_brass_band_tuba_s()
    gen_music_stand_row()
    gen_guitar_cases_pile()
    gen_metronome_tuner_tb()
    gen_soundproof_wall_p()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
