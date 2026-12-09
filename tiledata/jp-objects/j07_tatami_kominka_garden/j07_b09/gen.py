#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b09
(낡은 고민가·폐가·황혼 괴담 바리에이션 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (creepy-hina-box shows only crimson silk & partial porcelain/gold hairpin hint)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow;
    rotted-tatami-hl is a flat walkable ground decal)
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

    def cobweb_corner(
        self,
        cx: int,
        cy: int,
        dx_sign: int,
        dy_sign: int,
        size: int,
        hi: RGBA,
        lo: RGBA,
    ) -> None:
        """Delicate gossamer pixel cobweb in an orthogonal corner."""
        for r in range(1, size + 1):
            # Radial anchor strands + curved cross-threads
            if r % 2 == 1:
                self.set(cx + dx_sign * r, cy + dy_sign * 1, lo)
                self.set(cx + dx_sign * 1, cy + dy_sign * r, lo)
            diag = max(1, int(round(r * 0.68)))
            self.set(cx + dx_sign * diag, cy + dy_sign * diag, hi if r % 2 == 0 else lo)
        # Curved scalloped web arcs at radii 3 and size-1
        for arc_r in (3, max(4, size - 1)):
            if arc_r <= size:
                steps = arc_r + 1
                for i in range(steps + 1):
                    t = i / max(1, steps)
                    wx = cx + dx_sign * int(round(arc_r * math.cos(t * math.pi * 0.5)))
                    wy = cy + dy_sign * int(round(arc_r * math.sin(t * math.pi * 0.5)))
                    if (i % 2 == 0) or arc_r == size - 1:
                        self.set(wx, wy, hi if i % 2 == 0 else lo)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j07-torn-shoji-door (48x48, 3x3, Class A)
