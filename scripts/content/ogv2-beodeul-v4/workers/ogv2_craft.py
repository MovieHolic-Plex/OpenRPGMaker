#!/usr/bin/env python3
"""Shared Carbon Medium 1-Pass Craftsmanship Library for `beodeul-ogv2-v4`.

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`:
- Binary alpha ONLY (0 or 255), zero anti-aliasing (`av=0`).
- Zero off-palette RGB (`pv=0`) and zero pure black `#000000` (`pure_black=0`).
- Material-native dark contours (`stone[0]`, `wood[0]`, `steel[0]`, `ibushi[0]`,
  `foliage[0]`, `midori[0]`, `kuro[0]`, `cha[0]`) — NEVER a global black sticker outline.
- Top-left directional sunlight: visible bright top planes (`idx 5..6`), warm/mid
  front faces (`idx 3..4`), shaded right/under planes (`idx 1..2`), grounded
  contact shadow (`pavement[0]` / `stone[0]` / `ink[0]`).
- Deterministic static bases across frames so stationary stone/wood cells never
  shimmer and deduplicate cleanly during `bake_beodeul_v4.py`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
SUBREPO = ROOT / "harness" / "object-gen-v2"
if str(SUBREPO) not in sys.path:
    sys.path.insert(0, str(SUBREPO))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = SUBREPO / "palettes" / "fable-city.json"
BATCH_DIR = ROOT / "tiledata" / "beodeul-ogv2-v4"
PIECES_DIR = BATCH_DIR / "pieces"
KIT_FRAMES_DIR = BATCH_DIR / "kit_frames"
MANIFEST_PATH = BATCH_DIR / "kits_manifest.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R: dict[str, list[Color]] = _load_ramps(PALETTE_PATH)
PALETTE_OBJ = load_palette(PALETTE_PATH)
MANIFEST_BY_ID: dict[str, dict] = {
    k["kit_id"]: k
    for k in json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))["kits"]
}


def rc(name: str, idx: int) -> Color:
    """Fetch clamped color `(r, g, b, 255)` from ramp `name`."""
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def hash2d(x: int, y: int, seed: int = 0) -> int:
    """Deterministic 16-bit integer spatial hash."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return ((n ^ (n >> 13)) * 1274126177 >> 16) & 0xFFFF


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha & locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def clone(self) -> Canvas:
        out = Canvas(self.w, self.h)
        out.buf = [row[:] for row in self.buf]
        return out

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def px_if_empty(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y][x][3] == 0:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        if xa > xb:
            return
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if ya > yb:
            return
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa > xb or ya > yb:
            return
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def ring_ellipse(self, cx: float, cy: float, rx: float, ry: float, thickness: float, c: Color) -> None:
        if rx <= 0 or ry <= 0:
            return
        irx = max(0.1, rx - thickness)
        iry = max(0.1, ry - thickness)
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                d_in = ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2
                if d_out <= 1.0 and (rx <= thickness or ry <= thickness or d_in >= 1.0):
                    self.px(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        ymin = max(0, int(math.floor(min(ys))))
        ymax = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, c)

    def blit(self, src: Canvas, dx: int = 0, dy: int = 0) -> None:
        for y in range(src.h):
            for x in range(src.w):
                c = src.buf[y][x]
                if c[3] != 0:
                    self.px(x + dx, y + dy, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


# ==============================================================================
# Gold-Standard 3/4 Material & Texture Sculpting Primitives
# ==============================================================================


def draw_ground_shadow(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    outer: Color | None = None,
    inner: Color | None = None,
) -> None:
    """Grounded opaque 2-step contact shadow shifted slightly down-right (top-left light)."""
    c_out = outer or rc("pavement", 1)
    c_in = inner or rc("ink", 0)
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            d = ((x - (cx + 0.6)) / max(0.5, rx)) ** 2 + ((y - (cy + 0.5)) / max(0.5, ry)) ** 2
            if d <= 0.62:
                cv.px_if_empty(x, y, c_in)
            elif d <= 1.0 and ((x + y) % 2 == 0 or d <= 0.84):
                cv.px_if_empty(x, y, c_out)


def fill_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "stone",
    base: int = 3,
    course_h: int = 5,
    block_w: int = 8,
    seed: int = 17,
    contour: bool = True,
) -> None:
    """Coursed stone masonry with staggered mortar joints, top-left bevels & per-block grain."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    for y in range(ya, yb + 1):
        course = (y - ya) // max(2, course_h)
        ry = (y - ya) % max(2, course_h)
        stagger = (block_w // 2) if (course % 2 == 1) else 0
        for x in range(xa, xb + 1):
            bx = (x - xa + stagger) // max(3, block_w)
            rx = (x - xa + stagger) % max(3, block_w)
            bh = hash2d(bx, course, seed)
            ph = hash2d(x, y, seed + 13)
            # Horizontal or vertical mortar joint
            if ry == max(2, course_h) - 1 or rx == 0:
                idx = base - 2 + (1 if (ph & 7) == 0 else 0)
            elif ry == 0:
                # Top sunlit bevel of stone course
                idx = base + 1 + (1 if (bh % 5 == 0 and rx > 1) else 0)
            else:
                idx = base + ((bh % 3) - 1)
                if (ph & 15) == 0:
                    idx += 1
                elif (ph & 15) == 1:
                    idx -= 1
            # Slight left-to-right directional falloff (sun from top-left)
            if x > xa + (xb - xa) * 2 // 3:
                idx -= 1
            cv.px(x, y, rc(ramp, idx))
    if contour:
        cv.frame(xa, ya, xb, yb, rc(ramp, 0))
        if xb - xa >= 2:
            cv.hline(xa + 1, xb - 1, ya + 1, rc(ramp, base + 2))


def fill_stone_top(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "stone",
    base: int = 5,
    slab_w: int = 7,
    slab_h: int = 4,
    seed: int = 29,
) -> None:
    """Bright 3/4 horizontal top plane of stone slabs with subtle joint lines and sunlit front-left lip."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    for y in range(ya, yb + 1):
        sy = (y - ya) // max(2, slab_h)
        ry = (y - ya) % max(2, slab_h)
        stagger = (slab_w // 2) if (sy % 2) else 0
        for x in range(xa, xb + 1):
            sx = (x - xa + stagger) // max(3, slab_w)
            rx = (x - xa + stagger) % max(3, slab_w)
            h = hash2d(sx, sy, seed)
            ph = hash2d(x, y, seed + 5)
            if ry == 0 and y > ya:
                idx = base - 2
            elif rx == 0 and x > xa:
                idx = base - 1
            else:
                idx = base + (1 if (h % 4 == 0 or (ph & 11) == 0) else 0)
                if (ph & 19) == 1:
                    idx -= 1
            cv.px(x, y, rc(ramp, idx))
    cv.frame(xa, ya, xb, yb, rc(ramp, 1))
    if xb - xa >= 2:
        cv.hline(xa + 1, xb - 1, ya + 1, rc(ramp, base + 1))
        if yb - ya >= 2:
            # Crisp front cornice lip catchlight before dropping to vertical front face
            cv.hline(xa + 1, xb - 1, yb, rc(ramp, base + 1))


def fill_wood_planks(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "wood",
    base: int = 4,
    plank_size: int = 4,
    vertical: bool = False,
    seed: int = 43,
    contour: bool = True,
) -> None:
    """Wood planks with fiber grain streaks, plank seams, and end-grain joints."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            if vertical:
                p_idx = (x - xa) // max(2, plank_size)
                p_rem = (x - xa) % max(2, plank_size)
                along = y - ya
            else:
                p_idx = (y - ya) // max(2, plank_size)
                p_rem = (y - ya) % max(2, plank_size)
                along = x - xa
            ph = hash2d(p_idx, 0, seed)
            gh = hash2d(x, y, seed + 9)
            if p_rem == 0 and ((vertical and x > xa) or (not vertical and y > ya)):
                idx = base - 2
            elif p_rem == 1:
                idx = base + 1 + ((ph % 2) if along < 8 else 0)
            else:
                idx = base + ((ph % 3) - 1)
                if (gh & 7) == 0:
                    idx -= 1
                elif (gh & 11) == 0:
                    idx += 1
            cv.px(x, y, rc(ramp, idx))
    if contour:
        cv.frame(xa, ya, xb, yb, rc(ramp, 0))


def scatter_moss(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    density: int = 6,
    seed: int = 61,
    ramp: str = "moss",
) -> None:
    """Organic creeping moss & lichen clusters in stone joints (higher density -> sparser)."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            if cv.get(x, y)[3] == 0:
                continue
            h = hash2d(x // 2, y // 2, seed)
            if h % max(2, density) == 0:
                sub = hash2d(x, y, seed + 3) % 4
                cv.px(x, y, rc(ramp, 1 + sub))


def draw_foliage_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    radius: int,
    *,
    ramp: str = "foliage",
    seed: int = 71,
) -> None:
    """Multi-lobed 3/4 leaf cluster with top-left sunlit crown, mid-leaf texture & dark underside."""
    lobes = [
        (0, 0, radius),
        (-radius * 0.55, radius * 0.15, radius * 0.72),
        (radius * 0.55, radius * 0.2, radius * 0.70),
        (-radius * 0.25, -radius * 0.45, radius * 0.68),
        (radius * 0.30, -radius * 0.35, radius * 0.64),
    ]
    pts_set: set[tuple[int, int]] = set()
    r_bound = int(radius * 1.5) + 2
    for y in range(cy - r_bound, cy + r_bound + 1):
        for x in range(cx - r_bound, cx + r_bound + 1):
            for lx, ly, lr in lobes:
                if (x - (cx + lx)) ** 2 + (y - (cy + ly)) ** 2 <= lr * lr:
                    pts_set.add((x, y))
                    break
    for x, y in pts_set:
        # Check if outer boundary pixel
        is_edge = any((x + dx, y + dy) not in pts_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Sunlit top-left edge gets dark-mid leaf contour, shaded bottom-right gets deepest contour
            edge_idx = 1 if (x - cx + y - cy) < 0 else 0
            cv.px(x, y, rc(ramp, edge_idx))
            continue
        light = -(x - cx) * 0.65 - (y - cy) * 0.85
        h = hash2d(x, y, seed)
        if light > radius * 0.42:
            idx = 5 + (1 if (h % 3 == 0) else 0)
        elif light > -radius * 0.10:
            idx = 3 + (h % 2)
        elif light > -radius * 0.55:
            idx = 2 + (1 if (h % 4 == 0) else 0)
        else:
            idx = 1
        cv.px(x, y, rc(ramp, idx))


def contour_opaque(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: Color,
) -> None:
    """Place `color` on transparent pixels 4-adjacent to opaque pixels inside `[x0..x1, y0..y1]`."""
    xa, xb = max(0, min(x0, x1)), min(cv.w - 1, max(x0, x1))
    ya, yb = max(0, min(y0, y1)), min(cv.h - 1, max(y0, y1))
    targets: list[tuple[int, int]] = []
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            if cv.buf[y][x][3] != 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < cv.w and 0 <= ny < cv.h and cv.buf[ny][nx][3] != 0:
                    targets.append((x, y))
                    break
    for x, y in targets:
        cv.buf[y][x] = color


def draw_flame(
    cv: Canvas,
    cx: int,
    base_y: int,
    width: int,
    height: int,
    frame_idx: int,
    n_frames: int,
    *,
    style: str = "fire",
    seed: int = 101,
) -> None:
    """Multi-layered S-curve swaying flame + rising embers (`fire` | `azure` | `elven` | `emerald` | `miasma`)."""
    phase = 2.0 * math.pi * (frame_idx / max(1, n_frames))
    if style == "azure":
        c_dark, c_outer, c_mid, c_bright, c_core = (
            rc("navy", 1),
            rc("blue", 3),
            rc("glass", 4),
            rc("glass", 6),
            rc("white", 6),
        )
    elif style == "elven":
        c_dark, c_outer, c_mid, c_bright, c_core = (
            rc("teal", 1),
            rc("teal", 3),
            rc("teal", 5),
            rc("yellow", 4),
            rc("yellow", 5),
        )
    elif style == "emerald":
        c_dark, c_outer, c_mid, c_bright, c_core = (
            rc("green", 1),
            rc("green", 3),
            rc("foliage", 5),
            rc("foliage", 6),
            rc("yellow", 5),
        )
    elif style == "miasma":
        c_dark, c_outer, c_mid, c_bright, c_core = (
            rc("ink", 0),
            rc("ink", 2),
            rc("pink", 1),
            rc("pink", 3),
            rc("yellow", 4),
        )
    else:
        c_dark, c_outer, c_mid, c_bright, c_core = (
            rc("maple", 1),
            rc("red", 3),
            rc("orange", 4),
            rc("yellow", 4),
            rc("yellow", 5),
        )

    stretch = 1.0 + 0.14 * math.sin(phase + seed * 0.3)
    eff_h = max(4, int(round(height * stretch)))
    half_w = max(2.0, width * 0.5)

    for dy in range(eff_h):
        t = dy / max(1.0, eff_h - 1.0)  # 0 at base -> 1 at tip
        sway = math.sin(phase - t * 2.6 + seed * 0.1) * (1.6 * (t ** 1.25))
        row_cx = cx + sway
        # Teardrop profile with secondary licks
        lick = 0.22 * math.sin(phase * 2.0 + t * 4.5)
        r = half_w * ((1.0 - t) ** 0.68) * (1.05 if t < 0.35 else 1.0 + lick * 0.4)
        y = base_y - dy
        if y < 0 or y >= cv.h:
            continue
        x_min = int(math.floor(row_cx - r - 1))
        x_max = int(math.ceil(row_cx + r + 1))
        for x in range(x_min, x_max + 1):
            dist = abs(x - row_cx)
            if dist > r + 0.35:
                continue
            if dist > r - 0.55 and t > 0.15:
                cv.px(x, y, c_dark if t > 0.72 else c_outer)
            elif dist < r * 0.36 and t < 0.48:
                cv.px(x, y, c_core)
            elif dist < r * 0.62 and t < 0.72:
                cv.px(x, y, c_bright)
            else:
                cv.px(x, y, c_mid if t < 0.80 else c_outer)

    # Rising sparks (2 deterministic orbiting/rising motes)
    for s_i in range(2):
        prog = ((frame_idx / max(1, n_frames)) + s_i * 0.5 + (seed % 5) * 0.07) % 1.0
        sy = base_y - eff_h - int(prog * max(3, height // 2))
        sx = cx + int(round(math.sin(phase + s_i * 2.4) * max(1.5, half_w * 0.7)))
        if prog < 0.78:
            cv.px(sx, sy, c_bright if prog < 0.4 else c_outer)


def draw_sparkle(
    cv: Canvas,
    cx: int,
    cy: int,
    strength: int,
    *,
    core: Color | None = None,
    arm: Color | None = None,
) -> None:
    """Crisp pixel-art star glint (`strength`: 0=off, 1=dot, 2=plus, 3=long star)."""
    if strength <= 0:
        return
    c0 = core or rc("white", 6)
    c1 = arm or rc("yellow", 4)
    cv.px(cx, cy, c0)
    if strength >= 2:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(cx + dx, cy + dy, c1)
    if strength >= 3:
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            cv.px(cx + dx, cy + dy, c1)
        cv.px(cx, cy, c0)


def save_png_kit(
    kit_id: str,
    frames: list[Canvas],
    *,
    rep_frame: int | None = None,
) -> None:
    """Verify every frame against `fable-city.json` (`pv=0, av=0, #000000=0`) and save both
    canonical 1x `pieces/<kit_id>.png` and full multi-frame `kit_frames/<kit_id>[-f<n>].png`.
    """
    if kit_id not in MANIFEST_BY_ID:
        raise KeyError(f"Unknown kit_id {kit_id!r} (not in kits_manifest.json)")
    meta = MANIFEST_BY_ID[kit_id]
    exp_w = int(meta["width"]) * 16
    exp_h = int(meta["height"]) * 16
    exp_f = int(meta["frames"])
    if len(frames) != exp_f:
        raise ValueError(f"{kit_id}: expected {exp_f} frames, got {len(frames)}")

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    KIT_FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    rep_idx = (min(2, exp_f - 1) if rep_frame is None else rep_frame) % exp_f

    for idx, cv in enumerate(frames):
        if (cv.w, cv.h) != (exp_w, exp_h):
            raise ValueError(f"{kit_id} f{idx}: expected {exp_w}x{exp_h}px, got {cv.w}x{cv.h}px")
        out_frame = KIT_FRAMES_DIR / (f"{kit_id}.png" if exp_f == 1 else f"{kit_id}-f{idx}.png")
        cv.save(out_frame)
        rep = verify_sprite(out_frame, PALETTE_OBJ, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(
                f"{kit_id} f{idx} FAILED verify_sprite: pv={rep.palette_violations} "
                f"av={rep.alpha_violations} black={rep.pure_black_pixels} reasons={rep.reasons}"
            )
        if idx == rep_idx:
            piece_path = PIECES_DIR / f"{kit_id}.png"
            cv.save(piece_path)
            rep_p = verify_sprite(piece_path, PALETTE_OBJ, forbid_pure_black=True)
            if not rep_p.ok:
                raise AssertionError(f"{kit_id} piece FAILED verify_sprite: {rep_p.reasons}")

    print(f"[ogv2-v4] OK {kit_id:32s} ({exp_w:3d}x{exp_h:3d}, {exp_f:2d}f, rep=f{rep_idx})")
