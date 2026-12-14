"""Shared OPRN v5 + Derek Yu v3.1 3/4 pixel-art craft helpers for FM06 Pastoral Town Life."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
if str(REPO_ROOT / "harness/object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import (  # noqa: E402
    MaterialCanvas,
    PaletteRamps,
    h32,
    rnd,
    tex_brick,
    tex_cluster,
    tex_plank,
)

T = 16


def new_canvas(w_tiles: int, h_tiles: int, palette_path: Path) -> MaterialCanvas:
    ramps = PaletteRamps.from_json(palette_path)
    return MaterialCanvas(w_tiles * T, h_tiles * T, ramps)


def grounded_shadow(c: MaterialCanvas, x0: int, y0: int, w: int, h: int = 2) -> None:
    """Organic 2-tone contact shadow on empty ground pixels (zero flat bars, zero #000000)."""
    for dy in range(h):
        ins = 1 if (dy == h - 1 and w >= 5) else 0
        for dx in range(ins, max(ins, w - ins)):
            px, py = x0 + dx, y0 + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge = dx < ins + 2 or dx >= w - ins - 2 or dy == h - 1
                mat, tone = (
                    ("pavement", 1 if (dx + dy) % 3 == 0 else 0)
                    if edge
                    else ("ink", 1 if (dx // 2 + dy) % 2 == 0 else 0)
                )
                c.P(px, py, mat, tone)


def stone_plinth(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "stone",
    seed: int = 1,
) -> None:
    """3/4 river-stone plinth / hearth slab with visible top plane and masonry joints."""
    n = c.ramp_len(mat)
    c.box3(x, y, w, top_h, front_h, mat, tt=min(n - 2, 5), ft=min(n - 3, 3), seed=seed)
    for vx in range(x + 4, x + w - 3, 5):
        for dy in range(1, max(1, front_h - 1)):
            c.P(vx, y + top_h + dy, mat, 1)


def river_stone_dome_34(
    c: MaterialCanvas,
    cx: int,
    base_y: int,
    rx: int,
    ry_top: int,
    dome_h: int,
    *,
    mat: str = "stone",
    seed: int = 17,
) -> None:
    """3/4 domed river-stone bread oven chamber with broad visible top surface & cobble courses."""
    n = c.ramp_len(mat)
    # Build dome from top down to elliptical base at base_y
    for py in range(base_y - dome_h, base_y + ry_top + 1):
        # Normalized height from base (0 at base_y, 1 at apex)
        if py <= base_y:
            u = (base_y - py) / max(1.0, float(dome_h))
            cur_rx = max(3, int(round(rx * math.sqrt(max(0.06, 1.0 - (u ** 1.85) * 0.88)))))
        else:
            v = (py - base_y) / max(1.0, float(ry_top))
            if v > 1.0:
                continue
            cur_rx = max(2, int(round(rx * math.sqrt(max(0.0, 1.0 - v * v)))))
            u = -0.15 * v
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            nx = dx / max(1.0, float(cur_rx))
            # 45-deg top-left normal lighting so broad top plane reads clearly in 3/4
            lit = (-nx * 0.48) + (u * 0.72)
            base_t = n - 2 if lit > 0.45 else (n - 3 if lit > 0.12 else (n - 4 if lit > -0.22 else 2))
            # Staggered river-stone cobble joints (4x3 masonry blocks)
            row = (py - (base_y - dome_h)) // 3
            xs = px + (3 if row % 2 == 1 else 0)
            if (py - (base_y - dome_h)) % 3 == 2 or (xs % 6 == 0 and abs(dx) < cur_rx - 1):
                t = max(1, base_t - 2)
            else:
                _, t = tex_cluster(px, py, mat, base_t, s=seed + row, scale=2, amt=0.24)
            c.P(px, py, mat, max(1, min(n - 1, t)))


def oak_barrel_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    body_h: int,
    *,
    stave_mat: str = "wood",
    hoop_mat: str = "steel",
    lid_mat: str | None = "cedar",
    open_fill: str | None = None,
    seed: int = 5,
) -> None:
    """Canonical 3/4 oak stave barrel / churn / vat / wash-tub with generous elliptical top plane."""
    sn = c.ramp_len(stave_mat)
    hn = c.ramp_len(hoop_mat)
    ry = max(2, ry)
    hoop_rows = {max(2, ry + 1), max(ry + 2, body_h - 2)} if body_h >= 6 else {ry + 1}

    for dy in range(body_h + ry + 1):
        py = cy + dy
        u = min(1.0, max(0.0, dy / max(1.0, float(body_h))))
        bulge = 1.0 + (0.12 * math.sin(u * math.pi) if body_h >= 7 else 0.0)
        cur_rx = max(2, int(round(rx * bulge)))
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            nx = dx / max(1.0, float(cur_rx))
            curve_y = int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            bot_y = cy + body_h + curve_y
            if py > bot_y:
                continue
            on_hoop = (dy - curve_y // 2) in hoop_rows
            if on_hoop:
                ht = hn - 2 if nx < -0.25 else (hn - 3 if nx < 0.3 else max(1, hn - 5))
                c.P(px, py, hoop_mat, ht)
            else:
                base_t = sn - 2 if nx < -0.3 else (sn - 3 if nx < 0.25 else max(1, sn - 5))
                # Vertical stave seam every 3px
                if abs(dx) < cur_rx and (dx + rx) % 3 == 0:
                    base_t = max(1, base_t - 1)
                _, ct = tex_cluster(px, py, stave_mat, base_t, s=seed, scale=2, amt=0.18)
                c.P(px, py, stave_mat, max(1, min(sn - 1, ct)))

    # 3/4 Elliptical top face (vital for 3/4 top-down readability!)
    lm = lid_mat or stave_mat
    ln = c.ramp_len(lm)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d <= 1.05:
                px, py = cx + dx, cy + dy
                if d >= 0.72:
                    # Top wooden chime rim
                    rt = min(sn - 1, sn - 1 if dy > 0 and dx < rx // 2 else sn - 3)
                    c.P(px, py, stave_mat, rt)
                elif open_fill == "water":
                    c.P(px, py, "teal" if (dx + dy) % 3 == 0 else "blue", 4 if dx <= 0 else 3)
                elif open_fill == "apples":
                    am = "red" if (dx + dy) % 2 == 0 else "maple"
                    c.P(px, py, am, 4 if dy <= 0 else 3)
                elif open_fill == "jam":
                    c.P(px, py, "red" if (dx + dy) % 3 != 0 else "pink", 3 if dx > 0 else 4)
                elif open_fill == "milk":
                    c.P(px, py, "white", 6 if dx <= 0 else 5)
                else:
                    # Closed planked wooden barrel head
                    seam = (dy == 0 and ry >= 2)
                    c.P(px, py, lm, max(2, ln - 3 if seam else (ln - 1 if dx < 0 and dy <= 0 else ln - 2)))


def oak_trough_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    wood_mat: str = "wood",
    rim_mat: str = "cedar",
    fill: str = "water",
    seed: int = 13,
) -> None:
    """3/4 rectangular open trough / feeder / flowerbox with 5-7px visible top plane & thick rim."""
    top_h = max(5, top_h)
    wn = c.ramp_len(wood_mat)
    rn = c.ramp_len(rim_mat)
    c.box3(x, y, w, top_h, front_h, wood_mat, tt=min(wn - 2, 5), ft=min(wn - 3, 3), seed=seed)
    # Thick 3/4 rim framing top opening
    c.HL(x, y, w, rim_mat, min(rn - 2, 4))
    c.HL(x, y + top_h - 1, w, rim_mat, rn - 1)
    c.VL(x, y, top_h, rim_mat, min(rn - 2, 5))
    c.VL(x + 1, y, top_h, rim_mat, min(rn - 2, 5))
    c.VL(x + w - 2, y, top_h, rim_mat, max(2, rn - 3))
    c.VL(x + w - 1, y, top_h, rim_mat, max(2, rn - 4))

    # Recessed interior fill inside (x+2 .. x+w-3, y+1 .. y+top_h-2)
    ix0, iy0 = x + 2, y + 1
    iw, ih = max(1, w - 4), max(2, top_h - 2)
    for dy in range(ih):
        for dx in range(iw):
            px, py = ix0 + dx, iy0 + dy
            if dy == 0:
                # Inner back wall shadow under rim
                if fill == "water":
                    c.P(px, py, "blue", 2)
                elif fill == "soil":
                    c.P(px, py, "soil", 1)
                elif fill == "grain":
                    c.P(px, py, "yellow", 2)
                else:
                    c.P(px, py, "straw", 2)
            else:
                if fill == "water":
                    rip = (dx // 2 + dy + seed) % 4 == 0
                    c.P(px, py, "teal" if rip else "blue", 5 if (rip and dx < iw - 2) else (4 if dy > 1 else 3))
                elif fill == "soil":
                    _, t = tex_cluster(px, py, "soil", 2, s=seed + 3, scale=2)
                    c.P(px, py, "soil", max(1, min(4, t)))
                elif fill == "grain":
                    _, t = tex_cluster(px, py, "yellow", 4, s=seed + 5, scale=2)
                    c.P(px, py, "yellow", max(2, min(5, t)))
                else:
                    _, t = tex_cluster(px, py, "straw", 4, s=seed + 7, scale=2)
                    c.P(px, py, "straw", max(2, min(5, t)))

    # Horizontal plank seam & iron corner straps on front face
    if front_h >= 5:
        c.HL(x + 1, y + top_h + front_h // 2, w - 2, wood_mat, 2)
        c.VL(x + 1, y + top_h, front_h, "steel", 3)
        c.VL(x + w - 2, y + top_h, front_h, "steel", 2)


def slatted_crate_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "cedar",
    trim: str = "wood",
    fill_a: str | None = "red",
    fill_b: str | None = "maple",
    seed: int = 23,
) -> None:
    """3/4 slatted wooden orchard crate with visible interior produce mounded in 3/4."""
    top_h = max(5, top_h)
    mn = c.ramp_len(mat)
    tn = c.ramp_len(trim)
    c.box3(x, y, w, top_h, front_h, mat, tt=min(mn - 2, 5), ft=min(mn - 3, 4), seed=seed)
    # Slatted gaps on front face
    for sy in range(y + top_h + 2, y + top_h + front_h - 1, 3):
        c.HL(x + 2, sy, max(1, w - 4), trim, 1)
    # Corner vertical cleats
    c.VL(x + 1, y + top_h, front_h, trim, min(tn - 2, 4))
    c.VL(x + w - 2, y + top_h, front_h, trim, 2)
    # Mounded harvest produce inside open top plane
    if fill_a:
        an = c.ramp_len(fill_a)
        bn = c.ramp_len(fill_b) if fill_b else an
        for py in range(y - 1, y + top_h - 1):
            for px in range(x + 2, x + w - 2):
                if py == y - 1 and (px in (x + 2, x + w - 3)):
                    continue
                cell_id = ((px - x) // 3) + ((py - y) // 2) * 5 + seed
                use_m = fill_b if (fill_b and cell_id % 3 == 1) else fill_a
                un = bn if use_m == fill_b else an
                hi = ((px - x) % 3 == 1) and ((py - y) % 2 == 0)
                c.P(px, py, use_m, min(un - 1, (un - 1) if hi else (un - 2 if px < x + w // 2 else un - 3)))


def burlap_sack_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    h: int,
    *,
    mat: str = "straw",
    cord_mat: str = "cha",
    seed: int = 29,
) -> None:
    """Plump 3/4 tied grain/flour burlap sack with pinched neck and ruffled top ears."""
    mn = c.ramp_len(mat)
    # Ruffled sack ears above cord (cy .. cy+2)
    for dy in range(3):
        erx = max(2, rx - 2 + (1 if dy == 0 else 0))
        for dx in range(-erx, erx + 1):
            if dy == 0 and abs(dx) == 0:
                continue
            c.P(cx + dx, cy + dy, mat, mn - 1 if dx <= 0 else mn - 3)
    # Cord tie at neck (cy+3)
    cn = c.ramp_len(cord_mat)
    c.HL(cx - max(2, rx - 2), cy + 3, max(2, rx - 2) * 2 + 1, cord_mat, min(cn - 2, 5))
    # Plump sack belly (cy+4 .. cy+h)
    body_h = max(4, h - 3)
    for dy in range(body_h):
        u = dy / max(1.0, float(body_h - 1))
        swell = 0.72 + 0.34 * math.sin(u * math.pi * 0.86 + 0.2)
        cur_rx = max(3, int(round(rx * swell)))
        py = cy + 4 + dy
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            nx = dx / max(1.0, float(cur_rx))
            bt = mn - 2 if (nx < -0.2 and u < 0.55) else (mn - 3 if nx < 0.28 else max(1, mn - 4))
            if dy == body_h - 1:
                bt = max(1, bt - 1)
            _, ct = tex_cluster(px, py, mat, bt, s=seed, scale=2, amt=0.25)
            c.P(px, py, mat, max(1, min(mn - 1, ct)))


def pumpkin_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "orange",
    rib_mat: str = "aka",
    stem_mat: str = "foliage",
) -> None:
    """Plump 3/4 ribbed harvest pumpkin with visible top crown and curly green stem."""
    mn = c.ramp_len(mat)
    rn = c.ramp_len(rib_mat)
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            # Scalloped pumpkin silhouette
            lobe = 0.06 * math.cos(nx * math.pi * 3.0)
            if nx * nx + ny * ny <= 1.04 + lobe:
                px, py = cx + dx, cy + dy
                is_rib = abs(abs(dx) - max(2, rx // 2)) == 0 or dx == 0
                if is_rib and dy > -ry:
                    c.P(px, py, rib_mat, min(rn - 2, 4 if dx <= 0 and dy < 1 else 3))
                else:
                    t = mn - 1 if (nx < -0.25 and ny < -0.15) else (mn - 2 if (nx < 0.25 and ny < 0.35) else max(1, mn - 4))
                    c.P(px, py, mat, t)
    # 3/4 curling stem in top crown indent
    c.P(cx, cy - ry, stem_mat, 3)
    c.P(cx, cy - ry - 1, stem_mat, 5)
    c.P(cx + 1, cy - ry - 2, stem_mat, 6)


def picket_fence_34(
    c: MaterialCanvas,
    x0: int,
    x1: int,
    base_y: int,
    h: int,
    *,
    picket_mat: str = "white",
    rail_mat: str = "coolwhite",
    pitch: int = 5,
) -> None:
    """3/4 wooden picket fence with 2px backing rails, 3px volumetric pickets, and square end posts."""
    pn = c.ramp_len(picket_mat)
    rn = c.ramp_len(rail_mat)
    y_top = base_y - h
    # Horizontal top & bottom 3/4 backing rails (visible top edge + shaded front)
    for ry in (y_top + 4, base_y - 4):
        c.HL(x0 + 1, ry, x1 - x0 - 1, rail_mat, rn - 1)
        c.HL(x0 + 1, ry + 1, x1 - x0 - 1, rail_mat, max(1, rn - 3))
    # Volumetric 3px pickets (2px lit front + 1px shaded right edge + pointed 3/4 tip)
    for px in range(x0 + 4, x1 - 5, pitch):
        c.P(px + 1, y_top + 1, picket_mat, pn - 1)
        c.HL(px, y_top + 2, 2, picket_mat, pn - 1)
        c.P(px + 2, y_top + 2, rail_mat, max(2, rn - 2))
        for py in range(y_top + 3, base_y):
            c.P(px, py, picket_mat, pn - 1 if py < y_top + h // 2 else pn - 2)
            c.P(px + 1, py, picket_mat, pn - 2 if py < y_top + h // 2 else pn - 3)
            c.P(px + 2, py, rail_mat, max(1, rn - 3))
    # Heavy 4px square end posts with 3/4 flat top caps (4x2 visible top face)
    for post_x in (x0, x1 - 4):
        c.box3(post_x, y_top, 4, 3, h - 2, picket_mat, tt=pn - 1, ft=pn - 2, grain=False)


def sunflower_head_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    r: int,
    *,
    petal_mat: str = "yellow",
    disk_mat: str = "wood",
) -> None:
    """Crisp 3/4 nodding golden sunflower blossom with dark seed disk and clustered petals."""
    yn = c.ramp_len(petal_mat)
    dn = c.ramp_len(disk_mat)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist = math.hypot(dx, dy * 1.12)
            if dist <= r + 0.35:
                px, py = cx + dx, cy + dy
                if dist <= max(1.4, r * 0.46):
                    c.P(px, py, disk_mat, 3 if (dx <= 0 and dy <= 0) else 1)
                else:
                    hi = dx <= 0 and dy <= 0
                    notch = (abs(dx) == r or abs(dy) == r) and ((dx + dy) % 2 == 1)
                    if not notch:
                        c.P(px, py, petal_mat, yn - 1 if hi else (yn - 2 if dy <= 1 else yn - 3))
    c.P(cx - 1, cy, "orange", 4)


def spoked_wheel_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    tire_mat: str = "steel",
    wood_mat: str = "wood",
    hub_mat: str = "cha",
) -> None:
    """3/4 foreshortened wooden cart wheel with iron tire band, spokes, and hub."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2
            px, py = cx + dx, cy + dy
            if 0.66 <= d <= 1.12:
                c.P(px, py, tire_mat, 5 if dy < 0 else 2)
                if 0.66 <= d <= 0.85:
                    c.P(px, py, wood_mat, 5 if dy <= 0 else 3)
            elif d <= 0.14:
                c.P(px, py, hub_mat, 6 if dx <= 0 else 4)
            elif (dx == 0 or dy == 0 or abs(dx) == abs(dy)) and d < 0.66:
                c.P(px, py, wood_mat, 5 if dy <= 0 else 3)


def flame_cluster_34(c: MaterialCanvas, cx: int, cy: int, rx: int, h: int, *, seed: int = 7) -> None:
    """Layered warm hearth/campfire tongues using yellow/orange/aka/red stops."""
    for dy in range(h):
        u = dy / max(1.0, h - 1)  # 0=tip, 1=base
        py = cy - h + 1 + dy
        span = max(1, int(round(rx * (0.35 + 0.75 * u))))
        jag = (dy + seed) % 2
        for dx in range(-span, span + 1):
            px = cx + dx + (1 if (dy < h // 2 and jag == 1 and dx == 0) else 0)
            nd = abs(dx) / max(1.0, float(span))
            if u > 0.52 and nd < 0.36:
                c.P(px, py, "yellow", 5)
            elif u > 0.35 and nd < 0.56:
                c.P(px, py, "orange", 5 if (px + py) % 2 == 0 else 4)
            elif u > 0.16:
                c.P(px, py, "aka", 6 if nd < 0.78 else 5)
            else:
                c.P(px, py, "red", 4)


def water_ellipse_34(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    deep_mat: str = "blue",
    ripple_mat: str = "teal",
    seed: int = 11,
) -> None:
    """3/4 water surface using blue/teal tones 2..5 for crisp pond/trough/puddle ripples."""
    bn = c.ramp_len(deep_mat)
    tn = c.ramp_len(ripple_mat)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x + 0.5 - cx) / max(rx, 0.5)
            dy = (y + 0.5 - cy) / max(ry, 0.5)
            d = dx * dx + dy * dy
            if d <= 1.0:
                ring = int(round(math.sqrt(d) * 5.0))
                if d > 0.78:
                    c.P(x, y, deep_mat, 2 if dy < 0 else 3)
                elif (ring + (x // 3) + seed) % 3 == 0:
                    c.P(x, y, ripple_mat, min(tn - 1, 4 if dx < 0.2 else 3))
                elif ((x + y * 2 + seed) % 7 == 0) and d < 0.55:
                    c.P(x, y, deep_mat, min(bn - 1, 5))
                else:
                    c.P(x, y, deep_mat, 3 if dy < 0.1 else 4)


def foliage_blossom_tuft(
    c: MaterialCanvas,
    clumps: list[tuple[float, float, float]],
    *,
    leaf_mat: str = "foliage",
    flower_mat: str | None = "pink",
    flower_alt: str | None = "yellow",
    seed: int = 9,
) -> None:
    """Multi-lobe 3/4 leaf cushion dotted with 2-4px blossom clusters."""
    c.blob(clumps, leaf_mat, base=4, s=seed, rim=1)
    if flower_mat:
        fn = c.ramp_len(flower_mat)
        an = c.ramp_len(flower_alt) if flower_alt else fn
        for idx, (cx, cy, r) in enumerate(clumps):
            fx = int(round(cx + ((idx % 3) - 1) * max(1.0, r * 0.35)))
            fy = int(round(cy - max(1.0, r * 0.22)))
            use_m = flower_alt if (flower_alt and idx % 2 == 1) else flower_mat
            use_n = an if use_m == flower_alt else fn
            for ox, oy, dt in ((0, 0, -1), (-1, 0, -2), (1, 0, -2), (0, -1, -1), (0, 1, -3)):
                if c.on(fx + ox, fy + oy):
                    c.P(fx + ox, fy + oy, use_m, max(2, use_n + dt))


def cleanup_and_selout(c: MaterialCanvas, *, decal: bool = False) -> None:
    """Clean 1px confetti and apply 45-deg directional material-tinted sel-out (dk << 0.85)."""
    protected = {
        "ink",
        "pavement",
        "orange",
        "aka",
        "red",
        "pink",
        "yellow",
        "blue",
        "navy",
        "teal",
        "glass",
        "white",
        "coolwhite",
        "cream",
    }
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in protected:
                continue
            orth = [
                snap[y + dy][x + dx]
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
            ]
            if len(orth) == 4 and cur not in orth:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])

    if decal:
        snap2 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cell = snap2[y][x]
                if cell is None:
                    continue
                mat, tone = cell
                dn = y == c.h - 1 or snap2[y + 1][x] is None
                rt = x == c.w - 1 or snap2[y][x + 1] is None
                if dn or rt:
                    c.P(x, y, mat, max(1, tone - 1))
        return

    snap2 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cell = snap2[y][x]
            if cell is None or cell[0] in ("ink", "pavement"):
                continue
            mat, tone = cell
            n = c.ramp_len(mat)
            up = y == 0 or snap2[y - 1][x] is None
            dn = y == c.h - 1 or snap2[y + 1][x] is None
            lf = x == 0 or snap2[y][x - 1] is None
            rt = x == c.w - 1 or snap2[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            if mat in ("orange", "aka", "yellow") and tone >= n - 2:
                continue
            if dn or rt:
                c.P(x, y, mat, min(tone, 1 if n >= 6 else 0))
            elif up or lf:
                c.P(x, y, mat, min(tone, max(1, (2 if n >= 6 else 1))))


def cell_occupancy_mask(im: Image.Image) -> list[list[bool]]:
    arr = np.asarray(im.convert("RGBA"))
    th, tw = arr.shape[0] // T, arr.shape[1] // T
    return [
        [bool(arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max() > 0) for rx in range(tw)]
        for ry in range(th)
    ]


def enforce_exact_base_mask(c: MaterialCanvas, base_png: Path, *, fill_mat: str = "stone") -> None:
    """Guarantee variant occupies the EXACT same 16x16 cell mask as base_png (fitsWhereBaseFits)."""
    base_im = Image.open(base_png).convert("RGBA")
    assert (c.w, c.h) == base_im.size, f"Size mismatch: {(c.w, c.h)} vs {base_im.size}"
    base_mask = cell_occupancy_mask(base_im)
    th, tw = c.h // T, c.w // T
    for ry in range(th):
        for rx in range(tw):
            has_px = any(c.on(rx * T + dx, ry * T + dy) for dy in range(T) for dx in range(T))
            if not base_mask[ry][rx] and has_px:
                for dy in range(T):
                    for dx in range(T):
                        c.P(rx * T + dx, ry * T + dy, None)
            elif base_mask[ry][rx] and not has_px:
                ax = rx * T + (T - 3 if rx == 0 else 2)
                ay = ry * T + (T - 3 if ry == 0 else 2)
                c.P(ax, ay, fill_mat, 3)
                c.P(ax + 1, ay, fill_mat, 2)
                c.P(ax, ay + 1, fill_mat, 1)
