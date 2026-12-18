#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Akihabara, Otaku, Game Shop, Gacha & Maid Cafe — Batch j10_b07
(오타쿠 원룸·게이밍 방·스트리머 셋업 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned desks, chairs, beds, shelves & studio gear!)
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

    def fill_ring(
        self,
        cx: float,
        cy: float,
        r_out: float,
        r_in: float,
        c: RGBA,
    ) -> None:
        x_min = int(cx - r_out - 1)
        x_max = int(cx + r_out + 1)
        y_min = int(cy - r_out - 1)
        y_max = int(cy + r_out + 1)
        ro2 = r_out * r_out
        ri2 = r_in * r_in
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = x - cx
                dy = y - cy
                d2 = dx * dx + dy * dy
                if ri2 <= d2 <= ro2:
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
# 1. jp-j10-otaku-pc-triple (64x32, 4x2, Class B)
# Wide dark desk with triple glowing monitors, RGB mechanical keyboard,
# condenser mic on boom arm, colorful desktop wallpaper and plush mascot. NO people.
# ==============================================================================
def gen_otaku_pc_triple() -> None:
    c = Canvas(64, 32)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under wide desk legs & right PC tower (x=3..60, y=27..30)
    c.shadow_rect(3, 27, 60, 30, pv[0], pv[1])

    # 2. Desk Under-Structure: Left T-Leg, Back Crossbar, Cable Tray & Right RGB PC Tower
    # Back modesty rail / cable tray shadow in open kneehole (x=13..44, y=22..24)
    c.fill_rect(13, 22, 44, 24, kr[1])
    c.hline(13, 44, 24, kr[0])
    # Subtle RGB underglow strip reflection along back rail
    for gx in range(15, 43, 4):
        c.set(gx, 22, tl[2])
        c.set(gx + 2, 22, pk[2])

    # Left Heavy Steel Gaming Desk Leg (x=5..11, y=22..29)
    c.fill_rect(6, 22, 10, 28, kr[2])
    c.vline(6, 22, 28, kr[0])
    c.vline(7, 22, 27, kr[4])
    c.vline(10, 22, 28, kr[0])
    # Wide foot stabilizer pad
    c.fill_rect(5, 28, 11, 29, kr[1])
    c.hline(6, 10, 28, st[3])

    # Right Under-Desk Tempered-Glass RGB Gaming PC Tower (x=45..58, y=21..29)
    c.fill_rect(45, 21, 58, 29, kr[1])
    c.stroke_rect(45, 21, 58, 29, kr[0])
    c.vline(46, 22, 28, kr[3])
    # Front mesh panel (x=47..50) with dual glowing RGB cooling fans
    c.fill_rect(47, 22, 50, 28, ink[0])
    c.fill_rect(48, 23, 49, 24, tl[5])
    c.set(48, 23, wh[6])
    c.fill_rect(48, 26, 49, 27, pk[4])
    c.set(48, 26, pk[5])
    # Tempered glass side window (x=52..57, y=22..28) showing GPU & RAM RGB bars
    c.fill_rect(52, 22, 57, 28, nv[0])
    c.hline(53, 56, 24, pk[4])  # glowing GPU edge
    c.vline(55, 22, 24, tl[5])  # glowing RAM stick
    c.vline(56, 22, 24, yl[5])
    c.set(53, 27, bl[4])
    c.set(52, 22, gl[5])

    # 3. Class B Deep 3/4 Dark Carbon Gaming Desktop Surface (x=3..60, y=14..21, 8px total)
    _draw_top_plane(c, 3, 14, 60, 21, kr[0], kr[1], kr[2], kr[3], kr[4], kr[0])
    # Glowing front-bevel RGB edge strip along desk lip (y=20)
    for rx in range(5, 59):
        phase = (rx - 5) % 15
        if phase < 5:
            col = tl[4]
        elif phase < 10:
            col = bl[4]
        else:
            col = pk[4]
        c.set(rx, 20, col)
    c.hline(4, 59, 21, kr[0])

    # Extended XL Desk Mat on desktop (x=15..47, y=15..19)
    c.fill_rect(15, 15, 47, 19, ink[0])
    c.stroke_rect(15, 15, 47, 19, pk[3])
    c.hline(16, 30, 15, tl[3])

    # Monitor dual/triple stand base behind deskmat (x=28..35, y=13..15)
    c.fill_rect(29, 13, 34, 15, kr[2])
    c.hline(28, 35, 15, kr[4])

    # 4. Triple Slim-Bezel Flat Gaming Monitors (Class B: 1px slim top/side bezel!)
    # --- Left Monitor (x=5..20, y=3..13): Stream Chat / Discord UI ---
    c.fill_rect(5, 3, 20, 13, kr[1])
    c.stroke_rect(5, 3, 20, 13, kr[0])
    c.hline(6, 19, 3, kr[4])  # 1px slim top rim highlight
    # Screen area (x=6..19, y=4..12)
    c.fill_rect(6, 4, 19, 12, nv[0])
    c.fill_rect(6, 4, 9, 12, nv[1])  # left server/channel sidebar
    for sy in (5, 7, 9, 11):
        c.set(7, sy, tl[5] if sy % 4 == 1 else pk[4])
        c.set(8, sy, nv[3])
    # Chat messages feed
    c.hline(11, 17, 5, tl[4])
    c.hline(11, 18, 7, wh[5])
    c.hline(11, 15, 8, cw[3])
    c.hline(11, 18, 10, pk[4])
    c.hline(11, 16, 11, yl[4])
    # Left monitor neck
    c.fill_rect(11, 13, 13, 14, kr[2])

    # --- Center Main 27-inch Monitor (x=21..42, y=2..13): Vibrant Starry Skyline Wallpaper ---
    c.fill_rect(21, 2, 42, 13, kr[1])
    c.stroke_rect(21, 2, 42, 13, kr[0])
    c.hline(22, 41, 2, kr[4])  # 1px slim top bezel highlight
    # Screen area (x=22..41, y=3..12)
    c.fill_rect(22, 3, 41, 6, bl[2])
    c.fill_rect(22, 7, 41, 9, pk[3])
    c.fill_rect(22, 10, 41, 11, yl[4])
    # Pixel shooting star & glowing moon/crystal tower motif (zero human shapes!)
    c.fill_rect(35, 4, 37, 5, yl[5])
    c.set(36, 4, wh[6])
    c.line(25, 4, 29, 6, wh[6])
    c.set(24, 5, tl[5])
    # Cyber city skyline silhouette across horizon (y=8..11)
    skyline = [(23, 9), (25, 8), (27, 10), (29, 7), (31, 6), (32, 6), (34, 9), (37, 8), (39, 9)]
    for sx, top_y in skyline:
        c.fill_rect(sx, top_y, sx + 1, 11, nv[1])
        c.set(sx, top_y + 1, tl[5] if sx % 2 == 0 else pk[5])
    # Taskbar at y=12
    c.hline(22, 41, 12, nv[0])
    for ix, ic in ((29, tl[5]), (31, yl[5]), (33, pk[4]), (35, gr[4])):
        c.set(ix, 12, ic)
    c.set(31, 13, tl[5])  # power LED

    # --- Right Monitor (x=43..58, y=3..13): OBS Equalizer & Waveform ---
    c.fill_rect(43, 3, 58, 13, kr[1])
    c.stroke_rect(43, 3, 58, 13, kr[0])
    c.hline(44, 57, 3, kr[4])
    c.fill_rect(44, 4, 57, 12, ink[0])
    # Preview viewport box & live badge
    c.fill_rect(45, 5, 51, 8, nv[2])
    c.hline(46, 50, 6, tl[4])
    c.hline(46, 49, 7, pk[4])
    c.fill_rect(53, 5, 56, 6, rd[3])
    c.set(54, 5, wh[6])
    # Audio spectrum bars (y=9..11)
    bars = [(45, 2, gr[4]), (47, 3, gr[5]), (49, 3, yl[4]), (51, 2, tl[5]), (53, 3, pk[4]), (55, 1, tl[4])]
    for bx, bh, bcol in bars:
        c.vline(bx, 12 - bh, 11, bcol)
    c.fill_rect(49, 13, 51, 14, kr[2])

    # 5. Desktop Peripherals: RGB Keyboard, Gaming Mouse, Boom Mic & Mascot Plush
    # RGB TKL Mechanical Keyboard (x=21..37, y=16..18)
    c.fill_rect(21, 16, 37, 18, kr[1])
    c.hline(21, 37, 18, kr[3])
    key_cols = [pk[4], pk[5], yl[4], gr[4], tl[5], bl[4], pk[4], wh[6]]
    for kx in range(22, 37):
        c.set(kx, 16, key_cols[(kx - 22) % len(key_cols)])
        c.set(kx, 17, wh[5] if (kx % 3 == 0) else key_cols[(kx - 20) % len(key_cols)])

    # Wireless RGB Gaming Mouse (x=41..44, y=16..18)
    c.fill_rect(41, 16, 43, 18, kr[2])
    c.set(42, 16, tl[5])
    c.set(42, 18, pk[4])

    # Articulated Studio Boom Arm & Condenser Mic on Left (x=6..15, y=10..18)
    c.fill_rect(6, 16, 8, 18, kr[2])  # desk C-clamp
    c.line(7, 16, 10, 11, kr[3])
    c.line(10, 11, 14, 13, kr[4])
    c.set(10, 11, st[5])  # elbow joint screw
    # Condenser mic capsule + pop filter (x=13..16, y=12..16)
    c.fill_rect(14, 12, 15, 15, st[4])
    c.set(14, 12, st[6])
    c.set(14, 14, rd[4])  # live mic indicator dot
    c.vline(16, 12, 15, kr[1])  # circular pop shield rim

    # Cute Round Pastel Slime-Cat Plush Mascot on Right Corner (x=51..56, y=13..17, NO person!)
    c.set(52, 13, pk[4])  # tiny pointed plush ear
    c.set(55, 13, pk[4])  # tiny pointed plush ear
    c.fill_rect(51, 14, 56, 17, pk[4])
    c.hline(52, 55, 14, pk[5])
    c.fill_rect(52, 15, 55, 17, pk[5])
    c.set(52, 16, nv[1])  # tiny plush bead eye
    c.set(55, 16, nv[1])  # tiny plush bead eye
    c.set(53, 16, wh[6])  # tiny ribbon stitch
    c.hline(51, 56, 18, pk[2])

    # Chilled Energy Drink Can on Coaster (x=9..11, y=15..18)
    c.fill_rect(9, 15, 10, 18, kr[1])
    c.set(9, 15, st[6])
    c.set(10, 15, st[4])
    c.vline(9, 16, 17, gr[5])

    c.save("jp-j10-otaku-pc-triple")


