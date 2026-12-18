"""Frieren pilot Track 2 — 3 signature magic pixel-FX sprite sheets (512x64, 8 frames @ 64x64).

Generates crisp HD-2D / retro2003 pixel-art strips with strict binary alpha (0 or 255),
zero pure-black (#000000) pixels, and <= 16 colors per sheet:
  - public/assets/generated/pixel-fx/frieren_zoltraak.png
  - public/assets/generated/pixel-fx/frieren_hex_barrier.png
  - public/assets/generated/pixel-fx/frieren_flower_field.png

Also writes 4x nearest-neighbor preview strips and a combined QA sheet under:
  - qa-runs/frieren-pilot/track2-fx/

Usage:
  python3 scripts/asset-gen/pixel-fx/frieren_magic_fx.py
"""
from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
FX_DIR = ROOT / "public/assets/generated/pixel-fx"
QA_DIR = ROOT / "qa-runs/frieren-pilot/track2-fx"

FRAME_SIZE = 64
FRAMES = 8

Color = tuple[int, int, int, int]


def px(im: Image.Image, x: float, y: float, col: Color, dither: int = 0) -> None:
    ix, iy = int(round(x)), int(round(y))
    if 0 <= ix < im.width and 0 <= iy < im.height:
        if dither == 1 and ((ix + iy) & 1) != 0:
            return
        if dither == 2 and ((ix & 1) != 0 or (iy & 1) != 0):
            return
        im.putpixel((ix, iy), col)


def disc(im: Image.Image, cx: float, cy: float, r: float, col: Color, dither: int = 0) -> None:
    r2 = r * r
    x0, x1 = max(0, int(cx - r - 1)), min(im.width - 1, int(cx + r + 1))
    y0, y1 = max(0, int(cy - r - 1)), min(im.height - 1, int(cy + r + 1))
    p = im.load()
    assert p is not None
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                if dither == 1 and ((x + y) & 1) != 0:
                    continue
                if dither == 2 and ((x + y) % 3) != 0:
                    continue
                p[x, y] = col


def ring(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    col: Color,
    thick: float = 1.0,
    dash: int = 0,
    phase: float = 0.0,
) -> None:
    steps = max(28, int(max(rx, ry) * 7.5))
    offs = (-0.45, 0.0, 0.45) if thick >= 1.5 else (0.0,)
    for i in range(steps):
        if dash and ((i // dash) & 1) == 1:
            continue
        a = phase + 2.0 * math.pi * i / steps
        ca, sa = math.cos(a), math.sin(a)
        for dt in offs:
            px(im, cx + ca * (rx + dt), cy + sa * (ry + dt * 0.65), col)


def line_px(
    im: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    col: Color,
    width: float = 1.0,
    dither: int = 0,
) -> None:
    dist = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.8))
    for i in range(dist + 1):
        t = i / dist
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        if width <= 1.05:
            px(im, x, y, col, dither=dither)
        else:
            disc(im, x, y, width * 0.5, col, dither=dither)


