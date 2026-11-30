#!/usr/bin/env python3
"""Pack C: 16 Nocturnal v7 Cyberpunk overhead wall-to-wall spans (8) and walkable street decals (8).

Strict palette & alpha discipline:
- Uses ONLY R(ramp, idx) from tiledata/cyberpunk-city/cyberpunk-fable-night.json (pv=0)
- Binary alpha only: 0 or 255 (av=0)
- Zero pure black (#000000 = 0px)
- Overhead items span x=0..w-1 within y=2..26 with open air below (y=27..31) and zero ground pillars.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
elif str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ALLOWED_RGB, Canvas, R, RAMPS, hash2d  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Helpers for Overhead Spans & Street Decals
# ---------------------------------------------------------------------------
def _catenary_y(x: int, w: int, y_left: float, y_right: float, sag: float) -> float:
    """Smooth parabolic catenary curve from x=0 to x=w-1 with peak sag near center."""
    if w <= 1:
        return y_left
    t = x / float(w - 1)
    base = y_left * (1.0 - t) + y_right * t
    return base + sag * 4.0 * t * (1.0 - t)


def _draw_cable_strand(
    c: Canvas,
    w: int,
    y_left: float,
    y_right: float,
    sag: float,
    *,
    thickness: int = 2,
    hl_ramp: str = "vsteel",
    hl_idx: int = 2,
    core_idx: int = 1,
    seed: int = 11,
) -> list[int]:
    """Draw a continuous anti-gap sagging cable strand across x=0..w-1 and return integer y centerline."""
    ys: list[int] = []
    prev_yi: int | None = None
    for x in range(w):
        yf = _catenary_y(x, w, y_left, y_right, sag)
        yi = int(round(yf))
        ys.append(yi)
        if prev_yi is not None and abs(yi - prev_yi) > 1:
            step = 1 if yi > prev_yi else -1
            for fill_y in range(prev_yi + step, yi, step):
                c.set(x, fill_y, R("ink", core_idx))
        if thickness == 1:
            wet = (hash2d(x, yi, seed) % 5 == 0) and (2 < x < w - 3)
            c.set(x, yi, R(hl_ramp, hl_idx) if wet else R("ink", core_idx))
        elif thickness == 2:
            wet = (hash2d(x // 2, yi, seed) % 3 == 0) and (2 <= x <= w - 3)
            c.set(x, yi, R(hl_ramp, hl_idx) if wet else R("ink", min(2, core_idx + 1)))
            c.set(x, yi + 1, R("ink", 0))
        else:
            # 3px+ heavy bundled feeder cable
            wet = (hash2d(x // 3, yi, seed) % 2 == 0) and (2 <= x <= w - 3)
            c.set(x, yi - 1, R(hl_ramp, hl_idx) if wet else R("ink", 2))
            c.set(x, yi, R("ink", 1 if (x + seed) % 4 else 2))
            c.set(x, yi + 1, R("ink", 0))
            if thickness >= 4:
                c.set(x, yi + 2, R("ink", 0))
        prev_yi = yi
    return ys


def _draw_wall_anchor_plate(
    c: Canvas,
    side: str,
    y0: int,
    y1: int,
    *,
    insulator_ys: tuple[int, ...] = (),
    ramp: str = "vsteel",
) -> None:
    """Draw wall-mounted steel anchor bracket & porcelain insulators at x=0..2 or x=w-3..w-1."""
    if side == "left":
        xs = (0, 1, 2)
        ins_x = 3
    else:
        xs = (c.w - 3, c.w - 2, c.w - 1)
        ins_x = c.w - 4

    for y in range(y0, y1 + 1):
        for x in xs:
            is_border = y in (y0, y1) or (side == "left" and x == 2) or (side == "right" and x == c.w - 3)
            if is_border:
                c.set(x, y, R("ink", 0))
            elif (side == "left" and x == 0) or (side == "right" and x == c.w - 1):
                c.set(x, y, R(ramp, 3 if y < (y0 + y1) // 2 else 2))
            else:
                c.set(x, y, R(ramp, 4 if y == y0 + 1 else 2))
    # Bolt heads
    bolt_x = 1 if side == "left" else c.w - 2
    if y1 - y0 >= 5:
        c.set(bolt_x, y0 + 2, R(ramp, 5))
        c.set(bolt_x, y1 - 2, R("ink", 1))
    # Ceramic spool insulators
    for iy in insulator_ys:
        c.set(ins_x, iy - 1, R("vibushi", 5))
        c.set(ins_x, iy, R("vibushi", 3))
        c.set(ins_x, iy + 1, R("ink", 0))


def _draw_cable_loop(c: Canvas, cx: int, top_y: int, rx: int, ry: int, hl_ramp: str = "vsteel") -> None:
    """Draw a crisp dangling coiled cable loop under an overhead span."""
    cy = top_y + ry
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / max(1.0, float(rx))) ** 2 + ((y - cy) / max(1.0, float(ry))) ** 2
            if 0.48 <= d <= 1.08:
                if y <= cy and x <= cx:
                    c.set(x, y, R(hl_ramp, 2))
                elif d > 0.82:
                    c.set(x, y, R("ink", 0))
                else:
                    c.set(x, y, R("ink", 1))


# ===========================================================================
# PART 1: 8 OVERHEAD WALL-TO-WALL PASSABLE SPANS (role = "overhead")
# ===========================================================================
def build_over_cable_sag_3w() -> Image.Image:
    """1. cp-v1-over-cable-sag-3w (3x2 = 48x32): Kowloon heavy sagging high-voltage cable bundle."""
    c = Canvas(48, 32)

    # Secondary upper taut messenger wire & lower slack telecom drop so side cells stay rich
    _draw_cable_strand(c, 48, 4.0, 4.0, 5.5, thickness=1, hl_ramp="vsteel", hl_idx=3, core_idx=1, seed=19)
    low_ys = _draw_cable_strand(c, 48, 13.0, 14.0, 7.5, thickness=1, hl_ramp="vibushi", hl_idx=2, core_idx=0, seed=29)

    # Primary thick catenary high-voltage cable bundle (Ref #1 top-center silhouette)
    main_ys = _draw_cable_strand(c, 48, 6.5, 7.0, 10.5, thickness=3, hl_ramp="vsteel", hl_idx=3, core_idx=1, seed=7)

    # Extra wet rain specular glints along upper ridge of main bundle
    for x in (6, 7, 13, 14, 21, 22, 23, 30, 31, 39, 40):
        c.set(x, main_ys[x] - 1, R("vsteel", 4 if x in (22, 30) else 2))

    # Vertical messenger hangers & yellow cable-tie bands bundling strands together
    for hx in (11, 24, 36):
        top_h = int(round(_catenary_y(hx, 48, 4.0, 4.0, 5.5)))
        c.vline(hx, top_h, main_ys[hx] + 1, R("vsteel", 2))
        c.set(hx, main_ys[hx], R("amber", 4))

    # Dangling coiled service wire loop near center-left (y=16..25, leaving y=27..31 clear!)
    _draw_cable_loop(c, 19, main_ys[19] + 1, 3, 4, hl_ramp="vsteel")
    # Small weatherproof cast-iron splice pod at x=30..33
    sy = main_ys[31]
    c.fill_rect(30, sy - 1, 5, 4, R("ink", 0))
    c.fill_rect(31, sy, 3, 2, R("vsteel", 2))
    c.set(32, sy, R("amber", 5))
    # Short slack pigtail tying lower wire at x=28
    c.vline(28, main_ys[28] + 1, low_ys[28], R("ink", 1))

    # Left & right heavy steel wall anchor brackets (x=0..2 and x=45..47, y=3..18)
    _draw_wall_anchor_plate(c, "left", 3, 18, insulator_ys=(4, 7, 13))
    _draw_wall_anchor_plate(c, "right", 3, 18, insulator_ys=(4, 7, 14))
    return c.im


def build_over_cable_sag_4w() -> Image.Image:
    """2. cp-v1-over-cable-sag-4w (4x2 = 64x32): Intersecting X-crossed sagging fiber-optic cable bundles."""
    c = Canvas(64, 32)

    # Background auxiliary slack wire dipping cleanly into lower row across span
    _draw_cable_strand(c, 64, 15.0, 14.0, 7.0, thickness=1, hl_ramp="vsteel", hl_idx=2, core_idx=1, seed=41)

    # Bundle A: High-left (y=4) -> Low-right (y=13) sagging catenary bundle
    ys_a = _draw_cable_strand(c, 64, 4.0, 13.0, 9.5, thickness=3, hl_ramp="vsteel", hl_idx=3, core_idx=1, seed=53)

    # Bundle B: Low-left (y=13) -> High-right (y=3.5) intersecting X-wise with cyan-washed fiber jacket
    ys_b = _draw_cable_strand(c, 64, 13.0, 3.5, 9.5, thickness=3, hl_ramp="cyanwash", hl_idx=4, core_idx=1, seed=67)

    # Accent thin cyan fiber-optic tracer thread woven along Bundle B
    for x in range(4, 60, 3):
        c.set(x, ys_b[x] - 1, R("cyan", 4 if x % 6 == 0 else 2))

    # Dangling fiber expansion loop on right side of intersection (x=42..48, y=16..24)
    _draw_cable_loop(c, 45, ys_a[45], 3, 3, hl_ramp="cyanwash")

    # Weatherproof 3/4 optical splice junction box at the X-crossing (x=27..36, y=13..20)
    c.fill_rect(27, 13, 10, 8, R("ink", 0))
    c.hline(28, 35, 13, R("vsteel", 4))
    c.fill_rect(28, 14, 8, 2, R("vsteel", 3))
    c.fill_rect(28, 16, 8, 4, R("vsteel", 1))
    c.vline(28, 14, 19, R("vsteel", 3))
    # Glowing cyan fiber-link indicator LED + magenta secondary LED
    c.set(30, 17, R("cyan", 6))
    c.set(31, 17, R("cyan", 4))
    c.set(34, 17, R("magenta", 5))
    # Bottom strain-relief grommets
    c.set(29, 21, R("vsteel", 2))
    c.set(34, 21, R("vsteel", 2))

    # Cable tie clamps along both spans
    for cx in (12, 20, 44, 52):
        c.vline(cx, ys_a[cx] - 1, ys_a[cx] + 1, R("vsteel", 4))
        c.vline(cx, ys_b[cx] - 1, ys_b[cx] + 1, R("vsteel", 3))

    # Wall anchor plates at x=0..2 and x=61..63 (y=2..19)
    _draw_wall_anchor_plate(c, "left", 2, 19, insulator_ys=(4, 13, 16))
    _draw_wall_anchor_plate(c, "right", 2, 19, insulator_ys=(4, 13, 15))
    return c.im


def _draw_chochin_lantern(c: Canvas, cx: int, top_y: int, rx: int = 4, h: int = 11) -> None:
    """Draw a glowing ribbed red/orange chochin paper lantern with brass collar & bottom tassel."""
    # Suspension cord & top black lacquer collar
    c.hline(cx - 2, cx + 2, top_y, R("ink", 0))
    c.hline(cx - 1, cx + 1, top_y, R("amber", 4))

    body_y0 = top_y + 1
    body_y1 = top_y + h - 2
    mid_y = (body_y0 + body_y1) / 2.0
    ry = max(1.0, (body_y1 - body_y0) / 2.0 + 0.6)

    for y in range(body_y0, body_y1 + 1):
        dy = (y - mid_y) / ry
        span = int(round(rx * math.sqrt(max(0.15, 1.0 - dy * dy * 0.72))))
        is_rib = (y - body_y0) % 3 == 2
        for x in range(cx - span, cx + span + 1):
            dx = abs(x - cx) / max(1.0, float(span))
            if x in (cx - span, cx + span):
                c.set(x, y, R("lantern", 0) if dx > 0.85 else R("crimson", 1))
            elif is_rib:
                c.set(x, y, R("lantern", 2 if abs(x - cx) <= 1 else 1))
            else:
                core_d = math.sqrt((dx * 0.85) ** 2 + (dy * 0.85) ** 2)
                if core_d < 0.34:
                    c.set(x, y, R("amber", 6))
                elif core_d < 0.58:
                    c.set(x, y, R("lantern", 5))
                elif core_d < 0.80:
                    c.set(x, y, R("lantern", 4))
                else:
                    c.set(x, y, R("crimson", 3 if x < cx else 2))

    # Bottom collar & hanging crimson/gold tassel
    bot_y = top_y + h - 1
    c.hline(cx - 2, cx + 2, bot_y, R("ink", 0))
    c.set(cx, bot_y, R("amber", 4))
    c.set(cx, bot_y + 1, R("amber", 5))
    c.set(cx, bot_y + 2, R("crimson", 4))
    c.set(cx - 1, bot_y + 2, R("lantern", 2))


def build_over_cable_lantern_3w() -> Image.Image:
    """3. cp-v1-over-cable-lantern-3w (3x2 = 48x32): Alley sagging cord with 3 glowing red chochin lanterns."""
    c = Canvas(48, 32)

    # Diagonal wall guy-wires from lower wall hooks (y=17) up into main cord at x=6 and x=41
    for i in range(7):
        c.set(1 + i, 17 - i * 2, R("ink", 1))
        c.set(46 - i, 17 - i * 2, R("ink", 1))

    # Sagging black twin power cord across x=0..47
    cord_ys = _draw_cable_strand(c, 48, 4.0, 4.0, 6.5, thickness=2, hl_ramp="vsteel", hl_idx=2, core_idx=1, seed=71)

    # Small warm festoon fairy bulbs between lanterns at x=16 and x=31
    for bx in (16, 31):
        by = cord_ys[bx] + 2
        c.set(bx, by - 1, R("ink", 0))
        c.set(bx, by, R("amber", 6))
        c.set(bx, by + 1, R("lantern", 4))

    # 3 glowing red/orange ribbed chochin lanterns (tassels end at y=22..25, keeping y=27..31 clear!)
    for lx, rx_w in ((9, 4), (24, 4), (38, 4)):
        ly = cord_ys[lx] + 2
        c.vline(lx, cord_ys[lx] + 1, ly, R("ink", 0))
        _draw_chochin_lantern(c, lx, ly, rx=rx_w, h=11)

    # Wall anchor brackets at x=0..2 and x=45..47
    _draw_wall_anchor_plate(c, "left", 3, 18, insulator_ys=(4,))
    _draw_wall_anchor_plate(c, "right", 3, 18, insulator_ys=(4,))
    return c.im


def build_over_cable_neon_4w() -> Image.Image:
    """4. cp-v1-over-cable-neon-4w (4x2 = 64x32): Night-market twin cables with '2077' & 'ネオン' mini-signs."""
    c = Canvas(64, 32)

    # Twin overhead power cables spanning x=0..63
    top_ys = _draw_cable_strand(c, 64, 3.0, 3.0, 4.0, thickness=2, hl_ramp="vsteel", hl_idx=3, core_idx=1, seed=83)
    mid_ys = _draw_cable_strand(c, 64, 6.5, 6.5, 4.5, thickness=2, hl_ramp="vsteel", hl_idx=2, core_idx=1, seed=89)

    # Wall anchor brackets + lower conduit tie at x=0..1 and x=62..63 reaching y=18
    for y in range(2, 19):
        c.set(0, y, R("vsteel", 3 if y < 10 else 2))
        c.set(1, y, R("ink", 0))
        c.set(62, y, R("ink", 0))
        c.set(63, y, R("vsteel", 3 if y < 10 else 2))

    # Center inline power ballast box at x=28..30, y=6..10
    c.fill_rect(28, 6, 3, 5, R("vsteel", 2))
    c.stroke_rect(28, 6, 3, 5, R("ink", 0))
    c.set(29, 8, R("amber", 5))

    # --- Left Hanging Neon Mini-Sign: "2077" in magenta (x=2..28, y=11..23) ---
    for hx in (6, 24):
        c.vline(hx, top_ys[hx] + 1, 11, R("vsteel", 3))
    c.fill_rect(2, 11, 27, 13, R("ink", 0))
    c.stroke_rect(2, 11, 27, 13, R("vsteel", 2))
    # Glowing magenta corner neon framing rails
    c.hline(3, 27, 11, R("magenta", 4))
    c.hline(5, 25, 23, R("magenta", 3))
    c.vline(2, 12, 15, R("magenta", 5))
    c.vline(28, 19, 22, R("magenta", 5))
    c.draw_galmuri("2077", 4, 13, "magenta", 7, halo_rmp="crimson", halo_idx=2, spacing=1)

    # --- Right Hanging Neon Mini-Sign: "ネオン" in cyan (x=30..61, y=12..24) ---
    for hx in (35, 57):
        c.vline(hx, mid_ys[hx] + 1, 12, R("vsteel", 3))
    c.fill_rect(30, 12, 32, 13, R("ink", 0))
    c.stroke_rect(30, 12, 32, 13, R("vsteel", 2))
    c.hline(31, 60, 12, R("cyan", 4))
    c.hline(33, 58, 24, R("cyan", 3))
    c.vline(30, 13, 16, R("cyan", 5))
    c.vline(61, 20, 23, R("cyan", 5))
    c.draw_galmuri("ネオン", 32, 14, "cyan", 7, halo_rmp="vglass", halo_idx=2, spacing=1)

    # Small coiled power pigtail between signs (x=28..30, y=14..18)
    c.hline(28, 30, 16, R("ink", 1))
    c.set(29, 17, R("vsteel", 2))
    return c.im


def build_over_banner_cyber_4w() -> Image.Image:
    """5. cp-v1-over-banner-cyber-4w (4x2 = 64x32): Steel truss bar + '電脳街' glowing cyber arch banner."""
    c = Canvas(64, 32)

    # Diagonal wall-corbel steel struts at x=0..6 and x=57..63 (y=7..19) — zero ground pillars!
    for i in range(6):
        c.set(1 + i, 18 - i * 2, R("vsteel", 3))
        c.set(2 + i, 18 - i * 2, R("ink", 0))
        c.set(62 - i, 18 - i * 2, R("vsteel", 2))
        c.set(61 - i, 18 - i * 2, R("ink", 0))
    _draw_wall_anchor_plate(c, "left", 2, 19)
    _draw_wall_anchor_plate(c, "right", 2, 19)

    # Wall-to-wall 3/4 steel box-truss gantry bar across x=0..63, y=3..7
    c.hline(0, 63, 2, R("ink", 0))
    c.hline(0, 63, 3, R("vsteel", 5))  # 3/4 top flange highlight
    c.fill_rect(0, 4, 64, 3, R("ink", 1))
    for x in range(2, 62):
        phase = x % 6
        if phase in (0, 3):
            c.vline(x, 4, 6, R("vsteel", 3))
        elif phase == 1:
            c.set(x, 4, R("vsteel", 4))
            c.set(x, 5, R("vsteel", 2))
        elif phase == 2:
            c.set(x, 5, R("vsteel", 2))
            c.set(x, 6, R("vsteel", 3))
        elif phase == 4:
            c.set(x, 6, R("vsteel", 3))
            c.set(x, 5, R("vsteel", 2))
        else:
            c.set(x, 5, R("vsteel", 2))
            c.set(x, 4, R("vsteel", 3))
    c.hline(0, 63, 7, R("vsteel", 2))
    c.hline(0, 63, 8, R("ink", 0))

    # 4 vertical suspension clamps holding banner (y=7..10)
    for sx in (12, 24, 39, 51):
        c.fill_rect(sx, 7, 2, 3, R("vsteel", 4))

    # Suspended Cyber-Arch Banner Board (x=7..56, y=9..24)
    c.fill_rect(8, 9, 48, 15, R("ink", 0))
    # Chamfered octagonal corners
    c.hline(9, 54, 9, R("vsteel", 4))
    c.hline(8, 55, 10, R("magenta", 5))
    c.hline(8, 55, 23, R("magenta", 4))
    c.hline(10, 53, 24, R("ink", 0))
    c.vline(7, 11, 22, R("vsteel", 3))
    c.vline(56, 11, 22, R("vsteel", 2))
    c.vline(8, 11, 22, R("cyan", 5))
    c.vline(55, 11, 22, R("cyan", 5))

    # Side cyber chevron arrows (<< on left x=11..14, >> on right x=49..52)
    for dy, ox in ((-2, 2), (-1, 1), (0, 0), (1, 1), (2, 2)):
        c.set(11 + ox, 16 + dy, R("magenta", 6 if dy == 0 else 4))
        c.set(13 + ox, 16 + dy, R("cyan", 5 if dy == 0 else 3))
        c.set(52 - ox, 16 + dy, R("magenta", 6 if dy == 0 else 4))
        c.set(50 - ox, 16 + dy, R("cyan", 5 if dy == 0 else 3))

    # Glowing "電脳街" title centered at x=18..46, y=12..20
    c.draw_galmuri("電脳街", 18, 12, "cyan", 7, halo_rmp="neonpurp", halo_idx=3, spacing=1)

    # Small amber warning beacons under banner corners (y=24..25)
    for bx in (12, 51):
        c.set(bx, 24, R("vsteel", 2))
        c.set(bx, 25, R("amber", 5))
    return c.im


def build_over_pipe_bridge_4w() -> Image.Image:
    """6. cp-v1-over-pipe-bridge-4w (4x2 = 64x32): Overhead insulated steel & copper industrial pipe bridge."""
    c = Canvas(64, 32)

    # Upper main insulated steel cryo/steam pipe (x=0..63, y=4..10)
    c.hline(0, 63, 4, R("ink", 0))
    c.hline(0, 63, 5, R("vpipe", 6))
    c.hline(0, 63, 6, R("vpipe", 5))
    c.hline(0, 63, 7, R("vpipe", 3))
    c.hline(0, 63, 8, R("vpipe", 2))
    c.hline(0, 63, 9, R("vpipe", 1))
    c.hline(0, 63, 10, R("ink", 0))

    # Glowing cyan cryo-coolant sight-glass section on upper pipe (x=41..48, y=5..8)
    c.fill_rect(41, 5, 8, 4, R("ink", 0))
    c.hline(42, 47, 6, R("cyan", 6))
    c.hline(42, 47, 7, R("cyan", 4))

    # Lower high-pressure oxidized copper/rust pipe (x=0..63, y=13..18)
    c.hline(0, 63, 13, R("ink", 0))
    c.hline(0, 63, 14, R("amber", 4))
    c.hline(0, 63, 15, R("rust", 5))
    c.hline(0, 63, 16, R("rust", 3))
    c.hline(0, 63, 17, R("rust", 1))
    c.hline(0, 63, 18, R("ink", 0))

    # Bolted steel pipe-rack hanger frames & raised flange rings at x=12, 26, 39, 52
    for fx in (12, 26, 39, 52):
        # Vertical rack tie bar
        c.fill_rect(fx, 3, 3, 17, R("ink", 0))
        c.vline(fx + 1, 3, 19, R("vsteel", 4))
        c.set(fx + 1, 5, R("vsteel", 6))
        c.set(fx + 1, 14, R("vsteel", 5))
        c.set(fx, 11, R("vsteel", 2))
        c.set(fx + 2, 11, R("vsteel", 2))

    # Round analog pressure gauge at x=18..22, y=9..13
    c.fill_rect(18, 9, 5, 5, R("ink", 0))
    c.fill_rect(19, 10, 3, 3, R("vsteel", 7))
    c.set(20, 11, R("crimson", 5))
    c.set(21, 10, R("crimson", 4))

    # Crimson shutoff valve handwheel on lower pipe (x=31..35, y=16..21)
    c.vline(33, 16, 18, R("vsteel", 3))
    c.fill_rect(31, 18, 5, 4, R("ink", 0))
    c.hline(32, 34, 19, R("crimson", 5))
    c.hline(32, 34, 20, R("redvend", 3))

    # Underslung sagging armored conduit cable (x=3..60, y=19..24)
    for x in range(3, 61):
        sag_y = 19 + int(round(4.2 * math.sin(((x - 3) / 57.0) * math.pi)))
        c.set(x, sag_y, R("vsteel", 2 if x % 3 == 0 else 1))
        c.set(x, sag_y + 1, R("ink", 0))

    # Heavy wall penetration collars & hazard-striped brackets at x=0..3 and x=60..63 (NO ground pillars!)
    for side_x0 in (0, 60):
        c.fill_rect(side_x0, 2, 4, 20, R("vsteel", 2))
        c.stroke_rect(side_x0, 2, 4, 20, R("ink", 0))
        for y in range(4, 20):
            c.set(side_x0 + 1, y, R("amber", 4) if (y // 2) % 2 == 0 else R("ink", 1))
            c.set(side_x0 + 2, y, R("vsteel", 4 if y in (5, 14) else 2))
    return c.im


def build_over_laundry_wires_3w() -> Image.Image:
    """7. cp-v1-over-laundry-wires-3w (3x2 = 48x32): Kowloon tangled tenement wires with waterproof tarp & rags."""
    c = Canvas(48, 32)

    # 3 tangled slum wires spanning x=0..47
    top_ys = _draw_cable_strand(c, 48, 4.0, 3.5, 3.5, thickness=1, hl_ramp="vsteel", hl_idx=3, core_idx=1, seed=101)
    mid_ys = _draw_cable_strand(c, 48, 8.0, 9.0, 5.5, thickness=2, hl_ramp="vsteel", hl_idx=2, core_idx=1, seed=107)
    _draw_cable_strand(c, 48, 14.0, 13.0, 6.0, thickness=1, hl_ramp="vibushi", hl_idx=2, core_idx=0, seed=113)

    # Draped dark-blue waterproof polymer tarp on left-center (x=7..19, y=6..23)
    tarp_bottoms = [20, 21, 22, 23, 23, 22, 21, 22, 23, 22, 21, 20, 19]
    for idx, x in enumerate(range(7, 20)):
        ty0 = top_ys[x]
        ty1 = tarp_bottoms[idx]
        fold = idx % 4
        for y in range(ty0, ty1 + 1):
            if x in (7, 19) or y in (ty0, ty1):
                c.set(x, y, R("ink", 0))
            elif y == ty0 + 1:
                c.set(x, y, R("vurethane", 5))
            elif fold == 1:
                c.set(x, y, R("vurethane", 4 if y < 15 else 3))
            elif fold == 3:
                c.set(x, y, R("vurethane", 1))
            else:
                c.set(x, y, R("vurethane", 3 if y < 14 else 2))
        # Wet rain highlight along main fold ridge
        if fold == 1 and ty1 - ty0 >= 6:
            c.vline(x, ty0 + 2, ty0 + 6, R("vglass", 4))
    # Brass tarp grommet clips on wire
    for cx in (9, 14, 18):
        c.set(cx, top_ys[cx], R("amber", 5))

    # Draped rust/cedar work cloth / tenement rag on right-center (x=28..36, y=9..22)
    rag_bottoms = [19, 20, 22, 22, 21, 20, 21, 20, 18]
    for idx, x in enumerate(range(28, 37)):
        ry0 = mid_ys[x] - 1
        ry1 = rag_bottoms[idx]
        fold = idx % 3
        for y in range(ry0, ry1 + 1):
            if x in (28, 36) or y in (ry0, ry1):
                c.set(x, y, R("ink", 0))
            elif y == 15:
                c.set(x, y, R("amber", 5 if fold != 2 else 3))  # high-vis work stripe
            elif fold == 0:
                c.set(x, y, R("rust", 4 if y < 15 else 3))
            elif fold == 1:
                c.set(x, y, R("vcedar", 3))
            else:
                c.set(x, y, R("rust", 2))
    c.set(30, mid_ys[30] - 1, R("cyan", 5))
    c.set(34, mid_ys[34] - 1, R("amber", 5))

    # Coiled cable loops hanging at x=23 and x=40
    _draw_cable_loop(c, 23, mid_ys[23] + 1, 2, 4, hl_ramp="vsteel")
    _draw_cable_loop(c, 40, mid_ys[40] + 1, 2, 3, hl_ramp="vsteel")
    c.set(23, mid_ys[23] + 1, R("cyan", 4))  # cyan electrical tape wrap

    # Rusted tenement wall outrigger brackets at x=0..2 and x=45..47
    _draw_wall_anchor_plate(c, "left", 3, 18, insulator_ys=(4, 8), ramp="rust")
    _draw_wall_anchor_plate(c, "right", 3, 18, insulator_ys=(4, 9), ramp="rust")
    return c.im


def build_over_holo_ribbon_4w() -> Image.Image:
    """8. cp-v1-over-holo-ribbon-4w (4x2 = 64x32): Megacorp wall emitters + 'KAZE +' scanline holo ribbon."""
    c = Canvas(64, 32)

    # Overhead sleek micro-conduit stabilizer bar (x=0..63, y=3..4)
    c.hline(0, 63, 3, R("vsteel", 3))
    c.hline(0, 63, 4, R("ink", 0))

    # Left & Right sleek Megacorp wall-mounted holographic emitter pods (x=0..5, x=58..63, y=6..23)
    for side in ("left", "right"):
        x0 = 0 if side == "left" else 58
        lens_x = 5 if side == "left" else 58
        c.fill_rect(x0, 6, 6, 17, R("ink", 0))
        c.fill_rect(x0 + 1, 7, 4, 15, R("vsteel", 2))
        c.hline(x0 + 1, x0 + 4, 7, R("vsteel", 5))
        c.hline(x0 + 1, x0 + 4, 14, R("ink", 1))
        # Glowing vertical cyan projector aperture lens
        c.vline(lens_x, 9, 20, R("cyan", 6))
        c.vline(lens_x, 11, 18, R("cyan", 7))
        # Converging projection light-fan lines (binary opaque pixels, comb-spaced)
        step = 1 if side == "left" else -1
        c.set(lens_x + step, 10, R("cyanwash", 4))
        c.set(lens_x + step * 2, 9, R("holoblue", 4))
        c.set(lens_x + step, 14, R("cyan", 5))
        c.set(lens_x + step, 19, R("cyanwash", 4))
        c.set(lens_x + step * 2, 20, R("holoblue", 4))

    # Floating Scanline Holographic Ticker Ribbon (x=8..55, y=8..23)
    # Segmented top & bottom laser framing rails
    for x in range(8, 56):
        if x % 6 != 4:
            c.set(x, 8, R("cyan", 6 if x % 3 == 0 else 4))
            c.set(x, 23, R("magenta", 5 if x < 20 or x > 43 else 4))
        if x in (9, 10, 53, 54):
            c.vline(x, 9, 22, R("cyan", 5))

    # Horizontal scanline field (y=9..22, x=10..53) with open 1px notch corners for floating holo feel
    for y in range(9, 23):
        is_bright_scan = y % 2 == 0
        for x in range(10, 54):
            if y in (9, 22) and x in (10, 11, 52, 53):
                continue
            if is_bright_scan:
                c.set(x, y, R("holoblue", 2 if 15 <= x <= 48 else 3))
            else:
                c.set(x, y, R("holoblue", 0))

    # Magenta cyber data-equalizer bars flanking text (x=11..13 and x=49..52)
    for ry, lx1, rx0 in ((11, 13, 49), (13, 12, 50), (15, 14, 48), (17, 13, 49), (19, 12, 50)):
        c.hline(11, lx1, ry, R("magenta", 5))
        c.hline(rx0, 52, ry, R("magenta", 5))

    # Crisp holographic ticker text "KAZE" in cyan + "+" in hot neon magenta (zero overlap!)
    c.draw_galmuri("KAZE", 15, 11, "cyan", 7, halo_rmp="holoblue", halo_idx=3, spacing=1)
    c.draw_galmuri("+", 41, 11, "magenta", 7, halo_rmp="crimson", halo_idx=3, spacing=1)
    return c.im


# ===========================================================================
# PART 2: 8 WALKABLE STREET-HARDWARE & GROUND DECALS (role = "ground_decal")
# ===========================================================================
def build_decal_drain_grate() -> Image.Image:
    """9. cp-v1-decal-drain-grate (1x1 = 16x16): Recessed square cast-iron street storm drain with 5 vertical bars."""
    c = Canvas(16, 16)

    # Recessed cast-iron frame at x=2..14, y=2..13 (perfectly symmetric 6 dark slots + 5 vertical iron bars)
    c.fill_rect(2, 2, 13, 12, R("ink", 0))
    for cx, cy in ((2, 2), (14, 2), (2, 13), (14, 13)):
        c.set(cx, cy, R("wetslate", 1))

    # Beveled vsteel[1..3] outer rim
    c.hline(3, 13, 2, R("vsteel", 1))
    c.vline(2, 3, 12, R("vsteel", 1))
    c.hline(3, 13, 13, R("vsteel", 3))
    c.vline(14, 3, 12, R("vsteel", 3))
    c.hline(3, 13, 3, R("vsteel", 2))
    c.hline(3, 13, 12, R("vsteel", 2))
    c.set(3, 3, R("rust", 2))
    c.set(13, 12, R("vsteel", 3))

    # Dark storm-pit interior (x=3..13, y=4..11): 6 dark ink[0] slots + 5 vertical iron bars at x=4, 6, 8, 10, 12
    c.fill_rect(3, 4, 11, 8, R("ink", 0))
    # Horizontal stiffening cross-rib at y=7..8
    c.hline(3, 13, 7, R("vsteel", 1))
    c.hline(3, 13, 8, R("ink", 1))
    for bx in (4, 6, 8, 10, 12):
        for y in range(4, 12):
            if y in (4, 7):
                c.set(bx, y, R("vsteel", 3))
            elif y == 11:
                c.set(bx, y, R("vsteel", 1))
            else:
                c.set(bx, y, R("vsteel", 2))
    c.set(10, 9, R("rust", 2))
    return c.im


def build_decal_iron_manhole() -> Image.Image:
    """10. cp-v1-decal-iron-manhole (2x2 = 32x32): Foreshortened 3/4 circular cast-iron waffle manhole cover."""
    c = Canvas(32, 32)
    cx, cy = 15.5, 15.5
    rx, ry = 11.0, 9.5

    for y in range(4, 28):
        for x in range(3, 29):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if d > 1.10:
                continue
            if d > 1.00:
                # Recessed wet road seam collar
                c.set(x, y, R("ink", 0) if dy < 0 else R("wetslate", 2))
            elif d > 0.80:
                # Heavy beveled cast-iron outer ring
                if dx + dy < -0.35:
                    c.set(x, y, R("vsteel", 4))
                elif dx + dy > 0.45:
                    c.set(x, y, R("vsteel", 1))
                else:
                    c.set(x, y, R("rust", 2) if (hash2d(x, y, 131) % 7 == 0) else R("vsteel", 2))
            elif d > 0.70:
                # Deep circular cover seating groove
                c.set(x, y, R("ink", 0))
            else:
                # Embossed waffle-grid cast-iron cover disc
                gx = (x - 4) % 3
                gy = (y - 5) % 3
                if gx == 0 or gy == 0:
                    # Raised waffle iron ribs
                    if gx == 0 and gy == 0:
                        c.set(x, y, R("vsteel", 4 if dx + dy < 0.2 else 3))
                    elif (x + y) % 5 == 0:
                        c.set(x, y, R("rust", 3))
                    else:
                        c.set(x, y, R("vibushi", 3 if dy <= 0 else 2))
                else:
                    # Recessed dark waffle pockets
                    c.set(x, y, R("ink", 1 if gx == 1 and gy == 1 else 0))

    # Pry-bar lift notches on left & right of inner cover edge
    c.fill_rect(7, 15, 2, 2, R("ink", 0))
    c.fill_rect(23, 15, 2, 2, R("ink", 0))

    # Central stamped cast-iron utility boss (x=13..18, y=13..18)
    c.fill_rect(13, 14, 6, 4, R("ink", 0))
    c.fill_rect(14, 14, 4, 4, R("vsteel", 3))
    c.hline(14, 17, 14, R("vsteel", 4))
    c.set(15, 15, R("ink", 1))
    c.set(16, 16, R("rust", 2))
    return c.im


def build_decal_crosswalk_h() -> Image.Image:
    """11. cp-v1-decal-crosswalk-h (4x2 = 64x32): 4 horizontal weathered zebra stripes + cyan LED end-studs."""
    c = Canvas(64, 32)

    # 4 horizontal stripes at y=4..6, 11..13, 18..20, 25..27 (3px tall, spaced every 7px, x=4..59)
    for s_idx, y0 in enumerate((4, 11, 18, 25)):
        # Left & right smart-road cyan LED end-studs (x=4..5 and x=58..59)
        for sx in (4, 58):
            c.fill_rect(sx, y0, 2, 3, R("ink", 1))
            c.set(sx, y0 + 1, R("cyan", 6 if sx == 4 else 4))
            c.set(sx + 1, y0 + 1, R("cyan", 4 if sx == 4 else 6))

        # Weathered painted thermoplastic road stripe (x=7..56)
        for x in range(7, 57):
            # Subtle tire-track wear zones around x=19..23 and x=41..45
            in_tire = (19 <= x <= 23) or (41 <= x <= 45)
            hv = hash2d(x, y0, 151 + s_idx * 13) & 0xFF
            if in_tire and hv < 95:
                if hv > 45:
                    c.set(x, y0 + 1, R("wetslate", 3))
                continue
            if x in (7, 56):
                c.vline(x, y0, y0 + 2, R("vsteel", 3))
                continue
            # Top edge highlight, mid road paint, bottom wet thickness bevel
            top_col = R("cyanwash", 5) if (hv > 225) else R("vsteel", 5 if hv > 90 else 4)
            mid_col = R("vsteel", 5 if hv > 140 else 4)
            bot_col = R("wetslate", 4) if in_tire else R("vsteel", 3)
            c.set(x, y0, top_col)
            c.set(x, y0 + 1, mid_col)
            if not (hv < 35):
                c.set(x, y0 + 2, bot_col)
    return c.im


def build_decal_crosswalk_v() -> Image.Image:
    """12. cp-v1-decal-crosswalk-v (2x4 = 32x64): 4 vertical weathered zebra stripes + cyan LED end-studs."""
    c = Canvas(32, 64)

    # 4 vertical stripes at x=3..6, 10..13, 17..20, 24..27 (4px wide, spaced every 7px, y=4..59)
    for s_idx, x0 in enumerate((3, 10, 17, 24)):
        # Top & bottom flush smart-road cyan LED end-studs (y=4..5 and y=58..59)
        for sy in (4, 58):
            c.fill_rect(x0, sy, 4, 2, R("ink", 1))
            c.hline(x0 + 1, x0 + 2, sy if sy == 58 else sy + 1, R("cyan", 6))
            c.hline(x0 + 1, x0 + 2, sy + 1 if sy == 58 else sy, R("cyan", 4))

        # Weathered painted vertical zebra bar (y=7..56)
        for y in range(7, 57):
            in_tire = (20 <= y <= 24) or (40 <= y <= 44)
            hv = hash2d(x0, y, 173 + s_idx * 17) & 0xFF
            if in_tire and hv < 95:
                if hv > 45:
                    c.hline(x0 + 1, x0 + 2, y, R("wetslate", 3))
                continue
            if y in (7, 56):
                c.hline(x0, x0 + 3, y, R("vsteel", 3))
                continue
            c.set(x0, y, R("cyanwash", 5) if hv > 225 else R("vsteel", 5 if hv > 100 else 4))
            c.set(x0 + 1, y, R("vsteel", 5 if hv > 130 else 4))
            c.set(x0 + 2, y, R("vsteel", 4))
            if hv >= 35:
                c.set(x0 + 3, y, R("wetslate", 4) if in_tire else R("vsteel", 3))
    return c.im


def build_decal_hazard_stripe() -> Image.Image:
    """13. cp-v1-decal-hazard-stripe (3x1 = 48x16): Curb-edge yellow & dark-slate 45-deg hazard warning band."""
    c = Canvas(48, 16)

    # Curb warning band across x=0..47, y=4..11 (seamless-friendly 8px period!)
    for y in range(4, 12):
        for x in range(0, 48):
            if y == 4:
                c.set(x, y, R("sconcrete", 3 if x % 8 else 2))
                continue
            if y == 11:
                c.set(x, y, R("ink", 0))
                continue
            band = (x + y) % 8
            hv = hash2d(x, y, 191) & 0xFF
            if band < 4:
                # Painted yellow hazard diagonal
                if hv < 22:
                    c.set(x, y, R("wetslate", 2))  # minor road chip
                elif y == 5:
                    c.set(x, y, R("amber", 5))
                elif y <= 8:
                    c.set(x, y, R("amber", 4 if band in (1, 2) else 3))
                else:
                    c.set(x, y, R("amber", 3))
            else:
                # Dark-slate hazard diagonal
                c.set(x, y, R("wetslate", 1) if (y == 5 and hv > 140) else R("ink", 1))

    # Recessed amber curb reflector studs at x=11 and x=35
    for rx in (11, 35):
        c.fill_rect(rx, 7, 2, 2, R("ink", 0))
        c.set(rx, 7, R("amber", 6))
    return c.im


def build_decal_floor_cables() -> Image.Image:
    """14. cp-v1-decal-floor-cables (2x2 = 32x32): Snaking street cables under yellow/black rubber speed ramp."""
    c = Canvas(32, 32)

    # 3 snaking heavy power/fiber cables running horizontally across x=1..30
    cable_specs = [
        (10.0, 1.3, 0.0, "vsteel", 2),
        (15.0, 1.6, 1.8, "cyan", 3),
        (20.5, 1.4, 3.5, "vsteel", 2),
    ]
    for base_y, amp, phase, hl_r, hl_i in cable_specs:
        for x in range(1, 31):
            cy = int(round(base_y + amp * math.sin(x * 0.28 + phase)))
            c.set(x, cy - 1, R(hl_r, hl_i) if x % 2 == 0 else R("ink", 2))
            c.set(x, cy, R("ink", 1))
            c.set(x, cy + 1, R("ink", 0))

    # Modular 3-segment yellow/black rubber cable-protector speed ramp in center (x=9..22, y=5..26)
    # Outer road contact shadow
    c.vline(23, 6, 26, R("wetslate", 0))
    c.hline(10, 23, 26, R("wetslate", 0))

    for y in range(5, 26):
        is_joint = y in (12, 19)
        for x in range(9, 23):
            if y in (5, 25) or x in (9, 22):
                c.set(x, y, R("ink", 0))
            elif x in (10, 11):
                # Left sloped black rubber wheel ramp with traction ribs
                c.set(x, y, R("wetslate", 2) if (y % 2 == 0 and x == 10) else R("ink", 1))
            elif x in (20, 21):
                # Right sloped black rubber wheel ramp
                c.set(x, y, R("ink", 2 if (y % 2 == 0 and x == 20) else 0))
            elif is_joint:
                # Modular dog-bone interlock seam
                c.set(x, y, R("amber", 3) if x in (14, 17) else R("ink", 1))
            else:
                # Hinged bright yellow safety lid cover (x=12..19)
                if x == 12:
                    c.set(x, y, R("amber", 6))
                elif x == 19:
                    c.set(x, y, R("amber", 3))
                else:
                    c.set(x, y, R("amber", 5 if y % 2 == 0 else 4))
    return c.im


def build_decal_oil_slick() -> Image.Image:
    """15. cp-v1-decal-oil-slick (2x2 = 32x32): Dark waste-oil puddle with subtle rainbow sheen & 2 neon flyers."""
    c = Canvas(32, 32)

    # Organic two-lobe waste-oil puddle mask (x=4..25, y=7..25)
    lobes = [(14.5, 15.5, 9.2, 6.8), (20.5, 18.5, 6.0, 4.8)]
    inside: set[tuple[int, int]] = set()
    dist_map: dict[tuple[int, int], float] = {}
    for y in range(6, 27):
        for x in range(3, 28):
            best = 99.0
            for lx, ly, rx, ry in lobes:
                ang = math.atan2(y - ly, x - lx)
                wob = 1.0 + 0.10 * math.sin(ang * 3.0 + 1.2)
                d = math.sqrt(((x - lx) / (rx * wob)) ** 2 + ((y - ly) / (ry * wob)) ** 2)
                if d < best:
                    best = d
            if best <= 1.0:
                inside.add((x, y))
                dist_map[(x, y)] = best

    for (x, y) in inside:
        is_rim = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        d = dist_map[(x, y)]
        if is_rim:
            c.set(x, y, R("wetslate", 1 if y >= 15 else 0))
        else:
            # Smooth concentric iridescent oil-sheen rings over deep dark oil
            ring = d * 6.2 + 0.25 * math.sin(x * 0.45 + y * 0.3)
            if 2.15 <= ring <= 2.65 and y <= 18:
                c.set(x, y, R("cyanwash", 3 if ring < 2.4 else 2))
            elif 2.65 < ring <= 3.15 and x >= 11:
                c.set(x, y, R("pinkwash", 3 if ring < 2.9 else 2))
            elif 1.45 <= ring <= 1.80 and x <= 16:
                c.set(x, y, R("emerald", 2))
            else:
                c.set(x, y, R("ink", 0) if d < 0.48 else R("wetslate", 0 if (x + y) % 3 == 0 else 1))

    # Flyer 1 (top-right x=21..26, y=7..11): damp crumpled magenta club handbill
    c.fill_rect(21, 7, 6, 5, R("vplaster", 4))
    c.set(21, 7, R("TRANSPARENT", 0) if False else (0, 0, 0, 0))  # dog-eared corner
    c.set(26, 11, R("wetslate", 1))
    c.hline(22, 25, 8, R("magenta", 5))
    c.hline(22, 24, 10, R("ink", 2))
    c.set(25, 9, R("vplaster", 6))

    # Flyer 2 (bottom-left x=5..9, y=21..25): wet cyan cyberware flyer on asphalt
    c.fill_rect(5, 21, 5, 5, R("cyanwash", 5))
    c.set(9, 21, (0, 0, 0, 0))
    c.hline(5, 8, 22, R("cyan", 5))
    c.hline(6, 8, 24, R("vblue", 2))
    c.hline(5, 9, 25, R("wetslate", 1))
    return c.im


def build_decal_vent_grate_wide() -> Image.Image:
    """16. cp-v1-decal-vent-grate-wide (2x1 = 32x16): Sidewalk steel subway ventilation grate with twin louver bays."""
    c = Canvas(32, 16)

    # Flush sidewalk steel grate frame at x=2..29, y=3..12 (28x10)
    c.fill_rect(2, 3, 28, 10, R("ink", 0))
    # Outer concrete seating rim + beveled steel perimeter
    c.hline(2, 29, 3, R("wetslate", 1))
    c.hline(2, 29, 12, R("vsteel", 4))
    c.vline(2, 3, 12, R("vsteel", 2))
    c.vline(29, 3, 12, R("vsteel", 3))
    c.stroke_rect(3, 4, 26, 8, R("vsteel", 3))

    # Center structural mullion dividing left bay (x=4..14) and right bay (x=17..27)
    c.fill_rect(15, 4, 2, 8, R("vsteel", 3))
    c.set(15, 5, R("vsteel", 5))
    c.set(16, 10, R("ink", 1))

    # Corner anchor bolts
    for bx, by in ((4, 4), (27, 4), (4, 11), (27, 11)):
        c.set(bx, by, R("ink", 1))

    # Twin bays of fine steel subway louvers + subtle cyanwash[3] subterranean glow
    for bay_x0, bay_x1 in ((4, 14), (17, 27)):
        mid_bx = (bay_x0 + bay_x1) / 2.0
        for y in range(5, 11):
            is_blade = y in (6, 8, 10)
            for x in range(bay_x0, bay_x1 + 1):
                dist_c = abs(x - mid_bx)
                if x in (bay_x0 + 3, bay_x1 - 3):
                    # Vertical stiffening tie-bars inside louver bay
                    c.set(x, y, R("vsteel", 3 if is_blade else 1))
                elif is_blade:
                    # Fine steel louver blade catching faint cyan shaft light near center
                    if dist_c <= 2.2 and y == 8:
                        c.set(x, y, R("cyanwash", 4))
                    else:
                        c.set(x, y, R("vsteel", 2 if y == 10 else 3))
                else:
                    # Deep ventilation shaft gap with subtle cyanwash[3] underglow in center
                    if dist_c <= 1.6 and y in (7, 9):
                        c.set(x, y, R("cyanwash", 3))
                    elif dist_c <= 3.2 and y == 7:
                        c.set(x, y, R("cyanwash", 1))
                    else:
                        c.set(x, y, R("ink", 0))
    return c.im


# ===========================================================================
# EXPORTED PACK C REGISTRY (16 ITEMS)
# ===========================================================================
PACK_C_SPECS = [
    # Part 1: 8 Overhead Wall-to-Wall Passable Spans (role = "overhead")
    ("cp-v1-over-cable-sag-3w", "구룡 골목 처진 고압전선 다발 (3칸)", 3, 2, "overhead", None, build_over_cable_sag_3w),
    ("cp-v1-over-cable-sag-4w", "번화가 교차 처진 광케이블 다발 (4칸)", 4, 2, "overhead", None, build_over_cable_sag_4w),
    ("cp-v1-over-cable-lantern-3w", "골목 상공 적색 제등 줄전구 (3칸)", 3, 2, "overhead", None, build_over_cable_lantern_3w),
    ("cp-v1-over-cable-neon-4w", "야시장 상공 네온 태그 케이블 (4칸)", 4, 2, "overhead", None, build_over_cable_neon_4w),
    ("cp-v1-over-banner-cyber-4w", "상공 횡단 전뇌가 네온 아치 배너 (4칸)", 4, 2, "overhead", None, build_over_banner_cyber_4w),
    ("cp-v1-over-pipe-bridge-4w", "상공 횡단 냉각수·증기 배관 브릿지 (4칸)", 4, 2, "overhead", None, build_over_pipe_bridge_4w),
    ("cp-v1-over-laundry-wires-3w", "구룡 뒷골목 공중 전선과 방수천 (3칸)", 3, 2, "overhead", None, build_over_laundry_wires_3w),
    ("cp-v1-over-holo-ribbon-4w", "메가코프 상공 홀로그램 티커 리본 (4칸)", 4, 2, "overhead", None, build_over_holo_ribbon_4w),
    # Part 2: 8 Walkable Street-Hardware & Ground Decals (role = "ground_decal")
    ("cp-v1-decal-drain-grate", "노면 주철 빗물 배수 그레이트", 1, 1, "ground_decal", None, build_decal_drain_grate),
    ("cp-v1-decal-iron-manhole", "교차로 원형 주철 맨홀 뚜껑", 2, 2, "ground_decal", None, build_decal_iron_manhole),
    ("cp-v1-decal-crosswalk-h", "젖은 도로 시안·백색 횡단보도 (가로통행)", 4, 2, "ground_decal", None, build_decal_crosswalk_h),
    ("cp-v1-decal-crosswalk-v", "젖은 도로 시안·백색 횡단보도 (세로통행)", 2, 4, "ground_decal", None, build_decal_crosswalk_v),
    ("cp-v1-decal-hazard-stripe", "연석 황흑 대각선 경계 도색띠", 3, 1, "ground_decal", None, build_decal_hazard_stripe),
    ("cp-v1-decal-floor-cables", "노면 횡단 케이블 보호턱과 배선", 2, 2, "ground_decal", None, build_decal_floor_cables),
    ("cp-v1-decal-oil-slick", "노면 폐유 무지개 유막과 전단지", 2, 2, "ground_decal", None, build_decal_oil_slick),
    ("cp-v1-decal-vent-grate-wide", "보도 지하철 환기 철제 그레이트", 2, 1, "ground_decal", None, build_decal_vent_grate_wide),
]


def _self_test_and_preview(preview_path: Path = Path("/tmp/cp_pack_c_preview.png")) -> None:
    assert len(PACK_C_SPECS) == 16, f"Expected 16 specs, got {len(PACK_C_SPECS)}"
    assert len(RAMPS) >= 32

    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for pid, ko, tw, th, role, door, fn in PACK_C_SPECS:
        im = fn()
        exp_size = (tw * 16, th * 16)
        if im.size != exp_size:
            raise AssertionError(f"{pid}: size {im.size} != {exp_size}")
        if role not in ("overhead", "ground_decal"):
            raise AssertionError(f"{pid}: unexpected role {role}")
        if door is not None:
            raise AssertionError(f"{pid}: expected door=None, got {door}")

        px = im.load()
        assert px is not None
        vis_count = 0
        trans_count = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a == 0:
                    trans_count += 1
                    continue
                if a != 255:
                    raise AssertionError(f"{pid}: semi-transparent pixel at ({x},{y}) a={a}")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"{pid}: pure #000000 pixel at ({x},{y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise AssertionError(f"{pid}: off-palette RGB {(r, g, b)} at ({x},{y})")
                vis_count += 1

        if vis_count == 0:
            raise AssertionError(f"{pid}: empty image")
        if trans_count == 0:
            raise AssertionError(f"{pid}: zero transparent background pixels")

        # Verify overhead open-air bottom rule (y=27..31 completely open air)
        if role == "overhead":
            bottom_opaque = sum(
                1 for y in range(27, im.height) for x in range(im.width) if px[x, y][3] != 0
            )
            if bottom_opaque != 0:
                raise AssertionError(f"{pid}: overhead has {bottom_opaque} pixels in y=27..31")

        # Verify every 16x16 sub-cell has transparent background AND active pixels
        active_cells = 0
        for ry in range(th):
            for rx in range(tw):
                cell_vis = sum(
                    1
                    for yy in range(ry * 16, (ry + 1) * 16)
                    for xx in range(rx * 16, (rx + 1) * 16)
                    if px[xx, yy][3] == 255
                )
                cell_trans = 256 - cell_vis
                if cell_vis > 0:
                    active_cells += 1
                if cell_trans == 0:
                    raise AssertionError(f"{pid}: sub-cell ({rx},{ry}) has no transparent background")
        print(
            f"[OK] {pid:<28} {im.width:>2}x{im.height:<2} ({role:<12}) "
            f"vis={vis_count:>4}px cells={active_cells}/{tw * th} — {ko}"
        )
        rendered.append((pid, tw, th, role, im))

    # Render 2x contact sheet to /tmp/cp_pack_c_preview.png
    scale = 2
    cols = 4
    cell_w = 190
    cell_h = 180
    rows = (len(rendered) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (20, 18, 34, 255))
    dr = ImageDraw.Draw(sheet)

    for i, (pid, tw, th, role, im) in enumerate(rendered):
        r_idx, c_idx = divmod(i, cols)
        ox = 8 + c_idx * cell_w
        oy = 8 + r_idx * cell_h
        bg_col = (31, 35, 56, 255) if role == "ground_decal" else (26, 24, 44, 255)
        dr.rectangle([ox + 2, oy + 2, ox + cell_w - 3, oy + cell_h - 3], fill=bg_col, outline=(74, 78, 108, 255))

        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        px_x = ox + (cell_w - up.width) // 2
        py_y = oy + 10 + (cell_h - 38 - up.height) // 2

        for gy in range(0, up.height + 1, 16 * scale):
            dr.line([(px_x, py_y + gy), (px_x + up.width, py_y + gy)], fill=(48, 52, 78, 255))
        for gx in range(0, up.width + 1, 16 * scale):
            dr.line([(px_x + gx, py_y), (px_x + gx, py_y + up.height)], fill=(48, 52, 78, 255))

        sheet.alpha_composite(up, (px_x, py_y))
        short = pid.replace("cp-v1-", "")
        dr.text((ox + 7, oy + cell_h - 22), f"{short} ({tw}x{th})", fill=(188, 224, 236, 255))

    preview_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(preview_path, format="PNG")
    print(f"\nSaved 2x contact sheet -> {preview_path} ({sheet.width}x{sheet.height})")


if __name__ == "__main__":
    _self_test_and_preview()
