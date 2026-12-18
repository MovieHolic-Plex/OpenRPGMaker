#!/usr/bin/env python3
"""Integrated 3/4 Tall-Ship Mainmast, Foremast, Gunwale Shrouds & South Broadside Cannon v3.

Carbon Medium (`gemini-4-carbon`, `thought_level: "medium"`) procedural pixel-art
generator for OpenRPGMaker (`pirate_isles`), strictly locked to:
  `harness/building-gen/palettes/pirate-isles.json` (`pv=0`, `av=0`, `#000000=0px`).

Fixes every mast, sail, shroud, and cannon defect from v2:
  1. ZERO floating mid-deck shrouds: Both `pi-gal-mast-east` (`6x9`, `y_rel=0..8`)
     and `pi-gal-foremast-east` (`4x8`, `y_rel=1..8`) integrate the exact
     `pi-ship-bulwark-n` North Gunwale (`0px` seam!) with bolted iron chainplate
     deadeyes and taut hemp ratline shrouds angling cleanly up into the Crow's Nests.
  2. Towering Tall-Ship Scale: Mainmast rises 3 full tiles (`48px`) and Foremast rises
     2 full tiles (`32px`) ABOVE the Waist North Bulwark out against the blue ocean
     with ribbed oak Crow's Nests, upper topsail yards, and streaming crimson pennants.
  3. Cohesive, Balanced 3/4 East-Billowing Pirate Battle Sails: Wide diagonal 3/4
     yardarms spanning BOTH Port and Starboard sides of thick coopered cedar masts,
     carrying wind-swollen charcoal & crimson-trimmed canvas emblazoned with a bold
     Skull & Crossed-Cutlasses Jolly Roger (Mainmast) and smartly reefed battle
     canvas (Foremast), arching high above the walkable deck (`ry=5..7` passable).
  4. South-Aimed Broadside Naval Cannon (`pi-gal-hull-cannon-s`, `2x4`, `y_rel=11..14`):
     Replaces sideways-pointing deck cannons with a red-lacquered 4-wheel naval gun
     carriage tucked flush against the South Gunwale whose cast-iron barrel pokes
     SOUTHWARD through a brass-lined gunwale embrasure directly above the hull gunport!
  5. South Chainplate Hull (`pi-gal-hull-chain-s`, `2x3`, `y_rel=12..14`):
     Exact `pi-ship-hull-s` upgraded with forged-iron South chainplate deadeyes.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    load_palette,
    pixel_sha256,
    verify_part_image,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bgen_galleon_hull_v2 as HULL  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "galleon-sail-east-v2"
PARTS_DIR = OUT_ROOT / "parts"
SHEET_PARTS_PATH = OUT_ROOT / "sheet_parts_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
R = HULL.R
Canvas = HULL.Canvas


def draw_mast_trunk(c: Canvas, cx: int, y0: int, y1: int, half_w: int) -> None:
    """Cylindrical barrel-shaded coopered cedar mast trunk with forged iron woolding bands."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]

    for y in range(y0, y1 + 1):
        is_band = ((y - y0) % 14) in (5, 6)
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            if dx in (-half_w, half_w):
                c.p(x, y, dw[0])
            elif is_band:
                c.p(x, y, st[5] if dx < 0 else (st[3] if dx == 0 else st[1]))
            elif dx <= -half_w + 2:
                c.p(x, y, cd[5] if dx == -half_w + 1 else fw[4])
            elif dx <= 0:
                c.p(x, y, cd[4])
            elif dx <= half_w - 2:
                c.p(x, y, wd[4])
            else:
                c.p(x, y, wd[2])


