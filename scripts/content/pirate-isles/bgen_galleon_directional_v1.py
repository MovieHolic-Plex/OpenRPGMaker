#!/usr/bin/env python3
"""4-Direction Curved 3/4 Top-Down 16-Bit JRPG Galleon Hull & Sail Generator v1.

Generates West (<-), North (^), and South (v) curved modular galleon parts to pair
with the existing East (->) parts (`galleon-hull-v2`, `galleon-quarterdeck-v2`,
`galleon-sail-east-v2`), strictly locked to:
  `harness/building-gen/palettes/pirate-isles.json` (`pv=0`, `av=0`, `#000000=0px`).

Output: `tiledata/pirate-isles/galleon-directional-v1/parts/*.png`
Preview: `tiledata/pirate-isles/galleon-directional-v1/sheet_4dirs_preview.png`
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from building_gen.palette import load_palette, verify_part_image  # noqa: E402
import bgen_galleon_hull_v2 as HULL  # noqa: E402
import bgen_v2_galleon_sail_east as SAIL  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "galleon-directional-v1"
PARTS_DIR = OUT_ROOT / "parts"

EAST_HULL_DIR = ROOT / "tiledata" / "pirate-isles" / "galleon-hull-v2" / "parts"
EAST_QD_DIR = ROOT / "tiledata" / "pirate-isles" / "galleon-quarterdeck-v2" / "parts"
EAST_SAIL_DIR = ROOT / "tiledata" / "pirate-isles" / "galleon-sail-east-v2" / "parts"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
R = HULL.R
Canvas = HULL.Canvas
T = 16

# Rotated 90-deg vertical teak deck planks (100% strictly within DECK_RGB!)
VDECK_ARR = np.ascontiguousarray(np.rot90(HULL.DECK_ARR, 1))


def vdeck_px(x: int, y: int) -> RGBA:
    p = VDECK_ARR[y % 64, x % 64]
    return (int(p[0]), int(p[1]), int(p[2]), 255)


def vgrain(x: int, y: int, salt: int = 0) -> int:
    return HULL.hgrain(y, x, salt)


# ==============================================================================
# 1. WEST (<-) — Exact 3/4 Horizontal Mirror of East (->) Parts
# ==============================================================================
WEST_MIRRORS: list[tuple[Path, str]] = [
    (EAST_HULL_DIR / "pi-gal-stern-nw.png", "pi-gal-w-stern-ne"),
    (EAST_HULL_DIR / "pi-gal-stern-mid.png", "pi-gal-w-stern-mid"),
    (EAST_HULL_DIR / "pi-gal-stern-sw.png", "pi-gal-w-stern-se"),
    (EAST_HULL_DIR / "pi-gal-bow-north.png", "pi-gal-w-bow-north"),
    (EAST_HULL_DIR / "pi-gal-bow-prow.png", "pi-gal-w-bow-prow"),
    (EAST_HULL_DIR / "pi-gal-bow-south.png", "pi-gal-w-bow-south"),
    (EAST_QD_DIR / "pi-qd-bulk-n.png", "pi-qd-w-bulk-n"),
    (EAST_QD_DIR / "pi-qd-bulk-stairs.png", "pi-qd-w-bulk-stairs"),
    (EAST_QD_DIR / "pi-qd-bulk-door.png", "pi-qd-w-bulk-door"),
    (EAST_QD_DIR / "pi-qd-bulk-stairs-s.png", "pi-qd-w-bulk-stairs-s"),
    (EAST_QD_DIR / "pi-qd-bulk-s.png", "pi-qd-w-bulk-s"),
    (EAST_QD_DIR / "pi-qd-helm-east.png", "pi-qd-w-helm"),
    (EAST_SAIL_DIR / "pi-gal-mast-east.png", "pi-gal-w-mast"),
    (EAST_SAIL_DIR / "pi-gal-foremast-east.png", "pi-gal-w-foremast"),
]


def build_west_mirrors() -> list[tuple[str, Image.Image]]:
    out: list[tuple[str, Image.Image]] = []
    for src, pid in WEST_MIRRORS:
        im = Image.open(src).convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
        out.append((pid, im))
    return out


# ==============================================================================
# 2. Shared Vertical Ship Geometry (Width = 14 tiles = 224px, Center = 112)
# ==============================================================================
VW = 14 * T  # 224px
VCX = VW // 2  # 112px


def build_v_deck_planks() -> Canvas:
    c = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            c.p(x, y, vdeck_px(x, y))
    return c


def draw_v_gunwale_row(c: Canvas, y: int, *, side: str, ornate: bool = False, x_outer: int = 8) -> None:
    """Draw one horizontal slice of a vertical port/starboard gunwale wall.

    side='w': outer ocean on left (x < x_outer), caprail x_outer+6..x_outer+15, deck x >= 28.
    side='e': exact mirror around VW - 1.
    """
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]

    def put_sym(lx: int, col: RGBA) -> None:
        if side == "w":
            c.p(lx, y, col)
        else:
            c.p(VW - 1 - lx, y, col)

    g = vgrain(x_outer, y, 7 if not ornate else 19)
    # Subtle outer hull sea-foam lapping along waterline
    foam_wave = math.sin(y * 0.28 + (0.0 if side == "w" else 1.1))
    if foam_wave > 0.35:
        put_sym(x_outer - 2, wh[5] if foam_wave > 0.7 else gl[6])
    if foam_wave > -0.15:
        put_sym(x_outer - 1, wh[6] if foam_wave > 0.45 else tl[4])

    # Outer hull cheek (x_outer .. x_outer+5)
    put_sym(x_outer, dw[0])
    put_sym(x_outer + 1, wd[1] if g < 11 else dw[2])
    put_sym(x_outer + 2, wd[2] if g < 10 else wd[3])
    put_sym(x_outer + 3, rd[2] if ornate else (wd[3] if (y % 8 != 0) else dw[1]))
    put_sym(x_outer + 4, ch[6] if ornate and (y % 4 != 0) else (rd[1] if ornate else wd[4]))
    put_sym(x_outer + 5, dw[1])

    # Heavy beveled oak caprail (x_outer+6 .. x_outer+15)
    is_post = (y % 16) in (0, 1, 2)
    put_sym(x_outer + 6, dw[0])
    put_sym(x_outer + 7, yl[4] if (ornate and is_post) else (cd[6] if g % 4 != 0 else fw[5]))
    put_sym(x_outer + 8, ch[6] if (ornate and is_post) else (cd[5] if g < 11 else fw[4]))
    put_sym(x_outer + 9, cd[5] if not is_post else ch[5])
    put_sym(x_outer + 10, fw[4] if g < 11 else cd[4])
    put_sym(x_outer + 11, cd[4] if g < 10 else wd[5])
    put_sym(x_outer + 12, cd[3])
    put_sym(x_outer + 13, wd[4] if not is_post else dw[2])
    put_sym(x_outer + 14, dw[1])

    # Inner gunwale timber + waterway shadow onto deck (x_outer+15 .. 27)
    put_sym(x_outer + 15, wd[3] if (y % 16) not in (7, 8) else dw[1])
    put_sym(x_outer + 16, wd[2] if (y % 16) not in (7, 8) else ch[4])
    put_sym(x_outer + 17, dw[2])
    put_sym(x_outer + 18, dw[1])

    # Seamless inner deck edge up to tile boundary (x=28..31)
    for lx in range(x_outer + 19, 32):
        dx = lx if side == "w" else (VW - 1 - lx)
        col = vdeck_px(dx, y)
        if lx == x_outer + 19:
            col = dw[2]
        put_sym(lx, col)

    # Brass belaying pin / gunwale ring every 16px
    if (y % 16) == 8:
        put_sym(x_outer + 9, yl[4])
        put_sym(x_outer + 10, ch[5])
        put_sym(x_outer + 11, dw[1])


def build_v_rail(side: str, ornate: bool = False) -> Canvas:
    """2x2 (32x32) modular vertical gunwale rail (west or east)."""
    full = Canvas(VW, 32)
    x_out = 6 if ornate else 8
    for y in range(32):
        draw_v_gunwale_row(full, y, side=side, ornate=ornate, x_outer=x_out)
    return full.crop(0 if side == "w" else VW - 32, 0, 32, 32)


def build_v_cannon(side: str) -> Canvas:
    """3x2 (48x32) vertical gunwale with port/starboard broadside naval cannon."""
    full = Canvas(VW, 32)
    for y in range(32):
        draw_v_gunwale_row(full, y, side=side, ornate=False, x_outer=8)
        # Fill third tile (x=32..47 or VW-48..VW-33) with vertical deck planks
        for lx in range(32, 48):
            rx = lx if side == "w" else (VW - 1 - lx)
            full.p(rx, y, vdeck_px(rx, y))

    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    wd = R["wood"]

    def put_s(lx: int, y: int, col: RGBA) -> None:
        full.p(lx if side == "w" else (VW - 1 - lx), y, col)

    # Cut brass-lined gunwale embrasure (y=9..22, x=13..26)
    for y in range(9, 23):
        for lx in range(13, 27):
            put_s(lx, y, dw[1] if y in (9, 22) else wd[2])
        put_s(14, y, ch[5] if y in (10, 21) else dw[0])

    # Cast-iron barrel poking outward (lx = 1..30, cy = 15..16)
    for lx in range(2, 31):
        # Taper slightly toward muzzle (lx=2..5 muzzle ring, lx=29..30 cascabel knob)
        half_h = 3 if lx >= 16 else (2 if lx >= 5 else 3)
        if lx in (2, 3):
            half_h = 3
        if lx == 30:
            half_h = 2
        for dy in range(-half_h, half_h + 1):
            y = 15 + dy
            if dy in (-half_h, half_h) or lx in (2, 30):
                col = kr[0]
            elif dy == -half_h + 1:
                col = st[5] if lx in (3, 12, 22) else st[4]
            elif dy == 0:
                col = st[3] if lx % 7 != 0 else st[4]
            else:
                col = st[1] if dy < half_h - 1 else kr[1]
            put_s(lx, y, col)
    # Muzzle bore
    put_s(1, 14, kr[0])
    put_s(1, 15, dw[0])
    put_s(1, 16, dw[0])
    put_s(1, 17, kr[0])
    # Cascabel brass touch-hole & knob
    put_s(31, 15, ch[5])
    put_s(31, 16, dw[1])

    # Red-lacquered 4-wheel naval gun carriage inside deck (lx = 27..41, y = 9..22)
    for y in range(10, 22):
        for lx in range(27, 41):
            if y in (10, 21) or lx in (27, 40):
                put_s(lx, y, dw[0])
            elif y in (11, 12, 19, 20):
                put_s(lx, y, rd[3] if y in (11, 19) else rd[1])
            elif lx in (34, 35, 36, 37, 38, 39):
                put_s(lx, y, rd[2] if y < 16 else rd[1])
    # 4 oak/iron carriage trucks (wheels)
    for wx in (29, 37):
        for wy in (9, 22):
            for dx in range(3):
                put_s(wx + dx, wy, dw[0] if dx in (0, 2) else ch[4])
                put_s(wx + dx, wy + (-1 if wy == 9 else 1), dw[1] if dx != 1 else yl[3])
    # Small pyramid of 3 iron cannonballs tucked beside carriage (lx=42..45, y=18..22)
    for bx, by in ((43, 20), (45, 20), (44, 18)):
        put_s(bx, by, st[4])
        put_s(bx + 1, by, st[2])
        put_s(bx, by + 1, st[1])
        put_s(bx + 1, by + 1, kr[0])

    return full.crop(0 if side == "w" else VW - 48, 0, 48, 32)


def draw_glowing_window(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Warm candlelit leaded stern/cabin gallery window matching East galleon style."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    wd = R["wood"]

    for dy in range(h):
        for dx in range(w):
            x, y = x0 + dx, y0 + dy
            if dx in (0, w - 1) or dy in (0, h - 1):
                c.p(x, y, dw[0])
            elif dx in (1, w - 2) or dy in (1, h - 2):
                c.p(x, y, ch[5] if dy == 1 else wd[4])
            else:
                # Leaded cross mullions
                is_mid_x = dx == w // 2
                is_mid_y = dy == h // 2
                if is_mid_x or is_mid_y:
                    c.p(x, y, dw[2])
                else:
                    # Warm candlelit amber-gold glow gradient
                    if dy < h // 2:
                        c.p(x, y, yl[5] if (dx + dy) % 3 != 0 else yl[4])
                    else:
                        c.p(x, y, og[5] if dx < w // 2 else og[4])


def draw_stern_lantern(c: Canvas, cx: int, cy: int) -> None:
    """Overhanging wrought-iron & gilded brass ship lantern (9x13)."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    # Iron bracket & spire cap
    c.p(cx, cy - 6, dw[0])
    c.hline(cx - 1, cx + 1, cy - 5, ch[5])
    c.hline(cx - 2, cx + 2, cy - 4, ch[6])
    c.hline(cx - 3, cx + 3, cy - 3, dw[1])
    # Glowing faceted glass lantern cage
    for dy in range(-2, 4):
        hw = 3 if dy <= 1 else 2
        for dx in range(-hw, hw + 1):
            if dx in (-hw, hw):
                c.p(cx + dx, cy + dy, dw[0])
            elif dx == 0:
                c.p(cx + dx, cy + dy, yl[5] if dy <= 0 else og[5])
            elif abs(dx) == 1:
                c.p(cx + dx, cy + dy, yl[4] if dy <= 1 else og[4])
            else:
                c.p(cx + dx, cy + dy, ch[5])
    # Brass base & finial
    c.hline(cx - 2, cx + 2, cy + 4, ch[5])
    c.hline(cx - 1, cx + 1, cy + 5, ch[4])
    c.p(cx, cy + 6, dw[1])
    # Subtle wrought-iron bracket arm
    c.p(cx, cy - 7, st[2])


