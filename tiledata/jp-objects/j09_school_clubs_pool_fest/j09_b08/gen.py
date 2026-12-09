#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b08
(학교 문화제(분카사이)·메이드카페·유령의집·무대 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned stalls, open walkthrough arches!)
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


def _draw_paper_flower(c: Canvas, cx: int, cy: int, ramp: list[RGBA], small: bool = False) -> None:
    """Draws a crisp handmade Bunkasai crêpe-paper flower pom-pom."""
    dk = ramp[1]
    md = ramp[3]
    lt = ramp[4]
    hi = ramp[5]
    if small:
        c.set(cx, cy - 1, hi)
        c.set(cx - 1, cy, lt)
        c.set(cx, cy, hi)
        c.set(cx + 1, cy, md)
        c.set(cx, cy + 1, dk)
    else:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                col = lt if (dx + dy <= 0) else md
                c.set(cx + dx, cy + dy, col)
        c.set(cx - 1, cy - 1, hi)
        c.set(cx, cy - 2, lt)
        c.set(cx - 2, cy, lt)
        c.set(cx + 2, cy, dk)
        c.set(cx, cy + 2, dk)
        c.set(cx, cy, hi)


def _draw_shaded_balloon(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: list[RGBA],
    spec: RGBA,
) -> None:
    """Draws an individually shaded 3D latex balloon with top-left specular dot and material outline."""
    out = ramp[0]
    dk = ramp[2]
    md = ramp[3]
    lt = ramp[4]
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / (rx + 0.35)
            ny = (y - cy) / (ry + 0.35)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.68:
                    c.set(x, y, out if (nx + ny > 0.15) else dk)
                else:
                    if nx + ny < -0.25:
                        c.set(x, y, lt)
                    elif nx + ny < 0.35:
                        c.set(x, y, md)
                    else:
                        c.set(x, y, dk)
    c.set(cx - max(1, rx // 2), cy - max(1, ry // 2), spec)


# ==============================================================================
# 1. jp-j09-fest-entrance-arch (64x48, 4x3, Class A)
# 문화제 교문 환영 아치 (색색의 휴지 꽃 장식과 환영 현수막이 붙은 수제 나무 아치, 열린 통행 중앙, 사람 없음)
# ==============================================================================
def gen_fest_entrance_arch() -> None:
    c = Canvas(64, 48)
    bl = P["blue"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cr = P["cream"]
    wd = P["wood"]
    cd = P["cedar"]
    pk = P["pink"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    gr = P["green"]
    pv = P["pavement"]

    # Ground contact shadows ONLY under left & right pillar bases (center x=17..46 stays open walkthrough!)
    c.shadow_rect(3, 41, 17, 46, pv[0], pv[1])
    c.shadow_rect(46, 41, 60, 46, pv[0], pv[1])

    # --- 1. Left & Right Handmade Painted Plywood Arch Pillar Towers (x=4..15 & x=48..59, y=15..45) ---
    for px1, px2, is_left in ((4, 15, True), (48, 59, False)):
        # Weighted wooden box footing base with 3/4 top ledge (y=38..45)
        _draw_top_plane(c, px1 - 1, 38, px2 + 1, 41, wd[0], wd[2], wd[4], wd[5], cd[5], wd[1])
        c.fill_rect(px1 - 1, 42, px2 + 1, 45, wd[0])
        c.fill_rect(px1, 42, px2, 44, wd[3])
        c.hline(px1, px2, 42, wd[5])
        c.vline(px1, 42, 44, wd[4])
        # Sandbag stabilization weight tucked at outer base corner
        sbx1 = px1 - 1 if is_left else px2 - 3
        c.fill_rect(sbx1, 41, sbx1 + 4, 44, cr[1])
        c.hline(sbx1 + 1, sbx1 + 3, 41, cr[4])
        c.fill_rect(sbx1 + 1, 42, sbx1 + 3, 43, cr[3])

        # Vertical painted sky-blue & cream plywood column body (y=16..38)
        c.fill_rect(px1, 16, px2, 38, nv[0])
        c.fill_rect(px1 + 1, 17, px2 - 1, 37, bl[3])
        c.vline(px1 + 1, 17, 37, bl[4])
        c.vline(px2 - 1, 17, 37, bl[2])
        # Cream inner decorative vertical stripe panel on each pillar
        c.fill_rect(px1 + 3, 18, px2 - 3, 36, nv[1])
        c.fill_rect(px1 + 4, 19, px2 - 4, 35, cr[5])
        # Diagonal festive pastel stripes / vertical class banner text accents
        for ry, rcol in ((21, rd[3]), (24, nv[3]), (27, rd[3]), (30, yl[3]), (33, gr[3])):
            c.hline(px1 + 5, px2 - 5, ry, rcol)
            c.set(px1 + 5, ry + 1, rcol)

    # Angled wooden corner brackets framing the open archway shoulders (y=17..22)
    for step in range(6):
        # Left inner arch spandrel (x=16..20, y=17..21)
        c.hline(16, 20 - step, 17 + step, nv[1])
        if 19 - step >= 16:
            c.hline(16, 19 - step, 17 + step, bl[2])
        # Right inner arch spandrel (x=43..47, y=17..21)
        c.hline(43 + step, 47, 17 + step, nv[1])
        if 44 + step <= 47:
            c.hline(44 + step, 47, 17 + step, bl[2])

    # --- 2. Top Class-A 3/4 Box Lintel & Welcome Signboard Header (x=3..60, y=2..17) ---
    # Deep 6px 3/4 top roof plane of the wooden arch header (y=2..8)
    _draw_top_plane(c, 3, 2, 60, 8, nv[0], bl[2], bl[3], bl[4], bl[5], nv[1])
    # Wooden structural cross-slats & joints visible on top plane
    for tx in (15, 31, 47):
        c.vline(tx, 3, 6, bl[2])
        c.vline(tx + 1, 3, 6, wh[5])

    # Front vertical lintel face (x=3..60, y=9..17)
    c.fill_rect(3, 9, 60, 17, nv[0])
    c.fill_rect(4, 9, 59, 16, bl[3])
    c.hline(4, 59, 9, bl[2])  # cast shadow under top eave

    # Central framed cream-white Welcome Banner ("文化祭 WELCOME", x=12..51, y=10..15)
    c.stroke_rect(11, 9, 52, 16, rd[2])
    c.fill_rect(12, 10, 51, 15, wh[6])
    c.hline(12, 51, 10, cr[4])
    c.hline(12, 51, 15, cr[3])

    # Bold readable pixel Kanji / festive lettering blocks across banner (y=11..14)
    # Left gold star emblem (x=14..16)
    c.set(15, 11, or_[4])
    c.hline(14, 16, 12, yl[4])
    c.set(15, 13, or_[4])
    # Char 1: '文' (x=19..23, y=11..14)
    c.set(21, 11, rd[3])
    c.hline(19, 23, 12, rd[3])
    c.set(20, 13, rd[3])
    c.set(22, 13, rd[3])
    c.set(19, 14, rd[3])
    c.set(23, 14, rd[3])
    # Char 2: '化' (x=26..30, y=11..14)
    c.vline(26, 12, 14, nv[3])
    c.set(27, 11, nv[3])
    c.vline(28, 11, 14, nv[3])
    c.set(30, 12, nv[3])
    c.hline(28, 30, 14, nv[3])
    # Char 3: '祭' (x=33..37, y=11..14)
    c.hline(33, 37, 11, rd[3])
    c.hline(34, 36, 12, rd[3])
    c.vline(35, 12, 14, rd[3])
    c.set(33, 14, rd[3])
    c.set(37, 14, rd[3])
    # Char 4: '!' / festive heart-ribbon (x=40..44, y=11..14)
    c.fill_rect(40, 11, 41, 12, pk[3])
    c.fill_rect(43, 11, 44, 12, pk[3])
    c.hline(41, 43, 13, pk[3])
    c.set(42, 14, pk[2])
    # Right gold star emblem (x=47..49)
    c.set(48, 11, or_[4])
    c.hline(47, 49, 12, yl[4])
    c.set(48, 13, or_[4])

    # Hanging colorful bunting flags under the arch beam (x=17..46, y=17..19 — high clear walkthrough!)
    bunt_cols = [rd[4], yl[4], gr[4], pk[4], or_[4], bl[4]]
    for idx, bx in enumerate(range(18, 45, 4)):
        bc = bunt_cols[idx % len(bunt_cols)]
        c.hline(bx, bx + 2, 17, bc)
        c.set(bx + 1, 18, bc)
        c.set(bx + 1, 19, nv[1])

    # --- 3. Handmade Tissue-Paper Flowers Adorning Arch Corners & Pillars ---
    flower_spots = [
        (6, 9, pk, False),
        (9, 13, yl, True),
        (57, 9, yl, False),
        (54, 13, pk, True),
        (6, 20, yl, True),
        (13, 25, pk, True),
        (6, 31, or_, True),
        (13, 35, wh, True),
        (57, 20, pk, True),
        (50, 25, yl, True),
        (57, 31, wh, True),
        (50, 35, or_, True),
    ]
    for fx, fy, framp, fsmall in flower_spots:
        _draw_paper_flower(c, fx, fy, framp, small=fsmall)

    c.save("jp-j09-fest-entrance-arch")


# ==============================================================================
# 2. jp-j09-class-maid-cafe-bn (48x48, 3x3, Class A)
# 반별 메이드카페 장식 창구 (파스텔 핑크·화이트 프릴 아치, 칠판 메뉴, 리본 하트와 티세트 진열, 무인/사람 없음)
# ==============================================================================
def gen_class_maid_cafe_bn() -> None:
    c = Canvas(48, 48)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    rd = P["red"]
    gr = P["green"]
    md = P["midori"]
    yl = P["yellow"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow along classroom corridor threshold & side furniture
    c.shadow_rect(3, 41, 44, 46, pv[0], pv[1])

    # --- 1. Classroom Corridor Partition Wall & Class-A 3/4 Top Header (x=3..44, y=2..43) ---
    # Deep 6px 3/4 wooden corridor wall top plane (y=2..7)
    _draw_top_plane(c, 3, 2, 44, 7, wd[0], cd[2], cd[4], cd[5], cd[6], wd[1], grain=True)

    # Upper & side school corridor cream plaster & wainscot wall (x=4..43, y=8..42)
    c.fill_rect(4, 8, 43, 42, wd[1])
    c.fill_rect(5, 8, 42, 28, cr[5])
    c.fill_rect(5, 29, 42, 41, cd[3])
    c.hline(5, 42, 28, wd[2])
    # Classroom sliding door transom window row at top (x=6..41, y=9..12)
    for wx1, wx2 in ((7, 17), (19, 28), (30, 40)):
        c.fill_rect(wx1, 9, wx2, 12, wd[2])
        c.fill_rect(wx1 + 1, 10, wx2 - 1, 11, gl[3])
        c.set(wx1 + 1, 10, gl[5])

    # --- 2. Unmanned Open Classroom Doorway in Center (x=18..30, y=15..42) ---
    # Warm darkened cozy cafe classroom interior depth (ZERO people!)
    c.fill_rect(18, 15, 30, 42, wd[0])
    c.fill_rect(19, 16, 29, 34, kr[1])
    # Warm glowing pendant lamp hint high inside classroom ceiling (x=23..25, y=18..20)
    c.hline(23, 25, 19, yl[4])
    c.set(24, 18, cr[6])
    c.set(24, 20, or_col := P["orange"][3])
    # Checkered pastel cafe floor threshold inside doorway (x=19..29, y=35..42)
    for fy in range(35, 43):
        for fx in range(19, 30):
            chk = kn[4] if ((fx // 2 + fy // 2) % 2 == 0) else pk[2]
            if fy <= 36:
                chk = kn[2] if chk == kn[4] else pk[1]
            c.set(fx, fy, chk)

    # --- 3. Pastel Pink-and-White Ruffled Maid-Headband Cloth Arch & Side Drapes ---
    # Top arched pastel pink fabric valance (x=5..42, y=12..18)
    c.fill_rect(5, 12, 42, 16, pk[1])
    c.fill_rect(6, 12, 41, 15, pk[4])
    c.hline(6, 41, 12, pk[5])
    # Crisp white maid-apron ruffled lace trim scallops along bottom of valance (y=16..18)
    for lx in range(6, 42):
        c.set(lx, 16, wh[6])
        if lx % 2 == 0:
            c.set(lx, 17, wh[5])
            c.set(lx, 18, pk[2])
        else:
            c.set(lx, 17, wh[3])

    # Center "2-B CAFE" heart crest & twin ribbon bows on valance (x=19..28, y=11..17)
    c.fill_rect(20, 11, 27, 16, pk[0])
    c.fill_rect(21, 12, 26, 15, wh[6])
    # Cute crimson pixel heart inside center crest (x=22..25, y=12..15)
    c.set(22, 12, rd[3])
    c.set(23, 12, rd[4])
    c.set(24, 12, rd[4])
    c.set(25, 12, rd[3])
    c.hline(22, 25, 13, rd[4])
    c.hline(23, 24, 14, rd[3])

    # Gathered pastel pink side curtains tied back with white lace & crimson bows (x=15..19 & x=29..33, y=18..36)
    for cx1, cx2, bow_x in ((15, 18, 16), (30, 33, 31)):
        c.fill_rect(cx1, 18, cx2, 35, pk[2])
        c.vline(cx1 + 1, 18, 35, pk[4])
        c.vline(cx1 + 2, 18, 35, pk[3])
        # White lace vertical ruffle edge facing doorway
        lace_x = cx2 if cx1 < 24 else cx1
        for ly in range(18, 35, 2):
            c.set(lace_x, ly, wh[6])
            c.set(lace_x, ly + 1, wh[4])
        # Crimson tie-back ribbon bow at y=26..27
        c.hline(bow_x - 1, bow_x + 1, 26, rd[4])
        c.set(bow_x, 26, wh[6])
        c.set(bow_x - 1, 27, rd[2])
        c.set(bow_x + 1, 27, rd[2])

    # Ribbon hearts hanging on upper left & right wall panels (x=9..12, x=36..39, y=19..22)
    for hx in (10, 37):
        c.set(hx - 1, 20, pk[4])
        c.set(hx + 1, 20, pk[4])
        c.hline(hx - 1, hx + 1, 21, pk[3])
        c.set(hx, 22, pk[2])

    # --- 4. Left Reception Tea-Set Display Counter (x=4..18, y=28..44, Class A 3/4 Table) ---
    # 6px 3/4 white-lace-draped tabletop (y=28..33)
    _draw_top_plane(c, 4, 28, 18, 33, pk[1], wh[3], wh[5], wh[6], wh[6], pk[2])
    # Ruffled pink-and-white skirted front of reception table (y=34..43)
    c.fill_rect(4, 34, 18, 43, pk[1])
    for sx in range(5, 18):
        col = pk[4] if (sx % 3 != 0) else pk[2]
        c.vline(sx, 35, 42, col)
    # White apron scalloped trim across upper table skirt (y=34..36)
    c.hline(5, 17, 34, wh[6])
    for sx in range(5, 18, 2):
        c.set(sx, 35, wh[5])
    # Small pink heart motif on front skirt (x=10..12, y=38..40)
    c.hline(10, 12, 38, wh[6])
    c.set(11, 39, wh[5])

    # Porcelain Teapot, Teacup & Strawberry Shortcake Display on Table Top (y=24..31, NO people!)
    # White & gold teapot (x=6..9, y=25..30)
    c.fill_rect(6, 26, 9, 29, wh[2])
    c.fill_rect(7, 26, 8, 29, wh[6])
    c.set(7, 25, yl[4])  # gold lid knob
    c.set(5, 27, wh[5])  # spout
    c.set(10, 27, wh[4])  # handle
    # Teacup on saucer (x=11..13, y=28..30)
    c.hline(11, 13, 30, wh[4])
    c.hline(11, 12, 29, wh[6])
    c.set(12, 29, pk[3])  # rose tea
    # Mini cake stand with strawberry shortcake slice (x=14..17, y=25..30)
    c.hline(14, 17, 29, wh[5])
    c.set(15, 30, wh[3])
    c.hline(15, 16, 27, wh[6])
    c.hline(15, 16, 28, cr[4])
    c.set(15, 26, rd[4])  # strawberry on top!

    # --- 5. Right Handmade Chalkboard Easel Menu (x=31..43, y=25..44) ---
    # Wooden easel frame + 3/4 top bar (y=25..44)
    c.fill_rect(32, 25, 42, 40, wd[0])
    c.hline(33, 41, 25, cd[5])  # 3/4 top edge of easel board
    c.hline(33, 41, 26, cd[4])
    # Dark green chalkboard face (x=33..41, y=27..38)
    c.fill_rect(33, 27, 41, 38, md[1])
    c.stroke_rect(32, 26, 42, 39, cd[4])
    # Cute chalk drawings: pink heart header, white menu lines & yellow teacup doodle
    c.hline(35, 39, 28, pk[4])
    c.hline(34, 38, 31, wh[5])
    c.hline(34, 37, 33, yl[4])
    c.hline(34, 38, 35, wh[5])
    c.fill_rect(39, 33, 40, 35, cr[5])  # chalk cup icon
    c.set(39, 32, pk[4])
    # Wooden front legs & rear easel prop leg (y=40..44)
    c.vline(33, 40, 44, wd[1])
    c.vline(34, 40, 44, cd[4])
    c.vline(40, 40, 44, cd[4])
    c.vline(41, 40, 44, wd[1])
    c.vline(43, 33, 42, wd[2])  # rear 3/4 A-frame prop leg

    c.save("jp-j09-class-maid-cafe-bn")


# ==============================================================================
# 3. jp-j09-haunted-house-ent (48x48, 3x3, Class A)
# 교실 유령의 집 입구 (검은 비닐 암막 커튼, 톱니 골판지 호러 간판, 푸른 귀신불 초롱과 종이 유령, 사람 없음)
# ==============================================================================
def gen_haunted_house_ent() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    ap = P["asphalt"]
    ink = P["ink"]
    cd = P["cedar"]
    st = P["straw"]
    wd = P["wood"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    gl = P["glass"]
    wh = P["white"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow across dark corridor booth base
    c.shadow_rect(3, 41, 44, 46, pv[0], pv[1])

    # --- 1. Taped Dark Cardboard/Timber Partition Booth Box (Class A 3/4 Top Plane, x=4..43, y=2..43) ---
    # Deep 6px 3/4 top roof plane covered in dark blackout vinyl & blue/brown packing tape (y=2..7)
    _draw_top_plane(c, 4, 2, 43, 7, kr[0], kr[1], kr[2], kr[3], kr[4], ink[0])
    # Brown cardboard seams & blue duct-tape strips across the 3/4 roof top
    c.vline(17, 3, 5, cd[3])
    c.vline(30, 3, 5, cd[3])
    c.hline(15, 19, 4, bl[4])
    c.hline(28, 32, 4, bl[4])

    # Left & right taped dark cardboard outer jamb pillars (x=4..8 & x=39..43, y=8..43)
    for px1, px2 in ((4, 8), (39, 43)):
        c.fill_rect(px1, 8, px2, 43, kr[0])
        c.fill_rect(px1 + 1, 8, px2 - 1, 42, cd[1])
        c.vline(px1 + 1, 8, 42, cd[2])
        # Criss-cross blue masking tape & red splatter paint accents on pillars
        c.hline(px1 + 1, px2 - 1, 20, bl[3])
        c.hline(px1 + 1, px2 - 1, 31, bl[3])
        c.set(px1 + 2, 25, rd[2])
        c.set(px1 + 2, 26, rd[1])

    # --- 2. Black Plastic Trash-Bag Blackout Curtains Across Doorway (x=9..38, y=16..43, ZERO #000000!) ---
    c.fill_rect(9, 16, 38, 43, kr[0])  # kr[0] is #14121f (NOT #000000!)
    # Vertical glossy dark vinyl folds left & right of eerie parted entrance gap (x=21..26)
    fold_cols_l = [kr[1], kr[2], kr[3], kr[1], kr[0], kr[2], kr[4], kr[2], kr[1], kr[2], kr[3], kr[1]]
    for idx, fx in enumerate(range(9, 21)):
        fc = fold_cols_l[idx % len(fold_cols_l)]
        c.vline(fx, 17, 42, fc)
        # Specular crinkle highlights on black vinyl bag folds
        if fc == kr[4]:
            c.vline(fx, 21, 26, kr[5])
            c.vline(fx, 32, 36, kr[4])
        # Ragged bottom hem at y=43
        if idx % 3 == 0:
            c.set(fx, 43, TRANSPARENT)

    fold_cols_r = [kr[1], kr[3], kr[2], kr[1], kr[2], kr[4], kr[2], kr[0], kr[1], kr[3], kr[2], kr[1]]
    for idx, fx in enumerate(range(27, 39)):
        fc = fold_cols_r[idx % len(fold_cols_r)]
        c.vline(fx, 17, 42, fc)
        if fc == kr[4]:
            c.vline(fx, 23, 28, kr[5])
            c.vline(fx, 34, 38, kr[4])
        if idx % 3 == 1:
            c.set(fx, 43, TRANSPARENT)

    # Dark parted doorway gap in center (x=21..26, y=18..43) with faint eerie blue floor glow inside (NO people!)
    c.fill_rect(21, 18, 26, 43, ink[0])
    c.fill_rect(22, 38, 25, 42, gl[1])
    c.hline(23, 24, 40, gl[2])

    # --- 3. Jagged Handmade Cardboard 'HORROR / 恐怖' Signboard (x=6..41, y=8..17) ---
    c.fill_rect(6, 8, 41, 16, wd[0])
    c.fill_rect(7, 9, 40, 15, cd[4])
    c.hline(7, 40, 9, st[4])  # top sunlit cardboard edge
    # Jagged torn cardboard notches along bottom edge (y=15..17)
    for jx in range(7, 41):
        if jx % 4 == 0:
            c.set(jx, 16, cd[3])
            c.set(jx, 17, wd[0])
        elif jx % 4 == 2:
            c.set(jx, 15, wd[0])
            c.set(jx, 16, TRANSPARENT if (9 <= jx <= 38) else wd[0])
            if 9 <= jx <= 38:
                c.set(jx, 16, kr[0])
    # Blue masking tape holding cardboard sign at top corners
    c.line(6, 10, 9, 8, bl[4])
    c.line(38, 8, 41, 10, bl[4])

    # Dripping crimson horror paint lettering across cardboard sign (y=10..14)
    # Spooky kanji/lettering strokes + red paint drips
    for bx in (11, 13, 15, 19, 22, 26, 29, 34, 36):
        c.vline(bx, 10, 13, rd[2])
        c.set(bx, 10, rd[3])
        if bx in (13, 22, 29, 36):
            c.set(bx, 14, mp[3])
    c.hline(11, 15, 11, rd[3])
    c.hline(19, 23, 10, rd[3])
    c.hline(19, 23, 12, rd[2])
    c.hline(26, 30, 11, rd[3])
    c.hline(33, 37, 10, rd[3])
    c.hline(34, 36, 13, rd[2])

    # --- 4. Eerie Glowing Blue Hitodama / Paper Chochin Lantern on Left (x=8..13, y=18..26) ---
    c.vline(10, 16, 18, kr[4])  # hanging string
    c.hline(9, 11, 18, kr[1])  # lantern top rim
    c.fill_ellipse(10, 21.5, 2.6, 3.0, gl[4])
    c.fill_rect(9, 20, 11, 23, gl[5])
    c.set(10, 21, gl[6])  # bright cyan-white eerie core
    c.hline(9, 11, 20, gl[3])  # rib line
    c.hline(9, 11, 23, gl[3])  # rib line
    c.hline(9, 11, 25, kr[1])  # lantern bottom cap
    # Cool blue ambient rim light cast onto adjacent vinyl fold & pillar
    c.vline(13, 19, 24, gl[2])
    c.vline(7, 19, 24, gl[2])

    # --- 5. Cute-Spooky Fake Paper Ghosts (Obake Cutouts) Taped on Right & Doorway ---
    # Upper-right dangling white paper ghost (x=33..38, y=19..28)
    c.vline(35, 16, 19, kr[4])  # string
    c.fill_rect(34, 20, 37, 25, wh[5])
    c.hline(35, 36, 19, wh[6])
    # Traditional triangular yurei hitaikakushi headband hint
    c.set(35, 19, gl[5])
    # Cute dark eyes & spooky 'o' mouth + dangling little hands & zigzag tail
    c.set(34, 21, ink[1])
    c.set(36, 21, ink[1])
    c.set(35, 23, rd[2])
    c.set(33, 22, wh[4])
    c.set(38, 22, wh[4])
    c.set(34, 26, wh[4])
    c.set(36, 27, wh[3])

    # Smaller paper ghost peeking lower left of curtain (x=14..17, y=29..34)
    c.fill_rect(15, 30, 17, 33, wh[4])
    c.set(16, 29, wh[5])
    c.set(15, 31, ink[1])
    c.set(17, 31, ink[1])
    c.set(15, 34, wh[3])
    c.set(17, 34, wh[3])

    # --- 6. Left Foreground Prop Cardboard Box & Keep-Out Caution Sign (x=3..13, y=34..44, Class A 3/4 Box) ---
    _draw_top_plane(c, 3, 34, 13, 38, wd[0], cd[3], cd[4], cd[5], st[4], wd[1])
    c.hline(5, 11, 35, cd[2])  # box top flap seam
    c.fill_rect(3, 39, 13, 44, wd[0])
    c.fill_rect(4, 39, 12, 43, cd[3])
    c.vline(4, 39, 43, cd[4])
    # Yellow-and-dark caution tape stripe + red handprint prop on box front
    for tx in range(4, 13):
        c.set(tx, 40, yl[4] if (tx % 2 == 0) else kr[1])
    c.fill_rect(7, 41, 9, 42, rd[3])
    c.set(8, 43, rd[2])

    c.save("jp-j09-haunted-house-ent")


# ==============================================================================
# 4. jp-j09-fest-crepe-booth (64x48, 4x3, Class A)
# 문화제 크레페·타피오카 부스 (파스텔 줄무늬 차양, 크레페 콘 샘플, 버블티 컵, 손그림 메뉴판, 무인/사람 없음)
# ==============================================================================
def gen_fest_crepe_booth() -> None:
    c = Canvas(64, 48)
    pk = P["pink"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    tl = P["teal"]
    gl = P["glass"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow beneath courtyard festival stall
    c.shadow_rect(3, 41, 60, 46, pv[0], pv[1])

    # --- 1. Rear Wooden Prep Frame & Unmanned Back Shelf (x=6..57, y=14..27, ZERO people!) ---
    # Open courtyard gap behind counter with wooden corner posts & rear supply shelf
    c.fill_rect(7, 14, 56, 26, wd[0])
    c.fill_rect(8, 15, 55, 25, kr[2])  # shaded unmanned stall interior backdrop
    # Rear wooden supply shelf at y=20..22 holding syrup bottles, batter pitcher & boba jar (NO people!)
    c.hline(9, 54, 21, cd[4])
    c.hline(9, 54, 22, wd[2])
    # Colorful syrup & topping bottles lined up on rear shelf (y=17..20)
    for bx, bcol in ((13, pk[4]), (16, yl[4]), (19, ch[5]), (43, tl[4]), (46, rd[4]), (49, cr[5])):
        c.fill_rect(bx, 18, bx + 1, 20, bcol)
        c.set(bx, 17, wh[6])
    # Hanging pastel menu pennant banner inside stall back wall (x=24..39, y=16..20)
    c.fill_rect(25, 16, 38, 20, cr[5])
    c.stroke_rect(24, 16, 39, 20, pk[2])
    c.hline(26, 37, 18, pk[3])

    # Four sturdy wooden stall posts (front x=5..7, 56..58; rear glimpsed inside)
    for px in (5, 56):
        c.fill_rect(px, 14, px + 2, 43, wd[0])
        c.vline(px + 1, 14, 42, cd[5])
        c.vline(px + 2, 14, 42, cd[3])

    # --- 2. Striped Pastel Pink-and-Cream 3/4 Sloped Awning Canopy (x=3..60, y=2..15) ---
    # Top ridge beam (y=2) sloping forward in 3/4 perspective to scalloped valance (y=12..15)
    c.hline(5, 58, 2, pk[1])
    for y in range(3, 12):
        # Slight 3/4 awning flare from x=5..58 at y=3 out to x=3..60 at y=11
        inset = 2 if y <= 4 else (1 if y <= 7 else 0)
        lx, rx = 3 + inset, 60 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                c.set(x, y, pk[1])
                continue
            stripe_idx = ((x - 4) // 5) % 2
            if stripe_idx == 0:
                # Pastel strawberry pink stripe
                col = pk[5] if y <= 5 else (pk[4] if y <= 9 else pk[3])
            else:
                # Creamy vanilla white stripe
                col = wh[6] if y <= 6 else (cr[6] if y <= 9 else cr[5])
            c.set(x, y, col)

    # Crisp horizontal awning front fold line at y=12 + scalloped valance fringe (y=13..15)
    c.hline(3, 60, 12, pk[2])
    for x in range(3, 61):
        stripe_idx = ((x - 4) // 5) % 2
        vcol = pk[4] if stripe_idx == 0 else wh[6]
        scol = pk[2] if stripe_idx == 0 else cr[3]
        c.set(x, 13, vcol)
        c.set(x, 14, vcol if (x % 5 not in (0, 4)) else scol)
        if x % 5 in (1, 2, 3):
            c.set(x, 15, scol)

    # --- 3. Wide Front Serving Counter (Class A 3/4 Tabletop y=26..32 + Striped Skirt y=33..44) ---
    _draw_top_plane(c, 4, 26, 59, 32, wd[0], kn[2], kn[4], kn[5], wh[6], wd[1])

    # Front counter skirt draped in pastel mint-cream & pink vertical stripes (x=4..59, y=33..44)
    c.fill_rect(4, 33, 59, 44, wd[0])
    for x in range(5, 59):
        s_idx = ((x - 5) // 4) % 3
        if s_idx == 0:
            sc = pk[4]
        elif s_idx == 1:
            sc = wh[6]
        else:
            sc = tl[5]
        c.vline(x, 33, 43, sc)
        c.set(x, 33, pk[2] if s_idx == 0 else cr[3])  # under-counter eave shadow
        c.set(x, 43, pk[2] if s_idx == 0 else cr[2])

    # Hand-drawn student Chalk/Cardboard Menu Sign mounted on Counter Front (x=19..44, y=34..42)
    c.fill_rect(19, 34, 44, 42, wd[1])
    c.stroke_rect(19, 34, 44, 42, cd[5])
    c.fill_rect(20, 35, 43, 41, ch[1])
    # Cute crepe cone pixel icon on left of menu board (x=22..25, y=36..40)
    c.hline(22, 25, 36, wh[6])
    c.set(23, 36, rd[4])
    c.hline(22, 25, 37, yl[4])
    c.hline(23, 24, 38, yl[3])
    c.set(23, 39, cd[4])
    # Menu text lines in pastel chalk (x=27..36)
    c.hline(27, 35, 36, pk[5])
    c.hline(27, 34, 38, wh[6])
    c.hline(27, 35, 40, yl[5])
    # Cute boba cup pixel icon on right of menu board (x=38..41, y=36..40)
    c.set(40, 35, pk[4])  # straw
    c.fill_rect(38, 37, 41, 40, cr[5])
    c.hline(38, 41, 36, wh[6])
    c.set(39, 40, kr[0])  # tapioca pearls!
    c.set(40, 40, kr[0])

    # --- 4. Rich Tabletop Props: Crepe Cone Sample Case, Iron Crepe Griddle & Boba Cups ---
    # (A) Left Acrylic Showcase with 3 Rolled Crepe Cone Samples (x=8..21, y=21..30)
    c.stroke_rect(8, 22, 21, 30, gl[3])
    c.fill_rect(9, 23, 20, 29, gl[5])
    c.hline(9, 20, 22, wh[6])  # top acrylic reflection edge
    # Three upright crepe cones in metal Wire Stand: Strawberry (x=10..12), Banana-Choco (x=14..16), Matcha (x=18..19)
    for cx, top_col in ((11, rd[4]), (15, ch[3]), (18, gr[4])):
        c.hline(cx - 1, cx + 1, 25, wh[6])  # whipped cream puff
        c.set(cx, 24, top_col)  # fruit/sauce topping
        c.hline(cx - 1, cx + 1, 26, pk[4] if cx == 11 else (yl[4] if cx == 15 else tl[4]))  # paper wrapper
        c.set(cx, 27, wh[5])
        c.set(cx, 28, cd[4])  # cone tip

    # (B) Center Round Black-Iron Crepe Hotplate & T-Spreader (x=25..36, y=26..30)
    c.fill_ellipse(30.5, 28.5, 5.2, 2.1, sl[1])
    c.fill_ellipse(30.5, 28.2, 4.4, 1.6, kr[1])
    # Golden crepe cooking right on the round griddle!
    c.fill_ellipse(30.5, 28.2, 3.2, 1.1, cr[4])
    c.hline(29, 32, 28, yl[4])
    # Small wooden T-stick spreader resting beside griddle (x=36..38, y=28..30)
    c.hline(36, 38, 28, cd[5])
    c.vline(37, 28, 30, cd[4])

    # (C) Right Boba Tapioca Milk-Tea Cups with Dome Lids & Straws (x=40..51, y=22..30)
    boba_specs = [
        (41, cr[4], pk[4]),   # classic brown-sugar milk tea + pink straw
        (45, pk[4], tl[4]),   # strawberry milk boba + mint straw
        (49, gr[4], yl[4]),   # matcha latte boba + yellow straw
    ]
    for bx, drink_c, straw_c in boba_specs:
        c.set(bx + 1, 22, straw_c)
        c.set(bx + 1, 23, straw_c)
        c.hline(bx, bx + 2, 24, wh[6])  # clear dome lid
        c.fill_rect(bx, 25, bx + 2, 28, drink_c)
        c.set(bx, 25, wh[5])  # cup highlight
        # Dark tapioca pearls settled at bottom of cup (y=28..29)
        c.hline(bx, bx + 2, 29, kr[1])
        c.set(bx + 1, 28, kr[0])

    # (D) Far-Right Pastel Napkin & Straw Dispenser Box (x=53..57, y=24..29)
    c.fill_rect(53, 25, 57, 29, pk[2])
    c.hline(53, 57, 25, pk[4])
    c.fill_rect(54, 26, 56, 28, pk[3])
    c.hline(54, 56, 24, wh[6])  # pop-up paper napkins

    c.save("jp-j09-fest-crepe-booth")


# ==============================================================================
# 5. jp-j09-fest-yakisoba-grl (48x32, 3x2, Class B)
# 문화제 중정 야키소바 철판 부스 (지글거리는 검은 철판 야키소바, 뒤집개, 소스병, 스티로폼 포장팩, 사람 없음)
# ==============================================================================
def gen_fest_yakisoba_grl() -> None:
    c = Canvas(48, 32)
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    kr = P["kuro"]
    ch = P["cha"]
    wd = P["wood"]
    cd = P["cedar"]
    gr = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadow beneath folding festival stall table
    c.shadow_rect(2, 25, 45, 30, pv[0], pv[1])

    # --- 1. Folding Courtyard Table with Red-and-White Kohaku Skirt (x=3..44, y=9..28) ---
    # Steel folding table legs visible at bottom corners + orange LPG gas cylinder tucked under left (y=25..28)
    for lx in (5, 42):
        c.vline(lx, 25, 28, sl[1])
        c.vline(lx + 1, 25, 28, sl[4])
    # Small LP gas cylinder & orange rubber hose peeking under left skirt gap (x=8..12, y=25..28)
    c.fill_rect(8, 25, 11, 28, sl[2])
    c.vline(9, 25, 28, sl[4])
    c.line(12, 26, 15, 24, or_[4])

    # Deep 8px 3/4 Tabletop covered in clean wipeable festival sheet (x=3..44, y=9..16)
    _draw_top_plane(c, 3, 9, 44, 16, rd[1], cr[3], cr[5], wh[5], wh[6], rd[1])

    # Classic Japanese Festival Red-and-White Striped Skirt (Kohaku-maku, x=3..44, y=17..25)
    c.fill_rect(3, 17, 44, 25, rd[0])
    for x in range(4, 44):
        panel = ((x - 4) // 4) % 2
        if panel == 0:
            col = rd[3] if (x % 4 != 3) else rd[2]
            top_s = rd[1]
        else:
            col = wh[5] if (x % 4 != 3) else wh[3]
            top_s = wh[2]
        c.vline(x, 18, 24, col)
        c.set(x, 17, top_s)

    # Taped Paper Price Sign on Front Skirt ("やきそば 300円", x=16..31, y=18..23)
    c.fill_rect(16, 18, 31, 23, wd[1])
    c.fill_rect(17, 19, 30, 22, cr[6])
    # Bold crimson brushstroke yakisoba characters
    for tx in (18, 20, 23, 25, 28):
        c.vline(tx, 20, 21, rd[3])
    c.hline(18, 21, 20, rd[3])
    c.hline(23, 26, 21, rd[3])
    c.set(29, 20, or_[4])

    # --- 2. Heavy Black-Steel Teppan Yakisoba Griddle in Center (x=13..33, y=6..15, Unmanned!) ---
    # Propane burner base & steel splash guard rim (3/4 raised metallic tray)
    c.fill_rect(13, 7, 33, 15, sl[0])
    # Raised 3px stainless splash-guard back & side rim (y=6..8)
    c.hline(13, 33, 6, sl[5])
    c.hline(14, 32, 7, sl[3])
    c.vline(13, 6, 14, sl[4])
    c.vline(33, 6, 14, sl[2])
    # Dark seasoned black-iron teppan cooking surface (x=14..32, y=8..13, ZERO #000000!)
    c.fill_rect(14, 8, 32, 13, kr[1])
    c.hline(14, 32, 8, kr[0])
    # Front steel burner control apron with blue flame peepholes & brass knobs (y=14..15)
    c.hline(14, 32, 14, sl[3])
    c.set(17, 14, yl[4])
    c.set(20, 14, bl[4])
    c.set(26, 14, bl[4])
    c.set(29, 14, yl[4])

    # Sizzling Golden-Brown Yakisoba Noodle Mound with Cabbage & Red Beni-Shoga Ginger (x=16..28, y=8..12)
    noodle_pixels = [
        (17, 10, ch[4]), (18, 9, ch[5]), (19, 9, ch[6]), (20, 8, ch[5]), (21, 8, ch[6]),
        (22, 8, ch[5]), (23, 9, ch[6]), (24, 9, ch[5]), (25, 10, ch[4]), (26, 10, ch[5]),
        (16, 11, ch[3]), (17, 11, ch[5]), (18, 10, ch[6]), (19, 10, ch[4]), (20, 9, ch[6]),
        (21, 9, ch[4]), (22, 10, ch[6]), (23, 10, ch[5]), (24, 11, ch[4]), (25, 11, ch[5]),
        (18, 12, ch[3]), (19, 11, ch[5]), (20, 11, ch[4]), (21, 11, ch[5]), (22, 11, ch[3]),
        (23, 12, ch[4]), (20, 12, ch[3]), (21, 12, ch[4]),
    ]
    for nx, ny, ncol in noodle_pixels:
        c.set(nx, ny, ncol)
    # Crisp green cabbage pieces & bright crimson pickled ginger (beni-shoga) top garnish
    for gx, gy in ((18, 11), (21, 10), (24, 10), (26, 11)):
        c.set(gx, gy, gr[4])
    c.set(20, 9, rd[4])
    c.set(21, 9, rd[3])
    c.set(22, 9, rd[4])

    # Two Metal Teppan Spatulas (Kote) Resting Ready on Right Side of Griddle (x=28..31, y=9..12)
    c.fill_rect(28, 10, 29, 11, sl[5])
    c.set(29, 12, wd[4])
    c.fill_rect(30, 9, 31, 10, sl[6])
    c.set(31, 11, wd[4])

    # Wisps of Sizzling White Steam Rising Above Teppan (y=2..5)
    for sx, sy, scol in ((19, 4, wh[5]), (18, 3, wh[3]), (23, 5, wh[6]), (24, 3, wh[4]), (27, 4, wh[3])):
        c.set(sx, sy, scol)

    # --- 3. Left Condiment Squeeze Bottles (Yakisoba Sauce, Mayo, Aonori Shaker, x=5..11, y=6..13) ---
    # Dark brown yakisoba sauce squeeze bottle (x=5..6, y=7..12)
    c.fill_rect(5, 8, 6, 12, ch[2])
    c.set(5, 9, ch[4])
    c.set(5, 7, rd[4])  # red nozzle cap
    # Cream mayo squeeze bottle (x=8..9, y=8..13)
    c.fill_rect(8, 9, 9, 13, cr[5])
    c.set(8, 8, rd[4])
    # Green aonori seaweed shaker jar (x=10..11, y=10..13)
    c.fill_rect(10, 11, 11, 13, gr[3])
    c.hline(10, 11, 10, wh[5])

    # --- 4. Right Foam/Plastic Takeout Packs & Waribashi Chopsticks (x=35..42, y=6..14) ---
    # Stack of clean white takeout trays at back-right (x=35..39, y=6..11)
    c.fill_rect(35, 6, 39, 11, wh[2])
    c.fill_rect(35, 6, 39, 8, wh[6])
    c.hline(35, 39, 9, wh[4])
    c.hline(35, 39, 10, wh[5])
    # Packed yakisoba takeout container in front-right with red rubber band & wooden chopsticks (x=36..42, y=11..14)
    c.fill_rect(36, 11, 42, 14, wh[3])
    c.fill_rect(37, 11, 41, 13, ch[5])  # visible yakisoba through clear lid
    c.set(39, 12, rd[4])  # ginger dot
    c.vline(39, 11, 14, rd[3])  # red rubber band
    c.hline(37, 42, 14, cr[6])  # paper-sleeved waribashi chopsticks on side

    c.save("jp-j09-fest-yakisoba-grl")


# ==============================================================================
# 6. jp-j09-fest-band-stage-lg (64x48, 4x3, Class A)
# 문화제 야외 라이브 무대 (컬러 스포트라이트 트러스, 드럼 세트, 기타 앰프, 보컬 마이크, 라이브 배너, 무인/사람 없음)
# ==============================================================================
def gen_fest_band_stage_lg() -> None:
    c = Canvas(64, 48)
    sl = P["steel"]
    kr = P["kuro"]
    ap = P["asphalt"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gr = P["green"]
    wh = P["white"]
    cr = P["cream"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    pv = P["pavement"]

    # Ground contact shadow beneath outdoor courtyard stage platform
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Raised Outdoor Live Stage Platform (Class A Deep 3/4 Stage Floor, x=3..60, y=28..45) ---
    # 10px deep 3/4 stage deck top plane (y=28..37) in dark matte stage tarmac/plywood with warm wood trim!
    for y in range(28, 37):
        for x in range(3, 61):
            if x in (3, 60) or y == 28:
                c.set(x, y, kr[0])
            else:
                # Subtle stage deck plank lines + subtle spotlight sheen pools on floor
                col = ap[2] if ((y - 28) % 3 != 0) else ap[1]
                if 16 <= x <= 47 and 30 <= y <= 35 and (x + y) % 2 == 0:
                    col = ap[3]
                c.set(x, y, col)
    # Crisp 1px wooden/brass front stage nose trim at y=37 + 1px overhang shadow at y=38
    c.hline(4, 59, 37, fw[4])
    c.set(3, 37, wd[0])
    c.set(60, 37, wd[0])
    c.hline(3, 60, 38, kr[0])

    # Stage front pleated navy/black riser skirt (y=39..44) with festive gold/crimson stripe
    c.fill_rect(3, 39, 60, 44, nv[0])
    for sx in range(4, 60):
        sc = nv[2] if (sx % 3 != 0) else nv[1]
        c.vline(sx, 39, 43, sc)
    c.hline(4, 59, 40, yl[4])
    c.hline(4, 59, 41, rd[3])

    # Small 2-step stage access stairs tucked at front-left corner (x=5..11, y=40..45)
    c.fill_rect(5, 40, 11, 45, kr[0])
    c.hline(6, 10, 40, sl[4])
    c.hline(6, 10, 41, ap[2])
    c.hline(6, 10, 43, sl[5])
    c.hline(6, 10, 44, ap[3])

    # --- 2. Overhead Aluminum Box-Truss Gantry & Colorful Stage Spotlights (x=4..59, y=2..35) ---
    # Left & right vertical cross-braced truss towers standing on stage corners (x=5..8 & x=55..58, y=6..35)
    for tx in (5, 55):
        c.vline(tx, 6, 35, sl[1])
        c.vline(tx + 1, 6, 35, sl[5])
        c.vline(tx + 3, 6, 35, sl[3])
        for zy in range(7, 34, 4):
            c.set(tx + 2, zy, sl[4])
            c.set(tx + 2, zy + 2, sl[2])
            c.hline(tx + 1, tx + 3, zy + 1, sl[4])
        # Base plate bolted to stage deck (y=35..36)
        c.fill_rect(tx - 1, 35, tx + 4, 36, kr[1])
        c.hline(tx, tx + 3, 35, sl[4])

    # Top horizontal 3/4 box-truss header beam (x=4..59, y=2..6)
    c.fill_rect(4, 2, 59, 6, sl[1])
    c.hline(5, 58, 2, sl[6])  # top chord highlight
    c.hline(5, 58, 3, sl[4])  # 3/4 top truss plane
    c.hline(5, 58, 6, sl[5])  # front lower chord
    for zx in range(6, 58, 3):
        c.set(zx, 4, sl[5])
        c.set(zx + 1, 5, sl[4])

    # 5 Colorful Glowing PAR Stage Spotlights hung along truss (y=5..8)
    spot_specs = [
        (12, pk[4], pk[5]),
        (21, bl[4], bl[5]),
        (31, yl[4], yl[5]),
        (41, gr[4], gr[5]),
        (50, or_[4], or_[5]),
    ]
    for lx, c_mid, c_hi in spot_specs:
        c.fill_rect(lx, 5, lx + 2, 8, kr[1])
        c.hline(lx, lx + 2, 7, c_mid)
        c.set(lx + 1, 7, c_hi)
        c.set(lx + 1, 8, c_mid)

    # --- 3. Festive Bunkasai Live Backdrop Banner (x=10..53, y=8..27) ---
    # Dark stage backdrop curtain behind band + vibrant upper "LIVE! 文化祭" banner (y=9..17)
    c.fill_rect(10, 8, 53, 27, kr[0])
    for bx in range(11, 53):
        c.vline(bx, 9, 27, kr[1] if (bx % 4 != 0) else kr[0])

    # Upper vinyl stage banner (x=13..50, y=9..16)
    c.stroke_rect(13, 9, 50, 16, yl[3])
    c.fill_rect(14, 10, 49, 15, nv[2])
    c.hline(14, 49, 10, nv[3])
    # Bold pixel "LIVE" + Star graphic in bright yellow/white/pink (y=11..14)
    # Gold star left (x=16..18)
    c.set(17, 11, yl[5])
    c.hline(16, 18, 12, yl[4])
    c.set(17, 13, or_[4])
    # 'L' (x=21..23)
    c.vline(21, 11, 14, wh[6])
    c.hline(21, 23, 14, wh[6])
    # 'I' (x=25..26)
    c.vline(25, 11, 14, wh[6])
    # 'V' (x=28..32)
    c.vline(28, 11, 13, wh[6])
    c.vline(32, 11, 13, wh[6])
    c.hline(29, 31, 14, wh[6])
    # 'E' (x=34..37)
    c.vline(34, 11, 14, wh[6])
    c.hline(34, 37, 11, wh[6])
    c.hline(34, 36, 12, wh[5])
    c.hline(34, 37, 14, wh[6])
    # '!' + Lightning bolt right (x=39..46)
    c.vline(39, 11, 12, pk[4])
    c.set(39, 14, pk[5])
    c.line(45, 11, 43, 13, yl[5])
    c.line(44, 12, 46, 14, yl[4])

    # --- 4. Unmanned Live Band Instruments & PA Gear on Stage (ZERO people!) ---
    # (A) Center Glossy Red 5-Piece Acoustic Drum Kit on Drum Riser (x=24..39, y=19..31)
    # Dark drum rug (x=24..39, y=28..32)
    c.fill_rect(24, 28, 39, 32, nv[1])
    # Red rack toms & snare (y=21..26)
    c.fill_rect(28, 22, 30, 24, rd[3])
    c.hline(28, 30, 22, wh[5])
    c.fill_rect(33, 22, 35, 24, rd[3])
    c.hline(33, 35, 22, wh[5])
    c.fill_rect(26, 25, 28, 28, rd[4])  # floor tom
    c.hline(26, 28, 25, wh[5])
    c.fill_rect(35, 25, 37, 27, sl[5])  # snare drum
    c.hline(35, 37, 25, wh[6])
    # Center round white-front Bass Kick Drum (x=29..34, y=24..30)
    c.fill_ellipse(31.5, 27.5, 2.8, 2.8, rd[2])
    c.fill_ellipse(31.5, 27.8, 2.1, 2.1, wh[6])
    c.set(32, 28, kr[1])  # bass port hole
    # Gleaming Golden Brass Crash & Ride Cymbals on Chrome Stands (x=24..27 & x=36..39, y=19..30)
    c.vline(25, 21, 30, sl[4])
    c.hline(23, 27, 20, yl[5])
    c.hline(24, 26, 19, yl[4])
    c.vline(38, 20, 30, sl[4])
    c.hline(36, 40, 19, yl[5])
    c.hline(37, 39, 18, yl[4])

    # (B) Stage-Left Half-Stack Guitar Amp + Cherry Electric Guitar on Stand (x=10..21, y=21..33)
    # 3/4 Amp head + 4x12 speaker cabinet (x=10..16, y=21..32)
    c.fill_rect(10, 21, 16, 32, kr[0])
    c.hline(11, 15, 21, kr[3])  # 3/4 top of amp head
    c.hline(11, 15, 23, yl[3])  # gold control panel
    c.fill_rect(11, 25, 15, 31, kr[2])  # speaker cloth grille
    c.set(12, 26, kr[3])
    c.set(14, 26, kr[3])
    c.set(12, 29, kr[3])
    c.set(14, 29, kr[3])
    # Cherry-red electric guitar resting upright on floor stand (x=18..21, y=22..33)
    c.vline(19, 22, 27, cd[5])  # neck
    c.set(19, 21, wh[5])  # headstock
    c.fill_rect(18, 28, 20, 32, rd[3])  # guitar body
    c.set(18, 29, rd[4])
    c.set(19, 30, wh[6])  # pickguard
    c.hline(18, 20, 33, kr[1])  # stand base

    # (C) Stage-Right Bass Amp Stack + Sky-Blue Electric Bass on Stand (x=42..53, y=21..33)
    # Sky-blue electric bass on stand (x=43..45, y=22..33)
    c.vline(44, 21, 27, cd[5])
    c.set(44, 20, bl[4])
    c.fill_rect(43, 28, 45, 32, bl[4])
    c.set(44, 29, wh[6])
    c.hline(43, 45, 33, kr[1])
    # Bass amp cabinet with silver grille (x=47..53, y=22..32)
    c.fill_rect(47, 22, 53, 32, kr[0])
    c.hline(48, 52, 22, kr[3])
    c.hline(48, 52, 24, sl[4])
    c.fill_rect(48, 26, 52, 31, sl[2])
    c.stroke_rect(48, 26, 52, 31, sl[3])

    # (D) Front-Center Unmanned Vocal Microphone Stand & Twin Wedge Floor Monitors (y=27..36)
    # Center vocal boom mic stand (x=31..33, y=27..35)
    c.vline(31, 28, 35, sl[4])
    c.hline(30, 32, 35, kr[1])
    c.set(32, 27, sl[6])  # chrome mic capsule
    # Three black angled floor wedge monitors along front stage edge (y=34..36)
    for mx in (15, 29, 44):
        c.fill_rect(mx, 34, mx + 5, 36, kr[0])
        c.hline(mx + 1, mx + 4, 34, kr[3])
        c.hline(mx + 1, mx + 4, 35, kr[2])

    c.save("jp-j09-fest-band-stage-lg")


# ==============================================================================
# 7. jp-j09-fest-poster-stand (32x48, 2x3, Class A)
# 문화제 손그림 A형 입간판 (반별 메이드카페·유령의집 손그림 포스터가 테이프로 붙은 원목 A형 입간판)
# ==============================================================================
def gen_fest_poster_stand() -> None:
    c = Canvas(32, 48)
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    wh = P["white"]
    cr = P["cream"]
    pk = P["pink"]
    rd = P["red"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow bridging front wooden feet & rear A-frame support legs
    c.shadow_rect(4, 38, 28, 45, pv[0], pv[1])

    # --- 1. Rear 3/4 A-Frame Folding Support Legs & Spreader Stay (x=8..27, y=9..41) ---
    # Offset right/upward to give unmistakable 3/4 depth!
    c.fill_rect(23, 9, 26, 40, wd[0])
    c.vline(24, 10, 39, wd[3])
    c.vline(25, 10, 39, wd[2])
    # Rear left leg glimpsed through bottom gap (x=9..11, y=38..41)
    c.fill_rect(9, 38, 11, 41, wd[1])
    # Rear horizontal wooden crossbar & silver folding spreader chain/hinge arm (x=22..26, y=27..29)
    c.hline(22, 25, 28, sl[4])
    c.set(23, 29, sl[2])

    # --- 2. Front Wooden Signboard Body & Deep 5px Class-A 3/4 Top Hinge Cap (x=5..23, y=5..44) ---
    # 5px 3/4 top wooden ridge cap with brass piano hinges (x=5..24, y=5..9)
    _draw_top_plane(c, 5, 5, 24, 9, wd[0], cd[3], cd[4], cd[5], cd[6], wd[1], grain=True)
    # Twin brass top hinges on the 3/4 cap (x=9..10 & x=18..19, y=6)
    c.hline(9, 10, 6, yl[4])
    c.hline(18, 19, 6, yl[4])

    # Main front wooden frame & warm cork/plywood backing (x=5..23, y=10..39)
    c.fill_rect(5, 10, 23, 39, wd[0])
    c.fill_rect(6, 10, 22, 38, cd[4])
    c.vline(6, 10, 38, cd[5])  # sunlit left wooden stile
    c.vline(22, 10, 38, cd[3])  # shaded right wooden stile
    c.fill_rect(7, 10, 21, 37, fw[3])  # inner cork/plywood display board

    # Front wooden legs extending down to floor (x=5..8 & x=20..23, y=39..44)
    for lx1, lx2 in ((5, 8), (20, 23)):
        c.fill_rect(lx1, 39, lx2, 44, wd[0])
        c.vline(lx1 + 1, 39, 43, cd[5])
        c.vline(lx1 + 2, 39, 43, cd[3])
        c.hline(lx1 + 1, lx2 - 1, 43, wd[2])  # rubber foot pad

    # --- 3. Two Colorful Hand-Drawn Bunkasai Posters Taped to Board ---
    # (A) Upper Poster: "2-B MAID CAFE" Pastel Pink & Cream Flyer (x=8..20, y=11..22)
    c.fill_rect(8, 11, 20, 22, cr[6])
    c.hline(8, 20, 11, pk[4])
    c.hline(8, 20, 12, pk[3])
    # Cute crimson heart & teacup drawing on poster (x=10..14, y=14..19)
    c.hline(10, 12, 14, rd[4])
    c.set(11, 15, rd[3])
    c.fill_rect(10, 17, 12, 19, pk[4])
    c.hline(9, 13, 20, pk[2])
    # Hand-lettered lines & directional arrow on right half of poster (x=15..19)
    c.hline(15, 19, 15, pk[3])
    c.hline(15, 18, 17, wd[3])
    c.hline(15, 19, 19, rd[3])
    c.set(18, 18, rd[3])
    c.set(18, 20, rd[3])
    # Blue masking tape strips across top corners
    c.set(8, 11, bl[4])
    c.set(9, 11, bl[5])
    c.set(19, 11, bl[4])
    c.set(20, 11, bl[5])

    # (B) Lower Poster: "3-A HAUNTED HOUSE" Dark Navy & Spooky Ghost Flyer (x=8..20, y=24..36)
    c.fill_rect(8, 24, 20, 36, nv[1])
    c.hline(8, 20, 24, rd[3])
    c.hline(8, 20, 25, nv[2])
    # Cute white paper ghost illustration on dark poster (x=10..13, y=27..33)
    c.fill_rect(10, 28, 13, 32, wh[6])
    c.hline(11, 12, 27, wh[6])
    c.set(11, 29, nv[0])
    c.set(13, 29, nv[0])
    c.set(10, 33, wh[4])
    c.set(12, 33, wh[4])
    # Eerie yellow/cyan text strokes & arrow on right of haunted poster (x=15..19)
    c.hline(15, 19, 28, yl[4])
    c.hline(15, 18, 30, bl[5])
    c.hline(15, 19, 33, yl[5])
    c.set(15, 32, yl[4])
    c.set(15, 34, yl[4])
    # Yellow masking tape corners on lower poster
    c.set(8, 24, yl[4])
    c.set(20, 24, yl[4])
    c.set(8, 36, yl[4])
    c.set(20, 36, yl[4])

    # Cute handmade tissue-paper flower rosettes stuck to top-left & top-right corners of stand
    _draw_paper_flower(c, 6, 9, pk, small=True)
    _draw_paper_flower(c, 22, 9, yl, small=True)

    c.save("jp-j09-fest-poster-stand")


# ==============================================================================
# 8. jp-j09-fest-balloon-arch (64x48, 4x3, Class A)
# 체육관 문화제 풍선 아치 (무지개색 클러스터 풍선 아치, 체육관 입구 환영, 열린 통행 중앙, 사람 없음)
# ==============================================================================
def gen_fest_balloon_arch() -> None:
    c = Canvas(64, 48)
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    pk = P["pink"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    pv = P["pavement"]

    # Ground contact shadows ONLY under left & right arch pedestals (center x=17..46 stays completely clear!)
    c.shadow_oval(10.5, 43.5, 7.2, 2.8, pv[0], pv[1])
    c.shadow_oval(53.5, 43.5, 7.2, 2.8, pv[0], pv[1])

    # --- 1. Weighted Gymnasium Arch Base Pedestals (Class A 5px 3/4 Top Surface, x=4..16 & x=47..59, y=39..45) ---
    for px1, px2 in ((4, 16), (47, 59)):
        _draw_top_plane(c, px1, 39, px2, 43, nv[0], bl[2], wh[4], wh[5], wh[6], nv[1])
        # Blue-and-white gymnasium base rim (y=44..45)
        c.fill_rect(px1, 44, px2, 45, nv[0])
        c.hline(px1 + 1, px2 - 1, 44, bl[3])
        # Chrome inner support pole socket glimpse at y=39..41
        mid_x = (px1 + px2) // 2
        c.fill_rect(mid_x - 1, 38, mid_x + 1, 40, sl[4])

    # --- 2. Suspended High Festive Pennant String Under Crown (x=18..45, y=13..16 — clear walkthrough!) ---
    c.hline(17, 46, 13, wh[4])
    pennant_cols = [yl[4], pk[4], tl[4], or_[4], bl[4], gr[4], rd[4]]
    for idx, bx in enumerate(range(19, 45, 4)):
        pc = pennant_cols[idx % len(pennant_cols)]
        c.hline(bx, bx + 2, 14, pc)
        c.set(bx + 1, 15, pc)

    # Curly pastel ribbons dangling neatly beside inner upper shoulders (x=16, y=18..24 & x=47, y=18..24)
    for rx, rcol in ((16, pk[4]), (47, yl[4])):
        for ry in range(17, 24):
            c.set(rx + (ry % 2), ry, rcol)

    # --- 3. Helical Rainbow Cluster Balloon Archway (Back Layer -> Front Layer for Crisp 3D Overlap) ---
    # Rainbow color wheel sequence around the arch from bottom-left -> top crown -> bottom-right
    ramps = [rd, or_, yl, gr, tl, bl, pk]

    # Back-layer balloons tucked slightly deeper/behind to create authentic helical 4-balloon cluster thickness
    back_balloons = [
        (7, 37, 3, 3, rd),
        (13, 35, 3, 3, or_),
        (7, 30, 3, 3, or_),
        (13, 28, 3, 3, yl),
        (8, 23, 3, 3, gr),
        (14, 21, 3, 3, tl),
        (10, 16, 3, 3, bl),
        (16, 13, 3, 3, pk),
        (19, 8, 3, 3, rd),
        (25, 6, 3, 3, or_),
        (32, 5, 3, 3, yl),
        (39, 6, 3, 3, gr),
        (45, 8, 3, 3, tl),
        (48, 13, 3, 3, bl),
        (54, 16, 3, 3, pk),
        (50, 21, 3, 3, rd),
        (56, 23, 3, 3, or_),
        (50, 28, 3, 3, yl),
        (56, 30, 3, 3, gr),
        (50, 35, 3, 3, tl),
        (56, 37, 3, 3, bl),
    ]
    for cx, cy, rx, ry, rmp in back_balloons:
        _draw_shaded_balloon(c, cx, cy, rx, ry, rmp, wh[5])

    # Foreground plump cluster balloons spiraling smoothly from left base up over the crown and down right base
    front_balloons = [
        # Left column ascending
        (10, 38, 3, 3, rd),
        (8, 33, 3, 3, or_),
        (12, 31, 3, 3, yl),
        (9, 26, 3, 3, yl),
        (13, 24, 3, 3, gr),
        (10, 19, 3, 3, tl),
        (14, 16, 3, 3, bl),
        # Left shoulder curve
        (14, 11, 3, 3, pk),
        (19, 11, 3, 3, rd),
        (22, 7, 3, 3, or_),
        # Grand top crown (y=4..10)
        (27, 9, 3, 3, yl),
        (29, 5, 3, 3, gr),
        (35, 5, 3, 3, tl),
        (37, 9, 3, 3, bl),
        # Right shoulder curve
        (42, 7, 3, 3, pk),
        (45, 11, 3, 3, rd),
        (50, 11, 3, 3, or_),
        # Right column descending
        (50, 16, 3, 3, yl),
        (54, 19, 3, 3, gr),
        (51, 24, 3, 3, tl),
        (55, 26, 3, 3, bl),
        (52, 31, 3, 3, pk),
        (56, 33, 3, 3, rd),
        (53, 38, 3, 3, pk),
    ]
    for idx, (cx, cy, rx, ry, rmp) in enumerate(front_balloons):
        _draw_shaded_balloon(c, cx, cy, rx, ry, rmp, wh[6] if idx % 2 == 0 else cr[6])

    # Shiny Golden Foil Star Accent Balloons at Top Center & Inner Shoulders!
    for sx, sy in ((32, 8), (16, 15), (48, 15)):
        c.fill_rect(sx - 1, sy - 1, sx + 1, sy + 1, yl[4])
        c.set(sx, sy - 2, yl[5])
        c.set(sx - 2, sy, yl[5])
        c.set(sx + 2, sy, or_[3])
        c.set(sx, sy + 2, or_[3])
        c.set(sx - 1, sy - 1, wh[6])
        c.set(sx, sy, yl[5])

    c.save("jp-j09-fest-balloon-arch")


# ==============================================================================
# 9. jp-j09-fest-campfire-stk (48x48, 3x3, Class A)
# 문화제 후야제 캠프파이어 (우물 정(井)자로 높게 쌓은 후야제 목재 장작더미와 타오르는 주황·금빛 불길, 불티)
# ==============================================================================
def gen_fest_campfire_stk() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    sl = P["soil"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow around stone fire-pit perimeter
    c.shadow_oval(24.0, 40.5, 19.5, 6.2, pv[0], pv[1])

    # --- 1. Protective Schoolyard Stone Ring & Glowing Ash/Ember Bed (x=5..42, y=33..45) ---
    # Sunken dark ash & glowing crimson coal bed inside the ring
    c.fill_ellipse(24.0, 39.0, 16.5, 5.2, kr[1])
    c.fill_ellipse(24.0, 39.0, 13.5, 4.0, rd[1])
    # Scattered glowing red/orange embers across ash bed
    ember_pts = [
        (15, 39, rd[3]), (17, 40, or_[3]), (20, 41, yl[4]), (23, 40, or_[4]),
        (25, 41, rd[4]), (28, 40, or_[4]), (31, 39, rd[3]), (22, 38, yl[4]), (26, 38, or_[5]),
    ]
    for ex, ey, ecol in ember_pts:
        c.set(ex, ey, ecol)

    # Back-half courtyard stones forming upper fire-ring arc (y=33..37)
    back_stones = [(8, 36), (12, 34), (17, 33), (30, 33), (35, 34), (39, 36)]
    for sx, sy in back_stones:
        c.fill_rect(sx - 1, sy, sx + 2, sy + 2, st[1])
        c.hline(sx, sx + 1, sy, st[4])

    # --- 2. Classic Japanese Koyasai 5-Tier Log-Cabin (井 / Igeta) Timber Crib (x=10..37, y=22..40) ---
    # Helper for horizontal split cedar log with round light cut ends & bark grain
    def draw_h_log(x1: int, x2: int, y: int, charred_mid: bool = True) -> None:
        c.fill_rect(x1, y, x2, y + 3, dw[0])
        c.hline(x1 + 1, x2 - 1, y, cd[4])
        c.hline(x1 + 1, x2 - 1, y + 1, wd[4])
        c.hline(x1 + 1, x2 - 1, y + 2, wd[2])
        if charred_mid:
            # Charred & glowing fire-licked center section of the log!
            c.hline(19, 28, y, dw[2])
            c.hline(18, 29, y + 1, kr[1])
            c.hline(20, 27, y + 2, rd[2])
            c.set(22, 0 + y + 1, or_[3])
            c.set(26, 0 + y + 1, rd[3])
        # Cut circular log ends at left & right tips
        for ex in (x1, x2 - 1):
            c.fill_rect(ex, y + 1, ex + 1, y + 2, cr[4])
            c.set(ex, y + 1, cr[5])

    # Helper for foreshortened 3/4 front-to-back cross log (showing 3/4 top bark + bright round front cut face)
    def draw_depth_log(cx: int, y_back: int, y_front: int) -> None:
        for yy in range(y_back, y_front):
            c.set(cx - 1, yy, dw[1])
            c.set(cx, yy, cd[4])
            c.set(cx + 1, yy, wd[3])
            c.set(cx + 2, yy, dw[1])
        # Crisp circular front cut log-end face (3x3) at y_front - 1 .. y_front + 1
        c.fill_rect(cx - 1, y_front - 1, cx + 2, y_front + 1, wd[1])
        c.fill_rect(cx, y_front - 1, cx + 1, y_front, cr[5])
        c.set(cx + 1, y_front, cd[4])  # growth ring center

    # Tier 1 (Bottom): Rear h-log, Left/Right depth logs, Front h-log
    draw_h_log(11, 36, 34, charred_mid=True)
    draw_depth_log(13, 34, 39)
    draw_depth_log(33, 34, 39)
    draw_h_log(10, 37, 37, charred_mid=True)

    # Tier 2: Slightly stepped inward for stable towering bonfire crib
    draw_h_log(12, 35, 30, charred_mid=True)
    draw_depth_log(14, 30, 35)
    draw_depth_log(32, 30, 35)
    draw_h_log(11, 36, 33, charred_mid=True)

    # Tier 3: Mid crib glowing brightly from within
    draw_h_log(13, 34, 26, charred_mid=True)
    draw_depth_log(15, 26, 31)
    draw_depth_log(31, 26, 31)
    # Inner diagonal kindling branches glowing inside the crib core (y=24..33)
    c.line(18, 32, 26, 23, rd[3])
    c.line(29, 32, 21, 23, or_[3])
    draw_h_log(12, 35, 29, charred_mid=True)

    # Tier 4 (Upper crib rim where roaring flames burst upward! y=22..26)
    draw_depth_log(16, 22, 27)
    draw_depth_log(30, 22, 27)
    draw_h_log(13, 34, 25, charred_mid=True)

    # Front-half courtyard fire-ring stones overlapping very bottom ash edge (y=39..44)
    front_stones = [(7, 39), (11, 41), (16, 42), (21, 42), (26, 42), (31, 42), (36, 41), (40, 39)]
    for sx, sy in front_stones:
        c.fill_rect(sx - 1, sy, sx + 2, sy + 2, st[0])
        c.fill_rect(sx, sy, sx + 1, sy + 1, st[3])
        # Warm orange firelight reflection on inner top edge of stones!
        c.hline(sx, sx + 1, sy, or_[3] if (16 <= sx <= 31) else st[5])

    # --- 3. Blazing Multi-Layered Bonfire Flames & Rising Golden Sparks (x=13..34, y=3..31) ---
    # Layer 1: Deep crimson-red outer flame silhouette & flickering side tongues
    outer_flames = [
        (15, 23, 17, 25), (30, 23, 32, 25),
        (16, 19, 31, 27), (18, 15, 29, 26), (20, 11, 27, 24), (22, 8, 25, 16),
        (15, 16, 16, 18), (31, 15, 32, 18), (19, 9, 20, 12), (28, 10, 29, 13),
    ]
    for x1, y1, x2, y2 in outer_flames:
        c.fill_rect(x1, y1, x2, y2, rd[3])
    # Sculpted jagged flame tips in crimson/deep-orange (removing blocky corners)
    c.set(16, 19, TRANSPARENT)
    c.set(31, 19, TRANSPARENT)
    c.set(18, 15, rd[2])
    c.set(29, 15, rd[2])
    c.set(23, 6, rd[4])
    c.set(24, 7, rd[3])
    c.set(19, 8, rd[3])
    c.set(28, 9, rd[3])

    # Layer 2: Vibrant tangerine-orange mid flames (x=17..30, y=9..28)
    mid_flames = [
        (17, 21, 30, 27), (19, 16, 28, 26), (21, 12, 26, 23), (22, 9, 24, 15),
        (17, 18, 18, 20), (29, 17, 30, 20),
    ]
    for x1, y1, x2, y2 in mid_flames:
        c.fill_rect(x1, y1, x2, y2, or_[4])
    c.set(23, 8, or_[4])
    c.set(20, 11, or_[3])
    c.set(27, 12, or_[3])

    # Layer 3: Golden-yellow blazing inner flame tongues (x=19..28, y=12..28)
    inner_flames = [
        (19, 22, 28, 28), (20, 18, 27, 26), (22, 14, 25, 22),
    ]
    for x1, y1, x2, y2 in inner_flames:
        c.fill_rect(x1, y1, x2, y2, yl[4])
    c.set(23, 12, yl[4])
    c.set(24, 13, yl[4])
    c.set(20, 16, yl[5])
    c.set(27, 17, yl[4])

    # Layer 4: White-hot heart at base of roaring fire (x=21..26, y=20..27)
    c.fill_rect(21, 22, 26, 27, yl[5])
    c.fill_rect(22, 23, 25, 26, cr[6])
    c.set(23, 20, yl[5])
    c.set(24, 21, cr[6])

    # Detached flickering flame wisps & rising koyasai sparks into night sky (y=2..14)
    sparks = [
        (16, 13, or_[4]), (14, 9, rd[4]), (17, 6, yl[4]), (21, 4, or_[5]),
        (24, 2, yl[5]), (27, 5, or_[4]), (31, 8, yl[4]), (33, 12, rd[4]), (29, 3, or_[3]),
    ]
    for sx, sy, scol in sparks:
        c.set(sx, sy, scol)

    c.save("jp-j09-fest-campfire-stk")


# ==============================================================================
# 10. jp-j09-fest-costume-rack (48x32, 3x2, Class B)
# 연극부·문화제 의상 행거 (기사 망토·프릴 에이프런 드레스·기모노가 걸린 이동식 스틸 행거와 소품 골판지 상자)
# ==============================================================================
def gen_fest_costume_rack() -> None:
    c = Canvas(48, 32)
    sl = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    pk = P["pink"]
    tl = P["teal"]
    cd = P["cedar"]
    st = P["straw"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadow beneath rolling garment rack & prop cardboard boxes
    c.shadow_rect(3, 25, 32, 30, pv[0], pv[1])
    c.shadow_rect(32, 24, 46, 30, pv[0], pv[1])

    # --- 1. Rolling Chrome Steel Garment Rack Frame & Bottom 3/4 Shoe/Prop Shelf (x=4..31, y=3..29) ---
    # 4 swivel caster wheels under bottom base corners (y=27..29)
    for wx in (5, 9, 26, 30):
        c.fill_rect(wx, 28, wx + 1, 29, kr[1])
        c.set(wx, 27, sl[4])

    # Bottom 3/4 steel bar & mesh storage base shelf (x=4..31, y=24..27 — clear 3/4 depth!)
    c.stroke_rect(4, 24, 31, 27, sl[1])
    c.hline(5, 30, 24, sl[5])  # rear bar
    c.fill_rect(5, 25, 30, 26, sl[3])  # foreshortened wire shelf surface
    for mx in range(6, 30, 2):
        c.set(mx, 25, sl[4])
    c.hline(5, 30, 27, sl[6])  # bright front chrome rail

    # Pair of red & dark stage boots / dress shoes resting on the bottom rack shelf!
    c.fill_rect(9, 23, 11, 25, rd[2])
    c.set(10, 23, rd[4])
    c.fill_rect(17, 24, 19, 25, kr[1])
    c.set(18, 24, wh[5])

    # Chrome upright side poles (x=5..6 & x=29..30, y=3..26) + Top horizontal hanging rail (y=3..4)
    for px in (5, 29):
        c.vline(px, 4, 26, sl[2])
        c.vline(px + 1, 4, 26, sl[6])
    c.hline(5, 30, 3, sl[6])
    c.hline(5, 30, 4, sl[2])
    # Top end stoppers + witch/wizard pointed stage hat perched on left rack finial (x=3..8, y=1..5)
    c.hline(3, 8, 4, nv[1])
    c.fill_rect(4, 2, 6, 3, nv[2])
    c.set(5, 1, nv[3])
    c.hline(4, 6, 3, yl[4])  # gold hat buckle band

    # Three wire coat hangers hooked onto the top chrome bar (x=10, 18, 25, y=4..6)
    for hx in (10, 18, 25):
        c.set(hx, 4, sl[5])
        c.set(hx, 5, sl[4])
        c.hline(hx - 2, hx + 2, 6, sl[3])

    # --- 2. Three Distinct Hanging Drama-Club & Bunkasai Costumes (Draped Fabric Only — NO People!) ---
    # (A) Left Costume: Hero/Knight Crimson Velvet Cape & Silver Shoulder Pauldrons (x=7..13, y=6..22)
    # Gleaming steel shoulder armor pads + gold chain clasp at neck (y=6..9)
    c.fill_rect(7, 7, 8, 8, sl[5])
    c.fill_rect(12, 7, 13, 8, sl[4])
    c.hline(9, 11, 7, yl[4])
    c.set(10, 8, yl[5])  # gold medallion clasp
    # Flowing pleated crimson cape with gold hem border (y=9..22)
    c.fill_rect(7, 9, 13, 21, rd[1])
    c.vline(8, 9, 20, rd[4])
    c.vline(9, 9, 21, rd[3])
    c.vline(10, 9, 21, rd[2])
    c.vline(11, 9, 21, rd[4])
    c.vline(12, 9, 20, rd[2])
    c.hline(8, 12, 21, yl[4])  # royal gold trim along cape hem
    c.set(7, 20, yl[3])
    c.set(13, 20, yl[3])

    # (B) Middle Costume: Pastel Navy-and-White Frilly Maid/Princess Apron Dress (x=15..21, y=6..22)
    # Puffed pastel sleeves + navy bodice + pink chest ribbon bow (y=7..12)
    c.fill_rect(15, 7, 21, 12, nv[2])
    c.set(15, 7, wh[6])  # white collar/puff left
    c.set(21, 7, wh[5])  # white collar/puff right
    c.hline(17, 19, 7, wh[6])  # Peter-Pan collar
    c.hline(17, 19, 9, pk[4])  # pink ribbon bow at neckline
    c.set(18, 9, pk[5])
    # Flared navy skirt overlaid with crisp white frilly apron & lace hem (x=14..22, y=13..22)
    c.fill_rect(15, 13, 21, 21, nv[1])
    c.fill_rect(14, 16, 22, 20, nv[2])
    # White ruffled pinafore apron center (x=16..20, y=12..20)
    c.fill_rect(16, 12, 20, 19, wh[6])
    c.vline(19, 12, 19, wh[4])
    # White lace ruffle dots along bottom dress hem (y=21..22)
    for lx in range(15, 22):
        c.set(lx, 21, wh[6] if lx % 2 == 0 else wh[4])

    # (C) Right Costume: Colorful Teal Floral Stage Kimono with Crimson-Gold Obi Sash (x=23..28, y=6..23)
    # Crossed white-and-teal kimono collar & wide hanging sleeves (y=7..14)
    c.fill_rect(23, 7, 28, 22, tl[2])
    c.fill_rect(24, 7, 27, 22, tl[4])
    c.set(25, 7, wh[6])  # juban white inner collar V
    c.set(26, 8, wh[5])
    # Long draping furisode kimono sleeves on left & right edges (y=8..16)
    c.vline(23, 8, 16, tl[5])
    c.vline(28, 8, 16, tl[3])
    # Crimson & gold brocade obi sash around waist (y=12..14)
    c.fill_rect(24, 12, 27, 14, rd[3])
    c.hline(24, 27, 13, yl[4])
    # Sakura pink/gold floral pixel motifs on lower kimono skirt (y=16..21)
    c.set(25, 17, pk[5])
    c.set(24, 18, pk[4])
    c.set(27, 19, yl[5])
    c.set(26, 20, pk[4])

    # --- 3. Right Side Drama-Club Cardboard Prop Box, Golden Crown & Prop Sword (x=33..45, y=13..29) ---
    # Sturdy 3/4 corrugated cardboard prop box (`연극부`, x=33..45, y=16..28)
    _draw_top_plane(c, 33, 16, 45, 20, wd[0], cd[3], cd[4], cd[5], st[4], wd[1])
    # Packing tape strip across top lid seam (y=17..18)
    c.hline(35, 43, 18, st[3])
    # Cardboard box front face (y=21..28) with white prop label sticker
    c.fill_rect(33, 21, 45, 28, wd[0])
    c.fill_rect(34, 21, 44, 27, cd[3])
    c.vline(34, 21, 27, cd[4])
    # White paper inventory label on box front (x=36..42, y=23..26)
    c.fill_rect(36, 23, 42, 26, wh[6])
    c.hline(37, 41, 24, nv[3])
    c.hline(37, 40, 25, rd[3])

    # Prop Wooden Hero Sword Hilt Leaning Behind/Beside Box (x=34..36, y=11..16)
    c.vline(35, 11, 15, yl[4])  # gold hilt grip
    c.set(35, 10, rd[4])  # pommel gem
    c.hline(33, 37, 14, yl[5])  # crossguard
    c.vline(35, 15, 16, sl[5])  # silver blade entering box

    # Gleaming Golden Paper-Mache Royal Stage Crown Resting on Top of Prop Box! (x=38..43, y=13..17)
    c.fill_rect(38, 15, 43, 17, or_[3])
    c.hline(38, 43, 16, yl[4])
    # Three crown spikes with bright tips
    for cx in (38, 40, 43):
        c.set(cx, 14, yl[5])
        c.set(cx, 13, wh[6] if cx == 40 else yl[4])
    # Ruby & sapphire prop jewels set into crown band
    c.set(39, 16, bl[4])
    c.set(41, 16, rd[4])

    c.save("jp-j09-fest-costume-rack")


ITEMS = [
    ("jp-j09-fest-entrance-arch", 4, 3, "A"),
    ("jp-j09-class-maid-cafe-bn", 3, 3, "A"),
    ("jp-j09-haunted-house-ent", 3, 3, "A"),
    ("jp-j09-fest-crepe-booth", 4, 3, "A"),
    ("jp-j09-fest-yakisoba-grl", 3, 2, "B"),
    ("jp-j09-fest-band-stage-lg", 4, 3, "A"),
    ("jp-j09-fest-poster-stand", 2, 3, "A"),
    ("jp-j09-fest-balloon-arch", 4, 3, "A"),
    ("jp-j09-fest-campfire-stk", 3, 3, "A"),
    ("jp-j09-fest-costume-rack", 3, 2, "B"),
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
        "J09 Japanese School Cultural Festival (Bunkasai), Maid Cafe, Haunted House & Stage - Batch j09_b08 (4x QA + 1x | fable-city.json)",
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
    gen_fest_entrance_arch()
    gen_class_maid_cafe_bn()
    gen_haunted_house_ent()
    gen_fest_crepe_booth()
    gen_fest_yakisoba_grl()
    gen_fest_band_stage_lg()
    gen_fest_poster_stand()
    gen_fest_balloon_arch()
    gen_fest_campfire_stk()
    gen_fest_costume_rack()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
