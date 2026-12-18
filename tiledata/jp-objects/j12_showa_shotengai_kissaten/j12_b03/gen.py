#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Japanese Showa Shotengai, Dagashiya, Kissaten & Nostalgic Neighborhood — Batch j12_b03
(순다방 킷사텐(純喫茶)·레트로 커피·파르페 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned booth, siphon counter, arcade table, etc.)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides;
    flat walkable Class C diamond checkerboard rug/tile decal)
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
    Strict vertical left/right edges (no trapezoid, no isometric side face).
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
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
# 1. jp-j12-kissaten-booth-rd (64x32, 4x2, Class B) — 킷사텐 자주색 벨벳 소파와 탁자
# ==============================================================================
def gen_kissaten_booth_rd() -> None:
    """
    Warm retro Showa kissaten coffeehouse deep-burgundy tufted velvet booth seats
    flanking a polished dark-wood table with cream soda and coffee. NO people!
    """
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    mp = P["maple"]
    ak = P["aka"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    gn = P["green"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadows under left booth, central table pedestal, and right booth
    c.shadow_rect(2, 24, 19, 30, pv[0], pv[1])
    c.shadow_rect(21, 26, 42, 30, pv[0], pv[1])
    c.shadow_rect(44, 24, 61, 30, pv[0], pv[1])

    # --- 1. Flanking Deep-Burgundy Tufted Velvet Booth Sofas (Left x=2..18, Right x=45..61) ---
    # Built as authentic 3/4 wood-trimmed enclosed diner booth boxes (wide 3/4 backrest cap +
    # diamond-tufted velvet cushion 3/4 seat deck + paneled mahogany front apron — ZERO side-stick chair!)
    for side in ("L", "R"):
        if side == "L":
            bx1, bx2 = 2, 18
            px1, px2 = 2, 8    # Outer mahogany partition pillar & velvet headrest roll
            sx1, sx2 = 8, 18   # Plush tufted burgundy seat deck extending toward table
        else:
            bx1, bx2 = 45, 61
            px1, px2 = 55, 61
            sx1, sx2 = 45, 55

        # Full booth backrest 3/4 top rail & velvet roll across the entire booth depth (y=3..8, 6px deep!)
        # Outer wood trim cap on partition pillar (px1..px2, y=3..8)
        _draw_top_plane(c, px1, 3, px2, 8, dw[0], wd[2], wd[3], wd[4], cd[4], dw[1], grain=True)

        # Tufted velvet backrest cushion top roll & upper face behind seat (sx1..sx2, y=4..13)
        c.fill_rect(sx1, 4, sx2, 13, mp[0])
        # 5px 3/4 plush velvet backrest top roll (y=4..8)
        c.hline(sx1 + 1, sx2 - 1, 5, pk[3])
        c.hline(sx1 + 1, sx2 - 1, 6, rd[3])
        c.hline(sx1 + 1, sx2 - 1, 7, mp[4])
        c.hline(sx1 + 1, sx2 - 1, 8, mp[2])
        # Diamond button-tufted velvet backrest face (y=9..13)
        for ty in range(9, 14):
            for tx in range(sx1 + 1, sx2):
                col = mp[3] if ((tx + ty) % 2 == 0) else mp[2]
                c.set(tx, ty, col)
        # Deep burgundy tuft buttons with warm pink velvet highlights above/left
        for btx in range(sx1 + 2, sx2 - 1, 3):
            for bty in (10, 12):
                c.set(btx, bty, mp[0])
                c.set(btx, bty - 1, pk[2])

        # Plush Burgundy Velvet 3/4 Seat Cushion Top Plane (sx1..sx2, y=13..20 — 8px deep 3/4 seat!)
        c.fill_rect(sx1, 13, sx2, 20, mp[0])
        for sy in range(14, 19):
            for sx in range(sx1 + 1, sx2):
                is_light = (sx - sx1 + (sy - 14)) < 8
                c.set(sx, sy, rd[3] if is_light else mp[3])
        # Quilted button-tuft grid on 3/4 seat top surface
        for stx in (sx1 + 3, sx1 + 6, sx1 + 8):
            if stx < sx2 - 1:
                c.set(stx, 16, mp[1])
                c.set(stx - 1, 15, pk[3])
        # Plump rounded front cushion piping highlight (y=19) & shadow seam (y=20)
        c.hline(sx1 + 1, sx2 - 1, 19, pk[3])
        c.hline(sx1 + 1, sx2 - 1, 20, mp[1])

        # Solid Dark-Mahogany Booth Partition Front End-Panel (px1..px2, y=9..27)
        c.fill_rect(px1, 9, px2, 27, dw[0])
        c.fill_rect(px1 + 1, 9, px2 - 1, 26, dw[3])
        c.vline(px1 + 1, 9, 26, wd[3])
        # Recessed carved mahogany panel & tiny brass coat hook on outer partition post
        c.stroke_rect(px1 + 2, 11, px2 - 2, 24, dw[1])
        c.fill_rect(px1 + 3, 12, px2 - 3, 23, wd[2])
        c.set((px1 + px2) // 2, 11, yl[4])  # gleaming brass hook

        # Mahogany Booth Lower Skirt / Plinth Apron under Seat (sx1..sx2, y=21..27)
        c.fill_rect(sx1, 21, sx2, 27, dw[0])
        c.fill_rect(sx1 + 1, 21, sx2 - 1, 25, dw[2])
        c.hline(sx1 + 1, sx2 - 1, 22, wd[3])
        # Warm antique-brass toe-kick trim strip along bottom of entire booth (bx1+1..bx2-1, y=26)
        c.hline(bx1 + 1, bx2 - 1, 26, yl[2])
        c.hline(bx1 + 2, bx2 - 2, 26, yl[3])

    # --- 2. Central Polished Dark-Mahogany Kissaten Table (x=18..45, y=8..28) ---
    # Cast-iron & turned-mahogany twin pedestal base underneath (y=21..28)
    for leg_cx in (25, 38):
        c.fill_rect(leg_cx - 1, 21, leg_cx + 1, 27, kr[0])
        c.vline(leg_cx, 21, 26, sl[3])
        c.vline(leg_cx - 1, 22, 26, kr[2])
        # Splayed cast-iron claw foot with brass tips (y=27..28)
        c.hline(leg_cx - 3, leg_cx + 3, 27, kr[1])
        c.hline(leg_cx - 3, leg_cx + 3, 28, kr[0])
        c.set(leg_cx - 3, 27, yl[3])
        c.set(leg_cx + 3, 27, yl[3])
    # Central stretcher bar linking twin pedestals
    c.hline(26, 37, 25, dw[1])
    c.hline(26, 37, 26, dw[0])

    # Broad 11px-deep Orthographic 3/4 Polished Mahogany Tabletop (x=18..45, y=9..19)
    _draw_top_plane(c, 18, 9, 45, 19, dw[0], dw[3], wd[3], wd[4], cd[4], dw[1], grain=True)
    # Glossy diagonal lacquer specular sheen across tabletop + antique brass edge band (y=18)
    c.line(22, 11, 27, 16, cd[5])
    c.line(23, 11, 28, 16, wd[5])
    c.hline(19, 44, 18, yl[4])
    c.set(19, 18, yl[5])
    # Mahogany table apron skirt (x=19..44, y=20..21)
    c.fill_rect(19, 20, 44, 21, dw[0])
    c.hline(20, 43, 20, dw[3])

    # --- 3. Iconic Kissaten Drinks & Tabletop Props on the Table (NO people!) ---
    # (A) Emerald Melon Cream Soda in Tall Fluted Glass Goblet (x=22..26, y=3..15)
    # White lace paper coaster on table (x=21..27, y=14..16)
    c.hline(22, 26, 15, wh[5])
    c.hline(21, 27, 14, wh[4])
    # Glass pedestal foot & stem (y=13..15)
    c.hline(23, 25, 14, gl[5])
    c.set(24, 13, gl[6])
    # Glowing emerald-green melon soda goblet bowl (x=22..26, y=7..12)
    c.fill_rect(22, 8, 26, 12, gn[1])
    c.fill_rect(23, 8, 25, 12, gn[3])
    c.vline(23, 8, 11, gn[4])
    c.set(23, 9, gn[5])  # sparkling soda fizz bubble!
    c.set(25, 10, gn[4])
    # Scoop of vanilla ice cream floating on top (x=22..26, y=5..7)
    c.fill_rect(22, 6, 26, 7, cr[5])
    c.hline(23, 25, 5, wh[6])
    c.set(23, 6, wh[6])
    # Bright red maraschino cherry + striped red/white straw (y=3..6)
    c.set(25, 4, rd[3])
    c.set(25, 5, rd[2])
    c.line(22, 3, 23, 6, rd[4])
    c.set(22, 3, wh[6])

    # (B) Brushed-Steel Napkin Holder & Mini Menu Stand at Back-Center (x=29..33, y=7..13)
    c.fill_rect(29, 8, 33, 13, kr[1])
    c.fill_rect(30, 7, 32, 9, wh[6])   # triangular folded white paper napkins peeking out
    c.fill_rect(30, 9, 32, 12, sl[5])  # chrome dispenser body
    c.vline(30, 9, 12, sl[6])
    c.set(31, 11, rd[3])               # tiny retro red kissaten crest decal

    # (C) Hot Blend Coffee in Classic White Porcelain Cup & Saucer + Brass Spoon (x=35..41, y=10..16)
    # White porcelain saucer (x=35..41, y=14..16)
    c.hline(36, 40, 16, wh[2])
    c.hline(35, 41, 15, wh[5])
    c.hline(36, 40, 14, wh[6])
    # Cup body & rich dark-roast coffee oval top (x=36..40, y=11..14)
    c.fill_rect(36, 12, 40, 14, wh[3])
    c.fill_rect(37, 12, 39, 14, wh[6])
    c.hline(37, 39, 11, dw[1])         # dark roasted coffee surface
    c.set(36, 11, wh[6])               # porcelain rim left
    c.set(40, 11, wh[5])               # porcelain rim right
    c.set(41, 12, wh[5])               # delicate cup ear handle
    c.set(41, 13, wh[3])
    # Subtle warm steam wisp above coffee (y=8..9)
    c.set(38, 9, cr[5])
    c.set(37, 8, wh[4])
    # Tiny silver coffee spoon resting on saucer front
    c.hline(36, 38, 16, sl[5])

    c.save("jp-j12-kissaten-booth-rd")


# ==============================================================================
# 2. jp-j12-kissaten-siphon-br (64x32, 4x2, Class B) — 사이폰 커피·원두 통 바 카운터
# ==============================================================================
def gen_kissaten_siphon_br() -> None:
    """
    Unmanned nostalgic dark-mahogany kissaten counter topped with glowing glass
    vacuum siphon coffee brewers, brass grinder and amber glass bean jars. NO people!
    """
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow beneath entire 4-tile bar counter
    c.shadow_rect(2, 25, 61, 30, pv[0], pv[1])

    # --- 1. Nostalgic Coffered Dark-Mahogany Counter Body (x=2..61, y=11..28) ---
    # 8px-deep Orthographic 3/4 Polished Mahogany Bar Top (x=2..61, y=11..18)
    _draw_top_plane(c, 2, 11, 61, 18, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)
    # Warm polished bar counter inner runner / service mat line & front bullnose highlight
    c.hline(4, 59, 12, wd[5])
    c.hline(3, 60, 17, cd[5])

    # Coffered Dark-Mahogany Front Facade (x=3..60, y=19..28)
    c.fill_rect(3, 19, 60, 28, dw[0])
    c.fill_rect(4, 19, 59, 27, dw[2])
    # 4 recessed Showa Jun-kissaten architectural wood panels across the front
    panel_spans = [(6, 17), (20, 30), (33, 43), (46, 57)]
    for px1, px2 in panel_spans:
        c.stroke_rect(px1, 20, px2, 25, dw[0])
        c.fill_rect(px1 + 1, 21, px2 - 1, 24, wd[2])
        c.hline(px1 + 1, px2 - 1, 21, dw[1])
        c.hline(px1 + 1, px2 - 1, 24, wd[3])
        # Brass diamond rosette stud in center of each coffer
        mid_x = (px1 + px2) // 2
        c.set(mid_x, 22, yl[3])
        c.set(mid_x + 1, 22, yl[2])
    # Vertical fluted pilasters between panels
    for vx in (4, 18, 31, 44, 58):
        c.vline(vx, 19, 26, wd[3])
        c.vline(vx + 1, 19, 26, dw[3])

    # Gleaming Antique-Brass Bar Foot-Rail & Mounting Brackets along Counter Base (y=26..28)
    c.hline(4, 59, 27, dw[0])
    c.hline(5, 58, 26, yl[4])
    c.hline(6, 57, 26, yl[5])
    for br_x in (8, 23, 40, 55):
        c.vline(br_x, 25, 28, yl[2])
        c.set(br_x, 26, yl[5])

    # --- 2. Twin Glowing Glass Vacuum Siphon Coffee Brewers (Left x=6..25, y=1..15) ---
    # Black & brass dual-burner siphon base plate on counter top (x=6..25, y=13..15)
    c.fill_rect(6, 13, 25, 15, dw[0])
    c.hline(7, 24, 14, yl[3])
    c.hline(7, 24, 13, sl[4])

    for scx in (11, 20):
        # Brass vertical stand post behind siphon globes (scx+3, y=4..13)
        c.vline(scx + 3, 4, 13, yl[2])
        c.vline(scx + 2, 7, 8, yl[4])  # clamp collar

        # Alcohol / Halogen spirit lamp & glowing orange-gold flame at bottom (y=11..13)
        c.fill_rect(scx - 1, 12, scx + 1, 13, yl[3])
        c.set(scx, 11, yl[5])
        c.set(scx - 1, 11, or_[4])
        c.set(scx + 1, 11, or_[4])

        # Lower Glass Vacuum Bulb (glowing warm amber-orange heated water/coffee, y=7..10)
        c.fill_rect(scx - 2, 8, scx + 2, 10, ch[2])
        c.hline(scx - 1, scx + 1, 7, gl[4])
        c.fill_rect(scx - 1, 8, scx + 1, 10, or_[4])
        c.set(scx, 9, yl[5])     # radiant heated core glow
        c.set(scx - 2, 8, gl[6]) # crisp curved glass highlight

        # Glass siphon neck & black rubber gasket collar (y=6..7)
        c.hline(scx - 1, scx + 1, 7, kr[1])
        c.vline(scx, 7, 9, ch[1])  # siphon glass dip tube inside lower bulb

        # Upper Glass Infusion Hopper filled with dark brewed coffee & glass rim (y=2..6)
        c.fill_rect(scx - 2, 2, scx + 2, 6, gl[3])
        c.fill_rect(scx - 1, 3, scx + 1, 6, dw[2])  # rich dark coffee brewing in upper chamber
        c.hline(scx - 1, scx + 1, 3, ch[4])         # golden crema foam layer!
        c.vline(scx - 2, 2, 5, gl[6])               # crisp left glass wall reflection
        c.hline(scx - 2, scx + 2, 2, gl[5])         # 3/4 open glass rim
        c.hline(scx - 1, scx + 1, 1, yl[3])         # tiny brass siphon lid & finial

    # Bamboo stir paddle in a small ceramic stand beside siphons (x=25..26, y=9..14)
    c.fill_rect(25, 12, 26, 14, wh[4])
    c.line(25, 11, 26, 8, cd[5])

    # --- 3. Antique Cast-Iron & Brass Flywheel Coffee Grinder Mill (Center x=29..38, y=2..15) ---
    # Square mahogany grinder box body with 3/4 top rim & pull drawer (x=30..36, y=9..15)
    c.fill_rect(30, 9, 36, 15, dw[0])
    c.hline(31, 35, 9, cd[4])
    c.fill_rect(31, 10, 35, 14, wd[3])
    c.stroke_rect(32, 11, 34, 13, dw[1])
    c.set(33, 12, yl[5])  # tiny brass drawer knob
    # Gleaming domed brass bean hopper & crank axle on top (x=31..35, y=4..8)
    c.fill_rect(31, 6, 35, 8, yl[2])
    c.fill_rect(32, 5, 34, 7, yl[4])
    c.set(32, 5, yl[5])
    c.set(33, 3, yl[3])   # finial nut
    c.set(33, 4, kr[1])
    # Classic Crimson Cast-Iron Spoked Flywheel on Left Side (x=28..30, y=3..11)
    c.vline(29, 3, 11, rd[2])
    c.vline(28, 5, 9, rd[3])
    c.set(29, 3, rd[4])
    c.set(29, 7, yl[4])   # brass hub
    c.set(27, 7, wd[4])   # wooden crank handle knob

    # --- 4. Three Amber-Glass Roasted Coffee Bean Jars & Menu Tray (Right x=40..59, y=4..15) ---
    jar_configs = [
        (41, 45, dw[2], wd[2], cr[5]),  # French Dark Roast jar
        (47, 51, wd[2], ch[3], cr[6]),  # Mocha Blend jar
        (53, 57, ch[2], cd[3], yl[5]),  # Kilimanjaro Roast jar
    ]
    for jx1, jx2, bean_dk, bean_lt, lbl_col in jar_configs:
        # Cylindrical glass jar body (jx1..jx2, y=6..15)
        c.fill_rect(jx1, 6, jx2, 15, dw[0])
        # Roasted coffee beans packed inside amber/clear glass (y=8..14)
        for by in range(8, 15):
            for bx in range(jx1 + 1, jx2):
                c.set(bx, by, bean_lt if ((bx + by) % 2 == 0) else bean_dk)
        # Upper glass headspace & crisp left glass highlight (y=7..14)
        c.hline(jx1 + 1, jx2 - 1, 7, gl[4])
        c.vline(jx1 + 1, 7, 14, gl[5])
        # Nostalgic cream paper roast label pasted on jar front (y=10..12)
        c.fill_rect(jx1 + 2, 10, jx2 - 1, 12, lbl_col)
        c.set(jx1 + 2, 11, rd[3])
        # 3/4 Domed Copper/Brass Jar Lid Cap (y=4..6, 3px elliptical lid cap)
        c.hline(jx1, jx2, 6, yl[2])
        c.hline(jx1 + 1, jx2 - 1, 5, yl[4])
        c.set(jx1 + 2, 4, yl[5])

    # Tiny brass coffee bean scoop resting at far right of counter (x=58..59, y=13..15)
    c.set(58, 14, yl[4])
    c.set(59, 13, wd[4])

    c.save("jp-j12-kissaten-siphon-br")


# ==============================================================================
# 3. jp-j12-kissaten-food-case (48x48, 3x3, Class A) — 킷사텐 입구 밀랍 음식 모형 유리장
# ==============================================================================
def gen_kissaten_food_case() -> None:
    """
    Classic Japanese kissaten entrance illuminated glass display case showcasing
    vivid wax food replicas of Napolitan pasta, melon cream soda, pudding and parfait.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    br = P["brick"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    pk = P["pink"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    sl = P["steel"]
    pv = P["pavement"]
    kr = P["kuro"]
    ch = P["cha"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Class A 3/4 Pitched Copper-and-Mahogany Canopy Roof (x=2..45, y=2..9 — 8px deep!) ---
    _draw_top_plane(c, 2, 2, 45, 9, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)
    # Decorative Showa kissaten brass roof ridge & scalloped striped awning valance (y=8..10)
    c.hline(5, 42, 3, yl[3])
    for x in range(3, 45):
        stripe_red = ((x - 3) // 3) % 2 == 0
        c.set(x, 9, rd[3] if stripe_red else cr[5])
        if x % 3 != 1:
            c.set(x, 10, rd[2] if stripe_red else cr[4])
        else:
            c.set(x, 10, dw[0])

    # --- 2. Illuminated Glass Showcase Cabinet & 2-Tier Wax Food Shelves (x=3..44, y=10..33) ---
    c.fill_rect(3, 10, 44, 33, dw[0])
    # Dark-mahogany left/right corner pillars with brass trim
    c.fill_rect(4, 11, 5, 32, wd[3])
    c.fill_rect(42, 11, 43, 32, dw[3])
    c.vline(4, 11, 32, cd[4])

    # Warm fluorescent-lit glass interior backdrop (x=6..41, y=11..32)
    c.fill_rect(6, 11, 41, 32, gl[4])
    # Warm top ceiling fluorescent tube glow (y=11..12)
    c.hline(7, 40, 11, wh[6])
    c.hline(7, 40, 12, cr[5])
    # Subtle glass/mirror vertical panel seams at back
    for mx in (18, 30):
        c.vline(mx, 13, 31, gl[3])

    # Upper & Lower 3/4 White Lace-Lined Display Shelves (y=20..21 and y=31..32)
    for sy in (20, 31):
        c.hline(6, 41, sy, wh[5])      # white lace paper runner top
        for lx in range(7, 41, 2):
            c.set(lx, sy + 1, wh[6])   # scalloped paper lace fringe!
            c.set(lx + 1, sy + 1, gl[2])

    # === UPPER SHELF WAX FOOD REPLICAS (y=13..20) ===
    # (U1) Berry & Chocolate Sundae Parfait (x=8..13, y=13..20)
    c.hline(9, 12, 20, gl[6])          # glass goblet foot
    c.vline(10, 18, 19, gl[5])
    c.fill_rect(9, 15, 12, 18, pk[4])  # strawberry parfait layers
    c.hline(9, 12, 16, wh[6])          # whipped cream band
    c.hline(8, 13, 14, wh[6])          # wide sundae flare rim + whipped peak
    c.set(10, 13, rd[3])               # bright red strawberry crown
    c.set(12, 13, cd[4])               # tiny wafer biscuit stick!

    # (U2) Glowing Emerald Melon Cream Soda (x=16..21, y=13..20)
    c.hline(17, 20, 20, gl[6])
    c.fill_rect(17, 15, 20, 19, gn[3])
    c.vline(17, 15, 18, gn[4])
    c.hline(17, 20, 14, wh[6])         # vanilla ice cream scoop
    c.set(19, 13, rd[3])               # cherry on top
    c.set(16, 13, rd[4])               # straw tip

    # (U3) Caramel Custard Pudding a la Mode (x=24..31, y=15..20)
    c.hline(25, 30, 20, sl[5])         # silver boat dish
    c.hline(24, 31, 19, sl[6])
    c.fill_rect(26, 16, 29, 18, yl[4]) # golden custard pudding
    c.hline(26, 29, 16, ch[1])         # dark glossy caramel sauce cap!
    c.set(25, 18, wh[6])               # side cream rosette
    c.set(30, 18, gn[4])               # kiwi/melon garnish
    c.set(27, 15, rd[3])               # cherry

    # (U4) Morning Service Thick Buttered Toast & Hot Coffee (x=33..40, y=15..20)
    c.hline(33, 37, 20, wh[5])         # toast plate
    c.fill_rect(34, 17, 37, 19, cd[4]) # golden thick shokupan crust
    c.fill_rect(34, 18, 36, 19, cr[5]) # fluffy crumb + melting yellow butter dot
    c.set(35, 18, yl[5])
    c.fill_rect(38, 18, 40, 20, wh[6]) # white coffee cup beside toast
    c.set(39, 18, dw[2])

    # === LOWER SHELF WAX FOOD REPLICAS (y=23..31) ===
    # (L1) Classic Showa Napolitan Spaghetti with Floating Fork! (x=7..17, y=23..31)
    c.hline(8, 15, 30, wh[6])          # white oval pasta plate
    c.hline(9, 14, 31, cw[3])
    c.fill_rect(9, 27, 14, 29, or_[3]) # mound of tomato-ketchup spaghetti
    c.hline(10, 13, 27, rd[3])
    c.set(11, 28, or_[4])
    c.set(10, 28, gn[3])               # green bell-pepper ring fleck!
    c.set(13, 29, wh[5])               # onion slice fleck
    # Iconic wax-sample floating silver fork Twirling Orange Noodles in Mid-Air! (y=23..26)
    c.hline(12, 15, 23, sl[6])         # horizontal silver fork handle
    c.hline(10, 11, 24, sl[5])         # fork tines
    c.vline(11, 25, 27, or_[4])        # vertical suspended wax spaghetti strands!
    c.vline(12, 25, 27, rd[4])
    # Tiny white paper price card in front ("550")
    c.fill_rect(16, 29, 17, 30, wh[6])
    c.set(16, 29, rd[3])

    # (L2) Golden Kissaten Omurice with Ketchup Swirl (x=20..29, y=26..31)
    c.hline(20, 28, 30, wh[6])
    c.hline(21, 27, 31, cw[3])
    c.fill_rect(21, 27, 27, 29, yl[4]) # plump golden omelette
    c.hline(22, 26, 27, yl[5])
    c.hline(22, 25, 28, rd[3])         # bright red ketchup zigzag across omurice!
    c.set(24, 29, rd[4])
    c.fill_rect(28, 29, 29, 30, wh[6]) # price card

    # (L3) Twin Stack of Golden Hotcakes with Butter & Maple Syrup (x=32..40, y=25..31)
    c.hline(32, 39, 30, wh[6])
    c.hline(33, 38, 31, cw[3])
    c.hline(33, 38, 29, cd[3])         # bottom pancake
    c.hline(33, 38, 28, cr[5])
    c.hline(33, 38, 27, or_[3])        # top pancake golden-brown surface
    c.hline(34, 37, 26, cd[4])
    c.set(35, 26, yl[5])               # melting square pat of butter!
    c.set(36, 26, yl[4])

    # Crisp Diagonal Front Glass Pane Glint Streaks (subtle, preserving food readability)
    c.line(7, 15, 9, 13, gl[6])
    c.line(38, 25, 40, 23, gl[6])
    # Center vertical brass glass-door mullion frame
    c.vline(22, 11, 32, yl[2])

    # --- 3. Lower Showa Brick & Mahogany Plinth Base with "純喫茶" Plaque (x=2..45, y=33..44) ---
    # 2px 3/4 waist sill ledge (y=33..34)
    c.hline(2, 45, 33, dw[0])
    c.hline(3, 44, 34, cd[4])
    # Glazed Showa reddish-brown brick tile lower apron (x=3..44, y=35..43)
    c.fill_rect(3, 35, 44, 43, dw[0])
    for by in range(35, 43):
        for bx in range(4, 44):
            if (by - 35) % 3 == 2:
                c.set(bx, by, dw[1])
            else:
                off = 3 if ((by - 35) // 3) % 2 == 1 else 0
                if (bx + off) % 6 == 0:
                    c.set(bx, by, dw[1])
                else:
                    c.set(bx, by, br[3] if (by % 2 == 1) else br[2])

    # Backlit Cream & Brass Nameplate in Center of Plinth ("純 喫 茶", x=14..33, y=36..41)
    c.fill_rect(14, 36, 33, 41, dw[0])
    c.stroke_rect(15, 36, 32, 41, yl[3])
    c.fill_rect(16, 37, 31, 40, cr[6])
    # 3 crisp miniature brown kanji motifs on plaque
    for gx in (18, 23, 28):
        c.fill_rect(gx, 38, gx + 1, 39, dw[2])
        c.set(gx, 37, rd[3])

    # Heavy corner iron/wood feet (y=43..44)
    c.fill_rect(4, 43, 8, 44, dw[0])
    c.fill_rect(39, 43, 43, 44, dw[0])
    c.hline(5, 7, 43, dw[3])
    c.hline(40, 42, 43, dw[3])

    c.save("jp-j12-kissaten-food-case")


# ==============================================================================
# 4. jp-j12-kissaten-table-gm (48x32, 3x2, Class B) — 쇼와 테이블형 인베이더 찻상
# ==============================================================================
def gen_kissaten_table_gm() -> None:
    """
    Iconic 1979 Japanese kissaten cocktail-table Space Invaders arcade cabinet
    doubling as a coffee table with glowing pixel aliens under glass and ashtray.
    """
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    tl = P["teal"]
    gn = P["green"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow under tubular T-legs & wood pedestal
    c.shadow_rect(6, 25, 41, 30, pv[0], pv[1])

    # --- 1. Chrome Tubular T-Legs & Walnut Lower Arcade Cabinet Box (y=18..29) ---
    # Left & Right Chrome T-Leg Feet (x=8..12 and x=35..39, y=26..29)
    for lx in (9, 37):
        c.vline(lx, 18, 28, kr[1])
        c.vline(lx + 1, 18, 28, sl[5])
        c.hline(lx - 2, lx + 3, 28, sl[4])
        c.hline(lx - 2, lx + 3, 29, kr[0])
        c.set(lx - 2, 28, sl[6])
        c.set(lx + 3, 28, sl[2])

    # Central Walnut Woodgrain Arcade Cabinet Pedestal (x=12..35, y=18..27)
    c.fill_rect(12, 18, 35, 27, dw[0])
    c.fill_rect(13, 18, 34, 26, wd[2])
    # Woodgrain vertical side shading & louver vents
    c.vline(13, 18, 26, wd[4])
    c.vline(34, 18, 26, dw[2])
    for vy in (23, 25):
        c.hline(15, 20, vy, dw[1])

    # Iconic Red Glowing "100円" Coin-Mech Door on Lower Right Front (x=28..33, y=21..26)
    c.fill_rect(28, 21, 33, 26, kr[0])
    c.fill_rect(29, 22, 32, 25, sl[2])
    c.set(30, 23, rd[4])   # glowing red 100-yen coin reject button!
    c.set(31, 24, kr[0])   # coin return slot

    # Protruding Brushed-Steel 1P Arcade Control Panel Box at Front-Center (x=15..27, y=18..22)
    c.fill_rect(15, 18, 27, 22, kr[0])
    c.hline(16, 26, 18, sl[5])
    c.fill_rect(16, 19, 26, 21, sl[3])
    # Classic Red Ball-Top Joystick (x=18, y=17..19) + Yellow Fire Button + White 1P/2P Buttons
    c.set(18, 19, kr[1])
    c.set(18, 18, sl[6])
    c.set(18, 17, rd[3])   # red joystick ball!
    c.set(17, 17, rd[4])
    c.set(22, 19, yl[4])   # fire button
    c.set(24, 19, wh[6])   # 1P start
    c.set(25, 20, wh[4])   # 2P start

    # --- 2. Broad 14px-Deep 3/4 Tempered-Glass & Walnut Cocktail Tabletop (x=4..43, y=4..17) ---
    # Outer walnut bezel & tempered glass top plane
    _draw_top_plane(c, 4, 4, 43, 17, dw[0], wd[2], wd[3], wd[4], cd[4], dw[0], grain=True)
    # Tinted dark-glass surround bezel inside wood rim (x=6..41, y=5..15)
    c.fill_rect(6, 5, 41, 15, kr[1])
    c.stroke_rect(6, 5, 41, 15, kr[2])
    # Gleaming Chrome Corner Clamps holding the Tempered Glass (4 corners!)
    for cx1, cy1 in ((4, 4), (41, 4), (4, 14), (41, 14)):
        c.fill_rect(cx1, cy1, cx1 + 2, cy1 + 2, sl[5])
        c.set(cx1, cy1, wh[6])
        c.set(cx1 + 2, cy1 + 2, kr[1])
    # Front glass bevel glint along y=16
    c.hline(7, 40, 16, gl[5])

    # --- 3. Recessed Glowing Space Invaders CRT Monitor under Glass (x=12..35, y=6..14) ---
    c.fill_rect(12, 6, 35, 14, nv[0])  # deep space CRT phosphor background (non-black #0e1030!)
    c.stroke_rect(12, 6, 35, 14, kr[0])

    # Top Score Header & Red Mystery UFO at y=7
    c.hline(14, 16, 7, wh[5])          # 1UP score digits
    c.hline(23, 25, 7, rd[4])          # red UFO saucer!
    c.hline(30, 33, 7, wh[5])          # HI-SCORE digits

    # Formation of Glowing Pixel Space Invaders Aliens (3 colored phosphor bands!)
    # Row 1 (y=8): Magenta/Pink Squid Invaders
    for ax in (15, 19, 23, 27, 31):
        c.hline(ax, ax + 1, 8, pk[4])
    # Row 2 (y=10): Cyan/Teal Crab Invaders
    for ax in (15, 19, 23, 27, 31):
        c.hline(ax, ax + 1, 10, tl[5])
    # Row 3 (y=11): Lime-Green Octopus Invaders (partial wave — some blasted!)
    for ax in (15, 19, 27):
        c.hline(ax, ax + 1, 11, gn[4])

    # Yellow laser bolt mid-flight + 3 green defense bunkers + green laser cannon at y=12..13
    c.set(23, 9, yl[5])                # laser shot!
    c.set(23, 11, yl[4])
    for bx in (16, 23, 30):
        c.hline(bx, bx + 1, 12, gn[3]) # green bunkers
    c.hline(22, 24, 13, gn[5])         # player laser base at bottom!

    # Subtle diagonal glass surface reflection across CRT screen
    c.line(14, 13, 20, 7, gl[3])
    c.set(19, 8, gl[5])

    # --- 4. Cut-Glass Kissaten Ashtray & Stacked 100-Yen Coins on Tabletop ---
    # Heavy square cut-crystal kissaten ashtray on upper-right glass corner (x=37..40, y=6..9)
    c.fill_rect(37, 6, 40, 9, gl[3])
    c.stroke_rect(37, 6, 40, 9, gl[6])
    c.fill_rect(38, 7, 39, 8, kr[2])
    c.set(37, 6, wh[6])
    # Stacked silver 100-yen arcade coins ready for next credit on lower-left corner (x=7..9, y=11..13)
    c.fill_rect(7, 12, 8, 13, sl[4])
    c.hline(7, 8, 11, wh[6])
    c.set(9, 13, sl[5])

    c.save("jp-j12-kissaten-table-gm")


# ==============================================================================
# 5. jp-j12-kissaten-stained-g (48x48, 3x3, Class A) — 킷사텐 스테인드글라스 창문과 화분
# ==============================================================================
def gen_kissaten_stained_g() -> None:
    """
    Warm amber, emerald and ruby Art-Nouveau stained-glass kissaten window panel
    framed in dark oak with a hanging pothos ivy plant.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    br = P["brick"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gn = P["green"]
    tl = P["teal"]
    fl = P["foliage"]
    bl = P["blue"]
    cr = P["cream"]
    wh = P["white"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow beneath oak window bay plinth
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Class A 3/4 Dark-Oak Window Bay Cornice Top Plane (x=2..45, y=2..9 — 8px deep!) ---
    _draw_top_plane(c, 2, 2, 45, 9, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)
    # Carved dentil trim under oak cornice (y=9..10)
    for dx in range(4, 44, 3):
        c.set(dx, 9, cd[3])
        c.set(dx + 1, 9, wd[3])

    # --- 2. Deep Recessed Dark-Oak Window Casing & Glowing Art-Nouveau Stained Glass (x=3..44, y=10..33) ---
    c.fill_rect(3, 10, 44, 33, dw[0])
    # Outer sculpted dark-oak pilasters (x=4..6 and x=41..43)
    c.fill_rect(4, 10, 6, 33, wd[3])
    c.vline(4, 10, 33, cd[4])
    c.fill_rect(41, 10, 43, 33, dw[3])
    c.vline(41, 10, 33, wd[2])
    # 3/4 inner oak window-jamb soffit depth at top & left (x=7..40, y=10..11)
    c.hline(7, 40, 10, dw[1])
    c.hline(7, 40, 11, dw[2])
    c.vline(7, 11, 32, dw[2])

    # Lead-Came Framed Art-Nouveau Stained-Glass Panel (x=8..40, y=12..32)
    c.fill_rect(8, 12, 40, 32, kr[0])

    # Warm glowing honey-amber & antique-cream stained-glass background mosaic (x=9..39, y=13..31)
    for y in range(13, 32):
        for x in range(9, 40):
            dist = abs(x - 24) + abs(y - 21)
            if dist < 7:
                col = cr[6]
            elif dist < 13:
                col = yl[5] if ((x + y) % 3 != 0) else yl[4]
            else:
                col = or_[4] if ((x * 3 + y) % 4 != 0) else yl[3]
            c.set(x, y, col)

    # Outer Emerald & Jade Art-Nouveau Stained-Glass Border Frame + Sapphire Corner Jewels
    c.stroke_rect(9, 13, 39, 31, gn[3])
    c.stroke_rect(10, 14, 38, 30, gn[4])
    c.stroke_rect(11, 15, 37, 29, kr[0])  # lead came inner border!
    for jx, jy in ((9, 13), (38, 13), (9, 30), (38, 30)):
        c.fill_rect(jx, jy, jx + 1, jy + 1, bl[4])
        c.set(jx, jy, bl[5])

    # Lead-Came Arch Ribs & Triptych Mullions inside Stained Glass
    c.vline(17, 15, 29, kr[0])
    c.vline(31, 15, 29, kr[0])
    c.hline(11, 37, 22, kr[0])
    # Graceful leaded gothic/Art-Nouveau arch over center bay (x=17..31, y=15..19)
    c.line(17, 19, 21, 15, kr[0])
    c.line(31, 19, 27, 15, kr[0])

    # Center Art-Nouveau Ruby-Crimson & Rose Stained-Glass Camellia/Tulip Blossom (cx=24, cy=20)
    c.fill_ellipse(24.0, 20.0, 4.2, 3.6, kr[0])
    c.fill_ellipse(24.0, 20.0, 3.2, 2.7, rd[3])
    c.fill_rect(23, 18, 25, 20, rd[4])
    c.set(24, 19, pk[4])
    c.set(24, 20, yl[5])   # glowing golden stamen center!
    # Flowing Emerald Glass Stem & Twin Leaves below Blossom (y=23..28)
    c.vline(24, 23, 28, kr[0])
    c.vline(23, 24, 28, gn[4])
    c.fill_rect(19, 25, 22, 27, tl[4])
    c.stroke_rect(19, 25, 22, 27, kr[0])
    c.set(20, 26, gn[5])
    c.fill_rect(26, 25, 29, 27, tl[4])
    c.stroke_rect(26, 25, 29, 27, kr[0])
    c.set(27, 26, gn[5])

    # Left & Right Side Lancet Ruby Bud Diamonds (x=14, x=34, y=19..21)
    for bud_x in (14, 34):
        c.fill_rect(bud_x - 1, 19, bud_x + 1, 21, rd[3])
        c.set(bud_x, 18, kr[0])
        c.set(bud_x, 22, kr[0])
        c.set(bud_x, 20, pk[4])

    # --- 3. Hanging Terracotta Basket & Cascading Pothos Ivy Plant (Upper-Right x=30..42, y=9..27) ---
    # Brass ceiling hook & twin suspension chains from upper oak cornice (x=35, y=9..13)
    c.set(35, 9, yl[4])
    c.line(35, 10, 33, 13, yl[3])
    c.line(35, 10, 37, 13, yl[2])
    # Warm glazed terracotta hanging pot (x=32..38, y=13..17)
    c.fill_rect(32, 13, 38, 17, br[1])
    c.hline(32, 38, 13, br[5])
    c.fill_rect(33, 14, 37, 16, br[4])
    c.set(33, 14, br[6])

    # Lush multi-layered heart-leaf pothos ivy clusters & trailing vines (NO lollipop circle!)
    leaf_clusters = [
        (31, 12, 3, 2, fl[4], fl[5]),
        (34, 11, 4, 2, fl[3], fl[5]),
        (37, 12, 3, 2, fl[2], fl[4]),
        (30, 15, 3, 3, fl[3], fl[5]),
        (38, 15, 4, 3, fl[2], fl[4]),
        (31, 18, 2, 4, fl[3], fl[5]),
        (35, 17, 3, 4, fl[2], fl[4]),
        (39, 18, 3, 5, fl[1], fl[3]),
        (34, 21, 2, 4, fl[3], fl[5]),
        (38, 23, 2, 4, fl[2], fl[4]),
    ]
    for lx, ly, lw, lh, dk_g, lt_g in leaf_clusters:
        c.fill_rect(lx, ly, lx + lw - 1, ly + lh - 1, dk_g)
        c.set(lx, ly, lt_g)
        if lw >= 3:
            c.set(lx + 1, ly, fl[6] if lt_g == fl[5] else lt_g)
    # Delicate trailing vine tips
    c.set(31, 23, fl[4])
    c.set(35, 25, fl[5])
    c.set(39, 27, fl[3])

    # --- 4. Projecting 3/4 Dark-Oak Windowsill Ledge, Small Flower Pot & Wainscot Base (y=33..44) ---
    # 5px-deep 3/4 Oak Windowsill Ledge (x=2..45, y=33..37)
    _draw_top_plane(c, 2, 33, 45, 37, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)

    # Charming white porcelain pot of blooming red kissaten geraniums on left sill (x=9..15, y=28..35)
    c.fill_rect(10, 32, 14, 35, wh[2])
    c.fill_rect(11, 32, 13, 34, wh[5])
    c.hline(10, 14, 32, wh[6])
    # Foliage & bright red geranium blooms
    c.fill_rect(9, 30, 15, 31, fl[3])
    c.set(10, 30, fl[5])
    c.set(13, 30, fl[4])
    c.set(10, 29, rd[4])
    c.set(11, 28, rd[3])
    c.set(13, 29, rd[4])
    c.set(14, 29, pk[4])

    # Paneled Dark-Oak Lower Wainscoting & Plinth (x=3..44, y=38..44)
    c.fill_rect(3, 38, 44, 44, dw[0])
    c.fill_rect(4, 38, 43, 43, dw[2])
    for wx1, wx2 in ((6, 17), (19, 28), (30, 41)):
        c.stroke_rect(wx1, 39, wx2, 42, dw[1])
        c.fill_rect(wx1 + 1, 40, wx2 - 1, 41, wd[2])
    c.hline(4, 43, 43, dw[1])

    c.save("jp-j12-kissaten-stained-g")


# ==============================================================================
# 6. jp-j12-kissaten-lamp-sign (32x48, 2x3, Class A) — 킷사텐 입구 조명 간판(COFFEE)
# ==============================================================================
def gen_kissaten_lamp_sign() -> None:
    """
    Warm glowing vintage cream-and-brown freestanding Japanese kissaten sidewalk
    light-box sign reading 'COFFEE' with steaming cup icon.
    """
    c = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow beneath heavy cast-iron sidewalk base
    c.shadow_rect(2, 41, 29, 46, pv[0], pv[1])

    # --- 1. Class A 3/4 Bronze-Brown Metal Lightbox Hood Cap (x=2..29, y=3..9 — 7px deep!) ---
    _draw_top_plane(c, 2, 3, 29, 9, dw[0], dw[3], wd[3], ch[4], cd[4], dw[0])
    # Rounded decorative retro lamp crown finial bar on top of hood (x=9..22, y=2..4)
    c.fill_rect(9, 2, 22, 4, dw[0])
    c.hline(10, 21, 3, yl[4])
    c.hline(11, 20, 4, cd[4])

    # --- 2. Warm Glowing Vintage Cream-and-Brown Lightbox Body (x=2..29, y=10..36) ---
    c.fill_rect(2, 10, 29, 36, dw[0])
    # Warm bronze metal outer bezel + radiant golden-amber inner glow halo
    c.stroke_rect(3, 10, 28, 35, wd[2])
    c.fill_rect(3, 10, 28, 35, cr[5])
    c.fill_rect(4, 11, 27, 34, cr[6])
    # Bright central fluorescent backlight hot-spot
    c.fill_rect(6, 13, 25, 31, wh[6])
    c.hline(4, 27, 11, yl[5])

    # Top Corner Retro Art-Deco Brown Flourishes
    for cx, dx in ((4, 1), (27, -1)):
        c.set(cx, 11, ch[3])
        c.set(cx + dx, 11, ch[3])
        c.set(cx, 12, ch[3])

    # --- Steaming Coffee Cup Icon in Upper Lightbox (x=10..21, y=12..21) ---
    # Two delicate rising warm orange-brown steam wisps (y=12..14)
    c.set(14, 14, or_[4])
    c.set(13, 13, or_[3])
    c.set(14, 12, or_[4])
    c.set(17, 14, or_[4])
    c.set(18, 13, or_[3])
    c.set(17, 12, or_[4])
    # Rich espresso-brown coffee cup silhouette & saucer (y=15..20)
    c.fill_rect(12, 15, 18, 18, dw[2])
    c.hline(13, 17, 15, ch[3])       # warm coffee rim accent
    c.hline(13, 17, 19, dw[2])       # tapered cup base
    c.set(19, 16, dw[2])             # cup handle ear
    c.set(20, 16, dw[2])
    c.set(20, 17, dw[2])
    c.set(19, 17, cr[6])             # handle hole!
    c.set(19, 18, dw[2])
    c.hline(10, 20, 20, rd[2])       # crimson-brown saucer underline

    # Crisp double retro pin-stripe divider across middle (y=22)
    c.hline(5, 26, 22, or_[4])

    # --- Crystal-Clear Pixel Typography: "C O F F E E" (x=4..26, y=24..29, 3x6 per glyph!) ---
    ink = dw[1]  # deep roasted espresso brown (#22141c, zero pure black!)
    # 'C' (x=4..6)
    c.hline(4, 6, 24, ink)
    c.vline(4, 24, 29, ink)
    c.hline(4, 6, 29, ink)
    # 'O' (x=8..10)
    c.stroke_rect(8, 24, 10, 29, ink)
    # 'F' (x=12..14)
    c.vline(12, 24, 29, ink)
    c.hline(12, 14, 24, ink)
    c.hline(12, 13, 26, ink)
    # 'F' (x=16..18)
    c.vline(16, 24, 29, ink)
    c.hline(16, 18, 24, ink)
    c.hline(16, 17, 26, ink)
    # 'E' (x=20..22)
    c.vline(20, 24, 29, ink)
    c.hline(20, 22, 24, ink)
    c.hline(20, 21, 26, ink)
    c.hline(20, 22, 29, ink)
    # 'E' (x=24..26)
    c.vline(24, 24, 29, ink)
    c.hline(24, 26, 24, ink)
    c.hline(24, 25, 26, ink)
    c.hline(24, 26, 29, ink)

    # Lower Crimson Sub-Banner Strip inside Lightbox ("純喫茶", x=4..27, y=31..34)
    c.fill_rect(4, 31, 27, 34, rd[2])
    c.hline(4, 27, 31, rd[3])
    for gx in (9, 15, 21):
        c.hline(gx, gx + 1, 32, cr[6])
        c.set(gx + 1, 33, cr[5])

    # --- 3. Sturdy Steel Neck & Weighted 3/4 Cast-Iron Rolling Base (y=36..45) ---
    # Twin dark-steel support struts (x=7..10 and x=21..24, y=36..38)
    c.fill_rect(7, 36, 10, 38, kr[0])
    c.vline(8, 36, 38, sl[3])
    c.fill_rect(21, 36, 24, 38, kr[0])
    c.vline(22, 36, 38, sl[3])

    # Weighted 3/4 Dark-Brown Steel Base Platform (x=3..28, y=38..43 — 4px top deck + front curb!)
    _draw_top_plane(c, 3, 38, 28, 42, dw[0], dw[2], wd[2], wd[3], cd[3], dw[0])
    c.fill_rect(3, 42, 28, 43, dw[0])
    c.hline(4, 27, 42, dw[3])
    # Small heavy rubber/caster feet under front corners (y=44..45)
    c.fill_rect(5, 44, 7, 45, kr[0])
    c.set(5, 44, sl[3])
    c.fill_rect(24, 44, 26, 45, kr[0])
    c.set(24, 44, sl[3])

    c.save("jp-j12-kissaten-lamp-sign")


# ==============================================================================
# 7. jp-j12-kissaten-cup-shelf (48x48, 3x3, Class A) — 마스터의 도자기 커피잔 장식장
# ==============================================================================
def gen_kissaten_cup_shelf() -> None:
    """
    Dark-wood wall cabinet behind a kissaten master's counter neatly displaying
    mismatched porcelain floral teacups, saucers and vintage coffee tins.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ch = P["cha"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    mp = P["maple"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Class A 3/4 Dark-Mahogany Cabinet Crown Top Plane (x=3..44, y=2..9 — 8px deep!) ---
    _draw_top_plane(c, 3, 2, 44, 9, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)

    # --- 2. Master's Pigeonhole Cup-Board Upper Hutch (x=4..43, y=10..34) ---
    c.fill_rect(4, 10, 43, 34, dw[0])
    # Outer vertical mahogany side stiles (x=4..5 and x=42..43)
    c.vline(4, 10, 34, dw[0])
    c.vline(5, 10, 34, wd[3])
    c.vline(42, 10, 34, dw[3])
    c.vline(43, 10, 34, dw[0])

    # 4 Cubby Columns across x=6..41:
    # Col 0: 6..13 (8px), div 14, Col 1: 15..22 (8px), div 23, Col 2: 24..31 (8px), div 32, Col 3: 33..40 (8px), 41 inner trim
    c.vline(41, 10, 34, dw[2])
    cubby_xs = [(6, 13), (15, 22), (24, 31), (33, 40)]
    # Row 1: y=11..17, shelf y=18
    # Row 2: y=19..25, shelf y=26
    # Row 3 (Coffee Tins & Copper Kettle Shelf): y=27..33, shelf y=34

    # Draw recessed darkwood back & wooden dividers/shelves
    c.fill_rect(6, 11, 40, 33, dw[1])
    for div_x in (14, 23, 32):
        c.vline(div_x, 11, 25, wd[3])
    for sh_y in (18, 26, 34):
        c.hline(5, 42, sh_y, wd[4])
        c.set(5, sh_y, cd[4])

    # 8 Distinct Mismatched Fine Porcelain Teacups & Saucers in Rows 1 & 2!
    # (row_idx, col_idx, cup_main, cup_hi, accent_col, saucer_col)
    cups = [
        # Row 1 (y=11..17)
        (0, 0, bl[3], bl[5], yl[4], wh[5]),   # Royal Cobalt & Gold bone china
        (0, 1, wh[5], wh[6], pk[3], wh[4]),   # Rose-Floral white porcelain
        (0, 2, tl[3], tl[5], wh[6], tl[4]),   # Mint-Jade celadon cup
        (0, 3, rd[3], rd[4], yl[5], cr[5]),   # Crimson & Gold antique cup
        # Row 2 (y=19..25)
        (1, 0, or_[3], or_[5], cr[6], cd[5]), # Bizen/Amber warm stoneware cup
        (1, 1, gl[4], gl[6], wh[6], wh[5]),   # Wedgwood Sky-Blue cameo cup
        (1, 2, cr[5], wh[6], bl[3], cr[4]),   # Blue-Willow ivory porcelain cup
        (1, 3, mp[3], pk[3], yl[4], cr[5]),   # Burgundy plum-blossom cup
    ]
    for r_idx, c_idx, c_main, c_hi, c_acc, s_col in cups:
        cx1, cx2 = cubby_xs[c_idx]
        by = 17 if r_idx == 0 else 25
        # Subtle cubby top shadow
        c.hline(cx1, cx2, by - 6, dw[0])
        # Leaning decorative saucer plate standing behind OR resting under cup!
        # Let's show the classic kissaten display style: upright decorative saucer standing behind + cup in front on a base saucer!
        # Upright back saucer rim peeking at (by-5..by-2)
        c.hline(cx1 + 2, cx1 + 5, by - 5, s_col)
        c.set(cx1 + 1, by - 4, s_col)
        c.set(cx1 + 6, by - 4, s_col)
        # Resting saucer line on shelf (y = by)
        c.hline(cx1 + 1, cx1 + 6, by, s_col)
        # Teacup bowl (x = cx1+2..cx1+5, y = by-3..by-1)
        c.fill_rect(cx1 + 2, by - 3, cx1 + 5, by - 1, c_main)
        c.vline(cx1 + 2, by - 3, by - 2, c_hi)
        # Floral/gold motif pixel on cup belly + tiny right ear handle
        c.set(cx1 + 4, by - 2, c_acc)
        c.set(cx1 + 6, by - 3, c_hi)
        c.set(cx1 + 6, by - 2, c_main)

    # === Row 3 (y=27..33): Vintage Showa Coffee Tins, Canisters & Copper Gooseneck Kettle ===
    c.hline(6, 40, 27, dw[0])
    # (1) Red Vintage "KEY / MJB" Style Coffee Tin (x=7..12, y=28..33)
    c.fill_rect(7, 28, 12, 33, rd[2])
    c.vline(8, 28, 33, rd[3])
    c.hline(7, 12, 28, yl[4])          # gold tin lid
    c.fill_rect(8, 30, 11, 31, cr[6])  # vintage cream label band
    c.set(9, 30, rd[3])

    # (2) Emerald-Green European Roast Coffee Tin (x=14..19, y=29..33)
    c.fill_rect(14, 29, 19, 33, gn[2])
    c.vline(15, 29, 33, gn[3])
    c.hline(14, 19, 29, yl[4])
    c.hline(15, 18, 31, yl[5])

    # (3) Gleaming Hammered-Copper Gooseneck Drip Kettle (x=22..30, y=28..33)
    c.fill_rect(24, 30, 28, 33, or_[3])
    c.fill_rect(25, 30, 27, 32, or_[4])
    c.set(25, 30, yl[5])               # bright copper highlight
    c.hline(25, 27, 29, or_[5])        # lid
    c.set(26, 28, dw[2])               # wooden lid knob
    c.line(23, 32, 21, 29, or_[4])     # graceful curved gooseneck spout on left!
    c.vline(29, 30, 32, dw[1])         # handle on right

    # (4) Deep Navy & Gold Espresso Canister + Tall White Porcelain Pot (x=32..39, y=28..33)
    c.fill_rect(32, 29, 35, 33, nv[2])
    c.vline(33, 29, 33, nv[3])
    c.hline(32, 35, 29, yl[4])
    c.set(33, 31, yl[5])
    c.fill_rect(37, 28, 39, 33, wh[5])
    c.vline(37, 28, 33, wh[6])
    c.set(38, 28, bl[3])

    # --- 3. Lower Stepped Dark-Mahogany Credenza Cabinet Base (x=2..45, y=35..44) ---
    # 2px forward-stepped 3/4 counter waist lip (y=35..36)
    c.hline(2, 45, 35, cd[4])
    c.set(2, 35, dw[0])
    c.set(45, 35, dw[0])
    c.hline(2, 45, 36, dw[0])

    # Twin sliding mahogany storage doors with brass recessed finger-pulls (x=3..44, y=37..44)
    c.fill_rect(3, 37, 44, 44, dw[0])
    c.fill_rect(4, 37, 43, 43, dw[2])
    # Left sliding door (x=5..23) & Right sliding door (x=24..42)
    for dx1, dx2, pull_x in ((5, 23, 21), (24, 42, 26)):
        c.stroke_rect(dx1, 37, dx2, 42, dw[1])
        c.fill_rect(dx1 + 1, 38, dx2 - 1, 41, wd[2])
        c.hline(dx1 + 1, dx2 - 1, 38, wd[3])
        c.vline(pull_x, 39, 40, yl[4])  # brass sliding door pull!
    c.hline(4, 43, 43, dw[1])

    c.save("jp-j12-kissaten-cup-shelf")


# ==============================================================================
# 8. jp-j12-kissaten-jukebox (48x48, 3x3, Class A) — 레트로 네온 아치 주크박스
# ==============================================================================
def gen_kissaten_jukebox() -> None:
    """
    Warm amber-and-crimson arched vintage Showa cafe jukebox with glowing bubble
    tubes, chrome speaker grille and visible vinyl stack.
    """
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    pv = P["pavement"]
    tl = P["teal"]

    # Ground contact shadow beneath wide jukebox plinth
    c.shadow_rect(5, 41, 42, 46, pv[0], pv[1])

    # --- 1. Class A 3/4 Barrel-Vaulted Cathedral Arch Hood Top Deck (x=10..37, y=2..11 — 7px deep!) ---
    # Back-to-front 3/4 barrel-vault wood & glowing amber arch roof so top surface is clearly visible!
    arch_rows = [
        (2, 16, 31, dw[0]),
        (3, 13, 34, wd[4]),
        (4, 11, 36, cd[4]),
        (5, 10, 37, wd[4]),
        (6, 9, 38, wd[3]),
        (7, 8, 39, cd[5]),   # bright front top bevel before arch brow
        (8, 8, 39, dw[0]),   # arch brow seam
    ]
    for ry, ax1, ax2, col in arch_rows:
        c.hline(ax1, ax2, ry, col)
        c.set(ax1, ry, dw[0])
        c.set(ax2, ry, dw[0])
    # Glowing amber plastic skylights & chrome center crest inlaid into the 3/4 barrel-vault roof (y=3..7)
    c.fill_rect(13, 4, 18, 6, or_[4])
    c.hline(14, 17, 4, yl[5])
    c.fill_rect(29, 4, 34, 6, or_[4])
    c.hline(30, 33, 4, yl[5])
    # Center chrome dorsal fin rib over top vault (x=22..25, y=2..8)
    c.fill_rect(22, 2, 25, 8, sl[5])
    c.vline(23, 2, 7, wh[6])

    # --- 2. Main Arched Jukebox Cabinet Body & Glowing Neon Bubble Tubes (x=7..40, y=8..42) ---
    c.fill_rect(7, 11, 40, 42, dw[0])
    c.fill_rect(8, 9, 39, 11, dw[0])

    # Left & Right Glowing Amber-to-Crimson Bubble-Tube Pilasters (x=8..11 and x=36..39, y=10..40)
    for px1, px2 in ((8, 11), (36, 39)):
        # 3/4 Chrome & Red Neon Dome Cap atop each side pilaster (y=9..12)
        c.fill_rect(px1, 10, px2, 12, sl[5])
        c.hline(px1 + 1, px2 - 1, 9, wh[6])
        c.hline(px1, px2, 12, kr[1])

        # Vertical glowing bubble-tube column (y=13..39): warm yellow top -> orange mid -> crimson base!
        for by in range(13, 40):
            if by < 21:
                c_main, c_hi = yl[4], yl[5]
            elif by < 30:
                c_main, c_hi = or_[4], yl[4]
            else:
                c_main, c_hi = rd[3], or_[4]
            c.hline(px1, px2, by, c_main)
            c.set(px1 + 1, by, c_hi)
            c.set(px2, by, rd[2] if by >= 30 else or_[3])

        # Sparkling rising air-bubble pixels inside tubes + horizontal chrome Art-Deco collars!
        for bub_y in (15, 19, 25, 32, 37):
            c.set(px1 + 1 + (bub_y % 2), bub_y, wh[6])
        for col_y in (17, 24, 31, 39):
            c.hline(px1, px2, col_y, sl[5])
            c.set(px1, col_y, wh[6])
            c.set(px2, col_y, sl[2])

    # Glowing Crimson Arch Neon Halo Framing the Upper Showcase Window (x=12..35, y=8..23)
    c.fill_rect(12, 9, 35, 23, rd[3])
    c.hline(14, 33, 8, rd[4])
    c.stroke_rect(12, 10, 35, 23, rd[4])
    # Keystone chrome medallion at top center of arch (x=22..25, y=8..10)
    c.fill_rect(22, 8, 25, 10, sl[5])
    c.fill_rect(23, 8, 24, 9, rd[4])

    # --- 3. Illuminated Arch Glass Window Showing 45-RPM Vinyl Stack & Turntable (x=14..33, y=11..22) ---
    c.fill_rect(14, 11, 33, 22, cr[5])
    c.hline(15, 32, 11, wh[6])         # warm overhead interior jukebox lamp
    c.hline(14, 33, 22, wd[3])         # interior mechanism deck floor
    # Nostalgic Warm Sunburst / Jukebox Backdrop Graphics on Rear Wall (y=12..16)
    c.hline(15, 32, 12, yl[5])
    c.set(23, 13, rd[3])
    c.set(24, 13, tl[4])

    # Left Spindle: Visible Horizontal Stack of 45-RPM Black/Slate Vinyl Records (x=15..21, y=14..21)
    c.vline(18, 13, 21, sl[5])         # chrome changer spindle
    for vy in (14, 16, 18, 20):
        c.hline(15, 21, vy, kr[1])     # dark vinyl disc edge
        c.set(18, vy, rd[4] if (vy % 4 == 2) else yl[4])  # colorful 45-RPM center record label!

    # Right Platter: Active Spinning Vinyl Record & Chrome Tonearm (x=23..32, y=17..21)
    c.hline(24, 31, 20, sl[3])         # chrome platter base
    c.hline(23, 31, 19, kr[0])         # spinning dark vinyl disc in 3/4 ellipse
    c.hline(24, 30, 18, kr[2])
    c.hline(26, 28, 18, rd[4])         # bright red record center label!
    c.set(27, 18, wh[6])               # silver spindle dot
    # Chrome curved tonearm arcing onto the record (x=30..32, y=15..18)
    c.vline(32, 15, 18, sl[5])
    c.line(32, 16, 29, 18, wh[6])
    # Subtle glass window glint
    c.line(15, 14, 17, 12, wh[6])

    # --- 4. Slanted 3/4 Song-Title Card Rack & Selector Push-Buttons (x=12..35, y=24..28) ---
    c.fill_rect(12, 24, 35, 28, kr[0])
    c.hline(12, 35, 24, sl[6])         # chrome top trim bar
    # Twin rows of miniature red-and-white song title strips (x=14..33, y=25..26)
    c.fill_rect(14, 25, 33, 26, wh[6])
    for sx in range(15, 33, 4):
        c.hline(sx, sx + 1, 25, rd[3])
        c.vline(sx + 2, 25, 26, sl[3])
    # Row of colorful selector buttons on slanted 3/4 chrome keyboard ledge (y=27..28)
    c.hline(13, 34, 27, sl[4])
    for bx in range(14, 34, 2):
        c.set(bx, 27, rd[4] if (bx % 4 == 2) else wh[6])
    c.hline(12, 35, 28, kr[1])

    # --- 5. Glowing Crimson Speaker Cloth & Chrome Diamond Lattice Grille (x=13..34, y=29..40) ---
    c.fill_rect(13, 29, 34, 40, dw[0])
    # Warm glowing crimson-and-orange illuminated speaker baffle cloth behind grille
    for sy in range(30, 40):
        for sx in range(14, 34):
            dist = abs(sx - 23.5) + abs(sy - 34.5)
            col = yl[4] if dist < 3.5 else (or_[4] if dist < 7.0 else rd[2])
            c.set(sx, sy, col)
    # Crisp Chrome Diamond Lattice Bars across Speaker Grille
    for sy in range(30, 40):
        for sx in range(14, 34):
            if (sx + sy) % 4 == 0 or (sx - sy) % 4 == 0:
                c.set(sx, sy, sl[5] if sy < 35 else sl[4])
    c.stroke_rect(13, 29, 34, 40, sl[5])
    # Central Chrome & Gold Star Crest Emblem on Grille (x=22..25, y=33..36)
    c.fill_rect(22, 33, 25, 36, yl[4])
    c.fill_rect(23, 34, 24, 35, wh[6])

    # --- 6. Molded Dark-Walnut & Chrome Stepped Plinth Base (x=6..41, y=41..44) ---
    c.fill_rect(6, 41, 41, 44, dw[0])
    c.hline(7, 40, 41, sl[5])
    c.fill_rect(7, 42, 40, 43, wd[2])
    c.fill_rect(20, 42, 27, 43, sl[4])  # chrome center kick-plate

    c.save("jp-j12-kissaten-jukebox")


# ==============================================================================
# 9. jp-j12-kissaten-mag-rack (32x32, 2x2, Class B) — 킷사텐 신문 걸이와 주간지 꽂이
# ==============================================================================
def gen_kissaten_mag_rack() -> None:
    """
    Wooden kissaten floor magazine rack holding bamboo-rod newspapers,
    retro weekly manga magazines and coffee guides.
    """
    c = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    tl = P["teal"]
    or_ = P["orange"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow beneath wooden sled legs
    c.shadow_rect(3, 25, 28, 30, pv[0], pv[1])

    # --- 1. 3/4 Walnut-Wood Upper Frame & Notched Newspaper Hanger Top Rail (x=4..27, y=3..15) ---
    # 5px-deep 3/4 wooden top rail & side post caps (x=4..27, y=3..7)
    _draw_top_plane(c, 4, 3, 27, 7, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)

    # Left & Right Vertical Walnut Side Uprights (x=4..6 and x=25..27, y=7..28)
    c.fill_rect(4, 7, 6, 28, dw[0])
    c.vline(5, 7, 27, wd[4])
    c.fill_rect(25, 7, 27, 28, dw[0])
    c.vline(26, 7, 27, wd[3])
    # Dark interior backing board behind newspapers (x=7..24, y=7..15)
    c.fill_rect(7, 7, 24, 15, dw[1])

    # --- 2. Twin Bamboo Clamping Rods & Draped Showa Daily Newspapers (x=5..26, y=6..14) ---
    # Back bamboo newspaper rod (y=6..7) with sports newspaper peeking behind
    c.hline(5, 26, 6, sw[3])
    c.set(5, 6, sw[5])
    c.set(26, 6, sw[4])

    # Front bamboo newspaper clamping rod resting in side notches (x=5..26, y=8)
    c.hline(5, 26, 8, sw[4])
    c.set(5, 8, sw[5])
    c.set(26, 8, sw[3])
    c.set(15, 8, wd[2])  # bamboo node ring!

    # Left Draped Broadsheet Daily Newspaper ("朝日 / 毎朝", x=7..15, y=9..14)
    c.fill_rect(7, 9, 15, 14, cw[4])
    c.hline(7, 15, 9, wh[6])          # crisp folded top edge over bamboo rod
    c.vline(15, 9, 14, cw[2])         # paper fold shadow
    c.vline(8, 10, 13, kr[3])         # vertical Japanese newspaper masthead box
    c.hline(10, 13, 10, cw[2])        # miniature newsprint columns & photo block
    c.fill_rect(10, 11, 11, 12, kr[4])
    c.hline(12, 14, 12, cw[2])
    c.hline(10, 14, 13, cw[2])

    # Right Draped Showa Sports Paper with Bold Crimson Headline ("スポニチ", x=16..24, y=9..14)
    c.fill_rect(16, 9, 24, 14, wh[5])
    c.hline(16, 24, 9, wh[6])
    c.hline(17, 23, 10, rd[3])        # iconic bold red sports-paper headline banner!
    c.fill_rect(17, 11, 19, 13, bl[3])# baseball/sumo photo block
    c.hline(21, 23, 11, cw[2])
    c.hline(21, 23, 13, rd[4])

    # --- 3. Lower Stepped 3/4 Magazine Trough with Weekly Manga & Coffee Guides (x=4..27, y=15..26) ---
    # Middle wooden divider rail (y=15)
    c.hline(5, 26, 15, wd[4])

    # Three Thick Colorful Showa Weekly Manga & Coffee Magazines Standing in Trough (y=16..20):
    # (M1) Bright Yellow & Red Weekly Shonen Manga ("週刊マンガ", x=7..12, y=16..20)
    c.fill_rect(7, 16, 12, 20, yl[4])
    c.vline(7, 16, 20, rd[4])         # thick red manga spine!
    c.hline(8, 11, 16, yl[5])
    c.hline(8, 11, 17, rd[3])         # bold red title header
    c.fill_rect(9, 18, 11, 19, wh[6]) # cover illustration box

    # (M2) Sky-Blue City-Pop / Music Weekly Magazine (x=13..18, y=16..20)
    c.fill_rect(13, 16, 18, 20, bl[4])
    c.vline(13, 16, 20, wh[6])        # white magazine spine
    c.hline(14, 17, 16, bl[5])
    c.hline(14, 17, 17, yl[5])
    c.fill_rect(15, 18, 17, 19, cr[5])

    # (M3) Warm Terracotta & Teal "珈琲案内" Kissaten Coffee Guidebook (x=19..24, y=16..20)
    c.fill_rect(19, 16, 24, 20, tl[3])
    c.vline(19, 16, 20, cr[5])
    c.hline(20, 23, 16, tl[5])
    c.fill_rect(20, 18, 22, 19, or_[4]) # tiny coffee cup cover photo

    # Front 3/4 Cedar & Walnut Magazine Pocket Slat Panel (x=4..27, y=20..26)
    c.fill_rect(4, 20, 27, 26, dw[0])
    c.hline(5, 26, 20, cd[4])         # 1px top wooden lip highlight of front pocket
    c.fill_rect(5, 21, 26, 25, wd[3])
    # Horizontal decorative slat groove + small brass "MAGAZINE" plaque in center
    c.hline(6, 25, 23, dw[2])
    c.fill_rect(13, 22, 18, 24, dw[1])
    c.fill_rect(14, 22, 17, 23, yl[4])

    # Sturdy 3/4 Sled Feet on Left & Right (x=4..7 and x=24..27, y=26..29)
    c.fill_rect(4, 26, 7, 29, dw[0])
    c.fill_rect(5, 27, 6, 28, wd[4])
    c.fill_rect(24, 26, 27, 29, dw[0])
    c.fill_rect(25, 27, 26, 28, wd[3])

    c.save("jp-j12-kissaten-mag-rack")


# ==============================================================================
# 10. jp-j12-kissaten-check-flr (48x32, 3x2, Class C) — 킷사텐 갈색·크림 복고 체크 매트
# ==============================================================================
def gen_kissaten_check_flr() -> None:
    """
    Walkable ground decal of a classic Showa kissaten brown-and-cream diamond
    checkerboard floor rug/tile accent.
    Strictly low-contrast, flat flush walkable decal (zero harsh dark outlines!).
    """
    c = Canvas(48, 32)
    er = P["earth"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    sw = P["straw"]
    ch = P["cha"]

    # Harmonious walkable floor-safe Showa mocha-brown & antique-cream tones (zero harsh darks!)
    seam_dk = er[0]       # #604034 soft roasted-mocha border & grout shadow
    mocha_md = wd[4]      # #7e5536 classic kissaten warm coffee-brown tile/weave
    mocha_lt = er[2]      # #8d6b4f sunlit mocha bevel
    gold_trim = cd[4]     # #b88e5c warm antique-brass / caramel trim line
    cream_sh = cr[2]      # #ab9a78 warm muted parchment shadow
    cream_md = cr[3]      # #cdbd92 nostalgic Showa antique-cream diamond
    cream_lt = sw[4]      # #cabe7c soft warm ivory-buff highlight

    # --- 1. Flush Chamfered Woven / Inlaid Border Frame (x=1..46, y=1..30) ---
    c.fill_rect(1, 1, 46, 30, seam_dk)
    # Chamfered outer corners so the mat sits flush on wood or stone floors
    for cx, cy in ((1, 1), (46, 1), (1, 30), (46, 30)):
        c.set(cx, cy, TRANSPARENT)

    # Subtle woven fringe / mosaic outer edging along left & right ends (x=1, x=46)
    for y in range(3, 29, 2):
        c.set(1, y, er[3])
        c.set(46, y, er[1])
    # Top & bottom outer border band (x=2..45, y=2 and y=29)
    c.hline(2, 45, 2, er[3])
    c.hline(2, 45, 29, er[1])
    c.vline(2, 2, 29, er[3])
    c.vline(45, 2, 29, er[1])

    # Classic Kissaten Double Caramel-Gold & Mocha Inner Frame (x=3..44, y=3..28)
    c.stroke_rect(3, 3, 44, 28, gold_trim)
    c.stroke_rect(4, 4, 43, 27, seam_dk)

    # Four Retro Corner Rosette Squares (x=3..5 / 42..44, y=3..5 / 26..28)
    for rx, ry in ((3, 3), (42, 3), (3, 26), (42, 26)):
        c.fill_rect(rx, ry, rx + 2, ry + 2, seam_dk)
        c.set(rx + 1, ry + 1, cream_md)

    # --- 2. Crisp 6x5 Foreshortened Brown-and-Cream Diamond Checkerboard Field (x=5..42, y=5..26) ---
    # Exact congruent diamond lattice (P=6 -> P/2=3 integer shift, so EVERY cream & brown
    # diamond has the exact smooth 5-row silhouette [2px -> 4px -> 6px -> 4px -> 2px]!)
    for y in range(5, 27):
        for x in range(5, 43):
            a = x - 24
            b = y - 16
            u = a + b + 60
            v = a - b + 60
            du = u // 6
            dv = v // 6
            ru = u % 6
            rv = v % 6

            is_cream = ((du + dv) % 2 == 0)
            if is_cream:
                if ru == 0 and rv <= 3:
                    col = cr[4]       # #e4d6a8 subtle top-left cream highlight edge
                elif ru == 5 or rv == 5:
                    col = cream_lt    # #cabe7c soft warm buff edge
                else:
                    col = cream_md    # #cdbd92 classic Showa antique-cream diamond
            else:
                if ru == 0 and rv <= 3:
                    col = mocha_lt    # #8d6b4f subtle top-left mocha highlight edge
                elif ru == 5 or rv == 5:
                    col = seam_dk     # #604034 soft roasted-mocha edge
                else:
                    col = mocha_md    # #7e5536 classic kissaten coffee-brown diamond
            c.set(x, y, col)

    # --- 3. Central Inlaid Showa Kissaten Diamond-Crest Medallion (x=20..27, y=14..17) ---
    # Flush woven coffee-rosette centerpiece so the rug reads unmistakably as bespoke kissaten decor!
    med_rows = [
        (14, 22, 25),
        (15, 20, 27),
        (16, 20, 27),
        (17, 22, 25),
    ]
    for my, mx1, mx2 in med_rows:
        c.hline(mx1, mx2, my, seam_dk)
        if mx2 - mx1 >= 5:
            c.hline(mx1 + 1, mx2 - 1, my, gold_trim)
        else:
            c.hline(mx1 + 1, mx2 - 1, my, gold_trim)
    # Tiny coffee-bean / diamond motif at exact center (x=23..24, y=15..16)
    c.fill_rect(23, 15, 24, 16, cream_md)
    c.set(23, 16, mocha_md)

    c.save("jp-j12-kissaten-check-flr")


ITEMS = [
    ("jp-j12-kissaten-booth-rd", 4, 2, "B"),
    ("jp-j12-kissaten-siphon-br", 4, 2, "B"),
    ("jp-j12-kissaten-food-case", 3, 3, "A"),
    ("jp-j12-kissaten-table-gm", 3, 2, "B"),
    ("jp-j12-kissaten-stained-g", 3, 3, "A"),
    ("jp-j12-kissaten-lamp-sign", 2, 3, "A"),
    ("jp-j12-kissaten-cup-shelf", 3, 3, "A"),
    ("jp-j12-kissaten-jukebox", 3, 3, "A"),
    ("jp-j12-kissaten-mag-rack", 2, 2, "B"),
    ("jp-j12-kissaten-check-flr", 3, 2, "C"),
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
        "J12 Showa Shotengai, Dagashiya & Kissaten - Batch j12_b03 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j12-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_kissaten_booth_rd()
    gen_kissaten_siphon_br()
    gen_kissaten_food_case()
    gen_kissaten_table_gm()
    gen_kissaten_stained_g()
    gen_kissaten_lamp_sign()
    gen_kissaten_cup_shelf()
    gen_kissaten_jukebox()
    gen_kissaten_mag_rack()
    gen_kissaten_check_flr()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