def draw_wooden_stairs_v(c: Canvas, x0: int, y0: int, w: int, h: int, *, ascend: str) -> None:
    """Walkable 3/4 vertical teak companionway stairs (warm teak palette matching deck)."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]

    step_h = 6
    for dy in range(h):
        y = y0 + dy
        local = dy % step_h
        for dx in range(w):
            x = x0 + dx
            if dx in (0, w - 1):
                c.p(x, y, dw[0])
            elif dx in (1, 2, w - 3, w - 2):
                if dy in (0, 1, h - 2, h - 1):
                    c.p(x, y, yl[4] if dx in (1, w - 2) else ch[5])
                else:
                    c.p(x, y, cd[4] if dx in (1, w - 3) else wd[2])
            else:
                if ascend == "south":
                    if local == 0:
                        c.p(x, y, dw[0])
                    elif local == 1:
                        c.p(x, y, ch[6] if (dx + dy) % 5 != 0 else fw[4])
                    elif local in (2, 3):
                        c.p(x, y, fw[3] if (dx * 3 + dy) % 7 != 0 else wd[4])
                    elif local == 4:
                        c.p(x, y, wd[3])
                    else:
                        c.p(x, y, dw[2])
                else:
                    if local == step_h - 1:
                        c.p(x, y, dw[0])
                    elif local == 0:
                        c.p(x, y, ch[6] if (dx + dy) % 5 != 0 else fw[4])
                    elif local in (1, 2, 3):
                        c.p(x, y, fw[3] if (dx * 3 + dy) % 7 != 0 else wd[4])
                    else:
                        c.p(x, y, wd[2])


def draw_helm_v(c: Canvas, cx: int, cy: int) -> None:
    """Brass & mahogany ship's wheel + binnacle compass pedestal (~26x24)."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    gl = R["glass"]

    # Pedestal timber base
    c.rect(cx - 7, cy + 3, cx + 7, cy + 9, dw[0])
    c.rect(cx - 6, cy + 4, cx + 6, cy + 8, wd[3])
    c.hline(cx - 5, cx + 5, cy + 4, cd[5])
    # Binnacle brass compass housing
    c.rect(cx - 3, cy - 8, cx + 3, cy - 3, dw[0])
    c.rect(cx - 2, cy - 7, cx + 2, cy - 4, ch[6])
    c.rect(cx - 1, cy - 6, cx + 1, cy - 5, gl[5])
    c.p(cx, cy - 6, yl[5])
    # Wheel rim & 8 spokes (seen in crisp 3/4 oval!)
    for a in range(36):
        rad = a * math.pi * 2.0 / 36.0
        wx = int(round(cx + math.cos(rad) * 10.0))
        wy = int(round(cy + math.sin(rad) * 6.5))
        c.p(wx, wy, dw[0])
        wx2 = int(round(cx + math.cos(rad) * 8.5))
        wy2 = int(round(cy + math.sin(rad) * 5.2))
        c.p(wx2, wy2, ch[6] if wy2 <= cy else ch[4])
    for sp in range(8):
        rad = sp * math.pi / 4.0
        x1 = int(round(cx + math.cos(rad) * 12.0))
        y1 = int(round(cy + math.sin(rad) * 8.0))
        c.line(cx, cy, x1, y1, ch[5], 1)
        c.p(x1, y1, yl[5])
    # Center brass hub
    c.rect(cx - 2, cy - 1, cx + 2, cy + 1, dw[0])
    c.rect(cx - 1, cy - 1, cx + 1, cy, yl[5])