def starburst(
    im: Image.Image,
    cx: float,
    cy: float,
    arm: int,
    col_core: Color,
    col_mid: Color,
    col_tip: Color | None = None,
    diag: bool = True,
) -> None:
    px(im, cx, cy, col_core)
    tip = col_tip or col_mid
    for d in range(1, arm + 1):
        c = col_core if d <= max(1, arm // 3) else (col_mid if d <= (arm * 2) // 3 else tip)
        px(im, cx - d, cy, c)
        px(im, cx + d, cy, c)
        px(im, cx, cy - d, c)
        px(im, cx, cy + d, c)
    if diag and arm >= 3:
        da = max(1, int(arm * 0.55))
        for d in range(1, da + 1):
            c = col_core if d == 1 else (col_mid if d <= max(2, da // 2) else tip)
            px(im, cx - d, cy - d, c)
            px(im, cx + d, cy - d, c)
            px(im, cx - d, cy + d, c)
            px(im, cx + d, cy + d, c)


def add_outline_rgba(im: Image.Image, out_col: Color) -> Image.Image:
    w, h = im.size
    src = im.load()
    res = im.copy()
    dst = res.load()
    assert src is not None and dst is not None
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if src[x, y][3] == 0:
                if (
                    src[x - 1, y][3] > 0
                    or src[x + 1, y][3] > 0
                    or src[x, y - 1][3] > 0
                    or src[x, y + 1][3] > 0
                ):
                    dst[x, y] = out_col
    return res


def build_strip(frames: int, size: int, draw_fn) -> Image.Image:
    sheet = Image.new("RGBA", (frames * size, size), (0, 0, 0, 0))
    for f in range(frames):
        cell = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw_fn(cell, f, frames)
        sheet.alpha_composite(cell, (f * size, 0))
    return sheet


# ── Palettes (strictly <= 12 colors per sheet, alpha=255, zero #000000) ──────

P_ZOLTRAAK = (
    (255, 255, 255, 255),  # 0: incandescent core white
    (226, 248, 255, 255),  # 1: pale ice-white glare
    (156, 228, 255, 255),  # 2: luminous cyan-blue
    (82, 178, 255, 255),   # 3: Zoltraak azure
    (42, 114, 226, 255),   # 4: deep mana cobalt
    (24, 58, 152, 255),    # 5: astral indigo shadow
    (14, 26, 74, 255),     # 6: dark mana contour (non-black)
    (196, 214, 255, 255),  # 7: periwinkle harmonic arc
)

P_HEX = (
    (255, 255, 255, 255),  # 0: specular vertex white
    (216, 255, 252, 255),  # 1: pale mint-ice highlight
    (132, 242, 238, 255),  # 2: bright teal-cyan barrier edge
    (68, 204, 224, 255),   # 3: sky-turquoise lattice
    (36, 144, 188, 255),   # 4: mid cerulean facet
    (20, 88, 138, 255),    # 5: deep ocean-teal dither fill
    (12, 42, 78, 255),     # 6: dark slate-navy contour
    (176, 232, 255, 255),  # 7: soft sky wave shimmer
)

P_FLOWER = (
    (255, 255, 250, 255),  # 0: starlight / stamen white
    (255, 238, 168, 255),  # 1: warm golden pollen / mana mote
    (218, 234, 255, 255),  # 2: pale moon-blue petal tip
    (158, 194, 255, 255),  # 3: Blue-Moon Weed sky-periwinkle
    (112, 142, 238, 255),  # 4: rich periwinkle-violet petal body
    (78, 92, 192, 255),    # 5: deep indigo-violet petal cup
    (132, 218, 146, 255),  # 6: sunlit sprout green
    (62, 158, 96, 255),    # 7: meadow stem green
    (30, 92, 62, 255),     # 8: deep foliage shadow
    (24, 32, 68, 255),     # 9: soft dusk contour
)


# ── 1) FRIEREN ZOLTRAAK (청백색 고에너지 직선 마법 빔 + 백열 코어 + 충격파) ──

def _draw_caster_seal(im: Image.Image, cx: float, cy: float, rx: float, ry: float, f: int) -> None:
    C_W, C_L, C_C, C_A, C_B, C_D, C_O, C_P = P_ZOLTRAAK
    ring(im, cx, cy, rx, ry, C_C if f >= 1 else C_A, thick=1.4)
    ring(im, cx, cy, rx * 0.68, ry * 0.68, C_W if f in (1, 2, 3) else C_L, dash=2, phase=f * 0.45)
    # Inscribed geometric diamond/hex rune spokes
    for k in range(6):
        a = f * 0.35 + k * (math.pi / 3.0)
        x0 = cx + math.cos(a) * rx * 0.45
        y0 = cy + math.sin(a) * ry * 0.45
        x1 = cx + math.cos(a) * rx * 0.95
        y1 = cy + math.sin(a) * ry * 0.95
        line_px(im, x0, y0, x1, y1, C_W if k % 2 == 0 else C_L, 1.0)


def draw_frieren_zoltraak(im: Image.Image, f: int, n: int) -> None:
    C_W, C_L, C_C, C_A, C_B, C_D, C_O, C_P = P_ZOLTRAAK
    rng = random.Random(1400 + f)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))

    cy = 32
    emit_x = 56
    hit_x = 24

    # Frame 0: Geometric magic circle + converging azure particles
    if f == 0:
        _draw_caster_seal(layer, emit_x, cy, 4.5, 14.0, f)
        starburst(layer, emit_x - 1, cy, 6, C_W, C_L, C_C)
        for i in range(12):
            ang = (i / 12.0) * math.pi * 2.0
            r = 8 + (i % 3) * 4
            sx = emit_x - 4 + math.cos(ang) * r * 0.65
            sy = cy + math.sin(ang) * r
            line_px(layer, sx, sy, emit_x - 2, cy + math.sin(ang) * 3, C_A if i % 2 else C_C, 1.0)

    # Frame 1: Precursor needle beam + seal ignition + initial impact flash
    elif f == 1:
        _draw_caster_seal(layer, emit_x, cy, 5.5, 17.0, f)
        line_px(layer, emit_x, cy, 6, cy, C_B, 5.0, dither=1)
        line_px(layer, emit_x, cy, 8, cy, C_C, 3.0)
        line_px(layer, emit_x, cy, 8, cy, C_W, 1.4)
        ring(layer, hit_x, cy, 4.0, 11.0, C_L, thick=1.2)
        starburst(layer, hit_x, cy, 8, C_W, C_L, C_C)

    # Frames 2..4: Full-power straight Zoltraak beam + incandescent core + concentric shockwaves!
    elif f in (2, 3, 4):
        beam_half = {2: 6.5, 3: 7.5, 4: 4.8}[f]
        core_half = {2: 2.6, 3: 3.2, 4: 1.8}[f]
        _draw_caster_seal(layer, emit_x + 1, cy, 5.0, 18.0 if f < 4 else 14.0, f)

        # Layered straight horizontal high-energy beam from x=2..57
        lp = layer.load()
        assert lp is not None
        for x in range(2, emit_x + 2):
            # Subtle tapering near far left tip
            taper = min(1.0, (x - 1) / 8.0)
            bh = beam_half * (0.55 + 0.45 * taper)
            ch = core_half * (0.60 + 0.40 * taper)
            ibh = int(math.ceil(bh)) + 1
            for dy in range(-ibh, ibh + 1):
                y = cy + dy
                if not (1 <= y < im.height - 1):
                    continue
                ad = abs(dy)
                if ad <= ch:
                    lp[x, y] = C_W
                elif ad <= ch + 1.2:
                    lp[x, y] = C_L
                elif ad <= bh * 0.68:
                    lp[x, y] = C_C if ((x + f) % 5 != 0) else C_L
                elif ad <= bh * 0.90:
                    lp[x, y] = C_A
                elif ad <= bh:
                    if ((x + y + f) & 1) == 0:
                        lp[x, y] = C_B

        # Helical high-energy mana ribbon coiling tightly around the straight beam
        prev = None
        for x in range(4, emit_x, 2):
            phase = (x * 0.28) - f * 1.35
            ry_rib = (beam_half + 1.8) * math.sin(phase)
            pt = (x, cy + ry_rib)
            if prev is not None:
                line_px(layer, prev[0], prev[1], pt[0], pt[1], C_W if math.cos(phase) > 0 else C_P, 1.0)
            prev = pt

        # Shockwaves at impact point (hit_x = 24)
        if f == 2:
            ring(layer, hit_x, cy, 5.5, 16.5, C_W, thick=1.6)
            ring(layer, hit_x - 2, cy, 9.0, 22.0, C_C, thick=1.2)
            starburst(layer, hit_x, cy, 13, C_W, C_L, C_C)
        elif f == 3:
            ring(layer, hit_x, cy, 7.5, 21.0, C_W, thick=1.6)
            ring(layer, hit_x, cy, 13.5, 26.5, C_C, thick=1.2, dash=3)
            ring(layer, hit_x, cy, 18.0, 18.0, C_A, dash=2, phase=0.3)
            starburst(layer, hit_x, cy, 16, C_W, C_L, C_C)
        else:  # f == 4
            ring(layer, hit_x, cy, 11.0, 25.0, C_L, thick=1.3, dash=2)
            ring(layer, hit_x, cy, 21.0, 21.0, C_C, thick=1.2)
            starburst(layer, hit_x, cy, 11, C_W, C_L, C_A)

        # High-velocity plasma shear streaks flying backward/outward from impact
        for i in range(10):
            ang = math.pi * (0.58 + (i / 9.0) * 0.84) * (1 if i % 2 == 0 else -1)
            r0 = 5 + (f - 2) * 3
            r1 = r0 + 7 + (i % 3) * 3
            x0 = hit_x + math.cos(ang) * r0
            y0 = cy + math.sin(ang) * r0 * 0.85
            x1 = hit_x + math.cos(ang) * r1
            y1 = cy + math.sin(ang) * r1 * 0.85
            line_px(layer, x0, y0, x1, y1, C_W if i % 3 == 0 else C_C, 1.0)

    # Frame 5: Beam breakup into ionized filaments + wide shockwave ring
    elif f == 5:
        _draw_caster_seal(layer, emit_x + 1, cy, 3.5, 10.0, f)
        for off_y, col in ((-3, C_A), (0, C_L), (2, C_C)):
            for seg in range(5):
                sx = 5 + seg * 10 + (off_y & 1) * 2
                line_px(layer, sx, cy + off_y, sx + 6, cy + off_y, col, 1.0)
        ring(layer, hit_x, cy, 24.5, 24.5, C_A, dash=2, phase=0.2)
        ring(layer, hit_x, cy, 14.0, 27.0, C_D, dash=2)
        starburst(layer, hit_x, cy, 6, C_W, C_C, C_A)

    # Frames 6..7: Clean mana dissipation & ionized sparkles
    else:
        fade_n = 16 if f == 6 else 9
        if f == 6:
            ring(layer, hit_x, cy, 27.0, 26.0, C_D, dash=3, phase=0.5)
            for seg in range(4):
                sx = 8 + seg * 12
                line_px(layer, sx, cy, sx + 4, cy, C_C if seg % 2 == 0 else C_B, 1.0)
        for i in range(fade_n):
            sx = 6 + int((i * 53 / max(1, fade_n)) + rng.uniform(-2, 2))
            sy = cy + int(math.sin(i * 1.7 + f) * (14 if f == 6 else 10))
            if i % 4 == 0 and f == 6:
                starburst(layer, sx, sy, 2, C_W, C_C, diag=False)
            else:
                px(layer, sx, sy, C_L if i % 3 == 0 else (C_C if i % 2 == 0 else C_B))

    outlined = add_outline_rgba(layer, C_O)
    im.alpha_composite(outlined)


# ── 2) FRIEREN HEX BARRIER (청록/하늘색 육각 벌집 방어결계 전개 + 반투명 파동 + 잔광) ──

def _hex_vertices(cx: float, cy: float, r: float, x_squash: float = 0.86) -> list[tuple[float, float]]:
    pts = []
    for k in range(6):
        a = k * (math.pi / 3.0)  # flat-top / pointy-side regular hex
        pts.append((cx + math.cos(a) * r * x_squash, cy + math.sin(a) * r))
    return pts


def _point_in_poly(x: float, y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def _draw_hex_cell(
    im: Image.Image,
    cx: float,
    cy: float,
    r: float,
    edge_col: Color,
    fill_col: Color | None,
    vertex_col: Color | None = None,
    x_squash: float = 0.84,
    dither_mode: int = 1,
    dashed: bool = False,
) -> None:
    verts = _hex_vertices(cx, cy, r, x_squash=x_squash)
    if fill_col is not None and r >= 3.0:
        inner = _hex_vertices(cx, cy, max(1.0, r - 1.2), x_squash=x_squash)
        x0 = max(1, int(cx - r - 1))
        x1 = min(im.width - 2, int(cx + r + 1))
        y0 = max(1, int(cy - r - 1))
        y1 = min(im.height - 2, int(cy + r + 1))
        p = im.load()
        assert p is not None
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if _point_in_poly(x + 0.0, y + 0.0, inner):
                    if dither_mode == 1 and ((x + y) & 1) == 0:
                        p[x, y] = fill_col
                    elif dither_mode == 2 and ((x & 1) == 0 and (y & 1) == 0):
                        p[x, y] = fill_col
                    elif dither_mode == 0:
                        p[x, y] = fill_col

    for k in range(6):
        if dashed and (k % 2 == 1):
            continue
        x0, y0 = verts[k]
        x1, y1 = verts[(k + 1) % 6]
        line_px(im, x0, y0, x1, y1, edge_col, 1.0)

    if vertex_col is not None:
        for vx, vy in verts:
            px(im, vx, vy, vertex_col)


def draw_frieren_hex_barrier(im: Image.Image, f: int, n: int) -> None:
    C_W, C_L, C_C, C_T, C_M, C_D, C_O, C_S = P_HEX
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))

    # Axial hex lattice coordinates (q, r_ax) forming a curved 13-cell dome shield
    hex_r = 7.4
    x_sq = 0.84
    dx_q = hex_r * 1.5 * x_sq
    dy_q = hex_r * (math.sqrt(3.0) * 0.5)
    dy_r = hex_r * math.sqrt(3.0)

    # Ring 0 (center), Ring 1 (6 neighbors), Ring 2 (6 outer shield dome extensions)
    cells = [
        (0, 0, 0),
        (1, 0, 1), (0, 1, 1), (-1, 1, 1), (-1, 0, 1), (0, -1, 1), (1, -1, 1),
        (0, -2, 2), (1, -2, 2), (-1, -1, 2), (-1, 2, 2), (0, 2, 2), (1, 1, 2),
    ]

    cx0, cy0 = 31.0, 32.0

    for q, rax, ring_idx in cells:
        # Subtle 3D dome curvature offset
        hx = cx0 + q * dx_q - (ring_idx == 2) * 0.8
        hy = cy0 + q * dy_q + rax * dy_r
        if not (6 <= hx <= 58 and 6 <= hy <= 58):
            continue

        if f == 0:
            if ring_idx == 0:
                _draw_hex_cell(layer, hx, hy, hex_r, C_W, C_T, C_W, x_squash=x_sq, dither_mode=1)
            elif ring_idx == 1:
                _draw_hex_cell(layer, hx, hy, hex_r * 0.55, C_C, None, None, x_squash=x_sq, dashed=True)
        elif f == 1:
            if ring_idx == 0:
                _draw_hex_cell(layer, hx, hy, hex_r, C_W, C_C, C_W, x_squash=x_sq, dither_mode=1)
            elif ring_idx == 1:
                _draw_hex_cell(layer, hx, hy, hex_r, C_L, C_M, C_W, x_squash=x_sq, dither_mode=1)
        elif f == 2:
            # Full deployment + front impact flash!
            edge = C_W if ring_idx <= 1 else C_C
            fill = C_L if ring_idx == 0 else (C_T if ring_idx == 1 else C_D)
            dm = 1 if ring_idx <= 1 else 2
            _draw_hex_cell(layer, hx, hy, hex_r, edge, fill, C_W, x_squash=x_sq, dither_mode=dm)
        elif f == 3:
            # Ripple wave expanding through Ring 1 -> Ring 2
            edge = C_C if ring_idx == 0 else (C_W if ring_idx == 1 else C_L)
            fill = C_D if ring_idx == 0 else (C_C if ring_idx == 1 else C_M)
            _draw_hex_cell(layer, hx, hy, hex_r, edge, fill, C_W if ring_idx >= 1 else C_L, x_squash=x_sq, dither_mode=1)
        elif f == 4:
            # Ripple crests on outer Ring 2 + translucent dithered shimmer
            edge = C_T if ring_idx == 0 else (C_C if ring_idx == 1 else C_W)
            fill = C_D if ring_idx <= 1 else C_T
            dm = 2 if ring_idx == 0 else 1
            _draw_hex_cell(layer, hx, hy, hex_r, edge, fill, C_L, x_squash=x_sq, dither_mode=dm)
        elif f == 5:
            # Controlled dissipation — outer ring detaches slightly outward
            push = 1.6 if ring_idx == 2 else 0.0
            ang_out = math.atan2(hy - cy0, hx - cx0) if ring_idx > 0 else 0.0
            px_h = hx + math.cos(ang_out) * push
            py_h = hy + math.sin(ang_out) * push
            edge = C_C if ring_idx <= 1 else C_M
            fill = C_D if ring_idx == 0 else None
            _draw_hex_cell(layer, px_h, py_h, hex_r * (0.92 if ring_idx == 2 else 1.0), edge, fill, C_L if ring_idx <= 1 else None, x_squash=x_sq, dither_mode=2, dashed=(ring_idx == 2))
        elif f == 6:
            if ring_idx <= 1:
                _draw_hex_cell(layer, hx, hy, hex_r * 0.9, C_T if ring_idx == 0 else C_M, None, C_C if ring_idx == 0 else None, x_squash=x_sq, dashed=True)

    # Translucent shockwave rings & impact starburst (frames 2..5)
    if f == 2:
        starburst(layer, cx0 - 6, cy0 - 2, 10, C_W, C_L, C_C)
        ring(layer, cx0, cy0, 14, 18, C_W, dash=2)
    elif f == 3:
        ring(layer, cx0, cy0, 21, 25, C_L, thick=1.2, dash=2, phase=0.2)
        starburst(layer, cx0 - 6, cy0 - 2, 6, C_W, C_C, diag=False)
    elif f == 4:
        ring(layer, cx0, cy0, 26, 28, C_S, dash=2, phase=0.5)
    elif f == 5:
        ring(layer, cx0, cy0, 28, 29, C_M, dash=3, phase=0.8)

    # Afterglow floating mini-hex particles & aquamarine motes (frames 5..7)
    if f >= 5:
        rng = random.Random(2600 + f)
        cnt = {5: 10, 6: 14, 7: 9}[f]
        for i in range(cnt):
            ang = (i / cnt) * math.pi * 2.0 + f * 0.35
            rad = (10 + (i % 4) * 5) + (f - 5) * 2.5
            mx = cx0 + math.cos(ang) * rad * 0.9
            my = cy0 + math.sin(ang) * rad - (f - 5) * 2.0
            if i % 3 == 0 and f <= 6:
                _draw_hex_cell(layer, mx, my, 2.6, C_L if f == 5 else C_C, None, None, x_squash=0.9)
            else:
                px(layer, mx, my, C_W if i % 4 == 0 else (C_L if i % 2 == 0 else C_T))
                if f == 6 and i % 2 == 0:
                    px(layer, mx, my + 1, C_M)

    outlined = add_outline_rgba(layer, C_O)
    im.alpha_composite(outlined)


