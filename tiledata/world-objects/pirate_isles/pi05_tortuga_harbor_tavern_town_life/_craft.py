"""Shared OPRN v5 + Derek Yu v3.1 3/4 pixel-art craft helpers for PI05 Tortuga Harbor & Tavern Town Life."""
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
                mat, tone = ("pavement", 1 if (dx + dy) % 3 == 0 else 0) if edge else ("ink", 1 if (dx // 2 + dy) % 2 == 0 else 0)
                c.P(px, py, mat, tone)


def coral_plinth(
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
    """3/4 weathered coral-limestone quay plinth with top lit plane, bevel, and masonry seams."""
    c.box3(x, y, w, top_h, front_h, mat, tt=5, ft=3, seed=seed)
    for vx in range(x + 4, x + w - 3, 5):
        for dy in range(1, max(1, front_h - 1)):
            c.P(vx, y + top_h + dy, mat, 1)


def wooden_crate_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "cedar",
    trim: str = "wood",
    brass_corners: bool = False,
    seed: int = 3,
) -> None:
    """3/4 harbor cargo crate with visible top plank seams, front diagonal cleat, and optional brass corners."""
    c.box3(x, y, w, top_h, front_h, mat, tt=5, ft=3, seed=seed)
    for px in range(x + 1, x + w - 1):
        for py in range(y + 1, y + top_h - 1):
            if (py - y) % 2 == 1 and (px + seed) % 4 != 0:
                c.P(px, py, mat, 4)
    if w >= 6 and front_h >= 4:
        c.VL(x + 1, y + top_h, front_h, trim, 3)
        c.VL(x + w - 2, y + top_h, front_h, trim, 1)
        steps = min(w - 4, front_h - 1)
        for k in range(steps):
            bx = x + 2 + int(round(k * (w - 5) / max(1, steps - 1)))
            by = y + top_h + 1 + int(round(k * (front_h - 2) / max(1, steps - 1)))
            c.P(bx, by, trim, 4)
    if brass_corners:
        for cx in (x + 1, x + w - 2):
            c.P(cx, y + top_h, "cha", 6 if cx == x + 1 else 4)
            c.P(cx, y + top_h + front_h - 1, "cha", 5 if cx == x + 1 else 3)


def rum_barrel_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    body_h: int,
    *,
    wood_mat: str = "wood",
    head_mat: str = "cedar",
    hoop_mat: str = "kuro",
    top_ry: int = 3,
    seed: int = 5,
) -> None:
    """True 3/4 upright pirate rum barrel (full elliptical top head + curved iron hoops + vertical staves)."""
    wn = c.ramp_len(wood_mat)
    hn = c.ramp_len(head_mat)
    kn = c.ramp_len(hoop_mat)
    hoop_rows = {max(2, body_h // 4), max(4, (body_h * 3) // 4)}
    for dy in range(body_h):
        u = dy / max(1.0, body_h - 1)
        swell = math.sin(u * math.pi)
        cur_rx = max(2, int(round(rx + 1.1 * swell)))
        py = cy + top_ry + dy
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            nx = dx / max(1.0, float(cur_rx))
            dip = 1 if abs(nx) < 0.55 else 0
            is_hoop = (dy - dip) in hoop_rows
            if is_hoop:
                ht = kn - 2 if nx < -0.2 else (kn - 3 if nx < 0.25 else max(1, kn - 5))
                if dx in (-cur_rx + 2, 0, cur_rx - 2) and (dy + dx) % 2 == 0:
                    ht = min(kn - 1, ht + 1)  # iron rivet glint
                c.P(px, py, hoop_mat, ht)
            else:
                stave = (dx % 3 == 0)
                wt = wn - 2 if nx < -0.25 else (wn - 3 if nx < 0.2 else (wn - 4 if nx < 0.6 else max(1, wn - 5)))
                if stave:
                    wt = max(1, wt - 1)
                _, ct = tex_cluster(px, py, wood_mat, wt, s=seed, scale=2, amt=0.18)
                c.P(px, py, wood_mat, max(1, min(wn - 1, ct)))
    # Visible 3/4 elliptical wooden barrel head with chime rim + plank seams + bung plug
    head_rx = max(2, rx)
    for dy in range(-top_ry, top_ry + 1):
        py = cy + top_ry + dy
        for dx in range(-head_rx, head_rx + 1):
            d = (dx / max(1.0, float(head_rx))) ** 2 + (dy / max(1.0, float(top_ry))) ** 2
            if d <= 1.08:
                px = cx + dx
                if d >= 0.72:
                    # Raised barrel chime rim
                    c.P(px, py, wood_mat, wn - 1 if (dy <= 0 and dx <= 0) else max(2, wn - 3))
                else:
                    ht = hn - 2 if dx < 0.2 * head_rx else hn - 3
                    if dy == 0 and dx % 2 == 0:
                        ht = max(2, ht - 1)
                    c.P(px, py, head_mat, ht)
    c.P(cx + 1, cy + top_ry, "darkwood", 2)  # corked bung hole


def horiz_cask_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    length: int,
    ry: int,
    *,
    wood_mat: str = "wood",
    hoop_mat: str = "kuro",
    seed: int = 7,
) -> None:
    """3/4 horizontal rum cask showing rounded top belly, curved hoops, and front elliptical cask head."""
    wn = c.ramp_len(wood_mat)
    kn = c.ramp_len(hoop_mat)
    hoop_xs = {x + 2, x + max(3, length // 2), x + max(4, length - 4)}
    for lx in range(length):
        px = x + lx
        u = lx / max(1.0, length - 1)
        swell = math.sin(u * math.pi)
        cur_ry = max(2, int(round(ry + 0.9 * swell)))
        for dy in range(-cur_ry, cur_ry + 1):
            py = y + cur_ry + dy
            ny = dy / max(1.0, float(cur_ry))
            if px in hoop_xs:
                kt = kn - 2 if ny < -0.15 else (kn - 3 if ny < 0.35 else max(1, kn - 5))
                c.P(px, py, hoop_mat, kt)
            else:
                wt = wn - 1 if ny < -0.45 else (wn - 2 if ny < 0.0 else (wn - 3 if ny < 0.45 else max(1, wn - 5)))
                if dy % 2 == 0 and abs(ny) < 0.7:
                    wt = max(1, wt - (1 if (lx + dy + seed) % 5 == 0 else 0))
                c.P(px, py, wood_mat, wt)
    # Visible 3/4 elliptical front head on right end
    head_cx = x + length - 1
    head_cy = y + ry
    for dy in range(-ry, ry + 1):
        for dx in range(-2, 3):
            if (dx / 2.2) ** 2 + (dy / max(1.0, float(ry))) ** 2 <= 1.05:
                edge = abs(dx) == 2 or abs(dy) == ry
                c.P(head_cx + dx, head_cy + dy, "wood" if edge else "cedar", 3 if edge else (5 if dy <= 0 else 3))


def rope_coil_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "straw",
    seed: int = 9,
) -> None:
    """3/4 concentric coiled hemp hawser rope with twisted strand highlights."""
    mn = c.ramp_len(mat)
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            d = math.sqrt((dx / max(1.0, float(rx))) ** 2 + (dy / max(1.0, float(ry))) ** 2)
            if 0.22 <= d <= 1.05:
                ring = int(round(d * 3.5))
                twist = (dx + dy * 2 + seed) % 3 == 0
                base_t = mn - 2 if (dy < 0 and dx < 1) else (mn - 3 if dy < 1 else max(1, mn - 4))
                if ring % 2 == 1:
                    base_t = max(1, base_t - 1)
                if twist and dy <= 0:
                    base_t = min(mn - 1, base_t + 1)
                c.P(cx + dx, cy + dy, mat, base_t)


def pirate_skull_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    mat: str = "cream",
    glow_eyes: bool = False,
) -> None:
    """Compact high-readability 7x7 3/4 pirate skull emblem (cranium, brow, eye sockets, teeth)."""
    mn = c.ramp_len(mat)
    # Cranium dome (rows -3..-1)
    for dy, span in ((-3, 2), (-2, 3), (-1, 3), (0, 3), (1, 2)):
        for dx in range(-span, span + 1):
            t = mn - 1 if (dy <= -2 and dx <= 0) else (mn - 2 if dx <= 1 else mn - 3)
            c.P(cx + dx, cy + dy, mat, t)
    # Eye sockets
    eye_mat, eye_t = ("orange", 5) if glow_eyes else ("ink", 0)
    c.P(cx - 2, cy - 1, eye_mat, eye_t)
    c.P(cx - 1, cy - 1, eye_mat, max(0, eye_t - 1) if glow_eyes else 0)
    c.P(cx + 1, cy - 1, eye_mat, eye_t)
    c.P(cx + 2, cy - 1, eye_mat, max(0, eye_t - 1) if glow_eyes else 0)
    # Nasal notch
    c.P(cx, cy, "ink", 1)
    # Toothed upper jaw (row +2)
    for dx in (-2, 0, 2):
        c.P(cx + dx, cy + 2, mat, mn - 2 if dx <= 0 else mn - 4)
    for dx in (-1, 1):
        c.P(cx + dx, cy + 2, mat, mn - 5)


def ship_wheel_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    r: int,
    *,
    wood_mat: str = "cedar",
    rim_mat: str = "wood",
    hub_mat: str = "cha",
) -> None:
    """3/4 wooden ship helm wheel with turned spokes, brass hub, and 8 projecting handle pins."""
    for dy in range(-r - 2, r + 3):
        for dx in range(-r - 2, r + 3):
            dist = math.hypot(dx, dy * 1.08)
            px, py = cx + dx, cy + dy
            if r - 1.2 <= dist <= r + 0.6:
                c.P(px, py, rim_mat, 5 if (dy < 0 and dx <= 0) else (4 if dy < 1 else 2))
            elif dist <= 1.6:
                c.P(px, py, hub_mat, 7 if (dx <= 0 and dy <= 0) else 5)
            elif dist < r - 1.2:
                if dx == 0 or dy == 0 or abs(abs(dx) - abs(dy)) <= 0:
                    c.P(px, py, wood_mat, 5 if dy <= 0 else 3)
    # 8 outer spoke handle pins
    for ox, oy in ((0, -r - 2), (0, r + 1), (-r - 2, 0), (r + 2, 0), (-r, -r), (r, -r), (-r, r - 1), (r, r - 1)):
        c.P(cx + ox, cy + oy, wood_mat, 6 if oy <= 0 else 4)


def brass_lantern_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    h: int,
    *,
    glow_mat: str = "orange",
    frame_mat: str = "cha",
) -> None:
    """3/4 swaying pirate brass ship/tavern oil lantern with warm glowing glass core."""
    gn = c.ramp_len(glow_mat)
    fn = c.ramp_len(frame_mat)
    # Domed brass chimney hood
    c.P(cx, cy - 2, frame_mat, fn - 2)
    c.HL(cx - max(1, rx - 1), cy - 1, max(3, (rx - 1) * 2 + 1), frame_mat, fn - 2)
    c.HL(cx - rx, cy, rx * 2 + 1, frame_mat, fn - 3)
    # Glowing lantern glass cage
    for dy in range(1, h - 1):
        py = cy + dy
        for dx in range(-rx + 1, rx):
            px = cx + dx
            if dx in (-rx + 1, rx - 1):
                c.P(px, py, frame_mat, fn - 3 if dx < 0 else max(2, fn - 5))
            else:
                dist = math.hypot(dx, (dy - h * 0.45) * 0.8)
                gt = gn - 1 if dist < 1.2 else (gn - 2 if dist < 2.2 else max(3, gn - 3))
                c.P(px, py, glow_mat, gt)
    # Brass base pan
    c.HL(cx - rx, cy + h - 1, rx * 2 + 1, frame_mat, max(2, fn - 4))
    c.P(cx, cy + h, frame_mat, max(2, fn - 5))


