#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b07
(도심 오피스·탐정사무소·비즈니스 호텔 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned desks, cubicles, hotel reception & bed!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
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
# 1. jp-j11-detective-desk (64x32, 4x2, Class B)
# Noir Tokyo private-detective office oak desk cluttered with green banker lamp,
# case folders, rotary/office phone, coffee mug and magnifying glass. NO people!
# ==============================================================================
def gen_detective_desk() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    gr = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    rd = P["red"]
    br = P["brick"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground contact shadow (offset down-right for top-left lighting)
    c.shadow_rect(4, 26, 61, 30, pv[0], pv[1])

    # 2. Twin-Pedestal Vintage Showa Oak Executive Desk Lower Body (x=4..59, y=17..28)
    # Recessed dark kneehole back modesty panel (x=19..44, y=20..26)
    c.fill_rect(19, 20, 44, 26, dw[1])
    c.hline(19, 44, 20, dw[0])
    c.hline(19, 44, 26, dw[0])
    # Center shallow pencil drawer above kneehole (x=19..44, y=17..20)
    c.fill_rect(19, 17, 44, 20, wd[3])
    c.stroke_rect(19, 17, 44, 20, dw[0])
    c.hline(20, 43, 18, wd[4])
    # Brass keyhole & bail pull on center drawer
    c.hline(30, 33, 18, yl[3])
    c.set(31, 18, yl[4])

    # Left 3-drawer oak pedestal (x=4..18, y=17..28)
    c.fill_rect(4, 17, 18, 28, wd[3])
    c.stroke_rect(4, 17, 18, 28, dw[0])
    c.vline(5, 17, 27, wd[5])
    for dy0, dy1 in ((17, 20), (21, 24), (25, 27)):
        c.fill_rect(6, dy0, 16, dy1, wd[4])
        c.hline(6, 16, dy0, cd[4])
        c.hline(6, 16, dy1, wd[1])
        # Brass bail pull
        c.hline(10, 12, dy0 + 1, yl[4])
        c.set(10, dy0 + 2, dw[1])
        c.set(12, dy0 + 2, dw[1])
    # Left carved oak feet (y=28..29)
    c.fill_rect(5, 28, 7, 29, dw[1])
    c.set(5, 28, wd[3])
    c.fill_rect(16, 28, 18, 29, dw[1])

    # Right 2-drawer file pedestal (x=45..59, y=17..28)
    c.fill_rect(45, 17, 59, 28, wd[2])
    c.stroke_rect(45, 17, 59, 28, dw[0])
    c.vline(46, 17, 27, wd[4])
    # Top shallow drawer
    c.fill_rect(47, 17, 57, 20, wd[3])
    c.hline(47, 57, 17, wd[4])
    c.hline(47, 57, 20, wd[1])
    c.hline(51, 53, 18, yl[3])
    # Lower deep case-file drawer with brass card frame & white label
    c.fill_rect(47, 21, 57, 27, wd[3])
    c.hline(47, 57, 21, wd[4])
    c.hline(47, 57, 27, wd[1])
    c.fill_rect(50, 22, 54, 24, yl[3])
    c.fill_rect(51, 23, 53, 23, wh[5])
    c.hline(51, 53, 25, yl[4])
    # Right carved oak feet
    c.fill_rect(45, 28, 47, 29, dw[1])
    c.fill_rect(56, 28, 58, 29, dw[0])

    # 3. Deep 3/4 Top-Down Oak Desktop Slab (x=3..60, y=7..16: 8px top + bevel + overhang)
    _draw_top_plane(c, 3, 7, 60, 16, dw[0], wd[3], wd[4], cd[4], cd[5], dw[1], grain=True)
    # Warm golden pool of light cast onto left oak surface by the banker's lamp
    c.fill_rect(6, 9, 15, 13, cd[5])
    c.fill_rect(8, 10, 13, 12, fw[5])

    # Dark emerald-green leather desk blotter pad in center (x=22..42, y=8..14)
    c.fill_rect(22, 8, 42, 14, fl[1])
    c.fill_rect(23, 9, 41, 13, fl[2])
    c.hline(23, 36, 9, gr[2])
    # Brass corner blotter protectors
    for bx, by in ((22, 8), (42, 8), (22, 14), (42, 14)):
        c.set(bx, by, yl[3])

    # 4. Noir Detective Props on Desktop
    # (A) Left: Classic Emerald Glass Banker's Lamp (x=6..14, y=2..12)
    # Stepped brass lamp base
    c.fill_rect(8, 10, 12, 12, yl[2])
    c.hline(9, 11, 10, yl[4])
    c.set(8, 12, dw[1])
    c.set(12, 12, dw[1])
    # Twin brass upright arms & pull-chain
    c.vline(8, 6, 9, yl[3])
    c.vline(12, 6, 9, yl[2])
    c.vline(13, 7, 9, yl[4])  # tiny brass pull-chain bead
    # Curved emerald-green cased-glass shade (x=6..14, y=2..6)
    c.fill_rect(7, 2, 13, 2, gr[1])
    c.fill_rect(6, 3, 14, 5, gr[3])
    c.hline(7, 12, 3, gr[4])
    c.hline(8, 11, 3, gr[5])
    c.set(8, 3, wh[6])  # glass specular gleam
    c.vline(6, 3, 5, gr[1])
    c.vline(14, 3, 5, gr[1])
    # Warm incandescent glow peeking under front lip of green shade (y=6)
    c.hline(7, 13, 6, yl[5])
    c.set(6, 6, yl[3])
    c.set(14, 6, yl[3])

    # (B) Mid-Left: Stacked Manila Case Folders & Red Confidential Stamp (x=14..22, y=8..14)
    # Lower angled folder
    c.fill_rect(14, 9, 21, 13, cr[3])
    c.stroke_rect(14, 9, 21, 13, wd[1])
    # Upper manila tab folder slightly offset
    c.fill_rect(15, 8, 22, 12, cr[5])
    c.hline(15, 18, 7, cr[4])  # folder index tab
    c.hline(16, 21, 9, cr[6])
    # Red "極秘" confidential stamp & dark text lines
    c.hline(17, 19, 10, rd[3])
    c.hline(16, 20, 11, st[2])
    # Peeking white evidence sheet
    c.hline(16, 21, 13, wh[6])

    # (C) Center on Blotter: Open Investigation Dossier, Mugshot Photo & Magnifying Glass (x=24..40, y=8..13)
    # Open white report sheet & monochrome clue photo
    c.fill_rect(24, 9, 32, 13, wh[5])
    c.hline(24, 32, 9, wh[6])
    # Tiny photo square on top-left of dossier (car/building silhouette, NO person)
    c.fill_rect(25, 10, 27, 12, st[2])
    c.set(26, 10, gl[5])
    # Text lines on dossier
    c.hline(29, 31, 10, st[3])
    c.hline(29, 31, 12, rd[3])
    # Brass-rimmed Magnifying Glass resting diagonally (lens x=34..37, y=9..12, handle x=38..40, y=12..13)
    c.fill_rect(34, 9, 37, 12, yl[3])
    c.fill_rect(35, 10, 36, 11, gl[5])
    c.set(35, 10, wh[6])  # bright glass reflection
    c.set(34, 9, yl[4])
    c.line(38, 12, 40, 13, dw[0])
    c.set(38, 12, yl[2])

    # (D) Mid-Right: Dark Ceramic Coffee Mug & Coaster (x=43..47, y=7..13)
    c.fill_rect(43, 12, 47, 13, cd[2])  # cork coaster
    c.fill_rect(44, 8, 46, 12, br[3])  # warm maroon/brown mug body
    c.vline(44, 9, 11, br[5])
    c.set(47, 9, br[4])  # mug handle
    c.set(47, 10, br[2])
    c.hline(44, 46, 8, dw[0])  # dark black-roast coffee ellipse inside rim
    c.set(45, 6, wh[4])  # subtle wisp of coffee steam
    c.set(46, 5, wh[3])

    # (E) Far-Right: Classic Noir Black Rotary / Office Desk Telephone (x=49..58, y=5..13)
    # Sloped black bakelite phone body
    c.fill_rect(50, 7, 57, 12, kr[1])
    c.stroke_rect(50, 7, 57, 12, kr[0])
    c.hline(51, 56, 8, kr[2])
    # Silver rotary dial wheel in center (x=52..55, y=9..11)
    c.fill_rect(52, 9, 55, 11, st[5])
    c.set(53, 10, kr[1])
    c.set(54, 10, wh[6])
    # Heavy black handset resting horizontally across top cradle (x=49..58, y=5..7)
    c.fill_rect(49, 5, 51, 7, kr[1])  # left earpiece cup
    c.fill_rect(56, 5, 58, 7, kr[1])  # right mouthpiece cup
    c.fill_rect(51, 5, 56, 6, kr[2])  # handset grip bar
    c.hline(50, 56, 5, kr[4])  # top highlight along handset
    # Coiled phone cord on left edge
    c.set(49, 10, kr[0])
    c.set(49, 12, kr[0])
    c.set(48, 11, kr[1])

    c.save("jp-j11-detective-desk")


# ==============================================================================
# 2. jp-j11-detective-case-bd (48x32, 3x2, Class A)
# Detective office wall corkboard pinned with Tokyo city map, clue photos,
# sticky notes and red yarn connecting suspects.
# ==============================================================================
def gen_detective_case_bd() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    pk = P["pink"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Wall drop shadow below & right of board cabinet
    c.shadow_rect(4, 28, 45, 30, pv[0], pv[1])

    # 2. Class A 3/4 Oak & Brushed-Steel Upper Cabinet Header / Map-Light Hood (x=3..44, y=2..8)
    # 5px deep 3/4 top wooden cornice shelf + 1px front bevel (y=7) + 1px overhang shadow (y=8)
    _draw_top_plane(c, 3, 2, 44, 8, dw[0], wd[2], wd[4], cd[4], cd[5], dw[0], grain=True)
    # Integrated brushed-steel overhead fluorescent gallery/board lamp fixture (x=14..33, y=2..6)
    c.fill_rect(14, 3, 33, 5, st[4])
    c.stroke_rect(14, 3, 33, 5, kr[0])
    c.hline(15, 32, 4, st[6])
    c.hline(15, 32, 6, yl[5])  # warm downlight strip illuminating corkboard

    # 3. Framed Investigation Corkboard Body (x=3..44, y=8..27)
    # Sturdy vertical oak side stiles (x=3..5 and x=42..44)
    c.fill_rect(3, 8, 5, 27, wd[3])
    c.vline(3, 8, 27, dw[0])
    c.vline(4, 8, 26, cd[4])
    c.vline(5, 9, 25, dw[1])

    c.fill_rect(42, 8, 44, 27, wd[2])
    c.vline(42, 9, 25, dw[0])
    c.vline(43, 8, 26, wd[3])
    c.vline(44, 8, 27, dw[0])

    # Textured warm cork surface (x=6..41, y=9..25)
    for y in range(9, 26):
        for x in range(6, 42):
            base = fw[3] if (x + y * 3) % 5 != 0 else cd[3]
            if (x * 7 + y * 11) % 13 == 0:
                base = wd[3]
            elif y <= 11 and 13 <= x <= 34 and (x + y) % 2 == 0:
                base = cd[4]  # subtle warm pool from overhead lamp
            c.set(x, y, base)
    # Recessed top inner shadow under frame lintel
    c.hline(6, 41, 9, wd[1])

    # 4. Pinned Clues on Corkboard (drawn BEFORE red yarn so yarn stretches crisply over/between pins!)
    # (A) Left-Center: Pinned Tokyo Shinjuku/Shibuya City Map (x=7..21, y=10..19)
    c.fill_rect(7, 10, 21, 19, wh[5])
    c.hline(7, 21, 10, wh[6])
    c.hline(8, 21, 20, wd[2])  # paper drop shadow
    # Green Yoyogi/Shinjuku Gyoen park patches
    c.fill_rect(8, 12, 11, 14, gr[4])
    c.fill_rect(16, 16, 18, 18, gr[3])
    # Winding blue Kanda/Sumida river line across map
    c.line(8, 18, 14, 15, bl[4])
    c.line(14, 15, 20, 11, bl[4])
    # Grey Yamanote rail loop & arterial road lines
    c.hline(8, 20, 15, cw[2])
    c.vline(13, 11, 18, cw[2])
    # Red target marker circle on Shinjuku district (x=13, y=14)
    c.stroke_rect(12, 13, 14, 15, rd[3])

    # (B) Top-Mid-Right: Polaroid Clue Photo #1 — Night Getaway Sedan (x=24..31, y=10..16, NO people)
    c.fill_rect(24, 10, 31, 16, wh[6])
    c.fill_rect(25, 11, 30, 14, nv[1])
    c.fill_rect(26, 12, 29, 13, st[4])  # silver car silhouette
    c.set(26, 13, yl[5])  # headlight
    c.set(29, 13, rd[4])  # taillight
    c.hline(25, 31, 17, wd[2])

    # (C) Far-Right: Polaroid Clue Photo #2 — Neon Club Building Facade (x=34..40, y=11..17, NO people)
    c.fill_rect(34, 11, 40, 17, wh[6])
    c.fill_rect(35, 12, 39, 15, nv[0])
    c.vline(36, 12, 15, nv[3])
    c.vline(38, 13, 15, pk[4])  # vertical neon sign in photo
    c.set(37, 13, yl[4])
    c.hline(35, 40, 18, wd[2])

    # (D) Lower-Center: Newspaper Clipping & Footprint/Key Evidence Card (x=22..30, y=18..24)
    c.fill_rect(22, 18, 30, 24, cw[4])
    c.hline(22, 30, 18, wh[6])
    c.hline(23, 29, 19, kr[2])  # bold newspaper headline bar
    c.fill_rect(23, 21, 25, 23, st[2])  # photo box
    c.hline(27, 29, 21, st[3])
    c.hline(27, 29, 23, st[3])

    # (E) Sticky Notes (Yellow, Pink, Cyan)
    # Bottom-left yellow sticky note (x=8..12, y=21..24)
    c.fill_rect(8, 21, 12, 24, yl[4])
    c.hline(8, 12, 21, yl[5])
    c.hline(9, 11, 23, wd[2])
    # Bottom-mid-left pink sticky note (x=15..19, y=21..24)
    c.fill_rect(15, 21, 19, 24, pk[4])
    c.hline(15, 19, 21, pk[5])
    c.hline(16, 18, 23, rd[2])
    # Bottom-right cyan sticky note (x=33..39, y=20..24)
    c.fill_rect(33, 20, 39, 24, gl[5])
    c.hline(33, 39, 20, gl[6])
    c.hline(34, 38, 22, bl[2])
    c.hline(34, 37, 23, bl[2])

    # 5. Red Investigation Yarn Web & Bright Pushpins Connecting All Clues!
    # Pin coordinates:
    # P1: map hotspot (13, 14)
    # P2: getaway car photo (27, 10)
    # P3: neon facade photo (37, 11)
    # P4: newspaper clipping (26, 18)
    # P5: yellow note (10, 21)
    # P6: pink note (17, 21)
    # P7: cyan note (36, 20)
    c.line(13, 14, 27, 10, rd[3])
    c.line(27, 10, 37, 11, rd[3])
    c.line(13, 14, 26, 18, rd[4])
    c.line(27, 10, 26, 18, rd[2])
    c.line(37, 11, 26, 18, rd[3])
    c.line(13, 14, 10, 21, rd[3])
    c.line(13, 14, 17, 21, rd[2])
    c.line(26, 18, 36, 20, rd[4])
    c.line(37, 11, 36, 20, rd[2])

    # Bright pushpin heads on top of yarn knots
    for px0, py0, pcol in (
        (13, 14, rd[5]),
        (27, 10, yl[5]),
        (37, 11, rd[4]),
        (26, 18, rd[5]),
        (10, 21, rd[4]),
        (17, 21, yl[5]),
        (36, 20, rd[4]),
        (8, 10, bl[4]),
        (20, 10, bl[4]),
    ):
        c.set(px0, py0, pcol)

    # 6. Protruding Bottom Oak Chalk/Marker Ledge (x=3..44, y=26..28)
    c.hline(3, 44, 26, cd[5])  # 3/4 ledge top rim
    c.hline(3, 44, 27, wd[3])
    c.hline(3, 44, 28, dw[0])
    # Red & black markers and white eraser resting in tray
    c.hline(10, 14, 26, rd[4])
    c.hline(17, 21, 26, kr[2])
    c.fill_rect(31, 25, 35, 26, wh[5])

    c.save("jp-j11-detective-case-bd")


# ==============================================================================
# 3. jp-j11-office-cubicle-pc (48x32, 3x2, Class B)
# Neat grey Japanese corporate office desk with flat monitor, stacked blue A4
# ring binders, desk calendar and swivel chair. NO people!
# ==============================================================================
def gen_office_cubicle_pc() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    kw = P["kawara"]
    tl = P["tile"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadows (desk footprint + swivel chair casters)
    c.shadow_rect(4, 24, 45, 28, pv[0], pv[1])
    c.shadow_oval(19.0, 28.5, 7.5, 2.2, pv[0], pv[1])

    # 2. Rear Blue-Grey Fabric Office Cubicle Partition Panel (x=3..44, y=2..11)
    # Class B slim 2px silver aluminum top trim cap (y=2..3) + front bezel (y=4)
    c.fill_rect(3, 2, 44, 3, st[5])
    c.stroke_rect(3, 2, 44, 3, kr[1])
    c.hline(4, 43, 2, wh[6])
    c.hline(3, 44, 4, st[3])
    # Blue-grey woven acoustic partition fabric face (x=4..43, y=5..10)
    for y in range(5, 11):
        for x in range(4, 44):
            col = tl[3] if (x + y) % 2 == 0 else kw[4]
            if x == 24:
                col = st[2]  # vertical aluminum mullion seam
            c.set(x, y, col)
    c.vline(3, 2, 25, kr[1])   # left cubicle post
    c.vline(4, 4, 25, st[4])
    c.vline(44, 2, 11, kr[1])  # right cubicle post
    # Small pinned memo & phone extension list on left cubicle fabric
    c.fill_rect(6, 6, 9, 8, yl[5])
    c.set(7, 6, rd[4])

    # 3. Neat Japanese Corporate Steel-Grey Office Desk (x=4..44, y=10..27)
    # Lower steel modesty panel & kneehole (x=6..29, y=17..24)
    c.fill_rect(6, 17, 29, 23, st[2])
    c.hline(6, 29, 17, st[1])
    c.hline(6, 29, 23, kr[1])
    # Left steel leg (x=5..6, y=17..27)
    c.fill_rect(5, 17, 6, 27, st[4])
    c.vline(5, 17, 27, kr[1])
    c.set(6, 27, kr[1])

    # Right 3-drawer corporate steel pedestal (x=30..43, y=17..27)
    c.fill_rect(30, 17, 43, 27, st[4])
    c.stroke_rect(30, 17, 43, 27, kr[1])
    c.vline(31, 17, 26, cw[4])
    for dy0, dy1 in ((17, 19), (20, 22), (23, 26)):
        c.fill_rect(32, dy0, 41, dy1, cw[3])
        c.hline(32, 41, dy0, cw[5])
        c.hline(35, 38, dy0 + 1, st[2])  # recessed flush pull
    c.set(31, 27, kr[0])
    c.set(42, 27, kr[0])

    # Crisp 6px deep 3/4 off-white/cool-grey laminate desktop (x=4..44, y=10..17)
    _draw_top_plane(c, 4, 10, 44, 17, kr[1], cw[3], cw[4], cw[5], wh[6], st[2])

    # 4. Desktop Equipment: Flat LCD Monitor, Desk Calendar & King-Jim Blue A4 Binders
    # (A) Slim Widescreen Flat LCD Monitor (x=11..23, y=4..14, Class B thin 1px top bezel)
    # Monitor stand & base on desk
    c.fill_rect(15, 13, 19, 14, kr[2])
    c.vline(17, 11, 13, kr[1])
    # Thin dark LCD bezel (x=11..23, y=4..11)
    c.fill_rect(11, 4, 23, 11, kr[1])
    c.hline(11, 23, 4, kr[3])  # 1px slim top edge highlight (NOT a 5px CRT block!)
    # Glowing corporate spreadsheet & bar-chart display (x=12..22, y=5..10)
    c.fill_rect(12, 5, 22, 10, wh[6])
    c.hline(12, 22, 5, bl[3])  # window title bar
    c.fill_rect(13, 7, 16, 9, gl[5])  # data table cells
    c.vline(18, 8, 9, bl[4])   # mini chart bar 1
    c.vline(19, 7, 9, gr[4])   # mini chart bar 2
    c.vline(20, 6, 9, rd[4])   # mini chart bar 3
    c.set(22, 11, gr[4])       # tiny green power LED
    # Compact dark keyboard & mouse in front of monitor
    c.fill_rect(12, 14, 21, 15, kr[2])
    c.hline(13, 20, 14, st[5])
    c.fill_rect(23, 14, 24, 15, kr[2])
    c.set(23, 14, st[5])

    # (B) Mid-Right: Neat Tent-Style Japanese Desk Calendar (x=27..32, y=10..14)
    c.fill_rect(27, 11, 32, 14, wh[6])
    c.hline(27, 32, 10, kr[2])   # twin spiral ring binding
    c.hline(27, 32, 11, rd[3])   # red Sunday/month header band
    c.set(28, 13, rd[4])         # holiday column dot
    c.hline(29, 31, 13, st[4])   # weekday grid dots
    c.set(32, 12, kr[1])         # side A-frame gusset shadow

    # (C) Far-Right: Iconic Japanese Blue A4 King-Jim Pipe Binders (x=34..42, y=5..14)
    # Three upright blue ring binders standing side by side (x=34..36, 37..39, 40..42)
    for bx, tag_col in ((34, rd[4]), (37, yl[4]), (40, gr[4])):
        # 2px 3/4 binder top edge (y=5..6)
        c.fill_rect(bx, 5, bx + 2, 6, bl[4])
        c.set(bx + 1, 5, wh[5])  # white paper pages visible inside top
        # Vertical blue spine (y=7..13)
        c.fill_rect(bx, 7, bx + 2, 13, bl[2])
        c.vline(bx, 7, 13, bl[3])
        c.vline(bx + 2, 7, 13, nv[0])
        # White spine label + colored classification square + silver finger hole
        c.fill_rect(bx + 1, 8, bx + 1, 10, wh[6])
        c.set(bx + 1, 10, tag_col)
        c.set(bx + 1, 12, st[5])

    # 5. Foreground Empty Ergonomic Office Swivel Chair Tucked Into Desk (x=12..25, y=15..29, NO person!)
    # Seat cushion front edge peeking slightly ahead of backrest (x=14..23, y=20..22)
    c.fill_rect(14, 20, 23, 22, nv[2])
    # Black T-armrests on left and right (x=12..13 & x=24..25, y=18..22)
    c.fill_rect(12, 18, 13, 19, kr[4])
    c.vline(12, 19, 22, kr[1])
    c.fill_rect(24, 18, 25, 19, kr[3])
    c.vline(25, 19, 22, kr[0])
    # Curved ergonomic dark mesh backrest seen from behind/3/4 top (x=14..23, y=15..23)
    c.fill_rect(14, 15, 23, 23, kr[1])
    c.stroke_rect(14, 15, 23, 23, kr[0])
    c.hline(15, 22, 15, kr[4])  # 2px rounded backrest top rim
    c.hline(15, 22, 16, kr[3])
    # Breathable mesh texture & horizontal lumbar support band across back
    for my in range(17, 22):
        for mx in range(15, 23):
            if (mx + my) % 2 == 0:
                c.set(mx, my, kr[2])
    c.hline(15, 22, 19, kr[3])  # lumbar brace bar
    # Central pneumatic gas lift column (x=18..19, y=24..27)
    c.vline(18, 24, 27, st[4])
    c.vline(19, 24, 27, kr[1])
    # 5-star caster base legs & twin wheels (x=13..24, y=27..29)
    c.hline(14, 23, 27, kr[2])
    c.line(18, 27, 13, 28, kr[3])
    c.line(19, 27, 24, 28, kr[2])
    for wx in (13, 16, 21, 24):
        c.set(wx, 28, kr[1])
        c.set(wx, 29, kr[0])
    c.set(18, 29, kr[0])

    c.save("jp-j11-office-cubicle-pc")


# ==============================================================================
# 4. jp-j11-office-copier-mfp (48x32, 3x2, Class B)
# Boxy white-and-grey Japanese office multifunction laser photocopier with
# paper trays, control screen and document feeder.
# ==============================================================================
def gen_office_copier_mfp() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    gr = P["green"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(8, 26, 42, 30, pv[0], pv[1])

    # 2. Left Protruding Finisher Output Catch Tray (x=4..10, y=12..18)
    c.fill_rect(5, 13, 10, 17, kr[2])
    c.hline(4, 10, 12, kr[3])
    c.vline(4, 12, 16, kr[1])
    c.hline(5, 10, 17, kr[0])
    # Freshly printed white A4 stack resting on left finisher tray
    c.fill_rect(6, 13, 10, 15, wh[6])
    c.hline(6, 10, 15, cw[4])

    # 3. Right Folding Multi-Purpose Bypass Tray (x=39..43, y=14..20)
    c.fill_rect(39, 14, 42, 19, cw[3])
    c.vline(43, 13, 18, cw[4])
    c.hline(39, 43, 13, cw[5])
    c.hline(39, 42, 20, st[1])

    # 4. Main Boxy White-and-Grey Copier Lower Cabinet (x=10..39, y=8..28)
    # 4 heavy black caster wheels & dark base frame at y=28..29
    c.fill_rect(11, 28, 38, 28, kr[1])
    for wx in (12, 18, 31, 36):
        c.fill_rect(wx, 28, wx + 1, 29, kr[0])
        c.set(wx, 28, st[3])

    # Main white/cool-grey front chassis (x=10..39, y=13..27)
    c.fill_rect(10, 13, 39, 27, cw[4])
    c.stroke_rect(10, 13, 39, 27, st[1])
    c.vline(11, 13, 26, wh[6])
    c.vline(38, 13, 26, cw[2])

    # Recessed dark charcoal internal sheet-delivery mouth ("in-body" output cavity, x=12..29, y=11..15)
    c.fill_rect(11, 11, 29, 15, kr[1])
    c.hline(11, 29, 11, kr[0])
    c.hline(12, 29, 15, kr[2])
    # Printed white document resting inside central output mouth!
    c.fill_rect(15, 13, 24, 14, wh[6])
    c.hline(16, 22, 13, gl[5])

    # Front toner/drum service cover panel (x=12..29, y=16..18)
    c.fill_rect(12, 16, 29, 18, wh[5])
    c.hline(12, 29, 16, wh[6])
    c.hline(12, 29, 18, cw[2])
    c.vline(21, 16, 18, cw[3])  # twin door seam
    c.fill_rect(13, 17, 16, 17, bl[3])  # corporate blue brand badge

    # Three stacked A4 / A3 Paper Cassette Drawers (x=12..37, y=19..27)
    for idx, (dy0, dy1, badge_col) in enumerate(((19, 21, bl[4]), (22, 24, gr[4]), (25, 27, yl[4]))):
        c.fill_rect(12, dy0, 37, dy1, wh[5])
        c.hline(12, 37, dy0, wh[6])
        c.hline(12, 37, dy1, cw[2])
        # Dark recessed center grip pocket
        c.fill_rect(22, dy0, 27, dy0 + 1, kr[2])
        c.hline(23, 26, dy0, kr[0])
        # Paper-size tag (A4 / B4 / A3) on left & green paper-level LED on right
        c.fill_rect(14, dy0 + 1, 16, dy0 + 1, badge_col)
        c.set(35, dy0 + 1, gr[4])

    # 5. Scanner Platen Deck & Right Angled Touchscreen Control Console (x=10..42, y=7..12)
    # Left scanner platen overhang above output cavity (x=10..29, y=7..10)
    _draw_top_plane(c, 10, 7, 39, 11, st[1], cw[3], cw[4], wh[5], wh[6], kr[1])

    # Protruding right-front angled LCD operator console (x=30..42, y=8..13)
    c.fill_rect(30, 8, 42, 12, kr[2])
    c.stroke_rect(30, 8, 42, 12, kr[0])
    c.hline(31, 41, 8, st[4])
    # Glowing cyan touchscreen UI (x=31..37, y=9..11)
    c.fill_rect(31, 9, 37, 11, gl[5])
    c.hline(32, 36, 9, gl[6])
    c.set(32, 10, wh[6])
    c.set(35, 10, bl[3])
    # Physical keypad & iconic green START + orange STOP buttons (x=38..41, y=9..11)
    c.set(40, 9, or_[4])   # amber clear/stop key
    c.set(40, 11, gr[4])   # bright green start button
    c.set(39, 10, wh[5])
    c.hline(30, 41, 13, cw[2])  # console underside shadow

    # 6. Top Automatic Document Feeder (ADF) Unit (x=12..37, y=2..8)
    # 5px deep 3/4 white ADF lid on left-center (x=12..27, y=2..7)
    _draw_top_plane(c, 12, 2, 27, 8, st[1], cw[4], wh[5], wh[6], wh[6], cw[2])
    # Sloped grey ADF original-document feed tray extending right (x=27..37, y=3..7)
    c.fill_rect(27, 3, 37, 6, cw[3])
    c.stroke_rect(27, 3, 37, 6, st[1])
    # Crisp white A4 original document loaded into ADF feed slot
    c.fill_rect(28, 4, 35, 5, wh[6])
    c.hline(29, 33, 4, cw[3])  # printed text hint on original
    c.hline(27, 37, 7, cw[5])  # front lip of ADF tray

    c.save("jp-j11-office-copier-mfp")


# ==============================================================================
# 5. jp-j11-office-water-disp (32x48, 2x3, Class A)
# Slim white office bottled water cooler topped with clear blue water jug and
# side paper-cup dispenser.
# ==============================================================================
def gen_office_water_disp() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(6, 42, 27, 46, pv[0], pv[1])

    # 2. Slim White Water Cooler Lower Cabinet (x=7..23, y=15..44)
    # Dark rubber leveling feet at y=44
    c.fill_rect(8, 44, 10, 44, kr[1])
    c.fill_rect(20, 44, 22, 44, kr[0])

    # Main vertical white body (x=7..23, y=21..43)
    for y in range(21, 44):
        for x in range(7, 24):
            if x == 7 or x == 23 or y == 43:
                c.set(x, y, st[1])
            elif x <= 9:
                c.set(x, y, wh[6])
            elif x <= 18:
                c.set(x, y, wh[5])
            elif x <= 21:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, cw[2])

    # 6px deep 3/4 top shoulder platform around bottle collar (x=7..23, y=15..21)
    _draw_top_plane(c, 7, 15, 23, 21, st[1], cw[3], cw[4], wh[5], wh[6], cw[2])
    # Molded dark-blue circular bottle support collar in center of top plane
    c.fill_ellipse(15.0, 17.2, 4.5, 1.8, bl[2])
    c.fill_ellipse(15.0, 17.0, 3.5, 1.2, bl[1])

    # Status indicator strip above tap alcove (y=22)
    c.set(12, 22, rd[4])  # heating LED
    c.set(15, 22, gr[4])  # power ready LED
    c.set(18, 22, bl[4])  # cooling LED

    # Recessed dark dispensing alcove (x=9..21, y=23..32)
    c.fill_rect(9, 23, 21, 32, kr[1])
    c.stroke_rect(9, 23, 21, 32, st[1])
    c.fill_rect(10, 24, 20, 30, st[2])
    c.vline(10, 24, 30, kr[1])  # inner left recess shadow

    # Left RED Hot-Water Tap & Right BLUE Cold-Water Tap (y=24..27)
    c.fill_rect(11, 24, 13, 26, rd[3])
    c.hline(11, 13, 24, rd[4])
    c.set(12, 27, wh[5])  # hot nozzle

    c.fill_rect(17, 24, 19, 26, bl[3])
    c.hline(17, 19, 24, bl[4])
    c.set(18, 27, wh[5])  # cold nozzle
    c.set(18, 28, gl[6])  # tiny cold water droplet gleam

    # Removable slatted grey drip-tray grate at bottom of alcove (x=9..21, y=30..32)
    c.fill_rect(9, 30, 21, 32, st[4])
    c.hline(10, 20, 30, cw[5])
    for gx in range(11, 20, 2):
        c.set(gx, 31, kr[1])
    c.hline(9, 21, 32, st[1])

    # Lower cabinet storage door seam & compressor vent louvers (y=34..42)
    c.hline(8, 22, 34, cw[3])
    for vy in (38, 40, 42):
        c.hline(10, 20, vy, cw[2])

    # 3. Top Clear-Blue 5-Gallon Polycarbonate Water Jug (x=9..21, y=2..17)
    # Inverted neck seated into collar (x=12..18, y=15..17)
    c.fill_rect(12, 15, 18, 17, gl[3])
    c.vline(12, 15, 17, bl[1])
    c.vline(18, 15, 17, bl[1])
    c.vline(13, 15, 16, gl[6])

    # Cylindrical clear blue jug body (x=9..21, y=4..15)
    for y in range(4, 16):
        is_rib = y in (8, 12)
        x_l = 10 if is_rib else 9
        x_r = 20 if is_rib else 21
        for x in range(x_l, x_r + 1):
            if x == x_l or x == x_r:
                col = bl[1]
            elif y == 5:
                # Subtle air pocket above water meniscus inside jug
                col = gl[6] if x <= 14 else cw[5]
            elif y == 6:
                # Crisp curved water meniscus surface ellipse inside jug!
                col = wh[6] if x <= 16 else gl[5]
            else:
                if x <= x_l + 2:
                    col = gl[5]
                elif x <= 16:
                    col = gl[4] if not is_rib else gl[3]
                elif x <= 18:
                    col = bl[4] if not is_rib else bl[3]
                else:
                    col = bl[2]
            c.set(x, y, col)
    # Bright vertical specular glass/plastic highlight bar & rising water bubbles
    c.vline(11, 6, 14, wh[6])
    c.set(15, 13, gl[6])
    c.set(14, 10, wh[6])
    c.set(16, 7, gl[6])
    # Rounded bottom shoulder of jug at y=15
    c.hline(10, 20, 15, bl[2])
    c.set(9, 15, TRANSPARENT)
    c.set(21, 15, TRANSPARENT)
    c.set(10, 15, bl[1])
    c.set(20, 15, bl[1])

    # CRITICAL Class A Cylinder Rule: 5px tall 3/4 Elliptical Top Cap on Jug (y=2..6, NEVER flat band!)
    c.fill_ellipse(15.0, 4.0, 6.0, 2.2, bl[1])
    c.fill_ellipse(15.0, 4.0, 5.0, 1.6, gl[5])
    c.hline(12, 17, 3, gl[6])
    c.hline(13, 16, 4, wh[6])  # molded center handle/dimple highlight on jug crown

    # 4. Side Paper-Cup Dispenser Tube Mounted on Right (x=23..27, y=19..34)
    # Mounting brackets attaching tube to cooler side
    c.set(23, 22, st[2])
    c.set(23, 30, st[2])
    # Translucent vertical cup cylinder (x=24..27, y=20..32)
    c.fill_rect(24, 20, 27, 32, cw[4])
    c.vline(24, 20, 32, st[2])
    c.vline(27, 20, 32, st[1])
    # Visible nested white paper-cup rims inside clear tube
    for cy0 in range(21, 31, 2):
        c.hline(25, 26, cy0, wh[6])
        c.hline(25, 26, cy0 + 1, gl[5])
    # Blue flip-top dust cap ellipse on dispenser (x=24..27, y=19..20)
    c.fill_rect(24, 19, 27, 20, bl[3])
    c.hline(24, 26, 19, bl[5])
    # Bottom dispensing collar & single white paper cup tip peeking out (y=32..34)
    c.hline(24, 27, 32, st[2])
    c.fill_rect(25, 33, 26, 34, wh[6])

    c.save("jp-j11-office-water-disp")


# ==============================================================================
# 6. jp-j11-hotel-front-desk (64x32, 4x2, Class B)
# Unmanned neat Japanese business-hotel wooden reception desk with keycard
# terminal, brass desk bell, city brochure rack and numbered mail slots. NO people!
# ==============================================================================
def gen_hotel_front_desk() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    pk = P["pink"]
    bl = P["blue"]
    rd = P["red"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 26, 61, 30, pv[0], pv[1])

    # 2. Warm Fluted-Walnut Business Hotel Reception Counter Front Body (x=3..60, y=17..28)
    c.fill_rect(3, 17, 60, 28, wd[3])
    c.stroke_rect(3, 17, 60, 28, dw[0])
    # Vertical architectural wood slat fluting across left & right front wings
    for sx in range(5, 59, 2):
        c.vline(sx, 18, 26, cd[4] if sx < 32 else wd[4])
        c.vline(sx + 1, 18, 26, wd[2] if sx < 32 else dw[2])
    # Recessed illuminated central hotel crest plaque on front apron (x=25..38, y=19..25)
    c.fill_rect(25, 19, 38, 25, dw[1])
    c.stroke_rect(25, 19, 38, 25, yl[2])
    c.hline(26, 37, 20, yl[4])  # warm LED cove accent light inside plaque
    # Stylized golden hotel monogram emblem in center
    c.fill_rect(30, 21, 33, 23, yl[4])
    c.set(31, 22, dw[1])
    c.set(32, 21, yl[5])
    # Polished brass toe-kick strip along floor base (y=27)
    c.hline(4, 59, 27, yl[3])
    c.hline(6, 30, 27, yl[4])
    c.hline(3, 60, 28, dw[0])

    # 3. Sleek Cream-Stone & Walnut-Trimmed 3/4 Countertop Slab (x=2..61, y=10..17)
    # 6px top surface + 1px front bevel (y=16) + 1px overhang shadow (y=17)
    _draw_top_plane(c, 2, 10, 61, 17, dw[0], cr[3], kn[4], cr[5], cr[6], dw[1])
    # Dark walnut edge trim framing the stone reception top
    c.hline(3, 60, 10, wd[3])

    # 4. Reception Countertop Fixtures (Unmanned — ZERO people!)
    # (A) Left: Wooden Numbered Mail & Room-Key Pigeonhole Cubby Rack (x=5..22, y=2..13)
    # 3px 3/4 wooden top plane (y=2..4) + front bevel (y=5)
    _draw_top_plane(c, 5, 2, 22, 6, dw[0], wd[3], wd[4], cd[4], cd[5], dw[1])
    c.fill_rect(5, 6, 22, 13, dw[1])
    c.stroke_rect(5, 6, 22, 13, dw[0])
    # 2 rows x 4 columns of numbered room mail/key slots!
    slot_xs = (6, 10, 14, 18)
    for row_idx, sy in enumerate((6, 10)):
        c.hline(6, 21, sy, wd[4])  # shelf divider with tiny brass room-number plates
        for col_idx, sx in enumerate(slot_xs):
            c.vline(sx, 6, 12, wd[3])
            c.set(sx + 1, sy, yl[4])  # tiny gold room number tag (e.g. 201..304)
            # Recessed dark cubby hole (2px tall)
            c.fill_rect(sx + 1, sy + 1, sx + 3, sy + 2, dw[0])
            # White guest mail letters or brass room-key tags inside selected cubbies
            if (row_idx, col_idx) in ((0, 0), (0, 2), (1, 1), (1, 3)):
                c.hline(sx + 1, sx + 2, sy + 2, wh[6])  # crisp white envelope
            elif (row_idx, col_idx) in ((0, 1), (1, 0)):
                c.set(sx + 2, sy + 1, yl[4])  # hanging brass key fob

    # (B) Center-Left: Self Check-In / Staff Keycard Encoder Terminal & Keycards (x=25..36, y=6..14)
    # Angled dark terminal stand & glowing guest check-in screen (x=25..32, y=6..13)
    c.fill_rect(25, 6, 32, 11, kr[1])
    c.stroke_rect(25, 6, 32, 11, kr[0])
    c.hline(26, 31, 6, kr[3])
    c.fill_rect(26, 7, 31, 10, gl[5])
    c.hline(26, 31, 7, bl[3])
    c.hline(27, 30, 9, wh[6])
    c.fill_rect(27, 11, 30, 13, kr[2])
    # Magnetic/RFID room keycard encoder box next to screen (x=33..36, y=10..14)
    c.fill_rect(33, 10, 36, 13, kr[2])
    c.set(34, 10, gr[4])       # glowing green ready LED
    c.fill_rect(34, 11, 35, 12, wh[6])  # white/gold room keycard inserted!
    c.set(35, 12, yl[4])
    # Dark leather check-in desk mat in front (x=25..37, y=13..14)
    c.fill_rect(25, 13, 36, 14, dw[1])
    c.set(35, 13, yl[4])  # brass reception pen

    # (C) Center-Right: Gleaming Brass Reception Call Bell (x=39..43, y=10..14)
    c.hline(39, 43, 13, kr[1])         # black bell base ring
    c.fill_rect(39, 11, 43, 12, yl[4]) # polished gold dome
    c.hline(40, 42, 10, yl[5])
    c.set(40, 11, wh[6])               # bright specular gleam
    c.set(41, 9, st[5])                # top silver strike button

    # (D) Far-Right: Tiered Tokyo City Sightseeing Brochure Rack (x=46..58, y=4..14)
    # 2-tier wooden/acrylic slant stand
    c.fill_rect(46, 5, 58, 13, wd[2])
    c.stroke_rect(46, 5, 58, 13, dw[0])
    c.hline(47, 57, 5, cd[4])
    # Upper row of colorful tourist brochures (y=4..8: pink sakura, blue metro, gold dining)
    c.fill_rect(47, 4, 50, 8, pk[4])
    c.hline(47, 50, 4, pk[5])
    c.fill_rect(51, 4, 54, 8, bl[4])
    c.hline(51, 54, 4, gl[6])
    c.fill_rect(55, 4, 57, 8, yl[4])
    c.hline(55, 57, 4, yl[5])
    # Acrylic front retainer bar across upper tier
    c.hline(47, 57, 8, gl[5])
    # Lower row of brochures (y=8..12: green park map, white English guide, red night map)
    c.fill_rect(47, 9, 50, 12, gr[4])
    c.fill_rect(51, 9, 54, 12, wh[6])
    c.set(52, 10, rd[4])  # Japan red sun dot on guide cover!
    c.fill_rect(55, 9, 57, 12, rd[3])
    # Lower acrylic lip & wood base
    c.hline(47, 57, 12, gl[6])
    c.hline(46, 58, 13, wd[3])

    c.save("jp-j11-hotel-front-desk")


# ==============================================================================
# 7. jp-j11-hotel-single-bed (48x32, 3x2, Class B)
# Compact crisp white-duvet Japanese business-hotel single bed with warm wood
# headboard, reading lamp and folded yukata robe. NO people!
# ==============================================================================
def gen_hotel_single_bed() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    nv = P["navy"]
    mp = P["maple"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 26, 45, 30, pv[0], pv[1])

    # 2. Built-in Japanese Business-Hotel Rear Warm-Wood Headboard Ledge (x=10..38, y=5..11)
    # 4px 3/4 wooden shelf top (y=5..8) + front trim (y=9..10) behind pillow side of bed
    _draw_top_plane(c, 10, 5, 38, 10, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1])
    # Integrated black bedside control strip (alarm digital clock & room dimmer knobs, x=23..32, y=8..10)
    c.fill_rect(23, 8, 32, 9, kr[1])
    c.hline(24, 27, 8, gr[4])  # glowing green digital clock digits
    c.set(29, 8, or_[4])       # master room light switch indicator
    c.set(31, 8, wh[5])        # power outlet

    # 3. Left Warm-Wood Headboard Pillar (x=3..10, y=4..28)
    # 5px deep 3/4 rectangular top plane (y=4..8) + bevel (y=9) + front vertical panel (y=10..28)
    _draw_top_plane(c, 3, 4, 10, 10, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1], grain=True)
    c.fill_rect(3, 10, 10, 28, wd[3])
    c.stroke_rect(3, 10, 10, 28, dw[0])
    c.fill_rect(5, 11, 8, 25, cd[3])
    c.vline(4, 10, 27, cd[5])
    c.fill_rect(4, 28, 7, 29, dw[1])  # left headboard foot

    # 4. Warm Glowing Gooseneck / Sconce Reading Lamp Mounted on Headboard (x=11..17, y=2..9)
    c.fill_rect(11, 7, 13, 8, st[4])  # brushed metal sconce mount
    c.line(12, 6, 13, 3, st[5])       # curved metal arm
    # Conical warm cream/gold lamp shade angled toward pillow (x=13..17, y=2..5)
    c.fill_rect(13, 2, 16, 4, yl[4])
    c.hline(13, 15, 2, yl[5])
    c.set(13, 2, wh[6])
    c.hline(14, 17, 5, yl[5])         # bright warm bulb aperture
    c.set(15, 6, yl[5])               # warm light glow just below shade

    # 5. Compact Single Bed Frame & Crisp White Hotel Duvet (x=10..44, y=10..28)
    # Lower warm-wood bedframe side rail & recessed legs (x=10..44, y=24..29)
    c.fill_rect(10, 24, 44, 27, wd[3])
    c.hline(10, 44, 24, dw[1])
    c.hline(10, 44, 25, cd[4])
    c.hline(10, 44, 27, dw[0])
    c.vline(44, 11, 27, dw[0])
    # Foot-end wooden leg (x=41..43, y=28..29)
    c.fill_rect(41, 28, 43, 29, dw[1])
    c.set(41, 28, wd[3])

    # Wide 11px deep 3/4 Top-Down Crisp White Duvet Surface (x=10..43, y=10..20)
    for y in range(10, 21):
        for x in range(10, 44):
            if y == 10:
                col = cw[2]
            elif x < 21 and y <= 14:
                # Warm golden glow cast from reading lamp across upper-left sheets!
                col = cr_warm = P["cream"][6]
            elif x + y < 48:
                col = wh[6]
            else:
                col = wh[5]
            c.set(x, y, col)
    # Subtle quilted duvet stitching creases across top plane
    for qx in (24, 31):
        c.vline(qx, 11, 19, cw[4])
    c.hline(19, 36, 20, wh[6])  # crisp front top edge highlight of puffed duvet

    # Front vertical overhang skirt of white duvet (x=10..43, y=21..24)
    c.fill_rect(10, 21, 43, 23, cw[4])
    c.hline(10, 36, 21, wh[5])
    c.hline(10, 43, 23, cw[3])
    c.hline(10, 43, 24, cw[1])

    # Turned-back crisp white top sheet cuff near pillow (x=18..20, y=11..23)
    c.vline(19, 11, 20, wh[6])
    c.vline(20, 11, 23, cw[3])

    # Plump White Hotel Pillow Nestled Against Headboard (x=11..18, y=11..19)
    c.fill_rect(11, 11, 18, 19, wh[5])
    c.stroke_rect(11, 11, 18, 19, cw[3])
    c.fill_rect(12, 12, 17, 17, P["cream"][6])  # warm reading-lamp light on pillow crown!
    c.hline(12, 16, 12, wh[6])
    c.hline(12, 17, 18, cw[4])

    # Stylish Dark-Navy Japanese Business-Hotel Foot Bed-Runner Throw (x=37..42, y=10..24)
    c.fill_rect(37, 10, 42, 20, nv[2])
    c.vline(37, 10, 24, nv[0])
    c.vline(42, 10, 24, nv[0])
    # Subtle gold/silver woven diamond thread pattern on top of bed runner
    for ry in range(11, 20, 2):
        c.set(39, ry, nv[4])
        c.set(40, ry + 1, yl[3])
    c.hline(38, 41, 20, nv[4])  # front edge highlight over mattress corner
    c.fill_rect(38, 21, 41, 24, nv[1])  # draped front drop of bed runner

    # Neatly Folded Indigo-and-White Cotton Hotel Yukata Robe + Obi Sash (x=23..33, y=12..18, NO person!)
    # Soft shadow under folded yukata stack
    c.hline(24, 33, 19, cw[3])
    c.vline(34, 13, 18, cw[3])
    # Folded yukata body with traditional indigo-on-white geometric asanoha/kasuri pattern
    for yy in range(12, 19):
        for yx in range(23, 34):
            if yx in (23, 33) or yy in (12, 18):
                c.set(yx, yy, bl[2])
            else:
                pat = wh[6] if (yx + yy) % 2 == 0 else bl[4]
                c.set(yx, yy, pat)
    # V-collar lapel fold detail on left end of folded yukata (x=24..26, y=14..16)
    c.line(24, 13, 26, 15, bl[1])
    c.line(24, 17, 26, 15, bl[1])
    c.set(24, 15, wh[6])
    # Crimson-burgundy woven obi sash neatly banded vertically around center (x=28..29, y=12..18)
    c.fill_rect(28, 12, 29, 18, mp[3])
    c.vline(28, 12, 17, mp[4])
    c.set(28, 15, mp[5])  # folded obi knot highlight

    c.save("jp-j11-hotel-single-bed")


# ==============================================================================
# 8. jp-j11-hotel-luggage-crt (48x32, 3x2, Class B)
# Polished gold-brass arched hotel bellhop luggage trolley on red carpet base
# carrying two wheeled suitcases.
# ==============================================================================
def gen_hotel_luggage_crt() -> None:
    c = Canvas(48, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    ch = P["cha"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(7, 26, 41, 30, pv[0], pv[1])

    # 2. Four Heavy Swivel Caster Wheels (rear pair higher/darker for 3/4 depth)
    # Rear casters peeking at y=25..27
    for rwx in (13, 33):
        c.fill_rect(rwx, 25, rwx + 1, 27, kr[0])
    # Front casters with brass swivel forks at x=10..12 & x=35..37, y=26..29
    for fwx in (10, 35):
        c.hline(fwx, fwx + 2, 26, yl[3])
        c.fill_rect(fwx, 27, fwx + 2, 29, kr[1])
        c.set(fwx + 1, 28, st[4])  # wheel axle hub
        c.hline(fwx, fwx + 2, 29, kr[0])

    # 3. Rear Brass Cage Upright Bars (drawn behind suitcases for true 3D overlap!)
    c.vline(12, 6, 19, yl[2])
    c.vline(35, 6, 19, yl[2])
    # Overhead garment hanging crossbar inside top of arch (x=13..34, y=6)
    c.hline(13, 34, 6, yl[3])
    c.hline(16, 28, 5, yl[4])

    # 4. Thick 3/4 Crimson-Carpeted Luggage Platform Deck (x=8..39, y=19..26)
    # 5px plush red carpet top plane (y=19..23) + brass trim (y=24) + black rubber bumper (y=25..26)
    for y in range(19, 24):
        for x in range(8, 40):
            if x in (8, 39) or y == 19:
                c.set(x, y, mp[0])
            else:
                col = rd[3] if (x + y < 46) else mp[3]
                if (x + y) % 3 == 0:
                    col = rd[2]
                c.set(x, y, col)
    c.hline(9, 38, 23, rd[4])   # carpet front edge bevel
    c.hline(8, 39, 24, yl[4])   # gleaming brass deck molding
    c.set(8, 24, yl[2])
    c.set(39, 24, yl[2])
    c.fill_rect(8, 25, 39, 26, kr[1])  # wrap-around black rubber bumper guard
    c.hline(9, 38, 25, kr[2])
    c.hline(8, 39, 26, kr[0])

    # 5. Two Wheeled Suitcases Resting on the Red Carpet Deck
    # (A) Left: Tall Navy Ribbed Hardshell Spinner Suitcase (x=13..23, y=9..22)
    # Retracted black telescopic pull-handle on top (x=16..20, y=8..9)
    c.hline(16, 20, 8, kr[2])
    c.set(16, 9, st[4])
    c.set(20, 9, st[4])
    # 4px deep 3/4 suitcase top shell (x=13..23, y=9..12)
    _draw_top_plane(c, 13, 9, 23, 13, nv[0], nv[2], nv[3], bl[3], bl[4], nv[1])
    # Ribbed navy hardshell front body (x=13..23, y=13..21)
    c.fill_rect(13, 13, 23, 21, nv[2])
    c.stroke_rect(13, 13, 23, 21, nv[0])
    for rx in (15, 17, 19, 21):
        c.vline(rx, 14, 20, bl[3] if rx <= 17 else nv[3])
    # Silver corner guards & white airport barcode luggage tag hanging from top
    c.set(13, 13, st[5])
    c.set(23, 13, st[4])
    c.fill_rect(14, 12, 15, 14, wh[6])
    c.set(14, 14, rd[4])
    # Mini suitcase spinner wheels resting on red carpet (y=22)
    c.set(14, 22, kr[0])
    c.set(22, 22, kr[0])

    # (B) Right: Vintage Cognac-Tan Leather Belted Wheeled Suitcase (x=25..35, y=12..22)
    # 4px deep 3/4 tan leather top plane (x=25..35, y=12..15)
    _draw_top_plane(c, 25, 12, 35, 16, dw[0], ch[3], ch[4], ch[5], ch[6], ch[2])
    # Top stitched leather handle (x=28..32, y=11..12)
    c.hline(29, 31, 11, dw[1])
    c.set(28, 12, yl[4])
    c.set(32, 12, yl[4])
    # Front cognac leather face with twin vertical belted straps & brass buckles (y=16..21)
    c.fill_rect(25, 16, 35, 21, ch[4])
    c.stroke_rect(25, 16, 35, 21, dw[0])
    c.vline(26, 16, 20, ch[5])
    # Twin vertical dark leather straps + gold buckles at x=27 and x=33
    for bx in (27, 33):
        c.vline(bx, 13, 21, cd[2])
        c.set(bx, 17, yl[5])  # brass buckle
    # Brass corner rivets & mini suitcase wheels
    c.set(25, 16, yl[4])
    c.set(35, 16, yl[3])
    c.set(26, 22, kr[0])
    c.set(34, 22, kr[0])

    # 6. Foreground Polished Gold-Brass Tubular Bellhop Arch Frame (x=9..38, y=2..24)
    # Left & right vertical foreground brass poles (2px tubular shading!)
    for y in range(7, 25):
        c.set(9, y, yl[5] if y < 18 else yl[4])
        c.set(10, y, yl[2])
        c.set(37, y, yl[4])
        c.set(38, y, yl[1])
    # Sweeping curved brass arch crown across y=3..7
    # Outer dark brass outline & bright gold inner tube highlight
    c.hline(14, 33, 3, yl[2])
    c.hline(14, 33, 4, yl[5])
    c.hline(17, 26, 4, wh[6])  # brilliant polished brass specular highlight!
    # Left arch shoulder curve (x=9..14, y=4..7)
    c.line(10, 7, 13, 4, yl[5])
    c.line(9, 7, 13, 3, yl[3])
    c.set(11, 5, wh[6])
    # Right arch shoulder curve (x=34..38, y=4..7)
    c.line(34, 4, 37, 7, yl[4])
    c.line(34, 3, 38, 7, yl[1])
    # Iconic Central Decorative Brass Sphere Finial at Crown Apex (x=22..25, y=1..4)
    c.fill_rect(22, 1, 25, 3, yl[4])
    c.set(23, 1, wh[6])
    c.set(22, 2, yl[5])
    c.set(25, 2, or_[3])
    c.hline(22, 25, 3, yl[3])

    c.save("jp-j11-hotel-luggage-crt")


# ==============================================================================
# 9. jp-j11-elevator-door-lux (48x48, 3x3, Class A)
# Brushed metallic Tokyo office-building twin elevator doors with glowing
# orange floor indicator arrow and call button panel.
# ==============================================================================
def gen_elevator_door_lux() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    sn = P["stone"]
    cn = P["concrete"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 44, 45, 46, pv[0], pv[1])

    # 2. Class A 6px Deep 3/4 Polished Granite Architectural Lintel Cornice (x=3..44, y=2..9)
    _draw_top_plane(c, 3, 2, 44, 9, kr[0], sn[3], cn[4], cn[5], cn[6], sn[1])
    # Subtle brass architectural trim line below cornice overhang
    c.hline(4, 43, 10, yl[3])
    c.hline(6, 28, 10, yl[4])

    # 3. Flanking Dark Granite Portal Pilasters (left x=3..9, right x=36..44, y=10..44)
    # Left pilaster
    for y in range(11, 45):
        for x in range(3, 10):
            if x == 3 or y == 44:
                col = kr[0]
            elif x == 4:
                col = sn[4]
            elif x <= 7:
                col = sn[2] if (x + y * 3) % 7 != 0 else sn[3]
            else:
                col = sn[1]
            c.set(x, y, col)

    # Right wider pilaster (holds the stainless-steel call-button panel)
    for y in range(11, 45):
        for x in range(36, 45):
            if x == 44 or y == 44:
                col = kr[0]
            elif x == 36:
                col = sn[3]
            elif x <= 42:
                col = sn[2] if (x * 3 + y) % 7 != 0 else sn[1]
            else:
                col = sn[0]
            c.set(x, y, col)

    # Warm vertical luxury lobby sconce accent on left pilaster (x=5..7, y=17..22)
    c.fill_rect(5, 17, 7, 22, kr[1])
    c.vline(6, 18, 21, yl[5])
    c.set(6, 17, yl[3])
    c.set(6, 22, yl[3])

    # 4. Overhead Digital Floor-Indicator Transom Bar (x=10..35, y=11..15)
    c.fill_rect(10, 11, 35, 15, kr[0])
    c.stroke_rect(10, 11, 35, 15, st[3])
    c.hline(11, 34, 11, st[5])
    # Dark smoked-glass LED window (x=15..30, y=12..14)
    c.fill_rect(15, 12, 30, 14, kr[0])
    # Glowing orange UP arrow on left (x=18..20, y=12..14)
    c.set(19, 12, yl[5])
    c.hline(18, 20, 13, or_[4])
    c.set(19, 13, yl[5])
    c.set(19, 14, or_[3])
    # Glowing orange floor digit "8" / "7" on right (x=24..26, y=12..14)
    c.hline(24, 26, 12, yl[5])
    c.set(26, 13, or_[4])
    c.set(25, 14, or_[4])

    # 5. Recessed Stainless-Steel Elevator Doorway Jamb & Twin Doors (x=10..35, y=16..43)
    # 2px recessed upper steel soffit & inner jamb reveal showing 3D portal setback!
    c.hline(10, 35, 16, kr[1])
    c.hline(10, 35, 17, st[2])
    c.vline(10, 16, 43, st[2])
    c.vline(35, 16, 43, kr[1])

    # Twin Brushed Stainless-Steel Elevator Doors:
    # Left door leaf: x=11..22, Center dark door-gap seam: x=23, Right door leaf: x=24..34, y=18..42
    for leaf_x1, leaf_x2, bias in ((11, 22, 0), (24, 34, 3)):
        for y in range(18, 43):
            for x in range(leaf_x1, leaf_x2 + 1):
                # Diagonal brushed-metal reflection gradient + fine vertical hairline grain
                diag = (x - leaf_x1) + (y - 18) // 2 + bias
                if diag <= 5:
                    col = cw[5]
                elif diag <= 9:
                    col = st[6]
                elif diag <= 14:
                    col = st[5]
                elif diag <= 18:
                    col = st[4]
                else:
                    col = st[3]
                # Subtle vertical brushed stainless hairline texture
                if (x % 3 == 1) and (y + x) % 5 == 0 and col in (st[5], st[4]):
                    col = st[4] if col == st[5] else st[3]
                c.set(x, y, col)
        # Crisp left specular edge & bottom kick shadow on each door leaf
        c.vline(leaf_x1, 18, 42, wh[6] if bias == 0 else cw[4])
        c.hline(leaf_x1, leaf_x2, 18, st[3])
        c.hline(leaf_x1, leaf_x2, 42, st[2])

    # Sharp vertical center closing gap & rubber safety sensor edge (x=22..24)
    c.vline(22, 18, 42, st[2])
    c.vline(23, 18, 42, kr[0])

    # 6. Grooved Aluminum Elevator Threshold Sill Plate at Floor (x=10..35, y=43..45)
    c.hline(10, 35, 43, cw[5])  # bright metallic sill step top
    c.hline(10, 35, 44, st[3])  # grooved track middle
    for tx in range(11, 35, 3):
        c.set(tx, 44, kr[1])    # sliding door track grooves
    c.hline(9, 36, 45, kr[0])   # sill front bottom edge

    # 7. Brushed Stainless Hall Call-Button Faceplate on Right Pilaster (x=38..42, y=24..34)
    c.fill_rect(38, 24, 42, 34, st[5])
    c.stroke_rect(38, 24, 42, 34, kr[1])
    c.vline(39, 25, 33, cw[5])
    # Mini hall position display window at top of faceplate (x=39..41, y=25..27)
    c.fill_rect(39, 25, 41, 27, kr[0])
    c.set(40, 26, or_[4])
    # Glowing orange UP call button (lit!) at y=29..30
    c.fill_rect(39, 29, 41, 30, or_[4])
    c.set(40, 29, yl[5])
    # Unlit silver DOWN call button at y=32
    c.fill_rect(39, 32, 41, 32, st[3])
    c.set(40, 32, cw[5])

    c.save("jp-j11-elevator-door-lux")


# ==============================================================================
# 10. jp-j11-building-tenant-bd (32x48, 2x3, Class A)
# Backlit Tokyo multi-tenant building lobby directory board showing colorful
# floor-by-floor 1F-6F bar and office strips.
# ==============================================================================
def gen_building_tenant_bd() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    tl = P["teal"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 43, 28, 46, pv[0], pv[1])

    # 2. Class A 6px Deep 3/4 Brushed-Steel & Dark-Anodized Top Cabinet Hood (x=4..27, y=2..8)
    _draw_top_plane(c, 4, 2, 27, 8, kr[0], kr[2], kr[3], st[4], st[5], kr[0])

    # 3. Main Illuminated Zakkyo-Biru Multi-Tenant Totem Frame (x=4..27, y=9..40)
    c.fill_rect(4, 9, 27, 40, kr[1])
    c.stroke_rect(4, 9, 27, 40, kr[0])
    # Brushed stainless vertical side rails (x=5 and x=26)
    c.vline(5, 9, 39, st[5])
    c.vline(26, 9, 39, st[3])

    # Illuminated Building Nameplate Header ("SHINJUKU BLDG", x=6..25, y=10..13)
    c.fill_rect(6, 10, 25, 13, nv[0])
    c.hline(6, 25, 10, yl[3])
    # Gold building crest on left + glowing white/gold typography blocks
    c.fill_rect(7, 11, 9, 12, yl[4])
    c.set(8, 11, yl[5])
    for hx in (11, 13, 15, 17, 20, 22, 24):
        c.vline(hx, 11, 12, wh[6] if hx < 19 else yl[5])

    # 4. Six Backlit Acrylic Floor-by-Floor Tenant Strips (6F down to 1F, y=15..38)
    # Each floor strip is 3px tall (y0..y0+2) separated by a 1px dark aluminum divider!
    # Authentic Tokyo multi-tenant mix:
    #   6F: Magenta/Pink Snack & Lounge ("SNACK 蘭")
    #   5F: Warm Cream/Amber Private Detective & Law Office ("探偵事務所")
    #   4F: Electric Cyan/Blue Jazz & Cocktail Bar ("BAR BLUE")
    #   3F: Crisp White Clinic / Corporate Office ("CLINIC / OFFICE")
    #   2F: Vibrant Orange/Red Izakaya & Karaoke ("居酒屋・カラオケ")
    #   1F: Emerald-Teal Specialty Cafe & Tobacco Stand ("CAFE 1F")
    strips = [
        # (y0, floor_tag_col, bg_lt, bg_md, logo_col, text_col, pattern)
        (15, pk[4], pk[5], pk[4], yl[5], wh[6], (13, 14, 16, 18, 19, 21, 23)),
        (19, yl[5], cr[6], yl[4], rd[3], kr[0], (13, 15, 16, 18, 20, 22, 23)),
        (23, gl[6], gl[5], bl[3], pk[5], wh[6], (13, 14, 16, 17, 19, 21, 23)),
        (27, wh[6], wh[6], cw[4], gr[4], bl[2], (13, 15, 17, 18, 20, 21, 23)),
        (31, or_[5], or_[4], rd[3], yl[5], wh[6], (13, 14, 15, 17, 19, 21, 22)),
        (35, tl[5], tl[5], tl[3], wh[6], kr[0], (13, 15, 16, 18, 20, 22)),
    ]

    for y0, f_col, bg_lt, bg_md, logo_col, txt_col, txt_xs in strips:
        # Left dark floor-number badge ("6F" .. "1F", x=6..9, y=y0..y0+2)
        c.fill_rect(6, y0, 9, y0 + 2, kr[0])
        c.vline(7, y0, y0 + 1, f_col)
        c.set(8, y0 + 1, wh[5])

        # Backlit colored acrylic tenant signboard strip (x=10..25, y=y0..y0+2)
        c.fill_rect(10, y0, 25, y0 + 2, bg_md)
        c.hline(10, 24, y0, bg_lt)  # top internal LED backlight glow

        # Mini shop emblem/icon on left of strip (x=11..12, y=y0+1)
        c.set(11, y0 + 1, logo_col)
        c.set(11, y0 + 2, logo_col)

        # Stylized crisp pixel kanji/katakana tenant lettering across strip
        for tx in txt_xs:
            c.set(tx, y0 + 1, txt_col)
            if tx % 2 == 1:
                c.set(tx, y0 + 2, txt_col)

        # 1px dark horizontal mullion bar below strip
        c.hline(6, 25, y0 + 3, kr[0])

    # 5. Stepped Brushed-Steel Freestanding Pedestal Plinth (x=3..28, y=40..44)
    c.hline(3, 28, 40, cw[5])         # 1px stepped plinth top ledge
    c.set(3, 40, kr[0])
    c.set(28, 40, kr[0])
    c.fill_rect(3, 41, 28, 43, st[3]) # metallic lower skirt
    c.vline(4, 41, 43, st[5])
    c.vline(27, 41, 43, st[2])
    c.vline(3, 41, 44, kr[0])
    c.vline(28, 41, 44, kr[0])
    # Anchor bolts & dark base plate (y=44)
    c.set(6, 42, kr[1])
    c.set(25, 42, kr[1])
    c.hline(3, 28, 44, kr[0])

    c.save("jp-j11-building-tenant-bd")


ITEMS = [
    ("jp-j11-detective-desk", 4, 2, "B"),
    ("jp-j11-detective-case-bd", 3, 2, "A"),
    ("jp-j11-office-cubicle-pc", 3, 2, "B"),
    ("jp-j11-office-copier-mfp", 3, 2, "B"),
    ("jp-j11-office-water-disp", 2, 3, "A"),
    ("jp-j11-hotel-front-desk", 4, 2, "B"),
    ("jp-j11-hotel-single-bed", 3, 2, "B"),
    ("jp-j11-hotel-luggage-crt", 3, 2, "B"),
    ("jp-j11-elevator-door-lux", 3, 3, "A"),
    ("jp-j11-building-tenant-bd", 2, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J11 Downtown Office, Detective Agency & Business Hotel - Batch j11_b07 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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

        short_label = name.replace("jp-j11-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_detective_desk()
    gen_detective_case_bd()
    gen_office_cubicle_pc()
    gen_office_copier_mfp()
    gen_office_water_disp()
    gen_hotel_front_desk()
    gen_hotel_single_bed()
    gen_hotel_luggage_crt()
    gen_elevator_door_lux()
    gen_building_tenant_bd()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
