#!/usr/bin/env python3
"""Pure 1-pass procedural pixel-art generator for 6 Korean urban street trees.

Anchored to `harness/object-gen-v2/references/mc-c-city-tree-keyaki.png` (48x64)
and locked strictly to `harness/object-gen-v2/palettes/fable-city.json`
(`pv=0`, `av=0`, `pure_black=0`).

Generates:
  1. mc-prop-kr-zelkova-a.png       (48x64, tree-boulevard)
  2. mc-prop-kr-ginkgo-autumn.png   (48x64, tree-boulevard)
  3. mc-prop-kr-cherry-spring.png   (48x64, tree-boulevard)
  4. mc-prop-kr-street-zelkova-s.png (32x48, tree-sidewalk)
  5. mc-prop-kr-street-ginkgo-s.png  (32x48, tree-sidewalk)
  6. mc-prop-kr-street-pine.png      (32x48, tree-sidewalk)
"""
from __future__ import annotations

import json
import math
import random
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata/modern-city/ogv2-urban-std-v2/pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


# Discrete multi-pixel leaf-tuft stamp shapes (2x2, 3x2, 2x3, L-tufts, crown tufts).
TUFT_BROADLEAF: list[list[tuple[int, int]]] = [
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)],
    [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
]

TUFT_GINKGO: list[list[tuple[int, int]]] = [
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1), (1, 2)],
    [(1, 0), (0, 1), (1, 1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (2, 0), (1, 1), (1, 2)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
]

TUFT_CHERRY: list[list[tuple[int, int]]] = [
    [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (1, 1), (2, 1)],
    [(1, 0), (0, 1), (1, 1), (1, 2)],
]

TUFT_PINE: list[list[tuple[int, int]]] = [
    [(0, 0), (1, 0), (2, 0), (1, 1)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
]


@dataclass(frozen=True)
class BoughSpec:
    cx: float
    cy: float
    rx: float
    ry: float
    light: float  # 0.20 (deep back underside) .. 1.00 (top sunlit crown)
    style: str = "broadleaf"  # broadleaf | ginkgo | cherry | pine


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


def draw_contact_shadow(
    cv: Canvas,
    ramps: dict[str, list[Color]],
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ymin: int,
    ymax: int,
) -> None:
    """Draw a smooth 2-step solid tarmac[0..1] contact shadow oval."""
    outer = ramps["tarmac"][1]
    inner = ramps["tarmac"][0]
    for y in range(max(0, ymin), min(cv.h, ymax + 1)):
        for x in range(cv.w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.62:
                cv.set(x, y, inner)
            elif d2 <= 1.0:
                cv.set(x, y, outer)


def draw_tree_grate(
    cv: Canvas,
    ramps: dict[str, list[Color]],
    x0: int,
    y0: int,
    gw: int,
    gh: int,
) -> None:
    """Draw a 3/4 square granite-curbed cast-iron sidewalk tree grate."""
    x1 = x0 + gw - 1
    y1 = y0 + gh - 1
    st = ramps["stone"]
    sl = ramps["steel"]
    so = ramps["soil"]
    mx = (x0 + x1) / 2.0
    my = (y0 + y1) / 2.0

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Slight 1px corner chamfer for crisp 3/4 perspective seating
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            on_top = (y == y0) or (y == y0 + 1 and x in (x0, x1))
            on_bot = (y == y1) or (y == y1 - 1 and x in (x0, x1))
            on_left = x == x0
            on_right = x == x1

            if on_bot:
                cv.set(x, y, st[2] if x < mx else st[1])
            elif on_right:
                cv.set(x, y, st[3])
            elif on_top:
                cv.set(x, y, st[5] if x < mx + 2 else st[4])
            elif on_left:
                cv.set(x, y, st[5] if y < my else st[4])
            else:
                # Inner recessed cast-iron slotted grate + dark tree collar
                dx = abs(x - mx)
                dy = abs(y - my)
                if dx <= 2.6 and dy <= 1.6:
                    # Central root collar opening with soil
                    cv.set(x, y, so[1] if y >= my else so[2])
                elif y == y0 + 1 or x == x0 + 1:
                    # Subtle inner curb drop shadow on top/left recess
                    cv.set(x, y, sl[1])
                else:
                    # Radial & concentric cast-iron bars vs dark drainage slots
                    is_axis_bar = abs(x - mx) < 0.7 or abs(y - my) < 0.6
                    is_ring = int(round(dx * 0.8 + dy * 1.4)) % 2 == 0
                    is_slot = ((x - x0) % 2 == 1) and ((y - y0) % 2 == 1) and not is_axis_bar
                    if is_slot:
                        cv.set(x, y, sl[1])
                    elif is_axis_bar or is_ring:
                        cv.set(x, y, sl[3] if (x + y < mx + my) else sl[2])
                    else:
                        cv.set(x, y, sl[2])


def draw_granite_planter(
    cv: Canvas,
    ramps: dict[str, list[Color]],
    x0: int,
    y0: int,
    gw: int,
    gh: int,
    *,
    groundcover: str = "moss",  # moss | soil_cherry | pine_rock
    rng: random.Random,
) -> None:
    """Draw a 3/4 granite curb planter box or raised ashlar granite landscape bed."""
    x1 = x0 + gw - 1
    y1 = y0 + gh - 1
    co = ramps["concrete"]
    st = ramps["stone"]
    so = ramps["soil"]
    mo = ramps["moss"]
    lw = ramps["lawn"]
    fl = ramps["flagstone"]
    mx = (x0 + x1) / 2.0

    front_wall_h = 3 if gh >= 10 else 2
    wall_top_y = y1 - front_wall_h + 1

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and (y == y0 or y == y1):
                continue
            # Front 3/4 vertical granite block face
            if y >= wall_top_y:
                if y == y1:
                    cv.set(x, y, st[1] if groundcover == "pine_rock" else co[1])
                elif y == wall_top_y:
                    # Crisp sunlit front-curb upper lip
                    joint = ((x - x0) % 5 == 0) and (x0 + 2 <= x <= x1 - 2)
                    if groundcover == "pine_rock":
                        cv.set(x, y, st[3] if joint else (st[5] if x < mx else st[4]))
                    else:
                        cv.set(x, y, co[3] if joint else (co[5] if x < mx else co[4]))
                else:
                    joint = ((x - x0 + 2) % 5 == 0) and (x0 + 2 <= x <= x1 - 2)
                    if groundcover == "pine_rock":
                        cv.set(x, y, st[2] if joint else (st[4] if x < mx else st[3]))
                    else:
                        cv.set(x, y, co[2] if joint else (co[3] if x < mx else co[2]))
                continue

            # Top/side granite coping rim
            if y == y0:
                cv.set(x, y, st[6] if (groundcover == "pine_rock" and x < mx) else (st[5] if groundcover == "pine_rock" else (co[5] if x < mx + 2 else co[4])))
            elif x == x0:
                cv.set(x, y, st[5] if groundcover == "pine_rock" else co[4])
            elif x == x1:
                cv.set(x, y, st[3] if groundcover == "pine_rock" else co[3])
            else:
                # Interior bed: rich soil + botanical groundcover
                if y == y0 + 1:
                    cv.set(x, y, so[1])
                elif groundcover == "soil_cherry":
                    # Dark loam with soft moss flecks under cherry tree
                    v = (x * 3 + y * 13) % 7
                    if v == 0:
                        cv.set(x, y, mo[2])
                    elif v in (1, 2):
                        cv.set(x, y, so[2])
                    else:
                        cv.set(x, y, so[1] if x > mx else so[3])
                else:
                    # Lush moss & low turf cushion tufts (2-3px clusters)
                    zone = ((x // 2) * 3 + (y // 2) * 2) % 5
                    if x > mx + 3 and y > y0 + 2:
                        cv.set(x, y, mo[2] if zone < 3 else so[2])
                    elif zone == 0:
                        cv.set(x, y, mo[4])
                    elif zone in (1, 2):
                        cv.set(x, y, mo[3])
                    elif zone == 3:
                        cv.set(x, y, lw[2])
                    else:
                        cv.set(x, y, mo[2])

    # For sculpted pine granite bed: add a small 3/4 natural landscape stone on right side
    if groundcover == "pine_rock":
        rx0 = x1 - 6
        ry0 = wall_top_y - 3
        rock_pts = {
            (0, 1): fl[3], (1, 0): st[5], (2, 0): st[4],
            (1, 1): fl[4], (2, 1): fl[3], (3, 1): fl[2],
            (0, 2): fl[2], (1, 2): fl[2], (2, 2): fl[1], (3, 2): fl[1],
        }
        for (dx, dy), col in rock_pts.items():
            cv.set(rx0 + dx, ry0 + dy, col)
        _ = rng


def draw_furrowed_trunk(
    cv: Canvas,
    bark_cols: list[Color],  # [dark_edge, deep_furrow, mid_bark, lit_bark, highlight_bark]
    center_pts: list[tuple[float, int, float]],  # [(cx, y, half_width), ...] sorted top->bottom or any
    *,
    forks: list[list[tuple[int, int]]] | None = None,
    lenticels: Color | None = None,
    canopy_shadow_y: int = 0,
) -> None:
    """Draw a textured vertical-furrowed tree trunk with root flare and upper fork limbs."""
    c_edge, c_dark, c_mid, c_lit, c_hi = bark_cols

    # Draw upper fork branches first
    if forks:
        for limb in forks:
            for i, (bx, by) in enumerate(limb):
                cv.set(bx - 1, by, c_edge)
                cv.set(bx, by, c_lit if i % 3 != 0 else c_mid)
                cv.set(bx + 1, by, c_dark)

    # Draw main trunk rows
    for cx, y, hw in center_pts:
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        span = max(1, xr - xl + 1)
        in_canopy_shade = y <= canopy_shadow_y
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1.0, span - 1.0)
            fissure = ((y + x * 2) % 6 == 0) and (0.25 < rel < 0.75)
            if x == xl:
                col = c_edge
            elif x == xr:
                col = c_edge
            elif in_canopy_shade:
                col = c_dark if rel > 0.45 else c_mid
            elif fissure:
                col = c_dark
            elif rel <= 0.34:
                col = c_hi if (y % 4 != 0) else c_lit
            elif rel <= 0.62:
                col = c_lit if (y % 5 == 1) else c_mid
            else:
                col = c_dark
            cv.set(x, y, col)

        # Cherry horizontal lenticel bark marks
        if lenticels is not None and not in_canopy_shade and y % 4 == 2 and span >= 5:
            lx = xl + 1 + (y // 4) % 2
            cv.set(lx, y, lenticels)
            if lx + 1 < xr:
                cv.set(lx + 1, y, c_lit)


def build_bough_mask(
    w: int,
    h: int,
    spec: BoughSpec,
    rng: random.Random,
    bounds: tuple[int, int, int, int],
) -> list[list[bool]]:
    """Build an organic scalloped bough mask from overlapping multi-pixel leaf-tuft stamps."""
    xmin, ymin, xmax, ymax = bounds
    mask = [[False for _ in range(w)] for _ in range(h)]
    tuft_lib = {
        "broadleaf": TUFT_BROADLEAF,
        "ginkgo": TUFT_GINKGO,
        "cherry": TUFT_CHERRY,
        "pine": TUFT_PINE,
    }[spec.style]

    # 1. Core inner body (kept strictly inside perimeter so scallops define the silhouette)
    core_rx = max(2.0, spec.rx * 0.74)
    core_ry = max(1.8, spec.ry * 0.74)
    for y in range(max(ymin, int(spec.cy - spec.ry - 2)), min(ymax + 1, int(spec.cy + spec.ry + 3))):
        for x in range(max(xmin, int(spec.cx - spec.rx - 2)), min(xmax + 1, int(spec.cx + spec.rx + 3))):
            dx = (x - spec.cx) / core_rx
            dy = (y - spec.cy) / core_ry
            if spec.style == "pine" and dy > 0.55:
                continue  # Pine needle pads have domed tops and flat-scalloped undersides
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True

    # 2. Perimeter scalloped leaf-tuft stamps
    circumference = 2.0 * math.pi * math.sqrt(0.5 * (spec.rx * spec.rx + spec.ry * spec.ry))
    n_tufts = max(9, int(round(circumference / 3.0)))
    phase = rng.uniform(0.0, math.pi * 2.0)
    for k in range(n_tufts):
        ang = phase + (2.0 * math.pi * k) / n_tufts + rng.uniform(-0.10, 0.10)
        # Modulate radius slightly for 3-5 sub-lobes per bough (never a smooth circle)
        lobe_mod = 0.88 + 0.13 * math.cos(3.0 * ang + phase * 0.7)
        if spec.style == "pine" and math.sin(ang) > 0.45:
            lobe_mod *= 0.72
        elif spec.style == "ginkgo" and math.sin(ang) < -0.35:
            lobe_mod *= 1.06  # Upward-sweeping ginkgo fan tips
        px = int(round(spec.cx + math.cos(ang) * (spec.rx - 1.1) * lobe_mod))
        py = int(round(spec.cy + math.sin(ang) * (spec.ry - 0.9) * lobe_mod))
        tuft = tuft_lib[(k + rng.randint(0, len(tuft_lib) - 1)) % len(tuft_lib)]
        for tx, ty in tuft:
            xx = px + tx - 1
            yy = py + ty - 1
            if xmin <= xx <= xmax and ymin <= yy <= ymax:
                mask[yy][xx] = True

    # 3. Clean up 1px pinholes and 1px needle-thin spikes for crisp 2-4px pixel scallops
    for _ in range(2):
        nxt = [row[:] for row in mask]
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                nbrs = sum(
                    1
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < w and 0 <= y + dy < h and mask[y + dy][x + dx]
                )
                if mask[y][x] and nbrs <= 1:
                    nxt[y][x] = False
                elif (not mask[y][x]) and nbrs >= 3:
                    nxt[y][x] = True
        mask = nxt

    return mask


def render_clustered_canopy(
    cv: Canvas,
    boughs: list[BoughSpec],
    primary_tones: list[Color],   # 7 tones: [0:contour, 1:crevice, 2:dark, 3:mid, 4:up_mid, 5:bright, 6:highlight]
    accent_tones: dict[int, Color],  # optional sister-ramp tufts for tones 2..5
    rng: random.Random,
    bounds: tuple[int, int, int, int],
    *,
    branch_windows: list[tuple[int, int, list[tuple[int, int, Color]]]] | None = None,
) -> None:
    """Composite multi-lobed boughs with discrete 2-4px leaf-tuft clusters & directional selvedge."""
    w, h = cv.w, cv.h
    xmin, ymin, xmax, ymax = bounds
    tone_buf: list[list[int]] = [[-1 for _ in range(w)] for _ in range(h)]
    acc_buf: list[list[bool]] = [[False for _ in range(w)] for _ in range(h)]

    tuft_map = {
        "broadleaf": TUFT_BROADLEAF,
        "ginkgo": TUFT_GINKGO,
        "cherry": TUFT_CHERRY,
        "pine": TUFT_PINE,
    }

    for bough in boughs:
        mask = build_bough_mask(w, h, bough, rng, bounds)
        tufts = tuft_map[bough.style]

        # A. Carve 1-2px deep ambient-occlusion crevice onto background boughs below/right
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if not mask[y][x]:
                    continue
                for ox, oy, cr_tone in ((1, 1, 0), (0, 1, 1), (1, 2, 1), (0, 2, 1), (2, 1, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and (not mask[ny][nx]) and tone_buf[ny][nx] >= 0:
                        tone_buf[ny][nx] = min(tone_buf[ny][nx], cr_tone)
                        acc_buf[ny][nx] = False

        # B. Initialize bough interior with cool shadow base (1 bottom-right, 2 upper-left)
        local: list[list[int]] = [[-1 for _ in range(w)] for _ in range(h)]
        local_acc: list[list[bool]] = [[False for _ in range(w)] for _ in range(h)]
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if not mask[y][x]:
                    continue
                lx = (x - bough.cx) / max(1.0, bough.rx)
                ly = (y - bough.cy) / max(1.0, bough.ry)
                # Directional illumination score from top-left (-0.62, -0.78)
                illum = (-0.58 * lx - 0.76 * ly + 0.35) * (0.45 + 0.55 * bough.light)
                local[y][x] = 2 if illum > 0.08 else 1

        # Helper to stamp discrete 2-4px leaf-tuft clusters inside bough
        def stamp_pass(tone: int, thresh: float, step_x: int, step_y: int, accent_prob: float) -> None:
            y_start = max(ymin, int(bough.cy - bough.ry - 1))
            y_end = min(ymax, int(bough.cy + bough.ry + 1))
            x_start = max(xmin, int(bough.cx - bough.rx - 1))
            x_end = min(xmax, int(bough.cx + bough.rx + 1))
            for gy in range(y_start, y_end + 1, step_y):
                for gx in range(x_start, x_end + 1, step_x):
                    jx = gx + rng.randint(-1, 1)
                    jy = gy + rng.randint(-1, 1)
                    if not (0 <= jx < w and 0 <= jy < h and mask[jy][jx]):
                        continue
                    lx = (jx - bough.cx) / max(1.0, bough.rx)
                    ly = (jy - bough.cy) / max(1.0, bough.ry)
                    illum = (-0.56 * lx - 0.78 * ly + 0.42) * bough.light + rng.uniform(-0.08, 0.08)
                    if illum < thresh:
                        continue
                    shape = tufts[rng.randrange(len(tufts))]
                    use_acc = (tone in accent_tones) and (rng.random() < accent_prob)
                    for sx, sy in shape:
                        px, py = jx + sx, jy + sy
                        if 0 <= px < w and 0 <= py < h and mask[py][px]:
                            # Keep bottom-most 1px of bough in shadow so bough overlap stays crisp
                            if py + 1 < h and not mask[py + 1][px] and tone >= 4:
                                continue
                            local[py][px] = max(local[py][px], tone)
                            local_acc[py][px] = use_acc

        # Stamp progressive leaf-tuft layers (leaving 1-2px dark crevices between tufts)
        stamp_pass(3, 0.08, 3, 2, 0.28)
        if bough.light >= 0.36:
            stamp_pass(4, 0.24, 3, 3, 0.30)
        if bough.light >= 0.56:
            stamp_pass(5, 0.42, 3, 3, 0.25)
        if bough.light >= 0.74:
            stamp_pass(6, 0.62, 4, 3, 0.0)

        # C. Composite bough onto canopy with soft lit top-left edge & crisp shadow bottom-right edge
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if not mask[y][x]:
                    continue
                t = local[y][x]
                is_bot_edge = (y + 1 >= h) or (not mask[y + 1][x])
                is_right_edge = (x + 1 >= w) or (not mask[y][x + 1])
                if is_bot_edge and tone_buf[y][x] >= 0:
                    t = min(t, 2 if x < bough.cx else 1)
                elif is_right_edge and tone_buf[y][x] >= 0 and y > bough.cy - 1:
                    t = min(t, 1)
                tone_buf[y][x] = t
                acc_buf[y][x] = local_acc[y][x] and (t in accent_tones)

    # D. Anti-pepper pass: merge any isolated 1px interior tone dot into its 2-4px cluster neighbor
    for _ in range(2):
        nxt_t = [row[:] for row in tone_buf]
        nxt_a = [row[:] for row in acc_buf]
        for y in range(ymin + 1, ymax):
            for x in range(xmin + 1, xmax):
                t = tone_buf[y][x]
                if t < 0:
                    continue
                nbr_tones = [
                    tone_buf[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if tone_buf[y + dy][x + dx] >= 0
                ]
                if len(nbr_tones) < 4:
                    continue  # Preserve silhouette boundary pixels
                if t not in nbr_tones:
                    best_t = Counter(nbr_tones).most_common(1)[0][0]
                    nxt_t[y][x] = best_t
                    nxt_a[y][x] = best_t in accent_tones and acc_buf[y][x]
        tone_buf = nxt_t
        acc_buf = nxt_a

    # E. Directional Selvedge Contour (exact mc-c-city-tree-keyaki grammar):
    #    - Sunlit top / upper-left outer rim: soft mid-foliage selvedge (tone 3 or 2), never dark box!
    #    - Shaded right / bottom outer rim: crisp dark contour (tone 0)!
    global_cx = 0.5 * (xmin + xmax)
    global_cy = 0.5 * (ymin + ymax)
    rim_overrides: list[tuple[int, int, int]] = []
    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            t = tone_buf[y][x]
            if t < 0:
                continue
            empty_4 = [
                (dx, dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if not (0 <= x + dx < w and 0 <= y + dy < h and tone_buf[y + dy][x + dx] >= 0)
            ]
            if not empty_4:
                continue
            nx = sum(dx for dx, _ in empty_4)
            ny = sum(dy for _, dy in empty_4)
            if ny > 0 or (nx > 0 and y >= global_cy - 3):
                # Bottom scalloped arch or lower/mid right edge -> crisp dark contour
                rim_overrides.append((x, y, 0))
            elif nx > 0:
                # Upper-right edge -> dark contour on rightmost tips
                rim_overrides.append((x, y, 0 if nx >= 1 else 1))
            elif ny < 0 and x <= global_cx + 5:
                # Sunlit top & top-left crest -> soft mid-tone selvedge (tone 3)
                rim_overrides.append((x, y, 3 if t >= 3 else 2))
            elif nx < 0 and y < global_cy + 4:
                # Sunlit left edge -> tone 3 upper-left, tone 2 mid-left
                rim_overrides.append((x, y, 3 if y < global_cy - 1 else 2))
            else:
                rim_overrides.append((x, y, 0))

    for x, y, rt in rim_overrides:
        tone_buf[y][x] = rt
        acc_buf[y][x] = False

    # F. Paint canopy onto canvas
    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            t = tone_buf[y][x]
            if t < 0:
                continue
            if acc_buf[y][x] and t in accent_tones:
                cv.set(x, y, accent_tones[t])
            else:
                cv.set(x, y, primary_tones[t])

    # G. Carve deep interior branch-peek pockets framed by dark foliage[0..1]
    if branch_windows:
        for wx, wy, bark_pixels in branch_windows:
            # Frame 1px pocket surround with deep crevice colors so the branch sits inside shadow
            for bx, by, _ in bark_pixels:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        px, py = bx + dx, by + dy
                        if 0 <= px < w and 0 <= py < h and tone_buf[py][px] >= 2:
                            cv.set(px, py, primary_tones[1 if (dx + dy < 0) else 0])
            for bx, by, bcol in bark_pixels:
                cv.set(wx + bx - wx, wy + by - wy, bcol)


def generate_kr_zelkova_a(ramps: dict[str, list[Color]]) -> Canvas:
    """1. mc-prop-kr-zelkova-a.png — 48x64 (3x4, tree-boulevard)."""
    cv = Canvas(48, 64)
    rng = random.Random(401)

    # 1. Contact shadow (y=50..62) & 22x10 granite-curbed cast-iron sidewalk tree grate (y=51..60)
    draw_contact_shadow(cv, ramps, cx=24.5, cy=56.2, rx=18.5, ry=6.0, ymin=50, ymax=62)
    draw_tree_grate(cv, ramps, x0=13, y0=51, gw=22, gh=10)

    # 2. Sturdy forked brown zelkova trunk (wood[1..5]) descending into grate collar
    wd = ramps["wood"]
    bark = [wd[1], wd[2], wd[3], wd[4], wd[5]]
    trunk_rows = [
        (24.0, y, 2.2 if y < 52 else (2.8 if y < 54 else 3.4))
        for y in range(38, 56)
    ]
    forks = [
        [(22, 39), (21, 38), (20, 37), (19, 36)],
        [(26, 39), (27, 38), (28, 37), (29, 36)],
    ]
    draw_furrowed_trunk(cv, bark, trunk_rows, forks=forks, canopy_shadow_y=42)

    # 3. 8 overlapping broadleaf zelkova boughs (44px wide across x=2..45, y=2..42)
    boughs = [
        BoughSpec(cx=11.0, cy=33.0, rx=9.2, ry=6.5, light=0.42, style="broadleaf"),
        BoughSpec(cx=37.0, cy=33.0, rx=9.0, ry=6.5, light=0.26, style="broadleaf"),
        BoughSpec(cx=24.0, cy=35.0, rx=9.0, ry=6.2, light=0.32, style="broadleaf"),
        BoughSpec(cx=35.5, cy=16.5, rx=9.8, ry=7.2, light=0.68, style="broadleaf"),
        BoughSpec(cx=36.5, cy=25.5, rx=9.5, ry=6.8, light=0.50, style="broadleaf"),
        BoughSpec(cx=12.5, cy=15.5, rx=9.8, ry=7.2, light=0.92, style="broadleaf"),
        BoughSpec(cx=11.5, cy=25.0, rx=9.5, ry=6.8, light=0.78, style="broadleaf"),
        BoughSpec(cx=24.0, cy=9.8, rx=9.8, ry=7.6, light=1.00, style="broadleaf"),
        BoughSpec(cx=23.5, cy=21.5, rx=9.6, ry=6.8, light=0.84, style="broadleaf"),
    ]
    fl = ramps["foliage"]
    lw = ramps["lawn"]
    mo = ramps["moss"]
    primary = [fl[0], fl[1], fl[2], fl[3], fl[4], fl[5], fl[6]]
    accents = {2: mo[2], 3: lw[2], 4: mo[3], 5: lw[4]}
    branch_peeks = [
        (19, 31, [(19, 32, wd[3]), (20, 33, wd[2]), (18, 31, wd[4]), (19, 31, wd[2])]),
        (29, 31, [(29, 32, wd[2]), (28, 33, wd[2]), (30, 31, wd[3]), (29, 31, wd[1])]),
    ]
    render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 2, 45, 42), branch_windows=branch_peeks
    )
    return cv


def generate_kr_ginkgo_autumn(ramps: dict[str, list[Color]]) -> Canvas:
    """2. mc-prop-kr-ginkgo-autumn.png — 48x64 (3x4, tree-boulevard)."""
    cv = Canvas(48, 64)
    rng = random.Random(402)

    # 1. Contact shadow & cast-iron tree grate (y=51..61)
    draw_contact_shadow(cv, ramps, cx=24.5, cy=56.5, rx=16.8, ry=5.6, ymin=51, ymax=62)
    draw_tree_grate(cv, ramps, x0=13, y0=51, gw=22, gh=10)

    # 2. Furrowed grey-brown ginkgo bark trunk (soil[0..4] / wood[2..4])
    so = ramps["soil"]
    wd = ramps["wood"]
    bark = [so[0], so[1], wd[3], so[3], so[4]]
    trunk_rows = [
        (24.0, y, 2.0 if y < 52 else (2.5 if y < 54 else 3.1))
        for y in range(40, 56)
    ]
    draw_furrowed_trunk(cv, bark, trunk_rows, canopy_shadow_y=44)

    # 3. Upright-conical flame/columnar silhouette (39px wide across x=5..43, pointed apex at y=2, y=2..44)
    boughs = [
        BoughSpec(cx=14.0, cy=36.0, rx=9.0, ry=6.2, light=0.46, style="ginkgo"),
        BoughSpec(cx=34.0, cy=36.0, rx=9.0, ry=6.2, light=0.28, style="ginkgo"),
        BoughSpec(cx=24.0, cy=37.5, rx=8.5, ry=6.2, light=0.35, style="ginkgo"),
        BoughSpec(cx=32.5, cy=26.5, rx=8.8, ry=6.2, light=0.56, style="ginkgo"),
        BoughSpec(cx=15.5, cy=26.0, rx=8.8, ry=6.2, light=0.84, style="ginkgo"),
        BoughSpec(cx=23.5, cy=27.5, rx=8.2, ry=6.0, light=0.72, style="ginkgo"),
        BoughSpec(cx=29.5, cy=17.0, rx=7.6, ry=5.8, light=0.74, style="ginkgo"),
        BoughSpec(cx=18.5, cy=16.5, rx=7.8, ry=5.8, light=0.95, style="ginkgo"),
        BoughSpec(cx=24.0, cy=10.5, rx=6.6, ry=5.8, light=1.00, style="ginkgo"),
        BoughSpec(cx=24.0, cy=4.8, rx=3.6, ry=3.2, light=1.00, style="ginkgo"),
    ]
    yl = ramps["yellow"]
    og = ramps["orange"]
    sw = ramps["straw"]
    primary = [og[0], og[1], yl[1], yl[2], yl[3], yl[4], yl[5]]
    accents = {1: wd[1], 2: og[2], 3: og[3], 4: sw[3], 5: og[4]}
    branch_peeks = [
        (24, 32, [(24, 31, so[2]), (24, 32, so[3]), (25, 32, wd[2]), (24, 33, so[1])]),
        (20, 22, [(21, 22, so[2]), (22, 23, wd[2]), (20, 21, so[3])]),
    ]
    render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(5, 2, 43, 44), branch_windows=branch_peeks
    )

    # Ensure crisp pointed golden apex at y=2
    cv.set(23, 2, yl[3])
    cv.set(24, 2, yl[5])
    cv.set(25, 2, og[2])
    cv.set(23, 3, yl[5])
    cv.set(24, 3, yl[4])

    # 4. Scatter 6 tiny fallen golden ginkgo leaves (yellow[4..5] / orange[4]) on grate & shadow
    fallen = [
        (11, 56, yl[5]), (12, 56, yl[4]),
        (16, 54, yl[4]), (17, 54, og[4]),
        (29, 53, yl[5]),
        (32, 57, yl[4]), (33, 57, yl[5]),
        (20, 59, yl[4]),
        (36, 56, yl[5]), (37, 56, og[4]),
    ]
    for fx, fy, fcol in fallen:
        cv.set(fx, fy, fcol)

    return cv


def generate_kr_cherry_spring(ramps: dict[str, list[Color]]) -> Canvas:
    """3. mc-prop-kr-cherry-spring.png — 48x64 (3x4, tree-boulevard)."""
    cv = Canvas(48, 64)
    rng = random.Random(403)

    # 1. Contact shadow & low granite square planter curb (y=50..61)
    draw_contact_shadow(cv, ramps, cx=24.5, cy=56.0, rx=18.5, ry=5.8, ymin=50, ymax=61)
    draw_granite_planter(cv, ramps, x0=13, y0=50, gw=22, gh=11, groundcover="soil_cherry", rng=rng)

    # 2. Dark reddish-mahogany cherry trunk & fork branches with horizontal lenticel marks
    dw = ramps["darkwood"]
    br = ramps["brick"]
    kn = ramps["kinari"]
    bark = [dw[1], br[0], dw[2], br[2], dw[4]]
    trunk_rows = [
        (24.0, y, 2.1 if y < 51 else (2.7 if y < 54 else 3.2))
        for y in range(38, 56)
    ]
    forks = [
        [(22, 39), (21, 38), (19, 37), (18, 36)],
        [(26, 39), (27, 38), (29, 37), (30, 36)],
    ]
    draw_furrowed_trunk(
        cv, bark, trunk_rows, forks=forks, lenticels=kn[2], canopy_shadow_y=42
    )

    # 3. 8 airy billowing & cascading spring blossom-cluster boughs (44px wide across x=2..45, y=3..43)
    boughs = [
        BoughSpec(cx=9.5, cy=32.5, rx=8.0, ry=7.0, light=0.52, style="cherry"),
        BoughSpec(cx=38.5, cy=32.5, rx=8.0, ry=7.0, light=0.30, style="cherry"),
        BoughSpec(cx=24.0, cy=35.0, rx=9.2, ry=6.5, light=0.34, style="cherry"),
        BoughSpec(cx=35.5, cy=16.5, rx=9.8, ry=7.0, light=0.72, style="cherry"),
        BoughSpec(cx=35.5, cy=25.0, rx=9.0, ry=6.4, light=0.54, style="cherry"),
        BoughSpec(cx=12.5, cy=15.5, rx=9.8, ry=7.0, light=0.95, style="cherry"),
        BoughSpec(cx=12.5, cy=24.5, rx=9.0, ry=6.4, light=0.82, style="cherry"),
        BoughSpec(cx=24.0, cy=10.2, rx=9.8, ry=7.0, light=1.00, style="cherry"),
        BoughSpec(cx=23.5, cy=21.5, rx=9.2, ry=6.5, light=0.88, style="cherry"),
    ]
    pk = ramps["pink"]
    ak = ramps["aka"]
    wh = ramps["white"]
    primary = [ak[1], pk[1], pk[2], pk[3], pk[4], pk[5], wh[5]]
    accents = {1: pk[0], 2: ak[2], 3: kn[3], 4: kn[4], 5: kn[5], 6: wh[6]}
    branch_peeks = [
        (18, 30, [(18, 30, br[2]), (19, 30, kn[2]), (19, 31, dw[2]), (20, 32, br[1])]),
        (29, 29, [(29, 29, dw[3]), (30, 29, kn[2]), (29, 30, br[1]), (28, 31, dw[2])]),
    ]
    render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 3, 45, 43), branch_windows=branch_peeks
    )

    # 4. Dust planter soil & contact shadow oval with fallen pink[4..5] sakura petals
    petals = [
        (10, 55, pk[5]), (11, 55, pk[4]),
        (16, 53, pk[5]), (19, 55, pk[4]),
        (29, 54, pk[5]), (31, 52, wh[5]),
        (36, 56, pk[4]), (37, 56, pk[5]),
        (14, 59, pk[4]), (33, 59, pk[5]),
    ]
    for px, py, pcol in petals:
        cv.set(px, py, pcol)

    return cv


def generate_kr_street_zelkova_s(ramps: dict[str, list[Color]]) -> Canvas:
    """4. mc-prop-kr-street-zelkova-s.png — 32x48 (2x3, tree-sidewalk)."""
    cv = Canvas(32, 48)
    rng = random.Random(404)

    # 1. Contact shadow (y=38..46) & neat 18x9 granite curb planter box (x=7..24, y=37..45)
    draw_contact_shadow(cv, ramps, cx=16.2, cy=42.2, rx=12.5, ry=4.2, ymin=38, ymax=46)
    draw_granite_planter(cv, ramps, x0=7, y0=37, gw=18, gh=9, groundcover="moss", rng=rng)

    # 2. Clean furrowed brown trunk (y=30..41)
    wd = ramps["wood"]
    bark = [wd[1], wd[2], wd[3], wd[4], wd[5]]
    trunk_rows = [
        (16.0, y, 1.8 if y < 38 else 2.3)
        for y in range(29, 42)
    ]
    draw_furrowed_trunk(cv, bark, trunk_rows, canopy_shadow_y=32)

    # 3. 6 distinct overlapping multi-lobed leaf boughs (28px wide across x=2..29, y=2..31)
    boughs = [
        BoughSpec(cx=8.5, cy=24.5, rx=6.8, ry=5.2, light=0.48, style="broadleaf"),
        BoughSpec(cx=23.5, cy=24.5, rx=6.8, ry=5.2, light=0.28, style="broadleaf"),
        BoughSpec(cx=16.0, cy=25.8, rx=6.8, ry=5.0, light=0.34, style="broadleaf"),
        BoughSpec(cx=22.5, cy=14.5, rx=7.2, ry=5.8, light=0.70, style="broadleaf"),
        BoughSpec(cx=9.5, cy=14.0, rx=7.2, ry=5.8, light=0.94, style="broadleaf"),
        BoughSpec(cx=16.0, cy=8.0, rx=7.0, ry=5.8, light=1.00, style="broadleaf"),
        BoughSpec(cx=15.5, cy=18.2, rx=7.0, ry=5.2, light=0.84, style="broadleaf"),
    ]
    fl = ramps["foliage"]
    lw = ramps["lawn"]
    mo = ramps["moss"]
    primary = [fl[0], fl[1], fl[2], fl[3], fl[4], fl[5], fl[6]]
    accents = {2: mo[2], 3: lw[2], 4: lw[3], 5: lw[5]}
    branch_peeks = [
        (13, 24, [(13, 24, wd[3]), (14, 25, wd[2])]),
    ]
    render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 2, 29, 31), branch_windows=branch_peeks
    )
    return cv


def generate_kr_street_ginkgo_s(ramps: dict[str, list[Color]]) -> Canvas:
    """5. mc-prop-kr-street-ginkgo-s.png — 32x48 (2x3, tree-sidewalk)."""
    cv = Canvas(32, 48)
    rng = random.Random(405)

    # 1. Contact shadow (y=39..46) & 18x8 cast-iron sidewalk tree grate (x=7..24, y=38..45)
    draw_contact_shadow(cv, ramps, cx=16.2, cy=42.5, rx=11.8, ry=3.9, ymin=39, ymax=46)
    draw_tree_grate(cv, ramps, x0=7, y0=38, gw=18, gh=8)

    # 2. Textured trunk (y=30..41)
    so = ramps["soil"]
    wd = ramps["wood"]
    bark = [so[0], so[1], wd[3], so[3], so[4]]
    trunk_rows = [
        (16.0, y, 1.7 if y < 39 else 2.2)
        for y in range(29, 42)
    ]
    draw_furrowed_trunk(cv, bark, trunk_rows, canopy_shadow_y=32)

    # 3. 6 overlapping upright-conical golden fan-leaf boughs (26px wide across x=3..28, y=2..31)
    boughs = [
        BoughSpec(cx=9.8, cy=25.0, rx=6.8, ry=5.0, light=0.52, style="ginkgo"),
        BoughSpec(cx=22.2, cy=25.0, rx=6.8, ry=5.0, light=0.30, style="ginkgo"),
        BoughSpec(cx=16.0, cy=26.2, rx=6.4, ry=4.8, light=0.38, style="ginkgo"),
        BoughSpec(cx=20.5, cy=17.0, rx=6.5, ry=5.2, light=0.68, style="ginkgo"),
        BoughSpec(cx=11.5, cy=16.5, rx=6.6, ry=5.2, light=0.94, style="ginkgo"),
        BoughSpec(cx=16.0, cy=9.8, rx=5.6, ry=5.2, light=1.00, style="ginkgo"),
        BoughSpec(cx=16.0, cy=4.5, rx=3.1, ry=2.6, light=1.00, style="ginkgo"),
    ]
    yl = ramps["yellow"]
    og = ramps["orange"]
    sw = ramps["straw"]
    primary = [og[0], og[1], yl[1], yl[2], yl[3], yl[4], yl[5]]
    accents = {1: wd[1], 2: og[2], 3: og[3], 4: sw[3], 5: og[4]}
    branch_peeks = [
        (16, 23, [(16, 23, so[3]), (17, 24, wd[2])]),
    ]
    render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(3, 2, 28, 31), branch_windows=branch_peeks
    )
    cv.set(15, 2, yl[3])
    cv.set(16, 2, yl[5])
    cv.set(15, 3, yl[5])
    cv.set(16, 3, yl[4])

    # 4. 4 tiny golden fallen leaves on grate & tarmac[0..1] shadow
    for fx, fy, fcol in [
        (9, 43, yl[5]),
        (12, 41, yl[4]),
        (21, 42, yl[5]),
        (24, 44, yl[4]),
    ]:
        cv.set(fx, fy, fcol)

    return cv


def draw_pine_scaly_trunk_and_limbs(cv: Canvas, ramps: dict[str, list[Color]]) -> None:
    """Draw expressive S-curved Korean red-bark pine trunk & branches (brick[2..5] / cedar[1..4])."""
    br = ramps["brick"]
    cd = ramps["cedar"]
    dw = ramps["darkwood"]
    c_edge = dw[1]
    c_dark = br[2]
    c_mid = br[4]
    c_lit = cd[3]
    c_hi = br[5]

    # S-curve spine points (cx, y, half_width) from top crown pad (y=9) down to granite bed (y=40)
    s_spine: list[tuple[float, int, float]] = [
        (15.5, 9, 1.0),
        (15.0, 10, 1.1),
        (15.2, 11, 1.2),
        (15.8, 12, 1.2),
        (16.6, 13, 1.3),
        (17.4, 14, 1.3),
        (18.0, 15, 1.4),
        (18.5, 16, 1.4),
        (18.8, 17, 1.5),
        (18.7, 18, 1.5),
        (18.2, 19, 1.5),
        (17.5, 20, 1.6),
        (16.6, 21, 1.6),
        (15.6, 22, 1.6),
        (14.6, 23, 1.7),
        (13.8, 24, 1.7),
        (13.1, 25, 1.7),
        (12.6, 26, 1.8),
        (12.3, 27, 1.8),
        (12.2, 28, 1.8),
        (12.4, 29, 1.9),
        (12.8, 30, 1.9),
        (13.4, 31, 2.0),
        (14.0, 32, 2.0),
        (14.5, 33, 2.1),
        (15.0, 34, 2.1),
        (15.3, 35, 2.2),
        (15.5, 36, 2.3),
        (15.5, 37, 2.4),
        (15.5, 38, 2.5),
        (15.5, 39, 2.7),
        (15.5, 40, 2.9),
    ]

    # Reaching lateral branches supporting the 5 horizontal pine-needle pads
    branches = [
        # Lower-right limb -> Pad 1 (cx=23, cy=28)
        [(14, 31), (16, 30), (18, 30), (20, 29), (22, 29)],
        # Lower-left limb -> Pad 2 (cx=8.5, cy=24)
        [(12, 27), (10, 26), (9, 25), (8, 25)],
        # Mid-right limb -> Pad 3 (cx=22.5, cy=18)
        [(18, 20), (20, 19), (22, 19)],
        # Upper-left limb -> Pad 4 (cx=10, cy=13.5)
        [(16, 15), (14, 15), (12, 14), (10, 14)],
    ]
    for limb in branches:
        for i, (bx, by) in enumerate(limb):
            cv.set(bx, by - 1, c_hi if i % 2 == 0 else cd[4])
            cv.set(bx, by, c_mid)
            cv.set(bx, by + 1, c_edge)

    for cx, y, hw in s_spine:
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        span = max(1, xr - xl + 1)
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1.0, span - 1.0)
            scale_crack = ((x + y) % 3 == 0) and (0.2 < rel < 0.8)
            if x == xl or x == xr:
                cv.set(x, y, c_edge)
            elif scale_crack:
                cv.set(x, y, c_dark if rel > 0.45 else cd[2])
            elif rel <= 0.38:
                cv.set(x, y, c_hi if y % 2 == 0 else cd[4])
            elif rel <= 0.68:
                cv.set(x, y, c_mid if y % 3 != 0 else c_lit)
            else:
                cv.set(x, y, c_dark)


