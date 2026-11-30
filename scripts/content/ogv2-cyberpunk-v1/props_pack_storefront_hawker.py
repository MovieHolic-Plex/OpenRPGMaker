#!/usr/bin/env python3
"""Pack A: 20 Nocturnal v7 Cyberpunk Storefront, Hawker-Seating, Standee, Crate & Kiosk Props.

Exports `PACK_A_SPECS` with tuples `(pid, ko, tw, th, role, door, builder_fn)` where every
`builder_fn() -> PIL.Image.Image` produces a strict-palette (`pv=0, av=0, #000000=0px`),
dither-free 3/4 top-down sprite on `cyberpunk-fable-night.json`.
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
# Shared 3/4 Top-Down Sculpting Helpers (Zero Dither, Crisp Bevels & Outlines)
# ---------------------------------------------------------------------------
def _clamp_idx(ramp: str, idx: int) -> int:
    return max(0, min(len(RAMPS[ramp]) - 1, idx))


def draw_ground_shadow(c: Canvas, x0: int, y0: int, x1: int, y1: int, shift_r: int = 1) -> None:
    """Rounded opaque 2-tone wet-slate contact & cast shadow."""
    for y in range(y0, y1 + 1):
        inset_l = 2 if y in (y0, y1) else (1 if y == y0 + 1 else 0)
        inset_r = 2 if y == y0 else (1 if y == y1 else 0)
        xl = x0 + inset_l
        xr = x1 - inset_r + shift_r
        for x in range(xl, xr + 1):
            is_edge = (y in (y0, y1)) or (x in (xl, xr))
            c.p(x, y, "wetslate", 1 if is_edge else 0)


def draw_ellipse_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Crisp 2-step opaque elliptical wet-slate shadow."""
    x0, x1 = int(cx - rx - 1), int(cx + rx + 2)
    y0, y1 = int(cy - ry - 1), int(cy + ry + 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2
            if d <= 0.68:
                c.p(x, y, "wetslate", 0)
            elif d <= 1.0:
                c.p(x, y, "wetslate", 1)


def draw_box_34(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    ramp: str,
    *,
    top_idx: int = 5,
    bevel_idx: int | None = None,
    front_idx: int = 3,
    shade_idx: int | None = None,
    chamfer_top: bool = True,
    seed: int = 7,
) -> None:
    """Sculpt a true 3/4 box with 1px ink[0] silhouette, bright top plane, 1px specular bevel, and grounded base."""
    x1 = x0 + w - 1
    yt1 = y0 + top_h - 1
    yf1 = y0 + top_h + front_h - 1
    b_idx = _clamp_idx(ramp, (top_idx + 1) if bevel_idx is None else bevel_idx)
    t_idx = _clamp_idx(ramp, top_idx)
    f_idx = _clamp_idx(ramp, front_idx)
    s_idx = _clamp_idx(ramp, max(1, front_idx - 1) if shade_idx is None else shade_idx)

    # 1. 3/4 Top Plane
    for y in range(y0, yt1 + 1):
        for x in range(x0, x1 + 1):
            if chamfer_top and y == y0 and (x == x0 or x == x1):
                continue
            if y == y0 or x in (x0, x1):
                c.p(x, y, "ink", 0)
            elif y == yt1:
                # 1px bright specular bevel ridge separating top plane and front face
                c.p(x, y, ramp, b_idx)
            elif y == y0 + 1:
                c.p(x, y, ramp, _clamp_idx(ramp, t_idx + (1 if x < x0 + (w * 2) // 3 else 0)))
            else:
                # Calm cluster shading (left-top slightly brighter than right-back)
                cluster = hash2d(x // 3, y // 2, seed) & 7
                tone = t_idx if cluster != 0 else max(1, t_idx - 1)
                if x > x0 + (w * 3) // 4:
                    tone = max(1, tone - 1)
                c.p(x, y, ramp, tone)

    # 2. Front Vertical Face
    for y in range(yt1 + 1, yf1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == yf1:
                c.p(x, y, "ink", 0 if y == yf1 or x == x1 else 1)
            elif y == yf1 - 1 and front_h >= 4:
                c.p(x, y, "ink", 1)
            elif x == x0 + 1 and w >= 6:
                c.p(x, y, ramp, _clamp_idx(ramp, f_idx + 1))
            elif x == x1 - 1 and w >= 6:
                c.p(x, y, ramp, s_idx)
            else:
                lower = y > yt1 + (front_h * 2) // 3
                c.p(x, y, ramp, s_idx if lower else f_idx)


def draw_round_stool_34(
    c: Canvas,
    cx: int,
    top_y: int,
    bot_y: int,
    seat_rmp: str = "redvend",
    leg_rmp: str = "vsteel",
    rx: int = 3,
) -> None:
    """Crisp 3/4 round cushioned hawker/bar stool (cx-rx .. cx+rx, seat + chrome/steel legs)."""
    draw_ellipse_shadow(c, cx + 0.3, bot_y, rx + 0.6, 1.8)
    # Metallic legs first (behind cushion overhang)
    c.vline(cx - rx + 1, top_y + 4, bot_y - 1, R("ink", 0))
    c.vline(cx - rx + 2, top_y + 4, bot_y - 1, R(leg_rmp, 5))
    c.vline(cx, top_y + 4, bot_y, R(leg_rmp, 3))
    c.vline(cx + rx - 2, top_y + 4, bot_y - 1, R(leg_rmp, 4))
    c.vline(cx + rx - 1, top_y + 4, bot_y - 1, R("ink", 0))
    if bot_y - (top_y + 4) >= 4:
        foot_y = top_y + 4 + (bot_y - (top_y + 4)) // 2
        c.hline(cx - rx + 2, cx + rx - 2, foot_y, R(leg_rmp, 5))

    # 3/4 elliptical cushioned top (5px tall: top_y .. top_y+4)
    for dy in range(5):
        y = top_y + dy
        inset = 1 if dy in (0, 4) else 0
        xl, xr = cx - rx + inset, cx + rx - inset
        for x in range(xl, xr + 1):
            if dy == 0 or x in (xl, xr):
                c.p(x, y, "ink", 0)
            elif dy == 1:
                c.p(x, y, seat_rmp, _clamp_idx(seat_rmp, 6 if x <= cx else 5))
            elif dy == 2:
                c.p(x, y, seat_rmp, _clamp_idx(seat_rmp, 5 if x <= cx + 1 else 4))
            elif dy == 3:
                # Specular front cushion bevel
                c.p(x, y, seat_rmp, _clamp_idx(seat_rmp, 6 if abs(x - cx) <= 1 else 4))
            else:
                # Under-seat chrome/dark rim
                c.p(x, y, leg_rmp, 4 if abs(x - cx) <= 1 else 2)


def draw_tiny_pixel_text_open(c: Canvas, x0: int, y0: int, fg_rmp: str, fg_idx: int) -> None:
    """Crisp 3x5 pixel 'OPEN' (total 15x5 px) for compact marquee headers."""
    glyphs = {
        "O": ["###", "#.#", "#.#", "#.#", "###"],
        "P": ["###", "#.#", "###", "#..", "#.."],
        "E": ["###", "#..", "##.", "#..", "###"],
        "N": ["#.#", "###", "###", "#.#", "#.#"],
    }
    cx = x0
    for ch in "OPEN":
        rows = glyphs[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "#":
                    c.p(cx + rx, y0 + ry, fg_rmp, fg_idx if ry < 3 else max(1, fg_idx - 1))
        cx += 4


# ===========================================================================
# 1. Twin Red & Blue Neon Drink Vending Machines (2x2, 32x32)
# ===========================================================================
def build_vending_duo_rb() -> Image.Image:
    """cp-v1-prop-vending-duo-rb (2x2, 32x32): Red (redvend) + Blue (vblue) twin vending machines."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 27, 30, 30, shift_r=1)

    machines = [
        (1, "redvend", "amber", [("cyan", "amber", "magenta"), ("emerald", "cyan", "amber"), ("magenta", "redvend", "cyan")]),
        (16, "vblue", "cyan", [("amber", "cyan", "emerald"), ("magenta", "amber", "cyan"), ("cyan", "emerald", "magenta")]),
    ]
    for x0, body_rmp, accent_rmp, bottle_rows in machines:
        # 3/4 Top Roof (y=2..9 -> 8px top plane with cooling hatch & bright bevel at y=9)
        draw_box_34(
            c, x0, 2, 15, 8, 20, body_rmp,
            top_idx=4, bevel_idx=6, front_idx=3, shade_idx=2, seed=11 + x0,
        )
        # Rooftop service hatch & LED header bar
        c.stroke_rect(x0 + 3, 4, 9, 3, R("ink", 1))
        c.fill_rect(x0 + 4, 5, 7, 1, R("vsteel", 4))
        c.hline(x0 + 2, x0 + 12, 10, R(accent_rmp, 6))

        # Lit Drink Display Window (x0+2 .. x0+9, y=11..21)
        c.stroke_rect(x0 + 2, 11, 8, 11, R("ink", 0))
        c.fill_rect(x0 + 3, 12, 6, 9, R("vglass", 2))
        c.hline(x0 + 3, x0 + 8, 12, R("vglass", 7))  # bright interior fluorescent tube
        # 3 shelves of colorful pixel bottles
        for s_idx, ry in enumerate((13, 16, 19)):
            cols = bottle_rows[s_idx]
            for b_i, b_rmp in enumerate(cols):
                bx = x0 + 3 + b_i * 2
                c.p(bx, ry, b_rmp, _clamp_idx(b_rmp, 6))
                c.p(bx, ry + 1, b_rmp, _clamp_idx(b_rmp, 4))
                c.p(bx + 1, ry + 1, "vglass", 4)
            c.hline(x0 + 3, x0 + 8, ry + 2, R("vsteel", 5))

        # Coin slot, bill acceptor & selection buttons column (x0+11 .. x0+13)
        c.fill_rect(x0 + 11, 12, 2, 4, R("ink", 0))
        c.p(x0 + 11, 12, accent_rmp, 6)
        c.p(x0 + 12, 13, "emerald", 5)
        c.p(x0 + 11, 17, "vsteel", 7)  # metallic coin slot
        c.p(x0 + 12, 17, "ink", 0)
        c.p(x0 + 11, 19, "magenta", 6)
        c.p(x0 + 12, 19, "cyan", 6)

        # Dark Dispense Flap at bottom (x0+2 .. x0+11, y=23..27)
        c.stroke_rect(x0 + 2, 23, 10, 4, R("ink", 0))
        c.hline(x0 + 3, x0 + 10, 24, R("vsteel", 4))
        c.hline(x0 + 3, x0 + 10, 25, R("ink", 1))
        c.p(x0 + 5, 25, accent_rmp, 5)
        # Grounded dark kickbase
        c.hline(x0 + 1, x0 + 13, 28, R("wetslate", 0))

    return c.im


# ===========================================================================
# 2. 2-Tier Neon Gachapon Capsule Toy Bank (2x2, 32x32)
# ===========================================================================
def build_gachapon_bank() -> Image.Image:
    """cp-v1-prop-gachapon-bank (2x2, 32x32): 2-tier 4-col gachapon bank with OPEN header & 8 glass domes."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 28, 30, 31, shift_r=1)

    # Outer housing & 3/4 top header (x=1..30, y=1..29)
    # 3/4 Top Roof Plane (y=1..5 -> bright magenta/vsteel top cap with bevel at y=5)
    draw_box_34(
        c, 1, 1, 30, 5, 24, "vsteel",
        top_idx=5, bevel_idx=7, front_idx=4, shade_idx=2, seed=23,
    )
    c.hline(3, 28, 2, R("magenta", 5))
    c.hline(3, 28, 4, R("cyan", 6))

    # Glowing 'OPEN' Marquee Header Band (y=6..11 -> clean 1px dark padding around 3x5 OPEN!)
    c.fill_rect(2, 6, 28, 6, R("ink", 0))
    draw_tiny_pixel_text_open(c, 9, 7, "amber", 7)
    c.p(4, 8, "cyan", 6)
    c.p(5, 9, "magenta", 6)
    c.p(26, 9, "magenta", 6)
    c.p(27, 8, "cyan", 6)

    # 2 Tiers x 4 Columns of Capsule Dispensers (cols at x=2, 9, 16, 23; width=7 each)
    col_bodies = ["redvend", "vblue", "amber", "magenta"]
    capsule_sets = [
        [("cyan", 6), ("magenta", 6), ("amber", 6), ("emerald", 5)],
        [("amber", 6), ("redvend", 5), ("cyan", 6), ("neonpurp", 6)],
        [("emerald", 5), ("amber", 6), ("magenta", 6), ("cyan", 6)],
        [("magenta", 6), ("cyan", 6), ("emerald", 5), ("amber", 6)],
    ]

    for tier_idx, ty in enumerate((12, 21)):
        if tier_idx == 1:
            # 1px 3/4 middle shelf bevel between upper and lower banks
            c.hline(2, 29, 20, R("vsteel", 7))
        for col_i in range(4):
            ux = 2 + col_i * 7
            b_rmp = col_bodies[(col_i + tier_idx) % 4]
            caps = capsule_sets[(col_i + tier_idx * 2) % 4]

            # Vertical divider
            if col_i > 0:
                c.vline(ux, ty, ty + 7, R("ink", 0))

            # Clear glass capsule dome (ux+1 .. ux+5, ty .. ty+3 -> 5x4)
            c.fill_rect(ux + 1, ty, 5, 4, R("vglass", 2))
            c.hline(ux + 1, ux + 5, ty, R("vglass", 5))
            c.p(ux + 1, ty + 1, "vglass", 7)  # crisp glass specular glint
            # Tiny colorful pixel capsules packed in bottom half of dome
            c.p(ux + 1, ty + 2, caps[0][0], caps[0][1])
            c.p(ux + 3, ty + 2, caps[1][0], caps[1][1])
            c.p(ux + 5, ty + 2, "vglass", 5)
            c.p(ux + 2, ty + 3, caps[2][0], caps[2][1])
            c.p(ux + 4, ty + 3, caps[3][0], caps[3][1])
            c.p(ux + 5, ty + 3, caps[0][0], max(2, caps[0][1] - 1))

            # Dispenser lower housing with metallic crank dial & dark chute slot (ty+4 .. ty+7)
            c.fill_rect(ux + 1, ty + 4, 6, 4, R(b_rmp, _clamp_idx(b_rmp, 4)))
            c.hline(ux + 1, ux + 6, ty + 4, R(b_rmp, _clamp_idx(b_rmp, 5)))
            # Metallic crank dial on left (2x2)
            c.p(ux + 2, ty + 5, "vsteel", 7)
            c.p(ux + 3, ty + 5, "vsteel", 4)
            c.p(ux + 2, ty + 6, "vsteel", 5)
            c.p(ux + 3, ty + 6, "ink", 1)
            # Dark capsule chute flap on right (2x2)
            c.fill_rect(ux + 5, ty + 5, 2, 2, R("ink", 0))

    c.hline(1, 30, 29, R("ink", 0))
    return c.im


# ===========================================================================
# 3. Street Retro Cyber Arcade Duo (2x2, 32x32)
# ===========================================================================
def build_arcade_duo_outdoor() -> Image.Image:
    """cp-v1-prop-arcade-duo-outdoor (2x2, 32x32): Twin 3/4 CRT arcade cabinets."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 27, 30, 30, shift_r=1)

    cabs = [
        (1, "vblue", "cyan", "amber", "redvend"),
        (16, "neonpurp", "magenta", "cyan", "emerald"),
    ]
    for idx, (x0, cab_rmp, scr_rmp, joy_rmp, btn_rmp) in enumerate(cabs):
        # 1. 3/4 Top Roof + Angled Marquee Header (y=2..10 -> 9px top/marquee assembly)
        draw_box_34(
            c, x0, 2, 15, 6, 21, cab_rmp,
            top_idx=4, bevel_idx=6, front_idx=2, shade_idx=1, seed=31 + x0,
        )
        # Glowing overhanging marquee header (y=7..10)
        c.stroke_rect(x0 + 1, 7, 13, 4, R("ink", 0))
        c.fill_rect(x0 + 2, 8, 11, 2, R(scr_rmp, 5))
        c.hline(x0 + 3, x0 + 9, 8, R(scr_rmp, 7))
        c.p(x0 + 10, 8, joy_rmp, 6)
        c.p(x0 + 11, 9, btn_rmp, 5)

        # 2. Recessed Glowing CRT Game Screen (y=11..16) with neon T-molding side cheeks
        c.vline(x0 + 1, 11, 27, R(scr_rmp, 5))
        c.vline(x0 + 13, 11, 27, R(scr_rmp, 4))
        c.fill_rect(x0 + 2, 11, 11, 6, R("ink", 0))
        c.fill_rect(x0 + 3, 12, 9, 4, R(scr_rmp, 1))
        # CRT pixel game graphics + top-left phosphor reflection
        c.p(x0 + 3, 12, "vglass", 7)
        c.hline(x0 + 4, x0 + 10, 15, R(scr_rmp, 4))  # horizon grid
        if idx == 0:
            # Shooter spacecraft & enemy sprites
            c.p(x0 + 5, 14, "cyan", 7)
            c.p(x0 + 6, 14, "cyan", 5)
            c.p(x0 + 8, 13, "amber", 6)
            c.p(x0 + 10, 13, "redvend", 5)
        else:
            # Street brawler health bars & fighters
            c.hline(x0 + 4, x0 + 6, 12, R("amber", 6))
            c.hline(x0 + 8, x0 + 10, 12, R("emerald", 5))
            c.vline(x0 + 5, 13, 14, R("cyan", 7))
            c.vline(x0 + 9, 13, 14, R("magenta", 6))

        # 3. Protruding 3/4 Control Deck (x0 .. x0+14, y=17..21)
        c.stroke_rect(x0, 17, 15, 5, R("ink", 0))
        c.fill_rect(x0 + 1, 18, 13, 2, R("vsteel", 4))
        c.hline(x0 + 1, x0 + 13, 20, R("vsteel", 6))  # crisp front deck bevel!
        # Tiny Player 1 & Player 2 joysticks + arcade buttons
        c.p(x0 + 3, 18, joy_rmp, 6)   # P1 joystick ball
        c.p(x0 + 3, 19, "vsteel", 2)
        c.p(x0 + 5, 19, btn_rmp, 5)
        c.p(x0 + 6, 18, scr_rmp, 6)
        c.p(x0 + 9, 18, scr_rmp, 6)   # P2 joystick ball
        c.p(x0 + 9, 19, "vsteel", 2)
        c.p(x0 + 11, 19, joy_rmp, 6)
        c.p(x0 + 12, 18, btn_rmp, 5)

        # 4. Lower Cabinet Front & Illuminated Coin Door (y=22..28)
        c.stroke_rect(x0 + 4, 22, 7, 6, R("ink", 0))
        c.fill_rect(x0 + 5, 23, 5, 4, R("vsteel", 2))
        c.p(x0 + 6, 24, "amber", 6)   # glowing coin return slot L
        c.p(x0 + 8, 24, "redvend", 5) # glowing coin return slot R
        c.hline(x0 + 1, x0 + 13, 28, R("ink", 0))

    return c.im


# ===========================================================================
# 4. 24h Cyber Magazine & Data-Chip Newsstand Kiosk (3x3, 48x48)
# ===========================================================================
def build_newsstand_kiosk() -> Image.Image:
    """cp-v1-prop-newsstand-kiosk (3x3, 48x48): Corrugated roof kiosk, 電 sign, manga wings & chip counter."""
    c = Canvas(48, 48)
    draw_ground_shadow(c, 3, 40, 44, 46, shift_r=1)

    # 1. Sloped Corrugated 3/4 Roof (x=2..45, y=4..17 -> 14px tall 3/4 top plane!)
    for y in range(4, 18):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if y == 4 or x in (xl, xr):
                c.p(x, y, "ink", 0)
            elif y == 16:
                c.p(x, y, "vsteel", 6)  # crisp metal fascia bevel
            elif y == 17:
                c.p(x, y, "cyan", 5 if (x % 4 != 0) else 3)  # neon under-eave tube!
            elif y == 5:
                c.p(x, y, "vibushi", 6)
            else:
                rib = (x - 3) % 3
                base = 5 if y < 11 else 4
                if rib == 0:
                    c.p(x, y, "vibushi", base + 1)
                elif rib == 1:
                    c.p(x, y, "cyanwash", base)
                else:
                    c.p(x, y, "vibushi", base - 1)

    # 2. Rooftop Glowing '電' Sign Box (x=17..30, y=1..12)
    c.stroke_rect(17, 1, 14, 12, R("ink", 0))
    c.hline(18, 29, 2, R("vsteel", 6))
    c.fill_rect(18, 3, 12, 9, R("ink", 1))
    c.stroke_rect(18, 2, 12, 10, R("magenta", 5))
    c.draw_galmuri("電", 20, 3, "cyan", 7)

    # 3. Main Kiosk Body Frame (x=4..43, y=18..43)
    c.fill_rect(4, 18, 40, 25, R("ink", 0))

    # Left & Right Angled Magazine / Manga Rack Wings (x=5..13 and x=34..42, y=18..41)
    mag_colors = ["magenta", "cyan", "amber", "emerald", "redvend", "neonpurp"]
    for wing_idx, wx in enumerate((5, 34)):
        c.fill_rect(wx, 18, 9, 24, R("vdarkwood", 2))
        c.stroke_rect(wx, 18, 9, 24, R("vsteel", 3))
        for tier, sy in enumerate((19, 24, 29, 34)):
            for m_i in range(3):
                mx = wx + 1 + m_i * 2 + (m_i // 2)
                rmp = mag_colors[(wing_idx * 3 + tier * 2 + m_i) % len(mag_colors)]
                c.fill_rect(mx, sy, 2, 3, R(rmp, _clamp_idx(rmp, 5)))
                c.p(mx, sy, "vsteel", 7)  # glossy magazine header glint
            c.hline(wx + 1, wx + 7, sy + 3, R("vwood", 5))  # wooden lip shelf

    # 4. Center Vendor Window & Hanging Data-Chip Blister Packs (x=14..33, y=18..29)
    c.fill_rect(14, 18, 20, 12, R("ink", 1))
    c.hline(15, 32, 19, R("amber", 6))  # warm interior kiosk bulb bar
    # Hanging data-chip cards on left/top of window
    for cx_card, rmp in ((16, "cyan"), (19, "magenta"), (22, "amber")):
        c.fill_rect(cx_card, 21, 2, 4, R(rmp, 5))
        c.p(cx_card, 21, "vsteel", 7)
    # Small green vendor terminal monitor on right
    c.stroke_rect(26, 21, 6, 5, R("vsteel", 3))
    c.fill_rect(27, 22, 4, 3, R("emerald", 2))
    c.hline(27, 29, 23, R("emerald", 6))

    # 5. Protruding 3/4 Data-Chip Counter & Armored Kiosk Base (x=12..35, y=29..43)
    draw_box_34(
        c, 12, 29, 24, 5, 10, "sconcrete",
        top_idx=5, bevel_idx=7, front_idx=3, shade_idx=2, chamfer_top=False, seed=43,
    )
    # Glowing chip tray & card terminal on counter top
    c.fill_rect(15, 30, 7, 2, R("cyan", 5))
    c.p(16, 30, "cyan", 7)
    c.fill_rect(26, 30, 5, 2, R("magenta", 5))
    # Front base neon trim, vent louvers & cyber stickers
    c.hline(14, 33, 35, R("cyan", 5))
    c.fill_rect(15, 37, 5, 3, R("amber", 5))
    c.p(17, 38, "ink", 0)
    for vy in (37, 39, 41):
        c.hline(23, 31, vy, R("ink", 1))

    return c.im


# ===========================================================================
# 5. Red Plastic Street-Food Round Table & 3 Stools Set (2x2, 32x32)
# ===========================================================================
def build_ramen_table_red() -> Image.Image:
    """cp-v1-prop-ramen-table-red (2x2, 32x32): Red round 3/4 street table with 2 steaming ramen bowls + 3 stools."""
    c = Canvas(32, 32)
    # Unified wet-slate shadow cluster under table & stools
    draw_ellipse_shadow(c, 15.5, 22.5, 13.5, 6.2)

    # Left & Right 3/4 Hawker Stools (drawn behind/beside tabletop)
    draw_round_stool_34(c, cx=4, top_y=12, bot_y=22, seat_rmp="redvend", leg_rmp="vsteel", rx=3)
    draw_round_stool_34(c, cx=27, top_y=12, bot_y=22, seat_rmp="redvend", leg_rmp="vsteel", rx=3)

    # Folding steel table legs beneath tabletop (x=10..21, y=17..24)
    c.vline(11, 17, 24, R("ink", 0))
    c.vline(12, 17, 24, R("vsteel", 4))
    c.vline(19, 17, 24, R("vsteel", 3))
    c.vline(20, 17, 24, R("ink", 0))
    c.hline(12, 19, 21, R("vsteel", 3))

    # 3/4 Glossy Red Plastic Round Tabletop (cx=15.5, cy=12.5, rx=9.5, ry=5.2 -> y=7..18)
    cx, cy, rx, ry = 15.5, 12.5, 9.5, 5.2
    # Molded plastic apron skirt (1px drop below top ellipse)
    for y in range(8, 19):
        for x in range(5, 27):
            d_skirt = ((x - cx) / rx) ** 2 + ((y - (cy + 1.1)) / ry) ** 2
            if d_skirt <= 1.0:
                c.p(x, y, "ink", 0 if d_skirt > 0.84 else 1)
                if d_skirt <= 0.84:
                    c.p(x, y, "redvend", 2)

    for y in range(7, 18):
        for x in range(5, 27):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            if d >= 0.80:
                # Outer 1px ink silhouette on back/sides, bright front bevel along south lip!
                if dy > 0.45 and d < 0.94:
                    c.p(x, y, "redvend", 6)
                else:
                    c.p(x, y, "ink", 0)
            else:
                if dy > 0.55:
                    c.p(x, y, "redvend", 6)  # 1px front specular bevel
                elif dx + dy < -0.35:
                    c.p(x, y, "redvend", 5)
                elif dx + dy < 0.35:
                    c.p(x, y, "crimson", 4)
                else:
                    c.p(x, y, "redvend", 3)

    # Condiment jar & chili bottle at back-center (x=14..17, y=8..11)
    c.fill_rect(15, 8, 2, 3, R("vsteel", 6))
    c.hline(15, 16, 8, R("cyan", 5))
    c.p(14, 10, "amber", 6)

    # 2 Steaming White/Amber Ramen Bowls on Tabletop + Chopsticks
    for bx, by in ((9, 11), (18, 11)):
        # Rounded porcelain ramen bowl (4x3) without heavy black box corners
        c.hline(bx, bx + 3, by, R("vsteel", 7))           # white porcelain rim
        c.p(bx, by + 1, "vsteel", 6)
        c.p(bx + 1, by + 1, "amber", 6)                   # rich golden broth
        c.p(bx + 2, by + 1, "amber", 7)
        c.p(bx + 3, by + 1, "vsteel", 5)
        c.hline(bx + 1, bx + 2, by + 2, R("vsteel", 5))   # rounded bowl base
        c.hline(bx, bx + 3, by + 3, R("amber", 5))        # wooden chopsticks beside bowl
        # Crisp 1px opaque steam wisps above bowls
        c.p(bx + 1, by - 2, "vsteel", 7)
        c.p(bx + 2, by - 3, "vsteel", 6)

    # Foreground South Stool overlapping table base (cx=16, y=21..30)
    draw_round_stool_34(c, cx=16, top_y=21, bot_y=30, seat_rmp="redvend", leg_rmp="vsteel", rx=3)
    return c.im


# ===========================================================================
# 6. Alley Beer-Crate Table & Neon Stools Set (2x2, 32x32)
# ===========================================================================
def build_izakaya_table_cyan() -> Image.Image:
    """cp-v1-prop-izakaya-table-cyan (2x2, 32x32): Stacked crate table with metal tray, cyan sake & 3 stools."""
    c = Canvas(32, 32)
    draw_ellipse_shadow(c, 15.5, 23.0, 13.5, 6.0)

    # Left & Right Neon-Trimmed Makeshift Stools
    draw_round_stool_34(c, cx=4, top_y=13, bot_y=23, seat_rmp="cyan", leg_rmp="vsteel", rx=3)
    draw_round_stool_34(c, cx=27, top_y=13, bot_y=23, seat_rmp="cyan", leg_rmp="vsteel", rx=3)

    # Stacked Beer Crates Base under Tray (x=8..23, y=17..25)
    # Lower amber crate (y=21..25) + upper vblue crate (y=17..21)
    c.stroke_rect(8, 17, 16, 9, R("ink", 0))
    c.fill_rect(9, 18, 14, 3, R("vblue", 3))
    c.fill_rect(13, 19, 6, 1, R("ink", 0))  # crate handhold slot
    c.hline(9, 22, 21, R("ink", 0))
    c.fill_rect(9, 22, 14, 3, R("amber", 4))
    c.fill_rect(13, 23, 6, 1, R("ink", 0))  # lower crate handhold
    for rx_rib in (11, 16, 20):
        c.vline(rx_rib, 18, 20, R("vblue", 4))
        c.vline(rx_rib, 22, 24, R("amber", 5))

    # Brushed Metal Tray 3/4 Top Plane (x=7..24, y=9..18 -> 10px tall 3/4 top!)
    draw_box_34(
        c, 7, 9, 18, 8, 2, "vsteel",
        top_idx=5, bevel_idx=7, front_idx=3, shade_idx=2, seed=61,
    )
    # Neon cyan rim reflection inside stainless tray lip
    c.stroke_rect(8, 10, 16, 6, R("cyanwash", 6))

    # Glowing Cyan Cyber-Sake Bottles, Cups & Skewer Plate on Tray
    # Tall cyan bottle 1 (x=10..11, y=6..13) & bottle 2 (x=13..14, y=7..13)
    c.vline(10, 6, 7, R("cyan", 7))
    c.fill_rect(10, 8, 2, 5, R("cyan", 5))
    c.p(10, 9, "cyan", 7)
    c.p(11, 10, "magenta", 5)  # neon sake label

    c.p(13, 7, "emerald", 6)
    c.fill_rect(13, 8, 2, 4, R("emerald", 4))
    c.p(13, 9, "cyan", 7)

    # 2 tiny glowing sake cups
    c.p(11, 14, "cyan", 7)
    c.p(14, 14, "cyan", 6)

    # Plate of grilled synth-skewers on right side of tray (x=16..22, y=11..15)
    c.fill_rect(16, 11, 6, 4, R("vsteel", 7))
    c.stroke_rect(16, 11, 6, 4, R("vsteel", 3))
    for sy in (12, 13):
        c.hline(17, 20, sy, R("rust", 5))
        c.p(18, sy, "amber", 6)
        c.p(21, sy, "amber", 5)  # bamboo skewer tips

    # Foreground South Neon Stool (cx=16, y=22..30)
    draw_round_stool_34(c, cx=16, top_y=22, bot_y=30, seat_rmp="magenta", leg_rmp="vsteel", rx=3)
    return c.im


# ===========================================================================
# 7. Storefront Counter Red Bar Stools Row of 3 (2x1, 32x16)
# ===========================================================================
def build_counter_stools_row() -> Image.Image:
    """cp-v1-prop-counter-stools-row (2x1, 32x16): Row of 3 red cushioned 3/4 bar stools."""
    c = Canvas(32, 16)
    # Continuous subtle wet-slate shadow runner + individual stool shadows
    draw_ground_shadow(c, 2, 12, 29, 15, shift_r=1)

    for cx in (6, 16, 26):
        # Chrome pedestal & splayed legs (y=7..14)
        c.vline(cx - 3, 7, 13, R("ink", 0))
        c.vline(cx - 2, 7, 13, R("vsteel", 5))
        c.vline(cx, 7, 14, R("vsteel", 6))
        c.vline(cx + 1, 7, 14, R("ink", 1))
        c.vline(cx + 2, 7, 13, R("vsteel", 3))
        c.vline(cx + 3, 7, 13, R("ink", 0))
        # Horizontal chrome footrest ring at y=11
        c.hline(cx - 2, cx + 2, 11, R("vsteel", 7))
        c.hline(cx - 2, cx + 2, 14, R("wetslate", 0))

        # Plump 3/4 Elliptical Red Cushion Top (x=cx-4..cx+3, y=1..7 -> 8x7)
        for dy in range(6):
            y = 1 + dy
            inset = 2 if dy == 0 else (1 if dy in (1, 5) else 0)
            xl, xr = cx - 4 + inset, cx + 4 - inset
            for x in range(xl, xr + 1):
                if dy == 0 or x in (xl, xr):
                    c.p(x, y, "ink", 0)
                elif dy == 1:
                    c.p(x, y, "redvend", 6 if x <= cx else 5)
                elif dy in (2, 3):
                    c.p(x, y, "redvend", 5 if x <= cx else 4)
                elif dy == 4:
                    # Bright 1px cushion lip bevel
                    c.p(x, y, "redvend", 6 if abs(x - cx) <= 2 else 4)
                else:
                    # Vinyl skirt + chrome under-collar
                    c.p(x, y, "vsteel", 5 if abs(x - cx) <= 2 else 3)
        c.hline(cx - 3, cx + 3, 7, R("ink", 0))

    return c.im


# ===========================================================================
# 8. Late-Night Ramen Neon A-Frame Standee (1x2, 16x32)
# ===========================================================================
def build_neon_standee_ramen() -> Image.Image:
    """cp-v1-prop-neon-standee-ramen (1x2, 16x32): 3/4 hinged A-frame sign with neon border & ramen icon."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 1, 26, 15, 30, shift_r=1)

    # Splayed Rear A-Frame Support Leg visible on right in 3/4 view (x=10..15, y=8..28)
    for y in range(8, 29):
        rx = 10 + (y - 8) // 4
        c.p(rx, y, "vsteel", 4 if y < 18 else 3)
        c.p(rx + 1, y, "ink", 0)
    # Dark interior A-frame gap + folding metal stay bar at y=20
    for y in range(13, 26):
        rx = 10 + (y - 8) // 4
        for gx in range(11, rx):
            c.p(gx, y, "ink", 0 if y != 20 else 2)
    c.hline(10, 13, 20, R("vsteel", 5))

    # 3/4 Top Hinge Cap & Angled Slate Board (x=1..11, y=7..26)
    draw_box_34(
        c, 1, 7, 11, 3, 17, "ink",
        top_idx=2, bevel_idx=2, front_idx=1, shade_idx=0, chamfer_top=False, seed=81,
    )
    c.hline(2, 10, 8, R("vsteel", 6))
    c.hline(2, 10, 9, R("amber", 6))  # bright 1px top hinge bevel

    # Glowing Magenta/Amber Neon Inner Frame (x=2..10, y=10..25)
    c.stroke_rect(2, 10, 9, 16, R("magenta", 5))
    for cx_c in (2, 10):
        c.p(cx_c, 10, "amber", 6)
        c.p(cx_c, 25, "amber", 6)
    c.fill_rect(3, 11, 7, 14, R("ink", 1))

    # Crisp Steaming Noodle Bowl Pixel Icon inside Slate Face (x=3..9, y=12..23)
    c.p(5, 12, "vsteel", 7)
    c.p(7, 12, "amber", 7)
    c.p(4, 13, "vsteel", 6)
    c.p(6, 13, "amber", 6)
    c.p(8, 14, "vsteel", 6)
    # Chopsticks & lifted golden noodles (y=15..17)
    c.hline(5, 9, 15, R("amber", 6))
    c.vline(6, 15, 17, R("amber", 7))
    c.vline(7, 16, 17, R("amber", 5))
    # Ramen bowl rim & crimson body (y=18..22)
    c.hline(3, 9, 18, R("vsteel", 7))
    c.hline(3, 9, 19, R("crimson", 5))
    c.hline(4, 8, 20, R("crimson", 4))
    c.hline(4, 8, 21, R("amber", 6))
    c.hline(5, 7, 22, R("vsteel", 6))

    # Front A-frame legs touching wet pavement (y=26..29)
    c.fill_rect(1, 26, 3, 3, R("vsteel", 4))
    c.vline(1, 26, 28, R("ink", 0))
    c.fill_rect(9, 26, 3, 3, R("vsteel", 3))
    c.vline(11, 26, 28, R("ink", 0))
    c.hline(1, 3, 29, R("wetslate", 0))
    c.hline(9, 11, 29, R("wetslate", 0))
    return c.im


# ===========================================================================
# 9. Cyberware Mod Cyan A-Frame Standee (1x2, 16x32)
# ===========================================================================
def build_neon_standee_cyber() -> Image.Image:
    """cp-v1-prop-neon-standee-cyber (1x2, 16x32): Cyan A-frame standee with crisp PC glyph & microchip."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 1, 26, 15, 30, shift_r=1)

    # Splayed Rear A-Frame Support Leg on right (x=11..15, y=8..28)
    for y in range(8, 29):
        rx = 11 + (y - 8) // 5
        c.p(rx, y, "vsteel", 4 if y < 18 else 3)
        c.p(rx + 1, y, "ink", 0)
    for y in range(14, 26):
        rx = 11 + (y - 8) // 5
        for gx in range(12, rx):
            c.p(gx, y, "ink", 0)
    c.hline(11, 14, 20, R("cyan", 5))

    # 3/4 Heavy Steel Top Hinge & Sign Board (x=1..12, y=7..26)
    draw_box_34(
        c, 1, 7, 12, 3, 17, "vblue",
        top_idx=3, bevel_idx=5, front_idx=1, shade_idx=0, chamfer_top=False, seed=91,
    )
    c.hline(2, 11, 8, R("vsteel", 6))
    c.hline(2, 11, 9, R("cyan", 6))  # bright 1px front bevel

    # Glowing Cyan Neon Frame (x=2..11, y=10..25)
    c.stroke_rect(2, 10, 10, 16, R("cyan", 5))
    c.p(2, 10, "cyan", 7)
    c.p(11, 10, "cyan", 7)
    c.fill_rect(3, 11, 8, 14, R("ink", 0))

    # Crisp 'PC' Glyph at y=12..16 (1px dark margin from cyan border)
    # 'P' at x=3..5? Wait: keep x=3 dark! Use 3x5 'P' at x=3..5? Let's put 'P' at x=3..5? No:
    # Interior is x=3..10 (8px wide): x=3..5 is 'P', x=6 is gap, x=7..9 is 'C'? Keep 1px gap from x=2 & x=11:
    # Make board x=0..12 (13px) and rear leg x=12..15!
    c.fill_rect(0, 7, 13, 19, R("ink", 0))
    c.hline(1, 11, 8, R("vsteel", 6))
    c.hline(1, 11, 9, R("cyan", 6))
    c.stroke_rect(1, 10, 11, 16, R("cyan", 5))
    c.p(1, 10, "cyan", 7)
    c.p(11, 10, "cyan", 7)
    c.fill_rect(2, 11, 9, 14, R("ink", 0))

    p_rows = ["###", "#.#", "###", "#..", "#.."]
    c_rows = ["###", "#..", "#..", "#..", "###"]
    for ry in range(5):
        for rx, b in enumerate(p_rows[ry]):
            if b == "#":
                c.p(3 + rx, 12 + ry, "cyan", 7 if ry < 3 else 6)
        for rx, b in enumerate(c_rows[ry]):
            if b == "#":
                c.p(7 + rx, 12 + ry, "cyan", 7 if ry < 3 else 6)

    # Microchip Motif below 'PC' (x=3..9, y=18..24)
    for py in (19, 21, 23):
        c.p(3, py, "amber", 6)
        c.p(9, py, "amber", 6)
    c.p(5, 18, "amber", 6)
    c.p(7, 18, "amber", 6)
    c.p(5, 24, "amber", 6)
    c.p(7, 24, "amber", 6)
    c.stroke_rect(4, 19, 5, 5, R("emerald", 5))
    c.fill_rect(5, 20, 3, 3, R("ink", 2))
    c.p(6, 21, "magenta", 6)

    # Front A-frame legs (y=26..29)
    c.fill_rect(0, 26, 3, 3, R("vsteel", 4))
    c.vline(0, 26, 28, R("ink", 0))
    c.fill_rect(10, 26, 3, 3, R("vsteel", 3))
    c.vline(12, 26, 28, R("ink", 0))
    return c.im


# ===========================================================================
# 10. Cyber Pharmacy Cross Neon Pedestal Standee (1x2, 16x32)
# ===========================================================================
def build_neon_standee_med() -> Image.Image:
    """cp-v1-prop-neon-standee-med (1x2, 16x32): Illuminated pharmacy pedestal sign with glowing + cross."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 2, 26, 13, 30, shift_r=1)

    # Heavy 3/4 Dark-Steel Pedestal Base (x=2..13, y=23..29)
    draw_box_34(
        c, 2, 23, 12, 3, 4, "vsteel",
        top_idx=4, bevel_idx=6, front_idx=2, shade_idx=1, chamfer_top=True, seed=101,
    )
    c.hline(4, 11, 27, R("emerald", 4))
    # Central steel neck post (x=6..9, y=20..23)
    c.fill_rect(6, 20, 4, 3, R("vsteel", 3))
    c.vline(6, 20, 22, R("ink", 0))
    c.vline(9, 20, 22, R("ink", 0))

    # Illuminated 3/4 Pharmacy Light-Cabinet (x=2..13, y=5..20)
    # 3/4 Top Cap (y=5..9 -> 5px top plane!)
    draw_box_34(
        c, 2, 5, 12, 5, 11, "vsteel",
        top_idx=5, bevel_idx=7, front_idx=3, shade_idx=2, chamfer_top=True, seed=103,
    )
    c.hline(4, 11, 7, R("emerald", 5))

    # Illuminated Sign Face (x=3..12, y=10..19)
    c.stroke_rect(3, 10, 10, 10, R("cyan", 5))
    c.fill_rect(4, 11, 8, 8, R("emerald", 0))
    # Halo glow + crisp 6x6 medical cross '+' centered at x=5..10, y=12..17
    c.fill_rect(6, 12, 4, 6, R("emerald", 4))
    c.fill_rect(5, 13, 6, 4, R("emerald", 4))
    # Bright cyan/white-hot cross core
    c.fill_rect(7, 12, 2, 6, R("cyan", 7))
    c.fill_rect(5, 14, 6, 2, R("cyan", 7))
    c.fill_rect(7, 14, 2, 2, R("emerald", 6))

    return c.im


# ===========================================================================
# 11. Stacked Red Chochin Lantern Street Pole (1x3, 16x48)
# ===========================================================================
def build_chochin_pole_pair() -> Image.Image:
    """cp-v1-prop-chochin-pole-pair (1x3, 16x48): Black iron post hanging 2 glowing ribbed red chochin lanterns."""
    c = Canvas(16, 48)
    draw_ground_shadow(c, 1, 42, 13, 46, shift_r=1)

    # 3/4 Cast-Iron Base Pedestal (x=1..10, y=38..45)
    draw_box_34(
        c, 1, 38, 10, 3, 5, "vsteel",
        top_idx=4, bevel_idx=6, front_idx=2, shade_idx=1, chamfer_top=True, seed=111,
    )
    c.hline(3, 8, 42, R("lantern", 3))  # warm lantern reflection on base

    # Vertical Black Iron Post on Left (x=2..5, y=3..38) with 3/4 finial cap
    draw_box_34(
        c, 1, 3, 6, 3, 2, "vsteel",
        top_idx=5, bevel_idx=6, front_idx=3, shade_idx=1, chamfer_top=False, seed=113,
    )
    for y in range(7, 39):
        c.p(2, y, "ink", 0)
        c.p(3, y, "vsteel", 3 if y % 6 != 0 else 5)
        # Warm orange radiosity highlight along right side of iron pole facing lanterns
        warm = (10 <= y <= 20) or (25 <= y <= 35)
        c.p(4, y, "rust" if warm else "ink", 4 if warm else 2)
        c.p(5, y, "ink", 0)

    # Two Wrought-Iron Cantilever Arms + Scroll Braces + Ribbed Chochin Lanterns
    for arm_y, lan_y in ((7, 9), (22, 24)):
        # Horizontal iron bracket arm (x=5..14)
        c.hline(5, 14, arm_y, R("vsteel", 4))
        c.hline(5, 14, arm_y + 1, R("ink", 0))
        c.p(14, arm_y, "amber", 5)  # brass hook tip
        # Diagonal iron brace
        c.p(6, arm_y + 2, "vsteel", 2)
        c.p(7, arm_y + 1, "vsteel", 3)
        # Hanging chain at x=10
        c.p(10, lan_y, "vsteel", 5)

        # Top & Bottom Black Lacquer 3/4 Lantern Collars (x=8..12)
        c.fill_rect(8, lan_y + 1, 5, 2, R("ink", 0))
        c.hline(9, 11, lan_y + 1, R("vsteel", 4))
        c.hline(8, 12, lan_y + 2, R("amber", 5))

        # Plump Ribbed Red/Orange Chochin Body (x=6..14, y=lan_y+3 .. lan_y+10 -> 9x8)
        for dy in range(8):
            y = lan_y + 3 + dy
            inset = 1 if dy in (0, 7) else 0
            xl, xr = 6 + inset, 14 - inset
            is_rib = (dy % 2 == 1)
            for x in range(xl, xr + 1):
                dist_x = abs(x - 10)
                if x in (xl, xr):
                    c.p(x, y, "crimson", 2 if is_rib else 3)
                elif dist_x == 3:
                    c.p(x, y, "redvend", 3 if is_rib else 4)
                elif dist_x == 2:
                    c.p(x, y, "lantern", 4 if is_rib else 5)
                elif dist_x == 1:
                    c.p(x, y, "lantern", 5 if is_rib else 6)
                else:
                    c.p(x, y, "amber", 6 if is_rib else 7)

        # Bottom lacquer ring + golden tassel
        c.fill_rect(8, lan_y + 11, 5, 2, R("ink", 0))
        c.hline(8, 12, lan_y + 11, R("amber", 5))
        c.p(10, lan_y + 13, "amber", 6)
        c.p(10, lan_y + 14, "lantern", 5)

    return c.im


# ===========================================================================
# 12. Neon Takoyaki & Dumpling Hawker Cart (3x3, 48x48)
# ===========================================================================
def build_yatai_takoyaki_stall() -> Image.Image:
    """cp-v1-prop-yatai-takoyaki-stall (3x3, 48x48): Striped amber/crimson awning cart, lanterns, griddle & wheels."""
    c = Canvas(48, 48)
    draw_ground_shadow(c, 3, 40, 44, 46, shift_r=1)

    # 1. Striped Amber/Crimson 3/4 Sloped Awning (x=3..44, y=3..17 -> 15px 3/4 top plane!)
    for y in range(3, 18):
        inset = max(0, (8 - y) // 2) if y < 8 else 0
        xl, xr = 3 + inset, 44 - inset
        for x in range(xl, xr + 1):
            if y == 3 or x in (xl, xr):
                c.p(x, y, "ink", 0)
            else:
                stripe = ((x - 4) // 5) % 2
                rmp = "amber" if stripe == 0 else "crimson"
                if y == 4:
                    c.p(x, y, rmp, 6)
                elif y == 16:
                    c.p(x, y, rmp, 6)  # bright front awning bevel
                elif y == 17:
                    # Scalloped awning valance
                    dip = ((x // 3) % 2 == 0)
                    c.p(x, y, rmp if dip else "ink", 4 if dip else 0)
                else:
                    seam = ((x - 4) % 5 == 0)
                    tone = (5 if y < 11 else 4) - (1 if seam else 0)
                    c.p(x, y, rmp, max(2, tone))

    # Corner wooden/steel awning support posts
    for px in (5, 41):
        c.vline(px, 18, 40, R("ink", 0))
        c.vline(px + 1, 18, 40, R("vwood", 5))

    # 2. Dark Stall Interior + Glowing Chochin Lantern String & Steamer Baskets (y=18..26)
    c.fill_rect(7, 18, 34, 9, R("ink", 0))
    # Hanging glowing lantern string across eaves
    c.hline(7, 40, 18, R("vdarkwood", 4))
    for lx in (10, 18, 26, 34):
        c.fill_rect(lx, 19, 3, 4, R("lantern", 5))
        c.p(lx + 1, 20, "amber", 7)
        c.p(lx + 1, 21, "amber", 6)
        c.hline(lx, lx + 2, 19, R("ink", 1))
    # Stacked bamboo dumpling steamers at right rear (x=31..39, y=21..26)
    for sy in (21, 23, 25):
        c.fill_rect(31, sy, 8, 2, R("vwood", 5))
        c.hline(32, 37, sy, R("amber", 6))
    # Crisp steam puffs above steamer
    c.p(34, 19, "vsteel", 7)
    c.p(36, 20, "vsteel", 6)

    # 3. 3/4 Cedar & Steel Hawker Counter + Takoyaki Iron Griddle (x=4..43, y=26..41)
    draw_box_34(
        c, 4, 26, 40, 6, 10, "vcedar",
        top_idx=5, bevel_idx=6, front_idx=3, shade_idx=2, seed=121,
    )
    # Recessed Black Cast-Iron Takoyaki Griddle Pan (x=7..23, y=26..30) with golden takoyaki balls!
    c.fill_rect(7, 26, 17, 5, R("ink", 0))
    c.stroke_rect(7, 26, 17, 5, R("vsteel", 2))
    for gy in (27, 29):
        for gx in range(9, 22, 3):
            c.p(gx, gy, "amber", 7)      # golden batter highlight
            c.p(gx + 1, gy, "rust", 5)   # savory takoyaki sauce glaze

    # White Dumpling Boat Tray & Sauce Squeeze Bottles on Counter Right (x=25..40)
    c.fill_rect(25, 27, 8, 3, R("vsteel", 6))
    for dx in (26, 28, 30):
        c.p(dx, 28, "vsteel", 7)
    c.fill_rect(35, 26, 2, 4, R("redvend", 5))  # red sauce bottle
    c.fill_rect(38, 26, 2, 4, R("amber", 6))    # mayo bottle

    # Decorative front menu banner panels & neon under-counter strip
    c.hline(6, 41, 32, R("amber", 5))
    for bx in (8, 17, 29):
        c.fill_rect(bx, 34, 7, 5, R("crimson", 3))
        c.hline(bx + 1, bx + 5, 35, R("amber", 6))
        c.hline(bx + 1, bx + 4, 37, R("vsteel", 6))

    # 4. Spoked Hawker Cart Wheels at Bottom Left & Right (cy=41, r=4)
    for wcx in (12, 36):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d2 = dx * dx + dy * dy
                if d2 > 17:
                    continue
                if d2 >= 10:
                    c.p(wcx + dx, 41 + dy, "ink", 0 if dy > 0 else 2)
                elif dx == 0 and dy == 0:
                    c.p(wcx + dx, 41 + dy, "amber", 6)
                elif dx == 0 or dy == 0:
                    c.p(wcx + dx, 41 + dy, "vsteel", 5)
                else:
                    c.p(wcx + dx, 41 + dy, "ink", 1)

    return c.im


# ===========================================================================
# 13. Cyber Neon Cocktail & Bubble-Tea Street Bar (3x3, 48x48)
# ===========================================================================
def build_yatai_drink_bar() -> Image.Image:
    """cp-v1-prop-yatai-drink-bar (3x3, 48x48): Ribbed vblue/cyan canopy, backlit bottle shelves & LED bar."""
    c = Canvas(48, 48)
    draw_ground_shadow(c, 3, 40, 44, 46, shift_r=1)

    # 1. Ribbed vblue/cyan 3/4 Sloped Canopy (x=3..44, y=3..17 -> 15px 3/4 top plane!)
    for y in range(3, 18):
        inset = 2 if y == 3 else (1 if y in (4, 5) else 0)
        xl, xr = 3 + inset, 44 - inset
        for x in range(xl, xr + 1):
            if y == 3 or x in (xl, xr):
                c.p(x, y, "ink", 0)
            elif y == 4:
                c.p(x, y, "vblue", 6)
            elif y == 16:
                c.p(x, y, "cyan", 7)  # bright neon front eave bevel
            elif y == 17:
                c.p(x, y, "magenta", 5 if (x % 3 != 0) else 3)
            else:
                rib = (x - 4) % 4
                if rib == 0:
                    c.p(x, y, "cyan", 5 if y < 11 else 4)
                else:
                    c.p(x, y, "vblue", 4 if y < 10 else 3)

    # Rooftop Glowing Neon Cocktail/Boba Sign Topper (x=19..28, y=1..8)
    c.stroke_rect(19, 1, 10, 7, R("ink", 0))
    c.fill_rect(20, 2, 8, 5, R("ink", 1))
    c.hline(21, 26, 3, R("magenta", 6))
    c.hline(22, 25, 4, R("cyan", 7))
    c.vline(24, 5, 6, R("cyan", 6))
    c.p(25, 2, "amber", 7)  # neon straw!

    # Side chrome canopy pillars
    for px in (5, 41):
        c.vline(px, 18, 42, R("ink", 0))
        c.vline(px + 1, 18, 42, R("vsteel", 5))

    # 2. Backlit Magenta & Cyan Bottle Shelves (x=7..40, y=18..26)
    c.fill_rect(7, 18, 34, 9, R("ink", 0))
    # Left Magenta-Backlit Shelf (x=8..22, y=19..25)
    c.fill_rect(8, 19, 15, 7, R("magenta", 1))
    c.hline(8, 22, 22, R("magenta", 5))
    c.hline(8, 22, 25, R("magenta", 5))
    for bx, b_rmp in ((9, "cyan"), (12, "amber"), (15, "emerald"), (18, "magenta"), (20, "vglass")):
        c.vline(bx, 20, 21, R(b_rmp, 6))
        c.vline(bx + 1, 23, 24, R(b_rmp, 6))

    # Right Cyan-Backlit Shelf (x=25..39, y=19..25)
    c.fill_rect(25, 19, 15, 7, R("cyan", 1))
    c.hline(25, 39, 22, R("cyan", 5))
    c.hline(25, 39, 25, R("cyan", 5))
    for bx, b_rmp in ((26, "magenta"), (29, "amber"), (32, "cyan"), (35, "neonpurp"), (37, "emerald")):
        c.vline(bx, 20, 21, R(b_rmp, 6))
        c.vline(bx + 1, 23, 24, R(b_rmp, 6))

    # 3. 3/4 Glossy Bar Counter, Draft Taps & LED Front (x=4..43, y=26..43)
    draw_box_34(
        c, 4, 26, 40, 6, 12, "vblue",
        top_idx=4, bevel_idx=6, front_idx=2, shade_idx=1, seed=131,
    )
    # Polished steel/glass bar top insert
    c.fill_rect(6, 27, 36, 3, R("vsteel", 5))
    c.hline(6, 41, 31, R("cyan", 7))  # glowing cyan bar-edge bevel

    # Chrome 3-Tap Cyber-Cocktail / Boba Tower on Left (x=9..16, y=23..29)
    c.fill_rect(10, 24, 6, 5, R("vsteel", 6))
    c.stroke_rect(10, 24, 6, 5, R("ink", 0))
    c.p(11, 23, "cyan", 6)
    c.p(13, 23, "magenta", 6)
    c.p(15, 23, "amber", 6)

    # Neon drinks & shaker on counter right (x=21..39)
    for gx, g_rmp in ((22, "magenta"), (26, "cyan"), (31, "emerald"), (35, "amber")):
        c.fill_rect(gx, 27, 2, 3, R(g_rmp, 6))
        c.p(gx, 26, "vsteel", 7)

    # LED Bar Front Stripes & Ribbed Acoustic Slats (y=33..42)
    for vx in range(7, 41, 3):
        c.vline(vx, 33, 41, R("ink", 1))
    c.hline(6, 41, 34, R("magenta", 6))
    c.hline(6, 41, 37, R("cyan", 6))
    c.hline(6, 41, 40, R("neonpurp", 5))

    return c.im


# ===========================================================================
# 14. Stacked Plastic Beer & Drink Crates (2x2, 32x32)
# ===========================================================================
def _draw_bottle_crate_34(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    crate_rmp: str,
    cap_ramps: tuple[str, str, str],
    seed: int,
) -> None:
    """Single 3/4 plastic beverage crate with internal grid dividers & glinting bottle caps."""
    draw_box_34(
        c, x0, y0, w, top_h, front_h, crate_rmp,
        top_idx=5, bevel_idx=6, front_idx=4, shade_idx=2, chamfer_top=False, seed=seed,
    )
    # Recessed interior bottle grid on 3/4 top plane (x0+2 .. x0+w-3, y0+1 .. y0+top_h-2)
    c.fill_rect(x0 + 2, y0 + 1, w - 4, top_h - 2, R("ink", 1))
    # Plastic grid dividers + glinting bottle caps
    for gy in range(y0 + 1, y0 + top_h - 1, 2):
        for gx in range(x0 + 2, x0 + w - 2):
            if (gx - x0) % 3 == 1:
                c.p(gx, gy, crate_rmp, _clamp_idx(crate_rmp, 3))
            else:
                cap = cap_ramps[(gx + gy) % len(cap_ramps)]
                c.p(gx, gy, cap, _clamp_idx(cap, 6))
    # Molded front hand-grip cutout & vertical plastic ribs
    fy = y0 + top_h
    if front_h >= 5:
        grip_w = max(3, w // 3)
        gx0 = x0 + (w - grip_w) // 2
        c.fill_rect(gx0, fy + 1, grip_w, 2, R("ink", 0))
    for rx in range(x0 + 2, x0 + w - 2, 3):
        c.vline(rx, fy + 1, fy + front_h - 2, R(crate_rmp, _clamp_idx(crate_rmp, 2)))


def build_beer_crate_stack() -> Image.Image:
    """cp-v1-prop-beer-crate-stack (2x2, 32x32): 4 stacked yellow/blue/red plastic bottle crates."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 25, 30, 30, shift_r=1)

    # 1. Back-left bottom crate (Blue vblue, x=2..15, y=13..25)
    _draw_bottle_crate_34(c, 2, 13, 14, 5, 8, "vblue", ("cyan", "vsteel", "amber"), seed=141)
    # 2. Back-left upper crate stacked cleanly on top (Yellow amber, x=2..15, y=3..15)
    _draw_bottle_crate_34(c, 2, 3, 14, 6, 7, "amber", ("emerald", "vglass", "cyan"), seed=143)
    # 3. Right crate (Red redvend, x=16..29, y=9..23)
    _draw_bottle_crate_34(c, 16, 9, 14, 6, 9, "redvend", ("amber", "vglass", "cyan"), seed=145)
    # 4. Foreground offset crate (Blue vblue, x=11..25, y=16..29)
    _draw_bottle_crate_34(c, 11, 16, 15, 6, 8, "vblue", ("cyan", "amber", "magenta"), seed=147)

    return c.im


# ===========================================================================
# 15. Kowloon Alley Olive & Rust Ribbed Cargo Crates (2x2, 32x32)
# ===========================================================================
def _draw_ribbed_cargo_crate(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    rmp: str,
    stencil_rmp: str,
    seed: int,
) -> None:
    """Heavy Kowloon military/industrial ribbed cargo crate with 3/4 lid bevel & stencil marks."""
    draw_box_34(
        c, x0, y0, w, top_h, front_h, rmp,
        top_idx=4, bevel_idx=5, front_idx=3, shade_idx=2, chamfer_top=False, seed=seed,
    )
    # Recessed top lid plank seams + corner steel clasps
    for ly in range(y0 + 2, y0 + top_h - 1, 2):
        c.hline(x0 + 2, x0 + w - 3, ly, R(rmp, 3))
    for cx_c in (x0 + 1, x0 + w - 2):
        c.p(cx_c, y0 + 1, "vsteel", 5)
        c.p(cx_c, y0 + top_h - 1, "vsteel", 6)

    # Framed front face with vertical ribs & crisp cargo stencil
    fy0 = y0 + top_h
    fy1 = fy0 + front_h - 1
    if front_h >= 6:
        c.stroke_rect(x0 + 1, fy0, w - 2, front_h - 1, R(rmp, 4))
        c.fill_rect(x0 + 2, fy0 + 1, w - 4, front_h - 3, R(rmp, 2))
        for rx in range(x0 + 4, x0 + w - 3, 3):
            c.vline(rx, fy0 + 1, fy1 - 2, R(rmp, 3))
            c.vline(rx + 1, fy0 + 1, fy1 - 2, R(rmp, 1))
        # Stencil mark at top-left of front panel
        c.hline(x0 + 3, x0 + 6, fy0 + 2, R(stencil_rmp, 6))
        c.p(x0 + 3, fy0 + 3, stencil_rmp, 5)
        c.p(x0 + 5, fy0 + 3, stencil_rmp, 5)


def build_olive_wood_crates() -> Image.Image:
    """cp-v1-prop-olive-wood-crates (2x2, 32x32): 2 stacked on left + 1 beside on right (vmoss & rust/redvend)."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 25, 30, 30, shift_r=1)

    # Left bottom crate (olive-green vmoss, x=2..16, y=15..28)
    _draw_ribbed_cargo_crate(c, 2, 15, 15, 5, 9, "vmoss", "amber", seed=151)
    # Left upper crate stacked cleanly on left bottom (olive-green vmoss, x=2..16, y=3..16)
    _draw_ribbed_cargo_crate(c, 2, 3, 15, 6, 8, "vmoss", "vsteel", seed=153)
    # Right crate beside them (rugged rust-red cargo crate, x=16..30, y=11..28)
    _draw_ribbed_cargo_crate(c, 16, 11, 15, 7, 11, "rust", "vsteel", seed=155)
    # Subtle redvend industrial band & amber cargo stencil on right crate
    c.hline(17, 29, 17, R("redvend", 5))
    c.hline(18, 28, 22, R("redvend", 2))
    c.fill_rect(25, 20, 3, 2, R("amber", 6))

    return c.im


# ===========================================================================
# 16. Waterproof-Taped Cardboard Parcels & Wooden Pallet (2x2, 32x32)
# ===========================================================================
def _draw_parcel_box(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    box_rmp: str,
    tape_rmp: str,
    seed: int,
) -> None:
    """3/4 cardboard parcel carton with waterproof packing tape stripe & cyan holo shipping label."""
    draw_box_34(
        c, x0, y0, w, top_h, front_h, box_rmp,
        top_idx=5, bevel_idx=6, front_idx=4, shade_idx=3, chamfer_top=False, seed=seed,
    )
    # Waterproof packing tape strip across center of 3/4 top & overlapping front lip
    tx = x0 + w // 2
    c.vline(tx, y0 + 1, y0 + top_h + min(2, front_h - 2), R(tape_rmp, _clamp_idx(tape_rmp, 6)))
    if w >= 10:
        c.vline(tx - 1, y0 + 1, y0 + top_h + min(2, front_h - 2), R(tape_rmp, _clamp_idx(tape_rmp, 5)))
    # Glowing cyan holo shipping label on front face
    ly = y0 + top_h + 1
    if front_h >= 4 and w >= 9:
        c.fill_rect(x0 + 2, ly, 3, 2, R("cyan", 6))
        c.p(x0 + 2, ly, "vglass", 7)


def build_cardboard_parcel_pile() -> Image.Image:
    """cp-v1-prop-cardboard-parcel-pile (2x2, 32x32): Wooden pallet stacked with 4 varied taped parcels."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 26, 30, 30, shift_r=1)

    # 1. 3/4 Wooden Cargo Pallet at Bottom (x=1..30, y=21..29)
    draw_box_34(
        c, 1, 21, 30, 5, 4, "vwood",
        top_idx=5, bevel_idx=6, front_idx=3, shade_idx=2, chamfer_top=False, seed=161,
    )
    # Slatted deck gaps on pallet top & dark forklift pockets on front
    for sy in (22, 24):
        c.hline(3, 28, sy, R("vdarkwood", 2))
    c.fill_rect(5, 27, 7, 2, R("ink", 0))
    c.fill_rect(20, 27, 7, 2, R("ink", 0))

    # 2. Four Varied 3/4 Cardboard Parcel Boxes
    # Box A: Large back-left kraft carton (x=3..16, y=10..23)
    _draw_parcel_box(c, 3, 10, 14, 6, 8, "rust", "amber", seed=163)
    # Box B: Medium back-right grey-olive waterproof carton (x=16..28, y=11..24)
    _draw_parcel_box(c, 16, 11, 13, 6, 8, "crate", "amber", seed=165)
    c.p(25, 19, "magenta", 6)  # fragile holo sticker
    # Box C: Top stacked parcel (x=6..18, y=3..12)
    _draw_parcel_box(c, 6, 3, 13, 5, 5, "crate", "vsteel", seed=167)
    # Box D: Foreground parcel box (x=12..24, y=15..25)
    _draw_parcel_box(c, 12, 15, 13, 5, 6, "rust", "amber", seed=169)

    return c.im


# ===========================================================================
# 17. Storefront Vinyl Umbrella Stand & Caution Sign (1x2, 16x32)
# ===========================================================================
def build_umbrella_rack_sign() -> Image.Image:
    """cp-v1-prop-umbrella-rack-sign (1x2, 16x32): Metal umbrella rack with vinyl umbrellas + yellow caution sign."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 1, 26, 15, 30, shift_r=1)

    # 1. Metal Umbrella Rack Stand on Left (x=1..9, y=13..28)
    # 3/4 open top rim (y=13..16)
    c.stroke_rect(1, 13, 9, 4, R("ink", 0))
    c.fill_rect(2, 14, 7, 2, R("ink", 1))
    c.hline(2, 8, 13, R("vsteel", 5))
    c.hline(2, 8, 16, R("vsteel", 7))  # bright front rim bevel

    # Folded Clear/Cyan & Pink Umbrellas protruding from rack (y=6..15)
    # Left cyan/clear vinyl umbrella (x=2..4, y=7..15)
    c.hline(2, 3, 7, R("vsteel", 7))   # curved J-handle
    c.vline(3, 8, 15, R("cyan", 6))
    c.vline(4, 10, 15, R("vglass", 6))
    # Center tall clear-white vinyl umbrella (x=5..6, y=6..15)
    c.hline(5, 6, 6, R("amber", 6))    # wooden J-handle
    c.vline(5, 7, 15, R("vglass", 7))
    c.vline(6, 9, 15, R("cyan", 4))
    # Right pink umbrella (x=7..8, y=8..15)
    c.hline(7, 8, 8, R("magenta", 6))
    c.vline(7, 9, 15, R("magenta", 5))
    c.vline(8, 10, 15, R("crimson", 4))

    # Rack lower body & drip tray (x=1..9, y=17..28)
    c.stroke_rect(1, 17, 9, 12, R("ink", 0))
    c.vline(2, 17, 26, R("vsteel", 5))
    c.vline(8, 17, 26, R("vsteel", 3))
    c.fill_rect(3, 17, 5, 7, R("ink", 1))
    # Umbrella tips visible inside open frame
    c.vline(3, 17, 23, R("cyan", 4))
    c.vline(5, 17, 23, R("vglass", 5))
    c.vline(7, 17, 23, R("magenta", 4))
    c.hline(2, 8, 21, R("vsteel", 4))  # mid crossbar
    # Steel drip pan at bottom (y=24..27)
    c.fill_rect(2, 24, 7, 4, R("sconcrete", 4))
    c.hline(2, 8, 24, R("vsteel", 6))
    c.p(4, 26, "cyan", 5)

    # 2. Tiny Yellow Wet-Floor Caution Fold-Sign on Right Foreground (x=9..15, y=17..29)
    # Rear leg peeking at x=14..15
    c.vline(14, 19, 28, R("amber", 3))
    c.vline(15, 20, 28, R("ink", 0))
    # 3/4 yellow A-frame caution board (x=9..14, y=17..29)
    c.stroke_rect(9, 17, 6, 12, R("ink", 0))
    c.hline(10, 13, 18, R("amber", 7))  # 3/4 top hinge highlight
    c.fill_rect(10, 19, 4, 9, R("amber", 5))
    c.hline(10, 13, 19, R("amber", 6))
    # Tiny dark hazard exclamation mark in center
    c.vline(11, 21, 23, R("ink", 0))
    c.p(12, 22, "redvend", 4)
    c.p(11, 25, "ink", 0)

    return c.im


# ===========================================================================
# 18. Convenience Store Outdoor Glass-Top Ice Freezer Chest (2x2, 32x32)
# ===========================================================================
def build_ice_freezer_chest() -> Image.Image:
    """cp-v1-prop-ice-freezer-chest (2x2, 32x32): 3/4 chest freezer with twin frost glass lids & vent grille."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 1, 26, 30, 30, shift_r=1)

    # 1. 3/4 Chest Freezer Body & Angled Glass Top (x=1..30, y=7..29)
    # Top plane y=7..17 (11px = 48% of height!), front cabinet y=18..29 (12px)
    draw_box_34(
        c, 1, 7, 30, 11, 12, "vsteel",
        top_idx=6, bevel_idx=7, front_idx=5, shade_idx=4, chamfer_top=False, seed=181,
    )
    # Blue rubber bumper collar framing the sliding glass top
    c.stroke_rect(2, 8, 28, 9, R("vblue", 4))

    # Twin Sliding Frost-Glow Glass Lids (Left: x=3..15, Right: x=16..28, y=9..15)
    for pane_idx, px0 in enumerate((3, 16)):
        for y in range(9, 16):
            for x in range(px0, px0 + 13):
                diag = (x - px0) + (y - 9)
                if diag in (2, 3, 9):
                    c.p(x, y, "vglass", 7)  # crisp frost glass reflection
                elif diag in (4, 10):
                    c.p(x, y, "cyan", 6)
                else:
                    c.p(x, y, "cyan", 4 if y < 13 else 3)
        # Colorful ice-cream / popsicle packs visible beneath glass
        if pane_idx == 0:
            c.fill_rect(px0 + 2, 12, 3, 2, R("magenta", 5))
            c.fill_rect(px0 + 7, 11, 3, 2, R("amber", 6))
            c.vline(px0 + 11, 10, 14, R("vsteel", 4))  # sliding handle bar
        else:
            c.vline(px0 + 1, 10, 14, R("vsteel", 4))
            c.fill_rect(px0 + 4, 12, 3, 2, R("emerald", 5))
            c.fill_rect(px0 + 8, 11, 3, 2, R("cyan", 7))

    # Center aluminum divider track between glass doors
    c.vline(15, 8, 16, R("vsteel", 6))
    c.vline(16, 8, 16, R("ink", 1))

    # 2. White/Steel Front Cabinet Details (y=18..28)
    # Convenience-store cyan/blue livery stripe across upper front
    c.hline(2, 29, 19, R("cyan", 5))
    c.hline(2, 29, 20, R("vblue", 4))

    # Digital temperature controller & ice badge on left (x=4..12, y=22..26)
    c.fill_rect(4, 22, 6, 3, R("ink", 0))
    c.hline(5, 8, 23, R("emerald", 6))  # green '-18C' LED readout
    c.fill_rect(11, 22, 4, 4, R("cyanwash", 5))
    c.p(12, 23, "vglass", 7)

    # Louvered Compressor Vent Grille on Right (x=18..28, y=22..27)
    c.stroke_rect(18, 22, 10, 5, R("vsteel", 3))
    for vy in (23, 25):
        c.hline(19, 26, vy, R("ink", 1))
    c.hline(2, 29, 28, R("ink", 1))

    return c.im


# ===========================================================================
# 19. Armored Street Crypto ATM Kiosk (1x2, 16x32)
# ===========================================================================
def build_atm_crypto_kiosk() -> Image.Image:
    """cp-v1-prop-atm-crypto-kiosk (1x2, 32h x 16w): 3/4 hooded armored street ATM with amber/cyan screen."""
    c = Canvas(16, 32)
    draw_ground_shadow(c, 1, 26, 14, 30, shift_r=1)

    # 1. Sloped 3/4 Armored Security Shroud & Upper Body (x=1..14, y=3..29)
    # Top security hood plane y=3..9 (7px!), bright front brow bevel at y=9
    draw_box_34(
        c, 1, 3, 14, 7, 20, "sconcrete",
        top_idx=4, bevel_idx=7, front_idx=3, shade_idx=2, chamfer_top=True, seed=191,
    )
    # Glowing top crypto beacon strip on 3/4 roof
    c.fill_rect(4, 5, 8, 2, R("ink", 0))
    c.hline(5, 7, 5, R("amber", 6))
    c.hline(8, 10, 5, R("cyan", 6))

    # 2. Recessed Terminal Bay under Security Hood (x=2..13, y=10..17)
    c.fill_rect(2, 10, 12, 8, R("ink", 0))
    # Glowing Amber/Cyan Crypto Screen (x=3..9, y=11..16)
    c.fill_rect(3, 11, 7, 5, R("cyan", 1))
    c.hline(3, 9, 11, R("cyan", 6))
    # Glowing golden crypto coin icon + cyan ticker line
    c.fill_rect(5, 12, 3, 3, R("amber", 6))
    c.p(6, 13, "amber", 7)
    c.p(4, 15, "cyan", 6)
    c.p(8, 14, "cyan", 7)
    # Card/Hardware-Wallet Slot & Biometric Scanner on Right (x=11..12)
    c.fill_rect(11, 11, 2, 2, R("emerald", 6))  # lit card slot
    c.p(11, 14, "magenta", 6)                   # QR optical eye

    # 3. Protruding 3/4 Armored Keypad Shelf (x=1..14, y=17..20)
    c.stroke_rect(1, 17, 14, 4, R("ink", 0))
    c.fill_rect(2, 18, 12, 1, R("vsteel", 5))
    c.hline(2, 13, 19, R("vsteel", 7))  # 1px bright shelf bevel
    for kx, k_rmp in ((4, "vsteel"), (6, "vsteel"), (8, "amber"), (10, "emerald")):
        c.p(kx, 18, k_rmp, 6 if k_rmp != "vsteel" else 7)

    # 4. Lower Armored Vault Door, Cash Slot & Hazard Trim (y=21..28)
    c.fill_rect(4, 21, 8, 2, R("ink", 0))
    c.hline(5, 10, 21, R("cyan", 5))  # illuminated cash dispenser lip
    c.stroke_rect(3, 23, 10, 5, R("ink", 1))
    c.p(11, 25, "vsteel", 6)          # heavy vault lock
    # Hazard stripe accent along vault base
    for hx in range(3, 13):
        c.p(hx, 27, "amber" if (hx % 2 == 0) else "ink", 5 if (hx % 2 == 0) else 0)

    return c.im


# ===========================================================================
# 20. Midnight Delivery Scooter with Insulated '電' Box (2x2, 32x32)
# ===========================================================================
def _draw_scooter_wheel(c: Canvas, cx: int, cy: int) -> None:
    """Compact 7x7 3/4 scooter wheel with dark tire & steel rim."""
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 > 10:
                continue
            if d2 >= 5:
                c.p(cx + dx, cy + dy, "ink", 0 if dy >= 0 else 2)
            elif dx == 0 and dy == 0:
                c.p(cx + dx, cy + dy, "cyan", 6)
            else:
                c.p(cx + dx, cy + dy, "vsteel", 6 if dy <= 0 else 4)


def build_scooter_delivery_box() -> Image.Image:
    """cp-v1-prop-scooter-delivery-box (2x2, 32x32): Red/steel delivery scooter with windshield & 電 trunk."""
    c = Canvas(32, 32)
    draw_ground_shadow(c, 2, 25, 29, 30, shift_r=1)

    # 1. Twin Scooter Wheels & Center Parking Kickstand (y=22..29)
    _draw_scooter_wheel(c, cx=8, cy=25)
    _draw_scooter_wheel(c, cx=24, cy=25)
    # Center double-kickstand grounded firmly
    c.vline(15, 24, 28, R("vsteel", 4))
    c.vline(16, 24, 28, R("ink", 0))
    c.hline(14, 17, 28, R("vsteel", 3))

    # 2. Rear Engine Cowl, Step-Through Floorboard & Cushioned 3/4 Seat (x=5..23, y=15..25)
    # Rear red body fender (x=5..16, y=18..24)
    for y in range(18, 25):
        for x in range(5, 17):
            if x == 5 or y == 24:
                c.p(x, y, "ink", 0)
            elif y == 18:
                c.p(x, y, "redvend", 6)
            else:
                c.p(x, y, "redvend", 4 if y < 22 else 2)
    c.fill_rect(4, 19, 2, 2, R("amber", 6))  # rear brake/turn lamp

    # Flat delivery step-through floorboard (x=16..22, y=21..24)
    c.fill_rect(16, 21, 7, 3, R("wetslate", 3))
    c.hline(16, 22, 21, R("vsteel", 5))
    c.hline(15, 23, 24, R("ink", 0))

    # Cushioned 3/4 Rider Seat (x=13..19, y=14..18)
    draw_box_34(
        c, 13, 14, 7, 3, 2, "vsteel",
        top_idx=3, bevel_idx=4, front_idx=1, shade_idx=0, chamfer_top=True, seed=201,
    )

    # 3. Boxy Rear Insulated Delivery Trunk with Glowing '電' Emblem (x=1..14, y=3..19)
    # Generous 3/4 Top Lid (y=3..8 -> 6px!) + Red Framed Side Panel (y=9..19 -> 11px)
    draw_box_34(
        c, 1, 3, 14, 6, 11, "redvend",
        top_idx=5, bevel_idx=6, front_idx=4, shade_idx=3, chamfer_top=False, seed=203,
    )
    # Chrome top thermal latch & high-vis reflector strip on 3/4 lid
    c.hline(3, 12, 5, R("vsteel", 6))
    c.p(7, 8, "amber", 7)
    # Dark inset badge panel (x=3..11, y=9..17) framed by red trunk edges + glowing '電' emblem
    c.fill_rect(3, 9, 9, 9, R("ink", 1))
    c.draw_galmuri("電", 3, 9, "amber", 7)

    # 4. Front Sculpted Legshield, Handlebars & Tall Clear Windshield (x=19..29, y=4..24)
    # Tall raked 3/4 clear/cyan windshield (x=19..24, y=4..12)
    for y in range(4, 13):
        wx0 = 19 + (y - 4) // 3
        wx1 = 22 + (y - 4) // 2
        for x in range(wx0, wx1 + 1):
            if x in (wx0, wx1) or y == 4:
                c.p(x, y, "vglass", 6 if x == wx0 else 3)
            else:
                c.p(x, y, "cyan", 6 if (x + y) % 3 == 0 else 4)

    # Handlebars, brake levers & amber turn mirror (x=18..24, y=11..13)
    c.hline(18, 23, 11, R("vsteel", 6))
    c.hline(18, 22, 12, R("ink", 0))
    c.p(18, 10, "vsteel", 7)  # mirror

    # Red sculpted front apron & fender (x=21..29, y=12..23)
    for y in range(12, 24):
        fx0 = 21 if y < 20 else 22
        fx1 = min(29, 24 + (y - 12) // 2)
        for x in range(fx0, fx1 + 1):
            if x == fx1 or y == 23:
                c.p(x, y, "ink", 0)
            elif y <= 14:
                c.p(x, y, "redvend", 6)
            else:
                c.p(x, y, "redvend", 4 if y < 20 else 3)

    # Bright LED Headlamp & Front Parcel Basket Accent
    c.fill_rect(26, 14, 3, 2, R("cyan", 7))
    c.p(25, 16, "amber", 6)  # front turn blinker

    return c.im


# ===========================================================================
# PACK_A_SPECS REGISTRY (20 Storefront, Hawker, Standee, Crate & Kiosk Props)
# ===========================================================================
PACK_A_SPECS = [
    ("cp-v1-prop-vending-duo-rb", "적청 트윈 네온 음료 자판기", 2, 2, "prop", None, build_vending_duo_rb),
    ("cp-v1-prop-gachapon-bank", "2단 네온 가챠폰 캡슐토이 뱅크", 2, 2, "prop", None, build_gachapon_bank),
    ("cp-v1-prop-arcade-duo-outdoor", "스트리트 레트로 사이버 오락기 2연속", 2, 2, "prop", None, build_arcade_duo_outdoor),
    ("cp-v1-prop-newsstand-kiosk", "24시 사이버 잡지·데이터칩 가판 부스", 3, 3, "prop", None, build_newsstand_kiosk),
    ("cp-v1-prop-ramen-table-red", "포장마차 원형 적색 테이블·스툴 세트", 2, 2, "prop", None, build_ramen_table_red),
    ("cp-v1-prop-izakaya-table-cyan", "뒷골목 맥주상자 테이블·네온 스툴 세트", 2, 2, "prop", None, build_izakaya_table_cyan),
    ("cp-v1-prop-counter-stools-row", "노점 전면 적색 스툴 3열", 2, 1, "prop", None, build_counter_stools_row),
    ("cp-v1-prop-neon-standee-ramen", "심야 라멘 네온 A형 입간판", 1, 2, "prop", None, build_neon_standee_ramen),
    ("cp-v1-prop-neon-standee-cyber", "사이버 개조 시안 A형 입간판", 1, 2, "prop", None, build_neon_standee_cyber),
    ("cp-v1-prop-neon-standee-med", "전자약국 십자 네온 입간판", 1, 2, "prop", None, build_neon_standee_med),
    ("cp-v1-prop-chochin-pole-pair", "적색 제등 2단 거리 조명주", 1, 3, "prop", None, build_chochin_pole_pair),
    ("cp-v1-prop-yatai-takoyaki-stall", "네온 타코야키·만두 포장마차", 3, 3, "prop", None, build_yatai_takoyaki_stall),
    ("cp-v1-prop-yatai-drink-bar", "사이버 네온 칵테일·버블티 노점 바", 3, 3, "prop", None, build_yatai_drink_bar),
    ("cp-v1-prop-beer-crate-stack", "플라스틱 맥주·음료 상자 적재더미", 2, 2, "prop", None, build_beer_crate_stack),
    ("cp-v1-prop-olive-wood-crates", "구룡 골목 국방·적갈 화물상자 더미", 2, 2, "prop", None, build_olive_wood_crates),
    ("cp-v1-prop-cardboard-parcel-pile", "방수 테이프 택배 박스와 팔레트 더미", 2, 2, "prop", None, build_cardboard_parcel_pile),
    ("cp-v1-prop-umbrella-rack-sign", "상점 앞 비닐우산 꽂이와 주의 표지", 1, 2, "prop", None, build_umbrella_rack_sign),
    ("cp-v1-prop-ice-freezer-chest", "편의점 야외 유리문 냉동 쇼케이스", 2, 2, "prop", None, build_ice_freezer_chest),
    ("cp-v1-prop-atm-crypto-kiosk", "거리 방호 크립토 ATM 단말기", 1, 2, "prop", None, build_atm_crypto_kiosk),
    ("cp-v1-prop-scooter-delivery-box", "보온 배달통 장착 심야 배달 스쿠터", 2, 2, "prop", None, build_scooter_delivery_box),
]


def _render_preview_sheet(items: list[tuple[str, int, int, Image.Image, float]], out_path: Path) -> None:
    scale = 2
    cols = 5
    cell_w = 196
    cell_h = 152
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (18, 16, 30, 255))
    dr = ImageDraw.Draw(sheet)

    for idx, (pid, tw, th, im, cov) in enumerate(items):
        r, c_idx = divmod(idx, cols)
        ox = 8 + c_idx * cell_w
        oy = 8 + r * cell_h
        dr.rectangle([ox + 2, oy + 2, ox + cell_w - 4, oy + cell_h - 4], fill=(32, 28, 48, 255), outline=(68, 66, 94, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        px = ox + (cell_w - up.width) // 2
        py = oy + 8 + (cell_h - 36 - up.height) // 2
        for gy in range(0, up.height + 1, 16 * scale):
            dr.line([(px, py + gy), (px + up.width, py + gy)], fill=(48, 44, 68, 255))
        for gx in range(0, up.width + 1, 16 * scale):
            dr.line([(px + gx, py), (px + gx, py + up.height)], fill=(48, 44, 68, 255))
        sheet.alpha_composite(up, (px, py))
        short = pid.replace("cp-v1-prop-", "")
        dr.text((ox + 6, oy + cell_h - 24), f"{short} ({tw}x{th}) {cov:.0f}%", fill=(196, 228, 236, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def _self_test() -> None:
    if len(PACK_A_SPECS) != 20:
        raise AssertionError(f"Expected 20 specs in PACK_A_SPECS, got {len(PACK_A_SPECS)}")

    seen_ids: set[str] = set()
    rendered: list[tuple[str, int, int, Image.Image, float]] = []

    for pid, ko, tw, th, role, door, fn in PACK_A_SPECS:
        if pid in seen_ids:
            raise AssertionError(f"Duplicate pid: {pid}")
        seen_ids.add(pid)
        if not ko or role != "prop" or door is not None:
            raise AssertionError(f"Unexpected metadata on {pid}: {(ko, role, door)}")

        im = fn()
        exp_size = (tw * 16, th * 16)
        if im.mode != "RGBA" or im.size != exp_size:
            raise AssertionError(f"{pid}: expected RGBA {exp_size}, got {im.mode} {im.size}")

        total_px = im.width * im.height
        opaque = 0
        alpha_violations = 0
        black_violations = 0
        palette_violations = 0

        px_acc = im.load()
        assert px_acc is not None
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px_acc[x, y]
                if a == 0:
                    continue
                if a != 255:
                    alpha_violations += 1
                    continue
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black_violations += 1
                if (r, g, b) not in ALLOWED_RGB:
                    palette_violations += 1

        coverage = (opaque * 100.0) / total_px
        if alpha_violations or black_violations or palette_violations:
            raise AssertionError(
                f"{pid} gate violation: pv={palette_violations} av={alpha_violations} black={black_violations}"
            )
        if coverage < 22.0:
            raise AssertionError(f"{pid} coverage too low: {coverage:.1f}% < 22.0%")

        rendered.append((pid, tw, th, im, coverage))
        print(f"OK  {pid:<32s}  {im.width:2d}x{im.height:2d}  cov={coverage:5.1f}%  pv=0 av=0 black=0")

    preview_path = Path("/tmp/cp_pack_a_preview.png")
    _render_preview_sheet(rendered, preview_path)
    print(f"\nVerified all {len(rendered)} Pack A props -> {preview_path}")


if __name__ == "__main__":
    _self_test()
