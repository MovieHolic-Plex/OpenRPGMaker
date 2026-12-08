#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b06
(교문·등굣길·자전거 주차장·벚꽃길 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
  - 2 boulevard-scale school trees strictly 3x4 (48x64, urbanClass: tree-boulevard)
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


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash noise in [0, 999]."""
    n = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0x7FFFFFFF) % 1000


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


# ==============================================================================
# Shared 3/4 Top-Plane & Organic Foliage Helpers
# ==============================================================================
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
    # Front bevel edge
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    # Overhang eave shadow
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_running_brick_face(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    seed: int = 0,
) -> None:
    """Draws rich weathered Japanese school red-brick masonry in running bond with pale mortar."""
    br = P["brick"]
    ak = P["aka"]
    kn = P["kinari"]
    st = P["stone"]

    for y in range(y1, y2 + 1):
        row_idx = (y - y1) // 3
        is_h_mortar = ((y - y1) % 3 == 2) and (y < y2)
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y2:
                c.set(x, y, br[0])
                continue
            rel_x = (x - x1) / max(1.0, float(x2 - x1))
            if is_h_mortar:
                col = kn[2] if rel_x < 0.62 else st[2]
                if x == x1 + 1:
                    col = kn[3]
                c.set(x, y, col)
                continue

            brick_off = 2 if (row_idx % 2 == 1) else 0
            is_v_mortar = ((x - x1 + brick_off) % 4 == 0) and (x > x1 + 1) and (x < x2 - 1)
            if is_v_mortar:
                c.set(x, y, kn[1] if rel_x < 0.55 else st[1])
            else:
                b_id = hnoise((x - x1 + brick_off) // 4, row_idx, seed)
                in_top_row = ((y - y1) % 3 == 0)
                if rel_x < 0.30:
                    col = br[5] if (in_top_row and b_id > 350) else (ak[4] if b_id > 650 else br[4])
                elif rel_x < 0.72:
                    col = br[4] if (in_top_row and b_id > 380) else (br[2] if b_id < 180 else br[3])
                else:
                    col = br[3] if (in_top_row and b_id > 620) else br[2]
                c.set(x, y, col)


def _draw_organic_foliage_lobe(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: list[RGBA],
    seed: int,
) -> None:
    """
    Paints an asymmetric, jagged 2-4px pixel-clustered foliage/blossom sub-lobe
    with top-left sunlit crests and bottom-right deep bough pockets (ZERO smooth spheres).
    tones = [outline_dark, deep_crevice, dark_mid, mid_leaf, lit_leaf, bright_crest]
    """
    c_out, c_crev, c_dmid, c_mid, c_lit, c_hi = tones
    x0 = int(math.floor(cx - rx - 3))
    x1 = int(math.ceil(cx + rx + 3))
    y0 = int(math.floor(cy - ry - 3))
    y1 = int(math.ceil(cy + ry + 3))

    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            tuft_3 = 0.14 * math.sin(3.0 * ang + seed * 0.7)
            tuft_5 = 0.11 * math.cos(5.0 * ang - seed * 1.3)
            tuft_7 = 0.09 * math.sin(7.0 * ang + seed * 2.1)
            cell_j = ((hnoise(x // 2, y // 2, seed) % 100) - 50) * 0.0038
            rad_lim = 0.94 + tuft_3 + tuft_5 + tuft_7 + cell_j
            if math.hypot(dx, dy) <= rad_lim:
                mask.add((x, y))

    for (x, y) in mask:
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )

        light = -(0.62 * dx + 0.78 * dy)
        clump = ((hnoise(x // 2, (y + (x // 3)) // 2, seed + 31) % 100) - 48) * 0.0088
        micro = ((hnoise(x, y, seed + 77) % 100) - 50) * 0.0035
        val = light + clump + micro

        if is_edge:
            if dx > 0.22 or dy > 0.30:
                c.set(x, y, c_out if (dx + dy > 0.55) else c_crev)
            elif dx < -0.15 and dy < -0.15:
                c.set(x, y, c_mid if hnoise(x, y, seed + 5) > 380 else c_dmid)
            else:
                c.set(x, y, c_dmid if dy < 0.15 else c_crev)
            continue

        pocket_hole = (hnoise(x // 2, y // 2, seed + 113) < 135) and (val < 0.18)
        if pocket_hole or val < -0.34:
            col = c_crev
        elif val < -0.10:
            col = c_dmid
        elif val < 0.18:
            col = c_mid
        elif val < 0.44:
            col = c_lit
        else:
            col = c_hi
        c.set(x, y, col)


# ==============================================================================
# 1. jp-j08-school-gate-brick (64x48, 4x3, Class A)
# Classic red-brick Japanese high school main gate pillars with wrought-iron
# double gates swung wide open and engraved bronze school nameplate. Open center, NO people.
# ==============================================================================
def gen_school_gate_brick() -> None:
    c = Canvas(64, 48)
    br = P["brick"]
    st = P["stone"]
    cn = P["concrete"]
    pv = P["pavement"]
    asph = P["asphalt"]
    kr = P["kuro"]
    sl = P["steel"]
    dw = P["darkwood"]
    ch = P["cha"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]

    # --- 1. Ground Contact Shadows & Subtle Side Gate Stops (Center x=25..38 100% open walkthrough!) ---
    # Pillar & open-gate ground contact shadows (leaving center passage x=25..38 transparent for seamless map placement!)
    c.fill_rect(2, 44, 17, 46, asph[0])
    c.fill_rect(46, 44, 61, 46, asph[0])
    c.fill_rect(16, 41, 24, 43, pv[1])
    c.hline(17, 24, 43, asph[0])
    c.fill_rect(39, 41, 47, 43, pv[1])
    c.hline(39, 46, 43, asph[0])
    # Tiny iron wheel/drop-bolt catch blocks under each swung-open gate tip
    c.fill_rect(22, 41, 24, 42, sl[2])
    c.set(23, 41, sl[4])
    c.fill_rect(39, 41, 41, 42, sl[2])
    c.set(40, 41, sl[4])

    # --- 2. Wrought-Iron Double Gates Swung WIDE OPEN Inward in 3/4 Perspective ---
    # Left iron gate leaf hinged at inner face of left pillar (x=15..24, receding diagonally inward-back!)
    # Outer top arch rail slopes from (15, 17) up-inward to (23, 13), bottom rail from (15, 40) to (23, 37)
    for gx_idx, gx in enumerate(range(15, 24)):
        t = gx_idx / 8.0
        y_top = int(round(17 - 4.0 * t))
        y_mid1 = int(round(23 - 3.5 * t))
        y_mid2 = int(round(34 - 3.0 * t))
        y_bot = int(round(40 - 3.0 * t))

        # Horizontal wrought-iron rails (2px thick top/bottom, crisp 1px lock bar)
        c.set(gx, y_top, kr[4] if gx_idx < 6 else kr[3])
        c.set(gx, y_top + 1, kr[0])
        c.set(gx, y_mid1, kr[3])
        c.set(gx, y_mid2, kr[2])
        c.set(gx, y_bot - 1, kr[2])
        c.set(gx, y_bot, kr[0])

        # Vertical wrought-iron pickets + golden/iron spear finials every 2px!
        if gx in (16, 18, 20, 22, 23):
            bar_col = sl[3] if gx in (16, 20) else kr[2]
            c.vline(gx, y_top - 2, y_bot, bar_col)
            if gx != 23:
                c.vline(gx + 1, y_top + 2, y_bot - 1, kr[0])
            # Spearhead finial tip at top
            c.set(gx, y_top - 3, yl[3] if gx in (16, 20, 23) else sl[4])
            c.set(gx, y_top - 2, sl[5] if gx in (16, 20) else kr[3])
        # Ornamental iron ring motif between y_mid2 and y_bot
        if gx in (17, 21):
            c.set(gx, y_bot - 3, sl[4])
            c.set(gx, y_bot - 4, kr[3])

    # Leading edge stiles & open drop-bolt rod resting at x=23, y=36..41
    c.vline(23, 11, 41, kr[1])
    c.vline(24, 13, 40, kr[0])
    c.set(23, 25, yl[3])  # brass latch handle on open left gate leaf!
    c.set(23, 26, yl[2])

    # Right iron gate leaf hinged at inner face of right pillar (x=39..48, swung open inward-back!)
    for gx_idx, gx in enumerate(range(48, 39, -1)):
        t = gx_idx / 8.0
        y_top = int(round(17 - 4.0 * t))
        y_mid1 = int(round(23 - 3.5 * t))
        y_mid2 = int(round(34 - 3.0 * t))
        y_bot = int(round(40 - 3.0 * t))

        c.set(gx, y_top, kr[3] if gx_idx < 5 else kr[4])
        c.set(gx, y_top + 1, kr[0])
        c.set(gx, y_mid1, kr[3])
        c.set(gx, y_mid2, kr[2])
        c.set(gx, y_bot - 1, kr[2])
        c.set(gx, y_bot, kr[0])

        if gx in (47, 45, 43, 41, 40):
            bar_col = sl[3] if gx in (43, 47) else kr[2]
            c.vline(gx, y_top - 2, y_bot, bar_col)
            if gx != 40:
                c.vline(gx - 1, y_top + 2, y_bot - 1, kr[0])
            c.set(gx, y_top - 3, yl[3] if gx in (40, 43, 47) else sl[4])
            c.set(gx, y_top - 2, sl[4])
        if gx in (42, 46):
            c.set(gx, y_bot - 3, sl[4])
            c.set(gx, y_bot - 4, kr[3])

    c.vline(40, 11, 41, kr[1])
    c.vline(39, 13, 40, kr[0])
    c.set(40, 25, yl[3])  # brass latch handle on open right gate leaf!
    c.set(40, 26, yl[2])

    # Heavy iron hinge brackets bolting gate leaves into inner brick faces
    for hy in (20, 36):
        c.fill_rect(15, hy, 16, hy + 1, kr[0])
        c.set(15, hy, sl[3])
        c.fill_rect(47, hy, 48, hy + 1, kr[0])
        c.set(47, hy, sl[3])

    # --- 3. Monumental Red-Brick Gate Pillars (Left x=3..15, Right x=48..60) ---
    def draw_brick_gate_pillar(px1: int, px2: int, seed_val: int) -> None:
        # Stepped granite foundation plinth (px1-1 .. px2+1, y=39..44)
        _draw_top_plane(
            c, px1 - 1, 39, px2 + 1, 42,
            out=st[0], dk=st[3], md=st[4], lt=st[5], hi=st[6], eave=st[1],
        )
        c.fill_rect(px1 - 1, 42, px2 + 1, 44, st[3])
        c.vline(px1 - 1, 42, 44, st[0])
        c.vline(px2 + 1, 42, 44, st[0])
        c.hline(px1 - 1, px2 + 1, 44, st[0])
        c.vline(px1, 42, 43, st[5])

        # Red-brick shaft front & 3/4 depth (y=15..39)
        _draw_running_brick_face(c, px1, 15, px2, 39, seed=seed_val)
        # Mid-height decorative pale stone stringcourse band (y=29..30, classic Meiji/Showa high-school gate!)
        c.hline(px1, px2, 29, st[0])
        c.hline(px1 + 1, px2 - 1, 29, st[5])
        c.set(px2 - 1, 29, st[3])
        c.hline(px1 + 1, px2 - 1, 30, st[2])
        # Under-cap brick shadow at y=15
        c.hline(px1 + 1, px2 - 1, 15, br[1])

        # Overhanging 3/4 carved granite capstone (px1-1 .. px2+1, y=8..14 -> 5px top plane + bevel + eave)
        _draw_top_plane(
            c, px1 - 1, 8, px2 + 1, 14,
            out=cn[0], dk=cn[3], md=cn[4], lt=cn[5], hi=cn[6], eave=cn[1],
        )
        # Upper stepped stone pedestal pad under lamp (px1+2 .. px2-2, y=7..10)
        c.fill_rect(px1 + 2, 7, px2 - 2, 9, cn[5])
        c.stroke_rect(px1 + 2, 7, px2 - 2, 9, cn[1])
        c.hline(px1 + 3, px2 - 3, 8, cn[6])

        # Ornate wrought-iron & frosted warm-glass school gatepost lantern (y=1..7)
        cx_l = (px1 + px2) // 2
        # Iron pedestal collar (y=6..7)
        c.fill_rect(cx_l - 1, 6, cx_l + 1, 7, kr[1])
        c.set(cx_l - 1, 6, sl[3])
        # Warm glowing frosted glass lantern globe (x=cx_l-2..cx_l+2, y=2..5)
        c.fill_rect(cx_l - 2, 3, cx_l + 2, 5, cr[5])
        c.hline(cx_l - 1, cx_l + 1, 2, cr[6])
        c.set(cx_l - 1, 3, wh[6])
        c.set(cx_l, 3, wh[6])
        c.set(cx_l, 4, yl[5])
        c.set(cx_l + 2, 4, cr[3])
        c.set(cx_l + 2, 5, cr[2])
        # Wrought-iron lantern frame bars & pointed cap finial (y=1..2)
        c.vline(cx_l - 2, 3, 5, kr[1])
        c.vline(cx_l + 2, 3, 5, kr[0])
        c.hline(cx_l - 2, cx_l + 2, 2, kr[1])
        c.set(cx_l, 1, kr[2])

    draw_brick_gate_pillar(3, 15, seed_val=17)
    draw_brick_gate_pillar(48, 60, seed_val=43)

    # --- 4. Engraved Bronze School Nameplate (Left Pillar) & Motto/Crest Plaque (Right Pillar) ---
    # Left pillar: Tall dark-bronze vertical nameplate (x=7..11, y=17..28) with golden engraved kanji!
    c.fill_rect(7, 17, 11, 28, dw[0])
    c.fill_rect(8, 18, 10, 27, dw[2])
    c.vline(7, 17, 27, ch[4])   # sunlit bronze bevel left edge
    c.hline(7, 10, 17, ch[5])   # sunlit bronze bevel top edge
    # Golden engraved vertical kanji strokes ("県立桜丘高校")
    for ky in (19, 21, 23, 25, 26):
        c.set(9, ky, yl[4] if ky < 25 else yl[3])
    c.set(8, 20, yl[3])
    c.set(10, 22, yl[3])
    c.set(8, 24, yl[4])

    # Right pillar: Smaller patinated bronze school emblem & gatehouse intercom plate (x=52..56, y=18..26)
    c.fill_rect(52, 18, 56, 26, dw[0])
    c.fill_rect(53, 19, 55, 25, ch[2])
    c.hline(52, 55, 18, ch[4])
    c.vline(52, 18, 25, ch[3])
    # Golden school sakura-crest emblem at top + brass text line below
    c.set(54, 20, yl[5])
    c.set(53, 21, yl[4])
    c.set(55, 21, yl[3])
    c.set(54, 22, yl[4])
    c.hline(53, 55, 24, yl[3])

    c.save("jp-j08-school-gate-brick")


# ==============================================================================
# 2. jp-j08-school-gate-pillar (32x48, 2x3, Class A)
# Clean pale concrete Japanese school entrance post mounted with a vertical
# wooden school plaque, small security lamp and intercom.
# ==============================================================================
def gen_school_gate_pillar() -> None:
    c = Canvas(32, 48)
    cn = P["concrete"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]
    asph = P["asphalt"]
    sl = P["steel"]
    kr = P["kuro"]
    cd = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    cr = P["cream"]
    gr = P["green"]
    rd = P["red"]

    # --- 1. Ground Contact Shadow & Stepped Concrete Plinth (y=40..46) ---
    c.fill_rect(3, 44, 28, 46, asph[0])
    c.hline(4, 28, 46, pv[0])

    # Stepped wider concrete base plinth (x=4..27, y=39..45)
    _draw_top_plane(
        c, 4, 39, 27, 42,
        out=cn[0], dk=cn[3], md=cn[4], lt=cn[5], hi=cn[6], eave=cn[1],
    )
    c.fill_rect(4, 42, 27, 44, cn[3])
    c.vline(4, 42, 44, cn[0])
    c.vline(27, 42, 44, cn[0])
    c.hline(4, 27, 44, cn[0])
    c.vline(5, 42, 43, cn[5])
    c.hline(5, 26, 43, cn[2])

    # --- 2. Clean Pale Concrete Entrance Monolith Post (x=6..25, y=8..40) ---
    # Crisp 3/4 concrete top coping slab (y=8..15 -> 6px 3/4 top surface + bevel + overhang shadow)
    _draw_top_plane(
        c, 5, 8, 26, 15,
        out=cn[1], dk=cn[4], md=cn[5], lt=cn[6], hi=wh[5], eave=cn[2],
    )

    # Vertical pale architectural concrete shaft (x=6..25, y=16..40)
    for y in range(16, 41):
        for x in range(6, 26):
            if x == 6 or x == 25:
                c.set(x, y, cn[1] if x == 6 else cn[0])
            elif y == 40:
                c.set(x, y, cn[1])
            else:
                rel = (x - 6) / 19.0
                if x == 7:
                    col = wh[5]
                elif rel < 0.58:
                    col = cn[6] if (y < 33) else cn[5]
                elif rel < 0.85:
                    col = cn[5]
                else:
                    col = cn[4]
                c.set(x, y, col)

    # Clean architectural horizontal form-tie reveal grooves across concrete face (y=21, y=35)
    for gy in (21, 35):
        c.hline(7, 24, gy, cn[3])
        c.hline(7, 23, gy + 1, wh[5])
    # Neat form-tie dimples on right concrete face
    c.set(22, 18, cn[3])
    c.set(22, 37, cn[3])

    # --- 3. Small Outdoor Security Dome Lamp Mounted on 3/4 Top Coping (x=12..19, y=2..11) ---
    # Brushed steel mounting flange resting squarely inside 3/4 concrete top plane (y=9..11)
    c.fill_rect(12, 9, 19, 11, sl[2])
    c.hline(13, 18, 9, sl[5])
    c.set(12, 10, sl[1])
    c.set(19, 10, kr[0])
    # Weatherproof steel collar (y=7..8)
    c.fill_rect(13, 7, 18, 8, sl[3])
    c.vline(13, 7, 8, sl[1])
    c.vline(18, 7, 8, kr[1])
    c.set(14, 7, sl[5])
    # Glowing frosted cream-white security lamp globe & protective top visor cap (y=2..6)
    c.fill_rect(13, 4, 18, 6, cr[5])
    c.vline(13, 4, 6, cn[2])
    c.vline(18, 4, 6, cr[2])
    c.set(14, 4, wh[6])
    c.set(15, 4, wh[6])
    c.set(15, 5, yl[5])
    c.set(16, 5, cr[6])
    # Steel hood cap on top (y=2..3)
    c.hline(13, 18, 3, sl[2])
    c.hline(14, 17, 2, sl[4])
    c.set(14, 3, sl[5])

    # --- 4. Tall Vertical Natural Keyaki/Cedar Wooden School Plaque (x=8..15, y=17..37) ---
    # Cast shadow of thick wooden plaque onto pale concrete (right + bottom 1px)
    c.vline(15, 18, 38, cn[2])
    c.hline(9, 15, 38, cn[2])

    # Rich varnished keyaki/cedar plaque board (x=8..14, y=17..37)
    c.stroke_rect(8, 17, 14, 37, dw[1])
    for y in range(18, 37):
        for x in range(9, 14):
            grain = ((x + y * 2) % 5 == 0)
            if x == 9:
                col = cd[6] if not grain else cd[5]
            elif x <= 12:
                col = fw[4] if not grain else fw[3]
            else:
                col = fw[3] if not grain else fw[2]
            c.set(x, y, col)
    # Crisp 1px top thickness edge of wooden plaque
    c.hline(8, 14, 17, cd[5])
    c.set(8, 17, dw[2])
    c.set(14, 17, dw[1])
    # Brass mounting screw pins at top/bottom corners
    for sx, sy in ((9, 18), (13, 18), (9, 36), (13, 36)):
        c.set(sx, sy, yl[4])

    # Crisp dark sumi-ink vertical school calligraphy ("市立青葉中学校", x=10..12, y=20..34)
    ink_pixels = [
        (11, 20), (10, 21), (11, 21), (12, 21),
        (10, 23), (12, 23), (11, 24),
        (10, 26), (11, 26), (12, 26), (11, 27), (10, 28), (12, 28),
        (11, 30), (10, 31), (11, 31),
        (10, 33), (12, 33), (11, 34),
    ]
    for ix, iy in ink_pixels:
        c.set(ix, iy, dw[0])

    # --- 5. Modern Gate Security Intercom & Visitor Call Box (x=17..23, y=23..32) ---
    # Recessed brushed-aluminum intercom unit + cast shadow
    c.vline(23, 24, 32, cn[2])
    c.hline(18, 23, 32, cn[2])
    c.fill_rect(17, 23, 22, 31, sl[2])
    c.fill_rect(18, 24, 21, 30, cw[4])
    c.hline(17, 22, 23, sl[5])
    c.vline(17, 23, 31, sl[4])
    # Tiny wide-angle camera lens at top (x=19..20, y=25)
    c.set(19, 25, kr[0])
    c.set(20, 25, sl[1])
    # Speaker micro-grille slots (y=27..28)
    c.hline(18, 21, 27, sl[2])
    c.set(19, 28, sl[2])
    c.set(21, 28, sl[2])
    # Glowing green status LED & red visitor call button at bottom (y=29..30)
    c.set(18, 29, gr[4])
    c.fill_rect(20, 29, 21, 30, rd[3])
    c.set(20, 29, rd[4])

    c.save("jp-j08-school-gate-pillar")


# ==============================================================================
# 3. jp-j08-sakura-tree-school (48x64, 3x4, Class A, urbanClass: tree-boulevard)
# Lush full-bloom Japanese Somei-Yoshino sakura cherry blossom tree with
# dark-brown gnarled bark trunk and soft pastel-pink blossom canopy with falling petals.
# ==============================================================================
def gen_sakura_tree_school() -> None:
    c = Canvas(48, 64)
    pk = P["pink"]
    wh = P["white"]
    kn = P["kinari"]
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    br = P["brick"]
    sl = P["soil"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # --- 1. Stepped 2-Tier Ground Contact Shadow & Schoolyard Brick Tree Ring (y=52..62) ---
    c.shadow_oval(24.0, 57.5, 18.0, 4.3, asph[0], pv[0])

    # Neat low schoolyard brick-curb tree pit oval around trunk base (x=12..35, y=52..59)
    for y in range(52, 60):
        for x in range(12, 36):
            dx = (x - 23.5) / 11.5
            dy = (y - 55.8) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 0.64:
                # Loamy schoolyard soil + touch of spring moss inside curb
                col = sl[1] if (x + y) % 2 == 0 else sl[2]
                if y <= 55 and ((x * 3 + y) % 4 == 0):
                    col = ms[2]
                c.set(x, y, col)
            elif d2 <= 1.0:
                # 3/4 low red-brick schoolyard tree curb ring!
                is_joint = ((x + y) % 4 == 0)
                if y >= 58:
                    col = br[0] if y == 59 else (kn[1] if is_joint else br[2])
                elif y <= 54:
                    col = br[1] if d2 > 0.85 else br[3]
                else:
                    if is_joint:
                        col = kn[2] if x < 24 else st_col_fallback()
                    else:
                        col = br[4] if x < 25 else br[3]
                c.set(x, y, col)

    # --- 2. Gnarled Dark Cherry-Bark Trunk & Spreading Limbs (染井吉野, y=29..56) ---
    def draw_cherry_limb(pts: list[tuple[float, float, float]]) -> None:
        samples: list[tuple[float, float, float]] = []
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
            for s in range(steps + 1):
                t = s / steps
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

        # Pass 1: Dark cherry-bark outer silhouette
        for cx_p, cy_p, rad in samples:
            ir = int(rad + 1.5)
            for py in range(int(cy_p) - ir, int(cy_p) + ir + 1):
                for px in range(int(cx_p) - ir, int(cx_p) + ir + 1):
                    if math.hypot(px - cx_p, py - cy_p) <= rad:
                        c.set(px, py, dw[0] if px >= cx_p else dw[1])

        # Pass 2: Cylindrical cherry-bark shading & horizontal lenticel striations inside outline
        for cx_p, cy_p, rad in samples:
            inner_r = rad - 0.88
            if inner_r <= 0.2:
                continue
            ir = int(inner_r + 1.5)
            for py in range(int(cy_p) - ir, int(cy_p) + ir + 1):
                for px in range(int(cx_p) - ir, int(cx_p) + ir + 1):
                    if math.hypot(px - cx_p, py - cy_p) <= inner_r:
                        rel_x = (px - cx_p) / max(inner_r, 0.75)
                        lenticel = (py % 4 == 0) and (((px + py) % 3) != 0)
                        if py < 36:
                            col = ch[2] if rel_x < 0.0 else dw[2]
                        elif rel_x < -0.25:
                            col = kn[1] if lenticel else ch[3]
                        elif rel_x < 0.28:
                            col = ch[4] if lenticel else dw[4]
                        else:
                            col = dw[2]
                        c.set(px, py, col)

    # Sturdy slightly curved Somei-Yoshino trunk rising from tree pit & branching wide
    draw_cherry_limb([
        (23.5, 56.0, 4.4),
        (23.2, 52.0, 3.8),
        (22.6, 47.0, 3.4),
        (22.8, 41.5, 3.2),
        (23.5, 36.0, 2.9),
    ])
    # Flared surface roots gripping soil inside the brick ring
    draw_cherry_limb([(21.0, 54.5, 2.0), (17.5, 56.2, 1.2)])
    draw_cherry_limb([(26.0, 54.5, 2.0), (29.5, 56.2, 1.2)])

    # Wide spreading dark cherry boughs reaching up into the pink canopy (visible in clefts!)
    draw_cherry_limb([(22.5, 38.0, 2.3), (16.5, 32.5, 1.8), (10.5, 25.0, 1.4)])
    draw_cherry_limb([(24.2, 37.5, 2.3), (30.5, 32.0, 1.8), (36.5, 24.5, 1.4)])
    draw_cherry_limb([(23.5, 36.0, 2.1), (21.5, 27.0, 1.6), (19.0, 17.5, 1.2)])
    draw_cherry_limb([(24.0, 35.0, 1.9), (27.5, 25.5, 1.5), (29.5, 16.5, 1.2)])

    # --- 3. Multi-Lobed Somei-Yoshino Pastel-Pink Blossom Crown (11 organic lobes, y=2..38) ---
    # Somei-Yoshino palette: snow-white sunlit crests, soft pastel pink body, warm rose-mauve bough pockets
    sakura_shade = [pk[0], pk[1], pk[2], pk[3], pk[4], pk[5]]
    sakura_mid = [pk[0], pk[1], pk[2], pk[4], pk[5], wh[6]]
    sakura_sun = [pk[1], pk[2], pk[3], pk[4], pk[5], wh[6]]
    sakura_cream = [pk[1], pk[2], kn[2], pk[4], kn[5], wh[6]]

    # Lower/rear billowing blossom boughs (framing the dark trunk forks!)
    _draw_organic_foliage_lobe(c, 9.5, 30.0, 7.8, 5.6, sakura_shade, seed=103)
    _draw_organic_foliage_lobe(c, 38.0, 30.5, 7.8, 5.6, sakura_shade, seed=109)
    _draw_organic_foliage_lobe(c, 23.5, 31.0, 8.2, 5.0, sakura_shade, seed=117)

    # Wide sweeping mid-tier Somei-Yoshino blossom clouds (extending out over school path!)
    _draw_organic_foliage_lobe(c, 9.5, 20.5, 8.6, 6.2, sakura_mid, seed=127)
    _draw_organic_foliage_lobe(c, 37.5, 21.0, 8.5, 6.2, sakura_mid, seed=133)
    _draw_organic_foliage_lobe(c, 18.5, 23.0, 8.2, 5.8, sakura_sun, seed=139)
    _draw_organic_foliage_lobe(c, 29.5, 23.5, 8.0, 5.8, sakura_mid, seed=145)

    # Sunlit upper spring blossom billows & airy asymmetric crown apex (y=2..17)
    _draw_organic_foliage_lobe(c, 15.0, 11.5, 8.2, 5.8, sakura_sun, seed=151)
    _draw_organic_foliage_lobe(c, 32.0, 12.0, 8.0, 5.6, sakura_cream, seed=157)
    _draw_organic_foliage_lobe(c, 23.0, 7.5, 7.8, 5.2, sakura_sun, seed=163)
    _draw_organic_foliage_lobe(c, 23.5, 16.5, 7.5, 5.0, sakura_cream, seed=173)

    # Peek-through dark cherry twigs inside deep rose canopy clefts + tiny spring leaf buds!
    for tx, ty, tcol in [
        (16, 28, dw[1]), (17, 29, ch[2]), (30, 28, dw[1]), (31, 27, dw[0]),
        (22, 20, dw[2]), (27, 19, dw[1]),
        # Tiny tender spring green calyx/leaf-bud accents characteristic of school-entrance sakura
        (7, 25, fl[4]), (13, 16, ms[4]), (29, 14, ms[4]), (39, 25, fl[3]), (20, 28, ms[3]),
    ]:
        c.set(tx, ty, tcol)

    # Feathered 1-2px airy blossom sprays along outer silhouette edges
    outer_sprays = [
        (2, 20, pk[5]), (3, 19, wh[6]), (2, 29, pk[4]), (4, 35, pk[4]), (7, 36, pk[3]),
        (45, 21, pk[4]), (44, 20, pk[5]), (45, 30, pk[3]), (42, 35, pk[3]),
        (13, 4, wh[6]), (22, 2, wh[6]), (23, 2, pk[5]), (33, 5, pk[5]),
    ]
    for sx, sy, scol in outer_sprays:
        c.set(sx, sy, scol)

    # --- 4. Falling Sakura Petals Fluttering Mid-Air & Drifted Across Schoolyard Shadow ---
    falling_petals = [
        # Mid-air fluttering petals (hanafubuki!)
        (5, 40, wh[6]), (9, 44, pk[5]), (14, 39, pk[5]), (16, 47, wh[6]),
        (31, 41, pk[5]), (35, 46, pk[4]), (40, 39, wh[6]), (42, 45, pk[5]), (28, 49, pk[5]),
        # Drifted pastel-pink & snow-white petals resting on brick ring & ground shadow
        (7, 57, pk[5]), (9, 58, wh[6]), (11, 56, pk[4]), (14, 59, pk[5]),
        (17, 58, wh[6]), (19, 60, pk[4]), (23, 59, pk[5]), (27, 60, wh[6]),
        (30, 58, pk[5]), (33, 59, pk[4]), (36, 57, wh[6]), (39, 58, pk[5]), (41, 56, pk[4]),
    ]
    for px, py, pcol in falling_petals:
        c.set(px, py, pcol)

    c.save("jp-j08-sakura-tree-school")


def st_col_fallback() -> RGBA:
    return P["stone"][2]


# ==============================================================================
# 4. jp-j08-ginkgo-tree-school (48x64, 3x4, Class A, urbanClass: tree-boulevard)
# Tall autumn Japanese schoolyard ginkgo tree with straight grey-brown trunk
# and glowing golden-yellow fan-leaf crown.
# ==============================================================================
def gen_ginkgo_tree_school() -> None:
    c = Canvas(48, 64)
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    sw = P["straw"]
    st = P["stone"]
    cn = P["concrete"]
    sl = P["soil"]
    ch = P["cha"]
    dw = P["darkwood"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # --- 1. Stepped Ground Shadow, Concrete Schoolyard Curb & Golden Leaf Carpet (y=52..62) ---
    c.shadow_oval(24.0, 58.0, 17.5, 4.2, asph[0], pv[0])

    # Neat low concrete schoolyard tree-curb border (x=13..34, y=53..59)
    for y in range(53, 60):
        for x in range(13, 35):
            dx = (x - 23.5) / 10.8
            dy = (y - 56.2) / 3.1
            d2 = dx * dx + dy * dy
            if d2 <= 0.65:
                c.set(x, y, sl[2] if (x + y) % 2 == 0 else sl[1])
            elif d2 <= 1.0:
                col = cn[1] if y >= 58 else (cn[5] if x < 24 else cn[3])
                c.set(x, y, col)

    # Lush golden-yellow carpet of fallen fan-shaped ginkgo leaves blanketing shadow & curb!
    for y in range(54, 62):
        for x in range(7, 41):
            nx = (x - 24.0) / 16.5
            ny = (y - 58.2) / 3.6
            h = hnoise(x, y, 613)
            if (nx * nx + ny * ny) <= 0.96 and h > 360:
                if y <= 56 and 19 <= x <= 28:
                    continue
                if h > 850:
                    col = yl[5] if x < 27 else yl[4]
                elif h > 640:
                    col = yl[4] if x < 29 else yl[3]
                elif h > 470:
                    col = og[4] if (x + y) % 2 == 0 else yl[3]
                else:
                    col = sw[3] if x < 25 else yl[2]
                c.set(x, y, col)

    # --- 2. Straight Fissured Grey-Brown Schoolyard Ginkgo Trunk (銀杏, y=28..56) ---
    for y in range(28, 57):
        if y < 49:
            hw = 3.6 + (y - 28) * 0.03  # clean tall straight trunk!
        elif y < 53:
            hw = 4.3 + (y - 48) * 0.40
        else:
            hw = 5.9 + (y - 52) * 0.55
        lx = int(round(23.5 - hw))
        rx = int(round(23.5 + hw))
        for x in range(lx, rx + 1):
            if y == 56 and x in (lx + 2, 22, 26, rx - 2):
                continue
            if x == lx:
                col = st[0]
            elif x == rx:
                col = dw[0]
            else:
                rel = (x - lx) / max(1.0, float(rx - lx))
                furrow = ((x * 2 + (y // 4)) % 3 == 0)
                if y < 37:
                    col = st[1] if rel < 0.5 else st[0]
                elif rel < 0.28:
                    col = st[5] if not furrow else sl[3]
                elif rel < 0.58:
                    col = sl[4] if not furrow else st[2]
                elif rel < 0.82:
                    col = st[2] if not furrow else ch[1]
                else:
                    col = st[1]
            c.set(x, y, col)

    # Straight central leader & steep V-angled ascending schoolyard ginkgo branches
    c.line(23, 35, 13, 21, st[2])
    c.line(24, 35, 14, 21, sl[4])
    c.line(24, 35, 34, 21, st[1])
    c.line(23, 30, 23, 10, st[2])
    c.line(24, 30, 24, 10, sl[3])

    # --- 3. Tall Ascending Golden Fan-Leaf Crown (Iconic conical-fan schoolyard icho, y=1..38) ---
    ginkgo_shade = [yl[0], yl[1], og[2], yl[2], og[4], yl[4]]
    ginkgo_gold = [yl[0], og[1], yl[2], yl[3], yl[4], yl[5]]
    ginkgo_sun = [yl[1], og[2], yl[3], og[4], yl[4], yl[5]]
    ginkgo_apex = [yl[1], yl[2], yl[3], yl[4], yl[5], cr[6]]

    # Lower ascending fan boughs (x=8..39, y=26..37)
    _draw_organic_foliage_lobe(c, 12.5, 31.0, 7.6, 5.6, ginkgo_shade, seed=211)
    _draw_organic_foliage_lobe(c, 35.0, 31.0, 7.6, 5.6, ginkgo_shade, seed=219)
    _draw_organic_foliage_lobe(c, 23.5, 32.0, 7.8, 5.4, ginkgo_shade, seed=227)

    # Broadest mid-crown flaring golden fan wings (x=5..42, y=15..29)
    _draw_organic_foliage_lobe(c, 11.0, 21.5, 8.0, 6.4, ginkgo_sun, seed=233)
    _draw_organic_foliage_lobe(c, 36.5, 22.0, 8.0, 6.4, ginkgo_gold, seed=239)
    _draw_organic_foliage_lobe(c, 19.0, 23.5, 7.4, 5.8, ginkgo_sun, seed=243)
    _draw_organic_foliage_lobe(c, 28.5, 24.0, 7.4, 5.8, ginkgo_gold, seed=249)

    # Tall tapered upper-mid flame/fan plumes (x=9..38, y=7..20)
    _draw_organic_foliage_lobe(c, 15.5, 13.0, 7.2, 5.8, ginkgo_apex, seed=257)
    _draw_organic_foliage_lobe(c, 32.0, 13.5, 7.0, 5.8, ginkgo_gold, seed=263)
    _draw_organic_foliage_lobe(c, 23.5, 15.0, 7.2, 5.6, ginkgo_sun, seed=269)

    # Soaring sunlit golden spire crown at very top (y=1..12 — unmistakable tall school ginkgo!)
    _draw_organic_foliage_lobe(c, 23.5, 6.5, 6.4, 5.2, ginkgo_apex, seed=277)

    # Peek of straight grey-brown ginkgo limbs inside golden bough crevices
    for bx, by, bc in [
        (18, 28, st[2]), (19, 29, sl[3]), (28, 28, st[1]), (29, 27, st[0]),
        (22, 19, st[2]), (25, 18, st[1]),
    ]:
        c.set(bx, by, bc)

    # Crisp fan-shaped golden leaf tufts jutting upward along crown & falling golden fan-leaves
    fan_tips_and_falling = [
        # Upward fan-tuft accents on crown
        (23, 1, cr[6]), (24, 1, yl[5]), (13, 7, yl[5]), (35, 8, yl[4]),
        (4, 21, yl[5]), (43, 22, yl[3]),
        # Fluttering golden fan-leaves drifting down in autumn breeze
        (8, 41, yl[5]), (13, 46, yl[4]), (34, 42, yl[4]), (39, 47, og[4]), (17, 50, yl[5]),
    ]
    for fx, fy, fcol in fan_tips_and_falling:
        c.set(fx, fy, fcol)

    c.save("jp-j08-ginkgo-tree-school")


# ==============================================================================
# 5. jp-j08-bike-shed-students (64x48, 4x3, Class A)
# Corrugated translucent-roof Japanese school bicycle parking shed sheltering
# four neatly lined student mamachari commuter bikes with front baskets.
# ==============================================================================
def gen_bike_shed_students() -> None:
    c = Canvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    asph = P["asphalt"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    gl = P["glass"]
    tl = P["tile"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    tea = P["teal"]
    yl = P["yellow"]
    og = P["orange"]
    dw = P["darkwood"]

    # --- 1. Concrete Bicycle Parking Slab & Contact Shadow (x=2..61, y=28..46) ---
    c.fill_rect(2, 44, 62, 46, asph[0])
    c.vline(62, 31, 45, asph[0])

    # Concrete parking pad (3/4 slab y=29..43 + 2px front curb edge y=43..44)
    c.fill_rect(2, 29, 61, 42, cn[4])
    c.stroke_rect(2, 29, 61, 42, cn[1])
    c.hline(3, 60, 30, cn[5])
    # Subtle shed roof shade cast across concrete pad (y=31..40)
    c.fill_rect(5, 31, 58, 40, cn[3])
    # Expansion joints & white painted parking bay divider ticks on concrete floor
    for bx in (18, 31, 44):
        c.vline(bx, 31, 42, wh[4])
    # Slab front vertical lip (y=43..44)
    c.hline(2, 61, 42, cn[5])
    c.hline(2, 61, 43, cn[2])
    c.hline(2, 61, 44, cn[0])

    # --- 2. Rear Galvanized Steel Posts & Low Wheel-Slot Rack Bar (y=17..35) ---
    for px in (5, 31, 58):
        c.vline(px, 17, 32, sl[2])
        c.vline(px + 1, 17, 32, sl[1])
    # Continuous rear steel wheel-stopper rail & 4 wheel chock loops (y=31..34)
    c.hline(5, 59, 31, sl[4])
    c.hline(5, 59, 32, sl[1])
    for wx in (11, 24, 37, 50):
        c.vline(wx - 1, 31, 34, sl[3])
        c.vline(wx + 2, 31, 34, sl[1])

    # --- 3. Four Neatly Parked Student Mamachari Commuter Bicycles (NO riders!) ---
    # Angled cleanly in 3/4 diagonal parking orientation: front wheel & wire basket on left-front,
    # curved colored step-through frame & black saddle in middle, rear wheel & carrier rack on back-right!
    def draw_student_mamachari(
        cx_b: int,
        frame_lt: RGBA,
        frame_dk: RGBA,
        bag_col: RGBA | None,
    ) -> None:
        # Diagonal tire shadow on concrete pad
        c.hline(cx_b - 4, cx_b + 1, 41, pv[1])
        c.hline(cx_b - 1, cx_b + 4, 39, pv[1])

        # 1) Rear wheel & fender offset back-right (x=cx_b+1..cx_b+4, y=30..38)
        c.stroke_rect(cx_b + 1, 31, cx_b + 4, 37, asph[0])
        c.set(cx_b + 1, 31, cn[3])
        c.set(cx_b + 4, 31, cn[3])
        c.set(cx_b + 4, 37, cn[3])
        # Spokes & rim inside rear tire
        c.vline(cx_b + 2, 32, 36, sl[3])
        c.vline(cx_b + 3, 32, 36, sl[4])
        c.set(cx_b + 2, 34, sl[5])
        # Painted rear fender & silver rear carrier rack + red reflector (y=28..30)
        c.hline(cx_b + 1, cx_b + 4, 30, frame_dk)
        c.hline(cx_b + 1, cx_b + 4, 28, sl[5])
        c.vline(cx_b + 3, 29, 31, sl[3])
        c.set(cx_b + 4, 29, rd[4])
        # Kickstand at rear axle
        c.line(cx_b + 3, 35, cx_b + 5, 39, sl[2])

        # 2) Curved step-through mamachari frame & dark cushioned saddle (x=cx_b-2..cx_b+2, y=25..36)
        # Saddle seat (x=cx_b+1..cx_b+3, y=25..26)
        c.hline(cx_b + 1, cx_b + 3, 25, kr[2])
        c.hline(cx_b + 1, cx_b + 3, 26, kr[0])
        c.vline(cx_b + 2, 27, 29, sl[4])
        # Vivid colored seat-tube, chainstay & curved step-through downtube!
        c.vline(cx_b + 1, 29, 35, frame_lt)
        c.hline(cx_b + 1, cx_b + 2, 35, frame_dk)
        c.set(cx_b, 35, sl[4])  # crank sprocket glint
        c.line(cx_b, 35, cx_b - 2, 29, frame_lt)
        c.line(cx_b, 34, cx_b - 2, 28, frame_lt)
        c.set(cx_b - 1, 33, frame_dk)

        # 3) Front wheel, fork & fender at front-left (x=cx_b-5..cx_b-1, y=32..41)
        c.stroke_rect(cx_b - 5, 33, cx_b - 1, 40, asph[0])
        c.set(cx_b - 5, 33, cn[3])
        c.set(cx_b - 1, 33, cn[3])
        c.set(cx_b - 5, 40, cn[3])
        c.set(cx_b - 1, 40, cn[3])
        # Bright chrome wheel rim & spokes inside front tire ring!
        c.fill_rect(cx_b - 4, 34, cx_b - 2, 39, cn[2])
        c.vline(cx_b - 4, 35, 38, sl[4])
        c.vline(cx_b - 2, 35, 38, sl[4])
        c.set(cx_b - 3, 34, sl[5])
        c.set(cx_b - 3, 39, sl[4])
        c.set(cx_b - 3, 37, wh[6])  # bright front hub
        # Colored front fork & fender arch + tiny yellow dynamo lamp
        c.hline(cx_b - 4, cx_b - 2, 32, frame_lt)
        c.vline(cx_b - 2, 28, 36, frame_lt)
        c.set(cx_b - 4, 31, yl[5])

        # 4) Open Y-shaped chrome handlebars & dark grips (x=cx_b-4..cx_b, y=22..26)
        c.vline(cx_b - 2, 24, 27, sl[5])  # steering stem
        c.set(cx_b - 3, 23, sl[6])
        c.set(cx_b - 1, 23, sl[5])
        c.set(cx_b - 4, 22, kr[0])        # left rubber grip
        c.set(cx_b, 22, kr[0])            # right rubber grip

        # 5) Airy Wire-Mesh Front Basket attached in front of head-tube (x=cx_b-6..cx_b-3, y=26..30)
        if bag_col is not None:
            c.fill_rect(cx_b - 5, 26, cx_b - 4, 29, bag_col)
            c.set(cx_b - 5, 26, wh[5])
        c.hline(cx_b - 6, cx_b - 3, 26, sl[6])  # basket top wire rim
        c.hline(cx_b - 6, cx_b - 3, 30, sl[3])  # basket bottom rim
        c.vline(cx_b - 6, 26, 30, sl[4])
        c.vline(cx_b - 3, 26, 30, sl[3])
        c.set(cx_b - 5, 28, sl[5])
        c.set(cx_b - 4, 28, sl[4])

    # Bike 1: Gleaming silver mamachari with navy student bag in basket
    draw_student_mamachari(13, sl[6], sl[3], bag_col=nv[3])
    # Bike 2: Vivid sky-blue high-school commuter bike
    draw_student_mamachari(26, bl[4], bl[2], bag_col=None)
    # Bike 3: Pastel mint-teal student mamachari with crimson club bag in basket
    draw_student_mamachari(39, tea[4], tea[2], bag_col=rd[3])
    # Bike 4: Bright vermilion-red mamachari
    draw_student_mamachari(52, rd[4], rd[2], bag_col=None)

    # --- 4. Foreground Steel Shelter Columns (x=3..4 and x=59..60, y=18..43) ---
    for fx in (3, 59):
        c.vline(fx, 18, 42, sl[5])
        c.vline(fx + 1, 18, 42, sl[2])
        c.vline(fx + 2 if fx == 3 else fx - 1, 19, 42, kr[0])
        # Steel base anchor plate bolted to concrete corner
        c.fill_rect(fx - 1, 41, fx + 2, 42, sl[3])
        c.hline(fx - 1, fx + 2, 41, sl[5])
    # Tiny blue-and-white "駐輪場 (Student Bike Parking)" sign plate clipped to left front post (x=3..8, y=22..26)
    c.fill_rect(3, 22, 7, 26, bl[2])
    c.stroke_rect(3, 22, 7, 26, wh[5])
    c.hline(4, 6, 24, wh[6])

    # --- 5. Sloped 3/4 Corrugated Translucent Polycarbonate Canopy Roof (x=1..62, y=3..19) ---
    # Deep 14px 3/4 top roof plane (y=3..16) + front aluminum gutter fascia (y=17..19)
    c.hline(2, 61, 3, sl[2])   # rear high aluminum ridge trim
    c.hline(2, 61, 4, sl[5])

    for y in range(5, 17):
        # Two horizontal steel roof purlins visible dimly *through* the translucent polycarbonate at y=8 and y=13!
        is_purlin = (y in (8, 13))
        for x in range(1, 63):
            if x in (1, 62):
                c.set(x, y, sl[2] if x == 1 else sl[1])
                continue
            if x in (2, 61):
                c.set(x, y, sl[5] if x == 2 else sl[3])
                continue
            # Crisp 3px corrugated wave ridges running front-to-back (top-left sunlit polycarbonate sheen!)
            rib_phase = (x - 3) % 3
            diag_sheen = ((x + y * 2) % 19 in (0, 1, 2))
            if is_purlin:
                col = tl[4] if rib_phase == 0 else (tl[3] if rib_phase == 1 else tl[2])
            elif rib_phase == 0:
                # Corrugation crest highlight
                col = wh[6] if (diag_sheen or y <= 7) else cw[5]
            elif rib_phase == 1:
                # Translucent sky-tint polycarbonate slope
                col = gl[6] if (x + y < 44 or diag_sheen) else gl[5]
            else:
                # Corrugation valley
                col = tl[5] if x < 36 else gl[4]
            c.set(x, y, col)

    # Scalloped corrugated front drip edge + extruded aluminum rain-gutter fascia (y=17..19)
    for x in range(2, 62):
        c.set(x, 17, wh[6] if ((x - 3) % 3 == 0) else cw[4])
    c.hline(1, 62, 18, sl[5])
    c.hline(1, 62, 19, sl[1])
    c.set(1, 17, sl[2])
    c.set(62, 17, sl[1])
    # Rain downspout pipe descending neatly down right post
    c.vline(60, 19, 41, sl[4])

    c.save("jp-j08-bike-shed-students")


# ==============================================================================
# 6. jp-j08-school-clock-tower (32x64, 2x4, Class A)
# Tall cream-and-navy schoolyard commemorative clock pillar topped with a large
# round white analog clock face and twin brass chime bells.
# ==============================================================================
def gen_school_clock_tower() -> None:
    c = Canvas(32, 64)
    nv = P["navy"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    st = P["stone"]
    cn = P["concrete"]
    pv = P["pavement"]
    asph = P["asphalt"]
    sl = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    dw = P["darkwood"]

    # --- 1. Ground Contact Shadow & Stepped Granite Memorial Plinth (y=50..62) ---
    c.fill_rect(4, 60, 28, 62, asph[0])
    c.hline(5, 28, 62, pv[0])

    # Wide lower granite foundation step (x=5..26, y=54..60)
    _draw_top_plane(
        c, 5, 54, 26, 57,
        out=st[0], dk=st[3], md=st[4], lt=st[5], hi=st[6], eave=st[1],
    )
    c.fill_rect(5, 57, 26, 60, st[3])
    c.vline(5, 57, 60, st[0])
    c.vline(26, 57, 60, st[0])
    c.hline(5, 26, 60, st[0])
    c.vline(6, 57, 59, st[5])

    # Upper navy-trimmed pedestal collar (x=7..24, y=49..54)
    _draw_top_plane(
        c, 7, 49, 24, 52,
        out=nv[0], dk=nv[2], md=nv[3], lt=nv[4], hi=nv[5], eave=nv[1],
    )
    c.fill_rect(7, 52, 24, 54, nv[2])
    c.vline(7, 52, 54, nv[0])
    c.vline(24, 52, 54, nv[0])
    c.hline(8, 23, 54, nv[0])
    c.vline(8, 52, 53, nv[4])

    # --- 2. Tall Cream-and-Navy Commemorative Pillar Shaft (x=9..22, y=25..49) ---
    for y in range(25, 50):
        for x in range(9, 23):
            if x in (9, 22):
                c.set(x, y, nv[0])
            elif x in (10, 11):
                # Left sunlit navy corner pilaster
                c.set(x, y, nv[4] if x == 10 else nv[3])
            elif x in (20, 21):
                # Right shaded navy corner pilaster
                c.set(x, y, nv[2] if x == 20 else nv[1])
            else:
                # Warm cream enamel architectural center panel (x=12..19)
                if x == 12:
                    col = cr[6]
                elif x <= 16:
                    col = cr[5]
                elif x <= 18:
                    col = cr[4]
                else:
                    col = cr[3]
                c.set(x, y, col)

    # Navy horizontal decorative bandings & vertical fluted groove on cream shaft
    for by in (26, 36, 48):
        c.hline(10, 21, by, nv[1])
        if by == 36:
            c.hline(10, 21, 35, nv[3])
    # Engraved golden brass graduation gift plaque ("卒業記念", x=13..18, y=39..45)
    c.fill_rect(13, 39, 18, 45, dw[1])
    c.stroke_rect(13, 39, 18, 45, yl[3])
    c.hline(14, 17, 41, yl[5])
    c.hline(14, 17, 43, yl[4])

    # Flared 3/4 Navy Capital Cornice cradling the round clock housing (x=7..24, y=21..25)
    _draw_top_plane(
        c, 7, 21, 24, 25,
        out=nv[0], dk=nv[2], md=nv[3], lt=nv[4], hi=nv[5], eave=nv[0],
    )

    # --- 3. Large Round White Analog Clock Housing (cx=15.5, cy=14.0, r=8.2, y=5..22) ---
    cx_c, cy_c = 15.5, 14.0
    # 3/4 dark navy rear cylinder depth thickness visible at top-back & right-back (+1px offset)
    for y in range(5, 23):
        for x in range(6, 26):
            dx = (x - (cx_c + 0.6)) / 8.6
            dy = (y - (cy_c - 0.8)) / 8.4
            if dx * dx + dy * dy <= 1.0:
                c.set(x, y, nv[0] if x > 16 else nv[2])

    # Front circular navy bezel, gleaming brass inner ring, and crisp white analog clock dial!
    for y in range(5, 24):
        for x in range(6, 26):
            dx = x - cx_c
            dy = y - cy_c
            dist = math.hypot(dx, dy)
            if dist <= 8.3:
                if dist >= 7.2:
                    # Outer sculpted navy clock bezel
                    if dx + dy < -2.0:
                        col = nv[4]
                    elif dx + dy < 3.5:
                        col = nv[2]
                    else:
                        col = nv[0]
                elif dist >= 6.2:
                    # Gleaming brass inner trim ring!
                    col = yl[5] if (dx + dy < 0) else (yl[3] if dx + dy < 5 else yl[1])
                else:
                    # Crisp white porcelain clock face with subtle top-bevel inner shadow
                    if dy < -4.5:
                        col = cw[4]
                    elif dx + dy < 1.5:
                        col = wh[6]
                    else:
                        col = cw[5]
                c.set(x, y, col)

    # Crisp dark cardinal hour markers (12, 3, 6, 9) & sub-ticks on white clock dial
    c.vline(15, 9, 10, nv[0])   # 12 o'clock marker
    c.vline(16, 9, 10, nv[1])
    c.hline(20, 21, 14, nv[0])  # 3 o'clock
    c.vline(15, 18, 19, nv[0])  # 6 o'clock
    c.hline(10, 11, 14, nv[0])  # 9 o'clock
    for tx, ty in ((18, 10), (12, 10), (18, 18), (12, 18)):
        c.set(tx, ty, cw[2])

    # Unmistakable Analog Clock Hands set to 8:15 / morning homeroom bell!
    # Minute hand pointing up-right toward ~2 (from 15,14 to 19,11)
    c.line(15, 14, 19, 11, kr[0])
    # Shorter hour hand pointing down-left toward ~8 (from 15,14 to 12,16)
    c.line(15, 14, 12, 16, kr[0])
    c.set(12, 15, nv[1])
    # Brass & crimson center arbor cap pin
    c.set(15, 14, rd[3])
    c.set(16, 14, yl[4])

    # --- 4. Twin Gleaming Brass Chime Bells & Central Striker Finial on Top (y=1..6) ---
    # Central brass striker mast & hammer bar (x=15..16, y=1..5)
    c.vline(15, 1, 5, yl[5])
    c.vline(16, 2, 5, yl[2])
    c.hline(12, 19, 3, sl[4])  # horizontal striker hammer rod between the two bells!

    # Left brass dome chime bell (x=8..12, y=2..6, tilted slightly left-up!)
    bell_left = [
        (9, 2, yl[4]), (10, 2, yl[5]), (11, 2, yl[3]),
        (8, 3, yl[5]), (9, 3, wh[6]), (10, 3, yl[4]), (11, 3, yl[3]), (12, 3, og[2]),
        (8, 4, yl[4]), (9, 4, yl[5]), (10, 4, yl[3]), (11, 4, og[3]), (12, 4, yl[1]),
        (9, 5, yl[2]), (10, 5, sl[3]), (11, 5, nv[1]),
    ]
    # Right brass dome chime bell (x=19..23, y=2..6, tilted slightly right-up!)
    bell_right = [
        (20, 2, yl[4]), (21, 2, yl[5]), (22, 2, yl[3]),
        (19, 3, yl[4]), (20, 3, wh[6]), (21, 3, yl[4]), (22, 3, yl[3]), (23, 3, og[2]),
        (19, 4, yl[3]), (20, 4, yl[4]), (21, 4, yl[3]), (22, 4, og[3]), (23, 4, yl[1]),
        (20, 5, nv[1]), (21, 5, sl[3]), (22, 5, yl[1]),
    ]
    for bx, by, bc in bell_left + bell_right:
        c.set(bx, by, bc)

    c.save("jp-j08-school-clock-tower")


# ==============================================================================
# 7. jp-j08-ninomiya-statue (32x48, 2x3, Class A)
# Traditional Japanese elementary school mossy granite memorial pedestal topped
# with weathered grey stone monument sculpture of firewood-bundle-and-book scholar emblem.
# STRICTLY weathered grey stone monument only (stone/ibushi/concrete + moss), NOT a living person!
# ==============================================================================
def gen_ninomiya_statue() -> None:
    c = Canvas(32, 48)
    st = P["stone"]
    ib = P["ibushi"]
    cn = P["concrete"]
    ms = P["moss"]
    fl = P["foliage"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # --- 1. Ground Contact Shadow & Two-Tier Mossy Granite Memorial Pedestal (y=24..46) ---
    c.fill_rect(4, 44, 28, 46, asph[0])
    c.hline(5, 27, 46, pv[0])

    # Lower rough-hewn granite foundation step (x=4..27, y=39..44)
    _draw_top_plane(
        c, 4, 39, 27, 42,
        out=st[0], dk=st[3], md=st[4], lt=st[5], hi=st[6], eave=st[1],
    )
    c.fill_rect(4, 42, 27, 44, st[3])
    c.vline(4, 42, 44, st[0])
    c.vline(27, 42, 44, st[0])
    c.hline(4, 27, 44, st[0])
    c.vline(5, 42, 43, st[5])

    # Middle granite plinth base collar (x=6..25, y=36..39)
    c.fill_rect(6, 36, 25, 39, st[4])
    c.stroke_rect(6, 36, 25, 39, st[0])
    c.hline(7, 24, 37, st[5])

    # Tall vertical granite memorial pedestal die (x=8..23, y=24..36)
    # 3/4 beveled granite top platform (x=7..24, y=24..28)
    _draw_top_plane(
        c, 7, 24, 24, 28,
        out=st[0], dk=st[3], md=st[4], lt=st[5], hi=ib[6], eave=st[1],
    )
    # Vertical granite pedestal shaft (x=8..23, y=28..36)
    for y in range(28, 37):
        for x in range(8, 24):
            if x in (8, 23) or y == 36:
                c.set(x, y, st[0])
            elif x == 9:
                c.set(x, y, st[5])
            elif x <= 17:
                c.set(x, y, st[4])
            else:
                c.set(x, y, st[3] if x < 21 else st[2])

    # Recessed dark polished stone inscription tablet on pedestal front ("勤勉", x=11..20, y=29..35)
    c.fill_rect(11, 29, 20, 35, ib[1])
    c.hline(11, 20, 35, st[5])
    c.vline(20, 29, 35, st[5])
    # Chiseled pale stone inscription characters inside dark granite tablet
    for kx, ky in ((13, 31), (14, 31), (13, 33), (14, 32), (17, 31), (18, 31), (17, 33), (18, 33)):
        c.set(kx, ky, ib[5])

    # Authentic green moss & lichen patches clinging to weathered granite pedestal ledges!
    moss_patches = [
        (5, 40, ms[3]), (6, 40, ms[4]), (6, 43, ms[2]), (7, 43, ms[3]), (8, 43, fl[2]),
        (23, 40, ms[2]), (24, 40, ms[3]), (24, 43, ms[1]), (25, 43, ms[2]),
        (8, 25, ms[4]), (9, 25, ms[3]), (9, 35, ms[3]), (10, 35, ms[2]),
        (21, 28, ms[2]), (22, 28, ms[1]), (22, 29, ms[2]),
    ]
    for mx, my, mc in moss_patches:
        c.set(mx, my, mc)

    # --- 2. Monolithic Weathered Grey Stone Sculpture (100% grey stone/ibushi + moss lichen) ---
    # Integral carved stone plinth block fused onto pedestal top (x=10..21, y=23..25)
    c.fill_rect(10, 23, 21, 25, ib[3])
    c.stroke_rect(10, 23, 21, 25, st[0])
    c.hline(11, 20, 23, ib[6])
    c.hline(11, 20, 24, ib[4])

    # Solid carved stone lower block / chiseled kimono-skirt & striding stone feet fused to plinth (x=12..19, y=16..23)
    for y in range(16, 24):
        for x in range(12, 20):
            if x == 12 or x == 19:
                col = st[0]
            elif y >= 21 and x == 16:
                col = st[0]  # carved stone stride cleft between front/rear stone feet
            elif x == 13:
                col = ib[5]
            elif x <= 15:
                col = ib[4] if (y != 20) else st[2]
            elif x == 16:
                col = st[2]  # chiseled stone robe vertical fold groove
            elif x == 17:
                col = ib[4] if y >= 21 else ib[3]
            else:
                col = st[1]
            c.set(x, y, col)

    # Carved stone upper torso leaning gently right-forward while reading (x=12..18, y=10..16)
    for y in range(10, 17):
        for x in range(12, 19):
            if x == 12 or x == 18:
                col = st[0]
            elif x == 13:
                col = ib[6] if y <= 12 else ib[5]
            elif x <= 16:
                col = ib[4]
            else:
                col = ib[2]
            c.set(x, y, col)
    # Stone shoulder strap groove across chest holding the stone firewood rack
    c.line(13, 10, 16, 14, st[1])

    # Iconic Stone-Carved Firewood Bundle & Back-Frame (背負子と薪, x=8..12, y=8..18) — ALL STONE GREY!
    for y in range(8, 19):
        for x in range(8, 13):
            if (y == 8 and x in (8, 12)) or (y == 18 and x in (8, 12)):
                continue
            if x == 8 or y in (8, 18):
                col = st[0]
            elif x == 12:
                col = st[1]
            else:
                # Chiseled horizontal stone log-end striations every 2px
                if y % 2 == 0:
                    col = ib[6] if x == 9 else ib[4]
                else:
                    col = st[3] if x == 9 else st[2]
            c.set(x, y, col)
    # Tiny spot of green moss/lichen resting atop the weathered stone firewood bundle!
    c.set(9, 8, ms[3])
    c.set(10, 8, ms[4])

    # Monolithic Weather-Worn Bowed Grey Stone Head (x=13..18, y=4..9 — clear gap above book at y=12!)
    for y in range(4, 10):
        for x in range(13, 19):
            if (y == 4 and x in (13, 18)) or (y == 9 and x == 18):
                continue
            if x == 13 or x == 18 or y == 4:
                col = st[1] if (x == 13 or y == 4) else st[0]
            elif y == 5 and x in (14, 15):
                col = ib[7]  # sunlit top-left granite crown!
            elif x <= 15:
                col = ib[5]
            elif x == 16:
                col = ib[4] if y < 8 else st[3]
            else:
                col = st[2]
            c.set(x, y, col)
    # Subtle carved stone topknot bump at (13..14, 3..4) & green moss fleck on stone shoulder
    c.set(14, 3, st[1])
    c.set(15, 3, st[0])
    c.set(14, 4, ib[6])
    c.set(14, 10, ms[3])

    # Chiseled Stone Open Book held out at waist/chest level (x=18..23, y=12..15, clear 2px gap below head!)
    c.fill_rect(19, 12, 22, 13, ib[7])
    c.set(18, 13, ib[6])
    c.vline(20, 12, 13, st[3])     # chiseled book spine crease in stone
    c.hline(18, 22, 14, st[3])     # thick stone underside of carved book
    c.hline(18, 23, 15, st[0])
    c.set(23, 13, st[0])
    c.set(23, 14, st[0])
    # Stone forearm block supporting the stone book from torso (x=16..18, y=14..15)
    c.hline(16, 18, 14, ib[5])
    c.hline(16, 18, 15, st[2])

    c.save("jp-j08-ninomiya-statue")


# ==============================================================================
# 8. jp-j08-school-notice-case (48x32, 3x2, Class A)
# Roofed wooden schoolyard glass-front announcement board displaying exam
# schedule, club recruitment flyers and PTA news.
# ==============================================================================
def gen_school_notice_case() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kw = P["kawara"]
    cn = P["concrete"]
    pv = P["pavement"]
    asph = P["asphalt"]
    gl = P["glass"]
    wh = P["white"]
    yl = P["yellow"]
    pk = P["pink"]
    bl = P["blue"]
    gr = P["green"]
    rd = P["red"]
    md = P["midori"]
    sl = P["steel"]

    # --- 1. Concrete Post Footings, Timber Legs & Ground Contact Shadow (y=23..30) ---
    c.fill_rect(4, 28, 11, 30, asph[0])
    c.fill_rect(36, 28, 43, 30, asph[0])
    c.hline(11, 36, 29, pv[0])  # soft shadow cast under noticeboard cabinet!

    for lx in (6, 38):
        # Concrete footing block (x=lx-1..lx+4, y=26..29)
        c.fill_rect(lx - 1, 26, lx + 4, 28, cn[4])
        c.stroke_rect(lx - 1, 26, lx + 4, 28, cn[0])
        c.hline(lx, lx + 3, 26, cn[6])
        # Sturdy square cedar timber post rising from footing (x=lx..lx+3, y=10..26)
        c.vline(lx, 10, 26, dw[0])
        c.vline(lx + 1, 10, 26, cd[4])
        c.vline(lx + 2, 10, 26, wd[3])
        c.vline(lx + 3, 10, 26, dw[1])

    # Lower horizontal wooden brace rail under notice case (y=24)
    c.hline(9, 38, 24, dw[0])

    # --- 2. Wooden Glass-Front Announcement Cabinet (x=6..41, y=10..23) ---
    # Warm cedar/oak outer cabinet frame
    c.fill_rect(6, 10, 41, 23, wd[3])
    c.stroke_rect(6, 10, 41, 23, dw[0])
    c.hline(7, 40, 11, dw[1])      # under-eave shadow across top frame
    c.hline(7, 40, 22, cd[5])      # sunlit bottom wooden sill ledge!
    c.vline(7, 11, 22, cd[4])      # sunlit left wooden frame

    # Dark Bottle-Green Felt Pinboard Backing inside 2 Glass Compartments
    # Left compartment: x=9..22, y=12..21 | Right compartment: x=25..38, y=12..21
    c.fill_rect(9, 12, 22, 21, md[1])
    c.fill_rect(25, 12, 38, 21, md[1])
    # Inner recessed frame shadow along top & left of felt board
    c.hline(9, 22, 12, md[0])
    c.hline(25, 38, 12, md[0])
    # Central vertical wooden sliding-door mullion & silver key lock (x=23..24, y=11..22)
    c.vline(23, 11, 22, cd[4])
    c.vline(24, 11, 22, dw[1])
    c.set(23, 17, sl[6])
    c.set(24, 17, sl[3])

    # --- 3. Pinned School Announcements Inside Left & Right Compartments ---
    # Left Compartment:
    # (A) Crisp White Exam Schedule Timetable Sheet (x=10..16, y=13..20)
    c.fill_rect(10, 13, 16, 20, wh[6])
    c.hline(10, 16, 13, rd[3])  # red header stripe ("定期考査日程")
    c.set(13, 13, yl[4])        # tiny magnet pin
    for ty in (15, 17, 19):
        c.hline(11, 15, ty, sl[3])
    c.vline(13, 15, 19, sl[4])

    # (B) Pale Yellow PTA / School Newsletter Sheet (x=18..21, y=14..20)
    c.fill_rect(18, 14, 21, 20, yl[5])
    c.set(19, 14, bl[3])        # blue magnet pin
    c.hline(19, 20, 16, yl[2])
    c.hline(19, 20, 18, yl[2])

    # Right Compartment:
    # (C) Sky-Blue Brass-Band / Sports Club Recruitment Poster (x=26..30, y=13..19)
    c.fill_rect(26, 13, 30, 19, bl[5])
    c.hline(26, 30, 13, bl[3])
    c.set(28, 13, rd[4])        # red pin
    c.fill_rect(27, 15, 29, 17, wh[6])
    c.set(28, 16, yl[4])

    # (D) Pastel-Pink Cultural / Art Club Flyer (x=32..37, y=13..17)
    c.fill_rect(32, 13, 37, 17, pk[5])
    c.set(34, 13, yl[4])
    c.hline(33, 36, 15, pk[2])
    c.set(36, 16, wh[6])

    # (E) Fresh Mint-Green Gardening / Notice Memo below right (x=32..36, y=19..20)
    c.fill_rect(32, 19, 36, 20, gr[5])
    c.set(34, 19, gr[2])

    # --- 4. Crisp Diagonal Glass Pane Specular Reflections Over Flyers! ---
    # Subtle 1px diagonal glass glints proving enclosed weatherproof glass doors
    for gx, gy in ((11, 19), (12, 18), (13, 17), (14, 16), (15, 15)):
        c.set(gx, gy, wh[6])
    for gx, gy in ((27, 19), (28, 18), (29, 17), (30, 16), (31, 15)):
        c.set(gx, gy, gl[6])
    # Faint bottom glass rail track at y=21
    c.hline(9, 22, 21, sl[4])
    c.hline(25, 38, 21, sl[4])

    # --- 5. Overhanging 3/4 Pitched Dark-Slate Shingle Weather Roof (x=2..45, y=2..10) ---
    # Sloped 3/4 roof top plane (y=2..8) flaring slightly wider from ridge (x=4..43) to eave (x=2..45)!
    c.hline(4, 43, 2, kw[0])    # top ridge dark outline
    c.hline(4, 43, 3, kw[6])    # sunlit metal/tile ridge cap!
    for y in range(4, 9):
        inset = 1 if y <= 5 else 0
        rx1, rx2 = 2 + inset, 45 - inset
        for x in range(rx1, rx2 + 1):
            if x in (rx1, rx2):
                c.set(x, y, kw[0])
            else:
                # Vertical shingle/standing-seam ribs every 4px + top-left sunlight gradient
                seam = ((x - 3) % 4 == 0)
                if seam:
                    col = kw[2] if x < 28 else kw[1]
                elif y <= 5 and x < 32:
                    col = kw[5]
                elif x < 30:
                    col = kw[4]
                else:
                    col = kw[3]
                c.set(x, y, col)

    # Warm cedar wooden front fascia board & overhang drip shadow (y=9..10)
    c.hline(2, 45, 9, cd[5])
    c.set(2, 9, dw[0])
    c.set(45, 9, dw[0])
    c.hline(2, 45, 10, dw[0])

    c.save("jp-j08-school-notice-case")


# ==============================================================================
# 9. jp-j08-flagpole-triple (48x64, 3x4, Class A)
# Concrete stepped schoolyard plinth with three tall white flagpoles flying
# white-red Japanese flag, navy school emblem flag and green club banner.
# ==============================================================================
def gen_flagpole_triple() -> None:
    c = Canvas(48, 64)
    cn = P["concrete"]
    st = P["stone"]
    pv = P["pavement"]
    asph = P["asphalt"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    nv = P["navy"]
    gr = P["green"]
    fl = P["foliage"]

    # --- 1. Ground Contact Shadow & Stepped 2-Tier 3/4 Concrete Ceremonial Plinth (y=48..62) ---
    c.fill_rect(3, 60, 44, 62, asph[0])
    c.hline(4, 44, 62, pv[0])

    # Lower broad concrete step (x=4..43, y=54..60)
    _draw_top_plane(
        c, 4, 54, 43, 57,
        out=cn[0], dk=cn[3], md=cn[4], lt=cn[5], hi=cn[6], eave=cn[1],
    )
    c.fill_rect(4, 57, 43, 60, cn[3])
    c.vline(4, 57, 60, cn[0])
    c.vline(43, 57, 60, cn[0])
    c.hline(4, 43, 60, cn[0])
    c.vline(5, 57, 59, cn[5])
    c.hline(5, 42, 59, cn[2])

    # Upper raised concrete flagpole dais (x=7..38, y=48..55)
    _draw_top_plane(
        c, 7, 48, 38, 52,
        out=cn[0], dk=cn[4], md=cn[5], lt=cn[6], hi=wh[5], eave=cn[1],
    )
    c.fill_rect(7, 52, 38, 55, cn[4])
    c.vline(7, 52, 55, cn[0])
    c.vline(38, 52, 55, cn[0])
    c.hline(7, 38, 55, cn[1])
    c.vline(8, 52, 54, cn[6])
    # Commemorative bronze plate set into front center of upper dais (x=19..26, y=53..54)
    c.fill_rect(19, 53, 26, 54, st[1])
    c.hline(20, 25, 53, yl[3])

    # --- 2. Three Tall White Enameled Flagpoles with Steel Base Collars & Brass Finials ---
    # Spaced cleanly so waving flags fly freely to the right without colliding with adjacent poles:
    #   Left pole: x=9..10 (top y=7)  -> Navy School Emblem Flag (x=11..19, y=9..15)
    #   Center pole: x=21..22 (top y=2) -> Japanese Hinomaru Flag (x=23..32, y=4..10)
    #   Right pole: x=33..34 (top y=7) -> Green Club/Safety Banner (x=35..44, y=9..15)
    poles = [
        (9, 7),
        (21, 2),
        (33, 7),
    ]
    for px, top_y in poles:
        # Cast pole shadow diagonal on concrete dais top
        c.hline(px + 2, px + 4, 50, cn[3])
        # Bolted galvanized steel base socket sleeve (y=46..50)
        c.fill_rect(px - 1, 49, px + 2, 50, sl[2])
        c.hline(px - 1, px + 2, 49, sl[5])
        c.fill_rect(px, 46, px + 1, 49, sl[4])
        c.vline(px + 1, 46, 49, sl[2])

        # Gleaming white enameled cylindrical steel mast (top_y+2 .. 45)
        for y in range(top_y + 2, 46):
            c.set(px, y, wh[6])       # sunlit left cylinder edge
            c.set(px + 1, y, cw[3])   # shaded right cylinder edge
        # Halyard rope cleat & tied cord loop at waist height (y=38..41)
        c.set(px - 1, 39, sl[4])
        c.set(px - 1, 40, sl[2])
        c.vline(px + 2, top_y + 10, 39, cw[4] if px == 21 else cw[3])

        # Golden brass ball finial (擬宝珠 / 冠頭球) crowning each flagpole!
        c.fill_rect(px, top_y, px + 1, top_y + 1, yl[4])
        c.set(px, top_y, yl[5])
        c.set(px + 1, top_y + 1, yl[2])

    # --- 3. Three Billowing Schoolyard Flags Rippling in Morning Breeze ---
    # (A) Center Hero Flag: White-and-Red Japanese Flag (Hinomaru, x=23..32, y=4..10)
    for fx_idx, fx in enumerate(range(23, 33)):
        wave_dy = 0 if fx_idx in (0, 1, 5, 6, 7) else (1 if fx_idx in (2, 3, 4) else 0)
        in_fold_shade = fx_idx in (3, 4, 8)
        for dy in range(7):
            fy = 4 + dy + wave_dy
            # Outline top/bottom/fly edge softly with coolwhite shading so white cloth stands out crisply!
            if dy in (0, 6) or fx == 32:
                col = cw[3] if in_fold_shade else cw[4]
            else:
                col = cw[4] if in_fold_shade else wh[6]

            # Centered crimson sun disc (cx=27.5, cy=7.5 + wave_dy, r=2.1)
            ddx = fx - 27.5
            ddy = (4 + dy) - 7.0
            if ddx * ddx + ddy * ddy <= 3.6:
                col = rd[2] if in_fold_shade else rd[3]
                if ddx < 0 and ddy < 0:
                    col = rd[4]
            c.set(fx, fy, col)

    # (B) Left Flag: Deep Navy School Emblem Flag with Golden Fringe & Sakura Crest (校旗, x=11..19, y=9..15)
    for fx_idx, fx in enumerate(range(11, 20)):
        wave_dy = 1 if fx_idx in (2, 3, 4, 8) else 0
        in_fold_shade = fx_idx in (3, 4, 7)
        for dy in range(7):
            fy = 9 + dy + wave_dy
            if fx == 19 or dy in (0, 6):
                # Ceremonial golden braided fringe along school flag border!
                col = yl[3] if (fx + dy) % 2 == 0 else nv[1]
            else:
                col = nv[1] if in_fold_shade else (nv[3] if dy <= 2 else nv[2])
            c.set(fx, fy, col)
    # Golden school sakura/pen emblem centered on navy flag (x=14..16, y=11..14)
    for ex, ey, ecol in [
        (15, 11, yl[5]), (14, 12, yl[5]), (15, 12, wh[6]), (16, 12, yl[4]),
        (14, 13, yl[4]), (15, 13, yl[5]), (16, 13, yl[3]),
    ]:
        c.set(ex, ey, ecol)

    # (C) Right Flag: Vibrant Emerald-Green Club / Safety Banner with White Stripe & Crest (x=35..44, y=9..15)
    for fx_idx, fx in enumerate(range(35, 45)):
        wave_dy = 0 if fx_idx in (0, 1, 5, 6) else 1
        in_fold_shade = fx_idx in (2, 3, 8, 9)
        for dy in range(7):
            fy = 9 + dy + wave_dy
            if dy in (0, 6) or fx == 44:
                col = gr[1] if in_fold_shade else gr[2]
            elif dy == 3:
                # Crisp white horizontal club stripe across middle
                col = cw[4] if in_fold_shade else wh[6]
            else:
                col = gr[2] if in_fold_shade else (gr[4] if dy < 3 else gr[3])
            c.set(fx, fy, col)
    # White diamond/wing club mark near hoist of green flag
    c.set(37, 11, wh[6])
    c.set(38, 11, wh[5])
    c.set(37, 13, wh[6])

    c.save("jp-j08-flagpole-triple")


# ==============================================================================
# 10. jp-j08-flowerbed-tulip-sc (48x32, 3x2, Class B)
# Low red-brick bordered school entrance flowerbed blooming with rows of bright
# red, yellow and pink tulips and tiny white wooden plant sign.
# ==============================================================================
def gen_flowerbed_tulip_sc() -> None:
    c = Canvas(48, 32)
    br = P["brick"]
    ak = P["aka"]
    kn = P["kinari"]
    sl = P["soil"]
    ea = P["earth"]
    gr = P["green"]
    fl = P["foliage"]
    lw = P["lawn"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    dw = P["darkwood"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # --- 1. Ground Contact Shadow Around Raised Brick Planter (y=27..30) ---
    c.fill_rect(3, 28, 45, 30, asph[0])
    c.vline(45, 14, 29, pv[0])
    c.hline(4, 45, 30, pv[0])

    # --- 2. Low 3/4 Red-Brick Planter Enclosure & Dark Loamy Garden Soil (x=3..44, y=10..28) ---
    # Back brick wall coping top (x=3..44, y=10..12)
    for x in range(3, 45):
        joint = (x % 4 == 0)
        c.set(x, 10, br[0])
        c.set(x, 11, kn[2] if joint else br[4])
        c.set(x, 12, br[1])  # inner north shadow lip above soil

    # Left & Right 3/4 side brick coping rims (x=3..6 and x=41..44, y=11..22)
    for y in range(11, 23):
        joint = (y % 3 == 0)
        # Left brick rim (sunlit)
        c.set(3, y, br[0])
        c.set(4, y, kn[3] if joint else br[5])
        c.set(5, y, kn[2] if joint else br[4])
        c.set(6, y, br[1])
        # Right brick rim (slightly shaded)
        c.set(41, y, br[1])
        c.set(42, y, kn[2] if joint else br[4])
        c.set(43, y, kn[1] if joint else br[3])
        c.set(44, y, br[0])

    # Rich dark tilled school-flowerbed soil bed (x=7..40, y=13..21)
    for y in range(13, 22):
        for x in range(7, 41):
            h = hnoise(x, y, 907)
            if y == 13:
                col = sl[0]
            elif h > 740:
                col = ea[1]
            elif h > 360:
                col = sl[1]
            else:
                col = sl[0]
            c.set(x, y, col)

    # --- 3. Three Vibrant Rows of Blooming Spring Tulips (Red, Yellow, Pink!) ---
    def draw_tulip(tx: int, base_y: int, cup_cols: tuple[RGBA, RGBA, RGBA, RGBA]) -> None:
        """
        Draws one crisp 3/4 spring tulip:
          - Broad clasping emerald tulip leaves curving left & right at base
          - Upright green stem
          - Iconic 3-pronged cupped tulip blossom (3px wide x 4px tall) with top-left highlight!
        cup_cols = (dark_base, mid_body, lit_petal, tip_hi)
        """
        c_dk, c_md, c_lt, c_hi = cup_cols
        # Broad curving tulip leaves at base
        c.set(tx - 2, base_y - 2, fl[4])
        c.set(tx - 1, base_y - 1, fl[3])
        c.set(tx - 1, base_y, fl[1])
        c.set(tx + 2, base_y - 2, gr[3])
        c.set(tx + 1, base_y - 1, gr[2])
        c.set(tx + 1, base_y, fl[0])
        # Upright stem
        c.vline(tx, base_y - 3, base_y, lw[4])

        # Cupped 3-prong tulip head (y = base_y-6 .. base_y-3)
        hy = base_y - 6
        # Three distinct pointed tulip petal tips at top row (left, center, right prongs!)
        c.set(tx - 1, hy, c_hi)
        c.set(tx, hy, c_lt)
        c.set(tx + 1, hy, c_md)
        # Upper-mid cup
        c.set(tx - 1, hy + 1, c_hi)
        c.set(tx, hy + 1, c_lt)
        c.set(tx + 1, hy + 1, c_md)
        # Full rounded tulip belly
        c.set(tx - 1, hy + 2, c_lt)
        c.set(tx, hy + 2, c_md)
        c.set(tx + 1, hy + 2, c_dk)
        # Rounded sepal cup base meeting stem
        c.set(tx, hy + 3, c_dk)

    mp = P["maple"]
    tulip_red = (mp[1], rd[2], rd[3], rd[4])
    tulip_yellow = (og[2], yl[3], yl[4], yl[5])
    tulip_pink = (pk[2], pk[3], pk[5], wh[6])

    # Row 1 (Back row, base_y=14, blossoms rising cheerfully above back brick rim at y=8..11!): Red Tulips
    for rx in (10, 15, 20, 25, 30, 35, 39):
        draw_tulip(rx, 14, tulip_red)

    # Row 2 (Middle row, staggered x, base_y=17, blossoms at y=11..14): Sunny Golden-Yellow Tulips
    for yx in (12, 17, 22, 27, 32, 37):
        draw_tulip(yx, 17, tulip_yellow)

    # Row 3 (Front row, base_y=20, blossoms at y=14..17; leaving x=34..39 open for class wooden sign!): Pastel-Pink Tulips
    for px_t in (9, 14, 19, 24, 29):
        draw_tulip(px_t, 20, tulip_pink)

    # Extra lush green leaf tufts filling soil gaps naturally
    for lx, ly, lcol in [
        (8, 16, fl[3]), (11, 19, lw[3]), (16, 20, fl[4]), (21, 19, gr[3]),
        (26, 20, fl[3]), (31, 19, lw[4]), (33, 20, fl[2]),
    ]:
        c.set(lx, ly, lcol)

    # --- 4. Tiny White-Painted Wooden Class Gardening Sign ("1-2 花壇", x=34..39, y=15..21) ---
    # Wooden stake post driven into front-right soil
    c.vline(36, 18, 21, cd[4])
    c.vline(37, 18, 21, dw[1])
    # Crisp white-painted wooden signboard angled toward viewer (x=34..39, y=14..18)
    c.fill_rect(34, 14, 39, 18, wh[6])
    c.stroke_rect(34, 14, 39, 18, cw[2])
    c.hline(35, 38, 14, wh[6])
    c.vline(39, 15, 18, dw[2])  # 1px board side thickness!
    # Tiny dark lettering strokes ("1年") & red tulip doodle dot on the white sign
    c.set(35, 16, dw[1])
    c.set(36, 16, dw[1])
    c.set(38, 16, rd[3])

    # --- 5. Front Brick Coping Top & Running-Bond Front Brick Wall (y=21..28) ---
    #Drawn after front row stems so the low front brick border cleanly encloses the soil bed in 3/4!
    for x in range(3, 45):
        joint = (x % 4 == 0)
        if x in (3, 44):
            c.set(x, 21, br[0])
            c.set(x, 22, br[0])
        else:
            c.set(x, 21, kn[3] if joint else br[5])  # sunlit front brick coping top
            c.set(x, 22, kn[2] if joint else ak[5])  # front coping bevel highlight
    c.hline(3, 44, 23, br[1])  # under-coping lip crease
    _draw_running_brick_face(c, 3, 24, 44, 28, seed=61)

    c.save("jp-j08-flowerbed-tulip-sc")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-school-gate-brick", 4, 3, "A"),
    ("jp-j08-school-gate-pillar", 2, 3, "A"),
    ("jp-j08-sakura-tree-school", 3, 4, "A"),
    ("jp-j08-ginkgo-tree-school", 3, 4, "A"),
    ("jp-j08-bike-shed-students", 4, 3, "A"),
    ("jp-j08-school-clock-tower", 2, 4, "A"),
    ("jp-j08-ninomiya-statue", 2, 3, "A"),
    ("jp-j08-school-notice-case", 3, 2, "A"),
    ("jp-j08-flagpole-triple", 3, 4, "A"),
    ("jp-j08-flowerbed-tulip-sc", 3, 2, "B"),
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
        "J08 Japanese School Gate, Sakura/Ginkgo Trees, Bike Shed & Clock Tower - Batch j08_b06 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j08-", "")
        extra = " [tree-boulevard]" if name in ("jp-j08-sakura-tree-school", "jp-j08-ginkgo-tree-school") else ""
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}{extra}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_school_gate_brick()
    gen_school_gate_pillar()
    gen_sakura_tree_school()
    gen_ginkgo_tree_school()
    gen_bike_shed_students()
    gen_school_clock_tower()
    gen_ninomiya_statue()
    gen_school_notice_case()
    gen_flagpole_triple()
    gen_flowerbed_tulip_sc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