def draw_pirate_flag(c: Canvas, x0: int, y0: int, direction: int = 1) -> None:
    """Small fluttering black-and-skull crimson-trimmed pirate flag on brass staff."""
    dw = R["darkwood"]
    kr = R["kuro"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    ch = R["cha"]

    # Staff
    c.vline(x0, y0, y0 + 18, dw[0])
    c.vline(x0 + 1, y0 + 1, y0 + 17, ch[5])
    c.p(x0, y0 - 1, yl[5])
    # Pennant cloth fluttering right (+1) or left (-1)
    for dx in range(1, 18):
        wave = int(round(math.sin(dx * 0.45) * 1.3))
        fx = x0 + dx * direction
        for dy in range(0, 9):
            fy = y0 + 1 + dy + wave
            if dy in (0, 8) or dx == 17:
                c.p(fx, fy, rd[3] if dy == 0 else dw[0])
            else:
                c.p(fx, fy, kr[1] if (dx + dy) % 5 != 0 else kr[2])
    # Tiny crisp white skull emblem
    sx = x0 + 8 * direction
    sy = y0 + 5
    c.rect(sx - 1, sy - 1, sx + 1, sy + 1, wh[5])
    c.p(sx - 1, sy, dw[0])
    c.p(sx + 1, sy, dw[0])


# ==============================================================================
# 3. NORTH-FACING GALLEON (^) — Bow UP, Towering Stern Transom at BOTTOM
# ==============================================================================
def build_north_bow() -> Canvas:
    """14x9 (224x144) Symmetric parabolic curved cutwater bow pointing NORTH (^)."""
    c = Canvas(VW, 9 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]

    # Sleek pointed tall-ship ogive curve from y=34 (sharp prow tip) down to y=132 (waist junction)
    y_prow = 34
    y_join = 132

    def outer_half_w(y: int) -> float:
        if y < y_prow:
            return 0.0
        if y >= y_join:
            return float(VCX - 8)  # 104.0 -> x = 8..215 (0px seam with pi-gal-v-rail-w/e!)
        t = (y - y_prow) / float(y_join - y_prow)
        # Razor-sleek galleon pointed ogive bow curve!
        curve = math.sin(t * math.pi * 0.5) ** 1.25
        return 4.0 + (float(VCX - 8) - 4.0) * curve

    # 1) Curling V-shaped foaming white bow-wave wake along outer curved hull
    for y in range(y_prow - 6, 9 * T):
        hw = outer_half_w(max(y_prow, y))
        wave = math.sin(y * 0.25) * 2.0
        spread = 3.0 + max(0.0, (y - y_prow) * 0.08)
        for sgn in (-1, 1):
            base_x = VCX + sgn * (hw + 2.0)
            for k in range(int(spread + 4)):
                px = int(round(base_x + sgn * (k + wave * 0.4)))
                if y < y_prow and abs(px - VCX) > (y_prow - y) * 1.4 + 4:
                    continue
                if k == 0:
                    c.p(px, y, wh[6])
                elif k <= 2:
                    c.p(px, y, wh[5] if (px + y) % 3 != 0 else gl[6])
                elif k <= 4 and (px + y) % 2 == 0:
                    c.p(px, y, tl[4] if (px * 3 + y) % 4 != 0 else gl[5])

    # 2) Curved Parabolic Bow Hull, Gunwales & Raised Forecastle Deck
    for y in range(y_prow, 9 * T):
        hw = outer_half_w(y)
        x_l = int(round(VCX - hw))
        x_r = int(round(VCX + hw)) - 1
        for x in range(x_l, x_r + 1):
            d_edge = min(x - x_l, x_r - x)
            g = vgrain(x, y, 23)
            if y >= y_join:
                # Smoothly match vertical gunwale profile (x_outer=8, caprail 14..23, deck 28..195)
                if d_edge >= 20:
                    c.p(x, y, vdeck_px(x, y))
                continue
            # Parabolic hull rim & beveled caprail (d_edge = 0..19)
            if d_edge == 0:
                c.p(x, y, dw[0])
            elif d_edge <= 2:
                c.p(x, y, wd[1] if d_edge == 1 else wd[2])
            elif d_edge == 3:
                c.p(x, y, rd[2] if y < y_join - 4 else wd[3])
            elif d_edge == 4:
                c.p(x, y, ch[6] if (y % 4 != 0) else yl[4])
            elif d_edge == 5:
                c.p(x, y, dw[1])
            elif d_edge == 6:
                c.p(x, y, dw[0])
            elif d_edge <= 12:
                # Top wooden caprail
                if d_edge == 7:
                    c.p(x, y, cd[6] if g % 4 != 0 else fw[5])
                elif d_edge <= 10:
                    c.p(x, y, cd[5] if g < 11 else fw[4])
                else:
                    c.p(x, y, cd[3])
            elif d_edge == 13:
                c.p(x, y, dw[1])
            elif d_edge <= 16:
                c.p(x, y, wd[3] if d_edge == 14 else wd[2])
            elif d_edge == 17:
                c.p(x, y, dw[1])
            else:
                # Inside raised forecastle deck!
                if y < y_prow + 26:
                    # Forward beakhead wooden grating (cross-hatched oak lattice)
                    if (x % 4 == 0) or (y % 4 == 0):
                        c.p(x, y, wd[3] if (x + y) % 2 == 0 else dw[2])
                    else:
                        c.p(x, y, dw[0])
                else:
                    c.p(x, y, vdeck_px(x, y))

    # Seamless lower waist junction rows (y = y_join .. 143)
    for y in range(y_join, 9 * T):
        draw_v_gunwale_row(c, y, side="w", ornate=False, x_outer=8)
        draw_v_gunwale_row(c, y, side="e", ornate=False, x_outer=8)

    # 3) Raised Forecastle Rear Rail Divider (y = 122..130) + Central Walkable Companionway Stairs!
    for y in range(122, 131):
        for x in range(28, VW - 28):
            if 96 <= x < 128:
                continue  # Central 2-tile stairs gap
            if y in (122, 130):
                c.p(x, y, dw[0])
            elif y == 123:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif y == 124:
                c.p(x, y, fw[4])
            elif y == 125:
                c.p(x, y, ch[5] if x % 6 != 0 else rd[3])
            elif y <= 128:
                c.p(x, y, wd[3] if (x % 6) in (2, 3) else dw[2])
            else:
                c.p(x, y, dw[1])
    # Brass stanchions flanking forecastle stairs
    for sx in (94, 128):
        c.rect(sx - 1, 120, sx + 1, 130, dw[0])
        c.rect(sx, 121, sx, 129, ch[6])
        c.p(sx, 120, yl[5])
    draw_wooden_stairs_v(c, 96, 122, 32, 22, ascend="north")

    # 4) Hanging Forged-Iron Bower Anchors on Port & Starboard Bow Cheeks
    for sgn in (-1, 1):
        ay = 84
        ax = int(round(VCX + sgn * (outer_half_w(ay) + 1)))
        c.vline(ax, ay - 6, ay + 6, st[4])
        c.vline(ax + sgn, ay - 5, ay + 5, st[2])
        c.hline(ax - 3, ax + 3, ay - 4, ch[5])  # wooden anchor stock
        c.hline(ax - 3, ax + 3, ay + 5, st[3])  # anchor fluke bar
        c.p(ax - 3, ay + 4, st[5])
        c.p(ax + 3, ay + 4, st[5])

    # 5) Sculpted Golden Sea-Lion Figurehead (cx=112, y=32..50)
    for y in range(32, 51):
        hw = 4 if y < 44 else 3
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y in (32, 50):
                c.p(VCX + dx, y, dw[0])
            elif dx <= -1:
                c.p(VCX + dx, y, yl[5] if y < 40 else ch[6])
            elif dx == 0:
                c.p(VCX + dx, y, yl[4] if y % 3 != 0 else ch[7])
            else:
                c.p(VCX + dx, y, ch[5] if y < 44 else ch[4])
    # Gilded figurehead crest highlights
    c.p(VCX - 1, 34, wh[6])
    c.p(VCX, 34, yl[5])

    # 6) Long Tapered Central Bowsprit + Angled Spritsail Yardarm + Stays (y=2..66)
    # Taut hemp bobstays & shrouds from bowsprit tip to bow cheeks
    c.line(VCX, 8, VCX - 38, 62, ch[4], 1)
    c.line(VCX, 8, VCX + 38, 62, ch[4], 1)
    c.line(VCX, 24, VCX - 46, 70, ch[3], 1)
    c.line(VCX, 24, VCX + 46, 70, ch[3], 1)

    # Spritsail yardarm & charcoal/crimson triangular jib-spritsail (y=12..34)
    c.hline(VCX - 30, VCX + 30, 22, dw[0])
    c.hline(VCX - 29, VCX + 29, 21, cd[5])
    c.hline(VCX - 29, VCX + 29, 20, dw[0])
    for sy in range(11, 21):
        span = int(6 + (sy - 11) * 2.4)
        for dx in range(-span, span + 1):
            if abs(dx) == span or sy == 11:
                c.p(VCX + dx, sy, rd[3] if sy == 11 else dw[0])
            else:
                shade = kr[3] if dx < -span // 3 else (kr[2] if dx < span // 3 else kr[1])
                c.p(VCX + dx, sy, shade)

    # Coopered cedar bowsprit spar pointing straight UP (y=2..64)
    for y in range(2, 65):
        hw = 1 if y < 16 else (2 if y < 44 else 3)
        is_band = (y % 11) == 0
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y == 2:
                c.p(VCX + dx, y, dw[0])
            elif is_band:
                c.p(VCX + dx, y, st[4] if dx <= 0 else st[2])
            elif dx < 0:
                c.p(VCX + dx, y, cd[6] if dx == -hw + 1 else fw[4])
            elif dx == 0:
                c.p(VCX + dx, y, cd[4])
            else:
                c.p(VCX + dx, y, wd[3])

    return c


def build_north_bulkhead() -> Canvas:
    """14x3 (224x48) Stepped Quarterdeck Bulkhead (waist north -> raised QD south)."""
    c = Canvas(VW, 3 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]

    # Fill deck background
    for y in range(3 * T):
        for x in range(28, VW - 28):
            c.p(x, y, vdeck_px(x, y))
        draw_v_gunwale_row(c, y, side="w", ornate=(y >= 16), x_outer=6 if y >= 16 else 8)
        draw_v_gunwale_row(c, y, side="e", ornate=(y >= 16), x_outer=6 if y >= 16 else 8)

    # Central stepped cabin bulkhead wall (dx=4..9 -> x=64..159, y=4..44)
    for y in range(4, 45):
        for x in range(64, 160):
            g = vgrain(x, y, 31)
            if y in (4, 44) or x in (64, 159):
                c.p(x, y, dw[0])
            elif y == 5:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif y in (6, 7):
                c.p(x, y, fw[4] if g < 11 else cd[4])
            elif y == 8:
                c.p(x, y, dw[1])
            elif y == 9:
                c.p(x, y, ch[6] if x % 3 != 0 else yl[5])
            elif y in (10, 11):
                c.p(x, y, rd[3] if y == 10 else rd[1])
            elif y == 12:
                c.p(x, y, dw[1])
            elif y <= 41:
                # Vertical oak cabin paneling
                if (x - 64) % 8 == 0:
                    c.p(x, y, dw[1])
                elif (x - 64) % 8 == 1:
                    c.p(x, y, cd[4])
                else:
                    c.p(x, y, wd[3] if g < 10 else wd[2])
            else:
                # Base trim molding
                c.p(x, y, wd[4] if y == 42 else dw[1])

    # Twin glowing cabin windows (x=70..88 and x=135..153, y=16..34)
    draw_glowing_window(c, 70, 16, 18, 18)
    draw_glowing_window(c, 136, 16, 18, 18)

    # Central arched Captain's Cabin double door (dx=6..7 -> x=98..125, y=14..43)
    for y in range(14, 44):
        for x in range(98, 126):
            if x in (98, 125) or y == 14:
                c.p(x, y, dw[0])
            elif x in (99, 124) or y == 15:
                c.p(x, y, ch[5])
            elif x in (111, 112):
                c.p(x, y, dw[0] if x == 111 else dw[1])
            elif y in (27, 28):
                c.p(x, y, ch[4])
            else:
                c.p(x, y, cd[3] if (x + y) % 5 != 0 else wd[3])
    # Glowing upper transom panes inside double doors
    draw_glowing_window(c, 101, 17, 9, 9)
    draw_glowing_window(c, 114, 17, 9, 9)
    # Brass ring handles
    c.rect(108, 32, 109, 34, yl[5])
    c.rect(114, 32, 115, 34, yl[5])

    # Twin walkable vertical stairs ascending south onto quarterdeck (dx=2..3 and dx=10..11)
    draw_wooden_stairs_v(c, 32, 2, 32, 44, ascend="south")
    draw_wooden_stairs_v(c, 160, 2, 32, 44, ascend="south")
    return c


def build_north_stern() -> Canvas:
    """14x7 (224x112) Towering 3/4 South-Facing Stern Transom Castle + Rudder + Wake."""
    c = Canvas(VW, 7 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    kr = R["kuro"]
    ms = R["moss"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]

    # 1) Upper walkable quarterdeck (y=0..31) with ornate side rails
    for y in range(32):
        for x in range(28, VW - 28):
            c.p(x, y, vdeck_px(x, y))
        draw_v_gunwale_row(c, y, side="w", ornate=True, x_outer=6)
        draw_v_gunwale_row(c, y, side="e", ornate=True, x_outer=6)

    # Central brass ship's wheel & binnacle compass on quarterdeck (y=6..26)
    draw_helm_v(c, VCX, 16)

    # 2) Curved Upper Rear Taffrail Balustrade (y=28..43)
    for x in range(6, VW - 6):
        dx_norm = abs(x - VCX) / float(VCX - 6)
        arch = int(round((1.0 - dx_norm * dx_norm) * 5.0))  # gentle graceful crown curve!
        yt = 33 - arch
        for dy in range(13):
            y = yt + dy
            if dy == 0:
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif dy == 2:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, ch[6] if x % 3 != 0 else yl[5])
            elif dy in (5, 6):
                c.p(x, y, rd[3] if dy == 5 else rd[1])
            elif dy == 7:
                c.p(x, y, dw[1])
            else:
                # Turned balusters
                if (x % 8) in (2, 3, 4):
                    c.p(x, y, fw[4] if (x % 8) == 2 else (cd[3] if (x % 8) == 3 else wd[2]))
                else:
                    c.p(x, y, dw[2] if dy % 2 == 0 else wd[2])

    # 3) Towering 3/4 South-Facing Exterior Stern Transom Wall (y=41..93)
    for y in range(41, 94):
        # Taper gently inward toward the waterline (classic baroque galleon tumblehome!)
        t = (y - 41) / 52.0
        inset = int(round(6 + t * 18))
        x_l = inset
        x_r = VW - 1 - inset
        for x in range(x_l, x_r + 1):
            g = vgrain(x, y, 47)
            if x in (x_l, x_r) or y == 93:
                c.p(x, y, dw[0])
            elif x in (x_l + 1, x_r - 1):
                c.p(x, y, ch[5] if y < 74 else wd[2])
            elif y <= 46:
                # Upper crimson & gilded frieze band
                if y == 41:
                    c.p(x, y, dw[0])
                elif y == 42:
                    c.p(x, y, yl[4] if x % 4 != 0 else ch[6])
                elif y in (43, 44):
                    c.p(x, y, rd[3] if y == 43 else rd[1])
                elif y == 45:
                    c.p(x, y, ch[5])
                else:
                    c.p(x, y, dw[1])
            elif y <= 67:
                # Captain's Gallery mahogany window surround
                c.p(x, y, wd[3] if (x % 6) != 0 else dw[1])
            elif y <= 71:
                # Gilded lower gallery sill & scrollwork
                c.p(x, y, ch[6] if y == 68 else (yl[4] if y == 69 and (x % 3 != 0) else (rd[2] if y == 70 else dw[1])))
            elif y <= 85:
                # Lower dark-oak lapstrake gundeck stern planking
                if y % 4 == 0:
                    c.p(x, y, dw[1])
                elif y % 4 == 1:
                    c.p(x, y, wd[3] if g < 10 else wd[2])
                else:
                    c.p(x, y, wd[2] if g < 11 else dw[3])
            else:
                # Verdigris copper/moss waterline sheathing
                c.p(x, y, ms[2] if (x + y) % 3 != 0 else ms[1])

    # 5 Glowing Candlelit Leaded Captain's Gallery Windows across Stern Transom!
    win_xs = (34, 62, 90, 118, 146)
    for wx in win_xs:
        w = 22 if wx == 90 else 20
        draw_glowing_window(c, wx + (1 if wx == 90 else 4), 48, w, 18)

    # Stern-chaser gunports on lower transom
    for gx in (54, 152):
        c.rect(gx, 74, gx + 12, 83, dw[0])
        c.rect(gx + 1, 75, gx + 11, 82, kr[0])
        c.hline(gx + 1, gx + 11, 75, rd[2])
        c.rect(gx + 4, 77, gx + 8, 81, st[3])
        c.p(gx + 5, 78, st[5])

    # Carved golden stern crest emblem at center lower transom
    c.rect(VCX - 7, 73, VCX + 7, 83, dw[0])
    c.rect(VCX - 6, 74, VCX + 6, 82, rd[2])
    c.rect(VCX - 4, 75, VCX + 4, 81, ch[6])
    c.rect(VCX - 2, 76, VCX + 2, 80, yl[5])

    # Central bronze-strapped Rudder descending into wake (y=86..104)
    for y in range(86, 105):
        for dx in range(-4, 5):
            if abs(dx) == 4 or y == 104:
                c.p(VCX + dx, y, dw[0])
            elif y in (90, 96, 101):
                c.p(VCX + dx, y, ch[5] if dx <= 0 else ch[4])
            else:
                c.p(VCX + dx, y, wd[3] if dx <= 0 else wd[1])

    # Foaming white V-plume Ocean Wake churning behind Stern Transom (y=91..111)
    for x in range(20, VW - 20):
        wave = math.sin(x * 0.22) * 2.0 + math.cos(x * 0.45)
        y0 = 92 + int(round(wave * 0.7))
        plume = 9 if abs(x - VCX) < 36 else 5
        for dy in range(plume):
            y = y0 + dy
            if y >= 7 * T:
                break
            if dy <= 1:
                c.p(x, y, wh[6])
            elif dy <= 3:
                c.p(x, y, wh[5] if (x + y) % 2 == 0 else gl[6])
            elif (x + y * 2) % 3 != 0:
                c.p(x, y, tl[4] if dy < plume - 2 else gl[5])

    # 3 Overhanging Wrought-Iron & Gold Stern Lanterns + Pirate Flag!
    draw_stern_lantern(c, 36, 40)
    draw_stern_lantern(c, VCX, 37)
    draw_stern_lantern(c, VW - 37, 40)
    draw_pirate_flag(c, 22, 16, direction=1)
    return c


# ==============================================================================
# 4. SOUTH-FACING GALLEON (v) — Stern Castle at TOP, Parabolic Bow at BOTTOM
# ==============================================================================
def build_south_stern() -> Canvas:
    """14x6 (224x96) Curved North Stern Castle Taffrail + Lanterns + Raised Quarterdeck."""
    c = Canvas(VW, 6 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]

    # Subtle trailing white wake behind north transom (y=0..18)
    for x in range(18, VW - 18):
        wave = math.sin(x * 0.2) * 2.0
        y_top = int(round(5 + wave + abs(x - VCX) * 0.08))
        for y in range(max(0, y_top), min(24, y_top + 7)):
            if y - y_top <= 1:
                c.p(x, y, wh[5] if (x + y) % 2 == 0 else gl[6])
            elif (x + y) % 2 == 0:
                c.p(x, y, tl[4])

    # Curved stern outer taffrail sweeping across top (y=12..34)
    for x in range(6, VW - 6):
        dx_norm = abs(x - VCX) / float(VCX - 6)
        arch = int(round((1.0 - dx_norm * dx_norm) * 8.0))
        y_top = 20 - arch
        for y in range(y_top, 36):
            dy = y - y_top
            if dy == 0:
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif dy == 2:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, ch[6] if x % 3 != 0 else yl[5])
            elif dy in (5, 6):
                c.p(x, y, rd[3] if dy == 5 else rd[1])
            elif dy == 7:
                c.p(x, y, dw[1])
            elif dy <= 13:
                if (x % 8) in (2, 3, 4):
                    c.p(x, y, fw[4] if (x % 8) == 2 else (cd[3] if (x % 8) == 3 else wd[2]))
                else:
                    c.p(x, y, dw[2])
            else:
                c.p(x, y, vdeck_px(x, y))

    # Walkable quarterdeck planks + ornate side rails (y=28..95)
    for y in range(28, 6 * T):
        for x in range(28, VW - 28):
            if y >= 35:
                c.p(x, y, vdeck_px(x, y))
        draw_v_gunwale_row(c, y, side="w", ornate=True, x_outer=6)
        draw_v_gunwale_row(c, y, side="e", ornate=True, x_outer=6)

    # Central brass ship's wheel facing south + 3 stern lanterns + pirate flag
    draw_helm_v(c, VCX, 60)
    draw_stern_lantern(c, 36, 15)
    draw_stern_lantern(c, VCX, 10)
    draw_stern_lantern(c, VW - 37, 15)
    draw_pirate_flag(c, 16, 4, direction=1)
    return c


