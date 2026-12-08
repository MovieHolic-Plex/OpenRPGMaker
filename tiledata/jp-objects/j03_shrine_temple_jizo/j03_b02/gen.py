#!/usr/bin/env python3
"""
J03 (j03_shrine_temple_jizo) — Batch j03_b02
지장보살(お地蔵様) & 도조신 풀 바리에이션 10종

Pure 1-Pass procedural pixel-art generator locked 100% to fable-city.json:
- Palette violations (pv) = 0
- Alpha violations (av) = 0 (strict binary alpha 0 or 255)
- Pure black (#000000) = 0 px (material-specific dark ramp outlines & shadows)
- Strict 3/4 top-down RPG perspective (Form-Class A & C compliant)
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


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    _RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW_PAL.items()
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ==============================================================================
# Shared Carved-Granite Jizo & Foliage Helpers
# ==============================================================================
def draw_lotus_base(
    c: Canvas,
    cx: int,
    y_top: int,
    half_w: int = 5,
    mossy: bool = True,
    snowy: bool = False,
) -> None:
    """Carved 3/4 lotus stone pedestal (蓮華座) with elliptical top & petal front."""
    st = P["stone"]
    ib = P["ibushi"]
    ms = P["moss"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Bottom-right ground contact shadow
    c.hline(cx - half_w + 1, cx + half_w + 1, y_top + 5, kr[0])
    c.hline(cx - half_w + 2, cx + half_w, y_top + 6, kr[0])

    # Lower plinth block (y_top+3 .. y_top+4)
    for x in range(cx - half_w, cx + half_w + 1):
        shade = st[4] if x < cx else (st[3] if x <= cx + half_w - 2 else st[1])
        c.set(x, y_top + 3, shade)
        c.set(x, y_top + 4, st[2] if x < cx + half_w - 1 else st[0])
    c.set(cx - half_w, y_top + 3, st[1])
    c.set(cx - half_w, y_top + 4, st[0])
    c.set(cx + half_w, y_top + 4, kr[0])

    # Lotus petal middle waist (y_top+2)
    for x in range(cx - half_w + 1, cx + half_w):
        is_petal = ((x - cx) % 2 == 0)
        col = ib[6] if (is_petal and x <= cx) else (st[4] if is_petal else st[2])
        if x >= cx + half_w - 2:
            col = st[1]
        c.set(x, y_top + 2, col)
    c.set(cx - half_w, y_top + 2, st[1])
    c.set(cx + half_w, y_top + 2, st[0])

    # 3/4 elliptical top disc (y_top .. y_top+1)
    c.hline(cx - half_w + 2, cx + half_w - 2, y_top, ib[6])
    c.hline(cx - half_w + 1, cx + half_w - 1, y_top + 1, st[5])
    c.set(cx - half_w + 1, y_top, st[2])
    c.set(cx + half_w - 1, y_top, st[2])
    c.set(cx - half_w, y_top + 1, st[2])
    c.set(cx + half_w, y_top + 1, st[1])

    if mossy and not snowy:
        c.set(cx - half_w + 1, y_top + 3, ms[3])
        c.set(cx - half_w + 2, y_top + 4, ms[2])
        c.set(cx + half_w - 1, y_top + 3, ms[2])
    if snowy:
        c.hline(cx - half_w + 1, cx - 1, y_top + 1, wh[6])
        c.set(cx + half_w - 1, y_top + 1, cw[4])
        c.set(cx - half_w, y_top + 3, wh[5])
        c.set(cx - half_w + 1, y_top + 3, cw[4])


def draw_jizo_figure(
    c: Canvas,
    cx: int,
    y_head: int,
    body_h: int = 12,
    cap_ramp: list[tuple[int, int, int, int]] | None = None,
    bib_ramp: list[tuple[int, int, int, int]] | None = None,
    moss_level: int = 1,
    prayer_hands: bool = True,
    snowy: bool = False,
    stone_ramp: str = "ibushi",
) -> None:
    """
    Draw a carved 3/4 stone Jizo figure centered at cx (width ~9px: cx-4..cx+4).
    y_head is top of the bare head (cap sits 1-2px higher if worn).
    """
    ib = P[stone_ramp]
    st = P["stone"]
    ms = P["moss"]
    fl = P["foliage"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Map indices safely across 6- or 8-step stone ramps
    s_dark = st[0]
    s_out = ib[1] if len(ib) >= 7 else ib[0]
    s_shd = ib[3] if len(ib) >= 7 else ib[2]
    s_mid = ib[5] if len(ib) >= 7 else ib[3]
    s_lit = ib[6] if len(ib) >= 7 else ib[4]
    s_hi = ib[7] if len(ib) >= 8 else ib[-1]

    # 1. Lower carved monastic robe body (y_shoulders .. y_foot)
    y_sh = y_head + 6
    y_foot = y_sh + body_h - 1
    for dy in range(body_h):
        y = y_sh + dy
        hw = 3 if dy == 0 else 4
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw:
                col = s_out if dy > 1 else s_shd
            elif dx == hw:
                col = s_dark if dy > 2 else s_out
            elif dx <= -1:
                col = s_lit if dy < body_h - 2 else s_mid
            elif dx == 0:
                col = s_mid
            elif dx <= 2:
                col = s_mid if dy < 4 else s_shd
            else:
                col = s_shd
            c.set(x, y, col)

    # Vertical carved robe pleat lines on lower skirt
    if body_h >= 8:
        for y in range(y_sh + 5, y_foot):
            c.set(cx - 1, y, s_shd)
            c.set(cx, y, s_lit)
            c.set(cx + 2, y, s_out)
    # Bottom hem outline
    c.hline(cx - 3, cx + 3, y_foot, s_out)

    # 2. Cloth Bib (前掛け maekake) draped warmly over chest
    if bib_ramp is not None:
        b = bib_ramp
        # Neck tie wrap (y_sh .. y_sh+1)
        c.hline(cx - 3, cx + 3, y_sh, b[3])
        c.set(cx - 3, y_sh, b[1])
        c.set(cx + 3, y_sh, b[0])
        c.set(cx - 2, y_sh, b[4])
        # Rounded bib apron (y_sh+1 .. y_sh+5)
        for dy, hw in [(1, 4), (2, 4), (3, 3), (4, 3), (5, 2)]:
            y = y_sh + dy
            if y >= y_foot:
                break
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if dx == -hw or (dy == 5 and abs(dx) == hw):
                    col = b[1]
                elif dx == hw:
                    col = b[0]
                elif dy == 1 and dx <= 0:
                    col = b[5] if len(b) > 5 else b[4]
                elif dx <= 0:
                    col = b[4]
                elif dx == 1:
                    col = b[3]
                else:
                    col = b[2]
                c.set(x, y, col)
        # Crisp dark bib bottom ruffle contour
        if y_sh + 5 < y_foot:
            c.hline(cx - 1, cx + 1, y_sh + 5, b[2])
            c.hline(cx - 1, cx + 1, y_sh + 6, b[0])

    # 3. Clasped stone prayer hands (合掌) peeking tenderly at chest/belly
    if prayer_hands and body_h >= 8:
        hy = y_sh + 4
        c.set(cx - 1, hy, s_hi)
        c.set(cx, hy, s_lit)
        c.set(cx - 1, hy + 1, s_lit)
        c.set(cx, hy + 1, s_shd)

    # 4. Round 3/4 Carved Granite Head (y_head .. y_head+5, width 7px: cx-3..cx+3)
    head_rows = [
        (0, 2),
        (1, 3),
        (2, 3),
        (3, 3),
        (4, 3),
        (5, 2),
    ]
    for dy, hw in head_rows:
        y = y_head + dy
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dy == 0:
                col = s_hi if dx <= 0 else (s_lit if dx == 1 else s_mid)
            elif dy == 5:
                col = s_mid if dx < 0 else s_shd
            elif dx == -hw:
                col = s_shd if dy <= 2 else s_out
            elif dx == hw:
                col = s_out
            elif dy == 1 and dx <= 0:
                col = s_hi
            elif dx <= 0:
                col = s_lit
            elif dx == 1:
                col = s_mid
            else:
                col = s_shd
            c.set(x, y, col)

    # Outline crown & ears cleanly
    c.hline(cx - 2, cx + 1, y_head - 1, s_shd)
    c.set(cx + 2, y_head - 1, s_out)

    # Serene closed curved Jizo eyes & tiny peaceful smile
    c.set(cx - 2, y_head + 3, s_out)
    c.set(cx - 1, y_head + 3, s_shd)
    c.set(cx + 1, y_head + 3, s_shd)
    c.set(cx + 2, y_head + 3, s_out)
    c.set(cx, y_head + 4, s_shd)

    # 5. Knit wool cap (頭巾 zukin) if worn
    if cap_ramp is not None:
        cp = cap_ramp
        c.hline(cx - 2, cx + 2, y_head - 2, cp[1])
        c.hline(cx - 2, cx + 1, y_head - 1, cp[4])
        c.set(cx - 1, y_head - 2, cp[4])
        c.set(cx, y_head - 2, cp[3])
        c.set(cx + 2, y_head - 1, cp[2])
        # Ribbed knit brim hugging top of forehead (y_head .. y_head+1)
        for dx in range(-3, 4):
            x = cx + dx
            if dx == -3:
                col = cp[1]
            elif dx == 3:
                col = cp[0]
            elif dx <= -1:
                col = cp[5] if len(cp) > 5 else cp[4]
            elif dx <= 1:
                col = cp[3] if (dx % 2 == 0) else cp[4]
            else:
                col = cp[2]
            c.set(x, y_head, col)
        c.set(cx - 3, y_head + 1, cp[2])
        c.set(cx + 3, y_head + 1, cp[0])

    # 6. Organic moss touches
    if moss_level >= 1 and not snowy:
        c.set(cx + 2, y_foot - 1, ms[2])
        c.set(cx - 3, y_foot - 1, ms[3])
        if cap_ramp is None:
            c.set(cx + 1, y_head, ms[3])
            c.set(cx + 2, y_head + 1, ms[2])
    if moss_level >= 2 and not snowy:
        c.set(cx - 1, y_head - 1, ms[4])
        c.set(cx, y_head, ms[3])
        c.set(cx + 1, y_head, ms[4])
        c.set(cx - 3, y_sh + 1, ms[3])
        c.set(cx + 3, y_sh + 2, ms[2])
        c.set(cx - 2, y_foot - 2, ms[4])
        c.set(cx - 3, y_foot - 2, fl[3])
        c.set(cx + 2, y_foot - 2, ms[3])

    if snowy:
        c.set(cx - 3, y_sh, wh[6])
        c.set(cx + 3, y_sh, cw[4])
        c.set(cx - 2, y_foot - 1, wh[5])


def draw_wildflower_tuft(
    c: Canvas,
    x: int,
    y_base: int,
    petal_col: tuple[int, int, int, int],
    center_col: tuple[int, int, int, int] | None = None,
) -> None:
    fl = P["foliage"]
    c.set(x, y_base, fl[1])
    c.set(x - 1, y_base, fl[2])
    c.set(x + 1, y_base, fl[0])
    c.set(x, y_base - 1, fl[3])
    c.set(x - 1, y_base - 1, fl[4])
    c.set(x + 1, y_base - 1, fl[2])
    c.set(x, y_base - 2, petal_col)
    if center_col is not None:
        c.set(x - 1, y_base - 2, petal_col)
        c.set(x, y_base - 3, petal_col)
        c.set(x, y_base - 2, center_col)


# ==============================================================================
# 1. jp-j03-jizo-single-red (16x32, 1x2, Form-Class C)
# Gentle mossy carved-stone Japanese Jizo statue wearing a bright crimson cloth
# bib and knit cap beside tiny wild flowers.
# ==============================================================================
def gen_jizo_single_red() -> None:
    c = Canvas(16, 32)
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    pk = P["pink"]
    fl = P["foliage"]
    ms = P["moss"]

    # Mossy grass bed under stone lotus pedestal
    c.hline(1, 14, 29, fl[1])
    c.hline(2, 14, 30, fl[0])
    c.set(1, 28, fl[3])
    c.set(2, 28, ms[3])
    c.set(13, 28, fl[2])
    c.set(14, 28, fl[3])

    # Carved lotus pedestal (cx=8, y=23..28)
    draw_lotus_base(c, cx=8, y_top=23, half_w=5, mossy=True)

    # Gentle Jizo figure (cx=8, y_head=6, body_h=12 -> y=4..23)
    draw_jizo_figure(
        c,
        cx=8,
        y_head=6,
        body_h=12,
        cap_ramp=rd,
        bib_ramp=rd,
        moss_level=1,
        prayer_hands=True,
    )

    # Tiny wild flowers tucked beside pedestal left & right
    draw_wildflower_tuft(c, 2, 28, yl[5])
    c.set(1, 26, wh[6])
    c.set(1, 27, fl[4])
    draw_wildflower_tuft(c, 13, 28, pk[5], yl[4])

    c.save("jp-j03-jizo-single-red")


# ==============================================================================
# 2. jp-j03-jizo-trio-offer (48x32, 3x2, Form-Class C)
# Three serene stone Jizo statues lined on a mossy low granite plinth wearing
# red bibs with bamboo flower vases and ceramic water cups.
# ==============================================================================
def gen_jizo_trio_offer() -> None:
    c = Canvas(48, 32)
    st = P["stone"]
    ib = P["ibushi"]
    rd = P["red"]
    ak = P["aka"]
    ms = P["moss"]
    fl = P["foliage"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    yl = P["yellow"]
    pk = P["pink"]
    kr = P["kuro"]

    # 1. Opaque bottom-right contact shadow
    c.hline(4, 45, 29, kr[0])
    c.hline(6, 46, 30, kr[0])
    c.vline(45, 24, 29, kr[0])

    # 2. Low 3/4 mossy granite plinth (x=3..44, top y=21..24, front y=25..28)
    # 4px deep flat 3/4 stone top plane
    for y in range(21, 25):
        for x in range(3, 45):
            col = ib[6] if (y == 21 and x < 38) else (st[5] if x < 40 else st[4])
            if (x + y * 3) % 11 == 0:
                col = st[4]
            c.set(x, y, col)
    c.hline(3, 44, 21, st[2])
    c.hline(4, 42, 24, ib[7])  # crisp front 3/4 top edge bevel
    c.vline(3, 21, 28, st[1])
    c.vline(44, 21, 28, st[0])

    # 4px front vertical stone masonry face (y=25..28)
    for y in range(25, 29):
        for x in range(4, 44):
            if y == 25:
                col = st[3]
            elif y == 28:
                col = st[0]
            else:
                col = st[4] if x < 32 else st[2]
            c.set(x, y, col)
    # Block joints & creeping moss on plinth
    for jx in (16, 31):
        c.vline(jx, 25, 28, st[1])
        c.vline(jx + 1, 25, 27, st[5])
    for mx, my in [(5, 22), (6, 25), (7, 26), (17, 27), (29, 22), (30, 26), (41, 27), (42, 26)]:
        c.set(mx, my, ms[3] if my < 26 else ms[2])
    c.set(6, 27, ms[4])
    c.set(42, 27, fl[2])

    # 3. Mini circular stone seats + Three individualized serene Jizo statues
    centers = [12, 24, 36]
    for cx in centers:
        c.hline(cx - 4, cx + 4, 22, st[2])
        c.hline(cx - 3, cx + 3, 21, ib[5])

    # Left Jizo (cx=12, bare mossy head, bright crimson bib, holding tiny shakujo staff)
    draw_jizo_figure(c, cx=12, y_head=6, body_h=11, cap_ramp=None, bib_ramp=rd, moss_level=1)
    # Tiny pewter/brass monk staff (錫杖 shakujo) held at right hand
    c.vline(16, 11, 21, P["steel"][3])
    c.set(16, 10, yl[4])
    c.set(15, 11, yl[3])
    c.set(17, 11, yl[2])

    # Center Jizo (cx=24, slightly taller elder Jizo with red knit cap & deep red bib)
    draw_jizo_figure(c, cx=24, y_head=5, body_h=12, cap_ramp=rd, bib_ramp=rd, moss_level=1)

    # Right Jizo (cx=36, bare round stone head, warm aka-vermilion bib, moss on shoulder)
    draw_jizo_figure(c, cx=36, y_head=6, body_h=11, cap_ramp=None, bib_ramp=ak, moss_level=1)
    c.set(34, 12, ms[3])
    c.set(38, 6, ms[3])

    # 4. Two green bamboo flower vases (花立) at left (x=5..6) & right (x=41..42)
    for vx in (5, 41):
        # Bamboo tube (y=17..23)
        for y in range(17, 24):
            c.set(vx, y, gr[4] if y != 20 else gr[2])
            c.set(vx + 1, y, gr[2] if y != 20 else gr[1])
            c.set(vx + 2, y, fl[0])
        c.hline(vx, vx + 1, 17, gr[5])
        c.set(vx + 2, 23, kr[0])
        # Bouquet of shrine offering flowers (chrysanthemum & pink aster)
        c.set(vx, 16, fl[3])
        c.set(vx + 1, 15, fl[4])
        c.set(vx - 1, 15, fl[2])
        c.set(vx, 14, yl[5])
        c.set(vx - 1, 14, yl[4])
        c.set(vx + 1, 13, pk[5])
        c.set(vx + 2, 14, rd[4])
        c.set(vx, 13, wh[6])

    # 5. Three tiny white ceramic water offering cups (湯呑み) in front of each Jizo
    for cx in centers:
        ux = cx - 1
        c.set(ux, 21, wh[6])
        c.set(ux + 1, 21, gl[5])  # water glint in 3/4 rim
        c.set(ux + 2, 21, cw[4])
        c.set(ux, 22, wh[5])
        c.set(ux + 1, 22, cw[4])
        c.set(ux + 2, 22, cw[2])
        c.set(ux + 1, 23, cw[1])
        c.set(ux + 2, 23, st[1])

    # Grass tufts at front base corners
    draw_wildflower_tuft(c, 2, 28, yl[4])
    draw_wildflower_tuft(c, 45, 28, wh[6])

    c.save("jp-j03-jizo-trio-offer")


# ==============================================================================
# 3. jp-j03-jizo-rokujizo (64x32, 4x2, Form-Class A)
# Iconic Japanese crossroads Six-Jizo (Rokujizo) row sheltered under a weathered
# cedar-shingle awning with six red-bibbed stone statues.
# ==============================================================================
def gen_jizo_rokujizo() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["stone"]
    ib = P["ibushi"]
    rd = P["red"]
    ak = P["aka"]
    ms = P["moss"]
    fl = P["foliage"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    kr = P["kuro"]

    # 1. Ground shadow & long 3/4 granite plinth (x=3..60, y=22..29)
    c.hline(4, 61, 29, kr[0])
    c.hline(5, 62, 30, kr[0])
    c.vline(61, 24, 29, kr[0])

    # 3/4 stone plinth top surface (y=22..24)
    for y in range(22, 25):
        for x in range(3, 61):
            col = st[5] if y < 24 else ib[6]
            if x > 54:
                col = st[4]
            c.set(x, y, col)
    c.hline(3, 60, 22, st[2])
    # Front masonry face (y=25..28)
    for y in range(25, 29):
        for x in range(3, 61):
            if x == 3:
                col = st[1]
            elif x == 60 or y == 28:
                col = st[0]
            elif y == 25:
                col = st[3]
            else:
                col = st[4] if (x % 12 != 0) else st[1]
            c.set(x, y, col)
    for mx in (6, 7, 19, 34, 48, 57, 58):
        c.set(mx, 27, ms[2])
        c.set(mx + 1, 26, ms[3])

    # Dark back timber shelter shadow behind the 6 Jizos (x=5..58, y=11..22)
    c.rect(5, 11, 58, 22, dw[1])
    c.hline(5, 58, 11, dw[0])
    # Horizontal rear wooden tie-rail visible between Jizos
    c.hline(6, 57, 17, dw[2])
    c.hline(6, 57, 18, dw[0])

    # Rear timber posts
    for px_x in (6, 57):
        c.vline(px_x, 11, 22, dw[2])

    # 2. Six distinct red-bibbed stone Jizo statues (六地蔵, centers spaced across shelter)
    # Compact 7px-wide statues so all 6 read crisply side-by-side without merging!
    jizo_centers = [10, 18, 26, 35, 43, 51]
    for idx, cx in enumerate(jizo_centers):
        bib = rd if (idx % 2 == 0) else ak
        wear_cap = idx in (1, 4)
        yh = 12 if (idx % 3 != 1) else 11

        # Robe body (y=yh+5 .. 22, width 5px: cx-2..cx+2)
        for y in range(yh + 5, 23):
            c.set(cx - 3, y, ib[1])
            c.set(cx - 2, y, ib[6])
            c.set(cx - 1, y, ib[5])
            c.set(cx, y, ib[5])
            c.set(cx + 1, y, ib[3])
            c.set(cx + 2, y, ib[1])
        c.hline(cx - 2, cx + 2, 23, st[2])  # lotus seat rim

        # Red cloth bib (y=yh+5 .. yh+8)
        c.hline(cx - 2, cx + 1, yh + 5, bib[4])
        c.set(cx + 2, yh + 5, bib[2])
        for dy in (6, 7):
            c.set(cx - 2, yh + dy, bib[3])
            c.set(cx - 1, yh + dy, bib[5] if dy == 6 else bib[4])
            c.set(cx, yh + dy, bib[4])
            c.set(cx + 1, yh + dy, bib[2])
            c.set(cx + 2, yh + dy, bib[0])
        c.hline(cx - 1, cx + 1, yh + 8, bib[2])
        c.set(cx, yh + 8, wh[5])  # tiny clasped stone hands over bib edge

        # Round carved granite head (y=yh .. yh+4, width 5px: cx-2..cx+2)
        c.hline(cx - 1, cx + 1, yh, ib[7])
        for dy in range(1, 4):
            c.set(cx - 2, yh + dy, ib[5] if dy == 1 else ib[3])
            c.set(cx - 1, yh + dy, ib[7] if dy == 1 else ib[6])
            c.set(cx, yh + dy, ib[6])
            c.set(cx + 1, yh + dy, ib[4])
            c.set(cx + 2, yh + dy, ib[1])
        c.hline(cx - 1, cx + 1, yh + 4, ib[4])
        # Serene closed eyes
        c.set(cx - 1, yh + 2, ib[2])
        c.set(cx + 1, yh + 2, ib[2])

        if wear_cap:
            c.hline(cx - 1, cx + 1, yh - 1, rd[4])
            c.hline(cx - 2, cx + 1, yh, rd[4])
            c.set(cx - 1, yh, rd[5])
            c.set(cx + 2, yh, rd[1])

        # Tiny offering pebble or white water cup at plinth front
        if idx in (0, 2, 5):
            c.set(cx, 23, wh[6])
            c.set(cx, 24, cw[3])
        else:
            c.set(cx, 24, yl[4] if idx == 3 else ib[7])

    # 3. Front cedar timber posts (x=4..5 and x=58..59, y=10..24) — strict vertical sides!
    for px_x in (4, 58):
        for y in range(10, 25):
            c.set(px_x, y, wd[4] if px_x == 4 else wd[3])
            c.set(px_x + 1, y, wd[2] if px_x == 4 else wd[1])
        c.vline(px_x - 1 if px_x == 4 else px_x + 2, 10, 24, dw[0])

    # 4. Form-Class A Weathered Cedar-Shingle Awning Roof (x=2..61, y=2..10)
    # Strict orthographic 3/4 rectangular roof plane (vertical left/right edges x=2 & x=61!)
    # Ridge beam cap (y=2..3)
    c.hline(2, 61, 2, wd[1])
    c.hline(3, 60, 3, cd[5])
    c.hline(3, 60, 4, wd[2])
    c.set(2, 3, wd[1])
    c.set(61, 3, dw[0])

    # 6px deep 3/4 shingle slope (y=4..9) with overlapping horizontal courses & vertical shingle splits
    for y in range(4, 10):
        course = (y - 4) // 2
        is_lip = (y in (5, 7, 9))
        for x in range(3, 61):
            split = ((x + course * 5) % 6 == 0)
            if split:
                col = wd[1] if y >= 7 else wd[2]
            elif is_lip:
                col = cd[4] if x < 48 else cd[3]
            else:
                col = cd[3] if (x + y) % 5 else cd[4]
                if x > 50:
                    col = wd[3]
            c.set(x, y, col)
        c.set(2, y, wd[1])
        c.set(61, y, dw[0])

    # Crisp 1px front eave edge (y=10) + 1px deep under-eave fascia shadow (y=11)
    c.hline(2, 54, 10, cd[5])
    c.hline(55, 61, 10, cd[3])
    c.set(2, 10, wd[1])
    c.set(61, 10, dw[0])
    c.hline(3, 60, 11, dw[0])

    # Organic weathered moss patches across cedar shingle roof
    moss_patches = [
        (7, 4), (8, 4), (9, 5), (8, 5),
        (23, 6), (24, 6), (25, 6), (24, 7),
        (44, 4), (45, 4), (46, 5), (45, 5),
        (53, 7), (54, 8), (55, 8), (56, 7),
    ]
    for idx, (mx, my) in enumerate(moss_patches):
        c.set(mx, my, ms[4] if idx % 3 == 0 else (ms[3] if idx % 2 == 0 else ms[2]))

    # Small bamboo flower tube at far right of plinth (x=55..56)
    c.vline(55, 19, 23, P["green"][3])
    c.vline(56, 19, 23, fl[1])
    c.set(55, 18, yl[5])
    c.set(56, 17, rd[4])
    c.set(54, 18, fl[4])

    c.save("jp-j03-jizo-rokujizo")


# ==============================================================================
# 4. jp-j03-jizo-hokora-roof (32x32, 2x2, Form-Class A)
# Petite dark-tiled timber roadside shrine box (hokora) sheltering a red-bibbed
# stone Jizo, tiny candle, and white offering saucer.
# ==============================================================================
def gen_jizo_hokora_roof() -> None:
    c = Canvas(32, 32)
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    ib = P["ibushi"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]

    # 1. Ground shadow & 3/4 stepped stone foundation (x=4..27, y=24..29)
    c.hline(5, 29, 29, kr[0])
    c.hline(6, 28, 30, kr[0])
    c.vline(28, 25, 29, kr[0])

    # Stone foundation top step (y=24..25) & front blocks (y=26..28)
    c.rect(4, 24, 27, 25, st[5])
    c.hline(4, 27, 25, ib[6])
    for y in range(26, 29):
        for x in range(4, 28):
            if x == 4:
                col = st[1]
            elif x == 27 or y == 28:
                col = st[0]
            elif x in (11, 20):
                col = st[1]
            else:
                col = st[4] if x < 20 else st[3]
            c.set(x, y, col)
    c.set(5, 27, ms[3])
    c.set(6, 27, ms[2])
    c.set(25, 27, ms[2])
    c.set(26, 26, ms[3])

    # 2. Timber shrine box body (x=5..26, y=11..23) — strict vertical edges!
    # Recessed dark sanctum interior (x=8..23, y=11..22)
    c.rect(8, 11, 23, 22, dw[1])
    c.hline(8, 23, 11, dw[0])
    c.vline(8, 11, 22, dw[0])
    c.vline(23, 11, 22, dw[0])
    # Warm ambient candle glow on wooden back wall
    for gx in range(9, 14):
        for gy in range(16, 22):
            if (gx - 10) ** 2 + (gy - 19) ** 2 <= 9:
                c.set(gx, gy, dw[3])

    # Left & Right cedar box walls / open folded lattice doors (x=5..7 & x=24..26)
    for y in range(11, 23):
        c.set(5, y, wd[1])
        c.set(6, y, cd[4] if y % 3 else wd[3])
        c.set(7, y, cd[3])
        c.set(24, y, wd[3])
        c.set(25, y, wd[2] if y % 3 else wd[1])
        c.set(26, y, dw[0])

    # 3. Sheltered red-bibbed stone Jizo inside sanctum (cx=16, y=12..22)
    # Body & red bib
    for y in range(17, 23):
        for dx in range(-3, 4):
            col = ib[5] if dx <= 0 else (ib[3] if dx <= 2 else ib[1])
            c.set(16 + dx, y, col)
    c.hline(13, 18, 17, rd[4])
    for y in (18, 19):
        c.set(13, y, rd[3])
        c.set(14, y, rd[5] if y == 18 else rd[4])
        c.set(15, y, rd[4])
        c.set(16, y, rd[4])
        c.set(17, y, rd[3])
        c.set(18, y, rd[1])
    c.hline(14, 17, 20, rd[2])
    c.set(15, 20, ib[7])  # prayer hands
    c.set(16, 20, ib[5])
    # Head (y=12..16)
    c.hline(14, 17, 12, ib[6])
    for y in range(13, 16):
        c.set(13, y, ib[4])
        c.set(14, y, ib[7] if y == 13 else ib[6])
        c.set(15, y, ib[6])
        c.set(16, y, ib[6])
        c.set(17, y, ib[4])
        c.set(18, y, ib[2])
    c.hline(14, 17, 16, ib[4])
    c.set(14, 14, ib[2])  # closed left eye
    c.set(17, 14, ib[2])  # closed right eye

    # 4. Cedar altar sill shelf (x=5..26, y=22..24) in 3/4 view
    c.hline(5, 26, 22, cd[4])
    c.hline(5, 25, 23, cd[5])
    c.set(26, 23, wd[2])
    c.hline(5, 26, 24, wd[2])

    # Tiny lit white candle on brass saucer on left of sill (x=10, y=18..22)
    c.hline(9, 11, 22, yl[2])
    c.vline(10, 20, 21, wh[6])
    c.set(10, 19, yl[5])  # bright candle core
    c.set(10, 18, og[4])  # flame tip
    c.set(9, 19, og[3])

    # White porcelain offering saucer with golden mikan on right of sill (x=20..23, y=21..23)
    c.hline(20, 23, 22, wh[6])
    c.hline(20, 23, 23, cw[3])
    c.set(21, 21, og[4])  # tiny mikan offering on white saucer
    c.set(22, 21, og[3])

    # 5. Form-Class A Dark-Tiled Kawara Roof (x=2..29, y=2..10) — 9px deep 3/4 roof!
    # Heavy horizontal ridge beam (棟 mune) + Onigawara end-caps (y=2..3)
    c.hline(3, 28, 2, kw[1])
    c.hline(4, 27, 3, kw[5])
    c.hline(4, 27, 4, kw[2])
    # Sculpted Onigawara end tiles at left & right ridge tips
    c.rect(3, 2, 4, 4, kw[4])
    c.set(3, 2, kw[6])
    c.rect(27, 2, 28, 4, kw[3])
    c.set(27, 2, kw[5])
    c.set(28, 4, kw[0])

    # 6px 3/4 vertical-ribbed dark kawara tile slope (y=4..9, x=2..29)
    for y in range(5, 10):
        for x in range(3, 29):
            rib = ((x - 3) % 3 == 0)
            if rib:
                col = kw[5] if (y < 8 and x < 23) else kw[4]
            else:
                col = kw[2] if ((x - 3) % 3 == 1) else kw[1]
                if y == 9:
                    col = kw[1]
            c.set(x, y, col)
        c.set(2, y, kw[1])
        c.set(29, y, kw[0])
    c.set(2, 4, kw[1])
    c.set(29, 4, kw[0])

    # Scalloped round eave drip-tiles (軒丸瓦) along y=10 + deep eave shadow y=11
    for x in range(2, 30):
        is_roundel = ((x - 3) % 3 == 0) and (2 < x < 29)
        c.set(x, 10, kw[6] if (is_roundel and x < 22) else (kw[4] if is_roundel else kw[1]))
    c.set(29, 10, kw[0])
    c.hline(4, 27, 11, kr[0])

    # Tiny moss patch on right roof tiles + grass tufts beside base
    c.set(23, 6, ms[3])
    c.set(24, 7, ms[2])
    draw_wildflower_tuft(c, 3, 28, yl[5])
    c.set(28, 28, fl[2])
    c.set(29, 28, fl[3])

    c.save("jp-j03-jizo-hokora-roof")


# ==============================================================================
# 5. jp-j03-jizo-forest-moss (32x32, 2x2, Form-Class C)
# Ancient forest-path stone Jizo deeply coated in emerald moss with faded pink
# bib nestled among wild woodland ferns.
# ==============================================================================
def gen_jizo_forest_moss() -> None:
    c = Canvas(32, 32)
    fg = P["flagstone"]
    st = P["stone"]
    pk = P["pink"]
    kn = P["kinari"]
    ms = P["moss"]
    fl = P["foliage"]
    gr = P["green"]
    kr = P["kuro"]

    # 1. Deep forest floor moss & shadow bed (x=3..29, y=24..30)
    c.hline(5, 28, 29, fl[0])
    c.hline(7, 27, 30, kr[0])
    for x in range(4, 28):
        c.set(x, 28, fl[1] if x % 2 else ms[0])
        c.set(x, 27, ms[1] if x % 3 else fl[2])

    # 2. Rear wild woodland fern fronds radiating left & right (serrated arched fronds!)
    left_fronds = [
        [(10, 25), (8, 23), (6, 21), (4, 19), (2, 18)],
        [(9, 26), (7, 25), (5, 23), (3, 22), (1, 22)],
        [(11, 22), (9, 19), (7, 16), (5, 14), (3, 14)],
    ]
    right_fronds = [
        [(21, 25), (23, 23), (25, 21), (27, 19), (29, 18)],
        [(22, 26), (24, 25), (26, 23), (28, 22), (30, 23)],
        [(20, 22), (22, 19), (24, 16), (26, 15), (28, 15)],
    ]
    for stem in left_fronds:
        for i, (fx, fy) in enumerate(stem):
            c.set(fx, fy, fl[4] if i >= 2 else fl[3])
            c.set(fx, fy + 1, fl[2])
            if i in (1, 2, 3):
                c.set(fx + 1, fy - 1, fl[5])
                c.set(fx - 1, fy + 1, gr[2])
    for stem in right_fronds:
        for i, (fx, fy) in enumerate(stem):
            c.set(fx, fy, fl[4] if i >= 3 else fl[3])
            c.set(fx, fy + 1, fl[1])
            if i in (1, 2, 3):
                c.set(fx - 1, fy - 1, fl[5])
                c.set(fx + 1, fy + 1, fl[2])

    # 3. Ancient boat-shaped stone halo backing (舟形光背 funagata-kohai, x=9..22, y=3..23)
    # Deeply weathered dark stone pointed arch half-blanketed in emerald forest moss
    halo_spans = [
        (3, 15, 16),
        (4, 13, 18),
        (5, 12, 19),
        (6, 11, 20),
        (7, 10, 21),
        (8, 10, 21),
        (9, 9, 22),
        (10, 9, 22),
        (11, 9, 22),
        (12, 9, 22),
        (13, 9, 22),
        (14, 9, 22),
        (15, 9, 22),
        (16, 9, 22),
        (17, 10, 21),
        (18, 10, 21),
        (19, 10, 21),
        (20, 10, 21),
        (21, 10, 21),
        (22, 10, 21),
    ]
    for y, x0, x1 in halo_spans:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = fg[3] if y < 12 else fg[2]
            elif x == x1:
                col = fg[0]
            elif y <= 6:
                col = ms[3] if (x + y) % 2 == 0 else fl[3]
            elif x <= x0 + 2 and y < 15:
                col = ms[4] if (x + y) % 3 == 0 else fg[3]
            else:
                col = fg[2] if x < 16 else fg[1]
            c.set(x, y, col)
    #Thick emerald moss cap draping top-left of stone halo
    for mx, my, mc in [
        (14, 3, ms[4]), (15, 3, fl[4]), (16, 3, ms[3]),
        (12, 4, ms[4]), (13, 4, fl[4]), (14, 4, ms[3]), (17, 4, fl[3]),
        (11, 5, fl[4]), (12, 5, ms[3]), (18, 5, ms[2]), (19, 6, fl[2]),
        (9, 9, fl[4]), (10, 9, ms[3]), (9, 10, fl[3]), (21, 11, ms[2]), (22, 12, fl[2]),
    ]:
        c.set(mx, my, mc)

    # 4. Sunken mossy boulder lotus pedestal (cx=15, y=23..28)
    draw_lotus_base(c, cx=15, y_top=23, half_w=6, mossy=True)
    for mx, my in [(10, 24), (11, 24), (12, 25), (18, 25), (19, 24), (20, 25), (14, 27), (15, 27)]:
        c.set(mx, my, fl[3] if (mx + my) % 2 == 0 else ms[3])
    c.set(11, 23, ms[4])

    # 5. Ancient weathered Jizo statue in relief (cx=15, y_head=7, body_h=12)
    # Faded, rain-washed dusty pastel-pink bib (pink + kinari weathered tones)
    faded_pink_bib = [pk[0], pk[1], pk[2], kn[2], pk[4], pk[5]]
    draw_jizo_figure(
        c,
        cx=15,
        y_head=7,
        body_h=12,
        cap_ramp=None,
        bib_ramp=faded_pink_bib,
        moss_level=2,
        prayer_hands=True,
        stone_ramp="flagstone",
    )
    # Extra lush emerald moss blanket over Jizo's crown & shoulders while keeping face clear
    for mx, my, mc in [
        (13, 6, fl[4]), (14, 6, ms[4]), (15, 6, fl[3]), (16, 6, ms[3]),
        (12, 7, ms[4]), (13, 7, fl[4]), (17, 7, fl[3]), (18, 8, ms[2]),
        (14, 8, fg[5]), (15, 8, fg[5]), (13, 9, fg[5]), (15, 9, fg[4]),
        (11, 13, fl[4]), (12, 13, ms[3]), (18, 13, fl[3]), (19, 14, fl[2]),
        (12, 21, fl[3]), (13, 22, ms[4]), (17, 22, fl[3]), (18, 21, ms[2]),
    ]:
        c.set(mx, my, mc)
    # Frayed weathered notch in faded pink bib
    c.set(15, 18, fg[2])
    c.set(17, 17, ms[2])

    # Foreground small mossy stones & sprouting fern fiddleheads
    c.rect(5, 26, 7, 28, st[2])
    c.set(5, 26, ms[4])
    c.set(6, 26, fl[3])
    c.rect(23, 26, 26, 28, fg[2])
    c.set(24, 26, ms[3])
    c.set(25, 26, fl[4])
    c.set(8, 25, fl[5])
    c.set(8, 26, fl[3])
    c.set(22, 25, fl[5])
    c.set(22, 26, fl[3])

    c.save("jp-j03-jizo-forest-moss")


# ==============================================================================
# 6. jp-j03-jizo-pinwheels (32x32, 2x2, Form-Class C)
# Poignant Japanese roadside Jizo stone statue flanked by bright spinning red,
# yellow, and blue memorial pinwheels.
# ==============================================================================
def draw_pinwheel_4vane(
    c: Canvas,
    cx: int,
    cy: int,
    ramp: list[tuple[int, int, int, int]],
    accent_ramp: list[tuple[int, int, int, int]],
    hub_col: tuple[int, int, int, int],
    diag: bool = False,
) -> None:
    """Crisp curved 4-vane spinning Japanese kazaguruma pinwheel (radius ~4px)."""
    if not diag:
        # + orientation with clockwise curled tips
        # Top vane (curls left)
        for dx, dy, col in [
            (0, -1, ramp[3]), (0, -2, ramp[4]), (0, -3, ramp[5]), (0, -4, ramp[1]),
            (-1, -3, ramp[5]), (-2, -3, accent_ramp[5]), (-2, -2, ramp[4]), (-1, -2, accent_ramp[4]),
        ]:
            c.set(cx + dx, cy + dy, col)
        # Right vane (curls up)
        for dx, dy, col in [
            (1, 0, ramp[3]), (2, 0, ramp[4]), (3, 0, ramp[4]), (4, 0, ramp[1]),
            (3, -1, ramp[5]), (3, -2, accent_ramp[5]), (2, -2, ramp[3]), (2, -1, accent_ramp[4]),
        ]:
            c.set(cx + dx, cy + dy, col)
        # Bottom vane (curls right)
        for dx, dy, col in [
            (0, 1, ramp[3]), (0, 2, ramp[4]), (0, 3, ramp[3]), (0, 4, ramp[0]),
            (1, 3, ramp[4]), (2, 3, accent_ramp[4]), (2, 2, ramp[2]), (1, 2, accent_ramp[3]),
        ]:
            c.set(cx + dx, cy + dy, col)
        # Left vane (curls down)
        for dx, dy, col in [
            (-1, 0, ramp[3]), (-2, 0, ramp[4]), (-3, 0, ramp[5]), (-4, 0, ramp[1]),
            (-3, 1, ramp[4]), (-3, 2, accent_ramp[4]), (-2, 2, ramp[3]), (-2, 1, accent_ramp[4]),
        ]:
            c.set(cx + dx, cy + dy, col)
    else:
        # X-diagonal rotation swirl for dynamic spinning variety
        # Upper-left blade
        for dx, dy, col in [
            (-1, -1, ramp[4]), (-2, -2, ramp[5]), (-3, -3, ramp[4]),
            (-1, -2, accent_ramp[5]), (-2, -3, ramp[5]), (-3, -2, ramp[2]),
        ]:
            c.set(cx + dx, cy + dy, col)
        # Upper-right blade
        for dx, dy, col in [
            (1, -1, ramp[4]), (2, -2, ramp[5]), (3, -3, ramp[3]),
            (2, -1, accent_ramp[5]), (3, -2, ramp[4]), (2, -3, ramp[2]),
        ]:
            c.set(cx + dx, cy + dy, col)
        # Lower-right blade
        for dx, dy, col in [
            (1, 1, ramp[3]), (2, 2, ramp[4]), (3, 3, ramp[2]),
            (1, 2, accent_ramp[4]), (2, 3, ramp[3]), (3, 2, ramp[1]),
        ]:
            c.set(cx + dx, cy + dy, col)
        # Lower-left blade
        for dx, dy, col in [
            (-1, 1, ramp[3]), (-2, 2, ramp[4]), (-3, 3, ramp[2]),
            (-2, 1, accent_ramp[4]), (-3, 2, ramp[4]), (-2, 3, ramp[1]),
        ]:
            c.set(cx + dx, cy + dy, col)

    c.set(cx, cy, hub_col)


def gen_jizo_pinwheels() -> None:
    c = Canvas(32, 32)
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    fl = P["foliage"]
    ms = P["moss"]
    st = P["stone"]
    kr = P["kuro"]

    # 1. Grassy roadside earth & mossy stone plinth (cx=15, y=23..29)
    c.hline(3, 29, 28, fl[1])
    c.hline(4, 29, 29, kr[0])
    for gx in (3, 4, 7, 8, 22, 23, 28):
        c.set(gx, 27, fl[3] if gx % 2 else ms[3])
    draw_lotus_base(c, cx=15, y_top=23, half_w=5, mossy=True)

    # 2. Central tender stone Jizo (cx=15, y_head=6, body_h=12 -> x=11..19, y=4..23)
    draw_jizo_figure(
        c,
        cx=15,
        y_head=6,
        body_h=12,
        cap_ramp=rd,
        bib_ramp=rd,
        moss_level=1,
        prayer_hands=True,
    )
    # Tiny stacked memorial pebbles & white offering cup at Jizo's feet
    c.set(12, 23, wh[6])
    c.set(12, 24, cw[3])
    c.set(18, 24, st[6])
    c.set(18, 23, cw[5])

    # 3. Three non-overlapping spinning memorial pinwheels (Red, Blue, Yellow!)
    # (A) Left Tall Crimson-Red Pinwheel (cx=5, cy=10, stake x=5, y=14..28)
    for y in range(13, 28):
        c.set(5, y, cd[5])
        c.set(6, y, cd[2])
    c.set(6, 28, kr[0])
    draw_pinwheel_4vane(c, cx=5, cy=10, ramp=rd, accent_ramp=wh, hub_col=yl[5], diag=False)

    # (B) Right-Back Tall Sky-Blue Pinwheel (cx=26, cy=8, stake x=26, y=12..27)
    for y in range(11, 27):
        c.set(26, y, cd[4])
        c.set(27, y, cd[1])
    c.set(27, 27, kr[0])
    draw_pinwheel_4vane(c, cx=26, cy=8, ramp=bl, accent_ramp=cw, hub_col=wh[6], diag=True)

    # (C) Right-Front Lower Sunny-Yellow Pinwheel (cx=24, cy=19, stake x=24, y=22..28)
    for y in range(22, 29):
        c.set(24, y, cd[5])
        c.set(25, y, cd[2])
    draw_pinwheel_4vane(c, cx=24, cy=19, ramp=yl, accent_ramp=wh, hub_col=rd[4], diag=False)

    # Front-left tiny wildflower accent balancing the front-right yellow pinwheel
    draw_wildflower_tuft(c, 8, 28, wh[6], yl[4])

    c.save("jp-j03-jizo-pinwheels")


# ==============================================================================
# 7. jp-j03-jizo-snow-kasa (48x32, 3x2, Form-Class C)
# Heartwarming Japanese folktale 'Kasajizo' winter scene: three snowy stone Jizo
# statues wearing woven straw sedge hats dusted with snow.
# ==============================================================================
def draw_snowy_sugegasa(c: Canvas, cx: int, y_apex: int, tenugui: bool = False) -> None:
    """
    3/4 conical woven straw sedge hat (菅笠 sugegasa, width 11px: cx-5..cx+5, height 6px)
    crowned with sculpted white snow pillows + red/straw chin tie cord.
    """
    sw = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]

    # Conical 3/4 straw hat silhouette (y_apex .. y_apex+5)
    cone_rows = [
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 4),
        (4, 5),
    ]
    for dy, hw in cone_rows:
        y = y_apex + dy
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw:
                col = sw[2]
            elif dx == hw:
                col = sw[0]
            elif (dx + dy) % 2 == 0:
                col = sw[4] if dx <= 0 else sw[3]
            else:
                col = sw[3] if dx <= 0 else sw[2]
            c.set(x, y, col)

    # Dark curved under-brim shadow framing the Jizo's forehead (y_apex+5)
    c.hline(cx - 4, cx + 4, y_apex + 5, sw[0])
    c.set(cx - 5, y_apex + 4, sw[1])
    c.set(cx + 5, y_apex + 4, sw[0])

    # Crisp sculpted white snow cap accumulated on upper-left & crown of straw hat!
    snow_px = [
        (0, 0, wh[6]), (-1, 0, wh[6]), (1, 0, cw[5]),
        (-2, 1, wh[6]), (-1, 1, wh[6]), (0, 1, wh[5]), (1, 1, cw[4]),
        (-3, 2, wh[6]), (-2, 2, wh[5]), (-1, 2, cw[4]), (2, 2, cw[4]),
        (-4, 3, wh[6]), (-3, 3, cw[5]), (3, 3, cw[3]),
        (-5, 4, wh[5]), (-4, 4, cw[4]),
    ]
    for dx, dy, scol in snow_px:
        c.set(cx + dx, y_apex + dy, scol)

    if tenugui:
        # Heartwarming Kasajizo folktale nod: old man's warm cotton tenugui cloth tied over the 3rd Jizo!
        c.set(cx - 3, y_apex + 5, wh[5])
        c.set(cx + 3, y_apex + 5, cw[3])
        c.set(cx - 3, y_apex + 6, wh[6])
        c.set(cx + 3, y_apex + 6, cw[4])

    # Delicate red/straw chin-strap tie cords meeting below chin (y_apex+9)
    c.set(cx - 2, y_apex + 9, rd[4])
    c.set(cx + 2, y_apex + 9, rd[3])
    c.set(cx, y_apex + 10, rd[4])


def gen_jizo_snow_kasa() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["stone"]
    ib = P["ibushi"]
    rd = P["red"]
    ak = P["aka"]
    kr = P["kuro"]

    # 1. Sculpted winter snowdrift base covering stone plinth (x=2..45, y=22..30)
    c.hline(4, 45, 29, cw[0])
    c.hline(6, 46, 30, kr[0])

    # Snow-buried stone plinth front peeking through at y=25..28
    for y in range(25, 29):
        for x in range(4, 44):
            c.set(x, y, st[3] if y < 27 else st[1])
    # Thick fluffy 3/4 snow pillows blanketing plinth top & ground drifts
    for x in range(3, 45):
        wave = 1 if (x % 9 in (3, 4, 5)) else 0
        c.set(x, 22, wh[6] if x < 38 else cw[5])
        c.set(x, 23, wh[6])
        c.set(x, 24, wh[5] if wave == 0 else wh[6])
        if wave or x < 8 or x > 39 or (16 <= x <= 20) or (29 <= x <= 32):
            c.set(x, 25, cw[4])
            c.set(x, 26, cw[2])
        else:
            c.set(x, 25, cw[3])
        # Bottom snow drift apron (y=27..28)
        c.set(x, 28, cw[4] if x < 36 else cw[3])
        if x % 4 != 0:
            c.set(x, 27, wh[6] if x < 34 else cw[5])
    c.set(2, 27, wh[5])
    c.set(2, 28, cw[3])
    c.set(45, 27, cw[3])
    c.set(45, 28, cw[1])

    # 2. Three heartwarming snowy Jizo statues wearing snow-dusted woven straw sedge hats!
    configs = [
        (11, 5, rd, False),
        (24, 4, rd, False),
        (37, 5, ak, True),
    ]
    for cx, y_apex, bib, has_tenugui in configs:
        y_head = y_apex + 4
        draw_jizo_figure(
            c,
            cx=cx,
            y_head=y_head,
            body_h=12,
            cap_ramp=None,
            bib_ramp=bib,
            moss_level=0,
            prayer_hands=True,
            snowy=True,
        )
        # Clean bright granite cheeks & gentle single-row closed smiling eyes under straw hat
        c.set(cx - 1, y_head + 2, ib[7])
        c.set(cx, y_head + 2, ib[6])
        c.set(cx + 1, y_head + 2, ib[6])
        c.set(cx - 2, y_head + 3, ib[2])
        c.set(cx - 1, y_head + 3, ib[3])
        c.set(cx + 1, y_head + 3, ib[3])
        c.set(cx + 2, y_head + 3, ib[2])

        # Snow pillows settled along Jizo's stone base & robe hem
        c.hline(cx - 4, cx - 1, 22, wh[6])
        c.hline(cx, cx + 3, 22, cw[4])
        c.set(cx - 3, 21, wh[5])

        # Woven conical straw sedge hat (菅笠) dusted with snow on top
        draw_snowy_sugegasa(c, cx=cx, y_apex=y_apex, tenugui=has_tenugui)

    c.save("jp-j03-jizo-snow-kasa")


# ==============================================================================
# 8. jp-j03-jizo-headless (32x32, 2x2, Form-Class C)
# Chilling Japanese horror mountain-path stone Jizo statue with broken head
# resting in weeds beside a tattered red bib and crimson spider lily.
# ==============================================================================
def draw_spider_lily(c: Canvas, cx: int, y_bloom: int, y_ground: int) -> None:
    """Blazing crimson spider lily (彼岸花 higanbana) with arched stamens."""
    fl = P["foliage"]
    rd = P["red"]
    mp = P["maple"]

    # Slender leafless dark-green stalk
    c.vline(cx, y_bloom + 2, y_ground, fl[2])
    c.vline(cx - 1, y_bloom + 4, y_ground, fl[1])

    # Explosive spidery blood-crimson petals & radiating curved stamens
    c.set(cx, y_bloom, rd[3])
    c.set(cx - 1, y_bloom, rd[4])
    c.set(cx + 1, y_bloom, mp[3])
    c.set(cx, y_bloom + 1, mp[2])
    stamens = [
        (-2, -1, rd[3]), (-3, 0, rd[4]), (-2, -2, rd[4]),
        (2, -1, mp[4]), (3, 0, rd[3]), (2, -2, rd[3]),
        (0, -2, rd[4]), (-1, 1, mp[3]), (1, 1, mp[2]),
        (-3, 1, mp[2]), (3, 1, mp[1]),
    ]
    for dx, dy, col in stamens:
        c.set(cx + dx, y_bloom + dy, col)


def gen_jizo_headless() -> None:
    c = Canvas(32, 32)
    st = P["stone"]
    ib = P["ibushi"]
    fg = P["flagstone"]
    mp = P["maple"]
    rd = P["red"]
    fl = P["foliage"]
    ms = P["moss"]
    kr = P["kuro"]

    # 1. Dark overgrown mountain-path weeds & shadow bed (x=2..29, y=23..30)
    c.hline(4, 29, 29, kr[0])
    c.hline(6, 28, 30, kr[0])
    for x in range(3, 29):
        c.set(x, 28, fl[0] if x % 2 else kr[0])
        c.set(x, 27, fl[1] if x % 3 else ms[0])
    # Jagged dark mountain grass blades behind & around
    for wx, wh_h in [(4, 5), (6, 4), (19, 6), (21, 5), (27, 6), (28, 4)]:
        for dy in range(wh_h):
            c.set(wx, 27 - dy, fl[2] if dy < wh_h - 1 else fl[3])

    # 2. Cracked, slightly tilted stone lotus plinth on left-center (cx=13, y=22..28)
    draw_lotus_base(c, cx=13, y_top=22, half_w=5, mossy=True)
    # Deep dark fracture splitting the stone plinth
    c.set(14, 23, kr[0])
    c.set(15, 24, kr[0])
    c.set(15, 25, kr[0])
    c.set(16, 26, kr[0])
    c.set(14, 24, st[5])

    # 3. Chilling Headless Stone Jizo Body (cx=13, y=10..22 — NO HEAD above y=10!)
    for dy in range(12):
        y = 11 + dy
        hw = 3 if dy == 0 else 4
        for dx in range(-hw, hw + 1):
            x = 13 + dx
            if dx == -hw:
                col = ib[2]
            elif dx == hw:
                col = kr[1]
            elif dx <= -1:
                col = ib[5] if dy < 9 else ms[2]
            elif dx <= 1:
                col = ib[4]
            else:
                col = ib[2]
            c.set(x, y, col)

    # Asymmetric slanted 3/4 fractured stone neck stump (x=10..16, y=10..12 — zero ear-spikes!)
    c.set(10, 11, ib[3])
    c.set(11, 10, ib[6])   # single asymmetric broken left stone rim
    c.set(12, 10, st[3])
    c.set(13, 10, kr[1])   # dark fractured core hollow
    c.set(14, 10, st[2])
    c.set(11, 11, ib[6])
    c.set(12, 11, ib[5])
    c.set(13, 11, st[2])
    c.set(14, 11, ib[5])
    c.set(15, 11, st[2])
    c.set(16, 11, kr[0])

    # Tattered, shredded dark-crimson bib hanging crookedly (y=12..19)
    c.hline(10, 16, 12, mp[3])
    c.set(16, 12, mp[0])
    tattered_px = [
        (10, 13, mp[3]), (11, 13, rd[3]), (12, 13, mp[4]), (13, 13, mp[2]), (14, 13, mp[2]), (15, 13, mp[1]), (16, 13, mp[0]),
        (10, 14, mp[2]), (11, 14, rd[3]), (12, 14, kr[0]), (13, 14, mp[3]), (14, 14, mp[2]), (15, 14, mp[0]),
        (10, 15, mp[1]), (11, 15, mp[3]), (13, 15, kr[0]), (14, 15, mp[2]), (15, 15, mp[1]),
        (11, 16, mp[2]), (14, 16, mp[1]), (15, 17, mp[0]),  # ragged torn strips!
        (11, 17, mp[0]),
    ]
    for tx, ty, tcol in tattered_px:
        c.set(tx, ty, tcol)

    # Deep diagonal crack fissure running down headless torso below torn bib
    for cx_p, cy_p in [(13, 11), (12, 14), (13, 15), (13, 17), (14, 18), (14, 19), (15, 20), (15, 21)]:
        c.set(cx_p, cy_p, kr[0])
        c.set(cx_p - 1, cy_p, ib[6])

    # 4. Fallen Broken Stone Jizo Head lying sideways in dark weeds (x=19..26, y=21..26)
    # Fractured neck stub on lower-left (x=19..20), smooth round shaved head tilted upper-right
    for dy, x0, x1 in [
        (21, 21, 24),
        (22, 20, 25),
        (23, 20, 26),
        (24, 19, 26),
        (25, 20, 25),
        (26, 21, 24),
    ]:
        for x in range(x0, x1 + 1):
            if x == 19 or (x == 20 and dy in (24, 25)):
                col = st[2]  # rough dark fractured neck plane
            elif x == x1 or dy == 26:
                col = kr[1]
            elif dy <= 22:
                col = ib[7] if x <= 23 else ib[5]
            elif dy == 23:
                col = ib[6] if x <= 24 else ib[4]
            else:
                col = ib[5] if x <= 23 else ib[3]
            c.set(x, dy, col)
    # Tilted closed stone eyes & crack across fallen Jizo face
    c.set(22, 22, ib[2])
    c.set(24, 24, ib[2])
    c.set(22, 24, ib[3])
    c.set(23, 23, kr[0])
    c.set(25, 22, ms[3])
    # Weeds partially overlapping base of fallen head
    c.set(20, 26, fl[2])
    c.set(22, 26, fl[3])
    c.set(25, 26, fl[2])
    c.set(26, 25, ms[2])

    # 5. Blazing Crimson Spider Lilies (彼岸花) on left (x=5, y=17) & rear-right (x=25, y=14)
    draw_spider_lily(c, cx=5, y_bloom=17, y_ground=27)
    draw_spider_lily(c, cx=25, y_bloom=14, y_ground=22)

    c.save("jp-j03-jizo-headless")


# ==============================================================================
# 9. jp-j03-dosojin-couple (32x32, 2x2, Form-Class C)
# Charming folk carved stone Dosojin guardian-couple relief stele standing on
# mossy rocks at a rural Japanese village crossroads.
# ==============================================================================
def gen_dosojin_couple() -> None:
    c = Canvas(32, 32)
    st = P["stone"]
    ib = P["ibushi"]
    fg = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]
    wh = P["white"]
    yl = P["yellow"]
    kr = P["kuro"]

    # 1. Rural crossroads mossy rock mound base (x=3..28, y=23..29)
    c.hline(5, 29, 29, kr[0])
    c.hline(6, 28, 30, kr[0])

    # Natural stacked river boulders at base
    for y in range(24, 29):
        for x in range(4, 28):
            if x in (4, 27) or y == 28:
                col = st[0]
            elif y == 24:
                col = st[5] if x < 21 else st[4]
            else:
                col = st[3] if ((x + y) % 5 != 0) else st[2]
            c.set(x, y, col)
    # Individual mossy corner rocks
    c.rect(3, 25, 7, 28, fg[2])
    c.hline(4, 6, 25, ms[4])
    c.set(5, 26, ms[3])
    c.rect(24, 25, 28, 28, fg[1])
    c.hline(25, 27, 25, ms[3])
    c.set(26, 26, fl[2])

    # 2. Arched Natural Granite Boulder Stele (双体道祖神, x=5..26, y=3..24)
    # 3/4 boulder thickness: broad lit top crown (y=3..6) + right shaded boulder side (x=24..26)
    stele_spans = [
        (3, 12, 19),
        (4, 10, 21),
        (5, 8, 23),
        (6, 7, 24),
        (7, 6, 25),
        (8, 6, 25),
        (9, 5, 26),
        (10, 5, 26),
        (11, 5, 26),
        (12, 5, 26),
        (13, 5, 26),
        (14, 5, 26),
        (15, 5, 26),
        (16, 5, 26),
        (17, 5, 26),
        (18, 5, 26),
        (19, 5, 26),
        (20, 5, 26),
        (21, 5, 26),
        (22, 5, 26),
        (23, 6, 25),
        (24, 6, 25),
    ]
    for y, x0, x1 in stele_spans:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = st[2] if y > 8 else st[4]
            elif x == x1:
                col = st[0]
            elif x >= x1 - 2 and y >= 7:
                # 3/4 right boulder thickness bevel
                col = st[2] if x == x1 - 2 else st[1]
            elif y <= 6:
                # 4px 3/4 rounded boulder crown top surface!
                col = ib[7] if (x < 17 and y <= 4) else (st[6] if x < 20 else st[4])
            else:
                col = st[5] if x < 16 else st[4]
            c.set(x, y, col)

    # Moss patches hugging the natural boulder arch
    for mx, my, mc in [
        (12, 3, ms[4]), (13, 3, ms[3]), (18, 3, ms[3]), (19, 4, ms[2]),
        (9, 5, ms[4]), (10, 5, ms[3]), (22, 6, ms[2]), (23, 7, ms[2]),
        (6, 22, ms[3]), (7, 23, ms[2]), (24, 22, ms[2]),
    ]:
        c.set(mx, my, mc)

    # 3. Recessed Carved Arched Niche (x=7..23, y=7..23)
    niche_spans = [
        (7, 10, 20),
        (8, 8, 22),
    ] + [(y, 7, 23) for y in range(9, 24)]
    for y, x0, x1 in niche_spans:
        for x in range(x0, x1 + 1):
            # Deep top-left inner arch shadow creating unmistakable carved depth
            if y == 7 or (y == 8 and (x <= 9 or x >= 21)) or x == x0:
                col = st[1]
            elif y == 8:
                col = st[2]
            else:
                col = st[2] if x < 21 else st[1]
            c.set(x, y, col)

    # 4. Folk-Carved Relief Guardian Couple (双体道祖神 Male left cx=12, Female right cx=18)
    # --- Left Male Deity (cx=12, wearing tall traditional Eboshi cap y=8..10) ---
    # Tall eboshi cap
    c.rect(11, 8, 13, 10, ib[5])
    c.set(11, 8, ib[7])
    c.set(13, 10, st[2])
    # Gentle smiling carved round face (x=10..14, y=11..14)
    c.rect(10, 11, 14, 14, ib[6])
    c.vline(14, 11, 14, ib[4])
    c.set(11, 12, st[2])  # closed smiling left eye
    c.set(13, 12, st[2])  # closed smiling right eye
    c.set(12, 13, st[3])  # gentle smile
    # Wide-sleeved kimono relief body (x=9..15, y=15..23)
    for y in range(15, 24):
        for x in range(9, 15):
            col = ib[6] if x <= 11 else (ib[5] if x <= 13 else ib[3])
            if y == 23:
                col = st[3]
            c.set(x, y, col)
    # Crossed kimono collar & outer sleeve holding tiny sake gourd
    c.set(11, 15, st[3])
    c.set(12, 16, st[3])
    c.set(10, 17, ib[7])  # left hand holding sake flask
    c.set(10, 16, st[6])
    c.vline(11, 19, 22, st[3])  # carved robe fold

    # --- Right Female Deity (cx=19, rounded topknot hairdo y=9..10 & flowing kimono) ---
    # Traditional rounded chignon bun (髷 mage)
    c.hline(18, 20, 9, ib[6])
    c.hline(17, 21, 10, ib[5])
    c.set(18, 9, ib[7])
    # Gentle smiling face (x=17..21, y=11..14)
    c.rect(17, 11, 21, 14, ib[6])
    c.vline(21, 11, 14, ib[4])
    c.set(18, 12, st[2])
    c.set(20, 12, st[2])
    c.set(19, 13, st[3])
    # Flowing kimono body (x=16..22, y=15..23)
    for y in range(15, 24):
        for x in range(16, 23):
            col = ib[6] if x <= 18 else (ib[5] if x <= 20 else ib[3])
            if y == 23:
                col = st[3]
            c.set(x, y, col)
    c.set(19, 15, st[3])
    c.set(18, 16, st[3])
    c.vline(19, 19, 22, st[3])

    # --- Center Clasped Hands between the Couple (x=14..16, y=16..18) ---
    c.rect(14, 16, 16, 17, ib[7])
    c.set(15, 18, ib[5])
    c.vline(15, 19, 23, st[1])  # deep relief groove separating their lower skirts

    # Roadside wildflowers at crossroads rock base
    draw_wildflower_tuft(c, 3, 28, wh[6], yl[5])
    draw_wildflower_tuft(c, 29, 28, yl[5])

    c.save("jp-j03-dosojin-couple")


# ==============================================================================
# 10. jp-j03-koshinto-stele (16x32, 1x2, Form-Class C)
# Weathered Edo-period carved stone Koshinto roadside monument topped with
# mossy cap and tiny stone pebbles.
# ==============================================================================
def gen_koshinto_stele() -> None:
    c = Canvas(16, 32)
    st = P["stone"]
    ib = P["ibushi"]
    fg = P["flagstone"]
    cr = P["cream"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]

    # 1. Ground shadow & mossy stepped granite pedestal (x=2..13, y=24..29)
    c.hline(3, 14, 29, kr[0])
    c.hline(4, 14, 30, kr[0])
    c.set(1, 28, fl[2])
    c.set(2, 28, fl[3])
    c.set(14, 28, fl[2])

    # 3/4 plinth top deck (y=24..25) & front masonry block (y=26..28)
    c.hline(2, 13, 24, st[5])
    c.hline(2, 12, 25, ib[6])
    c.set(13, 25, st[2])
    for y in range(26, 29):
        for x in range(2, 14):
            if x == 2:
                col = st[1]
            elif x == 13 or y == 28:
                col = st[0]
            else:
                col = st[4] if x < 9 else st[2]
            c.set(x, y, col)
    c.set(3, 27, ms[3])
    c.set(4, 27, ms[2])
    c.set(11, 27, ms[2])

    # Tiny votive pebbles stacked on plinth left & right corners!
    c.set(3, 24, cr[5])
    c.set(3, 23, ib[7])
    c.set(12, 24, ib[6])

    # 2. Carved Edo Koshinto Stone Pillar Shaft (x=3..12, y=9..24)
    for y in range(9, 25):
        for x in range(3, 13):
            if x == 3:
                col = st[2]
            elif x == 4:
                col = ib[6]  # 3/4 left chamfer highlight
            elif x == 11:
                col = st[2]  # 3/4 right shaded bevel
            elif x == 12:
                col = st[0]
            elif y == 9:
                col = st[1]  # deep under-cap eave shadow
            else:
                col = st[4] if ((x + y) % 7 != 0) else st[5]
            c.set(x, y, col)

    # Recessed front stele tablet panel (x=5..10, y=10..23)
    c.hline(5, 10, 10, st[2])

    # Sun & Crescent Moon carved reliefs at top corners (日・月, y=11)
    c.set(5, 11, cr[5])   # carved sun disc
    c.set(10, 11, ib[7])  # carved crescent moon

    # Bold vertical chiseled "庚申" kanji relief in center shaft (x=7..8, y=12..18)
    for ky in (12, 14, 15, 17, 18):
        c.set(7, ky, st[1])
        c.set(8, ky, ib[7])
    c.set(6, 13, st[1])
    c.set(8, 13, st[1])
    c.set(7, 16, ib[6])
    c.set(9, 16, st[1])

    # Iconic Edo Three Wise Monkeys (三猿 sanzaru) carved along lower panel (x=5..10, y=20..23)
    c.hline(5, 10, 19, st[2])
    for mx in (5, 7, 9):
        c.set(mx, 20, ib[6])      # tiny monkey head
        c.set(mx + 1, 20, st[2])
        c.set(mx, 21, ib[5])      # crouched monkey torso
        c.set(mx + 1, 21, st[1])
        c.set(mx, 22, st[3])
        c.set(mx + 1, 22, st[2])

    # Moss creeping up lower right of shaft
    c.set(10, 23, ms[2])
    c.set(11, 22, ms[3])
    c.set(11, 23, ms[2])

    # 3. Overhanging Mossy Pyramidal Stone Cap (笠 kasa, x=1..14, y=4..8)
    # 4px deep 3/4 sloped stone roof cap
    cap_rows = [
        (4, 5, 10),
        (5, 4, 11),
        (6, 3, 12),
        (7, 2, 13),
    ]
    for y, x0, x1 in cap_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = fg[4]
            elif x == x1:
                col = fg[0]
            elif x <= 8:
                col = fg[5] if y <= 5 else fg[4]
            else:
                col = fg[3] if x <= 10 else fg[2]
            c.set(x, y, col)

    # Crisp overhanging front stone eave lip (y=8, x=1..14)
    c.hline(2, 10, 8, ib[6])
    c.hline(11, 13, 8, fg[3])
    c.set(1, 8, fg[2])
    c.set(14, 8, fg[0])

    # Lush weathered moss blanket & tiny prayer pebbles perched atop the cap!
    for mx, my, mc in [
        (5, 4, ms[4]), (6, 4, ms[5]), (7, 4, ms[3]),
        (4, 5, ms[4]), (5, 5, ms[3]), (9, 5, ms[3]), (10, 6, ms[2]),
        (3, 6, fl[4]), (4, 6, ms[3]), (11, 7, ms[2]),
    ]:
        c.set(mx, my, mc)
    # Two tiny offering pebbles balanced on top of the Koshinto cap!
    c.set(7, 3, ib[7])
    c.set(8, 3, cr[4])
    c.set(9, 4, ib[6])

    c.save("jp-j03-koshinto-stele")


# ==============================================================================
# Labeled 4x Nearest-Neighbor QA Contact Sheet Generator
# ==============================================================================
ITEMS = [
    ("jp-j03-jizo-single-red", 1, 2, "C"),
    ("jp-j03-jizo-trio-offer", 3, 2, "C"),
    ("jp-j03-jizo-rokujizo", 4, 2, "A"),
    ("jp-j03-jizo-hokora-roof", 2, 2, "A"),
    ("jp-j03-jizo-forest-moss", 2, 2, "C"),
    ("jp-j03-jizo-pinwheels", 2, 2, "C"),
    ("jp-j03-jizo-snow-kasa", 3, 2, "C"),
    ("jp-j03-jizo-headless", 2, 2, "C"),
    ("jp-j03-dosojin-couple", 2, 2, "C"),
    ("jp-j03-koshinto-stele", 1, 2, "C"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 308
    cell_h = 232
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b02 - 4x Nearest-Neighbor QA Contact Sheet (fable-city locked)",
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
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 46 + (136 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 94, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (60, 84, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 122, 84, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 122, 84, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail
        thumb_x = x0 + cell_w - sprite.width - 12
        thumb_y = y0 + 10
        sheet.paste(stage.resize(sprite.size, Image.Resampling.NEAREST), (thumb_x, thumb_y))
        sheet.alpha_composite(sprite, (thumb_x, thumb_y))
        draw.rectangle(
            [thumb_x - 1, thumb_y - 1, thumb_x + sprite.width, thumb_y + sprite.height],
            outline=(100, 118, 110, 255),
        )

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 10, y0 + cell_h - 34), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 10, y0 + cell_h - 19),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_jizo_single_red()
    gen_jizo_trio_offer()
    gen_jizo_rokujizo()
    gen_jizo_hokora_roof()
    gen_jizo_forest_moss()
    gen_jizo_pinwheels()
    gen_jizo_snow_kasa()
    gen_jizo_headless()
    gen_dosojin_couple()
    gen_koshinto_stele()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
