#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Shrine & Temple Objects — J03 (j03_shrine_temple_jizo), Batch j03_b01
(도리이 鳥居 풀 바리에이션 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared architectural & ornament helpers for 3/4 Top-Down Torii
# ---------------------------------------------------------------------------

def myojin_sori_dy(x: int, cx: float = 31.5) -> int:
    """Graceful upward sweep (sori) for 64px-wide Myojin kasagi beam."""
    d = abs(x - cx)
    if d >= 27.5:
        return -3
    if d >= 22.5:
        return -2
    if d >= 15.5:
        return -1
    return 0


def draw_kamebara_pedestal(
    cv: Canvas,
    cx_left: int,
    y_top: int,
    width: int = 10,
    mossy: bool = False,
    dark_soot: bool = False,
) -> None:
    """
    Sculpted 3/4 stone kamebara (turtle-belly) pedestal with contact shadow.
    width=10 -> spans cx_left .. cx_left + 9, height 6px + 1px shadow.
    """
    st = P["flagstone"] if dark_soot else P["stone"]
    sh = P["asphalt"][1]
    x0 = cx_left
    x1 = cx_left + width - 1

    # Ground contact shadow (offset down-right for top-left sun)
    cv.hline(x0 + 1, x1 + 1, y_top + 6, sh)
    cv.hline(x0 + 2, x1 + 2, y_top + 5, sh)

    # Top elliptical stone collar plane (2px 3/4 visible top)
    cv.hline(x0 + 2, x1 - 2, y_top, st[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, st[5] if not dark_soot else st[4])
    cv.set(x0 + 1, y_top + 1, st[1])
    cv.set(x1 - 1, y_top + 1, st[1])
    cv.hline(x0 + 2, x0 + width // 2, y_top + 1, st[6] if len(st) > 6 else st[5])

    # Rounded turtle-belly stone body (y_top+2 .. y_top+5)
    cv.hline(x0 + 1, x1 - 1, y_top + 2, st[4])
    cv.hline(x0 + 2, x0 + width // 2, y_top + 2, st[5])
    cv.set(x0, y_top + 2, st[1])
    cv.set(x1, y_top + 2, st[0])

    for dy, tone in [(3, 3), (4, 2)]:
        cv.hline(x0 + 1, x1 - 1, y_top + dy, st[tone])
        cv.set(x0, y_top + dy, st[1])
        cv.set(x0 + 1, y_top + dy, st[tone + 1])
        cv.set(x0 + 2, y_top + dy, st[tone + 1])
        cv.set(x1 - 1, y_top + dy, st[max(1, tone - 1)])
        cv.set(x1, y_top + dy, st[0])

    # Base rim
    cv.hline(x0 + 1, x1 - 1, y_top + 5, st[0])

    if mossy:
        ms = P["moss"]
        cv.set(x0 + 2, y_top + 1, ms[4])
        cv.set(x0 + 3, y_top + 2, ms[3])
        cv.set(x0 + 1, y_top + 3, ms[2])
        cv.set(x1 - 2, y_top + 3, ms[2])
        cv.set(x1 - 3, y_top + 4, ms[1])


def draw_cylindrical_pillar(
    cv: Canvas,
    x0: int,
    y0: int,
    y1: int,
    ramp: list[tuple[int, int, int, int]],
    nemaki_y: int | None = None,
    nemaki_ramp: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """6px-wide cylindrical torii pillar (x0..x0+5) lit from top-left."""
    # Shade profile across 6 columns: [edge_dk, bright_hi, lit_mid, core, shade, outline_dk]
    cols = [ramp[1], ramp[5], ramp[4], ramp[3], ramp[2], ramp[0]]
    for y in range(y0, y1 + 1):
        use_nemaki = nemaki_y is not None and nemaki_ramp is not None and y >= nemaki_y
        if use_nemaki:
            nr = nemaki_ramp
            ncols = [nr[1], nr[4], nr[3], nr[2], nr[1], nr[0]]
            if y == nemaki_y:
                # Crisp brass/gold or highlight rim on top of nemaki sleeve
                ncols = [nr[0], nr[5], nr[4], nr[3], nr[2], nr[0]]
            for dx in range(6):
                cv.set(x0 + dx, y, ncols[dx])
        else:
            for dx in range(6):
                cv.set(x0 + dx, y, cols[dx])


def draw_standard_myojin_frame(
    cv: Canvas,
    body_ramp: list[tuple[int, int, int, int]],
    cap_ramp: list[tuple[int, int, int, int]],
    y_base_kasagi: int = 5,
    plaque_gold: bool = True,
    dark_soot: bool = False,
) -> None:
    """
    Draws a crisp 64x48 3/4 Myojin Torii structure with:
    - Sweeping sori kasagi (3px 3/4 top plane + 1px front lip) + 3px vermilion shimaki
    - Slanted hana end-cuts
    - Cylindrical pillars at x=15..20 and x=43..48 (22px clear center walk-through!)
    - Daiwa capital rings, nuki tie-beam with 3/4 top & kusabi wedges, gakuzuka plaque
    - Kamebara stone pedestals at y=40..46
    """
    # 1. Pedestals first & pillars
    draw_kamebara_pedestal(cv, 13, 40, width=10, dark_soot=dark_soot)
    draw_kamebara_pedestal(cv, 41, 40, width=10, dark_soot=dark_soot)

    draw_cylindrical_pillar(cv, 15, 11, 41, body_ramp, nemaki_y=35, nemaki_ramp=cap_ramp)
    draw_cylindrical_pillar(cv, 43, 11, 41, body_ramp, nemaki_y=35, nemaki_ramp=cap_ramp)

    # Daiwa (capital collar rings under shimaki, y=11..12)
    for px in (14, 42):
        cv.hline(px, px + 7, 11, cap_ramp[0])
        cv.hline(px + 1, px + 6, 12, cap_ramp[2])
        cv.set(px + 2, 12, cap_ramp[4])
        cv.set(px, 12, cap_ramp[0])
        cv.set(px + 7, 12, cap_ramp[0])
        # Under-collar shadow on pillar
        cv.hline(px + 1, px + 6, 13, body_ramp[0])

    # 2. Nuki (lower tie-beam, y=17..21, x=7..56) with 3/4 visible top surface
    cv.hline(7, 56, 17, body_ramp[0])
    cv.hline(8, 55, 18, body_ramp[5])  # 3/4 sunlit top plane
    cv.hline(8, 55, 19, body_ramp[4])  # front upper edge
    cv.hline(8, 55, 20, body_ramp[2])  # vertical front face
    cv.hline(7, 56, 21, body_ramp[0])  # bottom shadow edge
    # End caps of nuki
    for ex in (7, 56):
        cv.vline(ex, 17, 21, body_ramp[0])
    cv.vline(8, 18, 20, body_ramp[4])
    cv.vline(55, 18, 20, body_ramp[1])

    # Re-integrate pillar pass-through intersection shading + cast shadow below nuki
    for px in (15, 43):
        # Pillar interrupts nuki cleanly in front-3/4 join with mortise line
        draw_cylindrical_pillar(cv, px, 16, 22, body_ramp)
        # Cast shadow from nuki onto pillar sides & just under mortise
        cv.set(px, 22, body_ramp[0])
        cv.set(px + 4, 22, body_ramp[1])
        cv.set(px + 5, 22, body_ramp[0])
        # Kusabi (dark wooden wedges locking nuki on outer & inner cheeks of pillar)
        # Outer wedge
        wx_out = px - 2 if px < 32 else px + 6
        cv.rect(wx_out, 16, wx_out + 1, 17, cap_ramp[2])
        cv.set(wx_out, 16, cap_ramp[4])
        cv.set(wx_out + 1, 15, cap_ramp[0])
        # Inner wedge
        wx_in = px + 6 if px < 32 else px - 2
        cv.rect(wx_in, 16, wx_in + 1, 17, cap_ramp[2])
        cv.set(wx_in, 16, cap_ramp[4])

    # 3. Gakuzuka (center strut & shrine plaque, x=28..35, y=11..19)
    # Drawn AFTER kasagi below so top frame sits cleanly beneath shimaki!

    # 4. Sweeping Kasagi (black cap) + Shimaki (vermilion sub-beam) with slanted hana tips
    # Rows offset from y_base_kasagi + sori_dy(x):
    # r0: back dark outline (x=2..61)
    # r1: 3/4 cap top plane back (x=2..61)
    # r2: 3/4 cap top plane front sunlit (x=3..60)
    # r3: cap front lip (x=3..60)
    # r4: shimaki upper lit (x=4..59)
    # r5: shimaki mid core (x=5..58)
    # r6: shimaki bottom shadow (x=5..58)
    row_spans = [
        (2, 61),
        (2, 61),
        (3, 60),
        (3, 60),
        (4, 59),
        (5, 58),
        (5, 58),
    ]
    for x in range(2, 62):
        yb = y_base_kasagi + myojin_sori_dy(x, 31.5)
        for r_idx, (sx0, sx1) in enumerate(row_spans):
            if not (sx0 <= x <= sx1):
                continue
            y = yb + r_idx
            is_tip = (x == sx0 or x == sx1)
            if is_tip:
                cv.set(x, y, cap_ramp[0] if r_idx <= 3 else body_ramp[0])
                continue
            if r_idx == 0:
                cv.set(x, y, cap_ramp[0])
            elif r_idx == 1:
                c = cap_ramp[4] if x < 42 else cap_ramp[3]
                cv.set(x, y, c)
            elif r_idx == 2:
                if 10 <= x <= 38:
                    c = cap_ramp[5]
                else:
                    c = cap_ramp[4]
                cv.set(x, y, c)
            elif r_idx == 3:
                cv.set(x, y, cap_ramp[1])
            elif r_idx == 4:
                c = body_ramp[5] if 10 <= x <= 44 else body_ramp[4]
                cv.set(x, y, c)
            elif r_idx == 5:
                cv.set(x, y, body_ramp[3])
            elif r_idx == 6:
                cv.set(x, y, body_ramp[0])

    # Ornate framed Gakuzuka tablet mounted cleanly between shimaki & nuki
    py0 = y_base_kasagi + 6
    py1 = 19
    cv.rect(28, py0, 35, py1, cap_ramp[0])
    cv.rect(29, py0 + 1, 34, py1 - 1, cap_ramp[1])
    if plaque_gold:
        gd = P["yellow"]
        for gx, gy in [(28, py0), (35, py0), (28, (py0 + py1) // 2), (35, (py0 + py1) // 2), (28, py1), (35, py1)]:
            cv.set(gx, gy, gd[3])
        cv.hline(29, 34, py0, gd[4])
        cv.hline(29, 34, py1, gd[2])
        # Crisp vertical gold shrine kanji strokes
        cv.hline(30, 33, py0 + 2, gd[4])
        cv.set(31, py0 + 3, gd[5])
        cv.set(32, py0 + 3, gd[3])
        cv.hline(30, 33, py0 + 4, gd[4])
        if py1 - py0 >= 8:
            cv.set(30, py0 + 6, gd[4])
            cv.set(32, py0 + 6, gd[5])
            cv.hline(30, 33, py0 + 7, gd[4])
    else:
        st = P["stone"]
        cv.hline(29, 34, py0, st[3])
        cv.set(31, py0 + 2, st[4])
        cv.set(32, py0 + 3, st[3])
        cv.set(31, py0 + 5, st[4])
        cv.set(32, py0 + 6, st[2])


# ---------------------------------------------------------------------------
# 1. jp-j03-torii-vermilion-n (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_vermilion_n() -> None:
    cv = Canvas(64, 48)
    rd = P["red"]
    kr = P["kuro"]
    gd = P["yellow"]

    draw_standard_myojin_frame(cv, rd, kr, y_base_kasagi=5, plaque_gold=True)

    # Extra crisp specular lacquer sheen on kasagi ridge & brass giboshi-style end accents
    for x in range(14, 34):
        yb = 5 + myojin_sori_dy(x, 31.5)
        if x % 3 != 0:
            cv.set(x, yb + 2, kr[6])
    # Warm sunlit vermilion highlight along nuki top
    for x in range(10, 14):
        cv.set(x, 18, P["orange"][4])
    for x in range(21, 27):
        cv.set(x, 18, P["orange"][4])
    # Brass collar bands at top of black nemaki sleeves
    for px in (15, 43):
        cv.hline(px + 1, px + 4, 35, gd[3])
        cv.set(px + 1, 35, gd[5])
        cv.set(px + 2, 35, gd[4])

    cv.save("jp-j03-torii-vermilion-n")


# ---------------------------------------------------------------------------
# 2. jp-j03-torii-wood-faded (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_wood_faded() -> None:
    cv = Canvas(64, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["flagstone"]
    ms = P["moss"]
    sw = P["straw"]
    wh = P["white"]

    # Rustic natural fieldstone pedestals (x=13..22, x=41..50, y=40..46)
    for bx in (13, 41):
        cv.hline(bx + 1, bx + 9, 46, P["asphalt"][1])
        cv.rect(bx + 1, 41, bx + 8, 45, st[3])
        cv.hline(bx + 2, bx + 7, 40, st[0])
        cv.hline(bx + 2, bx + 6, 41, st[5])  # 3/4 stone top
        cv.hline(bx + 1, bx + 5, 42, st[4])
        cv.vline(bx, 42, 45, st[1])
        cv.vline(bx + 9, 42, 45, st[0])
        cv.hline(bx + 1, bx + 8, 45, st[0])
        # Damp moss creeping onto stone feet
        cv.set(bx + 2, 42, ms[3])
        cv.set(bx + 3, 43, ms[2])
        cv.set(bx + 7, 44, ms[1])

    # Unpainted weathered cedar cylindrical pillars (x=15..20, x=43..48, y=10..41)
    for px in (15, 43):
        draw_cylindrical_pillar(cv, px, 10, 41, cd)
        # Vertical weathered bark/wood grain & silver-grey sun-bleached streaks
        for y in range(11, 41):
            if (y + px) % 5 == 0:
                cv.set(px + 3, y, wd[3])
            if (y * 3 + px) % 7 == 0:
                cv.set(px + 2, y, P["stone"][5])  # bleached silver wood fiber
            if y >= 37:
                # Damp dark wood & moss at pillar base
                cv.set(px + 1, y, wd[3])
                cv.set(px + 4, y, dw[2])
        cv.set(px + 1, 39, ms[2])
        cv.set(px + 2, 40, ms[3])

    # Straight/gently cambered Shinmei/Inaka round cedar log nuki (y=16..20, x=8..55)
    cv.hline(8, 55, 16, dw[1])
    cv.hline(9, 54, 17, cd[5])  # 3/4 log top
    cv.hline(9, 54, 18, cd[4])
    cv.hline(9, 54, 19, wd[3])
    cv.hline(8, 55, 20, dw[0])
    # End-grain circles on protruding nuki ends
    for ex, hi in [(8, cd[5]), (55, cd[4])]:
        cv.vline(ex, 17, 19, dw[1])
        cv.set(ex, 18, hi)
    # Re-draw pillar overlap & dark timber pegs
    for px in (15, 43):
        draw_cylindrical_pillar(cv, px, 15, 21, cd)
        cv.set(px + 2, 18, dw[2])  # mortise peg
        cv.set(px + 3, 18, dw[1])
        cv.hline(px + 1, px + 4, 21, dw[1])

    # Thick unpainted cedar log Kasagi (x=4..59, y=4..10) with slight 1px center camber
    for x in range(4, 60):
        dy = 1 if (x <= 8 or x >= 55) else 0
        yb = 4 + dy
        cv.set(x, yb, dw[1])
        cv.set(x, yb + 1, cd[5] if x < 44 else cd[4])       # 3/4 log top back
        cv.set(x, yb + 2, cd[6] if 12 <= x <= 38 else cd[5])  # 3/4 log top sunlit crest
        cv.set(x, yb + 3, cd[4])                             # log upper curve
        cv.set(x, yb + 4, cd[3] if (x % 4 != 0) else wd[3])  # wood grain mid
        cv.set(x, yb + 5, wd[2])                             # underside shade
        cv.set(x, yb + 6, dw[0])                             # bottom outline
        # Weathered silver-grey grain patch & bark knot
        if x in (13, 14, 26, 27, 45, 46):
            cv.set(x, yb + 2, P["stone"][5])
        if x in (22, 39):
            cv.set(x, yb + 4, dw[2])

    # Exposed circular log end-grain at right & left tips
    cv.rect(4, 6, 5, 9, dw[1])
    cv.set(5, 7, cd[5])
    cv.set(5, 8, cd[4])
    cv.rect(58, 6, 59, 9, dw[1])
    cv.set(58, 7, cd[5])
    cv.set(58, 8, cd[3])

    # Center wooden strut (gakuzuka, x=30..33, y=10..16)
    cv.rect(30, 10, 33, 16, wd[2])
    cv.vline(31, 11, 15, cd[4])
    cv.vline(30, 10, 16, dw[1])
    cv.vline(33, 10, 16, dw[0])

    # Faded straw Shimenawa sacred rope slung under nuki (x=15..48, y=20..24)
    # Wraps both pillars at y=20..22 and sags gently to y=23 in center
    for px in (15, 43):
        cv.hline(px - 1, px + 6, 20, sw[1])
        cv.hline(px - 1, px + 6, 21, sw[4])
        cv.hline(px - 1, px + 6, 22, sw[2])
    for x in range(21, 43):
        sag = 0 if (x < 24 or x > 39) else (1 if (x < 28 or x > 35) else 2)
        ry = 20 + sag
        twist = (x // 2) % 2
        cv.set(x, ry, sw[1])
        cv.set(x, ry + 1, sw[4] if twist == 0 else sw[3])
        cv.set(x, ry + 2, sw[3] if twist == 0 else sw[2])
        cv.set(x, ry + 3, sw[0])
    # Thick center tapered straw tassel knot at x=31..32
    cv.rect(31, 21, 32, 25, sw[3])
    cv.set(31, 21, sw[5])
    cv.set(32, 25, sw[1])

    # 4 crisp white paper Shide zigzags hanging to y=27 (center y=28..47 stays 100% alpha=0!)
    for sx in (24, 28, 35, 39):
        sy = 23 if sx in (24, 39) else 24
        cv.set(sx, sy, wh[5])
        cv.set(sx + 1, sy + 1, wh[6])
        cv.set(sx, sy + 1, wh[3])
        cv.set(sx - 1, sy + 2, wh[6])
        cv.set(sx, sy + 2, wh[4])
        cv.set(sx, sy + 3, wh[6])
        cv.set(sx + 1, sy + 3, wh[2])

    cv.save("jp-j03-torii-wood-faded")


# ---------------------------------------------------------------------------
# 3. jp-j03-torii-stone-moss (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_stone_moss() -> None:
    cv = Canvas(64, 48)
    st = P["stone"]
    ib = P["ibushi"]
    ms = P["moss"]
    fl = P["foliage"]

    # Wide stepped mossy granite pedestals (x=12..22, x=41..51, y=39..46)
    for bx in (12, 41):
        cv.hline(bx + 1, bx + 10, 46, P["asphalt"][1])
        # Lower wide plinth
        cv.rect(bx, 42, bx + 10, 45, st[3])
        cv.hline(bx + 1, bx + 9, 42, st[5])  # 3/4 plinth top shelf
        cv.vline(bx, 42, 45, st[1])
        cv.vline(bx + 10, 42, 45, st[0])
        cv.hline(bx, bx + 10, 45, st[0])
        # Upper collar ring
        cv.rect(bx + 1, 39, bx + 9, 42, st[4])
        cv.hline(bx + 2, bx + 8, 39, st[1])
        cv.hline(bx + 2, bx + 7, 40, st[6])
        # Heavy forest moss coating
        cv.hline(bx + 1, bx + 4, 42, ms[3])
        cv.set(bx + 2, 41, ms[4])
        cv.set(bx + 8, 43, ms[2])
        cv.set(bx + 7, 44, ms[1])

    # Thick 7px carved pale-granite pillars (x=14..20, x=42..48, y=11..39)
    p_cols = [st[1], st[6], ib[6], st[5], st[4], st[2], st[0]]
    for px in (14, 42):
        for y in range(11, 40):
            for dx in range(7):
                cv.set(px + dx, y, p_cols[dx])
            # Stone block joint seams at y=25 and y=33
            if y in (25, 33):
                cv.hline(px + 1, px + 5, y, st[2])
                cv.hline(px + 1, px + 4, y + 1, st[6])
        # Weather cracks & creeping damp emerald moss patches
        cv.set(px + 3, 27, st[1])
        cv.set(px + 4, 28, st[1])
        for mx, my, mc in [
            (px + 1, 14, ms[3]), (px + 2, 15, ms[4]),
            (px + 4, 24, ms[2]), (px + 5, 25, ms[1]),
            (px + 1, 34, ms[4]), (px + 2, 35, ms[3]), (px + 3, 36, ms[2]),
            (px + 1, 37, ms[3]), (px + 2, 38, ms[2]), (px + 4, 38, ms[1]),
        ]:
            cv.set(mx, my, mc)

    # Thick carved granite Nuki tie-beam (x=6..57, y=16..21) with 3/4 top ledge
    cv.hline(6, 57, 16, st[0])
    cv.hline(7, 56, 17, st[6])  # 3/4 top plane back
    cv.hline(7, 56, 18, ib[6])  # 3/4 top plane front
    cv.hline(7, 56, 19, st[4])  # front face upper
    cv.hline(7, 56, 20, st[2])  # front face lower
    cv.hline(6, 57, 21, st[0])  # bottom shadow
    cv.vline(6, 17, 20, st[1])
    cv.vline(57, 17, 20, st[0])
    # Moss sitting on nuki 3/4 top surface
    for mx in (9, 10, 23, 24, 25, 37, 38, 51, 52, 53):
        cv.set(mx, 17, ms[4] if mx % 2 == 0 else ms[3])
        if mx in (10, 24, 52):
            cv.set(mx, 18, ms[2])

    # Re-integrate pillar pass-through & stone wedges
    for px in (14, 42):
        for y in range(16, 22):
            for dx in range(7):
                cv.set(px + dx, y, p_cols[dx])
        cv.hline(px + 1, px + 5, 22, st[1])
        # Stone wedges
        for wx in (px - 2, px + 7):
            cv.rect(wx, 15, wx + 1, 16, st[3])
            cv.set(wx, 15, st[5])

    # Carved granite Gakuzuka plaque (x=28..35, y=11..19)
    cv.rect(28, 11, 35, 19, st[0])
    cv.rect(29, 12, 34, 18, st[4])
    cv.vline(29, 12, 18, st[5])
    # Engraved vertical kanji recess
    for ky in (13, 14, 16, 17):
        cv.set(31, ky, st[1])
        cv.set(32, ky, st[5])
    cv.set(29, 12, ms[3])

    # Monumental carved granite Kasagi + Shimaki (x=2..61, y_base=4)
    for x in range(2, 62):
        dy = -2 if abs(x - 31.5) >= 25.5 else (-1 if abs(x - 31.5) >= 16.5 else 0)
        yb = 4 + dy
        for r_idx, (sx0, sx1) in enumerate([(2, 61), (2, 61), (3, 60), (3, 60), (4, 59), (5, 58), (5, 58)]):
            if not (sx0 <= x <= sx1):
                continue
            y = yb + r_idx
            if x in (sx0, sx1):
                cv.set(x, y, st[0])
                continue
            if r_idx == 0:
                cv.set(x, y, st[0])
            elif r_idx == 1:
                cv.set(x, y, st[6])
            elif r_idx == 2:
                cv.set(x, y, ib[7] if 10 <= x <= 40 else st[6])
            elif r_idx == 3:
                cv.set(x, y, st[4])
            elif r_idx == 4:
                cv.set(x, y, st[5])
            elif r_idx == 5:
                cv.set(x, y, st[3])
            elif r_idx == 6:
                cv.set(x, y, st[0])
        # Stone block joints at x=21 and x=42
        if x in (21, 42):
            cv.vline(x, yb + 1, yb + 5, st[2])

    # Lush cushion clumps of forest moss draped atop the granite kasagi
    moss_clumps = [
        (6, 13), (16, 25), (34, 41), (48, 56)
    ]
    for mx0, mx1 in moss_clumps:
        for x in range(mx0, mx1 + 1):
            dy = -2 if abs(x - 31.5) >= 25.5 else (-1 if abs(x - 31.5) >= 16.5 else 0)
            yb = 4 + dy
            cv.set(x, yb, ms[1])
            cv.set(x, yb + 1, ms[4] if (x % 2 == 0) else ms[5])
            cv.set(x, yb + 2, ms[3] if (x % 3 != 0) else ms[4])
            if x in (mx0 + 2, mx0 + 4, mx1 - 1):
                cv.set(x, yb + 3, ms[2])
                cv.set(x, yb + 4, fl[2])

    # Tiny woodland ferns sprouting outward from stone feet (center x=24..39 stays 100% alpha=0!)
    # Outer left fern (x=7..12, y=40..45)
    for fx, fy, fc in [
        (11, 44, fl[2]), (10, 43, fl[4]), (9, 42, fl[5]), (8, 42, fl[4]), (7, 43, fl[3]),
        (11, 43, fl[3]), (10, 41, fl[5]), (9, 40, fl[6]), (11, 45, fl[1]), (9, 44, ms[4]),
    ]:
        cv.set(fx, fy, fc)
    # Inner left tiny fern sprout (x=22..23, y=42..45)
    cv.set(22, 44, fl[2])
    cv.set(23, 43, fl[4])
    cv.set(22, 42, fl[5])
    # Outer right fern (x=51..56, y=40..45)
    for fx, fy, fc in [
        (52, 44, fl[2]), (53, 43, fl[4]), (54, 42, fl[5]), (55, 42, fl[4]), (56, 43, fl[3]),
        (52, 42, fl[3]), (53, 41, fl[5]), (54, 40, fl[4]), (52, 45, fl[1]), (54, 44, ms[3]),
    ]:
        cv.set(fx, fy, fc)
    # Inner right tiny fern sprout (x=39..40, y=42..45)
    cv.set(40, 44, fl[2])
    cv.set(39, 43, fl[4])
    cv.set(40, 42, fl[5])

    cv.save("jp-j03-torii-stone-moss")


# ---------------------------------------------------------------------------
# 4. jp-j03-torii-senbon-front (48x48, 3x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_senbon_front() -> None:
    """
    Fushimi-Inari triple-layered vermilion senbon-torii tunnel receding in 3/4 depth (48x48).
    Center walk-through tunnel (x=16..31, y=24..47) is cleanly 100% transparent (alpha=0)!
    """
    cv = Canvas(48, 48)
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    st = P["stone"]
    gd = P["yellow"]

    def draw_tunnel_gate(
        x_left: int,
        x_right: int,
        y_kasagi: int,
        y_nuki: int,
        y_foot: int,
        px_left: int,
        px_right: int,
        pw: int,
        c_cap: list[tuple[int, int, int, int]],
        c_red: list[tuple[int, int, int, int]],
        stone_tone: int,
        draw_plaque: bool = False,
    ) -> None:
        # Stone bases
        for px in (px_left, px_right):
            cv.rect(px - 1, y_foot - 3, px + pw, y_foot, st[stone_tone])
            cv.hline(px, px + pw - 1, y_foot - 3, st[min(6, stone_tone + 2)])
            cv.hline(px - 1, px + pw, y_foot, st[0])

        # Pillars
        for px in (px_left, px_right):
            for y in range(y_kasagi + 4, y_foot - 2):
                is_boot = y >= y_foot - 7
                for dx in range(pw):
                    if is_boot:
                        tone = c_cap[3] if dx == 1 else (c_cap[2] if dx < pw - 1 else c_cap[0])
                        if dx == 0:
                            tone = c_cap[1]
                    else:
                        if dx == 0:
                            tone = c_red[1]
                        elif dx == 1:
                            tone = c_red[4]
                        elif dx == pw - 1:
                            tone = c_red[0]
                        else:
                            tone = c_red[3] if dx == 2 else c_red[2]
                    cv.set(px + dx, y, tone)

        # Nuki tie-beam
        nx0 = max(1, px_left - 4)
        nx1 = min(46, px_right + pw + 3)
        cv.hline(nx0, nx1, y_nuki, c_red[0])
        cv.hline(nx0 + 1, nx1 - 1, y_nuki + 1, c_red[4])
        cv.hline(nx0 + 1, nx1 - 1, y_nuki + 2, c_red[2])
        cv.hline(nx0, nx1, y_nuki + 3, c_red[0])
        # Re-integrate pillars across nuki
        for px in (px_left, px_right):
            for y in range(y_nuki, y_nuki + 4):
                cv.set(px, y, c_red[1])
                cv.set(px + 1, y, c_red[4])
                for dx in range(2, pw - 1):
                    cv.set(px + dx, y, c_red[3])
                cv.set(px + pw - 1, y, c_red[0])

        if draw_plaque:
            cv.rect(21, y_kasagi + 5, 26, y_nuki + 2, kr[0])
            cv.rect(22, y_kasagi + 6, 25, y_nuki + 1, kr[1])
            cv.hline(22, 25, y_kasagi + 5, gd[4])
            cv.set(23, y_kasagi + 7, gd[5])
            cv.set(24, y_kasagi + 8, gd[4])
            cv.set(23, y_kasagi + 10, gd[5])
            cv.set(24, y_kasagi + 10, gd[3])

        # Curved kasagi + shimaki
        cx = 23.5
        half = (x_right - x_left) / 2.0
        for x in range(x_left, x_right + 1):
            d = abs(x - cx) / max(1.0, half)
            dy = -2 if d > 0.84 else (-1 if d > 0.58 else 0)
            yb = y_kasagi + dy
            is_end = x in (x_left, x_right)
            cv.set(x, yb, c_cap[0])
            cv.set(x, yb + 1, c_cap[0] if is_end else c_cap[3])
            cv.set(x, yb + 2, c_cap[0] if is_end else c_cap[4])
            if x_left + 1 <= x <= x_right - 1:
                cv.set(x, yb + 3, c_cap[1])
                cv.set(x, yb + 4, c_red[4])
                cv.set(x, yb + 5, c_red[2])
                cv.set(x, yb + 6, c_red[0])

    # Layer 3 (Back / deepest crimson shadow)
    back_red = [mp[0], mp[0], mp[1], mp[2], mp[3]]
    back_cap = [kr[0], kr[0], kr[1], kr[2], kr[3]]
    draw_tunnel_gate(
        x_left=7, x_right=40, y_kasagi=3, y_nuki=11, y_foot=36,
        px_left=13, px_right=32, pw=3,
        c_cap=back_cap, c_red=back_red, stone_tone=2, draw_plaque=False,
    )

    # Layer 2 (Middle / rich mid-crimson with crisp shadow step)
    mid_red = [rd[0], mp[1], mp[2], rd[2], rd[3]]
    mid_cap = [kr[0], kr[1], kr[2], kr[3], kr[4]]
    draw_tunnel_gate(
        x_left=4, x_right=43, y_kasagi=7, y_nuki=15, y_foot=41,
        px_left=9, px_right=35, pw=4,
        c_cap=mid_cap, c_red=mid_red, stone_tone=3, draw_plaque=False,
    )

    # Layer 1 (Foreground / vivid sunlit vermilion-orange & gold Inari plaque)
    front_red = [rd[0], rd[1], rd[2], rd[3], rd[5]]
    front_cap = [kr[0], kr[1], kr[2], kr[4], kr[5]]
    draw_tunnel_gate(
        x_left=1, x_right=46, y_kasagi=12, y_nuki=20, y_foot=46,
        px_left=5, px_right=38, pw=5,
        c_cap=front_cap, c_red=front_red, stone_tone=4, draw_plaque=True,
    )
    # Extra foreground specular polish & ground contact shadows
    for x in range(10, 32):
        d = abs(x - 23.5) / 22.5
        dy = -2 if d > 0.84 else (-1 if d > 0.58 else 0)
        if x % 3 != 0:
            cv.set(x, 12 + dy + 2, kr[6])
    cv.hline(5, 11, 47, P["asphalt"][1])
    cv.hline(38, 44, 47, P["asphalt"][1])

    cv.save("jp-j03-torii-senbon-front")


# ---------------------------------------------------------------------------
# 5. jp-j03-torii-senbon-side (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_senbon_side() -> None:
    """
    Side-view colonnade row of 5 tightly-spaced Fushimi-Inari crimson torii gates (64x48, Class C).
    Uses Class C front/back pillar depth offset (back North pillars higher & shaded at y=7..33,
    front South pillars lower & sunlit at y=17..45) spanned by rhythmic black-capped kasagi
    top beams, crimson shimaki, and nuki tie-beams so the E-W tunnel opening reads unmistakably!
    """
    cv = Canvas(64, 48)
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    st = P["stone"]
    gd = P["yellow"]

    gate_xs = [8, 20, 32, 44, 56]

    # 1. Back (North) row of receding pillars & stone bases (shaded inside tunnel, y=7..34)
    for xc in gate_xs:
        bx = xc - 5  # 4px wide back pillar: xc-5 .. xc-2
        # Back contact shadow & stone pedestal (y=31..35)
        cv.hline(bx, bx + 4, 35, P["asphalt"][1])
        cv.rect(bx - 1, 32, bx + 4, 34, st[2])
        cv.hline(bx, bx + 3, 31, st[4])
        cv.hline(bx - 1, bx + 4, 34, st[0])
        # Back cylindrical pillar in deep crimson tunnel shade (y=7..31)
        for y in range(7, 32):
            is_boot = y >= 27
            tones = [kr[0], kr[2], kr[1], kr[0]] if is_boot else [mp[0], mp[3], mp[2], mp[0]]
            for dx in range(4):
                cv.set(bx + dx, y, tones[dx])

    # 2. Spanning N->S Nuki tie-beams & center gakuzuka struts inside each gate arch
    for xc in gate_xs:
        bx_mid = xc - 3
        fx_mid = xc + 1
        # Nuki beam bridging from back pillar (y=13) to front pillar (y=22)
        for step in range(10):
            nx = bx_mid + (step * (fx_mid - bx_mid)) // 9
            ny = 13 + step
            cv.set(nx - 1, ny, mp[0])
            cv.set(nx, ny, rd[4] if step >= 5 else mp[3])
            cv.set(nx + 1, ny, rd[2] if step >= 5 else mp[2])
            cv.set(nx + 2, ny, mp[0])
        # Center gakuzuka strut halfway along the span
        gx_mid = (bx_mid + fx_mid) // 2
        cv.rect(gx_mid, 11, gx_mid + 1, 16, kr[1])
        cv.set(gx_mid, 13, gd[3])

    # 3. Rhythmic 3/4 black-capped Kasagi + crimson Shimaki beams spanning back->front (y=3..18)
    for xc in gate_xs:
        # Beam travels from back overhang (xc-6, y=3) to front overhang (xc+2, y=15)
        for s in range(13):
            # Subtle upward sori lift at both back (s<=1) and front (s>=11) tips
            sori = -1 if (s == 0 or s == 12) else 0
            kx = (xc - 5) + (s * 5) // 12
            ky = 4 + s + sori
            # 3/4 top black-lacquer cap (width 5px) + left/front crimson shimaki molding
            cv.set(kx - 1, ky, kr[0])
            cv.set(kx, ky, kr[5] if 2 <= s <= 10 else kr[4])
            cv.set(kx + 1, ky, kr[6] if 4 <= s <= 9 else kr[5])
            cv.set(kx + 2, ky, kr[4])
            cv.set(kx + 3, ky, kr[2])
            cv.set(kx + 4, ky, kr[0])
            # Visible crimson shimaki side-molding under black cap on left/front
            cv.set(kx - 1, ky + 1, rd[0])
            cv.set(kx, ky + 1, rd[4] if s >= 4 else mp[3])
            cv.set(kx, ky + 2, rd[2] if s >= 4 else mp[1])
        # Crisp front hana end-face overhanging above front pillar (y=15..18, x=xc-1..xc+4)
        cv.hline(xc - 1, xc + 4, 15, kr[2])
        cv.set(xc - 1, 15, kr[0])
        cv.set(xc + 4, 15, kr[0])
        cv.hline(xc - 1, xc + 4, 16, rd[5])
        cv.hline(xc, xc + 3, 17, rd[3])
        cv.hline(xc - 1, xc + 4, 18, rd[0])

    # 4. Front (South) row of sunlit cylindrical crimson pillars & stone Kamebara bases (y=18..46)
    for idx, xc in enumerate(gate_xs):
        px = xc - 1  # 5px wide front pillar: xc-1 .. xc+3
        # Contact shadow
        cv.hline(px, px + 6, 46, P["asphalt"][1])
        # Stone kamebara pedestal (y=41..45)
        cv.hline(px, px + 4, 41, st[0])
        cv.hline(px, px + 4, 42, st[6])
        cv.rect(px - 1, 43, px + 5, 45, st[4])
        cv.set(px, 43, st[5])
        cv.vline(px - 1, 43, 45, st[1])
        cv.vline(px + 5, 43, 45, st[0])
        cv.hline(px - 1, px + 5, 45, st[0])

        # Front cylindrical vermilion pillar (y=18..41)
        for y in range(18, 42):
            if y == 18:
                cv.hline(px, px + 4, y, kr[0])
                continue
            if y >= 36:
                tones = [kr[1], kr[4], kr[3], kr[2], kr[0]]
                if y == 36:
                    tones = [gd[2], gd[5], gd[4], gd[3], kr[0]]
            else:
                tones = [rd[1], rd[5], rd[4], rd[3], rd[0]]
            for dx in range(5):
                cv.set(px + dx, y, tones[dx])

        # Protruding front Nuki mortise stub & dark kusabi wedge at y=22..25
        cv.hline(px + 1, px + 3, 21, kr[3])
        cv.rect(px + 1, 22, px + 3, 24, rd[4])
        cv.hline(px + 1, px + 3, 22, P["orange"][4])
        cv.hline(px + 1, px + 3, 25, rd[0])

        # Vertical black/gold Fushimi-Inari donor calligraphy column on pillar shaft
        for ky in range(27, 35, 2):
            cv.set(px + 2, ky, kr[0] if (idx + ky) % 3 != 0 else gd[4])

    cv.save("jp-j03-torii-senbon-side")


# ---------------------------------------------------------------------------
# 6. jp-j03-torii-ruined (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_ruined() -> None:
    """
    Ruined mountain-shrine torii gate (64x48) with snapped tilted left kasagi beam,
    crooked hanging plaque remnant, splintered right pillar stump, tangled creeping ivy,
    and fallen curved kasagi wingtip + stone chunks on the right.
    Center archway opening (x=24..39, y=23..47) remains cleanly transparent (alpha=0)!
    """
    cv = Canvas(64, 48)
    ak = P["aka"]
    mp = P["maple"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]

    # Pedestals (weathered, cracked, mossy)
    draw_kamebara_pedestal(cv, 13, 40, width=10, mossy=True, dark_soot=True)
    draw_kamebara_pedestal(cv, 41, 40, width=10, mossy=True, dark_soot=True)
    cv.set(45, 42, st[0])
    cv.set(46, 43, st[0])

    # Left upright weathered pillar (x=15..20, y=12..41) — flaking faded vermilion exposing cedar
    draw_cylindrical_pillar(cv, 15, 12, 41, ak, nemaki_y=36, nemaki_ramp=kr)
    for y in range(13, 36):
        if y in (16, 24, 25, 31, 32):
            cv.set(17, y, cd[3])
            cv.set(18, y, cd[2])
        if y % 4 == 0:
            cv.set(19, y, mp[1])

    # Right broken pillar stump (x=43..48, snapped jaggedly around y=21..41)
    draw_cylindrical_pillar(cv, 43, 23, 41, ak, nemaki_y=36, nemaki_ramp=kr)
    for sx, sy, sc in [
        (43, 22, dw[1]), (44, 20, cd[5]), (44, 21, cd[4]), (44, 22, cd[3]),
        (45, 21, cd[6]), (45, 22, cd[4]), (46, 19, cd[5]), (46, 20, cd[4]),
        (46, 21, dw[3]), (47, 21, cd[4]), (47, 22, dw[2]), (48, 22, dw[0]),
    ]:
        cv.set(sx, sy, sc)

    # Broken Nuki tie-beam hanging from left pillar (x=7..31, tilted down +1px toward fracture at x=31)
    for x in range(7, 32):
        tilt = 1 if x >= 24 else 0
        ny = 17 + tilt
        cv.set(x, ny, ak[0])
        cv.set(x, ny + 1, ak[5] if x < 26 else cd[4])
        cv.set(x, ny + 2, ak[3] if x < 28 else cd[3])
        cv.set(x, ny + 3, ak[1])
        cv.set(x, ny + 4, dw[0])
    cv.set(32, 19, cd[5])
    cv.set(31, 20, cd[6])
    cv.set(32, 21, cd[3])
    draw_cylindrical_pillar(cv, 15, 16, 22, ak)

    # Crooked tarnished Gakuzuka plaque hanging askew from snapped beam (x=27..33, y=12..19)
    cv.rect(27, 12, 32, 19, kr[0])
    cv.rect(28, 13, 31, 18, kr[1])
    cv.set(29, 14, P["stone"][4])
    cv.set(30, 16, P["stone"][3])

    # Snapped, sagging Left Half of Kasagi + Shimaki (x=3..36, tilted down toward x=36)
    for x in range(3, 37):
        sori = -2 if x <= 7 else (-1 if x <= 13 else 0)
        sag = max(0, (x - 20) // 4)
        yb = 5 + sori + sag
        for r_idx in range(7):
            y = yb + r_idx
            if x == 3 and r_idx >= 3:
                continue
            if x >= 34:
                if r_idx in (1, 3, 5) and x == 35:
                    cv.set(x, y, cd[5])
                elif r_idx in (2, 4) and x == 36:
                    cv.set(x, y, cd[6])
                elif x == 34:
                    cv.set(x, y, cd[4] if r_idx in (2, 4) else dw[2])
                continue
            if r_idx == 0:
                cv.set(x, y, kr[0])
            elif r_idx == 1:
                cv.set(x, y, kr[3] if x % 5 != 0 else ms[3])
            elif r_idx == 2:
                cv.set(x, y, kr[4] if x % 4 != 0 else kr[3])
            elif r_idx == 3:
                cv.set(x, y, kr[1])
            elif r_idx == 4:
                cv.set(x, y, ak[4] if x % 6 != 0 else cd[4])
            elif r_idx == 5:
                cv.set(x, y, ak[3])
            elif r_idx == 6:
                cv.set(x, y, ak[0])

    # Fallen broken right Kasagi curved wingtip & stone rubble on ground right (x=49..62, y=34..46)
    cv.hline(50, 62, 45, P["asphalt"][1])
    for i, x in enumerate(range(50, 62)):
        # Sweeps slightly up at x=60..61 like the snapped hana wingtip!
        fy = 38 + (i // 4) - (1 if i >= 9 else 0)
        cv.set(x, fy, kr[0])
        cv.set(x, fy + 1, kr[4] if i % 3 != 0 else ms[3])
        cv.set(x, fy + 2, kr[2])
        cv.set(x, fy + 3, ak[4])
        cv.set(x, fy + 4, ak[2])
        cv.set(x, fy + 5, dw[0])
    # Splintered fracture end of fallen wingtip (x=49..50) & scattered broken stone chunks
    cv.set(49, 39, cd[6])
    cv.set(49, 40, cd[4])
    cv.set(50, 40, cd[5])
    cv.rect(50, 42, 54, 44, st[3])
    cv.hline(51, 53, 42, st[5])
    cv.hline(50, 54, 44, st[0])
    cv.rect(57, 43, 60, 45, st[2])
    cv.hline(58, 59, 43, st[4])

    # Tangled creeping dark-emerald ivy vines & base ferns
    ivy_pts = [
        (14, 39, fl[2]), (15, 38, fl[4]), (16, 37, fl[5]), (17, 36, fl[3]),
        (18, 34, fl[2]), (19, 33, fl[4]), (20, 32, fl[5]), (19, 30, fl[3]),
        (17, 29, fl[4]), (16, 28, fl[5]), (15, 27, fl[2]), (16, 25, fl[4]),
        (18, 23, fl[3]), (19, 22, fl[5]),
        (11, 6, ms[4]), (12, 7, fl[4]), (13, 8, fl[5]), (14, 9, fl[3]),
        (23, 7, fl[4]), (24, 8, fl[5]), (25, 9, fl[3]), (26, 11, fl[4]),
        (42, 38, fl[2]), (43, 37, fl[4]), (44, 36, fl[5]), (46, 34, fl[3]),
        (47, 32, fl[4]), (48, 31, fl[5]), (47, 29, fl[2]), (45, 27, fl[4]),
        (44, 25, fl[5]), (43, 24, fl[3]),
        (52, 41, ms[4]), (53, 40, fl[4]), (55, 43, ms[3]), (11, 43, fl[4]), (12, 44, fl[2]),
    ]
    for ix, iy, ic in ivy_pts:
        cv.set(ix, iy, ic)

    cv.save("jp-j03-torii-ruined")


# ---------------------------------------------------------------------------
# 7. jp-j03-torii-sealed (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_sealed() -> None:
    """
    Eerie occult Japanese shrine torii gate (64x48) strung tightly with criss-crossing
    thick shimenawa ropes and fluttering red-ink paper ofuda talismans.
    Lower archway center (x=22..41, y=31..47) stays cleanly transparent (alpha=0) for walk-through!
    """
    cv = Canvas(64, 48)
    mp = P["maple"]
    kr = P["kuro"]
    sw = P["straw"]
    wh = P["white"]
    cm = P["cream"]
    rd = P["red"]

    # Dark blood-crimson aged lacquer ramp (6 entries matching standard helper)
    occult_red = [mp[0], mp[1], mp[2], mp[3], mp[4], rd[4]]
    draw_standard_myojin_frame(cv, occult_red, kr, y_base_kasagi=5, plaque_gold=False, dark_soot=True)

    # Red-ink seal talisman pasted right over the dark plaque!
    cv.rect(31, 12, 32, 17, wh[5])
    cv.set(31, 13, rd[3])
    cv.set(32, 15, rd[2])
    cv.set(31, 16, rd[3])

    def draw_braided_rope(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(steps + 1):
            t = s / max(1, steps)
            rx = int(round(x0 + (x1 - x0) * t))
            ry = int(round(y0 + (y1 - y0) * t))
            twist = (s // 2) % 2
            cv.set(rx, ry - 1, sw[0])
            cv.set(rx, ry, sw[4] if twist == 0 else sw[3])
            cv.set(rx, ry + 1, sw[2] if twist == 0 else sw[1])

    # Criss-crossing thick taut shimenawa ropes binding the upper archway (y=19..29)
    # Rope A: top-left pillar (20, 20) -> mid-right pillar (43, 27)
    draw_braided_rope(20, 21, 43, 27)
    # Rope B: mid-left pillar (20, 27) -> top-right pillar (43, 21)
    draw_braided_rope(20, 27, 43, 21)
    # Rope C: taut horizontal upper seal rope right under nuki (20, 20) -> (43, 20)
    draw_braided_rope(20, 19, 43, 19)

    # Tight multi-turn rope coils wrapping both pillars (y=20..34)
    for px in (15, 43):
        for cy in (21, 24, 27, 31, 34):
            cv.hline(px - 1, px + 6, cy, sw[4])
            cv.hline(px - 1, px + 6, cy + 1, sw[1])
            cv.set(px + 1, cy, sw[5])

    def draw_ofuda(ox: int, oy: int, tilt: int = 0) -> None:
        """2x5 fluttering paper ofuda talisman with crimson vermilion sigil ink."""
        paper = wh[5] if (ox + oy) % 2 == 0 else cm[5]
        shade = wh[3]
        for dy in range(5):
            dx_shift = tilt if dy >= 3 else 0
            cv.set(ox + dx_shift, oy + dy, paper)
            cv.set(ox + 1 + dx_shift, oy + dy, shade if dy == 4 else paper)
        # Red cinnabar seal & vertical ink strokes
        cv.set(ox, oy + 1, rd[3])
        cv.set(ox + 1, oy + 2, rd[2])
        cv.set(ox + tilt, oy + 3, rd[3])

    # Fluttering ofuda talismans hanging along the criss-cross ropes (ending <= y=30!)
    draw_ofuda(23, 21, tilt=-1)
    draw_ofuda(27, 23, tilt=0)
    draw_ofuda(31, 24, tilt=1)
    draw_ofuda(35, 23, tilt=0)
    draw_ofuda(39, 21, tilt=1)
    # Additional ofuda plastered directly onto both pillars & kasagi
    draw_ofuda(16, 28, tilt=0)
    draw_ofuda(18, 33, tilt=-1)
    draw_ofuda(45, 28, tilt=0)
    draw_ofuda(44, 33, tilt=1)
    draw_ofuda(11, 17, tilt=-1)
    draw_ofuda(51, 17, tilt=1)

    cv.save("jp-j03-torii-sealed")


# ---------------------------------------------------------------------------
# 8. jp-j03-torii-snow-win (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_snow_win() -> None:
    """
    Winter snow-country crimson Myojin torii (64x48) crowned with sculpted crisp white
    3/4 snow pillows along its top & tie beams, delicate icicles, and snow-drifted bases.
    """
    cv = Canvas(64, 48)
    rd = P["red"]
    kr = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]

    draw_standard_myojin_frame(cv, rd, kr, y_base_kasagi=6, plaque_gold=True)

    # 1. Plump sculpted 3/4 snow pillow blanketing the entire curved kasagi (x=2..61)
    for x in range(2, 62):
        yb = 6 + myojin_sori_dy(x, 31.5)
        # Scalloped snow overhang depth (thicker puffs every few pixels)
        puff = 1 if ((x // 4) % 2 == 0 and 5 <= x <= 58) else 0
        is_end = x in (2, 61)
        if is_end:
            cv.set(x, yb - 1, cw[2])
            cv.set(x, yb, cw[4])
            cv.set(x, yb + 1, cw[1])
            continue
        # Upper snow crest outline / soft sky rim
        cv.set(x, yb - 2, cw[2])
        # Sunlit pure white snow top dome
        cv.set(x, yb - 1, wh[6] if x < 48 else cw[5])
        cv.set(x, yb, wh[6] if 8 <= x <= 40 else cw[5])
        # 3/4 snow pillow front curve
        cv.set(x, yb + 1, cw[4])
        # Cool blue-grey sculpted snow underside lip resting over black cap edge
        cv.set(x, yb + 2, cw[2] if puff == 0 else cw[4])
        if puff == 1:
            cv.set(x, yb + 3, cw[2])

    # Tiny glistening icicles hanging beneath snow eaves
    for ix in (8, 13, 24, 39, 50, 55):
        yb = 6 + myojin_sori_dy(ix, 31.5)
        cv.set(ix, yb + 7, gl[6])
        cv.set(ix, yb + 8, gl[5])
        if ix in (13, 50):
            cv.set(ix, yb + 9, cw[3])

    # 2. Crisp snow pillows along exposed 3/4 top surfaces of Nuki tie-beam & Gakuzuka top
    nuki_snow_spans = [(8, 14), (21, 27), (36, 42), (49, 55)]
    for sx0, sx1 in nuki_snow_spans:
        for x in range(sx0, sx1 + 1):
            cv.set(x, 16, cw[2])
            cv.set(x, 17, wh[6])
            cv.set(x, 18, cw[4])
            if (x + sx0) % 3 == 1:
                cv.set(x, 19, cw[3])
    # Snow cap on plaque frame
    cv.hline(28, 35, 9, cw[3])
    cv.hline(28, 35, 10, wh[6])

    # 3. Sculpted snow drifts mounded around both stone Kamebara bases
    # (Keeping center x=24..39 cleanly alpha=0!)
    for bx, side in [(11, "left"), (40, "right")]:
        # Outer & front snow drift (width 12px: x=11..22 and x=41..52)
        dx0 = 11 if side == "left" else 41
        dx1 = 22 if side == "left" else 52
        cv.hline(dx0 + 1, dx1, 46, cw[1])
        cv.hline(dx0, dx1, 45, cw[3])
        cv.hline(dx0 + 1, dx1 - 1, 44, cw[4])
        cv.hline(dx0 + 2, dx1 - 2, 43, wh[6])
        # Snow collar resting on top shoulder of kamebara stone
        px_base = 13 if side == "left" else 41
        cv.hline(px_base + 1, px_base + 3, 40, wh[6])
        cv.hline(px_base + 1, px_base + 3, 41, cw[4])
        cv.hline(px_base + 6, px_base + 8, 41, cw[5])
        cv.hline(px_base + 6, px_base + 8, 42, cw[3])

    cv.save("jp-j03-torii-snow-win")


# ---------------------------------------------------------------------------
# 9. jp-j03-torii-sakura-spr (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def gen_torii_sakura_spr() -> None:
    """
    Spring vermilion Myojin torii (64x48) framed by overhanging organic pastel-pink
    cherry-blossom boughs (multi-cluster, zero lollipop!) and drifted petals on stone bases.
    Center archway opening (x=24..39, y=22..47) remains cleanly transparent (alpha=0)!
    """
    cv = Canvas(64, 48)
    rd = P["red"]
    kr = P["kuro"]
    pk = P["pink"]
    wh = P["white"]
    dw = P["darkwood"]
    fl = P["foliage"]

    draw_standard_myojin_frame(cv, rd, kr, y_base_kasagi=6, plaque_gold=True)

    def draw_sakura_cluster(cx: int, cy: int, rx: int, ry: int) -> None:
        """Organic irregular blossom puff with top-left white-pink light & deep rose pockets."""
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                # Organic scalloped boundary (not a smooth geometric ellipse!)
                dist = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
                notch = ((dx * 3 + dy * 5 + cx) % 4 == 0) and dist > 0.62
                if dist > 1.05 or notch:
                    continue
                px, py = cx + dx, cy + dy
                if dy <= -ry + 1 and dx <= 0:
                    col = wh[6] if (px + py) % 2 == 0 else pk[5]
                elif dy <= 0 and dx <= 1:
                    col = pk[5] if (px * 2 + py) % 3 != 0 else pk[4]
                elif dy >= ry - 1 or dx >= rx - 1:
                    col = pk[2] if (px + py) % 2 == 0 else pk[3]
                else:
                    col = pk[4] if (px + py) % 2 == 0 else pk[3]
                cv.set(px, py, col)

    # 1. Left overhanging gnarled cherry branch & layered sakura blossom clusters (x=0..23, y=0..20)
    cv.line(0, 2, 12, 6, dw[1])
    cv.line(0, 3, 12, 7, dw[3])
    cv.line(8, 5, 18, 3, dw[2])
    cv.line(10, 7, 15, 13, dw[1])

    left_clusters = [
        (4, 5, 4, 3),
        (10, 4, 4, 3),
        (16, 4, 4, 3),
        (7, 9, 4, 3),
        (13, 9, 4, 3),
        (3, 12, 3, 3),
        (10, 14, 3, 2),
        (20, 6, 3, 2),
    ]
    for cx, cy, rx, ry in left_clusters:
        draw_sakura_cluster(cx, cy, rx, ry)
    # Peek of dark twig & fresh spring leaf buds inside left bough
    for tx, ty, tc in [
        (6, 6, dw[1]), (7, 7, dw[2]), (12, 6, dw[1]), (14, 5, fl[5]),
        (9, 11, fl[4]), (17, 7, fl[5]), (5, 8, pk[1]), (11, 8, pk[1]),
    ]:
        cv.set(tx, ty, tc)

    # 2. Right companion overhanging sakura sprig (x=46..63, y=0..14)
    cv.line(63, 2, 53, 5, dw[1])
    cv.line(63, 3, 54, 6, dw[3])
    for cx, cy, rx, ry in [(59, 4, 4, 3), (53, 5, 4, 3), (58, 9, 4, 3), (49, 7, 3, 2)]:
        draw_sakura_cluster(cx, cy, rx, ry)
    cv.set(56, 6, dw[1])
    cv.set(52, 8, fl[5])
    cv.set(60, 7, pk[1])

    # 3. Drifted pink petals resting on kasagi, nuki, & around granite pedestals
    # (Center walkway x=24..39, y=22..47 stays 100% alpha=0!)
    petals = [
        # Floating near left/right pillars
        (12, 19, pk[5]), (13, 24, pk[4]), (11, 28, pk[5]), (21, 25, pk[5]),
        (51, 15, pk[5]), (50, 24, pk[4]), (53, 29, pk[5]), (41, 23, pk[5]),
        # Settled on kasagi & nuki
        (25, 7, pk[5]), (26, 7, pk[4]), (38, 7, pk[5]), (23, 18, pk[5]), (40, 18, pk[4]),
        # Drifted around left pedestal (x=10..23, y=41..46)
        (11, 45, pk[4]), (12, 45, pk[5]), (14, 41, pk[5]), (15, 44, pk[4]),
        (19, 43, pk[5]), (20, 45, pk[4]), (21, 46, pk[5]), (22, 45, wh[6]),
        # Drifted around right pedestal (x=40..53, y=41..46)
        (41, 45, pk[5]), (43, 44, pk[4]), (47, 41, pk[5]), (48, 43, pk[5]),
        (50, 45, pk[4]), (51, 46, pk[5]), (52, 45, wh[6]),
    ]
    for px, py, pc in petals:
        cv.set(px, py, pc)

    cv.save("jp-j03-torii-sakura-spr")


# ---------------------------------------------------------------------------
# 10. jp-j03-shrine-name-pillar (16x48, 1x3, Class A)
# ---------------------------------------------------------------------------

def gen_shrine_name_pillar() -> None:
    """
    Tall carved light-granite Japanese shrine entrance name stele (社号標 shagohyo, 16x48, Class A).
    Strict Class A 3/4 rectangular depth:
    - Clear 4px 3/4 flat rectangular top plane on capstone (y=3..6) + 1px front bevel + 1px eave crease
    - Vertical straight shaft (zero trapezoid taper, zero isometric side face!)
    - Engraved vertical kanji calligraphy cartouche
    - Stepped 2-tier carved granite plinth with visible 3/4 top shelves & subtle moss accent
    """
    cv = Canvas(16, 48)
    st = P["stone"]
    ib = P["ibushi"]
    kr = P["kuro"]
    ms = P["moss"]

    # Ground contact shadow (bottom-right)
    cv.hline(2, 14, 46, P["asphalt"][1])
    cv.set(15, 45, P["asphalt"][1])

    # 1. Lower wide foundation plinth (x=1..14, y=39..45) — Class A 3px 3/4 top shelf + 3px front
    cv.hline(1, 14, 39, st[0])
    cv.hline(2, 13, 40, st[6])   # 3/4 top plane back
    cv.hline(2, 13, 41, ib[7])   # 3/4 top plane front lit
    cv.hline(2, 13, 42, st[5])   # front edge bevel
    cv.rect(2, 43, 13, 44, st[4])  # vertical ashlar front face
    cv.hline(2, 6, 43, st[5])
    # Subtle ashlar block joint & moss touch on plinth corner
    cv.vline(8, 43, 44, st[2])
    cv.set(2, 44, ms[3])
    cv.set(3, 44, ms[2])
    cv.set(12, 44, st[2])
    cv.set(13, 43, st[3])
    cv.set(13, 44, st[2])
    cv.vline(1, 40, 45, st[1])
    cv.vline(14, 40, 45, st[0])
    cv.hline(1, 14, 45, st[0])

    # 2. Upper stepped lotus/chamfer collar plinth (x=3..12, y=35..40) — 2px 3/4 top + 3px front
    cv.hline(3, 12, 35, st[1])
    cv.hline(4, 11, 36, ib[7])   # 3/4 collar top shelf
    cv.hline(4, 11, 37, st[5])   # front lip
    cv.hline(4, 11, 38, st[4])   # carved lotus molding front
    cv.hline(4, 11, 39, st[2])   # base crease onto lower plinth
    # Lotus petal carvings along y=38
    for lx in (5, 7, 9):
        cv.set(lx, 38, st[5])
        cv.set(lx + 1, 38, st[3])
    cv.vline(3, 36, 39, st[1])
    cv.vline(12, 36, 39, st[0])

    # 3. Main vertical granite stele monolith shaft & Class A 3/4 top plane (x=4..11, y=2..35)
    # Top capstone plane: 4px deep flat 3/4 top surface (y=3..6) + 1px front edge (y=7) + 1px crease (y=8)
    cv.hline(4, 11, 2, st[0])    # back top edge
    cv.hline(5, 10, 3, st[6])    # 3/4 top row 1
    cv.hline(5, 10, 4, ib[7])    # 3/4 top row 2
    cv.hline(5, 10, 5, ib[7])    # 3/4 top row 3
    cv.hline(5, 10, 6, P["white"][6])  # 3/4 sunlit front crest
    cv.hline(5, 10, 7, st[4])    # chamfered front lip
    cv.hline(5, 10, 8, st[2])    # under-bevel shadow line

    # Vertical stele front face (x=4..11, y=9..35) — strictly parallel vertical edges
    for y in range(3, 36):
        cv.set(4, y, st[1])      # left dark stone outline
        cv.set(11, y, st[0])     # right shadow outline
        if y >= 9:
            cv.set(5, y, ib[7] if y < 26 else st[6])   # sunlit left granite bevel
            cv.set(6, y, ib[6])
            cv.set(7, y, ib[6])
            cv.set(8, y, st[5])
            cv.set(9, y, st[5])
            cv.set(10, y, st[3])                       # right shaded bevel
    cv.hline(5, 10, 35, st[1])

    # Recessed vertical inscription border box (x=6..9, y=10..33)
    cv.hline(6, 9, 10, st[3])
    cv.hline(6, 9, 33, ib[7])
    for y in range(11, 33):
        cv.set(6, y, st[4])
        cv.set(9, y, ib[6])

    # Crisp dark-ink engraved shrine calligraphy (4 vertical kanji characters: 稲 荷 神 社)
    glyph_rows = [
        # Glyph 1 (y=12..15)
        (12, [7, 8]), (13, [7]), (14, [7, 8]), (15, [8]),
        # Glyph 2 (y=17..20)
        (17, [7, 8]), (18, [8]), (19, [7, 8]), (20, [7]),
        # Glyph 3 (y=22..25)
        (22, [7]), (23, [7, 8]), (24, [7, 8]), (25, [8]),
        # Glyph 4 (y=27..31)
        (27, [7, 8]), (28, [7]), (29, [7, 8]), (31, [7, 8]),
    ]
    for gy, gxs in glyph_rows:
        for gx in gxs:
            cv.set(gx, gy, kr[1])
            # Chisel catchlight below stroke
            if cv.get(gx, gy + 1) != kr[1]:
                cv.set(gx, gy + 1, ib[7])

    cv.save("jp-j03-shrine-name-pillar")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-torii-vermilion-n", 4, 3, "C"),
    ("jp-j03-torii-wood-faded", 4, 3, "C"),
    ("jp-j03-torii-stone-moss", 4, 3, "C"),
    ("jp-j03-torii-senbon-front", 3, 3, "C"),
    ("jp-j03-torii-senbon-side", 4, 3, "C"),
    ("jp-j03-torii-ruined", 4, 3, "C"),
    ("jp-j03-torii-sealed", 4, 3, "C"),
    ("jp-j03-torii-snow-win", 4, 3, "C"),
    ("jp-j03-torii-sakura-spr", 4, 3, "C"),
    ("jp-j03-shrine-name-pillar", 1, 3, "A"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 288
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b01 - Torii 10x 4x QA Contact Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(44, 50, 60, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (200 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 96, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 86, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(90, 120, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(90, 120, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_torii_vermilion_n()
    gen_torii_wood_faded()
    gen_torii_stone_moss()
    gen_torii_senbon_front()
    gen_torii_senbon_side()
    gen_torii_ruined()
    gen_torii_sealed()
    gen_torii_snow_win()
    gen_torii_sakura_spr()
    gen_shrine_name_pillar()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
