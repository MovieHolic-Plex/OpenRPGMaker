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
    vel = P["burgundy_velvet"]
    rub = P["stained_ruby"]
    plm = P["plum_slate"]
    rus = P["autumn_russet"]
    cop = P["burnished_copper"]
    ros = P["rose_petal"]
    irn = P["prussian_iron"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    wal = P["walnut_burl"]
    grb = P["granite_blue"]
    ivo = P["portland_ivory"]
    soi = P["soil"]

    # 1) 2-step ground contact shadow (y=50..62)
    draw_contact_shadow(cv, cx=24.5, cy=56.4, rx=18.8, ry=5.8, ymin=50, ymax=62)

    # 2) Octagonal Victorian Prussian-Iron & Granite-Ashlar Pavement Tree-Guard Grate (x=10..37, y=50..60)
    curb_front = [
        (10, 54), (10, 57), (15, 60), (32, 60),
        (37, 57), (37, 54), (32, 51), (15, 51),
    ]
    cv.poly(curb_front, grb[2])
    cv.hline(15, 25, 59, grb[4])
    cv.line(10, 56, 15, 59, grb[4])

    curb_top = [
        (15, 50), (32, 50), (37, 53), (37, 56),
        (32, 59), (15, 59), (10, 56), (10, 53),
    ]
    cv.poly(curb_top, grb[7])
    cv.line(15, 50, 32, 50, ivo[9])
    cv.line(10, 53, 15, 50, ivo[9])
    cv.line(32, 59, 37, 56, grb[4])

    # Recessed octagonal Prussian-iron slotted grate (x=12..35, y=51..58)
    grate_oct = [
        (16, 51), (31, 51), (35, 53), (35, 56),
        (31, 58), (16, 58), (12, 56), (12, 53),
    ]
    cv.poly(grate_oct, irn[0])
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

    # Silver-steel octagonal outer bezel & copper corner rivets
    cv.line(16, 51, 31, 51, pew[9])
    cv.line(12, 53, 16, 51, slv[11])
    cv.line(16, 58, 31, 58, pew[5])
    cv.line(31, 58, 35, 56, pew[4])
    for rx, ry in [(16, 51), (31, 51), (13, 55), (34, 55), (16, 58), (31, 58)]:
        cv.dot(rx, ry, cop[10] if rx < 25 else cop[7])

    # Inner steel collar & short wrought-iron root-guard pickets (back half before trunk)
    for px in (19, 21, 26, 28):
        cv.vline(px, 49, 53, irn[2])
        cv.dot(px, 49, pew[9])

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

    # Front wrought-iron & silver-steel collar hoop & spear finials in front of trunk root flare
    cv.hline(19, 28, 55, pew[7])
    cv.dot(20, 55, slv[11])
    cv.dot(27, 55, pew[5])
    for px in (19, 22, 25, 28):
        cv.vline(px, 52, 55, irn[4] if px < 24 else irn[2])
        cv.dot(px, 51, slv[11] if px < 24 else pew[8])

    # 4) 9 Overlapping Multi-Lobed Crimson/Oxblood/Plum Copper Beech Boughs (ZERO yellow tips!)
    boughs = [
        BoughSpec(cx=11.2, cy=33.0, rx=9.4, ry=6.5, light=0.44, style="broadleaf"),
        BoughSpec(cx=36.8, cy=33.2, rx=9.2, ry=6.5, light=0.26, style="broadleaf"),
        BoughSpec(cx=24.0, cy=35.2, rx=9.0, ry=6.0, light=0.33, style="broadleaf"),
        BoughSpec(cx=35.5, cy=16.2, rx=9.8, ry=7.2, light=0.68, style="broadleaf"),
        BoughSpec(cx=36.5, cy=25.2, rx=9.5, ry=6.8, light=0.50, style="broadleaf"),
        BoughSpec(cx=12.4, cy=15.4, rx=9.8, ry=7.2, light=0.94, style="broadleaf"),
        BoughSpec(cx=11.4, cy=24.8, rx=9.6, ry=6.8, light=0.80, style="broadleaf"),
        BoughSpec(cx=24.0, cy=9.6, rx=9.8, ry=7.5, light=1.00, style="broadleaf"),
        BoughSpec(cx=23.2, cy=21.2, rx=9.4, ry=6.8, light=0.86, style="broadleaf"),
    ]

    primary = [
        oxb[0],   # 0: material contour (#1f0c11, zero black)
        vel[1],   # 1: deep plum-velvet under-canopy crevice
        oxb[4],   # 2: rich oxblood-plum shade
        cri[5],   # 3: deep crimson-beech mid
        cri[7],   # 4: luminous crimson leaf cluster
        rub[10],  # 5: sunlit ruby-garnet leaf tuft
        ros[9],   # 6: crisp rose-crimson top-left leaf cluster tips!
    ]
    accents = {
        1: plm[2],
        2: vel[4],
        3: oxb[7],
        4: cop[7],
        5: rus[10],
        6: cri[10],
    }
    branch_peeks = [
        [(19, 32, wal[6]), (20, 33, wal[4]), (18, 31, wal[7]), (19, 31, wal[3])],
        [(29, 32, wal[4]), (28, 33, wal[3]), (30, 31, wal[5]), (29, 31, wal[2])],
    ]
    tone_buf = render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 2, 45, 42), branch_windows=branch_peeks
    )

    # Extra crisp ruby/crimson/burnished-copper sunlit leaf-tip clusters on top-left crown (zero yellow!)
    sunlit_tips = [
        (19, 4, rub[12]), (20, 4, cri[10]), (20, 5, cop[9]),
        (23, 3, rub[12]), (24, 3, ros[9]), (22, 5, cri[9]),
        (8, 11, rub[11]), (9, 11, cri[10]), (9, 12, cop[9]),
        (12, 10, cri[10]), (13, 10, cop[10]),
        (6, 20, cri[9]), (7, 20, ros[8]), (7, 21, cop[8]),
        (16, 17, rub[11]), (17, 17, cri[9]),
    ]
    for sx, sy, scol in sunlit_tips:
        if 0 <= sx < 48 and 0 <= sy < 64 and tone_buf[sy][sx] >= 3:
            cv.dot(sx, sy, scol)

    # 5) Tiny Fallen Crimson/Oxblood/Russet Autumn Leaves on Grate & Contact Shadow
    fallen_leaves = [
        (8, 56, cri[9]), (9, 56, cop[8]),
        (14, 54, rub[10]), (15, 54, cri[7]),
        (17, 57, oxb[8]),
        (29, 53, cri[9]), (30, 53, rus[9]),
        (33, 56, cri[8]), (34, 56, oxb[7]),
        (21, 59, cop[9]), (22, 59, rub[10]),
        (38, 57, rus[9]), (39, 57, oxb[6]),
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
    emr = P["glazed_emerald"]
    alc = P["alchem_emerald"]
    vrd = P["verdigris_mint"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    irn = P["prussian_iron"]
    wal = P["walnut_burl"]
    lav = P["lavender_ashlar"]
    ivo = P["portland_ivory"]
    stn = P["stone"]
    soi = P["soil"]

    # 1) Ground contact shadow (y=50..62)
    draw_contact_shadow(cv, cx=24.5, cy=56.5, rx=18.4, ry=5.7, ymin=50, ymax=62)

    # 2) Circular 3/4 Cool Portland-Ivory & Lavender-Ashlar Curb Planter Bed (cx=24.0, cy=55.6)
    cv.ellipse(24.0, 56.8, 11.6, 4.4, stn[1])
    cv.ellipse(24.0, 56.2, 11.6, 4.3, lav[5])
    # Top stone coping ring
    cv.ellipse(24.0, 55.2, 11.5, 4.2, ivo[7])
    for x in range(13, 35):
        for y in range(51, 54):
            if cv.get(x, y) == ivo[7] and x < 26:
                cv.dot(x, y, ivo[10])
    # Masoned stone joint ticks along front curb
    for jx in (16, 21, 27, 32):
        cv.vline(jx, 58, 59, stn[2])

    # Inner dark loam & velvety moss turf cushion inside circular stone curb
    cv.ellipse(24.0, 55.3, 8.8, 2.9, soi[1])
    cv.ellipse(23.6, 55.2, 7.6, 2.3, mos[4])
    for mx, my, mc in [
        (17, 55, mos[6]), (18, 55, ivy[5]), (19, 56, mos[5]),
        (28, 55, mos[3]), (29, 56, soi[2]), (21, 54, vrd[6]),
    ]:
        cv.dot(mx, my, mc)

    # 3) Back Half of Victorian Wrought-Iron & Verdigris-Patina Tree-Guard Corset (y=44..54)
    cv.hline(19, 28, 45, irn[3])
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

    # 5) Front Half of Ornate Hourglass Wrought-Iron & Silver/Verdigris Tree-Guard Corset (y=44..56)
    corset_bars = [
        (18, 55, 19, 50, 18, 45, pew[8], pew[6]),
        (21, 56, 22, 50, 21, 46, irn[5], irn[4]),
        (24, 56, 24, 50, 24, 46, pew[9], pew[7]),
        (26, 56, 26, 50, 27, 46, irn[3], irn[2]),
        (29, 55, 28, 50, 29, 45, pew[5], pew[3]),
    ]
    for x_bot, y_bot, x_mid, y_mid, x_top, y_top, c_lo, c_up in corset_bars:
        cv.line(x_bot, y_bot, x_mid, y_mid, c_lo)
        cv.line(x_mid, y_mid, x_top, y_top, c_up)
        cv.dot(x_top, y_top - 1, slv[11] if x_top <= 24 else vrd[8])

    # Waistband & top-hoop wrought-iron / silver-steel rings
    cv.hline(19, 28, 50, pew[7])
    cv.dot(20, 50, slv[11])
    cv.dot(24, 50, slv[10])
    cv.hline(18, 29, 46, pew[8])
    cv.hline(19, 24, 46, slv[10])
    cv.hline(18, 29, 55, irn[4])

    # 6) 9 Overlapping Botanical Linden Boughs (cool botanical emerald/mint highlights, zero yellow!)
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
        emr[5],   # 3: lush botanical emerald mid-green
        emr[8],   # 4: vibrant botanical emerald leaf cluster
        alc[9],   # 5: sunlit alchemical emerald leaf tuft
        vrd[10],  # 6: cool mint-verdigris botanical crest!
    ]
    accents = {
        2: ivy[4],
        3: brg[6],
        4: ivy[8],
        5: emr[11],
        6: vrd[11],
    }
    branch_peeks = [
        [(19, 32, wal[6]), (20, 33, wal[4]), (18, 31, wal[7]), (19, 31, wal[3])],
        [(29, 32, wal[4]), (28, 33, wal[3]), (30, 31, wal[5]), (29, 31, wal[2])],
    ]
    tone_buf = render_clustered_canopy(
        cv, boughs, primary, accents, rng, bounds=(2, 2, 45, 42), branch_windows=branch_peeks
    )

    # 7) Cool Mint & Silver-Ivory Linden Blossom Bract Clusters on top-left crown (zero yellow!)
    blossom_clusters = [
        (21, 5), (12, 11), (17, 14), (8, 19), (25, 11), (15, 23), (22, 18), (30, 15),
    ]
    for bx, by in blossom_clusters:
        pts = [
            (bx, by, ivo[11]),
            (bx + 1, by, vrd[11]),
            (bx, by + 1, vrd[9]),
            (bx + 1, by + 1, alc[10]),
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
    slv = P["tarnished_silver"]
    cop = P["burnished_copper"]
    pew = P["pewter_zinc"]
    ivo = P["portland_ivory"]
    cri = P["crimson_enamel"]
    cw = P["coolwhite"]

    # 1) Ground Contact Shadow strictly under the timber sled runners (y=26..30)
    cv.ellipse(24.5, 28.5, 21.5, 2.3, P["pavement"][0])
    cv.ellipse(24.5, 28.6, 18.5, 1.6, P["asphalt"][0])

    # 2) Open-Frame Heavy Timber Transport Skid — Rear (North) Beam & 3 Cross-Bolsters (NOT a box!)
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
        mid_x = (bx0 + bx1) // 2
        cv.dot(mid_x, 21, pew[10])
        cv.dot(mid_x + 1, 21, irn[2])

    # Far-side Cast-Iron Bearing Pillow-Block behind flywheel axle (x=17..21, y=15..21)
    cv.poly([(17, 21), (18, 15), (20, 15), (21, 21)], irn[2])
    cv.vline(18, 15, 20, irn[4])

    # 3) Giant Upright Spoked Precision Flywheel (cx=18, cy=14, r=12 -> x=6..31, y=2..26)
    cx, cy = 18.0, 14.0

    # 3a) Far-side 3/4 rim thickness (+1.6px right, +0.4px down) for genuine 3/4 wheel depth
    for y in range(2, 26):
        for x in range(6, 33):
            d_back = math.hypot(x - (cx + 1.7), y - (cy + 0.4))
            if 9.9 <= d_back <= 12.1:
                c_b = irn[3] if (x + y) % 2 == 0 else irn[1]
                if y >= 22 or x >= 29:
                    c_b = irn[0]
                cv.dot(x, y, c_b)

    # 3b) 6 Tapered Radial Spokes at 30, 90, 150, 210, 270, 330 deg
    spoke_angles = [math.radians(a) for a in (30, 90, 150, 210, 270, 330)]
    for ang in spoke_angles:
        ux, uy = math.cos(ang), math.sin(ang)
        px_n, py_n = -uy, ux
        for step in range(30, 103):
            rr = step * 0.1
            sx = cx + ux * rr
            sy = cy + uy * rr
            ix, iy = int(round(sx)), int(round(sy))
            lit = (-0.6 * ux - 0.8 * uy) > -0.1
            cv.dot(ix, iy, irn[7] if lit else irn[5])
            sx2 = int(round(sx + px_n * 0.75))
            sy2 = int(round(sy + py_n * 0.75))
            if (sx2, sy2) != (ix, iy):
                cv.dot(sx2, sy2, irn[2] if sy2 >= iy else irn[6])
            # Copper/silver spoke-root collar near hub (r=3.6..4.8)
            if 3.6 <= rr <= 4.6:
                cv.dot(ix, iy, cop[9] if lit else cop[5])

    # 3c) Front Precision Rim (machined silver-steel outer flywheel balance rim!)
    for y in range(1, 27):
        for x in range(5, 32):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            illum = (-0.65 * dx - 0.75 * dy) / max(1.0, d)
            if 11.45 <= d <= 12.25:
                cv.dot(x, y, irn[2] if illum > 0.35 else irn[0])
            elif 10.45 <= d < 11.45:
                # Polished machined silver-steel outer flywheel balance rim!
                if illum > 0.55:
                    cv.dot(x, y, slv[13])
                elif illum > 0.15:
                    cv.dot(x, y, slv[11])
                elif illum > -0.25:
                    cv.dot(x, y, pew[8])
                else:
                    cv.dot(x, y, pew[5])
            elif 9.55 <= d < 10.45:
                cv.dot(x, y, irn[7] if illum > 0.2 else (irn[4] if illum > -0.25 else irn[2]))
            elif 9.00 <= d < 9.55:
                cv.dot(x, y, irn[1] if illum > 0.1 else irn[0])

    # Specular coolwhite glint on top-left flywheel steel rim + 6 copper/pewter rim bolts
    cv.dot(11, 5, cw[5])
    cv.dot(12, 4, cw[5])
    for a_deg in (0, 60, 120, 180, 240, 300):
        ar = math.radians(a_deg)
        bx = int(round(cx + math.cos(ar) * 10.1))
        by = int(round(cy + math.sin(ar) * 10.1))
        cv.dot(bx, by, cop[10] if by < cy else cop[6])

    # 3d) Central Machined Steel & Copper Hub (r<=3.5) + Protruding 3/4 Steel Crankshaft Journal
    for y in range(int(cy) - 4, int(cy) + 5):
        for x in range(int(cx) - 4, int(cx) + 5):
            d = math.hypot(x - cx, y - cy)
            if d <= 3.5:
                if d >= 2.7:
                    cv.dot(x, y, irn[1])
                elif x + y < cx + cy:
                    cv.dot(x, y, slv[12])
                else:
                    cv.dot(x, y, pew[7])
    cv.rect(17, 13, 19, 15, cop[8])
    cv.dot(17, 13, cop[11])
    cv.dot(18, 14, irn[1])

    # Near-side Cast-Iron A-Frame Bearing Pedestal (x=15..21, y=15..25) bolted to front skid beam
    cv.poly([(15, 25), (17, 15), (19, 15), (21, 25)], irn[3])
    cv.line(15, 25, 17, 15, irn[6])
    cv.line(21, 25, 19, 15, irn[0])
    cv.vline(18, 17, 24, irn[1])
    cv.dot(18, 12, cop[10])                   # tiny copper sight-feed lubricator atop bearing!
    cv.hline(14, 22, 25, irn[5])
    cv.dot(15, 25, pew[10])
    cv.dot(21, 25, pew[8])

    # 4) Right Side: Burnished-Copper Steam Governor Cylinder, Steel Flyballs & Gauge (x=28..44, y=6..25)
    cv.hline(21, 33, 18, cop[9])
    cv.hline(21, 33, 19, cop[5])
    cv.hline(21, 33, 20, cop[1])
    cv.vline(27, 17, 20, pew[10])             # steel union flange ring
    cv.vline(28, 17, 20, irn[3])

    # Sculpted vertical burnished_copper steam governor cylinder (x=32..39, y=13..24)
    for y in range(14, 25):
        cv.dot(32, y, cop[1])
        cv.dot(33, y, cop[7])
        cv.dot(34, y, cop[10])
        cv.dot(35, y, cop[8])
        cv.dot(36, y, cop[6])
        cv.dot(37, y, cop[4])
        cv.dot(38, y, cop[2])
        cv.dot(39, y, cop[0])
    cv.ellipse(35.5, 13.5, 3.6, 1.5, cop[7])
    cv.hline(33, 36, 12, cop[10])
    # Riveted silver-steel cylinder straps (y=15, y=20, y=24)
    for sy in (15, 20, 24):
        cv.hline(32, 39, sy, pew[8])
        cv.dot(33, sy, slv[12])
        cv.dot(34, sy, cw[5])
        cv.dot(38, sy, pew[4])

    # Spinning Watt Centrifugal Flyball Governor atop cylinder (x=31..40, y=6..12)
    cv.vline(35, 6, 12, pew[9])
    cv.vline(36, 7, 12, irn[3])
    cv.dot(35, 6, cw[5])
    # Left & right steel pantograph linkage arms
    cv.line(35, 7, 32, 10, slv[10])
    cv.line(36, 7, 39, 10, pew[7])
    cv.line(32, 10, 35, 11, pew[6])
    cv.line(39, 10, 36, 11, pew[5])
    # Twin gleaming copper/steel flyball spheres at (31..32, 9..10) and (39..40, 9..10)
    cv.rect(31, 9, 32, 10, cop[9])
    cv.dot(31, 9, cop[11])
    cv.rect(39, 9, 40, 10, cop[8])
    cv.dot(39, 9, cop[10])

    # Crisp Round Silver-Steel & Ivory Steam Pressure Gauge (x=39..44, y=13..18, zero text!)
    cv.hline(40, 43, 13, slv[11])
    cv.hline(40, 43, 18, irn[3])
    cv.vline(39, 14, 17, pew[9])
    cv.vline(44, 14, 17, pew[5])
    cv.rect(40, 14, 43, 17, ivo[11])          # porcelain dial face
    cv.dot(43, 14, cri[7])                    # red high-pressure arc pip
    cv.dot(41, 16, irn[1])                    # needle pivot
    cv.dot(42, 15, cri[6])                    # diagonal pressure needle!

    # 5) Near (South) Heavy Chamfered Timber Runner Beam + Iron Tie-Bolts & Wheel Chocks (x=2..45, y=24..29)
    cv.poly([(10, 25), (13, 23), (13, 25)], tek[8])
    cv.line(10, 25, 13, 23, tek[10])
    cv.poly([(22, 23), (25, 25), (22, 25)], tek[6])

    cv.hline(4, 43, 25, tek[10])
    cv.hline(28, 43, 25, tek[9])
    cv.hline(3, 44, 26, tek[7])
    for x in range(3, 45):
        grain = tek[6] if (x * 3) % 7 in (0, 1, 2) else (tek[5] if x < 26 else wal[5])
        cv.dot(x, 27, grain)
        cv.dot(x, 28, wal[3] if (x % 5 == 0) else wal[4])
    cv.hline(5, 42, 29, wal[0])
    cv.line(2, 26, 5, 29, wal[0])
    cv.line(45, 26, 42, 29, wal[0])
    cv.dot(3, 26, tek[9])
    cv.dot(4, 27, tek[7])
    cv.dot(44, 26, wal[4])

    for tx in (7, 15, 25, 34, 41):
        cv.vline(tx, 25, 28, irn[2])
        cv.vline(tx + 1, 25, 28, irn[0])
        cv.dot(tx, 25, irn[6])
        cv.dot(tx, 27, pew[10])

    cv.dot(1, 27, irn[6])
    cv.dot(2, 26, irn[7])
    cv.dot(2, 28, irn[1])
    cv.dot(45, 27, irn[5])
    cv.dot(46, 27, irn[2])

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
    slv = P["tarnished_silver"]
    cop = P["burnished_copper"]
    pew = P["pewter_zinc"]
    nav = P["royal_navy_cloth"]
    tek = P["teak_varnish"]
    wal = P["walnut_burl"]
    lth = P["oiled_leather"]
    grb = P["granite_blue"]
    cri = P["crimson_enamel"]
    cw = P["coolwhite"]

    # 1) Ground Shadows: Right crane pedestal shadow + Left detached floating-bale drop shadow!
    cv.ellipse(22.5, 28.2, 7.5, 2.5, P["pavement"][0])
    cv.ellipse(22.5, 28.4, 5.8, 1.7, P["asphalt"][0])

    cv.ellipse(8.0, 29.0, 5.6, 1.5, P["pavement"][0])
    cv.ellipse(8.0, 29.0, 3.8, 0.9, P["asphalt"][0])

    # 2) Bolted Circular Prussian-Iron & Blue-Granite Pedestal (cx=22.0, cy=26.5, x=15..29, y=22..29)
    cv.ellipse(22.0, 27.2, 6.8, 2.3, grb[2])          # granite plinth curb
    cv.ellipse(22.0, 26.5, 6.6, 2.2, grb[7])          # granite plinth top
    cv.ellipse(22.0, 26.2, 5.6, 1.9, irn[1])          # cast-iron base flange contour
    cv.ellipse(22.0, 25.8, 5.3, 1.7, irn[4])          # cast-iron circular flange top
    cv.hline(18, 22, 25, irn[7])                      # top-left sunlit iron highlight
    # 6 bright steel/copper anchor bolts around circular flange
    for bx, by, bc in [
        (17, 26, slv[11]), (19, 27, slv[12]), (22, 27, pew[10]),
        (25, 27, pew[8]), (26, 25, pew[9]), (19, 25, cop[10]),
    ]:
        cv.dot(bx, by, bc)

    # Tapered Cylindrical Rotating Davit Column (x=19..24, y=13..25) + Machined Steel Slewing Gear Ring
    for y in range(13, 26):
        cv.dot(19, y, irn[1])
        cv.dot(20, y, irn[7])
        cv.dot(21, y, irn[8] if y < 20 else irn[6])
        cv.dot(22, y, irn[4])
        cv.dot(23, y, irn[2])
        cv.dot(24, y, irn[0])

    # Toothed machined steel & copper slewing gear collar at y=22..23
    cv.hline(18, 25, 22, pew[9])
    cv.hline(18, 25, 23, irn[3])
    for gx in (18, 20, 22, 24):
        cv.dot(gx, 22, slv[12] if gx <= 22 else pew[7])

    # 3) Geared Forged-Steel Winch Drum & Hand Crank on Right Side of Column (x=22..30, y=13..21)
    cv.rect(22, 15, 26, 19, pew[5])
    for wx in (23, 24, 25):
        cv.vline(wx, 15, 19, pew[9] if wx % 2 == 1 else irn[3])
    cv.hline(22, 26, 15, pew[10])

    # Large toothed machined steel spur gear wheel (cx=26, cy=17, r=3.3)
    for y in range(13, 22):
        for x in range(23, 30):
            d = math.hypot(x - 26.0, y - 17.0)
            if 2.3 <= d <= 3.5:
                tooth = (x + y) % 2 == 0
                if x + y < 43:
                    cv.dot(x, y, slv[12] if tooth else pew[9])
                else:
                    cv.dot(x, y, pew[7] if tooth else irn[3])
            elif d < 1.5:
                cv.dot(x, y, irn[2])
    cv.dot(26, 17, cop[10])
    # Forged iron winch crank arm & walnut_burl handle grip (x=27..30, y=17..20)
    cv.line(26, 17, 28, 20, irn[5])
    cv.hline(28, 30, 20, wal[7])
    cv.dot(30, 20, slv[11])

    # Diagonal hoist cable running from winch drum up into jib spine
    cv.line(23, 14, 15, 5, pew[8])

    # 4) Curved Riveted Burnished-Copper-Trimmed Jib Arm Arching Up-Left (x=6..24, y=1..14)
    jib_pts: list[tuple[float, float]] = []
    for i in range(36):
        t = i / 35.0
        u = 1.0 - t
        bx = u**3 * 22.0 + 3 * u**2 * t * 22.2 + 3 * u * t**2 * 13.0 + t**3 * 8.0
        by = u**3 * 14.0 + 3 * u**2 * t * 1.6 + 3 * u * t**2 * 1.0 + t**3 * 4.5
        jib_pts.append((bx, by))

    for bx, by in jib_pts:
        ix, iy = int(round(bx)), int(round(by))
        cv.dot(ix, iy + 1, irn[6] if ix < 18 else irn[4])
        cv.dot(ix, iy + 2, irn[2])
        cv.dot(ix + 1, iy + 2, irn[0])
        cv.dot(ix, iy, cop[9] if iy <= 5 else cop[7])
        if iy <= 4:
            cv.dot(ix, max(1, iy - 1), cop[3])

    cv.line(19, 13, 13, 5, irn[5])
    cv.line(20, 14, 14, 6, irn[1])
    # Silver-steel rivets spaced cleanly along the curved copper/iron jib boom
    for rx, ry in [(21, 11), (20, 8), (19, 5), (16, 3), (13, 3), (10, 4)]:
        cv.dot(rx, ry, cw[4])

    # Pulley head housing & machined steel sheave wheel at (6..10, 3..6)
    cv.rect(7, 3, 9, 6, irn[2])
    cv.rect(7, 4, 9, 5, pew[9])
    cv.dot(7, 4, cw[5])
    cv.dot(6, 4, irn[6])
    cv.dot(8, 6, pew[6])

    # 5) Iron Chain, Steel Swivel Hook & Suspended Royal-Navy Tea/Spice Bale (x=2..14, y=6..25)
    for cy_link in range(7, 12):
        if cy_link % 2 == 1:
            cv.dot(8, cy_link, pew[10])
            cv.dot(9, cy_link, irn[2])
        else:
            cv.dot(8, cy_link, irn[5])

    # Forged steel & copper swivel shackle & cargo hook (x=7..9, y=12..14)
    cv.hline(7, 9, 12, cop[9])
    cv.dot(8, 13, slv[12])
    cv.dot(7, 13, pew[8])
    cv.dot(7, 14, slv[11])
    cv.dot(8, 14, pew[5])

    # Taut oiled_leather / hemp sling ropes spreading from hook (8,14) to bale corners (4,17) & (12,17)
    cv.line(7, 14, 4, 17, lth[10])
    cv.line(9, 14, 12, 17, lth[8])

    # Bound 3/4 Royal-Navy-Cloth & Teak-Varnish Tea/Spice Bale (x=2..14, y=16..25)
    cv.poly([(4, 16), (12, 16), (14, 18), (2, 18)], nav[7])
    cv.hline(4, 10, 17, nav[9])
    cv.hline(5, 8, 16, nav[10])
    cv.hline(3, 13, 18, nav[6])

    for y in range(18, 26):
        xl = 2 if 19 <= y <= 24 else 3
        xr = 14 if 19 <= y <= 24 else 13
        for x in range(xl, xr + 1):
            if y == 25 or x == xr:
                cv.dot(x, y, nav[0])
            elif x == xl:
                cv.dot(x, y, nav[2])
            elif x <= 6:
                cv.dot(x, y, nav[8] if y <= 21 else nav[6])
            elif x <= 10:
                cv.dot(x, y, nav[6] if y <= 21 else nav[4])
            else:
                cv.dot(x, y, nav[3] if x < 13 else nav[1])

    cv.hline(3, 13, 18, tek[8])
    cv.dot(4, 18, tek[10])
    cv.hline(3, 13, 24, tek[5])
    cv.hline(3, 8, 24, tek[7])
    # Vertical strapped oiled_leather & silver-buckled bands at x=5 and x=11 across top & front!
    for sx in (5, 11):
        cv.vline(sx, 16, 25, lth[9] if sx == 5 else lth[6])
        cv.dot(sx, 17, lth[11] if sx == 5 else lth[8])
        cv.dot(sx, 21, slv[12] if sx == 5 else pew[9])    # gleaming steel strap buckle!
        cv.dot(sx, 25, wal[0])
    cv.line(6, 19, 10, 23, tek[9])
    cv.line(10, 19, 6, 23, tek[8])
    cv.dot(8, 21, cri[8])                                 # crimson wax customs seal!

    for x in range(2, 15):
        assert cv.get(x, 26) == CLEAR and cv.get(x, 27) == CLEAR

    return cv


# =============================================================================
# 5. sp-ogv2-v3-over-jubilee-bunting-4w.png (64x32, 4x2 overhead, y=2..26 ONLY)
# =============================================================================
def gen_over_jubilee_bunting_4w() -> Canvas:
    cv = Canvas(64, 32)

    irn = P["prussian_iron"]
    stl = P["steel"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    cop = P["burnished_copper"]
    brz = P["antique_bronze"]  # ONLY indices 0..4 (dark bronze, 0% yellow!)
    cri = P["crimson_enamel"]
    cob = P["cobalt_enamel"]
    brg = P["british_racing_green"]
    vio = P["voltaic_violet"]
    cyn = P["aether_cyan"]
    sap = P["stained_sapphire"]
    cw = P["coolwhite"]
    whi = P["white"]
    # 12-step coolwhite/silver pennant cloth ramp (0% yellow!)
    cwh_cloth = [
        pew[1], pew[2], pew[4], cw[0], cw[1], cw[2],
        cw[3], cw[3], cw[4], cw[4], cw[5], whi[6],
    ]

    def draw_wall_bracket(left_side: bool) -> None:
        """Ornate Victorian wrought-iron & steel wall scroll bracket at x=0..3 or x=60..63 (y=2..17)."""
        wx0 = 0 if left_side else 62
        wx1 = 1 if left_side else 63
        cv.rect(wx0, 2, wx1, 17, irn[3] if left_side else irn[2])
        cv.vline(wx0 if left_side else wx1, 2, 17, irn[0])
        cv.vline(wx1 if left_side else wx0, 3, 16, irn[6] if left_side else irn[5])
        for by in (3, 9, 16):
            cv.dot(wx1 if left_side else wx0, by, stl[5])

        if left_side:
            cv.hline(1, 4, 4, stl[5])
            cv.hline(1, 4, 5, irn[2])
            cv.dot(4, 3, cw[5])                       # silver-steel finial knob at bracket tip
            cv.line(1, 14, 3, 6, irn[5])
            cv.line(1, 15, 3, 7, irn[1])
            cv.dot(3, 10, irn[6])
            cv.dot(2, 10, stl[5])
            cv.dot(2, 11, irn[2])
        else:
            cv.hline(59, 62, 4, stl[4])
            cv.hline(59, 62, 5, irn[1])
            cv.dot(59, 3, stl[6])
            cv.line(62, 14, 60, 6, irn[4])
            cv.line(62, 15, 60, 7, irn[0])
            cv.dot(60, 10, irn[5])
            cv.dot(61, 10, stl[4])
            cv.dot(61, 11, irn[1])

    draw_wall_bracket(left_side=True)
    draw_wall_bracket(left_side=False)

    def cable_y(x: float) -> float:
        u = (x - 31.5) / 28.5
        return 10.6 - 5.6 * (u * u)

    # Secondary upper decorative wrought-iron & steel festoon chains near left/right brackets
    for x in range(4, 15):
        u = (x - 9.5) / 5.5
        fy = int(round(6.8 - 1.8 * u * u))
        cv.dot(x, fy, pew[7] if x % 2 == 0 else irn[4])
    for x in range(49, 60):
        u = (x - 54.5) / 5.5
        fy = int(round(6.8 - 1.8 * u * u))
        cv.dot(x, fy, pew[6] if x % 2 == 0 else irn[3])

    # 8 Festive Pennants: crimson_enamel, coolwhite, cobalt_enamel, british_racing_green, voltaic_violet (NO yellow!)
    pennant_specs = [
        (5, 9, cri, cw[5]),           # 1: Crimson enamel + coolwhite pip
        (10, 13, cwh_cloth, cob[7]),  # 2: Coolwhite + cobalt pip
        (18, 22, cob, cw[5]),         # 3: Cobalt enamel + coolwhite pip
        (24, 28, vio, cw[5]),         # 4: Voltaic violet + coolwhite pip
        (35, 39, brg, cw[5]),         # 5: British racing green + coolwhite pip
        (41, 45, cri, cw[5]),         # 6: Crimson enamel + coolwhite pip
        (51, 54, cwh_cloth, cri[7]),  # 7: Coolwhite + crimson pip
        (55, 59, cob, vio[10]),       # 8: Cobalt enamel + violet pip
    ]
    for idx, (px0, px1, ramp, pip_col) in enumerate(pennant_specs):
        pw = px1 - px0 + 1
        top_y = int(round(cable_y(0.5 * (px0 + px1)))) + 1
        tip_x = (px0 + px1) // 2 + (1 if idx % 2 == 0 else 0)
        height = 7 if pw >= 5 else 6
        for dy in range(height):
            t = dy / max(1.0, height - 1.0)
            xl = int(round(px0 * (1.0 - t) + tip_x * t))
            xr = int(round(px1 * (1.0 - t) + tip_x * t))
            yy = top_y + dy
            for xx in range(xl, xr + 1):
                if dy == height - 1:
                    col = ramp[1]
                elif xx == xr and xr > xl:
                    col = ramp[2]
                elif xx == xl:
                    col = ramp[10] if dy <= 3 else ramp[8]
                elif xx == xl + 1 and dy <= 4:
                    col = ramp[11]
                else:
                    col = ramp[7] if dy <= 3 else ramp[5]
                cv.dot(xx, yy, col)
        mid_px = (px0 + px1) // 2
        cv.dot(mid_px, top_y + 1, pip_col)
        cv.dot(mid_px, top_y + 2, pip_col)
        # Coolwhite / silver header tape binding pennant onto cable
        cv.hline(px0, px1, top_y, cw[4] if ramp is not cwh_cloth else pew[8])

    # Main Braided Wrought-Iron & Steel Catenary Cable across x=3..60
    for x in range(3, 61):
        cy_i = int(round(cable_y(x)))
        cv.dot(x, cy_i, stl[5] if x % 2 == 0 else irn[5])
        cv.dot(x, cy_i + 1, irn[1])

    # 3 Hanging Blown-Glass Cool Aether-Arc Globe Lamps (`aether_cyan` + `coolwhite` cores, dark bronze caps)!
    def draw_globe_lantern(cx_f: float, chain_top_y: int, royal_center: bool = False) -> None:
        lx = int(round(cx_f))
        cv.dot(lx, chain_top_y, stl[5])
        cv.dot(lx, chain_top_y + 1, brz[3])
        cap_y = chain_top_y + 2

        if royal_center:
            # Larger central Royal Aether-Arc Globe Lantern (x=28..35, y=13..26)
            # Dark bronze (`brz[1..4]`, 0% yellow!) & burnished-copper pagoda crown cap (y=13..15)
            cv.hline(30, 33, cap_y, brz[4])
            cv.hline(29, 34, cap_y + 1, cop[6])
            cv.dot(30, cap_y + 1, cop[9])
            cv.hline(28, 35, cap_y + 2, brz[3])
            cv.dot(29, cap_y + 2, slv[11])
            cv.dot(35, cap_y + 2, brz[1])

            # Plump blown-glass Aether-cyan & coolwhite arc globe (x=28..35, y=16..23)
            g_top = cap_y + 3
            for gy in range(g_top, g_top + 8):
                wide = 1 if (g_top + 1 <= gy <= g_top + 5) else 0
                gx0, gx1 = 29 - wide, 34 + wide
                for gx in range(gx0, gx1 + 1):
                    d = math.hypot(gx - 31.2, gy - (g_top + 3.2))
                    if gx == gx0 or gx == gx1:
                        cv.dot(gx, gy, sap[4] if gx == gx1 else cyn[6])
                    elif d <= 1.5:
                        cv.dot(gx, gy, whi[6])        # incandescent coolwhite/white Aether-arc core!
                    elif d <= 2.7:
                        cv.dot(gx, gy, cyn[11])
                    elif d <= 3.8:
                        cv.dot(gx, gy, cyn[9])
                    else:
                        cv.dot(gx, gy, cyn[7])
            # Specular blown-glass glint & delicate iron meridian rib
            cv.dot(29, g_top + 1, cw[5])
            cv.vline(35, g_top + 2, g_top + 5, irn[2])
            # Dark bronze & copper bottom cup & acorn drop finial ending cleanly at y=26!
            cv.hline(29, 34, g_top + 8, brz[3])
            cv.dot(30, g_top + 8, cop[8])
            cv.hline(30, 33, g_top + 9, brz[2])
            cv.hline(31, 32, g_top + 10, brz[4])
        else:
            # Side Blown-Glass Aether-Arc Globe Lantern (cx=15 or 48, y=10..22)
            cv.hline(lx - 1, lx + 1, cap_y, brz[4])
            cv.hline(lx - 2, lx + 2, cap_y + 1, cop[6])
            cv.dot(lx - 1, cap_y + 1, cop[9])
            cv.hline(lx - 3, lx + 3, cap_y + 2, brz[3])
            cv.dot(lx - 2, cap_y + 2, slv[10])

            g_top = cap_y + 3
            for gy in range(g_top, g_top + 7):
                wide = 1 if (g_top + 1 <= gy <= g_top + 4) else 0
                gx0, gx1 = lx - 2 - wide, lx + 2 + wide
                for gx in range(gx0, gx1 + 1):
                    d = math.hypot(gx - (lx - 0.3), gy - (g_top + 2.7))
                    if gx == gx0 or gx == gx1:
                        cv.dot(gx, gy, sap[4] if gx == gx1 else cyn[6])
                    elif d <= 1.3:
                        cv.dot(gx, gy, whi[6])
                    elif d <= 2.3:
                        cv.dot(gx, gy, cyn[11])
                    else:
                        cv.dot(gx, gy, cyn[8] if gx <= lx else cyn[6])
            cv.dot(lx - 2, g_top + 1, cw[5])
            cv.hline(lx - 2, lx + 2, g_top + 7, brz[3])
            cv.dot(lx - 1, g_top + 7, cop[8])
            cv.dot(lx, g_top + 8, brz[4])

    draw_globe_lantern(15.0, chain_top_y=int(round(cable_y(15.0))), royal_center=False)
    draw_globe_lantern(31.5, chain_top_y=int(round(cable_y(31.5))), royal_center=True)
    draw_globe_lantern(48.0, chain_top_y=int(round(cable_y(48.0))), royal_center=False)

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
    stl = P["steel"]
    slv = P["tarnished_silver"]
    pew = P["pewter_zinc"]
    cop = P["burnished_copper"]
    ter = P["terracotta_ornament"]
    aka = P["aka"]             # indices 0..6 = deep reddish oxide/copper (0% yellow!)
    vrd = P["verdigris_mint"]
    ivo = P["portland_ivory"]
    cri = P["crimson_enamel"]
    whi = P["white"]
    cwh = P["coolwhite"]

    # 1) Upper/North Patinated Verdigris-Mint Return Steam Pipe (x=0..63, y=6..9)
    for x in range(64):
        # Cool grey-ivory asbestos canvas insulation wraps at x=6..10, 20..24, 39..43, 53..57
        in_lag = (6 <= x <= 10) or (20 <= x <= 24) or (39 <= x <= 43) or (53 <= x <= 57)
        if in_lag:
            if x in (6, 10, 20, 24, 39, 43, 53, 57):
                # Dark wrought-iron & steel insulation retaining strap
                cv.dot(x, 6, irn[5])
                cv.dot(x, 7, stl[5])
                cv.dot(x, 8, irn[3])
                cv.dot(x, 9, irn[1])
            else:
                cv.dot(x, 6, ivo[7])
                cv.dot(x, 7, ivo[10])
                cv.dot(x, 8, ivo[8])
                cv.dot(x, 9, ivo[4])
        else:
            mottle = (x * 5) % 11 == 0
            cv.dot(x, 6, ter[5] if mottle else vrd[4])
            cv.dot(x, 7, vrd[10] if x % 4 != 0 else vrd[9])
            cv.dot(x, 8, ter[6] if mottle else vrd[6])
            cv.dot(x, 9, vrd[1])

    # 2) Lower/Front Deep Reddish Terracotta-Copper Main Steam Pipe (x=0..63, y=10..14)
    for x in range(64):
        in_lag = (19 <= x <= 23) or (40 <= x <= 44)
        if in_lag:
            if x in (19, 23, 40, 44):
                cv.dot(x, 10, pew[7])
                cv.dot(x, 11, slv[11])
                cv.dot(x, 12, pew[8])
                cv.dot(x, 13, irn[4])
                cv.dot(x, 14, irn[1])
            else:
                cv.dot(x, 10, ivo[8])
                cv.dot(x, 11, ivo[11])
                cv.dot(x, 12, ivo[9])
                cv.dot(x, 13, ivo[6])
                cv.dot(x, 14, ivo[3])
        else:
            cv.dot(x, 10, aka[3])
            cv.dot(x, 11, ter[10] if x % 5 != 0 else cop[10])  # reddish-copper highlight!
            cv.dot(x, 12, aka[5])
            cv.dot(x, 13, ter[4])
            cv.dot(x, 14, ter[0])

    # 3) Flanged Silver-Steel & Copper Corrugated Expansion Joints at x=12..16 and x=47..51
    for jx0 in (12, 47):
        for fx in (jx0, jx0 + 4):
            cv.vline(fx, 5, 9, pew[8])
            cv.dot(fx, 6, slv[12])
            cv.dot(fx, 9, irn[2])
            cv.vline(fx, 9, 15, pew[9])
            cv.dot(fx, 10, cwh[5])
            cv.dot(fx, 12, slv[12])
            cv.dot(fx, 15, irn[1])
        # Ribbed reddish-copper & silver-steel expansion bellows between flanges
        for bx in (jx0 + 1, jx0 + 2, jx0 + 3):
            rib = bx == jx0 + 2
            cv.dot(bx, 6, pew[9] if rib else vrd[5])
            cv.dot(bx, 7, slv[12] if rib else vrd[8])
            cv.dot(bx, 8, pew[6] if rib else vrd[3])
            cv.dot(bx, 10, pew[9] if rib else ter[6])
            cv.dot(bx, 11, slv[12] if rib else ter[9])
            cv.dot(bx, 12, pew[8] if rib else aka[5])
            cv.dot(bx, 13, pew[5] if rib else ter[3])
            cv.dot(bx, 14, irn[1] if rib else ter[1])

    # 4) Open Prussian-Iron & Steel X-Braced Lattice Side Girder (x=0..63, y=15..22 + knee-braces to y=24)
    cv.hline(0, 63, 15, stl[4])
    cv.hline(0, 63, 16, irn[2])
    cv.hline(0, 63, 21, irn[5])
    cv.hline(0, 63, 22, irn[0])

    posts = [2, 10, 18, 26, 37, 45, 53, 61]
    for i in range(len(posts) - 1):
        xa, xb = posts[i], posts[i + 1]
        cv.line(xa + 1, 16, xb - 1, 21, stl[3])
        cv.line(xa + 1, 21, xb - 1, 16, irn[3])
        mx = (xa + xb) // 2
        cv.dot(mx, 18, stl[5])
        cv.dot(mx, 19, irn[1])

    for px in posts:
        cv.vline(px, 15, 22, irn[4])
        cv.vline(px + 1, 15, 22, irn[1])
        cv.vline(px, 10, 14, irn[3])
        cv.dot(px, 11, stl[5])
        cv.dot(px, 15, pew[10])
        cv.dot(px, 21, pew[9])

    # Left & Right Wall-Abutment Gusset Knee-Braces (x=0..4 and x=59..63, extending down strictly to y=24!)
    cv.rect(0, 6, 1, 24, irn[2])
    cv.vline(0, 6, 24, irn[0])
    cv.vline(1, 6, 23, irn[6])
    cv.line(1, 24, 5, 22, irn[4])
    cv.line(1, 23, 4, 22, stl[4])
    for wy in (7, 15, 23):
        cv.dot(1, wy, slv[11])

    cv.rect(62, 6, 63, 24, irn[2])
    cv.vline(63, 6, 24, irn[0])
    cv.vline(62, 6, 23, irn[5])
    cv.line(62, 24, 58, 22, irn[3])
    cv.line(62, 23, 59, 22, stl[3])
    for wy in (7, 15, 23):
        cv.dot(62, wy, slv[10])

    # 5) Central Silver-Steel Manifold Tee, White Pressure Gauge, Crimson Valve & Steam Wisp (x=25..42, y=1..15)
    cv.rect(29, 9, 35, 14, pew[7])
    cv.vline(29, 9, 14, slv[11])
    cv.vline(35, 9, 14, irn[2])
    cv.hline(29, 35, 11, pew[10])

    # Crimson-enamel spoked shutoff valve handwheel on left of manifold (x=25..28, y=8..12)
    cv.hline(27, 29, 10, pew[9])
    cv.vline(26, 8, 12, cri[7])
    cv.vline(25, 9, 11, cri[9])
    cv.dot(25, 9, cri[10])
    cv.dot(26, 12, cri[2])

    # Round Silver-Steel & White Porcelain Steam Pressure Gauge (x=29..35, y=3..9, zero text!)
    cv.hline(30, 34, 3, slv[11])
    cv.dot(31, 3, cwh[5])
    cv.hline(30, 34, 9, irn[3])
    cv.vline(29, 4, 8, pew[9])
    cv.vline(35, 4, 8, irn[3])
    cv.rect(30, 4, 34, 8, whi[6])                     # crisp white porcelain dial face
    cv.hline(30, 34, 8, ivo[9])
    cv.dot(30, 5, irn[3])
    cv.dot(33, 4, cri[7])
    cv.dot(34, 5, cri[8])
    cv.dot(32, 6, irn[0])
    cv.dot(33, 5, cri[6])
    cv.dot(31, 7, pew[8])

    # Copper & steel relief whistle nozzle on right shoulder of manifold (x=36..37, y=5..9)
    cv.vline(36, 5, 9, cop[9])
    cv.vline(37, 6, 9, cop[4])
    cv.dot(36, 5, irn[0])

    # Crisp Curling White Pixel Steam Wisp at y=1..4 (x=36..42, 100% binary alpha=255!)
    steam_pixels = [
        (36, 4, cwh[4]), (37, 4, whi[5]), (38, 4, cwh[2]),
        (37, 3, whi[6]), (38, 3, whi[5]), (39, 3, cwh[3]),
        (38, 2, whi[6]), (39, 2, whi[6]), (40, 2, whi[4]), (41, 2, cwh[2]),
        (39, 1, whi[5]), (40, 1, whi[6]), (41, 1, cwh[4]), (42, 1, cwh[3]),
    ]
    for sx, sy, scol in steam_pixels:
        cv.dot(sx, sy, scol)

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
