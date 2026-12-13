"""OPRN v5 pixel-art craft engine (`MaterialCanvas` + `PixelCanvas`).

Ports the proven `(material, tone)` state-machine architecture from OPRN's
gold-standard `modern_city` engine (`scripts/content/modern-campus/art/px.py`)
into `object-gen-v2`, so EVERY chipset (modern, cyberpunk, desert, fantasy, ...)
inherits unified OPRN pixel-art craft while keeping 100% per-chipset color
freedom:

  1. Per-pixel `(material, tone)` storage -> `outline()` automatically computes
     material-tinted 1px sel-out contours (step 0/1 of each pixel's own ramp,
     zero #000000 pure black).
  2. `box3()` / `cyl3()` / `post()` / `tube()` / `window()` / `blob()` encode
     OPRN's 45-deg top-left lighting, 1px bright front bevel, 1px overhang lip,
     normal-shaded foliage/organic clumps, and 2-3px cluster textures.
  3. Works identically with locked chipset `PaletteRamps.from_json(...)` OR
     Phase 0 free-color `make_ramp('#hex')` ramp dictionaries.
"""
from __future__ import annotations

import colorsys
import json
import math
import random
from pathlib import Path
from typing import Callable, Iterable, Mapping, Sequence

from PIL import Image

RGB = tuple[int, int, int]
RGBA = tuple[int, int, int, int]

SAFE_INK: RGB = (26, 18, 38)  # #1a1226 — OPRN warm-indigo ink floor (never #000000)


def hex_to_rgb(value: str | RGB) -> RGB:
    """Convert '#rrggbb' or (r, g, b) into a safe non-black RGB tuple."""
    if isinstance(value, tuple):
        r, g, b = int(value[0]), int(value[1]), int(value[2])
    else:
        s = value.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Expected 6-digit hex color, got {value!r}")
        r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    r = max(0, min(255, r))
    g = max(0, min(255, g))
    b = max(0, min(255, b))
    if (r, g, b) == (0, 0, 0):
        return SAFE_INK
    return (r, g, b)


def rgb_to_hex(rgb: RGB) -> str:
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def _clamp8(v: float) -> int:
    return max(0, min(255, int(round(v))))


def h32(x: int, y: int, s: int = 0) -> int:
    """Deterministic 32-bit integer pixel hash (identical to OPRN modern_city px.py)."""
    n = (int(x) * 374761393 + int(y) * 668265263 + int(s) * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def rnd(x: int, y: int, s: int = 0) -> float:
    return h32(x, y, s) / 4294967296.0


def make_ramp(
    base_hex: str | RGB,
    *,
    steps: int = 7,
    hue_shift: bool = True,
    shadow_floor: float = 0.15,
    highlight_ceil: float = 0.91,
) -> list[RGB]:
    """Generate a hue-shifted OPRN pixel-art ramp from a midtone color.

    Suitable for Phase 0 free-color seed authoring before a chipset palette is
    frozen. Shadows shift slightly cool (toward indigo/plum) and highlights
    shift slightly warm (toward cream/gold). Never emits pure #000000.
    """
    if steps < 3:
        raise ValueError("steps must be >= 3")
    r, g, b = hex_to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    # Clamp midpoint inside (shadow_floor, highlight_ceil) so stops stay monotonically ordered dark -> light
    lo = max(0.09, min(0.40, shadow_floor))
    hi = max(lo + 0.15, min(0.95, highlight_ceil))
    mid_l = max(lo + 0.08, min(hi - 0.08, l))
    ramp: list[RGB] = []
    mid_idx = (steps - 1) / 2.0
    for i in range(steps):
        t = (i - mid_idx) / max(1.0, mid_idx)  # -1.0 (darkest) .. +1.0 (brightest)
        if t < 0:
            new_l = mid_l + t * (mid_l - lo)
            new_s = min(0.86, s + (-t) * 0.10)
            dh = 0.0
            if hue_shift and s > 0.06:
                target_h = 0.68
                diff = ((target_h - h + 0.5) % 1.0) - 0.5
                dh = diff * (-t) * 0.22
            new_h = (h + dh) % 1.0
        else:
            new_l = mid_l + t * (hi - mid_l)
            new_s = max(0.05, s - t * 0.14)
            dh = 0.0
            if hue_shift and s > 0.06:
                target_h = 0.13
                diff = ((target_h - h + 0.5) % 1.0) - 0.5
                dh = diff * t * 0.18
            new_h = (h + dh) % 1.0
        rr, gg, bb = colorsys.hls_to_rgb(new_h, max(0.09, min(0.95, new_l)), max(0.0, min(1.0, new_s)))
        rgb = (_clamp8(rr * 255.0), _clamp8(gg * 255.0), _clamp8(bb * 255.0))
        if rgb == (0, 0, 0) or max(rgb) < 22:
            rgb = (max(20, rgb[0]), max(16, rgb[1]), max(30, rgb[2]))
        ramp.append(rgb)
    ramp.sort(key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])
    return ramp


