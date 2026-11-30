#!/usr/bin/env python3
"""OGv2 Steampunk-City v3 Full-Spectrum — Worker W05: Boulevard Trees, Foundry props & Overhead Spans.

Pure 1-Pass procedural pixel-art generator locked 100% to:
  tiledata/steampunk-city/steampunk-fable-master.json (pv=0, av=0, pure_black=0, ZERO text)

Generates 6 bespoke 1x RGBA sprites in tiledata/steampunk-city/ogv2-v3-fullspectrum/pieces/:
  1. sp-ogv2-v3-tree-copper-beech.png        (48x64, 3x4 tree-boulevard)
  2. sp-ogv2-v3-tree-botanical-linden.png    (48x64, 3x4 tree-boulevard)
  3. sp-ogv2-v3-foundry-flywheel-skid.png    (48x32, 3x2)
  4. sp-ogv2-v3-quayside-cargo-hoist.png     (32x32, 2x2)
  5. sp-ogv2-v3-over-jubilee-bunting-4w.png  (64x32, 4x2 overhead y=2..26, y=27..31 CLEAR)
  6. sp-ogv2-v3-over-copper-pipe-gantry-4w.png (64x32, 4x2 overhead y=1..24, y=25..31 CLEAR)
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v3-fullspectrum" / "pieces"

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def set(self, x: int, y: int, c: Color) -> None:
        self.dot(x, y, c)

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        ya = max(0, int(math.floor(cy - ry - 1)))
        yb = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        xa = max(0, int(math.floor(cx - rx - 1)))
        xb = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [p[1] for p in pts]
        ya = max(0, int(math.floor(min(ys))))
        yb = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ya, yb + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(self.w - 1, int(math.floor(xs[i + 1])))
                for x in range(xa, xb + 1):
                    self.px[x, y] = c


# =============================================================================
# Shared Boulevard Tree Canopy & Trunk Engine (Anchored to mc-c-city-tree-keyaki)
# =============================================================================

TUFT_BROADLEAF: list[list[tuple[int, int]]] = [
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)],
    [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)],
    [(1, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (2, 0), (1, 1)],
]

TUFT_LINDEN: list[list[tuple[int, int]]] = [
    [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],
    [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (1, 2)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1)],
    [(0, 0), (1, 0), (1, 1), (2, 1)],
]


@dataclass(frozen=True)
class BoughSpec:
    cx: float
    cy: float
    rx: float
    ry: float
    light: float
    style: str = "broadleaf"


def draw_contact_shadow(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ymin: int,
    ymax: int,
) -> None:
    """Draw a smooth 2-step solid pavement/asphalt contact shadow oval."""
    outer = P["pavement"][0]
    inner = P["asphalt"][0]
    for y in range(max(0, ymin), min(cv.h, ymax + 1)):
        for x in range(cv.w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.60:
                cv.dot(x, y, inner)
            elif d2 <= 1.0:
                cv.dot(x, y, outer)


def draw_gnarled_walnut_trunk(
    cv: Canvas,
    center_pts: list[tuple[float, int, float]],
    *,
    forks: list[list[tuple[int, int]]] | None = None,
    canopy_shadow_y: int = 42,
    burl_y: int | None = None,
) -> None:
    """Sculpt a gnarled walnut_burl trunk with root buttresses, bark fissures & upper forks."""
    wal = P["walnut_burl"]
    c_edge = wal[0]
    c_deep = wal[2]
    c_mid = wal[5]
    c_lit = wal[7]
    c_hi = wal[9]

    if forks:
        for limb in forks:
            for i, (bx, by) in enumerate(limb):
                cv.dot(bx - 1, by, c_edge)
                cv.dot(bx, by, c_lit if (by > canopy_shadow_y and i % 2 == 0) else wal[4])
                cv.dot(bx + 1, by, c_deep)
                cv.dot(bx + 2, by, c_edge)

    for cx, y, hw in center_pts:
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        span = max(1, xr - xl + 1)
        in_shade = y <= canopy_shadow_y
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1.0, span - 1.0)
            fissure = ((y * 2 + x * 3) % 7 == 0) and (0.22 < rel < 0.78)
            if x == xl or x == xr:
                col = c_edge
            elif in_shade:
                col = wal[1] if rel > 0.5 else wal[3]
            elif fissure:
                col = c_deep
            elif rel <= 0.30:
                col = c_hi if (y % 4 != 0) else c_lit
            elif rel <= 0.58:
                col = c_lit if (y % 3 == 1) else c_mid
            elif rel <= 0.80:
                col = wal[3]
            else:
                col = wal[1]
            cv.dot(x, y, col)

    # Optional gnarled burl knot hollow on mid-trunk
    if burl_y is not None:
        cv.dot(23, burl_y, wal[8])
        cv.dot(24, burl_y, wal[1])
        cv.dot(25, burl_y, wal[0])
        cv.dot(24, burl_y + 1, wal[6])


def build_bough_mask(
    w: int,
    h: int,
    spec: BoughSpec,
    rng: random.Random,
    bounds: tuple[int, int, int, int],
) -> list[list[bool]]:
    xmin, ymin, xmax, ymax = bounds
    mask = [[False for _ in range(w)] for _ in range(h)]
    tuft_lib = TUFT_LINDEN if spec.style == "linden" else TUFT_BROADLEAF

    core_rx = max(2.0, spec.rx * 0.74)
    core_ry = max(1.8, spec.ry * 0.74)
    for y in range(max(ymin, int(spec.cy - spec.ry - 2)), min(ymax + 1, int(spec.cy + spec.ry + 3))):
        for x in range(max(xmin, int(spec.cx - spec.rx - 2)), min(xmax + 1, int(spec.cx + spec.rx + 3))):
            dx = (x - spec.cx) / core_rx
            dy = (y - spec.cy) / core_ry
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True

    circumference = 2.0 * math.pi * math.sqrt(0.5 * (spec.rx * spec.rx + spec.ry * spec.ry))
    n_tufts = max(10, int(round(circumference / 2.9)))
    phase = rng.uniform(0.0, math.pi * 2.0)
    for k in range(n_tufts):
        ang = phase + (2.0 * math.pi * k) / n_tufts + rng.uniform(-0.10, 0.10)
        lobe_mod = 0.88 + 0.14 * math.cos(3.0 * ang + phase * 0.7)
        px = int(round(spec.cx + math.cos(ang) * (spec.rx - 1.0) * lobe_mod))
        py = int(round(spec.cy + math.sin(ang) * (spec.ry - 0.8) * lobe_mod))
        tuft = tuft_lib[(k + rng.randint(0, len(tuft_lib) - 1)) % len(tuft_lib)]
        for tx, ty in tuft:
            xx = px + tx - 1
            yy = py + ty - 1
            if xmin <= xx <= xmax and ymin <= yy <= ymax:
                mask[yy][xx] = True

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
    primary_tones: list[Color],     # 7 tones: [0:contour, 1:crevice, 2:dark, 3:mid, 4:up_mid, 5:bright, 6:tip_hi]
    accent_tones: dict[int, Color],
    rng: random.Random,
    bounds: tuple[int, int, int, int],
    *,
    branch_windows: list[list[tuple[int, int, Color]]] | None = None,
) -> list[list[int]]:
    """Composite overlapping multi-lobed boughs with 2-5px leaf-tuft stamps & directional selvedge."""
    w, h = cv.w, cv.h
    xmin, ymin, xmax, ymax = bounds
    tone_buf: list[list[int]] = [[-1 for _ in range(w)] for _ in range(h)]
    acc_buf: list[list[bool]] = [[False for _ in range(w)] for _ in range(h)]

    for bough in boughs:
        mask = build_bough_mask(w, h, bough, rng, bounds)
        tufts = TUFT_LINDEN if bough.style == "linden" else TUFT_BROADLEAF

        # Carve ambient-occlusion crevice onto background boughs below/right
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if not mask[y][x]:
                    continue
                for ox, oy, cr_tone in ((1, 1, 0), (0, 1, 1), (1, 2, 1), (0, 2, 1), (2, 1, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and (not mask[ny][nx]) and tone_buf[ny][nx] >= 0:
                        tone_buf[ny][nx] = min(tone_buf[ny][nx], cr_tone)
                        acc_buf[ny][nx] = False

        local: list[list[int]] = [[-1 for _ in range(w)] for _ in range(h)]
        local_acc: list[list[bool]] = [[False for _ in range(w)] for _ in range(h)]
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if not mask[y][x]:
                    continue
                lx = (x - bough.cx) / max(1.0, bough.rx)
                ly = (y - bough.cy) / max(1.0, bough.ry)
                illum = (-0.58 * lx - 0.76 * ly + 0.35) * (0.45 + 0.55 * bough.light)
                local[y][x] = 2 if illum > 0.08 else 1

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
                            if py + 1 < h and not mask[py + 1][px] and tone >= 4:
                                continue
                            local[py][px] = max(local[py][px], tone)
                            local_acc[py][px] = use_acc

        stamp_pass(3, 0.08, 3, 2, 0.32)
        if bough.light >= 0.36:
            stamp_pass(4, 0.24, 3, 3, 0.34)
        if bough.light >= 0.56:
            stamp_pass(5, 0.42, 3, 3, 0.28)
        if bough.light >= 0.74:
            stamp_pass(6, 0.60, 4, 3, 0.20)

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

    # Anti-pepper cluster smoothing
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
                    continue
                if t not in nbr_tones:
                    best_t = Counter(nbr_tones).most_common(1)[0][0]
                    nxt_t[y][x] = best_t
                    nxt_a[y][x] = best_t in accent_tones and acc_buf[y][x]
        tone_buf = nxt_t
        acc_buf = nxt_a

    # Directional Selvedge Contour (sunlit top-left mid-selvedge, bottom-right material contour)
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
                rim_overrides.append((x, y, 0))
            elif nx > 0:
                rim_overrides.append((x, y, 0 if nx >= 1 else 1))
            elif ny < 0 and x <= global_cx + 5:
                rim_overrides.append((x, y, 3 if t >= 3 else 2))
            elif nx < 0 and y < global_cy + 4:
                rim_overrides.append((x, y, 3 if y < global_cy - 1 else 2))
            else:
                rim_overrides.append((x, y, 0))

    for x, y, rt in rim_overrides:
        tone_buf[y][x] = rt
        acc_buf[y][x] = False

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            t = tone_buf[y][x]
            if t < 0:
                continue
            if acc_buf[y][x] and t in accent_tones:
                cv.dot(x, y, accent_tones[t])
            else:
                cv.dot(x, y, primary_tones[t])

    if branch_windows:
        for bark_pixels in branch_windows:
            for bx, by, _ in bark_pixels:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        px, py = bx + dx, by + dy
                        if 0 <= px < w and 0 <= py < h and tone_buf[py][px] >= 2:
                            cv.dot(px, py, primary_tones[1 if (dx + dy < 0) else 0])
            for bx, by, bcol in bark_pixels:
                cv.dot(bx, by, bcol)

    return tone_buf


# =============================================================================
# 1. sp-ogv2-v3-tree-copper-beech.png (48x64, 3x4 tree-boulevard)
# =============================================================================
def gen_tree_copper_beech() -> Canvas:
    cv = Canvas(48, 64)
    rng = random.Random(5101)

    oxb = P["oxblood_brick"]
    cri = P["crimson_enamel"]
    ter = P["terracotta_ornament"]
    cop = P["burnished_copper"]
    mar = P["marigold_awning"]
    brs = P["gilded_brass"]
    irn = P["prussian_iron"]
    wal = P["walnut_burl"]
    bth = P["honey_bathstone"]
    soi = P["soil"]

    # 1) 2-step ground contact shadow (y=50..62)
    draw_contact_shadow(cv, cx=24.5, cy=56.4, rx=18.8, ry=5.8, ymin=50, ymax=62)

    # 2) Octagonal Victorian Prussian-Iron & Gilded-Brass Pavement Tree-Guard Grate (x=10..37, y=50..60)
    # 3/4 Bathstone octagonal street collar with 2px front vertical curb lip (y=59..60)
    curb_front = [
        (10, 54), (10, 57), (15, 60), (32, 60),
        (37, 57), (37, 54), (32, 51), (15, 51),
    ]
    cv.poly(curb_front, bth[2])
    cv.hline(15, 25, 59, bth[4])
    cv.line(10, 56, 15, 59, bth[4])

    curb_top = [
        (15, 50), (32, 50), (37, 53), (37, 56),
        (32, 59), (15, 59), (10, 56), (10, 53),
    ]
    cv.poly(curb_top, bth[7])
    cv.line(15, 50, 32, 50, bth[10])
    cv.line(10, 53, 15, 50, bth[10])
    cv.line(32, 59, 37, 56, bth[4])

    # Recessed octagonal Prussian-iron slotted grate (x=12..35, y=51..58)
    grate_oct = [
        (16, 51), (31, 51), (35, 53), (35, 56),
        (31, 58), (16, 58), (12, 56), (12, 53),
    ]
    cv.poly(grate_oct, irn[0])
    # Slotted radial & concentric prussian_iron bars
    for y in range(51, 59):
        for x in range(12, 36):
            if cv.get(x, y) != irn[0]:
                continue
            dx = abs(x - 23.5)
            dy = abs(y - 54.5)
            if dx <= 3.6 and dy <= 1.8:
                cv.dot(x, y, soi[1] if y >= 55 else soi[2])
            elif int(round(dx)) % 2 == 0 or y == 54:
                cv.dot(x, y, irn[5] if (x + y < 78) else irn[3])
            elif (x + y) % 2 == 0:
                cv.dot(x, y, irn[2])

    # Gilded-brass octagonal outer bezel & inner root-collar ring with corner rivets
    cv.line(16, 51, 31, 51, brs[10])
    cv.line(12, 53, 16, 51, brs[11])
    cv.line(16, 58, 31, 58, brs[6])
    cv.line(31, 58, 35, 56, brs[5])
    for rx, ry in [(16, 51), (31, 51), (13, 55), (34, 55), (16, 58), (31, 58)]:
        cv.dot(rx, ry, brs[12] if rx < 25 else brs[8])

    # Inner brass collar & short wrought-iron root-guard pickets (back half before trunk)
    for px in (19, 21, 26, 28):
        cv.vline(px, 49, 53, irn[2])
        cv.dot(px, 49, brs[9])

    # 3) Gnarled Walnut-Burl Branching Trunk (y=36..55)
    trunk_rows = [
        (24.0 + (0.4 if 44 <= y <= 48 else 0.0), y, 2.3 if y < 51 else (2.9 if y < 53 else 3.6))
        for y in range(37, 56)
    ]
    forks = [
        [(22, 40), (21, 39), (19, 38), (18, 37), (17, 36)],
        [(26, 40), (27, 39), (29, 38), (30, 37), (31, 36)],
    ]
    draw_gnarled_walnut_trunk(cv, trunk_rows, forks=forks, canopy_shadow_y=42, burl_y=46)

    # Front wrought-iron & gilded-brass collar hoop & spear finials in front of trunk root flare
    cv.hline(19, 28, 55, brs[7])
    cv.dot(20, 55, brs[11])
    cv.dot(27, 55, brs[5])
    for px in (19, 22, 25, 28):
        cv.vline(px, 52, 55, irn[4] if px < 24 else irn[2])
        cv.dot(px, 51, brs[11] if px < 24 else brs[8])

    # 4) 8 Overlapping Multi-Lobed Copper Beech Boughs (mc-c-city-tree-keyaki 7-8 lobe silhouette)
    boughs = [
        BoughSpec(cx=11.2, cy=33.0, rx=9.4, ry=6.5, light=0.44, style="broadleaf"),
        BoughSpec(cx=36.8, cy=33.2, rx=9.2, ry=6.5, light=0.26, style="broadleaf"),
        BoughSpec(cx=24.0, cy=35.2, rx=9.0, ry=6.0, light=0.33, style="broadleaf"),
        BoughSpec(cx=35.5, cy=16.2, rx=9.8, ry=7.2, light=0.68, style="broadleaf"),
        BoughSpec(cx=36.5, cy=25.2, rx=9.5, ry=6.8, light=0.50, style="broadleaf"),
        BoughSpec(cx=12.4, cy=15.4, rx=9.8, ry=7.2, light=0.94, style="broadleaf"),
        BoughSpec(cx=11.4, cy=24.8, rx=9.6, ry=6.8, light=0.80, style="broadleaf"),
        BoughSpec(cx=24.0, cy=9.6, rx=9.8, ry=7.5, light=1.00, style="broadleaf"),
    ]
    # Add central sunlit heart-bough bridging the crown lobes cleanly
    boughs.append(BoughSpec(cx=23.2, cy=21.2, rx=9.4, ry=6.8, light=0.86, style="broadleaf"))

    primary = [
        oxb[0],   # 0: material contour (#1f0c11, zero black)
        oxb[2],   # 1: deep under-canopy crevice
        cri[3],   # 2: rich crimson-plum shade
        ter[5],   # 3: warm copper-terracotta mid
        cop[7],   # 4: burnished copper cluster
        ter[9],   # 5: sunlit copper-coral leaf tuft
        mar[10],  # 6: golden marigold top-left leaf cluster tips!
    ]
    accents = {
        1: cop[1],
        2: oxb[5],
        3: cri[6],
        4: ter[7],
        5: mar[8],
        6: mar[11],
    }
    branch_peeks = [
        [(19, 32, wal[6]), (20, 33, wal[4]), (18, 31, wal[7]), (19, 31, wal[3])],
        [(29, 32, wal[4]), (28, 33, wal[3]), (30, 31, wal[5]), (29, 31, wal[2])],
    ]
    tone_buf = render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 2, 45, 42), branch_windows=branch_peeks
    )

    # Extra crisp golden marigold_awning & burnished_copper sunlit leaf-tip clusters on top-left crown
    sunlit_tips = [
        (19, 4, mar[11]), (20, 4, mar[10]), (20, 5, cop[9]),
        (23, 3, mar[11]), (24, 3, mar[9]), (22, 5, mar[10]),
        (8, 11, mar[11]), (9, 11, mar[10]), (9, 12, cop[9]),
        (12, 10, mar[10]), (13, 10, cop[10]),
        (6, 20, mar[10]), (7, 20, mar[9]), (7, 21, cop[8]),
        (16, 17, mar[11]), (17, 17, mar[9]),
    ]
    for sx, sy, scol in sunlit_tips:
        if 0 <= sx < 48 and 0 <= sy < 64 and tone_buf[sy][sx] >= 3:
            cv.dot(sx, sy, scol)

    # 5) Tiny Warm Fallen Copper/Crimson/Gold Leaves on Grate & Contact Shadow
    fallen_leaves = [
        (8, 56, mar[10]), (9, 56, cop[8]),
        (14, 54, mar[9]), (15, 54, cri[7]),
        (17, 57, cop[9]),
        (29, 53, mar[10]), (30, 53, ter[8]),
        (33, 56, cri[8]), (34, 56, mar[9]),
        (21, 59, cop[9]), (22, 59, mar[10]),
        (38, 57, ter[9]), (39, 57, cop[7]),
    ]
    for fx, fy, fcol in fallen_leaves:
        cv.dot(fx, fy, fcol)

    return cv


# =============================================================================
# 2. sp-ogv2-v3-tree-botanical-linden.png (48x64, 3x4 tree-boulevard)
# =============================================================================
def gen_tree_botanical_linden() -> Canvas:
    cv = Canvas(48, 64)
    rng = random.Random(5102)

    brg = P["british_racing_green"]
    ivy = P["english_ivy"]
    mos = P["heather_moss"]
    lim = P["citrus_lime"]
    brs = P["gilded_brass"]
    brz = P["antique_bronze"]
    irn = P["prussian_iron"]
    wal = P["walnut_burl"]
    bth = P["honey_bathstone"]
    lim_st = P["cotswold_limestone"]
    soi = P["soil"]

    # 1) Ground contact shadow (y=50..62)
    draw_contact_shadow(cv, cx=24.5, cy=56.5, rx=18.4, ry=5.7, ymin=50, ymax=62)

    # 2) Circular 3/4 Cotswold/Bathstone Curb Planter Bed (cx=24.0, cy=55.6, rx=11.6, ry=4.6)
    # 2px vertical front ashlar stone curb face (y=57..60)
    cv.ellipse(24.0, 56.8, 11.6, 4.4, lim_st[2])
    cv.ellipse(24.0, 56.2, 11.6, 4.3, lim_st[5])
    # Top stone coping ring
    cv.ellipse(24.0, 55.2, 11.5, 4.2, bth[8])
    for x in range(13, 35):
        for y in range(51, 54):
            if cv.get(x, y) == bth[8] and x < 26:
                cv.dot(x, y, bth[10])
    # Masoned stone joint ticks along front curb
    for jx in (16, 21, 27, 32):
        cv.vline(jx, 58, 59, lim_st[3])

    # Inner dark loam & velvety moss turf cushion inside circular stone curb
    cv.ellipse(24.0, 55.3, 8.8, 2.9, soi[1])
    cv.ellipse(23.6, 55.2, 7.6, 2.3, mos[4])
    for mx, my, mc in [
        (17, 55, mos[6]), (18, 55, ivy[5]), (19, 56, mos[5]),
        (28, 55, mos[3]), (29, 56, soi[2]), (21, 54, mos[7]),
    ]:
        cv.dot(mx, my, mc)

    # 3) Back Half of Victorian Wrought-Iron & Antique-Bronze Tree-Guard Corset (y=44..54)
    # Upper back hoop at y=45
    cv.hline(19, 28, 45, brz[4])
    for bx in (19, 21, 26, 28):
        cv.line(bx, 45, bx - (1 if bx < 24 else -1), 54, irn[1])

    # 4) Sculpted Walnut-Burl Trunk rising through corset into forked limbs (y=36..55)
    trunk_rows = [
        (24.0, y, 2.1 if y < 51 else (2.6 if y < 54 else 3.2))
        for y in range(37, 56)
    ]
    forks = [
        [(22, 40), (20, 39), (19, 38), (18, 37)],
        [(26, 40), (28, 39), (29, 38), (30, 37)],
    ]
    draw_gnarled_walnut_trunk(cv, trunk_rows, forks=forks, canopy_shadow_y=42, burl_y=None)

    # 5) Front Half of Ornate Hourglass Wrought-Iron & Antique-Bronze Tree-Guard Corset (y=44..56)
    # Flared hourglass vertical bars: wider at base (x=18..29, y=55), cinched at waist (y=49), flared at top (y=45)
    corset_bars = [
        (18, 55, 19, 50, 18, 45, brz[8], brz[6]),
        (21, 56, 22, 50, 21, 46, irn[5], irn[4]),
        (24, 56, 24, 50, 24, 46, brz[9], brz[7]),
        (26, 56, 26, 50, 27, 46, irn[3], irn[2]),
        (29, 55, 28, 50, 29, 45, brz[5], brz[3]),
    ]
    for x_bot, y_bot, x_mid, y_mid, x_top, y_top, c_lo, c_up in corset_bars:
        cv.line(x_bot, y_bot, x_mid, y_mid, c_lo)
        cv.line(x_mid, y_mid, x_top, y_top, c_up)
        # Decorative scrolled finial tip above corset rim
        cv.dot(x_top, y_top - 1, brs[11] if x_top <= 24 else brz[8])

    # Waistband & top-hoop antique_bronze / gilded_brass rings
    cv.hline(19, 28, 50, brz[7])
    cv.dot(20, 50, brs[11])
    cv.dot(24, 50, brs[10])
    cv.hline(18, 29, 46, brz[8])
    cv.hline(19, 24, 46, brs[10])
    cv.hline(18, 29, 55, brz[5])

    # 6) 9 Overlapping Botanical Linden Boughs (mc-c-city-tree-keyaki 7-8 lobe silhouette)
    boughs = [
        BoughSpec(cx=11.0, cy=33.0, rx=9.4, ry=6.5, light=0.45, style="linden"),
        BoughSpec(cx=37.0, cy=33.0, rx=9.2, ry=6.5, light=0.26, style="linden"),
        BoughSpec(cx=24.0, cy=35.0, rx=9.2, ry=6.1, light=0.34, style="linden"),
        BoughSpec(cx=35.6, cy=16.4, rx=9.8, ry=7.2, light=0.68, style="linden"),
        BoughSpec(cx=36.6, cy=25.4, rx=9.5, ry=6.8, light=0.50, style="linden"),
        BoughSpec(cx=12.4, cy=15.2, rx=9.8, ry=7.2, light=0.94, style="linden"),
        BoughSpec(cx=11.2, cy=24.8, rx=9.6, ry=6.8, light=0.80, style="linden"),
        BoughSpec(cx=24.0, cy=9.4, rx=9.8, ry=7.6, light=1.00, style="linden"),
        BoughSpec(cx=23.5, cy=21.2, rx=9.6, ry=6.8, light=0.86, style="linden"),
    ]

    primary = [
        brg[0],   # 0: material contour (#0c1f16, zero black)
        brg[2],   # 1: deep under-canopy crevice
        brg[4],   # 2: cool racing-green shadow
        ivy[6],   # 3: lush botanical mid-green
        ivy[9],   # 4: vibrant fern/ivy leaf cluster
        lim[8],   # 5: sunlit lime-green leaf tuft
        mos[11],  # 6: bright sunlit botanical crest
    ]
    accents = {
        2: ivy[4],
        3: brg[6],
        4: mos[7],
        5: ivy[11],
        6: lim[10],
    }
    branch_peeks = [
        [(19, 32, wal[6]), (20, 33, wal[4]), (18, 31, wal[7]), (19, 31, wal[3])],
        [(29, 32, wal[4]), (28, 33, wal[3]), (30, 31, wal[5]), (29, 31, wal[2])],
    ]
    tone_buf = render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 2, 45, 42), branch_windows=branch_peeks
    )

    # 7) Warm Sunlit Linden Blossom Bract Clusters (gilded_brass + honey_bathstone) on top-left crown
    blossom_clusters = [
        (21, 5), (12, 11), (17, 14), (8, 19), (25, 11), (15, 23), (22, 18), (30, 15),
    ]
    for bx, by in blossom_clusters:
        pts = [
            (bx, by, bth[11]),
            (bx + 1, by, brs[12]),
            (bx, by + 1, brs[10]),
            (bx + 1, by + 1, bth[9]),
        ]
        for px, py, pcol in pts:
            if 0 <= px < 48 and 0 <= py < 64 and tone_buf[py][px] >= 3:
                cv.dot(px, py, pcol)

    return cv


# =============================================================================
# 3. sp-ogv2-v3-foundry-flywheel-skid.png (48x32, 3x2)
# =============================================================================
def gen_foundry_flywheel_skid() -> Canvas:
    cv = Canvas(48, 32)

    tek = P["teak_varnish"]
    wal = P["walnut_burl"]
    irn = P["prussian_iron"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    pew = P["pewter_zinc"]
    ivo = P["portland_ivory"]
    cri = P["crimson_enamel"]

    # 1) Ground Contact Shadow strictly under the timber sled runners (y=26..30)
    cv.ellipse(24.5, 28.5, 21.5, 2.3, P["pavement"][0])
    cv.ellipse(24.5, 28.6, 18.5, 1.6, P["asphalt"][0])

    # 2) Open-Frame Heavy Timber Transport Skid — Rear (North) Beam & 3 Cross-Bolsters (NOT a box!)
    # Rear longitudinal timber beam (x=5..43, y=20..23) with chamfered sled ends
    cv.hline(6, 42, 20, tek[8])       # sunlit top bevel of rear beam
    cv.hline(5, 43, 21, tek[6])       # top plane
    cv.hline(5, 43, 22, wal[4])       # inner vertical face facing the slot
    cv.hline(6, 42, 23, wal[1])       # shadow under rear beam
    # Iron end-straps & rear towing ring at left/right tips
    cv.rect(5, 20, 6, 22, irn[3])
    cv.rect(42, 20, 43, 22, irn[2])

    # Three heavy transverse timber cross-bolsters bridging rear beam -> front beam (leaving open gaps!)
    for bx0, bx1 in [(8, 12), (24, 27), (34, 41)]:
        cv.rect(bx0, 21, bx1, 25, tek[7])
        cv.vline(bx0, 21, 25, wal[3])
        cv.vline(bx1, 21, 25, wal[2])
        cv.hline(bx0 + 1, bx1 - 1, 22, tek[9])
        # Hex tie-bolt + brass washer on rear bolster end
        mid_x = (bx0 + bx1) // 2
        cv.dot(mid_x, 21, pew[10])
        cv.dot(mid_x + 1, 21, irn[2])

    # Far-side Cast-Iron Bearing Pillow-Block behind flywheel axle (x=17..21, y=15..21)
    cv.poly([(17, 21), (18, 15), (20, 15), (21, 21)], irn[2])
    cv.vline(18, 15, 20, irn[4])

    # 3) Giant Upright Spoked Precision Flywheel (cx=18, cy=14, r=12 -> x=6..31, y=2..26)
    #    IMPORTANT: Wedge windows between spokes stay 100% CLEAR (0,0,0,0) above the skid!
    cx, cy = 18.0, 14.0

    # 3a) Far-side 3/4 rim thickness (+1.6px right, +0.4px down) for genuine 3/4 wheel depth
    for y in range(2, 26):
        for x in range(6, 33):
            d_back = math.hypot(x - (cx + 1.7), y - (cy + 0.4))
            if 9.9 <= d_back <= 12.1:
                # Gear/timing notches on right outer cylinder face
                c_b = irn[3] if (x + y) % 2 == 0 else irn[1]
                if y >= 22 or x >= 29:
                    c_b = irn[0]
                cv.dot(x, y, c_b)

    # 3b) 6 Tapered Radial Spokes at 30, 90, 150, 210, 270, 330 deg (crisp 2:1 & vertical pixel lines!)
    spoke_angles = [math.radians(a) for a in (30, 90, 150, 210, 270, 330)]
    for ang in spoke_angles:
        ux, uy = math.cos(ang), math.sin(ang)
        px_n, py_n = -uy, ux  # perpendicular normal
        # Sample densely from hub (r=3.2) to inner rim (r=10.2)
        for step in range(30, 103):
            rr = step * 0.1
            sx = cx + ux * rr
            sy = cy + uy * rr
            ix, iy = int(round(sx)), int(round(sy))
            # Shade spoke with top-left light
            lit = (-0.6 * ux - 0.8 * uy) > -0.1
            cv.dot(ix, iy, irn[7] if lit else irn[5])
            # 2px sturdy spoke web with dark prussian_iron[1] shadow edge
            sx2 = int(round(sx + px_n * 0.75))
            sy2 = int(round(sy + py_n * 0.75))
            if (sx2, sy2) != (ix, iy):
                cv.dot(sx2, sy2, irn[2] if sy2 >= iy else irn[6])
            # Brass spoke-root collar near hub (r=3.6..4.8)
            if 3.6 <= rr <= 4.6:
                cv.dot(ix, iy, brs[9] if lit else brs[6])

    # 3c) Front Precision Rim (outer contour r=11.4..12.2, gilded_brass balance band r=10.5..11.4,
    #     inner prussian_iron web r=9.5..10.5, inner contour r=9.0..9.5)
    for y in range(1, 27):
        for x in range(5, 32):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            illum = (-0.65 * dx - 0.75 * dy) / max(1.0, d)
            if 11.45 <= d <= 12.25:
                # Material-colored outer rim contour (brighter steel-blue on sunlit top-left, irn[0] bottom-right)
                cv.dot(x, y, irn[2] if illum > 0.35 else irn[0])
            elif 10.45 <= d < 11.45:
                # Polished gilded_brass outer flywheel balance rim!
                if illum > 0.55:
                    cv.dot(x, y, brs[12])
                elif illum > 0.15:
                    cv.dot(x, y, brs[10])
                elif illum > -0.25:
                    cv.dot(x, y, brs[8])
                else:
                    cv.dot(x, y, brs[5])
            elif 9.55 <= d < 10.45:
                # Machined prussian_iron inner web flange
                cv.dot(x, y, irn[7] if illum > 0.2 else (irn[4] if illum > -0.25 else irn[2]))
            elif 9.00 <= d < 9.55:
                # Crisp inner rim contour framing the CLEAR spoke windows
                cv.dot(x, y, irn[1] if illum > 0.1 else irn[0])

    # Specular white-gold glint on top-left flywheel brass rim + 6 pewter rim bolts
    cv.dot(11, 5, brs[13])
    cv.dot(12, 4, brs[13])
    for a_deg in (0, 60, 120, 180, 240, 300):
        ar = math.radians(a_deg)
        bx = int(round(cx + math.cos(ar) * 10.1))
        by = int(round(cy + math.sin(ar) * 10.1))
        cv.dot(bx, by, pew[10] if by < cy else pew[6])

    # 3d) Central Machined Brass & Iron Hub (r<=3.5) + Protruding 3/4 Steel Crankshaft Journal
    for y in range(int(cy) - 4, int(cy) + 5):
        for x in range(int(cx) - 4, int(cx) + 5):
            d = math.hypot(x - cx, y - cy)
            if d <= 3.5:
                if d >= 2.7:
                    cv.dot(x, y, irn[1])
                elif x + y < cx + cy:
                    cv.dot(x, y, brs[11])
                else:
                    cv.dot(x, y, brs[7])
    # Gleaming 3/4 protruding axle end & brass oil-cup on front A-frame journal pedestal
    cv.rect(17, 13, 19, 15, pew[8])
    cv.dot(17, 13, pew[11])
    cv.dot(18, 14, irn[1])

    # Near-side Cast-Iron A-Frame Bearing Pedestal (x=15..21, y=15..25) bolted to front skid beam
    cv.poly([(15, 25), (17, 15), (19, 15), (21, 25)], irn[3])
    cv.line(15, 25, 17, 15, irn[6])
    cv.line(21, 25, 19, 15, irn[0])
    cv.vline(18, 17, 24, irn[1])              # recessed web slot on pedestal
    cv.dot(18, 12, brs[12])                   # tiny brass sight-feed lubricator atop bearing!
    cv.hline(14, 22, 25, irn[5])              # bolted base footplate
    cv.dot(15, 25, pew[10])
    cv.dot(21, 25, pew[8])

    # 4) Right Side: Burnished-Copper Steam Governor Cylinder, Watt Flyballs & Brass Gauge (x=28..44, y=6..25)
    # Flanged horizontal copper steam feed pipe linking governor to flywheel axle bearing (x=21..33, y=18..20)
    cv.hline(21, 33, 18, cop[9])
    cv.hline(21, 33, 19, cop[5])
    cv.hline(21, 33, 20, cop[1])
    cv.vline(27, 17, 20, brs[10])             # brass union flange ring
    cv.vline(28, 17, 20, brs[5])

    # Sculpted vertical burnished_copper steam governor cylinder (x=32..39, y=13..24)
    for y in range(14, 25):
        cv.dot(32, y, cop[1])
        cv.dot(33, y, cop[7])
        cv.dot(34, y, cop[10])                # bright cylindrical copper highlight!
        cv.dot(35, y, cop[8])
        cv.dot(36, y, cop[6])
        cv.dot(37, y, cop[4])
        cv.dot(38, y, cop[2])
        cv.dot(39, y, cop[0])
    # 3/4 Domed copper cylinder head (y=12..14)
    cv.ellipse(35.5, 13.5, 3.6, 1.5, cop[7])
    cv.hline(33, 36, 12, cop[10])
    # Riveted gilded_brass cylinder straps (y=15, y=20, y=24)
    for sy in (15, 20, 24):
        cv.hline(32, 39, sy, brs[8])
        cv.dot(33, sy, brs[12])
        cv.dot(34, sy, brs[13])
        cv.dot(38, sy, brs[4])

    # Spinning Watt Centrifugal Flyball Governor atop cylinder (x=31..40, y=6..12)
    cv.vline(35, 6, 12, pew[9])               # central governor spindle
    cv.vline(36, 7, 12, irn[3])
    cv.dot(35, 6, brs[12])                    # spindle finial
    # Left & right pantograph linkage arms
    cv.line(35, 7, 32, 10, brs[9])
    cv.line(36, 7, 39, 10, brs[7])
    cv.line(32, 10, 35, 11, brs[6])
    cv.line(39, 10, 36, 11, brs[5])
    # Twin gleaming brass flyball spheres at (31..32, 9..10) and (39..40, 9..10)
    cv.rect(31, 9, 32, 10, brs[10])
    cv.dot(31, 9, brs[13])
    cv.rect(39, 9, 40, 10, brs[9])
    cv.dot(39, 9, brs[12])

    # Crisp Round Gilded-Brass & Ivory Steam Pressure Gauge (x=39..44, y=13..18, zero text!)
    cv.hline(40, 43, 13, brs[11])
    cv.hline(40, 43, 18, brs[4])
    cv.vline(39, 14, 17, brs[10])
    cv.vline(44, 14, 17, brs[5])
    cv.rect(40, 14, 43, 17, ivo[11])          # porcelain dial face
    cv.dot(43, 14, cri[7])                    # red high-pressure arc pip
    cv.dot(41, 16, irn[1])                    # needle pivot
    cv.dot(42, 15, cri[6])                    # diagonal pressure needle!

    # 5) Near (South) Heavy Chamfered Timber Runner Beam + Iron Tie-Bolts & Wheel Chocks (x=2..45, y=24..29)
    # Timber wheel chock wedges flanking flywheel base at x=10..13 and x=22..25
    cv.poly([(10, 25), (13, 23), (13, 25)], tek[8])
    cv.line(10, 25, 13, 23, tek[10])
    cv.poly([(22, 23), (25, 25), (22, 25)], tek[6])

    # Front timber beam: 2px sunlit 3/4 top bevel (y=25..26) + 2px wood-grain side face (y=27..28) + contour (y=29)
    cv.hline(4, 43, 25, tek[10])
    cv.hline(28, 43, 25, tek[9])
    cv.hline(3, 44, 26, tek[7])
    # Wood-grain front vertical face (y=27..28)
    for x in range(3, 45):
        grain = tek[6] if (x * 3) % 7 in (0, 1, 2) else (tek[5] if x < 26 else wal[5])
        cv.dot(x, 27, grain)
        cv.dot(x, 28, wal[3] if (x % 5 == 0) else wal[4])
    # Material-colored bottom & beveled sled-end contours (walnut_burl[0], zero black!)
    cv.hline(5, 42, 29, wal[0])
    cv.line(2, 26, 5, 29, wal[0])
    cv.line(45, 26, 42, 29, wal[0])
    cv.dot(3, 26, tek[9])
    cv.dot(4, 27, tek[7])
    cv.dot(44, 26, wal[4])

    # Forged Prussian-iron tie-bolt straps & hex bolt heads along front timber beam
    for tx in (7, 15, 25, 34, 41):
        cv.vline(tx, 25, 28, irn[2])
        cv.vline(tx + 1, 25, 28, irn[0])
        cv.dot(tx, 25, irn[6])
        cv.dot(tx, 27, pew[10])               # gleaming hex tie-bolt nut!

    # Heavy forged iron towing clevis ring on left sled nose (x=1..3, y=26..28) & right nose (x=44..46)
    cv.dot(1, 27, irn[6])
    cv.dot(2, 26, irn[7])
    cv.dot(2, 28, irn[1])
    cv.dot(45, 27, irn[5])
    cv.dot(46, 27, irn[2])

    # Sanity assertion: verify genuine CLEAR background pockets exist between upper spokes!
    clear_in_wheel = sum(
        1
        for y in range(5, 19)
        for x in range(9, 27)
        if 4.2 <= math.hypot(x - cx, y - cy) <= 8.6 and cv.get(x, y) == CLEAR
    )
    assert clear_in_wheel >= 45, f"Expected >=45 CLEAR spoke-gap pixels, got {clear_in_wheel}"

    return cv


# =============================================================================
# 4. sp-ogv2-v3-quayside-cargo-hoist.png (32x32, 2x2)
# =============================================================================
def gen_quayside_cargo_hoist() -> Canvas:
    cv = Canvas(32, 32)

    irn = P["prussian_iron"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    pew = P["pewter_zinc"]
    nav = P["royal_navy_cloth"]
    tek = P["teak_varnish"]
    wal = P["walnut_burl"]
    lth = P["oiled_leather"]
    stn = P["warm_gas_stone"]

    # 1) Ground Shadows: Right crane pedestal shadow + Left detached floating-bale drop shadow!
    cv.ellipse(22.5, 28.2, 7.5, 2.5, P["pavement"][0])
    cv.ellipse(22.5, 28.4, 5.8, 1.7, P["asphalt"][0])

    # Detached oval shadow on quay at y=28..30 under suspended bale (y=26..27 stays CLEAR!)
    cv.ellipse(8.0, 29.0, 5.6, 1.5, P["pavement"][0])
    cv.ellipse(8.0, 29.0, 3.8, 0.9, P["asphalt"][0])

    # 2) Bolted Circular Prussian-Iron & Stone Pedestal (cx=22.0, cy=26.5, x=15..29, y=22..29)
    cv.ellipse(22.0, 27.2, 6.8, 2.3, stn[2])          # stone plinth curb
    cv.ellipse(22.0, 26.5, 6.6, 2.2, stn[6])          # stone plinth top
    cv.ellipse(22.0, 26.2, 5.6, 1.9, irn[1])          # cast-iron base flange contour
    cv.ellipse(22.0, 25.8, 5.3, 1.7, irn[4])          # cast-iron circular flange top
    cv.hline(18, 22, 25, irn[7])                      # top-left sunlit iron highlight
    # 6 bright brass/pewter anchor bolts around circular flange
    for bx, by, bc in [
        (17, 26, brs[11]), (19, 27, brs[12]), (22, 27, brs[10]),
        (25, 27, brs[8]), (26, 25, pew[9]), (19, 25, brs[12]),
    ]:
        cv.dot(bx, by, bc)

    # Tapered Cylindrical Rotating Davit Column (x=19..24, y=13..25) + Gilded-Brass Slewing Gear Ring
    for y in range(13, 26):
        cv.dot(19, y, irn[1])
        cv.dot(20, y, irn[7])
        cv.dot(21, y, irn[8] if y < 20 else irn[6])
        cv.dot(22, y, irn[4])
        cv.dot(23, y, irn[2])
        cv.dot(24, y, irn[0])

    # Toothed gilded_brass slewing gear collar at y=22..23
    cv.hline(18, 25, 22, brs[9])
    cv.hline(18, 25, 23, brs[4])
    for gx in (18, 20, 22, 24):
        cv.dot(gx, 22, brs[12] if gx <= 22 else brs[7])

    # 3) Geared Gilded-Brass Winch Drum & Hand Crank on Right Side of Column (x=22..30, y=13..21)
    # Wound copper/steel cable barrel (x=22..26, y=15..19)
    cv.rect(22, 15, 26, 19, pew[5])
    for wx in (23, 24, 25):
        cv.vline(wx, 15, 19, pew[9] if wx % 2 == 1 else irn[3])
    cv.hline(22, 26, 15, pew[10])

    # Large toothed gilded_brass spur gear wheel (cx=26, cy=17, r=3.3)
    for y in range(13, 22):
        for x in range(23, 30):
            d = math.hypot(x - 26.0, y - 17.0)
            if 2.3 <= d <= 3.5:
                tooth = (x + y) % 2 == 0
                if x + y < 43:
                    cv.dot(x, y, brs[12] if tooth else brs[9])
                else:
                    cv.dot(x, y, brs[7] if tooth else brs[3])
            elif d < 1.5:
                cv.dot(x, y, irn[2])
    cv.dot(26, 17, brs[11])
    # Forged iron winch crank arm & walnut_burl handle grip (x=27..30, y=17..20)
    cv.line(26, 17, 28, 20, irn[5])
    cv.hline(28, 30, 20, wal[7])
    cv.dot(30, 20, brs[10])

    # Diagonal hoist cable running from winch drum up into jib spine
    cv.line(23, 14, 15, 5, pew[8])

    # 4) Curved Riveted Burnished-Copper-Trimmed Jib Arm Arching Up-Left (x=6..24, y=1..14)
    # Parametric swan-neck curve from column top (22, 14) -> crown (16, 2) -> pulley head (8, 4)
    jib_pts: list[tuple[float, float]] = []
    for i in range(36):
        t = i / 35.0
        # Quadratic/cubic Bezier: P0=(22,14), P1=(22,1.5), P2=(13,0.8), P3=(8,4.5)
        u = 1.0 - t
        bx = u**3 * 22.0 + 3 * u**2 * t * 22.2 + 3 * u * t**2 * 13.0 + t**3 * 8.0
        by = u**3 * 14.0 + 3 * u**2 * t * 1.6 + 3 * u * t**2 * 1.0 + t**3 * 4.5
        jib_pts.append((bx, by))

    # Draw heavy prussian_iron inner web + burnished_copper outer dorsal flange
    for bx, by in jib_pts:
        ix, iy = int(round(bx)), int(round(by))
        # Inner/underneath iron web (2-3px thick)
        cv.dot(ix, iy + 1, irn[6] if ix < 18 else irn[4])
        cv.dot(ix, iy + 2, irn[2])
        cv.dot(ix + 1, iy + 2, irn[0])
        # Dorsal burnished_copper trim spine along top-outer curve!
        cv.dot(ix, iy, cop[9] if iy <= 5 else cop[7])
        if iy <= 4:
            cv.dot(ix, max(1, iy - 1), cop[3])

    # Diagonal riveted gusset knee-brace under jib arch (from (20, 14) to (14, 5))
    cv.line(19, 13, 13, 5, irn[5])
    cv.line(20, 14, 14, 6, irn[1])
    # Gilded-brass rivets spaced cleanly along the curved copper/iron jib boom
    for rx, ry in [(21, 11), (20, 8), (19, 5), (16, 3), (13, 3), (10, 4)]:
        cv.dot(rx, ry, brs[12])

    # Pulley head housing & gilded_brass sheave wheel at (6..10, 3..6)
    cv.rect(7, 3, 9, 6, irn[2])
    cv.rect(7, 4, 9, 5, brs[10])
    cv.dot(7, 4, brs[13])
    cv.dot(6, 4, irn[6])
    cv.dot(8, 6, brs[6])

    # 5) Iron Chain, Brass Swivel Hook & Suspended Royal-Navy Tea/Spice Bale (x=2..14, y=6..25)
    #    Note: Bale bottom is at y=25 (with contour at y=25), leaving y=26..27 100% CLEAR above y=28 shadow!
    for cy_link in range(7, 12):
        if cy_link % 2 == 1:
            cv.dot(8, cy_link, pew[10])
            cv.dot(9, cy_link, irn[2])
        else:
            cv.dot(8, cy_link, irn[5])

    # Forged gilded_brass swivel shackle & cargo hook (x=7..9, y=12..14)
    cv.hline(7, 9, 12, brs[11])
    cv.dot(8, 13, brs[12])
    cv.dot(7, 13, brs[8])
    cv.dot(7, 14, brs[10])
    cv.dot(8, 14, brs[5])

    # Taut oiled_leather / hemp sling ropes spreading from hook (8,14) to bale corners (4,17) & (12,17)
    cv.line(7, 14, 4, 17, lth[10])
    cv.line(9, 14, 12, 17, lth[8])

    # Bound 3/4 Royal-Navy-Cloth & Teak-Varnish Tea/Spice Bale (x=2..14, y=16..25)
    # Pillowed 3/4 top surface of indigo cloth bale (x=3..13, y=16..19)
    cv.poly([(4, 16), (12, 16), (14, 18), (2, 18)], nav[7])
    cv.hline(4, 10, 17, nav[9])                       # sunlit cloth crown
    cv.hline(5, 8, 16, nav[10])
    cv.hline(3, 13, 18, nav[6])

    # Front & side 3/4 pillowed cloth body (x=2..14, y=18..25)
    for y in range(18, 26):
        # Slight barrel pillow bulge on mid-rows y=20..23
        xl = 2 if 19 <= y <= 24 else 3
        xr = 14 if 19 <= y <= 24 else 13
        for x in range(xl, xr + 1):
            if y == 25 or x == xr:
                cv.dot(x, y, nav[0])                  # material-colored royal_navy_cloth[0] contour!
            elif x == xl:
                cv.dot(x, y, nav[2])
            elif x <= 6:
                cv.dot(x, y, nav[8] if y <= 21 else nav[6])
            elif x <= 10:
                cv.dot(x, y, nav[6] if y <= 21 else nav[4])
            else:
                cv.dot(x, y, nav[3] if x < 13 else nav[1])

    # Teak-varnish protective shipping battens & criss-cross leather/brass cargo straps!
    # Top & bottom horizontal teak slat battens on bale edges
    cv.hline(3, 13, 18, tek[8])
    cv.dot(4, 18, tek[10])
    cv.hline(3, 13, 24, tek[5])
    cv.hline(3, 8, 24, tek[7])
    # Vertical strapped oiled_leather & brass-buckled bands at x=5 and x=11 across top & front!
    for sx in (5, 11):
        cv.vline(sx, 16, 25, lth[9] if sx == 5 else lth[6])
        cv.dot(sx, 17, lth[11] if sx == 5 else lth[8])
        cv.dot(sx, 21, brs[12] if sx == 5 else brs[9])   # gleaming brass strap buckle!
        cv.dot(sx, 25, wal[0])
    # Diagonal stitched hemp twine cross on front of indigo spice bale (zero letters!)
    cv.line(6, 19, 10, 23, tek[9])
    cv.line(10, 19, 6, 23, tek[8])
    cv.dot(8, 21, brs[11])                               # central wax/brass customs seal!

    # Assert clear hover air-gap between bale (y<=25) and drop shadow (y>=28)
    for x in range(2, 15):
        assert cv.get(x, 26) == CLEAR and cv.get(x, 27) == CLEAR

    return cv


# =============================================================================
# 5. sp-ogv2-v3-over-jubilee-bunting-4w.png (64x32, 4x2 overhead, y=2..26 ONLY)
# =============================================================================
def gen_over_jubilee_bunting_4w() -> Canvas:
    cv = Canvas(64, 32)

    irn = P["prussian_iron"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    brz = P["antique_bronze"]
    cri = P["crimson_enamel"]
    ivo = P["portland_ivory"]
    cob = P["cobalt_enamel"]
    brg = P["british_racing_green"]
    amb = P["gaslight_amber"]
    top = P["stained_topaz"]

    def draw_wall_bracket(left_side: bool) -> None:
        """Ornate Victorian wrought-iron wall scroll bracket at x=0..3 or x=60..63 (y=2..17)."""
        wx0 = 0 if left_side else 62
        wx1 = 1 if left_side else 63
        # Bolted vertical cast-iron wall backplate (y=2..17)
        cv.rect(wx0, 2, wx1, 17, irn[3] if left_side else irn[2])
        cv.vline(wx0 if left_side else wx1, 2, 17, irn[0])
        cv.vline(wx1 if left_side else wx0, 3, 16, irn[6] if left_side else irn[5])
        for by in (3, 9, 16):
            cv.dot(wx1 if left_side else wx0, by, brs[11])

        # Horizontal top arm (y=4..5) + diagonal S-scroll corbel brace (y=6..15)
        if left_side:
            cv.hline(1, 4, 4, irn[7])
            cv.hline(1, 4, 5, irn[2])
            cv.dot(4, 3, brs[12])                     # brass finial knob at bracket tip
            cv.line(1, 14, 3, 6, irn[5])
            cv.line(1, 15, 3, 7, irn[1])
            # Curled iron scroll volute + brass rosette at (2, 10)
            cv.dot(3, 10, irn[6])
            cv.dot(2, 10, brs[11])
            cv.dot(2, 11, irn[2])
        else:
            cv.hline(59, 62, 4, irn[6])
            cv.hline(59, 62, 5, irn[1])
            cv.dot(59, 3, brs[11])
            cv.line(62, 14, 60, 6, irn[4])
            cv.line(62, 15, 60, 7, irn[0])
            cv.dot(60, 10, irn[5])
            cv.dot(61, 10, brs[10])
            cv.dot(61, 11, irn[1])

    draw_wall_bracket(left_side=True)
    draw_wall_bracket(left_side=False)

    # Catenary curve y_cable(x) from x=3..60: y=5.0 at ends, dipping to y=10.6 at x=31.5
    def cable_y(x: float) -> float:
        u = (x - 31.5) / 28.5
        return 10.6 - 5.6 * (u * u)

    # Secondary upper decorative brass festoon swags near left/right brackets
    for x in range(4, 15):
        u = (x - 9.5) / 5.5
        fy = int(round(6.8 - 1.8 * u * u))
        cv.dot(x, fy, brz[7])
    for x in range(49, 60):
        u = (x - 54.5) / 5.5
        fy = int(round(6.8 - 1.8 * u * u))
        cv.dot(x, fy, brz[6])

    # Draw Alternating Triangular Cloth Jubilee Pennants BEFORE cable top highlight so they hang cleanly
    # 8 rich fluttering pennants arranged in 4 pairs flanking the 3 globe lanterns (x=15, 31.5, 48)
    pennant_specs = [
        (5, 9, cri, brs[11]),    # 1: Crimson enamel + gold pip
        (10, 13, ivo, cri[7]),   # 2: Portland ivory + crimson pip
        (18, 22, cob, brs[11]),  # 3: Cobalt enamel + gold pip
        (24, 28, brs, cri[6]),   # 4: Gilded brass + crimson pip
        (35, 39, brg, brs[11]),  # 5: British racing green + gold pip
        (41, 45, cri, ivo[11]),  # 6: Crimson enamel + ivory pip
        (51, 54, ivo, cob[7]),   # 7: Portland ivory + cobalt pip
        (55, 59, cob, brs[11]),  # 8: Cobalt enamel + gold pip
    ]
    for idx, (px0, px1, ramp, pip_col) in enumerate(pennant_specs):
        pw = px1 - px0 + 1
        top_y = int(round(cable_y(0.5 * (px0 + px1)))) + 1
        # Slight breeze flutter: tip shifts +1px right on odd pennants
        tip_x = (px0 + px1) // 2 + (1 if idx % 2 == 0 else 0)
        height = 7 if pw >= 5 else 6
        for dy in range(height):
            t = dy / max(1.0, height - 1.0)
            xl = int(round(px0 * (1.0 - t) + tip_x * t))
            xr = int(round(px1 * (1.0 - t) + tip_x * t))
            yy = top_y + dy
            for xx in range(xl, xr + 1):
                if dy == height - 1:
                    col = ramp[1]                     # material-colored pennant tip contour
                elif xx == xr and xr > xl:
                    col = ramp[2]                     # shaded right cloth edge
                elif xx == xl:
                    col = ramp[10] if dy <= 3 else ramp[8]  # sunlit left cloth selvedge!
                elif xx == xl + 1 and dy <= 4:
                    col = ramp[11]                    # bright cloth fold highlight
                else:
                    col = ramp[7] if dy <= 3 else ramp[5]
                cv.dot(xx, yy, col)
        # Decorative Jubilee heraldic pip / stripe inside upper pennant (zero letters!)
        mid_px = (px0 + px1) // 2
        cv.dot(mid_px, top_y + 1, pip_col)
        cv.dot(mid_px, top_y + 2, pip_col)
        # White/gold header tape binding pennant onto cable
        cv.hline(px0, px1, top_y, brs[10] if ramp is not brs else ivo[10])

    # Main Braided Catenary Cable across x=3..60 (2px braided iron + gilded-brass sheen)
    for x in range(3, 61):
        cy_i = int(round(cable_y(x)))
        cv.dot(x, cy_i, brs[10] if x % 2 == 0 else brz[8])
        cv.dot(x, cy_i + 1, irn[1])

    # 3 Hanging Blown-Glass Gaslight-Amber Globe Lanterns with Warm Brass & Copper Caps!
    # Left (cx=15.0, y=8..22), Center Royal Globe (cx=31.5, y=11..26), Right (cx=48.0, y=8..22)
    def draw_globe_lantern(cx_f: float, chain_top_y: int, royal_center: bool = False) -> None:
        lx = int(round(cx_f))
        # Brass suspension ring & chain links from catenary cable
        cv.dot(lx, chain_top_y, brs[12])
        cv.dot(lx, chain_top_y + 1, brz[7])
        cap_y = chain_top_y + 2

        if royal_center:
            # Larger central Jubilee Royal Globe Lantern (x=28..35, y=13..26 — bottom tip strictly y=26!)
            # Scalloped burnished_copper & gilded_brass pagoda crown cap (y=13..15)
            cv.hline(30, 33, cap_y, brs[11])
            cv.hline(29, 34, cap_y + 1, cop[8])
            cv.dot(30, cap_y + 1, cop[10])
            cv.hline(28, 35, cap_y + 2, brs[10])
            cv.dot(29, cap_y + 2, brs[13])
            cv.dot(35, cap_y + 2, brs[4])

            # Plump blown-glass gaslight_amber globe (x=28..35, y=16..23)
            g_top = cap_y + 3  # 16
            for gy in range(g_top, g_top + 8):  # 16..23
                wide = 1 if (g_top + 1 <= gy <= g_top + 5) else 0
                gx0, gx1 = 29 - wide, 34 + wide
                for gx in range(gx0, gx1 + 1):
                    d = math.hypot(gx - 31.2, gy - (g_top + 3.2))
                    if gx == gx0 or gx == gx1:
                        cv.dot(gx, gy, top[4] if gx == gx1 else top[8])
                    elif d <= 1.5:
                        cv.dot(gx, gy, amb[13])       # incandescent white-amber gas mantle!
                    elif d <= 2.7:
                        cv.dot(gx, gy, amb[11])
                    elif d <= 3.8:
                        cv.dot(gx, gy, amb[9])
                    else:
                        cv.dot(gx, gy, top[7])
            # Specular blown-glass glint & delicate iron meridian rib
            cv.dot(29, g_top + 1, ivo[11])
            cv.vline(35, g_top + 2, g_top + 5, irn[2])
            # Brass bottom cup & acorn drop finial ending cleanly at y=26!
            cv.hline(29, 34, g_top + 8, brs[9])       # y=24
            cv.dot(30, g_top + 8, brs[12])
            cv.hline(30, 33, g_top + 9, cop[6])       # y=25
            cv.hline(31, 32, g_top + 10, brs[11])     # y=26 (strict bottom bound!)
        else:
            # Side Blown-Glass Globe Lantern (cx=15 or 48, y=10..22)
            cv.hline(lx - 1, lx + 1, cap_y, brs[11])
            cv.hline(lx - 2, lx + 2, cap_y + 1, cop[8])
            cv.dot(lx - 1, cap_y + 1, cop[10])
            cv.hline(lx - 3, lx + 3, cap_y + 2, brs[10])
            cv.dot(lx - 2, cap_y + 2, brs[13])

            g_top = cap_y + 3
            for gy in range(g_top, g_top + 7):
                wide = 1 if (g_top + 1 <= gy <= g_top + 4) else 0
                gx0, gx1 = lx - 2 - wide, lx + 2 + wide
                for gx in range(gx0, gx1 + 1):
                    d = math.hypot(gx - (lx - 0.3), gy - (g_top + 2.7))
                    if gx == gx0 or gx == gx1:
                        cv.dot(gx, gy, top[4] if gx == gx1 else top[8])
                    elif d <= 1.3:
                        cv.dot(gx, gy, amb[13])
                    elif d <= 2.3:
                        cv.dot(gx, gy, amb[11])
                    else:
                        cv.dot(gx, gy, amb[8] if gx <= lx else top[7])
            cv.dot(lx - 2, g_top + 1, ivo[11])
            cv.hline(lx - 2, lx + 2, g_top + 7, brs[9])
            cv.dot(lx - 1, g_top + 7, brs[12])
            cv.dot(lx, g_top + 8, brs[11])            # acorn finial at y=22!

    draw_globe_lantern(15.0, chain_top_y=int(round(cable_y(15.0))), royal_center=False)
    draw_globe_lantern(31.5, chain_top_y=int(round(cable_y(31.5))), royal_center=True)
    draw_globe_lantern(48.0, chain_top_y=int(round(cable_y(48.0))), royal_center=False)

    # Strict passable overhead span check: bottom y=27..31 MUST be 100% CLEAR!
    for y in range(27, 32):
        for x in range(64):
            assert cv.get(x, y) == CLEAR, f"Overhead violation at ({x}, {y})"

    return cv


# =============================================================================
# 6. sp-ogv2-v3-over-copper-pipe-gantry-4w.png (64x32, 4x2 overhead, y=1..24 ONLY)
# =============================================================================
def gen_over_copper_pipe_gantry_4w() -> Canvas:
    cv = Canvas(64, 32)

    irn = P["prussian_iron"]
    brs = P["gilded_brass"]
    cop = P["burnished_copper"]
    vrd = P["verdigris_mint"]
    brz = P["antique_bronze"]
    pew = P["pewter_zinc"]
    lin = P["parchment_linen"]
    ivo = P["portland_ivory"]
    cri = P["crimson_enamel"]
    whi = P["white"]
    cwh = P["coolwhite"]

    # 1) Upper/North Patinated Verdigris-Mint Return Steam Pipe (x=0..63, y=6..9)
    #    3/4 top-down layout: north pipe sits behind/above the main front burnished-copper pipe!
    for x in range(64):
        # Lagged canvas insulation wraps at x=6..10, 20..24, 39..43, 53..57
        in_lag = (6 <= x <= 10) or (20 <= x <= 24) or (39 <= x <= 43) or (53 <= x <= 57)
        if in_lag:
            if x in (6, 10, 20, 24, 39, 43, 53, 57):
                # Antique-bronze insulation retaining strap
                cv.dot(x, 6, brz[8])
                cv.dot(x, 7, brz[10])
                cv.dot(x, 8, brz[6])
                cv.dot(x, 9, brz[2])
            else:
                cv.dot(x, 6, lin[7])
                cv.dot(x, 7, lin[11])
                cv.dot(x, 8, lin[8])
                cv.dot(x, 9, lin[3])
        else:
            # Patinated verdigris_mint oxidized copper cylinder with subtle copper mottling
            mottle = (x * 5) % 11 == 0
            cv.dot(x, 6, cop[5] if mottle else vrd[4])
            cv.dot(x, 7, vrd[10] if x % 4 != 0 else vrd[9])   # sunlit cylindrical top highlight!
            cv.dot(x, 8, cop[6] if mottle else vrd[6])
            cv.dot(x, 9, vrd[1])

    # 2) Lower/Front Gleaming Burnished-Copper Main Steam Pipe (x=0..63, y=10..14)
    for x in range(64):
        in_lag = (19 <= x <= 23) or (40 <= x <= 44)
        if in_lag:
            if x in (19, 23, 40, 44):
                cv.dot(x, 10, brs[7])
                cv.dot(x, 11, brs[11])
                cv.dot(x, 12, brs[8])
                cv.dot(x, 13, brs[5])
                cv.dot(x, 14, brs[1])
            else:
                cv.dot(x, 10, lin[8])
                cv.dot(x, 11, lin[12])
                cv.dot(x, 12, lin[9])
                cv.dot(x, 13, lin[6])
                cv.dot(x, 14, lin[2])
        else:
            cv.dot(x, 10, cop[4])
            cv.dot(x, 11, cop[10] if x % 5 != 0 else cop[11])  # gleaming copper specular highlight!
            cv.dot(x, 12, cop[7])
            cv.dot(x, 13, cop[4])
            cv.dot(x, 14, cop[0])                              # burnished_copper[0] bottom contour

    # 3) Flanged Gilded-Brass Corrugated Expansion Joints at x=12..16 and x=47..51 (spanning both pipes!)
    for jx0 in (12, 47):
        # Twin bolted brass flanges on upper & lower pipes + corrugated copper/brass bellows in middle
        for fx in (jx0, jx0 + 4):
            cv.vline(fx, 5, 9, brs[9])
            cv.dot(fx, 6, brs[12])
            cv.dot(fx, 9, brs[3])
            cv.vline(fx, 9, 15, brs[10])
            cv.dot(fx, 10, brs[13])
            cv.dot(fx, 12, pew[10])                            # flange bolt stud
            cv.dot(fx, 15, brs[2])
        # Ribbed expansion bellows between flanges (jx0+1 .. jx0+3)
        for bx in (jx0 + 1, jx0 + 2, jx0 + 3):
            rib = bx == jx0 + 2
            cv.dot(bx, 6, brs[10] if rib else cop[5])
            cv.dot(bx, 7, brs[12] if rib else cop[8])
            cv.dot(bx, 8, brs[7] if rib else cop[3])
            cv.dot(bx, 10, brs[11] if rib else cop[6])
            cv.dot(bx, 11, brs[13] if rib else cop[9])
            cv.dot(bx, 12, brs[9] if rib else cop[7])
            cv.dot(bx, 13, brs[6] if rib else cop[3])
            cv.dot(bx, 14, brs[2] if rib else cop[1])

    # 4) Open Prussian-Iron X-Braced Lattice Side Girder (x=0..63, y=15..22 + end knee-braces to y=24)
    #    IMPORTANT: Leave genuine CLEAR sky triangles inside each X-braced truss bay (y=17..20)!
    # Top girder chord (y=15..16)
    cv.hline(0, 63, 15, irn[6])
    cv.hline(0, 63, 16, irn[2])
    # Bottom girder chord (y=21..22)
    cv.hline(0, 63, 21, irn[5])
    cv.hline(0, 63, 22, irn[0])

    # 8 Lattice Truss Bays across x=0..63 (vertical stanchions at x=2, 10, 18, 26, 37, 45, 53, 61)
    posts = [2, 10, 18, 26, 37, 45, 53, 61]
    for i in range(len(posts) - 1):
        xa, xb = posts[i], posts[i + 1]
        # Crisp diagonal X-bracing bars across open CLEAR bay y=16..21!
        cv.line(xa + 1, 16, xb - 1, 21, irn[5])
        cv.line(xa + 1, 21, xb - 1, 16, irn[3])
        # Center cross-rivet where X diagonals intersect
        mx = (xa + xb) // 2
        cv.dot(mx, 18, irn[7])
        cv.dot(mx, 19, irn[1])

    # Vertical riveted stanchions & pipe-saddle straps
    for px in posts:
        cv.vline(px, 15, 22, irn[4])
        cv.vline(px + 1, 15, 22, irn[1])
        # Pipe cradle strap wrapping up around front pipe
        cv.vline(px, 10, 14, irn[3])
        cv.dot(px, 11, irn[7])
        # Gleaming pewter/brass gusset rivets on top & bottom chords
        cv.dot(px, 15, pew[10])
        cv.dot(px, 21, pew[9])

    # Left & Right Wall-Abutment Gusset Knee-Braces (x=0..4 and x=59..63, extending down strictly to y=24!)
    cv.rect(0, 6, 1, 24, irn[2])
    cv.vline(0, 6, 24, irn[0])
    cv.vline(1, 6, 23, irn[6])
    cv.line(1, 24, 5, 22, irn[4])
    cv.line(1, 23, 4, 22, irn[7])
    for wy in (7, 15, 23):
        cv.dot(1, wy, brs[11])

    cv.rect(62, 6, 63, 24, irn[2])
    cv.vline(63, 6, 24, irn[0])
    cv.vline(62, 6, 23, irn[5])
    cv.line(62, 24, 58, 22, irn[3])
    cv.line(62, 23, 59, 22, irn[5])
    for wy in (7, 15, 23):
        cv.dot(62, wy, brs[10])

    # 5) Central Manifold Tee, Round Brass Pressure Gauge, Crimson Valve & Steam Wisp (x=25..42, y=1..15)
    # Brass central manifold block spanning y=8..15 at x=29..35
    cv.rect(29, 9, 35, 14, brs[7])
    cv.vline(29, 9, 14, brs[11])
    cv.vline(35, 9, 14, brs[3])
    cv.hline(29, 35, 11, brs[10])

    # Crimson-enamel spoked shutoff valve handwheel on left of manifold (x=25..28, y=8..12)
    cv.hline(27, 29, 10, brs[9])                      # brass valve stem
    cv.vline(26, 8, 12, cri[7])
    cv.vline(25, 9, 11, cri[9])
    cv.dot(25, 9, cri[10])
    cv.dot(26, 12, cri[2])

    # Round Gilded-Brass & Porcelain Steam Pressure Gauge (x=29..35, y=3..9, zero text!)
    cv.hline(30, 34, 3, brs[11])
    cv.dot(31, 3, brs[13])
    cv.hline(30, 34, 9, brs[4])
    cv.vline(29, 4, 8, brs[10])
    cv.vline(35, 4, 8, brs[4])
    cv.rect(30, 4, 34, 8, ivo[11])                    # crisp porcelain dial face
    cv.hline(30, 34, 8, ivo[8])
    cv.dot(30, 5, irn[3])                             # left low-pressure scale tick
    cv.dot(33, 4, cri[7])                             # top-right red danger zone arc!
    cv.dot(34, 5, cri[8])
    cv.dot(32, 6, irn[0])                             # center pivot
    cv.dot(33, 5, cri[6])                             # crisp diagonal needle!
    cv.dot(31, 7, brs[9])

    # Brass relief whistle nozzle on right shoulder of manifold (x=36..37, y=5..9)
    cv.vline(36, 5, 9, brs[11])
    cv.vline(37, 6, 9, brs[6])
    cv.dot(36, 5, irn[0])                             # whistle vent bore

    # Crisp Curling White Pixel Steam Wisp at y=1..4 (x=36..42, 100% binary alpha=255!)
    steam_pixels = [
        (36, 4, cwh[4]), (37, 4, whi[5]), (38, 4, cwh[2]),
        (37, 3, whi[6]), (38, 3, whi[5]), (39, 3, cwh[3]),
        (38, 2, whi[6]), (39, 2, whi[6]), (40, 2, whi[4]), (41, 2, cwh[2]),
        (39, 1, whi[5]), (40, 1, whi[6]), (41, 1, cwh[4]), (42, 1, cwh[3]),
    ]
    for sx, sy, scol in steam_pixels:
        cv.dot(sx, sy, scol)

    # Verify CLEAR sky openings inside truss bays AND strict y=0, y=25..31 transparency!
    clear_truss = sum(
        1 for y in range(17, 21) for x in range(4, 60) if cv.get(x, y) == CLEAR
    )
    assert clear_truss >= 60, f"Expected >=60 CLEAR pixels in open lattice girder, got {clear_truss}"
    for x in range(64):
        assert cv.get(x, 0) == CLEAR, f"Expected y=0 CLEAR at x={x}"
    for y in range(25, 32):
        for x in range(64):
            assert cv.get(x, y) == CLEAR, f"Overhead violation at ({x}, {y})"

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs: list[tuple[str, object, str | None]] = [
        ("sp-ogv2-v3-tree-copper-beech.png", gen_tree_copper_beech, "tree-boulevard"),
        ("sp-ogv2-v3-tree-botanical-linden.png", gen_tree_botanical_linden, "tree-boulevard"),
        ("sp-ogv2-v3-foundry-flywheel-skid.png", gen_foundry_flywheel_skid, None),
        ("sp-ogv2-v3-quayside-cargo-hoist.png", gen_quayside_cargo_hoist, None),
        ("sp-ogv2-v3-over-jubilee-bunting-4w.png", gen_over_jubilee_bunting_4w, None),
        ("sp-ogv2-v3-over-copper-pipe-gantry-4w.png", gen_over_copper_pipe_gantry_4w, None),
    ]

    failed = False
    print(
        f"{'Sprite':<42} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6}  {'Status':<6}  {'SHA256'}"
    )
    print("-" * 155)
    for filename, fn, uclass in specs:
        cv = fn()  # type: ignore[operator]
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
        )
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<42} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6}  {status:<6}  {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