# ── 3) FRIEREN FLOWER FIELD (창월초 청보라 꽃잎이 피어오르는 은은한 마법 파티클) ──

def _draw_bluemoon_blossom(im: Image.Image, cx: float, cy: float, scale: float, variant: int = 0) -> None:
    """Draw a 5-petal Blue-Moon Weed (창월초) blossom with luminous sky-periwinkle petals & golden-white heart."""
    C_W, C_G, C_P0, C_P1, C_P2, C_P3, C_S0, C_S1, C_S2, _ = P_FLOWER
    if scale < 0.35:
        px(im, cx, cy, C_P1)
        px(im, cx, cy + 1, C_S1)
        return
    if scale < 0.72:
        # Half-open bud
        px(im, cx, cy - 1, C_P0)
        px(im, cx - 1, cy, C_P1)
        px(im, cx + 1, cy, C_P1)
        px(im, cx, cy, C_P2)
        px(im, cx, cy + 1, C_S0)
        return

    # Full 5-petal bell/star blossom
    petals = [
        (0, -2, C_P0), (-2, -1, C_P1), (2, -1, C_P1), (-1, 2, C_P2), (1, 2, C_P2),
        (-1, -1, C_P0 if variant % 2 == 0 else C_P1),
        (1, -1, C_P1),
        (-2, 0, C_P2), (2, 0, C_P2),
        (0, 1, C_P3), (-1, 1, C_P2), (1, 1, C_P2),
    ]
    for dx, dy, col in petals:
        px(im, cx + dx, cy + dy, col)
    # Golden-white luminous center
    px(im, cx, cy, C_W)
    if scale >= 1.0:
        px(im, cx, cy - 1, C_G if variant % 2 == 0 else C_W)