def darken_selout(rgb: RGB, factor: float = 0.42) -> RGB:
    """Compute a material-tinted sel-out outline color (never pure #000000)."""
    r = _clamp8(rgb[0] * factor + 10)
    g = _clamp8(rgb[1] * factor + 8)
    b = _clamp8(rgb[2] * factor + 16)
    if (r, g, b) == (0, 0, 0):
        return SAFE_INK
    return (r, g, b)


def nearest_rgb(rgb: RGB, palette: Iterable[RGB]) -> RGB:
    """Find the perceptually weighted nearest RGB color in a palette."""
    r0, g0, b0 = rgb
    best: RGB | None = None
    best_d = 1e18
    for c in palette:
        dr = r0 - c[0]
        dg = g0 - c[1]
        db = b0 - c[2]
        rmean = (r0 + c[0]) * 0.5
        d = (2.0 + rmean / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rmean) / 256.0) * db * db
        if d < best_d:
            best_d = d
            best = c
    return best if best is not None else SAFE_INK


class PaletteRamps:
    """Named material ramps loaded from a chipset/genre palette JSON or dict."""

    def __init__(self, ramps: Mapping[str, Sequence[str | RGB]], all_colors: set[RGB] | None = None) -> None:
        self.ramps: dict[str, list[RGB]] = {
            str(name): [hex_to_rgb(c) for c in cols]
            for name, cols in ramps.items()
            if cols
        }
        if all_colors is not None:
            self.allowed: set[RGB] = set(all_colors)
        else:
            self.allowed = {c for cols in self.ramps.values() for c in cols}
        self.allowed.discard((0, 0, 0))

    @classmethod
    def from_json(cls, path: str | Path) -> "PaletteRamps":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        ramps: dict[str, list[RGB]] = {}
        all_colors: set[RGB] = set()
        raw_ramps = data.get("ramps") if isinstance(data, dict) else None
        if isinstance(raw_ramps, dict):
            for name, cols in raw_ramps.items():
                if isinstance(cols, list):
                    parsed = [hex_to_rgb(c) for c in cols if isinstance(c, str) and c.strip().startswith("#")]
                    if parsed:
                        ramps[str(name)] = parsed
                        all_colors.update(parsed)
        elif isinstance(data, dict) and isinstance(data.get("colors"), list):
            parsed = [hex_to_rgb(c) for c in data["colors"] if isinstance(c, str) and c.strip().startswith("#")]
            if parsed:
                ramps["default"] = parsed
                all_colors.update(parsed)
        if not all_colors:
            raise ValueError(f"No colors found in palette JSON: {path}")
        return cls(ramps, all_colors)

    def __getitem__(self, name: str) -> list[RGB]:
        return self.ramps[name]

    def get(self, name: str, default: list[RGB] | None = None) -> list[RGB] | None:
        return self.ramps.get(name, default)

    def snap(self, color: str | RGB) -> RGB:
        rgb = hex_to_rgb(color)
        if rgb in self.allowed:
            return rgb
        return nearest_rgb(rgb, self.allowed)


# ═══════════════════════════════════════════════════════════════════════════
# Procedural World-Space Cluster Shaders (px.py DNA — zero salt-and-pepper)
# ═══════════════════════════════════════════════════════════════════════════


def tex_cluster(
    wx: int,
    wy: int,
    mat: str,
    base: int,
    *,
    s: int = 2,
    scale: int = 3,
    amt: float = 0.28,
) -> tuple[str, int]:
    """2-3px organic cluster variation (breaks flat fillRects without noisy speckles)."""
    cx, cy = wx // scale, wy // scale
    r = rnd(cx, cy, s)
    r2 = rnd(wx, wy, s + 7)
    if r < amt * 0.5 and r2 < 0.8:
        return (mat, base - 1)
    if r > 1.0 - amt * 0.5 and r2 < 0.7:
        return (mat, base + 1)
    return (mat, base)