def flame_cluster_34(c: MaterialCanvas, cx: int, cy: int, rx: int, h: int, *, seed: int = 7) -> None:
    """Layered warm pitch/forge fire tongues using orange/aka/red bright stops."""
    for dy in range(h):
        u = dy / max(1.0, h - 1)  # 0=tip, 1=base
        py = cy - h + 1 + dy
        span = max(1, int(round(rx * (0.35 + 0.75 * u))))
        jag = (dy + seed) % 2
        for dx in range(-span, span + 1):
            px = cx + dx + (1 if (dy < h // 2 and jag == 1 and dx == 0) else 0)
            nd = abs(dx) / max(1.0, float(span))
            if u > 0.45 and nd < 0.42:
                c.P(px, py, "orange", 5)
            elif nd < 0.68 and u > 0.22:
                c.P(px, py, "orange", 4 if (px + py) % 2 == 0 else 3)
            elif u > 0.15:
                c.P(px, py, "aka", 6 if nd < 0.8 else 5)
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
    foam: bool = True,
    seed: int = 11,
) -> None:
    """3/4 Caribbean turquoise-and-azure water surface with concentric ripples and seafoam flecks."""
    bn = c.ramp_len(deep_mat)
    tn = c.ramp_len(ripple_mat)
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if not (0 <= x < c.w and 0 <= y < c.h):
                continue
            dx = (x + 0.5 - cx) / max(rx, 0.5)
            dy = (y + 0.5 - cy) / max(ry, 0.5)
            d = dx * dx + dy * dy
            if d <= 1.0:
                ring = int(round(math.sqrt(d) * 5.0))
                if foam and 0.62 <= d <= 0.80 and (x + y + seed) % 4 == 0:
                    c.P(x, y, "coolwhite", 5)
                elif d > 0.80:
                    c.P(x, y, deep_mat, 2 if dy < 0 else 3)
                elif (ring + (x // 3) + seed) % 2 == 0:
                    c.P(x, y, ripple_mat, min(tn - 1, 5 if (dx < 0.1 and d < 0.5) else (4 if dx < 0.25 else 3)))
                elif ((x + y * 2 + seed) % 6 == 0) and d < 0.55:
                    c.P(x, y, deep_mat, min(bn - 1, 5))
                else:
                    c.P(x, y, deep_mat, 3 if dy < 0.1 else 4)


def cleanup_and_selout(c: MaterialCanvas, *, decal: bool = False) -> None:
    """Clean 1px confetti and apply 45-deg directional material-tinted sel-out (dk << 0.85, zero #000000)."""
    protected = {
        "ink",
        "pavement",
        "orange",
        "aka",
        "red",
        "yellow",
        "pink",
        "blue",
        "teal",
        "glass",
        "white",
        "coolwhite",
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
