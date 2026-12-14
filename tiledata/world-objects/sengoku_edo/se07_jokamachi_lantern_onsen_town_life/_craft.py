"""Shared OPRN v5 + Derek Yu v3.1 3/4 pixel-art craft helpers for Living Town Packs."""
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
    c.box3(x, y, w, top_h, front_h, mat, tt=5, ft=3, seed=seed)
    # Carved masonry joints on front face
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
    seed: int = 3,
) -> None:
    c.box3(x, y, w, top_h, front_h, mat, tt=5, ft=3, seed=seed)
    # Top plank seams
    for px in range(x + 1, x + w - 1):
        for py in range(y + 1, y + top_h - 1):
            if (py - y) % 2 == 1 and (px + seed) % 4 != 0:
                c.P(px, py, mat, 4)
    # Front frame & diagonal brace
    if w >= 6 and front_h >= 4:
        c.VL(x + 1, y + top_h, front_h, trim, 3)
        c.VL(x + w - 2, y + top_h, front_h, trim, 1)
        for k in range(min(w - 4, front_h - 1)):
            bx = x + 2 + int(round(k * (w - 5) / max(1, min(w - 4, front_h - 1) - 1)))
            by = y + top_h + 1 + int(round(k * (front_h - 2) / max(1, min(w - 4, front_h - 1) - 1)))
            c.P(bx, by, trim, 4)


def ceramic_jar_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    body_h: int,
    *,
    mat: str = "brick",
    seal_mat: str | None = "red",
    seed: int = 5,
) -> None:
    n = c.ramp_len(mat)
    for dy in range(body_h):
        u = dy / max(1.0, body_h - 1)
        swell = math.sin(u * math.pi * 0.88 + 0.18)
        cur_rx = max(2, int(round(rx * (0.68 + 0.36 * swell))))
        py = cy + dy
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            nx = dx / max(1.0, float(cur_rx))
            base_t = n - 2 if (nx < -0.25 and u < 0.45) else (n - 3 if nx < 0.2 else max(1, n - 4 if nx < 0.6 else n - 5))
            if abs(dx) == cur_rx or dy == body_h - 1:
                base_t = max(1, base_t - 1)
            _, ct = tex_cluster(px, py, mat, base_t, s=seed, scale=2, amt=0.22)
            c.P(px, py, mat, max(1, min(n - 1, ct)))
    # Specular shoulder highlight
    c.P(cx - max(1, rx // 2), cy + 2, mat, n - 1)
    if rx >= 4:
        c.P(cx - max(1, rx // 2) + 1, cy + 2, mat, n - 1)
    # Mouth / cloth seal
    m_rx = max(2, rx - 1)
    if seal_mat is not None:
        sn = c.ramp_len(seal_mat)
        for dy in (-1, 0, 1):
            for dx in range(-m_rx, m_rx + 1):
                if abs(dx) + abs(dy) <= m_rx + 1:
                    t = sn - 2 if (dy <= 0 and dx <= 0) else max(1, sn - 4)
                    c.P(cx + dx, cy + dy, seal_mat, t)
        # Cord tie
        c.HL(cx - m_rx, cy + 1, m_rx * 2 + 1, "cha", 5)
    else:
        for dx in range(-m_rx, m_rx + 1):
            c.P(cx + dx, cy, mat, n - 2 if dx <= 0 else n - 4)


def silk_lantern_34(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    h: int,
    *,
    silk_mat: str = "red",
    glow_mat: str = "orange",
    cap_mat: str = "darkwood",
    tassel_mat: str = "red",
) -> None:
    sn = c.ramp_len(silk_mat)
    gn = c.ramp_len(glow_mat)
    # Lantern body
    for dy in range(h):
        u = dy / max(1.0, h - 1)
        cur_rx = max(2, int(round(rx * (0.72 + 0.32 * math.sin(u * math.pi)))))
        py = cy + dy
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            dist = math.hypot(dx / max(1.0, cur_rx), (u - 0.48) * 1.7)
            if dist < 0.46:
                c.P(px, py, glow_mat, gn - 1 if dist < 0.24 else gn - 2)
            elif dist < 0.72:
                c.P(px, py, glow_mat, max(3, gn - 3))
            else:
                t = sn - 2 if dx < 0 else max(1, sn - 4)
                if dy % 3 == 1:
                    t = max(1, t - 1)
                c.P(px, py, silk_mat, t)
    # Top & bottom lacquered caps
    cap_w = max(3, (rx - 1) * 2 + 1)
    c.HL(cx - cap_w // 2, cy - 1, cap_w, cap_mat, 3)
    c.HL(cx - cap_w // 2, cy + h, cap_w, cap_mat, 2)
    c.P(cx, cy - 2, "cha", 6)
    # Hanging tassel
    c.P(cx, cy + h + 1, "cha", 6)
    c.P(cx, cy + h + 2, tassel_mat, sn - 2)
    c.P(cx, cy + h + 3, tassel_mat, sn - 3)


def flame_cluster_34(c: MaterialCanvas, cx: int, cy: int, rx: int, h: int, *, seed: int = 7) -> None:
    """Layered warm fire tongues using red/aka/orange bright stops for animate_world_forests fire pass."""
    for dy in range(h):
        u = dy / max(1.0, h - 1)  # 0=tip, 1=base
        py = cy - h + 1 + dy
        span = max(1, int(round(rx * (0.35 + 0.75 * u))))
        jag = ((dy + seed) % 2)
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
    seed: int = 11,
) -> None:
    """3/4 water surface using blue/teal tones 2..5 so apply_water_pass animates clean ripples."""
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
    flower_mat: str | None = "red",
    flower_alt: str | None = "pink",
    seed: int = 9,
) -> None:
    c.blob(clumps, leaf_mat, base=4, s=seed, rim=1)
    if flower_mat:
        fn = c.ramp_len(flower_mat)
        an = c.ramp_len(flower_alt) if flower_alt else fn
        for idx, (cx, cy, r) in enumerate(clumps):
            fx = int(round(cx + ((idx % 3) - 1) * max(1.0, r * 0.35)))
            fy = int(round(cy - max(1.0, r * 0.25)))
            use_m = flower_alt if (flower_alt and idx % 2 == 1) else flower_mat
            use_n = an if use_m == flower_alt else fn
            for ox, oy, dt in ((0, 0, -1), (-1, 0, -2), (1, 0, -3), (0, -1, -1), (0, 1, -3)):
                if c.on(fx + ox, fy + oy):
                    c.P(fx + ox, fy + oy, use_m, max(2, use_n + dt))


def cleanup_and_selout(c: MaterialCanvas, *, decal: bool = False) -> None:
    """Clean 1px confetti and apply 45-deg directional material-tinted sel-out (dk << 0.85)."""
    protected = {"ink", "pavement", "orange", "aka", "red", "pink", "blue", "teal", "glass", "white", "coolwhite"}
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
        # Soft ground edge darkening without dark cartoon ring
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
            if mat in ("orange", "aka") and tone >= n - 2:
                # Keep glowing flame tips bright!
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
                # Anchor a subtle 2x2 pebble/dust accent near the inner edge facing occupied neighbors
                ax = rx * T + (T - 3 if rx == 0 else 2)
                ay = ry * T + (T - 3 if ry == 0 else 2)
                c.P(ax, ay, fill_mat, 3)
                c.P(ax + 1, ay, fill_mat, 2)
                c.P(ax, ay + 1, fill_mat, 1)