def _draw_petal_mote(im: Image.Image, x: float, y: float, orient: int, bright: bool = False) -> None:
    C_W, C_G, C_P0, C_P1, C_P2, C_P3, *_ = P_FLOWER
    c_hi = C_P0 if bright else C_P1
    c_lo = C_P1 if bright else C_P2
    if orient % 4 == 0:
        px(im, x, y, c_hi); px(im, x + 1, y, c_lo); px(im, x, y + 1, C_P3)
    elif orient % 4 == 1:
        px(im, x, y, c_hi); px(im, x - 1, y + 1, c_lo); px(im, x, y + 1, C_P2)
    elif orient % 4 == 2:
        px(im, x, y, C_W if bright else c_hi); px(im, x + 1, y + 1, c_lo)
    else:
        px(im, x, y, c_hi); px(im, x - 1, y, c_lo)


def draw_frieren_flower_field(im: Image.Image, f: int, n: int) -> None:
    C_W, C_G, C_P0, C_P1, C_P2, C_P3, C_S0, C_S1, C_S2, C_O = P_FLOWER
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))

    # Gentle magical ground circle (frames 0..5)
    if f <= 5:
        rx = 14 + min(f, 3) * 4.2
        ry = rx * 0.28
        col_r = C_P0 if f in (1, 2) else (C_P1 if f <= 4 else C_P3)
        ring(layer, 32, 54, rx, ry, col_r, dash=0 if f in (1, 2) else 2, phase=f * 0.3)
        if f in (1, 2, 3):
            ring(layer, 32, 54, rx * 0.6, ry * 0.6, C_G, dash=2, phase=-f * 0.4)

    # 7 Blue-Moon Weed stems & blossoms across the meadow bed
    flowers = [
        (32, 50, 7, 0),
        (22, 52, 6, 1),
        (42, 52, 6, 2),
        (15, 50, 5, 3),
        (49, 50, 5, 4),
        (27, 55, 5, 5),
        (37, 55, 5, 6),
    ]
    bloom_curve = [0.25, 0.65, 1.0, 1.05, 1.0, 0.85, 0.50, 0.0][f]
    if bloom_curve > 0:
        sway = math.sin(f * 0.75) * 1.2 if f >= 2 else 0.0
        for bx, by, stem_h, idx in flowers:
            sh = max(1, int(round(stem_h * min(1.0, bloom_curve * 1.25))))
            top_x = bx + sway * (0.7 if idx % 2 == 0 else 1.0)
            top_y = by - sh
            line_px(layer, bx, by, top_x, top_y + 1, C_S1 if f <= 5 else C_S2, 1.0)
            if sh >= 4:
                # Tiny side leaf pair
                ly = by - sh // 2
                px(layer, bx - 1, ly, C_S0 if idx % 2 == 0 else C_S1)
                px(layer, bx + 1, ly - 1, C_S1)
            _draw_bluemoon_blossom(layer, top_x, top_y, bloom_curve, variant=idx)

    # Swirling upward Blue-Moon Weed petals & golden-white mana fireflies!
    petal_counts = [4, 8, 14, 18, 20, 18, 14, 8][f]
    for i in range(petal_counts):
        seed_phase = i * 1.37
        # Graceful rising S-spiral from y=52 up to y=6 across frames
        progress = ((f * 0.145) + (i % 7) * 0.09) % 1.0
        if f <= 1 and progress > 0.45:
            continue
        if f == 7 and i >= 6:
            continue
        py = 53.0 - progress * 46.0
        spiral_amp = 6.0 + progress * 15.0
        px_pos = 32.0 + math.sin(progress * 5.2 + seed_phase + f * 0.32) * spiral_amp
        if 4 <= px_pos <= 59 and 4 <= py <= 58:
            if i % 4 == 0:
                # Twinkling mana firefly mote
                if (i + f) % 3 == 0 and 2 <= f <= 5:
                    starburst(layer, px_pos, py, 2, C_W, C_G if i % 8 == 0 else C_P0, diag=False)
                else:
                    px(layer, px_pos, py, C_G if i % 2 == 0 else C_W)
            else:
                _draw_petal_mote(layer, px_pos, py, orient=i + f, bright=((i + f) % 3 == 0))

    # Gentle radiant bloom star at peak (frames 2..3)
    if f == 2:
        starburst(layer, 32, 41, 4, C_W, C_P0, C_P1, diag=False)
    elif f == 3:
        starburst(layer, 26, 32, 3, C_W, C_P0, diag=False)
        starburst(layer, 39, 26, 3, C_W, C_G, diag=False)

    outlined = add_outline_rgba(layer, C_O)
    im.alpha_composite(outlined)