def build_south_bulkhead() -> Canvas:
    """14x3 (224x48) 3/4 South-Facing Quarterdeck Bulkhead + Glowing Door + Twin Stairs."""
    c = Canvas(VW, 3 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]

    for y in range(3 * T):
        for x in range(28, VW - 28):
            c.p(x, y, vdeck_px(x, y))
        draw_v_gunwale_row(c, y, side="w", ornate=(y < 24), x_outer=6 if y < 24 else 8)
        draw_v_gunwale_row(c, y, side="e", ornate=(y < 24), x_outer=6 if y < 24 else 8)

    # Full 3/4 south-facing Captain's Cabin front facade (x=64..159, y=2..45)
    for y in range(2, 46):
        for x in range(64, 160):
            g = vgrain(x, y, 53)
            if y in (2, 45) or x in (64, 159):
                c.p(x, y, dw[0])
            elif y == 3:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif y in (4, 5):
                c.p(x, y, fw[5] if g < 11 else cd[5])
            elif y == 6:
                c.p(x, y, dw[1])
            elif y == 7:
                c.p(x, y, ch[6] if x % 3 != 0 else yl[5])
            elif y in (8, 9):
                c.p(x, y, rd[3] if y == 8 else rd[1])
            elif y == 10:
                c.p(x, y, dw[1])
            elif y <= 42:
                if (x - 64) % 8 == 0:
                    c.p(x, y, dw[1])
                elif (x - 64) % 8 == 1:
                    c.p(x, y, cd[4])
                else:
                    c.p(x, y, wd[3] if g < 10 else wd[2])
            else:
                c.p(x, y, wd[4] if y == 43 else dw[1])

    # Twin glowing cabin windows & central arched double door facing south!
    draw_glowing_window(c, 70, 15, 18, 18)
    draw_glowing_window(c, 136, 15, 18, 18)
    for y in range(13, 44):
        for x in range(98, 126):
            if x in (98, 125) or y == 13:
                c.p(x, y, dw[0])
            elif x in (99, 124) or y == 14:
                c.p(x, y, ch[5])
            elif x in (111, 112):
                c.p(x, y, dw[0] if x == 111 else dw[1])
            elif y in (27, 28):
                c.p(x, y, ch[4])
            else:
                c.p(x, y, cd[3] if (x + y) % 5 != 0 else wd[3])
    draw_glowing_window(c, 101, 16, 9, 9)
    draw_glowing_window(c, 114, 16, 9, 9)
    c.rect(108, 32, 109, 34, yl[5])
    c.rect(114, 32, 115, 34, yl[5])

    # Twin walkable stairs descending south onto main waist (dx=2..3 and dx=10..11)
    draw_wooden_stairs_v(c, 32, 2, 32, 44, ascend="north")
    draw_wooden_stairs_v(c, 160, 2, 32, 44, ascend="north")
    return c