# Creepy abandoned kominka shoji sliding screen door with yellowed torn washi
# paper hanging in ragged tatters across exposed dark wooden lattice panes.
# ==============================================================================
def gen_torn_shoji_door() -> None:
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    cr = P["cream"]
    sl = P["soil"]
    st = P["stone"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    ik = P["ink"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Opaque ground contact shadow under aged kominka doorway sill (y=44..46)
    c.fill_rect(4, 44, 44, 46, asph[0])
    c.hline(3, 45, 45, pv[0])

    # 2. Class A Deep 3/4 Aged Cedar Head Beam / Lintel (鴨居, x=3..44, y=2..9 -> 6px top + lip + eave shadow!)
    c.hline(3, 44, 2, dw[0])
    for y in range(3, 8):
        for x in range(3, 45):
            if x == 3:
                col = dw[1]
            elif x == 44:
                col = dw[0]
            else:
                # Dusty aged wood grain across deep 3/4 top beam
                dust_patch = ((x * 3 + y * 5) % 11 in (0, 1)) and (y <= 5)
                grain = ((x + y * 4) % 9 == 0)
                if dust_patch:
                    col = st[3] if x < 30 else ib[3]
                elif grain:
                    col = dw[2]
                elif y == 3:
                    col = wd[3] if x < 32 else dw[3]
                else:
                    col = wd[4] if (x < 28 and y in (4, 5)) else dw[4]
            c.set(x, y, col)
    # Crisp 1px front bevel lip of lintel (y=8) + dark under-beam shadow (y=9)
    c.hline(3, 44, 8, cd[4])
    c.hline(29, 44, 8, wd[3])
    c.set(3, 8, dw[1])
    c.set(44, 8, dw[0])
    c.hline(4, 43, 9, dw[0])

    # 3. Outer Vertical Timber Pillars (柱, x=4..6 and x=41..43, y=10..44)
    for px1, px2, is_left in ((4, 6, True), (41, 43, False)):
        for y in range(10, 45):
            c.set(px1, y, dw[1] if is_left else dw[2])
            mid_col = wd[3] if (is_left and y < 34) else dw[3]
            if (y % 7 == 0) or y >= 39:  # rising damp near floor
                mid_col = dw[1]
            c.set(px1 + 1, y, mid_col)
            c.set(px2, y, dw[0])

    # 4. Pitch-dark Haunted Room Void Behind the Doorway (x=7..40, y=10..40)
    for y in range(10, 41):
        for x in range(7, 41):
            c.set(x, y, ik[0] if (x + y) % 5 == 0 else kr[0])

    # 5. Two Aged Shoji Sliding Leaves Slightly Unlatched / Jammed Ajar!
    # Left leaf: x=7..22 (16px wide) | Eerie 2px dark ajar gap: x=23..24 | Right leaf: x=25..40 (16px wide)
    # Pane damage map: 0 = yellowed intact, 1 = small puncture hole, 2 = half-torn ragged flap, 3 = ripped wide open!
    left_damage = [
        [0, 1, 2],
        [0, 3, 3],
        [2, 3, 1],
        [1, 2, 0],
    ]
    right_damage = [
        [2, 0, 1],
        [3, 2, 0],
        [3, 3, 2],
        [0, 1, 0],
    ]

    def draw_shoji_leaf(lx1: int, lx2: int, dmg_grid: list[list[int]], shift_y: int) -> None:
        top_y = 10 + shift_y
        bot_y = 40
        # Outer leaf stile & rail border
        c.stroke_rect(lx1, top_y, lx2, bot_y, dw[1])
        c.vline(lx1 + 1, top_y + 1, bot_y - 1, wd[2])
        c.vline(lx2 - 1, top_y + 1, bot_y - 1, dw[2])
        c.hline(lx1 + 1, lx2 - 1, top_y + 1, wd[2])

        # Lower Solid Wooden Kickboard (腰板 / koshita, y=34..39) with damp rot stains
        for y in range(34, 40):
            for x in range(lx1 + 1, lx2):
                if y == 34:
                    col = wd[3]
                elif y == 39:
                    col = dw[0]
                elif x in (lx1 + 1, lx2 - 1):
                    col = dw[1]
                else:
                    mold = (y >= 37 and ((x * 3 + y) % 4 == 0))
                    plank_seam = ((x - lx1) % 5 == 0)
                    if mold or plank_seam:
                        col = dw[1]
                    else:
                        col = wd[2] if x < (lx1 + lx2) // 2 else dw[2]
                c.set(x, y, col)

        # Kumiko Wooden Lattice Pane Grid (3 cols x 4 rows inside x=lx1+2..lx2-2, y=top_y+2..33)
        # Inner width = 12px -> 3 cols of 3px panes + two 1px vertical muntins + outer stiles!
        # Let's place vertical muntins at lx1+5 and lx1+10:
        # Col 0: lx1+2..lx1+4 (3px) | muntin lx1+5 | Col 1: lx1+6..lx1+9 (4px) | muntin lx1+10 | Col 2: lx1+11..lx1+13 (3px)
        col_ranges = [(lx1 + 2, lx1 + 4), (lx1 + 6, lx1 + 9), (lx1 + 11, lx1 + 13)]
        # Horizontal muntins at y = top_y+7, top_y+13, top_y+19
        row_ranges = [
            (top_y + 2, top_y + 6),
            (top_y + 8, top_y + 12),
            (top_y + 14, top_y + 18),
            (top_y + 20, 33),
        ]

        # Draw wooden kumiko lattice bars first (exposed even where paper is ripped away!)
        for mx in (lx1 + 5, lx1 + 10):
            c.vline(mx, top_y + 2, 33, dw[3])
            c.set(mx, top_y + 2, dw[1])
        for hy in (top_y + 7, top_y + 13, top_y + 19):
            c.hline(lx1 + 2, lx2 - 2, hy, dw[3])

        # Paint aged yellowed washi paper & ragged tears per pane
        for r_idx, (py1, py2) in enumerate(row_ranges):
            for c_idx, (px1, px2) in enumerate(col_ranges):
                mode = dmg_grid[r_idx][c_idx]
                pw = px2 - px1 + 1
                ph = py2 - py1 + 1
                for py in range(py1, py2 + 1):
                    for px in range(px1, px2 + 1):
                        rx = px - px1
                        ry = py - py1
                        # Base aged yellowed & water-stained washi tone
                        stain = ((px * 5 + py * 3) % 13 in (0, 1)) or (r_idx == 3 and ry >= ph - 2)
                        if stain:
                            p_col = sw[2] if (px + py) % 2 == 0 else sl[3]
                        elif rx == 0 and ry == 0:
                            p_col = cr[4]
                        elif (px + py) % 4 == 0:
                            p_col = sw[4]
                        else:
                            p_col = cr[3] if r_idx < 2 else sw[3]

                        if mode == 0:
                            c.set(px, py, p_col)
                        elif mode == 1:
                            # Small jagged claw/poke puncture hole in center of pane
                            if (1 <= rx <= pw - 2) and (1 <= ry <= ph - 3):
                                c.set(px, py, kr[0])
                            elif (rx == 1 and ry == ph - 2):
                                c.set(px, py, cr[5])  # curled torn paper lip
                            else:
                                c.set(px, py, p_col)
                        elif mode == 2:
                            # Half-torn pane with diagonal ragged flap hanging down!
                            if (rx + ry >= 3) and not (rx == 0 and ry <= 3):
                                c.set(px, py, kr[0])
                            else:
                                is_tear_edge = (rx + ry == 2) or (rx == 0 and ry == 3)
                                c.set(px, py, cr[5] if is_tear_edge else p_col)
                        else:
                            # Mode 3: Ripped wide open revealing dark void + tiny clinging corner scraps
                            if (rx == 0 and ry == 0) or (rx == pw - 1 and ry == 0):
                                c.set(px, py, sw[3])
                            elif (rx == 0 and ry == 1):
                                c.set(px, py, cr[4])
                            else:
                                c.set(px, py, kr[0])

        # Extra hanging ragged paper streamer strips dangling across lattice bars into lower panes!
        if lx1 < 20:
            # Left leaf hanging torn paper tatters across ripped center
            for tx, ty, tc in (
                (14, 17, cr[5]), (14, 18, sw[4]), (15, 19, cr[4]), (15, 20, sw[3]),
                (19, 18, cr[5]), (18, 19, sw[4]), (18, 20, cr[3]),
                (13, 23, cr[4]), (14, 24, sw[4]), (14, 25, cr[5]),
            ):
                c.set(tx, ty, tc)
        else:
            # Right leaf hanging torn paper tatters near the unlatched dark center gap!
            for tx, ty, tc in (
                (27, 17, cr[5]), (28, 18, sw[4]), (28, 19, cr[4]),
                (27, 24, cr[5]), (27, 25, sw[4]), (28, 26, cr[3]),
                (32, 24, sw[4]), (33, 25, cr[5]), (33, 26, sw[3]),
            ):
                c.set(tx, ty, tc)

    draw_shoji_leaf(7, 22, left_damage, shift_y=0)
    # Right leaf slightly off-track / sagging 1px in worn groove!
    draw_shoji_leaf(25, 40, right_damage, shift_y=1)

    # Dark recessed wooden finger pulls (引手) near the slightly open central gap
    c.vline(21, 24, 26, dw[0])
    c.vline(26, 25, 27, dw[0])

    # 6. 3/4 Aged Wooden Threshold Track Sill (敷居, x=4..43, y=41..44)
    # 2px horizontal grooved track top (y=41..42) + 2px front riser (y=43..44)
    c.hline(7, 40, 41, wd[3])
    c.hline(23, 25, 41, dw[1])  # exposed dark groove at ajar gap
    c.hline(7, 40, 42, cd[4])   # front bevel edge of threshold track
    c.hline(28, 40, 42, wd[3])
    c.hline(4, 43, 43, dw[2])
    c.hline(4, 43, 44, dw[0])

    # Litter of small fallen torn washi scraps resting on the dusty threshold sill!
    for sx, sy, sc in ((15, 41, cr[4]), (16, 42, sw[4]), (28, 41, cr[5]), (29, 41, sw[3])):
        c.set(sx, sy, sc)

    # 7. Dusty gossamer cobwebs in the upper-right & upper-left doorway corners
    c.cobweb_corner(40, 10, -1, 1, 6, cw[3], ib[4])
    c.cobweb_corner(7, 10, 1, 1, 4, ib[5], ib[3])

    c.save("jp-j07-torn-shoji-door")


# ==============================================================================
# 2. jp-j07-rotted-tatami-hl (48x32, 3x2, Class C)
# Walkable decal of water-stained dark rotted tatami mat with frayed straw edges
# torn open to reveal cracked dark subfloor floorboards beneath.
# ==============================================================================
def gen_rotted_tatami_hl() -> None:
    c = Canvas(48, 32)
    sw = P["straw"]
    ms = P["moss"]
    md = P["midori"]
    fs = P["flagstone"]
    sl = P["soil"]
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    ik = P["ink"]
    bk = P["brick"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Flat walkable ground decal matching j07_b08 tatami-mat-spare footprint (x=3..44, y=4..28)
    # 1px crisp dark outer contact rim around decal so it seats cleanly on any tatami floor
    c.hline(4, 44, 28, asph[0])
    c.vline(45, 5, 27, pv[0])

    # Define irregular jagged rot-hole mask in center (cx=24.5, cy=16.0)
    def hole_depth(px: int, py: int) -> float:
        dx = (px - 24.5) / 11.8
        dy = (py - 16.2) / 6.8
        ang = math.atan2(dy, dx)
        jag = (
            0.16 * math.sin(ang * 5.0 + 0.7)
            + 0.11 * math.cos(ang * 9.0 - 0.4)
            + 0.07 * math.sin(px * 1.1 + py * 0.8)
        )
        return (dx * dx + dy * dy) - jag

    # 1. Outer Tatami Mat Body (x=3..44, y=4..27)
    for y in range(4, 28):
        for x in range(3, 45):
            # Border outline of the tatami mat
            if x in (3, 44) or y in (4, 27):
                c.set(x, y, dw[0] if (y == 27 or x == 44) else dw[1])
                continue

            hd = hole_depth(x, y)

            # Top & Bottom Faded Brocade Heri Cloth Borders (畳縁, y=5..6 and y=24..25; y=26 is thin mat edge)
            if y in (5, 6, 24, 25):
                if hd < 0.88:
                    # Heri cloth frayed & rotted through near bottom center!
                    pass
                else:
                    # Faded mildewed dark-emerald heri cloth with faint diamond weave
                    stain = (hd < 1.35) or ((x * 3 + y) % 7 == 0)
                    if stain:
                        col = ms[0] if (x + y) % 2 == 0 else md[0]
                    elif (x + y) % 3 == 0:
                        col = md[2] if y in (5, 24) else ms[2]
                    else:
                        col = md[1]
                    c.set(x, y, col)
                    continue
            elif y == 26:
                # 1px compressed straw mat thickness along front edge (flat walkable 1px lip)
                c.set(x, y, sl[1] if hd < 1.3 else sw[1])
                continue

            # Woven Igusa Rush Tatami Surface with Concentric Water-Rot & Mold Rings
            if hd >= 1.0:
                # Vertical rush reed weave (1px ribbing along x, subtle horizontal stitch rows)
                weave = (y % 2 == 0)
                seam = (x % 4 == 0)
                if hd < 1.32:
                    # Wet black-brown rotting mold ring directly bordering the hole!
                    col = dw[1] if weave else sl[1]
                elif hd < 1.75:
                    # Dark water-stained olive-brown decay halo
                    col = sl[2] if seam else (ms[1] if weave else fs[2])
                else:
                    # Aged damp discolored tatami rush at outer corners (low-contrast ground tones!)
                    damp_spot = ((x * 5 + y * 7) % 17 in (0, 1))
                    if damp_spot:
                        col = fs[2]
                    elif seam:
                        col = ms[2]
                    else:
                        col = sw[2] if (weave and x < 34) else fs[3]
                c.set(x, y, col)

    # 2. Exposed Subfloor Planks (荒床 / aradoko) & Pitch-Dark Crawlspace Abyss Inside the Hole!
    for y in range(7, 26):
        for x in range(10, 39):
            hd = hole_depth(x, y)
            if hd >= 1.0:
                continue

            # Inner 1-2px frayed compressed straw core (畳床 / tatami-doko) overhanging the cavity!
            if hd >= 0.72:
                fray = ((x * 3 + y * 2) % 3)
                if y < 15:
                    # North rim of torn straw core shows 3/4 thickness & bristling straw fibers
                    col = sw[3] if fray == 0 else (sl[3] if fray == 1 else sw[1])
                else:
                    col = sw[2] if fray == 0 else sl[2]
                c.set(x, y, col)
                continue

            # Subfloor wooden planks beneath the torn tatami (horizontal boards 4px tall: y=9..12, 13..16, 17..20, 21..24)
            # Check if North drop-shadow cast by thick rotted tatami mat onto subfloor
            north_shadow = (hole_depth(x, y - 2) >= 0.72) or (hole_depth(x - 1, y - 1) >= 0.72)

            # Snapped / missing subfloor plank chasm in the middle (y=14..17, x=19..29) revealing pitch-dark crawlspace!
            in_chasm = (14 <= y <= 17 and 19 <= x <= 29) or (y == 18 and 22 <= x <= 26)
            # Jagged splintered plank break ends at x=18..19 and x=29..30
            is_splinter_tip = (
                (14 <= y <= 17 and x == 19 and y % 2 == 0)
                or (14 <= y <= 17 and x == 29 and y % 2 == 1)
            )

            if in_chasm and not is_splinter_tip:
                c.set(x, y, ik[0] if (x + y) % 3 == 0 else kr[0])
            elif is_splinter_tip:
                c.set(x, y, wd[3] if y % 2 == 0 else dw[3])
            else:
                plank_seam = (y in (12, 16, 20, 24))
                plank_crack = ((x == 16 and 10 <= y <= 12) or (x == 31 and 18 <= y <= 21))
                if plank_seam or plank_crack or north_shadow:
                    col = dw[0] if (plank_seam or plank_crack) else dw[1]
                else:
                    grain = ((x + y * 2) % 6 == 0)
                    col = dw[2] if grain else (dw[3] if (y % 4 == 1) else wd[2])
                c.set(x, y, col)

    # Rusty iron subfloor nails & stray bristling straw wisps jutting across the dark hole
    for nx, ny in ((15, 11), (32, 15), (17, 19), (30, 19)):
        if hole_depth(nx, ny) < 0.70:
            c.set(nx, ny, bk[3])
    for sx, sy, sc in (
        (18, 10, sw[3]), (22, 9, sw[4]), (27, 10, sl[3]), (14, 15, sw[3]),
        (34, 16, sw[2]), (21, 22, sw[3]), (26, 22, sl[3]),
    ):
        c.set(sx, sy, sc)

    c.save("jp-j07-rotted-tatami-hl")


# ==============================================================================
# 3. jp-j07-abandoned-kotatsu (48x32, 3x2, Class B)
# Desolate faded kotatsu table with askew dusty wooden tabletop, moth-eaten
# quilt sagging to the floor and overturned teacup.
# ==============================================================================
def gen_abandoned_kotatsu() -> None:
    c = Canvas(48, 32)
    kw = P["kawara"]
    ib = P["ibushi"]
    st = P["stone"]
    cw = P["coolwhite"]
    kn = P["kinari"]
    dw = P["darkwood"]
    wd = P["wood"]
    sl = P["soil"]
    cr = P["cream"]
    sw = P["straw"]
    kr = P["kuro"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow under slumped asymmetrical quilt skirt (y=26..30)
    c.shadow_oval(24.0, 27.6, 20.5, 3.3, asph[0], pv[0])

    # 2. Sagging Faded Dusty Indigo-Slate Moth-Eaten Quilt (x=3..44, y=6..29)
    for y in range(6, 30):
        t = (y - 6) / 22.0
        # Slumped, uneven puddle spread on the floor (sags further left & front-right)
        half_w = 14.5 + 6.2 * math.sin(min(1.0, t * 1.15) * math.pi * 0.52)
        cx_row = 23.5 - 0.8 * math.sin(t * 2.4)
        lx = int(round(cx_row - half_w))
        rx = int(round(cx_row + half_w))

        for x in range(lx, rx + 1):
            # Ragged, scalloped sagging floor hem along y=26..29
            hem_sag = int(round(26.8 + 1.4 * math.sin(x * 0.55) + 0.7 * math.cos(x * 1.2)))
            if y > hem_sag:
                continue

            is_edge = (x in (lx, rx)) or (y == 6) or (y == hem_sag)
            if is_edge:
                c.set(x, y, kr[0] if (y == hem_sag or x == rx) else kw[1])
                continue

            # Faded washed-out indigo-grey patchwork/plaid pattern + heavy grey dust film
            dx = x - 23.5
            pleat = math.sin(dx * 0.58 + y * 0.12)
            dust_film = (y <= 19 and (x * 3 + y * 5) % 7 in (0, 1)) or ((x * 7 + y * 3) % 13 == 0)
            faded_stripe = ((x - int(dx * 0.12)) % 7 == 0) or (y % 6 == 0)

            if dust_film:
                col = st[3] if pleat > -0.1 else ib[3]
            elif faded_stripe:
                col = kn[2] if pleat > 0.2 else ib[2]
            else:
                if x < 12 or (y > 20 and pleat > 0.30):
                    col = kw[4] if y < 24 else kw[3]
                elif x > 36 or y <= 19 or pleat < -0.35:
                    col = kw[1] if pleat < -0.5 else kw[2]
                else:
                    col = kw[3]
            c.set(x, y, col)

    # Moth-eaten dark holes chewed into the sagging quilt + torn seam spilling dingy cotton batting!
    moth_holes = [
        (13, 22), (14, 22), (13, 23),
        (21, 24), (22, 24), (22, 25),
        (9, 19), (9, 20),
        (38, 21), (39, 22),
    ]
    for mx, my in moth_holes:
        c.set(mx, my, kr[0])
        if c.get(mx - 1, my)[3] == 255 and c.get(mx - 1, my) != kr[0]:
            c.set(mx - 1, my, kw[1])

    # Torn front-right quilt gash (x=30..35, y=22..26) spilling clumped grey-white cotton wadding!
    c.fill_rect(31, 23, 34, 25, kr[0])
    for wx, wy, wc in (
        (31, 23, cw[3]), (32, 23, cw[4]), (33, 24, cw[3]), (32, 24, st[5]),
        (34, 24, st[4]), (32, 25, cw[2]), (33, 25, st[4]), (35, 25, ib[4]),
    ):
        c.set(wx, wy, wc)

    # 3. Exposed Bare Wooden Heater Lattice Frame Corner (やぐら, x=8..12, y=7..16)
    # Visible on the left because the tabletop is pushed crookedly askew to the right!
    c.fill_rect(8, 8, 12, 15, dw[1])
    c.stroke_rect(8, 8, 12, 15, dw[0])
    c.hline(9, 11, 9, wd[3])     # lattice bar 1
    c.hline(9, 11, 12, wd[2])    # lattice bar 2
    c.vline(10, 9, 14, wd[3])    # vertical frame cross-strut
    c.set(9, 10, kr[0])          # dark hollow under heater frame
    c.set(9, 13, kr[0])

    # 4. Askew Dusty Wooden Kotatsu Tabletop (x=12..39, y=4..18)
    # Displaced off-center to the right (exposing bare heater frame x=8..11 on left) and slightly cocked!
    # Strictly vertical left & right edges (x=12 and x=39), full 12px deep 3/4 horizontal top surface!
    for x in range(12, 40):
        y_off = 0 if x < 22 else (1 if x < 33 else 1)
        ty1 = 4 + (1 if x >= 27 else 0)
        ty2 = 15 + y_off
        fy1 = 16 + y_off

        # Cast drop shadow of askew tabletop onto dusty quilt beneath
        if c.get(x, fy1 + 2)[3] == 255:
            c.set(x, fy1 + 2, kr[0])
        if c.get(x, fy1 + 3)[3] == 255 and x % 2 == 0:
            c.set(x, fy1 + 3, kw[1])

        for y in range(ty1, fy1 + 2):
            if x in (12, 39) or y == ty1 or y == fy1 + 1:
                c.set(x, y, dw[0])
            elif y == fy1:
                # Front vertical slab thickness of tabletop
                c.set(x, y, dw[2] if x < 30 else dw[1])
            elif y == ty2:
                # 1px crisp front bevel edge of tabletop
                c.set(x, y, st[4] if (15 <= x <= 21 or 32 <= x <= 36) else wd[4])
            else:
                # Dusty aged walnut tabletop with organic settled dust blanket & clean dark ghost-ring!
                dist_ghost = math.hypot((x - 18.5) * 0.85, (y - 10.2) * 1.35)
                dust_wave = math.sin(x * 0.45 + y * 0.7) + 0.6 * math.cos(x * 0.3 - y * 0.85)
                if dist_ghost <= 3.1:
                    # Clean dark wood circle left behind where a bowl once rested
                    col = dw[3] if dist_ghost < 2.3 else dw[2]
                elif dust_wave > 0.35:
                    col = st[4] if (dust_wave > 0.95 and x < 28) else st[3]
                elif dust_wave > -0.15:
                    col = ib[3] if (x + y) % 3 == 0 else dw[4]
                else:
                    col = dw[3] if (y % 4 == 0) else wd[3]
                c.set(x, y, col)

    # Inner mitered tabletop frame groove dimly visible under the dust
    c.hline(14, 26, 6, dw[2])
    c.hline(27, 37, 7, dw[2])

    # 5. Overturned Cracked Ceramic Teacup & Dried Dark Tea Spill on Tabletop (x=25..35, y=9..15)
    # Dried dark brown tea stain puddle leading out of the fallen cup mouth (x=24..29, y=11..14)
    for sx, sy, sc in (
        (25, 12, dw[1]), (26, 11, sl[1]), (26, 12, dw[1]), (27, 12, sl[1]),
        (24, 12, sl[2]), (25, 13, sl[1]), (26, 13, sl[2]), (23, 13, sl[2]),
    ):
        c.set(sx, sy, sc)

    # Overturned cylindrical ceramic yunomi teacup lying on its side (x=28..33, y=10..13)
    # Open dark hollow mouth facing left (x=28..29, y=10..12), ceramic body (x=29..32), foot ring right (x=33)
    c.fill_rect(29, 10, 32, 12, cr[4])
    c.hline(29, 32, 10, cr[5])      # sunlit top cylinder curve of fallen cup
    c.hline(29, 32, 12, st[2])      # shaded underside of cup
    c.hline(29, 33, 13, dw[1])      # cup contact shadow on dusty tabletop
    c.set(28, 10, cr[3])            # cup lip top
    c.set(28, 11, kr[0])            # dark hollow interior of overturned cup!
    c.set(28, 12, dw[1])            # cup lip bottom
    c.set(31, 11, dw[2])            # hairline crack on fallen teacup
    c.vline(33, 10, 12, st[3])      # ceramic foot-ring base on right

    # Dusty gossamer cobweb bridging askew right tabletop overhang down to sagging quilt (x=37..42, y=15..22)
    c.line(39, 16, 42, 21, ib[4])
    c.line(37, 18, 41, 22, ib[5])
    c.set(39, 19, cw[3])
    c.set(40, 18, ib[4])

    c.save("jp-j07-abandoned-kotatsu")


# ==============================================================================
# 4. jp-j07-dusty-butsudan (32x48, 2x3, Class A)
# Haunted dusty dark household Buddhist altar with crooked half-open doors,
# tarnished gold interior, leaning white candles, wilted flowers and delicate
# cobweb strands.
# ==============================================================================
def gen_dusty_butsudan() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    ik = P["ink"]
    dw = P["darkwood"]
    wd = P["wood"]
    st = P["stone"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    sw = P["straw"]
    sl = P["soil"]
    ms = P["moss"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow under dark lacquer altar cabinet (y=43..46)
    c.fill_rect(5, 44, 27, 46, asph[0])
    c.hline(4, 28, 45, pv[0])

    # 2. Class A Deep 3/4 Dusty Black-Lacquer Cabinet Roof (x=6..25, y=3..9 -> 6px top + front lip + eave shadow!)
    c.hline(6, 25, 3, kr[0])
    for y in range(4, 9):
        for x in range(6, 26):
            if x == 6:
                col = kr[2]
            elif x == 25:
                col = kr[0]
            else:
                # Organic clumped grey attic dust blanket settled across dark lacquer cabinet crown
                d_val = math.sin(x * 0.42 + y * 0.8) + 0.5 * math.cos(x * 0.7 - y * 0.5)
                if y <= 7 and d_val > -0.25:
                    col = st[4] if (d_val > 0.45 and x < 18) else (ib[4] if d_val > 0.1 else ib[3])
                else:
                    col = kr[3] if x < 16 else kr[2]
            c.set(x, y, col)
    # 1px front cornice lip (y=9) + 1px dark under-cornice shadow (y=10)
    c.hline(5, 26, 9, kr[4])
    c.hline(17, 26, 9, kr[2])
    c.set(5, 9, kr[1])
    c.set(26, 9, kr[0])
    c.hline(6, 25, 10, kr[0])

    # 3. Upper Shrine Compartment Box (x=6..25, y=11..28) & Tarnished Gold Interior (内陣)
    c.fill_rect(6, 11, 25, 28, kr[1])
    c.stroke_rect(6, 11, 25, 28, kr[0])

    # Tarnished, soot-darkened dull-gold shrine interior back alcove (x=8..22, y=12..27)
    for y in range(12, 28):
        for x in range(8, 23):
            soot = (y <= 14) or ((x * 5 + y * 3) % 9 == 0) or (x >= 20)
            if y == 12 or x == 8 or x == 22:
                col = dw[1]
            elif soot:
                col = sw[1] if y < 22 else dw[2]
            elif 12 <= x <= 18 and 14 <= y <= 23:
                col = yl[2] if (x + y) % 3 == 0 else sw[3]
            else:
                col = sw[2] if (x + y) % 2 == 0 else yl[1]
            c.set(x, y, col)

    # Darkened central ihai / honzon scroll niche inside altar (x=13..17, y=14..23)
    c.fill_rect(13, 14, 17, 23, dw[0])
    c.stroke_rect(13, 14, 17, 23, yl[1])
    # Faded vertical spirit tablet / scroll silhouette inside niche (NO human figure — abstract gold tablet)
    c.fill_rect(14, 16, 16, 22, kr[0])
    c.vline(15, 16, 21, yl[2])
    c.hline(14, 16, 22, yl[1])

    # 4. Crooked Half-Open Folding Shrine Doors (扉)
    # Left bifold wing (x=2..7, y=13..30): broken upper hinge makes it sag 2px lower & hang crookedly outward!
    c.fill_rect(2, 13, 6, 30, kr[0])
    c.fill_rect(3, 14, 5, 29, sw[2])  # tarnished gold inner door panel
    c.vline(5, 14, 29, yl[1])
    c.hline(3, 5, 21, dw[1])          # mid door rail
    c.set(4, 15, sw[1])               # soot stain on sagging left door
    c.set(3, 27, sw[1])
    c.set(6, 12, kr[3])               # snapped upper brass hinge pin

    # Right bifold wing (x=20..27, y=11..28): swung half-shut angled inward across right side of shrine!
    # Outer dark-lacquer back face visible at x=21..26 as it folds partly closed
    c.fill_rect(20, 11, 26, 28, kr[0])
    for y in range(12, 28):
        for x in range(21, 26):
            if y == 19:
                col = kr[0]  # middle door rail
            elif x == 21:
                col = yl[1]  # thin sliver of tarnished gold bevel edge catching light
            elif (x + y * 2) % 7 == 0:
                col = ib[3]  # dusty streak on dark lacquer door
            else:
                col = kr[2] if x <= 23 else kr[1]
            c.set(x, y, col)
    # Tarnished brass hinge fittings on right door
    c.set(25, 14, sw[2])
    c.set(25, 25, sw[2])

    # 5. Haunted Offerings on the Altar Shelf (y=19..28):
    # (a) Left tarnished vase (x=8..10, y=24..27) with drooping brown wilted dead flowers (y=20..24)
    c.fill_rect(8, 24, 10, 27, kw := P["kawara"][1])
    c.set(8, 25, P["kawara"][3])
    # Drooping dead brown stems & withered petals hanging down to the left
    c.set(9, 23, ms[1])
    c.set(8, 22, sl[2])
    c.set(7, 23, sl[3])   # wilted drooping flower head 1
    c.set(10, 22, ms[1])
    c.set(11, 21, sl[3])
    c.set(11, 22, sw[2])  # withered dry petal 2

    # (b) Two Leaning Extinguished White Candles with melted wax drips & charred black wicks!
    # Candle 1 leaning rightward (base at x=12, y=26..27 -> tip at x=13, y=21)
    c.hline(11, 13, 27, sw[1])  # tarnished candlestick saucer
    c.set(12, 26, sw[2])
    c.set(12, 25, wh[3])
    c.set(12, 24, wh[4])
    c.set(13, 23, wh[5])
    c.set(13, 22, wh[5])
    c.set(12, 23, wh[3])        # frozen wax drip blob
    c.set(13, 21, kr[0])        # dead charred black candle wick (NO flame!)

    # Candle 2 leaning sharply leftward near half-shut right door (base x=19, y=26..27 -> tip x=17, y=22)
    c.hline(18, 20, 27, sw[1])
    c.set(19, 26, sw[2])
    c.set(19, 25, wh[3])
    c.set(18, 24, wh[4])
    c.set(18, 23, wh[5])
    c.set(17, 22, kr[0])        # dead charred wick

    # (c) Overturned tarnished brass rin bell & striker resting on altar ledge (x=14..16, y=26..27)
    c.set(15, 26, sw[3])
    c.set(16, 26, yl[1])
    c.set(14, 27, dw[2])

    # 6. Lower Altar Table & Drawer Chest Base (須弥壇・下台, x=5..26, y=29..44)
    # 3px 3/4 protruding dusty altar shelf ledge (y=29..31)
    c.hline(5, 26, 29, ib[3])   # grey dust along protruding shelf top
    c.hline(16, 26, 29, kr[3])
    c.hline(5, 26, 30, kr[4])   # 1px front lip of altar ledge
    c.hline(5, 26, 31, kr[0])   # under-ledge shadow
    c.set(5, 29, kr[1])
    c.set(26, 29, kr[0])

    # Lower dark-lacquer cabinet body (x=6..25, y=32..44)
    for y in range(32, 45):
        for x in range(6, 26):
            if x in (6, 25) or y == 44:
                col = kr[0]
            elif y == 42:
                col = kr[2]  # base plinth molding
            else:
                col = kr[1] if x < 19 else kr[0]
            c.set(x, y, col)

    # Twin upper small drawers: left drawer closed (x=8..15, y=33..35),
    # RIGHT DRAWER PULLED CROOKEDLY AJAR (x=16..23, y=34..37) revealing dark gap above!
    c.stroke_rect(8, 33, 15, 35, kr[2])
    c.set(11, 34, sw[2])  # tarnished brass pull
    # Dark open drawer cavity at (16..23, 33..34) + protruding crooked drawer box at (16..24, 34..37)
    c.fill_rect(16, 33, 23, 34, ik[0])
    c.fill_rect(16, 34, 24, 37, kr[2])
    c.hline(16, 24, 34, st[3])  # dusty top rim of pulled-out drawer!
    c.stroke_rect(16, 35, 24, 37, kr[0])
    c.set(20, 36, sw[2])        # drawer pull
    c.set(18, 34, cr[3])        # corner of old yellowed paper peeking inside ajar drawer!

    # Lower double cabinet doors (x=8..23, y=38..41)
    c.stroke_rect(8, 38, 15, 41, kr[2])
    c.stroke_rect(16, 38, 23, 41, kr[1])
    c.set(14, 39, sw[2])
    c.set(17, 39, sw[1])

    # 7. Delicate Silvery Haunted Cobwebs across upper-right crown & drooping left door!
    c.cobweb_corner(25, 11, -1, 1, 6, cw[3], ib[4])
    c.line(2, 13, 6, 9, ib[4])
    c.line(3, 13, 6, 11, cw[3])
    c.cobweb_corner(7, 32, 1, 1, 4, ib[4], ib[3])

    c.save("jp-j07-dusty-butsudan")


# ==============================================================================
# 5. jp-j07-overgrown-koi-pnd (64x48, 4x3, Class A)
# Murky green duckweed-choked abandoned Japanese garden pond with cracked mossy
# boulders, dead reeds and a toppled broken stone lantern cap.
# ==============================================================================
def gen_overgrown_koi_pnd() -> None:
    c = Canvas(64, 48)
    st = P["stone"]
    kw = P["kawara"]
    ib = P["ibushi"]
    fs = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]
    md = P["midori"]
    lw = P["lawn"]
    sw = P["straw"]
    sl = P["soil"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow around perimeter of 4x3 pond boulder ring (cx=32, cy=26)
    c.shadow_oval(32.0, 27.5, 29.0, 17.8, asph[0], pv[0])

    def pond_water_mask(px: int, py: int) -> float:
        dx = (px - 31.8) / 22.5
        dy = (py - 25.0) / 12.2
        ang = math.atan2(dy, dx)
        wob = 0.10 * math.sin(ang * 3.0 + 0.6) + 0.06 * math.cos(ang * 5.0 - 0.5)
        return (dx * dx + dy * dy) - (1.0 + wob)

    # 2. Inner Sunken Wet Stone Basin Wall & Murky Stagnant Duckweed-Choked Water (x=7..56, y=11..39)
    for y in range(11, 40):
        for x in range(7, 57):
            wm = pond_water_mask(x, y)
            if wm > 0.0:
                continue

            # 4px vertical wet inner stone drop-wall along the North bank (3/4 sunken depth!)
            north_wall = pond_water_mask(x, y - 4) > 0.0
            if north_wall:
                is_top_joint = pond_water_mask(x, y - 1) > 0.0
                alga = ((x + y * 2) % 3 == 0)
                if is_top_joint:
                    col = kr[0]
                elif alga:
                    col = ms[0] if y % 2 == 0 else fl[0]
                else:
                    col = kw[0] if (x % 5 == 0) else kw[1]
                c.set(x, y, col)
                continue

            # Stagnant dark swamp water + dense floating green duckweed & algae mats (浮草・アオコ)
            # Organic clumped clusters (2..5px blobs, no noisy 1px checkerboard!)
            blob = (
                math.sin(x * 0.34 + y * 0.52)
                + 0.7 * math.cos(x * 0.22 - y * 0.48)
                + 0.4 * math.sin((x + y) * 0.65)
            )
            near_edge = wm > -0.24
            if near_edge or blob > 0.15:
                # Thick floating duckweed carpet choking the stagnant pond
                if blob > 0.85 and x < 44:
                    col = ms[4] if (x + y) % 3 != 0 else lw[3]
                elif blob > 0.45:
                    col = ms[3] if (x * 2 + y) % 4 != 0 else lw[2]
                else:
                    col = ms[2] if (x + y) % 2 == 0 else fl[2]
            else:
                # Dark murky stagnant water pockets peeking between duckweed mats (ZERO koi!)
                if blob < -0.55:
                    col = fl[0]
                else:
                    col = md[1] if (x + y) % 3 != 0 else ms[1]
            c.set(x, y, col)

    # Decaying curled brown lily pads & dead floating twigs on the open murky water pockets
    dead_pads = [(21.0, 24.5, 3.0, 1.7), (27.5, 29.5, 2.6, 1.5), (18.5, 30.0, 2.2, 1.3)]
    for pcx, pcy, prx, pry in dead_pads:
        for y in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for x in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                dx = (x - pcx) / prx
                dy = (y - pcy) / pry
                if dx * dx + dy * dy <= 1.0 and not (x >= int(pcx) and y == int(round(pcy))):
                    c.set(x, y, sl[1] if (dy > 0.4 or dx > 0.5) else (sw[2] if dx < -0.1 else sl[2]))

    # 3. Helper to Sculpt Cracked, Heavily Moss-Choked 3/4 Perimeter Boulders
    def draw_cracked_boulder(
        bcx: float,
        bcy: float,
        brx: float,
        bry: float,
        front_h: int,
        has_crack: bool = False,
        moss_heavy: bool = True,
    ) -> None:
        def in_top(px: int, py: int) -> bool:
            dx = (px - bcx) / brx
            dy = (py - bcy) / bry
            ang = math.atan2(dy, dx)
            fac = 0.08 * math.cos(ang * 4.0 + bcx)
            return (dx * dx + dy * dy) <= (1.0 + fac)

        x0, x1 = int(bcx - brx - 2), int(bcx + brx + 2)
        y0, y1 = int(bcy - bry - 2), int(bcy + bry + front_h + 2)

        # Chiseled vertical front face of boulder (3..4px tall for strong 3/4 Class A mass!)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not in_top(x, y):
                    hit = 0
                    for k in range(1, front_h + 1):
                        if in_top(x, y - k):
                            hit = k
                            break
                    if hit:
                        bot = (hit == front_h)
                        side = (not in_top(x - 1, y - hit)) or (not in_top(x + 1, y - hit))
                        crack_f = has_crack and (x == int(round(bcx)) and hit <= front_h)
                        if bot or side or crack_f:
                            c.set(x, y, kr[0] if crack_f else st[0])
                        elif moss_heavy and ((x + y) % 3 == 0) and hit == 1:
                            c.set(x, y, ms[1])
                        else:
                            c.set(x, y, st[2] if (x < bcx and hit == 1) else st[1])

        # 3/4 Domed Boulder Crown with Moss Blanket & Fissure Cracks
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not in_top(x, y):
                    continue
                en = not in_top(x, y - 1)
                es = not in_top(x, y + 1)
                ew = not in_top(x - 1, y)
                ee = not in_top(x + 1, y)
                crack_t = has_crack and (
                    (x == int(round(bcx)) and y >= int(bcy - 1))
                    or (x == int(round(bcx - 1)) and y == int(bcy - 1))
                )
                if crack_t:
                    c.set(x, y, kr[0])
                elif en or ew:
                    c.set(x, y, st[1])
                elif ee:
                    c.set(x, y, st[0])
                elif es:
                    c.set(x, y, ms[2] if (moss_heavy and x % 2 == 0) else st[4])
                else:
                    # Creeping moss patches across the upper rock crown
                    m_val = math.sin(x * 0.7 + y * 0.9)
                    if moss_heavy and (y <= bcy + 0.5 or m_val > 0.25):
                        c.set(x, y, ms[3] if (x <= bcx and y <= bcy) else (ms[2] if (x + y) % 2 == 0 else fl[2]))
                    else:
                        c.set(x, y, st[4] if (x <= bcx and y <= bcy) else (st[3] if x <= bcx + 1 else fs[2]))

    # Back & side perimeter boulders (drawn back-to-front so overlapping depth is 100% natural!)
    back_boulders = [
        (24.0, 10.5, 5.5, 3.0, 3, True, True),
        (34.5, 10.0, 6.0, 3.0, 3, False, True),
        (45.0, 11.5, 5.5, 3.0, 3, True, True),
        (14.5, 13.0, 5.2, 3.0, 3, False, True),
        (53.0, 15.5, 4.8, 3.0, 3, False, True),
        (8.5, 18.5, 4.6, 3.2, 3, True, True),
        (56.5, 22.0, 4.5, 3.2, 3, True, True),
        (7.5, 26.0, 4.6, 3.2, 3, False, True),
        (55.5, 29.0, 4.8, 3.2, 3, False, True),
    ]
    for b_args in back_boulders:
        draw_cracked_boulder(*b_args)

    # 4. Toppled, Broken Granite Stone Lantern Pagoda Cap (笠 / kasa) Half-Submerged in Pond!
    # Located in the right-center murky water (cx=40.5, cy=26.5): tilted mossy stone roof cap + cracked finial!
    # Submerged dark algae reflection/ring around the sunken stone cap (x=33..48, y=24..33)
    for y in range(25, 34):
        for x in range(33, 49):
            dx = (x - 40.5) / 7.5
            dy = (y - 29.0) / 3.8
            if 0.72 <= dx * dx + dy * dy <= 1.12:
                c.set(x, y, fl[0] if (x + y) % 2 == 0 else ms[1])

    # Broken fallen cylindrical lantern pillar fragment lying beside the cap in shallow muck (x=31..35, y=24..28)
    c.fill_rect(31, 24, 35, 27, st[2])
    c.hline(31, 35, 24, st[4])
    c.hline(31, 35, 27, fl[0])
    c.set(32, 25, ms[3])
    c.set(33, 25, ms[2])
    c.vline(35, 24, 27, kr[0])  # jagged fracture face

    # Tilted Hexagonal Pagoda Umbrella Cap (雪見/春日灯籠の落ちた笠, x=34..48, y=20..31)
    # Distinct concave pagoda roof slope + upturned warabite corner scrolls (蕨手) so it reads unmistakably as a fallen lantern!
    for y in range(21, 31):
        t = (y - 21) / 8.0
        # Concave pagoda roof flare (narrow near finial, flaring wide to upturned eave tips at y=28..29!)
        half_w = 1.6 + 5.8 * (min(1.0, max(0.0, t)) ** 1.25)
        cx_cap = 41.0 + (y - 25) * 0.25
        lx = int(round(cx_cap - half_w))
        rx = int(round(cx_cap + half_w))
        for x in range(lx, rx + 1):
            if y == 30:
                # Dark carved firebox socket rim half-submerged in murky green algae water!
                if lx + 2 <= x <= rx - 2:
                    col = kr[0] if x in (lx + 3, rx - 3) else (st[2] if x < 42 else ms[1])
                    c.set(x, y, col)
                continue
            elif x in (lx, rx) or y == 21:
                col = st[4] if (y in (27, 28) and x == lx) else (st[1] if x == lx else st[0])
            elif (x - y) == 15:
                # Deep jagged fracture split right across the fallen stone lantern roof!
                col = kr[0]
            elif y == 29:
                # Thick chiseled pagoda eave cornice lip above water!
                col = st[5] if x < 41 else (st[4] if x < 45 else st[2])
            else:
                # Pagoda stone hip-ridge ribs radiating from crown to corners + wet moss patches
                dx_c = x - cx_cap
                is_hip_rib = abs(abs(dx_c) - half_w * 0.52) < 0.65
                if (x + y) % 5 == 0 and y >= 25 and not is_hip_rib:
                    col = ms[3] if x < 41 else ms[2]
                elif is_hip_rib:
                    col = st[5] if x < 42 else st[4]
                else:
                    col = st[4] if (x < 41 and y < 27) else (st[3] if x < 44 else st[2])
            c.set(x, y, col)
    # Upturned carved pagoda eave corner scrolls (蕨手 / warabite) at left (34, 27..28) & right (48, 28..29)!
    c.set(34, 27, st[5])
    c.set(34, 28, st[3])
    c.set(48, 28, st[4])
    c.set(48, 29, st[1])

    # Tilted carved lotus jewel finial (宝珠 / hoju) & collar ring at crown of fallen lantern cap (x=39..42, y=18..21)
    c.hline(39, 42, 20, st[3])
    c.fill_rect(40, 18, 41, 19, st[5])
    c.set(41, 19, st[3])
    c.set(39, 20, ms[3])

    # 5. Tall Brittle Dead Brown Reeds & Snapped Cattails (枯れ葦) on Upper-Left & Upper-Right Banks!
    # Left reed clump rising from mossy bank (x=8..20, y=3..22)
    reed_stalks = [
        # (x0, y0, x1, y1, col, snapped_tip)
        (11, 18, 9, 5, sw[3], (7, 8)),
        (13, 19, 13, 3, sw[4], None),
        (15, 19, 17, 6, sl[3], (20, 10)),  # snapped stalk bent sharply over pond!
        (17, 18, 16, 7, sw[2], None),
        (10, 21, 7, 11, sl[3], None),
        (18, 17, 21, 12, sw[3], (23, 15)),
        # Smaller dead reed tuft on upper-right bank (x=48..55, y=6..16)
        (50, 15, 49, 6, sw[3], None),
        (52, 16, 54, 8, sl[3], (56, 11)),
    ]
    for x0, y0, x1, y1, rcol, snap in reed_stalks:
        c.line(x0, y0, x1, y1, rcol)
        if snap is not None:
            # Snapped dry reed top drooping downward
            c.line(x1, y1, snap[0], snap[1], sw[2])
        else:
            # Fuzzy dry brown-cream dead cattail seed plume near stalk tip!
            c.vline(x1, y1 + 1, y1 + 3, cd[2])
            c.set(x1 - 1, y1 + 2, sw[4])

    # 6. Foreground Perimeter Boulders & Cracked Sunken Stone Viewing Slab (front rim y=31..45)
    # Cracked, sunken flat granite viewing stone at front-center (x=23..36, y=35..44) — cracked & tilting vs j07_b06!
    for y in range(35, 42):
        for x in range(23, 37):
            if (x - y) == -10:
                col = kr[0]  # diagonal structural crack splitting the stone slab!
            elif x == 23 or y == 35:
                col = st[1]
            elif x == 36:
                col = st[0]
            elif (x + y * 2) % 6 == 0 or x >= 33:
                col = ms[2] if (x + y) % 2 == 0 else ms[3]
            else:
                col = st[4] if x < 30 else st[3]
            c.set(x, y, col)
    c.hline(23, 30, 41, st[5])
    c.hline(31, 36, 41, st[3])
    for y in range(42, 45):
        for x in range(23, 37):
            if y == 44 or x in (23, 36) or (x - y) == -11:
                c.set(x, y, st[0])
            else:
                c.set(x, y, st[2] if x < 30 else st[1])

    front_boulders = [
        (11.5, 33.5, 5.2, 3.3, 4, True, True),
        (18.5, 37.5, 5.0, 3.2, 4, False, True),
        (41.5, 37.5, 5.2, 3.2, 4, True, True),
        (50.0, 34.5, 5.2, 3.3, 4, False, True),
    ]
    for b_args in front_boulders:
        draw_cracked_boulder(*b_args)

    c.save("jp-j07-overgrown-koi-pnd")


# ==============================================================================
# 6. jp-j07-fallen-bamboo-fnc (48x32, 3x2, Class B)
# Leaning collapsed grey weathered bamboo garden fence snapped in the middle and
# tangled with dark creeping ivy vines.
# ==============================================================================
def gen_fallen_bamboo_fnc() -> None:
    c = Canvas(48, 32)
    st = P["stone"]
    fs = P["flagstone"]
    ib = P["ibushi"]
    sw = P["straw"]
    cr = P["cream"]
    dw = P["darkwood"]
    wd = P["wood"]
    kr = P["kuro"]
    fl = P["foliage"]
    md = P["midori"]
    ms = P["moss"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow across standing end-sections & collapsed middle rubble (y=25..30)
    c.fill_rect(4, 26, 44, 29, asph[0])
    c.hline(3, 45, 28, pv[0])
    c.shadow_oval(24.5, 27.8, 10.5, 2.8, asph[0], pv[0])

    # Helper to draw a weathered grey vertical bamboo culm slat (possibly leaning by dx_lean)
    def draw_weathered_slat(x_top: int, y_top: int, x_bot: int, y_bot: int, tone: int) -> None:
        steps = max(1, abs(y_bot - y_top), abs(x_bot - x_top))
        for i in range(steps + 1):
            t = i / steps
            px = int(round(x_top + (x_bot - x_top) * t))
            py = int(round(y_top + (y_bot - y_top) * t))
            node = (i % 5 == 2)
            if i == 0:
                # Jagged weathered bamboo top culm node/splinter
                c.set(px, py, sw[3] if tone == 0 else st[5])
                c.set(px + 1, py, fs[2])
            elif node:
                c.set(px, py, fs[1])
                c.set(px + 1, py, dw[1])
            else:
                hi = st[4] if tone == 0 else (fs[4] if tone == 1 else ib[4])
                sh = fs[2] if tone != 2 else ib[2]
                c.set(px, py, hi)
                c.set(px + 1, py, sh)

    # 2. LEFT SECTION (x=4..18, y=7..27): Standing Weathered Grey Bamboo Fence Leaning Slightly Right!
    # Left weathered timber/thick bamboo end-post (x=4..7, y=7..27) with 3px 3/4 elliptical cap!
    c.hline(4, 7, 7, dw[1])
    c.hline(4, 7, 8, st[5])      # 3/4 weathered post top plane
    c.hline(4, 7, 9, fs[4])      # front lip of post cap
    for y in range(10, 28):
        c.set(4, y, dw[1])
        c.set(5, y, fs[4] if y % 6 != 0 else dw[2])
        c.set(6, y, fs[2] if y % 6 != 0 else dw[1])
        c.set(7, y, dw[0])

    # Left vertical weathered grey bamboo culms (x=8, 11, 14, 17 — leaning slightly right near the break!)
    left_slats = [
        (8, 9, 8, 26, 0),
        (11, 9, 11, 26, 1),
        (14, 10, 15, 26, 2),
        (17, 11, 19, 26, 0),  # leaning sharply into the central collapse!
    ]
    for s_args in left_slats:
        draw_weathered_slat(*s_args)

    # Horizontal weathered bamboo cross-rails on left section (upper y=11..12, lower y=21..22)
    c.line(7, 11, 18, 12, st[5])
    c.line(7, 12, 18, 13, fs[2])
    c.line(7, 21, 19, 22, st[4])
    c.line(7, 22, 19, 23, fs[1])
    # Jagged splintered bamboo break at x=18..20, y=12..13!
    c.set(19, 12, cr[5])
    c.set(20, 13, sw[4])
    c.set(19, 13, dw[1])

    # Black palm-twine knots (シュロ縄) on left section — one frayed & dangling loose!
    for kx, ky in ((8, 11), (11, 11), (14, 12), (8, 21), (11, 21), (15, 22)):
        c.set(kx, ky, kr[0])
        c.set(kx + 1, ky + 1, kr[1])
    # Dangling frayed black twine tail at broken knot (18, 13..17)
    c.vline(18, 13, 16, kr[0])
    c.set(17, 17, kr[1])

    # 3. COLLAPSED MIDDLE BREACH (x=19..31, y=13..29): Snapped Rails & Fallen Slats on the Ground!
    # Snapped upper bamboo rail plunging diagonally from right post shoulder (31, 13) down to ground (21, 25)!
    c.line(31, 13, 21, 25, st[4])
    c.line(31, 14, 21, 26, fs[1])
    c.set(21, 25, cr[5])  # pale splintered bamboo core at snapped tip!
    c.set(20, 26, sw[4])

    # Collapsed diagonal bamboo slats tangled in the V-shaped breach
    draw_weathered_slat(23, 16, 20, 27, 1)
    draw_weathered_slat(27, 15, 24, 27, 2)

    # Two fallen grey bamboo slats lying flat across the ground in the foreground (x=16..31, y=26..29)
    c.line(17, 27, 28, 28, st[4])
    c.line(17, 28, 28, 29, dw[0])
    c.line(22, 26, 31, 25, fs[4])
    c.line(22, 27, 31, 26, fs[1])

    # 4. RIGHT SECTION (x=30..43, y=7..27): Leaning Rightward & Smothered in Dark Creeping Ivy!
    # Right bamboo slats (tilted 1-2px rightward from rot)
    right_slats = [
        (31, 11, 30, 26, 1),
        (34, 10, 33, 26, 0),
        (37, 10, 37, 26, 2),
    ]
    for s_args in right_slats:
        draw_weathered_slat(*s_args)

    # Right weathered end-post leaning 1px right at top (x=40..43, y=8..27) with 3/4 cap
    c.hline(41, 44, 8, dw[1])
    c.hline(41, 44, 9, st[4])    # 3/4 post top plane
    c.hline(41, 44, 10, fs[3])
    for y in range(11, 28):
        sh_x = 41 if y < 18 else 40
        c.set(sh_x, y, dw[1])
        c.set(sh_x + 1, y, fs[3] if y % 6 != 0 else dw[2])
        c.set(sh_x + 2, y, fs[1])
        c.set(sh_x + 3, y, dw[0])

    # Right horizontal rails (upper y=12..13, lower y=21..22)
    c.line(31, 13, 41, 12, st[4])
    c.line(31, 14, 41, 13, fs[1])
    c.line(30, 22, 40, 21, st[3])
    c.line(30, 23, 40, 22, dw[1])
    for kx, ky in ((34, 13), (37, 12), (33, 22), (37, 21)):
        c.set(kx, ky, kr[0])

    # 5. Dark Creeping Ivy Vines (蔦 / tsuta) Strangling the Right Section & Spilling into the Breach!
    # Thick woody vine stems snaking up from ground (39, 27) -> over rail (33, 12) -> draped into breach (25, 19)
    c.line(40, 27, 38, 17, dw[1])
    c.line(38, 17, 33, 11, fl[0])
    c.line(33, 11, 26, 18, fl[0])
    c.line(31, 26, 28, 19, fl[0])

    # Clustered dark emerald/forest ivy leaf masses (`2..4px` leaf clusters, top-left lit)
    ivy_clusters = [
        (39, 10), (36, 11), (33, 10), (31, 12), (29, 15), (26, 18),
        (39, 15), (36, 16), (34, 19), (38, 21), (41, 18), (39, 25),
        (31, 24), (27, 22),
        # Smaller creeping ivy clump at base of left post too!
        (6, 24), (8, 25),
    ]
    for icx, icy in ivy_clusters:
        c.fill_rect(icx - 1, icy, icx + 1, icy + 1, fl[1])
        c.set(icx - 1, icy - 1, md[3])   # sunlit upper-left ivy leaf highlight
        c.set(icx, icy, fl[3] if (icx + icy) % 2 == 0 else ms[2])
        c.set(icx + 1, icy + 1, fl[0])   # deep leaf underside shadow
        if (icx + icy) % 2 == 0:
            c.set(icx, icy + 2, md[1])   # trailing pointed ivy leaf tip

    c.save("jp-j07-fallen-bamboo-fnc")


# ==============================================================================
# 7. jp-j07-old-clock-stopped (32x48, 2x3, Class A)
# Antique wood wall clock hanging slightly crooked with cracked glass front,
# yellowed dial frozen at 4:44 and tarnished unmoving brass pendulum.
# ==============================================================================
def gen_old_clock_stopped() -> None:
    c = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    cr = P["cream"]
    sl = P["soil"]
    yl = P["yellow"]
    og = P["orange"]
    gl = P["glass"]
    cw = P["coolwhite"]
    st = P["stone"]
    ib = P["ibushi"]
    kr = P["kuro"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Subtle parallel crooked clockwise hang:
    # Upper section (y=3..24) sits at x_center=16 (case x=8..24, width 17px),
    # Lower section (y=25..43) shifts 1px left to x_center=15 (case x=7..23, width 17px)!
    # Strictly identical width top & bottom -> zero trapezoid, unmistakable crooked tilt!

    # 1. Faint Dusty Wall Ghost-Mark & Cast Wall Drop Shadow Behind Crooked Clock
    # Upper-left dusty outline mark showing where the clock originally hung straight (x=6..7, y=5..17)
    c.vline(7, 5, 16, ib[3])
    c.hline(7, 10, 4, ib[3])
    # Right & bottom wall cast shadow
    c.vline(25, 6, 25, asph[0])
    c.vline(24, 26, 44, asph[0])
    c.hline(8, 24, 44, asph[0])
    c.hline(10, 22, 45, pv[0])

    # Rusty iron wall nail & crooked hanging brass ring at top center (x=15..17, y=1..3)
    c.set(16, 1, kr[2])
    c.set(15, 2, sw[2])
    c.set(17, 2, dw[1])

    # 2. Class A Deep 3/4 Dusty Mahogany Clock Hood Crown (x=8..24, y=3..9 -> 6px deep top + front lip!)
    c.hline(8, 24, 3, dw[0])
    for y in range(4, 9):
        for x in range(8, 25):
            if x == 8:
                col = dw[1]
            elif x == 24:
                col = dw[0]
            else:
                # Thick grey dust settled across the flat 3/4 top hood of the antique wall clock
                dust = ((x * 5 + y * 3) % 6 in (0, 1, 2)) and (y <= 7)
                if dust:
                    col = st[4] if (x < 17 and y <= 5) else st[3]
                else:
                    col = wd[4] if (x < 18 and y <= 6) else dw[4]
            c.set(x, y, col)
    # 1px carved cornice front lip (y=9, slightly higher on left y=9, drooping 1px on far right!)
    c.hline(7, 25, 9, cd[4])
    c.hline(18, 25, 9, wd[3])
    c.set(7, 9, dw[1])
    c.set(25, 9, dw[0])
    c.hline(8, 24, 10, dw[0])  # under-cornice shadow

    # 3. Upper Octagonal/Framed Mahogany Dial Case (x=8..24, y=11..25)
    for y in range(11, 26):
        for x in range(8, 25):
            if x in (8, 24) or y == 25:
                col = dw[0]
            elif x == 9:
                col = wd[3]
            elif x == 23:
                col = dw[2]
            else:
                col = wd[2] if (x + y) % 5 != 0 else dw[3]
            c.set(x, y, col)

    # Round Tarnished Brass Bezel & Age-Yellowed Dial Face (cx=16.0, cy=18.0, r=5.6)
    for y in range(12, 25):
        for x in range(10, 23):
            dist = math.hypot(x - 16.0, y - 18.0)
            if dist > 5.8:
                continue
            elif dist >= 4.7:
                # Tarnished antique brass bezel ring
                col = sw[3] if (x < 16 and y < 18) else (dw[1] if x > 18 else sw[1])
                c.set(x, y, col)
            else:
                # Yellowed, damp-stained antique parchment clock dial!
                stain = (y >= 20 and x >= 16) or ((x * 3 + y * 5) % 11 == 0)
                if stain:
                    col = sw[3] if (x + y) % 2 == 0 else sl[3]
                else:
                    col = cr[4] if (x <= 16 and y <= 18) else sw[4]
                c.set(x, y, col)

    # Dark Roman/hour tick marks at 12, 3, 6, 9 o'clock around the dial perimeter
    for tx, ty in ((16, 14), (20, 18), (16, 22), (12, 18), (18, 15), (18, 21), (14, 15), (14, 21)):
        c.set(tx, ty, dw[1])

    # CLOCK HANDS FROZEN AT OMINOUS 4:44 (4時44分)!
    # Center arbor pin at (16, 18)
    c.set(16, 18, kr[0])
    # Short hour hand pointing toward 4..5 o'clock (down-right: (17, 19) -> (18, 20))
    c.set(17, 19, kr[0])
    c.set(18, 20, kr[0])
    # Long minute hand pointing to 44 minutes (~just below 9 o'clock: (15, 18) -> (14, 19) -> (13, 19))
    c.set(15, 18, kr[0])
    c.set(14, 19, kr[0])
    c.set(13, 19, kr[0])

    # Crisp diagonal crack across upper-right dial glass (kept clear of 4:44 hands so hands read at 1x!)
    c.line(17, 14, 20, 17, cw[5])
    c.set(16, 15, cw[4])

    # 4. Mid-Waist Molding Step & Crooked Lower Pendulum Box (x=7..23, y=26..42 -> shifted 1px left!)
    c.hline(7, 24, 26, wd[3])
    c.set(7, 26, dw[1])
    c.set(24, 26, dw[0])

    for y in range(27, 43):
        for x in range(7, 24):
            if x in (7, 23) or y == 42:
                col = dw[0]
            elif x == 8 or y == 27:
                col = wd[3] if x < 18 else dw[2]
            elif x == 22 or y == 41:
                col = dw[1]
            else:
                col = wd[2] if x < 15 else dw[2]
            c.set(x, y, col)

    # Carved lower base bracket apron (x=9..21, y=43)
    c.hline(9, 21, 43, dw[1])
    c.hline(12, 18, 44, dw[0])

    # Recessed Dark Pendulum Chamber Window (x=10..20, y=29..39)
    c.stroke_rect(9, 28, 21, 40, dw[1])
    for y in range(29, 40):
        for x in range(10, 21):
            c.set(x, y, gl[0] if (x + y) % 3 != 0 else kr[0])

    # Tarnished Unmoving Brass Pendulum Resting Dead & Off-Center to the Left (x=11..14, y=29..38)!
    # Clearly visible in left half of window while spiderweb glass fracture radiates on the right!
    c.line(14, 29, 13, 34, sw[3])  # lifeless tilted tarnished brass rod
    # Round tarnished antique-brass pendulum bob (x=11..14, y=35..38)
    c.fill_rect(11, 35, 14, 38, yl[2])
    c.set(11, 35, gl[0])
    c.set(14, 35, gl[0])
    c.set(11, 38, gl[0])
    c.set(14, 38, gl[0])
    c.set(12, 35, sw[4])           # dull muted brass rim
    c.set(12, 36, yl[3])           # tarnished brass face
    c.set(13, 37, og[1])           # dark oxidized patina on lower-right of bob
    c.set(13, 38, sw[1])

    # Spiderweb-Cracked Glass Pane radiating from upper-right fracture point (x=18, y=32) — clear of pendulum bob!
    c.line(18, 32, 15, 29, cw[4])
    c.line(18, 32, 20, 30, cw[4])
    c.line(18, 32, 20, 36, cw[4])
    c.line(18, 32, 16, 38, ib[5])
    c.set(18, 32, cw[5])           # bright fracture star nexus
    # Missing broken triangular glass shard in lower-right corner (x=18..20, y=37..39 -> pitch dark void)
    c.fill_rect(19, 38, 20, 39, kr[0])

    # 5. Dusty Gossamer Cobwebs on Upper-Right Cornice & Lower-Left Base
    c.line(24, 9, 27, 14, ib[4])
    c.line(24, 12, 26, 15, cw[3])
    c.set(25, 11, ib[5])
    c.line(7, 39, 5, 43, ib[4])
    c.set(6, 41, cw[3])

    c.save("jp-j07-old-clock-stopped")


# ==============================================================================
# 8. jp-j07-sealed-fusuma-tag (48x48, 3x3, Class A)
# Eerie closed old fusuma sliding room doors crisscrossed with yellow-and-red
# paper ofuda talisman seals and heavy braided shimenawa sealing rope.
# ==============================================================================
def gen_sealed_fusuma_tag() -> None:
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kn = P["kinari"]
    st = P["stone"]
    ib = P["ibushi"]
    cr = P["cream"]
    sw = P["straw"]
    yl = P["yellow"]
    rd = P["red"]
    ak = P["aka"]
    kr = P["kuro"]
    stl = P["steel"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Opaque ground contact shadow under doorway threshold (y=45..47)
    c.fill_rect(4, 45, 44, 46, asph[0])
    c.hline(3, 45, 46, pv[0])
    c.hline(6, 42, 47, pv[0])

    # 2. Class A Deep 3/4 Dark Cedar Head Beam / Lintel (鴨居, x=3..44, y=2..9 -> 6px top + lip + shadow!)
    c.hline(3, 44, 2, dw[0])
    for y in range(3, 8):
        for x in range(3, 45):
            if x == 3:
                col = dw[1]
            elif x == 44:
                col = dw[0]
            else:
                dust = ((x * 5 + y * 3) % 9 in (0, 1)) and (y <= 5)
                if dust:
                    col = st[3]
                elif (x + y * 3) % 8 == 0:
                    col = dw[2]
                else:
                    col = wd[4] if (x < 28 and y in (3, 4)) else dw[4]
            c.set(x, y, col)
    # 1px front bevel lip of lintel (y=8) + 1px dark under-lintel shadow (y=9)
    c.hline(3, 44, 8, cd[4])
    c.hline(30, 44, 8, wd[3])
    c.set(3, 8, dw[1])
    c.set(44, 8, dw[0])
    c.hline(4, 43, 9, dw[0])

    # 3. Sturdy Side Timber Pillars (柱, x=4..6 and x=41..43, y=10..44)
    for px1, px2, is_left in ((4, 6, True), (41, 43, False)):
        for y in range(10, 45):
            c.set(px1, y, dw[1] if is_left else dw[2])
            c.set(px1 + 1, y, wd[3] if (is_left and y < 34) else dw[3])
            c.set(px2, y, dw[0])

    # 4. Twin Tightly Closed Old Fusuma Sliding Doors (襖, left x=7..23, right x=24..40, y=10..41)
    for leaf_x1, leaf_x2 in ((7, 23), (24, 40)):
        # Black-lacquered wooden perimeter框 (fuchi) around each fusuma door
        c.stroke_rect(leaf_x1, 10, leaf_x2, 41, kr[0])
        for y in range(11, 41):
            for x in range(leaf_x1 + 1, leaf_x2):
                # Aged, yellowed-grey discolored fusuma paper + faded ghostly ink mountain wash at lower third!
                mtn_h = 33 - int(round(3.5 * math.sin((x - 7) * 0.28) + 2.0 * math.cos((x - 10) * 0.52)))
                damp_corner = (
                    (y >= 37 and (x <= leaf_x1 + 4 or x >= leaf_x2 - 4))
                    or (y <= 12)
                )
                if damp_corner:
                    col = st[2] if (x + y) % 2 == 0 else kn[1]
                elif y >= mtn_h:
                    # Faded ghostly sumi-e pine/mist mountain wash across lower fusuma
                    col = ib[3] if y == mtn_h else (ib[2] if (x + y) % 3 == 0 else st[3])
                else:
                    speck = (x * 7 + y * 5) % 13
                    if speck == 0:
                        col = kn[1]
                    elif x < 24 and y < 26:
                        col = kn[3] if (x + y) % 4 != 0 else cr[3]
                    else:
                        col = kn[2] if (x + y) % 3 != 0 else st[3]
                c.set(x, y, col)

    # Recessed dark metal finger pulls (引手) flanking the sealed center seam
    c.fill_rect(20, 25, 21, 27, kr[1])
    c.set(20, 26, kr[0])
    c.fill_rect(26, 25, 27, 27, kr[1])
    c.set(27, 26, kr[0])

    # 5. Heavy Braided Straw Shimenawa Sealing Ropes Crisscrossed in a Bold X + Upper Horizontal Rope!
    def draw_braided_rope(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(1, abs(x1 - x0), abs(y1 - y0))
        # Pass 1: 1px dark drop shadow directly beneath the thick rope
        for i in range(steps + 1):
            t = i / steps
            rx = int(round(x0 + (x1 - x0) * t))
            ry = int(round(y0 + (y1 - y0) * t))
            c.set(rx, ry + 2, dw[0])
            c.set(rx + 1, ry + 1, dw[0])
        # Pass 2: 2px thick twisted straw rope strands (alternating diagonal braid twists!)
        for i in range(steps + 1):
            t = i / steps
            rx = int(round(x0 + (x1 - x0) * t))
            ry = int(round(y0 + (y1 - y0) * t))
            twist = (i % 3)
            top_c = sw[5] if twist == 0 else (sw[4] if twist == 1 else sw[2])
            bot_c = sw[3] if twist == 1 else (sw[2] if twist == 0 else sw[1])
            c.set(rx, ry, top_c)
            c.set(rx, ry + 1, bot_c)

    # Upper horizontal shimenawa sealing rope nailed across the top of the doors (y=13..14)
    draw_braided_rope(7, 13, 40, 13)
    # Giant X crisscrossed shimenawa ropes barring both sliding doors!
    draw_braided_rope(7, 15, 40, 39)
    draw_braided_rope(40, 15, 7, 39)

    # Heavy central braided straw binding knot at X intersection (x=22..25, y=26..28)
    c.fill_rect(22, 26, 25, 28, sw[2])
    c.hline(22, 25, 26, sw[5])
    c.set(23, 27, sw[4])
    c.set(24, 28, dw[0])

    # Forged iron spikes / ritual nails pinning the rope ends into the timber pillars!
    for nx, ny in ((6, 13), (41, 13), (6, 15), (41, 15), (6, 39), (41, 39)):
        c.set(nx, ny, stl[5])
        c.set(nx, ny + 1, kr[0])

    # 6. Dense Array of Yellow-and-Red Paper Ofuda Talisman Seals (御札・護符)!
    def draw_ofuda(ox: int, oy: int, h_tag: int, style: str, peel: bool = False) -> None:
        """
        style='yellow': imperial yellow curse-seal talisman with red cinnabar stamp & black calligraphy
        style='red': vermilion-red warding talisman with pale cream/gold glyph strokes
        style='cream': aged white-cream shrine ofuda with red stamp & ink strokes
        """
        # 1px drop shadow on right & bottom
        c.vline(ox + 3, oy + 1, oy + h_tag, dw[0])
        c.hline(ox + 1, ox + 3, oy + h_tag, dw[0])

        if style == "yellow":
            bg_hi, bg_lo, ink1, ink2 = yl[5], yl[4], rd[3], kr[0]
        elif style == "red":
            bg_hi, bg_lo, ink1, ink2 = rd[4], rd[3], yl[5], cr[6]
        else:
            bg_hi, bg_lo, ink1, ink2 = cr[6], cr[4], rd[3], kr[1]

        for dy in range(h_tag):
            py = oy + dy
            if peel and dy == h_tag - 1:
                # Slightly curled peeling bottom corner!
                c.set(ox + 1, py, bg_hi)
                c.set(ox + 2, py - 1, bg_hi)
                continue
            for dx in range(3):
                c.set(ox + dx, py, bg_hi if (dx < 2 and dy < h_tag - 1) else bg_lo)

        # Crisp 1px top cinnabar seal header + vertical talisman brush calligraphy down center column!
        c.set(ox + 1, oy + 1, ink1)
        for gy in range(oy + 2, oy + h_tag - 1):
            if (gy - oy) % 2 == 1:
                c.set(ox + 1, gy, ink2)
            else:
                c.set(ox + 1, gy, ink1 if style != "red" else ak[2])

    # Horizontal sealing ofuda pasted right across the central sliding seam (locks left & right doors together!)
    for hy_seal, col_bg, col_ink in ((19, yl[4], rd[3]), (33, cr[5], rd[3])):
        c.fill_rect(21, hy_seal, 26, hy_seal + 2, col_bg)
        c.hline(21, 26, hy_seal + 3, dw[0])
        c.set(22, hy_seal + 1, col_ink)
        c.set(24, hy_seal + 1, kr[0])
        c.set(25, hy_seal + 1, col_ink)

    # Vertical talismans hanging along upper rope, X-arms, and central door seam (11 distinct ofuda!)
    ofuda_list = [
        (11, 13, 7, "yellow", False),
        (17, 13, 6, "cream", False),
        (22, 11, 7, "red", False),      # center-top master red warding seal over seam!
        (28, 13, 7, "yellow", True),
        (34, 13, 6, "red", False),
        (13, 21, 7, "red", False),      # along upper-left X-rope
        (32, 21, 7, "yellow", False),   # along upper-right X-rope
        (22, 24, 7, "yellow", False),   # directly over the central braided X-knot!
        (15, 31, 7, "yellow", True),    # lower-left X-rope (peeling corner)
        (30, 31, 7, "cream", False),    # lower-right X-rope
        (22, 36, 5, "red", False),      # lower seam seal
    ]
    for o_args in ofuda_list:
        draw_ofuda(*o_args)

    # 7. 3/4 Wooden Threshold Track Sill (敷居, x=4..43, y=42..45)
    c.hline(7, 40, 42, wd[3])
    c.hline(7, 40, 43, cd[4])
    c.hline(29, 40, 43, wd[3])
    c.hline(4, 43, 44, dw[2])
    c.hline(4, 43, 45, dw[0])

    c.save("jp-j07-sealed-fusuma-tag")


# ==============================================================================
# 9. jp-j07-creepy-hina-box (32x32, 2x2, Class B)
# Old paulownia attic storage crate with cracked sliding lid slightly ajar
# revealing crimson silk brocade and antique porcelain doll silhouette tucked
# inside. (STRICT: NO full human figure!)
# ==============================================================================
def gen_creepy_hina_box() -> None:
    c = Canvas(32, 32)
    cr = P["cream"]
    sw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["stone"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    mp = P["maple"]
    bk = P["brick"]
    yl = P["yellow"]
    kr = P["kuro"]
    ik = P["ink"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # 1. Ground contact shadow under attic paulownia crate & slid-aside lid overhang (y=25..29)
    c.fill_rect(4, 26, 28, 28, asph[0])
    c.hline(3, 29, 27, pv[0])
    c.hline(6, 27, 29, pv[0])

    # 2. Old Paulownia Wood Storage Box Body (桐箱, x=6..26, y=8..26)
    # First paint the open box rim & pitch-dark interior cavity on the right side (x=18..26, y=7..14)
    # where the cracked wooden lid is slid 5px ajar to the left!
    c.fill_rect(17, 7, 26, 14, ik[0])
    # Back & right inner paulownia rim walls of the open crate (x=18..26, y=7..14)
    c.hline(18, 26, 7, dw[1])      # back rim outer edge
    c.hline(18, 25, 8, cr[2])      # 1px back wooden rim thickness
    c.vline(26, 7, 14, dw[0])      # right rim outer edge
    c.vline(25, 8, 13, st[3])      # 1px right wooden rim top bevel

    # Tucked Inside the Dark Ajar Gap (x=18..24, y=9..13):
    # Folds of rich antique crimson-vermilion silk brocade cloth + partial gold kanzashi comb &
    # smooth white porcelain brow curve tucked deep in shadow (ZERO full human body/figure!)
    # Crimson silk brocade folds draping inside the box & catching a tiny gold thread dot:
    silk_pixels = [
        (19, 9, mp[2]), (20, 9, rd[2]), (21, 9, mp[1]),
        (19, 10, rd[3]), (20, 10, rd[4]), (23, 10, mp[2]), (24, 10, rd[2]),
        (19, 11, mp[2]), (20, 11, yl[3]),  # tiny gold brocade weave dot on crimson silk!
        (24, 11, rd[3]),
        (19, 12, mp[3]), (20, 12, rd[3]), (21, 12, rd[4]), (22, 12, rd[2]), (23, 12, mp[2]), (24, 12, mp[1]),
        (20, 13, rd[2]), (21, 13, mp[2]), (22, 13, mp[1]),
    ]
    for sx, sy, sc in silk_pixels:
        c.set(sx, sy, sc)

    # Eerie partial antique Hina crown hairpin (金冠/簪) & smooth porcelain curve nestled in shadow (x=21..23, y=9..11)
    c.set(22, 9, yl[4])   # tiny antique gold crown/hairpin tip glinting in the crack!
    c.set(23, 9, yl[2])
    c.set(21, 10, kr[0])  # glossy black lacquer hair-fold edge
    c.set(22, 10, wh[5])  # smooth antique porcelain curve peeking from crimson silk
    c.set(22, 11, cw[3])  # shaded porcelain edge tucked under silk fold
    c.set(23, 11, kr[0])  # eerie dark shadow line inside box

    # 3. Front Vertical Face of Weathered Paulownia Crate (x=6..26, y=14..26)
    for y in range(14, 27):
        for x in range(6, 27):
            if x in (6, 26) or y == 26:
                col = dw[0]
            elif y == 14 and x >= 19:
                # Front box rim top edge exposed on the ajar right side!
                col = cr[3] if x < 24 else st[3]
            elif y == 14 and x < 19:
                # Cast shadow directly beneath overhanging ajar lid!
                col = dw[0]
            elif y == 15 and x < 19:
                col = dw[2]
            else:
                # Weathered pale grey-buff paulownia wood planks with horizontal plank seam at y=20
                vertical_crack = (x == 17 and 16 <= y <= 23) or (x == 18 and 23 <= y <= 25)
                if vertical_crack:
                    col = dw[0]
                elif y == 20:
                    col = sw[1] if x < 19 else dw[2]
                else:
                    grain = ((x + y * 3) % 7 == 0)
                    damp = (y >= 24 and (x * 3 + y) % 4 == 0)
                    if damp:
                        col = st[2]
                    elif grain:
                        col = sw[2]
                    else:
                        col = cr[3] if (x < 17 and y < 23) else (sw[3] if x < 22 else st[3])
            c.set(x, y, col)

    # Tarnished dark-iron corner clasps reinforcing the antique storage crate
    for cx1, cx2 in ((6, 8), (24, 26)):
        for cy in (15, 25):
            c.hline(cx1, cx2, cy, kr[1])

    # Aged yellowed vertical washi inventory label (箱書き札) pasted on front-left of crate (x=10..12, y=16..23)
    c.fill_rect(10, 16, 12, 23, cr[5])
    c.vline(12, 17, 23, cr[4])
    c.set(12, 23, st[3])  # slightly dog-eared bottom corner
    # Faded vertical brush-ink kanji strokes ("雛...")
    for ky in (17, 19, 20, 22):
        c.set(11, ky, kr[1] if ky != 20 else rd[2])  # tiny faded red seal at bottom of label!

    # 4. Cracked Dusty 3/4 Sliding Wooden Lid Slid Ajar to the Left (x=3..19, y=5..13 -> 7px top + 2px front rim!)
    # Leaving a crisp 6px wide dark ajar gap (x=20..25) on the right so crimson silk & porcelain glint read clearly!
    c.hline(3, 19, 5, dw[1])
    for y in range(6, 12):
        for x in range(3, 20):
            if x == 3:
                col = dw[2]
            elif x == 19:
                col = dw[0]
            else:
                # Diagonal structural split crack across the dusty lid top!
                lid_crack = (x - y == 5 and 7 <= y <= 11) or (x == 11 and y == 6)
                # Horizontal paulownia plank grain + soft organic grey dust patch on upper-left
                dust_blob = math.sin(x * 0.45 + y * 0.65) > 0.25 and x < 16
                if lid_crack:
                    col = dw[0]
                elif y == 9 and not dust_blob:
                    col = sw[2]  # subtle horizontal lid board joint
                elif dust_blob:
                    col = st[4] if (x < 11 and y <= 8) else st[3]
                else:
                    col = cr[4] if (x < 14 and y <= 8) else sw[3]
            c.set(x, y, col)
    # 1px crisp front bevel lip of lid (y=12) + 1px lid skirt thickness (y=13)
    c.hline(3, 19, 12, cr[5])
    c.hline(13, 19, 12, sw[3])
    c.set(17, 12, dw[0])  # crack notch meeting front lip
    c.set(3, 12, dw[2])
    c.set(19, 12, dw[0])
    c.hline(3, 19, 13, sw[2])
    c.set(3, 13, dw[1])
    c.set(19, 13, dw[0])

    # 5. Untied Faded Crimson-Russet Braided Binding Cord (真田紐) Draped Loosely Across Lid & Floor!
    # Cord hangs from lid top (14, 6..13) down front of box (14..15, 14..26) & trails onto floor (15..19, 27..28)
    c.vline(14, 6, 12, bk[3])
    c.vline(15, 7, 11, mp[2])
    c.line(14, 13, 15, 26, bk[2])
    c.set(14, 18, bk[4])
    c.set(15, 22, bk[3])
    c.hline(15, 18, 27, mp[3])
    c.set(19, 28, bk[2])

    # Dusty attic cobweb spun between overhanging left lid underside and floor! (x=3..6, y=14..25)
    c.line(3, 14, 6, 22, ib[4])
    c.line(4, 14, 6, 18, cw[3])
    c.set(5, 16, ib[5])

    c.save("jp-j07-creepy-hina-box")


# ==============================================================================
# 10. jp-j07-cobweb-irori-cold (48x48, 3x3, Class A)
# Cold abandoned sunken irori hearth filled with damp grey ash, dead charred
# wood, rusted iron kettle hanging crookedly and dusty cobwebs at corners.
# ==============================================================================
def gen_cobweb_irori_cold() -> None:
    c = Canvas(48, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    st = P["stone"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    cn = P["concrete"]
    pv = P["pavement"]
    asph = P["asphalt"]
    kr = P["kuro"]
    ik = P["ink"]
    bk = P["brick"]
    rt = P["rooftile"]
    sl = P["soil"]
    sw = P["straw"]

    # 1. Floor contact shadow around sunken hearth timber curb (matching j07_b01 irori-hearth footprint x=4..43, y=14..44)
    c.fill_rect(5, 43, 44, 45, asph[0])
    c.vline(44, 16, 44, asph[0])
    c.hline(6, 43, 46, pv[0])

    # 2. Outer Sunken Hearth Weathered & Dust-Coated Timber Frame (炉縁 / robuchi, x=4..43, y=14..44)
    c.fill_rect(4, 14, 43, 41, dw[3])
    c.stroke_rect(4, 14, 43, 41, dw[0])

    for y in range(15, 41):
        for x in range(5, 43):
            if 10 <= x <= 37 and 19 <= y <= 36:
                continue  # inner sunken ash pit
            in_left = (x - 4) < (y - 14) and (x - 4) < (41 - y) and x <= 9
            in_right = (43 - x) < (y - 14) and (43 - x) < (41 - y) and x >= 38
            is_miter = (
                (x - 4 == y - 14)
                or (x - 4 == 41 - y)
                or (43 - x == y - 14)
                or (43 - x == 41 - y)
            )
            dust_patch = ((x * 5 + y * 7) % 9 in (0, 1)) and (y != 41)
            wood_crack = (x == 21 and 38 <= y <= 40) or (y == 26 and 5 <= x <= 8)

            if is_miter or wood_crack:
                col = dw[0]
            elif y == 41:
                # Crisp 1px front bevel highlight of hearth frame
                col = st[4] if dust_patch else wd[3]
            elif dust_patch:
                col = st[3] if (x < 26 and y < 32) else ib[3]
            elif in_left or in_right:
                col = dw[4] if (in_left and x in (5, 7)) else (dw[2] if in_right else dw[3])
            else:
                col = dw[4] if y in (15, 37) else dw[3]
            c.set(x, y, col)

    # 3px Class A Vertical Front Timber Curb Face (y=42..44)
    c.hline(5, 42, 42, dw[2])
    c.hline(5, 42, 43, dw[1])
    c.hline(4, 43, 44, dw[0])
    c.vline(4, 41, 44, dw[0])
    c.vline(43, 41, 44, dw[0])
    c.set(21, 42, dw[0])  # crack continuing down front timber face

    # 3. Inner Sunken Hearth Pit (x=10..37, y=19..36)
    c.stroke_rect(9, 18, 38, 37, dw[0])
    # 4px deep 3/4 Inner North vertical soot-blackened stone pit wall (y=19..22)
    c.hline(10, 37, 19, ik[0])
    c.hline(10, 37, 20, kr[1])
    c.hline(10, 37, 21, asph[2])
    c.hline(10, 37, 22, kr[1])
    c.vline(10, 19, 36, asph[1])
    c.vline(37, 19, 36, asph[2])

    # Damp, Clumped Cold Grey Ash Bed (x=11..36, y=23..36 — ZERO warm glow, ZERO embers!)
    for y in range(23, 37):
        for x in range(11, 37):
            # Damp dark rain-leak stain puddle directly beneath crooked kettle spout (cx=21.5, cy=28.5)
            drip_dist = math.hypot((x - 21.0) * 0.85, (y - 29.0) * 1.35)
            clump = math.sin(x * 0.8 + y * 1.1)
            if y == 23:
                col = asph[2]
            elif drip_dist <= 3.6:
                col = asph[1] if drip_dist < 2.2 else asph[2]
            elif clump > 0.55:
                col = cn[3] if (x + y) % 2 == 0 else pv[4]
            elif clump < -0.45:
                col = pv[2]
            else:
                col = pv[3] if (x * 2 + y) % 3 != 0 else asph[3]
            c.set(x, y, col)

    # 4. Rusted Iron Trivet (五徳) & Cold Dead Charred Firewood Logs in Center Pit (x=16..31, y=26..34)
    # Half-buried flaky rusted iron trivet legs poking out of damp ash
    for tx, ty in ((19, 28), (28, 28), (19, 32), (28, 32)):
        c.set(tx, ty, bk[2])
        c.set(tx, ty + 1, sl[1])

    # Cold dead blackened charred logs crisscrossed lifelessly (with cold white-grey dead ash crust)
    # Log 1: (16, 32) -> (27, 28)
    c.line(16, 32, 27, 28, kr[0])
    c.line(16, 33, 27, 29, ik[0])
    # Log 2: (18, 28) -> (30, 32)
    c.line(18, 28, 30, 32, kr[1])
    c.line(18, 29, 30, 33, kr[0])
    # Cold dead grey-white ash crust & black charcoal chunks (utterly cold, 0 orange/red!)
    for cx0, cy0, ccol in (
        (21, 30, cn[4]), (22, 30, kr[2]), (24, 30, cn[3]), (25, 31, kr[0]),
        (20, 31, pv[4]), (26, 29, cn[3]), (23, 31, kr[1]), (28, 33, pv[3]),
    ):
        c.set(cx0, cy0, ccol)

    # 5. Overhead Crooked Jizaikagi Pothook & Tilted Rusted Iron Tetsubin Kettle (y=0..25)
    # Soot-darkened split bamboo hanging pole descending from ceiling (x=23..25, y=0..12)
    for y in range(0, 13):
        c.set(23, y, dw[1])
        c.set(24, y, sw[1] if y % 4 != 0 else dw[3])
        c.set(25, y, kr[0])
    # Snapped, frayed adjustment rope dangling loose on right (x=27..28, y=0..10)
    c.vline(27, 0, 7, sw[1])
    c.set(28, 8, sw[2])
    c.set(28, 9, sw[1])

    # Crookedly tilted dusty wooden koi counterweight lever (自在鉤の横木, slanted from (19, 11) up to (28, 8))!
    c.line(19, 11, 28, 8, sl[2])
    c.line(19, 12, 28, 9, dw[2])
    c.line(20, 10, 27, 8, st[3])  # grey dust layer along upper spine of wooden fish lever!
    c.set(29, 7, sl[2])           # tilted tail fin
    c.set(29, 9, dw[1])

    # Rusted iron hook rod hanging slightly off-plumb (x=24 -> 23, y=12..17)
    c.line(24, 12, 23, 17, bk[2])
    c.set(23, 17, rt[3])

    # CROOKEDLY HANGING RUSTED IRON TETSUBIN KETTLE (x=18..28, y=16..25)
    # Bail handle slipped off-center on hook so kettle tilts downward-left toward spout!
    c.line(23, 16, 19, 19, kr[2])  # left bail arch
    c.line(23, 16, 27, 20, bk[2])  # right rusted bail arch
    # Tilted cast-iron kettle body (x=19..27, y=19..25, lower on left y=20..25, higher on right y=19..24)
    for y in range(19, 26):
        for x in range(19, 28):
            dx = (x - 23.2) / 4.3
            # Tilt axis down on left
            dy = (y - (22.3 - (x - 23.2) * 0.22)) / 2.9
            if dx * dx + dy * dy > 1.0:
                continue
            # Mottled orange-brown flaky iron rust over dark cast-iron!
            rust = ((x * 3 + y * 5) % 4 == 0) or (y >= 23 and x <= 23)
            if dy > 0.65 or dx > 0.75:
                col = dw[0] if not rust else bk[1]
            elif rust:
                col = rt[4] if (dx < 0.0 and dy < 0.1) else (bk[3] if (x + y) % 2 == 0 else sl[2])
            else:
                col = kr[3] if (dx < -0.15 and dy < 0.0) else (kr[2] if dx < 0.35 else kr[1])
            c.set(x, y, col)

    # Crooked askew rusted kettle lid (x=21..25, y=18..19) & downward-pointing rusted spout on left (x=17..18, y=21..22)!
    c.hline(21, 25, 19, bk[3])
    c.set(22, 18, rt[4])  # askew rusted bronze lid knob
    c.set(24, 19, kr[2])
    c.set(18, 21, bk[3])  # tilted spout
    c.set(17, 22, rt[3])  # spout tip pointing down toward damp stain in ash!

    # 6. Thick Dusty Haunted Cobwebs at Hearth Frame Corners & Bridging Pothook to Kettle!
    # Inner sunken pit corners & frame corners
    c.cobweb_corner(10, 19, 1, 1, 6, cw[3], ib[4])
    c.cobweb_corner(37, 36, -1, -1, 6, cw[3], ib[4])
    c.cobweb_corner(37, 19, -1, 1, 4, ib[5], ib[3])
    # Overhead cobweb bridging bamboo pothook pole down to the crooked kettle bail!
    c.line(23, 12, 19, 19, ib[4])
    c.line(23, 14, 20, 18, cw[3])
    c.line(25, 11, 28, 19, ib[4])
    c.set(21, 15, ib[5])
    c.set(26, 15, cw[3])

    c.save("jp-j07-cobweb-irori-cold")


# ==============================================================================
# QA 4x Contact Sheet Builder (matching j07_b08 convention)
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-torn-shoji-door", 3, 3, "A"),
    ("jp-j07-rotted-tatami-hl", 3, 2, "C"),
    ("jp-j07-abandoned-kotatsu", 3, 2, "B"),
    ("jp-j07-dusty-butsudan", 2, 3, "A"),
    ("jp-j07-overgrown-koi-pnd", 4, 3, "A"),
    ("jp-j07-fallen-bamboo-fnc", 3, 2, "B"),
    ("jp-j07-old-clock-stopped", 2, 3, "A"),
    ("jp-j07-sealed-fusuma-tag", 3, 3, "A"),
    ("jp-j07-creepy-hina-box", 2, 2, "B"),
    ("jp-j07-cobweb-irori-cold", 3, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 344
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
        "J07 Tatami, Kominka & Garden - Batch j07_b09 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (268 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j07-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_torn_shoji_door()
    gen_rotted_tatami_hl()
    gen_abandoned_kotatsu()
    gen_dusty_butsudan()
    gen_overgrown_koi_pnd()
    gen_fallen_bamboo_fnc()
    gen_old_clock_stopped()
    gen_sealed_fusuma_tag()
    gen_creepy_hina_box()
    gen_cobweb_irori_cold()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