# ==============================================================================
# 2. jp-j10-gaming-chair-rgb (32x32, 2x2, Class B)
# Black-and-crimson ergonomic high-back racing gaming chair on caster wheels.
# NO people.
# ==============================================================================
def gen_gaming_chair_rgb() -> None:
    c = Canvas(32, 32)
    kr = P["kuro"]
    rd = P["red"]
    st = P["steel"]
    wh = P["white"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow oval under 5-star caster base (cx=15.5, cy=28.5)
    c.shadow_oval(15.5, 28.5, 10.5, 2.5, pv[0], pv[1])

    # 2. High-Back Ergonomic Racing Bucket Backrest (x=8..23, y=2..17)
    # Slim 2px contoured top headrest crown (Class B thin upper shell)
    c.hline(11, 20, 2, kr[0])
    c.hline(10, 21, 3, rd[4])
    c.set(10, 3, kr[0])
    c.set(21, 3, kr[0])
    c.hline(12, 19, 3, rd[5])

    # Upper shoulder wings & harness cutouts (y=4..10)
    c.fill_rect(9, 4, 22, 6, kr[2])
    c.fill_rect(8, 7, 23, 12, kr[2])
    # Outer dark outline of bucket wings
    c.vline(9, 4, 6, kr[0])
    c.vline(22, 4, 6, kr[0])
    c.vline(8, 7, 16, kr[0])
    c.vline(23, 7, 16, kr[0])

    # Crimson racing side bolsters along backrest
    c.fill_rect(9, 7, 10, 16, rd[3])
    c.vline(9, 7, 14, rd[4])
    c.fill_rect(21, 7, 22, 16, rd[2])
    c.vline(21, 7, 14, rd[3])

    # Center quilted carbon backrest panel (x=11..20, y=4..16)
    c.fill_rect(11, 4, 20, 16, kr[1])
    for qy in (9, 11, 13):
        c.hline(12, 19, qy, kr[2])

    # Detachable Crimson & Black Neck Headrest Pillow (x=12..19, y=5..7)
    c.fill_rect(12, 5, 19, 7, rd[3])
    c.hline(13, 18, 5, rd[4])
    c.set(15, 6, wh[6])  # embroidered emblem stitch
    c.set(16, 6, wh[5])

    # Racing harness grommet openings (y=8..9)
    c.fill_rect(11, 8, 12, 9, st[3])
    c.set(12, 8, pv[1])
    c.fill_rect(19, 8, 20, 9, st[2])
    c.set(19, 8, pv[1])

    # Ergonomic Crimson Lumbar Cushion at lower back (x=11..20, y=13..16)
    c.fill_rect(11, 13, 20, 16, rd[3])
    c.hline(12, 19, 13, rd[4])
    c.hline(12, 19, 16, rd[1])

    # 3. Left & Right 4D Padded Armrests (x=5..7 and x=24..26, y=14..21)
    # Left armrest 3/4 top pad (y=14..17) + vertical stem (y=18..21)
    c.fill_rect(5, 14, 7, 17, kr[3])
    c.stroke_rect(5, 14, 7, 17, kr[0])
    c.hline(5, 6, 15, kr[5])
    c.vline(6, 18, 21, kr[1])
    c.vline(5, 18, 21, kr[0])
    # Right armrest 3/4 top pad + vertical stem
    c.fill_rect(24, 14, 26, 17, kr[3])
    c.stroke_rect(24, 14, 26, 17, kr[0])
    c.hline(25, 26, 15, kr[4])
    c.vline(25, 18, 21, kr[1])
    c.vline(26, 18, 21, kr[0])

    # 4. Deep 3/4 Bucket Seat Cushion (x=7..24, y=17..23 — 5px top plane + front lip + base!)
    c.fill_rect(7, 17, 24, 22, kr[2])
    c.stroke_rect(7, 17, 24, 23, kr[0])
    # Raised crimson side thigh bolsters in 3/4 top view
    c.fill_rect(8, 17, 10, 21, rd[3])
    c.vline(8, 17, 20, rd[4])
    c.fill_rect(21, 17, 23, 21, rd[2])
    c.vline(21, 17, 20, rd[3])
    # Padded charcoal seat top plane (x=11..20, y=17..21)
    c.fill_rect(11, 17, 20, 20, kr[3])
    c.hline(12, 18, 18, kr[4])
    c.hline(11, 20, 19, kr[2])  # seat seam crease
    # 1px bright crimson/charcoal front edge bolster lip at y=22
    c.hline(8, 10, 22, rd[4])
    c.hline(11, 20, 22, rd[3])
    c.hline(21, 23, 22, rd[2])
    # 1px seat pan underside shadow at y=23
    c.hline(8, 23, 23, ink[0])

    # 5. Central Gas-Lift Cylinder & 5-Star Caster Wheel Base (y=24..30)
    # Tilt mechanism box & telescopic gas cylinder
    c.fill_rect(13, 24, 18, 25, kr[1])
    c.fill_rect(14, 25, 17, 27, st[2])
    c.vline(15, 24, 27, st[4])

    # Rear-left & rear-right legs (higher y=26..27, darker for 3/4 depth)
    c.line(14, 26, 8, 27, kr[2])
    c.line(17, 26, 23, 27, kr[1])
    # Front-left, center-front, and front-right legs with crimson racing accents (y=27..28)
    c.line(14, 27, 7, 28, kr[3])
    c.set(10, 27, rd[3])
    c.line(17, 27, 24, 28, kr[2])
    c.set(21, 27, rd[3])
    c.fill_rect(15, 27, 16, 29, kr[3])
    c.set(15, 28, rd[4])

    # 5 Dual-Wheel Casters (2 rear at y=27..28, 3 front at y=28..30)
    for wx in (8, 23):
        c.fill_rect(wx, 27, wx + 1, 28, kr[0])
        c.set(wx, 27, st[3])
    for wx in (6, 15, 24):
        c.fill_rect(wx, 28, wx + 1, 30, kr[0])
        c.set(wx, 29, st[4])
        c.set(wx + 1, 29, rd[3])

    c.save("jp-j10-gaming-chair-rgb")


# ==============================================================================
# 3. jp-j10-otaku-figure-bed (48x32, 3x2, Class B)
# Cozy Japanese studio bed with pastel character pillow, folded blanket
# and bedside handheld game charger. NO people.
# ==============================================================================
def gen_otaku_figure_bed() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    wh = P["white"]
    pk = P["pink"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadow under single bed & bedside nightstand
    c.shadow_rect(2, 26, 35, 30, pv[0], pv[1])
    c.shadow_rect(36, 26, 45, 30, pv[0], pv[1])

    # 2. Wooden Japanese Studio Single Bed Frame & Headboard (x=3..34, y=5..29)
    # Left Raised Wooden Headboard Shelf (x=3..7, y=5..27) — orthographic 3/4 top ledge + front post
    _draw_top_plane(c, 3, 5, 7, 10, wd[0], cd[3], cd[4], cd[5], cd[6], wd[1])
    c.fill_rect(3, 11, 6, 28, cd[3])
    c.stroke_rect(3, 11, 6, 28, wd[0])
    c.vline(4, 11, 27, cd[5])
    # Tiny collectible mini slime figure perched on top of headboard ledge (x=4..6, y=3..6)
    c.fill_rect(4, 4, 6, 5, tl[4])
    c.set(5, 3, tl[5])
    c.set(4, 5, wh[6])

    # Deep 3/4 Single Mattress Top Sleeping Surface (x=6..34, y=9..21, 13px deep!)
    # Cream fitted sheet visible on left pillow zone (x=6..16, y=9..21)
    c.fill_rect(6, 9, 34, 21, cr[5])
    c.hline(6, 34, 9, wd[1])
    c.hline(7, 16, 10, cr[6])
    c.vline(34, 9, 24, wd[0])

    # Fluffy White Main Sleeping Pillow (x=7..13, y=10..14)
    c.fill_rect(7, 10, 13, 14, wh[5])
    c.hline(8, 12, 10, wh[6])
    c.fill_rect(8, 11, 12, 13, wh[6])
    c.hline(7, 13, 14, wh[3])

    # Cute Pastel Star-Ribbon Anime Mascot Cushion (x=8..14, y=15..20 — NO human!)
    c.fill_rect(8, 15, 14, 20, pk[4])
    c.hline(9, 13, 15, pk[5])
    c.vline(8, 16, 19, pk[5])
    c.hline(8, 14, 20, pk[2])
    # Embroidered yellow star & cyan ribbon motif on cushion
    c.fill_rect(10, 17, 12, 18, yl[5])
    c.set(11, 16, yl[5])
    c.set(9, 18, tl[5])
    c.set(13, 18, tl[5])
    c.set(11, 17, wh[6])

    # Folded Cozy Anime-Patterned Duvet Blanket (x=16..34, y=9..24)
    # Crisp folded-back cream sheet turnover cuff at x=16..18
    c.fill_rect(16, 9, 18, 23, wh[6])
    c.vline(16, 9, 23, cr[3])
    c.vline(18, 10, 22, pk[5])

    # Duvet 3/4 Top Plane (x=19..33, y=9..20) in sky-blue & pastel-pink star quilt
    c.fill_rect(19, 9, 33, 20, bl[4])
    c.hline(19, 33, 9, bl[1])
    c.hline(19, 32, 10, bl[5])
    # Decorative pastel pink stripe band & yellow star motifs on blanket top
    c.fill_rect(25, 10, 28, 20, pk[4])
    c.vline(25, 10, 20, pk[5])
    for sx, sy in ((21, 12), (22, 17), (31, 13), (30, 18)):
        c.set(sx, sy, yl[5])
        c.set(sx + 1, sy, wh[6])
    # 1px bright blanket front fold edge at y=21 + overhanging blanket front skirt (y=22..24)
    c.hline(19, 33, 21, bl[5])
    c.hline(25, 28, 21, pk[5])
    c.fill_rect(19, 22, 33, 24, bl[3])
    c.fill_rect(25, 22, 28, 24, pk[3])
    c.hline(16, 33, 24, bl[1])
    # Exposed cream mattress front face on left of duvet (x=6..15, y=21..24)
    c.hline(6, 15, 21, cr[6])
    c.fill_rect(6, 22, 15, 24, cr[3])
    c.hline(6, 15, 24, cr[2])

    # Lower Cedar Bedframe Rail & Two Under-Bed Storage Drawers (x=6..34, y=25..28)
    c.fill_rect(6, 25, 34, 27, cd[3])
    c.stroke_rect(6, 25, 34, 28, wd[0])
    c.hline(7, 33, 25, cd[5])
    # Twin under-bed drawer faces & recessed pulls
    c.stroke_rect(8, 26, 19, 27, wd[1])
    c.hline(12, 15, 26, cd[6])
    c.stroke_rect(21, 26, 32, 27, wd[1])
    c.hline(25, 28, 26, cd[6])
    # Sturdy corner bed legs at y=28..29
    c.fill_rect(4, 28, 6, 29, wd[1])
    c.fill_rect(32, 28, 34, 29, wd[1])

    # 3. Compact 3/4 Cedar Bedside Nightstand with Charging Handheld Console (x=36..45, y=14..29)
    _draw_top_plane(c, 36, 14, 45, 20, wd[0], cd[3], cd[4], cd[5], cd[6], wd[1])
    # Nightstand front cabinet & drawer (y=21..28)
    c.fill_rect(36, 21, 45, 28, cd[3])
    c.stroke_rect(36, 21, 45, 28, wd[0])
    c.fill_rect(38, 22, 43, 24, cd[4])
    c.hline(40, 41, 23, yl[5])  # brass knob
    c.fill_rect(38, 26, 43, 27, wd[1])  # lower open cubby with manga volume
    c.hline(39, 42, 26, pk[4])
    c.set(37, 29, wd[1])
    c.set(44, 29, wd[1])

    # Docked Portable Handheld Game Console Charging on Nightstand Top (x=37..44, y=11..17)
    # Charging dock cradle
    c.fill_rect(38, 14, 43, 17, kr[1])
    c.hline(38, 43, 14, kr[3])
    c.set(39, 16, gr[5])  # glowing green charge indicator LED!
    # Handheld console screen + cyan left joy-grip & red right joy-grip
    c.fill_rect(37, 11, 38, 14, tl[4])
    c.set(37, 11, tl[5])
    c.fill_rect(39, 11, 42, 14, kr[0])
    c.fill_rect(39, 12, 42, 13, bl[5])  # glowing sleep/charge screen
    c.set(40, 12, wh[6])
    c.fill_rect(43, 11, 44, 14, rd[4])
    c.set(43, 11, rd[5])
    # Coiled USB-C charger cord trailing down nightstand side
    c.set(44, 17, kr[1])
    c.set(44, 18, st[3])

    c.save("jp-j10-otaku-figure-bed")


# ==============================================================================
# 4. jp-j10-otaku-manga-wall (64x48, 4x3, Class A)
# Packed floor-to-ceiling wooden otaku apartment bookcase crammed with
# numbered manga series, Blu-ray box sets and mini figures.
# ==============================================================================
def gen_otaku_manga_wall() -> None:
    c = Canvas(64, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    mp = P["maple"]
    pv = P["pavement"]

    # 1. Ground contact shadow under wide apartment bookcase (x=2..61, y=43..46)
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Wooden Bookcase Top Plane (x=3..60, y=2..9, 8px total!)
    _draw_top_plane(c, 3, 2, 60, 9, wd[0], cd[3], cd[4], cd[5], cd[6], wd[1], grain=True)

    # 3. Main Wooden Bookcase Body & 3 Vertical Bays (x=3..60, y=10..44)
    c.fill_rect(3, 10, 60, 41, dw[1])
    # Outer vertical wooden side frames & twin interior vertical dividers
    for ux, col in (
        (3, wd[0]),
        (4, cd[5]),
        (5, cd[3]),
        (22, cd[4]),
        (23, wd[2]),
        (40, cd[4]),
        (41, wd[2]),
        (58, cd[4]),
        (59, cd[2]),
        (60, wd[0]),
    ):
        c.vline(ux, 10, 44, col)

    # Helper for tight numbered manga tankobon runs
    def draw_manga_run(x1: int, x2: int, y_top: int, y_bot: int, ramp: list[RGBA], num_col: RGBA) -> None:
        for sx in range(x1, x2 + 1):
            c.set(sx, y_top, wh[5])  # top paper block edge
            scol = ramp[4] if (sx - x1) % 2 == 0 else ramp[3]
            c.vline(sx, y_top + 1, y_bot, scol)
            c.set(sx, y_top + 2, wh[6])  # publisher crown tick
            c.set(sx, y_bot - 1, num_col)  # numbered volume spine dot

    # Helper for tiny non-human chibi mecha/mascot figure on stand
    def draw_mini_fig(x: int, y_bot: int, body_c: RGBA, acc_c: RGBA) -> None:
        c.hline(x, x + 2, y_bot, wh[3])  # tiny acrylic disc stand
        c.fill_rect(x, y_bot - 3, x + 2, y_bot - 1, body_c)
        c.set(x + 1, y_bot - 4, acc_c)  # crest/ears
        c.set(x + 1, y_bot - 2, wh[6])

    # --- ROW 1 (y=10..19): Complete Numbered Manga Runs & Collector BD Slipcases ---
    # Bay 1 (x=6..21): 9-vol crimson shonen series + 6-vol sky-blue series
    draw_manga_run(6, 14, 11, 19, rd, yl[5])
    draw_manga_run(15, 21, 12, 19, bl, wh[6])
    # Bay 2 (x=24..39): 7-vol yellow series + Deluxe face-out Blu-ray Collector Box (x=32..38)
    draw_manga_run(24, 30, 11, 19, yl, rd[3])
    c.hline(32, 38, 11, wh[6])
    c.fill_rect(32, 12, 38, 19, nv[2])
    c.vline(32, 12, 19, bl[4])
    c.fill_rect(34, 13, 37, 17, tl[4])
    c.set(35, 14, wh[6])
    c.set(36, 15, pk[4])
    c.hline(33, 38, 18, yl[4])  # gold BD obi band
    # Bay 3 (x=42..57): 8-vol teal manga run + 7-vol pink shojo run
    draw_manga_run(42, 49, 11, 19, tl, wh[6])
    draw_manga_run(50, 57, 11, 19, pk, yl[5])

    # Shelf Ledge 1 (y=20..21)
    c.hline(5, 58, 20, cd[5])
    c.hline(5, 58, 21, wd[2])

    # --- ROW 2 (y=22..30): Blu-ray Cases, Horizontal Overflow Stack & Mini Figures ---
    # Bay 1 (x=6..21): Blue-topped BD cases (x=6..15) + mini mecha figure (x=17..19)
    for bx in range(6, 16):
        c.set(bx, 23, bl[4])  # iconic translucent blue BD case top bar!
        bcol = nv[3] if bx % 2 == 0 else bl[2]
        c.vline(bx, 24, 30, bcol)
        c.set(bx, 26, wh[6])
        c.set(bx, 29, tl[5] if bx % 3 == 0 else pk[4])
    draw_mini_fig(17, 30, tl[4], yl[5])

    # Bay 2 (x=24..39): Two cute mini mascot figures in front + horizontal squeezed manga stack + orange spines
    draw_mini_fig(25, 30, pk[4], wh[6])
    draw_mini_fig(29, 30, bl[4], yl[5])
    # Horizontal flat-stacked overflow manga volumes (x=33..39, y=24..30)
    for hy, hramp in ((24, rd[4]), (26, yl[4]), (28, gr[4]), (30, pk[4])):
        c.hline(33, 39, hy - 1, wh[5])
        c.hline(33, 39, hy, hramp)

    # Bay 3 (x=42..57): Face-out Limited Box Set (x=43..48) + green manga series (x=50..57)
    c.hline(43, 48, 23, wh[6])
    c.fill_rect(43, 24, 48, 30, pk[3])
    c.vline(43, 24, 30, pk[5])
    c.fill_rect(45, 25, 47, 28, yl[5])
    c.set(46, 26, wh[6])
    draw_manga_run(50, 57, 23, 30, gr, yl[5])

    # Shelf Ledge 2 (y=31..32)
    c.hline(5, 58, 31, cd[5])
    c.hline(5, 58, 32, wd[2])

    # --- ROW 3 (y=33..41): Heavy Artbooks, Omnibus Sets & Collector Boxes ---
    # Bay 1 (x=6..21): Tall oversized artbooks & omnibus volumes
    draw_manga_run(6, 12, 33, 41, or_, wh[6])
    draw_manga_run(13, 21, 34, 41, nv, tl[5])
    # Bay 2 (x=24..39): Thick 2px collector box spines (x=24..39)
    box_cols = [rd[3], rd[4], bl[3], bl[4], yl[4], yl[5], tl[3], tl[4]]
    for idx, bx in enumerate(range(24, 40, 2)):
        bc = box_cols[idx % len(box_cols)]
        c.hline(bx, bx + 1, 33, wh[6])
        c.fill_rect(bx, 34, bx + 1, 41, bc)
        c.set(bx, 36, wh[6])
        c.set(bx + 1, 39, yl[5])
    # Bay 3 (x=42..57): Maple & cream light-novel runs
    draw_manga_run(42, 50, 34, 41, mp, yl[5])
    for sx in range(51, 58):
        c.set(sx, 34, wh[6])
        c.vline(sx, 35, 41, cr[5] if sx % 2 == 0 else cr[4])
        c.set(sx, 37, rd[3] if sx % 2 == 0 else bl[3])

    # 4. Stepped-Out Solid Cedar Lower Base Plinth (x=2..61, y=42..45)
    c.hline(2, 61, 42, cd[6])
    c.set(2, 42, wd[0])
    c.set(61, 42, wd[0])
    c.fill_rect(2, 43, 61, 44, cd[3])
    c.stroke_rect(2, 43, 61, 45, wd[0])
    c.hline(4, 59, 44, wd[2])

    c.save("jp-j10-otaku-manga-wall")


# ==============================================================================
# 5. jp-j10-otaku-ita-shelf (48x48, 3x3, Class A)
# Illuminated white otaku oshi-shrine display shelf arranged symmetrically with
# heart-framed character standees, badges, fairy lights and plushies.
# ==============================================================================
def gen_otaku_ita_shelf() -> None:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    yl = P["yellow"]
    cr = P["cream"]
    gl = P["glass"]
    nv = P["navy"]
    pv = P["pavement"]

    # 1. Ground contact shadow under white oshi-shrine cabinet (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Class A Deep 3/4 Boutique White Display Cabinet Top Plane (x=4..43, y=2..9, 8px total!)
    _draw_top_plane(c, 4, 2, 43, 9, cw[0], cw[3], wh[5], wh[6], wh[6], cw[1])
    # Pastel-pink recessed ribbon inlay border on top slab
    c.stroke_rect(7, 4, 40, 6, pk[4])
    c.hline(8, 39, 5, wh[6])

    # 3. Illuminated Symmetrical Shrine Interior Frame (x=4..43, y=10..40)
    # Soft pastel-pink & cool-white backlit interior wall
    c.fill_rect(4, 10, 43, 40, pk[5])
    c.fill_rect(7, 11, 40, 39, wh[5])
    # Crisp white outer frame pillars (x=4..6 and x=41..43)
    for ux, col in ((4, cw[0]), (5, wh[6]), (6, cw[3]), (41, cw[3]), (42, wh[5]), (43, cw[0])):
        c.vline(ux, 10, 40, col)

    # Symmetrical Draped Fairy-Light Garland along Top Valence (y=10..13)
    c.hline(7, 40, 10, cr[5])
    fairy_pts = [
        (8, 11, yl[5]),
        (11, 12, wh[6]),
        (14, 12, pk[4]),
        (17, 11, yl[5]),
        (20, 11, wh[6]),
        (23, 12, yl[5]),
        (24, 12, yl[5]),
        (27, 11, wh[6]),
        (30, 11, yl[5]),
        (33, 12, pk[4]),
        (36, 12, wh[6]),
        (39, 11, yl[5]),
    ]
    for fx, fy, fcol in fairy_pts:
        c.set(fx, fy, fcol)
        c.set_if_empty(fx, fy - 1, cr[4])

    # --- TIER 1 (y=13..21): Main Symmetrical Oshi Heart Altar & Acrylic Standees ---
    # Center Heart-Framed Main Acrylic Shrine Standee (x=19..28, y=13..21, symmetric around x=23.5!)
    # Heart arch top lobes
    c.hline(20, 22, 13, pk[3])
    c.hline(25, 27, 13, pk[3])
    c.fill_rect(19, 14, 28, 18, pk[4])
    c.set(23, 14, pk[2])
    c.set(24, 14, pk[2])
    c.fill_rect(20, 19, 27, 19, pk[3])
    c.hline(21, 26, 20, pk[3])
    # Glowing emblem star/crown centerpiece inside heart frame (stylized merchandise art)
    c.fill_rect(21, 15, 26, 18, wh[6])
    c.fill_rect(22, 15, 25, 17, tl[4])
    c.set(23, 15, yl[5])
    c.set(24, 15, yl[5])
    c.hline(22, 25, 18, pk[4])
    # Clear acrylic pedestal base
    c.hline(20, 27, 21, gl[6])

    # Left & Right Symmetrical Twin Mini Acrylic Standees (x=10..15 and x=32..37, y=15..21)
    for sx1, ac_main, ac_sub in ((10, tl[4], pk[4]), (32, tl[4], pk[4])):
        c.stroke_rect(sx1, 15, sx1 + 5, 20, gl[5])
        c.fill_rect(sx1 + 1, 16, sx1 + 4, 19, ac_main)
        c.set(sx1 + 2, 16, yl[5])
        c.set(sx1 + 3, 18, ac_sub)
        c.hline(sx1, sx1 + 5, 21, gl[6])
    # Symmetric mini glowing votive LED penlight pillars at outer corners (x=8, x=39)
    c.vline(8, 17, 20, pk[4])
    c.set(8, 16, yl[5])
    c.vline(39, 17, 20, pk[4])
    c.set(39, 16, yl[5])

    # Scalloped White Shelf Ledge 1 (y=22..23)
    c.hline(6, 41, 22, wh[6])
    for lx in range(7, 41, 2):
        c.set(lx, 23, pk[4])
        c.set(lx + 1, 23, cw[3])

    # --- TIER 2 (y=24..32): Symmetrical Can-Badge Risers & Center Rosette ---
    # Center Ribboned Heart Rosette Badge (x=21..26, y=25..32)
    c.fill_rect(21, 25, 26, 29, pk[3])
    c.fill_rect(22, 26, 25, 28, yl[5])
    c.set(23, 27, wh[6])
    c.set(24, 27, pk[4])
    # Twin trailing rosette ribbons
    c.vline(22, 30, 32, pk[4])
    c.vline(25, 30, 32, tl[4])

    # Left (x=8..18) & Right (x=29..39) Symmetrical Metallic Tin Badge Grids (2 rows x 3 cols each!)
    badge_pal = [pk[3], tl[4], yl[4], bl[4], tl[3], pk[4]]
    for side_x in (8, 29):
        c.fill_rect(side_x, 25, side_x + 10, 32, cw[3])
        c.hline(side_x, side_x + 10, 25, wh[6])
        for row_i, by in enumerate((26, 29)):
            for col_i in range(3):
                bx = side_x + 1 + col_i * 3
                bcol = badge_pal[(row_i * 3 + col_i) % len(badge_pal)]
                if side_x == 29:
                    bcol = badge_pal[(row_i * 3 + (2 - col_i)) % len(badge_pal)]
                c.fill_rect(bx, by, bx + 1, by + 1, bcol)
                c.set(bx, by, wh[6])  # shiny metallic pin glint
                c.set(bx + 1, by + 1, bcol)

    # Scalloped White Shelf Ledge 2 (y=33..34)
    c.hline(6, 41, 33, wh[6])
    for lx in range(7, 41, 2):
        c.set(lx, 34, pk[4])
        c.set(lx + 1, 34, cw[3])

    # --- TIER 3 (y=35..40): Twin Pastel Mascot Plushies & Center Keepsake Shrine Box ---
    # Left Bunny-Ear Round Pastel Blob Plush (x=9..15, y=35..40, NO human!)
    c.set(10, 35, pk[4])
    c.set(14, 35, pk[4])
    c.fill_rect(9, 36, 15, 40, pk[4])
    c.fill_rect(10, 36, 14, 39, pk[5])
    c.set(11, 38, nv[1])
    c.set(13, 38, nv[1])
    c.set(12, 39, yl[5])  # tiny plush bow

    # Right Cat-Ear Round Pastel Cyan Blob Plush (x=32..38, y=35..40, NO human!)
    c.set(33, 35, tl[4])
    c.set(37, 35, tl[4])
    c.fill_rect(32, 36, 38, 40, tl[4])
    c.fill_rect(33, 36, 37, 39, tl[5])
    c.set(34, 38, nv[1])
    c.set(36, 38, nv[1])
    c.set(35, 39, pk[4])  # tiny plush bow

    # Center Ribboned Keepsake Shrine Box (x=19..28, y=36..40)
    c.fill_rect(19, 36, 28, 40, wh[6])
    c.stroke_rect(19, 36, 28, 40, pk[3])
    c.hline(20, 27, 38, pk[4])
    c.vline(23, 36, 40, pk[4])
    c.vline(24, 36, 40, pk[4])
    c.hline(23, 24, 37, yl[5])

    # 4. Stepped-Out White 3/4 Base Drawer Plinth (x=3..44, y=41..45)
    c.hline(3, 44, 41, wh[6])
    c.set(3, 41, cw[0])
    c.set(44, 41, cw[0])
    c.fill_rect(3, 42, 44, 44, cw[4])
    c.stroke_rect(3, 42, 44, 45, cw[0])
    # Twin symmetrical drawer faces with gold heart knobs
    c.stroke_rect(6, 42, 22, 44, cw[2])
    c.hline(13, 15, 43, yl[5])
    c.stroke_rect(25, 42, 41, 44, cw[2])
    c.hline(32, 34, 43, yl[5])

    c.save("jp-j10-otaku-ita-shelf")


# ==============================================================================
# 6. jp-j10-streamer-ring-light (32x48, 2x3, Class A)
# Tall glowing white ring-light on tripod stand paired with green-screen roll
# and desktop capture camera.
# ==============================================================================
def gen_streamer_ring_light() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    gr = P["green"]
    fl = P["foliage"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadows under rear-right green-screen base & front-left tripod
    c.shadow_rect(13, 38, 30, 42, pv[0], pv[1])
    c.shadow_oval(10.5, 43.5, 8.5, 2.5, pv[0], pv[1])

    # 2. Rear-Right Collapsible Chroma-Key Green-Screen Roll-Up Stand (x=14..29, y=3..41)
    # Center telescopic rear support mast peeking above top bar
    c.fill_rect(21, 2, 22, 4, st[3])
    # Top Aluminum Clamp Bar with 3/4 Top Plane (x=14..29, y=4..7, 4px 3/4 cap!)
    _draw_top_plane(c, 14, 4, 29, 7, kr[0], st[3], st[4], st[5], st[6], kr[1])

    # Taut Chroma-Key Green Screen Sheet (x=15..28, y=8..35)
    for y in range(8, 36):
        for x in range(15, 29):
            if x in (15, 28):
                c.set(x, y, gr[1])
            else:
                # Smooth studio ring-light falloff across chroma-green backdrop
                dist = abs(x - 19) + abs(y - 16) * 0.5
                if dist < 6:
                    col = fl[6]
                elif dist < 12:
                    col = fl[5]
                else:
                    col = gr[4]
                c.set(x, y, col)

    # Weighted Aluminum Floor Roll-Up Cassette Base Housing (x=13..30, y=35..41 — Class A 5px 3/4 top!)
    _draw_top_plane(c, 13, 35, 30, 39, kr[0], st[3], st[4], st[5], st[6], kr[1])
    c.fill_rect(13, 40, 30, 41, kr[2])
    c.stroke_rect(13, 40, 30, 41, kr[0])
    # Swivel stabilizer feet under cassette housing
    c.fill_rect(15, 41, 17, 42, kr[0])
    c.fill_rect(26, 41, 28, 42, kr[0])

    # 3. Front-Left Tall Glowing White LED Ring-Light & Capture Camera on Tripod (cx=10.5, cy=14.5)
    # Outer dark diffuser housing ring (r_out=8.2, r_in=3.8)
    c.fill_ring(10.5, 14.5, 8.2, 3.6, kr[0])
    # Cool cyan/white halo rim
    c.fill_ring(10.5, 14.5, 7.3, 4.3, cw[4])
    # Brilliant pure-white 255-alpha LED diffuser core ring
    c.fill_ring(10.5, 14.5, 6.7, 4.9, wh[6])
    # Subtle warm/cyan dual-temp control knobs at bottom bracket of ring (x=8..13, y=22..24)
    c.fill_rect(8, 22, 13, 24, kr[2])
    c.stroke_rect(8, 22, 13, 24, kr[0])
    c.set(9, 23, tl[5])
    c.set(12, 23, yl[5])

    # Compact Digital Capture Camera Mounted Inside Center of Ring (x=8..13, y=13..16)
    c.vline(10, 17, 19, kr[2])  # ball-head shoe mount post inside bottom of ring
    c.vline(11, 17, 19, st[3])
    c.fill_rect(8, 13, 13, 16, kr[1])
    c.stroke_rect(8, 13, 13, 16, kr[0])
    c.hline(9, 12, 13, kr[4])  # camera top edge highlight
    # Coated glass capture lens in center (x=10..11, y=14..15) + red REC tally LED
    c.fill_rect(10, 14, 11, 15, gl[3])
    c.set(10, 14, gl[6])
    c.set(12, 14, rd[4])  # live recording red tally light!

    # 4. Telescoping Tripod Center Mast & 3/4 Splayed Legs (y=25..45)
    c.fill_rect(10, 25, 11, 39, kr[2])
    c.vline(10, 25, 39, kr[4])
    c.vline(12, 25, 37, kr[0])
    # Yellow/silver flip-lock height clamps
    for cy_lock in (28, 33, 37):
        c.hline(9, 12, cy_lock, kr[0])
        c.set(10, cy_lock, yl[4])

    # Rear tripod leg stepping backward-right (higher y=41, darker)
    c.line(11, 37, 15, 41, kr[1])
    c.fill_rect(15, 41, 16, 42, kr[0])
    # Front-left & front-right tripod legs stepping forward (y=37..44, brighter)
    c.line(10, 37, 3, 44, kr[3])
    c.line(10, 38, 4, 44, kr[1])
    c.fill_rect(2, 44, 4, 45, kr[0])
    c.line(11, 37, 18, 44, kr[3])
    c.line(11, 38, 17, 44, kr[1])
    c.fill_rect(17, 44, 19, 45, kr[0])
    # Center tripod spreader struts
    c.hline(7, 14, 40, st[2])

    c.save("jp-j10-streamer-ring-light")


# ==============================================================================
# 7. jp-j10-retro-crt-corner (48x32, 3x2, Class B)
# Low TV console holding a small boxy CRT monitor wired to three stacked
# vintage consoles and neatly lined game boxes.
# ==============================================================================
def gen_retro_crt_corner() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cn = P["concrete"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    yl = P["yellow"]
    gr = P["green"]
    pk = P["pink"]
    or_ = P["orange"]
    pv = P["pavement"]

    # 1. Ground contact shadow under low wide TV media console (x=2..45, y=27..30)
    c.shadow_rect(2, 27, 45, 30, pv[0], pv[1])

    # 2. Low Wide Walnut/Cedar TV Media Console (x=3..44, y=15..29)
    # Deep 5px 3/4 Console Top Plane (y=15..19) visible around & under CRT and consoles!
    _draw_top_plane(c, 3, 15, 44, 19, wd[0], cd[3], cd[4], cd[5], cd[6], wd[1])

    # Lower Media Console Cabinet Body & Twin Open Cubbies (x=3..44, y=20..28)
    c.fill_rect(3, 20, 44, 28, dw[1])
    c.stroke_rect(3, 20, 44, 28, wd[0])
    for ux, col in ((4, cd[4]), (23, cd[4]), (24, wd[2]), (43, cd[3])):
        c.vline(ux, 20, 27, col)
    c.hline(4, 43, 27, cd[4])
    # Short sturdy console feet at y=29
    c.fill_rect(5, 28, 7, 29, wd[0])
    c.fill_rect(40, 28, 42, 29, wd[0])

    # --- Lower-Left Cubby (x=5..22, y=20..26): Vintage Console #3 (Dark 64-bit Deck + Gamepad) ---
    c.fill_rect(6, 22, 15, 26, nv[1])
    c.hline(6, 15, 22, nv[3])
    c.fill_rect(9, 21, 12, 22, kr[3])  # inserted dark cartridge
    c.set(8, 25, rd[4])  # glowing power LED
    c.set(13, 25, st[4])
    # Coiled grey controller resting beside it (x=17..21, y=24..26)
    c.fill_rect(17, 24, 21, 26, cw[3])
    c.set(18, 25, rd[3])
    c.set(20, 25, bl[3])

    # --- Lower-Right Cubby (x=25..42, y=20..26): Neatly Lined Boxed Retro Game Collection ---
    box_ramps = [rd, yl, bl, gr, pk, tl, or_, nv, rd]
    for idx, gx in enumerate(range(25, 43, 2)):
        br = box_ramps[idx % len(box_ramps)]
        c.hline(gx, gx + 1, 21, wh[6])
        c.fill_rect(gx, 22, gx + 1, 26, br[4])
        c.set(gx, 24, wh[6])
        c.set(gx + 1, 25, yl[5])

    # 3. Boxy 14-Inch Retro CRT Monitor on Left of Console (x=6..24, y=2..17)
    # Chunky 3/4 Boxy CRT Top Casing (y=2..7, 6px total — authentic CRT cube depth!)
    _draw_top_plane(c, 6, 2, 24, 7, kr[0], cn[3], cn[4], cn[5], cn[6], cn[2])
    # Subtle recessed rear vent slots across CRT top housing (low-contrast grey)
    for vx in range(9, 22, 2):
        c.set(vx, 3, cn[2])
    c.hline(8, 22, 4, cn[4])

    # Chunky CRT Front Bezel (x=6..24, y=8..17)
    c.fill_rect(6, 8, 24, 17, cn[4])
    c.stroke_rect(6, 8, 24, 17, kr[0])
    c.vline(7, 8, 16, cn[5])
    # Glowing 4:3 Pixel-Art RPG Title Screen (x=8..20, y=9..15)
    c.fill_rect(8, 9, 20, 12, bl[3])
    c.fill_rect(8, 13, 20, 15, gr[3])
    # Miniature pixel hero castle / sun / title banner on CRT screen
    c.fill_rect(13, 10, 16, 13, wh[5])
    c.set(14, 9, rd[4])
    c.set(15, 9, yl[5])
    c.hline(10, 18, 14, yl[5])
    # Top-left curved glass CRT specular highlight
    c.set(9, 10, wh[6])
    c.set(10, 10, bl[5])
    # Right bezel speaker grille, AV jacks & green power LED (x=21..23)
    c.set(22, 10, kr[1])
    c.set(22, 11, kr[1])
    c.set(22, 13, yl[4])  # yellow composite video jack
    c.set(22, 14, rd[4])  # red audio jack
    c.set(22, 15, gr[5])  # power LED

    # 4. Two Stacked Vintage Consoles Wired on Right of Console Top (x=27..41, y=7..17)
    # Bottom Console in Stack (#1: Grey 16-Bit Super-Famicom Style, x=27..41, y=13..17)
    c.fill_rect(27, 13, 41, 17, cw[3])
    c.stroke_rect(27, 13, 41, 17, kr[0])
    c.hline(28, 40, 14, cw[5])
    c.set(29, 16, rd[4])
    c.set(38, 16, nv[3])
    c.set(39, 16, bl[4])

    # Top Console Stacked Above (#2: Classic Cream-and-Crimson Famicom Style, x=28..40, y=8..13)
    _draw_top_plane(c, 28, 8, 40, 11, kr[0], cr[4], cr[5], cr[6], wh[6], rd[2])
    # Bright yellow RPG cartridge slotted vertically into top slot!
    c.fill_rect(32, 7, 36, 9, yl[4])
    c.hline(32, 36, 7, yl[5])
    c.hline(33, 35, 8, rd[3])
    # Crimson front trim & twin gold controller faceplates
    c.fill_rect(28, 12, 40, 13, rd[3])
    c.stroke_rect(28, 12, 40, 13, kr[0])
    c.set(30, 12, yl[5])
    c.set(38, 12, yl[5])

    # Neat Black AV Cable Wiring Stacked Consoles into CRT Front Jack (x=22..28, y=14..17)
    c.line(27, 16, 24, 17, kr[1])
    c.line(24, 17, 22, 13, kr[1])

    c.save("jp-j10-retro-crt-corner")


# ==============================================================================
# 8. jp-j10-mini-fridge-energy (32x48, 2x3, Class A)
# Compact black glass-door gaming-room mini fridge glowing cool blue inside
# and stocked with green and cyan energy drink cans.
# ==============================================================================
def gen_mini_fridge_energy() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gr = P["green"]
    fl = P["foliage"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground contact shadow under compact gaming mini-fridge (x=4..27, y=42..46)
    c.shadow_rect(4, 42, 27, 46, pv[0], pv[1])

    # 2. Class A Deep 3/4 Matte-Black Mini-Fridge Top Plane (x=5..26, y=5..12, 8px total!)
    _draw_top_plane(c, 5, 5, 26, 12, kr[0], kr[1], kr[2], kr[3], kr[4], kr[0])
    # Subtle textured rubber coaster mat inlay on top surface (keeps 8px slab crisp)
    c.stroke_rect(8, 7, 23, 9, kr[1])
    c.hline(9, 22, 8, kr[3])

    # 3. Matte-Black Glass-Door Fridge Chassis & Digital LED Header (x=5..26, y=13..43)
    c.fill_rect(5, 13, 26, 43, kr[1])
    c.stroke_rect(5, 13, 26, 43, kr[0])
    c.vline(6, 13, 42, kr[3])  # left chamfer highlight
    # Top digital thermostat control bar (y=13..15)
    c.fill_rect(7, 13, 24, 15, kr[2])
    c.fill_rect(13, 14, 18, 14, nv[0])
    c.set(14, 14, tl[5])  # glowing cyan "03°C" LED digits
    c.set(15, 14, wh[6])
    c.set(17, 14, bl[5])
    # Brushed steel vertical door handle recess on right frame (x=24..25, y=22..31)
    c.vline(24, 22, 31, st[4])
    c.vline(25, 22, 31, kr[0])

    # 4. Glowing Cool-Blue Backlit Glass Window & Energy Drink Can Stock (x=8..23, y=16..39)
    c.fill_rect(8, 16, 23, 39, nv[1])
    c.stroke_rect(8, 16, 23, 39, gl[2])
    # Cool electric-blue interior LED side-strip glow along inner walls
    c.vline(9, 17, 38, bl[4])
    c.vline(22, 17, 38, bl[3])
    c.hline(9, 22, 17, gl[5])

    # Helper to draw a crisp 3x5px chilled energy drink can
    def draw_can(cx1: int, cy1: int, body_col: RGBA, stripe_col: RGBA, hi_col: RGBA) -> None:
        c.hline(cx1, cx1 + 2, cy1, st[6])  # silver pull-tab top rim
        c.set(cx1 + 2, cy1, st[4])
        c.fill_rect(cx1, cy1 + 1, cx1 + 2, cy1 + 4, body_col)
        c.vline(cx1 + 1, cy1 + 1, cy1 + 3, stripe_col)  # glowing claw/lightning logo
        c.set(cx1, cy1 + 1, hi_col)

    # --- Shelf 1 (y=18..22): 4 Neon-Green Claw Energy Cans ---
    for cx1 in (10, 13, 16, 19):
        draw_can(cx1, 18, kr[1], fl[5], gr[5])
    c.hline(9, 22, 23, cw[4])  # chrome wire rack 1

    # --- Shelf 2 (y=25..29): 4 Electric-Cyan Cyber Energy Cans ---
    for cx1 in (10, 13, 16, 19):
        draw_can(cx1, 25, bl[2], tl[5], wh[6])
    c.hline(9, 22, 30, cw[4])  # chrome wire rack 2

    # --- Shelf 3 (y=32..36): Mixed Green, Cyan & Pink-Punch Energy Cans ---
    draw_can(10, 32, kr[1], fl[5], gr[5])
    draw_can(13, 32, bl[2], tl[5], wh[6])
    draw_can(16, 32, nv[1], pk[4], pk[5])
    draw_can(19, 32, kr[1], fl[5], gr[5])
    c.hline(9, 22, 37, cw[4])  # bottom shelf plate
    c.hline(9, 22, 38, bl[3])

    # Crisp diagonal glass door reflection streaks (non-obscuring)
    c.line(10, 21, 13, 18, gl[6])
    c.line(18, 36, 21, 33, gl[5])

    # 5. Lower Compressor Kickplate Vents & Leveling Feet (y=40..44)
    c.hline(7, 24, 41, kr[0])
    c.hline(7, 24, 42, kr[2])
    c.fill_rect(6, 44, 8, 44, kr[0])
    c.fill_rect(23, 44, 25, 44, kr[0])

    c.save("jp-j10-mini-fridge-energy")


# ==============================================================================
# 9. jp-j10-sound-foam-wall (48x32, 3x2, Class A)
# Dark charcoal acoustic diamond-foam wall panel accented with a glowing
# cyan/pink pixel lightning neon sign and headset hook.
# ==============================================================================
def gen_sound_foam_wall() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    ap = P["asphalt"]
    nv = P["navy"]
    tl = P["teal"]
    bl = P["blue"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    gl = P["glass"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under acoustic studio wall partition (x=2..45, y=27..30)
    c.shadow_rect(2, 27, 45, 30, pv[0], pv[1])

    # 2. Class A 3/4 Studio Partition Top Cap Molding with LED Bias Strip (x=3..44, y=2..7, 6px!)
    _draw_top_plane(c, 3, 2, 44, 7, kr[0], kr[2], kr[3], st[4], st[5], kr[1])
    # Recessed cyan/pink bias-light channel along top cap center
    c.hline(6, 24, 4, tl[4])
    c.hline(25, 41, 4, pk[4])

    # 3. Sculpted Charcoal Diamond-Pyramid Acoustic Foam Wall Panel (x=3..44, y=8..25)
    c.fill_rect(3, 8, 44, 25, kr[1])
    c.vline(3, 8, 25, kr[0])
    c.vline(4, 8, 25, st[3])
    c.vline(43, 8, 25, st[2])
    c.vline(44, 8, 25, kr[0])

    # 6x6px 3D Charcoal Pyramid Acoustic Wedges across x=5..42, y=8..25 (6 cols x 3 rows)
    for ry in range(8, 26, 6):
        for rx in range(5, 41, 6):
            # Top-left lit wedge slope
            c.fill_rect(rx, ry, rx + 2, ry + 2, kr[3])
            c.set(rx + 1, ry + 1, kr[4])
            # Top-right mid wedge slope
            c.fill_rect(rx + 3, ry, rx + 5, ry + 2, kr[2])
            # Bottom-left mid-dark slope
            c.fill_rect(rx, ry + 3, rx + 2, ry + 5, ap[2])
            # Bottom-right deep shadow slope
            c.fill_rect(rx + 3, ry + 3, rx + 5, ry + 5, kr[1])
            # Crisp dark acoustic groove lines between tiles
            c.hline(rx, rx + 5, ry + 5, kr[0])
            c.vline(rx + 5, ry, ry + 5, kr[0])

    # 4. Glowing Cyan & Pink Pixel Lightning Neon Sign on Left/Center (x=7..28, y=9..24)
    # Ambient pink & cyan neon glow cast onto surrounding charcoal foam wedges
    c.stroke_rect(7, 9, 27, 23, pk[2])
    # Neon Pink Rounded Frame Border (x=8..26, y=10..22)
    c.hline(10, 24, 10, pk[4])
    c.hline(11, 23, 10, pk[5])
    c.hline(10, 24, 22, pk[4])
    c.vline(8, 12, 20, pk[4])
    c.vline(9, 11, 21, pk[5])
    c.vline(26, 12, 20, pk[4])
    c.vline(25, 11, 21, pk[4])
    # Dark acrylic inner neon mount backing
    c.fill_rect(10, 11, 24, 21, nv[0])

    # Vivid Electric-Cyan & White-Hot Pixel Lightning Bolt cutting diagonally across sign!
    # Outer cyan glow halo
    bolt_glow = [
        (18, 9), (19, 9), (20, 9),
        (16, 11), (17, 11), (19, 11),
        (14, 13), (15, 13), (18, 13),
        (13, 15), (14, 15), (15, 15), (16, 15), (17, 15), (18, 15), (19, 15), (20, 15),
        (17, 17), (18, 17), (20, 17),
        (15, 19), (16, 19), (18, 19),
        (14, 21), (15, 21), (16, 21),
        (13, 23), (14, 23),
    ]
    for bx, by in bolt_glow:
        c.set(bx, by, tl[4])
    # Hot white/ice-cyan neon tube core of lightning bolt
    c.line(19, 9, 14, 15, gl[6])
    c.line(20, 9, 15, 15, wh[6])
    c.hline(14, 20, 15, wh[6])
    c.hline(15, 20, 16, tl[5])
    c.line(19, 16, 14, 23, wh[6])
    c.line(20, 16, 15, 22, gl[6])
    # Tiny glowing yellow pixel sparks flanking bolt
    c.set(12, 12, yl[5])
    c.set(22, 19, yl[5])

    # 5. Wall-Mounted Brushed-Aluminum Hook & RGB Gaming Headset on Right (x=31..41, y=10..23)
    # Dark drop-shadow backing behind hanging headset so silhouette pops cleanly off foam
    c.fill_rect(32, 12, 40, 21, ink[0])
    # Brushed steel wall bracket & protruding 3/4 hook arm
    c.fill_rect(35, 10, 37, 12, st[5])
    c.set(35, 10, wh[6])
    c.hline(35, 37, 13, st[3])
    # Hanging RGB Wireless Gaming Headset (NO person!)
    # Padded arch headband (x=32..40, y=11..16) with silver adjustment sliders
    c.hline(34, 38, 11, st[6])
    c.hline(33, 39, 12, st[4])
    c.vline(32, 13, 16, st[5])
    c.vline(40, 13, 16, st[4])
    c.fill_rect(34, 13, 38, 16, kr[1])  # inner foam visible through headband arch
    # Left & Right cushioned earcups with glowing cyan/pink RGB rings (y=16..21)
    c.fill_rect(31, 16, 34, 21, kr[2])
    c.stroke_rect(31, 16, 34, 21, kr[0])
    c.vline(32, 17, 20, tl[5])  # glowing cyan RGB earcup ring
    c.set(32, 18, wh[6])
    c.fill_rect(38, 16, 41, 21, kr[2])
    c.stroke_rect(38, 16, 41, 21, kr[0])
    c.vline(40, 17, 20, pk[4])  # glowing pink RGB earcup ring
    c.set(40, 18, pk[5])
    # Folded-down headset boom mic tip
    c.line(32, 21, 35, 23, st[5])
    c.set(35, 23, rd[4])

    # 6. Stepped-Out Studio Baseboard Plinth & Stabilizer Feet (x=2..45, y=26..29)
    c.hline(2, 45, 26, st[4])
    c.set(2, 26, kr[0])
    c.set(45, 26, kr[0])
    c.fill_rect(2, 27, 45, 28, kr[2])
    c.stroke_rect(2, 27, 45, 28, kr[0])
    c.fill_rect(5, 28, 8, 29, kr[0])
    c.fill_rect(39, 28, 42, 29, kr[0])

    c.save("jp-j10-sound-foam-wall")


# ==============================================================================
# 10. jp-j10-cup-ramen-trash-s (32x32, 2x2, Class B)
# Small overflowing studio deskside trash bin beside stacked instant cup-ramen
# containers and empty energy drink cans.
# ==============================================================================
def gen_cup_ramen_trash_s() -> None:
    c = Canvas(32, 32)
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    tl = P["teal"]
    bl = P["blue"]
    gr = P["green"]
    fl = P["foliage"]
    cd = P["cedar"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadows under trash bin, cup-ramen tower & scattered cans
    c.shadow_oval(11.0, 27.5, 7.5, 2.5, pv[0], pv[1])
    c.shadow_oval(23.0, 27.5, 6.5, 2.5, pv[0], pv[1])

    # 2. Deskside Cylindrical Wastebasket with Elliptical 3/4 Rim (x=5..17, y=9..28)
    # Tapered cylindrical bin body (x=5..17 at top, x=6..16 at bottom)
    for y in range(12, 28):
        inset = 1 if y >= 21 else 0
        x1 = 5 + inset
        x2 = 17 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c.set(x, y, kr[0])
            elif x <= x1 + 2:
                c.set(x, y, kr[4])  # left cylindrical highlight
            elif x <= x1 + 6:
                c.set(x, y, kr[3])
            elif x <= x2 - 2:
                c.set(x, y, kr[2])
            else:
                c.set(x, y, kr[1])
    # Curved bottom rim of bin (y=27..28)
    c.hline(7, 15, 28, kr[0])
    c.hline(7, 15, 27, kr[2])

    # Elliptical 3/4 Open Top Rim of Trash Bin (cx=11.0, cy=11.5, rx=6.5, ry=3.0 — >=6px ellipse!)
    c.fill_ellipse(11.0, 11.5, 6.5, 3.0, kr[0])
    c.fill_ellipse(11.0, 11.5, 5.7, 2.3, kr[4])
    c.fill_ellipse(11.0, 11.7, 4.8, 1.7, ink[0])  # dark open interior

    # Overflowing All-Nighter Trash Inside & Above Rim (y=6..13)
    # Tilted white-and-red empty cup-ramen container poking out top-left (x=6..11, y=6..12)
    c.fill_rect(7, 7, 10, 11, wh[6])
    c.hline(7, 10, 8, rd[3])
    c.hline(7, 10, 10, rd[4])
    c.set(8, 7, cr[4])
    # Wooden disposable chopstick ends sticking up at angle
    c.line(6, 5, 8, 8, cd[5])
    c.line(7, 5, 9, 8, cd[6])
    # Crumpled white tissue / receipt paper balls overflowing center & right
    c.fill_rect(10, 9, 13, 12, wh[5])
    c.set(11, 9, wh[6])
    c.set(12, 11, cw[3])
    # Crushed cyan energy can wedged on right of bin mouth (x=13..15, y=8..11)
    c.fill_rect(13, 8, 15, 11, bl[3])
    c.set(14, 8, st[6])
    c.set(14, 9, tl[5])
    # Front rim lip overlapping front of trash for crisp 3/4 containment!
    c.hline(7, 15, 14, kr[0])
    c.hline(8, 14, 13, kr[5])

    # Small crumpled paper ball spilled on floor at front-left (x=3..5, y=26..28)
    c.fill_rect(3, 26, 5, 28, cw[4])
    c.set(4, 26, wh[6])
    c.set(5, 28, cw[2])

    # 3. Stacked 3-Cup Instant Cup-Ramen Tower Beside Bin (x=19..26, y=12..27)
    # Draw bottom-up with distinct nested cup collars & red/gold cup-noodle bands!
    cup_tiers = [(23, 27), (19, 22), (15, 18)]
    for ty1, ty2 in cup_tiers:
        for y in range(ty1, ty2 + 1):
            for x in range(19, 27):
                if x in (19, 26):
                    c.set(x, y, cw[1])
                elif x <= 21:
                    c.set(x, y, wh[6])
                elif x <= 24:
                    c.set(x, y, wh[5])
                else:
                    c.set(x, y, cw[3])
        # Nested white lip ridge at ty1 and iconic crimson/gold noodle stripe at ty1 + 1
        c.hline(19, 26, ty1, wh[6])
        c.set(26, ty1, cw[2])
        c.hline(20, 25, ty1 + 1, rd[3])
        c.set(21, ty1 + 1, rd[4])
        c.set(23, ty1 + 1, yl[5])
    c.hline(20, 25, 27, cw[1])

    # Top Cup Elliptical 3/4 Open Rim (cx=22.5, cy=14.0, rx=3.8, ry=1.8)
    c.fill_ellipse(22.5, 14.0, 3.8, 1.8, cw[2])
    c.fill_ellipse(22.5, 14.0, 3.0, 1.1, cr[3])  # dried ramen broth ring inside
    c.hline(20, 25, 15, wh[6])
    # Peeled-back silver/red foil lid tab on back-right + wooden chopsticks resting across rim
    c.fill_rect(24, 11, 26, 13, st[5])
    c.set(25, 12, rd[4])
    c.line(18, 12, 26, 13, cd[5])
    c.line(18, 13, 25, 14, cd[4])

    # 4. Empty Energy Drink Cans Beside Cup Stack (1 upright green + 1 tipped cyan)
    # Upright empty neon-green energy can at front-right (x=26..29, y=22..28)
    c.fill_rect(26, 22, 29, 28, kr[1])
    c.stroke_rect(26, 22, 29, 28, kr[0])
    c.hline(26, 29, 22, st[5])
    c.set(27, 22, kr[0])  # opened pull-tab drinking hole
    c.vline(27, 24, 27, fl[5])
    c.set(28, 25, gr[5])

    # Tipped horizontal cyan energy can on floor in front (x=16..21, y=26..29)
    c.fill_rect(16, 26, 21, 29, bl[2])
    c.stroke_rect(16, 26, 21, 29, kr[0])
    c.hline(17, 20, 27, tl[5])
    c.vline(16, 26, 29, st[5])  # silver top end of tipped can
    c.set(16, 27, kr[0])

    c.save("jp-j10-cup-ramen-trash-s")


ITEMS = [
    ("jp-j10-otaku-pc-triple", 4, 2, "B"),
    ("jp-j10-gaming-chair-rgb", 2, 2, "B"),
    ("jp-j10-otaku-figure-bed", 3, 2, "B"),
    ("jp-j10-otaku-manga-wall", 4, 3, "A"),
    ("jp-j10-otaku-ita-shelf", 3, 3, "A"),
    ("jp-j10-streamer-ring-light", 2, 3, "A"),
    ("jp-j10-retro-crt-corner", 3, 2, "B"),
    ("jp-j10-mini-fridge-energy", 2, 3, "A"),
    ("jp-j10-sound-foam-wall", 3, 2, "A"),
    ("jp-j10-cup-ramen-trash-s", 2, 2, "B"),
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
        "J10 Akihabara Otaku Studio, Gaming Room & Streamer Setup - Batch j10_b07 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_otaku_pc_triple()
    gen_gaming_chair_rgb()
    gen_otaku_figure_bed()
    gen_otaku_manga_wall()
    gen_otaku_ita_shelf()
    gen_streamer_ring_light()
    gen_retro_crt_corner()
    gen_mini_fridge_energy()
    gen_sound_foam_wall()
    gen_cup_ramen_trash_s()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