def generate_kr_street_pine(ramps: dict[str, list[Color]]) -> Canvas:
    """6. mc-prop-kr-street-pine.png — 32x48 (2x3, tree-sidewalk)."""
    cv = Canvas(32, 48)
    rng = random.Random(406)

    # 1. Contact shadow & raised granite block bed (x=6..25, y=36..45) with moss & landscape rock
    draw_contact_shadow(cv, ramps, cx=16.0, cy=42.5, rx=12.8, ry=4.0, ymin=39, ymax=46)
    draw_granite_planter(cv, ramps, x0=6, y0=36, gw=20, gh=10, groundcover="pine_rock", rng=rng)

    # 2. Expressive S-curved terracotta-reddish scaly bark trunk & lateral branches
    draw_pine_scaly_trunk_and_limbs(cv, ramps)

    # 3. 5 distinct horizontal cloud-like pine-needle pads (separated so S-trunk & branches read!)
    gn = ramps["green"]
    fl = ramps["foliage"]
    md = ramps["midori"]
    primary = [gn[0], gn[1], gn[2], md[3], gn[3], md[4], gn[4]]
    accents = {1: fl[0], 2: md[2], 3: fl[3], 4: fl[4], 5: gn[4]}

    pads = [
        BoughSpec(cx=23.0, cy=28.0, rx=7.2, ry=3.5, light=0.68, style="pine"),
        BoughSpec(cx=8.5, cy=24.0, rx=7.2, ry=3.5, light=0.86, style="pine"),
        BoughSpec(cx=22.5, cy=18.2, rx=7.4, ry=3.5, light=0.82, style="pine"),
        BoughSpec(cx=9.8, cy=13.2, rx=7.5, ry=3.5, light=0.95, style="pine"),
        BoughSpec(cx=16.5, cy=6.2, rx=8.0, ry=3.8, light=1.00, style="pine"),
    ]
    # Render each cloud pad individually so open air & red pine trunk remain visible between pads!
    for pad in pads:
        render_clustered_canopy(cv, [pad], primary, accents, rng, bounds=(1, 2, 30, 32))

    return cv


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = {
        (r, g, b)
        for cols in ramps.values()
        for (r, g, b, _) in cols
    }

    jobs = [
        ("mc-prop-kr-zelkova-a.png", "tree-boulevard", generate_kr_zelkova_a),
        ("mc-prop-kr-ginkgo-autumn.png", "tree-boulevard", generate_kr_ginkgo_autumn),
        ("mc-prop-kr-cherry-spring.png", "tree-boulevard", generate_kr_cherry_spring),
        ("mc-prop-kr-street-zelkova-s.png", "tree-sidewalk", generate_kr_street_zelkova_s),
        ("mc-prop-kr-street-ginkgo-s.png", "tree-sidewalk", generate_kr_street_ginkgo_s),
        ("mc-prop-kr-street-pine.png", "tree-sidewalk", generate_kr_street_pine),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for filename, urban_cls, fn in jobs:
        cv = fn(ramps)
        out_path = OUT_DIR / filename

        # In-script sanity assertion for locked palette, binary alpha, and zero #000000 before saving
        pv = av = pb = opaque = 0
        for row in cv.px:
            for r, g, b, a in row:
                if a not in (0, 255):
                    av += 1
                elif a == 255:
                    opaque += 1
                    if (r, g, b) == (0, 0, 0):
                        pb += 1
                    if (r, g, b) not in allowed_rgb:
                        pv += 1
        assert pv == 0 and av == 0 and pb == 0 and opaque > 0, (
            f"{filename}: pv={pv} av={av} pb={pb} opaque={opaque}"
        )
        cv.save(out_path)
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({cv.w}x{cv.h}, {urban_cls}, opaque={opaque})")


if __name__ == "__main__":
    main()