def tex_plank(
    wx: int,
    wy: int,
    mat: str,
    base: int,
    *,
    pitch: int = 3,
    s: int = 5,
    vertical: bool = False,
) -> tuple[str, int]:
    """Horizontal or vertical wood/metal slats with subtle per-board grain and seam lines."""
    coord = wx if vertical else wy
    along = wy if vertical else wx
    board = coord // pitch
    local = coord % pitch
    if local == pitch - 1:
        return (mat, base - 2)
    t = base + (-1 if (h32(board, along // 4, s) % 5 == 0) else 1 if (local == 0 and h32(board, along // 5, s + 3) % 4 == 0) else 0)
    return (mat, t)


def tex_brick(
    wx: int,
    wy: int,
    mat: str,
    base: int = 4,
    *,
    mortar: tuple[str, int] | None = None,
    course: int = 4,
    blen: int = 8,
    s: int = 3,
) -> tuple[str, int]:
    """Staggered masonry courses with top-left catchlight and subtle per-stone variation."""
    row = wy // course
    yy = wy % course
    xs = wx + (blen // 2 if row % 2 else 0)
    col = xs // blen
    xx = xs % blen
    if yy == course - 1 or xx == blen - 1:
        return mortar if mortar is not None else (mat, max(0, base - 2))
    v = h32(col, row, s) % 5
    t = base + (-1 if v == 0 else 1 if v == 4 else 0)
    if yy == 0 and xx < 3 and v != 0:
        t += 1
    return (mat, t)


def tex_speckle(wx: int, wy: int, mat: str, base: int, *, s: int = 1, lo: float = 0.10, hi: float = 0.08) -> tuple[str, int]:
    r = rnd(wx, wy, s)
    if r < lo:
        return (mat, base - 1)
    if r > 1.0 - hi:
        return (mat, base + 1)
    return (mat, base)


# ═══════════════════════════════════════════════════════════════════════════
# MaterialCanvas — (material, tone) State-Machine Engine (px.py DNA)
# ═══════════════════════════════════════════════════════════════════════════


class MaterialCanvas:
    """OPRN v5 `(material, tone)` pixel-art canvas (modern_city `px.py` architecture).

    Every opaque pixel remembers `(material_name, tone_step)` where `tone_step`
    is `0` (darkest sel-out/shadow) .. `len(ramp)-1` (brightest highlight).
    Calling `outline()` or `shift_rect()` shifts tones *within each pixel's own
    material ramp*, producing unified OPRN sel-out & shading across any chipset.
    """

    def __init__(
        self,
        w: int,
        h: int,
        ramps: PaletteRamps | Mapping[str, Sequence[str | RGB]],
        *,
        ox: int = 0,
        oy: int = 0,
    ) -> None:
        if w <= 0 or h <= 0:
            raise ValueError(f"Invalid MaterialCanvas size {w}x{h}")
        self.w = w
        self.h = h
        self.ox = ox
        self.oy = oy
        if isinstance(ramps, PaletteRamps):
            ramp_map = dict(ramps.ramps)
        else:
            ramp_map = {str(k): [hex_to_rgb(c) for c in v] for k, v in ramps.items() if v}
        if not ramp_map:
            raise ValueError("MaterialCanvas requires at least one material ramp")
        # Ensure a safe default shadow/ink ramp is always available (staying inside locked palettes!)
        if "ink" not in ramp_map:
            if isinstance(ramps, PaletteRamps):
                sorted_allowed = sorted(
                    ramps.allowed,
                    key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2],
                )
                ramp_map["ink"] = sorted_allowed[:3] if sorted_allowed else [SAFE_INK]
            else:
                ramp_map["ink"] = [SAFE_INK, (42, 32, 58), (62, 48, 82)]
        self.mats: list[str] = list(ramp_map.keys())
        self.mi: dict[str, int] = {m: i for i, m in enumerate(self.mats)}
        self.rgb: list[list[RGB]] = [ramp_map[m] for m in self.mats]
        self.nt: list[int] = [len(ramp_map[m]) for m in self.mats]
        # Pixel grids: m_grid[y][x] = material idx (-1 transparent), t_grid[y][x] = tone idx
        self.m_grid: list[list[int]] = [[-1] * w for _ in range(h)]
        self.t_grid: list[list[int]] = [[0] * w for _ in range(h)]

    def ramp_len(self, mat: str) -> int:
        return self.nt[self.mi[mat]]

    def P(self, x: int, y: int, mat: str | None, t: int = 0) -> None:
        xi, yi = int(x), int(y)
        if 0 <= xi < self.w and 0 <= yi < self.h:
            if mat is None:
                self.m_grid[yi][xi] = -1
                return
            idx = self.mi[mat]
            self.m_grid[yi][xi] = idx
            self.t_grid[yi][xi] = max(0, min(self.nt[idx] - 1, int(t)))

    def on(self, x: int, y: int) -> bool:
        xi, yi = int(x), int(y)
        return 0 <= xi < self.w and 0 <= yi < self.h and self.m_grid[yi][xi] >= 0

    def get(self, x: int, y: int) -> tuple[str, int] | None:
        xi, yi = int(x), int(y)
        if not (0 <= xi < self.w and 0 <= yi < self.h):
            return None
        idx = self.m_grid[yi][xi]
        if idx < 0:
            return None
        return (self.mats[idx], self.t_grid[yi][xi])

    def R(self, x: int, y: int, w: int, h: int, mat: str | None, t: int = 0) -> None:
        for j in range(int(h)):
            for i in range(int(w)):
                self.P(x + i, y + j, mat, t)

    def HL(self, x: int, y: int, w: int, mat: str, t: int) -> None:
        self.R(x, y, w, 1, mat, t)

    def VL(self, x: int, y: int, h: int, mat: str, t: int) -> None:
        self.R(x, y, 1, h, mat, t)

    def F(self, x: int, y: int, w: int, h: int, fn: Callable[[int, int, int, int], tuple[str, int] | None]) -> None:
        """Shade a rectangle via `fn(wx, wy, lx, ly) -> (mat, t) | None`."""
        for j in range(int(h)):
            for i in range(int(w)):
                res = fn(x + i + self.ox, y + j + self.oy, i, j)
                if res is not None:
                    self.P(x + i, y + j, res[0], res[1])

    def line(self, x0: int, y0: int, x1: int, y1: int, mat: str, t: int) -> None:
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            self.P(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n), mat, t)

    def poly(self, pts: Sequence[tuple[float, float]], fn: Callable[[int, int], tuple[str, int] | None]) -> None:
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(math.ceil(max(ys))) + 1)):
            xs: list[float] = []
            yc = y + 0.5
            for k in range(len(pts)):
                (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % len(pts)]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[0::2], xs[1::2]):
                for x in range(int(math.ceil(a - 0.5)), int(math.floor(b - 0.5)) + 1):
                    res = fn(x, y)
                    if res is not None:
                        self.P(x, y, res[0], res[1])

    def ell(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fn: Callable[[int, int, float, float, float], tuple[str, int] | None],
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x + 0.5 - cx) / max(rx, 0.01)
                dy = (y + 0.5 - cy) / max(ry, 0.01)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    res = fn(x, y, dx, dy, d)
                    if res is not None:
                        self.P(x, y, res[0], res[1])

    def shift(self, x: int, y: int, dt: int, *, keep: Sequence[str] = ("ink",)) -> None:
        g = self.get(x, y)
        if g and g[0] not in keep:
            self.P(x, y, g[0], g[1] + dt)

    def shift_rect(self, x: int, y: int, w: int, h: int, dt: int, *, keep: Sequence[str] = ("ink",)) -> None:
        for j in range(int(h)):
            for i in range(int(w)):
                self.shift(x + i, y + j, dt, keep=keep)

    def outline(
        self,
        *,
        mat: str | None = None,
        t: int = 0,
        bottom: tuple[str, int] | None = None,
        sides: bool = True,
    ) -> None:
        """OPRN automatic material-tinted sel-out contour (`px.py` signature).

        Drops every silhouette edge pixel to step 0 (5-stop ramp) or step 1
        (7-stop ramp) of ITS OWN material ramp, avoiding uniform pitch-black
        cartoon borders while keeping bottom grounded crispness.
        """
        snap_m = [row[:] for row in self.m_grid]
        edges: list[tuple[int, int, tuple[str, int] | None]] = []
        for y in range(self.h):
            for x in range(self.w):
                if snap_m[y][x] < 0:
                    continue
                up = y == 0 or snap_m[y - 1][x] < 0
                dn = y == self.h - 1 or snap_m[y + 1][x] < 0
                lf = x == 0 or snap_m[y][x - 1] < 0
                rt = x == self.w - 1 or snap_m[y][x + 1] < 0
                if dn and bottom is not None:
                    edges.append((x, y, bottom))
                elif up or dn or ((lf or rt) and sides):
                    edges.append((x, y, None))
        for x, y, forced in edges:
            if forced is not None:
                self.P(x, y, forced[0], forced[1])
            elif mat is not None:
                self.P(x, y, mat, t)
            else:
                g = self.get(x, y)
                if g is not None:
                    n = self.ramp_len(g[0])
                    sel_t = 0 if n <= 5 else 1
                    self.P(x, y, g[0], min(g[1], sel_t))

    # ── High-Level OPRN 3/4 Craft Primitives (px.py DNA) ──

    def box3(
        self,
        x: int,
        y: int,
        w: int,
        top: int,
        front: int,
        mat: str,
        *,
        tt: int | None = None,
        ft: int | None = None,
        back: bool = True,
        edge: bool = True,
        grain: bool = True,
        seed: int = 0,
    ) -> None:
        """Canonical OPRN 3/4 rectangular volume (bright top + bevel + lip + shaded front + cluster grain)."""
        n = self.ramp_len(mat)
        top_t = (n - 2) if tt is None else tt
        front_t = max(1, top_t - 2) if ft is None else ft

        if grain and w >= 4 and top >= 3:
            self.F(x, y, w, top, lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, top_t, s=seed + 11, scale=3, amt=0.26))
        else:
            self.R(x, y, w, top, mat, top_t)
        if back:
            self.HL(x, y, w, mat, max(0, top_t - 2))
        self.HL(x, y + top - 1, w, mat, min(n - 1, top_t + 1))  # 1px bright front bevel

        if front > 0:
            if grain and w >= 4 and front >= 3:
                self.F(
                    x,
                    y + top,
                    w,
                    front,
                    lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, front_t, s=seed + 29, scale=3, amt=0.30),
                )
            else:
                self.R(x, y + top, w, front, mat, front_t)
            self.HL(x, y + top, w, mat, max(0, front_t - 1))  # 1px overhang lip shadow
            if front > 2:
                self.HL(x, y + top + front - 1, w, mat, max(0, front_t - 2))
        if edge:
            self.VL(x, y, top, mat, max(0, top_t - 1))
            self.VL(x + w - 1, y, top, mat, max(0, top_t - 2))
            if front > 0:
                self.VL(x, y + top, front, mat, min(n - 1, front_t + 1))
                self.VL(x + w - 1, y + top, front, mat, max(0, front_t - 2))

    def cyl3(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        body_h: int,
        mat: str,
        *,
        top_t: int | None = None,
        seed: int = 0,
    ) -> None:
        """Canonical 3/4 vertical cylinder with elliptical cap & curved top-left lighting."""
        n = self.ramp_len(mat)
        tt = (n - 2) if top_t is None else top_t
        ft = max(1, tt - 2)
        for dy in range(body_h + ry + 1):
            py = cy + dy
            for dx in range(-rx, rx + 1):
                px = cx + dx
                nx = dx / float(max(1, rx))
                bot_y = cy + body_h + int(round(ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
                if py > bot_y:
                    continue
                if abs(dx) == rx or py == bot_y:
                    self.P(px, py, mat, max(0, ft - 2))
                else:
                    curve = ft + (1 if nx < -0.35 else 0 if nx < 0.25 else -1)
                    if dy == ry + 1:
                        curve -= 1  # under-lip crease
                    if seed and rnd((px + self.ox) // 2, (py + self.oy) // 2, seed) < 0.20:
                        curve += 1 if nx < 0 else -1
                    self.P(px, py, mat, curve)
        # Elliptical lit top face
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
                if d <= 1.04:
                    if d >= 0.78:
                        self.P(cx + dx, cy + dy, mat, min(n - 1, tt + 1) if dy > 0 and dx < rx - 1 else max(0, tt - 2))
                    elif dx < 0 and dy < 0:
                        self.P(cx + dx, cy + dy, mat, min(n - 1, tt + 1))
                    else:
                        self.P(cx + dx, cy + dy, mat, tt)

    def post(self, x: int, y0: int, y1: int, mat: str, *, w: int = 2, t: int = 4) -> None:
        """Vertical 3/4 post/pillar (left lit, right shaded, bright top cap)."""
        h = max(1, y1 - y0)
        self.R(x, y0, w, h, mat, t)
        self.VL(x, y0, h, mat, t + 1)
        if w > 1:
            self.VL(x + w - 1, y0, h, mat, t - 2)
        self.HL(x, y0, w, mat, t + 2)

    def tube(self, x0: int, x1: int, y: int, mat: str, *, t: int = 4, th: int = 2) -> None:
        """Horizontal 3/4 rail/pipe (bright top highlight, darkened underside)."""
        w = max(1, x1 - x0)
        self.HL(x0, y, w, mat, t + 2)
        for k in range(1, th):
            self.HL(x0, y + k, w, mat, t - (1 if k > th // 2 else 0))
        self.HL(x0, y + th, w, mat, t - 2)

    def window(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        frame: tuple[str, int],
        glass_mat: str,
        sill: tuple[str, int] | None = None,
        mullion: bool = True,
        s: int = 0,
    ) -> None:
        """Framed 3/4 glass display/window with top inner shadow & diagonal specular streaks."""
        self.R(x, y, w, h, frame[0], frame[1])
        gx, gy, gw, gh = x + 1, y + 1, w - 2, h - 2
        gn = self.ramp_len(glass_mat)
        for j in range(max(0, gh)):
            for i in range(max(0, gw)):
                t = max(1, gn - 3) if j < gh * 0.45 else max(1, gn - 4)
                if j == 0:
                    t = max(0, gn - 5)
                d = (i + j + s) % 9
                if j > 0 and d in (0, 1) and i < gw - 1:
                    t = gn - 1
                self.P(gx + i, gy + j, glass_mat, t)
        if mullion and gw >= 6:
            self.VL(gx + gw // 2, gy, gh, frame[0], frame[1] - 1)
        self.HL(x, y, w, frame[0], frame[1] + 1)
        self.VL(x, y, h, frame[0], frame[1] + 1)
        self.VL(x + w - 1, y, h, frame[0], frame[1] - 1)
        if sill is not None:
            self.HL(x - 1, y + h, w + 2, sill[0], sill[1])
            self.HL(x - 1, y + h + 1, w + 2, sill[0], sill[1] - 2)

    def blob(
        self,
        clumps: Sequence[tuple[float, float, float]],
        mat: str,
        *,
        base: int = 4,
        s: int = 0,
        rim: int = 1,
        light: tuple[float, float] = (-0.6, -0.8),
    ) -> None:
        """Multi-lobe normal-shaded organic clump (foliage, cushions, spice mounds, pillows)."""
        n = self.ramp_len(mat)
        pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
        for k, (cx, cy, r) in enumerate(clumps):
            for y in range(int(cy - r - 1), int(cy + r + 2)):
                for x in range(int(cx - r - 1), int(cx + r + 2)):
                    dx = (x + 0.5 - cx) / max(r, 0.01)
                    dy = (y + 0.5 - cy) / max(r, 0.01)
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        pts[(x, y)] = (k, dx, dy, d)
        for (x, y), (k, dx, dy, d) in pts.items():
            nz = math.sqrt(max(0.0, 1.0 - d))
            lit = (dx * light[0] + dy * light[1]) * 0.75 + nz * 0.45
            v = lit + (rnd(x // 2, y // 2, s + k) - 0.5) * 0.55
            dt = 2 if v > 0.75 else 1 if v > 0.42 else 0 if v > 0.05 else -1 if v > -0.35 else -2
            self.P(x, y, mat, max(0, min(n - 1, base + dt)))
        # Inter-lobe crease darkening
        for (x, y), (k, dx, dy, d) in pts.items():
            up = pts.get((x, y - 1))
            if up and up[0] < k and d > 0.6 and dy < 0:
                g = self.get(x, y - 1)
                if g:
                    self.P(x, y - 1, g[0], max(0, g[1] - 2))
        # Outer material sel-out rim
        if rim is not None:
            for (x, y) in pts:
                if any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    self.P(x, y, mat, max(0, min(n - 1, rim)))

    def foot_shadow(self, x: int, y: int, w: int, *, h: int = 2, mat: str = "ink", t: int = 0) -> None:
        """Paint an opaque 2px grounded contact shadow ONLY on transparent pixels."""
        for dy in range(h):
            inset = 1 if (dy == h - 1 and w >= 6) else 0
            for dx in range(inset, max(inset, w - inset)):
                px, py = x + dx, y + dy
                if 0 <= px < self.w and 0 <= py < self.h and self.m_grid[py][px] < 0:
                    self.P(px, py, mat, t)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            row_m = self.m_grid[y]
            row_t = self.t_grid[y]
            for x in range(self.w):
                idx = row_m[x]
                if idx >= 0:
                    r, g, b = self.rgb[idx][row_t[x]]
                    px[x, y] = (r, g, b, 255)
        return im

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(p)
        return p


# ═══════════════════════════════════════════════════════════════════════════
# PixelCanvas — Direct RGB/Palette Canvas (backwards-compatible v5 helper)
# ═══════════════════════════════════════════════════════════════════════════


class PixelCanvas:
    """Strict 1x binary-alpha RGB pixel-art canvas with OPRN v5 craft primitives."""

    def __init__(
        self,
        width: int,
        height: int,
        *,
        allowed_rgb: set[RGB] | None = None,
        snap_to_palette: bool = True,
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError(f"Invalid canvas size {width}x{height}")
        self.width = width
        self.height = height
        self.allowed_rgb = set(allowed_rgb) if allowed_rgb is not None else None
        if self.allowed_rgb is not None:
            self.allowed_rgb.discard((0, 0, 0))
            if not self.allowed_rgb:
                raise ValueError("allowed_rgb contains no valid non-black colors")
        self.snap_to_palette = snap_to_palette
        self._img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self._px = self._img.load()

    def _resolve(self, color: str | RGB) -> RGBA:
        rgb = hex_to_rgb(color)
        if self.allowed_rgb is not None and rgb not in self.allowed_rgb:
            if self.snap_to_palette:
                rgb = nearest_rgb(rgb, self.allowed_rgb)
            else:
                raise ValueError(f"Color {rgb_to_hex(rgb)} is outside allowed chipset palette")
        return (rgb[0], rgb[1], rgb[2], 255)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return (0, 0, 0, 0)
        return self._px[x, y]

    def px(self, x: int, y: int, color: str | RGB) -> None:
        if self.in_bounds(x, y):
            self._px[x, y] = self._resolve(color)

    def clear(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self._px[x, y] = (0, 0, 0, 0)

    def hline(self, x: int, y: int, length: int, color: str | RGB) -> None:
        rgba = self._resolve(color)
        for dx in range(length):
            nx = x + dx
            if 0 <= nx < self.width and 0 <= y < self.height:
                self._px[nx, y] = rgba

    def vline(self, x: int, y: int, length: int, color: str | RGB) -> None:
        rgba = self._resolve(color)
        for dy in range(length):
            ny = y + dy
            if 0 <= x < self.width and 0 <= ny < self.height:
                self._px[x, ny] = rgba

    def rect(self, x: int, y: int, w: int, h: int, color: str | RGB) -> None:
        rgba = self._resolve(color)
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for py in range(y0, y1):
            for px in range(x0, x1):
                self._px[px, py] = rgba

    def cluster_grain(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        ramp: Sequence[str | RGB],
        *,
        density: float = 0.14,
        orientation: str = "h",
        seed: int = 0,
    ) -> None:
        if w <= 1 or h <= 1 or len(ramp) < 3:
            return
        rng = random.Random(seed)
        dark = ramp[max(0, len(ramp) // 2 - 1)]
        light = ramp[min(len(ramp) - 1, len(ramp) // 2 + 1)]
        count = max(1, int(round((w * h * density) / 3.0)))
        for i in range(count):
            col = light if (i % 2 == 0) else dark
            span = rng.randint(2, min(4, w if orientation == "h" else h))
            if orientation == "h":
                gx = x + rng.randint(0, max(0, w - span))
                gy = y + rng.randint(0, h - 1)
                self.hline(gx, gy, span, col)
            else:
                gx = x + rng.randint(0, w - 1)
                gy = y + rng.randint(0, max(0, h - span))
                self.vline(gx, gy, span, col)

    def selout_box(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        top_h: int,
        ramp: Sequence[str | RGB],
        *,
        rim_hi: bool = True,
        lip_shadow: bool = True,
        grain: bool = True,
        seed: int = 0,
    ) -> None:
        if w < 4 or h < 5:
            raise ValueError(f"selout_box requires w>=4, h>=5, got {w}x{h}")
        if len(ramp) < 4:
            raise ValueError("selout_box requires a ramp with at least 4 stops")
        clamped_top = max(2, min(top_h, h - 3))
        c_out = ramp[0]
        c_shd = ramp[1]
        c_mid = ramp[max(1, len(ramp) // 2 - 1)]
        c_lit = ramp[min(len(ramp) - 1, len(ramp) // 2 + 1)]
        c_top = ramp[-2]
        c_hi = ramp[-1]

        self.rect(x, y, w, h, c_out)
        inner_w = w - 2
        self.rect(x + 1, y + 1, inner_w, clamped_top, c_top)
        self.hline(x + 1, y + 1, max(1, inner_w - 1), c_hi)
        self.vline(x + 1, y + 1, clamped_top, c_hi)
        if grain and inner_w >= 4 and clamped_top >= 3:
            self.cluster_grain(x + 2, y + 2, inner_w - 2, clamped_top - 2, ramp[-3:], density=0.12, seed=seed + 11)

        bevel_y = y + clamped_top
        if rim_hi and bevel_y < y + h - 2:
            self.hline(x + 1, bevel_y, inner_w, c_hi)

        front_y = bevel_y + 1
        front_h = (y + h - 1) - front_y
        if front_h > 0:
            self.rect(x + 1, front_y, inner_w, front_h, c_mid)
            self.vline(x + 1, front_y, front_h, c_lit)
            if inner_w >= 3:
                self.vline(x + w - 2, front_y, front_h, c_shd)
            if lip_shadow:
                self.hline(x + 1, front_y, inner_w, c_shd)
            if grain and inner_w >= 4 and front_h >= 3:
                self.cluster_grain(
                    x + 2,
                    front_y + (1 if lip_shadow else 0),
                    inner_w - 3,
                    max(1, front_h - (1 if lip_shadow else 0)),
                    ramp[:-1],
                    density=0.14,
                    seed=seed + 29,
                )

    def cyl_cap(
        self,
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        body_h: int,
        ramp: Sequence[str | RGB],
        *,
        seed: int = 0,
    ) -> None:
        if rx < 2 or ry < 2 or body_h < 2 or len(ramp) < 4:
            raise ValueError("cyl_cap requires rx>=2, ry>=2, body_h>=2 and >=4 ramp stops")
        c_out, c_shd, c_mid, c_lit, c_top, c_hi = (
            ramp[0],
            ramp[1],
            ramp[len(ramp) // 2 - 1],
            ramp[min(len(ramp) - 1, len(ramp) // 2 + 1)],
            ramp[-2],
            ramp[-1],
        )
        for dy in range(body_h + ry + 1):
            py = cy + dy
            for dx in range(-rx, rx + 1):
                px = cx + dx
                norm_x = dx / float(rx)
                bottom_y = cy + body_h + int(round(ry * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
                if py > bottom_y:
                    continue
                if abs(dx) == rx or py == bottom_y:
                    self.px(px, py, c_out)
                elif norm_x < -0.35:
                    self.px(px, py, c_lit)
                elif norm_x < 0.25:
                    self.px(px, py, c_mid)
                else:
                    self.px(px, py, c_shd)
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                d = (dx / float(rx)) ** 2 + (dy / float(ry)) ** 2
                if d <= 1.04:
                    px, py = cx + dx, cy + dy
                    if d >= 0.78:
                        self.px(px, py, c_hi if dy > 0 and dx < rx - 1 else c_out)
                    elif dx < 0 and dy < 0:
                        self.px(px, py, c_hi)
                    else:
                        self.px(px, py, c_top)
        grain_w = 2 * rx - 3
        grain_h = body_h - ry - 1
        if seed and grain_w >= 2 and grain_h >= 2:
            self.cluster_grain(
                cx - rx + 2,
                cy + ry + 1,
                grain_w,
                grain_h,
                ramp[:-1],
                density=0.10,
                orientation="v",
                seed=seed,
            )

    def glass_pane(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        glass_ramp: Sequence[str | RGB],
        *,
        frame_color: str | RGB | None = None,
    ) -> None:
        if w < 3 or h < 3 or len(glass_ramp) < 3:
            return
        if frame_color is not None:
            self.rect(x, y, w, h, frame_color)
            x, y, w, h = x + 1, y + 1, w - 2, h - 2
        if w <= 0 or h <= 0:
            return
        c_deep = glass_ramp[0]
        c_mid = glass_ramp[len(glass_ramp) // 2]
        c_hi = glass_ramp[-1]
        self.rect(x, y, w, h, c_mid)
        self.hline(x, y, w, c_deep)
        for i in range(min(w, h)):
            if i < w - 1 and i < h - 1:
                self.px(x + 1 + i, y + 1 + i, c_hi)
            if i + 3 < w and i < h - 1:
                self.px(x + 3 + i, y + 1 + i, c_hi)

    def contact_shadow(self, x: int, y: int, w: int, h: int = 2, color: str | RGB = SAFE_INK) -> None:
        rgba = self._resolve(color)
        for py in range(max(0, y), min(self.height, y + h)):
            for px in range(max(0, x), min(self.width, x + w)):
                if self._px[px, py][3] == 0:
                    self._px[px, py] = rgba

    def apply_selout(self, *, dark_factor: float = 0.42) -> None:
        to_paint: list[tuple[int, int, RGB]] = []
        for y in range(self.height):
            for x in range(self.width):
                if self._px[x, y][3] != 0:
                    continue
                neighbors: list[RGB] = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.width and 0 <= ny < self.height:
                        nr, ng, nb, na = self._px[nx, ny]
                        if na == 255:
                            neighbors.append((nr, ng, nb))
                if neighbors:
                    avg = (
                        sum(c[0] for c in neighbors) // len(neighbors),
                        sum(c[1] for c in neighbors) // len(neighbors),
                        sum(c[2] for c in neighbors) // len(neighbors),
                    )
                    to_paint.append((x, y, darken_selout(avg, factor=dark_factor)))
        for x, y, col in to_paint:
            self.px(x, y, col)

    def to_image(self) -> Image.Image:
        return self._img.copy()

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        self._img.save(p)
        return p
