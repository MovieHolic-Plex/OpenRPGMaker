#!/usr/bin/env python3
"""Studio-Grade 4-Direction Curved 3/4 Top-Down 16-Bit JRPG Galleon Generator v2.

Matches the exact visual craft, materials, lighting, and ornament of `EAST (->)`
(`bgen_galleon_hull_v2.py` + `bgen_v2_galleon_quarterdeck.py` + `bgen_v2_galleon_sail_east.py`):
  - Reuses `HULL.stamp_panoramic_gallery_window` (crimson velvet valances, gilt pilasters),
    `HULL.stamp_gallery_window`, `HULL.stamp_lower_gunport`, `HULL.draw_stern_lantern`,
    `SAIL.draw_mast_trunk`, `SAIL.draw_fife_rail_base`, `SAIL.draw_angled_yardarm`,
    `SAIL.stamp_jolly_roger_emblem`, and `SAIL.fill_mesh_pinholes`.
  - Round-tuck tapered stern corners (ZERO squared-off box tops/bottoms!).
  - Baroque S-curve gilded hance scrolls where the +2px wider Quarterdeck steps up.
  - 2-tier parametric 3D wind-swollen battle sails (Upper Topsail + Main Battle Sail
    with arched foot clew, boltrope, crimson trim, 6 canvas seams & Jolly Roger emblem).
  - 4px lapstrake oak hull planking, copper/moss waterline, and 5-tone frothy ocean wakes.
  - Strictly locked to `harness/building-gen/palettes/pirate-isles.json` (`pv=0, av=0, blk=0`).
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

VDECK_ARR = np.ascontiguousarray(np.rot90(HULL.DECK_ARR, 1))
VW = 14 * T  # 224px
VCX = VW // 2  # 112px


def vdeck_px(x: int, y: int) -> RGBA:
    p = VDECK_ARR[y % 64, x % 64]
    return (int(p[0]), int(p[1]), int(p[2]), 255)


def vgrain(x: int, y: int, salt: int = 0) -> int:
    return HULL.hgrain(y, x, salt)


# ==============================================================================
# 1. WEST (<-) — Pixel-Exact 3/4 Horizontal Mirror of High-Craft East (->)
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
    return [
        (pid, Image.open(src).convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT))
        for src, pid in WEST_MIRRORS
    ]


# ==============================================================================
# 2. Shared Vertical Ship Craft Helpers (5-Tone Wake, Sculpted Gunwales, Stairs)
# ==============================================================================
def build_v_deck_planks() -> Canvas:
    c = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            c.p(x, y, vdeck_px(x, y))
    return c


def draw_5tone_foam(c: Canvas, x: int, y: int, dist: float, max_d: float) -> None:
    """Exact 5-tone East-galleon ocean wake palette (`wh[6]->cw[5]->gl[6]->gl[5]/tl[4]->gl[3]->gl[2]`)."""
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]
    if dist < 0 or dist > max_d:
        return
    t = dist / max(1.0, max_d)
    if t < 0.22:
        c.p(x, y, wh[6] if (x + y) % 3 != 0 else cw[5])
    elif t < 0.48:
        c.p(x, y, cw[5] if vgrain(x, y, 41) < 9 else gl[6])
    elif t < 0.72:
        c.p(x, y, gl[5] if (x + y) % 2 == 0 else tl[4])
    elif t < 0.88:
        if (x + y) % 2 == 0:
            c.p(x, y, gl[3])
    else:
        if (x + y) % 3 == 0:
            c.p(x, y, gl[2])


def draw_v_gunwale_row(
    c: Canvas,
    y: int,
    *,
    side: str,
    ornate: bool = False,
    x_outer: int = 8,
    y_phase: int = 0,
) -> None:
    """Rich 3/4 vertical gunwale with carved timber knees, iron rivets, gilded frieze & 5-tone lapping wake."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    ms = R["moss"]
    tl = R["teal"]

    def put_sym(lx: int, col: RGBA) -> None:
        c.p(lx if side == "w" else (VW - 1 - lx), y, col)

    yy = y + y_phase
    g = vgrain(x_outer, yy, 11 if not ornate else 23)
    w = HULL.wake_wave(yy, 32)
    foam_d = 4.5 + w * 1.4
    for fk in range(int(foam_d) + 2):
        lx = x_outer - 1 - fk
        if lx >= 0:
            draw_5tone_foam(c, lx if side == "w" else (VW - 1 - lx), y, float(fk), foam_d)

    # Outer curved lapstrake tumblehome & copper edge (x_outer .. x_outer+6)
    put_sym(x_outer, dw[0])
    put_sym(x_outer + 1, ms[1] if (yy % 5 == 0) else (tl[1] if (yy % 7 == 0) else dw[2]))
    put_sym(x_outer + 2, dw[3] if (yy % 4 == 0) else wd[2])
    put_sym(x_outer + 3, wd[3] if g < 11 else wd[2])
    put_sym(x_outer + 4, rd[2] if ornate else (wd[4] if (yy % 8 != 0) else dw[1]))
    put_sym(x_outer + 5, (yl[4] if yy % 4 == 0 else ch[6]) if ornate else (rd[1] if (yy % 16 < 12) else ch[5]))
    put_sym(x_outer + 6, dw[0])

    # Thick beveled oak caprail with carved stanchions & brass cleats (x_outer+7 .. x_outer+14)
    stanchion = (yy % 16) in (0, 1, 2)
    pin_rack = (yy % 16) in (7, 8, 9)
    put_sym(x_outer + 7, yl[5] if (ornate and stanchion) else (cd[6] if g % 4 != 0 else fw[5]))
    put_sym(x_outer + 8, ch[6] if (ornate and stanchion) else (cd[5] if g < 11 else fw[4]))
    put_sym(x_outer + 9, yl[4] if pin_rack and (yy % 16 == 8) else (cd[5] if not stanchion else ch[5]))
    put_sym(x_outer + 10, ch[5] if pin_rack else (fw[4] if g < 11 else cd[4]))
    put_sym(x_outer + 11, cd[4] if g < 10 else wd[5])
    put_sym(x_outer + 12, cd[3] if not stanchion else wd[3])
    put_sym(x_outer + 13, wd[3] if not stanchion else dw[2])
    put_sym(x_outer + 14, dw[0])

    # Recessed dark-oak inner bulwark wainscoting, hanging timber knee & cast deck shadow!
    knee = (yy % 16) in (0, 1, 2, 15)
    put_sym(x_outer + 15, cd[4] if knee else wd[3])
    put_sym(x_outer + 16, wd[4] if knee else (ch[5] if pin_rack else wd[2]))
    put_sym(x_outer + 17, wd[2] if knee else dw[3])
    put_sym(x_outer + 18, dw[1])

    # Crisp 2px cast drop shadow onto seamless vertical teak deck planks (to tile edge x=31)
    for lx in range(x_outer + 19, 32):
        rx = lx if side == "w" else (VW - 1 - lx)
        base = vdeck_px(rx, yy)
        if lx == x_outer + 19:
            col = dw[2]
        elif lx == x_outer + 20:
            col = wd[2] if base != dw[1] else dw[1]
        else:
            col = base
        put_sym(lx, col)

    # Forged iron chainplate bolt & ring at gunwale rim
    if (yy % 16) == 1:
        put_sym(x_outer + 3, st[4])
        put_sym(x_outer + 4, st[2])
        put_sym(x_outer + 8, yl[5] if ornate else ch[6])


def build_v_rail(side: str, ornate: bool = False) -> Canvas:
    full = Canvas(VW, 32)
    x_out = 6 if ornate else 8
    for y in range(32):
        draw_v_gunwale_row(full, y, side=side, ornate=ornate, x_outer=x_out)
    return full.crop(0 if side == "w" else VW - 32, 0, 32, 32)