def draw_crows_nest_and_pennant(c: Canvas, cx: int, nest_y: int, top_y: int, large: bool = True) -> None:
    """Ribbed dark-oak Crow's Nest, topmast spire, and East-streaming crimson swallowtail pennant."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]

    # Topmast spire (`top_y .. nest_y`)
    tw = 2 if large else 1
    for y in range(top_y, nest_y + 2):
        for dx in range(-tw, tw + 1):
            if dx in (-tw, tw):
                c.p(cx + dx, y, dw[0])
            elif dx < 0:
                c.p(cx + dx, y, cd[5])
            else:
                c.p(cx + dx, y, wd[3])
    # Gilded masthead truck ball
    c.rect(cx - 1, top_y - 1, cx + 1, top_y, yl[5])
    c.p(cx, top_y - 2, dw[0])

    # Wind-whipped Crimson & Gold Swallowtail Pirate Pennant streaming East (`->`)
    plen = 28 if large else 21
    for dx in range(2, plen + 1):
        u = dx / float(plen)
        wave = int(round(1.6 * math.sin(u * math.pi * 2.3)))
        py_c = top_y + 3 + wave + int(round(u * 1.5))
        half_h = max(1, int(round((3.4 if large else 2.8) * (1.0 - 0.55 * u))))
        # Swallowtail notch at tip
        if u > 0.78:
            for sgn in (-1, 1):
                yy = py_c + sgn * max(1, half_h)
                c.p(cx + dx, yy, rd[3])
                c.p(cx + dx, yy + sgn, dw[0])
            continue
        for dy in range(-half_h - 1, half_h + 2):
            yy = py_c + dy
            if dy in (-half_h - 1, half_h + 1):
                c.p(cx + dx, yy, dw[0])
            elif dx <= 5 and dy == 0:
                c.p(cx + dx, yy, yl[5])
            elif dy == -half_h:
                c.p(cx + dx, yy, yl[4] if dx < 10 else rd[4])
            elif dy <= 0:
                c.p(cx + dx, yy, rd[3])
            else:
                c.p(cx + dx, yy, rd[1])

    # Ribbed Oak Crow's Nest Basket (`nest_y .. nest_y + 11`)
    nw = 9 if large else 7
    nh = 11 if large else 9
    # Iron trestletree corbels underneath
    c.line(cx - nw + 2, nest_y + nh, cx - 3, nest_y + nh + 4, dw[1], 2)
    c.line(cx + nw - 2, nest_y + nh, cx + 3, nest_y + nh + 4, dw[1], 2)
    for dy in range(nh):
        t = dy / float(nh - 1)
        w_cur = int(round(nw - 2.0 * t))
        yy = nest_y + dy
        for dx in range(-w_cur, w_cur + 1):
            xx = cx + dx
            if dx in (-w_cur, w_cur) or dy in (0, nh - 1):
                c.p(xx, yy, dw[0])
            elif dy == 1:
                c.p(xx, yy, cd[6] if abs(dx) < w_cur - 2 else ch[5])
            elif dy == 2:
                c.p(xx, yy, ch[5])
            elif dx % 3 == 0:
                c.p(xx, yy, wd[4] if dx < 0 else wd[3])
            else:
                c.p(xx, yy, dw[4] if dx < 0 else dw[2])


def draw_north_gunwale_shrouds(
    c: Canvas,
    *,
    y_gunwale: int,
    x_deadeye_start: int,
    n_cables: int,
    spacing: int,
    nest_cx: int,
    nest_y: int,
) -> None:
    """Forged-iron chainplate deadeye channel bolted to North Gunwale + taut ratline shrouds."""
    dw = R["darkwood"]
    st = R["steel"]
    cr = R["cream"]
    yl = R["yellow"]
    ch = R["cha"]

    # Heavy iron chainplate channel bar bolted horizontally along the North Gunwale cap
    x0 = x_deadeye_start - 3
    x1 = x_deadeye_start + (n_cables - 1) * spacing + 3
    yb = y_gunwale + 6
    c.rect(x0, yb, x1, yb + 4, dw[0])
    c.hline(x0 + 1, x1 - 1, yb + 1, st[4])
    c.hline(x0 + 1, x1 - 1, yb + 2, st[2])

    anchors: list[tuple[int, int, int, int]] = []
    for i in range(n_cables):
        ax = x_deadeye_start + i * spacing
        ay = yb
        # Iron chainplate strap down inner/outer bulwark + round deadeye block
        c.rect(ax - 1, yb - 2, ax + 1, yb + 9, dw[0])
        c.vline(ax, yb + 3, yb + 8, st[3])
        c.rect(ax - 1, yb - 1, ax + 1, yb + 1, ch[5])
        c.p(ax, yb - 1, yl[4])
        tx = nest_cx - (n_cables // 2) * 2 + i * 2
        ty = nest_y
        anchors.append((ax, ay - 1, tx, ty))

    # Horizontal hemp ratline rungs between outer & inner shrouds first
    left_a = anchors[0]
    right_a = anchors[-1]
    y_bot = left_a[1] - 3
    y_top = left_a[3] + 3
    for ry in range(y_top, y_bot + 1, 4):
        u = (ry - left_a[1]) / float(left_a[3] - left_a[1])
        lx = int(round(left_a[0] + (left_a[2] - left_a[0]) * u))
        rx = int(round(right_a[0] + (right_a[2] - right_a[0]) * u))
        if lx > rx:
            lx, rx = rx, lx
        c.hline(lx, rx, ry, cr[1])

    # Taut diagonal shroud cables in front of ratlines
    for idx, (ax, ay, tx, ty) in enumerate(anchors):
        col = cr[3] if idx == 0 else cr[2]
        c.line(ax, ay, tx, ty, col, 1)


def draw_angled_yardarm(c: Canvas, x0: int, y0: int, x1: int, y1: int, thick: int = 4) -> None:
    """Tapered 3/4 diagonal oak yardarm with iron bands and brass yard-tips."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    yl = R["yellow"]

    steps = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(steps + 1):
        t = i / float(steps)
        px = int(round(x0 + (x1 - x0) * t))
        py = int(round(y0 + (y1 - y0) * t))
        edge_dist = min(t, 1.0 - t) * 2.0
        hw = max(1, int(round((thick * 0.5) * (0.45 + 0.55 * (edge_dist ** 0.5)))))
        is_band = abs(t - 0.22) < 0.025 or abs(t - 0.50) < 0.03 or abs(t - 0.78) < 0.025
        for dy in range(-hw - 1, hw + 2):
            if dy in (-hw - 1, hw + 1):
                c.p(px, py + dy, dw[0])
            elif t < 0.03 or t > 0.97:
                c.p(px, py + dy, yl[4])
            elif is_band:
                c.p(px, py + dy, st[4] if dy <= 0 else st[1])
            elif dy < 0:
                c.p(px, py + dy, cd[6])
            elif dy == 0:
                c.p(px, py + dy, fw[4])
            else:
                c.p(px, py + dy, wd[3])