TARGETS = [
    ("frieren_zoltraak", "Zoltraak — Azure-White Magic Beam + Incandescent Core + Shockwave", draw_frieren_zoltraak),
    ("frieren_hex_barrier", "Hex Barrier — Turquoise Honeycomb Shield + Ripple Wave + Afterglow", draw_frieren_hex_barrier),
    ("frieren_flower_field", "Flower Field — Blue-Moon Weed Blossom + Rising Magic Petals", draw_frieren_flower_field),
]


def verify_fx_sheet(path: Path) -> dict[str, int]:
    im = Image.open(path).convert("RGBA")
    assert im.size == (FRAMES * FRAME_SIZE, FRAME_SIZE), f"Expected 512x64, got {im.size}"
    colors = set()
    alpha_viol = 0
    pure_black = 0
    opaque = 0
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    for r, g, b, a in pixels:
        if a not in (0, 255):
            alpha_viol += 1
        elif a == 255:
            opaque += 1
            colors.add((r, g, b))
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
    assert alpha_viol == 0, f"{path.name}: alpha_violations={alpha_viol}"
    assert pure_black == 0, f"{path.name}: pure_black={pure_black}"
    assert len(colors) <= 16, f"{path.name}: too many colors ({len(colors)} > 16)"
    return {"colors": len(colors), "opaque": opaque, "alpha_viol": alpha_viol, "pure_black": pure_black}