def build_v_cannon(side: str) -> Canvas:
    """3x2 (48x32) port/starboard broadside naval cannon with iron-bound carriage, recoil breeching rope & shot."""
    full = Canvas(VW, 32)
    for y in range(32):
        draw_v_gunwale_row(full, y, side=side, ornate=False, x_outer=8)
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
    cr = R["cream"]

    def put_s(lx: int, y: int, col: RGBA) -> None:
        full.p(lx if side == "w" else (VW - 1 - lx), y, col)

    # Brass-trimmed gunport embrasure cut through gunwale (y=9..22, lx=13..27)
    for y in range(9, 23):
        for lx in range(13, 27):
            put_s(lx, y, dw[0] if y in (9, 22) else (rd[1] if y in (10, 21) else dw[2]))
        put_s(14, y, ch[6] if y in (10, 21) else dw[0])

    # Thick hemp breeching recoil ropes anchored to bulwark ringbolts
    for ry0, ry1 in ((8, 12), (23, 19)):
        for i in range(12):
            put_s(24 + i, ry0 + int(round((ry1 - ry0) * i / 11.0)), cr[3] if i % 2 == 0 else ch[4])

    # Cast-iron tapered naval barrel poking outward (lx=1..31, cy=15..16)
    for lx in range(2, 31):
        half_h = 3 if (lx <= 4 or lx >= 17) else 2
        if lx in (11, 22):
            half_h += 1  # forged reinforce rings!
        for dy in range(-half_h, half_h + 1):
            y = 15 + dy
            if dy in (-half_h, half_h) or lx in (2, 30):
                col = kr[0]
            elif dy == -half_h + 1:
                col = st[6] if lx in (3, 11, 22) else st[4]
            elif dy == 0:
                col = st[3] if lx % 5 != 0 else st[4]
            else:
                col = st[1] if dy < half_h - 1 else kr[1]
            put_s(lx, y, col)
    put_s(1, 14, kr[0])
    put_s(1, 15, dw[0])
    put_s(1, 16, dw[0])
    put_s(1, 17, kr[0])
    put_s(31, 15, yl[4])
    put_s(31, 16, ch[5])

    # Stepped crimson-lacquered 4-wheel naval carriage (lx=27..41, y=10..21)
    for y in range(10, 22):
        for lx in range(27, 41):
            if y in (10, 21) or lx in (27, 40):
                put_s(lx, y, dw[0])
            elif y in (11, 12, 19, 20):
                put_s(lx, y, rd[4] if y == 11 else (rd[3] if y == 19 else rd[1]))
            elif lx >= 33:
                put_s(lx, y, rd[2] if y < 16 else rd[1])
    # Iron cap-squares & elevation quoin wedge
    for lx in (30, 31):
        put_s(lx, 11, st[4])
        put_s(lx, 20, st[2])
    put_s(38, 15, ch[6])
    put_s(38, 16, ch[5])
    # 4 oak trucks (wheels)
    for wx in (29, 37):
        for wy in (9, 22):
            for dx in range(3):
                put_s(wx + dx, wy, dw[0] if dx in (0, 2) else ch[5])
                put_s(wx + dx, wy + (-1 if wy == 9 else 1), dw[1] if dx != 1 else yl[4])
    # Cast-iron cannonball shot rack beside carriage
    for bx, by in ((42, 19), (44, 19), (43, 17)):
        put_s(bx, by, st[5])
        put_s(bx + 1, by, st[2])
        put_s(bx, by + 1, st[1])
        put_s(bx + 1, by + 1, kr[0])

    return full.crop(0 if side == "w" else VW - 48, 0, 48, 32)


def draw_stairs_v_rich(c: Canvas, x0: int, y0: int, w: int, h: int, *, ascend: str) -> None:
    """Rich 3/4 carved teak companionway flight with mahogany handrails, brass newel posts & wood grain."""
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
            g = vgrain(x, y, 71)
            if dx in (0, w - 1):
                c.p(x, y, dw[0])
            elif dx in (1, 2, w - 3, w - 2):
                # Mahogany handrail stringer + carved brass newel post caps at top & bottom!
                is_newel = dy in (0, 1, 2, h - 3, h - 2, h - 1)
                if is_newel:
                    c.p(x, y, yl[5] if (dy in (0, h - 3) and dx in (1, w - 2)) else (ch[6] if dx in (1, w - 2) else ch[4]))
                else:
                    c.p(x, y, cd[5] if dx in (1, w - 3) else (wd[3] if dy % 4 != 0 else dw[1]))
            else:
                if ascend == "south":
                    if local == 0:
                        c.p(x, y, dw[0])
                    elif local == 1:
                        c.p(x, y, fw[4] if g < 11 else cd[5])
                    elif local in (2, 3):
                        c.p(x, y, fw[3] if g < 10 else wd[4])
                    elif local == 4:
                        c.p(x, y, wd[3])
                    else:
                        c.p(x, y, dw[2])
                else:
                    if local == step_h - 1:
                        c.p(x, y, dw[0])
                    elif local == 0:
                        c.p(x, y, fw[4] if g < 11 else cd[5])
                    elif local in (1, 2, 3):
                        c.p(x, y, fw[3] if g < 10 else wd[4])
                    else:
                        c.p(x, y, wd[2])


def draw_helm_ornate(c: Canvas, cx: int, cy: int) -> None:
    """Detailed 3/4 mahogany & brass ship's wheel + glowing binnacle compass stand."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    gl = R["glass"]

    # Cast drop shadow on deck
    c.ellipse(cx, cy + 8, 12.0, 4.0, dw[1])
    # Heavy mahogany helm pedestal box
    c.rect(cx - 8, cy + 2, cx + 8, cy + 9, dw[0])
    c.rect(cx - 7, cy + 3, cx + 7, cy + 8, wd[3])
    c.hline(cx - 6, cx + 6, cy + 3, cd[5])
    c.hline(cx - 6, cx + 6, cy + 7, dw[2])
    c.p(cx - 6, cy + 4, ch[5])
    c.p(cx + 6, cy + 4, ch[5])

    # Glowing brass binnacle hood in front of wheel
    c.rect(cx - 4, cy - 11, cx + 4, cy - 4, dw[0])
    c.rect(cx - 3, cy - 10, cx + 3, cy - 5, ch[6])
    c.hline(cx - 2, cx + 2, cy - 10, yl[5])
    c.rect(cx - 2, cy - 8, cx + 2, cy - 6, gl[5])
    c.p(cx, cy - 7, rt[6])
    c.p(cx - 1, cy - 7, og[5])

    # 8-spoke wheel with turned brass handles
    for sp in range(8):
        rad = sp * math.pi / 4.0
        x1 = int(round(cx + math.cos(rad) * 13.0))
        y1 = int(round(cy + math.sin(rad) * 8.5))
        c.line(cx, cy, x1, y1, dw[0], 2)
        c.line(cx, cy, x1, y1, ch[6], 1)
        c.p(x1, y1, yl[5])
    for a in range(48):
        rad = a * math.pi * 2.0 / 48.0
        for r_scale, col in ((1.0, dw[0]), (0.86, ch[6]), (0.76, wd[3])):
            wx = int(round(cx + math.cos(rad) * 10.5 * r_scale))
            wy = int(round(cy + math.sin(rad) * 6.8 * r_scale))
            c.p(wx, wy, yl[4] if (r_scale == 0.86 and wy < cy) else col)
    c.ellipse(cx, cy, 3.0, 2.2, dw[0])
    c.ellipse(cx, cy, 2.0, 1.4, yl[5])


def draw_pirate_ensign(c: Canvas, x0: int, y0: int, direction: int = 1) -> None:
    """Waving black & crimson-trimmed Jolly Roger stern ensign on gilded staff."""
    dw = R["darkwood"]
    kr = R["kuro"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    ch = R["cha"]

    c.vline(x0, y0, y0 + 20, dw[0])
    c.vline(x0 + 1, y0 + 1, y0 + 19, ch[5])
    c.p(x0, y0 - 1, yl[5])
    c.p(x0 + 1, y0 - 1, ch[6])
    for dx in range(1, 21):
        wave = int(round(math.sin(dx * 0.38) * 1.6))
        fx = x0 + dx * direction
        for dy in range(0, 11):
            fy = y0 + 1 + dy + wave
            if dy in (0, 10) or dx == 20:
                c.p(fx, fy, dw[0])
            elif dy in (1, 9):
                c.p(fx, fy, rd[4] if dy == 1 else rd[2])
            else:
                c.p(fx, fy, kr[2] if (dx + dy) % 5 < 2 else kr[1])
    sx = x0 + 9 * direction
    sy = y0 + 6
    c.rect(sx - 2, sy - 2, sx + 2, sy + 1, wh[6])
    c.p(sx - 1, sy - 1, dw[0])
    c.p(sx + 1, sy - 1, dw[0])
    c.hline(sx - 2, sx + 2, sy - 2, rd[4])


def draw_golden_figurehead_v(c: Canvas, cx: int, y0: int, *, south: bool = False) -> None:
    """Sculpted 18x28 gilded sea-lion figurehead with flowing golden mane, crown & trailboard scrollwork."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    # Flowing gilded trailboard scrollwork sweeping symmetrically along both bow cheeks
    for sgn in (-1, 1):
        for i in range(18):
            t = i / 17.0
            sx = int(round(cx + sgn * (4 + t * 22)))
            sy = y0 + (int(round(12 - t * 14)) if south else int(round(14 + t * 14)))
            c.p(sx, sy - 1, dw[0])
            c.p(sx, sy, yl[5] if i % 3 == 0 else ch[6])
            c.p(sx, sy + 1, ch[4])
            if i in (6, 12):
                c.p(sx, sy + (2 if not south else -2), yl[4])

    # Sculpted golden lion torso, flowing mane & regal prow crown
    for dy in range(26):
        y = y0 + dy
        ny = (25 - dy) / 25.0 if south else dy / 25.0  # 0 at tip/head, 1 at chest/base
        if ny < 0.22:
            hw = 3 + int(ny * 14)
        elif ny < 0.55:
            hw = 6 - int((ny - 0.22) * 3)
        else:
            hw = 5 - int((ny - 0.55) * 4)
        hw = max(2, hw)
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or dy in (0, 25):
                c.p(cx + dx, y, dw[0])
            elif dx <= -hw + 2:
                c.p(cx + dx, y, yl[5] if (dy % 3 != 0) else wh[6])
            elif dx <= 0:
                c.p(cx + dx, y, rt[6] if ny < 0.35 else (yl[4] if dy % 2 == 0 else ch[7]))
            elif dx <= hw - 2:
                c.p(cx + dx, y, og[5] if ny < 0.45 else ch[6])
            else:
                c.p(cx + dx, y, ch[4])
    # Sculpted eyes & gleaming gilded crown jewel
    ey = y0 + (19 if south else 6)
    c.p(cx - 2, ey, dw[0])
    c.p(cx + 2, ey, dw[0])
    c.p(cx, ey + (2 if south else -2), wh[6])