def draw_fife_rail_base(c: Canvas, cx: int, y_floor: int, half_w: int) -> None:
    """Octagonal oak mast partner collar, carved mahogany fife rail, brass pins & rope coil."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]

    # Octagonal heavy oak mast step collar (`y_floor - 9 .. y_floor`)
    for dy in range(-9, 2):
        inset = 2 if dy in (-9, 1) else (1 if dy in (-8, 0) else 0)
        w = half_w + 5 - inset
        yy = y_floor + dy
        for dx in range(-w, w + 1):
            xx = cx + dx
            if dx in (-w, w) or dy in (-9, 1):
                c.p(xx, yy, dw[0])
            elif dy == -8:
                c.p(xx, yy, cd[5])
            elif dy in (-5, -4):
                c.p(xx, yy, ch[5] if abs(dx) % 3 != 0 else yl[4])
            else:
                c.p(xx, yy, wd[4] if dx < 0 else wd[2])

    # Brass belaying pins along the fife rail top (`y_floor - 11 .. y_floor - 9`)
    for bx in range(cx - half_w - 2, cx + half_w + 3, 3):
        c.p(bx, y_floor - 11, yl[5])
        c.p(bx, y_floor - 10, ch[5])

    # Neat coiled hemp halyard rope tucked at base (`cx + half_w + 1, y_floor - 3`)
    c.ellipse(cx + half_w + 2, y_floor - 2, 3.2, 2.2, dw[0])
    c.ellipse(cx + half_w + 2, y_floor - 2, 2.3, 1.4, cr[3])
    c.p(cx + half_w + 2, y_floor - 2, dw[2])


def stamp_jolly_roger_emblem(c: Canvas, cx: int, cy: int) -> None:
    """Crisp, iconic 3/4 East-gazing Pirate Skull & Crossed Cutlasses curved with sail belly."""
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]
    ink = R["ink"]
    yl = R["yellow"]
    rd = R["red"]

    # Crossed curved pirate cutlass blades behind the skull!
    for s in range(-11, 12):
        # Blade 1: NW -> SE
        bx1 = cx + s
        by1 = cy + int(round(s * 0.68))
        c.p(bx1, by1 - 1, ink[0])
        c.p(bx1, by1, wh[5] if s < 7 else yl[4])
        c.p(bx1, by1 + 1, cr[3] if s < 7 else yl[3])
        # Blade 2: SW -> NE (curved cutlass sweep!)
        bx2 = cx + s
        by2 = cy - int(round(s * 0.62)) + (1 if abs(s) > 7 else 0)
        c.p(bx2, by2 - 1, ink[0])
        c.p(bx2, by2, wh[5] if s > -7 else yl[4])
        c.p(bx2, by2 + 1, cr[3] if s > -7 else yl[3])
    # Brass cutlass handguards at SW & NW hilts
    c.rect(cx - 10, cy + 5, cx - 8, cy + 7, yl[4])
    c.rect(cx + 8, cy + 5, cx + 10, cy + 7, yl[4])

    # Bold 16-bit Cranium (`cx - 5 .. cx + 6, cy - 7 .. cy + 2`)
    c.ellipse(cx + 0.5, cy - 2.5, 6.2, 5.4, ink[0])
    c.ellipse(cx + 0.5, cy - 2.5, 5.2, 4.4, cr[4])
    c.ellipse(cx + 1.0, cy - 3.2, 3.8, 3.0, wh[6])
    # Crimson pirate bandana tied across skull brow (`cy - 6 .. cy - 4`)!
    for bx in range(cx - 4, cx + 6):
        c.p(bx, cy - 5, rd[3] if bx >= cx else rd[2])
        if abs(bx - cx) <= 3:
            c.p(bx, cy - 6, rd[4] if bx >= cx else rd[3])
    # Streaming bandana knot tail on West (`cx - 7 .. cx - 5`)
    c.p(cx - 6, cy - 5, rd[3])
    c.p(cx - 7, cy - 4, rd[2])
    c.p(cx - 6, cy - 3, rd[1])

    # Jawbone & teeth (`cx - 2 .. cx + 4, cy + 2 .. cy + 5`)
    c.rect(cx - 3, cy + 1, cx + 4, cy + 5, ink[0])
    c.rect(cx - 2, cy + 1, cx + 3, cy + 4, cr[4])
    for tx in (cx - 1, cx + 1, cx + 3):
        c.p(tx, cy + 3, wh[6])
        c.p(tx - 1, cy + 4, kr[1])

    # Fierce angled 3/4 eye sockets & nasal cavity (facing East ->)
    c.rect(cx - 2, cy - 2, cx - 1, cy, ink[0])
    c.rect(cx + 2, cy - 2, cx + 4, cy, ink[0])
    c.p(cx + 1, cy + 1, ink[0])


def fill_mesh_pinholes(buf: dict[tuple[int, int], tuple[float, float]]) -> None:
    """Close any 1px integer-rounding pinholes inside a parametric sail buffer."""
    for _ in range(2):
        xs = [p[0] for p in buf]
        ys = [p[1] for p in buf]
        if not xs:
            return
        added: dict[tuple[int, int], tuple[float, float]] = {}
        for y in range(min(ys), max(ys) + 1):
            for x in range(min(xs), max(xs) + 1):
                if (x, y) in buf:
                    continue
                nbrs = [
                    buf[p]
                    for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if p in buf
                ]
                if len(nbrs) >= 3:
                    added[(x, y)] = (
                        sum(n[0] for n in nbrs) / len(nbrs),
                        sum(n[1] for n in nbrs) / len(nbrs),
                    )
        buf.update(added)


def build_mainmast_east() -> Canvas:
    """`pi-gal-mast-east.png` (`96x144`, `6x9` tiles, placed at `y_rel = 0..8`)."""
    W, H = 96, 144
    c = Canvas(W, H)
    kr = R["kuro"]
    ap = R["asphalt"]
    ink = R["ink"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]
    dw = R["darkwood"]

    CX = 46  # Mast trunk center X (`rx = 2..3`)

    # 1) Exact Waist North Gunwale (`pi-ship-bulwark-n` 3x tiled across `x=0..95, y=48..79`)!
    for x in range(W):
        for ly in range(32):
            px = HULL.bulwark_n_px(x, ly)
            if px[3] == 255:
                c.p(x, 48 + ly, px)

    # 2) Upper Topsail Billowing Charcoal/Crimson Belly (`y=25..47`, behind upper yard & mast!)
    for y in range(25, 47):
        v = (y - 25) / 21.0
        bulge_e = int(round(7.0 * math.sin(v * math.pi)))
        x_l = int(round(24 - 2 * v + bulge_e * 0.4))
        x_r = int(round(68 + 4 * v + bulge_e))
        y_arch = int(round(3.5 * math.sin(((0.5) * math.pi))))
        for x in range(x_l, x_r + 1):
            u = (x - x_l) / max(1.0, float(x_r - x_l))
            foot_cut = 46 - int(round(4.0 * math.sin(u * math.pi)))
            if y > foot_cut:
                continue
            if x in (x_l, x_r) or y == foot_cut:
                c.p(x, y, ink[0])
            elif x in (x_l + 1, x_r - 1) or y == foot_cut - 1:
                c.p(x, y, rd[2] if u < 0.7 else rd[3])
            elif v < 0.14:
                c.p(x, y, ink[1])
            else:
                # Smooth cylindrical East-billowing highlight
                lit = math.sin(u * math.pi) * (0.4 + 0.6 * math.sin(v * math.pi))
                if int(round(u * 5)) != int(round((u - 0.025) * 5)):
                    c.p(x, y, ap[1])
                elif lit > 0.68:
                    c.p(x, y, kr[4])
                elif lit > 0.42:
                    c.p(x, y, kr[3])
                else:
                    c.p(x, y, kr[2])

    # 3) Port-side (NW, behind mast) Main Battle Sail Wing (`x=11..46, y=45..104`)
    # Drawn BEFORE the mast trunk so the mast trunk cleanly overlaps the port wing in 3/4 depth!
    # Main yardarm runs from `(10, 44)` (Port NW) to `(84, 60)` (Starboard SE)!
    def yard_y(x: float) -> float:
        return 44.0 + (x - 10.0) * (16.0 / 74.0)

    # Full Main Sail surface (`u in 0..1` along yardarm, `v in 0..1` down sail drop):
    # First paint Port side (`x < CX`), then Mast Trunk & North Shrouds, then Starboard Belly (`x >= CX - 10`)!
    def paint_mainsail_half(port_only: bool) -> None:
        for iy in range(44, 118):
            for ix in range(8, 93):
                # Invert billowing projection to find (u, v):
                # Approximate yardarm u from ix after removing Eastward wind bulge!
                # Let's iterate forward or solve cleanly via scanline polygon grid!
                pass

    # Clean parametric mesh rasterizer for the wind-swollen 3/4 Main Battle Sail:
    sail_buf: dict[tuple[int, int], tuple[float, float]] = {}
    for iv in range(111):
        v = iv / 110.0
        wind_dx = 11.5 * math.sin(v * math.pi * 0.92)
        wind_dy = 2.5 * math.sin(v * math.pi)
        for iu in range(141):
            u = iu / 140.0
            base_x = 13.0 + 70.0 * u
            top_y = yard_y(base_x) + 2.0
            drop = (49.0 + 7.0 * u) - 8.5 * math.sin(u * math.pi)
            sx = int(round(base_x + wind_dx * (0.45 + 0.55 * math.sin(u * math.pi * 0.85 + 0.2))))
            sy = int(round(top_y + v * drop + wind_dy * math.sin(u * math.pi)))
            sail_buf[(sx, sy)] = (u, v)
    fill_mesh_pinholes(sail_buf)

    def render_sail_pixels(x_min: int, x_max: int) -> None:
        for (sx, sy), (u, v) in sail_buf.items():
            if not (x_min <= sx <= x_max):
                continue
            is_edge = (
                (sx - 1, sy) not in sail_buf
                or (sx + 1, sy) not in sail_buf
                or (sx, sy - 1) not in sail_buf
                or (sx, sy + 1) not in sail_buf
            )
            is_inner_trim = (
                not is_edge
                and (
                    (sx - 2, sy) not in sail_buf
                    or (sx + 2, sy) not in sail_buf
                    or (sx, sy + 2) not in sail_buf
                )
            )
            if is_edge:
                c.p(sx, sy, ch[5] if v > 0.92 else ink[0])
            elif is_inner_trim:
                c.p(sx, sy, rd[3] if u > 0.45 else rd[1])
            elif v < 0.08:
                c.p(sx, sy, ink[0] if v < 0.04 else kr[1])
            else:
                seam = any(abs(u - k / 6.0) < 0.009 for k in range(1, 6))
                lu = 1.0 - ((u - 0.64) / 0.52) ** 2
                lv = 1.0 - ((v - 0.45) / 0.58) ** 2
                lit = max(0.0, lu) * max(0.0, lv)
                if seam:
                    c.p(sx, sy, kr[2] if lit > 0.45 else kr[1])
                elif lit > 0.72:
                    c.p(sx, sy, kr[5] if (sx + sy) % 3 == 0 else kr[4])
                elif lit > 0.44:
                    c.p(sx, sy, kr[3])
                elif lit > 0.18:
                    c.p(sx, sy, kr[2])
                else:
                    c.p(sx, sy, kr[1])

    # 3) Taut North Gunwale Deadeye Chainplates & Ratline Shrouds FIRST (behind foreground sail!)
    draw_north_gunwale_shrouds(
        c,
        y_gunwale=48,
        x_deadeye_start=6,
        n_cables=5,
        spacing=4,
        nest_cx=CX - 2,
        nest_y=29,
    )
    # Starboard/East stay lines anchored 100% onto Mainmast's own East North Gunwale (`y=53`, zero sky stubs!)
    c.line(CX + 2, 22, 89, 53, cr[2], 1)
    c.line(CX + 2, 27, 79, 53, cr[3], 1)

    # 4) Render Port side of sail (in front of distant North Gunwale, behind mast trunk: `x <= CX`)
    render_sail_pixels(0, CX)

    # 5) Mainmast Coopered Cedar Trunk (`y=29..136`) & Fife Rail Base (`y=140`)
    draw_mast_trunk(c, CX, 29, 136, half_w=5)
    draw_fife_rail_base(c, CX, 140, half_w=5)

    # 6) Render Foreground Wind-Swollen Starboard Sail Belly (`x >= CX - 6`, billowing in front of mast!)
    render_sail_pixels(CX - 6, W - 1)

    # 7) Bold 3/4 Skull & Crossed-Cutlasses Jolly Roger centered on the sunlit sail belly!
    stamp_jolly_roger_emblem(c, 59, 80)

    # 8) Upper Topsail Yardarm (`(22, 24) -> (70, 33)`) & Wide Main Yardarm (`(10, 44) -> (84, 60)`)
    draw_angled_yardarm(c, 22, 24, 70, 33, thick=3)
    draw_angled_yardarm(c, 10, 44, 84, 60, thick=4)
    # Yardarm lifts from Crow's Nest (`CX, 28`) to Main Yard tips
    c.line(CX - 2, 29, 13, 44, cr[2], 1)
    c.line(CX + 2, 29, 81, 59, cr[3], 1)
    # Taut clew sheet ropes tying sail corners cleanly to Mast Fife Rail & Gunwale (zero floating ends!)
    c.line(18, 95, 36, 128, cr[2], 1)
    c.line(88, 111, 56, 129, cr[2], 1)

    # 9) Crow's Nest, Topmast & Streaming Crimson Swallowtail Pirate Pennant (`y=3..30`)
    draw_crows_nest_and_pennant(c, CX, nest_y=19, top_y=4, large=True)

    return c


def build_foremast_east() -> Canvas:
    """`pi-gal-foremast-east.png` (`64x128`, `4x8` tiles, placed at `y_rel = 1..8`)."""
    W, H = 64, 128
    c = Canvas(W, H)
    kr = R["kuro"]
    ink = R["ink"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]

    CX = 31  # Foremast trunk center (`rx = 1..2`)

    # 1) Exact Waist North Gunwale (`pi-ship-bulwark-n` 2x tiled across `x=0..63, y=32..63`)!
    for x in range(W):
        for ly in range(32):
            px = HULL.bulwark_n_px(x, ly)
            if px[3] == 255:
                c.p(x, 32 + ly, px)

    # 2) Half-Reefed Wind-Filled Charcoal & Crimson Fore-Topsail Mesh (`y=34..92`)
    def fore_yard_y(x: float) -> float:
        return 33.0 + (x - 6.0) * (12.0 / 50.0)

    sail_buf: dict[tuple[int, int], tuple[float, float]] = {}
    for iv in range(81):
        v = iv / 80.0
        wind_dx = 8.5 * math.sin(v * math.pi * 0.92)
        for iu in range(101):
            u = iu / 100.0
            base_x = 9.0 + 45.0 * u
            top_y = fore_yard_y(base_x) + 3.0
            drop = (35.0 + 5.0 * u) - 6.5 * math.sin(u * math.pi)
            sx = int(round(base_x + wind_dx * (0.45 + 0.55 * math.sin(u * math.pi * 0.85 + 0.2))))
            sy = int(round(top_y + v * drop))
            sail_buf[(sx, sy)] = (u, v)
    fill_mesh_pinholes(sail_buf)

    def render_foresail(x_min: int, x_max: int) -> None:
        for (sx, sy), (u, v) in sail_buf.items():
            if not (x_min <= sx <= x_max):
                continue
            is_edge = (
                (sx - 1, sy) not in sail_buf
                or (sx + 1, sy) not in sail_buf
                or (sx, sy - 1) not in sail_buf
                or (sx, sy + 1) not in sail_buf
            )
            is_trim = (
                not is_edge
                and ((sx - 2, sy) not in sail_buf or (sx + 2, sy) not in sail_buf or (sx, sy + 2) not in sail_buf)
            )
            if is_edge:
                c.p(sx, sy, ch[5] if v > 0.90 else ink[0])
            elif is_trim:
                c.p(sx, sy, rd[3] if u > 0.45 else rd[1])
            elif v < 0.10:
                c.p(sx, sy, ink[0] if v < 0.05 else kr[1])
            else:
                seam = any(abs(u - k / 4.0) < 0.012 for k in range(1, 4))
                lu = 1.0 - ((u - 0.62) / 0.54) ** 2
                lv = 1.0 - ((v - 0.46) / 0.58) ** 2
                lit = max(0.0, lu) * max(0.0, lv)
                if seam:
                    c.p(sx, sy, kr[2] if lit > 0.4 else kr[1])
                elif lit > 0.68:
                    c.p(sx, sy, kr[4])
                elif lit > 0.36:
                    c.p(sx, sy, kr[3])
                else:
                    c.p(sx, sy, kr[2])

    # 3) Taut North Gunwale Fore-Chainplate Deadeyes & Ratline Shrouds FIRST (behind foreground sail!)
    draw_north_gunwale_shrouds(
        c,
        y_gunwale=32,
        x_deadeye_start=4,
        n_cables=4,
        spacing=4,
        nest_cx=CX - 2,
        nest_y=23,
    )
    # Forward Forestay cables anchored cleanly onto East North Gunwale (`y=37`, zero sky stubs!)
    c.line(CX + 2, 16, 59, 37, cr[3], 1)
    c.line(CX + 2, 22, 51, 37, cr[2], 1)

    # Upper Fore-Topsail furled/billowing roll above main fore-yard (`y=20..31`)
    for uy in range(21, 31):
        v_u = (uy - 21) / 9.0
        xl_u = 16 + int(round(v_u * 2))
        xr_u = 47 + int(round(4.0 * math.sin(v_u * math.pi)))
        for ux in range(xl_u, xr_u + 1):
            if ux in (xl_u, xr_u) or uy == 30:
                c.p(ux, uy, ink[0])
            elif uy == 29 or ux == xr_u - 1:
                c.p(ux, uy, rd[2])
            else:
                c.p(ux, uy, kr[3] if ux > CX else kr[2])

    render_foresail(0, CX)

    # 4) Foremast Coopered Cedar Trunk (`y=22..120`) & Fife Rail Base (`y=124`)
    draw_mast_trunk(c, CX, 22, 120, half_w=4)
    draw_fife_rail_base(c, CX, 124, half_w=4)

    # 5) Foreground Starboard Fore-Topsail Belly + Crossed-Cutlass/Bone Emblem + Reef-Point Ties
    render_foresail(CX - 5, W - 1)
    # Crisp crossed-bones emblem on sunlit starboard fore-sail belly (`cx=40, cy=61`)
    wh = R["white"]
    for s in range(-6, 7):
        c.p(40 + s, 61 + int(round(s * 0.6)), wh[5])
        c.p(40 + s, 62 + int(round(s * 0.6)), cr[3])
        c.p(40 + s, 61 - int(round(s * 0.55)), wh[5])
        c.p(40 + s, 62 - int(round(s * 0.55)), cr[3])
    c.rect(39, 60, 41, 62, wh[6])

    # Crisp wind-whipped hemp reef-point ties across upper belly
    for k in range(1, 5):
        u_rp = k / 5.0
        rx0 = int(round(13 + 42 * u_rp))
        ry0 = int(round(fore_yard_y(rx0) + 10))
        c.p(rx0, ry0, yl[4])
        c.p(rx0 + 1, ry0, cr[4])

    # Upper Fore-Yardarm (`(14, 19) -> (47, 26)`) & Main Fore-Yardarm (`(5, 32) -> (57, 45)`)
    draw_angled_yardarm(c, 14, 19, 47, 26, thick=2)
    draw_angled_yardarm(c, 5, 32, 57, 45, thick=3)
    for k in range(4, 48, 8):
        gx = 7 + k
        gy = int(round(fore_yard_y(gx))) + 2
        c.vline(gx, gy - 1, gy + 2, yl[4])
    c.line(CX - 1, 22, 8, 32, cr[2], 1)
    c.line(CX + 1, 22, 54, 44, cr[3], 1)
    # Taut clew sheets down to Fore-Fife Rail
    c.line(12, 71, 24, 113, cr[2], 1)
    c.line(58, 84, 39, 114, cr[2], 1)

    # 6) Fore Crow's Nest, Fore-Topmast & Streaming Crimson Pennant
    draw_crows_nest_and_pennant(c, CX, nest_y=14, top_y=3, large=False)

    return c


def build_hull_cannon_s() -> Canvas:
    """`pi-gal-hull-cannon-s.png` (`32x64`, `2x4`, `y_rel=11..14`, `upper` `SOLID`).

    `y = 0..15` (`y_rel = 11`): 3/4 South-Aimed Naval Broadside Cannon Carriage on deck!
    `y = 16..63` (`y_rel = 12..14`): Exact `pi-ship-hull-s` with carved gunwale embrasure
    through which the cast-iron cannon barrel projects SOUTHWARD out to sea!
    """
    c = Canvas(32, 64)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    cr = R["cream"]

    # 1) Exact `pi-ship-hull-s` on `y = 16..63` (`0px` seam left & right!)
    for x in range(32):
        for ly in range(48):
            px = HULL.hull_s_px(x, ly)
            if px[3] == 255:
                c.p(x, 16 + ly, px)

    # 2) Deck Breeching Tackle Ropes & Ringbolts (`y=11..17`)
    c.rect(4, 15, 6, 17, dw[0])
    c.p(5, 16, yl[4])
    c.rect(21, 15, 23, 17, dw[0])
    c.p(22, 16, yl[4])
    c.line(5, 16, 10, 8, cr[3], 1)
    c.line(22, 16, 17, 8, cr[2], 1)

    # 3) Neat Deck Shot Rack with 3 Iron Cannonballs (`x=24..30, y=9..15`)
    c.rect(24, 11, 30, 15, dw[0])
    c.rect(25, 12, 29, 14, wd[4])
    for bx, by in ((26, 11), (28, 11), (27, 9)):
        c.rect(bx - 1, by, bx + 1, by + 1, dw[0])
        c.p(bx, by, st[4])
        c.p(bx + 1, by + 1, st[2])

    # 4) Red-Lacquered Stepped Oak 4-Wheel Naval Gun Carriage (`x=8..19, y=4..17`)
    # Cast shadow on deck planks
    c.rect(7, 6, 20, 16, dw[1])
    # 4 Wooden Trucks (wheels) at corners
    for wx, wy in ((7, 6), (19, 6), (7, 13), (19, 13)):
        c.rect(wx, wy, wx + 1, wy + 3, dw[0])
        c.p(wx, wy + 1, ch[5])
        c.p(wx + 1, wy + 2, yl[4])
    # Stepped Crimson-Lacquered Oak Cheeks (`x=9..18, y=5..16`)
    c.rect(9, 5, 18, 16, dw[0])
    c.rect(10, 6, 11, 15, rd[3])
    c.rect(16, 6, 17, 15, rd[2])
    c.rect(12, 6, 15, 14, rd[1])
    c.hline(10, 17, 6, yl[4])  # Brass trunnion capsquares!

    # 5) Carved Brass-Edged Gunport Embrasure Notch in South Gunwale (`x=10..17, y=18..26`)
    c.rect(10, 18, 17, 26, dw[0])
    c.vline(10, 18, 25, ch[5])
    c.vline(17, 18, 25, ch[5])

    # 6) Heavy Cast-Iron Broadside Cannon Barrel Aimed SOUTH (`x=11..16, y=2..30`)!
    # Breech cascabel knob at North (`y=2..4`)
    c.rect(13, 2, 14, 4, dw[0])
    c.p(13, 2, yl[4])
    c.p(14, 3, ch[5])
    # Tapered cylindrical cast-iron barrel (`y=4..29`) poking over & beyond the South Rail!
    for by in range(4, 30):
        is_ring = by in (5, 12, 20, 27, 28)
        hw = 3 if (by <= 13 or by in (27, 28)) else 2
        for bx in range(14 - hw, 14 + hw):
            if bx in (14 - hw, 14 + hw - 1) or by == 29:
                c.p(bx, by, dw[0])
            elif is_ring:
                c.p(bx, by, yl[4] if (by == 5 and bx == 12) else (st[5] if bx <= 13 else st[2]))
            elif bx <= 12:
                c.p(bx, by, st[4])
            elif bx == 13:
                c.p(bx, by, st[5] if by % 3 != 0 else st[4])
            else:
                c.p(bx, by, st[2] if bx == 14 else st[1])
    # Dark bore shadow at South muzzle tip (`y=29..30`)
    c.rect(12, 29, 15, 30, dw[0])
    c.rect(13, 29, 14, 29, st[0])

    return c


def build_hull_chain_s() -> Canvas:
    """`pi-gal-hull-chain-s.png` (`32x48`, `2x3`, `y_rel=12..14`, `upper` `SOLID`).

    Exact `pi-ship-hull-s` upgraded with bolted forged-iron South chainplate deadeyes
    and iron hull straps directly opposite the Mainmast and Foremast!
    """
    c = Canvas(32, 48)
    dw = R["darkwood"]
    st = R["steel"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]

    for x in range(32):
        for y in range(48):
            px = HULL.hull_s_px(x, y)
            if px[3] == 255:
                c.p(x, y, px)

    # Heavy iron channel ledge along South Gunwale (`x=2..29, y=10..13`)
    c.rect(2, 10, 29, 13, st[1])
    c.hline(3, 28, 11, st[4])
    c.hline(3, 28, 12, st[2])

    # 4 Forged-Iron Chainplates & Deadeyes (`x=5, 11, 20, 26`) avoiding center gunport!
    for cx_d in (5, 11, 20, 26):
        # Round deadeye block on rail + taut lanyard triangles
        c.rect(cx_d - 1, 5, cx_d + 1, 9, dw[1])
        c.rect(cx_d - 1, 6, cx_d, 8, ch[5])
        c.p(cx_d, 6, yl[4])
        c.p(cx_d, 4, cr[3])
        c.p(cx_d, 5, cr[2])
        # Forged iron strap bolted down exterior hull strakes (`y=14..29`)
        c.rect(cx_d - 1, 14, cx_d + 1, 28, st[1])
        c.vline(cx_d, 14, 28, st[3])
        c.p(cx_d, 18, st[5])
        c.p(cx_d, 26, st[5])

    return c


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    mast = build_mainmast_east()
    foremast = build_foremast_east()
    cannon_s = build_hull_cannon_s()
    chain_s = build_hull_chain_s()

    parts: list[tuple[str, Canvas]] = [
        ("pi-gal-mast-east", mast),
        ("pi-gal-foremast-east", foremast),
        ("pi-gal-hull-cannon-s", cannon_s),
        ("pi-gal-hull-chain-s", chain_s),
    ]

    manifest_items = []
    for name, cv in parts:
        out_p = cv.save(PARTS_DIR / f"{name}.png")
        im = Image.open(out_p).convert("RGBA")
        v = verify_part_image(out_p, pal)
        assert v.palette_violations == 0, f"{name}: pv={v.palette_violations}"
        assert v.alpha_violations == 0, f"{name}: av={v.alpha_violations}"
        assert v.pure_black_pixels == 0, f"{name}: pure_black={v.pure_black_pixels}"
        assert v.ok, f"{name}: {v.errors}"
        sha = pixel_sha256(im)
        manifest_items.append({
            "id": name,
            "size": [im.width, im.height],
            "sha256": sha,
            "pv": v.palette_violations,
            "av": v.alpha_violations,
            "black": v.pure_black_pixels,
            "dark0": round(v.interior_dark0_ratio, 4),
        })
        print(
            f"[sail-v3] {name:24s} {im.width:3d}x{im.height:<3d} "
            f"pv=0 av=0 black=0 dark0={v.interior_dark0_ratio:.3f} sha={sha[:12]}"
        )

    (OUT_ROOT / "manifest.json").write_text(
        json.dumps({"version": 3, "parts": manifest_items}, indent=2) + "\n",
        encoding="utf-8",
    )

    # 3x QA sheet showing Mainmast, Foremast, South Cannon & South Chainplate over ocean + deck
    prev = Image.new("RGBA", (240, 176), (23, 90, 140, 255))
    for ty in range(64, 168):
        for tx in range(8, 224):
            prev.putpixel((tx, ty), HULL.deck_px(tx, ty))
    prev.alpha_composite(mast.to_image(), (12, 12))
    prev.alpha_composite(foremast.to_image(), (116, 28))
    prev.alpha_composite(cannon_s.to_image(), (188, 32))
    prev.alpha_composite(chain_s.to_image(), (188, 112))
    HULL.scale_nn(prev, 3).save(SHEET_PARTS_PATH)
    print(f"[sail-v3] wrote preview -> {SHEET_PARTS_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
