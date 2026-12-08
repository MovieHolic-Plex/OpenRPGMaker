#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b01
10 Urban Boulevard (3x4 = 48x64) & Sidewalk (2x3 = 32x48) Street Trees.

Blank-slate 1-Pass object-gen-v2 pixel-art generator anchored to:
  - harness/object-gen-v2/references/mc-c-city-tree-keyaki.png
  - harness/object-gen-v2/palettes/fable-city.json (100% locked RGB, binary alpha, 0 #000000)
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
ROOT_DIR = BATCH_DIR.parents[3]
PALETTE_PATH = ROOT_DIR / "harness/object-gen-v2/palettes/fable-city.json"
KEYAKI_REF_PATH = ROOT_DIR / "harness/object-gen-v2/references/mc-c-city-tree-keyaki.png"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

Color = tuple[int, int, int, int]


def load_palette() -> tuple[dict[str, list[Color]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[Color] = []
        for hx in hexes:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def put(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat: list[Color] = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c[3] != 0:
                    assert c[3] == 255, f"Non-binary alpha at ({x},{y}): {c}"
                    assert c[:3] in ALLOWED_RGB, f"Unlocked RGB at ({x},{y}): {c}"
                    assert c[:3] != (0, 0, 0), f"Pure black at ({x},{y})"
                flat.append(c)
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# Shared Ground Shadow & 3/4 Urban Tree Pit / Grate Builders
# ---------------------------------------------------------------------------

def draw_cast_shadow(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    seed: int,
    inner_col: Color | None = None,
    outer_col: Color | None = None,
) -> None:
    """2-step opaque scalloped cast shadow shifted slightly down-right."""
    rng = random.Random(seed)
    c_in = inner_col or P["asphalt"][1]   # #2a2838 (matches keyaki shadow tone)
    c_out = outer_col or P["tarmac"][1]   # #3a3848 outer 2nd step penumbra
    angles = [rng.uniform(-0.35, 0.35) for _ in range(16)]

    for y in range(int(cy - ry - 3), int(cy + ry + 4)):
        for x in range(int(cx - rx - 4), int(cx + rx + 5)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            idx = int(((ang + math.pi) / (2 * math.pi)) * 16) % 16
            wobble = 0.08 * math.sin(ang * 7.0 + seed) + 0.06 * angles[idx]
            d = math.hypot(dx, dy) + wobble
            if d <= 0.80:
                cv.put(x, y, c_in)
            elif d <= 1.02:
                if (x + y) % 2 == 0 or d <= 0.90:
                    cv.put(x, y, c_out)


def draw_iron_grate_34(
    cv: Canvas,
    cx: int,
    top_y: int,
    half_w: int,
    depth_h: int,
    collar_r: int = 4,
    warm_flecks: bool = False,
) -> None:
    """
    3/4 top-down cast-iron street tree grate:
    - 8~10px deep horizontal iron plate with dark drainage slots & lit ribs
    - 1px front vertical thickness edge
    - Recessed dark soil collar around trunk base
    """
    x0, x1 = cx - half_w, cx + half_w
    y0, y1 = top_y, top_y + depth_h - 1

    for y in range(y0, y1 + 1):
        inset = 1 if (y == y0 or y == y1) else 0
        for x in range(x0 + inset, x1 - inset + 1):
            c = P["steel"][3] if (x - x0 + y - y0) < (half_w + depth_h // 2) else P["steel"][2]
            cv.put(x, y, c)

    cv.hline(x0 + 1, x1 - 1, y0, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, y1, P["steel"][1])
    cv.vline(x0, y0 + 1, y1 - 1, P["steel"][3])
    cv.vline(x1, y0 + 1, y1 - 1, P["kuro"][2])
    cv.hline(x0 + 1, x1 - 1, y1 + 1, P["kuro"][1])

    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 2):
            is_rib_x = ((x - cx) % 3 == 0)
            is_rib_y = ((y - y0) % 2 == 0)
            if is_rib_x or is_rib_y:
                rib_c = P["steel"][3] if (x < cx and y < (y0 + y1) // 2) else P["kuro"][3]
                cv.put(x, y, rib_c)
            else:
                cv.put(x, y, P["kuro"][0])

    cy = (y0 + y1) // 2
    for y in range(cy - 2, cy + 3):
        for x in range(cx - collar_r - 1, cx + collar_r + 2):
            dx = abs(x - cx)
            dy = abs(y - cy) * 1.6
            if dx + dy <= collar_r + 1.8:
                cv.put(x, y, P["steel"][2] if y <= cy else P["kuro"][2])
            if dx + dy <= collar_r + 0.4:
                cv.put(x, y, P["soil"][1] if x >= cx else P["soil"][2])

    if warm_flecks:
        for fx, fy, fc in [
            (cx - half_w + 4, y0 + 2, P["yellow"][3]),
            (cx + half_w - 5, y0 + 4, P["orange"][3]),
            (cx - 5, y1 - 2, P["yellow"][4]),
            (cx + 4, y1 - 1, P["orange"][4]),
        ]:
            cv.put(fx, fy, fc)


def draw_granite_curb_pit_34(
    cv: Canvas,
    cx: int,
    top_y: int,
    half_w: int,
    depth_h: int,
    basalt: bool = False,
) -> None:
    """
    3/4 top-down stone/granite curb planter pit:
    - Back, side, and front granite curb blocks with 2px top face + 2px front vertical face
    - Recessed dark soil/mulch bed inside
    """
    ramp = P["kuro"] if basalt else P["stone"]
    c_hi = ramp[5] if not basalt else P["pavement"][3]
    c_top = ramp[4] if not basalt else P["kuro"][4]
    c_mid = ramp[3] if not basalt else P["kuro"][3]
    c_front = ramp[2] if not basalt else P["kuro"][2]
    c_dark = ramp[1] if not basalt else P["kuro"][1]

    x0, x1 = cx - half_w, cx + half_w
    y0 = top_y
    y_pit_bottom = top_y + depth_h - 3
    y_front_top = y_pit_bottom + 1
    y_front_face = y_front_top + 2

    cv.hline(x0 + 1, x1 - 1, y0, c_hi)
    cv.hline(x0, x1, y0 + 1, c_top)
    cv.hline(x0 + 2, x1 - 2, y0 + 2, c_dark)

    for y in range(y0 + 3, y_front_top):
        for x in range(x0 + 2, x1 - 1):
            sc = P["soil"][2] if ((x * 3 + y * 5) % 4 != 0) else P["soil"][1]
            if (x + y * 2) % 7 == 0 and y > y0 + 3:
                sc = P["soil"][3]
            cv.put(x, y, sc)

    for y in range(y0 + 1, y_front_top + 1):
        cv.put(x0, y, c_hi if y < y0 + 5 else c_top)
        cv.put(x0 + 1, y, c_top)
        cv.put(x1 - 1, y, c_mid)
        cv.put(x1, y, c_front)

    cv.hline(x0, x1, y_front_top, c_hi)
    cv.hline(x0, x1, y_front_top + 1, c_top)
    cv.hline(x0, x1, y_front_face - 1, c_front)
    cv.hline(x0 + 1, x1 - 1, y_front_face, c_dark)

    for jx in (x0 + half_w // 2 + 1, cx + 1, x1 - half_w // 2):
        cv.put(jx, y0 + 1, c_mid)
        cv.put(jx, y_front_top, c_mid)
        cv.put(jx, y_front_top + 1, c_front)
        cv.put(jx, y_front_face - 1, c_dark)


# ---------------------------------------------------------------------------
# Keyaki-Grade Micro-Clustered Bough Canopy Engine (Zero Smooth Arcs/Ribbons!)
# ---------------------------------------------------------------------------

# Organic 5~14px mini leaf-cluster stamps (irregular serrated leaf packets, never smooth circles!)
MINI_PUFFS: list[list[tuple[int, int]]] = [
    # Irregular 3x3 / 4x3 serrated leaf clumps
    [(-1, -1), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],
    [(0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (0, 1), (1, 1)],
    [(-1, -2), (0, -2), (-2, -1), (-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1)],
    [(0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1)],
    [(-1, -1), (0, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2)],
    [(-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1)],  # crisp 5px outer leaf tip
]


def render_clustered_canopy(
    cv: Canvas,
    boughs: Sequence[tuple[float, float, float, float, float]],
    tones: Sequence[Color],
    outline_col: Color,
    seed: int,
    serration: float = 1.0,
) -> None:
    """
    True pixel-art leaf-cluster synthesis modeled directly on mc-c-city-tree-keyaki.png:
    - Each major bough is composed of 16~26 overlapping irregular 3~4px leaf-packet puffs,
      sorted back-to-front (lower-right deeper packets -> upper-left sunlit foreground packets).
    - Every individual mini leaf-packet brings its own 1~2px dark underside crevice pocket
      and 2~4px directional upper-left leaf highlight, completely eliminating smooth oval rims,
      flat 10px interior patches, and continuous U-shaped shadow bands!
    """
    rng = random.Random(seed)
    H, L, M1, M2, D1, D2, _D3 = tones

    mask = [[False for _ in range(cv.w)] for _ in range(cv.h)]
    canopy_cx = cv.w * 0.48
    canopy_cy = cv.h * 0.28

    for b_idx, (bx, by, rx, ry, tb) in enumerate(boughs):
        # 1) Generate irregular sub-packets filling & scalloping this bough
        packets: list[tuple[float, float, int, float]] = []

        # Core packets + outer ring packets with jagged leaf-tip protrusions
        # Always anchor center + 4 cardinal bridge packets so bough interior is 100% solid!
        packets.append((bx, by, 0, 0.0))
        for ang_c in (0.0, 1.57, 3.14, 4.71):
            packets.append((bx + math.cos(ang_c) * rx * 0.34, by + math.sin(ang_c) * ry * 0.34, 1, 0.34))

        n_ring = max(11, int((rx + ry) * 1.10))
        for k in range(n_ring):
            ang = (2.0 * math.pi * k / n_ring) + rng.uniform(-0.22, 0.22)
            # Alternate extending & recessed rim packets for serrated keyaki silhouette!
            rad_mul = rng.uniform(0.72, 0.94) if (k % 2 == 0) else rng.uniform(0.52, 0.72)
            rad_mul *= (0.95 + 0.08 * serration)
            px = bx + math.cos(ang) * (rx - 0.9) * rad_mul
            py = by + math.sin(ang) * (ry - 0.8) * rad_mul
            shape_id = rng.randrange(len(MINI_PUFFS) - (0 if k % 2 == 0 else 1))
            packets.append((px, py, shape_id, rad_mul))

        # Interior overlapping leaf packets
        n_inner = max(10, int((rx * ry) / 3.4))
        for _ in range(n_inner):
            ang = rng.uniform(0, 2.0 * math.pi)
            dist = (rng.random() ** 0.58) * 0.66
            px = bx + math.cos(ang) * rx * dist
            py = by + math.sin(ang) * ry * dist
            shape_id = rng.randrange(len(MINI_PUFFS) - 1)
            packets.append((px, py, shape_id, dist))

        # Sort packets within this bough back-to-front:
        # lower-right packets paint first, upper-left foreground packets overlap on top!
        packets.sort(key=lambda p: -(p[1] * 1.15 + p[0] * 0.45))

        # Carve broken, organic deep occlusion pockets on already-painted rear boughs
        # right underneath this bough's lower/right overhang (broken every 3~4px so never a smooth ribbon!)
        if b_idx > 0:
            for px, py, shape_id, _d in packets:
                ix, iy = int(round(px)), int(round(py))
                for ox, oy in MINI_PUFFS[shape_id]:
                    for sy in (1, 2):
                        tx, ty = ix + ox + (sy - 1), iy + oy + sy
                        if 0 <= tx < cv.w and 0 <= ty < cv.h and mask[ty][tx]:
                            if (tx * 3 + ty + b_idx) % 4 != 0:
                                cv.put(tx, ty, D2)
                            else:
                                cv.put(tx, ty, D1)

        # Paint each mini leaf-packet with crisp 2~4px local leaf lighting + interstitial dark crevices!
        for p_i, (px, py, shape_id, _d) in enumerate(packets):
            ix, iy = int(round(px)), int(round(py))
            stamp = MINI_PUFFS[shape_id]

            # Position of packet within bough & global canopy
            lx = (px - bx) / max(1.0, rx)
            ly = (py - by) / max(1.0, ry)
            gx = (px - canopy_cx) / (cv.w * 0.5)
            gy = (py - canopy_cy) / (cv.h * 0.36)

            pkt_light = (
                -0.46 * lx
                - 0.62 * ly
                - 0.22 * gx
                - 0.30 * gy
                + 0.48 * (tb - 0.5)
                + rng.uniform(-0.08, 0.08)
            )

            # Determine this leaf-packet's 3-tone ramp (crest, body, underside pocket)
            if pkt_light > 0.26 and tb >= 0.44:
                c_top, c_body, c_under, c_crev = H, L, M1, D1
            elif pkt_light > 0.04 and tb >= 0.30:
                c_top, c_body, c_under, c_crev = L, M1, M2, D1
            elif pkt_light > -0.16:
                c_top, c_body, c_under, c_crev = M1, M2, D1, D2
            elif pkt_light > -0.34:
                c_top, c_body, c_under, c_crev = M2, D1, D2, D2
            else:
                c_top, c_body, c_under, c_crev = D1, D2, D2, D2

            # First tuck 1px dark leaf-crevice shadow directly beneath/right of this packet onto existing foliage
            if p_i > 0:
                for ox, oy in stamp:
                    cx_p, cy_p = ix + ox + 1, iy + oy + 1
                    if 0 <= cx_p < cv.w and 0 <= cy_p < cv.h and mask[cy_p][cx_p]:
                        if (cx_p + cy_p + p_i) % 3 != 0:
                            cv.put(cx_p, cy_p, c_crev)

            # Stamp the leaf packet itself
            for ox, oy in stamp:
                tx, ty = ix + ox, iy + oy
                if not (0 <= tx < cv.w and 0 <= ty < cv.h):
                    continue
                mask[ty][tx] = True
                if ox <= 0 and oy <= -1:
                    col = c_top
                elif ox + oy <= 0:
                    col = c_body
                elif oy >= 1 and ox >= 0:
                    col = c_under
                else:
                    col = c_body
                cv.put(tx, ty, col)

    # Clean up any accidental 1px isolated floating pixel or 1px pinhole inside dense boughs
    for y in range(1, cv.h - 1):
        for x in range(1, cv.w - 1):
            nbrs = mask[y - 1][x] + mask[y + 1][x] + mask[y][x - 1] + mask[y][x + 1]
            if not mask[y][x] and nbrs == 4:
                mask[y][x] = True
                cv.put(x, y, D2)
            elif mask[y][x] and nbrs == 0:
                mask[y][x] = False
                cv.put(x, y, (0, 0, 0, 0))

    # Pass 2: Selective Outlining (Sel-Out) matching mc-c-city-tree-keyaki.png!
    # Upper-left sunlit outer silhouette uses mid-dark leaf tone (M2/D1);
    # right & bottom shadow edges get crisp 1px `outline_col`.
    for y in range(cv.h):
        for x in range(cv.w):
            if not mask[y][x]:
                continue
            sky_l = (x == 0) or not mask[y][x - 1]
            sky_r = (x == cv.w - 1) or not mask[y][x + 1]
            sky_u = (y == 0) or not mask[y - 1][x]
            sky_d = (y == cv.h - 1) or not mask[y + 1][x]
            if not (sky_l or sky_r or sky_u or sky_d):
                continue

            if sky_d or sky_r or (y > int(cv.h * 0.40) and sky_l):
                cv.put(x, y, outline_col)
            else:
                cur = cv.get(x, y)
                if cur in (H, L):
                    cv.put(x, y, M2)
                elif cur == M1 and sky_u:
                    cv.put(x, y, M2)


def draw_textured_trunk(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w_top: float,
    half_w_bot: float,
    cols: tuple[Color, Color, Color, Color, Color],
    limbs: Sequence[tuple[int, int, int, int]] = (),
    banded_cherry: bool = False,
    furrowed_pale: bool = False,
) -> None:
    """Sculpted bark trunk with root flare, upper forked limbs, and cylindrical bark shading."""
    c_hi, c_mid, c_sh, c_deep, c_out = cols

    for x0, y0, x1, y1 in limbs:
        dx = x1 - x0
        steps = max(abs(dx), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            lx = int(round(x0 + dx * t))
            ly = int(round(y0 + (y1 - y0) * t))
            cv.put(lx - 1, ly, c_mid)
            cv.put(lx, ly, c_sh)
            cv.put(lx + 1, ly, c_out)

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1, y_bot - y_top)
        flare = (max(0.0, (t - 0.60) / 0.40) ** 1.7) * (half_w_bot - half_w_top)
        hw = half_w_top + flare
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl:
                cv.put(x, y, c_out if t < 0.15 else c_deep)
            elif x == xr:
                cv.put(x, y, c_out)
            else:
                u = (x - xl) / span
                if u < 0.34:
                    col = c_hi if (t > 0.18 and (y % 4 != 0)) else c_mid
                elif u < 0.65:
                    col = c_mid
                else:
                    col = c_sh if u < 0.84 else c_deep

                if t < 0.16:
                    col = c_deep if u >= 0.45 else c_sh

                if banded_cherry and (y % 3 == 1) and 0.25 <= u <= 0.72 and t > 0.15:
                    col = c_hi if u < 0.5 else c_deep
                elif furrowed_pale and ((x + y) % 3 == 0) and 0.30 <= u <= 0.75:
                    col = c_sh if u < 0.55 else c_deep
                elif not banded_cherry and not furrowed_pale:
                    if (y == y_top + (y_bot - y_top) // 2) and x == cx:
                        col = c_out

                cv.put(x, y, col)

        if y == y_bot:
            cv.put(xl + 1, y, c_mid)
            cv.put(cx, y, c_out)
            cv.put(xr - 1, y, c_deep)


# ---------------------------------------------------------------------------
# 1. mo2k-c20-tree-zelkova-sum (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_zelkova_sum() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(cv, cx=25, cy=56, rx=17.5, ry=5.2, seed=101)
    draw_iron_grate_34(cv, cx=24, top_y=49, half_w=13, depth_h=10, collar_r=4)

    bark_cols = (
        P["earth"][2],     # #8d6b4f
        P["soil"][3],      # #7e5c44
        P["darkwood"][5],  # #744e3c
        P["darkwood"][3],  # #462a28
        P["yellow"][0],    # #4a3020
    )
    draw_textured_trunk(
        cv, cx=24, y_top=38, y_bot=55, half_w_top=2.5, half_w_bot=4.6,
        cols=bark_cols,
        limbs=[(23, 41, 16, 34), (25, 41, 32, 34), (24, 39, 23, 32)],
    )

    tones = [
        P["green"][4],    # #68bc74 H
        P["green"][3],    # #3c9858 L
        P["lawn"][2],     # #3d7b39 M1
        P["foliage"][3],  # #2f6a36 M2
        P["foliage"][2],  # #204c2c D1
        P["foliage"][1],  # #163428 D2
        P["foliage"][0],  # #0e2024 D3
    ]
    # 9 distinct multi-lobed boughs with deep keyaki-style sky indentations between top crown & shoulders!
    boughs = [
        (24.0, 22.0, 14.5, 11.5, 0.22),  # 0: deep interior bridge reaching solidly up to top crown
        ( 9.5, 30.2,  7.8,  6.6, 0.42),  # 1: lower-left hanging lobe
        (37.5, 30.0,  8.0,  6.8, 0.26),  # 2: lower-right shaded lobe
        (11.5, 16.0,  8.4,  7.0, 0.84),  # 3: upper-left sunlit shoulder lobe
        (36.0, 16.0,  8.4,  6.8, 0.62),  # 4: upper-right shoulder lobe
        (23.8,  8.2,  7.8,  6.8, 0.90),  # 5: distinct apical top crown (solidly anchored, indented shoulders!)
        ( 7.8, 22.8,  6.8,  5.8, 0.68),  # 6: far-left mid bough
        (39.2, 23.0,  6.8,  5.8, 0.38),  # 7: far-right mid bough
        (23.8, 33.0,  8.0,  6.2, 0.44),  # 8: front-bottom drooping central pouch
        (17.5, 20.8,  8.4,  7.0, 0.92),  # 9: prime front-left sunlit bough
        (30.0, 21.5,  8.0,  6.6, 0.66),  # 10: front-right overlapping bough
    ]
    render_clustered_canopy(cv, boughs, tones, outline_col=P["moss"][0], seed=1105, serration=1.20)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. mo2k-c20-tree-ginkgo-aut (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_ginkgo_aut() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(cv, cx=25, cy=56, rx=16.8, ry=5.0, seed=202)
    draw_granite_curb_pit_34(cv, cx=24, top_y=49, half_w=13, depth_h=10)

    ginkgo_bark = (
        P["stone"][5],
        P["cedar"][4],
        P["straw"][2],
        P["stone"][2],
        P["wood"][2],
    )
    draw_textured_trunk(
        cv, cx=24, y_top=38, y_bot=55, half_w_top=2.3, half_w_bot=4.2,
        cols=ginkgo_bark,
        limbs=[(23, 40, 18, 33), (25, 40, 30, 34)],
        furrowed_pale=True,
    )

    for fx, fy, fc in [
        (14, 53, P["yellow"][4]), (15, 53, P["yellow"][3]),
        (17, 55, P["yellow"][5]), (18, 55, P["orange"][4]),
        (28, 53, P["yellow"][4]), (30, 54, P["orange"][3]),
        (32, 55, P["yellow"][3]), (12, 57, P["yellow"][4]),
        (20, 57, P["yellow"][5]), (29, 58, P["yellow"][3]),
        (35, 58, P["orange"][4]), (38, 57, P["yellow"][3]),
        (15, 59, P["orange"][3]), (26, 60, P["yellow"][4]),
    ]:
        cv.put(fx, fy, fc)

    ginkgo_tones = [
        P["yellow"][5],   # #f8eca0 H
        P["yellow"][4],   # #ecd060 L
        P["yellow"][3],   # #d4ac38 M1
        P["orange"][4],   # #e8a448 M2
        P["yellow"][2],   # #aa8024 D1
        P["orange"][2],   # #a85420 D2
        P["yellow"][1],   # #7a5420 D3
    ]
    # Flame/ascending fan-bough Korean Ginkgo silhouette
    boughs = [
        (24.0, 21.5, 12.2, 13.0, 0.22),
        (11.5, 31.0,  7.4,  6.2, 0.38),
        (35.8, 31.5,  7.4,  6.2, 0.24),
        (12.2, 19.8,  7.8,  7.0, 0.80),
        (35.2, 20.2,  7.8,  6.8, 0.50),
        (15.5, 11.2,  6.6,  6.2, 0.88),
        (31.8, 11.8,  6.6,  6.0, 0.60),
        (23.8,  7.0,  6.6,  6.0, 0.94),
        (23.6, 33.8,  7.6,  5.6, 0.40),
        (18.5, 22.5,  7.8,  6.8, 0.88),
        (29.0, 23.8,  7.4,  6.4, 0.58),
    ]
    render_clustered_canopy(cv, boughs, ginkgo_tones, outline_col=P["yellow"][0], seed=2208, serration=1.25)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. mo2k-c20-tree-cherry-spr (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_cherry_spr() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(cv, cx=25, cy=56, rx=18.2, ry=5.2, seed=303)
    draw_granite_curb_pit_34(cv, cx=24, top_y=49, half_w=13, depth_h=10)

    cherry_bark = (
        P["kinari"][2],
        P["darkwood"][5],
        P["darkwood"][3],
        P["brick"][0],
        P["darkwood"][1],
    )
    draw_textured_trunk(
        cv, cx=24, y_top=36, y_bot=55, half_w_top=2.4, half_w_bot=4.4,
        cols=cherry_bark,
        limbs=[(23, 39, 13, 31), (25, 39, 35, 31), (24, 38, 22, 29)],
        banded_cherry=True,
    )

    for px, py, pc in [
        (13, 53, P["pink"][5]), (16, 54, P["kinari"][5]), (19, 55, P["pink"][4]),
        (28, 53, P["pink"][5]), (31, 55, P["white"][6]), (33, 54, P["pink"][4]),
        (11, 57, P["pink"][5]), (15, 58, P["pink"][4]), (22, 57, P["kinari"][5]),
        (27, 58, P["pink"][5]), (34, 58, P["pink"][4]), (39, 57, P["pink"][5]),
        (18, 60, P["pink"][4]), (30, 60, P["kinari"][5]),
    ]:
        cv.put(px, py, pc)

    sakura_tones = [
        P["white"][6],    # #fcfaf4 H
        P["pink"][5],     # #f4c8cc L
        P["kinari"][4],   # #ecd6c6 M1
        P["pink"][4],     # #e09aa8 M2
        P["pink"][3],     # #c47088 D1
        P["pink"][2],     # #984c6a D2
        P["pink"][1],     # #6a3050 D3
    ]
    boughs = [
        (24.0, 21.0, 15.0, 10.6, 0.28),
        ( 8.5, 27.8,  7.8,  6.2, 0.48),
        (39.0, 28.2,  7.8,  6.2, 0.30),
        (12.0, 15.5,  8.6,  6.8, 0.88),
        (35.8, 16.0,  8.4,  6.6, 0.60),
        (24.0,  8.8,  8.2,  6.4, 0.94),
        (16.2, 31.2,  7.0,  5.4, 0.44),
        (31.8, 31.5,  7.0,  5.4, 0.34),
        (17.8, 20.5,  8.4,  6.6, 0.92),
        (29.8, 21.5,  8.2,  6.4, 0.66),
    ]
    render_clustered_canopy(cv, boughs, sakura_tones, outline_col=P["pink"][0], seed=3314, serration=1.15)

    for bx, by in [(19, 34), (20, 35), (28, 35), (27, 36)]:
        cv.put(bx, by, P["brick"][0])
    for gx, gy, gc in [
        (11, 21, P["foliage"][5]), (12, 21, P["foliage"][4]),
        (25, 13, P["foliage"][5]), (33, 23, P["foliage"][4]),
        (16, 28, P["foliage"][4]), (36, 18, P["foliage"][4]),
    ]:
        if cv.opaque(gx, gy):
            cv.put(gx, gy, gc)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. mo2k-c20-tree-maple-red (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_maple_red() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(cv, cx=25, cy=56, rx=17.2, ry=5.0, seed=404)
    draw_iron_grate_34(cv, cx=24, top_y=49, half_w=13, depth_h=10, collar_r=4)

    maple_bark = (
        P["stone"][4],
        P["cha"][4],
        P["cha"][2],
        P["cha"][1],
        P["darkwood"][1],
    )
    draw_textured_trunk(
        cv, cx=24, y_top=41, y_bot=55, half_w_top=2.2, half_w_bot=4.2,
        cols=maple_bark,
        limbs=[
            (23, 43, 16, 32),
            (24, 42, 23, 30),
            (25, 43, 32, 33),
            (18, 36, 12, 30),
            (30, 36, 36, 31),
        ],
    )

    for fx, fy, fc in [
        (14, 52, P["red"][4]), (17, 55, P["orange"][4]), (29, 53, P["red"][3]),
        (33, 55, P["maple"][4]), (12, 57, P["red"][3]), (20, 58, P["orange"][4]),
        (28, 58, P["red"][4]), (36, 57, P["maple"][3]), (24, 60, P["red"][3]),
    ]:
        cv.put(fx, fy, fc)

    maple_tones = [
        P["orange"][5],   # #f6cc7c H
        P["orange"][4],   # #e8a448 L
        P["red"][4],      # #d86a44 M1
        P["red"][3],      # #b84434 M2
        P["maple"][3],    # #942c30 D1
        P["maple"][2],    # #701c2c D2
        P["maple"][1],    # #4c1428 D3
    ]
    boughs = [
        (23.5, 20.2, 13.4, 10.2, 0.26),
        ( 9.0, 27.5,  7.8,  5.8, 0.52),
        (38.0, 28.5,  8.0,  5.8, 0.30),
        (12.8, 15.2,  8.4,  6.4, 0.88),
        (35.0, 16.2,  8.2,  6.2, 0.58),
        (22.8,  8.6,  8.0,  6.0, 0.94),
        (23.5, 32.5,  7.0,  5.0, 0.38),
        (17.5, 21.8,  8.0,  6.2, 0.90),
        (30.2, 22.5,  7.8,  6.0, 0.60),
    ]
    render_clustered_canopy(cv, boughs, maple_tones, outline_col=P["maple"][0], seed=4411, serration=1.25)

    for lx, ly, lc in [
        (17, 34, P["cha"][2]), (18, 35, P["cha"][1]), (18, 36, P["darkwood"][1]),
        (30, 35, P["cha"][2]), (29, 36, P["cha"][1]), (29, 37, P["darkwood"][1]),
    ]:
        cv.put(lx, ly, lc)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. mo2k-c20-tree-pine-kr (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def draw_pine_needle_pad(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    brightness: float,
    seed: int,
) -> None:
    """
    Organic Korean Red Pine cloud-pad assembled from overlapping mini needle-fan
    sub-cushions so BOTH the top needle crown AND the scalloped bottom edge look
    hand-sculpted (never a ruler-flat horizontal line or 1px picket comb!).
    """
    rng = random.Random(seed)
    H = P["green"][4]      # #68bc74
    L = P["teal"][3]       # #3c9888
    M1 = P["green"][3]     # #3c9858
    M2 = P["green"][2]     # #247048
    D1 = P["green"][1]     # #164838
    D2 = P["foliage"][1]   # #163428
    OUT = P["green"][0]    # #0e2a2c

    # 5~7 overlapping needle-fan mounds across the horizontal cloud pad
    n_cushions = max(5, int(rx * 0.75))
    cushions: list[tuple[float, float, float, float]] = []
    for k in range(n_cushions):
        u = (k / max(1, n_cushions - 1)) * 2.0 - 1.0  # [-1 .. +1]
        # Arch higher in center, droop slightly at outer tips + organic vertical jitter
        arch_y = -0.25 * ry * (1.0 - u * u) + rng.uniform(-0.6, 0.7)
        sx = cx + u * (rx * 0.74)
        sy = cy + arch_y
        srx = rx * rng.uniform(0.32, 0.42)
        sry = ry * rng.uniform(0.68, 0.88)
        cushions.append((sx, sy, srx, sry))

    # Sort cushions back-to-front (right-to-left / bottom-to-top) so left sunlit fans overlap right fans
    cushions.sort(key=lambda c: -(c[0] * 0.4 + c[1]))

    pad_pts: set[tuple[int, int]] = set()
    for c_i, (sx, sy, srx, sry) in enumerate(cushions):
        c_pts: list[tuple[int, int]] = []
        for y in range(max(0, int(sy - sry - 2)), min(cv.h, int(sy + sry + 2))):
            for x in range(max(0, int(sx - srx - 2)), min(cv.w, int(sx + srx + 2))):
                dx = (x - sx) / max(1.0, srx)
                dy = (y - sy) / max(1.0, sry)
                if dy > 0:
                    dy *= 1.22  # plump cushion bottom, still rounded per cushion (scalloped pad bottom!)
                if dx * dx + dy * dy <= 1.0:
                    c_pts.append((x, y))

        # Add natural 2px wide pine-needle fan tufts along top of each cushion (4-connected to cushion!)
        ix = int(round(sx))
        iy_top = int(round(sy - sry))
        for ox, oy in [(-1, 0), (0, 0), (1, 0)]:
            if 0 <= ix + ox < cv.w and 0 <= iy_top + oy < cv.h and (ix + ox, iy_top + oy + 1) in c_pts:
                c_pts.append((ix + ox, iy_top + oy))

        # Tuck 1px dark pine crevice where this cushion overlaps an adjacent cushion
        if c_i > 0:
            for x, y in c_pts:
                if (x + 1, y + 1) in pad_pts:
                    cv.put(x + 1, y + 1, D2)

        for x, y in c_pts:
            pad_pts.add((x, y))
            lx = (x - sx) / max(1.0, srx)
            ly = (y - sy) / max(1.0, sry)
            gx = (x - cx) / max(1.0, rx)
            lit = -0.35 * lx - 0.72 * ly - 0.22 * gx + 0.38 * (brightness - 0.5)
            # Clustered 2px pine-needle texture
            tuft_boost = 0.14 if (((x // 2) + y + c_i) % 3 == 0) else 0.0
            val = lit + tuft_boost
            if val > 0.50 and brightness > 0.48:
                col = H
            elif val > 0.22:
                col = L if (x + c_i) % 2 == 0 else M1
            elif val > -0.05:
                col = M2
            elif val > -0.30:
                col = D1
            else:
                col = D2
            cv.put(x, y, col)

    # Selective outline along scalloped bottom & right edges
    for x, y in pad_pts:
        sky_d = (x, y + 1) not in pad_pts
        sky_r = (x + 1, y) not in pad_pts
        sky_u = (x, y - 1) not in pad_pts
        if sky_d or sky_r:
            cv.put(x, y, OUT)
        elif sky_u and cv.get(x, y) == H:
            cv.put(x, y, M1)


def gen_pine_kr() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(cv, cx=25, cy=56, rx=17.5, ry=5.0, seed=505)
    draw_granite_curb_pit_34(cv, cx=24, top_y=49, half_w=13, depth_h=10)

    # Mossy landscape garden rocks inside the granite plaza curb
    for rx, ry, rw, rh in [(16, 53, 4, 3), (31, 54, 4, 2)]:
        for dy in range(-rh + 1, 2):
            for dx in range(-rw + 1, rw):
                if abs(dx) + abs(dy) * 1.5 <= rw:
                    px, py = rx + dx, ry + dy
                    rc = P["stone"][4] if (dx < 0 and dy < 0) else (P["stone"][3] if dy <= 0 else P["stone"][1])
                    if dy <= -1 and (dx + dy) % 2 == 0:
                        rc = P["moss"][3] if dx <= 0 else P["moss"][2]
                    cv.put(px, py, rc)
    for mx, my, mc in [
        (19, 54, P["moss"][3]), (20, 55, P["moss"][2]), (27, 55, P["moss"][3]),
        (28, 55, P["moss"][2]), (14, 55, P["moss"][1]), (33, 55, P["moss"][2]),
    ]:
        cv.put(mx, my, mc)

    # Rear mid-left needle pad behind the S-curved trunk
    draw_pine_needle_pad(cv, cx=16.5, cy=20.5, rx=7.2, ry=3.8, brightness=0.40, seed=520)

    def pine_trunk_x(y: int) -> float:
        if y >= 41:
            t = (55 - y) / 14.0
            return 23.5 - 5.2 * math.sin(t * math.pi * 0.65)
        elif y >= 25:
            t = (41 - y) / 16.0
            return 18.8 + 8.0 * (0.5 - 0.5 * math.cos(t * math.pi))
        else:
            t = (25 - y) / 14.0
            return 26.8 - 4.0 * t

    for x0, y0, x1, y1 in [
        (19, 39, 10, 33),
        (24, 33, 36, 30),
        (26, 25, 37, 20),
        (24, 21, 12, 14),
    ]:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            bx = int(round(x0 + (x1 - x0) * t))
            by = int(round(y0 + (y1 - y0) * t))
            cv.put(bx, by - 1, P["rooftile"][4])
            cv.put(bx, by, P["brick"][3])
            cv.put(bx, by + 1, P["darkwood"][1])

    for y in range(11, 56):
        cx_t = pine_trunk_x(y)
        t = (y - 11) / 44.0
        hw = 1.4 + 1.8 * t + (1.4 * ((t - 0.72) / 0.28) ** 1.6 if t > 0.72 else 0.0)
        xl, xr = int(round(cx_t - hw)), int(round(cx_t + hw))
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl:
                cv.put(x, y, P["wood"][2])
            elif x == xr:
                cv.put(x, y, P["darkwood"][1])
            else:
                u = (x - xl) / span
                plate = ((y // 2) + x) % 3 == 0
                if u < 0.38:
                    col = P["rooftile"][4] if not plate else P["cedar"][4]
                elif u < 0.70:
                    col = P["rooftile"][3] if not plate else P["brick"][3]
                else:
                    col = P["wood"][2]
                cv.put(x, y, col)

    # 6 sculpted cloud-like Korean Red Pine pads with scalloped bottoms & open air windows!
    draw_pine_needle_pad(cv, cx=10.5, cy=32.0, rx=8.2, ry=3.8, brightness=0.62, seed=521)
    draw_pine_needle_pad(cv, cx=36.5, cy=29.2, rx=8.6, ry=4.0, brightness=0.48, seed=522)
    draw_pine_needle_pad(cv, cx=36.5, cy=18.5, rx=8.0, ry=3.8, brightness=0.64, seed=523)
    draw_pine_needle_pad(cv, cx=12.2, cy=13.5, rx=8.4, ry=4.0, brightness=0.86, seed=524)
    draw_pine_needle_pad(cv, cx=25.5, cy=24.0, rx=7.2, ry=3.6, brightness=0.72, seed=525)
    draw_pine_needle_pad(cv, cx=23.5, cy= 7.2, rx=9.8, ry=4.4, brightness=0.92, seed=526)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. mo2k-c20-tree-snow-win (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def draw_snow_bough_cluster(
    cv: Canvas,
    bx: float,
    by: float,
    rx: float,
    ry: float,
    lit_bias: float,
    seed: int,
) -> None:
    """
    Draws one individual snow-laden evergreen bough cluster:
    - Deep winter teal-emerald needle tufts hanging below
    - Plump, sculpted white & powder-blue snow pillow resting on top of the bough!
    """
    rng = random.Random(seed)
    sub_blobs = [(bx, by, rx * 0.85, ry * 0.85)]
    for k in range(5):
        ang = (2.0 * math.pi * k / 5) + rng.uniform(-0.25, 0.25)
        sub_blobs.append((
            bx + math.cos(ang) * rx * 0.45,
            by + math.sin(ang) * ry * 0.42,
            rx * rng.uniform(0.42, 0.54),
            ry * rng.uniform(0.45, 0.56),
        ))

    pts: set[tuple[int, int]] = set()
    min_y_at_x: dict[int, int] = {}
    max_y_at_x: dict[int, int] = {}

    for y in range(max(0, int(by - ry - 2)), min(cv.h, int(by + ry + 3))):
        for x in range(max(0, int(bx - rx - 2)), min(cv.w, int(bx + rx + 3))):
            for sx, sy, srx, sry in sub_blobs:
                dx = (x - sx) / max(1.0, srx)
                dy = (y - sy) / max(1.0, sry)
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
                    min_y_at_x[x] = min(min_y_at_x.get(x, 999), y)
                    max_y_at_x[x] = max(max_y_at_x.get(x, -999), y)
                    break

    # Dark evergreen crevice shadow directly under this bough onto lower boughs
    for x, y in pts:
        if (x, y + 1) not in pts and cv.opaque(x, y + 1):
            cv.put(x, y + 1, P["midori"][0])

    for x, y in pts:
        top_y = min_y_at_x[x]
        bot_y = max_y_at_x[x]
        col_h = max(1, bot_y - top_y + 1)
        from_bot = bot_y - y
        lx = (x - bx) / max(1.0, rx)
        ly = (y - by) / max(1.0, ry)

        # Bottom 35~45% of each bough shows lush deep teal-green evergreen needles peeking under snow pillow!
        green_h = max(2, int(round(col_h * 0.38)) + ((x + seed) % 2))
        if from_bot < green_h and (y - top_y) >= 2:
            if from_bot == 0:
                col = P["midori"][0] if lx >= -0.25 else P["midori"][1]
            elif from_bot == 1:
                col = P["teal"][1] if (lx < 0.1 and lit_bias > 0.35) else P["midori"][1]
            else:
                col = P["teal"][2] if lx < 0.15 else P["midori"][2]
            cv.put(x, y, col)
        else:
            # Plump snow pillow cap resting on top of this bough!
            is_snow_lip = (from_bot == green_h and (y - top_y) >= 2)
            sky_r = (x + 1, y) not in pts
            sky_u = (x, y - 1) not in pts
            snow_lit = -0.52 * lx - 0.55 * ly + 0.42 * (lit_bias - 0.5)
            if is_snow_lip:
                col = P["coolwhite"][2] if lx < 0.1 else P["coolwhite"][1]
            elif sky_r and lx > 0.2:
                col = P["coolwhite"][2]
            elif sky_u and lx < 0.0:
                col = P["coolwhite"][5]
            elif snow_lit > 0.22:
                col = P["white"][6]
            elif snow_lit > -0.02:
                col = P["coolwhite"][5]
            elif snow_lit > -0.24:
                col = P["coolwhite"][4]
            else:
                col = P["coolwhite"][3] if snow_lit > -0.40 else P["tile"][5]
            cv.put(x, y, col)


def gen_snow_win() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(
        cv, cx=25, cy=56, rx=17.5, ry=5.0, seed=606,
        inner_col=P["asphalt"][1], outer_col=P["pavement"][1],
    )
    draw_granite_curb_pit_34(cv, cx=24, top_y=49, half_w=13, depth_h=10)

    # White snow drifts piled inside the stone curb pit & along the curb top rim
    for x in range(12, 37):
        drift_h = 1 + ((x * 5) % 2)
        for dy in range(drift_h):
            sc = P["white"][6] if (x < 25 and dy == 0) else P["coolwhite"][4]
            cv.put(x, 53 + dy, sc)
        if x % 3 != 0:
            cv.put(x, 49, P["white"][6] if x < 26 else P["coolwhite"][4])
            cv.put(x, 56, P["white"][6] if x < 24 else P["coolwhite"][3])

    spruce_bark = (
        P["wood"][4],
        P["darkwood"][5],
        P["darkwood"][3],
        P["darkwood"][2],
        P["darkwood"][1],
    )
    draw_textured_trunk(cv, cx=24, y_top=41, y_bot=55, half_w_top=2.5, half_w_bot=4.3, cols=spruce_bark)

    # Solid deep winter evergreen spruce interior core cone so ZERO empty sky holes exist between snow whorls!
    for y in range(6, 44):
        t = (y - 6) / 37.0
        hw = int(round(1.8 + 14.2 * (t ** 0.92)))
        for x in range(24 - hw, 24 + hw + 1):
            c = P["midori"][1] if (x < 24 and (x + y) % 3 == 0) else P["midori"][0]
            cv.put(x, y, c)

    # 15 tightly overlapping snow-pillow evergreen bough clusters (bottom-to-top, back-to-front)!
    snow_boughs = [
        # Tier 1 (lowest wide evergreen skirt y=32..45)
        (10.5, 38.5, 7.2, 5.4, 0.58, 621),
        (37.2, 38.8, 7.4, 5.4, 0.32, 622),
        (17.5, 40.2, 6.8, 5.0, 0.52, 633),
        (30.2, 40.2, 6.8, 5.0, 0.38, 634),
        (24.0, 40.8, 7.2, 5.2, 0.48, 623),
        # Tier 2 (lower-mid whorls y=23..36)
        (12.8, 30.2, 6.8, 5.2, 0.74, 624),
        (35.0, 30.6, 6.8, 5.2, 0.42, 625),
        (19.2, 31.8, 6.4, 4.8, 0.68, 635),
        (28.8, 32.0, 6.4, 4.8, 0.50, 636),
        # Tier 3 (upper-mid whorls y=15..27)
        (15.5, 21.8, 6.4, 5.0, 0.84, 627),
        (32.2, 22.2, 6.4, 5.0, 0.54, 628),
        (23.8, 23.2, 6.8, 5.0, 0.78, 629),
        # Tier 4 (upper crown & spire peak y=2..18)
        (18.8, 14.2, 5.8, 4.8, 0.90, 630),
        (28.8, 14.6, 5.8, 4.8, 0.64, 631),
        (23.8,  7.5, 5.6, 5.6, 0.96, 632),
    ]
    for bx, by, rx, ry, lb, sd in snow_boughs:
        draw_snow_bough_cluster(cv, bx, by, rx, ry, lb, sd)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. mo2k-c20-tree-sidewalk-gr (2x3 = 32x48, tree-sidewalk)
# ---------------------------------------------------------------------------

def gen_sidewalk_gr() -> Image.Image:
    cv = Canvas(32, 48)
    draw_cast_shadow(cv, cx=17, cy=42, rx=11.5, ry=3.6, seed=707)
    draw_granite_curb_pit_34(cv, cx=16, top_y=37, half_w=10, depth_h=8)

    bark_cols = (
        P["earth"][2],
        P["soil"][3],
        P["darkwood"][5],
        P["darkwood"][3],
        P["yellow"][0],
    )
    draw_textured_trunk(
        cv, cx=16, y_top=25, y_bot=41, half_w_top=1.5, half_w_bot=2.6,
        cols=bark_cols,
        limbs=[(15, 27, 11, 23), (17, 27, 21, 23)],
    )

    # Wooden staking support poles + crossbar + dark burlap tie band
    for sx, lit_c, sh_c in [(10, P["cedar"][5], P["cedar"][3]), (21, P["cedar"][4], P["cedar"][2])]:
        for y in range(28, 41):
            cv.put(sx, y, lit_c)
            cv.put(sx + 1, y, sh_c)
        cv.put(sx, 27, P["cedar"][6])
        cv.put(sx + 1, 27, P["cedar"][4])

    cv.hline(11, 21, 31, P["cedar"][5])
    cv.hline(11, 21, 32, P["cedar"][2])
    for tx in (10, 11, 15, 16, 17, 21, 22):
        cv.put(tx, 31, P["kuro"][2] if tx in (10, 15, 21) else P["kuro"][1])
        cv.put(tx, 32, P["kuro"][1])

    tones = [
        P["green"][4],    # H
        P["foliage"][5],  # L
        P["green"][3],    # M1
        P["lawn"][2],     # M2
        P["foliage"][3],  # D1
        P["foliage"][1],  # D2
        P["foliage"][0],  # D3
    ]
    boughs = [
        (16.0, 15.0, 8.8, 7.2, 0.24),
        ( 6.8, 20.2, 5.4, 4.6, 0.42),
        (24.8, 20.5, 5.4, 4.6, 0.26),
        ( 9.0, 11.2, 5.6, 4.8, 0.86),
        (23.0, 11.6, 5.6, 4.6, 0.56),
        (16.0,  6.2, 5.4, 4.5, 0.92),
        (16.0, 22.4, 5.6, 4.2, 0.40),
        (12.8, 14.8, 5.6, 4.6, 0.90),
        (19.8, 15.6, 5.4, 4.4, 0.62),
    ]
    render_clustered_canopy(cv, boughs, tones, outline_col=P["moss"][0], seed=7709, serration=1.20)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. mo2k-c20-tree-sidewalk-pk (2x3 = 32x48, tree-sidewalk)
# ---------------------------------------------------------------------------

def gen_sidewalk_pk() -> Image.Image:
    cv = Canvas(32, 48)
    draw_cast_shadow(cv, cx=17, cy=42, rx=11.5, ry=3.6, seed=808)
    draw_iron_grate_34(cv, cx=16, top_y=37, half_w=10, depth_h=8, collar_r=3)

    for px, py, pc in [
        (9, 40, P["pink"][5]), (12, 42, P["white"][6]), (21, 40, P["pink"][4]),
        (23, 43, P["kinari"][5]), (11, 44, P["pink"][5]), (20, 45, P["pink"][4]),
    ]:
        cv.put(px, py, pc)

    mag_bark = (
        P["stone"][4],
        P["stone"][3],
        P["wood"][3],
        P["darkwood"][3],
        P["darkwood"][1],
    )
    draw_textured_trunk(
        cv, cx=16, y_top=26, y_bot=41, half_w_top=1.5, half_w_bot=2.5,
        cols=mag_bark,
        limbs=[(15, 28, 10, 22), (17, 28, 22, 22), (16, 26, 15, 20)],
    )

    blossom_tones = [
        P["white"][6],    # H
        P["cream"][6],    # L
        P["kinari"][4],   # M1
        P["pink"][5],     # M2
        P["pink"][4],     # D1
        P["pink"][2],     # D2
        P["pink"][1],     # D3
    ]
    boughs = [
        (16.0, 15.5, 8.0, 6.2, 0.24),
        ( 6.8, 20.0, 4.8, 4.0, 0.48),
        (24.8, 20.5, 4.8, 4.0, 0.28),
        ( 9.2, 10.8, 5.2, 4.4, 0.88),
        (22.8, 11.4, 5.0, 4.2, 0.58),
        (16.0,  5.2, 4.8, 4.0, 0.94),
        (16.2, 22.2, 4.6, 3.8, 0.44),
        (12.8, 14.8, 5.0, 4.2, 0.90),
        (19.8, 15.6, 4.8, 4.0, 0.62),
    ]
    render_clustered_canopy(cv, boughs, blossom_tones, outline_col=P["pink"][1], seed=8815, serration=1.25)

    for bx, by in [(12, 23), (20, 23)]:
        cv.put(bx, by, P["darkwood"][2])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. mo2k-c20-tree-palm-jeju (3x4 = 48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def draw_connected_line(cv: Canvas, x0: int, y0: int, x1: int, y1: int, cols: Sequence[Color]) -> None:
    """Draws a guaranteed 4/8-connected pixel line fading along `cols` with zero detached pixels."""
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    steps = max(dx, dy, 1)
    for s in range(steps + 1):
        t = s / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        ci = min(len(cols) - 1, int(t * len(cols)))
        cv.put(x, y, cols[ci])


def draw_palm_frond(
    cv: Canvas,
    x0: float,
    y0: float,
    cx1: float,
    cy1: float,
    x2: float,
    y2: float,
    rib_col: Color,
    leaf_hi: Color,
    leaf_mid: Color,
    leaf_dark: Color,
    pinna_len: int,
) -> None:
    """
    Lush arching palm frond with continuous midrib spine and cleanly attached,
    gracefully drooping serrated pinnae (zero floating pixels!).
    """
    steps = 40
    spine: list[tuple[int, int, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * x0 + 2 * mt * t * cx1 + t * t * x2
        by = mt * mt * y0 + 2 * mt * t * cy1 + t * t * y2
        ix, iy = int(round(bx)), int(round(by))
        if not spine or (spine[-1][0], spine[-1][1]) != (ix, iy):
            spine.append((ix, iy, t))

    side_dir = 1 if x2 >= x0 else -1

    # First draw hanging & upper pinnae anchored directly to spine pixels
    for idx, (sx, sy, t) in enumerate(spine):
        if 1 <= idx <= len(spine) - 2 and (idx % 2 == 1):
            env = math.sin(t * math.pi) ** 0.58
            plen = max(2, int(round(pinna_len * env)))
            # Hanging serrated leaflet sweeping slightly outward & straight down
            end_x = sx + side_dir * max(0, plen // 3)
            end_y = sy + plen
            draw_connected_line(cv, sx, sy, end_x, end_y, [leaf_hi, leaf_mid, leaf_mid, leaf_dark])

            # Upper V-blade leaflet near crown/arch crest for lush 3D frond volume
            if t < 0.72 and (idx % 3 != 0):
                up_len = max(1, (plen + 1) // 2)
                draw_connected_line(
                    cv, sx, sy,
                    sx + side_dir * (1 if up_len >= 2 else 0),
                    sy - up_len,
                    [leaf_hi, leaf_hi, leaf_mid],
                )

    # Paint crisp continuous midrib spine on top so every frond arch reads cleanly
    for sx, sy, t in spine:
        cv.put(sx, sy, rib_col if t < 0.68 else leaf_hi)


def gen_palm_jeju() -> Image.Image:
    cv = Canvas(48, 64)
    draw_cast_shadow(cv, cx=26, cy=56, rx=16.8, ry=4.8, seed=909)
    draw_granite_curb_pit_34(cv, cx=24, top_y=49, half_w=13, depth_h=10, basalt=True)

    for px, py, pc in [
        (15, 54, P["stone"][3]), (18, 55, P["pavement"][3]),
        (29, 54, P["stone"][2]), (32, 55, P["moss"][2]), (14, 55, P["moss"][2]),
    ]:
        cv.put(px, py, pc)

    # Gently S-curved ringed Jeju Washingtonia boulevard palm trunk (y=19..55)
    def palm_x(y: int) -> float:
        t = (55 - y) / 36.0
        return 24.0 - 2.2 * math.sin(t * math.pi * 0.85) + 1.0 * (t ** 2)

    for y in range(19, 56):
        cx_t = palm_x(y)
        t = (y - 19) / 36.0
        crown_swell = 1.4 * (1.0 - (y - 19) / 6.0) if y <= 25 else 0.0
        root_flare = 1.6 * ((t - 0.80) / 0.20) ** 1.5 if t > 0.80 else 0.0
        hw = 2.4 + 0.7 * t + crown_swell + root_flare
        xl, xr = int(round(cx_t - hw)), int(round(cx_t + hw))
        span = max(1, xr - xl)
        is_ring = (y % 3 == 0)

        for x in range(xl, xr + 1):
            if x == xl:
                cv.put(x, y, P["wood"][2] if not is_ring else P["darkwood"][2])
            elif x == xr:
                cv.put(x, y, P["darkwood"][1])
            else:
                u = (x - xl) / span
                if y <= 24:
                    # Diamond-woven fibrous petiole boots at crownshaft
                    diamond = ((x + y) % 2 == 0)
                    col = P["straw"][3] if (u < 0.45 and diamond) else (P["cedar"][3] if u < 0.72 else P["wood"][2])
                elif is_ring:
                    col = P["cedar"][3] if u < 0.42 else (P["wood"][3] if u < 0.75 else P["darkwood"][2])
                else:
                    if u < 0.36:
                        col = P["cedar"][5]
                    elif u < 0.68:
                        col = P["cedar"][3]
                    else:
                        col = P["wood"][2]
                cv.put(x, y, col)

    cx0, cy0 = 23.0, 18.5

    # Layer 1: 4 Deep shaded rear/lower fronds
    rear_cols = (P["foliage"][3], P["foliage"][3], P["foliage"][2], P["foliage"][0])
    draw_palm_frond(cv, cx0, cy0 + 1, 12, 20,  4, 31, *rear_cols, pinna_len=6)
    draw_palm_frond(cv, cx0, cy0 + 1, 35, 20, 44, 32, *rear_cols, pinna_len=6)
    draw_palm_frond(cv, cx0, cy0,     14,  6,  6, 13, *rear_cols, pinna_len=5)
    draw_palm_frond(cv, cx0, cy0,     33,  6, 42, 14, *rear_cols, pinna_len=5)

    # Warm golden-tan spathe / date cluster under the frond heart
    for dx, dy, dc in [
        (20, 20, P["straw"][4]), (21, 21, P["orange"][3]), (22, 20, P["straw"][3]),
        (25, 20, P["straw"][3]), (26, 21, P["cedar"][3]), (19, 21, P["cedar"][4]),
    ]:
        cv.put(dx, dy, dc)

    # Layer 2: 4 Wide sweeping lateral emerald fronds
    mid_left = (P["foliage"][5], P["green"][4], P["green"][3], P["foliage"][2])
    mid_right = (P["foliage"][4], P["green"][3], P["foliage"][3], P["foliage"][1])
    draw_palm_frond(cv, cx0, cy0, 10, 11,  2, 22, *mid_left, pinna_len=6)
    draw_palm_frond(cv, cx0, cy0, 37, 11, 45, 23, *mid_right, pinna_len=6)
    draw_palm_frond(cv, cx0, cy0 - 1, 17, 3, 10,  7, *mid_left, pinna_len=5)
    draw_palm_frond(cv, cx0, cy0 - 1, 30, 3, 38,  8, *mid_right, pinna_len=5)

    # Layer 3: 3 Sun-drenched foreground & top-arching fronds
    front_sun = (P["foliage"][6], P["foliage"][5], P["green"][3], P["foliage"][2])
    draw_palm_frond(cv, cx0, cy0 - 1, 21,  3, 27,  4, *front_sun, pinna_len=4)
    draw_palm_frond(cv, cx0, cy0,     14, 15,  9, 27, *front_sun, pinna_len=5)
    draw_palm_frond(cv, cx0, cy0,     31, 15, 36, 28, *mid_left, pinna_len=5)

    # Dense emerald crown center hub
    for ox, oy, hc in [
        (-1, -1, P["foliage"][6]), (0, -1, P["green"][4]), (1, -1, P["green"][3]),
        (-1,  0, P["foliage"][5]), (0,  0, P["green"][3]), (1,  0, P["foliage"][3]),
    ]:
        cv.put(int(cx0) + ox, int(cy0) + oy, hc)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. mo2k-c20-tree-winter-bare (2x3 = 32x48, tree-sidewalk)
# ---------------------------------------------------------------------------

def draw_tapered_limb(
    cv: Canvas,
    pts: Sequence[tuple[float, float]],
    w0: float,
    w1: float,
    c_hi: Color,
    c_mid: Color,
    c_dark: Color,
) -> list[tuple[int, int]]:
    """Draws a multi-segment tapered cylindrical winter branch and returns its centerline pixels."""
    center_px: list[tuple[int, int]] = []
    total_segs = len(pts) - 1
    for seg in range(total_segs):
        x0, y0 = pts[seg]
        x1, y1 = pts[seg + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2), 1)
        for s in range(steps + 1):
            t_global = (seg + s / steps) / total_segs
            w = w0 + (w1 - w0) * t_global
            bx = x0 + (x1 - x0) * (s / steps)
            by = y0 + (y1 - y0) * (s / steps)
            ix, iy = int(round(bx)), int(round(by))
            if not center_px or center_px[-1] != (ix, iy):
                center_px.append((ix, iy))
            if w >= 2.6:
                cv.put(ix - 1, iy, c_hi)
                cv.put(ix, iy, c_mid)
                cv.put(ix + 1, iy, c_dark)
            elif w >= 1.6:
                cv.put(ix, iy, c_hi if ix <= 16 else c_mid)
                cv.put(ix + 1, iy, c_dark)
            else:
                cv.put(ix, iy, c_mid)
    return center_px


def gen_winter_bare() -> Image.Image:
    cv = Canvas(32, 48)
    draw_cast_shadow(cv, cx=17, cy=42, rx=10.5, ry=3.3, seed=1010)
    draw_iron_grate_34(cv, cx=16, top_y=37, half_w=10, depth_h=8, collar_r=3, warm_flecks=True)

    # 1) Background receding bare winter branches (cool dark bark so foreground limbs & lights pop!)
    bg_hi, bg_mid, bg_dk = P["stone"][2], P["pavement"][1], P["darkwood"][1]
    for bpts in [
        [(16, 26), (12, 20), (8, 14), (4, 10)],
        [(12, 20), (11, 13), (9, 6)],
        [(16, 25), (20, 19), (25, 13), (28, 9)],
        [(20, 19), (21, 12), (23, 5)],
        [(16, 23), (16, 14), (15, 7), (14, 3)],
        [(16, 14), (18, 8), (19, 3)],
    ]:
        draw_tapered_limb(cv, bpts, 1.7, 1.0, bg_hi, bg_mid, bg_dk)

    # 2) Sculptural main trunk (y=25..41)
    bare_bark = (
        P["cedar"][4],
        P["wood"][4],
        P["darkwood"][5],
        P["darkwood"][3],
        P["darkwood"][1],
    )
    draw_textured_trunk(cv, cx=16, y_top=25, y_bot=41, half_w_top=1.8, half_w_bot=2.9, cols=bare_bark)

    # 3) Graceful organically curved foreground forked limbs & fine outer winter twigs
    fg_hi, fg_mid, fg_dk = P["cedar"][4], P["wood"][3], P["darkwood"][2]
    limb_left = draw_tapered_limb(cv, [(15, 26), (11, 23), (7, 19), (3, 15)], 2.7, 1.0, fg_hi, fg_mid, fg_dk)
    limb_ul = draw_tapered_limb(cv, [(11, 23), (9, 17), (7, 10), (5, 5)], 2.1, 1.0, fg_hi, fg_mid, fg_dk)
    draw_tapered_limb(cv, [(9, 17), (12, 12), (11, 6)], 1.5, 1.0, fg_hi, fg_mid, fg_dk)
    draw_tapered_limb(cv, [(7, 19), (4, 21), (2, 22)], 1.3, 1.0, fg_hi, fg_mid, fg_dk)

    limb_center = draw_tapered_limb(cv, [(16, 25), (15, 18), (16, 11), (17, 4)], 2.4, 1.0, fg_hi, fg_mid, fg_dk)
    draw_tapered_limb(cv, [(15, 18), (13, 13), (13, 8)], 1.5, 1.0, fg_hi, fg_mid, fg_dk)

    limb_right = draw_tapered_limb(cv, [(17, 26), (21, 23), (25, 19), (29, 15)], 2.7, 1.0, fg_hi, fg_mid, fg_dk)
    limb_ur = draw_tapered_limb(cv, [(21, 23), (23, 16), (25, 10), (27, 5)], 2.1, 1.0, fg_hi, fg_mid, fg_dk)
    draw_tapered_limb(cv, [(23, 16), (20, 11), (21, 5)], 1.5, 1.0, fg_hi, fg_mid, fg_dk)
    draw_tapered_limb(cv, [(25, 19), (28, 21), (29, 22)], 1.3, 1.0, fg_hi, fg_mid, fg_dk)

    # 4) Spiral warm-gold fairy-light wrap around trunk & main forks (delicate spacing so dark bare twigs stay crisp!)
    for sy in (28, 32, 36):
        cv.put(15, sy, P["orange"][4])
        cv.put(16, sy + 1, P["yellow"][4])
        cv.put(17, sy + 1, P["orange"][3])
        cv.put(15 if sy != 32 else 17, sy, P["yellow"][5])

    fairy_bulbs: list[tuple[int, int, bool]] = []
    for path in (limb_left, limb_ul, limb_center, limb_right, limb_ur):
        for idx, (bx, by) in enumerate(path):
            if 2 <= idx < len(path) - 2 and (idx % 5 == 2):
                fairy_bulbs.append((bx, by, (idx % 2 == 0)))

    fairy_bulbs.extend([
        (11, 10, True), (16, 8, True), (21, 9, False), (6, 17, False), (26, 18, True),
    ])

    for bx, by, bright in fairy_bulbs:
        # Subtle 1px warm amber reflection on adjacent bark pixel only
        for ox, oy in [(0, 1), (-1, 0)]:
            if cv.opaque(bx + ox, by + oy) and cv.get(bx + ox, by + oy) not in (P["yellow"][5], P["cream"][6]):
                cv.put(bx + ox, by + oy, P["orange"][4] if bright else P["yellow"][3])
                break
        cv.put(bx, by, P["cream"][6] if bright else P["yellow"][5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# Batch Orchestration & 4x QA Contact Sheet
# ---------------------------------------------------------------------------

SPRITES = [
    ("mo2k-c20-tree-zelkova-sum", (3, 4), "tree-boulevard", "Zelkova Summer 3x4", gen_zelkova_sum),
    ("mo2k-c20-tree-ginkgo-aut",  (3, 4), "tree-boulevard", "Ginkgo Autumn 3x4",  gen_ginkgo_aut),
    ("mo2k-c20-tree-cherry-spr",  (3, 4), "tree-boulevard", "Cherry Spring 3x4",  gen_cherry_spr),
    ("mo2k-c20-tree-maple-red",   (3, 4), "tree-boulevard", "Red Maple Aut 3x4",  gen_maple_red),
    ("mo2k-c20-tree-pine-kr",     (3, 4), "tree-boulevard", "KR Red Pine 3x4",    gen_pine_kr),
    ("mo2k-c20-tree-snow-win",    (3, 4), "tree-boulevard", "Snowy Evergreen 3x4", gen_snow_win),
    ("mo2k-c20-tree-palm-jeju",   (3, 4), "tree-boulevard", "Jeju Palm 3x4",      gen_palm_jeju),
    ("mo2k-c20-tree-sidewalk-gr", (2, 3), "tree-sidewalk",  "Sidewalk Green 2x3", gen_sidewalk_gr),
    ("mo2k-c20-tree-sidewalk-pk", (2, 3), "tree-sidewalk",  "Sidewalk Pink 2x3",  gen_sidewalk_pk),
    ("mo2k-c20-tree-winter-bare", (2, 3), "tree-sidewalk",  "Winter Lights 2x3",  gen_winter_bare),
]


def build_preview_4x(generated: list[tuple[str, tuple[int, int], str, str, Image.Image]]) -> None:
    scale = 4
    cols = 6
    cell_w = 244
    cell_h = 330
    pad = 16
    header_h = 46

    cards: list[tuple[str, str, Image.Image, bool]] = []
    if KEYAKI_REF_PATH.exists():
        ref_im = Image.open(KEYAKI_REF_PATH).convert("RGBA")
        cards.append(("GOLD REF: keyaki", "anchor 3x4 (48x64)", ref_im, True))
    for sid, (tw, th), ucls, _label, im in generated:
        cards.append((sid.replace("mo2k-c20-", ""), f"{ucls} {tw}x{th} ({im.width}x{im.height})", im, False))

    rows = (len(cards) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "MO2K c20_b01 - Urban Boulevard (3x4) & Sidewalk (2x3) Street Trees @ 4x Nearest-Neighbor QA (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (title, sub, im, is_ref) in enumerate(cards):
        r, c = divmod(idx, cols)
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h
        border = (104, 188, 116, 255) if is_ref else (84, 90, 110, 255)
        bg = (44, 48, 60, 255) if is_ref else (40, 42, 54, 255)
        dr.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=bg, outline=border, width=2 if is_ref else 1)

        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 16 + (256 - up.height) // 2

        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (118, 114, 128, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (106, 102, 116, 255)
                dr.rectangle([sx + tx, sy + ty, sx + min(up.width, tx + 16) - 1, sy + min(up.height, ty + 16) - 1], fill=chk)
        for gx in range(0, up.width + 1, 16 * scale):
            dr.line([(sx + gx, sy), (sx + gx, sy + up.height)], fill=(86, 82, 98, 255), width=1)
        for gy in range(0, up.height + 1, 16 * scale):
            dr.line([(sx, sy + gy), (sx + up.width, sy + gy)], fill=(86, 82, 98, 255), width=1)

        sheet.alpha_composite(up, (sx, sy))
        dr.text((x0 + 12, y0 + cell_h - 42), title, fill=(252, 250, 244, 255), font=font)
        dr.text((x0 + 12, y0 + cell_h - 24), sub, fill=(164, 172, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, tuple[int, int], str, str, Image.Image]] = []

    for sid, (tw, th), ucls, label, fn in SPRITES:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{sid}: expected {tw*16}x{th*16}, got {im.size}"
        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        generated.append((sid, (tw, th), ucls, label, im))
        print(f"[OK] {sid}.png ({im.width}x{im.height}, {ucls})")

    build_preview_4x(generated)
    print(f"[OK] wrote 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