def build_combined_qa_sheet(strips: list[tuple[str, str, Image.Image]], out_path: Path) -> None:
    scale = 4
    sw = FRAMES * FRAME_SIZE * scale  # 2048
    sh = FRAME_SIZE * scale           # 256
    pad = 16
    row_h = sh + 34
    canvas = Image.new("RGBA", (sw + pad * 2, pad + len(strips) * row_h + 8), (18, 22, 34, 255))
    draw = ImageDraw.Draw(canvas)

    for idx, (key, label, im) in enumerate(strips):
        y0 = pad + idx * row_h
        draw.text((pad, y0), f"{key}.png  —  {label}  (512x64 -> 4x NEAREST, 8 frames @ 64x64)", fill=(232, 240, 255, 255))
        box_y = y0 + 20
        # Dark stage backdrop with subtle frame dividers so white/cyan cores pop clearly
        draw.rectangle([pad - 1, box_y - 1, pad + sw, box_y + sh], fill=(26, 32, 48, 255), outline=(64, 78, 108, 255))
        for f in range(1, FRAMES):
            fx = pad + f * FRAME_SIZE * scale
            draw.line([(fx, box_y), (fx, box_y + sh - 1)], fill=(42, 50, 72, 255))
        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        canvas.alpha_composite(up, (pad, box_y))
        for f in range(FRAMES):
            draw.text((pad + f * FRAME_SIZE * scale + 6, box_y + 4), f"f{f}", fill=(160, 180, 215, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, optimize=True)


def main() -> None:
    FX_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    built: list[tuple[str, str, Image.Image]] = []
    for key, label, fn in TARGETS:
        im = build_strip(FRAMES, FRAME_SIZE, fn)
        out_path = FX_DIR / f"{key}.png"
        im.save(out_path, optimize=True)
        stats = verify_fx_sheet(out_path)

        # Save 4x preview strip on dark battle-stage backing + raw transparent 4x strip
        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        preview_card = Image.new("RGBA", (up.width + 16, up.height + 32), (20, 24, 38, 255))
        d = ImageDraw.Draw(preview_card)
        d.text((8, 6), f"{key}.png (4x preview, colors={stats['colors']}, av=0, pure_black=0)", fill=(230, 240, 255, 255))
        d.rectangle([7, 23, 8 + up.width, 24 + up.height], fill=(28, 34, 52, 255), outline=(68, 84, 118, 255))
        for f in range(1, FRAMES):
            fx = 8 + f * FRAME_SIZE * 4
            d.line([(fx, 24), (fx, 24 + up.height - 1)], fill=(44, 54, 78, 255))
        preview_card.alpha_composite(up, (8, 24))
        preview_path = QA_DIR / f"{key}-x4.png"
        preview_card.save(preview_path, optimize=True)

        built.append((key, label, im))
        print(f"[PASS] {out_path} ({im.width}x{im.height}, colors={stats['colors']}, opaque={stats['opaque']}) -> {preview_path}")

    combined_path = QA_DIR / "frieren_magic_fx_sheet_x4.png"
    build_combined_qa_sheet(built, combined_path)
    print(f"[SHEET] {combined_path}")


if __name__ == "__main__":
    main()