def build_south_bow() -> Canvas:
    """14x9 (224x144) Symmetric parabolic 3/4 cutwater bow pointing SOUTH (v)."""
    c = Canvas(VW, 9 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    ms = R["moss"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]

    y_join = 12
    y_prow = 92   # sharp pointed prow deck tip
    y_hull_bot = 116  # 3/4 visible darkwood cutwater underbelly below prow!

    def deck_half_w(y: int) -> float:
        if y <= y_join:
            return float(VCX - 8)
        if y >= y_prow:
            return 4.0
        t = (y - y_join) / float(y_prow - y_join)
        curve = math.cos(t * math.pi * 0.5) ** 1.25
        return 4.0 + (float(VCX - 8) - 4.0) * curve

    # 1) Foaming V-shaped white bow wave spray wrapping around the lower 3/4 hull
    for y in range(y_join, y_hull_bot + 16):
        hw = deck_half_w(min(y_prow, max(y_join, y - 24)))
        if y > y_hull_bot:
            hw = max(2.0, 22.0 - (y - y_hull_bot) * 1.4)
        wave = math.sin(y * 0.25) * 1.8
        for sgn in (-1, 1):
            bx = VCX + sgn * (hw + 1.0)
            for k in range(6):
                px = int(round(bx + sgn * (k + wave * 0.5)))
                if k <= 1:
                    c.p(px, y, wh[6])
                elif k <= 3:
                    c.p(px, y, wh[5] if (px + y) % 2 == 0 else gl[6])
                elif (px + y) % 2 == 0:
                    c.p(px, y, tl[4])

    # 2) 3/4 Front-Above Darkwood Cutwater Exterior Hull Underbelly (below curved gunwale!)
    for y in range(y_join + 10, y_hull_bot + 1):
        # Hull drops ~26px below the deck rim in 3/4 perspective
        y_rim_equiv = max(y_join, y - 26)
        hw_top = deck_half_w(y_rim_equiv)
        # Slight inward tumblehome toward keel
        hw = max(3.0, hw_top - (y - y_rim_equiv) * 0.16)
        x_l = int(round(VCX - hw))
        x_r = int(round(VCX + hw)) - 1
        for x in range(x_l, x_r + 1):
            # Only draw where below the deck curve
            y_curve_here = y_prow
            g = vgrain(x, y, 61)
            dist_bot = y_hull_bot - y
            if x in (x_l, x_r) or y == y_hull_bot:
                c.p(x, y, dw[0])
            elif dist_bot <= 5:
                c.p(x, y, ms[2] if (x + y) % 3 != 0 else ms[1])
            elif dist_bot <= 14:
                c.p(x, y, dw[2] if y % 4 == 0 else (wd[2] if g < 11 else wd[1]))
            elif dist_bot <= 17:
                c.p(x, y, ch[6] if dist_bot == 16 and x % 3 != 0 else rd[2])
            else:
                c.p(x, y, wd[3] if y % 4 != 0 else dw[1])

    # 3) Parabolic Curved Forecastle Deck & Gunwales (y=0..y_prow)
    for y in range(0, y_prow + 1):
        hw = deck_half_w(y)
        x_l = int(round(VCX - hw))
        x_r = int(round(VCX + hw)) - 1
        for x in range(x_l, x_r + 1):
            d_edge = min(x - x_l, x_r - x)
            g = vgrain(x, y, 67)
            if y < y_join:
                if d_edge >= 20:
                    c.p(x, y, vdeck_px(x, y))
                continue
            if d_edge == 0:
                c.p(x, y, dw[0])
            elif d_edge <= 2:
                c.p(x, y, wd[1] if d_edge == 1 else wd[2])
            elif d_edge == 3:
                c.p(x, y, rd[2])
            elif d_edge == 4:
                c.p(x, y, ch[6] if y % 4 != 0 else yl[4])
            elif d_edge == 5:
                c.p(x, y, dw[1])
            elif d_edge == 6:
                c.p(x, y, dw[0])
            elif d_edge <= 12:
                if d_edge == 7:
                    c.p(x, y, cd[6] if g % 4 != 0 else fw[5])
                elif d_edge <= 10:
                    c.p(x, y, cd[5] if g < 11 else fw[4])
                else:
                    c.p(x, y, cd[3])
            elif d_edge == 13:
                c.p(x, y, dw[1])
            elif d_edge <= 16:
                c.p(x, y, wd[3] if d_edge == 14 else wd[2])
            elif d_edge == 17:
                c.p(x, y, dw[1])
            else:
                if y > y_prow - 22:
                    if (x % 4 == 0) or (y % 4 == 0):
                        c.p(x, y, wd[3] if (x + y) % 2 == 0 else dw[2])
                    else:
                        c.p(x, y, dw[0])
                else:
                    c.p(x, y, vdeck_px(x, y))

    # Seamless upper waist junction rows (y=0..y_join)
    for y in range(0, y_join):
        draw_v_gunwale_row(c, y, side="w", ornate=False, x_outer=8)
        draw_v_gunwale_row(c, y, side="e", ornate=False, x_outer=8)

    # Forecastle divider rail & walkable central companionway stairs (y=4..18)
    for y in range(8, 17):
        for x in range(28, VW - 28):
            if 96 <= x < 128:
                continue
            if y in (8, 16):
                c.p(x, y, dw[0])
            elif y == 9:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif y == 10:
                c.p(x, y, fw[4])
            elif y == 11:
                c.p(x, y, ch[5] if x % 6 != 0 else rd[3])
            else:
                c.p(x, y, wd[3] if (x % 6) in (2, 3) else dw[2])
    draw_wooden_stairs_v(c, 96, 0, 32, 20, ascend="south")

    # Hanging Forged-Iron Anchors on lower bow hull cheeks
    for sgn in (-1, 1):
        ay = 72
        ax = int(round(VCX + sgn * (deck_half_w(56) - 2)))
        c.vline(ax, ay - 6, ay + 6, st[4])
        c.vline(ax + sgn, ay - 5, ay + 5, st[2])
        c.hline(ax - 3, ax + 3, ay - 4, ch[5])
        c.hline(ax - 3, ax + 3, ay + 5, st[3])
        c.p(ax - 3, ay + 4, st[5])
        c.p(ax + 3, ay + 4, st[5])

    # Sculpted Golden Sea-Lion Figurehead thrusting SOUTH (y=84..102)
    for y in range(84, 103):
        hw = 3 if y < 90 else 4
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y in (84, 102):
                c.p(VCX + dx, y, dw[0])
            elif dx <= -1:
                c.p(VCX + dx, y, yl[5] if y > 92 else ch[6])
            elif dx == 0:
                c.p(VCX + dx, y, yl[4] if y % 3 != 0 else ch[7])
            else:
                c.p(VCX + dx, y, ch[5] if y > 90 else ch[4])

    # Long Downward Bowsprit + Cross Spritsail Yardarm + Stays (y=76..141)
    c.line(VCX, 134, VCX - 36, 82, ch[4], 1)
    c.line(VCX, 134, VCX + 36, 82, ch[4], 1)
    c.line(VCX, 118, VCX - 46, 74, ch[3], 1)
    c.line(VCX, 118, VCX + 46, 74, ch[3], 1)

    c.hline(VCX - 30, VCX + 30, 120, dw[0])
    c.hline(VCX - 29, VCX + 29, 121, cd[5])
    c.hline(VCX - 29, VCX + 29, 122, dw[0])
    for sy in range(123, 133):
        span = int(28 - (sy - 123) * 2.4)
        for dx in range(-span, span + 1):
            if abs(dx) == span or sy == 132:
                c.p(VCX + dx, sy, rd[3] if sy == 132 else dw[0])
            else:
                shade = kr[3] if dx < -span // 3 else (kr[2] if dx < span // 3 else kr[1])
                c.p(VCX + dx, sy, shade)

    for y in range(74, 142):
        hw = 3 if y < 96 else (2 if y < 126 else 1)
        is_band = (y % 11) == 0
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y == 141:
                c.p(VCX + dx, y, dw[0])
            elif is_band:
                c.p(VCX + dx, y, st[4] if dx <= 0 else st[2])
            elif dx < 0:
                c.p(VCX + dx, y, cd[6] if dx == -hw + 1 else fw[4])
            elif dx == 0:
                c.p(VCX + dx, y, cd[4])
            else:
                c.p(VCX + dx, y, wd[3])

    return c


# ==============================================================================
# 5. Horizontal Square-Rigged Battle Masts for North (^) and South (v) Ships
# ==============================================================================
def build_vertical_ship_mast(facing: str, *, fore: bool = False) -> Canvas:
    """Horizontal square-rigged Jolly Roger mast for North (^) or South (v) galleons.

    Mainmast: 8x6 (128x96) | Foremast: 8x5 (128x80) — fits cleanly at x0+3..x0+10
    between BOTH port & starboard rails AND broadside cannon carriages!
    Only the bottom center 2x1 mast-step cells are solid; the wide sail canopy floats
    overhead (`passable`) so the player walks freely under the billowing battle sail!
    """
    w_tiles = 8
    h_tiles = 5 if fore else 6
    W, H = w_tiles * T, h_tiles * T
    cx = W // 2
    c = Canvas(W, H)

    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]

    # 1) Port & Starboard taut hemp shrouds angling down from crow's nest
    yard_y = 26 if not fore else 22
    base_y = H - 8
    shroud_span = (W // 2 - 4) if not fore else (W // 2 - 12)
    for sgn in (-1, 1):
        for k in range(3):
            c.line(cx + sgn * 5, 14, cx + sgn * (shroud_span - k * 6), base_y - 4, ch[4], 1)
        for ry in range(28, base_y - 10, 7):
            frac = (ry - 14) / float(base_y - 18)
            x_out = int(round(cx + sgn * (5 + (shroud_span - 5) * frac)))
            x_in = int(round(cx + sgn * (5 + (shroud_span - 17) * frac)))
            c.hline(min(x_in, x_out), max(x_in, x_out), ry, ch[3])

    # 2) Coopered Cedar Mast Trunk + Base Fife Rail Collar
    half_m = 4 if not fore else 3
    SAIL.draw_mast_trunk(c, cx, 8, base_y, half_m)
    c.ellipse(cx, base_y + 1, 11.0 if not fore else 9.0, 5.2, dw[0])
    c.ellipse(cx, base_y, 9.5 if not fore else 7.5, 4.0, cd[5])
    c.ellipse(cx, base_y - 1, 6.0 if not fore else 4.5, 2.4, wd[3])

    # 3) Horizontal Square-Rigged Yardarm
    y_half = (W // 2 - 3) if not fore else (W // 2 - 12)
    for y in range(yard_y - 2, yard_y + 3):
        for x in range(cx - y_half, cx + y_half + 1):
            taper = 1 if abs(x - cx) > y_half - 14 else 2
            if abs(y - yard_y) > taper:
                continue
            if abs(y - yard_y) == taper or abs(x - cx) == y_half:
                c.p(x, y, dw[0])
            elif y < yard_y:
                c.p(x, y, cd[6] if (x % 9 != 0) else st[4])
            elif y == yard_y:
                c.p(x, y, fw[4])
            else:
                c.p(x, y, wd[3])

    # 4) Billowing Charcoal & Crimson-Trimmed Square Battle Sail (column-by-column -> ZERO scanline gaps!)
    sail_w = y_half - 2
    sail_h = 36 if not fore else 28
    # North-facing: wind inflates sail UPWARD into a proud wind-filled crescent;
    # South-facing: wind inflates sail DOWNWARD toward the camera!
    for dx in range(-sail_w, sail_w + 1):
        nx = dx / float(max(1, sail_w))
        bell = 1.0 - nx * nx  # 1 at center, 0 at yardarm clews
        if facing == "north":
            y_top = int(round(yard_y - 2 - bell * 10.0))
            y_bot = int(round(yard_y + sail_h - 4 - bell * 8.0))
        else:
            y_top = int(round(yard_y + 1 + bell * 3.0))
            y_bot = int(round(yard_y + sail_h - 2 + bell * 11.0))
        y_top = max(15, y_top)
        y_bot = min(H - 13, y_bot)
        x = cx + dx
        h_col = max(1, y_bot - y_top)
        for sy in range(y_top, y_bot + 1):
            frac_y = (sy - y_top) / float(h_col)
            is_edge = abs(dx) >= sail_w - 1 or sy in (y_top, y_bot)
            is_trim = abs(dx) == sail_w - 2 or sy in (y_top + 1, y_bot - 1)
            if is_edge:
                c.p(x, sy, dw[0])
            elif is_trim:
                c.p(x, sy, rd[4] if sy == y_top + 1 else rd[2])
            else:
                seam = (abs(dx) % 16) == 0
                # Lush 3/4 wind-swollen canvas light curve across the sail belly
                light = 0.85 * bell + 0.35 * (1.0 - abs(frac_y - (0.32 if facing == "north" else 0.48)) * 1.6) - nx * 0.14
                if seam:
                    c.p(x, sy, kr[1])
                elif light > 0.85:
                    c.p(x, sy, kr[4])
                elif light > 0.56:
                    c.p(x, sy, kr[3])
                elif light > 0.28:
                    c.p(x, sy, kr[2])
                else:
                    c.p(x, sy, kr[1])

    # Bold Pirate Jolly Roger Emblem centered on the billowing sail!
    ey = (yard_y + sail_h // 2 - 9) if facing == "north" else (yard_y + sail_h // 2 + 6)
    if not fore:
        # Crossed white cutlasses behind skull
        c.line(cx - 15, ey + 9, cx + 15, ey - 9, wh[4], 2)
        c.line(cx - 15, ey - 9, cx + 15, ey + 9, wh[4], 2)
        # Crisp pixel-art skull
        c.ellipse(cx, ey - 2, 8.0, 6.5, dw[0])
        c.ellipse(cx, ey - 2, 6.5, 5.2, wh[6])
        c.rect(cx - 4, ey + 3, cx + 4, ey + 7, wh[5])
        c.hline(cx - 4, cx + 4, ey + 8, dw[0])
        # Eye sockets & nose & crimson bandana!
        c.rect(cx - 4, ey - 2, cx - 2, ey, dw[0])
        c.rect(cx + 2, ey - 2, cx + 4, ey, dw[0])
        c.p(cx, ey + 1, dw[0])
        c.hline(cx - 6, cx + 6, ey - 6, rd[4])
        c.hline(cx - 5, cx + 5, ey - 5, rd[3])
        for tx in (-2, 0, 2):
            c.vline(cx + tx, ey + 4, ey + 7, dw[0])
    else:
        # Foremast crossed sabers emblem
        c.line(cx - 11, ey + 6, cx + 11, ey - 6, wh[5], 2)
        c.line(cx - 11, ey - 6, cx + 11, ey + 6, wh[5], 2)
        c.rect(cx - 2, ey - 2, cx + 2, ey + 2, rd[3])
        c.p(cx, ey, yl[5])

    # 5) Ribbed Oak Crow's Nest + Streaming Crimson Pennant at Masthead
    cn_y = 14 if not fore else 12
    c.ellipse(cx, cn_y, 10.0 if not fore else 8.0, 4.0, dw[0])
    c.ellipse(cx, cn_y - 1, 8.5 if not fore else 6.5, 3.0, cd[5])
    c.ellipse(cx, cn_y - 1, 6.0 if not fore else 4.5, 1.8, dw[2])
    # Streaming crimson masthead pennant
    for dx in range(1, 22):
        wy = 4 + int(round(math.sin(dx * 0.4) * 1.4))
        ph = max(1, 4 - dx // 6)
        for dy in range(ph):
            c.p(cx + dx, wy + dy, rd[4] if dy == 0 else rd[2])
    c.p(cx, 3, yl[5])
    return c


# ==============================================================================
# 6. Assemble 4-Direction Visual Contact Preview Sheet (`east / west / north / south`)
# ==============================================================================
def render_4dir_preview(parts: dict[str, Image.Image]) -> Path:
    sea = (19, 64, 96, 255)
    W_CELL, H_CELL = 40 * T, 30 * T
    sheet = Image.new("RGBA", (W_CELL * 2 + 24, H_CELL * 2 + 24), (14, 20, 30, 255))

    def paste_part(canvas: Image.Image, im: Image.Image, tx: int, ty: int) -> None:
        canvas.alpha_composite(im, (tx * T, ty * T))

    def fill_deck(canvas: Image.Image, x0: int, y0: int, w: int, h: int, vertical: bool) -> None:
        tile = Image.fromarray(VDECK_ARR if vertical else HULL.DECK_ARR, "RGBA")
        for ty in range(y0, y0 + h):
            for tx in range(x0, x0 + w):
                sx = ((tx - x0) % 4) * T
                sy = ((ty - y0) % 4) * T
                canvas.paste(tile.crop((sx, sy, sx + T, sy + T)), (tx * T, ty * T))

    # --- Panel 1 (Top-Left): EAST (->) ---
    p_east = Image.new("RGBA", (W_CELL, H_CELL), sea)
    x0, y0 = 4, 7
    fill_deck(p_east, x0 + 4, y0 + 3, 4, 8, False)
    fill_deck(p_east, x0 + 8, y0 + 4, 14, 9, False)
    for fn, tx, ty in [
        ("pi-gal-stern-nw.png", x0, y0 + 1), ("pi-gal-stern-mid.png", x0, y0 + 5), ("pi-gal-stern-sw.png", x0, y0 + 10),
        ("pi-gal-qd-rail-n.png", x0 + 4, y0 + 1), ("pi-gal-qd-hull-s.png", x0 + 4, y0 + 10),
        ("pi-gal-qd-rail-n.png", x0 + 6, y0 + 1), ("pi-gal-qd-hull-s.png", x0 + 6, y0 + 10),
        ("pi-gal-bow-north.png", x0 + 22, y0 + 2), ("pi-gal-bow-prow.png", x0 + 22, y0 + 6), ("pi-gal-bow-south.png", x0 + 22, y0 + 10),
    ]:
        paste_part(p_east, Image.open(EAST_HULL_DIR / fn).convert("RGBA"), tx, ty)
    for fn, tx, ty in [
        ("pi-qd-bulk-n.png", x0 + 8, y0 + 1), ("pi-qd-bulk-stairs.png", x0 + 8, y0 + 4),
        ("pi-qd-bulk-door.png", x0 + 8, y0 + 6), ("pi-qd-bulk-stairs-s.png", x0 + 8, y0 + 9), ("pi-qd-bulk-s.png", x0 + 8, y0 + 11),
        ("pi-qd-helm-east.png", x0 + 6, y0 + 5),
    ]:
        paste_part(p_east, Image.open(EAST_QD_DIR / fn).convert("RGBA"), tx, ty)
    bn = Image.open(HULL.REF_DIR / "pi-ship-bulwark-n.png").convert("RGBA")
    hs = Image.open(HULL.REF_DIR / "pi-ship-hull-s.png").convert("RGBA")
    hc = Image.open(EAST_SAIL_DIR / "pi-gal-hull-cannon-s.png").convert("RGBA")
    for dx in range(0, 12, 2):
        if dx not in (2, 4, 6):
            paste_part(p_east, bn, x0 + 10 + dx, y0 + 3)
        paste_part(p_east, hc if dx in (2, 8) else hs, x0 + 10 + dx, y0 + (11 if dx in (2, 8) else 12))
    paste_part(p_east, Image.open(EAST_SAIL_DIR / "pi-gal-mast-east.png").convert("RGBA"), x0 + 12, y0)
    sheet.paste(p_east, (8, 8))

    # --- Panel 2 (Top-Right): WEST (<-) ---
    p_west = Image.new("RGBA", (W_CELL, H_CELL), sea)
    x0, y0 = 4, 7
    fill_deck(p_west, x0 + 10, y0 + 4, 14, 9, False)
    fill_deck(p_west, x0 + 24, y0 + 3, 4, 8, False)
    paste_part(p_west, parts["pi-gal-w-bow-north"], x0, y0 + 2)
    paste_part(p_west, parts["pi-gal-w-bow-prow"], x0, y0 + 6)
    paste_part(p_west, parts["pi-gal-w-bow-south"], x0 + 2, y0 + 10)
    for dx in range(0, 12, 2):
        if dx not in (4, 6, 8):
            paste_part(p_west, bn, x0 + 10 + dx, y0 + 3)
        paste_part(p_west, hc if dx in (2, 8) else hs, x0 + 10 + dx, y0 + (11 if dx in (2, 8) else 12))
    paste_part(p_west, parts["pi-qd-w-bulk-n"], x0 + 22, y0 + 1)
    paste_part(p_west, parts["pi-qd-w-bulk-stairs"], x0 + 22, y0 + 4)
    paste_part(p_west, parts["pi-qd-w-bulk-door"], x0 + 22, y0 + 6)
    paste_part(p_west, parts["pi-qd-w-bulk-stairs-s"], x0 + 22, y0 + 9)
    paste_part(p_west, parts["pi-qd-w-bulk-s"], x0 + 22, y0 + 11)
    for dx in (0, 2):
        paste_part(p_west, Image.open(EAST_HULL_DIR / "pi-gal-qd-rail-n.png").convert("RGBA"), x0 + 24 + dx, y0 + 1)
        paste_part(p_west, Image.open(EAST_HULL_DIR / "pi-gal-qd-hull-s.png").convert("RGBA"), x0 + 24 + dx, y0 + 10)
    paste_part(p_west, parts["pi-gal-w-stern-ne"], x0 + 28, y0 + 1)
    paste_part(p_west, parts["pi-gal-w-stern-mid"], x0 + 28, y0 + 5)
    paste_part(p_west, parts["pi-gal-w-stern-se"], x0 + 28, y0 + 10)
    paste_part(p_west, parts["pi-qd-w-helm"], x0 + 24, y0 + 5)
    paste_part(p_west, parts["pi-gal-w-mast"], x0 + 14, y0)
    sheet.paste(p_west, (W_CELL + 16, 8))

    # --- Panel 3 (Bottom-Left): NORTH (^) ---
    p_north = Image.new("RGBA", (W_CELL, H_CELL), sea)
    vx0, vy0 = 13, 1
    fill_deck(p_north, vx0 + 2, vy0 + 9, 10, 14, True)
    paste_part(p_north, parts["pi-gal-n-bow"], vx0, vy0)
    for dy in range(0, 8, 2):
        if dy == 4:
            paste_part(p_north, parts["pi-gal-v-cannon-w"], vx0, vy0 + 9 + dy)
            paste_part(p_north, parts["pi-gal-v-cannon-e"], vx0 + 11, vy0 + 9 + dy)
        else:
            paste_part(p_north, parts["pi-gal-v-rail-w"], vx0, vy0 + 9 + dy)
            paste_part(p_north, parts["pi-gal-v-rail-e"], vx0 + 12, vy0 + 9 + dy)
    paste_part(p_north, parts["pi-gal-n-bulk"], vx0, vy0 + 17)
    paste_part(p_north, parts["pi-gal-v-qd-w"], vx0, vy0 + 20)
    paste_part(p_north, parts["pi-gal-v-qd-e"], vx0 + 12, vy0 + 20)
    paste_part(p_north, parts["pi-gal-n-stern"], vx0, vy0 + 22)
    paste_part(p_north, parts["pi-gal-n-mast"], vx0 + 3, vy0 + 10)
    sheet.paste(p_north, (8, H_CELL + 16))

    # --- Panel 4 (Bottom-Right): SOUTH (v) ---
    p_south = Image.new("RGBA", (W_CELL, H_CELL), sea)
    vx0, vy0 = 13, 1
    fill_deck(p_south, vx0 + 2, vy0 + 6, 10, 14, True)
    paste_part(p_south, parts["pi-gal-s-stern"], vx0, vy0)
    paste_part(p_south, parts["pi-gal-v-qd-w"], vx0, vy0 + 6)
    paste_part(p_south, parts["pi-gal-v-qd-e"], vx0 + 12, vy0 + 6)
    paste_part(p_south, parts["pi-gal-s-bulk"], vx0, vy0 + 8)
    for dy in range(0, 8, 2):
        if dy == 4:
            paste_part(p_south, parts["pi-gal-v-cannon-w"], vx0, vy0 + 11 + dy)
            paste_part(p_south, parts["pi-gal-v-cannon-e"], vx0 + 11, vy0 + 11 + dy)
        else:
            paste_part(p_south, parts["pi-gal-v-rail-w"], vx0, vy0 + 11 + dy)
            paste_part(p_south, parts["pi-gal-v-rail-e"], vx0 + 12, vy0 + 11 + dy)
    paste_part(p_south, parts["pi-gal-s-bow"], vx0, vy0 + 19)
    paste_part(p_south, parts["pi-gal-s-mast"], vx0 + 3, vy0 + 12)
    sheet.paste(p_south, (W_CELL + 16, H_CELL + 16))

    out_path = OUT_ROOT / "sheet_4dirs_preview.png"
    sheet.save(out_path)
    return out_path


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    generated: dict[str, Image.Image] = {}
    for pid, im in build_west_mirrors():
        generated[pid] = im

    vertical_builders: list[tuple[str, Canvas]] = [
        ("pi-gal-v-deck-planks", build_v_deck_planks()),
        ("pi-gal-v-rail-w", build_v_rail("w", ornate=False)),
        ("pi-gal-v-rail-e", build_v_rail("e", ornate=False)),
        ("pi-gal-v-qd-w", build_v_rail("w", ornate=True)),
        ("pi-gal-v-qd-e", build_v_rail("e", ornate=True)),
        ("pi-gal-v-cannon-w", build_v_cannon("w")),
        ("pi-gal-v-cannon-e", build_v_cannon("e")),
        ("pi-gal-n-bow", build_north_bow()),
        ("pi-gal-n-bulk", build_north_bulkhead()),
        ("pi-gal-n-stern", build_north_stern()),
        ("pi-gal-n-mast", build_vertical_ship_mast("north", fore=False)),
        ("pi-gal-n-foremast", build_vertical_ship_mast("north", fore=True)),
        ("pi-gal-s-stern", build_south_stern()),
        ("pi-gal-s-bulk", build_south_bulkhead()),
        ("pi-gal-s-bow", build_south_bow()),
        ("pi-gal-s-mast", build_vertical_ship_mast("south", fore=False)),
        ("pi-gal-s-foremast", build_vertical_ship_mast("south", fore=True)),
    ]
    for pid, cv in vertical_builders:
        generated[pid] = cv.to_image()

    failures = 0
    for pid, im in generated.items():
        path = PARTS_DIR / f"{pid}.png"
        im.save(path)
        rep = verify_part_image(path, pal)
        ok = rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        if not ok:
            failures += 1
        print(
            f"  {'OK  ' if ok else 'FAIL'} {pid:24s} {im.width:3d}x{im.height:<3d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}"
        )

    preview = render_4dir_preview(generated)
    print(f"\nGenerated {len(generated)} directional galleon parts (failures={failures})")
    print(f"4-direction preview: {preview}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
