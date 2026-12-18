#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b04
(검도부·궁도부·유도부·다도부(무도장) 10종)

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
# 1. jp-j09-kendo-armor-stand (48x32, 3x2, Class B)
# 검도부 호구 거치대 2조 (원목 거치대 위 남색·진홍 보구 2세트: 호면·광택 흉갑·갑상·호완)
# ==============================================================================
def gen_kendo_armor_stand() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    nv = P["navy"]
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kn = P["kinari"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow beneath wide 2-bay wooden bogu rack
    c.shadow_rect(4, 26, 44, 30, pv[0], pv[1])

    # Sturdy 3/4 cedar display plinth shelf (x=3..44, y=20..28)
    _draw_top_plane(c, 3, 20, 44, 26, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)
    # Front cedar apron & 3 block feet
    c.fill_rect(4, 27, 43, 28, wd[3])
    c.vline(3, 26, 28, dw[1])
    c.vline(44, 26, 28, dw[1])
    c.hline(4, 43, 28, dw[1])
    # Center divider groove & block feet
    c.vline(23, 21, 28, dw[2])
    for fx1, fx2 in ((5, 8), (22, 25), (39, 42)):
        c.fill_rect(fx1, 28, fx2, 29, wd[2])
        c.hline(fx1, fx2, 29, dw[0])

    # Helper to draw one complete bogu armor set mounted on a vertical T-post
    def draw_bogu(cx: int, crimson_do: bool) -> None:
        # Vertical wooden support post peeking at neck & bottom
        c.fill_rect(cx - 1, 10, cx + 1, 23, wd[3])
        c.vline(cx - 1, 10, 23, cd[4])

        # --- TARE (갑상 waist flaps draping over stand front, y=19..25) ---
        c.fill_rect(cx - 5, 19, cx + 5, 24, nv[1])
        c.hline(cx - 5, cx + 5, 19, nv[0])
        # Three vertical o-dare panels with indigo border stitching
        for ox in (cx - 4, cx - 1, cx + 2):
            c.fill_rect(ox, 20, ox + 2, 24, nv[2])
            c.vline(ox, 20, 24, nv[3])
            c.hline(ox, ox + 2, 23, mp[2])  # decorative crimson leather trim band
            c.hline(ox, ox + 2, 24, nv[0])

        # --- DO (광택 옻칠 흉갑 chestplate, y=11..20) ---
        # Mune (upper embroidered chest leather breastplate, y=11..14)
        c.fill_rect(cx - 5, 11, cx + 5, 14, nv[1])
        c.set(cx - 5, 11, TRANSPARENT)
        c.set(cx + 5, 11, TRANSPARENT)
        c.set(cx - 2, 11, TRANSPARENT)
        c.set(cx - 1, 11, TRANSPARENT)
        c.set(cx, 11, TRANSPARENT)
        c.set(cx + 1, 11, TRANSPARENT)
        c.set(cx + 2, 11, TRANSPARENT)
        # U-shaped scooped neck opening & crimson/gold diagonal stitch accents on mune
        c.hline(cx - 4, cx - 2, 12, mp[3])
        c.hline(cx + 2, cx + 4, 12, mp[3])
        c.set(cx - 3, 13, yl[3])
        c.set(cx + 3, 13, yl[3])
        c.hline(cx - 4, cx + 4, 14, rd[3] if not crimson_do else yl[3])

        # Glossy curved Do-dai belly shell (y=14..20)
        for dy in range(14, 21):
            hw = 5 if dy < 20 else 4
            for dx in range(-hw, hw + 1):
                px = cx + dx
                if abs(dx) == hw or dy == 20:
                    col = kr[0] if not crimson_do else mp[0]
                elif crimson_do:
                    # Rich glossy crimson-red urushi lacquer belly
                    if dx in (-3, -2) and dy in (15, 16, 17):
                        col = rd[4]
                    elif dx == -2 and dy == 15:
                        col = rd[5]
                    elif dx <= 0:
                        col = rd[2]
                    elif dx <= 2:
                        col = mp[2]
                    else:
                        col = mp[1]
                else:
                    # Deep glossy black urushi lacquer belly with crisp specular reflection
                    if dx == -3 and dy in (15, 16, 17):
                        col = kr[5]
                    elif dx == -2 and dy in (15, 16):
                        col = cw[4]
                    elif dx <= 0:
                        col = kr[2]
                    elif dx <= 2:
                        col = kr[1]
                    else:
                        col = kr[0]
                c.set(px, dy, col)
        # Crisp diagonal gloss highlight dot on crimson do too
        if crimson_do:
            c.set(cx - 2, 15, wh[5])
            c.set(cx - 3, 16, rd[5])

        # --- MEN (검도 호면 helmet + mendare shoulder flaps, y=2..12) ---
        # Mendare quilted indigo shoulder wings draping down left & right (y=6..12)
        for side in (-1, 1):
            sx1 = cx + side * 4
            sx2 = cx + side * 6
            if sx1 > sx2:
                sx1, sx2 = sx2, sx1
            c.fill_rect(sx1, 6, sx2, 12, nv[2] if side == -1 else nv[1])
            c.vline(sx1 if side == -1 else sx2, 6, 12, nv[0])
            # Quilted horizontal stitch ribs & crimson corner leather patch
            c.hline(sx1, sx2, 8, nv[3] if side == -1 else nv[2])
            c.hline(sx1, sx2, 10, nv[3] if side == -1 else nv[2])
            c.hline(sx1, sx2, 11, rd[3] if side == -1 else mp[2])
            c.hline(sx1, sx2, 12, nv[0])

        # 3/4 Top-down rounded indigo crown of Men helmet (y=2..6)
        c.hline(cx - 3, cx + 3, 2, nv[0])
        c.hline(cx - 4, cx + 4, 3, nv[3])
        c.set(cx - 4, 3, nv[0])
        c.set(cx + 4, 3, nv[0])
        c.hline(cx - 2, cx, 3, nv[4])  # 3/4 top crown highlight
        c.hline(cx - 4, cx + 4, 4, nv[2])
        c.set(cx - 4, 4, nv[0])
        c.set(cx + 4, 4, nv[0])
        c.hline(cx - 3, cx + 1, 4, nv[3])

        # Mengane titanium/steel face grille (x=cx-3..cx+3, y=5..9)
        c.fill_rect(cx - 3, 5, cx + 3, 9, kr[0])
        # Red leather frame border around face grille (chi-gawa)
        c.vline(cx - 3, 5, 9, rd[2])
        c.vline(cx + 3, 5, 9, mp[2])
        # Horizontal gleaming steel mengane bars + central vertical spine
        for gy in (5, 7, 9):
            c.hline(cx - 2, cx + 2, gy, sl[5] if gy < 9 else sl[4])
        c.hline(cx - 2, cx + 2, 6, kr[1])
        c.hline(cx - 2, cx + 2, 8, kr[1])
        c.set(cx - 1, 5, cw[5])
        c.set(cx - 1, 7, cw[5])
        # Central vertical metal bar with red accent dot at top/chin
        c.vline(cx, 5, 9, sl[6])
        c.set(cx, 4, rd[3])
        c.hline(cx - 2, cx + 2, 10, nv[1])  # Tsuki-dare throat guard
        c.set(cx, 10, mp[3])

        # --- KOTE (호완 padded indigo & deerskin gauntlets resting on shelf corners) ---
        for kx, dir_s in ((cx - 8, -1), (cx + 6, 1)):
            # Indigo quilted wrist cuff
            c.fill_rect(kx, 21, kx + 2, 23, nv[2] if dir_s == -1 else nv[1])
            c.hline(kx, kx + 2, 20, nv[3])
            c.vline(kx if dir_s == -1 else kx + 2, 21, 24, nv[0])
            # Cream/kinari smoked-deerskin padded fist head in front
            c.fill_rect(kx, 23, kx + 2, 24, kn[3])
            c.set(kx + 1, 23, kn[5])
            c.hline(kx, kx + 2, 25, dw[1])

    # Left set (cx=13): Classic glossy black Do + indigo/crimson trim
    draw_bogu(13, crimson_do=False)
    # Right set (cx=34): Glossy crimson-lacquer Do + indigo/gold trim
    draw_bogu(34, crimson_do=True)

    # Small folded white tenugui / bogu maintenance tag in center gap on shelf (x=21..25, y=21..23)
    c.fill_rect(21, 21, 25, 23, wh[5])
    c.hline(21, 25, 21, wh[6])
    c.hline(22, 24, 22, nv[3])
    c.hline(21, 25, 24, wd[2])

    c.save("jp-j09-kendo-armor-stand")


# ==============================================================================
# 2. jp-j09-shinai-bamboo-rack (48x48, 3x3, Class A)
# 죽도·목검 세로 보관대 (삼나무 거치대에 정돈된 쪼갠 대나무 죽도 6자루와 참나무 목검 2자루)
# ==============================================================================
def gen_shinai_bamboo_rack() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    kn = P["kinari"]
    kr = P["kuro"]
    rd = P["red"]
    nv = P["navy"]
    pk = P["pink"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 41, 43, 46, pv[0], pv[1])

    # --- LOWER CEDAR BASE TROUGH BOX (Class A 3/4 base, x=5..42, y=34..44) ---
    # 6px deep 3/4 top plane of base trough (y=34..39)
    _draw_top_plane(c, 5, 34, 42, 40, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)
    # Recessed dark trough slot inside base top where sword pommels rest (x=8..39, y=36..37)
    c.fill_rect(8, 36, 39, 37, dw[1])
    c.hline(8, 39, 35, wd[2])
    # Front solid cedar fascia (y=41..43) + side block feet (y=44)
    c.fill_rect(6, 41, 41, 43, cd[3])
    c.hline(6, 41, 41, cd[4])
    c.vline(5, 40, 44, dw[1])
    c.vline(42, 40, 44, dw[1])
    c.hline(6, 41, 43, dw[1])
    # Wooden dojo block feet
    c.fill_rect(6, 44, 10, 44, dw[0])
    c.fill_rect(37, 44, 41, 44, dw[0])

    # --- SIDE UPRIGHT CEDAR PILLARS (x=6..8 and x=39..41, y=14..35) ---
    for px1 in (6, 39):
        c.fill_rect(px1, 14, px1 + 2, 35, cd[3])
        c.vline(px1, 14, 35, dw[1])
        c.vline(px1 + 1, 14, 34, cd[5])
        c.vline(px1 + 2, 14, 35, wd[2])

    # Back lower stabilizing stretcher bar (x=9..38, y=29..31)
    c.hline(9, 38, 29, wd[2])
    c.hline(9, 38, 30, cd[2])
    c.hline(9, 38, 31, dw[1])

    # --- UPPER NOTCHED RETAINING SHELF BEAM (Class A 5px 3/4 top plane, x=5..42, y=13..19) ---
    _draw_top_plane(c, 5, 13, 42, 19, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)
    # Carved dark slot notches along the top plane for the 8 weapons
    weapon_xs = [10, 14, 18, 22, 26, 30, 34, 37]
    for wx in weapon_xs:
        c.fill_rect(wx - 1, 15, wx + 1, 16, dw[1])

    # --- 6 SPLIT-BAMBOO SHINAI (죽도, slots 0..5: x=10, 14, 18, 22, 26, 30) ---
    tsuru_accents = [rd[3], nv[3], pk[3], nv[3], rd[3], st[4]]
    for idx in range(6):
        sx = weapon_xs[idx]
        top_y = 3 + (idx % 2)  # subtle 1px natural height variation
        # White deerskin sakigawa tip cap (top_y .. top_y+2)
        c.vline(sx, top_y, top_y + 2, wh[6])
        c.vline(sx + 1, top_y, top_y + 2, cw[3])
        c.set(sx - 1, top_y + 1, kr[1])

        # Upper bamboo stave above shelf (top_y+3 .. 15)
        for y in range(top_y + 3, 16):
            c.set(sx - 1, y, st[1])
            c.set(sx, y, st[5] if y % 5 != 0 else st[3])  # bamboo node ring every 5px
            c.set(sx + 1, y, st[3])
        # Nakayui white leather mid-strap around y=11
        c.hline(sx - 1, sx + 1, 11, wh[5])
        c.set(sx, 11, wh[6])

        # Lower bamboo stave below shelf down to tsuba guard (y=19..26)
        for y in range(19, 27):
            c.set(sx - 1, y, st[1])
            c.set(sx, y, st[4] if y % 4 != 0 else st[2])
            c.set(sx + 1, y, st[2])
        # Colored tsuru tension cord knot accent just above tsuba (y=25)
        c.set(sx, 25, tsuru_accents[idx])

        # Circular leather/resin Tsuba handguard in 3/4 perspective (y=26..27, width 4px)
        c.hline(sx - 1, sx + 2, 26, kn[3] if idx % 2 == 0 else dw[3])
        c.set(sx, 26, kn[5] if idx % 2 == 0 else cd[4])
        c.hline(sx - 1, sx + 2, 27, wd[2])

        # White smoked-deerskin Tsuka handle grip descending into trough (y=28..37)
        for y in range(28, 38):
            c.set(sx - 1, y, cw[1])
            c.set(sx, y, wh[6] if y % 2 == 0 else wh[4])
            c.set(sx + 1, y, kn[2])

    # --- 2 SOLID OAK BOKKEN (참나무 목검, slots 6..7: x=34, 37) ---
    for b_idx, bx in enumerate((34, 37)):
        # Red oak vs dark walnut bokken
        b_hi = cd[4] if b_idx == 0 else dw[5]
        b_md = wd[4] if b_idx == 0 else dw[3]
        b_dk = dw[2] if b_idx == 0 else dw[1]
        top_y = 5 + b_idx
        # Slightly curved katana kissaki tip & blade above shelf
        c.set(bx + 1, top_y, b_hi)
        for y in range(top_y + 1, 16):
            off = 1 if y < 9 else 0
            c.set(bx + off, y, b_hi)
            c.set(bx + off + 1, y, b_dk)
        # Lower blade & handle below shelf (y=19..37)
        for y in range(19, 38):
            c.set(bx, y, b_md if y > 27 else b_hi)
            c.set(bx + 1, y, b_dk)
        # Small dark plastic/leather bokken tsuba ring at y=27
        c.hline(bx - 1, bx + 2, 27, kr[1])
        c.set(bx, 27, kr[3])

    # Small brass dojo inventory plaque centered on front base fascia (x=21..26, y=41..42)
    c.fill_rect(21, 41, 26, 42, yl[3])
    c.hline(22, 25, 41, yl[5])

    c.save("jp-j09-shinai-bamboo-rack")


# ==============================================================================
# 3. jp-j09-kyudo-target-mound (64x48, 4x3, Class A)
# 궁도장 흙 과녁판 아즈치 (기와 지붕 덮인 흙둑 아즈치·동심원 흑백 과녁 3개·깃털 화살)
# ==============================================================================
def gen_kyudo_target_mound() -> None:
    c = Canvas(64, 48)
    kw = P["kawara"]
    ib = P["ibushi"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    so = P["soil"]
    ea = P["earth"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["straw"]
    rd = P["red"]
    stn = P["stone"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 41, 61, 46, pv[0], pv[1])

    # --- CLASS A 3/4 TILED AZUCHI SHELTER ROOF (x=2..61, y=3..14, 11px deep!) ---
    # Ridge cap at top (y=3..5)
    c.hline(3, 60, 3, kw[0])
    c.hline(3, 60, 4, kw[6])
    c.hline(4, 58, 4, kw[7])
    c.hline(3, 60, 5, kw[3])
    # Sloped 3/4 kawara roof tile plane (y=6..12) with vertical tile ribs
    for y in range(6, 13):
        base_t = kw[5] if y <= 8 else (kw[4] if y <= 10 else kw[3])
        rib_t = kw[2] if y >= 9 else kw[3]
        hi_t = kw[6] if y <= 8 else kw[5]
        c.set(2, y, kw[0])
        c.set(61, y, kw[0])
        for x in range(3, 61):
            if x % 4 == 0:
                col = rib_t
            elif x % 4 == 1 and x < 46:
                col = hi_t
            else:
                col = base_t
            c.set(x, y, col)
    # Horizontal roof course shadow step & round軒先 eave tiles (y=12..14)
    c.hline(3, 60, 9, kw[2])
    for x in range(3, 61):
        c.set(x, 13, kw[6] if x % 4 in (1, 2) else kw[2])
    c.set(2, 13, kw[0])
    c.set(61, 13, kw[0])
    # Cedar fascia beam & deep roof eave shadow (y=14..15)
    c.hline(3, 60, 14, dw[2])
    c.hline(4, 59, 14, cd[3])
    c.hline(4, 59, 15, dw[0])

    # --- SUPPORTING CEDAR POSTS (left x=4..7, right x=56..59, y=15..42) ---
    for px1 in (4, 56):
        c.fill_rect(px1, 15, px1 + 3, 42, cd[3])
        c.vline(px1, 15, 42, dw[1])
        c.vline(px1 + 1, 16, 41, cd[5])
        c.vline(px1 + 2, 16, 41, cd[4])
        c.vline(px1 + 3, 15, 42, wd[1])

    # --- TRADITIONAL KYUDO DOJO VALANCE CURTAIN (maku, x=8..55, y=15..19) ---
    # Classic indigo-and-white vertical striped ceremonial bunting curtain under roof
    for x in range(8, 56):
        band = ((x - 8) // 4) % 2
        for y in range(15, 19):
            if y == 15:
                col = nv[0] if band == 0 else cw[1]
            elif band == 0:
                col = nv[3] if (x % 4 in (1, 2) and y < 18) else nv[2]
            else:
                col = wh[5] if (x % 4 in (1, 2) and y < 18) else cw[3]
            c.set(x, y, col)
        # Scalloped bottom fringe shadow at y=19
        c.set(x, 19, so[0] if (x % 4 in (0, 3)) else (nv[1] if band == 0 else cw[2]))

    # --- SLOPED EARTHEN EMBANKMENT MOUND (azuchi, x=8..55, y=20..38) ---
    for y in range(20, 39):
        for x in range(8, 56):
            if y <= 21:
                col = so[0]
            elif y <= 24:
                col = so[1] if (x + y * 3) % 7 != 0 else so[2]
            elif y <= 33:
                col = so[2] if (x * 3 + y * 5) % 9 not in (0, 1) else ea[1]
            else:
                col = ea[1] if (x + y) % 5 != 0 else so[3]
            # Side shadow near timber posts
            if x in (8, 9, 54, 55) and y < 36:
                col = so[0] if x in (8, 55) else so[1]
            c.set(x, y, col)

    # Foreground white sand/gravel catch trench + heavy cedar retaining curb (y=38..44)
    c.hline(8, 55, 38, stn[4])
    c.hline(8, 55, 39, stn[5])
    for x in range(9, 55, 3):
        c.set(x, 38, stn[3])
        c.set(x + 1, 39, stn[6])
    # Heavy front cedar retaining beam (neridai curb, x=3..60, y=40..44)
    c.hline(3, 60, 40, dw[1])
    c.hline(4, 59, 41, cd[5])  # 3/4 top edge of front retaining beam
    c.fill_rect(4, 42, 59, 43, cd[3])
    c.vline(3, 40, 44, dw[1])
    c.vline(60, 40, 44, dw[1])
    c.hline(3, 60, 44, dw[0])

    # --- THREE CONCENTRIC KASUMI-MATO TARGETS (cx=17, 32, 47, cy=29, r=5.2) ---
    def draw_mato(cx: int, cy: int) -> None:
        # Earthen seating shadow behind/under lower-right of wooden target hoop
        for dy in range(-5, 7):
            for dx in range(-5, 7):
                d2 = dx * dx + dy * dy
                if 24 < d2 <= 36 and (dx > 0 or dy > 0):
                    c.set(cx + dx, cy + dy, so[0])
        # Concentric target face
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if d2 <= 27:
                    if d2 <= 2:
                        col = kr[1]  # inner black bullseye core
                    elif d2 <= 7:
                        col = wh[6]  # inner white ring
                    elif d2 <= 15:
                        col = kr[1]  # middle black ring
                    elif d2 <= 22:
                        col = wh[6] if (dx + dy <= 2) else wh[4]  # outer white ring
                    else:
                        col = kr[0] if (dx > 0 or dy > 0) else st[3]  # bamboo hoop rim
                    c.set(cx + dx, cy + dy, col)
        # Ensure crisp 1px bullseye center
        c.set(cx, cy, kr[0])

    for mcx in (17, 32, 47):
        draw_mato(mcx, 29)

    # --- FEATHERED KYUDO ARROWS (ya) STUCK IN TARGETS ---
    def draw_arrow(hx: int, hy: int, dx_tail: int, dy_tail: int, crest: RGBA) -> None:
        # Dark impact shadow dot on target
        c.set(hx, hy + 1, cw[1])
        # Bamboo shaft angled out toward shooter (up-left or down-left)
        tx = hx + dx_tail
        ty = hy + dy_tail
        c.line(hx, hy, tx, ty, st[4])
        c.set(hx, hy, st[2])
        # Crisp white hawk-feather fletching (hane) at tail end
        c.set(tx, ty - 1, wh[6])
        c.set(tx - 1, ty, wh[6])
        c.set(tx, ty + 1, cw[4])
        c.set(tx + 1, ty, crest)  # colored Hagi糸 binding band

    # Target 1 (left): arrow in inner white ring
    draw_arrow(18, 28, -4, -3, rd[3])
    # Target 2 (center): two tight arrows right in/near bullseye!
    draw_arrow(32, 29, -4, -3, rd[4])
    draw_arrow(33, 30, -4, -2, nv[4])
    # Target 3 (right): arrow in upper-right ring
    draw_arrow(48, 28, -4, -3, rd[3])

    c.save("jp-j09-kyudo-target-mound")


# ==============================================================================
# 4. jp-j09-kyudo-bow-rack (48x48, 3x3, Class A)
# 궁도부 장궁·화살통 거치대 (비대칭 일본 장궁 유미 4자루 원목 거치대와 흰 깃털 화살 찬 원통 화살통)
# ==============================================================================
def gen_kyudo_bow_rack() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["straw"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    rd = P["red"]
    mp = P["maple"]
    nv = P["navy"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadows for bow rack (left) and cylindrical quiver (right)
    c.shadow_rect(3, 41, 33, 46, pv[0], pv[1])
    c.shadow_oval(39.0, 43.0, 6.0, 3.0, pv[0], pv[1])

    # --- LEFT: TALL WOODEN KYUDO YUMI RACK (x=4..32, y=11..44, Class A) ---
    # Lower sturdy cedar base cabinet/trough (6px 3/4 top plane y=35..40 + front fascia y=41..44)
    _draw_top_plane(c, 4, 35, 32, 41, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)
    # Four recessed leather/wood heel rests on top deck
    bow_xs = [10, 15, 20, 25]
    for bx in bow_xs:
        c.fill_rect(bx - 1, 37, bx + 1, 38, dw[2])
    c.fill_rect(5, 42, 31, 43, cd[3])
    c.hline(5, 31, 42, cd[4])
    c.vline(4, 41, 44, dw[1])
    c.vline(32, 41, 44, dw[1])
    c.hline(4, 32, 44, dw[0])

    # Left & right vertical cedar posts (x=5..7 and x=29..31, y=15..35)
    for px1 in (5, 29):
        c.fill_rect(px1, 15, px1 + 2, 35, cd[3])
        c.vline(px1, 15, 35, dw[1])
        c.vline(px1 + 1, 15, 35, cd[5])
        c.vline(px1 + 2, 15, 35, wd[2])

    # Upper notched crossbeam shelf (Class A 5px 3/4 top plane, x=4..32, y=12..17)
    _draw_top_plane(c, 4, 12, 32, 17, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)
    for bx in bow_xs:
        c.fill_rect(bx - 1, 14, bx + 1, 15, dw[1])

    # --- FOUR ASYMMETRICAL LONG JAPANESE YUMI BOWS (y=2..38) ---
    # Authentic yumi proportions: tall upper limb (2/3 length), nigiri leather grip ~1/3 from bottom (y=27..29),
    # graceful recurve S-profile + taut vertical tsuru bowstring!
    bow_styles = [
        (st[5], st[3], rd[3]),   # Natural smoked bamboo + crimson suede grip
        (mp[4], mp[2], wh[5]),   # Vermilion-lacquered yumi + white grip
        (st[4], cd[3], nv[3]),   # Aged amber bamboo + indigo grip
        (kr[3], kr[1], rd[4]),   # Glossy black carbon/lacquer yumi + red grip
    ]
    for idx, bx in enumerate(bow_xs):
        b_hi, b_dk, grip_col = bow_styles[idx]
        # Taut hemp tsuru string on right side of curve (x = bx + 1, y=4..37)
        for sy in range(4, 38):
            if sy not in (16, 17):
                c.set(bx + 1, sy, cr[5] if sy % 2 == 0 else cw[3])
        # Asymmetrical yumi limb curve (y=2..38)
        for y in range(2, 39):
            if y <= 4:
                # Upper recurve tip (ura-zori) curving slightly right to meet string at (bx+1, 3)
                off = 1 if y <= 3 else 0
            elif y <= 21:
                # Sweeping upper bow arc bowing 2px left
                off = -2 if 8 <= y <= 17 else -1
            elif y <= 26:
                off = -1
            elif y <= 29:
                # Nigiri leather grip (~1/3 up from bottom!)
                off = -1
            elif y <= 35:
                # Shorter lower limb arc
                off = -1 if y <= 33 else 0
            else:
                # Bottom弭 yahazu nock meeting string at (bx+1, 38)
                off = 1 if y >= 37 else 0

            px = bx + off
            if 27 <= y <= 29:
                c.set(px, y, grip_col)
                c.set(px + 1, y, dw[1])
            elif y in (5, 24):
                # Decorative籐 rattan bindings (kabura-to)
                c.set(px, y, cr[4])
            else:
                c.set(px, y, b_hi)
                if 6 <= y <= 34:
                    c.set(px - 1 if off == -2 else px + 1, y, b_dk)
        # Top & bottom yahazu horn tips
        c.set(bx + 1, 2, wh[5])
        c.set(bx + 1, 38, wh[4])

    # --- RIGHT: CYLINDRICAL LACQUERED QUIVER STAND PACKED WITH ARROWS (x=35..43, y=13..43) ---
    # Quiver cylinder body (x=35..43, y=24..43) with 5px 3/4 elliptical mouth (y=23..27)
    for y in range(25, 43):
        for x in range(35, 44):
            if x in (35, 43):
                col = dw[0]
            elif x in (36, 37):
                col = mp[3] if y not in (29, 37) else yl[4]
            elif x in (38, 39):
                col = mp[2] if y not in (29, 37) else yl[5]
            elif x in (40, 41):
                col = dw[2] if y not in (29, 37) else yl[3]
            else:
                col = dw[1] if y not in (29, 37) else yl[2]
            c.set(x, y, col)
    # Rounded bottom rim of cylinder (y=43)
    c.hline(36, 42, 43, dw[0])
    c.hline(37, 41, 42, dw[2])

    # 3/4 Elliptical open mouth of quiver (x=35..43, y=22..26, 5px tall ellipse!)
    c.fill_ellipse(39.0, 24.0, 4.2, 2.2, yl[3])
    c.fill_ellipse(39.0, 24.0, 3.2, 1.4, dw[0])

    # Bouquet of white-fletched bamboo kyudo arrows rising out of quiver mouth (y=11..24)
    # Draw dark interior depth behind shafts first so individual bamboo shafts separate crisply!
    c.fill_rect(37, 17, 41, 24, dw[1])
    arrow_specs = [
        (36, 13, rd[3], st[4]),
        (38, 15, yl[4], st[2]),
        (39, 11, nv[3], st[5]),
        (40, 14, nv[4], st[2]),
        (42, 13, rd[4], st[4]),
    ]
    for ax, top_ay, crest_c, shaft_c in arrow_specs:
        # Individual bamboo shaft inside mouth up to fletching
        c.vline(ax, top_ay + 4, 24, shaft_c)
        # Crisp white eagle/hawk feather vanes (fletching)
        c.vline(ax, top_ay, top_ay + 3, wh[6] if shaft_c != st[2] else cw[4])
        if ax in (36, 39):
            c.vline(ax - 1, top_ay + 1, top_ay + 3, wh[5])
        if ax in (39, 42):
            c.vline(ax + 1, top_ay + 1, top_ay + 3, cw[3])
        # Colored crest wrap & nock tip
        c.set(ax, top_ay + 4, crest_c)
        c.set(ax, top_ay, wh[6])

    c.save("jp-j09-kyudo-bow-rack")


# ==============================================================================
# 5. jp-j09-judo-tatami-stack (48x32, 3x2, Class B)
# 유도장 다다미 매트 적재 (초록·파랑 비닐 유도 매트 적재 더미와 접힌 흰 유도복·검은띠)
# ==============================================================================
def gen_judo_tatami_stack() -> None:
    c = Canvas(48, 32)
    md = P["midori"]
    ms = P["moss"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    yl = P["yellow"]
    cd = P["cedar"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 25, 44, 30, pv[0], pv[1])

    # Low wooden dojo storage skid edge peeking at very bottom (y=27..28)
    for sx1, sx2 in ((7, 11), (22, 26), (37, 41)):
        c.fill_rect(sx1, 27, sx2, 28, cd[3])
        c.hline(sx1, sx2, 28, dw[1])

    # --- STACKED FRONT SLAB LAYERS OF GREEN & BLUE VINYL JUDO MATS (y=17..27) ---
    # 5 thick vinyl mats below the top mat: alternating tournament green & blue (2px per mat)
    mat_layers = [
        (25, 26, bl[1], bl[3], bl[4], 0),   # bottom blue mat
        (23, 24, md[1], md[3], md[4], 0),   # green mat
        (21, 22, bl[1], bl[3], bl[4], 1),   # blue mat (1px natural stack jog!)
        (19, 20, md[1], md[3], md[4], 0),   # green mat
        (17, 18, md[2], md[4], md[5], 0),   # top green mat front edge
    ]
    for y1, y2, c_out, c_mid, c_hi, jog in mat_layers:
        lx1, lx2 = 5 + jog, 42 + jog
        c.hline(lx1, lx2, y1, c_hi)
        c.hline(lx1, lx2, y2, c_mid)
        c.vline(lx1, y1, y2, c_out)
        c.vline(lx2, y1, y2, c_out)
        # Subtle center square-mat seam line at x=23+jog
        c.vline(23 + jog, y1, y2, c_out)
    c.hline(5, 42, 27, nv[0])

    # --- EXPANSIVE 3/4 TOP SURFACE OF JUDO TATAMI MAT (x=5..42, y=6..16, 11px deep!) ---
    for y in range(6, 17):
        for x in range(5, 43):
            if x in (5, 42) or y == 6:
                c.set(x, y, md[1])
            else:
                # Left square is classic olive-green tatami, inner border accent strip on left/back is blue tournament zone
                is_blue_zone = (6 <= x <= 11 and 7 <= y <= 15)
                if is_blue_zone:
                    base = bl[4] if (x + y * 2 < 28) else bl[3]
                    if (x + y) % 3 == 0:
                        base = bl[3] if base == bl[4] else bl[2]
                    c.set(x, y, base)
                else:
                    base = md[5] if (x + (y - 6) * 2 < 36) else md[4]
                    # Subtle vinyl tatami weave ribs (every 2px horizontal grain)
                    if y % 2 == 1 and (x % 4 in (0, 1)):
                        base = md[4] if base == md[5] else ms[3]
                    c.set(x, y, base)
    # Crisp 1px top-left edge highlight & center tatami seam
    c.hline(12, 41, 7, md[6])
    c.hline(6, 11, 7, bl[5])
    c.vline(12, 7, 16, md[2])
    c.vline(24, 7, 16, md[3])
    c.hline(6, 41, 16, md[6])  # front bevel of top mat
    c.hline(6, 11, 16, bl[5])

    # --- FOLDED WHITE JUDOGI UNIFORM & BLACK BELT ON TOP RIGHT (x=22..39, y=5..15) ---
    # Cast shadow of thick folded gi on green tatami
    c.fill_rect(23, 14, 40, 15, md[2])
    c.vline(40, 8, 15, md[2])

    # Thick folded white sashiko-weave judogi stack (x=22..39, y=6..14)
    # Top plane of folded gi (y=6..11) + puffy front folded cloth edge (y=12..14)
    c.fill_rect(22, 6, 39, 11, wh[5])
    c.hline(23, 38, 6, wh[6])
    c.vline(22, 6, 13, cw[2])
    c.vline(39, 6, 13, cw[2])
    # Quilted sashiko diamond texture dots & V-shaped thick lapel collar at top-center (x=28..33, y=6..10)
    for gy in range(7, 11):
        for gx in range(23, 39):
            if (gx + gy) % 3 == 0:
                c.set(gx, gy, cw[4])
    # Crisp V-neck judogi collar fold
    c.line(27, 6, 30, 9, cw[3])
    c.line(34, 6, 31, 9, cw[3])
    c.line(28, 6, 30, 8, wh[6])
    c.line(33, 6, 31, 8, wh[6])
    c.set(30, 7, cw[1])
    c.set(31, 7, cw[1])

    # Puffy 2-layer front thickness of folded white uniform (y=12..14)
    c.hline(23, 38, 12, wh[6])
    c.hline(23, 38, 13, cw[3])
    c.hline(25, 36, 13, cw[2])  # fold crease between jacket and pants
    c.hline(23, 38, 14, wh[4])

    # --- BLACK BELT (KURO-OBI) CINCHED ACROSS GI WITH KNOT & GOLD DAN STRIPES ---
    # Belt band wrapping across y=9..10 and down front y=11..14
    c.fill_rect(22, 9, 39, 10, kr[1])
    c.hline(23, 38, 9, kr[3])
    # Central square obi knot at (30..32, 9..11)
    c.fill_rect(29, 8, 32, 11, kr[0])
    c.set(30, 8, kr[3])
    c.set(31, 9, kr[2])
    # Two hanging belt tails draping over the front edge of the gi onto the mat (y=11..16)
    c.line(29, 11, 27, 15, kr[1])
    c.line(30, 11, 28, 15, kr[2])
    c.line(32, 11, 34, 15, kr[1])
    c.line(31, 11, 33, 15, kr[0])
    # Tiny golden embroidered rank bars / kanji stitch at belt tail tip!
    c.set(27, 14, yl[4])
    c.set(34, 14, yl[4])

    c.save("jp-j09-judo-tatami-stack")


# ==============================================================================
# 6. jp-j09-dojo-kamidana-flag (48x32, 3x2, Class A)
# 무도장 신단과 필승 현판 (편백나무 신단 선반과 굵은 붓글씨 현판 액자가 걸린 도장 정면 벽체)
# ==============================================================================
def gen_dojo_kamidana_flag() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    yl = P["yellow"]
    fl = P["foliage"]
    rd = P["red"]
    st = P["straw"]
    pv = P["pavement"]

    # Ground contact shadow beneath dojo shomen wall unit
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # --- CLASS A 3/4 TOP CEDAR WALL BEAM / CORNICE (x=3..44, y=3..8, 6px deep!) ---
    _draw_top_plane(c, 3, 3, 44, 8, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)

    # --- DOJO FRONT WALL PANELING (x=3..44, y=9..28) ---
    # Outer dark cedar structural pillars (x=3..5 and x=42..44)
    for px1 in (3, 42):
        c.fill_rect(px1, 9, px1 + 2, 28, wd[3])
        c.vline(px1, 9, 28, dw[1])
        c.vline(px1 + 1, 9, 27, cd[4])
        c.vline(px1 + 2, 9, 28, dw[2])

    # Warm hinoki/plaster shomen wall face (x=6..41, y=9..25)
    for y in range(9, 26):
        for x in range(6, 42):
            col = cr[5] if (y > 10 and x < 38) else cr[4]
            if y == 9:
                col = cr[2]  # cornice shadow
            elif x % 6 == 0:
                col = cr[3]  # subtle vertical hinoki plank groove
            c.set(x, y, col)

    # Lower cedar wainscot rail / baseboard (x=5..42, y=25..28)
    c.hline(6, 41, 25, cd[5])
    c.fill_rect(6, 26, 41, 27, cd[3])
    c.hline(3, 44, 28, dw[1])

    # --- LEFT: HINOKI CYPRESS KAMIDANA SHRINE SHELF (x=7..24, y=9..23) ---
    # Sacred white shimenawa rope + 4 zigzag white shide paper drops under top beam (x=8..23, y=9..11)
    for sx in range(8, 24):
        c.set(sx, 9, st[4] if sx % 2 == 0 else st[5])
    for shx in (10, 14, 17, 21):
        c.set(shx, 10, wh[6])
        c.set(shx + (1 if shx % 2 == 0 else 0), 11, wh[5])

    # Miniature Hinoki Shinto Shrine (miya-gata, x=12..19, y=11..19)
    # Peaked roof with golden chigi finials
    c.set(12, 11, cd[6])
    c.set(19, 11, cd[6])
    c.hline(12, 19, 12, cd[5])
    c.hline(11, 20, 13, cd[6])
    c.hline(11, 20, 14, wd[3])
    # Shrine body + miniature double gold doors
    c.fill_rect(13, 15, 18, 19, cd[5])
    c.vline(13, 15, 19, cd[3])
    c.vline(18, 15, 19, wd[3])
    c.fill_rect(15, 16, 16, 18, yl[4])
    c.set(15, 16, yl[5])

    # Pair of green sakaki leaf sprigs in tiny white porcelain vases (x=8..9 and x=22..23)
    for vx in (8, 22):
        # White vase (y=17..19)
        c.fill_rect(vx, 17, vx + 1, 19, wh[6])
        c.vline(vx + 1, 17, 19, cw[3])
        # Lush green sakaki leaves (y=14..16)
        c.set(vx, 15, fl[5])
        c.set(vx + 1, 14, fl[4])
        c.set(vx + 1, 16, fl[3])
        c.set(vx - 1 if vx == 8 else vx + 2, 15, fl[4])

    # Tiny white offering dishes (kawarake) in front of shrine doors
    c.set(14, 19, wh[6])
    c.set(17, 19, wh[6])

    # Projecting 3/4 cypress kamidana shelf board + carved brackets (x=7..24, y=20..23)
    c.hline(7, 24, 20, cd[6])
    c.hline(7, 24, 21, cd[4])
    c.hline(8, 23, 22, wd[2])  # cast shadow on wall under shelf
    c.vline(9, 22, 23, cd[3])
    c.vline(22, 22, 23, cd[3])

    # --- RIGHT: FRAMED BOLD BLACK-ON-WHITE CALLIGRAPHY PLAQUE (현판, x=27..40, y=11..22) ---
    # Wall drop-shadow behind frame
    c.hline(28, 41, 23, cr[2])
    c.vline(41, 12, 23, cr[2])

    # Hanging cords up to beam
    c.set(30, 10, dw[2])
    c.set(37, 10, dw[2])

    # Dark lacquer wooden frame with gold corner brackets (x=27..40, y=11..22)
    c.stroke_rect(27, 11, 40, 22, dw[1])
    c.hline(28, 39, 11, dw[3])
    for cx_c, cy_c in ((27, 11), (40, 11), (27, 22), (40, 22)):
        c.set(cx_c, cy_c, yl[3])
    # Crisp white washi paper interior (x=28..39, y=12..21)
    c.fill_rect(28, 12, 39, 21, wh[6])
    c.hline(28, 39, 12, cw[3])
    c.vline(28, 12, 21, cw[4])

    # Bold black ink kanji strokes (2 characters side-by-side: 「武」「道」 / 「必勝」 feel)
    # Right character (x=35..38, y=14..19)
    c.hline(35, 38, 14, kr[0])
    c.vline(36, 13, 19, kr[0])
    c.hline(35, 38, 16, kr[1])
    c.set(38, 18, kr[0])
    c.set(35, 18, kr[1])
    # Left character (x=30..33, y=14..19)
    c.hline(30, 33, 14, kr[0])
    c.fill_rect(31, 15, 33, 17, kr[1])
    c.set(32, 16, wh[6])
    c.vline(30, 15, 19, kr[0])
    c.hline(30, 33, 19, kr[0])

    # Tiny vermilion hanko artist stamp in bottom-left of calligraphy paper (x=29, y=19..20)
    c.set(29, 19, rd[3])
    c.set(29, 20, rd[4])

    c.save("jp-j09-dojo-kamidana-flag")


# ==============================================================================
# 7. jp-j09-dojo-wooden-bench (48x32, 3x2, Class B)
# 도장 원목 벤치와 하카마 (삼나무 벤치 위 주름 잡힌 남색 하카마·흰 면수건 테누구이·스포츠 물병)
# ==============================================================================
def gen_dojo_wooden_bench() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 24, 44, 30, pv[0], pv[1])

    # --- BENCH LEGS & STRETCHER (y=19..28, depth-offset back vs front legs) ---
    # Recessed darker back legs (x=9..11 and x=36..38, y=19..25)
    for bx1 in (9, 36):
        c.fill_rect(bx1, 19, bx1 + 2, 25, wd[1])
        c.vline(bx1, 19, 25, dw[0])
    # Lower horizontal wooden stretcher crossbar between trestles (x=8..39, y=23..24)
    c.hline(8, 39, 23, wd[3])
    c.hline(8, 39, 24, dw[1])
    # Foreground brighter sturdy cedar block legs (x=6..9 and x=38..41, y=19..28)
    for fx1 in (6, 38):
        c.fill_rect(fx1, 19, fx1 + 3, 28, wd[3])
        c.vline(fx1, 19, 28, dw[1])
        c.vline(fx1 + 1, 19, 27, cd[4])
        c.vline(fx1 + 3, 19, 28, dw[1])
        c.hline(fx1, fx1 + 3, 28, dw[0])

    # --- STURDY AGED CEDAR BENCH SEAT (x=3..44, y=11..19, 7px deep 3/4 top + front apron!) ---
    _draw_top_plane(c, 3, 11, 44, 18, dw[1], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)
    # Classic two-plank dojo bench lengthwise center gap at y=14
    c.hline(4, 43, 14, wd[2])
    c.hline(4, 42, 15, cd[5])
    # Thick wooden front rail apron at y=18..19
    c.hline(4, 43, 18, wd[3])
    c.hline(4, 43, 19, dw[1])
    c.vline(3, 17, 19, dw[1])
    c.vline(44, 17, 19, dw[1])

    # --- LEFT-CENTER: NEATLY PLEATED INDIGO HAKAMA UNIFORM (x=7..21, y=9..17) ---
    # Cast shadow on bench
    c.hline(8, 22, 16, wd[2])
    c.vline(22, 11, 16, wd[2])
    # Folded indigo hakama body (x=7..21, y=9..15)
    c.fill_rect(7, 9, 21, 15, nv[2])
    c.hline(7, 21, 9, nv[0])
    c.vline(7, 9, 16, nv[0])
    c.vline(21, 9, 16, nv[0])
    # Signature 5 crisp vertical hakama pleats (hida) along top surface
    for px in (9, 12, 14, 17, 19):
        c.vline(px, 10, 14, nv[4])
        c.vline(px + 1, 10, 14, nv[1])
    # Traditional crossed himo waist straps folded cleanly over the middle (y=11..13)
    c.line(9, 11, 19, 13, nv[4])
    c.line(9, 13, 19, 11, nv[5])
    c.fill_rect(13, 11, 15, 13, nv[3])
    c.set(14, 12, nv[5])
    # Front 2px folded fabric edge draping slightly at bench lip (y=15..16)
    c.hline(8, 20, 15, nv[3])
    c.hline(8, 20, 16, nv[1])

    # --- CENTER-RIGHT: FOLDED WHITE TENUGUI HEADCLOTH (x=24..31, y=11..15) ---
    c.hline(25, 32, 15, wd[2])
    c.fill_rect(24, 11, 31, 14, wh[5])
    c.hline(24, 31, 11, wh[6])
    c.vline(24, 11, 14, cw[3])
    c.vline(31, 11, 14, cw[2])
    # Classic indigo dojo motif printed on white cotton tenugui
    c.hline(26, 29, 12, nv[3])
    c.set(27, 13, nv[2])
    c.set(29, 13, nv[2])
    c.hline(24, 31, 14, cw[3])

    # --- RIGHT: CLUB SPORTS SQUEEZE WATER BOTTLE (x=35..39, y=5..15) ---
    # Shadow to right on bench
    c.fill_rect(39, 13, 41, 15, wd[2])
    # Bottle cylinder body (blue & white sports bottle, x=35..39, y=8..15)
    for y in range(8, 16):
        is_white_band = (10 <= y <= 12)
        c.set(35, y, bl[1] if not is_white_band else cw[2])
        c.set(36, y, bl[5] if not is_white_band else wh[6])
        c.set(37, y, bl[4] if not is_white_band else wh[5])
        c.set(38, y, bl[3] if not is_white_band else cw[3])
        c.set(39, y, bl[1] if not is_white_band else cw[2])
    c.hline(36, 38, 15, bl[2])
    # 3/4 elliptical screw lid (y=6..8) + bright red pull-nozzle at top (37, 5)
    c.hline(36, 38, 6, wh[6])
    c.hline(35, 39, 7, cw[4])
    c.set(35, 7, cw[2])
    c.set(39, 7, cw[2])
    c.set(37, 5, rd[4])
    c.set(37, 6, rd[3])

    c.save("jp-j09-dojo-wooden-bench")


# ==============================================================================
# 8. jp-j09-table-tennis-club (64x32, 4x2, Class B)
# 탁구부 경기용 탁구대 (남색 접이식 경기용 탁구대·흰 라인·중앙 네트·빨간 라켓과 흰 탁구공)
# ==============================================================================
def gen_table_tennis_club() -> None:
    c = Canvas(64, 32)
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    ora = P["orange"]
    cd = P["cedar"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow beneath 4x2 tournament ping-pong table
    c.shadow_rect(4, 24, 60, 30, pv[0], pv[1])

    # --- FOLDING STEEL UNDERCARRIAGE & CASTER WHEELS (y=19..28) ---
    # Recessed back legs (x=10..11, 27..28, 35..36, 52..53)
    for bx in (10, 27, 35, 52):
        c.vline(bx, 20, 25, sl[1])
        c.vline(bx + 1, 20, 25, sl[2])

    # Diagonal silver folding scissor struts under left & right halves
    c.line(9, 24, 25, 20, sl[3])
    c.line(54, 24, 38, 20, sl[3])
    c.hline(25, 38, 23, sl[2])

    # Outer square steel U-legs (x=7..8 and x=55..56, y=20..28)
    for lx in (7, 55):
        c.vline(lx, 20, 28, sl[1])
        c.vline(lx + 1, 20, 28, sl[4])
        c.set(lx, 28, kr[0])
        c.set(lx + 1, 28, kr[1])

    # Center twin wheeled transport legs (x=25..26 and x=37..38, y=20..28) with red caster wheels!
    for wx in (25, 37):
        c.vline(wx, 20, 26, sl[2])
        c.vline(wx + 1, 20, 26, sl[4])
        # Caster fork & red locking wheel
        c.fill_rect(wx, 27, wx + 1, 28, rd[3])
        c.set(wx, 27, rd[4])
        c.set(wx + 1, 28, kr[1])

    # --- TOURNAMENT NAVY-BLUE TABLETOP (x=3..60, y=7..19, strictly rectangular 11px 3/4 top!) ---
    for y in range(7, 18):
        for x in range(3, 61):
            if x in (3, 60) or y == 7:
                c.set(x, y, nv[0])
            else:
                # Subtle top-left to bottom-right matte tournament blue lighting
                col = bl[2] if (x + (y - 7) * 2 < 46) else nv[2]
                if y == 9 and 8 <= x <= 28:
                    col = bl[3]  # subtle matte sheen
                c.set(x, y, col)

    # Crisp 1px bright white regulation boundary lines + horizontal doubles center line!
    c.hline(4, 59, 8, cw[5])     # back white sideline
    c.hline(4, 59, 17, wh[6])    # front white sideline
    c.vline(4, 8, 17, wh[6])     # left white endline
    c.vline(59, 8, 17, cw[4])    # right white endline
    c.hline(5, 58, 12, cw[4])    # center white doubles line

    # Front dark steel table apron (y=18..19) + tiny tournament logo mark
    c.hline(3, 60, 18, sl[2])
    c.hline(3, 60, 19, kr[0])
    c.set(3, 18, nv[0])
    c.set(60, 18, nv[0])
    # Tiny club/manufacturer badge on left & right apron
    c.hline(14, 16, 18, yl[4])
    c.hline(47, 49, 18, wh[5])

    # --- CRISP CENTER NET & CLAMP POSTS (x=31..32, y=4..19) ---
    # Net cast shadow onto right court (x=33..35, y=8..17)
    for y in range(8, 17):
        c.set(33, y, nv[1])
        if y > 9:
            c.set(34, y, nv[1] if y != 12 else cw[2])

    # Back net post clamp jutting 1px above back edge (x=31..32, y=4..7)
    c.fill_rect(31, 4, 32, 7, sl[2])
    c.set(31, 4, sl[5])
    # Upright mesh net spanning back-to-front across table center (x=31..32, y=5..17)
    for y in range(5, 18):
        # Left pixel column is crisp white top-tape / mesh highlight, right column is dark mesh weave
        c.set(31, y, wh[6] if y <= 6 else (cw[5] if y % 2 == 0 else sl[3]))
        c.set(32, y, wh[5] if y == 5 else (sl[2] if y % 2 == 0 else cw[2]))
    # Front net post clamp gripping front edge of table (x=31..32, y=15..20)
    c.fill_rect(31, 16, 32, 20, sl[2])
    c.vline(31, 15, 19, sl[5])
    c.set(31, 15, wh[6])
    c.set(32, 20, kr[1])

    # --- PADDLES & PING-PONG BALLS ON TABLETOP ---
    # Left court: Red rubber shakehand paddle (x=11..16, y=10..15) + white ball at (21, 10)
    c.fill_ellipse(14.0, 12.5, 2.4, 1.8, rd[3])
    c.set(13, 12, rd[4])
    c.set(14, 12, rd[5])
    c.hline(12, 16, 14, nv[1])  # paddle shadow
    # Cedar flared handle pointing down-left
    c.set(11, 14, cd[5])
    c.set(10, 15, cd[3])
    # Crisp white ball + shadow on left court
    c.set(22, 11, nv[1])
    c.set(21, 10, wh[6])
    c.set(22, 10, cw[4])

    # Right court: Pair of paddles (black rubber side up + red rubber paddle) & 2 balls!
    # Black-side paddle at (x=47..52, y=12..16)
    c.fill_ellipse(49.0, 13.5, 2.3, 1.7, kr[1])
    c.set(48, 13, kr[3])
    c.set(49, 12, rd[3])  # red sponge side-tape rim!
    c.set(52, 15, cd[5])
    c.set(53, 16, cd[3])
    # White match ball near net (x=39, y=14) + orange 3-star practice ball near back-right (x=53, y=10)
    c.set(40, 15, nv[1])
    c.set(39, 14, wh[6])
    c.set(54, 11, nv[1])
    c.set(53, 10, ora[5])

    c.save("jp-j09-table-tennis-club")


# ==============================================================================
# 9. jp-j09-club-locker-sports (48x48, 3x3, Class A)
# 운동부 부실 철제 사물함 (3문형 회색 철제 사물함·가운데 문 열림: 등번호 유니폼·테니스 라켓·운동화)
# ==============================================================================
def gen_club_locker_sports() -> None:
    c = Canvas(48, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    pv = P["pavement"]

    # Ground contact shadow (including under swung-open center door!)
    c.shadow_rect(4, 40, 44, 45, pv[0], pv[1])
    c.shadow_rect(28, 42, 35, 46, pv[0], pv[1])

    # --- CLASS A 3/4 FLAT STEEL LOCKER BANK ROOF (x=5..42, y=4..11, 7px deep!) ---
    _draw_top_plane(c, 5, 4, 42, 11, sl[1], sl[3], sl[4], cw[3], cw[5], sl[1], grain=False)
    # Subtle 3-bay welded roof seam lines at x=17 and x=30
    c.vline(17, 5, 9, sl[3])
    c.vline(30, 5, 9, sl[3])

    # Outer steel cabinet frame & dark recessed plinth base (x=5..42, y=12..43)
    c.fill_rect(5, 12, 42, 43, sl[2])
    c.vline(5, 11, 43, sl[0])
    c.vline(42, 11, 43, sl[0])
    c.hline(5, 42, 43, kr[0])
    c.hline(6, 41, 42, sl[1])

    # Helper for closed locker doors (Bay 1 left x=6..16, Bay 3 right x=31..41)
    def draw_closed_door(x1: int, x2: int, is_left: bool) -> None:
        c.stroke_rect(x1, 12, x2, 41, sl[1])
        base_col = cw[2] if is_left else sl[4]
        hi_col = cw[4] if is_left else cw[3]
        c.fill_rect(x1 + 1, 13, x2 - 1, 40, base_col)
        c.vline(x1 + 1, 13, 40, hi_col)
        # Top louver vents (3 crisp horizontal slots)
        for vy in (14, 16, 18):
            c.hline(x1 + 3, x2 - 3, vy, sl[1])
            c.hline(x1 + 3, x2 - 3, vy + 1, hi_col)
        # White name-tag holder frame
        c.fill_rect(x1 + 4, 21, x2 - 4, 22, wh[5])
        c.hline(x1 + 4, x2 - 4, 20, sl[2])
        # Recessed vertical chrome latch handle on right side of door
        hx = x2 - 2
        c.fill_rect(hx - 1, 26, hx, 29, sl[1])
        c.vline(hx, 26, 29, cw[5])
        # Bottom louver vents
        for vy in (36, 38):
            c.hline(x1 + 3, x2 - 3, vy, sl[1])

    draw_closed_door(6, 16, is_left=True)
    draw_closed_door(31, 41, is_left=False)

    # Extra shadow cast by open middle door onto left side of Bay 3 (x=34..35, y=13..42)
    c.vline(34, 13, 42, sl[1])
    c.vline(35, 14, 42, sl[2])
    # Cheerful yellow/blue team sticker on Bay 3 door (x=36..38, y=25..27)
    c.fill_rect(36, 25, 38, 27, yl[4])
    c.set(37, 26, bl[3])

    # --- BAY 2 (MIDDLE, x=18..29, y=12..41): SWUNG OPEN REVEALING SPORTS GEAR! ---
    # Deep shadowed steel interior cavity
    c.fill_rect(18, 12, 29, 41, kr[1])
    c.vline(18, 12, 41, kr[0])
    c.hline(18, 29, 12, kr[0])

    # Upper locker hat-shelf (y=17) holding a folded blue/white sweat towel & yellow tennis ball!
    c.hline(18, 28, 17, sl[3])
    c.fill_rect(19, 14, 24, 16, wh[5])
    c.hline(19, 24, 15, bl[4])
    c.set(26, 15, yl[5])  # neon yellow-green tennis ball on shelf!
    c.set(27, 16, gr[4])

    # Hanging Numbered Red Sports Jersey (x=19..25, y=19..29)
    # Coat hook at (22, 18)
    c.set(22, 18, cw[4])
    # Jersey shoulders, sleeves & torso
    c.fill_rect(19, 20, 25, 29, rd[3])
    c.hline(20, 24, 19, rd[4])
    c.vline(19, 20, 24, rd[4])  # left sleeve highlight
    c.vline(25, 20, 24, rd[2])  # right sleeve
    # White V-neck collar & crisp white number "7" on chest!
    c.set(21, 19, wh[6])
    c.set(23, 19, wh[6])
    c.set(22, 20, wh[5])
    # Pixel "7" (x=21..23, y=22..26)
    c.hline(21, 23, 22, wh[6])
    c.set(23, 23, wh[6])
    c.set(22, 24, wh[6])
    c.set(22, 25, wh[5])
    c.set(21, 26, wh[5])
    c.hline(20, 24, 29, wh[5])  # white bottom jersey hem stripe

    # Leaning Tennis Racket on right side of open bay (x=24..28, y=23..36)
    # Oval blue/silver racket head (x=24..28, y=23..29) with cross-hatched string mesh
    c.stroke_rect(25, 23, 28, 29, bl[4])
    c.set(25, 23, cw[5])
    c.set(28, 23, bl[3])
    for sy in range(24, 29):
        for sx in range(26, 28):
            c.set(sx, sy, cw[4] if (sx + sy) % 2 == 0 else kr[2])
    # Racket throat & angled white-taped grip handle down to y=36
    c.set(26, 30, sl[4])
    c.set(26, 31, sl[4])
    c.vline(25, 32, 36, wh[6])
    c.set(25, 36, kr[3])

    # Bottom shoe shelf (y=36..41) with a pair of white-and-blue/red Gym Sneakers!
    c.hline(18, 28, 36, sl[2])
    c.fill_rect(19, 37, 28, 41, kr[2])
    # Left sneaker (x=19..22, y=38..40)
    c.fill_rect(19, 38, 22, 40, wh[5])
    c.set(20, 38, wh[6])
    c.set(21, 39, rd[4])
    c.hline(19, 22, 40, cw[3])
    # Right sneaker (x=24..27, y=38..40)
    c.fill_rect(24, 38, 27, 40, wh[5])
    c.set(25, 38, wh[6])
    c.set(26, 39, rd[4])
    c.hline(24, 27, 40, cw[3])

    # --- SWUNG-OPEN MIDDLE STEEL DOOR PROJECTING IN 3/4 (x=29..33, y=10..44) ---
    # Hinged at x=29, swinging forward-right down to y=44!
    # 2px top steel thickness edge of open door (y=10..11)
    c.hline(29, 31, 10, cw[5])
    c.hline(30, 33, 11, cw[4])
    # Inner face of open door (x=29..32, y=12..43)
    for y in range(12, 44):
        c.set(29, y, sl[1])
        c.set(30, y, sl[3])
        c.set(31, y, sl[3])
        c.set(32, y, sl[2])
        c.set(33, y, cw[4])  # bright vertical outer door edge thickness!
    c.hline(30, 33, 44, sl[0])
    # Small mirror / practice schedule note taped inside open door (x=30..31, y=19..23)
    c.fill_rect(30, 19, 31, 23, wh[5])
    c.set(30, 19, rd[3])  # red magnet dot!

    c.save("jp-j09-club-locker-sports")


# ==============================================================================
# 10. jp-j09-tea-club-tatami-s (48x32, 3x2, Class B)
# 다도부 화로·다구와 붉은 모센 (다다미 위 선홍색 모센·청동 풍로·무쇠 다관·녹차 다완·대나무 차선)
# ==============================================================================
def gen_tea_club_tatami_s() -> None:
    c = Canvas(48, 32)
    st = P["straw"]
    md = P["midori"]
    rd = P["red"]
    mp = P["maple"]
    ch = P["cha"]
    ib = P["ibushi"]
    kr = P["kuro"]
    yl = P["yellow"]
    ora = P["orange"]
    fl = P["foliage"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    stn = P["stone"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 25, 45, 30, pv[0], pv[1])

    # --- WOVEN TATAMI BASE UNDERLAY WITH GREEN BROCADE HERI BORDER (x=3..44, y=9..28) ---
    for y in range(9, 29):
        for x in range(3, 45):
            if x in (3, 44):
                col = st[0]
            elif y in (9, 28):
                # Classic dark green brocade tatami heri edging
                col = md[2] if (x % 2 == 0) else md[3]
            else:
                col = st[4] if ((x + y) % 3 != 0) else st[3]
            c.set(x, y, col)
    c.hline(4, 43, 10, st[5])

    # --- BRIGHT CRIMSON FELT MOSEN RUNNER OVERLAY (x=6..41, y=11..27) ---
    for y in range(11, 27):
        for x in range(6, 42):
            if x in (6, 41) or y == 11:
                col = mp[1]
            elif y == 26:
                col = rd[4]  # crisp 1px front felt lip highlight
            else:
                col = rd[3] if (x + (y - 11) * 2 < 42) else mp[3]
                if (x * 3 + y * 5) % 11 == 0:
                    col = rd[2] if col == mp[3] else rd[3]
            c.set(x, y, col)
    c.hline(7, 40, 12, rd[4])
    # 1px thick crimson felt front edge at y=27
    c.hline(6, 41, 27, mp[0])

    # --- LEFT: GLOSSY BLACK SHIKIITA BASEBOARD + BRONZE FURO BRAZIER + IRON KETTLE ---
    # Cast shadow on crimson mosen
    c.fill_rect(9, 22, 22, 24, mp[1])
    # Black lacquer square baseboard (x=8..20, y=18..23)
    c.fill_rect(8, 18, 20, 22, kr[1])
    c.stroke_rect(8, 18, 20, 22, kr[0])
    c.hline(9, 19, 18, kr[3])
    c.hline(8, 20, 23, kr[0])

    # Bulbous antique bronze Furo wind-hearth brazier (x=9..19, y=12..20)
    c.fill_ellipse(14.0, 16.5, 5.0, 3.8, ch[3])
    c.fill_ellipse(13.3, 16.0, 3.8, 2.8, ch[4])
    c.set(11, 14, ch[6])
    c.set(12, 14, ch[5])
    # Tripod bronze legs resting on lacquer board
    for lx in (10, 14, 18):
        c.set(lx, 20, ch[2])
        c.set(lx, 21, kr[0])
    # Small arched front风口 hearth window glowing with warm charcoal & white ash (x=13..15, y=17..19)
    c.fill_rect(13, 17, 15, 19, ch[0])
    c.set(14, 18, ora[5])
    c.set(13, 19, wh[4])
    c.set(15, 19, rd[4])

    # Cast-iron Chagama tea kettle nested in top of brazier (x=10..18, y=7..14)
    c.fill_ellipse(14.0, 11.0, 4.0, 3.0, ib[2])
    c.fill_ellipse(13.5, 10.5, 2.8, 2.0, ib[3])
    c.set(12, 10, ib[5])
    # Iron ring lugs on left & right shoulders
    c.set(10, 11, ib[1])
    c.set(18, 11, ib[1])
    # Gleaming bronze kettle lid (3/4 ellipse y=7..9) + tiny knob at (14, 6)
    c.hline(12, 16, 7, yl[4])
    c.hline(11, 17, 8, ch[5])
    c.hline(12, 16, 9, ch[3])
    c.set(13, 7, yl[5])
    c.set(14, 6, yl[5])
    # Delicate wisp of white tea steam above kettle (y=3..5)
    c.set(15, 5, cw[4])
    c.set(16, 3, wh[5])

    # Long bamboo Hishaku water ladle resting diagonally on kettle/stand (x=17..23, y=10..14)
    c.fill_rect(17, 10, 18, 11, st[5])  # bamboo cup head
    c.set(18, 11, st[2])
    c.line(19, 11, 23, 14, st[4])       # slender bamboo handle

    # --- CENTER: GLAZED CERAMIC CHAWAN BOWL WITH FROTHY GREEN MATCHA (x=24..30, y=15..22) ---
    c.fill_rect(25, 21, 31, 22, mp[1])  # shadow on crimson felt
    # Dark glazed Raku stoneware tea bowl body
    c.fill_ellipse(27.0, 18.5, 3.2, 2.6, kr[1])
    c.hline(25, 29, 20, kr[2])
    c.set(25, 19, stn[3])
    # 4px tall 3/4 elliptical bowl rim & vibrant jade-green frothy matcha!
    c.fill_ellipse(27.0, 17.0, 3.0, 1.8, kr[3])
    c.fill_ellipse(27.0, 17.0, 2.2, 1.2, fl[5])
    c.set(26, 17, fl[6])
    c.set(28, 17, gr[4])

    # --- CENTER-RIGHT: STANDING BAMBOO CHASEN TEA WHISK (x=32..35, y=13..20) ---
    c.hline(33, 36, 20, mp[1])
    # Flared split-bamboo tine crown at top (y=13..16)
    c.hline(32, 35, 13, st[5])
    c.set(32, 14, st[4])
    c.set(33, 14, st[2])
    c.set(34, 14, st[5])
    c.set(35, 14, st[3])
    c.hline(32, 35, 15, st[4])
    c.hline(33, 34, 16, kr[1])  # black silk thread binding
    # Bamboo whisk handle base (y=17..19)
    c.fill_rect(33, 17, 34, 19, st[4])
    c.set(33, 18, st[5])

    # --- RIGHT: GLOSSY LACQUER NATSUME CADDY & WAGASHI SWEET ON KAISHI PAPER ---
    # Natsume tea caddy (x=37..40, y=13..18)
    c.hline(38, 41, 18, mp[1])
    c.fill_rect(37, 14, 40, 17, kr[1])
    c.hline(37, 40, 13, kr[3])  # 3/4 rounded lid top
    c.set(38, 13, kr[5])
    c.set(38, 15, yl[4])        # gold maki-e motif on black lacquer!
    c.set(39, 16, yl[3])

    # Crisp white folded Kaishi paper square (x=34..39, y=21..24) holding a pink sakura Wagashi sweet!
    c.fill_rect(34, 21, 39, 24, wh[5])
    c.hline(34, 39, 21, wh[6])
    c.hline(35, 40, 25, mp[1])
    # Pink blossom wagashi confection + tiny green leaf dot
    c.fill_rect(36, 22, 37, 23, pk[4])
    c.set(36, 22, pk[5])
    c.set(38, 22, gr[4])

    c.save("jp-j09-tea-club-tatami-s")


ITEMS = [
    ("jp-j09-kendo-armor-stand", 3, 2, "B"),
    ("jp-j09-shinai-bamboo-rack", 3, 3, "A"),
    ("jp-j09-kyudo-target-mound", 4, 3, "A"),
    ("jp-j09-kyudo-bow-rack", 3, 3, "A"),
    ("jp-j09-judo-tatami-stack", 3, 2, "B"),
    ("jp-j09-dojo-kamidana-flag", 3, 2, "A"),
    ("jp-j09-dojo-wooden-bench", 3, 2, "B"),
    ("jp-j09-table-tennis-club", 4, 2, "B"),
    ("jp-j09-club-locker-sports", 3, 3, "A"),
    ("jp-j09-tea-club-tatami-s", 3, 2, "B"),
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
        "J09 Japanese School Kendo, Kyudo, Judo, Table Tennis & Tea Ceremony Clubs - Batch j09_b04 (4x QA + 1x | fable-city.json)",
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
    gen_kendo_armor_stand()
    gen_shinai_bamboo_rack()
    gen_kyudo_target_mound()
    gen_kyudo_bow_rack()
    gen_judo_tatami_stack()
    gen_dojo_kamidana_flag()
    gen_dojo_wooden_bench()
    gen_table_tennis_club()
    gen_club_locker_sports()
    gen_tea_club_tatami_s()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