def draw_grand_cabin_bulkhead(c: Canvas, *, facing: str) -> Canvas:
    """Shared studio-grade Quarterdeck Bulkhead (`14x3`, `224x48`) matching `bgen_v2_galleon_quarterdeck.py`!

    Features:
      - Baroque gilded S-curve hance volutes stepping +2px out from waist to quarterdeck!
      - Turned mahogany upper balustrade cornice + royal crimson & gold frieze
      - Grand recessed arched Captain's Cabin double door with brass knockers & candlelit transom
      - Flanking `HULL.stamp_gallery_window` ornate gilded arched cabin windows!
      - Twin walkable carved teak companionway flights with mahogany handrails & brass newel posts!
    """
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    is_north = facing == "north"

    # 1) Deck base + stepped S-curve gilded hance side rails (waist x_outer=8 -> QD x_outer=6!)
    for y in range(3 * T):
        for x in range(28, VW - 28):
            c.p(x, y, vdeck_px(x, y))
        t = (y / 47.0) if is_north else (1.0 - y / 47.0)
        s = t * t * (3.0 - 2.0 * t)
        x_out = int(round(8.0 - 2.0 * s))
        ornate = s >= 0.45
        draw_v_gunwale_row(c, y, side="w", ornate=ornate, x_outer=x_out, y_phase=16)
        draw_v_gunwale_row(c, y, side="e", ornate=ornate, x_outer=x_out, y_phase=16)

    # Golden baroque hance volute spirals at both side rail step-ups!
    for sx in (15, VW - 16):
        c.ellipse(sx, 24, 3.5, 3.5, dw[0])
        c.ellipse(sx, 24, 2.2, 2.2, yl[4])
        c.p(sx, 24, ch[6])

    # 2) Central Captain's Cabin Bulkhead Facade (`dx=4..9 -> x=64..159`, `y=3..44`)
    for y in range(3, 45):
        for x in range(64, 160):
            g = vgrain(x, y, 83)
            if y in (3, 44) or x in (64, 159):
                c.p(x, y, dw[0])
            elif y == 4:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[5])
            elif y in (5, 6):
                c.p(x, y, fw[5] if g < 11 else cd[5])
            elif y == 7:
                c.p(x, y, dw[1])
            elif y == 8:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif y in (9, 10):
                c.p(x, y, rd[3] if y == 9 else rd[1])
            elif y == 11:
                c.p(x, y, dw[0])
            elif y == 12:
                # Overhang cornice drop shadow
                c.p(x, y, dw[1])
            elif y <= 41:
                # Rich oak vertical wainscoted paneling with carved pilasters
                if x in (65, 66, 94, 95, 128, 129, 157, 158):
                    c.p(x, y, yl[4] if (y in (14, 40) and x in (65, 94, 128, 157)) else ch[5])
                elif (x - 64) % 8 == 0:
                    c.p(x, y, dw[1])
                elif (x - 64) % 8 == 1:
                    c.p(x, y, cd[4])
                else:
                    stave = (y // 4) % 2
                    c.p(x, y, wd[4] if (stave == 0 and g < 10) else wd[3])
            else:
                c.p(x, y, wd[4] if y == 42 else dw[1])

    # Crisp 3px cast drop shadow below bulkhead onto deck
    for x in range(64, 160):
        for sy in (45, 46):
            c.p(x, sy, dw[1] if sy == 45 else dw[2])

    # 3) Flanking Ornate Arched Gilded Gallery Windows (`HULL.stamp_gallery_window`!)
    HULL.stamp_gallery_window(c, 73, 16, w=15, h=19)
    HULL.stamp_gallery_window(c, 136, 16, w=15, h=19)

    # 4) Grand Recessed Arched Captain's Cabin Double-Door (`x=97..126, y=14..43`)
    for y in range(14, 44):
        for x in range(97, 127):
            # Rounded baroque arch corners at top
            if (y == 14 and x in (97, 98, 125, 126)) or (y == 15 and x in (97, 126)):
                continue
            if x in (97, 126) or y == 14:
                c.p(x, y, dw[0])
            elif x in (98, 125) or y == 15:
                c.p(x, y, yl[4] if y <= 20 or x == 98 else ch[5])
            elif x in (99, 124) or y == 16:
                c.p(x, y, dw[1])
            elif x in (111, 112):
                c.p(x, y, dw[0] if x == 111 else ch[5])
            elif y in (27, 28, 39):
                c.p(x, y, ch[5] if y == 28 else dw[1])
            else:
                # Raised mahogany door panels
                c.p(x, y, wd[4] if (x in (102, 103, 115, 116) and y > 29) else wd[3])
    # Keystone ornament at door arch crown
    c.rect(111, 13, 112, 15, yl[5])
    # Candlelit leaded upper transom panes inside both door leaves
    for dx0 in (101, 114):
        for py in range(18, 26):
            for px in range(dx0, dx0 + 9):
                if px == dx0 + 4 or py == 22:
                    c.p(px, py, dw[2])
                elif abs(px - (dx0 + 4)) <= 2 and abs(py - 22) <= 2:
                    c.p(px, py, rt[6])
                else:
                    c.p(px, py, og[5] if py < 23 else og[4])
    # Gleaming brass lion-ring door knockers
    for kx in (108, 115):
        c.rect(kx, 32, kx + 1, 34, yl[5])
        c.p(kx, 35, ch[5])

    # 5) Twin Walkable Carved Teak Companionway Flights (`dx=2..3` and `dx=10..11`)
    draw_stairs_v_rich(c, 32, 1, 32, 46, ascend="south" if is_north else "north")
    draw_stairs_v_rich(c, 160, 1, 32, 46, ascend="south" if is_north else "north")
    return c


# ==============================================================================
# 3. NORTH-FACING GALLEON (^) — Sculpted Curved Bow + Towering Baroque Stern
# ==============================================================================
def build_north_bow() -> Canvas:
    """14x9 (224x144) Studio-grade parabolic cutwater bow, gilded figurehead, spritsail & 5-tone bow wave."""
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
    ap = R["asphalt"]
    ink = R["ink"]
    cr = R["cream"]

    y_prow = 34
    y_join = 132

    def outer_half_w(y: int) -> float:
        if y < y_prow:
            return 0.0
        if y >= y_join:
            return float(VCX - 8)
        t = (y - y_prow) / float(y_join - y_prow)
        # Graceful galleon ogive curve (tapered, sweeping shoulders — zero boxy pinch!)
        curve = math.sin(t * math.pi * 0.5) ** 1.32
        return 4.0 + (float(VCX - 8) - 4.0) * curve

    # 1) Multi-layered 5-Tone Frothy V-Shaped Bow Wave Spray curling dramatically outward!
    for y in range(y_prow - 8, 9 * T):
        hw = outer_half_w(max(y_prow, y))
        w = HULL.wake_wave(y, 32)
        max_d = (5.0 + max(0.0, (y - y_prow) * 0.09) + w * 1.4) if y < y_join else (4.5 + w * 1.4)
        for sgn in (-1, 1):
            base_x = VCX + sgn * (hw + 1.0)
            for k in range(int(max_d) + 3):
                px = int(round(base_x + sgn * k))
                if y < y_prow and abs(px - VCX) > (y_prow - y) * 1.6 + 5:
                    continue
                draw_5tone_foam(c, px, y, float(k), max_d)

    # 2) Sculpted Parabolic Cutwater Bow Hull, Crimson/Gold Frieze, Beveled Oak Rail & Forecastle Deck
    for y in range(y_prow, 9 * T):
        hw = outer_half_w(y)
        x_l = int(round(VCX - hw))
        x_r = int(round(VCX + hw)) - 1
        for x in range(x_l, x_r + 1):
            d_edge = min(x - x_l, x_r - x)
            g = vgrain(x, y, 23)
            if y >= y_join:
                if d_edge >= 20:
                    c.p(x, y, vdeck_px(x, y))
                continue
            if d_edge == 0:
                c.p(x, y, dw[0])
            elif d_edge <= 2:
                c.p(x, y, dw[3] if y % 4 == 0 else (wd[2] if d_edge == 1 else wd[3]))
            elif d_edge == 3:
                c.p(x, y, rd[3] if y % 3 != 0 else rd[2])
            elif d_edge == 4:
                c.p(x, y, yl[4] if (y % 5 == 0) else ch[6])
            elif d_edge == 5:
                c.p(x, y, dw[0])
            elif d_edge <= 12:
                is_stanchion = (y % 14) in (0, 1)
                if d_edge == 6:
                    c.p(x, y, yl[5] if is_stanchion else (cd[6] if g % 4 != 0 else fw[5]))
                elif d_edge <= 9:
                    c.p(x, y, ch[6] if is_stanchion else (cd[5] if g < 11 else fw[4]))
                elif d_edge <= 11:
                    c.p(x, y, cd[4] if g < 10 else cd[3])
                else:
                    c.p(x, y, dw[0])
            elif d_edge <= 16:
                c.p(x, y, wd[3] if d_edge <= 14 else dw[3])
            elif d_edge == 17:
                c.p(x, y, dw[1])
            elif d_edge in (18, 19):
                # Cast drop shadow onto forecastle deck
                c.p(x, y, dw[2] if d_edge == 18 else wd[2])
            else:
                if y < y_prow + 28:
                    # Beakhead carved oak grating lattice
                    if (x % 4 == 0) or (y % 4 == 0):
                        c.p(x, y, wd[4] if (x + y) % 2 == 0 else wd[2])
                    else:
                        c.p(x, y, dw[0])
                else:
                    c.p(x, y, vdeck_px(x, y))

    # Seamless waist junction (y = y_join .. 143)
    for y in range(y_join, 9 * T):
        draw_v_gunwale_row(c, y, side="w", ornate=False, x_outer=8)
        draw_v_gunwale_row(c, y, side="e", ornate=False, x_outer=8)

    # 3) Raised Forecastle Carved Balustrade Rail + Brass Newels + Walkable Central Companionway Stairs
    for y in range(120, 131):
        for x in range(28, VW - 28):
            if 96 <= x < 128:
                continue
            if y in (120, 130):
                c.p(x, y, dw[0])
            elif y == 121:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif y == 122:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif y == 123:
                c.p(x, y, dw[1])
            elif y == 124:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif y == 125:
                c.p(x, y, rd[3] if x % 2 == 0 else rd[2])
            elif y <= 129:
                c.p(x, y, fw[4] if (x % 7) in (2, 3) else (wd[3] if (x % 7) == 4 else dw[2]))
    # Cast shadow below forecastle rail
    for x in range(28, VW - 28):
        if not (96 <= x < 128):
            c.p(x, 131, dw[1])
            c.p(x, 132, dw[2])
    for sx in (94, 129):
        c.rect(sx - 1, 118, sx + 1, 130, dw[0])
        c.rect(sx, 119, sx, 129, ch[6])
        c.p(sx, 118, yl[5])
    draw_stairs_v_rich(c, 96, 120, 32, 24, ascend="north")

    # 4) Forged-Iron Bower Anchors tucked flush against the curved Port & Starboard Bow Cheeks
    for sgn in (-1, 1):
        ay = 84
        ax = int(round(VCX + sgn * (outer_half_w(ay) - 2)))
        c.vline(ax, ay - 5, ay + 7, st[5])
        c.vline(ax + sgn, ay - 4, ay + 6, st[2])
        c.hline(ax - 3, ax + 3, ay - 4, ch[5])
        c.hline(ax - 3, ax + 3, ay + 6, st[3])
        c.p(ax - 3, ay + 4, st[5])
        c.p(ax + 3, ay + 4, st[5])

    # 5) Sculpted Golden Sea-Lion Figurehead + Gilded Trailboard Scrollwork!
    draw_golden_figurehead_v(c, VCX, 30, south=False)

    # 6) Long Tapered Bowsprit + Curved Billowing Spritsail + Cream Hemp Stays!
    for sgn in (-1, 1):
        c.line(VCX, 6, VCX + sgn * 44, 62, cr[2], 1)
        c.line(VCX, 20, VCX + sgn * 52, 72, cr[1], 1)

    # Parametric curved billowing charcoal/crimson spritsail (`y=8..25`)!
    sprit_buf: dict[tuple[int, int], tuple[float, float]] = {}
    for iv in range(45):
        v = iv / 44.0
        for iu in range(85):
            u = iu / 84.0
            nx = (u - 0.5) * 2.0
            bell = 1.0 - nx * nx
            half_span = 14.0 + v * 22.0
            sx = int(round(VCX + nx * half_span))
            sy = int(round(10.0 + v * 14.0 - bell * (4.0 * math.sin(v * math.pi + 0.3))))
            sprit_buf[(sx, sy)] = (u, v)
    SAIL.fill_mesh_pinholes(sprit_buf)
    for (sx, sy), (u, v) in sprit_buf.items():
        edge = (sx - 1, sy) not in sprit_buf or (sx + 1, sy) not in sprit_buf or (sx, sy - 1) not in sprit_buf or (sx, sy + 1) not in sprit_buf
        trim = not edge and ((sx - 2, sy) not in sprit_buf or (sx + 2, sy) not in sprit_buf or (sx, sy + 2) not in sprit_buf)
        if edge:
            c.p(sx, sy, ink[0])
        elif trim:
            c.p(sx, sy, rd[3])
        else:
            lit = math.sin(u * math.pi) * (0.4 + 0.6 * math.sin(v * math.pi))
            c.p(sx, sy, kr[4] if lit > 0.65 else (kr[3] if lit > 0.38 else kr[2]))

    # Tapered oak spritsail yardarm (`SAIL.draw_angled_yardarm`!)
    SAIL.draw_angled_yardarm(c, VCX - 36, 22, VCX + 36, 22, thick=3)

    # Coopered cedar bowsprit spar with iron woolding bands pointing straight UP (`y=1..66`)
    for y in range(1, 67):
        hw = 1 if y < 14 else (2 if y < 44 else 3)
        is_band = (y % 10) == 0
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y == 1:
                c.p(VCX + dx, y, dw[0])
            elif is_band:
                c.p(VCX + dx, y, st[5] if dx <= 0 else st[2])
            elif dx < 0:
                c.p(VCX + dx, y, cd[6] if dx == -hw + 1 else fw[4])
            elif dx == 0:
                c.p(VCX + dx, y, cd[4])
            else:
                c.p(VCX + dx, y, wd[3])
    c.p(VCX, 0, yl[5])
    return c


def build_north_bulkhead() -> Canvas:
    return draw_grand_cabin_bulkhead(Canvas(VW, 3 * T), facing="north")


def draw_vertical_stern_lantern(c: Canvas, cx: int, cy: int, grand: bool = False) -> None:
    """Symmetric vertical-mounted hexagonal gilded brass stern lantern (zero sideways hook artifact!)."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    rx = 5 if grand else 4
    ry = 7 if grand else 5
    # Conical gilded dome roof & finial spire
    c.p(cx, cy - ry - 3, yl[5])
    c.vline(cx, cy - ry - 2, cy - ry, ch[6])
    for dy in range(3):
        hw = 1 + dy + (1 if grand and dy == 2 else 0)
        c.hline(cx - hw, cx + hw, cy - ry + dy, yl[4] if dy == 1 else ch[5])
        c.p(cx - hw, cy - ry + dy, dw[1])
        c.p(cx + hw, cy - ry + dy, dw[1])
    y_top = cy - ry + 3
    y_bot = cy + ry - 2
    for py in range(y_top, y_bot + 1):
        t = (py - y_top) / max(1.0, float(y_bot - y_top))
        hw = int(round(rx - t * 1.2))
        for px in range(cx - hw, cx + hw + 1):
            if px in (cx - hw, cx + hw):
                c.p(px, py, dw[0])
            elif px == cx:
                c.p(px, py, ch[5] if py % 3 != 0 else yl[5])
            else:
                d = abs(px - cx) / max(1.0, float(hw))
                dy_n = abs(py - (y_top + y_bot) * 0.45) / max(1.0, (y_bot - y_top) * 0.55)
                rad = math.hypot(d * 0.8, dy_n * 0.85)
                c.p(px, py, rt[6] if rad < 0.48 else (og[5] if rad < 0.78 else og[4]))
    # Gilded pedestal post anchored cleanly down onto taffrail
    c.hline(cx - (rx - 1), cx + (rx - 1), y_bot + 1, ch[5])
    c.hline(cx - (rx - 2), cx + (rx - 2), y_bot + 2, dw[1])
    c.vline(cx, y_bot + 2, y_bot + 5, dw[0])
    c.p(cx, y_bot + 2, yl[4])
    c.p(cx, y_bot + 3, ch[5])


def build_north_stern() -> Canvas:
    """14x7 (224x112) Showstopper Baroque 3/4 South-Facing Stern Transom Castle!

    Reuses `HULL.stamp_panoramic_gallery_window`, `HULL.stamp_gallery_window`,
    `HULL.stamp_lower_gunport`, `HULL.draw_stern_lantern`, 4px lapstrake oak hull,
    copper/moss waterline, bronze rudder & 5-tone frothy V-plume ocean wake!
    """
    c = Canvas(VW, 7 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    ms = R["moss"]
    tl = R["teal"]

    # 1) Walkable upper Quarterdeck (`y=0..29`) with ornate side rails & ornate brass helm
    for y in range(30):
        for x in range(28, VW - 28):
            c.p(x, y, vdeck_px(x, y))
        draw_v_gunwale_row(c, y, side="w", ornate=True, x_outer=6, y_phase=32)
        draw_v_gunwale_row(c, y, side="e", ornate=True, x_outer=6, y_phase=32)
    draw_helm_ornate(c, VCX, 14)

    # 2) Round-Tuck Curved Rear Taffrail Balustrade (`y=24..40`, seamlessly meets transom wall at y=38!)
    for x in range(6, VW - 6):
        dx_n = abs(x - VCX) / float(VCX - 6)
        arch = int(round((1.0 - dx_n * dx_n) * 6.0))
        yt = 30 - arch
        for y in range(yt, 40):
            dy = y - yt
            if dy == 0:
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, yl[5] if (x % 5 == 0) else cd[6])
            elif dy == 2:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif dy in (5, 6):
                c.p(x, y, rd[3] if dy == 5 else rd[1])
            elif dy == 7:
                c.p(x, y, dw[1])
            else:
                if (x % 8) in (2, 3, 4):
                    c.p(x, y, fw[4] if (x % 8) == 2 else (cd[3] if (x % 8) == 3 else wd[2]))
                else:
                    c.p(x, y, dw[2] if dy % 2 == 0 else wd[2])

    # 3) Towering Baroque 3/4 South-Facing Exterior Stern Transom Wall (`y=38..94`)
    # Exact East-galleon 4px lapstrake oak courses, gilded frieze & copper/moss waterline!
    for y in range(38, 95):
        t = (y - 38) / 56.0
        # Graceful galleon tumblehome taper (widest at upper gallery overhang, curves inward to keel)
        inset = int(round(6.0 + 22.0 * (t ** 1.35)))
        x_l = inset
        x_r = VW - 1 - inset
        for x in range(x_l, x_r + 1):
            g = vgrain(x, y, 47)
            if x in (x_l, x_r) or y == 94:
                c.p(x, y, dw[0])
            elif x in (x_l + 1, x_r - 1):
                c.p(x, y, yl[4] if (y < 70 and y % 4 == 0) else (ch[5] if y < 72 else dw[2]))
            elif y <= 43:
                # Upper crimson & gilded baroque cornice frieze
                if y == 38:
                    c.p(x, y, dw[0])
                elif y == 39:
                    c.p(x, y, yl[5] if x % 4 != 0 else ch[6])
                elif y in (40, 41):
                    c.p(x, y, rd[3] if y == 40 else rd[1])
                elif y == 42:
                    c.p(x, y, ch[6] if x % 2 == 0 else yl[4])
                else:
                    c.p(x, y, dw[0])
            elif y <= 67:
                # Captain's State-Room Gallery mahogany surround with gilded pilasters
                c.p(x, y, wd[3] if (x % 6 != 0) else dw[1])
            elif y <= 72:
                # Gilded lower gallery sill, crimson ribbon & molded wale
                if y == 68:
                    c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
                elif y == 69:
                    c.p(x, y, rd[3])
                elif y == 70:
                    c.p(x, y, rd[1])
                elif y == 71:
                    c.p(x, y, ch[5])
                else:
                    c.p(x, y, dw[0])
            elif y <= 88:
                # Exact 4px lapstrake dark-oak hull plank courses (matches HULL.qd_hull_s_col!)
                ry = (y - 73) % 4
                course = (y - 73) // 4
                if ry == 3:
                    c.p(x, y, dw[1])
                elif course <= 1:
                    c.p(x, y, wd[4] if (ry == 0 and g < 11) else (wd[3] if ry == 1 else dw[4]))
                elif course == 2:
                    c.p(x, y, dw[5] if (ry == 0 and g < 10) else (dw[4] if ry == 1 else dw[3]))
                else:
                    c.p(x, y, dw[3] if ry == 0 else dw[2])
            else:
                # Verdigris copper/moss waterline sheathing (`y=89..93`)
                if y == 89:
                    c.p(x, y, ms[0] if g < 9 else dw[1])
                elif y in (90, 91):
                    c.p(x, y, tl[1] if (g + x) % 3 == 0 else ms[1])
                else:
                    c.p(x, y, tl[2] if g < 9 else ms[2])

    # 4) Grand State-Room Gallery Windows (CENTER Panoramic 4-Pane + 4 Flanking Arched Windows!)
    HULL.stamp_panoramic_gallery_window(c, VCX - 13, 45, w=26, h=20)
    HULL.stamp_gallery_window(c, VCX - 38, 46, w=18, h=19)
    HULL.stamp_gallery_window(c, VCX + 20, 46, w=18, h=19)
    HULL.stamp_gallery_window(c, VCX - 60, 47, w=16, h=18)
    HULL.stamp_gallery_window(c, VCX + 44, 47, w=16, h=18)
    # Gilded pilasters between gallery windows
    for px in (VCX - 42, VCX - 18, VCX + 16, VCX + 40):
        c.vline(px, 44, 67, yl[4])
        c.vline(px + 1, 44, 67, ch[5])
        c.vline(px + 2, 44, 67, dw[1])

    # 5) Twin Iron-Bound Lower Stern-Chaser Gunports (`HULL.stamp_lower_gunport`!) + Royal Golden Crest!
    HULL.stamp_lower_gunport(c, VCX - 52, 74)
    HULL.stamp_lower_gunport(c, VCX + 40, 74)
    # Ornate carved royal golden transom escutcheon crest at center (`VCX-10..VCX+10, y=73..85`)
    c.ellipse(VCX, 79, 10.0, 6.2, dw[0])
    c.ellipse(VCX, 79, 8.6, 5.0, rd[2])
    c.ellipse(VCX, 79, 6.4, 3.6, ch[6])
    c.ellipse(VCX, 78, 4.0, 2.2, yl[5])
    c.p(VCX, 78, R["white"][6])

    # 6) Central Bronze-Strapped Rudder & 5-Tone Frothy V-Plume Ocean Wake (`y=88..111`)
    for x in range(22, VW - 22):
        w = HULL.wake_wave(x, 32)
        y0 = 92 + int(round(w * 0.8))
        plume = 15.0 if abs(x - VCX) < 34 else (10.0 if abs(x - VCX) < 62 else 7.0)
        for dy in range(int(plume) + 3):
            y = y0 + dy
            if y < 7 * T:
                draw_5tone_foam(c, x, y, float(dy), plume)
    for y in range(88, 106):
        for dx in range(-4, 5):
            if abs(dx) == 4 or y == 105:
                c.p(VCX + dx, y, dw[0])
            elif y in (91, 97, 102):
                c.p(VCX + dx, y, yl[4] if dx <= 0 else ch[5])
            else:
                c.p(VCX + dx, y, wd[3] if dx <= 0 else wd[1])

    # 7) 3 Symmetric Hexagonal Brass Stern Lanterns + Pirate Ensign!
    draw_vertical_stern_lantern(c, 34, 37, grand=False)
    draw_vertical_stern_lantern(c, VCX, 33, grand=True)
    draw_vertical_stern_lantern(c, VW - 35, 37, grand=False)
    draw_pirate_ensign(c, 16, 12, direction=1)
    return c


# ==============================================================================
# 4. SOUTH-FACING GALLEON (v) — Round-Tuck Stern at TOP, Sculpted 3/4 Bow at BOTTOM
# ==============================================================================
def build_south_stern() -> Canvas:
    """14x6 (224x96) Round-tuck curved baroque Stern Castle Taffrail + 3 Lanterns + Skylights + Helm."""
    c = Canvas(VW, 6 * T)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    gl = R["glass"]

    # Round-tuck tapered curve at NW & NE stern corners (ZERO squared-off box corners!)
    def stern_top_y(x: int) -> int:
        dx_n = abs(x - VCX) / float(VCX - 6)
        # Gracefully sweeps back by 18px at the outer corners!
        return int(round(12.0 + 18.0 * (dx_n ** 2.3)))

    # 1) Soft trailing 5-tone ocean wake behind curved stern
    for x in range(14, VW - 14):
        yt = stern_top_y(x)
        w = HULL.wake_wave(x, 32)
        max_d = 9.0 + w * 1.4
        for dy in range(int(max_d) + 3):
            y = yt - 1 - dy
            if y >= 0:
                draw_5tone_foam(c, x, y, float(dy), max_d)

    # 2) Curved Baroque Stern Taffrail & Walkable Quarterdeck
    for x in range(6, VW - 6):
        yt = stern_top_y(x)
        for y in range(yt, 6 * T):
            dy = y - yt
            if dy == 0:
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, yl[5] if x % 5 == 0 else cd[6])
            elif dy == 2:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif dy in (5, 6):
                c.p(x, y, rd[3] if dy == 5 else rd[1])
            elif dy == 7:
                c.p(x, y, dw[0])
            elif dy <= 14:
                if (x % 8) in (2, 3, 4):
                    c.p(x, y, fw[4] if (x % 8) == 2 else (cd[3] if (x % 8) == 3 else wd[2]))
                else:
                    c.p(x, y, dw[2] if dy % 2 == 0 else wd[2])
            elif dy == 15:
                c.p(x, y, dw[1])
            elif dy in (16, 17):
                c.p(x, y, dw[2] if dy == 16 else wd[2])
            else:
                if 28 <= x < VW - 28:
                    c.p(x, y, vdeck_px(x, y))

    # Seamless ornate vertical side rails starting smoothly from curved stern corners!
    for y in range(28, 6 * T):
        draw_v_gunwale_row(c, y, side="w", ornate=True, x_outer=6)
        draw_v_gunwale_row(c, y, side="e", ornate=True, x_outer=6)

    # Twin brass deck skylights flanking the ornate brass helm!
    for sx in (52, VW - 76):
        c.rect(sx, 50, sx + 22, 62, dw[0])
        c.rect(sx + 1, 51, sx + 21, 61, ch[5])
        c.hline(sx + 1, sx + 21, 51, yl[4])
        for sy in range(53, 60):
            for px in range(sx + 3, sx + 20):
                c.p(px, sy, ch[5] if px in (sx + 8, sx + 14) else (gl[5] if sy < 56 else gl[3]))

    draw_helm_ornate(c, VCX, 60)
    draw_vertical_stern_lantern(c, 38, 16, grand=False)
    draw_vertical_stern_lantern(c, VCX, 11, grand=True)
    draw_vertical_stern_lantern(c, VW - 39, 16, grand=False)
    draw_pirate_ensign(c, 16, 4, direction=1)
    return c


def build_south_bulkhead() -> Canvas:
    return draw_grand_cabin_bulkhead(Canvas(VW, 3 * T), facing="south")


def build_south_bow() -> Canvas:
    """14x9 (224x144) Studio-grade 3/4 Front-Above Cutwater Bow, Lapstrake Hull, Figurehead & Spritsail!"""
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
    ink = R["ink"]
    ms = R["moss"]
    tl = R["teal"]
    cr = R["cream"]

    y_join = 12
    y_prow = 90
    y_hull_bot = 118

    def deck_half_w(y: int) -> float:
        if y <= y_join:
            return float(VCX - 8)
        if y >= y_prow:
            return 4.0
        t = (y - y_join) / float(y_prow - y_join)
        curve = math.cos(t * math.pi * 0.5) ** 1.32
        return 4.0 + (float(VCX - 8) - 4.0) * curve

    # 1) Multi-layered 5-Tone Frothy V-Shaped Bow Wave Spray wrapping below 3/4 cutwater hull!
    for y in range(y_join, y_hull_bot + 18):
        hw = deck_half_w(min(y_prow, max(y_join, y - 26)))
        if y > y_hull_bot:
            hw = max(2.0, 20.0 - (y - y_hull_bot) * 1.15)
        w = HULL.wake_wave(y, 32)
        max_d = 7.5 + w * 1.4
        for sgn in (-1, 1):
            bx = VCX + sgn * (hw + 0.5)
            for k in range(int(max_d) + 3):
                px = int(round(bx + sgn * k))
                draw_5tone_foam(c, px, y, float(k), max_d)

    # 2) Rich 4px Lapstrake 3/4 Darkwood Cutwater Hull Underbelly (`y_join+10 .. y_hull_bot`)
    for y in range(y_join + 10, y_hull_bot + 1):
        y_rim_eq = max(y_join, y - 28)
        hw = max(3.0, deck_half_w(y_rim_eq) - (y - y_rim_eq) * 0.14)
        x_l = int(round(VCX - hw))
        x_r = int(round(VCX + hw)) - 1
        for x in range(x_l, x_r + 1):
            g = vgrain(x, y, 61)
            # Distance down from curved rim above this x
            dist_bot = y_hull_bot - y
            if x in (x_l, x_r) or y == y_hull_bot:
                c.p(x, y, dw[0])
            elif dist_bot <= 4:
                c.p(x, y, tl[2] if (x + y) % 3 == 0 else ms[2])
            elif dist_bot <= 7:
                c.p(x, y, ms[1] if g < 10 else ms[0])
            elif dist_bot <= 19:
                ry = dist_bot % 4
                c.p(x, y, dw[1] if ry == 0 else (dw[4] if ry == 3 else (wd[3] if g < 10 else wd[2])))
            elif dist_bot <= 22:
                c.p(x, y, yl[4] if (dist_bot == 21 and x % 3 != 0) else (rd[3] if dist_bot == 20 else ch[6]))
            else:
                c.p(x, y, wd[3] if y % 4 != 0 else dw[1])

    # 3) Parabolic Curved Forecastle Deck & Gunwales (`y=0..y_prow`)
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
                c.p(x, y, dw[3] if y % 4 == 0 else (wd[2] if d_edge == 1 else wd[3]))
            elif d_edge == 3:
                c.p(x, y, rd[3] if y % 3 != 0 else rd[2])
            elif d_edge == 4:
                c.p(x, y, yl[4] if y % 5 == 0 else ch[6])
            elif d_edge == 5:
                c.p(x, y, dw[0])
            elif d_edge <= 12:
                is_st = (y % 14) in (0, 1)
                if d_edge == 6:
                    c.p(x, y, yl[5] if is_st else (cd[6] if g % 4 != 0 else fw[5]))
                elif d_edge <= 9:
                    c.p(x, y, ch[6] if is_st else (cd[5] if g < 11 else fw[4]))
                elif d_edge <= 11:
                    c.p(x, y, cd[4] if g < 10 else cd[3])
                else:
                    c.p(x, y, dw[0])
            elif d_edge <= 16:
                c.p(x, y, wd[3] if d_edge <= 14 else dw[3])
            elif d_edge == 17:
                c.p(x, y, dw[1])
            elif d_edge in (18, 19):
                c.p(x, y, dw[2] if d_edge == 18 else wd[2])
            else:
                if y > y_prow - 24:
                    if (x % 4 == 0) or (y % 4 == 0):
                        c.p(x, y, wd[4] if (x + y) % 2 == 0 else wd[2])
                    else:
                        c.p(x, y, dw[0])
                else:
                    c.p(x, y, vdeck_px(x, y))

    # Seamless upper waist junction (`y=0..y_join`)
    for y in range(0, y_join):
        draw_v_gunwale_row(c, y, side="w", ornate=False, x_outer=8)
        draw_v_gunwale_row(c, y, side="e", ornate=False, x_outer=8)

    # Raised Forecastle Balustrade + Walkable Central Companionway Stairs
    for y in range(7, 17):
        for x in range(28, VW - 28):
            if 96 <= x < 128:
                continue
            if y in (7, 16):
                c.p(x, y, dw[0])
            elif y == 8:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[4])
            elif y == 9:
                c.p(x, y, fw[5])
            elif y == 10:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif y == 11:
                c.p(x, y, rd[3] if x % 2 == 0 else rd[2])
            else:
                c.p(x, y, fw[4] if (x % 7) in (2, 3) else dw[2])
    for sx in (94, 129):
        c.rect(sx - 1, 5, sx + 1, 17, dw[0])
        c.rect(sx, 6, sx, 16, ch[6])
        c.p(sx, 5, yl[5])
    draw_stairs_v_rich(c, 96, 0, 32, 22, ascend="south")

    # Hanging Forged-Iron Bower Anchors on lower cutwater bow hull
    for sgn in (-1, 1):
        ay = 76
        ax = int(round(VCX + sgn * (deck_half_w(54) - 2)))
        c.vline(ax, ay - 6, ay + 8, st[5])
        c.vline(ax + sgn, ay - 5, ay + 7, st[2])
        c.hline(ax - 4, ax + 4, ay - 4, ch[5])
        c.hline(ax - 4, ax + 4, ay + 7, st[3])
        c.p(ax - 4, ay + 5, st[5])
        c.p(ax + 4, ay + 5, st[5])

    # Sculpted Golden Sea-Lion Figurehead + Gilded Trailboards!
    draw_golden_figurehead_v(c, VCX, 84, south=True)

    # Cream Stays + Parametric Curved Billowing Spritsail + Tapered Downward Bowsprit!
    for sgn in (-1, 1):
        c.line(VCX, 136, VCX + sgn * 44, 80, cr[2], 1)
        c.line(VCX, 122, VCX + sgn * 52, 72, cr[1], 1)

    sprit_buf: dict[tuple[int, int], tuple[float, float]] = {}
    for iv in range(45):
        v = iv / 44.0
        for iu in range(85):
            u = iu / 84.0
            nx = (u - 0.5) * 2.0
            bell = 1.0 - nx * nx
            half_span = 36.0 - v * 22.0
            sx = int(round(VCX + nx * half_span))
            sy = int(round(120.0 + v * 14.0 + bell * (4.0 * math.sin(v * math.pi + 0.3))))
            sprit_buf[(sx, sy)] = (u, v)
    SAIL.fill_mesh_pinholes(sprit_buf)
    for (sx, sy), (u, v) in sprit_buf.items():
        edge = (sx - 1, sy) not in sprit_buf or (sx + 1, sy) not in sprit_buf or (sx, sy - 1) not in sprit_buf or (sx, sy + 1) not in sprit_buf
        trim = not edge and ((sx - 2, sy) not in sprit_buf or (sx + 2, sy) not in sprit_buf or (sx, sy - 2) not in sprit_buf)
        if edge:
            c.p(sx, sy, ink[0])
        elif trim:
            c.p(sx, sy, rd[3])
        else:
            lit = math.sin(u * math.pi) * (0.4 + 0.6 * math.sin(v * math.pi))
            c.p(sx, sy, kr[4] if lit > 0.65 else (kr[3] if lit > 0.38 else kr[2]))

    SAIL.draw_angled_yardarm(c, VCX - 36, 120, VCX + 36, 120, thick=3)

    for y in range(74, 143):
        hw = 3 if y < 96 else (2 if y < 126 else 1)
        is_band = (y % 10) == 0
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y == 142:
                c.p(VCX + dx, y, dw[0])
            elif is_band:
                c.p(VCX + dx, y, st[5] if dx <= 0 else st[2])
            elif dx < 0:
                c.p(VCX + dx, y, cd[6] if dx == -hw + 1 else fw[4])
            elif dx == 0:
                c.p(VCX + dx, y, cd[4])
            else:
                c.p(VCX + dx, y, wd[3])
    c.p(VCX, 143, yl[5])
    return c


# ==============================================================================
# 5. Studio-Grade 2-Tier Parametric 3D Billowing Tall-Ship Masts (`north` / `south`)
# ==============================================================================
def build_vertical_ship_mast(facing: str, *, fore: bool = False) -> Canvas:
    """2-Tier 3D Billowing Square-Rigged Tall-Ship Mast (`8x6` Mainmast, `8x5` Foremast).

    Matches `bgen_v2_galleon_sail_east.py` quality:
      - Upper Topsail + Main Battle Sail via parametric 3D mesh (`fill_mesh_pinholes`)
      - Lush 5-tone cylindrical canvas belly (`kr[1..5]`), 6 vertical panel seams,
        rope boltrope (`ch[5]`), crimson inner trim (`rd[3]`), clewline sheets (`cr[2..3]`)
      - Authentic `SAIL.draw_mast_trunk`, `SAIL.draw_fife_rail_base` (octagonal oak collar,
        brass belaying pins & coiled rope), `SAIL.draw_angled_yardarm`, ribbed Crow's Nest,
        streaming swallowtail crimson pennant, and `SAIL.stamp_jolly_roger_emblem`!
    """
    w_tiles = 8
    h_tiles = 5 if fore else 6
    W, H = w_tiles * T, h_tiles * T
    cx = W // 2
    c = Canvas(W, H)

    dw = R["darkwood"]
    cd = R["cedar"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    kr = R["kuro"]
    ap = R["asphalt"]
    ink = R["ink"]
    cr = R["cream"]
    wh = R["white"]

    is_north = facing == "north"
    base_y = H - 5
    nest_y = 19 if not fore else 15
    top_yard_y = 22 if not fore else 18
    main_yard_y = 39 if not fore else 31

    # 1) Port & Starboard Cream Hemp Ratline Shrouds angling cleanly down from Crow's Nest!
    shroud_span = (W // 2 - 4) if not fore else (W // 2 - 11)
    for sgn in (-1, 1):
        for ry in range(nest_y + 6, base_y - 10, 5):
            u = (ry - nest_y) / float(base_y - nest_y)
            x_out = int(round(cx + sgn * (5 + (shroud_span - 5) * u)))
            x_in = int(round(cx + sgn * (5 + (shroud_span - 19) * u)))
            c.hline(min(x_in, x_out), max(x_in, x_out), ry, cr[1])
        for k in range(3):
            c.line(cx + sgn * (4 + k), nest_y + 2, cx + sgn * (shroud_span - k * 6), base_y - 6, cr[3] if k == 0 else cr[2], 1)

    # 2) Coopered Cedar Mast Trunk + Authentic `SAIL.draw_fife_rail_base` (octagonal collar + pins + rope!)
    half_m = 4 if not fore else 3
    SAIL.draw_mast_trunk(c, cx, 7, base_y - 4, half_m)
    SAIL.draw_fife_rail_base(c, cx, base_y, half_m)

    # 3) Upper Topsail Billowing 3D Canvas (`top_yard_y .. main_yard_y`)
    top_half = (W // 2 - 18) if not fore else (W // 2 - 22)
    top_h = 16 if not fore else 12
    top_buf: dict[tuple[int, int], tuple[float, float]] = {}
    for iv in range(45):
        v = iv / 44.0
        for iu in range(91):
            u = iu / 90.0
            nx = (u - 0.5) * 2.0
            bell = math.sin(u * math.pi)
            width_v = top_half * (0.78 + 0.24 * v)
            sx = int(round(cx + nx * width_v))
            wind_shift = (-5.5 if is_north else 5.5) * math.sin(v * math.pi) * bell
            foot_arch = -3.0 * bell * (v ** 2)
            sy = int(round(top_yard_y + v * top_h + wind_shift + foot_arch))
            if 10 <= sy <= H - 14:
                top_buf[(sx, sy)] = (u, v)
    SAIL.fill_mesh_pinholes(top_buf)
    for (sx, sy), (u, v) in top_buf.items():
        edge = (sx - 1, sy) not in top_buf or (sx + 1, sy) not in top_buf or (sx, sy - 1) not in top_buf or (sx, sy + 1) not in top_buf
        trim = not edge and ((sx - 2, sy) not in top_buf or (sx + 2, sy) not in top_buf or (sx, sy + 2) not in top_buf)
        if edge:
            c.p(sx, sy, ink[0])
        elif trim:
            c.p(sx, sy, rd[3] if u > 0.4 else rd[2])
        else:
            lit = math.sin(u * math.pi) * (0.35 + 0.65 * math.sin(v * math.pi))
            if any(abs(u - k / 5.0) < 0.012 for k in range(1, 5)):
                c.p(sx, sy, ap[1])
            elif lit > 0.68:
                c.p(sx, sy, kr[4])
            elif lit > 0.42:
                c.p(sx, sy, kr[3])
            else:
                c.p(sx, sy, kr[2])
    SAIL.draw_angled_yardarm(c, cx - top_half - 2, top_yard_y, cx + top_half + 2, top_yard_y, thick=3)

    # 4) Main Battle Sail Parametric 3D Wind-Swollen Mesh (`main_yard_y .. base_y - 10`)!
    main_half = (W // 2 - 5) if not fore else (W // 2 - 12)
    sail_drop = 38.0 if not fore else 30.0
    sail_buf: dict[tuple[int, int], tuple[float, float]] = {}
    for iv in range(111):
        v = iv / 110.0
        for iu in range(151):
            u = iu / 150.0
            nx = (u - 0.5) * 2.0
            bell = math.sin(u * math.pi)
            # Slight graceful trapezoidal flare at bottom clews + wind-inflated curved belly!
            span_v = main_half * (0.94 + 0.07 * math.sin(v * math.pi * 0.8))
            sx = int(round(cx + nx * span_v))
            wind_dy = (-9.5 if is_north else 10.5) * math.sin(v * math.pi * 0.92) * (0.35 + 0.65 * bell)
            # Iconic JRPG arched concave foot cut so mast trunk & deck peek beneath the sail belly!
            foot_cut = -7.0 * bell * (v ** 1.6)
            sy = int(round(main_yard_y + 1.0 + v * sail_drop + wind_dy + foot_cut))
            if 18 <= sy <= H - 11:
                sail_buf[(sx, sy)] = (u, v)
    SAIL.fill_mesh_pinholes(sail_buf)

    for (sx, sy), (u, v) in sail_buf.items():
        is_edge = (
            (sx - 1, sy) not in sail_buf
            or (sx + 1, sy) not in sail_buf
            or (sx, sy - 1) not in sail_buf
            or (sx, sy + 1) not in sail_buf
        )
        is_trim = (
            not is_edge
            and (
                (sx - 2, sy) not in sail_buf
                or (sx + 2, sy) not in sail_buf
                or (sx, sy + 2) not in sail_buf
            )
        )
        if is_edge:
            c.p(sx, sy, ch[5] if v > 0.90 else ink[0])
        elif is_trim:
            c.p(sx, sy, rd[3] if u > 0.35 else rd[2])
        elif v < 0.07:
            c.p(sx, sy, ink[0] if v < 0.035 else kr[1])
        else:
            seam = any(abs(u - k / 6.0) < 0.010 for k in range(1, 6))
            lu = 1.0 - ((u - 0.46) / 0.56) ** 2
            lv = 1.0 - ((v - (0.38 if is_north else 0.50)) / 0.58) ** 2
            lit = max(0.0, lu) * max(0.0, lv)
            if seam:
                c.p(sx, sy, kr[2] if lit > 0.42 else kr[1])
            elif lit > 0.84:
                c.p(sx, sy, kr[5])
            elif lit > 0.60:
                c.p(sx, sy, kr[4])
            elif lit > 0.36:
                c.p(sx, sy, kr[3])
            elif lit > 0.16:
                c.p(sx, sy, kr[2])
            else:
                c.p(sx, sy, kr[1])

    # Authentic `SAIL.stamp_jolly_roger_emblem` (crimson pirate bandana skull & crossed cutlasses!)
    ey = main_yard_y + (12 if is_north else 22) if not fore else main_yard_y + (10 if is_north else 17)
    if not fore:
        SAIL.stamp_jolly_roger_emblem(c, cx, ey)
    else:
        # Foremast crossed gleaming sabers + crimson medallion
        for s in range(-9, 10):
            c.p(cx + s, ey + int(round(s * 0.58)), wh[5] if abs(s) < 7 else yl[4])
            c.p(cx + s, ey + int(round(s * 0.58)) + 1, ink[0])
            c.p(cx + s, ey - int(round(s * 0.58)), wh[5] if abs(s) < 7 else yl[4])
            c.p(cx + s, ey - int(round(s * 0.58)) + 1, ink[0])
        c.ellipse(cx, ey, 3.0, 2.5, rd[3])
        c.p(cx, ey, yl[5])

    # Tapered main oak yardarm with iron bands & brass yard tips (drawn over sail head!)
    SAIL.draw_angled_yardarm(c, cx - main_half - 2, main_yard_y, cx + main_half + 2, main_yard_y, thick=4)

    # Taut cream clewline sheets tying lower sail corners inward to mast fife rail
    clew_y = main_yard_y + int(sail_drop) - (5 if is_north else 0)
    c.line(cx - main_half + 2, min(H - 12, clew_y), cx - 7, base_y - 3, cr[2], 1)
    c.line(cx + main_half - 2, min(H - 12, clew_y), cx + 7, base_y - 3, cr[2], 1)

    # 5) Ribbed Oak Crow's Nest + Streaming Swallowtail Crimson Masthead Pennant!
    c.ellipse(cx, nest_y, 11.0 if not fore else 9.0, 4.5, dw[0])
    c.ellipse(cx, nest_y - 1, 9.5 if not fore else 7.5, 3.5, cd[5])
    c.ellipse(cx, nest_y - 1, 7.0 if not fore else 5.2, 2.2, dw[2])
    for rx in range(cx - 8, cx + 9, 4):
        c.p(rx, nest_y + 1, ch[5])
    for dx in range(1, 26):
        wy = 4 + int(round(math.sin(dx * 0.36) * 1.5))
        ph = max(1, 5 - dx // 6)
        for dy in range(ph):
            if dx > 21 and dy == ph // 2:
                continue  # swallowtail fork!
            c.p(cx + dx, wy + dy, rd[4] if dy == 0 else (rd[3] if dy == 1 else rd[1]))
    c.p(cx, 3, yl[5])
    c.p(cx, 4, ch[6])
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
